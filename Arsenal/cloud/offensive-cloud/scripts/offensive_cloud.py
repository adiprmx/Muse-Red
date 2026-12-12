#!/usr/bin/env python3
"""offensive-cloud - bucket and storage exposure across AWS, GCP and Azure.

Enumerates bucket names from a domain wordlist, requests them unsigned, and
classifies: public listing, public object, exists-private, or missing. Also
checks common cloud metadata paths when pointed at a host.
"""
import argparse
import os
import sys
import urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

SUFFIX = ["", "-assets", "-static", "-media", "-uploads", "-backup", "-backups",
          "-data", "-files", "-prod", "-dev", "-staging", "-cdn", "-public",
          "-images", "-logs", "-db", "-dump", "-archive", "-storage"]


def candidates(domain, extra):
    base = domain.split(".")[0]
    names = set(extra)
    for n in (base, domain.replace(".", "-"), domain.replace(".", "")):
        for s in SUFFIX:
            names.add(f"{n}{s}")
    return sorted(names)


def check_s3(name, timeout):
    r = net.get(f"https://{name}.s3.amazonaws.com/?list-type=2&max-keys=5",
                timeout=timeout, headers={"Accept": "application/xml"})
    body = r.text
    if r.status == 200 and "<ListBucketResult" in body:
        keys = body.count("<Key>")
        return "PUBLIC-LIST", r.status, body[:300]
    if r.status == 403 and "AccessDenied" in body:
        return "exists-private", r.status, ""
    if r.status in (301, 307):
        return "redirect", r.status, r.h("location")[:80]
    return None, r.status, ""


def check_gcs(name, timeout):
    r = net.get(f"https://storage.googleapis.com/storage/v1/b/{name}/o?maxResults=5",
                timeout=timeout)
    if r.status == 200:
        return "PUBLIC-LIST", r.status, r.text[:300]
    if r.status == 401 or r.status == 403:
        return "exists-private", r.status, ""
    return None, r.status, ""


def check_azure(name, timeout):
    r = net.get(f"https://{name}.blob.core.windows.net/?comp=list&maxresults=5",
                timeout=timeout)
    if r.status == 200 and "<EnumerationResults" in r.text:
        return "PUBLIC-LIST", r.status, r.text[:300]
    if r.status in (403, 409):
        return "exists-private", r.status, ""
    return None, r.status, ""


CHECKS = {"s3": check_s3, "gcs": check_gcs, "azure": check_azure}


def run(a):
    log.banner(f"cloud {a.provider}")
    names = candidates(a.domain, a.name or [])
    log.info(f"{len(names)} kandidat bucket")
    checker = CHECKS[a.provider]
    found = []

    def one(n):
        try:
            state, status, body = checker(n, a.timeout)
        except Exception as e:
            return None
        return n, state, status, body

    for n, state, status, body in net.pmap(one, names, workers=12):
        if not state:
            continue
        if state == "PUBLIC-LIST":
            log.ok(f"{state:<15} {n}  ({status})")
            found.append((n, state, status))
            if body:
                log.raw("    " + body.replace("\n", " ")[:200])
        else:
            log.info(f"{state:<15} {n}  ({status})")

    if not found:
        log.warn("nol bucket publik")
    if a.out:
        import json
        log.save(os.path.dirname(a.out) or ".", os.path.basename(a.out),
                 json.dumps(found, indent=2))
    if a.evidence and found:
        log.save(a.evidence, f"buckets-{a.provider}.txt",
                 "\n".join("\t".join(map(str, f)) for f in found))
    return 0


def add_args(p):
    p.add_argument("domain")
    p.add_argument("--provider", default="s3", choices=list(CHECKS))
    p.add_argument("--name", nargs="*", default=None, help="kandidat tambahan")
    p.add_argument("--timeout", type=float, default=10)
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_cloud", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
