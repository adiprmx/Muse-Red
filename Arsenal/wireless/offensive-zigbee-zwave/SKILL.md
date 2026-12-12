---
name: offensive-zigbee-zwave
description: Assess Zigbee, Z-Wave, and IEEE 802.15.4 mesh networks on owned devices: Touchlink abuse, key transport, S0/S2 security weaknesses, and replay or jamming exposure.
---
# Zigbee / Z-Wave / Mesh

Audit low-power mesh networks - Zigbee, Z-Wave, Thread, and raw IEEE
802.15.4 - for weak key handling, insecure commissioning, and missing
replay protection, using lab or owned devices only.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Mesh protocols trade cryptographic strength for battery life, cheap
silicon, and painless commissioning.

> **The principle:** That trade is where the findings live.

A Zigbee bulb, a Z-Wave lock, and a Thread sensor may all claim
"128-bit AES encryption" on the box while differing completely in how
keys are generated, transported, rotated, and revoked - and it is the
key lifecycle, not the cipher, that usually breaks.

Three protocol families dominate this skill:

- **Zigbee** (including Zigbee 3.0 and the legacy Zigbee Light Link
  profile) runs on IEEE 802.15.4 at 2.4 GHz worldwide and at sub-GHz
  in some regions. Security centres on a single network key shared by
  every node, link keys for pairwise traffic, and a trust centre -
  usually the coordinator - that admits devices and distributes keys.
- **Z-Wave** runs on regional sub-GHz frequencies (for example
  868.42 MHz in Europe, 908.42 MHz in North America) using ITU G.9959
  PHY/MAC. Its security generations - S0, S2 Access Control, S2
  Authenticated, and S2 Unauthenticated - differ enormously, and a
  network is only as strong as its weakest included node.
- **Thread and raw 802.15.4** underpin Matter-over-Thread and many
  proprietary sensor networks. Thread's commissioning and MLE key
  hierarchy are better designed than legacy Zigbee, but border router
  configuration and dataset handling introduce their own failure modes.

The recurring weakness classes are:

- Well-known or publicly leaked link keys used to encrypt network key
  transport during joining.
- Commissioning windows (Touchlink, install codes, DSK entry) that can
  be triggered, observed, or brute-forced by a nearby attacker.
- Security downgrade: forcing a device from S2 to S0, or from a unique
  install-code link key to a global default key.
- A single shared network key: one extracted node key compromises the
  whole mesh, past and future, until rekeying.
- No frame-counter discipline, making captured frames replayable.
- Unauthenticated management frames - leave, rejoin, factory reset -
  that let an attacker eject or hijack nodes.
- Physical extraction: keys sitting in unprotected flash on a cheap
  node, readable over SWD, UART, or SPI.

This skill works at proof-of-concept level. The goal is to prove a
specific weakness - "this bulb joins with a key encrypted under the
public Touchlink key", "this lock accepts an S0 downgrade" - on
equipment the tester owns, in a controlled RF environment, and to
translate the result into a remediation. It is not a licence to touch
a neighbour's smart home, a tenant's lock, or a building's lighting
system.

## When to use

Use this skill when any of the following are in scope:

- A product under evaluation contains a Zigbee, Z-Wave, Thread, or
  other 802.15.4 radio (check the FCC/CE filing, the module markings,
  or the vendor's protocol badges).
- A smart-home or building-automation penetration test explicitly
  lists mesh devices: bulbs, plugs, locks, thermostats, blinds,
  sensors, alarms, or energy meters.
- A hub or gateway (coordinator, Z-Wave controller, border router)
  is in scope and its commissioning behaviour needs review.
- A vendor claims Zigbee 3.0, Z-Wave S2, or Matter certification and
  the claim needs independent verification.
- Firmware for a mesh node is available and key storage, frame
  counters, or join logic need review alongside over-the-air testing.
- A red-team engagement includes physical-proximity objectives against
  owned facilities where mesh devices control locks, alarms, or HVAC.

Do not use this skill for:

- Wi-Fi testing of any generation - that is a separate discipline.
- Bluetooth or BLE-only devices, even if the same hub also speaks
  Zigbee; test each radio on its own merits.
- Any mesh network you do not own or hold written authorization for,
  including networks that merely happen to be audible from your lab.
  Mesh frames travel through walls; audibility is not authorization.
- Safety-critical systems in production - medical telemetry, fire
  panels, industrial safety interlocks - outside a dedicated lab rig.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission **before any active step**, including before the first transmit of any kind. Passive reception is the default starting posture and, in many jurisdictions, the only posture allowed without further checks.

Write down, at minimum:

| Field | What to record |
|---|---|
| Asset owner | Legal owner of every device, hub, and premises involved |
| Permission | Written authorization naming mesh/RF testing explicitly |
| Device inventory | Make, model, firmware, role (coordinator, router, end device, lock, sensor) for each target |
| Frequencies | Bands and channels in scope (2.4 GHz channels 11-26; regional sub-GHz allocations) |
| Transmit permission | Explicit yes/no per technique: join attempts, Touchlink, jamming, replay |
| RF environment | Shielded enclosure, Faraday tent, or open lab; distance to non-target networks |
| Safety exclusions | Locks, alarms, medical or heating devices that must not be disrupted, or only on a bench |
| Data handling | How captured frames, keys, and network datasets will be stored and destroyed |
| Time window | Agreed testing hours, especially for anything audible outside the lab |
| Stop conditions | Any real-world effect (a real door unlocking, a real alarm) halts testing immediately |

Radio regulation notes that shape scope:

- Transmit power, duty cycle, and band plans differ by region. The
  868 MHz band in Europe carries strict duty-cycle limits; the test
  plan must respect them even in a lab.
- Jamming - even "brief, just to test resilience" - is illegal to
  radiate in most jurisdictions. Perform denial-of-service evaluation
  inside a shielded enclosure with cabled or attenuated paths, or not
  at all.
- Z-Wave frequencies are region-locked in certified devices. Do not
  reflash a device to a foreign region's frequency plan for open-air
  testing.
- Receiving is broadly lawful in many places, transmitting is not the
  same question. When in doubt, stay receive-only and say so in the
  report.

If any field above is unknown, the engagement is not ready for active
work. Passive inventory of your **own** bench devices may proceed;
nothing else does.

## Workflow

Work through the phases in order. Each phase produces evidence the
next phase depends on, and skipping to active attacks without the
passive picture wastes the commissioning windows you may only get once.

1. **Scope and bench setup.** Confirm the authorization record from
   the section above. Build the bench: target devices on isolated
   power, a dedicated test hub/coordinator you control, host machine
   with capture tooling, and - for any transmit-heavy or disruptive
   work - a shielded enclosure or Faraday tent with feed-through power
   and data. Photograph device labels and record firmware versions.

2. **Passive discovery and inventory.** Receive-only. Scan the 2.4 GHz
   802.15.4 channels and the regional Z-Wave frequencies. Identify
   PAN IDs, extended PAN IDs, coordinator addresses, Z-Wave HomeIDs,
   node IDs, device types, and traffic patterns. Map which nodes talk
   to which, how often sleepy end devices wake, and which clusters or
   command classes appear. Deliverable: a device and network map built
   entirely without transmitting.

3. **Protocol and security-posture fingerprinting.** From passive
   traffic and device documentation, determine: Zigbee profile and
   version (legacy HA, ZLL, Zigbee 3.0), security level and frame
   counter behaviour; Z-Wave security class per node (none, S0, S2
   variant) and the controller's inclusion defaults; Thread version
   and border router type where present. Note mixed-posture networks -
   one S0 node in an S2 network is a finding in itself.

4. **Commissioning observation.** With the test hub, commission a
   sacrificial owned device while capturing every frame. Record how
   the network key is transported: encrypted under which link key?
   Is an install code used, and is it unique per device? For Z-Wave,
   capture inclusion: is S2 offered, is the DSK verified out of band,
   does the controller silently fall back to S0 or unauthenticated
   inclusion? Repeat with the device at increasing range - several
   attacks only work inside a proximity window, and the report must
   state the range honestly.

5. **Key-material assessment.** Attempt, in the lab, the known weak-key
   paths for the observed profile: default and leaked link keys for
   key transport decryption, Touchlink key derivation, install-code
   derivation from a printed label or QR you legitimately hold. Where
   firmware or a sacrificial node is available, attempt key extraction
   from flash over debug interfaces to prove the "one node = whole
   network" property. Store any recovered key as sensitive evidence,
   never in the body of the report.

6. **Active technique validation.** Only the techniques the scope
   explicitly permits, only against bench devices: Touchlink reset or
   hijack of a sacrificial bulb, S2-to-S0 downgrade attempt against a
   sacrificial lock or plug, replay of a captured command frame,
   unauthenticated leave/reset frames, rogue coordinator or rogue
   controller inclusion. One technique, one device, one observation -
   then record the result before moving on.

7. **Impact demonstration at PoC level.** Show the minimum real effect
   that proves the finding: a bulb changes state, a plug toggles, a
   sensor reading is spoofed, a lock cycles **on the bench**. Do not
   chain a mesh weakness into the home LAN, cloud account, or physical
   premises unless the scope explicitly includes that chain and a
   separate authorization covers it.

8. **Remediation verification.** Apply the fix - firmware update,
   re-inclusion at the correct security class, install-code-only
   joining, Touchlink disabled, network rekey - and repeat the failing
   test. A finding is not closed by a vendor statement; it is closed
   by the same capture now showing the attack failing.

9. **Reporting and evidence handling.** Assemble the report from the
   evidence log (see Evidence & reporting). Securely delete captured
   network keys, datasets, and DSKs at the end of the engagement, or
   hand them to the asset owner through an agreed channel - never keep
   a working key to someone's lock network as a souvenir.

## Techniques

### Zigbee key transport and joining weaknesses

| Variant | Condition | Signal in capture | Edge cases |
|---|---|---|---|
| Default trust-centre link key | Legacy HA profile; joining without install codes | Network key transport decrypts with the well-known "ZigBeeAlliance09" key | Some stacks randomise after join; capture must include the join moment |
| Leaked ZLL master / Touchlink link key | ZLL or Zigbee 3.0 devices accepting Touchlink commissioning | Key transport decrypts with the publicly leaked Touchlink key | Certified Zigbee 3.0 stacks may restrict Touchlink to proximity and short windows |
| Install code present but optional | Hub UI allows "add without code" fallback | Join succeeds with the default key when code entry is skipped | The fallback, not the code mechanism, is the finding |
| Install code derived from MAC/label | Code printed on device or derivable from EUI-64 | Anyone with brief physical or photo access can derive the link key | Treat label exposure (retail shelf, installer photos) as part of the attack surface |
| Cleartext key transport | Very old or misconfigured stacks, security level 0 test modes | APS transport-key command readable without decryption | Confirm it is not a test PAN left in production firmware |
| Rejoin without rekey | Device rejoins after reset with the same network key, indefinitely | Old captures stay valid; an evicted device can return | Some hubs rotate the key on a schedule - verify, do not assume |

Key handling rules for this class:

- Always capture a **fresh join of a sacrificial device**; steady-state
  traffic alone rarely proves how the key moves.
- A decrypted network key converts every later test (replay, spoofing,
  rogue node) from speculative to trivial - record it as its own
  finding with the highest severity in the mesh section.
- Check whether the hub ever rotates the network key (on device
  removal, on schedule, never). "Never" plus "key recoverable" is the
  worst combination and should be stated in one sentence.

### Touchlink abuse

Touchlink was designed so a remote control could commission a bulb by
being held close to it. The same proximity model, plus a leaked master
key, makes it the classic Zigbee attack surface.

| Technique | Preconditions | Expected result | Limits / notes |
|---|---|---|---|
| Identify Touchlink-capable targets | Passive scan; device supports ZLL/Touchlink commissioning | List of bulbs/devices that answer inter-PAN frames | Inter-PAN frames are unauthenticated by design at the scan stage |
| Scan request / device discovery | Transmitter within range; target in a receptive state | Target identifies itself and its capabilities | Works across PANs - the target need not be on your network |
| Factory reset via Touchlink | Leaked Touchlink key known; target accepts reset request | Bulb resets and leaves its owner's network | Disruptive: bench devices only; this is a denial-of-service against a real home |
| Steal / re-commission device | Target reset or in commissioning state; attacker runs own coordinator | Device joins the test network under attacker control | Proves hijack; perform only with sacrificial devices in the shielded setup |
| Channel change / network update abuse | Target accepts Touchlink network management frames | Device migrates channel or PAN, orphaning it from its hub | Some firmware versions ignore these frames - a non-result is still evidence |

Defensive signals to record while testing: does the device require a
physical action (power-cycle pattern, button) to enter Touchlink
mode? Does the hub notify the owner when a device leaves? Does
Touchlink disable itself after first commissioning? Each "yes" lowers
severity and belongs in the report.

### Z-Wave S0 and S2 attacks

| Variant | Condition | Weakness | PoC proof |
|---|---|---|---|
| S0 with fixed/weak nonce handling | Legacy S0 nodes, especially early firmware | S0 encrypts with AES-OFB-style construction and a nonce exchange that early implementations botched, including predictable or zero nonces | Capture inclusion and early traffic from a sacrificial S0 node; show nonce behaviour in the analysis, not just the claim |
| S0 inclusion key exchange sniffing | Attacker in range during the brief inclusion window | The network key is exchanged protected only by a temporary key that, in the classic attack, is all zeros in vulnerable implementations | Include a sacrificial node while capturing; demonstrate key recovery from the capture in the lab |
| S2 downgrade | Controller or node willing to fall back when S2 inclusion fails or is interfered with | Attacker jams or disrupts the S2 exchange so the user retries and accepts S0 or unauthenticated inclusion | On bench devices only: disrupt, retry, and record the security class the node actually ends up with |
| S2 Unauthenticated accepted for a lock-class device | Controller policy allows the lowest S2 class for any device | No DSK verification means no proof the included node is the physical device the user intended | Show the controller's class negotiation result for a door-lock-command-class device |
| DSK handling flaws | DSK printed on packaging, entered partially, or never compared | The out-of-band check that makes S2 strong is skipped in practice | Record the exact inclusion UX: how many DSK digits were actually verified |
| Mixed network fallback | S2 controller, some S0 or non-secure nodes | Secure commands may be mirrored, bridged, or routed in ways that expose state; non-secure nodes can be spoofed outright | Spoof a non-secure sensor frame on the bench and observe the automation reaction |
| No security (legacy inclusion) | Pre-S0 devices still in the network | Frames are unauthenticated and trivially replayable | Replay a captured "on" frame to a sacrificial plug |

Z-Wave-specific notes:

- Inclusion windows are short and user-initiated. Most Z-Wave attacks
  are therefore **window attacks**: the report must state what the
  victim user had to be doing (including a new device) for the attack
  to work. An attack that needs a 30-second window once a year is
  real but rated differently from an always-on weakness.
- Node IDs are small and HomeIDs are visible in cleartext headers;
  addressing is not a secret and must never be treated as one.
- A controller backup (NVM dump) contains the network keys. If the
  engagement includes the controller, treat its backup files and
  debug interfaces as key material and test their protection.

### Replay, spoofing, and frame-counter failures

| Check | How to test (bench) | Pass condition | Failure meaning |
|---|---|---|---|
| Zigbee NWK frame counter | Capture a valid command frame; retransmit it unchanged later | Receiver rejects it as a duplicate / stale counter | Captured frames are permanent capabilities - record once, act forever |
| APS counter and per-link keys | Replay an APS-encrypted frame from a second node address | Rejection tied to source address and counter | Address spoofing plus replay becomes full impersonation |
| Z-Wave nonce / sequence discipline | Replay a captured S0 or S2 frame after its window | Frame rejected outside its nonce or sequence context | Any recorded command (unlock, disarm) can be re-fired at will |
| Sensor spoofing | Transmit a forged sensor report (contact, motion, temperature) from a test node | Network rejects frames not bound to an enrolled node and key | Automations can be driven by an outsider: alarms suppressed, heating or locks triggered |
| Leave / reset frame abuse | Send an unauthenticated leave or factory-reset request to a sacrificial node | Device ignores management frames that are not properly secured | One packet ejects a device - a standing denial-of-service |
| Coordinator/controller impersonation | Stand up a rogue coordinator with the same PAN identifiers | Nodes refuse to migrate without proper key proof | Combined with a reset attack, the whole network can be harvested |

### Jamming and availability (shielded lab only)

| Technique | What it proves | Constraints |
|---|---|---|
| Single-channel noise on the active 802.15.4 channel | Whether the network detects interference or migrates channel | Shielded enclosure only; log duration and recovery behaviour |
| Reactive jamming of join windows | Whether commissioning fails safe or falls back to a weaker mode | Never radiate; cabled or enclosed setup only |
| Z-Wave band interference on the bench | Whether supervision reports and fail-safe states (lock stays locked, alarm reports trouble) engage | Life-safety devices only on a dedicated rig, never in situ |
| Selective node isolation | Whether one jammed router orphans a subtree and whether the mesh heals | Measure heal time; "mesh" marketing often exceeds mesh reality |

Availability findings are reported as **resilience observations**,
not as "we jammed it, therefore critical". The severity lives in what
the system does while jammed: a lock that fails secure and an alarm
that reports trouble are good outcomes and should be written as such.

### Physical and firmware key extraction

| Path | Typical exposure | What to prove |
|---|---|---|
| UART console on a node or hub | Boot logs printing keys, dataset, or a root shell | Photograph the console output; redact keys in the report |
| SWD/JTAG left enabled | Full flash readout including network key and link keys | One sacrificial node yields the whole network key - state it that plainly |
| SPI flash on a bulb/plug | Unencrypted external flash with key storage | Same as above; note whether keys are in a secure element instead |
| Hub backups and cloud exports | Network dataset or Z-Wave NVM in a downloadable backup | Who can download it, and is it encrypted at rest? |
| Debug/test modes in production firmware | Vendor test PAN, test keys, or an engineering backdoor command class | Any test credential that works on production units is a critical finding |

## Tooling

> [!TIP]
> Use tooling by role. Learn the concepts and keep versions pinned in the engagement notes; do not hard-code local machine paths into a report.

| Role | Tooling concepts | Notes |
|---|---|---|
| 802.15.4 capture | A sniffer firmware flashed to a common dev board or a dedicated 802.15.4 sniffer dongle, feeding a packet analyser with Zigbee/Thread dissectors | Verify the sniffer hears the whole channel; a missed join frame invalidates key-transport analysis |
| Packet analysis | A general packet analyser with ZCL, APS, NWK, and MLE dissectors; decryption profiles loaded with candidate keys | Keep a separate analysis profile per candidate key so "which key worked" is itself recorded evidence |
| Zigbee interaction | A Python-based 802.15.4/Zigbee attack and interaction framework (KillerBee-class tooling) plus the sniffer radio as transmitter | Transmit features are lab-only; confirm the radio's transmit path works before the engagement window, not during |
| Z-Wave capture and interaction | A Z-Wave sniffer (Zniffer-class) with the appropriate regional firmware, and a development controller for inclusion experiments | Sniffing S2 requires the network keys or DSK material for the bench network - use your own test network's keys |
| SDR support | A general-purpose SDR receiver for spectrum surveys and confirming which band a mystery device uses | Receive-only by default; SDR transmit belongs in the shielded setup with explicit permission |
| Shielding | Faraday tent or shielded box with filtered power/data feed-throughs | Measure attenuation with a known transmitter inside and receiver outside before trusting it |
| Debug access | UART adapter, SWD probe, SPI flash reader, logic analyser | For sacrificial hardware only; expect at least one device to be destroyed by decapping-adjacent curiosity - do not go there, it is never needed |
| Record keeping | Capture files with per-phase naming, a timestamped test log, hash-chained evidence storage | Captures contain live network keys - encrypt the evidence store |

Tooling discipline:

- Calibrate range claims. "Works at 10 metres" must mean it was
  measured at 10 metres on this bench, through this wall material -
  or it must not be written.
- Keep a known-good capture of a clean join for every device type.
  Most analysis confusion is a broken capture, not a broken protocol.
- Never run transmit tooling "just to see if it works" outside the
  shielded setup. The see-if-it-works frame is still a transmission.

## Deep dive: Zigbee stack layering for testers

For orientation across radio families in general, see the general
wireless overview skill (`offensive-wifi`); this section is the
Zigbee-specific layering that the rest of this skill assumes.

Read a Zigbee frame from the bottom up. Every layer answers a
different assessment question, and a finding usually names exactly
one layer: the cipher lives low, the trust decisions live high.

### PHY and MAC (IEEE 802.15.4)

- PHY: in the 2.4 GHz band, O-QPSK at 250 kbit/s on 16 channels,
  numbered 11-26, each 2 MHz wide on a 5 MHz spacing. The centre
  frequency is `2405 + 5 * (channel - 11)` MHz, so channel 11 is
  2405 MHz, channel 15 is 2425 MHz, channel 20 is 2450 MHz,
  channel 25 is 2475 MHz, and channel 26 is 2480 MHz. Sub-GHz
  802.15.4 pages exist (for example 868 MHz in Europe, 915 MHz in
  North America) but consumer Zigbee is overwhelmingly 2.4 GHz.
- Channel choice is evidence, not trivia. Wi-Fi channels 1, 6, and
  11 sit on top of Zigbee channels 11-14, 16-19, and 21-24
  respectively, which is why Zigbee2MQTT and ZHA both steer users
  to channels 15, 20, and 25 - they fall in the gaps. Channel 26
  is clear of Wi-Fi 1/6/11 but some radios transmit at reduced
  power there and some devices do not support it at all. A network
  found on channel 12 under a busy Wi-Fi channel 1 explains
  "random dropouts" without any security finding at all - record
  the channel plan before blaming the protocol.
- MAC: frames are at most 127 bytes. Addressing is a 16-bit short
  address inside a PAN (identified by a 16-bit PAN ID) plus the
  globally unique 64-bit EUI-64 (IEEE) address. The MAC provides
  acknowledgements, CSMA-CA channel access, beacon and association
  machinery, and its own optional AES-CCM security - which Zigbee
  does not rely on for its main security model. What the tester
  takes from the MAC layer: PAN ID, source and destination short
  and extended addresses, the frame sequence number, and whether
  the frame asked for an ACK. A sniffer locked to the wrong
  channel hears none of this, however good the rest of the setup
  is - which is why discovery (below) sweeps all 16 channels.

### NWK layer

The network layer forms and maintains the mesh: network formation
by the coordinator, address assignment, route discovery (route
request / reply, link status), and the NWK command frames -
leave, rejoin request / response, network update, network report -
that several tests in this skill abuse. NWK security is the
shared network key applied with AES-128-CCM, with a 32-bit frame
counter per sender. Two consequences dominate testing:

- Because one key serves the whole network, NWK decryption is
  all-or-nothing: hold the network key and every routed frame on
  the PAN opens; lose it and steady-state traffic is opaque.
- The frame counter is the replay defence at this layer. A stack
  that accepts a counter it has already seen, or that resets the
  counter on rejoin without rekeying, has no replay defence in
  practice, whatever the specification text says.

### APS layer

The application support sub-layer sits between NWK and the
application. It carries endpoints, clusters, and profiles; it
provides fragmentation, duplicate rejection on its own 8-bit APS
counter, and - critically - the APS command frames that move key
material: Transport Key, Update Device, Remove Device, Request
Key, Switch Key, Verify Key, and Confirm Key. APS security, when
used, is pairwise under a link key between two devices, which is
why the trust centre's conversation with a joining device can be
protected even before that device holds the network key. When
you hunt a key-transport weakness, you are hunting in APS
command frames; when you hunt a command-spoofing weakness, you
are usually looking at APS data frames that were only protected
at NWK level.

### ZDO, profiles, endpoints, and ZCL clusters

- The Zigbee Device Object (ZDO) lives on endpoint 0 and speaks
  the Zigbee Device Profile (ZDP). ZDP requests discover devices
  and services (Node Descriptor, Active Endpoints, Simple
  Descriptor), bind devices to each other, and manage the network
  (Management Leave, Management Permit Joining, Management
  Network Update). An unauthenticated or over-permissive ZDP
  service is a management-plane finding in its own right: ask
  what a joined-but-untrusted node - or, on some stacks, any
  sender - can make the coordinator disclose or do via ZDP.
- Application endpoints are numbered 1-240. Endpoint 242 is the
  Green Power endpoint. A single physical device can expose
  several endpoints (a double wall switch is the classic case),
  and each endpoint carries its own cluster list.
- Profiles: Home Automation and Zigbee 3.0 both use application
  profile `0x0104`; legacy Zigbee Light Link used `0xC05E`. The
  profile in the Simple Descriptor tells you which commissioning
  and security era the device was built for before you capture a
  single join.
- The Zigbee Cluster Library (ZCL) defines the actual device
  behaviour. Clusters a tester meets constantly:

| Cluster | ID | Why it matters |
|---|---|---|
| Basic | `0x0000` | Model, manufacturer, firmware strings - fingerprinting without joining |
| Identify | `0x0003` | Identify command makes a device flash or beep; a favourite unauthenticated nuisance check |
| Groups / Scenes | `0x0004` / `0x0005` | Group addressing lets one frame actuate many devices at once |
| On/Off | `0x0006` | The minimal impact proof for plugs and bulbs |
| Level Control | `0x0008` | Dimming; pairs with On/Off in lighting proofs |
| OTA Upgrade | `0x0019` | Firmware image transfer - see the OTA section below |
| Poll Control | `0x0020` | Governs how often sleepy devices check in; affects window timing |
| Door Lock | `0x0101` | Lock/unlock and PIN-code management on Zigbee locks |
| Window Covering | `0x0102` | Blinds and shutters - a physical-effect cluster |
| Thermostat | `0x0201` | Setpoints; heating impact claims need this cluster in the capture |
| Color Control | `0x0300` | Lighting colour; harmless PoC target |
| Temperature Measurement | `0x0402` | Sensor spoofing evidence is a forged report on this cluster |
| Occupancy Sensing | `0x0406` | Motion/presence reports that automations trust |
| IAS Zone | `0x0500` | Intrusion and safety sensors (contact, motion, smoke) - spoofing here suppresses or forges alarms |
| Touchlink Commissioning | `0x1000` | The inter-PAN commissioning cluster, on the ZLL profile - see below |

ZCL has two command families: global commands (read attributes,
write attributes, configure reporting, discover attributes) that
work across clusters, and cluster-specific commands (On, Off,
Lock Door, and so on). Attribute reads are an assessment tool by
themselves: a device that answers a Basic or OTA attribute read
from any joined node is telling you its firmware version for free,
which is exactly what an attacker needs to pick an exploit.

## Deep dive: Trust centre, key hierarchy, and key transport

### Centralised and distributed security

Zigbee defines two network security models, and the model decides
who the trust centre is:

- **Centralised**: one device - the trust centre, almost always
  the coordinator - admits joiners, holds the trust centre link
  keys, and transports the network key to each joiner. This is
  the Zigbee 3.0 home-network model and the one most hub
  assessments meet.
- **Distributed**: there is no trust centre. Routers admit
  joiners and transport the network key encrypted under a
  distributed security global link key shared by all certified
  devices of that profile era. Lighting networks built on the
  legacy Light Link model behave this way. The assessment
  consequence: in a distributed network there is no single hub
  to harden; every router is an admission point.

### Key hierarchy

| Key | Scope | How a device gets it | What it protects |
|---|---|---|---|
| Master key | Pairwise, long-term (SKKE) | Pre-shared or established by Symmetric-Key Key Establishment | Establishing a link key in high-security mode; rarely seen in consumer kit |
| Trust centre link key (TCLK) | Joiner <-> trust centre | Pre-configured: default global key, distributed global key, Touchlink preconfigured key, or derived from a unique install code | APS encryption of the network key transport and later trust-centre commands |
| Application link key | Pairwise between two application devices | Transported by the trust centre, or established with SKKE/CBKE | APS-encrypted unicast between that pair (for example hub-to-lock) |
| Network key | Whole PAN, with a sequence number | Transported at join; a new key can be transported and activated with Switch Key | NWK security on all routed traffic, and APS payloads that rely on NWK security |
| Touchlink link key | Inter-PAN commissioning session | Derived from the leaked ZLL master key using the scan transaction and response identifiers | The Touchlink network-join exchange |

Three properties to state explicitly in every report:

1. The network key is a **group key**. Extraction from any one
   node, or decryption of any one join, compromises all NWK
   traffic for as long as that key stays current - including
   captures recorded earlier under the same key.
2. Link keys are only as strong as their provisioning. A unique
   install-code-derived TCLK is a real pairwise secret; the
   default global TCLK is a published constant, so "APS-encrypted
   with the link key" can mean anything from sound to theatre
   depending on which TCLK was used. Name which one.
3. Key update is a mechanism, not a habit. The specification
   provides Transport Key plus Switch Key for rotating the
   network key, but most consumer hubs never rotate outside a
   network rebuild. Test for rotation; do not infer it from the
   specification's support for it.

### The well-known key-transport weakness, step by step

This is the best-documented weakness in the Zigbee ecosystem -
analysed in the Z3Sec work and in published Zigbee security
research since the mid-2010s - and it is worth walking through
precisely, because the report has to name the exact step that
failed:

1. The joining device associates at MAC/NWK level and sends a
   trust-centre rejoin or device-announce sequence. At this point
   it holds no network key.
2. The trust centre sends an APS **Transport Key** command
   containing the current network key. The command is
   APS-encrypted under the joiner's trust centre link key.
3. If that TCLK is the default global key, the encryption key is
   public: the Zigbee specification itself fixes the default
   centralised-security global trust centre link key to the
   16 bytes `5A 69 67 42 65 65 41 6C 6C 69 61 6E 63 65 30 39`,
   the ASCII string "ZigBeeAlliance09".
4. A passive sniffer on the right channel therefore recovers the
   network key from a single join capture - no transmission, no
   interaction with the victim network, and no way for the hub
   to detect that it happened. Tools: `zbdsniff` (below) exists
   for exactly this step, and Wireshark does it interactively
   once the default key is in its pre-configured key table.
5. From that moment the attacker holds the group key: decrypt
   the whole capture history under that key, and - with a
   transmitting radio - impersonate nodes at NWK level.

The fix the specification intends is the install code (next
section): a per-device secret, so step 3's key is unique and
unknown to the sniffer. The finding, therefore, is never "Zigbee
is broken"; it is "this hub, with this device, on this firmware,
transported the network key under the published default key
because the install-code path was absent, optional, or bypassed".

Variants of the same failure to test for:

- **Distributed global link key**: in distributed (Light Link
  era) networks the transporting key is a shared global value
  for the profile, so the same passive recovery applies with a
  different constant.
- **Touchlink preconfigured link key**: Touchlink joins derive
  their transport protection from the leaked master key (see
  commissioning section), so a Touchlink join capture is also a
  key-recovery opportunity.
- **Key sent with NWK security only, or in the clear**: seen in
  very old stacks, test modes, and some proprietary profiles.
  In Wireshark this shows as a Transport Key command whose key
  field is readable with no APS key configured at all.

### Insecure rejoin

A device that loses its parent rejoins. Zigbee distinguishes a
**secure rejoin** (the device still holds the network key and
proves it) from a **trust centre rejoin**, and - the dangerous
case - an insecure path in which a device that has forgotten or
never had valid key material is re-admitted and re-transported
the network key under the default TCLK. Assessment questions:

- After a factory reset, does the device need a fresh permit-join
  window and (where supported) a fresh install code, or does the
  hub silently re-admit its EUI-64?
- Does the hub treat a rejoin from a device it previously removed
  as a new join (with logging and owner notification) or as a
  continuation?
- Does anything rotate when a device is removed? If removal only
  deletes the hub's UI entry while the network key stays the
  same, the removed device - or anyone who extracted its key -
  still holds a working network key. That sentence, when true,
  is usually the most important line in the mesh section.

### Install codes in depth

An install code is a per-device random value - 6, 8, 12, or 16
bytes, followed by a 16-bit CRC over the code - printed on the
device label or encoded in its QR code. The trust centre and the
joiner each derive the joiner's unique TCLK from the code with
the AES-128 Matyas-Meyer-Oseas (MMO) hash defined in the Zigbee
specification, and the network key is then transported under
that derived key. Properties that matter for testing:

- The derivation is deterministic and public; the secrecy is
  entirely in the code. The specification's own worked example:
  install code `83FE D340 7A93 9723 A5C6 39B2 6916 D505` with
  CRC `C3B5` derives the link key
  `66B6900981E1EE3CA4206B6B861C02BB`. Use this vector to verify
  your own derivation tooling before trusting it on a capture.
- Because the code is printed, label exposure is key exposure:
  retail-shelf photographs, installer photos, marketplace listing
  pictures, and returned units all leak it. Record where the
  code appears (device only? box? manual? quick-start card that
  users throw away - or keep in a drawer?).
- A hub that accepts the code but also offers "add without code"
  has the weakness, not the feature. Test the fallback path
  explicitly; it is the path an attacker uses.
- CRC is error detection, not authentication: a short code with
  a valid CRC is not evidence the code was random. Check whether
  codes across several units of the same model look sequential,
  MAC-derived, or otherwise predictable - predictable install
  codes collapse back to the default-key case for an attacker
  who can enumerate them.

## Deep dive: Commissioning assessment in depth

Commissioning is where every key above is either protected or
given away, so it gets its own method. Capture first, judge
second: for each commissioning mode the hub or device supports,
produce one clean capture of a sacrificial device joining, and
answer the mode's questions from that capture alone.

### Classic / EZ-mode commissioning

EZ-mode (from the Home Automation profile) simplified joining to
"open the network, press the device button, done". Its security
is exactly the key-transport story above: the join is only as
strong as the TCLK used. Zigbee 3.0 kept the same user flow and
changed the expected key provisioning to install codes. When a
hub markets "Zigbee 3.0 pairing", test which era's key handling
actually happens in the capture.

### Touchlink in depth

Touchlink commissioning uses **inter-PAN frames**: frames sent
outside the sender's PAN, unauthenticated at NWK level, carrying
the Touchlink Commissioning cluster (`0x1000`). The exchange, at
mechanism level:

1. The initiator sends a Scan Request. Nearby Touchlink targets
   answer with a Scan Response carrying their identifiers and
   capabilities - this alone is a discovery primitive against
   devices on foreign networks.
2. The initiator may send an Identify Request (target flashes),
   then a Network Start Request (for a new network) or Network
   Join Router / Join End Device Request (into the initiator's
   network). The network key inside these requests is encrypted
   under a session link key derived from the ZLL master key and
   the transaction/response identifiers exchanged in the scan.
3. A Reset to Factory New Request tells the target to leave its
   network and restore defaults.

The ZLL master key was distributed under NDA to certified
manufacturers and leaked publicly in the mid-2010s; since then,
every step above has been implementable by anyone with a
transmitting
802.15.4 radio, which is the fact the Z3Sec research demonstrated
against production lighting. Assessment questions, in order:

- Does the device answer inter-PAN scans at all after it has
  been commissioned by its owner? (Many stacks only accept
  Touchlink in a window after power-on or a button pattern -
  measure the window, in seconds and in trigger conditions.)
- Is there a received-signal-strength proximity expectation, and
  does the firmware actually enforce it? Touchlink's design
  assumed the initiator is centimetres away; implementations
  that ignore signal strength accept resets from across the
  street, which changes the severity sentence completely.
- Does a factory-reset-via-Touchlink produce any owner-visible
  event at the hub (device left, device unavailable), or does
  the bulb simply vanish?
- After reset, will the device preferentially rejoin its old
  network, or will it join the first coordinator that offers -
  which, in the test, is yours?

### Network steering, permit-join, and windows

For non-Touchlink joins, record: how permit-join is opened (hub
button, app, automatically at boot?), for how long (measure it -
254 seconds is a common Zigbee2MQTT and stack default, not a
law), whether it can be opened per-router as well as at the
coordinator, and whether an open window is visible anywhere to
the owner. A hub that re-opens joining after every power cycle,
or that leaves joining open indefinitely after a failed pairing,
turns every window attack in this skill into a standing attack.

## Deep dive: KillerBee workflows

KillerBee (River Loop Security; originally by Joshua Wright) is
the reference Python framework for IEEE 802.15.4 and Zigbee
assessment: a driver layer over specific radios, Scapy-based
packet dissection, and a set of small tools that each do one job.
Pin the version in the engagement notes - the tools are old,
Python-2-era in places, and flag spellings differ between the
classic and current releases, so confirm each command against
the installed tool's own help before the window, not during it.

### Hardware KillerBee actually drives

| Radio | Notes for the tester |
|---|---|
| ApiMote (v4) | Built for KillerBee; supports sniffing and injection; the least-friction option when available |
| Atmel RZUSBSTICK (AT86RF230) | The classic KillerBee radio. Sniffs as shipped; **injection requires flashing the KillerBee firmware** onto the stick - a stock stick that "captures fine" will silently fail every transmit test |
| TelosB / Tmote Sky motes | Supported via their 802.15.4 radios; increasingly hard to source |
| TI CC2531 USB dongle | The ubiquitous cheap sniffer (with TI or ZBOSS sniffer firmware) for Wireshark capture. Treat it as a capture device for Wireshark workflows; do not assume KillerBee injection support for it |

Whichever radio: verify the transmit path on the bench network
before the engagement (join your own test PAN, replay one of
your own frames), and record which firmware the radio runs in
the evidence log. Half of all "device is immune" results in this
field are a sniffer that could not transmit.

### Recon and capture workflow

```bash
# 1. Identify attached KillerBee radios (device strings are used
#    as the -i argument of the other tools)
zbid

# 2. Active discovery: transmit beacon requests while hopping
#    channels 11-26, log each network found to CSV.
#    This TRANSMITS - bench or authorised scope only.
zbstumbler -v -w networks.csv

# 3. Passive capture on the channel the target PAN uses
#    (channel 15 here), to libpcap
zbdump -i /dev/ttyUSB0 -c 15 -w join-ch15.pcap

# 4. The same capture, streamed live into Wireshark instead
zbwireshark -i /dev/ttyUSB0 -c 15

# 5. Convert a legacy Daintree SNA capture to libpcap
#    (direction is detected from the input file)
zbconvert -i legacy-capture.dcf -o legacy-capture.pcap
```

Notes that keep these honest:

- `zbstumbler` is active: it transmits a beacon request on each
  channel and listens for beacon responses, printing PAN ID,
  source, extended PAN ID, stack profile/version, and channel
  for each network. Run it in the lab and you will also enumerate
  the neighbours - deconfliction data, not targets.
- `zbdump` requires both a channel (`-c`, also accepted as `-f`)
  and an output file (`-w` libpcap, or `-W` Daintree SNA). Add
  `-P` with a PAN ID in hex to keep only one PAN's frames when
  the band is busy, and `-n` to stop after a fixed packet count.
- `zbwireshark` takes no capture file: it starts Wireshark
  reading from a pipe (`wireshark -k -i -`) and feeds it live.
  Use it while commissioning, so a missed transport frame is
  visible immediately and the join can be repeated while the
  window is still open.

### Key recovery workflow

```bash
# Search a join capture for a Transport Key command and try to
# recover the transported key using a candidate transport key.
# First candidate on a centralised network is always the
# default trust centre link key (the ASCII string below);
# KillerBee hashes the candidate internally before trial
# decryption.
zbdsniff -f join-ch15.pcap -k ZigBeeAlliance09 -v

# Process every pcap in a directory of join captures at once
zbdsniff -d captures/ -k ZigBeeAlliance09

# Search a binary memory/flash dump from a sacrificial node for
# the key that decrypts the first encrypted frame of a capture
zbgoodfind -f node-flash.bin -r join-ch15.pcap
```

How to read the results: `zbdsniff` printing a network key is a
complete proof of the key-transport finding - save its output,
the capture, and the exact candidate key that worked. A
"Decrypt failed" line is narrower than it looks: it rules out
that candidate key for that capture, nothing more. Work the
candidate list in order - default TCLK, distributed global key,
Touchlink-derived key, install-code-derived key for the
sacrificial device, key extracted from the sacrificial node -
and record which candidate succeeded, because that identity is
the finding. `zbgoodfind` is the bridge to the physical section:
it slides a 16-byte window across a memory dump and trial-
decrypts a captured encrypted frame at each offset, so a flash
image plus one encrypted frame yields the key without anyone
having to know where in flash the key lives.

### Active workflow (authorised bench only)

```bash
# Replay frames from a libpcap capture on channel 15, one frame
# per second (ACK frames in the capture are skipped by the tool)
zbreplay -i /dev/ttyUSB0 -r plug-on.pcap -c 15 -s 1.0

# Flood a coordinator/router with association requests from
# randomised addresses, alternating full-function and
# reduced-function device types (shielded bench only - this is
# a denial-of-service test against the association path)
zbassocflood -p 0x1A2B -c 15 -s 0.1
```

Discipline for both: `zbreplay` retransmits the capture as-is,
including its original frame counters - which is precisely the
test. If the target acts on the replayed frame, replay
protection failed; capture the replay and the effect together.
For `zbassocflood`, the `-p` value is the target PAN ID from
your own `zbstumbler` run, `-s` is the per-packet delay, and
the pass condition is boring: the coordinator keeps answering
legitimate joins and its real children stay associated
throughout the flood.

## Deep dive: Packet dissection in Wireshark

Wireshark's dissectors are named `wpan` (IEEE 802.15.4),
`zbee_nwk`, `zbee_aps`, and `zbee_zcl` (with ZDO under
`zbee_zdp` on the APS layer). Current field names use the
`zbee_` prefix; pre-2.0 captures and old write-ups use
`zigbee_nwk`-style names for the same fields - translate, do
not re-capture. Load candidate keys under Edit > Preferences >
Protocols > ZigBee > Pre-configured Keys, one row per candidate,
and set the ZigBee security level to "AES-128 Encryption,
32-bit Integrity Protection" (ENC-MIC-32, the level Zigbee
uses); which key row decrypts a frame is itself evidence, and
Wireshark shows it in the security header's key label.

