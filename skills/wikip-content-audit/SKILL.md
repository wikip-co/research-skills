---
name: wikip-content-audit
description: Periodically audit published articles in wikip-co/content and live wikip.co pages for factual/source mismatches, off-topic non-natural entries, retracted or duplicate citations, broken footnotes, frontmatter/heading defects, and live rendering issues, then open small grouped review-only GitHub PRs to fix or remove confirmed problems. Never auto-merge.
---

# Wikip Content Post-Publication Audit

Use this skill after publishing batches (or on a recurring schedule, e.g. weekly) to catch errors that slipped past automated checks, verify published claims against their primary sources, and open **review-only GitHub PRs** on `wikip-co/content` for human approval.

Read the detailed verification rubric and PR template on demand:
- Full 6-layer audit rubric, retraction checks & PR template → [`references/audit-checklist.md`](references/audit-checklist.md)

## Non-Negotiable Safety Boundaries

1. **Never auto-merge or push directly to `main`.** Every fix, narrowing, or removal MUST be opened as a GitHub pull request on `wikip-co/content` for explicit human review.
2. **Never solve or bypass CAPTCHAs or anti-bot walls** when re-checking cited sources. Use local archives (`$SOURCE_ARCHIVE_DIR`), sanctioned open-access lookups (`--oa-pdf-fallback`), or `scholar-scraper registry-abstract` only. If a source cannot be verified, flag it as `unverified_source` in the report instead of guessing.
3. **Never mix noisy cosmetic sweeps with factual/clinical fixes.** Separate P0/P1 factual, scope, retraction, and broken-citation PRs from optional P2 legacy cleanup.
4. **Use isolated private workspaces.** Keep all scratch files in a mode-`0700` temp directory (`umask 077 && AUDIT_DIR="$(mktemp -d)"`) and create PR branches only in a clean temporary `git worktree` off `origin/main`.

## Required Inputs & Scope Modes

Confirm environment paths (typically from `$HOME/.config/research-pipeline.env` or explicit flags):
- `RESEARCH_WIKI_REPO` — local `wikip-co/content` checkout
- `RESEARCH_WIKI_DOMAIN` — domain folder (default `Natural Healing`)
- `SOURCE_ARCHIVE_DIR` — local verified source archive directory
- `RESEARCH_POLICY_FILE` — editorial style guide

Choose one scope mode per audit run:

| Mode | When to use | How to select target pages |
| --- | --- | --- |
| **Recent-changes audit** *(recommended weekly)* | Check newly published or edited pages | `git -C "$RESEARCH_WIKI_REPO" log --since="7 days ago" --name-only --pretty=format: -- "$RESEARCH_WIKI_DOMAIN/*.md"` |
| **Targeted page audit** | Deep-check one substance or suspicious article | Explicit repo-relative paths under `Natural Healing/` |
| **Catalog structural sweep** | Catch lint, footnote, frontmatter, and tag drift across the whole wiki | `markdown-wiki-tools --repo "$RESEARCH_WIKI_REPO" lint` and `audit-tags` |

## End-to-End Audit Workflow

```bash
umask 077
AUDIT_DIR="$(mktemp -d)"
```

### 1. Refresh Clean Base & Collect Target Pages
```bash
git -C "$RESEARCH_WIKI_REPO" fetch origin main
git -C "$RESEARCH_WIKI_REPO" log origin/main --since="7 days ago" --name-only --pretty=format: -- "$RESEARCH_WIKI_DOMAIN" \
  | sort -u | grep '\.md$' > "$AUDIT_DIR/targets.txt" || true
```
Skip empty lists cleanly and report "0 changed articles in window."

### 2. Run Deterministic Structural & Citation Checks
```bash
markdown-wiki-tools --repo "$RESEARCH_WIKI_REPO" \
  ${RESEARCH_WIKI_CACHE:+--cache "$RESEARCH_WIKI_CACHE"} \
  lint > "$AUDIT_DIR/lint.json"

markdown-wiki-tools --repo "$RESEARCH_WIKI_REPO" \
  ${RESEARCH_WIKI_CACHE:+--cache "$RESEARCH_WIKI_CACHE"} \
  audit-tags > "$AUDIT_DIR/tags.json"
```
Inspect every target page for:
- `invalid_frontmatter`, `missing_or_invalid_title`, `undefined_footnotes` (PR-blocking defects)
- Malformed headings (`### ### ...`, skipped heading levels, duplicate identical headings)
- Duplicate DOI or URL footnotes assigned to two different footnote numbers on the same page
- Empty sections introduced by recent commits

