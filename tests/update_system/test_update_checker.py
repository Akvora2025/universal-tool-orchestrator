"""Mocked GitHub API, caching, channel filtering, and update_checker tests."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from update_checker import check_for_updates, format_human_report
from updater.github_api import GitHubReleaseError, ReleaseInfo, fetch_latest_eligible_release
from updater.user_config import UpdaterConfig, save_config


def make_install_dir(root: Path, version: str = "1.0.0") -> Path:
    install_dir = root / "install"
    install_dir.mkdir(parents=True, exist_ok=True)
    (install_dir / "version.json").write_text(
        json.dumps(
            {
                "productName": "Akvora Universal Tool Orchestrator",
                "version": version,
                "repositoryUrl": "https://github.com/Akvora2025/universal-tool-orchestrator",
                "releasesApiEndpoint": "https://api.github.com/repos/Akvora2025/universal-tool-orchestrator/releases/latest",
                "releasesListApiEndpoint": "https://api.github.com/repos/Akvora2025/universal-tool-orchestrator/releases",
                "minimumSupportedVersion": "1.0.0",
            }
        ),
        encoding="utf-8",
    )
    return install_dir


class UpdateCheckerTests(unittest.TestCase):
    def test_update_available_and_human_notification(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir = make_install_dir(root, "1.0.0")
            cfg_path = root / "config.json"
            cache_path = root / "cache.json"

            def fake_fetcher(latest_ep: str, list_ep: str, channel: str, installed_ver: str) -> ReleaseInfo:
                return ReleaseInfo(
                    tag_name="v1.1.0",
                    version="1.1.0",
                    name="v1.1.0",
                    body="- Improved MCP discovery.\n- Improved Antigravity adapter.",
                    prerelease=False,
                    published_at="2026-12-20T00:00:00Z",
                    html_url="https://github.com/Akvora2025/universal-tool-orchestrator/releases/tag/v1.1.0",
                    zipball_url="https://api.github.com/repos/Akvora2025/universal-tool-orchestrator/zipball/v1.1.0",
                    assets=(),
                )

            report = check_for_updates(
                install_dir=install_dir,
                config_path=cfg_path,
                cache_path=cache_path,
                release_fetcher=fake_fetcher,
            )
            self.assertEqual(report.status, "update_available")
            self.assertEqual(report.changeType, "minor")
            self.assertEqual(report.latestVersion, "1.1.0")
            human = format_human_report(report)
            self.assertIn("Installed version: 1.0.0", human)
            self.assertIn("Latest version: 1.1.0", human)
            self.assertIn("Improved MCP discovery.", human)

    def test_already_up_to_date(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir = make_install_dir(root, "1.0.0")

            def fake_fetcher(*_args) -> ReleaseInfo:
                return ReleaseInfo("v1.0.0", "1.0.0", "v1.0.0", "", False, "", "", "", ())

            report = check_for_updates(
                install_dir=install_dir,
                config_path=root / "cfg.json",
                cache_path=root / "cache.json",
                release_fetcher=fake_fetcher,
            )
            self.assertEqual(report.status, "up_to_date")
            self.assertEqual(report.changeType, "none")

    def test_network_error_rate_limit_and_invalid_response(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir = make_install_dir(root, "1.0.0")

            for reason, msg in (
                ("network_error", "Network unreachable"),
                ("rate_limited", "GitHub API rate limit reached (403)"),
                ("invalid_response", "GitHub API returned invalid JSON"),
            ):
                def failing_fetcher(*_args, _r=reason, _m=msg):
                    raise GitHubReleaseError(_r, _m)

                report = check_for_updates(
                    install_dir=install_dir,
                    config_path=root / "cfg.json",
                    cache_path=root / "cache.json",
                    force=True,
                    release_fetcher=failing_fetcher,
                )
                self.assertEqual(report.status, "unavailable")
                self.assertIn(msg, report.message)

    def test_cache_behavior_avoids_redundant_calls_and_respects_ttl(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir = make_install_dir(root, "1.0.0")
            cfg_path = root / "cfg.json"
            cache_path = root / "cache.json"
            calls = 0

            def counting_fetcher(*_args) -> ReleaseInfo:
                nonlocal calls
                calls += 1
                return ReleaseInfo("v1.0.1", "1.0.1", "v1.0.1", "Patch fix", False, "", "", "", ())

            first = check_for_updates(install_dir, cfg_path, cache_path, release_fetcher=counting_fetcher)
            second = check_for_updates(install_dir, cfg_path, cache_path, release_fetcher=counting_fetcher)
            self.assertEqual(calls, 1)
            self.assertFalse(first.fromCache)
            self.assertTrue(second.fromCache)

            # Expire cache timestamp manually
            cached_json = json.loads(cache_path.read_text(encoding="utf-8"))
            cached_json["cachedAt"] = (datetime.now(timezone.utc) - timedelta(hours=25)).isoformat()
            cache_path.write_text(json.dumps(cached_json), encoding="utf-8")

            third = check_for_updates(install_dir, cfg_path, cache_path, release_fetcher=counting_fetcher)
            self.assertEqual(calls, 2)
            self.assertFalse(third.fromCache)

    def test_prerelease_filtering_and_channel_selection(self) -> None:
        stable_payload = {
            "tag_name": "v1.1.0-rc.1",
            "name": "v1.1.0-rc.1",
            "body": "RC",
            "prerelease": True,
            "draft": False,
        }
        with self.assertRaises(GitHubReleaseError) as ctx:
            fetch_latest_eligible_release(
                "https://api.github.com/repos/Akvora2025/universal-tool-orchestrator/releases/latest",
                "https://api.github.com/repos/Akvora2025/universal-tool-orchestrator/releases",
                channel="stable",
                fetcher=lambda _u, _ua: stable_payload,
            )
        self.assertEqual(ctx.exception.reason, "prerelease_filtered")

        list_payload = [
            {"tag_name": "v1.0.0", "prerelease": False, "draft": False, "body": "Stable"},
            {"tag_name": "v1.2.0-beta.1", "prerelease": True, "draft": False, "body": "Beta"},
            {"tag_name": "v2.0.0-alpha.1", "prerelease": True, "draft": True, "body": "Draft"},
        ]
        chosen = fetch_latest_eligible_release(
            "https://api.github.com/repos/Akvora2025/universal-tool-orchestrator/releases/latest",
            "https://api.github.com/repos/Akvora2025/universal-tool-orchestrator/releases",
            channel="prerelease",
            fetcher=lambda _u, _ua: list_payload,
        )
        self.assertEqual(chosen.version, "1.2.0-beta.1")

    def test_disabled_and_manual_modes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir = make_install_dir(root, "1.0.0")
            cfg_path = root / "cfg.json"

            save_config(UpdaterConfig(checkMode="disabled"), cfg_path)
            res_disabled = check_for_updates(install_dir, cfg_path, root / "cache.json")
            self.assertEqual(res_disabled.status, "disabled")

            save_config(UpdaterConfig(checkMode="manual"), cfg_path)
            res_manual = check_for_updates(
                install_dir, cfg_path, root / "cache.json", invoked_automatically=True
            )
            self.assertEqual(res_manual.status, "manual_only")


if __name__ == "__main__":
    unittest.main()
