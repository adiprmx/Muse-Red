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
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** The governing posture is **receive-only by default**.

A software-defined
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

> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission **before any active step**. For RF work "active" means any transmission, including a single replay on a bench radio. The scope record is also where spectrum law gets answered for this engagement, in writing, before it becomes a problem.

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

> [!TIP]
> Tooling is described by role and concept. Pin versions in the engagement notes; keep local paths and host details out of reports.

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

## Deep dive: LoRa PHY essentials for testers

LoRa is not "slow Wi-Fi at 868 MHz". It is a chirp spread spectrum
(CSS) modulation owned by Semtech, and almost every testing mistake
in this area comes from treating its parameters as interchangeable
dials. They are not: spreading factor, bandwidth, and coding rate
jointly decide sensitivity, airtime, payload ceiling, and whether a
receiver configured slightly differently hears silence instead of a
frame.

### Chirps, symbols, and why spreading works

- A LoRa symbol is a chirp whose start frequency encodes the value.
  An up-chirp sweeps the channel bandwidth over one symbol period;
  the receiver de-chirps by multiplying with a locally generated
  down-chirp and taking an FFT, turning the sweep into a tone in
  one FFT bin. That processing gain is why LoRa decodes well below
  the noise floor a narrowband receiver would need.
- Symbol time is `Tsym = 2^SF / BW` seconds. At BW 125 kHz:
  SF7 is about 1.024 ms per symbol, SF9 about 4.096 ms, SF12 about
  32.768 ms. Doubling time per step is the whole trade: each SF step
  buys roughly 2.5 dB of sensitivity and costs roughly double the
  airtime for the same payload.
- A symbol carries SF raw bits before coding. Higher SF therefore
  does not mean "more data per symbol wins" - the symbol lasts so
  much longer that the bit rate falls steeply.

### The three dials: SF, BW, coding rate

| Parameter | Values in LoRaWAN use | Effect of increasing it |
|---|---|---|
| Spreading factor (SF) | 7-12 (SF5/SF6 exist on newer Semtech parts, outside normal LoRaWAN data rates) | Better sensitivity and range, much longer airtime, lower bit rate |
| Bandwidth (BW) | 125, 250, 500 kHz | Higher bit rate and shorter airtime, worse sensitivity at the same SF |
| Coding rate (CR) | 4/5, 4/6, 4/7, 4/8 | More forward-error-correction overhead, more robustness to bursts, longer airtime |

Nominal LoRaWAN bit rates (BW 125 kHz, CR 4/5) illustrate the span:

| Data rate example (EU868) | Modulation | Approx. bit rate | Typical receiver sensitivity |
|---|---|---|---|
| DR5 | SF7 / 125 kHz | 5,470 bit/s | about -123 dBm |
| DR4 | SF8 / 125 kHz | 3,125 bit/s | about -126 dBm |
| DR3 | SF9 / 125 kHz | 1,758 bit/s | about -129 dBm |
| DR2 | SF10 / 125 kHz | 977 bit/s | about -132 dBm |
| DR1 | SF11 / 125 kHz | 537 bit/s | about -134.5 dBm |
| DR0 | SF12 / 125 kHz | 293 bit/s | about -137 dBm |

Sensitivity figures are radio- and board-dependent; treat the table
as the shape of the trade-off, and measure the lab unit in front of
you before quoting a number in a finding.

Airtime consequences the tester must internalise:

- A 20-byte payload at SF7/125 kHz is on air for tens of
  milliseconds; the same payload at SF12/125 kHz is on air for well
  over a second. Any duty-cycle, battery, or denial-of-sleep
  reasoning that does not state SF and payload size is hand-waving.
- Low Data Rate Optimization (LDRO) is required in practice for
  SF11 and SF12 at 125 kHz (long symbols drift too far without it).
  A decoder that works at SF7 and fails at SF11/SF12 has often just
  missed LDRO, not found a security feature.
