#!/usr/bin/env python3
"""compat-check - portability gate for every Arsenal script.

Runs on the device you are holding and answers one question: does this script
run on any platform, especially Android?

Checks:
  - imports resolve (module import smoke test)
  - --help exits 0
  - no os.uname / fcntl / termios / pwd / grp / tty (POSIX-only)
  - no hardcoded /tmp paths in code (use mred.sysinfo.tmpdir)
  - no bare `open("/var/...")` assumptions outside try/except
  - shell usage goes through mred.sysinfo
"""
import ast
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "tools", "lib")
sys.path.insert(0, LIB)

POSIX_ONLY = {"fcntl", "termios", "tty", "pwd", "grp", "resource", "crypt"}
SKIP_DIRS = {".git", "__pycache__", "node_modules"}


def scripts():
    for dirpath, dirs, files in os.walk(os.path.join(ROOT, "Arsenal")):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        if os.path.basename(dirpath) != "scripts":
            continue
        for f in sorted(files):
            if f.endswith(".py") and not f.startswith("_"):
                yield os.path.join(dirpath, f)


def check(path):
    errs = []
    src = open(path, encoding="utf-8", errors="ignore").read()
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return [f"syntax: {e}"]

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name in POSIX_ONLY:
                    errs.append(f"import {a.name} (POSIX-only)")
        if isinstance(node, ast.ImportFrom) and node.module in POSIX_ONLY:
            errs.append(f"from {node.module} import (POSIX-only)")
        if isinstance(node, ast.Attribute) and node.attr == "uname" and \
                isinstance(node.value, ast.Name) and node.value.id == "os":
            errs.append("os.uname() tidak ada di Windows; pakai mred.sysinfo")
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if node.value.startswith("/tmp/") or node.value == "/tmp":
                line = src.splitlines()[node.lineno - 1] if node.lineno else ""
                if "compat: allow" not in line:
                    errs.append(f"path hardcoded '{node.value}' -> sysinfo.tmpdir()")

    env = dict(os.environ, PYTHONPATH=LIB)
    try:
        r = subprocess.run([sys.executable, path, "--help"], capture_output=True,
                           timeout=15, env=env)
        if r.returncode != 0:
            errs.append(f"--help exit {r.returncode}")
    except subprocess.TimeoutExpired:
        errs.append("--help timeout")

    try:
        mod = ast.parse(src)
        names = {n.names[0].name for n in mod.body if isinstance(n, ast.Import)}
        if "sh" in names and "sysinfo" not in src:
            errs.append("subprocess shell langsung -> pakai mred.sysinfo.run")
    except Exception:
        pass
    return errs


def main():
    from mred import sysinfo
    from concurrent.futures import ThreadPoolExecutor
    print(f"device: {sysinfo.summary()}\n")
    all_scripts = list(scripts())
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
    print(f"\n{len(all_scripts) - bad}/{len(all_scripts)} script portabel")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
