#!/usr/bin/env bash
# Muse-Red installer
# Copies the Muse-Red skill library into a Muse custom-skills directory.
#
# Usage:
#   ./install.sh                                # full install (prompts for target if interactive)
#   ./install.sh --target ~/workspace/custom-skills/muse-red
#   ./install.sh --category web                 # one category only
#   ./install.sh --target DIR --category web    # combined
#   ./install.sh --list                         # list categories with skill counts
#   ./install.sh --dry-run                      # show what would be copied
#
# Default target: ~/workspace/custom-skills/muse-red

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_DIR="$SCRIPT_DIR/Skills"
DEFAULT_TARGET="${HOME}/workspace/custom-skills/muse-red"

TARGET=""
CATEGORY=""
DRY_RUN=0
LIST_ONLY=0

usage() {
  sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
  exit "${1:-0}"
}

list_categories() {
  echo "Available categories:"
  for d in "$SKILLS_DIR"/*/; do
    [ -d "$d" ] || continue
    name=$(basename "$d")
    count=$(find "$d" -name SKILL.md | wc -l | tr -d ' ')
    printf "  %-22s %s skill(s)\n" "$name" "$count"
  done
}

while [ $# -gt 0 ]; do
  case "$1" in
    --target)   TARGET="$2"; shift 2 ;;
    --category) CATEGORY="$2"; shift 2 ;;
    --dry-run)  DRY_RUN=1; shift ;;
    --list)     LIST_ONLY=1; shift ;;
    -h|--help)  usage 0 ;;
    *)          echo "Unknown option: $1" >&2; usage 1 ;;
  esac
done

if [ "$LIST_ONLY" -eq 1 ]; then
  list_categories
  exit 0
fi

if [ ! -d "$SKILLS_DIR" ]; then
  echo "Error: Skills directory not found at $SKILLS_DIR" >&2
  exit 1
fi

# Interactive prompt if no target given
if [ -z "$TARGET" ]; then
  if [ -t 0 ]; then
    read -r -p "Install target [$DEFAULT_TARGET]: " TARGET || true
  fi
  TARGET="${TARGET:-$DEFAULT_TARGET}"
fi

# Validate category if specified
if [ -n "$CATEGORY" ]; then
  if [ ! -d "$SKILLS_DIR/$CATEGORY" ]; then
    echo "Error: Category '$CATEGORY' not found." >&2
    echo "" >&2
    list_categories >&2
    exit 1
  fi
fi

echo "Source:  $SCRIPT_DIR"
echo "Target:  $TARGET"
if [ -n "$CATEGORY" ]; then
  echo "Scope:   category '$CATEGORY' + master router (SKILL.md)"
else
  echo "Scope:   full library + master router (SKILL.md)"
fi
echo

if [ "$DRY_RUN" -eq 1 ]; then
  echo "[dry-run] Would copy:"
  echo "  $TARGET/SKILL.md"
  if [ -n "$CATEGORY" ]; then
    find "$SKILLS_DIR/$CATEGORY" -name SKILL.md | sed "s|^$SKILLS_DIR|  $TARGET/Skills|"
  else
    find "$SKILLS_DIR" -name SKILL.md | sed "s|^$SKILLS_DIR|  $TARGET/Skills|"
  fi
  exit 0
fi

mkdir -p "$TARGET"
cp "$SCRIPT_DIR/SKILL.md" "$TARGET/SKILL.md"

if [ -n "$CATEGORY" ]; then
  mkdir -p "$TARGET/Skills/$CATEGORY"
  cp -r "$SKILLS_DIR/$CATEGORY/." "$TARGET/Skills/$CATEGORY/"
else
  mkdir -p "$TARGET/Skills"
  cp -r "$SKILLS_DIR/." "$TARGET/Skills/"
fi

skill_count=$(find "$TARGET" -name SKILL.md | wc -l | tr -d ' ')
echo "Installed $skill_count SKILL.md file(s) to $TARGET (including the master router)."
echo "Muse will route from $TARGET/SKILL.md; each specialist skill is self-contained."
