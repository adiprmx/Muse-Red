---
name: offensive-bluetooth
description: Authorized Bluetooth Classic and BLE security testing for devices you own or are contracted to assess, covering GATT enumeration, pairing downgrade, sniffing, and MITM proof in a lab.
---

# Bluetooth & BLE Attacks
Probe the short-range trust decisions of Bluetooth Classic and BLE devices — discovery, pairing, bonding, and GATT access — and prove what an attacker within radio range can read, write, or impersonate.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites & core concepts. The operator is expected to already hold: (a) a working mental model of the 2.4 GHz ISM band and frequency hopping, (b) the ability to read a packet capture at the link-layer, ATT, and SMP level, (c) basic elliptic-curve and symmetric-key vocabulary (ECDH, AES-CCM, HMAC-SHA256), and (d) hands-on familiarity with at least one BLE central and one sniffer before touching a client target. Core concepts that every later section assumes: the Bluetooth stack splits into Controller (PHY, Link Layer) and Host (L2CAP, ATT, GATT, SMP, GAP) joined by HCI; BLE uses 40 channels of 2 MHz spacing (37 data channels plus advertising channels 37 at 2402 MHz, 38 at 2426 MHz, 39 at 2480 MHz) while Bluetooth Classic (BR/EDR) uses 79 channels of 1 MHz spacing hopping at 1600 hops/second; security is negotiated per link and per characteristic, never inherited from the product label; and a version number (for example Core 4.2, 5.0, 5.2, 5.3, 5.4) describes which optional features exist, not which features a given firmware actually enables. If any of those four prerequisites is missing, rehearse on owned development boards first — the workflow below assumes them and does not re-teach them.

Bluetooth security fails quietly. A device advertises to anyone in range, pairs with whoever asks the right way, and then exposes a GATT database whose permissions were often decided by a firmware deadline, not a threat model. The user sees a friendly name and a connected icon; the attacker sees services, characteristics, handles, and a pairing negotiation that may be downgradable to no security at all.

This skill is the authorized-testing methodology for that surface, across both transports:

- Bluetooth Classic (BR/EDR): the older stack behind audio, HID, serial-port, and hands-free profiles, with its own pairing history (legacy PIN pairing, Secure Simple Pairing) and profile-level flaws.
- Bluetooth Low Energy (BLE): the dominant stack for wearables, beacons, locks, medical-adjacent devices, toys, sensors, and provisioning flows, built around GAP for discovery and GATT for data.

The test surface breaks into five layers, and a competent assessment names which layer each finding belongs to:

- Discovery: what the device reveals while merely existing — names, addresses, service UUIDs, manufacturer data, appearance, and whether its address is static, resolvable private, or non-resolvable private.
- Pairing: how the link is established — Just Works, Passkey Entry, Numeric Comparison, or Out of Band — and whether that choice can be influenced, downgraded, or bypassed by connecting without pairing.
- Bonding and keys: what is stored, whether reconnection re-authenticates, whether keys survive or can be overwritten by a fresh pairing from a stranger (bond overwriting is a recurring real-world failure).
- GATT authorization: which characteristics require encryption, authentication, or authorization, and which quietly allow unauthenticated read, write, or notify from any connected central.
- Application layer: what the bytes mean — plaintext protocols, missing message authentication, replayable commands, and a mobile app that trusts the peripheral, or a peripheral that trusts any central.

Four proof families structure most engagements:

- GATT enumeration: connect, discover everything, and map the real attack surface, including undocumented services and debug characteristics left enabled in production firmware.
- Pairing downgrade: show that a device claiming a secure association model can be steered to Just Works, legacy pairing, reduced key entropy, or no pairing, by a central that simply asks differently.
- Sniffing: capture the over-the-air exchange — advertisements, connection setup, pairing, and data — and show what an eavesdropper learns passively, from metadata alone up to plaintext payloads and, in weak pairing cases, recoverable keys.
- MITM: place the tester between a tester-owned peripheral and a tester-owned central and prove that traffic can be observed or altered in transit because neither side authenticates the other.

Everything here is short-range by physics and by design of the test. Work in a lab or a controlled space, on devices you own or are explicitly contracted to test, with tester-owned centrals (phones, laptops, dongles) and test accounts in any companion app. Never pair with, connect to, sniff with intent to decode, or interfere with a stranger's device in a public place. Discovery of the fact that many devices exist around you is ambient; interacting with them is not.

Bluetooth findings age differently from web findings. A GATT permission error ships in firmware, updates slowly, and may never update at all on abandoned products. Reports should therefore state firmware versions precisely and treat "fixed in the app" claims with suspicion until the peripheral itself is retested.

### Architecture for assessors: BLE

> **The principle:** Read the stack bottom-up; each layer is a distinct test surface with distinct evidence.

| Layer / protocol | Role | Assessor relevance | Typical failure |
|---|---|---|---|
| PHY (1M, 2M, Coded S=2 / S=8) | Radio modulation in 2.4 GHz ISM | PHY choice sets realistic attacker range; Coded PHY trades throughput for range | Range claims tested only on 1M PHY while product ships Coded |
| Link Layer (LL) | Advertising, scanning, connection control, channel map, encryption start/stop | Connection parameters, channel map, and LL control procedures are visible to a sniffer before any host security applies | LL length / control-procedure mishandling is the SweynTooth and BrakTooth bug class (see case studies) |
| HCI | Host-Controller boundary | Host logs vs over-the-air truth diverge here; label which side a log came from | Treating host-side logs as proof of over-the-air behaviour |
| L2CAP | Multiplexing; fixed channels for ATT (0x0004), LE signalling (0x0005), SMP (0x0006) | Fragmentation and credit-based channels carry GATT and, on newer stacks, LE Audio / EATT | Truncated or mis-fragmented L2CAP is a proven crash vector |
| ATT | Attribute reads, writes, notifications, indications by handle | Error codes (0x05 Insufficient Authentication, 0x08 Insufficient Authorization, 0x0F Insufficient Encryption) are the ground truth of the permission model | Properties confused with permissions; silent write-without-response drops misread as acceptance |
| GATT | Services, characteristics, descriptors built on ATT | The enumeration target: primary/secondary services, included services, CCCD (0x2902), user description (0x2901) | Debug / DFU / UART services left in production builds |
| SMP | Pairing, key generation and distribution | Association model, IO capability, AuthReq flags, and max key size are negotiated here | Downgrade lives here: IO-capability steering changes the model without either user noticing |
| GAP | Roles (broadcaster, observer, peripheral, central), discoverability, address types | Decides who may connect, when advertising is connectable, and which address type is exposed | Always-connectable peripheral role on a sensitive device |

Key version facts to anchor findings (Bluetooth SIG Core Specification history):

| Core version | Security-relevant change | Assessment consequence |
|---|---|---|
| 4.0 (2010) | BLE introduced with LE Legacy Pairing only | Legacy Just Works uses Temporary Key TK = 0; passive capture of pairing can expose the Short Term Key exchange |
| 4.1 (2013) | Simultaneous dual-mode topologies; still Legacy Pairing for LE | Cross-transport scenarios begin; no LE Secure Connections yet |
| 4.2 (2014) | LE Secure Connections: ECDH P-256 key agreement, LTK derived directly; Numeric Comparison added for LE | First LE pairing mode with passive-eavesdropping resistance; still optional, so negotiation must be tested, not assumed |
| 5.0 (2016) | 2M PHY, Coded PHY (long range), extended advertising | Longer range widens the realistic proximity claim in reports; extended advertising changes fingerprinting |
| 5.1 (2019) | Direction Finding (AoA / AoD), GATT caching | Location features add a new privacy surface; cached GATT can hide enumeration changes |
| 5.2 (2020) | LE Audio groundwork, Enhanced ATT (EATT), LE Power Control; isochronous channels | Multiple concurrent ATT bearers complicate a single-map claim; state bearer in evidence |
| 5.3 (2021) | Encryption Key Size Control enhancements, channel classification | Key-size negotiation history (KNOB class) is directly relevant; record negotiated size |
| 5.4 (2023) | Periodic Advertising with Responses (PAwR), Encrypted Advertising Data | Encrypted advertisements change passive fingerprinting; verify whether payload or only selected fields are encrypted |
| 6.0 (2024) | Channel Sounding for secure ranging | Ranging claims need their own test plan; do not fold into a GATT verdict |

### Architecture for assessors: Bluetooth Classic (BR/EDR)

| Element | Role | Assessor relevance |
|---|---|---|
| Baseband / LMP | Link Manager Protocol: feature exchange, authentication, encryption-mode and key-size negotiation | KNOB (CVE-2019-9506) and BIAS (CVE-2020-10135) both live at this layer, below every profile |
| SDP | Service Discovery Protocol: service records, channels, profile versions | Unauthenticated SDP disclosure was part of BlueBorne (CVE-2017-1000250, BlueZ SDP information leak) |
| RFCOMM / SPP | Serial emulation | Legacy serial bridges frequently accept unauthenticated connections and expose AT-style or proprietary command sets |
| A2DP / AVRCP | Audio distribution and remote control | Rogue audio-peer acceptance is a social and privacy finding, not only a media bug |
| HFP / HSP | Hands-free / headset | Microphone path access is the impact; test only with tester handsets |
| HID / HOGP | Human interface, Classic HID and HID over GATT | HID acceptance equals keystroke injection capability; scoping rules for this class are in Techniques |
| OBEX / PBAP / MAP | Object and phonebook / message access | Data-access profiles historically expose contacts and messages when authorization is lax |
| Pairing history | Legacy PIN pairing (pre-2.1), Secure Simple Pairing (2.1+), Secure Connections (4.1+ for BR/EDR) | A device supporting both legacy and secure flows must be tested for forced fallback to the weaker flow |

Security modes and levels the report must name precisely (LE):

| Mode / level | Meaning | Report wording |
|---|---|---|
| Security Mode 1, Level 1 | No security (no authentication, no encryption) | "No link security was requested or applied" |
| Security Mode 1, Level 2 | Unauthenticated encryption (Just Works pairing) | "Encrypted but unauthenticated; MITM not resisted" |
| Security Mode 1, Level 3 | Authenticated encryption (Passkey / Numeric Comparison / OOB with MITM protection) | "Authenticated pairing was required and observed" |
| Security Mode 1, Level 4 | Authenticated LE Secure Connections encryption, 128-bit strength | "LE Secure Connections with an authenticated association model was enforced" |
| Secure Connections Only mode | Legacy pairing refused entirely | Record as a positive control when observed; its absence on a 4.2+ device is a testable gap |

## When to use
Use this skill when a device, product, or fleet in scope speaks Bluetooth Classic or BLE and the engagement includes its local radio trust boundary.

- A product team is shipping a BLE peripheral and needs a pre-release assessment of pairing, bonding, and GATT permissions.
- A companion mobile app provisions, configures, or unlocks something over BLE, and the owner needs proof of what a rogue central or rogue peripheral can do.
- A wearable, tracker, lock, or sensor fleet is deployed and the owner suspects unauthenticated access, tracking, or command injection.
- A Classic Bluetooth product (audio, HID, serial) needs its pairing mode, discoverability, and profile exposure reviewed.
- A red team engagement authorizes close-access work against named devices in a defined location, with tester-owned targets standing in for production units where required.
- A retest must verify a firmware fix: a characteristic now requires authentication, a downgrade no longer succeeds, or bonding is no longer overwritable.
- A privacy review needs evidence on address randomization quality, advertisement contents, and passive trackability over time.

Do not use this skill when:

- The devices belong to bystanders, patients, customers, or employees who have not consented, and the devices are not owned by the client.
- The target is a medical, safety, or access-control device in live service where a test connection could affect a real user. Test the lab unit of the same firmware instead.
- The plan requires jamming, flooding, or otherwise denying service to devices outside the test set. Short range is not no range.
- You cannot identify your target device reliably by address and advertisement fingerprint. If you cannot be sure it is yours, do not connect to it.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Scanning passively, connecting, pairing, and attempting downgrade or MITM are escalating levels of interaction; the authorization must say which levels apply to which devices.

Record, in writing, before you connect to anything:

| Field | What to record |
|---|---|
| Authorizer | Name, role, and contact of the device or product owner |
| Target devices | Model, hardware revision, firmware version, and Bluetooth address or identifying advertisement fingerprint per device |
| Tester centrals | Phones, laptops, and dongles you will connect from, with their addresses |
| Companion apps | App name, version, platform, and the tester-owned accounts used inside it |
| Permitted levels | Passive scan, connect, GATT enumeration, pairing attempts, downgrade attempts, sniffing, MITM: which are allowed, per device |
| Location and window | Lab or site, dates and times, and any RF coexistence constraints |
| Prohibited actions | No interaction with non-target devices, no destructive writes, no firmware modification unless separately authorized |
| Data handling | How captured traffic and any personal data in characteristics are stored, redacted, and deleted |
| Safety check | Confirmation that no target is a live medical, alarm, or access device serving real users |
| Stop conditions | Unexpected behaviour, a non-target device affected, or a target controlling something physical in an unsafe way |

