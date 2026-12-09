---
name: offensive-iot
description: Offensive testing of owned IoT and embedded devices across hardware interfaces, firmware, boot, and MQTT or CoAP services, with proof-of-concept evidence on lab devices only.
---
# IoT & Embedded Attacks

> Test an owned embedded device from its debug pads to its cloud messages, proving each weakness on lab hardware.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

An IoT device is several targets stacked in one enclosure: a board with
debug interfaces, a bootloader with its own trust decisions, firmware
with services and credentials, a real-time or embedded operating system
scheduling the work, and a network identity that talks to brokers,
gateways, and cloud endpoints. A weakness in any layer can expose the
layers above it, and a control in one layer often quietly depends on an
assumption in another.

This skill covers authorized proof-of-concept testing on owned devices
in a lab only. The goal is the smallest demonstration that settles a
question: one boot log captured from a serial console, one firmware
image read without destructive methods and hashed, one broker topic a
lab device accepts commands from without authentication, one update
package the device accepts without a valid signature. It does not cover
testing devices owned by others, interfering with devices in service,
or attacking brokers and cloud tenants outside the recorded scope.

Five layers structure the work:

- Hardware: enclosures, test points, debug interfaces such as UART,
  JTAG, and SWD, external flash, and the electrical facts that decide
  what can be connected safely: ground, voltage levels, and pin roles.
- Boot: power-on sequence, bootloader prompts and countdowns, boot
  media selection, secure boot verification, and the point where the
  device decides what code is allowed to run.
- Firmware: the extracted image, its filesystem, binaries, scripts,
  configuration, credentials, keys, update mechanism, and the services
  it starts. Firmware analysis is mostly offline and read-only.
- Runtime system: Linux-based systems with shells and services, or
  RTOS-based systems with tasks, inter-task messaging, and no memory
  protection between components. The exploitation and defence picture
  differs sharply between the two and must not be conflated.
- Network and messaging: local interfaces, management services, and
  the messaging protocols the device uses to report and obey, most
  commonly MQTT and CoAP, plus the brokers and gateways that relay
  them. A device that is hardened locally may still obey any speaker
  on its broker.

Key concepts the tester must hold throughout:

- Read-only first: observation before interaction, interaction before
  modification, and non-destructive extraction before any method that
  risks the only copy of a device. Every escalation needs a reason
  recorded from the previous step.
- Electrical safety: wrong voltage or a shorted rail destroys evidence
  and hardware. Levels are measured, never assumed from board colour
  or connector shape.
- Identity of the artefact: board revision, firmware version, and
  image hashes tie every result to a specific device state. Findings
  without them cannot be retested.
- Blast radius: a lab device may share a broker, a network, or update
  infrastructure with real devices. Scope discipline keeps the proof
  on the lab device even when the weakness is systemic.

> **The principle:** A finding is complete only when the layer, the device and firmware identity, the access required, the observed behaviour, and the effect on the device or its backend are all recorded. A root shell prompt without the path that reached it is a photograph, not evidence.

Relationship to neighbouring work: network testing covers the IP
services once the device is running; firmware analysis continues
offline in dedicated reverse engineering. This skill connects them,
from physical access through boot and firmware to the messages the
device trusts.

## When to use

Use this skill when any of the following applies during an authorized
assessment:

- A device the client owns needs assessment before deployment, after
  a hardware or firmware revision, or as part of a product evaluation.
- Debug interfaces may be exposed on production boards and their
  state needs proving: open console, locked debug, or disabled pads.
- Firmware needs review for hardcoded credentials, keys, debug
  services, or an update mechanism whose signature checks are claimed
  but unverified.
- Secure boot, flash encryption, or device identity provisioning is
  a stated control and needs behavioural evidence on real hardware.
- The device uses MQTT, CoAP, or a similar messaging protocol and the
  assessment must test authentication, topic or resource authorisation,
  and transport encryption as actually deployed.
- A companion gateway, broker, or local management interface is in
  scope as part of the device system, not as a general network target.
- A previous finding needs retesting on a fixed firmware image with
  the same access path to show the control now holds.

Do not use this skill as the primary method when:

- The device is in service, safety-related, or the only unit, and no
  lab spare exists; observation-only scoping or vendor evidence review
  is the correct route.
- Permission covers the cloud application only, with no device, no
  firmware image, and no lab broker access.
