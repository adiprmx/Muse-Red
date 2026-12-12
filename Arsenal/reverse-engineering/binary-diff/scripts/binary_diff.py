#!/usr/bin/env python3
"""binary-diff - compare two builds and say what changed.

Hashes each section, lists added/removed/changed symbols, and counts differing
byte ranges. Built for patch analysis: you get the exact region that changed
without loading a disassembler.
"""
import argparse
import hashlib
import os
import re
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log


def sections(path):
    data = open(path, "rb").read()
    out = {}
    if data[:4] == b"\x7fELF":
        shoff = struct.unpack_from("<Q", data, 40)[0] if data[4] == 2 else \
            struct.unpack_from("<I", data, 32)[0]
        shentsize = struct.unpack_from("<H", data, 58)[0] if data[4] == 2 else \
            struct.unpack_from("<H", data, 46)[0]
        shnum = struct.unpack_from("<H", data, 60)[0] if data[4] == 2 else \
            struct.unpack_from("<H", data, 48)[0]
        shstrndx = struct.unpack_from("<H", data, 62)[0] if data[4] == 2 else \
            struct.unpack_from("<H", data, 50)[0]
        strtab_off = struct.unpack_from("<Q", data, shoff + shstrndx * shentsize + 24)[0] \
            if data[4] == 2 else \
            struct.unpack_from("<I", data, shoff + shstrndx * shentsize + 16)[0]
        for i in range(shnum):
            base = shoff + i * shentsize
            name_off = struct.unpack_from("<I", data, base)[0]
            end = data.find(b"\x00", strtab_off + name_off)
            name = data[strtab_off + name_off:end].decode("latin-1", "ignore")
            if data[4] == 2:
                off, size = struct.unpack_from("<QQ", data, base + 24)
            else:
                off, size = struct.unpack_from("<II", data, base + 16)
            if name and size:
                out[name] = data[off:off + size]
    elif data[:2] == b"MZ":
        e = struct.unpack_from("<I", data, 0x3C)[0]
        nsec = struct.unpack_from("<H", data, e + 6)[0]
        optsz = struct.unpack_from("<H", data, e + 20)[0]
        sec_off = e + 24 + optsz
        for i in range(nsec):
            base = sec_off + i * 40
            name = data[base:base + 8].rstrip(b"\x00").decode("latin-1", "ignore")
            vsize, va, rsize, roff = struct.unpack_from("<IIII", data, base + 8)
            if rsize:
                out[name] = data[roff:roff + rsize]
    return out, data


def byte_ranges(a, b, limit=20):
    n = min(len(a), len(b))
    ranges, start = [], None
    for i in range(n):
        if a[i] != b[i]:
            if start is None:
                start = i
        elif start is not None:
            ranges.append((start, i))
            start = None
            if len(ranges) >= limit:
                break
    if start is not None:
        ranges.append((start, n))
    return ranges, n


def symbols(data):
    out = set()
    for m in re.finditer(rb"[A-Za-z_][A-Za-z0-9_]{5,60}", data):
        s = m.group(0)
        if re.fullmatch(rb"[a-z][0-9a-f]{6,}", s):      # hash-like, bukan simbol
            continue
        if sum(1 for c in s if 97 <= c <= 122 or 65 <= c <= 90) < 4:
            continue
        out.add(s)
    return out


def run(a):
    log.banner("binary diff")
    sa, da = sections(a.old)
    sb, db = sections(a.new)
    log.info(f"old {len(da)}b/{len(sa)} seksi | new {len(db)}b/{len(sb)} seksi")

    changed = []
    for name in sorted(set(sa) | set(sb)):
        ha = hashlib.sha256(sa[name]).hexdigest()[:12] if name in sa else "-"
        hb = hashlib.sha256(sb[name]).hexdigest()[:12] if name in sb else "-"
        state = "sama" if ha == hb else ("baru" if name not in sa else
                                         "hilang" if name not in sb else "BERUBAH")
        if state != "sama":
            log.ok(f"{name:<16} {state:<8} {len(sa.get(name, b''))}b -> "
                   f"{len(sb.get(name, b''))}b")
            changed.append(name)

    ranges, n = byte_ranges(da, db)
    log.ok(f"{len(ranges)} rentang byte berbeda dari {n} byte yang sama")
    for start, end in ranges[:10]:
        log.raw(f"    0x{start:x}-0x{end:x} ({end - start}b)")

    sym_a, sym_b = symbols(da), symbols(db)
    added = sym_b - sym_a
    removed = sym_a - sym_b
    if added:
        log.ok(f"{len(added)} simbol baru")
        for s in list(added)[:8]:
            log.raw("    + " + s.decode("latin-1", "ignore")[:80])
    if removed:
        log.ok(f"{len(removed)} simbol hilang")
        for s in list(removed)[:8]:
            log.raw("    - " + s.decode("latin-1", "ignore")[:80])

    if a.out:
        import json
        log.save(os.path.dirname(a.out) or ".", os.path.basename(a.out),
                 json.dumps({"changed_sections": changed,
                             "byte_ranges": [[s, e] for s, e in ranges],
                             "added": [s.decode("latin-1", "ignore") for s in list(added)[:200]],
                             "removed": [s.decode("latin-1", "ignore") for s in list(removed)[:200]]},
                            indent=2))
        log.ok(f"-> {a.out}")
    if a.evidence:
        log.evidence(a.evidence, "bin-diff.jsonl",
                     {"old": a.old, "new": a.new, "changed": changed})
    return 0


def add_args(p):
    p.add_argument("old")
    p.add_argument("new")
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="binary_diff", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
