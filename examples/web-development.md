# Example: Full-Stack Web Development

**User Prompt:**  
*"Build a modern full-stack website with user authentication and deploy it."*

## Orchestration Flow (Multi-Phase)

### 1. Discovery & Evaluation
- **Plugins checked via `list_plugin_accounts` & `search_marketplace`:** `clerk`, `vercel-plugin` (or `cloudflare`), `context7`.
- **Skills inspected (`SKILL.md`):** Framework/auth/backend/deployment skills (`clerk-nextjs-patterns`, `create-a-backend`, `deployments-cicd`, `a11y-debugging`).
- **MCP tools inspected:** `context7_context7` (up-to-date framework docs), `chrome_devtools` (runtime console/perf), `playwright` or user-prioritized browser tool (E2E UI verification).

### 2. Pre-Execution Report (Example Output)

```markdown
## Task Analysis
- **Objective:** Build and verify a full-stack web application with authentication and deployment readiness.
- **Required capabilities:** Web architecture, auth integration, database/backend setup, browser & accessibility verification, deployment.
- **Expected output:** Working full-stack app passing build, tests, and live UI verification.

## Selected Resources
| Category | Resource | Responsibility |
|---|---|---|
| Plugin | `clerk` | Authentication flows & middleware patterns |
| Plugin | `vercel-plugin` | Backend/storage architecture & deployment workflow |
| Skill | `clerk-nextjs-patterns`, `a11y-debugging` | Auth SSR patterns & accessibility verification |
| MCP | `context7_context7` (query tools), `chrome_devtools` | Official docs lookup & browser inspection |

## Setup Requirements
- All required resources are available. No additional setup is required.
```

### 3. Dynamic Phase Transitions
- **Phase 1 (Planning & Auth):** Read `clerk-nextjs-patterns` and `create-a-backend`; fetch current docs via `context7_context7`.
- **Phase 2 (Implementation):** Implement backend/API routes, database layer, and frontend UI using native file/shell tools.
- **Phase 3 (Verification):** Reevaluate for testing—run build/tests, verify live UI via prioritized browser automation, and inspect console/accessibility with `chrome_devtools`.
- **Phase 4 (Deployment):** Reevaluate for deployment—load `deployments-cicd` and `env-vars` only when preparing production deploy.
