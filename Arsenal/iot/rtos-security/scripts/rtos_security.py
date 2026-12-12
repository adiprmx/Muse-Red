#!/usr/bin/env python3
"""rtos-security - identify the RTOS in a firmware image.

Looks for FreeRTOS, Zephyr, ThreadX, RT-Thread, NuttX and bare-metal markers, then
prints the hardening checks that apply to that kernel: stack guard, MPU regions,
heap poisoning, watchdog, secure boot.
"""
import argparse
import hashlib
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

MARKERS = {
    "FreeRTOS": [b"FreeRTOS", b"xTaskCreate", b"vTaskStartScheduler", b"pvPortMalloc"],
    "Zephyr": [b"Zephyr", b"k_thread_create", b"z_impl_", b"sys_heap"],
    "ThreadX": [b"ThreadX", b"tx_thread_create", b"_tx_thread_"],
    "RT-Thread": [b"RT-Thread", b"rt_thread_create", b"rt_malloc"],
    "NuttX": [b"NuttX", b"nxsched_", b"up_initialize"],
    "bare-metal": [b"__libc_init_array", b"Reset_Handler", b"HAL_Init", b"SystemInit"],
    "Micrium": [b"uC/OS", b"OSTaskCreate", b"OSInit"],
    "embOS": [b"OS_CreateTask", b"OS_Start"],
}

CHECKS = {
    "stack": "cari canary / stack guard word di task stack; kalau tidak ada, "
             "overflow tidak terdeteksi",
    "mpu": "MPU aktif? baca register dan cek task punya region terpisah",
    "heap": "heap poisoning / block canary; cek fungsi malloc wrapper",
    "watchdog": "watchdog yang di-feed dari loop utama -> DoS mudah",
    "secure-boot": "cek signature pada image (header vendor) dan fitur anti-rollback",
    "debug": "JTAG/SWD tidak dikunci (readout protection), UART console aktif",
    "update": "update ditandatangani? kalau tidak -> firmware jahat bisa dipasang",
}


def identify(data):
    found = {}
    for rtos, markers in MARKERS.items():
        hits = [m.decode("latin-1", "ignore") for m in markers if m in data]
        if hits:
            found[rtos] = hits
    return found


def run(a):
    log.banner(f"rtos {os.path.basename(a.image)}")
    data = open(a.image, "rb").read()
    log.ok(f"{len(data)}b sha256={hashlib.sha256(data).hexdigest()[:20]}")
    found = identify(data)
    if not found:
        log.warn("nol marker RTOS dikenal")
    for rtos, hits in found.items():
        log.ok(f"{rtos}: {', '.join(hits)}")

    print()
    log.ok("checklist hardening")
    for key, text in CHECKS.items():
        log.raw(f"  {key:<12} {text}")

    if b"GNU C" in data or b"GCC:" in data:
        log.info("toolchain string ada -> bisa cari versi untuk CVE compiler")
    if b"OPENSSL" in data.upper():
        log.info("OpenSSL di firmware -> cek versi untuk CVE handshake")

    if a.evidence:
        log.evidence(a.evidence, "rtos.jsonl",
                     {"image": a.image, "rtos": list(found)})
    return 0


def add_args(p):
    p.add_argument("image")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="rtos_security", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
