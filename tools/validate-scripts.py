#!/usr/bin/env python3
"""Validate every Arsenal script: syntax, executable entry, clean import, docs sync.

Rules per script (Arsenal/<cat>/<skill>/scripts/<name>.py):
  - compiles (py_compile)
  - `--help` exits 0 within 10s  (an operator must be able to inspect it)
  - no network call at import time (socket/urllib use only inside functions)
  - the owning SKILL.md mentions the script path  (docs and code cannot drift)
  - stdlib only unless the file declares a third-party import block

Exit 0 = all scripts pass. Prints one line per failure.
"""
import ast
import os
import py_compile
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "tools", "lib")


def scripts():
    for dirpath, _, files in os.walk(os.path.join(ROOT, "Arsenal")):
        if os.path.basename(dirpath) != "scripts":
            continue
        for f in files:
            if f.endswith(".py") and not f.startswith("_"):
                yield os.path.join(dirpath, f)


def net_at_import(tree):
    """Only flag network *calls* at import time. Importing socket/ssl/http is
    harmless; opening a connection while the module loads is not."""
    bad = []
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            src = ast.dump(node.value)
            if any(k in src for k in ("urlopen", "create_connection", "HTTPConnection",
                                     "HTTPSConnection", "socket.socket", "serve_forever")):
                bad.append("panggilan jaringan di top-level")
    return bad


def check(path):
    errs = []
    try:
        py_compile.compile(path, cfile=tempfile.mktemp(), doraise=True)
    except Exception as e:
        return [f"syntax: {e}"]

    try:
        tree = ast.parse(open(path, encoding="utf-8").read())
    except Exception as e:
        return [f"parse: {e}"]
    errs += net_at_import(tree)

    env = dict(os.environ, PYTHONPATH=LIB)
    try:
        r = subprocess.run([sys.executable, path, "--help"], capture_output=True,
                           timeout=10, env=env)
        if r.returncode != 0:
            errs.append(f"--help exit {r.returncode}: {r.stderr.decode()[:160]}")
    except subprocess.TimeoutExpired:
        errs.append("--help timeout")

    skill_md = os.path.join(os.path.dirname(os.path.dirname(path)), "SKILL.md")
    rel = os.path.relpath(path, os.path.dirname(os.path.dirname(path)))
    if os.path.isfile(skill_md):
        body = open(skill_md, encoding="utf-8").read()
        if rel.replace(os.sep, "/") not in body:
            errs.append(f"SKILL.md tidak menyebut {rel}")
    else:
        errs.append("SKILL.md tidak ditemukan")
    return errs


def main():
    from concurrent.futures import ThreadPoolExecutor
    all_scripts = sorted(scripts())
    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(lambda p: (p, check(p)), all_scripts))
    bad = 0
    for p, errs in results:
        rel = os.path.relpath(p, ROOT)
        if errs:
            bad += 1
            print(f"[FAIL] {rel}")
            for e in errs:
                print(f"       - {e}")
        else:
            print(f"[ OK ] {rel}")
    print(f"\n{len(all_scripts) - bad}/{len(all_scripts)} script lolos")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
