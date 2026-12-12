#!/usr/bin/env python3
"""soar-automation - playbook generator and local runner.

Write a playbook once (JSON), run it against an alert: enrich, decide, contain.
The runner supports the steps that matter in triage - lookup, condition, notify,
write evidence - and refuses to run anything destructive by default.
"""
import argparse
import json
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 4)))
sys.path.insert(0, os.path.join(ROOT, "tools", "lib"))
from mred import log

TEMPLATES = {
    "phishing": [
        {"step": "enrich", "action": "check_url", "field": "url"},
        {"step": "decide", "if": "verdict", "equals": "malicious", "then": "contain"},
        {"step": "contain", "action": "block_sender", "field": "from"},
        {"step": "notify", "channel": "soc", "message": "phishing diblokir"},
    ],
    "bruteforce": [
        {"step": "enrich", "action": "count_events", "field": "src_ip"},
        {"step": "decide", "if": "count", "greater": 20, "then": "contain"},
        {"step": "contain", "action": "block_ip", "field": "src_ip"},
        {"step": "notify", "channel": "soc", "message": "IP diblokir"},
    ],
    "malware": [
        {"step": "enrich", "action": "hash_lookup", "field": "sha256"},
        {"step": "collect", "action": "copy_evidence", "field": "path"},
        {"step": "decide", "if": "verdict", "equals": "malicious", "then": "contain"},
        {"step": "contain", "action": "isolate_host", "field": "host"},
    ],
}


def run_playbook(playbook, alert, dry=True):
    results = []
    for step in playbook:
        kind = step.get("step")
        entry = {"step": kind, "dry": dry}
        if kind == "enrich":
            entry["action"] = step.get("action")
            entry["value"] = alert.get(step.get("field", ""), "")
            entry["result"] = "skipped-dry" if dry else "ok"
        elif kind == "decide":
            field = step.get("if")
            value = alert.get(field)
            hit = False
            if "equals" in step:
                hit = str(value) == str(step["equals"])
            elif "greater" in step:
                hit = isinstance(value, (int, float)) and value > step["greater"]
            entry.update({"field": field, "value": value, "matched": hit})
            results.append(entry)
            if not hit:
                return results
            continue
        elif kind in ("contain", "notify", "collect"):
            entry["action"] = step.get("action") or step.get("channel")
            entry["target"] = alert.get(step.get("field", ""), "")
            entry["result"] = "blocked-dry" if dry else "executed"
        results.append(entry)
        if not dry:
            time.sleep(0.1)
    return results


def run(a):
    log.banner("soar")
    if a.template:
        pb = TEMPLATES.get(a.template)
        if not pb:
            log.err(f"template tidak ada: {', '.join(TEMPLATES)}")
            return 1
        if a.out:
            open(a.out, "w").write(json.dumps({"name": a.template, "steps": pb}, indent=2))
            log.ok(f"playbook -> {a.out}")
            return 0
        print(json.dumps(pb, indent=2))

    if not a.playbook or not os.path.isfile(a.playbook):
        log.err("--playbook file.json (atau --template untuk membuatnya)")
        return 1
    doc = json.load(open(a.playbook))
    alert = json.loads(a.alert) if a.alert.startswith("{") else \
        (json.load(open(a.alert)) if a.alert and os.path.isfile(a.alert) else {})
    if not alert:
        log.err("--alert JSON atau file")
        return 1

    results = run_playbook(doc.get("steps", []), alert, dry=not a.execute)
    for r in results:
        log.ok(json.dumps(r, ensure_ascii=False))
    log.info("dry-run" if not a.execute else "executed (lokal, bukan API nyata)")
    if a.evidence:
        log.save(a.evidence, "soar.json", json.dumps(results, indent=2))
    return 0


def add_args(p):
    p.add_argument("--template", default="", choices=["", *TEMPLATES])
    p.add_argument("--playbook", default="")
    p.add_argument("--alert", default="")
    p.add_argument("--execute", action="store_true")
    p.add_argument("--out", default="")
    p.add_argument("--evidence", default="")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="soar_automation", description=__doc__)
    add_args(ap)
    sys.exit(run(ap.parse_args()))
