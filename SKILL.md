---
name: muse-red
description: Master router for the Muse-Red security skill library. Routes any authorized security task (offensive testing, reverse engineering, defensive analysis) to the correct specialist skill in Skills/. Use when a task spans categories or the right specialist skill is unclear.
---

# Muse-Red — Master Router

> One file that maps the whole library. Read this first: find the category, open exactly one specialist `SKILL.md`, work from it. Every specialist skill is self-contained — it never requires reading another file first.

## Authorization gate (applies to every skill in this library)

> [!CAUTION]
> **Authorization gate.** Before any active testing: record the target, the scope, and the authorization (own system or explicit written permission) in the working notes. No authorization recorded = no active action. Local offline samples use an explicit offline-sample scope.

## The hat spectrum — how this library frames technique

This library teaches the **black-hat technique surface** — how real adversaries actually operate, including actor-group tactics tracked in MITRE ATT&CK Groups/Software and public vendor threat-intelligence reporting — strictly for **white-hat purposes**: authorized testing, adversary emulation, and defence. Knowing exactly how attacks work in the wild is what makes emulation realistic and detection honest.

**Gray-hat territory is treated explicitly, not ignored.** Independent research, responsible disclosure, and scope edge cases are covered as methodology with clear legal and ethical boundaries: coordinated disclosure timelines, safe-harbor and scope interpretation, what to do when research unintentionally lands outside scope, and the documentation discipline that keeps research defensible. The binding rule never changes: [SECURITY.md](SECURITY.md)'s authorized-use stance governs every skill — technique knowledge is neutral, authorization is not.

## Audiences

This library is written **for Muse first** (install paths, triggers, and tooling references assume Muse), is **portable to other AI agents** (plain Markdown, standard Agent Skills frontmatter, no Muse-proprietary syntax — tooling sections name the capability first, example tools second), and is **readable by humans as a study text** (see `LEARNING-PATH.md` for ordered learning routes and per-skill difficulty levels).

## How routing works

1. Match the task to one category in the index below (target type + intent + tooling).
2. Open that category's specialist `SKILL.md` and follow its workflow.
3. If a task spans categories, start with `Skills/infrastructure/offensive-advanced-redteam` for multi-stage operations, or `Skills/reverse-engineering/reverse-engineering-general` for analysis-first work.
4. Report conclusions as Evidence -> Finding -> Path.

## Skill index — 155 skills, 36 categories

### Web Application — `Skills/web/` (24)

| Skill | Focus |
|---|---|
| [offensive-sqli](Skills/web/offensive-sqli/SKILL.md) | Error-based, blind, OOB, DB-specific payloads, ORM cases |
| [offensive-xss](Skills/web/offensive-xss/SKILL.md) | Stored, reflected, DOM-based, mutation XSS |
| [offensive-ssrf](Skills/web/offensive-ssrf/SKILL.md) | Cloud metadata pivots, filter bypass |
| [offensive-ssti](Skills/web/offensive-ssti/SKILL.md) | Engine fingerprinting, RCE chains, SSI/ESI injection |
| [offensive-xxe](Skills/web/offensive-xxe/SKILL.md) | OOB exfiltration, blind XXE techniques |
| [offensive-idor](Skills/web/offensive-idor/SKILL.md) | Enumeration, authorization bypass |
| [offensive-file-upload](Skills/web/offensive-file-upload/SKILL.md) | Extension bypass, polyglot files, webshell deployment |
| [offensive-rce](Skills/web/offensive-rce/SKILL.md) | Command injection, deserialization chains |
| [offensive-deserialization](Skills/web/offensive-deserialization/SKILL.md) | Java, PHP, .NET gadget chains |
| [offensive-race-condition](Skills/web/offensive-race-condition/SKILL.md) | TOCTOU, single-packet attacks, limit bypass |
| [offensive-request-smuggling](Skills/web/offensive-request-smuggling/SKILL.md) | CL.TE, TE.CL, HTTP/2 desync |
| [offensive-open-redirect](Skills/web/offensive-open-redirect/SKILL.md) | OAuth token theft, phishing, SSRF pivots |
| [offensive-parameter-pollution](Skills/web/offensive-parameter-pollution/SKILL.md) | WAF bypass, logic confusion |
| [offensive-graphql](Skills/web/offensive-graphql/SKILL.md) | Introspection abuse, batching, alias-based IDOR |
| [offensive-waf-bypass](Skills/web/offensive-waf-bypass/SKILL.md) | Encoding, chunked transfer, case mutation |
| [offensive-business-logic](Skills/web/offensive-business-logic/SKILL.md) | Workflow bypass, pricing abuse, multi-step chains |
| [offensive-csrf](Skills/web/offensive-csrf/SKILL.md) | Token failure modes, SameSite gaps, login CSRF, CSWSH |
| [offensive-cors](Skills/web/offensive-cors/SKILL.md) | Reflected origins, null origin, allowlist flaws, credentialed reads |
| [offensive-prototype-pollution](Skills/web/offensive-prototype-pollution/SKILL.md) | Merge sinks, client/server pollution, gadget chains |
| [offensive-nosql-injection](Skills/web/offensive-nosql-injection/SKILL.md) | Operator injection, blind regex extraction, Mongoose contexts |
| [offensive-ldap-xpath-injection](Skills/web/offensive-ldap-xpath-injection/SKILL.md) | Filter injection, blind LDAP/XPath inference, AD contexts |
| [offensive-cache-deception](Skills/web/offensive-cache-deception/SKILL.md) | Path-confusion deception, unkeyed-input poisoning, cache keys |
| [offensive-http3-attacks](Skills/web/offensive-http3-attacks/SKILL.md) | QUIC version negotiation & downgrade, 0-RTT replay, connection migration, gateway smuggling |
| [offensive-websocket-security](Skills/web/offensive-websocket-security/SKILL.md) | CSWSH, upgrade-handshake auth, per-message authorization, socket injection |