- Explicit header mode (LoRaWAN's normal mode) carries payload
  length and coding rate in a protected header, followed by an
  optional payload CRC. Implicit header mode fixes those parameters
  in advance and is a point-to-point choice, not a LoRaWAN one.

### Preamble, sync word, and frame start

- The LoRaWAN preamble is 8 symbols of up-chirps, followed by the
  sync word encoded in two symbols, then 2.25 symbols of down-chirp
  start-frame delimiter. A receiver uses the preamble to lock timing
  and frequency offset; too short a capture that clips the preamble
  will not decode even if the payload portion looks strong.
- Sync word: `0x34` is the LoRaWAN (public-network) value in the
  regional parameters - `0x3444` in the 16-bit form used on SX126x
  family parts. `0x12` (`0x1424` on SX126x) is the conventional
  private / non-LoRaWAN LoRa value from Semtech's examples.
- Assessment value: a gateway or module left in private sync-word
  mode will be completely deaf to normal LoRaWAN traffic, and a
  point-to-point LoRa link using `0x12` sitting in the same band is
  not LoRaWAN traffic at all, however similar the chirps look on a
  waterfall. Record the sync word in the signal inventory; do not
  report a sync-word mismatch as an authentication control - it is
  a two-symbol network selector anyone can set, not a secret.
- IQ inversion differs between uplink and downlink on gateways.
  A capture played into a decoder with the wrong IQ polarity
  produces silence or garbage. When a known-good frame will not
  decode, check polarity before doubting the capture.

### What the PHY gives an attacker - and what it does not

- No confidentiality or authenticity lives at the PHY layer. CSS,
  the sync word, and the preamble are public structure. Security
  claims must be evaluated at the LoRaWAN MAC layer and above.
- PHY does decide exposure: SF12 frames are long, loud in time if
  not in power, and trivially detectable. A "covert" sensor using
  SF12 announces its presence and cadence to anyone with a waterfall.
- Capture effect and near-far behaviour matter in a lab with several
  transmitters: a strong LoRa signal can be decoded through a weaker
  overlapping one at the same SF, and different SFs are quasi-
  orthogonal, not perfectly orthogonal. Do not design a jamming or
  collision test on the assumption that overlap always destroys both
  frames - measure it.

## Deep dive: LoRaWAN MAC and the security model

LoRaWAN is the MAC and network architecture that runs over the LoRa
PHY (and, in some regions, an FSK data rate). The specification to
cite is the LoRa Alliance LoRaWAN L2 specification - 1.0.4 for the
fleet most testers will meet, 1.1 for the separated-key design.
Regional behaviour is not in L2; it is in RP002, the Regional
Parameters specification. Confusing the two documents is a common
source of wrong findings.

### Frame anatomy worth naming in a report

- `MHDR` - major version and message type (join-request, join-accept,
  unconfirmed/confirmed data up/down, rejoin in 1.1, proprietary).
- `DevAddr` - 32-bit session address assigned at join. It is an
  identifier for routing and MIC calculation, not a secret and not
  the device's identity. The stable identity is `DevEUI` (EUI-64).
- `FCtrl` - carries ADR bits, ACK, frame-pending, and the length of
  `FOpts`. `FOpts` carries MAC commands, encrypted in 1.1 when it
  carries them in the frame body path.
- `FCnt` - the low 16 bits of a 32-bit frame counter are transmitted;
  both sides reconstruct the full counter. Gaps, resets, and the
  server's acceptance policy around them are core test surface.
- `FPort` - 0 means the payload is MAC commands; 1-223 are
  application ports; FUOTA and other standardised packages use
  assigned high ports (see the FUOTA section). A finding that does
  not state FPort has not located the data it is talking about.
- `MIC` - a 4-byte truncated AES-CMAC over the frame. This, not the
  PHY CRC, is the authentication evidence.

Payload encryption is AES-128 used in a counter-like construction
keyed by AppSKey for application payloads. It provides
confidentiality against a passive listener without keys; it does not
by itself stop replay - that is the frame counter's job, which is
why counter handling gets its own scrutiny below.

### OTAA versus ABP, stated precisely

| Property | OTAA | ABP |
|---|---|---|
| Root material on device | AppKey (1.0.x) or AppKey + NwkKey (1.1) | Session keys directly: NwkSKey/AppSKey (1.0.x) or the four 1.1 session keys |
| Session keys | Derived fresh at each successful join | Static until manually re-provisioned |
| DevAddr | Assigned by the network in join-accept | Fixed at provisioning |
| Frame counters | Start at 0 for the new session, safely, because keys changed | Must persist across resets, because keys did not change |
| Compromise recovery | Rejoin rotates session keys | No radio-side recovery; re-provision the device |
| Typical failure | Weak DevNonce handling, exposed root key | Counter reset + static keys = replay window after every power cycle |

The assessment rule follows directly: ABP is not automatically a
finding, and OTAA is not automatically a pass. ABP with genuinely
persistent counters and unique session keys can be a defensible
legacy design. OTAA with a product-wide AppKey is a fleet-wide
finding wearing the better activation method as a costume.

### Key derivation: 1.0.x versus 1.1

LoRaWAN 1.0.x - one root key:

```text
NwkSKey = aes128_encrypt(AppKey, 0x01 | AppNonce | NetID | DevNonce | pad)
AppSKey = aes128_encrypt(AppKey, 0x02 | AppNonce | NetID | DevNonce | pad)
```

- `AppNonce` is a 3-byte value from the network in the join-accept,
  `DevNonce` a 2-byte value from the device in the join-request.
- Because one key derives both session keys, whoever holds AppKey -
  device maker, network operator, a leaked provisioning file - can
  derive the application session key and read payloads. There is no
  separation between "runs the network" and "can read the data".

LoRaWAN 1.1 - two root keys, four session keys:

```text
FNwkSIntKey = aes128_encrypt(NwkKey, 0x01 | JoinNonce | JoinEUI | DevNonce | pad)
AppSKey     = aes128_encrypt(AppKey, 0x02 | JoinNonce | JoinEUI | DevNonce | pad)
SNwkSIntKey = aes128_encrypt(NwkKey, 0x03 | JoinNonce | JoinEUI | DevNonce | pad)
NwkSEncKey  = aes128_encrypt(NwkKey, 0x04 | JoinNonce | JoinEUI | DevNonce | pad)
```

- `JoinNonce` replaces AppNonce and is a device-specific counter
  managed by the join server; `JoinEUI` (called AppEUI in 1.0.x
  language) binds derivation to a specific join server.
- FNwkSIntKey and SNwkSIntKey split MIC generation between the
  forwarding and serving network servers so roaming does not require
  handing one network the other's full integrity key. NwkSEncKey
  encrypts MAC commands. AppSKey alone decrypts application data,
  and it derives from AppKey, which the network operator need not
  hold. That separation is the real 1.1 upgrade - not "AES twice".
- The `OptNeg` bit in the join-accept DLSettings tells the device
  whether 1.1 semantics were negotiated. A 1.1 device talking to a
  1.0.x network falls back to 1.0-style derivation from NwkKey.
  Record OptNeg in every join finding; a fleet that bought 1.1
  devices but negotiates 1.0 has not bought the separation above.
- 1.1 also derives separate join-server keys (JSIntKey / JSEncKey)
  for protecting rejoin traffic. Rejoin-request types 0, 1, and 2
  exist only in 1.1 and are the designed path for session refresh
  and network re-entry without a full factory re-provision.

### Frame counters, in the detail that decides replay

- Uplink and downlink counters are separate. In 1.1 the downlink
  side further distinguishes network and application counters in
  step with the split keys.
- The receiver tracks the last accepted counter and reconstructs
  the upper 16 bits. A frame whose reconstructed counter is not
  greater than the last accepted value must be rejected, apart from
  the defined handling the server documents.
- The classic ABP failure is a composition, not a single bug:
  session keys never change AND the device counter restarts at 0 on
  reset AND the server, to keep such devices working, accepts the
  reset. Any one leg removed breaks the replay. A precise finding
  names all three legs as observed, and the retest removes at least
  one and shows the replay failing.
- Some stacks expose a "frame counter relaxation" or "disable frame
  counter checks" setting for development. Finding that setting on
  in a production tenant is a finding even before any replay is
  attempted - the control has been switched off on purpose.
- Counter width is not an excuse at fleet scale: at one uplink per
  10 minutes, a 32-bit counter is effectively inexhaustible; devices
  that "run out" have almost always reset, not overflowed.

### DevNonce handling: where 1.0 and 1.1 really differ

- 1.0.x: DevNonce is 2 bytes, historically generated randomly by
  many stacks. Random 16-bit values repeat quickly (birthday bound:
  collisions become likely in the low hundreds of joins), and early
  specifications and stacks did not require the network to remember
  every used value forever. A repeated DevNonce paired with a
  repeated network nonce re-derives known session material - the
  condition join-replay research targets.
- 1.1: DevNonce is specified as a counter starting at 0 and
  incrementing with every join-request, never reused for the same
  JoinEUI, and expected to persist across power cycles. The join
  server tracks JoinNonce monotonically as well. Both sides now
  have a nonce that must only move forward, which is what makes
  replay detectable by construction rather than by list-keeping.
- Field test: power-cycle an owned OTAA device 20 times, capture
  every join-request, and tabulate DevNonce. A monotonic sequence is
  1.1-style behaviour (or a well-built 1.0.4 stack); repeats, a fixed
  value, or a restart at the same value after each reset are each a
  named, reportable defect with the capture table as evidence.

## Deep dive: Join procedure - assessment and attacks

The join is the one moment where root-key cryptography is visible on
the air. It deserves a slow, packet-by-packet assessment before any
active step is considered.

### The exchange, as an observer sees it

1. Device transmits join-request: `MHDR | JoinEUI | DevEUI |
   DevNonce | MIC`. The MIC is AES-CMAC under AppKey in 1.0.x and
   under NwkKey in 1.1. EUIs and DevNonce are in the clear.
2. Network replies with join-accept in the RX1 or RX2 join window
   (5 s and 6 s delays by default, distinct from the 1 s / 2 s data
   windows). The join-accept is encrypted with the root key in a
   construction where AES decrypt is used at the device to recover
   it - a famous LoRaWAN quirk worth knowing so a tester does not
   "correct" it into a bug that is actually the specification.
3. Device derives session keys, adopts DevAddr, and its first data
   uplink with FCntUp 0 under the new keys confirms the session.

Passive observations that are already findings:

- Join frequency: a device that rejoins every wake cycle exposes
  its join traffic constantly and burns battery; a device that never
  rejoins after commissioning may be ABP in OTAA clothing.
- DevEUI / JoinEUI disclosure is by design, but it means a passive
  listener can inventory a deployment's devices and vendor (the
  JoinEUI prefix identifies the join-server operator or maker).
- Join-accepts reveal NetID and, via CFList where present, the
  channel plan the network instructs the device to use.

### Active join assessments (lab tenant only)

- **Join-request replay.** Replay a recorded join-request to the lab
  join server. A correct 1.1 server rejects a DevNonce it has seen
  or one below its recorded value; a correct 1.0.4 deployment should
  also track used DevNonces. Record the server's exact response -
  silent drop, join-accept with a fresh JoinNonce/AppNonce, or
  join-accept that re-derives the original session. Only the third
  outcome is the replay finding; the second is a fresh session and
  should be reported as the control working, with the caveat that
  an attacker who can also hear the new join-accept still lacks the
  root key needed to decrypt it.
