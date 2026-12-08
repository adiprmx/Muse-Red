#!/usr/bin/env bash
# Muse-Red installer: copy skills into a Muse custom-skills directory.
set -euo pipefail
TARGET="${HOME}/workspace/custom-skills/muse-red"
CATEGORY=""
LIST=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGET="$2"; shift 2;;
    --category) CATEGORY="$2"; shift 2;;
    --list) LIST=1; shift;;
    *) echo "unknown option: $1" >&2; exit 2;;
  esac
done
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ "$LIST" == "1" ]]; then
  ls "$SRC/Skills" 2>/dev/null || echo "no Skills/ yet (library under construction)"
  exit 0
fi
mkdir -p "$TARGET"
cp "$SRC/SKILL.md" "$TARGET/SKILL.md"
if [[ -n "$CATEGORY" ]]; then
  mkdir -p "$TARGET/Skills/$CATEGORY"
  cp -r "$SRC/Skills/$CATEGORY/." "$TARGET/Skills/$CATEGORY/"
else
  mkdir -p "$TARGET/Skills"
  cp -r "$SRC/Skills/." "$TARGET/Skills/" 2>/dev/null || true
fi
echo "Muse-Red installed to $TARGET"