- The planned step is destructive or irreversible and a non-destructive
  alternative has not been tried and recorded first.
- The device communicates over radio systems or networks outside the
  recorded scope; those need their own authorization and methods.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not open, power through test leads, attach a debugger, or send a crafted message until this record exists.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | Device make, model, board revision, serial identifier, and firmware version |
| Scope | Approved layers: external inspection, opening, console access, debug attach, extraction, firmware analysis, messaging tests |
| Exclusions | Radios, networks, brokers, cloud tenants, and techniques explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and evidence the device is owned by the client or lab |
| Device role | Lab spare, pre-production, or returned unit; confirmation it is not in service and controls nothing real |
| Electrical setup | Power source, expected voltage domains, and who is responsible for safe handling |
| Accounts | Lab broker, gateway, and cloud accounts to be used, and their owners |
| Data handling | How firmware images, captures, and extracted credentials are stored, and destruction at close |
| Safety limits | Non-destructive first; no writes to flash, no fuse or lock-bit changes, no bricking steps without separate written approval |
| Stop conditions | Unexpected heat, smell, or instability; device controlling any real load; unexpected third-party traffic on a shared broker |
| Contacts | Device owner, product owner, and escalation contact |

Additional rules for this skill:

- Owned lab devices only: the device under test must be the client's
  or the lab's, disconnected from any real load, sensor population,
  or production network except as explicitly recorded.
- Firmware is evidence: the first complete image obtained is hashed
  and preserved unchanged. Analysis works on copies.
- Credentials found in firmware are lab evidence: they are referenced
  by location and type, tested only against the lab systems named in
  scope, and never used against production services.
- Broker discipline: messaging tests use a lab broker or a lab tenant
  and lab topics wherever possible. On a shared broker, tests are
  limited to the named lab device identities and topics.
- Irreversible steps are separately gated: blowing fuses, setting
  lock bits, or writing bootloaders can end the device's usefulness
  as a test subject and require explicit approval naming the step.

## Workflow

1. Scope confirmation: complete the authorization record, naming the
   device identity, approved layers, lab accounts, and safety limits.
2. External inspection: photograph all sides, labels, ports, seams,
   and identifiers without opening. Record model, revision marks,
   regulatory labels, and visible connectors.
3. Passive network baseline: power the device on its lab network and
   observe what it contacts, which services it offers, and which
   broker or gateway it uses, before sending it anything crafted.
4. Opening and board inspection: open the enclosure as approved,
   photograph the board, identify the main processor, flash, memory,
   test points, headers, and any populated or unpopulated debug pads.
5. Electrical triage: with power off, find ground by continuity, then
   power and measure candidate rails. Record every voltage before
   connecting any adapter. Never guess a logic level.
6. Serial console observation: identify likely UART pins, connect
   ground and receive first, and capture a full boot log at the
   correct baud rate. Transmit only when scope allows interaction.
7. Boot behaviour review: from the boot log and any prompt behaviour,
   record boot media, bootloader identity, countdown or key-press
   windows, secure boot messages, and fallback or recovery paths.
8. Debug interface triage: probe JTAG or SWD as approved. Record
   whether the interface responds, whether identification succeeds,
   and whether readout is permitted, refused, or partially available.
9. Firmware acquisition: obtain the image by the least destructive
   working method: vendor package, update file, console-assisted copy,
   debug readout, or in-circuit flash read. Hash it immediately and
   preserve the original.
10. Offline firmware analysis: unpack the image on a workstation,
    inventory filesystems, binaries, services, scripts, configuration,
    credentials, keys, and the update mechanism. Work only on copies.
11. Runtime review: on the running lab device, inventory processes or
    RTOS tasks, listening services, local storage, and privilege
    boundaries, using the access the earlier steps established.
12. Messaging tests: against the lab broker or tenant, test device
    authentication, topic and resource authorisation, transport
    encryption, and command handling using lab identities only.
13. Update mechanism test: offer the lab device a modified or unsigned
    test package through the normal update path and record whether it
    is accepted, rejected, or installed, and what the device reports.
14. Control probing: repeat key tests with the relevant control in its
    hardened state where the product supports one, such as locked
    debug or enforced broker authentication, to credit what works.
15. Restoration: return the device to its recorded starting firmware
    and configuration where possible, remove lab accounts and topics,
    and record any state that could not be restored.
