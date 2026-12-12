#!/usr/bin/env python3
"""gen-usage - write the step-by-step usage tutorial into every skill.

For each executable skill it reads the script's real --help output and its
docstring, then writes a tutorial block between markers in the owning SKILL.md:

  <!-- usage:start --> ... <!-- usage:end -->

Idempotent: re-running replaces the block instead of appending. The tutorial is
generated from the code, so options can never drift out of date.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "tools", "lib")
START = "<!-- usage:start -->"
END = "<!-- usage:end -->"
INTRO = ("**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi\n"
         "eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau\n"
         "Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat\n"
         "`mred.sysinfo`.")


def scripts():
    for dirpath, dirs, files in os.walk(os.path.join(ROOT, "Arsenal")):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        if os.path.basename(dirpath) != "scripts":
            continue
        for f in sorted(files):
            if f.endswith(".py") and not f.startswith("_"):
                yield os.path.join(dirpath, f)


def docstring(src):
    m = re.search(r'"""(.*?)"""', src, re.S)
    return (m.group(1).strip() if m else "").strip()


def help_output(path):
    env = dict(os.environ, PYTHONPATH=LIB)
    try:
        r = subprocess.run([sys.executable, path, "--help"], capture_output=True,
                           timeout=20, env=env, text=True)
        return r.stdout or r.stderr
    except Exception as e:
        return f"(help gagal: {e})"


def parse_options(helptext):
    """Opsi argparse, termasuk deskripsi yang terlipat ke baris berikutnya."""
    opts = []
    lines = helptext.splitlines()
    i = 0
    while i < len(lines):
        s = lines[i].rstrip()
        m = re.match(r"\s+(?:(-[a-zA-Z], )?)(--[\w\-]+)((?: [A-Z\{][^ ]*)?)\s{2,}(.*)", s)
        if m:
            flag = m.group(2) + ((" " + m.group(3).strip()) if m.group(3).strip() else "")
            desc = m.group(4).strip()
            j = i + 1
            while not desc and j < len(lines) and lines[j].startswith(" " * 20):
                desc = lines[j].strip()
                j += 1
            opts.append((flag, desc))
            i = j
            continue
        # opsi tanpa deskripsi sama sekali, lanjutan di baris berikut
        m2 = re.match(r"\s+(--[\w\-]+)((?: [A-Z\{][^ ]*)?)$", s)
        if m2:
            flag = m2.group(1) + ((" " + m2.group(2).strip()) if m2.group(2).strip() else "")
            desc = ""
            if i + 1 < len(lines) and lines[i + 1].startswith(" " * 20):
                desc = lines[i + 1].strip()
            opts.append((flag, desc or "—"))
        i += 1
    return opts


EXAMPLES = {
    "url": "'https://target.tld/item?id=1'",
    "domain": "target.tld",
    "host": "10.0.0.5",
    "binary": "/bin/ls",
    "file": "/path/to/file",
    "image": "memory.raw",
    "log": "access.log",
    "token": "'eyJhbGciOi...'",
    "username": "torvalds",
    "path": "./app",
    "root": ".",
    "apk": "app.apk",
    "user_field": "name",
}


def example_command(usage_text, alias, opts=None):
    """Bangun contoh yang bisa langsung dijalankan dari blok usage argparse."""
    tokens = (usage_text or "").replace("\n", " ").split()
    if tokens and tokens[0].lower() == "usage:":
        tokens = tokens[1:]
    if tokens:
        tokens = tokens[1:]          # buang nama program
    required, depth = [], 0
    for t in tokens:
        depth += t.count("[") - t.count("]")
        if depth > 0 or t.startswith("-") or t.startswith("[") or t.endswith("]"):
            continue
        if re.fullmatch(r"[a-z_][a-z0-9_]*", t):
            required.append(t)
    if required:
        parts = [EXAMPLES.get(t, f"<{t}>") for t in required]
        return f"python3 tools/muse-run.py {alias} " + " ".join(parts)

    # alat berbasis flag: pakai opsi pertama yang bukan --help
    for flag, _ in (opts or []):
        if flag.startswith("--help") or flag == "-h, --help":
            continue
        name = flag.split()[0]
        meta = flag[len(name):].strip()
        value = ""
        if meta:
            key = meta.lower()
            value = " " + ("'https://target.tld'" if "url" in key
                            else "target.tld" if "domain" in key
                            else "10.0.0.5" if "host" in key
                            else "1")
        return f"python3 tools/muse-run.py {alias} {name}{value}"
    return f"python3 tools/muse-run.py {alias} --help"


def alias_for(path):
    base = os.path.basename(path)[:-3]
    return base.replace("offensive_", "").replace("_", "-")


def build_block(path, cat, skill, help_text=None, intro=True):
    src = open(path, encoding="utf-8").read()
    doc = docstring(src)
    first_para = " ".join(doc.split("\n\n")[0].split()) if doc else "alat skill ini"
    alias = alias_for(path)
    help_text = help_text if help_text is not None else help_output(path)
    opts = parse_options(help_text)
    syn = ""
    for line in help_text.splitlines():
        if line.strip().startswith("usage:"):
            syn = line.strip()
            continue
        if syn and line.startswith(" " * 4) and not syn.endswith("\n\n"):
            syn += " " + line.strip()
        elif syn:
            break

    opt_rows = "\n".join(f"| `{o}` | {d} |" for o, d in opts) if opts else "| — | — |"

    return f"""{START}
