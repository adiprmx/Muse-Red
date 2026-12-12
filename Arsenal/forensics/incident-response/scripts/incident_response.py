#!/usr/bin/env python3
"""incident-response - build the first-hour picture.

Collects a timeline from file mtimes, summarises auth failures, running
processes, listening sockets, cron entries and recently modified binaries, then
writes a Markdown incident sheet you can hand to a responder.
"""
import argparse
import os
import sys
from datetime import datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, sysinfo

WATCH = ["/etc", "/var/spool/cron", "/tmp",  # compat: allow (path yang diawasi, bukan temp)
         "/dev/shm", "/root", "/home"]


def recent(paths, since, max_items=40):
    out = []
    for base in paths:
        if not os.path.isdir(base):
            continue
        for dirpath, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in ("node_modules", ".git", "proc")]
            for f in files:
                p = os.path.join(dirpath, f)
                try:
                    st = os.stat(p)
                except Exception:
                    continue
                if st.st_mtime >= since:
                    out.append((datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
                                st.st_size, p))
    return sorted(out, reverse=True)[:max_items]


def auth_failures(limit=400):
    out = []
    for path in ("/var/log/auth.log", "/var/log/secure"):
        if not os.path.isfile(path):
            continue
        try:
            lines = open(path, encoding="utf-8", errors="ignore").readlines()[-limit:]
        except Exception:
            continue
        fails = [l.strip() for l in lines
                 if "Failed password" in l or "authentication failure" in l
                 or "Invalid user" in l]
        out += fails[-20:]
    return out


def run(a):
    log.banner("incident response")
    now = datetime.now().timestamp()
    since = now - a.hours * 3600
    sheet = [f"# Incident sheet — {datetime.now().isoformat(timespec='seconds')}",
             f"\nhost: {sysinfo.hostname()}  platform: {sysinfo.PLATFORM} "
             f"{sysinfo.arch()}  window: {a.hours}h", ""]

    procs = sysinfo.out("ps aux --sort=-%cpu 2>/dev/null | head -15", timeout=15)
    ports = sysinfo.out("ss -lntup 2>/dev/null | head -20 || netstat -lntp 2>/dev/null | head -20",
                        timeout=15)
    cron = sysinfo.out("ls -la /etc/cron* 2>/dev/null; crontab -l 2>/dev/null", timeout=10)
    users = sysinfo.out("awk -F: '$3>=1000 && $3<65534 {print $1,$3,$7}' /etc/passwd 2>/dev/null",
                        timeout=10)

    for title, body in (("proses teratas", procs), ("port listen", ports),
                        ("cron", cron), ("user biasa", users)):
        log.ok(title)
        print("\n".join(body.splitlines()[:10]) if body else "    (kosong)")
        sheet += [f"## {title}", "```", body or "(kosong)", "```", ""]

    log.ok(f"file berubah dalam {a.hours} jam")
    changed = recent(WATCH, since, a.max_items)
    for ts, size, p in changed[: a.max_items]:
        log.raw(f"    {ts}  {size:>9}b  {p}")
    sheet += ["## file berubah", "```"] + [f"{t} {s} {p}" for t, s, p in changed] + ["```", ""]

    fails = auth_failures()
    if fails:
        log.ok(f"{len(fails)} kegagalan auth terakhir")
        for f in fails[:8]:
            log.raw("    " + f[:140])
        sheet += ["## auth gagal", "```"] + fails + ["```", ""]

    suid = sysinfo.out("find / -perm -4000 -type f 2>/dev/null | head -25", timeout=30)
    if suid:
        log.ok("SUID")
        for l in suid.splitlines()[:10]:
            log.raw("    " + l)
        sheet += ["## SUID", "```", suid, "```", ""]

    if a.out:
        open(a.out, "w").write("\n".join(sheet))
        log.ok(f"sheet -> {a.out}")
    if a.evidence:
        log.evidence(a.evidence, "ir.jsonl",
                     {"host": sysinfo.hostname(), "changed": len(changed),
                      "auth_fails": len(fails)})
    return 0


def add_args(p):
    p.add_argument("--hours", type=int, default=24)
    p.add_argument("--max-items", type=int, default=30)
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="incident_response", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
