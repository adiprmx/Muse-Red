---
name: network-security-monitoring
description: Reading network traffic for intrusions with Zeek logs, Suricata alerts, and flow data: connection analysis, beaconing, DNS abuse, TLS anomalies, and C2 patterns. Use when monitoring a network segment or investigating a network-side lead.
---
# Network Security Monitoring

Read a network segment for intrusions by working Zeek logs, Suricata alerts, and flow records as one dataset: establish visibility, baseline what is normal, then prove or disprove each lead across logs before calling it a finding.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Purpose | Detect and investigate intrusions from network-side evidence: connections, DNS, TLS, HTTP, files in transit, signature alerts, and flow summaries |
| Primary anchor (Zeek documentation) | Zeek documentation at docs.zeek.org: the logging framework, the `Conn::Info`, `DNS::Info`, and `SSL::Info` record definitions, and the log-file catalogue |
| Detection anchor (Suricata / Emerging Threats rule concepts) | Suricata documentation at docs.suricata.io: rule format, EVE JSON output, classification and thresholding; Emerging Threats Open rules as the common public ruleset |
| Method anchor (RITA / Active Countermeasures beaconing analysis; SANS NSM material) | RITA (Real Intelligence Threat Analytics) from Active Countermeasures for beacon, long-connection, and DNS analysis over Zeek logs; SANS network security monitoring course and whitepaper material for the collection-analysis-escalation model |
| Behaviour anchor (MITRE ATT&CK) | MITRE ATT&CK Enterprise: command and control, exfiltration, and dynamic resolution techniques as observed in network telemetry |
| Core tension | Encryption hides payloads, volume hides signal, and a sensor only sees the traffic routed past it - so absence of evidence is often a placement or retention problem, not proof of absence |
| Core discipline | Visibility first, baseline second, alerts third: never interpret a log you have not confirmed the sensor actually saw, and never promote an alert to a finding without a second, independent record of the same activity |

> **The principle:** Network security monitoring (NSM) pairs full packet capture with session data, transaction logs, and signature alerts, and treats analysis - not alerting - as the product. A signature engine tells you a pattern matched. NSM tells you what a host actually did, for how long, with whom, and how much data moved, whether or not any signature fired.

Three data families do most of the work in this skill:

- Zeek logs. Zeek is a passive network monitor that turns traffic
  into typed, connection-oriented transaction logs. One connection
  gets one `uid`, and the protocol logs for that connection carry
  the same `uid`, so DNS, TLS, HTTP, and file records join back to
  the connection that carried them.
- Suricata alerts and EVE records. Suricata is a network IDS/IPS
  engine that matches traffic against rules and writes alerts plus
  protocol metadata as JSON records in `eve.json`.
- Flow data. NetFlow and IPFIX records exported by routers and
  switches summarise who talked to whom, when, and how much, at
  points in the network where no sensor sits.

## When to use

Use this skill when any of the following hold:

- You operate or inherit a Zeek, Suricata, Security Onion, or
  flow-collection deployment and must work its output competently.
- An alert, a threat-intelligence hit, or an endpoint lead names an
  internal host, an external address, or a domain, and the network
  side of the story must be established or refuted.
- A hunt is framed in network terms: beaconing, scanning, DNS
  tunnelling, data staging or exfiltration, or traffic to rare
  destinations.
- An incident needs a network timeline: first contact, spread,
  command and control, and data movement, with timestamps that
  hold up in a report.

Do not use this skill when:

- The only question is what executed on a host. Start with endpoint
  telemetry; use this skill to corroborate, not to substitute.
- There is no monitoring mandate for the segment in question.
  Unauthorised interception is a legal problem, not a technique.
- The traffic in question never crossed any point you can observe
  and no flow export covers it. Record the blind spot honestly
  instead of reasoning from silence.
## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Authorization is the first control in this discipline, and it is
> not a formality: network monitoring observes other people's
> communications, so the mandate defines what may be collected,
> where, and for how long.

Record before any sensor is placed or any log is queried for an
investigation:

- Mandate: the written Authorization to monitor - asset owner,
  acceptable-use or monitoring policy, employment or service terms,
  or legal authority - naming who granted it and when it expires.
- Segments in scope: the subnets, VLANs, cloud VPCs, and links the
  mandate covers, listed explicitly. Anything not listed is out of
  scope, including partner, guest, and personal-device segments.
- Sensor placement approval: where a TAP or SPAN feed may be taken,
  who approved the change to switching or routing configuration,
  and what traffic engineering side effects were accepted.
- Inspection depth: whether the mandate permits metadata-only
  collection, protocol transaction logging, or full packet capture,
  and whether payload inspection or TLS interception is permitted
  at all. Default to the shallowest depth that answers the mission.
- Privacy limits: categories of traffic that must not be inspected
  or retained beyond metadata even when technically visible -
  personal banking, health, union, legal, and personal webmail
  traffic are the usual examples - and the minimisation steps
  applied to them (truncation, filtering, restricted access).
- Retention: how long each record type is kept (flow, Zeek logs,
  alerts, full packets), where it is stored, who can query it, and
  the deletion schedule. Packet capture normally carries the
  shortest retention because it carries the most content.
Rules that apply throughout:

- Monitor only where the mandate reaches. A sensor that drifts
  onto an unlisted segment - after a SPAN change, a cloud routing
  change, or a merger - is out of scope until the mandate is
  updated, and its records are handled per legal guidance.
- Collect metadata by default; justify content. Full packet
  capture and any form of TLS interception need their own explicit
  justification in the mandate, not a general monitoring clause.
## Workflow

```mermaid
flowchart LR
    A["1 · Sensor placement and visibility"] --> B["2 · Baseline the segment"] --> C["3 · Work the alert or lead"] --> D["4 · Pivot across logs"] --> E["5 · Confirm with endpoint or host evidence"] --> F["6 · Record and feed back"]
```

1. Phase 1 - Sensor placement and visibility.
   - Map the segment before trusting any log: address ranges,
     gateways, NAT points, proxies, VPN concentrators, and the
     east-west paths between servers.
   - Place sensors where the traffic of interest actually passes:
     north-south at the egress for command and control and
     exfiltration, east-west at aggregation points for lateral
     movement, and inside NAT and before the proxy where the real
     internal client address must survive.
   - Prove visibility with known traffic: generate or identify a
     known connection, a known DNS lookup, and a known TLS session,
     and confirm each appears in the expected logs with the
     expected addresses. A sensor that fails this test is furniture.
2. Phase 2 - Baseline the segment.
   - Build the normal picture before hunting in it: top talkers,
     the service inventory, the resolver picture (which hosts ask
     external resolvers directly), and the egress picture.
   - Baseline per role, not per estate. A developer workstation, a
     file server, and an OT gateway have nothing in common; a single
     global baseline hides anomalies inside the average.
3. Phase 3 - Work the alert or lead.
   - Start from the exact record: the Suricata alert with its
     `sid`, the Zeek `uid`, the flow record, the indicator. Write
     down what the record literally says before interpreting it.
   - Establish the five facts for the connection in question: who
     originated it, who responded, on what service, for how long,
     and how much data moved in each direction.
   - Judge the alert against the traffic, not the message text. A
     rule message describes the pattern the rule author expected;
     the packets decide whether this instance is that pattern.
4. Phase 4 - Pivot across logs.
   - Follow the `uid`: from `conn.log` into `dns.log`, `ssl.log`,
     `http.log`, and `files.log` for the same connection, and from
     a file back to every connection that carried it.
   - Pivot on the identifiers each log gives you: the queried name,
     the SNI, the certificate, the external address, the JA3 or JA4
     value. Each pivot asks "where else does this appear, and from
     which internal hosts?"
