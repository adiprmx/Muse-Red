---
name: offensive-network-attacks
description: Layer 2 and Layer 3 network attack testing for authorized assessments: ARP, VLAN, routing, and protocol poisoning techniques to validate segmentation and control-plane protections on lab and owned networks.
---

# Layer 2/3 Network Attacks

> Systematic, authorized proof-of-concept testing for ARP, VLAN, routing, and protocol poisoning weaknesses that undermine segmentation and traffic integrity.

## Overview
Level: Operator

Layer 2 and Layer 3 attacks target the control plane and forwarding plane of a local
network rather than applications. Where an application flaw compromises one service,
a forwarding-plane flaw can compromise every conversation that crosses a segment:
name resolution, gateway discovery, inter-VLAN routing, and management traffic all
depend on protocols that were designed for cooperative environments and that, in
many deployments, still accept unauthenticated claims from any attached device.

This skill covers authorized testing only, at proof-of-concept level, on lab or
owned networks. The goal is to prove that an attacker positioned on a segment can
influence forwarding decisions, cross a segmentation boundary, or redirect traffic,
using the smallest demonstration that establishes the fact: a single poisoned cache
entry observed in a capture, one frame leaked across a VLAN boundary, one bogus
route accepted by a lab peer. It does not cover destructive flooding, production
denial of service, persistence, or exploitation of intercepted traffic beyond what
is needed to describe risk accurately.

Key concepts the tester must hold throughout:

- Trust assumption: the implicit belief a protocol places in announcements,
  replies, or advertisements that carry no authentication.
- Forwarding state: the mutable tables the attack changes: ARP caches, CAM tables,
  spanning-tree topology, DHCP leases, routing tables, and neighbor caches.
- Position: the segment, VLAN, and switch port the tester occupies, and which
  forwarding state that position can plausibly influence.
- Blast radius: how many hosts, VLANs, or prefixes a successful manipulation
  affects, from a single host pair to an entire broadcast domain or site.
- Detection surface: the logs, counters, and dynamic protections (DAI, DHCP
  snooping, port security, RA Guard, routing authentication) that should have
  observed or blocked the attempt.

A finding is only complete when the protocol, the state changed, the preconditions,
the observed effect, and the state of deployed countermeasures are all recorded.
A scanner alert or a tool's success message alone is a lead, not a finding.

The families covered are:

- Address Resolution Protocol (ARP) poisoning and gratuitous ARP abuse.
- IPv6 neighbor discovery (ND) spoofing, rogue router advertisements, and
  rogue DHCPv6.
- Spanning Tree Protocol (STP) manipulation and topology attacks.
- VLAN hopping via switch spoofing and double tagging.
- CAM table exhaustion and MAC flooding at proof-of-concept scale.
- Dynamic Host Configuration Protocol (DHCP) starvation and rogue servers.
- Routing protocol attacks: RIP, OSPF, EIGRP, and BGP session and advertisement
  abuse in lab topologies.
- Gateway redundancy protocol abuse: HSRP, VRRP, and GLBP takeover.
- Link Layer Discovery Protocol (LLDP) and Cisco Discovery Protocol (CDP)
  spoofing and information disclosure.
- Name and service resolution poisoning that rides on forwarding position:
  LLMNR, NetBIOS Name Service (NBT-NS), and multicast DNS (mDNS) responses,
  treated here only insofar as segment position enables them; full interception
  methodology belongs to man-in-the-middle testing.

## When to use

Use this skill when any of the following applies during an authorized assessment:

- The scope includes an internal network, a lab replica of production switching
  and routing, or a segmentation validation exercise.
- A design review shows flat networks, a single VLAN carrying user, voice,
  management, and server traffic, or trunks extended to access ports.
- Switch configurations show no Dynamic ARP Inspection, DHCP snooping, port
  security, BPDU Guard, RA Guard, or storm control, and the client wants the
  practical consequence demonstrated rather than asserted.
- Routing adjacencies are formed without authentication, or routing
  redistribution between domains is configured without filtering.
