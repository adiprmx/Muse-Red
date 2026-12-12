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

## Deep dive: electrical identification done properly

> [!WARNING]
> A pad that measures 3.3 V is not automatically a 3.3 V logic output.
> It may be a supply rail, a pulled-up open-drain line, an analogue
> node, or a signal from a different power domain. Voltage is one
> observation; source impedance, behaviour over boot, and continuity
> to a known chip pin turn it into an identification.

### What each instrument can and cannot prove

| Instrument | Proves well | Does not prove | Bench caution |
|---|---|---|---|
| Multimeter, continuity | Same copper net; ground plane membership | That a net is safe to drive | Continuity beep thresholds vary; read ohms, not only the beep |
| Multimeter, DC volts | Idle level, supply rails, brown-out sag | Baud rate, protocol, direction | A fast toggling line averages to a misleading mid voltage |
| Oscilloscope | Waveform shape, rise time, glitches, reset timing | Decoded meaning without protocol setup | Ground lead inductance invents ringing; use a short ground spring |
| Logic analyser | Decoded UART/JTAG/SWD timing, idle state, burst pattern | Analogue level safety | Threshold must match the measured logic family first |
| Current-limited supply | Boot current profile, short-circuit protection | Normal behaviour under the real adapter | A limit set too low causes reset loops that mimic faults |
| Thermal camera / finger-safe probe | Hot regulator, shorted component | Why it is hot | Stop and diagnose; do not keep powering a heating board |

### Ground is a measurement, not a colour

Black wires, shield cans, mounting holes, and large copper pours are
usually ground, but "usually" is how boards die. Confirm at least two
independent ground references agree: for example the power connector
negative, a USB shield, and the ground pin of a known chip from its
datasheet. Measure resistance between candidate grounds with power
off; a few ohms through a ferrite or a current-sense resistor is a
different net that happens to sit near ground potential.

Record the ground point used for every measurement. A voltage quoted
without its reference point cannot be reproduced by the next tester,
and on boards with split analogue/digital grounds or isolated
supplies the difference is the whole story.

### Power domains and back-powering

Many boards have several rails: a main 5 V or 12 V input, a 3.3 V
logic rail, a 1.8 V core or I/O rail, and sometimes an always-on
domain that stays live in standby. A debug header may belong to any
of them. Consequences that matter at the bench:

- A UART adapter that supplies power can back-power one rail through
  a signal pin's protection diodes, half-starting the SoC in a state
  no reset sequence was designed for.
- A debugger's voltage-reference pin (VTref on many probes) must sense
  the target's I/O rail; tying it to a supply output instead defeats
  the level detection it exists to provide.
- Standby domains mean "the device is off" may still leave a
  microcontroller, a real-time clock, or a wake-up receiver powered
  and its debug port live.
- Brown-out behaviour differs by rail: the console may print while
  flash is already unreliable, producing a boot log that looks like
  corruption and is really a supply problem.

| Observation | Likely domain story | Safe next step |
|---|---|---|
| Console prints, then resets at the same line | Rail sagging under load, or watchdog | Measure rail during boot; check supply rating |
| Debug attaches only while USB is plugged in | Debug domain powered from USB, not main supply | Record the dependency; do not force power |
| Pads live with main supply disconnected | Always-on or battery-backed domain | Identify the source before connecting tools |
| Adapter LED lights with target unpowered | Back-powering through the adapter | Disconnect; find which pin carries the current |

## Deep dive: UART beyond "find TX at 115200"

### TTL UART is not RS-232

The console on an embedded board is almost always logic-level UART:
idle high at the I/O voltage, start bit low, data bits least
significant first, usually 8 data bits, no parity, one stop bit
(8N1). True RS-232 inverts the signal and swings negative; connecting
an RS-232 port, or an adapter strapped for it, to a logic-level pad
can damage the pad and will never decode. The two are distinguished
by idle voltage and polarity on a scope or analyser, not by the
connector shape: DB9 shells appear on both, and pin headers carry
both in the wild.

