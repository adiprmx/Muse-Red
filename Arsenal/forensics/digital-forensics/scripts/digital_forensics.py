#!/usr/bin/env python3
"""digital-forensics - disk image triage without specialist suites.

Detects the partition scheme and filesystem, carves common file types by their
magic, extracts strings of interest, and prints an offsets table that maps every
artifact back to a byte in the image - which is what makes evidence admissible.
"""
import argparse
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

MAGIC = [
    ("jpeg", b"\xff\xd8\xff", b"\xff\xd9"),
    ("png", b"\x89PNG\r\n\x1a\n", b"IEND\xaeB`\x82"),
    ("pdf", b"%PDF-", b"%%EOF"),
    ("zip", b"PK\x03\x04", b"PK\x05\x06"),
    ("gzip", b"\x1f\x8b\x08", None),
    ("elf", b"\x7fELF", None),
    ("pe", b"MZ", None),
    ("sqlite", b"SQLite format 3\x00", None),
    ("pcap", b"\xd4\xc3\xb2\xa1", None),
]

STRINGS = {
    "url": rb"https?://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]{6,100}",
    "email": rb"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}",
    "ipv4": rb"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b",
}


def partition_table(head):
    info = []
    if head[510:512] == b"\x55\xaa":
        info.append("MBR boot signature 0x55AA")
        for i in range(4):
            off = 446 + i * 16
            ptype = head[off + 4]
            lba = struct.unpack("<I", head[off + 8:off + 12])[0]
            size = struct.unpack("<I", head[off + 12:off + 16])[0]
            if ptype:
                names = {0x07: "NTFS/exFAT", 0x83: "Linux", 0x82: "Linux swap",
                         0x0B: "FAT32", 0x0C: "FAT32 LBA", 0xEE: "GPT protective"}
                info.append(f"part{i + 1}: {names.get(ptype, hex(ptype))} "
                            f"lba={lba} size={size}")
    if head[512:520] == b"EFI PART":
        info.append("GPT header di LBA 1")
    return info


def carve(data, limit):
    found = []
    for name, start_magic, end_magic in MAGIC:
        start = 0
        hits = 0
        while hits < limit:
            idx = data.find(start_magic, start)
            if idx < 0:
                break
            end = None
            if end_magic:
                e = data.find(end_magic, idx)
                if e > 0:
                    end = e + len(end_magic)
            found.append((name, idx, (end - idx) if end else None))
            start = idx + len(start_magic)
            hits += 1
    return sorted(found, key=lambda x: x[1])


def run(a):
    log.banner(f"disk forensics {os.path.basename(a.image)}")
    if not os.path.isfile(a.image):
        log.err("image tidak ada")
        return 1
    size = os.path.getsize(a.image)
    with open(a.image, "rb") as f:
        data = f.read(min(size, a.limit))

    log.info(f"{size / 1e6:.1f} MB (dibaca {len(data) / 1e6:.1f} MB)")
    for line in partition_table(data):
        log.ok(line)

    fs = []
    if len(data) > 1082:
        magic = struct.unpack("<H", data[1080:1082])[0]
        if magic == 0xEF53:
            fs.append("ext2/3/4")
    if b"NTFS    " in data[:200000]:
        fs.append("NTFS")
    if data[54:62] in (b"FAT12   ", b"FAT16   "):
        fs.append("FAT")
    if fs:
        log.ok("filesystem: " + ", ".join(fs))

    carved = carve(data, a.max_per_type)
    by_type = {}
    for name, off, size_ in carved:
        by_type.setdefault(name, []).append((off, size_))
    for name, items in by_type.items():
        log.ok(f"{name}: {len(items)} file")
        for off, sz in items[:a.show]:
            log.raw(f"    offset 0x{off:x}  size {'?' if sz is None else sz}")
        if a.extract:
            outdir = a.extract
            os.makedirs(outdir, exist_ok=True)
            for n, (off, sz) in enumerate(items[:a.show]):
                end = off + (sz or 4096)
                open(os.path.join(outdir, f"{name}-{n}-{off:x}.bin"), "wb").write(data[off:end])
            log.ok(f"    carve -> {outdir}")

    hits = {}
    for kind, pat in STRINGS.items():
        import re
        vals = set(m.group(0) for m in re.finditer(pat, data))
        if vals:
            hits[kind] = list(vals)[: a.show]
            log.ok(f"{kind}: {len(vals)}")
            for v in hits[kind][:3]:
                log.raw(f"    {v.decode('latin-1', 'ignore')[:90]}")

    if a.out:
        import json
        log.save(os.path.dirname(a.out) or ".", os.path.basename(a.out),
                 json.dumps({"image": a.image, "size": size,
                             "carved": {k: v for k, v in by_type.items()},
                             "strings": {k: [s.decode('latin-1', 'ignore') for s in v]
                                         for k, v in hits.items()}}, indent=2))
        log.ok(f"-> {a.out}")
    if a.evidence:
        log.evidence(a.evidence, "disk.jsonl",
                     {"image": a.image, "carved": len(carved)})
    return 0


def add_args(p):
    p.add_argument("image")
    p.add_argument("--limit", type=int, default=500_000_000)
    p.add_argument("--max-per-type", type=int, default=50)
    p.add_argument("--show", type=int, default=5)
    p.add_argument("--extract", default="", help="folder untuk menyimpan hasil carve")
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="digital_forensics", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
