# Muse-Red — Learning Path

Ordered study routes for human readers. Each block runs **start here -> next -> advanced**; every skill carries an honest difficulty level, mirrored by the `Level:` line in that skill's Overview:

- **Foundations** — orientation, core concepts, and methodology basics. Read these first in any block.
- **Operator** — working practitioner material: full workflows, technique tables, real tooling.
- **Advanced** — deep specialist topics that assume the Operator material in the same block (and often in neighbouring blocks).

> [!TIP]
> You do not need to read blocks in order — pick the block that matches your goal — but inside a block, follow the route top to bottom. Every skill is self-contained; the route exists so concepts land in the order they build on each other.

## Start in the Library (the human wing)

The skills below are operator references. If you are a human reader — especially a new one — start in **[Library/](Library/README.md)**, the wing of this repository written as a teacher: plain language first, every term explained, the same ground reached gradually. Every Library chapter exists as an English + Indonesian pair (`chapter.md` / `chapter.id.md`); Indonesian readers follow the same routes using the `.id.md` leaves (and [LEARNING-PATH.id.md](LEARNING-PATH.id.md) mirrors this page in Indonesian).

The five tracks below alternate Library chapters with the blocks they unlock. Climb the trunk first, whichever track you choose:

**Trunk (every track starts here):** [00 · About This Library](Library/00-about-this-library.md) -> [01 · How the Web Works](Library/01-foundations-how-the-web-works.md) -> [02 · Networks, Systems, and Identity](Library/02-foundations-networks-systems-and-identity.md) -> [03 · How Security Work Is Framed](Library/03-foundations-how-security-work-is-framed.md) -> [04 · How Code Runs](Library/04-foundations-how-code-runs.md) -> [05 · Reading Logs and Packets](Library/05-foundations-reading-logs-and-packets.md) — with the [Glossary](Library/concepts/glossary.md) open beside you.

- **Offensive track:** trunk -> [Layer 2 and Layer 3, Explained](Library/network/local-network/layer-2-and-3-explained.md) -> [REST, Explained](Library/api/discovery-and-design/rest-explained.md) -> [SQL Injection, Step by Step](Library/web/injection/sql-injection-walkthrough.md) -> [JWTs, Step by Step](Library/auth/tokens-and-sessions/jwt-walkthrough.md) -> [Walking Through a Reconnaissance Workflow](Library/recon/osint/recon-workflow-walkthrough.md) -> [How Active Directory Works](Library/active-directory/directory-foundations/how-active-directory-works.md) -> [Initial Access, Explained](Library/infrastructure/initial-access-and-ops/initial-access-explained.md) -> [TLS, Explained](Library/cryptography/applied-crypto/tls-explained.md) -> [Fuzzing, Explained](Library/fuzzing/fuzzing-craft/fuzzing-explained.md) -> then Blocks 1, 2 and 5 below.
- **Defensive track:** trunk -> [Walking Through SOC Alert Triage](Library/security-operations/alert-triage/soc-alert-triage-walkthrough.md) -> then Block 10 below (operations, forensics, threat, audit, reporting).
- **Purple track:** trunk -> the offensive and defensive tracks' chapters -> then Block 11 below.
- **Reverse-engineering track:** trunk -> [Reading a Binary](Library/reverse-engineering/first-steps/reading-a-binary.md) -> then Block 9 below.
- **Concepts-first detour (any track):** [Radio Basics, Explained](Library/wireless/radio-basics-explained.md) before Block 3; [What a Crash Really Is](Library/exploit-dev/memory-corruption/what-a-crash-really-is.md) before Block 6.
- **History detour (any track):** the [History wing](Library/history/README.md) — [How the Professions Split](Library/history/how-the-professions-split.md), [Landmark Incidents, Explained](Library/history/landmark-incidents-explained.md), [How the Web Got Its Attack Surface](Library/history/how-the-web-got-its-attack-surface.md), and [The Rise of the SOC](Library/history/the-rise-of-the-soc.md) — read any time after the trunk, for the story behind the skills.
- **New branch leaves (any track):** [How Cloud Identity Works](Library/cloud/cloud-foundations/how-cloud-identity-works.md), [Mobile App Testing, Explained](Library/mobile/app-testing/mobile-app-pentesting-explained.md), and [Firmware Testing, Explained](Library/iot/firmware/firmware-pentesting-explained.md) open the cloud, mobile, and IoT branches — climb them before Block 4's cloud, mobile, and IoT lines.

