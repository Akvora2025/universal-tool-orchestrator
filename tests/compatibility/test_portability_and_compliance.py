"""Portability, Antigravity compliance, link integrity, and security tests."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILL_MD = REPO_ROOT / "skills" / "universal-tool-orchestrator" / "SKILL.md"


class PortabilityAndComplianceTests(unittest.TestCase):
    def test_skill_frontmatter_meets_antigravity_specification(self) -> None:
        content = SKILL_MD.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---\n"))
        _, fm_block, _ = content.split("---", 2)
        self.assertIn("name: universal-tool-orchestrator", fm_block)
        self.assertIn("description:", fm_block)

    def test_scenario_8_portable_core_does_not_hardcode_platform_internals(self) -> None:
        core_files = [SKILL_MD] + sorted((SKILL_MD.parent / "references").glob("*.md"))
        forbidden_platform_leaks = (
            "ANTIGRAVITY_LS_ADDRESS",
            "JetboxWriteState",
            "DeletePlugin",
            "InstallCustomization",
            "C:\\Users\\",
            "/Users/",
        )
        for md_file in core_files:
            text = md_file.read_text(encoding="utf-8")
            for forbidden in forbidden_platform_leaks:
                self.assertNotIn(
                    forbidden,
                    text,
                    msg=f"Portable core file {md_file.name} should not contain {forbidden}",
                )

    def test_adapter_manifests_and_honest_compatibility_claims(self) -> None:
        agy = json.loads((REPO_ROOT / "adapters" / "antigravity" / "adapter.json").read_text(encoding="utf-8"))
        tpl = json.loads((REPO_ROOT / "adapters" / "template" / "adapter.json").read_text(encoding="utf-8"))

        self.assertEqual(agy["status"], "supported")
        self.assertEqual(agy["id"], "antigravity")
        self.assertEqual(tpl["status"], "template")
        self.assertNotEqual(tpl["status"], "supported")

        compat = (REPO_ROOT / "docs" / "COMPATIBILITY.md").read_text(encoding="utf-8")
        self.assertIn("**Google Antigravity**", compat)
        self.assertIn("**Planned**", compat)

    def test_all_relative_markdown_links_resolve(self) -> None:
        link_pattern = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        markdown_files = [
            p
            for p in REPO_ROOT.rglob("*.md")
            if ".git" not in p.parts
        ]
        for md_file in markdown_files:
            text = md_file.read_text(encoding="utf-8")
            for target in link_pattern.findall(text):
                if target.startswith(("http://", "https://", "mailto:", "customization://", "#")):
                    continue
                clean_target = target.split("#", 1)[0]
                if not clean_target:
                    continue
                resolved = (md_file.parent / clean_target).resolve()
                self.assertTrue(
                    resolved.exists(),
                    msg=f"Broken relative link '{target}' in {md_file.relative_to(REPO_ROOT)}",
                )

    def test_no_accidental_secrets_or_private_configs(self) -> None:
        secret_patterns = (
            re.compile(r"sk-[A-Za-z0-9]{20,}"),
            re.compile(r"ghp_[A-Za-z0-9]{20,}"),
            re.compile(r"AIza[0-9A-Za-z_-]{20,}"),
        )
        for path in REPO_ROOT.rglob("*"):
            if path.is_dir() or ".git" in path.parts or "__pycache__" in path.parts:
                continue
            self.assertNotIn(path.name, {"config.json", "mcp_config.json", ".env"})
            text = path.read_text(encoding="utf-8", errors="ignore")
            for pattern in secret_patterns:
                self.assertIsNone(
                    pattern.search(text),
                    msg=f"Potential secret pattern matched in {path.relative_to(REPO_ROOT)}",
                )


if __name__ == "__main__":
    unittest.main()
