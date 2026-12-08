---
name: offensive-zigbee-zwave
description: Assess Zigbee, Z-Wave, and IEEE 802.15.4 mesh networks on owned devices: Touchlink abuse, key transport, S0/S2 security weaknesses, and replay or jamming exposure.
---
# Zigbee / Z-Wave / Mesh

Audit low-power mesh networks - Zigbee, Z-Wave, Thread, and raw IEEE
802.15.4 - for weak key handling, insecure commissioning, and missing
replay protection, using lab or owned devices only.

## Overview
Level: Advanced

Mesh protocols trade cryptographic strength for battery life, cheap
silicon, and painless commissioning. That trade is where the findings
live. A Zigbee bulb, a Z-Wave lock, and a Thread sensor may all claim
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

Record the target, scope, and permission **before any active step**,
including before the first transmit of any kind. Passive reception is
the default starting posture and, in many jurisdictions, the only
posture allowed without further checks.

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

Use tooling by role. Learn the concepts and keep versions pinned in
the engagement notes; do not hard-code local machine paths into a
report.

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

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