Display filters that earn their keep, all against a join
capture first:

```text
# Every 802.15.4 frame - the sanity check that the sniffer works
wpan

# Frames to or from the coordinator (short address 0x0000)
zbee_nwk.src == 0x0000 || zbee_nwk.dst == 0x0000

# MAC-level broadcast frames
wpan.dst16 == 0xffff

# APS commands only - the key-management plane
zbee_aps.cmd.id

# Transport Key commands: the key-transport moment itself
zbee_aps.cmd.id == 0x05

# Transport Key commands, showing the transported key type
# (read the decoded zbee_aps.cmd.key_type value in the frame:
#  a network key transport is the join finding)
zbee_aps.cmd.id == 0x05 && zbee_aps.cmd.key_type

# Remove Device and Request Key commands
zbee_aps.cmd.id == 0x07 || zbee_aps.cmd.id == 0x08

# NWK Leave commands, and rejoin requests/responses
zbee_nwk.cmd.id == 0x04
zbee_nwk.cmd.id == 0x06 || zbee_nwk.cmd.id == 0x07

# All traffic for one node, by NWK short address
zbee_nwk.src == 0x1a2b || zbee_nwk.dst == 0x1a2b

# On/Off, Level, Door Lock, and OTA cluster traffic
zbee_aps.cluster == 0x0006
zbee_aps.cluster == 0x0008
zbee_aps.cluster == 0x0101
zbee_aps.cluster == 0x0019

# Frames whose NWK security header is present, with counters
zbee_nwk.security == 1
```

