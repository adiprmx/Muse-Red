#!/usr/bin/env bash
# Muse-Red installer
# Installs the Arsenal at Muse's discoverable custom-skill depth:
#   <target>/muse-red/SKILL.md                 master router
#   <target>/muse-red-<skill>/SKILL.md         specialist skills
# The prefix prevents collisions with a user's existing custom skills.
# The Library (human wing) is opt-in via --with-library and lands in
# <target>/muse-red/Library/.
#
# Usage:
#   ./install.sh                                # non-interactive full install
#   ./install.sh --target ~/workspace/custom-skills
#   ./install.sh --category web                 # one category only
#   ./install.sh --target DIR --category web    # combined
#   ./install.sh --with-library                 # also copy the Library/ human wing
#   ./install.sh --list                         # list categories with skill counts
#   ./install.sh --dry-run                      # show what would be copied
#
# Default target: ~/workspace/custom-skills
# For compatibility, a target ending in /muse-red is treated as its parent
# custom-skills directory. Category data comes from tree.json when python3
# is available; otherwise it is read from the Arsenal tree directly.
# Pre-1.0.13 clones (old agent-wing layout) are still accepted as a source.
# If this script is piped without the repository beside it, it clones the
# public repository to a temporary directory and re-runs from there.

set -euo pipefail

REPO_URL="https://github.com/adiprmx/Muse-Red.git"
SCRIPT_PATH="${BASH_SOURCE[0]:-$0}"
SCRIPT_DIR=""
if [ -f "$SCRIPT_PATH" ]; then
  SCRIPT_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"
fi

if [ -z "$SCRIPT_DIR" ] || { [ ! -d "$SCRIPT_DIR/Arsenal" ] && [ ! -d "$SCRIPT_DIR/Skills" ]; }; then
  if [ "${MUSE_RED_BOOTSTRAPPED:-0}" = "1" ]; then
    echo "Error: Muse-Red source tree not found after bootstrap." >&2
    exit 1
  fi
  if ! command -v git >/dev/null 2>&1; then
    echo "Error: git is required to bootstrap Muse-Red." >&2
    exit 1
  fi
  BOOTSTRAP_DIR="$(mktemp -d)"
  echo "Muse-Red source not found beside installer; cloning $REPO_URL ..."
  git clone --depth 1 "$REPO_URL" "$BOOTSTRAP_DIR/Muse-Red"
  MUSE_RED_BOOTSTRAPPED=1 exec "$BOOTSTRAP_DIR/Muse-Red/install.sh" "$@"
fi

if [ -d "$SCRIPT_DIR/Arsenal" ]; then
  WING="Arsenal"
else
  WING="Skills"
fi
WING_DIR="$SCRIPT_DIR/$WING"
DEFAULT_TARGET="${HOME}/workspace/custom-skills"

TARGET=""
CATEGORY=""
DRY_RUN=0
LIST_ONLY=0
WITH_LIBRARY=0

usage() {
  sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'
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
    --target)
      [ $# -ge 2 ] || { echo "Error: --target needs a directory." >&2; exit 1; }
      TARGET="$2"; shift 2 ;;
    --category)
      [ $# -ge 2 ] || { echo "Error: --category needs a category." >&2; exit 1; }
      CATEGORY="$2"; shift 2 ;;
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

# Never prompt: piped, scripted, and interactive runs all take the same
# explicit target or the same sane default.
TARGET="${TARGET:-$DEFAULT_TARGET}"
case "$TARGET" in
  "~") TARGET="$HOME" ;;
  "~/"*) TARGET="$HOME/${TARGET#~/}" ;;
esac
# Compatibility: older instructions used .../custom-skills/muse-red as the
# target. The discoverable layout needs the custom-skills directory itself.
if [ "$(basename "$TARGET")" = "muse-red" ]; then
  TARGET="$(dirname "$TARGET")"
fi

if [ -n "$CATEGORY" ] && [ ! -d "$WING_DIR/$CATEGORY" ]; then
  echo "Error: Category '$CATEGORY' not found." >&2
  echo "" >&2
  list_categories >&2
  exit 1
fi