5. Phase 5 - Confirm with endpoint or host evidence.
   - Network evidence alone names a host and a behaviour, never a
     process or a user. Hand the confirmed network facts - host,
     window, destinations, volumes - to host telemetry and ask the
     narrow question: which process made these connections?
   - Where host evidence contradicts the network picture (no such
     process, host was powered off, address was reassigned by
     DHCP), believe the contradiction and re-examine addressing,
     NAT, and timestamps before believing either side.
6. Phase 6 - Record and feed back.
   - Write the finding in the Evidence -> Finding -> Path form set
     out under Evidence & reporting, with the queries or filters
     that produced each record kept alongside it.
## Techniques

### The NSM model: visibility first

Everything in this skill is downstream of one fact: an analyst can
only reason about traffic the sensor actually received, in the form
the collection stack preserved. Three questions precede every
investigation:

| Question | Why it decides the answer |
|---|---|
| Did the traffic pass the sensor? | Routing, NAT placement, and cloud topology decide this; a "no" makes silence meaningless |
| Did the sensor keep up? | Dropped packets create partial connections, content gaps, and missing protocol logs that look like attacker behaviour |
| Did retention keep the record? | Flow kept for a year and packets kept for a day answer different questions; check before promising a timeline |

What each collection depth gives and hides:

| Depth | You get | You lose |
|---|---|---|
| Flow records (NetFlow / IPFIX) | Every routed conversation's addresses, ports, protocol, bytes, packets, start and end - estate-wide, cheap to keep | All content, all protocol detail, and (under sampling) the small conversations entirely |
| Zeek transaction logs | Protocol semantics: names queried, SNI, certificates, URIs, user agents, file hashes, connection state | Payload beyond parsed fields; anything inside TLS beyond the handshake |
| Suricata alerts + EVE metadata | Signature verdicts with rule provenance, plus protocol records comparable to Zeek's | Anything no rule or protocol parser covers; EVE flow records are summaries, not transactions |
| Full packet capture | The bytes themselves: the final arbiter of what was sent | Nothing in the traffic - but storage limits retention to days, and encrypted payloads stay encrypted |

### The Zeek log family as the working dataset

Zeek writes one log per protocol or function. The set below is the
working dataset for this skill; field lists name the fields an
analyst actually queries, per the Zeek documentation's record
definitions.

| Log | One row is | The question it answers first |
|---|---|---|
| `conn.log` | One connection (TCP, UDP, or ICMP, using flow semantics for UDP and ICMP) | Who talked to whom, how long, how much, and how did it end? |
| `dns.log` | One DNS query with its response | What name was asked for, of what type, and what came back? |
| `http.log` | One HTTP request/response pair | What was requested, by what client, and what came back? |
| `ssl.log` | One TLS handshake/session | What TLS version and cipher, what SNI, what certificate, and did validation pass? |
| `x509.log` | One X.509 certificate | Who issued this certificate, to whom, and for what validity window? |
| `files.log` | One file observed in transit | What file crossed the wire, of what type, with what hash? |
| `notice.log` | One notable event raised by a Zeek script or package | What did Zeek's own analysis already flag, and why? |
| `weird.log` | One protocol or parsing anomaly | What traffic did not conform - and is that evasion, breakage, or sensor loss? |
| `dpd.log` | One dynamic protocol detection failure | What ran on a port where Zeek expected a different protocol, or failed to parse as expected? |

Join discipline:

- `weird.log` rows carry a `name` field naming the anomaly (for
  example a bad TCP checksum or data seen before a connection was
  established) and, where relevant, the connection identifiers.
  A rising weird rate is a sensor-health signal first and an
  attacker signal second.
### conn.log fluency: the fields

`conn.log` is the spine. Its fields, per the `Conn::Info` record in
the Zeek documentation:

| Field | Meaning |
|---|---|
| `ts` | Time of the first packet of the connection |
| `uid` | Unique identifier of the connection; the join key to the other logs |
| `id.orig_h` | Originator address - who sent the first packet |
| `id.orig_p` | Originator port |
| `id.resp_h` | Responder address |
| `id.resp_p` | Responder port |
| `proto` | Transport protocol: `tcp`, `udp`, or `icmp` |
| `service` | Confirmed protocol(s) Zeek identified on the connection, comma-separated when several; unset (`-` in text logs) when none was confirmed |
| `duration` | How long the connection lasted |
| `orig_bytes` | Payload bytes sent by the originator |
| `resp_bytes` | Payload bytes sent by the responder |
| `conn_state` | Summary of how the connection ended; see the state table below |
| `local_orig` | `T` if the originator is in the locally defined networks, `F` if not; empty when local networks are undefined |
| `local_resp` | Same test applied to the responder |
| `missed_bytes` | Bytes missed in content gaps - representative of packet loss at the sensor |
| `history` | Letter history of the connection's packet events; see the history table below |
| `tunnel_parents` | Set of `uid` values of encapsulating parent connections, when this connection ran inside a tunnel |

Two cautions the documentation itself supports. First,
`orig_bytes` for TCP is taken from sequence numbers and can be
inaccurate, for example on very large connections; treat byte
counts as strong evidence of scale, not as accounting-grade
figures. Second, `duration` does not cover trailing non-productive
packets after a direction closes, so a connection's wall-clock
footprint can be slightly longer than `duration` states.

### conn.log fluency: conn_state values

The values below are the `conn_state` values listed in the Zeek
documentation for `Conn::Info`.

| Value | Meaning per Zeek documentation |
|---|---|
| `S0` | Connection attempt seen, no reply |
| `S1` | Connection established, not terminated |
| `SF` | Normal establishment and termination |
| `REJ` | Connection attempt rejected |
| `S2` | Connection established and close attempt by originator seen, but no reply from responder |
| `S3` | Connection established and close attempt by responder seen, but no reply from originator |
| `RSTO` | Connection established, originator aborted (sent a RST) |
| `RSTR` | Responder sent a RST |
| `RSTOS0` | Originator sent a SYN followed by a RST; no SYN-ACK was seen from the responder |
| `RSTRH` | Responder sent a SYN-ACK followed by a RST; no SYN was seen from the originator |
| `SH` | Originator sent a SYN followed by a FIN; no SYN-ACK seen from the responder - the connection was "half" open |
| `SHR` | Responder sent a SYN-ACK followed by a FIN; no SYN seen from the originator |
| `OTH` | No SYN seen, just midstream traffic - for example a partial connection that was not later closed |

Reading the table like an analyst:

- `SF` is the shape of a completed, ordinary TCP conversation.
  Most healthy traffic is `SF`.
- `S0` and `REJ` are the failure states scanning produces: `S0`
  when nothing answers (filtered, dropped, or nonexistent), `REJ`
  when the target actively refuses. A sweep across hosts or ports
  is a burst of these two from one originator.
- The `RST*` family records who reset the connection and at what
  point; resets from middleboxes and from application aborts are
  both common in benign traffic, so a reset alone proves little.
- `OTH` with no SYN usually means the sensor began watching
  mid-connection - capture start, asymmetric routing, or a very
  long-lived connection. It is a visibility statement before it is
  a behaviour statement.
- UDP and ICMP have no handshake, so their states are Zeek's
  flow-semantics summary: a one-way UDP flow typically appears as
  `S0`, and a request with a reply typically as `SF`. Do not read
  TCP meaning into UDP states.

### conn.log fluency: history letters

The `history` field records the connection's packet events as a
string of letters. Per the Zeek documentation: when the event comes
from the originator the letter is upper-case; when it comes from
the responder it is lower-case.