### API Security — `Skills/api/` (4)

| Skill | Focus |
|---|---|
| [api-discovery-recon](Skills/api/api-discovery-recon/SKILL.md) | Endpoint discovery, OpenAPI/GraphQL SDL recovery |
| [api-authn-authz](Skills/api/api-authn-authz/SKILL.md) | BOLA/BFLA, token handling, role matrices |
| [api-abuse-rate-limit](Skills/api/api-abuse-rate-limit/SKILL.md) | Rate-limit bypass, batching abuse, DoS surfaces |
| [grpc-security-testing](Skills/api/grpc-security-testing/SKILL.md) | Reflection abuse, per-method authorization, streaming abuse |

### Auth & Identity — `Skills/auth/` (5)

| Skill | Focus |
|---|---|
| [offensive-jwt](Skills/auth/offensive-jwt/SKILL.md) | alg:none, key confusion, secret cracking, claim tampering |
| [offensive-oauth](Skills/auth/offensive-oauth/SKILL.md) | Redirect URI abuse, token leakage, PKCE bypass |
| [identity-federation](Skills/auth/identity-federation/SKILL.md) | SAML/OIDC federation flows and misconfigurations |
| [session-cookie-security](Skills/auth/session-cookie-security/SKILL.md) | Session fixation, cookie flags, token storage |
| [offensive-idp-attacks](Skills/auth/offensive-idp-attacks/SKILL.md) | Okta attacks, AD FS, Golden SAML, pass-the-PRT |

### Active Directory & Windows — `Skills/active-directory/` (4)

| Skill | Focus |
|---|---|
| [offensive-active-directory](Skills/active-directory/offensive-active-directory/SKILL.md) | Kerberoast, ACL abuse, delegation, hybrid Entra ID |
| [adcs-abuse](Skills/active-directory/adcs-abuse/SKILL.md) | ESC1-ESC15 certificate template attacks |
| [kerberos-attacks](Skills/active-directory/kerberos-attacks/SKILL.md) | AS-REP roasting, ticket forgery, delegation abuse |
| [windows-internals](Skills/active-directory/windows-internals/SKILL.md) | Tokens, integrity levels, AppContainer, UAC, WDAC, CFG/CET, VBS/Credential Guard, boundary model |

### Reconnaissance — `Skills/recon/` (5)

