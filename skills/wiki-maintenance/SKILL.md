---
name: wiki-maintenance
description: Search, match incoming research papers to target pages, check duplicate citations, lint frontmatter/routes/footnotes, and audit/consolidate tags across YAML-frontmatter Markdown wikis using markdown-wiki-tools.
---

# Markdown Wiki Maintenance & Matching

Use this skill when inspecting, searching, linting, auditing tags, checking duplicate references, or matching incoming articles against a YAML-frontmatter Markdown wiki repository with `markdown-wiki-tools`.

## Common Flags

Always pass `--repo <path>` (and optional `--domain <subdir>` to scope searches/matches to a single topic tree). For large wikis (>200 files), pass `--cache <sqlite-path>` to reuse incremental mtime/size indexing:

```bash
WIKI_ARGS=(--repo "$RESEARCH_WIKI_REPO")
[[ -n "${RESEARCH_WIKI_DOMAIN:-}" ]] && WIKI_ARGS+=(--domain "$RESEARCH_WIKI_DOMAIN")
[[ -n "${RESEARCH_WIKI_CACHE:-}" ]] && WIKI_ARGS+=(--cache "$RESEARCH_WIKI_CACHE")
```

## 1. Check Duplicate Citations (`check-ref`)

Before citing or drafting a new entry for a paper, check whether its DOI, PMID, PMC ID, or URL already exists anywhere in the wiki:

```bash
markdown-wiki-tools "${WIKI_ARGS[@]}" check-ref "10.3389/fnut.2020.00050"
markdown-wiki-tools "${WIKI_ARGS[@]}" check-ref "https://pmc.ncbi.nlm.nih.gov/articles/PMC13400019/"
```

## 2. Rank Candidate Target Pages (`match`)

Find the best-matching existing wiki articles for an incoming study:

```bash
markdown-wiki-tools "${WIKI_ARGS[@]}" match \
  --title "$TITLE" \
  --text-file /tmp/article.md \
  ${ALERT_HINT:+--hint "$ALERT_HINT"} \
  --limit 10
```

Inspect returned candidate scores, matched aliases/tags, and file paths before deciding whether to update an existing page or propose a new one.

## 3. Weighted Full-Text Search (`search`)

```bash
markdown-wiki-tools "${WIKI_ARGS[@]}" search "astaxanthin oxidative stress" --limit 10
```

## 4. Lint Frontmatter, Routes & Footnotes (`lint`)

Run before opening any PR or during periodic wiki health checks:

```bash
markdown-wiki-tools "${WIKI_ARGS[@]}" lint --fail-on-issues
```

Checks include:
- Valid YAML frontmatter parsing and required tags (disable with `--no-require-tags`)
- Duplicate route / permalink detection (disable with `--no-routes`)
- Orphaned or missing footnote references/definitions (disable with `--no-footnotes`)

## 5. Tag Hygiene & Variant Auditing (`tags` / `audit-tags`)

```bash
# Find case, spacing, or punctuation variants (e.g. "anti-inflammatory" vs "anti inflammatory")
markdown-wiki-tools "${WIKI_ARGS[@]}" audit-tags

# Inspect tag frequencies or find near-duplicates
markdown-wiki-tools "${WIKI_ARGS[@]}" tags
```

Before normalizing tags across files, confirm the canonical spelling with the user and re-run `lint --fail-on-issues` after edits.
