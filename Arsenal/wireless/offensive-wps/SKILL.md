---
name: offensive-wps
description: Assess Wi-Fi Protected Setup implementations for Pixie Dust, online PIN brute-force, and vendor default PIN flaws during authorized wireless testing.
---

# WPS Attacks
Authorized methodology for testing Wi-Fi Protected Setup — Pixie Dust offline recovery, online PIN brute force, and vendor default PINs — in lab and owned networks only.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites & core concepts. The operator is expected to already hold: (a) 802.11 monitor-mode capture literacy, including beacon / probe-response information elements and EAPOL / EAP framing, (b) the difference between an online oracle attack (every guess costs an interaction) and an offline attack (one capture, local compute), (c) basic hash-commitment vocabulary (HMAC-SHA256, Diffie-Hellman, key-derivation from a shared secret), and (d) a rehearsed lab run against an owned access point before any client target. Core concepts assumed throughout: WPS 1.0 shipped in 2007 under the Wi-Fi Alliance Wi-Fi Protected Setup specification (originally developed as Wi-Fi Simple Configuration); the PIN method's split validation is a specification design error documented by Stefan Viehbock in December 2011 and tracked by CERT/CC as VU#723755; Pixie Dust (Dominique Bongard, 2014) is a separate implementation failure in nonce generation, not a second specification break; and the successor onboarding system, Wi-Fi Easy Connect (Device Provisioning Protocol, DPP, introduced by the Wi-Fi Alliance in 2018), exists precisely because WPS could not be repaired in place — a fact that frames every "just patch it" conversation with a client.

Wi-Fi Protected Setup (WPS) was designed to make adding devices to a WPA/WPA2 network easy: press a button, enter a short PIN, or tap an NFC tag, and the device receives the real network credentials without the user typing a long passphrase.

> **The principle:** That convenience is the vulnerability.

WPS adds a second, much weaker authentication path alongside the main WPA passphrase, and an attacker only needs to break the weaker path to recover the stronger credential.

The most important WPS mode for testing is the external registrar PIN method. The enrollee (access point) proves knowledge of an 8-digit PIN, but the protocol does not validate the PIN as a single secret:

- The 8th digit is a checksum of the first 7, so there are only 10^7 unknown PINs, not 10^8.
- The protocol validates the PIN in two halves: the first half (digits 1–4) is confirmed in the M4 message and the second half (digits 5–7 plus checksum) in the M6 message.
- A failed attempt tells the attacker which half was wrong, so the search space collapses to 10^4 + 10^3 = 11,000 attempts in the worst case for an online brute force.

That design error, published in 2011, has never been fixable by firmware alone without breaking the PIN method itself. Vendors responded with rate limiting and lockouts of varying quality, which is why online attacks now range from minutes to impractical depending on the implementation — and why testing must measure the specific target instead of assuming either outcome.

A second, independent failure arrived with the Pixie Dust attack (2014). Several chipset and firmware families generated the enrollee nonces (E-S1, E-S2) and related key material with weak, predictable, or zero randomness. Because those values feed the hashes exchanged in M1–M3, an attacker who captures a single WPS exchange can brute-force the PIN offline, often in seconds to minutes, with no further interaction with the access point and therefore no lockout risk.

A third failure is operational rather than cryptographic: many vendors shipped devices with default PINs derived from public values such as the MAC address or serial number, generated PINs with flawed algorithms that researchers have reverse-engineered, or printed a fixed PIN on the label that users never change. If the derivation is known, the PIN is known.

WPS modes and their relevance to testing:

| WPS mode | How it works | Attack relevance | Notes |
| --- | --- | --- | --- |
| PIN (external registrar) | Client supplies the AP's 8-digit PIN | Primary target: online brute force and Pixie Dust | Often enabled by default even when the owner never used it |
| Push Button (PBC) | Button press opens a short enrolment window | Opportunistic enrolment if physical or virtual button can be triggered during a window | Window is brief; mainly a physical-security and social observation, not a remote brute force |
| NFC / out-of-band | Token passed over a separate channel | Low remote relevance | Test only if explicitly in scope |
| Internal registrar (AP-issued PIN UI) | AP web UI shows or sets the PIN | Default admin credentials plus visible PIN is a combined finding | Check whether the PIN can be disabled or changed in the UI at all |

Key protocol vocabulary used throughout this skill:

| Term | Meaning |
| --- | --- |
| Registrar | The party that configures the enrollee; in PIN attacks the tester acts as an external registrar |
| Enrollee | The access point in a PIN attack (it proves knowledge of the PIN) |
| M1–M8 | The eight WPS EAP exchange messages; M3 carries the first PIN-half hash evidence, M4 confirms the first half, M5/M6 handle the second half |
| E-Hash1 / E-Hash2 | Hashes in M3 that commit the AP to each PIN half, keyed by the enrollee secrets E-S1 / E-S2 |
| E-S1 / E-S2 | Secret nonces whose poor generation enables Pixie Dust |
| PKE / PKR | Enrollee and registrar public keys exchanged in M1/M2 |
| AuthKey / KeyWrapKey | Keys derived from the PIN-based exchange and the Diffie-Hellman shared secret |
| WPS state | AP beacon / probe response flags: WPS enabled, configured, and whether the AP reports itself as locked |

The tester’s job is not to “run a WPS tool”. It is to answer, with evidence, four questions for each in-scope access point: Is WPS actually enabled (regardless of what the owner believes)? Which attack family applies to this chipset and firmware? What did a measured attempt achieve in a stated time? And can the owner disable WPS completely — some firmware claims to disable it while the PIN method keeps answering, a well-documented false-disable defect.

### Protocol walk: the eight messages and where each secret lives

The external-registrar PIN exchange runs as EAP-WSC over 802.11 association. Knowing which message carries which value is what separates a measured assessment from a tool invocation.

| Message | Direction | Contents that matter | Assessor relevance |
|---|---|---|---|
| M1 | Enrollee (AP) to registrar | Enrollee nonce (N1), enrollee public key (PKE), device description | Starts the Diffie-Hellman exchange; PKE generation quality is the Realtek Pixie Dust tell (see below) |
| M2 | Registrar to enrollee | Registrar nonce (N2), registrar public key (PKR) | Completes the DH exchange; AuthKey and KeyWrapKey are derived from the shared secret and nonces |
| M3 | Enrollee to registrar | E-Hash1 and E-Hash2: HMAC commitments to the two PIN halves, keyed with E-S1 / E-S2 | The Pixie Dust target: both commitments arrive here, before any PIN half is proven |
| M4 | Registrar to enrollee | R-Hash1 / R-Hash2 commitments plus the first-half proof encrypted under KeyWrapKey | If the enrollee's first half was wrong, the AP answers with an EAP-NACK after this point — that NACK is the split-validation oracle |
| M5 | Enrollee to registrar | First PIN half revealed encrypted, proving the AP's knowledge | Confirms the first half to the registrar; the online attacker learns the same fact from the absence of a NACK |
| M6 | Registrar to enrollee | Second-half proof | A NACK after M6 means the first half was right and the second was wrong — the second oracle point |
| M7 | Enrollee to registrar | Network settings encrypted under KeyWrapKey: SSID, authentication, and the current WPA passphrase | The prize: successful completion discloses the live passphrase, whatever its length or complexity |
| M8 | Registrar to enrollee | Acknowledgement / completion | Closes enrolment; some stacks leave the registrar session state inconsistent here — note anomalies, do not improvise on them |

PIN arithmetic, stated once and used everywhere: digit 8 is a checksum computed from digits 1–7, so the secret space is 10^7. Split validation reduces online work to at most 10^4 (first half) + 10^3 (second half, checksum determined) = 11,000 attempts, with an average case near half that. Any tool, report, or vendor claim using 10^8 as the denominator is wrong and should be corrected in the finding.

Checksum detail for candidate generation: the WPS checksum accumulates digits 1–7 with alternating weights (multiply by 3 and by 1, from the specification algorithm) and takes the tens complement. Candidate generators that ignore it waste one attempt in ten and corrupt rate measurements.

### Registrar and enrollee roles: the full picture

