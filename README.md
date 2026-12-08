![Muse-Red banner](assets/banner.svg)

<div align="center">

# Muse-Red

**Offensive, defensive, and reverse-engineering security skills for Muse — drop-in `SKILL.md` files that turn Muse (Meta's personal AI agent) into a context-aware security operator.**

[Overview](#overview) &bull; [Quickstart](#quickstart) &bull; [Categories](#categories) &bull; [Roadmap](#roadmap) &bull; [Contributing](CONTRIBUTING.md) &bull; [License](#license)

</div>

[🇮🇩 Bahasa Indonesia](README.id.md)

![License: Muse-Red License (MRL)](https://img.shields.io/badge/license-Muse--Red%20License%20(MRL)-blue.svg)
![Skills](https://img.shields.io/badge/skills-127-red.svg)
![Categories](https://img.shields.io/badge/categories-35-orange.svg)

> **Status: private, build complete.** The full catalogue below is written and validated. The repository stays private until the owner decides on public release; release preparation (including relocating internal project records out of this repo) is a separate, later step.

## Overview

`muse-red` is a curated library of security skills for the Muse skills system. Each skill is one structured, self-contained `SKILL.md` file that primes Muse with expert methodology for a specific surface — from SQL injection to shellcode, EDR evasion to AD CS abuse, Ghidra-driven reverse engineering to threat hunting.

Skills load on demand based on conversational triggers. One master `SKILL.md` at the repository root maps and routes the whole library, so an agent always knows where everything lives, while each specialist file stands completely on its own.

## Who this library is for (in priority order)

1. **Muse (Meta's personal AI agent) — the primary audience.** Install paths, trigger descriptions, and tooling references are written for Muse first; the root `SKILL.md` is a Muse entrypoint and router.
2. **Other AI agents.** Every skill is portable plain Markdown with standard `name`/`description` frontmatter (the open Agent Skills format) and no Muse-proprietary syntax, so Claude and other agents can load the same files.
3. **Real humans learning.** The library doubles as a study text: see [LEARNING-PATH.md](LEARNING-PATH.md) for ordered routes through the material.

## Using with other AI agents

Point the agent at the root `SKILL.md` index first, then let it open the one specialist skill that matches the task. Skills are self-contained on purpose — no skill requires reading another file first. Tooling sections name the capability first and example tools second, so any agent can map them to its own tools.

## For human readers

Copy it and learn from it — that is what it is for. The library is released under its own Muse-Red License (MRL) (see [LICENSE](LICENSE)), which permits use, copying, modification, learning, and redistribution — including in paid work — with attribution, and protects the Muse-Red name for the original. [LEARNING-PATH.md](LEARNING-PATH.md) orders every category into start-here -> next -> advanced routes with a difficulty level per skill (Foundations / Operator / Advanced), so the repo reads like a textbook instead of a flat file dump. Flagship skills carry prerequisites, worked walkthroughs, and a Sources & references list that doubles as further reading.

## The hat spectrum

Muse-Red teaches the **black-hat technique surface** — how real adversaries actually operate, grounded in MITRE ATT&CK Groups/Software and public vendor threat-intelligence reporting — strictly for **white-hat purposes**: authorized testing, adversary emulation, and defence. The library also treats **gray-hat territory** explicitly rather than pretending it does not exist: independent research, responsible disclosure, and scope edge cases get concrete methodology and clear legal/ethical boundary guidance (see the responsible-disclosure material in the Utility & Reporting category). [SECURITY.md](SECURITY.md)'s authorized-use stance is the binding rule for everything in this repository.

**Use cases:** authorized red team engagements, bug bounty triage, security research, CTF preparation, operator training, and methodical attack-surface exploration — on systems you own or are explicitly authorized to test. See [SECURITY.md](SECURITY.md).

## Quickstart

### In Muse.ai (recommended)

Ask your Muse to install the pack from this repository, then describe your authorized target and scope. Muse fetches the skills it needs; the master router does the rest.

### Local / VM install

```bash
git clone https://github.com/adiprmx/Muse-Red ~/workspace/custom-skills/muse-red
```

### Single category

```bash
git clone --filter=blob:none --sparse https://github.com/adiprmx/Muse-Red
cd Muse-Red && git sparse-checkout set Skills/web Skills/reverse-engineering
```

### Install script

```bash
./install.sh                            # full install (default target)
./install.sh --target ~/workspace/custom-skills
./install.sh --category web
./install.sh --list
```

## Categories

| Category | Skills | Contents |
|---|---:|---|
| Web Application | 16 | SQL Injection, Cross-Site Scripting, Server-Side Request Forgery, Server-Side Template Injection, XML External Entity, Insecure Direct Object References, File Upload Attacks, Remote Code Execution, Insecure Deserialization, Race Conditions, HTTP Request Smuggling, Open Redirect, HTTP Parameter Pollution, GraphQL Attacks, WAF Bypass, Business Logic Abuse |
| API Security | 3 | API Discovery & Recon, API Authentication & Authorization, API Abuse & Rate Limiting |
| Auth & Identity | 4 | JWT Attacks, OAuth / OIDC Abuse, SAML / SSO Federation, Session & Cookie Security |
| Active Directory & Windows | 4 | Active Directory Methodology, AD CS Abuse, Kerberos Attacks, Windows Internals & Mitigations |
| Reconnaissance | 3 | OSINT Tooling, OSINT Methodology, Social Reconnaissance |
| Network Attacks | 2 | Layer 2/3 Network Attacks, Man-in-the-Middle |
| Wireless & RF | 10 | Wi-Fi Security Overview, Wi-Fi Reconnaissance, WPA2-PSK Attacks, WPA3-SAE Attacks, WPA Enterprise / 802.1X, WPS Attacks, Evil Twin Attacks, Bluetooth & BLE Attacks, Zigbee / Z-Wave / Mesh, LoRaWAN, Sub-GHz & SDR |
| Cloud & Kubernetes | 3 | Multi-Cloud Attacks, Container Escape, Kubernetes Security |
| Mobile | 2 | Mobile App Pentesting, Mobile Runtime Instrumentation |
| IoT, Firmware & Hardware | 4 | IoT & Embedded Attacks, Firmware Pentesting, Hardware Debug Interfaces, Embedded Protocol Attacks |
| Infrastructure & Red Team Ops | 7 | Initial Access, Advanced Red Team Operations, EDR Evasion, Shellcode Development, C2 Infrastructure, Red Team OPSEC, Keylogger Development |
| Exploit Development & Pwn | 5 | Exploit Development, Basic Binary Exploitation, Crash Analysis, Exploit Mitigations, RE to Exploit Chain (Pwn) |
| Fuzzing & Vulnerability Research | 4 | Fuzzing, Fuzzing Harness Engineering, Bug Identification, Vulnerability Classes |
| Cryptography | 2 | Cryptographic Implementation Attacks, TLS / SSL Attacks |
| Privilege Escalation | 2 | Linux Privilege Escalation, Windows Privilege Escalation |
| Post-Exploitation & C2 | 3 | Lateral Movement, Persistence Mechanisms, Data Exfiltration |
| Database Security | 1 | Database Security Assessment |
| Email & Social Engineering | 3 | Phishing Campaigns, Email Security & Phishing Analysis, Vishing & Smishing |
| Supply Chain & CI/CD | 3 | Supply Chain Attacks, Dependency Confusion, CI/CD Pipeline Attacks |
| AI / LLM Security | 2 | LLM Security Testing, AI Agent Abuse |
| OT / ICS | 1 | OT / ICS Security |
| Thick Client & Browser | 3 | Thick Client Security, Browser Extension Security, Desktop App Security |
| Reverse Engineering | 15 | General Reverse Engineering, APK Reverse Engineering, .NET / C# Reverse Engineering, JavaScript Reverse Engineering, IDA Pro Reverse Engineering, Ghidra Reverse Engineering, Binary Ninja Reverse Engineering, radare2 Analysis, Go / Rust Reverse Engineering, macOS / Mach-O Reverse Engineering, DSL VM Reverse Engineering, Binary Diffing, Patch Diff to Exploit, Protocol Reverse Engineering, Anti-Analysis Techniques |
| Malware Analysis | 2 | Malware Analysis, Malware Detection Content |
| Digital Forensics & IR | 3 | Digital Forensics, Memory Forensics, Incident Response |
| Threat Hunting & Intelligence | 3 | Threat Hunting, Threat Intelligence & OSINT, Detection Engineering |
| Code Audit | 2 | Source Code Security Audit, Secure Code Review |
| Utility & Reporting | 2 | Security Reporting, Case & Evidence Review |
| Blockchain & Smart Contracts | 3 | Smart Contract Audit, DeFi Protocol Attacks, Wallet & Signing Security |
| Physical Security | 2 | Badge, RFID & Access Control, Physical Entry & On-Site Social Engineering |
| Automotive Security | 2 | Vehicle CAN Bus & ECU, Key Fob & Telematics |
| Telecom & 5G | 1 | Telecom & 5G Security |
| GRC, Compliance & Privacy | 2 | GRC & Risk Assessment, Privacy Engineering |
| Game Security | 1 | Game Security & Anti-Cheat |
| Purple Team | 2 | Purple Team Operations, Adversary Emulation & Detection Testing |

## How a skill is built

Every skill follows one uniform standard (see [CONTRIBUTING.md](CONTRIBUTING.md)): an authorization gate first, a numbered workflow, technique tables instead of prose walls, realistic Muse tooling, an Evidence -> Finding -> Path reporting format, and a closing self-check. Depth standard: minimum 350 substantive lines per single-topic file, no ceiling — flagship files exceed 1,000–2,000 lines, sized by the topic's real technique surface.

## Roadmap

1. Catalogue and scaffold (done)
2. Deep-skill production in category batches, validated per batch
3. Fresh-install and trigger testing in a clean Muse context
4. Head-to-head anti-lose audit vs comparable libraries
5. Public release — only after step 4 passes on every side

## License

Muse-Red License (MRL) v1.0 — this project's own license. Use, copy, modify, learn from, and redistribute the library (including in paid services and engagements) with attribution; derivative packs stay under the same license; the Muse-Red name itself is not licensed. See [LICENSE](LICENSE). Authorship and priority are recorded in [NOTICE.md](NOTICE.md): Muse-Red is an original library by adip (adiprmx), created 2026-12-08, and this repository is the canonical original.

## Disclaimer

Muse-Red is an independent project. It is not affiliated with, endorsed by, or sponsored by Meta or Anthropic. "Muse" and "Claude" are referenced only to describe the platforms these skills are written for / compared against.
