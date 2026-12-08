#!/usr/bin/env python3
"""Validate every written Muse-Red skill against the library standard.

Checks per skill file under Skills/:
- frontmatter present, name matches folder, description >= 80 chars
- authorization gate present
- required sections present (Workflow, Tooling, Evidence, Self-check)
- depth: >= 350 lines (the library depth standard)
- self-contained: no instruction to read a local file first
  (flags references to field-journal/, tool-index, references/ paths)
- English heuristic: no CJK characters

Exit code 0 = all written skills pass. Planned (unwritten) skills are
listed from catalogue.json but do not fail validation.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_LINES = 350
REQUIRED = ["## When to use", "Authorization", "## Workflow", "## Tooling", "Evidence", "Self-check"]
BAD_REFS = ["field-journal/", "tool-index", "../references/", "precedent-"]

def main():
    cat = json.load(open(os.path.join(ROOT, "catalogue.json")))
    planned = {}
    for c in cat:
        for s in c["skills"]:
            planned[s["slug"]] = (c["slug"], s)
    failures, checked = [], 0
    skills_root = os.path.join(ROOT, "Skills")
    found = []
    if os.path.isdir(skills_root):
        for cat_slug in sorted(os.listdir(skills_root)):
            cat_dir = os.path.join(skills_root, cat_slug)
            if not os.path.isdir(cat_dir):
                continue
            for skill_slug in sorted(os.listdir(cat_dir)):
                p = os.path.join(cat_dir, skill_slug, "SKILL.md")
                if os.path.isfile(p):
                    found.append((cat_slug, skill_slug, p))
    for cat_slug, skill_slug, path in found:
        checked += 1
        text = open(path, encoding="utf-8").read()
        lines = text.count("\n") + 1
        rel = f"Skills/{cat_slug}/{skill_slug}/SKILL.md"
        if skill_slug not in planned:
            failures.append(f"{rel}: not in catalogue.json")
            continue
        if planned[skill_slug][0] != cat_slug:
            failures.append(f"{rel}: catalogue category is {planned[skill_slug][0]}")
        m = re.match(r"^---\n(.*?)\n---", text, re.S)
        if not m:
            failures.append(f"{rel}: missing frontmatter")
            fm = ""
        else:
            fm = m.group(1)
        if f"name: {skill_slug}" not in fm:
            failures.append(f"{rel}: frontmatter name != folder name")
        dm = re.search(r"description:\s*(.+)", fm)
        if not dm or len(dm.group(1).strip()) < 80:
            failures.append(f"{rel}: description missing or < 80 chars (trigger quality)")
        if lines < MIN_LINES:
            failures.append(f"{rel}: depth {lines} lines < standard {MIN_LINES}")
        for req in REQUIRED:
            if req.lower() not in text.lower():
                failures.append(f"{rel}: missing section matching '{req}'")
        for bad in BAD_REFS:
            if bad in text:
                failures.append(f"{rel}: not self-contained, references '{bad}'")
        if re.search(r"[\u4e00-\u9fff]", text):
            failures.append(f"{rel}: contains CJK characters (skills are English-only)")
    missing = [s for s in planned if s not in {f[1] for f in found}]
    print(f"written skills checked: {checked}")
    print(f"planned, not yet written: {len(missing)}")
    if failures:
        print(f"\nFAILURES ({len(failures)}):")
        for f_ in failures:
            print(" -", f_)
        return 1
    print("all written skills pass the standard")
    return 0

if __name__ == "__main__":
    sys.exit(main())
