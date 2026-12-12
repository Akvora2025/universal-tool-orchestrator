# Changelog

All notable changes to **Akvora Universal Tool Orchestrator** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.1] - 2026-12-12

### Added

- **Version Management & Hardened Update System**:
  - Centralized `version.json` manifest (mirrored to `skills/universal-tool-orchestrator/version.json` with test-enforced synchronization).
  - Portable `updater/` package (`semver.py`, `github_api.py`, `manifest.py`, `user_config.py`), `update_checker.py` (24-hour cache, `on_invoke`/`manual`/`disabled` modes, `stable`/`prerelease` channels), and `upgrade.py` (HTTPS-only download from approved GitHub hosts, **mandatory** SHA-256 checksum verification, path-traversal/symlink-safe extraction, verified baseline hash enrollment, customization conflict detection, automatic rollback, and `--rollback` CLI).
  - Maintainer release verification tool (`verify_release.py`) supporting pre-upload local archive verification and live GitHub Release checks.
  - Non-intrusive update notifications and natural-language lifecycle commands in `SKILL.md` and `references/update-management.md`.
  - Dedicated [`UPDATE.md`](./UPDATE.md) guide and updated Antigravity adapter, architecture, installation, usage, security, and compatibility docs.

## [1.0.0] - 2026-12-12

### Added

- **Core Orchestration Skill** (`skills/universal-tool-orchestrator/SKILL.md`):
  - Portable 9-stage orchestration pipeline covering task understanding, capability discovery, 8-criteria evaluation, minimal selection, execution planning, permission/dependency management, multi-phase execution, verification, and adaptive strategy recovery.
  - Progressive-disclosure reference library covering resource discovery, resource evaluation, plugin installation and authentication (Cases A–D), skill selection, MCP tool selection, conflict resolution, dynamic project orchestration, and security boundaries.
- **Platform Adapter Architecture** (`adapters/`):
  - Formal 9-capability platform adapter contract (`adapters/README.md`).
  - Reusable adapter template (`adapters/template/README.md` and `adapters/template/adapter.json`).
  - Full **Google Antigravity** adapter (`adapters/antigravity/`) documenting native discovery mechanisms, UI authorization/installation workflows, known sandbox constraints, machine-readable adapter metadata (`adapter.json`), and a sanitized, dependency-free local inventory inspector (`scripts/inspect_inventory.py`).
- **Documentation & Examples** (`docs/`, `examples/`):
  - Architecture, installation, usage, resource discovery, platform compatibility matrix, contributor guide, roadmap, and v1.0.0 release checklist.
  - Five end-to-end orchestration walkthroughs covering web development, Flutter development, UI/UX design, video production, and debugging.
- **Open-Source Governance & Validation** (`tests/`):
  - MIT License, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `SECURITY.md`.
  - Automated `unittest` validation suite covering discovery, 8-criteria evaluation, selection & conflict resolution, and portability/Antigravity compliance across all 8 validation scenarios.
