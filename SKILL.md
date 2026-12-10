---
name: muse-red
description: Master router for the Muse-Red security library — two wings, one tree. Routes any authorized security task (offensive testing, reverse engineering, defensive analysis) to the correct specialist skill in Arsenal/ (155 skills, 36 categories, for agents). Humans learning the craft belong in Library/ (bilingual English/Indonesian teaching wing); point them there instead of routing them into a skill. Use when a task spans categories or the right specialist skill is unclear. Machine-readable map of the whole tree: tree.json.
---

# Muse-Red — Master Router

> One library, two wings. **Agents** work from `Arsenal/` — 155 specialist
> skills across 36 categories, loaded one at a time, on demand. **Humans**
> learn from `Library/` — the bilingual (English/Indonesian) teaching wing,
> written plain-language-first from absolute zero to professional depth.
> This file is the door between them: it routes agents into the Arsenal and
> points humans to the Library. The machine-readable index of the whole
> tree is [`tree.json`](tree.json).

| You are… | Go to | Why |
|---|---|---|
| An agent with an authorized security task | The one specialist `SKILL.md` in `Arsenal/` that matches the task (index below) | Each skill is self-contained — authorization gate, numbered workflow, technique tables, adversary grounding, self-check — and never requires reading another file first |
| A human who wants to learn or understand | [`Library/README.md`](Library/README.md) (English) or [`Library/README.id.md`](Library/README.id.md) (Bahasa Indonesia) | Chapters written as a teacher, every term explained; `LEARNING-PATH.md` orders the climb |
| Tooling that needs the map | [`tree.json`](tree.json) | Machine-readable index of both wings — navigate by it, do not guess paths |

## How routing works

1. **Check who is asking.** Agent task → route it (steps 2–5). Human
   learning → hand them the Library door above and stop; do not route a
   person into an Arsenal skill as reading material.
2. Match the task to one category in the index below (target type + intent + tooling).
3. Open that category's specialist `SKILL.md` in `Arsenal/` and follow its workflow.
4. If a task spans categories, start with `Arsenal/infrastructure/offensive-advanced-redteam` for multi-stage operations, or `Arsenal/reverse-engineering/reverse-engineering-general` for analysis-first work.
5. Report conclusions as Evidence -> Finding -> Path.

## Authorization gate (applies to every skill in this library)

> [!CAUTION]
> **Authorization gate.** Before any active testing: record the target, the scope, and the authorization (own system or explicit written permission) in the working notes. No authorization recorded = no active action. Local offline samples use an explicit offline-sample scope.

## The hat spectrum — how this library frames technique

This library teaches the **black-hat technique surface** — how real adversaries actually operate, including actor-group tactics tracked in MITRE ATT&CK Groups/Software and public vendor threat-intelligence reporting — strictly for **white-hat purposes**: authorized testing, adversary emulation, and defence. Knowing exactly how attacks work in the wild is what makes emulation realistic and detection honest.

**Gray-hat territory is treated explicitly, not ignored.** Independent research, responsible disclosure, and scope edge cases are covered as methodology with clear legal and ethical boundaries: coordinated disclosure timelines, safe-harbor and scope interpretation, what to do when research unintentionally lands outside scope, and the documentation discipline that keeps research defensible. The binding rule never changes: [SECURITY.md](SECURITY.md)'s authorized-use stance governs every skill — technique knowledge is neutral, authorization is not.

## Skill index — 155 skills, 36 categories

### Web Application — `Arsenal/web/` (24)