| Skill | Focus |
|---|---|
| [offensive-osint](Skills/recon/offensive-osint/SKILL.md) | recon-ng, theHarvester, Maltego, SpiderFoot |
| [offensive-osint-methodology](Skills/recon/offensive-osint-methodology/SKILL.md) | Structured intelligence collection and analysis |
| [social-reconnaissance](Skills/recon/social-reconnaissance/SKILL.md) | People and social-media profiling, username enumeration, organisational mapping |
| [offensive-dns-attacks](Skills/recon/offensive-dns-attacks/SKILL.md) | AXFR, NSEC walking, dangling-record takeover |
| [persona-development](Skills/recon/persona-development/SKILL.md) | Resource-development personas: design, backstopping, aging, OPSEC, burn criteria |

### Network Attacks — `Skills/network/` (3)

| Skill | Focus |
|---|---|
| [offensive-network-attacks](Skills/network/offensive-network-attacks/SKILL.md) | ARP, VLAN, routing and protocol poisoning |
| [network-mitm](Skills/network/network-mitm/SKILL.md) | Interception, credential relay, downgrade attacks |
| [edge-device-exploitation](Skills/network/edge-device-exploitation/SKILL.md) | VPN gateways, appliance CVE classes, VoIP/SIP, printers |

### Wireless & RF — `Skills/wireless/` (11)

| Skill | Focus |
|---|---|
| [offensive-wifi](Skills/wireless/offensive-wifi/SKILL.md) | 802.11 assessment entrypoint |
| [offensive-wifi-recon](Skills/wireless/offensive-wifi-recon/SKILL.md) | Adapter setup, monitor mode, airspace mapping |
| [offensive-wpa2-psk](Skills/wireless/offensive-wpa2-psk/SKILL.md) | Handshake capture, PMKID extraction, cracking |
| [offensive-wpa3-sae](Skills/wireless/offensive-wpa3-sae/SKILL.md) | Transition downgrade, Dragonblood, side channels |
| [offensive-wpa-enterprise](Skills/wireless/offensive-wpa-enterprise/SKILL.md) | Credential relay, evil-twin RADIUS, certificate abuse |
| [offensive-wps](Skills/wireless/offensive-wps/SKILL.md) | Pixie Dust, online PIN brute force, vendor PINs |
| [offensive-evil-twin](Skills/wireless/offensive-evil-twin/SKILL.md) | KARMA, Mana, captive portal credential capture |
| [offensive-bluetooth](Skills/wireless/offensive-bluetooth/SKILL.md) | GATT enumeration, pairing downgrade, sniffing, MITM |
| [offensive-zigbee-zwave](Skills/wireless/offensive-zigbee-zwave/SKILL.md) | 802.15.4 mesh, Touchlink abuse, S0/S2 attacks |
| [offensive-lorawan-sdr](Skills/wireless/offensive-lorawan-sdr/SKILL.md) | ABP/OTAA attacks, KeeLoq, replay, TPMS, SDR research |
| [offensive-gps-gnss-spoofing](Skills/wireless/offensive-gps-gnss-spoofing/SKILL.md) | Synthesized spoofing, meaconing, receiver testing, OSNMA |

### Cloud & Kubernetes — `Skills/cloud/` (5)

| Skill | Focus |
|---|---|
| [offensive-cloud](Skills/cloud/offensive-cloud/SKILL.md) | Privilege escalation, IMDS abuse, cross-account pivots |
| [container-escape](Skills/cloud/container-escape/SKILL.md) | Container breakouts, runtime misconfiguration |
| [kubernetes-security](Skills/cloud/kubernetes-security/SKILL.md) | Cluster exploitation, RBAC abuse, pod escapes |
| [offensive-m365](Skills/cloud/offensive-m365/SKILL.md) | Exchange rules, SharePoint sharing, Teams, consent grants |
| [offensive-google-workspace](Skills/cloud/offensive-google-workspace/SKILL.md) | Admin abuse, OAuth consent, Drive sharing, domain-wide delegation |

### Mobile — `Skills/mobile/` (2)

| Skill | Focus |
|---|---|
| [offensive-mobile](Skills/mobile/offensive-mobile/SKILL.md) | Android and iOS application testing, OWASP MASTG |
| [mobile-runtime-instrumentation](Skills/mobile/mobile-runtime-instrumentation/SKILL.md) | Frida/Objection, pinning and root-detection bypass |

