---
name: ot-ics-security
description: Assess operational technology and industrial control systems safely with passive-first discovery, Purdue segmentation review, and protocol exposure analysis for authorized engagements.
---
# OT / ICS Security
Passive-first assessment of industrial control environments without changing physical process state.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Operational technology (OT) controls physical processes: pumps, valves,
turbines, conveyors, chemical dosing, power distribution, and building
systems. Unlike enterprise IT, an error in OT can stop production, damage
equipment, harm people, or affect the environment.

> **The principle:** Security assessment therefore follows different rules: observe first, read sparingly, and never write to a controller unless a separately approved test plan says so.

This skill covers supervisory control and data acquisition (SCADA),
distributed control systems (DCS), programmable logic controllers (PLC),
remote terminal units (RTU), human-machine interfaces (HMI), historians,
engineering workstations, and the networks that connect them.

Core principles:

- Safety outranks coverage. An untested area is a noted gap, not a risk
  taken against a live process.
- Passive-first. Mirrored traffic, exported configurations, and interviews
  answer most questions before any packet is sent to a controller.
- Read-only verification. Where active checks are approved, they use
  identification and read functions only, at low rate, inside a window.
- Process context matters. Every finding states what physical or
  operational effect the weakness could enable, not just a CVE number.
- Legacy is normal. Unpatchable controllers, flat networks, and shared
  accounts are common; recommendations must respect availability and
  vendor support constraints.

What this skill is not:

- It is not a licence to scan a production control network at IT speed.
- It is not a penetration test of safety-instrumented systems (SIS).
  SIS is reviewed from documents and network boundaries only.
- It is not process engineering. The assessor never tunes, downloads,
  or modifies control logic as part of a security assessment.

## When to use

Use this skill when the engagement includes any of the following:

| Trigger | Typical scope |
|---|---|
| Plant or utility security assessment | Full Purdue review, Levels 0-5 |
| New site commissioning review | Segmentation and remote access before go-live |
| IT/OT convergence project | Boundary firewall, DMZ, and data flows |
| Incident follow-up in OT | Exposure review around affected cells |
| Vendor remote support concern | Jump hosts, vendor VPN, always-on tunnels |
| Compliance mapping | IEC 62443, NIST SP 800-82 alignment evidence |
| Merger or acquisition diligence | OT footprint and unmanaged exposure |
| Historian or MES integration | Level 3 to Level 3.5 data paths |

Do not use this skill for:

- Pure enterprise IT networks with no control-system adjacency.
- Safety system functional testing, which belongs to process safety
  engineering under its own management-of-change process.
- Firmware exploitation work on live controllers; firmware is analysed
  offline from vendor images or exported backups only.
- Any target where the asset owner cannot confirm the process state
  and a safe test window.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** No active step begins until the authorization gate is complete and
> recorded. Passive collection from a client-provided mirror port also
> requires written confirmation that the mirror is authorized.

Record before any active step:

| Field | Must state |
|---|---|
| Target | Site name, plant areas, and cell/zone identifiers in scope |
| Scope | Networks, VLANs, IP ranges, and Purdue levels included |
| Exclusions | SIS networks, out-of-bounds plants, third-party operated cells |
| Permission | Named asset owner and operations approver, with signatures |
| Permitted methods | Passive only, read-only active, or named exceptions |
| Prohibited methods | Writes, downloads, scans, and tools expressly banned |
| Test windows | Dates, shifts, and production states allowed for active work |
| Rate limits | Maximum packets per second and concurrency for any probe |
| Stop conditions | Process alarms, operator instruction, or anomaly triggers |
| Emergency contact | Control room phone and escalation path, tested before start |
| Data handling | Where captures and configs are stored, encrypted, and deleted |

Authorization rules:

- Verbal approval is not enough for active checks against production
  controllers. Get it in writing, scoped to named devices.
- A corporate IT authorization does not automatically cover OT. The
  plant or asset owner must approve separately.
- Vendor-managed equipment needs the vendor contract position checked:
  some support agreements restrict third-party probing.
- If scope is ambiguous about whether a network segment is IT or OT,
  treat it as OT and apply the stricter rules until clarified.
- Any discovery of an unexpected path into a safety network stops
  active work on that path. Record it, report it, do not explore it.
- Re-confirm authorization after any scope change, incident, or change
  of operations approver.

## Workflow

```mermaid
flowchart LR
    A["1 · Engagement setup and safety briefing"] --> B["2 · Purdue mapping and architecture review"] --> C["3 · Passive asset discovery"] --> D["4 · Configuration and host review"] --> E["5 · Controlled read-only verification"] --> F["6 · Safety boundary review (documents only)"] --> G["7 · Analysis, reporting, and handover"]
```

### Phase 1 - Engagement setup and safety briefing

1. Complete the authorization gate above and file the record.
2. Meet operations: learn the process, current production state,
   planned maintenance windows, and known fragile devices.
3. Agree stop conditions and a single phrase that halts all testing.
4. Confirm the control room knows testing dates and the tester's
   contact details.
5. Inventory provided materials: network diagrams, asset lists,
   firewall rulesets, vendor documentation, prior assessments.
6. Set up segregated analysis storage; captures may contain process
   data and are handled as sensitive.

Exit criteria: written authorization, named approver, agreed windows,
and a tested escalation contact.

### Phase 2 - Purdue mapping and architecture review

1. Sketch Levels 0 to 5 from diagrams, then validate against evidence.
2. Identify zones and conduits: which networks exist, what separates
   them, and what traffic is allowed across each boundary.
3. Mark the OT DMZ (Level 3.5) and every path between enterprise IT
   and operations.
4. Locate remote access entry points: VPN concentrators, jump hosts,
   vendor tunnels, cellular modems, and cloud connectors.
5. Flag single points of failure and single points of compromise,
   such as one firewall or one shared jump host for all cells.
6. Record discrepancies between documented and observed architecture.

Exit criteria: a validated zone-and-conduit map with every cross-level
path listed, including undocumented ones found later.

### Phase 3 - Passive asset discovery

1. Obtain traffic from SPAN ports, network taps, or existing packet
   brokers; never reconfigure production switches without approval.
2. Parse captures with industrial protocol dissectors to build the
   asset inventory: device, role, firmware hints, conversation pairs.
3. Harvest passive sources: historian tag lists, engineering project
   files, DHCP and DNS logs from OT servers, switch MAC tables
   provided by the network team.
4. Identify unknown or unmanaged devices: consumer routers, rogue
   wireless access points, forgotten test laptops, cellular gateways.
5. Build a protocol baseline: which protocols run where, between
   which hosts, and in which direction.
6. Note cleartext and unauthenticated protocols as observations at
   this stage, not yet as verified findings.

Exit criteria: an evidence-backed asset inventory and protocol map
with confidence levels per asset.

### Phase 4 - Configuration and host review

1. Review firewall rulesets offline: any-any rules, stale vendor
   rules, direct IT-to-Level-2 paths, and management interfaces
   reachable from enterprise networks.
2. Review engineering workstations: patch state, application control,
   removable media policy, project file storage, shared accounts.
3. Review HMIs: operating system age, auto-logon, kiosk escapes,
   USB handling, and whether the HMI can browse or run other tools.
4. Review historians: database exposure, service accounts, replication
   to IT, web interfaces, and default or shared credentials recorded
   as observations for controlled verification.
5. Review backup and recovery: controller program backups, golden
   images, restore test evidence, and offline copies.
6. Review account hygiene: shared operator accounts, vendor accounts
   left enabled, password age, and remote access MFA coverage.

Exit criteria: configuration findings drafted with file, rule, or
setting references for each claim.

### Phase 5 - Controlled read-only verification

Only where Phase 1 authorization explicitly permits it.

1. Select a small device sample per protocol and per vendor.
2. Use identification functions only: device identity, module lists,
   firmware version reads, and equivalent read-only diagnostics.
3. Probe at the agreed low rate, one device at a time, inside the
   agreed window, with operations aware and watching.
4. Stop immediately on any unexpected response, latency change,
   operator report, or process alarm, whether related or not.
5. Verify exposure claims: an open port alone is an observation;
   a successful read-only identity response is verification.
6. Never issue write, download, start, stop, reset, or mode-change
   functions. Never change a setpoint, coil, register, or tag.
7. Log every active probe with timestamp, source, target, function,
   and response, so operations can correlate any later anomaly.

Exit criteria: each verified finding has a probe log entry; anything
not verified is labelled as an unverified observation.

### Phase 6 - Safety boundary review (documents only)

1. Confirm from diagrams and firewall evidence whether SIS networks
   are physically or logically separated from basic process control.
2. Review any documented data flow out of the safety network; it
   should be read-only, ideally through a unidirectional gateway.
3. Check that engineering access to safety controllers follows a
   separate, stricter path than ordinary PLC engineering access.
4. Review bypass and override management procedures on paper.
5. Do not scan, ping, probe, or authenticate to any SIS component.
6. Report boundary weaknesses as architecture findings with the
   evidence being the diagram, ruleset, or observed IT-side path.

Exit criteria: SIS boundary position stated from documents and
network evidence only, with no SIS interaction in any log.

### Phase 7 - Analysis, reporting, and handover

1. Convert observations into findings using Evidence, Finding, Path.
2. Rate severity with process impact: safety, environmental,
   production, and quality consequences considered separately.
3. Prioritize compensating controls where patching is impossible:
   segmentation, allowlisting, monitoring, and procedural controls.
4. Walk findings through with operations before final issue; correct
   process misunderstandings at this stage, not after publication.
5. Agree retest criteria: what evidence will close each finding.
6. Delete or archive captures and configs per the data handling
   record, and confirm deletion to the client.

## Techniques

### Purdue levels and what to check at each

| Level | Contents | Review focus |
|---|---|---|
| Level 0 | Sensors, actuators, field devices | Physical access, loop integrity notes |
| Level 1 | PLCs, RTUs, IEDs, safety controllers | Protocol exposure, mode switches, firmware |
| Level 2 | HMIs, engineering workstations | Host hardening, accounts, project files |
| Level 3 | Historians, MES, operations servers | Data flows, patching, AV/application control |
| Level 3.5 | OT DMZ, patch and AV relays, jump hosts | Boundary rules, brokered access only |
| Level 4 | Enterprise IT, email, internet | No direct paths below Level 3.5 |
| Level 5 | Corporate networks, cloud services | Vendor and cloud connector governance |

