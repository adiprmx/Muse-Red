---
name: game-security-anticheat
description: Assess and design game security and anti-cheat systems covering client trust, memory, input, network and enforcement for authorized studio assessments.
---
# Game Security & Anti-Cheat
Design, assess, and harden anti-cheat systems by treating the client as untrusted and validating every security claim on the server and in telemetry.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Game security is not a single product. It is a layered control system that spans the game client, the operating system, the network protocol, the authoritative server, the economy ledger, and the enforcement process. No single layer stops cheating. The job of the operator is to understand what each layer can and cannot prove, to combine layers so that bypassing one still leaves the others effective, and to measure whether cheating actually pays after all controls are in place.

> **The principle:** The foundational principle, stated in Valve Steamworks documentation, in Gabriel Gambetta's client-server game architecture writing, and in every credible anti-cheat engineering source, is: never trust the client.

The client binary runs on hardware the player controls, with privileges the player controls, on an operating system the player can modify. Anything the client computes, stores, or reports can be read, altered, or fabricated. Anti-cheat design starts from that assumption, not from the hope that obfuscation will hide the flaw.

This skill covers the full assessment surface:

- Client trust flaws and why client-side checks alone fail.
- Memory manipulation classes: external, internal, kernel, hypervisor, and DMA hardware.
- Input automation: aimbots, triggerbots, recoil control, and humanized variants as detection problems.
- Network and protocol manipulation: packet editing, replay, lag switching, and prediction abuse.
- Anti-cheat architectures: user-mode, kernel-mode, boot-start, hypervisor-assisted, and server-only designs.
- Server-side validation, data minimisation, and behavioural detection including machine learning.
- Economy integrity: duplication, double-spend, botting, and real-money trading pressure.
- Ban and enforcement design: delayed bans, ban waves, hardware bans, shadow restrictions, and appeals.
- Assessment methodology for studios that own or are engaged to test a game.

Framing: all cheat-side material in this skill is presented as attack-class analysis for anti-cheat design and authorized game-security assessment. Understanding how a class works at the architectural level is required to defend against it. This skill does not provide ready-to-use cheat code, offsets, or bypass instructions for live games.

Key distinctions the operator must hold at all times:

| Distinction | Why it matters |
|---|---|
| Prevention vs detection vs enforcement | Prevention stops an action, detection observes it, enforcement punishes it; conflating them produces false confidence |
| Client evidence vs server evidence | Client evidence is forgeable; server evidence is authoritative only for what the server independently computes |
| Signature vs heuristic vs behavioural | Signatures catch known tools, heuristics catch suspicious structure, behaviour catches rule-compliant cheating |
| Account ban vs hardware ban vs association ban | Each attaches to a different identifier and has different collateral and evasion properties |
| Competitive cheating vs economy abuse | Different motives, different controls; anti-cheat alone does not fix economy bugs |
| User-mode visibility vs kernel visibility | A scanner can only see at or below its own privilege level; anything above it can lie to it |

The privilege ladder on Windows x86-64, which drives most PC anti-cheat design:

| Level | What runs there | Anti-cheat implication |
|---|---|---|
| Ring 3 (user mode) | Game client, overlays, browsers, ordinary applications | Scanner here can be hooked, patched, or fed forged API answers by kernel code |
| Ring 0 (kernel mode) | ntoskrnl, signed drivers, anti-cheat drivers | Can register OS callbacks, strip handles, enumerate drivers and processes authoritatively within the OS |
| Boot-start (Ring 0, early) | Drivers loaded by the loader / Service Control Manager before most user code | Observes drivers that load after it; closes the load-first race that demand-start drivers lose |
| Hypervisor (Ring -1, VTL) | Windows Virtualization-Based Security (VBS), Hyper-V, HVCI | Can isolate kernel memory and enforce code integrity below the kernel itself |
| Firmware / hardware | UEFI Secure Boot, TPM 2.0, IOMMU (Intel VT-d / AMD-Vi) | Provides measured boot, attestation, and DMA isolation that software alone cannot |

Anti-cheat history in one line per era, each era a response to the previous bypass:

| Era | Dominant cheat location | Dominant defence response |
|---|---|---|
| Early user-mode | Separate user-mode process reading memory | User-mode scanners, signature checks (early VAC model) |
| Injection era | DLL inside the game process | In-process integrity checks, module enumeration |
| Kernel era | Unsigned then signed kernel drivers reading/writing memory | Kernel anti-cheat drivers with handle stripping and callbacks |
| BYOVD era | Legitimately signed vulnerable drivers abused for kernel access | Vulnerable-driver blocklists, HVCI, stricter driver attestation |
| Hypervisor era | Cheat hypervisor below the kernel virtualizing the OS | Hypervisor detection, VBS/HVCI requirements |
| DMA era | FPGA PCIe device plus second PC, no cheat code on the gaming PC | PCIe enumeration, IOMMU enforcement, TPM-backed attestation, behavioural detection |

That progression is documented across Riot Vanguard engineering posts, Easy Anti-Cheat and BattlEye public material, the ARES 2024 rootkit-likeness study of FACEIT AC and Vanguard (Dorner et al.), and PCIe DMA defensive research. The lesson is structural: every move by defenders to a lower layer was forced by attackers already operating there. Designing a new user-mode-only anti-cheat for a competitive PC shooter in the current era is an outdated assumption, flagged as such throughout this skill.

## When to use

Use this skill when the task is an authorized game-security assessment or anti-cheat design review. Typical triggers:

| Situation | Primary focus |
|---|---|
| New multiplayer title in design or pre-launch | Threat model, server authority design, data minimisation, anti-cheat vendor selection |
| Live title with rising cheat reports | Detection gap analysis, telemetry review, ban-wave and appeals audit |
| Studio evaluating kernel anti-cheat | User-mode vs kernel trade-off, privacy, stability, platform requirements (TPM, Secure Boot, IOMMU) |
| Suspected DMA or hardware cheating problem | PCIe/IOMMU posture, attestation, behavioural fallback |
| Economy inflation or duplication incident | Ledger integrity, transaction design, reconciliation, bot/farming analysis |
| Aimbot or automation complaints that client scans miss | Behavioural detection design, replay review, ML pipeline assessment |
| Peer-to-peer or listen-server title | Host trust flaws, peer validation, migration path to dedicated authoritative servers |
| Mobile or console title | Platform-specific trust (jailbreak/root, modified clients), server validation, receipt verification |
| Esports or tournament integrity review | Stricter client requirements, hardware checks, manual review process, match voiding policy |
| Post-incident review after a ban wave or false-positive event | Evidence quality, delayed-ban logic, appeals and rollback (rank, economy) |

Do not use this skill for:

- Cheating in a live game against other players, or building a cheat for that purpose.
- Bypassing an anti-cheat protecting a game the assessor does not own or is not engaged to assess.
- Assessing a third-party title's anti-cheat by attacking its live service without written engagement.
- Account or hardware ban evasion for personal play.
- Any work where the authorization gate in the next section cannot be satisfied and recorded.

If the request mixes a legitimate design question with a request for a live bypass, complete only the design and defensive portion and record the excluded portion in the report.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** No active step begins until target, scope, and permission are recorded. Record all three before any scanning, testing, instrumentation, or traffic manipulation, even in a lab.

Required record:

| Field | What to record |
|---|---|
| Target | Game title and build, client platform(s), server environment (dev / staging / dedicated test / live-with-permission), anti-cheat product and version if known |
| Scope | In-scope systems (client, server, protocol, economy, telemetry pipeline), out-of-scope systems, allowed techniques, prohibited techniques, test accounts and hardware provided |
| Permission | Who authorized the work (studio, publisher, or platform owner), in what form (contract, engagement letter, internal ticket), date range, and any live-player impact restrictions |
| Data handling | What telemetry, memory dumps, replays, and account data may be collected, where it is stored, and when it is deleted |
| Enforcement restriction | Whether the assessment may trigger real bans (normally: no; use flagged test accounts and a segregated enforcement path) |

Rules:

- Assessment only on games and environments the owner owns, develops, or is formally engaged to assess.
- No cheating in live games against other players. Behavioural tests that need a live match use private lobbies, bots, staff accounts, or a test realm.
- Active client tampering tests run on isolated test machines and test builds, not on a machine with a production anti-cheat identity that could pollute real ban data.
- Network manipulation tests run against test servers. Never direct packet, lag, or load manipulation at production servers shared with real players without explicit live-test permission recorded above.
- If scope is ambiguous, treat the ambiguous system as out of scope until the authorizer clarifies in writing.
- Third-party anti-cheat vendor components (for example a vendor kernel driver) are assessed through their documented integration surface and observable behaviour unless the engagement explicitly includes the vendor's own authorization for deeper work.
- Legal and policy review: kernel drivers, hardware fingerprinting, and telemetry collection carry privacy and consumer-law obligations that vary by jurisdiction. Flag them for the studio's legal review; do not treat technical feasibility as permission.

## Workflow

```mermaid
flowchart TD
    A["1 · Engagement and threat model"] --> B["2 · Architecture review (static)"] --> C["3 · Client trust assessment (lab)"] --> D["4 · Memory manipulation surface review"] --> E["5 · Input and aim automation assessment"] --> F["6 · Network and protocol assessment"] --> G["7 · Server validation and economy integrity review"] --> H["8 · Behavioural detection and telemetry review"] --> I["9 · Enforcement design review"] --> J["10 · Reporting and remediation roadmap"]
```

Numbered phases. Complete each phase's exit criteria before moving to the next. Record evidence as you go, not at the end.

### Phase 1 - Engagement and threat model

1. Complete the authorization record from the previous section.
2. Identify the game's genre, match structure, ranking and prize exposure, economy and trading model, and platforms.
3. Classify attacker goals: competitive advantage, economy profit, account theft/resale, griefing, or cheat-selling as a business.
4. Classify attacker tiers: casual tool user, subscriber to a commercial cheat, cheat developer, hardware-cheat user, bot-farm operator.
5. Map the trust boundaries: client process, client machine, network, server, database/ledger, admin and support tooling.
6. Exit criteria: written threat model with attacker tiers mapped to the assets each tier targets.

### Phase 2 - Architecture review (static)

7. Determine the network model: dedicated authoritative server, listen server, or peer-to-peer. Record which state the server owns and which state the client asserts.
8. Inventory what the server replicates to each client: all entities, area-of-interest entities, or visibility-culled entities only.
9. Review movement, combat, cooldown, inventory, and currency flows: does the client send intent or outcome?
10. Review the build pipeline: code signing, asset encryption or obfuscation, anti-tamper, version enforcement, and update channel integrity.
11. Review secrets in the shipped client: API keys, private endpoints, debug commands, developer backdoors, and leftover test code. Assume anything shipped can be extracted.
12. Review the anti-cheat integration: vendor, components (user-mode module, service, kernel driver), load timing, heartbeat design, and failure behaviour (fail-open or fail-closed).
13. Exit criteria: architecture diagram with every client-asserted value marked as untrusted and every server-validated value marked with its check.