16. Evidence packaging: assemble photographs, pin maps, boot logs,
    image hashes, analysis notes, and message captures into findings
    using the Evidence to Finding to Path structure below.

## Techniques

The tables below name variants, the conditions each needs, the signals
that confirm success, and the edge cases that most often produce false
conclusions. All tests use lab devices and lab infrastructure.

### Hardware interface discovery

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Visual pad and header identification | Board accessible; silkscreen or layout hints present | Candidate pads photographed and mapped against processor pins or known patterns | Unpopulated pads may be unconnected on this revision; confirm electrically, not visually |
| Continuity and ground identification | Power off; multimeter access to pads and a known ground point | One pad shows continuity to ground; rails identified by resistance behaviour | Multiple ground-adjacent signals can mislead; confirm with a powered voltage reading before connecting |
| Voltage domain measurement | Device can be powered safely on the bench | Each candidate rail measured and recorded: common domains include 1.8, 3.3, and 5 volts | An adapter set to the wrong level can damage the board; measurement precedes connection in every case |
| UART signal discovery | Serial console present on some pads | Receive line idles high and carries readable boot text at a standard baud rate | Swapped or misidentified pins produce garbage that resembles encryption; check baud and level before concluding |
| JTAG or SWD identification | Debug port present; pinout partly known | Debugger reads a valid device identifier or chain response | A responding identifier with readout refused is a locked port, not a dead one; record the distinction |
| External flash identification | Flash chip accessible; markings readable | Chip identified by marking or electronic identifier; capacity and interface recorded | In-circuit reading can be disturbed by the processor holding the bus; note contention handling in the log |

Technique notes:

- Photograph before touching: the as-found board state is evidence
  and the reference for restoration.
- Keep a pin map as a living table: pad, measured voltage, inferred
  role, and confidence. Guesses are labelled as guesses.

### Serial console and boot interaction

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Passive boot log capture | UART receive identified; correct baud found | Complete, readable boot log from power-on to running state | A log starting mid-boot may mean the console activates late or the capture started late; recapture from cold power |
| Bootloader prompt interruption | Bootloader offers a countdown or key-press window | Prompt reached; help or print commands respond in the lab session | A prompt that accepts display commands but blocks memory or boot changes is a partial exposure; record the command boundary |
| Boot environment review | Bootloader exposes environment or configuration variables | Variables show boot arguments, server addresses, and any embedded secrets by location | Variables may be defaults rather than the values actually used; cross-check against observed network behaviour |
| Console login test | Console presents a login after boot | Default, blank, or firmware-derived lab credentials tested as scoped; result recorded either way | A console with no login is not automatically a finding if it is disabled on production builds; confirm build identity |
| Boot media or recovery path test | Device supports recovery or alternate boot | Recovery path entered on the lab device; its verification behaviour observed | Recovery paths often skip checks the main path enforces; test update verification inside recovery separately |
| Kernel or RTOS console commands | Running system exposes a shell or command interpreter | Command list and privilege level recorded; lab commands only | A restricted shell that can be escaped through a documented command is a finding; an intended admin shell on a lab build may not be |

Technique notes:

- Capture first, interact second: the untouched boot log is the
  baseline every later interaction is compared against.
- Log the exact baud, parity, and flow control settings; a console
  result that cannot be reproduced cannot be retested.

### Debug access and memory readout

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Identification only | Debug port powered and connected | Valid identifier returned; no memory access attempted yet | Identification alone proves the port is alive, which matters for the exposure finding even when locked |
| Halt and register inspection | Debug access permits halting the core | Core halts and resumes cleanly on the lab device; registers recorded in summary | Halting a device that supervises anything real is forbidden by scope; lab device only, no exceptions |
| Memory and flash readout via debug | Readout protection absent or not enforced | Regions read and hashed; readout compared with the firmware image where both exist | Partial readout with protected regions is itself a precise result; report the boundary, not a blanket success |
| Readout protection behaviour | Protection is configured on the device | Debugger refused or reads return a fixed pattern; refusal mode recorded | Some protections erase on a unlock attempt; do not attempt unlock paths that trigger erasure without separate approval |
| Live memory inspection for secrets | Device running with lab data; debug access established | Lab keys or tokens observed in memory as scoped, referenced by type not value in the report | Presence in memory during use is expected for working secrets; the finding is unprotected debug access, stated as such |

