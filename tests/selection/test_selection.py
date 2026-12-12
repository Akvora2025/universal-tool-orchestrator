"""Selection, conflict resolution, and multi-phase orchestration tests."""

from __future__ import annotations

import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILL_DIR = REPO_ROOT / "skills" / "universal-tool-orchestrator"


def resolve_overlapping_skills(candidates: list[dict]) -> list[str]:
    """Select highest-precedence non-overlapping skill per capability slot.

    Lower precedence_rank means higher authority (1 = explicit user rule,
    2 = workspace, 3 = official plugin, 4 = global third-party, 5 = built-in).
    """
    chosen: dict[str, dict] = {}
    for item in sorted(candidates, key=lambda c: (c["precedence_rank"], -c["score"], c["name"])):
        slot = item["capability_slot"]
        if slot not in chosen:
            chosen[slot] = item
    return [chosen[slot]["name"] for slot in sorted(chosen)]


class SelectionTests(unittest.TestCase):
    def test_scenario_7_conflict_resolution_and_deduplication(self) -> None:
        overlapping = [
            {
                "name": "generic-browser-mcp",
                "capability_slot": "browser_automation",
                "precedence_rank": 5,
                "score": 20,
            },
            {
                "name": "ego-browser",
                "capability_slot": "browser_automation",
                "precedence_rank": 1,  # User rule mandates primary browser tool
                "score": 22,
            },
            {
                "name": "workspace-flutter-guide",
                "capability_slot": "flutter_architecture",
                "precedence_rank": 2,
                "score": 21,
            },
            {
                "name": "generic-mobile-guide",
                "capability_slot": "flutter_architecture",
                "precedence_rank": 4,
                "score": 18,
            },
        ]

        selected = resolve_overlapping_skills(overlapping)
        self.assertEqual(selected, ["ego-browser", "workspace-flutter-guide"])

    def test_ux_pre_execution_report_format_present(self) -> None:
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("## Task Analysis", skill_md)
        self.assertIn("## Selected Resources", skill_md)
        self.assertIn("## Setup Requirements", skill_md)
        self.assertIn("All required resources are available. No additional setup is required.", skill_md)

    def test_dynamic_project_orchestration_and_mcp_tool_inspection_documented(self) -> None:
        orchestration = (SKILL_DIR / "references" / "project-orchestration.md").read_text(encoding="utf-8")
        mcp = (SKILL_DIR / "references" / "mcp-selection.md").read_text(encoding="utf-8")
        self.assertIn("reevaluate", orchestration.lower())
        self.assertIn("individual tool", mcp.lower())


if __name__ == "__main__":
    unittest.main()
