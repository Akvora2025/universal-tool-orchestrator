# Updating & Upgrading Akvora Universal Tool Orchestrator

**Discover. Notify. Review. Upgrade. Verify.**

Updating the upstream GitHub repository (`https://github.com/Akvora2025/universal-tool-orchestrator`) does not automatically update existing local installations. Use `update_checker.py` and `upgrade.py` to inspect releases, preserve customizations, upgrade safely, and roll back if needed.

---

## 1. Check Installed Version & Updates

```bash
# Show installed version and current updater settings
python update_checker.py --status

# Check for updates (uses 24-hour cache by default)
python update_checker.py

# Force a fresh check against GitHub Releases
python update_checker.py --force
```

### Natural-Language Commands (Inside Antigravity)
You can also ask the agent directly:
- *"Check for updates"*
- *"Show current version"*
- *"Show release notes"*
- *"Update Akvora Universal Tool Orchestrator"*
- *"Change update channel"* (`stable` or `prerelease`)
- *"Disable automatic update checks"* / *"Enable automatic update checks"*
- *"Rollback to previous version"*

---

## 2. Configure Check Mode & Release Channel

User preferences are stored in `~/.akvora/universal-tool-orchestrator/config.json` (outside product-managed files, so upgrades never overwrite them):

```bash
# Check modes: on_invoke (default), manual, or disabled
python update_checker.py --mode manual
python update_checker.py --mode disabled
python update_checker.py --mode on_invoke

# Channels: stable (default) or prerelease
python update_checker.py --channel stable
python update_checker.py --channel prerelease
```

---

## 3. Safe Transactional Upgrade

```bash
# Upgrade the current installation (or specify --install-dir <path>)
python upgrade.py
```

What `upgrade.py` does:
1. Validates the release against your selected channel (`stable` skips prereleases).
2. Downloads the official release archive over HTTPS from GitHub (no token required).
3. Verifies SHA-256 checksums when a `.sha256` / `checksums.txt` asset or `--sha256` digest is provided.
4. Rejects path traversal, symlinks, and malformed archives; never executes downloaded scripts.
5. Backs up product-managed files of the current version before making changes.
6. Preserves all user-managed files (`.agents/`, custom adapters, personal configs).
7. Detects conflicts if you customized a product-managed file—preserving your copy and staging `<file>.official-new` for your review.
8. Runs post-install verification (`version.json` and `SKILL.md` checks) and **automatically rolls back** if verification fails.

---

## 4. Rollback Support & Retention Policy

If an upgrade introduces an unexpected issue, roll back to your previous verified version:

```bash
python upgrade.py --rollback
```

- **Retention policy:** The updater retains **one previous working backup** (`~/.akvora/universal-tool-orchestrator/backups/latest/`). Unlimited multi-version history is not retained.
- User-managed files and local configurations are preserved during rollback.

---

## 5. Maintainer GitHub Release Workflow

Releases are published manually by maintainers—never automatically:

1. Complete feature development and update tests.
2. Run the full test suite (`python -m unittest discover -s tests -v`).
3. Update `CHANGELOG.md` with release date, changes, and migration notes.
4. Update `version.json` and `skills/universal-tool-orchestrator/version.json`.
5. Create and push an annotated SemVer tag (e.g., `git tag -a v1.1.0 -m "Release v1.1.0"`).
6. Publish the GitHub Release with release notes, archive asset, and `.sha256` checksum.
7. Verify that an older installed copy detects the new release cleanly via `python update_checker.py --force`.