| Role / mode | Who holds the PIN knowledge | Flow summary | Testing consequence |
|---|---|---|---|
| External registrar, PIN | AP (enrollee) proves the PIN to an outside registrar | The M1–M8 walk above; the tester is the registrar | The primary attack surface in this skill |
| Internal registrar, PIN | AP's own UI acts as registrar for an enrollee client using the client's PIN | Client device supplies its own PIN (label / display) to the AP | A different PIN (the client's) is in play; do not conflate it with the AP PIN in findings |
| Push Button (PBC) | No PIN; a timed window (commonly 120 seconds of walk-up overlap handling per the specification) | Button press on both sides inside the window; session-overlap detection is supposed to refuse concurrent sessions | Test window length, overlap refusal, and whether a virtual button in a compromised or unauthenticated UI can open the window |
| NFC / USB / out-of-band | Configuration token carried on a separate medium | Token delivers settings without the PIN exchange | Low remote relevance; relevant only where the token medium is in physical scope |
| AP as enrollee to an upstream registrar | Extenders and repeaters enrol to a main AP | The extender proves or receives credentials as a client of the main AP | Extenders are both targets and clients; a weak extender can re-expose a hardened main network |

### WPS specification and ecosystem history (anchored)

| Year | Event | Why it matters to an assessor today |
|---|---|---|
| 2007 | Wi-Fi Alliance launches Wi-Fi Protected Setup (WPS 1.0), built on Wi-Fi Simple Configuration | The installed base from this era defined the PIN design that was never fixed in-protocol |
| Dec 2011 | Stefan Viehbock publishes "Brute forcing Wi-Fi Protected Setup"; CERT/CC issues VU#723755; the Reaver tool appears within days (Tactical Network Solutions) | The split-validation flaw is a specification error: no firmware update can remove it while the PIN method stays enabled |
| 2012 onward | Vendors ship lockout / rate-limit mitigations of widely varying quality; US-CERT's standing advice is to disable WPS PIN | Lockout quality, not PIN strength, becomes the variable an assessment measures |
| 2014 | Dominique Bongard presents Pixie Dust; the pixiewps implementation follows | A second, implementation-class failure: RNG quality, not protocol structure |
| 2018 | Wi-Fi Alliance introduces Wi-Fi Easy Connect (DPP); WPA3 certification begins; Android 9 (2018–2019 era) deprecates and then removes client WPS support; Apple platforms never adopted WPS client support | Client-side demand collapses; remaining exposure is AP-side and IoT / printer / extender-side |
| 2020s | WPA3-capable routers proliferate, but WPA2 / WPA3 transition mode keeps WPS code paths alive on many models | "New router" is not evidence of "no WPS" — survey decides (see vendor-status section in Techniques) |

## When to use

Use this skill when:

- The engagement scope includes wireless testing and survey shows WPS enabled on one or more in-scope access points.
- A client needs to know whether consumer or small-business routers in their environment expose a recoverable PIN.
- You are validating a remediation claim such as “we disabled WPS” or “the new firmware locks out brute force”.
- A lab exercise requires demonstrating why PIN-based enrolment is unsafe even with a strong WPA2/WPA3 passphrase.
- An inventory contains older routers, ISP-supplied gateways, range extenders, or printers whose WPS behaviour has never been assessed.
- You need to distinguish a genuinely rate-limited target from one that only appears slow because of channel or signal problems.

Do not use this skill when:

- WPS is not present in survey data for any in-scope target. Record the negative observation and move on; do not manufacture a finding.
- The target is WPA-Enterprise only with no WPS registrar function. WPS does not apply to 802.1X enrolment.
- You lack written authorization naming the target networks. Online PIN brute force generates thousands of association attempts and is unmistakably active testing.
- The network is a shared or neighbouring tenant’s. WPS state is visible in beacons from many nearby networks; visibility is not scope.
- The client cannot tolerate the target AP being locked, degraded, or rebooted. Some APs lock WPS permanently after a threshold, and some low-end devices crash under sustained attempts. Get explicit acceptance of that risk first.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. An online PIN attempt sequence is an active attack pattern in any log; Pixie Dust requires only one exchange but obtaining that exchange is still active association with the target.

Before testing, capture and store the following in the engagement record:

| Item | What to record |
| --- | --- |
| Authorizing party | Name, role, and contact of the person who can authorize wireless testing |
| Permission artefact | Signed rules of engagement, SOW reference, or ticket ID |
| Target networks | SSIDs and BSSIDs of each AP in scope; BSSID is authoritative, SSID alone is not |
| Device inventory | Make, model, hardware revision, and firmware version for each target where obtainable |
| Sites and windows | Physical location, dates, start/end times, and blackout periods |
| Permitted techniques | Pixie Dust capture allowed? Online brute force allowed? For how long per target? Label/default PIN checks allowed? |
| Lockout acceptance | Client accepts that testing may trigger WPS lockout or require an AP reboot; named person who can reboot it |
| Credential handling | Recovered PINs and passphrases are live network credentials: storage, access, and destruction rules |
| Stop conditions | AP instability, impact on real users, or a call from the emergency contact halts attempts |
| Emergency contact | Person who can halt testing and restore the AP immediately |

Scope rules for this skill:

- Test only the BSSIDs listed. If a range extender or mesh node rebroadcasts the same SSID under a different BSSID, treat it as a separate target and confirm it is in scope before attempting anything against it.
- A recovered WPS PIN yields the WPA passphrase, including after the passphrase is later changed on some implementations (the PIN stays valid and can be used to retrieve the new passphrase). Treat a recovered PIN as a persistent credential in reporting and handling, not as a one-time result.
- Never use a recovered passphrase to join a network or access a system beyond the single in-scope validation step the engagement authorizes. Proof of recovery and network access are different permissions.
- Default PIN checks based on a target’s own MAC address or label are in scope only for listed targets. Do not compute or test PINs for out-of-scope BSSIDs seen in survey.
- If online attempts destabilize an AP used by real users, stop, notify the contact, and record the instability itself as an availability observation.

Pre-flight confirmation checklist:

- [ ] Permission artefact is signed and the testing window is currently open.
- [ ] Each target is identified by BSSID, model, and firmware where obtainable.
- [ ] The client has accepted the lockout / reboot risk in writing.
- [ ] A lab AP of a similar class has been used to rehearse the tooling and timing.
- [ ] Evidence storage for recovered credentials is encrypted and access-controlled.
- [ ] A baseline survey capture showing WPS state per target is saved before any attempt.

## Workflow

```mermaid
flowchart LR
    A["0 · Authorization and safety setup"] --> B["1 · Passive survey and WPS enumeration"] --> C["2 · Target characterization and lab matching"] --> D["3 · Pixie Dust capture and offline recovery"] --> E["4 · Vendor and default PIN checks"] --> F["5 · Online PIN brute force (measured)"] --> G["6 · Validation and passphrase recovery"] --> H["7 · Disable-verification and retest support"]
```

### Phase 0 — Authorization and safety setup

1. Complete the scope record above and confirm the lockout acceptance with the device owner, not just the engagement sponsor.
2. Set a per-target attempt budget and time budget before starting (for example a maximum number of online PIN attempts or a maximum wall-clock duration), and agree what result at the budget limit means for the report: “not recovered within budget” is a valid, reportable outcome.
3. Rehearse in the lab: one AP with WPS enabled, one test client adapter in monitor and managed modes, and the full capture pipeline. Confirm you can record the M1–M3 exchange cleanly.
4. Prepare credential handling: recovered PINs and passphrases go directly to the encrypted evidence store, never to chat, tickets, or plain notes.
5. Confirm how the AP will be restored if it locks or crashes: physical access, reboot authority, and expected downtime.

### Phase 1 — Passive survey and WPS enumeration

Goal: establish, per BSSID, whether WPS is present, which version and methods it advertises, and whether it already reports a locked state — all without associating.

1. Survey beacons and probe responses for the WPS information element. Record: WPS version (1.0 vs 2.0), configured state, available configuration methods (label PIN, display PIN, push button, keypad), device name, manufacturer, model, and serial-derived fields where broadcast.
2. Record the AP setup locked flag if present. A target already advertising a locked state changes the plan: online brute force may be futile until the lock clears, and the lock itself is evidence about prior attempts or configuration.
3. Note the security configuration alongside WPS: WPA version, cipher, and whether WPS is offered on a WPA3 or transitional-mode network, where implementation behaviour varies widely.
4. Cross-check the owner’s belief against observation. “We turned WPS off” plus a beacon still advertising PIN enrolment is the false-disable pattern and should be flagged immediately, before any active step.
5. Deliverable: a WPS inventory table (BSSID, SSID, vendor/model hints, WPS version, methods, locked state, WPA configuration).

### Phase 2 — Target characterization and lab matching

Goal: predict which attack family applies, and set honest expectations, before touching the target actively.

1. Identify the chipset / firmware family from the inventory data, device documentation, and the client’s asset records. Pixie Dust susceptibility is a property of specific chipset and SDK families, not of WPS in general.
2. Classify each target into a test order: (a) known Pixie Dust-susceptible family, (b) unknown, test Pixie Dust first because it costs one exchange, (c) known-resistant to Pixie Dust, plan online measurement instead.
3. Research the vendor’s lockout behaviour for the model: attempts before lock, lock duration, whether the lock is per-registrar or global, and whether a reboot clears it. Treat published values as hypotheses to measure, not facts.
4. Check whether a default or derived PIN may apply: is the shipped PIN printed on the label, is it derived from the MAC address or serial for this vendor family, and does the client’s inventory record the label PIN for test targets?
5. Deliverable: a per-target test plan (ordered techniques, budgets, expected duration range, lockout hypothesis).

### Phase 3 — Pixie Dust capture and offline recovery

Goal: obtain one clean WPS exchange and test offline whether weak nonce generation exposes the PIN.

1. Associate to the target as an external registrar and drive the exchange far enough to capture M1–M3, which contain PKE, PKR, the enrollee nonce, and E-Hash1 / E-Hash2. A partial or retransmitted capture with corrupted hashes is useless; verify capture integrity before leaving the target.
2. Record the exact exchange metadata with the capture: BSSID, time, signal, tool versions, and which PIN-half evidence was obtained.
3. Run the offline recovery against the captured hashes. The attack searches for the weak E-S1 / E-S2 generation pattern for the suspected family; a hit reveals the PIN halves without any further traffic to the AP.
4. If the first family hypothesis fails, try the other known weak-generation patterns before concluding resistance — different SDKs fail differently (zero nonces, nonces equal to public values, low-entropy counters, timestamps).
5. Validate a recovered PIN only by the authorized proof step (see Phase 6). A PIN produced by the offline tool is a candidate until validated.
6. If offline recovery fails after all known patterns, record the negative result with the patterns tried. “Pixie Dust: no known weak pattern matched, N patterns attempted” is evidence; “not vulnerable” without the pattern list is not.

### Phase 4 — Vendor and default PIN checks

Goal: test the cheap operational failure before spending hours on brute force.

1. Assemble candidate PINs for the specific target only: the label PIN if the client provides it, PINs derived from the target’s own BSSID using documented vendor algorithms, and widely published default PINs for the exact model family.
2. Test candidates sparingly and in a deliberate order, counting each attempt against the lockout budget. Default PIN testing that trips a lockout before the real test is a self-inflicted failure.
3. Record each candidate’s source (label, MAC-derived algorithm name, published default list) so the finding can state precisely why the PIN was knowable.
4. If a candidate succeeds, stop attempting further PINs on that target. Proceed to validation and evidence capture.
5. If no candidate succeeds, record the candidate classes tried and the attempt count. Do not expand into generic PIN guessing inside this phase; that is Phase 5 with its own budget.

### Phase 5 — Online PIN brute force (measured)

Goal: measure the target’s real resistance to the split-PIN online attack, within an agreed budget.

1. Confirm the target is not in a locked state and note its starting state. Begin with a small calibration run (a handful of attempts) and observe: response timing, whether the AP returns M4 vs NACK behaviour that confirms the first half, and any early throttling.
2. Establish the effective attempt rate (attempts per second) from the calibration run, including association overhead and channel conditions. All duration estimates in the report derive from this measured rate, never from tool defaults or marketing numbers.
3. Run the first-half search (10,000 candidates worst case) before the second half. A tool that does not exploit the split-half confirmation is wasting the budget by a factor of roughly a thousand; verify yours does.
4. Watch continuously for lockout behaviour: changed WPS state in beacons, refused associations, or a sudden stop in NACK responses. On lockout, stop, record attempts-to-lock and lock duration if observable, and notify the contact if the engagement requires it.
5. Rotate nothing to evade a lockout unless the engagement explicitly authorizes testing lockout robustness (for example whether the lock is per-MAC). Evading a defensive control to finish a brute force the client did not ask you to finish exceeds the test’s purpose; measuring the lockout is itself a finding.
6. Checkpoint progress to the evidence log at agreed intervals: attempts made, first half found or not, current rate, AP state. If the run must stop, the partial measurement still reports cleanly.
7. At budget exhaustion without recovery, stop. Report attempts, rate, elapsed time, and the projected full-space duration at the measured rate. Do not quietly extend the budget.

### Phase 6 — Validation and passphrase recovery

Goal: prove the result precisely, once, within the authorized proof step.

1. Use the recovered PIN in a single registrar exchange to retrieve the current WPA passphrase and network settings the AP discloses on successful WPS completion, if that retrieval is the authorized proof.
2. Alternatively, where the engagement authorizes it, validate the passphrase by one association from a test device. Choose one proof method in advance; do not do both by default.
3. Record what the proof yielded: PIN validity, passphrase recovered (stored only in the evidence vault), and whether the PIN remains valid after a passphrase change if the client authorizes that specific retest — it demonstrates persistence.
4. Do not explore the network after association unless a separate scope item authorizes post-access activity. This skill ends at credential recovery proof.

### Phase 7 — Disable-verification and retest support

Goal: leave the client able to verify the fix, including the false-disable trap.

1. After the client remediates, re-survey: the WPS information element should be absent, or present without any PIN configuration method, depending on the vendor’s correct disabled behaviour for that model.
2. Attempt a single registrar association against a remediated test target if authorized: a truly disabled WPS must not progress to PIN validation at all.
3. If WPS cannot be fully disabled on the model, record the compensating state the client chose (firmware update, AP replacement, lockout configuration) and the retest result for that state.
4. Provide the client the exact retest recipe: survey check, state check, and the one-exchange check, so future firmware updates can be spot-checked without a full engagement.

### Worked walkthrough: ISP gateway plus extender, two-BSSID engagement

Condensed from the phase order. BSSIDs are redacted lab values; the decisions are the deliverable.

| Step | Action | Observation | Decision |
|---|---|---|---|
| 1 | Passive survey, both BSSIDs | Gateway advertises WPS 2.0, PIN + PBC methods, not locked. Extender (same SSID, different BSSID) advertises WPS 1.0-era fields, PIN method, older vendor OUI | Two separate targets confirmed with the client; extender added to scope in writing before any active step |
| 2 | Lab matching | Gateway chipset family has no published Pixie Dust pattern; extender's family appears in published Pixie Dust research for specific firmware branches | Test order set: Pixie Dust first on the extender (one exchange), calibration-first online measurement on the gateway |
| 3 | Pixie Dust capture, extender | One clean M1–M3 capture; offline run matches a known weak-generation pattern and produces a candidate PIN in minutes of compute | Candidate held as unvalidated; no claim made yet |
| 4 | Validation, extender | Single authorized registrar exchange with the candidate PIN completes and returns the current passphrase to the evidence vault | Finding 1 (extender): Pixie Dust recovery, persistence noted — the PIN survives passphrase rotation |
| 5 | Calibration, gateway | 20-attempt calibration run: consistent M4 / NACK half-confirmation behaviour, measured rate recorded from timestamps | Full-space projection computed from the measured rate, not a tool estimate |
| 6 | Online run, gateway | AP reports locked state in beacons after a few hundred attempts; run stopped at the lock, duration observed until WPS accepts attempts again | Finding 2 (gateway): lockout exists and engages, with measured threshold and duration — reported as a partial control, with the projected full duration stated honestly |
| 7 | Default-PIN check placement | Deliberately run before the online phase on the gateway (a handful of counted attempts, none matched) so the lockout budget was spent on the planned measurement, not on guesses | Ordering lesson recorded for the report's methodology note |
| 8 | Disable verification | Client disables WPS on both units. Re-survey: gateway beacons drop the WPS element; extender beacons still advertise PIN enrolment (false-disable pattern) | Finding 3: extender requires replacement or a firmware path that truly disables WPS; gateway retest passes the survey + single-association check |

Lessons: the extender, not the headline gateway, carried both the critical recovery and the false-disable defect; the gateway result was a measurement (threshold, duration, projection), not a binary verdict; and every number in the findings traces to a timestamped log line from steps 5–6.

### Worked example: reading a calibration run honestly

A calibration log shows 20 attempts in 95 seconds (about 0.21 attempts/second) with clean half-confirmation. Honest arithmetic: worst case 11,000 attempts at that rate is about 14.5 hours; average case about half the space is about 7 hours. If the AP then locks for 300 seconds after every 100 attempts, the lock adds about 9 hours of waiting across the full space — the projection must include both terms and say so. Reporting "11,000 attempts, tool estimates 4 hours" without the measured rate and the lock term is the single most common credibility failure in WPS reports.

## Techniques

### Attack families at a glance

| Family | Interaction needed | Typical cost when it works | Primary precondition | Main failure mode |
| --- | --- | --- | --- | --- |
| Pixie Dust (offline) | One WPS exchange (M1–M3) | Seconds to minutes of offline compute | Chipset/SDK generates E-S1/E-S2 weakly | Resistant RNG in the target family; no known pattern matches |
| Online PIN brute force | Up to 11,000 associations worst case | Minutes on unlocked legacy APs; hours to days under rate limiting | PIN method enabled and lockout absent or weak | Lockout, aggressive throttling, AP instability |
| Vendor / default PIN | A handful of attempts | Seconds | PIN is label-fixed, MAC-derived, serial-derived, or a published default | Owner changed the PIN; vendor algorithm unknown for the model |
| PBC window abuse | Presence during a push-button window | Opportunistic | Someone presses the button, or a virtual button can be triggered via a compromised UI | Window is short and usually requires physical or prior access; low remote value |
| False-disable exploitation | Normal attempts against an AP believed disabled | Same as the underlying family | Firmware “disable” setting does not actually stop PIN validation | None specific; it is an amplifier of the other families, reported as its own finding |

### Pixie Dust in detail

Pixie Dust exploits how the enrollee secrets are made, not the PIN split. During M1–M3 the AP commits to both PIN halves with hashes that depend on E-S1 and E-S2. If those secrets are predictable, the tester can reproduce the hash inputs offline and test PIN candidates locally at full compute speed.

| Weak-generation pattern | What the implementation did wrong | Signal in captured data | Recovery implication |
| --- | --- | --- | --- |
| Zero / empty nonces | E-S1 and E-S2 are zero or uninitialized | Hash verification succeeds immediately for the correct PIN half under the zero assumption | Near-instant recovery when present |
| Nonce equals public value | Secret nonce reuses the public enrollee nonce or another transmitted value | Candidate secret is already in the capture | Offline search collapses; check this pattern early |
| Low-entropy PRNG seeded by public data | RNG seeded from MAC, time, or a short counter | Brute-forcing the seed space reproduces the secrets | Recovery time tracks seed space, not PIN space |
| Single-global-state RNG | Same RNG stream used across exchanges, state recoverable from earlier outputs | Multiple captures from the same AP correlate | Collect a second exchange if the first is ambiguous |
| Correct CSPRNG | Secrets are genuinely random | No known pattern verifies | Pixie Dust fails; record patterns tried and move to online measurement |

Edge cases for Pixie Dust work:

- A failed Pixie Dust run does not prove the AP is safe; it proves only that the known weak patterns did not match this capture. Firmware updates can change RNG behaviour in either direction.
- Capture quality is decisive. A dropped or retransmitted M3 produces hashes that no pattern will match, which looks identical to resistance. Re-capture once cleanly before concluding.
- Some families are susceptible only in specific firmware branches. Report model, hardware revision, and firmware with every Pixie Dust result, positive or negative.
- Offline recovery produces a candidate PIN. It is not a finding until Phase 6 validation succeeds.

### Online brute force in detail

The online attack is a measurement exercise against the target’s rate limiting as much as against the PIN space.

| Variable | What to measure | Why it matters | Edge case |
| --- | --- | --- | --- |
| Attempt rate | Sustained attempts per second during calibration and during the run | Converts the 11,000-candidate space into an honest duration | Rate often degrades as the AP heats up, throttles, or shares airtime |
| Half-confirmation behaviour | Whether M4 / NACK responses reliably distinguish a correct first half | Without it the space is 10^7, not 11,000, and the plan changes completely | Some APs respond ambiguously under load; slow down before trusting a negative |
| Lockout threshold | Attempts before the AP reports locked or refuses WPS | Defines the real-world ceiling for an attacker and for your budget | Thresholds may count globally, per registrar MAC, or per time window — record which you observed |
| Lock duration | Time until WPS accepts attempts again | A 60-second lock barely slows an attacker; a permanent lock until reboot changes the risk both ways | Some locks clear on reboot, which also means an attacker-induced lock is a denial of service |
| Throttling shape | Fixed delay, escalating delay, or attempt cap per hour | Determines projected full-run duration | Escalating delays make linear projections wrong; report the observed curve |
| AP stability | Crashes, reboots, or SSID disappearance under load | Availability impact is a finding in its own right | Stop on instability; a crashed production AP is an incident, not a result |

### Vendor and default PIN patterns

| Pattern | Source of the PIN | How the tester obtains candidates | Signal it applies |
| --- | --- | --- | --- |
| Label-fixed PIN | Printed on the device label, never changed by the owner | Client provides label data for test targets, or physical inspection is in scope | Owner confirms PIN was never customized |
| MAC-derived PIN | Algorithm computes the PIN from the BSSID | Documented algorithm for the vendor family applied to the in-scope BSSID only | Recovered PIN validates on first or second attempt |
| Serial-derived PIN | Algorithm uses the serial number, sometimes broadcast in WPS fields | Serial from inventory or from the WPS device info in survey | Serial visible in beacons makes this a remote-only attack for an attacker too |
| Published default PIN | Vendor shipped the same PIN across a model line | Published research for the exact model | Any unit of that model with defaults is exposed |
| UI-visible PIN | AP admin UI displays the current PIN | Only via separately authorized admin access; combined finding with weak admin credentials | WPS PIN inherits the admin panel’s weaknesses |

### Reading WPS state honestly

| Observation | Correct interpretation | Incorrect interpretation to avoid |
| --- | --- | --- |
| No WPS element in beacons | WPS not advertised; likely disabled or unsupported | “Definitely safe” — confirm with one authorized association attempt if the model is known for hidden WPS |
| WPS present, PIN method listed | PIN attack surface exists | “Exploitable” — exploitability still depends on Pixie Dust family and lockout measurement |
| AP reports locked at survey time | Lockout control exists and is currently engaged | “Brute force impossible” — locks clear; measure duration and threshold |
| Pixie Dust pattern matched, PIN not yet validated | Strong candidate result | “Network compromised” — validate once under Phase 6 before claiming recovery |
| Online run exhausted budget without recovery | Not recovered within stated attempts, rate, and time | “Not vulnerable” — the full space at the measured rate may still complete in a stated longer period |
| Owner disabled WPS and beacons went silent | Consistent with a true disable | Skipping the association check on models known for false-disable defects |

### Session handling and long-run discipline

Online WPS work is often a long run interrupted by lockouts, channel changes, or AP reboots. Treat the run as a resumable experiment, not a single command invocation.

| Practice | How to apply it | Why it matters |
| --- | --- | --- |
| One session store per BSSID | Keep attempt state, found first half, and counters in a target-specific store | Resuming the wrong session against a different AP corrupts results and wastes budget |
| Timestamped attempt log | Log wall-clock time for calibration start/end, lockout start/end, and every checkpoint | All rate and duration claims in the report are computed from these timestamps |
| Checkpoint cadence | Record progress at fixed intervals (for example every 500 attempts or 15 minutes) | A stopped run still yields a defensible partial measurement |
| Channel stability | Fix the test adapter to the target channel and record channel width | Channel hopping mid-run breaks associations and masquerades as target resistance |
| Signal discipline | Record signal level at start and after any repositioning | Weak signal lowers the attempt rate and increases ambiguous responses; the report must separate RF problems from AP defences |
| Lockout waiting | When a lock is observed, wait and observe its duration instead of immediately retrying | Lock duration is a required measurement; hammering a locked AP adds disruption without information |

### Interpreting ambiguous results

| Situation | Most likely explanations | Next step before concluding |
| --- | --- | --- |
| First half never confirms after thousands of attempts | AP does not leak half-confirmation clearly under load, severe RF loss, or the tool’s exchange handling mismatches this AP | Slow the attempt rate, verify with a second implementation, and check the capture for actual M4/NACK traffic |
| Pixie Dust inputs look correct but no pattern verifies | Corrupt M3 capture, wrong family hypothesis, or genuinely strong RNG | Re-capture once, re-extract values directly from the new capture, and rerun all pattern modes |
| Attempts slow progressively over the run | Escalating throttling, AP resource exhaustion, or shared-airtime contention | Log the rate curve; report throttling shape rather than a single average rate |
| AP disappears and returns during the run | Crash/reboot under load, power saving, or external interference | Stop, notify the contact, and record an availability observation; do not silently continue |
| Recovered PIN validates but passphrase retrieval fails | Firmware discloses settings differently, or the registrar exchange was cut short | Repeat only the authorized proof exchange once; record exactly which step failed |
| WPS reappears after the client disabled it | False-disable defect, extender still enabled, or a firmware update re-enabled WPS | Re-survey every BSSID for the SSID and identify which node reintroduced it |

### Test order summary

For each target, the cost-effective order is fixed by interaction cost. Never invert it without a stated reason.

| Order | Step | Interaction cost | Stop condition for the step |
| --- | --- | --- | --- |
| 1 | Passive survey and state check | None | Inventory complete |
| 2 | Pixie Dust capture and offline recovery | One exchange | All known patterns tried against a verified capture |
| 3 | Vendor / default PIN candidates | A handful of attempts | Candidates exhausted or lockout budget warning reached |
| 4 | Online brute force | Hundreds to 11,000 attempts | PIN recovered, lockout, instability, or budget exhausted |
| 5 | Single validation proof | One exchange or one association | Proof recorded and credential vaulted |

### Pixie Dust by chipset family: what the published research actually says

Pixie Dust susceptibility is a property of a chipset SDK and firmware branch, never of "WPS" in general and never of a retail brand alone (one brand ships many chipsets). The patterns below are the documented classes from Bongard's 2014 disclosure and the pixiewps project's accumulated modes. Treat the family column as a hypothesis generator for Phase 2; only the offline match against a verified capture is evidence.

| Family (as published) | Weak-generation behaviour | How the offline recovery works | Confidence notes |
|---|---|---|---|
| Ralink / MediaTek (widely shipped in 2010s routers and extenders) | E-S1 and E-S2 generated as zero values in affected SDK branches | Assume the zero pattern, verify E-Hash1 / E-Hash2 against PIN-half candidates directly | The best-known Pixie Dust class; near-instant when present. Absence in one firmware branch proves nothing about another branch of the same chipset |
| Realtek | The same weak PRNG state generates PKE, E-S1, and E-S2 in quick succession (seeded from a low-resolution time value in affected branches) | Recover the PRNG state / seed window from the observed PKE, regenerate the secrets, then verify the hashes | Explains the published observation that E-S1 / E-S2 correlate with PKE (in some branches the values coincide or differ by a one-second tick). Capture timing metadata matters for the seed window |
| Broadcom | Affected branches use a weak PRNG whose output sequence also produces the enrollee public material | Brute-force the seed space that reproduces PKE, then derive the secrets from the same sequence | Seed-space size, not PIN space, sets recovery time; some Broadcom branches are resistant — a failed run here is genuinely ambiguous without a second capture |
| Atheros / Qualcomm Atheros | No comparably broad published Pixie Dust pattern; isolated firmware-specific reports exist | Try known modes, expect failure, and record the pattern list | Do not report "Atheros is immune" from one failure; report "no known pattern matched" |
| Intel / modern Qualcomm and WPA3-era SoCs | No published Pixie Dust class as of the sources consulted for this file | Pixie Dust is not the expected path; plan online measurement or a negative result | Absence-of-evidence wording is mandatory; new patterns are a firmware-research output, not an assumption |

Contradiction resolved explicitly: secondary sources disagree on whether "Broadcom is vulnerable" as a blanket statement. The primary research supports only the narrower claim — specific Broadcom SDK branches with the shared-PRNG behaviour are vulnerable, and other branches are not. This file uses the narrow claim everywhere; any source stating the blanket version is treated as outdated shorthand.

Outdated-technique flag: pre-2015 write-ups often present Pixie Dust as a near-universal one-second attack. That described the then-common installed base. On current firmware with a correct CSPRNG it does not apply at all, and presenting the 2014 success rate as a present-day expectation is an outdated claim.

### Online brute force: lockout realities across implementations

Lockout is not a binary. Measure which of these shapes the target implements; each shape changes both the attack projection and the remediation advice.

| Lockout shape | Observed behaviour | Effect on a full 11,000-attempt run | Assessment note |
|---|---|---|---|
| None | Attempts accepted indefinitely at association speed | Minutes to a few hours at typical measured rates | The 2011-era worst case; still found on old and low-end firmware |
| Fixed delay per attempt | AP enforces a constant pause or slow response | Duration scales linearly; projection from calibration is reliable | Distinguish AP-enforced delay from RF / association overhead in the log |
| Threshold + timed lock | Locked state after N failures for a fixed duration (beacon flag set) | Duration = attempt time + (locks triggered x lock duration); both terms must be reported | Record N and the duration separately; "it locks" without both numbers is not a measurement |
| Threshold + lock until reboot | WPS stays locked until the AP restarts | Attack stalls, but so does legitimate WPS use; an attacker can hold the feature down | Report the availability trade-off: this control converts a credential attack into a standing denial of the WPS feature |
| Escalating backoff | Each lock is longer than the last | Linear projections understate duration; report the observed backoff curve | A short calibration run will miss escalation entirely — state the run length beside any projection |
| Per-registrar counting | Lock applies per source MAC / registrar identity | A determined attacker rotating identities bypasses it; the control deters only single-identity runs | Test rotation only if the engagement explicitly authorizes lockout-robustness testing (Phase 5, step 5); otherwise report the design from documentation as unverified |
| Global counting with collateral | Any registrar's failures lock WPS for all | Attacker can deny WPS to legitimate users at will | Availability finding even when credential recovery fails |
| Silent throttling | No locked flag, but responses slow or associations drop under load | Ambiguous with RF problems; requires the slow-down-and-verify step from the ambiguous-results table | Never report silent throttling as a designed control without a clean-signal retest |

### WPS in modern routers: verified status, not assumption

The honest summary from vendor documentation, platform behaviour, and current practitioner reporting is mixed — which is exactly why Phase 1 surveys instead of assuming. Do not collapse the rows below into "modern routers have WPS off".

| Ecosystem | Documented / observed status | Verification the assessor still owes |
|---|---|---|
| WPA3-only networks | WPS is not part of WPA3; Wi-Fi Alliance moved onboarding to Wi-Fi Easy Connect (DPP) | Confirm the AP is actually in WPA3-only mode, not transition mode |
| WPA2 / WPA3 transition (mixed) mode | WPS code paths commonly remain available for the WPA2 side on consumer models | Survey decides; transition mode is the most common place a "new" router still exposes PIN enrolment |
| Major consumer brands (current models) | Mixed defaults: many current models ship with WPS present in settings and disabled or PBC-only by default, while other current and ISP-supplied models still ship with it enabled. Vendor support pages document how to disable it, which itself confirms the feature ships | Per-model survey + settings check; brand-level claims in either direction are not evidence |
| ISP-supplied gateways | Frequently the weakest population: long firmware cycles, WPS enabled for support convenience, and extender ecosystems attached | Treat every gateway BSSID as uncharacterized until surveyed, regardless of install date |
| Mesh systems (app-managed) | Several major mesh products omit WPS PIN entirely or expose only an app-mediated join flow; others retain a button-based method | Check the app flow and the beacon, not the marketing page; a missing settings toggle can mean "always off" or "not user-controllable" — distinguish them |
| Enterprise / controller-managed WLAN | WPS is generally absent from enterprise AP images | Record the negative survey result; absence here is expected and low-information |
| IoT devices, printers, range extenders | The persistent tail: WPS (often PIN or PBC) retained for headless onboarding long after routers hardened | These BSSIDs and client behaviours are where WPS testing still matters most (see scoping below) |
| Client operating systems | Android removed WPS client support (deprecated in Android 9, removed in Android 10 era); Apple platforms never shipped WPS client support; Windows removed its WPS join UI in later Windows 10 / 11 builds | Client removal reduces accidental use, not AP exposure: the attacker brings their own registrar stack |

Contradiction resolved explicitly: consumer guidance sources variously claim "most modern routers have WPS disabled by default" and "many modern routers still ship with WPS enabled". Both can be true of different model populations at the same time. The resolution for assessment work is to refuse the population claim entirely and report per-BSSID survey evidence.

### Registrar / enrollee edge cases and chaining

| Case | What happens | Why it belongs in a report |
|---|---|---|
| Session overlap in PBC mode | The specification expects the AP to detect overlapping PBC sessions and refuse; weak implementations accept the first or the loudest session | A PBC finding is usually an overlap-handling or window-length finding, not a "button exists" finding |
| WPS on a guest / IoT SSID only | PIN recovery yields that segment's passphrase | Still report persistence and segmentation value accurately: the prize is bounded by the segment, which is the defence working as designed |
| Recovered PIN, rotated passphrase | On affected implementations the unchanged PIN retrieves the new passphrase on demand | The chaining fact that makes PIN recovery a standing credential; always state it and always aim remediation at the PIN |
| WPS + default admin credentials | Admin UI exposes or allows changing the PIN | Chain the findings: either flaw alone is serious; together the PIN is readable without any radio attack |
| WPS + WPS-enabled extender chain | Main AP hardened, extender still enrols and rebroadcasts the same credentials | The fleet finding from the walkthrough: hardening is per-BSSID, not per-SSID |
| Registrar DoS via lockout abuse | Repeated failures deliberately hold WPS locked | Availability chaining: the mitigation for one attack enables a lesser one; report both directions |

### Detection and hardening verification

| Defensive claim | Verification (assessor) | Detection signal (owner / blue team) |
|---|---|---|
| "WPS is disabled" | Beacon survey shows no WPS element or no PIN method, plus one authorized association attempt does not progress to PIN validation | Any WPS EAP traffic on a network believed disabled is an alert by definition |
| "Lockout protects us" | Measured threshold, duration, and counting scope recorded in the online-run log | Bursts of registrar associations, repeated EAP failure sequences, and locked-state transitions in AP logs |
| "Firmware fixed Pixie Dust" | Fresh M1–M3 capture on the new firmware; all known pixiewps modes rerun and listed | Not directly detectable owner-side (one exchange is indistinguishable from a failed join); prevention is the only control, which is why the retest matters |
| "We rotated the passphrase" | Only meaningful after WPS is disabled; if a PIN was recovered, verify the PIN path is dead, not the passphrase | A successful WPS enrolment after a rotation is proof the remediation missed the point |
| "Extenders are covered" | Every BSSID rebroadcasting the SSID surveyed and, where in scope, association-checked | Asset inventory diff: any BSSID in survey data that is not in the inventory is investigated |

### Honest scoping: when WPS testing still matters

| Situation | Verdict | Reasoning |
|---|---|---|
| Legacy / ISP / extender / printer estate in scope, WPS in survey data | Test fully | This is the live population: unpatched firmware, false-disable defects, and Pixie Dust-era chipsets concentrate here |
| Pre-release or procurement evaluation of AP products | Test in the lab | A false-disable or weak-lockout result is a purchasing fact, cheapest to learn before deployment |
| Remediation validation ("we disabled WPS") | Always test | The false-disable defect makes unverified disable claims the single highest-value retest in this skill |
| Modern WPA3-only estate, survey shows no WPS anywhere | Record the negative and stop | No surface exists; manufacturing one wastes the window and the client's trust |
| Pure enterprise WLAN with no WPS in survey | Record the negative and stop | Same reasoning; note the survey coverage that supports the negative |
| Historical / training lab demonstration | In scope as education | Label it as such; a lab recovery on 2012 firmware teaches the design flaw, not the client's current risk |

### Adversary grounding

Public-source grounding only. WPS abuse in public reporting is overwhelmingly opportunistic and criminal (wardriving-era credential theft, botnet recruitment of home routers) plus red-team standard practice — not a signature named-APT technique. Report it that way.

| Public source class | What it actually documents | How it grounds this skill |
|---|---|---|
| MITRE ATT&CK, Brute Force (T1110) and Password Guessing / Cracking family | Systematic credential guessing as a catalogued adversary behaviour | The online PIN attack is a T1110-class behaviour with a protocol oracle; framing it so connects the finding to the client's detection vocabulary |
| MITRE ATT&CK, Wi-Fi Networks (T1669) and related wireless discovery techniques in current ATT&CK releases | Adversary interaction with wireless networks for discovery and access | Grounds the survey phase: WPS state is discoverable metadata an adversary collects before choosing an attack |
| MITRE ATT&CK, Adversary-in-the-Middle / Evil Twin class (T1557, including T1557.004) | Rogue infrastructure impersonating trusted networks | Adjacent, not identical: a recovered WPS credential is one path to operating inside the trusted network that evil-twin work attacks from outside. Keep the mapping labelled as adjacency |
| CERT/CC VU#723755 and US-CERT 2011–2012 guidance | The authoritative public record of the design flaw and the standing "disable WPS" advice | Grounds severity language: the flaw's discoverer and the coordination centre, not tool documentation, are the citations of record |
| FBI / CISA home-router guidance (recurring, including router-compromise PSAs) | Criminal exploitation of home and small-office routers at scale, with weak defaults among the entry vectors | Grounds the in-the-wild claim at the level public sources support: home-router compromise is documented criminal practice; a specific WPS step inside a specific campaign is rarely publicly attributed, and reports must not invent that link |
| Practitioner knowledge bases (for example HackTricks WPS methodology) and tool documentation for Reaver / Bully / pixiewps | Consolidated procedure and tool behaviour | Grounds test ordering and tool cross-checking as community practice; never cited as proof that a target is vulnerable |
| Proven-in-the-wild vs lab-only line | Online PIN brute force and default-PIN abuse are proven in the wild at scale (the entire 2012-era incident wave and continuing home-router abuse). Pixie Dust is proven as a technique with public tooling; per-campaign attribution is not public | Severity for Pixie Dust rests on the one-exchange property and the target's own capture result, not on a claimed campaign history |

### PIN candidate generation in depth

Candidate work is arithmetic plus provenance. Every candidate must be traceable to a source class, or it is generic guessing wearing a lab coat.

| Candidate class | Generation rule | Attempt cost | Reporting requirement |
|---|---|---|---|
| Label PIN | Read from the target's own label or the client's inventory record for that unit | 1 attempt | State how the label value was obtained (client-provided vs in-scope physical inspection) |
| Checksum completion | Given any 7-digit candidate stem, digit 8 is computed, never guessed | Saves 9 of 10 wasted attempts on derived candidates | A generator that emits non-checksum-valid PINs is defective; fix it before the run, not during |
| MAC-derived (documented vendor algorithms) | Published algorithms for specific vendor families compute a PIN from the BSSID (or its low bytes) with family-specific transforms | 1–few attempts per algorithm | Name the algorithm and its publication source per candidate; an unnamed "MAC trick" is not evidence |
| Serial-derived | Algorithms using the serial number, sometimes partially broadcast in WPS device-info fields | 1–few attempts | Record whether the serial came from inventory, the label, or the air — the third makes it a remote-only exposure |
| Published per-model defaults | Vendor shipped an identical PIN across a model line, documented in public research | 1 attempt | Cite the model-specific research; do not spray defaults from other models "to check" |
| Neighbouring-unit derivation | Algorithms keyed to values that are sequential across units (MAC ranges, serial ranges) | Out of scope by default | Computing PINs for units not in scope is prohibited by the scope rules, even when the arithmetic is identical |

### WPS 2.0 and what it did not fix

| Aspect | WPS 1.0 era | WPS 2.0 era | Assessor consequence |
|---|---|---|---|
| PIN split validation | Present by design | Unchanged — the design error is in the method itself | A "WPS 2.0" badge in survey data is not a security verdict |
| Lockout guidance | Absent / ad hoc | Specification and certification guidance encouraged lockout behaviour | Guidance is not enforcement: measure the target's actual threshold and duration |
| PBC overlap handling | Weakly specified in practice | Stronger session-overlap expectations | Test overlap behaviour on 2.0 targets; refuse-or-accept is observable |
| Authorized enrolment UX | Minimal | Improved warnings in some vendor UIs | UI warnings do not change radio behaviour; report the radio result |

### Exchange-level failure modes during active phases

| Symptom in the exchange | Likely causes | Assessor response |
|---|---|---|
| Association succeeds, EAP stalls before M1 | AP WPS state changed mid-run, registrar identity filtered, or driver / adapter mismatch | Re-survey state, rehearse the adapter in the lab, then retry once |
| M1–M2 complete, M3 malformed or retransmitted repeatedly | Weak signal, channel contention, or an AP stack quirk under registrar load | Improve RF position, fix the channel, re-capture; never feed a malformed M3 to offline recovery |
| NACK behaviour inconsistent between runs | AP under load, ambiguous half-confirmation implementation, or rate-dependent behaviour | Slow the attempt rate and re-calibrate; inconsistent oracles invalidate projections until resolved |
| Exchange completes but M7 carries no passphrase | Firmware discloses settings selectively, or the registrar session was a limited enrollee flow | Record exactly what M7 contained; a PIN-valid result without passphrase disclosure is still a finding, worded precisely |
| AP reboots on a specific message pattern | Stack robustness defect under registrar load | Stop, notify, record as an availability observation with the pattern class noted; do not characterize it further without a robustness scope |

### Chaining WPS results into the wider engagement (with permission boundaries)

| Chain step | Condition | Permission boundary |
|---|---|---|
| PIN recovery to passphrase retrieval | The single Phase 6 proof exchange | Included in this skill's authorization when named |
| Passphrase to one test association | Only where the engagement names it as the validation method instead of the registrar proof | Choose one proof; association is not a default extra |
| Association to network presence | Any post-access activity (discovery, service access, lateral checks) | Separate scope item, always. This skill ends at credential-recovery proof |
| Recovered credential to segmentation verdict | Report-only: which segment the credential opens, from inventory and configuration evidence | No traversal is needed or authorized to state a documented segmentation fact |
| WPS result to procurement / replacement decision | Client-side decision supported by the per-BSSID evidence pack | The assessor supplies evidence and the retest recipe, not the purchase |

### Retest matrix (post-remediation)

| Original result | Retest procedure | Pass condition |
|---|---|---|
| Pixie Dust recovery | Fresh M1–M3 capture on remediated firmware / replacement unit; all known modes rerun | No known pattern matches a verified clean capture, with the pattern list recorded |
| Online recovery, no lockout | Calibration run plus a bounded attempt series on the remediated target | PIN method absent, or a measured lockout engages well inside the bounded series |
| Default / derived PIN success | Candidate set rerun (counted, minimal) after PIN change or WPS disable | No candidate validates; if WPS is disabled, no PIN validation occurs at all |
| False disable | Survey plus one authorized association attempt | No PIN method advertised and the association does not progress to PIN validation |
| Extender re-exposure | Full per-BSSID survey of every node rebroadcasting the SSID | No node advertises a PIN method |

### Survey field reference: reading the WPS information element

Phase 1 depends on decoding these fields correctly. Record them verbatim per BSSID; do not summarize them away at capture time.

| Field | Values that matter | Interpretation |
|---|---|---|
| WPS version | 1.0 vs 2.0 (and vendor extensions) | Era and feature hint only; never a security verdict by itself |
| WPS state | Configured vs not configured | An unconfigured AP in the field is an onboarding risk of its own class |
| Selected registrar | True / false | Whether the AP believes a registrar is currently active; unexpected true values deserve a note |
| AP setup locked | True / false | The lockout flag discussed throughout; timestamp every transition observed |
| Configuration methods | Label, display, keypad, push button, NFC variants | Which methods the AP offers; PIN-family methods are the attack surface |
| Device name / manufacturer / model / serial fields | As broadcast | Fingerprinting for Phase 2 family matching — and, where the serial feeds a derived-PIN algorithm, attack input |
| Primary device type | Router, extender, printer, camera categories | Population triage: extenders and printers get tested, not assumed |
| Response type / enrollee flags in probe responses | As broadcast | Corroborates the beacon picture; disagreements between beacon and probe data are recorded, not averaged |

Survey discipline notes:

- Capture on every channel the target may use, in both 2.4 GHz and 5 GHz where the model is dual-band; WPS exposure can differ per radio of the same physical unit, and each radio's BSSID is its own target record.
- Repeat the survey at a second time of day before reporting a negative: some units expose WPS only during a setup mode, after a reboot, or on a schedule.
- A mesh node's steering behaviour can hide a BSSID from a short survey; a long survey with per-BSSID first-seen / last-seen timestamps is the evidence a negative claim rests on.

### Evidence cross-reference: claim to artefact

| Claim in a finding | Minimum artefact that supports it |
|---|---|
| "WPS PIN method is enabled" | Survey capture showing the WPS element with a PIN configuration method for that BSSID, timestamped |
| "Pixie Dust recovers this PIN" | The M1–M3 capture, the offline run record with modes tried, and the Phase 6 validation record — all three |
| "The AP locks out after N attempts" | Online run log with attempt timestamps and the beacon or behaviour change at attempt N |
| "The lock lasts about T" | Timestamped observation of lock start and of the first accepted attempt after it |
| "The PIN is MAC-derived" | The named algorithm, the candidate it produced from the in-scope BSSID, and its validation record |
| "Disabling WPS did not work" | Post-remediation survey capture plus the association-check record |
| "Not recovered" | Budget record: attempts, measured rate, elapsed time, patterns tried, and the projection at the measured rate |

## Tooling

> [!TIP]
> Tooling is described by role and concept. Pin and record versions in evidence; WPS behaviour in tools and targets both change between releases. Install and verify tooling in your own lab environment; never assume a local path or a preinstalled binary.

| Role | Concept / representative tools | What it does in this skill |
| --- | --- | --- |
| Wireless survey | Monitor-mode survey tooling that decodes the WPS information element | Builds the Phase 1 inventory: WPS version, methods, locked state, vendor and model hints per BSSID |
| Packet capture | 802.11 monitor-mode capture with WPS/EAP dissection | Proves exchange content (M1–M8), preserves M1–M3 for offline work, and documents lockout behaviour |
| Online PIN attack | Reaver-style tooling | Drives the split-half online brute force, reports per-attempt results, and exposes rate and lockout behaviour |
| Online PIN attack (alternative) | Bully-style tooling | A second implementation for cross-checking results when one tool’s exchange handling misbehaves against a specific AP |
| Offline Pixie Dust recovery | Pixiewps-style tooling | Takes the captured PKE, PKR, nonces, and E-Hash values and tests the known weak-generation patterns offline |
| Integrated workflow | WPS-focused orchestration in general wireless suites | Chains survey, Pixie Dust capture, and online attempts; useful in the lab, provided each stage’s output is still recorded separately |
| Validation client | A standard supplicant / registrar client on a test device | Performs the single authorized Phase 6 proof exchange or association |
| Lab access point | A configurable AP or router with WPS controls and logging | Rehearsal target for calibrating tools, rates, and lockout expectations before site work |

Tooling notes:

- **Reaver concepts** — the classic online implementation. Understand its attempt sequencing (first half, then second), its session save/restore behaviour for long runs, and its output signals for lockout detection. A resumed session against a different BSSID invalidates the run; keep one session store per target.
- **Bully concepts** — an alternative online implementation with different exchange handling and randomization. When Reaver-style tooling stalls against a particular AP, cross-checking with a second implementation distinguishes a tool defect from genuine target resistance.
- **Pixiewps concepts** — the offline stage is only as good as its inputs. Feed it values transcribed from a verified capture, select the pattern mode appropriate to the suspected family, and record which modes were run. Guessing at inputs produces confident-looking failures that mean nothing.
- **Adapter requirements** — the test adapter must support monitor mode for survey and capture, and packet injection / managed association for the online exchange, on the target’s band and channel width. Verify both in the lab; an adapter that surveys well may still fail the registrar exchange.
- **Capture discipline** — start the capture before the first association of any phase and stop it after the result. The capture is the primary evidence that the exchange, the lockout, or the recovery happened as reported.
- **Rate honesty** — tools display optimistic progress estimates. Report the rate you measured from timestamps in your own log, not the tool’s projection.

## Evidence & reporting

Use the chain **Evidence -> Finding -> Path** for every result, including negative results. A recovered PIN without its evidence chain is an anecdote; a failed run with a full measurement record is a useful finding.

### Evidence to collect

| Evidence item | Minimum content |
| --- | --- |
| Scope record | Permission artefact reference, target BSSIDs, windows, permitted techniques, attempt/time budgets, lockout acceptance |
| Survey baseline | Per-BSSID WPS inventory: version, methods, locked state, vendor/model hints, WPA configuration, timestamps |
| Exchange captures | Packet capture per active phase, with M1–M3 preserved for Pixie Dust and lockout transitions visible for online runs |
| Pixie Dust record | Capture reference, chipset/firmware hypothesis, patterns and modes tried, compute duration, candidate PIN if produced |
| Default PIN record | Candidate classes tried, source of each candidate, attempt count, result per candidate |
| Online run log | Attempts made, calibration rate, sustained rate, first-half result, lockout events with attempts-to-lock and duration, AP stability notes, budget outcome |
| Validation record | The single authorized proof: method used, result, and confirmation that the recovered PIN/passphrase were moved to the evidence vault |
| Retest record | Post-remediation survey and association-check results per target |

### Writing the finding

Each finding states:

1. **Evidence** — what was observed, with artefacts. Example shape: “Survey at 09:15 showed BSSID [redacted] advertising WPS 1.0 with the label PIN method and no locked state. A single captured exchange (ref C-02) matched the zero-nonce pattern offline in under a minute, producing a candidate PIN.”
2. **Finding** — the scoped conclusion. Example shape: “This access point’s WPS implementation generates predictable enrollee secrets, so its PIN — and therefore its WPA passphrase — can be recovered from one brief interaction, regardless of passphrase strength.”
3. **Path** — what an attacker does with it, stated plainly. Example shape: “Anyone within RF range captures one exchange, recovers the PIN offline, retrieves the current passphrase, and joins the network. Changing the passphrase does not help while the PIN stays valid; WPS must be disabled or the device replaced.”

### Reporting rules

- Never print a recovered PIN or passphrase in the report body, a ticket, or a slide. Reference the evidence vault entry. A report that leaks the credential recreates the vulnerability in a new system.
- Report measurements, not adjectives: attempts, rates, durations, lockout thresholds, and budgets, each with its target’s model and firmware.
- Separate the three families in findings. A Pixie Dust recovery, a lockout-free brute force, and a MAC-derived default PIN have different fixes and different urgencies; do not merge them into “WPS is weak”.
- State the persistence property when a PIN was recovered: the PIN survives passphrase changes on affected implementations, so the remediation is disabling WPS, not rotating the passphrase.
- Include negative and partial results with the same rigour: patterns tried, budget consumed, projected duration at the measured rate.
- Record availability impact honestly: lockouts triggered, reboots required, and any user-visible disruption during the window.

## Defence notes

Recommendations to offer the client, ordered by leverage:

- **Disable WPS entirely**, especially the PIN method, on every access point, extender, and printer. Verify the disable took effect (see the false-disable check in Phase 7); a settings toggle is not evidence.
- **Replace devices that cannot truly disable WPS.** Some models keep answering PIN attempts with WPS nominally off, and some have no firmware fix for Pixie Dust. For those, replacement is the remediation, not a settings change.
- **Prefer WPA3 or WPA2 with a long, random passphrase** once WPS is off. WPS bypasses passphrase strength completely, so passphrase improvements only count after the WPS path is closed.
- **If WPS must exist for a specific device**, restrict it to push-button mode if the firmware allows method-level control, keep the window short, and monitor for registrar attempts. Accept and document the residual risk explicitly.
- **Update firmware and track chipset advisories.** Pixie Dust susceptibility and lockout quality are firmware properties; an unpatched fleet drifts back into exposure as new patterns are published.
- **Change the PIN and the admin password where defaults exist** — while recognizing this is a partial measure. A changed PIN still falls to Pixie Dust or patient brute force if the PIN method stays enabled.
- **Detect WPS attacks**: alert on bursts of WPS registrar associations, repeated EAP failures from one source, WPS locked-state transitions, and any WPS activity on networks believed to have it disabled.
- **Segment anything that shipped with WPS**: IoT, printers, and extenders belong on a separate SSID/VLAN so a recovered credential for that segment does not become a credential for the main network. Extenders deserve special attention — they often keep WPS enabled after the main router is hardened.
- **Include WPS state in asset onboarding**: new and replacement APs are surveyed for WPS before deployment, not discovered during the next assessment.

## Common mistakes

- **Trusting the settings page.** Reporting “WPS disabled” from the admin UI without a beacon survey and an association check misses the false-disable defect entirely.
- **Testing the SSID instead of the BSSID.** Extenders and mesh nodes share SSIDs but run different firmware with different WPS behaviour. Every node is its own target.
- **Concluding “safe” from a failed Pixie Dust run.** One capture, possibly corrupt, against an incomplete pattern list proves very little. Re-capture cleanly and record the patterns tried.
- **Running brute force without a calibration step.** Unmeasured runs produce unreportable results and surprise lockouts that consume the whole window.
- **Tripping the lockout with default-PIN guesses.** Spend cheap attempts in a deliberate order inside a counted budget, or the lockout ends the test before the planned technique starts.
- **Trying to evade a lockout the client did not ask you to defeat.** Measuring the lockout is the finding. Rotating identities to defeat it changes the engagement’s meaning and its authorization.
- **Letting a run continue past its budget “because it was close”.** Budget discipline is what makes a negative result defensible. Stop, report the projection, and let the client decide on an extension.
- **Printing the recovered passphrase in the report.** The most common handling failure in WPS work. Vault it, reference it, destroy it on schedule.
- **Forgetting persistence in remediation advice.** Telling the client to “change the Wi-Fi password” after a PIN recovery leaves the actual hole open. The PIN must die with WPS disabled or the device replaced.
- **Ignoring extenders and printers.** The main router gets hardened; the extender rebroadcasting the same credentials keeps its PIN method alive.
- **Assuming WPA3 closes the issue.** Transitional modes and vendor WPS implementations on WPA3 networks behave inconsistently. Survey and test what is actually advertised.
- **Skipping the lab rehearsal.** WPS exchanges are timing- and driver-sensitive. Discovering your adapter cannot complete a registrar exchange on site wastes the authorized window.

## Deep dive: measurement, RF reality, and lockout taxonomy

> **The principle:** WPS results are measurements of one
> BSSID, one firmware, one RF position, and one attempt
> budget. Generalising any of the four without re-measuring
> is how WPS reports lose credibility.

### RF and adapter reality checks

Wireless testing fails physically before it fails logically.
Record and control these variables before interpreting any
exchange result:

| Variable | How it corrupts results | Control |
|---|---|---|
| Signal strength / distance | Retransmissions, malformed M3 captures, inconsistent NACK behaviour read as AP resistance | Record RSSI per phase; reposition and re-capture before concluding |
| Channel width and band | Adapter locked to 20 MHz or wrong band misses or garbles exchanges on wide/5 GHz BSSIDs | Fix channel and band per BSSID; survey both bands of dual-band units separately |
| Channel contention | Neighbouring networks on the same channel inflate attempt time and loss | Note channel utilisation from survey; calibration rate already includes it — say so |
| Adapter driver / firmware | Monitor mode works, injection/association fails or rate-limits silently | Lab rehearsal with the exact adapter proves the full registrar exchange before site work |
| AP load | A busy AP answers registrar attempts slowly or drops them under client load | Calibrate at a representative time; note client count if observable |
| Regulatory domain | Adapter refuses channels/power the AP uses | Confirm domain settings match the site before the window, in the lab |

A Pixie Dust negative from a capture taken at weak signal
is not a negative. Capture integrity — complete M1–M3,
hashes present, no truncation — is checked before leaving
the target, and the check is recorded.

### Lockout taxonomy: name the mechanism you measured

"Lockout" covers at least five different mechanisms, with
different security values and different retest recipes:

| Mechanism | Observable signature | Security value | Retest must show |
|---|---|---|---|
| Global attempt counter + timed lock | Locked flag in beacons after N failures; clears after T | Real rate limit if N small and T long; arithmetic decides | N, T, and projected full-space duration including lock waits |
| Per-registrar (per-MAC) lock | Lock applies to the tester's MAC; a different registrar identity is accepted | Weak against a determined attacker; still stops naive tooling | Whether scope authorised testing the per-MAC property at all — measuring it and evading it are different permissions |
| Progressive delay | Attempt rate decays without a hard lock | Equivalent to a lock if the integral of delay makes the space infeasible | Rate curve over attempts, not a single rate |
| Permanent lock until reboot/admin action | WPS stays locked; owner intervention required | Strong, but an availability hazard: anyone in RF range can deny enrolment | Owner recovery procedure documented; DoS implication reported |
| Crash / reboot under attempt load | AP restarts, clients drop | Not a control — a robustness defect | Availability observation; stop and notify per scope |

Projected duration arithmetic must include every term:

```text
attempts_worst      = 10,000 (first half) + 1,000 (second half)
attempt_time        = attempts / measured_rate
lock_waits          = floor(attempts / attempts_per_lock) * lock_seconds
projected_worst     = attempt_time + lock_waits
projected_average   = roughly half the attempt space, same lock term
                      scaled to attempts actually made
```

Report worst and average with the measured rate, the lock
threshold, and the lock duration that produced them. A
projection without its inputs is an opinion.

### PIN checksum and candidate hygiene

The eighth digit is a checksum of the first seven
(alternating weights 3 and 1, tens complement). Any
candidate generator, default-PIN list, or derived-PIN
algorithm output that fails checksum validation is
defective and wastes lockout budget. Validate candidates
offline before spending attempts:

```python
#!/usr/bin/env python3
"""Validate WPS PIN checksum and project online attack duration.

Usage:
  ./wps_math.py check 12345670
  ./wps_math.py project RATE_PER_SEC [LOCK_EVERY LOCK_SECONDS]
Example:
  ./wps_math.py project 0.21 100 300
"""

import sys

def checksum_digit(first_seven: str) -> int:
    total = 0
    for i, ch in enumerate(first_seven):
        digit = int(ch)
        total += digit * 3 if i % 2 == 0 else digit
    return (10 - (total % 10)) % 10

def valid_pin(pin: str) -> bool:
    return (len(pin) == 8 and pin.isdigit()
            and checksum_digit(pin[:7]) == int(pin[7]))

def project(rate: float, lock_every: int = 0,
            lock_seconds: float = 0.0) -> None:
    for label, attempts in (("worst", 11_000), ("average", 5_500)):
        attempt_time = attempts / rate
        waits = (attempts // lock_every) * lock_seconds \
            if lock_every else 0.0
        total_h = (attempt_time + waits) / 3600
        print(f"{label}: {attempts} attempts, "
              f"attempt time {attempt_time/3600:.1f} h, "
              f"lock waits {waits/3600:.1f} h, "
              f"total {total_h:.1f} h")

def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        pin = sys.argv[2]
        print(f"{pin}: {'valid checksum' if valid_pin(pin) else 'INVALID'}")
        return 0 if valid_pin(pin) else 1
    if len(sys.argv) in (3, 5) and sys.argv[1] == "project":
        rate = float(sys.argv[2])
        if len(sys.argv) == 5:
            project(rate, int(sys.argv[3]), float(sys.argv[4]))
        else:
            project(rate)
        return 0
    print(__doc__)
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
```

Note the weighting convention must match the specification
algorithm for the candidate class in use; if a vendor
derivation produces PINs your validator rejects yet the AP
accepts, the AP's behaviour is the evidence and the
discrepancy is recorded, not argued with.

### Chipset-family reasoning without folklore

Pixie Dust susceptibility is a property of specific SDK
random-number generation, not of brands. Discipline:

- Attribute by chipset/SDK family and firmware branch from
  inventory data and survey fields, never by logo alone;
  the same brand ships multiple chipsets across models.
- A pattern match offline is a candidate PIN until the
  single authorised validation exchange confirms it.
- A pattern non-match after a verified clean capture and
  the full known mode list is evidence of resistance to
  known patterns — worded exactly that way, with the mode
  list attached, because new patterns are published over
  time and the claim expires.
- Realtek-family captures have a documented tooling
  interaction with small-DH options in Reaver-style
  tooling; record the DH option used with every capture so
  a negative can be audited for that artefact.
- Firmware updates change RNG behaviour; a Pixie Dust
  verdict is dated and firmware-stamped, and retest after
  update requires a fresh capture, not a changelog reading.

### False-disable and settings-UI distrust, systematised

The settings page is a claim; the beacon is evidence; the
association attempt is proof. Verification ladder:

| Level | Check | What it proves |
|---|---|---|
| 1 | Admin UI shows WPS off | Owner intent only |
| 2 | Survey: no WPS element, or element without PIN methods, on every BSSID and band | Radio no longer advertises PIN enrolment |
| 3 | One authorised registrar association does not progress to PIN validation | Registrar path actually dead, not merely unadvertised |
| 4 | Repeat survey after reboot and after firmware update | Disable survives the events that resurrect defaults |

Report the level reached. "Disabled (level 2, association
check not authorised)" is an honest sentence; "disabled"
alone, from level 1, is the defect this skill exists to
catch. The same ladder applies to extenders, mesh nodes,
and printers rebroadcasting or joining the SSID — each
BSSID climbs it separately.

