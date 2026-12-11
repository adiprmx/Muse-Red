# Changelog

All notable changes to `muse-red` are documented here. Versions follow
Semantic Versioning. First public release: **v1.0.0, 2026-12-08**.

## [Unreleased]

Nothing yet.

## [1.0.14] — 2026-12-11

### Changed — Arsenal depth wave: no skill under 900 lines, Sources and walkthroughs everywhere

The skills themselves got the wave this time. Measured before: 155 skills,
197,703 lines, median 902, minimum 466, 32 files under 700 lines, Sources
sections on 122/155, worked-walkthrough headings on 57/155. Measured after:
**224,863 lines, median 1,022, minimum 900, zero files under 900, 90 files
at 1,000+ lines, Sources & references on 155/155, and a worked
walkthrough/example on 155/155.** The bottom tranche was deepened with
genuine technique surface (detection, evidence, protocol anatomy, failure
modes), thin Sources sections were strengthened with verified primary entry
points, and missing walkthroughs were written as concrete end-to-end worked
examples with complete, functional code. Validator: 155/155.

### Added — copy-paste install and self-activation

A clone now activates itself. `AGENTS.md` at the root is the cold-agent
front door: it routes by intent in general — offensive testing, code audit,
malware/binary analysis, incident response, SOC/detection, cloud/AD,
learning (to the Library), install-only, or anything unlisted — because
ideas and creativity are limitless and users arrive with intents nobody
enumerated. `llms.txt` is the machine-readable map (install one-liner,
router, index, Library door, all 36 categories with exact counts).

The installer now lands skills at discoverable depth
(`custom-skills/muse-red-<skill>/SKILL.md`, router in `custom-skills/muse-red/`)
instead of nesting them under a category tree, never prompts, and prints a
clear success line with the count and destination. The README leads with
copy-paste paths: a paste-ready prompt for Muse users and a true one-liner
for terminal users, mirrored in Indonesian in `README.id.md`.

TESTING.md gains the standing fresh-session self-activation test script: a
set of representative user sentences across the arrival spectrum (a sample
of an unbounded space), each with expected checkpoints. Honest status: the
mechanical install/layout/validator part is executed and recorded; the
recorded fresh-instance conversational run is still pending and is labelled
as such — no transcript is claimed.

## [1.0.13] — 2026-12-10

### Changed — two-wing identity: Arsenal + Library, one tree index

The repository's architecture is now its face. Muse-Red is one library
in two wings — `Arsenal/` for agents, `Library/` for humans — held
together by the root router (`SKILL.md`) and one machine-readable
index (`tree.json`). No skill or chapter content changed: all 155
skill files moved byte-identical (git renames, history preserved),
and every count on the README is the same measurement as before.

Path changes (for anyone linking in from outside):

- `Skills/<category>/<skill>/SKILL.md` → `Arsenal/<category>/<skill>/SKILL.md`
  (the word "skill" stays — 155 skills, same files, new wing name)
- `catalogue.json` + `muse-skills.json` → merged into **`tree.json`**,
  covering both wings: every Arsenal category/skill and every
  bilingual Library pair (paths, title, level)
- `MINDMAP.md` → `Library/mindmap.md`, now with a full Indonesian
  twin at `Library/mindmap.id.md` (Library pairing: 62/62)

Tooling follows the tree: `install.sh` installs from `Arsenal/`
(`--with-library` also copies the human wing; pre-1.0.13 clones are
still accepted as a source), `tools/validate-skills.py` and
`tools/regen-index.py` read and refresh `tree.json`, and CI fails on
index drift exactly as before. The README first screen now leads
with the two wings; the scoreboard keeps its numbers, further down.

Verified mechanically: 958 internal links, 0 missing; validator
155/155 on the new layout and on a fresh installed copy; index
regeneration zero-diff; Library pairing 62/62 with byte-identical
code blocks between twins.

