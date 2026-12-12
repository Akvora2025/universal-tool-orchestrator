# Example: Debugging & Performance Investigation

**User Prompt:**  
*"My web app is throwing console errors, leaking memory, and failing an accessibility audit."*

## Orchestration Flow

### 1. Discovery & Evaluation
- **User Rule Check (Precedence):** If user rules specify a primary browser automation tool (e.g., `ego-browser`), honor that for navigation/authenticated state, while using `chrome_devtools` MCP specifically for console errors, heap snapshots, and a11y debugging as specified by the fallback/debugging rules.
- **Skills inspected (`SKILL.md`):**
  - `a11y-debugging` (semantic HTML, ARIA, keyboard nav, contrast)
  - `memory-leak-debugging` (heap snapshot comparison and leak isolation)
- **MCP tools inspected (`<appDataDir>/mcp/chrome_devtools/<tool>.json`):**
  - `list_console_messages`, `get_console_message`
  - `take_heapsnapshot`
  - `lighthouse_audit`, `take_snapshot`

### 2. Pre-Execution Report (Example Output)

```markdown
## Task Analysis
- **Objective:** Diagnose and resolve console errors, memory leaks, and accessibility issues.
- **Required capabilities:** Browser runtime inspection, heap profiling, accessibility auditing, code editing, verification.
- **Expected output:** Root-cause fixes verified by zero target console errors, clean heap comparison, and passing audit checks.

## Selected Resources
| Category | Resource | Responsibility |
|---|---|---|
| Skill | `memory-leak-debugging`, `a11y-debugging` | Heap snapshot methodology & web.dev a11y audit steps |
| MCP | `chrome_devtools` (`list_console_messages`, `take_heapsnapshot`, `lighthouse_audit`) | Runtime error, memory, and accessibility inspection |
| Native | `read_file`, `edit_file`, `run_command` | Source fixes and test execution |

## Setup Requirements
- All required resources are available. No additional setup is required.
```

### 3. Verification
- Re-run `list_console_messages`, re-capture heap snapshots after interaction, and re-run `lighthouse_audit` / tests after the final edit.