- **Join-accept replay to the device.** Replay a recorded
  join-accept to an owned device that has since joined with newer
  nonces. A 1.1 device must reject a JoinNonce that is not greater
  than the last it accepted. A device that rolls back to the old
  session has handed the tester known session keys - if the tester
  recorded the original exchange and holds no root key, note
  precisely what is and is not derivable from that position rather
  than overstating it.
- **Rogue gateway concepts, at assessment depth.** A gateway is a
  radio-to-IP forwarder; it does not hold session keys and cannot
  forge a valid join-accept. What a rogue or misdirected gateway
  can do is withhold, delay, duplicate, or relocate traffic, and
  feed a network server false metadata (location, timestamps).
  Assess that honestly: availability and metadata integrity, not
  payload forgery. A "rogue join server" is a different claim - it
  requires root keys - and belongs in the provisioning review, not
  the radio section.
- **Downgrade probing.** Offer a 1.1-capable lab device a 1.0.x
  tenant and record OptNeg and the resulting derivation. Then check
  whether the production configuration would allow the same fallback
  silently. The finding, when present, is silent loss of key
  separation, demonstrated by the negotiated parameters.

### What not to claim

- Hearing a join does not yield keys. Without a nonce-reuse
  condition, a provisioning leak, or a root-key disclosure, the join
  exchange is the protocol working as designed. Reports that imply
  otherwise lose credibility with any reader who knows the spec.
- DevNonce predictability alone is not session compromise; it
  becomes security-relevant combined with server-side tracking
  failures or AppNonce/JoinNonce reuse. State the combination.

## Deep dive: Downlink, MAC commands and ADR manipulation

Uplinks get the attention; downlinks carry the control. The network
steers data rate, transmit power, channel mask, duty cycle, and
receive timing through MAC commands, in `FOpts` or on FPort 0.

### The control surface, command by command

| MAC command | Direction | What it changes | Tester question |
|---|---|---|---|
| LinkADRReq / Ans | Down / Up | Data rate, TX power, channel mask, redundancy (NbTrans) | Does the device obey out-of-plan values? Does the server's ADR algorithm react sanely to fabricated signal history? |
| DutyCycleReq | Down | Maximum aggregated duty cycle | Can a hostile or buggy server throttle a device to near-silence, and does the device log it? |
| RXParamSetupReq | Down | RX1 offset, RX2 data rate and frequency | Does the device accept an RX2 frequency outside its region plan? |
| DevStatusReq | Down | Triggers battery / margin report | Useful as a liveness oracle in lab analysis |
| NewChannelReq / DlChannelReq | Down | Creates or remaps channels | Does the device accept channels outside its regional band? |
| RXTimingSetupReq | Down | Receive window delays | Timing changes interact with Class A power budgets |
| LinkCheckReq / Ans | Up / Down | Gateway count and link margin | Passive indicator of how the network sees the device |

In 1.0.x, MAC commands in FOpts are in the clear (integrity is
covered by the MIC, confidentiality is not claimed). In 1.1, FOpts
encryption with NwkSEncKey closes that disclosure. Either way the
MIC means a third party without session keys cannot forge a valid
LinkADRReq over the air - so ADR manipulation findings in practice
come from three honest places:

1. **A compromised or misconfigured network server / tenant** -
   the tester, holding lab-tenant operator rights, shows what an
   operator-level attacker or a fat-fingered automation could push
   to the fleet: SF12 everywhere (airtime and battery collapse),
   minimum TX power on marginal links (fleet goes deaf), channel
   masks that exclude the gateway's actual channels.
2. **Server ADR logic versus spoofed history** - ADR is driven by
   the server's record of recent uplink SNR and loss. In the lab,
   vary the lab gateway's reported metadata and the device's
   transmission pattern and document how aggressively the algorithm
   moves the device, and whether it can be walked into a corner.
3. **Device-side obedience** - a device stack that accepts a data
   rate or channel its region does not define, or that never sends
   LinkADRAns status bits honestly, is a stack finding with the
   downlink capture and the device's next uplink as evidence.

### Confirmed traffic and acknowledgement behaviour

- A confirmed uplink sets the ACK requirement; the network's ACK is
  a downlink, which is a scarce, duty-cycle-limited resource at the
  gateway. Fleets configured to confirm every uplink create their
  own downlink congestion - an availability finding provable from
  gateway duty-cycle logs without transmitting anything.
- Device retransmission policy (NbTrans, retry backoff) is visible
  passively. A device that retransmits aggressively on a fixed
  schedule is both a battery and a spectrum problem, and its pattern
  is a fingerprint for inventory purposes.
- Application-layer "ACKs" built by vendors on top of LoRaWAN often
  reintroduce the semantics LoRaWAN deliberately left out. If the
  product has one, assess it as a separate protocol: can a replayed
  uplink trigger a duplicate actuation downlink?

## Deep dive: Device classes A, B and C for testers

| Class | Receive behaviour | Power profile | Test surface that matters |
|---|---|---|---|
| A | Two short windows after each uplink only (RX1 at 1 s, RX2 at 2 s by default) | Lowest; sleeps otherwise | Downlink latency is device-paced; a tester cannot "just send" a command - queue it and wait for an uplink. Missed-window behaviour and retry logic are the findings. |
| B | Class A windows plus scheduled ping slots synchronised to gateway beacons (128 s beacon period) | Moderate; must wake to track beacons | Beacon acquisition and spoofing resilience in the lab, ping-slot scheduling by the server, clock drift handling. Beacon format is public; assess what the device does with a malformed or shifted beacon in containment. |
| C | Receiver open almost continuously except while transmitting | Mains-powered in practice | Downlink is immediate, so every downlink control finding is directly reachable. Multicast and FUOTA sessions usually run as temporary Class C. A battery device found in Class C is a product defect by itself. |

Class details that change test design:

- RX1 uses the uplink channel (with a regional RX1 data-rate offset
  table); RX2 is a single fixed frequency and data rate per region
  (EU868: 869.525 MHz, DR3 / SF9; US915: 923.3 MHz, DR8; AS923:
  923.2 MHz, DR2 - verify against the RP002 revision in scope,
  because AS923 variants shift these values).
- A Class A device that uplinks rarely is effectively unreachable.
  Several "the network cannot command my device" vendor claims are
  just this arithmetic, and several real incidents are an attacker
  simply waiting for the predictable uplink cadence.
- Class switching is itself a MAC/application behaviour. For FUOTA,
  devices are temporarily placed in Class B or C multicast sessions;
  a device left in Class C after a failed update session is a
  battery finding with a timestamped before/after current measurement
  as the right evidence.
- Multicast groups have their own DevAddr and session keys and do
  not support uplink or confirmed traffic. A multicast frame is
  therefore unacknowledged by design - delivery assurance, where it
  exists, comes from the fragmentation layer's status reports.

## Deep dive: Regional parameters that change the test

The same firmware binary is a different radio system in each region.
RP002 defines channels, data rates, dwell and duty-cycle rules,
RX2 defaults, and join-window behaviour per band. A test plan that
says only "LoRaWAN" has not said enough.