And the same questions from the command line, for evidence
extraction and for checking a capture without opening the GUI:

```bash
# Frame numbers of every Transport Key command in a join capture
tshark -r join-ch15.pcap -Y "zbee_aps.cmd.id == 0x05" \
  -T fields -e frame.number -e zbee_nwk.src -e zbee_nwk.dst \
  -e zbee_aps.cmd.key_type

# Per-node frame-counter progression (replay analysis: look for
# a counter that repeats or goes backwards for the same source)
tshark -r steady-state.pcap -Y "zbee_nwk.security == 1" \
  -T fields -e zbee_nwk.src -e zbee.sec.counter

# Count frames per PAN-layer protocol to spot foreign PANs that
# shared the channel during the capture
tshark -r join-ch15.pcap -q -z io,phs
```

Reading a join in order: MAC association request/response,
device announce (ZDP cluster `0x0013` on endpoint 0), APS
Transport Key from the coordinator, then the joiner's first
NWK-secured traffic. If the Transport Key frame decrypts at APS
level with the default key row and the key inside then decrypts
the NWK traffic that follows, the chain is proven in one
capture - screenshot both decryptions, with the recovered key
itself redacted, and cite the two frame numbers.

## Deep dive: Z-Wave protocol and S2 in depth

### Radio and network shape