| Letter | Meaning per Zeek documentation |
|---|---|
| `s` | A SYN without the ACK bit set |
| `h` | A SYN+ACK ("handshake") |
| `a` | A pure ACK |
| `d` | Packet with payload ("data") |
| `f` | Packet with FIN bit set |
| `r` | Packet with RST bit set |
| `c` | Packet with a bad checksum (applies to UDP too) |
| `g` | A content gap |
| `t` | Packet with retransmitted payload |
| `w` | Packet with a zero window advertisement |
| `i` | Inconsistent packet (for example FIN+RST bits set) |
| `q` | Multi-flag packet (SYN+FIN or SYN+RST bits set) |
| `^` | Connection direction was flipped by Zeek's heuristic |
| `x` | Connection analysis partial (for example limits exceeded) |

Worked readings:

- `ShADadFf` is the textbook shape of a clean exchange: originator
  SYN, responder SYN-ACK, ACKs, data both ways, FINs both ways.
- `S` alone is a single unanswered SYN - the atom of a scan or of a
  connection attempt to a dead or filtered target.
- A `g` anywhere in the string means the sensor missed bytes.
  Protocol analysis downstream of a gap is unreliable, and the
  honest report says so.
### Working conn.log

Start every conn.log session by cutting the fields you need and
converting timestamps to readable form. `zeek-cut -d` prints `ts`
as a human-readable date:

```bash
cat conn.log | zeek-cut -d ts uid id.orig_h id.orig_p id.resp_h \
  id.resp_p proto service duration orig_bytes resp_bytes conn_state
```

Long connections. Sort by `duration` and read the top with the
service and byte counts attached - duration alone accuses every
idle SSH session and database pool in the building:

```bash
cat conn.log | zeek-cut -d ts id.orig_h id.resp_h id.resp_p \
  service duration orig_bytes resp_bytes conn_state \
  | sort -k6 -rn | head -50
```

Scanning patterns. Count distinct responders and distinct
responder ports per originator:

```bash
# Many destination ports on one target (vertical scan shape)
cat conn.log | zeek-cut id.orig_h id.resp_h id.resp_p \
  | sort | uniq -c | sort -rn | head

# Many targets on one port (horizontal scan shape)
cat conn.log | zeek-cut id.orig_h id.resp_p id.resp_h \
  | sort | uniq | cut -f1,2 | sort | uniq -c | sort -rn | head
```

Failed-connection analysis. Extract the estate's background
failure rate - refused connections to dead services, retries
against decommissioned hosts, misconfigured health checks - once
per baseline window:

```bash
cat conn.log | zeek-cut id.orig_h id.resp_h id.resp_p conn_state \
  | grep -E 'S0|REJ' | sort | uniq -c | sort -rn | head -50
```

Bytes-ratio anomalies. Exfiltration and staging skew the normal
direction of a service: for web traffic the responder normally
sends far more than the originator, so a workstation uploading
more than it downloads to one external address inverts the
pattern. Treat the output as candidates, not conclusions -
backups, media upload, and cloud sync all invert ratios
legitimately, and all three should already be in the baseline:

```bash
cat conn.log | zeek-cut id.orig_h id.resp_h id.resp_p \
  orig_bytes resp_bytes \
  | awk '$4 > 1000000 && $4 > $5' | sort -k4 -rn | head -30
```

Rare ports and services. Stack the responder ports and the
`service` values and read the long tail:

```bash
cat conn.log | zeek-cut id.resp_p | sort | uniq -c | sort -n | head -40
cat conn.log | zeek-cut service | sort | uniq -c | sort -n | head -40
```

The `service` field's `-` cases. An unset `service` means Zeek
confirmed no protocol on the connection. That is normal for failed
connections (nothing answered to analyse), for one-packet UDP
flows, and for traffic Zeek has no analyser for. It becomes a
signal in combination: an established, data-carrying connection
(`SF`, real byte counts) to an external address with `service`
unset is traffic whose content defeated protocol identification -
worth a packet-level look, and a classic shape for custom C2
protocols and for tunnels.

When to leave the shell. `zeek-cut`, `grep`, and `awk` are honest
tools for a day of logs on one sensor. They stop being honest when
the question spans weeks, many sensors, or joins across logs at
scale: shell pipelines have no index, no schema discipline, and no
memory. Move to a real query engine - the SIEM or data platform the
logs already feed (Elastic, Splunk, a columnar store, or RITA's
database for its specific analyses) - when the question is "every
host that ever talked to this address", not "what is in this
file". Saying which engine produced a result, and over what
window, is part of the evidence.

### Beaconing & C2

Beaconing is periodic check-in behaviour: an implant on a
compromised host contacts its controller at regular intervals to
collect tasks and report status. It is the most hunted pattern in
NSM because it is statistical rather than signature-shaped - the
malware can encrypt everything and rotate domains and still keep
time like a metronome.

The signals, in the order an analyst should weigh them:

| Signal | Where it is measured | Why it matters |
|---|---|---|
| Interval regularity | Deltas between consecutive `ts` values for one originator-responder pair in `conn.log` | The defining trait; humans and browsers do not connect on a fixed cadence for hours |
| Jitter | Spread of those deltas around the central interval | Real implants add deliberate jitter; absence of jitter is suspicious, presence of modest jitter does not clear a pair |
| Data-size regularity | `orig_bytes` / `resp_bytes` per connection in the pair | Idle check-ins are near-identical in size; tasking and exfiltration disturb the pattern, so read size over time, not as one average |
| Duration regularity | `duration` per connection in the pair | Short, uniform durations fit check-ins; one persistent connection fits a tunnel instead - check both shapes |
| Persistence | Span from first to last connection, and the fraction of hours in the window with activity | A pair active in most hours of a day outranks a pair with twenty connections in one minute |
| Destination rarity | How many internal hosts contact this responder at all | A destination used by exactly one host in the estate is a stronger lead than a popular service with regular timing |

Why naive periodograms fail. The beginner's beacon test - plot
connection times, look for a spike in a frequency spectrum, or
check whether intervals are "all about 60 seconds" - breaks on
real traffic for four reasons:

- Jitter is deliberate. A fixed percentage jitter spreads one true
  interval across a band of observed intervals, so exact-interval
  matching misses the beacon entirely.
- Legitimate software is periodic too. Update checks, telemetry,
  licence checks, NTP, mail polling, and monitoring agents all
  keep time. Periodicity alone has a high base rate in benign
  traffic, so a detector that reports periodicity reports the
  software inventory.
RITA's approach, at concept level. RITA (Real Intelligence Threat
Analytics), the open-source framework from Active Countermeasures,
ingests Zeek logs and scores connection pairs for beacon-like
behaviour. Conceptually, its beacon analysis combines several
views of the same pair rather than betting on one statistic: the
consistency of the intervals between connections, the consistency
of connection durations, the consistency of the data sizes, and
how the connections distribute across the analysis window - pairs
that communicate across most of the window score differently from
pairs with the same connection count compressed into minutes. The
result is a score between 0 and 1 per pair, where values near 1
indicate strongly periodic, beacon-like communication. Analysts
then work the ranked list downward, clearing known-good periodic
software against the baseline. Treat any RITA score as a ranking
for triage, not a verdict: the framework's value is ordering a
million pairs so a human reads the right fifty first. (This skill
deliberately states the approach at concept level; consult the
RITA documentation for its current scoring implementation before
quoting score mechanics in a report.)

Working a candidate pair by hand, before trusting any score:

1. Extract the pair's connections in time order and compute the
   deltas. Look at the distribution, not the mean: a tight cluster
   around one interval with a few outliers is beacon-shaped; a
   uniform smear is not.
