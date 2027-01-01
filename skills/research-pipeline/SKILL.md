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

## Production Workflow Overview

In production, operator review and batch extraction run through:
- **`research-dashboard`** — local triage, review, and draft-approval desk over `alerts.db` and private extraction outputs.
- **`section_batch`** (`research-pipeline/evals/section_batch.py`, also invoked via `evals/intake.py --sections`) — bounded, quote-verified section extraction that produces review packets checked against the normalized source.
- **`research-test` / `research-autopilot`** — bounded controller runs for single-article or scheduled unattended execution.

Keep all manual step artifacts in a private per-article directory (never world-readable shared temp paths):

```bash
umask 077
ARTICLE_DIR="$(mktemp -d)"
```

## End-to-End Manual Workflow

Follow these nine steps in order to take one article from alert selection through verified archival, study classification, editorial review, and diff-bound draft publication.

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
  --markdown-out "$ARTICLE_DIR/article.md" > "$ARTICLE_DIR/scrape.json"
```
Verify `"ok": true` and zero fatal `retrieval_issues` (`challenge_page`, `robot_page`, `access_denied`, `empty_document`, `invalid_title`, `doi_url_mismatch`, `doi_title_mismatch`).

**Never attempt to solve or bypass a CAPTCHA, anti-bot challenge, or proof-of-work gate.** When a publisher serves a challenge wall or paywall:
1. Retry with sanctioned open-access recovery (`--oa-pdf-fallback` with `UNPAYWALL_EMAIL` configured).
2. If a verified DOI and title are available and full text is blocked, recover a matching abstract via the sanctioned registry endpoint:
   ```bash
   scholar-scraper registry-abstract \
     --doi "$DOI" \
     --title "$TITLE" \
     --url "$URL" > "$ARTICLE_DIR/registry-abstract.json"
   ```
3. If sanctioned fallbacks fail, stop and report the block to the user (the user can supply a local PDF or HTML snapshot via `--html-file`). See [`references/scraping.md`](references/scraping.md).

Before drafting, check the publication status and look for a journal version of any preprint.
For Natural Healing, identify the studied intervention and the outcome attributable to it.
Alert words, a disease, a biomarker, a sampling technique or a prognostic association alone
do not qualify. If the source is retracted, outside scope, or lacks usable evidence, record
a skip plan (`"action": "skip"` with a specific `"skip_reason"`). When the main study is outside scope, also check
a verified full introduction for an explicitly cited effect of a named natural item.
Use a separate reviewed `background_fact` proposal with the exact passage and its marker.
Cite the article actually read, disclose the unchecked underlying work and preserve
species, preparation and uncertainty. Never promote such a statement to a trial result.
For primary evidence preserve the overall finding before any subgroup, each ingredient,
the exact endpoint and any small sample size given in the source quote. Do not invent an entity or a category to meet a PR target.

### 4. Classify Study Type & Subject Scope
```bash
study-type-classifier classify \
  --title "$TITLE" \
  --abstract "$ABSTRACT" \
  --body-file "$ARTICLE_DIR/article.md" > "$ARTICLE_DIR/study-type.json"
```
Map `result.label` and `result.scope` to `study_type` and `subject_scope` before drafting claims.

### 5. Archive Immutable Source Copy
```bash
source-archiver capture "$URL" \
  --output-dir "${SOURCE_ARCHIVE_DIR:-./archives}" \
  ${DOI:+--doi "$DOI"} \
  ${TITLE:+--title "$TITLE"} > "$ARTICLE_DIR/archive.json"
```
Add `--upload-proton` only when configured and requested. See [`references/archival.md`](references/archival.md).

Use `METADATA_PATH="$(jq -er .result.metadata_path "$ARTICLE_DIR/archive.json")"`.
Run `source-archiver verify "$METADATA_PATH" --text-out "$ARTICLE_DIR/verified.txt"`.
Open the saved file and verify title or DOI plus substantive article text. Check for cookie
prompts and challenge pages even after a successful capture. When full text is unavailable, use the controller to preserve a matching, substantive
abstract separately. Cite only findings stated there and retain its visible evidence
note. Never infer outcomes from the title, a login page or the reference list.
If details are missing, prefer a narrower account attributed to the authors. Keep
null results, population and uncertainty. A contradiction or identity mismatch
requires review. A verified abstract may proceed to a reviewed draft.

### 6. Match Target Wiki Pages & Check Lint
```bash
markdown-wiki-tools --repo "$RESEARCH_WIKI_REPO" \
  ${RESEARCH_WIKI_DOMAIN:+--domain "$RESEARCH_WIKI_DOMAIN"} \
  ${RESEARCH_WIKI_CACHE:+--cache "$RESEARCH_WIKI_CACHE"} \
  match --title "$TITLE" --text-file "$ARTICLE_DIR/article.md" --limit 5 > "$ARTICLE_DIR/candidates.json"