- First-hop redundancy protocols run with default groups, no authentication,
  or equal priorities that a new claimant could beat.
- A zero-trust or microsegmentation migration needs evidence about what the
  legacy underlay still permits.
- Retesting after remediation: verifying that a control blocks the variant
  originally reported and its close relatives, not only the exact replay.

Do not use this skill as the primary method when:

- The target is a public cloud virtual network with no exposed Layer 2 domain;
  most techniques here have no analogue and findings would be artificial.
- The engagement is external-only with no internal foothold or lab access.
- Permission covers passive observation only; every technique in this skill
  transmits frames or packets and is therefore active testing.
- The objective is interception and credential relay after position is gained;
  that is man-in-the-middle work and needs its own authorization line.

## Authorization & scope

Gate: before any active step, record the target, the scope, and the permission.
Do not transmit a single crafted frame until this record exists.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | Segments, VLAN IDs, subnets, switch and router identifiers in scope |
| Scope | Included sites, labs, ports, and protocols approved for manipulation |
| Exclusions | Segments, VLANs, devices, and protocols explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Position | Physical port, access VLAN, and test host identity used for testing |
| Safety limits | Maximum frame/packet rates, prohibited flooding levels, quiet hours |
| Stop conditions | Loss of connectivity, spanning-tree reconvergence storms, user impact, or device CPU alarms that require pausing |
| Rollback | How poisoned state is flushed: cache expiry, port bounce, table clear by owner |
| Contacts | Network owner and escalation contact for suspected impact |

Additional rules for this skill:

- Lab first: any technique that can reconverge spanning tree, exhaust a table,
  or blackhole a gateway is proven in the lab or maintenance window first.
- One variable at a time: change a single forwarding input per test so the
  observed effect has an unambiguous cause.
- Rate discipline: use the lowest rate that produces the effect. Gratuitous
  announcements in single digits prove cache poisoning; thousands prove only
  that flooding disrupts, which is destructive and out of scope here.
- State restoration: note the natural expiry of any state you create and verify
  the network returns to baseline before moving on.
- No production poisoning of real user gateways outside an agreed window, even
  when technically in scope, without explicit confirmation for that window.

## Workflow

1. Scope confirmation: complete the authorization record, identify the exact
   segments and VLANs, and confirm which protocol families are approved.
2. Passive reconnaissance: listen on the test port. Capture broadcast and
   multicast traffic to enumerate VLANs, gateways, STP root, DHCP servers,
   routing advertisements, redundancy groups, and discovery protocols without
   transmitting anything.
3. Baseline mapping: record normal ARP caches, CAM behavior, spanning-tree
   topology, default routes, and first-hop gateway MAC addresses. Baselines
   are what later deviations are measured against.
4. Control inventory: from configuration review and passive signals, note which
   protections are present per segment: DAI, DHCP snooping, IP Source Guard,
   port security, BPDU Guard, Root Guard, RA Guard, 802.1X, routing
   authentication, and prefix filtering.
5. Hypothesis selection: pick the weakest trust assumption reachable from the
   test position and define the minimal proof: the frame to send, the state
   expected to change, and the capture that would confirm it.
6. Lab rehearsal: where a lab twin exists, rehearse the technique there first
   and record exact tooling, rates, and expected side effects.
7. Controlled execution: run the technique at minimal rate against the scoped
   target while capturing on the test host and, where possible, observing from
   a second vantage point (victim host cache, switch table, or span port).
8. Effect verification: confirm the forwarding state actually changed (cache
   entry, topology change, route installed, lease issued) and that traffic or
   reachability followed the new state. A tool claiming success without state
   change is a negative result.
9. Countermeasure probing: repeat or vary the attempt to establish whether a
   control blocks, rate-limits, logs, or silently permits the technique.
10. Restoration: stop all transmissions, allow or request state expiry, and
    verify caches, tables, and topology match the baseline.
11. Impact characterization: describe blast radius in concrete terms: which
    hosts, VLANs, or prefixes, for how long, with what detection.
12. Evidence packaging: assemble captures, before/after table snapshots, and
    configuration excerpts into findings using the Evidence to Finding to Path
    structure in the reporting section.