### Industrial protocol exposure

| Protocol | Port | Security properties | Read-only check | Edge cases |
|---|---|---|---|---|
| Modbus TCP | 502 | No authentication, no encryption | Device identification read | Some gateways answer for many slaves |
| Modbus RTU over TCP | 502, vendor | Serial bridging, no auth | Identify gateway only | Probing can stall serial buses; extra caution |
| DNP3 | 20000 | Optional Secure Authentication, often off | Banner and link status observation | Unsolicited responses can flood masters |
| Siemens S7 | 102 | Legacy S7 lacks auth; S7 Plus improves it | CPU identity read where approved | Stop functions exist; never use mode controls |
| EtherNet/IP CIP | 44818 | No auth by default; CIP Security optional | Identity object read | Implicit messaging is UDP 2222, observe only |
| OPC DA | DCOM dynamic | DCOM hardening rarely done | Host and service review | Port ranges make firewall review messy |
| OPC UA | 4840 | Certificates and signing when configured | Endpoint and security policy listing | Anonymous sessions often left enabled |
| BACnet | 47808 UDP | No auth in classic deployments | Passive observation preferred | Broadcast behaviour; avoid active who-is storms |
| PROFINET | Layer 2 / UDP | DCP allows device naming and IP set | Passive only on production segments | DCP set operations change device state; banned |
| IEC 60870-5-104 | 2404 | No auth by default | Passive observation, gateway review | Start/stop data transfer commands exist; banned |
| IEC 61850 MMS | 102 | Authentication rarely enforced | Substation gateway review | GOOSE is Layer 2 multicast; observe only |
| MQTT / Sparkplug | 1883, 8883 | Depends on broker configuration | Broker auth and TLS review | OT data leaking to IT brokers is common |
| Vendor proprietary | Varies | Often undocumented | Vendor documentation plus passive parse | Assume write functions exist; identify only |

### Passive discovery methods ranked by safety

| Method | Risk to process | Yield | Notes |
|---|---|---|---|
| Existing historian tag export | None | Medium | Shows configured points, not rogue devices |
| SPAN or tap capture, 24-72h | None | High | Captures shift patterns and polling cycles |
| Engineering project file review | None | High | Reveals controllers never seen on the wire |
| Switch table export by network team | None | Medium | Confirms physical attachment points |
| Firewall log review | None | Medium | Shows denied and allowed cross-zone flows |
| Low-rate identity reads | Low | High | Phase 5 only, sampled, windowed, logged |
| Broadcast discovery protocols | Medium | Medium | Avoid on production; use in lab or outage only |
| Full port scanning | High | Medium | Not used on production OT; lab mirrors only |

### Remote access path review

| Path type | Good pattern | Red flags |
|---|---|---|
| Vendor VPN | Per-vendor accounts, MFA, time-boxed, via jump host | Shared account, always on, lands at Level 2 |
| Jump host | Hardened, recorded, application allowlist | Dual-homed, internet browsing, file sharing |
| Cellular modem | Private APN, inbound blocked, monitored | Public IP, default password, undocumented |
| Cloud connector | Outbound only, certificate pinned, scoped topics | Inbound control enabled by default |
| Remote desktop tool | Approved, proxied, session logged | Consumer tools installed by operators |
| Serial / dial-up | Removed or callback with authentication | Legacy modem answering on a plant line |

### Engineering workstation and HMI checks

| Check | Why it matters | Evidence source |
|---|---|---|
| Project files on local disk | Logic theft and offline tampering prep | File listing, backup comparison |
| Engineering software versions | Known exploitation frameworks target them | Installed program inventory |
| USB and removable media control | Primary malware bridge into OT | Policy plus endpoint configuration |
| Shared engineering password | One leak exposes every controller | Account review with operations |
| HMI auto-logon | Anyone at the panel operates as operator | Host configuration review |
| Internet or email on Level 2/3 hosts | Direct malware delivery path | Proxy and firewall logs |
| Application allowlisting | Blocks commodity malware on fixed-function hosts | Policy state, not just product presence |
| Backup of controller programs | Recovery and tamper comparison baseline | Backup catalogue and restore test record |

### Historian and data layer checks

| Check | Failure pattern |
|---|---|
| Database listener reachable from IT | Direct queries bypass the DMZ design |
| Replication account privileges | IT-side compromise writes back into OT |
| Web reporting interface | Default credentials, no TLS, broad data exposure |
| Tag data sensitivity | Recipe, batch, and production data undervalued |
| Time synchronization source | Unauthenticated NTP undermines logs and sequence of events |

### Segmentation failure patterns

| Pattern | Consequence |
|---|---|
| Flat Level 2/3 network across all cells | One HMI compromise reaches every PLC |
| Dual-homed historian or jump host | Firewall bypass by design |
| IT-managed switch inside OT with trunk to IT | Quiet boundary erosion |
| Temporary outage rules left permanent | Maintenance windows become standing holes |
| Wireless bridged into control VLAN | Uncontrolled physical-layer entry |
| Safety and control on shared switches | SIS isolation claim fails on inspection |

## Tooling

> [!TIP]
> Use tooling that favours observation over interaction. All active
> tools are configured to the agreed rate limits before connection.

| Task | Tooling | Configuration notes |
|---|---|---|
| Packet capture | Terminal with tcpdump or a dedicated sensor | Capture on the mirror, never inline |
| Protocol analysis | Wireshark with industrial dissectors in the terminal workflow | Decode Modbus, DNP3, S7, CIP, OPC UA |
| Capture triage | Terminal utilities such as tshark, capinfos, and Zeek with OT parsers | Summarize conversations before deep reads |
| Asset inventory | Spreadsheet or database built from passive evidence | One row per asset, confidence field required |
| Firewall review | Vendor ruleset exports read offline in the terminal | Never edit rules from the assessment seat |
| Vulnerability mapping | Vendor advisories and CVE data reviewed in the browser | Map by exact firmware, not product family |
| Read-only verification | Vendor engineering software in read mode, or a protocol client limited to identity functions | Disable write functions where the tool allows |
| Proxy and web review | Burp via Burp MCP for historian web interfaces and OT DMZ web consoles | Scope locked to the web target; no controller protocols through Burp |
| Documentation | Terminal text tools and diagramming in the browser | Keep the zone map versioned with the report |

Tooling rules:

- No high-rate scanner profiles on production OT networks. If a
  scanner is used at all, it runs against a lab replica or during an
  outage, under its own written approval.
- Prefer vendor-native read functions over generic exploit frameworks.
  Frameworks may bundle write and disruption modules; if one is used
  for identification, disable or exclude everything except the
  identification function and record that choice.
- Keep a tool log: tool, version, settings, target set, and operator.
  Reproducibility matters when operations question a result.
- REA-style offline analysis applies to exported controller programs
  and firmware images: compare logic versions, look for undocumented
  changes, and check embedded credentials in configuration exports.

## Deep dive: Modbus/TCP

Modbus was designed by Modicon in 1979 for serial communication between
a supervisory device and field controllers. Modbus/TCP (port 502)
encapsulates the same application protocol data unit inside a Modbus
Application Protocol (MBAP) header over TCP. There is no authentication,
no encryption, and no integrity protection in the classic specification
published by the Modbus Organization. Any host that can open a TCP
connection to port 502 and format a valid frame can issue any function
the server implements. Modbus Security, a TLS-wrapped variant on port
802 with role-based access control, exists but remains rare in installed
bases assessed in the field.

### Frame structure

| Field | Size | Notes |
|---|---|---|
| Transaction identifier | 2 bytes | Echoed by the server; clients increment it |
| Protocol identifier | 2 bytes | Always 0x0000 for Modbus |
| Length | 2 bytes | Bytes following, including unit identifier |
| Unit identifier | 1 byte | Slave address; 255 or 0 for direct TCP devices, gateway-routed otherwise |
| Function code | 1 byte | High bit set (function + 0x80) signals an exception response |
| Data | Variable | Address, quantity, byte count, and values per function |

### Function codes that matter in assessment

| Code | Name | Class | Assessment relevance |
|---|---|---|---|
| 0x01 | Read Coils | Read | Maps discrete outputs; a read baseline |
| 0x02 | Read Discrete Inputs | Read | Maps discrete inputs |
| 0x03 | Read Holding Registers | Read | Most common read; setpoints and process values often live here |
| 0x04 | Read Input Registers | Read | Analogue input values |
| 0x05 | Write Single Coil | Write | Forces one discrete output; banned outside an approved write test |
| 0x06 | Write Single Register | Write | Changes one holding register; banned as above |
| 0x07 | Read Exception Status | Read | Legacy diagnostics |
| 0x08 | Diagnostics | Diagnostics | Subfunction 0x00 is loopback; some devices expose counters |
| 0x0B | Get Comm Event Counter | Read | Communications health |
| 0x0F | Write Multiple Coils | Write | Batch discrete manipulation |
| 0x10 | Write Multiple Registers | Write | Batch register manipulation |
| 0x11 | Report Slave ID | Read | Device identification on serial gateways |
| 0x14 | Read File Record | Read | File and recipe access on some controllers |
| 0x15 | Write File Record | Write | File manipulation |
| 0x16 | Mask Write Register | Write | Read-modify-write a register via AND/OR masks |
| 0x17 | Read/Write Multiple Registers | Mixed | Write occurs before read in the same transaction |
| 0x2B / 0x0E | Read Device Identification (MEI 14) | Read | Vendor, product code, firmware revision objects |

Exception codes returned by servers: 0x01 illegal function, 0x02 illegal
data address, 0x03 illegal data value, 0x04 server device failure,
0x06 server device busy, 0x0B gateway target failed to respond. A server
that returns illegal function for writes but answers reads is still
fully readable; a server that returns no exception and silently drops
frames is often behind a protocol-aware firewall, which is itself a
useful observation.

