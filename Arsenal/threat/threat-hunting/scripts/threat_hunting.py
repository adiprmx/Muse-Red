#!/usr/bin/env python3
"""threat-hunting - IOC sweep across a filesystem or log set.

Takes an IOC list (IPs, domains, hashes, strings), scans files for content
matches with line context, hashes files against the hash IOCs, and ranks hits so
the analyst starts with the strongest indicator.
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

SKIP = ("node_modules", ".git", "__pycache__", "venv", ".venv", "proc", "sys", "dev")


def load_iocs(paths, inline):
    items = list(inline or [])
    for p in (paths or []):
        items += [l.strip() for l in open(p, encoding="utf-8", errors="ignore")
                  if l.strip() and not l.startswith("#")]
    strings, hashes, regexes = set(), set(), []
    for it in items:
        if re.fullmatch(r"[0-9a-f]{32,64}", it, re.I):
            hashes.add(it.lower())
        elif it.startswith("re:"):
            try:
                regexes.append(re.compile(it[3:]))
            except re.error:
                pass
        else:
            strings.add(it)
    return strings, hashes, regexes


def hash_file(path, limit=200_000_000):
    h = hashlib.sha256()
    try:
        size = os.path.getsize(path)
        if size > limit:
            return None, size
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest(), size
    except Exception:
        return None, 0


def run(a):
    log.banner("threat hunting")
    strings, hashes, regexes = load_iocs(a.iocs, a.ioc)
    log.info(f"{len(strings)} string, {len(hashes)} hash, {len(regexes)} regex")

    if not (strings or hashes or regexes):
        log.err("nol IOC; pakai --ioc nilai atau --iocs file")
        return 1

    pat = re.compile("|".join(re.escape(s) for s in strings), re.I) if strings else None
    hits = []
    scanned = 0

    for dirpath, dirs, files in os.walk(a.root):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            p = os.path.join(dirpath, f)
            try:
                if os.path.getsize(p) > a.max_size:
                    continue
            except Exception:
                continue
            scanned += 1

            if hashes:
                digest, _ = hash_file(p)
                if digest and digest in hashes:
                    hits.append(("hash", p, 0, digest[:16]))
                    continue

            try:
                text = open(p, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            if pat:
                for m in pat.finditer(text):
                    line = text[:m.start()].count("\n") + 1
                    ctx = text.splitlines()[line - 1].strip()[:140]
                    hits.append(("string", p, line, ctx))
                    if len(hits) >= a.max_hits:
                        break
            for rx in regexes:
                m = rx.search(text)
                if m:
                    line = text[:m.start()].count("\n") + 1
                    hits.append(("regex", p, line, m.group(0)[:120]))
            if len(hits) >= a.max_hits:
                break
        if len(hits) >= a.max_hits:
            log.warn(f"batas {a.max_hits} hit tercapai")
            break

    for kind, path, line, detail in hits[: a.max_hits]:
        log.ok(f"[{kind}] {path}:{line}  {detail}")

    print()
    by_kind = {}
    for h in hits:
        by_kind[h[0]] = by_kind.get(h[0], 0) + 1
    log.ok(f"{len(hits)} hit dari {scanned} file: " +
           ", ".join(f"{k}={v}" for k, v in by_kind.items()) if hits else
           f"nol hit dari {scanned} file")

    if a.evidence and hits:
        log.save(a.evidence, "hunt.txt",
                 "\n".join("\t".join(map(str, h)) for h in hits))
    return 0


def add_args(p):
    p.add_argument("root", nargs="?", default=".")
    p.add_argument("--ioc", nargs="*", default=None, help="IOC inline")
    p.add_argument("--iocs", nargs="*", default=None, help="file berisi IOC")
    p.add_argument("--max-size", type=int, default=20_000_000)
    p.add_argument("--max-hits", type=int, default=100)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="threat_hunting", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