Z-Wave runs over ITU-T G.9959 PHY/MAC on regional sub-GHz
frequencies - 868.42 MHz in Europe, 908.42 MHz in North
America, with other regions on their own assignments in the
860-930 MHz range - at 9.6, 40, and 100 kbit/s data rates.
Classic Z-Wave is a routed mesh of at most 232 nodes (node IDs
are one byte; 1 is normally the primary controller) under one
32-bit HomeID. Z-Wave Long Range is a separate, star-topology
mode with 12-bit node IDs and no routing, and it changes the
security story (below). Frames carry HomeID and node IDs in
cleartext headers at every security level: addressing metadata
is never confidential, and any assessment that treats a HomeID
as a secret has misunderstood the protocol.

### S0, at mechanism level

S0 (the Security 0 command class, `0x98`) protects frames with
AES-128 in an OFB-style construction, keyed by the network key,
with a nonce split between a sender-generated nonce and a
receiver-generated nonce exchanged in a Nonce Get / Nonce
Report handshake before each secured message. Two mechanism
facts drive the findings:

- **Key exchange**: at inclusion, the network key is sent to the
  joiner encrypted under a temporary key. In the classic,
  widely-implemented vulnerable form, that temporary key is all
  zeroes, so a sniffer who captured the inclusion exchange
  recovers the network key offline - the Z-Shave-era result that
  made S0 inclusion sniffing a standard test. The window is
  only the inclusion itself, which is why S0 findings are
  always window findings.
- **Nonce discipline**: because the encryption is a stream
  construction, nonce reuse is keystream reuse. Early
  implementations shipped predictable, fixed, or zero nonces,
  and a receiver that accepts a replayed nonce report re-opens
  the replay question for every frame that follows. Test by
  capturing a sacrificial node's nonce behaviour across several
  secured messages and across a reboot: nonces that repeat,
  restart from a fixed value, or are accepted twice are the
  finding, stated at that mechanism level.

### S2, at mechanism level

S2 (Security 2 command class, `0x9F`) replaces all of that:
an ECDH exchange on Curve25519 between controller and joiner
establishes a temporary secure connection, the joiner proves
its identity out of band with its Device Specific Key (DSK),
and the controller then grants one or more **security classes**,
each with its own 16-byte network key, transported inside the
ECDH-protected channel. Frames are protected with AES-128-CCM,
sequence numbers and the Singlecast / Multicast nonce mechanisms
(SPAN and MPAN) replace the S0 nonce handshake, and the
Transport Service command class (`0x55`) segments large secured
frames. The classes:

| Class | Granted to | DSK verified? | Consequence if it is the highest class a lock holds |
|---|---|---|---|
| S2 Access Control | Door locks, garage door operators, other barrier devices | Yes - PIN entry required | Correct posture for an access device |
| S2 Authenticated | Sensors, lighting, thermostats, most mains devices | Yes - PIN entry required | Encrypted and authenticated, but the device sits outside the access-control key domain |
| S2 Unauthenticated | Devices that cannot present a DSK | No | Anyone in range during inclusion could have been the "device" - an active attacker in the window owns the inclusion |
| S0 Legacy | Pre-S2 devices | No (and the all-zero temporary key issue above) | Inclusion sniffing and nonce findings apply in full |
| None | Non-secure inclusion | No | Frames are cleartext and unauthenticated; replay is trivial |

DSK mechanics, because the UX is the test: the DSK is a
40-digit decimal string in eight groups of five, printed on the
device and encoded in its SmartStart QR code. For authenticated
inclusion the controller displays the DSK with the **first five
digits missing** and the user types those five digits - the PIN -
from the label. That proves the person including the device is
holding that device. Everything that weakens this is a finding:
a controller that pre-fills the PIN from the RF exchange, that
accepts inclusion when PIN entry is skipped or wrong, that only
compares part of the PIN, or that defaults a lock-class device
to S2 Unauthenticated so no PIN is ever asked for. Five digits
is 100,000 possibilities - adequate as a presence proof inside
a short inclusion window, worthless if the controller allows
unlimited retries inside that window, so count the retries it
allows.

SmartStart deserves its own line: the installer scans QR codes
into the controller's provisioning list **before** powering the
devices, and each device then includes itself when powered.
The assessment questions move accordingly - who can add entries
to the provisioning list, are provisioned-but-never-seen DSKs
pruned, and does the controller alert when a provisioned device
appears months later? Z-Wave Long Range devices include only
via SmartStart, and Long Range offers no S0 and no S2
Unauthenticated class at all - a Long Range-only network has
structurally removed two downgrade paths, which is worth saying
in the report when true.