| Region | Band and plan shape | Constraint that dominates testing |
|---|---|---|
| EU868 | 863-870 MHz; mandatory 868.1 / 868.3 / 868.5 MHz, BW 125 kHz, DR0-DR5, plus channels from CFList or NewChannelReq | ETSI duty cycle: typically 1% per sub-band for end devices (36 s airtime per hour), 10% in the 869.4-869.65 MHz sub-band used by RX2. Airtime budgeting is the test: SF12 fleets exhaust it fast. |
| US915 | 902-928 MHz; 64 x 125 kHz uplink channels (902.3-914.9 MHz, 200 kHz steps) plus 8 x 500 kHz uplinks; 8 downlink channels (923.3-927.5 MHz); gateways and devices agree a sub-band (commonly sub-band 2, channels 8-15 + 65) | No duty cycle, but FCC dwell time: 400 ms maximum per transmission when frequency hopping under the relevant rule part. Payload sizes at low data rates are capped by dwell, not by the MAC. Sub-band mismatch between device and gateway is the classic "deaf fleet" fault. |
| AS923 | 923 MHz band with national variants (AS923-1 through -4 shift the default join and RX2 frequencies, e.g. Japan's plan with LBT) | Listen-before-talk and dwell variants by country, plus a default RX2 of 923.2 MHz / DR2 in AS923-1. A device shipped with the wrong AS923 variant may join late, on the wrong channels, or not at all. |
| AU915, IN865, KR920, CN470 and others | Each with its own channel grid; CN470 uses a 96-channel plan with regional sub-plans | Never assume the EU/US intuition transfers. CN470 in particular makes channel-plan provisioning a finding class of its own. |

Regional assessment checklist:

- Read the device profile's region and RP002 revision on the server
  and the region compiled into the device firmware; a mismatch in
  revision (RP001 versus RP002 naming in older stacks) explains
  otherwise mysterious channel behaviour.
- Verify the gateway's channel plan file matches the server's region
  configuration channel for channel. A gateway listening on eight
  channels the server does not expect produces one-way fleets.
- For EU868 work, compute the airtime budget for the planned active
  tests before transmitting: payload size, SF, and repetitions
  against the 1% sub-band budget. The budget calculation belongs in
  the lab notes, and exceeding it in the field is a compliance
  failure even with the owner's permission.
- For US915 work, state the sub-band in every capture filename and
  finding. "US915" without a sub-band cannot be reproduced.
- Roaming and region changes are provisioning events. A device that
  accepts a region change from an unauthenticated local interface
  (UART, BLE app, button sequence) can be moved off its legal band
  by anyone with brief physical access - a compliance finding, not
  a curiosity.

## Deep dive: Gateway and network-server architecture assessment

A LoRaWAN network is a chain: concentrator radio in the gateway,
packet forwarder, gateway bridge, network server, join server,
application server, and the integrations behind it (MQTT, webhooks,
storage). Each hop has a distinct trust story.

### Gateway and forwarder layer

- The gateway itself holds no LoRaWAN session keys. Its radio hears
  every LoRaWAN frame in range - all networks, all tenants - and
  forwards metadata-rich records: frequency, SF, bandwidth, coding
  rate, RSSI, SNR, timestamp (including GPS time where fitted), and
  the raw frame. Privacy assessment starts here: metadata alone
  inventories a neighbourhood's devices.
- **Semtech UDP packet forwarder** is the legacy protocol: JSON over
  UDP to port 1700 by default, with PUSH_DATA / PUSH_ACK,
  PULL_DATA / PULL_RESP, PULL_ACK, and TX_ACK message types. It has
  no authentication and no encryption, and its design assumes a
  trusted LAN. Consequences to test for: any host that can reach
  the bridge's UDP port can inject fabricated uplinks attributed to
  a gateway ID, or pull downlinks; the gateway EUI in the packet is
  an assertion, not a proof. On any deployment where that UDP path
  crosses an untrusted network without a VPN or tunnel, that is a
  finding stated in exactly those terms.
- **Semtech Basics Station** is the modern replacement: the LNS
  protocol over a WebSocket with TLS (and optional client
  certificates), plus CUPS for configuration and key provisioning.
  Assessment questions change accordingly: is TLS actually enabled
  and validated, are client certificates per-gateway or shared, and
  does the deployment still fall back to plaintext UDP if the
  WebSocket fails?
- **ChirpStack MQTT Forwarder and Concentratord** are alternative
  on-gateway components in the ChirpStack ecosystem; the same
  questions apply - what authenticates the gateway to the server,
  and what happens to buffered frames when the backhaul drops?
- Gateway management plane is in scope: web UI default credentials,
  SSH, remote-management tunnels, and unsigned firmware or
  configuration updates have historically been the practical way
  into LoRaWAN deployments - not the radio cryptography.

### Server layer

| Component | Holds | Assessment focus |
|---|---|---|
| Network server | Session network keys, frame-counter state, ADR state, gateway registry | Counter policy, duplicate and replay handling, tenant isolation, gateway authentication, ADR behaviour |
| Join server | Root keys (AppKey, NwkKey), DevNonce / JoinNonce state | Key storage and access control, who/what can request a join answer, separation from the network server, audit of key exports |
| Application server | AppSKey, decoded payloads, integrations | Payload access control, MQTT topic authorisation per tenant/application, webhook signing and TLS, retention |
| Integrations (MQTT, HTTP, cloud queues) | Decoded data in motion | Per-application credentials, topic wildcard exposure (`#` subscriptions), plaintext brokers on LANs |

- In The Things Stack, the identity, network, application, and join
  server roles can run as one deployment or separately; in
  ChirpStack v4 they are one service with internal components and a
  separate gateway bridge. The assessment is identical either way:
  draw the deployment as actually built, then ask where each key
  lives in that drawing - not in the vendor's reference diagram.
- Backend interfaces between servers in roaming setups (the LoRa
  Alliance Backend Interfaces specification, TS002) protect
  inter-server traffic with TLS and shared credentials. A lab that
  implements roaming with those credentials in a world-readable
  config file has moved the fleet's trust into that file; say so.
- Time is a security input: gateway timestamps drive deduplication
  and Class B. A gateway with a spoofed or drifting GPS clock, or an
  NTP path an attacker controls, degrades both. Check what the
  server does with frames timestamped in the future.

## Deep dive: SDR fundamentals for the radio side

This section is the minimum radio craft the rest of the skill
assumes. It is written for LoRa and sub-GHz work, not as a general
DSP course.

### Sampling, honestly

- An SDR samples IQ (in-phase and quadrature), giving a view of
  bandwidth equal to the sample rate, centred on the tuned
  frequency. To capture one 125 kHz LoRa channel you need little;
  to survey all eight EU868 channels at once you need to span
  867.1-868.5 MHz plus margin - a 2 MSPS capture centred at
  867.9 MHz covers roughly 866.9-868.9 MHz and does the job.
- Sample-rate choices are a file-size commitment: complex samples at
  2 MSPS in 8-bit IQ (HackRF, RTL-SDR native formats) are
  4 MB per second, 240 MB per minute. At 10 MSPS with 16-bit samples
  (typical USRP capture) it is 40 MB per second. Plan storage before
  a long survey, and record sample rate and centre frequency in the
  filename - an IQ file without them is evidence of nothing.
- Nyquist is a floor, not a plan. Decoders such as gr-lora_sdr want
  oversampling: its examples run the sample rate at several times
  the LoRa bandwidth (for example 1 MSPS for a 125 kHz channel,
  an oversampling factor of 8) to make synchronisation robust.
- Clock error matters at LoRa symbol lengths. A cheap RTL-SDR's
  crystal can be tens of ppm off; at 868 MHz, 20 ppm is about
  17 kHz - visible against a 125 kHz channel and enough to matter
  to a narrow decoder. Note the measured offset (many tools report
  CFO during decode) and use a TCXO dongle or a correction value
  for repeatable work.

### Gain staging without self-deception

- Gain is not sensitivity. Raise gain until the noise floor rises
  with it, then back off: past that point you are amplifying noise
  and inviting overload from strong out-of-band signals.
- HackRF receive chain: RF amplifier (`-a 1`, about 14 dB, leave off
  near strong signals), LNA/IF gain `-l` 0-40 dB in 8 dB steps,
  VGA/baseband gain `-g` 0-62 dB in 2 dB steps. A sane EU868 bench
  start is `-l 32 -g 40` with the amp off, adjusted while watching
  the waterfall for compression artefacts.
- RTL-SDR has a single tuner gain (`-g`, roughly 0-49.6 dB depending
  on tuner). Its AGC modes are convenient for survey and misleading
  for measurement: fix the gain for any capture you will compare
  against another.
- Overload has a signature: phantom signals mirrored around strong
  carriers, a noise floor that jumps when an unrelated transmitter
  keys up. If a "new emitter" appears only when a known strong one
  transmits, suspect your receiver before announcing a discovery.

### Antennas per band

- A telescopic whip set to a random length is a compromise on every
  band. Quarter-wave at 868 MHz is about 8.2 cm of element; at
  915 MHz about 8.0 cm; at 433 MHz about 16.5 cm; at 169 MHz about
  41 cm. Set the whip for the band under test and note it in the log.
- The antenna that ships with a gateway (often a dual-band
  868/915 MHz collinear with real gain) will outperform a dongle
  whip at range; conversely, for bench work a small attenuator or a
  deliberately poor antenna is a feature - it keeps the lab gateway
  from hearing the whole street and the street from being part of
  your evidence.
- Polarisation and placement beat exotic hardware at this scale:
  vertical antennas vertical, a metre of separation from metal
  surfaces and USB noise sources, and a common ground of reality -
  if the device under test will live on a metal enclosure in a
  field, bench results on a wooden desk are a starting point, not
  the verdict.

### Reading a waterfall like a tester

- LoRa up-chirps draw as repeated diagonal strokes rising across the
  channel bandwidth; at SF12 each stroke lasts about 33 ms at
  125 kHz and a full frame is a visible comb of strokes. FSK
  telemetry is two horizontal tones hopping. OOK is a carrier that
  simply appears and disappears in clean rectangles.
- Duty cycle is visible at a glance over a minute-scale waterfall:
  a sensor that transmits far more often than its documentation
  claims is announcing a firmware or configuration finding.
- Keep a known-good reference: capture the lab device at a known SF
  at the start of each session and file it beside the unknowns.
  When the decoder later fails, the reference tells you whether the
  bench or the target changed.

## Deep dive: SDR reception workflow - capturing and decoding LoRa

A repeatable receive pipeline, with real commands. Everything in
this section is receive-only.

### Step 1 - Survey the band

```bash
# RTL-SDR power survey of the EU868 band, 10 kHz bins, 60 seconds
rtl_power -f 863M:870M:10k -g 40 -i 1 -e 60s eu868-survey.csv

# HackRF sweep of the same band for a second opinion
hackrf_sweep -f 863:870 -l 16 -g 24 -r eu868-sweep.csv
```

Open the survey in a waterfall viewer (gqrx, SDR++, or a plotted
CSV) and mark the mandatory LoRaWAN channels: 868.1, 868.3,
868.5 MHz, plus 867.1-867.9 MHz where a full 8-channel gateway
operates, and 869.525 MHz where downlinks will appear.

### Step 2 - Capture IQ on a channel

```bash
# HackRF: 10 seconds centred on 868.1 MHz at 2 MSPS (20M samples)
# int8 IQ, 40 MB file. LNA 32 dB, VGA 40 dB, RF amp off.
hackrf_transfer -r eu868-868100k-2msps.iq -f 868100000 -s 2000000 -l 32 -g 40 -n 20000000

# RTL-SDR: same channel, 2 MSPS, fixed gain 40 dB, 10M samples
# uint8 IQ format - note the format difference when filing evidence.
rtl_sdr -f 868100000 -s 2000000 -g 40 -n 10000000 eu868-868100k-rtl.u8

# USRP via UHD example tool: FFT view to confirm the channel first
uhd_fft -f 868.1M -s 2M -g 40 --fft-size 4096
```

Rules that keep captures useful:

- Capture while a known lab device transmits on a schedule you
  control; a capture with no confirmed target frame in it proves
  only that the radio was on.
- Record for every file: centre frequency, sample rate, gain
  settings, antenna, device under test, and wall-clock start time.
  gr-lora and gr-lora_sdr both need sample rate and target frequency
  supplied correctly - they cannot recover them from a bare file.
- gqrx usage notes: set the input device and sample rate first
  (2.4 MSPS is a stable RTL-SDR choice in gqrx even if the capture
  commands above use 2 MSPS), disable AGC and fix gain for
  measurement, use the FFT waterfall to confirm chirps are present,
  and use gqrx's recording (which writes a WAV-format IQ file named
  with frequency and rate) only for quick looks - for evidence,
  prefer the raw captures above whose formats are documented.

