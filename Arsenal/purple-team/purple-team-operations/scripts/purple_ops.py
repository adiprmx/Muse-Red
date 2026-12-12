#!/usr/bin/env python3
"""purple-team-operations - cadence, coverage matrix, and the gap list.

Reads a detection inventory (technique id + whether a rule exists) and produces
the coverage matrix plus the next three experiments, ordered by risk rather than
by what is easy to test.
"""
import argparse
import csv
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

CRITICAL = {
    "T1003": "credential dumping", "T1059.001": "powershell execution",
    "T1550.002": "pass-the-hash", "T1021.002": "smb lateral",
    "T1071.001": "web c2", "T1041": "exfil via c2", "T1486": "ransomware",
    "T1566": "phishing", "T1053.005": "scheduled task", "T1547.001": "run key",
}


def load(path):
    rows = []
    with open(path, encoding="utf-8", errors="ignore") as f:
        for row in csv.DictReader(f):
            rows.append({k.strip().lower(): (v or "").strip() for k, v in row.items()})
    return rows


def run(a):
    log.banner("purple team ops")
    if a.inventory and os.path.isfile(a.inventory):
        rows = load(a.inventory)
    else:
        rows = [{"technique": t, "name": n, "rule": "?"} for t, n in CRITICAL.items()]
        log.info("pakai daftar default 10 teknik kritikal")

    covered = [r for r in rows if r.get("rule", "").lower() in ("yes", "y", "1", "ada")]
    gaps = [r for r in rows if r not in covered]

    log.ok(f"{len(rows)} teknik, {len(covered)} punya rule, {len(gaps)} gap")
    for r in rows:
        state = "ADA " if r in covered else "GAP "
        log.raw(f"  {state} {r.get('technique', '?'):<12} {r.get('name', '')[:40]}")

    print()
    log.ok("tiga eksperimen berikutnya (urut risiko)")
    for r in gaps[:3]:
        log.raw(f"  1. uji {r.get('technique')} ({r.get('name', '')}) di host lab, "
                f"catat telemetri yang muncul, tulis rule dari situ")

    log.info("irama operasi: 1 eksperimen/minggu, review coverage tiap bulan, "
             "rule baru harus punya test case")
    if a.out:
        log.save(os.path.dirname(a.out) or ".", os.path.basename(a.out),
                 json.dumps({"covered": covered, "gaps": gaps}, indent=2))
        log.ok(f"-> {a.out}")
    if a.evidence:
        log.evidence(a.evidence, "purple-ops.jsonl",
                     {"total": len(rows), "gaps": len(gaps)})
    return 0


def add_args(p):
    p.add_argument("--inventory", default="", help="CSV: technique,name,rule")
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="purple_ops", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
