"""Semantic versioning and centralized version manifest tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from updater.semver import InvalidVersionError, classify_change, parse_semver

REPO_ROOT = Path(__file__).resolve().parents[2]


class SemVerAndManifestTests(unittest.TestCase):
    def test_same_version(self) -> None:
        v1 = parse_semver("1.0.0")
        v2 = parse_semver("v1.0.0")
        self.assertEqual(v1, v2)
        self.assertEqual(classify_change(v1, v2), "none")

    def test_patch_minor_major_comparisons(self) -> None:
        base = parse_semver("1.0.0")
        patch = parse_semver("1.0.1")
        minor = parse_semver("1.1.0")
        major = parse_semver("2.0.0")

        self.assertTrue(base < patch < minor < major)
        self.assertEqual(classify_change(base, patch), "patch")
        self.assertEqual(classify_change(base, minor), "minor")
        self.assertEqual(classify_change(base, major), "major")
        self.assertEqual(classify_change(minor, base), "local_newer")

    def test_prerelease_comparison(self) -> None:
        alpha1 = parse_semver("1.1.0-alpha.1")
        alpha2 = parse_semver("1.1.0-alpha.2")
        beta = parse_semver("1.1.0-beta.1")
        stable = parse_semver("1.1.0")

        self.assertTrue(alpha1.is_prerelease)
        self.assertFalse(stable.is_prerelease)
        self.assertTrue(alpha1 < alpha2 < beta < stable)

    def test_invalid_versions_raise(self) -> None:
        for bad in ("", "1.0", "01.0.0", "1.2.3.4", "abc", "v1.2"):
            with self.assertRaises(InvalidVersionError):
                parse_semver(bad)

    def test_central_and_skill_version_manifests_stay_in_sync(self) -> None:
        root_manifest = json.loads((REPO_ROOT / "version.json").read_text(encoding="utf-8"))
        skill_manifest = json.loads(
            (REPO_ROOT / "skills" / "universal-tool-orchestrator" / "version.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(root_manifest["version"], skill_manifest["version"])
        self.assertEqual(root_manifest["repositoryUrl"], skill_manifest["repositoryUrl"])
        self.assertEqual(root_manifest["releasesApiEndpoint"], skill_manifest["releasesApiEndpoint"])
        parse_semver(root_manifest["version"])


if __name__ == "__main__":
    unittest.main()