## [1.0.12] — 2026-12-10

### Added — Library growth wave 2: the trunk completes, the History wing opens, nine branches get their first leaves

The Library's enumerated build-out plan grows its second tranche —
15 new chapters, each an English + Indonesian pair at the full
standard (teacher voice, honest level markers, ≥12% visual lines by
the strict method, real working code only). The Library goes from
54 to 122 files and 19,549 to 43,996 lines; grown chapters go from
12 to 27 of the 161 the plan enumerates. Pairing verified
mechanically: 61/61 pairs with identical alert/diagram/diff counts
and byte-identical code blocks; the whole-tree link check is clean.

- **Trunk complete:** `04-foundations-how-code-runs` (processes,
  memory, and what a program really is, with a C demo that was
  compiled and run before it was printed) and
  `05-foundations-reading-logs-and-packets` (the field's two raw
  materials — syslog, auth and access logs, captures — with the
  authorization gate for reading other people's traffic stated
  plainly).
- **History wing opened** — all four enumerated chapters:
  `how-the-professions-split` (phreaks to red/blue/purple),
  `landmark-incidents-explained` (Morris to Log4Shell, attribution
  always stated as attributed-by-whom, contested figures flagged),
  `how-the-web-got-its-attack-surface` (era by era, each
  convenience and the door it opened), and `the-rise-of-the-soc`
  (CERT/CC to detection engineering).
- **First leaves on nine branches**, each with its branch and twig
  indexes: `rest-explained` (api), `how-cloud-identity-works`
  (cloud), `how-active-directory-works` (active-directory),
  `layer-2-and-3-explained` (network),
  `mobile-app-pentesting-explained` (mobile),
  `firmware-pentesting-explained` (iot), `initial-access-explained`
  (infrastructure — the ATT&CK TA0001 map and the defender's view),
  `fuzzing-explained` (fuzzing), and `tls-explained`
  (cryptography).
- The front-door tree map flips all fifteen from ○ to ● in both
  languages, and LEARNING-PATH (both languages) routes the new
  trunk chapters and weaves the new leaves into the tracks,
  including a History detour.

## [1.0.11] — 2026-12-09

### Changed — the Library visual-density wave: the human wing becomes a visual book

The v1.0.10 pass gave every Library file the visual system, but spread
thin — measured strictly (Mermaid/diff fence lines, alert openers,
`<kbd>`/`<mark>` lines, pull-quote openers), the Library was 2.1%
visual lines and 97.9% text. This wave raises the density for real,
Library only; the skills are untouched. No facts changed: every added
visual restates the chapter's own content, and every code block in the
Library is byte-identical to v1.0.10 (the front door's ASCII tree is
the one sanctioned exception — replaced by equivalent diagrams).

- **Every chapter (24/24 files) is now at least 12% visual lines** by
  the strict method; the Library overall went **2.1% → 16.6%**
  (3,252 of 19,549 lines). Thinnest chapter: 12.1%. The Library grew
  16,673 → 19,549 lines, all of it furniture and structure.
- **Uniform per-chapter furniture:** a place-in-tree Mermaid strip
  (trunk → branch → twig → this leaf), an "At a glance" summary box,
  a big-idea pull-quote at every major section, alerts at every
  load-bearing warning and tip, a second content diagram where the
  chapter's structure supports one, misconception-vs-reality diff
  blocks, and `<mark>` on the must-not-miss terms at their defining
  uses. Library totals now: **262 alert blocks, 128 Mermaid diagrams,
  68 diff blocks** (v1.0.10: 118 / 22 / 22).
- **The front door's tree is real Mermaid now** — 13 diagrams (trunk
  and canopy overview, wings, and one per branch group) replacing the
  plain code-block tree, with every named branch, twig, and leaf and
  its grown/planned status preserved. Every branch and twig index
  gained its own sub-tree diagram under its orientation note.
