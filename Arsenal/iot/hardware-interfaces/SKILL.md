---
name: hardware-interfaces
description: Identify and use UART, JTAG, and SWD debug interfaces for read-only extraction and safe handoff during authorized testing of owned embedded hardware devices.
---
# Hardware Debug Interfaces
Find, characterize, and use exposed debug interfaces on owned hardware without damaging the device, defaulting to read-only work.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
Most embedded devices carry interfaces that were essential during development and manufacturing:
a serial console for boot logs and diagnostics, a debug port for programming and halt-mode
debugging, and test points for factory checks. When those interfaces survive into the shipped
product, anyone with physical access and the right knowledge can observe the boot process,
interrupt it, read memory, or extract the firmware without using any network attack at all.

This skill covers three interface families in depth. UART provides an asynchronous serial
console, usually carrying bootloader output, kernel logs, and sometimes an interactive shell.
JTAG provides a multi-pin test and debug chain used to identify chips, halt cores, and read
memory. SWD is the two-wire debug interface for ARM Cortex-M devices, offering similar debug
power with fewer pins. Supporting skills include safe power and grounding practice, logic level
identification, pin discovery with a multimeter and logic analyser, and disciplined read-only
flash extraction.

Four ideas govern the whole method:

- Read-only first, and read-only by default. Observation answers
  most assessment questions. Writing, unlocking, and modifying are
  separate decisions that need separate justification.
- Identify before connecting. Guessing at power pins or logic
  levels can destroy the device under test and the test equipment.
  Every connection follows measurement, never the other way round.
- The device is evidence. Board condition, markings, and interface
  behaviour are recorded before anything is changed, and the board
  is returned to its original state wherever the scope allows.
- Extraction is a handoff, not an analysis. This skill ends with a
  hash-verified image and clean notes delivered to firmware
  analysis. What the image contains is a different question.

The work suits owned routers, cameras, access points, smart-home
devices, development boards, and industrial controllers whose
enclosure may be opened under the engagement authorization. It
assumes bench basics: ESD-safe handling, soldering or spring-probe
work without bridging pads, and recognising when a device is
mains-powered and out of bench scope until properly isolated.

## When to use
Use this skill when any of the following is true:

- You have an owned or explicitly authorized device and need to
  know whether a serial console or debug port is exposed and live.
- Firmware is unavailable from the vendor and the authorized route
  to an image is reading it from the device itself.
- A device boots abnormally and its console output is the fastest
  honest source of what stage it reaches and where it fails.
- You need to determine whether debug protections are in place
  before a product is deployed, sold, or accepted into an estate.
- A firmware assessment needs ground truth from the hardware:
  boot arguments, partition layout, or a dump that matches the
  exact unit under test rather than a published package.
- You are preparing a clean handoff (pinout, levels, boot log,
  image) so firmware analysis need not repeat bench work.

Do not use this skill when:

- The device belongs to someone else, is deployed in someone else's
  premises, or the permission covers software only and not opening
  or probing the hardware.
- The device is mains-powered internally with exposed hazardous
  voltages and no qualified isolation arrangement is in place.
- The goal is to bypass a protection on a device in order to obtain
  service, content, or another person's data.
- The device holds another person's data and the engagement does
  not explicitly cover handling that data if extraction succeeds.
- The unit is the only one available and the procedure carries a
  realistic chance of bricking it, unless that risk is recorded
  and accepted in the authorization before work starts.

Readiness test: you can name the device, its owner, the permission
covering physical access, the power source, and where extracted
data will be stored. If any is missing, authorization comes first.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record the target, the scope, and the permission in writing BEFORE any active step. Opening a case, probing pads, connecting power, and attaching a debugger are all active steps. Photographing the exterior and reading public documentation are the only activities that may precede the record.

Authorization record, completed before Phase 1:

| Field | What to record |
|---|---|
| Device | Make, model, hardware revision, serial of the unit |
| Owner | Who owns the device and any data stored on it |
| Permission | Who granted physical testing, when, in what form |
| Opening | Whether opening the enclosure is permitted |
| Power | Approved power source and voltage for bench work |
| Scope in | Named interfaces, observation, read-only extraction |
| Scope out | Writing, unlocking, modification, radio, network |
| Damage risk | Accepted risks, including possible loss of the unit |
| Data rules | Handling if user data appears in a dump or console |
| Stop conditions | Heat, smell, unexpected voltage, live mains signs |
| Disposition | How the device is restored or disposed of at the end |

