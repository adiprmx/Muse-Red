#!/usr/bin/env python3
"""threat-modeling - STRIDE over a system description.

Give it the components and the data flows, and it produces the threat table with
the mitigation that actually applies to each cell. Designed for a session with
the engineers, not for a 60-page document nobody reads.
"""
import argparse
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

STRIDE = {
    "Spoofing": ("identitas", [
        ("login tanpa MFA", "wajib MFA untuk akses admin"),
        ("token tanpa binding", "ikat token ke device/IP, rotasi singkat"),
        ("service account shared", "satu identitas per service, no shared creds"),
    ]),
    "Tampering": ("integritas", [
        ("input tidak divalidasi", "validasi server-side + schema"),
        ("artifact tanpa signature", "tanda tangani build, verifikasi saat deploy"),
        ("DB writable dari app", "least privilege user DB"),
    ]),
    "Repudiation": ("audit", [
        ("aksi admin tanpa log", "audit log append-only + actor id"),
        ("log bisa dihapus app", "kirim log ke sistem terpisah"),
    ]),
    "Information disclosure": ("kerahasiaan", [
        ("secret di repo/env", "secret manager + rotasi"),
        ("PII di log", "redaksi otomatis"),
        ("bucket publik", "block public access + scan CI"),
    ]),
    "Denial of service": ("ketersediaan", [
        ("endpoint mahal tanpa limit", "rate limit + kuota per akun"),
        ("query tak terbatas", "pagination wajib + timeout"),
        ("resource shared tanpa isolasi", "kuota per tenant"),
    ]),
    "Elevation of privilege": ("otorisasi", [
        ("objek tanpa cek pemilik", "authorization per objek, uji 2 akun"),
        ("role dari input", "role hanya dari server"),
        ("admin panel terekspos", "jaringan terpisah + MFA"),
    ]),
}

COMPONENT_RISK = {
    "web": ["Spoofing", "Tampering", "Elevation of privilege", "Denial of service"],
    "api": ["Spoofing", "Tampering", "Elevation of privilege", "Information disclosure"],
    "db": ["Tampering", "Information disclosure", "Elevation of privilege"],
    "queue": ["Tampering", "Denial of service", "Repudiation"],
    "mobile": ["Spoofing", "Information disclosure", "Tampering"],
    "cloud": ["Information disclosure", "Elevation of privilege", "Repudiation"],
    "identity": ["Spoofing", "Elevation of privilege", "Repudiation"],
    "cicd": ["Tampering", "Elevation of privilege", "Information disclosure"],
}


def run(a):
    log.banner("threat modeling")
    comps = [c.strip().lower() for c in (a.components or []) if c.strip()]
    if not comps:
        comps = ["web", "api", "db", "identity"]
        log.info("komponen default: web, api, db, identity")

    model = {}
    for c in comps:
        kinds = COMPONENT_RISK.get(c)
        if not kinds:
            log.warn(f"komponen '{c}' tidak dikenal; pilihan: {', '.join(COMPONENT_RISK)}")
            continue
        model[c] = {k: STRIDE[k][1] for k in kinds}

    for comp, threats in model.items():
        log.ok(comp)
        for kind, items in threats.items():
            log.raw(f"  [{kind}]")
            for risk, fix in items:
                log.raw(f"    - {risk}  ->  {fix}")

    total = sum(len(v) for v in model.values())
    log.ok(f"{total} threat dari {len(model)} komponen")

    if a.out:
        lines = ["# Threat model", ""]
        for comp, threats in model.items():
            lines += [f"## {comp}", "", "| STRIDE | risiko | mitigasi |", "|---|---|---|"]
            for kind, items in threats.items():
                for risk, fix in items:
                    lines.append(f"| {kind} | {risk} | {fix} |")
            lines.append("")
        open(a.out, "w").write("\n".join(lines))
        log.ok(f"-> {a.out}")

    log.info("session: 45 menit, satu komponen per 10 menit, tiap mitigasi jadi "
             "tiket dengan owner")
    if a.evidence:
        log.save(a.evidence, "threat-model.json", json.dumps(model, indent=2))
    return 0


def add_args(p):
    p.add_argument("components", nargs="*", default=None)
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="threat_modeling", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
