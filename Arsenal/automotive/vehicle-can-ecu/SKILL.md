---
name: vehicle-can-ecu
description: Vehicle CAN and CAN FD bus and ECU security assessment covering frame analysis, signal reverse engineering, UDS diagnostics abuse, gateway review, and bench methodology for owned or engaged vehicles.
---
# Vehicle CAN Bus & ECU
Assessment methodology for in-vehicle networks: CAN and CAN FD fundamentals, bus access, signal reverse engineering, UDS diagnostics, ECU interfaces, and gateway segmentation.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd> — vehicle-can-ecu is Advanced

| Dimension | Summary |
|---|---|
| Purpose | Assess the security of a vehicle's internal networks and ECUs from bus access to diagnostic services to segmentation |
| Core standards | ISO 11898 (CAN), ISO 11898-1:2015 (CAN FD in the data-link standard), ISO 15765 (diagnostics on CAN, incl. ISO-TP in ISO 15765-2), ISO 14229 (UDS), ISO 13400 (DoIP), SAE J1962 (diagnostic connector), SAE J1979 (OBD services / modes), SAE J1939 (heavy-vehicle networks) |
| Security framework anchors | ISO/SAE 21434:2021 (road-vehicle cybersecurity engineering), UN Regulations No. 155 (CSMS) and No. 156 (SUMS), Auto ISAC Automotive Threat Matrix (ATM) |
| Default working environment | Bench or stationary test vehicle owned by the client or the lab; never a moving vehicle on a public road |
| Primary risk | Safety. A malformed frame, a bus-off condition, or a diagnostic reset at the wrong moment can change real vehicle behaviour |
| Core protocol fact | Classic CAN provides no authentication, no encryption, and no sender identity; any node that can transmit can address any function the bus carries |

A modern vehicle is a set of networked embedded computers (ECUs) — commonly dozens, and over
100 in high-end vehicles — connected by several buses with different speeds, criticality, and
exposure.

> **The principle:** The assessor's job is to map which buses exist, what reaches them, what an actor with bus access can cause, and whether gateways, diagnostic controls, and secure-boot / update controls actually limit that actor.

| Vehicle network (typical) | Standard / notes | Typical role |
|---|---|---|
| High-speed CAN (HS-CAN) | ISO 11898-2 transceiver, commonly 500 kbit/s (also 250 kbit/s, 1 Mbit/s) | Powertrain, chassis, safety functions |
| Low-speed / fault-tolerant CAN | ISO 11898-3, commonly 125 kbit/s | Body and comfort functions on older designs |
| MS-CAN / manufacturer sub-buses | Vendor-named medium-speed CAN segments (e.g., Ford MS-CAN on OBD pins 3 and 11) | Body, infotainment-adjacent functions |
| CAN FD | ISO 11898-1:2015; payloads to 64 bytes, faster data phase (commonly 2 or 5 Mbit/s) | Newer powertrain, ADAS, zonal architectures |
| LIN | ISO 17987, single-wire, commonly 19.2 kbit/s | Cheap sub-buses: seats, mirrors, rain sensors, steering-wheel switches |
| FlexRay | ISO 17458, 10 Mbit/s, time-triggered | Legacy high-end chassis / X-by-wire on some models; declining |
| Automotive Ethernet | 100BASE-T1 / 1000BASE-T1 (IEEE 802.3bw / 802.3bp), SOME/IP, DoIP (ISO 13400) | Infotainment, ADAS, diagnostics over IP, zonal backbones |
| MOST | Proprietary optical / electrical infotainment ring | Legacy infotainment |
| K-Line | ISO 9141 / ISO 14230 physical layer | Legacy diagnostics, largely superseded by CAN diagnostics |

| Layer stack for diagnostics on CAN | Standard | Function |
|---|---|---|
| Application | ISO 14229-1 (UDS) | Diagnostic services: sessions, data, DTCs, routines, programming |
| Application (legislated) | SAE J1979 (modes / services) and SAE J1979-2 (OBD on UDS) | Emissions-related OBD data and monitors |
| Session | ISO 14229-2 | Session layer services and timing concepts for UDS |
| Transport | ISO 15765-2 (ISO-TP) | Segmentation, flow control, reassembly for payloads beyond one CAN frame |
| Network / addressing | ISO 15765-2 addressing; ISO 15765-4 requirements for emissions systems | Physical vs functional addressing, legislated OBD requirements |
| Data link / physical | ISO 11898-1 / -2 / -3 | CAN frames, arbitration, bit timing, transceivers |

## When to use
| Situation | Use this skill? | Notes |
|---|---|---|
| OEM / Tier 1 component or vehicle assessment under ISO/SAE 21434 work products | Yes | Align scope with the item definition and TARA |
| Fleet owner assessing vehicles it owns | Yes | Bench or depot-stationary vehicles |
| Aftermarket device (dongle, telematics, infotainment) security review | Yes | Device is an entry point to the bus; see Auto ISAC ATM technique for aftermarket / dealer equipment access |
| Pre-purchase or research assessment on a vehicle the lab owns | Yes | Full bench work permitted on owned hardware |
| Incident investigation on a vehicle involved in a suspected compromise | Yes, forensic posture | Preserve first; active tests only after imaging and client instruction |
| Regulatory evidence support for UN R155 / R156 | Partially | This skill produces technical findings; CSMS / SUMS process evidence is a separate workstream |
| Testing on a customer's daily-driver car in active use | No, unless stationary, consented, and recoverable | Require a recovery plan (battery support, spare ECU / dealer recovery path) |
| Any active test on a moving vehicle on a public road | Never | Absolute prohibition; see Authorization & scope |
| Testing a vehicle the client does not own or is not engaged to assess | No | Stop at the authorization gate |
| Bypassing an immobilizer or odometer on a vehicle for use | No | Theft-enabling work, not assessment; odometer alteration is separately illegal in many jurisdictions |

| Assessment depth | Description |
|---|---|
| Level 1 — Passive | Bus inventory, traffic capture, ID census, no transmission |
| Level 2 — Legislated diagnostics | OBD (SAE J1979) queries only |
| Level 3 — UDS enumeration | Session, DID, DTC, and service enumeration with negative-response mapping |
| Level 4 — Controlled active | Signal injection / replay on a bench or stationary vehicle, routine control, input/output control where agreed |
| Level 5 — Programming and firmware | Security access evaluation, download / upload services, firmware extraction, secure-boot and update review (bench strongly preferred) |

## Authorization & scope
| Gate item | Must be recorded before any active step |
|---|---|
| Target | Vehicle(s) by VIN, ECU(s) in scope, bus segments in scope, bench rigs identified |
| Scope | Assessment level (1-5 above), permitted buses, permitted services, prohibited actions, time windows, location of work |
| Permission | Written engagement from the vehicle / fleet / component owner or the OEM / supplier with authority over the item |
| Safety case | Vehicle stationary, wheels chocked / on lift / on bench, parking brake, transmission state, high-voltage precautions for EV / hybrid systems, battery support unit fitted for programming work |
| Road prohibition | No active testing on public roads and no test that endangers anyone; dynamic validation, if ever agreed, belongs on a closed facility under a separate safety case |
| Recovery plan | How a bricked or bus-off ECU is recovered: known-good firmware, dealer tool access, spare ECU, tow / transport plan |
| Data handling | Captures may contain VIN, location traces, and driver-behaviour data; handling, redaction, and destruction recorded |
| Firmware handling | Extracted firmware is the manufacturer's intellectual property; storage, analysis rights, and disclosure rules recorded |
| Disclosure | Coordinated disclosure route for vulnerabilities in production components (OEM PSIRT / Auto ISAC channels) agreed in advance |

> [!CAUTION]
> **Authorization gate.** Vehicle work is performed only on vehicles and benches the owner owns or is engaged to assess.
> An OBD dongle, a dealer tool, or physical access to a parked car is not authorization.

| Safety rule | Reason |
|---|---|
| Never transmit on a bus of a moving vehicle | Injected or malformed frames can alter steering, braking, or powertrain behaviour on architectures without segmentation |
| Treat airbag / SRS, braking, steering, and high-voltage ECUs as no-transmit by default | Require explicit scope and a bench for active work on these |
| Fit a battery support unit for session / programming work | Voltage sag during programming is a classic bricking cause; UDS also returns NRC 0x92 / 0x93 for voltage too low / high on programming attempts |
| Watch bus load and error states | Flooding can push ECUs bus-off (ISO 11898-1 error confinement: transmit error counter above 255) |
| One transmitter change at a time | Attribution: which frame or service caused which effect |
| Keep a known-good capture before any active test | Baseline for comparison and for incident reconstruction |

## Workflow
1. Phase 0 — Authorization, safety case, and recovery plan. Pass the gate above. Photograph
   the vehicle / bench state. Record VIN, ECU part numbers visible without disassembly,
   software versions obtainable by legislated OBD, and the recovery assets in place.
2. Phase 1 — Architecture discovery. From service information, wiring diagrams (client
   supplied), OBD connector pinout checks, and visual inspection, map the expected buses,
   gateway(s), and diagnostic access points. Record what is documented vs assumed.
3. Phase 2 — Passive bus inventory. Connect in listen-only mode where the adapter supports
   it. Capture on each accessible bus. Census arbitration IDs, periods, payload lengths,
   and bus load. Identify diagnostic request / response ID pairs (commonly in the 0x7xx
   range for 11-bit physical addressing; legislated OBD functional request 0x7DF, responses
   0x7E8-0x7EF) and J1939 traffic on heavy vehicles (29-bit IDs with PGN structure).
