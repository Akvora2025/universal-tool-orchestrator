# Contributing to Akvora Universal Tool Orchestrator

Thank you for contributing to **Akvora Universal Tool Orchestrator**!

## How You Can Contribute

1. **Report bugs**: Open an issue with your target platform (e.g., Google Antigravity IDE/App/CLI), OS, steps to reproduce, and observed vs. expected behavior. Never include secrets, tokens, or private configuration files.
2. **Suggest features**: Describe the orchestration gap, target workflow, and how it preserves portability across agents.
3. **Improve the portable core**: Refine evaluation criteria, conflict-resolution rules, multi-phase orchestration patterns, or security guardrails in `skills/universal-tool-orchestrator/`.
4. **Improve resource discovery**: Enhance discovery procedures or add safe inspection checks in `adapters/antigravity/`.
5. **Add a new platform adapter**: Use `adapters/template/` to build and verify support for another AI coding agent.
6. **Improve documentation & examples**: Clarify setup steps, add domain walkthroughs under `examples/`, or expand `docs/`.

## Adding a Platform Adapter

1. Copy `adapters/template/` to `adapters/<platform-id>/`.
2. Implement all nine contract operations in `adapters/<platform-id>/README.md` and `adapter.json`.
3. Keep `status` as `"planned"` until every discovery, permission, and verification path is tested on the actual target agent.
4. Add compatibility and structural tests under `tests/compatibility/`.
5. Update `docs/COMPATIBILITY.md` only after tests pass.

## Running Tests

The test suite uses Python's standard library (`unittest`) with no external dependencies:

```bash
python -m unittest discover -s tests -v
```

You can also verify the Antigravity inventory helper against the workspace:

```bash
python adapters/antigravity/scripts/inspect_inventory.py --workspace .
```

## Pull Request Checklist

- [ ] Portable core remains free of unisolated platform-specific assumptions.
- [ ] No API keys, OAuth tokens, passwords, or private user paths are included.
- [ ] All markdown links resolve to real files in the repository.
- [ ] `python -m unittest discover -s tests -v` passes completely.
- [ ] New capabilities are documented accurately without claiming unverified platform support.
