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

## Deep dive: Modbus frame anatomy and addressing traps

Modbus is the reference case for the whole skill: a request/response
protocol with a function code, a data model of four tables, and no
authentication in its classic forms. Everything an assessor needs
to prove about it can usually be read off one capture.

### The four data tables

| Table | Access | Typical meaning | Function codes (read) |
|---|---|---|---|
| Coils | Read/write bits | Outputs, run commands | 01 Read Coils |
| Discrete inputs | Read-only bits | Switches, alarms | 02 Read Discrete Inputs |
| Holding registers | Read/write words | Setpoints, configuration | 03 Read Holding Registers |
| Input registers | Read-only words | Measurements | 04 Read Input Registers |

Write functions mirror them: 05 Write Single Coil, 06 Write Single
Register, 15 Write Multiple Coils, 16 Write Multiple Registers.
Diagnostic and identification functions (08 Diagnostics,
17 Report Slave ID on serial, 43/14 Read Device Identification)
are reconnaissance gifts: they name the device without touching
the process.

### Addressing: the off-by-one that ruins findings

Three numbering conventions collide in every Modbus engagement:

| Convention | Example | Wire value |
|---|---|---|
| Protocol address (0-based) | Register 0 | `0x0000` in the frame |
| Data-model reference | Holding register 40001 | Wire `0x0000`, table implied by function |
| Vendor documentation | "Register 40108" | Usually wire 107 — verify, never assume |

A finding that names the wrong register because the tester read
40001 as wire address 40001 is worse than no finding: the owner
checks the wrong point, sees nothing, and discounts the rest of
the report. Always report both forms — wire address and the
owner's documentation reference — and confirm the mapping against
a value the operator can see on the HMI.

### Serial framing and the CRC

Modbus RTU frames are delimited by silent intervals, not by start
or end bytes: address, function, data, then a CRC-16 (Modbus
polynomial, reflected) transmitted low byte first. The CRC proves
the frame survived the wire; it proves nothing about who sent it.
Confusing the two is the single most common analysis error in
this protocol family.

```python
def modbus_crc(data: bytes) -> int:
    """CRC-16/MODBUS: poly 0xA001 (reflected 0x8005), init 0xFFFF."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc

def rtu_frame(address: int, function: int, payload: bytes) -> bytes:
    body = bytes([address, function]) + payload
    crc = modbus_crc(body)
    return body + bytes([crc & 0xFF, crc >> 8])  # low byte first

if __name__ == "__main__":
    # Read holding registers: unit 1, FC03, start 0, quantity 2.
    frame = rtu_frame(0x01, 0x03, bytes([0x00, 0x00, 0x00, 0x02]))
    print(frame.hex(" "))          # 01 03 00 00 00 02 c4 0b
    assert modbus_crc(frame) == 0  # whole frame incl. CRC checks to 0
```

The assertion is the useful part: any captured RTU frame whose
CRC over the full frame does not resolve to zero was either
captured with framing errors or is not Modbus RTU at all. Run it
over a capture before building conclusions on dissector output.

### Modbus/TCP differences that matter

- The MBAP header adds a transaction identifier and length; there
  is no CRC, because TCP provides integrity against line noise —
  still not against an attacker.
- The unit identifier byte often survives as a gateway routing
  hint to serial segments behind the TCP endpoint. One TCP
  listener can therefore front many serial devices; inventory the
  unit ids that answer, in the lab or by passive observation.
- Exception responses set the function code's high bit and return
  an exception code (01 illegal function, 02 illegal data address,
  03 illegal data value, 04 server failure). The distinction
  between 01 and 02 maps the enabled function set and the address
  space separately — valuable, and obtainable with read-shaped
  probes in the lab.
- Modbus/TCP Security (TLS, port 802) exists as a specification.
  Its presence in a datasheet is not its presence on the wire;
  the capture decides.

> [!NOTE]
> A gateway that translates Modbus/TCP to RTU re-originates every
> request. The serial device sees the gateway as its only master,
> so "the PLC only trusts one master" and "anyone who reaches the
> gateway is that master" are the same statement.

## Deep dive: CAN bus trust model

Controller Area Network was designed so that any node can speak
and every node hears everything. Those two properties are the
assessment.

### Frame anatomy

