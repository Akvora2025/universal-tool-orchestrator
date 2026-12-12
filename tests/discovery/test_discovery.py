"""Discovery tests for Antigravity inventory inspection and domain scenarios."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
INSPECTOR_PATH = REPO_ROOT / "adapters" / "antigravity" / "scripts" / "inspect_inventory.py"

spec = importlib.util.spec_from_file_location("inspect_inventory", INSPECTOR_PATH)
assert spec is not None and spec.loader is not None
inspect_inventory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inspect_inventory)


def match_skills_by_keywords(skills: list[dict], keywords: list[str]) -> list[str]:
    """Return skill names whose name or description matches any keyword."""
    matched: list[str] = []
    for skill in skills:
        haystack = f"{skill.get('name', '')} {skill.get('description', '')}".lower()
        if any(kw.lower() in haystack for kw in keywords):
            matched.append(skill["name"])
    return matched


class DiscoveryTests(unittest.TestCase):
    def test_workspace_registration_discovers_orchestrator_skill(self) -> None:
        with tempfile.TemporaryDirectory() as fake_home:
            inventory = inspect_inventory.collect_inventory(
                workspace=REPO_ROOT,
                home_dir=Path(fake_home),
                app_data_dir=Path(fake_home) / ".gemini" / "antigravity",
            )
        names = [s["name"] for s in inventory["skills"]]
        self.assertIn("universal-tool-orchestrator", names)

    def test_inventory_inspector_never_leaks_config_secrets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ws = root / "workspace"
            home = root / "home"
            app_data = home / ".gemini" / "antigravity"

            # Create secret files that must be ignored
            gemini_cfg = home / ".gemini" / "config"
            gemini_cfg.mkdir(parents=True)
            (gemini_cfg / "config.json").write_text(
                json.dumps({"oauthToken": "SECRET_TOKEN_VALUE_123"}),
                encoding="utf-8",
            )
            (gemini_cfg / "mcp_config.json").write_text(
                json.dumps({"mcpServers": {"demo": {"env": {"API_KEY": "SECRET_KEY_999"}}}}),
                encoding="utf-8",
            )

            # Create legitimate skill, plugin manifest, and MCP tool schema
            ws_skill = ws / ".agents" / "skills" / "custom-web"
            ws_skill.mkdir(parents=True)
            (ws_skill / "SKILL.md").write_text(
                "---\nname: custom-web\ndescription: Web dev workflow.\n---\n# Custom Web\n",
                encoding="utf-8",
            )

            plugin_dir = gemini_cfg / "plugins" / "demo-plugin"
            plugin_dir.mkdir(parents=True)
            (plugin_dir / "plugin.json").write_text(
                json.dumps({"name": "demo-plugin", "description": "Demo plugin"}),
                encoding="utf-8",
            )

            mcp_dir = app_data / "mcp" / "playwright"
            mcp_dir.mkdir(parents=True)
            (mcp_dir / "browser_navigate.json").write_text("{}", encoding="utf-8")
            (mcp_dir / "instructions.md").write_text("# Instructions", encoding="utf-8")

            inventory = inspect_inventory.collect_inventory(ws, home_dir=home, app_data_dir=app_data)
            serialized = json.dumps(inventory)

            self.assertNotIn("SECRET_TOKEN_VALUE_123", serialized)
            self.assertNotIn("SECRET_KEY_999", serialized)
            self.assertEqual([s["name"] for s in inventory["skills"]], ["custom-web"])
            self.assertEqual([p["dir"] for p in inventory["plugins"]], ["demo-plugin"])
            self.assertEqual(inventory["mcpServers"][0]["server"], "playwright")
            self.assertEqual(inventory["mcpServers"][0]["tools"], ["browser_navigate"])
            self.assertTrue(inventory["mcpServers"][0]["hasInstructions"])

    def test_scenario_1_2_3_domain_resource_discovery(self) -> None:
        sample_skills = [
            {"name": "create-a-backend", "description": "Backend API and database architecture."},
            {"name": "clerk-nextjs-patterns", "description": "Next.js authentication with Clerk."},
            {"name": "a11y-debugging", "description": "Accessibility debugging with Chrome DevTools."},
            {"name": "flutter-apply-architecture-best-practices", "description": "Flutter layered app architecture."},
            {"name": "flutter-add-widget-test", "description": "Flutter WidgetTester automated testing."},
            {"name": "remotion-create", "description": "Create a new Remotion video project."},
            {"name": "remotion-render", "description": "Render and export a Remotion video."},
            {"name": "ffmpeg", "description": "Video and audio processing with FFmpeg."},
        ]

        # Test 1: Web development
        web_matches = match_skills_by_keywords(sample_skills, ["backend", "next.js", "auth", "a11y"])
        self.assertIn("create-a-backend", web_matches)
        self.assertIn("clerk-nextjs-patterns", web_matches)

        # Test 2: Flutter development
        flutter_matches = match_skills_by_keywords(sample_skills, ["flutter", "widget"])
        self.assertEqual(
            set(flutter_matches),
            {"flutter-apply-architecture-best-practices", "flutter-add-widget-test"},
        )

        # Test 3: Video creation
        video_matches = match_skills_by_keywords(sample_skills, ["remotion", "video"])
        self.assertIn("remotion-create", video_matches)
        self.assertIn("remotion-render", video_matches)
        self.assertIn("ffmpeg", video_matches)


if __name__ == "__main__":
    unittest.main()