| Skill | Focus |
|---|---|
| [offensive-sqli](Arsenal/web/offensive-sqli/SKILL.md) | Error-based, blind, OOB, DB-specific payloads, ORM cases |
| [offensive-xss](Arsenal/web/offensive-xss/SKILL.md) | Stored, reflected, DOM-based, mutation XSS |
| [offensive-ssrf](Arsenal/web/offensive-ssrf/SKILL.md) | Cloud metadata pivots, filter bypass |
| [offensive-ssti](Arsenal/web/offensive-ssti/SKILL.md) | Engine fingerprinting, RCE chains, SSI/ESI injection |
| [offensive-xxe](Arsenal/web/offensive-xxe/SKILL.md) | OOB exfiltration, blind XXE techniques |
| [offensive-idor](Arsenal/web/offensive-idor/SKILL.md) | Enumeration, authorization bypass |
| [offensive-file-upload](Arsenal/web/offensive-file-upload/SKILL.md) | Extension bypass, polyglot files, webshell deployment |
| [offensive-rce](Arsenal/web/offensive-rce/SKILL.md) | Command injection, deserialization chains |
| [offensive-deserialization](Arsenal/web/offensive-deserialization/SKILL.md) | Java, PHP, .NET gadget chains |
| [offensive-race-condition](Arsenal/web/offensive-race-condition/SKILL.md) | TOCTOU, single-packet attacks, limit bypass |
| [offensive-request-smuggling](Arsenal/web/offensive-request-smuggling/SKILL.md) | CL.TE, TE.CL, HTTP/2 desync |
| [offensive-open-redirect](Arsenal/web/offensive-open-redirect/SKILL.md) | OAuth token theft, phishing, SSRF pivots |
| [offensive-parameter-pollution](Arsenal/web/offensive-parameter-pollution/SKILL.md) | WAF bypass, logic confusion |
| [offensive-graphql](Arsenal/web/offensive-graphql/SKILL.md) | Introspection abuse, batching, alias-based IDOR |
| [offensive-waf-bypass](Arsenal/web/offensive-waf-bypass/SKILL.md) | Encoding, chunked transfer, case mutation |
| [offensive-business-logic](Arsenal/web/offensive-business-logic/SKILL.md) | Workflow bypass, pricing abuse, multi-step chains |
| [offensive-csrf](Arsenal/web/offensive-csrf/SKILL.md) | Token failure modes, SameSite gaps, login CSRF, CSWSH |
| [offensive-cors](Arsenal/web/offensive-cors/SKILL.md) | Reflected origins, null origin, allowlist flaws, credentialed reads |
| [offensive-prototype-pollution](Arsenal/web/offensive-prototype-pollution/SKILL.md) | Merge sinks, client/server pollution, gadget chains |
| [offensive-nosql-injection](Arsenal/web/offensive-nosql-injection/SKILL.md) | Operator injection, blind regex extraction, Mongoose contexts |
| [offensive-ldap-xpath-injection](Arsenal/web/offensive-ldap-xpath-injection/SKILL.md) | Filter injection, blind LDAP/XPath inference, AD contexts |
| [offensive-cache-deception](Arsenal/web/offensive-cache-deception/SKILL.md) | Path-confusion deception, unkeyed-input poisoning, cache keys |
| [offensive-http3-attacks](Arsenal/web/offensive-http3-attacks/SKILL.md) | QUIC version negotiation & downgrade, 0-RTT replay, connection migration, gateway smuggling |
| [offensive-websocket-security](Arsenal/web/offensive-websocket-security/SKILL.md) | CSWSH, upgrade-handshake auth, per-message authorization, socket injection |

### API Security — `Arsenal/api/` (4)

| Skill | Focus |
|---|---|
| [api-discovery-recon](Arsenal/api/api-discovery-recon/SKILL.md) | Endpoint discovery, OpenAPI/GraphQL SDL recovery |
| [api-authn-authz](Arsenal/api/api-authn-authz/SKILL.md) | BOLA/BFLA, token handling, role matrices |
| [api-abuse-rate-limit](Arsenal/api/api-abuse-rate-limit/SKILL.md) | Rate-limit bypass, batching abuse, DoS surfaces |
| [grpc-security-testing](Arsenal/api/grpc-security-testing/SKILL.md) | Reflection abuse, per-method authorization, streaming abuse |

### Auth & Identity — `Arsenal/auth/` (5)

