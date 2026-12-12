#!/usr/bin/env python3
"""fuzzing-harness-engineering - generate harnesses that actually build.

From a C function signature or a seed file it writes an AFL++ harness, a
libFuzzer harness, and an Atheris (Python) harness, plus the compile lines for
each. The templates are real; fill the one call site and the harness runs.
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

AFL = r'''/* afl harness: afl-clang-fast -o fuzz fuzz.c target.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

{include}

int main(void) {{
    char buf[1 << 16];
    ssize_t n = read(0, buf, sizeof(buf) - 1);
    if (n <= 0) return 0;
    buf[n] = 0;
    {call}
    return 0;
}}
'''

LIBFUZZER = r'''/* libFuzzer: clang -fsanitize=fuzzer,address -o fuzz fuzz.c target.c */
#include <stdint.h>
#include <stddef.h>
#include <string.h>

{include}

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {{
    if (size < {min_len} || size > {max_len}) return 0;
    char buf[{max_len} + 1];
    memcpy(buf, data, size < {max_len} ? size : {max_len});
    buf[size < {max_len} ? size : {max_len}] = 0;
    {call}
    return 0;
}}
'''

ATHERIS = r'''#!/usr/bin/env python3
"""atheris harness: python3 fuzz_py.py -max_total_time=60"""
import atheris
import sys
{imports}

def TestOneInput(data: bytes) -> None:
    fdp = atheris.FuzzedDataProvider(data)
    {py_call}

if __name__ == "__main__":
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()
'''

STDIN_README = """# Cara pakai harness

1. Isi satu baris `{call}` dengan pemanggilan fungsi target.
2. Seed corpus: masukkan input valid ke `corpus/`.
3. Jalankan:

```bash
# AFL++
afl-clang-fast -o fuzz fuzz.c target.c
mkdir -p out corpus && echo "seed" > corpus/1
afl-fuzz -i corpus -o out -- ./fuzz @@

# libFuzzer
clang -fsanitize=fuzzer,address -o fuzz lf.c target.c
./fuzz corpus/

# Atheris
pip install atheris && python3 fuzz_py.py -max_total_time=120
```

4. Triage crash: `python3 tools/muse-run.py bug-identification out/crashes`
"""


def guess_signature(header_path):
    """Ambil kandidat fungsi target dari header."""
    if not header_path or not os.path.isfile(header_path):
        return []
    text = open(header_path, encoding="utf-8", errors="ignore").read()
    fns = []
    for m in re.finditer(r"^\s*(?:[A-Za-z_][\w \*]+)\s+([a-z_]\w*)\s*\(([^;{]*)\)\s*;",
                         text, re.M):
        name, args = m.group(1), m.group(2)
        if args.strip() in ("void", ""):
            continue
        fns.append((name, args.strip()))
    return fns[:15]


def run(a):
    log.banner("fuzzing harness")
    out = a.out or "."
    os.makedirs(out, exist_ok=True)

    include = f'#include "{os.path.basename(a.header)}"' if a.header else "/* #include \"target.h\" */"
    call = a.call or "target(buf);"

    files = {
        "fuzz_afl.c": AFL.format(include=include, call=call),
        "fuzz_libfuzzer.c": LIBFUZZER.format(include=include, call=call,
                                            min_len=a.min_len, max_len=a.max_len),
    }
    if a.python:
        files["fuzz_py.py"] = ATHERIS.format(
            imports=f"import {a.python}",
            py_call=a.py_call or "target(data)",
        )

    for name, src in files.items():
        p = os.path.join(out, name)
        open(p, "w").write(src)
        log.ok(f"{p}  {len(src.splitlines())} baris")

    readme = os.path.join(out, "README-fuzz.md")
    open(readme, "w").write(STDIN_README.format(call=call))
    log.ok(f"{readme}")

    if a.header:
        candidates = guess_signature(a.header)
        if candidates:
            log.ok("kandidat fungsi target")
            for name, args in candidates:
                log.raw(f"    {name}({args[:60]})")

    log.info("ASan wajib: -fsanitize=address,fuzzer untuk libFuzzer; "
             "AFL_USE_ASAN=1 untuk AFL")
    if a.evidence:
        log.evidence(a.evidence, "fuzz-harness.jsonl", {"out": out, "call": call})
    return 0


def add_args(p):
    p.add_argument("--header", default="", help="header C untuk cari signature")
    p.add_argument("--call", default="", help="baris pemanggilan target")
    p.add_argument("--python", default="", help="modul python target")
    p.add_argument("--py-call", default="")
    p.add_argument("--min-len", type=int, default=1)
    p.add_argument("--max-len", type=int, default=4096)
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="fuzzing_harness", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