### Detection engineering for owners

What an owner can actually detect, by telemetry source:

| Source | Signal | False-positive shape |
|---|---|---|
| AP / controller logs | Repeated WPS registrar associations, EAP failure bursts, locked-state transitions | Legitimate enrolment attempts by users; rare and usually successful quickly |
| Wireless IDS / survey | WPS element present where policy says absent; unknown BSSID advertising the SSID with PIN methods | Neighbour networks — scope by BSSID inventory, not SSID |
| DHCP / NAC | New client joining shortly after WPS activity | Normal device churn; correlate by time and segment |
| Asset inventory diff | Extender/printer BSSID not in inventory, or firmware drift | Replacement hardware not yet registered — a process signal worth having |

Pixie Dust itself is effectively undetectable owner-side:
one exchange resembles a failed join. The control is
prevention (PIN method dead, verified at level 3) plus
inventory discipline, and the report should say so plainly
instead of promising detection that physics does not allow.

### Migration path: Easy Connect / DPP and WPA3, honestly

Wi-Fi Easy Connect (Device Provisioning Protocol) is the
Wi-Fi Alliance successor onboarding system, and WPA3
certification does not include WPS PIN enrolment. Neither
fact remediates an installed AP by itself:

- A WPA3-capable AP in WPA2/WPA3 transition mode may still
  run WPS code paths; survey decides per BSSID.
