#!/usr/bin/env python3
"""offensive-google-workspace - DNS-level Workspace recon and misconfiguration.

Reads MX/SPF/DKIM/DMARC to confirm Workspace, spots legacy providers still in
the chain, checks the verification TXT records that leak tenant setup, and
reports which phishing paths the configuration still allows.
"""
import argparse
import os
import random
import socket
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log


def q(name, qtype=16, server="8.8.8.8", timeout=5):
    qid = random.randint(0, 65535)
    pkt = struct.pack("!HHHHHH", qid, 0x0100, 1, 0, 0, 0)
    for label in name.strip(".").split("."):
        pkt += bytes([len(label)]) + label.encode()
    pkt += b"\x00" + struct.pack("!HH", qtype, 1)
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(timeout)
        s.sendto(pkt, (server, 53))
        data, _ = s.recvfrom(4096)
        s.close()
    except Exception:
        return []
    return parse(data)


def parse(data):
    out = []
    if len(data) < 12:
        return out
    an = struct.unpack("!H", data[6:8])[0]
    off = 12
    while off < len(data) and data[off]:
        off += 1 + data[off]
    off += 5
    for _ in range(an):
        if off >= len(data):
            break
        while off < len(data) and data[off]:
            if data[off] & 0xC0 == 0xC0:
                off += 1
                break
            off += 1 + data[off]
        off += 1
        if off + 10 > len(data):
            break
        rtype, _, _, rdlen = struct.unpack("!HHIH", data[off:off + 10])
        off += 10
        rd = data[off:off + rdlen]
        if rtype == 15:
            out.append(("MX", read_name(data, off + 2)[:80]))
        elif rtype == 16 and rd:
            txt, i = b"", 0
            while i < len(rd):
                ln = rd[i]
                txt += rd[i + 1:i + 1 + ln]
                i += 1 + ln
            out.append(("TXT", txt.decode("utf-8", "ignore")))
        elif rtype == 5:
            out.append(("CNAME", read_name(data, off)[:80]))
        off += rdlen
    return out


def read_name(data, off):
    labels, jumps = [], 0
    while off < len(data) and jumps < 10:
        l = data[off]
        if l == 0:
            break
        if l & 0xC0 == 0xC0:
            ptr = struct.unpack("!H", data[off:off + 2])[0] & 0x3FFF
            labels.append(read_name(data, ptr))
            break
        labels.append(data[off + 1:off + 1 + l].decode("utf-8", "ignore"))
        off += 1 + l
        jumps += 1
    return ".".join(labels)


def run(a):
    log.banner(f"google workspace {a.domain}")
    mx = [v for k, v in q(a.domain, 15) if k == "MX"]
    txt = [v for k, v in q(a.domain, 16) if k == "TXT"]
    dmarc = [v for k, v in q("_dmarc." + a.domain, 16) if k == "TXT" and "DMARC1" in v]
    dkim = [v for k, v in q("google._domainkey." + a.domain, 16) if k == "TXT"]

    providers = set()
    for m in mx:
        m = m.lower()
        if "google" in m or "googlemail" in m:
            providers.add("google")
        elif "outlook" in m or "protection.outlook" in m:
            providers.add("microsoft")
        elif "pphosted" in m or "proofpoint" in m:
            providers.add("proofpoint")
        elif "mimecast" in m:
            providers.add("mimecast")
        elif "barracuda" in m:
            providers.add("barracuda")
        elif m.strip():
            providers.add(m.split()[-1][:40])

    log.ok(f"MX: {', '.join(mx[:4]) or '-'}")
    log.ok(f"provider: {', '.join(sorted(providers)) or 'tidak dikenal'}")

    if "google" not in providers:
        log.warn("bukan Google Workspace (MX bukan google)")
    if any("spf" in t.lower() for t in txt):
        spf = [t for t in txt if t.lower().startswith("v=spf1")]
        if spf:
            log.ok(f"SPF: {spf[0][:120]}")
            if "_spf.google.com" in spf[0]:
                log.ok("SPF mencakup Google -> Workspace aktif")
            if spf[0].count("include:") > 4:
                log.warn(f"{spf[0].count('include:')} include -> rantai panjang, cek "
                         "include mati (SPF fail terbuka)")
    if dmarc:
        log.ok(f"DMARC: {dmarc[0][:110]}")
    else:
        log.warn("DMARC tidak ada -> spoof bisa masuk")

    if dkim:
        log.ok("DKIM google selector ditemukan")
    else:
        log.warn("DKIM google selector tidak ada (mungkin belum diaktifkan)")

    verify = [t for t in txt if "google-site-verification" in t.lower()]
    if verify:
        log.ok("TXT verifikasi Google -> domain pernah/aktif diverifikasi Workspace")

    adm = [t for t in txt if t.lower().startswith("v=spf1") and "~all" in t.lower()]
    if adm:
        log.warn("SPF memakai ~all (softfail) -> email palsu tetap diterima sebagai spam")

    if a.evidence:
        log.evidence(a.evidence, "gws.jsonl",
                     {"domain": a.domain, "providers": sorted(providers),
                      "dmarc": bool(dmarc), "dkim": bool(dkim)})
    return 0


def add_args(p):
    p.add_argument("domain")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_gws", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
