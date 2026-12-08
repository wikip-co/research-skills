# research-skills

Reusable AI coding-agent skills (`SKILL.md`) for the standalone `wikip-co` research toolchain:

| Skill | Purpose | CLIs Used |
| --- | --- | --- |
| [`research-pipeline`](skills/research-pipeline/SKILL.md) | End-to-end research workflow: sync & triage Scholar alerts → check duplicates → scrape & enrich → classify study type → archive source → match wiki pages → draft/publish PR → mark processed | All 7 CLIs |
| [`scholar-scraping`](skills/scholar-scraping/SKILL.md) | Targeted scholarly article & PDF acquisition, backend selection (`http`, `browse`, `firecrawl`, `scrapling`, `agent-browser`, `flaresolverr`, `browser-use`), OA-PDF recovery, and study-type classification | `scholar-scraper`, `study-type-classifier` |
| [`wiki-maintenance`](skills/wiki-maintenance/SKILL.md) | Search, entity matching, frontmatter/route/footnote linting, tag consolidation, and duplicate-citation checks across Markdown wikis | `markdown-wiki-tools` |
| [`source-archival`](skills/source-archival/SKILL.md) | Immutable PDF/HTML/PNG source archival with optional Proton Drive upload, plus single/batch Cloudinary media uploads | `source-archiver`, `cloudinary-uploader` |

## Prerequisites

Install the standalone `wikip-co` CLIs (editable from local checkouts or directly from GitHub via `uv tool install`):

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

## Install Symlinks Across Agent Profiles

Clone this repository locally and run [`scripts/install-links.sh`](scripts/install-links.sh) to symlink every skill in `skills/*` into your local agent skill directories (`~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills`, `~/.config/opencode/skills`, `~/.copilot/skills`, `~/.cursor/skills`, `~/.gemini/skills`, `~/.freehand/skills`, and `~/Tools/freehand/home/skills` / `$FREEHAND_HOME/skills`):

```bash
git clone https://github.com/wikip-co/research-skills.git ~/Projects/research-skills
cd ~/Projects/research-skills
./scripts/install-links.sh
```

Because each agent profile symlinks directly into this checkout, pulling updates propagates immediately to every agent:

```bash
git -C ~/Projects/research-skills pull
# Re-run install-links.sh only if brand-new skill directories were added:
~/Projects/research-skills/scripts/install-links.sh
```

Check symlink health or uninstall cleanly at any time:

```bash
./scripts/install-links.sh --status
./scripts/install-links.sh --uninstall
```

## Local Environment Configuration

These skills intentionally avoid hardcoding personal paths or secrets. Configure your local environment (shell profile or `.env` files passed via `--env-file`):

- `SCHOLAR_ALERTS_DB` / `SCHOLAR_ALERTS_RULES` — SQLite alerts catalog and JSON scoring ruleset
- `RESEARCH_WIKI_REPO` / `RESEARCH_WIKI_DOMAIN` / `RESEARCH_WIKI_CACHE` — Target Markdown wiki repo, optional domain subfolder, and SQLite index cache
- `RESEARCH_POLICY_FILE` / `RESEARCH_SKILL_FILE` — Editorial policy and distilled rules Markdown files for `wiki-research-publisher`
- `SOURCE_ARCHIVE_DIR` / `PROTON_DRIVE_ROOT` — Local archive root and optional Proton Drive folder
- `CLOUDINARY_URL` (or `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`) — Cloudinary credentials

## Optimizing Skills & Judges After Reviewing PRs

Once you have reviewed ~15–30 wiki draft PRs, see [`docs/skill-optimization.md`](docs/skill-optimization.md) for the offline `EvalOpt` + `SkillOpt` (`skillopt-sleep`) workflow to evolve a calibrated quality judge and text-space-optimized skills for frozen local models like `freehand-local`.

## License

MIT
