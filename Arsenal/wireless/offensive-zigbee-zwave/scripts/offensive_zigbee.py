#!/usr/bin/env python3
"""offensive-zigbee-zwave - decode 802.15.4 frames and plan the radio work.

Parses the MAC header of a ZigBee/802.15.4 frame from hex (frame type, addressing
mode, PAN, source/dest, sequence), and prints the killerbee/zbstumbler command
set for the interface you have. Z-Wave frames are summarised by region/frequency.
"""
import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

FCF_TYPES = {0: "beacon", 1: "data", 2: "ack", 3: "command"}


def decode_802154(hexstr):
    d = bytes.fromhex(hexstr.replace(" ", ""))
    if len(d) < 3:
        raise ValueError("frame terlalu pendek")
    fcf = int.from_bytes(d[0:2], "little")
    ftype = fcf & 0x7
    security = bool(fcf & 0x8)
    pan_compress = bool(fcf & 0x40)
    dst_mode = (fcf >> 10) & 0x3
    src_mode = (fcf >> 14) & 0x3
    out = {"frame": FCF_TYPES.get(ftype, f"0x{ftype}"), "security": security,
           "pan_compress": pan_compress, "seq": d[2]}
    off = 3
    modes = {0: 0, 2: 2, 3: 8}

    def addr(size):
        nonlocal off
        if size == 2:
            val = int.from_bytes(d[off:off + 2], "little")
            off += 2
            return f"0x{val:04x}"
        val = ":".join(f"{b:02x}" for b in d[off:off + 8][::-1])
        off += 8
        return val

    if dst_mode:
        pan = int.from_bytes(d[off:off + 2], "little") if not pan_compress else None
        if pan is not None:
            off += 2
            out["dst_pan"] = f"0x{pan:04x}"
        out["dst"] = addr(modes[dst_mode])
    if src_mode:
        if pan_compress and "dst_pan" in out:
            out["src_pan"] = out["dst_pan"]
        else:
            out["src_pan"] = f"0x{int.from_bytes(d[off:off + 2], 'little'):04x}"
            off += 2
        out["src"] = addr(modes[src_mode])
    out["header_len"] = off
    out["payload_hex"] = d[off:off + 24].hex()
    return out


def run(a):
    log.banner("zigbee/zwave")
    if a.frame:
        try:
            info = decode_802154(a.frame)
            for k, v in info.items():
                log.ok(f"{k:<12} {v}")
        except Exception as e:
            log.err(str(e))

    log.info("killerbee (ZigBee):")
    for line in (
        "sudo zbid                       # daftar adapter (APIMOTE/nRF/CC2531)",
        "sudo zbstumbler -i 1            # temukan PAN dan channel",
        "sudo zbdump -i 1 -c 15 -w zb.pcap",
        "sudo zbreplay -i 1 -r zb.pcap   # replay frame apa adanya",
        "python3 -m killerbee.tools.zbfind -i 1",
    ):
        log.raw("    " + line)

    log.info("Z-Wave:")
    for line in (
        "sudo z-wave-sniffer --device /dev/ttyUSB0   # butuh firmware Zniffer",
        "# frekuensi: EU 868.42 MHz, US 908.42 MHz, ANZ 921.42 MHz",
        "# S2 bootstrapping memakai DSK; S0 rentan replay -> cek frame counter",
    ):
        log.raw("    " + line)

    log.info("Bandingkan: ZigBee memakai AES-128-CCM*; kunci jaringan bocor = semua "
             "perintah bisa dipalsukan")
    if a.evidence and a.frame:
        log.save(a.evidence, "zigbee-frame.txt", str(decode_802154(a.frame)))
    return 0


def add_args(p):
    p.add_argument("--frame", default="", help="hex frame 802.15.4")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_zigbee", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
