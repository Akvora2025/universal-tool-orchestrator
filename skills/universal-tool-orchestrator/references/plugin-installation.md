# Plugin Installation & Authorization

**Stage:** Permission and Dependency Manager

Never assume a plugin is ready just because it exists. Classify every needed plugin into one of four scenarios and follow the matching protocol.

## Four-State Decision Matrix

### Case A: Installed and Authenticated
- Confirmed installed and connected via the platform adapter (e.g., `list_plugin_accounts` or verified plugin tool availability).
- **Action:** Proceed directly with execution.

### Case B: Installed, Authentication Missing
- The plugin is installed locally, but its OAuth2 session, API key, or service account is disconnected or expired.
- **Action:**
  1. Identify the exact plugin and missing auth provider.
  2. Explain concisely **why** authorization is needed for the user's task.
  3. Present the platform's official authorization route (on Antigravity, guide to Plugins Manager or emit `<plugin-card catalog-id="<id>"></plugin-card>` on its own line when a tool/account check specifically requests sign-in).
  4. Wait for the user to complete authorization.
  5. Re-verify connection status before executing.
  6. Resume the original task without asking the user to restate their goal.

### Case C: Available in Catalog, Not Installed
- The plugin is absent locally, but a verified catalog search confirms it exists.
- **Action:**
  1. Confirm the exact plugin identifier from the catalog search (never guess IDs).
  2. Explain **why** the plugin is needed and what capability it unlocks.
  3. Suggest 1 strong match (at most 2 if substantially different) using the platform's supported install prompt (on Antigravity, `<plugin-card catalog-id="<id>"></plugin-card>` on its own line) or official setup instructions.
  4. Ask for explicit user approval and wait for installation.
  5. Re-verify availability and authentication, then resume the task.

### Case D: Unavailable
- No suitable plugin exists in the local environment or catalog, or it cannot be accessed in the current environment.
- **Action:**
  1. State clearly that the plugin is unavailable.
  2. Search for an equivalent capability across:
     - Other installed plugins
     - Installed external or built-in skills
     - Configured MCP tools
     - Native agent capabilities
  3. If a reliable alternative exists, select and use it.
  4. If only a partial or fragile workaround exists, explain the trade-off and ask the user before proceeding.
  5. If no viable path exists, report the exact capability gap honestly and stop.

## Non-Negotiable Restrictions

- **Never** install plugins without explicit user approval.
- **Never** trigger or bypass authentication without user consent.
- **Never** ask for, capture, log, or print passwords, API keys, OAuth tokens, or session cookies.
- **Never** invent plugin catalog IDs, marketplace URLs, or CLI install commands.
- **Never** claim installation or authentication succeeded until verified after user action.
