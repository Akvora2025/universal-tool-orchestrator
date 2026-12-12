# Resource Discovery

This document explains how **Akvora Universal Tool Orchestrator** discovers capabilities safely without hardcoding assumptions.

## Portable Discovery Model

Every environment exposes up to four capability layers:

1. **Native Agent Tools**: File I/O, search, shell execution, subagents, web search.
2. **Plugins / Extensions**: Bundled skills, rules, hooks, CLIs, and MCP servers, each with an installation and authentication state.
3. **Skills**: Modular `SKILL.md` runbooks discovered across workspace, global, and built-in scopes.
4. **MCP Servers & Individual Tools**: External tool servers inspected at the **individual tool schema** level.

## Antigravity Discovery Details

In Google Antigravity, the adapter inspects:

| Resource Layer | Primary Mechanism | Fallback / Notes |
|---|---|---|
| **Built-in & Plugin Skills** | Session `<skills>` block | Read full `SKILL.md` via `read_file` before selecting |
| **Workspace Skills** | `.agents/skills/*/SKILL.md` & `.agents/skills.json` | Walks upward from CWD to repository root |
| **Global Skills** | `~/.gemini/config/skills/*/SKILL.md`, `~/.agents/skills/*/SKILL.md` | Lower precedence than workspace skills |
| **Installed Plugin Auth** | `list_plugin_accounts` | Reports provider, auth status, CLIs, `AGY_ACCOUNT`, and pending MCP sign-ins |
| **Marketplace Catalog** | `search_marketplace` | Returns exact `catalog-id` and `"installed"` status |
| **MCP Tool Schemas** | `<appDataDir>/mcp/<server>/<tool>.json` | Also check `instructions.md` in the server directory |
| **Local Plugin Metadata** | `plugin.json` in `.agents/plugins/` or `~/.gemini/config/plugins/` | Never read `~/.gemini/config/config.json` |

### Language Server RPC Caveat

Antigravity's built-in `plugin` skill documents `GetAllPlugins` over `ANTIGRAVITY_LS_ADDRESS`. However, inside sandboxed terminal sessions, HTTP connections to that local port can be blocked (`Port <port> not allowed for HTTP`). The Antigravity adapter treats `lsrpc` as optional and relies on `list_plugin_accounts`, `search_marketplace`, session context, and sanitized filesystem inspection as primary mechanisms.
