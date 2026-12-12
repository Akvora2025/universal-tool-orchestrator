#!/usr/bin/env python3
"""Akvora Universal Tool Orchestrator — Safe Transactional Upgrade & Rollback Engine."""

from __future__ import annotations

import argparse
import json
import shutil
import stat
import tarfile
import tempfile
import urllib.error
import urllib.request
import zipfile
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

from update_checker import DEFAULT_LATEST_API, DEFAULT_RELEASES_API
from updater.github_api import (
    ALLOWED_GITHUB_HOSTS,
    GitHubReleaseError,
    ReleaseInfo,
    fetch_latest_eligible_release,
    validate_https_url,
)
from updater.manifest import (
    detect_install_dir,
    is_product_managed,
    load_file_hashes,
    read_installed_manifest,
    save_file_hashes,
    sha256_bytes,
    sha256_file,
)
from updater.semver import InvalidVersionError, parse_semver
from updater.user_config import default_state_dir, load_config


class UpgradeError(RuntimeError):
    """Raised when an upgrade or rollback step fails safely."""


@dataclass
class UpgradeResult:
    success: bool
    action: str
    previousVersion: str | None
    currentVersion: str | None
    conflicts: list[str] = field(default_factory=list)
    preservedUserFiles: list[str] = field(default_factory=list)
    rolledBack: bool = False
    backupDir: str | None = None
    message: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _validate_archive_member_name(name: str) -> PurePosixPath:
    """Reject path traversal, absolute paths, drive letters, and empty names."""
    if not name or "\x00" in name:
        raise UpgradeError(f"Unsafe archive entry name: {name!r}")
    normalized = name.replace("\\", "/")
    if normalized.startswith("/") or (len(normalized) >= 2 and normalized[1] == ":"):
        raise UpgradeError(f"Refusing absolute archive entry: {name!r}")
    pure = PurePosixPath(normalized)
    if ".." in pure.parts:
        raise UpgradeError(f"Refusing path traversal archive entry: {name!r}")
    return pure


def safe_extract_archive(archive_path: Path, dest_dir: Path) -> Path:
    """Safely extract .zip or .tar.gz archive and return the package root directory."""
    dest_root = dest_dir.resolve()
    if zipfile.is_zipfile(archive_path):
        with zipfile.ZipFile(archive_path, "r") as zf:
            for info in zf.infolist():
                pure = _validate_archive_member_name(info.filename)
                # Reject symlinks encoded in Unix external_attr
                if stat.S_ISLNK(info.external_attr >> 16):
                    raise UpgradeError(f"Refusing symlink in archive: {info.filename!r}")
                target = (dest_root / Path(*pure.parts)).resolve()
                if dest_root != target and dest_root not in target.parents:
                    raise UpgradeError(f"Archive entry escapes destination: {info.filename!r}")
                if info.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info, "r") as src, target.open("wb") as dst:
                        shutil.copyfileobj(src, dst)
    elif tarfile.is_tarfile(archive_path):
        with tarfile.open(archive_path, "r:*") as tf:
            for member in tf.getmembers():
                pure = _validate_archive_member_name(member.name)
                if member.issym() or member.islnk() or member.isdev():
                    raise UpgradeError(f"Refusing link/device entry in archive: {member.name!r}")
                target = (dest_root / Path(*pure.parts)).resolve()
                if dest_root != target and dest_root not in target.parents:
                    raise UpgradeError(f"Archive entry escapes destination: {member.name!r}")
                if member.isdir():
                    target.mkdir(parents=True, exist_ok=True)
                elif member.isfile():
                    extracted = tf.extractfile(member)
                    if extracted is None:
                        raise UpgradeError(f"Unable to read archive file: {member.name!r}")
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with extracted, target.open("wb") as dst:
                        shutil.copyfileobj(extracted, dst)
    else:
        raise UpgradeError(f"Unsupported or malformed archive format: {archive_path.name}")

    return _resolve_extracted_root(dest_root)


def _resolve_extracted_root(dest_root: Path) -> Path:
    """Locate package root inside extracted directory (handles GitHub single top folder)."""
    if (dest_root / "version.json").is_file() or (dest_root / "SKILL.md").is_file():
        return dest_root
    subdirs = [p for p in dest_root.iterdir() if p.is_dir()]
    if len(subdirs) == 1:
        candidate = subdirs[0]
        if (candidate / "version.json").is_file() or (candidate / "SKILL.md").is_file():
            return candidate
    raise UpgradeError("Malformed release archive: missing version.json or SKILL.md.")


