#!/usr/bin/env python3
"""hardware-interfaces - find and identify the debug interfaces on a board.

Reads a logic-analyser capture to estimate UART baud from edge widths, prints the
standard pinouts for UART/JTAG/SWD/SPI/I2C, and turns a UART transcript into
readable text. No hardware is driven from here.
"""
import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

BAUDS = [9600, 19200, 38400, 57600, 74880, 115200, 230400, 460800, 921600]

PINOUTS = {
    "UART": ["GND", "TX (target->host)", "RX (host->target)", "VCC (3.3V, jangan 5V)"],
    "JTAG": ["TCK", "TMS", "TDI", "TDO", "TRST", "GND", "VREF"],
    "SWD": ["SWDIO", "SWCLK", "GND", "VREF (3.3V)", "RESET (opsional)"],
    "SPI": ["MOSI", "MISO", "SCLK", "CS", "GND", "VCC"],
    "I2C": ["SDA", "SCL", "GND", "VCC"],
}


def estimate_baud(capture, sample_rate):
    """Bit width dari transisi terpendek; baud = sample_rate / bit_width."""
    with open(capture, "rb") as f:
        data = f.read()
    if len(data) < 8:
        return None
    bits = []
    prev = data[0]
    run = 1
    for b in data[1:]:
        if b == prev:
            run += 1
        else:
            bits.append(run)
            prev, run = b, 1
    bits.append(run)
    short = min([b for b in bits if b > 0] or [0])
    if not short:
        return None
    bit_seconds = short / sample_rate
    approx = 1 / bit_seconds
    closest = min(BAUDS, key=lambda x: abs(x - approx))
    return {"edge_samples": short, "estimated": round(approx), "likely": closest,
            "error_pct": round(abs(approx - closest) / closest * 100, 1)}


def uart_text(raw):
    try:
        text = open(raw, "rb").read().decode("utf-8", "ignore")
    except Exception:
        return ""
    printable = sum(1 for c in text if c.isprintable() or c in "\r\n\t")
    return text if printable > len(text) * 0.8 else ""


def run(a):
    log.banner("hardware interfaces")
    if a.capture and a.sample_rate:
        est = estimate_baud(a.capture, a.sample_rate)
        if est:
            log.ok(f"baud: ~{est['estimated']} -> coba {est['likely']} "
                   f"(error {est['error_pct']}%)")
        else:
            log.warn("capture terlalu pendek")

    if a.log:
        text = uart_text(a.log)
        if text:
            log.ok(f"{len(text)} char terbaca")
            for line in text.splitlines()[: a.show]:
                log.raw("  " + line[:140])
            for pat in ("login", "password", "root", "uboot", "U-Boot", "console"):
                if pat.lower() in text.lower():
                    log.ok(f"indikator: {pat}")
        else:
            log.warn("bukan teks; coba baud lain")

    print()
    for name, pins in PINOUTS.items():
        log.ok(f"{name}: " + ", ".join(pins))
    log.info("urutan: cari pad 4-pin berdekatan -> GND dulu (kontinuitas ke shield), "
             "lalu TX saat boot mengeluarkan teks")
    if a.evidence:
        log.evidence(a.evidence, "hw.jsonl", {"capture": a.capture or a.log})
    return 0


def add_args(p):
    p.add_argument("--capture", default="", help="file sample dari logic analyzer")
    p.add_argument("--sample-rate", type=float, default=0.0)
    p.add_argument("--log", default="", help="transcript UART")
    p.add_argument("--show", type=int, default=20)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="hardware_interfaces", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