Scope rules that apply to every engagement under this skill:

1. Owned or explicitly authorized hardware only. Physical access
   is not authorization; a device you can touch is not a device
   you may open.
2. Read-only is the default grant. Any write, erase, unlock, fuse
   change, or firmware modification requires its own explicit
   line in the record, added before the action, not after.
3. Stop on electrical surprise. Voltages that do not match the
   expected logic family, unexpected mains presence, heat, or
   smell end the session until the cause is understood.
4. Treat extracted data as the owner's data. A dump may contain
   credentials, keys, and personal information; store it under
   the case data rules and hand it over only as agreed.
5. One unit, one record. Findings about debug access apply to the
   tested unit and revision; do not generalize to a product line
   without noting that the sample size is one.
6. No bypass for service theft. Defeating a lock to obtain a paid
   service or another party's content is outside this skill even
   when the technique is identical.
7. Restore what you can. Remove added headers or wires if the
   scope requires an unmodified return, photograph the final
   state, and record any permanent change honestly.

If the extracted image will feed firmware analysis, note that
handoff in the record: who receives the image, its hash, and the
agreed retention period for bench copies.

## Workflow
```mermaid
flowchart TD
    A["1 · Intake and safety setup"] --> B["2 · External and board survey"] --> C["3 · Electrical identification"] --> D["4 · UART discovery and console observation"] --> E["5 · Console interaction assessment"] --> F["6 · JTAG and SWD discovery"] --> G["7 · Read-only extraction"] --> H["8 · Verification and restoration"] --> I["9 · Handoff"]
```

The workflow moves from outside inward, and from passive observation toward active connection, in numbered phases. Do not skip identification phases to save time; they are where devices are saved from damage.

### Phase 0 - Intake and safety setup
1. Complete the authorization record and confirm stop conditions.
2. Set up an ESD-safe bench: mat, wrist strap, no loose mains
   leads near the work area.
3. Photograph the device exterior, labels, ports, and screws.
4. Record the device's as-received behaviour: does it power on,
   what do its indicators do, does it work normally?
Exit check: the record exists and the as-received state is known.

### Phase 1 - External and board survey
1. Open the enclosure only as the record permits; note hidden
   clips, warranty seals, and connector positions as you go.
2. Photograph both sides of the board at readable resolution.
3. Identify the main SoC, flash chip, RAM, and any unpopulated
   headers or obvious test point clusters.
4. Read chip markings and record package types; the flash package
   decides whether in-circuit reading is even plausible.
5. Look for silkscreen labels near pads: TX, RX, GND, DBG, JTAG
   signal names, or numbered test points are common gifts.
Exit check: a board map exists with candidate interface locations
marked and chip identities recorded.

### Phase 2 - Electrical identification
1. With the device unpowered, use continuity mode to find ground:
   pads tied to the ground plane, shielding, and known ground pins.
2. Identify likely power pads and confirm them against regulator
   outputs and chip supply pins in documentation.
3. Power the board from its approved source and measure candidate
   pads with a multimeter: idle-high lines near a consistent
   voltage are candidate transmit or debug signals.
4. Determine the logic family from measurements: common values are
   1.8 V, 2.5 V, 3.3 V, and occasionally 5 V tolerant signalling.
5. Never connect a tool whose voltage exceeds the measured family;
   use a level shifter when the tool and target disagree.
Exit check: ground is certain, logic level is measured, and no
unidentified pad has been connected to anything.

### Phase 3 - UART discovery and console observation
1. Form a hypothesis for GND, TX, RX, and VCC from Phases 1 and 2.
   VCC is not connected to a serial adapter; the device powers itself.
2. Attach ground first, then adapter receive to the candidate device
   transmit pad. Leave device receive unconnected at first: listening
   needs only two wires.
3. Power the device and capture across common baud rates, starting
   with 115200, then 57600, 9600, and vendor-typical rates.