13. Retest support: leave each finding with a precise replay description so a
    fix can be verified without redesigning the test.

## Techniques

The tables below name variants, the conditions each needs, the signals that
confirm success, and the edge cases that most often produce false conclusions.
All variants are proof-of-concept scale: minimal frames, minimal duration,
immediate restoration.

### ARP poisoning and gratuitous ARP abuse

ARP has no authentication: any host may answer any request, and most stacks
accept unsolicited (gratuitous) replies that overwrite existing cache entries.
Poisoning the victim's gateway entry, the gateway's victim entry, or both,
repositions the tester into the forwarding path.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| One-way victim poisoning | Tester on same VLAN; victim accepts gratuitous ARP | Victim ARP cache maps gateway IP to tester MAC; victim traffic arrives at tester | Static ARP entries on victim resist; some stacks ignore unsolicited replies unless a request is pending |
| Bidirectional poisoning | Both victim and gateway accept gratuitous ARP | Both caches poisoned; full conversation transits tester | Gateway with DAI or static entry breaks one direction and creates asymmetric flow that looks like failure |
| Gratuitous ARP storm at PoC rate | Segment permits repeated announcements | Multiple lab hosts update caches from a handful of frames | Aggressive rates trip storm control and conflate rate limiting with inspection |
| ARP reply race | Tester answers requests faster than the legitimate host | Victim binds requester's IP to tester MAC after a query | Legitimate host re-answers and flips the entry back; short proof windows may miss the win |
| Targeted cache poisoning of server | Server in same broadcast domain as tester | Server cache shows tester MAC for gateway or peer IP | Servers often sit on protected ports with IP Source Guard; failure there is a control success, record it |

Technique notes:

- Always enable forwarding on the test host before bidirectional poisoning, or
  the proof becomes an accidental denial of service against the victim.
- Record cache state before, during, and after on the victim itself where
  access is provided; a capture alone does not prove the cache changed.
- Note the cache timeout of the victim stack; it defines both proof duration
  and natural rollback time.

### IPv6 neighbor discovery and rogue infrastructure

IPv6 replaces ARP with Neighbor Discovery (ND), which inherits the same trust
model, and adds Router Advertisements (RA) that can redefine a host's gateway
and DNS configuration without any request.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Neighbor Advertisement spoofing | Same link; victim uses ND without SEND or RA Guard ecosystem | Victim neighbor cache maps target address to tester link-layer address | Cryptographically Generated Addresses and SEND are rare but fully block naive spoofing where enforced |
| Rogue Router Advertisement | Tester can send multicast RA; hosts accept RA on the interface | Victim installs tester as default router, adopts offered prefix and lifetime | RA Guard on switch ports drops the frames; hosts with RA disabled are immune |
| Rogue RA with RDNSS option | Hosts honor DNS options in RA | Victim resolver configuration points at tester-controlled resolver | Some stacks ignore RDNSS; effect limited to gateway redirection only |
| Rogue DHCPv6 server | Hosts solicit DHCPv6; no DHCPv6 Guard | Victim accepts address, gateway, or DNS from tester server | Stateless autoconfiguration networks may never solicit; stateful and stateless modes behave differently |
| Duplicate Address Detection interference | Tester responds to DAD probes for lab addresses | Lab host marks its address duplicated and refuses to configure it | Destructive to the lab host's connectivity; keep strictly to throwaway lab addresses |

Technique notes:

- IPv6 effects are often preferred over IPv4: many stacks prefer the IPv6 path,
  so a rogue RA can redirect traffic even on a network whose IPv4 controls are
  mature. Record address-family preference when characterizing impact.
- Lifetimes matter: a short router lifetime proves the point and self-heals;
  long lifetimes extend impact beyond the test window and are not needed.

### Spanning Tree Protocol manipulation

