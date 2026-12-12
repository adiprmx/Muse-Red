#!/usr/bin/env python3
"""api-discovery-recon - find the spec, extract the surface, test what is open.

Probes the standard documentation paths, parses OpenAPI/Swagger when found, and
checks every extracted endpoint for missing authentication (no token vs token).
"""
import argparse
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

SPECS = ["swagger.json", "openapi.json", "api-docs", "v2/api-docs", "v3/api-docs",
         "swagger/v1/swagger.json", "api/swagger.json", "docs/openapi.json",
         ".well-known/openapi.json", "api/openapi.yaml", "openapi.yaml",
         "swagger-ui.html", "docs", "redoc", "graphql"]


def get(url, token=None, timeout=10):
    h = {"Accept": "application/json"}
    if token:
        h["Authorization"] = token if " " in token else f"Bearer {token}"
    return net.get(url, headers=h, timeout=timeout)


def parse_spec(doc, base):
    paths = {}
    for path, ops in (doc.get("paths") or {}).items():
        if isinstance(ops, dict):
            methods = [m.upper() for m in ops if m.lower() in
                       ("get", "post", "put", "patch", "delete")]
            paths[path] = methods
    servers = [s.get("url") for s in (doc.get("servers") or []) if s.get("url")]
    if doc.get("basePath"):
        servers.append(doc["basePath"])
    return paths, servers


def run(a):
    log.banner(f"api discovery {a.base}")
    base = a.base.rstrip("/")
    found_doc, spec_url = None, None

    for p in SPECS:
        r = get(f"{base}/{p}", timeout=a.timeout)
        ctype = r.h("content-type")
        if r.status == 200 and len(r.body) > 40:
            is_json = "json" in ctype or r.text.strip().startswith("{")
            log.ok(f"{r.status} {r.length}b  /{p}  {ctype[:40]}")
            if is_json and any(k in r.text for k in ("openapi", "swagger", "paths")):
                try:
                    found_doc = json.loads(r.text)
                    spec_url = f"{base}/{p}"
                except Exception:
                    pass
        elif r.status in (401, 403):
            log.info(f"{r.status}  /{p} (ada, butuh auth)")

    if not found_doc:
        log.warn("nol spec terbaca; lanjut dengan daftar endpoint manual")
        if a.endpoints:
            urls = log.read_list(a.endpoints)
            log.info(f"{len(urls)} endpoint dari file")
            for u in urls[: a.max]:
                full = u if u.startswith("http") else base + u
                r_anon = get(full, timeout=a.timeout)
                r_auth = get(full, a.token, timeout=a.timeout)
                if r_anon.status == 200 and r_auth.status == 200:
                    log.ok(f"TANPA AUTH  {full} {r_anon.length}b")
        return 0

    paths, servers = parse_spec(found_doc, base)
    log.ok(f"spec: {spec_url} | {len(paths)} path | servers={servers[:2]}")
    preview = list(paths.items())[: a.max]
    for path, methods in preview:
        log.raw(f"    {','.join(methods):<12} {path}")

    print()
    log.info("uji auth per endpoint (metode pertama)")
    open_api = []
    for path, methods in preview:
        if "GET" not in methods:
            continue
        url = base + path.replace("{id}", "1").replace("{uuid}", "1")
        r_anon = get(url, timeout=a.timeout)
        r_auth = get(url, a.token, timeout=a.timeout) if a.token else None
        if r_anon.status == 200:
            log.ok(f"TANPA AUTH  {url}  {r_anon.length}b")
            open_api.append(url)
        elif r_anon.status in (401, 403):
            log.info(f"auth ok    {url}")

    if a.out:
        log.save(os.path.dirname(a.out) or ".", os.path.basename(a.out),
                 json.dumps({"spec": spec_url, "paths": paths, "unauth": open_api},
                            indent=2))
        log.ok(f"-> {a.out}")
    if a.evidence and open_api:
        log.save(a.evidence, "api-open.txt", "\n".join(open_api))
    return 0


def add_args(p):
    p.add_argument("--base", required=True, help="https://api.target.tld")
    p.add_argument("--token", default="")
    p.add_argument("--endpoints", default="", help="file daftar endpoint")
    p.add_argument("--max", type=int, default=60)
    p.add_argument("--out", default="")
    p.add_argument("--timeout", type=float, default=12)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="api_discovery", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