4. If output is garbled, vary one parameter at a time: baud rate,
   then data format, then the TX candidate. Log each attempt.
5. Save the complete boot log from a clean power cycle once the
   settings are known.
Exit check: a readable, complete boot log is saved with the exact adapter settings that produced it.

### Phase 4 - Console interaction assessment
1. Note whether the bootloader offers an interrupt window: a key
   press prompt, a countdown, or a recovery combination.
2. If interaction is in scope, interrupt boot once and inventory
   the bootloader commands offered without changing any setting.
3. Record whether a Linux console or shell appears, what privilege
   it carries, and whether it asks for authentication.
4. Change nothing persistent in this phase. If a command would
   write state, list it as available but do not run it.
5. Reboot cleanly and confirm the device returns to normal.
Exit check: console access level is stated precisely: none, log only, bootloader menu, authenticated shell, or unauthenticated shell.

### Phase 5 - JTAG and SWD discovery
1. Identify candidate debug pads from silkscreen, standard header
   footprints, or continuity to the SoC debug pins.
2. For JTAG, map TDI, TDO, TMS, TCK, and ground; for SWD, map
   SWDIO, SWCLK, and ground. Optional reset and trace pins are
   recorded when present but are not required for a first attach.
3. Connect the debugger with the target powered as its design
   expects, matching voltage reference from the target itself.
4. Enumerate first: read the JTAG chain IDCODEs or the SWD debug
   port identification before attempting to halt any core.
Exit check: debug port state is classified from observed responses, not from absence of a response alone.

### Phase 6 - Read-only extraction
1. Choose the least invasive route that can work: console-based
   dump if a shell is authorized, debug-port memory read next,
   in-circuit flash reading after that, chip-off last.
2. For any flash read, identify the chip exactly and confirm the
   programmer supports it at the measured voltage.
3. Read twice. Hash both reads. Only two identical hashes make a
   trusted image; a mismatch means the read is unstable.
4. Record the exact procedure: tool, settings, voltage, wiring,
   and any pins lifted or clips used.
5. Store the image under the case data rules and log its hash in
   the evidence record at the moment of creation.
Exit check: a hash-verified image exists, or the blocker is characterized precisely enough for a scope decision.

### Phase 7 - Verification and restoration
1. Power the device and confirm normal operation matches the
   as-received behaviour from Phase 0.
2. Remove temporary wiring or document why it remains.
3. Photograph the final board state and close the enclosure if
   the scope requires it.
Exit check: the device state is documented and any permanent
change is disclosed in the report, not discovered later.

### Phase 8 - Handoff
1. Assemble the handoff pack: pinout, levels, boot log, debug
   state, image plus hash, and the extraction procedure.
2. State limitations plainly: pins not found, interfaces not
   tested, protection states not fully characterized.
3. Deliver the pack to the firmware analysis step or the client
   as the record specifies, and note bench-copy retention.
Exit check: another tester could repeat the extraction from the
handoff alone, without asking the bench tester anything.

## Techniques
The tables below are the working core. Measure first, then match the observation to a row, then act as the row directs.

### Pin discovery observations

| Observation | Likely meaning | Next step |
|---|---|---|
| Four pads in a row near SoC, one grounded | Classic UART header candidate | Measure idle voltages, listen on power-up |
| Silkscreen TX / RX / GND | Vendor-labelled console | Verify levels anyway; labels can lie by revision |
| Row of 6 to 20 small pads or vias | JTAG or proprietary debug cluster | Continuity to SoC, then chain enumeration |
| Two signal pads plus ground near Cortex-M | SWD candidate | Attach with voltage reference, read DP IDR |
| Idle line high at 3.3 V, bursts on boot | Active UART transmit | Capture at candidate baud rates |
| All pads at ground or supply, no activity | Test points for power or RF, not debug | Move on; record as ruled out |
| Pads present but no signals at all | Depopulated or fused interface | Check the debug phases before concluding |
| Unlabelled pads under a shield can | Interface hidden for RF reasons | Higher risk area; reassess scope before probing |

### Logic level guide

