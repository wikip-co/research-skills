#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_DIR="$REPO_ROOT/skills"

DEFAULT_TARGETS=(
  "$HOME/.agents/skills"
  "$HOME/.claude/skills"
  "$HOME/.codex/skills"
  "$HOME/.config/opencode/skills"
  "$HOME/.copilot/skills"
  "$HOME/.cursor/skills"
  "$HOME/.gemini/skills"
  "$HOME/.freehand/skills"
  "$HOME/Tools/freehand/home/skills"
)
if [[ -n "${FREEHAND_HOME:-}" ]]; then
  DEFAULT_TARGETS+=("${FREEHAND_HOME%/}/skills")
fi

MODE="install"
CUSTOM_TARGETS=()

usage() {
  cat <<EOF
Usage: $(basename "$0") [--status | --uninstall] [--target DIR ...]

Symlink every skill in $SKILLS_DIR into installed agent skill directories.

Options:
  --status        Show current symlink status across target directories.
  --uninstall     Remove symlinks pointing into this repository.
  --target DIR    Override target skill directory (repeatable).
  -h, --help      Show this help message.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --status) MODE="status"; shift ;;
    --uninstall) MODE="uninstall"; shift ;;
    --target)
      [[ $# -ge 2 ]] || { echo "Missing argument for --target" >&2; exit 2; }
      CUSTOM_TARGETS+=("$2")
      shift 2
      ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

TARGETS=()
declare -A SEEN_TARGETS=()
if [[ ${#CUSTOM_TARGETS[@]} -gt 0 ]]; then
  for dir in "${CUSTOM_TARGETS[@]}"; do
    if [[ -z "${SEEN_TARGETS[$dir]:-}" ]]; then
      SEEN_TARGETS["$dir"]=1
      TARGETS+=("$dir")
    fi
  done
else
  for dir in "${DEFAULT_TARGETS[@]}"; do
    parent="$(dirname "$dir")"
    if [[ ( -d "$dir" || -d "$parent" ) && -z "${SEEN_TARGETS[$dir]:-}" ]]; then
      SEEN_TARGETS["$dir"]=1
      TARGETS+=("$dir")
    fi
  done
fi

mapfile -t SKILLS < <(find "$SKILLS_DIR" -mindepth 1 -maxdepth 1 -type d -exec test -f "{}/SKILL.md" \; -print | sort)

if [[ ${#SKILLS[@]} -eq 0 ]]; then
  echo "No skills with SKILL.md found under $SKILLS_DIR" >&2
  exit 1
fi

# @lat: [[lat.md/operation#Resolve an agent instruction]]
for target_dir in "${TARGETS[@]}"; do
  case "$MODE" in
    install)
      mkdir -p "$target_dir"
      # Prune stale symlinks pointing to removed skills inside this repo
      for existing in "$target_dir"/*; do
        [[ -L "$existing" ]] || continue
        target="$(readlink "$existing")"
        if [[ "$target" == "$SKILLS_DIR/"* && ! -f "$target/SKILL.md" ]]; then
          rm "$existing"
          echo "pruned   $existing (removed skill)"
        fi
      done
      for skill_path in "${SKILLS[@]}"; do
        skill_name="$(basename "$skill_path")"
        link_path="$target_dir/$skill_name"
        if [[ -L "$link_path" ]]; then
          current="$(readlink "$link_path")"
          if [[ "$current" == "$skill_path" ]]; then
            echo "ok       $link_path -> $skill_path"
          else
            ln -sfn "$skill_path" "$link_path"
            echo "updated  $link_path -> $skill_path"
          fi
        elif [[ -e "$link_path" ]]; then
          echo "skipped  $link_path (exists and is not a symlink)" >&2
        else
          ln -s "$skill_path" "$link_path"
          echo "linked   $link_path -> $skill_path"
        fi
      done
      ;;
    uninstall)
      [[ -d "$target_dir" ]] || continue
      for skill_path in "${SKILLS[@]}"; do
        skill_name="$(basename "$skill_path")"
        link_path="$target_dir/$skill_name"
        if [[ -L "$link_path" && "$(readlink "$link_path")" == "$skill_path" ]]; then
          rm "$link_path"
          echo "removed  $link_path"
        fi
      done
      ;;
    status)
      for skill_path in "${SKILLS[@]}"; do
        skill_name="$(basename "$skill_path")"
        link_path="$target_dir/$skill_name"
        if [[ -L "$link_path" && "$(readlink "$link_path")" == "$skill_path" ]]; then
          echo "linked   $link_path -> $skill_path"
        elif [[ -L "$link_path" ]]; then
          echo "other    $link_path -> $(readlink "$link_path")"
        elif [[ -e "$link_path" ]]; then
          echo "conflict $link_path (non-symlink file/dir)"
        else
          echo "missing  $link_path"
        fi
      done
      ;;
  esac
done
