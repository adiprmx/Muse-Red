#!/usr/bin/env python3
"""offensive-osint - passive collection without touching the target.

Sources: certificate transparency, Wayback CDX, RDAP/WHOIS, DNS TXT/MX, and a
derived identity graph (emails, usernames, subdomains). Everything here reads
third-party archives, so the target never sees the request.
"""
import argparse
import json
import os
import re
import sys
import urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

PATTERNS = {
    "email": r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}",
    "subdomain": r"([a-z0-9][a-z0-9\-]{1,61}\.)+[a-z0-9\-]+\.[a-z]{2,}",
    "username": r"@([A-Za-z0-9_]{3,30})",
    "bucket": r"([a-z0-9][a-z0-9.\-]{2,62})\.s3[.\-][a-z0-9\-]*amazonaws\.com",
    "aws_key": r"\b(AKIA|ASIA)[0-9A-Z]{16}\b",
    "google_key": r"\bAIza[0-9A-Za-z_\-]{35}\b",
    "jwt": r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b",
}


def crtsh(domain, timeout=30):
    names = set()
    r = net.get(f"https://crt.sh/?q=%25.{domain}&output=json", timeout=timeout)
    if r.status == 200:
        try:
            for row in json.loads(r.text):
                for n in str(row.get("name_value", "")).split("\n"):
                    n = n.strip().lower().lstrip("*.")
                    if n.endswith("." + domain) or n == domain:
                        names.add(n)
        except Exception:
            pass
    return names


def wayback(domain, limit=2000, timeout=40):
    urls = set()
    api = ("http://web.archive.org/cdx/search/cdx?url=*.{d}/*&output=json"
           "&fl=original&collapse=urlkey&limit={l}").format(d=domain, l=limit)
    r = net.get(api, timeout=timeout)
    if r.status == 200:
        try:
            rows = json.loads(r.text)
            for row in rows[1:]:
                urls.add(row[0])
        except Exception:
            pass
    return urls


def rdap(domain, timeout=20):
    r = net.get(f"https://rdap.org/domain/{domain}", timeout=timeout)
    if r.status != 200:
        return {}
    try:
        d = json.loads(r.text)
    except Exception:
        return {}
    out = {"handle": d.get("handle"), "status": d.get("status")}
    for ent in d.get("entities", []):
        roles = ent.get("roles", [])
        vcard = ent.get("vcardArray", [None, []])[1]
        for item in vcard:
            if item[0] == "fn":
                out.setdefault("org", item[3])
            if item[0] == "email":
                out.setdefault("emails", []).append(item[3])
        if roles:
            out.setdefault("roles", []).append(",".join(roles))
    return out


def harvest(text, domain):
    found = {}
    for kind, pat in PATTERNS.items():
        vals = set()
        for m in re.findall(pat, text, re.I):
            v = m if isinstance(m, str) else m[0]
            if kind == "subdomain" and domain and domain not in v:
                continue
            vals.add(v)
        if vals:
            found[kind] = sorted(vals)[:80]
    return found


def run(a):
    log.banner(f"osint {a.domain}")
    d = a.domain.lower()
    results = {}

    if not a.no_ct:
        subs = crtsh(d)
        log.ok(f"crt.sh: {len(subs)} hostname")
        results["hostnames"] = sorted(subs)[:300]

    if not a.no_wayback:
        urls = wayback(d, a.limit)
        log.ok(f"wayback: {len(urls)} URL unik")
        results["urls"] = sorted(urls)[: a.limit]
        blob = "\n".join(urls)
        results["harvest"] = harvest(blob, d)
        for kind, vals in results["harvest"].items():
            log.info(f"{kind}: {len(vals)} -> {', '.join(vals[:4])}")

    if not a.no_rdap:
        info = rdap(d)
        if info:
            log.ok(f"rdap: {info.get('org', info.get('handle', '?'))} status={info.get('status')}")
            results["rdap"] = info

    emails = set(results.get("harvest", {}).get("email", []))
    for pat in (f"security@{d}", f"admin@{d}", f"support@{d}", f"info@{d}",
                f"abuse@{d}", f"soc@{d}"):
        emails.add(pat)
    if emails:
        log.info(f"kandidat email: {len(emails)}")
        results["emails"] = sorted(emails)

    if a.out:
        log.save(os.path.dirname(a.out) or ".", os.path.basename(a.out),
                 json.dumps(results, indent=2)[:2_000_000])
        log.ok(f"-> {a.out}")
    if a.evidence:
        log.evidence(a.evidence, "osint.jsonl",
                     {"domain": d, "hostnames": len(results.get("hostnames", []))})
    return 0


def add_args(p):
    p.add_argument("domain")
    p.add_argument("--limit", type=int, default=2000)
    p.add_argument("--no-ct", action="store_true")
    p.add_argument("--no-wayback", action="store_true")
    p.add_argument("--no-rdap", action="store_true")
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_osint", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
