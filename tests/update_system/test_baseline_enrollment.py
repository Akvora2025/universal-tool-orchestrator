"""Baseline hash enrollment, validation, and customization preservation tests."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from updater.github_api import GitHubReleaseError, ReleaseInfo
from updater.manifest import (
    BASELINE_FILENAME,
    InvalidBaselineError,
    generate_initial_baseline,
    load_baseline_manifest,
    sha256_bytes,
)
from upgrade import enroll_baseline, perform_upgrade


def build_zip(entries: dict[str, str], top: str = "akvora-release") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel, content in entries.items():
            zf.writestr(f"{top}/{rel}", content)
    return buf.getvalue()


def make_release(version: str, archive_name: str = "release.zip") -> ReleaseInfo:
    arc_url = f"https://github.com/Akvora2025/universal-tool-orchestrator/releases/download/v{version}/{archive_name}"
    cs_url = f"{arc_url}.sha256"
    return ReleaseInfo(
        tag_name=f"v{version}",
        version=version,
        name=f"v{version}",
        body="Release notes",
        prerelease=False,
        published_at="2026-12-20T00:00:00Z",
        html_url=f"https://github.com/Akvora2025/universal-tool-orchestrator/releases/tag/v{version}",
        zipball_url=arc_url,
        assets=(
            {"name": archive_name, "browser_download_url": arc_url},
            {"name": f"{archive_name}.sha256", "browser_download_url": cs_url},
        ),
    )


def create_v1_tree(install_dir: Path, custom_skill_text: str | None = None) -> None:
    (install_dir / "skills" / "universal-tool-orchestrator").mkdir(parents=True, exist_ok=True)
    (install_dir / ".agents").mkdir(parents=True, exist_ok=True)
    (install_dir / "custom").mkdir(parents=True, exist_ok=True)

    ver_json = json.dumps({"version": "1.0.0", "productName": "Akvora Universal Tool Orchestrator"})
    (install_dir / "version.json").write_text(ver_json, encoding="utf-8")
    (install_dir / "skills" / "universal-tool-orchestrator" / "version.json").write_text(
        ver_json, encoding="utf-8"
    )
    (install_dir / "skills" / "universal-tool-orchestrator" / "SKILL.md").write_text(
        custom_skill_text or "---\nname: universal-tool-orchestrator\ndescription: official v1\n---\n",
        encoding="utf-8",
    )
    (install_dir / ".agents" / "skills.json").write_text('{"entries":[]}', encoding="utf-8")
    (install_dir / "custom" / "my_adapter.py").write_text("# user adapter", encoding="utf-8")


class BaselineEnrollmentTests(unittest.TestCase):
    def test_new_installation_baseline_creation_excludes_user_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            install_dir = Path(tmp) / "install"
            create_v1_tree(install_dir)

            baseline_path = generate_initial_baseline(install_dir)
            self.assertTrue(baseline_path.is_file())
            manifest = load_baseline_manifest(install_dir)
            self.assertEqual(manifest["source"], "initial_install")
            self.assertIn("skills/universal-tool-orchestrator/SKILL.md", manifest["files"])
            self.assertNotIn(".agents/skills.json", manifest["files"])
            self.assertNotIn("custom/my_adapter.py", manifest["files"])

    def test_invalid_baseline_manifests_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            install_dir = Path(tmp) / "install"
            create_v1_tree(install_dir)

            # Missing baseline
            with self.assertRaises(InvalidBaselineError):
                load_baseline_manifest(install_dir)

            # Corrupted JSON
            (install_dir / BASELINE_FILENAME).write_text("{bad json", encoding="utf-8")
            with self.assertRaises(InvalidBaselineError):
                load_baseline_manifest(install_dir)

            # Path traversal key
            (install_dir / BASELINE_FILENAME).write_text(
                json.dumps({"files": {"../evil.txt": "a" * 64}}), encoding="utf-8"
            )
            with self.assertRaises(InvalidBaselineError):
                load_baseline_manifest(install_dir)

            # Invalid SHA-256 hash
            (install_dir / BASELINE_FILENAME).write_text(
                json.dumps({"files": {"version.json": "not-a-sha256"}}), encoding="utf-8"
            )
            with self.assertRaises(InvalidBaselineError):
                load_baseline_manifest(install_dir)

    def test_existing_installation_enrolls_from_official_archive_and_detects_customization(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir = root / "install"
            state_dir = root / "state"
            # User modified SKILL.md locally before baseline existed
            create_v1_tree(install_dir, custom_skill_text="# User modified v1 SKILL.md")

            v1_ver = json.dumps({"version": "1.0.0", "productName": "Akvora Universal Tool Orchestrator"})
            v1_archive = build_zip(
                {
                    "version.json": v1_ver,
                    "skills/universal-tool-orchestrator/version.json": v1_ver,
                    "skills/universal-tool-orchestrator/SKILL.md": "---\nname: universal-tool-orchestrator\ndescription: official v1\n---\n",
                }
            )
            v1_digest = sha256_bytes(v1_archive)

            v11_ver = json.dumps({"version": "1.1.0", "productName": "Akvora Universal Tool Orchestrator"})
            v11_archive = build_zip(
                {
                    "version.json": v11_ver,
                    "skills/universal-tool-orchestrator/version.json": v11_ver,
                    "skills/universal-tool-orchestrator/SKILL.md": "---\nname: universal-tool-orchestrator\ndescription: official v1.1\n---\n",
                }
            )
            v11_digest = sha256_bytes(v11_archive)

            def dl(url: str) -> bytes:
                if "v1.0.0" in url and url.endswith(".sha256"):
                    return f"{v1_digest}  release.zip\n".encode("utf-8")
                if "v1.0.0" in url:
                    return v1_archive
                if "v1.1.0" in url and url.endswith(".sha256"):
                    return f"{v11_digest}  release.zip\n".encode("utf-8")
                return v11_archive

            res = perform_upgrade(
                install_dir=install_dir,
                state_dir=state_dir,
                release_fetcher=lambda *_a: make_release("1.1.0"),
                baseline_release_fetcher=lambda *_a: make_release("1.0.0"),
                downloader=dl,
            )
            self.assertTrue(res.success, res.message)
            # Modified SKILL.md was detected via official v1.0.0 comparison, preserved, and .official-new staged!
            self.assertIn("skills/universal-tool-orchestrator/SKILL.md", res.conflicts)
            self.assertEqual(
                (install_dir / "skills" / "universal-tool-orchestrator" / "SKILL.md").read_text(encoding="utf-8"),
                "# User modified v1 SKILL.md",
            )
            self.assertTrue(
                (install_dir / "skills" / "universal-tool-orchestrator" / "SKILL.md.official-new").is_file()
            )
            # Unmodified version.json updated cleanly to 1.1.0
            self.assertEqual(json.loads((install_dir / "version.json").read_text())["version"], "1.1.0")
            # User-managed files untouched
            self.assertEqual((install_dir / "custom" / "my_adapter.py").read_text(), "# user adapter")

    def test_missing_baseline_without_official_archive_requires_explicit_approval(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install_dir = root / "install"
            state_dir = root / "state"
            create_v1_tree(install_dir, custom_skill_text="# Local customized SKILL")

            v11_ver = json.dumps({"version": "1.1.0"})
            v11_archive = build_zip(
                {
                    "version.json": v11_ver,
                    "skills/universal-tool-orchestrator/version.json": v11_ver,
                    "skills/universal-tool-orchestrator/SKILL.md": "# Official 1.1.0",
                }
            )
            v11_digest = sha256_bytes(v11_archive)

            def missing_v1(*_a) -> ReleaseInfo:
                raise GitHubReleaseError("not_found", "v1.0.0 release archive not found")

            def dl(url: str) -> bytes:
                if url.endswith(".sha256"):
                    return f"{v11_digest}  release.zip\n".encode("utf-8")
                return v11_archive

            # Without approval -> refuses safely before modifying anything
            blocked = perform_upgrade(
                install_dir=install_dir,
                state_dir=state_dir,
                release_fetcher=lambda *_a: make_release("1.1.0"),
                baseline_release_fetcher=missing_v1,
                downloader=dl,
                approve_unverified_baseline=False,
            )
            self.assertFalse(blocked.success)
            self.assertTrue(blocked.requiresBaselineApproval)
            self.assertIn("skills/universal-tool-orchestrator/SKILL.md", blocked.unverifiedFiles)
            self.assertEqual(json.loads((install_dir / "version.json").read_text())["version"], "1.0.0")

            # With explicit user approval -> enrolls local baseline recording unverifiedFiles and preserves local files
            approved = perform_upgrade(
                install_dir=install_dir,
                state_dir=state_dir,
                release_fetcher=lambda *_a: make_release("1.1.0"),
                baseline_release_fetcher=missing_v1,
                downloader=dl,
                approve_unverified_baseline=True,
            )
            self.assertTrue(approved.success, approved.message)
            self.assertIn("skills/universal-tool-orchestrator/SKILL.md", approved.conflicts)
            self.assertEqual(
                (install_dir / "skills" / "universal-tool-orchestrator" / "SKILL.md").read_text(),
                "# Local customized SKILL",
            )


if __name__ == "__main__":
    unittest.main()
