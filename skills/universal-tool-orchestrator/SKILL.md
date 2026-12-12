---
name: universal-tool-orchestrator
description: >-
  Akvora Universal Tool Orchestrator: domain-independent orchestration skill
  that analyzes any user task, discovers available plugins, skills, MCP tools,
  and native capabilities through the active platform adapter, evaluates and
  selects the minimal effective toolset, guides user-approved plugin setup or
  authentication, coordinates multi-phase execution, and verifies results. Use
  whenever starting any non-trivial task, multi-domain project, or when the
  optimal resources should be chosen automatically without the user naming tools.
---

# Akvora Universal Tool Orchestrator

> *"Discover. Evaluate. Select. Orchestrate."*

## Purpose

The user states **what** outcome they want. This orchestrator determines **how**
to achieve it by discovering, evaluating, selecting, and coordinating the best
available resources across four layers:

1. **Plugins & Integrations** (installed, unauthenticated, catalog-available, or unavailable).
2. **Agent Skills** (workspace, user/global, and built-in `SKILL.md` workflows).
3. **MCP Servers & Individual Tools** (inspected at tool-schema level).
4. **Native Agent Capabilities** (file, search, shell, and subagent primitives—used directly whenever external tools add unnecessary overhead).

This skill is **domain-independent** and **portable**. Host-specific discovery,
UI cards, and permission commands live in the active platform adapter (for
Google Antigravity, see [Antigravity Adapter](../../adapters/antigravity/README.md)).

## Reference Library (Load On Demand)

Read only the reference files needed for the current decision:

- [Resource Discovery](./references/resource-discovery.md) — Inspecting plugins, skills, MCP schemas, and native capabilities.
- [Resource Evaluation](./references/resource-evaluation.md) — Scoring candidates across the 8 suitability criteria.
- [Plugin Installation & Auth](./references/plugin-installation.md) — Handling Cases A–D with explicit user consent.
- [Skill Selection](./references/skill-selection.md) — Reading `SKILL.md`, resolving dependencies, and avoiding bloat.
- [MCP Selection](./references/mcp-selection.md) — Tool-level schema inspection, invocation checks, and fallbacks.
- [Conflict Resolution](./references/conflict-resolution.md) — Precedence hierarchy, deduplication, and dependency conflicts.
- [Project Orchestration](./references/project-orchestration.md) — Dynamic phase-by-phase reevaluation for multi-phase work.
- [Update & Upgrade Management](./references/update-management.md) — Version checks, release notifications, safe upgrades, and rollback.
- [Security & Trust Boundaries](./references/security.md) — Credential hygiene, consent rules, and untrusted-output defense.

## Core Orchestration Pipeline

Follow this sequence for every non-trivial task. For trivial 1–2 step lookups
where native tools suffice, skip heavy reporting and execute directly.

### 1. Understand the Request

Identify before selecting tools or writing code:

- **Objective & Deliverable**: What does "done" look like?
- **Technologies & Domain**: Languages, frameworks, services, or file types involved.
- **Required Operations**: Code generation, UI/UX, DB, API, browser/mobile testing, media, research, or deployment.
- **Scope & Complexity**: Single-step task vs. multi-phase project.
- **Quality & Security Bar**: Verification, accessibility, performance, and permission requirements.

Ask clarifying questions **only** when user requirements or preferences are genuinely ambiguous—never ask the user which plugin, skill, or MCP tool to pick.

### 2. Discover Available Capabilities

Inspect the live environment via the active platform adapter (see
[Resource Discovery](./references/resource-discovery.md)):

- **Native capabilities**: Check whether built-in file, search, terminal, or web tools already satisfy part or all of the task reliably.
- **Plugins**: Inspect installed plugins, authentication state, and catalog availability for missing capabilities.
- **Skills**: Scan available skill inventories (project > global > built-in) and read candidate `SKILL.md` files before selecting.
- **MCP servers**: Inspect active servers and read individual tool schemas and server instructions—never select an MCP server by name alone.

Report any inspection limitation honestly rather than guessing status.

### 3. Evaluate, Resolve Conflicts, & Select

Score candidate resources using the 8 criteria in
[Resource Evaluation](./references/resource-evaluation.md) and apply
[Conflict Resolution](./references/conflict-resolution.md):

- Select the **smallest effective set** of complementary resources.
- Prefer installed, verified, official, and project-local resources over generic or unverified alternatives.
- Avoid loading overlapping skills or full MCP servers when specific tools suffice.

### 4. Resolve Permissions, Dependencies, & Plugin Setup

For every required plugin or integration, follow Cases A–D in
[Plugin Installation & Auth](./references/plugin-installation.md):

- **Case A (Installed & Authenticated)**: Proceed directly.
- **Case B (Installed, Missing Auth)**: Explain why auth is needed, present the platform's supported authorization route, wait for completion, verify connection, and resume.
- **Case C (Available, Not Installed)**: Confirm availability in the catalog, explain why it is needed, present the supported install prompt, obtain explicit user approval, verify installation, and resume.
- **Case D (Unavailable)**: Search for reliable alternatives across installed skills, MCP tools, other plugins, or native capabilities; explain any remaining gap.

### 5. Present Concise Pre-Execution Report

Before significant execution, present this exact concise structure:

```markdown
## Task Analysis
- **Objective:** <concise goal>
- **Required capabilities:** <capabilities needed>
- **Expected output:** <deliverable>

## Selected Resources
| Category | Resource | Responsibility |
|---|---|---|
| Plugin | <verified plugin> | <purpose> |
| Skill | <verified skill> | <purpose> |
| MCP | <verified server / tool> | <purpose> |

## Setup Requirements
- <missing plugins, missing auth, dependencies, permissions — or "All required resources are available. No additional setup is required.">
```

List **only** resources verified in the live environment. Omit unused categories or note `"Native tools"` when no external plugin/MCP is needed.

### 6. Execute, Reevaluate Across Phases, & Verify

Follow [Project Orchestration](./references/project-orchestration.md):

1. Execute following all mandatory rules in loaded `SKILL.md` and MCP instructions.
2. On multi-phase projects, **reevaluate** resource selection whenever transitioning to a new phase (e.g., Planning → UI/UX → Backend → Frontend → Testing → Deployment). Do not force extra phases onto small tasks.
3. Verify results against the original user objective (tests, builds, lints, or live UI checks) before reporting completion.
4. Report only directly observed files, symbols, commands, and test outcomes.

## Update Awareness & Lifecycle Commands

Follow [Update & Upgrade Management](./references/update-management.md) when the skill is invoked or when the user asks about versions and updates:

1. **Lightweight invocation check**: Where the host runtime supports running the update checker, inspect the cached update status (24-hour default TTL) without pretending an independent background daemon exists. If offline or disabled, proceed directly with the user's task.
2. **Non-intrusive notification**: If a newer eligible release is found, display:
   - Installed version and latest version
   - Concise summary of the actual GitHub release notes
   - Ask whether the user wants to upgrade now; if they decline, continue their requested task immediately.
3. **Natural-language lifecycle commands**: Interpret and execute equivalent requests via the platform adapter:
   - `Check for updates` / `Show release notes`
   - `Update Akvora Universal Tool Orchestrator`
   - `Show current version`
   - `Change update channel` (`stable` or `prerelease`)
   - `Disable automatic update checks` / `Enable automatic update checks`
   - `Rollback to previous version`

Never overwrite user-customized files silently, never require GitHub credentials for public release checks, and never use destructive Git commands (`git reset --hard`, force-push) during upgrades.
