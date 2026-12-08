---
name: offensive-bluetooth
description: Authorized Bluetooth Classic and BLE security testing for devices you own or are contracted to assess, covering GATT enumeration, pairing downgrade, sniffing, and MITM proof in a lab.
---

# Bluetooth & BLE Attacks
Probe the short-range trust decisions of Bluetooth Classic and BLE devices — discovery, pairing, bonding, and GATT access — and prove what an attacker within radio range can read, write, or impersonate.

## Overview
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
Record target, scope, and permission BEFORE any active step. Scanning passively, connecting, pairing, and attempting downgrade or MITM are escalating levels of interaction; the authorization must say which levels apply to which devices.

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


## Tooling
Tooling is described by role and concept. Use maintained, well-known Bluetooth tooling from your platform; verify radio compatibility before the engagement, because chipset and firmware support decides what is possible far more than software choice does.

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
