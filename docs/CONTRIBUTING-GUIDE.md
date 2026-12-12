# Contributor Guide

This guide supplements [`CONTRIBUTING.md`](../CONTRIBUTING.md) with technical conventions for extending **Akvora Universal Tool Orchestrator**.

## Project Architecture Boundaries

When editing files, keep the separation of concerns strict:

1. **`skills/universal-tool-orchestrator/` (Portable Core)**:
   - Must express *orchestration rules*, *evaluation criteria*, *conflict rules*, and *security policies* without assuming Antigravity-only APIs are present on every host.
   - Reference host behaviors through the active platform adapter.
2. **`adapters/<platform>/` (Platform Adapters)**:
   - Implements all nine operations from [`adapters/README.md`](../adapters/README.md).
   - Must accurately describe verified behavior and document sandbox or platform limitations honestly.
3. **`tests/` (Validation Suite)**:
   - Every adapter, reference doc link, and orchestration rule should have deterministic test coverage.

## Adding a New Platform Adapter

1. Copy [`adapters/template/`](../adapters/template/README.md) to `adapters/<platform-id>/`.
2. Populate `adapter.json` (leave `"status": "planned"` while in progress).
3. Implement all 9 contract sections in `adapters/<platform-id>/README.md`.
4. Add unit/compatibility tests in `tests/compatibility/`.
5. Verify against the live target agent before setting `"status": "supported"` and updating [`docs/COMPATIBILITY.md`](./COMPATIBILITY.md).

## Documentation & Link Hygiene

- Keep `SKILL.md` concise; place deep guidance in `references/`.
- Use relative links inside the repository so clones work offline.
- Never include real tokens, local user secrets, or unverified claims.