Technique notes:

- Debug results are per-device-state: a port open on an engineering
  sample says nothing about production units until a production board
  is tested or vendor evidence is produced.
- Record debugger, adapter, and target voltage for every session.

### Firmware acquisition

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Vendor package or update file | Update distributed as a file for the lab device | Package obtained from the recorded source and hashed; contents match the update path the device uses | A package for a different model or region can mislead analysis; verify applicability before analysing |
| Console-assisted copy | Running device has a shell and a transfer path | Files or partitions copied over the lab link and hashed on receipt | Copying a live filesystem misses unmounted partitions and boot regions; inventory what the method cannot reach |
| Debug readout of flash | Debug access permits memory reads | Full or partial image assembled and hashed; gaps recorded by address range | Slow readouts invite truncation errors; verify by re-reading a sampled range and comparing |
| In-circuit flash read | Chip readable in place with a clip or adapter | Stable, repeated reads produce identical hashes | Bus contention produces varying hashes; identical repeat hashes are the acceptance test, not a single read |
| Chip-off read | Last resort; separately approved; soldering capability available | Chip removed, read, verified, and the board state recorded | Destructive risk is real: heat can damage chip or board; this method is never the first attempt |
| No acquisition possible | All scoped methods blocked by protections | Each method and its refusal recorded | A failed acquisition is a valid result crediting the protections, and offline analysis then relies on vendor material |

Technique notes:

- Hash at acquisition and again before analysis; a changed hash means
  the artefact changed and every result after it is suspect.
- Record the address map: which regions the image covers and which it
  does not, especially bootloader and configuration regions.

### Firmware analysis, offline

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Filesystem unpack and inventory | Image contains a recognisable filesystem | Directory inventory produced; services, scripts, and configuration listed | Encrypted or compressed regions that resist unpacking are recorded as such, with the mechanism identified where possible |
| Credential and key search | Unpacked content searchable | Hardcoded passwords, private keys, tokens, or shared secrets located by file and role | A key in a test or example file is different from a key the device loads; trace the load path before rating |
| Service and startup review | Startup scripts or service definitions readable | Each auto-started service listed with its privilege and network exposure | A service present but never started is inventory, not exposure |
| Binary triage | Executables identified for the target architecture | Key binaries listed with protections: stripping, stack and memory protections where checkable | Protection tooling can misread cross-compiled binaries; verify surprising results manually |
| Update mechanism review | Update code, configuration, or package format readable | Verification steps identified: signature, hash only, or none; rollback behaviour noted | Code that verifies may be bypassed by a second path such as recovery; both paths need review |
| Configuration and endpoint review | Configuration files readable | Broker addresses, endpoints, device identity material, and debug flags listed | Cloud endpoints in firmware may be shared infrastructure; testing them needs explicit scope beyond the device |
| RTOS image analysis | Monolithic image with no filesystem | Strings, task names, and embedded resources mapped; update and messaging code located by behaviour | Absence of a filesystem changes the method, not the questions: credentials, verification, and trust boundaries still apply |

Technique notes:

- Work on copies with the original preserved; note the tool versions
  used to unpack, since results vary between them.
- Separate what the firmware contains from what the device executes;
  the runtime review confirms which parts are live.

### Runtime system behaviour

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Linux service inventory | Shell or console access on the running lab device | Processes, listening ports, and service privileges recorded | A service bound to localhost differs from one on all interfaces; record bind addresses exactly |
| Linux privilege boundary test | A network service runs with high privilege | Lab request reaches the service; its effective privilege confirmed from the process listing | A lab-only debug service inflates the result; confirm the service exists on the production image |
| Local storage review | Device stores state, logs, or credentials locally | Storage locations and protections recorded for lab data | Encryption with a key stored beside the data is obfuscation; trace the key location before crediting encryption |
| RTOS task review | RTOS console, debug, or documentation available | Task list, priorities, and inter-task channels recorded for the running device | Without memory protection, any task compromise is total; the reportable boundary is external input reaching a task, not task separation |
| Input parser probing | Device parses network, serial, or file input in scope | Lab malformed inputs sent one at a time; crashes, resets, or clean rejections recorded | A watchdog reset can hide a crash; log uptime and reset reason where the device exposes them |
| Persistence check | A lab change is made through an approved path | Device rebooted; the change's survival or removal recorded | Persistence through a finding is an impact multiplier and must be proven, not assumed |

