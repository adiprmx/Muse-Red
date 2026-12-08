# Muse-Red — Build State

Live state file. Updated at the end of every batch, so any interruption resumes from here, never from memory.

## Locked brief (owner decisions, 2026-12-08)

- Name: **Muse-Red**
- Visibility: **PRIVATE until perfect** — public release only after the anti-lose audit passes on every side. No half-finished public release.
- Language: **English default, global market.** Bilingual Level 1: `README.id.md` only, everything else English.
- Scope: **full-spectrum security, surpassing every comparable repo** — offensive + reverse engineering + defensive.
- Target: **122 skills / 34 categories** (floor, not ceiling — a gap found in audit gets added, never ignored).
- Structure: **one master `SKILL.md` at root** (map + router covering everything) + `Skills/<category>/<skill>/SKILL.md`, one self-contained file per skill, neat uniform tree for human readers.
- Depth standard: **350–800 substantive lines per skill** (measured benchmark: Claude-Red samples are 346–788 lines per single-topic file). A skill that fails the depth/self-contained standard does not count and does not ship.
- Anti-sacrifice: count never bought by thinning depth; coverage never bought by dropping categories; quality never bought by rushing.
- Anti-lose gate: before public release, head-to-head audit vs the latest Claude-Red (and RedMuse for Muse-native install experience) per category and per side — count, depth, completeness, structure, install, presentation, documentation, tooling, testability, uniqueness, language, maintenance. Any side losing = stays private, fix, re-audit.

## Progress

- [x] Catalogue locked: 122 skills / 34 categories (`catalogue.json`)
- [x] Scaffold: master SKILL.md, README EN/ID, LICENSE, SECURITY, CONTRIBUTING, CHANGELOG, MINDMAP, tools
- [x] Private GitHub repo created + scaffold pushed (git CLI only, explicit paths)
- [ ] Deep skills written: **78 / 122**
- [x] Validation passing on all written skills (78/78, 2026-12-08)
- [ ] Anti-lose audit (pre-public)

## Batch log

- 2026-12-08 — Scaffold built by main agent after owner's "gas". Deep-skill production delegated to a coordinator in batches by category; each batch updates this file, `catalogue.json` statuses, and commits with explicit paths.
- 2026-12-08 — Batch 1 (web, 16 skills): offensive-sqli, offensive-xss, offensive-ssrf, offensive-ssti, offensive-xxe, offensive-idor, offensive-file-upload, offensive-rce, offensive-deserialization, offensive-race-condition, offensive-request-smuggling, offensive-open-redirect, offensive-parameter-pollution, offensive-graphql, offensive-waf-bypass, offensive-business-logic. Validator: 16/16 pass. Line range 383–520.
- 2026-12-08 — Batch 2 (api 3, auth 4, active-directory 3, recon 2, network 2 = 14 skills): api-discovery-recon, api-authn-authz, api-abuse-rate-limit, offensive-jwt, offensive-oauth, identity-federation, session-cookie-security, offensive-active-directory, adcs-abuse, kerberos-attacks, offensive-osint, offensive-osint-methodology, offensive-network-attacks, network-mitm. Validator: 30/30 pass. Batch line range 410–520.
- 2026-12-08 — Batch 3 (wireless 10, cloud 3, mobile 2, iot 1 of 4 = 16 skills): offensive-wifi, offensive-wifi-recon, offensive-wpa2-psk, offensive-wpa3-sae, offensive-wpa-enterprise, offensive-wps, offensive-evil-twin, offensive-bluetooth, offensive-zigbee-zwave, offensive-lorawan-sdr, offensive-cloud, container-escape, kubernetes-security, offensive-mobile, mobile-runtime-instrumentation, offensive-iot. Validator: 46/46 pass. Batch line range 382–520. Remaining iot skills (firmware-pentest, hardware-interfaces, embedded-protocols) roll into Batch 4.
- 2026-12-08 — Batch 4 (iot remaining 3, infrastructure 6, exploit-dev 5, fuzzing 2 of 4 = 16 skills): firmware-pentest, hardware-interfaces, embedded-protocols, offensive-initial-access, offensive-advanced-redteam, offensive-edr-evasion, offensive-shellcode, c2-infrastructure, redteam-opsec, offensive-exploit-development, offensive-basic-exploitation, offensive-crash-analysis, offensive-mitigations, pwn-chain, offensive-fuzzing, fuzzing-harness-engineering. Validator: 62/62 pass. Batch line range 425–520.
- 2026-12-08 — Batch 5 (fuzzing remaining 2, cryptography 2, privilege-escalation 2, post-exploitation 3, database 1, social-engineering 3, supply-chain 3 = 16 skills): offensive-bug-identification, offensive-vuln-classes, crypto-implementation-attacks, tls-ssl-attacks, privesc-linux, privesc-windows, lateral-movement, persistence-mechanisms, data-exfiltration, database-security, phishing-campaigns, vishing-smishing, email-security-analysis, supply-chain-attacks, dependency-confusion, cicd-pipeline-attacks. Validator: 78/78 pass. Batch line range 381–520.
