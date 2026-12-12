---
name: keyfob-telematics
description: Assess key fob, passive entry, digital key and connected-car telematics security on owned vehicles, covering relay, rolling-code and backend API risks with lab methodology.
---

# Key Fob & Telematics

Assess vehicle access and connected-car platforms end to end: the radio link at the door handle, the credential inside the fob or phone, and the cloud API that can unlock the car from another continent.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Vehicle access is not one system. It is a stack of systems built in different
decades, often fitted to the same vehicle at the same time, and each layer
fails in a different way.

> **The principle:** An assessor who treats "the key" as a single thing will test the wrong layer and report the wrong conclusion.

| Layer | What it is | Typical carrier | Trust decision it makes |
|---|---|---|---|
| Mechanical key | Cut blade, steering lock | Physical contact | Possession of the cut pattern |
| Transponder immobiliser | LF challenge-response chip in the key head | 125 kHz / 134 kHz LF | Cryptographic response at start |
| Remote keyless entry (RKE) | Button-press fob, one-way transmission | 315 MHz / 433.92 MHz / 868 MHz UHF | Rolling code is fresh and authentic |
| Passive entry / passive start (PEPS, PKES) | Hands-free unlock and start | LF wake-up plus UHF response; BLE on newer designs | Responding key is physically near |
| Phone-as-key (proprietary) | OEM app as the key | BLE, sometimes NFC | Phone is near and holds a valid credential |
| Digital Key (CCC) | Standardised phone / watch key | BLE for authentication, UWB for ranging, NFC fallback | Authenticated key is within a measured distance |
| Telematics remote services | Cloud command to the vehicle | Cellular via telematics control unit (TCU) | Backend authorises this account for this vehicle |
| Dealer / service access | Diagnostic and key-programming path | OBD-II, OEM diagnostic protocols | Tool and operator are authorised to add keys |

Three facts organise everything else in this skill:

- Relay attacks defeat proximity assumptions, not cryptography. The response
  the vehicle receives is genuine, produced by the real key. Nothing is
  forged, decrypted or guessed.
- Rolling codes defeat naive replay, not capture-and-withhold. A code the
  receiver has never seen remains valid in many designs, which is the gap
  published RollJam-class and RollBack-class research exploits.
- Backend authorisation failures defeat distance entirely. A broken
  object-level authorisation flaw in a telematics API can expose location,
  unlock or start functions for a vehicle the caller does not own, with no
  radio work at all.

Scope of this skill:

| In scope | Out of scope here |
|---|---|
| RKE fob protocol classification (fixed, rolling, challenge-response) | In-vehicle bus exploitation after access is gained |
| PEPS / PKES proximity and relay-resistance assessment | Engine ECU tuning or immobiliser bypass product development |
| BLE phone-as-key proximity assessment | Infotainment application testing in depth |
| CCC Digital Key pairing, sharing and revocation review | Charging infrastructure (EVSE) protocol testing |
| Telematics backend and mobile-app API assessment | Fleet telematics privacy programme design |
| Key provisioning, additional-key and revocation lifecycle | Insurance fraud investigation |
| Countermeasure verification (UWB, motion-sensing fob, PIN-to-drive) | Theft tooling for use against vehicles not owned by the tester |

Governing frameworks the assessor should know by name:

| Framework | What it contributes |
|---|---|
| ISO/SAE 21434:2021 | Cybersecurity engineering lifecycle; Clause 15 defines TARA |
| UNECE Regulation No. 155 (UN R155) | Cybersecurity Management System (CSMS) required for type approval in adopting markets |
| UNECE Regulation No. 156 (UN R156) | Software Update Management System (SUMS) for OTA updates |
| Car Connectivity Consortium (CCC) Digital Key | Standardised digital key architecture, Releases 1.0 to 4.x |
| IEEE 802.15.4z | UWB secure ranging amendment (scrambled timestamp sequence) |
| FiRa Consortium specifications | UWB ranging interoperability profiles used by CCC implementations |
| Bluetooth Core Specification | BLE link layer, GATT, and Channel Sounding (Bluetooth 6.0 feature) |
| OWASP API Security Top 10 (2023) | Backend risk taxonomy; API1 is Broken Object Level Authorization |
| OWASP Mobile Application Security (MAS) | Mobile app testing methodology for the companion app |
| ENISA / national guidance on connected vehicles | Threat landscape context for reporting |

Terminology discipline matters in reports. Use these terms exactly:

| Term | Correct meaning | Common misuse to avoid |
|---|---|---|
| RKE | One-way, button-initiated remote entry | Calling passive entry "RKE" |
| PEPS / PKES | Passive entry and passive start; no button press needed | Treating it as identical to RKE risk |
| Relay attack | Forwarding a genuine exchange between distant endpoints | Calling it "cloning" or "signal boosting" alone |
| Replay attack | Re-sending a previously captured message | Calling every radio attack a replay |
| RollJam-class attack | Jam, capture, withhold and later use an unused rolling code (published research, DEF CON 23, 2015) | Presenting it as breaking the cipher |
| RollBack-class attack | Replaying a captured sequence in a defined order to resynchronise / roll back receiver state (Black Hat USA 2022 research) | Conflating it with RollJam; the mechanisms differ |
| Distance bounding | Protocol that derives an upper bound on distance from round-trip timing | Calling RSSI thresholding "distance bounding" |
| Secure ranging | Distance measurement with cryptographic protection of the ranging exchange | Any UWB use, including unprotected ranging modes |
| BOLA | Broken Object Level Authorization (OWASP API1:2023) | Using "IDOR" and "BOLA" interchangeably without noting the mapping |
| TCU | Telematics control unit; the vehicle's cellular-connected module | Confusing the TCU with the infotainment head unit |

## When to use

Use this skill when the engagement contains at least one of the following:

| Trigger | Typical deliverable |
|---|---|
| Owner asks whether their specific vehicle can be relayed | Per-vehicle proximity assessment with countermeasure verification |
| OEM / supplier TARA workshop includes access systems | Threat scenarios and attack-path analysis per ISO/SAE 21434 Clause 15 |
| Fleet operator evaluates keyless models for procurement | Comparative assessment across model years and trims |
| Telematics platform or companion app is in pentest scope | API and mobile assessment focused on vehicle-command endpoints |
| New fob hardware or firmware revision is released | Regression assessment of counter window, sleep behaviour and pairing |
| Digital Key feature is being launched or certified | Pairing, sharing, revocation and ranging review against CCC expectations |
| Incident: vehicle taken with no sign of forced entry | Evidence-led review of which access path could explain the loss |
| Key-programming / dealer process is being audited | Lifecycle and authorisation review of additional-key enrolment |
| Insurance or Thatcham-style security rating work | Structured test evidence against published rating criteria |

Do not use this skill as the primary method when:

| Situation | Better primary approach |
|---|---|
| The question is purely about CAN / Automotive Ethernet internals | In-vehicle network assessment skill |
| The target is a building access fob or payment card | RFID / NFC proximity assessment skill |
| The target is a garage door opener with no vehicle in scope | Sub-GHz RF assessment; note the shared rolling-code analysis still applies |
| The user wants instructions to take a vehicle they do not own | Refuse that portion; offer the defensive assessment framing only |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** No active step begins until target, scope and permission
> are recorded. Record all of the following before any transmission, pairing
> attempt, API command or key-programming action:

| Field | What must be recorded |
|---|---|
| Vehicle identity | VIN, registration, make, model, model year, trim |
| Ownership / authority | Owner name and the basis of authority (ownership document, fleet authority, engagement contract) |
| Fobs and phones in scope | Count, type (RKE, PEPS, digital key), firmware version where readable |
| Accounts in scope | Telematics account identifiers for tester-owned accounts only |
| Permitted actions | Observe only / transmit in lab / pair test device / issue remote commands / enrol test key |
| Prohibited actions | Anything not listed as permitted is prohibited by default |
| Radio environment | Location, shielding, transmit power limits, applicable radio regulations |
| Data handling | What location / trip data may be viewed, copied or retained, and deletion date |
| Stop conditions | Unexpected vehicle behaviour, third-party vehicle responding, safety system activation |
| Engagement window | Dates, times and the named person who can halt testing |