### Estimating baud from the waveform

When no standard rate decodes, measure the shortest pulse width on
the transmit line during a burst. Baud is approximately the inverse
of the bit period: a shortest pulse near 8.68 microseconds is
115200 baud; near 1.74 microseconds is 576000. Non-standard rates
exist because a bootloader may derive its baud from a clock tree
that has not yet been configured to its final frequency, so the
early boot stage can run at a rate that is a few percent off nominal
and the kernel stage exactly on it. That is the mechanism behind
"clean bootloader, garbage kernel" and its mirror image.

| Symptom | Mechanism to check first |
|---|---|
| Garbage only in the first lines | Boot ROM / first-stage clock not yet final; rate off nominal |
| Clean until kernel start, then garbage | Kernel console rate differs; check boot arguments |
| Every character shifted or framing errors | Rate close but wrong, or parity/stop mismatch |
| Correct text, occasional dropped characters | Adapter buffer, flow control, or host logging speed |
| Echo of typed characters but no prompt | Console is input-only at this stage, or echo is local |
| Prompt appears, input ignored | RX pad wrong, RX muxed elsewhere, or console is read-only |

### Console stages are separate findings

A single UART can expose four different privilege levels across one
boot: boot ROM download mode, bootloader prompt, kernel log, and
userspace login or shell. Each stage has its own authentication
story, so the report names the stage reached, not merely "UART
open". Interrupting the bootloader is a different finding from
reading logs, and both differ from an unauthenticated root shell.
Where the scope is observation only, the interrupt key is not sent
"just to see"; the countdown message in the log already proves the
window exists.

Kernel command lines deserve a careful read: `console=` names the
console device and rate, `init=` or a shell fallback can explain an
unexpected prompt, and parameters that disable signature checking or
enable a debug shell are findings in their own right even when the
console itself is authenticated.

### Flow control and modem lines

Hardware flow control (RTS/CTS) is rare on board consoles but common
where the UART also serves a modem or a Bluetooth module. If output
stalls after a burst, check whether the device is waiting for CTS
before assuming the console hung. Conversely, a pad that toggles
only at boot and then sits still may be a reset, wake, or
boot-mode strap rather than a data line; strapping pins sampled at
reset decide boot source on many SoCs, and driving one during a
probe session can change where the device boots from. That is a
state change under a read-only scope, and it is why unidentified
pads are listened to, never driven.

## Deep dive: JTAG mechanics

### The TAP state machine in one paragraph

JTAG (IEEE 1149.1) is a serial scan architecture. TMS steers a
16-state test access port controller, TCK clocks it, TDI shifts data
in, TDO shifts data out, and TRST, where present, resets the
controller asynchronously. Holding TMS high for five TCK cycles
returns any TAP to its reset state from any other state, which is
why enumeration tools start there: it is the one synchronisation
guarantee the standard gives a stranger. From reset, the chain
shifts out IDCODEs (or a bypass bit) so a tool can count devices
before it knows what they are.

### Reading an IDCODE

A 32-bit IDCODE has a fixed structure: bit 0 is always 1, bits
11:1 carry the manufacturer identity, bits 27:12 the part number,
and bits 31:28 a version. Two consequences for assessment work.
First, an all-ones read means TDO is floating or pulled high, not
that a device identified itself; the mandatory bit pattern is the
sanity check. Second, the IDCODE identifies silicon, not the board:
the same SoC in two products gives the same IDCODE while the debug
policy around it differs completely, which is another reason sample
size belongs in the finding.

### Boundary scan is not debug

The same pins serve two different capabilities. Boundary scan
(EXTEST/SAMPLE) observes and drives the chip's pins for board-level
test; debug (through vendor-specific instructions and a debug
module) halts cores and accesses memory. A product may leave
boundary scan available for manufacturing test while locking debug,
or the reverse. The assessment therefore reports which capability
was demonstrated. "JTAG present" without that distinction overstates
or understates the exposure, and a chain that enumerates cleanly but
refuses debug access is a protection working, not a tester failing.