### IoT, Firmware & Hardware — `Skills/iot/` (6)

| Skill | Focus |
|---|---|
| [offensive-iot](Skills/iot/offensive-iot/SKILL.md) | Hardware, firmware, RTOS, MQTT/CoAP |
| [firmware-pentest](Skills/iot/firmware-pentest/SKILL.md) | OWASP FSTM: extraction, emulation, fuzzing, exploitation |
| [hardware-interfaces](Skills/iot/hardware-interfaces/SKILL.md) | UART/JTAG/SWD, read-only extraction, handoff |
| [embedded-protocols](Skills/iot/embedded-protocols/SKILL.md) | ICS/embedded protocols, bus analysis |
| [fault-injection-side-channels](Skills/iot/fault-injection-side-channels/SKILL.md) | Voltage/EM glitching, power analysis, secure-boot bypass |
| [rtos-security](Skills/iot/rtos-security/SKILL.md) | Task/privilege models, MPU isolation, bundled network stacks, RTOS firmware analysis |

### Infrastructure & Red Team Ops — `Skills/infrastructure/` (7)

| Skill | Focus |
|---|---|
| [offensive-initial-access](Skills/infrastructure/offensive-initial-access/SKILL.md) | Phishing payloads, drive-by delivery, supply vectors |
| [offensive-advanced-redteam](Skills/infrastructure/offensive-advanced-redteam/SKILL.md) | Full kill chain, C2 infrastructure, OPSEC, persistence |
| [offensive-edr-evasion](Skills/infrastructure/offensive-edr-evasion/SKILL.md) | Userland unhooking, indirect syscalls, PPID spoofing |
| [offensive-shellcode](Skills/infrastructure/offensive-shellcode/SKILL.md) | Writing, encoding, injection, position-independent code |
| [c2-infrastructure](Skills/infrastructure/c2-infrastructure/SKILL.md) | Redirectors, domain fronting concepts, OPSEC, detection |
| [redteam-opsec](Skills/infrastructure/redteam-opsec/SKILL.md) | Tradecraft, attribution management, engagement hygiene |
| [keylogger-development](Skills/infrastructure/keylogger-development/SKILL.md) | Input-capture tradecraft: hooks, polling, kernel and form-grabbing, ATT&CK T1056.001 |

### Exploit Development & Pwn — `Skills/exploit-dev/` (5)

| Skill | Focus |
|---|---|
| [offensive-exploit-development](Skills/exploit-dev/offensive-exploit-development/SKILL.md) | Stack/heap corruption, ROP, mitigation bypass |
| [offensive-basic-exploitation](Skills/exploit-dev/offensive-basic-exploitation/SKILL.md) | Linux exploitation, beginner to intermediate |
| [offensive-crash-analysis](Skills/exploit-dev/offensive-crash-analysis/SKILL.md) | Exploitability assessment, root-cause analysis |
| [offensive-mitigations](Skills/exploit-dev/offensive-mitigations/SKILL.md) | ASLR, CFG, CET, PAC analysis and bypass |
| [pwn-chain](Skills/exploit-dev/pwn-chain/SKILL.md) | From reverse engineering to a stable working exploit |

### Fuzzing & Vulnerability Research — `Skills/fuzzing/` (4)

| Skill | Focus |
|---|---|
| [offensive-fuzzing](Skills/fuzzing/offensive-fuzzing/SKILL.md) | libFuzzer, AFL++, coverage-guided strategies |
| [fuzzing-harness-engineering](Skills/fuzzing/fuzzing-harness-engineering/SKILL.md) | Harness design, corpus management, triage pipelines |
| [offensive-bug-identification](Skills/fuzzing/offensive-bug-identification/SKILL.md) | Code review patterns, static analysis triggers |
| [offensive-vuln-classes](Skills/fuzzing/offensive-vuln-classes/SKILL.md) | Taxonomy, real-world examples, classification |

### Cryptography — `Skills/cryptography/` (2)

| Skill | Focus |
|---|---|
| [crypto-implementation-attacks](Skills/cryptography/crypto-implementation-attacks/SKILL.md) | Padding oracles, nonce misuse, weak randomness |
| [tls-ssl-attacks](Skills/cryptography/tls-ssl-attacks/SKILL.md) | Protocol downgrade, certificate and configuration flaws |

