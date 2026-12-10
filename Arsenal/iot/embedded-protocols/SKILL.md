---
name: embedded-protocols
description: Attack and assess ICS and embedded protocols and buses in authorized lab and plant engagements, from passive capture and dissection to controlled proof-of-concept validation.
---

# Embedded Protocol Attacks

Methodology for assessing industrial and embedded protocols and buses at proof-of-concept level, in a lab or on in-scope plant systems, without endangering a live process.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Embedded and industrial protocols were designed for reliability on
isolated networks, not for hostile networks. Most of them still show it:

- No authentication, or authentication that is optional and rarely enabled.
- No encryption, or encryption bolted on decades after deployment.
- No integrity protection beyond a transport checksum.
- Trust based purely on network reachability: if you can talk, you are believed.
- Long service lives: a controller installed today may run for twenty years.

> **The principle:** That design history is the whole subject of this skill. The assessor's job is to show, with captured evidence, what an actor who reaches the protocol can read, change, or stop — and to do it without becoming the incident.

Scope of this skill:

- Wired field buses and board-level buses.
- Industrial Ethernet and serial industrial protocols.
- Building, automotive-adjacent, and utility protocols where they share
  the same trust model.
- Wireless embedded links only at the protocol layer, not radio attacks.
- Gateway and protocol-translator behaviour, where two trust domains meet.

Out of scope: firmware extraction as a primary activity, radio
exploitation, safety-system defeat, and any live action that could
move a physical output outside the envelope agreed with the owner.

Core principles:

1. Passive first. Most findings can be proven from a capture alone.
2. One variable at a time. Change a single field, observe, revert.
3. The process is not yours. The owner operates it; you observe it.
4. A protocol flaw is not a finding until its effect is evidenced.
5. If a test could affect safety, it belongs in a lab, full stop.

## When to use

Use this skill when:

- An engagement includes a plant, lab, building, or device network
  and the protocols in use are in scope.
- A client asks what network reachability to a controller actually allows.
- A segmentation review needs protocol-level evidence, not just port scans.
- A new gateway, remote-access path, or vendor connection is being
  introduced and its protocol exposure must be assessed first.
- A device is being evaluated before deployment and its bus behaviour
  under malformed or unauthorised input matters.
- An incident review needs to know what a protocol capture does or
  does not prove about past activity.

Do not use this skill when:

- Only enterprise IT systems are in scope and no embedded or
  industrial protocol is reachable.
- The system is live, safety-related, and no lab replica exists for
  the active parts of the test — limit work to passive capture.
- Permission covers the network but not the process owner; both are
  needed before any active step.
- The request is to keep a plant running unsafely or to defeat a
  safety function for convenience.

Inputs you should expect:

- A network or bus diagram, or time to build one from captures.
- An asset list with firmware or model information where available.
- A maintenance window for any active test.
- A named process owner who can say stop and mean it.

Outputs this skill produces:

- A protocol inventory: what speaks, to whom, how often, in cleartext or not.
- Captures and dissections that evidence each claim.
- Controlled proof-of-concept results with observed process effect,
  or an explicit statement that no effect was attempted.
- A findings chain a defender can reproduce and fix against.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Passive capture on a production network also needs permission: captures contain process data, credentials in cleartext protocols, and personal data in some building systems.

Record, in writing, before starting:

| Item | What to record |
|---|---|
| Engagement | Client, engagement name, dates, assessor names |
| Permission holder | Name and role of the person authorising the work |
| Process owner | Name and role of the person who owns the live process |
| Safety authority | Name and role for safety-related systems, if any |
| In-scope networks | Segments, VLANs, serial links, and buses by identifier |
| In-scope devices | Controllers, gateways, stations, by asset tag or address |
| Out-of-scope devices | Anything explicitly excluded, especially safety systems |
| Allowed actions | Passive only, active read, active write, fuzzing — per device |
| Forbidden actions | Output changes, program uploads, stops, restarts, by default |
| Time windows | Maintenance windows and blackout periods |
| Stop conditions | Process states or alarms that halt testing immediately |
| Capture handling | Where captures are stored, who may see them, retention |
| Emergency contact | A phone number that is answered during active tests |

