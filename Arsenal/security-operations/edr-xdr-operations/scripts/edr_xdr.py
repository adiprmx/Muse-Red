#!/usr/bin/env python3
"""edr-xdr-operations - operate the defender's own telemetry.

Two modes: `--triage` collects what an EDR sees on this host (processes,
listen ports, autoruns, recent binaries), and `--sigma` generates a Sigma rule
from a behaviour you describe, so detection work ships as code instead of prose.
"""
import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, sysinfo

SIGMA = """title: {title}
id: {uid}
status: experimental
description: {desc}
author: mred
date: {date}
logsource:
  product: {product}
  category: {category}
detection:
  selection:
{selection}
  condition: selection
falsepositives:
  - {fp}
level: {level}
tags:
  - attack.{tactic}
"""


def triage():
    checks = [
        ("proses", "ps aux 2>/dev/null | head -20", "tasklist /v 2>nul | head -20"),
        ("koneksi", "ss -tunp 2>/dev/null | head -20", "netstat -ano | findstr ESTABLISHED"),
        ("autorun", "ls -la /etc/cron* /etc/init.d 2>/dev/null | head -15",
         "reg query HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run"),
        ("service", "systemctl list-units --type=service --state=running 2>/dev/null | head",
         "sc query type= service state= all | findstr SERVICE_NAME"),
        ("file baru", "find / -xdev -newermt '-1 day' -type f 2>/dev/null | head -20",
         "dir /s /b /o-d C:\\Windows\\Temp\\*"),
    ]
    out = {}
    for name, posix, win in checks:
        out[name] = sysinfo.out(win if sysinfo.IS_WINDOWS else posix, timeout=25)
        log.ok(name)
        print("\n".join(out[name].splitlines()[:8]) if out[name] else "    (kosong)")
    return out


def sigma(args):
    fields = {}
    for kv in (args.field or []):
        if "=" in kv:
            k, v = kv.split("=", 1)
            fields[k] = v
    selection = "\n".join(f"    {k}|contains: '{v}'" for k, v in fields.items()) \
        if fields else "    Image|endswith: '\\\\powershell.exe'"
    return SIGMA.format(
        title=args.title or "Suspicious behaviour",
        uid=args.uid or "mred-" + str(abs(hash(args.title or "x")) % 10 ** 8),
        desc=args.desc or "Generated from mred behaviour description",
        date=__import__("datetime").date.today().isoformat(),
        product=args.product, category=args.category,
        selection=selection, fp=args.fp or "administrator scripts",
        level=args.level, tactic=args.tactic)


def run(a):
    log.banner("edr/xdr")
    if a.sigma:
        rule = sigma(a)
        if a.out:
            open(a.out, "w").write(rule)
            log.ok(f"sigma -> {a.out}")
        else:
            print(rule)
        return 0
    if a.triage:
        data = triage()
        if a.out:
            import json
            open(a.out, "w").write(json.dumps(data, indent=2))
            log.ok(f"triage -> {a.out}")
        return 0
    log.err("pakai --triage atau --sigma")
    return 1


def add_args(p):
    p.add_argument("--triage", action="store_true")
    p.add_argument("--sigma", action="store_true")
    p.add_argument("--title", default="")
    p.add_argument("--desc", default="")
    p.add_argument("--uid", default="")
    p.add_argument("--field", nargs="*", default=None, help="Image=cmd.exe")
    p.add_argument("--product", default="windows")
    p.add_argument("--category", default="process_creation")
    p.add_argument("--level", default="medium",
                   choices=["low", "medium", "high", "critical"])
    p.add_argument("--tactic", default="execution")
    p.add_argument("--fp", default="")
    p.add_argument("--out", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="edr_xdr", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
