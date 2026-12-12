#!/usr/bin/env python3
"""detection-engineering - one detection, three query languages.

Takes a detection spec (field, operator, value) and emits Splunk SPL, Sentinel
KQL and Elastic EQL, plus the test plan that proves the rule fires. This is how a
detection moves from idea to shipped content without three rewrites.
"""
import argparse
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

OPS = {"contains", "equals", "startswith", "endswith", "regex", "gt", "lt"}


def splunk(fields, table):
    cond = " ".join(f'{f}="{v}"' if op == "equals" else f'{f}=*{v}*'
                    for f, op, v in fields)
    return (f"{table} {cond}\n"
            f"| stats count min(_time) as first max(_time) as last by host {fields[0][0]}\n"
            f"| where count > 0")


def kql(fields, table):
    conds = []
    for f, op, v in fields:
        if op == "equals":
            conds.append(f'{f} == "{v}"')
        elif op == "contains":
            conds.append(f'{f} contains "{v}"')
        elif op == "startswith":
            conds.append(f'{f} startswith "{v}"')
        elif op == "regex":
            conds.append(f'{f} matches regex "{v}"')
        else:
            conds.append(f'{f} {op} {v}')
    return (f"{table}\n| where " + " and ".join(conds) +
            "\n| project TimeGenerated, Computer, " +
            ", ".join(dict.fromkeys(f for f, _, _ in fields)))


def eql(fields, table):
    conds = [f'{f} : "{v}"' for f, op, v in fields if op in ("equals", "contains")]
    return (f"{table} where " + " and ".join(conds) + "\n"
            f"| keep host.name, process.command_line")


def sigma(fields, table, level):
    sel = []
    for f, op, v in fields:
        if op == "equals":
            sel.append(f"      {f}: '{v}'")
        elif op == "contains":
            sel.append(f"      {f}|contains: '{v}'")
        elif op == "startswith":
            sel.append(f"      {f}|startswith: '{v}'")
        elif op == "regex":
            sel.append(f"      {f}|re: '{v}'")
        else:
            sel.append(f"      {f}|{op}: {v}")
    setext = "selection:\n" + "\n".join(sel) + "\n  condition: selection"
    return (f"title: {table} detection\nstatus: experimental\nlevel: {level}\n"
            f"logsource:\n  product: windows\n  category: process_creation\n"
            f"detection:\n  {setext}")


def run(a):
    log.banner("detection engineering")
    fields = []
    for spec in (a.field or []):
        parts = spec.split(":", 2)
        if len(parts) == 3 and parts[1] in OPS:
            fields.append((parts[0], parts[1], parts[2]))
        elif "=" in spec:
            f, v = spec.split("=", 1)
            fields.append((f, "contains", v))
        else:
            log.warn(f"spec tidak valid: {spec} (format field:op:value)")
    if not fields:
        log.err("contoh: --field 'Image:endswith:powershell.exe' --field 'CommandLine:contains:-enc'")
        return 1

    table = a.table or "process_creation"
    out = {
        "sigma": sigma(fields, table, a.level or "high"),
        "splunk": splunk(fields, "source=*:Security" if "process" in table else table),
        "kql": kql(fields, "SecurityEvent" if "process" in table else table),
        "eql": eql(fields, "process where true" if "process" in table else table),
    }
    for name, text in out.items():
        log.ok(name)
        print(text)
        print()

    log.ok("rencana uji")
    for line in ("jalankan atomic test yang memicu rule",
                 "pastikan alert muncul < 5 menit",
                 "jalankan benign action yang mirip -> harus tidak alert",
                 "turunkan false positive dengan allowlist yang sempit"):
        log.raw("  [ ] " + line)

    if a.out:
        os.makedirs(a.out, exist_ok=True)
        for name, text in out.items():
            open(os.path.join(a.out, f"{name}.txt"), "w").write(text + "\n")
        log.ok(f"-> {a.out}/{{sigma,splunk,kql,eql}}.txt")
    return 0


def add_args(p):
    p.add_argument("--field", nargs="*", default=None, help="Image:endswith:cmd.exe")
    p.add_argument("--table", default="process_creation")
    p.add_argument("--level", default="high")
    p.add_argument("--out", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="detection_engineering", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