### Coil and register manipulation, stated precisely

Coils (0xxxx references), discrete inputs (1xxxx), input registers
(3xxxx), and holding registers (4xxxx) are the classic one-based data
model; the protocol itself carries zero-based addresses on the wire.
Confusing the two offsets by one is a common cause of assessors reading
the wrong point and reporting the wrong process meaning. Always record
both the wire address and the data-model reference in notes, and confirm
the mapping against the controller program or tag database before
attributing a process value to a register.

Because there is no session and no credential, the only controls that
limit Modbus writes in a real plant are network reachability, conduit
firewall rules that filter by function code, and any application-level
interlocks inside the controller logic itself. An assessor proves risk
with reads (function codes 0x01-0x04 and MEI 0x2B) and describes the
write path; the assessor does not demonstrate it on production.

### Passive and read-only verification

```bash
# Conversations and function-code mix from a mirror capture
tshark -r plant-a-day2.pcap -Y "modbus" -T fields \
  -e ip.src -e ip.dst -e modbus.func_code | sort | uniq -c | sort -nr

# Device identification only, against one approved lab target.
# No script-args: modbus-discover stops at the first responding slave
# ID by default. Do NOT pass modbus-discover.aggressive=false hoping
# to disable it — NSE returns the string "false", which is truthy in
# Lua, so any value at all switches the script to aggressive mode
# (it then probes every slave ID 1-246).
nmap -Pn -p 502 --script modbus-discover 192.168.90.41

# Read holding registers 1-10 once (-1 = poll only once) with mbpoll
# against a lab replica; -r is a 1-based reference by default
mbpoll -m tcp -a 1 -r 1 -c 10 -t 4 -o 1.0 -1 192.168.90.41
```

`plcscan` (the community Modbus and S7 scanner) can fingerprint Modbus
devices, but its default behaviour probes more aggressively than a
sampled identity read; if it is used at all, restrict it to a single
named lab target and record the version and arguments in the tool log.

What to record for a Modbus finding: server address and unit IDs seen,
function codes observed in normal traffic (especially any writes from
unexpected sources), device identification objects, register ranges
polled by the legitimate master, and whether any non-master host is
network-reachable to port 502.

## Deep dive: DNP3

Distributed Network Protocol 3 (IEEE 1815, port 20000 TCP and UDP) is
dominant in electric utility and water SCADA in North America and is
common elsewhere. A master (control centre) polls outstations (RTUs and
IEDs). DNP3 organises data into objects: binary inputs (Group 1),
binary outputs (Group 10), counters (Group 20), analogue inputs
(Group 30), analogue outputs (Group 40), time (Group 50), files
(Group 70), and internal indications carried in every response.

### Operations an assessor must recognise

| Function | Code | Risk note |
|---|---|---|
| Read | 0x01 | Normal polling |
| Write | 0x02 | Writes time, files, and other objects |
| Select | 0x03 | First half of select-before-operate control |
| Operate | 0x04 | Second half; completes a control action |
| Direct Operate | 0x05 | Control without select; also 0x06 with no acknowledgement |
| Cold Restart | 0x0D | Restarts the outstation application |
| Warm Restart | 0x0E | Partial restart |
| Enable Unsolicited | 0x14 | Turns on spontaneous reporting for a class |
| Disable Unsolicited | 0x15 | Turns it off |
| Assign Class | 0x16 | Reassigns points between event classes 1-3 |
| Delay Measurement | 0x17 | Used for time synchronisation |
| Record Current Time | 0x18 | Time write |
| Open/Close/Delete File | 0x19-0x1C | File transfer surface |
| Freeze functions via object qualifiers | Various | Freeze counters (Group 21 frozen counters result) |

Freeze, restart, and file functions are the reason DNP3 verification
stays passive on production: a malformed or merely unwelcome frame can
change outstation state even when the assessor intended only a read.
Unsolicited responses deserve specific attention in captures: an
outstation that can initiate traffic to its master inverts the usual
poll-response assumption used by firewall rules, and a spoofed master
address can solicit a flood that exhausts a serial or low-bandwidth
link.

### DNP3 Secure Authentication (SAv5 and SAv6)

Secure Authentication adds challenge-response authentication based on
HMAC (SAv5, using SHA-256 in current practice) and, in SAv6, AES-GMAC
options and improved key management. Key concepts for review:

- Aggressive mode: the outstation includes an HMAC on critical responses
  without waiting for a challenge, reducing round trips on slow links.
- Update keys: session keys are derived from long-term update keys;
  review how update keys are provisioned and whether the default or
  vendor sample keys were ever changed.
- Authority: IEEE 1815 defines a DNP3 authority for key distribution;
  many deployments instead share one key across all outstations, which
  collapses the value of authentication to possession of that one key.
- Adoption reality: SAv5 is frequently licensed, supported, and left
  disabled. Record it as supported-but-off with firmware evidence, not
  as a generic protocol weakness.

```bash
# DNP3 link and application function summary from a capture
tshark -r substation.pcap -Y "dnp3" -T fields \
  -e ip.src -e ip.dst -e dnp3.al.func | sort | uniq -c

# Wireshark display filter for control functions only
tshark -r substation.pcap -Y "dnp3.al.func==5 || dnp3.al.func==3"
```

Review questions: which outstations answer a second master address,
are unsolicited responses enabled and to which destination, is Secure
Authentication enabled and per-outstation keyed, and do serial DNP3
links pass through terminal servers that expose them to IP networks.

## Deep dive: S7comm and S7comm-plus

Siemens SIMATIC communication runs over ISO-on-TCP (RFC 1006, COTP over
TCP port 102). Classic S7comm serves S7-300 and S7-400 controllers;
S7comm-plus serves S7-1200 and S7-1500 with a different, session-based
protocol that adds integrity protection and, with current firmware,
TLS-based secure communication. Treating "S7" as one protocol is a
reporting error: the protections, and therefore the findings, differ
by family and firmware.

### Classic S7comm structure

An S7comm job request carries a parameter part and a data part. The
header includes a protocol identifier (0x32), a ROSCTR message type
(0x01 job, 0x03 acknowledgement-data, 0x07 user data), a PDU reference,
and parameter and data lengths. Functions assessed most often:

| Function | Parameter code | Meaning |
|---|---|---|
| Setup communication | 0xF0 | Negotiates PDU size |
| Read Var | 0x04 | Reads data blocks, inputs, outputs, memory, timers, counters |
| Write Var | 0x05 | Writes the same areas; the write primitive behind logic-adjacent attacks |
| PLC control (user data) | SZL and control subfunctions | Start, stop, and mode operations |
| PLC stop | 0x29 (control) | Transitions the CPU to STOP |
| PLC start | 0x28 (control) | Cold or warm start requests |
| List blocks / block info | 0x05 / user data | Enumerates OB, FB, FC, DB, SDB, SFC, SFB blocks |
| Download / upload block | 0x1A-0x1F family | Transfers logic blocks to or from the CPU |
| Read SZL | 0x00 0x44 user data | System status list: module identification, diagnostics, component state |

SZL reads are the safe verification primitive: SZL-ID 0x0011 returns
module identification, 0x001C returns component identification including
firmware, and diagnostic SZL IDs expose buffer contents that can leak
topology. Reading SZL is still an active probe and needs the Phase 5
window; it is not a passive technique.

### Protection levels and passwords

Classic S7 CPUs define protection levels: level 1 (no protection, key
switch position governs), level 2 (write protection, password for
writes), and level 3 (read and write protection). The legacy password
mechanism is weak by modern standards and the password is recoverable
from project files and from certain memory reads on unprotected CPUs;
report the configured level and whether the password is shared across
the fleet, rather than attempting any password recovery on production.
On S7-1200/1500, review instead: access level (full, read-only, HMI,
no access), PUT/GET communication enablement (a legacy compatibility
switch that reopens classic unauthenticated access when enabled),
web server enablement, and whether secure communication certificates
are actually validated by engineering clients.

STOP and RUN transitions, block download, and memory reset functions
exist in the same protocol family as identity reads. Naming them in a
report explains impact; invoking them is outside any read-only mandate.

```bash
# Identity-only S7 check against one approved target
nmap -Pn -p 102 --script s7-info 192.168.90.52

# Offline capture triage for S7 function mix
tshark -r cell3.pcap -Y "s7comm" -T fields \
  -e ip.dst -e s7comm.param.func | sort | uniq -c
```

`s7scan` and the `snap7` library are the usual lab tooling; Snap7 client
code in a lab can perform `GetCpuInfo` and `ReadSZL` equivalents of the
identity reads above. Keep such code in the lab, pointed at replicas.

## Deep dive: BACnet

BACnet (ASHRAE 135, UDP 47808 by default) serves building automation:
HVAC, lighting, access-adjacent systems, and increasingly the plant
utilities (chillers, air handlers, compressed air) that production
depends on. Classic BACnet/IP has no authentication or encryption.
BACnet/SC (Secure Connect) adds TLS over WebSocket with device
certificates and is the modernisation path to check for.

Discovery is broadcast by design. A Who-Is service asks devices to
answer with I-Am; Who-Has and I-Have do the same for objects. On a
routed BACnet/IP network, BBMDs (BACnet Broadcast Management Devices)
and foreign device registrations forward broadcasts between subnets,
which means discovery traffic, and any attacker who reaches one
segment, can learn the device population of many segments.

| Service | Confirmed? | Assessment relevance |
|---|---|---|
| Who-Is / I-Am | Unconfirmed | Device enumeration; also the safe passive signal in captures |
| ReadProperty / ReadPropertyMultiple | Confirmed | Object lists, present values, device object properties |
| WriteProperty | Confirmed | Changes setpoints and present values; the write risk |
| ReinitializeDevice | Confirmed | Warm or cold restart with a password field that is often empty or default |
| DeviceCommunicationControl | Confirmed | Can silence a device's communication for a duration |
| SubscribeCOV | Confirmed | Change-of-value subscriptions reveal live points |
| AtomicReadFile / AtomicWriteFile | Confirmed | File objects on controllers and routers |