def _download_bytes(url: str, timeout: float = 30.0) -> bytes:
    validate_https_url(url, ALLOWED_GITHUB_HOSTS)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Akvora-Universal-Tool-Orchestrator-Updater"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise UpgradeError(f"Download failed from {url}: {exc}") from exc


def _select_release_archive_and_checksum(release: ReleaseInfo) -> tuple[str, str | None]:
    """Select preferred archive URL and optional .sha256 asset URL from release."""
    archive_url = ""
    checksum_url: str | None = None
    for asset in release.assets:
        name = str(asset.get("name", "")).lower()
        dl = str(asset.get("browser_download_url", ""))
        if not dl:
            continue
        if name.endswith((".zip", ".tar.gz", ".tgz")) and not archive_url:
            archive_url = dl
        elif name.endswith((".sha256", ".sha256.txt", "checksums.txt")) and not checksum_url:
            checksum_url = dl

    if not archive_url:
        archive_url = release.zipball_url
    if not archive_url:
        raise UpgradeError("Release does not contain a downloadable archive URL.")
    return archive_url, checksum_url


def _parse_expected_sha256(checksum_text: str, archive_name: str) -> str:
    """Extract 64-char hex SHA-256 digest from checksum file contents."""
    lines = [ln.strip() for ln in checksum_text.splitlines() if ln.strip()]
    for ln in lines:
        parts = ln.split()
        if len(parts) >= 2 and archive_name in parts[-1] and len(parts[0]) == 64:
            return parts[0].lower()
    if lines:
        first_token = lines[0].split()[0]
        if len(first_token) == 64:
            return first_token.lower()
    raise UpgradeError("Checksum file did not contain a valid SHA-256 digest.")


def verify_installation(install_dir: Path, expected_version: str) -> None:
    """Verify post-install or post-rollback state without executing downloaded scripts."""
    manifest = read_installed_manifest(install_dir)
    if not manifest or manifest.get("version") != expected_version:
        actual = manifest.get("version") if manifest else None
        raise UpgradeError(f"Post-install version mismatch: expected {expected_version}, got {actual!r}.")

    skill_candidates = [
        install_dir / "SKILL.md",
        install_dir / "skills" / "universal-tool-orchestrator" / "SKILL.md",
    ]
    if not any(p.is_file() for p in skill_candidates):
        raise UpgradeError("Post-install verification failed: SKILL.md is missing.")