| Skill | Focus |
|---|---|
| [offensive-jwt](Arsenal/auth/offensive-jwt/SKILL.md) | alg:none, key confusion, secret cracking, claim tampering |
| [offensive-oauth](Arsenal/auth/offensive-oauth/SKILL.md) | Redirect URI abuse, token leakage, PKCE bypass |
| [identity-federation](Arsenal/auth/identity-federation/SKILL.md) | SAML/OIDC federation flows and misconfigurations |
| [session-cookie-security](Arsenal/auth/session-cookie-security/SKILL.md) | Session fixation, cookie flags, token storage |
| [offensive-idp-attacks](Arsenal/auth/offensive-idp-attacks/SKILL.md) | Okta attacks, AD FS, Golden SAML, pass-the-PRT |

### Active Directory & Windows — `Arsenal/active-directory/` (4)

| Skill | Focus |
|---|---|
| [offensive-active-directory](Arsenal/active-directory/offensive-active-directory/SKILL.md) | Kerberoast, ACL abuse, delegation, hybrid Entra ID |
| [adcs-abuse](Arsenal/active-directory/adcs-abuse/SKILL.md) | ESC1-ESC15 certificate template attacks |
| [kerberos-attacks](Arsenal/active-directory/kerberos-attacks/SKILL.md) | AS-REP roasting, ticket forgery, delegation abuse |
| [windows-internals](Arsenal/active-directory/windows-internals/SKILL.md) | Tokens, integrity levels, AppContainer, UAC, WDAC, CFG/CET, VBS/Credential Guard, boundary model |

### Reconnaissance — `Arsenal/recon/` (5)

| Skill | Focus |
|---|---|
| [offensive-osint](Arsenal/recon/offensive-osint/SKILL.md) | recon-ng, theHarvester, Maltego, SpiderFoot |
| [offensive-osint-methodology](Arsenal/recon/offensive-osint-methodology/SKILL.md) | Structured intelligence collection and analysis |
| [social-reconnaissance](Arsenal/recon/social-reconnaissance/SKILL.md) | People and social-media profiling, username enumeration, organisational mapping |
| [offensive-dns-attacks](Arsenal/recon/offensive-dns-attacks/SKILL.md) | AXFR, NSEC walking, dangling-record takeover |
| [persona-development](Arsenal/recon/persona-development/SKILL.md) | Resource-development personas: design, backstopping, aging, OPSEC, burn criteria |

### Network Attacks — `Arsenal/network/` (3)

| Skill | Focus |
|---|---|
| [offensive-network-attacks](Arsenal/network/offensive-network-attacks/SKILL.md) | ARP, VLAN, routing and protocol poisoning |
| [network-mitm](Arsenal/network/network-mitm/SKILL.md) | Interception, credential relay, downgrade attacks |
| [edge-device-exploitation](Arsenal/network/edge-device-exploitation/SKILL.md) | VPN gateways, appliance CVE classes, VoIP/SIP, printers |

### Wireless & RF — `Arsenal/wireless/` (11)

| Skill | Focus |
|---|---|
| [offensive-wifi](Arsenal/wireless/offensive-wifi/SKILL.md) | 802.11 assessment entrypoint |
| [offensive-wifi-recon](Arsenal/wireless/offensive-wifi-recon/SKILL.md) | Adapter setup, monitor mode, airspace mapping |
| [offensive-wpa2-psk](Arsenal/wireless/offensive-wpa2-psk/SKILL.md) | Handshake capture, PMKID extraction, cracking |
| [offensive-wpa3-sae](Arsenal/wireless/offensive-wpa3-sae/SKILL.md) | Transition downgrade, Dragonblood, side channels |
| [offensive-wpa-enterprise](Arsenal/wireless/offensive-wpa-enterprise/SKILL.md) | Credential relay, evil-twin RADIUS, certificate abuse |
| [offensive-wps](Arsenal/wireless/offensive-wps/SKILL.md) | Pixie Dust, online PIN brute force, vendor PINs |
| [offensive-evil-twin](Arsenal/wireless/offensive-evil-twin/SKILL.md) | KARMA, Mana, captive portal credential capture |
| [offensive-bluetooth](Arsenal/wireless/offensive-bluetooth/SKILL.md) | GATT enumeration, pairing downgrade, sniffing, MITM |
| [offensive-zigbee-zwave](Arsenal/wireless/offensive-zigbee-zwave/SKILL.md) | 802.15.4 mesh, Touchlink abuse, S0/S2 attacks |
| [offensive-lorawan-sdr](Arsenal/wireless/offensive-lorawan-sdr/SKILL.md) | ABP/OTAA attacks, KeeLoq, replay, TPMS, SDR research |
| [offensive-gps-gnss-spoofing](Arsenal/wireless/offensive-gps-gnss-spoofing/SKILL.md) | Synthesized spoofing, meaconing, receiver testing, OSNMA |