- **The glossary reads as a reference:** every term header carries its
  term highlighted, each group opens with a summary table of its
  terms, and a concept map shows how the groups connect.
- Bilingual pairing re-verified mechanically: 27/27 pairs with
  identical alert, Mermaid, and diff counts on both sides. Validator
  155/155.

## [1.0.10] — 2026-12-09

### Changed — the RichMessage visual pass: no more walls of plain text

Every content file in the repository now carries the same rendered-text
visual system the README has had since release — coloured GitHub alert
blocks, `<kbd>` chip lines, pull-quotes, slim Mermaid diagrams, `<mark>`
highlights, and diff blocks — in moderation, one uniform system, no
per-file decoration. No content changed: every visual wraps or
re-formats text that was already there, and no fact, heading, table,
code block, or link was touched.

- **Every skill (155/155)** now opens with a chip line — level and
  authorization rendered as `<kbd>` chips — and states its
  authorization gate as a `[!CAUTION]` alert. 122 skills carry a
  pull-quote of their own core principle; 127 carry a slim Mermaid
  flowchart drawn from their own workflow phases; the load-bearing
  warning and best-practice paragraphs that already existed became
  61 `[!WARNING]` and 123 `[!TIP]` alerts.
- **The Library (54 files)** gets the richer teacher's treatment: gate
  alerts, big-idea pull-quotes, 22 Mermaid process diagrams, 22
  misconception-vs-reality diff blocks, and 36 `<mark>` highlights on
  the terms a reader must not miss — mirrored at the same points in
  the Indonesian twins (27/27 pairs verified: identical alert,
  diagram, and code-fence counts on both sides).
- **Root docs, lightly:** the gate alerts in `SECURITY.md` and the
  master router, route guidance as tips in both learning paths, and
  one orientation note in every Library index file.
- Census after the pass: **197,703 methodology lines** across the
  skills (median 902, 61 files at 1,000+ lines) and **16,673 lines**
  in the Library. Validator 155/155; the generated index is unchanged.

## [1.0.9] — 2026-12-09

### Added — the Library: a human wing, grown as a tree

The repository gains its second half. **`Library/`** is the teacher
and library for human readers — the same knowledge as `Skills/`,
written for people instead of agents: plain language first, every
term explained at first use, depth reached rung by rung and never
diluted. It is organised as a **tree**: a trunk of foundations,
branches mirroring the 36 skill categories, twigs and sub-twigs
nested as deep as each subject genuinely goes, and chapters as
leaves that always link back up. Every leaf is **bilingual** — an
English chapter and a full Indonesian rendering side by side
(`chapter.md` / `chapter.id.md`), same structure, same depth, same
code; neither version is the lesser one.

This wave grows the trunk and the first branches: **54 files,
16,272 lines**, all of it complete chapters — the plan for the rest
of the tree is enumerated on the Library's front door, and no
placeholder files exist anywhere in it.

Trunk (each with its Indonesian twin):

- **00 · About This Library** (550 lines) — what this repository
  is, how its two halves interlock, how the catalogue, router,
  validator and CI fit together, the hat spectrum, and the tree
  doctrine itself.
- **01 · How the Web Works** (550) — one request followed end to
  end: browser, DNS, HTTP, TLS, proxies, application, database —
  and where the attack surface lives at each hop.
- **02 · Networks, Systems, and Identity** (550) — the three
  layers everything else stands on, and how they compose.
- **03 · How Security Work Is Framed** (800) — authorization,
  scope, evidence, findings, reporting, disclosure: the framing
  every technique in this repository answers to.

First leaves on the branches (each with its Indonesian twin):

- **Glossary** (concepts, 559) — 124 terms defined for humans.
- **SQL Injection, Step by Step** (web/injection, 720) and
  **JWTs, Step by Step** (auth/tokens-and-sessions, 504) —
  guided walkthroughs resting on the two flagship skills.