3. Read the byte counts per connection over time. Flat, then one
   large transfer, then flat again is the shape of an implant
   that received a task and returned output.
4. Only then ask the endpoint question: which process on this host
   owns this cadence?

DNS and HTTPS beacons. Beaconing rides the protocols that are
allowed out. Over HTTPS the cadence is visible in `conn.log` and
`ssl.log` even though content is hidden; the SNI and certificate
sections below supply the destination's character. Over DNS the
check-in can be the query itself: a TXT or A query to the same
domain at fixed intervals, with tasking encoded in the response.
DNS beacons therefore appear in `dns.log` as a metronome of
same-name or same-parent-domain queries from one host.

CDN and domain-fronting caveats. A destination address belonging
to a large CDN is shared by thousands of unrelated services, so
destination rarity collapses and address-based blocking harms the
innocent. Domain fronting - where the SNI names a benign front
domain while the encrypted request targets a different service on
the same CDN - was widely mitigated by major CDNs years ago, but
the lesson survives: on shared infrastructure, judge the name,
the certificate, and the client behaviour, not the address, and
expect attribution to stay probabilistic.

Sleep-time and business-hours confounders. Hosts sleep: a laptop
closed at night produces a beacon-shaped series with an
eight-hour hole, so score persistence within active hours, not
across the hole. And the reverse also holds:

- Implants keep office hours too. Configured active windows that
  match the victim's business day are a known evasion, so "only
  during business hours" does not clear a pair.
ATT&CK mapping for this section: beaconing is command and control
over an application-layer protocol - T1071 - with the DNS variant
at T1071.004 when DNS carries the channel.

### DNS abuse

DNS is the estate's phone book and, abused, a covert channel that
passes through the one service every network must allow. The
working fields in `dns.log`, per the `DNS::Info` record in the
Zeek documentation:

| Field | Meaning |
|---|---|
| `query` | The domain name that is the subject of the query |
| `qtype` / `qtype_name` | The query type as a number / as a descriptive name (for example `A`, `AAAA`, `TXT`) |
| `rcode` / `rcode_name` | The response code as a number / as a descriptive name (for example `NOERROR`, `NXDOMAIN`) |
| `answers` | The set of resource descriptions in the answer |
| `TTLs` | The caching intervals of the records described by `answers` |
| `trans_id` | The 16-bit transaction identifier matching queries to replies |
| `rtt` | Round-trip time between the query and the start of the answer |

DNS tunnelling indicators. A tunnel encodes data in query names
(upstream) and in record data (downstream). Its fingerprints in
`dns.log`:

| Indicator | How to work it | Benign lookalikes to clear first |
|---|---|---|
| Long query names | Measure `query` length per host; encoded subdomains are far longer than names humans and browsers generate | CDN and cloud names with long generated labels; some anti-spam and DNSBL lookups |
| High subdomain entropy | Long labels with near-random character distribution under one parent domain | Content-delivery and security-vendor lookups that encode hashes or tokens in labels - compare against the baseline's known parents |
| Rare record types | Stack `qtype_name` per host; `TXT` volume is the classic tunnel carrier, and `NULL` records have almost no modern legitimate use | DNS-based service verification and anti-spam use `TXT` legitimately - volume and per-host rate separate use from abuse |
| Query volume per host | Count queries per originator per parent domain; a tunnel moves data at thousands of queries, browsing does not | A resolver itself, which aggregates the whole estate - always exclude known resolvers before ranking clients |
| Unique-subdomain explosion | Count distinct subdomains per parent domain per host; each tunnel query is typically unique (it is data, and caching must not replay it) | DGA behaviour (next table) shares this shape - the distinction is whether the names resolve and carry a conversation |
| Resolver bypass | Queries from clients directly to external resolvers instead of the estate's resolvers | Hard-coded public DNS in software and browsers' DNS-over-HTTPS defaults - a policy problem that also blinds your own `dns.log` if the sensor misses it |

A first tunnelling sweep:

```bash
cat dns.log | zeek-cut id.orig_h query qtype_name \
  | awk '{print length($2), $1, $2, $3}' | sort -rn | head -30
```

DGA indicators. Domain generation algorithms produce many
candidate rendezvous names, of which few or none are registered.
In `dns.log` that reads as: one host querying many distinct,
pronounceable-or-random second-level domains it has never asked
for before, with a high share of `NXDOMAIN` responses
(`rcode_name`), at a steady rate, often beginning at a fixed time
after boot or at a fixed hour. Work it by counting `NXDOMAIN`
responses per originator and listing the queried names:

```bash
cat dns.log | zeek-cut id.orig_h query rcode_name \
  | grep NXDOMAIN | sort | uniq -c | sort -rn | head -30
```

ATT&CK mapping: domain generation algorithms are T1568.002 under
Dynamic Resolution (T1568); DNS as a command-and-control channel
is T1071.004; DNS as an exfiltration path is T1048 (exfiltration
over an alternative protocol) when DNS is not the primary C2
channel.

Fast-flux, at concept level. Fast-flux hosting rotates the
addresses a name resolves to rapidly - short `TTLs` in `dns.log`,
an `answers` set that changes between queries, and addresses
spread across many networks - so takedown of any one address does
not kill the service. Single-flux rotates the name's own
addresses; double-flux also rotates the name servers. Detection is
the rotation itself: group `answers` by `query` across a day and
count distinct addresses and networks per name, then check `TTLs`
for the abnormally short values that make rotation possible.
Legitimate CDNs also rotate answers, so the discriminator is the
combination of short TTLs, address diversity across unrelated
networks, and a name with no other legitimate footprint in the
baseline.

### TLS anomalies

`ssl.log` records the handshake - the part of TLS that crosses the
wire before encryption protects the session. Its fields, per the
`SSL::Info` record in the Zeek documentation:

| Field | Meaning |
|---|---|
| `version` | The SSL/TLS version the server chose (for example `TLSv12`, `TLSv13`) |
| `cipher` | The cipher suite the server chose |
| `curve` | The elliptic curve the server chose when using ECDH/ECDHE |
| `server_name` | The Server Name Indication value - the server name the client was requesting |
| `resumed` | Whether the session was resumed, reusing earlier key material |
| `last_alert` | The last TLS alert seen during the connection, if any |
| `established` | Whether the SSL session was established successfully or aborted during the handshake |
| `subject` | The subject of the server's end-entity certificate, when a certificate was seen |
| `issuer` | The issuer of that certificate, when seen |
| `validation_status` | The result of certificate validation for the connection, when the validation policy is loaded |

What to hunt, in order of signal:

- Self-signed and anomalous issuers. When `subject` equals
  `issuer`, the certificate vouches for itself. Legitimate
  self-signed certificates exist (internal services, appliances,
  development), which is why the hunt is "self-signed on an
  external destination a workstation chose to contact":

```bash
cat ssl.log | zeek-cut -d ts id.orig_h id.resp_h server_name \
  subject issuer validation_status \
  | awk -F'\t' '$5 == $6' | head -30
```

- Validation failures. Stack `validation_status` and read
  everything that is not a pass. Expired, self-signed, and
  unknown-issuer results each have benign populations; a failure
  combined with an established session to a rare destination is
  the lead, because it means a client accepted a certificate a
  browser would have refused - scripted tooling does this by
  default, browsers do not do it at all.
- Certificate age and validity anomalies in `x509.log`: a
  certificate whose `certificate.not_valid_before` is hours old
  on infrastructure that claims to be established; a validity
  window of many years (typical of tool-generated self-signed
  certificates, atypical of public CAs); a validity window already
  expired while sessions still establish.