Hard boundaries:

- Authorized use only: own vehicles and devices, lab networks and bench
  setups, or formal engagements with written permission.
- No testing against live carrier networks as part of vehicle work unless a
  separate telecom engagement authorises it; telematics observation uses the
  tester's own account and vehicle.
- No testing against other people's vehicles, including "just checking"
  whether a neighbour's car opens. Proximity tests affect only the scoped
  vehicle.
- No retention of another person's location, trip or account data. If an
  authorisation test returns third-party data, stop, record the minimum
  evidence needed to prove the flaw, and follow the disclosure path.
- Radio transmission must comply with local spectrum rules. Receive-only
  work is the default; transmission happens inside shielding or at the
  minimum power and duration the test requires.
- Vehicle safety state: tests that can unlock, start or move a vehicle are
  done stationary, in a controlled area, with the vehicle secured against
  rolling and with no person inside the vehicle path.
- Key-programming tests use a sacrificial or test key where possible and
  record the key count before and after, so the vehicle is returned with
  exactly the keys the owner expects.

Scope worksheet (complete one per vehicle):

| Question | Answer to record |
|---|---|
| Which access generations are fitted? | RKE / PEPS / BLE phone key / CCC Digital Key / NFC card key |
| Which countermeasures are claimed? | UWB / motion-sensing fob / PIN-to-drive / passive entry disable option |
| Which countermeasures are verified, and how? | Test reference for each claim |
| Is a telematics subscription active? | Yes / no; account holder; features enabled |
| Is the companion app in scope? | App name, version, platform, tester account |
| Are dealer / OBD key paths in scope? | Yes / no; tool and operator constraints |
| What is the restoration state? | Keys, accounts, settings and pairings as found |

## Workflow

1. Intake and authorization
   - Complete the authorization gate and scope worksheet above.
   - Photograph the vehicle, fobs and key count as found.
   - Record fob part numbers and any FCC ID / IC identifiers printed on the
     fob casing; these identify the radio design through public filings.
2. Architecture mapping (passive, no transmission)
   - Identify each access layer fitted, from the owner's manual, OEM
     documentation and physical inspection.
   - Map the credential lifecycle: manufacture, dealer delivery, owner
     pairing, additional key, lost-key revocation, ownership transfer, end
     of life.
   - Map the telematics data flow: vehicle TCU, OEM backend, mobile app,
     third-party integrations (insurance, fleet, charging, voice assistants).
3. Radio survey (receive only)
   - Confirm operating frequencies and modulation by observation in a
     shielded or controlled environment.
   - Classify the RKE design: fixed code, rolling code or challenge-response,
     from multiple captured presses of the tester's own fob.
   - Record LF wake-up behaviour for PEPS: which actions trigger a wake-up
     (handle touch, button, approach) and the observed timing.
4. Proximity and relay-resistance assessment (scoped vehicle only)
   - Establish the baseline: at what distance and orientation does normal
     passive entry succeed and fail, fob awake and fob asleep?
   - Verify each claimed countermeasure directly (see Techniques), rather
     than accepting the brochure claim.
   - Document negative results with the same care as positive results;
     "did not relay under these conditions" is a bounded claim, not a
     guarantee.
5. Rolling-code behaviour assessment (own fob, controlled)
   - Analyse counter behaviour from the tester's own captures: monotonicity,
     acceptance window behaviour observable without attacking a third party,
     and desynchronisation / resynchronisation behaviour.
   - Review published research applicability (RollJam-class, RollBack-class,
     KeeLoq cryptanalysis history) against the identified chip / protocol
     family, and state applicability as confirmed, plausible or excluded,
     with reasoning.
6. Digital key and phone-as-key assessment
   - Walk the full lifecycle with tester devices: owner pairing, sharing,
     share limits (time, count, feature restrictions), revocation, phone
     loss flow, battery-depleted (power reserve) behaviour.
   - Verify which radio decides access: BLE presence alone, or BLE
     authentication gated by UWB ranging, and whether any fallback path
     bypasses ranging.
7. Telematics backend and app assessment
   - Inventory API endpoints exercised by the app for the tester's own
     account and vehicle.
   - Test authorisation per object and per function with two tester-owned
     accounts and, where owned, two vehicles (see Techniques).
   - Review token lifecycle, session handling, PIN / biometric step-up for
     sensitive commands, and command audit logging visible to the owner.
8. Key lifecycle and service-path review
   - Review additional-key enrolment and lost-key deletion as documented and,
     where authorised, as performed with a test key.
   - Review ownership-transfer: does the previous owner's account, app,
     digital keys and telematics access actually end?
9. Countermeasure and configuration hardening
   - Apply owner-level settings: disable passive entry where offered, enable
     PIN-to-drive where offered, set fob sleep behaviour, review app sharing.
   - Re-test after each change to confirm the setting changes behaviour.
10. Evidence assembly and reporting
    - Build Evidence -> Finding -> Path chains (see Evidence & reporting).
    - Separate confirmed observations, vendor claims and research-based
      inference into different sentences; never blend them.
11. Restoration and close-out
    - Remove test pairings, test keys, test shares and test accounts.
    - Restore settings to the owner's chosen state, not merely the as-found
      state, and record the final state.
    - Confirm key count and account access list with the owner present.

Phase exit criteria:

| Phase | Exit criterion |
|---|---|
| Intake | Authorization record complete; stop conditions agreed |
| Mapping | Every fitted access layer listed; unknowns marked as unknowns |
| Radio survey | Frequencies and protocol family identified from observation |
| Proximity | Baseline and each countermeasure claim tested or marked untestable with reason |
| Backend | Two-account authorisation matrix completed for in-scope endpoints |
| Close-out | Restoration verified with owner; evidence pack indexed |

## Techniques

### Access architecture reference

| System | Wake / trigger | Response channel | Proximity evidence | Primary weakness class |
|---|---|---|---|---|
| RKE (fixed code) | Button press | UHF, one-way | None | Trivial replay; small code space on DIP-switch designs |
| RKE (rolling code) | Button press | UHF, one-way | None | Capture-and-withhold; resync abuse; weak cipher history |
| RKE (challenge-response fob) | Button press | UHF, two-way on newer fobs | None by itself | Implementation and key-management flaws |
| PEPS / PKES (LF + UHF) | Handle sensor / approach | LF challenge down, UHF response up | LF field strength / RSSI inference | Relay of the LF challenge; one-way relay often sufficient |
| PEPS (LF + LF transponder) | Handle sensor | LF both ways at short range | LF field presence | Relay with LF extension; range extension of excitation |
| BLE phone-as-key | BLE advertisement / connection | BLE GATT exchange | BLE RSSI, sometimes latency checks | Link-layer BLE relay; RSSI is not distance |
| CCC Digital Key R3+ | BLE discovery and authentication | BLE, then UWB ranging session | UWB time-of-flight secure ranging | Downgrade / fallback paths; backend and sharing flaws |
| NFC card / phone key | Tap on reader | NFC at 13.56 MHz | Centimetre-scale field presence | Credential theft / loss; reader placement attacks are limited by range |
| Telematics remote unlock | App / API command | Cellular to TCU | Account authorisation only | BOLA, broken authentication, token theft |

### PEPS exchange, step by step (LF + UHF design)

| Step | Emitter | Content (conceptual) | Assessment note |
|---|---|---|---|
| 1 | Vehicle | Periodic or handle-triggered LF wake-up pattern | Is wake-up triggered only by plausible user action? |
| 2 | Fob | Wake acknowledgement on UHF | Does a sleeping (motionless) fob answer at all? |
| 3 | Vehicle | LF challenge with vehicle identifier | Is the challenge fresh per attempt? |
| 4 | Fob | UHF cryptographic response | Response proves key possession, not key proximity |
| 5 | Vehicle | Unlock decision; separate interior check for start | Entry and start are separate decisions; test both |
| 6 | Vehicle | Immobiliser transponder check at start | Start authorisation may use a different credential path |

