---
name: offensive-lorawan-sdr
description: Assess LoRaWAN, sub-GHz proprietary links, and SDR-visible signals on owned devices: ABP/OTAA key weaknesses, frame-counter and replay flaws, KeeLoq remotes, TPMS, and passive signal analysis.
---
# LoRaWAN, Sub-GHz & SDR

Test long-range and sub-GHz wireless systems - LoRaWAN networks,
proprietary sensor and remote-control links, and anything an SDR can
see - for key provisioning, replay, and protocol weaknesses, starting
receive-only and transmitting only in a shielded, authorized lab.

## Overview
Level: Advanced

Below 1 GHz and outside the familiar Wi-Fi/Bluetooth world sits a
huge population of radios that were designed for range, battery life,
and unit cost - in that order, with security a distant fourth.
LoRaWAN networks carry utility metering, agriculture, logistics, and
building telemetry. Proprietary 433/868/915 MHz links carry garage
doors, gates, alarms, weather stations, tyre-pressure sensors, and
industrial telemetry. Most of these systems share a pattern: a simple
modulation, a published or reverse-engineerable frame format, and
cryptography that ranges from "correct but badly provisioned" to
"a fixed code, unchanged since the product shipped".

This skill covers three connected bodies of work:

- **LoRaWAN security assessment.** LoRaWAN has real cryptography
  (AES-128, per-session keys, frame counters), so the findings live
  in provisioning and lifecycle: ABP devices with static session keys
  and reset frame counters, OTAA joins with weak or predictable
  nonces, hard-coded AppKeys, 1.0.x versus 1.1 key-hierarchy gaps,
  and gateways or network servers that accept what they should reject.
- **Sub-GHz proprietary link analysis.** Fixed-code and rolling-code
  remotes (KeeLoq and its clones), alarm sensors, OOK/FSK telemetry.
  The questions are always the same: is there a code at all, does it
  change, what makes it change, and can a captured transmission be
  replayed or predicted?
- **SDR research method.** The disciplined pipeline - survey, identify,
  demodulate, decode, understand - that turns an unknown signal into
  a documented protocol. SDR work underpins the other two areas and
  also stands alone for passive services such as TPMS, weather
  telemetry, and pager or telemetry downlinks that are lawful to
  receive.

The governing posture is **receive-only by default**. A software-defined
receiver hears everything and harms nothing. Transmission is a
separate decision with legal weight: spectrum is regulated everywhere,
some bands and services are strictly protected, and a replay or jamming
test radiated at the wrong moment can interfere with systems far
beyond the target. Every transmit step in this skill therefore belongs
in a shielded enclosure or a cabled/attenuated bench setup, against
owned devices, under written authorization - or it does not happen.

This skill works at proof-of-concept level: prove that this ABP sensor
accepts a replayed frame after a power cycle, that this remote's code
can be captured and re-fired in the lab, that this AppKey is printed
in the vendor's example firmware. It does not extend to interfering
with live utility, medical, aviation, or emergency spectrum, ever.

## When to use

Use this skill when any of the following are in scope:

- A LoRaWAN deployment - end devices, gateways, network server, or
  join server - is part of a product evaluation or penetration test.
- A product uses a sub-GHz radio: remote controls, key fobs, alarm
  panels and sensors, garage/gate openers, wireless doorbells with
  delusions of grandeur, agricultural or industrial telemetry.
- An unknown RF emitter appears in an environment survey and needs
  identification: what is it, on what frequency, saying what, to whom.
- A vendor claims LoRaWAN certification, OTAA security, or rolling-code
  protection and the claim needs verification on owned hardware.
- Firmware or a provisioning process for LoRaWAN devices is available
  and key generation, storage, and uniqueness need review.
- A receiver-side system (alarm panel, TPMS dashboard unit, telemetry
  collector) needs testing for spoofed-input handling using lab
  transmitters and bench receivers.

Do not use this skill for:

- Zigbee, Z-Wave, or Thread mesh testing - a separate discipline with
  different radios and tooling.