Assessment posture: passive observation first, because an active Who-Is
is a broadcast storm by design and some fragile controllers handle
broadcast load badly. In a lab or an approved outage window, a single
bounded discovery is defensible:

```bash
# Lab-only BACnet discovery with the Python bacpypes3 stack
# Run against an isolated lab VLAN, never a production BAS segment.
# bacpypes3 opens an interactive console; whois is a console command,
# not a command-line argument.
python3 -m bacpypes3 --address 192.168.95.10/24
# At the bacpypes3 prompt, send the Who-Is to the lab range:
#   whois 192.168.95.0/24

# Passive: BACnet services present in an existing capture
tshark -r bas.pcap -Y "bacnet" -T fields \
  -e ip.src -e bacapp.confirmed_service | sort | uniq -c
```

Record device instances, vendor identifiers, whether WriteProperty
appears from non-supervisory sources, BBMD and foreign device tables,
and any BACnet router bridging to MS/TP segments that reach field
controllers. Building systems are frequently owned by facilities rather
than plant OT, which makes ownership and patch responsibility itself a
finding when nobody claims the network.

## Deep dive: OPC UA

OPC Unified Architecture (IEC 62541, TCP 4840 by default) is the modern
interoperability layer between controllers, SCADA, historians, and MES.
Unlike OPC Classic (DA, HDA, A&E over DCOM), OPC UA is platform-neutral
and has security designed in. Whether that security is switched on is
the assessment question.

### Security modes, policies, and sessions

| Element | Options | What to verify |
|---|---|---|
| Message security mode | None, Sign, SignAndEncrypt | `None` still common inside cells; flag it at zone boundaries |
| Security policy | None, Basic256Sha256, Aes128_Sha256_RsaOaep, Aes256_Sha256_RsaPss | Deprecated Basic128Rsa15 and Basic256 indicate old stacks |
| User token | Anonymous, username/password, X.509 certificate | Anonymous enabled on a server reachable from Level 3 is a finding |
| Application certificates | Self-signed or CA-issued, trust lists per endpoint | Rejected-certificate folders, manual trust steps, expiry handling |
| Session behaviour | Timeouts, subscriptions, monitored items | Long-lived sessions from IT-side clients into OT servers |

Certificate handling is where OPC UA deployments fail quietly. Servers
keep trusted, rejected, and issuer certificate stores; operators under
time pressure drag certificates from rejected to trusted without
verifying fingerprints, which converts PKI into a filing exercise.
Review: who can write to the server trust list, whether client
certificates are per-application or shared fleet-wide, whether expired
certificates still authenticate, and whether discovery servers (LDS)
are exposed beyond the cell.

Endpoint discovery itself is a legitimate read-only check: the
`GetEndpoints` service is intentionally available before a secure
channel exists, so listing endpoints and their stated policies verifies
configuration without authenticating.

```bash
# List endpoints and security policies with the python-opcua client
# uaexpert is the Unified Automation GUI equivalent for interactive review
python3 -c "
from opcua import Client
c = Client('opc.tcp://192.168.90.60:4840')
for ep in c.connect_and_get_server_endpoints():
    print(ep.EndpointUrl, ep.SecurityMode, ep.SecurityPolicyUri)
"

# Passive: OPC UA secure channel and session services in a capture
tshark -r mes.pcap -Y "opcua" -T fields \
  -e ip.src -e ip.dst -e opcua.service | sort | uniq -c | head -40
```

Also review address-space exposure: a server that publishes writable
nodes for setpoints to any authenticated session has moved the control
boundary into its user management. Note writable nodes, method calls
exposed (some servers expose start/stop methods), and file transfer
objects where present.

## Deep dive: EtherNet/IP and CIP

EtherNet/IP carries the Common Industrial Protocol (CIP) over Ethernet.
Explicit messaging uses TCP 44818; implicit (I/O) messaging uses UDP
2222 and is observed, never generated, by an assessor. Rockwell
Automation controllers are the most common targets, but CIP is a
multi-vendor ODVA standard.

Session and object model essentials:

- Encapsulation commands include Register Session (0x65), List Identity
  (0x63), List Services (0x04), and Send RR Data (0x6F) which carries
  CIP requests inside a connected or unconnected (UCMM) exchange.
- The Identity Object (Class 0x01, Instance 1) exposes vendor ID,
  device type, product code, revision, serial number, and product name
  via the Get_Attributes_All (0x01) and Get_Attribute_Single (0x0E)
  services. This is the standard read-only verification target.
- Other review-relevant classes: Message Router (0x02), Connection
  Manager (0x06), Port Object (0xF4), TCP/IP Interface Object (0xF5,
  whose attributes include interface configuration that some services
  can set), and vendor-specific objects documented per product.
- CIP Security adds TLS/DTLS profiles and device certificates; as with
  OPC UA, verify enablement rather than assuming the logo implies it.

```bash
# Identity read via the Nmap enip-info script (single approved target)
nmap -Pn -p 44818 --script enip-info 192.168.90.70

# Lab identity read with the Python cpppo library (its EtherNet/IP
# client module; there is no cpppo.server.enip.list_identity module)
python3 -m cpppo.server.enip.client --list-identity -a 192.168.90.70

# Passive implicit-messaging census: who talks I/O to whom
tshark -r cell1.pcap -Y "udp.port==2222" -T fields \
  -e ip.src -e ip.dst | sort | uniq -c | sort -nr | head -30
```

Forward Open (Connection Manager service 0x54/0x5B) establishes the
connections implicit messaging rides on; seeing Forward Open attempts
from hosts that are not controllers or I/O owners is an anomaly worth
a finding. Record also any CIP routing across the DMZ: EtherNet/IP
should terminate inside the cell, and a routed explicit-messaging path
from Level 3 or above to controllers is a segmentation finding even
when every individual read looks benign.

## Deep dive: PROFINET and DCP

PROFINET IO runs largely at Layer 2 with EtherType 0x8892 for cyclic
real-time traffic, which means it does not route and its security
boundary is the switched segment itself. The Discovery and Configuration
Protocol (DCP) operates in the same layer and provides device
identification and configuration services that predate any concept of
authentication.

DCP services to recognise in captures and switch-port evidence:

| Service | Effect | Posture |
|---|---|---|
| Identify (IdentifyAll via multicast) | Devices answer with name, type, IP parameters | Passive observation of responses is safe and rich |
| Get | Reads a property block | Read-only |
| Set: device name | Renames a device; breaks name-based startup if abused | State-changing; never issue on production |
| Set: IP parameters | Reassigns address, mask, gateway | State-changing; never issue |
| Set: reset to factory | Returns device to defaults | Disruptive; never issue |
| Set: signal (LED flash) | Flashes device LED for physical location | Benign in a lab; still an active write on site |

Because PROFINET startup is name-based, a renamed or readdressed device
fails to be adopted by its controller and the cell stops. The finding
is therefore architectural: DCP reaches every switch port in the cell,
there is no credential to steal or require, and the mitigations are
port security, DCP filtering available on managed industrial switches
(read-only DCP profiles), and physical cabinet control. PROFINET
Security (Classes 1-3 in the PI specification, adding integrity,
authentication, and confidentiality extensions) is the roadmap item to
check in vendor roadmaps, not a control to assume present.

Assessment is passive: capture Identify responses to build the device
list, read switch configurations for DCP handling, and confirm that
engineering access to PROFINET segments is not bridged from office
wireless or a routed engineering VLAN.

## Deep dive: IEC 60870-5-104

IEC 60870-5-104 (port 2404) telecontrol is widespread in European and
Asian power systems. It runs over TCP with an APCI frame format:
start byte 0x68, length, and control fields distinguishing I-frames
(numbered information), S-frames (supervisory acknowledgement), and
U-frames (unnumbered control: STARTDT, STOPDT, TESTFR).

STARTDT act/con starts data transfer after connection; until it is
issued, application data does not flow. That handshake detail matters
for firewall and IDS design and for understanding captures.

Application service data units (ASDUs) carry a type identification,
cause of transmission, common address, and information object address.
Types an assessor must recognise:

| Type ID | Meaning | Class |
|---|---|---|
| 1 | Single-point information | Monitor |
| 9 / 11 / 13 | Measured values (normalised, scaled, short float) | Monitor |
| 30-36 | Timestamped status and measurements | Monitor |
| 45 | Single command | Control |
| 46 | Double command | Control |
| 47 | Regulating step command | Control |
| 48-50 | Setpoint commands (normalised, scaled, float) | Control |
| 70 | End of initialisation | System |
| 100 | General interrogation | System |
| 101 | Counter interrogation | System |
| 102 | Read command | System |
| 103 | Clock synchronisation | System |
| 104 | Test command | System |

Classic IEC 104 has no authentication or encryption. IEC 62351-3
(TLS profiles) and 62351-5 (application authentication) define the
secured variants; as with DNP3 SAv5, check enablement and key handling
rather than crediting the standard. Verification posture mirrors DNP3:
passive capture analysis, gateway and front-end configuration review,
and no test ASDUs to production outstations. A general interrogation
(Type 100) from an unexpected source address is a high-signal detection
idea because legitimate interrogations come only from known masters
after STARTDT.

## Deep dive: IEC 61850 MMS and GOOSE

IEC 61850 governs substation automation. Three communication services
dominate assessment conversations:

- MMS (Manufacturing Message Specification, ISO 9506 over TCP 102,
  again RFC 1006) is the client-server protocol between station-level
  systems and intelligent electronic devices (IEDs) for reporting,
  control, settings, and file transfer (protection settings and
  disturbance records live here).
- GOOSE (Generic Object Oriented Substation Event) is Layer 2 multicast
  (EtherType 0x88B8) carrying fast, repeated state changes such as trip
  and interlocking signals. It is not routed, not encrypted in classic
  deployments, and trusted by design within the substation LAN.
- Sampled Values (SV, EtherType 0x88BA) streams digitised current and
  voltage from merging units to protection IEDs, also Layer 2 multicast.

