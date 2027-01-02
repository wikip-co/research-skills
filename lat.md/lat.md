# research-skills

Distribute hardened agent instructions and symlink tooling for the standalone research CLI workflow.

## Operating rule

Inspect symlink targets, active CLI versions, and policy guardrails before linking or invoking a skill. A skill documents safe workflows and never grants publication authority.

- **Inputs:** Skill directories under `skills/*/` (`SKILL.md` + `references/`) and discovered agent profile directories.
- **Entry point:** Start at [[scripts/install-links.sh]] to install, inspect (`--status`), or remove (`--uninstall`) owned symlinks without overwriting real files.
- **Hardened workflow boundaries ([[skills/research-pipeline/SKILL.md]]):**
  - **No CAPTCHA solving or anti-bot bypass:** Fall back only to `--oa-pdf-fallback` or `scholar-scraper registry-abstract`, or stop and report the block.
  - **Private workspaces:** Use `umask 077` with `mktemp -d` per article (never hardcoded shared temp paths).
  - **Diff-bound publishing:** Author flat `SourcePacket` + `DraftPlan`, run `validate-plan` and `draft --check-open-pr`, and pass `--expected-diff-sha256` to `publish` only after explicit user authorization.
  - **Post-publication content auditing (`skills/wikip-content-audit/SKILL.md`):** Periodically audits `wikip-co/content` and live `wikip.co` pages for scope, citation, retraction, lint, and claim-fidelity defects, opening review-only PRs in isolated worktrees (never auto-merging).
  - **Production context:** Documents `research-dashboard`, `section_batch`, and bounded controller runs alongside manual CLI steps.
- **References:** See the [system handbook](https://wikip-co.github.io/wikip-research-project/) and [component diagrams](https://github.com/wikip-co/research-skills/tree/main/docs/diagrams).

## Verification

Run the contract test suite and verify resolved symlinks point into the intended checkout before dispatching work.

- Run `python3 -m unittest discover -s tests` ([[tests/test_skill_docs.py]]) to enforce no-CAPTCHA wording, no hardcoded temp paths, full `SourcePacket`/`DraftPlan` schemas, valid `cloudinary-uploader` flags, and CLI `--help` parity.
- Inspect active links with `./scripts/install-links.sh --status` and check [[skills/research-pipeline/SKILL.md]] against installed executables.

## Explore

Trace skill installation, workflow boundaries, and contract tests across the guide and diagrams.

- [[operation|Resolve an agent instruction]]
- [[diagrams|Architecture and behavior]]
- [All components](https://wikip-co.github.io/wikip-research-project/repositories/)
