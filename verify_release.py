#!/usr/bin/env python3
"""Maintainer Release Verification Tool for Akvora Universal Tool Orchestrator.

Verifies a published GitHub Release (or local release archive + checksum prior
to upload) without modifying or publishing to any repository.
"""

from __future__ import annotations

import argparse
import json
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from update_checker import DEFAULT_LATEST_API, DEFAULT_RELEASES_API
from updater.github_api import (
    GitHubReleaseError,
    ReleaseInfo,
    fetch_latest_eligible_release,
    fetch_release_by_tag,
)
from updater.manifest import sha256_bytes
from updater.semver import InvalidVersionError, parse_semver
from upgrade import (
    UpgradeError,
    parse_expected_sha256,
    safe_extract_archive,
    select_release_archive_and_checksum,
    verify_and_download_release_archive,
)

REQUIRED_PRODUCT_FILES = (
    "version.json",
    "skills/universal-tool-orchestrator/SKILL.md",
    "skills/universal-tool-orchestrator/version.json",
    "update_checker.py",
    "upgrade.py",
)


@dataclass
class ReleaseVerificationReport:
    passed: bool
    mode: str
    repository: str
    tag: str | None
    checks: dict[str, bool] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def verify_extracted_structure(extracted_root: Path, expected_version: str) -> None:
    """Verify expected product files and version alignment inside extracted archive."""
    for rel in REQUIRED_PRODUCT_FILES:
        if not (extracted_root / rel).is_file():
            raise UpgradeError(f"Missing required product file in archive: {rel}")

    root_ver = json.loads((extracted_root / "version.json").read_text(encoding="utf-8")).get("version")
    skill_ver = json.loads(
        (extracted_root / "skills" / "universal-tool-orchestrator" / "version.json").read_text(encoding="utf-8")
    ).get("version")
    if root_ver != expected_version or skill_ver != expected_version:
        raise UpgradeError(
            f"Archive version mismatch: tag={expected_version}, root={root_ver!r}, skill={skill_ver!r}"
        )


def verify_github_release(
    repo: str = "Akvora2025/universal-tool-orchestrator",
    tag: str | None = None,
    channel: str = "stable",
    release_fetcher: Any = None,
    latest_fetcher: Any = None,
    downloader: Any = None,
) -> ReleaseVerificationReport:
    """Verify all 8 maintainer release checks against a GitHub repository."""
    latest_ep = f"https://api.github.com/repos/{repo}/releases/latest"
    list_ep = f"https://api.github.com/repos/{repo}/releases"
    checks: dict[str, bool] = {
        "semverTagValid": False,
        "notDraftOrPrerelease": False,
        "archiveAssetExists": False,
        "checksumAssetExists": False,
        "checksumMatchesArchive": False,
        "archiveStructureValid": False,
        "releaseNotesExist": False,
        "updaterCanRetrieveMetadata": False,
    }
    errors: list[str] = []

    try:
        if tag:
            rel: ReleaseInfo = (
                release_fetcher(list_ep, tag)
                if release_fetcher is not None
                else fetch_release_by_tag(list_ep, tag)
            )
        else:
            rel = (
                latest_fetcher(latest_ep, list_ep, channel)
                if latest_fetcher is not None
                else fetch_latest_eligible_release(latest_ep, list_ep, channel=channel)
            )
        checks["updaterCanRetrieveMetadata"] = True
    except GitHubReleaseError as exc:
        errors.append(f"Metadata retrieval failed: {exc}")
        return ReleaseVerificationReport(False, "github", repo, tag, checks, errors)

    try:
        sv = parse_semver(rel.tag_name)
        checks["semverTagValid"] = True
    except InvalidVersionError as exc:
        errors.append(f"Invalid SemVer tag: {exc}")
        return ReleaseVerificationReport(False, "github", repo, rel.tag_name, checks, errors)

    if channel == "stable" and rel.prerelease:
        errors.append("Release is marked as prerelease on stable channel.")
    else:
        checks["notDraftOrPrerelease"] = True

    if rel.body.strip():
        checks["releaseNotesExist"] = True
    else:
        errors.append("Release notes (body) are empty.")

    try:
        archive_url, checksum_url = select_release_archive_and_checksum(rel)
        has_archive_asset = any(
            str(a.get("browser_download_url", "")) == archive_url for a in rel.assets
        )
        checks["archiveAssetExists"] = has_archive_asset
        if not has_archive_asset:
            errors.append("No explicit .zip/.tar.gz release asset attached (only zipball_url found).")

        if checksum_url is None:
            errors.append("Missing .sha256 / checksums.txt release asset.")
        else:
            checks["checksumAssetExists"] = True
    except (UpgradeError, GitHubReleaseError) as exc:
        errors.append(str(exc))
        return ReleaseVerificationReport(False, "github", repo, rel.tag_name, checks, errors)

    if checks["checksumAssetExists"]:
        try:
            dl_kwargs = {"downloader": downloader} if downloader is not None else {}
            arc_url, archive_bytes = verify_and_download_release_archive(rel, **dl_kwargs)
            checks["checksumMatchesArchive"] = True

            with tempfile.TemporaryDirectory() as tmp:
                tmp_path = Path(tmp)
                arc_name = "release.tar.gz" if arc_url.lower().endswith((".tar.gz", ".tgz")) else "release.zip"
                arc_file = tmp_path / arc_name
                arc_file.write_bytes(archive_bytes)
                extracted = safe_extract_archive(arc_file, tmp_path / "extracted")
                verify_extracted_structure(extracted, sv.normalized)
                checks["archiveStructureValid"] = True
        except (UpgradeError, GitHubReleaseError) as exc:
            errors.append(str(exc))

    passed = all(checks.values()) and not errors
    return ReleaseVerificationReport(passed, "github", repo, rel.tag_name, checks, errors)


