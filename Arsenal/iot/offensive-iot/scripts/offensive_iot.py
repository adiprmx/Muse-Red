#!/usr/bin/env python3
"""offensive-iot - surface map of a device on the LAN.

Scans the ports IoT devices actually expose, grabs banners and HTTP titles,
detects RTSP/MQTT/CoAP/UPnP, and checks the vendor default credential pairs once
each - one attempt, no lockout abuse.
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

PORTS = {23: "telnet", 80: "http", 443: "https", 554: "rtsp", 1883: "mqtt",
         8883: "mqtt-tls", 5000: "upnp/http", 8080: "http-alt", 8081: "http-alt",
         8554: "rtsp-alt", 9100: "jetdirect", 5353: "mdns", 10000: "webmin",
         37777: "dahua", 34567: "xmeye", 49152: "upnp"}

DEFAULTS = [("admin", "admin"), ("admin", "password"), ("admin", "12345"),
            ("root", "root"), ("root", "vizxv"), ("user", "user"),
            ("admin", ""), ("service", "service")]


def http_probe(host, port, tls, timeout):
    scheme = "https" if tls else "http"
    r = net.get(f"{scheme}://{host}:{port}/", timeout=timeout, follow=True)
    if not r.status:
        return {}
    title = re.search(r"<title>(.*?)</title>", r.text[:3000], re.I | re.S)
    server = r.h("server") or r.h("x-powered-by")
    return {"status": r.status, "title": title.group(1).strip()[:50] if title else "",
            "server": server[:40], "realm": r.h("www-authenticate")[:60]}


def run(a):
    log.banner(f"iot {a.host}")
    open_ports = []
    for port, name in PORTS.items():
        if net.tcp(a.host, port, timeout=min(a.timeout, 2.5)):
            open_ports.append((port, name))
    log.ok(f"{len(open_ports)} port terbuka")
    for port, name in open_ports:
        log.raw(f"  {port:<6} {name}")

    for port, name in open_ports:
        if "http" not in name:
            continue
        info = http_probe(a.host, port, port in (443, 8443), a.timeout)
        if info:
            log.ok(f"{port}: {info}")
            if info.get("realm"):
                log.raw(f"    auth realm: {info['realm']}  -> default creds layak dicek")

    if any(name == "telnet" for _, name in open_ports):
        log.warn("telnet terbuka -> kredensial plaintext, cek default sekali")

    if a.creds and open_ports:
        log.info("uji default sekali per pasangan (tanpa brute)")
        for user, pw in DEFAULTS[: a.max_creds]:
            for port, name in open_ports:
                if "http" not in name:
                    continue
                r = net.request(f"http://{a.host}:{port}/", "GET",
                                headers={"Authorization": "Basic " +
                                         __import__("base64").b64encode(
                                             f"{user}:{pw}".encode()).decode()},
                                timeout=a.timeout)
                if r.status == 200:
                    log.ok(f"DEFAULT BERHASIL {user}:{pw} di port {port}")
                    break

    log.info("setelah masuk: cari endpoint tanpa auth, command injection di "
             "diagnostic, dan update firmware tanpa signature")
    if a.evidence:
        log.evidence(a.evidence, "iot.jsonl",
                     {"host": a.host, "ports": [p for p, _ in open_ports]})
    return 0


def add_args(p):
    p.add_argument("--host", required=True)
    p.add_argument("--creds", action="store_true")
    p.add_argument("--max-creds", type=int, default=4)
    p.add_argument("--timeout", type=float, default=6)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_iot", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