- **Walking Through a Reconnaissance Workflow** (recon/osint,
  725) and **Walking Through SOC Alert Triage**
  (security-operations/alert-triage, 746).
- **Reading a Binary** (reverse-engineering/first-steps, 500),
  **Radio Basics, Explained** (wireless, 518), and **What a Crash
  Really Is** (exploit-dev/memory-corruption, 501) — companion
  explainers for the three deepest shelves.
- Branch and twig indexes for every grown branch, each in both
  languages, linking up to the trunk and down to the leaves.

Also in this wave:

- **LEARNING-PATH.md** is now the track table of contents: five
  per-track routes (offensive, defensive, purple,
  reverse-engineering, concepts-first) that alternate Library
  chapters with the skill blocks they unlock — plus a full
  Indonesian twin, **LEARNING-PATH.id.md**.
- The main README gains a visible pointer to the Library as the
  human entrance (README.id.md likewise).

Skills census unchanged: **155 skills, 36 categories, 197,091
total lines.** Validator: 155/155. The Library is guarded by its
pairing rule — 27 English files, 27 Indonesian twins, zero
unpaired — verified mechanically for this release.

## [1.0.8] — 2026-12-09

### Added — the leftovers wave: last census topics and shallow partials closed

Four new skills and five deepened files close every remaining item from
the internal gap census: the last missing topics and the topics that
were mapped but shallow.

New skills:

- **offensive-http3-attacks** (web, 974 lines) — the HTTP/3 and QUIC
  attack surface: version negotiation and downgrade, 0-RTT replay,
  connection migration, connection-ID and QUIC-LB routing, Alt-Svc
  attacks, translation-gateway smuggling, QPACK issues, and the QUIC
  implementation bug classes, each labelled demonstrated, specified
  risk, or theoretical.
- **offensive-websocket-security** (web, 800 lines) — WebSocket testing
  as a standalone methodology: upgrade-handshake authentication,
  Cross-Site WebSocket Hijacking, origin-validation bypass matrices,
  per-message authorization, socket-delivered injection, and
  GraphQL-over-WebSocket transport parity.
- **persona-development** (recon, 877 lines) — resource-development
  persona tradecraft (ATT&CK TA0042): persona design, backstopping,
  photo sourcing and its detection problem, account establishment and
  aging, OPSEC separation, and burn criteria.
- **rtos-security** (iot, 783 lines) — dedicated RTOS assessment:
  single-address-space security models, task and privilege models,
  MPU isolation honestly assessed, the bundled-network-stack
  disclosure record (URGENT/11, Ripple20, AMNESIA:33, the 2018
  FreeRTOS set), IPC abuse, and monolithic-image analysis.

Deepened:

- **phishing-campaigns** 800 → 1,660 — browser-in-the-browser (BitB)
  phishing as a full deep dive (construction, per-OS templates, the
  detection tests that actually work) and business email compromise
  as an attack operation (compromise-led thread hijacking, mailbox
  rules, emulation scoping with no real payment movement).
- **offensive-advanced-redteam** 1,367 → 2,353 — a functional LOLBin
  catalogue (five families, LOLBAS-verified invocations, detection
  pairing, WDAC/AppLocker application control) and screen capture as
  an operator technique (GDI, DXGI Desktop Duplication, PrintWindow,
  macOS TCC reality, X11 vs Wayland, method × session-state results).
- **lateral-movement** 1,424 → 2,129 — the NetExec per-protocol
  reference: all eleven verified protocols, per-protocol
  authentication forms and options, the module system, and nxcdb,
  every flag checked against the official wiki.
- **offensive-initial-access** 1,381 → 1,954 — device-code phishing
  treated from the defender's chair: the grant mechanics responders
  must recognise, FOCI token scoping, Entra sign-in-log hunting with
  schema-verified KQL, the Conditional Access authentication-flows
  block, and a confirmed-compromise response playbook.