| Field | Classic CAN | Assessment meaning |
|---|---|---|
| Identifier | 11-bit (2.0A) or 29-bit (2.0B) | Names the message, sets priority; not a source address |
| RTR bit | Data vs remote frame | Remote frames request data from whoever owns the id |
| DLC | 0–8 data bytes (classic) | Fixed layouts; length anomalies stand out |
| Data | 0–8 bytes | Usually packed signals, no self-description |
| CRC | 15-bit | Line integrity only, recomputed by any sender |
| ACK slot | Any receiver pulls dominant | Proves someone heard it, not the intended someone |

Because the identifier names the message rather than the sender,
two nodes transmitting the same identifier with different data do
not produce an authentication failure — they produce arbitration
behaviour, error frames, or a receiver that believes whichever
frame won. That is the finding, stated precisely.

### Error states as an attack surface

CAN controllers track transmit and receive error counters and move
through error-active, error-passive, and bus-off states. A node
driven to bus-off stops participating. In a lab this is a clean
availability demonstration; on a live machine it is exactly the
kind of test that stays in the lab. Record the counters' behaviour
from the lab device, and report the mechanism, not a plant demo.

### Reading a candump log mechanically

```python
import re
import sys
from collections import Counter, defaultdict

# candump -l format: (timestamp) iface ID#DATA
LINE = re.compile(r"\(([\d.]+)\)\s+(\S+)\s+([0-9A-Fa-f]+)#([0-9A-Fa-f]*)")

def main(path):
    counts = Counter()
    payloads = defaultdict(set)
    first, last = {}, {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = LINE.search(line)
            if not m:
                continue
            ts, _iface, can_id, data = m.groups()
            ts = float(ts)
            counts[can_id.upper()] += 1
            payloads[can_id.upper()].add(data.upper())
            first.setdefault(can_id.upper(), ts)
            last[can_id.upper()] = ts
    for can_id, n in counts.most_common():
        span = last[can_id] - first[can_id]
        rate = n / span if span > 0 else float("inf")
        print(f"{can_id:>8}  frames={n:<7} distinct_payloads="
              f"{len(payloads[can_id]):<5} rate={rate:8.2f}/s")

if __name__ == "__main__":
    main(sys.argv[1])
```

What the summary tells an assessor:

- **High rate, one payload:** a heartbeat or status frame; replay
  and suppression effects are easy to reason about in the lab.
- **High rate, many payloads:** a measurement stream; signal
  packing can be reverse-engineered by correlating bytes with a
  known physical change the owner performs.
- **Low rate, event-shaped:** commands, mode changes, diagnostics.
  These identifiers are the write surface; treat their payloads
  as the crown jewels of the capture.
- **An identifier that appears once:** commissioning, diagnostics,
  or your own test tool announcing itself. Check the test log
  before attributing it to the machine.

### CANopen and higher layers

CANopen layers object dictionaries, SDO (configuration) and PDO
(process data) traffic, and network management states on top of
raw CAN. The assessment split mirrors Modbus: PDOs are the cyclic
process surface, SDO writes are the configuration surface, and
NMT commands are the control surface. Inventory them separately;
a device that ignores PDO injection in one NMT state may accept
SDO writes in another.

## Deep dive: board-level buses and debug interfaces

Inside the enclosure, the trust model collapses to physical
access. The assessor's job is to state exactly what that access
buys, with the owner's permission, on a sacrificial unit where
possible.

| Interface | Wires | What access gives | Typical lock |
|---|---|---|---|
| UART | TX, RX, GND | Boot log, sometimes a shell or bootloader prompt | Disable console, require login |
| I2C | SDA, SCL | EEPROM, sensors, secure elements on the bus | None at bus level |
| SPI | MOSI, MISO, SCK, CS | Flash contents in transit, peripheral control | None at bus level |
| JTAG | TCK, TMS, TDI, TDO, TRST | Halt CPU, read/write memory, flash | Fuse/lock bits, debug password |
| SWD | SWCLK, SWDIO | Same class as JTAG on Cortex-M | Readout protection levels |
| SDIO / eMMC | Clock, command, data | Storage contents | Encryption with device-bound keys |

Assessment discipline for this layer:

1. Photograph the board before touching it; test points and
   unpopulated headers are evidence.
2. Identify ground first, then measure idle voltages before
   connecting any analyser. A 1.8 V bus and a 5 V tool do not mix.
