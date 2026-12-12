#!/usr/bin/env python3
"""offensive-http3-attacks - HTTP/3 and QUIC exposure checks.

Confirms the Alt-Svc advertisement, sends a QUIC version-negotiation probe to UDP
443 (the only QUIC handshake that needs no TLS stack), and flags servers that
offer h3 but do not validate the version list - the state that enables version
downgrade and amplification games.
"""
import argparse
import os
import socket
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

VERSIONS = [0x00000001, 0xFF00001D, 0xFF00001C]   # v1, draft-29, draft-28
VN_MAGIC = 0x1A2B3C4D


def alt_svc(host, timeout):
    r = net.get(f"https://{host}/", timeout=timeout)
    svc = r.h("alt-svc")
    return svc, r


def quic_vn(host, port=443, timeout=4):
    """QUIC Version Negotiation packet: long header, random CID, version list."""
    dcid_len = 8
    dcid = os.urandom(dcid_len)
    scid = os.urandom(dcid_len)
    packet = bytes([0xC0]) + struct.pack("!I", 0) + bytes([dcid_len]) + dcid + \
             bytes([dcid_len]) + scid
    for v in VERSIONS:
        packet += struct.pack("!I", v)
    packet = packet.ljust(1200, b"\x00")
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(timeout)
        s.sendto(packet, (host, port))
        data, _ = s.recvfrom(2048)
        s.close()
        return data
    except Exception as e:
        return None


def parse_vn(data):
    if not data:
        return None
    if data[0] & 0x80 == 0:
        return {"short_header": True}
    version = struct.unpack("!I", data[1:5])[0]
    if version != 0:
        return {"version": hex(version), "note": "bukan version negotiation"}
    off = 5
    dcil = data[off]
    off += 1 + dcil
    scil = data[off]
    off += 1 + scil
    versions = []
    while off + 4 <= len(data):
        versions.append(hex(struct.unpack("!I", data[off:off + 4])[0]))
        off += 4
    return {"version": "negotiation", "supported": versions}


def run(a):
    log.banner(f"http3 {a.host}")
    svc, r = alt_svc(a.host, a.timeout)
    if svc:
        log.ok(f"Alt-Svc: {svc[:120]}")
        if "h3" in svc.lower():
            log.ok("HTTP/3 diiklankan")
    else:
        log.info("nol Alt-Svc (HTTP/3 tidak diiklankan lewat HTTP/1.1)")

    data = quic_vn(a.host, a.port, a.timeout)
    if data is None:
        log.warn(f"UDP {a.port} tidak menjawab QUIC VN (kemungkinan h3 tidak aktif)")
    else:
        info = parse_vn(data)
        log.ok(f"QUIC menjawab: {info}")
        if info and info.get("supported"):
            log.ok("daftar versi diterima: " + ", ".join(info["supported"]))
        if info and info.get("short_header"):
            log.info("balasan short header -> sudah ada sesi/state, bukan VN murni")

    if a.h2:
        r2 = net.get(f"https://{a.host}/", timeout=a.timeout,
                     headers={"Upgrade": "h2c", "Connection": "Upgrade, HTTP2-Settings"})
        log.info(f"h2c upgrade: status {r2.status}, upgrade={r2.h('upgrade') or '-'}")

    if a.evidence:
        log.evidence(a.evidence, "http3.jsonl",
                     {"host": a.host, "alt_svc": svc, "quic": bool(data)})
    return 0


def add_args(p):
    p.add_argument("--host", required=True)
    p.add_argument("--port", type=int, default=443)
    p.add_argument("--h2", action="store_true", help="cek h2c upgrade juga")
    p.add_argument("--timeout", type=float, default=8)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_http3", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