- **telecom-5g-security** 825 → 1,307 — SIM swap and port-out fraud
  deep dive: channel-by-channel identity proofing, the attack chain,
  eSIM variants, the FCC rules (47 CFR 64.2010 / 52.37) and FBI IC3
  figures as published, and carrier/enterprise defences.

Library census after this wave: **155 skills, 36 categories, 197,091
total lines, median 900, 59 files at 1,000+ lines, zero below the
350-line floor.** Validator: 155/155.

## [1.0.7] — 2026-12-09

### Verified — the code-verification wave

Every fenced code block in the library was audited against the rule
that code here is real, working code: **1,037 blocks checked, 82
changed, 0 removed**. The automated pass (bash -n, Python compile,
node --check over the 368 machine-checkable blocks) went from 8
failures to 0; the rest was human review against tool documentation,
vendor schemas, and the tools' own source where it mattered.

What the audit caught, by pattern:

- **Invented tool surface** — flags and subcommands that never
  existed: objection `--gadget-host`, kiterunner `--api-file`,
  halfempty's `%s` substitution and `--threads`, creduce/cvise
  `--test` (a transplant from llvm-reduce), mythic-cli `service …`,
  Sliver `--format elf`, Malleable C2 `header_remove`, testssl.sh
  `--sweet`.
- **Code that parses but can never work** — a JWT whose signature was
  copied from a public demo token over different payloads (both
  tokens re-signed so the crack/verify examples now succeed), a
  sigreturn frame layout table with the register slots in the wrong
  order (rewritten to the real greg order), a tcache poisoning
  section that used the fastbin pointer model (tcache links store
  user pointers; the `+ 0x10` shift is gone), a GDB Python script
  arming a finish breakpoint from the wrong event, a Zeek handler
  reading headers before they are parsed, an LDAP bypass example
  unbalanced by one parenthesis, an Oracle delay built on a PL/SQL
  procedure that SQL cannot call, a 27-row SQLite "heavy query"
  sold as a timing oracle (measured at 0.3 ms; replaced with a
  recursive-CTE form measured at seconds), and a PostgreSQL cast
  that could only ever raise.
- **Wrong names for real things** — `CommandLine` on
  DeviceProcessEvents (it is `ProcessCommandLine`), numeric
  comparisons against the string column `SigninLogs.ResultType`,
  invented AD FS property names, invented hashcat mode rows for
  IKE-PSK, a `Host` header inside an HTTP response, placeholder
  payloads (`{ /* test bytes */ }`) in two shellcode harnesses —
  replaced with the book's own worked bytes and compiled.
- One flag that did the opposite of its promise: the NSE
  `modbus-discover.aggressive=false` argument, whose string value is
  truthy in Lua and enabled the aggressive scan in a section titled
  "read-only". Removed, with the trap documented.

Nothing was deleted to make the numbers look clean: dummy blocks
were rewritten into working code (a complete AFL custom mutator
replaces a lone prototype) or, where a block was an outline all
along, re-fenced as plain text to say so. The library now totals
**190,051 lines** across 151 skills.

## [1.0.6] — 2026-12-09

### Deepened — wave 3: book attacks

Three files taken to book class (+23,255 lines), closing the last two
category deficits on the census. The library now totals **189,961
lines** across the same 151 skills; the mean skill is 1,258 lines.

- **windows-internals** 13,100 → **16,012** — 19 new deep dives:
  hypervisor/VTL/secure-kernel and IUM trustlets, Windows Hello and
  FIDO2/passkeys, code-integrity and driver-signing internals, the boot
  chain stage by stage, WFP, AMSI, server silos and Windows Sandbox,
  TPM 2.0 internals, WDAC policy internals, protected processes, audit
  architecture, and more. The deepest single file in the library — it
  passes the deepest comparable file elsewhere (15,156).