Authorization rules:

- Reachability is not permission. A routable controller is not an
  in-scope controller until the record says so.
- A vendor's remote-access path is in scope only if the vendor
  arrangement is named in the record.
- Safety instrumented systems are out of scope for active testing
  unless a safety authority has signed the specific test.
- If the diagram and the capture disagree about what exists, stop
  active work and reconcile the scope record first.
- Extending scope mid-engagement needs a new written record, not a
  verbal aside in a control room.
- Keep a test log with timestamps for every active action, so the
  owner can correlate your actions with process alarms later.

Stop immediately and contact the process owner if:

- An alarm state appears that was not present before your action.
- A process value moves outside the band the owner described as normal.
- Anyone in the control room asks you to stop, for any reason.
- You discover a device on the bus that is not in the asset record.
- A capture shows traffic you cannot explain on a safety segment.

## Workflow

```mermaid
flowchart LR
    A["1 · Prepare the lab and the record"] --> B["2 · Discover passively"] --> C["3 · Dissect and map the protocol"] --> D["4 · Assess trust and authentication"] --> E["5 · Controlled active validation"] --> F["6 · Robustness at proof-of-concept level"] --> G["7 · Analyse, report, and hand over"]
```

### Phase 0 — Prepare the lab and the record

1. Complete the authorization record from the previous section.
2. Decide which parts of the work are lab-only and which, if any,
   are permitted on the plant network.
3. Build or obtain a lab replica for write, fuzzing, and replay work:
   same protocol, ideally same device family and firmware.
4. Prepare capture storage with access control and enough capacity;
   bus captures grow quickly at short cycle times.
5. Agree the stop conditions and rehearse the stop: who calls it,
   how capture and test tools are halted, how state is reverted.
6. Record baseline timing: normal cycle times, poll intervals, and
   error rates, so later anomalies are attributable.

### Phase 1 — Discover passively

7. Capture on each in-scope segment or bus without transmitting.
8. Identify speakers: addresses, roles, talk patterns, and cycles.
9. Identify listeners and silent nodes from addressing patterns.
10. Classify each flow: cyclic polling, event-driven, engineering,
    supervisory, or peer-to-peer.
11. Note broadcast and multicast traffic and who consumes it.
12. Build the protocol inventory and compare it with the diagram.
13. Flag cleartext flows, unauthenticated flows, and flows crossing
    a trust boundary through a gateway.

### Phase 2 — Dissect and map the protocol

14. Dissect representative frames for each protocol and function.
15. Map the address space actually in use: registers, coils, objects,
    tags, or bus identifiers that carry real data.
16. Distinguish read functions from write functions and from
    programming and control functions.
17. Identify session, sequence, and transaction mechanisms, if any.
18. Identify error behaviour: what a device returns for a bad address,
    a bad function, and a malformed frame.
19. Record which functions the legitimate master actually uses; unused
    enabled functions are a finding in their own right.

### Phase 3 — Assess trust and authentication

20. From the lab, test whether a new, unauthorised speaker is accepted.
21. Test whether reads require any credential, token, or session.
22. Test whether writes require more than reads.
23. Test whether programming functions require more than writes.
24. Where authentication exists, test its defaults: vendor default
    credentials, blank passwords, and shared accounts, in the lab.
25. Where sessions exist, test fixation, reuse, and timeout behaviour
    at proof-of-concept level in the lab.
26. Record exactly which operations an unauthenticated peer can do.
    That list is the core of most findings in this area.

### Phase 4 — Controlled active validation

27. Move to active tests only inside the agreed window and scope.
28. Start with read-only active queries that mirror legitimate traffic.
29. Compare responses with the passive baseline; reconcile differences.
30. In the lab, perform one controlled write to a non-critical point
    and record the observed effect and its reversal.