### Chain problems that mimic locking

| Observation | Mundane cause to exclude first |
|---|---|
| IDCODEs shift by one bit | TDO sampled on the wrong TCK edge; signal integrity at speed |
| Chain works cold, fails warm | Marginal timing, clock too fast for the wiring |
| One device missing from the chain | That device unpowered, in reset, or its TAP held by a strap |
| Enumeration succeeds, debug attach fails | Debug module powered down, clock gated, or lifecycle locked |
| Everything reads as bypass | Instruction register lengths wrong in the tool configuration |

Lowering TCK speed and shortening leads exclude most of these before
any conclusion about fuses is drawn. Record the speed at which the
result was obtained; a chain that only works at very low speed is
itself a board-level observation worth reporting.

## Deep dive: SWD and the CoreSight debug architecture

### Two wires, three layers

SWD carries the ARM debug architecture on SWDIO (bidirectional data)
and SWCLK (host clock). Above the wire protocol sit three layers a
tester should keep separate: the debug port (DP), identified by its
DPIDR; one or more access ports (APs), most often a memory AP
(MEM-AP) that reads and writes the system bus; and the core debug
registers reached through that AP. A successful DPIDR read proves
the wire and the DP. It does not prove memory is readable: readout
protection on many microcontrollers leaves the DP alive and faults
or zeroes MEM-AP reads, which is exactly the layered behaviour the
protection-state table in Techniques is for.

### Reset strategies change what "locked" means

Attach behaviour depends on reset handling. Some parts only accept
debug connection while reset is asserted, then release the core
under debugger control; others disable debug entirely once the
application has run and configured protection. A tester who tries
one strategy and declares the port fused has tested one strategy.
The record should state which were tried: connect under reset,
connect after boot, and connect with the application halted by a
bootloader window, where the scope permits. Each is a different
precondition in the finding, because a defence that only holds after
the application starts is weaker than one that holds from power-on.

### Trace is a separate exposure

Serial wire output (SWO) and embedded trace can leak execution flow
and data values even where interactive debug is locked. If a trace
pin is populated and active, note it: a product that locks halt-mode
debug but streams trace has closed the door and left a window, and
the finding should say which. Conversely, do not claim trace
exposure from a silkscreen label alone; observe activity or record
it as untested.

## Adjacent interfaces: SPI, I2C, and external flash

Debug ports are not the only route to firmware. External SPI flash
is readable in-circuit or chip-off as covered in Techniques, and the
same identification discipline applies to the bus itself: identify
the chip from its markings, confirm its supply voltage from the
datasheet family, and only then choose a programmer profile. SPI
flash identification (the JEDEC ID read) is the flash equivalent of
a JTAG IDCODE: a sane ID matching the package marking is the
precondition for trusting any read, and an ID of all zeros or all
ones is a wiring or contention problem, not data.

I2C buses carry EEPROMs, real-time clocks, sensors, and sometimes
configuration or calibration data with security relevance. Listening
to I2C with an analyser is passive and often revealing; driving the
bus is an active step that can disturb a running system, so it sits
behind the same authorization line as console interaction. NAND
flash adds its own complications: bad blocks, error correction, and
wear levelling mean a raw read is not a filesystem image, and two
identical raw reads are necessary but not sufficient for a usable
handoff. Where NAND is involved, the handoff states the ECC and
spare-area handling explicitly so firmware analysis does not mistake
correction metadata for corruption.

| Storage type | Read trust condition | Handoff must state |
|---|---|---|
| SPI NOR | JEDEC ID sane; two identical hashes | Chip identity, voltage, in-circuit or chip-off |
| Parallel NOR | ID sane; address lines all verified | Bus width, any address lines not connected |
| NAND | Two identical raw reads incl. spare area | Page/spare geometry, ECC state, bad-block map |
| eMMC / SD | Card identity read; two identical hashes | Whether boot partitions were included |
| Internal MCU flash | Debug read completes without faults | Protection level observed during the read |

