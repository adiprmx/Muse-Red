#!/usr/bin/env python3
"""offensive-lorawan-sdr - decode LoRaWAN frames and map the attack surface.

Parses PHYPayload hex: join-request, join-accept and data frames (FHDR), prints
DevAddr/FCtrl/FCnt/FPort, and states which key protects which field. Nothing is
transmitted; this is the analysis half before any SDR work.
"""
import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

MTYPE = {0: "JOIN-REQUEST", 1: "JOIN-ACCEPT", 2: "UNCONF-UP", 3: "UNCONF-DOWN",
         4: "CONF-UP", 5: "CONF-DOWN", 6: "RFU", 7: "PROPRIETARY"}


def decode(hexstr):
    data = bytes.fromhex(hexstr.replace(" ", ""))
    mtype = data[0] >> 5
    out = {"mtype": MTYPE.get(mtype, "?"), "len": len(data)}
    if mtype == 0 and len(data) >= 23:
        out.update(join_eui=data[1:9][::-1].hex(), dev_eui=data[9:17][::-1].hex(),
                   dev_nonce=data[17:19][::-1].hex(),
                   mic=data[-4:].hex(), key="AppKey (root)")
    elif mtype == 1 and len(data) >= 17:
        out.update(join_nonce=data[1:4][::-1].hex(), net_id=data[4:7][::-1].hex(),
                   dev_addr=data[7:11][::-1].hex(), dl_settings=hex(data[11]),
                   rx_delay=hex(data[12]), key="NwkSKey/AppSKey turunan")
    elif mtype in (2, 3, 4, 5) and len(data) >= 12:
        fhdr = data[1:8]
        out.update(dev_addr=fhdr[0:4][::-1].hex(),
                   fctrl=hex(fhdr[4]), fcnt=int.from_bytes(fhdr[5:7], "little"),
                   fopts_len=fhdr[4] & 0x0F,
                   fport=data[8] if len(data) > 8 else None,
                   mic=data[-4:].hex(),
                   key="NwkSKey (MIC) + AppSKey (payload)")
    return out


def run(a):
    log.banner("lorawan")
    frames = []
    if a.frame:
        frames.append(a.frame)
    if a.file and os.path.isfile(a.file):
        frames += [l.strip() for l in open(a.file, encoding="utf-8", errors="ignore")
                   if l.strip() and not l.startswith("#")]

    if not frames:
        log.err("--frame HEX atau --file daftar hex")
        return 1

    for i, f in enumerate(frames[: a.show]):
        try:
            info = decode(f)
        except Exception as e:
            log.warn(f"frame {i}: {e}")
            continue
        log.ok(f"frame {i}: {info['mtype']} ({info['len']}b)")
        for k, v in info.items():
            if k in ("mtype", "len"):
                continue
            log.raw(f"    {k:<10} {v}")

    print()
    log.ok("permukaan serangan")
    for line in (
        "join-replay: DevNonce harus naik; server yang tidak cek -> join replay",
        "bit-flip: MIC memakai AES-CMAC; satu bit salah -> frame ditolak (kalau benar)",
        "key-confusion: NwkSKey/AppSKey sama -> payload bisa dibaca setelah join",
        "jamming + replay: butuh SDR (HackRF/LimeSDR), bukan modul ini",
    ):
        log.raw("  - " + line)

    if a.evidence:
        log.save(a.evidence, "lorawan.txt",
                 "\n".join(str(decode(f)) for f in frames if f))
    return 0


def add_args(p):
    p.add_argument("--frame", default="")
    p.add_argument("--file", default="")
    p.add_argument("--show", type=int, default=10)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_lorawan", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
