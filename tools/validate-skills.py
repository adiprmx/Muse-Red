#!/usr/bin/env python3
"""Validate every written Muse-Red skill against the library standard.

Checks per skill file under Arsenal/ (the agent wing):
- frontmatter present, name matches folder, description >= 80 chars
- authorization gate present
- required sections present (Workflow, Tooling, Evidence, Self-check)
- depth: >= 350 lines (the library depth standard)
- self-contained: no instruction to read a local file first
  (flags references to field-journal/, tool-index, references/ paths)
- English heuristic: no CJK characters

The planned-skill list comes from tree.json (the single two-wing index).
Without tree.json, every skill on disk is validated on its own merits.
Two layouts are supported: the repository layout
(Arsenal/<category>/<skill>/SKILL.md) and the installed Muse layout
(<custom-skills>/muse-red-<skill>/SKILL.md, router in muse-red/).

Usage: validate-skills.py [ROOT]   (default: the repo this tool lives in)

Exit code 0 = all written skills pass. Planned (unwritten) skills are
listed from tree.json but do not fail validation.
"""
import json, os, re, sys

MIN_LINES = 350
REQUIRED = ["## When to use", "Authorization", "## Workflow", "## Tooling", "Evidence", "Self-check"]
BAD_REFS = ["field-journal/", "tool-index", "../references/", "precedent-"]


def planned_skills(root):
    """slug -> category, from tree.json (repo root or installed router)."""
    for tree_path in (os.path.join(root, "tree.json"),
                      os.path.join(root, "muse-red", "tree.json")):
        if os.path.isfile(tree_path):
            doc = json.load(open(tree_path, encoding="utf-8"))
            return {s["slug"]: c["category"]
                    for c in doc.get("arsenal", {}).get("categories", [])
                    for s in c["skills"]}
    return None


def main():
    root = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else \
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    wing = "Arsenal" if os.path.isdir(os.path.join(root, "Arsenal")) else "Skills"
    planned = planned_skills(root)
    failures, checked = [], 0
    found = []  # (category or None, base slug, folder name, path, rel path)
    skills_root = os.path.join(root, wing)
    if os.path.isdir(skills_root):
        for cat_slug in sorted(os.listdir(skills_root)):
            cat_dir = os.path.join(skills_root, cat_slug)
            if not os.path.isdir(cat_dir):
                continue
            for skill_slug in sorted(os.listdir(cat_dir)):
                p = os.path.join(cat_dir, skill_slug, "SKILL.md")
                if os.path.isfile(p):
                    found.append((cat_slug, skill_slug, skill_slug, p,
                                  f"{wing}/{cat_slug}/{skill_slug}/SKILL.md"))
    elif os.path.isdir(os.path.join(root, "muse-red")):
        # Installed Muse layout: specialists sit directly under the
        # custom-skills directory as muse-red-<slug>/SKILL.md.
        for folder in sorted(os.listdir(root)):
            if not folder.startswith("muse-red-"):
                continue
            p = os.path.join(root, folder, "SKILL.md")
            if os.path.isfile(p):
                slug = folder[len("muse-red-"):]
                cat = planned.get(slug) if planned else None
                found.append((cat, slug, folder, p, f"{folder}/SKILL.md"))
    for cat_slug, skill_slug, folder, path, rel in found:
        checked += 1
        text = open(path, encoding="utf-8").read()
        lines = text.count("\n") + 1
        if planned is not None:
            if skill_slug not in planned:
                failures.append(f"{rel}: not in tree.json")
                continue
            if cat_slug is not None and planned[skill_slug] != cat_slug:
                failures.append(f"{rel}: tree.json category is {planned[skill_slug]}")
        m = re.match(r"^---\n(.*?)\n---", text, re.S)
        if not m:
            failures.append(f"{rel}: missing frontmatter")
            fm = ""
        else:
            fm = m.group(1)
        if f"name: {folder}" not in fm:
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
    print(f"written skills checked: {checked}")
    if planned is not None:
        missing = [s for s in planned if s not in {f[1] for f in found}]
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