4. Phase 3 — Legislated OBD baseline. Query SAE J1979 services: supported PIDs (Service 01),
   DTCs (Service 03 / 07 / 0A), freeze frame (Service 02), vehicle information (Service 09,
   including VIN in PID 02). Record the baseline health of the vehicle before any UDS work.
5. Phase 4 — UDS enumeration. Discover responding ECUs (functional TesterPresent and session
   probes, CaringCaribou `uds discovery` pattern). For each ECU: sessions supported,
   DIDs readable in each session, DTCs (Service 0x19), SecurityAccess levels present,
   routines present. Map negative responses systematically; the NRC pattern is the ECU's
   access-control fingerprint.
6. Phase 5 — Signal reverse engineering. Correlate captured traffic with controlled physical
   actions (one input changed at a time) to attribute IDs, byte positions, bit fields,
   endianness, scaling, counters, and checksums. Validate hypotheses by prediction before
   any injection: predict the next frame for a new input state and compare.
7. Phase 6 — Controlled active testing (bench or stationary only, if in scope). Replay,
   modified replay, and crafted-frame injection for the signals decoded in Phase 5.
   Input/output control (UDS Service 0x2F) and routine control (0x31) tests where agreed.
   Record the exact frames, the vehicle state, and the observed effect for each test.
8. Phase 7 — Diagnostic abuse testing. SecurityAccess evaluation (seed entropy, attempt
   limits, delay behaviour), session handling, write services (0x2E, 0x3D), communication
   control (0x28), DTC control (0x85), and programming-path review (0x34 / 0x36 / 0x37)
   at the depth the scope allows. Fuzzing, if in scope, belongs on a bench ECU.
9. Phase 8 — Gateway and segmentation review. From each accessible segment, test which
   diagnostic addresses and which periodic IDs are reachable on other segments. Compare
   with the documented gateway routing and filtering intent. Include the OBD port's
   position: is it on a powertrain bus directly, or behind a gateway / secure gateway?
10. Phase 9 — ECU interface and firmware work (bench, if in scope). Identify debug and
    programming interfaces, attempt agreed extraction routes (UDS upload, bootloader,
    external memory read, debug port), and review secure boot, signature verification,
    and update / rollback behaviour from evidence, not assumption.
11. Phase 10 — Evidence consolidation, reporting, and disclosure. Consolidate captures,
    decoded signal tables (DBC where produced), service maps, and the attempt log.
    Report as Evidence -> Finding -> Path. Route production vulnerabilities through the
    agreed coordinated-disclosure channel.

| Phase | Transmits? | Typical artefact |
|---|---|---|
| 0 Authorization | No | Signed scope, safety case, recovery plan |
| 1 Architecture | No | Expected network map with confidence labels |
| 2 Passive inventory | No (listen-only) | Capture files, ID census, bus-load figures |
| 3 OBD baseline | Yes (legislated queries) | PID / DTC / VIN baseline record |
| 4 UDS enumeration | Yes (diagnostic queries) | Per-ECU service / DID / NRC map |
| 5 Signal RE | No (until prediction is validated) | Signal table with evidence per signal |
| 6 Active testing | Yes (crafted frames) | Frame-level test log with observed effects |
| 7 Diagnostic abuse | Yes | SecurityAccess and write-service evaluation |
| 8 Gateway review | Yes (cross-segment probes) | Reachability matrix segment x ECU |
| 9 Firmware | Bench-dependent | Extraction record, boot / update review |
| 10 Reporting | No | Findings with paths, disclosure filings |

## Techniques
### CAN and CAN FD fundamentals the assessor must command
| Property | Classic CAN (ISO 11898) | CAN FD (ISO 11898-1:2015) |
|---|---|---|
| Payload per frame | 0-8 bytes | 0, 12, 16, 20, 24, 32, 48, or 64 bytes (DLC mapping above 8 is non-linear) |
| Identifier | 11-bit standard or 29-bit extended | Same |
| Arbitration | Non-destructive bitwise arbitration; lowest identifier wins; a node sending recessive (1) and reading dominant (0) withdraws | Same in the arbitration phase |
| Bit rates | Commonly 125 / 250 / 500 kbit/s, up to 1 Mbit/s | Arbitration phase at classic rates; data phase commonly 2 or 5 Mbit/s (bit rate switch, BRS) |
| Error detection | 15-bit CRC (classic), ACK slot, bit monitoring, stuff and form checks | CRC-17 for payloads up to 16 bytes, CRC-21 above; stuff-bit counter added |
| Error confinement | Error frames; transmit / receive error counters; bus-off when TEC exceeds 255 | Same model |
| Frame types | Data, remote, error, overload | Data (remote frames not used in FD), error, overload |
| Electrical (HS-CAN) | Differential CAN_H / CAN_L; recessive approx. 2.5 V on both; dominant approx. 3.5 V (H) / 1.5 V (L); 120 ohm termination at each bus end (approx. 60 ohm measured between H and L) | Same physical layer family |

| Frame field (classic data frame) | Content |
|---|---|
| SOF | 1 dominant bit |
| Arbitration field | Identifier (11 or 29 bits) plus RTR (or SRR / IDE in extended format) |
| Control field | IDE, reserved bit, 4-bit DLC |
| Data field | 0-8 bytes |
| CRC field | 15-bit CRC plus delimiter |
| ACK field | Slot (receivers drive dominant on correct receipt) plus delimiter |
| EOF / IFS | 7-bit end of frame, interframe space |

| Identification technique | Method | Result |
|---|---|---|
| Twisted-pair search | CAN wiring is a twisted pair; follow looms from the OBD port, gateway, or ECU connectors | Candidate bus located |
| Resistance check (bus powered down) | Approx. 60 ohm between CAN_H and CAN_L indicates two 120 ohm terminators on an intact bus | Bus integrity and identity support |
| Rest voltage check | Approx. 2.5 V recessive level on HS-CAN lines | Supports HS-CAN identification |
| Oscilloscope differential view | Dominant / recessive transitions and bit rate visible | Bit rate and signal quality measured, not guessed |
| Bit-rate determination | Try documented rates for the platform first; measure with a scope where unknown | Correct SocketCAN bitrate setting without error-frame storms |

### Bus access points
| Access point | Detail | Assessment note |
|---|---|---|
| OBD-II diagnostic link connector (SAE J1962, 16-pin) | Pin 6 = CAN_H, pin 14 = CAN_L for the legislated CAN bus (ISO 15765-4); pin 16 = battery positive, pins 4 / 5 = grounds; pin 7 = K-Line where fitted; pins 3 / 11 carry a manufacturer bus on some makes (e.g., Ford MS-CAN); pin 1 is manufacturer-discretionary (e.g., GM single-wire CAN on some models) | First access point; determine whether it lands directly on a bus or behind a (secure) gateway |
| Gateway module connectors | Direct access to each segment the gateway joins | Bench and in-vehicle segment access for segmentation tests |
| ECU connectors | Bus pins at the ECU itself | Bench harness construction; confirms segment membership |
| Wiring splices / star points | Some architectures splice in headliner, sill, or engine bay looms | Physical exposure review: can the bus be reached without opening the cabin (e.g., via exterior lamp or sensor wiring)? Published research reached a bus via headlight wiring on some models |
| Aftermarket / dongle port use | Insurance, fleet, and tuning dongles sit permanently on the OBD port | A permanently attached wireless dongle is a permanent wireless bridge to the bus (Auto ISAC ATM: aftermarket equipment as initial access) |
| Dealer / pass-thru interface (SAE J2534) | Standardized pass-thru programming device API | Compromised or malicious pass-thru tooling has documented CAN-injection history (Koscher et al., 2010) |
| Telematics / infotainment unit | Externally connected ECU with a bus connection | The Miller / Valasek Jeep Cherokee work (2015) reached CAN-C from the Uconnect head unit via its V850 gateway chip |
| Charging and V2X interfaces (EV) | PLC on charging (ISO 15118), telematics | Newer entry points; in scope only when the item definition includes them |

### Capture and frame analysis
| Technique | Method | Output |
|---|---|---|
| ID census | Log all traffic; group by arbitration ID; record period, DLC, and payload stability | Ranked ID table; periodic vs event-driven classification |
| Load measurement | Bus utilization over representative operating states | Baseline load; headroom for any test traffic |
| State-change capture | Capture while operating one control at a time (door, light, pedal on a stationary vehicle, steering on a lift) | Candidate IDs per function |
| Ignition-state comparison | Compare captures across accessory / run / crank / sleep states | Which ECUs and IDs exist in which state; sleep / wake behaviour |
| Diagnostic-session capture | Capture a dealer-tool or known diagnostic session (client supplied) | Ground-truth request / response pairs for UDS decoding |
| Error-frame watch | Log error frames and bus-off events during all phases | Early warning of bit-rate error or a disturbed ECU |