## Protection states in depth

> **The principle:** A locked debug port is a finding about a
> lifecycle decision, and the report should be able to say which
> decision, made where, verified how.

Modern silicon offers a spectrum, and the differences decide what a
defender should do next:

| Mechanism family | What it does | Assessment consequence |
|---|---|---|
| Readout protection levels | Blocks or limits debug memory access at graded levels | DP may answer while memory faults; report the level behaviour |
| Lifecycle / fuse states | Irreversibly moves the part from development to production policy | State is per-unit; a dev board proves nothing about production |
| Authenticated debug | Unlock requires a signed challenge-response or credential | Test only credentials in scope; record the mechanism's existence |
| Secure boot with debug policy | Boot chain enforces both image signatures and debug configuration | Console and debug findings must be read together |
| Encrypted external flash | Dump yields ciphertext without the on-chip key | Extraction success is not firmware disclosure; say so plainly |
| Depopulated / unrouted pads | Interface exists on silicon, not reachable on the board | Effort to reach it is part of severity, not a footnote |

Two honest-labelling rules follow. First, never write "debug
disabled" when the observation was "no response on the pads tried";
the first is a claim about the product, the second about the test.
Second, a protection that can be reversed by a documented,
unauthenticated procedure is not a lock for reporting purposes,
whatever the datasheet calls it; the procedure's existence and its
preconditions are the finding.

## Bench record template

A complete bench record lets another tester repeat the work and lets
a reviewer audit it. Minimum fields per device:

| Field | Example content |
|---|---|
| Unit | Make, model, hardware revision, serial, as-received state |
| Authorization | Record reference, scope lines for opening/probing/extraction |
| Board map | Photo references, candidate pads with orientation |
| Electrical | Ground references, rails measured, logic family, tool levels |
| UART | Pads, rate and format per boot stage, log file references |
| Debug | Transport, IDCODE/DPIDR values, attach strategy, protection state |
| Extraction | Route, chip identity, tool and settings, both hashes |
| Restoration | Final state photo, permanent changes disclosed |
| Limitations | Pads not found, stages not tested, strategies not tried |

## Sources & references

| Source | What it anchors |
|---|---|
| OWASP IoT Security Verification Standard (ISVS), V5 Hardware Platform Requirements — https://owasp.github.io/IoT-Security-Verification-Standard-ISVS/en/V5-Hardware_Platform_Requirements | Requirements to disable or protect JTAG/SWD/UART and depopulate debug headers in production |
| OpenOCD User's Guide — https://openocd.org/doc/html/index.html | JTAG/SWD transports, TAP declaration, adapter configuration, scan-chain behaviour |
| Arm Support, "What is the ID Code of a Cortex-M0 DAP or Cortex-M0+ DAP?" — https://support.arm.com/documentation/ka001237/1-0 | DPIDR fields and CoreSight debug-port identification |
| pyOCD documentation, Python API — https://pyocd.io/docs/python_api.html | DP/AP register access model used in the SWD layer description |
| MITRE CWE-1194, Hardware Design — https://cwe.mitre.org/data/definitions/1194.html | Hardware weakness taxonomy framing for debug-interface findings |
| NIST SP 800-115, Technical Guide to Information Security Testing and Assessment — https://csrc.nist.gov/pubs/sp/800/115/final | Assessment planning, authorization, and reporting discipline |
| flashrom project — https://www.flashrom.org/ | SPI flash identification and read workflow concepts |
| IEEE 1149.1 (JTAG) standard family, via the OpenOCD TAP documentation above | TAP state machine, IDCODE structure, boundary-scan versus debug distinction |

Tool behaviour claims in this skill are limited to documented
behaviour of the named tool classes; silicon-specific protection
behaviour is always stated from the tested unit's observed responses,
never inferred from a family datasheet alone.

## Troubleshooting decision order

When an interface does not respond, work this order and log each
step; it separates tester error from product protection, which is
the distinction the whole finding rests on.