### Downgrade, at mechanism level

An S2-to-S0 downgrade is not a protocol message; it is a
negotiation outcome. The attacker interferes with the S2
inclusion (jamming the ECDH or KEX frames inside the shielded
bench setup) so inclusion fails, and the user - or the
controller's own fallback policy - retries at a lower class.
What to record: the exact class the node ends up holding after
each induced failure, whether the controller told the user the
class changed, and whether re-including "properly" afterwards
upgrades it or leaves the weak class in place. A controller
that silently lands a lock on S0 after one failed S2 attempt
has the finding, even though every individual protocol message
it sent was well-formed.

### Command classes that carry impact

| Command class | ID | Assessment use |
|---|---|---|
| Basic | `0x20` | Set/Get/Report that many devices mirror onto their real function - a Basic Set to a plug is the minimal PoC |
| Switch Binary | `0x25` | On/off actuation and state reports for plugs and relays |
| Sensor Multilevel | `0x31` | Temperature/humidity/luminance reports - the spoofing target for sensor-driven automations |
| Meter | `0x32` | Energy reports; forged values corrupt billing-adjacent logic |
| Door Lock | `0x62` | Door Lock Operation Set/Get - the unlock primitive; must only ever be accepted inside the node's granted security class |
| User Code | `0x63` | Lock PIN management - test who can read back, add, or overwrite codes, and whether codes are ever returned in a report |
| Supervision | `0x6C` | Wraps another command and demands a Supervision Report back (working / success / fail). Test both directions: a device that actuates on an unsupervised frame when the controller believes supervision is required, and forged Supervision Reports that tell the controller a command succeeded when it never arrived |
| Multi Channel | `0x60` | One physical device, several endpoints (dual relays, power strips). Endpoints are encapsulated individually - test whether endpoint 2 enforces the same security class as endpoint 1, a classic place for the second relay to be reachable at a lower class than the first |
| Notification | `0x71` | Alarm/event reports (access control, smoke, water). Forged Notification reports drive sirens, push alerts, and "door opened" automations; suppressed ones hide real events |
| Firmware Update MD | `0x7A` | Z-Wave firmware image transfer - see the OTA section |
| Security / Security 2 | `0x98` / `0x9F` | The S0 and S2 encapsulation classes themselves |

Inclusion/exclusion abuse rounds out the Z-Wave-specific work:
any controller in exclusion mode can exclude **any** node that
is put into learn mode, including a node from a foreign network -
exclusion is deliberately not authenticated, because its job is
rescuing orphaned devices. The testable version: does the hub
make exclusion easy to trigger accidentally or remotely, does
it log and announce exclusions, and does a lock that is excluded
and re-included come back at the same security class or a lower
one? Similarly, a node put into learn mode while a rogue
controller is in inclusion mode joins the rogue network - which
is why "how does this lock enter learn mode" (button pattern,
power cycle, app action) is a security question, not a usability
one.

## Deep dive: Z-Wave tooling and capture

Z-Wave tooling is thinner than Zigbee's, and the report should
say which of these three depths each result came from:

- **Controller-level (always available)**: a development or
  sacrificial controller you own - Z-Wave.Me's Z-Way (on a
  RaZberry or UZB) or a Z-Wave JS-based controller - driven
  through its own UI/API. Z-Way's automation API answers, for
  example, `GET http://localhost:8083/ZAutomation/api/v1/devices`
  with the device list once authenticated, and its expert UI
  shows per-node security class, interview state, and failed
  commands. Most inclusion, downgrade, and command-class tests
  in this skill are run at this depth: you are testing what the
  controller grants and accepts, with the controller's own logs
  as evidence.
- **Sniffer-level**: Silicon Labs' Zniffer - a Z-Wave module
  flashed with Zniffer firmware, driven by the PC Zniffer
  application - captures G.9959 frames per region and data rate
  and decrypts S0/S2 traffic for networks whose keys you supply
  (your bench network's). This is the depth that proves nonce
  behaviour, SPAN/MPAN handling, and what actually crossed the
  air during an inclusion, as opposed to what the controller UI
  claims happened.
- **SDR survey-level**: a HackRF-class receiver answers "is
  there Z-Wave here, on which regional frequency, how busy" and
  nothing more. A receive-only survey capture at the European
  frequency, for example:

```bash
# Receive-only spectrum capture around 868.42 MHz (EU Z-Wave)
# 2 Msps, IQ written to a complex-float file for later inspection
hackrf_transfer -r zwave-eu-survey.cfile -f 868420000 \
  -s 2000000 -l 32 -g 20
```

  Decoding Z-Wave from raw IQ needs a G.9959 demodulator
  (gr-zigbee-style projects exist for 802.15.4; Z-Wave SDR
  decoding is a research-grade effort) - do not promise frame
  evidence from an SDR in a plan, and do not present a spectrum
  bump as a device finding. Survey depth establishes presence
  and band; Zniffer or controller depth establishes everything
  else.

Region discipline applies to all three: the radio, the Zniffer
firmware, and the controller must all match the target devices'
region, and a mismatch looks exactly like "no devices exist".

## Deep dive: Hub assessment patterns

The hub is where mesh security becomes product security. The
same checks recur across ecosystems; the per-platform notes say
where each check lives.

Cross-platform checks, run for every hub:

- Permit-join / inclusion defaults at boot, after an update, and
  after a failed pairing (see the commissioning section).
- Whether the negotiated security posture per device is shown to
  the owner in plain language, and whether a low posture on a
  lock-class device raises any warning.
- Backup and export: what a hub backup contains (Zigbee network
  key and PAN parameters; Z-Wave network keys per class and the
  controller's DSK list), whether it is encrypted, who can
  trigger an export, and whether restoring a backup onto a
  second controller silently clones the whole network's keys.
- Local API and LAN exposure: which ports the hub listens on,
  whether the local API needs authentication, and whether mesh
  events (unlock, alarm) can be injected from the LAN side by
  calling the hub's API rather than the radio side at all.
- Logging: joins, leaves, exclusions, security-class changes,
  and firmware updates - timestamped, retained, and visible to
  the owner, or none of the above.

### SmartThings

Assess the hub as a cloud-mediated controller: device handlers /
edge drivers run partly on the hub, automations partly in the
cloud. Record which of your test actions worked with the WAN
cable pulled - a lock command that only works via the cloud has
a different availability and account-takeover story than a local
one. Check the app's inclusion flow for the S2 PIN prompt and
for how it labels a device that included at S0 or
unauthenticated, and check whether device removal in the app
performs a real Z-Wave exclusion / Zigbee leave or merely hides
the device.

### Hubitat

Hubitat is local-first, so the assessment centres on the hub's
own web UI and its device pages: each Z-Wave device's page and
the Z-Wave details view show the security class granted at
inclusion (S2 Access Control, S2 Authenticated, S2
Unauthenticated, S0, or none), which makes mixed-posture
enumeration a UI exercise rather than a capture exercise - do
it, and screenshot the lock that is sitting on S0. For Zigbee,
the device page and the "get info" / fingerprint data identify
model and firmware. Also test the hub's backup file (it contains
the radio databases) and whether the local endpoint / Maker API,
if enabled, can actuate locks without further authentication
from the LAN.

### Home Assistant: ZHA

ZHA (built on zigpy) keeps its network state in the Home
Assistant configuration storage, including the network key in
the coordinator's backup data. Checks specific to ZHA: permit
join is opened from the UI or the `zha.permit` service - time
how long it stays open; the device page shows the clusters ZHA
discovered (compare against the capture - a device whose Door
Lock cluster ZHA never bound is a device whose lock state is
being polled or guessed); and quirks files can change how a
device's clusters are interpreted, so record whether a quirk is
applied to each test device. A coordinator migration in ZHA
restores the same network key onto new hardware by design -
verify who can download that backup from the HA instance.

### Home Assistant: Zigbee2MQTT (Z2M)

Z2M exposes the whole assessment surface as files and MQTT
topics, which makes it the most auditable hub and the easiest
to misconfigure in public:

```bash
# Open joining for 60 seconds on a bench Z2M instance
# (broker on localhost, no auth on this bench broker)
mosquitto_pub -h localhost -t zigbee2mqtt/bridge/request/permit_join \
  -m '{"time": 60}'

# Close joining immediately
mosquitto_pub -h localhost -t zigbee2mqtt/bridge/request/permit_join \
  -m '{"time": 0}'

# Watch join/leave/interview events as they happen
mosquitto_sub -h localhost -t 'zigbee2mqtt/bridge/event' -v
```

- `configuration.yaml` holds `network_key`, `pan_id`, and
  `ext_pan_id` in plaintext. The long-standing documented
  example network key - `01 03 05 07 09 0B 0D 0F 00 02 04 06 08
  0A 0C 0D` - is still the live key on any install that never
  replaced it with a generated one; check for exactly that, and
  for `permit_join: true` left in the file, which re-opens
  joining on every restart.
- The MQTT broker is the hub's control plane: if the broker
  allows anonymous publish, anyone on the LAN can publish to
  `zigbee2mqtt/bridge/request/permit_join` and to any device's
  `/set` topic - that is a hub finding reachable without a
  radio. Test it from a second host with no credentials.
- Z2M's bridge events (`device_joined`, `device_interview`,
  `device_leave` on `zigbee2mqtt/bridge/event`) are the best
  owner-visible logging in this section - check they are
  actually retained or forwarded somewhere the owner looks.

## Deep dive: Replay and jamming - assessment boundaries

The tables earlier in this skill list the tests; this section
fixes the boundaries that keep them defensible:

- **Replay** is a protocol test, not a radio trick: one captured
  frame, retransmitted unchanged, to one bench device, with the
  frame counter story recorded before and after. A replay that
  only works because you also reset the target's power (and
  with it, on some stacks, its stored counters) is a different
  finding - "counter state does not survive reboot" - and must
  be reported as such, not as a clean replay.
