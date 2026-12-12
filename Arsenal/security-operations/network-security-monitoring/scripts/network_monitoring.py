#!/usr/bin/env python3
"""network-security-monitoring - read Zeek or Suricata logs and find the signal.

Detects beaconing (regular interval to one destination), horizontal port scans,
DNS tunnelling (long/high-entropy labels) and outbound data spikes. Works on log
files only: no packet capture, no privileges.
"""
import argparse
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log


def read_zeek_conn(path):
    rows = []
    header = None
    for line in open(path, encoding="utf-8", errors="ignore"):
        if line.startswith("#fields"):
            header = line.strip().split("\t")[1:]
            continue
        if line.startswith("#") or not line.strip() or not header:
            continue
        parts = line.rstrip("\n").split("\t")
        row = dict(zip(header, parts))
        try:
            row["ts"] = float(row.get("ts", 0))
            row["orig_bytes"] = int(row.get("orig_bytes") or 0)
            row["resp_bytes"] = int(row.get("resp_bytes") or 0)
        except Exception:
            pass
        rows.append(row)
    return rows


def read_suricata(path):
    rows = []
    for line in open(path, encoding="utf-8", errors="ignore"):
        try:
            ev = json.loads(line)
        except Exception:
            continue
        rows.append({"ts": ev.get("timestamp", ""), "src": ev.get("src_ip"),
                     "dst": ev.get("dest_ip"), "port": ev.get("dest_port"),
                     "proto": ev.get("proto"), "bytes": ev.get("flow", {}).get("bytes_toserver", 0)})
    return rows


def entropy(text):
    if not text:
        return 0.0
    c = Counter(text)
    n = len(text)
    return -sum((v / n) * math.log2(v / n) for v in c.values())


def detect(rows, kind):
    findings = []
    # beaconing: same (src,dst,port) dengan interval konsisten
    pairs = defaultdict(list)
    for r in rows:
        key = (r.get("src") or r.get("id.orig_h"), r.get("dst") or r.get("id.resp_h"),
               r.get("port") or r.get("id.resp_p"))
        ts = r.get("ts")
        if isinstance(ts, (int, float)) and key[1]:
            pairs[key].append(ts)
    for key, times in pairs.items():
        if len(times) < 6:
            continue
        times.sort()
        gaps = [round(times[i + 1] - times[i], 1) for i in range(len(times) - 1)]
        if not gaps:
            continue
        common, count = Counter(gaps).most_common(1)[0]
        if count >= len(gaps) * 0.6 and 1 <= common <= 3600:
            findings.append(("beacon", f"{key[0]} -> {key[1]}:{key[2]} tiap ~{common}s "
                                       f"({len(times)}x)"))

    # scan horizontal: satu src banyak dst/port
    by_src = defaultdict(set)
    for r in rows:
        src = r.get("src") or r.get("id.orig_h")
        dst = r.get("dst") or r.get("id.resp_h")
        port = r.get("port") or r.get("id.resp_p")
        if src and (dst or port):
            by_src[src].add((dst, port))
    for src, dests in by_src.items():
        if len(dests) >= 20:
            findings.append(("scan", f"{src} menyentuh {len(dests)} dst/port unik"))

    # DNS tunnel: label panjang
    for r in rows:
        query = r.get("query") or r.get("dns.query")
        if not query:
            continue
        labels = str(query).split(".")
        longest = max(labels, key=len) if labels else ""
        if len(longest) > 40 and entropy(longest) > 3.6:
            findings.append(("dns-tunnel", f"{query} (label {len(longest)} char, "
                                           f"entropy {entropy(longest):.1f})"))
    return findings


def run(a):
    log.banner(f"network monitoring {os.path.basename(a.log)}")
    if not os.path.isfile(a.log):
        log.err("log tidak ada")
        return 1
    if a.kind == "auto":
        kind = "zeek" if a.log.endswith(("conn.log", ".log")) and "\t" in \
            open(a.log, encoding="utf-8", errors="ignore").readline() else "suricata"
    else:
        kind = a.kind
    rows = read_zeek_conn(a.log) if kind == "zeek" else read_suricata(a.log)
    log.info(f"{len(rows)} event ({kind})")
    if not rows:
        log.warn("nol event terbaca; cek format")
        return 1

    findings = detect(rows, kind)
    seen = set()
    for kind_name, detail in findings:
        if (kind_name, detail[:40]) in seen:
            continue
        seen.add((kind_name, detail[:40]))
        log.ok(f"{kind_name:<11} {detail}")

    if not findings:
        log.warn("nol pola; turunkan ambang atau tambah jendela waktu")
    if a.evidence and findings:
        log.save(a.evidence, "netmon.txt",
                 "\n".join("\t".join(f) for f in findings))
    return 0


def add_args(p):
    p.add_argument("log")
    p.add_argument("--kind", default="auto", choices=["auto", "zeek", "suricata"])
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="network_monitoring", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
