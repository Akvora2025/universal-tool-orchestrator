# Installation Guide

This guide covers installing **Akvora Universal Tool Orchestrator** on **Google Antigravity** (v1.0.0 supported platform).

## Prerequisites

- Google Antigravity (IDE, Antigravity 2.0 desktop app, or `agy` CLI)
- Optional (for running the test suite or local inventory helper): Python 3.10+

---

## Option 1: Workspace-Level Installation (Team / Project Scope)

Workspace installation uses Antigravity's `.agents/` discovery mechanism so the orchestrator activates automatically for anyone working in the project.

### Method A: Directly Using This Repository

Open `akvora-universal-tool-orchestrator` in Antigravity. The included [`.agents/skills.json`](../.agents/skills.json) registers `skills/universal-tool-orchestrator/` automatically.

### Method B: Adding to Any Existing Project

Copy `skills/universal-tool-orchestrator/` into your project's `.agents/skills/` folder:

```text
your-project/
└── .agents/
    └── skills/
        └── universal-tool-orchestrator/
            ├── SKILL.md
            └── references/
```

Or keep the skill in a shared directory (e.g., `tools/agents/skills/universal-tool-orchestrator/`) and register it via `.agents/skills.json`:

```json
{
  "entries": [
    { "path": "tools/agents/skills" }
  ]
}
```

---

## Option 2: Global User Installation (All Workspaces)

Copy `skills/universal-tool-orchestrator/` to your global Antigravity skills root:

- **Windows (PowerShell):**
  ```powershell
  Copy-Item -Recurse -Force ".\skills\universal-tool-orchestrator" "$env:USERPROFILE\.gemini\config\skills\universal-tool-orchestrator"
  ```
- **macOS / Linux:**
  ```bash
  mkdir -p ~/.gemini/config/skills
  cp -R ./skills/universal-tool-orchestrator ~/.gemini/config/skills/universal-tool-orchestrator
  ```

Antigravity automatically discovers `~/.gemini/config/skills/*/SKILL.md` across all projects. Note that workspace-level skills override global skills of the same name.

---

## Verification

1. **Verify local discovery with the Antigravity inventory helper:**
   ```bash
   python adapters/antigravity/scripts/inspect_inventory.py --workspace .
   ```
   Confirm `universal-tool-orchestrator` appears under `"skills"`.

2. **Verify in Antigravity:**
   Start a new conversation in the workspace and verify that `universal-tool-orchestrator` is listed among available skills and responds to outcome-driven prompts (see [`USAGE.md`](./USAGE.md)).

3. **Run the repository test suite:**
   ```bash
   python -m unittest discover -s tests -v
   ```
