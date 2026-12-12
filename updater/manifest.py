"""Installed manifest resolution, file ownership, baseline validation, and hash helpers."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

BASELINE_FILENAME = ".akvora_file_hashes.json"
_HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")

# Product-managed relative paths for full-repository and standalone-skill installs.
PRODUCT_MANAGED_EXACT = {
    "version.json",
    "README.md",
    "CHANGELOG.md",
    "LICENSE",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "UPDATE.md",
    "update_checker.py",
    "upgrade.py",
    "verify_release.py",
    "SKILL.md",
    "file_hashes.json",
}

PRODUCT_MANAGED_PREFIXES = (
    "skills/universal-tool-orchestrator/",
    "adapters/antigravity/",
    "adapters/template/",
    "adapters/README.md",
    "docs/",
    "examples/",
    "tests/",
    "updater/",
    "references/",
)

# Paths explicitly preserved as user-owned even if inside the install tree.
USER_MANAGED_PREFIXES = (
    ".agents/",
    "custom/",
    "local/",
)


class InvalidBaselineError(ValueError):
    """Raised when a baseline hash manifest is missing, malformed, or unsafe."""


def detect_install_dir(explicit_dir: str | Path | None = None) -> Path:
    """Locate the installed Akvora Universal Tool Orchestrator directory safely."""
    if explicit_dir is not None:
        return Path(explicit_dir).expanduser().resolve()

    repo_candidate = Path(__file__).resolve().parents[1]
    if (repo_candidate / "version.json").is_file():
        return repo_candidate

    candidates = [
        Path.cwd(),
        Path.cwd() / ".agents" / "skills" / "universal-tool-orchestrator",
        Path.home() / ".gemini" / "config" / "skills" / "universal-tool-orchestrator",
        Path.home() / ".agents" / "skills" / "universal-tool-orchestrator",
    ]
    for candidate in candidates:
        if (candidate / "version.json").is_file() or (candidate / "SKILL.md").is_file():
            return candidate.resolve()
    return repo_candidate


def read_installed_manifest(install_dir: Path) -> dict[str, Any] | None:
    """Read version.json from the install root or skill subdirectory."""
    for rel in ("version.json", "skills/universal-tool-orchestrator/version.json"):
        candidate = install_dir / rel
        if candidate.is_file():
            try:
                data = json.loads(candidate.read_text(encoding="utf-8"))
                return data if isinstance(data, dict) else None
            except (OSError, json.JSONDecodeError):
                return None
    return None


def is_product_managed(rel_posix: str) -> bool:
    """Return True if a relative path belongs to official product-managed files."""
    norm = rel_posix.lstrip("./")
    if norm == BASELINE_FILENAME or norm.endswith(".official-new"):
        return False
    if any(norm == p.rstrip("/") or norm.startswith(p) for p in USER_MANAGED_PREFIXES):
        return False
    if norm in PRODUCT_MANAGED_EXACT:
        return True
    return any(norm == p or norm.startswith(p) for p in PRODUCT_MANAGED_PREFIXES)


def sha256_file(path: Path) -> str:
    """Compute hex SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    """Compute hex SHA-256 digest of raw bytes."""
    return hashlib.sha256(data).hexdigest()


def validate_baseline_path(rel_path: str) -> str:
    """Validate that a baseline manifest key is a safe, relative POSIX product path."""
    if not isinstance(rel_path, str) or not rel_path or "\x00" in rel_path:
        raise InvalidBaselineError(f"Unsafe baseline path: {rel_path!r}")
    norm = rel_path.replace("\\", "/")
    if norm.startswith("/") or (len(norm) >= 2 and norm[1] == ":"):
        raise InvalidBaselineError(f"Baseline path must be relative: {rel_path!r}")
    pure = PurePosixPath(norm)
    if ".." in pure.parts:
        raise InvalidBaselineError(f"Path traversal in baseline manifest: {rel_path!r}")
    if not is_product_managed(norm):
        raise InvalidBaselineError(f"Non-product-managed path in baseline manifest: {rel_path!r}")
    return norm