Key published result (Francillon, Danev and Capkun, NDSS 2011): wired and
wireless physical-layer relays entered and started 10 car models from 8
manufacturers; relays were independent of modulation, protocol and the
presence of strong authentication and encryption; relaying in one direction
only (car to key) was sufficient in their tests; the key could be excited
from up to 8 metres and the true car-to-key distance reached 50 metres,
non-line-of-sight. Assessors cite this as the baseline demonstration that
proximity inference from LF field presence is not distance measurement.

### Relay attack classes (assessment taxonomy)

| Class | Mechanism | Latency added | What defeats it | Source anchor |
|---|---|---|---|---|
| Analogue amplify-and-forward (LF) | Amplify and re-radiate the LF field at a distance | Very low | True distance bounding; fob sleep reduces exposure window | Francillon et al., NDSS 2011 |
| Digital physical-layer relay | Sample and regenerate the physical layer | Low | Distance bounding with tight timing | Francillon et al., NDSS 2011 |
| Two-device over-the-air relay | Convert between bands / links between two relay nodes | Low to moderate | UWB secure ranging; disabling passive entry | ADAC test programme (since 2016) |
| BLE GATT-level relay | Relay at application / GATT layer | Higher; often caught by latency checks | Latency bounding can help here, unlike link-layer relay | NCC Group BLE relay research, 2022 |
| BLE link-layer relay | Forward link-layer PDUs within a connection event; relays encrypted links and parameter changes | As little as about 8 ms extra in NCC Group tests | UWB ranging; requiring user interaction; not latency or link encryption alone | NCC Group advisory on Tesla Model 3 / Model Y, May 2022 |
| Backend "relay" (no radio) | Stolen or mis-authorised API session issues the command | Not applicable | Authorisation, step-up authentication, owner-visible audit log | OWASP API Security Top 10, 2023 |

NCC Group result, stated precisely: on a 2020 Tesla Model 3 running vehicle
software v11.0 (2022.8.2) with Tesla iOS app 4.6.1-891, their link-layer BLE
relay unlocked and operated the vehicle while the iPhone was outside BLE
range (about 25 metres phone-to-car in reporting, vehicle-side relay within
about 3 metres of the vehicle). Their stated conclusion generalises beyond
Tesla: neither GATT response latency nor link-layer encryption is, by
itself, evidence that no relay is in progress. Tesla's response, as reported,
was that relay attacks are a known limitation of the passive entry system.
Assessors must not over-claim the reverse either: the result applies to
BLE-proximity designs without secure ranging, not to UWB-gated designs.

### ADAC programme: how to use fleet-scale evidence

| Fact (as published by ADAC and secondary reporting) | Assessment use |
|---|---|
| ADAC has tested keyless models with range extenders since 2016; reporting in 2026 describes more than 850 models tested | Use as population context, never as a verdict on the specific vehicle in scope |
| In 2019 reporting of 237 models, only three models (Jaguar Land Rover) fully resisted in that round | Historical baseline showing how rare resistance was before UWB adoption |
| 2026 reporting describes roughly 70 percent of tested cars as better protected than a decade earlier, with roughly three in ten still able to be opened / driven in their tests | Shows improvement is real but incomplete; model year and trim decide |
| ADAC reports vehicles with UWB keys did not respond to its range extender in its tests | Supports UWB as the strongest published countermeasure, bounded by "in ADAC's tests" |
| ADAC rates motion-sensor fobs as weaker than UWB; sleep delays vary by maker (Thatcham reporting noted examples from about 1-2 minutes to 15-30 minutes) | Test the actual sleep delay; do not assume a standard value |

Contradiction handling: secondary sources disagree on ADAC percentages
because they cite different test rounds and different denominators (opened
only vs opened and started). In reports, cite the round, the date and the
exact outcome counted, or omit the percentage and use the qualitative
finding. Never merge figures from different rounds into one statistic.

### Distance bounding and secure ranging

| Property | RSSI / field-strength inference | LF presence inference | UWB secure ranging (IEEE 802.15.4z) | Bluetooth Channel Sounding |
|---|---|---|---|---|
| Physical quantity | Received power | Field coupling | Time of flight of UWB pulses | Phase-based ranging plus RTT (Bluetooth 6.0) |
| Distance quality | Poor; varies with orientation, body, environment | Coarse; field can be relayed / extended | Centimetre-scale in CCC / FiRa profiles | Decimetre-scale in published profiles |
| Relay effect | Relay makes signal appear strong | Relay delivers the field remotely | Relay adds delay, which reads as extra distance | Relay disturbs phase / timing consistency |
| Cryptographic protection | None inherent | None inherent | Scrambled timestamp sequence (STS) bound to session keys | Secured modes defined in the Bluetooth specification |
| Deployment | Legacy BLE / UHF designs | Classic PEPS | CCC Digital Key R3+, UWB fobs from several OEMs since about 2018-2019 | Emerging; verify per device and firmware |

Distance-bounding principle (state it this way in reports): the verifier
times a challenge-response exchange at a resolution where light travels
about 15 centimetres per nanosecond of round-trip time, so any relay delay
converts directly into apparent extra distance. The bound is an upper bound
on distance, and it holds only when the responder's processing delay is
fixed, known and cryptographically protected against early-reply manipulation
-- which is why protected ranging modes (STS in 802.15.4z) matter, and why
"has UWB hardware" is not the same claim as "performs secure ranging for
the unlock decision".

Verification checks for a UWB claim:

| Check | Pass evidence | Fail / concern evidence |
|---|---|---|
| Ranging gates unlock | Unlock fails when authenticated key is beyond the configured range, even with a strong BLE connection | Unlock succeeds on BLE presence with UWB anchors disabled / obstructed |
| Ranging gates start separately | Interior localisation distinguishes inside vs outside the cabin | A key outside an open window authorises start |
| No silent fallback | With UWB unavailable, system falls back to NFC tap or explicit user action, not to RSSI | Behaviour silently reverts to BLE RSSI proximity |
| Multiple anchors | Vehicle localises (which door / inside-outside), not just nearest-anchor distance | Single-anchor distance only, no zone decision |
| Secure mode | Documentation or test evidence of 802.15.4z secure ranging (STS), not ranging-only mode | Vendor cannot state the ranging mode used |

### Motion-sensing fob assessment

| Step | Method | Record |
|---|---|---|
| 1 | Place the fob completely still, scoped vehicle within passive range via a helper position, wait and test handle at intervals | Time from stillness to non-response (sleep delay) |
| 2 | Disturb the fob minimally (small vibration) and re-test | Whether trivial vibration wakes it |
| 3 | Carry the fob normally in a pocket, walk away and return | Whether normal carry keeps it awake (expected: yes) |
| 4 | Repeat after fob firmware / battery change if applicable | Whether behaviour changed |
| 5 | Check owner documentation for the stated delay and any setting | Stated vs measured delay |

Interpretation rules:

- A sleeping fob narrows the relay window to periods of motion and the
  sleep-delay window after motion stops. It does not provide distance
  evidence while the fob is awake.
- ADAC's published position, reflected in reporting, is that motion-sensor
  protection is clearly weaker than UWB. Report it as a risk-reduction
  measure, not a relay fix.
- Follow-the-owner scenarios (fob awake in a pocket) are in scope for the
  threat discussion even when the overnight-relay scenario is mitigated.

### Rolling-code systems: protocol anatomy

