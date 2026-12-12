#!/usr/bin/env python3
"""apk-reverse - unpack, inspect and patch an Android app.

Runs aapt2 for the manifest surface, pulls exported components and deep links,
finds the smali target for a class you name, and writes a patch script that
changes one method plus the repack/sign commands.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, sysinfo

PATCH = '''#!/bin/sh
# patch smali: {cls}
set -e
apktool d -f -o decoded {apk}
# file target:
#   decoded/smali*/{path}.smali
# cari method lalu ubah body-nya, contoh:
#   .method public static isRooted()Z
#       .locals 1
#       const/4 v0, 0x0        <-- paksa return false
#       return v0
apktool b decoded -o patched.apk
zipalign -f 4 patched.apk aligned.apk
apksigner sign --ks my.keystore --out signed.apk aligned.apk
adb install -r signed.apk
'''


def aapt(args, timeout=60):
    exe = sysinfo.which("aapt2") or sysinfo.which("aapt")
    if not exe:
        return ""
    try:
        r = subprocess.run([exe] + args, capture_output=True, text=True, timeout=timeout)
        return r.stdout + r.stderr
    except Exception:
        return ""


def run(a):
    log.banner("apk reverse")
    if not os.path.isfile(a.apk):
        log.err("apk tidak ada")
        return 1

    badging = aapt(["dump", "badging", a.apk])
    for line in badging.splitlines()[:6]:
        log.raw("  " + line)

    tree = aapt(["dump", "xmltree", a.apk, "--file", "AndroidManifest.xml"])
    comps, links = [], []
    if tree:
        current = None
        for line in tree.splitlines():
            s = line.strip()
            if re.match(r"E: (activity|service|receiver|provider)", s):
                current = {"type": s.split()[1], "name": None, "exported": False}
                comps.append(current)
            m = re.search(r'A: android:name.*="([^"]+)"', s)
            if m and current and not current["name"]:
                current["name"] = m.group(1)
            if "android:exported" in s and current:
                current["exported"] = "(type 0x12)0xffffffff" in s or "0x1" in s
            m = re.search(r'A: android:host="([^"]+)"', s)
            if m:
                links.append(m.group(1))
        exported = [c for c in comps if c["exported"] and c["name"]]
        log.ok(f"{len(comps)} komponen, {len(exported)} exported")
        for c in exported[:12]:
            log.raw(f"  {c['type']:<9} {c['name']}")
        if links:
            log.ok("deep link: " + ", ".join(sorted(set(links))[:8]))

    if a.cls:
        path = a.cls.replace(".", "/")
        with zipfile.ZipFile(a.apk) as z:
            cands = [n for n in z.namelist() if path + ".smali" in n]
        log.ok(f"smali untuk {a.cls}: {cands or 'tidak ketemu (perlu apktool d)'}")
        out = a.out or "patch-apk.sh"
        open(out, "w").write(PATCH.format(cls=a.cls, apk=a.apk, path=path))
        os.chmod(out, 0o755)
        log.ok(f"patch script -> {out}")

    if not sysinfo.which("apktool"):
        log.warn("apktool tidak ada: pkg/apk install apktool, atau pakai jadx untuk baca")

    if a.evidence:
        log.save(a.evidence, "apk-manifest.txt", tree)
        log.evidence(a.evidence, "apk.jsonl", {"apk": a.apk, "components": len(comps)})
    return 0


def add_args(p):
    p.add_argument("--apk", required=True)
    p.add_argument("--cls", default="", help="nama kelas untuk smali patch")
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="apk_reverse", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
