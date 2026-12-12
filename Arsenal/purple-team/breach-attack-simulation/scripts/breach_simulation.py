#!/usr/bin/env python3
"""breach-attack-simulation - scenario, success criteria, stop conditions.

Generates a controlled BAS scenario for the objective you name: what runs, who
approves each step, what counts as success, and when to abort. The abort rules
matter more than the attack steps; this writes them explicitly.
"""
import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

SCENARIOS = {
    "credential-theft": {
        "goal": "bukti bahwa kredensial bisa dicuri dan dipakai ulang",
        "steps": [
            ("phish atau relay NTLM di segmen lab", "email/responder"),
            ("ekstrak hash dari host yang dikuasai", "secretsdump lokal"),
            ("uji pass-the-hash ke host kedua", "nxc smb -H"),
            ("hentikan setelah 1 host kedua berhasil", "batas bukti"),
        ],
        "success": "login ke host kedua dengan hash, tanpa password plaintext",
        "stop": "kalau hash tidak dipakai ulang -> relay/credential protection aktif",
    },
    "ransomware-rehearsal": {
        "goal": "ukur waktu deteksi dan containment sebelum enkripsi menyebar",
        "steps": [
            ("canary file di share lab", "5 file .docx palsu"),
            ("enkripsi lokal pada folder uji", "script simulasi"),
            ("ukur waktu alert pertama", "stopwatch + SIEM"),
            ("ukur waktu isolasi host", "EDR action"),
        ],
        "success": "alert < 5 menit, isolasi < 15 menit",
        "stop": "kalau enkripsi menyentuh share produksi -> hentikan seketika",
    },
    "exfil-detection": {
        "goal": "buktikan DLP/proxy melihat transfer data keluar",
        "steps": [
            ("siapkan file 10MB data dummy", "faker"),
            ("kirim via HTTPS ke bucket uji", "curl"),
            ("kirim via DNS tunnel", "dnscat2"),
            ("bandingkan mana yang terdeteksi", "review SIEM"),
        ],
        "success": "minimal satu kanal terdeteksi dengan alert yang bisa ditindak",
        "stop": "jangan pakai data nyata; hanya dummy",
    },
    "lateral-movement": {
        "goal": "ukur apakah perpindahan host terdeteksi",
        "steps": [
            ("dari host A ke B via SMB/WinRM", "nxc"),
            ("jalankan perintah benign di B", "whoami"),
            ("dari B ke C via WMI", "wmiexec"),
            ("berhenti di C, jangan lanjut ke DC", "batas scope"),
        ],
        "success": "alert pada perpindahan pertama, bukan ketiga",
        "stop": "kalau menyentuh DC tanpa izin -> abort",
    },
}


def run(a):
    log.banner(f"BAS {a.scenario}")
    sc = SCENARIOS.get(a.scenario)
    if not sc:
        log.err(f"skenario: {', '.join(SCENARIOS)}")
        return 1

    log.ok(f"tujuan: {sc['goal']}")
    log.ok("langkah")
    for i, (action, tool) in enumerate(sc["steps"], 1):
        log.raw(f"  {i}. {action}  [{tool}]")

    print()
    log.ok(f"kriteria sukses: {sc['success']}")
    log.warn(f"kondisi abort: {sc['stop']}")

    log.info("wajib sebelum mulai")
    for line in ("izin tertulis dari pemilik aset",
                 "jendela waktu + kontak darurat",
                 "snapshot/backup host uji",
                 "satu orang jadi 'white cell' yang bisa stop",
                 "log semua langkah dengan timestamp WIB"):
        log.raw("  [ ] " + line)

    if a.out:
        lines = [f"# BAS — {a.scenario}", "", f"**Tujuan:** {sc['goal']}", "",
                 "## Langkah"]
        lines += [f"{i}. {act} — `{tool}`" for i, (act, tool) in enumerate(sc["steps"], 1)]
        lines += ["", f"**Sukses:** {sc['success']}", f"**Abort:** {sc['stop']}"]
        open(a.out, "w").write("\n".join(lines))
        log.ok(f"-> {a.out}")
    if a.evidence:
        log.evidence(a.evidence, "bas.jsonl", {"scenario": a.scenario})
    return 0


def add_args(p):
    p.add_argument("scenario", choices=list(SCENARIOS))
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="breach_simulation", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
