# Post-Publication Audit Checklist & PR Template

Use this reference alongside [`../SKILL.md`](../SKILL.md) during `wikip-content-audit` runs.

## 1. Structural & Citation Checks (Deterministic)

Check every changed or sampled file under `Natural Healing/`:
- **Frontmatter:** Valid YAML between `---` markers; scalar `title` present; `tags` is a clean YAML list without case/plural duplicates (`audit-tags`).
- **Headings:** Valid hierarchy (`##` → `###` → `####`), zero doubled markers (`### ### ...`), zero duplicate sibling headings, no empty headings introduced by recent commits.
- **Footnotes:**
  - Every inline `[^N]` has a matching `[^N]: ...` definition (zero `undefined_footnotes`).
  - No two footnote definitions cite the same canonical DOI or normalized URL (strip trailing `/full`, `/abstract`, `/pdf`, `.pdf`, `.full`, `/epdf`, `/html` while preserving balanced parentheses).
  - Footnote links use valid HTTPS DOI/PubMed/publisher URLs and include archive links only when verified.

## 2. Natural Healing Scope Violations (P0)

Flag for removal or narrowing if an article or section centers on:
- Synthetic pharmaceuticals or biologic drugs (e.g., omalizumab, chemotherapy regimens, standard antihypertensives) unless a named natural substance is the studied adjunctive intervention and clearly labeled as adjunctive.
- Diagnostic biomarkers, prognostic scores, or pathology grading (e.g., Naples Prognostic Score, tumor budding, CA-125) without a studied natural intervention.
- Pure material fabrication, chemical synthesis, or assay-engineering steps without a biological or clinical outcome.
- Disease prevalence/epidemiology studies with no natural intervention tested.

## 3. Claim-to-Source Fidelity Rubric (P0 / P1)

Compare each published bullet against the verified archive (`$SOURCE_ARCHIVE_DIR`) or `scholar-scraper registry-abstract` output:

| Check | Pass condition | Fail severity |
| --- | --- | --- |
| **Publication status** | Not retracted, withdrawn, or replaced by an erratum that reverses the result | **P0** |
| **Direction & numbers** | Effect direction, outcome metric, and statistical significance match source | **P0** |
| **Species / model** | Animal (`rats`, `mice`), cell (`in vitro`, `PC12`), and human clinical studies are explicitly distinguished; no preclinical result phrased as human therapy | **P0** |
| **Substance & formulation** | Exact extract, active compound, dose form, and combination partners preserved (do not collapse a multi-herb blend into one ingredient) | **P1** |
| **Qualifiers & null results** | Overall effect reported alongside subgroups; null outcomes, small sample sizes, and uncertainty ("may", "associated") retained | **P1** |
| **Secondary / cited claims** | Background findings cited inside another paper's introduction are explicitly attributed to the consulted paper and never presented as a primary trial finding | **P1** |
| **Abbreviations** | Domain acronyms expanded only from the paper's own definition; ambiguous acronyms not guessed | **P1** |

## 4. Live Website Spot-Check (`https://wikip.co/`)

For each recently merged Markdown file `Natural Healing/.../<slug>.md`:
1. Fetch `https://wikip.co/<slug>/` (read-only HTTP GET) and verify status `200`.
2. Confirm a short distinctive phrase or DOI from the recent commit appears in the rendered HTML.
3. Confirm the rendered HTML contains **zero** `/site/source/_posts/` links and **zero** `/rss2.xml` heading click handlers.
4. Confirm footnote references render as valid HTML links (not broken raw `[^N]` text).

## 5. Review-Only PR Body Template

Use this exact structure when opening an audit PR on `wikip-co/content`:

```markdown
## Post-Publication Content Audit — <YYYY-MM-DD>

**Scope:** <e.g., 7-day recent changes / targeted page audit>
**Merge policy:** Review-only PR opened by `wikip-content-audit` — requires human approval before merge.

### Findings Addressed

| Page | Heading / Line | Severity | Issue Category | Evidence (DOI / Archive / Quote) | Proposed Change |
| --- | --- | --- | --- | --- | --- |
| `Natural Healing/.../example.md` | `### Inflammation` | P0 | Preclinical overstated as clinical | DOI `10.xxxx/...` (verified archive): study conducted in Wistar rats, not humans | Narrow wording to specify adult male Wistar rats |

### Verification
- `markdown-wiki-tools lint`: zero new `invalid_frontmatter`, `missing_or_invalid_title`, or `undefined_footnotes` errors on changed files.
- Independent source verification performed without bypassing publisher access controls.
- Remaining P2 / unverified items (if any) listed below for separate review.
```