31. On a plant system, perform a write only if the record explicitly
    allows it, the owner is present, and the point is agreed in advance.
32. Test stop, start, and mode functions only in the lab.
33. Test program upload or download functions only in the lab, and
    only to show that the path exists and is accepted.
34. After each active step, verify the process is back to baseline
    before the next step.

### Phase 5 — Robustness at proof-of-concept level

35. In the lab only, send malformed frames: truncated, oversized,
    wrong length fields, reserved function codes.
36. Observe device behaviour: error, ignore, reboot, watchdog trip,
    stale outputs, or silent acceptance.
37. Test rate sensitivity gently: a modest increase over normal load,
    never a flood against a production controller.
38. Test sequence and replay behaviour in the lab: resend a captured
    legitimate frame and record whether it is accepted again.
39. Test gateway translation: does a restriction on one side survive
    translation to the other side, or is it dropped?
40. Stop robustness work at the first sign of a device fault that
    does not self-recover; record it, do not push further.

### Phase 6 — Analyse, report, and hand over

41. Convert captures and logs into evidence items with timestamps.
42. Build each finding as Evidence, Finding, Path (see later section).
43. Separate confirmed effects from plausible but untested effects.
44. State clearly which tests were lab-only and which touched plant.
45. Hand captures and the test log to the owner under the agreed
    retention rules.
46. Agree retest criteria: what change, verified how, closes each finding.


## Techniques

### Protocol families and their typical trust failures

| Protocol / bus | Typical use | Authentication | Encryption | Common assessment focus |
|---|---|---|---|---|
| Modbus RTU / TCP | PLCs, drives, meters | None | None | Unauthenticated read/write, function-code reach |
| PROFINET | Factory automation | Limited, optional | Rare in legacy | Device naming, unauthenticated control, DCP abuse |
| EtherNet/IP (CIP) | Factory automation | Optional, uneven | Optional TLS variant | Object access, unauthenticated explicit messaging |
| S7 family protocols | One vendor's controllers | Legacy: none; newer: optional | Partial in newer versions | Session setup, program transfer path, mode change |
| DNP3 | Utilities, SCADA | Secure Authentication optional | Optional | Outstation trust, unsolicited responses, SA not enabled |
| IEC 60870-5-104 | Power telecontrol | None in base protocol | Via external TLS profile | Command messages accepted from any peer |
| BACnet | Building automation | Rarely enabled | Rare in legacy | Who-Is flooding, write access to setpoints, BBMD trust |
| KNX | Building control | Newer secure variant optional | Optional | Bus telegrams in clear, programming mode exposure |
| OPC UA | Supervisory integration | Certificates, user tokens | Yes, when configured | Anonymous sessions, weak security policies accepted |
| MQTT (embedded use) | Telemetry, gateways | Broker-defined | Broker-defined | Anonymous publish/subscribe, wildcard topic access |
| CAN / CANopen | Vehicles, machines | None in base CAN | None | Frame injection acceptance, no source identity |
| LIN | Low-cost sub-buses | None | None | Master trust, schedule table exposure |
| I2C / SPI (board level) | Inside devices | None | None | Physical access equals full bus trust |
| UART / serial console | Debug, maintenance | Sometimes a login | None | Exposed debug shells, bootloader interrupts |
| JTAG / SWD | Debug, programming | Rarely locked | None | Unlocked debug equals memory access |
| PROFIBUS / legacy serial | Legacy plant | None | None | Shared-medium trust, no peer identity |
| HART | Instrument loops | None in classic form | None | Secondary master access to instrument config |

### Bus analysis techniques