- SNI anomalies: `server_name` unset (`-`) on an established
  external session means a direct-to-address connection with no
  name requested - normal for some software, and the standard
  shape of hardcoded-IP C2. An SNI that does not match the
  certificate's names (`san.dns`, `certificate.subject`) is the
  mismatch test; on TLS 1.3 the certificate is encrypted, so
  expect this test to have no data on modern sessions and say so.
- Version and cipher anomalies: `SSLv3` or `TLSv10` from a modern
  host, or a cipher suite no current browser offers, marks an old
  or purpose-built TLS stack. Stack `version` and `cipher` per
  host role and read the tail, as with ports.
- TLS to rare destinations: join `ssl.log` responders against the
  baseline. TLS hides content, not existence; a workstation's
  first-ever TLS session with an address is a fact worth having
  regardless of what the handshake shows.

JA3 and JA3S. JA3, published by Salesforce in 2017, fingerprints a
TLS client from its ClientHello: it concatenates five fields - the
TLS version, the offered cipher suites, the extension types, the
supported elliptic curves, and the EC point formats - in the order
sent, and takes the MD5 hash of that string, ignoring GREASE
values. JA3S applies the same idea to the server's ServerHello, so
a JA3/JA3S pair characterises a client-server combination. In Zeek
these values appear in `ssl.log` when the corresponding JA3
logging policy or package is loaded - they are not base fields, so
confirm your deployment actually emits them before writing a hunt
around them.

JA3's weakness, stated plainly: because JA3 hashes fields in the
order sent, any client that randomises extension order - as Chrome
has done since 2023 - produces many JA3 values for one piece of
software. JA3 remains useful for non-browser tooling (malware,
scripts, and libraries with fixed hellos) and for matching
known-bad fingerprints shared as intelligence, but a JA3 alone no
longer identifies a browser family reliably, and a JA3 match is an
indicator to investigate, never proof of a specific malware.

JA4 and the JA4+ family. JA4, published by FoxIO in 2023 as part
of the JA4+ fingerprinting suite, was designed against that
weakness: it sorts the cipher suites and extensions before
hashing, so ordering randomisation does not change the result. A
JA4 value is a three-part string joined by underscores - a
human-readable first part encoding the transport (`t` for TLS over
TCP, `q` for QUIC, `d` for DTLS), the TLS version, whether an SNI
was present, the counts of cipher suites and extensions, and the
first ALPN value; then a truncated SHA-256 hash of the sorted
cipher suites; then a truncated SHA-256 hash of the sorted
extensions together with the signature algorithms. The family
extends the same approach to the server side (JA4S) and to other
protocols. The TLS client method, JA4 itself, is released under
the BSD 3-Clause licence; other JA4+ methods use the FoxIO
licence - check terms before building a product on them. In
practice: prefer JA4 where your tooling emits it, keep JA3 for
intelligence matching and for the long tail of non-browser
clients, and treat either fingerprint as a client-software
signal to combine with destination and behaviour - never as an
identity.

### Suricata: rules, EVE, and alert triage

Suricata complements Zeek: where Zeek records what happened,
Suricata judges traffic against rules and records its verdicts.
Understanding a verdict means reading the rule that produced it.

Rule structure. A Suricata rule is one logical line: a header
that selects traffic, and options in parentheses that refine the
match and describe the alert.

```
alert tcp $HOME_NET any -> $EXTERNAL_NET 6667 (msg:"ET TROJAN Likely Bot Nick in IRC"; flow:established,to_server; content:"NICK"; classtype:trojan-activity; sid:2008124; rev:2;)
```

| Part | In the example | Meaning |
|---|---|---|
| Action | `alert` | What to do on a match (also `drop` in IPS mode, `pass`, `reject`) |
| Protocol | `tcp` | Transport or application protocol the rule applies to (`http`, `tls`, `dns` and others are first-class in Suricata) |
| Source / port | `$HOME_NET any` | Variables such as `$HOME_NET` and `$EXTERNAL_NET` come from the sensor configuration - the same rule means different traffic on a differently configured sensor |
| Direction | `->` | Rules are directional; `<>` matches both ways |
| Destination / port | `$EXTERNAL_NET 6667` | The responder side the header selects |
| `msg` | `"ET TROJAN ..."` | The alert text; by convention the first option, with the ruleset prefix first |
| Match options | `flow:...; content:"NICK";` | The actual detection logic: flow state, content matches, and protocol-field (sticky buffer) inspections |
| `classtype` | `trojan-activity` | The rule's classification; the classification configuration maps each classtype to a long name and a priority |
| `sid` / `rev` | `2008124` / `2` | The signature ID, unique per rule, and its revision - incremented when the rule changes. Cite both when reporting an alert; a sid without a rev is an incomplete reference |
| `reference` | (not shown) | Where present, a pointer to documentation about the rule or the activity |

SID and revision discipline for local rules: allocate local rules
from a sid range your ruleset provider does not use, never reuse a
retired sid for a different detection, and increment `rev` on
every change - analysts and ticketing systems join history on sid,
so collisions and silent edits corrupt that history.

EVE JSON. Suricata's EVE output writes every record type as one
JSON object per line in `eve.json`, discriminated by the
`event_type` field. Record types include `alert`, `flow`, `dns`,
`http`, `tls`, `files`, `anomaly`, and `stats`, depending on which
outputs the configuration enables. Consequences for analysis:

- Because everything is JSON, `jq` is the working tool:

```bash
# Alert counts by signature
jq -r 'select(.event_type=="alert") | .alert.signature' \
  eve.json | sort | uniq -c | sort -rn | head -30

# Every record for one internal host, in time order
jq -c 'select(.src_ip=="10.0.0.25" or .dest_ip=="10.0.0.25")' \
  eve.json | head -50
```

Alert triage on the network side. Work an alert in this order:

2. Pull the full flow from EVE and the matching `conn.log` row:
   direction, duration, bytes each way, connection state. Most
   false positives die here - the pattern matched, the behaviour
   around it is ordinary.
4. Ask the corroboration question: does Zeek show the same
   behaviour independently (a DNS name, a TLS session, a file
   transfer), and does host telemetry show a plausible process?
Thresholding and suppression basics. Suricata supports rate and
suppression controls so known noise does not drown signal: rules
can carry a `threshold` option (for example, alert only after a
count of matches within a number of seconds, tracked per source
or per destination), and the threshold configuration file can
suppress alerts entirely for a given generator/sid and source or
destination, or rate-limit them. Discipline:

- Suppress the narrowest tuple that expresses the benign case
  (sid + specific host), never a whole classtype or ruleset family.
- Prefer thresholding (alert me when it happens a lot) over
  suppression (never tell me) for anything that could be an early
  intrusion symptom - scans and authentication failures included.
ET Open provenance. The Emerging Threats Open ruleset is the free,
public ruleset maintained by the Proofpoint Emerging Threats team
and the most common rule source on Suricata sensors; the `ET`
prefix in rule messages and the 2xxxxxx sid range in the example
above reflect that provenance. Know which ruleset and which
revision your sensor loaded, and when it last updated: an alert
report that cannot name its ruleset version cannot be reproduced,
and a sensor running month-old rules is a sensor-health finding.
Commercial ET Pro and other feeds extend coverage; the triage
method is identical regardless of feed.

### Flow analysis

Flow records are exported by routers and switches, which makes
them the only network telemetry available for segments with no
sensor. NetFlow v5 defined a fixed record format; NetFlow v9 made
records template-based and extensible; IPFIX (the IETF standard
developed from v9) uses the same template model with a standard
information-element registry.

Core fields at survey depth - a flow record is keyed by the
classic tuple and carries counters:

| Field (IPFIX name / NetFlow v9 name) | Meaning |
|---|---|
| `sourceIPv4Address` / `IPV4_SRC_ADDR` | Flow source address |
| `destinationIPv4Address` / `IPV4_DST_ADDR` | Flow destination address |
| `sourceTransportPort` / `L4_SRC_PORT` | Source port |
| `destinationTransportPort` / `L4_DST_PORT` | Destination port |
| `protocolIdentifier` / `PROTOCOL` | IP protocol number (6 TCP, 17 UDP, 1 ICMP) |
| `octetDeltaCount` / `IN_BYTES` | Bytes in the flow |
| `packetDeltaCount` / `IN_PKTS` | Packets in the flow |
| `tcpControlBits` / `TCP_FLAGS` | Cumulative TCP flags seen in the flow |
| Flow start / end timestamps (IPFIX `flowStartSeconds` / `flowEndSeconds`; v9 `FIRST_SWITCHED` / `LAST_SWITCHED`) | When the flow began and ended at the exporter |

The analyses flow supports well: top talkers (rank pairs and
single hosts by bytes over a window - exfiltration staging and
rogue bulk movers surface here, alongside the legitimate bulk
movers the baseline must already name); fan-out (one internal host
contacting many external addresses, or many internal hosts on one
service port - the flow shape of scanning and of some C2
rendezvous patterns); and fan-in (many internal hosts contacting
one rare external address - a shared C2 destination, a phishing
landing, or a newly popular legitimate service, separated by the
baseline and the DNS record).

Flow versus Zeek logs - what each loses:

| Property | Flow records | Zeek logs |
|---|---|---|
| Coverage | Everywhere a router or switch exports - estate-wide | Only where a sensor sees the traffic |
| Protocol meaning | None: ports suggest services, nothing confirms them | Confirmed `service`, names, SNI, certificates, URIs, hashes |
| Connection outcome | Flags are cumulative per flow; no equivalent of `conn_state` semantics | Full state and history model |
| Sampling | Commonly sampled (1-in-N) on busy links: small flows vanish, counts are estimates | Unsampled where the sensor keeps up; loss shows as gaps (`missed_bytes`, `g` in history) |
| Timing | Export delay and active/inactive timeouts chop long flows into multiple records | One record per connection as Zeek defines it |
| Cost and retention | Tiny per record; years of retention are realistic | Larger per record; packets dwarf both |

Use flow to find where to look and to cover the segments Zeek
cannot see; use Zeek to say what the traffic was.

ATT&CK mapping for this section: bulk movement out of the network
fits T1048 (Exfiltration Over Alternative Protocol) when it rides
a protocol other than the C2 channel; tool and payload downloads
into the network fit T1105 (Ingress Tool Transfer); traffic
through intermediary proxies and relays fits T1090 (Proxy).

### Packet work

Logs answer most questions. Packets answer the rest - what exactly
was in the request, whether the protocol log told the truth, what
a custom protocol is doing - at the highest cost in storage and
time, so packet work is the last resort, used deliberately.

Wireshark display filters filter already-captured packets and can
be changed freely; they use dissector field names. Core syntax:

| Display filter | Matches |
|---|---|
| `ip.addr == 10.0.0.25` | Any packet to or from that address |
| `ip.src == 10.0.0.25 && tcp.port == 443` | From that address, on TCP port 443 either side |
| `tcp.flags.syn == 1 && tcp.flags.ack == 0` | SYN packets without ACK - connection attempts |
| `dns` | Every packet the DNS dissector decoded, on any port |
| `dns.qry.name contains "example"` | DNS queries whose name contains the string |
| `dns.flags.rcode == 3` | DNS responses with NXDOMAIN |
| `http.request.method == "POST"` | HTTP POST requests |
| `tls.handshake.type == 1` | TLS ClientHello messages |
| `tls.handshake.extensions_server_name contains "example"` | ClientHellos whose SNI contains the string |
| `tcp.stream eq 42` | The single TCP conversation with stream index 42 |

The classic trap: `ip.addr != 10.0.0.25` does not mean "packets
not involving that host", because a packet has two addresses and
one of them almost always differs. Write `!(ip.addr == 10.0.0.25)`
for exclusion.

`tshark` is the same engine on the command line; the same display
filter is passed with `-Y`, and field extraction with `-T fields`:

```bash
tshark -r capture.pcap -Y 'dns.flags.response == 1' \
  -T fields -e frame.time -e ip.src -e dns.qry.name -e dns.a
```

tcpdump and capture filters use BPF syntax, a different and much
smaller language, applied at capture time - packets it rejects
are gone, which is why capture filters stay broad:

```bash
tcpdump -i eth0 -nn 'host 10.0.0.25 and tcp port 443'
tcpdump -r capture.pcap -nn 'udp port 53'
```

BPF primitives are `host`, `net`, `port`, `portrange`, and the
protocol qualifiers `tcp`, `udp`, `icmp`, combined with `and`,
`or`, `not`. Never paste a Wireshark display filter into a BPF
field or the reverse: the syntaxes look similar and are not
compatible.

When full PCAP is worth its cost:

- A protocol log and reality disagree, and the bytes must arbitrate.
- A custom or unknown protocol (the unset-`service` case) must be
  characterised by hand.
- A detection is being developed and needs ground truth to test
  against.
- Otherwise, indexed metadata - Zeek logs, EVE, flow - is faster,
  cheaper, and usually sufficient. Reaching for packets first is
  the most common way NSM analysts lose hours.

Arkime, at survey level, is the common middle ground: it captures
packets, indexes them with session metadata (its SPI data), and
lets an analyst pivot from a session search to only the packets of
that session. Security Onion is the common platform that bundles
this skill's stack - Zeek, Suricata, and Elastic-based analysis -
as one deployable sensor and management system; most small and
mid-size programmes run NSM on it or a close equivalent, and the
analysis method in this skill is the same either way.
### Sensor health as a finding

| Signal | Where it shows | What it means |
|---|---|---|
| Packet drops at capture | Sensor capture statistics; Suricata `stats` records in EVE; Zeek capture-loss reporting where loaded | The sensor is oversubscribed or under-resourced; every log from the window is a sample, not a record |
| Non-zero `missed_bytes` | `conn.log` rows | Content gaps on that connection: protocol analysis past the gap is unreliable, and byte counts understate |
| `g` letters multiplying | `conn.log` `history` across many connections | Systemic loss, not per-connection bad luck - escalate as a sensor problem |
| Asymmetric routing blindness | Connections stuck in states like `S1` or `OTH`, one direction's bytes always zero, `SHR` / `RSTRH` states appearing | The sensor sees one direction only; state-based and byte-based conclusions are invalid until placement or routing is fixed |
| Clock skew | Timestamps that disagree across sensor, SIEM, and hosts for the same connection | Timelines built across sources are wrong by the skew; fix NTP before correlating |
| Ruleset or software staleness | Ruleset version and update timestamps; sensor version inventory | Detection coverage is the coverage of the day the updates stopped |
| SPAN loss under load | Switch SPAN drop counters; gaps that correlate with traffic peaks | The cheapest feed fails exactly when traffic is most interesting - during incidents and floods |
| Silent segments | Segments in the inventory with zero records of any type | Either truly idle or truly unmonitored; the programme must know which |

Report sensor health with the same Evidence -> Finding -> Path
rigour as an intrusion: the drop counter, the window, and the
analysis conclusions the gap invalidates.

## Tooling

