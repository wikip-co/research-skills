# research-skills diagrams

Visual architecture, symlink CLI surface, install flow, and lifecycle for distributing hardened agent skills.

Follow [[operation|the operating guide]] alongside these views. The [editable gallery](https://github.com/wikip-co/research-skills/tree/main/docs/diagrams) includes the source models and verification notes.

## Architecture

Skill repository, symlink installer, hardened `SKILL.md` boundaries, production tools, and standalone CLIs.

![research-skills Architecture](../docs/diagrams/architecture.png)

## Flow and failure paths

Skill discovery, non-symlink conflict safety stop, stale-link pruning, and contract validation exits.

![research-skills Flow and failure paths](../docs/diagrams/flow.png)

## Module dependencies

Installer script, `SKILL.md`, on-demand references, and `tests/test_skill_docs.py` contract checks.

![research-skills Module dependencies](../docs/diagrams/modules.png)

## Command entry points

`install-links.sh` modes (`install`, `--status`, `--uninstall`, `--target`) plus `unittest` verification.

![research-skills Command entry points](../docs/diagrams/cli.png)

## State machine

Symlink lifecycle across missing, linked, stale-pruned, and occupied non-symlink states.

![research-skills State machine](../docs/diagrams/lifecycle.png)

## Checked statechart

Bounded TLA+ verification of the owned-symlink removal path and refusal exits.

![research-skills Checked statechart](../docs/diagrams/statechart.png)