- DPP support on new hardware helps only when the fleet
  actually turns over and legacy nodes are retired;
  extenders are where fleets fail to turn over.
- Procurement language that works: require PIN-method WPS
  absent or verifiably disableable at ladder level 3,
  require firmware update commitment, and survey on
  arrival. A datasheet checkbox is level 1 evidence.

### Budget-setting worked arithmetic

Set the online budget from the decision the client must
make, not from tool defaults. Three common decisions and
the budget each actually needs:

| Decision | Sufficient budget | Report wording at budget end |
|---|---|---|
| "Is lockout present at all?" | Calibration run plus attempts until first lock or a few hundred attempts | Threshold and duration measured, or "no lock observed within N attempts" |
| "Could a patient attacker recover this PIN?" | Calibration rate plus lock behaviour; full-space projection computed, run itself may stop early | Projected worst/average duration with inputs shown |
| "Is this PIN recoverable in our window?" | Full run to recovery or the agreed wall-clock cap | Recovered and validated once, or not recovered within cap with projection |

Stopping early with a defensible projection is a complete
result for the first two decisions. Burning the whole
window to convert a projection into a recovery the client
did not ask for spends lockout risk and goodwill for no
decision value — and if the run does recover the PIN, the
credential-handling and persistence reporting duties in
this skill apply in full, which the scope must have priced
in advance.

