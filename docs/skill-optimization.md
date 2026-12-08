# Optimizing Research Skills & Evaluators (`EvalOpt` + `SkillOpt`)

Once you have reviewed and merged **15–30 real wiki draft PRs**, you have everything needed to turn your human editorial preferences into an automated, validation-gated improvement loop — especially valuable when running a frozen local model (e.g., `qwen4-35b-a3b` via `freehand-local` on `127.0.0.1:8080/v1`).

This guide follows the open-source **Microsoft Research AgentOpt** pattern:
- **`EvalOpt`** ([`microsoft/EvalOpt`](https://github.com/microsoft/EvalOpt)) — evolves a calibrated JSON quality evaluator (`final.json`) from your pairwise PR review edits.
- **`SkillOpt` / `skillopt-sleep`** ([`microsoft/SkillOpt`](https://github.com/microsoft/SkillOpt)) — treats `SKILL.md` and your editorial `skill.md` as trainable text-space parameters, keeping edits only when they improve held-out validation scores.
- **`SkillLens` principles** ([`microsoft/SkillLens`](https://github.com/microsoft/SkillLens)) — parallel extraction + hierarchical merging (never unbounded appending) and strict A/B testing against a baseline to prevent *negative transfer* on smaller local models.

---

## Prerequisites

1. **15–30 reviewed wiki PRs** where an initial AI draft was revised by a human (via `wiki-research-publisher revise-pr` or direct commits on the PR branch) before merging.
2. **Saved session traces** (automatic if you run `freehand-local`, which writes traces under `$FREEHAND_HOME/trace/`, or `wiki-research-publisher revise-pr --trace-dir ...`).
3. **An OpenAI-compatible inference endpoint** — either your local server (`http://127.0.0.1:8080/v1`) or a cloud API for the offline optimization pass.

---

## Phase 1: Export Pairwise Preferences from Reviewed PRs

Each human-reviewed PR gives you a free labeled preference pair:
- **Candidate A (rejected / weaker):** the initial AI draft commit on the PR branch
- **Candidate B (preferred / stronger):** the final human-approved diff before merge

For each merged PR `#N` in your wiki repo, extract both diffs and record a split (**~70% train / ~30% held-out test**):

```bash
# Inspect commit SHAs on a merged/reviewed PR
gh pr view "$PR_NUM" --repo "$WIKI_REPO_SLUG" --json commits,baseRefName,title

# Initial AI draft diff (first commit vs base)
git -C "$RESEARCH_WIKI_REPO" diff "${BASE_SHA}..${FIRST_COMMIT_SHA}" > "pairs/pr-${PR_NUM}-draft.diff"

# Human-approved final diff (last commit vs base)
git -C "$RESEARCH_WIKI_REPO" diff "${BASE_SHA}..${FINAL_COMMIT_SHA}" > "pairs/pr-${PR_NUM}-final.diff"
```

Keep the held-out test set untouched during optimization — it is your safeguard against overfitting and negative transfer.

---

## Phase 2: Evolve a Calibrated Judge with `EvalOpt`

Instead of relying on an uncalibrated hand-written LLM critic, use `EvalOpt` to evolve a reusable JSON rubric (`final.json`) aligned with your actual editorial taste:

```bash
git clone https://github.com/microsoft/EvalOpt.git ~/Tools/EvalOpt
cd ~/Tools/EvalOpt
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

# Point at local OpenAI-compatible server (or frontier API for stronger judge evolution)
export EVALOPT_BASE_URL="http://127.0.0.1:8080/v1"
export EVALOPT_API_KEY="none"
export EVALOPT_MODEL="qwen4-35b-a3b"
```

1. **Write a small seed evaluator spec** covering your wiki's editorial criteria (e.g., accurate human vs. animal/preclinical scoping, grounded `source_quote` fidelity, non-promotional tone, clean footnote formatting, no duplicate citations).
2. **Feed your `(draft, final)` PR pairs** into `EvalOpt` so it mines disagreements, refines observation checks + scoring rules, and verifies that each revision actually improved agreement with your human edits.
3. **Validate on your held-out PR pairs** — keep `final.json` only if it beats the seed evaluator's agreement rate on the held-out split.

Once calibrated, `final.json` serves two roles:
- **Pre-PR quality gate / best-of-N selector:** Generate 2–3 drafts locally with `freehand-local` / `wiki-research-publisher draft --backend freehand`, score them with `final.json`, and open a draft PR only for the top-scoring candidate.
- **Reward/validation signal for `SkillOpt`** in Phase 3.

---

## Phase 3: Evolve Skills in Text Space with `SkillOpt` (`skillopt-sleep`)

Now optimize your `SKILL.md` (in `wikip-co/research-skills`) and/or your distilled editorial `skill.md` (used by `wiki-research-publisher --skill`) against a frozen model:

```bash
uv tool install skillopt
```

### Optimization loop (offline / nightly)
1. **Harvest trajectories:** Gather recent `freehand-local` traces (`$FREEHAND_HOME/trace/`) and `wiki-research-publisher` draft/validation outcomes.
2. **Mine failures:** Identify recurring failure modes (e.g., missed `check-ref`, mis-scoped preclinical claims, truncated JSON plans, wrong section placement, noisy citations).
3. **Propose bounded edits:** Apply small, surgical `add` / `delete` / `replace` updates (never let a skill file grow unbounded — merge overlapping rules hierarchically, per `SkillLens`).
4. **Validation gate (mandatory):** Replay both the prior skill and candidate skill on your **held-out papers**, scoring with deterministic validators (`validate-plan`, `markdown-wiki-tools lint --fail-on-issues`) + your `EvalOpt` `final.json` rubric.
5. **Promote only on verified gain:**
   - If the candidate skill beats the baseline on held-out cases with no regressions, commit it to `wikip-co/research-skills` (or promote via `wiki-research-publisher distill-pr --promote`).
   - Because all agents (including `freehand-local`) symlink into `~/Projects/research-skills/skills/*`, a single `git commit` / `git pull` upgrades every agent simultaneously.
   - If the candidate ties or regresses on held-out cases (negative transfer), discard it.

---

## Lightweight Alternative (Before You Have 15+ PRs)

Until you accumulate enough PR pairs for `EvalOpt`/`SkillOpt`, use the built-in single-PR distillation loop already shipped in `wiki-research-publisher`:

```bash
wiki-research-publisher \
  --policy "$RESEARCH_POLICY_FILE" \
  --skill "$RESEARCH_SKILL_FILE" \
  distill-pr \
  --initial-diff "pairs/pr-${PR_NUM}-draft.diff" \
  --merged-diff "pairs/pr-${PR_NUM}-final.diff" \
  --cases-json ./regression-cases.json \
  --teacher freehand \
  --ledger ./distill-ledger.jsonl \
  --promote
```
