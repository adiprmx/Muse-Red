#!/usr/bin/env python3
"""radare2-analysis - drive r2 when present, emit the command set when not.

With r2 installed it runs the analysis pass and prints functions, imports and
strings. Without it, it parses the ELF/PE itself to list the same surface and
prints the exact r2 commands to run on a machine that has it.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, sysinfo

R2_CMDS = ["aaa", "afl", "iz", "ii", "iS", "axt @@ sym.imp.system", "pdf @@ fcn.*"]


def have_r2():
    return sysinfo.which("r2") or sysinfo.which("radare2")


def r2_run(path, mode, timeout):
    exe = have_r2()
    cmds = {
        "funcs": "aaa; afl",
        "imports": "ii",
        "strings": "iz",
        "sections": "iS",
        "xref": "aaa; axt @@ sym.imp.system",
        "disasm": "aaa; pdf @@ fcn.*",
    }.get(mode, "aaa; afl")
    try:
        r = subprocess.run([exe, "-q", "-e", "scr.color=0", "-c", cmds, path],
                           capture_output=True, text=True, timeout=timeout)
        return r.stdout
    except Exception as e:
        return f"error: {e}"


def static_surface(path):
    data = open(path, "rb").read()
    out = {"functions": [], "imports": [], "sections": []}
    if data[:4] == b"\x7fELF":
        for m in re.finditer(rb"[\x20-\x7e]{4,60}", data):
            s = m.group(0).decode()
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{3,60}", s):
                out["functions"].append(s)
            if s.endswith(".so") or s.endswith(".so.6"):
                out["imports"].append(s)
    else:
        out["imports"] = sorted({m.group(0).decode() for m in
                                 re.finditer(rb"[A-Za-z0-9_]{4,40}\.dll", data)})
    out["functions"] = sorted(set(out["functions"]))[: a_max(120)]
    return out


def a_max(n):
    return n


def run(a):
    log.banner("radare2")
    exe = have_r2()
    log.ok(f"r2: {exe or 'TIDAK ADA'}")

    if exe:
        out = r2_run(a.binary, a.mode, a.timeout)
        lines = [l for l in out.splitlines() if l.strip()]
        log.info(f"{len(lines)} baris")
        for line in lines[: a.show]:
            log.raw("  " + line[:160])
        if a.evidence and lines:
            log.save(a.evidence, f"r2-{a.mode}.txt", "\n".join(lines))
    else:
        surf = static_surface(a.binary)
        log.ok(f"{len(surf['functions'])} simbol mirip fungsi, "
               f"{len(surf['imports'])} import")
        for s in surf["functions"][:10]:
            log.raw("  " + s)
        log.info("jalankan ini di box yang ada r2:")
        for c in R2_CMDS:
            log.raw(f"    r2 -q -c '{c}' {a.binary}")

    if a.evidence:
        log.evidence(a.evidence, "r2.jsonl",
                     {"binary": a.binary, "mode": a.mode, "r2": bool(exe)})
    return 0


def add_args(p):
    p.add_argument("binary")
    p.add_argument("--mode", default="funcs",
                   choices=["funcs", "imports", "strings", "sections", "xref", "disasm"])
    p.add_argument("--show", type=int, default=25)
    p.add_argument("--timeout", type=float, default=120)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="radare2_analysis", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
