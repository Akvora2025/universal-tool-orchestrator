# Release Checklist — v1.0.0

Verify every item below before tagging or pushing `v1.0.0` to the Akvora GitHub repository.

## 1. Core Skill & References
- [x] `skills/universal-tool-orchestrator/SKILL.md` has valid YAML frontmatter (`name`, `description`).
- [x] All 8 reference files exist and link cleanly from `SKILL.md`.
- [x] Portable core avoids hardcoded platform lock-in and delegates host mechanisms to adapters.

## 2. Platform Adapters
- [x] `adapters/README.md` defines the 9-operation adapter contract.
- [x] `adapters/antigravity/` documents verified discovery, plugin setup (Cases A–D), MCP schema inspection, and known sandbox caveats.
- [x] `adapters/antigravity/scripts/inspect_inventory.py` runs cleanly and excludes secrets/tokens.
- [x] `adapters/template/` provides a clear scaffold without claiming unverified platform support.

## 3. Documentation & Examples
- [x] `README.md` includes Akvora branding, Mermaid diagram, installation, usage, and attribution.
- [x] `LICENSE` (MIT), `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, and `CHANGELOG.md` are present.
- [x] `docs/` covers Architecture, Installation, Usage, Resource Discovery, Compatibility, Contributing Guide, and Roadmap.
- [x] `examples/` includes all 5 domain walkthroughs.

## 4. Security & Privacy
- [x] No API keys, OAuth tokens, passwords, `config.json`, or private credentials exist in the repository.
- [x] No fabricated GitHub URLs, download counts, or unverified claims are present.

## 5. Validation
- [x] `python -m unittest discover -s tests -v` passes all discovery, evaluation, selection, and compatibility tests.
- [x] Remote GitHub URL provided and authorized by maintainer before pushing.