### Step 3 - Decode with gr-lora / gr-lora_sdr

Two maintained GNU Radio paths exist; know which one you installed,
because their blocks and parameters are not interchangeable.

**rpp0/gr-lora** (the long-standing decoder):

- Hierarchical block `lora.lora_receiver` in GNU Radio Companion,
  or the shipped apps: `apps/lora_receive_file.grc` for files and
  `apps/lora_receive_realtime.grc` for live USRP input.
- Key parameters: `samp_rate` (the capture's rate, e.g. `10000000`
  in the shipped file example), `center_freq` (capture centre, e.g.
  `866000000`), channel list with the target frequency (e.g.
  `868100000`), `sf` (e.g. 7 in the sample trace), `bw` (`125000`),
  coding rate as the integer 1-4 for 4/5-4/8, preamble length,
  CRC on/off, implicit header on/off.
- Output arrives as messages; the shipped flowgraphs route them to a
  message socket sink / debug output. A successful run prints the
  decoded payload bytes with the frame's parameters - file those
  parameters beside the bytes, because the same bytes at a different
  SF are a different observation.

**tapparelj/gr-lora_sdr** (full transceiver, GNU Radio 3.10):

- Hierarchical blocks `lora_sdr_lora_rx` and `lora_sdr_lora_tx`;
  example flowgraphs include `examples/lora_RX.grc` and
  `examples/tx_rx_usrp.grc`.
- Key parameters on the RX block: `bw` (`125000`), `sf` (7-12; the
  block also covers SF5/SF6 for non-LoRaWAN experiments), `cr`
  (1-4), `samp_rate` - use an integer oversampling of the bandwidth,
  `1000000` for a 125 kHz channel is the common example setting -
  `sync_word` (`0x34` for LoRaWAN), `ldro_mode` (enable for
  SF11/SF12 at 125 kHz), header mode explicit, payload CRC on.
- The receiver chain inside the block - frame sync, FFT-based
  demodulation, deinterleaving, Hamming decoding, dewhitening - is
  where decode failures are diagnosed: frame sync failing on a
  strong capture points at sync word, IQ polarity, or CFO; Hamming
  failures on a synced frame point at SNR or a wrong coding rate.

A disciplined decode session:

1. Decode the known lab device first, at its documented SF/BW/CR.
2. Sweep only the SF of the unknown (7-12) at BW 125 kHz, CR 4/5 -
   the LoRaWAN defaults - before exploring exotic combinations.