STP trusts Bridge Protocol Data Units (BPDU) from any port unless guards are
configured. A superior BPDU claims the root bridge role and forces topology
reconvergence through the tester's position.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Root bridge takeover | Access port accepts BPDU; no BPDU Guard or Root Guard | Switch shows tester bridge ID as root; topology change notifications increment | BPDU Guard err-disables the port on first frame: that is a control success and also ends the test on that port |
| Topology change flooding | Tester triggers repeated topology changes at low rate | CAM tables flush repeatedly; unicast flooding visible in capture | Even low-rate reconvergence can disrupt real traffic; lab or window only |
| BPDU injection toward PortFast port | Edge port configured PortFast without BPDU Guard | Port transitions through listening/learning instead of remaining edge | RSTP and MST behave differently from classic STP; record the variant in use |

Technique notes:

- STP tests carry the highest collateral risk in this skill. Agree the window,
  the port, and the rollback (port shutdown by the owner) before sending.
- A port that err-disables is the finding working as intended; report the
  control as effective rather than the test as failed.

### VLAN hopping

VLAN hopping crosses a segmentation boundary the design assumed was enforced
by the switch, either by negotiating a trunk or by exploiting trunk tagging.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Switch spoofing via dynamic trunk negotiation | Port negotiates (dynamic auto/desirable); tester emulates a switch | Port becomes trunk; tester can send and receive on multiple VLANs | Ports set to static access never negotiate; negotiation protocols disabled by design in hardened builds |
| Double tagging | Tester on native VLAN of a trunk; first switch strips outer tag without checking | Frame delivered into target VLAN; reply path observed or one-way delivery proven with a triggerable service | Requires native VLAN equal to access VLAN; one-way only in most topologies, so proof needs a stateless trigger or blind effect |
| Voice VLAN abuse | Port carries a voice VLAN learned via discovery protocols; no separation enforcement | Tester address in voice VLAN obtains reachability to voice infrastructure | 802.1X on data but not voice VLAN is a common partial control; test both |
| Private VLAN isolation bypass | Promiscuous/isolated misconfiguration or proxy-ARP on the gateway | Isolated lab hosts reach each other via the Layer 3 hop | Reachability via the gateway may be intended routing, not a PVLAN flaw; confirm design intent before reporting |

Technique notes:

- Prove boundary crossing with the least sensitive target available: a lab host
  in the destination VLAN answering an ICMP or TCP probe is sufficient.
- Record native VLAN, allowed VLAN list, and negotiation state from both
  configuration and observed frames; mismatches between them are findings too.

### CAM table exhaustion at proof-of-concept scale

Switches learn source MAC addresses into a finite CAM table. Flooding many
source addresses can force some switches to flood unicast traffic to all ports,
turning the switch into a hub for observation.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Controlled CAM fill | Switch has small or shared table; no port security | Table reaches capacity at low frame count; lab unicast frames appear on unrelated port | Modern switches hash and age entries; many resist entirely, which is the result to record |
| Per-port MAC overflow | No per-port MAC limit | Port learns far beyond expected count without violation action | Port security in protect mode drops silently, which looks identical to failure without switch-side counters |

Technique notes:

- This is the family most likely to degrade a real network. Keep counts minimal,
  agree ceilings in the authorization record, and prefer switch-counter evidence
  over actually filling a production table.
- A modern switch resisting exhaustion is a valid negative finding; do not
  escalate rates to force a positive.

### DHCP starvation and rogue DHCP servers (IPv4)

DHCP offers are accepted from any server on the segment, and lease pools are
finite. A rogue server that wins the offer race controls the client's gateway
and DNS assignment.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Rogue DHCP server | No DHCP snooping trust boundary; tester answers DISCOVER faster than legitimate server | Lab client accepts tester offer: gateway and DNS point to tester | DHCP snooping drops offers on untrusted ports entirely; snooping rate limits can also throttle legitimate renewal, note collateral |
| Lease pool exhaustion at PoC scale | Small lab pool; tester requests leases with rotating client identifiers | Pool utilization rises measurably from a small number of requests | Production pools are large; demonstrate on a lab pool or a scoped test VLAN, never by exhausting real clients |
| Lease renewal interference | Tester answers or spoofs renewal traffic for a lab client | Lab client migrates to attacker-influenced configuration at renewal | Long lease times delay the effect beyond the test window; shorten only in lab |

