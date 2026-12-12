#!/usr/bin/env python3
"""macos-reverse - Mach-O triage without otool.

Parses thin and fat binaries: header, load commands, segments with protections,
linked dylibs, entry point, and the codesign entitlements blob when present.
"""
import argparse
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

MH = {0xFEEDFACE: "32-bit", 0xFEEDFACF: "64-bit", 0xCEFAEDFE: "32-bit BE",
      0xCFFAEDFE: "64-bit BE", 0xCAFEBABE: "fat", 0xBEBAFECA: "fat BE"}
LC = {0x1: "SEGMENT", 0x19: "SEGMENT_64", 0xC: "LOAD_DYLIB", 0x80000022: "MAIN",
      0x1D: "CODE_SIGNATURE", 0xD: "ID_DYLIB", 0x1A: "UUID", 0x2: "SYMTAB"}
VM = {1: "r", 2: "w", 4: "x"}


def thin(data, base=0):
    magic = struct.unpack_from("<I", data, base)[0]
    out = {"magic": hex(magic), "kind": MH.get(magic, "?")}
    if magic not in (0xFEEDFACE, 0xFEEDFACF):
        return None
    is64 = magic == 0xFEEDFACF
    cputype, cpusub, ftype, ncmds, sizeofcmds = struct.unpack_from("<iiIII", data, base + 4)
    out.update(cpu=hex(cputype & 0xFFFFFFFF), ncmds=ncmds, sizeofcmds=sizeofcmds,
               ftype={2: "executable", 6: "dylib", 8: "bundle"}.get(ftype, str(ftype)))
    off = base + (32 if is64 else 28)
    segs, dylibs, entry = [], [], None
    for _ in range(min(ncmds, 200)):
        if off + 8 > len(data):
            break
        cmd, size = struct.unpack_from("<II", data, off)
        name = LC.get(cmd, hex(cmd))
        if name in ("SEGMENT", "SEGMENT_64"):
            if is64:
                segname = data[off + 8:off + 24].rstrip(b"\x00").decode("latin-1", "ignore")
                vmaddr, vmsize, fileoff, filesize = struct.unpack_from("<QQQQ", data, off + 24)
                prot = struct.unpack_from("<i", data, off + 56)[0]
            else:
                segname = data[off + 8:off + 24].rstrip(b"\x00").decode("latin-1", "ignore")
                vmaddr, vmsize, fileoff, filesize = struct.unpack_from("<IIII", data, off + 24)
                prot = struct.unpack_from("<i", data, off + 40)[0]
            perms = "".join(VM.get(bit, "") for bit in (1, 2, 4) if prot & bit)
            segs.append((segname, hex(vmaddr), filesize, perms))
        elif name in ("LOAD_DYLIB", "ID_DYLIB"):
            noff = struct.unpack_from("<I", data, off + 8)[0]
            end = data.find(b"\x00", off + noff)
            dylibs.append(data[off + noff:end].decode("latin-1", "ignore")[:70])
        elif name == "MAIN":
            entry = hex(struct.unpack_from("<Q", data, off + 8)[0])
        off += size
    out.update(segments=segs, dylibs=sorted(set(dylibs)), entry=entry)
    return out


def fat(data):
    magic = struct.unpack_from(">I", data, 0)[0]
    if magic != 0xCAFEBABE:
        return []
    n = struct.unpack_from(">I", data, 4)[0]
    out = []
    for i in range(min(n, 8)):
        cputype, cpusub, off, size, align = struct.unpack_from(">iiIII", data, 8 + i * 20)
        info = thin(data, off)
        if info:
            info["slice"] = hex(off)
            out.append(info)
    return out


def run(a):
    log.banner(f"mach-o {os.path.basename(a.binary)}")
    data = open(a.binary, "rb").read()
    slices = fat(data) or [thin(data)]
    if not slices or not slices[0]:
        log.err("bukan Mach-O")
        return 1

    for info in slices:
        log.ok(f"{info['kind']} {info.get('cpu')} {info.get('ftype')} "
               f"entry={info.get('entry')}")
        for name, addr, size, perms in info.get("segments", [])[:8]:
            log.raw(f"  {name:<12} {addr:>12} {size:>9}b {perms}")
        if info.get("dylibs"):
            log.ok(f"{len(info['dylibs'])} dylib")
            for d in info["dylibs"][:8]:
                log.raw("  " + d)

    if b"<?xml" in data and b"<plist" in data:
        log.ok("blob plist/entitlements ditemukan di file")
    log.info("otool -L / codesign -d --entitlements :- untuk detail; SIP tidak "
             "membatasi analisis statis")
    if a.evidence:
        log.evidence(a.evidence, "macho.jsonl", {"binary": a.binary})
    return 0


def add_args(p):
    p.add_argument("binary")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="macos_reverse", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
