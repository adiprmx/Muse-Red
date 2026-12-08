#!/usr/bin/env python3
"""Regenerate muse-skills.json from catalogue.json + on-disk skill files.

A skill's status is 'written' when Skills/<cat>/<skill>/SKILL.md exists,
'validated' when it also passes the depth standard (>= 350 lines),
otherwise it stays 'planned'.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_LINES = 350

def main():
    cat = json.load(open(os.path.join(ROOT, "catalogue.json")))
    out, written, validated = [], 0, 0
    for c in cat:
        entry = {"category": c["slug"], "title": c["title"], "skills": []}
        for s in c["skills"]:
            p = os.path.join(ROOT, "Skills", c["slug"], s["slug"], "SKILL.md")
            status = "planned"
            if os.path.isfile(p):
                n = open(p, encoding="utf-8").read().count("\n") + 1
                status = "validated" if n >= MIN_LINES else "written"
                written += 1
                if status == "validated":
                    validated += 1
            entry["skills"].append({"slug": s["slug"], "title": s["title"], "focus": s["focus"],
                                    "path": f"Skills/{c['slug']}/{s['slug']}/SKILL.md", "status": status})
        out.append(entry)
    total = sum(len(c["skills"]) for c in cat)
    doc = {"name": "Muse-Red", "total_skills": total, "categories": len(cat),
           "written": written, "validated": validated, "categories_detail": out}
    with open(os.path.join(ROOT, "muse-skills.json"), "w") as f:
        json.dump(doc, f, indent=2)
    print(f"muse-skills.json: {total} skills / {len(cat)} categories, written={written}, validated={validated}")

if __name__ == "__main__":
    main()
