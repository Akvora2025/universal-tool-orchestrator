# Update & Upgrade Management

**Stage:** Lifecycle & Version Management

Akvora Universal Tool Orchestrator separates **product-managed** files from
**user-managed** files so installed copies can discover, verify, and apply new
releases safely without overwriting local customizations.

## Check Modes & Caching

- **`on_invoke` (default)**: Checks the local 24-hour cache when invoked. If expired and the host runtime supports executing `update_checker.py`, performs a lightweight unauthenticated HTTPS check against official GitHub Releases. Never assumes a background daemon is running independently.
- **`manual`**: Checks only when the user explicitly asks to check for updates.
- **`disabled`**: Skips automatic checks; normal orchestration continues unaffected.

If offline, rate-limited, or unreachable, update checking fails gracefully and
never blocks the user's task.

## Product-Managed vs. User-Managed Files

- **Product-managed**: `version.json`, `skills/universal-tool-orchestrator/`, official `adapters/` (`antigravity/`, `template/`, `README.md`), `docs/`, `examples/`, `tests/`, `updater/`, `update_checker.py`, `upgrade.py`, and root governance files.
- **User-managed (always preserved)**: `~/.akvora/universal-tool-orchestrator/` config/cache/backups, `.agents/` workspace overrides, custom adapters, and any user-created files.

If a product-managed file has been customized locally, the upgrader preserves
the user's version, stages the new official file as `<file>.official-new`, and
asks for explicit user approval before replacing it.

## Transactional Upgrade & Rollback

1. Validate target version and channel eligibility (`stable` excludes prereleases).
2. Download release archive over HTTPS from approved GitHub hosts and **require** a valid SHA-256 checksum (rejecting missing, malformed, or mismatched checksums).
3. Reject path traversal, symlinks, and malformed archives; never execute untrusted downloaded scripts.
4. Validate the baseline hash manifest (or enroll against the verified official archive for the installed version; require explicit user approval if no official baseline is reachable).
5. Back up product-managed files of the current version (single-previous-version retention).
6. Apply update, verify installed `version.json` and `SKILL.md`, and automatically roll back on failure.
