#!/usr/bin/env python3
"""ida-reverse - IDAPython script generator and batch runner.

Generates the three scripts you actually use in IDA (enumerate functions,
decompile with Hex-Rays, rename from a proto map) and the exact `idat -A -S`
command line. Runs them only if IDA is installed and --run is given.
"""
import argparse
import os
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, sysinfo

ENUM = '''# IDAPython: enumerate functions, imports, xrefs
import ida_funcs, ida_name, idautils, idc, ida_nalt
out = idc.ARGV[1] if len(idc.ARGV) > 1 else "ida-enum.txt"
with open(out, "w") as f:
    for ea in idautils.Functions():
        f.write("FUNC %x %s\\n" % (ea, ida_funcs.get_func_name(ea)))
    for i, (ea, name, _) in enumerate(idautils.Entries()):
        f.write("ENTRY %x %s\\n" % (ea, name))
    for ea, name in idautils.Names():
        f.write("NAME %x %s\\n" % (ea, name))
idc.qexit(0)
'''

DECOMP = '''# IDAPython: Hex-Rays decompile setiap fungsi
import ida_hexrays, ida_funcs, idautils, idc, os
out = idc.ARGV[1] if len(idc.ARGV) > 1 else "ida-decompiled"
os.makedirs(out, exist_ok=True)
if not ida_hexrays.init_hexrays_plugin():
    print("Hex-Rays tidak tersedia")
    idc.qexit(1)
n = 0
for ea in idautils.Functions():
    try:
        cf = ida_hexrays.decompile(ea)
        if cf:
            name = ida_funcs.get_func_name(ea) or ("sub_%x" % ea)
            open(os.path.join(out, name + ".c"), "w").write(str(cf))
            n += 1
    except Exception:
        pass
print("decompiled", n)
idc.qexit(0)
'''

RENAME = '''# IDAPython: rename parameter dari file protos ("func arg1,arg2")
import idc
protos = idc.ARGV[1] if len(idc.ARGV) > 1 else "protos.txt"
for line in open(protos):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    name, _, args = line.partition(" ")
    ea = idc.get_name_ea_simple(name)
    if ea == idc.BADADDR:
        continue
    for i, arg in enumerate(args.split(",")):
        idc.set_name(ea, name, idc.SN_NOWARN)
print("done")
idc.qexit(0)
'''


def find_ida():
    for name in ("idat64", "idat", "ida64", "ida"):
        p = sysinfo.which(name)
        if p:
            return p
    for cand in ("/opt/ida", "/Applications/IDA Pro"):
        if os.path.isdir(cand):
            for root, dirs, files in os.walk(cand):
                for f in files:
                    if f in ("idat64", "idat", "ida64"):
                        return os.path.join(root, f)
    return None


def run(a):
    log.banner("ida")
    out = a.out or "ida-out"
    os.makedirs(out, exist_ok=True)
    for name, src in (("enum.py", ENUM), ("decompile.py", DECOMP), ("rename.py", RENAME)):
        open(os.path.join(out, name), "w").write(src)
        log.ok(f"{out}/{name}")

    exe = find_ida() or a.ida
    if exe and a.run:
        cmd = [exe, "-A", f"-S{out}/enum.py", a.binary, os.path.join(out, "enum.txt")]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=a.timeout * 6)
            log.ok(f"idat exit {r.returncode}")
            enum_path = os.path.join(out, "enum.txt")
            if os.path.isfile(enum_path):
                lines = open(enum_path, encoding="utf-8", errors="ignore").read().splitlines()
                log.info(f"{len(lines)} simbol")
                for l in lines[: a.show]:
                    log.raw("  " + l[:150])
        except Exception as e:
            log.err(str(e))
    else:
        log.warn("IDA tidak terdeteksi (atau --run tidak diberikan)")
        log.info("jalankan di box yang punya IDA:")
        log.raw(f"    {exe or 'idat64'} -A -S{out}/enum.py {a.binary} {out}/enum.txt")
        log.raw(f"    {exe or 'idat64'} -A -S{out}/decompile.py {a.binary} {out}/decompiled")

    log.info("tips: jalankan decompile.py hanya kalau Hex-Rays tersedia; "
             "rename.py setelah protos.txt terisi")
    if a.evidence:
        log.evidence(a.evidence, "ida.jsonl", {"binary": a.binary, "ida": bool(exe)})
    return 0


def add_args(p):
    p.add_argument("--binary", required=True)
    p.add_argument("--out", default="")
    p.add_argument("--ida", default="", help="path idat64")
    p.add_argument("--run", action="store_true")
    p.add_argument("--show", type=int, default=20)
    p.add_argument("--timeout", type=float, default=120)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="ida_reverse", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
