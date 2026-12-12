# Architecture

**Akvora Universal Tool Orchestrator** is built around a clean boundary between a **portable orchestration core** and **platform adapters**.

> *"Discover. Evaluate. Select. Orchestrate."*

## Architectural Goals

1. **Outcome-driven execution**: Users state *what* they want built or solved; the orchestrator determines *how* to execute using the best available resources.
2. **Zero hardcoded inventories**: Capabilities are discovered dynamically from the active environment instead of assuming fixed plugins, skills, or MCP servers.
3. **Portability by separation**: Core orchestration rules live in `skills/universal-tool-orchestrator/`, while host-specific discovery, UI cards, and tool invocation rules live in `adapters/<platform>/`.
4. **Consent & security first**: Missing installations or expired credentials trigger transparent, user-approved setup flows—never silent installs, guessed URLs, or credential scraping.

## Core Pipeline

```mermaid
flowchart TD
    A["User Request"] --> B["Task Understanding Engine"]
    B --> C["Capability Discovery Engine"]
    C --> D["Resource Evaluation Engine"]
    D --> E["Resource Selection Engine"]
    E --> F["Execution Planning Engine"]
    F --> G["Permission & Dependency Manager"]
    G -->|Ready| H["Execution Coordination"]
    G -->|Missing Plugin / Auth| G1["Guided User Setup & Re-verify"]
    G1 --> G
    H --> I["Verification Engine"]
    I -->|Gaps or Next Phase| C
    I -->|Verified| J["Final Result"]
```

### Pipeline Stages

| Stage | Component | Responsibility |
|---|---|---|
| 1 | **Task Understanding Engine** | Parses objective, deliverables, tech stack, required operations, complexity, project phases, and quality/security expectations. |
| 2 | **Capability Discovery Engine** | Queries the active Platform Adapter to inspect installed/available plugins, local/global/built-in skills, MCP servers & tool schemas, and native agent capabilities. |
| 3 | **Resource Evaluation Engine** | Scores candidate resources across 8 criteria: functional suitability, reliability, compatibility, documentation quality, security, integration requirements, maintenance status, and execution efficiency. |
| 4 | **Resource Selection Engine** | Resolves conflicts, removes redundant tools, respects user/project precedence rules, and chooses the smallest effective resource set. |
| 5 | **Execution Planning Engine** | Maps each selected resource to an explicit responsibility and determines whether the task is single-step or multi-phase. |
| 6 | **Permission & Dependency Manager** | Classifies plugin readiness (Cases A–D), checks CLI/runtime prerequisites, and guides user-approved setup or fallback selection. |
| 7 | **Execution Coordination** | Follows loaded `SKILL.md` workflows, MCP `instructions.md`, and native tools while reassessing resource needs at phase transitions. |
| 8 | **Verification Engine** | Validates outputs against original requirements via tests, builds, runtime checks, or live browser/device inspection. |
| 9 | **Final Result** | Delivers verified artifacts and reports only directly observed outcomes and honest limitations. |

## Portable Core vs. Platform Adapters

```mermaid
flowchart LR
    subgraph Core["Portable Core (skills/universal-tool-orchestrator/)"]
        S["SKILL.md"]
        R["8 Reference Guides"]
    end

    subgraph Contract["Adapter Contract (adapters/README.md)"]
        C1["Skills Discovery & Loading"]
        C2["Plugin Status & Setup"]
        C3["MCP Tool Schema Inspection"]
        C4["Permissions & Verification"]
    end

    subgraph Adapters["Platform Adapters (adapters/)"]
        AGY["Antigravity Adapter (Supported v1.0.0)"]
        TPL["Adapter Template (Scaffold)"]
        FUT["Claude Code / Codex / Cursor (Planned)"]
    end

    Core --> Contract
    Contract --> Adapters
```

### Why Separate the Core from Adapters?

Different AI coding agents expose skills, plugins, MCP configs, and approval prompts differently:

- Some inject a skill index into the session prompt; others rely on filesystem scanning.
- Some provide interactive in-chat install/auth cards; others require CLI commands or manual config edits.
- Some restrict local RPC ports inside sandboxed terminals.

Keeping the orchestration methodology portable ensures that improvements to evaluation criteria, conflict resolution, security rules, and multi-phase planning benefit every adapter without rewriting core logic.

## Update & Upgrade Architecture

The update system (`updater/`, `update_checker.py`, `upgrade.py`, and `version.json`) is designed as a portable, dependency-free lifecycle layer:

```mermaid
flowchart LR
    U["update_checker.py"] -->|"24h Cache / HTTPS GET"| GH["GitHub Releases API (Public)"]
    U -->|"SemVer Compare"| R["Update Report (on_invoke / manual / disabled)"]
    R -->|"User Approves"| UP["upgrade.py"]
    UP -->|"HTTPS + SHA-256 + Safe Extract"| ST["Staging & Conflict Check"]
    ST -->|"Backup Product Files"| BK["~/.akvora/.../backups/latest/"]
    ST -->|"Preserve User Files"| IN["Target Install Dir"]
    IN -->|"Verify version.json & SKILL.md"| OK["Complete"]
    IN -->|"Verification Failed"| RB["Automatic Rollback from Backup"]
```

- **Version source of truth:** `version.json` (synced with `skills/universal-tool-orchestrator/version.json` and validated by tests).
- **User state isolation:** Config, 24-hour cache, and single-previous-version backup live in `~/.akvora/universal-tool-orchestrator/`, outside product-managed files.
- **No background daemon assumption:** On Antigravity, checks run on skill invocation when shell execution is available, or via explicit user request.