### Signal reverse engineering
| Step | Method | Pitfall avoided |
|---|---|---|
| Candidate isolation | Diff captures: same state vs one changed input | Attributing a coincidental periodic change to the input |
| Byte attribution | Identify which bytes move with the input and which are static | Treating a counter or checksum byte as signal data |
| Bit-field mapping | Change the input by the smallest step; watch individual bits | Assuming byte alignment; signals commonly cross byte boundaries |
| Endianness determination | Compare value progression in both byte orders (Intel / little-endian vs Motorola / big-endian bit numbering in DBC terms) | A reversed signal that "sort of" tracks |
| Scaling and offset | Record raw vs physical values at three or more known points; fit factor and offset | One-point scaling guesses |
| Counter identification | A field incrementing by a fixed step per frame (commonly 4-bit, rolling) | Mistaking the counter for a fast-moving signal |
| Checksum identification | A field that changes when any protected byte changes; common patterns include CRC-8 variants and simple XOR / sum schemes, often with the counter included | Injection failing silently because the checksum was not reproduced |
| Validation by prediction | Predict frames for a held-out input state before injecting anything | Confirmation bias in the decode |
| DBC authoring | Encode confirmed signals in a DBC file (the format used by Vector tooling and the open-source opendbc project) | Unversioned hand notes that cannot be retested |

| Signal-table column | Why it is mandatory |
|---|---|
| Arbitration ID and bus segment | Same ID can exist on two segments with different meanings |
| Byte / bit position, length, endianness | Reproducibility of the decode |
| Factor, offset, unit, valid range | Separates raw observation from interpretation |
| Counter / checksum role and algorithm evidence | Required before any injection claim |
| Evidence reference | Capture file and timestamp for every claimed signal |

### OBD legislated diagnostics (SAE J1979)
| Service (mode) | Function |
|---|---|
| 01 | Current data (PIDs; PID 00 / 20 / 40 advertise support) |
| 02 | Freeze-frame data |
| 03 | Stored DTCs |
| 04 | Clear / reset emissions DTCs and stored information |
| 05 | Oxygen-sensor monitoring results (non-CAN legacy in most CAN implementations) |
| 06 | On-board monitoring test results |
| 07 | Pending DTCs |
| 08 | Control of on-board systems (limited, legislated set) |
| 09 | Vehicle information (PID 02 = VIN, PID 04 = calibration ID, PID 06 = calibration verification number) |
| 0A | Permanent DTCs |

| OBD-on-CAN fact | Value |
|---|---|
| Functional request ID (11-bit) | 0x7DF |
| Physical request IDs (typical) | 0x7E0-0x7E7 |
| Response IDs (typical) | 0x7E8-0x7EF |
| Transport | ISO 15765-4 over ISO-TP; first data byte after the ISO-TP PCI is the service, positive response = service + 0x40 |

### UDS diagnostic services (ISO 14229-1) and their abuse surface
Positive response SID = request SID + 0x40. Negative response = 0x7F, request SID, NRC.

| SID | Service | Assessment relevance |
|---|---|---|
| 0x10 | DiagnosticSessionControl (01 default, 02 programming, 03 extended; OEM sessions beyond) | Session escalation is the first gate for write and programming services; map which services each session unlocks |
| 0x11 | ECUReset (01 hard, 02 key-off-on, 03 soft, others) | Reset as denial of service; reset during operation preconditions must be checked |
| 0x14 | ClearDiagnosticInformation | Erasing DTCs erases incident evidence; test who may clear and in which session |
| 0x19 | ReadDTCInformation (sub-functions incl. 01 report number by status mask, 02 report DTC by status mask, 04 snapshot record, 06 extended data, 0A supported DTC) | Primary forensic and health source |
| 0x22 | ReadDataByIdentifier (DID; e.g., F190 = VIN, F18C = ECU serial number in common assignments; most DIDs are manufacturer-defined) | DID enumeration exposes configuration, versions, and sometimes sensitive data |
| 0x23 | ReadMemoryByAddress | Direct memory read where implemented; high-value abuse target; must be security-gated |
| 0x24 | ReadScalingDataByIdentifier | Scaling metadata for DIDs |
| 0x27 | SecurityAccess (odd sub-function = request seed, even = send key) | The central diagnostic access control; see dedicated table below |
| 0x28 | CommunicationControl (00 enable Rx/Tx, 03 disable Rx/Tx, others) | Disabling normal communication is a documented denial-of-service and preparation step in published attacks |
| 0x29 | Authentication (ISO 14229-1:2020 added certificate-based authentication) | Newer alternative to seed-key; check whether it is actually deployed |
| 0x2A | ReadDataByPeriodicIdentifier | Periodic DID streaming; data exposure and bus-load effects |
| 0x2C | DynamicallyDefineDataIdentifier | Dynamic DID construction; check gating |
| 0x2E | WriteDataByIdentifier | Writing configuration, calibration, VIN, or keys where DIDs are writable; core abuse service |
| 0x2F | InputOutputControlByIdentifier (00 return control, 01 reset to default, 02 freeze, 03 short-term adjustment) | Actuator control (fans, relays, lamps, in research also safety actuators); strict scope and bench rules apply |
| 0x31 | RoutineControl (01 start, 02 stop, 03 request results; routine IDs incl. FF00 erase memory, FF01 check programming dependencies in common usage) | Routines run tests, adaptations, erasure, and checks; enumerate and gate-check every routine |
| 0x34 | RequestDownload | Starts a download (programming) transfer; address / length format is in the request |
| 0x35 | RequestUpload | Starts an upload (readout) transfer; firmware / memory extraction route where permitted |
| 0x36 | TransferData | Block transfer for 0x34 / 0x35 |
| 0x37 | RequestTransferExit | Ends a transfer |
| 0x38 | RequestFileTransfer (added in later editions) | File-based transfer on newer ECUs |
| 0x3D | WriteMemoryByAddress | Direct memory write; highest-risk write service |
| 0x3E | TesterPresent (00 with response, 80 suppress-positive-response bit pattern via sub-function suppress bit) | Keeps non-default sessions alive (S3 server timeout is commonly 5 s in ISO 14229-2 timing); also the standard ECU-discovery probe |
| 0x85 | ControlDTCSetting (01 on, 02 off) | Suppressing DTC recording hides faults and attack traces |
| 0x87 | LinkControl | Baud-rate transition on non-CAN transports; rarely relevant on CAN |

| NRC (ISO 14229-1) | Name | What the assessor learns |
|---|---|---|
| 0x10 | generalReject | Service exists in principle, rejected generically |
| 0x11 | serviceNotSupported | SID not implemented on this ECU |
| 0x12 | subFunctionNotSupported | SID exists, sub-function does not |
| 0x13 | incorrectMessageLengthOrInvalidFormat | Format probing boundary |
| 0x21 | busyRepeatRequest | ECU busy handling |
| 0x22 | conditionsNotCorrect | Preconditions (speed, voltage, state) gate the service |
| 0x24 | requestSequenceError | Sequence enforcement exists (e.g., key without seed) |
| 0x25 | noResponseFromSubNetComponent | Gateway could not reach the target ECU |
| 0x26 | failurePreventsExecutionOfRequestedAction | Internal failure handling |
| 0x31 | requestOutOfRange | DID / RID / parameter does not exist or is out of range — the enumeration oracle |
| 0x33 | securityAccessDenied | SecurityAccess required and not achieved |
| 0x35 | invalidKey | Key rejected; count attempts against lockout behaviour |
| 0x36 | exceededNumberOfAttempts | Attempt limit exists; record the limit |
| 0x37 | requiredTimeDelayNotExpired | Anti-brute-force delay exists; record its duration |
| 0x70 | uploadDownloadNotAccepted | Transfer refused |
| 0x71 | transferDataSuspended | Transfer state handling |
| 0x72 | generalProgrammingFailure | Programming failure handling |
| 0x73 | wrongBlockSequenceCounter | Transfer sequencing enforced |
| 0x78 | requestCorrectlyReceived-ResponsePending | Not an error: ECU needs time (P2* extended timing); testers must keep waiting, assessors must not misread it as failure |
| 0x7E | subFunctionNotSupportedInActiveSession | Session map data point |
| 0x7F | serviceNotSupportedInActiveSession | Session map data point |
| 0x81-0x82 | rpm / speed too high or low (conditions) | Operational preconditions |
| 0x92-0x93 | voltageTooLow / voltageTooHigh | Programming voltage gating |
| 0xF0-0xFE range usage | Vehicle-manufacturer / supplier specific conditions in parts of the range | Record verbatim; do not generalize |

| SecurityAccess (0x27) evaluation item | Method | Weak result |
|---|---|---|
| Seed length and entropy | Collect many seeds across resets and sessions (CaringCaribou `security_seed` and `uds_fuzz seed_randomness` patterns) | Short seeds, repeated seeds, seeds derived from a counter or time |
| Seed uniqueness across power cycles | Reset the ECU between collections | Same seed after reset |
| Attempt limiting | Deliberately send wrong keys within scope | No NRC 0x36 / 0x37 behaviour; unlimited attempts |
| Delay enforcement | Measure enforced delay after failures | No delay, or delay reset by a session change or reset |
| Key algorithm exposure | Review whether the algorithm ships in dealer software, firmware, or published material | Algorithm recoverable from an update file or a widely distributed tool |
| Level separation | Map which services each security level unlocks | One low level unlocks programming services |
| Session binding | Change session after unlocking; check whether access survives | Unlock persists across sessions unexpectedly |
| Known published weakness class | Compare against the documented pattern in Van den Herrewegen (2021): diagnostic access-control bypass via downloading code to RAM through legitimate diagnostic functionality | ECU allows execution of downloaded code without adequate authentication |

