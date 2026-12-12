# Platform Adapters

**Akvora Universal Tool Orchestrator** separates its portable orchestration methodology (`skills/universal-tool-orchestrator/`) from host-specific discovery, permission, and execution mechanisms (`adapters/`).

## Design Rules

1. **Zero platform lock-in in the core**: Core orchestration rules describe *what* must be discovered, evaluated, resolved, and verified—never hardcoding host-specific APIs, UI markup, or directory paths as universal assumptions.
2. **Explicit capability declarations**: Every adapter must declare which discovery and lifecycle operations are natively supported, partially supported, or unavailable on its target agent.
3. **Honest status reporting**: Only platforms with an implemented and verified adapter may be marked as **Supported**. Unimplemented platforms remain **Planned** regardless of whether a template exists.

## Platform Adapter Contract

Every platform adapter must define concrete, verified procedures for these nine operations:

| # | Contract Operation | Required Specification |
|---|---|---|
| 1 | **Discover installed skills** | Priority-ordered skill roots, manifest formats, and progressive-disclosure triggers. |
| 2 | **Inspect plugin availability** | How to distinguish installed/authenticated, installed/unauthenticated, catalog-available, and unavailable plugins. |
| 3 | **Discover MCP servers** | Where configured MCP servers are declared and how active/healthy status is determined. |
| 4 | **Inspect available tools** | How to inspect individual tool descriptions, parameter schemas, and server-level instructions without loading unused schemas. |
| 5 | **Load skills** | How to read `SKILL.md` and referenced sub-files (`references/`, `scripts/`, `examples/`) on demand. |
| 6 | **Invoke supported capabilities** | How native capabilities, skills, plugin CLIs, and MCP tools are executed safely. |
| 7 | **Handle permissions** | How user rules, workspace policies, sandbox limits, and approval prompts are enforced. |
| 8 | **Guide installation & authentication** | Supported UI cards, CLI commands, or official setup routes for missing plugins or expired auth—never bypassing consent. |
| 9 | **Verify execution** | How outputs, exit codes, builds, tests, or live UI states are inspected before declaring completion. |

## Adapter Inventory

| Adapter | Directory | Status | Notes |
|---|---|---|---|
| **Google Antigravity** | [`antigravity/`](./antigravity/README.md) | **Supported (v1.0.0)** | Initial reference implementation with verified Antigravity discovery, plugin card UI, MCP schema inspection, and local inventory helper. |
| **Adapter Template** | [`template/`](./template/README.md) | **Template** | Starting scaffold for contributors implementing new host adapters. |
| **Claude Code** | — | **Planned** | Not implemented yet. |
| **OpenAI Codex** | — | **Planned** | Not implemented yet. |
| **Cursor** | — | **Planned** | Not implemented yet. |

## Adding a New Adapter

1. Copy [`adapters/template/`](./template/README.md) to `adapters/<platform-id>/`.
2. Fill in `adapter.json` and `README.md` using verified host behaviors only.
3. Document known sandbox or inspection limitations honestly.
4. Add compatibility tests under `tests/compatibility/`.
5. Update [`docs/COMPATIBILITY.md`](../docs/COMPATIBILITY.md) only after end-to-end verification passes.
