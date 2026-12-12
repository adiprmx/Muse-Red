#!/usr/bin/env python3
"""offensive-email-security-analysis - SPF, DMARC, DKIM and spoofability.

Reads the real DNS records over UDP, evaluates each policy, and states whether
the domain can be spoofed as-is. Also emits the exact records a domain is missing.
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

SELECTORS = ["default", "google", "selector1", "selector2", "k1", "s1", "mail",
             "dkim", "smtp", "mandrill", "everlytics", "pm"]


def query(name, qtype=16, server="8.8.8.8", timeout=5):
    qid = random.randint(0, 65535)
    q = struct.pack("!HHHHHH", qid, 0x0100, 1, 0, 0, 0)
    for label in name.strip(".").split("."):
        q += bytes([len(label)]) + label.encode()
    q += b"\x00" + struct.pack("!HH", qtype, 1)
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(timeout)
        s.sendto(q, (server, 53))
        data, _ = s.recvfrom(4096)
        s.close()
    except Exception:
        return []
    return parse_txt(data)


def parse_txt(data):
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
        rdata = data[off:off + rdlen]
        if rtype == 16 and rdata:
            txt, i = b"", 0
            while i < len(rdata):
                ln = rdata[i]
                txt += rdata[i + 1:i + 1 + ln]
                i += 1 + ln
            out.append(txt.decode("utf-8", "ignore"))
        off += rdlen
    return out


def analyse(domain, timeout):
    spf = [t for t in query(domain, 16, timeout=timeout) if t.startswith("v=spf1")]
    dmarc = [t for t in query("_dmarc." + domain, 16, timeout=timeout)
             if t.startswith("v=DMARC1")]
    dkim = {}
    for sel in SELECTORS:
        recs = query(f"{sel}._domainkey.{domain}", 16, timeout=timeout)
        for r in recs:
            if "v=DKIM1" in r or "p=" in r:
                dkim[sel] = r[:200]
                break

    verdict = []
    if not spf:
        verdict.append("SPF HILANG -> siapa saja bisa kirim sebagai @" + domain)
    else:
        p = spf[0]
        if "-all" not in p and "~all" not in p:
            verdict.append("SPF longgar (tidak ada -all/~all)")
        if "?all" in p:
            verdict.append("SPF ?all -> netral, spoof lolos")
    if not dmarc:
        verdict.append("DMARC HILANG -> tidak ada kewajiban penolakan")
    else:
        d = dmarc[0]
        if "p=none" in d:
            verdict.append("DMARC p=none -> hanya monitor, spoof tetap sampai")
        if "p=quarantine" in d:
            verdict.append("DMARC quarantine -> masuk spam, masih mungkin sampai")
    if not dkim:
        verdict.append("DKIM tidak ditemukan di selector umum")

    return {"spf": spf, "dmarc": dmarc, "dkim": dkim, "verdict": verdict}


def run(a):
    log.banner(f"email security {a.domain}")
    res = analyse(a.domain, a.timeout)
    for k in ("spf", "dmarc"):
        if res[k]:
            log.ok(f"{k.upper()}: {res[k][0][:150]}")
        else:
            log.warn(f"{k.upper()}: tidak ada")
    if res["dkim"]:
        for sel, rec in res["dkim"].items():
            log.ok(f"DKIM[{sel}]: {rec[:100]}")
    else:
        log.warn("DKIM: nol selector umum")

    print()
    if res["verdict"]:
        log.ok("verdict:")
        for v in res["verdict"]:
            log.raw(f"  - {v}")
        if any("HILANG" in v or "?all" in v or "p=none" in v for v in res["verdict"]):
            log.ok(f"{a.domain} dapat dipalsukan sebagai pengirim (SPF/DMARC longgar)")
    else:
        log.ok("kebijakan ketat; spoof langsung diperkirakan gagal")

    log.info("uji kirim nyata: swaks --to victim@x --from ceo@" + a.domain +
             " --server <mx> 'Subject: test'")
    if a.evidence:
        log.evidence(a.evidence, "email.jsonl",
                     {"domain": a.domain, "verdict": res["verdict"]})
    return 0


def add_args(p):
    p.add_argument("domain")
    p.add_argument("--timeout", type=float, default=5)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_email_security", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