### Phase 3 - Client trust assessment (lab)

14. On a test machine with a test build, confirm what a local user with administrator rights can observe: process memory, loaded modules, files, registry/state, and network traffic of their own client.
15. Confirm which client integrity checks exist: file hashes, code-section integrity, debugger detection, module allow/deny lists, and how each check reports (local decision vs server-reported telemetry).
16. Confirm handle and access controls: whether another local process can open the game process, and what the anti-cheat driver strips or denies.
17. Test the load-order question: what loads before the anti-cheat, and what could already be resident when it starts (demand-start vs boot-start gap).
18. Test platform trust signals: Secure Boot state, TPM availability, HVCI/VBS state, IOMMU state, driver blocklist enforcement, test-signing mode detection.
19. Exit criteria: a table of client checks, each rated as locally bypassable, server-corroborated, or purely cosmetic.

### Phase 4 - Memory manipulation surface review

20. Classify the game's exposure to each memory class in the Techniques section: external reads, internal injection, kernel access, hypervisor access, DMA.
21. For each class, record the existing control (handle stripping, guarded/protected memory, integrity scanning, driver enumeration, IOMMU) and the residual risk.
22. Review what sensitive state must exist in client memory for rendering and prediction, and whether any of it can be reduced, delayed, or culled server-side.
23. Review overlay and rendering exposure: whether game data can be presented outside the game process without modifying it.
24. Exit criteria: memory-class risk table with control and residual risk per class; no class marked "not applicable" without a stated reason.

### Phase 5 - Input and aim automation assessment

25. Inventory input paths: raw mouse/keyboard, controller (including aim assist), touch, and any accessibility or macro tooling the game officially supports.
26. Review which aim-relevant computations happen client-side and what input telemetry the server receives (view angles per tick, fire events, input timing).
27. Assess current detection for snap, tracking, reaction-time, and consistency anomalies using replay and telemetry from test accounts, not live players.
28. Review human-review tooling: can a reviewer watch a synchronized replay with view-angle data and render a verdict that becomes labelled training data?
29. Exit criteria: list of behavioural signals available server-side today, signals that would require new telemetry, and known false-positive risks per signal (high-skill players, aim assist, high-ping, accessibility devices).

### Phase 6 - Network and protocol assessment

30. Review transport security: encryption, authentication, sequence numbers / anti-replay, and session binding. Note whether the protocol uses DTLS or an equivalent authenticated encrypted transport.
31. Review server handling of impossible inputs: movement speed and acceleration budgets, teleport distance, fire-rate and cooldown enforcement, line-of-sight and visibility checks at hit validation time.
32. Review lag compensation design: maximum rewind window, input buffering limits, and how gaps in input arrival are handled and logged.
33. Review peer-to-peer or host-migration logic if present: who wins state conflicts, and can a malicious host or peer fabricate state for others?
34. Test on a test server with authorized test clients: malformed packets, replayed packets, out-of-order and delayed packets, and impossible movement claims. Record server response (reject, correct, disconnect, log) per case.
35. Exit criteria: protocol test matrix with expected vs observed server behaviour.

### Phase 7 - Server validation and economy integrity review

36. Audit every server endpoint and message handler that changes persistent state: does it validate schema, ranges, ownership, state preconditions, and rate?
37. Audit economy operations for atomicity and idempotency: trades, crafting, purchases, reward claims, gacha/pulls, mail/attachment claims.
38. Check receipt and payment validation: store receipts verified server-side with the platform store, one-time consumption per transaction identifier.
39. Review reconciliation: are currency and item creation/destruction totals compared against expected sources and sinks on a schedule, with alerting on divergence?
40. Review bot and farming controls: rate limits, trade limits, behavioural farming signals, and account-creation friction.
41. Exit criteria: economy operation table with atomicity, idempotency, and validation status per operation.

### Phase 8 - Behavioural detection and telemetry review

