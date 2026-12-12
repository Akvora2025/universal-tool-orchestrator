"""Upgrade safety, checksum verification, archive security, conflict, and rollback tests."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from upgrade import UpgradeError, perform_upgrade, rollback_installation, safe_extract_archive
from updater.github_api import GitHubReleaseError, ReleaseInfo, validate_https_url
from updater.manifest import save_file_hashes, sha256_bytes, sha256_file


def build_zip_bytes(entries: dict[str, str], top_folder: str = "akvora-release") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel, content in entries.items():
            zf.writestr(f"{top_folder}/{rel}", content)
    return buf.getvalue()


def make_installed_copy(root: Path, version: str = "1.0.0") -> tuple[Path, Path]:
    install_dir = root / "installed"
    state_dir = root / "state"
    (install_dir / "skills" / "universal-tool-orchestrator").mkdir(parents=True)
    (install_dir / ".agents").mkdir(parents=True)
    (install_dir / "custom").mkdir(parents=True)

    ver_json = json.dumps({"version": version, "productName": "Akvora Universal Tool Orchestrator"})
    skill_md = "---\nname: universal-tool-orchestrator\ndescription: v1\n---\n# Core\n"
    (install_dir / "version.json").write_text(ver_json, encoding="utf-8")
    (install_dir / "skills" / "universal-tool-orchestrator" / "version.json").write_text(
        ver_json, encoding="utf-8"
    )
    (install_dir / "skills" / "universal-tool-orchestrator" / "SKILL.md").write_text(
        skill_md, encoding="utf-8"
    )
    (install_dir / ".agents" / "local_override.json").write_text('{"keep": true}', encoding="utf-8")
    (install_dir / "custom" / "my_plugin.py").write_text("# user code", encoding="utf-8")

    save_file_hashes(
        install_dir,
        {
            "version.json": sha256_file(install_dir / "version.json"),
            "skills/universal-tool-orchestrator/version.json": sha256_file(
                install_dir / "skills" / "universal-tool-orchestrator" / "version.json"
            ),
            "skills/universal-tool-orchestrator/SKILL.md": sha256_file(
                install_dir / "skills" / "universal-tool-orchestrator" / "SKILL.md"
            ),
        },
    )
    return install_dir, state_dir


def make_release(version: str = "1.1.0", archive_url: str = "https://github.com/Akvora2025/universal-tool-orchestrator/releases/download/v1.1.0/release.zip") -> ReleaseInfo:
    return ReleaseInfo(
        tag_name=f"v{version}",
        version=version,
        name=f"v{version}",
        body="Release notes",
        prerelease=False,
        published_at="2026-12-20T00:00:00Z",
        html_url=f"https://github.com/Akvora2025/universal-tool-orchestrator/releases/tag/v{version}",
        zipball_url=archive_url,
        assets=({"name": "release.zip", "browser_download_url": archive_url},),
    )


class UpgradeAndSecurityTests(unittest.TestCase):
    def test_successful_upgrade_preserves_user_files_and_supports_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir, state_dir = make_installed_copy(root, "1.0.0")

            new_ver = json.dumps({"version": "1.1.0", "productName": "Akvora Universal Tool Orchestrator"})
            archive = build_zip_bytes(
                {
                    "version.json": new_ver,
                    "skills/universal-tool-orchestrator/version.json": new_ver,
                    "skills/universal-tool-orchestrator/SKILL.md": "---\nname: universal-tool-orchestrator\ndescription: v1.1\n---\n# Core 1.1\n",
                    "README.md": "# v1.1.0",
                }
            )
            digest = sha256_bytes(archive)

            result = perform_upgrade(
                install_dir=install_dir,
                state_dir=state_dir,
                expected_sha256=digest,
                release_fetcher=lambda *_a: make_release("1.1.0"),
                downloader=lambda _u: archive,
            )
            self.assertTrue(result.success, result.message)
            self.assertEqual(result.currentVersion, "1.1.0")
            self.assertEqual(
                (install_dir / ".agents" / "local_override.json").read_text(encoding="utf-8"),
                '{"keep": true}',
            )
            self.assertEqual(
                (install_dir / "custom" / "my_plugin.py").read_text(encoding="utf-8"),
                "# user code",
            )

            # Roll back to 1.0.0
            rb = rollback_installation(install_dir=install_dir, state_dir=state_dir)
            self.assertTrue(rb.success, rb.message)
            self.assertEqual(rb.currentVersion, "1.0.0")
            self.assertFalse((install_dir / "README.md").exists())
            self.assertEqual(
                (install_dir / "custom" / "my_plugin.py").read_text(encoding="utf-8"),
                "# user code",
            )

    def test_failed_download_and_invalid_checksum_abort_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir, state_dir = make_installed_copy(root, "1.0.0")

            def bad_downloader(_url: str) -> bytes:
                raise UpgradeError("Download failed")

            res_dl = perform_upgrade(
                install_dir=install_dir,
                state_dir=state_dir,
                release_fetcher=lambda *_a: make_release("1.1.0"),
                downloader=bad_downloader,
            )
            self.assertFalse(res_dl.success)
            self.assertEqual(json.loads((install_dir / "version.json").read_text())["version"], "1.0.0")

            archive = build_zip_bytes({"version.json": '{"version":"1.1.0"}'})
            res_cs = perform_upgrade(
                install_dir=install_dir,
                state_dir=state_dir,
                expected_sha256="0" * 64,
                release_fetcher=lambda *_a: make_release("1.1.0"),
                downloader=lambda _u: archive,
            )
            self.assertFalse(res_cs.success)
            self.assertIn("checksum mismatch", res_cs.message.lower())

    def test_unsafe_archive_path_traversal_and_non_https_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w") as zf:
                zf.writestr("../../evil.txt", "pwned")
            bad_zip = root / "evil.zip"
            bad_zip.write_bytes(buf.getvalue())

            with self.assertRaises(UpgradeError):
                safe_extract_archive(bad_zip, root / "extract")

        with self.assertRaises(GitHubReleaseError):
            validate_https_url("http://github.com/Akvora2025/universal-tool-orchestrator/archive.zip")
        with self.assertRaises(GitHubReleaseError):
            validate_https_url("https://evil.example.com/release.zip", {"github.com"})

    def test_customized_product_file_conflict_preserved_and_staged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir, state_dir = make_installed_copy(root, "1.0.0")

            # User customizes SKILL.md locally
            skill_path = install_dir / "skills" / "universal-tool-orchestrator" / "SKILL.md"
            skill_path.write_text("# User customized SKILL.md", encoding="utf-8")

            new_ver = json.dumps({"version": "1.1.0", "productName": "Akvora Universal Tool Orchestrator"})
            archive = build_zip_bytes(
                {
                    "version.json": new_ver,
                    "skills/universal-tool-orchestrator/version.json": new_ver,
                    "skills/universal-tool-orchestrator/SKILL.md": "# Official 1.1.0 SKILL.md",
                }
            )
            digest = sha256_bytes(archive)
            res = perform_upgrade(
                install_dir=install_dir,
                state_dir=state_dir,
                expected_sha256=digest,
                release_fetcher=lambda *_a: make_release("1.1.0"),
                downloader=lambda _u: archive,
            )
            self.assertTrue(res.success)
            self.assertIn("skills/universal-tool-orchestrator/SKILL.md", res.conflicts)
            self.assertEqual(skill_path.read_text(encoding="utf-8"), "# User customized SKILL.md")
            staged = install_dir / "skills" / "universal-tool-orchestrator" / "SKILL.md.official-new"
            self.assertTrue(staged.is_file())
            self.assertEqual(staged.read_text(encoding="utf-8"), "# Official 1.1.0 SKILL.md")

    def test_automatic_rollback_on_post_install_verification_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir, state_dir = make_installed_copy(root, "1.0.0")
            new_ver = json.dumps({"version": "1.1.0"})
            archive = build_zip_bytes(
                {
                    "version.json": new_ver,
                    "skills/universal-tool-orchestrator/version.json": new_ver,
                    "skills/universal-tool-orchestrator/SKILL.md": "# 1.1",
                }
            )
            digest = sha256_bytes(archive)
            res = perform_upgrade(
                install_dir=install_dir,
                state_dir=state_dir,
                expected_sha256=digest,
                release_fetcher=lambda *_a: make_release("1.1.0"),
                downloader=lambda _u: archive,
                simulate_post_install_failure=True,
            )
            self.assertFalse(res.success)
            self.assertTrue(res.rolledBack)
            self.assertEqual(res.currentVersion, "1.0.0")
            self.assertEqual(json.loads((install_dir / "version.json").read_text())["version"], "1.0.0")

    def test_rollback_failure_when_no_backup_exists(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir, state_dir = make_installed_copy(root, "1.0.0")
            rb = rollback_installation(install_dir=install_dir, state_dir=state_dir)
            self.assertFalse(rb.success)
            self.assertIn("No previous backup", rb.message)


if __name__ == "__main__":
    unittest.main()
