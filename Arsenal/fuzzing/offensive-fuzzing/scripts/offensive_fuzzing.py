#!/usr/bin/env python3
"""offensive-fuzzing - a working mutation fuzzer.

No AFL needed: takes a seed corpus, mutates, feeds the target over stdin or argv,
detects crashes by exit signal, and keeps one sample per unique crash signature.
Good for quick wins on parsers and CLI tools.
"""
import argparse
import os
import random
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

SIGNALS = {4: "SIGILL", 6: "SIGABRT", 8: "SIGFPE", 11: "SIGSEGV", 5: "SIGTRAP"}
INTERESTING = [b"\x00", b"\xff", b"%s", b"%n", b"../", b"\r\n", b"A" * 256,
               b"\x7fELF", b"\x89PNG", b"\xff\xd8\xff", b"<?xml"]


def mutate(data, rng):
    data = bytearray(data)
    ops = rng.randint(1, 6)
    for _ in range(ops):
        if not data:
            data = bytearray(b"A")
        choice = rng.random()
        if choice < 0.3:
            pos = rng.randrange(len(data))
            data[pos] = rng.randrange(256)
        elif choice < 0.5:
            pos = rng.randrange(len(data))
            data[pos:pos] = rng.choice(INTERESTING)
        elif choice < 0.7:
            n = rng.randrange(1, min(64, len(data)) + 1)
            start = rng.randrange(len(data))
            del data[start:start + n]
        elif choice < 0.85:
            data.extend(rng.choice(INTERESTING) * rng.randint(1, 8))
        else:
            pos = rng.randrange(len(data))
            data[pos:pos] = bytes([rng.randrange(256)]) * rng.randint(1, 32)
    return bytes(data[: a_max(len(data))])


def a_max(n):
    return min(n, 1 << 16)


def run_once(binary, data, timeout, mode, extra):
    try:
        if mode == "stdin":
            r = subprocess.run([binary], input=data, capture_output=True, timeout=timeout)
        elif mode == "argv-file":
            path = os.path.join(os.environ.get("HARNESS_SCRATCH", "."), ".fz_input")
            open(path, "wb").write(data)
            r = subprocess.run([binary, *extra, path], capture_output=True, timeout=timeout)
        else:
            r = subprocess.run([binary, *extra, data.decode("latin-1", "ignore")],
                               capture_output=True, timeout=timeout)
        return r.returncode, r.stderr[:200]
    except subprocess.TimeoutExpired:
        return None, b"timeout"


def signature(code, err):
    sig = SIGNALS.get(-code, str(code))
    hint = err.decode("latin-1", "ignore")[:60]
    return f"{sig}:{hint}"


def run(a):
    log.banner("fuzzing")
    if not os.path.isfile(a.binary):
        log.err("binary tidak ada")
        return 1
    seeds = []
    if a.corpus and os.path.isdir(a.corpus):
        for f in sorted(os.listdir(a.corpus))[:50]:
            p = os.path.join(a.corpus, f)
            if os.path.isfile(p):
                seeds.append(open(p, "rb").read())
    if not seeds:
        seeds = [b"A" * 64, b"%s%s%n", b"../../etc/passwd", b"<?xml?><a/>"]
        log.warn("corpus kosong; pakai seed bawaan")

    rng = random.Random(a.seed)
    seen = {}
    crashes = []
    t0 = time.time()
    for i in range(a.iterations):
        base = rng.choice(seeds)
        data = mutate(base, rng) if a.iterations > 1 else base
        code, err = run_once(a.binary, data, a.timeout, a.mode, a.extra or [])
        if code is not None and code < 0:
            sig = signature(code, err)
            if sig not in seen:
                seen[sig] = data
                log.ok(f"crash #{len(seen)} {sig} ({len(data)}b) iter {i}")
                crashes.append((sig, data))
                if a.out:
                    os.makedirs(a.out, exist_ok=True)
                    path = os.path.join(a.out, f"crash-{len(seen):03d}")
                    open(path, "wb").write(data)
                    log.ok(f"    -> {path}")
        if len(seen) >= a.max_crashes:
            break

    dur = time.time() - t0
    log.ok(f"{a.iterations} iterasi dalam {dur:.1f}s "
           f"({a.iterations / max(dur, 0.01):.0f}/s) -> {len(seen)} crash unik")

    if a.evidence:
        log.evidence(a.evidence, "fuzz.jsonl",
                     {"binary": a.binary, "iterations": a.iterations,
                      "crashes": [s for s, _ in crashes]})
    return 0


def add_args(p):
    p.add_argument("binary")
    p.add_argument("--corpus", default="")
    p.add_argument("--iterations", type=int, default=500)
    p.add_argument("--mode", default="stdin", choices=["stdin", "argv", "argv-file"])
    p.add_argument("--extra", nargs="*", default=None, help="argumen sebelum input")
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--timeout", type=float, default=5)
    p.add_argument("--out", default="")
    p.add_argument("--max-crashes", type=int, default=20)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_fuzzing", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
