#!/usr/bin/env python3
"""telecom-5g-security - SBI surface and core exposure.

Probes the 5G service-based interfaces that answer over HTTP/2 (NRF discovery,
NSSF, AUSF) and checks whether they are reachable without OAuth, plus the GTP-U
and PFCP ports that should never face the internet.
"""
import argparse
import json
import os
import socket
import ssl
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

SBI = [
    ("/nnrf-disc/v1/nf-instances?target-nf-type=AMF&requester-nf-type=NRF", "NRF discovery"),
    ("/nnrf-nfm/v1/nf-instances", "NRF management"),
    ("/nnssf-nsselection/v1/network-slice-information?nf-type=AMF", "NSSF slice info"),
    ("/nausf-auth/v1/ue-authentications", "AUSF auth"),
    ("/nudm-sdm/v1/imsi-1/am-data", "UDM subscriber data"),
]

PORTS = {2152: "GTP-U (harus internal)", 8805: "PFCP (harus internal)",
         3868: "Diameter", 38412: "NGAP/SCTP", 2123: "GTP-C"}


def probe(url, timeout):
    r = net.get(url, timeout=timeout,
                headers={"Accept": "application/json", "User-Agent": "mred"})
    out = {"status": r.status, "len": r.length}
    if r.status == 401 or r.status == 403:
        out["auth"] = "wajib (baik)"
    elif r.status == 200:
        out["auth"] = "TANPA OAUTH"
        try:
            out["sample"] = json.dumps(json.loads(r.text))[:200]
        except Exception:
            out["sample"] = r.text[:160]
    return out


def run(a):
    log.banner(f"5g core {a.host}")
    base = f"https://{a.host}" if not a.http else f"http://{a.host}"
    for path, label in SBI:
        res = probe(base + path, a.timeout)
        (log.warn if res.get("auth") == "TANPA OAUTH" else log.info)(
            f"{label:<18} {res['status']} {res.get('auth', '')}")
        if res.get("sample"):
            log.raw("    " + res["sample"])

    print()
    log.ok("port yang harus tertutup dari luar")
    for port, name in PORTS.items():
        up = port in (38412,) and False
        if port == 38412:
            continue
        if a.scan and net.tcp(a.host, port, timeout=2.5):
            log.warn(f"{port} {name} TERBUKA — fragmentasi/DDoS antar operator mungkin")
        else:
            log.raw(f"  {port:<6} {name} (tertutup/ tidak dicek)")

    log.info("catatan: NGAP memakai SCTP (38412), bukan TCP — cek dengan "
             "nmap -sY atau ss -S")
    log.info("risiko utama: NRF tanpa OAuth -> pendaftaran NF palsu; "
             "GTP-U terbuka -> spoofing trafik pengguna")
    if a.evidence:
        log.evidence(a.evidence, "5g.jsonl", {"host": a.host})
    return 0


def add_args(p):
    p.add_argument("--host", required=True)
    p.add_argument("--http", action="store_true", help="pakai http, bukan https")
    p.add_argument("--scan", action="store_true")
    p.add_argument("--timeout", type=float, default=8)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="telecom_5g", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
