#!/usr/bin/env python3
"""fault-injection-side-channels - plan and measure before you glitch.

Measures response-time jitter on a serial/HTTP interface, tells you whether the
timing is tight enough for a clock glitch, and writes the injection plan:
trigger point, pulse width sweep, and the success oracle.
"""
import argparse
import os
import statistics
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

PLAN = """# Rencana fault injection
1. Target: {target}
2. Trigger: {trigger}
3. Sweep: lebar pulsa {lo}ns -> {hi}ns, langkah {step}ns
4. Oracle sukses: {oracle}
5. Abort: kalau respons hilang > 3x berturut, turunkan lebar pulsa
6. Catat: (pulsa, hasil) di CSV; jangan menebak dari ingatan
"""


def measure(url, host, port, n, timeout):
    samples = []
    if url:
        from mred import net
        for _ in range(n):
            t0 = time.perf_counter()
            r = net.get(url, timeout=timeout)
            dt = (time.perf_counter() - t0) * 1000
            if r.status:
                samples.append(dt)
    elif host:
        import socket
        for _ in range(n):
            t0 = time.perf_counter()
            try:
                with socket.create_connection((host, port), timeout=timeout):
                    pass
                samples.append((time.perf_counter() - t0) * 1000)
            except Exception:
                pass
    return samples


def run(a):
    log.banner("fault injection")
    samples = measure(a.url, a.host, a.port, a.n, a.timeout)
    if samples:
        med = statistics.median(samples)
        spread = max(samples) - min(samples)
        log.ok(f"{len(samples)} sampel: median {med:.1f}ms, rentang {spread:.1f}ms "
               f"(sd {statistics.pstdev(samples):.1f})")
        if spread < 5:
            log.ok("jitter rendah -> timing glitch layak dicoba")
        elif spread < 40:
            log.info("jitter sedang -> pakai trigger eksternal (pin/kode), bukan timing")
        else:
            log.warn("jitter tinggi -> andalkan trigger hardware, bukan delay waktu")
    else:
        log.warn("nol sampel; berikan --url atau --host")

    print()
    print(PLAN.format(target=a.target or (a.host or a.url), trigger=a.trigger or "boot/verifikasi",
                      lo=a.lo, hi=a.hi, step=a.step, oracle=a.oracle or "bypass auth / dump flash"))

    log.info("alat: ChipWhisperer (clock/voltage), PicoGlitcher, atau crowbar MOSFET manual")
    log.info("side channel: CPA pada power trace butuh sampel sinkron dengan nonce/operasi")
    if a.out:
        open(a.out, "w").write(PLAN.format(target=a.target or a.host, trigger=a.trigger or "boot",
                                           lo=a.lo, hi=a.hi, step=a.step,
                                           oracle=a.oracle or "bypass"))
        log.ok(f"plan -> {a.out}")
    if a.evidence:
        log.evidence(a.evidence, "fi.jsonl", {"samples": len(samples)})
    return 0


def add_args(p):
    p.add_argument("--url", default="")
    p.add_argument("--host", default="")
    p.add_argument("--port", type=int, default=80)
    p.add_argument("--n", type=int, default=20)
    p.add_argument("--target", default="")
    p.add_argument("--trigger", default="")
    p.add_argument("--oracle", default="")
    p.add_argument("--lo", type=int, default=100)
    p.add_argument("--hi", type=int, default=1000)
    p.add_argument("--step", type=int, default=50)
    p.add_argument("--timeout", type=float, default=5)
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="fault_injection", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