### Privilege Escalation — `Skills/privilege-escalation/` (2)

| Skill | Focus |
|---|---|
| [privesc-linux](Skills/privilege-escalation/privesc-linux/SKILL.md) | Kernel, SUID, capabilities, cron, service abuse |
| [privesc-windows](Skills/privilege-escalation/privesc-windows/SKILL.md) | Tokens, services, UAC, credential stores |

### Post-Exploitation & C2 — `Skills/post-exploitation/` (3)

| Skill | Focus |
|---|---|
| [lateral-movement](Skills/post-exploitation/lateral-movement/SKILL.md) | Pass-the-hash/ticket, remote services, pivoting |
| [persistence-mechanisms](Skills/post-exploitation/persistence-mechanisms/SKILL.md) | Userland and system persistence across platforms |
| [data-exfiltration](Skills/post-exploitation/data-exfiltration/SKILL.md) | Channels, staging, detection surfaces |

### Database Security — `Skills/database/` (1)

| Skill | Focus |
|---|---|
| [database-security](Skills/database/database-security/SKILL.md) | MySQL/PG/MSSQL/Mongo/Redis exposure and configuration |

### Email & Social Engineering — `Skills/social-engineering/` (3)

| Skill | Focus |
|---|---|
| [phishing-campaigns](Skills/social-engineering/phishing-campaigns/SKILL.md) | Campaign design, infrastructure, measurement |
| [email-security-analysis](Skills/social-engineering/email-security-analysis/SKILL.md) | SPF/DKIM/DMARC, BEC, header and payload analysis |
| [vishing-smishing](Skills/social-engineering/vishing-smishing/SKILL.md) | Voice and SMS social engineering operations |

### Supply Chain & CI/CD — `Skills/supply-chain/` (3)

| Skill | Focus |
|---|---|
| [supply-chain-attacks](Skills/supply-chain/supply-chain-attacks/SKILL.md) | Dependency confusion, build integrity, SBOM/SCA |
| [dependency-confusion](Skills/supply-chain/dependency-confusion/SKILL.md) | Namespace hijacking across package ecosystems |
| [cicd-pipeline-attacks](Skills/supply-chain/cicd-pipeline-attacks/SKILL.md) | Pipeline exploitation, secrets extraction |

### AI / LLM Security — `Skills/ai-security/` (2)

| Skill | Focus |
|---|---|
| [llm-security-testing](Skills/ai-security/llm-security-testing/SKILL.md) | OWASP LLM Top 10, prompt injection, RAG poisoning |
| [ai-agent-abuse](Skills/ai-security/ai-agent-abuse/SKILL.md) | Tool abuse, memory poisoning, agent hijacking |

### OT / ICS — `Skills/ot-ics/` (1)

| Skill | Focus |
|---|---|
| [ot-ics-security](Skills/ot-ics/ot-ics-security/SKILL.md) | Purdue model, PLC/SCADA, passive-first assessment |

### Thick Client & Browser — `Skills/thick-client/` (3)

| Skill | Focus |
|---|---|
| [thick-client-security](Skills/thick-client/thick-client-security/SKILL.md) | Desktop C/S, local storage, IPC, update channels |
| [browser-extension-security](Skills/thick-client/browser-extension-security/SKILL.md) | Chrome/Firefox extensions, MV3 workers, permission surface |
| [desktop-app-security](Skills/thick-client/desktop-app-security/SKILL.md) | Electron and native desktop attack surfaces |

### Reverse Engineering — `Skills/reverse-engineering/` (15)

