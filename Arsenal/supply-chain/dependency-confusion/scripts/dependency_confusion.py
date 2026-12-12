#!/usr/bin/env python3
"""dependency-confusion - supply-chain exposure in manifests and CI.

Reads package manifests, flags names that look internal, checks whether each name
is unclaimed or already public on npm/PyPI, generates typosquat candidates, and
audits GitHub Actions for unpinned refs.
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

SUSPECT = re.compile(r"(corp|internal|private|company|acme|backend|platform|core|shared|"
                     r"utils|sdk|auth|billing|infra|ops|data|service)", re.I)
MANIFESTS = {"package.json", "requirements.txt", "pyproject.toml", "go.mod",
             "Gemfile", "pom.xml", "build.gradle"}


def read_manifests(root):
    deps = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "venv", ".venv")]
        for f in files:
            if f not in MANIFESTS:
                continue
            p = os.path.join(dirpath, f)
            try:
                text = open(p, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            if f == "package.json":
                try:
                    data = json.loads(text)
                except Exception:
                    continue
                for sect in ("dependencies", "devDependencies", "peerDependencies"):
                    for name, ver in (data.get(sect) or {}).items():
                        deps.append((p, "npm", name, ver))
            elif f in ("requirements.txt",):
                for line in text.splitlines():
                    line = line.strip()
                    if line and not line.startswith("#"):
                        m = re.match(r"([A-Za-z0-9_.\-]+)\s*([=<>!~].*)?", line)
                        if m:
                            deps.append((p, "pypi", m.group(1), m.group(2) or ""))
            elif f == "go.mod":
                for m in re.finditer(r"^\s+([\w.\-]+\.[\w.\-]+/[\w.\-/]+)\s+(v[\w.\-]+)",
                                     text, re.M):
                    deps.append((p, "go", m.group(1), m.group(2)))
    return deps


def npm_status(name, timeout):
    if name.startswith("@"):
        url = "https://registry.npmjs.org/" + name.replace("/", "%2f")
    else:
        url = "https://registry.npmjs.org/" + name
    r = net.get(url, timeout=timeout)
    return r.status


def pypi_status(name, timeout):
    r = net.get(f"https://pypi.org/pypi/{name}/json", timeout=timeout)
    return r.status


REGISTRY = {"npm": npm_status, "pypi": pypi_status}


def typosquats(name):
    out = set()
    if "-" in name:
        out.add(name.replace("-", ""))
    else:
        for i in range(1, len(name)):
            out.add(name[:i] + "-" + name[i:])
    for i in range(len(name) - 1):
        out.add(name[:i] + name[i + 1] + name[i] + name[i + 2:])
    for i in range(len(name)):
        out.add(name[:i] + name[i + 1:])
    for c in "aeiouls":
        out.add(name.replace("o", c, 1))
    return sorted(out - {name})[:12]


def ci_audit(root):
    issues = []
    wf = os.path.join(root, ".github", "workflows")
    if not os.path.isdir(wf):
        return issues
    for f in os.listdir(wf):
        p = os.path.join(wf, f)
        text = open(p, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r"uses:\s*([\w.\-/]+)@([\w.\-]+)", text):
            ref = m.group(2)
            if not re.fullmatch(r"[0-9a-f]{40}", ref):
                issues.append((f, m.group(1), ref))
        if "pull_request_target" in text:
            issues.append((f, "pull_request_target", "risiko RCE dari fork"))
        if re.search(r"secrets\.\w+", text) and "permissions:" not in text:
            issues.append((f, "tanpa permissions block", "token berlebih"))
    return issues


def run(a):
    log.banner(f"dependency confusion {a.root}")
    deps = read_manifests(a.root)
    log.info(f"{len(deps)} dependency dari manifest")

    suspects = [d for d in deps if SUSPECT.search(d[2].lower())]
    log.info(f"{len(suspects)} kandidat internal")
    hits = []
    for path, kind, name, ver in suspects[: a.max]:
        checker = REGISTRY.get(kind)
        if not checker:
            continue
        status = checker(name, a.timeout)
        if status == 404:
            log.ok(f"UNCLAIMED {kind}:{name} (dipakai di {os.path.basename(path)}) "
                   f"-> klaim nama ini = eksekusi di CI korban")
            hits.append((kind, name, "unclaimed", os.path.basename(path)))
        elif status == 200:
            log.info(f"publik    {kind}:{name}")
        else:
            log.info(f"{status}       {kind}:{name}")

    if a.squat:
        for path, kind, name, ver in deps[:20]:
            q = typosquats(name.split("/")[-1])
            log.info(f"{name}: {', '.join(q[:6])}")

    issues = ci_audit(a.root)
    if issues:
        print()
        log.ok(f"{len(issues)} masalah CI")
        for f, what, why in issues:
            log.raw(f"  {f}: {what} -> {why}")

    if not hits and not issues:
        log.warn("nol indikasi")
    if a.evidence and hits:
        log.save(a.evidence, "deps.txt",
                 "\n".join("\t".join(h) for h in hits))
    return 0


def add_args(p):
    p.add_argument("root", nargs="?", default=".")
    p.add_argument("--max", type=int, default=25)
    p.add_argument("--squat", action="store_true", help="generate typosquat kandidat")
    p.add_argument("--timeout", type=float, default=10)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="dependency_confusion", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
