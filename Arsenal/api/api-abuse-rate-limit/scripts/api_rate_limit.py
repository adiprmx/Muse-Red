#!/usr/bin/env python3
"""api-abuse-rate-limit - map the limiter, then test its bypasses.

Sends a controlled burst, finds the threshold and window where the server starts
throttling, then checks whether the limiter trusts client headers
(X-Forwarded-For, X-Real-IP, X-Client-IP) or keys off something spoofable.
"""
import argparse
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

THROTTLE = (429, 503, 403, 420)


def burst(url, n, delay, header, timeout):
    codes = []
    started = time.time()
    for i in range(n):
        h = dict(header or {})
        r = net.get(url, headers=h, timeout=timeout)
        codes.append(r.status)
        if delay:
            time.sleep(delay)
    return codes, time.time() - started


def first_throttle(codes):
    for i, c in enumerate(codes):
        if c in THROTTLE:
            return i + 1
    return None


def run(a):
    log.banner("rate limit")
    limit_sigs = {}

    codes, elapsed = burst(a.url, a.n, a.delay, a.header_dict(), a.timeout)
    log.info(f"{len(codes)} request dalam {elapsed:.1f}s")
    log.ok("status: " + ", ".join(f"{c}({codes.count(c)})" for c in sorted(set(codes))))

    at = first_throttle(codes)
    if at:
        log.ok(f"throttle mulai di request ke-{at} -> limit ~{at - 1} per jendela")
        limit_sigs["threshold"] = at - 1
    else:
        log.warn("nol throttle; limiter mungkin per-akun bukan per-IP")

    for hname in ("X-Forwarded-For", "X-Real-IP", "X-Client-IP", "True-Client-IP",
                  "CF-Connecting-IP"):
        hdr = {hname: f"10.0.{i}.{i}" for i in (1,)}
        codes2, _ = burst(a.url, min(a.n, 15), 0, hdr, a.timeout)
        throttled = first_throttle(codes2) is not None
        if at and not throttled:
            log.ok(f"{hname} membypass limiter -> header dipercaya")
            limit_sigs["bypass"] = hname
        else:
            log.info(f"{hname}: tetap throttle ({codes2.count(429)} x 429)")

    if a.user_path:
        log.info("uji limiter per-akun")
        for i in range(3):
            codes3, _ = burst(a.url, min(a.n, 12), 0,
                              {"Authorization": f"Bearer test{i}"}, a.timeout)
            n429 = codes3.count(429)
            log.ok(f"token-{i}: {n429} x 429 dari {len(codes3)}")

    if a.reset_header:
        log.info("cek header reset (X-RateLimit-*)")
        r = net.get(a.url, headers=a.header_dict(), timeout=a.timeout)
        for k, v in r.headers.items():
            if "ratelimit" in k or "retry-after" in k:
                log.raw(f"    {k}: {v}")

    if a.evidence and limit_sigs:
        log.evidence(a.evidence, "ratelimit.jsonl",
                     {"url": a.url, "result": limit_sigs})
    return 0


def add_args(p):
    p.add_argument("--url", required=True)
    p.add_argument("-n", type=int, default=40)
    p.add_argument("--delay", type=float, default=0.0)
    p.add_argument("--header", nargs="*", default=None, help="Header: nilai")
    p.add_argument("--user-path", action="store_true")
    p.add_argument("--reset-header", action="store_true")
    p.add_argument("--timeout", type=float, default=10)
    p.add_argument("--evidence", default="")


def header_dict(self):
    out = {}
    for item in (self.header or []):
        if ":" in item:
            k, v = item.split(":", 1)
            out[k.strip()] = v.strip()
    return out


class _Args:
    header_dict = header_dict


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="api_rate_limit", description=__doc__)
    add_args(ap)
    a = ap.parse_args()
    a.header_dict = lambda: header_dict(a)
    sys.exit(run(a))