def _backup_product_files(install_dir: Path, backup_dir: Path, previous_version: str) -> Path:
    """Back up all existing product-managed files before applying an upgrade."""
    if backup_dir.exists():
        shutil.rmtree(backup_dir)
    files_dir = backup_dir / "files"
    files_dir.mkdir(parents=True, exist_ok=True)

    backed_up: list[str] = []
    for path in install_dir.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(install_dir).as_posix()
        if is_product_managed(rel):
            dest = files_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
            backed_up.append(rel)

    meta = {
        "previousVersion": previous_version,
        "installDir": str(install_dir),
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "backedUpFiles": sorted(backed_up),
    }
    (backup_dir / "backup_meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return backup_dir


def rollback_installation(
    install_dir: Path | None = None,
    state_dir: Path | None = None,
) -> UpgradeResult:
    """Restore the previous verified installation from backup while preserving user files."""
    target_dir = detect_install_dir(install_dir)
    st_dir = state_dir or default_state_dir()
    backup_dir = st_dir / "backups" / "latest"
    meta_path = backup_dir / "backup_meta.json"
    files_dir = backup_dir / "files"

    current_manifest = read_installed_manifest(target_dir)
    current_ver = current_manifest.get("version") if current_manifest else None

    if not meta_path.is_file() or not files_dir.is_dir():
        return UpgradeResult(
            success=False,
            action="rollback",
            previousVersion=current_ver,
            currentVersion=current_ver,
            message="No previous backup found to roll back.",
        )

    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        prev_ver = str(meta["previousVersion"])
        backed_up_set = set(meta.get("backedUpFiles", []))
    except (OSError, KeyError, json.JSONDecodeError) as exc:
        return UpgradeResult(
            success=False,
            action="rollback",
            previousVersion=current_ver,
            currentVersion=current_ver,
            message=f"Corrupted backup metadata: {exc}",
        )

    preserved_user: list[str] = []
    # Remove newer product-managed files that did not exist in the backup, preserving user files
    for path in list(target_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(target_dir).as_posix()
        if not is_product_managed(rel):
            preserved_user.append(rel)
        elif rel not in backed_up_set:
            path.unlink()

    for rel in backed_up_set:
        src = files_dir / rel
        if not src.is_file():
            return UpgradeResult(
                success=False,
                action="rollback",
                previousVersion=current_ver,
                currentVersion=current_ver,
                message=f"Backup is missing expected file: {rel}",
            )
        dest = target_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)

    try:
        verify_installation(target_dir, prev_ver)
    except UpgradeError as exc:
        return UpgradeResult(
            success=False,
            action="rollback",
            previousVersion=current_ver,
            currentVersion=current_ver,
            message=f"Rollback verification failed: {exc}",
        )

    return UpgradeResult(
        success=True,
        action="rollback",
        previousVersion=current_ver,
        currentVersion=prev_ver,
        preservedUserFiles=sorted(preserved_user),
        rolledBack=True,
        backupDir=str(backup_dir),
        message=f"Rolled back cleanly to version {prev_ver}.",
    )


def perform_upgrade(
    install_dir: Path | None = None,
    state_dir: Path | None = None,
    config_path: Path | None = None,
    expected_sha256: str | None = None,
    overwrite_conflicts: bool = False,
    release_fetcher: Any = None,
    downloader: Any = _download_bytes,
    simulate_post_install_failure: bool = False,
) -> UpgradeResult:
    """Execute a safe, verified, rollback-capable upgrade."""
    target_dir = detect_install_dir(install_dir)
    st_dir = state_dir or default_state_dir()
    cfg = load_config(config_path)
    manifest = read_installed_manifest(target_dir)

    if not manifest or not isinstance(manifest.get("version"), str):
        return UpgradeResult(
            success=False,
            action="upgrade",
            previousVersion=None,
            currentVersion=None,
            message="Installed version.json not found or invalid.",
        )

    installed_ver = parse_semver(manifest["version"]).normalized
    latest_ep = manifest.get("releasesApiEndpoint", DEFAULT_LATEST_API)
    list_ep = manifest.get("releasesListApiEndpoint", DEFAULT_RELEASES_API)

    try:
        if release_fetcher is not None:
            release: ReleaseInfo = release_fetcher(latest_ep, list_ep, cfg.channel, installed_ver)
        else:
            release = fetch_latest_eligible_release(latest_ep, list_ep, cfg.channel, installed_ver)
    except GitHubReleaseError as exc:
        return UpgradeResult(
            success=False,
            action="upgrade",
            previousVersion=installed_ver,
            currentVersion=installed_ver,
            message=f"Unable to fetch eligible release: {exc}",
        )

    if release.prerelease and cfg.channel != "prerelease":
        return UpgradeResult(
            success=False,
            action="upgrade",
            previousVersion=installed_ver,
            currentVersion=installed_ver,
            message="Refusing prerelease on stable channel.",
        )

    try:
        target_sv = parse_semver(release.version)
        installed_sv = parse_semver(installed_ver)
    except InvalidVersionError as exc:
        return UpgradeResult(
            success=False,
            action="upgrade",
            previousVersion=installed_ver,
            currentVersion=installed_ver,
            message=str(exc),
        )

    if target_sv <= installed_sv:
        return UpgradeResult(
            success=True,
            action="upgrade",
            previousVersion=installed_ver,
            currentVersion=installed_ver,
            message=f"Already at version {installed_ver} (target {target_sv.normalized}).",
        )

    try:
        archive_url, checksum_url = _select_release_archive_and_checksum(release)
        archive_bytes = downloader(archive_url)
        digest_to_verify = expected_sha256.lower() if expected_sha256 else None
        if digest_to_verify is None and checksum_url:
            cs_bytes = downloader(checksum_url)
            digest_to_verify = _parse_expected_sha256(
                cs_bytes.decode("utf-8", errors="replace"),
                archive_url.rsplit("/", 1)[-1],
            )
        if digest_to_verify is not None:
            actual_digest = sha256_bytes(archive_bytes)
            if actual_digest != digest_to_verify:
                raise UpgradeError(
                    f"SHA-256 checksum mismatch: expected {digest_to_verify}, got {actual_digest}."
                )
    except (UpgradeError, GitHubReleaseError) as exc:
        return UpgradeResult(
            success=False,
            action="upgrade",
            previousVersion=installed_ver,
            currentVersion=installed_ver,
            message=str(exc),
        )

    backup_dir = st_dir / "backups" / "latest"
    baseline_hashes = load_file_hashes(target_dir)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        archive_name = "release.tar.gz" if archive_url.lower().endswith((".tar.gz", ".tgz")) else "release.zip"
        archive_file = tmp_path / archive_name
        archive_file.write_bytes(archive_bytes)

        try:
            extracted_root = safe_extract_archive(archive_file, tmp_path / "extracted")
        except UpgradeError as exc:
            return UpgradeResult(
                success=False,
                action="upgrade",
                previousVersion=installed_ver,
                currentVersion=installed_ver,
                message=str(exc),
            )

        _backup_product_files(target_dir, backup_dir, installed_ver)
        conflicts: list[str] = []
        preserved_user: list[str] = []
        new_hashes: dict[str, str] = {}

        try:
            for existing in target_dir.rglob("*"):
                if existing.is_file():
                    rel = existing.relative_to(target_dir).as_posix()
                    if not is_product_managed(rel):
                        preserved_user.append(rel)

            for src in extracted_root.rglob("*"):
                if not src.is_file():
                    continue
                rel = src.relative_to(extracted_root).as_posix()
                if not is_product_managed(rel):
                    continue

                dest = target_dir / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                new_digest = sha256_file(src)

                # Conflict detection: product file exists and differs from recorded baseline hash
                if (
                    dest.is_file()
                    and rel in baseline_hashes
                    and sha256_file(dest) != baseline_hashes[rel]
                    and sha256_file(dest) != new_digest
                    and not overwrite_conflicts
                ):
                    conflicts.append(rel)
                    staged = target_dir / f"{rel}.official-new"
                    shutil.copy2(src, staged)
                    new_hashes[rel] = baseline_hashes[rel]
                    continue

                shutil.copy2(src, dest)
                new_hashes[rel] = new_digest

            if simulate_post_install_failure:
                raise UpgradeError("Simulated post-installation verification failure.")

            verify_installation(target_dir, target_sv.normalized)
            save_file_hashes(target_dir, new_hashes)
        except Exception as exc:
            rollback_res = rollback_installation(install_dir=target_dir, state_dir=st_dir)
            return UpgradeResult(
                success=False,
                action="upgrade",
                previousVersion=installed_ver,
                currentVersion=rollback_res.currentVersion,
                rolledBack=rollback_res.rolledBack,
                backupDir=str(backup_dir),
                message=f"Upgrade failed ({exc}); automatic rollback {'succeeded' if rollback_res.rolledBack else 'failed'}.",
            )

    msg = f"Upgraded Akvora Universal Tool Orchestrator from {installed_ver} to {target_sv.normalized}."
    if conflicts:
        msg += f" {len(conflicts)} customized file(s) preserved with '.official-new' staged for review."
    return UpgradeResult(
        success=True,
        action="upgrade",
        previousVersion=installed_ver,
        currentVersion=target_sv.normalized,
        conflicts=sorted(conflicts),
        preservedUserFiles=sorted(preserved_user),
        backupDir=str(backup_dir),
        message=msg,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Safely upgrade or roll back Akvora Universal Tool Orchestrator.")
    parser.add_argument("--install-dir", help="Path to installed orchestrator directory.")
    parser.add_argument("--config", help="Path to user updater config.json.")
    parser.add_argument("--sha256", help="Expected SHA-256 hex digest for archive verification.")
    parser.add_argument("--overwrite-conflicts", action="store_true", help="Replace locally customized product files.")
    parser.add_argument("--rollback", action="store_true", help="Roll back to previous verified installation.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON.")
    args = parser.parse_args()

    install_path = Path(args.install_dir).expanduser().resolve() if args.install_dir else None
    cfg_path = Path(args.config).expanduser().resolve() if args.config else None

    if args.rollback:
        result = rollback_installation(install_dir=install_path)
    else:
        result = perform_upgrade(
            install_dir=install_path,
            config_path=cfg_path,
            expected_sha256=args.sha256,
            overwrite_conflicts=args.overwrite_conflicts,
        )

    print(json.dumps(result.to_dict(), indent=2) if args.json else result.message)
    return 0 if result.success else 1


if __name__ == "__main__":
    raise SystemExit(main())
