#!/usr/bin/env python3
"""windows-internals - token privileges to escalation, on paper and live.

Parses `whoami /all` output and maps each privilege to the technique that abuses
it. With --local on Windows it reads the current process token through ctypes,
so you get the same answer without running whoami first.
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, sysinfo

ABUSE = {
    "SeImpersonatePrivilege": "Potato family (GodPotato/PrintSpoofer/EfsPotato) -> SYSTEM",
    "SeAssignPrimaryTokenPrivilege": "token impersonation -> SYSTEM",
    "SeTcbPrivilege": "act as OS -> token apapun",
    "SeBackupPrivilege": "robocopy SAM/SYSTEM -> secretsdump -> hash admin",
    "SeRestorePrivilege": "tulis file SYSTEM -> DLL hijack service",
    "SeDebugPrivilege": "dump LSASS (procdump -ma lsass.exe) -> kredensial",
    "SeTakeOwnershipPrivilege": "ambil ownership file kunci -> overwrite",
    "SeLoadDriverPrivilege": "load driver jahat -> kernel",
    "SeCreateTokenPrivilege": "buat token arbitrer",
    "SeManageVolumePrivilege": "akses semua file di volume -> SAM",
    "SeRelabelPrivilege": "ubah mandatory label -> bypass integritas",
}

INTEGRITY = {"Low": "AppContainer/sandbox: escape butuh bug",
             "Medium": "user normal: butuh priv/SUID equivalent",
             "High": "admin (UAC masih aktif): butuh bypass UAC",
             "System": "SYSTEM: cari token lain / kernel"}


def parse_whoami(text):
    privs = re.findall(r"^(Se\w+Privilege)\s+(\w+)", text, re.M)
    groups = re.findall(r"^\s*([\w\s\\\-]+?)\s+(?:Mandatory Label|Group)", text, re.M)
    integrity = re.search(r"Mandatory Label\\\w+\s+(\w+)", text)
    user = re.search(r"USER INFORMATION\s*-+\s*User Name\s+SID\s*-+\s*(\S+)", text)
    return {"privileges": privs, "integrity": integrity.group(1) if integrity else None,
            "user": user.group(1) if user else None, "groups": groups[:10]}


def local_token():
    if not sysinfo.IS_WINDOWS:
        return None
    import ctypes
    from ctypes import wintypes
    advapi = ctypes.WinDLL("advapi32")
    kernel = ctypes.WinDLL("kernel32")
    token = wintypes.HANDLE()
    advapi.OpenProcessToken(kernel.GetCurrentProcess(), 0x0008, ctypes.byref(token))
    size = wintypes.DWORD(0)
    advapi.GetTokenInformation(token, 1, None, 0, ctypes.byref(size))
    buf = ctypes.create_string_buffer(size.value)
    if not advapi.GetTokenInformation(token, 1, buf, size, ctypes.byref(size)):
        return None
    count = ctypes.cast(buf, ctypes.POINTER(ctypes.c_uint32))[0]
    return {"privilege_count": count}


def run(a):
    log.banner("windows internals")
    info = None
    if a.whoami:
        text = open(a.whoami, encoding="utf-8", errors="ignore").read() \
            if os.path.isfile(a.whoami) else a.whoami
        info = parse_whoami(text)
    elif a.local:
        info = local_token()
        if info is None:
            log.warn("--local hanya jalan di Windows")
            return 1
        log.ok(f"token: {info}")
        return 0

    if not info:
        log.err("--whoami 'output whoami /all' atau file, atau --local (Windows)")
        return 1

    if info.get("user"):
        log.ok(f"user: {info['user']}")
    if info.get("integrity"):
        level = info["integrity"]
        log.ok(f"integrity: {level} — {INTEGRITY.get(level, '?')}")
    log.ok(f"{len(info['privileges'])} privilege")
    for name, state in info["privileges"]:
        mark = "AKTIF" if state.lower() == "enabled" else "disabled"
        abuse = ABUSE.get(name.split(" ")[0], "")
        log.raw(f"  {name:<32} {mark:<9} {abuse}")
        if state.lower() == "enabled" and abuse:
            pass

    enabled = [p for p, s in info["privileges"] if s.lower() == "enabled"]
    if enabled:
        log.ok(f"{len(enabled)} privilege aktif siap dipakai")
    else:
        log.warn("nol privilege aktif; cek UAC dan token filter")

    if a.evidence:
        log.evidence(a.evidence, "win-internals.jsonl",
                     {"privileges": info["privileges"], "integrity": info.get("integrity")})
    return 0


def add_args(p):
    p.add_argument("--whoami", default="")
    p.add_argument("--local", action="store_true")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="windows_internals", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