- **Jamming** is assessed as resilience behaviour inside
  shielding, per the authorization section: does the network
  detect and report interference, do end devices fail safe, and
  does the system recover without manual re-commissioning when
  the interference stops? The deliverable is those three
  answers. Transmit power, jammer design, and "how wide an area
  can be denied" are not deliverables and are not explored.
- **Downgrade-by-interference** sits between the two: the
  interference is brief, targeted at a commissioning window on
  bench devices, and the evidence is the security class the
  device lands in afterwards - not the interference itself.

## Deep dive: Firmware and OTA update mechanisms

### Zigbee OTA (cluster `0x0019`)

Zigbee OTA upgrade is a pull protocol: the client asks the
server (usually the hub) with Query Next Image, the server
answers with an image notify or a block-by-block transfer
(Image Block Request / Response), and the client finishes with
Upgrade End Request, to which the server responds with an
upgrade decision. Images carry a header with manufacturer code,
image type, and file version, and may carry an ECDSA signature
in stacks that implement signed images. Assessment points:

- Is the image authenticated - signature verified by the
  bootloader, or only a CRC / checksum in the OTA header? A
  device that applies any well-formed image from any joined
  server accepts firmware from anyone who joins the network.
- Who may act as OTA server? If any joined node can announce an
  image with a higher file version, test (bench only) whether a
  sacrificial device starts pulling blocks from a rogue server.
- Version handling: does the client accept a **lower** file
  version (downgrade to a firmware with known vulnerabilities),
  and does the hub pin versions per device or always offer the
  newest it has?
- The hub's image store: where images are cached, whether their
  integrity is checked between download and serving, and
  whether the TLS check on the vendor download can be disabled
  in configuration.

### Z-Wave Firmware Update (command class `0x7A`)

The Firmware Update Meta Data command class transfers an image
in fragments after a Firmware Update Request Get exchange that
names the manufacturer, firmware ID, and checksum. The class
historically relied on a CRC/checksum rather than a signature,
so the assessment leans on transport: updates must only be
accepted inside the node's highest granted security class, from
the controller, and never as an unauthenticated frame. Test
whether a firmware update can be initiated toward a sacrificial
node at a lower class or by a non-controller node, and whether
the node reports activation and version truthfully afterwards
(Firmware Update Report / Version Report) or can be left
half-updated in a way that disables its security interview on
reboot.

### Hub and controller firmware

The hub's own update channel outranks both: a hub that updates
over plain HTTP, skips signature checks, or allows a local
"update from file" with no authentication turns every mesh key
it holds into a LAN-side prize. Record the update mechanism,
the signature story, and whether security fixes are delivered
automatically or wait for the owner to notice a banner.

## Deep dive: Detection and defence in depth

Pair these with the Defence notes section; this is the deeper
"what good looks like, and how you would know" version.

- **Key rotation reality**: rotating a Zigbee network key means
  transporting a new key to every node (Transport Key with the
  new key, then Switch Key to activate it) without orphaning
  sleepy end devices that missed the broadcast - which is why
  most consumer ecosystems never do it outside a rebuild, and
  why "rotate on device removal" is a design commitment, not a
  settings toggle. On the defence side, ask for the last
  rotation date and the mechanism; on Z-Wave, class keys rotate
  only by exclusion and re-inclusion per node, so a "rotation"
  claim there means a maintenance window per device. A roadmap
  answer is acceptable in a report; a settings screenshot that
  does not exist is not.
- **Install-code enforcement**: the control is not "supports
  install codes" but "refuses to join a device that presents
  none, or presents one that does not match" - enforced at the
  trust centre, with the fallback path removed from the UI, not
  merely discouraged. For Z-Wave the twin control is an
  S2-only inclusion policy: the controller refuses S0 and
  unauthenticated grants for device classes that support
  better, and SmartStart provisioning lists are reviewed and
  pruned.
- **Segmentation for hubs**: the hub straddles the mesh and the
  LAN/cloud, so treat it as a boundary device. It belongs on its
  own VLAN or SSID with no inbound LAN access except its app /
  API ports, its local API authenticated, its MQTT broker (Z2M)
  authenticated and not exposed beyond the hosts that need it,
  and its cloud account under MFA - because account takeover of
  a cloud-mediated hub is a mesh compromise with no radio
  involved. Egress rules that limit the hub to its vendor
  endpoints make hub compromise visible as blocked traffic.
- **Detection signals worth wiring to alerts**: a Transport Key
  or inclusion event outside a user-opened window; a device
  leave followed within minutes by a rejoin of the same EUI-64;
  a security-class change on re-inclusion; frame-counter resets
  from a mains-powered node; a burst of association requests
  (the `zbassocflood` shape); sustained channel noise with no
  Wi-Fi explanation (possible jamming); and any OTA image offer
  from a node that is not the hub. None of these need deep
  packet inspection - they are all visible in hub event logs
  and in periodic sniffer spot-checks, which is precisely why
  the absence of logging is itself a finding.
- **Procurement as a control**: require, in writing, Zigbee 3.0
  with install codes enforced or Z-Wave S2 (700/800-series) for
  access devices, a published firmware-update policy with
  signed images, and an end-of-support date. A device that
  cannot meet the first two is excluded from lock and alarm
  roles even if it is allowed on the lighting network.

## Evidence & reporting

Build every finding on the chain **Evidence -> Finding -> Path**:

- **Evidence**: the artefact that proves it - a capture file and frame
  number, a decrypted key-transport frame shown as a screenshot with
  the key itself redacted, a console log, a photo of the device label
  showing the install code location, the controller UI showing the
  negotiated security class.
- **Finding**: the precise statement the evidence supports - "Model X
  bulb, firmware Y, transports the network key encrypted under the
  publicly known Touchlink link key during Touchlink commissioning" -
  with device, firmware, protocol version, and preconditions named.
- **Path**: the attack sequence an adversary would follow, step by
  step, with range, timing window, and user-interaction requirements
  stated honestly, ending at the demonstrated impact.

Per-finding record:

| Field | Content |
|---|---|
| Device | Make, model, hardware revision, firmware version, role in the mesh |
| Protocol posture | Profile/version, security class, key types involved |
| Preconditions | Range, join window, user action, physical access - or "none" |
| Evidence | Capture/log/photo references with timestamps |
| Demonstrated impact | The exact bench effect observed, nothing larger |
| Severity reasoning | Window size, range, skill, and whether the whole network or one node falls |
| Remediation | The specific fix (see Defence notes) and how it was verified |
| Retest result | Pass/fail after remediation, with the new capture reference |

Handling rules:

- Network keys, link keys, DSKs, and Thread datasets are **secrets in
  evidence**. Store them encrypted, reference them by fingerprint or
  last-four in prose, and destroy or hand over at engagement close.
- Distinguish "decrypted with a public key" (anyone can do this
  forever) from "decrypted with a key extracted from our sacrificial
  unit" (anyone with one cheap node can do this). Both are serious;
  they are not the same sentence.
- Report negative results for the headline attacks. "Touchlink reset
  attempted and rejected; device requires a power-cycle pattern to
  enter commissioning" is valuable assurance evidence.

## Defence notes

Recommendations to pair with findings, in the order they usually
matter:

- **Joining**: require unique per-device install codes (Zigbee 3.0) or
  verified DSK entry (Z-Wave S2) for every inclusion; disable fallback
  to default link keys and to unauthenticated classes, especially for
  locks, alarms, and other access-control devices.
- **Touchlink**: disable it after initial commissioning, require a
  physical device action to re-enable it, and prefer app-based
  commissioning over inter-PAN commissioning in new designs.
- **Key lifecycle**: rotate the network key on device removal and on a
  schedule; design for rekeying so that one extracted node does not
  compromise the network permanently; store keys in a secure element
  on at least the coordinator/controller and high-value nodes.
- **Downgrade resistance**: controllers must refuse silent fallback
  from S2 to S0 or from install-code joining to default-key joining,
  and must surface the negotiated security class to the user in plain
  language.
- **Frame discipline**: enforce frame counters and replay rejection at
  NWK, APS, and Z-Wave layers; alarm on counter resets.
- **Management frames**: authenticate leave, rejoin, and reset paths;
  notify the owner out of band (hub app push) whenever a device
  leaves, is reset, or is re-included.
- **Physical**: disable or lock debug interfaces in production, avoid
  printing long-lived secrets on labels where a per-device code is
  not required, and encrypt hub backups that contain network material.
- **Monitoring**: hubs should log commissioning events, security class
  changes, and interference/jamming indicators, and expose them to the
  owner - most mesh compromises are invisible today.
- **Procurement**: prefer certified Zigbee 3.0 / Z-Wave S2 (700/800
  series) / Thread devices with a published update policy; a device
  that cannot be updated cannot be fixed.

## Common mistakes

- **Transmitting before the scope record exists.** The first active
  frame sent without written transmit permission can end the
  engagement and, for jamming, break the law.
- **Testing the neighbour's network by accident.** Open-lab captures
  will contain foreign PANs and HomeIDs. Log their existence for
  deconfliction, analyse none of their content, and never transmit
  toward them.
- **Missing the join.** Arriving after commissioning and analysing
  only steady-state traffic, then declaring key transport "not
  observed, probably fine". Probably is not a finding; re-join a
  sacrificial device and capture it.
- **Claiming "AES-128, therefore secure".** The cipher is almost never
  the weakness. Key generation, transport, storage, rotation, and
  downgrade behaviour are.
- **Rating a window attack as always-on.** If exploitation needs a
  user to include a device in the next 30 seconds while the attacker
  sits in the driveway, the report must say exactly that.
- **Forgetting mixed posture.** Testing the flagship S2 lock while
  ignoring the S0 plug and the non-secure sensor that share its
  network and its automations.
- **Destroying the only evidence.** Re-flashing the sniffer, rotating
  the bench network key mid-engagement, or "tidying" captures before
  the report is written.
