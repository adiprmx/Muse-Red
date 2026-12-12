#!/usr/bin/env python3
"""muse-run - execute any Arsenal script by name.

  python3 tools/muse-run.py --list
  python3 tools/muse-run.py sqli --help
  python3 tools/muse-run.py sqli "https://t/?id=1" --dump users

Registry comes from the tree on disk (Arsenal/<cat>/<skill>/scripts/*.py).
No hardcoded list: add a script, it appears here.
"""
import argparse
import os
import re
import runpy
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "tools", "lib")


def discover():
    reg = {}
    per_skill = {}
    arsenal = os.path.join(ROOT, "Arsenal")
    if not os.path.isdir(arsenal):
        return reg
    for cat in sorted(os.listdir(arsenal)):
        cdir = os.path.join(arsenal, cat)
        if not os.path.isdir(cdir):
            continue
        for skill in sorted(os.listdir(cdir)):
            sdir = os.path.join(cdir, skill, "scripts")
            if not os.path.isdir(sdir):
                continue
            for f in sorted(os.listdir(sdir)):
                if not f.endswith(".py") or f.startswith("_"):
                    continue
                entry = f[:-3]
                rec = (os.path.join(sdir, f), cat, skill)
                per_skill.setdefault(skill, []).append((entry, rec))
                # alias tingkat-berkas: selalu unik
                for alias in {entry, entry.replace("_", "-")}:
                    reg.setdefault(alias, rec)
                    reg.setdefault(alias.replace("offensive-", ""), rec)

    # alias tingkat-skill: pilih skrip yang namanya cocok dengan nama skill
    for skill, recs in per_skill.items():
        target = next((r for e, r in recs if e.replace("_", "-") == skill), recs[0][1])
        aliases = {skill, skill.replace("offensive-", ""), skill.split("-")[-1],
                   skill.split("-")[0]}
        for alias in list(aliases):
            aliases.add(alias.split("-")[0])
            words = [w for w in re.split(r"[-_]", alias) if w]
            if len(words) > 1:
                aliases.add("".join(w[0] for w in words))
        if "-" in skill:
            head, _, tail = skill.partition("-")
            if len(tail) > 4:
                aliases.add(f"{head}-{tail[:3]}")
        for alias in aliases:
            reg.setdefault(alias, target)
    # nama pendek yang biasa dipakai operator
    for short, full in {"r2": "radare2-analysis", "disk": "digital-forensics",
                        "fuzz": "offensive-fuzzing", "adcs": "adcs-abuse",
                        "ti": "threat-intelligence", "bin-diff": "binary-diff"}.items():
        if full in reg:
            reg.setdefault(short, reg[full])
    return reg


def main():
    reg = discover()
    argv = sys.argv[1:]
    if not argv or argv[0] in ("-l", "--list"):
        print(f"muse-run - {len(set(v[0] for v in reg.values()))} scripts\n")
        seen = set()
        for name, (path, cat, skill) in sorted(reg.items()):
            if path in seen:
                continue
            seen.add(path)
            print(f"  {name:<34} {cat}/{skill}")
        return 0
    cmd = argv.pop(0)
    if cmd not in reg:
        parts = [p for p in re.split(r"[-_]", cmd) if p]
        cand = {name for name in reg
                if parts and all(p in name for p in parts)}
        stems = {reg[n][0] for n in cand}
        if len(stems) == 1:
            cmd = next(iter(cand))
    if cmd not in reg:
        print(f"tidak ada script '{cmd}'. lihat: muse-run --list", file=sys.stderr)
        return 2
    path, _, _ = reg[cmd]
    sys.path.insert(0, LIB)
    sys.argv = [path] + argv
    runpy.run_path(path, run_name="__main__")
    return 0


if __name__ == "__main__":
    sys.exit(main())
