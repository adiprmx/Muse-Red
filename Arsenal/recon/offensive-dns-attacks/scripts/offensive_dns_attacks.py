#!/usr/bin/env python3
"""offensive-dns-attacks - DNS as an attack surface.

Zone transfer (AXFR over TCP), NSEC zone walking, dangling-CNAME subdomain
takeover detection with service fingerprints, and wildcard detection.
Pure stdlib DNS: no dnspython, no dig.
"""
import argparse
import os
import random
import socket
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net

QT = {"A": 1, "NS": 2, "CNAME": 5, "SOA": 6, "TXT": 16, "AXFR": 252, "NSEC": 47,
      "AAAA": 28, "MX": 15}

TAKEOVER = {
    "herokuapp.com": "No such app",
    "s3.amazonaws.com": "NoSuchBucket",
    "github.io": "There isn't a GitHub Pages site here",
    "azurewebsites.net": "404 Web Site not found",
    "cloudfront.net": "Bad request",
    "fastly.net": "Fastly error: unknown domain",
    "surge.sh": "project not found",
    "bitbucket.io": "Repository not found",
    "readme.io": "Project doesnt exist",
    "zendesk.com": " Help Center Closed",
    "pantheonsite.io": "The gods are wise",
    "trafficmanager.net": "not found",
    "wordpress.com": "doesn't exist",
    "unbounce.com": "The requested URL was not found",
    "ghost.io": "Domain not configured",
    "teamwork.com": "Oops - nothing here",
    "ngrok.io": "Tunnel not found",
    "myshopify.com": "Sorry, this shop is currently unavailable",
}


def encode_name(name):
    out = b""
    for label in name.strip(".").split("."):
        out += bytes([len(label)]) + label.encode()
    return out + b"\x00"


def build_query(name, qtype, qid=None):
    qid = qid if qid is not None else random.randint(0, 65535)
    header = struct.pack("!HHHHHH", qid, 0x0100, 1, 0, 0, 0)
    return header + encode_name(name) + struct.pack("!HH", QT[qtype], 1), qid


def udp_query(server, name, qtype="A", timeout=4):
    try:
        pkt, qid = build_query(name, qtype)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(timeout)
        s.sendto(pkt, (server, 53))
        data, _ = s.recvfrom(4096)
        s.close()
        return data
    except Exception:
        return b""


def tcp_query(server, name, qtype="AXFR", timeout=8):
    try:
        pkt, qid = build_query(name, qtype)
        s = socket.create_connection((server, 53), timeout=timeout)
        s.settimeout(timeout)
        s.sendall(struct.pack("!H", len(pkt)) + pkt)
        buf = b""
        while True:
            head = s.recv(2)
            if len(head) < 2:
                break
            ln = struct.unpack("!H", head)[0]
            chunk = b""
            while len(chunk) < ln:
                piece = s.recv(ln - len(chunk))
                if not piece:
                    break
                chunk += piece
            buf += chunk
            if len(buf) > 60000:
                break
        s.close()
        return buf
    except Exception:
        return b""


def skip_name(data, off):
    while off < len(data):
        l = data[off]
        if l == 0:
            return off + 1
        if l & 0xC0 == 0xC0:
            return off + 2
        off += 1 + l
    return off


def parse_rr(data, off, out):
    start = off
    off = skip_name(data, off)
    if off + 10 > len(data):
        return len(data)
    rtype, rclass, ttl, rdlen = struct.unpack("!HHIH", data[off:off + 10])
    off += 10
    rdata = data[off:off + rdlen]
    if rtype == QT["CNAME"]:
        out.append(("CNAME", read_name(data, off)))
    elif rtype == QT["NS"]:
        out.append(("NS", read_name(data, off)))
    elif rtype == QT["A"] and rdlen == 4:
        out.append(("A", ".".join(str(b) for b in rdata)))
    elif rtype == QT["NSEC"]:
        out.append(("NSEC", read_name(data, off)))
    elif rtype == QT["TXT"]:
        txt = rdata[1:1 + rdata[0]] if rdata else b""
        out.append(("TXT", txt.decode("utf-8", "ignore")))
    return off + rdlen


def read_name(data, off):
    labels = []
    jumps = 0
    while off < len(data) and jumps < 10:
        l = data[off]
        if l == 0:
            break
        if l & 0xC0 == 0xC0:
            ptr = struct.unpack("!H", data[off:off + 2])[0] & 0x3FFF
            sub = read_name(data, ptr)
            if sub:
                labels.append(sub)
            break
        labels.append(data[off + 1:off + 1 + l].decode("utf-8", "ignore"))
        off += 1 + l
        jumps += 1
    return ".".join(labels)


