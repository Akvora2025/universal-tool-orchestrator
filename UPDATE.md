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
# First-time installation: initialize baseline file hashes
python upgrade.py --init-baseline

# Existing installation without a baseline: enroll against verified official archive
python upgrade.py --enroll-baseline

# Upgrade the current installation (or specify --install-dir <path>)
python upgrade.py
```

What `upgrade.py` does:
1. Validates the release against your selected channel (`stable` skips prereleases).
2. Downloads the official release archive over HTTPS from approved GitHub hosts (no token required).
3. **Requires** a valid SHA-256 checksum (`.sha256` / `checksums.txt` asset or `--sha256` digest) and aborts if missing, malformed, mismatched, or targeting a different archive.
4. Rejects path traversal, symlinks, and malformed archives; never executes downloaded scripts.
5. Validates the baseline manifest (or enrolls against the verified official release archive for the installed version; requires explicit `--approve-unverified-baseline` if no official baseline can be retrieved).
6. Backs up product-managed files of the current version before making changes.
7. Preserves all user-managed files (`.agents/`, `custom/`, `local/`, personal configs).
8. Detects conflicts if you customized a product-managed file—preserving your copy and staging `<file>.official-new` for your review.
9. Runs post-install verification (`version.json` and `SKILL.md` checks) and **automatically rolls back** if verification fails.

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
5. Build the release `.zip` archive and its `.sha256` checksum file, then verify locally before upload:
   ```bash
   python verify_release.py --local-archive dist/akvora-universal-tool-orchestrator-v1.0.0.zip --checksum dist/akvora-universal-tool-orchestrator-v1.0.0.zip.sha256 --tag v1.0.0 --notes "Initial v1.0.0 release"
   ```
6. Create and push an annotated SemVer tag (e.g., `git tag -a v1.0.0 -m "Release v1.0.0"`).
7. Publish the GitHub Release with release notes, the `.zip` archive asset, and the `.sha256` checksum asset.
8. Verify the live published GitHub Release (or test on an isolated test repository first using `--repo <owner/test-repo>`):
   ```bash
   python verify_release.py --repo Akvora2025/universal-tool-orchestrator --tag v1.0.0 --json
   ```
9. Confirm that an older installed copy detects the new release cleanly via `python update_checker.py --force`.