- Wi-Fi or Bluetooth work of any kind.
- Receiving or decoding services where local law forbids it, or any
  interception of communications not addressed to you beyond what the
  engagement's legal review explicitly permits. When in doubt, record
  signal presence and metadata only, not content.
- Any transmission on aviation, maritime, emergency, medical, or
  utility-control frequencies outside a fully shielded setup - and
  for several of those, not even then.
- Live third-party LoRaWAN networks: a gateway hears every device in
  range, and other people's sensors are not your test targets.

## Authorization & scope

Record the target, scope, and permission **before any active step**.
For RF work "active" means any transmission, including a single replay
on a bench radio. The scope record is also where spectrum law gets
answered for this engagement, in writing, before it becomes a problem.

| Field | What to record |
|---|---|
| Asset owner | Owner of every end device, gateway, server, remote, and receiver in scope |
| Permission | Written authorization naming RF/LoRaWAN/SDR testing and any permitted transmission |
| Frequency plan | Bands and channels in scope, with the regional rules that apply (EU868, US915, AS923, 433 ISM, etc.) |
| Transmit permission | Explicit yes/no per technique: join attempts, replay, spoofing, jamming - and the required containment for each |
| Containment | Shielded enclosure, Faraday tent, cabled attenuator chain, or (receive-only) none needed |
| LoRaWAN specifics | Network server and join server instances in scope; whether test devices may join a production tenant or only a lab tenant |
| Key material | Which DevEUIs, AppKeys, and session keys the tester may hold, and how they will be stored and destroyed |
| Excluded services | Bands/services never to transmit on and never to decode (per legal review) |
| Safety exclusions | Systems whose disruption is unacceptable: live metering, alarms protecting real premises, vehicle systems in use |
| Time window | Agreed hours; gateway-visible tests may alert a network operator - coordinate |
| Stop conditions | Any effect outside the lab (a real gate opening, a real alarm) halts work immediately |

Regional and regulatory facts the scope must reflect:

- ISM/SRD bands carry power and duty-cycle limits (notably the 1%
  class limits in EU868 sub-bands). Lab transmitters stay inside
  them; a shielded box does not repeal the rules the moment a cable
  is unplugged.
- LoRaWAN gateways are promiscuous listeners. Captures **will**
  contain third-party devices. Scope must state how foreign frames
  are handled: metadata for deconfliction, no payload analysis, no
  retention beyond the engagement's needs.
- TPMS and similar vehicle signals are receive-only research in most
  contexts. Spoofing a TPMS warning into a vehicle that is being
  driven is out of scope by definition; bench receivers only.
- Recording laws and interception laws vary independently of spectrum
  law. Both reviews belong in the scope record, not in the tester's
  head.

If transmit permission or containment is unclear, the engagement runs
receive-only until it is clear. That is a complete and useful
engagement on its own; most LoRaWAN and sub-GHz findings are visible
from the receive side plus firmware and provisioning review.

## Workflow

1. **Scope and lab setup.** Complete the authorization record above.
   Build the bench: owned end devices and remotes, a lab gateway and
   a private network-server tenant you control, sacrificial receivers
   (spare alarm panel, bench TPMS unit, test gate controller) for any
   spoofing work, SDR receivers, and the shielded enclosure or cabled
   attenuator chain for transmit tests. Record firmware versions,
   DevEUIs, and device labels photographically.