3. For each candidate decode, require the LoRaWAN MIC check (next
   step) before calling the frame understood. Random bytes that
   pass Hamming but fail every MIC are noise wearing a costume.
4. File the flowgraph (`.grc`) with the engagement artefacts. The
   flowgraph is the method; a screenshot of a waterfall is not.

### Step 4 - From LoRa frame to LoRaWAN meaning

- A decoded PHY payload for LoRaWAN starts with MHDR. Parse
  DevAddr (little-endian on the air), FCtrl, FCnt, and FPort before
  attempting decryption; most "decryption failures" are parsing the
  counter or address wrong.
- Without session keys, stop at metadata: message type, DevAddr,
  counter sequence, FPort, payload length, cadence. That metadata
  set alone supports inventory, replay-window, and traffic-analysis
  findings for owned devices.
- With lab keys (the lab tenant's own devices), verify the MIC with
  the network session key and decrypt the application payload with
  AppSKey, then correlate with the server's own event log for the
  same frame. Agreement between the independent SDR decode and the
  server log is strong evidence; the server log alone is the system
  grading its own homework.

## Deep dive: ChirpStack lab - deployment and provisioning assessment

ChirpStack v4 is the reference open-source lab stack for this skill:
one service providing network, application, and join-server roles,
plus the separate ChirpStack Gateway Bridge, PostgreSQL, Redis, and
an MQTT broker (Mosquitto in the reference Compose deployment).
The Things Stack is the common alternative; the assessment points
below transfer, with different menus.

### Reference lab topology

```yaml
# docker-compose.yml - ChirpStack v4 reference shape (abridged)
services:
  chirpstack:
    image: chirpstack/chirpstack:4
    ports:
      - "8080:8080"        # web UI and API
    depends_on:
      - postgres
      - mosquitto
      - redis

  chirpstack-gateway-bridge:
    image: chirpstack/chirpstack-gateway-bridge:4
    ports:
      - "1700:1700/udp"    # Semtech UDP forwarder backend
      - "3001:3001"        # Basics Station LNS (WebSocket)

  postgres:
    image: postgres:14-alpine

  redis:
    image: redis:7-alpine

  mosquitto:
    image: eclipse-mosquitto:2
    ports:
      - "1883:1883"
```

Gateway Bridge backend selection (its TOML configuration):

```toml
[backend]
type = "semtech_udp"

  [backend.semtech_udp]
  udp_bind = "0.0.0.0:1700"
  skip_crc_check = false

# Alternative: Basics Station
# [backend]
# type = "basic_station"
#   [backend.basic_station]
#   bind = ":3001"
#   tls_cert = "/etc/chirpstack-gateway-bridge/certs/lns.crt"
#   tls_key  = "/etc/chirpstack-gateway-bridge/certs/lns.key"
```

Gateway-side packet forwarder configuration (`global_conf.json` on
the gateway) pointing at the lab bridge:

```json
{
  "gateway_conf": {
    "gateway_ID": "0016c001ff19a2b4",
    "server_address": "192.168.10.20",
    "serv_port_up": 1700,
    "serv_port_down": 1700,
    "keepalive_interval": 10,
    "stat_interval": 30,
    "forward_crc_valid": true,
    "forward_crc_error": false,
    "forward_crc_disabled": false
  }
}
```

### Provisioning walk-through, as an assessment script

1. **Region first.** In `chirpstack.toml`, the enabled region
   (for example `eu868`) and its gateway-bridge topic configuration
   decide every channel assumption downstream. Screenshot or export
   it into the lab notes.
2. **Tenant and gateway.** Create a tenant for the engagement (never
   share the production tenant), register the gateway by its EUI,
   and confirm the gateway's live metadata (last seen, location as
   reported - and whether anyone believes that location).
3. **Device profile.** Record: LoRaWAN MAC version (1.0.4 or 1.1),
   regional-parameters revision (RP002-1.0.x), activation (OTAA),
   class support, RX1/RX2 expectations, and whether ADR is enabled
   in the profile. The profile is where a fleet's security posture
   is actually chosen; two profiles that differ only in MAC version
   are a ready-made A/B retest.
4. **Application and device.** Create the application, then the
   device with its DevEUI and JoinEUI. Enter root keys on the
   device's activation/keys screen: AppKey for 1.0.4; AppKey and
   NwkKey for 1.1. Generate keys with the UI's generator or an
   offline CSPRNG - never by typing a memorable pattern, and never
   the all-zero or sequential example keys that circulate in vendor
   quick-start guides. Finding those example keys on a production
   device is a critical with a one-line proof: join with them.
5. **Observe the join.** Watch the device's LoRaWAN frames / events
   in the UI and the MQTT integration simultaneously:

```bash
# ChirpStack v4 MQTT event topics (default topic template)
mosquitto_sub -h 192.168.10.20 -p 1883 -v \
  -t 'application/+/device/+/event/up' \
  -t 'application/+/device/+/event/join' \
  -t 'application/+/device/+/event/status'
```

6. **Provisioning assessment questions** (the actual deliverable):
   - Where were these root keys generated, and where else are they
     stored? (Provisioning spreadsheet, label printer database,
     factory test jig, cloud tenant of the contract manufacturer.)
   - Can the tenant's API tokens read root keys back out? Which
     human and service accounts hold that permission?
   - Does disabling a device in the UI actually revoke its ability
     to join, and does deleting it purge its keys from backups?
   - For ABP devices in the profile list: are session keys unique
     per device in the database, and is the "frame counter" field
     initialised to the device's real counter or to zero?
7. **Downlink queue as a test tool.** Use the UI/API downlink queue
   to send a known payload on a known FPort to a lab device, and
   verify on the SDR observer that the downlink appears in RX1/RX2
   with the expected data rate. This closes the loop between server
   configuration and radio reality before any finding relies on it.

## Deep dive: FUOTA and multicast at survey depth

Firmware Update Over The Air is not one protocol; it is a set of
LoRa Alliance application-layer packages that run over LoRaWAN,
mostly on standardised FPorts:

| Specification | Package | Default FPort | Role |
|---|---|---|---|
| TS003 | Application Layer Clock Synchronization | 202 | Aligns device time so scheduled sessions start together |
| TS004 | Fragmented Data Block Transport | 201 | Splits a data block into numbered fragments, adds FEC parity fragments, reports missing pieces |
| TS005 | Remote Multicast Setup | 200 | Creates multicast groups and temporary Class B/C sessions, distributes multicast session keys |
| TS006 | Firmware Management Protocol | 203 | Version reporting, upgrade scheduling, reboot control |
| TS007 | Multi-Package Access | 225 | Lets one downlink address several packages; capability discovery |

Survey-depth assessment points:

- **Trust is the product's, not the transport's.** TS004 moves
  fragments reliably; whether the device verifies a signature on the
  reassembled image before installing it is a device decision.
  A FUOTA stack that installs any reassembled image is a remote
  code-execution service for whoever can run a multicast session.
  Ask for the signature scheme, the key that verifies it, and where
  that key lives - and test with a lab image signed by the wrong key.
- **Multicast keys are group keys.** The multicast session keys
  (derived from a multicast root key, GenAppKey in 1.0.x-based
  deployments) are shared by the whole group by design. Extraction
  from one device exposes the group's downlink confidentiality for
  that session. Group size is therefore a security parameter, not
  just an efficiency one; per-batch groups beat fleet-wide groups.
