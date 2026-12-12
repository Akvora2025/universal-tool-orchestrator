# Google Antigravity Platform Adapter

**Status:** `Supported (v1.0.0)`  
**Target Platform:** Google Antigravity (IDE, Antigravity 2.0 App, and `agy` CLI)

This adapter implements the 9-operation Platform Adapter Contract defined in
[`adapters/README.md`](../README.md) using verified Google Antigravity
discovery, UI, and execution mechanisms.

---

## Contract Implementation

### 1. Discover Installed Skills
Antigravity discovers skills in strict priority order (highest to lowest):
1. **Workspace project**: `.agents/skills/*/SKILL.md` (and `.agent/`, `_agents/`, `_agent/`) walking upward from CWD to the repository root.
2. **Declared workspace configs**: `.agents/skills.json` (`entries` and `inherits`).
3. **Global user skills**: `~/.gemini/config/skills/*/SKILL.md` and `~/.agents/skills/*/SKILL.md`.
4. **Built-in & plugin-bundled skills**: Listed in the session `<skills>` block (progressive disclosure exposes `name`, `description`, and absolute `SKILL.md` path).

See [`DISCOVERY.md`](./DISCOVERY.md) for the full inspection workflow.

### 2. Inspect Plugin Availability
Use Antigravity's native plugin tools (never read `~/.gemini/config/config.json` directly):
- **`list_plugin_accounts`**: Inspects installed plugins with auth providers (`oauth2`, `api_key`), connection status, powered CLIs, `AGY_ACCOUNT` account names, and `Plugin MCP servers waiting on a sign-in`.
- **`search_marketplace`**: Searches Marketplace plugins and skills (`queries`, `kind`, `limit`) and reports `"installed": true` when already installed.
- **Installed plugin manifests**: Non-secret metadata lives in `~/.gemini/config/plugins/<dir>/plugin.json` (and `.antigravity-plugin/plugin.json` or `.gemini-plugin/plugin.json` where applicable).
- **Language Server RPC caveat**: While `GetAllPlugins` over `ANTIGRAVITY_LS_ADDRESS` is documented in Antigravity's built-in `plugin` skill, sandboxed terminal sessions may block HTTP requests to that local port (e.g., `Port <port> not allowed for HTTP`). Always fall back to `list_plugin_accounts`, `search_marketplace`, session context, and filesystem manifest inspection when `lsrpc` is unreachable.

### 3. Discover MCP Servers
- **Active servers & tool names**: Exposed directly in the session `<mcp_servers>` block (grouped into `Eager:` and `Lazy:` tools).
- **Configuration locations**: `~/.gemini/config/mcp_config.json` (global) and `plugins/<dir>/mcp_config.json` (plugin-scoped). Inspect server names only if needed; never print or copy `env` credentials.

### 4. Inspect Available Tools
- **Tool schemas**: Read `<appDataDir>/mcp/<serverName>/<toolName>.json` (on Windows, `%USERPROFILE%\.gemini\antigravity\mcp\<serverName>\<toolName>.json`; on macOS/Linux, `~/.gemini/antigravity/mcp/<serverName>/<toolName>.json`).
- **Server guidance**: Read `<appDataDir>/mcp/<serverName>/instructions.md` when present before invoking tools on that server.

### 5. Load Skills
- Read only the candidate `SKILL.md` first using `read_file`.
- Load files under `references/`, `scripts/`, `examples/`, or `resources/` on demand only when required by the active step.

### 6. Invoke Supported Capabilities
- **Native tools**: `read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_task`.
- **MCP tools**: `call_mcp_tool` (plus `list_resources` / `read_resource` for MCP resources).
- **Plugin CLIs**: Run via `run_command`; when multiple accounts exist for a provider, prefix with `AGY_ACCOUNT=<account>` using the account identifier returned by `list_plugin_accounts`.

### 7. Handle Permissions
- Respect Antigravity user rules (`<user_rules>`), workspace rules (`AGENTS.md`, `GEMINI.md`), tool execution policies, terminal sandbox boundaries, and file/internet access settings.
- Never call restricted Language Server mutation RPCs (`JetboxWriteState`, `DeletePlugin`, `InstallCustomization`) from `run_command` and never edit `~/.gemini/config/config.json`.

### 8. Guide Installation and Authentication
- **Install missing Marketplace plugin (Case C)**: Look up exact `catalog-id` via `search_marketplace`, explain why it is needed, and emit `<plugin-card catalog-id="<id>"></plugin-card>` on its own line so the user can install with one click.
- **Authenticate disconnected plugin (Case B)**: Explain why auth is needed. Direct the user to sign in via the Plugins Manager, or emit `<plugin-card catalog-id="<id>"></plugin-card>` on its own line when `list_plugin_accounts` or a tool error explicitly instructs it, then stop and re-verify after sign-in.
- **Enable, disable, or uninstall installed plugin**: Emit `[<name>](customization://<dir>)` keyed on the install directory `<dir>` (not `plugin.json`'s `name`). Never emit `plugin://` links.

### 9. Verify Execution
- Verify code changes via `run_command` (unit tests, linters, static analyzers, builds).
- Verify live web UI via the user's prioritized browser workflow (respecting user rules) or `browser` subagent / `playwright` / `chrome_devtools` MCP.
- Verify mobile UI via `mobile` MCP or `flutter_dart-mcp-server` MCP (`analyze_files`, `get_runtime_errors`).
- Report only directly observed outputs and verified statuses.

---

## Included Utilities

- [`DISCOVERY.md`](./DISCOVERY.md) — Step-by-step Antigravity discovery playbook.
- [`adapter.json`](./adapter.json) — Machine-readable Antigravity adapter manifest.
- [`scripts/inspect_inventory.py`](./scripts/inspect_inventory.py) — Dependency-free, read-only local inventory inspector (scans skills, plugin metadata, and MCP schema names without reading secrets).

## Update & Upgrade Integration (Antigravity)

Antigravity skills do not run an independent background update daemon. Instead,
update checks run on demand via `run_command` when shell access is permitted:

- **On-invoke check (cached 24h):** `python update_checker.py --auto --json`
- **Manual check:** `python update_checker.py --force --json`
- **Current version & settings:** `python update_checker.py --status --json`
- **Upgrade (with user approval):** `python upgrade.py --json`
- **Rollback to previous version:** `python upgrade.py --rollback --json`

If sandboxed network rules block outbound HTTPS to `api.github.com`, report the
limitation and direct the user to run the check manually or inspect
`https://github.com/Akvora2025/universal-tool-orchestrator/releases`.