| Measured idle voltage | Logic family | Tooling implication |
|---|---|---|
| About 1.8 V | 1.8 V logic | Adapter must support 1.8 V or use a shifter |
| About 2.5 V | 2.5 V logic | Less common; verify tool support explicitly |
| About 3.3 V | 3.3 V logic | The common case for UART adapters and debuggers |
| About 5 V | 5 V signalling | Do not connect 3.3 V-only tools directly |
| Fluctuating or intermediate | Driven bus, wrong pad, or damage | Stop; re-identify before connecting anything |
| 0 V on a supposed TX | Device off, wrong pad, or held in reset | Confirm power and reset state first |

### UART baud and format triage

| Symptom | Likely cause | Correction |
|---|---|---|
| Clean text at expected rate | Correct settings | Save the log and settings |
| Readable words with stray bad characters | Slight rate mismatch or noise | Try nearest standard rates; shorten leads |
| Total garbage from first byte | Wrong rate, wrong TX, or inverted logic | Systematic rate sweep; verify pad choice |
| Clean bootloader, garbage later | Rate changes after handoff to kernel | Capture per-stage; check boot arguments |
| Text only after pressing a key | Console waits for input or autobaud | Send a carriage return and observe |
| Nothing on any setting | Wrong ground, dead interface, or TX elsewhere | Revisit Phase 2 identification |

### Boot log reading

| Log element | What it gives the assessment |
|---|---|
| Bootloader name and version | Update and interrupt behaviour to expect |
| Memory size and flash layout | Partition map for targeted extraction |
| Kernel command line | Console settings, root device, debug flags |
| Filesystem mount lines | Filesystem types and read-write state |
| Network initialisation | Interfaces and services that will appear |
| Error and fallback messages | Recovery modes that may expose interfaces |
| Login prompt or shell banner | The console access level to record |

### JTAG chain interpretation

| Result | Interpretation | Action |
|---|---|---|
| Valid IDCODE matching the SoC | Chain alive, debug present | Proceed to core state checks |
| Multiple IDCODEs | Several devices share the chain | Map each position before addressing cores |
| All ones on TDO | Chain open, wrong pins, or no power | Re-verify wiring, voltage, and pin mapping |
| All zeros on TDO | Short, held reset, or fused chain | Stop and re-identify; do not force |
| IDCODE present, halt fails | Debug held by protection or lifecycle | Record protection state; do not escalate silently |
| Intermittent responses | Signal integrity or speed too high | Lower clock, shorten wiring, retry once cleanly |

### SWD attach interpretation

| Result | Interpretation | Action |
|---|---|---|
| DP IDR reads correctly | SWD port alive | Enumerate access ports and memory map |
| No response on either wire | Wrong pads, no power, or port absent | Revisit identification phase |
| Connects, memory reads fault | Protection level active | Record level; extraction route changes |
| Connects under reset only | Reset behaviour gates debug | Note the technique and its scope line |
| Unstable attach | Voltage reference or ground issue | Fix reference wiring before interpreting |

### Protection states and honest labels

| Label | Meaning | What remains possible |
|---|---|---|
| Open | Console or debug responds without auth | Read-only work as scoped |
| Authenticated | Interface asks for credentials | Test only credentials in scope |
| Locked | Documented lock responds correctly | Record; bypass needs its own authorization |
| Fused off | Hardware lifecycle disables debug | Console and external flash routes may remain |
| Unknown | Behaviour does not match any known state | Report as unknown with observations attached |

### Extraction route selection

| Route | Invasiveness | When to choose it |
|---|---|---|
| Console dump via shell | Lowest | An authorized shell exists and storage is readable |
| Bootloader memory commands | Low | Bootloader offers read or transfer commands |
| Debug port memory read | Medium | JTAG or SWD is open and flash is memory-mapped |
| In-circuit flash read | Medium-high | Chip is supported and bus contention is managed |
| Chip-off read | Highest | All else failed and the record accepts the risk |
| No extraction | None | Risk or protection blocks every route; report that |

### In-circuit reading hazards

| Hazard | Effect | Mitigation |
|---|---|---|
| SoC drives the same bus | Corrupted or conflicting reads | Hold SoC in reset or power only the flash if designed for it |
| Other components back-powered | Unstable voltage, partial reads | Isolate supply, verify voltage at the chip during read |
| Clip contact poor | Intermittent data, hash mismatch | Clean pads, reseat, require two identical hashes |
| Wrong chip selection | Nonsense data that looks structured | Confirm ID from the programmer before reading |
| Voltage too high | Chip damage | Measure and set programmer voltage explicitly |

