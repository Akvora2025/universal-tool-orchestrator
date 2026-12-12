"""User-managed update configuration, cache, and backup path management."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VALID_CHECK_MODES = ("on_invoke", "manual", "disabled")
VALID_CHANNELS = ("stable", "prerelease")
DEFAULT_CACHE_TTL_HOURS = 24


def default_state_dir() -> Path:
    """Return the user-owned state directory outside product-managed files."""
    override = os.environ.get("AKVORA_UTO_STATE_DIR")
    if override:
        return Path(override).expanduser().resolve()
    return Path.home() / ".akvora" / "universal-tool-orchestrator"


@dataclass
class UpdaterConfig:
    checkMode: str = "on_invoke"
    channel: str = "stable"
    cacheTtlHours: int = DEFAULT_CACHE_TTL_HOURS
    installPath: str | None = None

    def validate(self) -> None:
        if self.checkMode not in VALID_CHECK_MODES:
            raise ValueError(f"Invalid checkMode {self.checkMode!r}; expected one of {VALID_CHECK_MODES}")
        if self.channel not in VALID_CHANNELS:
            raise ValueError(f"Invalid channel {self.channel!r}; expected one of {VALID_CHANNELS}")
        if not isinstance(self.cacheTtlHours, int) or self.cacheTtlHours < 0:
            raise ValueError("cacheTtlHours must be a non-negative integer")


def load_config(config_path: Path | None = None) -> UpdaterConfig:
    """Load user updater config, returning defaults if missing or unreadable."""
    path = config_path or (default_state_dir() / "config.json")
    if not path.is_file():
        return UpdaterConfig()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return UpdaterConfig()

    cfg = UpdaterConfig(
        checkMode=raw.get("checkMode", "on_invoke"),
        channel=raw.get("channel", "stable"),
        cacheTtlHours=int(raw.get("cacheTtlHours", DEFAULT_CACHE_TTL_HOURS)),
        installPath=raw.get("installPath"),
    )
    try:
        cfg.validate()
    except ValueError:
        return UpdaterConfig()
    return cfg


def save_config(cfg: UpdaterConfig, config_path: Path | None = None) -> Path:
    """Persist user updater config safely."""
    cfg.validate()
    path = config_path or (default_state_dir() / "config.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(cfg), indent=2) + "\n", encoding="utf-8")
    return path


def load_cache(cache_path: Path | None = None) -> dict[str, Any] | None:
    """Load cached update report if present and valid JSON."""
    path = cache_path or (default_state_dir() / "update_cache.json")
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, json.JSONDecodeError):
        return None


def save_cache(report: dict[str, Any], cache_path: Path | None = None) -> Path:
    """Write cached update report with UTC timestamp."""
    path = cache_path or (default_state_dir() / "update_cache.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = dict(report)
    payload["cachedAt"] = datetime.now(timezone.utc).isoformat()
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def is_cache_fresh(cache_data: dict[str, Any] | None, ttl_hours: int, channel: str) -> bool:
    """Return True if cache exists, matches channel, and is within ttl_hours."""
    if not cache_data or ttl_hours <= 0:
        return False
    if cache_data.get("channel") != channel:
        return False
    cached_at_raw = cache_data.get("cachedAt")
    if not isinstance(cached_at_raw, str):
        return False
    try:
        cached_at = datetime.fromisoformat(cached_at_raw)
        if cached_at.tzinfo is None:
            cached_at = cached_at.replace(tzinfo=timezone.utc)
    except ValueError:
        return False

    age_seconds = (datetime.now(timezone.utc) - cached_at).total_seconds()
    return 0 <= age_seconds < ttl_hours * 3600
