#!/usr/bin/env python3
"""offensive-idor - object authorization tester with two real sessions.

Compares what token B can reach that belongs to token A, over a numeric range or
a value list, and reports only responses that actually differ from B's own
baseline. Detects read, write and enumeration exposure.
"""
import argparse
import json
import os
import sys
import urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net


def req(url, token, method, header, data, timeout):
    h = {}
    if token and header:
        h[header] = token if " " in token else f"Bearer {token}"
    if data:
        h.setdefault("Content-Type", "application/json")
    return net.request(url, method, headers=h, data=data, timeout=timeout)


def body_sig(r):
    t = r.text
    return (r.status, len(t), hash(t.strip()) if len(t) < 4000 else len(t))


def run(a):
    log.banner("idor")
    if not a.url or not a.token:
        log.err("butuh --url dengan FUZZ dan --token A (dan --token2 B)")
        return 1

    values = []
    if a.range:
        lo, hi = a.range.split("-")
        values = [str(i) for i in range(int(lo), int(hi) + 1)]
    elif a.values:
        values = a.values.split(",")
    else:
        values = [str(i) for i in range(1, 21)]

    # baseline milik B pada objek yang jelas bukan miliknya
    own = {}
    for v in values[:3]:
        r = req(a.url.replace("FUZZ", v), a.token2, a.method, a.header, a.data, a.timeout)
        own[v] = body_sig(r)
    log.info(f"baseline B: {list(own.values())}")

    hits = []
    for v in values:
        url = a.url.replace("FUZZ", v)
        ra = req(url, a.token, a.method, a.header, a.data, a.timeout)
        rb = req(url, a.token2, a.method, a.header, a.data, a.timeout)
        if rb.status in (401, 403):
            continue
        if rb.status != 200:
            continue
        same_as_a = body_sig(ra) == body_sig(rb) and ra.length > a.min_len
        differs = body_sig(rb) != own.get(v, (None, 0, 0))[:3]
        if same_as_a or (differs and rb.length > a.min_len):
            hits.append((v, ra.status, rb.status, rb.length,
                         "identik dengan A" if same_as_a else "beda dari baseline B"))
            log.ok(f"id={v} A={ra.status}/{ra.length}b B={rb.status}/{rb.length}b "
                   f"{'IDENTIK' if same_as_a else 'bocor'}")
            if len(hits) >= a.max_hits:
                break

    if not hits:
        log.warn("nol objek lintas akun; coba range lain atau endpoint lain")
    else:
        log.ok(f"{len(hits)} objek dapat diakses lintas akun")
        log.info("cukup 1-2 record untuk bukti; jangan enumerasi seluruh dataset")

    if a.evidence and hits:
        log.save(a.evidence, "idor.txt",
                 "\n".join("\t".join(map(str, h)) for h in hits))
        log.evidence(a.evidence, "idor.jsonl", {"url": a.url, "hits": len(hits)})
    return 0


def add_args(p):
    p.add_argument("--url", required=True, help="https://t/api/orders/FUZZ")
    p.add_argument("--token", required=True)
    p.add_argument("--token2", required=True)
    p.add_argument("--header", default="Authorization")
    p.add_argument("--method", default="GET")
    p.add_argument("--data", default="")
    p.add_argument("--range", default="", help="1-100")
    p.add_argument("--values", default="", help="uuid1,uuid2")
    p.add_argument("--min-len", type=int, default=40)
    p.add_argument("--max-hits", type=int, default=5)
    p.add_argument("--timeout", type=float, default=15)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_idor", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
