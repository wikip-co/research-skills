# Resolve an agent instruction

Link verified skill directories into agent profiles and trace every workflow step to its safety boundary.

### Inputs and symlink installation

Start with [[scripts/install-links.sh]] to inspect discovered target directories and `SKILL.md` files before linking.

- **Discovery:** Scans `skills/*/SKILL.md` and matches existing agent profile parent directories (or explicit `--target DIR` flags).
- **Safe writes:** Creates or updates symlinks pointing into this checkout, prunes stale symlinks to removed skills inside this repo, and skips any existing non-symlink file or directory.
- **Separate boundaries:** Symlinking makes a skill discoverable; CLI installation, credentials, and publication approval remain separate.

### Workflow steps and safety stops

Trace [[skills/research-pipeline/SKILL.md]] from intake to draft PR before crossing any external network or Git boundary.

1. **Production vs. manual:** Use `research-dashboard` and `section_batch` (`evals/section_batch.py`) for routine triage and batch extraction; use the 8 manual steps for single-article or standalone tasks.
2. **Private scratch directory:** Isolate manual artifacts in a mode-`0700` `mktemp -d` directory (`umask 077`).
3. **Sanctioned retrieval only:** Never solve or bypass CAPTCHAs or anti-bot gates; fall back only to `--oa-pdf-fallback` or `scholar-scraper registry-abstract`, or stop and ask the user for a local PDF / `--html-file`.
4. **Verified archival:** Run `source-archiver verify` and inspect the extracted text for title/DOI match and challenge pages before drafting.
5. **Schema-checked, diff-bound publishing:** Assemble a flat `SourcePacket` (`packet.json`) and `DraftPlan` (`plan.json` with `ClaimBullet` fields), run `validate-plan` and `draft --check-open-pr`, and call `publish --expected-diff-sha256` only when explicitly authorized.

## Troubleshooting and verification

Run offline contract tests and inspect resolved symlinks whenever a skill or CLI behaves unexpectedly.

- **Contract checks:** Execute `python3 -m unittest discover -s tests` ([[tests/test_skill_docs.py]]) to verify policy rules, `SourcePacket`/`DraftPlan` field coverage, batch `--check-exists` restrictions, and installed CLI `--help` parity.
- **Missing skill:** Run `./scripts/install-links.sh --status` and confirm each symlink points into the active checkout.
- **Missing command:** Check `PATH` inside the actual agent harness (interactive shells and services often differ).
- **Privacy boundary:** Keep credentials, private packets, and editorial review notes out of tracked skill files.
- See [[diagrams|the system views]] and [[lat|the component overview]].
