#!/usr/bin/env python3
"""adversary-emulation-testing - build an emulation plan from ATT&CK IDs.

Maps technique IDs to the concrete action, the tool that performs it, and the
telemetry it should generate. Output is a plan a purple team can run and a
detection list a blue team can check afterwards.
"""
import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

TECH = {
    "T1595": ("Active scanning", "nmap/naabu ke port target", "network flow, IDS alert"),
    "T1590": ("Gather victim network info", "whois, crt.sh, DNS enum", "DNS log"),
    "T1566": ("Phishing", "email lure + link", "mail gateway, proxy"),
    "T1204": ("User execution", "klik payload", "process creation, EDR"),
    "T1059.001": ("PowerShell", "encoded command", "4688 + script block 4104"),
    "T1059.003": ("cmd", "cmd /c payload", "4688 command line"),
    "T1059.004": ("Unix shell", "bash -c", "auditd execve"),
    "T1547.001": ("Registry Run key", "reg add Run", "registry event 13/14"),
    "T1053.005": ("Scheduled task", "schtasks /create", "4698, task cache"),
    "T1543.003": ("Windows service", "sc create", "7045"),
    "T1003.001": ("LSASS dump", "procdump / comsvcs", "10/11 access, Sysmon 10"),
    "T1003.006": ("DCSync", "secretsdump -just-dc", "4662 replication"),
    "T1558.003": ("Kerberoast", "GetUserSPNs", "4769 RC4"),
    "T1550.002": ("Pass the hash", "nxc smb -H", "4624 type 3 NTLM"),
    "T1021.001": ("RDP", "mstsc / nxc rdp", "4624 type 10"),
    "T1021.002": ("SMB admin share", "psexec/wmiexec", "5140, 4624 type 3"),
    "T1047": ("WMI", "wmic process call create", "4688 wmic, Sysmon 1"),
    "T1071.001": ("Web C2", "HTTPS beacon", "proxy, JA3, DNS"),
    "T1041": ("Exfil via C2", "kirim file lewat kanal C2", "DLP, netflow volume"),
    "T1567": ("Exfil via web service", "upload ke storage publik", "proxy, CASB"),
    "T1486": ("Data encrypted", "simulasi ransomware", "file modification burst"),
}

ORDER = ["recon", "initial", "execution", "persistence", "credential", "lateral",
         "collection", "c2", "exfil", "impact"]
PHASE = {"T1595": "recon", "T1590": "recon", "T1566": "initial", "T1204": "initial",
         "T1059": "execution", "T1547": "persistence", "T1053": "persistence",
         "T1543": "persistence", "T1003": "credential", "T1558": "credential",
         "T1550": "lateral", "T1021": "lateral", "T1047": "lateral",
         "T1071": "c2", "T1041": "exfil", "T1567": "exfil", "T1486": "impact"}


def lookup(tid):
    base = tid.split(".")[0]
    info = TECH.get(tid) or TECH.get(base)
    phase = PHASE.get(tid) or PHASE.get(base) or "execution"
    return info, phase


def run(a):
    log.banner("adversary emulation")
    ids = [t.strip().upper() for t in (a.techniques or []) if t.strip()]
    if not ids:
        ids = ["T1595", "T1566", "T1059.001", "T1547.001", "T1003.001",
               "T1550.002", "T1021.002", "T1071.001", "T1041"]
        log.info("pakai set default (rantai penuh)")

    plan, missing = [], []
    for tid in ids:
        info, phase = lookup(tid)
        if not info:
            missing.append(tid)
            continue
        plan.append({"id": tid, "phase": phase, "name": info[0],
                     "action": info[1], "telemetry": info[2]})

    plan.sort(key=lambda x: ORDER.index(x["phase"]) if x["phase"] in ORDER else 99)
    for step in plan:
        log.ok(f"{step['id']:<10} [{step['phase']:<11}] {step['name']}")
        log.raw(f"    aksi      {step['action']}")
        log.raw(f"    telemetri {step['telemetry']}")
    if missing:
        log.warn(f"teknik tidak ada di tabel: {', '.join(missing)}")

    if a.out:
        lines = ["# Emulation plan", ""]
        for s in plan:
            lines += [f"## {s['id']} — {s['name']}", f"- phase: {s['phase']}",
                      f"- action: `{s['action']}`", f"- expected telemetry: {s['telemetry']}",
                      "- result: ", ""]
        open(a.out, "w").write("\n".join(lines))
        log.ok(f"plan -> {a.out}")

    log.info("setelah eksekusi: isi kolom result, lalu cek tiap telemetri di SIEM; "
             "yang tidak muncul = coverage gap")
    if a.evidence:
        log.save(a.evidence, "emulation.json", __import__("json").dumps(plan, indent=2))
    return 0


def add_args(p):
    p.add_argument("techniques", nargs="*", default=None)
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="adversary_emulation", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
