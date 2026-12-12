#!/usr/bin/env python3
"""vehicle-can-ecu - read a CAN capture like a tester.

Parses candump/savvycan logs, separates broadcast traffic from diagnostics, finds
UDS request/response pairs (7E0/7E8 range), and summarises the IDs that change
with driver actions - which is where the attack surface lives.
"""
import argparse
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

LINE = re.compile(r"\(?(\d+\.\d+)\)?\s+(can\w*|\w+)\s+([0-9A-Fa-f]{3,8})#([0-9A-Fa-f]*)")

UDS_IDS = {"7DF": "fungsi broadcast", "7E0": "ECU 0 request", "7E1": "ECU 1 request",
           "7E2": "ECU 2 request", "7E3": "ECU 3 request", "7E8": "ECU 0 response",
           "7E9": "ECU 1 response", "7EA": "ECU 2 response", "7EB": "ECU 3 response"}


def parse(path):
    frames = []
    for line in open(path, encoding="utf-8", errors="ignore"):
        m = LINE.search(line)
        if not m:
            continue
        frames.append({"t": float(m.group(1)), "bus": m.group(2),
                       "id": m.group(3).upper(), "data": m.group(4).upper()})
    return frames


UDS_SVC = {"10": "DiagnosticSessionControl", "11": "ECUReset",
           "22": "ReadDataByIdentifier", "27": "SecurityAccess",
           "2E": "WriteDataByIdentifier", "31": "RoutineControl",
           "3E": "TesterPresent", "7F": "NegativeResponse",
           "50": "SessionControl-ACK", "62": "ReadData-ACK",
           "67": "SecurityAccess-ACK", "6E": "WriteData-ACK"}


def uds_decode(data):
    """Sebagian log menaruh byte panjang di depan; coba dua posisi."""
    if len(data) < 4:
        return None
    for sid in (data[2:4], data[:2]):
        if sid in UDS_SVC:
            return UDS_SVC[sid]
    return data[:2]


def run(a):
    log.banner(f"can {os.path.basename(a.log)}")
    frames = parse(a.log)
    if not frames:
        log.err("nol frame terbaca (format candump)")
        return 1
    log.ok(f"{len(frames)} frame, durasi {frames[-1]['t'] - frames[0]['t']:.1f}s")

    per_id = Counter(f["id"] for f in frames)
    log.ok("ID tersibuk")
    for cid, n in per_id.most_common(10):
        name = UDS_IDS.get(cid, "")
        log.raw(f"  {cid:<6} {n:>6} frame  {name}")

    diag = [f for f in frames if f["id"] in UDS_IDS]
    if diag:
        log.ok(f"{len(diag)} frame diagnostik")
        seq = []
        for f in diag[:200]:
            svc = uds_decode(f["data"])
            seq.append((f["id"], svc, f["data"][:16]))
            log.raw(f"  {f['id']} {svc!s:<28} {f['data'][:16]}")

    changing = defaultdict(set)
    for f in frames:
        changing[f["id"]].add(f["data"])
    volatile = [(cid, len(v)) for cid, v in changing.items() if 3 <= len(v) <= 200]
    volatile.sort(key=lambda x: -x[1])
    if volatile:
        log.ok("ID yang berubah (kandidat kontrol)")
        for cid, n in volatile[:8]:
            log.raw(f"  {cid:<6} {n} nilai unik")

    if any(f["id"] in ("7DF",) for f in frames):
        log.info("7DF hadir -> scanner/tester aktif di bus; hati-hati saat replay")

    log.info("langkah: identifikasi ID -> ubah satu byte -> lihat efek fisik (di lab); "
             "UDS 27 = security access, jangan brute di kendaraan nyata")
    if a.evidence:
        log.evidence(a.evidence, "can.jsonl",
                     {"frames": len(frames), "ids": len(per_id)})
    return 0


def add_args(p):
    p.add_argument("log")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="vehicle_can", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
