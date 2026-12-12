#!/usr/bin/env python3
"""go-rust-reverse - identify and symbolise Go and Rust binaries.

Detects the Go build info blob and the Rust toolchain markers, extracts the
function-name surface each runtime leaves behind, and prints the tooling that
turns those names into readable symbols.
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

GO_MAGIC = b"\xff Go buildinf:"
RUST_MARKERS = [b"rust_begin_unwind", b"/rustc/", b"core::panicking", b"library/std/src",
                b"_ZN4core", b"rust_eh_personality"]

GO_SYM = re.compile(rb"((?:[a-z0-9_]+\.)+(?:[A-Z][A-Za-z0-9_]*|[a-z][A-Za-z0-9_]*))")
RUST_SYM = re.compile(rb"(_ZN[0-9]{2}[A-Za-z0-9_]{4,120}E)")
VERSION = re.compile(rb"go1\.[0-9]{1,2}(?:\.[0-9]+)?")


def go_info(data):
    idx = data.find(GO_MAGIC)
    if idx < 0:
        return None
    info = {"offset": idx}
    m = VERSION.search(data[idx:idx + 400])
    if m:
        info["version"] = m.group(0).decode()
    ptr_size = data[idx + 15] if len(data) > idx + 15 else 0
    info["ptr_size"] = ptr_size
    return info


def rust_info(data):
    hits = [m.decode() for m in RUST_MARKERS if m in data]
    if not hits:
        return None
    ver = re.search(rb"/rustc/([0-9a-f]{6,12})", data)
    return {"markers": hits[:3], "commit": ver.group(1).decode() if ver else None}


def run(a):
    log.banner(f"go/rust {os.path.basename(a.binary)}")
    data = open(a.binary, "rb").read()
    go = go_info(data)
    rust = rust_info(data)

    if go:
        log.ok(f"Go binary: {go.get('version', 'versi tidak terbaca')} "
               f"(ptr {go['ptr_size'] * 8} bit) buildinfo @ 0x{go['offset']:x}")
    if rust:
        log.ok(f"Rust binary: marker {go and '' or ''}{rust['markers']} "
               f"commit {rust.get('commit') or '?'}")
    if not go and not rust:
        log.warn("bukan Go/Rust yang dikenali; coba re-triage")

    if go:
        syms = sorted({m.group(1).decode("latin-1") for m in GO_SYM.finditer(data)})
        syms = [s for s in syms if "." in s and len(s) < 120]
        log.ok(f"{len(syms)} nama paket/fungsi style-Go")
        for s in syms[: a.show]:
            log.raw("  " + s)
        log.info("simbol lengkap: go tool nm " + a.binary)

    if rust:
        mangled = sorted({m.group(1).decode("latin-1") for m in RUST_SYM.finditer(data)})
        log.ok(f"{len(mangled)} simbol mangled Rust")
        for s in mangled[: a.show]:
            log.raw("  " + s)
        if not a.rustfilt:
            log.info("demangle: cargo install rustfilt && rustfilt < symbol")
        else:
            try:
                import subprocess
                r = subprocess.run(["rustfilt"], input="\n".join(mangled[:40]),
                                   capture_output=True, text=True)
                for line in r.stdout.splitlines()[:a.show]:
                    log.raw("  " + line)
            except Exception as e:
                log.warn(f"rustfilt: {e}")

    interesting = [s for s in re.findall(rb"[\x20-\x7e]{8,80}", data)
                   if any(k in s.lower() for k in (b"http", b"passwd", b"token",
                                                   b"secret", b"dial", b"listen"))]
    if interesting:
        log.ok("string operasional")
        for s in interesting[:8]:
            log.raw("  " + s.decode("latin-1", "ignore"))

    if a.evidence:
        log.evidence(a.evidence, "go-rust.jsonl",
                     {"binary": a.binary, "go": bool(go), "rust": bool(rust)})
    return 0


def add_args(p):
    p.add_argument("binary")
    p.add_argument("--show", type=int, default=25)
    p.add_argument("--rustfilt", action="store_true")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="go_rust_reverse", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