## Paket skrip — cara pakai

{first_para}

{INTRO if intro else ''}

Berkas alat: `scripts/{os.path.basename(path)}`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py {alias} --help
```

Sinopsis: `{syn or alias}`

### Langkah 2 — jalankan dari root repo

```bash
{example_command(syn, alias, opts)}
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py {alias} --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
{opt_rows}

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |

{END}"""


def write_block(md_path, block):
    if os.path.isfile(md_path):
        text = open(md_path, encoding="utf-8").read()
    else:
        text = ""
    if START in text and END in text:
        head = text.split(START)[0]
        tail = text.split(END, 1)[1]
        new = head.rstrip() + "\n\n" + block + tail
    else:
        # buang blok lama (format singkat) kalau ada, lalu tambahkan yang baru
        text = re.sub(r"\n## Paket skrip \(Muse-Red\).*?(?=\n## |\Z)", "", text,
                      flags=re.S)
        new = text.rstrip() + "\n\n" + block + "\n"
    open(md_path, "w", encoding="utf-8").write(new)


def main():
    from concurrent.futures import ThreadPoolExecutor
    paths = list(scripts())
    with ThreadPoolExecutor(max_workers=8) as ex:
        helps = list(ex.map(help_output, paths))
    groups = {}
    for path, help_text in zip(paths, helps):
        skill_dir = os.path.dirname(os.path.dirname(path))
        md = os.path.join(skill_dir, "SKILL.md")
        groups.setdefault((md, skill_dir), []).append((path, help_text))

    count = 0
    for (md, skill_dir), items in groups.items():
        cat = os.path.relpath(skill_dir, os.path.join(ROOT, "Arsenal")).split(os.sep)[0]
        parts = []
        for i, (path, help_text) in enumerate(items):
            block = build_block(path, cat, os.path.basename(skill_dir), help_text,
                                intro=(i == 0))
            parts.append(block.replace(START, "").replace(END, "").strip())
        combined = START + "\n" + "\n\n" + "\n\n".join(parts) + "\n" + END
        write_block(md, combined)
        count += 1
        print(f"usage -> {os.path.relpath(md, ROOT)} ({len(items)} script)")
    print(f"\n{count} skill mendapat tutorial")
    return 0


if __name__ == "__main__":
    sys.exit(main())
