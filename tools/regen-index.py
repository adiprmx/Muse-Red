#!/usr/bin/env python3
"""Regenerate tree.json — the single index of both Muse-Red wings.

tree.json covers the whole tree:
- arsenal: every category and skill (slug, title, focus, path, status),
  refreshed from the files on disk under Arsenal/
- library: every bilingual Library pair (paths, title, level, kind),
  refreshed from the files on disk under Library/

The Arsenal metadata (titles/focus lines) is carried in tree.json itself;
this script refreshes statuses, paths, totals, and the Library section
from disk, so drift between the index and the tree fails CI.
"""
import json, os, re, sys

MIN_LINES = 350


def wing(root):
    """The agent wing's folder name (Arsenal; Skills in pre-1.0.13 clones)."""
    return "Arsenal" if os.path.isdir(os.path.join(root, "Arsenal")) else "Skills"


def arsenal_metadata(root):
    """Category/skill metadata from the existing index, if any."""
    tree_path = os.path.join(root, "tree.json")
    if os.path.isfile(tree_path):
        doc = json.load(open(tree_path, encoding="utf-8"))
        return [
            {"slug": c["category"], "title": c["title"],
             "skills": [{"slug": s["slug"], "title": s["title"], "focus": s["focus"]}
                        for s in c["skills"]]}
            for c in doc.get("arsenal", {}).get("categories", [])
        ]
    return []


def library_pairs(root):
    lib = os.path.join(root, "Library")
    pairs = []
    if not os.path.isdir(lib):
        return pairs
    for dirpath, _dirs, files in os.walk(lib):
        for fn in sorted(files):
            if not fn.endswith(".md") or fn.endswith(".id.md"):
                continue
            en = os.path.join(dirpath, fn)
            rel_en = os.path.relpath(en, root).replace(os.sep, "/")
            rel_id = rel_en[:-3] + ".id.md"
            text = open(en, encoding="utf-8").read()
            title = ""
            m = re.search(r"^#\s+(.+)$", text, re.M)
            if m:
                title = m.group(1).strip()
            level = ""
            m = re.search(r"\*\*Level:\*\*\s*<kbd>([^<]+)</kbd>", text)
            if not m:
                m = re.search(r"^Level:\s*(.+)$", text, re.M)
            if m:
                level = m.group(1).strip()
            if rel_en == "Library/README.md":
                kind = "front-door"
            elif fn == "README.md":
                kind = "index"
            elif fn == "mindmap.md":
                kind = "mindmap"
            else:
                kind = "chapter"
            pairs.append({
                "path_en": rel_en,
                "path_id": rel_id if os.path.isfile(os.path.join(root, rel_id)) else None,
                "title": title,
                "level": level,
                "kind": kind,
            })
    pairs.sort(key=lambda p: p["path_en"])
    return pairs


def main():
    root = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else \
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    w = wing(root)
    cat = arsenal_metadata(root)
    categories, written, validated = [], 0, 0
    for c in cat:
        entry = {"category": c["slug"], "title": c["title"], "skills": []}
        for s in c["skills"]:
            p = os.path.join(root, w, c["slug"], s["slug"], "SKILL.md")
            status = "planned"
            if os.path.isfile(p):
                n = open(p, encoding="utf-8").read().count("\n") + 1
                status = "validated" if n >= MIN_LINES else "written"
                written += 1
                if status == "validated":
                    validated += 1
            entry["skills"].append({
                "slug": s["slug"], "title": s["title"], "focus": s["focus"],
                "path": f"{w}/{c['slug']}/{s['slug']}/SKILL.md", "status": status,
            })
        categories.append(entry)
    total = sum(len(c["skills"]) for c in cat)
    pairs = library_pairs(root)
    doc = {
        "name": "Muse-Red",
        "schema": 1,
        "totals": {
            "skills": total,
            "categories": len(cat),
            "written": written,
            "validated": validated,
            "library_files": 2 * len(pairs),
            "library_pairs": len(pairs),
        },
        "arsenal": {"wing": w, "categories": categories},
        "library": {"wing": "Library", "pairs": pairs},
    }
    with open(os.path.join(root, "tree.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"tree.json: {total} skills / {len(cat)} categories "
          f"(written={written}, validated={validated}), "
          f"Library {len(pairs)} pairs / {2 * len(pairs)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
