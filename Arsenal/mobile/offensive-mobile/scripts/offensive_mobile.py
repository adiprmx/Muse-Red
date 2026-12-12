#!/usr/bin/env python3
"""offensive-mobile - APK surface analysis and instrumentation bootstrap.

Uses aapt2 when present (it is, in the Android toolchain) to dump the manifest,
lists exported components and deep links, finds secrets in resources, and writes
a Frida script that disables SSL pinning and root checks for the target package.
Repack is delegated to apktool/apksigner when installed.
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
from mred import log

FRIDA = r'''// frida -U -f {pkg} -l unpin.js --no-pause
Java.perform(function () {
  try {
    var X509 = Java.use("javax.net.ssl.X509TrustManager");
    X509.checkServerTrusted.implementation = function () {{}};
    X509.checkClientTrusted.implementation = function () {{}};
    console.log("[+] X509 trust manager bypassed");
  } catch (e) {{ console.log("[-] X509: " + e); }}

  try {
    var Pinner = Java.use("okhttp3.CertificatePinner");
    Pinner.check.overload("java.lang.String", "java.util.List").implementation = function () {{}};
    console.log("[+] OkHttp pinner bypassed");
  } catch (e) {{ console.log("[-] pinner: " + e); }}

  try {{
    var WP = Java.use("android.webkit.WebViewClient");
    WP.onReceivedSslError.implementation = function (v, h, e) {{ h.proceed(); }};
  }} catch (e) {{}}

  try {{
    var Root = Java.use("java.lang.Runtime");
    Root.exec.overload("java.lang.String").implementation = function (cmd) {{
      if (cmd.indexOf("su") >= 0 || cmd.indexOf("which") >= 0) {{
        var P = Java.use("java.lang.ProcessBuilder").$new(["/system/bin/sh", "-c", "echo"]);
        return P.start();
      }}
      return this.exec(cmd);
    }};
  }} catch (e) {{}}
}});
'''


def aapt2(args, timeout=60):
    exe = shutil.which("aapt2") or shutil.which("aapt")
    if not exe:
        return None
    try:
        r = subprocess.run([exe] + args, capture_output=True, text=True, timeout=timeout)
        return r.stdout if r.returncode == 0 else (r.stdout + r.stderr)
    except Exception:
        return None


def badging(apk):
    return aapt2(["dump", "badging", apk])


def xmltree(apk):
    return aapt2(["dump", "xmltree", apk, "--file", "AndroidManifest.xml"])


def parse_manifest(tree):
    if not tree:
        return [], [], None
    components, deeplinks, pkg = [], [], None
    for line in tree.splitlines():
        s = line.strip()
        m = re.search(r'package="([^"]+)"', s)
        if m:
            pkg = m.group(1)
        if s.startswith("E: activity") or s.startswith("E: service") or \
           s.startswith("E: receiver") or s.startswith("E: provider"):
            components.append({"type": s.split()[1], "name": None, "exported": False})
        m = re.search(r'A: android:name.*="([^"]+)"', s)
        if m and components and components[-1]["name"] is None:
            components[-1]["name"] = m.group(1)
        if "android:exported" in s and components:
            components[-1]["exported"] = "(type 0x12)0xffffffff" in s or "0x1" in s
        m = re.search(r'A: android:(?:host|scheme)="([^"]+)"', s)
        if m:
            deeplinks.append(m.group(1))
    return [c for c in components if c["name"]], deeplinks, pkg


def secrets(apk):
    found = []
    pat = re.compile(rb"(AIza[0-9A-Za-z_\-]{35}|AKIA[0-9A-Z]{16}|"
                     rb"sk_live_[0-9A-Za-z]{20,}|eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,})")
    try:
        with zipfile.ZipFile(apk) as z:
            for name in z.namelist():
                if name.endswith((".xml", ".json", ".properties", ".so", ".txt")):
                    data = z.read(name)[:2_000_000]
                    for m in pat.finditer(data):
                        found.append((name, m.group(0)[:40].decode("latin-1")))
    except Exception as e:
        log.warn(f"zip: {e}")
    return found[:30]


def run(a):
    log.banner("mobile")
    if not a.apk:
        log.err("butuh --apk path/to/app.apk")
        return 1
    if not os.path.isfile(a.apk):
        log.err("file tidak ada")
        return 1

    bad = badging(a.apk)
    if bad:
        for line in bad.splitlines()[:12]:
            log.raw("  " + line)

    tree = xmltree(a.apk)
    comps, links, pkg = parse_manifest(tree)
    if a.out and tree:
        os.makedirs(a.out, exist_ok=True)
        open(os.path.join(a.out, "manifest.txt"), "w").write(tree)

    exported = [c for c in comps if c["exported"]]
    log.ok(f"{len(comps)} komponen, {len(exported)} exported")
    for c in exported[:25]:
        log.raw(f"    {c['type']:<9} {c['name']}")
    if links:
        log.ok(f"deep link: {', '.join(sorted(set(links))[:10])}")

    for f, val in secrets(a.apk):
        log.ok(f"secret {f}: {val}")

    if a.frida and pkg:
        path = os.path.join(a.out or ".", "unpin.js")
        open(path, "w").write(FRIDA.format(pkg=pkg))
        log.ok(f"hook -> {path}")
        log.info(f"frida -U -f {pkg} -l {path} --no-pause")

    if a.repack:
        if shutil.which("apktool") and shutil.which("apksigner"):
            log.info("apktool d app.apk -o decoded && (patch) && "
                     "apktool b decoded -o patched.apk")
            log.info("apksigner sign --ks my.keystore --out signed.apk patched.apk")
        else:
            log.warn("apktool/apksigner tidak terpasang")

    if a.evidence:
        log.evidence(a.evidence, "mobile.jsonl",
                     {"apk": a.apk, "exported": len(exported)})
    return 0


def add_args(p):
    p.add_argument("--apk", default="")
    p.add_argument("--out", default="")
    p.add_argument("--frida", action="store_true")
    p.add_argument("--repack", action="store_true")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_mobile", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
