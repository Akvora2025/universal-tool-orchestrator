# Akvora Universal Tool Orchestrator

**Discover. Evaluate. Select. Orchestrate.**

An open-source, portable resource discovery and intelligent orchestration system for AI coding agents. Users describe *what* they want to build; **Akvora Universal Tool Orchestrator** dynamically inspects available plugins, skills, MCP server tools, and native agent capabilities to determine *how* to execute—safely, transparently, and without forcing users to memorize tool ecosystems.

- **Version:** `1.0.0` (tracked in [`version.json`](./version.json))
- **Repository:** `https://github.com/Akvora2025/universal-tool-orchestrator`
- **License:** MIT
- **Initial Target Platform:** Google Antigravity
- **Maintainer:** Akvora Technology Solutions

---

## Why This Exists

Modern AI coding agents have access to dozens of plugins, external skills, and MCP servers—yet most sessions suffer from one of two failures:

1. **Tool blindness**: The agent ignores installed skills, overlooks specialized MCP tools, or guesses commands instead of inspecting schemas and `SKILL.md` workflows.
2. **Setup friction**: When a task requires an uninstalled plugin or disconnected OAuth account, the agent either stalls with vague errors or tries fragile workarounds instead of guiding the user cleanly through official setup.

**Akvora Universal Tool Orchestrator** acts as an intelligent resource-selection and coordination layer between the user's goal and the agent's live tool ecosystem.

---

## How It Works

```mermaid
flowchart TD
    U["User Request (Desired Outcome)"] --> T["Task Understanding Engine"]
    T --> D["Capability Discovery Engine"]
    D --> E["Resource Evaluation Engine (8 Criteria)"]
    E --> S["Resource Selection & Conflict Resolution"]
    S --> P["Execution Planning Engine"]
    P --> M["Permission & Dependency Manager (Cases A–D)"]
    M -->|Setup Needed| G["User-Approved Install / Auth Prompt"]
    G --> M
    M -->|Ready| X["Execution Coordination"]
    X --> V["Verification Engine"]
    V -->|Next Phase / Pivot| D
    V -->|Verified| R["Final Result"]
```

For multi-phase projects (such as full-stack web apps or mobile apps), resource selection is **dynamic**: capabilities are reassessed when transitioning across Planning, UI/UX, Backend, Frontend, Testing, and Deployment phases.

---

## Supported Platforms

| Platform | Status | Adapter |
|---|---|---|
| **Google Antigravity** (IDE, App 2.0, `agy` CLI) | **Supported (v1.0.0)** | [`adapters/antigravity/`](./adapters/antigravity/README.md) |
| **Claude Code** | **Planned** | — |
| **OpenAI Codex** | **Planned** | — |
| **Cursor** | **Planned** | — |

Platform support is declared only after an adapter is implemented and verified against the real host environment. See [`docs/COMPATIBILITY.md`](./docs/COMPATIBILITY.md) and [`adapters/template/`](./adapters/template/README.md).

---

## Installation (Google Antigravity)

### Option 1: Workspace Discovery (Recommended for Projects)

This repository includes [`.agents/skills.json`](./.agents/skills.json), which registers `skills/universal-tool-orchestrator/` automatically whenever the project is opened in Antigravity.

To add it to another workspace, either copy `skills/universal-tool-orchestrator/` into `<your-project>/.agents/skills/universal-tool-orchestrator/` or reference it in `<your-project>/.agents/skills.json`.

### Option 2: Global User Installation

Copy `skills/universal-tool-orchestrator/` into your global Antigravity skills directory:

- **Windows:** `%USERPROFILE%\.gemini\config\skills\universal-tool-orchestrator\`
- **macOS / Linux:** `~/.gemini/config/skills/universal-tool-orchestrator/`

See [`docs/INSTALLATION.md`](./docs/INSTALLATION.md) for detailed instructions and verification steps.

---

## Usage

Describe the outcome you want—no tool names required:

- *"Build a modern full-stack website with user authentication."*
- *"Build a Flutter application with login and automated widget/integration tests."*
- *"Create a promotional product video with kinetic typography and voiceover."*

Before major execution, the orchestrator reports:

1. **Task Analysis** — Objective, required capabilities, and expected output.
2. **Selected Resources** — Only verified plugins, skills, and MCP tools with clear responsibilities.
3. **Setup Requirements** — Any missing plugin installation, OAuth/API key connection, or `"All required resources are available. No additional setup is required."`

See [`docs/USAGE.md`](./docs/USAGE.md) and [`examples/`](./examples/web-development.md).

---

## Key Capabilities

### Intelligent Plugin Setup (Cases A–D)
Distinguishes between:
- **Case A — Installed & Authenticated:** Proceeds immediately.
- **Case B — Installed, Missing Auth:** Explains why auth is required, guides the user through the official authorization flow (Plugins Manager or in-chat card when requested), verifies connection, and resumes.
- **Case C — Available, Not Installed:** Verifies exact ID in the Marketplace catalog, explains why it is needed, displays `<plugin-card catalog-id="...">` for explicit user approval, verifies installation, and resumes.
- **Case D — Unavailable:** Searches for reliable alternatives among installed skills, MCP tools, or native capabilities and documents any remaining limitations.

### Skill & MCP Selection
- **Skills:** Discovered by priority (workspace > global > built-in), read in full (`SKILL.md`) before selection, and scoped to the smallest non-overlapping set.
- **MCP Tools:** Inspected at the **individual tool schema** level (`<appDataDir>/mcp/<server>/<tool>.json` and `instructions.md`), rather than enabling servers blindly by name.

---

## Repository Structure

```text
akvora-universal-tool-orchestrator/
├── .agents/skills.json                  # Workspace skill registration for Antigravity
├── version.json                         # Centralized SemVer & release manifest
├── update_checker.py                    # Cached GitHub Releases update checker
├── upgrade.py                           # Safe transactional upgrader & rollback CLI
├── updater/                             # SemVer, GitHub API, manifest & config modules
├── skills/universal-tool-orchestrator/  # Portable core skill + reference guides
├── adapters/                            # Platform adapter contract, Antigravity adapter, template
├── docs/                                # Architecture, installation, usage, compatibility, roadmap
├── examples/                            # Practical domain walkthroughs
├── tests/                               # Automated discovery, evaluation, selection & updater tests
├── README.md
├── UPDATE.md                            # Update, upgrade, customization & rollback guide
├── LICENSE                              # MIT License
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
└── CHANGELOG.md
```

---

## Running Validation Tests

Requires Python 3.10+ (uses standard library only, zero external dependencies):

```bash
python -m unittest discover -s tests -v
```

---

## Contributing

Contributions are welcome—especially new platform adapters, discovery improvements, evaluation refinements, and domain walkthroughs. See [`CONTRIBUTING.md`](./CONTRIBUTING.md), [`docs/CONTRIBUTING-GUIDE.md`](./docs/CONTRIBUTING-GUIDE.md), and [`SECURITY.md`](./SECURITY.md).

---

## Developed and Maintained by Akvora

**Akvora Technology Solutions**  
Open-source AI developer productivity project.  
Released under the [MIT License](./LICENSE).