Technique notes:

- Change one thing and reboot: persistence and recovery behaviour
  are only visible across a clean restart.
- Keep malformed-input probing minimal and lab-bound; the proof is
  the device response, not a developed exploit.

### MQTT testing

MQTT is the most common device messaging protocol and the most
commonly deployed without authentication or topic authorisation.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Anonymous connection test | Lab broker reachable; no lab credentials used | Broker accepts or refuses the anonymous session; result recorded with broker configuration | A broker that allows anonymous lab access but restricts topics is a different result from a fully open broker |
| Credential strength and reuse | Device credentials extracted or provisioned for the lab | Lab credential tested against the lab broker; reuse across lab devices checked where scope allows | A fleet-wide shared credential proven on two lab devices is a systemic finding; one device alone proves only its own |
| Topic authorisation test | Lab client authenticated as the lab device | Publishing and subscribing outside the device's own topic tree attempted; broker accepts or refuses each | Wildcard subscriptions that receive other lab devices' topics prove missing isolation; keep all topics inside the lab set |
| Command topic injection | Device obeys commands from a known topic | A benign lab command published by the tester identity is acted on by the lab device | The proof command must be harmless and reversible: a status request or a lab-only setting, never an actuation with real effect |
| Retained message and last-will review | Broker features in use by the device | Retained lab messages and will behaviour observed; stale command risk noted | A retained command replayed to a reconnecting device is an impact detail worth testing on the lab device |
| Transport encryption test | Device connects to the lab broker | Connection observed with and without TLS as configured; certificate validation behaviour of the device recorded | A device that accepts any certificate on the lab broker has no effective transport authentication even with TLS enabled |
| Payload trust test | Device acts on fields inside message payloads | Lab payload with an out-of-range or unexpected lab value sent; device validation behaviour recorded | Backend-side validation may compensate; test the device behaviour and report the backend result separately |

Technique notes:

- Capture the device's own normal traffic first; the test topics and
  identities are chosen to mirror its real patterns inside the lab.
- Never publish to topics belonging to devices outside the lab set,
  even to test whether it works. Refusal evidence comes from the
  broker's response to lab identities.

### CoAP and lightweight service testing

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Resource discovery | Lab device exposes a CoAP server | Resource list retrieved from the lab device and recorded | Discovery itself may be intended; the finding is what the resources allow, not that they can be listed |
| Unauthenticated method test | Lab resources accept requests without a security association | Read and, where scoped, write methods attempted on lab resources with benign values | A writable lab resource that changes device behaviour is the proof; use reversible lab settings only |
| DTLS behaviour test | Device offers DTLS with pre-shared keys or certificates | Handshake behaviour, accepted credential types, and validation recorded | A device falling back to unencrypted mode when DTLS fails has no effective protection; test the fallback explicitly |
| Observe and notification abuse | Device supports resource observation | Lab client registers for notifications on a sensitive lab resource; data received or refused | Observation turns a single read into a stream; rate the exposure accordingly |
| Amplification posture check | Device answers small requests with large responses over UDP | Response sizes for lab requests measured and ratio recorded | Posture is reported with measurements; no reflection traffic is ever directed at third parties |
| Block transfer and firmware endpoint review | Device exposes large-transfer or update resources | Transfer behaviour and any verification on received lab blocks recorded | An update resource without verification is critical even if the normal update path verifies; both paths are reported |

Technique notes:

- CoAP runs over UDP, so source identity is weak by design; findings
  should state what the deployment adds: DTLS, network restriction,
  or nothing.
- Test on the lab network segment the device actually uses; results
  from a different segment may reflect network controls, not device
  controls.

### Update and secure boot verification

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Unsigned package test | Update path accepts a lab-prepared package | Device rejects or installs the package; its messages and post-update state recorded | A package rejected for format reasons has not tested the signature; make the package valid except for the signature |
| Modified signed package test | A genuine lab package can be altered in one byte | Altered package offered; acceptance or rejection recorded | Hash-only verification catches modification but not forgery; distinguish the two tests in the report |
| Downgrade or rollback test | An older lab firmware version is available | Older package offered through the normal path; device accepts or refuses with its stated reason | Rollback to a version with a known lab vulnerability completes the impact chain; without one it is a hygiene finding |
| Recovery path verification | Recovery or bootloader update path exists | Same package tests repeated through recovery; results compared with the main path | Divergence between paths is common and is reported as its own finding |
| Secure boot observation | Boot log or debug shows verification stages | Each stage's decision recorded from logs; a tampered lab image's boot result observed where scoped | A boot log claiming verification is weaker evidence than a tampered image actually refusing to boot |

