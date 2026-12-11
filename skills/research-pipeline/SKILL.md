---
name: research-pipeline
description: Run the end-to-end scholarly research pipeline (sync/triage Scholar alerts, check duplicate citations, scrape & enrich papers, classify study type/scope, archive sources, match target wiki pages, and draft/publish PRs) using the standalone wikip-co CLIs.
---

# Research Pipeline

Use this skill when executing all or part of the scholarly research ingestion-to-wiki-PR workflow using the standalone `wikip-co` CLIs (`scholar-alerts`, `scholar-scraper`, `study-type-classifier`, `source-archiver`, `markdown-wiki-tools`, `wiki-research-publisher`, `cloudinary-uploader`).

## Required Inputs & Environment

Before running commands, confirm the local paths/env vars (or pass explicit flags / `--env-file`):

- `SCHOLAR_ALERTS_DB` — WAL SQLite alerts database (and optional `SCHOLAR_ALERTS_RULES` JSON scoring ruleset)
- `RESEARCH_WIKI_REPO` — Local checkout of the target Markdown wiki repository (optional `RESEARCH_WIKI_DOMAIN` subdirectory and `RESEARCH_WIKI_CACHE` SQLite index cache)
- `RESEARCH_POLICY_FILE` — Editorial policy Markdown file for `wiki-research-publisher`
- `RESEARCH_SKILL_FILE` — Optional distilled editorial rules Markdown file
- `SOURCE_ARCHIVE_DIR` — Local archive directory for `source-archiver` (optional Proton Drive flags if configured)

Never fabricate missing credentials, URLs, DOIs, or editorial policies. Ask the user if required target paths are unset.

## Step-by-Step Workflow

### 1. Sync & Select Candidate Articles (skip if given a direct URL/PDF)

```bash
# Optional: pull new Scholar alert emails from Gmail
scholar-alerts sync

# Inspect top unprocessed selected articles
scholar-alerts articles --status selected --unprocessed --limit 10
```

Pick an article (noting `article_key`, `paper_key`, `url`, `doi`, `title`, and `alert_name`).

### 2. Deduplicate Against Existing Wiki Citations

Check whether the paper's DOI, PMID, or URL is already cited in the wiki before doing heavy scraping:

```bash
markdown-wiki-tools --repo "$RESEARCH_WIKI_REPO" \
  ${RESEARCH_WIKI_CACHE:+--cache "$RESEARCH_WIKI_CACHE"} \
  check-ref "${DOI:-$URL}"
```

If already cited on the intended wiki page, report the existing citation to the user (and only mark processed if confirmed).

### 3. Scrape, Validate & Enrich the Source

```bash
scholar-scraper scrape "$URL" \
  --backends http,browse \
  --oa-pdf-fallback \
  --markdown-out /tmp/article.md > /tmp/scrape.json
```

Verify the JSON envelope:
- Confirm `"ok": true` and inspect `result.retrieval_issues` (must have no fatal issues such as `challenge_page`, `doi_url_mismatch`, `doi_title_mismatch`, or `invalid_title`).
- If a publisher returns a CAPTCHA / anti-bot wall, stop and report the block (or ask the user to handle it via an authorized API, OA copy, or visible browser UI). Never retry-loop a blocked site.

### 4. Classify Study Type & Subject Scope

```bash
study-type-classifier classify \
  --title "$TITLE" \
  --abstract "$ABSTRACT" \
  --body-file /tmp/article.md > /tmp/study-type.json
```

Check `study_type` (e.g. `meta_analysis`, `rct`, `cohort`, `in_vivo_animal`, `in_vitro`) and `subject_scope` (`human`, `animal`, `in_vitro`, `mixed`). Verify human vs. animal/preclinical scope matches the wiki's editorial policy before drafting claims.

### 5. Archive an Immutable Source Copy

