#!/usr/bin/env python3
"""anti-analysis-techniques - find what the sample does to resist you.

Scans for anti-debug, anti-VM, timing and packer indicators in a binary, then
prints the concrete defeat for each one it finds. This is the first pass before
you spend hours in a debugger that keeps exiting.
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

CHECKS = {
    "anti-debug": {
        "patterns": [rb"IsDebuggerPresent", rb"CheckRemoteDebuggerPresent",
                     rb"NtQueryInformationProcess", rb"ptrace", rb"PTRACE_TRACEME",
                     rb"OutputDebugString", rb"BeingDebugged"],
        "defeat": "patch return, atau hook dengan frida: "
                  "`frida -f target -l hook.js` lalu paksa return 0",
    },
    "anti-VM": {
        "patterns": [rb"VBoxService", rb"vmware", rb"VMware", rb"virtualbox",
                     rb"qemu", rb"hypervisor", rb"cpuid", rb"rdtsc", rb"SB_SBIOS"],
        "defeat": "sembunyikan artefak VM (registry, service, MAC) atau patch cek cpuid",
    },
    "timing": {
        "patterns": [rb"QueryPerformanceCounter", rb"GetTickCount", rb"rdtsc",
                     rb"clock_gettime", rb"timeGetTime"],
        "defeat": "percepat waktu atau hook fungsi timing agar delta selalu kecil",
    },
    "sandbox": {
        "patterns": [rb"wine_get_unix_file_name", rb"SbieDll", rb"cmdvmon",
                     rb"sample.exe", rb"sleep", rb"Sleep"],
        "defeat": "delay 5-10 menit sebelum eksekusi, cek user interaction",
    },
    "packer": {
        "patterns": [rb"UPX0", rb"UPX1", rb"UPX!", rb".aspack", rb"FSG!",
                     rb"MPRESS", rb"PECompact", rb"Themida", rb"VMProtect"],
        "defeat": "unpack dengan breakpoint pada section akhir, atau x64dbg + Scylla",
    },
    "anti-disasm": {
        "patterns": [rb"\x0f\x0b", rb"\xe8\x00\x00\x00\x00", rb"\xeb\xfe"],
        "defeat": "linear sweep dari entry point, jangan ikuti flow control palsu",
    },
    "integrity": {
        "patterns": [rb"GetFileSize", rb"MapFileAndCheckSum", rb"checksum",
                     rb"crc32", rb"md5", rb"sha1"],
        "defeat": "patch cek integritas sekaligus, atau jalankan dari memori",
    },
}


def scan(data):
    hits = {}
    for name, cfg in CHECKS.items():
        found = [p.decode("latin-1", "ignore") for p in cfg["patterns"] if p in data]
        if found:
            hits[name] = found
    return hits


def run(a):
    log.banner(f"anti-analysis {os.path.basename(a.binary)}")
    data = open(a.binary, "rb").read()
    hits = scan(data)
    log.info(f"{len(data)} byte, {len(hits)} kategori terdeteksi")

    for name, found in hits.items():
        log.ok(f"{name}: {', '.join(found[:5])}")
        log.raw(f"    lawan: {CHECKS[name]['defeat']}")

    if "packer" in hits:
        ent = sum(1 for b in data[:8192] if b > 127) / min(8192, len(data))
        if ent > 0.4:
            log.warn(f"entropy awal tinggi ({ent * 100:.0f}% byte >127) -> "
                     "kemungkinan terpack; entry point kemungkinan bukan kode asli")

    if not hits:
        log.warn("nol indikator; bisa jadi bersih, atau pengecekan dilakukan "
                 "secara dinamis (jalankan di sandbox)")

    log.info("urutan kerja: packer? -> unpack; anti-debug? -> bypass; "
             "baru lanjut ke fungsi nyata")
    if a.evidence:
        log.save(a.evidence, "anti-analysis.txt",
                 "\n".join(f"{k}\t{','.join(v)}" for k, v in hits.items()))
        log.evidence(a.evidence, "anti.jsonl", {"binary": a.binary,
                                                "categories": list(hits)})
    return 0


def add_args(p):
    p.add_argument("binary")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="anti_analysis", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