| Technique | How it is done at PoC level | What it proves | Risk control |
|---|---|---|---|
| Passive capture | Record traffic without transmitting | Who talks, what is cleartext | Capture handling rules |
| Traffic baselining | Measure cycles, sizes, rates over time | Baseline for anomaly claims | Long enough window |
| Frame dissection | Decode fields against the specification | Function and address meaning | Use known-good decoder |
| Address mapping | Correlate addresses with process values | Which points matter | Owner confirms mapping |
| Function inventory | List functions seen and functions enabled | Unused dangerous functions | Lab check for enabled set |
| New-speaker test | Lab peer speaks as a new master | Whether identity is checked | Lab only |
| Read-back test | Query a point actively, compare to capture | Read access without auth | Read-only, in window |
| Single-point write | Write one agreed non-critical point, revert | Write access and effect | Owner present, revert ready |
| Replay test | Resend a captured frame in the lab | Absence of freshness checks | Lab only |
| Sequence test | Reorder or duplicate frames in the lab | Ordering assumptions | Lab only |
| Malformed frame test | Truncate or corrupt one field in the lab | Robustness and fault mode | Lab only, spare device |
| Gateway traversal | Send through gateway, observe other side | Whether restrictions survive | Agreed both sides |
| Session analysis | Observe setup, timeout, teardown | Session strength | Passive or lab |
| Timing analysis | Measure response to delayed frames | Watchdog and timeout behaviour | Lab only |
| Error analysis | Collect error responses by input class | Information leakage, robustness | Lab only |

### Function classes to inventory separately

| Function class | Examples | Why it is separated |
|---|---|---|
| Read | Read registers, objects, tags, inputs | Confidentiality and reconnaissance value |
| Write | Write setpoints, coils, outputs | Direct process influence |
| Control | Start, stop, reset, mode change | Availability and safety relevance |
| Programming | Upload, download, online change | Full logic control, persistence |
| Configuration | Address change, parameter download | Stealthy long-term influence |
| Diagnostics | Status, fault buffers, firmware identity | Reconnaissance value, low risk to test |
| File transfer | Recipe, firmware, log transfer | Code and data movement path |
| Time synchronisation | Clock set, sync frames | Ordering, logging, and sequence effects |

### Gateway and translator checks

- Does the gateway enforce a function allowlist, or translate everything?
- Does it enforce address ranges, or pass any address through?
- Does it log denied requests, and does anyone read that log?
- Does it have its own management interface, and is that in scope and hardened?
- Does it hold credentials for the far side, and how are they stored?
- Does a failure of the gateway fail closed, open, or frozen?
- Can a peer on the less-trusted side reach management functions
  that only exist on the more-trusted side?

### What good evidence looks like per technique

| Claim | Minimum evidence |
|---|---|
| Protocol is cleartext | Capture excerpt showing a readable process value |
| No authentication for reads | Lab log of a new peer reading, plus capture |
| No authentication for writes | Lab single-point write with before/after values |
| Programming path is open | Lab acceptance of a program transfer step, no plant upload |
| Replay is accepted | Lab capture showing duplicate frame and its effect |
| Device faults on malformed input | Lab log, device state before/after, recovery behaviour |
| Gateway drops restrictions | Paired captures from both sides of the gateway |
| Secure option exists but is off | Configuration evidence plus capture showing the insecure mode |

## Tooling

> [!TIP]
> Tooling is described by role. Use the versions and builds your engagement environment provides; verify a tool against a known-good capture before trusting its decoder output.

### Capture and analysis

| Role | Tooling concepts | Notes |
|---|---|---|
| Packet capture | General-purpose packet capture libraries and CLIs | Capture on a mirror port or tap, not on the controller |
| Protocol analysis | GUI and terminal protocol analysers with industrial dissectors | Confirm dissector matches the protocol variant in use |
| Serial capture | Serial terminal and logic capture tools | Record baud, parity, and framing with the capture |
| Bus analysis | Vendor bus monitors and generic CAN/serial analysers | Passive mode first; many tools transmit by default |
| Logic analysis | Multi-channel logic analysers for board-level buses | Needed for I2C, SPI, UART inside a device |
| Timing analysis | Capture statistics and scripting over capture files | Scripting in Python or Lua over exported frames |
| Differencing | Capture comparison scripts | Baseline versus test capture, field by field |