## Self-check

Before closing an engagement using this skill, confirm each item:

- [ ] Authorization, target BSSIDs, windows, budgets, and lockout acceptance were recorded before any active step.
- [ ] A passive survey baseline exists for every target, including WPS version, methods, and locked state.
- [ ] Owner claims about WPS being disabled were verified against beacons, not accepted from the settings UI.
- [ ] Pixie Dust was attempted with a verified clean M1–M3 capture, and every pattern/mode tried is listed for negative results.
- [ ] Default and derived PIN checks used only in-scope target data and were counted against the lockout budget.
- [ ] Online brute force was calibrated, measured, and stopped at its budget or at a lockout, with attempts, rate, and duration recorded.
- [ ] No lockout evasion was performed beyond what the engagement explicitly authorized.
- [ ] Recovery was validated exactly once by the pre-agreed proof method.
- [ ] Recovered PINs and passphrases went only to the encrypted evidence vault and appear nowhere in the report body.
- [ ] Findings separate Pixie Dust, online brute force, and default PIN results, and each follows Evidence -> Finding -> Path.
- [ ] Persistence is stated wherever a PIN was recovered, and remediation advice kills the PIN rather than only rotating the passphrase.
- [ ] Availability impact (lockouts, reboots, disruption) is reported honestly.
- [ ] A retest recipe covering the false-disable check was left with the client.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Credibility order used for this file: (1) Wi-Fi Alliance specification history and CERT/CC notes, (2) the original researcher disclosures (Viehbock 2011, Bongard 2014), (3) reference tool documentation (Reaver, Bully, pixiewps), (4) vendor support documentation for current defaults, (5) practitioner knowledge bases as procedure indexes only.

