![Muse-Red banner](assets/banner.png)

<div align="center">

# MUSE-RED

### 155 security skills. 36 categories. Zero filler.

**The full-spectrum security arsenal for Muse: offensive, reverse-engineering, and defensive `SKILL.md` files that turn an AI agent into an operator who has done this before.**

[![Skills](https://img.shields.io/badge/SKILLS-155-b91c1c?style=for-the-badge)](SKILL.md)
[![Categories](https://img.shields.io/badge/CATEGORIES-36-d97706?style=for-the-badge)](SKILL.md)
[![Lines](https://img.shields.io/badge/METHODOLOGY-197K%2B%20LINES-111827?style=for-the-badge)](TESTING.md)
[![License](https://img.shields.io/badge/LICENSE-MUSE--RED%20(MRL)-2563eb?style=for-the-badge)](LICENSE)

[![Quickstart](https://img.shields.io/badge/QUICKSTART-0f766e?style=flat-square)](#quickstart)
[![Categories](https://img.shields.io/badge/CATEGORIES-0f766e?style=flat-square)](#categories)
[![Learning Path](https://img.shields.io/badge/LEARNING_PATH-0f766e?style=flat-square)](LEARNING-PATH.md)
[![Library](https://img.shields.io/badge/LIBRARY-FOR_HUMANS-0f766e?style=flat-square)](Library/README.md)
[![Testing](https://img.shields.io/badge/TESTING-0f766e?style=flat-square)](TESTING.md)
[![Contributing](https://img.shields.io/badge/CONTRIBUTING-0f766e?style=flat-square)](CONTRIBUTING.md)
[![Bahasa Indonesia](https://img.shields.io/badge/README-BAHASA_INDONESIA-0f766e?style=flat-square)](README.id.md)

</div>

> [!CAUTION]
> **Authorized use only.** Everything in this library is built for systems you own or are explicitly authorized to test. Every skill opens with an authorization gate, and that gate is not decoration. Read [SECURITY.md](SECURITY.md) before you run anything.

> [!IMPORTANT]
> **Status: PUBLIC — v1.0.0, released 2026-12-08.** Build complete, head-to-head audit passed. This repository is the canonical original.

## This is not a starter pack

Most AI security packs hand you a handful of shallow checklists and call it coverage. Muse-Red was built under the opposite doctrine:

> <mark>**No skill ships thin. No topic ships missing. No number on this page is a claim: every one is a measurement.**</mark>

One master `SKILL.md` at the root maps and routes the entire library. Each specialist skill is a single self-contained file: authorization gate first, numbered workflow, technique tables instead of prose walls, adversary grounding from real actor behaviour, worked walkthroughs, and a closing self-check. Skills load on demand, so the agent carries exactly the expertise the task needs and nothing else.

## The scoreboard

Head-to-head vs. **the incumbent in red** (full census, Dec 2026):

| Metric | **Muse-Red** | The incumbent |
|---|---:|---:|
| Skills | **155** | 79 |
| Categories | **36** | 23 |
| Total methodology lines | **197,091** | 95,808 |
| Median skill depth | **900 lines** | 519 lines |
| Files at 1,000+ lines | **59** | 11 |
| Files below the 350-line depth floor | **0** | 19 |

```diff
+ 155 skills across 36 categories: web, API, AD, wireless, cloud, exploit dev,
+   a 15-skill reverse-engineering block, malware, security operations, forensics, threat hunting,
+   purple team, blockchain, physical, automotive, telecom, game security
+ Every topic the incumbent covers is covered — then the map keeps going where theirs stops
- 0 filler skills
- 0 files below the depth floor
- 0 invented techniques: every claim is anchored to a public, checkable source
```

The Muse-native pack that existed before this one ships 31 skills. **This ships 155.**

## Who gets to use it (in priority order)

1. **Muse (Meta's personal AI agent): the primary audience.** Install paths, trigger descriptions, and tooling references are written for Muse first. The root `SKILL.md` is a Muse entrypoint and router.
2. **Other AI agents.** Every skill is portable plain Markdown with standard `name`/`description` frontmatter (the open Agent Skills format) and zero Muse-proprietary syntax. Point any agent at the root `SKILL.md` index; it opens the one specialist file the task needs. Tooling sections name the capability first and example tools second, so any agent can map them to its own hands.
3. **Real humans.** Copy it and learn from it; that is what it is for. The human entrance is **[the Library](Library/README.md)**: a whole wing of the repo written as a teacher — plain language first, every term explained, chapters from absolute zero to full professional depth, every chapter in English and Indonesian. [LEARNING-PATH.md](LEARNING-PATH.md) then orders all 36 categories into start-here, next, advanced routes with an honest difficulty level per skill (Foundations / Operator / Advanced), so the repo reads like a textbook instead of a file dump. Flagship skills carry prerequisites, worked walkthroughs, and a Sources list that doubles as further reading.

## Black hat surface. White hat hands. Gray hat honesty.

Muse-Red teaches the **black-hat technique surface**: how real adversaries actually operate, grounded in MITRE ATT&CK Groups/Software and public vendor threat-intelligence reporting. It teaches it strictly for **white-hat purposes**: authorized testing, adversary emulation, and defence. And it treats **gray-hat territory** head-on instead of pretending it does not exist: independent research, responsible disclosure, and scope edge cases get concrete methodology and clear legal/ethical boundaries (see the responsible-disclosure material in Utility & Reporting). [SECURITY.md](SECURITY.md) is the binding rule for everything here.

**Use cases:** authorized red team engagements, bug bounty triage, security research, CTF preparation, operator training, and methodical attack-surface exploration.

## Quickstart

### In Muse.ai (recommended)

Ask your Muse to install the pack from this repository, then state your authorized target and scope. Muse pulls the skills it needs; the master router handles the rest.

### Local / VM install

```bash
git clone https://github.com/adiprmx/Muse-Red ~/workspace/custom-skills/muse-red
```

### Install script

Press <kbd>./install.sh</kbd> and pick your mode:

```bash
./install.sh                            # interactive, full install
./install.sh --target ~/workspace/custom-skills
./install.sh --category web             # one category only
./install.sh --dry-run                  # show what would land, write nothing
./install.sh --list                     # list categories and counts
```

### Single category, raw git

```bash
git clone --filter=blob:none --sparse https://github.com/adiprmx/Muse-Red
cd Muse-Red && git sparse-checkout set Skills/web Skills/reverse-engineering
```

## Categories

| Category | Skills | Contents |
|---|---:|---|
| Web Application | 24 | SQL Injection, Cross-Site Scripting, Server-Side Request Forgery, Server-Side Template Injection, XML External Entity, Insecure Direct Object References, File Upload Attacks, Remote Code Execution, Insecure Deserialization, Race Conditions, HTTP Request Smuggling, Open Redirect, HTTP Parameter Pollution, GraphQL Attacks, WAF Bypass, Business Logic Abuse, Cross-Site Request Forgery, CORS Misconfiguration Attacks, Prototype Pollution, NoSQL Injection, LDAP & XPath Injection, Web Cache Deception & Poisoning, HTTP/3 & QUIC Attacks, WebSocket Security |
| API Security | 4 | API Discovery & Recon, API Authentication & Authorization, API Abuse & Rate Limiting, gRPC Security Testing |
| Auth & Identity | 5 | JWT Attacks, OAuth / OIDC Abuse, SAML / SSO Federation, Session & Cookie Security, Identity Provider Attacks |
| Active Directory & Windows | 4 | Active Directory Methodology, AD CS Abuse, Kerberos Attacks, Windows Internals & Mitigations |
| Reconnaissance | 5 | OSINT Tooling, OSINT Methodology, Social Reconnaissance, DNS Attacks: Zone Transfer & Subdomain Takeover, Persona Development |
| Network Attacks | 3 | Layer 2/3 Network Attacks, Man-in-the-Middle, Edge & Network Device Exploitation |
| Wireless & RF | 11 | Wi-Fi Security Overview, Wi-Fi Reconnaissance, WPA2-PSK Attacks, WPA3-SAE Attacks, WPA Enterprise / 802.1X, WPS Attacks, Evil Twin Attacks, Bluetooth & BLE Attacks, Zigbee / Z-Wave / Mesh, LoRaWAN, Sub-GHz & SDR, GPS & GNSS Spoofing |
| Cloud & Kubernetes | 5 | Multi-Cloud Attacks, Container Escape, Kubernetes Security, Microsoft 365 Workload Attacks, Google Workspace Attacks |
| Mobile | 2 | Mobile App Pentesting, Mobile Runtime Instrumentation |
| IoT, Firmware & Hardware | 6 | IoT & Embedded Attacks, Firmware Pentesting, Hardware Debug Interfaces, Embedded Protocol Attacks, Fault Injection & Side-Channel Attacks, RTOS Security Assessment |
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
| Security Operations (SOC) | 5 | SOC Alert Triage & Escalation, SIEM & Log Analysis, Network Security Monitoring, EDR/XDR Operations, SOAR & SOC Automation |
| Digital Forensics & IR | 3 | Digital Forensics, Memory Forensics, Incident Response |
| Threat Hunting & Intelligence | 3 | Threat Hunting, Threat Intelligence & OSINT, Detection Engineering |
| Code Audit | 2 | Source Code Security Audit, Secure Code Review |
| Utility & Reporting | 3 | Security Reporting, Case & Evidence Review, Offensive Fast-Checking & Rapid Triage |
| Blockchain & Smart Contracts | 3 | Smart Contract Audit, DeFi Protocol Attacks, Wallet & Signing Security |
| Physical Security | 2 | Badge, RFID & Access Control, Physical Entry & On-Site Social Engineering |
| Automotive Security | 2 | Vehicle CAN Bus & ECU, Key Fob & Telematics |
| Telecom & 5G | 1 | Telecom & 5G Security |
| GRC, Compliance & Privacy | 4 | GRC & Risk Assessment, Privacy Engineering, Threat Modeling Methodology, AppSec Program: Secure SDLC & Vulnerability Management |
| Game Security | 1 | Game Security & Anti-Cheat |
| Purple Team | 4 | Purple Team Operations, Adversary Emulation & Detection Testing, Threat-Informed Defense, Breach & Attack Simulation |

Full map: [MINDMAP.md](MINDMAP.md). Every link in the master index is machine-verified; see [TESTING.md](TESTING.md) for the evidence and the exact commands to re-run every check yourself.

## How a skill is built

One standard, no exceptions (see [CONTRIBUTING.md](CONTRIBUTING.md)):

✓ Authorization gate before any active step
✓ Numbered workflow, technique tables, real tooling
✓ Adversary grounding: who uses this in the wild, and how
✓ Evidence → Finding → Path reporting
✓ Sources & references anchoring every specific claim
✓ Closing self-check, including one line that matters: *every named technique in this file is real and sourceable; nothing is invented for length*

Depth floor: **350 substantive lines per single-topic file, no ceiling.** Flagships run book-length — currently 10,044 to 16,012 lines — sized by the topic's real technique surface, never by padding. A validator enforces the standard on every push (CI included); the current census is **155/155 passing, zero below the floor**.

## Roadmap

1. ✓ Catalogue and scaffold
2. ✓ Deep-skill production in category batches, validated per batch
3. ✓ Installer tested end-to-end, CI validation on every push
4. ✓ Head-to-head anti-lose audit vs comparable libraries: **passed**
5. ✓ Public release: **v1.0.0, 2026-12-08**

## License

**Muse-Red License (MRL) v1.0**: this project's own license, written for this library. Use, copy, modify, learn from, and redistribute it (including in paid services and engagements) with attribution; derivative packs stay under the same license; the Muse-Red name itself is not licensed to anyone. See [LICENSE](LICENSE).

Authorship and priority are recorded in [NOTICE.md](NOTICE.md): Muse-Red is an original library by **adip (adiprmx)**, created 2026-12-08. This repository is the canonical original; anything elsewhere is a copy.

## Disclaimer

Muse-Red is an independent project. It is not affiliated with, endorsed by, or sponsored by Meta or Anthropic. "Muse" and "Claude" are referenced only to describe the platforms these skills are written for and compared against.
