#!/usr/bin/env python3
"""Sanitized, read-only Antigravity resource inventory inspector.

Discovers workspace/global skills, non-secret plugin manifests, and MCP tool
schema names without reading config.json, credentials, or environment secrets.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any


def parse_skill_frontmatter(skill_md: Path) -> dict[str, str]:
    """Extract basic YAML frontmatter fields (name, description) safely."""
    try:
        text = skill_md.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}

    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}

    meta: dict[str, str] = {}
    current_key: str | None = None
    buffer: list[str] = []

    for line in lines[1:]:
        stripped = line.strip()
        if stripped == "---":
            if current_key is not None:
                meta[current_key] = " ".join(buffer).strip()
            break
        if not line.startswith((" ", "\t")) and ":" in line:
            if current_key is not None:
                meta[current_key] = " ".join(buffer).strip()
            key, val = line.split(":", 1)
            current_key = key.strip()
            cleaned = val.strip()
            buffer = [] if cleaned in (">-", ">", "|-", "|", "") else [cleaned.strip("\"'")]
        elif current_key is not None and stripped:
            buffer.append(stripped.strip("\"'"))

    return meta


def scan_skill_dir(skills_root: Path, scope: str) -> list[dict[str, Any]]:
    """Scan a skills/ directory one level deep for SKILL.md files."""
    if not skills_root.is_dir():
        return []

    found: list[dict[str, Any]] = []
    for entry in sorted(skills_root.iterdir()):
        if not entry.is_dir():
            continue
        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            continue
        fm = parse_skill_frontmatter(skill_md)
        found.append(
            {
                "name": fm.get("name") or entry.name,
                "directory": entry.name,
                "scope": scope,
                "description": fm.get("description", ""),
                "path": str(skill_md),
            }
        )
    return found


def scan_skills_json(config_path: Path, workspace: Path, scope: str) -> list[dict[str, Any]]:
    """Resolve local entries declared in a skills.json file."""
    if not config_path.is_file():
        return []
    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []

    results: list[dict[str, Any]] = []
    for entry in data.get("entries", []):
        raw_path = entry.get("path")
        if not isinstance(raw_path, str):
            continue
        resolved = Path(os.path.expanduser(raw_path))
        if not resolved.is_absolute():
            resolved = (workspace / resolved).resolve()
        results.extend(scan_skill_dir(resolved, scope))
    return results


def scan_plugins_dir(plugins_root: Path, scope: str) -> list[dict[str, Any]]:
    """Read non-secret plugin.json metadata from a plugins/ directory."""
    if not plugins_root.is_dir():
        return []

    plugins: list[dict[str, Any]] = []
    for entry in sorted(plugins_root.iterdir()):
        if not entry.is_dir():
            continue
        manifest = entry / "plugin.json"
        if not manifest.is_file():
            continue
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = {}
        plugins.append(
            {
                "dir": entry.name,
                "name": data.get("name", entry.name),
                "description": data.get("description", ""),
                "version": data.get("version"),
                "disabledByDefault": bool(data.get("disabled", False)),
                "scope": scope,
                "hasSkills": (entry / "skills").is_dir(),
                "hasMcpConfig": (entry / "mcp_config.json").is_file(),
            }
        )
    return plugins


def scan_mcp_schemas(mcp_root: Path) -> list[dict[str, Any]]:
    """List MCP servers and available tool schema names under appDataDir/mcp."""
    if not mcp_root.is_dir():
        return []

    servers: list[dict[str, Any]] = []
    for server_dir in sorted(mcp_root.iterdir()):
        if not server_dir.is_dir():
            continue
        tools = sorted(p.stem for p in server_dir.glob("*.json"))
        servers.append(
            {
                "server": server_dir.name,
                "toolCount": len(tools),
                "tools": tools,
                "hasInstructions": (server_dir / "instructions.md").is_file(),
            }
        )
    return servers


def collect_inventory(
    workspace: Path,
    home_dir: Path | None = None,
    app_data_dir: Path | None = None,
) -> dict[str, Any]:
    """Collect sanitized inventory across skills, plugins, and MCP schemas."""
    home = home_dir or Path.home()
    agy_app_data = app_data_dir or (home / ".gemini" / "antigravity")

    skills: list[dict[str, Any]] = []
    for dot_name in (".agents", ".agent", "_agents", "_agent"):
        dot_dir = workspace / dot_name
        skills.extend(scan_skill_dir(dot_dir / "skills", "workspace"))
        skills.extend(scan_skills_json(dot_dir / "skills.json", workspace, "workspace-config"))

    skills.extend(scan_skill_dir(home / ".gemini" / "config" / "skills", "global-gemini"))
    skills.extend(scan_skill_dir(home / ".agents" / "skills", "global-agents"))

    plugins: list[dict[str, Any]] = []
    plugins.extend(scan_plugins_dir(workspace / ".agents" / "plugins", "workspace"))
    plugins.extend(scan_plugins_dir(home / ".gemini" / "config" / "plugins", "global"))

    mcp_servers = scan_mcp_schemas(agy_app_data / "mcp")

    return {
        "adapter": "antigravity",
        "workspace": str(workspace),
        "skills": skills,
        "plugins": plugins,
        "mcpServers": mcp_servers,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect sanitized Antigravity skills, plugins, and MCP tool schemas."
    )
    parser.add_argument(
        "--workspace",
        default=".",
        help="Path to the target workspace root (default: current directory).",
    )
    args = parser.parse_args()
    inventory = collect_inventory(Path(args.workspace).resolve())
    print(json.dumps(inventory, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
