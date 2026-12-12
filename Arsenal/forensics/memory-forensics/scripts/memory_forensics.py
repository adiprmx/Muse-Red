#!/usr/bin/env python3
"""memory-forensics - carve a memory image without Volatility.

Streams the image, extracts printable strings, then classifies what matters:
URLs, IPv4/IPv6, emails, hashes, keys, passwords in cleartext, shell history,
process names. Also maps entropy per block so packed/encrypted regions stand out.
"""
import argparse
import collections
import math
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

PATTERNS = {
    "url": rb"https?://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]{6,120}",
    "ipv4": rb"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b",
    "email": rb"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}",
    "jwt": rb"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b",
    "aws": rb"\b(AKIA|ASIA)[0-9A-Z]{16}\b",
    "private_key": rb"-----BEGIN [A-Z ]+PRIVATE KEY-----",
    "hash": rb"\b[a-f0-9]{32,64}\b",
    "cmd": rb"(?:/bin/(?:ba)?sh|cmd\.exe|powershell(?:\.exe)?|nc -e|/dev/tcp/)",
}

PROCS = ["sshd", "nginx", "apache2", "httpd", "mysqld", "postgres", "redis-server",
         "docker", "containerd", "kubelet", "svchost.exe", "lsass.exe", "explorer.exe",
         "powershell.exe", "cmd.exe", "python", "java", "node"]

CHUNK = 4 * 1024 * 1024


def entropy(block):
    if not block:
        return 0.0
    counts = collections.Counter(block)
    total = len(block)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


def run(a):
    log.banner(f"memory forensics {os.path.basename(a.image)}")
    if not os.path.isfile(a.image):
        log.err("image tidak ada")
        return 1
    size = os.path.getsize(a.image)
    log.info(f"{size / 1e6:.1f} MB")

    hits = {k: set() for k in PATTERNS}
    procs = collections.Counter()
    entropy_map = []
    offset = 0

    with open(a.image, "rb") as f:
        while offset < min(size, a.limit):
            block = f.read(CHUNK)
            if not block:
                break
            for name, pat in PATTERNS.items():
                for m in re.finditer(pat, block):
                    hits[name].add(m.group(0)[:120])
                    if len(hits[name]) > a.max_per_kind:
                        break
            text = block.decode("latin-1", "ignore")
            for p in PROCS:
                if p in text:
                    procs[p] += 1
            entropy_map.append((offset, round(entropy(block), 2)))
            offset += len(block)

    for name, vals in hits.items():
        if vals:
            log.ok(f"{name}: {len(vals)}")
            for v in list(vals)[: a.show]:
                log.raw(f"    {v.decode('latin-1', 'ignore')[:110]}")

    if procs:
        log.ok("proses terlihat: " + ", ".join(p for p, _ in procs.most_common(8)))

    high = [e for e in entropy_map if e[1] > 7.4]
    if high:
        log.info(f"{len(high)} blok entropy > 7.4 (kemungkinan terenkripsi/terkompresi) "
                 f"pertama di offset {high[0][0]}")

    guess = []
    with open(a.image, "rb") as f:
        head = f.read(2 * CHUNK)
    if b"Volatility" in head or b"PAFileDB" in head:
        guess.append("kemungkinan dump dari Volatility")
    if b"Microsoft Windows" in head or b"\\REGISTRY" in head:
        guess.append("profil Windows")
    if b"Linux version" in head or b"GNU/Linux" in head:
        guess.append("profil Linux")
    if guess:
        log.ok("profil: " + ", ".join(guess))

    if a.evidence:
        import json
        log.save(a.evidence, "memory.json",
                 json.dumps({k: [v.decode("latin-1", "ignore") for v in list(vs)[:40]]
                             for k, vs in hits.items()}, indent=2))
        log.ok("-> memory.json")
    log.info("lanjutan: volatility3 -f image --profile=<profil> "
             "windows.pslist / linux.bash / windows.netscan")
    return 0


def add_args(p):
    p.add_argument("image")
    p.add_argument("--limit", type=int, default=400_000_000)
    p.add_argument("--max-per-kind", type=int, default=400)
    p.add_argument("--show", type=int, default=6)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="memory_forensics", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