> [!NOTE]
> The Library's own front door — [Library/README.md](Library/README.md) — draws the whole tree and names every chapter still to be grown; as new leaves land, they are woven into these tracks. The whole Arsenal canopy on one page: [Library/mindmap.md](Library/mindmap.md).

## Block 1 — Web, API & identity

Start: `offensive-sqli` (Foundations) -> `offensive-xss` (Operator) -> `offensive-ssrf` (Operator) -> `offensive-idor` (Foundations) -> `offensive-business-logic` (Operator)

Then: `offensive-ssti` (Operator) -> `offensive-xxe` (Operator) -> `offensive-file-upload` (Operator) -> `offensive-deserialization` (Advanced) -> `offensive-request-smuggling` (Advanced) -> `offensive-race-condition` (Operator) -> `offensive-parameter-pollution` (Operator) -> `offensive-open-redirect` (Foundations) -> `offensive-graphql` (Operator) -> `offensive-waf-bypass` (Advanced) -> `offensive-rce` (Advanced)

Wave-2 web depth: `offensive-csrf` (Operator) -> `offensive-cors` (Operator) -> `offensive-cache-deception` (Operator) -> `offensive-nosql-injection` (Operator) -> `offensive-ldap-xpath-injection` (Operator) -> `offensive-prototype-pollution` (Advanced)

Protocol depth: `offensive-http3-attacks` (Operator) -> `offensive-websocket-security` (Operator)

API: `api-discovery-recon` (Foundations) -> `api-authn-authz` (Operator) -> `api-abuse-rate-limit` (Operator) -> `grpc-security-testing` (Operator)

Identity: `session-cookie-security` (Foundations) -> `offensive-jwt` (Operator) -> `offensive-oauth` (Operator) -> `identity-federation` (Advanced) -> `offensive-idp-attacks` (Advanced)

## Block 2 — Recon, network & Active Directory

Start: `offensive-osint-methodology` (Foundations) -> `offensive-osint` (Operator) -> `social-reconnaissance` (Operator) -> `persona-development` (Advanced) -> `offensive-dns-attacks` (Operator) -> `offensive-network-attacks` (Operator) -> `network-mitm` (Operator) -> `edge-device-exploitation` (Advanced)

Active Directory: `offensive-active-directory` (Operator) -> `kerberos-attacks` (Advanced) -> `adcs-abuse` (Advanced) -> `windows-internals` (Advanced)

## Block 3 — Wireless & RF

Start: `offensive-wifi` (Foundations) -> `offensive-wifi-recon` (Foundations) -> `offensive-wpa2-psk` (Operator) -> `offensive-wps` (Operator)

Then: `offensive-wpa3-sae` (Advanced) -> `offensive-wpa-enterprise` (Advanced) -> `offensive-evil-twin` (Operator) -> `offensive-bluetooth` (Operator) -> `offensive-zigbee-zwave` (Advanced) -> `offensive-lorawan-sdr` (Advanced) -> `offensive-gps-gnss-spoofing` (Advanced)

## Block 4 — Cloud, mobile & IoT

Cloud: `offensive-cloud` (Operator) -> `container-escape` (Advanced) -> `kubernetes-security` (Operator)

SaaS suites: `offensive-m365` (Operator) -> `offensive-google-workspace` (Operator)

Mobile: `offensive-mobile` (Operator) -> `mobile-runtime-instrumentation` (Advanced)

IoT: `offensive-iot` (Foundations) -> `firmware-pentest` (Operator) -> `hardware-interfaces` (Operator) -> `embedded-protocols` (Advanced) -> `fault-injection-side-channels` (Advanced) -> `rtos-security` (Advanced)

## Block 5 — Operations: initial access to post-exploitation

Start: `offensive-initial-access` (Operator) -> `privesc-linux` (Operator) -> `privesc-windows` (Operator) -> `lateral-movement` (Operator) -> `persistence-mechanisms` (Operator) -> `data-exfiltration` (Operator)

Advanced operations: `c2-infrastructure` (Advanced) -> `redteam-opsec` (Advanced) -> `offensive-edr-evasion` (Advanced) -> `offensive-shellcode` (Advanced) -> `keylogger-development` (Advanced) -> `offensive-advanced-redteam` (Advanced)

