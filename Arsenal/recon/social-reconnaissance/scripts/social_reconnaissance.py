#!/usr/bin/env python3
"""social-reconnaissance - username and identity mapping.

Checks a handle across the platforms that answer without JavaScript, derives the
email patterns a company actually uses, and consolidates everything into one
identity record. All requests are plain GETs to public profile URLs.
"""
import argparse
import json
import os
import sys
import urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

PLATFORMS = {
    "github": "https://github.com/{u}",
    "gitlab": "https://gitlab.com/{u}",
    "x": "https://x.com/{u}",
    "instagram": "https://www.instagram.com/{u}/",
    "reddit": "https://www.reddit.com/user/{u}",
    "medium": "https://medium.com/@{u}",
    "devto": "https://dev.to/{u}",
    "hackerone": "https://hackerone.com/{u}",
    "keybase": "https://keybase.io/{u}",
    "telegram": "https://t.me/{u}",
    "pinterest": "https://www.pinterest.com/{u}/",
    "twitch": "https://www.twitch.tv/{u}",
    "soundcloud": "https://soundcloud.com/{u}",
    "behance": "https://www.behance.net/{u}",
    "dribbble": "https://dribbble.com/{u}",
    "npm": "https://www.npmjs.com/~{u}",
    "pypi": "https://pypi.org/user/{u}/",
    "dockerhub": "https://hub.docker.com/u/{u}",
}

GONE = ["not found", "doesn't exist", "404", "page not found", "couldn't find",
        "user not found", "no such user"]


def check(name, url, timeout):
    r = net.get(url, timeout=timeout, follow=True)
    if not r.status:
        return name, "error", r.error[:60]
    if r.status == 404:
        return name, "missing", ""
    body = r.text[:6000].lower()
    if any(g in body for g in GONE) and r.status != 200:
        return name, "missing", ""
    if r.status == 200 and len(body) > 400:
        return name, "FOUND", r.url
    return name, f"http-{r.status}", ""


def run(a):
    log.banner(f"social recon {a.username}")
    hits = []

    def one(item):
        name, tpl = item
        return check(name, tpl.format(u=urllib.parse.quote(a.username)), a.timeout)

    for name, state, extra in net.pmap(one, list(PLATFORMS.items()), workers=10):
        if state == "FOUND":
            log.ok(f"{name:<12} {extra}")
            hits.append({"platform": name, "url": extra})
        elif state not in ("missing",):
            log.info(f"{name:<12} {state}")

    emails = []
    if a.domain:
        base = a.username
        d = a.domain
        for pattern in (f"{base}@{d}", f"{base}.{a.last}@{d}" if a.last else None,
                        f"{a.first or base}@{d}", f"{a.first or base}.{a.last or base}@{d}",
                        f"{base[0]}{a.last or ''}@{d}"):
            if pattern:
                emails.append(pattern)
        log.info("pola email kandidat: " + ", ".join(emails))

    rec = {"username": a.username, "profiles": hits, "emails": emails}
    if a.out:
        log.save(os.path.dirname(a.out) or ".", os.path.basename(a.out),
                 json.dumps(rec, indent=2))
        log.ok(f"-> {a.out}")
    if a.evidence:
        log.evidence(a.evidence, "social.jsonl", {"username": a.username,
                                                  "found": len(hits)})
    log.ok(f"{len(hits)} profil ditemukan dari {len(PLATFORMS)} platform")
    return 0


def add_args(p):
    p.add_argument("username")
    p.add_argument("--domain", default="", help="domain perusahaan untuk pola email")
    p.add_argument("--first", default="")
    p.add_argument("--last", default="")
    p.add_argument("--out", default="")
    p.add_argument("--timeout", type=float, default=10)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="social_reconnaissance", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