Assessment consequences: MMS review resembles S7 review (identify the
IED, its logical devices and nodes from configuration, check whether
control models allow direct operate, review file services), while
GOOSE and SV review is purely architectural. Any device attached to
the substation LAN can publish GOOSE that subscribers will evaluate;
the controls are VLAN design, multicast filtering, physical access,
and monitoring for new publishers, unexpected dataset changes, and
state-number or sequence anomalies. IEC 62351-6 defines authentication
for GOOSE and SV; verify before crediting it.

Substation configuration language (SCL) files (.scd, .icd, .cid) are
the engineering artefacts to request: they enumerate IEDs, datasets,
GOOSE control blocks, and subscribers, and comparing the SCL against
captured GOOSE traffic exposes undocumented publishers and subscribers
without sending a single frame.

```bash
# GOOSE publishers and datasets from a substation capture
tshark -r substation-lan.pcap -Y "goose" -T fields \
  -e eth.src -e goose.gocbRef -e goose.datSet | sort | uniq -c

# MMS associations by client and server
tshark -r station.pcap -Y "mms" -T fields \
  -e ip.src -e ip.dst | sort | uniq -c
```

## Purdue-model attack paths per level

Findings gain weight when the path is walked level by level. The paths
below are synthesis patterns seen across published incident reporting
(CISA advisories, Dragos and Mandiant incident write-ups) and are the
routes to test defensively in diagrams and rulesets, not routes to
execute against production.

### Entry at Level 4/5 to Level 3.5

- Spear phishing or credential theft yields an enterprise foothold;
  the attacker inventories IT assets and discovers the OT DMZ jump
  host, historian mirror, or patch relay because IT documentation
  describes OT connections in detail.
- Internet-facing remote access (VPN without MFA, exposed RDP,
  vendor remote-support tools) lands directly in the DMZ or, in poor
  designs, at Level 3 or Level 2.
- A compromised software update or vendor laptop bridges the boundary
  physically, bypassing every network control.

Defensive checkpoints: MFA and named accounts on every DMZ entry,
jump-host session recording, no IT-to-Level-3 routing except through
brokered services, and egress control on DMZ hosts.

### Level 3.5 to Level 3

- The jump host becomes the attack platform: stored credentials,
  saved RDP files, and engineering software already installed there
  provide everything needed to reach operations servers.
- The historian mirror's replication account, if it holds write-back
  privileges or a reusable domain credential, converts an IT-side
  database compromise into an OT-side foothold.
- Patch and antivirus relays that pull from IT and push to OT become
  a trusted delivery channel if the relay itself is dual-homed or
  its content is not signature-verified.

### Level 3 to Level 2

- Historian and MES servers hold service accounts that HMIs and
  engineering workstations also trust; one server compromise yields
  interactive logons across the operations LAN.
- File shares carrying project files, recipes, and HMI projects are
  writable from Level 3, so tampering there executes later at Level 2
  when an operator or engineer opens the project.
- OPC DA/DCOM and database listeners expose broad RPC surfaces that
  are rarely constrained between Level 3 servers and Level 2 hosts.

### Level 2 to Level 1

- The engineering workstation is the decisive asset: it holds the
  engineering software, the project files, and network reachability
  to controllers, and controllers generally trust its protocol
  operations completely.
- An HMI that can reach controller protocols (many can, through the
  same drivers used for polling) turns an operator-panel compromise
  into direct controller access.
- Shared controller passwords and protection levels set to the lowest
  value remove the last speed bump between network access and logic
  or setpoint change.

### Level 1 to Level 0

- With controller access, the process itself is the target: setpoint
  and output manipulation, logic changes that alter interlocks, or
  mode changes that stop the CPU. Impact depends on process design,
  independent alarms, and whether safety systems are truly separate.
- Even read-only access at this level has value to an attacker:
  polling reveals process state for timing a physical effect or for
  extortion based on production knowledge.

For each level transition in a report, name the evidence that the path
exists (rule, account, observed traffic), the control that should break
it, and the detection that would reveal its use. A path asserted
without a transition-by-transition evidence chain is an opinion, and
should be labelled as such.

## Engineering workstation compromise and project-file tampering

The engineering workstation (EWS) concentrates trust: vendor software
with controller-level authority, project files that define control
logic, and often the only sanctioned path to Level 1. Public incident
reporting (the 2015 and 2016 Ukraine power events, the TRITON
campaign's use of a Triconex engineering environment, and multiple
CISA advisories on engineering software) consistently routes through
this asset class.

### What to review per platform

| Platform | Vendor | Artefacts to inventory |
|---|---|---|
| TIA Portal / STEP 7 | Siemens | .ap* project folders, global libraries, PLC tag tables, HMI projects, project archives (.zap*) |
| Studio 5000 / RSLogix 5000 | Rockwell Automation | .ACD files, .L5X exports, FactoryTalk directory configuration, controller firmware files |
| EcoStruxure Control Expert (Unity Pro) | Schneider Electric | .STU/.STA project files, .XEF exports, DTM libraries |
| GX Works / MELSOFT | Mitsubishi Electric | Project folders, parameter files |
| Sysmac Studio | Omron | Project files, EtherNet/IP configuration |
| CODESYS Development System | CODESYS Group (many OEMs) | .project and .projectarchive files, library repositories |

### Tampering patterns to hunt for

- Logic differences between the project on the EWS, the backup on the
  file server, and the logic actually running in the controller. Any
  pair that disagrees without a management-of-change record is a
  finding regardless of intent.
- Project files modified outside maintenance windows, by accounts that
  do not normally engineer, or on workstations that do not normally
  hold that project.
- Library poisoning: modified or unsigned add-on instructions (AOIs in
  Studio 5000), function block libraries (TIA global libraries), or
  CODESYS libraries, which then propagate into every project that uses
  them.
- Engineering software plug-ins, DTMs, and communication drivers
  installed from removable media or download folders rather than the
  managed software repository.
- Stored controller passwords and connection secrets inside project
  files, spreadsheets on the desktop, or the engineering software's
  own credential cache.

### Controls that fit

Application allowlisting tuned for engineering software, project files
on a versioned server with check-in/check-out rather than local disks,
hash inventories of released projects, USB device control with a
scanning kiosk for vendor media, separate engineering accounts from
operator accounts, and an EWS build that cannot browse the internet or
read email. Where the vendor supports it, project signing and compare
functions (TIA Portal project comparison, Studio 5000 Logix Designer
compare tool) should be part of the change process, not forensic
afterthoughts.

## PLC logic upload, download, and logic-diff analysis

Logic comparison is the highest-value offline technique in this skill:
it detects tampering, drift, and undocumented change without touching
the process, provided the upload itself is authorised and windowed.

### Terminology discipline

- Upload: controller to engineering software. Reads the running logic.
  Still an active session; on some platforms it can disturb
  communications if misused, so it belongs in a window.
- Download: engineering software to controller. Changes the running
  logic. Never performed as part of a security assessment.
- Online change / test mode: platform-specific partial edits. Also
  never performed in assessment work.

### Logic-diff workflow

1. Obtain the released project of record and its hash from the change
   system; if no hash exists, hash it on receipt and record that the
   baseline itself is unverified.
2. In the approved window, upload logic from the controller with the
   vendor tool in a fresh, empty project so no local content can be
   mistaken for controller content.
3. Export both versions to a comparable form where the platform allows
   it: .L5X for Logix, TIA comparison reports, .XEF for Control Expert,
   or structured text exports for CODESYS.
4. Compare semantically, not byte-wise: rung and network changes,
   added or removed instructions, changed constants and presets,
   altered alarm limits, modified I/O mapping, and differences in
   data block initial values.
5. Triage each difference against change records. Explained differences
   reveal documentation drift; unexplained differences are findings
   with the diff itself as evidence.
6. Record controller metadata alongside the diff: firmware, mode switch
   position (RUN versus REMOTE versus PROGRAM on Logix controllers;
   key switch on Siemens), and whether memory cards or onboard storage
   hold a second copy of the program.

Tools: vendor compare utilities first; `git` for exported text forms
(L5X is XML and diffs usefully once pretty-printed); generic XML and
text diffing for exports. A minimal lab pattern for L5X triage:

```bash
# Pretty-print and diff two L5X exports from a Logix project
xmllint --format line-a.L5X > /tmp/a.xml
xmllint --format line-b.L5X > /tmp/b.xml
diff -u /tmp/a.xml /tmp/b.xml | grep -E "^[+-]" | grep -iE "preset|constant|tag|program|rung" | head -60
```

Report logic findings with the specific block, network or rung, the
old and new behaviour in operator language, and the change-record
position. Never attach a full controller program to a report; excerpts
sufficient to prove the difference are the evidence standard.

## Historian attacks: OSIsoft PI and the data layer

The historian is both a target and a bridge. OSIsoft PI (now AVEVA PI
System) is the most common deployment; GE eDNA, AspenTech IP21, and
vendor DCS historians follow the same architecture and the same failure
patterns.

### Architecture an assessor must map

- PI Data Archive: the time-series store. The PI SDK and AF SDK listen
  by default on TCP 5450; PI API nodes and OPC interfaces feed it.
- PI Asset Framework (AF): asset models, analytics, and event frames,
  backed by SQL Server (PI AF SQL database) — a conventional IT
  database sitting in the middle of OT data flows.
- PI Interfaces and connectors: run on interface nodes close to the
  data sources, often with broad read access to controllers and, for
  some interface types, write capability for synchronisation.
- PI Vision and web services: the browser-facing layer most exposed to
  Level 3.5 and, in weak designs, to enterprise users directly.

### Failure patterns with evidence sources

| Pattern | Evidence |
|---|---|
| PI Data Archive reachable from enterprise VLANs on 5450 | Firewall ruleset plus capture of SDK traffic from IT addresses |
| Trust-based authentication left enabled | PI security configuration: IP-based trusts alongside or instead of Windows authentication and PI identities mapping |
| Interface node service account is domain admin or local admin everywhere | Account review across interface nodes and servers |
| PI Vision with default or shared accounts, no TLS | Web configuration review; Burp session against the DMZ replica only |
| AF SQL database accepting OT-irrelevant logins | SQL login list versus application need |
| Historian dual-homed between Level 3 and IT instead of mirrored through the DMZ | Interface list on the server, route table, capture showing both networks |
| Write-capable interfaces (for example synchronisation or output interfaces) with no change control | Interface configuration export |

