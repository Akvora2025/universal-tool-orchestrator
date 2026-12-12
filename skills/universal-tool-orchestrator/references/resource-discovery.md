# Resource Discovery

**Stage:** Capability Discovery Engine

Build a live, verified inventory before evaluating or selecting any resource. Never rely on memory or assume a tool exists from a prior session.

## Discovery Order

Inspect capabilities in this order to keep overhead low and avoid unnecessary external tooling:

1. **Native Agent Capabilities**
   - File reading/editing, repository search, shell execution, subagent delegation, and built-in web search.
   - If native tools handle a step reliably without extra setup, prefer them over adding external dependencies.

2. **Installed & Catalog Plugins**
   - Query the active platform adapter's plugin account/status mechanism.
   - Classify each candidate plugin into one of four states:
     1. **Installed & Authenticated**
     2. **Installed, Missing Auth**
     3. **Available in Catalog, Not Installed**
     4. **Unavailable**
   - Search the platform catalog only for missing capabilities needed by the task.

3. **Installed Skills**
   - Discover skills across the platform's priority hierarchy:
     1. Project/workspace skills (highest precedence)
     2. User/global skills
     3. Built-in and plugin-bundled skills
   - Filter by task relevance from skill names and descriptions, then **read the full `SKILL.md`** of each candidate before selecting it.

4. **MCP Servers & Individual Tools**
   - Identify configured and active MCP servers from the platform adapter.
   - Select 1–3 candidate tools per required capability and inspect each tool's actual schema and server-level instructions.

## Platform Adapter Delegation

Use the active platform adapter for exact paths, RPCs, and tools:

- **Google Antigravity**: See [`adapters/antigravity/DISCOVERY.md`](../../../adapters/antigravity/DISCOVERY.md) for exact Antigravity discovery mechanisms (`list_plugin_accounts`, `search_marketplace`, session-injected `<skills>` and `<mcp_servers>`, `.agents/` walk, `<appDataDir>/mcp/` schemas, and known sandbox constraints).

## Honest Limitation Reporting

If a discovery mechanism is unavailable or blocked (for example, a restricted local RPC port, missing CLI, or uninspected remote server):

- Record the resource state as `unverified` or `unavailable`.
- Never fabricate tool schemas, installation status, or authentication state.
- Fall back to supported inspection paths or inform the user clearly.
