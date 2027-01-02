# research-skills

[Published guide](https://wikip-co.github.io/research-skills/) · [Component guide](lat.md/lat.md) · [Research handbook](https://wikip-co.github.io/wikip-research-project/) · [Diagrams](docs/diagrams/README.md)

Reusable AI coding-agent skill (`SKILL.md` + on-demand `references/`) and symlink installer for the standalone `wikip-co` scholarly research toolchain.

## At a Glance: Inputs → Steps → Outputs & Safety Stops

- **Inputs:** Installed `wikip-co` CLIs on `PATH`, local environment variables (or `--env-file`), and a candidate Scholar alert, URL, DOI, or local PDF/HTML file.
- **Steps:** Link skills via `scripts/install-links.sh` → deduplicate → scrape/recover → classify study type → archive & verify → match wiki pages → assemble flat `SourcePacket` + `DraftPlan` → dry-run `draft --check-open-pr` → publish with `--expected-diff-sha256`.
- **Outputs:** Symlinked skills across agent profiles, private per-article artifacts in `mktemp -d`, verified archive metadata, and a diff-bound draft PR (when explicitly authorized).
- **Safety stops:**
  - **Never solve or bypass CAPTCHAs or anti-bot challenges.** Use only sanctioned fallbacks (`--oa-pdf-fallback` or `scholar-scraper registry-abstract`), or stop and ask the user for a local PDF / `--html-file`.
  - **Never use world-readable hardcoded temp paths.** Create private per-article workspaces with `umask 077 && ARTICLE_DIR="$(mktemp -d)"`.
  - **Never auto-publish or auto-merge.** Always run `validate-plan` and `draft --check-open-pr` first, then require explicit user approval and pass `--expected-diff-sha256` to `publish`.

## Skill Layout

| Path | Purpose |
| --- | --- |
| [`skills/research-pipeline/SKILL.md`](skills/research-pipeline/SKILL.md) | Hardened end-to-end manual & standalone skill (single-session `--plan` publishing, schemas, safety stops) |
| [`skills/research-pipeline/references/scraping.md`](skills/research-pipeline/references/scraping.md) | `scholar-scraper` backends, `--oa-pdf-fallback`, `registry-abstract`, validation issues, and `study-type-classifier` |
| [`skills/research-pipeline/references/wiki-tools.md`](skills/research-pipeline/references/wiki-tools.md) | `markdown-wiki-tools` citation checks, page matching, search, lint, and tag audits |
| [`skills/research-pipeline/references/archival.md`](skills/research-pipeline/references/archival.md) | `source-archiver` capture/verify + optional Proton Drive upload, and optional `cloudinary-uploader` usage |
| [`skills/wikip-content-audit/SKILL.md`](skills/wikip-content-audit/SKILL.md) | Periodic post-publication audit of `wikip-co/content` & live `wikip.co` pages opening review-only fix/removal PRs (never auto-merges) |
| [`skills/wikip-content-audit/references/audit-checklist.md`](skills/wikip-content-audit/references/audit-checklist.md) | Six-layer audit rubric (structure, scope, retraction, claim fidelity, live site) and PR evidence template |
| [`tests/test_skill_docs.py`](tests/test_skill_docs.py) | Contract tests checking no-CAPTCHA policy, no hardcoded temp paths, schemas, audit guardrails, flags, and CLI `--help` parity |

## Production Workflow vs. Manual Skill Steps

- **Production operator desk & batch extraction:**
  - **`research-dashboard`** — local triage, review, and draft-approval desk over `alerts.db` and private extraction outputs.
  - **`section_batch`** (`research-pipeline/evals/section_batch.py`, also via `evals/intake.py --sections`) — bounded, quote-verified section extraction producing source-checked review packets.
  - **`research-test` / `research-autopilot`** — bounded controller runs for single-article or scheduled unattended execution.
- **Manual agent workflow (8 steps in `SKILL.md`):**
  1. **Sync & select** (`scholar-alerts sync`, `scholar-alerts articles --status selected --unprocessed --limit 10`) — skip if given a URL/DOI/PDF directly.
  2. **Deduplicate** (`markdown-wiki-tools check-ref`) — stop if already cited on the intended page.
  3. **Scrape & recover** (`scholar-scraper scrape --backends http,browse --oa-pdf-fallback`) — if blocked by a challenge wall, use `--oa-pdf-fallback` (with `UNPAYWALL_EMAIL`) or `scholar-scraper registry-abstract --doi ... --title ... --url ...`; if still blocked, stop and report.
  4. **Classify** (`study-type-classifier classify --title ... --abstract ... --body-file ...`).
  5. **Archive & verify** (`source-archiver capture`, then `source-archiver verify <metadata_path> --text-out ...` to inspect actual captured text).
  6. **Match wiki pages** (`markdown-wiki-tools match --title ... --text-file ... --limit 5`).
  7. **Assemble, validate, dry-run, publish:** Build flat `SourcePacket` (`packet.json`) and `DraftPlan` (`plan.json`) → `validate-plan` → `draft --plan ... --check-open-pr` → with explicit user approval, `publish --expected-diff-sha256 "$DIFF_SHA256"`.
  8. **Mark processed** (`scholar-alerts mark-processed --article-key ...`) only after publication or explicit disposition.

## Packet & Plan Schemas (`SKILL.md`)

| File | Required / Key Fields |
| --- | --- |
| **`packet.json` (`SourcePacket`, flat JSON)** | `title`, `url` (fallback `canonical_url` / `requested_url`), `doi`, `pmid`, `journal`, `pub_date`, `authors`, `institutions`, `abstract`, `body_markdown` (or `body_text`), `keywords`, `study_type`, `subject_scope`, `archive_url`, `archive_sha256`, `coverage` |
| **`plan.json` (`DraftPlan`)** | `action` (`update_existing` \| `create_new` \| `skip`), `target_path`, `target_entity`, `study_type`, `tags`, `opening_definition`, `skip_reason`, `bullets` |
| **`bullets[]` (`ClaimBullet`)** | `text`, `source_quote`, `heading` (default `## Healing Properties`), `subsection`, `claim_kind` (`source_finding` \| `background_fact`), `evidence_scope` (`human` \| `animal` \| `in_vitro` \| `computational` \| `review_summary` \| `unknown`), `certainty_quote` |

## Prerequisites & Installation

### 1. Install the standalone `wikip-co` CLIs

```bash
for repo in \
  cloudinary-uploader \
  source-archiver \
  study-type-classifier \
  scholar-scraper \
  scholar-alerts \
  markdown-wiki-tools \
  wiki-research-publisher
do
  uv tool install "git+https://github.com/wikip-co/$repo"
done
```

### 2. Clone and symlink skills into agent profiles

Run [`scripts/install-links.sh`](scripts/install-links.sh) from your local checkout (for example inside your research workspace) to symlink `skills/*` into discovered agent skill directories (`$HOME/.agents/skills`, `$HOME/.claude/skills`, `$HOME/.codex/skills`, `$HOME/.config/opencode/skills`, `$HOME/.copilot/skills`, `$HOME/.cursor/skills`, `$HOME/.gemini/skills`, `$HOME/.freehand/skills`, and `$FREEHAND_HOME/skills` when configured):

```bash
git clone https://github.com/wikip-co/research-skills.git
cd research-skills
./scripts/install-links.sh
```

Manage or override target directories cleanly:

```bash
./scripts/install-links.sh --status
./scripts/install-links.sh --target /path/to/agent/skills
./scripts/install-links.sh --uninstall
```

Pulling updates in the checkout updates every linked agent immediately; re-run `./scripts/install-links.sh` only when adding or removing a skill directory (stale symlinks pointing to removed skills inside this repo are pruned automatically, while existing non-symlink files/directories are left intact).

## Local Environment Variables

Configure via shell profile or `--env-file` (never commit secrets or personal paths):

- `SCHOLAR_ALERTS_DB` / `SCHOLAR_ALERTS_RULES` — SQLite alerts catalog and JSON scoring ruleset
- `RESEARCH_WIKI_REPO` / `RESEARCH_WIKI_DOMAIN` / `RESEARCH_WIKI_CACHE` — Target Markdown wiki checkout, optional domain subfolder, and SQLite index cache
- `RESEARCH_POLICY_FILE` / `RESEARCH_SKILL_FILE` — Editorial policy and distilled rules Markdown files for `wiki-research-publisher`
- `SOURCE_ARCHIVE_DIR` / `PROTON_DRIVE_ROOT` — Local archive root and optional Proton Drive folder
- `UNPAYWALL_EMAIL` — Contact email for sanctioned `--oa-pdf-fallback` open-access PDF lookup
- `CLOUDINARY_URL` (or `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`) — Optional standalone `cloudinary-uploader` credentials

## Verification Tests & Skill Optimization

Run the documentation contract test suite after any edit to `SKILL.md` or `references/`:

```bash
python3 -m unittest discover -s tests
```

For offline judge calibration and text-space skill optimization after reviewing ~15–30 draft PRs, see [`docs/skill-optimization.md`](docs/skill-optimization.md).

## License

MIT
