"""Payload encoding: XOR, RC4, base64, gzip, PowerShell -enc, shellcode wrappers.
Used by loader/shellcode/evasion scripts. Ciphers here are for staging, not secrecy.
"""
import base64
import gzip
import hashlib
import random


def xor(data, key=0x5A):
    if isinstance(data, str):
        data = data.encode()
    if isinstance(key, int):
        key = bytes([key])
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def rc4(data, key):
    if isinstance(data, str):
        data = data.encode()
    if isinstance(key, str):
        key = key.encode()
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 0xFF
        S[i], S[j] = S[j], S[i]
    out = bytearray()
    i = j = 0
    for b in data:
        i = (i + 1) & 0xFF
        j = (j + S[i]) & 0xFF
        S[i], S[j] = S[j], S[i]
        out.append(b ^ S[(S[i] + S[j]) & 0xFF])
    return bytes(out)


def b64(data):
    return base64.b64encode(data.encode() if isinstance(data, str) else data).decode()


def gz(data):
    return gzip.compress(data.encode() if isinstance(data, str) else data)


def ps_enc(cmd):
    """PowerShell -EncodedCommand (UTF-16LE)."""
    return base64.b64encode(cmd.encode("utf-16-le")).decode()


def c_array(data, name="buf", per_line=12):
    """Emit a C unsigned char array for a loader."""
    lines = []
    for i in range(0, len(data), per_line):
        chunk = ", ".join(f"0x{b:02x}" for b in data[i:i + per_line])
        lines.append("    " + chunk + ",")
    return f"unsigned char {name}[] = {{\n" + "\n".join(lines) + "\n};"


def keygen(n=16):
    return "".join(random.choice("abcdef0123456789") for _ in range(n))


ENCODERS = {
    "base64": lambda d: b64(d),
    "base64url": lambda d: b64(d).replace("+", "-").replace("/", "_").rstrip("="),
    "hex": lambda d: (d.encode() if isinstance(d, str) else d).hex(),
    "gzip-base64": lambda d: b64(gz(d)),
    "rc4-base64": lambda d: b64(rc4(d, "mred-key")),
    "xor-hex": lambda d: xor(d).hex(),
}


def encode(data, mode):
    if mode not in ENCODERS:
        raise SystemExit(f"encoder tidak dikenal: {mode}; pilihan: {', '.join(ENCODERS)}")
    return ENCODERS[mode](data)


def encrypt_file(path, out, key, mode="rc4"):
    data = open(path, "rb").read()
    blob = rc4(data, key) if mode == "rc4" else xor(data, 0x5A)
    open(out, "wb").write(blob)
    return {"in": path, "out": out, "in_sha256": hashlib.sha256(data).hexdigest(),
            "out_size": len(blob), "mode": mode}
