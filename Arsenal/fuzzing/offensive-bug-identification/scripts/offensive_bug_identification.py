#!/usr/bin/env python3
"""offensive-bug-identification - triage a crash directory into findings.

Groups crashes by signal and stack hint, ranks by reachability (does the same
input crash reliably?), and writes one paragraph per unique bug so the report is
built from evidence instead of memory.
"""
import argparse
import hashlib
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

SIGNALS = {4: "SIGILL", 6: "SIGABRT", 8: "SIGFPE", 11: "SIGSEGV", 5: "SIGTRAP"}


def reproduce(binary, data, timeout, mode):
    try:
        if mode == "stdin":
            r = subprocess.run([binary], input=data, capture_output=True, timeout=timeout)
        else:
            path = os.path.join(os.environ.get("HARNESS_SCRATCH", "."), ".bi_input")
            open(path, "wb").write(data)
            r = subprocess.run([binary, path], capture_output=True, timeout=timeout)
        return r.returncode, r.stderr
    except subprocess.TimeoutExpired:
        return None, b"timeout"


def stack_hint(stderr):
    text = stderr.decode("latin-1", "ignore")
    for line in text.splitlines():
        if "#0" in line or " at " in line:
            return line.strip()[:120]
    return text.strip().splitlines()[0][:120] if text.strip() else ""


def run(a):
    log.banner("bug identification")
    if not os.path.isdir(a.dir):
        log.err("direktori crash tidak ada")
        return 1
    files = [os.path.join(a.dir, f) for f in sorted(os.listdir(a.dir))
             if os.path.isfile(os.path.join(a.dir, f))]
    log.info(f"{len(files)} file crash")

    groups = {}
    for path in files:
        data = open(path, "rb").read()
        code, err = reproduce(a.binary, data, a.timeout, a.mode) if a.binary else (None, b"")
        sig = SIGNALS.get(-code, str(code)) if code else "unknown"
        hint = stack_hint(err)
        key = f"{sig}|{hint[:60]}"
        groups.setdefault(key, []).append((path, len(data),
                                           hashlib.sha256(data).hexdigest()[:12]))

    for key, items in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        sig, hint = key.split("|", 1)
        log.ok(f"{sig}  x{len(items)}  {hint or '(tanpa hint)'}")
        for path, size, digest in items[:3]:
            log.raw(f"    {os.path.basename(path)}  {size}b  sha256:{digest}")
        if a.binary:
            code, _ = reproduce(a.binary, open(items[0][0], "rb").read(), a.timeout, a.mode)
            log.raw(f"    reproduksi: {'konsisten' if code and code < 0 else 'tidak konsisten'}")

    if a.out:
        lines = ["# Crash triage", ""]
        for key, items in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            sig, hint = key.split("|", 1)
            lines += [f"## {sig} ({len(items)} sampel)", "",
                      f"- hint: `{hint}`", f"- contoh: `{os.path.basename(items[0][0])}`",
                      f"- sha256: `{items[0][2]}`", ""]
        open(a.out, "w").write("\n".join(lines))
        log.ok(f"report -> {a.out}")

    log.ok(f"{len(groups)} bug unik dari {len(files)} crash")
    if a.evidence:
        log.evidence(a.evidence, "bugs.jsonl", {"dir": a.dir, "unique": len(groups)})
    return 0


def add_args(p):
    p.add_argument("dir")
    p.add_argument("--binary", default="", help="untuk reproduksi dan stack hint")
    p.add_argument("--mode", default="stdin", choices=["stdin", "argv-file"])
    p.add_argument("--timeout", type=float, default=5)
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_bug_identification", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