def records(data):
    out = []
    if len(data) < 12:
        return out
    an = struct.unpack("!H", data[6:8])[0]
    off = 12
    off = skip_name(data, off) + 4
    for _ in range(an):
        try:
            off = parse_rr(data, off, out)
        except Exception:
            break
    return out


def axfr(domain, nameserver=None, timeout=8):
    ns = nameserver
    if not ns:
        for kind, val in records(udp_query("8.8.8.8", domain, "NS")):
            if kind == "NS":
                ns = socket.gethostbyname(val) if not val.replace(".", "").isdigit() else val
                break
    if not ns:
        log.err("tidak bisa menemukan nameserver")
        return []
    log.info(f"AXFR {domain} @ {ns}")
    data = tcp_query(ns, domain, "AXFR", timeout)
    recs = records(data)
    if not recs:
        log.warn("zone transfer ditolak")
    else:
        log.ok(f"zone transfer BERHASIL: {len(recs)} record")
        for kind, val in recs[:60]:
            log.raw(f"    {kind:<6} {val}")
    return recs


def nsec_walk(domain, nameserver, timeout=6):
    """NSEC walk: query NSEC untuk domain, ikuti 'next name' sampai kembali."""
    log.info(f"NSEC walk pada {nameserver}")
    seen, cur = [], domain
    for _ in range(200):
        data = udp_query(nameserver, cur, "NSEC", timeout)
        recs = [v for k, v in records(data) if k == "NSEC"]
        if not recs:
            break
        nxt = recs[0]
        if nxt in seen:
            break
        seen.append(nxt)
        log.raw(f"    {nxt}")
        cur = nxt
    if not seen:
        log.warn("NSEC walk tidak menghasilkan (DNSSEC tidak aktif / NSEC3)")
    return seen


def cname_chain(host):
    chain = []
    cur = host
    for _ in range(6):
        data = udp_query("8.8.8.8", cur, "CNAME")
        targets = [v for k, v in records(data) if k == "CNAME"]
        if not targets:
            break
        cur = targets[0]
        chain.append(cur)
    return chain


def takeover_check(hosts, timeout=10):
    log.info(f"cek dangling CNAME: {len(hosts)} host")

    def one(h):
        chain = cname_chain(h)
        if not chain:
            return None
        tail = chain[-1].lower()
        for svc, sig in TAKEOVER.items():
            if tail.endswith(svc) or svc in tail:
                r = net.get(f"http://{h}/", timeout=timeout)
                body = r.text[:4000]
                if sig.lower() in body.lower() or (r.status in (404, 403) and not body.strip()):
                    return h, " -> ".join(chain), svc, r.status, sig
                return h, " -> ".join(chain), svc, r.status, "belum terverifikasi"
        return None

    hits = [x for x in net.pmap(one, hosts, workers=8) if x]
    for h, chain, svc, status, sig in hits:
        log.ok(f"{h}\n    chain: {chain}\n    service: {svc} status={status} sig={sig}")
    if not hits:
        log.warn("nol CNAME menggantung terdeteksi")
    return hits


def run(a):
    log.banner("dns attacks")
    if a.axfr:
        recs = axfr(a.axfr, a.ns, a.timeout)
        if a.evidence and recs:
            log.save(a.evidence, f"axfr-{a.axfr}.txt",
                     "\n".join(f"{k}\t{v}" for k, v in recs))
        return 0
    if a.nsec:
        names = nsec_walk(a.nsec, a.ns or socket.gethostbyname(a.nsec), a.timeout)
        if a.evidence and names:
            log.save(a.evidence, "nsec.txt", "\n".join(names))
        return 0
    if a.takeover:
        hosts = log.read_list(a.takeover)
        hits = takeover_check(hosts, a.timeout)
        if a.evidence and hits:
            log.save(a.evidence, "takeover.txt",
                     "\n".join("\t".join(map(str, h)) for h in hits))
        return 0
    log.err("pakai --axfr DOMAIN | --nsec DOMAIN | --takeover FILE")
    return 1


def add_args(p):
    p.add_argument("--axfr", default="", metavar="DOMAIN")
    p.add_argument("--nsec", default="", metavar="DOMAIN")
    p.add_argument("--takeover", default="", metavar="HOSTFILE")
    p.add_argument("--ns", default="", help="nameserver IP (opsional)")
    p.add_argument("--timeout", type=float, default=8)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_dns_attacks", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