42. Inventory telemetry: what is logged per match, per shot/action, per session, and per account, and how long it is retained.
43. Review cohort baselining: are players compared against rank, platform, input device, region, and patch-version cohorts, or against a single global baseline?
44. Review any machine-learning detection: training data provenance (for example human-review verdicts, as in Valve's VACnet design), feature classes, conviction thresholds, and whether model output alone can ban or only queues human review.
45. Review detection latency: real-time (in-match action), post-match, or delayed batch. Record the deliberate trade-off chosen and why.
46. Measure false-positive handling: shadow restriction, limited matchmaking, manual review queue, and rollback on overturn.
47. Exit criteria: detection pipeline diagram from telemetry to enforcement decision, with a named human or rule accountable at each automated step.

### Phase 9 - Enforcement design review

48. Review the penalty ladder: warning, match removal, limited/shadow matchmaking, temporary suspension, account ban, hardware ban, and legal referral for cheat sellers where the studio pursues it.
49. Review ban timing policy: instant vs delayed vs wave, and whether the rationale (denying cheat developers an A/B testing signal, per Riot's published Vanguard reasoning) is documented.
50. Review hardware ban composition and collateral risk: second-hand hardware, shared machines, internet cafes, family PCs.
51. Review appeals: evidence standard, reviewer independence from the detection team, response time, and what is restored on a successful appeal (account, rank, items, tournament results).
52. Review communication: what the banned player is told, what honest players in affected matches are told, and whether rank/economy rollback exists for victims.
53. Exit criteria: enforcement matrix mapping detection confidence to penalty, timing, and appeal path.

### Phase 10 - Reporting and remediation roadmap

54. Convert evidence to findings using the Evidence -> Finding -> Path structure in the reporting section.
55. Prioritize remediation by attacker cost imposed per engineering cost: server authority and data minimisation first, then detection, then additional client hardening.
56. Separate fixes into: design fixes (server owns the state), detection additions (new telemetry or models), vendor/integration changes, and policy fixes (enforcement, appeals).
57. Re-test each remediated finding on the test environment and record the new observed behaviour.
58. Exit criteria: report delivered, roadmap sequenced, re-test results recorded, and all test accounts, dumps, and captured traffic disposed of per the data-handling record.

## Techniques

Dense reference tables. Each row is a real, documented class. Use them as checklists during the workflow phases, not as a substitute for them.

### Client trust flaws

| Flaw | Mechanism | Consequence | Primary fix |
|---|---|---|---|
| Client-asserted position | Client sends coordinates, server accepts them | Teleport, speed hacks, noclip | Server simulates movement from input intent and enforces speed/acceleration budgets |
| Client-asserted damage or kills | Client reports hit outcome or damage amount | One-hit kills, god-mode inversions, fabricated results | Server validates hits against position, line of sight, weapon, range, and cooldown |
| Client-asserted currency/items | Client reports balance or inventory change | Duplication, infinite currency | Server is the ledger; client sends requests, server computes outcomes |
| Excess replication | Server sends all entity positions to every client | Wallhack/ESP has data to read even without any write access | Visibility/interest culling: send only what the client can plausibly see or hear |
| Secrets in the client | Keys, hidden endpoints, debug logic shipped in the binary | Key extraction, private API abuse, hidden feature activation | No secrets in shipped clients; server-side keys only; remove debug paths from release builds |
| Predictable client RNG | Outcomes rolled client-side or with a seed the client knows | Outcome prediction and manipulation | Server rolls all consequential outcomes |
| Local save / local profile trust | Progress, unlocks, or entitlements stored and trusted locally | Save editing becomes online advantage | Server stores entitlements; local data is a cache, never the record |
| Time trust | Client clock used for cooldowns, events, or rewards | Clock manipulation accelerates timers | Server timestamps all consequential events |
| Version trust | Server accepts any client version | Modified or outdated clients connect freely | Version and build attestation at session start; reject or segregate mismatched builds |

### Memory manipulation classes

| Class | Where cheat code runs | How it reaches game data (documented mechanism) | What can observe it | Residual detection |
|---|---|---|---|---|
| External (user mode) | Separate process on the same machine | Opens the game process with OpenProcess and reads/writes via ReadProcessMemory / WriteProcessMemory (Windows API) following pointer chains from module base plus offsets | User-mode and kernel anti-cheat; kernel drivers can strip handles via ObRegisterCallbacks (removing PROCESS_VM_READ / PROCESS_VM_WRITE / PROCESS_CREATE_THREAD) | Handle telemetry, memory integrity checks, behavioural detection |
| Internal (injected) | Inside the game process | DLL injection (for example via CreateRemoteThread) or manual mapping; code then reads its own address space directly and can hook engine and rendering functions | In-process integrity checks, module enumeration, code-section hashing, thread start-address checks | Integrity scanning, hook detection, behavioural detection |
| Kernel cheat | Kernel driver (Ring 0) | Driver reads/writes process memory below the OS API layer, bypassing user-mode handle checks | Kernel anti-cheat at equal privilege: driver enumeration, callback integrity, PatchGuard (Kernel Patch Protection) interactions | Boot-start load order, driver blocklists, HVCI, behavioural detection |
| BYOVD-assisted | User-mode loader plus a legitimately signed vulnerable driver | Bring Your Own Vulnerable Driver: a signed driver with an exploitable flaw or over-exposed IOCTL (arbitrary read/write, physical memory mapping, MSR access, process termination) is loaded legitimately, then abused for kernel access (documented by ESET Research, 2022; MITRE ATT&CK T1068) | Microsoft vulnerable driver blocklist, anti-cheat blocklists (Vanguard publicly blocks known vulnerable drivers), HVCI | Blocklist currency, HVCI enforcement, behavioural detection |
| Manual-mapped driver | Kernel, without a normal load image | Driver image mapped manually so it does not appear as a loaded module; system threads may have start addresses outside any loaded driver | Kernel anti-cheat scanning for unsigned code regions and orphan thread start addresses (public EAC/BattlEye analyses describe this check) | Memory scanning for unbacked executable pages, thread auditing |
| Hypervisor cheat | Below the kernel (Ring -1) | Thin hypervisor virtualizes the running OS and intercepts memory access or system events from underneath | VBS/HVCI posture checks, hypervisor presence and timing checks, TPM attestation of boot state | Attestation, behavioural detection; hardest software-only class to prove from inside the guest |
| DMA hardware cheat | Second PC plus FPGA PCIe card in the gaming PC | Card uses PCIe bus-mastering to issue Memory Read TLPs directly against system RAM; no cheat code executes on the gaming PC; results go to the second PC; aim output often via a separate USB HID actuator device | PCIe configuration-space enumeration, device behaviour probing, IOMMU (VT-d / AMD-Vi) restricting device memory access, TPM/Secure Boot attestation (FACEIT and Riot publish IOMMU requirements; Epic added IOMMU for Fortnite tournaments in Feb 2026) | IOMMU enforcement is the structural fix; behavioural detection is the fallback when the device is perfectly emulated |
| Overlay / ESP presentation | Separate window or captured frame | External cheat draws a transparent topmost overlay window (documented WS_EX_LAYERED / WS_EX_TRANSPARENT pattern) or renders on the second PC from DMA data; game process is never modified | Window and overlay enumeration, screen-capture surface checks | Reduce replicated data server-side so there is less to draw |

Notes on contested claims in this area, resolved:

- Claim "DMA is undetectable": false as stated, incomplete as a risk statement. A naive PCILeech-style FPGA card exposes a distinctive PCIe configuration space (stock Xilinx Vendor ID 0x10EE is widely blocklisted). Firmware that clones a real device's configuration space raises the bar, which is exactly why vendors moved to behavioural probing of devices and to IOMMU enforcement, which blocks the memory access itself regardless of disguise. Correct statement: DMA defeats software scanning of the gaming PC; it does not defeat hardware isolation or behavioural analysis.
- Claim "kernel anti-cheat sees everything": false. A kernel driver sees what the OS sees. It cannot by itself prove a clean boot if a malicious driver or hypervisor loaded before it, which is the documented reason for boot-start loading, Secure Boot, TPM measured boot, and HVCI as complements rather than alternatives.

### Injection and hooking sub-classes (analysis level)

| Sub-class | Documented mechanism | Detection surface |
|---|---|---|
| LoadLibrary injection | Remote thread forces the target to load a DLL via the normal loader | Module appears in loader lists; image-load callbacks (PsSetLoadImageNotifyRoutine) fire |
| Manual mapping | Loader logic copied into the cheat; DLL mapped without the OS loader | No loader entry; executable private memory not backed by an image file; image-load callback does not fire |
| Thread hijacking | Existing thread in the target is redirected to cheat code | Thread context and start-address anomalies; unexpected execution in private regions |
| API hooking (inline / IAT) | Function prologue patched or import address table entry replaced inside the process | Code-section integrity hashes diverge from disk image; import table anomalies |
| Rendering hook | Internal cheat hooks the graphics API present/render path to draw ESP in-frame | Hook detection on known graphics entry points; integrity checks |
| Function hooking of engine methods | Virtual-table (vtable) pointer or entry replaced to intercept engine calls | Vtable integrity checks; pointer range validation (pointers must land inside known modules) |
| Return-address manipulation classes | Call stack made to appear as if calls originated from legitimate modules (spoofing classes documented in Windows internals research) | Stack walking with validation against unwind data; kernel-side call-stack telemetry |

### Input automation and aimbots as detection problems

| Cheat class | What it automates | Why server validation alone cannot stop it | Detection signals (server/telemetry) |
|---|---|---|---|
| Memory aimbot | Reads target positions from memory, computes angles, writes view angles or mouse movement | The resulting input is syntactically valid human-like input; the server cannot tell who or what generated it | View-angle snap velocity and acceleration distributions, flick-angle distribution, time-to-target, tracking error and overshoot statistics |
| Visual / CV aimbot | Captures the screen, detects targets with an object-detection model, moves the mouse | Never touches game memory, so memory scanning is irrelevant | Behavioural signals only; input-device telemetry; identical statistical approach to memory aimbots |
| Triggerbot | Fires when the crosshair is over a target | Fire input itself is legal | Reaction-time distribution below human plausibility, fire timing correlation with target exposure, consistency across hundreds of events |
| Recoil / spray control | Applies a learned counter-pattern to mouse movement while firing | Inputs remain within legal ranges | Pattern correlation across sprays, unnaturally low vertical dispersion, identical correction curves repeated |
| Silent aim classes | Shots register on target without visible crosshair movement (exploits client-asserted hit or angle handling where it exists) | Indicates a server validation gap, not just automation | Mismatch between view angle at fire time and hit location; fix the validation gap first, then behaviour |
| Humanized aimbot | Adds smoothing, jitter, reaction delay, and miss simulation to any of the above | Deliberately mimics human statistics | Longitudinal analysis: cohort comparison over many matches, target-selection patterns (for example pre-aim at occluded targets), information-use anomalies (tracking through walls) |
| Macro / scripting | Repeats timed input sequences (movement tech, combos, farming routes) | Each input is legal | Inter-input interval regularity, sequence repetition entropy, session-length and path repetition for farming |
| Hardware input actuator | Second PC or microcontroller presents as a USB HID mouse/keyboard and injects computed input | Input arrives through a genuine HID path | Device enumeration and behaviour probing on the client; behavioural aim statistics on the server |
| Controller automation classes | Modified controller, strike-pack style devices, or software remapping that adds rapid-fire / anti-recoil | Platform input path is trusted by design | Fire-interval regularity, recoil compensation signatures, platform policy enforcement |

Behavioural detection facts anchored in published work:

- Valve's VACnet (John McDonald, GDC 2018, "Robocalypse Now") models aim around the shot event: view-angle (pitch/yaw) sequences in a window before and after each shot, aggregated over many shots, classified by a deep-learning model trained on human Overwatch review verdicts. Valve reported conviction rates rising from roughly 15-30 percent (human reports alone) to roughly 80-95 percent for ML-flagged cases routed to review. Treat the percentages as Valve's 2018 reported figures for that pipeline, not as a universal benchmark.
- Peer-reviewed work (Pinto et al., Machine Learning journal, 2021) showed convolutional networks on multivariate human-computer interaction time series can classify aimbot and triggerbot behaviour at high accuracy in controlled experiments without in-game data. Controlled accuracy does not transfer directly to live populations with high-skill outliers; production systems therefore use models to prioritize review and combine signals, not as sole instant-ban oracles.
- Production constraint documented across Riot, Valve, and Blizzard public discussion: false positives are far more costly than false negatives. A missed cheater degrades matches; a wrongly banned honest player destroys trust and generates appeals, press, and churn. Systems are tuned conservatively, accept detection latency (often many matches of data), and keep a human or high-confidence threshold before permanent enforcement.

### Network and protocol manipulation

| Class | Mechanism | Games most exposed | Server-side defence |
|---|---|---|---|
| Packet editing | Intercept and modify client-to-server messages in transit or via a local proxy/hook | Any game whose server trusts message contents | Authenticated encrypted transport, schema and range validation on every field, server recomputation of outcomes |
| Packet replay | Capture a valid message (reward claim, purchase, shot) and resend it | Economy and reward flows without anti-replay | Sequence numbers, nonces, idempotency keys, one-time consumption of transaction identifiers |
| Packet delay / selective drop (lag switch class) | Deliberately withhold outgoing traffic briefly, then release the backlog; abuses lag compensation and prediction tolerance (documented since peer-to-peer era; Wikipedia, cheating in online games) | Peer-to-peer and generous lag-compensation designs; client-authoritative hit registration | Cap lag-compensation rewind (commonly a few hundred milliseconds), limit buffered input execution per tick, log and flag repeated input-gap patterns during engagements |
| Speed hack (clock class) | Client clock or tick rate manipulated so the client simulates faster | Client-authoritative or client-trusted movement | Server-side movement budget based on server time: maximum distance per elapsed server time, with correction and logging |
| Teleport / position fabrication | Client asserts a distant position | Client-authoritative movement | Server simulates from inputs; position deltas beyond physical possibility are rejected, not corrected silently forever |
| Desync abuse | Force a state divergence between client and server, then exploit reconciliation | Weak reconciliation and host-migration designs | Server wins all consequential conflicts; reconciliation events logged as telemetry |
| Host manipulation (P2P / listen server) | Malicious host fabricates state, kicks, or lags selected peers | Peer-to-peer and player-hosted designs | Dedicated authoritative servers for competitive play; if P2P is unavoidable, peer cross-validation and host reputation |
| Protocol reverse engineering for bots | Client protocol reimplemented headlessly so no game client runs at all | Games with weak session attestation | Session attestation (anti-cheat heartbeat bound to the session), behavioural bot detection, account-creation and rate controls |
| DDoS / connection disruption | Flood server or opponent connections to force disconnects or win by forfeit | Tournament and ranked play, peer-exposed IPs | Dedicated servers that hide player IPs, infrastructure DDoS mitigation, match void (not loss) on proven disruption |
| Stream / information leakage abuse | Using broadcast delay gaps, spectator data, or APIs to obtain hidden state (stream sniping class) | Streamed competitive titles, spectator modes | Broadcast and spectator delays, API data minimisation, delayed public match data |

### Anti-cheat component techniques

| Technique | Layer | Documented behaviour | Limitation |
|---|---|---|---|
| Signature scanning | User mode and kernel | Hash files, memory regions, and driver images; compare against known-cheat databases (VAC has used signature detection since its early design) | Catches known tools only; polymorphic and private cheats evade it |
| Code and file integrity checks | User mode (in-process) | Hash game code sections and assets at load and periodically; report mismatches | Reporter runs in the untrusted environment; results need server corroboration |
| Handle stripping | Kernel | ObRegisterCallbacks intercepts handle creation for the game process and removes dangerous rights (PROCESS_VM_READ, PROCESS_VM_WRITE, PROCESS_CREATE_THREAD) before the handle is granted (documented EAC/BattlEye mechanism) | Does not stop kernel or DMA readers that never request a handle |
| Process / thread / image callbacks | Kernel | PsSetCreateProcessNotifyRoutine, PsSetCreateThreadNotifyRoutine, PsSetLoadImageNotifyRoutine notify the driver of every process, thread, and image load system-wide | Visibility is OS-level; hypervisor and DMA activity below/outside the OS is not covered |
| Driver enumeration and blocklisting | Kernel and boot | Enumerate loaded drivers; block known cheat drivers and known vulnerable drivers (BYOVD prevention); Microsoft maintains a vulnerable driver blocklist, Vanguard maintains its own | Blocklists are reactive; a newly disclosed vulnerable driver is usable until listed |
| Protected / guarded memory | Kernel | Regions of game memory made inaccessible to non-whitelisted threads (Riot documents guarded-region concepts; independent reverse-engineering describes page-table level isolation in Vanguard) | Protects selected state, not the whole process; rendering still needs data somewhere readable |
| Anti-debug and anti-VM checks | User mode and kernel | Detect debuggers, instrumentation, and analysis environments attached to the game process | Legitimate developers and accessibility tools can collide; use as a signal, not a sole ban basis |
| Obfuscation and anti-tamper of the anti-cheat itself | User mode and kernel | Virtualization-based obfuscation, packing, and self-integrity in vendor binaries (public analyses of EAC describe custom VM obfuscation) | Raises analysis cost; does not create a trust root; determined analysts still reverse it given time |
| Heartbeat / session attestation | Client to server | Protected session must continuously prove the anti-cheat is alive and unmodified; server drops or flags sessions whose heartbeat fails (EAC server interface confirms clients are in a protected session) | Heartbeat runs on the client; sophisticated tampering targets the heartbeat itself, so bind it to kernel-verified state where possible |
| Hardware fingerprinting for bans | Client collection, server storage | Collect multiple identifiers (disk serials, SMBIOS/motherboard UUID, MAC addresses, TPM-related identifiers), hash and store server-side at ban time | Identifiers can be spoofed at kernel level (HWID spoofer class); fingerprinting carries privacy obligations and second-hand hardware collateral |
| Boot attestation | Firmware / TPM | Secure Boot enforces signed boot chain; TPM measured boot records PCR values; attestation quote lets the server verify boot state (FACEIT documents this chain in its Windows Security Requirements FAQ) | Requires capable hardware and correct firmware configuration; excludes some legitimate low-end or misconfigured machines |
| IOMMU enforcement | Hardware / OS | IOMMU (VT-d / AMD-Vi) with VBS restricts each PCIe device to assigned memory ranges, so a DMA card cannot read game memory (FACEIT FAQ describes IOMMU as a firewall for RAM; Epic requires it for Fortnite tournaments) | Firmware quality varies; passthrough misconfiguration silently disables protection; small performance cost on some systems |
| Server-side statistical detection | Server | Per-action and per-match statistics compared to rank/input/patch cohorts; outliers queued for review or ML scoring (FairFight is the documented server-only example of this model) | Needs volume and time; cannot prevent a cheat's first matches, only shorten its profitable life |
| ML behavioural detection | Server | Sequence models over aim/input telemetry trained on labelled verdicts (VACnet model) | Domain shift on new games/patches invalidates training data (Valve rebuilt labelling for CS2 via a new review portal); adversarial humanization erodes margins |
| Human review | Server / operations | Trained reviewers or trusted community reviewers judge anonymized replays; verdicts enforce and also label training data (Counter-Strike Overwatch model) | Slow and expensive; reviewer quality must itself be scored and audited |

### Anti-cheat products: documented architectures compared

| System | Owner | Components (documented) | Driver timing | Ban decision | Notes |
|---|---|---|---|---|---|
| Vanguard | Riot Games | User-mode client, kernel driver vgk.sys, platform backend | Boot-start (historically always-on from boot; Riot has since introduced on-demand variants with pre-checks) | Riot | Requires TPM 2.0 and Secure Boot on Windows 11; blocks known vulnerable drivers; used by Valorant and League of Legends |
| Easy Anti-Cheat (EAC) | Epic Games (acquired from Kamu, 2018) | Bootstrapper/launcher, user-mode service (EasyAntiCheat_EOS.exe), kernel driver (EasyAntiCheat_EOS.sys), in-game module, server interface via Epic Online Services | With the game; stops when the game exits | Publisher (EAC flags; the publisher bans, per Epic's own description) | Licensed across 200+ titles including Fortnite, Apex Legends, Rust; on Linux/Proton it runs without a Windows-style kernel driver |
| BattlEye | BattlEye Innovations | BEService.exe (SYSTEM service), BEDaisy.sys (kernel driver), BEClient.dll (in-game) | With the game | Publisher / BattlEye global bans depending on title | Long-running vendor across PUBG, Rainbow Six Siege, DayZ, Arma, GTA Online (PC) |
| VAC | Valve | User-mode modules delivered via Steam, server-side checks | With the game (no kernel driver) | Valve | Signature-based heritage; enforcement deliberately delayed days to weeks after detection per Valve's documentation; VAC bans are account bans, extended to accounts sharing a phone number where the developer enables it |
| VACnet / VAC Live | Valve | Server-side deep-learning over demo telemetry plus human review (Overwatch) | Server-side, continuous; VAC Live can act in-match in CS2 including match cancellation | Valve, with human review in the loop historically | GDC 2018 architecture is the public reference; CS2 required retraining due to domain shift |
| FACEIT Anti-Cheat | ESL FACEIT Group | Client app, kernel driver, server-side SDK; Human Input Detection ML layer | Boot-loaded driver; app must run during protected matches | FACEIT | Requires TPM 2.0, Secure Boot, and phased IOMMU/VBS enforcement; publishes DMA ban figures from its IOMMU rollout |
| RICOCHET | Activision | PC kernel driver (game-session scoped), server analytics, investigations, mitigations including limited matchmaking | Driver runs only while a protected Call of Duty title runs | Activision | Publicly documents mitigations that degrade the cheater's experience (for example isolating suspicious accounts) alongside bans |
| EA Javelin | Electronic Arts | Kernel anti-cheat with boot protection features in Battlefield titles | With the game, plus boot protection components | EA | Shipped with recent Battlefield titles; requires Secure Boot in supported configurations |
| FairFight | GameBlocks | Server-side statistics only; no client component | No client driver | Publisher | Documented example that a server-only statistical model is viable for some genres and insufficient alone for high-stakes FPS |

Rootkit-likeness debate, stated accurately: the ARES 2024 study by Dorner et al. scored FACEIT AC and Vanguard above its rootkit-like threshold on behavioural criteria (boot-time execution, callbacks, persistence, information collection), while BattlEye and EAC scored below it. Vendors dispute the framing. For assessment purposes the operational facts matter more than the label: kernel anti-cheats are highly privileged, closed-source, and always-on or session-scoped by design, and that privilege is itself a risk to be governed (signing, update integrity, vulnerability response, uninstall cleanliness, privacy disclosure), regardless of which side of the terminology debate the studio takes.

### Economy and bot techniques

| Class | Root cause | Documented example pattern | Control |
|---|---|---|---|
| Item/currency duplication | Non-atomic trade, craft, or drop; crash/reconnect timing between client and server state | Repeatedly documented in MMORPG incidents, including Nexon's Mabinogi gold duplication cases (2014 housing transaction lag; 2025 NPC shop flaw creating billions of gold in hours, per Nexon reporting) | Database transactions (all-or-nothing), unique item identifiers, server ledger, reconciliation jobs |
| Double-spend / over-redemption | Concurrent requests against a one-time reward or limited stock | Parallel claim requests racing before the first is recorded | Idempotency keys, business-logic locking, unique constraints enforced in the database, not only in code |
| Receipt replay / forgery | Store receipt trusted without server verification or reused | Mobile and PC store flows | Server-side receipt validation with the platform store; consume each transaction ID exactly once |
| Race-condition shop abuse | Price, quantity, or currency checked and charged in separate steps | Buy/sell loops that profit from the gap | Single transactional operation; server-side prices from server config only |
| Gold farming bots | Repetitive play is automatable and output is tradable | Bot farms running many clients on fixed routes and schedules | Behavioural farming detection, trade and velocity limits, economy sinks, account-creation friction |
| Headless protocol bots | Protocol reimplemented without the game client | Farming and market manipulation at scale | Session attestation, behavioural analysis, rate limits per account and per payment identity |
| Market manipulation | Coordinated buying/selling distorts the player market | Pump-and-dump on rare items, wash trading between alts | Trade graph analysis, velocity and concentration alerts, manual economy review |
| Real-money trading (RMT) | In-game value convertible to real money outside the game | Third-party gold and account markets | Detection of seller/buyer network patterns, enforcement policy, reducing convertibility where design allows |
| Boosting / account sharing for rank | Skilled player or cheat user plays on another account | Ranked integrity damage without any software cheat | Behavioural discontinuity detection (sudden skill-floor jumps), policy enforcement, rank rollback |
| Chargeback abuse | Purchase, consume, then dispute payment | Currency spent before the chargeback lands | Delay tradability of purchased goods, clawback on chargeback, payment-risk scoring |

### Ban and enforcement design patterns

| Pattern | How it works | Why studios use it | Risk / cost |
|---|---|---|---|
| Instant ban | Enforcement at detection time | Immediate relief for affected matches; clear feedback | Gives cheat developers a fast A/B testing oracle: change one thing, test, repeat |
| Delayed ban | Detection recorded; enforcement held for a randomized or fixed delay | Denies the A/B signal; accumulates more users of the same cheat build (Valve documents VAC delays of days to weeks) | Detected cheaters keep playing during the delay; honest players bear the cost unless mitigations apply |
| Ban wave | Many held detections enforced simultaneously | Maximizes market damage to a cheat provider; hides which detection fired; allows pre-wave false-positive review (Riot's September 2024 Vanguard post explains the A/B rationale explicitly) | Concentrated appeal load; press attention; a bad detection poisons the whole wave (Valve's 2010 Modern Warfare 2 incident, roughly 12,000 false VAC bans from a faulty detection, is the standing cautionary case, later reversed) |
| Shadow / limited matchmaking | Suspect accounts are matched with each other or restricted while checks continue | Removes harm to honest players without tipping off the suspect (Activision documents limited matchmaking for RICOCHET) | If discovered, becomes a signal anyway; requires enough suspect population to form matches |
| In-match mitigation | Degrade the cheater's effectiveness live (damage or visibility mitigations studios have publicly described) or cancel the match (VAC Live match cancellation in CS2) | Protects the current match without waiting for a ban decision | Must be tuned so a false trigger does not ruin a legitimate match |
| Ranked rollback | Restore rating/rank points lost to a later-banned cheater | Repairs competitive damage honestly (Riot introduced Ranked Rollback for Valorant) | Requires complete match-to-ban linkage; partial linkage creates new unfairness |
| Account ban | Ban attaches to the account | Simple, appealable, no hardware collateral | Trivially evaded with a new account in free-to-play titles |
| Hardware (HWID) ban | Ban attaches to a multi-identifier hardware fingerprint stored at detection time | Raises evasion cost from a new account to new hardware or a spoofer | Kernel HWID spoofers exist as a commercial class; second-hand and shared hardware collateral; privacy obligations |
| Association ban | New accounts linked to a banned fingerprint, payment identity, or network are flagged faster | Catches repeat offenders who change only one identifier | Linkage errors punish households, cafes, and campuses; needs conservative thresholds |
| Cheat-seller legal action | Lawsuits and takedowns against cheat developers and sellers (Epic and Activision have publicly pursued these, including judgments and settlements) | Attacks supply, not only demand | Slow, jurisdiction-dependent, expensive; complements but never replaces technical controls |

### Platform-specific cheat classes

| Platform | Dominant classes | Trust properties | Assessment focus |
|---|---|---|---|
| PC (Windows) | All memory classes, kernel, BYOVD, hypervisor, DMA | Player has administrator access; OS is modifiable; kernel anti-cheat possible | Full workflow in this skill applies |
| PC (Linux / Proton) | User-mode tampering, modified clients, protocol bots | No Windows kernel driver model; distro kernel variation | Kernel lockdown, Secure Boot, TPM and IOMMU checks as in Epic's Linux model; server validation carries more weight |
| Console (closed platform) | Modified or spoofed input devices, network manipulation, account boosting, exploitation of game bugs rather than memory | Platform holder controls the OS; unsigned code does not run on current-generation retail hardware without an exploit | Input-device policy, server validation, network defences, bug-exploit telemetry; do not assume PC memory classes apply |
| Mobile (Android) | Modified APKs, rooted devices, memory tools on rooted devices, automation frameworks, receipt forgery | Root/jailbreak breaks the platform trust signal; attestation APIs exist but rooted fleets are large | Play Integrity / App Attest style attestation as a signal, server-side receipt validation, behavioural bot detection |
| Mobile (iOS) | Jailbroken devices, sideloaded modified clients, automation via accessibility or external hardware | Stronger default sandbox; jailbreak population smaller but higher-risk | Attestation signals, version enforcement, server validation; receipt validation with the store |
| Cloud / streaming play | Input automation, account sharing, stream information abuse | Game never runs on player hardware, so memory classes largely disappear | Session and input behavioural analysis, account controls; new risk is automation of the stream itself |
| Cross-play (mixed) | Weakest-platform advantage: a PC cheat affects console lobbies | Trust postures differ per platform in the same match | Input-based matchmaking options, per-platform detection reporting, honest disclosure of cross-play risk |

### Assessment metrics that prove a programme works

| Metric | Definition | Why it matters |
|---|---|---|
| Time-to-detection | Matches or hours a confirmed cheat account plays before enforcement or mitigation | Measures real player exposure, not signature counts |
| Cheat prevalence estimate | Confirmed cheaters found in a random sample of replays, extrapolated | The only honest prevalence measure; report volume alone proves nothing |
| Detection precision (reviewed) | Share of reviewed flags confirmed as cheating | Guards against silent false-positive accumulation |
| Appeal overturn rate | Share of appealed bans reversed | Rising overturn rate is an early warning of a bad detection |
| Repeat-offence rate | Share of banned actors returning on new accounts/hardware within a window | Measures whether enforcement raises cost or merely rotates accounts |
| Economy divergence | Unexplained currency/item creation vs expected sources per day | Earliest indicator of a duplication bug |
| Victim repair coverage | Share of matches against later-banned cheaters that received rollback or voiding | Measures whether honest players were made whole |
| Platform exclusion rate | Share of legitimate players blocked by TPM/Secure Boot/IOMMU requirements | Prices the friction of hardware requirements honestly |

## Tooling

> [!TIP]
> Realistic tooling for this work in a Muse environment. All tools below are used through the terminal/shell unless noted. REA is used for binary analysis where the engagement includes a test build of the client or anti-cheat integration surface.

| Task | Tooling | Use |
|---|---|---|
| Workspace and evidence management | Terminal/shell, version control for assessment notes | Keep the authorization record, test matrices, and evidence files organized and timestamped |
| Client binary triage (test build) | REA for binary analysis; shell utilities for hashes and signatures | Identify build version, signing status, shipped debug symbols or endpoints, imported APIs relevant to memory and network behaviour |
| File and build integrity | Shell hashing utilities, vendor-provided build manifests | Compare shipped files against the release manifest; confirm version enforcement inputs |
| Process and module observation (lab) | OS-provided process/module listing tools on the test machine | Confirm what loads into the test client, in what order, and what the anti-cheat reports about it |
| Driver inventory (lab) | OS driver query utilities on the test machine | List loaded drivers, start types, and signing status; compare against blocklist expectations |
| Platform trust checks (lab) | Built-in OS tools: TPM console and PowerShell Get-Tpm, msinfo32 for Secure Boot and VBS state, Confirm-SecureBootUEFI | Verify TPM 2.0, Secure Boot, HVCI/VBS, and IOMMU posture exactly as FACEIT's published FAQ instructs players to check |
| Network capture (test environment) | Packet capture on the test network with test clients only | Confirm transport encryption, observe message timing for lag-compensation tests, validate anti-replay behaviour |
| Protocol testing (test server) | Scripted test clients written for the engagement, run from the terminal | Send malformed, replayed, delayed, and impossible inputs; record server responses in the protocol test matrix |
| Telemetry analysis | Shell plus scripting (Python) over exported telemetry and replay data provided by the studio | Cohort statistics, aim/input distributions, economy reconciliation checks |
| Replay review | The game's own replay/demo tooling provided by the studio | Human verdicts on flagged matches; labelled data for detection tuning |
| Reporting | Document tooling in the workspace | Produce the Evidence -> Finding -> Path report and remediation roadmap |

Tooling rules:

- Never invent a local file path, script name, or tool flag. If a studio tool is needed, refer to it generically ("the game's replay tooling") until the studio provides its real name.
- Lab tooling runs on test machines and test builds only. Do not run analysis tooling against a production anti-cheat session.
- Some legitimate analysis tools ship drivers that anti-cheats block as vulnerable or cheat-adjacent. Expect blocks on test machines, record them as findings about blocklist behaviour, and do not treat a block as a defect by default.
- Capture tool versions and hashes in the evidence record so results are reproducible.

## Evidence & reporting

Use the Evidence -> Finding -> Path structure for every reported issue. No finding without evidence; no evidence without context.

### Structure

| Element | Contents |
|---|---|
| Evidence | Raw, timestamped artefacts: architecture excerpts, configuration state, test matrix rows with inputs and observed server responses, telemetry extracts, replay identifiers, screenshots or captures from the test environment. Each item states build, environment, account type (test), and date. |
| Finding | What the evidence proves, stated as a security property failure or a detection gap: which trust assumption is violated, which attacker tier can exploit it, what the impact is (competitive, economy, account, tournament), and how confident the assessment is. Distinguish proven findings from suspected gaps that need more data. |
| Path | The remediation path: design fix, detection addition, vendor/integration change, or policy fix; the owner (gameplay engineering, backend, anti-cheat vendor, live operations); the effort class; and the re-test that will prove the fix. |

### Finding severity guide

| Severity | Definition | Examples |
|---|---|---|
| Critical | Server trusts a client assertion that directly creates competitive or economy value | Client-asserted currency; client-asserted hit outcomes; replayable purchase flow |
| High | A documented cheat class has no effective control at any layer | No visibility culling plus no behavioural detection for ESP/aim; IOMMU absent where DMA cheating is proven in the population |
| Medium | A control exists but is single-layer, outdated, or unmeasured | User-mode-only client checks on a competitive PC title; signature-only detection with no telemetry; ban policy with no appeals path |
| Low | Hardening or process gap with indirect impact | Missing reconciliation alerting; undocumented delayed-ban rationale; incomplete telemetry retention for investigations |

### Report contents checklist

- Authorization record (target, scope, permission) reproduced at the front.
- Threat model and attacker tiers.
- Architecture summary with trust boundaries and the client-asserted value inventory.
- Findings in Evidence -> Finding -> Path form, ordered by severity.
- Memory-class, protocol, and economy test matrices as appendices with raw observed behaviour.
- Detection pipeline assessment including false-positive handling and appeals.
- Enforcement design assessment including ban timing rationale and collateral analysis.
- Remediation roadmap sequenced by attacker cost imposed per engineering cost, with re-test criteria per item.
- Explicit list of what was not tested and why (out of scope, no test environment, vendor restriction).
- Data disposal confirmation for dumps, captures, and telemetry extracts.

### Reporting discipline

- Report detection gaps as gaps in a named layer, not as instructions to exploit them. A finding says "the server accepts X without validating Y, proven by test Z on the test server"; it does not include a working exploit for the live game.
- Separate measured facts (test results, telemetry counts) from estimates (population cheating rates) and label estimates as estimates with their source.
- Never present a vendor's marketing catch-rate as a measured result. No major vendor publishes comparable catch rates; state that plainly when a studio asks for a vendor ranking.
- Preserve the distinction between the historical public record (for example VACnet's 2018 GDC architecture) and a vendor's current undisclosed system. Do not describe the historical design as the current one.

## Defence notes

Design guidance for studios building or buying anti-cheat. Ordered by leverage: the earliest items impose the most attacker cost for the least ongoing pain.

### Server authority first

- The server owns consequential state: position outcomes, hit outcomes, inventory, currency, cooldowns, and match results. Clients send intent ("move forward", "fire at this angle at this time"); the server computes outcomes.
- Validate every client message for schema, range, state preconditions, ownership, timing, and rate. Reject impossible values; log rejections as detection telemetry, not just as errors.
- Movement: simulate from inputs on the server or verify claimed movement against a physical budget (speed, acceleration, elapsed server time). Correct violations and record repeat violators.
- Hit validation: at fire time, check weapon state, fire rate, ammunition, range, and line of sight against server state, with lag compensation bounded to a documented rewind window.
- Design rule with no exceptions: if a value would matter if forged, the server must not accept it from the client.

### Data minimisation

- Replicate only what each client needs: area-of-interest and visibility/hearing-based culling so hidden opponents' precise positions are not in client memory to be read. This is the only control that removes wallhack data rather than trying to detect its use.
- Delay or coarsen data the client does not need at full precision yet (for example exact positions of distant or occluded entities).
- Spectator and replay data follow the same rule, with delays for live competitive broadcasts.
- Audit replication after every major content update; new features routinely reintroduce over-replication.

### Client and platform hardening (defence in depth, never the only layer)

- Choose anti-cheat privilege level honestly for the genre: a competitive PC FPS with a commercial cheat market needs kernel-level protection or an equivalent platform posture; a co-operative or casual title may be well served by user-mode plus strong server validation. Do not buy kernel risk you do not need, and do not pretend user mode suffices where it demonstrably does not.
- Prefer demand-start vs boot-start as a documented trade-off: boot-start closes the load-first race and enables boot attestation, at the cost of always-on presence and higher player friction. Record the decision and its rationale.
- Require platform trust signals proportionate to stakes: Secure Boot and TPM 2.0 for ranked/tournament play, HVCI/VBS and IOMMU where DMA cheating is a proven population problem. Provide clear player-facing remediation steps, as FACEIT's FAQ does, and expect a support cost.
- Keep the vulnerable-driver blocklist current and enforce HVCI where possible; BYOVD is the standard bridge from user mode to kernel for cheat loaders.
- Sign everything, verify update channels, and treat the anti-cheat's own update path as a high-value target.
- Fail closed for competitive sessions (no protected session, no ranked match) and fail gracefully for the player (clear error, no ban for merely failing a platform check, as Epic states for its Linux checks).

### Behavioural detection done responsibly

- Build cohorts by rank, input device, platform, region, and patch version. Global baselines flag high-skill and minority-input players disproportionately.
- Combine signals: no single statistic (headshot rate, reaction time) bans anyone. Require convergent evidence across aim, information use, and longitudinal consistency.
- Use ML to prioritize and, at high confidence with human-validated training data, to enforce, following the VACnet pattern of model output feeding a review process whose verdicts retrain the model.
- Plan for domain shift: every major patch, new weapon, new engine, or new game invalidates part of the training distribution. Budget relabelling (a review programme) as a permanent operating cost, as Valve's CS2 labelling rebuild demonstrates.
- Measure and publish internally: detection precision on reviewed samples, appeal overturn rate, time-to-detection in matches, and estimated cheat prevalence from random replay audits. A detection system without an overturn metric is unaccountable.
- Account for adversarial humanization: modern aimbots add jitter, delay, and smoothing. Longitudinal and information-use signals (aiming at occluded targets, impossible game-sense) degrade more slowly than raw aim statistics.

### Economy defence

- The server is the ledger. All balances and item ownership change only inside server transactions.
- Every economy operation is atomic and idempotent, enforced by database constraints, not only by application checks.
- Store receipts are verified server-side and consumed once.
- Run scheduled reconciliation of currency and item sources vs sinks; alert on divergence the same day, not at the next content patch. The Mabinogi cases show duplication bugs create economy-destroying volume within hours.
- Design sinks and trade friction with abuse in mind: velocity limits, tradability delays on purchased goods, and review thresholds for outlier transfers.
- Keep a rollback plan before you need it: item provenance (unique IDs, creation and transfer history) is what makes surgical removal of duplicated assets possible instead of a full economy wipe.

### Enforcement and community trust

- Document the ban-timing policy and its reason. Delayed bans and waves are defensible (denying developers an A/B oracle) only if mitigations protect players in the interim: limited matchmaking, in-match mitigation, and ranked rollback.
- Make the penalty ladder proportionate and legible: not every offence is a permanent hardware ban, and first-offence automation abuse is not the same as selling cheats.
- Hardware bans are a scarce weapon: reserve them for repeat or commercial-scale offenders, because spoofers blunt them against the worst actors while collateral falls on second-hand buyers and shared machines.
- Build appeals before the first wave, staff them independently of the detection team, and restore fully on overturn (account, rank, items, tournament standing) with an apology path for false positives.
- Communicate enforcement in aggregate (wave sizes, cheat classes addressed, rollback applied) without revealing detection specifics. Players judge fairness by visible outcomes, not by architecture claims.
- Pursue cheat sellers through platform reports, payment processors, and legal action where the studio has appetite; supply-side pressure is the only control that raises costs for developers rather than users.

### Privacy, stability, and platform risk governance

- Kernel drivers can crash systems and conflict with legitimate software (hardware monitors and RGB tools shipping vulnerable drivers are the classic collision). Maintain a compatibility test matrix, a rapid update path, and a public known-issues channel.
- Collect the minimum telemetry the detection design actually uses, disclose categories honestly, retain on a schedule, and never collect content (files, browsing, communications) unrelated to game integrity. The academic rootkit-likeness debate is fuelled by opacity; documented restraint is a competitive asset.
- Vulnerability response for the anti-cheat itself: a privileged driver is attack surface for the player's whole machine. Budget for external review, a disclosure channel, and emergency revocation.
- Platform coverage honesty: kernel anti-cheat is a Windows story. Linux (Proton), macOS, and console each need their own posture (for example Epic's Linux model leans on kernel lockdown, Secure Boot, TPM, and IOMMU checks without a vendor kernel module). Do not claim uniform protection across platforms you have not built it for.

### Cross-source synthesis (defender's combined posture)

The sources agree on the layers but each emphasizes a different one. Synthesized, the defensible modern posture for a competitive title is:

| Layer | Contribution no other layer provides |
|---|---|
| Server authority + data minimisation | Removes entire cheat classes by removing the trusted assertion or the readable data |
| Kernel client protection + platform attestation | Raises the cost of memory access and proves boot state; handles external/internal/kernel classes |
| IOMMU + TPM/Secure Boot requirements | Addresses the DMA class structurally instead of by signature |
| Behavioural + ML detection | Addresses rule-compliant cheating (aimbots, humanized automation) that no validation can reject |
| Delayed enforcement + mitigations + rollback | Converts detections into lasting market damage to cheat providers while protecting honest players during the delay |
| Economy transactional integrity + reconciliation | Addresses abuse classes that are application bugs, not cheats, and that anti-cheat products do not fix |

No row is optional for a high-stakes competitive title, and no row substitutes for another. That non-substitutability is the central synthesis of the practitioner, vendor, and academic sources surveyed for this skill.

## Common mistakes

| Mistake | Why it fails | Correct approach |
|---|---|---|
| Trusting the client "temporarily" for one feature | That feature becomes the cheat surface; temporary trust is never removed once players depend on it | Server owns the value from the first implementation |
| Shipping secrets or debug commands in the client | Anything shipped is extracted; "hidden" endpoints are found within days of release | No secrets in clients; strip debug paths from release builds; audit the shipped binary |
| Sending all entity data and relying on anti-cheat to hide misuse | The data is already on the attacker's machine; reading it leaves little trace | Visibility culling server-side; treat replication as a security decision |
| User-mode-only anti-cheat for a competitive PC FPS | Kernel and DMA cheats are invisible to it; this assumption is outdated for the genre | Kernel protection plus server validation, or change the game's competitive claims |
| Kernel anti-cheat as the only investment | It cannot fix client-asserted state, economy bugs, or rule-compliant aimbots | Fund server authority and behavioural detection first; kernel is one layer |
| Signature-only detection | Private and frequently updated cheats never match signatures | Add heuristics, integrity, telemetry, and behavioural layers; measure time-to-detection |
| Banning instantly on every detection | Hands cheat developers a free A/B testing oracle and shortens detection lifespan | Deliberate delay/wave policy with interim mitigations (Riot's published rationale) |
| Banning on a single statistic | High-skill outliers, aim assist, and patch changes produce the same numbers | Convergent multi-signal evidence, cohort baselines, human review for permanent bans |
| ML model as sole ban authority | Domain shift and adversarial adaptation silently degrade it; overturns become indefensible | Model prioritizes review; labelled verdicts retrain; monitor precision and overturn rate |
| Hardware bans as the default penalty | Spoofers blunt them for serious offenders; collateral hits second-hand and shared machines | Reserve for repeat/commercial offenders; proportionate ladder; working appeals |
| No appeals process | The first false-positive wave (every large system eventually has one) becomes a trust crisis | Appeals staffed before launch, independent review, full restoration on overturn |
| Economy checks in application code only | Concurrent requests bypass sequential checks | Database-level atomicity, idempotency keys, and unique constraints |
| No reconciliation until players report inflation | Duplication runs for days; provenance needed for cleanup was never recorded | Scheduled source/sink reconciliation with alerting; item provenance from day one |
| Ignoring DMA because "our game is too small" | DMA tooling is commercial and game-agnostic; size delays, but does not prevent, targeting | At minimum: behavioural detection and a documented IOMMU roadmap for competitive modes |
| Treating Linux/console/mobile as covered by the Windows design | Each platform has a different trust model and different available controls | Per-platform posture, honestly documented |
| Collecting maximal telemetry "just in case" | Privacy harm, legal exposure, and rootkit-framing criticism, with no detection benefit | Collect what the detection design uses; disclose it; retain on a schedule |
| Announcing detection specifics to look strong | Every disclosed check is a bypass specification for cheat developers | Communicate outcomes and enforcement aggregates, not detection mechanics |
| Testing anti-cheat only against public cheats | Public cheats are the weakest tier; private and hardware classes define the real risk | Test by class (external, internal, kernel, DMA, behavioural) using lab simulations per class |
| Letting the anti-cheat fail open silently | A disabled or crashed anti-cheat becomes free cheating time | Protected-session heartbeat; no heartbeat, no competitive match; log the gap |

## Deep dive: server validation budgets, stated as arithmetic

"Validate movement on the server" is a slogan until it is a budget.
Every consequential claim a client makes should reduce to an
inequality the server can check from its own clock and its own state:

| Claim | Server-side budget | Inputs the server must own |
|---|---|---|
| Position after elapsed time | distance ≤ max speed × elapsed server time + bounded tolerance | Last authoritative position, server timestamps, movement-mode speed caps (walk, sprint, vehicle, knockback) |
| Acceleration and turning | velocity change ≤ max acceleration × elapsed time; turn rate within input-device plausibility | Previous velocity vector, tick rate, physics constants versioned with the build |
| Fire events | shots in window ≤ weapon fire rate × window; reload and swap times enforced | Weapon state machine, ammunition ledger, server receipt times |
| Hit registration | target within range, line of sight at the rewound tick, angle between view direction and hit point within weapon spread | Rewound positions, occlusion geometry, lag-compensation window cap |
| Ability and item use | cooldown expiry, resource balance, and ownership checked at use time | Cooldown ledger, inventory ledger, match phase |
| Economy mutation | balance never negative; creation equals documented sources; destruction equals documented sinks | Transactional ledger, idempotency keys, reconciliation totals |
| Reward claim | one consumption per entitlement or transaction identifier | Claim registry with unique constraint, not application-level check-then-act |

Tolerance is where budgets go to die. A movement tolerance sized for
the worst legitimate connection also sizes the cheat's headroom, so
record the tolerance, the population it was tuned for, and the
telemetry that would show it being consumed systematically: the
fraction of ticks at the tolerance ceiling, per account, is itself a
detection signal. Corrections should be logged, not silent: a server
that rubber-bands a client a thousand times a match without counting
has thrown away its cheapest cheat telemetry.

> [!NOTE]
> Budgets fail open when the server trusts client timestamps. Elapsed
> time in every inequality above is server receipt time minus server
> receipt time. A client-supplied timestamp is a claim, not a clock.

### Replication and visibility: the wallhack data diet

A wallhack cannot draw what the client never received. Audit
replication as a data-minimisation problem with three questions per
entity type: does this client need the entity now, how precise must
the data be, and how stale may it be before gameplay suffers?

| Data | Full replication risk | Minimised form |
|---|---|---|
| Enemy position through walls | ESP and radar read it directly | Send only entities within visibility or audible range; delay or quantise beyond it |
| Health, armour, loadout of unseen enemies | Target selection optimised by cheat logic | Replicate on damage events and visibility, not continuously |
| Loot and resource locations | Automated farming routes to exact spawns | Interest-managed replication by distance and line of sight |
| Spectator and replay feeds | Stream-sniping and delayed-information abuse | Broadcast delay, restricted spectator data, delayed public APIs |
| Matchmaking and lobby data | Queue manipulation, opponent profiling | Reveal only what the lobby UI legitimately shows |

Measure the diet, do not assert it: on the test server, join as a
test client, capture replication traffic while stationary, and list
which entities arrive before any line of sight exists. That list is
the wallhack's maximum possible picture, and it belongs in the report
verbatim.

## Deep dive: telemetry schema and detection evaluation

Behavioural detection stands or falls on schema decisions made before
any model exists. Minimum viable schema per consequential action:

| Field group | Examples | Why it must be server-recorded |
|---|---|---|
| Identity and context | account, match, tick, map, mode, patch/build version | Cohort baselines break silently across patches without version fields |
| Input facts | view angles per tick around actions, input device class, fire/ability events | Aim statistics need the sequence, not a summary the client computed |
| Server state at action | positions of actor and target, visibility, range, weapon, cooldown state | Separates impossible actions from merely skilled ones |
| Outcome | hit/miss, damage applied, economy delta, correction applied | Labels and impact measurement |
| Integrity context | anti-cheat heartbeat state, platform trust signals, session age | Lets analysts separate integrity failures from behaviour outliers |

Evaluate detectors the way production will experience them:

1. **Base rate first.** In a population where cheating is rare, even
   a detector with high sensitivity and specificity produces mostly
   false alarms. Report precision at the operating threshold on a
   representative population, not accuracy on a balanced test set.
2. **Cohort, not global.** Compare within rank, input device,
   platform, region, and patch cohorts. A global baseline flags
   high-skill and accessibility-device players first.
3. **Latency budget.** State how many matches of evidence a decision
   needs and what mitigations protect honest players meanwhile
   (limited matchmaking, in-match cancellation, rollback).
4. **Label provenance.** Human-review verdicts, confirmed cheat-tool
   detections, and appeal outcomes are different label qualities.
   Training on enforcement outcomes alone teaches the model to repeat
   past enforcement, including its mistakes.
5. **Drift monitoring.** New maps, weapons, movement tech, and aim
   assist changes shift distributions. Valve's CS2 relabelling effort
   after VACnet's CS:GO era is the public proof that a model without
   a retraining pipeline has an expiry date.
6. **Adversarial margin.** Humanized cheats optimise against the
   detector's visible behaviour. Keep some signals and thresholds
   unpublished, rotate review sampling, and measure how much
   performance a cheat must surrender to stay under the line: that
   surrendered performance is a defensive win worth reporting.

> **The metric that matters:** not detections per day, but the
> expected profitable lifetime of a cheat subscription: matches played
> before enforcement, multiplied by value extracted per match, minus
> account and hardware replacement cost. Every layer in this skill
> exists to shrink that number.

## Deep dive: kernel anti-cheat governance

A kernel driver is the most privileged third-party code on the
player's machine. Assessing the cheat protection without assessing
the protector is half an engagement.

| Governance question | Evidence to request or observe |
|---|---|
| Signing and attestation | Driver signed under current Microsoft attestation requirements; signing certificate custody described |
| Load timing and lifetime | Boot-start vs demand-start vs session-scoped, stated plainly to players; driver unloads or persists as documented |
| Update channel | Driver updates signed, staged, and rollback-capable; a bad update cannot brick the fleet silently |
| Vulnerability response | Public disclosure channel, patch cadence for driver flaws, blocklist participation for its own old versions |
| Data collection | Exactly which identifiers and telemetry leave the machine, retention period, and player-facing disclosure that matches reality |
| Uninstall cleanliness | Driver, service, and callbacks removed on uninstall; leftover kernel components after removal are a finding |
| Compatibility process | HVCI, Secure Boot, TPM, and IOMMU requirements tested against the actual player hardware population, with failure messaging players can act on |
| Failure behaviour | Fail-closed for competitive integrity vs fail-open for availability, chosen deliberately per mode, never by accident |

The BYOVD lesson generalises: any signed driver with an over-exposed
interface is a future kernel-access primitive, including the
anti-cheat's own older versions. Microsoft's vulnerable driver
blocklist exists because legitimately signed drivers kept becoming
the attack path; an anti-cheat vendor that does not blocklist its own
superseded drivers is leaving its own BYOVD behind.

## Deep dive: DMA and hardware-cheat assessment checklist

For a studio that suspects hardware cheating, assess in this order;
each step is cheaper than the next and the early steps often explain
the reports without any hardware conclusion.

1. **Behavioural triage.** Are the reported accounts statistically
   anomalous (pre-aim at occluded targets, tracking through
   occlusion, reaction distributions), or merely strong? Hardware
   conclusions from anecdote waste the whole investigation.
2. **Replication audit.** Confirm the wallhack data diet above; a
   DMA card reading a client that receives every entity is a
   replication failure wearing a hardware costume.
3. **Platform posture.** What fraction of the competitive population
   runs Secure Boot, TPM 2.0, HVCI, and IOMMU enabled? FACEIT and
   Riot publish IOMMU requirements precisely because posture, not
   signature matching, is the structural DMA control.
4. **Device enumeration reality.** PCIe configuration-space checks
   catch naive FPGA cards (stock vendor IDs are widely blocklisted)
   and miss well-emulated ones. Report enumeration as a filter, not
   a proof of absence.
5. **Tournament controls.** For high-stakes play: provided hardware,
   IOMMU enforced, port and device inspection, and delayed spectator
   data. Online ladder controls and LAN controls are different
   budgets; do not let one masquerade as the other.
6. **Enforcement honesty.** Hardware bans against DMA users attach to
   identifiers the cheat setup can rotate. Measure repeat-offence
   rates rather than announcing ban counts.

## Deep dive: economy integrity invariants

Write the invariants down and test each one on the test environment
with concurrent test clients, because economy bugs live in races:

| Invariant | Test |
|---|---|
| Conservation: total currency change equals sources minus sinks per period | Reconciliation job output reviewed; divergence alert fires on an injected test discrepancy |
| Atomicity: trade either completes both sides or neither | Kill a test client mid-trade; disconnect during craft, purchase, and mail claim |
| Idempotency: replaying a claim grants once | Resend captured claim, purchase, and reward requests verbatim and with altered identifiers |
| Uniqueness: one item instance exists once | Duplicate-claim races from two sessions of the same test account |
| Price authority: server config sets prices | Tamper client-side price, quantity, and currency-type fields in purchase requests |
| Receipt single-use: store transaction consumed once | Replay a test-store receipt across accounts and across reinstalls |
| Velocity bounds: earning and trading rates are capped | Scripted legitimate-rate play compared against cap thresholds and alert behaviour |

## Worked walkthrough: one title, end to end

A compact example of how the phases compose. The title is fictional;
the structure is the deliverable shape.

| Stage | Observation on the test environment | Verdict |
|---|---|---|
| Architecture | Dedicated authoritative server; movement simulated from inputs; enemy replication is area-of-interest but includes through-wall positions inside the radius | Movement sound; replication diet too generous |
| Client trust | Build ships a debug console command disabled by a client flag; server accepts the command's effect message from any client | Client-asserted control; server must gate the message by role |
| Memory surface | Kernel anti-cheat with handle stripping; no IOMMU requirement for ranked | External/internal classes controlled; DMA residual risk stated, not hidden |
| Input automation | View-angle telemetry recorded per shot; no cohort baselining; review queue unlabelled | Detection data exists; evaluation pipeline does not |
| Network | Authenticated encrypted transport; lag-compensation rewind capped and logged; correction counts not alerted | Sound, with a telemetry gap |
| Economy | Trades transactional; reward claims check-then-act without unique constraint | Race-condition duplication risk proven with parallel test claims |
| Enforcement | Delayed bans with wave enforcement; appeals reviewed by detection team; no rank rollback | A/B-oracle protection good; appeal independence and victim repair missing |


The movement row was verified with the budget arithmetic from the
deep dive, reduced to a checker the studio can run against recorded
test inputs. Save as `game_budget.py`:

```python
#!/usr/bin/env python3
"""Server movement-budget checker on synthetic test inputs."""
import math
MAX_SPEED = 7.0      # metres per second, sprint cap for the lab build
TOLERANCE = 0.5      # metres, tuned for tick jitter; record it, do not hide it
def verdict(prev, claimed, elapsed_s):
    dist = math.dist(prev, claimed)
    budget = MAX_SPEED * elapsed_s + TOLERANCE
    return dist, budget, dist <= budget
cases = [("legit sprint", (0,0,0), (6.8,0,0), 1.0),
         ("teleport claim", (0,0,0), (60,0,0), 1.0),
         ("lag burst, honest", (0,0,0), (13.5,0,0), 2.0)]
for name, prev, claimed, dt in cases:
    dist, budget, ok = verdict(prev, claimed, dt)
    print(f"{name}: distance={dist:.1f} budget={budget:.1f} accept={ok}")
```

```bash
python3 game_budget.py
```

Verified output: the legitimate sprint and the honest lag burst are
accepted inside budget; the sixty-metre teleport claim is rejected
against a 7.5-metre budget. The tolerance is a named constant in the
code, not a hidden fudge factor, so the report can state exactly how
much headroom the cheat population is given and telemetry can count
how often real accounts consume it.

Roadmap order follows attacker cost per engineering cost: gate the
debug message server-side and add the claim uniqueness constraint
(days), tighten replication and alert on correction counts (weeks),
build cohort baselining and independent appeals (a quarter), then
decide the IOMMU requirement with population posture data in hand.

## Deep dive: appeals, evidence standards, and victim repair

Enforcement quality is measured at the appeal desk, not the ban
announcement. Design the evidence package before the first wave:

| Element | Standard |
|---|---|
| Detection record | Which signal fired, its version, threshold, and the account's measured values, retained for the appeal window |
| Independent review | Reviewer was not the detection author and does not report to the team measured on ban counts |
| Player communication | Category of violation and appeal route stated; detection specifics withheld where disclosure would train evasion |
| Restoration on overturn | Account, rank, items, currency, and tournament results restored as a defined bundle, not negotiated case by case |
| Victim repair | Ranked rollback or equivalent for players who lost to a later-banned account, with match-to-ban linkage completeness stated |
| Wave pre-flight | False-positive sampling of the wave population before enforcement; a bad detection found in sampling stops the wave |
| Post-wave audit | Appeal overturn rate per detection, published internally; a detection with a rising overturn rate is suspended pending review |

Valve's reversed 2010 false-ban incident and every studio's quieter
equivalents teach the same lesson: the cost of a bad wave is paid in
trust for years, while the cost of a delayed wave is paid in matches
for days. When the two conflict, sample more and ship the wave later.

## Deep dive: mobile, console, and cross-play trust

| Platform | Trust properties | Assessment focus |
|---|---|---|
| Console | Closed OS, platform attestation, no user kernel access | Server validation still primary; input-device abuse (modified controllers, keyboard/mouse adapters in controller pools) and account/economy abuse dominate |
| Mobile | App attestation services exist (Play Integrity, App Attest class), but rooted/jailbroken devices and emulators persist | Receipt verification server-side, attestation verdict handling that degrades gracefully, emulator and modified-client behavioural signals |
| Cross-play pools | PC cheat population can reach console lobbies; input method becomes a fairness boundary | Pool separation policy, input-device detection honesty, per-pool enforcement statistics reported separately |
| Cloud-streamed play | Client is a video stream; memory cheats have nothing to read | Input automation and account abuse remain; latency tolerance must not reopen movement budgets |

Attestation verdicts are signals, not verdicts: a failed integrity
check on a legitimate device with an unlocked bootloader, a custom
ROM, or an accessibility tool installed is a support case before it
is a ban case. Route attestation failures to limited matchmaking and
review, and reserve permanent enforcement for corroborated behaviour.

## Assessment deliverable checklist

The report for a game-security assessment is complete when it
contains, at minimum:

- Threat model with attacker tiers, motives, and the profitable
  lifetime estimate the programme is trying to shrink.
- Architecture diagram marking every client-asserted value and its
  server check, or its absence.
- Replication inventory: what an idle test client receives before
  line of sight exists.
- Memory-class risk table with control and residual risk per class,
  including DMA and hypervisor rows with reasons, never blanks.
- Validation-budget table with tolerances and the telemetry that
  shows tolerance consumption.
- Telemetry schema inventory and detector evaluation at production
  base rates, with cohort definitions and drift monitoring.
- Economy invariant results, including concurrency and replay tests.
- Enforcement matrix: confidence to penalty to timing to appeal
  path, with wave pre-flight and victim-repair design.
- Kernel-component governance review where a driver ships: signing,
  lifetime, update, data collection, uninstall, failure behaviour.
- Roadmap sequenced by attacker cost imposed per engineering cost,
  with retest criteria per finding.

> [!TIP]
> If the roadmap's first item is a new client-side check while a
> client-asserted value still reaches the server unchecked, the
> sequencing is wrong. Server authority and data minimisation first,
> detection second, client hardening third: that order is the whole
> discipline in one line.

## Self-check

Complete before delivering any assessment or design review under this skill.

- [ ] Authorization record complete: target, scope, and permission recorded before any active step.
- [ ] Threat model names attacker goals and tiers, not just cheat names.
- [ ] Every client-asserted value in the design is inventoried and marked untrusted.
- [ ] Replication audit done: the client receives only the data it needs, or the excess is a recorded finding.
- [ ] Memory classes all assessed: external, internal, kernel, BYOVD, hypervisor, DMA, each with control and residual risk.
- [ ] Load-order question answered: what can be resident before the anti-cheat starts, and does the design care?
- [ ] Platform posture recorded: Secure Boot, TPM, HVCI/VBS, IOMMU state and requirements, per platform.
- [ ] Aim/input assessment uses server telemetry and cohorts; no single-statistic ban logic endorsed.
- [ ] Protocol matrix tested on a test server: malformed, replayed, delayed, and impossible inputs, with observed responses.
- [ ] Lag compensation has a documented maximum rewind and input-gap handling.
- [ ] Economy operations checked for atomicity and idempotency at the database level.
- [ ] Receipt validation is server-side and one-time per transaction identifier.
- [ ] Reconciliation exists, is scheduled, and alerts on divergence.
- [ ] Detection pipeline diagrammed from telemetry to enforcement, with a named decision-maker at automated steps.
- [ ] ML detection, if any, has labelled training provenance, a review loop, and an overturn metric.
- [ ] Ban timing policy documented with its rationale and its interim player protections.
- [ ] Penalty ladder is proportionate; hardware bans are reserved, with collateral analysed.
- [ ] Appeals exist, are independent, and restore fully on overturn.
- [ ] Privacy review flagged: telemetry minimised, disclosed, and retained on a schedule.
- [ ] Findings are written as Evidence -> Finding -> Path, with severity and re-test criteria.
- [ ] Untested areas are listed explicitly with reasons.
- [ ] Test data, dumps, and captures disposed of per the data-handling record.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Credibility ranking applied: first-party vendor and platform documentation and named-engineer conference talks first; peer-reviewed and established security-research publications second; respected practitioner and university material third; community and cheat-market sources used only as evidence that a class exists and is commercially active, never as authority for defensive claims. Contradictions were resolved in favour of first-party and peer-reviewed sources, and historical designs are labelled historical.

First-party and platform sources:

- Riot Games, Vanguard and Valorant anti-cheat posts, including the September 2024 Vanguard x Valorant post (delayed-ban and A/B testing rationale, Ranked Rollback) and February 2025 anti-cheat updates; Vanguard component descriptions (user-mode client, vgk.sys kernel driver, backend) and vulnerable-driver blocking statements by Riot anti-cheat staff.
- Riot Games support documentation: Vanguard requirements including TPM 2.0 and Secure Boot on Windows 11, and Vanguard on-demand changes.
- Epic Games / Easy Anti-Cheat public material via Epic Online Services documentation: EAC components, protected-session server interface, and the statement that EAC flags while publishers issue bans; Epic's February 2026 Fortnite tournament requirements adding IOMMU alongside Secure Boot and TPM.
- Valve, Steamworks documentation: dedicated server authority guidance and VAC documentation (delayed enforcement; account and phone-number scope of VAC bans).
- Valve, John McDonald, GDC 2018, "Robocalypse Now: Using Deep Learning to Combat Cheating in Counter-Strike: Global Offensive" (VACnet architecture, shot-window aim telemetry, Overwatch-labelled training data, reported conviction-rate change).
- Valve announcements on VAC Live and CS2 match cancellation, Dota 2 ban-wave and honeypot posts (February 2024 and the 2023 wave), and the CS2 VACnet labelling portal reporting (2026) evidencing retraining after domain shift.
- FACEIT support, Windows Security Requirements FAQ: TPM 2.0, Secure Boot, measured boot and attestation, IOMMU described as a firewall for RAM, VBS relationship, phased IOMMU rollout and DMA ban figures.
- Activision, RICOCHET anti-cheat reports: kernel driver scope (runs only during play), server analytics, limited matchmaking mitigation, and ban-wave reporting.
- BattlEye public FAQ and component descriptions (BEService, BEDaisy.sys, BEClient) as summarized in vendor and game-integration material.
- Microsoft documentation and blocklist: vulnerable driver blocklist, Driver Signature Enforcement, Kernel Patch Protection (PatchGuard), HVCI / Memory Integrity, Virtualization-Based Security, TPM measured boot and PCR attestation concepts.

Peer-reviewed and established research:

- Dorner et al., ARES 2024, "If It Looks Like a Rootkit and Deceives Like a Rootkit" (rootkit-likeness scoring of FACEIT AC and Vanguard, with BattlEye and EAC comparisons; extended in the 2025 Viescinski, Heinrich, Fulber-Garcia and Maziero study of BattlEye, FACEIT and Vanguard privacy behaviour).
- Pinto et al., Machine Learning journal, 2021, "Deep learning and multivariate time series for cheat detection in video games" (CNN classification of aimbot and triggerbot behaviour from HCI time series).
- Bethea, Cochran and Reiter, NDSS 2010, "Server-side Verification of Client Behavior in Online Games" (symbolic-execution approach to verifying client messages against sanctioned client behaviour).
- ESET Research, January 2022, "Bring Your Own Vulnerable Driver" research (BYOVD classes: MSR access failures, physical and virtual memory mapping exposure; use by cheat developers, APT groups, and ransomware; MITRE ATT&CK T1068 framing).
- Kernullist, PCIe DMA defensive research (PCILeech-style FPGA cards, configuration-space fingerprinting, IOMMU/ACS/ATS analysis, layered hardware attestation), as republished with defensive commentary.

Practitioner and educational sources:

- Gabriel Gambetta, "Fast-Paced Multiplayer" client-server architecture series (server authority, client prediction, lag compensation principles).
- Federico Calo, "Anti-Cheat Design: Server Authority and Behavior Analysis" (prevention vs flagging vs sanction layering, per-cheat server-preventability analysis).
- University of Illinois SIGPWNY, Game Hacking II meeting material, 2026 (privilege-ring ladder across VAC, EAC, BattlEye, Vanguard; kernel callback set including ObRegisterCallbacks handle stripping).
- NHI Management Group, Game Security and Anti-Cheat Guide (threat model separating competitive cheating from economy abuse; transactional integrity controls aligned to OWASP ASVS).
- Nexon case reporting via industry coverage of the Mabinogi duplication incidents (2014 and January 2025) and Nexon GameScale bot/cheat detection descriptions.

Community and market sources (existence evidence only):

- Public reverse-engineering write-ups of EAC and Vanguard components (kernel callbacks, guarded regions, obfuscation) used to corroborate component behaviour where vendors do not publish internals, and labelled as observed rather than official where they appear in this skill.
- Cheat-market and forum material on DMA firmware, HWID spoofers, and ban waves used only to confirm that those classes are commercially active and to understand the identifiers and device properties defenders publicly enumerate; no defensive claim in this skill rests solely on such a source.

Outdated material explicitly excluded or flagged:

- User-mode-only anti-cheat designs presented as sufficient for competitive PC FPS titles: superseded by the kernel, BYOVD, hypervisor, and DMA progression documented above.
- VACnet's 2018 performance figures presented as current CS2 performance: the architecture is the public reference, but Valve's own CS2 relabelling effort proves the original training distribution no longer applies.
- Pre-IOMMU DMA guidance that treats configuration-space signatures as a complete DMA defence: superseded by 1:1 device emulation firmware and by the vendor shift to IOMMU enforcement in 2025-2026.


Verified entry points for the first-party sources named above
(added so every load-bearing claim can be traced to its publisher):

- Valve — Anti-cheat and Game Bans, Steamworks Documentation.
  Authoritative-server guidance, VAC, and game-ban scope.
  https://partner.steamgames.com/doc/features/anticheat
- Microsoft Learn — Microsoft recommended driver block rules. The
  vulnerable driver blocklist, its HVCI relationship, and its stated
  limits. https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/design/microsoft-recommended-driver-block-rules
- MITRE ATT&CK — Exploitation for Privilege Escalation (T1068). The
  technique framing used for BYOVD-assisted kernel access.
  https://attack.mitre.org/techniques/T1068/
- OWASP — Web Security Testing Guide. Methodology cross-reference for
  the server-endpoint and economy-operation audits.
  https://owasp.org/www-project-web-security-testing-guide/


Verified entry points for the primary sources named above
(added so every load-bearing claim can be traced to its publisher):

- Epic Games — Easy Anti-Cheat: Anti-Cheat Services for Online Games. First-party service description as part of Epic Online Services. https://www.easyanticheat.net/
- Microsoft Learn — Trusted Platform Module (TPM) overview. TPM 2.0 boot-integrity measurement and attestation behind platform gates. https://learn.microsoft.com/en-us/windows/security/hardware-security/tpm/trusted-platform-module-overview
- MITRE ATT&CK — Process Injection (T1055). Technique framing for cheat injection into game processes. https://attack.mitre.org/techniques/T1055/
- Microsoft Learn — Kernel direct memory access (DMA) protection. IOMMU-backed DMA defence requirements and status checks. https://learn.microsoft.com/en-us/windows/security/hardware-security/kernel-dma-protection-for-thunderbolt
- Microsoft Learn — Enable memory integrity. Hypervisor-protected code integrity behaviour. https://learn.microsoft.com/en-us/windows/security/hardware-security/enable-virtualization-based-protection-of-code-integrity
- MITRE ATT&CK — Steal Application Access Token (T1528). Token-theft framing for account-takeover sections. https://attack.mitre.org/techniques/T1528/
- OWASP — Application Security Verification Standard (ASVS). Server-endpoint verification requirements cross-reference. https://asvs.owasp.org/
- Valve — Steamworks Documentation: User Authentication and Ownership. Server-side ticket validation for economy operations. https://partner.steamgames.com/doc/features/auth

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
