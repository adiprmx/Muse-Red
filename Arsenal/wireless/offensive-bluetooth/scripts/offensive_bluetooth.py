#!/usr/bin/env python3
"""offensive-bluetooth - BLE surface: scan, decode, and known attack paths.

Parses a BLE scan (hcitool lescan, bluetoothctl or a saved log) into devices with
address type and name, flags trackers, and prints the attack path for each known
class of weakness. Reads captures; never transmits.
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

MAC = re.compile(r"([0-9A-F]{2}:){5}[0-9A-F]{2}", re.I)

TRACKERS = {"apple": ["AirPods", "Find My", "AirTag"],
            "tile": ["Tile"], "samsung": ["Galaxy SmartTag"],
            "google": ["Fast Pair"], "garmin": ["Garmin"],
            "fitbit": ["Fitbit"], "xiaomi": ["Mi Band", "MI Band"]}

ATTACKS = {
    "KNOB": "negosiasi entropy key 1 byte -> brute 2^8, butuh adapter khusus",
    "BIAS": "impersonasi perangkat paired -> pivot ke host terpercaya",
    "BlueBorne": "stack Linux/Android lama -> RCE tanpa pairing",
    "BLEEDINGBIT": "chipset TI/CC2640 -> RCE lewat BLE advertisement",
    "tracker": "device mengiklankan identitas pemilik -> profiling fisik",
}


def parse(path):
    devices = {}
    for line in open(path, encoding="utf-8", errors="ignore"):
        m = MAC.search(line)
        if not m:
            continue
        mac = m.group(0).upper()
        name = line[m.end():].strip(" \t-")[:40]
        devices.setdefault(mac, {"name": name or "?", "lines": 0})
        devices[mac]["lines"] += 1
    return devices


def classify(name):
    low = name.lower()
    for vendor, keys in TRACKERS.items():
        if any(k.lower() in low for k in keys):
            return vendor
    return ""


def run(a):
    log.banner("bluetooth")
    if not a.scan or not os.path.isfile(a.scan):
        log.err("--scan file hasil 'hcitool lescan --duplicates' atau "
                "'bluetoothctl scan on' (simpan output)")
        return 1

    devices = parse(a.scan)
    log.ok(f"{len(devices)} device unik")
    for mac, info in sorted(devices.items(), key=lambda kv: -kv[1]["lines"]):
        vendor = classify(info["name"])
        log.raw(f"  {mac}  {info['name'][:28]:<28} {vendor}{' (tracker)' if vendor else ''}")

    print()
    log.ok("attack path yang tersedia")
    for k, v in ATTACKS.items():
        log.raw(f"  {k:<11} {v}")

    log.info("sniff: sudo btmon -w bt.snoop  |  BLE: sudo bettercap -iface hci0")
    log.info("nRF52 + sniffer: nrfutil / Sniffle untuk BLE 5 extended advertising")
    if a.evidence:
        log.save(a.evidence, "ble-devices.txt",
                 "\n".join(f"{m}\t{i['name']}" for m, i in devices.items()))
    return 0


def add_args(p):
    p.add_argument("--scan", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_bluetooth", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