```bash
source-archiver capture "$URL" \
  --output-dir "$SOURCE_ARCHIVE_DIR" \
  ${DOI:+--doi "$DOI"} \
  ${TITLE:+--title "$TITLE"} \
  > /tmp/archive.json
```

Add `--upload-proton` only when Proton Drive upload is configured and requested.

### 6. Match Candidate Wiki Articles

```bash
markdown-wiki-tools --repo "$RESEARCH_WIKI_REPO" \
  ${RESEARCH_WIKI_DOMAIN:+--domain "$RESEARCH_WIKI_DOMAIN"} \
  ${RESEARCH_WIKI_CACHE:+--cache "$RESEARCH_WIKI_CACHE"} \
  match --title "$TITLE" --text-file /tmp/article.md --limit 5 > /tmp/candidates.json
```

Review the top candidate files and verify the wiki passes lint:

```bash
markdown-wiki-tools --repo "$RESEARCH_WIKI_REPO" \
  ${RESEARCH_WIKI_DOMAIN:+--domain "$RESEARCH_WIKI_DOMAIN"} \
  lint --limit 20
```

### 7. Assemble Packet, Author Plan, Dry-Run Draft & Publish Draft PR

Combine `/tmp/scrape.json` (`result`), `/tmp/study-type.json`, and `/tmp/archive.json` into a source packet JSON file (`/tmp/packet.json`).

**Preferred (agent-orchestrated, single-session — zero nested LLM calls & zero KV-cache eviction on single-slot local servers):**
1. Read `$RESEARCH_POLICY_FILE` (and `$RESEARCH_SKILL_FILE` if set) plus the target candidate page in `$RESEARCH_WIKI_REPO`.
2. Author `/tmp/plan.json` directly in your current session (`action`, `target_path`, `target_entity`, `study_type`, `tags`, `bullets` with verbatim `source_quote`, `heading`, `subsection`, `claim_kind`, `evidence_scope`).
3. Validate `/tmp/plan.json` deterministically:
   ```bash
   wiki-research-publisher validate-plan --packet /tmp/packet.json --plan /tmp/plan.json
   ```
4. Dry-run `draft --plan` first (no LLM call; renders Markdown diff & checks formatting):
   ```bash
   wiki-research-publisher draft \
     --packet /tmp/packet.json \
     --plan /tmp/plan.json \
     --repo "$RESEARCH_WIKI_REPO" \
     ${RESEARCH_WIKI_DOMAIN:+--domain "$RESEARCH_WIKI_DOMAIN"}
   ```
5. Only run `publish --plan` when explicitly authorized by the user:
   ```bash
   wiki-research-publisher publish \
     --packet /tmp/packet.json \
     --plan /tmp/plan.json \
     --repo "$RESEARCH_WIKI_REPO" \
     ${RESEARCH_WIKI_DOMAIN:+--domain "$RESEARCH_WIKI_DOMAIN"}
   ```

*(Alternative for headless/cron scripts without an active orchestrating agent: omit `--plan` and pass `--policy "$RESEARCH_POLICY_FILE" --backend local` or `--backend freehand` to let `wiki-research-publisher` call the LLM itself. Never pass `--backend freehand` from inside an already-running `freehand-local` session.)*

- Always open **draft PRs** by default (never pass `--ready` or auto-merge unless explicitly instructed).
- If figures/images need hosting for the article, upload them via `cloudinary-uploader upload <files...> --validate-url`.

### 8. Mark Processed & Maintain Backups

Only after the article is published or explicitly dispositioned:

```bash
scholar-alerts mark-processed --article-key "$ARTICLE_KEY"
```

(This marks the article and all sibling alert mentions sharing the same `paper_key` as processed.)

## Post-Review Revision & Rule Distillation

When a human leaves PR review comments on a published draft PR:
- Apply feedback in an isolated worktree: `wiki-research-publisher revise-pr ...`
- Distill durable editorial rules (with regression gating): `wiki-research-publisher distill-pr ...`
