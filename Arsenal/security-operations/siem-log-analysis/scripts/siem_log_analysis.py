#!/usr/bin/env python3
"""siem-log-analysis - offline log triage that finds the signal.

Ingests syslog/JSON/access logs, aggregates by IP, user and status, then reports
the patterns an analyst looks for first: password spraying, single-IP brute
force, rare user agents, off-hours access and status-code spikes.
"""
import argparse
import collections
import json
import os
import re
import sys
from datetime import datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

IP = re.compile(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b")
STATUS = re.compile(r'"\s+(\d{3})\s+')
UA = re.compile(r'"([^"]*(?:Mozilla|curl|python|Go-http|sqlmap|nikto|nmap)[^"]*)"')
USER = re.compile(r"(?:user(?:name)?|login|email)=([A-Za-z0-9._%+\-@]{2,40})")


def parse(path):
    events = []
    for line in open(path, encoding="utf-8", errors="ignore"):
        line = line.strip()
        if not line:
            continue
        ev = {"raw": line[:400]}
        if line.startswith("{"):
            try:
                d = json.loads(line)
                ev.update({k: d.get(k) for k in ("ip", "src_ip", "user", "username",
                                                 "status", "path", "ua")})
                events.append(ev)
                continue
            except Exception:
                pass
        m = IP.search(line)
        if m:
            ev["ip"] = m.group(1)
        m = STATUS.search(line)
        if m:
            ev["status"] = int(m.group(1))
        m = USER.search(line)
        if m:
            ev["user"] = m.group(1)
        m = UA.search(line)
        if m:
            ev["ua"] = m.group(1)
        events.append(ev)
    return events


def hour_of(line):
    m = re.search(r"(\d{2}):(\d{2}):(\d{2})", line)
    return int(m.group(1)) if m else None


def run(a):
    log.banner(f"log analysis {os.path.basename(a.log)}")
    events = parse(a.log)
    log.info(f"{len(events)} event terbaca")
    if not events:
        return 1

    by_ip = collections.Counter(e.get("ip") for e in events if e.get("ip"))
    by_user = collections.Counter(e.get("user") for e in events if e.get("user"))
    by_status = collections.Counter(e.get("status") for e in events if e.get("status"))
    by_ua = collections.Counter(e.get("ua") for e in events if e.get("ua"))

    log.ok("IP teratas: " + ", ".join(f"{ip}({n})" for ip, n in by_ip.most_common(5)))
    log.ok("status: " + ", ".join(f"{s}({n})" for s, n in by_status.most_common(6)))

    findings = []
    fail = [e for e in events if e.get("status") in (401, 403)]
    if len(fail) > a.fail_threshold:
        per_ip = collections.Counter(e.get("ip") for e in fail)
        for ip, n in per_ip.most_common(5):
            if n >= a.fail_threshold:
                findings.append(("brute-force", f"{ip}: {n} kegagalan"))
    spray = collections.Counter(e.get("user") for e in fail)
    if len(spray) > 5 and len(fail) > 5:
        findings.append(("spraying", f"{len(spray)} user berbeda gagal login"))

    for ua, n in by_ua.items():
        if re.search(r"(?i)sqlmap|nikto|nmap|python|curl|Go-http", ua):
            findings.append(("scanner", f"{ua[:50]} ({n} request)"))

    night = [e for e in events if (hour_of(e["raw"]) or 12) in range(0, 6)]
    if len(night) > max(5, len(events) * 0.1):
        findings.append(("off-hours", f"{len(night)} event antara 00:00-06:00"))

    total_4xx = sum(n for s, n in by_status.items() if s and 400 <= s < 500)
    if total_4xx > len(events) * 0.4:
        findings.append(("error-spike", f"{total_4xx}/{len(events)} respons 4xx"))

    print()
    if findings:
        for kind, detail in findings:
            log.ok(f"{kind:<12} {detail}")
    else:
        log.warn("tidak ada pola menonjol di ambang yang dipakai")

    if a.evidence and findings:
        log.save(a.evidence, "log-findings.txt",
                 "\n".join(f"{k}\t{v}" for k, v in findings))
    return 0


def add_args(p):
    p.add_argument("log")
    p.add_argument("--fail-threshold", type=int, default=10)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="siem_log_analysis", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