Technique notes:

- Prepare packages that fail for exactly one reason each, so the
  device's response can be attributed to that reason.
- After any accepted test package, restore the recorded starting
  firmware before further tests or teardown.

## Tooling

> [!TIP]
> Tooling supports the workflow; no tool output is itself a finding. The device behaviour, confirmed on the hardware or the broker, is the evidence.

| Category | Tooling concepts | Use in this skill |
|---|---|---|
| Measurement | Multimeter for continuity and voltage; logic analyser for signal identification | Ground, rail, and UART discovery without guessing |
| Serial access | USB-to-serial adapters with selectable logic levels; terminal logging with timestamps | Boot logs and console interaction |
| Debug access | JTAG and SWD debug probes with open-source or vendor host software | Identification, halt, and readout tests |
| Flash access | In-circuit programmers and chip clips; flash identification and read software | Firmware acquisition by the least destructive method |
| Firmware analysis | Image unpacking and filesystem extraction tools; string and binary analysis; architecture-aware disassembly | Offline inventory, credential search, and update review |
| Firmware concepts | Binwalk-style signature scanning, filesystem carving, and emulation of individual binaries where feasible | Understanding structure before runtime tests |
| Network capture | Packet capture on the lab segment with protocol dissectors | Passive baseline and messaging evidence |
| MQTT tooling | Standard MQTT clients and broker logs; topic tree inspection | Authentication, authorisation, and injection tests |
| CoAP tooling | Standard CoAP clients with DTLS options | Resource, method, and transport tests |
| Documentation | Bench photographs, pin maps, and hash logs maintained during the session | Evidence chain from board state to finding |

Tool discipline:

- Set adapter voltage from the measured rail, every session, even on
  a familiar board; revisions change domains.
- Verify a flash read by repetition until two hashes match before
  treating an image as acquired.
- Record tool and version details for unpacking and analysis; a
  result that depends on a tool quirk must be reproducible.
- Keep bench work physically tidy: one power source, labelled leads,
  and no loose conductors near exposed boards.

## Evidence & reporting

Report every finding in the chain Evidence -> Finding -> Path.

Evidence: the artefacts that prove the fact.

- Device identity: make, model, board revision, serial identifier,
  and firmware version, with as-found photographs.
- Pin maps, measured voltages, console settings, and the complete
  boot log for hardware and boot findings.
- Firmware image hashes at acquisition, the acquisition method, and
  the address coverage of the image.
- Analysis references by file path inside the image and the role of
  the file, for credentials, keys, services, and update code.
- Message captures and broker logs for messaging findings, showing
  the lab identity, topic or resource, and the device response.
- Update test records: package identity, the single defect introduced,
  and the device's acceptance or rejection with its messages.

Finding: the precise statement of weakness.

- Name the layer, the device state, and the observed behaviour in one
  sentence. Example shape: "On the production board revision C with
  firmware 2.4.1, the serial console provides an unauthenticated root
  shell after boot, giving any person with brief physical access full
  control of the device."
- State the access required honestly: physical, adjacent network,
  authenticated lab identity, or anonymous.
- Separate what was proven on the lab unit from what is inferred for
  the fleet, and label the inference as such.

Path: how the weakness composes into risk.

- Chain the steps: reach the interface or broker, pass or bypass the
  control that failed, reach the data or behaviour, and note where a
  real control breaks the chain.
- State the proven effect on the lab device or lab backend exactly,
  and how it scales: per-device credentials limit a finding, shared
  credentials or a shared unsigned update path multiply it.
- Record detection: whether the device, broker, or backend logged
  the test, and whether any alert or audit entry resulted.

Severity guidance:

- Unauthenticated command acceptance by the device, unsigned update
  installation, or a fleet-shared credential rates highest here.
- Open debug or console access on production hardware rates by what
  it reaches: a full shell or flash readout above a limited prompt.
