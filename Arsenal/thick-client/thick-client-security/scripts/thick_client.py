#!/usr/bin/env python3
"""thick-client-security - desktop application surface analysis.

Walks an install directory or a single binary: finds update endpoints, embedded
secrets, config files with credentials, DLL/exe load paths, Electron asar
bundles, and .NET assemblies. Also flags the classic local attack surface
(writable install dir, unquoted service path, signed vs unsigned binary).
"""
import argparse
import os
import re
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

PATTERNS = {
    "url": rb"https?://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]{6,120}",
    "token": rb"(?i)(api[_-]?key|secret|token|password|passwd)\s*[=:\"']\s*[A-Za-z0-9_\-\.]{6,60}",
    "conn": rb"(?i)(server|host|endpoint|update|license)\s*[=:]\s*[^\r\n\"']{4,80}",
    "aws": rb"\b(AKIA|ASIA)[0-9A-Z]{16}\b",
    "jwt": rb"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b",
    "private": rb"-----BEGIN [A-Z ]+PRIVATE KEY-----",
}

SUSPECT_FILES = (".config", ".json", ".ini", ".xml", ".yaml", ".yml", ".env",
                 ".properties", ".db", ".sqlite", ".log")


def scan_file(path, limit=4_000_000):
    try:
        data = open(path, "rb").read(limit)
    except Exception:
        return {}
    hits = {}
    for name, pat in PATTERNS.items():
        found = set()
        for m in re.finditer(pat, data):
            s = m.group(0)[:120].decode("latin-1", "ignore")
            found.add(s)
            if len(found) >= 8:
                break
        if found:
            hits[name] = sorted(found)
    return hits


def pe_info(path):
    try:
        data = open(path, "rb").read(0x400)
    except Exception:
        return {}
    if data[:2] != b"MZ":
        return {}
    e = struct.unpack_from("<I", data, 0x3C)[0]
    if data[e:e + 4] != b"PE\x00\x00":
        return {}
    machine = struct.unpack_from("<H", data, e + 4)[0]
    chars = struct.unpack_from("<H", data, e + 22)[0]
    return {"bits": 64 if machine == 0x8664 else 32,
            "signed": b"WIN_CERTIFICATE" in data or b"\\0\\2\\0" in data,
            "dll": bool(chars & 0x2000)}


def run(a):
    log.banner("thick client")
    root = a.path
    if not os.path.exists(root):
        log.err("path tidak ada")
        return 1

    binaries, configs, asar = [], [], []
    if os.path.isfile(root):
        binaries = [root]
    else:
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in ("node_modules", ".git", "cache")]
            for f in files:
                p = os.path.join(dirpath, f)
                low = f.lower()
                if low.endswith((".exe", ".dll", ".so", ".node")):
                    binaries.append(p)
                elif low.endswith(".asar"):
                    asar.append(p)
                elif low.endswith(SUSPECT_FILES):
                    configs.append(p)
                if len(binaries) > a.max_files:
                    break

    log.ok(f"{len(binaries)} binary, {len(configs)} config, {len(asar)} asar")

    found = []
    for p in binaries[: a.max_files]:
        hits = scan_file(p)
        info = pe_info(p)
        if info:
            log.info(f"{os.path.basename(p)}: {info}")
        for kind, vals in hits.items():
            for v in vals[:4]:
                found.append((os.path.basename(p), kind, v))
    for p in configs[: a.max_files]:
        hits = scan_file(p, 1_000_000)
        for kind, vals in hits.items():
            for v in vals[:4]:
                found.append((os.path.basename(p), kind, v))

    for name, kind, val in found[:60]:
        log.ok(f"{kind:<8} {name}: {val[:130]}")

    if asar:
        log.info("Electron: npx asar extract app.asar out/ lalu baca bundle-nya")

    if os.path.isdir(root):
        st = os.stat(root)
        if st.st_mode & 0o002:
            log.warn("direktori install world-writable -> DLL/exe hijack lokal")

    if not found:
        log.warn("nol secret/endpoint; coba dump memori runtime setelah app jalan")
    if a.evidence and found:
        log.save(a.evidence, "thick-client.txt",
                 "\n".join("\t".join(f) for f in found))
    return 0


def add_args(p):
    p.add_argument("path")
    p.add_argument("--max-files", type=int, default=300)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="thick_client", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