The reporting point is consequence: historian compromise yields the
complete process record (useful for extortion and for planning a
physical attack), a credential and trust hub for lateral movement,
and, where trusts or write interfaces exist, a path back toward
control. Historian data integrity is also a safety-adjacent concern:
operators and engineers make decisions from trends, so silent data
manipulation belongs in the impact statement even without any
controller write.

## HMI and SCADA web interfaces

Modern HMIs and SCADA platforms increasingly serve web interfaces:
Ignition gateways (TCP 8088/8043 by default), FactoryTalk View SE and
ThinManager, AVEVA/Wonderware web clients, Siemens WinCC Unified and
WinCC WebNavigator, GE iFIX WebSpace, and countless embedded device web
servers on panels, drives, and gateways. These interfaces inherit web
vulnerabilities inside networks whose operators assume web risk does
not apply.

Review method, in order:

1. Inventory web listeners from passive captures and host reviews
   before browsing anything; embedded servers on Level 1 devices are
   reviewed from configuration and vendor documentation, not by
   active web testing against the device.
2. For DMZ and Level 3 web targets in scope, review with Burp in the
   normal web workflow: authentication strength, session handling,
   TLS configuration, default accounts per vendor documentation,
   role separation between view-only and control-capable users, and
   whether the web role can issue controls or only view displays.
3. Check the control question explicitly: many web HMIs can write
   setpoints and operate equipment. A view-only marketing description
   is not evidence; the role matrix in the product is.
4. Review gateway-specific hardening: Ignition gateway network and
   redundancy settings, designer access restrictions, project resource
   permissions, and whether the gateway can reach controller networks
   beyond its own cell.
5. Record firmware and runtime versions against vendor advisories;
   embedded web servers are the least patched component in most
   plants.

Red flags: HMI web interfaces reachable from the enterprise network,
control-capable roles protected by a four-digit PIN, auto-logon kiosk
browsers with saved credentials to other systems, and web servers on
controllers enabled by default and never inventoried.

## Safety instrumented systems: Triconex and why SIS is different

A safety instrumented system exists to bring the process to a safe
state when control fails or an operator makes an error: emergency
shutdown, burner management, fire and gas, high-integrity pressure
protection. Standards IEC 61511 and ISA 84 govern its lifecycle, and
safety integrity levels (SIL 1-4) quantify required reliability. The
security consequence is categorical: a compromised or merely disturbed
SIS removes the last independent layer of protection while leaving the
plant looking normal. That is why this skill, and CISA guidance, treat
SIS as a separate protection domain, not as another PLC family.

The reference platform is Schneider Electric Triconex (Tricon, Trident,
TriStation 1131 engineering software, communication over TriStation
protocol on UDP/TCP 1502 among other services). The 2017 TRITON/TRISIS
incident, documented by Mandiant and Dragos, remains the canonical
case: attackers reached a Triconex engineering workstation, used the
TriStation environment and a zero-day in controller firmware handling
to inject logic into safety controllers, and were stopped by a
controller fault that tripped the plant safely. Lessons that generalise
beyond Triconex:

- The SIS engineering workstation is as critical as the SIS controller;
  it must be separate from the BPCS engineering environment, separately
  credentialed, and ideally not permanently network-connected.
- Physical key switches matter: Tricon controllers must be in PROGRAM
  mode for logic changes, and plants that leave the key in PROGRAM
  surrender that control. Record key position from operations interview
  and site walk evidence, never by interacting with the controller.
- SIS network flows should be minimal and one-directional for data
  (read-only export to the historian through a unidirectional gateway
  is the reference pattern). Any IP reachability from BPCS or IT into
  the SIS zone is a critical architecture finding on document evidence
  alone.
- Other SIS platforms (HIMA, Yokogawa ProSafe-RS, Siemens F-systems
  integrated in S7, Honeywell Safety Manager) differ in integration:
  integrated BPCS/SIS products share engineering tools and sometimes
  networks by design, which raises the review burden on logical
  separation, role separation, and change control rather than lowering
  it.

Assessor conduct is fixed: no scanning, no authentication attempts, no
protocol interaction with SIS components, ever, under this skill.
Findings rest on diagrams, firewall rulesets, switch configurations
provided by the network team, procedures, and interviews. If evidence
suggests an SIS path is reachable from IT, the engagement stops on that
path, escalates the same day, and the report treats it as a critical
finding requiring the asset owner's safety review.

## Passive-first discovery doctrine and ICS-safe scanning

Passive-first is not caution theatre; it is how accurate OT inventories
are actually built, because controllers announce themselves constantly
through polling, and engineering artefacts describe what traffic cannot
show.

### The doctrine in sequence

1. Documents and diagrams, treated as hypotheses.
2. Exported configurations: firewall rulesets, switch tables, historian
   tag databases, engineering projects, backup catalogues.
3. Mirror traffic for at least one full production cycle (24-72 hours
   covers most shift and batch patterns) before concluding anything is
   absent.
4. Passive tooling against captures and live mirrors only.
5. Sampled, windowed, read-only active verification (Workflow Phase 5)
   for claims that passive evidence cannot settle.
6. Anything beyond step 5 is a different engagement with its own plan.

### Tooling that implements the doctrine

| Tool | Role | Safe use pattern |
|---|---|---|
| Wireshark / tshark | Protocol dissection (Modbus, DNP3, S7comm, CIP, GOOSE, MMS, OPC UA, BACnet dissectors ship upstream) | Offline capture analysis; display filters per deep-dive section |
| Zeek with ICS analyzers | Conversation and protocol logs at scale; the Zeek ICS package adds Modbus, DNP3, BACnet and other OT logs, and community packages extend S7 and EtherNet/IP coverage | Runs on mirror traffic on a sensor, never inline |
| GRASSMARLIN | Passive ICS network mapping (US government-developed, open source) | Ingests pcaps and builds logical/physical maps without transmitting |
| NetworkMiner | Passive asset and file extraction from pcaps | Offline analysis workstation |
| plcscan | Modbus and S7 fingerprinting | Lab or single-target approved use only; not a discovery sweep tool on production |
| s7scan / Snap7-based scripts | S7 enumeration | Same restriction as plcscan |
| Nmap ICS NSE scripts | `modbus-discover`, `s7-info`, `bacnet-info`, `enip-info` | Single-target, identity functions, agreed rate; script help documents each script's intrusiveness |
| Malcolm / Security Onion with OT parsers | Sensor stack combining Zeek, Suricata, and Arkime | Mirror-fed monitoring build, deployed with the client, not against it |

### ICS-safe scanning rules, when scanning is approved at all

- Lab replica first: run the exact command against the replica and
  watch the replica's behaviour before any production use is proposed.
- One host at a time, lowest effective rate (`--scan-delay` and
  `--max-rate` set explicitly in Nmap; timing template `-T2` or slower
  as a ceiling, not a target), inside the window, with an operator
  watching the process.
- No UDP sweeps of fragile segments, no broadcast discovery on
  production, no version-detection intensity raised above defaults
  without a lab result justifying it.
- A standing abort rule: any unexpected device behaviour ends active
  work for the day, not just for that host.

```bash
# Example of a bounded, logged, single-target Nmap verification run
nmap -Pn -T2 --max-rate 20 --scan-delay 200ms -p 102,502,44818 \
  --script s7-info,modbus-discover,enip-info \
  -oA /srv/evidence/probe-2026-05-14-cell3 192.168.90.52
```

## MITRE ATT&CK for ICS mapping

ATT&CK for ICS organises adversary behaviour against control systems
into tactics that mirror the enterprise matrix but with ICS-specific
techniques. Mapping findings and detection ideas to it gives operations
and security teams a shared vocabulary. Tactics in the current matrix:
Initial Access, Execution, Persistence, Privilege Escalation, Evasion,
Discovery, Lateral Movement, Collection, Command and Control, Inhibit
Response Function, Impair Process Control, and Impact.

| Assessment observation | ATT&CK for ICS technique |
|---|---|
| Vendor VPN without MFA into the DMZ | Initial Access: External Remote Services; Valid Accounts |
| Internet-facing HMI or gateway | Initial Access: Internet Accessible Device |
| Rogue cellular modem in a cabinet | Initial Access: Wireless Compromise / Remote Access Tools context |
| Engineering software executing a tampered project | Execution: Change Operating Mode context; Technique: Exploitation for Execution via project files maps to User Execution and Engineering Workstation compromise patterns in incident reporting |
| Modified controller logic with no change record | Impair Process Control: Modify Controller Tasking; Persistence via Module Firmware or System Firmware where applicable |
| Setpoint changed outside operating envelope | Impair Process Control: Manipulate I/O Image; Impact: Manipulation of Control |
| Alarm suppression or historian gaps during an event | Inhibit Response Function: Alarm Suppression; Block Reporting Message |
| Safety controller logic targeted | Inhibit Response Function: Modify Safety Instrumented System |
| Process data staged on the historian for exfiltration | Collection: Automated Collection; Point & Tag Identification |
| Attacker learns tags and points from project files | Collection: Point & Tag Identification; Discovery: Remote System Discovery |
| Spoofed GOOSE or DNP3 traffic | Impair Process Control: Spoof Reporting Message; Unauthorized Command Message |
| Controller stopped or outputs forced off | Impact: Loss of Control; Loss of Productivity and Revenue |
| Denial of view for operators | Impact: Loss of View |
| Denial of historian or safety availability | Impact: Loss of Safety; Denial of Control |

Use the mapping for two purposes only: naming the adversary behaviour a
finding enables, and checking detection coverage per tactic when
recommending monitoring. Do not inflate findings by attaching technique
IDs that the evidence does not support; an unmapped, well-evidenced
finding outranks a decorated one.

## Vendor advisory patterns

Vendor advisories (Siemens ProductCERT, Rockwell Automation security
advisories, Schneider Electric security notifications, and CISA ICS
advisories that aggregate them) repeat a recognisable set of root
causes. Knowing the pattern speeds triage: match the installed firmware
exactly, read the vendor's own severity and exploitability notes, and
check whether the advisory's preconditions exist in this plant.