def validate_sha256_hex(digest: str) -> str:
    """Validate that a digest is a 64-character hexadecimal SHA-256 string."""
    if not isinstance(digest, str) or not _HEX64_RE.fullmatch(digest.strip()):
        raise InvalidBaselineError(f"Invalid SHA-256 digest in baseline: {digest!r}")
    return digest.strip().lower()


def collect_product_file_hashes(root_dir: Path) -> dict[str, str]:
    """Hash all product-managed files under root_dir, excluding user-managed files."""
    hashes: dict[str, str] = {}
    for path in sorted(root_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root_dir).as_posix()
        if is_product_managed(rel):
            hashes[rel] = sha256_file(path)
    return hashes


def load_baseline_manifest(install_dir: Path) -> dict[str, Any]:
    """Load and strictly validate the baseline manifest.

    Raises InvalidBaselineError if missing, malformed, or containing invalid entries.
    """
    hash_file = install_dir / BASELINE_FILENAME
    if not hash_file.is_file():
        raise InvalidBaselineError("Baseline manifest is missing.")
    try:
        raw = json.loads(hash_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise InvalidBaselineError(f"Baseline manifest is unreadable or invalid JSON: {exc}") from exc

    if not isinstance(raw, dict):
        raise InvalidBaselineError("Baseline manifest must be a JSON object.")

    raw_files = raw.get("files") if "files" in raw else raw
    if not isinstance(raw_files, dict) or not raw_files:
        raise InvalidBaselineError("Baseline manifest has no valid 'files' hash map.")

    validated_files: dict[str, str] = {}
    for rel_key, digest_val in raw_files.items():
        clean_rel = validate_baseline_path(rel_key)
        clean_hash = validate_sha256_hex(digest_val)
        validated_files[clean_rel] = clean_hash

    unverified = raw.get("unverifiedFiles", [])
    if not isinstance(unverified, list):
        raise InvalidBaselineError("Baseline 'unverifiedFiles' must be a list.")

    return {
        "schemaVersion": raw.get("schemaVersion", "1.0.0"),
        "version": raw.get("version"),
        "source": raw.get("source", "unknown"),
        "createdAt": raw.get("createdAt"),
        "files": validated_files,
        "unverifiedFiles": [str(x) for x in unverified],
    }


def load_file_hashes(install_dir: Path) -> dict[str, str]:
    """Load validated baseline file hashes, returning {} if missing/invalid."""
    try:
        return load_baseline_manifest(install_dir)["files"]
    except InvalidBaselineError:
        return {}


def save_file_hashes(
    install_dir: Path,
    hashes: dict[str, str],
    version: str | None = None,
    source: str = "official_archive",
    unverified_files: list[str] | None = None,
) -> Path:
    """Validate and persist baseline SHA-256 hashes for conflict detection."""
    validated: dict[str, str] = {}
    for rel, digest in hashes.items():
        validated[validate_baseline_path(rel)] = validate_sha256_hex(digest)

    manifest = read_installed_manifest(install_dir) or {}
    payload = {
        "schemaVersion": "1.0.0",
        "version": version or manifest.get("version"),
        "source": source,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "files": dict(sorted(validated.items())),
        "unverifiedFiles": sorted(unverified_files or []),
    }
    hash_file = install_dir / BASELINE_FILENAME
    hash_file.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return hash_file


def generate_initial_baseline(install_dir: Path) -> Path:
    """Create a baseline manifest during first-time installation."""
    manifest = read_installed_manifest(install_dir)
    if not manifest or not isinstance(manifest.get("version"), str):
        raise InvalidBaselineError("Cannot generate baseline: valid version.json is missing.")
    hashes = collect_product_file_hashes(install_dir)
    if not hashes:
        raise InvalidBaselineError("Cannot generate baseline: no product-managed files found.")
    return save_file_hashes(
        install_dir,
        hashes,
        version=manifest["version"],
        source="initial_install",
        unverified_files=[],
    )
