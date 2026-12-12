#!/usr/bin/env python3
"""offensive-business-logic - value tampering engine.

Sends the same request with mutated values that break assumptions: negative and
zero amounts, float tricks, type juggling, currency swap, quantity overflow and
step skipping. Reports any variant whose response differs from the honest one.
"""
import argparse
import json
import os
import sys
import urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

MUTATIONS = {
    "zero": "0",
    "negative": "-1",
    "float-tiny": "0.0000001",
    "float-round": "0.49",
    "big": "999999999",
    "overflow": "9223372036854775807",
    "sci": "1e-9",
    "type-bool": "true",
    "type-null": "null",
    "type-array": "[]",
    "currency": "XXX",
    "comma": "1,5",
    "space": " 1 ",
    "unicode-zero": "٠",
}


def build(url, field, value, method, data):
    if method == "GET" or "?" in url:
        base, qs = url.split("?", 1) if "?" in url else (url, "")
        params = dict(urllib.parse.parse_qsl(qs))
        params[field] = value
        return base + "?" + urllib.parse.urlencode(params), None

    try:
        body = json.loads(data)
    except Exception:
        body = dict(urllib.parse.parse_qsl(data))
    if isinstance(body, dict):
        body[field] = value
    return url, json.dumps(body)


def run(a):
    log.banner("business logic")
    if not a.field:
        log.info("field yang biasa dimanipulasi: price, amount, qty, total, discount, "
                 "currency, quantity, credits, role, plan")
        return 0

    base_url, base_body = build(a.url, a.field, a.value or "1", a.method, a.data)
    baseline = net.request(base_url, a.method, data=base_body, timeout=a.timeout,
                           headers={"Content-Type": "application/json"})
    log.info(f"baseline {baseline.status} {baseline.length}b")
    if not baseline.status:
        log.err(baseline.error or "no response")
        return 1

    hits = []
    for name, val in MUTATIONS.items():
        url, body = build(a.url, a.field, val, a.method, a.data)
        r = net.request(url, a.method, data=body, timeout=a.timeout,
                        headers={"Content-Type": "application/json"})
        accepted = r.status in (200, 201, 202) and not any(
            w in r.text.lower() for w in ("invalid", "error", "must be", "not allowed",
                                          "denied", "rejected"))
        delta = abs(r.length - baseline.length)
        if accepted and (delta > 20 or "success" in r.text.lower()):
            log.ok(f"{name:<14} value={val:<22} {r.status} {r.length}b accepted")
            hits.append((name, val, r.status, r.length))
        elif accepted:
            log.info(f"{name:<14} {r.status} diterima tanpa perubahan berarti")

    if a.coupon:
        log.info("uji penumpukan kupon")
        for n in (2, 3):
            try:
                obj = json.loads(body)
                obj["coupon"] = [a.coupon] * n
                r = net.post(a.url, data=json.dumps(obj), timeout=a.timeout,
                             headers={"Content-Type": "application/json"})
                log.ok(f"{n}x kupon: {r.status} {r.length}b")
            except Exception as e:
                log.warn(f"kupon gagal: {e}")

    if hits:
        log.ok(f"{len(hits)} nilai diterima -- verifikasi apakah state benar-benar berubah")
    else:
        log.warn("server menolak semua mutasi")
    if a.evidence and hits:
        log.save(a.evidence, "logic.txt",
                 "\n".join("\t".join(map(str, h)) for h in hits))
    return 0


def add_args(p):
    p.add_argument("--url", required=True)
    p.add_argument("--field", required=True)
    p.add_argument("--value", default="1")
    p.add_argument("--method", default="POST")
    p.add_argument("--data", default="{}")
    p.add_argument("--coupon", default="")
    p.add_argument("--timeout", type=float, default=15)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_business_logic", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
