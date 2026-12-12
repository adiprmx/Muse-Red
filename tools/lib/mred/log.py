"""Console output + tamper-evident evidence log for Arsenal scripts."""
import hashlib
import json
import os
import sys
from datetime import datetime

_COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
_C = {"g": "\033[32m", "y": "\033[33m", "r": "\033[31m", "c": "\033[36m",
      "m": "\033[35m", "d": "\033[2m", "x": "\033[0m"}


def _c(code, s):
    return f"{code}{s}{_C['x']}" if _COLOR else s


def banner(t):
    print(_c(_C["m"], f"\n== {t} " + "=" * max(0, 56 - len(t))))


def info(m):
    print(_c(_C["c"], "[*] ") + str(m))


def ok(m):
    print(_c(_C["g"], "[+] ") + str(m))


def warn(m):
    print(_c(_C["y"], "[!] ") + str(m))


def err(m):
    print(_c(_C["r"], "[-] ") + str(m), file=sys.stderr)


def raw(m):
    print(m)


def table(rows, headers):
    if not rows:
        return
    cols = list(zip(headers, *rows))
    w = [max(len(str(x)) for x in c) for c in cols]
    print("  ".join(str(h).ljust(x) for h, x in zip(headers, w)))
    print(_c(_C["d"], "  ".join("-" * x for x in w)))
    for r in rows:
        print("  ".join(str(v).ljust(x) for v, x in zip(r, w)))


def _now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def evidence(dirpath, name, record):
    """Append one JSONL line. Every finding must land here to count."""
    os.makedirs(dirpath, exist_ok=True)
    path = os.path.join(dirpath, name)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": _now(), **record}, ensure_ascii=False) + "\n")
    return path


def save(dirpath, name, text):
    os.makedirs(dirpath, exist_ok=True)
    path = os.path.join(dirpath, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")
    return path


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_list(path):
    out = []
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                out.append(line)
    return out