3. Listen before transmitting. A UART that only prints a boot log
   is an information finding; interrupting a bootloader is an
   active test needing explicit permission.
4. Readout-protection claims are tested on the sacrificial unit,
   never first on the only production spare.
5. Report the physical precondition honestly: "with the cabinet
   open and five minutes alone" is a different severity from
   "from the plant network", and both can be true findings.

> **The principle:** board-level access is not a protocol flaw.
> It becomes a finding when the deployment assumes the enclosure
> is a security boundary and the enclosure does not hold up its
> side of that assumption.

## Deep dive: building and utility protocol notes

### BACnet

BACnet's Who-Is / I-Am discovery is broadcast by design, and
BBMD (BACnet Broadcast Management Device) tables decide where
broadcasts are forwarded. Assessment points:

- Which devices answer Who-Is from the assessor's segment, and
  does the BBMD forward discovery beyond its intended scope?
- Are WriteProperty requests to setpoint objects accepted from a
  new peer, and at what priority array level? A write at a low
  priority that the control logic overrides is a weaker finding
  than one that sticks; record which.
- DeviceCommunicationControl and ReinitializeDevice services are
  control-class functions; their acceptance from an unauthenticated
  peer in the lab is the headline, not a plant demonstration.
- BACnet/SC (secure connect, WebSocket + TLS) is the modern
  answer; check whether the installed base speaks it or only the
  brochure does.

### KNX

Classic KNX telegrams are cleartext on a shared medium; KNX Secure
adds authentication and encryption at the application layer.
Programming mode — a physical button on many devices — is the
enrolment gate. The finding pattern is a bus that accepts group
address telegrams from any coupled interface, which is the design;
severity comes from what the group addresses control and who can
reach an interface.

### OPC UA

OPC UA is the counterexample that proves configuration is the
battlefield: the protocol has certificates, security policies
(None, Sign, SignAndEncrypt), and user tokens — and deployments
routinely enable the None policy with anonymous tokens for
commissioning and never turn them off.

| Check | Weak state | Strong state |
|---|---|---|
| Security policy | None offered | SignAndEncrypt only |
| User token | Anonymous accepted | Certificate or issued token |
| Application certificates | Auto-accepted trust list | Managed trust list, revocation checked |
| Discovery | LDS answers anyone | Discovery restricted to known clients |
| Session limits | Unbounded | Bounded, timed out, audited |

Enumerate endpoints and their offered policies from the discovery
response; that list, captured, is the evidence. Do not need to
open a session to prove a None endpoint exists.

### MQTT in embedded roles

The broker is the security boundary: authentication, topic ACLs,
and TLS terminate there. Assessment points are anonymous connect,
wildcard subscription (`#`) acceptance, retained-message contents,
and whether device credentials are unique per device or shared
across a fleet. A shared fleet credential found in one device's
firmware is a fleet finding; say so, with the extraction evidence
from the sacrificial unit.

## Deep dive: serial links, timing, and shared media

Legacy serial protocols (RS-232 point-to-point, RS-485 multidrop,
PROFIBUS, HART on 4–20 mA loops) share three properties the
assessor must handle explicitly:

1. **No peer identity.** On an RS-485 bus, any transmitter is a
   master if it speaks first and correctly. Address bytes select
   the intended listener; they do not authenticate the speaker.
2. **Timing is framing.** RTU-style silent intervals, inter-frame
   gaps, and response timeouts are part of the protocol. A test
   tool with wrong timing produces garbage that looks like device
   misbehaviour. Record baud, parity, stop bits, and measured
   gaps with every capture.
3. **Electrical reality.** Termination, biasing, grounding, and
   cable length decide whether a capture is even valid. A
   capture full of CRC errors may be an unterminated bus, not a
   finding. Fix the test setup before blaming the device.

HART deserves one specific note: the protocol supports a primary
and a secondary master, and handheld communicators connect as the
secondary. Instrument configuration reachable from a secondary
master connection point is a designed feature with security
consequences; inventory where those connection points physically
are.

### Capture validity checklist

- [ ] Baud, parity, stop bits recorded and matched to the device.
- [ ] Analyser in passive/listen-only mode, confirmed before
      connecting, not assumed from the menu label.
- [ ] CRC or checksum validation run over the capture; error rate
      stated in the notes.
- [ ] Clock source and timezone recorded; capture start aligned
      with the test log.
