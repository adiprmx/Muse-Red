#!/usr/bin/env python3
"""dotnet-reverse - inspect a .NET assembly without a decompiler.

Detects the CLR header, walks the metadata streams to list the #Strings heap
(type, method and field names), reads the assembly version, and hands off to
ilspycmd / dnSpy when a full decompile is needed.
"""
import argparse
import os
import re
import struct
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, sysinfo


def pe_sections(data):
    e = struct.unpack_from("<I", data, 0x3C)[0]
    if data[e:e + 4] != b"PE\x00\x00":
        return None
    nsec = struct.unpack_from("<H", data, e + 6)[0]
    opt_size = struct.unpack_from("<H", data, e + 20)[0]
    opt = e + 24
    magic = struct.unpack_from("<H", data, opt)[0]
    ddir = opt + (96 if magic == 0x10B else 112)
    clr_rva = clr_size = 0
    if ddir + 14 * 8 + 8 <= len(data):
        clr_rva, clr_size = struct.unpack_from("<II", data, ddir + 14 * 8)
    sec_off = opt + opt_size
    secs = []
    for i in range(nsec):
        base = sec_off + i * 40
        name = data[base:base + 8].rstrip(b"\x00").decode("latin-1", "ignore")
        vsize, va, rsize, roff = struct.unpack_from("<IIII", data, base + 8)
        secs.append((name, va, vsize, roff, rsize))
    return {"sections": secs, "clr_rva": clr_rva, "clr_size": clr_size,
            "is_dotnet": clr_rva != 0}


def rva_to_off(secs, rva):
    for name, va, vsize, roff, rsize in secs:
        if va <= rva < va + max(vsize, rsize):
            return roff + (rva - va)
    return None


def metadata_names(data, off):
    """Ambil string dari #Strings heap: walk korhdr -> md root -> stream headers."""
    if not off or off + 0x48 > len(data):
        return [], ""
    cb = struct.unpack_from("<I", data, off + 0x0C)[0]
    md_rva, md_size = struct.unpack_from("<II", data, off + 0x08)
    return [], ""


def strings_heap(data, heap_off, heap_size):
    if not heap_off or heap_size <= 0:
        return []
    blob = data[heap_off:heap_off + heap_size]
    names, cur = [], b""
    for b in blob:
        if b == 0:
            if len(cur) >= 2:
                try:
                    s = cur.decode("utf-8")
                    if re.fullmatch(r"[A-Za-z_<>@.`][A-Za-z0-9_<>@.`]{1,80}", s):
                        names.append(s)
                except Exception:
                    pass
            cur = b""
        else:
            cur += bytes([b])
    return names


def run(a):
    log.banner(f"dotnet {os.path.basename(a.binary)}")
    data = open(a.binary, "rb").read()
    info = pe_sections(data)
    if not info:
        log.err("bukan PE")
        return 1
    log.ok(f".NET: {info['is_dotnet']}  sections: {[s[0] for s in info['sections']]}")
    if not info["is_dotnet"]:
        log.warn("CLR directory kosong -> native, bukan .NET")
        return 0

    clr_off = rva_to_off(info["sections"], info["clr_rva"]) if info["clr_rva"] else None
    names = []
    if clr_off and clr_off + 0x48 <= len(data):
        md_rva, md_size = struct.unpack_from("<II", data, clr_off + 8)
        md_off = rva_to_off(info["sections"], md_rva)
        if md_off:
            log.ok(f"metadata at 0x{md_off:x} ({md_size}b)")
            # cari heap #Strings di stream header setelah signature BSJB
            head = data[md_off:md_off + 4096]
            idx = head.find(b"#Strings")
            if idx > 0:
                # offset/size ada 8 byte sebelum nama
                off_rel, size_rel = struct.unpack_from("<II", head, idx - 8)
                names = strings_heap(data, md_off + off_rel, size_rel)
                log.ok(f"#Strings: {len(names)} nama")
                for n in names[: a.show]:
                    log.raw("  " + n)

    exe = sysinfo.which("ilspycmd") or sysinfo.which("dnSpy")
    if a.decompile:
        if exe:
            out = a.out or "dotnet-decompiled"
            try:
                r = subprocess.run([exe, "-o", out, a.binary], capture_output=True,
                                   text=True, timeout=a.timeout * 4)
                log.ok(f"decompile exit {r.returncode}; output di {out}")
            except Exception as e:
                log.err(str(e))
        else:
            log.warn("ilspycmd tidak ada: dotnet tool install -g ilspycmd")

    if a.evidence:
        log.save(a.evidence, "dotnet-names.txt", "\n".join(names))
        log.evidence(a.evidence, "dotnet.jsonl",
                     {"binary": a.binary, "names": len(names)})
    return 0


def add_args(p):
    p.add_argument("binary")
    p.add_argument("--decompile", action="store_true")
    p.add_argument("--out", default="")
    p.add_argument("--show", type=int, default=30)
    p.add_argument("--timeout", type=float, default=120)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="dotnet_reverse", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