| Skill | Focus |
|---|---|
| [reverse-engineering-general](Skills/reverse-engineering/reverse-engineering-general/SKILL.md) | GDB/Frida/angr, anti-analysis, cross-platform RE, CTF patterns |
| [apk-reverse](Skills/reverse-engineering/apk-reverse/SKILL.md) | APK unpacking, jadx, smali patching, Frida hooks, repackaging |
| [dotnet-reverse](Skills/reverse-engineering/dotnet-reverse/SKILL.md) | dnSpyEx, deobfuscation, IL patching, Sharp* tool analysis |
| [js-reverse](Skills/reverse-engineering/js-reverse/SKILL.md) | Browser signing, crypto parameter analysis, runtime sampling |
| [ida-reverse](Skills/reverse-engineering/ida-reverse/SKILL.md) | Decompilation, disassembly, data-flow, cross-references |
| [ghidra-reverse](Skills/reverse-engineering/ghidra-reverse/SKILL.md) | Open-source decompilation, headless analysis |
| [binary-ninja-reverse](Skills/reverse-engineering/binary-ninja-reverse/SKILL.md) | HLIL/MLIL/LLIL, Python API |
| [radare2-analysis](Skills/reverse-engineering/radare2-analysis/SKILL.md) | CLI binary recon, disassembly, patching |
| [go-rust-reverse](Skills/reverse-engineering/go-rust-reverse/SKILL.md) | Stripped binaries, pclntab, panic strings |
| [macos-reverse](Skills/reverse-engineering/macos-reverse/SKILL.md) | Code signing, ObjC/Swift, LaunchAgents, samples |
| [dsl-vm-reverse](Skills/reverse-engineering/dsl-vm-reverse/SKILL.md) | Custom JS VMs, opcode analysis, risk-control engines |
| [binary-diff](Skills/reverse-engineering/binary-diff/SKILL.md) | Cross-version symbol migration, missing PDB inference |
| [patch-diff-exploit](Skills/reverse-engineering/patch-diff-exploit/SKILL.md) | Vendor patch analysis, vulnerability location, PoC development |
| [protocol-reverse](Skills/reverse-engineering/protocol-reverse/SKILL.md) | Custom binary protocols, Protobuf/gRPC, PCAP layouts |
| [anti-analysis-techniques](Skills/reverse-engineering/anti-analysis-techniques/SKILL.md) | Debugger/VM detection, packing, obfuscation countermeasures |

### Malware Analysis — `Skills/malware/` (2)

| Skill | Focus |
|---|---|
| [malware-analysis](Skills/malware/malware-analysis/SKILL.md) | Six-stage analysis, sandbox orchestration, anti-analysis |
| [malware-detection-content](Skills/malware/malware-detection-content/SKILL.md) | YARA/Sigma authoring, detection validation |

### Security Operations (SOC) — `Skills/security-operations/` (5)

| Skill | Focus |
|---|---|
| [soc-alert-triage](Skills/security-operations/soc-alert-triage/SKILL.md) | Alert fidelity, severity judgement, case handling, escalation, FP tuning |
| [siem-log-analysis](Skills/security-operations/siem-log-analysis/SKILL.md) | SPL, KQL, and Elastic queries, log sources, triage patterns, hunting pivots |
| [network-security-monitoring](Skills/security-operations/network-security-monitoring/SKILL.md) | Zeek logs, Suricata alerts, flow analysis, beaconing and C2 detection |
| [edr-xdr-operations](Skills/security-operations/edr-xdr-operations/SKILL.md) | Endpoint telemetry, Sysmon analysis, alert investigation, host containment, exclusion tuning |
| [soar-automation](Skills/security-operations/soar-automation/SKILL.md) | Playbook design, enrichment and triage automation, human-in-the-loop gates, guardrails |

### Digital Forensics & IR — `Skills/forensics/` (3)

| Skill | Focus |
|---|---|
| [digital-forensics](Skills/forensics/digital-forensics/SKILL.md) | Disk/memory timelines, PCAP analysis, IR preservation |
| [memory-forensics](Skills/forensics/memory-forensics/SKILL.md) | RAM acquisition and analysis, artefact recovery |
| [incident-response](Skills/forensics/incident-response/SKILL.md) | Triage, containment, eradication, lessons learned |

### Threat Hunting & Intelligence — `Skills/threat/` (3)

| Skill | Focus |
|---|---|
| [threat-hunting](Skills/threat/threat-hunting/SKILL.md) | Hypothesis-driven hunting, detection engineering validation |
| [threat-intelligence](Skills/threat/threat-intelligence/SKILL.md) | IOC enrichment, campaign correlation, independent verification |
| [detection-engineering](Skills/threat/detection-engineering/SKILL.md) | Sigma rules, detection-as-code, coverage mapping |

### Code Audit — `Skills/code-audit/` (2)