### ISO-TP (ISO 15765-2) points that matter to the assessor
| Frame type | PCI pattern (first byte high nibble) | Note |
|---|---|---|
| Single Frame | 0x0, low nibble = length (classic CAN; CAN FD uses an escape length form in newer editions) | Most short diagnostic exchanges |
| First Frame | 0x1, with 12-bit total length in the first two bytes | Start of a multi-frame response or request |
| Consecutive Frame | 0x2, low nibble = sequence counter (0-F, wrapping) | Reassembly and sequence checking |
| Flow Control | 0x3, low nibble = flow status (0 = continue, 1 = wait, 2 = overflow); carries block size and STmin | A tester controls pacing; misbehaving flow control is a fuzzing surface |

| Addressing mode | Behaviour |
|---|---|
| Physical | One tester to one ECU; negative responses are returned |
| Functional | One tester to a group of ECUs; ECUs suppress certain negative responses (notably service / sub-function / out-of-range classes) to avoid response collisions — enumeration technique differs by mode |

### Injection, replay, and fuzzing (bench / stationary, in scope only)
| Technique | Method | Control tested |
|---|---|---|
| Replay | Re-transmit a captured frame sequence with the source ECU silenced or on a bench | Absence of freshness (no counter / authentication) |
| Modified replay | Replay with one signal value changed and counter / checksum correctly advanced | Whether the receiving ECU validates more than the checksum |
| Spoofing against a live sender | Transmit the same ID at a higher rate than the legitimate ECU | Arbitration and plausibility handling; expect a fight the legitimate sender may win |
| Diagnostic session injection | Open an extended / programming session while the vehicle is operating (stationary test) | Whether session changes are refused in unsafe states (NRC 0x22 expected) |
| Communication silencing test | Service 0x28 against a bench ECU | Whether one diagnostic client can silence normal traffic |
| DTC suppression test | Service 0x85 off, induce a fault on the bench, read back | Whether fault evidence can be hidden |
| Targeted fuzzing | Mutate one field at a time of a known frame (CaringCaribou fuzzer `mutate` pattern) | Robustness of the receiving parser |
| UDS fuzzing | Enumerate SIDs, sub-functions, DIDs, and RIDs systematically | Hidden services and inconsistent NRC behaviour |
| Bus flooding (bench only) | Transmit a continuous dominant-priority (low-ID) stream | Error handling and degradation behaviour; never on a complete vehicle outside a bench |

Published anchors for why these tests matter: Koscher et al. (IEEE S&P 2010) demonstrated
control effects from OBD-port access on a production car; Checkoway et al. (USENIX Security
2011) mapped the remote attack surface; Miller and Valasek (DEF CON 21, 2013; Black Hat 2015)
published full CAN and UDS detail for a Toyota Prius, a Ford Escape, and the Jeep Cherokee
remote exploit that led Fiat Chrysler to recall approx. 1.4 million vehicles (NHTSA recall
15V-461). These are historical facts of the field, cited to justify test design, not as scripts.

### Gateway and segmentation review
| Test | Method | Weak result |
|---|---|---|
| OBD reachability matrix | From the OBD port, probe every known diagnostic address; record which ECUs answer | Safety ECUs directly reachable from the legislated port with no gateway filtering |
| Cross-segment ID leakage | Capture two segments simultaneously; correlate IDs | Periodic safety-bus IDs forwarded wholesale to an exposed segment |
| Cross-segment diagnostic routing | From an exposed segment, send a physically addressed request to an ECU on a protected segment | Gateway routes diagnostic traffic without session or service filtering |
| Gateway service filtering | Compare services reachable directly (bench, on the protected segment) vs through the gateway | No difference: gateway is a wire, not a control |
| Secure-gateway authentication | Review whether diagnostic access through the gateway requires OEM authentication (the pattern deployed as VW Group's diagnostic protection and similar "secure gateway" modules, e.g., FCA's Secure Gateway Module introduced around model year 2018) | Aftermarket or assessor access model undocumented; or authentication bypassable by direct segment access that is physically easy |
| Gateway firmware update path | Review update signing for the gateway itself (the Jeep case turned on reflashing the head unit's V850 gateway chip without signature verification) | Unsigned or rollback-able gateway firmware |
| Ethernet / CAN boundary | Where a zonal or Ethernet backbone exists, test DoIP (ISO 13400) reachability and routing activation from exposed interfaces | DoIP exposed without TLS / authentication on a reachable interface |

### ECU interfaces and firmware extraction basics (bench)
| Interface / route | Detail | Assessment use |
|---|---|---|
| UDS upload (0x35 + 0x36 + 0x37) | Where implemented and security-gated | Cleanest extraction route; test the gating, record the result |
| Bootloader access | Vendor bootloaders entered via session / routine sequences; Van den Herrewegen (2021) documents a generic CAN-only firmware-readout framework built on diagnostic download-to-RAM functionality | Evaluate whether bootloader entry and code execution are authenticated |
| JTAG / SWD | Standard debug ports (IEEE 1149.1 / Arm SWD); may be locked, fused, or open | On a bench ECU owned for the assessment: test presence and lock state |
| UART console | Boot logs and shells on infotainment / telematics boards | Boot-log disclosure, shell access review |
| External flash read | SPI / eMMC reading with the chip in circuit or removed (bench, owned hardware) | Last-resort extraction; highest damage risk |
| Fault injection | Voltage / clock glitching to bypass readout protection; documented against automotive ECUs with ChipWhisperer-class tooling in published research ("There Will Be Glitches", Auto ISAC ATM example) | Advanced bench evaluation only, explicitly scoped; expect possible permanent damage |
| Update-package analysis | OEM update files (USB, OTA) obtained lawfully; check signature, encryption, and rollback data | Often yields firmware without touching hardware; review the R156 SUMS evidence trail |
| Processor families to expect | Infineon AURIX TriCore, NXP / ST PowerPC (e200 / SPC5), Renesas RH850, Arm Cortex-M / -A on newer designs | Sets disassembly expectations in the reverse-engineering workstream |

| Firmware review item | Question |
|---|---|
| Secure boot | Is there a hardware root of trust and a verified boot chain, or does the bootloader accept unsigned images? |
| Signature verification | Which algorithm and key storage (HSM / SHE — Secure Hardware Extension — where fitted)? |
| Rollback protection | Are version counters monotonic and enforced (the Jeep checksum-brute-force case in Auto ISAC ATM turned on a 16-bit checksum and no anti-brute-force protection on a programming path)? |
| Debug residue | Production firmware free of test shells, default credentials, and engineering backdoors? |
| Secret storage | Seed-key algorithms and keys in firmware extractable by anyone with the image? |
### DTC structure (ISO 14229-1 / SAE J2012 formats)
| Element | Detail |
|---|---|
| DTC length | 3 bytes in UDS ReadDTCInformation reports: two-byte DTC value plus a one-byte status |
| Status byte bits (ISO 14229-1) | Bit 0 testFailed, bit 1 testFailedThisOperationCycle, bit 2 pendingDTC, bit 3 confirmedDTC, bit 4 testNotCompletedSinceLastClear, bit 5 testFailedSinceLastClear, bit 6 testNotCompletedThisOperationCycle, bit 7 warningIndicatorRequested |
| Display format | SAE J2012 letter-and-digit form (P / C / B / U plus digits) is a presentation of the same underlying bytes |
| Snapshot / extended data | Service 0x19 sub-functions 04 and 06 return freeze-frame-like snapshots and extended records keyed by record numbers |
| Assessment use | Baseline DTC state before testing; distinguishing pre-existing faults from test-induced faults; verifying that 0x85 suppression and 0x14 clearing are gated |

### Common DID assignments (ISO 14229-1 standardised range examples)
| DID | Common assignment | Note |
|---|---|---|
| F180 | Boot software identification | Standard-range DID; content format is supplier-defined |
| F181-F183 | Application / calibration software and data identification | Version evidence |
| F184 | Fingerprint (programming date / tester serial data) | Forensic value after programming events |
| F186 | Active diagnostic session | Readable session state on many ECUs |
| F18A | System supplier identifier | Supply-chain evidence |
| F18B | ECU manufacturing date | Production evidence |
| F18C | ECU serial number | Asset identification |
| F190 | VIN | The one DID assignment that is effectively universal |
| F191 | Vehicle manufacturer ECU hardware number | Part identification |
| F195 | System supplier ECU software number | Version evidence |
| F19D | ECU installation date | Service-history evidence |
| All other ranges | Manufacturer-defined | Enumerate; never assume a meaning from another platform |

### SAE J1939 essentials (heavy vehicles)
| Property | Detail |
|---|---|
| Identifier | 29-bit only; structure = 3-bit priority, reserved / data-page bits, 8-bit PDU Format, 8-bit PDU Specific, 8-bit source address |
| PGN | Parameter Group Number formed from the PDU fields; PDU1 (PF below 240, destination-specific) vs PDU2 (PF 240 and above, broadcast) |
| Bit rate | Commonly 250 kbit/s (J1939-11) or 500 kbit/s (J1939-14) |
| Transport | J1939-21 multi-packet transport (TP.CM / TP.DT) for payloads above 8 bytes |
| Diagnostics | J1939-73 DM1 (active DTCs) and related diagnostic messages; SPN / FMI encoding of faults |
| Address claiming | Dynamic source-address claim at startup (J1939-81 network management) |
| Assessment note | Truck, bus, agricultural, and construction ECUs are in scope only when the item is such a vehicle; do not apply passenger-car DID assumptions |

### DoIP essentials (ISO 13400)
| Element | Detail |
|---|---|
| Transport | TCP (and UDP for discovery) over Ethernet / Wi-Fi service interfaces; default port 13400 |
| Discovery | Vehicle announcement / identification over UDP |
| Routing activation | Required before diagnostic routing; binds a source address to the vehicle's diagnostic address space |
| Logical addresses | Tester and ECU logical addresses are vehicle-defined 16-bit values |
| Payload | UDS (ISO 14229) carried as diagnostic messages (payload type 0x8001 in the generic header) |
| Assessment note | Test whether routing activation requires authentication on the item; exposure of DoIP on a wireless service interface changes the entry-point analysis |

### LIN sub-bus notes (ISO 17987)
| Property | Detail |
|---|---|
| Topology | Single master, multiple slaves, single wire, commonly 19.2 kbit/s |
| Framing | Master-scheduled frames with identifiers 0-63; checksum in the response |
| Security | No authentication by design; security rests entirely on the master's gateway behaviour |
| Assessment note | A compromised or spoofed LIN master (often a body ECU) controls its slaves; LIN is assessed as part of that ECU's boundary, rarely as a standalone entry point |

### Bench rig design
| Component | Requirement |
|---|---|
| ECU under test | Identified by part number, hardware and software version; photographed before power |
| Harness | Built from the wiring diagram; power, grounds, bus pair, and ignition / wake lines identified and fused |
| Power | Current-limited bench supply; current draw logged (a short or latch-up shows here first) |
| Bus peers | Missing peer ECUs cause DTCs and sometimes refusal of services; use peer ECUs, a rest-bus simulation, or accept and record the limitation |
| Termination | Bench buses still need correct 120 ohm termination at both ends |
| Wake / sleep | Provide the wake signals the ECU expects (ignition line, bus wake) or services may stay unavailable |
| Recovery | Known-good image or a second ECU before any programming experiment |

### Electric-vehicle specific notes
| Item | Assessment implication |
|---|---|
| High-voltage system | Orange cabling and HV interlocks; no harness work on HV components; HV safety is a separate qualification |
| Battery management system (BMS) ECU | Safety-critical; bench-only for active work; cell-voltage signals are high-value integrity targets |
| Charging communication (ISO 15118, DIN 70121) | External interface with its own TLS / Plug-and-Charge PKI story on ISO 15118-2 / -20; separate scope line |
| One-pedal / torque requests | Powertrain signals whose spoofing has direct vehicle-motion implications; prediction validation is mandatory |

## Tooling
| Tool | Real documented behaviour | Use |
|---|---|---|
| SocketCAN (Linux kernel subsystem) | Native CAN support in Linux; interfaces appear as network devices (`can0`, `vcan0`); configured with `ip link set can0 type can bitrate 500000` | Foundation for nearly all open tooling below |
| can-utils (`candump`, `cansend`, `cansniffer`, `canplayer`, `cangen`, `candump -l` logging) | The standard Linux CAN utility suite (linux-can project); `candump` logs frames, `cansend` transmits a frame, `cansniffer` shows changing bytes per ID, `canplayer` replays logs | Capture, census, byte-change analysis, replay |
| Wireshark | Dissects CAN via SocketCAN capture, ISO-TP, and (with configuration) UDS-related traffic | Visual analysis and teaching captures |
| CaringCaribou | Open-source automotive security exploration tool (Python, SocketCAN); modules documented in the project: `dump`, `send`, `listener`, `fuzzer` (random / brute / mutate / replay / identify), `uds` (discovery, ecu_reset, testerpresent, security_seed, services), `uds_fuzz` (seed_randomness_fuzzer), `doip`, `xcp` | UDS discovery and service enumeration, seed collection, targeted fuzzing |
| python-can | Python library for CAN access across many adapters | Custom enumeration and test scripts |
| udsoncan | Python UDS client library implementing ISO 14229 client behaviour over python-can and other transports | Scripted UDS sessions with explicit session / security handling |
| cantools | Python library that parses DBC files and encodes / decodes frames by signal | Decode validation against an authored DBC |
| ICSim | Craig Smith's instrument-cluster simulator (part of the Car Hacker's Handbook ecosystem); runs on `vcan` and responds to CAN controls | Hardware-free training and tool validation before touching a vehicle |
| opendbc | comma.ai's open DBC repository for production vehicles | Reference decodes for supported models; a learning index, never assumed correct for a specific vehicle without validation |
| SavvyCAN | Open-source CAN analysis application (QT) with reverse-engineering features (sniffer, fuzzing, graphing) | Signal RE visualization |
| CANable / CANtact / PCAN / ValueCAN-class adapters | USB-CAN adapters; SocketCAN support varies by model and firmware (native SocketCAN vs slcand serial line discipline) | Physical bus connection; record the exact adapter and mode in the log |
| Oscilloscope (2-channel) and logic analyser | Differential CAN_H / CAN_L viewing; bit-rate and signal-integrity measurement | Bus identification and physical-layer faults |
| Multimeter | Resistance (approx. 60 ohm terminator check) and voltage checks | Bus identification without a transmitter |
| ChipWhisperer | Open-source fault-injection and side-channel platform (NewAE) | Only for explicitly scoped bench fault-injection evaluation |
| Ghidra / IDA Pro / Binary Ninja | General reverse-engineering platforms; TriCore / PowerPC / RH850 support varies by product and processor module | Firmware analysis in the reverse-engineering workstream |
| Bench power supply with current limiting | Adjustable supply, commonly 12 V nominal vehicle power with current limit and logging | Safe bench ECU power; current signature as a health signal |
| Battery support unit (in-vehicle work) | Maintains stable voltage during diagnostic / programming sessions | Prevents voltage-sag bricking and NRC 0x92 noise |