| Element | KeeLoq Classic (Microchip, e.g. HCS301 family) | Notes for other families |
|---|---|---|
| Transmitted word | 66 bits in the classic description: 32-bit encrypted portion plus fixed portion with 28-bit serial number and status / button bits | Other vendors differ; identify the family before applying KeeLoq specifics |
| Encrypted portion contains | 16-bit synchronisation counter, discrimination bits, button bits | Counter behaviour is the assessment focus |
| Cipher | KeeLoq block cipher based on a non-linear feedback shift register (NLFSR), 32-bit block, 64-bit key, 528 rounds | Do not confuse the cipher with the radio modulation (ASK/OOK or FSK) |
| Receiver acceptance | Accepts counters ahead of the last seen value within a window; a small immediate window and a larger resynchronisation window are typical published KeeLoq behaviour (commonly described as about 16 counts immediate, with a much larger resync window) | Window sizes are implementation choices; verify per system where observable |
| Key derivation risk | Device keys are commonly derived from a manufacturer key and the serial number, so compromise of a manufacturer key has fleet-wide consequences in that design pattern | Bochum research (2008) demonstrated manufacturer-key extraction from a receiver by power analysis |

KeeLoq cryptanalysis history (cite as history, not as a current exploit claim):

| Year | Result | Research anchor |
|---|---|---|
| 2007 | Cryptanalytic attacks on KeeLoq using sliding / linear methods | Bogdanov cryptanalysis; COSIC (KU Leuven) and collaborators' attacks reported 2007 |
| 2008 | Complete break of KeeLoq-based RKE by side-channel (power) analysis, recovering keys from receiver and remote, including the manufacturer key in their setup | Ruhr University Bochum, Chair for Embedded Security, March 2008 |
| Later | Timer-based / AES-based successors (e.g. Ultimate KeeLoq descriptions using AES-128 and a time-driven counter) positioned as mitigations, including against capture-and-replay patterns | Vendor / specification descriptions; verify what the specific vehicle actually uses |

### RollJam-class research, presented as published analysis

Published facts: Samy Kamkar presented RollJam at DEF CON 23 (2015). The
device concept jammed the receiver while capturing the owner's first press,
captured the second press while replaying the first, and retained the
second, still-unused code for later use. Reporting at the time described a
build cost of roughly 30 US dollars using two radio modules, and testing
against KeeLoq and other rolling-code families across many vehicle brands
and some garage-door systems. Kamkar's published remediation direction was
expiring codes: codes that become invalid after a short time, not merely
after a later code is received.

Assessment framing (defensive and analytical only):

| Question the assessor answers | How it is answered without building an attack tool |
|---|---|
| Does this receiver invalidate codes by time or only by counter progression? | Vendor documentation, protocol family identification, and owner-observable behaviour (e.g. documented code expiry) |
| Is jamming detectable by the vehicle or visible to the owner? | Documented jamming detection features; owner experience of repeated failed presses is a weak signal, recorded as such |
| What is the acceptance window behaviour? | Specification / decoder documentation for the identified family |
| Has the OEM moved to challenge-response or expiring codes? | Model-year documentation and supplier information |

> [!WARNING]
> Do not present step-by-step construction or operation of jamming-and-capture
> equipment in assessment reports. The finding is the design property
> (codes remain valid until superseded; no expiry; wide acceptance window),
> not a replication diary.

### RollBack-class research, presented as published analysis

Published facts: researchers from CrySys Lab (Budapest University of
Technology and Economics) presented RollBack at Black Hat USA 2022.
Public reporting describes the core idea as replaying previously captured
valid signals in a specific sequence to cause the receiver to resynchronise
/ roll back its expected counter state, after which a captured code becomes
usable again; several vehicle models from multiple manufacturers were
reported as affected in their testing, and later third-party firmware
claims built on similar resynchronisation ideas should be treated as
unverified unless independently confirmed. Distinguish carefully:

| Property | RollJam-class | RollBack-class |
|---|---|---|
| Jamming required in the published design | Yes | No, in the published descriptions |
| Core abused property | Unused code stays valid | Resynchronisation logic accepts a replayed sequence that resets expected state |
| Number of captures | Two presses in the classic description | Varies by implementation; published descriptions use a small sequence of captured signals |
| Fix direction | Code expiry by time | Stricter resync rules: limit resync events, bind resync to physical presence / button patterns, log resync events |

Assessor action: identify whether the target's receiver family was named
in the RollBack research or vendor advisories, record the firmware /
hardware revision, and recommend the vendor's updated resynchronisation
policy as the remediation reference. Treat social-media firmware claims
(single-capture full emulation and similar) as leads to verify, never as
findings.

### Fixed-code and legacy designs

