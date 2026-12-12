#!/usr/bin/env python3
"""reverse-engineering-general - binary triage without external tools.

Parses ELF and PE headers directly: architecture, type, entry point, sections,
dynamic dependencies, and the mitigations that decide the exploit strategy
(NX, PIE/ASLR, RELRO, stack canary, CFG). Emits interesting strings too.
"""
import argparse
import os
import re
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

INTERESTING = re.compile(rb"(http://[^\s\"']{6,80}|https://[^\s\"']{6,80}|"
                         rb"passw|secret|api[_-]?key|token|BEGIN [A-Z ]+PRIVATE|"
                         rb"/bin/sh|cmd\.exe|powershell)", re.I)


def elf(data):
    info = {"format": "ELF"}
    if data[:4] != b"\x7fELF":
        return None
    cls = data[4]
    info["bits"] = 64 if cls == 2 else 32
    endian = "<" if data[5] == 1 else ">"
    info["endian"] = "little" if endian == "<" else "big"
    e_type = struct.unpack_from(endian + "H", data, 16)[0]
    info["type"] = {1: "REL", 2: "EXEC", 3: "DYN (PIE/shared)", 4: "CORE"}.get(e_type, e_type)
    info["machine"] = struct.unpack_from(endian + "H", data, 18)[0]
    if info["bits"] == 64:
        info["entry"] = hex(struct.unpack_from(endian + "Q", data, 24)[0])
        phoff = struct.unpack_from(endian + "Q", data, 32)[0]
        shoff = struct.unpack_from(endian + "Q", data, 40)[0]
        phentsize = struct.unpack_from(endian + "H", data, 54)[0]
        phnum = struct.unpack_from(endian + "H", data, 56)[0]
    else:
        info["entry"] = hex(struct.unpack_from(endian + "I", data, 24)[0])
        phoff = struct.unpack_from(endian + "I", data, 28)[0]
        shoff = struct.unpack_from(endian + "I", data, 32)[0]
        phentsize = struct.unpack_from(endian + "H", data, 42)[0]
        phnum = struct.unpack_from(endian + "H", data, 44)[0]

    dyn = []
    rwx = False
    nx = None
    for i in range(phnum):
        off = phoff + i * phentsize
        if off + phentsize > len(data):
            break
        if info["bits"] == 64:
            p_type, p_flags = struct.unpack_from(endian + "II", data, off)
            p_vaddr = struct.unpack_from(endian + "Q", data, off + 16)[0]
            p_filesz = struct.unpack_from(endian + "Q", data, off + 32)[0]
        else:
            p_type, p_offset, p_vaddr = struct.unpack_from(endian + "III", data, off)
            p_filesz = struct.unpack_from(endian + "I", data, off + 16)[0]
            p_flags = struct.unpack_from(endian + "I", data, off + 24)[0]
        if p_type == 2:
            rwx = (p_flags & 7) == 7
        if p_type == 0x6474E551:          # PT_GNU_STACK
            nx = not (p_flags & 1)        # PF_X
        if p_type == 1 and p_filesz < 200000:
            seg = data[p_vaddr:p_vaddr + p_filesz] if p_vaddr < len(data) else b""
            dyn.append(seg)

    dynstr = b"".join(dyn)
    needed = re.findall(rb"[\w.\-]{3,60}\.so(?:\.\d+)*", dynstr)[:15]
    info["needed"] = sorted({n.decode("latin-1") for n in needed})
    info["rwx_segment"] = rwx

    has_dynamic = b".dynamic" in data[:200000]
    info["pie"] = info["type"].startswith("DYN")
    info["nx"] = nx if nx is not None else False
    info["canary"] = b"__stack_chk_fail" in data
    info["relro"] = "partial"
    if b"BIND_NOW" in data or b"FLAGS_1" in data and b"NOW" in data:
        info["relro"] = "full"
    elif not has_dynamic:
        info["relro"] = "none"
    return info


def pe(data):
    if data[:2] != b"MZ":
        return None
    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    if data[e_lfanew:e_lfanew + 4] != b"PE\x00\x00":
        return None
    machine = struct.unpack_from("<H", data, e_lfanew + 4)[0]
    chars = struct.unpack_from("<H", data, e_lfanew + 22)[0]
    info = {
        "format": "PE",
        "bits": 64 if machine == 0x8664 else 32,
        "machine": hex(machine),
        "dll": bool(chars & 0x2000),
        "aslr": bool(chars & 0x0040),
        "nx": bool(chars & 0x0100),
        "integrity": bool(chars & 0x0080),
        "entry": hex(struct.unpack_from("<I", data, e_lfanew + 24 + 16)[0]),
    }
    dll_chars = b""
    if b".NET" in data[:200000] or b"mscoree.dll" in data:
        info["dotnet"] = True
    if b"GuardCF" in data or b"__guard_check_icall_fptr" in data:
        info["cfg"] = True
    return info


def strings(data, limit=40):
    hits = set()
    for m in INTERESTING.finditer(data[:4_000_000]):
        hits.add(m.group(0)[:100].decode("latin-1", "ignore"))
        if len(hits) >= limit:
            break
    return sorted(hits)


def run(a):
    log.banner("re triage")
    if not os.path.isfile(a.binary):
        log.err("file tidak ada")
        return 1
    data = open(a.binary, "rb").read()
    info = elf(data) or pe(data)
    if not info:
        log.warn("bukan ELF/PE yang dikenali")
        if a.strings:
            for s in strings(data):
                log.raw("  " + s)
        return 1

    for k, v in info.items():
        log.raw(f"  {k:<12} {v}")

    if info["format"] == "ELF":
        mitigations = {
            "PIE": info.get("pie"), "NX": info.get("nx"),
            "Canary": info.get("canary"), "RELRO": info.get("relro"),
        }
    else:
        mitigations = {"ASLR": info.get("aslr"), "DEP": info.get("nx"),
                       "CFG": info.get("cfg")}
    print()
    for k, v in mitigations.items():
        log.ok(f"{k}: {v}")

    if a.strings:
        print()
        found = strings(data, a.max_strings)
        log.info(f"{len(found)} string menarik")
        for s in found:
            log.raw("  " + s)
        if a.evidence and found:
            log.save(a.evidence, "strings.txt", "\n".join(found))

    if a.evidence:
        log.evidence(a.evidence, "re.jsonl", {"file": a.binary, **{k: str(v)
                                                                  for k, v in info.items()}})
    return 0


def add_args(p):
    p.add_argument("binary")
    p.add_argument("--strings", action="store_true")
    p.add_argument("--max-strings", type=int, default=40)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="re_triage", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
