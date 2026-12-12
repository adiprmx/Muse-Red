#!/usr/bin/env python3
"""offensive-network-attacks - service fingerprinting and attack planning.

Live probes for the services that matter on an internal network: SMB2 (dialect
and signing), LDAP anonymous bind, RDP protocol select, MSSQL pre-login version.
Also emits the relay/MITM plan for the environment it finds.
"""
import argparse
import os
import socket
import ssl
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log, net


def smb2_negotiate(host, timeout=5):
    # SMB2 NEGOTIATE dengan dialect 0x0202..0x0311
    header = b"\xfeSMB" + struct.pack("<HH", 64, 1) + struct.pack("<I", 0) + \
             struct.pack("<H", 0) + struct.pack("<H", 1) + struct.pack("<I", 0) + \
             struct.pack("<Q", 0) + struct.pack("<Q", 0) + struct.pack("<Q", 0) + \
             struct.pack("<Q", 0)
    body = struct.pack("<HH", 36, 3) + struct.pack("<H", 0x0202) + \
           struct.pack("<H", 0x0210) + struct.pack("<H", 0x0300) + \
           struct.pack("<H", 0x0302) + struct.pack("<H", 0x0311) + \
           b"\x00" * 8 + struct.pack("<I", 0)
    packet = struct.pack(">I", len(header) + len(body)) + header + body
    try:
        s = socket.create_connection((host, 445), timeout=timeout)
        s.sendall(packet)
        data = s.recv(4096)
        s.close()
    except Exception as e:
        return None, str(e)
    if b"\xfeSMB" not in data:
        return None, "bukan SMB2"
    dialect = struct.unpack("<H", data[72:74])[0] if len(data) > 74 else 0
    security = struct.unpack("<H", data[70:72])[0] if len(data) > 72 else 0
    signing = bool(security & 0x0001)
    required = bool(security & 0x0002)
    return {"dialect": f"0x{dialect:04x}", "signing": signing,
            "signing_required": required}, None


def ldap_anon(host, timeout=5):
    """Anonymous bind: hasil 0 = sukses, 49 = invalid creds = anonymous ditolak."""
    # LDAPMessage { messageID 1, bindRequest version3 name="" simple "" }
    bind = b"\x02\x01\x01" + b"\x60\x07" + b"\x02\x01\x03" + b"\x04\x00" + b"\x80\x00"
    msg = b"\x30" + bytes([len(bind)]) + bind
    try:
        s = socket.create_connection((host, 389), timeout=timeout)
        s.sendall(msg)
        data = s.recv(1024)
        s.close()
    except Exception as e:
        return None, str(e)
    # cari resultCode di bindResponse
    if b"\x61" in data:
        idx = data.find(b"\x0a\x01")
        code = data[idx + 2] if idx > 0 and len(data) > idx + 2 else -1
        return {"anonymous": code == 0, "result": code}, None
    return None, "balasan tidak dikenal"


def rdp_check(host, timeout=5):
    """X.224 connection request; balasan memilih protokol (TLS/CredSSP)."""
    req = bytes.fromhex("030000130ee000000000000100080003000000")
    try:
        s = socket.create_connection((host, 3389), timeout=timeout)
        s.sendall(req)
        data = s.recv(1024)
        s.close()
    except Exception as e:
        return None, str(e)
    proto = struct.unpack("<I", data[15:19])[0] if len(data) >= 19 else 0
    names = {0: "standard RDP", 1: "TLS", 2: "CredSSP", 8: "HYBRID", 11: "HYBRID_EX"}
    return {"protocol": names.get(proto, f"0x{proto:x}"), "nla": proto in (2, 8, 11)}, None


def mssql_prelogin(host, timeout=5):
    body = bytes.fromhex("0000000000000000000000000000000000000000000000000000")
    header = bytes([0x12, 0x01, 0x00, len(body) + 8, 0x00, 0x00, 0x01, 0x00])
    try:
        s = socket.create_connection((host, 1433), timeout=timeout)
        s.sendall(header + body)
        data = s.recv(1024)
        s.close()
    except Exception as e:
        return None, str(e)
    ver = data[27:31] if len(data) > 31 else b""
    return {"raw": ver.hex(), "size": len(data)}, None


PROBES = {"smb": (445, smb2_negotiate), "ldap": (389, ldap_anon),
          "rdp": (3389, rdp_check), "mssql": (1433, mssql_prelogin)}


def run(a):
    log.banner(f"network {a.host}")
    host = a.host
    results = {}

    for name, (port, fn) in PROBES.items():
        if a.only and name not in a.only:
            continue
        if not net.tcp(host, port, timeout=a.timeout):
            log.info(f"{name:<8} port {port} tertutup")
            continue
        info, err = fn(host, a.timeout)
        if err:
            log.warn(f"{name:<8} {err}")
            continue
        log.ok(f"{name:<8} {info}")
        results[name] = info

    print()
    if "smb" in results and not results["smb"]["signing_required"]:
        log.ok("SMB signing TIDAK wajib -> NTLM relay mungkin")
        log.raw("    sudo responder -I eth0 -wd")
        log.raw(f"    sudo impacket-ntlmrelayx -tf targets.txt -smb2support -t ldaps://{host}")
    if "ldap" in results and results["ldap"]["anonymous"]:
        log.ok("LDAP anonymous bind berhasil -> dump direktori")
        log.raw(f"    ldapsearch -x -H ldap://{host} -b 'dc=corp,dc=local'")
    if "rdp" in results and not results["rdp"]["nla"]:
        log.ok("RDP tanpa NLA -> BlueKeep-adjacent, cek patch level")
    if "mssql" in results:
        log.raw("    nxc mssql %s -u sa -p '' --local-auth" % host)

    log.info("rencana MITM internal: ARP spoof -> responder -> relay ke LDAP/SMB")
    if a.evidence and results:
        log.evidence(a.evidence, "network.jsonl", {"host": host, "services": results})
    return 0


def add_args(p):
    p.add_argument("host")
    p.add_argument("--only", nargs="*", default=None)
    p.add_argument("--timeout", type=float, default=6)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="offensive_network", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
