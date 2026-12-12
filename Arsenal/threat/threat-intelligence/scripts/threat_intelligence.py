#!/usr/bin/env python3
"""threat-intelligence - normalise, dedupe and score an IOC set offline.

Takes indicators from files or argv, classifies each one, drops the noise,
optionally resolves domains to confirm they exist, and emits STIX-like JSON plus
a priority list ordered by how actionable each indicator is.
"""
import argparse
import ipaddress
import json
import os
import re
import socket
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

DOMAIN = re.compile(r"^(?!-)[a-z0-9\-]{1,63}(?<!-)(\.(?!-)[a-z0-9\-]{1,63}(?<!-))+$", re.I)
HASH = re.compile(r"^[a-f0-9]{32,64}$", re.I)
URL = re.compile(r"^https?://", re.I)
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", re.I)


def classify(value):
    v = value.strip().strip(",")
    if not v:
        return None
    if HASH.match(v):
        length = len(v)
        return {"type": "hash", "algo": {32: "md5", 40: "sha1", 64: "sha256"}.get(length, "?")}
    if URL.match(v):
        return {"type": "url"}
    if EMAIL.match(v):
        return {"type": "email"}
    try:
        ip = ipaddress.ip_address(v)
        return {"type": "ipv6" if ip.version == 6 else "ipv4",
                "private": ip.is_private, "global": ip.is_global}
    except ValueError:
        pass
    if DOMAIN.match(v):
        return {"type": "domain"}
    return {"type": "unknown"}


def score(ind):
    base = {"hash": 5, "url": 4, "ipv4": 3, "domain": 3, "email": 2, "ipv6": 2,
            "unknown": 1}[ind["type"]]
    if ind["type"] in ("ipv4", "ipv6"):
        if ind.get("private"):
            base -= 1
        if ind.get("global"):
            base += 1
    if ind["type"] == "domain" and ind.get("resolves"):
        base += 1
    if ind["type"] == "unknown":
        base = 1
    return base


def stix_object(ind):
    kind = {"hash": "file", "domain": "domain-name", "ipv4": "ipv4-addr",
            "ipv6": "ipv6-addr", "url": "url", "email": "email-addr"}.get(ind["type"], "x-unknown")
    return {"type": kind, "value": ind["value"], "score": ind["score"],
            "notes": {k: v for k, v in ind.items() if k not in ("value", "type", "score")}}


def run(a):
    log.banner("threat intelligence")
    values = list(a.ioc or [])
    for path in (a.iocs or []):
        if os.path.isfile(path):
            values += [l.strip() for l in open(path, encoding="utf-8", errors="ignore")
                       if l.strip() and not l.startswith("#")]
    values = [v for v in values if v]
    if not values:
        log.err("nol IOC; pakai --ioc atau --iocs file")
        return 1

    seen, inds = set(), []
    for v in values:
        key = v.lower()
        if key in seen:
            continue
        seen.add(key)
        info = classify(v)
        if not info:
            continue
        info["value"] = v
        if info["type"] == "domain" and a.resolve:
            try:
                info["resolves"] = bool(socket.gethostbyname(v))
            except Exception:
                info["resolves"] = False
        info["score"] = score(info)
        inds.append(info)

    by_type = {}
    for i in inds:
        by_type.setdefault(i["type"], 0)
        by_type[i["type"]] += 1
    log.ok(f"{len(inds)} IOC unik: " + ", ".join(f"{k}={v}" for k, v in by_type.items()))

    inds.sort(key=lambda x: -x["score"])
    for i in inds[: a.show]:
        extra = ""
        if i.get("private"):
            extra = " (private)"
        if i.get("resolves") is False:
            extra = " (NXDOMAIN)"
        log.raw(f"  {i['score']}  {i['type']:<7} {i['value'][:70]}{extra}")

    if a.out:
        doc = {"spec_version": "2.1-lite", "objects": [stix_object(i) for i in inds]}
        log.save(os.path.dirname(a.out) or ".", os.path.basename(a.out),
                 json.dumps(doc, indent=2))
        log.ok(f"STIX -> {a.out}")

    if a.evidence:
        log.evidence(a.evidence, "ti.jsonl",
                     {"count": len(inds), "types": by_type})
    return 0


def add_args(p):
    p.add_argument("--ioc", nargs="*", default=None)
    p.add_argument("--iocs", nargs="*", default=None, help="file berisi IOC")
    p.add_argument("--resolve", action="store_true", help="cek domain resolve")
    p.add_argument("--show", type=int, default=25)
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="threat_intelligence", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
