# Roadmap

This roadmap outlines the current release scope and planned future milestones for **Akvora Universal Tool Orchestrator**.

## v1.0.0 — Initial Release (Current)

- Portable 9-stage orchestration methodology (`SKILL.md` + 8 reference guides).
- Platform adapter contract and reusable template scaffold.
- First complete, verified adapter for **Google Antigravity** (including sanitized local inventory inspector).
- Open-source repository structure, MIT license, security policy, usage examples, and automated validation suite.

## Planned Milestones (Future Releases)

> Note: Items below are planned engineering targets and are **not** yet implemented or supported.

- **v1.1.0 — Multi-Agent Adapters**:
  - Implement and test **Claude Code** adapter (`CLAUDE.md`, `.claude/skills/`, MCP config & plugin discovery).
  - Implement and test **OpenAI Codex** adapter (`AGENTS.md`, skill discovery, MCP integration).
  - Implement and test **Cursor** adapter (`.cursor/rules/`, MCP discovery).
- **v1.2.0 — Packaging & Distribution**:
  - Optional Antigravity plugin bundle (`plugin.json`) packaging for one-click distribution alongside standalone skill installation.
  - Automated CI workflow templates for link checking and `unittest` validation.
