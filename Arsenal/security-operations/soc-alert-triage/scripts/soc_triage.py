#!/usr/bin/env python3
"""soc-alert-triage - turn a raw alert into a decision.

Reads an alert (JSON or key=value text), extracts the fields that matter, applies
the triage heuristics a level-1 analyst uses, and writes the ticket: verdict,
reason, and the next three actions. Built to be fast, not to replace judgement.
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

FP_PATTERNS = [
    (r"(?i)svchost(\.exe)?.*-k\s+network", "svchost normal"),
    (r"(?i)defender|msmpeng|wazuh|osquery", "proses keamanan sendiri"),
    (r"(?i)\\windows\\system32\\(?:rundll32|dllhost)\.exe$", "lokasi sistem"),
    (r"(?i)onedrive|dropbox.*sync", "sinkronisasi file sah"),
]

HIGH_RISK = [
    (r"(?i)powershell.*-(enc|encodedcommand)", "encoded PowerShell"),
    (r"(?i)lsass|procdump|comsvcs.*minidump", "credential dumping"),
    (r"(?i)vssadmin.*delete|bcdedit.*recovery", "shadow copy dihapus"),
    (r"(?i)certutil.*-urlcache|bitsadmin", "download LOLBin"),
    (r"(?i)mimikatz|rubeus|sharp", "tooling ofensif"),
    (r"(?i)whoami|net\s+user|nltest", "discovery"),
]


def parse(text):
    text = text.strip()
    if text.startswith("{"):
        try:
            return json.loads(text)
        except Exception:
            pass
    out = {}
    for m in re.finditer(r"(\w+)\s*[=:]\s*(\"[^\"]*\"|\S+)", text):
        out[m.group(1).lower()] = m.group(2).strip('"')
    return out


def flatten(d):
    parts = []

    def walk(obj):
        if isinstance(obj, dict):
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)
        elif obj is not None:
            parts.append(str(obj))
    walk(d)
    return " | ".join(parts)


def triage(alert):
    blob = flatten(alert)
    score, reasons = 0, []

    for pat, why in HIGH_RISK:
        if re.search(pat, blob):
            score += 3
            reasons.append(f"high-risk: {why}")

    for pat, why in FP_PATTERNS:
        if re.search(pat, blob):
            score -= 2
            reasons.append(f"mungkin FP: {why}")

    sev = str(alert.get("severity", alert.get("level", ""))).lower()
    if sev in ("critical", "high"):
        score += 2
        reasons.append(f"severity alert = {sev}")
    if alert.get("user") and re.search(r"(?i)admin|svc|system", str(alert.get("user"))):
        score += 1
        reasons.append("akun privileged")
    if alert.get("dest_is_dc"):
        score += 2
        reasons.append("tujuan domain controller")

    verdict = "TRUE POSITIVE" if score >= 3 else "PERLU INVESTIGASI" if score >= 0 \
        else "KEMUNGKINAN FP"
    return score, verdict, reasons


def run(a):
    log.banner("alert triage")
    raw = a.alert
    if os.path.isfile(raw):
        raw = open(raw, encoding="utf-8", errors="ignore").read()
    alert = parse(raw)
    if not alert:
        log.err("alert tidak terbaca")
        return 1
    log.ok(f"{len(alert)} field")

    score, verdict, reasons = triage(alert)
    log.ok(f"skor {score} -> {verdict}")
    for r in reasons:
        log.raw("  - " + r)

    print()
    log.ok("langkah berikutnya")
    for line in ("verifikasi proses induk dan command line lengkap",
                 "cek host yang sama untuk 24 jam terakhir",
                 "cari indikator sama di host lain (hash, IP, user)",
                 "kalau TP: isolasi host, reset kredensial, simpan memori"):
        log.raw("  [ ] " + line)

    if a.out:
        lines = [f"# Triage — {alert.get('rule', alert.get('title', 'alert'))}", "",
                 f"**Skor:** {score}  ", f"**Verdict:** {verdict}", "",
                 "## Alasan"] + [f"- {r}" for r in reasons]
        open(a.out, "w").write("\n".join(lines))
        log.ok(f"ticket -> {a.out}")
    if a.evidence:
        log.evidence(a.evidence, "triage.jsonl", {"score": score, "verdict": verdict})
    return 0


def add_args(p):
    p.add_argument("alert", help="JSON, file, atau 'key=value key=value'")
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="soc_triage", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