| Recurring pattern | Typical vendor wording | Assessment action |
|---|---|---|
| Hardcoded or default credentials in devices, web servers, or services | "Credentials are embedded in the firmware" / "default account cannot be disabled" | Inventory affected models; verify account presence from configuration, not by logging in on production |
| Unsigned firmware or unsigned project/library files | "The device does not verify the authenticity of firmware updates" | Review update procedure and media handling; this is what makes supply-chain and EWS attacks practical |
| Update mechanism over plaintext HTTP or TFTP | "Updates are transferred without encryption or integrity checks" | Check the actual update path in captures and procedures |
| Unauthenticated protocol services (the deep-dive protocols above) | "Missing authentication for critical function" | Map to the conduit controls rather than expecting a patch |
| Web interface flaws: XSS, CSRF, path traversal, stack overflows in embedded servers | CVE clusters against the web component of a controller or panel | Treat embedded web as the patch priority for that device |
| Engineering software flaws: project-file parsing, DLL loading, library handling | Advisories against TIA Portal, Studio 5000, Control Expert workstation components | Patch the EWS like an IT asset; it is the highest-value workstation in the plant |
| Improper access control between integrated BPCS and SIS components | Joint vendor/CISA advisories | Escalate into the SIS boundary review |
| End-of-support components still in advisory scope | "No fix planned; apply compensating controls" | Record as a lifecycle finding with the vendor statement as evidence |

Advisory workflow: subscribe the engagement mailbox to CISA ICS
advisories and the three vendor feeds above for the engagement's
duration; build the device-to-advisory matrix from the passive
inventory (exact model and firmware, never family-level guesses);
and separate "patch exists and is installable in a normal outage"
from "compensating control is the realistic answer" in every row.

## Segmentation assessment: data diodes, jump hosts, historian mirroring

Segmentation claims are tested against artefacts, not interviews.

### Data diodes and unidirectional gateways

A true data diode enforces one-way flow in hardware (optical isolation
with no return path); unidirectional gateway products emulate the
pattern with a proxy pair and a one-way link. Review points:

- Confirm directionality from the product architecture and the cabling,
  not from a firewall rule someone calls a diode.
- Inventory what is replicated: historian tags, files, alarms, database
  tables. Over-replication (entire tag databases to IT) widens the
  information exposure even when control cannot flow back.
- Check the management plane: a diode whose proxies are managed from
  the IT side has an administrative path that deserves its own finding
  if it reaches OT-side components.
- Verify failure behaviour: what happens to operations visibility when
  the diode or its proxies fail, and whether staff have created a
  workaround path around it.

### Jump hosts

A jump host earns its place only if it is the sole interactive path.
Test: firewall rules should show interactive protocols (RDP 3389, SSH
22, VNC 5900, vendor remote tools) permitted to Level 3 and below only
from the jump host addresses; any other permitted source is a bypass
finding. Review the host itself for hardening, MFA integration, session
recording that someone actually reviews, clipboard and drive-mapping
policy, and whether it doubles as a file server or patch relay (role
mixing is the most common jump-host failure).

### Historian mirroring

The reference pattern is an OT historian at Level 3 replicating
outbound to a mirror historian in the DMZ, with enterprise users
querying only the mirror. Verify: replication is initiated from the OT
side, the mirror holds no credentials valid in OT, the replication
account cannot write back, and enterprise firewall rules permit user
access to the mirror only. A "mirror" that is actually the same server
with two network cards is a dual-homing finding, full stop.

### Conduit review checklist

For every conduit on the zone map, record: source and destination
zones, permitted protocols and ports from the ruleset (not the design
document), protocol-aware filtering where the protocol supports it
(function-code allowlists for Modbus, ASDU type filtering for IEC 104,
CIP service filtering where the firewall supports it), rule owner,
last review date, and logging destination. Stale, ownerless, and
any-any rules are findings in their own right.

## Incident response specifics unique to OT

OT incidents differ from IT incidents in ways that must be planned
before anyone is standing in a control room at 03:00.

- Process impact first: the first questions are what the process is
  doing now, whether it is in a safe state, and what operations needs,
  not which hosts are infected. IT-style containment (isolate
  everything, reimage broadly) can itself cause a process upset or
  remove operator view at the worst moment.
- Safe shutdown states are process-specific: some processes are safest
  running, some must be brought down in sequence, and some become
  hazardous if stopped abruptly (exothermic reactions, pressure
  systems, rotating equipment coast-down). The incident plan names the
  safe state per unit and who in operations declares it.
- Evidence is volatile and unusual: controller logic uploads, relay
  event records, historian data, and network captures may be the only
  evidence, and collecting them needs engineering tools and windows.
  Image IT-style hosts (EWS, historians, jump hosts) with normal
  forensic method; treat controllers as evidence sources to be read
  with vendor tools, not imaged.
- Recovery order matters: safety systems verified first, then control,
  then supervisory, then data services, with logic verified against
  known-good backups at each step. Restoring an EWS from backup before
  verifying its project files re-imports the problem.
- External reporting and regulators: utility and critical-infrastructure
  operators may have mandatory incident reporting (for example NERC CIP
  for North American bulk power, national CSIRT reporting duties, and
  insurer notification windows). The assessor's role is evidence
  quality and chronology, not regulatory interpretation.
- Communications discipline: one channel between the response team and
  the control room, agreed terminology, and no speculative attribution
  in writing while the event is live.

An assessment should leave the client with at least the skeleton of
this plan where none exists: contacts, safe-state references, evidence
collection order, logic verification steps, and the list of vendor
support agreements with their response terms.

## Evidence & reporting

Every finding follows Evidence -> Finding -> Path.

- Evidence: the concrete artefact. Capture file name and frame
  numbers, firewall rule identifiers, configuration excerpts,
  photographs of physical installations with permission, probe log
  entries, and document references with versions.
- Finding: the security statement the evidence proves, written so a
  reader can distinguish verified fact from assessor inference.
- Path: how an attacker or an accident could use the weakness, step
  by step across zones, ending at the process consequence.

Reporting requirements:

| Element | Standard |
|---|---|
| Asset inventory | Device, level, zone, firmware where known, confidence |
| Zone and conduit map | Every cross-level path, allowed protocols, owners |
| Finding severity | Safety, environment, production, quality scored separately |
| Process impact | Plain-language effect an operator would recognize |
| Verification state | Verified read-only, observed passively, or document-only |
| Remediation | Compensating control first where patching is unrealistic |
| Retest criteria | Exact evidence that would close the finding |
| Limitations | Untested areas and why, stated without apology |

Sample finding skeleton:

- Evidence: Firewall export FW-EDGE-OT, rule 47 permits TCP 502 from
  the enterprise VLAN to six Level 1 controllers; capture file
  plant-a-day2.pcap frames 88120-88134 show Modbus reads from an IT
  workstation address.
- Finding: The control network accepts an unauthenticated industrial
  protocol from the enterprise network, bypassing the OT DMZ and the
  jump host requirement. Verified passively; no test traffic was sent.
- Path: Compromise of any enterprise workstation allows direct
  protocol access to controllers. Because the protocol has no
  authentication, the same channel that reads values could, with
  write functions this assessment did not use, alter control values
  and disrupt the process.

Handling rules:

- Captures and configurations are client-sensitive: encrypt at rest,
  share through the agreed channel only, and delete per the record.
- Never include live credentials, full tag databases, or network
  details beyond what the finding needs.
- Report SIS observations to the named safety contact through the
  agreed channel, in the same timeframe as other critical findings.

## Defence notes

Recommendations that work in OT respect uptime, vendor support, and
the reality that many controllers cannot be patched or replaced soon.

| Weakness | Defence that fits OT |
|---|---|
| Flat networks | Zone and conduit segmentation per IEC 62443, brokered DMZ |
| Unauthenticated protocols | Conduit firewalls with protocol-aware allowlisting |
| Unpatchable controllers | Virtual patching at the conduit, strict source allowlists |
| Shared accounts | Named accounts on jump hosts, vaulted controller passwords |
| Vendor remote access | Time-boxed, MFA, recorded sessions, disabled by default |
| Removable media malware | Media scanning kiosk, allowlisting, port control |
| No monitoring | Passive OT-aware network monitoring on mirrors, not agents |
| Weak recovery | Offline program backups, restore drills, golden images |
| Legacy operating systems | Isolation, application allowlisting, no internet path |
| Safety boundary doubt | Unidirectional gateway for safety data, separate engineering path |

Defensive guidance for the report:

- Sequence fixes by risk reduction per outage: boundary and remote
  access fixes usually beat controller patching campaigns.
- State the operational cost of each recommendation honestly:
  outage required, vendor involvement, or operator retraining.
- Detection ideas should use data the plant already collects:
  historian alarms, firewall denies, and new-device observations
  from passive monitoring.
- Never recommend a control that requires stopping the process
  without flagging it as an outage-only change.

## Common mistakes

| Mistake | Why it hurts | Do instead |
|---|---|---|
| Scanning OT like IT | Fragile stacks crash under scan load | Passive first; sampled reads only |
| Probing the SIS to check isolation | Risks the last line of protection | Document and boundary review only |
| Writing a register to prove impact | Changes the physical process | Prove with reads; describe write risk |
| Testing outside the agreed window | Operators blindsided during upsets | Windows agreed with the control room |
| Trusting the network diagram | Diagrams drift from reality for years | Validate with captures and rule exports |
| Calling an open port a vulnerability | Ports are observations, not impact | Verify read-only, then write the path |
| Ignoring physical access | unlocked cabinets undo network controls | Include cabinets, ports, and mode keys |
| Recommending rip-and-replace | Plants cannot act on it | Compensating controls, phased roadmap |
| Storing captures on personal drives | Process data leaks quietly | Agreed encrypted storage and deletion |
| Reporting IT severity only | Misses safety and production impact | Score process consequences separately |
| Assuming backups exist | Untested backups fail at recovery time | Ask for restore test evidence |
| Leaving vendor accounts enabled | Standing external access into Level 2 | Time-box and review every account |

## Worked walkthrough