Technique notes:

- Use a dedicated lab client for rogue-server proofs so no real user's lease,
  gateway, or DNS is ever altered.
- Record which snooping trust ports exist; the absence of snooping on an access
  segment and its presence on another is a useful comparative finding.

### Routing protocol attacks

Routing protocols exchange reachability with neighbors. Where adjacencies lack
authentication and advertisements lack filtering, a lab peer can inject,
withdraw, or attract routes.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| RIP unauthenticated route injection | RIPv2 without keyed authentication on a lab segment | Lab router installs tester-advertised prefix, next hop via tester | RIPv1 has no authentication option at all; distance and split horizon may limit propagation, record scope honestly |
| OSPF adjacency and LSA injection | Tester forms adjacency in lab area without authentication | Lab router database contains tester-originated LSA; a test prefix routes via tester | OSPF authentication, passive interfaces, and area design constrain real reach; lab proof shows protocol trust, not automatic production reachability |
| EIGRP unauthenticated adjacency | Composite metric manipulation in lab topology | Lab neighbor table lists tester; query/reply behavior observable | Named-mode authentication changes the picture; record configuration mode |
| BGP session and prefix advertisement in lab | Lab iBGP/eBGP peering without MD5/TCP-AO, no prefix filters | Peer accepts and propagates a test prefix originated by tester | Production findings require evidence about the actual peering policy; never advertise anything toward a real upstream |
| Route redistribution abuse | Redistribution point without filtering in lab design | Routes from one domain leak into another contrary to design intent | Often a design finding rather than a protocol flaw; tie the proof to the documented intent |
| ICMP redirect acceptance | Host accepts redirects; tester on path or same segment | Victim routing table gains a host route via tester | Most modern stacks ignore redirects by default; a negative here is expected and worth recording |

Technique notes:

- Routing proofs belong in lab topologies or isolated VRFs. The evidence that
  matters is the neighbor table, the routing table before and after, and the
  filtering configuration, not traffic interception.
- Distinguish three separate failures that are often conflated: adjacency can
  be formed, advertisements are accepted, and advertisements propagate. Report
  exactly which of the three was proven.

### First-hop redundancy protocol abuse

HSRP, VRRP, and GLBP elect an active gateway among routers. A claimant with a
higher priority, or one exploiting absent authentication, can take the active
role and with it the default-gateway position for the segment.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Priority-based takeover | Tester advertises higher priority; preemption enabled on peers | Group state changes; virtual MAC moves; lab client traffic transits tester | Equal priority with higher IP wins ties; record the exact election inputs |
| Authentication-free group join | Group uses no or cleartext-known authentication | Tester becomes a group member visible in peer state tables | MD5/keychain authentication blocks joining but cleartext group passwords appear in captures |
| Virtual MAC claim without election | Tester simply answers ARP for the virtual IP | Equivalent to ARP poisoning; clients follow the claim | Some clients pin the virtual MAC; effect varies by stack |

Technique notes:

- Gateway takeover interrupts real forwarding if done carelessly. Prove in lab
  or window, keep the takeover brief, and restore by withdrawing cleanly so
  the legitimate router resumes without manual intervention.
- Record group number, version, timers, and authentication mode; remediation
  differs materially between them.

### Discovery protocol spoofing and disclosure

CDP and LLDP announce device identity, platform, capabilities, and the voice
VLAN to any listener, and devices often trust received announcements.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Passive disclosure review | Announcements present on access ports | Capture contains platform, version, management address, voice VLAN ID | Disclosure alone is low severity; its value is enabling VLAN and targeted attacks, so report it as an enabler |
| Announcement spoofing | Neighbor device accepts and displays tester-crafted announcement | Neighbor table on lab switch lists fabricated device | Flooding announcements to exhaust neighbor tables is destructive and out of scope |
| Voice VLAN learning | Voice VLAN advertised to unauthenticated port | Tester uses learned VLAN ID for the voice VLAN test above | Some designs intentionally publish the voice VLAN; combine with reachability proof before reporting |