### 3. Verify Scope, Citations & Claim-to-Source Fidelity
For each recently added or modified bullet (see [`references/audit-checklist.md`](references/audit-checklist.md)):
1. **Natural Healing scope check:** Flag non-natural interventions (synthetic drugs, diagnostic/prognostic blood scores, cancer pathology staging, surgical devices, pure chemistry fabrication) for narrowing or removal.
2. **Citation & retraction check:** Check each footnote's DOI/PMID against Crossref/PubMed metadata (via `scholar-scraper registry-abstract --doi "$DOI" --title "$TITLE" --url "$URL"`) and local `$SOURCE_ARCHIVE_DIR` to catch retracted papers, mismatched titles, or broken links.
3. **Claim fidelity check:** Compare the published sentence against the verified archive text or registry abstract:
   - Are animal/cell findings clearly labeled as preclinical rather than clinical proof?
   - Are exact substance, formulation, combination partners, species/population, comparator, sample size, and null/limitation qualifiers preserved?
   - Are abbreviations defined cleanly and free of ambiguous expansions?
   - Are repetitive filler phrases ("According to the authors...") avoided without distorting uncertainty?

### 4. Spot-Check Live `wikip.co` Delivery (Read-Only)
For recently merged pages, verify the rendered public page on `https://wikip.co/<slug>/`:
- Returns HTTP `200` and includes the recently added citation/section text.
- Contains zero broken `/site/source/_posts/` edit links and zero `/rss2.xml` heading handlers.
- Footnotes render as clickable anchors without raw broken Markdown.

### 5. Triage Findings by Severity

| Severity | Examples | Action |
| --- | --- | --- |
| **P0 — High risk** | Retracted paper, factually inverted claim, preclinical study overstated as human clinical cure, mismatched/fabricated citation, off-topic non-natural page | Open focused review PR immediately (fix, narrow, or remove) |
| **P1 — Quality defect** | Missing critical qualifier (species, formulation, null finding, small N), undefined footnote, duplicate DOI footnote, malformed heading, broken frontmatter | Open grouped review PR by page or topic |
| **P2 — Hygiene** | Legacy unused footnotes, minor tag case drift, optional wording polish | Log in report; open separate opt-in cleanup PR only when requested |

If `--dry-run` / report-only mode was requested, write a structured Markdown report (`$AUDIT_DIR/audit-report.md`) and stop without creating branches or PRs.

### 6. Open Focused Review-Only PRs (Isolated Worktree)
For confirmed P0/P1 findings:
1. Create an isolated worktree off `origin/main`:
   ```bash
   git -C "$RESEARCH_WIKI_REPO" worktree add -b "audit/$(date +%Y%m%d)-<slug>" "$AUDIT_DIR/wt" origin/main
   ```
2. Apply minimal, surgical Markdown edits (1–5 related pages per PR so human review takes <5 minutes).
3. Run deterministic lint verification on the modified worktree before committing:
   ```bash
   markdown-wiki-tools --repo "$AUDIT_DIR/wt" lint > "$AUDIT_DIR/post-lint.json"
   ```
   Confirm zero new `invalid_frontmatter`, `missing_or_invalid_title`, or `undefined_footnotes` errors on every changed file.
4. Commit with a clear message, push the branch, and open a **review-only GitHub PR** (`gh pr create`) using the evidence table template from [`references/audit-checklist.md`](references/audit-checklist.md).
5. Wait for the `content` PR lint workflow (`.github/workflows/markdown-lint.yml`) to report `success`, clean up the temporary worktree (`git -C "$RESEARCH_WIKI_REPO" worktree remove "$AUDIT_DIR/wt"`), and report all PR URLs to the user. **Never merge the PR.**

## Periodic Scheduling Example

To run a recurring weekly audit (e.g., Sunday evenings via `/schedule`), prompt:
> Use the `wikip-content-audit` skill to run a recent-changes audit over the last 7 days of `wikip-co/content`, verify live `wikip.co` rendering, open review-only PRs for any confirmed P0/P1 issues (never auto-merge), and summarize all findings.