- Stefan Viehbock, "Brute forcing Wi-Fi Protected Setup" (December 2011) — the split-validation design error.
- CERT/CC Vulnerability Note VU#723755 (WPS PIN design flaw); US-CERT guidance to disable WPS PIN.
- Dominique Bongard, Pixie Dust disclosure (2014) — weak E-S1 / E-S2 generation in affected chipset SDKs.
- pixiewps project documentation (wiire-a / pixiewps) — offline modes and chipset-family pattern descriptions.
- Reaver and Bully project documentation (Tactical Network Solutions lineage and community maintenance) — online split-half sequencing, session handling, and lockout signals.
- Wi-Fi Alliance, Wi-Fi Protected Setup specification history (2007 onward) and Wi-Fi Easy Connect / Device Provisioning Protocol introduction (2018) — the successor onboarding system.
- Wi-Fi Alliance, WPA3 programme materials (2018 onward) — WPS is not part of WPA3; transition-mode behaviour is implementation territory.
- Vendor and platform records consulted for current-defaults verification: Android WPS deprecation / removal notes, Apple platform history (no WPS client support), and consumer-router vendor support pages documenting WPS controls (including NETGEAR, TP-Link, ASUS support documentation classes).
- CISA / NSA "Best Practices for Securing Your Home Network" (2023) and CISA router-security guidance — WPS disabled (at minimum the PIN method) as standing advice.
- MITRE ATT&CK: T1110 (Brute Force), T1669 (Wi-Fi Networks), T1557 (Adversary-in-the-Middle, cited as adjacency only).
- HackTricks, WPS methodology pages — practitioner procedure index only; no vulnerability claim in this file rests on it.
- NVD record for CVE-2011-5053 (WPS PIN) — cross-check for the VU#723755 design-flaw record.
- Wi-Fi Alliance, WPA2 / WPA3 transition-mode guidance — basis for the transition-mode verification rows.