Scope rules that never bend:

- Owned or contracted devices only. Every connection, pairing, and write goes to a device on the target list, from a tester central.
- Lab units for anything state-changing. Writes that alter device state, configuration, or stored bonds are proven on lab units that can be factory-reset, never first attempted on a unique sample.
- No destructive payloads. Proof writes use benign, reversible values documented in advance: toggling a test LED is proof; corrupting a calibration characteristic is damage. Fuzzing, if authorized at all, is a separate scope line with its own limits and reset plan.
- Test accounts and test data only inside companion apps. If a characteristic contains real user data on a returned or field unit, stop, note the exposure class without copying the data, and report.
- Physical-effect caution: locks, valves, vehicles, and alarms must have their physical side controlled (door propped, actuator disconnected, area clear) before any command-path test.
- Spectrum politeness: keep transmit activity to the test, avoid advertising floods or connection storms, and stop if site staff report interference with unrelated equipment.

## Workflow

```mermaid
flowchart LR
    A["0 · Authorization and lab setup"] --> B["1 · Passive discovery and fingerprinting"] --> C["2 · Connection and GATT enumeration"] --> D["3 · Pairing, bonding, and downgrade testing"] --> E["4 · Sniffing and traffic analysis"] --> F["5 · MITM and rogue peer testing"] --> G["6 · Application protocol and companion app review"] --> H["7 · Teardown and reset"]
```

Work in numbered phases, passive before active, read before write, single-device proof before fleet claims.

### Phase 0 - Authorization and lab setup
1. Complete the authorization record from the previous section.
2. Prepare the lab: a defined test area, the target devices charged and factory-reset where the test plan requires a clean bond store, and tester centrals with known Bluetooth states.
3. Record baselines: firmware versions, app versions, existing bonds, and the device's expected behaviour from its manual or specification.
4. Prepare capture before contact: set up the sniffer and the host-side logs first, so the very first connection of the engagement is already witnessed. Bluetooth evidence you did not capture at the moment it happened is often impossible to recreate exactly.
5. Assign each target a test identifier and use it in every log, capture filename, and note from this point on.

### Phase 1 - Passive discovery and fingerprinting
1. Scan both transports where applicable: BLE advertisements and Classic inquiry results, over a sustained period, not a snapshot.
2. Record per device: address and address type, local name, appearance, advertised service UUIDs, manufacturer-specific data, service data, transmit power, and advertising interval.
3. Watch address behaviour over time: does the BLE address rotate, on what interval, and do advertisement payloads contain a stable identifier that defeats the rotation?
4. Note connectability and scannability from advertisements, and whether the device advertises aggressively forever or only after a button press or recent activity. Always-on connectable advertising on a sensitive device is a finding in itself.
5. For Classic targets, record discoverable mode, class of device, and the service records offered to an unauthenticated inquirer.
6. Correlate passively observed identifiers with the companion app: does the app find the device by name, by service UUID, or by a value anyone could spoof?

### Phase 2 - Connection and GATT enumeration
1. Connect from a tester central without pairing first. The set of things an unauthenticated stranger can do is the headline surface, so measure it before any pairing improves your standing.
2. Discover all services and characteristics: primary and secondary services, standard and vendor-specific UUIDs, characteristic properties (read, write, write-without-response, notify, indicate), and descriptors, including the client characteristic configuration descriptor that controls notifications.
3. Read every readable characteristic and record values, redacting anything personal. Note device information service values: model, serial, firmware revision — and whether the serial or other unique identifiers are exposed pre-authentication.
4. Subscribe to every notifiable characteristic and observe what the device volunteers: sensor streams, state changes, error messages, or debug output, and whether subscribing required any security.
5. Attempt writes in strict order: first to characteristics documented as writable, then to undocumented ones, using only the pre-agreed benign test values. Record accepted, rejected-with-error, and silently-ignored separately; the error codes themselves are evidence of the permission model.
6. Map the handle layout and note undocumented or debug services: UART-style pass-through characteristics, factory-test services, firmware-update services, and leftover engineering characteristics are the most common high-impact finds.
7. Repeat enumeration after pairing (Phase 3) and diff the two maps. The delta is the device's actual authorization boundary; everything present in both maps was never protected.

### Phase 3 - Pairing, bonding, and downgrade testing
1. Initiate pairing from the tester central and record the negotiated outcome: IO capabilities exchanged, association model used, whether bonding occurred, and the resulting key type and length as reported by both sides.
2. Test each association model the device claims to support. If the specification says Numeric Comparison, prove the device actually uses it when the central offers matching IO capabilities.
3. Downgrade attempts, one variable at a time: offer Just Works IO capabilities, request a lower security level, attempt legacy pairing on Classic, and try connecting with pairing refused entirely. Record which attempts the device accepts and what access follows each one.
4. Entropy and key-size checks: where tooling exposes it, record the negotiated encryption key size and whether the device accepts a reduced key size negotiation from the central.
5. Bond persistence tests: disconnect, reconnect, and confirm whether the encrypted link is re-established from stored keys without a new pairing ceremony, as it should be for a bonded device.
6. Bond overwrite test: from a second tester central with a different address, attempt a fresh pairing while a bond already exists. If the device silently replaces or adds the stranger bond without physical confirmation on the device, that is a headline finding.
7. Bond deletion asymmetry: delete the bond on the central only, then reconnect. Record whether the peripheral enforces its side, demands re-pairing, or falls back to unauthenticated access.
8. Cross-transport checks where the device supports both BLE and Classic: whether keys derived on one transport are used on the other, and whether the weaker transport's pairing can undermine the stronger one's session.

### Phase 4 - Sniffing and traffic analysis
1. Capture advertisements and connection establishment with a dedicated sniffer following the connection from the access address onward. Log connection parameters: interval, latency, supervision timeout, channel map, and PHY where relevant.
2. Capture a full pairing exchange for each association model tested and analyse it offline: what a passive observer learns, and whether the pairing method exposes material that enables offline key recovery — the classic case being legacy BLE pairing with Just Works or a low-entropy passkey.
3. Capture steady-state traffic and classify it: encrypted or plaintext at the link layer, and — separately — whether the application protocol inside adds its own encryption or message authentication. Link encryption with a replayable application protocol is still a finding.
4. Perform a longitudinal privacy capture: hours of advertisements reduced to a trackability verdict. Can this device be followed across address rotations by payload, timing, or behaviour?
5. For Classic targets, capture pairing and profile traffic as the tooling allows, and record the same classifications: what is encrypted, what is metadata, what is simply open.
6. Store captures with the target identifier and phase labels. Captures are the ground truth behind every sniffing claim in the report.

### Phase 5 - MITM and rogue peer testing
1. Build the MITM position with two tester radios: one impersonating the peripheral to a tester-owned central, one impersonating the central to the target peripheral, relaying between them.
2. First prove passive relay: both sides connect, traffic flows, and neither side warns. Record exactly what each side believes it is connected to — name, address, and pairing state.
3. Then prove active manipulation on the agreed test path only: alter a benign value in transit (a sensor reading, a displayed number, a test LED state) and record that the receiving side accepts it.
4. Test pairing through the MITM: if pairing happens across your relay, record which association model survives and whether Numeric Comparison or Passkey Entry, honestly performed, would have exposed the relay — and whether the device chose a model that cannot.
5. Rogue central test: connect to the target from an unknown central with no app and no credentials and replay commands captured in Phase 4. Acceptance of replayed commands proves the absence of freshness and authentication at the application layer.
6. Rogue peripheral test: advertise a clone of the target (same name, services, and GATT layout) to the tester-owned companion app and record whether the app connects, what it sends the clone — pairing secrets, configuration, account tokens are the critical observations — and whether any user-facing check distinguishes clone from real.
7. Keep every MITM and rogue-peer run between tester-owned endpoints and the target. Never insert into a link involving a third party's device, even to demonstrate that you could.

### Phase 6 - Application protocol and companion app review
1. Decode the application protocol from captures and the GATT map: command framing, counters, checksums, message authentication, and session establishment, or their absence.
2. Test replay: resend a captured command unchanged in a new connection and in the same connection. Test modification: change one field and observe whether any integrity check objects.
3. Test the firmware update path as a GATT consumer: which service carries it, what signature or version checks are visible before any image is accepted, and whether the test stops at proof of missing checks without delivering a modified image unless separately authorized.
4. Review the companion app's side of the trust: does it verify the peripheral by anything stronger than name or advertised UUID, does it store link keys and app secrets safely, and does it log or leak GATT traffic through debug outputs?
5. Note provisioning flows specifically: Wi-Fi credentials, account tokens, or keys sent over BLE during setup are the highest-value bytes in most systems, and their protection (or exposure) deserves its own finding either way.

### Phase 7 - Teardown and reset
1. Remove all tester bonds from targets and centrals, or factory-reset lab units back to their recorded baseline.
2. Delete any test data written to characteristics and restore any configuration changed during testing.
3. Secure captures and logs, redact personal data, and apply the retention and deletion dates from the authorization record.
4. Confirm no tester equipment is left advertising a clone of the target or relaying anything.
5. Close the window with the authorizer, including any device whose behaviour during testing suggested a safety-relevant defect.

### Worked walkthrough: BLE smart lock, lab unit, full pass

A complete single-device pass, condensed. All identifiers are lab values; the sequence is the deliverable, not the specific handle numbers, which differ per firmware.

| Step | Action | Observation recorded | Decision it drove |
|---|---|---|---|
| 1 | Passive scan, 30 minutes | Connectable advertisements every 300 ms, public address, Device Name and a vendor service UUID in the advertisement; no rotation observed | Always-connectable + static address logged as two candidate findings before any connection |
| 2 | Connect without pairing; full discovery | 6 services: GAP, GATT, Device Information, Battery, a vendor control service (5 characteristics), and an undocumented UART-style service (2 characteristics) | UART service flagged as the priority surface; DIS serial read pre-auth logged for privacy |
| 3 | Unauthenticated read / subscribe sweep | Battery and DIS readable; control service returns ATT 0x05 (Insufficient Authentication) on read; UART notify subscribes with no error and streams debug text | Control service passes the pre-auth gate; UART fails it — debug stream becomes Finding 1 candidate |
| 4 | Benign write probes (pre-agreed LED / state values only) | Control writes rejected pre-pairing; one UART write accepted and echoed in the debug stream | Write acceptance on UART confirmed by readback behaviour, not assumed from the write response |
| 5 | Pair with IO capabilities DisplayYesNo on both sides | Device negotiated Just Works despite both sides offering Numeric Comparison capability | Association-model mismatch logged; pairing matrix entry created |
| 6 | Post-pairing diff | Same GATT map; no new handles appeared after pairing | Authorization boundary is effectively the UART service alone; pairing adds encryption but no authorization |
| 7 | Downgrade matrix, one variable at a time | (a) NoInputNoOutput central: Just Works accepted. (b) Pairing refused: UART still reachable. (c) Second central bond attempt while first bond exists: accepted with no on-device prompt | Bond overwrite confirmed as the highest-impact result; LED-only impact keeps the UART write at a lower rating than the overwrite |
| 8 | Pairing capture review | LE Legacy Pairing observed (not LE Secure Connections) on a device whose datasheet claims Core 5.0 | Datasheet-vs-observed gap recorded verbatim; no key-recovery claim made because the capture was incomplete on one retry — claim limited to "Legacy Pairing in use" |
| 9 | Rogue peripheral clone vs tester app | App connected to the clone by name + service UUID and sent a provisioning payload containing tester Wi-Fi credentials | App-side identity failure confirmed; credentials were tester-owned and deleted after capture |
| 10 | Teardown | Bonds removed on both centrals and the lock; factory reset; clone advertiser stopped; captures hashed and filed by target ID | Retest recipe written from steps 2, 5, and 7 only — the three steps that produced findings |

Lessons the walkthrough is meant to teach: the headline finding (bond overwrite, step 7) was invisible until a second central existed; the most sensitive bytes (step 9) left through the app, not the peripheral; and the honest capture limit in step 8 narrowed a claim instead of inflating it. Reproduce that discipline, not the specific results.

### Worked walkthrough: Classic headset, abbreviated pass

