---
name: offensive-wps
description: Assess Wi-Fi Protected Setup implementations for Pixie Dust, online PIN brute-force, and vendor default PIN flaws during authorized wireless testing.
---

# WPS Attacks
Authorized methodology for testing Wi-Fi Protected Setup — Pixie Dust offline recovery, online PIN brute force, and vendor default PINs — in lab and owned networks only.

## Overview

Wi-Fi Protected Setup (WPS) was designed to make adding devices to a WPA/WPA2 network easy: press a button, enter a short PIN, or tap an NFC tag, and the device receives the real network credentials without the user typing a long passphrase. That convenience is the vulnerability. WPS adds a second, much weaker authentication path alongside the main WPA passphrase, and an attacker only needs to break the weaker path to recover the stronger credential.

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

Record target, scope, and permission BEFORE any active step. An online PIN attempt sequence is an active attack pattern in any log; Pixie Dust requires only one exchange but obtaining that exchange is still active association with the target.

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

## Tooling

Tooling is described by role and concept. Pin and record versions in evidence; WPS behaviour in tools and targets both change between releases. Install and verify tooling in your own lab environment; never assume a local path or a preinstalled binary.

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
