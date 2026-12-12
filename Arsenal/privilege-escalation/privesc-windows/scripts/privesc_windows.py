#!/usr/bin/env python3
"""privesc-windows - enumeration generator and output analyser.

Writes a self-contained PowerShell enumerator (no external tools), and can parse
winpeas / systeminfo / accesschk output for escalation indicators.
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

PS1 = r'''
$ErrorActionPreference = "SilentlyContinue"
function S($t){ Write-Host "`n=== $t" -ForegroundColor Cyan }
S "identity"; whoami /all
S "os"; Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber,OSArchitecture
S "admins"; net localgroup administrators
S "unquoted services"
Get-CimInstance Win32_Service | Where-Object { $_.PathName -and $_.PathName -notmatch '^"' -and $_.PathName -match ' ' } |
  Select-Object Name,PathName,StartName
S "writable service binaries"
Get-CimInstance Win32_Service | ForEach-Object {
  if ($_.PathName) {
    $p = ($_.PathName -replace '"','').Split(' ')[0]
    if (Test-Path $p) {
      $acl = Get-Acl $p
      if ($acl.Access | Where-Object { $_.FileSystemRights -match 'Write|FullControl' -and $_.IdentityReference -match 'Users|Everyone|Authenticated|INTERACTIVE' }) { "WRITABLE $p" }
    }
  }
}
S "alwaysinstallelevated"
reg query HKLM\SOFTWARE\Policies\Microsoft\Windows\Installer /v AlwaysInstallElevated
reg query HKCU\SOFTWARE\Policies\Microsoft\Windows\Installer /v AlwaysInstallElevated
S "privileges"; whoami /priv
S "stored creds"; cmdkey /list
S "autologon"; reg query "HKLM\SOFTWARE\Microsoft\Windows NT\Currentversion\Winlogon" /v DefaultPassword
S "unattend"; Get-ChildItem C:\ -Recurse -Include unattend.xml,sysprep.inf,web.config,*.config -ErrorAction SilentlyContinue |
  Select-String -Pattern "password" -List | Select-Object -First 10
S "scheduled tasks (writable dirs)"
Get-ScheduledTask | Where-Object {$_.State -ne "Disabled"} | Select-Object TaskPath,TaskName | Format-Table -Auto
S "defender"
Get-MpComputerStatus | Select-Object AMSIEnabled,RealTimeProtectionEnabled,AntivirusEnabled
Get-MpPreference | Select-Object ExclusionPath,ExclusionProcess
S "network"; ipconfig /all; route print; netstat -ano | Select-String LISTENING
S "patches"
Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 8
S "shares"; net share
'''

INDICATORS = [
    (r"SeImpersonatePrivilege\s+Enabled", "SeImpersonate -> Potato family (GodPotato/PrintSpoofer)"),
    (r"SeAssignPrimaryTokenPrivilege\s+Enabled", "SeAssignPrimaryToken -> token impersonation"),
    (r"SeBackupPrivilege\s+Enabled", "SeBackup -> robocopy SAM/SYSTEM lalu secretsdump"),
    (r"SeRestorePrivilege\s+Enabled", "SeRestore -> tulis ke System32"),
    (r"SeDebugPrivilege\s+Enabled", "SeDebug -> dump LSASS"),
    (r"SeTakeOwnershipPrivilege\s+Enabled", "SeTakeOwnership -> ambil file SYSTEM"),
    (r"AlwaysInstallElevated\s+REG_DWORD\s+0x1", "AlwaysInstallElevated -> msiexec SYSTEM"),
    (r"WRITABLE (\S+)", "service binary writable -> timpa + restart"),
    (r"(?i)unquoted", "unquoted service path -> taruh exe di path tanpa quote"),
    (r"(?i)DefaultPassword", "autologon password di registry"),
    (r"(?i)RealTimeProtectionEnabled\s+:\s+False", "Defender mati -> loader bebas"),
    (r"(?i)AMSIEnabled\s+:\s+False", "AMSI mati"),
]


def parse(path):
    text = open(path, encoding="utf-8", errors="ignore").read()
    hits = []
    for pat, why in INDICATORS:
        for m in re.finditer(pat, text, re.I):
            hits.append((why, text[max(0, m.start() - 60):m.end() + 60].replace("\n", " ")))
            break
    return hits


def run(a):
    log.banner("privesc windows")
    if a.parse:
        for f in a.parse:
            log.info(f"-- {f}")
            for why, ctx in parse(f):
                log.ok(why)
                log.raw(f"    {ctx[:180]}")
        return 0

    if a.out:
        open(a.out, "w", encoding="utf-8").write(PS1.strip() + "\n")
        log.ok(f"enumerator -> {a.out}")
        log.info("jalankan di target: powershell -ep bypass -f " + os.path.basename(a.out))
        log.info("lalu analisa di sini: privesc_win --parse hasil.txt")
    else:
        print(PS1)
    if a.hints:
        print()
        for _, why in INDICATORS:
            log.raw(f"  - {why}")
    return 0


def add_args(p):
    p.add_argument("--parse", nargs="*", default=None, help="file output untuk dianalisa")
    p.add_argument("--out", default="")
    p.add_argument("--hints", action="store_true")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="privesc_windows", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