End-to-end passive assessment from a tester-owned capture: decode
Modbus/TCP frames out of a hex log, inventory who talks to whom
with which function codes, and prove a write path exists in the
traffic — without transmitting a single frame. This is the
passive-first doctrine executed literally.

> [!CAUTION]
> **Authorization gate.** Captures contain process data. The
> capture, its storage, and this analysis all sit inside the
> engagement record; the analysis itself sends nothing.

### Step 1 — Create the lab capture

Save as `make_capture.py`. It writes three frames as a hex log in
the shape a dissector export produces: an HMI polling registers,
an engineering station writing a setpoint, and a read of device
identification.

```python
import struct

def frame(tid, unit, pdu):
    return struct.pack(">HHHB", tid, 0, len(pdu) + 1, unit) + pdu

rows = [
    # HMI (10.10.1.10) polls holding registers on PLC (10.10.2.20)
    ("10.10.1.10", "10.10.2.20",
     frame(1, 1, bytes([0x03]) + struct.pack(">HH", 0, 4))),
    # Engineering station writes register 1 (setpoint-class)
    ("10.10.1.30", "10.10.2.20",
     frame(2, 1, bytes([0x06]) + struct.pack(">HH", 1, 0x01F4))),
    # HMI reads device identification (FC43/14)
    ("10.10.1.10", "10.10.2.20",
     frame(3, 1, bytes([0x2B, 0x0E, 0x01, 0x00]))),
]

with open("capture.hex", "w", encoding="utf-8") as fh:
    for src, dst, data in rows:
        fh.write(f"{src} {dst} {data.hex()}\n")
print(f"wrote {len(rows)} frames to capture.hex")
```

```bash
python3 make_capture.py
cat capture.hex
```

### Step 2 — Decode and inventory passively

Save as `analyse_capture.py`. It parses the MBAP header and PDU,
classifies each function code, and builds the talker/function
matrix the report needs.

```python
import struct
import sys
from collections import Counter

FUNCTIONS = {
    0x01: ("Read Coils", "read"),
    0x02: ("Read Discrete Inputs", "read"),
    0x03: ("Read Holding Registers", "read"),
    0x04: ("Read Input Registers", "read"),
    0x05: ("Write Single Coil", "write"),
    0x06: ("Write Single Register", "write"),
    0x0F: ("Write Multiple Coils", "write"),
    0x10: ("Write Multiple Registers", "write"),
    0x2B: ("Encapsulated Interface / Read Device ID", "diagnostic"),
}

def main(path):
    matrix = Counter()
    writes = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            src, dst, hexdata = line.split()
            data = bytes.fromhex(hexdata)
            tid, proto, length, unit = struct.unpack(">HHHB", data[:7])
            assert proto == 0 and length == len(data) - 6
            function = data[7]
            name, klass = FUNCTIONS.get(
                function, (f"FC{function}", "unknown"))
            matrix[(src, dst, name, klass)] += 1
            print(f"{src} -> {dst} unit={unit} {name} [{klass}]")
            if klass == "write":
                addr, value = struct.unpack(">HH", data[8:12])
                writes.append((src, dst, addr, value))
    print("\ntalker/function matrix:")
    for (src, dst, name, klass), n in sorted(matrix.items()):
        print(f"  {src} -> {dst}: {name} ({klass}) x{n}")
    print("\nwrite paths observed:")
    for src, dst, addr, value in writes:
        print(f"  {src} can write register {addr} on {dst} "
              f"(observed value {value:#06x})")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
```

```bash
python3 analyse_capture.py capture.hex
```

Expected: three decoded frames, the matrix showing the HMI as a
reader and the engineering station as the only writer, and the
write-path line naming register 1. No packet was sent to learn
any of it.

### Step 3 — Turn the matrix into assessment statements

| Observation | Statement it supports | Still unknown |
|---|---|---|
| HMI only reads | HMI compromise alone gives visibility | Whether HMI can be made to write |
| Eng station writes FC06 | Write path exists from that segment | Whether other hosts are blocked |
| FC43/14 answered | Device identity disclosed to readers | Firmware version detail in response |
| No TLS, port 502 shape | Cleartext, unauthenticated protocol | Gateway rules upstream |

The gap column drives the next authorised step — usually a
segmentation review or a lab write — instead of an improvised
probe against the controller.

### Step 4 — Finding and retest

| Stage | Content |
|---|---|
| Evidence | `capture.hex`, decoder output, matrix |
| Finding | Unauthenticated write function reachable from eng segment |
| Path | Reach segment → FC06 → setpoint register changed |

Retest criterion: a fresh passive capture after segmentation or
gateway allowlisting shows write functions only from the approved
engineering host, and the decoder matrix proves it.

## Self-check

- [ ] Authorization record complete: target, scope, exclusions,
      permission, windows, rate limits, and stop conditions filed.
- [ ] Operations and the control room briefed, with a tested
      escalation contact and an agreed halt phrase.
- [ ] Purdue zone and conduit map validated against evidence, not
      copied from an old diagram.
- [ ] Asset inventory built passive-first, with confidence levels.
- [ ] No write, download, mode-change, or setpoint function used
      on any controller at any point.
- [ ] No interaction of any kind with safety-instrumented systems;
      SIS conclusions rest on documents and boundary evidence only.
- [ ] Active verification, where approved, was read-only, sampled,
      low-rate, windowed, and fully logged.
- [ ] Engineering workstations, HMIs, historians, and remote access
      paths each reviewed and evidenced.
- [ ] Every finding follows Evidence -> Finding -> Path and states
      process impact in operator-recognizable language.
- [ ] Verification state labelled honestly: verified, observed, or
      document-only, with limitations listed.
- [ ] Captures and configurations stored, shared, and deleted per
      the data handling record.

## Sources & references

Primary standards and frameworks:

- NIST SP 800-82 Rev. 3, *Guide to Operational Technology (OT)
  Security* (NIST, 2023) — Purdue model usage, OT risk management,
  and security controls for control environments. https://csrc.nist.gov/pubs/sp/800/82/r3/final
- IEC 62443 series (ISA/IEC) — zones and conduits (62443-3-2),
  security levels, and component requirements (62443-4-2); the basis
  for the segmentation language used throughout this skill.
- IEC 61511 / ISA 84 — functional safety and the safety instrumented
  system lifecycle referenced in the SIS section.
- MITRE ATT&CK for ICS — technique and tactic names and IDs as
  published in the ATT&CK for ICS matrix. https://attack.mitre.org/techniques/ics/
- CISA Industrial Control Systems advisories and alerts
  (cisa.gov/ics) — including advisories on engineering workstation
  compromise, remote access, and vendor-specific vulnerabilities;
  also CISA's *Recommended Practice: Improving Industrial Control
  System Cybersecurity with Defense-in-Depth Strategies*. https://www.cisa.gov/news-events/ics-advisories

Protocol and vendor references:

- Modbus Organization, *Modbus Application Protocol Specification
  V1.1b3* and *Modbus over Serial Line Specification* — function
  codes, exception codes, and MEI device identification. https://www.modbus.org/file/secure/modbusprotocolspecification.pdf
- IEEE 1815-2012, *Standard for Electric Power Systems Communications
  — Distributed Network Protocol (DNP3)*, and the DNP Users Group
  Secure Authentication (SAv5/SAv6) specifications.
- Siemens SIMATIC documentation and ProductCERT advisories — S7comm
  and S7comm-plus behaviour, TIA Portal and STEP 7 project handling,
  CPU protection and access levels. https://support.industry.siemens.com
- Rockwell Automation security advisories and Studio 5000 / FactoryTalk
  documentation — CIP and EtherNet/IP behaviour, Identity Object
  usage, Logix controller modes. https://literature.rockwellautomation.com
- Schneider Electric security notifications and EcoStruxure Control
  Expert / Triconex (TriStation) documentation — Control Expert
  project formats and Triconex safety system handling.
- ODVA, *The CIP Networks Library* — EtherNet/IP adaptation of CIP,
  encapsulation commands, and CIP Security profiles.
- ASHRAE SSPC 135, *BACnet* (ANSI/ASHRAE 135) — services, BBMD and
  foreign device behaviour, and BACnet/SC.
- OPC Foundation, *OPC Unified Architecture Specification* (IEC 62541)
  — security modes, policies, certificate management, and discovery. https://reference.opcfoundation.org/specs/OPC-10000-2/4.7
- PROFIBUS & PROFINET International (PI), *PROFINET Specification*
  and DCP service definitions; PROFINET Security guidelines.
- IEC 60870-5-104 and IEC 62351 (parts 3 and 5) — telecontrol ASDU
  types and their security profiles.
- IEC 61850 series and IEC 62351-6 — MMS, GOOSE, and Sampled Values
  communication and their security extensions.
- AVEVA / OSIsoft PI System documentation — PI Data Archive, PI Asset
  Framework, PI Vision, interface nodes, and PI security (trusts and
  identities).

Tool documentation:

- Wireshark protocol reference and display filter documentation for
  the Modbus, DNP3, S7comm, CIP, GOOSE, MMS, OPC UA, and BACnet
  dissectors. https://www.wireshark.org/docs/dfref/m/modbus.html
- Nmap Scripting Engine documentation for `modbus-discover`,
  `s7-info`, `bacnet-info`, and `enip-info`. https://nmap.org/nsedoc/
- Zeek documentation and the Zeek ICS protocol analyzer packages
  (https://docs.zeek.org); GRASSMARLIN project documentation for passive
  ICS network mapping.

Incident reporting used for attack-path synthesis:

- Mandiant and Dragos public reporting on TRITON/TRISIS (2017) and
  the Ukraine power events (2015/2016), and subsequent CISA alerts
  summarising those incidents.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

ot-ics-security - Modbus and PLC exposure.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/ot_ics.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py ot-ics --help
```

Sinopsis: `usage: ot_ics [-h] --host HOST [--port PORT] [--unit UNIT] [--addr ADDR] [--count COUNT] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py ot-ics --host 10.0.0.5
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py ot-ics --evidence ./evidence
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
| `--unit UNIT` | — |
| `--addr ADDR` | — |
| `--count COUNT` | — |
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