## Tooling
> [!TIP]
> Tooling is described by role and concept. Use current tools from their own project sources, prove each on a known board before trusting it on case hardware, and record versions and settings in the evidence log. No local installation layout is assumed.

### Terminal and bench environment
- A POSIX terminal drives the serial sessions, debugger consoles,
  hashing, and logging; keep a timestamped session log so every
  command and response can be replayed.
- A serial terminal program with logging and configurable baud,
  parity, and flow control is the console workhorse; hardware flow
  control stays off unless documentation says otherwise.
- The bench itself is tooling: ESD mat and strap, current-limited
  supply, light, magnification, and a camera. Most bench failures
  are mechanical or electrical, not conceptual.

### Core tool roles

| Role | Representative tools | Notes |
|---|---|---|
| Measurement | Multimeter, oscilloscope | Continuity, voltage, and signal presence |
| Signal analysis | Logic analyser | Decodes UART and debug clocks non-invasively |
| Serial connection | USB-to-UART adapter, level shifter | Must match measured logic level |
| Debug connection | JTAG and SWD probes, OpenOCD-class software | Voltage reference taken from the target |
| Multi-protocol bench tools | Bus analyser class devices | Useful for exploration; verify levels first |
| Flash reading | flashrom with a supported programmer | Read-first concepts detailed below |
| Image checking | binwalk and signature scanners | Sanity-check a dump before handoff |
| Emulation follow-up | QEMU and Firmadyne-class frameworks | Where the handoff image gets exercised |
| Documentation | Camera, board diagram notes | Pinout evidence is part of the deliverable |

### Notes on key tools
- The multimeter is used before every other tool. Continuity finds
  ground, voltage mode finds the logic family, and both together
  prevent the classic destroyed-board mistake of powering a signal
  pad.
- A logic analyser is the safest discovery tool: it only listens.
  Watching a boot with probes on candidate pads identifies transmit
  lines and baud rates without transmitting anything at all.
- USB-to-UART adapters differ in supported voltages and in whether
  their pin labels describe the adapter or the target. Confirm
  whether a pin marked TX is the adapter's output before wiring;
  connect adapter receive to device transmit for listening.
- OpenOCD-class debug software speaks to JTAG and SWD probes and
  reports identification registers in a comparable way across
  targets. Its enumeration output, saved verbatim, is the evidence
  for the debug state classification.
- flashrom is the software front end for reading flash through a
  CH341A-class or dedicated SPI programmer. Identify the chip first,
  set voltage explicitly, expect in-circuit contention, and trust
  only two identical reads confirmed by equal hashes.
- binwalk on a fresh dump is a sanity check, not an analysis: if it
  finds expected filesystem signatures at plausible offsets, the dump
  is probably whole. QEMU and Firmadyne-class emulation belong to
  the receiving firmware work; naming them in the handoff tells the
  analyst what the image is expected to support.

## Evidence & reporting
Bench work is easy to do and hard to prove afterwards. Evidence discipline makes the result repeatable, using the same chain as all firmware work: Evidence -> Finding -> Path.

### The chain

| Link | Contents |
|---|---|
| Evidence | Board photos, pinout diagrams, measured levels, boot logs, debugger output, hash-verified images |
| Finding | A specific interface state: exposed, open, locked, or absent, with its access level |
| Path | Ordered steps from physical access to the observed access, reproducible by a reader |

### Evidence handling rules
1. Photograph before and after: exterior, board, wiring in place.
2. Record measured values, not impressions: voltages, baud rates,
   adapter and debugger settings, clock speeds used.
3. Save raw logs verbatim: the full boot log and enumeration
   output, not a summary typed from memory.
4. Hash every extracted image at creation and after any transfer;
   two-read equality is part of the evidence, so log both hashes.
5. Label every pinout with orientation: which board edge, which
   component is pin one, and how the photo maps to the diagram.
6. Note negative results with the same care: pads ruled out, rates
   tried, protections observed. A ruled-out interface is a result.