| Command pattern (documented can-utils behaviour) | Purpose |
|---|---|
| `ip link set vcan0 up` after `modprobe vcan` | Bring up a virtual CAN interface for ICSim / offline tool tests |
| `candump can0` / `candump -l can0` | Live capture / logged capture |
| `cansniffer can0` | Highlight bytes that change per ID during signal RE |
| `cansend can0 7DF#02010C0000000000` | Transmit one frame (example shape: functional OBD Service 01 PID 0C request padded to 8 bytes) |
| `canplayer -I capture.log` | Replay a candump log |

Commands are run in the terminal; every transmitted frame in an engagement is logged with the
command, the interface, the vehicle state, and the observed effect.

## Evidence & reporting
| Evidence type | Minimum content |
|---|---|
| Capture file | Interface, bit rate, adapter, vehicle / bench state, start time, ignition state; stored in candump log format or pcapng |
| Baseline capture | Taken before any transmission, labelled as baseline |
| ID census | Table of IDs, segment, period, DLC, source of attribution |
| Signal table / DBC | Per-signal evidence references; unvalidated signals marked as hypotheses |
| UDS service map | Per ECU: address pair, sessions, services by session, DIDs, DTCs, NRC map |
| Attempt log | Every transmitted frame or service: time, content, vehicle state, response, observed effect |
| Photographs | Bench wiring, connector pinning, ECU labels and part numbers |
| Firmware artefact record | Source route, hash of any extracted image, storage location per the firmware-handling rule (image itself handled per engagement terms) |

Report structure for every finding — Evidence -> Finding -> Path:

| Element | Content |
|---|---|
| Evidence | Capture excerpts, service-map rows, and attempt-log lines proving the behaviour |
| Finding | The control failure: missing authentication, missing segmentation, weak seed-key, unsigned update, and the preconditions |
| Path | Entry point (e.g., OBD port, dongle, infotainment) -> segment -> gateway behaviour -> target ECU -> service or signal -> vehicle effect |

| Finding field | Required content |
|---|---|
| Title | Names the ECU, the service or signal, and the missing control |
| Affected item | VIN range / part numbers / software versions evidenced (no extrapolation beyond evidence) |
| Preconditions | Physical access level, session, security level, vehicle state |
| Severity rationale | Safety, financial, operational, privacy impact in ISO/SAE 21434 terms, with safety argued from the actual function affected |
| Reproduction | Exact frames / service sequence from the attempt log |
| Remediation direction | Control-level fix: authenticate, segment, gate, sign, rate-limit |
| Retest criterion | The exact sequence that must now fail or be refused |

| Severity guide | Example |
|---|---|
| Critical | Unauthenticated programming path reachable from an externally exposed interface; or injection from an exposed segment producing a safety-function effect on the evidenced architecture |
| High | SecurityAccess with unlimited attempts and low-entropy seeds; write services (0x2E / 0x3D) available in extended session without security access |
| Medium | DID enumeration exposing sensitive configuration; DTC clearing and suppression available to any diagnostic client on the OBD port |
| Low | Verbose information disclosure (versions, serials) with no write path evidenced |
| Informational | Architecture observations (bus inventory, gateway presence) with no control failure proven |

