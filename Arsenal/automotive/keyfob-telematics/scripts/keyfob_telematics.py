#!/usr/bin/env python3
"""keyfob-telematics - read a captured remote signal file.

Parses Flipper Zero .sub and generic timing dumps: frequency, modulation, raw
timing array, then estimates the bit pattern and pulse-width statistics. That is
what you need before replay or before deciding the rolling code needs a
different approach.
"""
import argparse
import os
import statistics
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log


def parse_sub(path):
    info = {"file": os.path.basename(path)}
    timings = []
    for line in open(path, encoding="utf-8", errors="ignore"):
        line = line.strip()
        if line.startswith("Frequency:"):
            info["frequency"] = int(line.split(":")[1].strip())
        elif line.startswith("Preset:"):
            info["preset"] = line.split(":", 1)[1].strip()
        elif line.startswith("Protocol:"):
            info["protocol"] = line.split(":", 1)[1].strip()
        elif line.startswith("RAW_Data:"):
            body = line.split(":", 1)[1]
            timings += [int(x) for x in body.split() if x.lstrip("-").isdigit()]
        elif line.startswith("TE:"):
            info["te"] = line.split(":", 1)[1].strip()
    info["timings"] = timings
    return info


def timing_stats(timings):
    pos = [abs(t) for t in timings if t > 0]
    neg = [abs(t) for t in timings if t < 0]
    if not pos:
        return {}
    base = min(pos)
    bits = []
    for t in timings:
        if t > 0:
            bits.append("1" if t > base * 1.6 else "0")
        else:
            bits.append("_")
    return {"edges": len(timings), "short": base,
            "long_median": round(statistics.median(pos), 1),
            "negative_ratio": round(len(neg) / max(len(timings), 1), 2),
            "bitstring": "".join(bits)[:128]}


def run(a):
    log.banner(f"keyfob {os.path.basename(a.file)}")
    if not os.path.isfile(a.file):
        log.err("file tidak ada")
        return 1

    if a.file.endswith(".sub"):
        info = parse_sub(a.file)
        log.ok(f"frequency {info.get('frequency', '?')} Hz, "
               f"preset {info.get('preset', '?')}, protocol {info.get('protocol', '?')}")
        timings = info.get("timings", [])
    else:
        raw = open(a.file, encoding="utf-8", errors="ignore").read().split()
        timings = [int(x) for x in raw if x.lstrip("-").isdigit()]

    if not timings:
        log.warn("nol timing; file mungkin bukan raw capture")
        return 1

    stats = timing_stats(timings)
    log.ok(f"{stats['edges']} edge, pulsa pendek {stats['short']}us, "
           f"median {stats['long_median']}us")
    log.raw("  bit: " + stats["bitstring"])

    bits = stats["bitstring"].replace("_", "")
    if bits:
        log.ok(f"estimasi {len(bits)} bit: {bits[:64]}")
        if len(set(bits)) == 1:
            log.warn("semua bit sama -> timing/level mungkin terbalik")

    print()
    log.info("rolling code (KeeLoq/HCS301): capture ulang 2x, bandingkan; "
             "kalau berubah -> replay tidak akan bekerja")
    log.info("fixed code: replay layak; simpan file utuh dan catat tombol yang ditekan")
    log.info("sub-GHz legality: hanya untuk kendaraan/aset milik sendiri")
    if a.evidence:
        log.evidence(a.evidence, "keyfob.jsonl", {"file": a.file,
                                                  "edges": stats["edges"]})
    return 0


def add_args(p):
    p.add_argument("file")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="keyfob", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