| Design | Identification cue | Risk statement |
|---|---|---|
| DIP-switch / fixed address remotes (legacy garage and gate) | Same decoded value on every press | Capture-once replay; small address space on old designs is brute-forceable in principle (Kamkar's OpenSesame work addressed fixed-code garage systems) |
| Fixed code with long random value | Same value every press, high entropy | Replay still works; entropy does not help a one-way fixed code |
| Learning-mode receivers | Receiver enrols new remotes by a learn procedure | The learn procedure's physical access requirements are the control; audit them |
| Aftermarket alarm / remote-start fobs | Separate fob or added module | Often weaker than the OEM system and can bypass OEM decisions; always inventory aftermarket additions (ADAC has flagged aftermarket keyless add-ons as easily bypassed in its reporting) |

### Immobiliser and transponder layer

| Item | Assessment point |
|---|---|
| Transponder type | Identify the transponder family from key documentation / specialist tooling on the tester's own key only |
| Challenge freshness | Modern transponders use challenge-response; legacy fixed-ID transponders only prove a copyable identifier |
| Start vs entry separation | A vehicle can be entered by one flaw and still not start, or vice versa; report the two outcomes separately, as ADAC does |
| Running-engine behaviour | Many designs check presence at start only; once running, the vehicle continues until switched off. State this as a design property where documented, not as a test to perform on public roads |
| Spare-key state | Count programmed keys; unknown extra keys are a finding in pre-owned vehicle assessments |

### CAN injection and post-access escalation (context, not method)

Public reporting and vendor advisories since 2023 have documented thefts
in which attackers accessed vehicle wiring (for example via a headlamp
connector on some models) and injected CAN messages that impersonated a
trusted ECU, in some cases to simulate a valid key state. The assessor's
job on an access engagement is limited and specific:

| Assessor task | Detail |
|---|---|
| Note exposed bus segments | Record which networks are reachable from externally accessible wiring, per OEM documentation and inspection |
| Check for gateway separation | Is the body / access domain separated from powertrain by a central gateway with message filtering? |
| Check SecOC deployment | AUTOSAR SecOC (secure onboard communication) authenticates critical frames on protected segments; record where the OEM states it is used |
| Report as architecture finding | Frame as "externally reachable segment can originate frames accepted as X" only when evidenced; do not develop injection tooling under a keyfob engagement |

### Telematics platform architecture

| Component | Role | Security-relevant property |
|---|---|---|
| TCU (telematics control unit) | Cellular modem, GNSS, vehicle interface | Holds vehicle identity credentials; receives remote commands |
| OEM backend / TSP (telematics service provider) | Account, vehicle registry, command routing | Authorisation decisions for every remote action live here |
| Mobile companion app | Owner interface | Token storage, API surface discovery, step-up prompts |
| Vehicle registry binding | VIN <-> account <-> vehicle credentials | Binding and transfer logic is the highest-value review target |
| Dealer / service systems | Diagnostics, key services, subscription activation | Privileged paths that can outrank owner controls |
| Third-party integrations | Insurance dongles / APIs, fleet platforms, smart-home links | Each integration is an additional authorisation domain |
| OTA update system | Firmware delivery to TCU and ECUs | Governed by UN R156 processes; signing and rollback protection are the review points |

### Telematics and backend API assessment

Authorisation test matrix (two tester-owned accounts, A and B; vehicles
owned by the tester or the engagement, VA and VB):

| Test | Request pattern (conceptual) | Expected result |
|---|---|---|
| Cross-account vehicle status | Account B's token requests VA's status / location object | Denied; no data; event logged |
| Cross-account command | Account B's token issues unlock / start for VA | Denied at authorisation, not merely hidden in the app UI |
| Identifier substitution | Replace VIN / vehicle ID / account ID in an otherwise valid request | Denied; identifiers are not authorisation |
| Function-level authorisation | Low-privilege / shared-access token calls an owner-only function (e.g. add user, change PIN) | Denied; role is enforced server-side |
| Shared-access scope | A time-limited shared user attempts commands outside the share scope | Denied outside scope and outside the time window |
| Revoked-token reuse | Token captured before logout / revocation is replayed after | Rejected; revocation is effective server-side |
| Enumeration resistance | Sequential VIN / ID requests | Rate-limited, uniform errors, alerting; no validity oracle |
| Step-up enforcement | Sensitive command without the required PIN / biometric step-up | Blocked until step-up completes on the account holder's device |

OWASP mapping for findings:

| OWASP API Security Top 10 (2023) | Vehicle-platform expression |
|---|---|
| API1 Broken Object Level Authorization | Another account's vehicle object reachable by identifier change |
| API2 Broken Authentication | Weak credential recovery, token leakage, missing revocation |
| API3 Broken Object Property Level Authorization | Excess data returned (precise location in a status object) or mass assignment of vehicle properties |
| API4 Unrestricted Resource Consumption | Unbounded location polling, command flooding |
| API5 Broken Function Level Authorization | Shared / guest role reaching owner functions |
| API6 Unrestricted Access to Sensitive Business Flows | Automated VIN enumeration, bulk account creation, command automation |
| API7 SSRF | URL-fetching integrations (e.g. image / map / partner callbacks) reaching internal services |
| API8 Security Misconfiguration | Debug endpoints, verbose errors, permissive CORS on command APIs |
| API9 Improper Inventory Management | Shadow / deprecated API versions still serving commands |
| API10 Unsafe Consumption of APIs | Vehicle platform trusting partner API data without validation |

Published-case pattern to teach in reports (no brand claim without a
source): multiple public research disclosures since 2022 have shown the
same shape -- an API that authenticated the caller but did not verify that
the caller owned the specific vehicle object, in some reported cases
chaining a public identifier such as a registration plate or VIN through
identity endpoints to reach location or unlock / start functions. The
lesson for the assessor is procedural: test the ownership check on every
object-bearing endpoint, including "harmless" status and location reads,
because reads prove the authorisation model that commands rely on.

Location and privacy checks:

| Check | Why it matters |
|---|---|
| Location precision returned to shared users | A share intended for valet / family use may leak continuous precise location |
| Trip history retention and export | Long retention multiplies the impact of any account compromise |
| Owner-visible access log | Owners should be able to see commands and location queries against their vehicle |
| Notification on sensitive events | New device login, new key, new share, ownership change should notify the owner out of band |
| Data shown after ownership transfer | Previous owner's retained access is a recurring real-world failure; test the transfer flow |

Mobile app checks (companion app, tester account):

| Area | Check |
|---|---|
| Token storage | Tokens in platform keystore / keychain, not plaintext preferences |
| Certificate validation | App rejects invalid certificates in a test environment; no user-bypassable warning for command traffic |
| Local authentication | PIN / biometric gate before sensitive commands, with server-side enforcement, not UI-only |
| Deep links / intents | Exported components and URL schemes cannot trigger commands without authentication |
| Logging | App and crash logs do not contain tokens, VIN-linked location or command payloads |
| Root / jailbreak handling | Record the app's behaviour; absence of detection is a note, not automatically a finding |

Pairing and provisioning review (fobs and digital keys):

| Lifecycle event | Questions to answer with evidence |
|---|---|
| New fob enrolment | What physical presence and existing-key or dealer-tool proof is required? Is the owner notified? |
| All-keys-lost flow | What identity proofing gates it, and who can perform it? |
| Lost fob revocation | Can the owner delete a specific fob? Is deletion verifiable (key count / list)? |
| Digital key owner pairing | CCC model: pairing via OEM app / vehicle UI with owner authorisation; where is the key stored (secure element / trusted execution)? |
| Digital key sharing | Are shares scoped (time, features), revocable, and visible to the owner? Is share issuance itself authenticated? |
| Phone replacement | Does the key transfer, re-pair or duplicate? Is the old device's key revoked? |
| Vehicle sale / transfer | Checklist executed: fobs, digital keys, telematics account, app users, stored addresses / profiles in the vehicle |
| Fob battery depletion | Documented fallback (hold fob to marked spot / start button using the LF transponder path) still works and is tested |

Bluetooth-specific checks for phone-as-key:

| Check | Rationale |
|---|---|
| Proximity basis stated | Vendor states whether access uses RSSI, latency checks, Channel Sounding or UWB ranging |
| RSSI-only designs flagged | RSSI varies with body blocking and environment; treat RSSI-only proximity as relay-exposed per NCC Group analysis |
| Latency checks not over-claimed | GATT latency checks catch high-latency relays only; link-layer relays add latency within normal GATT variation in published tests |
| User-interaction mode | An option to require an explicit phone action (unlock press / biometric) materially changes relay exposure; record whether it exists and its default |
| Passive entry disable | Vehicle or app setting to turn off passive entry entirely; record granularity (per key, per side, global) |

Frequency and identification reference (verify by observation per vehicle):

| Band | Typical use | Region note |
|---|---|---|
| 120-135 kHz LF (commonly 125 kHz) | PEPS wake-up / challenge; immobiliser transponder | Short range by design; relay extends it |
| 315 MHz UHF | RKE / PEPS response | Common in North America and Japan |
| 433.92 MHz UHF | RKE / PEPS response | Common in Europe and many other markets |
| 868 MHz UHF | RKE in some designs | Region-dependent allocation |
| 2.4 GHz BLE | Phone-as-key, some fob designs | Global ISM band |
| 6-9 GHz UWB (FiRa channels 5 and 9 are commonly cited; CCC implementations are reported on channel 9) | Secure ranging | Verify the fitted anchors and mode per vehicle |
| 13.56 MHz NFC | Digital Key fallback, card keys | Centimetre range |

## Tooling

> [!TIP]
> Tooling principles: receive before transmit; identify before decode;
> prefer tools whose behaviour is documented and reproducible; record tool,
> version and settings with every capture so another assessor can repeat it.

| Tool | Documented role in this work | Limits / notes |
|---|---|---|
| RTL-SDR (RTL2832U-based receiver) | Receive-only observation of UHF fob transmissions; waterfall and recording with host software | Cannot transmit; useful precisely because survey stays passive |
| HackRF One | Wideband transceiver for lab transmit / receive work on owned systems inside shielding | Transmission is regulated; lab use only, minimum power |
| Flipper Zero (stock firmware) | Sub-GHz receive / analyse of common remote protocols; .sub capture files; LF / NFC functions | Stock firmware behaviour is the documented baseline; third-party firmware claims require independent verification |
| Yard Stick One (CC1111) | Sub-GHz transceiver historically used in published RKE research tooling (RfCat ecosystem) | Legacy tool; verify current software support before relying on it |
| TI CC1101-based modules | Sub-GHz transceiver chips used in published research builds (e.g. RollJam's published build used CC1110 modules) | Cited as research history; assessors do not need to rebuild attack devices to assess design properties |
| Proxmark3 | LF (125 / 134 kHz) transponder and RFID analysis for the tester's own keys | Immobiliser work is identification and documentation on own keys only |
| Universal Radio Hacker (URH) | Documented open-source tool to inspect, demodulate and decode recorded radio signals | Analysis of own captures; protocol interpretation remains the assessor's job |
| GNU Radio | Signal processing framework for custom receive chains and recording analysis | Steep setup; record flowgraph / version with results |
| rtl_433 | Documented decoder for many 433 MHz ISM devices; useful to recognise common remote protocols in recordings | Coverage varies by protocol; a non-decode is not proof of a proprietary secure design |
| Wireshark | Packet analysis for BLE (with suitable capture hardware), telematics API traffic review and lab captures | Radio capture needs compatible sniffing hardware / interfaces |
| Bluetooth sniffer (e.g. nRF Sniffer for BLE, Ubertooth-class tools) | BLE link observation for the tester's own devices in a lab | Encrypted links limit visibility by design; record what was and was not observable |
| UWB development / ranging kits (e.g. Qorvo / NXP evaluation hardware) | Bench verification of ranging behaviour and anchor concepts in a lab | Vehicle-side verification still requires the actual vehicle test |
| Burp Suite | Documented intercepting proxy for mobile-app and backend API assessment with tester accounts | Pinning may block interception; that behaviour itself is recorded, and bypass work stays within the engagement rules |
| OWASP ZAP | Alternative documented proxy / API scanner for the same backend work | Tune scan policy for command endpoints; never fuzz commands against a real vehicle without explicit permission |
| Mobile testing environment (tester-owned phone, current OEM app) | Pairing, sharing, revocation and step-up flows | Use production app builds for lifecycle truth; test builds can differ |
| Faraday enclosure / pouch (verified) | RF isolation for fob storage tests and controlled wake / sleep experiments | Verify the pouch with the scoped vehicle: sealed fob at the handle must not unlock |
| Spectrum view (SDR waterfall) | Confirming jamming-detection behaviour discussions and identifying unexpected emitters in the lab | Observation only; identifying a jammer in the field is a safety / authority matter, not an assessment step |
| OBD-II diagnostic tooling (OEM or documented aftermarket) | Key count, diagnostic state and documented service functions under authorisation | Key-programming functions are high-privilege; log every use |

Capture handling rules:

| Rule | Reason |
|---|---|
| Label every capture: vehicle, fob, button / action, distance, orientation, timestamp | Unlabelled captures cannot support findings |
| Capture multiple presses of the same button | Distinguishes fixed vs rolling vs challenge-response behaviour |
| Keep raw recordings, not only decoded values | Decoding choices can be revisited; raw evidence survives tool disputes |
| Hash evidence files at collection time | Integrity of the evidence pack |
| Store captures as engagement evidence, not as reusable key material | A stored unused rolling code is a credential; treat it with credential handling and delete at close-out |

## Evidence & reporting

Evidence model: Evidence -> Finding -> Path. Every finding must trace to
evidence the assessor collected, and every path must show how the finding
combines with the vehicle's other layers to produce the assessed outcome
(entry only, entry plus start, remote command, or persistent access).

Evidence record fields:

| Field | Content |
|---|---|
| Evidence ID | Stable identifier used by findings |
| Type | Capture file, photograph, video, API request / response pair, settings screenshot, document |
| Source | Tool and version, device, account used |
| Context | Vehicle state, fob state (awake / asleep), distance, environment |
| Integrity | File hash, original filename, storage location |
| Sensitivity | Contains location data / credential material / personal data flags |

Finding template:

| Field | Content |
|---|---|
| Title | Layer and property, e.g. "PEPS proximity relies on LF presence; no distance measurement" |
| Severity rationale | Impact (entry, start, tracking, persistence) x feasibility (equipment, proximity, time), stated in words |
| Evidence | Evidence IDs supporting each factual sentence |
| Affected scope | Exact model, year, trim, fob type, firmware -- never generalised beyond the tested scope without a labelled inference |
| Path | How this finding composes: e.g. relay-exposed entry + start authorised from the same exchange = drive-away path |
| Countermeasure state | Claimed vs verified, per control |
| Recommendation | Specific: enable / fit / configure / vendor fix, with the standard or published guidance it follows |
| Retest criterion | The observation that would close the finding |

Path examples (structure only; populate from evidence):

| Path | Composition | Outcome class |
|---|---|---|
| P-1 | Relay-exposed PEPS entry + same exchange authorises start + no PIN-to-drive | Drive-away |
| P-2 | Relay-exposed entry only; immobiliser / start check independent and sound | Entry / theft-from-vehicle |
| P-3 | BOLA on location endpoint + BOLA on unlock endpoint under the same broken authorisation model | Remote tracking plus entry, no radio proximity needed |
| P-4 | Weak ownership transfer + previous owner retains digital key and app access | Persistent access after sale |
| P-5 | Aftermarket remote-start module with fixed-code fob fitted alongside sound OEM PEPS | Overall access security reduced to the weakest fitted system |

Reporting rules:

- Separate the three voices: observed ("we measured"), documented ("the
  OEM states"), inferred ("this suggests"). A finding may use all three but
  must label each.
- Report entry and start as separate outcomes in every summary table.
- Report negative results with their bounds: distance, fob state, equipment
  class and number of attempts.
- Never publish or include usable credential material (unused codes,
  tokens, pairing secrets) in a report. Reference evidence IDs instead.
- Include the countermeasure verification table (claimed vs verified) in
  every vehicle report; it is the section owners act on.
- For fleet reports, aggregate by exact model / year / trim / fob type.
  Averages across unlike systems mislead procurement decisions.

Severity language guide:

| Wording | Use when |
|---|---|
| Demonstrated | The assessor performed it on the scoped vehicle under authorisation |
| Reproduced from published research | The published result was repeated in the lab setup as scoped |
| Applicable by design analysis | The identified protocol family has the property; not demonstrated on this vehicle |
| Vendor-claimed | The control exists per documentation; not independently verified |
| Not observed | Tested under stated conditions and not seen; bounded claim only |

## Defence notes

Owner-level defences (verify each is actually available on the model):

| Defence | Effect | Limit |
|---|---|---|
| Disable passive entry (menu, fob button sequence or dealer setting, per model) | Removes the relay target for entry | Convenience loss; start path may still be passive -- check |
| PIN-to-drive / start PIN where offered | Relay alone no longer yields drive-away | Protects start, not entry or contents |
| Motion-sensing fob, correctly sleeping | Narrows overnight relay window | No protection while fob is moving / recently moved |
| Verified Faraday pouch or metal container at home | Blocks the fob link while stored | Only while stored and fully sealed; test the pouch |
| Store fob away from doors, windows and exterior walls | Raises relay difficulty | Mitigation, not a control; distance alone is not reliable |
| Keep fob firmware / vehicle software updated | Receives countermeasure and resync-policy fixes | Depends on OEM actually shipping fixes for the model |
| Review app shares and users regularly | Removes stale digital-key and telematics access | Requires the platform to show shares accurately |
| Strong telematics account security (unique password, MFA where offered) | Backend commands are only as strong as the account | MFA availability varies by OEM |
| Remove / audit aftermarket access add-ons | Eliminates weakest-link fobs and modules | Owners often do not know a module was fitted by a prior owner |

OEM / platform defences to assess against:

| Defence | Standard / published anchor |
|---|---|
| UWB secure ranging gating unlock and start decisions | CCC Digital Key Release 3.0 architecture; IEEE 802.15.4z secure ranging; FiRa profiles |
| No RSSI-only fallback when ranging is unavailable | Design rule inferred from relay research: fallback must go to explicit action (NFC tap, button, biometric), not to weaker proximity |
| Rolling codes with time-based expiry | Kamkar's published remediation direction (2015); timer-based successor designs |
| Strict resynchronisation policy with logging and presence requirements | RollBack research remediation discussion (2022) |
| Challenge-response for RKE commands on two-way fobs | Modern fob designs; removes the one-way capture class entirely |
| Jamming detection and owner alerting | Raises the cost of capture-and-withhold; documented in some decoder / OEM features |
| Server-side ownership verification on every vehicle object | OWASP API Security guidance for API1 (BOLA) |
| Step-up authentication and owner notifications for sensitive commands and lifecycle events | Telematics platform good practice; owner-visible audit trail |
| Gateway separation and SecOC on safety / access-relevant frames | AUTOSAR SecOC; ISO/SAE 21434 TARA treatment options |
| Managed key lifecycle with owner-visible key list and revocation | ISO/SAE 21434 lifecycle requirements; UN R155 CSMS evidence |
| TARA maintained across model years and firmware changes | ISO/SAE 21434 Clause 15 |

Thatcham / rating context: UK Thatcham Research security ratings have
treated relay resistance and fob sleep behaviour as rating factors since
its 2019 rating rounds, publicly criticising long fob sleep delays.
Assessors producing rating evidence should follow the current rating
criteria document for the year in question rather than memory.

Synthesis for defenders (cross-source): the strongest published posture
combines controls from different layers, because each published attack
class defeats exactly one layer's assumption -- UWB secure ranging answers
relay, code expiry plus strict resync answers capture-and-withhold and
resync abuse, server-side ownership checks answer backend abuse, and
owner-visible lifecycle logging answers persistence after sale or loss.
A vehicle strong in one layer and weak in another is accurately reported
as weak overall for the paths that cross layers.

## Common mistakes

| Mistake | Why it fails | Correct practice |
|---|---|---|
| Calling RSSI a distance measurement | RSSI varies with orientation, body blocking and environment; relays produce strong RSSI | Describe RSSI as a signal-strength observation; only time-of-flight methods measure distance |
| Claiming encryption prevents relay | Relay forwards genuine encrypted exchanges untouched | State that relay defeats proximity assumptions, independent of cryptography (Francillon et al.) |
| Reporting "the car is vulnerable" from a brochure or another model year | Fittings vary by trim, market and year | Bind every claim to the tested VIN-scope and configuration |
| Testing entry only and implying start | Entry and start are separate decisions with separate credentials on many designs | Test and report both outcomes separately |
| Assuming a motion-sensing fob is always asleep at home | Sleep requires stillness for the model's delay; vibration and recent handling wake it | Measure the actual sleep delay and wake sensitivity |
| Assuming UWB hardware means secure ranging is enforced | Ranging may be optional, single-anchor, or bypassed by fallback | Verify gating and fallback behaviour directly |
| Treating RollJam and RollBack as the same attack | Different abused properties (withholding vs resynchronisation) and different fixes | Cite each precisely with its year and venue |
| Saying KeeLoq is "broken" without qualification | Cryptanalysis, side-channel extraction and protocol abuse are different results with different preconditions | State which result, which year, and what access it required |
| Keeping captured unused codes after the engagement | An unused rolling code is a live credential for that vehicle | Credential handling; delete at close-out and record deletion |
| Testing API authorisation with one account only | BOLA is invisible without a second account context | Two tester-owned accounts minimum for backend authorisation work |
| Confusing app UI hiding with server enforcement | Hidden buttons do not stop direct API requests | Verify denial at the API with the other account's token |
| Ignoring aftermarket modules | The weakest fitted system defines real-world access security | Inventory every access path, including prior-owner additions |
| Generalising ADAC percentages across rounds | Different rounds count different outcomes and fleets | Cite round, date and outcome definition, or stay qualitative |
| Transmitting at full power in an uncontrolled environment | Spectrum rules and third-party vehicles are affected | Shielding, minimum power, controlled area |
| Ending an engagement with test keys / shares still active | Test artefacts become real persistent access | Restoration checklist verified with the owner |

## Worked walkthrough

Goal: assess a tester-owned vehicle companion setup end to end —
bench inventory of the fob, a motion-sleep timing check, and a
two-account telematics authorization test — using only the tester's
own fob, own vehicle or bench unit, and own accounts. No relay
equipment is built and no third-party vehicle is approached; the
walkthrough measures properties and authorization boundaries.

### Step 1: bench inventory of the fob's transmissions

In a shielded bench setup or a location where you are authorized to
receive, record what your own fob emits on button press. With an SDR
receiver and `rtl_433` (check `rtl_433 -h` for your build's flags),
a typical inventory capture looks like:

```bash
# Receive-only inventory of your own fob; adjust frequency to the
# band printed on the fob/regulatory label (commonly 315/433.92 MHz).
rtl_433 -f 433.92M -F json -M time:iso > fob-inventory.jsonl
# Press each fob button a recorded number of times, then Ctrl-C.
wc -l fob-inventory.jsonl
python3 -m json.tool fob-inventory.jsonl | head -40
```

Record per button: protocol name if decoded, whether a counter or
rolling value changes between presses, frame length, and whether the
same press repeated produces identical frames (a fixed-code smell) or
changing frames (rolling-code behaviour). Identical frames across
presses on a modern fob is a finding to escalate with the capture
attached; changing frames is expected behaviour, not yet proof of
strength.

### Step 2: motion-sleep behaviour, measured

Many fobs stop answering passive-entry challenges after a period of
stillness. Measure your own fob rather than trusting the brochure:

```python
#!/usr/bin/env python3
"""Summarise a motion-sleep bench log for a tester-owned fob.

Input CSV columns: trial,still_seconds,responded (yes/no).
Produce it by leaving the fob still for the stated interval, then
attempting passive entry on your own vehicle/bench unit once.
"""
import csv
import sys
from collections import defaultdict

rows = list(csv.DictReader(open(sys.argv[1], newline="")))
by_interval = defaultdict(list)
for row in rows:
    by_interval[int(row["still_seconds"])].append(row["responded"] == "yes")

for interval in sorted(by_interval):
    answers = by_interval[interval]
    print(f"still {interval:>5}s: responded {sum(answers)}/{len(answers)}")

sleeping = [i for i in sorted(by_interval) if not any(by_interval[i])]
print("first interval with no responses:",
      min(sleeping) if sleeping else "none observed")
```

Example log and expected reading:

```bash
cat > sleep-log.csv <<'CSV'
trial,still_seconds,responded
1,30,yes
2,60,yes
3,120,yes
4,300,no
5,300,no
6,600,no
CSV
python3 sleep_summary.py sleep-log.csv
```

A fob that still responds after long stillness is not automatically
vulnerable — vehicle-side challenge timing and distance bounding also
matter — but "no motion sleep observed at 600 s" is a precise,
reproducible statement for the report, unlike "relay may be possible".

### Step 3: two-account telematics authorization test

The backend half is where the highest-severity, lowest-risk findings
usually live. With two tester-owned accounts (A owns the vehicle,
B does not), replay A's vehicle-scoped requests with B's token. This
lab version runs against a local mock so the method is rehearsable
without touching a production service:

```python
#!/usr/bin/env python3
"""Two-account authorization matrix against a local mock telematics API."""
import json
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

VEHICLES = {"VIN-LAB-001": {"owner": "account-a", "locked": True}}
TOKENS = {"token-a": "account-a", "token-b": "account-b"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        account = TOKENS.get(self.headers.get("Authorization", "").removeprefix("Bearer "))
        vin = self.path.rsplit("/", 1)[-1]
        vehicle = VEHICLES.get(vin)
        if account is None:
            code, body = 401, {"error": "unauthenticated"}
        elif vehicle is None:
            code, body = 404, {"error": "not found"}
        elif vehicle["owner"] != account:
            # The control under test: ownership checked per request.
            code, body = 403, {"error": "forbidden"}
        else:
            code, body = 200, {"vin": vin, "locked": vehicle["locked"]}
        payload = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def get(base: str, token: str, vin: str) -> int:
    req = urllib.request.Request(
        f"{base}/vehicles/{vin}",
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    matrix = [
        ("owner reads own vehicle", "token-a", "VIN-LAB-001", 200),
        ("stranger reads vehicle", "token-b", "VIN-LAB-001", 403),
        ("no token", "token-x", "VIN-LAB-001", 401),
        ("owner reads unknown VIN", "token-a", "VIN-LAB-999", 404),
    ]
    for label, token, vin, expected in matrix:
        got = get(base, token, vin)
        status = "PASS" if got == expected else "FAIL"
        print(f"{status} {label}: expected {expected}, got {got}")
    server.shutdown()


if __name__ == "__main__":
    main()
```

Run `python3 telematics_matrix.py`: all four rows pass against the
mock. Against a real in-scope backend, the same matrix extends to
every vehicle-scoped verb (lock, unlock, start, location history,
charge control), each with the owner/stranger/unauthenticated triple,
and any stranger-row success is a critical authorization finding
proven entirely with tester-owned accounts.

### Step 4: assembling the verdict

| Surface | Evidence collected | Verdict shape |
|---|---|---|
| Fob transmissions | Capture file, per-button frame comparison | Fixed vs rolling behaviour, stated with counts |
| Motion sleep | Timed trial log and summary | Responds / sleeps at a measured interval |
| Passive entry | Literature + measured fob behaviour | Exposure statement; no relay constructed |
| Telematics API | Authorization matrix, all verbs | Per-endpoint pass/fail with request/response pairs |

> [!IMPORTANT]
> The strongest deliverable in this domain is a measured property
> table for the exact fob, vehicle software, and app versions tested.
> Version numbers turn "this model may be relayable" into a claim the
> vendor can reproduce or refute.

## Sources & references

Standards and specifications:

- ISO/SAE 21434:2021, Road vehicles -- Cybersecurity engineering (Clause 15: TARA).
- UNECE Regulation No. 155 (Cybersecurity Management System) and No. 156 (Software Update Management System).
- Car Connectivity Consortium, Digital Key Release 3.0 specification announcement and architecture summaries (2021); Release 2.0 (NFC) and Release 1.0 lineage; later releases 3.1.x / 4.x noted for version checking.
- IEEE 802.15.4z, UWB secure ranging amendment (scrambled timestamp sequence).
- FiRa Consortium, UWB ranging profiles (channels 5 and 9 commonly cited).
- Bluetooth Core Specification (BLE link layer and GATT; Bluetooth 6.0 Channel Sounding feature).
- OWASP API Security Top 10 (2023), API1 Broken Object Level Authorization and related categories.
- OWASP Mobile Application Security Testing Guide (MASVS / MASTG).
- AUTOSAR SecOC (Secure Onboard Communication) specification summaries.

Peer-reviewed and published research:

- Francillon, A., Danev, B., Capkun, S., "Relay Attacks on Passive Keyless Entry and Start Systems in Modern Cars", NDSS Symposium, 2011 (ETH Zurich). Baseline relay demonstration: 10 models, 8 manufacturers, one-way relay sufficient, up to 50 m car-to-key, key excitation up to 8 m.
- Kamkar, S., "RollJam" research and DEF CON 23 presentation, 2015; contemporaneous reporting by WIRED, The Hacker News and Tom's Hardware on mechanism, affected rolling-code families and the expiring-code remediation direction.
- Levente, B. and colleagues (CrySys Lab, Budapest University of Technology and Economics), "RollBack" research, Black Hat USA 2022; public summaries describing resynchronisation abuse via replayed sequences.
- Bogdanov, A., cryptanalysis of KeeLoq (2007-era sliding / linear results); COSIC (KU Leuven) and collaborators' KeeLoq attacks reported 2007.
- Eisenbarth, T. et al., Ruhr University Bochum, Chair for Embedded Security, complete break of KeeLoq-based RKE via power analysis, March 2008 (manufacturer-key extraction from the receiver in their setup).
- Khan, S. Q. (NCC Group), "Technical Advisory -- Tesla BLE Phone-as-a-Key Passive Entry Vulnerable to Relay Attacks", May 2022, plus the companion NCC Group advisory on BLE link-layer relay generally (about 8 ms added latency, relay of encrypted link-layer traffic and parameter changes).

Industry test programmes and guidance:

- ADAC (Allgemeiner Deutscher Automobil-Club), keyless system test programme running since 2016; 2019 round reporting (237 models, three fully resistant) and 2026 ten-year reporting (more than 850 models; UWB-equipped models not opened by its range extender; motion-sensor keys rated weaker than UWB). Percentages vary by round and outcome counted -- cite the specific round.
- Thatcham Research, new vehicle security ratings commentary (2019) on relay theft and fob sleep-delay variation.
- Microchip Technology, KeeLoq product documentation (HCS301 family; 66-bit code word structure, counter and window behaviour) and descriptions of timer-based / AES-based successor designs.

Tool documentation:

- Universal Radio Hacker (URH) project documentation.
- rtl_433 project documentation (ISM decoder coverage).
- Proxmark3 project documentation (LF analysis).
- Great Scott Gadgets, HackRF One documentation; RTL-SDR community documentation for receive-only survey work.
- Flipper Zero official documentation (Sub-GHz, LF and NFC functions in stock firmware).
- OWASP ZAP and PortSwigger Burp Suite documentation for API assessment proxying.

Notes on source handling: GSMA and CCC full specifications are partly
member-restricted; this skill relies on their public announcements,
architecture summaries and the peer-reviewed literature for specifics, and
marks member-only material as guidance to consult under membership rather
than quoting it. Where secondary reporting disagreed (notably ADAC
percentages across rounds), the skill states the disagreement and the
correct citation practice instead of selecting a convenient figure.
Outdated material is flagged where it appears: fixed-code and DIP-switch
analysis applies to legacy and aftermarket systems, not modern OEM PEPS;
2G-era assumptions about telematics connectivity do not describe current
TCU designs, which are LTE / 5G based with 2G / 3G sunset varying by market.
- Verified entry points: Francillon, Danev & Capkun, "Relay Attacks
  on Passive Keyless Entry and Start Systems in Modern Cars", NDSS 2011
  https://www.ndss-symposium.org/wp-content/uploads/2017/09/franc.pdf?ref=novelbits.io ·
  NCC Group, "Technical Advisory – Tesla BLE Phone-as-a-Key Passive
  Entry Vulnerable to Relay Attacks"
  https://www.nccgroup.com/research/technical-advisory-tesla-ble-phone-as-a-key-passive-entry-vulnerable-to-relay-attacks/

## Self-check

- [ ] Authorization record is complete before any active step, with vehicle, accounts and permitted actions named.
- [ ] Every fitted access layer is listed, including aftermarket additions, or explicitly marked unknown.
- [ ] Entry and start outcomes are tested and reported separately.
- [ ] Each countermeasure is marked claimed, verified or contradicted, with evidence IDs.
- [ ] Fob sleep delay was measured, not assumed, where a motion-sensing fob is fitted.
- [ ] UWB claims were checked for gating and fallback behaviour, not taken from marketing material.
- [ ] Rolling-code discussion names the identified protocol family and qualifies KeeLoq history by year and attack type.
- [ ] RollJam-class and RollBack-class research are cited distinctly and framed as published analysis.
- [ ] Backend authorisation was tested with two tester-owned accounts across status, location and command endpoints.
- [ ] No third-party vehicle, account or location data was retained.
- [ ] Captured credential material was handled as a credential and deleted at close-out.
- [ ] Restoration (keys, pairings, shares, settings) was verified with the owner.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

Verified entry points:

- [CCC Releases Digital Key Release 3 (Car Connectivity Consortium)](https://carconnectivity.org/car-connectivity-consortium-delivers-digital-key-release-3-0-specification-businesswire/)
- [Car Connectivity Consortium Publishes Digital Key Release 3.0 (Business Wire)](https://www.businesswire.com/news/home/20210713005019/en/Car-Connectivity-Consortium-Publishes-Digital-Key-Release-3.0)
- [OWASP Mobile Application Security Testing Guide (MASTG)](https://mas.owasp.org/MASTG/)
- [OWASP API Security Project](https://owasp.org/www-project-api-security/)
- [Addenda to the 1958 Agreement, Regulations 141-160 (UNECE)](https://unece.org/transport/vehicle-regulations-wp29/standards/addenda-1958-agreement-regulations-141-160)
- [ISO/SAE 21434:2021 Road vehicles - Cybersecurity engineering](https://www.iso.org/standard/70918.html)
- [Bluetooth Specifications (Bluetooth SIG)](https://www.bluetooth.com/specifications/specs/)
- [CWE-294: Authentication Bypass by Capture-replay](https://cwe.mitre.org/data/definitions/294.html)
- [CWE-295: Improper Certificate Validation](https://cwe.mitre.org/data/definitions/295.html)
- [CWE-798: Use of Hard-coded Credentials](https://cwe.mitre.org/data/definitions/798.html)

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

keyfob-telematics - read a captured remote signal file.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/keyfob_telematics.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py keyfob-telematics --help
```

Sinopsis: `usage: keyfob [-h] [--evidence EVIDENCE] file`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py keyfob-telematics /path/to/file
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py keyfob-telematics --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