### Cloud & Kubernetes — `Arsenal/cloud/` (5)

| Skill | Focus |
|---|---|
| [offensive-cloud](Arsenal/cloud/offensive-cloud/SKILL.md) | Privilege escalation, IMDS abuse, cross-account pivots |
| [container-escape](Arsenal/cloud/container-escape/SKILL.md) | Container breakouts, runtime misconfiguration |
| [kubernetes-security](Arsenal/cloud/kubernetes-security/SKILL.md) | Cluster exploitation, RBAC abuse, pod escapes |
| [offensive-m365](Arsenal/cloud/offensive-m365/SKILL.md) | Exchange rules, SharePoint sharing, Teams, consent grants |
| [offensive-google-workspace](Arsenal/cloud/offensive-google-workspace/SKILL.md) | Admin abuse, OAuth consent, Drive sharing, domain-wide delegation |

### Mobile — `Arsenal/mobile/` (2)

| Skill | Focus |
|---|---|
| [offensive-mobile](Arsenal/mobile/offensive-mobile/SKILL.md) | Android and iOS application testing, OWASP MASTG |
| [mobile-runtime-instrumentation](Arsenal/mobile/mobile-runtime-instrumentation/SKILL.md) | Frida/Objection, pinning and root-detection bypass |

### IoT, Firmware & Hardware — `Arsenal/iot/` (6)

| Skill | Focus |
|---|---|
| [offensive-iot](Arsenal/iot/offensive-iot/SKILL.md) | Hardware, firmware, RTOS, MQTT/CoAP |
| [firmware-pentest](Arsenal/iot/firmware-pentest/SKILL.md) | OWASP FSTM: extraction, emulation, fuzzing, exploitation |
| [hardware-interfaces](Arsenal/iot/hardware-interfaces/SKILL.md) | UART/JTAG/SWD, read-only extraction, handoff |
| [embedded-protocols](Arsenal/iot/embedded-protocols/SKILL.md) | ICS/embedded protocols, bus analysis |
| [fault-injection-side-channels](Arsenal/iot/fault-injection-side-channels/SKILL.md) | Voltage/EM glitching, power analysis, secure-boot bypass |
| [rtos-security](Arsenal/iot/rtos-security/SKILL.md) | Task/privilege models, MPU isolation, bundled network stacks, RTOS firmware analysis |

### Infrastructure & Red Team Ops — `Arsenal/infrastructure/` (7)

