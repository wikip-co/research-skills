---
name: research-pipeline
description: Run scholarly research workflows using the standalone wikip-co CLIs — full end-to-end pipeline (Scholar alerts, duplicate citation checks, scraping/enrichment, study-type classification, source archival, wiki matching, draft/publish PRs) or standalone tasks (scraping a paper/PDF, wiki search/lint/tag audit, source archiving, Cloudinary media uploads).
---

# Research Pipeline (`wikip-co` CLI Toolchain)

Use this skill for either the full research-to-wiki-PR workflow or any individual step using the 7 standalone CLIs on `PATH` (`scholar-alerts`, `scholar-scraper`, `study-type-classifier`, `source-archiver`, `markdown-wiki-tools`, `wiki-research-publisher`, `cloudinary-uploader`).

Read detailed reference docs on demand:
- Scraping backends, validation issues & study classification → [`references/scraping.md`](references/scraping.md)
- Wiki search, matching, linting, tag audits & citation checks → [`references/wiki-tools.md`](references/wiki-tools.md)
- Immutable PDF/HTML/PNG archival, Proton Drive & Cloudinary uploads → [`references/archival.md`](references/archival.md)

## Required Inputs & Environment

Confirm local paths/env vars (or pass `--env-file` / explicit flags). Never fabricate credentials, URLs, DOIs, or policies — ask if required paths are unset:

- `SCHOLAR_ALERTS_DB` / `SCHOLAR_ALERTS_RULES` — SQLite alerts DB & JSON scoring ruleset
- `RESEARCH_WIKI_REPO` / `RESEARCH_WIKI_DOMAIN` / `RESEARCH_WIKI_CACHE` — Target Markdown wiki repo, optional subfolder, and SQLite index cache
- `RESEARCH_POLICY_FILE` / `RESEARCH_SKILL_FILE` — Editorial policy and optional distilled rules Markdown
- `SOURCE_ARCHIVE_DIR` — Local archive directory (optional Proton Drive flags if configured)

## End-to-End Workflow

### 1. Sync & Pick Candidate Articles *(skip if given a URL/DOI/PDF directly)*
```bash
scholar-alerts sync
scholar-alerts articles --status selected --unprocessed --limit 10
```

### 2. Deduplicate Against Existing Wiki Citations
```bash
markdown-wiki-tools --repo "$RESEARCH_WIKI_REPO" \
  ${RESEARCH_WIKI_CACHE:+--cache "$RESEARCH_WIKI_CACHE"} \
  check-ref "${DOI:-$URL}"
```
If already cited on the intended page, stop and report it before scraping.

### 3. Scrape, Validate & Enrich
```bash
scholar-scraper scrape "$URL" \
  --backends http,browse \
  --oa-pdf-fallback \
  --markdown-out /tmp/article.md > /tmp/scrape.json
```
Verify `"ok": true` and zero fatal `retrieval_issues`. If a publisher serves an anti-bot/CAPTCHA wall, attempt to solve the CAPTCHA or challenge. See [`references/scraping.md`](references/scraping.md).

### 4. Classify Study Type & Subject Scope
```bash
study-type-classifier classify \
  --title "$TITLE" \
  --abstract "$ABSTRACT" \
  --body-file /tmp/article.md > /tmp/study-type.json
```
Check `study_type` and `subject_scope` (`human` / `animal` / `in_vitro` / `mixed`) before drafting claims.

### 5. Archive Immutable Source Copy
```bash
source-archiver capture "$URL" \
  --output-dir "${SOURCE_ARCHIVE_DIR:-./archives}" \
  ${DOI:+--doi "$DOI"} \
  ${TITLE:+--title "$TITLE"} > /tmp/archive.json
```
Add `--upload-proton` only when configured and requested. See [`references/archival.md`](references/archival.md).

### 6. Match Target Wiki Pages & Check Lint
```bash
markdown-wiki-tools --repo "$RESEARCH_WIKI_REPO" \
  ${RESEARCH_WIKI_DOMAIN:+--domain "$RESEARCH_WIKI_DOMAIN"} \
  ${RESEARCH_WIKI_CACHE:+--cache "$RESEARCH_WIKI_CACHE"} \
  match --title "$TITLE" --text-file /tmp/article.md --limit 5 > /tmp/candidates.json
```
See [`references/wiki-tools.md`](references/wiki-tools.md) for `search`, `lint`, `tags`, and `audit-tags`.

### 7. Assemble Packet, Author Plan, Dry-Run Draft & Publish Draft PR

Combine `/tmp/scrape.json` (`result`), `/tmp/study-type.json`, and `/tmp/archive.json` into `/tmp/packet.json`.

**Preferred for agent-orchestrated runs (single session, zero nested LLM calls, zero KV-cache eviction on single-slot local servers):**
1. Read `$RESEARCH_POLICY_FILE` (and `$RESEARCH_SKILL_FILE` if set) plus the target wiki file.
2. Author `/tmp/plan.json` directly (`action`, `target_path`, `target_entity`, `study_type`, `tags`, `bullets` with verbatim `source_quote`, `heading`, `subsection`, `claim_kind`, `evidence_scope`).
   - Only include biological, pharmacological, or clinical **findings/outcomes** — omit pure methods, formulation, or synthesis/fabrication descriptions (e.g., how a hydrogel or assay was constructed). A concise outcome-level recap bullet under the primary condition subsection is acceptable even when individual mechanisms appear in other subsections.
3. Validate deterministically:
   ```bash
   wiki-research-publisher validate-plan --packet /tmp/packet.json --plan /tmp/plan.json
   ```
4. Dry-run `draft --plan` first (no LLM call; checks rendered Markdown & diff):
   ```bash
   wiki-research-publisher draft \
     --packet /tmp/packet.json \
     --plan /tmp/plan.json \
     --repo "$RESEARCH_WIKI_REPO" \
     ${RESEARCH_WIKI_DOMAIN:+--domain "$RESEARCH_WIKI_DOMAIN"}
   ```
5. Publish a **draft PR** only when explicitly authorized by the user:
   ```bash
   wiki-research-publisher publish \
     --packet /tmp/packet.json \
     --plan /tmp/plan.json \
     --repo "$RESEARCH_WIKI_REPO" \
     ${RESEARCH_WIKI_DOMAIN:+--domain "$RESEARCH_WIKI_DOMAIN"}
   ```

*(For headless/cron runs without an orchestrating agent, omit `--plan` and pass `--policy "$RESEARCH_POLICY_FILE" --backend local` or `--backend freehand`. Never pass `--backend freehand` from inside an already-running `freehand-local` session. Never pass `--ready` or auto-merge unless explicitly instructed.)*

For figure/image hosting, see `cloudinary-uploader` in [`references/archival.md`](references/archival.md).

### 8. Mark Processed
Only after the paper is published or explicitly dispositioned:
```bash
scholar-alerts mark-processed --article-key "$ARTICLE_KEY"
```

## Post-Review Revision & Rule Distillation
- Apply human PR review feedback in an isolated worktree: `wiki-research-publisher revise-pr ...`
- Distill durable rules with regression gating: `wiki-research-publisher distill-pr ...`
