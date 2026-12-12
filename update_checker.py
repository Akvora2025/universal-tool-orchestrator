#!/usr/bin/env python3
"""Akvora Universal Tool Orchestrator — Version & GitHub Release Update Checker."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from updater.github_api import GitHubReleaseError, ReleaseInfo, fetch_latest_eligible_release
from updater.manifest import detect_install_dir, read_installed_manifest
from updater.semver import InvalidVersionError, classify_change, parse_semver
from updater.user_config import (
    UpdaterConfig,
    is_cache_fresh,
    load_cache,
    load_config,
    save_cache,
    save_config,
)

DEFAULT_LATEST_API = "https://api.github.com/repos/Akvora2025/universal-tool-orchestrator/releases/latest"
DEFAULT_RELEASES_API = "https://api.github.com/repos/Akvora2025/universal-tool-orchestrator/releases"


@dataclass
class UpdateReport:
    status: str
    installedVersion: str | None
    latestVersion: str | None
    channel: str
    changeType: str
    releaseName: str = ""
    releaseNotes: str = ""
    publishedAt: str = ""
    htmlUrl: str = ""
    zipballUrl: str = ""
    assets: list[dict[str, Any]] | None = None
    fromCache: bool = False
    message: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def check_for_updates(
    install_dir: Path | None = None,
    config_path: Path | None = None,
    cache_path: Path | None = None,
    force: bool = False,
    invoked_automatically: bool = False,
    release_fetcher: Any = None,
) -> UpdateReport:
    """Check installed version against cached or live GitHub Release metadata."""
    target_dir = detect_install_dir(install_dir)
    cfg = load_config(config_path)
    manifest = read_installed_manifest(target_dir)

    if not manifest or not isinstance(manifest.get("version"), str):
        return UpdateReport(
            status="unavailable",
            installedVersion=None,
            latestVersion=None,
            channel=cfg.channel,
            changeType="none",
            message="Installed version manifest (version.json) not found or invalid.",
        )

    try:
        installed_sv = parse_semver(manifest["version"])
    except InvalidVersionError as exc:
        return UpdateReport(
            status="unavailable",
            installedVersion=str(manifest.get("version")),
            latestVersion=None,
            channel=cfg.channel,
            changeType="none",
            message=f"Invalid installed version: {exc}",
        )

    if cfg.checkMode == "disabled" and not force:
        return UpdateReport(
            status="disabled",
            installedVersion=installed_sv.normalized,
            latestVersion=None,
            channel=cfg.channel,
            changeType="none",
            message="Automatic update checks are disabled.",
        )

    if invoked_automatically and cfg.checkMode == "manual" and not force:
        return UpdateReport(
            status="manual_only",
            installedVersion=installed_sv.normalized,
            latestVersion=None,
            channel=cfg.channel,
            changeType="none",
            message="Update checking is set to manual-only mode.",
        )

    if not force:
        cached = load_cache(cache_path)
        if is_cache_fresh(cached, cfg.cacheTtlHours, cfg.channel):
            assert cached is not None
            return UpdateReport(
                status=cached.get("status", "unavailable"),
                installedVersion=installed_sv.normalized,
                latestVersion=cached.get("latestVersion"),
                channel=cfg.channel,
                changeType=cached.get("changeType", "none"),
                releaseName=cached.get("releaseName", ""),
                releaseNotes=cached.get("releaseNotes", ""),
                publishedAt=cached.get("publishedAt", ""),
                htmlUrl=cached.get("htmlUrl", ""),
                zipballUrl=cached.get("zipballUrl", ""),
                assets=cached.get("assets") or [],
                fromCache=True,
                message=cached.get("message", "Loaded from cache."),
            )

    latest_ep = manifest.get("releasesApiEndpoint", DEFAULT_LATEST_API)
    list_ep = manifest.get("releasesListApiEndpoint", DEFAULT_RELEASES_API)
    min_supported_raw = manifest.get("minimumSupportedVersion", "1.0.0")

    try:
        if release_fetcher is not None:
            release: ReleaseInfo = release_fetcher(latest_ep, list_ep, cfg.channel, installed_sv.normalized)
        else:
            release = fetch_latest_eligible_release(
                latest_endpoint=latest_ep,
                list_endpoint=list_ep,
                channel=cfg.channel,
                installed_version=installed_sv.normalized,
            )
    except GitHubReleaseError as exc:
        return UpdateReport(
            status="unavailable",
            installedVersion=installed_sv.normalized,
            latestVersion=None,
            channel=cfg.channel,
            changeType="none",
            message=str(exc),
        )

    remote_sv = parse_semver(release.version)
    change_type = classify_change(installed_sv, remote_sv)

    try:
        min_sv = parse_semver(min_supported_raw)
        if remote_sv < min_sv:
            report = UpdateReport(
                status="incompatible",
                installedVersion=installed_sv.normalized,
                latestVersion=remote_sv.normalized,
                channel=cfg.channel,
                changeType=change_type,
                releaseName=release.name,
                releaseNotes=release.body,
                publishedAt=release.published_at,
                htmlUrl=release.html_url,
                zipballUrl=release.zipball_url,
                assets=list(release.assets),
                message=f"Remote release {remote_sv.normalized} is below minimumSupportedVersion {min_sv.normalized}.",
            )
            save_cache(report.to_dict(), cache_path)
            return report
    except InvalidVersionError:
        pass

    if change_type == "none":
        status = "up_to_date"
        msg = f"Akvora Universal Tool Orchestrator is up to date ({installed_sv.normalized})."
    elif change_type == "local_newer":
        status = "local_newer"
        msg = f"Installed version ({installed_sv.normalized}) is newer than {cfg.channel} release ({remote_sv.normalized})."
    else:
        status = "update_available"
        msg = f"Update available ({change_type}): {installed_sv.normalized} -> {remote_sv.normalized}."

    report = UpdateReport(
        status=status,
        installedVersion=installed_sv.normalized,
        latestVersion=remote_sv.normalized,
        channel=cfg.channel,
        changeType=change_type,
        releaseName=release.name,
        releaseNotes=release.body,
        publishedAt=release.published_at,
        htmlUrl=release.html_url,
        zipball_url=release.zipball_url,
        assets=list(release.assets),
        message=msg,
    ) if False else UpdateReport(
        status=status,
        installedVersion=installed_sv.normalized,
        latestVersion=remote_sv.normalized,
        channel=cfg.channel,
        changeType=change_type,
        releaseName=release.name,
        releaseNotes=release.body,
        publishedAt=release.published_at,
        htmlUrl=release.html_url,
        zipballUrl=release.zipball_url,
        assets=list(release.assets),
        message=msg,
    )
    save_cache(report.to_dict(), cache_path)
    return report


def format_human_report(report: UpdateReport) -> str:
    """Format an UpdateReport for concise terminal or agent display."""
    if report.status == "update_available":
        notes = report.releaseNotes or "(No release notes provided in GitHub release.)"
        return (
            "Akvora Universal Tool Orchestrator — Update Available\n\n"
            f"Installed version: {report.installedVersion}\n"
            f"Latest version: {report.latestVersion} ({report.changeType})\n"
            f"Channel: {report.channel}\n\n"
            f"What's new:\n{notes}"
        )
    return report.message or f"Status: {report.status} (installed: {report.installedVersion})"


def main() -> int:
    parser = argparse.ArgumentParser(description="Check updates for Akvora Universal Tool Orchestrator.")
    parser.add_argument("--install-dir", help="Path to installed orchestrator directory.")
    parser.add_argument("--config", help="Path to user updater config.json.")
    parser.add_argument("--cache", help="Path to update_cache.json.")
    parser.add_argument("--force", action="store_true", help="Bypass 24h cache and check GitHub directly.")
    parser.add_argument("--auto", action="store_true", help="Indicate automatic skill-invocation check.")
    parser.add_argument("--status", action="store_true", help="Show installed version and updater config.")
    parser.add_argument("--channel", choices=["stable", "prerelease"], help="Update release channel in config.")
    parser.add_argument("--mode", choices=["on_invoke", "manual", "disabled"], help="Set checkMode in config.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON.")
    args = parser.parse_args()

    cfg_path = Path(args.config).expanduser().resolve() if args.config else None
    cache_path = Path(args.cache).expanduser().resolve() if args.cache else None
    install_path = Path(args.install_dir).expanduser().resolve() if args.install_dir else None

    if args.channel or args.mode:
        cfg: UpdaterConfig = load_config(cfg_path)
        if args.channel:
            cfg.channel = args.channel
        if args.mode:
            cfg.checkMode = args.mode
        saved = save_config(cfg, cfg_path)
        if args.json:
            print(json.dumps({"configSaved": str(saved), "channel": cfg.channel, "checkMode": cfg.checkMode}, indent=2))
        else:
            print(f"Updated config ({saved}): channel={cfg.channel}, checkMode={cfg.checkMode}")
        return 0

    if args.status:
        target = detect_install_dir(install_path)
        manifest = read_installed_manifest(target) or {}
        cfg = load_config(cfg_path)
        payload = {
            "installDir": str(target),
            "installedVersion": manifest.get("version"),
            "channel": cfg.channel,
            "checkMode": cfg.checkMode,
            "cacheTtlHours": cfg.cacheTtlHours,
        }
        print(json.dumps(payload, indent=2) if args.json else f"Installed: {payload['installedVersion']} ({target})")
        return 0

    report = check_for_updates(
        install_dir=install_path,
        config_path=cfg_path,
        cache_path=cache_path,
        force=args.force,
        invoked_automatically=args.auto,
    )
    print(json.dumps(report.to_dict(), indent=2) if args.json else format_human_report(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