## Defence notes
| Finding class | Defence |
|---|---|
| Unauthenticated CAN traffic | Accept the protocol reality (classic CAN has no authentication) and control reachability: segmentation, gateway filtering, and, on new designs, SecOC (AUTOSAR Secure Onboard Communication) message authentication for critical frames |
| OBD port exposure | Place legislated diagnostics behind a (secure) gateway; filter services and addresses; authenticate enhanced diagnostics |
| Weak SecurityAccess | Long, random, per-ECU-diversified seeds and keys; enforced attempt limits and delays (NRC 0x36 / 0x37 behaviour); algorithms and keys protected in an HSM / SHE; migrate to certificate-based Authentication (0x29) where the platform supports it |
| Write / programming abuse | Programming session plus security access plus signed downloads; monotonic version counters against rollback; programming refused in unsafe vehicle states |
| Gateway as a wire | Default-deny routing and diagnostic filtering at the gateway; per-service allowlists per source segment; gateway firmware signed |
| Signal spoofing effects | Plausibility and redundancy checks in receiving ECUs (cross-signal consistency), counters and checksums treated as integrity (not security) controls |
| Dongle / aftermarket bridge | Port-use guidance for fleets, gateway filtering that assumes a hostile OBD device, and monitoring for anomalous diagnostic activity |
| DTC / evidence suppression | Restrict 0x14 / 0x85 by session and security level; log clearing events |
| Firmware extraction | Readout protection enabled and verified, debug ports locked, upload service security-gated, fault-injection resistance evaluated for high-value ECUs |
| Whole-vehicle programme | ISO/SAE 21434 lifecycle with TARA per item; UN R155 CSMS and UN R156 SUMS as the regulatory frame; Auto ISAC information sharing and coordinated disclosure intake |

## Common mistakes
| Mistake | Why it fails |
|---|---|
| Transmitting before taking a baseline capture | No comparison point; every later claim is contestable |
| Guessing the bit rate by trial transmission | Wrong-rate nodes generate error frames and can disturb the bus; measure or use documented rates in listen-only mode first |
| Working on a moving vehicle or on public roads | Safety and legality failure; absolute prohibition in this skill |
| Programming without a battery support unit | Voltage sag bricks ECUs and manufactures NRC 0x92 noise |
| Reading NRC 0x78 as a failure | It is response-pending; the ECU is asking for P2* time |
| Treating a checksum / counter as a security control | They are integrity mechanisms; anyone who decodes them can reproduce them |
| Assuming the OBD port reaches the whole vehicle (or nothing) | Gateway placement varies by model and year; measure the reachability matrix |
| Assuming an ID means the same thing on every model or segment | Addressing and signal layouts are per-platform; validate on the item under test |
| Flooding a complete vehicle bus to "test robustness" | Can push ECUs bus-off and create real faults; fuzzing belongs on a bench |
| Enumerating DIDs by brute force on a fragile ECU without monitoring | Some ECUs fault or log excessively; monitor DTCs and state during enumeration |
| Ignoring functional-addressing NRC suppression | Concluding a service is absent because a functional probe was silent; re-probe physically |
| Extracting firmware with no handling agreement | The image is manufacturer IP and may contain fleet secrets; agree handling first |
| Reporting a Jeep-class result as if it applies to the tested vehicle | Historical exploits justify test design; findings require evidence on the item under test |
| Leaving the vehicle with new DTCs, a flat battery, or a changed configuration | Restore state, clear only test-induced artefacts with client agreement, and record the final health check (repeat the Phase 3 OBD baseline) |

## Deep dive: CAN XL and CANsec — the next generation on the bench

CAN XL is the third generation of the CAN data-link layer,
standardised in ISO 11898-1:2024 alongside Classical CAN
(CAN CC) and CAN FD. The CAN in Automation (CiA) CAN XL
specification series (CiA 610 and companions) defines the
protocol features around the standard.

| Property | CAN CC | CAN FD | CAN XL |
|---|---|---|---|
| Data field | 0–8 bytes | 0–64 bytes | 1–2048 bytes |
| Arbitration | 11/29-bit identifier | Same identifier space | 11-bit priority field, plus virtual CAN network ID (VCID) |
| Data-phase rate | Same as arbitration, to 1 Mbit/s | Commonly 2 or 5 Mbit/s | Designed for rates well above FD; transceiver-dependent |
| Content typing | None in the frame | None in the frame | Service data unit type (SDT) and acceptance field |
| Security add-on | None in the protocol | None in the protocol | CANsec add-on service (CiA 613-2): authenticated, optionally encrypted communication |

Assessment consequences:

- The 2048-byte payload ends the "one signal per frame"
  intuition. Ethernet tunnelling and service-oriented
  traffic can ride inside XL frames, so the assessor must
  decode the SDT and acceptance field before claiming to
  know what a frame carries.
- VCID segmentation is logical, not physical. Whether the
  gateway or switch enforcing VCID boundaries actually
  isolates them is a testable claim, in the same way CAN
  gateway filtering is.
- CANsec changes the injection calculus where it is
  deployed: authenticated frames reject the classic replay
  and spoofing tests, and the assessment shifts to key
  provisioning, VCID policy, and downgrade paths to
  unauthenticated CC/FD frames on the same segment.
- Mixed-generation segments are the realistic case. An XL
  node, FD nodes, and CC nodes can share a topology, and
  the weakest accepted frame format defines the real
  security boundary.

> **The principle:** A new frame format does not retire the old attack surface. The assessment question is always which formats the receiver still accepts, from which segment, under which authentication.

## Deep dive: SecOC in depth

AUTOSAR Secure Onboard Communication (SecOC) is the
standardised answer to unauthenticated CAN traffic. The
sender appends a truncated freshness value and a truncated
message authentication code (MAC) to the authentic payload;
the MAC is computed over the Data ID, the authentic
payload, and the complete freshness value, even though only
part of that value is transmitted. The receiver rebuilds
the full freshness value from its own state, recomputes
the MAC, and rejects frames that fail either check.

| Profile | MAC | Transmitted freshness | Transmitted MAC | Intended bus |
|---|---|---|---|---|
| Profile 1 (24Bit-CMAC-8Bit-FV) | CMAC-AES-128 | 8 bits | 24 bits | Classical CAN |
| Profile 2 (24Bit-CMAC-No-FV) | CMAC-AES-128 | None | 24 bits | Cases with no synchronised freshness |
| Profile 3 (JASPAR) | CMAC-AES-128 | 4 bits | 28 bits | Classical CAN, tight payloads |

What the assessor evaluates, beyond presence:

| Question | Why it decides the finding |
|---|---|
| Which PDUs are secured? | SecOC on comfort traffic while torque or braking PDUs stay plain is decoration |
| Key scope | One fleet-wide key means one extracted ECU compromises every vehicle |
| Key storage | Keys in readable flash fall to the firmware-extraction routes in this skill |
| Freshness recovery | Resynchronisation after reset or sleep is where replay windows reopen |
| Verification failure handling | A receiver that logs and still actuates has detection, not protection |
| Truncation budget | A 24-bit MAC is a deliberate bandwidth trade; attempt visibility and rate behaviour decide whether guessing is practical |
| Gateway translation | A gateway that strips SecOC and re-originates plain frames moves the trust boundary to the gateway |

SecOC authenticates; it does not encrypt. Payloads remain
readable to anyone on the segment, so confidentiality
claims for SecOC-protected traffic are a reporting error.

## Deep dive: XCP and calibration access

XCP (Universal Measurement and Calibration Protocol, ASAM
standard, successor to CCP) is the engineering protocol for
measuring and calibrating ECU internals: reading and
writing memory, flashing, and data acquisition (DAQ) of
internal variables. CaringCaribou ships an `xcp` module
with discovery, which is why XCP belongs in the enumeration
plan even on production-intent vehicles.

| XCP surface | Assessment note |
|---|---|
| Discovery | An ECU answering XCP CONNECT on a production vehicle is a finding until explained |
| Seed-and-key (GET_SEED / UNLOCK) | Same evaluation as UDS SecurityAccess: seed entropy, attempt limits, algorithm exposure |
| Memory read/write (UPLOAD / DOWNLOAD, SHORT_DOWNLOAD) | Direct memory access where unlocked; gating is the whole question |
| Programming commands | Flash erase/write through XCP bypasses the UDS programming path's controls if left enabled |
| DAQ lists | High-rate internal-variable streaming; data exposure and bus-load effects |

Production ECUs should ship with XCP disabled, locked, or
absent. Engineering samples, calibration builds, and
aftermarket tuning all blur that line, so the report states
the build identity evidenced on the item under test rather
than assuming production configuration.

## Deep dive: error confinement and bus-off as a denial-of-service surface

CAN error handling is a designed-in availability trade:
a node that keeps transmitting errors accumulates transmit
error counter (TEC) increments and eventually goes bus-off,
silencing itself to protect the bus. Published research on
bus-off attacks shows a synchronised attacker can drive a
victim ECU's TEC upward by corrupting its frames at the
right bit, forcing it off the bus without flooding.

For the assessor, the defensive reading matters more than
the attack mechanics:

- Bus-off is observable. Error frames, TEC progression
  where tooling exposes it, and a node disappearing from
  the ID census are the telemetry; a bench capture that
  shows none of these during active testing is evidence
  the test stayed inside safe bounds.
- Recovery behaviour is a design choice: automatic bus-off
  recovery, recovery only after ignition cycle, and
  application-level degradation (limp modes, fallback
  signals) produce very different safety outcomes from the
  same induced fault.
- Flooding tests belong on a bench for exactly this
  reason. On a complete vehicle, pushing ECUs bus-off
  creates real faults, stored DTCs, and possibly a vehicle
  that will not restart cleanly.
- Intrusion detection that watches error-frame rates and
  bus-off events catches the noisy end of this class;
  the synchronised, low-rate variant is why detection
  claims must state which attack shape they cover.

> [!WARNING]
> Never induce bus-off, error storms, or flooding on a complete vehicle outside a bench or a closed facility under a separate safety case. Availability testing on safety buses is safety testing.