| Tool | Role in this skill | Notes |
|---|---|---|
| Zeek | Passive monitor producing the transaction-log dataset | Open source; analysis is driven by its scripts and packages; logs join on `uid` |
| `zeek-cut` | Column extraction from Zeek text logs by field name | Reads the `#fields` header; `-d` converts timestamps; use `jq` instead for JSON-format logs |
| Suricata | Signature IDS/IPS producing alerts and EVE JSON records | Open source (OISF); configuration in `suricata.yaml`; rules managed and updated with `suricata-update` |
| Emerging Threats Open rules | Default public ruleset for Suricata | Maintained by Proofpoint ET; know the loaded version and update time |
| RITA | Beacon, long-connection, strobe, and DNS analysis over Zeek logs | Open source, from Active Countermeasures; scores rank pairs for triage, they do not convict |
| Wireshark | Graphical packet analysis | Display filters are non-destructive; the reference for dissector field names |
| `tshark` | Command-line packet analysis and field extraction | Same engine and display-filter language as Wireshark; scriptable over capture files |
| `tcpdump` | Packet capture and quick BPF filtering | BPF capture-filter syntax, not display-filter syntax; broad filters at capture time |
| Arkime | Indexed full-packet capture with session metadata search | Suits estates that need packet answers at scale without raw-file workflows |
| Security Onion | Integrated NSM platform bundling Zeek, Suricata, and Elastic-based analysis | The common deployment vehicle for this stack in small and mid-size programmes |
| NetFlow / IPFIX collectors | Flow record collection and query (for example `nfdump`/NfSen-family and commercial collectors) | Collector and query syntax vary; the field model in this skill is the portable part |
| Elastic / Splunk / equivalent SIEM | Indexed query over Zeek, EVE, and flow at estate scale | Where cross-sensor and long-window questions belong; name the platform and window in every reported result |

Tooling cautions:

- A tool's output format is part of the evidence. Record versions
  (Zeek, Suricata, ruleset, RITA) alongside results; field
  availability - JA3 and JA4 logging in Zeek, EVE record types in
  Suricata - is version- and configuration-dependent.
## Evidence & reporting

Write every network finding as Evidence -> Finding -> Path.

- Evidence: the records themselves, quoted or excerpted with their
  source log, sensor, and window - the `conn.log` rows with `uid`
  values, the `dns.log` names, the `ssl.log` handshake fields, the
  Suricata alert with its `sid` and `rev`, the flow records, and
  the sensor-health state (drops, `missed_bytes`) that qualifies
  how much the records can be trusted.
- Finding: the conclusion the evidence supports, at the strength
  the evidence supports. "Host 10.0.0.25 made 1,440 connections of
  near-identical size to one external address at 60-second
  intervals across 24 hours" is a finding. "Host is infected with
  X" is a claim network evidence alone almost never supports.
- Path: how the finding was reached and where it leads - the
  queries, filters, and pivots used, the benign explanations
  tested and why they failed, the ATT&CK technique the behaviour
  maps to where the mapping is certain, and the next evidence
  (usually host telemetry) that would confirm or refute it.

Reporting rules specific to network evidence:

- Name the sensor and the window for every statement, and state
  blind spots (asymmetric routing, TLS 1.3 certificate encryption,
  sampled flow, retention limits) in the report itself - a
  conclusion is only as wide as the visibility behind it.
- Preserve the artefacts: log excerpts, exact queries, ruleset
  version, and any packet captures relied on, with hashes for
  captures that may carry evidentiary weight.

A compact finding, as a model:

| Element | Content |
|---|---|
| Evidence | 1,440 `conn.log` rows over 24h, one internal host to one external address on TCP 443, median interval 60s, `orig_bytes` 180-220 per connection; matching `ssl.log` rows with a self-signed certificate (`subject` equal to `issuer`, `validation_status` self signed) and a JA3 value seen from no other host; sensor drop counters at zero for the window |
| Finding | The pattern is beaconing command and control (ATT&CK T1071) with high confidence at the network level; the implant family cannot be determined from network evidence |
| Path | Cleared against baseline (no business software on the host contacts this address; the address appears in no other host's traffic); next step is host telemetry to identify the owning process, and egress blocking of the destination pending that result |

## Defence notes

- Protect the sensors. A sensor sees everything and is therefore
  a high-value target: management interfaces on a dedicated,
  restricted network; no general-purpose services; prompt patching;
  and integrity monitoring on the sensor's own logs and rulesets.
- Protect the data. Monitoring records map the estate and its
  people's behaviour: encrypt in transit and at rest, restrict
  query access by role, log queries, and enforce the retention
  schedule - deletion is a control, not housekeeping.
- Keep a detection for the boring failures: sensor down, feed
  down, ruleset stale, disk full, clock skewed. Most real-world
  NSM blindness is operational, not adversarial.
- Tune in the open: threshold and suppression changes go through
  the same review as rule changes, with reasons recorded, so the
  programme can explain any blind spot it deliberately accepted.
## Common mistakes

- Reading an alert message as a conclusion. The message is the
  rule author's expectation; the flow, the logs, and the baseline
  decide this instance.
- Treating `service` unset as "no protocol, nothing happened" -
  or as proof of malice. It means Zeek confirmed nothing; context
  decides which way that cuts.
- Reading TCP meaning into UDP `conn_state` values. UDP states
  are flow-semantics summaries; `S0` is the normal shape of a
  one-way UDP flow.
- Scoring beacons on connection count alone. Twenty connections in
  a minute is a burst; twenty connections evenly across a day is
  a cadence. Persistence across the window is the signal.
- Calling `NXDOMAIN` volume a DGA without reading the names.
  Search-domain expansion and misconfiguration generate the same
  count with entirely innocent names.
- Blocking a CDN address on a destination-rarity argument. Shared
  infrastructure makes the address the least identifying field
  available.

## Worked walkthrough

End to end on synthetic lab telemetry: generate a Zeek-style
connection log containing one regular beacon and one long DNS
query among ordinary traffic, then detect both with a small
analyzer. The same logic then points at real sensor output
unchanged.

1. Generate the lab log. Timestamps are epoch seconds; the
   beacon host connects every 60 seconds with almost no jitter,
   which is the shape beacon analysis looks for:

```python
# make_lab_conn.py - synthetic conn.log-style records (TSV).
rows = []
base = 1_767_225_600  # fixed lab epoch, reproducible output
for i in range(12):   # beacon: 60s interval, tiny jitter
    rows.append((base + i * 60 + (i % 2), "10.0.0.9", "203.0.113.7", 443, "ssl"))
for i, gap in enumerate([17, 240, 55, 900, 31, 480]):  # human-ish
    rows.append((base + sum([17, 240, 55, 900, 31, 480][:i + 1]),
                 "10.0.0.10", "198.51.100.4", 443, "ssl"))
rows.append((base + 300, "10.0.0.9", "10.0.0.53", 53, "dns"))
with open("conn.tsv", "w") as fh:
    fh.write("ts\torig\tresp\tresp_port\tservice\n")
    for r in sorted(rows):
        fh.write("\t".join(map(str, r)) + "\n")
print(f"wrote {len(rows)} records")
```

2. Analyze it. Beacon score here is the coefficient of
   variation of inter-arrival times — near zero means machine
   regularity. (The long-DNS-query check runs against the
   capture in step 3.)

```python
# analyze_conn.py - beacon regularity + long-DNS checks.
import csv, statistics, collections
by_pair = collections.defaultdict(list)
for row in csv.DictReader(open("conn.tsv"), delimiter="\t"):
    by_pair[(row["orig"], row["resp"], row["resp_port"])].append(float(row["ts"]))
findings = []
for pair, stamps in by_pair.items():
    if len(stamps) < 6:
        continue
    gaps = [b - a for a, b in zip(sorted(stamps), sorted(stamps)[1:])]
    cv = statistics.pstdev(gaps) / statistics.mean(gaps)
    if cv < 0.10:
        findings.append((pair, round(cv, 4), len(stamps)))
for pair, cv, n in findings:
    print(f"BEACON {pair[0]} -> {pair[1]}:{pair[2]} cv={cv} conns={n}")
assert findings and findings[0][0][0] == "10.0.0.9"
assert all(f[0][0] != "10.0.0.10" for f in findings)
print("beacon host flagged; irregular host stayed silent")
```

```bash
python3 make_lab_conn.py && python3 analyze_conn.py
```

3. Point the same questions at real sensor output. Zeek
   replays a capture into logs; `tshark` extracts DNS query
   names for the length check; Suricata validates a rule file
   before it ever touches a live interface:

```bash
zeek -r lab.pcap                      # writes conn.log, dns.log, ...
tshark -r lab.pcap -Y dns -T fields -e dns.qry.name \
  | awk '{ if (length($0) > 50) print length($0), $0 }'
suricata -T -S lab.rules -l ./suricata-out   # -T = test mode only
```

Expected result: the analyzer prints one `BEACON` line for
`10.0.0.9` with a coefficient of variation near zero and stays
silent on the irregular host. If both hosts flag, the threshold
is wrong for that network's baseline — tune against known-good
telemetry, never against the alert you wanted to see.

## Self-check

- [ ] The monitoring mandate, in-scope segments, inspection depth,
      privacy limits, and retention were recorded before work began.
- [ ] Sensor visibility was proven with known traffic, and blind
      spots (asymmetry, tunnels, unmonitored segments) are written down.
- [ ] Sensor health for the window was checked: drops, `missed_bytes`,
      clock sync, ruleset currency.
- [ ] A per-role baseline exists for the segment and window used.
- [ ] Every alert disposition cites the rule (`sid` and `rev`) and the
      traffic that supports the disposition.
- [ ] Each lead was pivoted across logs on `uid` and on content
      identifiers before any conclusion was drawn.
- [ ] Beacon claims rest on interval, size, duration, and persistence
      together - not on periodicity or connection count alone.
- [ ] Benign periodic software, backups, resolvers, CDNs, host sleep,
      and business-hours patterns were tested before escalation.
- [ ] DNS claims distinguish tunnelling, DGA, fast-flux, and ordinary
      resolver and CDN behaviour.
- [ ] TLS claims respect TLS 1.3 limits: no certificate conclusions
      where no certificate was visible.
- [ ] JA3 and JA4 values are reported as client-software signals,
      never as identities or proof of a malware family.
- [ ] Network findings stop where network evidence stops; the host
      question is named and handed over, not assumed.
- [ ] Findings are written as Evidence -> Finding -> Path, with
      queries, windows, sensors, and ruleset versions preserved.
- [ ] Suppressions or thresholds created during the work have an
      owner, a reason, and an expiry.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- Zeek documentation (docs.zeek.org): the logging framework and log-file catalogue; `Conn::Info` in base/protocols/conn/main.zeek for `conn.log` fields, `conn_state` values, and `history` letters; `DNS::Info` in base/protocols/dns/main.zeek for `dns.log` fields; `SSL::Info` in base/protocols/ssl/main.zeek for `ssl.log` fields; the corresponding record definitions for `http.log`, `x509.log`, `files.log`, `notice.log`, `weird.log`, and `dpd.log`.
- Suricata documentation (docs.suricata.io): rule format and rule options including `msg`, `classtype`, `sid`, and `rev`; EVE JSON output and its record types; classification configuration; threshold and suppression configuration.
- Proofpoint Emerging Threats: ET Open ruleset documentation and rule provenance (the `ET` message prefix and sid allocation).
- Active Countermeasures: RITA (Real Intelligence Threat Analytics) documentation and repository - beacon, long-connection, strobe, and DNS analyses over Zeek logs, and the concept of a 0-to-1 beacon score; AC-Hunter product documentation.
- SANS Institute: network security monitoring course and whitepaper material, including the collection, analysis, and escalation model for NSM programmes.
- Richard Bejtlich, The Practice of Network Security Monitoring (No Starch Press, 2013): the foundational practitioner text for the NSM model of session data, transaction logs, alerts, and packet capture.
- Salesforce engineering (John Althouse, Jeff Atkinson, Josh Atkins), JA3 (2017): TLS client fingerprinting from ClientHello fields, reference implementation in the Salesforce JA3 repository on GitHub; JA3S for the server side.
- FoxIO (John Althouse), JA4+ network fingerprinting (2023): JA4 TLS client fingerprint design - sorted cipher and extension lists, readable three-part format - and the JA4+ family including JA4S, with JA4 under the BSD 3-Clause licence and other family methods under the FoxIO licence.
- Wireshark documentation: display-filter reference (field names and operators), and the distinction between display filters and BPF capture filters; `tshark` documentation for command-line field extraction.
- tcpdump and libpcap documentation: BPF capture-filter syntax and primitives.
- Security Onion documentation: the integrated Zeek, Suricata, and Elastic-based NSM platform.
- Cisco NetFlow v9 specification (RFC 3954) and the IETF IPFIX standard (RFC 7011) with the IANA IPFIX information-element registry: flow record fields, the template model, and the distinction between fixed-format v5 and template-based v9/IPFIX.
- MITRE ATT&CK Enterprise: T1071 Application Layer Protocol (including T1071.004 DNS), T1105 Ingress Tool Transfer, T1048 Exfiltration Over Alternative Protocol, T1568 Dynamic Resolution (including T1568.002 Domain Generation Algorithms), and T1090 Proxy.

### Verified primary links

> [!TIP]
> Field names come from the record definitions, not from memory.
> Check `Conn::Info` and the EVE output reference for the version
> your sensor actually runs.

- Zeek, `base/protocols/conn/main.zeek` — `Conn::Info` fields,
  `conn_state` values, and `history` letters for `conn.log`.
  https://docs.zeek.org/en/lts/scripts/base/protocols/conn/main.zeek.html
- Book of Zeek — logging framework and the full log-file catalogue.
  https://docs.zeek.org
- Suricata, *Eve JSON Output* — EVE record types and output
  configuration. https://docs.suricata.io/en/suricata-7.0.15/output/eve/eve-json-output.html
- Suricata documentation — rule format, rule options, and
  threshold/suppression configuration. https://docs.suricata.io
- Wireshark — display-filter reference and `tshark` field
  extraction. https://www.wireshark.org
- tcpdump / libpcap — BPF capture-filter syntax and primitives.
  https://www.tcpdump.org
- RFC 7011, *Specification of the IP Flow Information Export
  (IPFIX) Protocol* — template-based flow records.
  https://www.rfc-editor.org/rfc/rfc7011
- RFC 3954, *Cisco Systems NetFlow Services Export Version 9* —
  the template model IPFIX generalised.
  https://www.rfc-editor.org/rfc/rfc3954
- RITA (Active Countermeasures) — beacon, long-connection, and DNS
  analysis over Zeek logs. https://github.com/activecm/rita
- FoxIO JA4+ — TLS client fingerprinting family succeeding JA3.
  https://github.com/FoxIO-LLC/ja4
- Security Onion — integrated Zeek/Suricata NSM platform
  documentation. https://securityonion.net
- MITRE ATT&CK — application-layer protocol, DNS, and proxy
  technique framing. https://attack.mitre.org

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

network-security-monitoring - read Zeek or Suricata logs and find the signal.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/network_monitoring.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py network-monitoring --help
```

Sinopsis: `usage: network_monitoring [-h] [--kind {auto,zeek,suricata}] [--evidence EVIDENCE] log`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py network-monitoring access.log
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py network-monitoring --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--kind {auto,zeek,suricata}` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