if [ -n "$CATEGORY" ]; then
  SOURCE_GLOB="$WING_DIR/$CATEGORY"
else
  SOURCE_GLOB="$WING_DIR"
fi

# Collect specialist skill files without depending on Python.
SKILL_FILES=()
if [ -n "$CATEGORY" ]; then
  FIND_DEPTH=2
else
  FIND_DEPTH=3
fi
while IFS= read -r -d '' file; do
  SKILL_FILES+=("$file")
done < <(find "$SOURCE_GLOB" -mindepth "$FIND_DEPTH" -maxdepth "$FIND_DEPTH" -name SKILL.md -print0 | sort -z)

if [ "${#SKILL_FILES[@]}" -eq 0 ]; then
  echo "Error: no specialist SKILL.md files found under $SOURCE_GLOB" >&2
  exit 1
fi

echo "Source:  $SCRIPT_DIR ($WING/)"
echo "Target:  $TARGET"
if [ -n "$CATEGORY" ]; then
  echo "Scope:   category '$CATEGORY' + master router"
else
  echo "Scope:   full $WING + master router"
fi
if [ "$WITH_LIBRARY" -eq 1 ]; then
  echo "         + Library/ (human wing)"
fi
echo "Layout:  $TARGET/muse-red/SKILL.md + $TARGET/muse-red-<skill>/SKILL.md"
echo

if [ "$DRY_RUN" -eq 1 ]; then
  echo "[dry-run] Would copy:"
  echo "  $TARGET/muse-red/SKILL.md"
  [ -f "$SCRIPT_DIR/tree.json" ] && echo "  $TARGET/muse-red/tree.json"
  for file in "${SKILL_FILES[@]}"; do
    slug="$(basename "$(dirname "$file")")"
    echo "  $TARGET/muse-red-$slug/SKILL.md"
  done
  if [ "$WITH_LIBRARY" -eq 1 ]; then
    find "$SCRIPT_DIR/Library" -name '*.md' | sed "s|^$SCRIPT_DIR/Library|  $TARGET/muse-red/Library|"
  fi
  exit 0
fi

mkdir -p "$TARGET/muse-red"
cp "$SCRIPT_DIR/SKILL.md" "$TARGET/muse-red/SKILL.md"
[ -f "$SCRIPT_DIR/tree.json" ] && cp "$SCRIPT_DIR/tree.json" "$TARGET/muse-red/tree.json"
# shared runtime for the executable skills
if [ -d "$SCRIPT_DIR/tools/lib" ]; then
  mkdir -p "$TARGET/muse-red/lib"
  cp -r "$SCRIPT_DIR/tools/lib/." "$TARGET/muse-red/lib/"
fi

installed=0
for file in "${SKILL_FILES[@]}"; do
  slug="$(basename "$(dirname "$file")")"
  dest_dir="$TARGET/muse-red-$slug"
  mkdir -p "$dest_dir"
  # Folder and frontmatter name must agree for skill discovery/validation.
  # Rewrite only the first name: line; the methodology is byte-identical
  # apart from that installed identity.
  awk -v slug="muse-red-$slug" '
    !done && /^name:[[:space:]]*/ { print "name: " slug; done=1; next }
    { print }
  ' "$file" > "$dest_dir/SKILL.md"
  # executable skill: copy its scripts beside the SKILL.md
  if [ -d "$(dirname "$file")/scripts" ]; then
    cp -r "$(dirname "$file")/scripts" "$dest_dir/scripts"
    chmod +x "$dest_dir"/scripts/*.py 2>/dev/null || true
  fi
  installed=$((installed + 1))
done

if [ "$WITH_LIBRARY" -eq 1 ]; then
  mkdir -p "$TARGET/muse-red/Library"
  cp -r "$SCRIPT_DIR/Library/." "$TARGET/muse-red/Library/"
fi

echo "SUCCESS: Muse-Red installed: $installed specialist skill(s) + master router landed in $TARGET (router: $TARGET/muse-red/SKILL.md; specialists: $TARGET/muse-red-<skill>/SKILL.md)."
echo "Next: read $TARGET/muse-red/SKILL.md, then confirm the authorized target and scope with your user before any active step."