def verify_local_bundle(
    archive_path: Path,
    checksum_path: Path,
    tag: str,
    release_notes: str = "",
) -> ReleaseVerificationReport:
    """Verify a local release archive + .sha256 file before publishing to GitHub."""
    checks: dict[str, bool] = {
        "semverTagValid": False,
        "notDraftOrPrerelease": False,
        "archiveAssetExists": archive_path.is_file(),
        "checksumAssetExists": checksum_path.is_file(),
        "checksumMatchesArchive": False,
        "archiveStructureValid": False,
        "releaseNotesExist": bool(release_notes.strip()),
        "updaterCanRetrieveMetadata": True,
    }
    errors: list[str] = []

    try:
        sv = parse_semver(tag)
        checks["semverTagValid"] = True
        checks["notDraftOrPrerelease"] = not sv.is_prerelease
        if sv.is_prerelease:
            errors.append(f"Tag {tag!r} is a prerelease, not eligible for stable channel.")
    except InvalidVersionError as exc:
        errors.append(f"Invalid SemVer tag: {exc}")
        return ReleaseVerificationReport(False, "local", "local", tag, checks, errors)

    if not checks["archiveAssetExists"]:
        errors.append(f"Archive not found: {archive_path}")
    if not checks["checksumAssetExists"]:
        errors.append(f"Checksum file not found: {checksum_path}")
    if not checks["releaseNotesExist"]:
        errors.append("Release notes are empty.")

    if checks["archiveAssetExists"] and checks["checksumAssetExists"]:
        try:
            expected = parse_expected_sha256(
                checksum_path.read_text(encoding="utf-8"),
                archive_path.name,
            )
            actual = sha256_bytes(archive_path.read_bytes())
            if actual != expected:
                raise UpgradeError(f"Checksum mismatch: expected {expected}, got {actual}.")
            checks["checksumMatchesArchive"] = True

            with tempfile.TemporaryDirectory() as tmp:
                extracted = safe_extract_archive(archive_path, Path(tmp) / "extracted")
                verify_extracted_structure(extracted, sv.normalized)
                checks["archiveStructureValid"] = True
        except UpgradeError as exc:
            errors.append(str(exc))

    passed = all(checks.values()) and not errors
    return ReleaseVerificationReport(passed, "local", "local", tag, checks, errors)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify a GitHub or local release bundle before/after publishing.")
    parser.add_argument("--repo", default="Akvora2025/universal-tool-orchestrator", help="GitHub owner/repo.")
    parser.add_argument("--tag", help="Specific release tag (e.g. v1.0.0). Defaults to latest.")
    parser.add_argument("--channel", choices=["stable", "prerelease"], default="stable")
    parser.add_argument("--local-archive", help="Verify a local .zip/.tar.gz archive before upload.")
    parser.add_argument("--checksum", help="Path to local .sha256 / checksums.txt file.")
    parser.add_argument("--notes", default="", help="Release notes text for local verification.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON.")
    args = parser.parse_args()

    if args.local_archive:
        if not args.checksum or not args.tag:
            parser.error("--local-archive requires --checksum and --tag.")
        report = verify_local_bundle(
            Path(args.local_archive).resolve(),
            Path(args.checksum).resolve(),
            tag=args.tag,
            release_notes=args.notes,
        )
    else:
        report = verify_github_release(repo=args.repo, tag=args.tag, channel=args.channel)

    print(json.dumps(report.to_dict(), indent=2) if args.json else f"Passed={report.passed} Checks={report.checks} Errors={report.errors}")
    return 0 if report.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
