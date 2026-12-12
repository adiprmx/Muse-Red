#!/usr/bin/env python3
"""grpc-security-testing - detect the service, list methods, test auth.

Sends the HTTP/2 connection preface and SETTINGS to confirm a gRPC endpoint,
tries the health and reflection services, probes whether the server answers
without a token, and hands off to grpcurl when it is installed.
"""
import argparse
import os
import shutil
import socket
import ssl
import struct
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

PREFACE = b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n"


def h2_settings():
    return struct.pack("!I", 0) + bytes([0x04, 0x00, 0x00, 0x00, 0x00])  # empty SETTINGS


def connect(host, port, tls, timeout):
    s = socket.create_connection((host, port), timeout=timeout)
    if tls:
        ctx = ssl.create_default_context()
        ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE
        ctx.set_alpn_protocols(["h2"])
        s = ctx.wrap_socket(s, server_hostname=host)
    s.settimeout(timeout)
    return s


def probe_h2(host, port, tls, timeout):
    try:
        s = connect(host, port, tls, timeout)
        s.sendall(PREFACE + h2_settings())
        data = s.recv(4096)
        s.close()
    except Exception as e:
        return None, str(e)
    if not data:
        return None, "nol balasan"
    frame_type = data[3] if len(data) > 3 else 0
    return {"frame_type": frame_type,
            "settings": frame_type == 0x04,
            "alpn": "h2"}, None


def grpc_web_probe(url, service, method, timeout):
    """grpc-web butuh framing: 1 byte flag + 4 byte length + payload."""
    payload = b"\x00" * 0  # empty HealthCheckRequest
    body = b"\x00" + struct.pack("!I", len(payload)) + payload
    import urllib.request
    req = urllib.request.Request(f"{url}/{service}/{method}", data=body, method="POST",
                                 headers={"Content-Type": "application/grpc-web+proto",
                                          "X-Grpc-Web": "1",
                                          "Accept": "application/grpc-web+proto"})
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
        return r.status, r.headers.get("grpc-status"), r.read(200)
    except Exception as e:
        code = getattr(e, "code", None)
        return code, None, str(e)[:120]


def grpcurl(host, port, tls, timeout):
    exe = shutil.which("grpcurl")
    if not exe:
        return None
    target = f"{host}:{port}"
    cmd = [exe, target, "list"] if tls else [exe, "-plaintext", target, "list"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return (r.stdout + r.stderr).strip()[:2000]
    except Exception as e:
        return f"error: {e}"


def run(a):
    log.banner(f"grpc {a.host}")
    tls = a.tls
    info, err = probe_h2(a.host, a.port, tls, a.timeout)
    if err:
        log.err(f"bukan HTTP/2: {err}")
        return 1
    log.ok(f"HTTP/2 aktif (frame pertama type={info['frame_type']})")

    base = f"{'https' if tls else 'http'}://{a.host}:{a.port}"
    for svc, meth in (("grpc.health.v1.Health", "Check"),
                      ("grpc.reflection.v1alpha.ServerReflection", "ServerReflectionInfo")):
        status, gstatus, body = grpc_web_probe(base, svc, meth, a.timeout)
        log.ok(f"{svc}/{meth} -> http={status} grpc-status={gstatus} {str(body)[:60]}")
        if status == 200 and gstatus in (None, "0"):
            log.ok("  service menjawab tanpa token -> cek auth")

    out = grpcurl(a.host, a.port, tls, a.timeout * 4)
    if out:
        log.ok("grpcurl list")
        for line in out.splitlines()[:20]:
            log.raw("    " + line)
    else:
        log.info("grpcurl tidak ada; install: go install github.com/fullstorydev/grpcurl/cmd/grpcurl@latest")
        log.raw(f"    grpcurl -plaintext {a.host}:{a.port} list")
        log.raw(f"    grpcurl -plaintext {a.host}:{a.port} describe <service>")

    if a.evidence:
        log.evidence(a.evidence, "grpc.jsonl", {"host": a.host, "tls": tls})
    return 0


def add_args(p):
    p.add_argument("--host", required=True)
    p.add_argument("--port", type=int, default=443)
    p.add_argument("--tls", action="store_true", help="pakai TLS/ALPN h2")
    p.add_argument("--timeout", type=float, default=8)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="grpc_security", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