| Skill | Focus |
|---|---|
| [offensive-initial-access](Arsenal/infrastructure/offensive-initial-access/SKILL.md) | Phishing payloads, drive-by delivery, supply vectors |
| [offensive-advanced-redteam](Arsenal/infrastructure/offensive-advanced-redteam/SKILL.md) | Full kill chain, C2 infrastructure, OPSEC, persistence |
| [offensive-edr-evasion](Arsenal/infrastructure/offensive-edr-evasion/SKILL.md) | Userland unhooking, indirect syscalls, PPID spoofing |
| [offensive-shellcode](Arsenal/infrastructure/offensive-shellcode/SKILL.md) | Writing, encoding, injection, position-independent code |
| [c2-infrastructure](Arsenal/infrastructure/c2-infrastructure/SKILL.md) | Redirectors, domain fronting concepts, OPSEC, detection |
| [redteam-opsec](Arsenal/infrastructure/redteam-opsec/SKILL.md) | Tradecraft, attribution management, engagement hygiene |
| [keylogger-development](Arsenal/infrastructure/keylogger-development/SKILL.md) | Input-capture tradecraft: hooks, polling, kernel and form-grabbing, ATT&CK T1056.001 |

### Exploit Development & Pwn — `Arsenal/exploit-dev/` (5)

| Skill | Focus |
|---|---|
| [offensive-exploit-development](Arsenal/exploit-dev/offensive-exploit-development/SKILL.md) | Stack/heap corruption, ROP, mitigation bypass |
| [offensive-basic-exploitation](Arsenal/exploit-dev/offensive-basic-exploitation/SKILL.md) | Linux exploitation, beginner to intermediate |
| [offensive-crash-analysis](Arsenal/exploit-dev/offensive-crash-analysis/SKILL.md) | Exploitability assessment, root-cause analysis |
| [offensive-mitigations](Arsenal/exploit-dev/offensive-mitigations/SKILL.md) | ASLR, CFG, CET, PAC analysis and bypass |
| [pwn-chain](Arsenal/exploit-dev/pwn-chain/SKILL.md) | From reverse engineering to a stable working exploit |

### Fuzzing & Vulnerability Research — `Arsenal/fuzzing/` (4)

| Skill | Focus |
|---|---|
| [offensive-fuzzing](Arsenal/fuzzing/offensive-fuzzing/SKILL.md) | libFuzzer, AFL++, coverage-guided strategies |
| [fuzzing-harness-engineering](Arsenal/fuzzing/fuzzing-harness-engineering/SKILL.md) | Harness design, corpus management, triage pipelines |
| [offensive-bug-identification](Arsenal/fuzzing/offensive-bug-identification/SKILL.md) | Code review patterns, static analysis triggers |
| [offensive-vuln-classes](Arsenal/fuzzing/offensive-vuln-classes/SKILL.md) | Taxonomy, real-world examples, classification |

### Cryptography — `Arsenal/cryptography/` (2)

| Skill | Focus |
|---|---|
| [crypto-implementation-attacks](Arsenal/cryptography/crypto-implementation-attacks/SKILL.md) | Padding oracles, nonce misuse, weak randomness |
| [tls-ssl-attacks](Arsenal/cryptography/tls-ssl-attacks/SKILL.md) | Protocol downgrade, certificate and configuration flaws |

### Privilege Escalation — `Arsenal/privilege-escalation/` (2)

| Skill | Focus |
|---|---|
| [privesc-linux](Arsenal/privilege-escalation/privesc-linux/SKILL.md) | Kernel, SUID, capabilities, cron, service abuse |
| [privesc-windows](Arsenal/privilege-escalation/privesc-windows/SKILL.md) | Tokens, services, UAC, credential stores |

### Post-Exploitation & C2 — `Arsenal/post-exploitation/` (3)

| Skill | Focus |
|---|---|
| [lateral-movement](Arsenal/post-exploitation/lateral-movement/SKILL.md) | Pass-the-hash/ticket, remote services, pivoting |
| [persistence-mechanisms](Arsenal/post-exploitation/persistence-mechanisms/SKILL.md) | Userland and system persistence across platforms |
| [data-exfiltration](Arsenal/post-exploitation/data-exfiltration/SKILL.md) | Channels, staging, detection surfaces |

### Database Security — `Arsenal/database/` (1)

| Skill | Focus |
|---|---|
| [database-security](Arsenal/database/database-security/SKILL.md) | MySQL/PG/MSSQL/Mongo/Redis exposure and configuration |

### Email & Social Engineering — `Arsenal/social-engineering/` (3)