### Active testing

| Role | Tooling concepts | Notes |
|---|---|---|
| Protocol client | Vendor engineering tools and open protocol clients | Prefer the legitimate client for read tests |
| Frame crafting | Packet and frame crafting libraries | Lab use; one field changed per test |
| Replay | Capture replay tools with timing control | Lab only; production replay is forbidden by default |
| Fuzzing support | Structure-aware fuzzing frameworks | Lab only, spare device, power cycle plan ready |
| Scripting | Python with protocol libraries | Pin library versions; log every frame sent |

### Supporting tooling

| Role | Tooling concepts | Notes |
|---|---|---|
| Terminal work | A shell, a serial terminal, checksums for evidence files | Hash captures at handover |
| Documentation | Diagram tools, timestamped test log | The test log is evidence; keep it contemporaneous |
| Lab control | Managed switch with mirroring, isolated lab network | Lab must not route to plant or office networks |
| Time source | A single agreed clock for all logs and captures | Cross-device correlation fails without it |
| Storage | Encrypted volume for captures and logs | Captures can contain credentials and process secrets |

Tooling rules:

- Never run a scanner that transmits against a production controller
  unless the scope record names that exact action.
- Many legacy controllers fault under ordinary port scans. Treat
  scanning itself as an active test with a window and an owner.
- Verify every decoder on traffic whose meaning is already known.
- Keep tool versions in the report; dissector bugs become findings
  about your evidence if you do not.
- Prefer read-only tool modes and confirm the mode before connecting.
- A tool's default wordlist, default scan rate, or default function
  set is not a safety argument.


## Evidence & reporting

Use the chain Evidence -> Finding -> Path for every reported item.
A claim without a capture, a log, or a configuration record is an
opinion, and opinions do not survive a retest.

### Evidence

Collect, for each item:

- The capture file name, its hash, and the capture window.
- The frame numbers or timestamps that show the behaviour.
- The test log entry: what was sent, from what, at what time.
- Before and after values for any state-changing test.
- Device identity: asset tag, model, firmware, and address.
- Whether the evidence came from the lab or from a plant system.
- The scope record line that permitted the action.

Evidence handling:

- Hash captures when the test day ends, not weeks later.
- Store captures under the engagement's access rules.
- Redact process secrets in report excerpts; keep full captures in
  the controlled evidence store, referenced by hash.
- Note clock source and any known clock skew between devices.

### Finding

Write each finding with:

| Field | Content |
|---|---|
| Title | Protocol, function, and missing control in one line |
| Affected assets | Devices and segments, by asset record identifier |
| Evidence | Capture and log references from the evidence list |
| Preconditions | Network position and access an actor needs |
| Demonstrated effect | What was actually done and observed |
| Untested effect | What was not attempted, and why |
| Process impact | Effect on the process, stated with the owner |
| Severity rationale | Based on demonstrated effect, not worst case alone |
| Remediation | Specific protocol, configuration, or segmentation change |
| Retest criterion | The observable change that closes the finding |

### Path

Describe the path an actor would take, step by step:

1. Reach the segment or bus from a stated starting position.
2. Speak the protocol without the missing control stopping them.
3. Perform the demonstrated operation.
4. Achieve the demonstrated effect on the process or device.
5. Optionally persist, only where persistence was demonstrated.

Rules for paths:

- Every step must be either demonstrated or marked as assumed.
- Do not chain an untested step into a severity claim.
- State where segmentation, a gateway, or monitoring would break
  the path today, if it would.
- If the path only works from inside the plant network, say so
  plainly; that is still a finding, with a different severity.

## Defence notes

Defences worth recommending, in the order they usually pay off:

| Defence | What it changes | Notes |
|---|---|---|
| Segmentation with a conduit | Reachability to controllers | Align zones and conduits with a recognised model |
| Protocol-aware firewall or gateway | Function and address allowlists | Blocks programming functions from supervisory networks |
| Disable unused functions | Enabled attack surface | Often a configuration change, not a purchase |
| Enable protocol authentication | Peer trust | Where the protocol and devices support it |
| Enable encrypted variants | Cleartext exposure | Plan for certificate and key management |
| Read-only gateways for historians | Write reach from IT side | Data diode pattern where justified |
| Engineering station hardening | Programming path | Dedicated, patched, no office or mail use |
| Application allowlisting on stations | Tool execution | Limits rogue engineering tools |
| Passive monitoring | Detection | Protocol-aware detection on a mirror port |
| Asset and firmware inventory | Visibility | You cannot defend a device you do not list |
| Vendor remote access control | Third-party path | Time-boxed, approved, logged access only |
| Backup of logic and config | Recovery | Tested restore, offline copy, versioned |
| Physical port control | Board-level buses | Locked cabinets, disabled debug headers |
| Debug interface lock | JTAG, SWD, UART shells | Blow fuses or set lock bits where supported |

Defence guidance for the report:

- Prefer a control the installed device base can actually run.
- Say when a defence needs a firmware upgrade or a shutdown window.
- Pair every network defence with a detection: what log or alert
  shows the blocked attempt.
- Note compensating controls where the protocol itself cannot change:
  segmentation, allowlisting, and monitoring carry the load.
- Recommend removing standing vendor access before adding new tools.
- Recommend testing restores of controller logic; untested backups
  are a hope, not a control.

## Common mistakes

Assessor mistakes:

- Scanning a production controller with default aggressive settings
  and faulting a legacy device.
- Treating reachability as a finding without demonstrating an operation.
- Performing a write test on a point whose purpose was not confirmed
  with the owner.
- Claiming a safety impact that was never demonstrated or agreed.
- Trusting a dissector's label without checking the raw frame.
- Capturing on the wrong side of a gateway and attributing behaviour
  to the wrong device.
- Forgetting that a tool transmits by default when connected to a bus.
- Losing time correlation between capture, test log, and process log.
- Reporting vendor default credentials without checking whether the
  installed device actually still uses them.
- Leaving test accounts, test logic, or a test peer connected after
  the engagement ends.

Analysis mistakes:

- Confusing a checksum with integrity protection against an attacker.
- Calling a protocol encrypted because a tunnel exists somewhere
  else in the architecture.
- Assuming the secure variant is in use because the device supports it.
- Mapping a register by guesswork and building a finding on the guess.
- Ignoring the gateway: restrictions tested on one side only.

Reporting mistakes:

- Severity built on a chained worst case with no demonstrated step.
- No distinction between lab results and plant results.
- Captures referenced but not retained, hashed, or handed over.
- Remediation that the installed firmware cannot implement.
- No retest criterion, so the finding can never be closed cleanly.

## Self-check

Before delivering work from this skill, confirm each line:

- [ ] The authorization record names target, scope, and permission,
      and it was completed before any active step.
- [ ] Safety-related systems were excluded or separately authorised.
- [ ] A process owner was identified and stop conditions were agreed.
- [ ] Passive capture came before any active transmission.
- [ ] Every active action appears in a timestamped test log.
- [ ] Write, control, and programming tests were lab-only, or
      explicitly permitted, owner-present, and reverted.
- [ ] Malformed and replay tests were performed only in the lab.
- [ ] Protocol, function, and address claims match raw captures,
      not only dissector labels.
- [ ] Each finding follows Evidence -> Finding -> Path.
- [ ] Demonstrated, observed, and inferred effects are separated.
- [ ] Lab results and plant results are labelled as such.
- [ ] Captures are hashed, stored under the agreed rules, and
      referenced in the report.
- [ ] Severity follows demonstrated effect and stated preconditions.
- [ ] Remediation is implementable on the installed device base.
- [ ] Retest criteria are observable and agreed with the owner.
- [ ] No test peer, account, logic change, or connection remains
      in place after the engagement.
- [ ] The process was verified back at baseline at the end of testing.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