```
See [`references/wiki-tools.md`](references/wiki-tools.md) for `search`, `lint`, `tags`, and `audit-tags`.

### 7. Assemble Packet, Author Plan, Dry-Run Draft & Publish Draft PR

Construct `"$ARTICLE_DIR/packet.json"` as a **flat `SourcePacket` JSON object** (do not nest raw tool envelopes). Required/recognized `SourcePacket` fields:
- Required: `title`, `url` (falls back to `canonical_url` / `requested_url`)
- Metadata from `scrape.json` (`result`): `doi`, `pmid`, `journal`, `pub_date`, `authors`, `institutions`, `abstract`, `body_markdown` (or `body_text`), `keywords`
- From `study-type.json` (`result`): `study_type` (`result.label`), `subject_scope` (`result.scope`)
- From `archive.json` (`result`) & retrieval state: `archive_url`, `archive_sha256`, `coverage` (e.g. `full_text` or `abstract_only`)

**Preferred for agent-orchestrated runs (single session, zero nested LLM calls, zero KV-cache eviction on single-slot local servers):**
1. Read `$RESEARCH_POLICY_FILE` (and `$RESEARCH_SKILL_FILE` if set) plus the target wiki file.
2. Author `"$ARTICLE_DIR/plan.json"` directly matching `DraftPlan`:
   - Top-level fields:
     - `action`: `"update_existing"`, `"create_new"`, or `"skip"`
     - `target_path`: repo-relative Markdown path
     - `target_entity`: canonical entity name
     - `study_type`: study type label
     - `tags`: list of normalized tags
     - `opening_definition`: concise opening sentence (required for `"create_new"`, optional/empty for `"update_existing"`)
     - `skip_reason`: specific rationale when `"action": "skip"` (empty otherwise)
     - `bullets`: list of `ClaimBullet` objects, each containing:
       - `text`: proposed Markdown claim sentence (required)
       - `source_quote`: verbatim quote from the verified source supporting `text` (required)
       - `heading`: target top-level section heading (default `"## Healing Properties"`)
       - `subsection`: condition/topic subsection heading
       - `claim_kind`: `"source_finding"` or `"background_fact"`
       - `evidence_scope`: `"human"`, `"animal"`, `"in_vitro"`, `"computational"`, `"review_summary"`, or `"unknown"`
       - `certainty_quote`: verbatim source quote stating certainty, limitations, or sample/statistical qualification (when applicable)
   - Only include biological, pharmacological, or clinical **findings/outcomes** — omit pure methods, formulation, or synthesis/fabrication descriptions (e.g., how a hydrogel or assay was constructed). A concise outcome-level recap bullet under the primary condition subsection is acceptable even when individual mechanisms appear in other subsections.
   - Check publication dates against the journal page. Use ISO dates and distinguish acceptance from publication.
   - Compare abstract claims with results, tables and forest plots. Identify the population,
     comparison, time point and certainty. Distinguish subgroup interactions from within-group
     effects, and pooled results from background citations. Retain null results. If the data
     conflict, omit the disputed claim and flag it. Avoid first-line, dose or safety advice.
3. Validate deterministically:
   ```bash
   wiki-research-publisher validate-plan --packet "$ARTICLE_DIR/packet.json" --plan "$ARTICLE_DIR/plan.json"
   ```
4. Dry-run `draft --plan` first (no LLM call; checks open PR conflicts, rendered Markdown, and captures the diff SHA-256 for approval):
   ```bash
   wiki-research-publisher draft \
     --packet "$ARTICLE_DIR/packet.json" \
     --plan "$ARTICLE_DIR/plan.json" \
     --repo "$RESEARCH_WIKI_REPO" \
     ${RESEARCH_WIKI_DOMAIN:+--domain "$RESEARCH_WIKI_DOMAIN"} \
     --check-open-pr > "$ARTICLE_DIR/draft.json"
   ```
5. Publish a **draft PR** only when explicitly authorized by the user, passing `--expected-diff-sha256` from the approved draft so publication aborts before any git write if the rendered diff changed:
   ```bash
   DIFF_SHA256="$(jq -er .result.diff_sha256 "$ARTICLE_DIR/draft.json")"
   wiki-research-publisher publish \
     --packet "$ARTICLE_DIR/packet.json" \
     --plan "$ARTICLE_DIR/plan.json" \
     --repo "$RESEARCH_WIKI_REPO" \
     ${RESEARCH_WIKI_DOMAIN:+--domain "$RESEARCH_WIKI_DOMAIN"} \
     --expected-diff-sha256 "$DIFF_SHA256"
   ```

For scheduled runs use the controller. Leave every PR in draft for human review.

For figure/image hosting, see `cloudinary-uploader` in [`references/archival.md`](references/archival.md).

### 8. Mark Processed
Only after the paper is published or explicitly dispositioned:
```bash
scholar-alerts mark-processed --article-key "$ARTICLE_KEY"
```

## Post-Review Revision & Rule Distillation
- Apply human PR review feedback in an isolated worktree: `wiki-research-publisher revise-pr ...`
- Distill durable rules with regression gating: `wiki-research-publisher distill-pr ...`