- Firmware secrets rate by scope of validity: one lab device, a
  model line, or the whole fleet, as proven.
- Messaging exposure rates by consequence: command topics above
  telemetry, telemetry above metadata, with encryption and isolation
  credited where they hold.

## Defence notes

Defences are recorded so findings can be retested and effective
controls receive credit in the report.

| Weakness | Primary defences | Verification signal |
|---|---|---|
| Open serial console | Disable on production builds or require strong authentication; remove populated headers | Production board console is silent or refuses lab access attempts |
| Debug port left open | Lock or disable JTAG and SWD on production units; enforce readout protection | Debugger identifies nothing or is refused on a production board |
| Firmware readable in full | Flash encryption with device-bound keys, readout protection, no secrets in plaintext regions | Acquisition methods return ciphertext or are refused |
| Hardcoded or shared credentials | Per-device unique credentials provisioned at manufacture; no embedded shared secrets | Two lab devices present different credentials and neither works for the other |
| Weak update verification | Signed updates with device-verified signatures, rollback counters, same checks in recovery | Unsigned, modified, and older packages all rejected on both paths |
| Secure boot gaps | Verified boot chain from an immutable root, measured and logged stages | Tampered lab image refuses to boot with a clear log entry |
| MQTT without authentication or isolation | Per-device credentials, TLS with validation, topic authorisation scoped per device | Anonymous and cross-device lab attempts refused in broker logs |
| CoAP without protection | DTLS with per-device keys, no plaintext fallback, network restriction | Unauthenticated lab requests refused; fallback does not occur |
| Over-privileged services | Least-privilege service accounts, no debug services on production images | Runtime inventory shows minimal services at minimal privilege |
| No detection | Device and broker audit logging with off-device forwarding | Retest actions appear in forwarded logs within the agreed window |

Note the manufacturing principle: most embedded controls are decided at build and provisioning time. A defence that exists in the lab build but is compiled out, unprovisioned, or unenforced on production units is not a defence, and retesting must use production-state hardware.

## Common mistakes

- Connecting an adapter before measuring voltage, and destroying the only test unit or its flash contents.
- Guessing UART pins from board appearance and reporting the resulting garbage output as encryption.
- Reporting an engineering sample's open debug as a production finding
  without testing or evidencing a production board.
- Analysing a firmware image without hashing it, then being unable to
  tie results to a version or reproduce them.
- Treating a credential found in an example file as a live secret
  without tracing whether the device loads it.
- Testing an update path with a malformed package and claiming the
  signature check works, when format validation rejected it first.
- Publishing commands to a shared broker topic and affecting devices
  outside the lab set.
- Conflating Linux and RTOS results: expecting process isolation on
  an RTOS, or rating a monolithic image by filesystem standards.
- Attempting chip-off or unlock steps that erase, before exhausting
  and recording the non-destructive methods.
- Leaving lab credentials, topics, or a modified firmware on a device
  that returns to service.
- Reporting a root shell without the access path, device identity,
  and build state that make it retestable.
- Claiming fleet-wide impact from one device when credential scope
  was never checked against a second unit.

## Self-check

Before closing an engagement using this skill, confirm every item:

- [ ] Authorization record completed, naming device identity, approved layers, and safety limits, before any opening or connection.
- [ ] Device confirmed owned, a lab unit, and disconnected from any real load or production duty.
- [ ] Board photographed as found and after opening; pin map records measured voltages, not guesses.
- [ ] Boot log captured passively before any console interaction.
- [ ] Debug results recorded per state: alive, identified, locked, or readable, without conflating them.
- [ ] Firmware image hashed at acquisition and preserved; analysis done on copies with coverage recorded.
- [ ] Credentials and keys referenced by location and type, tested only against lab systems in scope.
- [ ] MQTT and CoAP tests used lab identities and lab topics or resources only.
- [ ] Update tests used packages defective in exactly one respect each, on both main and recovery paths where they exist.
- [ ] Non-destructive methods exhausted and recorded before any separately approved destructive step.
- [ ] Device restored to its starting firmware and configuration where possible, and lab accounts and topics removed.
- [ ] Findings written as Evidence -> Finding -> Path, separating per-device proof from fleet inference.
- [ ] Effective controls credited where they blocked, refused, or detected a technique.
- [ ] No finding asserts impact on devices, brokers, or tenants outside the tested scope.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