2. **Spectrum survey (receive-only).** Sweep the bands in scope.
   Catalogue every emitter: centre frequency, bandwidth, modulation
   guess, duty cycle, burst pattern. Separate targets from background
   (weather stations, utility telemetry, other tenants' LoRaWAN) and
   mark the background as deconfliction-only. Deliverable: a signal
   inventory that later phases and the final report both reference.

3. **Signal identification and decoding.** For each target signal,
   work the SDR pipeline: capture clean samples, confirm modulation
   and symbol rate, demodulate, recover the frame structure (preamble,
   sync word, addressing, payload, checksum/CRC), and document the
   format. For LoRaWAN, confirm region parameters, data rates, and
   channel plan from observed traffic. Deliverable: a written frame
   format per target protocol, with example frames annotated.

4. **Passive protocol and security analysis.** From captures and
   documentation, determine the security posture without transmitting:
   LoRaWAN version, ABP versus OTAA, frame-counter behaviour across
   device resets (observe a power-cycled owned device), join frequency
   and nonce patterns; for remotes, fixed versus rolling code, code
   length, and resynchronisation behaviour; for telemetry, presence or
   absence of authentication and sequence numbers.

5. **Provisioning and key review.** With the owner's cooperation,
   review how keys are born: Are AppKeys unique per device or shared
   across a product line? Generated from a real random source or
   derived from a MAC/serial? Stored where - device flash, a
   spreadsheet, a provisioning script, example firmware on a public
   repository? Do ABP devices ship with counters that reset, and are
   session keys ever rotated? This phase finds more criticals than
   any radio trick in this skill.

6. **Active validation (contained, bench only).** Only the permitted
   techniques, inside containment, against owned devices: replay a
   captured frame to the lab gateway or bench receiver; attempt an
   OTAA join with manipulated nonces against the lab join server;
   re-fire a captured remote code at the sacrificial receiver; spoof
   a sensor frame and watch the panel's response; test frame-counter
   acceptance windows on the lab network server. One variable at a
   time, result logged before the next attempt.

7. **Impact demonstration at PoC level.** Show the minimum effect that
   proves the finding: the lab tenant accepts a forged uplink with
   plausible sensor data; the bench gate controller opens for a
   replayed code; the alarm panel reports a sensor that does not
   exist. Never demonstrate against the production instance, the real
   gate, or a vehicle in use, even if the radio range makes it easy.

8. **Remediation and retest.** Apply the fix - migrate ABP to OTAA,
   enforce frame-counter persistence, rotate exposed AppKeys, replace
   fixed-code remotes, enable LoRaWAN 1.1 key separation - and repeat
   the failing test in the same containment. The retest capture is
   part of the evidence, not an optional extra.

9. **Reporting and key destruction.** Assemble findings on the
   Evidence -> Finding -> Path chain. Destroy captured session keys,
   AppKeys, and any third-party payload material that entered the
   captures; hand owned key material back to the owner through the
   agreed channel.

## Techniques

### LoRaWAN activation and key attacks

| Variant | Condition | Weakness | PoC proof (lab) |
|---|---|---|---|
| ABP with frame-counter reset | Device uses Activation By Personalisation; counters reset on power cycle or battery change, server tolerates it | Session keys never change and old frames become valid again after every reset | Power-cycle an owned ABP device in the lab; replay a pre-reset uplink to the lab tenant; show acceptance |
| ABP with shared session keys | Provisioning reuses the same NwkSKey/AppSKey across units | One extracted device impersonates the fleet | Show two owned units with identical keys in the provisioning records (redacted in the report) |
| OTAA join with predictable DevNonce | Firmware generates DevNonce from a counter starting at a fixed value, or a weak RNG (LoRaWAN 1.0.x behaviour) | Join requests can be replayed or pre-computed; session key derivation becomes attackable where nonces repeat | Capture repeated joins from an owned device; tabulate nonces; demonstrate a join replay against the lab join server |
| Join-request replay (1.0.x) | Network/join server does not track used DevNonces adequately | A recorded join exchange can re-establish known session keys | Replay against the lab tenant only; show the server accepting and deriving the old session |
| Hard-coded or example AppKey | Firmware ships with the vendor SDK's example AppKey or one AppKey per product line | Anyone with the firmware image owns every device's root key | Extract the key from a firmware image you legitimately hold; prove it by joining a sacrificial unit - key value never printed in the report |
| AppKey derived from DevEUI/serial | Provisioning script derives keys predictably | Public identifiers (printed on labels) yield the root key | Derive the key for an owned device from its label data in the lab and join with it |
| LoRaWAN 1.0.x vs 1.1 gaps | Mixed fleet; server accepts 1.0.x joins from 1.1-capable devices | 1.1's separated key hierarchy (NwkKey/AppKey, join-server separation, nonce monotonicity) is lost by downgrade | Show the negotiated version and resulting key derivation for a lab device under both modes |
| MIC / frame integrity misunderstanding | Custom or partial stacks that check CRC but not the cryptographic MIC | CRC is error detection, not authentication; frames are forgeable | Forge a frame with a correct CRC and no valid MIC to the lab server; record acceptance or rejection precisely |

### LoRaWAN traffic and network attacks

| Technique | Preconditions | What it proves | Notes |
|---|---|---|---|
| Uplink replay within counter window | Server configured with relaxed frame-counter checks (common for "problem devices") | Recorded sensor data can be re-injected; billing and telemetry integrity fail | Record the exact server counter setting - the configuration is the finding |
| Downlink observation and analysis | Passive capture near an owned device | Class A receive windows, ADR behaviour, and MAC commands leak operational detail even though payloads are encrypted | Metadata analysis is legitimate evidence; payloads of third parties are not |
| ACK / confirmed-traffic abuse analysis | Device uses confirmed uplinks liberally | An attacker who can suppress or spoof around acknowledgements can drain batteries and distort delivery semantics | Analyse from captures; live suppression belongs in the shielded phase only |
| Gateway-level observations | Lab gateway under tester control | Gateways forward everything they hear; a compromised or rogue gateway sees metadata for all networks, and GPS/time metadata can be misleading | Scope the gateway's own firmware and management plane as part of the target |
| ADR / data-rate manipulation (lab) | Test device on lab tenant; crafted MAC command path exists | Forced low data rates multiply airtime and battery drain; forced high rates can silence a marginal device | Demonstrate on the lab tenant; never against a shared production tenant |
| Battery-exhaustion reasoning | Sleepy Class A device with observable wake pattern | Selective interference during receive windows forces retransmissions and drains cells years early | Report as a modelled resilience finding unless measured on a bench device - do not drain a deployed sensor to prove a point |

### Fixed-code and rolling-code remotes (KeeLoq family)

| Variant | Identification signal | Weakness | Lab validation |
|---|---|---|---|
| Fixed code (DIP-switch or learned) | Identical bit pattern in every capture from the same remote | The code is a permanent bearer credential; one capture owns the gate forever | Capture an owned remote twice; show bit-identical frames; replay in containment to the sacrificial receiver |
| KeeLoq rolling code, correct implementation | Encrypted hopping portion changes every press; receiver tracks a resync window | Sound in principle; findings shift to key storage, manufacturer key handling, and window size | Measure the acceptance window: how many unseen presses still resync, and whether codes beyond the window are accepted after double-press tricks |
| KeeLoq with leaked/derived manufacturer key | Product family uses a known or derivable manufacturer key (a recurring historical failure) | Captured transmissions yield the device key; cloning becomes computation, not capture | From an owned remote's captures, demonstrate key recovery in the lab; report the product-family blast radius |
| Rollback / resync abuse | Receiver accepts codes from an earlier window after reset or power loss | Recorded old codes regain validity | Power-cycle the bench receiver, replay a previously used code, record the result |
| Jam-and-record (RollJam class) | Rolling code plus a receiver that tolerates a held-back code | Attacker jams press one while recording it, lets press two open the gate, then owns the still-valid press one | Explain and, only in containment with owned kit, demonstrate the two-capture sequence against the bench receiver; this is the canonical argument against naive rolling codes |
| Clone-by-design features | "Copy your remote" learning modes on receivers or universal remotes | The ecosystem itself normalises cloning; a lost 30-second access window is permanent access | Document the learning procedure and its access requirements from the bench unit |
| Weak proprietary hopping | Short code space, small increment, or checksum-only variation between presses | Prediction beats replay: the next code is computable from one capture | Capture a sequence from an owned remote; publish the prediction rule in the finding and verify it on the next press |

### Sub-GHz telemetry and sensor spoofing

| System | Typical format | Test focus | Bench proof |
|---|---|---|---|
| TPMS (315/433 MHz) | Periodic ID + pressure + temperature frames, usually unauthenticated | Receiver trust: does the vehicle/bench unit accept any well-formed frame with a known sensor ID? | Transmit a crafted low-pressure frame to a bench receiver with an owned sensor's ID; observe the warning. Never to a vehicle in use |
| Weather / environmental stations | OOK frames with sensor ID, values, simple checksum | Spoofed readings are indistinguishable from real ones; integrity rests entirely on the checksum | Feed the bench display a forged "rain" or "freeze" frame; record acceptance |
| Alarm sensors (proprietary sub-GHz) | Supervised or unsupervised contact/motion frames, sometimes rolling, often fixed | Unsupervised fixed-code sensors can be spoofed "closed/quiet" while the real event is masked - testable only against the sacrificial panel | Pair an owned sensor, then spoof its idle frame in containment while triggering the real sensor; record whether the panel notices |
| Industrial / agricultural telemetry | FSK frames, sometimes proprietary, sometimes with real MACs | The spread is wide: test before assuming; a cryptographic MAC with counters ends most attacks | Decode the frame format fully; classify integrity as none / checksum / counter-only / cryptographic, with evidence |
| Wireless meter reading (walk-by/drive-by) | Standardised but often unencrypted or weakly keyed modes | Reading exposure (privacy) versus command acceptance (integrity) are different findings - keep them separate | Receive-only analysis for exposure; any command test needs the utility's written authorization and a bench meter |

### SDR signal research method

| Stage | Work | Output |
|---|---|---|
| Survey | Wideband sweep and waterfall review across the band; log every emitter with time and strength | Signal inventory with centre frequencies and burst patterns |
| Characterise | Narrow capture on one emitter; measure bandwidth, look for FSK/ASK/LoRa chirps/OFDM signatures in the spectrogram | Modulation hypothesis with supporting plots |
| Demodulate | Configure the demodulator (or a flowgraph) for the observed modulation, deviation, and symbol rate | Clean symbol/bit stream from a known transmission |
| Frame recovery | Find preamble and sync patterns by aligning many bursts; locate length, address, payload, and check fields | Annotated frame map verified across dozens of frames |
| Check-field reverse | Test CRC/checksum hypotheses against captured frames until one algorithm validates every frame | Named algorithm and parameters - the dividing line between "bits" and "protocol" |
| Semantic decode | Correlate frames with controlled physical events (press the button, change the temperature, rotate the wheel) | Field meanings proven by experiment, not guessed |
| Document | Write the protocol up: frequencies, modulation, timing, frame map, check field, semantics, worked examples | A specification another tester can reproduce from |

Method rules:

- Capture far more than you need. Protocol structure emerges from
  comparing many frames; three frames produce folklore.
- Change one physical variable at a time during semantic decoding.
  Pressing two buttons between captures ruins the correlation.
- Save raw IQ for key captures, not just demodulated bits. The raw
  recording is the evidence that lets a retest skip re-acquisition.
- Note the receiver's limits in the report: an RTL-class receiver's
  bandwidth and dynamic range mean weak-signal and adjacent-channel
  conclusions are provisional, and saying so is rigour, not weakness.

## Tooling

Tooling is described by role and concept. Pin versions in the
engagement notes; keep local paths and host details out of reports.

| Role | Tooling concepts | Notes |
|---|---|---|
| SDR receivers | RTL-class USB receivers for survey; wideband transceivers (HackRF-class, USRP-class, LimeSDR-class) where bandwidth or transmit is required | Receiver first, transmitter later - most work never needs the transmit side |
| Spectrum and signal analysis | A spectrum/waterfall viewer for survey; an interactive signal-analysis tool (URH-class) for demodulation, frame recovery, and check-field work | URH-class tooling collapses stages 3-5 of the SDR method into one bench |
| Flowgraph DSP | A DSP framework (GNU Radio-class) with companion tooling for custom demodulators and LoRa experimentation | Keep flowgraphs as engagement artefacts; they are part of reproducibility |
| LoRaWAN stack | A private network/join server (ChirpStack-class or a cloud tenant you own), a packet-forwarder gateway you control, and device-side serial consoles | The lab tenant is non-negotiable for active work - never experiment on a community or production tenant |
| LoRa radio hardware | Development boards and reference modules for join/replay experiments; a second gateway or SDR as the independent observer | The observer capture is what the report cites, not the attacker's own log |
| Remote/code analysis | Logic analyser or SDR capture of baseband for DIP-switch and encoder-chip remotes; datasheet for the encoder family | Many "proprietary" remotes are a known encoder chip with a new plastic case - identify the chip first |
| Containment | Faraday enclosure or cabled attenuator chain rated for the bands in use; band-pass filtering on any cabled path | Verify containment with a receiver outside the box before the first transmit test |
| Evidence handling | Raw IQ and capture files with hashed, timestamped logs; encrypted storage for key material | Captures will contain third-party frames; the evidence store's access list should be as deliberate as its encryption |

Frequency-agility discipline:

- Confirm the radio's configured region before every transmit test.
  A US915 device flashed with EU868 parameters is not "close enough" -
  it is a different legal and protocol situation.
- Use the minimum power and shortest duration that produces the
  observation. Airtime is a shared resource even inside a lab.

## Evidence & reporting

Build every finding on the chain **Evidence -> Finding -> Path**:

- **Evidence**: the artefact - a capture or IQ file with timestamps,
  a join-server log line, a provisioning record (keys redacted), a
  frame-format diagram, a sequence of remote captures showing code
  behaviour, a photo of the device label whose data derives a key.
- **Finding**: the precise, bounded statement the evidence supports -
  "Model X sensor, firmware Y, provisioned ABP; after a battery
  change its uplink counter restarts at 0 and the network server
  tenant (configuration Z) accepts a replayed pre-reset frame" - with
  device, firmware, protocol version, and server configuration named.
- **Path**: the adversary's steps in order, with the access each step
  needs (radio range, a firmware image, 30 seconds with a label, a
  recorded transmission) stated plainly, ending at the demonstrated
  bench impact.

Per-finding record:

| Field | Content |
|---|---|
| Target | Device/system, model, firmware, role (end device, gateway, remote, receiver) |
| Radio parameters | Band, channels, modulation, data rate / spreading factor where relevant |
| Security posture | ABP/OTAA and LoRaWAN version; fixed/rolling code type; integrity mechanism classification |
| Preconditions | Range, capture opportunity, physical access, containment used |
| Evidence | Capture/log/photo references with timestamps |
| Demonstrated impact | The exact lab effect observed - no extrapolation into production |
| Severity reasoning | Scale (one device vs product line), key blast radius, window and range requirements |
| Remediation | The specific fix (see Defence notes) and the retest that proves it |
| Third-party exposure | Whether foreign frames were captured and how they were handled |

Handling rules:

- AppKeys, session keys, and manufacturer keys are secrets in
  evidence: reference by fingerprint, store encrypted, destroy or
  hand over at close. A report that prints a working AppKey has
  created the vulnerability it describes.
- Separate **observed** from **inferred**. "Counters reset on this
  unit across three power cycles" is observed. "Therefore the whole
  fleet is replayable" is an inference - label it, and tie it to the
  provisioning review that supports it.
- Report the negative results for headline techniques. "OTAA join
  replay rejected; DevNonce tracked server-side" is assurance the
  client paid for.

## Defence notes

Pair each finding with its fix:

- **LoRaWAN activation**: prefer OTAA everywhere; treat ABP as a
  legacy exception requiring persistent, non-resetting frame counters
  on device **and** server, plus a documented session-key rotation
  procedure. Reject counter resets server-side for ABP fleets.
- **Key provisioning**: generate AppKeys per device from a CSPRNG at
  manufacture; never derive root keys from printed identifiers; never
  ship SDK example keys; store keys in a provisioning system with
  access control and audit, not in spreadsheets or firmware images.
  Prefer LoRaWAN 1.1's separated NwkKey/AppKey and an independent
  join server for new deployments.
- **Server configuration**: enforce DevNonce tracking and join-replay
  rejection, keep frame-counter relaxation off (fix the problem
  devices instead), alert on counter resets, duplicate joins, and
  impossible data-rate changes.
- **Firmware**: sign updates, lock debug interfaces, and keep radio
  parameters (region, channels) tamper-evident; a field-reflashable
  region setting is a compliance incident waiting for a curious user.
- **Remotes and access control**: retire fixed-code systems for
  anything that protects property; where rolling codes are used,
  keep resync windows tight, reject rollback after receiver power
  loss, and treat manufacturer-key management as the crown jewels it
  is. For high-value openings, move to challenge-response or app-based
  credentials entirely.
- **Telemetry integrity**: add cryptographic authentication with
  sequence numbers to any sensor whose reading drives a decision -
  alarms, freeze protection, metering for billing. A checksum is not
  authentication and should never be documented as if it were.
- **Alarm design**: prefer supervised sensors with encrypted,
  counter-protected frames and panel-side jamming/tamper detection;
  an unsupervised fixed-code sensor is a suggestion, not a control.
- **Gateway hygiene**: patch and authenticate gateway management,
  sign packet-forwarder configurations, and monitor for rogue
  gateways injecting traffic into the tenant.
- **Procurement**: require LoRaWAN certification **plus** evidence of
  the provisioning process; the certificate covers the protocol, the
  findings live in the provisioning.

## Common mistakes

- **Transmitting first, scoping later.** One replay radiated outside
  containment on a regulated band can end the engagement and create
  legal exposure that no report quality will fix.
- **Experimenting on a live tenant.** Joining test devices to a
  community or production LoRaWAN network "because it was there"
  pollutes other people's infrastructure and data.
- **Analysing third-party payloads.** Gateway captures are full of
  strangers' sensors. Metadata for deconfliction, yes; decoding a
  neighbour's meter payload, no.
- **Confusing CRC with cryptography.** Announcing a protocol "secured"
  because frames carry a CRC, or "broken encryption" when there was
  never encryption - only a checksum. Classify integrity precisely.
- **Declaring ABP fine because keys are secret.** ABP's failure is
  lifecycle: static keys plus resetting counters. The finding is the
  combination, and it must be demonstrated across a power cycle.
- **Rating a capture-based remote attack as remote.** If cloning the
  fob needs one clean capture at two metres, write "two metres, one
  button press" - not "remotely exploitable".
- **Forgetting the receiver.** Testing the remote's cryptography
  while ignoring that the bench receiver accepts codes after power
  loss, or that the panel ignores sensor supervision timeouts.
- **Draining or disrupting deployed sensors to prove availability
  points.** Model it, or measure it on the bench unit. A dead
  production sensor is an incident, not evidence.
- **Spoofing toward systems in use.** A TPMS warning crafted for a
  car on a road, a gate opened "just to check" - these are never
  PoC, they are interference.
- **Printing keys in the report.** AppKeys, session keys, and
  manufacturer keys appear by fingerprint only, every time.
- **Trusting one capture.** A single burst mis-measured becomes a
  wrong symbol rate becomes a week of folklore. The method section
  exists to prevent exactly this.

## Self-check

Before closing the engagement, confirm each item:

- [ ] Authorization record completed - owner, permission, bands,
      transmit permission per technique, containment - before any
      transmission.
- [ ] Spectrum survey done receive-only; target and background
      emitters separated, foreign traffic handled as deconfliction
      metadata only.
- [ ] Frame format documented per target protocol and verified
      across many frames, with the check field identified by name.
- [ ] LoRaWAN posture established per device: version, ABP/OTAA,
      counter behaviour across a real power cycle.
- [ ] Provisioning reviewed: key uniqueness, generation source,
      storage, and any derivation from public identifiers.
- [ ] Join security tested on the lab tenant: nonce behaviour,
      replay rejection, 1.0.x/1.1 negotiation.
- [ ] Remote code behaviour classified (fixed / rolling / window
      size / rollback) from captures of an owned remote.
- [ ] Replay and spoofing demonstrated only in containment, only
      against bench receivers and lab tenants.
- [ ] Every finding follows Evidence -> Finding -> Path, with range,
      windows, and access requirements stated honestly.
- [ ] Keys referenced by fingerprint only, stored encrypted, and
      destroyed or handed over at close.
- [ ] Remediation verified by retest in the same containment, with
      the retest capture filed as evidence.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