| Skill | Focus |
|---|---|
| [phishing-campaigns](Arsenal/social-engineering/phishing-campaigns/SKILL.md) | Campaign design, infrastructure, measurement |
| [email-security-analysis](Arsenal/social-engineering/email-security-analysis/SKILL.md) | SPF/DKIM/DMARC, BEC, header and payload analysis |
| [vishing-smishing](Arsenal/social-engineering/vishing-smishing/SKILL.md) | Voice and SMS social engineering operations |

### Supply Chain & CI/CD — `Arsenal/supply-chain/` (3)

| Skill | Focus |
|---|---|
| [supply-chain-attacks](Arsenal/supply-chain/supply-chain-attacks/SKILL.md) | Dependency confusion, build integrity, SBOM/SCA |
| [dependency-confusion](Arsenal/supply-chain/dependency-confusion/SKILL.md) | Namespace hijacking across package ecosystems |
| [cicd-pipeline-attacks](Arsenal/supply-chain/cicd-pipeline-attacks/SKILL.md) | Pipeline exploitation, secrets extraction |

### AI / LLM Security — `Arsenal/ai-security/` (2)

| Skill | Focus |
|---|---|
| [llm-security-testing](Arsenal/ai-security/llm-security-testing/SKILL.md) | OWASP LLM Top 10, prompt injection, RAG poisoning |
| [ai-agent-abuse](Arsenal/ai-security/ai-agent-abuse/SKILL.md) | Tool abuse, memory poisoning, agent hijacking |

### OT / ICS — `Arsenal/ot-ics/` (1)

| Skill | Focus |
|---|---|
| [ot-ics-security](Arsenal/ot-ics/ot-ics-security/SKILL.md) | Purdue model, PLC/SCADA, passive-first assessment |

### Thick Client & Browser — `Arsenal/thick-client/` (3)

| Skill | Focus |
|---|---|
| [thick-client-security](Arsenal/thick-client/thick-client-security/SKILL.md) | Desktop C/S, local storage, IPC, update channels |
| [browser-extension-security](Arsenal/thick-client/browser-extension-security/SKILL.md) | Chrome/Firefox extensions, MV3 workers, permission surface |
| [desktop-app-security](Arsenal/thick-client/desktop-app-security/SKILL.md) | Electron and native desktop attack surfaces |

### Reverse Engineering — `Arsenal/reverse-engineering/` (15)

| Skill | Focus |
|---|---|
| [reverse-engineering-general](Arsenal/reverse-engineering/reverse-engineering-general/SKILL.md) | GDB/Frida/angr, anti-analysis, cross-platform RE, CTF patterns |
| [apk-reverse](Arsenal/reverse-engineering/apk-reverse/SKILL.md) | APK unpacking, jadx, smali patching, Frida hooks, repackaging |
| [dotnet-reverse](Arsenal/reverse-engineering/dotnet-reverse/SKILL.md) | dnSpyEx, deobfuscation, IL patching, Sharp* tool analysis |
| [js-reverse](Arsenal/reverse-engineering/js-reverse/SKILL.md) | Browser signing, crypto parameter analysis, runtime sampling |
| [ida-reverse](Arsenal/reverse-engineering/ida-reverse/SKILL.md) | Decompilation, disassembly, data-flow, cross-references |
| [ghidra-reverse](Arsenal/reverse-engineering/ghidra-reverse/SKILL.md) | Open-source decompilation, headless analysis |
| [binary-ninja-reverse](Arsenal/reverse-engineering/binary-ninja-reverse/SKILL.md) | HLIL/MLIL/LLIL, Python API |
| [radare2-analysis](Arsenal/reverse-engineering/radare2-analysis/SKILL.md) | CLI binary recon, disassembly, patching |
| [go-rust-reverse](Arsenal/reverse-engineering/go-rust-reverse/SKILL.md) | Stripped binaries, pclntab, panic strings |
| [macos-reverse](Arsenal/reverse-engineering/macos-reverse/SKILL.md) | Code signing, ObjC/Swift, LaunchAgents, samples |
| [dsl-vm-reverse](Arsenal/reverse-engineering/dsl-vm-reverse/SKILL.md) | Custom JS VMs, opcode analysis, risk-control engines |
| [binary-diff](Arsenal/reverse-engineering/binary-diff/SKILL.md) | Cross-version symbol migration, missing PDB inference |
| [patch-diff-exploit](Arsenal/reverse-engineering/patch-diff-exploit/SKILL.md) | Vendor patch analysis, vulnerability location, PoC development |
| [protocol-reverse](Arsenal/reverse-engineering/protocol-reverse/SKILL.md) | Custom binary protocols, Protobuf/gRPC, PCAP layouts |
| [anti-analysis-techniques](Arsenal/reverse-engineering/anti-analysis-techniques/SKILL.md) | Debugger/VM detection, packing, obfuscation countermeasures |