| Step | Check | If it fails |
|---|---|---|
| 1 | Target powered from its approved source, normal indicators | Fix power before interpreting silence |
| 2 | Ground common between target and tool, measured | Re-establish ground; floating grounds fake every symptom |
| 3 | Tool proven on a known board at the same settings | Repair the tool chain, not the conclusion |
| 4 | Logic level and tool threshold agree | Add level shifting; do not raise tool voltage to compensate |
| 5 | Pads identified by continuity to the chip, not by position | Return to board survey; position is a hypothesis |
| 6 | Speed lowered (baud candidates, TCK/SWCLK) | Marginal wiring excluded before protection is claimed |
| 7 | Reset strategy varied where scope permits | Record which strategies were actually tried |
| 8 | Second unit or revision checked if available | Sample limits stated if not |

Only after steps 1-7 does "no response" begin to support a
protection claim, and even then the claim is bounded: this unit,
this revision, these pads, these strategies. A single silent session
is a limitation paragraph, not a finding.

## Verifying a production debug policy

For makers and owners, the useful test is not one heroic unit but a
repeatable production check. A defensible verification routine:

1. Define the intended state per interface in writing: console
   log-only or authenticated, bootloader interrupt removed or
   passworded, debug locked at a named lifecycle level, trace off.
2. Sample units from the production line, not from engineering
   stock, and record serials so the sample is auditable.
3. Run the passive checks first: boot log contents, console stage
   reached without credentials, pad population against the board
   revision.
4. Run the active checks the policy claims to block: debug attach
   under each reset strategy, memory read through the access port,
   bootloader interrupt attempt.
5. Record results per unit in the bench-record format above; a
   policy that holds on nine units and fails on the tenth is a
   process failure with a rate, and the rate is the finding.
6. Re-verify after any change to silicon revision, bootloader,
   fuse programming, or board layout; each has silently reopened
   debug on real products.

| Policy claim | Verification that actually tests it |
|---|---|
| "Debug is locked in production" | Attach attempt on production-sample units, all reset strategies |
| "Console is log-only" | Full boot capture plus input attempt at every stage |
| "Bootloader is passworded" | Interrupt window exercised; password prompt observed |
| "Keys are not readable" | Memory regions holding keys read-attempted through debug |
| "Headers are depopulated" | Board inspection against the production revision drawing |
| "Recovery is authenticated" | Recovery path entered and its authentication observed |

## Severity reasoning for interface findings

Severity is argued from reachability and consequence, not from the
interface name. The same open UART is a different finding on a
sealed consumer device in a home, a controller in a locked plant
room, and a payment terminal in a public place. Argue these axes
explicitly:

- Access precondition: enclosure opening, tools, skill, time
  undisturbed, and whether the attack is detectable afterwards.
- Privilege reached: log observation, bootloader, shell, memory
  read, or persistent modification, each stated separately.
- Data consequence: per-unit secrets versus fleet-wide keys. A
  dump that yields a key shared by every unit converts a physical
  finding into a remote one, and the report must make that jump
  explicit with evidence, not adjectives.
- Fleet consequence: whether the tested state is a design property,
  a production-process property, or a single-unit anomaly.
- Compensating controls: tamper evidence, secure boot, encrypted
  storage, and monitoring that would notice the access.

> [!TIP]
> The strongest interface finding reads as a short chain a
> non-specialist can follow: physical access, enclosure opened with
> common tools, console reached without credentials, shell privilege
> observed, and the specific asset that privilege exposes. Every
> link carries its evidence reference; no link is carried by the
> word "trivially".

## Worked walkthrough

Authorized lab example: a tester-owned development board (or a
retired router the tester owns) with a four-pad header, tested
read-only. The goal is a complete boot log and a defensible
statement of console privilege, with nothing transmitted until the
log is captured and the scope line for interaction is checked.

> [!CAUTION]
> Bench gate: authorization record complete, ground and logic level
> measured, adapter proven on a known board. If any measurement
> disagrees with the hypothesis, stop and re-identify; do not
> "try the next pad" with a live adapter.

