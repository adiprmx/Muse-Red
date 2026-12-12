![Muse-Red banner](assets/banner.png)

<div align="center">

# MUSE-RED

### One library, two wings: an arsenal for agents, a library for humans.

**The full-spectrum security library for Muse — 155 agent skills that execute, and a bilingual human wing that teaches. Same knowledge, two readers, zero filler.**

[![Skills](https://img.shields.io/badge/SKILLS-155-b91c1c?style=for-the-badge)](Arsenal/)
[![Categories](https://img.shields.io/badge/CATEGORIES-36-d97706?style=for-the-badge)](SKILL.md)
[![Library](https://img.shields.io/badge/LIBRARY-124%20FILES-0f766e?style=for-the-badge)](Library/README.md)
[![License](https://img.shields.io/badge/LICENSE-MUSE--RED%20(MRL)-2563eb?style=for-the-badge)](LICENSE)

[![Arsenal — for agents](https://img.shields.io/badge/ARSENAL-FOR_AGENTS-0f766e?style=flat-square)](Arsenal/)
[![Library — for humans](https://img.shields.io/badge/LIBRARY-FOR_HUMANS-0f766e?style=flat-square)](Library/README.md)
[![Quickstart](https://img.shields.io/badge/QUICKSTART-0f766e?style=flat-square)](#quickstart)
[![Learning Path](https://img.shields.io/badge/LEARNING_PATH-0f766e?style=flat-square)](LEARNING-PATH.md)
[![Testing](https://img.shields.io/badge/TESTING-0f766e?style=flat-square)](TESTING.md)
[![Bahasa Indonesia](https://img.shields.io/badge/README-BAHASA_INDONESIA-0f766e?style=flat-square)](README.id.md)

</div>

> [!CAUTION]
> **Authorized use only.** Everything in this library is built for systems you own or are explicitly authorized to test. Every skill opens with an authorization gate, and that gate is not decoration. Read [SECURITY.md](SECURITY.md) before you run anything.

> [!IMPORTANT]
> **Status: PUBLIC — v1.0.14.** Arsenal depth + self-activation release: every skill is at least 900 lines, every skill carries Sources and a worked walkthrough/example, and a cold clone activates itself through `AGENTS.md` + `llms.txt`. This repository is the canonical original.

## Two wings, one library

Most AI security packs hand you a handful of shallow checklists and call it coverage — and nothing at all for the human who wants to actually understand the work. Muse-Red was built under the opposite doctrine, and it is built in two wings:

> <mark>**No skill ships thin. No topic ships missing. No number on this page is a claim: every one is a measurement.**</mark>

| | <kbd>Arsenal/</kbd> — for agents | <kbd>Library/</kbd> — for humans |
|---|---|---|
| **Reader** | Muse first; any AI agent second | Real humans, from absolute zero to professional depth |
| **Form** | **155 `SKILL.md` files** across **36 categories**, **224,863 lines** of methodology | **124 files**, **44,403 lines**, written as a teacher: plain language first, every term explained |
| **Language** | Agent-facing Markdown, standard `name`/`description` frontmatter | **Bilingual** — every chapter in English **and** Indonesian |
| **How it is used** | Loaded on demand: the agent opens exactly the one specialist skill the task needs | Read in order like a textbook, chapter by chapter |
| **Start here** | Root [`SKILL.md`](SKILL.md) — the router | [`Library/README.md`](Library/README.md) — the front door |

Two files hold the wings together:

- **[`SKILL.md`](SKILL.md) — the router.** One master file at the root maps the whole Arsenal and routes any authorized security task to the correct specialist skill. Agents start here; humans who land here get pointed to the Library.
- **[`tree.json`](tree.json) — the index.** The machine-readable map of the entire tree, both wings, so tooling (and agents) can navigate the library without guessing paths.

```text
Muse-Red/
├── AGENTS.md     ← cold-agent front door: activate, route by intent
├── llms.txt      ← machine-readable map of the whole pack
├── SKILL.md      ← router: agents enter here, humans get pointed onward
├── tree.json     ← machine-readable index of the whole tree
├── Arsenal/      ← 155 skills · 36 categories · 224,863 lines · for agents
└── Library/      ← 124 files · 44,403 lines · English + Indonesian · for humans
```

### The Arsenal wing

Each specialist skill is a single self-contained file: authorization gate first, numbered workflow, technique tables instead of prose walls, adversary grounding from real actor behaviour, worked walkthroughs, and a closing self-check. Skills load on demand, so the agent carries exactly the expertise the task needs and nothing else. The 36 categories run from web, API, Active Directory, wireless, and cloud through a 15-skill reverse-engineering block, malware, security operations, forensics, threat hunting, and purple team — out to blockchain, physical, automotive, telecom, and game security.

### The Library wing

The human entrance is **[the Library](Library/README.md)**: a whole wing of the repo written as a teacher — plain language first, every term explained, chapters from absolute zero to full professional depth, every chapter in English and Indonesian. [LEARNING-PATH.md](LEARNING-PATH.md) then orders all 36 categories into start-here, next, and advanced routes with an honest difficulty level per skill (Foundations / Operator / Advanced), so the repo reads like a textbook instead of a file dump.

> The agent executes from the Arsenal. The human learns from the Library. Neither wing is the other's appendix.

## Who gets to use it (in priority order)

1. **Muse (Meta's personal AI agent): the primary audience.** Install paths, trigger descriptions, and tooling references are written for Muse first. The root `SKILL.md` is a Muse entrypoint and router into the Arsenal.
2. **Other AI agents.** Every skill is portable plain Markdown with standard `name`/`description` frontmatter (the open Agent Skills format) and zero Muse-proprietary syntax. Point any agent at the root `SKILL.md` index; it opens the one specialist file the task needs. Tooling sections name the capability first and example tools second, so any agent can map them to its own hands.
3. **Real humans.** Copy it and learn from it; that is what the Library wing is for. Start at [Library/README.md](Library/README.md), in English or Indonesian, and use [LEARNING-PATH.md](LEARNING-PATH.md) to order the climb.

The measured head-to-head against **the incumbent in red** — full census, every number checkable — is kept further down this page, under [The scoreboard](#the-scoreboard). It no longer leads, because the architecture is the point; the scoreboard is just the receipt.

## The scoreboard

Head-to-head vs. **the incumbent in red** (full census, Dec 2026):

| Metric | **Muse-Red** | The incumbent |
|---|---:|---:|
| Skills | **155** | 79 |
| Categories | **36** | 23 |
| Total methodology lines | **224,863** | 95,808 |
| Median skill depth | **1,022 lines** | 519 lines |
| Files at 1,000+ lines | **90** | 11 |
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

## Black hat surface. White hat hands. Gray hat honesty.

Muse-Red teaches the **black-hat technique surface**: how real adversaries actually operate, grounded in MITRE ATT&CK Groups/Software and public vendor threat-intelligence reporting. It teaches it strictly for **white-hat purposes**: authorized testing, adversary emulation, and defence. And it treats **gray-hat territory** head-on instead of pretending it does not exist: independent research, responsible disclosure, and scope edge cases get concrete methodology and clear legal/ethical boundaries (see the responsible-disclosure material in Utility & Reporting). [SECURITY.md](SECURITY.md) is the binding rule for everything here.

**Use cases:** authorized red team engagements, bug bounty triage, security research, CTF preparation, operator training, and methodical attack-surface exploration.

## Quickstart — copy, paste, active

### For Muse users (zero terminal)

Paste this to your Muse, exactly as-is:

```text
Please install and activate Muse-Red from https://github.com/adiprmx/Muse-Red — clone it, run its installer into my custom-skills location, read the root SKILL.md router, and confirm how many skills landed and where. Then ask me for my authorized target and scope before any active security work.
```

Your Muse should land the router at `~/workspace/custom-skills/muse-red/SKILL.md` and the specialists at `~/workspace/custom-skills/muse-red-<skill>/SKILL.md` — the depth Muse discovers, prefixed so your existing skills are never overwritten.

### For terminal users (one line)

```bash
tmp=$(mktemp -d) && git clone --depth 1 https://github.com/adiprmx/Muse-Red.git "$tmp/muse-red" && "$tmp/muse-red/install.sh" --target "$HOME/workspace/custom-skills"
```

That clones and installs non-interactively, then prints a `SUCCESS:` line stating how many skills landed and where. No prompts, no second step.

### More install modes

From a clone you already have:

```bash
./install.sh                            # full install, default target, never prompts
./install.sh --target ~/workspace/custom-skills
./install.sh --category web             # one category only
./install.sh --dry-run                  # show what would land, write nothing
./install.sh --list                     # list categories and counts
./install.sh --with-library             # also copy the Library/ human wing
```

### Single category, raw git

```bash
git clone --filter=blob:none --sparse https://github.com/adiprmx/Muse-Red
cd Muse-Red && git sparse-checkout set Arsenal/web Arsenal/reverse-engineering
```

## Arsenal categories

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

Full map: [Library/mindmap.md](Library/mindmap.md). Every link in the master index is machine-verified; see [TESTING.md](TESTING.md) for the evidence and the exact commands to re-run every check yourself.

## How a skill is built

One standard, no exceptions (see [CONTRIBUTING.md](CONTRIBUTING.md)):

✓ Authorization gate before any active step
✓ Numbered workflow, technique tables, real tooling
✓ Adversary grounding: who uses this in the wild, and how
✓ Evidence → Finding → Path reporting
✓ Sources & references anchoring every specific claim
✓ Closing self-check, including one line that matters: *every named technique in this file is real and sourceable; nothing is invented for length*

Depth floor: **350 substantive lines per single-topic file, no ceiling.** Flagships run book-length — currently 10,168 to 16,031 lines — sized by the topic's real technique surface, never by padding. A validator enforces the standard on every push (CI included); the current census is **155/155 passing, minimum skill depth 900 lines, median 1,022**.

## Roadmap

1. ✓ Catalogue and scaffold
2. ✓ Deep-skill production in category batches, validated per batch
3. ✓ Installer tested end-to-end, CI validation on every push
4. ✓ Head-to-head anti-lose audit vs comparable libraries: **passed**
5. ✓ Public release: **v1.0.0, 2026-12-08**
6. ✓ Library wing grown: bilingual human tree beside the Arsenal
7. ✓ Two-wing identity: `Arsenal/` + `Library/`, one `tree.json` index (**v1.0.13**)
8. ✓ Arsenal depth floor 900 + copy-paste self-activation (**v1.0.14**)

## License

**Muse-Red License (MRL) v1.0**: this project's own license, written for this library. Use, copy, modify, learn from, and redistribute it (including in paid services and engagements) with attribution; derivative packs stay under the same license; the Muse-Red name itself is not licensed to anyone. See [LICENSE](LICENSE).

Authorship and priority are recorded in [NOTICE.md](NOTICE.md): Muse-Red is an original library by **adip (adiprmx)**, created 2026-12-08. This repository is the canonical original; anything elsewhere is a copy.

## Disclaimer

Muse-Red is an independent project. It is not affiliated with, endorsed by, or sponsored by Meta or Anthropic. "Muse" and "Claude" are referenced only to describe the platforms these skills are written for and compared against.

## Status teknik

`docs/MODERNITY.md` menandai setiap modul executable sebagai `CURRENT`, `NICHE`, atau
`LEGACY`, dengan alasan kenapa teknik lama dipertahankan, penggantinya, dan daftar 10 TTP
modern yang belum ada di repo.