- **Leaking keys into the report.** Full network keys, datasets, or
  DSKs pasted into findings, tickets, or chat. Fingerprints only.
- **Touching production locks and alarms in situ.** Bench duplicates
  exist for a reason. A lock that fails to re-lock after your test is
  your incident, not a finding.
- **Assuming Thread/Matter fixed everything.** Better commissioning
  does not excuse an untested border router, a shared dataset, or a
  hub that bridges mesh events into the LAN without authentication.


## Worked walkthrough

End to end on a bench PAN you own: capture your own device
joining, prove whether the network key was transported under a
known key, and check frame-counter behaviour — the three
questions a Zigbee assessment must answer from one capture.

1. Capture the join. Identify the radio, then record on the
   bench PAN's channel while you factory-reset and re-join your
   own sacrificial device:

```bash
zbid                                   # list KillerBee radios
zbdump -i /dev/ttyUSB0 -c 15 -w join-ch15.pcap
# ... reset and re-join the bench device, then stop zbdump ...
```

2. Find the key-transport moment and test the candidate key.
   APS command `0x05` is Transport Key; `zbdsniff` trial-decrypts
   it with the default trust centre link key first:

```bash
tshark -r join-ch15.pcap -Y "zbee_aps.cmd.id == 0x05" \
  -T fields -e frame.number -e zbee_nwk.src -e zbee_nwk.dst \
  -e zbee_aps.cmd.key_type
zbdsniff -f join-ch15.pcap -k ZigBeeAlliance09 -v
```

If `zbdsniff` prints a network key, the join finding is proven:
anyone in radio range during that join could recover the same
key. Redact the key itself in evidence; cite the frame number
and the candidate that worked.

3. Check replay posture from the same capture. Export secured
   frames and verify each source's frame counter only moves
   forward:

```bash
tshark -r join-ch15.pcap -Y "zbee_nwk.security == 1" \
  -T fields -e frame.number -e zbee_nwk.src -e zbee.sec.counter \
  > counters.tsv
```

```python
# check_counters.py - flag counter reuse/regression per source.
import collections, sys
last, problems = {}, []
for line in open("counters.tsv"):
    parts = line.split()
    if len(parts) != 3:
        continue
    frame, src, counter = parts[0], parts[1], int(parts[2], 0)
    if src in last and counter <= last[src]:
        problems.append((frame, src, last[src], counter))
    last[src] = max(counter, last.get(src, counter))
for frame, src, prev, now in problems:
    print(f"frame {frame}: {src} counter {prev} -> {now} (reuse/regression)")
print(f"{len(problems)} counter problem(s) across {len(last)} source(s)")
sys.exit(1 if problems else 0)
```

```bash
python3 check_counters.py; echo "exit=$?"
```

Expected result on a healthy bench PAN: one Transport Key frame
from the coordinator, `zbdsniff` either recovering the key
(default-key join — the finding) or reporting decrypt failure
for that candidate (install-code join — record which candidate
list was exhausted), and zero counter problems. A counter that
repeats for the same source is the replay finding; confirm it
is not a rejoin resetting state before claiming it.

## Self-check

Before closing the engagement, confirm each item:

- [ ] Authorization record completed - owner, permission, devices,
      frequencies, transmit permission, exclusions - before any
      active step.
- [ ] Passive inventory and network map built receive-only, and
      foreign networks deconflicted but never analysed.
- [ ] Security posture fingerprinted per device, including mixed
      S0/non-secure nodes in an otherwise modern network.
- [ ] A fresh join of a sacrificial device captured end to end, and
      the key transport mechanism identified by name.
- [ ] Default/leaked key, install-code, and Touchlink paths each
      tested or explicitly ruled out with evidence.
- [ ] Z-Wave inclusion observed: S2 classes negotiated, DSK handling,
      and downgrade behaviour recorded.
- [ ] Replay, spoofing, and management-frame tests run on bench
      devices with pass/fail recorded per layer.
- [ ] Jamming or availability work, if any, done only inside
      shielding and reported as resilience behaviour.
- [ ] Every finding follows Evidence -> Finding -> Path, with range
      and timing windows stated honestly.
- [ ] Keys and datasets stored encrypted, redacted in prose, and
      destroyed or handed over at close.
- [ ] Remediation verified by retest, not by vendor assurance.

## Sources & references

Primary specifications and vendor documentation:

- Connectivity Standards Alliance, *Zigbee Specification*
  (document 05-3474, Revision 23 and later) - stack layering,
  trust centre model, key hierarchy, the default global trust
  centre link key value, install codes and the AES-MMO
  derivation, APS and NWK command sets.
- Connectivity Standards Alliance, *Zigbee Cluster Library
  Specification* (document 07-5123) and the Zigbee 3.0 and
  legacy Zigbee Light Link profile specifications - cluster
  IDs, Touchlink commissioning and inter-PAN framing.
- Silicon Labs, *Z-Wave Specification* package (PHY/MAC based
  on ITU-T G.9959; application and command class
  specifications, including Security 0, Security 2, Supervision,
  Multi Channel, Door Lock, Notification, and Firmware Update
  MD command classes) and the Z-Wave S2 documentation and
  SmartStart / DSK inclusion guides.
- IEEE, *IEEE Std 802.15.4* - PHY/MAC, channel plans for the
  2.4 GHz band (channels 11-26) and sub-GHz pages.

Tooling documentation:

- River Loop Security, *KillerBee framework* documentation and
  tool sources (`zbid`, `zbstumbler`, `zbdump`, `zbwireshark`,
  `zbconvert`, `zbdsniff`, `zbgoodfind`, `zbassocflood`,
  `zbreplay`) - command syntax in this skill follows the
  upstream tools' own argument parsers.
- Wireshark project, *Display Filter Reference* for `wpan`,
  `zbee_nwk`, and `zbee_aps` - the filter field names used in
  this skill (`zbee_nwk.cmd.id`, `zbee_aps.cmd.id`,
  `zbee_aps.cmd.key_type`, `zbee.sec.counter`, and related
  fields) are taken from those references.
- Silicon Labs, *PC Controller / Zniffer* documentation -
  Z-Wave frame capture with Zniffer firmware and key-based
  decryption of bench networks.
- Zigbee2MQTT documentation - `configuration.yaml` network key
  handling, the documented example network key, and the
  `zigbee2mqtt/bridge/request/permit_join` MQTT API used in
  this skill; Home Assistant ZHA and Z-Wave JS documentation
  for hub-side inclusion and security-class behaviour.

Published research:

- Z3Sec / published Zigbee security research on Zigbee 3.0
  commissioning, including the Touchlink and key-transport
  analyses against production lighting (Goodspeed et al. on
  802.15.4 tooling; the ZLL master key disclosure and
  subsequent Touchlink reset/hijack demonstrations).
- Cognosec / published Z-Wave research on S0 inclusion key
  exchange (the all-zero temporary key and "Z-Shave" attack,
  2018) and on S0 nonce handling in early implementations.
- Joshua Wright, *KillerBee: Practical ZigBee Exploitation
  Framework* (ToorCon, 2009) and follow-on 802.15.4 assessment
  writing - the original tool workflows this skill builds on.

Where a claim in this skill and a source disagree, the source -
in the order: specification, tool's own help/source, vendor
documentation, research paper - wins, and the skill should be
corrected.

### Verified primary links

> [!TIP]
> Specification first, tool help second, vendor documentation
> third, research paper fourth — the order already stated above,
> now with the primary records linked.

- Connectivity Standards Alliance, *Zigbee Specification*
  (document 05-3474-23) — stack layering, trust centre model, key
  hierarchy, and install codes.
  https://csa-iot.org/wp-content/uploads/2023/04/05-3474-23-csg-zigbee-specification-compressed.pdf
- CSA, *PRO Base Device Behavior Specification v3.1* —
  commissioning, reset, and security procedures for Zigbee PRO
  devices. https://csa-iot.org/wp-content/uploads/2025/11/22-65816-030-PRO-BDB-v3.1-Specification.pdf
- CSA, *Zigbee Direct Specification 1.1* (document 20-27688-041) —
  BLE commissioning and control of Zigbee devices.
  https://csa-iot.org/wp-content/uploads/2025/11/20-27688-041-zigbee_direct_spec_v1.1.pdf
- CSA, *Zigbee 4.0 and Suzi announcement* — current specification
  direction, including sub-GHz PHY and Dynamic Link Key.
  https://csa-iot.org/newsroom/the-connectivity-standards-alliance-announces-zigbee-4-0-and-suzi-empowering-the-next-generation-of-secure-interoperable-iot-devices/
- River Loop Security, *ZigBee & Z-Wave Security Brief* — AES-CCM*
  versus S2 AES-CCM-128 comparison and nonce/rolljam discussion.
  https://riverloopsecurity.com/blog/2018/06/zigbee-zwave-part2/
- KillerBee framework (River Loop Security) — the 802.15.4 tooling
  whose argument parsers this skill follows.
  https://github.com/riverloopsec/killerbee
- Wireshark — display-filter reference for `wpan`, `zbee_nwk`, and
  `zbee_aps` fields used in the dissection section.
  https://www.wireshark.org
- Zigbee2MQTT documentation — network-key handling and the
  permit-join MQTT API. https://www.zigbee2mqtt.io
- Home Assistant — ZHA and Z-Wave JS hub-side inclusion and
  security-class behaviour. https://www.home-assistant.io
- Silicon Labs — Z-Wave specification package, S2, SmartStart/DSK,
  and Zniffer documentation. https://www.silabs.com
- Z-Wave Alliance — certification and specification stewardship.
  https://z-wavealliance.org

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-zigbee-zwave - decode 802.15.4 frames and plan the radio work.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_zigbee.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py zigbee --help
```

Sinopsis: `usage: offensive_zigbee [-h] [--frame FRAME] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py zigbee --frame 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py zigbee --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--frame FRAME` | hex frame 802.15.4 |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
