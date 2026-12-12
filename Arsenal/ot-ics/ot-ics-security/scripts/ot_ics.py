#!/usr/bin/env python3
"""ot-ics-security - Modbus and PLC exposure.

Modbus has no authentication; the only question is whether it is reachable. This
builds a real Modbus/TCP request, reads holding registers and the device
identification object, and reports what the PLC is willing to answer unauthenticated.
"""
import argparse
import os
import socket
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

VENDORS = {
    0x01: "Schneider Electric", 0x02: "Siemens", 0x03: "ABB", 0x04: "Rockwell",
    0x05: "Mitsubishi", 0x06: "Omron", 0x08: "Yaskawa", 0x0A: "GE",
}


def mbap(unit, pdu, tid):
    return struct.pack("!HHHB", tid, 0, len(pdu) + 1, unit) + pdu


def modbus(host, port, unit, pdu, timeout, tid=1):
    s = socket.create_connection((host, port), timeout=timeout)
    s.settimeout(timeout)
    s.sendall(mbap(unit, pdu, tid))
    data = s.recv(1024)
    s.close()
    return data


def read_holding(host, port, unit, addr, count, timeout):
    pdu = struct.pack("!BHH", 3, addr, count)
    data = modbus(host, port, unit, pdu, timeout)
    if len(data) < 9:
        return None, data
    fn = data[7]
    if fn & 0x80:
        return {"exception": data[8]}, data
    byte_count = data[8]
    regs = struct.unpack(f"!{byte_count // 2}H", data[9:9 + byte_count])
    return {"registers": list(regs)[:20]}, data


def device_id(host, port, unit, timeout):
    pdu = bytes([0x2B, 0x0E, 0x01, 0x00])
    data = modbus(host, port, unit, pdu, timeout, tid=2)
    if len(data) < 10 or data[7] != 0x2B:
        return {}
    out, off = {}, 9
    while off + 2 <= len(data) and data[off] != 0xFF:
        oid, olen = data[off], data[off + 1]
        val = data[off + 2:off + 2 + olen].decode("latin-1", "ignore")
        names = {0x00: "vendor", 0x01: "product", 0x02: "version", 0x03: "url",
                 0x04: "product_name", 0x05: "model", 0x06: "app_name"}
        out[names.get(oid, hex(oid))] = val
        off += 2 + olen
    return out


def run(a):
    log.banner(f"modbus {a.host}:{a.port}")
    if not socket.create_connection((a.host, a.port), timeout=a.timeout):
        log.err("port tertutup")
        return 1
    log.ok("Modbus/TCP terbuka (nol autentikasi by design)")

    did = device_id(a.host, a.port, a.unit, a.timeout)
    if did:
        log.ok(f"device id: {did}")
        vendor = did.get("vendor", "")
        for v in VENDORS.values():
            if v.lower() in vendor.lower():
                log.ok(f"vendor: {v}")
                break
    else:
        log.info("device identification tidak dijawab")

    res, raw = read_holding(a.host, a.port, a.unit, a.addr, a.count, a.timeout)
    if res and "registers" in res:
        log.ok(f"holding register {a.addr}..{a.addr + a.count - 1}: {res['registers']}")
    elif res:
        log.warn(f"exception: {res}")
    else:
        log.warn(f"balasan tidak dikenal ({len(raw)}b)")

    log.info("dampak: register writable (fungsi 6/16) bisa mengubah setpoint; "
             "cek apakah unit merespons fungsi tulis sebelum menyimpulkan")
    log.info("perbaikan: segmentasi, Modbus-aware firewall, deteksi write dari host IT")
    if a.evidence:
        log.evidence(a.evidence, "modbus.jsonl",
                     {"host": a.host, "device": did, "regs": res})
    return 0


def add_args(p):
    p.add_argument("--host", required=True)
    p.add_argument("--port", type=int, default=502)
    p.add_argument("--unit", type=int, default=1)
    p.add_argument("--addr", type=int, default=0)
    p.add_argument("--count", type=int, default=8)
    p.add_argument("--timeout", type=float, default=6)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="ot_ics", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
