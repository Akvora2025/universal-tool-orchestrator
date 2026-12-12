# Usage Guide

**Akvora Universal Tool Orchestrator** lets you focus on **what** you want built while the agent handles **how** to discover, select, and coordinate tools.

## How to Invoke

### Automatic Activation
In Antigravity, progressive disclosure surfaces the skill's `name` and `description`. For non-trivial tasks, multi-domain projects, or requests that span plugins, skills, and MCP servers, Antigravity activates `universal-tool-orchestrator` automatically.

### Explicit Invocation
You can also ask the agent directly:

- *"Use universal-tool-orchestrator to build a Next.js SaaS dashboard with authentication."*
- *"Use the orchestrator to analyze my Flutter app, run tests, and fix layout overflows."*

## What to Expect

Before starting substantial work, the orchestrator prints a concise **Pre-Execution Report**:

```markdown
## Task Analysis
- **Objective:** Build a Flutter login flow with widget tests.
- **Required capabilities:** Flutter architecture, UI layout, unit/widget testing, static analysis.
- **Expected output:** Tested Flutter login module passing `dart analyze` and `flutter test`.

## Selected Resources
| Category | Resource | Responsibility |
|---|---|---|
| Plugin | `flutter` | Dart/Flutter skills, rules, and MCP server |
| Skill | `flutter-add-widget-test` | WidgetTester verification workflow |
| MCP | `flutter_dart-mcp-server` (`analyze_files`) | Static analysis verification |

## Setup Requirements
- All required resources are available. No additional setup is required.
```

If a plugin needs installation or sign-in:
- The orchestrator explains **why** it is needed.
- On Antigravity, it displays `<plugin-card catalog-id="...">` for one-click install/sign-in (or links to Plugins Manager), waits for your action, verifies connection, and resumes your task without making you repeat your prompt.

## Multi-Phase Projects

For large projects, the orchestrator does not lock tools in once at startup. As work moves from **Planning** → **UI/UX** → **Backend** → **Frontend** → **Testing** → **Deployment**, it reassesses plugins, skills, and MCP tools for each phase and verifies intermediate results before continuing.

## Lifecycle & Update Commands

You can manage updates using natural language:

- *"Check for updates"* / *"Show current version"* / *"Show release notes"*
- *"Update Akvora Universal Tool Orchestrator"*
- *"Change update channel to prerelease"* (or `stable`)
- *"Disable automatic update checks"* / *"Enable automatic update checks"*
- *"Rollback to previous version"*

See [`UPDATE.md`](../UPDATE.md) for CLI equivalents and safety guarantees.
