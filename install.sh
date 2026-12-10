#!/usr/bin/env bash
# Muse-Red installer
# Copies the Muse-Red Arsenal (agent wing) into a Muse custom-skills directory.
# The Library (human wing) is opt-in via --with-library.
#
# Usage:
#   ./install.sh                                # full install (prompts for target if interactive)
#   ./install.sh --target ~/workspace/custom-skills/muse-red
#   ./install.sh --category web                 # one category only
#   ./install.sh --target DIR --category web    # combined
#   ./install.sh --with-library                 # also copy the Library/ human wing
#   ./install.sh --list                         # list categories with skill counts
#   ./install.sh --dry-run                      # show what would be copied
#
# Default target: ~/workspace/custom-skills/muse-red
# Category data comes from tree.json (the two-wing index) when python3
# is available; otherwise it is read from the Arsenal tree directly.
# Pre-1.0.13 clones (old agent-wing layout) are still accepted as a source.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d "$SCRIPT_DIR/Arsenal" ]; then
  WING="Arsenal"
elif [ -d "$SCRIPT_DIR/Skills" ]; then
  WING="Skills"
else
  echo "Error: agent wing (Arsenal/) not found at $SCRIPT_DIR" >&2
  exit 1
fi
WING_DIR="$SCRIPT_DIR/$WING"
DEFAULT_TARGET="${HOME}/workspace/custom-skills/muse-red"

TARGET=""
CATEGORY=""
DRY_RUN=0
LIST_ONLY=0
WITH_LIBRARY=0

usage() {
  sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'
  exit "${1:-0}"
}

list_categories() {
  echo "Available categories:"
  if [ -f "$SCRIPT_DIR/tree.json" ] && command -v python3 >/dev/null 2>&1; then
    python3 - "$SCRIPT_DIR/tree.json" <<'PYEOF'
import json, sys
doc = json.load(open(sys.argv[1], encoding="utf-8"))
for c in doc["arsenal"]["categories"]:
    print(f"  {c['category']:<22} {len(c['skills'])} skill(s)")
PYEOF
  else
    for d in "$WING_DIR"/*/; do
      [ -d "$d" ] || continue
      name=$(basename "$d")
      count=$(find "$d" -name SKILL.md | wc -l | tr -d ' ')
      printf "  %-22s %s skill(s)\n" "$name" "$count"
    done
  fi
}

while [ $# -gt 0 ]; do
  case "$1" in
    --target)       TARGET="$2"; shift 2 ;;
    --category)     CATEGORY="$2"; shift 2 ;;
    --dry-run)      DRY_RUN=1; shift ;;
    --list)         LIST_ONLY=1; shift ;;
    --with-library) WITH_LIBRARY=1; shift ;;
    -h|--help)      usage 0 ;;
    *)              echo "Unknown option: $1" >&2; usage 1 ;;
  esac
done

if [ "$LIST_ONLY" -eq 1 ]; then
  list_categories
  exit 0
fi

if [ -z "$TARGET" ]; then
  if [ -t 0 ]; then
    read -r -p "Install target [$DEFAULT_TARGET]: " TARGET || true
  fi
  TARGET="${TARGET:-$DEFAULT_TARGET}"
fi

if [ -n "$CATEGORY" ]; then
  if [ ! -d "$WING_DIR/$CATEGORY" ]; then
    echo "Error: Category '$CATEGORY' not found." >&2
    echo "" >&2
    list_categories >&2
    exit 1
  fi
fi

echo "Source:  $SCRIPT_DIR ($WING/)"
echo "Target:  $TARGET"
if [ -n "$CATEGORY" ]; then
  echo "Scope:   category '$CATEGORY' + master router (SKILL.md)"
else
  echo "Scope:   full $WING + master router (SKILL.md)"
fi
if [ "$WITH_LIBRARY" -eq 1 ]; then
  echo "         + Library/ (human wing)"
fi
echo

if [ "$DRY_RUN" -eq 1 ]; then
  echo "[dry-run] Would copy:"
  echo "  $TARGET/SKILL.md"
  [ -f "$SCRIPT_DIR/tree.json" ] && echo "  $TARGET/tree.json"
  if [ -n "$CATEGORY" ]; then
    find "$WING_DIR/$CATEGORY" -name SKILL.md | sed "s|^$WING_DIR|  $TARGET/$WING|"
  else
    find "$WING_DIR" -name SKILL.md | sed "s|^$WING_DIR|  $TARGET/$WING|"
  fi
  if [ "$WITH_LIBRARY" -eq 1 ]; then
    find "$SCRIPT_DIR/Library" -name '*.md' | sed "s|^$SCRIPT_DIR|  $TARGET|"
  fi
  exit 0
fi

mkdir -p "$TARGET"
cp "$SCRIPT_DIR/SKILL.md" "$TARGET/SKILL.md"
[ -f "$SCRIPT_DIR/tree.json" ] && cp "$SCRIPT_DIR/tree.json" "$TARGET/tree.json"

if [ -n "$CATEGORY" ]; then
  mkdir -p "$TARGET/$WING/$CATEGORY"
  cp -r "$WING_DIR/$CATEGORY/." "$TARGET/$WING/$CATEGORY/"
else
  mkdir -p "$TARGET/$WING"
  cp -r "$WING_DIR/." "$TARGET/$WING/"
fi

if [ "$WITH_LIBRARY" -eq 1 ]; then
  mkdir -p "$TARGET/Library"
  cp -r "$SCRIPT_DIR/Library/." "$TARGET/Library/"
fi

skill_count=$(find "$TARGET" -name SKILL.md | wc -l | tr -d ' ')
echo "Installed $skill_count SKILL.md file(s) to $TARGET (including the master router)."
echo "Muse will route from $TARGET/SKILL.md; each specialist skill is self-contained."
