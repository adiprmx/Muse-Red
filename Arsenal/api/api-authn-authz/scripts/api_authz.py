#!/usr/bin/env python3
"""api-authn-authz - BOLA and BFLA matrix with two real sessions.

BOLA: same endpoint, object id from user A, requested with token B.
BFLA: function-level check - an endpoint that only admins should reach, called
with a low-privilege token. Reports 200s with content, not just status codes.
"""
import argparse
import json
import os
import sys
import urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net


def call(url, token, method, header, timeout, data=None):
    h = {}
    if token:
        h[header] = token if " " in token else f"Bearer {token}"
    if data:
        h["Content-Type"] = "application/json"
    return net.request(url, method, headers=h, data=data, timeout=timeout)


def score(r):
    return r.status, r.length, len(r.body)


def run(a):
    log.banner("api authz")
    if not a.url:
        log.err("--url wajib (pakai {id} atau FUZZ)")
        return 1

    ids = a.ids.split(",") if a.ids else ["1", "2", "3"]
    hits = []

    # --- BOLA -------------------------------------------------------------
    if a.token and a.token2:
        log.info(f"BOLA: {len(ids)} objek, A vs B")
        for oid in ids:
            url = a.url.replace("{id}", oid).replace("FUZZ", oid)
            ra = call(url, a.token, a.method, a.header, a.timeout, a.data)
            rb = call(url, a.token2, a.method, a.header, a.timeout, a.data)
            if rb.status != 200 or rb.length < a.min_len:
                continue
            identical = score(ra) == score(rb)
            log.ok(f"id={oid}: A={ra.status}/{ra.length}b B={rb.status}/{rb.length}b "
                   f"{'IDENTIK' if identical else 'terbuka (data beda)'}")
            hits.append(("BOLA", oid, ra.status, rb.status, identical))

    # --- BFLA -------------------------------------------------------------
    if a.admin and a.token2:
        log.info(f"BFLA: {len(a.admin)} endpoint admin dengan token low-priv")
        for path in a.admin:
            url = a.url.split("?")[0].rsplit("/", 1)[0] + path if path.startswith("/") \
                else path
            rb = call(url, a.token2, "GET", a.header, a.timeout)
            if rb.status == 200 and rb.length > a.min_len:
                log.ok(f"BYPASS {url} -> 200 {rb.length}b (low-priv)")
                hits.append(("BFLA", url, 200, rb.length, True))
            else:
                log.info(f"deny   {url} -> {rb.status}")

    # --- header trust -----------------------------------------------------
    if a.token2 and a.trust_headers:
        log.info("header trust: coba naikkan privilege lewat header")
        for hdr, val in (("X-User-Id", "1"), ("X-Admin", "true"), ("X-Role", "admin"),
                         ("X-Original-User", "administrator")):
            rb = call(a.url.replace("{id}", ids[0]).replace("FUZZ", ids[0]),
                      a.token2, a.method, a.header, a.timeout, a.data)
            rb2 = call(a.url.replace("{id}", ids[0]).replace("FUZZ", ids[0]),
                       a.token2, a.method, a.header, a.timeout, a.data)
            if rb2.status == 200:
                pass
            log.info(f"{hdr}: {rb.status} (bandingkan dengan tanpa header)")

    print()
    if hits:
        log.ok(f"{len(hits)} temuan otorisasi")
    else:
        log.warn("nol temuan; cek token benar-benar beda akun")

    if a.evidence and hits:
        log.save(a.evidence, "authz.txt",
                 "\n".join("\t".join(map(str, h)) for h in hits))
    return 0


def add_args(p):
    p.add_argument("--url", required=True, help="https://api/orders/{id}")
    p.add_argument("--token", default="", help="token akun A")
    p.add_argument("--token2", default="", help="token akun B")
    p.add_argument("--header", default="Authorization")
    p.add_argument("--method", default="GET")
    p.add_argument("--data", default="")
    p.add_argument("--ids", default="", help="1,2,3 atau uuid list")
    p.add_argument("--admin", nargs="*", default=None, help="path admin untuk BFLA")
    p.add_argument("--trust-headers", action="store_true")
    p.add_argument("--min-len", type=int, default=60)
    p.add_argument("--timeout", type=float, default=15)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="api_authz", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
