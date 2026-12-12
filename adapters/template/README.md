# Platform Adapter Template

Use this template to create a new platform adapter for **Akvora Universal Tool Orchestrator**.

> [!IMPORTANT]
> A template directory does **not** constitute platform support. Do not mark a platform as supported until every contract operation has been implemented and tested against the real target agent.

## Files in This Template

- [`README.md`](./README.md) — Human-readable adapter specification covering all nine contract operations.
- [`adapter.json`](./adapter.json) — Machine-readable capability and metadata manifest validated by the test suite.

## Setup Steps

1. Copy this directory to `adapters/<platform-id>/` (lowercase kebab-case, e.g., `claude-code`, `codex`, `cursor`).
2. Update `adapter.json`:
   - Set `id`, `name`, and `status` (`"planned"` until verified, `"supported"` only after passing validation).
   - Fill `discovery`, `capabilities`, and `limitations` accurately.
3. Replace every placeholder in `README.md` with verified procedures and exact file paths or tool names from the target agent.
4. Add platform-specific installation instructions in `docs/INSTALLATION.md`.
5. Run the test suite:
   ```bash
   python -m unittest discover -s tests
   ```

---

## Adapter Specification (Replace Placeholders)

### 1. Discover Installed Skills
- **Project skill locations**: `<list paths and precedence order>`
- **User/global skill locations**: `<list paths>`
- **Built-in skill locations**: `<list paths or context injection mechanism>`
- **Skill manifest format**: `<e.g., SKILL.md YAML frontmatter>`

### 2. Inspect Plugin Availability
- **Installed plugin discovery**: `<tool, CLI, or manifest path>`
- **Catalog / marketplace search**: `<tool or unsupported>`
- **Authentication inspection**: `<how connected vs disconnected status is verified>`

### 3. Discover MCP Servers
- **Configuration locations**: `<project and global MCP config paths>`
- **Runtime active list**: `<how active servers are exposed to the agent>`

### 4. Inspect Available Tools
- **Schema location / mechanism**: `<how tool descriptions and input schemas are read>`
- **Server instructions**: `<how server-specific usage constraints are read>`

### 5. Load Skills
- **Entry file**: `<SKILL.md or equivalent>`
- **Supporting files**: `<references/, scripts/, resources/>`

### 6. Invoke Supported Capabilities
- **Native tools**: `<file, shell, search, subagent primitives>`
- **MCP invocation**: `<tool call mechanism>`
- **Plugin CLIs**: `<CLI invocation and account selection>`

### 7. Handle Permissions
- **Approval boundaries**: `<command execution, file scope, network, install/auth>`
- **Security rules**: `<credential protection and untrusted output handling>`

### 8. Guide Installation and Authentication
- **Install missing plugin**: `<supported UI or CLI flow; never install without approval>`
- **Authenticate disconnected plugin**: `<supported OAuth / API key setup route>`
- **Fallback when unsupported**: `<alternative discovery rules>`

### 9. Verify Execution
- **Verification methods**: `<tests, build output, runtime logs, visual/browser checks>`
- **Known limitations**: `<document any environment or sandbox restrictions>`
