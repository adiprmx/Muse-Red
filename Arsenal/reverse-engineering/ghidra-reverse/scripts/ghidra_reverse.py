#!/usr/bin/env python3
"""ghidra-reverse - headless Ghidra runner and script generator.

Runs analyzeHeadless when Ghidra is installed, otherwise writes the headless
scripts (decompile everything, list functions, export strings) and the exact
command line to run them on another machine.
"""
import argparse
import os
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, sysinfo

DECOMPILE = r'''# Ghidra headless: decompile every function to <out>/decompiled/
#@category mred
from ghidra.app.decompiler import DecompInterface
from ghidra.util.task import ConsoleTaskMonitor
import os

out = os.environ.get("MRED_OUT", "/tmp")
decomp = DecompInterface()
decomp.openProgram(currentProgram)
monitor = ConsoleTaskMonitor()
listing = currentProgram.getListing()
count = 0
for func in currentProgram.getFunctionManager().getFunctions(True):
    res = decomp.decompileFunction(func, 60, monitor)
    if res.decompileCompleted():
        src = res.getDecompiledFunction().getC()
        with open(os.path.join(out, "decompiled", func.getName() + ".c"), "w") as f:
            f.write(src)
        count += 1
print("decompiled %d functions" % count)
'''

LIST = r'''# Ghidra headless: list functions, imports and strings
#@category mred
fm = currentProgram.getFunctionManager()
for f in fm.getFunctions(True):
    print("FUNC %s %s" % (f.getEntryPoint(), f.getName()))
for sym in currentProgram.getSymbolTable().getExternalSymbols():
    print("IMPORT %s" % sym.getName())
'''

ARGS = r'''# Ghidra headless: apply argument names from a proto file
# format: FUNC_NAME arg1,arg2,arg3
#@category mred
import os
path = os.environ.get("MRED_PROTOS", "protos.txt")
for line in open(path):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    name, _, args = line.partition(" ")
    for f in currentProgram.getFunctionManager().getFunctions(True):
        if f.getName() == name:
            for i, a in enumerate(args.split(",")):
                p = f.getParameter(i)
                if p:
                    p.setName(a.strip(), ghidra.program.model.symbol.SourceType.USER_DEFINED)
            print("patched", name)
'''


def find_ghidra():
    for cand in (os.environ.get("GHIDRA_HOME"), "/opt/ghidra", "/usr/share/ghidra",
                 os.path.expanduser("~/ghidra")):
        if cand and os.path.isdir(cand):
            for root, dirs, files in os.walk(cand):
                if "analyzeHeadless" in files:
                    return os.path.join(root, "analyzeHeadless")
    return sysinfo.which("analyzeHeadless")


def run(a):
    log.banner("ghidra")
    out = a.out or "ghidra-out"
    os.makedirs(out, exist_ok=True)
    files = {"DecompileAll.java": DECOMPILE, "ListSurface.java": LIST,
             "ApplyProtos.java": ARGS}
    for name, src in files.items():
        open(os.path.join(out, name), "w").write(src)
        log.ok(f"{out}/{name}")

    headless = find_ghidra() or a.headless
    if headless and os.path.isfile(headless):
        proj = os.path.join(out, "proj")
        cmd = [headless, proj, "mred", "-import", a.binary,
               "-scriptPath", out, "-postScript", "ListSurface.java"]
        if a.run:
            try:
                r = subprocess.run(cmd, capture_output=True, text=True,
                                   timeout=a.timeout * 6)
                text = (r.stdout + r.stderr)
                for line in text.splitlines():
                    if line.startswith(("FUNC", "IMPORT")):
                        log.raw("  " + line[:150])
                log.ok(f"analyzeHeadless exit {r.returncode}")
            except Exception as e:
                log.err(str(e))
        else:
            log.info("dry run; jalankan:")
            log.raw("    " + " ".join(cmd))
    else:
        log.warn("Ghidra tidak terpasang. Di box yang punya:")
        log.raw(f"    analyzeHeadless {out}/proj mred -import {a.binary} "
                f"-scriptPath {out} -postScript ListSurface.java")
        log.raw(f"    analyzeHeadless {out}/proj mred -process -scriptPath {out} "
                f"-postScript DecompileAll.java")

    if a.evidence:
        log.evidence(a.evidence, "ghidra.jsonl", {"binary": a.binary, "out": out})
    return 0


def add_args(p):
    p.add_argument("--binary", required=True)
    p.add_argument("--out", default="")
    p.add_argument("--headless", default="", help="path analyzeHeadless")
    p.add_argument("--run", action="store_true")
    p.add_argument("--timeout", type=float, default=120)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="ghidra_reverse", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
