# Scholar Scraping & Study Classification Reference

Always create a private temporary working directory (`umask 077; ARTICLE_DIR="$(mktemp -d)"`) rather than writing artifacts to shared world-visible temp paths.

## 1. Check Available Backends

```bash
scholar-scraper backends
```

| Backend | Best For | Trade-offs |
| --- | --- | --- |
| `http` | Open-access & static publishers (PMC, Springer, Nature, Frontiers, MDPI) | Fastest (~0.5–2s); uses `curl_cffi` Chrome TLS impersonation if `[fast]` is installed, else stdlib `urllib` |
| `browse` | JS-heavy and publisher-protected sites (Wiley, OUP, Taylor & Francis, ACS, PubMed, SAGE) | Drives your real browser via `anomalyco/browse` Rust CLI with chunked `files.write()` HTML capture |
| `firecrawl` | Local/remote Firecrawl API (`POST /v1/scrape`) | Clean JS rendering + native Markdown when local Firecrawl service is running |
| `agent-browser` | Isolated headless Chromium runs | Clean isolated session, slower (~3s), lower pass rate on strict academic publishers |
| `scrapling` | Optional `[scrapling]` stealth fetcher | Headless stealth Chromium |
| `browser-use` | Optional `[browser-use]` agentic browser | Heavier; use only when scripted interaction is required |

## 2. Common Commands

```bash
umask 077
ARTICLE_DIR="$(mktemp -d)"

# Recommended ladder with Unpaywall/citation OA-PDF recovery
scholar-scraper scrape "$URL" \
  --backends http,browse \
  --oa-pdf-fallback \
  --markdown-out "$ARTICLE_DIR/article.md"

# Preview publisher PDF-gate URL canonicalization without fetching
scholar-scraper canonicalize "$URL"

# Sanctioned Crossref + Europe PMC abstract recovery when a publisher blocks scraping
scholar-scraper registry-abstract \
  --doi "$DOI" \
  --title "$TITLE" \
  --url "$URL"

# Offline extraction from a saved HTML snapshot or local PDF
scholar-scraper scrape "$URL" --html-file snapshot.html --no-enrich
scholar-scraper scrape ./paper.pdf --no-enrich

# Force a specific backend and timeout
scholar-scraper scrape "$URL" --backends browse --timeout 40 --markdown-out "$ARTICLE_DIR/article.md"
```

## 3. Validation & Enrichment Issues

Inspect `result.retrieval_issues` in the JSON output:
- **Fatal issues (reject scrape):** `empty_document`, `invalid_title`, `challenge_page`, `robot_page`, `access_denied`, `doi_url_mismatch`, `doi_title_mismatch`.
- **Non-fatal quality warnings:** `abstract_only`, `content_too_short`, `missing_abstract`. When `abstract_only` occurs on a paywalled paper, re-run with `--oa-pdf-fallback` (and `UNPAYWALL_EMAIL` configured) to check for an open-access PDF copy.
- **Anti-bot / CAPTCHA gates:** Never attempt to solve, click through, or bypass a CAPTCHA, anti-bot challenge, or proof-of-work wall. Instead, use sanctioned fallbacks (`--oa-pdf-fallback` or `scholar-scraper registry-abstract --doi "$DOI" --title "$TITLE" --url "$URL"`), or halt and report the block to the user so they can provide a local PDF or HTML snapshot (`--html-file`).

## 4. Study-Type & Scope Classification

```bash
# Single study
study-type-classifier classify \
  --title "$TITLE" \
  --abstract "$ABSTRACT" \
  --body-file "$ARTICLE_DIR/article.md"

# Batch JSONL stream
study-type-classifier classify-batch input.jsonl > "$ARTICLE_DIR/classified.jsonl"
```

Always check `subject_scope` (`human`, `animal`, `in_vitro`, `mixed`) and `evidence_tier` so preclinical/rodent findings are never framed as human clinical outcomes.

## 5. Head-to-Head Backend Benchmarks

```bash
umask 077
BENCH_DIR="$(mktemp -d)"

uv run --directory ~/Projects/scholar-scraper python benchmarks/bench_backends.py \
  --live \
  --backends http,browse,agent-browser \
  --output-json "$BENCH_DIR/arena.json" \
  --output-md "$BENCH_DIR/arena.md"
```
*(Pass `--check-robots` to enforce RFC 9309 `robots.txt` checks; skipped by default.)*