## Deep dive: in-vehicle intrusion detection, assessed honestly

Vehicle IDS products and research systems generally combine
three detection families. Each has a known blind spot the
assessor should probe rather than take on faith.

| Family | Catches | Blind spot |
|---|---|---|
| ID and period allowlists | New IDs, flooding, gross period changes | Spoofed frames using a legitimate ID at the legitimate period |
| Payload plausibility | Out-of-range values, impossible transitions, counter/checksum breaks | In-range, well-formed lies from a compromised legitimate ECU |
| Sequence and timing models | Replay, injection fights, diagnostic sessions in odd states | Slow, low-rate manipulation inside learned variance |

Assessment method:

1. Establish the baseline capture first; every IDS claim
   is relative to what normal traffic on this item looks
   like.
2. On the bench, replay recorded traffic and confirm the
   IDS stays silent — false positives on legitimate
   replay predict alert fatigue in the fleet.
3. Inject one change at a time (new ID, changed period,
   modified payload with correct counter and checksum,
   diagnostic session) and record which family fires,
   with what latency, and where the alert goes.
4. Check the alert path end to end: a detection that never
   leaves the vehicle, or leaves only at next service, is
   a logging feature, not a response capability.
5. Map coverage to the finding paths in the report. An IDS
   that cannot see the OBD-to-safety-bus path does not
   mitigate a gateway finding on that path.

## Deep dive: OTA and update architecture review

Over-the-air update is where UN Regulation No. 156 (SUMS)
meets the bench. The assessor reviews the update path as
an attack path: whoever can write firmware owns the ECU.

| Review item | Evidence to demand |
|---|---|
| Package signature | Algorithm, key custody, verification point (download, install, or boot) |
| Rollback protection | Monotonic version counters, and whether they survive the programming path |
| Target binding | Package bound to vehicle/ECU identity, or installable across the fleet |
| Failure recovery | Interrupted update leaves a bootable ECU or a brick; A/B partitions or recovery bootloader |
| Delta updates | Delta applied to a verified base image, not to whatever is in flash |
| Campaign control | Who can authorise a campaign, staged rollout, halt criteria |
| Audit trail | RXSWIN / software-version identification recorded per UN R156 expectations |

The Jeep Cherokee case remains the canonical lesson in
miniature: the path ran through an externally connected
head unit to a gateway chip whose firmware could be
reflashed without signature verification. Every element of
that sentence — external interface, gateway position,
unsigned reflash — is a checklist line on a modern item.

## Deep dive: telematics, dongles, and keyless entry — survey boundaries

Three surfaces sit at the edge of this skill's scope and
are surveyed, not assumed:

- Telematics and infotainment units are externally
  connected ECUs with bus access. The assessment records
  their bus segments, gateway position, and update path;
  deep exploitation of the unit itself belongs to the
  embedded and wireless skills.
- OBD dongles (insurance, fleet, tuning) are permanent
  bridges between a wireless interface and the diagnostic
  port. Gateway filtering must be evaluated assuming a
  hostile dongle, because the dongle's own security is
  rarely in the vehicle maker's control.
- Keyless entry and immobiliser systems are RF and
  cryptographic systems whose assessment is a separate
  specialism. This skill records their presence, their
  bus connection (which ECU grants start authorisation,
  and over which segment), and nothing more. Relay,
  cloning, or bypass work is outside this skill, and
  theft-enabling work is outside the authorization gate
  entirely.

## Lab practice on virtual CAN

Tooling and scripts are validated on a virtual bus before
they touch hardware. SocketCAN provides `vcan` interfaces;
python-can provides an in-process `virtual` interface that
needs no kernel module and is the right default for unit
tests of enumeration and decoding logic.

```bash
# Kernel virtual CAN for can-utils practice (Linux, root):
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set dev vcan0 up
candump vcan0 &
cansend vcan0 123#11223344
```

The same exchange in python-can, with a benign marker ID
and payload, runnable anywhere python-can is installed:

```python
#!/usr/bin/env python3
"""Virtual-bus smoke test: send one marker frame, read it back.

Uses python-can's in-process virtual interface; no hardware,
no vehicle, no kernel module. Two bus objects on the same
channel see each other's frames.
"""
import can


def main() -> int:
    sender = can.interface.Bus("lab-marker", interface="virtual")
    receiver = can.interface.Bus("lab-marker", interface="virtual")
    marker = can.Message(
        arbitration_id=0x123,
        data=[0x11, 0x22, 0x33, 0x44],
        is_extended_id=False,
    )
    sender.send(marker)
    received = receiver.recv(timeout=1.0)
    assert received is not None, "marker frame not received"
    assert received.arbitration_id == 0x123
    assert list(received.data) == [0x11, 0x22, 0x33, 0x44]
    print("virtual CAN marker round-trip OK")
    sender.shutdown()
    receiver.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

Bench rules that carry over from virtual to physical:

- A script that cannot state which interface it will open,
  and refuse unexpected ones, does not run against
  hardware. Interface name, bit rate, and listen-only
  state are printed and logged before any transmission.
- Listen-only is configured at the interface
  (`ip link set can0 type can bitrate 500000 listen-only on`)
  and verified, not assumed from the adapter's marketing.
  A normal-mode node acknowledges frames; on a two-node
  bench that acknowledgement may be the only reason the
  transmitter is not erroring, which changes what the
  capture proves.
- Every transmitted frame in a script carries a comment
  naming the test it belongs to, so the attempt log can be
  reconstructed from the script plus its output.

## Mapping findings to ISO/SAE 21434 and the Auto ISAC matrix

A finding that cannot be placed in the client's own
framework will not be fixed. Two mappings cover most
vehicle programmes:

| Finding class in this skill | ISO/SAE 21434 reading | Auto ISAC ATM reading |
|---|---|---|
| OBD port reaches safety ECUs | Item boundary and interface exposure in the TARA | Aftermarket / dealer equipment access as initial access |
| Weak SecurityAccess | Cybersecurity goal failure: diagnostic access control | ECU reprogramming for lateral movement |
| Unsigned gateway firmware | Update integrity goal; SUMS evidence gap | Firmware modification persistence |
| Plaintext signal spoofing path | Authenticity goal for the affected function | CAN message injection techniques |
| DTC clearing by any client | Evidence and monitoring goal | Defence evasion through diagnostic control |

The mapping is stated per finding, with the damage
scenario argued from the function actually affected —
safety, financial, operational, or privacy impact in
21434 terms — never copied from a historical exploit
against a different vehicle.

## Worked walkthrough

Scenario: a bench rig with one tester-owned ECU (or, for
tool validation, no ECU at all) and a question — does a
diagnostic client get a TesterPresent response, and can the
team prove it from a capture? Everything below runs on a
virtual bus first; the same steps move to the bench only
after the virtual run is clean.

**Step 1 — virtual bus up, baseline capture running.**

```bash
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set dev vcan0 up
candump -l vcan0 &
```

Expected: an empty log. That emptiness is the baseline;
any frame after this point is attributable to the test.

**Step 2 — simulate the ECU responder.** A python-can
virtual-bus responder answers TesterPresent
(`3E 00` on request ID `0x7E0`) with the positive response
(`7E 00` on `0x7E8`), ISO-TP single-frame PCI included.
This is a tester-owned marker service, not vehicle code.

```python
#!/usr/bin/env python3
"""Simulated bench ECU: answers UDS TesterPresent on a virtual bus."""
import can

REQ_ID, RESP_ID = 0x7E0, 0x7E8

def main() -> int:
    ecu = can.interface.Bus("bench-lab", interface="virtual")
    tester = can.interface.Bus("bench-lab", interface="virtual")
    # Tester sends: ISO-TP single frame, length 2, SID 0x3E, sub 0x00
    tester.send(can.Message(arbitration_id=REQ_ID,
                            data=[0x02, 0x3E, 0x00], is_extended_id=False))
    req = ecu.recv(timeout=1.0)
    assert req is not None and list(req.data) == [0x02, 0x3E, 0x00]
    # ECU replies: length 2, positive response SID 0x7E, sub 0x00
    ecu.send(can.Message(arbitration_id=RESP_ID,
                         data=[0x02, 0x7E, 0x00], is_extended_id=False))
    resp = tester.recv(timeout=1.0)
    assert resp is not None and resp.arbitration_id == RESP_ID
    assert list(resp.data) == [0x02, 0x7E, 0x00]
    print("TesterPresent round-trip OK: 7E0 02 3E 00 -> 7E8 02 7E 00")
    ecu.shutdown(); tester.shutdown()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

**Step 3 — the same exchange with can-utils** on `vcan0`,
watching the baseline capture fill:

```bash
cansend vcan0 7E0#023E00
# candump shows: vcan0  7E0   [3]  02 3E 00
# (no responder on vcan0 yet, so no 7E8 reply — the honest negative)
```

**Step 4 — move to the bench.** Adapter in listen-only
first, bit rate from documentation, baseline capture, then
one diagnostic probe, logged with vehicle/bench state:

```bash
sudo ip link set can0 type can bitrate 500000 listen-only on
sudo ip link set can0 up
candump -l can0            # baseline: ID census, no transmission
# Only after the authorization gate and safety case:
sudo ip link set can0 down
sudo ip link set can0 type can bitrate 500000 listen-only off
sudo ip link set can0 up
caringcaribou uds discovery -autoblacklist 10
caringcaribou uds services 0x7E0 0x7E8
```

