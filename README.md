# research-skills

[Published guide](https://wikip-co.github.io/research-skills/) · [Component guide](lat.md/lat.md) · [Research handbook](https://wikip-co.github.io/wikip-research-project/)

[Architecture, commands, modules and behavior diagrams](docs/diagrams/README.md)

Reusable AI coding-agent skill (`SKILL.md` + on-demand `references/`) for the standalone `wikip-co` research toolchain (`scholar-alerts`, `scholar-scraper`, `study-type-classifier`, `source-archiver`, `markdown-wiki-tools`, `wiki-research-publisher`, `cloudinary-uploader`):

| Path | Purpose |
| --- | --- |
| [`skills/research-pipeline/SKILL.md`](skills/research-pipeline/SKILL.md) | Primary lean skill covering the full end-to-end research pipeline (single-session `--plan` publishing) and standalone tool usage |
| [`skills/research-pipeline/references/scraping.md`](skills/research-pipeline/references/scraping.md) | `scholar-scraper` backend selection, OA-PDF fallback, validation issues, benchmarks & `study-type-classifier` |
| [`skills/research-pipeline/references/wiki-tools.md`](skills/research-pipeline/references/wiki-tools.md) | `markdown-wiki-tools` duplicate citation checks, page matching, search, lint & tag audits |
| [`skills/research-pipeline/references/archival.md`](skills/research-pipeline/references/archival.md) | `source-archiver` PDF/HTML/PNG archival + Proton Drive upload, and `cloudinary-uploader` single/batch uploads |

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