1. Inquiry shows the unit discoverable 12 minutes after its pairing window should have closed — record timestamps, not impressions.
2. SDP enumeration lists HFP, A2DP, AVRCP, and an SPP record with no documented purpose in the product manual.
3. Legacy pairing fallback test: a central offering only legacy pairing is accepted; Secure Connections is not required.
4. A tester handset (never a third-party phone) confirms the SPP channel accepts a connection without authentication and answers a benign status query.
5. Verdict shape: three separate findings (discoverability window, legacy fallback, unauthenticated SPP), each with its own layer tag, rather than one merged "Classic is weak" claim.

## Techniques
The tables below organize the work by surface. Conditions are what must be true for the technique to apply; signals are what success or failure looks like in tooling and captures.

### GATT enumeration techniques

| Technique | Purpose | Signal | Edge cases |
|---|---|---|---|
| Full service discovery | Map every service and characteristic | Complete handle/UUID/property map | Some devices reveal extra services only after pairing; always diff pre- and post-pairing maps |
| Unauthenticated read sweep | Find data exposed to any stranger | Values returned with no pairing prompt | A read error of "insufficient authentication" is the control working; record it as a pass for that handle |
| Notification subscription sweep | Find data the device streams freely | Notifications arriving after CCCD write with no security | Some devices accept the CCCD write but only send data post-auth; the distinction matters |
| Benign write probe | Test write permissions safely | Write accepted, rejected with ATT error, or silently dropped | Write-without-response gives no error by design; verify effect by reading back or observing behaviour |
| Descriptor review | Find metadata and configuration leaks | User description descriptors naming internals, extra CCCDs, presentation formats | Vendor descriptors sometimes carry version or debug strings useful for fingerprinting |
| Device Information review | Quantify pre-auth identification | Serial, hardware and firmware revisions readable unauthenticated | A unique serial pre-auth enables tracking even with address rotation |
| Handle-based direct access | Bypass service-level assumptions | Read/write by handle succeeds where UI flows imply protection | Some stacks enforce permissions per handle correctly; failure here is still useful negative evidence |
| Long/queued writes and MTU probing | Understand protocol limits and framing | Negotiated MTU, prepare-write behaviour | Oversized-write crashes are a robustness finding; stop at first instability and record, do not pursue denial of service |

### Pairing and downgrade techniques

| Technique | Condition | Success signal (for the attacker) | Defence signal |
|---|---|---|---|
| Just Works steering | Central declares no display/keyboard | Device pairs with no user confirmation | Device refuses, or requires physical confirmation on-device |
| Association model mismatch | Device IO capabilities are flexible | Weaker model negotiated than specification claims | Strongest mutually supported model always chosen |
| No-pairing access | GATT permissions are the only gate | Full useful access with pairing refused | Sensitive handles demand authentication and refuse |
| Legacy pairing fallback (Classic) | Device supports both legacy and secure pairing | Legacy PIN flow accepted | Legacy disabled, Secure Connections only |
| Reduced key entropy acceptance | Central proposes small key size | Link encrypts with the reduced size silently | Device enforces a minimum key size and disconnects otherwise |
| Bond overwrite | Device allows re-pairing without presence proof | Second central bonds while first bond exists, no on-device prompt | Re-pairing requires button press, existing bond management, or app confirmation |
| Bond confusion after central-side delete | Peripheral does not track bond state strictly | Unauthenticated fallback instead of re-pairing demand | Clean re-pairing required and old keys honoured correctly |
| Cross-transport key derivation abuse | Device supports CTKD between transports | Weak-transport pairing yields keys accepted on the strong transport | CTKD disabled or restricted to equivalent security levels |
| Repeated pairing / pairing fatigue | Device prompts the user for every attempt | User (tester) is trained to accept prompts | Rate limiting, presence requirement, or bonding only in a setup mode |

### Sniffing techniques

| Technique | What it proves | Capture requirement | Limits and edge cases |
|---|---|---|---|
| Advertisement capture | Passive disclosure and trackability | Sniffer logging advertisements with timestamps over hours | Rotation quality can only be judged longitudinally; a five-minute capture proves little |
| Connection following | Full session visibility from setup onward | Sniffer locked on before connection starts; correct access address tracking | Missing the connection request usually means missing the session; hopping capture is unforgiving |
| Pairing capture, legacy BLE Just Works | Offline recovery of the session keys is feasible | Complete pairing exchange plus the encrypted traffic that follows | Any missing pairing frame can make recovery impossible; capture pairing first, analyse later |
| Pairing capture, passkey entry | Low-entropy secret exposure in legacy pairing | Complete exchange for offline attempt against the test passkey only | Modern LE Secure Connections changes this picture entirely; state the exact pairing type in the finding |
| Pairing capture, LE Secure Connections | Metadata exposure; key recovery not expected | Complete exchange for protocol verification | A claim of key recovery here needs extraordinary proof; do not overstate |
| Plaintext data capture | Application sends sensitive values unencrypted | Steady-state capture correlated with known device actions | Link-layer encryption may hide payloads from a passive sniffer without keys; distinguish "encrypted on air" from "secure application" |
| Classic pairing/profile capture | Legacy pairing and profile exposure | Classic-capable sniffer or host logs from a tester central | Host logs show your own side only; label them as such, not as over-the-air truth |

### MITM and impersonation techniques

| Technique | Setup | Proof signal | Edge cases |
|---|---|---|---|
| Transparent relay MITM | Two radios relaying both directions | Both tester endpoints operate normally through the relay | Latency or connection-parameter changes may be visible in captures even when users see nothing |
| Active value manipulation | Relay alters an agreed benign field | Receiver displays or acts on the altered value | Application-layer message authentication, when present, should break this; its absence is the finding |
| Pairing through relay | Pairing initiated with relay already in place | Pairing completes in a model that cannot detect the relay (typically Just Works) | Numeric Comparison honestly checked by the tester defeats the relay; record that as the control working |
| Rogue central replay | Unknown central replays captured commands | Device executes replayed commands in a fresh connection | Counters or session keys, when present, should reject replays; test both same-session and cross-session replay |
| Rogue peripheral clone | Clone advertises target identity and GATT layout | Companion app connects and sends setup data or secrets to the clone | Apps that bind to a device by a cryptographic identity should refuse; name/UUID matching alone will not |
| Address spoof reconnection | Tester central spoofs a bonded peer's address | Peripheral resumes an encrypted or trusted session | Resolvable private addresses and identity keys make naive spoofing fail on well-built devices; that failure is a pass |

### Classic Bluetooth specific techniques

| Surface | What to test | Signal | Notes |
|---|---|---|---|
| Discoverable mode | How long the device stays discoverable | Inquiry results outside a pairing window | Permanently discoverable Classic devices are the BLE always-advertising problem, older |
| Legacy PIN pairing | Whether fixed or trivial PINs are in play | Pairing completes with a known/default PIN on the test unit | Common in serial and audio accessories; prove on the lab unit |
| Profile exposure (SPP, HFP, HID, OBEX) | Which profiles accept unauthenticated connections | Service records plus a test connection per profile | HID acceptance is high impact: a rogue keyboard needs no further invitation |
| SDP enumeration | Full service record detail | Records revealing versions, channels, and undocumented services | SDP data often fingerprints firmware better than the device name does |
| Audio path (A2DP/HFP) | Whether a rogue device can offer or join audio roles | Tester handset treats the test unit as a trusted audio peer | Keep strictly to tester handsets; never interact with a third party's calls or audio |

### Privacy and tracking techniques

| Technique | What it shows | Evidence | Counter-signal |
|---|---|---|---|
| Static address confirmation | Device is trivially trackable forever | Same address across days and power cycles | Proper private address rotation |
| Payload fingerprinting | Rotation defeated by stable payload fields | Stable serial, counter pattern, or manufacturer data across rotations | Payload hygiene: no stable unique values in advertisements |
| Advertisement timing analysis | Behaviour leaks state | Interval or payload changes correlated with device events (unlock, motion, error) | Uniform advertising regardless of state |
| Connection metadata analysis | Usage patterns visible without payload access | Connection timing and duration logs from passive capture | Hard to fully eliminate; report proportionately as metadata exposure |
| App-side identifier correlation | The app or cloud re-identifies the device | App requests or logs tying radio identity to account identity | Separation of radio identifiers from account identity in app design |

### Firmware update and provisioning surfaces

These two flows carry the highest-value bytes in most BLE systems and deserve explicit rows in every test plan, even when the verdict is that they are well protected.

| Surface | What to enumerate | Proof question | Guardrail |
|---|---|---|---|
| DFU service presence | Update service UUID, control point, and data characteristics, pre- and post-pairing | Can an unauthenticated central even reach the update entry point? | Stop at reachability and version-check behaviour unless modified-image delivery is separately authorized |
| Signature enforcement | Version response, status and error codes on a malformed or truncated test transfer | Does the device reject unsigned or malformed input early and safely? | Use malformed test data on a resettable lab unit; never deliver a modified image to a unique sample |
| Rollback posture | Reported firmware version versus the oldest version the update path appears to accept | Is downgrade to a known-vulnerable version plausible? | Prove by version negotiation and documentation, not by actually downgrading a production unit |
| Provisioning window | When setup characteristics are writable: always, first boot, or button-gated window | Is the sensitive setup surface a permanent fixture or a timed window? | Test window expiry explicitly; a window that never closes is a finding |
| Credential transfer | What the app sends during Wi-Fi or account provisioning, and under what link security | Do credentials cross only an authenticated, encrypted link? | Tester-owned credentials and a tester access point only; capture, classify, and delete |
| Factory reset path | Whether reset clears bonds, provisioning data, and logs together | Does a returned or resold unit carry the previous owner's trust state? | Reset only lab units whose state is fully recorded first |

### Connection parameter and PHY observations

Record these for every captured session. They rarely make findings alone, but they explain sniffing gaps, MITM latency, and battery or reliability observations that otherwise look like security behaviour.

| Parameter | Where it appears | Why it belongs in the notes |
|---|---|---|
| Connection interval and slave latency | Connection request and parameter update procedures | Determines how much traffic a sniffer must follow and how responsive a relay MITM can be |
| Supervision timeout | Connection setup | Very short timeouts make relay and distance tests flaky; rule this out before blaming security controls |
| Channel map and hop behaviour | Link-layer capture over time | Explains capture loss that could otherwise be misreported as the device going silent |
| PHY selection (1M, 2M, coded) | Connection update and data traffic | Coded PHY extends range, which extends the realistic attacker distance in the Path section |
| Transmit power behaviour | Advertisements and connection RSSI trend | A device that shouts is sniffable and connectable from further away than the product story assumes |
| MTU and data length | ATT exchange after connection | Oversized application messages fragment here; fragmentation is where replay and reassembly mistakes live |


### Pairing association models: real security, not labels

The association model is selected from the IO capabilities and AuthReq flags exchanged in SMP Phase 1. The same product name can yield different models against different centrals — always report the negotiated model, the IO capabilities both sides declared, and whether LE Secure Connections or LE Legacy Pairing ran.

| Model | How it works | Passive eavesdropping resistance | Active MITM resistance | Honest limits |
|---|---|---|---|---|
| Just Works (Legacy) | TK is fixed at 0; STK derivation is observable from the pairing exchange | None in Legacy: a complete pairing capture can expose the key material derivation | None | Encryption after pairing still occurs, which is why padlock icons mislead; protection is against casual later listeners only, not the pairing-time observer |
| Just Works (LE Secure Connections) | ECDH P-256 exchange with no user verification of the public keys | Yes: ECDH prevents passive recovery from a capture alone | None: an active relay can substitute its own public keys undetected | Must be reported as "LESC, unauthenticated" — materially better than Legacy Just Works against passive capture, identical against active MITM |
| Passkey Entry (Legacy) | 6-digit passkey (about 20 bits of entropy) contributes the TK | Weak: legacy passkey exchange is structured so a captured exchange supports offline guessing of the low-entropy passkey | Present only if the user enters the value on the genuine peer; a relay that learns the passkey in real time defeats it | One variable at a time: state Legacy vs LESC explicitly; conflating them overstates or understates by an order of magnitude |
| Passkey Entry (LE Secure Connections) | Passkey authenticates the ECDH exchange bit-by-bit with commitments | Yes | Yes, when honestly performed: each bit commitment prevents a relay from adapting after seeing the peer value | Usability failure mode is real: fixed / printed passkeys (for example 000000 or a label value that never changes) collapse the model to a known secret |
| Numeric Comparison (LE Secure Connections only) | Both sides display a 6-digit value derived from both public keys and nonces; user confirms equality | Yes | Yes, when the user actually compares and rejects a mismatch | Fails in practice when firmware auto-confirms, when the user is trained to tap through, or when one side has no display and silently falls back |
| Out of Band (OOB) | Pairing data (address, cryptographic confirm / random values) transferred over NFC, QR, wired setup, or another channel | Depends on the OOB channel: strong if the channel is confidential and authenticated | Strongest of the four when the OOB channel itself resists observation and substitution | Legacy OOB with a static ticket, or OOB data sent in clear over the BLE link itself, voids the benefit; verify the channel, not the checkbox |
| No pairing (open GATT) | No SMP exchange at all; ATT runs in the clear | None | None | Sometimes correct for genuinely public data; a finding only when sensitive handles share the same open posture |