- **Airtime arithmetic decides feasibility.** A 100 kB image at
  DR5 with roughly 200-byte fragments is about 500 fragments; at
  DR0 the fragment payload ceiling falls to about 48 usable bytes
  and the same image is thousands of fragments at seconds each,
  inside a gateway duty-cycle budget. Campaigns are measured in
  hours. A vendor claim of "fast fleet updates" without a stated
  data rate and image size is marketing, not engineering.
- **Failure handling is the security boundary.** Devices report
  fragmentation status; the server re-serves missing fragments,
  often by unicast. Assess: does a device accept fragments outside
  an authorised session window, does the session time out and
  return the device to its normal class, and can a stale multicast
  group be reactivated?
- **Version coherence.** TS003/TS004/TS005 each exist in 1.0.0 and
  2.0.0 forms, and server and device must agree. A mixed fleet where
  some devices silently skip the update is an integrity finding
  about the fleet's patch state - the unpatched remainder is the
  deliverable list.

## Deep dive: Detection, monitoring and defence in depth

The defensive mirror of the techniques above, at the depth a report's
remediation section should be able to draw on.

### Network-server monitoring that actually fires

- Alert on frame-counter resets and on counter gaps inconsistent
  with the device's cadence; both are visible in server event data
  and both precede most replay stories.
- Alert on duplicate DevNonce values, join-rate anomalies per
  device, and joins for DevEUIs that have not joined in months.
- Alert on ADR step-changes that move a device more than one data
  rate at a time, and on devices whose reported gateway set changes
  completely overnight (possible relocation, possible rogue gateway).
- Keep gateway inventory authoritative: a new gateway ID forwarding
  traffic for the tenant is an event, not a pleasant surprise.
- Log and retain join-accept parameters (negotiated version,
  OptNeg, CFList issued) so a downgrade is discoverable after the
  fact, not only during a test.

### Key storage on devices

- Root keys in unprotected MCU flash are readable through any
  exposed debug port (SWD/JTAG/UART bootloader) and often through
  the firmware image itself. The upgrade path is a secure element
  (for example an ATECC608-class part or an SE050-class part, both
  commonly paired with LoRaWAN stacks) holding the root keys and
  performing the join cryptography, so extraction requires breaking
  the element, not reading the flash.
- Middle options that still beat plaintext flash: MCU readout
  protection fuses actually enabled and verified, keys obfuscated
  per-device (raises cost, does not change the class of attack -
  report it as such), and debug interfaces disabled in production
  firmware builds.
- Factory provisioning is part of storage: keys injected over an
  unauthenticated UART in the factory, or printed in full on a
  commissioning label, are stored in the factory and on the label
  too. Assess the whole path, not just the chip.

### Migration and configuration end-states

- **1.0.x to 1.1 migration** is a fleet programme, not a server
  toggle: devices need both root keys provisioned and a stack that
  negotiates 1.1; the join server must hold the separated keys; the
  acceptance test is a captured join showing OptNeg set and the
  four-key derivation in use on the server side.
- **Frame-counter enforcement** end-state: relaxation off in every
  production tenant, ABP devices either migrated to OTAA or carried
  as named exceptions with persistent counters verified by test.
- **Gateway end-state:** Basics Station with TLS (ideally mutual)
  or Semtech UDP confined to a trusted segment or tunnel; managed
  gateways with signed updates and unique credentials; the UDP
  port not reachable from the general LAN, let alone the internet.
- **Detection limit, stated honestly:** a passive listener with an
  SDR is undetectable. Defence against passive capture is the
  protocol's encryption and metadata discipline (cadence, payload
  sizes, join frequency), never detection of the receiver.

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

## Worked walkthrough

Authorized lab only: tester-owned device and gateway, a local
network server (for example the ChirpStack lab from the deep
dive above), and receive-only SDR work unless transmission is
explicitly licensed and in scope. The goal is one complete pass
— provision, join, capture, decode, and judge frame-counter and
key-handling behaviour from evidence.

> [!NOTE]
> All keys, DevEUIs, and payloads below are lab values with
> marker bytes. Never reuse production root keys in a lab, and
> never transmit on a band or power level your authorisation
> and local regulation do not cover.

### Step 1 — Provision the lab device

In the lab network server, create a tenant, an application, and
a device profile matching the device's LoRaWAN version and
region, then register the device with lab-only OTAA credentials:

| Field | Lab value pattern |
|---|---|
| DevEUI | Tester-assigned, recorded in the notes |
| JoinEUI / AppEUI | Lab join server value |
| AppKey (1.0.x) / NwkKey + AppKey (1.1) | Random lab keys, generated for this exercise |
| Activation | OTAA (ABP only when the assessment specifically targets it) |
| Frame-counter reset | Disabled unless the test is about reset handling |

Record the exact profile settings — LoRaWAN version, regional
parameters revision, RX1/RX2 defaults — because every later
observation is judged against them.

### Step 2 — Join and send a marker uplink

Power the device in range of the lab gateway and watch the
network server's device event log for the join request, join
accept, and first uplink. Send a payload containing a marker,
for example the ASCII bytes `LAB-LORA-001` on a chosen FPort,
so the frame is identifiable in every capture and log.

```bash
# Follow application events on the lab MQTT broker
# (topic template per the ChirpStack deep dive above;
# adjust tenant/application IDs to the lab deployment)
mosquitto_sub -h 127.0.0.1 -t 'application/+/device/+/event/up' -v
```

Confirm in order: join accepted with the expected DevAddr,
uplink received with FCntUp starting where the profile says it
should, payload decoded to the marker, and MIC valid. Any
deviation is recorded before going further — it is either a
provisioning error or the first finding.

### Step 3 — Capture the same uplink on SDR (receive only)

```bash
# HackRF: 10 seconds centred on 868.1 MHz at 2 MSPS, int8 IQ.
# Adjust centre frequency to the lab region/channel plan.
hackrf_transfer -r lab-uplink.iq -f 868100000 -s 2000000 \
  -n 20000000 -a 0 -l 32 -g 40
ls -lh lab-uplink.iq
sha256sum lab-uplink.iq
```

Decode the capture with the gr-lora / gr-lora_sdr flowgraphs
from the tooling section, using the spreading factor, bandwidth,
and coding rate the device profile declares. The decoded
PHYPayload is the evidence artefact; the IQ file is its raw
backing. File both with the capture settings and timestamp.

### Step 4 — Parse the frame mechanically

Save as `parse_phy.py`. It splits a PHYPayload hex string into
MHDR, FHDR fields, FPort, and MIC so frame-counter and DevAddr
claims come from parsing, not eyeballing.

```python
#!/usr/bin/env python3
"""Split a LoRaWAN PHYPayload into its named fields."""
import sys

def parse(hex_payload: str) -> dict:
    frame = bytes.fromhex(hex_payload)
    if len(frame) < 1 + 7 + 4:
        raise ValueError("frame too short for MHDR+FHDR+MIC")
    mhdr = frame[0]
    dev_addr = frame[1:5][::-1].hex()       # little-endian on air
    fctrl = frame[5]
    fcnt = int.from_bytes(frame[6:8], "little")
    fopts_len = fctrl & 0x0F
    rest = frame[8 + fopts_len:]
    fport = rest[0] if len(rest) > 4 else None
    mic = frame[-4:].hex()
    return {"mtype": mhdr >> 5, "dev_addr": dev_addr,
            "fctrl": f"{fctrl:02x}", "fcnt_up": fcnt,
            "fopts_len": fopts_len, "fport": fport, "mic": mic}

if __name__ == "__main__":
    for item in sys.argv[1:]:
        print(item, parse(item))
```

```bash
# Replace with the PHYPayload hex from your lab decode/log
python3 parse_phy.py 40a1b2c3d4000100014c41422d4c4f52412d30303111223344
```