## Tooling

Tooling supports the workflow; no tool output is itself a finding. Prefer
capture-first work: most hypotheses in this skill can be validated by listening
before any frame is sent.

| Category | Tooling concepts | Use in this skill |
|---|---|---|
| Packet capture | Wireshark, tcpdump, tshark with display and capture filters per protocol | Baseline mapping, effect verification, before/after evidence |
| Frame crafting | Scapy-style packet construction in a scripting environment | Minimal gratuitous ARP, RA, BPDU, and discovery frames at controlled rates |
| ARP tooling | ARP spoofing utilities with explicit target pairs and restore function | Bidirectional poisoning proofs with clean cache restoration |
| IPv6 tooling | Neighbor and router advertisement utilities from IPv6 attack toolkits | NA spoofing, rogue RA, and rogue DHCPv6 proofs in lab |
| DHCP tooling | Rogue server and lease-request utilities bound to the test interface | Offer-race and pool behavior proofs with a lab client |
| Routing labs | Containerized or emulated router images, routing daemons with configurable authentication | OSPF, EIGRP, RIP, and BGP trust proofs without touching production adjacencies |
| Switch access | Read-only show commands provided by the network owner | CAM, snooping, DAI, and topology state before and after |
| Validation | Ping, traceroute, and application-layer probes between lab hosts | Confirming traffic actually followed manipulated state |

Tool discipline:

- Know each tool's default rate and scope before running it; several classic
  utilities flood by default, which violates this skill's rate discipline.
- Prefer tools with an explicit restore or undo behavior for cache poisoning,
  and verify restoration independently rather than trusting the tool.
- Capture with an independent tool while the attack tool runs, so evidence
  does not depend on the attacking tool's own reporting.
- Keep test tooling on the test host only; never install anything on network
  infrastructure.

## Evidence & reporting

Report every finding in the chain Evidence -> Finding -> Path.

Evidence: the artifacts that prove the fact.

- Packet captures (filtered excerpts plus full capture references) showing the
  crafted frames and the resulting traffic shift.
- Before/after snapshots: victim ARP or neighbor cache, switch CAM table,
  spanning-tree state, routing table, neighbor tables, DHCP lease state.
- Configuration excerpts showing the absent or present control: snooping,
  inspection, guards, authentication, filtering.
- Timestamps aligning the transmission window with the observed state change.

Finding: the precise statement of weakness.

- Name the protocol, the trust assumption, the state changed, and the position
  required. Example shape: "From an access port in VLAN 20, unauthenticated
  gratuitous ARP overwrote lab client gateway entries within seconds; Dynamic
  ARP Inspection is not enabled on the VLAN, so no control intervened."
- State blast radius concretely: hosts, VLANs, or prefixes affected, and the
  duration state persisted after transmissions stopped.
- Separate proven facts from extrapolations. If only adjacency formation was
  proven, do not claim traffic interception.

Path: how the weakness composes into risk.

- Show the chain: position gained, traffic redirected, what that traffic
  carries in this environment, and which compensating controls (encryption,
  802.1X, monitoring) reduce or fail to reduce the consequence.
- Note detection: which logs or counters fired during the test, and their
  latency. A technique that works but alarms immediately is a different risk
  from one that is silent.
- Give remediation mapped to the proven variant: enable the specific guard,
  authentication, or filter, with the segment scope where it is missing.

Severity guidance:

- Gateway or routing control affecting a whole segment rates higher than a
  single host-pair cache poisoning on an isolated lab VLAN.
- Boundary crossing (VLAN hopping, PVLAN bypass) rates by the sensitivity of
  the destination segment actually reached, not the most sensitive segment
  that exists.
- Disclosure-only findings (discovery protocols) rate low and are reported as
  enablers unless paired with a proven follow-on.

## Defence notes

Defences are recorded so findings can be retested and so effective controls
receive credit in the report.

