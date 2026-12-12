# Platform Compatibility

**Akvora Universal Tool Orchestrator** uses a portable core paired with platform-specific adapters. A platform is listed as **Supported** only after an adapter has been implemented and verified against the real environment.

## Compatibility Matrix

| Platform | Version / Surface | Status | Adapter | Verification Scope |
|---|---|---|---|---|
| **Google Antigravity** | IDE, App 2.0, `agy` CLI | **Supported (v1.0.0)** | [`adapters/antigravity/`](../adapters/antigravity/README.md) | Skill discovery, `list_plugin_accounts`, `search_marketplace`, MCP schema inspection, `.agents/skills.json`, inventory script, and scenario tests. |
| **Claude Code** | CLI / IDE | **Planned** | — | Not yet implemented or tested. |
| **OpenAI Codex** | CLI / Cloud | **Planned** | — | Not yet implemented or tested. |
| **Cursor** | IDE | **Planned** | — | Not yet implemented or tested. |

## Portability Guarantees & Boundaries

### Portable Across All Adapters (`skills/universal-tool-orchestrator/`)
- 9-stage orchestration pipeline
- 8-criteria resource evaluation rubric
- 4-state plugin setup state machine (Cases A–D)
- Skill `SKILL.md`-first selection rules
- Tool-level MCP schema inspection checklist
- Precedence & conflict-resolution rules
- Dynamic multi-phase orchestration model
- Cross-cutting security & untrusted-data policies
- SemVer parsing, GitHub Releases update checking, and transactional upgrade/rollback (`updater/`, `update_checker.py`, `upgrade.py`)

### Platform-Specific (`adapters/<platform>/`)
- Skill root directories and `skills.json` / manifest formats
- Plugin account/auth inspection APIs and CLI env vars
- Marketplace or registry search tools
- Install/auth UI markup (e.g., Antigravity `<plugin-card>` and `customization://<dir>` links)
- MCP configuration and schema storage paths
- Sandbox and permission boundaries
