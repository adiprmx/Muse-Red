#!/usr/bin/env python3
"""redteam-opsec - verify the operator's own exposure before the operation.

Checks the egress IP against several services, confirms which DNS resolver your
traffic actually uses, looks for header leaks (UA, language, timezone), and
prints the pre-flight checklist. Run it from the box you plan to attack from.
"""
import argparse
import json
import os
import socket
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

IP_SERVICES = ["https://api.ipify.org?format=json", "https://ipinfo.io/json",
               "https://ifconfig.co/json"]
DNS_CHECKS = [("whoami.cloudflare", "162.159.36.1"), ("o-o.myaddr.l.google.com", "8.8.8.8")]


def egress(timeout):
    out = {}
    for url in IP_SERVICES:
        r = net.get(url, timeout=timeout)
        if r.status != 200:
            continue
        try:
            doc = json.loads(r.text)
        except Exception:
            out[url] = r.text[:40]
            continue
        out[url] = {k: doc.get(k) for k in ("ip", "city", "region", "country", "org",
                                            "asn", "timezone") if doc.get(k)}
        if out[url]:
            break
    return out


def header_leak(timeout):
    r = net.get("https://httpbin.org/headers", timeout=timeout)
    if r.status != 200:
        return {}
    try:
        return json.loads(r.text).get("headers", {})
    except Exception:
        return {}


def resolver():
    try:
        with open("/etc/resolv.conf", encoding="utf-8", errors="ignore") as f:
            servers = [l.split()[1] for l in f if l.startswith("nameserver")]
    except Exception:
        servers = []
    return servers


def run(a):
    log.banner("redteam opsec")
    ips = egress(a.timeout)
    for url, info in ips.items():
        log.ok(f"egress: {info}")
    if not ips:
        log.warn("nol layanan IP yang bisa dihubungi")

    servers = resolver()
    log.ok(f"resolver: {', '.join(servers) or 'tidak terbaca'}")
    if any(s.startswith(("192.168.", "10.", "172.")) for s in servers):
        log.warn("resolver lokal/ISP -> query DNS lo terlihat oleh ISP")

    headers = header_leak(a.timeout)
    if headers:
        interesting = {k: v for k, v in headers.items()
                       if k.lower() in ("user-agent", "accept-language", "referer", "via",
                                        "x-forwarded-for", "accept-encoding")}
        log.ok(f"header keluar: {json.dumps(interesting)[:200]}")
        ua = headers.get("User-Agent", "")
        if "python" in ua.lower() or "curl" in ua.lower():
            log.warn(f"UA alat, bukan browser: {ua[:60]} -> pakai curl_cffi impersonate")

    print()
    log.ok("checklist sebelum operasi")
    for line in (
        "egress bukan IP rumah/kantor",
        "satu operasi = satu domain + satu email + satu wallet",
        "tidak login akun pribadi dari box ini",
        "proxy residensial aktif untuk request yang menyentuh target",
        "clock tersinkron WIB (timeline bukti)",
        "folder evidence + tmux sudah jalan",
    ):
        log.raw("  [ ] " + line)

    if a.out:
        log.save(os.path.dirname(a.out) or ".", os.path.basename(a.out),
                 json.dumps({"egress": ips, "resolvers": servers,
                             "headers": headers}, indent=2))
        log.ok(f"-> {a.out}")
    if a.evidence:
        log.evidence(a.evidence, "opsec.jsonl", {"resolvers": servers})
    return 0


def add_args(p):
    p.add_argument("--out", default="")
    p.add_argument("--timeout", type=float, default=12)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="redteam_opsec", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
