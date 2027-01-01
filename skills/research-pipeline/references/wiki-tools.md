# Markdown Wiki Maintenance & Matching Reference (`markdown-wiki-tools`)

Always pass `--repo <path>` (plus optional `--domain <subdir>` to scope searches/matches to one topic tree, and `--cache <sqlite-path>` on large wikis for fast incremental indexing). Keep temporary article text files inside a private directory created with `umask 077; ARTICLE_DIR="$(mktemp -d)"`:

```bash
WIKI_ARGS=(--repo "$RESEARCH_WIKI_REPO")
[[ -n "${RESEARCH_WIKI_DOMAIN:-}" ]] && WIKI_ARGS+=(--domain "$RESEARCH_WIKI_DOMAIN")
[[ -n "${RESEARCH_WIKI_CACHE:-}" ]] && WIKI_ARGS+=(--cache "$RESEARCH_WIKI_CACHE")
```

## 1. Duplicate Citation Check (`check-ref`)

Check whether a DOI, PMID, PMC ID, or URL is already cited anywhere in the wiki:

```bash
markdown-wiki-tools "${WIKI_ARGS[@]}" check-ref "10.3389/fnut.2020.00050"
markdown-wiki-tools "${WIKI_ARGS[@]}" check-ref "https://pmc.ncbi.nlm.nih.gov/articles/PMC13400019/"
```

## 2. Candidate Page Matching (`match`)

Rank existing wiki pages for an incoming paper:

```bash
markdown-wiki-tools "${WIKI_ARGS[@]}" match \
  --title "$TITLE" \
  --text-file "$ARTICLE_DIR/article.md" \
  ${ALERT_HINT:+--hint "$ALERT_HINT"} \
  --limit 10
```

## 3. Weighted Full-Text Search (`search`)

```bash
markdown-wiki-tools "${WIKI_ARGS[@]}" search "astaxanthin oxidative stress" --limit 10
```

## 4. Frontmatter, Route & Footnote Linting (`lint`)

Run before opening any PR or during wiki health audits:

```bash
markdown-wiki-tools "${WIKI_ARGS[@]}" lint --fail-on-issues
```

Optional toggles: `--no-require-tags`, `--no-routes`, `--no-footnotes`, `--limit N`.

## 5. Tag Hygiene & Variant Auditing (`tags` / `audit-tags`)

```bash
# Find case, spacing, or punctuation variants (e.g. "anti-inflammatory" vs "anti inflammatory")
markdown-wiki-tools "${WIKI_ARGS[@]}" audit-tags

# List tag frequencies or suggest similar tags
markdown-wiki-tools "${WIKI_ARGS[@]}" tags
```

Confirm canonical spellings with the user before bulk-normalizing tags, and re-run `lint --fail-on-issues` after edits.
