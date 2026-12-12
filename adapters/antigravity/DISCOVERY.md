# Antigravity Resource Discovery Playbook

This guide details the exact, verified discovery procedures used by the **Google Antigravity** adapter.

## 1. Skill Discovery

Antigravity exposes skills through both session context and filesystem roots:

1. **Session `<skills>` Block**: Lists active skill names, `SKILL.md` paths, and descriptions (including built-in and plugin-provided skills).
2. **Workspace Roots**: Walk upward from the current working directory to the repository root checking:
   - `.agents/skills/*/SKILL.md` (and `.agent/`, `_agents/`, `_agent/`)
   - `.agents/skills.json` (`entries` and `inherits` declarations)
3. **Global Roots**:
   - `~/.gemini/config/skills/*/SKILL.md`
   - `~/.agents/skills/*/SKILL.md`

Always read the target `SKILL.md` before selecting a skill.

## 2. Plugin & Auth Discovery

1. **Call `list_plugin_accounts`**:
   - Returns installed plugins that declare auth providers (`oauth2` or `api_key`), sign-in status, connected identities, powered CLIs, allowed domains/scopes, and `Plugin MCP servers waiting on a sign-in`.
2. **Call `search_marketplace`**:
   - Query 1–3 short keywords (`["figma", "design"]`, `["flutter"]`, `["github"]`).
   - Returns matching `id` (`catalog-id`), `name`, `kind`, `description`, and `"installed": true` when already installed.
3. **Inspect Local Plugin Manifests (Non-Secret)**:
   - Global plugins sit in `~/.gemini/config/plugins/<dir>/`.
   - Workspace plugins sit in `.agents/plugins/<dir>/` or `.agents/plugins.json`.
   - Read only `plugin.json` metadata (`name`, `description`, `version`) and list subdirectories (`skills/`, `rules/`, `agents/`). Never read `~/.gemini/config/config.json`.
4. **Optional `GetAllPlugins` RPC (When Accessible)**:
   - On hosts where `ANTIGRAVITY_LS_ADDRESS` and `ANTIGRAVITY_CSRF_TOKEN` are reachable from shell, `GetAllPlugins` returns plugin metadata.
   - **Known limitation**: Sandboxed `run_command` shells frequently block HTTP access to `ANTIGRAVITY_LS_ADDRESS` (e.g., `Port <port> not allowed for HTTP`). When blocked, do not retry in a loop—rely on `list_plugin_accounts`, `search_marketplace`, session context, and [`scripts/inspect_inventory.py`](./scripts/inspect_inventory.py).

## 3. MCP Server & Tool Discovery

1. **Active Server Inventory**: Read `<mcp_servers>` in the session prompt to see connected servers and their `Eager` / `Lazy` tool names.
2. **Tool Schema Inspection**:
   Read `<appDataDir>/mcp/<serverName>/<toolName>.json` for only the 1–3 tools needed.
3. **Server Instructions**:
   Read `<appDataDir>/mcp/<serverName>/instructions.md` if it exists.

## 4. Local Inventory Helper

Run the sanitized Python inspector when you want a deterministic JSON summary of local skills, non-secret plugin manifests, and MCP schema files:

```bash
python adapters/antigravity/scripts/inspect_inventory.py --workspace .
```

The script strictly excludes secrets, tokens, `config.json`, and `mcp_config.json` `env` blocks.