- [ ] Known traffic decoded correctly (a value the operator can
      confirm) before unknown traffic is interpreted.

## Deep dive: gateway failure modes

Gateways concentrate trust, so their failure behaviour is part of
the assessment, tested in the lab or by configuration review:

| Failure | Question | Bad answer |
|---|---|---|
| Power loss | Do outputs freeze, zero, or hold last? | Frozen at a running state |
| Upstream loss | Does the field side keep last commands? | Indefinitely |
| Malformed input | Drop, pass through, or fault? | Pass through untranslated |
| Table overflow | New devices/points rejected or evicting? | Silent eviction of safety points |
| Management access | Same interface as data path? | Yes, with default credentials |
| Firmware update | Signed? Rollback possible? | Unsigned, no rollback |
| Time sync loss | Timestamps degrade how? | Events misordered silently |

Pair each answer with its evidence class: observed in lab,
read from configuration, or vendor-documented. A gateway that
fails open on the management plane while failing closed on the
data plane is a common and reportable split.

## Sources & references

Primary specifications, standards, and project documentation
behind this skill. Consult the revision in force for the device
under test; embedded estates run old revisions for decades.

- Modbus Organization, *MODBUS Application Protocol Specification
  V1.1b3* — function codes, data model, exception responses.
  https://www.modbus.org/file/secure/modbusprotocolspecification.pdf
- Modbus Organization, *MODBUS Messaging on TCP/IP Implementation
  Guide V1.0b* — MBAP header and transaction model.
  https://www.modbus.org/file/secure/messagingimplementationguide.pdf
- Modbus Organization, *MODBUS/TCP Security Protocol
  Specification* — the TLS variant whose deployment must be
  verified, not assumed.
  https://www.modbus.org/file/secure/modbussecurityprotocol.pdf
- NIST, *SP 800-82 Rev. 3: Guide to Operational Technology (OT)
  Security* — segmentation, conduits, and OT risk framing.
  https://csrc.nist.gov/pubs/sp/800/82/r3/final
- MITRE, *ATT&CK for ICS: Techniques* — tactic and technique
  names for mapping demonstrated protocol abuse.
  https://attack.mitre.org/techniques/ics/
- Wireshark project, *Display Filter Reference: Modbus* — field
  names for capture analysis and evidence excerpts.
  https://www.wireshark.org/docs/dfref/m/modbus.html
- OASIS, *MQTT Version 5.0* (OASIS Standard) — publish/subscribe
  model, security chapter, topic and wildcard semantics.
  https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.pdf
- OPC Foundation, *OPC Unified Architecture Part 2: Security
  Model* — security profiles and policy concepts.
  https://reference.opcfoundation.org/specs/OPC-10000-2/4.7
- OPC Foundation, *OPC Unified Architecture Part 6: Mappings* —
  SecureChannel handshake and the None/Sign/SignAndEncrypt modes.
  https://reference.opcfoundation.org/specs/OPC-10000-6/6.1
- Linux kernel documentation, *SocketCAN* — the `candump` log
  format and CAN interface model used in lab analysis.
  https://www.kernel.org/doc/html/latest/networking/can.html
- CISA, *Industrial Control Systems Advisories* — vendor and
  protocol advisories for the installed base under test.
  https://www.cisa.gov/news-events/ics-advisories


## Worked walkthrough

End-to-end assessment of a tester-owned Modbus/TCP simulator on
loopback: passive observation of the frame shape, an unauthenticated
read, one controlled write to a lab register, read-back, and
reversal. No plant, no process, nothing to endanger.

> [!CAUTION]
> **Authorization gate.** The target is a simulator you start
> yourself. The same steps against a real controller require the
> written record, process owner, and window from Authorization &
> scope — and the write step stays in the lab unless that record
> explicitly says otherwise.

### Step 1 — Start the lab device

Save as `lab_modbus.py`. It implements just enough Modbus/TCP:
FC03 read holding registers, FC06 write single register, and an
exception response for anything else. Register 0 holds a marker
value; register 1 is the agreed writable point.

