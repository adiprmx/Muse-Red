#!/usr/bin/env python3
"""js-reverse - deobfuscate a bundle enough to read it.

Pulls string arrays, decodes base64/hex/char-code obfuscation, finds the dynamic
execution sinks (eval, Function, atob), lists API endpoints and flags the
antidebug/antitamper checks a browser bundle uses.
"""
import argparse
import base64
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

SINKS = [r"\beval\s*\(", r"new\s+Function\s*\(", r"\batob\s*\(", r"document\.write\s*\(",
         r"innerHTML\s*=", r"setTimeout\s*\(\s*['\"]", r"WebAssembly\.instantiate"]
CHECKS = [r"debugger", r"devtools", r"console\.log\s*=\s*function", r"toString\(\)\.",
          r"_0x[0-9a-f]{4,}"]


def decode_blob(blob):
    out = {}
    try:
        out["base64"] = base64.b64decode(blob + "=" * (-len(blob) % 4)).decode("utf-8", "ignore")
    except Exception:
        pass
    if re.fullmatch(r"[0-9a-fA-F]+", blob) and len(blob) % 2 == 0:
        try:
            out["hex"] = bytes.fromhex(blob).decode("utf-8", "ignore")
        except Exception:
            pass
    if re.fullmatch(r"[\d,;\s]+", blob):
        try:
            nums = [int(x) for x in re.split(r"[,;\s]+", blob.strip()) if x]
            out["charcode"] = "".join(chr(n) for n in nums if 0 < n < 0x10FFFF)
        except Exception:
            pass
    return {k: v for k, v in out.items() if v and sum(c.isprintable() for c in v) > len(v) * 0.7}


def run(a):
    log.banner(f"js reverse {os.path.basename(a.file)}")
    if not os.path.isfile(a.file):
        log.err("file tidak ada")
        return 1
    src = open(a.file, encoding="utf-8", errors="ignore").read()
    log.info(f"{len(src)} char")

    arrays = re.findall(r"\[\s*(['\"][^'\"]{1,40}['\"]\s*,\s*){4,}['\"][^'\"]{1,40}['\"]\s*\]", src)
    if arrays:
        log.ok(f"{len(arrays)} string array (kandidat obfuscation)")
        for arr in arrays[:2]:
            words = re.findall(r"['\"]([^'\"]+)['\"]", arr)
            log.raw("  " + ", ".join(words[:12]))

    blobs = re.findall(r"['\"]([A-Za-z0-9+/=]{24,})['\"]", src)
    decoded = []
    for b in blobs[: a.max_blobs]:
        d = decode_blob(b)
        for kind, val in d.items():
            if any(ch in val for ch in ("http", "/", "api", "token", "key")):
                decoded.append((kind, val[:120]))
    if decoded:
        log.ok(f"{len(decoded)} blob ter-decode")
        for kind, val in decoded[:12]:
            log.raw(f"  [{kind}] {val}")

    print()
    for pattern, label in ((SINKS, "sink eksekusi"), (CHECKS, "anti-debug/tamper")):
        hits = [(p, len(re.findall(p, src))) for p in pattern if re.search(p, src)]
        if hits:
            log.ok(label)
            for p, n in hits:
                log.raw(f"  {p:<30} {n}x")

    urls = sorted(set(re.findall(r"https?://[A-Za-z0-9._\-:/?#=&%]{8,90}", src)))
    if urls:
        log.ok(f"{len(urls)} URL")
        for u in urls[:10]:
            log.raw("  " + u)

    log.info("langkah lanjut: beautify (npx prettier), lalu ganti eval dengan log; "
             "kalau ada _0x names, jalankan array rotation dulu")
    if a.evidence:
        log.evidence(a.evidence, "js.jsonl", {"file": a.file, "size": len(src)})
    return 0


def add_args(p):
    p.add_argument("file")
    p.add_argument("--max-blobs", type=int, default=200)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="js_reverse", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
