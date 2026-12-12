"""Installed manifest resolution, file ownership, and hash helpers."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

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


def load_file_hashes(install_dir: Path) -> dict[str, str]:
    """Load recorded baseline SHA-256 hashes for installed product files."""
    hash_file = install_dir / ".akvora_file_hashes.json"
    if not hash_file.is_file():
        return {}
    try:
        data = json.loads(hash_file.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def save_file_hashes(install_dir: Path, hashes: dict[str, str]) -> Path:
    """Persist baseline SHA-256 hashes for conflict detection on future updates."""
    hash_file = install_dir / ".akvora_file_hashes.json"
    hash_file.write_text(json.dumps(hashes, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return hash_file