Annotated primary links for the entries above:

- CERT/CC — Vulnerability Note VU#723755, *WiFi Protected
  Setup (WPS) PIN brute force vulnerability* (2011,
  revised 2012): split-validation design flaw, 11,000
  attempt arithmetic, disable-WPS workaround, CVE-2011-5053.
  https://www.kb.cert.org/vuls/id/723755
- Stefan Viehböck — *Brute forcing Wi-Fi Protected Setup*
  (December 2011): original disclosure of the PIN
  split-validation error.
- Dominique Bongard — Pixie Dust disclosure (2014): weak
  E-S1/E-S2 generation in affected chipset SDKs; see the
  pixiewps project for the maintained implementation and
  chipset-family pattern descriptions.
  https://github.com/wiire/pixiewps
- Reaver (t6x community fork) — project documentation:
  online split-half sequencing, `-K`/`--pixie-dust`
  offline mode, `-g` max attempts, delay and lock-delay
  options, wash survey usage.
  https://github.com/t6x/reaver-wps-fork-t6x
- Wi-Fi Alliance — Wi-Fi Easy Connect (Device Provisioning
  Protocol) and WPA3 programme materials: successor
  onboarding system; WPS PIN is not part of WPA3.
  https://www.wi-fi.org/discover-wi-fi/wi-fi-easy-connect
- CISA/NSA — *Best Practices for Securing Your Home
  Network* (2023): WPS disabled as standing guidance.
  https://www.cisa.gov/resources-tools/resources/best-practices-securing-your-home-network
- MITRE ATT&CK — T1110 *Brute Force* framing for the
  online PIN attack. https://attack.mitre.org/techniques/T1110/
- NVD — CVE-2011-5053 record, cross-check for VU#723755.
  https://nvd.nist.gov/vuln/detail/CVE-2011-5053


---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-wps - WPS attack planner and PIN workflow.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_wps.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py wps --help
```

Sinopsis: `usage: offensive_wps [-h] --bssid BSSID [--iface IFACE] [--channel CHANNEL] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py wps --bssid 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py wps --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--bssid BSSID` | — |
| `--iface IFACE` | — |
| `--channel CHANNEL` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
