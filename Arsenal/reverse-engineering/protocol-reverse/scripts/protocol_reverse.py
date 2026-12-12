#!/usr/bin/env python3
"""protocol-reverse - infer framing from a captured stream.

Takes a raw capture (or a file with many messages) and tests the framing
hypotheses that matter: fixed delimiter, length-prefixed records (1/2/4 bytes,
little and big endian), and fixed-size blocks. Prints the hypothesis that
explains the data with the fewest bytes left over.
"""
import argparse
import collections
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

DELIMS = [b"\r\n", b"\n", b"\x00", b"\xff\xff", b"|", b";", b"\x03"]


def printable_ratio(data):
    if not data:
        return 0.0
    ok = sum(1 for b in data if 32 <= b < 127 or b in (9, 10, 13))
    return ok / len(data)


def test_delimiter(data, delim):
    parts = [p for p in data.split(delim) if p]
    if len(parts) < 2:
        return None
    sizes = [len(p) for p in parts]
    spread = max(sizes) - min(sizes)
    return {"records": len(parts), "avg": sum(sizes) // len(sizes), "spread": spread}


def test_length_prefix(data, width, order):
    """Coba baca panjang di awal record lalu lompat."""
    off, lens, ok = 0, [], 0
    while off + width < len(data):
        length = int.from_bytes(data[off:off + width], order)
        if length <= 0 or length > len(data) - off - width:
            break
        lens.append(length)
        off += width + length
        ok += 1
        if ok > 500:
            break
    if ok < 2:
        return None
    leftover = len(data) - off
    return {"records": ok, "width": width, "order": order,
            "avg_len": sum(lens) // len(lens), "leftover": leftover}


def test_fixed(data, size):
    if size <= 0 or len(data) < size * 2:
        return None
    blocks = len(data) // size
    return {"records": blocks, "size": size, "leftover": len(data) % size}


def run(a):
    log.banner(f"protocol {os.path.basename(a.capture)}")
    data = open(a.capture, "rb").read()
    log.info(f"{len(data)} byte, printable {printable_ratio(data) * 100:.0f}%")
    log.ok(f"byte unik: {len(set(data))}, entropy blok awal "
           f"{len(collections.Counter(data[:4096])) / min(4096, len(data)):.2f}")

    results = []
    for d in DELIMS:
        r = test_delimiter(data, d)
        if r:
            results.append(("delimiter", d, r))
    for width in (1, 2, 4):
        for order in ("little", "big"):
            r = test_length_prefix(data, width, order)
            if r and r["leftover"] <= a.max_left:
                results.append(("length-prefix", f"{width}B/{order}", r))
    for size in (16, 32, 64, 128, 256, 512, 1024):
        r = test_fixed(data, size)
        if r and r["records"] >= 2 and r["leftover"] <= a.max_left:
            results.append(("fixed-size", size, r))

    results.sort(key=lambda x: (x[2].get("leftover", 0), -x[2]["records"]))
    if not results:
        log.warn("nol hipotesis cocok; capture mungkin butuh stream utuh")
    for kind, spec, detail in results[:8]:
        log.ok(f"{kind:<14} {str(spec):<14} {detail}")

    strings = [s for s in data.split(b"\x00") if len(s) >= 4 and printable_ratio(s) > 0.9]
    if strings:
        log.ok(f"{len(strings)} string NUL-terminated")
        for s in strings[:8]:
            log.raw("  " + s.decode("latin-1", "ignore")[:90])

    log.info("langkah lanjut: kirim ulang record dengan satu field diubah, "
             "lihat field mana yang mengubah respons")
    if a.evidence:
        log.save(a.evidence, "protocol.txt",
                 "\n".join(f"{k}\t{s}\t{d}" for k, s, d in results))
        log.evidence(a.evidence, "protocol.jsonl", {"capture": a.capture})
    return 0


def add_args(p):
    p.add_argument("capture")
    p.add_argument("--max-left", type=int, default=8)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="protocol_reverse", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