**Step 5 — write the finding.** Evidence: capture file,
discovery output pairing request/response IDs, service map
row for `0x3E`. Finding: diagnostic reachability as
measured, with session state. Path: entry point (bench
harness / OBD port) to ECU to service, plus the retest
criterion — the same discovery run must return no pair
once gateway filtering is applied.

> [!CAUTION]
> The virtual and bench steps are the walkthrough. Transmitting the same frames on a complete, moving, or public-road vehicle is outside this skill, full stop.

## Self-check
- [ ] Authorization gate passed: target (VIN / bench), scope, and permission recorded before any transmission.
- [ ] Safety case in place: stationary / bench, no public-road testing, high-voltage precautions where relevant.
- [ ] Recovery plan and battery support confirmed before session or programming work.
- [ ] Baseline capture and OBD health baseline taken before active testing.
- [ ] Every transmitted frame / service logged with vehicle state and observed effect.
- [ ] Signal claims backed by prediction validation; hypotheses labelled as hypotheses.
- [ ] UDS maps record sessions, security levels, and NRCs per ECU, probed physically as well as functionally.
- [ ] SecurityAccess evaluation measured seed behaviour, attempt limits, and delays — not assumed.
- [ ] Gateway claims backed by a measured reachability matrix.
- [ ] Firmware work stayed on owned bench hardware and inside the firmware-handling agreement.
- [ ] Vehicle / bench restored; final health check matches the baseline or differences are reported.
- [ ] Every finding written as Evidence -> Finding -> Path with a retest criterion.
- Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
Standards and regulations (highest credibility — normative):

| Source | What it anchors |
|---|---|
| ISO 11898-1 / -2 / -3 (CAN data link and physical layers) and ISO 11898-1:2015 for CAN FD | Frame format, arbitration, error confinement, payload limits, electrical levels |
| ISO 15765-2 (ISO-TP) and ISO 15765-4 (OBD requirements on CAN) | Transport framing, flow control, addressing, legislated OBD on CAN |
| ISO 14229-1 and ISO 14229-2 (UDS) | Service identifiers, sessions, NRCs, timing (P2 / P2* / S3), SecurityAccess, Authentication (0x29 in the 2020 edition) |
| ISO 13400 (DoIP) | Diagnostics over IP and routing activation |
| ISO 17987 (LIN), ISO 17458 (FlexRay), ISO 15118 (charging communication) | Neighbouring-bus identification |
| SAE J1962 (diagnostic connector), SAE J1979 and J1979-2 (OBD services), SAE J1939 (heavy-vehicle network and PGNs), SAE J2534 (pass-thru) | Connector pinout, legislated services, heavy-vehicle addressing, dealer tooling |
| ISO/SAE 21434:2021 | Cybersecurity engineering, TARA, impact categories; supersedes SAE J3061 |
| UN Regulations No. 155 and No. 156 (UNECE WP.29, in force January 2021; EU application for new types July 2022, all new vehicles July 2024) | CSMS and SUMS type-approval frame |

Primary research (peer-reviewed or canonical conference work):

| Source | What it anchors |
|---|---|
| Koscher et al., Experimental Security Analysis of a Modern Automobile, IEEE Symposium on Security and Privacy 2010 | OBD-access effects, ECU reflashing via CAN on a production car |
| Checkoway et al., Comprehensive Experimental Analyses of Automotive Attack Surfaces, USENIX Security 2011 | Remote surfaces, pass-thru device compromise, media and telematics paths |
| Miller and Valasek, Adventures in Automotive Networks and Control Units, DEF CON 21 (2013) | Full CAN / UDS publication for Prius and Escape, diagnostic-mode effects |
| Miller and Valasek, A Survey of Remote Automotive Attack Surfaces, Black Hat USA 2014 | Cross-model attack-surface ranking method |
| Miller and Valasek, Remote Exploitation of an Unaltered Passenger Vehicle, 2015; NHTSA recall 15V-461 (approx. 1.4 million vehicles) | Uconnect-to-CAN-C path, V850 gateway reflash, recall record |
| Miller and Valasek, CAN Message Injection, 2016 | Diagnostic-message techniques against safety ECUs |
| Van den Herrewegen, Automotive Firmware Extraction and Analysis Techniques, PhD thesis, University of Birmingham, 2021 | Diagnostic download-to-RAM access-control bypass, generic CAN-only firmware readout, fault-injection bypass of readout protection, DST80 immobilizer analysis |
| Radu and Garcia, grey-box ECU fuzzing via control-flow-graph extraction (EffCAN) | Firmware-guided CAN fuzzing of production ECUs |
| Auto ISAC, Automotive Threat Matrix (ATM) | Technique framing incl. aftermarket / dealer equipment access and ECU reprogramming for lateral movement |

Tool documentation (behaviour claims only):

| Source | What it anchors |
|---|---|
| linux-can / can-utils project documentation | candump, cansend, cansniffer, canplayer behaviour |
| CaringCaribou project documentation and module help | Module list (dump, send, listener, fuzzer, uds, uds_fuzz, doip, xcp) and sub-command behaviour |
| SocketCAN kernel documentation | Interface model, listen-only mode, error-frame handling |
| python-can, udsoncan, and cantools documentation | Library behaviour for scripted CAN / UDS / DBC work |
| Craig Smith, The Car Hacker's Handbook (No Starch Press, 2016), and the ICSim project | CAN location methods (twisted pair, 2.5 V, 60 ohm), candump / Wireshark workflow, simulator-based learning |
| comma.ai opendbc repository | DBC format practice and per-model decode references (validated per vehicle before use) |

Contradictions resolved during research:

| Contradiction | Resolution |
|---|---|
| CAN FD payload quoted as 64 bytes in standards material vs "2048 bytes" in some comparison articles | 2048 bytes belongs to CAN XL, a different later protocol; CAN FD is 64 bytes maximum per ISO 11898-1:2015. Comparison content conflating the two is outdated / incorrect for FD |
| UDS edition differences: Authentication service 0x29 absent from older summaries | 0x29 was added in ISO 14229-1:2020; older service tables are incomplete, not wrong for their edition. This skill dates the claim |
| OBD mandate dates quoted variously (1996 / 2001 / 2004 / 2008) | All are real for different scopes: US OBD-II from model year 1996; EU petrol 2001 and diesel 2004 (EOBD); CAN as the mandated US OBD protocol from model year 2008 |
| "The OBD port is on the powertrain bus" vs "the OBD port is firewalled" | Both occur, by model and year (direct access on older designs; secure gateways on many post-2018 designs, e.g., FCA's Secure Gateway Module). This skill requires measuring reachability instead of assuming either |
| Seed-key described as "encryption" in vendor material | SecurityAccess is a challenge-response access control, not encryption of the bus; the bus remains plaintext. Terminology corrected throughout |

Cross-source synthesis applied (combinations, not new primitives): the NRC map from UDS
enumeration (ISO 14229-1) is used as the access-control fingerprint that orders the
SecurityAccess, write-service, and gateway tests, because field tooling (CaringCaribou) and the
research record agree that NRC behaviour reveals session and security design faster than
service presence alone; the gateway reachability matrix combines the Koscher / Checkoway /
Miller-Valasek entry-point taxonomy with ISO/SAE 21434 item-boundary thinking, so a finding is
always stated as a path across a boundary, never as a bus-local observation alone.


Verified primary links for the sources above:

- Linux kernel documentation, "SocketCAN - Controller Area
  Network" — socket API, interface model, error frames.
  https://docs.kernel.org/networking/can.html
- Linux kernel documentation, "ISO 15765-2 (ISO-TP)" —
  kernel ISO-TP stack and addressing modes.
  https://docs.kernel.org/networking/iso15765-2.html
- CAN in Automation (CiA), "CAN XL" — third-generation CAN,
  1–2048 byte data field, ISO 11898-1:2024, CiA 610 series.
  https://can-cia.org/can-knowledge/can-xl
- CaringCaribou documentation, "UDS - Unified Diagnostics
  Services" — discovery, services, security_seed, dump_dids
  modes and flags.
  https://github.com/CaringCaribou/caringcaribou/blob/master/documentation/uds.md
- python-can documentation, "Virtual" interface and "Bus"
  API — in-process virtual bus used for lab smoke tests.
  https://python-can.readthedocs.io/en/stable/interfaces/virtual.html
- AUTOSAR, Secure Onboard Communication (SecOC)
  specification (Classic Platform SWS SecOC; Foundation
  PRS SecOC) — MAC over Data ID, payload, and complete
  freshness value; Profiles 1–3. https://www.autosar.org/
- Koscher, K., et al., "Experimental Security Analysis of a
  Modern Automobile", IEEE Symposium on Security and
  Privacy, 2010. https://www.autosec.org/
- Checkoway, S., et al., "Comprehensive Experimental
  Analyses of Automotive Attack Surfaces", USENIX Security,
  2011. https://www.usenix.org/conference/usenix-security-11
- Auto ISAC, Automotive Threat Matrix (ATM) — technique
  framing for aftermarket/dealer access and ECU
  reprogramming. https://automotiveisac.com/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

vehicle-can-ecu - read a CAN capture like a tester.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/vehicle_can.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py vehicle-can --help
```

Sinopsis: `usage: vehicle_can [-h] [--evidence EVIDENCE] log`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py vehicle-can access.log
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py vehicle-can --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
