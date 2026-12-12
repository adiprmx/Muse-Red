#!/usr/bin/env python3
"""offensive-initial-access - find the door before picking the lock.

Probes the exposures that give first access in real engagements: VPN portals,
OWA/Exchange, Citrix, RDWeb, RDP, SSH, Jenkins/GitLab, and default-credential
pages. Ranks what answers so the plan matches the surface.
"""
import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

HTTP_PROBES = [
    ("/owa/", "Exchange OWA"),
    ("/ecp/", "Exchange ECP"),
    ("/autodiscover/autodiscover.xml", "Autodiscover"),
    ("/vpn/", "VPN portal"),
    ("/remote/login", "Fortinet SSL-VPN"),
    ("/dana-na/auth/url_default/welcome.cgi", "Pulse Secure"),
    ("/cgi-bin/", "Cisco ASA"),
    ("/+CSCOE+/logon.html", "ASA WebVPN"),
    ("/RDWeb/", "RDWeb"),
    ("/Citrix/StoreWeb/", "Citrix StoreFront"),
    ("/vpn/index.html", "Citrix Gateway"),
    ("/login", "generic login"),
    ("/jenkins/", "Jenkins"),
    ("/gitlab/", "GitLab"),
    ("/admin", "admin panel"),
    ("/phpmyadmin/", "phpMyAdmin"),
]

PORT_HINTS = {22: "SSH", 3389: "RDP", 443: "HTTPS", 80: "HTTP", 8443: "HTTPS-alt",
              10443: "SSL-VPN", 4443: "SSL-VPN-alt", 8080: "HTTP-alt", 5985: "WinRM"}


def probe_http(host, timeout):
    found = []
    for path, label in HTTP_PROBES:
        for scheme in ("https", "http"):
            r = net.get(f"{scheme}://{host}{path}", timeout=timeout)
            if r.status and r.status < 500 and (r.length > 0 or r.status in (401, 403)):
                title = ""
                import re
                m = re.search(r"<title>(.*?)</title>", r.text[:2000], re.I | re.S)
                if m:
                    title = m.group(1).strip()[:40]
                found.append((f"{scheme}://{host}{path}", label, r.status, title))
                break
    return found


def probe_ports(host, timeout):
    hits = []
    for port, name in PORT_HINTS.items():
        if net.tcp(host, port, timeout=min(timeout, 3)):
            hits.append((port, name))
    return hits


def run(a):
    log.banner(f"initial access {a.target}")
    hosts = [a.target]
    if a.hosts and os.path.isfile(a.hosts):
        hosts = log.read_list(a.hosts)

    for host in hosts[:10]:
        log.info(f"-- {host}")
        ports = probe_ports(host, a.timeout)
        if ports:
            log.ok("port: " + ", ".join(f"{p}/{n}" for p, n in ports))
        http = probe_http(host, a.timeout)
        for url, label, status, title in http[:8]:
            log.ok(f"{status} {label:<18} {url} {title}")
        if not ports and not http:
            log.info("  tidak ada yang menjawab")

    print()
    log.ok("jalur per temuan")
    notes = {
        "Exchange OWA": "password spray terkontrol, atau ProxyShell/ProxyNotShell kalau unpatched",
        "VPN portal": "cek MFA, credential stuffing, CVE appliance (Fortinet/Ivanti/Pulse)",
        "RDWeb": "spray domain user, lalu RDP bila NLA lemah",
        "Citrix": "CitrixBleed class, atau spray StoreFront",
        "Jenkins": "script console tanpa auth = RCE langsung",
        "WinRM": "butuh kredensial; jalur lateral setelah foothold",
        "RDP": "NLA + spray; cek BlueKeep hanya untuk host sangat lama",
    }
    for label in notes:
        log.raw(f"  {label:<18} {notes[label]}")

    if a.evidence:
        log.evidence(a.evidence, "initial-access.jsonl", {"target": a.target})
    return 0


def add_args(p):
    p.add_argument("--target", required=True)
    p.add_argument("--hosts", default="", help="file host tambahan")
    p.add_argument("--timeout", type=float, default=8)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_initial_access", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
