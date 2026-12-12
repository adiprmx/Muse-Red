#!/usr/bin/env python3
"""code-audit-sast - rule-based source review.

Walks a repository and flags the sink patterns that actually lead to findings:
string-built SQL, shell=True with interpolation, unsafe deserialization, path
traversal, weak crypto, and hardcoded secrets. Rule-based, so it is fast and
explains itself; it is a starting point, not a replacement for reading the code.
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

RULES = [
    ("critical", "SQL via string concat",
     r"""(?i)(execute|query|raw)\s*\(\s*[f"'].*(SELECT|INSERT|UPDATE|DELETE).*(\+|%|\{|\.format)"""),
    ("critical", "shell=True dengan interpolasi",
     r"""(?i)subprocess\.(run|call|Popen)\([^)]*shell\s*=\s*True"""),
    ("critical", "deserialization tidak aman",
     r"""(?i)(pickle\.loads|yaml\.load\(|Marshal\.load|BinaryFormatter|readObject\s*\()"""),
    ("high", "path traversal dari input",
     r"""(?i)(open|send_file|readFile)\s*\([^)]*(request|params|args|input|user)"""),
    ("high", "command injection via os.system",
     r"""(?i)os\.(system|popen)\s*\("""),
    ("high", "eval user input",
     r"""(?i)\beval\s*\(\s*(request|input|params|args|\$)"""),
    ("high", "secret hardcoded",
     r"""(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*["'][A-Za-z0-9_\-]{12,}["']"""),
    ("medium", "kripto lemah",
     r"\b(?:MD5|SHA1|DES|RC4)\b|\bhashlib\.md5\b|\bcreateHash\(['\"](?:md5|sha1)"),
    ("medium", "verifikasi TLS dimatikan",
     r"""(?i)(verify\s*=\s*False|rejectUnauthorized\s*:\s*false|CERT_NONE)"""),
    ("medium", "random untuk token",
     r"""(?i)(Math\.random|random\.random).*(token|secret|password|otp)"""),
    ("low", "debug aktif",
     r"""(?i)(app\.run\(.*debug\s*=\s*True|DEBUG\s*=\s*True)"""),
]

EXTS = (".py", ".js", ".ts", ".jsx", ".tsx", ".php", ".rb", ".java", ".go", ".cs",
        ".kt", ".yaml", ".yml", ".env", ".conf", ".xml")
SKIP = ("node_modules", ".git", "venv", ".venv", "dist", "build", "__pycache__")


def scan(root, max_hits):
    hits = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            if not f.endswith(EXTS):
                continue
            p = os.path.join(dirpath, f)
            try:
                text = open(p, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            for sev, name, pat in RULES:
                for m in re.finditer(pat, text):
                    line = text[:m.start()].count("\n") + 1
                    snippet = text.splitlines()[line - 1].strip()[:160]
                    hits.append((sev, name, os.path.relpath(p, root), line, snippet))
                    if len(hits) >= max_hits:
                        return hits
    return hits


def run(a):
    log.banner(f"sast {a.root}")
    hits = scan(a.root, a.max_hits)
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    hits.sort(key=lambda h: (order.get(h[0], 9), h[2], h[3]))
    for sev, name, path, line, snippet in hits:
        log.ok(f"[{sev}] {name}")
        log.raw(f"       {path}:{line}  {snippet}")

    counts = {}
    for h in hits:
        counts[h[0]] = counts.get(h[0], 0) + 1
    print()
    log.ok(f"{len(hits)} temuan: " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    if not hits:
        log.warn("nol temuan (rule mungkin tidak cocok dengan stack repo ini)")

    if a.evidence:
        log.save(a.evidence, "sast.txt",
                 "\n".join("\t".join(map(str, h)) for h in hits))
    return 0


def add_args(p):
    p.add_argument("root", nargs="?", default=".")
    p.add_argument("--max-hits", type=int, default=120)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="code_audit_sast", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
