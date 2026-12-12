#!/usr/bin/env python3
"""security-reporting - CVSS, report body, and the bounty submission gate.

Computes a CVSS 3.1 base score from a vector, builds the finding section that
reviewers actually accept, and checks a submission against a scope file before
you send it.
"""
import argparse
import json
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

AV = {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.2}
AC = {"L": 0.77, "H": 0.44}
PR_U = {"N": 0.85, "L": 0.62, "H": 0.27}
PR_C = {"N": 0.85, "L": 0.68, "H": 0.5}
UI = {"N": 0.85, "R": 0.62}
CIA = {"H": 0.56, "L": 0.22, "N": 0}


def cvss31(vector):
    v = dict(p.split(":") for p in vector.split("/") if ":" in p)
    scope = v.get("S", "U")
    pr = (PR_C if scope == "C" else PR_U)[v.get("PR", "N")]
    iss = 1 - ((1 - CIA[v.get("C", "N")]) * (1 - CIA[v.get("I", "N")]) *
               (1 - CIA[v.get("A", "N")]))
    if scope == "U":
        impact = 6.42 * iss
    else:
        impact = 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02) ** 15
    exploit = 8.22 * AV[v.get("AV", "N")] * AC[v.get("AC", "L")] * pr * UI[v.get("UI", "N")]
    if impact <= 0:
        return 0.0, "none"
    if scope == "U":
        score = min(impact + exploit, 10)
    else:
        score = min(1.08 * (impact + exploit), 10)
    # CVSS 3.1 memakai roundup, bukan pembulatan biasa
    score = math.ceil(round(score, 6) * 10) / 10
    sev = ("none" if score == 0 else "low" if score < 4 else "medium" if score < 7
           else "high" if score < 9 else "critical")
    return score, sev


def finding_block(a):
    return f"""## {a.title or 'Temuan'}

**Endpoint:** `{a.endpoint or '-'}`  
**Severity:** {a.severity} (CVSS {a.score})  
**Vector:** `{a.vector or '-'}`

### Ringkasan
{a.summary or 'Isi satu paragraf: apa, di mana, dampak.'}

### Reproduksi
```bash
{a.repro or 'curl ...'}
```

### Dampak
{a.impact or 'Data apa yang bisa dibaca/diubah, oleh siapa.'}

### Perbaikan
{a.fix or 'File/fungsi yang harus diubah, bukan saran umum.'}

### Bukti
- request.txt / response.txt / screenshot.png (lampiran)
"""


def scope_check(url, scope_file):
    import urllib.parse
    host = urllib.parse.urlparse(url if "//" in url else "https://" + url).hostname or ""
    if not scope_file or not os.path.isfile(scope_file):
        return None, host
    lines = [l.strip() for l in open(scope_file, encoding="utf-8", errors="ignore")
             if l.strip() and not l.startswith("#")]
    include = [l for l in lines if not l.startswith("!")]
    exclude = [l[1:] for l in lines if l.startswith("!")]

    def match(pattern):
        pattern = pattern.lstrip("*.")
        return host == pattern or host.endswith("." + pattern)

    if any(match(e) for e in exclude):
        return False, host
    return any(match(i) for i in include), host


def run(a):
    log.banner("security reporting")
    score, sev = (a.score, a.severity) if a.score is not None else (0, "medium")
    if a.vector:
        score, sev = cvss31(a.vector)
        log.ok(f"CVSS {score} ({sev}) dari {a.vector}")
    a.score, a.severity = score, sev

    if a.url:
        in_scope, host = scope_check(a.url, a.scope)
        if in_scope is None:
            log.info(f"{host}: nol scope file, cek manual")
        elif in_scope:
            log.ok(f"{host}: IN SCOPE")
        else:
            log.warn(f"{host}: DI LUAR SCOPE — jangan submit")

    block = finding_block(a)
    if a.out:
        open(a.out, "a").write(block)
        log.ok(f"laporan -> {a.out}")
    else:
        print(block)

    print()
    log.ok("gate sebelum submit")
    for line in ("bukti mentah request+response terlampir",
                 "PII diredact (1-2 record cukup)",
                 "severity mengutip kriteria program atau defer to assessment",
                 "langkah reproduksi bisa dijalankan orang lain",
                 "retest setelah patch"):
        log.raw("  [ ] " + line)

    if a.evidence:
        log.evidence(a.evidence, "report.jsonl",
                     {"title": a.title, "cvss": score, "severity": sev})
    return 0


def add_args(p):
    p.add_argument("--vector", default="", help="AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N")
    p.add_argument("--title", default="")
    p.add_argument("--endpoint", default="")
    p.add_argument("--summary", default="")
    p.add_argument("--repro", default="")
    p.add_argument("--impact", default="")
    p.add_argument("--fix", default="")
    p.add_argument("--score", type=float, default=None)
    p.add_argument("--severity", default="medium")
    p.add_argument("--url", default="")
    p.add_argument("--scope", default="")
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="security_reporting", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