- **c2-infrastructure** 519 → **10,030** — the skeleton becomes the
  book: channel taxonomy with real throughput math, redirector
  engineering (Apache, nginx, HAProxy, serverless), Malleable C2 in
  full, named-framework tradecraft (Cobalt Strike, Sliver, Mythic,
  Havoc), domain operations, TLS fingerprinting, beacon mathematics,
  infrastructure-as-code, and a detection half of equal weight. Domain
  fronting is documented honestly as dead on the major CDNs since
  2018, with what replaced it.
- **offensive-crash-analysis** 1,194 → **12,026** — debugger books
  (WinDbg incl. DX and time-travel debugging, GDB/pwndbg, LLDB), dump
  formats and capture configuration, exception internals, an
  11-pattern root-cause catalogue, heap-state reading, sanitizer
  report anatomy, fuzzing-pipeline triage and minimization, kernel
  crash analysis, and eight case studies held to primary
  post-mortems. Exploit development as a category moves to 27,187
  lines, past the comparable category elsewhere (26,089).

## [1.0.5] — 2026-12-09

### Added — wave 2: the missing topics get homes

Seventeen new skills (+16,416 lines with the SSTI deepening), built from
the gap census's verified missing-topic list. The library goes from 134
to **151 skills**; every topic on the benchmark map is now covered —
**79 of 79**, with offensive fast-checking closing the last gap.

- **rapid-triage-fast-checking** (802) — time-boxed quick-win
  methodology: per-surface checklists, coverage honesty.
- **offensive-csrf** (827) and **offensive-cors** (763) — the two
  web-basics methodologies that previously existed only as scattered
  mentions.
- **offensive-prototype-pollution** (954) — client and server-side
  pollution, merge sinks, gadget chains.
- **offensive-nosql-injection** (862) and
  **offensive-ldap-xpath-injection** (901) — the injection family the
  SQL injection skill always pointed at; its cross-reference now names
  real siblings, as does parameter pollution's prototype handoff.
- **offensive-cache-deception** (801) — cache deception and poisoning
  as standalone disciplines, not smuggling side-effects.
- **offensive-idp-attacks** (1,046) — Okta as a target, AD FS depth,
  Golden SAML mechanics, pass-the-PRT.
- **offensive-m365** (1,097) and **offensive-google-workspace** (997) —
  the two SaaS suites as attack surfaces: workload abuse, consent
  grants, sharing models, domain-wide delegation.
- **grpc-security-testing** (901) — reflection abuse, per-method
  authorization, streaming abuse.
- **offensive-dns-attacks** (900) — AXFR methodology, NSEC walking,
  subdomain takeover with claim-release-disclose discipline.
- **edge-device-exploitation** (1,201) — VPN gateways and appliance
  CVE classes, load balancers, VoIP/SIP, printers.
- **fault-injection-side-channels** (913) — voltage/EM glitching and
  power analysis as lab methodology.
- **offensive-gps-gnss-spoofing** (1,305) — synthesized spoofing and
  meaconing, lab-first with shielded-testing discipline.
- **threat-modeling** (856) and **appsec-program** (1,001) — the
  defensive program pair: STRIDE/PASTA/attack trees/LINDDUN as a
  dedicated methodology, and secure SDLC + vulnerability management
  (SSDF, SSVC, SLA design, SAMM).
- **offensive-ssti deepened** (759 → 1,066) — SSI and ESI injection
  folded in as full deep dives, per the census grouping.

Census after this wave: 151 skills, 166,706 total lines, median 898,
56 files at 1,000+ lines, zero below the 350-line floor.

## [1.0.4] — 2026-12-09

### Changed — wave 1: the thin flagships grow up

Sixteen of the thinnest files were deepened on their real technique
surface (+16,615 lines total). No new skills; the floor of the library
rose instead.

- **offensive-sqli 454 → 2,071** — per-engine deep dives (MySQL,
  PostgreSQL, SQL Server, Oracle, SQLite), blind-inference optimization,
  ORM/query-builder internals, prepared-statement edge cases, 24 real
  sqlmap tamper scripts documented by what each actually does.