### Malware Analysis — `Arsenal/malware/` (2)

| Skill | Focus |
|---|---|
| [malware-analysis](Arsenal/malware/malware-analysis/SKILL.md) | Six-stage analysis, sandbox orchestration, anti-analysis |
| [malware-detection-content](Arsenal/malware/malware-detection-content/SKILL.md) | YARA/Sigma authoring, detection validation |

### Security Operations (SOC) — `Arsenal/security-operations/` (5)

| Skill | Focus |
|---|---|
| [soc-alert-triage](Arsenal/security-operations/soc-alert-triage/SKILL.md) | Alert fidelity, severity judgement, case handling, escalation, FP tuning |
| [siem-log-analysis](Arsenal/security-operations/siem-log-analysis/SKILL.md) | SPL, KQL, and Elastic queries, log sources, triage patterns, hunting pivots |
| [network-security-monitoring](Arsenal/security-operations/network-security-monitoring/SKILL.md) | Zeek logs, Suricata alerts, flow analysis, beaconing and C2 detection |
| [edr-xdr-operations](Arsenal/security-operations/edr-xdr-operations/SKILL.md) | Endpoint telemetry, Sysmon analysis, alert investigation, host containment, exclusion tuning |
| [soar-automation](Arsenal/security-operations/soar-automation/SKILL.md) | Playbook design, enrichment and triage automation, human-in-the-loop gates, guardrails |

### Digital Forensics & IR — `Arsenal/forensics/` (3)

| Skill | Focus |
|---|---|
| [digital-forensics](Arsenal/forensics/digital-forensics/SKILL.md) | Disk/memory timelines, PCAP analysis, IR preservation |
| [memory-forensics](Arsenal/forensics/memory-forensics/SKILL.md) | RAM acquisition and analysis, artefact recovery |
| [incident-response](Arsenal/forensics/incident-response/SKILL.md) | Triage, containment, eradication, lessons learned |

### Threat Hunting & Intelligence — `Arsenal/threat/` (3)

| Skill | Focus |
|---|---|
| [threat-hunting](Arsenal/threat/threat-hunting/SKILL.md) | Hypothesis-driven hunting, detection engineering validation |
| [threat-intelligence](Arsenal/threat/threat-intelligence/SKILL.md) | IOC enrichment, campaign correlation, independent verification |
| [detection-engineering](Arsenal/threat/detection-engineering/SKILL.md) | Sigma rules, detection-as-code, coverage mapping |

### Code Audit — `Arsenal/code-audit/` (2)

| Skill | Focus |
|---|---|
| [code-audit-sast](Arsenal/code-audit/code-audit-sast/SKILL.md) | Semgrep/CodeQL, dangerous APIs, auth review |
| [secure-code-review](Arsenal/code-audit/secure-code-review/SKILL.md) | Manual review methodology, ASVS mapping |

### Utility & Reporting — `Arsenal/utility/` (3)