IO-capability steering, step by step (the mechanism behind most downgrade findings):

1. The central declares its IO capability in the Pairing Request; the peripheral answers in the Pairing Response. The pairing method table in the Core Specification maps the pair of capabilities to a model.
2. A central declaring NoInputNoOutput forces Just Works against most peripherals, regardless of what the peripheral could have supported with a richer peer.
3. The AuthReq flags matter independently: if neither side requires MITM protection, an authenticated model may never be selected even when capabilities allow it.
4. Therefore the test is two-dimensional: vary declared IO capability and vary the MITM-protection requirement separately, and log all four combinations. A device that selects Numeric Comparison only when the central demands MITM protection is differently flawed from one that never selects it.
5. Fixed-passkey check: if the product uses Passkey Entry, determine whether the passkey is random per attempt, per device, or a published constant. Only the first preserves the model.

### GATT enumeration methodology in depth

Enumeration is a procedure, not a tool run. Execute in this order and preserve the artefacts each step names.

| Step | Procedure | Artefact | Common miss |
|---|---|---|---|
| 1 | Discover all primary services by UUID, then by range, to catch services hidden from UUID-filtered discovery | Full handle range map | Tools that query by known UUIDs only and never walk the handle space |
| 2 | For each service, discover characteristics and all descriptors, including secondary services and included services | Service / characteristic / descriptor table with declarations | Stopping at the first vendor service and missing DFU or factory services later in the handle space |
| 3 | Read the characteristic value and, where present, the user description, presentation format, and aggregate format descriptors | Descriptor transcript | Descriptors naming internal firmware modules or test modes, never reviewed |
| 4 | Classify every characteristic on two axes: properties (what ATT allows) and observed permissions (what the stack enforces per security state) | Two-axis matrix: unauthenticated / encrypted-unauthenticated / authenticated | Single-axis reporting from properties alone |
| 5 | Probe notifications and indications separately; write the CCCD both ways and observe behaviour on disconnect / reconnect | Subscription transcript per state | Assuming a CCCD write that returned success means data will flow, or vice versa |
| 6 | Exercise long reads, long writes, and prepare / execute write queues where the application protocol fragments messages | Fragmentation notes | Reassembly flaws live only above one MTU; single-packet testing never reaches them |
| 7 | Repeat the entire map after pairing, after bonding + reconnection, and after an app-driven session | Three diffed maps, not one | App sessions sometimes unlock handles via an application-layer login; that gate must be distinguished from link-layer gating |
| 8 | Record ATT error codes verbatim per failed probe | Error-code column in the map | Paraphrasing errors destroys the evidence that distinguishes authentication from authorization failures |

ATT error codes worth naming in reports:

| Code | Name | What it proves |
|---|---|---|
| 0x05 | Insufficient Authentication | The handle requires an authenticated pairing; the control exists at this handle |
| 0x06 | Request Not Supported | The stack does not implement the procedure; not a security verdict by itself |
| 0x08 | Insufficient Authorization | Application-level authorization (beyond pairing) is being checked |
| 0x0E | Unlikely Error | Generic failure; investigate before claiming either a pass or a fail |
| 0x0F | Insufficient Encryption | Encryption is required but authentication is not; a weaker gate than 0x05 |
| 0x10 / 0x11 | Attribute Not Found / Not Long | Enumeration artefacts, not security controls |

### Published vulnerability families as case studies

These are specification- and implementation-class lessons, not exploit recipes. Each row states the published mechanism, the affected scope as disclosed, what an assessor tests today, and whether the issue is proven in the wild or lab-demonstrated. Lab-demonstrated must never be reported as in-the-wild exploitation.

| Family | Anchor | Mechanism in one line | Status / scope as published | What to test today |
|---|---|---|---|---|
| BlueBorne (2017) | CVE-2017-1000251 (Linux kernel L2CAP RCE), CVE-2017-1000250 (BlueZ SDP info leak), CVE-2017-0781 / CVE-2017-0782 (Android RCE), CVE-2017-14315 (Apple LEAP RCE), CVE-2017-8628 (Windows spoofing) | Pre-pairing implementation flaws in major OS Bluetooth stacks allowed code execution or disclosure with no user interaction (Armis disclosure, September 2017) | Proven by the disclosing researchers on then-current Android, Linux, Windows, and iOS versions; patches shipped in 2017 OS updates. Historical on patched systems; still relevant to unpatched embedded Linux / BlueZ fleets | Record OS / stack version precisely; a BlueBorne claim against a modern patched stack without version evidence is not credible |
| KNOB — Key Negotiation of Bluetooth (2019) | CVE-2019-9506; USENIX Security 2019 (Antonioli, Tippenhauer, Rasmussen) | BR/EDR encryption-key negotiation allowed an in-range attacker to force the negotiated entropy down to as little as 1 byte, then brute-force the session key | Specification-level flaw affecting BR/EDR broadly; Bluetooth SIG issued guidance and an erratum process; host-side enforcement of a minimum key size (at least 7 bytes per SIG update) is the fix pattern. A parallel BLE key-size negotiation study was published by the same authors (ACM TOPS 2020) | Where tooling exposes it, record negotiated key size; test whether the target enforces a minimum and disconnects on a low proposal |
| BIAS — Bluetooth Impersonation AttackS (2020) | CVE-2020-10135; IEEE S&P 2020; CERT/CC VU#647177 | BR/EDR legacy authentication was unilateral in the relevant flow, so an attacker could impersonate a previously bonded device and complete authentication without the link key, including by downgrading from Secure Connections and switching roles | Researchers reported all 30 tested devices (28 chip families) vulnerable at disclosure; fixes require host / firmware updates and Secure Connections Only mode where feasible. Lab-proven; chaining BIAS + KNOB was demonstrated by the authors | Test impersonation resistance only between tester-owned bonded pairs; record whether Secure Connections Only mode exists and whether legacy authentication is refused |
| BLURtooth (2020) | CVE-2020-9770 family reporting; CERT/CC VU#589825 | Cross-Transport Key Derivation (CTKD) abuse: pairing on one transport could overwrite keys on the other, enabling bonding-state manipulation on dual-mode devices (Bluetooth SIG statement, September 2020) | Affects dual-mode devices supporting CTKD in Core 4.2–5.0 era implementations as described by CERT/CC; mitigations restrict CTKD overwriting | On dual-mode targets, test whether a BLE pairing can alter Classic bonding state and vice versa; report transport pair explicitly |
| BLESA — BLE Spoofing Attack (2020) | CVE-2020-9770 (Apple assignment noted by Purdue researchers) | Reconnection authentication was optional or bypassable in several BLE stacks, so a client reconnecting to a known server could be fed spoofed data by a cloned server (Purdue University research) | Demonstrated against Linux BlueZ, Android, and iOS stacks at disclosure; Windows stack reported unaffected by the researchers; Apple shipped a fix in 2020 | Rogue-peripheral testing on reconnection (not only first pairing) is the modern form of this test; include a disconnect / reconnect cycle in every clone test |
| SweynTooth (2020) | Initial batch of 12 CVEs including CVE-2019-16336, CVE-2019-17519, CVE-2019-17517, CVE-2019-17518, CVE-2019-17520, CVE-2019-19194 (ASSET Group, Singapore University of Technology and Design) | BLE SDK implementation flaws across seven SoC vendors: link-layer length overflows, truncated L2CAP, public-key crash, and a Zero LTK Installation security bypass (CVE-2019-19194, Telink) | About 480 products identified by the researchers at disclosure; crash / deadlock classes dominate, with one clear security-bypass class. Lab-proven; the lesson is SDK provenance, not a single chip | Record SoC and SDK version in the fingerprint; a finding that names only the product brand misses the fleet implication |
| BrakTooth (2021) | 16 issue classes, 20+ CVE assignments including CVE-2021-28139 (ASSET Group, SUTD) | Bluetooth Classic LMP / baseband implementation flaws across multiple SoC vendors, ranging from deadlock and crash to arbitrary code execution in the worst class | Lab-proven against commercial Classic stacks; patch availability varied by vendor, and some end-of-life chips received no fix | Treat Classic stack provenance like BLE SDK provenance; crash-class testing only under explicit robustness scope with a reset plan |
| BLUFFS (2023) | CVE-2023-24023 and related session-key derivation research (Antonioli, EURECOM) | Attacks on BR/EDR session-key derivation forward / future secrecy, forcing known weak session keys across sessions against devices in the affected specification range | Academic disclosure with Bluetooth SIG engagement; reinforces that patched-on-paper and patched-in-fleet are different states | Do not claim BLUFFS against a target without stack-version evidence; use it to justify recording derivation-relevant version data |
| Airoha audio SDK flaws (2025) | CVE-2025-20700, CVE-2025-20701, CVE-2025-20702 (ERNW disclosure) | Missing authentication on a vendor GATT-based protocol in Airoha-based audio products allowed a proximate attacker to reach sensitive functions, including microphone-path abuse on affected headphone models | Vendor SDK class issue disclosed in 2025 with named affected product families; check current vendor advisories for patch state before reporting | The transferable lesson: vendor-proprietary GATT services beside the standard audio profiles are part of the Classic / dual-mode surface and must be enumerated too |

How to use case studies without overstating them:

- A case study justifies a test and a version question. It never substitutes for the test result on the actual target firmware.
- Distinguish three states in every report: specification flaw (affects conforming implementations), implementation flaw (affects a stack / SDK version), and configuration flaw (affects this product's choices). KNOB is primarily the first; SweynTooth and BrakTooth are the second; Just Works on a lock is the third.
- Outdated-technique flag: pre-4.2 passive key-recovery reasoning about BLE pairing applies to LE Legacy Pairing only. Repeating it against a target that demonstrably negotiates LE Secure Connections is an outdated claim and must be flagged as such in review.
- Outdated-technique flag: fixed-PIN reasoning about Classic applies to legacy PIN pairing. A Secure Connections Classic target is not assessed by trying 0000 and stopping; the fallback question is whether legacy pairing can be forced at all.

### Sniffing realities

Sniffing is the most over-claimed Bluetooth technique. The constraints below are physical and procedural, not tool preferences.

| Reality | Detail | Planning consequence |
|---|---|---|
| One connection, one follower | A low-cost BLE sniffer follows a single connection after locking onto its access address and channel map from the connection request | N simultaneous connections need N sniffers or an accepted gap; state which connections were witnessed |
| Miss the setup, miss the session | Without the CONNECT_IND exchange, the hop parameters and channel map are unknown and later data channels cannot be followed reliably | Start capture before initiating any connection; a capture begun mid-session supports metadata claims only |
| Advertising is easy, data is earned | Advertisements on channels 37 / 38 / 39 are receivable by any scanner; connected data hops across up to 37 data channels | Never present advertisement visibility as evidence that connected traffic was captured |
| Classic capture is harder | BR/EDR hops at 1600 hops/second across 79 channels and needs the clock / address of a piconet participant or wideband capture | Host-side logs from a tester central are often the honest substitute; label them as host-side, never as over-the-air capture |
| Encrypted payloads stay encrypted | Without the session keys, a sniffer shows link-layer headers, lengths, timing, and channel behaviour, not ATT payloads | Classify captures as metadata-only unless keys were legitimately available (tester-owned link, debug key export from a tester stack) |
| Coded PHY and 2M PHY change capture | Sniffer hardware and firmware must support the PHY in use; a 1M-only sniffer silently misses a 2M or Coded session | Record PHY per session and verify sniffer support before the window, in the lab |
| Range is a setup property | RSSI, antenna, and building materials decide what was receivable; a missed packet may be RF, not device silence | Correlate sniffer loss with a second observer (host log) before reporting a gap as device behaviour |
| Ubertooth-class and dongle-class hardware differ | Wideband Classic-capable capture hardware and low-cost BLE dongle sniffers solve different problems and fail differently | Name the capture hardware class in evidence; do not let a dongle result carry a Classic claim |

### Key negotiation and entropy assessment

| Check | Procedure | Pass signal | Fail signal |
|---|---|---|---|
| Negotiated key size (BR/EDR) | Read the negotiated encryption key size from host / controller logs for tester links | Size at the product's documented maximum (commonly 16 bytes) | Reduced size accepted silently — the KNOB condition |
| Minimum-size enforcement | From a tester central, propose a reduced key size where tooling allows | Target refuses or disconnects | Link encrypts at the reduced size |
| LE max key size in SMP | Record the maximum encryption key size exchanged in Pairing Request / Response (spec range 7–16 bytes) | 16 bytes negotiated | A smaller ceiling with no product justification |
| Session-key freshness | Compare behaviour across reconnections: does each session derive fresh keys from stored long-term material? | Fresh session keys per connection | Identical observable session behaviour suggesting key reuse — escalate to stack-version review (BLUFFS class) |
| Randomness provenance | No black-box test proves RNG quality; record SoC / SDK identity and check it against published RNG advisories | No known advisory for the recorded version | Version appears in a published weak-RNG advisory — report as provenance risk, not as a proven break |

### Privacy assessment: addresses and resolvability

Address types (Core Specification taxonomy): public address; random static address; random private non-resolvable address; random private resolvable address (RPA). Only the last two rotate, and only RPA can be resolved by a bonded peer holding the Identity Resolving Key (IRK).

| Test | Procedure | Evidence | Verdict logic |
|---|---|---|---|
| Address-type identification | Classify the address from advertisement header bits and behaviour across power cycles | Type + timestamps | A public or static address on a personal device is a standing tracking identifier |
| Rotation interval measurement | Log advertisements continuously; timestamp each address change | Interval distribution, not a single interval | Very long intervals, or rotation only on reboot, weaken the privacy claim proportionally |
| RPA resolution check (tester bond) | Bond a tester central, then verify it can resolve the target's rotating addresses from the distributed IRK while a non-bonded scanner cannot link them | Resolution succeeds for the bonded peer only | If a non-bonded observer can still link rotations, the linkage is coming from the payload — go to the next row |
| Payload linkage audit | Diff advertisement payloads across rotations field by field | Field-by-field stability table | Any stable unique field (serial, fixed manufacturer ID per unit, monotonic counter with a known start) defeats rotation |
| IRK distribution review | During bonding, record whether the IRK is distributed and to whom; review how many peers accumulate resolving capability over the product's life | Key-distribution transcript | Every bonded peer gains permanent re-identification capability; a large bond list is a privacy exposure, not only a security one |
| Classic discoverability window | Measure how long a Classic target stays discoverable after a pairing action | Window duration | A permanent or long discoverable window is the Classic equivalent of a static BLE address |

### HID injection class: scoping only

HID acceptance is high impact because an accepted HID peer is a keyboard: it does not need a further vulnerability to type. Scope it narrowly and prove it benignly.

| Rule | Detail |
|---|---|
| In-scope proof | Pair a tester HID device to a tester-owned host (tester laptop / phone) and type a benign, pre-agreed string into a tester document. That is the complete proof. |
| Never in scope | Typing into a third-party host, a shared workstation, or any system not listed as a tester central in the authorization record |
| What to record | Whether HID pairing required an authenticated model, whether a previously bonded HID identity is trusted on reconnection, and whether the host distinguishes a new HID peer from a returning one |
| BLE variant | HID over GATT (HOGP) inherits the BLE pairing verdict: a Just Works HOGP bond is a Just Works keyboard |
| Classic variant | Classic HID with legacy pairing and a fixed PIN is the weakest observed combination; record pairing mode alongside profile acceptance |
| Rating guidance | Rate the pairing + acceptance combination, not the profile alone: authenticated pairing plus presence confirmation is a control; unauthenticated acceptance is the finding |

### Detection and hardening verification hooks

Use these during Phase 7 retests; each hook names the observable that proves the control, not the setting that claims it.

| Control claimed | Observable proof | Not proof |
|---|---|---|
| "Pairing now requires authentication" | Unauthenticated enumeration returns ATT 0x05 / 0x0F on the previously open handles, and Just Works steering is refused | A settings screenshot or a datasheet line |
| "Bond overwrite is fixed" | Second-central attempt triggers an on-device prompt or is refused while a bond exists; legitimate owner re-pairing still succeeds | Deleting all bonds in the test and reporting the empty state |
| "Privacy is fixed" | Fresh longitudinal capture shows rotation at the documented interval with no stable unique payload field | A five-minute scan showing one address change |
| "Legacy pairing is disabled" | Legacy-only central is refused on both transports the product supports | A successful Secure Connections pairing (which proves only that the strong path works) |
| "Debug service is removed" | Full handle-range walk on production firmware shows no UART / factory service in either security state | Absence from the app UI or from a UUID-filtered discovery |

### Adversary grounding

Public-source grounding only. Bluetooth proximity work is dominated in public reporting by researchers, red teams, and criminal proximity abuse (for example relay and impersonation against consumer devices), not by a rich named-APT Bluetooth corpus — say so plainly rather than inventing actor attributions.

| Public source class | What it actually documents | How it grounds this skill |
|---|---|---|
| MITRE ATT&CK, Exfiltration Over Bluetooth (T1011.001) | Adversaries exfiltrating data over a Bluetooth medium once a foothold exists | Grounds the rogue-central / data-exposure path: GATT exposure is an exfiltration channel, not only a local curiosity |
| MITRE ATT&CK, Adversary-in-the-Middle (T1557) | Interception and relay as a named adversary behaviour class | Grounds the relay-MITM phase: the test mirrors a catalogued behaviour, with Numeric Comparison / Passkey as the controls that break it |
| MITRE ATT&CK, Hardware Additions (T1200) | Introduced hardware (including keystroke-injection class devices) as an initial-access vector; public references note red-team use more than APT use | Grounds HID scoping: the HID test exists because the behaviour class is catalogued, and its proof stays on tester hosts |
| MITRE ATT&CK, Network Sniffing (T1040) | Passive collection from a network medium | Grounds the sniffing phase and its metadata claims; also bounds them — sniffing is collection, not automatic decryption |
| Peer-reviewed disclosure corpus (USENIX Security, IEEE S&P) | KNOB (2019), BIAS (2020), BLUFFS (2023): specification-level flaws proven on commercial devices by academic teams | Grounds downgrade and impersonation testing as proven-in-lab classes with vendor-confirmed specification impact |
| Vendor / SIG security notices and CERT/CC notes (VU#647177 for BIAS, VU#589825 for BLURtooth, VU#304763-era BlueBorne coordination) | Coordinated scope, affected versions, and fix guidance | Grounds version-anchored reporting: the notice, not the blog summary, is the citation of record |
| Practitioner knowledge bases (for example HackTricks Bluetooth methodology pages) | Consolidated enumeration and tooling practice from the assessment community | Grounds procedure ordering (enumerate unauthenticated first) as community-standard practice; never cited as proof of a vulnerability |
| Proven-in-the-wild vs lab-only line | BlueBorne received mass patching under active concern in 2017; KNOB / BIAS / BLUFFS are lab-proven with no comparably documented mass in-the-wild campaign in public sources | Reports must carry this distinction per finding family; importing a lab class into a "being exploited" sentence without a source is a fabrication |

### Extended advertising, periodic advertising, and LE Audio surfaces (Core 5.0–5.4)

Newer features are not automatically safer features; each adds a surface that older test plans never enumerate.

| Feature | Version anchor | What to enumerate | Failure mode to test |
|---|---|---|---|
| Extended advertising | Core 5.0 | Secondary advertising channels, chained advertising data, larger payloads split across PDUs | Fingerprinting data that moved out of the primary advertisement but is still public; inconsistent payload between primary and extended data |
| Periodic advertising | Core 5.0, enhanced 5.4 (PAwR) | Sync behaviour, response slots, whether periodic payloads carry state | State leakage at scale: periodic payloads are built for many listeners, so any sensitive field in them is broadcast by design |
| Encrypted Advertising Data | Core 5.4 | Which fields are encrypted, key distribution for decrypting peers | Partial encryption that leaves the identifying field in clear while encrypting the innocuous one |
| LE Audio / isochronous channels | Core 5.2 | Broadcast audio (Auracast-style) vs unicast groups, broadcast code handling | Broadcast audio is intentionally receivable; the finding is sensitive content on a broadcast stream, or a weak / default broadcast code treated as a secret |
| Enhanced ATT (EATT) | Core 5.2 | Multiple concurrent ATT bearers, per-bearer security | A permission enforced on the legacy bearer but not re-checked identically on an enhanced bearer |
| GATT caching / database hash | Core 5.1 | Service Changed indications, database hash characteristic behaviour | Stale client caches hiding a firmware change during retest; always force a fresh discovery for verdict captures |
| Channel Sounding | Core 6.0 | Ranging configuration, whether distance is used as an authorization input | Distance-as-security claims without a ranging test plan; record as untested rather than assumed |

### Classic Bluetooth deep checks

| Check | Procedure | Evidence | Notes |
|---|---|---|---|
| LMP feature-mask review | From tester link setup, record which features the target advertises (Secure Connections support, extended features pages) | Feature transcript | BIAS preconditions include Secure Connections support claims that can be manipulated; the mask is the starting evidence |
| Role-switch behaviour | Observe whether the target accepts a role switch during authentication on tester links | Link transcript | Role switching is a step in the published BIAS flow; acceptance alone is not a vulnerability, but belongs in the transcript |
| Encryption-mode negotiation | Record the encryption mode negotiated on tester links (legacy vs Secure Connections) | Mode per session | A session that silently lands on the weaker mode is a downgrade observation |
| SDP record completeness | Walk all SDP records, including vendor records with no public profile | Full record dump | Records reveal RFCOMM channels and profile versions that inquiry alone never shows |
| eSCO / SCO voice paths | Note whether synchronous voice links can be established by a tester peer | Session result | Voice-path acceptance on an audio target is a microphone / speaker trust decision |
| Classic + BLE simultaneous (dual-mode) | Enumerate both transports in the same session and compare identity, name, and bonding state | Paired-transport map | Inconsistent identity across transports is a clone-detection failure waiting to be used |
| Legacy pairing PIN entropy | On lab units only, determine whether the PIN is fixed, derived, or user-set | Pairing transcript + product documentation | A derived PIN (from address or serial) is the Classic analogue of a default WPS PIN |
| Unauthenticated RFCOMM data | Connect to each SPP channel from a tester central and send only the pre-agreed benign probe | Response transcript per channel | Command interpreters behind SPP (AT-style, proprietary binary) must be inventoried, not fuzzed, under this skill |

### Robustness and fuzzing scoping (separate authorization)

Stack-crash classes (SweynTooth, BrakTooth) tempt testers into ad-hoc malformed-packet work. Keep it bounded:

| Rule | Detail |
|---|---|
| Separate scope line | Malformed LMP / LL / L2CAP / ATT work is authorized separately from enumeration and pairing work, with its own target list of resettable lab units |
| One malformed variable at a time | A crash claim must name the field, the value class, and the exact resulting state (crash, deadlock, reboot, silent disconnect) |
| Stop at first instability per class | Reproducing a known CVE class once is evidence; repeated crashing is disruption, not rigour |
| Recovery proof required | Every robustness run ends with the unit recovered to baseline or recorded as unrecovered with the owner notified |
| No third-party exposure | Robustness work never runs in a shared RF environment where a malformed exchange could reach a non-target device |
| CVE-matching discipline | Matching a target's behaviour to a published CVE requires SoC + SDK / stack version evidence; behaviour alone suggests, it does not assign |

### Detection engineering notes for Bluetooth findings

Bluetooth detection is thin in most environments; give the client observables they can actually collect.

| Observable | Source | What it suggests |
|---|---|---|
| Pairing events outside a setup window | Host stack logs on managed centrals (phones / laptops under management) | Unexpected bonding activity against managed assets |
| New bond records for known peripherals | OS bond-store inventory diffs | Bond overwrite or rogue pairing against a managed central |
| Repeated connection / disconnect cycles from one address | Gateway or companion-app telemetry where present | Downgrade probing or MITM rehearsal behaviour |
| Advertisement clones (same name / services, different address behaviour) | Periodic RF surveys in sensitive sites | Rogue-peripheral preparation; compare against the authorized device inventory |
| GATT writes from unrecognized centrals | Peripheral-side logging where firmware supports it | The strongest signal and the rarest: most peripherals log nothing. State that gap as a detection finding when it matters |

### Cross-checks that prevent the classic false findings

| Tempting claim | Required cross-check | Correct claim if the check fails |
|---|---|---|
| "Traffic is encrypted, therefore secure" | Identify pairing type and association model from the SMP transcript | "Traffic is encrypted under an unauthenticated pairing" (or the model actually proven) |
| "Device uses Secure Connections" | Confirm LESC in the pairing exchange, not the datasheet or the Core version on the box | "Device supports a Core version that includes LESC; the observed pairing was Legacy" |
| "Address rotation prevents tracking" | Run the payload-linkage audit across at least two rotations | "Addresses rotate; tracking resistance was not established because the payload still links rotations" |
| "Sniffing recovered the key" | Show the complete pairing capture, the pairing type, and the derivation inputs | Downgrade the claim to metadata / plaintext exposure, whichever the capture actually shows |
| "Firmware X is vulnerable to SweynTooth" | Match SoC and SDK version to the disclosure's affected list | "Firmware X uses an SoC family named in the disclosure; affected-version status is unconfirmed" |
| "HID is supported, therefore injection is possible" | Complete the scoped tester-host proof (pairing model + acceptance) | "HID profile is present; injection was not proven under the scoped proof" |

### Bonding and key-storage depth

Pairing creates keys; bonding stores them. Most durable-access findings live in storage behaviour, not in the pairing ceremony itself.

| Key / record | Created when | Stored where | Test that exposes its handling |
|---|---|---|---|
| LTK (Long Term Key) | LE Legacy distribution or LESC derivation | Both peers' bond stores | Delete on one side only and observe reconnection behaviour (Phase 3, step 7) |
| IRK (Identity Resolving Key) | Distributed during bonding when RPA privacy is used | Every bonded peer | Count how many peers accumulate resolving capability over the product's life |
| CSRK (Connection Signature Resolving Key) | Distributed where signed writes are used | Bond store | Signed-write acceptance from a peer whose CSRK should have been revoked |
| BR/EDR link key | Classic pairing | Host bond store | Cross-transport test: whether CTKD lets a BLE event disturb this record (BLURtooth class) |
| Bond record metadata | Bonding | Peripheral flash / host database | Factory-reset test: whether reset actually clears records or only hides them from the UI |

Bond-store edge cases to probe on lab units:

| Edge case | Probe | Finding shape |
|---|---|---|
| Bond-list exhaustion | Fill the bond list with tester centrals to the documented cap | Whether the device evicts the oldest bond silently, refuses new bonds, or corrupts its store |
| Duplicate-identity bonds | Bond the same identity address twice via different RPAs | Whether the store deduplicates by identity or accumulates phantom entries toward exhaustion |
| Corrupted-store recovery | Only where the lab plan explicitly includes it and the unit is resettable | Whether a damaged store fails open (unauthenticated access) or closed (re-pairing required) |
| Reset asymmetry | Factory-reset the peripheral, then reconnect a previously bonded central | Whether the central's stale keys produce a clean re-pairing demand or a confusing half-trusted state |

### Companion-app trust depth

The app is half the system. Extend Phase 6 with these checks whenever an app is in scope:

| Check | Procedure | Pass signal | Fail signal |
|---|---|---|---|
| Peripheral identity binding | Clone test from Phase 5, then inspect what the app used to decide trust | A cryptographic identity or an authenticated first bond gates trust | Name, advertised UUID, or RSSI proximity alone gates trust |
| First-bond ceremony | Observe the very first pairing from a fresh app install | User is told what is being trusted, with a verification step matching the association model | Silent background bonding on first sight of a matching advertisement |
| Token and secret handling | Observe (tester accounts only) what the app sends a clone: account tokens, Wi-Fi credentials, unlock commands | Secrets sent only over an authenticated, encrypted link to a verified peripheral | Any secret sent to an unverified clone, in any link state |
| Debug and logging hygiene | Review app-visible logs and exported diagnostics for GATT payloads and keys | Payloads and key material absent from logs | Link keys, passkeys, or credential payloads present in shareable logs |
| Update and downgrade prompts | Observe how the app offers peripheral firmware updates | Signed-image flow with version display | App pushes an image fetched over an unauthenticated channel or accepts a lower version silently |
| Account-to-device binding | Sign the tester account out, use a second tester account, and observe device access | Device access follows an explicit ownership model | Any signed-in account (or none) gains full device control via BLE proximity alone |
| Offline behaviour | Use the app with the phone offline against the bonded peripheral | Behaviour matches the documented offline model | Offline mode silently drops an authentication step that online mode enforces |

### Proximity and range honesty

| Claim form | Required support | Forbidden shortcut |
|---|---|---|
| "Reachable from outside the building" | A measured test from the named position, with PHY, transmit power, and building materials noted | Extrapolating from an in-room RSSI reading |
| "Long-range Coded PHY extends exposure" | A capture or connection on Coded PHY at the stated distance class | Citing the specification's theoretical range as the product's range |
| "Relay extends range arbitrarily" | A relay proof between tester endpoints, with latency noted | Asserting internet-relay feasibility from a same-room relay alone |
| "Attacker needs to be nearby" | State the tested distance and the untested remainder | Using "nearby" as an unquantified severity discount |

### Session transcript template

Every active session in the evidence pack follows this shape, so a second tester can replay the reasoning without the first tester's memory.

| Field | Content |
|---|---|
| Session ID / target ID | The Phase 0 identifier, used in the capture filename |
| Date, start / end (with timezone) | Wall-clock bounds of the session |
| Tester central | Hardware, OS / stack version, address and address type used |
| Target state at start | Firmware, bond state, battery / power state, physical controls in place |
| Security state progression | Unauthenticated, then each pairing state, in the order actually visited |
| Actions in order | Numbered, one variable changed per downgrade step |
| Artefacts produced | Capture files, GATT maps, transcripts, with hashes where the pack requires them |
| Anomalies | Anything unexpected, including suspected RF artefacts, marked as unexplained rather than explained away |
| State at end | Bonds present, values written, teardown actions taken |

### Finding-to-layer tagging reference

Tag every finding with exactly one primary layer so remediation lands with the right owner.

| Layer tag | Owner who can fix it | Example finding |
|---|---|---|
| Discovery | Firmware / product configuration | Always-connectable advertising with a static address |
| Pairing | Stack configuration / firmware | Just Works negotiated despite Numeric Comparison capability on both sides |
| Bonding | Firmware | Bond overwrite without presence proof |
| GATT | Firmware | Sensitive characteristic writable unauthenticated |
| Application | Firmware + app teams jointly | Replayable unlock command with no counter or message authentication |
| Privacy | Product / firmware | Stable serial in advertisements defeating RPA rotation |
| Stack / SDK | Vendor + product jointly | SoC SDK version matching a published SweynTooth-class advisory |
| App | App team | Companion app sends account tokens to an unverified clone |

### Quick decision table: which test family answers which client question

| Client question | Test family that answers it | Phase |
|---|---|---|
| "Can a stranger read our sensor data?" | Unauthenticated GATT enumeration and subscription sweep | Phase 2 |
| "Can a stranger control the device?" | Benign write probes in both security states, plus rogue-central replay | Phases 2 and 5 |
| "Is our pairing actually secure?" | Association-model matrix with IO-capability and MITM-requirement variation | Phase 3 |
| "Can someone get in once and stay in?" | Bond persistence and bond-overwrite tests with a second central | Phase 3 |
| "Can our traffic be listened to?" | Pairing-type-aware sniffing with honest capture classification | Phase 4 |
| "Can our product be tracked?" | Longitudinal privacy capture with payload-linkage audit | Phases 1 and 4 |
| "Can our app be fooled by a fake device?" | Rogue-peripheral clone test, including a reconnection cycle (BLESA lesson) | Phase 5 |
| "Did the firmware update fix it?" | Handle-by-handle retest diff plus the full downgrade matrix, on the named new firmware | Phase 7 |

### ATT wire forensics: opcodes and error semantics

A GATT map built only from a phone UI hides which ATT operations the server actually honoured. Record the opcode-level transcript for every verdict-bearing probe; the opcode plus the error code is the smallest unit of reproducible evidence in this skill.

| ATT PDU | Opcode | What it proves when it succeeds | Assessor trap |
|---|---|---|---|
| Exchange MTU Request / Response | `0x02` / `0x03` | Both sides agree an ATT_MTU; values longer than MTU-3 need blob/prepare procedures | A large negotiated MTU on the tester central does not mean the companion app negotiates it; test with the app's MTU too |
| Find Information Request / Response | `0x04` / `0x05` | Handle-to-UUID mapping inside a range, including descriptors | Stopping at the first response page truncates the map; follow the handle range to `0xFFFF` |
| Read By Type Request / Response | `0x08` / `0x09` | Characteristic declarations (type `0x2803`) and values by UUID | A UUID-filtered read can reach a value whose handle was never enumerated; absence from discovery is not absence from the server |
| Read Request / Response | `0x0A` / `0x0B` | Plain handle read in the current security state | A truncated value at MTU-3 is not the whole value; follow with Read Blob before classifying sensitivity |
| Read Blob Request / Response | `0x0C` / `0x0D` | Continuation of a long value at an offset | Offset handling is a classic boundary bug; record exact offsets used, stay inside the agreed robustness scope |
| Read Multiple Request / Response | `0x0E` / `0x0F` | Several handle values in one exchange | Per-handle permission checks must still apply; a bundle that leaks one protected value beside public ones is a finding |
| Read By Group Type Request / Response | `0x10` / `0x11` | Primary service ranges (type `0x2800`) | Secondary services (`0x2801`) and included services need their own pass or the map understates the surface |
| Write Request / Response | `0x12` / `0x13` | Confirmed write; the response (or Error Response) is the verdict | The response confirms ATT acceptance, not application effect; read back or observe the physical/app effect |
| Prepare Write / Execute Write | `0x16`/`0x17`, `0x18`/`0x19` | Queued long writes committed or cancelled atomically | A queue that survives disconnect, or executes after a security-state change, breaks the atomicity assumption; test commit-after-reconnect in scope |
| Handle Value Notification | `0x1B` | Server pushes a value with no acknowledgement | Notifications flow only after the CCCD (`0x2902`) is set to `0x0001`; a server notifying without CCCD enablement is non-conformant and leaky |
| Handle Value Indication / Confirmation | `0x1D` / `0x1E` | Acknowledged push; server must wait for confirmation before the next indication | Indication flooding or missing-confirmation handling is a robustness observation, not a security verdict by itself |
| Write Command | `0x52` | Unacknowledged write; no Error Response is ever returned | Silence proves nothing: neither acceptance nor permission. Never rate a write-command probe without readback or observed effect |
| Signed Write Command | `0xD2` | Write authenticated by a CSRK signature and sign counter, without link encryption | Replay protection rests on the counter; a server accepting a repeated counter value, or a signature from a deleted bond's CSRK, is a concrete finding |

Error Response (`0x01`) carries the failing request opcode, the handle in error, and one error code. The codes that change a verdict:

| Error code | Name | Correct interpretation |
|---|---|---|
| `0x02` / `0x03` | Read / Write Not Permitted | The attribute forbids the operation outright in every state; not a pairing problem |
| `0x05` | Insufficient Authentication | Pairing (or a stronger association model) is required first; retry after pairing separates authentication from authorization |
| `0x08` | Insufficient Authorization | The application layer refused this client even though the link state may be adequate; look for an app-level enrolment gate |
| `0x0C` | Encryption Key Size Too Short | The link is encrypted but below the attribute's minimum key size; this is the KNOB-class negotiation surfacing at ATT level |
| `0x0D` | Invalid Attribute Value Length | The length itself was rejected; useful format oracle when probing a command characteristic with benign values |
| `0x0F` | Insufficient Encryption | Encryption must start (existing bond or new pairing) before access; distinct from `0x05`, which demands authentication strength |

Two evidence rules follow. First, the same handle probed in three states — unauthenticated, encrypted-unauthenticated (Just Works), authenticated — with the three error codes recorded, is worth more than a paragraph claiming a characteristic is "protected". Second, a server that answers `0x05` before pairing and then serves the value after Just Works pairing has an authentication requirement satisfied by an unauthenticated model; name that precisely instead of calling the control absent or present.

### SMP feature-exchange byte anatomy

Pairing verdicts should quote the Pairing Request (`0x01`) and Pairing Response (`0x02`) fields, not a UI label. Each is seven octets: code, IO capability, OOB data flag, AuthReq, maximum encryption key size, initiator key distribution, responder key distribution.

| Field | Values that matter | What the assessor reads from it |
|---|---|---|
| IO capability | `0x00` DisplayOnly, `0x01` DisplayYesNo, `0x02` KeyboardOnly, `0x03` NoInputNoOutput, `0x04` KeyboardDisplay | Together with the peer's capability and the MITM flag, this selects Just Works, Numeric Comparison, or Passkey Entry; a peripheral claiming `0x03` can never offer an authenticated model |
| OOB data flag | `0x00` not present, `0x01` remote OOB data present | OOB claimed but never actually provisioned is a downgrade path: the flag steers model selection before any OOB secret is proven |
| AuthReq bit 0–1 | Bonding flags: no bonding, bonding | Bonding requested by a stranger central should not silently create a durable bond on a sensitive peripheral |
| AuthReq bit 2 | MITM protection required | Clear on both sides means Just Works is acceptable to both; set on one side forces an authenticated model or failure |
| AuthReq bit 3 | LE Secure Connections (SC) | Clear means legacy pairing is on the table even between 4.2+ devices; this single bit is the downgrade matrix's first variable |
| AuthReq bit 4 | Keypress notifications (Passkey Entry) | Presence/absence changes what a shoulder-surfing or relay observer learns during passkey entry |
| AuthReq bit 5 | CT2 (cross-transport key derivation, H7 function) | Set means keys may be derived across BR/EDR and LE; the BLURtooth lesson is to record it, not assume it |
| Max encryption key size | 7–16 octets (56–128 bits) | The negotiated size is the minimum of the two offers; a 7-octet offer from the target is a finding even if the tester central offered 16 |
| Key distribution bits | bit 0 EncKey (LTK), bit 1 IdKey (IRK + identity address), bit 2 SignKey (CSRK), bit 3 LinkKey (BR/EDR) | What phase 3 will hand over; an IRK distributed to an unauthenticated bond defeats address privacy for that peer permanently |

The rest of the SMP command set frames the transcript: Pairing Confirm (`0x03`) and Pairing Random (`0x04`) carry the legacy commitment exchange; Pairing Public Key (`0x0C`) and Pairing DHKey Check (`0x0D`) are the Secure Connections equivalents; Security Request (`0x0B`) is the peripheral asking the central to start security — a peripheral that never sends it and serves data anyway has told you its model. Pairing Failed (`0x05`) reason codes worth quoting verbatim: `0x03` Authentication Requirements (the peer's requirements cannot be met — often the downgrade refusal you want to prove), `0x04` Confirm Value Failed, `0x06` Encryption Key Size, `0x09` Repeated Attempts (rate limiting exists; record the lockout behaviour), `0x0B` DHKey Check Failed, `0x0C` Numeric Comparison Failed, `0x0E` Cross-transport Key Derivation Not Allowed. A refusal with a reason code is evidence a control fired; a silent disconnect is evidence only that something stopped.

### Enterprise BLE detection telemetry

Where the client operates BLE at scale (asset tags, locks, medical-adjacent fleets), the assessment should state what a defender could have seen. These signals are buildable from commodity scanning sensors and controller logs; none requires decrypting payloads.

| Signal | Source | Detection logic | Known false positive |
|---|---|---|---|
| Unknown connectable advertiser | Fixed scanners, advertisement log | New identity address (or unresolvable RPA with a stable payload fingerprint) advertising connectably inside a controlled area for longer than the site threshold | Visitor wearables and phones; scope the rule to the client's service UUIDs or manufacturer ID |
| Duplicate identity | Scanner mesh | Same identity address heard simultaneously at two sensors whose coverage does not overlap | Legitimate device moved quickly between scans; require overlapping timestamps, not sequential sightings |
| RPA churn anomaly | Advertisement log | One payload fingerprint rotating addresses far faster or slower than the fleet baseline | Firmware update changing the rotation timer; baseline per firmware version |
| Bond-state surprise | Peripheral or gateway logs | New bond created outside a maintenance window, or bond count at cap with evictions | Legitimate re-provisioning; join against change tickets before alerting |
| GATT fingerprint drift | Periodic authorised enumeration | Service/characteristic UUID set hash changes without a firmware-version change | Vendor silently enabling a service by configuration; still worth a ticket, not an incident |
| Connection-parameter outlier | Gateway/central logs | Connection interval, latency, or supervision timeout far outside the fleet profile for that device class | A different central (phone vs gateway) legitimately negotiates differently; segment by central type |
| Pairing failure burst | SMP/host logs | Repeated Pairing Failed `0x09`/`0x04` against one peripheral in a short window | A misconfigured legitimate central retrying; identify the central before calling it probing |

The reporting rule mirrors the rest of this skill: a detection claim names the sensor placement, the observation window, and the baseline it was compared against. "No rogue BLE was detected" from a single laptop scan in one room is a coverage statement, not a security verdict.

### Offline evidence decoder: SMP pairing and ATT errors

Run this against hex copied from a capture (tester-owned traffic) to produce the field-level record the sections above require. It parses only; it transmits nothing.

```python
#!/usr/bin/env python3
"""Decode an SMP Pairing Request/Response or an ATT Error Response from hex."""
import sys

IO_CAPS = {0: "DisplayOnly", 1: "DisplayYesNo", 2: "KeyboardOnly",
           3: "NoInputNoOutput", 4: "KeyboardDisplay"}
ATT_ERRORS = {0x01: "Invalid Handle", 0x02: "Read Not Permitted",
              0x03: "Write Not Permitted", 0x04: "Invalid PDU",
              0x05: "Insufficient Authentication", 0x06: "Request Not Supported",
              0x07: "Invalid Offset", 0x08: "Insufficient Authorization",
              0x09: "Prepare Queue Full", 0x0A: "Attribute Not Found",
              0x0B: "Attribute Not Long", 0x0C: "Encryption Key Size Too Short",
              0x0D: "Invalid Attribute Value Length", 0x0E: "Unlikely Error",
              0x0F: "Insufficient Encryption"}
KEY_DIST = [(0, "EncKey/LTK"), (1, "IdKey/IRK"), (2, "SignKey/CSRK"),
            (3, "LinkKey/BR-EDR")]

def decode_smp_pairing(data: bytes) -> dict:
    if len(data) != 7 or data[0] not in (0x01, 0x02):
        raise ValueError("expected 7-octet SMP Pairing Request (01) or Response (02)")
    auth = data[3]
    return {
        "message": "Pairing Request" if data[0] == 0x01 else "Pairing Response",
        "io_capability": IO_CAPS.get(data[1], f"reserved 0x{data[1]:02x}"),
        "oob_data_present": data[2] == 0x01,
        "bonding": bool(auth & 0x03),
        "mitm_required": bool(auth & 0x04),
        "le_secure_connections": bool(auth & 0x08),
        "keypress_notifications": bool(auth & 0x10),
        "ct2_cross_transport": bool(auth & 0x20),
        "max_key_size_octets": data[4],
        "initiator_key_dist": [n for b, n in KEY_DIST if data[5] >> b & 1],
        "responder_key_dist": [n for b, n in KEY_DIST if data[6] >> b & 1],
    }

def decode_att_error(data: bytes) -> dict:
    if len(data) != 5 or data[0] != 0x01:
        raise ValueError("expected 5-octet ATT Error Response (01 ...)")
    return {
        "failing_request_opcode": f"0x{data[1]:02x}",
        "handle_in_error": f"0x{int.from_bytes(data[2:4], 'little'):04x}",
        "error": ATT_ERRORS.get(data[4], f"application/profile code 0x{data[4]:02x}"),
    }

if __name__ == "__main__":
    raw = bytes.fromhex(sys.argv[1].replace(":", "").replace(" ", ""))
    # SMP pairing PDUs are 7 octets starting 01/02; ATT errors are 5 starting 01.
    print(decode_smp_pairing(raw) if len(raw) == 7 else decode_att_error(raw))
```

Example: `01 01 00 2d 10 07 07` decodes as a Pairing Request from a DisplayYesNo central, no OOB data, bonding + MITM + Secure Connections + CT2 set, 16-octet maximum key size, distributing EncKey, IdKey, and SignKey in both directions — the authenticated profile a sensitive peripheral should demand. Contrast `01 03 00 01 07 01 01`: NoInputNoOutput, bonding only, no MITM, no Secure Connections, 7-octet key ceiling — legacy Just Works with the weakest negotiable key size, whatever the product page claims. Keep the decoder output beside the capture hash in the evidence pack so the pairing verdict is checkable without reopening the capture.

## Tooling
> [!TIP]
> Tooling is described by role and concept. Use maintained, well-known Bluetooth tooling from your platform; verify radio compatibility before the engagement, because chipset and firmware support decides what is possible far more than software choice does.

### Host and central tooling
- A general-purpose BLE central on a laptop or phone for interactive GATT work: connect, discover, read, write, and subscribe, with a visible log of requests, responses, and ATT errors.
- The operating system's Bluetooth stack utilities and host controller logs on the tester central: pairing records, key storage state, and the stack's own account of negotiated security.
- A scriptable central library for repeatable tests: scripted read and write sweeps, pairing variations, and reconnection loops produce evidence that manual clicking cannot reproduce consistently.
- The vendor companion app, instrumented only by observation: screen recordings of pairing prompts and error behaviour are evidence the report will need.

### Sniffing hardware and software concepts
- A dedicated BLE sniffer: low-cost dongle-class hardware with sniffer firmware, or a software-defined approach, feeding a packet analyser. One sniffer follows one connection; plan hardware per simultaneous connection you must witness.
- Classic-capable capture: a wideband or Classic-aware sniffer where available, supplemented honestly by host-side logs labelled as such.
- Wireshark with Bluetooth dissectors as the analysis centre: BLE link layer, ATT, SMP, and L2CAP views, plus Classic profiles where the capture supports them. Save captures with target identifiers and phase labels; apply display filters per question rather than scrolling.
- Advertisement logging tooling for longitudinal privacy work: a quiet logger that timestamps every advertisement from the target for hours, so rotation and payload claims rest on data, not impressions.

### MITM and rogue peer tooling
- Two independent radios or hosts for the relay: one presenting the peripheral role, one the central role, with forwarding you control and can freeze, alter, or drop on the agreed test path.
- A GATT cloning workflow: capture the target's service layout from Phase 2, re-host it on tester hardware, and diff clone behaviour against the real device from the app's point of view.
- Address and identity management for tester centrals: the ability to set addresses deliberately for spoof and overwrite tests, with a log of which identity each run used. Untracked identity changes make results unrepeatable.

### Analysis and safety tooling
- A key and bond inventory: where each tester OS stores link keys, how to inspect and delete them, and how to prove a bond truly is gone before a retest claims a clean state.
- A firmware and version record: bootloader and application versions, how each was read (Device Information service, app screen, label), and hashes where the vendor publishes update images.
- Battery and reset provisions: chargers, factory-reset procedures, and recovery steps for every target, prepared before any write test. A device left in a test state is a teardown failure.
- An isolated evidence store for captures, with the retention and deletion terms from the authorization record.

## Evidence & reporting
Report in the chain Evidence -> Finding -> Path. Bluetooth claims are unusually easy to overstate, so every finding names the exact device, firmware, central, pairing state, and capture it rests on.

### Evidence to collect
- Authorization record with the per-device permitted interaction levels.
- Passive fingerprint pack: advertisements, address behaviour, Classic inquiry and SDP results where applicable.
- GATT maps: pre-pairing and post-pairing, with properties, permissions observed, values read (redacted), and write-probe outcomes per handle.
- Pairing transcripts: association model, IO capabilities, key type and size where exposed, and the outcome of every downgrade attempt.
- Bond test results: persistence, overwrite, and deletion behaviour, each tied to the centrals and identities used.
- Captures: pairing exchanges, steady-state traffic classification, and the longitudinal privacy capture summary.
- MITM and rogue-peer records: relay setup, what each side believed, the benign manipulation performed, and replay outcomes.
- App-side observations: prompts, errors, and any data the app sent a cloned peripheral, from tester-owned app instances and accounts.

### From evidence to finding
Shape each finding the same way:

- Evidence: the artifact, quoted precisely. Example: the post-pairing GATT diff shows characteristic X readable and writable before pairing, with a write probe accepted using the agreed benign value.
- Finding: what it means. Example: any person within radio range can change this configuration value without pairing, presence, or any record on the device.
- Path: how an attacker reaches impact from a realistic start. Example: attacker stands outside the premises with a laptop, connects during the device's always-on advertising, writes the value, and the physical process the device controls changes state before any staff device connects that morning.

Calibrate severity with proximity honesty and real-world reach:

| Rating driver | Raises severity | Lowers severity |
|---|---|---|
| Access needed | No pairing, no presence, always connectable | Physical button press and authenticated pairing required |
| Effect | Actuation, unlock, credential or key disclosure | Read-only, non-sensitive telemetry exposure |
| Stealth | No log, no indicator, bond persists for re-entry | Visible prompt, on-device log, single-session only |
| Scale | Same flaw in every unit of a deployed fleet | Single lab prototype, fixed before release |
| Persistence | Bond overwrite grants durable future access | Access ends at disconnect with nothing stored |

### Report structure
1. Executive summary: the worst thing a stranger in radio range can do, stated in one paragraph, with the device and firmware named.
2. Scope and authorization, including interaction levels per device and anything deliberately not attempted.
3. Device fingerprint and GATT map summary.
4. Findings in Evidence -> Finding -> Path form, ordered by risk, each tagged with its layer: discovery, pairing, bonding, GATT, application, or privacy.
5. Pairing and downgrade matrix: every attempt and its outcome.
6. Sniffing and MITM results, with capture references.
7. Remediation summary mapped to the Defence notes, with owners and a retest method per finding.
8. Appendix: full GATT maps, capture hashes, and version records.

Never publish a real user's data found in a characteristic. Describe the class of data and the handle it lived on, redact values, and state the data-handling steps taken. Test secrets created for the engagement may be shown only where the report needs them to prove a point, and must be rotated or destroyed afterwards.

### Worked severity examples

Use these calibrations to keep ratings consistent across devices and testers. They illustrate reasoning, not a scoring formula.

| Scenario proven | Suggested rating | Reasoning |
|---|---|---|
| Unauthenticated central writes the actuation characteristic on a production-firmware lock from outside the building, no log on the device | Critical | Physical security effect, no authentication, no evidence trail, fleet-wide by firmware |
| Bond overwrite succeeds from a second central with no on-device confirmation, granting durable re-entry | High | One brief proximity moment converts into persistent access; presence controls are absent |
| Serial number and live sensor stream readable pre-pairing; no actuation or credential exposure | Medium | Tracking plus data exposure, bounded by the sensitivity of the stream proven |
| Just Works pairing on a device with no sensitive characteristics and an authenticated application layer | Low | The weak pairing is compensated by design; report the compensation, not just the weakness |
| Downgrade attempts all refused, bond overwrite requires a button press, retest confirms the fix on the new firmware | Informational (pass) | Controls verified working; the pairing matrix is the evidence and should be quoted in full |

### Retest criteria

- A GATT permission fix is verified only by repeating the unauthenticated enumeration and write probes on the new firmware and diffing against the original map, handle by handle.
- A pairing fix is verified by rerunning the full downgrade matrix, not only the single attempt that originally succeeded.
- A bond-overwrite fix is verified with a second central while a legitimate bond exists, plus a check that legitimate re-pairing for a real owner still works without support intervention.
- A privacy fix is verified with a fresh longitudinal capture of comparable duration; a five-minute scan cannot confirm or refute a rotation claim.
- Every retest report names the firmware version before and after, and states plainly which findings were not retested and why.


## Defence notes
Most Bluetooth defence is decided in firmware and profile design long before deployment. The controls below map to the findings this skill produces.

Pairing and bonding:

- Require LE Secure Connections with an authenticated association model appropriate to the device: Numeric Comparison or Passkey Entry where any interface exists, and Out of Band where a setup channel exists. Just Works is a decision to have no MITM protection; make it consciously, document it, and compensate at the application layer.
- Disable legacy pairing and legacy connections where the product can, enforce a minimum encryption key size, and refuse downgrade at the stack-configuration level rather than hoping centrals behave.
- Protect bonding: require physical presence (button press, setup mode, or app-confirmed intent) for new bonds, cap the bond list, and never silently overwrite an existing bond for a stranger.
- Consider cross-transport key derivation carefully: disable it unless the product needs it, and never let the weaker transport mint keys for the stronger one.

GATT and application design:

- Set permissions per characteristic from a written data classification: anything sensitive, state-changing, or identifying requires an encrypted and authenticated link at minimum. Test the permission table automatically in CI by connecting unauthenticated and replaying this skill's enumeration phase.
- Remove debug, factory, and UART pass-through services from production firmware, or gate them behind authentication and a physical enable.
- Build the application protocol as if the link were hostile: per-message authentication, counters or nonces against replay, and session keys bound to the pairing, so a rogue central or a relay has nothing to replay and nothing to alter undetectably.
- Treat firmware update as the crown jewel: signed images, version rollback protection, and an authenticated update path, verified before any image is accepted.
- Minimize pre-auth disclosure: the Device Information service should not hand a unique serial to an unauthenticated stranger, and setup data (Wi-Fi credentials, account tokens) should only ever cross an authenticated, encrypted link.

Privacy:

- Use resolvable private addresses with correct rotation, and audit the advertisement payload for stable unique values that defeat rotation. Test trackability longitudinally, the same way this skill measures it.
- Advertise connectably only when there is a reason: after a button press, during a setup window, or on a schedule the product can justify. Always-on connectable advertising is an open invitation.
- Keep state out of advertisements: payload and timing should not announce unlock events, errors, or user activity to passive listeners.

Platform and process:

- For Classic products: leave discoverable mode promptly, disable legacy PIN pairing, expose the minimum profile set, and treat HID acceptance as the security decision it is.
- Include Bluetooth in threat modelling and release gates: GATT map review, pairing matrix sign-off, and a sniffing pass on release candidates, with firmware versions recorded for every verdict.
- Plan for the fleet you cannot update: segmentation, monitoring for rogue connections where the platform supports it, and honest disclosure language for flaws that will live as long as the hardware.

## Common mistakes
- Enumerating only after pairing, then reporting the protected map as the attack surface. The unauthenticated map is the surface; pairing first hides the most important findings from yourself.
- Reporting characteristic properties as permissions. A property says a characteristic can be written; the permission question is who may write it, and only a probe from the right security state answers that.
- Claiming encryption from a padlock icon. State the pairing type, key type, and evidence. Just Works encryption and authenticated Secure Connections are different findings wearing the same icon.
- Overstating sniffing results: a capture without the pairing exchange rarely supports a key-recovery claim, and LE Secure Connections should not be reported as passively breakable. Say what the capture actually proves: metadata, plaintext, or legacy-pairing exposure.
- Testing downgrade by changing five variables at once, then being unable to say which concession the device made. One variable per attempt, each logged, or the matrix is fiction.
- Forgetting the second central: bond overwrite, the highest-impact pairing flaw in consumer BLE, is invisible to single-central testing.
- Writing before reading the specification or the readback. A "write accepted" claim without a readback or observed effect, especially on write-without-response characteristics, is a guess.
- Interacting with the wrong device in a crowded RF environment. Verify address and advertisement fingerprint immediately before connecting, every time, not just at the start of the day.
- Ignoring the companion app. Half the trust in most BLE systems lives in the app: a hardened peripheral with an app that sends account tokens to any clone is not a hardened system.
- Leaving test bonds, test values, and clone advertisers behind at teardown. The next user of the device inherits your test state, and a clone left advertising is a self-inflicted rogue device.
- Treating a single sample as a fleet verdict without stating firmware scope. Name the versions tested and the versions the claim covers, and mark everything else as untested, not as safe.

## Self-check
Before closing the engagement, confirm every line honestly.

- [ ] Authorization record completed before any connection, with per-device interaction levels and safety checks for physical or medical-adjacent targets.
- [ ] Every connection, pairing, and write went to a listed target device from a tester-owned central, verified by address and fingerprint at the time of connection.
- [ ] GATT maps exist for both unauthenticated and paired states, and findings rest on the diff between them.
- [ ] Write probes used only pre-agreed benign, reversible values on resettable lab units.
- [ ] Pairing matrix records every downgrade attempt, one variable at a time, with the negotiated model and key details per attempt.
- [ ] Bond persistence, overwrite, and deletion behaviour were tested with two distinct tester centrals.
- [ ] Sniffing claims match the captures exactly: no key-recovery claim without a complete pairing capture and a stated pairing type.
- [ ] MITM and rogue-peer runs involved only tester-owned endpoints and the target, with manipulation limited to the agreed test path.
- [ ] No non-target device was connected to, paired with, jammed, or otherwise interfered with at any point.
- [ ] Personal data encountered in characteristics was redacted, not copied into the report, and handled per the retention terms.
- [ ] Physical-effect targets were controlled on the physical side before any command-path test.
- [ ] Teardown complete: tester bonds removed, test values reverted, clones and relays shut down, devices back at baseline.
- [ ] Every report claim traces Evidence -> Finding -> Path to a labelled capture, log, or GATT map with device and firmware named.
- [ ] Defence notes give a firmware- or design-level fix for each finding, plus a concrete retest method.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Credibility order used for this file: (1) Bluetooth SIG Core Specification and SIG security notices, (2) CERT/CC vulnerability notes and NVD CVE records, (3) peer-reviewed disclosure papers, (4) vendor stack documentation, (5) practitioner knowledge bases as procedure indexes only.

- Bluetooth SIG, Bluetooth Core Specification versions 4.2, 5.0, 5.2, 5.3, 5.4, and 6.0 — architecture, SMP association models, address types, and version feature history.
- Bluetooth SIG security statements on KNOB, BIAS, and BLURtooth (2019–2020) — specification impact and erratum / guidance direction.
- Antonioli, Tippenhauer, Rasmussen, "The KNOB is Broken", USENIX Security 2019; CVE-2019-9506.
- Antonioli, Tippenhauer, Rasmussen, "BIAS: Bluetooth Impersonation AttackS", IEEE Symposium on Security and Privacy 2020; CVE-2020-10135; CERT/CC VU#647177.
- Antonioli et al., "Key Negotiation Downgrade Attacks on Bluetooth and Bluetooth Low Energy", ACM Transactions on Privacy and Security 2020.
- Antonioli, "BLUFFS" research disclosure (EURECOM, 2023); CVE-2023-24023.
- Armis, BlueBorne disclosure (2017): CVE-2017-1000251, CVE-2017-1000250, CVE-2017-0781, CVE-2017-0782, CVE-2017-0785, CVE-2017-14315, CVE-2017-8628.
- CERT/CC VU#589825 (BLURtooth / CTKD); Bluetooth SIG statement, September 2020.
- Wu et al. (Purdue University), BLESA disclosure (2020); CVE-2020-9770.
- ASSET Group, Singapore University of Technology and Design, SweynTooth disclosure (2020) and BrakTooth disclosure (2021), including CVE-2019-19194 and CVE-2021-28139.
- ERNW, Airoha Bluetooth Audio SDK disclosure (2025): CVE-2025-20700, CVE-2025-20701, CVE-2025-20702.
- MITRE ATT&CK: T1011.001 (Exfiltration Over Bluetooth), T1557 (Adversary-in-the-Middle), T1200 (Hardware Additions), T1040 (Network Sniffing).
- Texas Instruments BLE-Stack / BLE5-Stack privacy documentation (Core 5.0–5.3 references) — RPA, IRK, resolving list, and controller- vs host-based privacy concepts.
- HackTricks, Bluetooth methodology pages — practitioner procedure index only; no vulnerability claim in this file rests on it.
- Bluetooth SIG, Core Specification Supplement and adopted GATT service specifications (Device Information, Battery, HID over GATT) — characteristic-level reference for enumeration verdicts.
- NVD CVE records for every CVE ID cited in the case-study table — cross-check source for affected-version and scoring details.
- Vendor stack documentation classes consulted: BlueZ (Linux), and major mobile OS Bluetooth release notes for the 2017–2025 patch history.

- Verified entry points: Bluetooth SIG, Core Specification 6.0
  https://www.bluetooth.com/specifications/specs/core-specification-6-0/ · USENIX Security 2019, The
  KNOB is Broken https://www.usenix.org/conference/usenixsecurity19/presentation/antonioli · CERT/CC
  VU#647177, Bluetooth BR/EDR impersonation (BIAS) https://www.kb.cert.org/vuls/id/647177 · CERT/CC
  VU#589825, Bluetooth CTKD (BLURtooth) https://www.kb.cert.org/vuls/id/589825 · Armis, BlueBorne
  https://www.armis.com/research/blueborne/ · ASSET Group, SweynTooth
  https://asset-group.github.io/disclosures/sweyntooth/ · ASSET Group, BrakTooth
  https://asset-group.github.io/disclosures/braktooth/ · NVD, CVE-2019-9506
  https://nvd.nist.gov/vuln/detail/CVE-2019-9506 · BlueZ https://www.bluez.org/ · MITRE ATT&CK
  T1011.001, Exfiltration Over Bluetooth https://attack.mitre.org/techniques/T1011/001/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-bluetooth - BLE surface: scan, decode, and known attack paths.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_bluetooth.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py bluetooth --help
```

Sinopsis: `usage: offensive_bluetooth [-h] [--scan SCAN] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py bluetooth --scan 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py bluetooth --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--scan SCAN` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
