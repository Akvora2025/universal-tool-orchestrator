"""Mandatory SHA-256 release integrity and maintainer release verification tests."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from updater.github_api import GitHubReleaseError, ReleaseInfo
from updater.manifest import sha256_bytes
from upgrade import UpgradeError, perform_upgrade, verify_and_download_release_archive
from verify_release import verify_github_release, verify_local_bundle


def build_zip(entries: dict[str, str], top: str = "akvora-release") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel, content in entries.items():
            zf.writestr(f"{top}/{rel}", content)
    return buf.getvalue()


def make_release_with_checksum(
    version: str = "1.1.0",
    archive_name: str = "release.zip",
    checksum_name: str | None = "release.zip.sha256",
    checksum_host: str = "https://github.com",
    prerelease: bool = False,
    body: str = "Release notes for v1.1.0",
) -> ReleaseInfo:
    arc_url = f"https://github.com/Akvora2025/universal-tool-orchestrator/releases/download/v{version}/{archive_name}"
    assets: list[dict] = [{"name": archive_name, "browser_download_url": arc_url}]
    if checksum_name is not None:
        cs_url = f"{checksum_host}/Akvora2025/universal-tool-orchestrator/releases/download/v{version}/{checksum_name}"
        assets.append({"name": checksum_name, "browser_download_url": cs_url})
    return ReleaseInfo(
        tag_name=f"v{version}",
        version=version,
        name=f"v{version}",
        body=body,
        prerelease=prerelease,
        published_at="2026-12-20T00:00:00Z",
        html_url=f"https://github.com/Akvora2025/universal-tool-orchestrator/releases/tag/v{version}",
        zipball_url=arc_url,
        assets=tuple(assets),
    )


class ReleaseIntegrityTests(unittest.TestCase):
    def test_valid_checksum_passes_verification(self) -> None:
        archive = build_zip({"version.json": '{"version":"1.1.0"}'})
        digest = sha256_bytes(archive)
        rel = make_release_with_checksum()

        def dl(url: str) -> bytes:
            if url.endswith(".sha256"):
                return f"{digest}  release.zip\n".encode("utf-8")
            return archive

        arc_url, got_bytes = verify_and_download_release_archive(rel, downloader=dl)
        self.assertTrue(arc_url.endswith("release.zip"))
        self.assertEqual(got_bytes, archive)

    def test_missing_checksum_is_rejected(self) -> None:
        archive = build_zip({"version.json": '{"version":"1.1.0"}'})
        rel = make_release_with_checksum(checksum_name=None)
        with self.assertRaises(UpgradeError) as ctx:
            verify_and_download_release_archive(rel, downloader=lambda _u: archive)
        self.assertIn("missing a required sha-256", str(ctx.exception).lower())

    def test_incorrect_checksum_is_rejected(self) -> None:
        archive = build_zip({"version.json": '{"version":"1.1.0"}'})
        rel = make_release_with_checksum()

        def dl(url: str) -> bytes:
            if url.endswith(".sha256"):
                return f"{'a' * 64}  release.zip\n".encode("utf-8")
            return archive

        with self.assertRaises(UpgradeError) as ctx:
            verify_and_download_release_archive(rel, downloader=dl)
        self.assertIn("checksum mismatch", str(ctx.exception).lower())

    def test_malformed_checksum_is_rejected(self) -> None:
        archive = build_zip({"version.json": '{"version":"1.1.0"}'})
        rel = make_release_with_checksum()

        for bad_body in ("", "not-a-valid-hex-digest  release.zip\n", "1234abcd  release.zip\n"):
            def dl(url: str, _b: str = bad_body) -> bytes:
                if url.endswith(".sha256"):
                    return _b.encode("utf-8")
                return archive

            with self.assertRaises(UpgradeError):
                verify_and_download_release_archive(rel, downloader=dl)

    def test_checksum_referring_to_different_archive_is_rejected(self) -> None:
        archive = build_zip({"version.json": '{"version":"1.1.0"}'})
        digest = sha256_bytes(archive)
        rel = make_release_with_checksum(checksum_name="checksums.txt")

        def dl(url: str) -> bytes:
            if url.endswith("checksums.txt"):
                return f"{digest}  different-archive.zip\n".encode("utf-8")
            return archive

        with self.assertRaises(UpgradeError) as ctx:
            verify_and_download_release_archive(rel, downloader=dl)
        self.assertIn("does not match archive", str(ctx.exception).lower())

    def test_network_failure_retrieving_checksum_is_rejected(self) -> None:
        rel = make_release_with_checksum()

        def dl(url: str) -> bytes:
            if url.endswith(".sha256"):
                raise UpgradeError("Download failed: network timeout")
            return b"unused"

        with self.assertRaises(UpgradeError) as ctx:
            verify_and_download_release_archive(rel, downloader=dl)
        self.assertIn("download failed", str(ctx.exception).lower())

    def test_untrusted_checksum_host_is_rejected(self) -> None:
        rel = make_release_with_checksum(checksum_host="https://evil.example.com")
        with self.assertRaises(GitHubReleaseError):
            verify_and_download_release_archive(rel, downloader=lambda _u: b"")

    def test_maintainer_verify_release_workflow_github_and_local(self) -> None:
        ver_json = json.dumps({"version": "1.0.0"})
        archive = build_zip(
            {
                "version.json": ver_json,
                "skills/universal-tool-orchestrator/version.json": ver_json,
                "skills/universal-tool-orchestrator/SKILL.md": "---\nname: universal-tool-orchestrator\ndescription: ok\n---\n",
                "update_checker.py": "# ok",
                "upgrade.py": "# ok",
            }
        )
        digest = sha256_bytes(archive)
        rel = make_release_with_checksum(version="1.0.0")

        def dl(url: str) -> bytes:
            if url.endswith(".sha256"):
                return f"{digest}  release.zip\n".encode("utf-8")
            return archive

        gh_report = verify_github_release(
            tag="v1.0.0",
            release_fetcher=lambda *_a: rel,
            downloader=dl,
        )
        self.assertTrue(gh_report.passed, gh_report.errors)
        self.assertTrue(all(gh_report.checks.values()))

        with tempfile.TemporaryDirectory() as tmp:
            arc_path = Path(tmp) / "release.zip"
            cs_path = Path(tmp) / "release.zip.sha256"
            arc_path.write_bytes(archive)
            cs_path.write_text(f"{digest}  release.zip\n", encoding="utf-8")
            local_report = verify_local_bundle(
                arc_path, cs_path, tag="v1.0.0", release_notes="Initial stable release."
            )
            self.assertTrue(local_report.passed, local_report.errors)


if __name__ == "__main__":
    unittest.main()