- **api-authn-authz 493 → 1,999** — the OWASP API Security Top 10 (2023)
  as a mapped testing methodology: BOLA enumeration, function-level
  authorization, gateway misconfigurations, mTLS/HMAC signing flaws,
  GraphQL authorization, runnable tooling workflows.
- **offensive-network-attacks 491 → 1,788** — ARP/DNS/DHCP, the IPv6
  attack set, VLAN hopping, LLMNR/NBT-NS poisoning with Responder,
  802.1X and NAC bypass, plus a per-attack detection & defence playbook.
- **mobile-runtime-instrumentation 494 → 1,763** — Frida in depth:
  Java/native hooking, the SSL-pinning bypass taxonomy per stack
  (OkHttp, BoringSSL, Flutter, Xamarin), root/jailbreak bypass patterns,
  anti-instrumentation-aware testing.
- **ot-ics-security 474 → 1,561** — per-protocol deep dives (Modbus,
  DNP3, S7comm, BACnet, OPC UA, EtherNet/IP, PROFINET, IEC-104,
  IEC 61850), Purdue-model attack paths, engineering-workstation and
  historian attacks, ICS-safe discovery doctrine.
- **auth block, all four files past 1,299** — identity-federation
  509 → 1,462 (SAML/OIDC deep dives, Golden SAML, runnable assertion
  tooling), session-cookie-security 524 → 1,557, offensive-oauth
  520 → 1,398, offensive-jwt 524 → 1,299.
- **wireless thin cluster, all five past 1,398** — offensive-wifi-recon
  513 → 1,526, offensive-zigbee-zwave 480 → 1,522, offensive-lorawan-sdr
  456 → 1,480, offensive-wpa3-sae 523 → 1,450 (Dragonfly mechanics,
  Dragonblood at mechanism level), offensive-wpa2-psk 518 → 1,398
  (handshake cryptography, hashcat operations, a runnable PSK verifier
  validated against published test vectors).
- **lateral-movement 501 → 1,419** — per-protocol movement deep dives
  (PsExec, WMI, WinRM, DCOM, RDP, SSH, BITS) each with its detection
  telemetry, plus an 18-technique detection matrix.
- **edr-xdr-operations 706 → 1,102** — the defensive counterpart:
  sensor operations, detection-content lifecycle, investigation
  workflows with real KQL/SPL, response tradecraft, ASR rule rollout.

New census: **150,290 total lines, median 874, 50 files at 1,000+
lines, zero files below the 350-line floor.** Validator 134/134.

## [1.0.3] — 2026-12-09

### Changed — the depth wave: two book-length flagships

- **windows-internals grows from 1,215 to 13,100 lines.** Ten deep dives
  added: kernel architecture and the executive components, the system-call
  path and the user-mode hook economy, the memory manager, process and
  thread internals, the object manager, handle tables and the registry,
  the I/O subsystem and the driver security surface, the image loader and
  exception dispatch, ALPC/IPC and the Win32 subsystem, the kernel
  visibility surface (callbacks, ETW, PatchGuard), and kernel pool,
  debugging internals and credential stores at rest. Each deep dive
  carries its own references; every structure and API named is documented
  in Microsoft Learn or Windows Internals.
- **offensive-basic-exploitation grows from 1,541 to 12,079 lines** and
  becomes the exploit-development flagship. Eight additions: calling
  conventions and ABI mechanics, advanced stack control (pivoting,
  partial overwrites, SROP, ret2csu), PLT/GOT and the dynamic linker's
  machinery (including ret2dlresolve and one-gadget constraints),
  ptmalloc internals, the heap exploitation technique catalog with a
  glibc version applicability table, format strings as a read/write
  machine plus shellcode engineering, leak craft and entropy arithmetic
  (including blind ROP), and worked walkthroughs 5–8. The file also gains
  the Sources & references section it was missing.
