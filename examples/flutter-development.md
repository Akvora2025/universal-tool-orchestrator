# Example: Flutter Mobile Development

**User Prompt:**  
*"Build a Flutter application with authentication and automated testing."*

## Orchestration Flow

### 1. Discovery & Evaluation
- **Plugin status:** `flutter` (`antigravity-plugins-official/plugin/flutter`) verified installed.
- **Skills inspected (`SKILL.md`):**
  - `flutter-apply-architecture-best-practices`
  - `flutter-setup-declarative-routing`
  - `flutter-add-widget-test`
  - `flutter-add-integration-test`
  - `dart-run-static-analysis`
- **MCP tools inspected:**
  - `flutter_dart-mcp-server`: `analyze_files`, `get_runtime_errors`, `hot_reload`
  - `mobile`: `mobile_list_available_devices`, `mobile_take_screenshot` (for live emulator/device checks)

### 2. Pre-Execution Report (Example Output)

```markdown
## Task Analysis
- **Objective:** Build a Flutter app with authentication and automated widget/integration tests.
- **Required capabilities:** Layered Flutter architecture, routing, auth integration, widget/integration testing, static analysis.
- **Expected output:** Tested Flutter codebase passing `dart analyze` and `flutter test`.

## Selected Resources
| Category | Resource | Responsibility |
|---|---|---|
| Plugin | `flutter` | Official Dart & Flutter skills, rules, and MCP server |
| Skill | `flutter-apply-architecture-best-practices`, `flutter-add-widget-test`, `dart-run-static-analysis` | Architecture, widget tests, and static lint verification |
| MCP | `flutter_dart-mcp-server` (`analyze_files`), `mobile` (`mobile_list_available_devices`) | Static checks and device availability verification |

## Setup Requirements
- All required resources are available. No additional setup is required.
```

### 3. Conflict & Dependency Check
- If `mobile_list_available_devices` reports no connected emulator/device, run `flutter test` widget tests directly and report that device-level integration execution requires a connected target rather than fabricating device pass status.