| Step | Action | Expected observation | Record |
|---|---|---|---|
| 1 | Photograph board, note header position and pin 1 marker | Orientation unambiguous in the photo | Board map reference |
| 2 | Power off: continuity from each pad to known ground | Exactly one pad is ground | Resistance readings |
| 3 | Power on from the approved supply; measure each pad to ground | One pad idles at the logic rail and bursts at boot (TX candidate); one sits at rail or pulled up (RX candidate); one may be a supply pad | Voltages per pad |
| 4 | Connect ground, then adapter RX to device TX only | No device behaviour change on connection | Wiring photo |
| 5 | Capture a full power cycle at 115200 8N1 | Readable boot log, or garbage that triggers baud triage | Raw log file |
| 6 | If garbage: repeat at 57600, then 9600, one variable at a time | One rate yields clean text per boot stage | Rate per stage |
| 7 | Read the log for stage boundaries and console settings | Bootloader, kernel, and userspace stages identified | Stage table |
| 8 | Only if interaction is in scope: connect adapter TX to device RX, send one carriage return at the prompt | Prompt response, login request, or shell — classified exactly | Privilege statement |
| 9 | Power cycle again; confirm normal boot | Device unchanged from as-received behaviour | Restoration note |

Capture with a timestamped log so the evidence replays in order.
This Python logger uses pyserial (`pip install pyserial` in the
bench environment); it only reads, matching the listen-first rule:

```python
#!/usr/bin/env python3
"""Read-only UART capture: listen first, transmit never."""
import argparse
import datetime
import sys

import serial  # pyserial


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("port", help="serial device, e.g. /dev/ttyUSB0")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--out", default="bootlog.txt")
    args = ap.parse_args()

    # 8N1, no flow control: the embedded-console default.
    with serial.Serial(args.port, args.baud, bytesize=8,
                       parity="N", stopbits=1, timeout=1) as ser, \
            open(args.out, "wb") as log:
        print(f"listening on {args.port} at {args.baud} 8N1; "
              "power-cycle the device; Ctrl-C to stop",
              file=sys.stderr)
        try:
            while True:
                chunk = ser.read(4096)
                if chunk:
                    stamp = datetime.datetime.now().isoformat()
                    log.write(f"\n[{stamp}] ".encode() + chunk)
                    log.flush()
                    sys.stdout.buffer.write(chunk)
                    sys.stdout.buffer.flush()
        except KeyboardInterrupt:
            print("\ncapture stopped", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

Hash the log at capture time and file the hash with the bench
record, so later analysis can prove it worked from the same bytes:

```bash
python3 uart_capture.py /dev/ttyUSB0 --baud 115200 --out bootlog.txt
sha256sum bootlog.txt | tee bootlog.sha256
grep -nE 'U-Boot|Linux version|login:|console=' bootlog.txt | head
```

Interpretation, worked through: if the log shows a bootloader
countdown, a kernel command line naming the console, and a login
prompt, the finding is "UART console exposed, log readable without
credentials, userspace requires authentication, bootloader
interrupt window present but not exercised under this scope" —
four precise statements, each tied to a log line. If instead a
shell prompt appears with no login, the same evidence supports the
stronger finding, and severity is argued from what that shell can
reach, per the severity axes above. Either way the device is
power-cycled, wiring removed, and the final state photographed
before the bench record is closed.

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

<!-- usage:start -->


## Paket skrip — cara pakai

hardware-interfaces - find and identify the debug interfaces on a board.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/hardware_interfaces.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py hardware-interfaces --help
```

Sinopsis: `usage: hardware_interfaces [-h] [--capture CAPTURE] [--sample-rate SAMPLE_RATE] [--log LOG] [--show SHOW] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py hardware-interfaces --capture 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py hardware-interfaces --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--capture CAPTURE` | file sample dari logic analyzer |
| `--sample-rate SAMPLE_RATE` | — |
| `--log LOG` | transcript UART |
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