- Library totals now **134 skills across 36 categories, 133,675 lines**
  (mean 998, median 803, deepest file 13,100), validator 134/134.

## [1.0.2] — 2026-12-08

### Added — Purple team depth, endpoint & automation operations

- **Purple Team grows from two skills to four.** `threat-informed-defense`
  (prioritising controls and detections by real adversary behaviour,
  ATT&CK-mapped coverage and gap analysis) and `breach-attack-simulation`
  (BAS platforms, continuous control validation, and acting on results)
  join `purple-team-operations` and `adversary-emulation-testing`.
- **Security Operations (SOC) gains an endpoint arm and an automation
  arm.** `edr-xdr-operations` (endpoint telemetry, Sysmon analysis,
  containment decisions, exclusion tuning) and `soar-automation`
  (playbook design, enrichment, human-in-the-loop gates, guardrails)
  join the triage, SIEM, and network monitoring skills from v1.0.1.
- Library totals now **134 skills across 36 categories** (111,252 lines),
  validator 134/134.

## [1.0.1] — 2026-12-08

### Added — Security Operations (SOC)

- New category, **Security Operations (SOC)** (`Skills/security-operations/`),
  with three skills: `soc-alert-triage`, `siem-log-analysis`, and
  `network-security-monitoring`. v1.0.0 shipped 87 offensive skills against
  8 blue-team ones; this patch starts closing that gap on the operations
  side — the queue where alerts are triaged, and the logs everything else
  is built on.
- Library totals now **130 skills across 36 categories**, validator 130/130.

## [1.0.0] — 2026-12-08

First public release. Everything below landed on day one.

### Added — the library (2026-12-08)

- Catalogue of **127 skills across 35 categories** (`catalogue.json`), each a
  single self-contained `SKILL.md` written to one uniform standard:
  authorization gate first, numbered workflow, technique tables, Evidence ->
  Finding -> Path reporting, closing self-check, minimum 350 substantive
  lines with no ceiling (29 files exceed 1,000 lines; library total 104,404
  lines).
- Master router `SKILL.md` at the repository root: one file mapping and
  routing the whole library, with an authorization gate that applies to every
  skill.
- Full team spectrum: red (offensive + reverse engineering), blue
  (forensics, threat hunting, detection engineering, code audit), purple
  (purple-team operations, adversary emulation testing), yellow (secure code
  review), white (GRC, privacy).
- Full hat spectrum framing: black-hat technique surface taught strictly for
  white-hat purposes, with explicit gray-hat / responsible-disclosure
  methodology in the Utility & Reporting category.
- Audiences in priority order: Muse first (native install paths and
  triggers), other AI agents (portable plain-Markdown skills), and human
  learners (`LEARNING-PATH.md` ordered routes, a difficulty `Level:` line in
  every skill, worked walkthroughs and Sources & references in flagship
  skills).
- `NOTICE.md` authorship and priority record, and an authorship footer in
  every skill file.
- Tooling: `tools/validate-skills.py` (the library standard as an executable
  check), `tools/regen-index.py` (generates `muse-skills.json`), an
  `install.sh` with interactive target prompt, `--category`, `--list` with
  counts, `--dry-run`, and `--help`, and a GitHub Actions workflow
  (`.github/workflows/validate.yml`) running validation and index-drift
  checks on every push and pull request.
- `TESTING.md` with the real validation, install, and link-integrity results.

### Changed

- License: the project uses its own **Muse-Red License (MRL) v1.0** —
  attribution required, the Muse-Red name is not licensed, derivative packs
  stay under the same license, authorized use only.
- The anti-lose audit added three skills the first catalogue lacked
  (`keylogger-development`, `social-reconnaissance`, `windows-internals`)
  and deepened 30 existing skills on measured head-to-head gaps.