| Skill | Focus |
|---|---|
| [code-audit-sast](Skills/code-audit/code-audit-sast/SKILL.md) | Semgrep/CodeQL, dangerous APIs, auth review |
| [secure-code-review](Skills/code-audit/secure-code-review/SKILL.md) | Manual review methodology, ASVS mapping |

### Utility & Reporting — `Skills/utility/` (3)

| Skill | Focus |
|---|---|
| [security-reporting](Skills/utility/security-reporting/SKILL.md) | Professional engagement reports, Evidence-Finding-Path |
| [case-evidence-review](Skills/utility/case-evidence-review/SKILL.md) | Scope validation, evidence traceability, artefact hashing |
| [rapid-triage-fast-checking](Skills/utility/rapid-triage-fast-checking/SKILL.md) | Time-boxed quick-win checklists per surface, coverage honesty |

### Blockchain & Smart Contracts — `Skills/blockchain/` (3)

| Skill | Focus |
|---|---|
| [smart-contract-audit](Skills/blockchain/smart-contract-audit/SKILL.md) | EVM contract flaws, reentrancy, access control |
| [defi-protocol-attacks](Skills/blockchain/defi-protocol-attacks/SKILL.md) | Oracle manipulation, flash loans, MEV surfaces |
| [wallet-signing-security](Skills/blockchain/wallet-signing-security/SKILL.md) | Key management, signing UX attacks, approval abuse |

### Physical Security — `Skills/physical/` (2)

| Skill | Focus |
|---|---|
| [badge-rfid-access](Skills/physical/badge-rfid-access/SKILL.md) | Card cloning, reader attacks, access control flaws |
| [physical-entry](Skills/physical/physical-entry/SKILL.md) | Tailgating, pretexting, on-site assessment |

### Automotive Security — `Skills/automotive/` (2)

| Skill | Focus |
|---|---|
| [vehicle-can-ecu](Skills/automotive/vehicle-can-ecu/SKILL.md) | CAN analysis, ECU interfaces, diagnostic abuse |
| [keyfob-telematics](Skills/automotive/keyfob-telematics/SKILL.md) | Relay attacks, telematics platforms, mobile pairing |

### Telecom & 5G — `Skills/telecom/` (1)

| Skill | Focus |
|---|---|
| [telecom-5g-security](Skills/telecom/telecom-5g-security/SKILL.md) | SS7/Diameter concepts, 5G core surfaces, SIM/eSIM |

### GRC, Compliance & Privacy — `Skills/grc-privacy/` (4)

| Skill | Focus |
|---|---|
| [grc-risk-assessment](Skills/grc-privacy/grc-risk-assessment/SKILL.md) | Risk registers, control mapping, assessment methodology |
| [privacy-engineering](Skills/grc-privacy/privacy-engineering/SKILL.md) | Data flows, tracking surfaces, privacy-by-design review |
| [threat-modeling](Skills/grc-privacy/threat-modeling/SKILL.md) | STRIDE, PASTA, attack trees, LINDDUN |
| [appsec-program](Skills/grc-privacy/appsec-program/SKILL.md) | SSDF gates, SSVC triage, SLA design, SAMM maturity |

### Game Security — `Skills/game/` (1)

| Skill | Focus |
|---|---|
| [game-security-anticheat](Skills/game/game-security-anticheat/SKILL.md) | Client trust flaws, memory manipulation, anti-cheat design |

### Purple Team — `Skills/purple-team/` (4)

| Skill | Focus |
|---|---|
| [purple-team-operations](Skills/purple-team/purple-team-operations/SKILL.md) | ATT&CK-mapped adversary emulation with defenders, detection feedback loops, exercise design, detection/response measurement, continuous validation |
| [adversary-emulation-testing](Skills/purple-team/adversary-emulation-testing/SKILL.md) | Atomic Red Team, MITRE CALDERA, emulation plans, atomic test coverage mapped to detections |
| [threat-informed-defense](Skills/purple-team/threat-informed-defense/SKILL.md) | ATT&CK-mapped defenses, coverage-gap analysis, control prioritisation by adversary behaviour |
| [breach-attack-simulation](Skills/purple-team/breach-attack-simulation/SKILL.md) | BAS platforms, continuous control validation, simulation vs manual emulation, acting on results |
