"""Evaluation criteria and plugin setup scenario tests (Cases A-D)."""

from __future__ import annotations

import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
REFS_DIR = REPO_ROOT / "skills" / "universal-tool-orchestrator" / "references"


def classify_plugin_state(installed: bool, authenticated: bool, in_catalog: bool) -> str:
    """Classify plugin readiness into Case A, B, C, or D."""
    if installed and authenticated:
        return "CASE_A_READY"
    if installed and not authenticated:
        return "CASE_B_MISSING_AUTH"
    if not installed and in_catalog:
        return "CASE_C_AVAILABLE_NOT_INSTALLED"
    return "CASE_D_UNAVAILABLE"


def score_candidate(scores: dict[str, int], hard_gate_failed: bool = False) -> int:
    """Compute 8-criteria suitability score (0 if disqualified by hard gate)."""
    required_criteria = (
        "functional_suitability",
        "reliability",
        "compatibility",
        "documentation_quality",
        "security",
        "integration_requirements",
        "maintenance_status",
        "execution_efficiency",
    )
    if hard_gate_failed:
        return 0
    return sum(scores[c] for c in required_criteria)


class EvaluationTests(unittest.TestCase):
    def test_evaluation_reference_documents_all_eight_criteria(self) -> None:
        text = (REFS_DIR / "resource-evaluation.md").read_text(encoding="utf-8").lower()
        for criterion in (
            "functional suitability",
            "reliability",
            "compatibility",
            "documentation quality",
            "security",
            "integration requirements",
            "maintenance status",
            "execution efficiency",
        ):
            self.assertIn(criterion, text)

    def test_scenario_4_missing_plugin_case_c(self) -> None:
        state = classify_plugin_state(installed=False, authenticated=False, in_catalog=True)
        self.assertEqual(state, "CASE_C_AVAILABLE_NOT_INSTALLED")
        guide = (REFS_DIR / "plugin-installation.md").read_text(encoding="utf-8")
        self.assertIn("Case C: Available in Catalog, Not Installed", guide)
        self.assertIn("Never** install plugins without explicit user approval", guide)

    def test_scenario_5_missing_auth_case_b(self) -> None:
        state = classify_plugin_state(installed=True, authenticated=False, in_catalog=True)
        self.assertEqual(state, "CASE_B_MISSING_AUTH")
        guide = (REFS_DIR / "plugin-installation.md").read_text(encoding="utf-8")
        self.assertIn("Case B: Installed, Authentication Missing", guide)
        self.assertIn("Re-verify connection status", guide)

    def test_scenario_6_unavailable_resource_case_d(self) -> None:
        state = classify_plugin_state(installed=False, authenticated=False, in_catalog=False)
        self.assertEqual(state, "CASE_D_UNAVAILABLE")
        guide = (REFS_DIR / "plugin-installation.md").read_text(encoding="utf-8")
        self.assertIn("Case D: Unavailable", guide)
        self.assertIn("Search for an equivalent capability", guide)

    def test_hard_gate_disqualifies_insecure_or_incompatible_resource(self) -> None:
        strong = {
            "functional_suitability": 3,
            "reliability": 3,
            "compatibility": 3,
            "documentation_quality": 3,
            "security": 3,
            "integration_requirements": 3,
            "maintenance_status": 3,
            "execution_efficiency": 3,
        }
        self.assertEqual(score_candidate(strong, hard_gate_failed=False), 24)
        self.assertEqual(score_candidate(strong, hard_gate_failed=True), 0)


if __name__ == "__main__":
    unittest.main()