### Step 5 — Frame-counter and replay judgement

Send several marker uplinks and record FCntUp each time, then
test the two behaviours that decide replay resistance:

1. Restart the device without rejoining. If it resumes with a
   reset frame counter under the same session keys and the
   server accepts, that is a finding — counters must be
   monotonic per session or the device must rejoin.
2. In the lab only, replay a captured uplink frame through the
   gateway path the authorisation covers (or re-inject the
   decoded frame at the network-server test interface). A
   correct server drops it as a duplicate / counter regression;
   acceptance is the finding, with the server log as evidence.

### Step 6 — Judge and clean up

| Observation | Judgement |
|---|---|
| Join, marker uplink, MIC valid, counters monotonic | Baseline behaviour confirmed |
| Counter reset accepted under same session | Replay-resistance failure |
| Replayed frame accepted and delivered | Network-server validation failure |
| ABP device with counters reset allowed | Known-risk configuration; severity by deployment context |
| Root keys shared across lab devices | Provisioning failure; per-device keys required |

Write Evidence -> Finding -> Path with capture hashes, parsed
frames, and server logs; remove the lab device, keys, and
captures from the server when the exercise ends.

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

## Sources & references

Primary specifications and vendor documentation consulted for the
protocol, radio, and tooling details in this skill. Consult the
revision in force for the deployment under test; LoRaWAN behaviour
differs between revisions in ways this skill flags where they matter.

- LoRa Alliance, *LoRaWAN L2 1.0.4 Specification* (TS001-1.0.4) -
  MAC frame format, OTAA/ABP activation, session-key derivation,
  frame counters, MAC commands, and device classes for the fleet
  most commonly deployed.
- LoRa Alliance, *LoRaWAN L2 1.1 Specification* (TS001-1.1) -
  separated NwkKey/AppKey hierarchy, FNwkSIntKey / SNwkSIntKey /
  NwkSEncKey / AppSKey derivation, DevNonce and JoinNonce as
  monotonic counters, OptNeg negotiation, and rejoin requests.
- LoRa Alliance, *LoRaWAN Regional Parameters RP002* (revisions
  RP002-1.0.1 to RP002-1.0.4) - channel plans, data-rate tables,
  RX1/RX2 defaults, dwell-time and duty-cycle behaviour, and sync
  word / preamble format per region (EU868, US915, AS923 and the
  other regional plans).
- LoRa Alliance, *Backend Interfaces Specification* (TS002) -
  network-server / join-server / application-server roles and the
  roaming interfaces referenced in the architecture section.
- LoRa Alliance FUOTA package specifications: TS003 *Application
  Layer Clock Synchronization*, TS004 *Fragmented Data Block
  Transport*, TS005 *Remote Multicast Setup*, TS006 *Firmware
  Management Protocol*, and TS007 *Multi-Package Access*, with
  TR002 *FUOTA Process Summary* describing how the packages combine.
- Semtech, *SX1276/77/78/79 Datasheet* and *SX1261/2 Datasheet* -
  LoRa modem parameters, preamble and sync-word configuration
  (including the 0x34 public / 0x12 private convention and the
  SX126x 16-bit forms 0x3444 / 0x1424), sensitivity, and time-on-air
  calculation. Semtech application note AN1200.13, *SX1272/3/6/7/8
  LoRa Modem Designer's Guide*, for the airtime formulae.
- Semtech, *LoRa Basics Station* documentation and the Basics
  Station LNS/CUPS protocol references - WebSocket-based gateway
  protocol replacing the legacy Semtech UDP packet forwarder, whose
  message types (PUSH_DATA, PULL_DATA, TX_ACK and companions) are
  documented in Semtech's packet-forwarder materials.
- The Things Network / The Things Stack documentation
  (thethingsnetwork.org/docs and docs.thethings.network) - public
  documentation of the join procedure, key hierarchy ("The Things
  Certified Security" overview of 1.0.x versus 1.1 derivation),
  ABP frame-counter requirements, device classes, and regional
  plans as implemented by a production network server.
- ChirpStack documentation (chirpstack.io) - ChirpStack v4
  architecture, Gateway Bridge configuration (Semtech UDP and
  Basics Station backends, TOML configuration), device profiles,
  provisioning, MQTT integration topics, and FUOTA support.
- rpp0/gr-lora project documentation and shipped flowgraphs
  (`lora_receive_file.grc`, `lora_receive_realtime.grc`) - the
  `lora_receiver` hierarchical block, its sample-rate, centre /
  target frequency, spreading-factor, bandwidth, and coding-rate
  parameters, and file-based versus real-time decoding workflows.
- tapparelj/gr-lora_sdr project documentation (EPFL) - GNU Radio
  3.10 out-of-tree LoRa transceiver, `lora_sdr_lora_rx` /
  `lora_sdr_lora_tx` blocks, oversampling guidance, LDRO handling,
  and the example flowgraphs (`lora_RX.grc`, `tx_rx_usrp.grc`).
- GNU Radio project documentation (gnuradio.org / wiki.gnuradio.org)
  - flowgraph construction, GNU Radio Companion, and the UHD/USRP
  source blocks and utilities (`uhd_fft`, `uhd_usrp_probe`) used in
  the reception workflow.
- Great Scott Gadgets, HackRF documentation (hackrf.readthedocs.io)
  - `hackrf_transfer` and `hackrf_sweep` command references: receive
  / transmit file modes, frequency and sample-rate flags, LNA gain
  (0-40 dB), VGA gain (0-62 dB receive, 0-47 dB transmit), RF amp,
  and baseband filter bandwidth selection.
- RTL-SDR project documentation (rtl-sdr.com) - `rtl_sdr`,
  `rtl_power`, and related utilities: tuner gain, sample-rate
  limits (notably the approximately 2.4-3.2 MSPS practical range),
  and the uint8 IQ file format.
- gqrx project documentation (gqrx.dk) - receiver control, FFT /
  waterfall configuration, gain and AGC handling, and IQ recording
  behaviour for survey work.

- LoRa Alliance, *LoRaWAN® L2 1.0.4 Specification* (TS001-1.0.4,
  October 2020) — direct PDF of the link-layer specification
  cited above: MAC frame formats, join procedure, session-key
  derivation, and device classes.
  https://lora-alliance.org/wp-content/uploads/2021/11/LoRaWAN-Link-Layer-Specification-v1.0.4.pdf
- ChirpStack, *Architecture* documentation — component model
  (Concentratord, MQTT Forwarder, Gateway Bridge, network
  server) behind the lab topology and provisioning assessment.
  https://www.chirpstack.io/docs/architecture.html
- Great Scott Gadgets, *HackRF documentation* — host tools
  (`hackrf_transfer`, `hackrf_sweep`), gain stages, and IQ file
  format for the capture workflow.
  https://hackrf.readthedocs.io/
- rpp0, *gr-lora* — GNU Radio LoRa receiver blocks and shipped
  flowgraphs used for file-based and real-time decoding.
  https://github.com/rpp0/gr-lora
- tapparelj, *gr-lora_sdr* (EPFL) — GNU Radio 3.10 LoRa
  transceiver blocks, oversampling and LDRO handling.
  https://github.com/tapparelj/gr-lora_sdr

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-lorawan-sdr - decode LoRaWAN frames and map the attack surface.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_lorawan.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py lorawan --help
```

Sinopsis: `usage: offensive_lorawan [-h] [--frame FRAME] [--file FILE] [--show SHOW] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py lorawan --frame 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py lorawan --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--frame FRAME` | — |
| `--file FILE` | — |
| `--show SHOW` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