| Attack family | Primary defences | Verification signal |
|---|---|---|
| ARP poisoning | Dynamic ARP Inspection on a DHCP snooping binding table, static entries for critical gateways, IP Source Guard | Spoofed frames dropped with DAI counters incrementing; alert generated |
| IPv6 ND and rogue RA | RA Guard, DHCPv6 Guard, ND inspection, port-level IPv6 first-hop security | Rogue advertisements dropped at the access port; host state unchanged |
| STP manipulation | BPDU Guard on edge ports, Root Guard toward distribution, Loop Guard, PortFast discipline | Port err-disables or BPDU ignored; root remains the designated bridge |
| VLAN hopping | Static access mode, negotiation disabled, native VLAN unused and dedicated, voice/data separation enforced | Trunk never forms from access port; double-tagged frames dropped |
| CAM exhaustion | Port security with sensible MAC limits and violation actions, storm control | Violation counters increment; table stays below capacity |
| DHCP abuse | DHCP snooping with trusted uplinks only, rate limiting on untrusted ports, 802.1X | Offers from access ports dropped; only legitimate server leases clients |
| Routing attacks | Adjacency authentication (keyed, modern algorithms), passive interfaces, prefix filtering, redistribution filters, BGP session protection and RPKI where applicable | Unauthenticated adjacency refused; bogus prefix rejected and logged |
| Redundancy abuse | Group authentication, priority governance, virtual IP monitoring | Unknown claimant cannot join; state change alarms |
| Discovery disclosure | Disable CDP/LLDP on user-facing ports or limit advertised fields, require it only on infrastructure links | Access-port captures contain no platform or voice VLAN detail |
| Cross-cutting | 802.1X port authentication, segmentation, encrypted application protocols, NAC profiling, NetFlow and syslog monitoring of control-plane events | Attacker position is harder to obtain, effects are contained, and events are detected quickly |

Note the layering point for clients: no single control covers all families,
but DHCP snooping is a keystone: DAI and IP Source Guard both depend on its
binding table, so its absence usually explains several findings at once.

## Common mistakes

- Flooding by default: running classic utilities at their default rates and
  disrupting the segment, when a handful of frames would have proven the point.
- Claiming interception from poisoning alone: a changed cache is position, not
  yet intercepted content; report exactly the step proven.
- Forgetting to enable forwarding, converting a poisoning proof into an
  unplanned denial of service against the victim.
- Trusting the attack tool's success banner without checking victim-side state.
- Testing STP or gateway takeover on production without a window and rollback.
- Ignoring IPv6: hardening IPv4 while a rogue RA silently wins the preferred
  path, or the reverse.
- Reporting VLAN hopping from a trunk port that was intentionally a trunk.
- Conflating routing adjacency, acceptance, and propagation into one claim.
- Leaving poisoned state behind: not verifying caches, tables, and topology
  returned to baseline at the end of the test.
- Treating a control's presence in configuration as proof it works, without
  observing it block or log the test traffic.
- Exhausting a real DHCP pool or CAM table to prove a point that a lab pool
  or switch counters would have proven safely.
- Writing findings without the position required, making a same-segment flaw
  sound remotely exploitable.

## Self-check

Before closing an engagement using this skill, confirm every item:

- [ ] Authorization record completed before any crafted frame was transmitted.
- [ ] Target segments, VLANs, and protocols all match the recorded scope.
- [ ] Passive baseline captured before active testing began.
- [ ] Each technique run at the minimum rate that proves the effect.
- [ ] Victim-side or switch-side state verified, not only tool output.
- [ ] Lab or window used for STP, gateway takeover, and exhaustion proofs.
- [ ] Controls tested as found, and effective controls credited in the report.
- [ ] Forwarding state restored and baseline re-verified after each test.
- [ ] IPv4 and IPv6 variants both considered for resolution and gateway tests.
- [ ] Findings written as Evidence -> Finding -> Path with blast radius stated.
- [ ] Proven steps separated from extrapolated impact in every finding.
- [ ] No production pool, table, or gateway was degraded beyond the agreed window.
- [ ] Captures and table snapshots retained with timestamps for retest.
- [ ] Each finding includes a replay description precise enough for fix verification.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