```python
import socket
import struct
import threading

REGISTERS = [0x4C41, 0x0000, 0x0007, 0x0000]  # 0x4C41 = "LA" marker

def handle(conn):
    with conn:
        while True:
            header = conn.recv(7)
            if len(header) < 7:
                return
            tid, _proto, length, unit = struct.unpack(">HHHB", header)
            pdu = conn.recv(length - 1)
            if not pdu:
                return
            function = pdu[0]
            if function == 0x03:  # read holding registers
                start, qty = struct.unpack(">HH", pdu[1:5])
                values = REGISTERS[start:start + qty]
                body = bytes([0x03, 2 * len(values)]) + b"".join(
                    struct.pack(">H", v) for v in values)
            elif function == 0x06:  # write single register
                addr, value = struct.unpack(">HH", pdu[1:5])
                REGISTERS[addr] = value
                body = pdu[:5]  # echo, per specification
            else:  # exception: illegal function
                body = bytes([function | 0x80, 0x01])
            resp = struct.pack(">HHHB", tid, 0, len(body) + 1, unit) + body
            conn.sendall(resp)

if __name__ == "__main__":
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 1502))
    srv.listen(5)
    print("lab modbus on 127.0.0.1:1502")
    while True:
        conn, _ = srv.accept()
        threading.Thread(target=handle, args=(conn,), daemon=True).start()
```

```bash
python3 lab_modbus.py &
sleep 1
```

### Step 2 — Unauthenticated read, controlled write, reversal

Save as `assess_modbus.py`. Note what is absent: no credential,
no session, no token anywhere in the exchange.

```python
import socket
import struct

def transact(sock, tid, pdu):
    frame = struct.pack(">HHHB", tid, 0, len(pdu) + 1, 1) + pdu
    sock.sendall(frame)
    header = sock.recv(7)
    _tid, _proto, length, _unit = struct.unpack(">HHHB", header)
    return sock.recv(length - 1)

with socket.create_connection(("127.0.0.1", 1502), timeout=5) as sock:
    # FC03: read 4 holding registers from wire address 0.
    resp = transact(sock, 1, bytes([0x03]) + struct.pack(">HH", 0, 4))
    values = struct.unpack(">4H", resp[2:10])
    print("registers before:", [hex(v) for v in values])
    assert values[0] == 0x4C41, "marker register not as expected"

    # FC06: write the agreed lab point (register 1) to 0xBEEF.
    resp = transact(sock, 2, bytes([0x06]) + struct.pack(">HH", 1, 0xBEEF))
    print("write echo:", resp.hex(" "))

    # Read back to prove the write landed, then revert it.
    resp = transact(sock, 3, bytes([0x03]) + struct.pack(">HH", 0, 4))
    values = struct.unpack(">4H", resp[2:10])
    print("registers after write:", [hex(v) for v in values])
    assert values[1] == 0xBEEF
    transact(sock, 4, bytes([0x06]) + struct.pack(">HH", 1, 0x0000))
    print("reverted register 1 to 0x0000")

    # Function inventory: an unimplemented function must exception.
    resp = transact(sock, 5, bytes([0x11]) + b"\x00\x00")
    print("FC17 response (expect 91 01):", resp.hex(" "))
```

```bash
python3 assess_modbus.py
kill %1
```

### Step 3 — Write it up

| Stage | Content |
|---|---|
| Evidence | Frame log above; marker `0x4C41`; write echo; read-back |
| Finding | Unauthenticated peer can read and write holding registers |
| Path | Reach TCP/1502 → speak FC03/FC06 → setpoint-class register changed and reverted |

What was *not* demonstrated, and must be said: any effect on a
physical process, any other unit id behind a gateway, and any
function beyond FC03/FC06/FC17. Severity in a real engagement
comes from what register 1 controls, which only the process owner
can state. Retest criterion: the same script, run after
segmentation or a protocol-aware gateway is in place, cannot
complete the FC06 write from the assessor's segment.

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

<!-- usage:start -->


## Paket skrip — cara pakai

embedded-protocols - MQTT and CoAP handshakes from scratch.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/embedded_protocols.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py embedded-protocols --help
```

Sinopsis: `usage: embedded_protocols [-h] --host HOST [--port PORT] [--mqtt] [--coap] [--user USER] [--password PASSWORD] [--path PATH] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py embedded-protocols --host 10.0.0.5
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py embedded-protocols --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--host HOST` | — |
| `--port PORT` | — |
| `--mqtt` | — |
| `--coap` | — |
| `--user USER` | — |
| `--password PASSWORD` | — |
| `--path PATH` | — |
| `--timeout TIMEOUT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
