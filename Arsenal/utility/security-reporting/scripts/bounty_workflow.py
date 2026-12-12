#!/usr/bin/env python3
"""bounty-workflow - discover, scope, track, and gate a bounty submission.

Three jobs: generate the dorks that find self-hosted programmes, pull the scope
out of a programme page into a file the rest of the repo can check against, and
keep a submission ledger with SLA status so nothing rots.
"""
import argparse
import csv
import os
import re
import sys
from datetime import datetime, timedelta

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

DORKS = [
    '"responsible disclosure" inurl:security',
    'inurl:/.well-known/security.txt',
    '"bug bounty" "we pay" -site:hackerone.com -site:bugcrowd.com',
    'site:*.tld "vulnerability disclosure policy"',
    'inurl:"/security/report" "vulnerability"',
    '"security.txt" "Contact:" "Expires:"',
    'intitle:"bug bounty" "scope" -hackerone -bugcrowd',
]

HOST_RE = re.compile(r"\b((?:[a-z0-9][a-z0-9\-]{0,61}\.)+[a-z]{2,24})\b")
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?\b")
EXCLUDE_HINT = re.compile(r"(?i)(out of scope|not in scope|exclude|tidak termasuk)")


def discover():
    log.ok("dork untuk program self-hosted")
    for d in DORKS:
        log.raw("  " + d)
    log.info("jalankan lewat search API milik lo (Brave/Google PSE), bukan browser manual")


def scope(url, timeout):
    r = net.get(url if "://" in url else "https://" + url, timeout=timeout)
    if not r.status:
        log.err(f"gagal fetch: {r.error}")
        return [], []
    text = r.text
    title = re.search(r"<title>(.*?)</title>", text, re.I | re.S)
    log.ok(f"halaman: {title.group(1).strip()[:80] if title else r.url}")

    hosts, ips, excludes = [], [], []
    for line in text.splitlines():
        low = line.lower()
        for m in HOST_RE.finditer(line):
            host = m.group(1).lower()
            if host.count(".") >= 1 and not host.endswith((".png", ".jpg", ".css", ".js")):
                (excludes if EXCLUDE_HINT.search(low) else hosts).append(host)
        for m in IP_RE.finditer(line):
            (excludes if EXCLUDE_HINT.search(low) else ips).append(m.group(0))
    hosts = sorted(set(hosts))[:60]
    ips = sorted(set(ips))[:30]
    excludes = sorted(set(excludes))[:30]
    log.ok(f"{len(hosts)} host, {len(ips)} CIDR, {len(excludes)} pengecualian")
    for h in hosts[:12]:
        log.raw("  + " + h)
    for e in excludes[:6]:
        log.raw("  - " + e)
    return hosts, excludes


def check(target, scope_file):
    hosts = [l.strip().lower().lstrip("*.") for l in open(scope_file, encoding="utf-8",
                                                          errors="ignore")
             if l.strip() and not l.startswith(("#", "!"))]
    excludes = [l.strip()[1:].lower().lstrip("*.") for l in
                open(scope_file, encoding="utf-8", errors="ignore")
                if l.strip().startswith("!")]
    host = re.sub(r"^https?://", "", target).split("/")[0].split(":")[0].lower()
    if any(host == e or host.endswith("." + e) for e in excludes):
        return False, f"{host} ada di daftar pengecualian"
    if any(host == h or host.endswith("." + h) for h in hosts):
        return True, f"{host} in scope"
    return False, f"{host} tidak cocok dengan scope"


def track(ledger, add=None):
    rows = []
    if os.path.isfile(ledger):
        rows = list(csv.DictReader(open(ledger, encoding="utf-8")))
    if add:
        title, url, sla = add
        rows.append({"title": title, "url": url, "submitted": datetime.now().date().isoformat(),
                     "sla_days": sla, "status": "submitted"})
        with open(ledger, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["title", "url", "submitted", "sla_days", "status"])
            w.writeheader()
            w.writerows(rows)
        log.ok(f"tersimpan: {ledger}")
    overdue = 0
    for r in rows:
        try:
            due = datetime.fromisoformat(r["submitted"]) + timedelta(days=int(r["sla_days"]))
            late = datetime.now() > due
        except Exception:
            late = False
        flag = "LEWAT SLA" if late and r.get("status") == "submitted" else r.get("status", "")
        if late and r.get("status") == "submitted":
            overdue += 1
        log.raw(f"  {r.get('title', '')[:40]:<40} {r.get('submitted', ''):<12} {flag}")
    if overdue:
        log.warn(f"{overdue} submission lewat SLA — kirim follow-up sopan")


def run(a):
    log.banner("bounty workflow")
    if a.discover or not any([a.scope, a.check, a.track]):
        discover()
    if a.scope:
        hosts, excludes = scope(a.url or a.scope, a.timeout)
        if a.out:
            with open(a.out, "w") as f:
                f.write("# in-scope\n")
                f.writelines(h + "\n" for h in hosts)
                f.write("\n# exclude\n")
                f.writelines("!" + e + "\n" for e in excludes)
            log.ok(f"scope -> {a.out}")
    if a.check:
        ok, why = check(a.check, a.scope_file or a.out or "")
        (log.ok if ok else log.warn)(why)
    if a.track:
        track(a.track, a.add)
    if a.evidence:
        log.evidence(a.evidence, "bounty.jsonl", {"scope": a.scope or a.url})
    return 0


def add_args(p):
    p.add_argument("--discover", action="store_true")
    p.add_argument("--scope", default="", help="URL halaman program")
    p.add_argument("--url", default="", help="alias --scope")
    p.add_argument("--out", default="", help="file scope yang ditulis")
    p.add_argument("--check", default="", help="host/URL untuk dicek terhadap scope")
    p.add_argument("--scope-file", default="")
    p.add_argument("--track", default="", help="CSV ledger")
    p.add_argument("--add", nargs=3, metavar=("TITLE", "URL", "SLA_DAYS"), default=None)
    p.add_argument("--timeout", type=float, default=20)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="bounty_workflow", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
