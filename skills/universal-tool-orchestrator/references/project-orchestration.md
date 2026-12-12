# Dynamic Project Orchestration

**Stage:** Execution Planning Engine, Execution Coordination, & Verification Engine

Resource selection is **continuous**, not a one-time startup step. Adapt the
execution plan to project scale and reevaluate resources whenever requirements or
project phases change.

## Adapting to Task Size

- **Small / Single-Step Tasks**: Execute directly after lightweight discovery. Do not force multi-phase ceremonies onto simple edits, lookups, or single-script tasks.
- **Large / Multi-Phase Projects**: Structure work into concrete phases and run a fresh resource evaluation at each phase boundary.

## Reference Multi-Phase Lifecycle (Adaptable)

| Phase | Typical Focus | Typical Resource Categories |
|---|---|---|
| 1. **Planning** | Requirements, architecture, library research | Native search, documentation MCPs (`context7`), planning skills |
| 2. **UI/UX** | Layout, design tokens, screen references | Design plugins/MCPs, design skills, UI preview tools |
| 3. **Backend** | APIs, schemas, auth, storage | Backend/cloud plugins, auth plugins, database MCPs |
| 4. **Frontend** | Components, routing, state, styling | Framework skills, official docs MCPs, component previews |
| 5. **Testing** | Unit, widget/component, E2E, a11y, perf | Test skills, browser/mobile MCPs, static analysis, DevTools |
| 6. **Deployment** | Build, env vars, CI/CD, verification | Platform deployment plugins/skills, runtime log inspection |

Only include phases that actually apply to the user's project.

## Execution & Verification Loop

For every step or phase:

1. **Execute** using the selected resources and their documented workflows.
2. **Verify intermediate outputs**: Check exit codes, compiler/analyzer output, test results, and rendered UI rather than assuming success.
3. **Adapt on failure or pivot**:
   - Missing auth → trigger Case B ([Plugin Installation & Auth](./plugin-installation.md)).
   - Missing tool capability → re-run discovery for an alternative.
   - Scope change → re-score resources for the updated requirement.
4. **Deliver honestly**: Report only files, symbols, commands, and test outcomes directly observed after the final edit.