| Skill | Focus |
|---|---|
| [security-reporting](Arsenal/utility/security-reporting/SKILL.md) | Professional engagement reports, Evidence-Finding-Path |
| [case-evidence-review](Arsenal/utility/case-evidence-review/SKILL.md) | Scope validation, evidence traceability, artefact hashing |
| [rapid-triage-fast-checking](Arsenal/utility/rapid-triage-fast-checking/SKILL.md) | Time-boxed quick-win checklists per surface, coverage honesty |

### Blockchain & Smart Contracts — `Arsenal/blockchain/` (3)

| Skill | Focus |
|---|---|
| [smart-contract-audit](Arsenal/blockchain/smart-contract-audit/SKILL.md) | EVM contract flaws, reentrancy, access control |
| [defi-protocol-attacks](Arsenal/blockchain/defi-protocol-attacks/SKILL.md) | Oracle manipulation, flash loans, MEV surfaces |
| [wallet-signing-security](Arsenal/blockchain/wallet-signing-security/SKILL.md) | Key management, signing UX attacks, approval abuse |

### Physical Security — `Arsenal/physical/` (2)

| Skill | Focus |
|---|---|
| [badge-rfid-access](Arsenal/physical/badge-rfid-access/SKILL.md) | Card cloning, reader attacks, access control flaws |
| [physical-entry](Arsenal/physical/physical-entry/SKILL.md) | Tailgating, pretexting, on-site assessment |

### Automotive Security — `Arsenal/automotive/` (2)

| Skill | Focus |
|---|---|
| [vehicle-can-ecu](Arsenal/automotive/vehicle-can-ecu/SKILL.md) | CAN analysis, ECU interfaces, diagnostic abuse |
| [keyfob-telematics](Arsenal/automotive/keyfob-telematics/SKILL.md) | Relay attacks, telematics platforms, mobile pairing |

### Telecom & 5G — `Arsenal/telecom/` (1)

| Skill | Focus |
|---|---|
| [telecom-5g-security](Arsenal/telecom/telecom-5g-security/SKILL.md) | SS7/Diameter concepts, 5G core surfaces, SIM/eSIM |

### GRC, Compliance & Privacy — `Arsenal/grc-privacy/` (4)

| Skill | Focus |
|---|---|
| [grc-risk-assessment](Arsenal/grc-privacy/grc-risk-assessment/SKILL.md) | Risk registers, control mapping, assessment methodology |
| [privacy-engineering](Arsenal/grc-privacy/privacy-engineering/SKILL.md) | Data flows, tracking surfaces, privacy-by-design review |
| [threat-modeling](Arsenal/grc-privacy/threat-modeling/SKILL.md) | STRIDE, PASTA, attack trees, LINDDUN |
| [appsec-program](Arsenal/grc-privacy/appsec-program/SKILL.md) | SSDF gates, SSVC triage, SLA design, SAMM maturity |

### Game Security — `Arsenal/game/` (1)

| Skill | Focus |
|---|---|
| [game-security-anticheat](Arsenal/game/game-security-anticheat/SKILL.md) | Client trust flaws, memory manipulation, anti-cheat design |

### Purple Team — `Arsenal/purple-team/` (4)

| Skill | Focus |
|---|---|
| [purple-team-operations](Arsenal/purple-team/purple-team-operations/SKILL.md) | ATT&CK-mapped adversary emulation with defenders, detection feedback loops, exercise design, detection/response measurement, continuous validation |
| [adversary-emulation-testing](Arsenal/purple-team/adversary-emulation-testing/SKILL.md) | Atomic Red Team, MITRE CALDERA, emulation plans, atomic test coverage mapped to detections |
| [threat-informed-defense](Arsenal/purple-team/threat-informed-defense/SKILL.md) | ATT&CK-mapped defenses, coverage-gap analysis, control prioritisation by adversary behaviour |
| [breach-attack-simulation](Arsenal/purple-team/breach-attack-simulation/SKILL.md) | BAS platforms, continuous control validation, simulation vs manual emulation, acting on results |