7. Keep user data findings minimal in the report: state the class
   of data exposed, not its contents, unless the scope says more.

### Finding format
Each finding is written with these fields:

| Field | Content |
|---|---|
| Title | Interface and state, for example UART console open |
| Affected | Model, hardware revision, board revision, unit sample size |
| Preconditions | Physical access, opening required, tools required |
| Path | Numbered steps from access to the observed capability |
| Evidence | Photos, logs, measurements, and image hashes |
| Impact | What this access gives: observation, shell, memory, image |
| Severity rationale | Skill, tooling, and detectability reasoning |
| Remediation | The specific design or configuration fix |
| Status | Confirmed, probable, or informational, with the basis |

### Reporting order
Lead with the handoff summary: interfaces, their state, and
whether an image was obtained. Follow with findings ordered by
impact, the pinout and procedure appendix, and limitations. The
Phase 8 handoff pack accompanies the report.

## Defence notes
Defence notes tell a maker or owner how to close the exposure
without closing the serviceability the business actually needs.

| Exposure | Durable fix |
|---|---|
| Unauthenticated root shell on UART | Require auth, ship console log-only, or disable in production |
| Bootloader interrupt open | Password the bootloader or remove the interrupt window |
| Debug port fully open | Set the lifecycle or readout protection appropriate to the product |
| Per-product keys readable via debug | Store secrets in protected elements or encrypted regions |
| Test points labelled and live | Remove labels and depopulate or fence production interfaces |
| In-circuit flash fully readable | Enable flash readout protection where the threat model needs it |
| Console logs leak secrets | Scrub credentials and keys from boot and diagnostic output |
| Recovery mode exposes a shell | Authenticate recovery like any other privileged interface |

Design guidance that balances security and repairability: decide the debug policy per product
stage. Development units stay open; production units ship with the chosen protection enabled and
the setting verified on the production line, not assumed from the build configuration. Provide
an authorized service path, such as signed challenge-response unlock for repair, so that closing
the port does not make legitimate repair impossible. Publish the policy: owners and assessors
should be able to learn what state the interface is supposed to be in.

Owner-side mitigations are limited because physical access is the
precondition: keep devices in controlled spaces, treat an opened
or returned unit as suspect, and choose products whose debug
policy is documented and verifiable for high-value deployments.

## Common mistakes
- Connecting a serial adapter before identifying ground and level,
  and powering a signal pad or back-powering the board.
- Connecting the adapter VCC pin to a self-powered device.
- Swapping transmit and receive repeatedly at random instead of
  listening first with only ground and one data wire.
- Concluding an interface is absent after one baud rate, one pad
  guess, or one unpowered probe session.
- Declaring a debug port fused after a wiring error produced the
  same silence a fuse would.
- Trusting a single flash read; unstable reads look plausible and
  fail only when the image is exercised later.
- Reading a flash chip in-circuit while the SoC fights the bus,
  then blaming the programmer for the corruption.
- Writing to the device to "test if writing works" under a
  read-only scope.
- Recording a pinout without orientation, making it unusable and
  potentially dangerous to the next tester.
- Reporting a product line as exposed from a single early-revision
  unit without stating the sample limits.
- Leaving temporary wiring, solder blobs, or lifted pins undocumented on return.
- Publishing boot logs or dumps containing unique credentials,
  keys, or personal data as part of a write-up.

## Self-check
Before closing the engagement, confirm each item honestly:

- [ ] Authorization record completed before opening or probing.
- [ ] As-received device behaviour recorded and rechecked at end.
- [ ] Ground and logic level measured before any connection.
- [ ] Listening preceded transmitting on every serial session.
- [ ] Boot log saved complete, with the settings that produced it.
- [ ] Debug state classified from observed responses, not silence.
- [ ] Read-only scope held; any write separately authorized first.
- [ ] Flash image trusted only after two identical hashes.
- [ ] Pinout documented with orientation and a matching photo.
- [ ] Every finding follows Evidence -> Finding -> Path.
- [ ] Handoff pack complete enough to repeat the extraction.
- [ ] Limitations and untested interfaces stated plainly.
- [ ] Device restored or every permanent change disclosed.
- [ ] Extracted data stored and shared only as the record allows.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
