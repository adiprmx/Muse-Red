---
name: ot-ics-security
description: Assess operational technology and industrial control systems safely with passive-first discovery, Purdue segmentation review, and protocol exposure analysis for authorized engagements.
---
# OT / ICS Security
Passive-first assessment of industrial control environments without changing physical process state.

## Overview
Level: Operator

Operational technology (OT) controls physical processes: pumps, valves,
turbines, conveyors, chemical dosing, power distribution, and building
systems. Unlike enterprise IT, an error in OT can stop production, damage
equipment, harm people, or affect the environment. Security assessment
therefore follows different rules: observe first, read sparingly, and
never write to a controller unless a separately approved test plan says so.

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

No active step begins until the authorization gate is complete and
recorded. Passive collection from a client-provided mirror port also
requires written confirmation that the mirror is authorized.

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

Use tooling that favours observation over interaction. All active
tools are configured to the agreed rate limits before connection.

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

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