Supporting: `database-security` (Operator), `crypto-implementation-attacks` (Advanced), `tls-ssl-attacks` (Operator)

## Block 6 — Exploit development & fuzzing

Start: `offensive-basic-exploitation` (Foundations) -> `offensive-crash-analysis` (Operator) -> `offensive-mitigations` (Operator) -> `offensive-exploit-development` (Advanced) -> `pwn-chain` (Advanced)

Fuzzing & research: `offensive-fuzzing` (Operator) -> `fuzzing-harness-engineering` (Advanced) -> `offensive-bug-identification` (Operator) -> `offensive-vuln-classes` (Foundations)

## Block 7 — Human & supply-chain surfaces

`email-security-analysis` (Foundations) -> `phishing-campaigns` (Operator) -> `vishing-smishing` (Operator)

`supply-chain-attacks` (Operator) -> `dependency-confusion` (Operator) -> `cicd-pipeline-attacks` (Advanced)

## Block 8 — AI, OT & thick clients

`llm-security-testing` (Operator) -> `ai-agent-abuse` (Advanced)

`ot-ics-security` (Operator)

`thick-client-security` (Operator) -> `desktop-app-security` (Operator) -> `browser-extension-security` (Operator)

## Block 9 — Reverse engineering

Start: `reverse-engineering-general` (Foundations) -> `radare2-analysis` (Operator) -> `ghidra-reverse` (Operator) -> `ida-reverse` (Operator) -> `binary-ninja-reverse` (Advanced)

Platforms: `apk-reverse` (Operator) -> `dotnet-reverse` (Operator) -> `js-reverse` (Operator) -> `go-rust-reverse` (Advanced) -> `macos-reverse` (Advanced)

Specialist: `anti-analysis-techniques` (Advanced) -> `dsl-vm-reverse` (Advanced) -> `protocol-reverse` (Advanced) -> `binary-diff` (Advanced) -> `patch-diff-exploit` (Advanced)

## Block 10 — Blue team: operations, malware, forensics, threat, audit

Malware: `malware-analysis` (Operator) -> `malware-detection-content` (Operator)

Security operations: `soc-alert-triage` (Foundations) -> `siem-log-analysis` (Operator) -> `network-security-monitoring` (Operator) -> `edr-xdr-operations` (Operator) -> `soar-automation` (Operator)

Forensics & response: `digital-forensics` (Operator) -> `memory-forensics` (Advanced) -> `incident-response` (Operator)

Threat: `threat-intelligence` (Foundations) -> `threat-hunting` (Operator) -> `detection-engineering` (Operator)

Code audit (yellow team): `secure-code-review` (Foundations) -> `code-audit-sast` (Operator)

Reporting craft: `security-reporting` (Foundations) -> `case-evidence-review` (Operator)

Rapid assessment craft: `rapid-triage-fast-checking` (Operator) — the time-boxed methodology; read it before your first engagement, whatever your specialty.

## Block 11 — Purple team

Start after Blocks 5 and 10: `threat-informed-defense` (Operator) -> `adversary-emulation-testing` (Operator) -> `breach-attack-simulation` (Operator) -> `purple-team-operations` (Advanced)

## Block 12 — Specialist domains

Blockchain: `smart-contract-audit` (Operator) -> `wallet-signing-security` (Operator) -> `defi-protocol-attacks` (Advanced)

Physical: `badge-rfid-access` (Operator) -> `physical-entry` (Operator)

Automotive: `vehicle-can-ecu` (Advanced) -> `keyfob-telematics` (Advanced)

Telecom: `telecom-5g-security` (Advanced)

Governance & privacy (white team): `grc-risk-assessment` (Foundations) -> `privacy-engineering` (Operator) -> `threat-modeling` (Foundations) -> `appsec-program` (Foundations)

Games: `game-security-anticheat` (Operator)

---

*Levels are assigned by topic depth, honestly: a narrow topic at Operator is not "lesser" — it means a working practitioner can pick it up after the Foundations material in its block. If you are brand new to security entirely, start with Block 1 and Block 10's reporting craft, and read each flagship skill's prerequisites and Sources & references as your further-reading list.*
