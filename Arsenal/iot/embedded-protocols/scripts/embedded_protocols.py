#!/usr/bin/env python3
"""embedded-protocols - MQTT and CoAP handshakes from scratch.

Builds a real MQTT CONNECT packet, reads CONNACK, and tests whether the broker
allows anonymous subscribe to '#'. CoAP GET is sent over UDP with a proper
message id. No client library required.
"""
import argparse
import os
import random
import socket
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

CONNACK = {0: "accepted", 1: "bad protocol", 2: "identifier rejected",
           3: "server unavailable", 4: "bad credentials", 5: "not authorized"}


def mqtt_string(s):
    b = s.encode()
    return struct.pack("!H", len(b)) + b


def mqtt_connect(client_id, username=None, password=None, keepalive=30):
    flags = 0x02                      # clean session
    payload = mqtt_string(client_id)
    if username:
        flags |= 0x80
        payload += mqtt_string(username)
    if password:
        flags |= 0x40
        payload += mqtt_string(password)
    var = mqtt_string("MQTT") + bytes([4]) + bytes([flags]) + struct.pack("!H", keepalive)
    body = var + payload
    remaining = len(body)
    enc = b""
    while True:
        byte = remaining % 128
        remaining //= 128
        if remaining:
            byte |= 0x80
        enc += bytes([byte])
        if not remaining:
            break
    return bytes([0x10]) + enc + body


def mqtt_subscribe(pkt_id=1, topic="#"):
    body = struct.pack("!H", pkt_id) + mqtt_string(topic) + bytes([0])
    return bytes([0x82]) + bytes([len(body)]) + body


def mqtt_probe(host, port, timeout, user, password):
    cid = "mred" + str(random.randint(1000, 9999))
    s = socket.create_connection((host, port), timeout=timeout)
    s.settimeout(timeout)
    s.sendall(mqtt_connect(cid, user, password))
    data = s.recv(8)
    if len(data) < 4:
        return {"error": "nol CONNACK"}
    code = data[3]
    out = {"connack": CONNACK.get(code, code)}
    if code == 0:
        s.sendall(mqtt_subscribe())
        s.settimeout(2)
        try:
            sub = s.recv(8)
            out["subscribe_allowed"] = sub[:1] == b"\x90" and (len(sub) < 5 or sub[4] == 0)
        except socket.timeout:
            out["subscribe_allowed"] = "timeout"
    s.close()
    return out


def coap_get(host, port, path, timeout):
    mid = random.randint(0, 65535)
    hdr = bytes([0x40, 0x01]) + struct.pack("!H", mid)
    opts = b"".join(bytes([0xB0 | len(seg)]) + seg.encode() for seg in
                    [p for p in path.strip("/").split("/") if p])
    pkt = hdr + opts
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    s.sendto(pkt, (host, port))
    try:
        data, _ = s.recvfrom(2048)
        return {"len": len(data), "code": data[1] if len(data) > 1 else None,
                "payload": data[4:120].decode("latin-1", "ignore")}
    except socket.timeout:
        return {"error": "timeout"}
    finally:
        s.close()


def run(a):
    log.banner("embedded protocols")
    if a.mqtt:
        port = a.port or 1883
        log.info(f"MQTT {a.host}:{port}")
        try:
            res = mqtt_probe(a.host, port, a.timeout, a.user, a.password)
            log.ok(f"{res}")
            if res.get("connack") == "accepted" and res.get("subscribe_allowed") is True:
                log.ok("anonymous subscribe '#' diterima -> seluruh topik terbaca")
                log.raw(f"    mosquitto_sub -h {a.host} -t '#' -v")
        except Exception as e:
            log.err(f"MQTT gagal: {e}")

    if a.coap:
        for port in (5683, 5684):
            res = coap_get(a.host, a.port or port, a.path or ".well-known/core", a.timeout)
            log.ok(f"CoAP {port}: {res}")
            if res.get("payload"):
                break

    if a.evidence:
        log.evidence(a.evidence, "embedded.jsonl", {"host": a.host})
    return 0


def add_args(p):
    p.add_argument("--host", required=True)
    p.add_argument("--port", type=int, default=0)
    p.add_argument("--mqtt", action="store_true")
    p.add_argument("--coap", action="store_true")
    p.add_argument("--user", default="")
    p.add_argument("--password", default="")
    p.add_argument("--path", default="")
    p.add_argument("--timeout", type=float, default=6)
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="embedded_protocols", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
