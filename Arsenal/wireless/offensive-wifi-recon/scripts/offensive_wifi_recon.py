#!/usr/bin/env python3
"""offensive-wifi-recon - read a scan and turn it into a target list.

Parses airodump-ng CSV, wash output or kismet JSON into one table: BSSID,
channel, encryption, signal, clients. Ranks by signal and by weakness (WEP <
WPS < WPA2-PSK < WPA3) so the next step is obvious.
"""
import argparse
import csv
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

WEAKNESS = {"WEP": 0, "WPS": 1, "OPN": 0, "WPA": 2, "WPA2": 2, "WPA3": 3, "SAE": 3}


def parse_airodump(path):
    rows = []
    with open(path, encoding="utf-8", errors="ignore") as f:
        content = f.read().replace("\r", "")
    blocks = content.split("\n\n")
    for block in blocks:
        lines = [l for l in block.splitlines() if l.strip()]
        if not lines or "BSSID" not in lines[0]:
            continue
        for line in lines[1:]:
            parts = [p.strip() for p in line.split(",")]
            if len(parts) < 14 or not re.match(r"([0-9A-Fa-f]{2}:){5}", parts[0]):
                continue
            rows.append({"bssid": parts[0], "channel": parts[3], "privacy": parts[5],
                         "cipher": parts[6], "auth": parts[7], "power": parts[8],
                         "essid": parts[13]})
    return rows


def parse_wash(path):
    rows = []
    for line in open(path, encoding="utf-8", errors="ignore"):
        parts = line.split()
        if len(parts) < 5 or not re.match(r"([0-9A-Fa-f]{2}:){5}", parts[0]):
            continue
        rows.append({"bssid": parts[0], "channel": parts[1], "rssi": parts[2],
                     "wps": parts[3], "essid": " ".join(parts[4:])})
    return rows


def rank(row):
    text = " ".join(str(v) for v in row.values()).upper()
    score = 9
    for key, value in WEAKNESS.items():
        if key in text:
            score = min(score, value)
    if "WPS" in text:
        score = min(score, 1)
    return score


def run(a):
    log.banner("wifi recon")
    if not a.scan or not os.path.isfile(a.scan):
        log.err("--scan file.csv hasil airodump, atau file wash")
        log.info("di adapter: airodump-ng wlan0mon -w scan --output-format csv")
        return 1

    rows = parse_airodump(a.scan)
    kind = "airodump"
    if not rows:
        rows = parse_wash(a.scan)
        kind = "wash"
    if not rows:
        log.warn("format tidak dikenali")
        return 1

    rows.sort(key=lambda r: (rank(r), -int(r.get("power") or r.get("rssi") or -100)))
    log.ok(f"{len(rows)} AP ({kind})")
    for r in rows[: a.show]:
        log.raw(f"  score {rank(r)}  {r['bssid']}  ch={r.get('channel', '?'):<3} "
                f"{r.get('essid', '')[:24]:<24} {r.get('privacy', r.get('wps', ''))}")

    weak = [r for r in rows if rank(r) <= 2]
    if weak:
        log.ok(f"{len(weak)} target lemah (WEP/WPS/WPA2-PSK)")
        for r in weak[:5]:
            log.raw(f"    {r['bssid']}  {r.get('essid', '')}")

    if a.evidence:
        import json
        log.save(a.evidence, "wifi-scan.json", json.dumps(rows, indent=2))
        log.evidence(a.evidence, "wifi-recon.jsonl", {"aps": len(rows)})
    return 0


def add_args(p):
    p.add_argument("--scan", default="")
    p.add_argument("--show", type=int, default=20)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="wifi_recon", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
