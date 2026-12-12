---
name: offensive-http3-attacks
description: Offensive HTTP/3 and QUIC assessment for authorized engagements: version-negotiation and downgrade testing, 0-RTT replay, connection migration and connection-ID abuse, QPACK issues, gateway translation smuggling, Alt-Svc attacks, and UDP amplification and state-exhaustion checks. Use when an authorized target serves HTTP/3 or QUIC and you need to test the transport and translation layers, not just the application.
---

# HTTP/3 and QUIC Attacks

> HTTP/3 did not remove the old web attack classes; it moved them. The transport is new (QUIC over UDP, TLS 1.3 built in, connections named by IDs instead of addresses), the header compression is new (QPACK), and almost every production deployment still translates HTTP/3 back to HTTP/2 or HTTP/1.1 somewhere — and that translation seam, plus the protocol features TCP never had (0-RTT, migration, version negotiation), is where the real surface lives.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

HTTP/3 (RFC 9114) runs over QUIC (RFC 9000), a transport protocol that replaces the TCP + TLS stack with a single UDP-based protocol: encryption is mandatory and integrated (RFC 9001 carries the TLS 1.3 handshake inside QUIC packets), loss recovery and congestion control are specified in RFC 9002, streams are multiplexed without cross-stream head-of-line blocking, connections are identified by connection IDs rather than the address 4-tuple, and a resumed connection can carry application data in its very first flight (0-RTT). Header compression uses QPACK (RFC 9204), a redesign of HPACK that tolerates out-of-order delivery by allowing header blocks to *block* waiting for dynamic-table state.

Every one of those design decisions creates assessment surface that does not exist in HTTP/1.1 or HTTP/2:

- **A new negotiation surface.** QUIC versions are negotiated with unauthenticated Version Negotiation packets; HTTP versions are negotiated through Alt-Svc advertisements and ALPN. Both can be probed, and both raise downgrade questions — some answered by the RFCs, some left to implementations.
- **A replayable first flight.** 0-RTT early data is replayable by design (RFC 9001, Section 9.2 says so explicitly). Whether that matters depends entirely on what the application lets clients do in early data and how anti-replay is implemented across a fleet.
- **Connections that move.** Connection migration deliberately decouples a connection from its source address. Path validation is the control that keeps that feature from becoming a redirection primitive, and it must be tested, not assumed.
- **Routing encoded in connection IDs.** Load balancers cannot fall back on the 4-tuple, so server connection IDs often encode routing information (the QUIC-LB design). That encoding, and the load balancer's handling of unknown or crafted IDs, is testable surface.
- **UDP economics.** QUIC servers must answer unauthenticated UDP datagrams. The RFC caps pre-validation responses at three times the bytes received (RFC 9000, Section 8.1) — implementations that miscount, or token handlers that validate anything, turn servers into reflectors.
- **A translation seam.** End-to-end HTTP/3 to the origin is rare. Edges terminate HTTP/3 and re-encode requests as HTTP/2 or HTTP/1.1 for backends. On a pure HTTP/3 path the classic request-smuggling primitive has no home — framing is explicit, streams are separate, headers are binary. At the translation boundary it comes back: every published HTTP/3 smuggling case so far lives in a gateway's re-encoding, not in HTTP/3 itself.
- **Young implementations.** The QUIC stacks in production are far younger than the TCP/TLS stacks they replace, several are still labelled experimental by their own vendors, and their CVE history (worker crashes, memory disclosure, pre-handshake memory leaks) reflects that.

This skill covers that surface at the depth an operator needs: enough protocol detail to craft and interpret probes by hand, the published research and CVEs that prove each class is real, and an honest label on every technique — **demonstrated** (public research or a CVE shows it working), **specified risk** (the RFC itself names the risk and the defence is implementation-dependent), or **theoretical** (follows from the design, no public demonstration known at the time of writing). Denial-of-service classes are covered at proof-of-concept level only: the goal is to show a limit is missing or miscounted with the smallest possible probe, never to actually exhaust a production service.

| Item | Detail |
|---|---|
| Slug | offensive-http3-attacks |
| Title | HTTP/3 and QUIC Attacks |
| Level | Operator |
| Primary flaw classes | Version-negotiation and downgrade abuse, 0-RTT replay, migration and path-validation flaws, connection-ID / load-balancer routing issues, UDP amplification and reflection, state exhaustion, HTTP/3-to-HTTP/1.1 translation smuggling, QPACK blocked-stream and table abuse, Alt-Svc poisoning |
| Layers in scope | QUIC transport (RFC 9000/9001/9002), HTTP/3 (RFC 9114), QPACK (RFC 9204), Alt-Svc discovery (RFC 9110, Section 10.3.3), TLS 1.3 early data (RFC 8446) |
| Governing specifications | RFC 8999, RFC 9000, RFC 9001, RFC 9002, RFC 9114, RFC 9204, RFC 9368, RFC 9369 |
| Founding research | Imperva Offensive Team, QUIC-LEAK (CVE-2025-54939); HAProxy HTTP/3 smuggling line (CVE-2023-25950, CVE-2024-53008, CVE-2026-33555); I0, "HTTP3 Request Smuggling With HAProxy" |
| Weakness mappings | CWE-444 (inconsistent interpretation of HTTP requests — translation smuggling), CWE-294 (authentication bypass by capture-replay — 0-RTT replay), CWE-400 (uncontrolled resource consumption — exhaustion classes), CWE-346 (origin validation error — token/amplification bypasses) |
| Proof standard | Smallest probe that proves the property; self-directed traffic only; DoS classes proven by measurement at trivial volume, never by sustained load |
| Honesty standard | Every technique labelled demonstrated, specified risk, or theoretical; no CVE, tool flag, or protocol claim without a source in Sources & references |

Key terms used throughout:

| Term | Meaning |
|---|---|
| QUIC | UDP-based, encrypted, multiplexed transport (RFC 9000); HTTP/3's substrate |
| Connection ID (CID) | Opaque identifier each endpoint chooses for its peer; names the connection independently of addresses |
| DCID / SCID | Destination / Source Connection ID fields in a packet header |
| Initial packet | Long-header packet that starts a connection and carries the TLS ClientHello in CRYPTO frames |
| Retry packet | Long-header packet a server sends to force address validation before the handshake proceeds |
| Version Negotiation packet | Unauthenticated long-header packet with version field 0x00000000 listing the server's supported versions |
| 0-RTT / early data | Application data sent in the first flight of a resumed connection, protected by a pre-shared key from a previous session ticket |
| 1-RTT | Normal post-handshake traffic; also the point at which full TLS guarantees apply |
| Transport parameters | Per-endpoint connection settings exchanged in the handshake (limits, timeouts, migration policy) |
| Path validation | PATH_CHALLENGE / PATH_RESPONSE exchange proving a peer can receive at a newly seen address |
| Migration | Continuing a connection from a new local address, using a fresh CID |
| Stateless reset | A packet that tells a peer its connection state is gone, authenticated by a per-CID token |
| QPACK | Header compression for HTTP/3 (RFC 9204); uses encoder and decoder unidirectional streams plus a dynamic table |
| Blocked stream | A stream whose header block references dynamic-table entries the decoder has not yet received, so decoding must wait |
| Alt-Svc | Advertisement (header field or frame) telling a client the same origin is available over another protocol, host, or port |
| Translation / downgrade leg | A gateway re-encoding an HTTP/3 request as HTTP/2 or HTTP/1.1 for a backend |
| Anti-amplification limit | RFC 9000 rule: before address validation, a server sends at most 3 bytes for every 1 byte received |
| qlog | Structured JSON event log format used by QUIC stacks for debugging and traffic analysis |

## When to use

Use this skill when any of the following applies during an authorized assessment:

- The target advertises HTTP/3 — an `alt-svc` response header naming `h3`, an HTTPS DNS record with `alpn="h3"`, or a successful QUIC handshake on UDP/443 — and the engagement covers infrastructure or protocol-layer flaws, not only application logic.
- The target terminates HTTP/3 at a CDN, load balancer, or reverse proxy (HAProxy, NGINX, Envoy, LiteSpeed, a cloud edge) and forwards to HTTP/2 or HTTP/1.1 backends, so a translation seam exists.
- The application accepts session resumption and the server may accept 0-RTT early data, especially for APIs with non-idempotent endpoints.
- The deployment is load-balanced across multiple QUIC backends, so connection-ID-based routing is in play.
- A recent QUIC-stack CVE (NGINX, LSQUIC, quiche, Netty, HAProxy) may apply to the target's versions and you need a safe validation method.
- UDP/443 is newly exposed and the client wants to know what changed in their attack surface when HTTP/3 was enabled — including whether their TCP-era monitoring and WAF coverage sees any of this traffic at all.
- The scope includes a QUIC-based non-HTTP service (for example DNS over QUIC or a MASQUE deployment) where the transport-layer sections of this skill apply unchanged.

Do not use this skill when:

- The target does not offer QUIC or HTTP/3 and cannot be induced to; the fallback versions are covered by the HTTP/1.1 and HTTP/2 testing already in your methodology.
- Authorization covers only the application layer and explicitly excludes the CDN, edge, or load-balancer tier you would need to probe.
- The only way to prove a point would be sustained traffic volume against production. Every DoS class in this skill has a low-volume proof; if you cannot find one for a specific target, record the class as untested rather than escalating volume.
- The target is a third party's shared edge PoP and the program rules prohibit transport-layer probing of shared infrastructure.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not send a single crafted QUIC packet until this gate is complete.

Record, in the engagement notes, at minimum:

| Field | What to record |
|---|---|
| Target origins | Hostnames and IP addresses in scope, and the UDP ports QUIC is expected on (443, sometimes 8443 or 4433) |
| Edge vs origin | Whether you are authorized to test the edge as served to the public, the origin directly, or both — and who operates each |
| Source addresses | The egress IPs you will send UDP from, agreed with the client where the engagement requires it |
| Volume ceiling | The maximum probe rate and total packet count agreed for the exhaustion classes; default is single-digit packets per proof |
| Replay permission | Explicit agreement that you may capture and re-send your own 0-RTT first flights against your own test accounts |
| Accounts | Test accounts for any authenticated early-data or migration testing; never replay or migrate another user's connection |
| Out of scope | Shared PoPs, other tenants on the same edge, and any spoofed-source-address testing — source spoofing is never performed; amplification is proven from response accounting, not by reflecting traffic at a third party |

Three scope rules are specific to this protocol family:

1. **No spoofed sources, ever.** Amplification and reflection properties are established by measuring what a server sends *to you* in response to *your* packets, and by code- or advisory-level analysis of the accounting. You never forge a victim's address to demonstrate the point.
2. **Your connections only.** Migration, replay, and connection-ID experiments run against connections and session tickets belonging to your own test clients and accounts.
3. **UDP is easy to mistake for an attack.** Even authorized QUIC probing can look like a UDP flood to upstream providers. Keep rates low, keep the engagement window and source IPs on file, and be ready to show the authorization record to the client's network team.

## Protocol primer: what an attacker actually sees

You cannot test what you cannot parse. This section is the minimum QUIC literacy the rest of the skill assumes. All of it is from RFC 8999, RFC 9000, RFC 9001, RFC 9002, RFC 9114, and RFC 9204.

### Packets, coalescing, and encryption levels

QUIC runs over UDP. One UDP datagram can carry several QUIC packets back to back (**coalescing**) — during connection setup a server commonly coalesces an Initial and a Handshake packet into one datagram. Packets come in two header forms:

- **Long header** packets are used before keys are fully established: Initial, 0-RTT, Handshake, Retry, and Version Negotiation. They carry visible version, DCID, and SCID fields.
- **Short header** packets carry 1-RTT data after the handshake. They carry only a DCID (the length is negotiated out of band) and are encrypted, including most of the header beyond the first byte.

Encryption levels matter to testing because they decide what you can read or forge at each stage:

| Level | Keys derived from | What it protects | What an assessor can do |
|---|---|---|---|
| Initial | A salt and the client's original DCID (public values, RFC 9001, Section 5) | Initial packets | Anyone can decrypt and forge Initial packets — the keys are computable from the DCID in the packet itself. Initial encryption deters casual tampering and ossification, not attackers |
| 0-RTT | Resumption PSK from a prior session ticket | Early application data | Replayable by anyone who captures the packet; no forward secrecy |
| Handshake | TLS 1.3 handshake secrets | Handshake packets | Readable only by the endpoints |
| 1-RTT | TLS 1.3 application secrets | Everything after setup | Readable only by the endpoints; header protection also encrypts the packet number |

The single most misunderstood fact in QUIC security: **Initial packet protection is not authentication.** Because the Initial keys are derived from a public salt and the DCID printed in the packet, any on-path or off-path party who can see or guess the DCID can construct valid Initial packets. Everything the protocol needs to keep attackers out before the handshake — address validation, the anti-amplification limit, Retry tokens — exists precisely because Initial packets are forgeable.

### Versions

| Version value | Meaning | Source |
|---|---|---|
| `0x00000000` | Reserved: marks a Version Negotiation packet | RFC 8999 |
| `0x00000001` | QUIC version 1 | RFC 9000 |
| `0x6b3343cf` | QUIC version 2 (same machinery, different salts, keys, and some packet-type bits) | RFC 9369 |
| `0x?a?a?a?a` pattern (each nibble `a` varies) | Reserved GREASE versions; endpoints advertise them so intermediaries cannot ossify on a fixed list | RFC 9287 |
| Draft values such as `0xff00001d` | Pre-standard draft versions; still seen from old stacks and useful as probes | IETF draft history |

A client starts a connection by choosing a version and sending an Initial in it. If the server does not support that version, it replies with a Version Negotiation packet listing what it does support. That reply is **unauthenticated** — it is sent before any keys exist. RFC 9368 (Compatible Version Negotiation) later added a mechanism that authenticates the negotiation inside the handshake for compatible version pairs, so a forged Version Negotiation packet cannot silently steer a client to a weaker version when both endpoints support RFC 9368. Whether a given stack implements RFC 9368 is a testable property, covered in the downgrade deep dive.

### Frames an assessor should recognize

QUIC data is carried in frames inside packets. The frames with direct security relevance:

| Frame | Purpose | Why it matters here |
|---|---|---|
| CRYPTO | Carries TLS handshake bytes | Handshake manipulation and fingerprinting |
| STREAM | Carries stream data with offset and FIN bit | HTTP/3 request/response bodies ride here |
| ACK | Acknowledges received packet ranges | ACK-range handling has produced congestion-control and accounting bugs |
| PATH_CHALLENGE / PATH_RESPONSE | Path validation (8 bytes of opaque data echoed back) | The control that makes migration safe |
| NEW_CONNECTION_ID / RETIRE_CONNECTION_ID | Issues and retires CIDs for the peer to use | CID pool size, reuse, and linkability |
| NEW_TOKEN | Gives the client a token for address validation on a future connection | Token validation quality decides amplification exposure on resumed connections |
| CONNECTION_CLOSE | Terminates with an error code | Error-code behaviour is a fingerprint and an oracle |
| MAX_DATA / MAX_STREAM_DATA / MAX_STREAMS | Flow-control credits | Limit handling is exhaustion surface |
| RESET_STREAM / STOP_SENDING | Per-stream teardown | Stream-state cleanup bugs live here |
| HANDSHAKE_DONE | Server confirms handshake completion | Migration is only permitted after confirmation |
| DATAGRAM | Unreliable datagram extension (RFC 9221) | Present in some stacks; separate surface when enabled |

### Transport parameters

During the handshake each endpoint sends transport parameters (RFC 9000, Section 18.2). They are a fingerprint and a policy statement in one. The ones to record on every engagement:

| Parameter | ID | What to note |
|---|---|---|
| `max_idle_timeout` | 0x01 | Very long timeouts hold server state; zero means "disabled" |
| `max_udp_payload_size` | 0x03 | Oversized values interact with MTU handling (see the NGINX CVE-2024-34161 pattern) |
| `initial_max_data` | 0x04 | Connection flow-control window |
| `initial_max_streams_bidi` | 0x08 | Concurrent stream budget — your exhaustion ceiling reference |
| `disable_active_migration` | 0x0c | Present means the peer forbids active migration; absence plus working migration is expected, presence plus working migration is a finding |
| `active_connection_id_limit` | 0x0e | How many CIDs the endpoint will keep live; small values constrain migration testing |
| `preferred_address` | 0x0d | Server-directed migration target; check the offered address is the operator's own |
| `retry_source_connection_id` | 0x10 | Present when a Retry was used; ties the connection to the Retry exchange |
| `version_information` | (RFC 9368) | Present when compatible version negotiation is supported; its absence on a multi-version server is a downgrade-relevant observation |

### HTTP/3 in one page

HTTP/3 (RFC 9114) maps HTTP semantics onto QUIC streams:

- Each request/response exchange uses its own client-initiated bidirectional stream. There is no shared byte stream and no pipelining — the structural precondition for classic CL.TE / TE.CL smuggling does not exist on a pure HTTP/3 path.
- Field sections are QPACK-encoded and carried in HEADERS frames; bodies in DATA frames with explicit lengths. There is no chunked transfer coding in HTTP/3, and `transfer-encoding` is not a legal HTTP/3 field.
- Each side opens a control stream (unidirectional stream type 0x00) whose first frame is SETTINGS. Relevant settings: `SETTINGS_QPACK_MAX_TABLE_CAPACITY` (0x1), `SETTINGS_MAX_FIELD_SECTION_SIZE` (0x6), `SETTINGS_QPACK_BLOCKED_STREAMS` (0x7), `SETTINGS_ENABLE_CONNECT_PROTOCOL` (0x8), `SETTINGS_H3_DATAGRAM` (0x33).
- QPACK additionally uses an encoder stream (type 0x02) and a decoder stream (type 0x03). Both are critical streams: closing one is a connection error.
- Connection-level behaviour — GOAWAY (frame 0x7), connection close error codes in the 0x100–0x110 range (`H3_NO_ERROR` 0x100 through `H3_VERSION_FALLBACK` 0x110) — is observable in captures and in qlog output, and differences between stacks are fingerprinting material.
- Discovery is usually indirect: a client first connects over TCP, receives `alt-svc: h3=":443"`, and upgrades. HTTP/3 can also be discovered from HTTPS/SVCB DNS records, or attempted directly (browsers race both, "HTTPS eyeballing" in curl's terms).

### QPACK in one page

QPACK (RFC 9204) differs from HPACK in exactly the way that creates its attack surface. HPACK ran over TCP's single ordered byte stream, so encoder and decoder state stayed in lock-step. QUIC streams are independent and can arrive out of order, so QPACK splits state changes onto the encoder stream and lets header blocks reference entries the decoder may not have inserted yet. A header block whose **Required Insert Count** exceeds the decoder's current insert count cannot be decoded: the stream **blocks**. The decoder advertises how many streams it will tolerate in that state via `SETTINGS_QPACK_BLOCKED_STREAMS`, and the encoder MUST NOT create more blocked streams than that (RFC 9204, Section 2.1.2). Everything in the QPACK deep dive follows from implementations getting the accounting of that one mechanism wrong — or from the mechanism being usable, within spec, to park requests in a peer's memory.

## Workflow

```mermaid
flowchart TD
    A["0 · Authorization gate"] --> B["1 · Discovery and fingerprinting (passive and read-only)"] --> C["2 · Negotiation and downgrade testing"] --> D["3 · Session and 0-RTT testing"] --> E["4 · Migration and connection-ID testing"] --> F["5 · Translation-seam testing (gateway smuggling)"] --> G["6 · QPACK testing"] --> H["7 · Amplification and state-exhaustion proofs (low volume only)"] --> I["8 · Alt-Svc testing"] --> J["9 · Evidence, retest, and reporting"]
```

> **The principle:** The phases are ordered so that cheap, passive, and read-only work comes first and every later phase consumes facts recorded earlier. Do not skip Phase 1: half the findings in this area are visible in a handshake transcript and a settings frame, with no crafted traffic at all.

### Phase 0 — Authorization gate

Complete the Authorization & scope record. Confirm in writing: the origins, whether the edge tier is in scope, the source addresses you will send UDP from, the volume ceiling for exhaustion proofs, and permission to replay your own 0-RTT flights. If any of these is missing, stop here.

### Phase 1 — Discovery and fingerprinting (passive and read-only)

1. Collect Alt-Svc advertisements from the TCP service (headers on HTTP/1.1 and HTTP/2 responses, ALTSVC frames where offered) and from DNS HTTPS/SVCB records. Record every advertised protocol, port, `ma` (max-age), and `persist` value.
2. Complete ordinary HTTP/3 connections with two independent stacks (for example curl built on one QUIC library and aioquic) and record: negotiated QUIC version, ALPN (`h3`), the server's transport parameters, the HTTP/3 SETTINGS frame contents, the certificate, and the server's behaviour on a plain request.
3. Record which implementation you believe you are talking to, from converging weak signals: error codes and their text, GOAWAY behaviour, header ordering in responses, transport-parameter choices, and the public CVE history for that stack. Treat the identification as a hypothesis to confirm in later phases, not a fact.
4. Establish the fallback picture: what a client gets when UDP is blocked — which HTTP version, which TLS version, which WAF and logging path. Differences between the QUIC path and the fallback path (authentication, rate limiting, logging, ACLs) are findings in their own right.

### Phase 2 — Negotiation and downgrade testing

1. Probe version handling with unsupported, GREASE, and draft version values; record Version Negotiation responses and the offered version list.
2. Where a server supports both QUIC v1 and v2, test whether RFC 9368 compatible negotiation is in use and whether a forged Version Negotiation packet (sent from your own test client position, in a lab or with explicit permission on the engagement) can steer the outcome.
3. Test the HTTP-layer downgrade matrix: for each route of interest, compare behaviour over HTTP/3, HTTP/2, and HTTP/1.1 — status codes, ACL enforcement, header handling, rate limits. Any control enforced on one version and absent on another is a reportable inconsistency.

### Phase 3 — Session and 0-RTT testing

1. Determine whether the server issues session tickets and whether it accepts early data (an aioquic or curl client that attempts 0-RTT, plus qlog or keylog evidence of whether early data was accepted or rejected).
2. If early data is accepted, inventory what your own test account can do inside it. Identify any non-idempotent endpoint reachable in 0-RTT.
3. Replay your own captured first flight, unchanged, and observe whether the request is processed a second time. Vary one dimension at a time: replay to the same server instance versus a different PoP or backend (tests whether anti-replay state is shared), replay after the ticket's freshness window, replay from a different source address.
4. Record the server's use of the `425 (Too Early)` status (RFC 8470) and any `Early-Data` header handling at gateways behind the edge.

### Phase 4 — Migration and connection-ID testing

1. From your own connection, perform a legitimate migration (new source port, then new source address where the lab allows) and confirm the connection survives and path validation occurs.
2. Test the negative cases against your own connection only: packets from a new address without completing path validation must not cause the server to send your connection's data to the new address beyond the anti-amplification limit.
3. Record CID behaviour: how many CIDs the server issues (`active_connection_id_limit`, NEW_CONNECTION_ID frames), their lengths, whether they change across migration, and whether they appear structured (fixed prefixes, counters, low entropy) — the raw material for the QUIC-LB analysis.
4. In load-balanced deployments, test whether crafted or replayed CIDs (from your own connections) can steer packets to a chosen backend, break stickiness, or reach a backend the load balancer intended to drain.

### Phase 5 — Translation-seam testing (gateway smuggling)

1. Map the downgrade legs: which routes are served end-to-end in HTTP/3 and which are translated to HTTP/2 or HTTP/1.1, and by which component.
2. Run the malformed-field battery from the smuggling deep dive against the HTTP/3 front door, one anomaly at a time, comparing front-end acceptance against back-end interpretation. Use only your own follow-up requests to detect desync; never leave a smuggled prefix for another user's request.
3. Test the body-length family: Content-Length disagreements between the HTTP/3 message and the translated HTTP/1.1 message, including requests that are complete in HTTP/3 framing while declaring an unsatisfied Content-Length.
4. Test ACL parity: routes denied by front-end rules over HTTP/1.1 must also be denied when reached through the HTTP/3 translation of the same request, including malformed-header variants.

### Phase 6 — QPACK testing

1. Record the peer's `SETTINGS_QPACK_MAX_TABLE_CAPACITY` and `SETTINGS_QPACK_BLOCKED_STREAMS`. A zero blocked-streams setting with a non-zero table capacity is a configuration worth a second look (see the Netty case in the deep dive).
2. With a custom client, create blocked streams up to the advertised limit and confirm the peer enforces it with `QPACK_DECOMPRESSION_FAILED` rather than unbounded queueing.
3. Test abandonment: block streams, then abandon them (reset / close) before the required inserts arrive, and check whether the blocked-stream budget is released for later streams on the same connection.
4. Test decoder-stream and encoder-stream abuse at trivial scale: instructions referencing evicted or not-yet-inserted entries must produce connection errors, not crashes or silent corruption.

### Phase 7 — Amplification and state-exhaustion proofs (low volume only)

1. Amplification accounting: from your own address, send Initial datagrams of known size and measure total response bytes before address validation completes. Compare against the 3x cap. Test coalesced-datagram variants, because per-packet versus per-datagram accounting is exactly where implementations have miscounted.
2. Retry behaviour: confirm whether the server uses Retry for unvalidated addresses, and whether a client-supplied token of arbitrary content is ever treated as proof of validation (the Netty default-handler failure mode).
3. State exhaustion, proof level only: open a small, fixed number of half-started connections or streams, measure the server's per-unit state cost from observable behaviour, and stop. Extrapolate in the report; do not demonstrate at scale.
4. Confirm idle and handshake timeouts actually retire state: a connection abandoned mid-handshake should disappear from the server's accounting within its advertised `max_idle_timeout` behaviour.

### Phase 8 — Alt-Svc testing

1. Inventory every channel by which an Alt-Svc value can reach a client of the target: the origin's own headers, any reverse proxy in the chain, error pages, and upstream applications whose response headers pass through unstripped.
2. Where you control an upstream or a test vhost in scope, test whether an injected `Alt-Svc` pointing at an attacker-controlled endpoint survives to clients, and whether clients act on it (curl with an Alt-Svc cache file makes this directly observable).
3. Check cache persistence behaviour: whether a poisoned or stale Alt-Svc entry outlives the response that set it, and whether `persist=1` semantics are honoured across network changes by the clients in scope.

### Phase 9 — Evidence, retest, and reporting

Assemble the evidence pack described in Evidence & reporting: handshake transcripts or qlogs for every claim, the exact probe bytes or client code for every crafted packet, before/after measurements for every accounting claim, and the stack version evidence for every CVE claim. Retest after fixes with the same probes; QUIC behaviour varies per PoP and per build, so retest against the same edge location and record it.

## Techniques

The deep dives that follow are the technique library. Each states the mechanism, the status of the technique (demonstrated / specified risk / theoretical), the test procedure, and what a positive result proves.

| # | Technique | Layer | Status |
|---|---|---|---|
| 1 | Version Negotiation probing and forged-VN downgrade | QUIC transport | Specified risk; mitigated where RFC 9368 is deployed |
| 2 | HTTP-version downgrade inconsistency (H3 vs H2 vs H1 controls) | Deployment | Demonstrated class (general web research); per-target testing required |
| 3 | 0-RTT replay of non-idempotent requests | QUIC / TLS 1.3 | Demonstrated class; RFC 9001, Section 9.2 names the risk |
| 4 | Cross-instance 0-RTT replay (unshared anti-replay state) | Deployment | Demonstrated class in CDN-style deployments |
| 5 | Migration without effective path validation | QUIC transport | Specified risk (RFC 9000, Sections 8.2, 9.3); implementation-dependent |
| 6 | Connection-ID structure analysis and QUIC-LB routing abuse | Load balancing | Specified risk; design-level, per-deployment results vary |
| 7 | Anti-amplification accounting bypass | QUIC transport | Demonstrated (multiple CVEs and a vendor post-mortem) |
| 8 | Retry-token validation failure | QUIC transport | Demonstrated (Netty CVE-2026-44894 pattern) |
| 9 | Pre-handshake state exhaustion | QUIC transport | Demonstrated (QUIC-LEAK, CVE-2025-54939) |
| 10 | HTTP/3-to-HTTP/1.1 translation smuggling | Gateway | Demonstrated (HAProxy CVE line; independent research) |
| 11 | QPACK blocked-stream budget bypass / leak | HTTP/3 / QPACK | Demonstrated (Netty CVE-2026-48748 and follow-on advisory) |
| 12 | QPACK blocked-stream race orchestration | HTTP/3 / QPACK | Demonstrated in published research (conference, 2026) |
| 13 | Alt-Svc injection and cache poisoning | Discovery | Demonstrated components; full chains are deployment-specific |
| 14 | Implementation memory-safety flaws in QUIC stacks | Implementation | Demonstrated (NGINX QUIC CVE line) |
| 15 | Optimistic-ACK / congestion-control abuse | QUIC transport | Demonstrated against at least one major stack (CVE-2025-4820, as reported) |
| 16 | UDP-blocked fallback disparity | Deployment | Demonstrated class; measured per target |

## Deep dive: discovery and fingerprinting

### What you are looking for

Before any attack technique, you need four facts: (1) HTTP/3 is actually served, on which ports and which addresses; (2) which implementation serves it; (3) which versions, settings, and limits it negotiates; (4) what the fallback path looks like. All four are obtainable with ordinary clients.

Alt-Svc is the usual discovery channel. A TCP response carrying `alt-svc: h3=":443"; ma=86400` tells you the port and the cache lifetime of the advertisement. DNS HTTPS records can carry the same information as `alpn="h3"` plus an explicit port. Neither proves the service works — advertisements are frequently stale, copied between vhosts, or left behind after a QUIC listener is removed — so discovery always ends with a real QUIC handshake.

```bash
# 1. Read the Alt-Svc advertisement from the TCP service.
curl -sI https://target.example/ | grep -i '^alt-svc'

# 2. Check the DNS HTTPS record for an h3 ALPN advertisement.
dig +short target.example HTTPS

# 3. Prove HTTP/3 works, and forbid fallback so failure is visible.
#    (--http3-only exists in curl builds with a QUIC backend; plain
#    --http3 silently falls back to TCP and can hide a dead UDP path.)
curl --http3-only -sv https://target.example/ -o /dev/null

# 4. Compare with the best TCP result for the same resource.
curl --http2 -sv https://target.example/ -o /dev/null

# 5. Confirm your curl can speak HTTP/3 at all before blaming a target:
#    the Features line of curl --version must list HTTP3.
curl --version | head -1
curl --version | grep -o 'Features:.*'
```

For repeatable, scriptable handshakes, aioquic's example client records the negotiated parameters and can emit qlog and a TLS key log (the same key log Wireshark uses to decrypt QUIC):

```bash
# Full handshake with qlog output and a key log for Wireshark.
python examples/http3_client.py \
    --quic-log qlog/ \
    --secrets-log keys.log \
    --insecure \
    https://target.example:4433/
```

(`--insecure` disables certificate verification in the aioquic example client; use it only against lab targets or where the engagement's test certificate requires it, and prefer `--ca-certs` with the real chain everywhere else.)

### Fingerprinting honestly

No single signal identifies a QUIC stack. Server header fields are voluntary and often rewritten by CDNs. Build the identification from at least two independent signals:

- Transport parameter selection and ordering, CID length, and the grease values a stack chooses.
- HTTP/3 SETTINGS values (for example, a stack that sends no SETTINGS beyond QPACK values versus one that sends datagram and connect-protocol settings).
- Error behaviour: the connection error code and reason phrase returned for a malformed frame, an unknown frame type, or a closed critical stream.
- Version Negotiation contents: which versions are offered, in which order, and whether GREASE versions appear.
- Retry behaviour: whether unvalidated addresses receive a Retry, and the token length and format.

> [!WARNING]
> Report the fingerprint as "consistent with X, version range Y, based on signals A and B" — never as certainty from one banner. Version matters because most findings in this area are version-ranged CVEs.

## Deep dive: version negotiation and downgrade

### The mechanism

QUIC version negotiation has two eras:

1. **RFC 9000 era.** The Version Negotiation packet is unauthenticated. A client that receives one simply starts over with a listed version. RFC 9000's defence is indirect: once a handshake completes, the client learns the server's real version support from the authenticated handshake, and a client that was fooled into an unnecessary negotiation can detect the inconsistency afterwards. An on-path attacker can still force the *cost* of negotiation (an extra round trip, connection failure where the forced version is blocked) and, where a client implements negotiation carelessly, steer it toward the weakest mutually supported version.
2. **RFC 9368 era.** Compatible Version Negotiation authenticates the outcome: the client sends a `version_information` transport parameter listing its chosen and compatible versions, the server selects within the handshake, and the TLS transcript covers the parameter — tampering aborts the handshake. QUIC v2 (RFC 9369) is the first widely deployed "other version", and v1/v2 are a compatible pair in the RFC 9368 sense.

The assessor's questions are concrete:

- Does the server answer an unsupported-version Initial with a Version Negotiation packet, and what does it offer? Offering only modern versions is hygiene; offering long-dead draft versions tells you the stack's age and configuration care.
- Does the client population in scope (browsers, the target's own API clients) implement RFC 9368, or plain RFC 9000 negotiation?
- Can an on-path party (in your lab reproduction) inject a forged Version Negotiation packet that the client acts on? With RFC 9368 in force, the forged packet can cause a failed connection (availability) but not a silent weaker-version connection (integrity). Without it, both are possible in principle.

**Status: specified risk.** The RFCs name the attack and specify the defence; public demonstrations of production downgrade via forged Version Negotiation packets are not part of the published record at the time of writing. Report what you measured: versions offered, RFC 9368 support present or absent, and client behaviour in the lab. Do not report "downgrade vulnerability" for a v1-only server merely because RFC 9000 negotiation is unauthenticated — that is the protocol working as specified, and the finding, if any, is the absence of the RFC 9368 upgrade path.

### The downgrade that actually bites: HTTP-version inconsistency

The downgrade with a long, demonstrated history is not QUIC v1 to v2 — it is HTTP/3 to HTTP/2 to HTTP/1.1 across a deployment. Controls are routinely implemented per-protocol-path: a WAF rule written for the HTTP/1.1 listener, an ACL evaluated by the HTTP/2 terminator, a rate limit keyed on TCP connection properties that have no QUIC analogue. When UDP/443 is blocked (RFC 9308 discusses why fallback must exist: some networks block or throttle UDP), clients silently land on a different control plane than the one the security team tested.

Test procedure:

1. Build a control matrix for a small set of sensitive routes: authentication requirement, ACL outcome, rate-limit behaviour, maximum header and body sizes, logging visibility.
2. Execute the same requests over HTTP/3 (`curl --http3-only`), HTTP/2, and HTTP/1.1, with the same credentials, and diff the outcomes cell by cell.
3. Any cell that differs is a finding candidate. Confirm it is a control difference, not a content difference (CDNs serve different bodies per protocol legitimately; they must not serve different authorization outcomes).

A minimal version probe in raw Python — an unsupported-version Initial that elicits a Version Negotiation packet — is a useful lab tool because it shows exactly what the server offers, with no client library smoothing over the answer:

```python
#!/usr/bin/env python3
"""Send a QUIC Initial with an unsupported version and print the
Version Negotiation response, if any. Probe only; no handshake."""
import socket
import struct
import sys

def encode_varint(value: int) -> bytes:
    if value < 0x40:
        return bytes([value])
    if value < 0x4000:
        return struct.pack("!H", value | 0x4000)
    if value < 0x40000000:
        return struct.pack("!I", value | 0x80000000)
    return struct.pack("!Q", value | 0xC000000000000000)

def build_probe(version: int) -> bytes:
    dcid = bytes(range(0x10, 0x18))          # 8-byte DCID
    scid = bytes(range(0x20, 0x28))          # 8-byte SCID
    header = bytearray()
    header.append(0xC3)                      # long header, Initial, 4-byte PN
    header += struct.pack("!I", version)
    header.append(len(dcid)); header += dcid
    header.append(len(scid)); header += scid
    header += b"\x00"                        # token length 0
    pn_and_payload_len = 4 + 1100            # packet number + PADDING frames
    packet = bytes(header) + encode_varint(pn_and_payload_len)
    packet += b"\x00\x00\x00\x01"            # packet number
    packet += b"\x00" * 1100                 # PADDING frames (0x00)
    return packet                           # padded Initial-sized datagram

def main(host: str, port: int) -> None:
    probe = build_probe(0xFF00001D)          # draft-29 version: widely unsupported
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(3.0)
    sock.sendto(probe, (host, port))
    try:
        data, _ = sock.recvfrom(65535)
    except socket.timeout:
        print("no response (filtered, or server silently drops unknown versions)")
        return
    if len(data) < 5 or not (data[0] & 0x80):
        print("response is not a QUIC long-header packet")
        return
    version = struct.unpack("!I", data[1:5])[0]
    if version != 0:
        print(f"server answered in version 0x{version:08x} (not a VN packet)")
        return
    off = 5
    dcid_len = data[off]; off += 1 + dcid_len
    scid_len = data[off]; off += 1 + scid_len
    offered = []
    while off + 4 <= len(data):
        offered.append(f"0x{struct.unpack('!I', data[off:off+4])[0]:08x}")
        off += 4
    print("Version Negotiation offered:", ", ".join(offered))

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 443)
```

Run it against your own lab server first; some production servers rate-limit or ignore probes from addresses that never complete handshakes, and a silent drop is itself a (fine) result to record.

## Deep dive: 0-RTT replay

### The mechanism

When a client first connects, the server can issue a TLS session ticket. On a later connection the client derives early-data keys from the ticket's pre-shared key and sends application data in its first flight — before the server has sent anything, before the handshake completes, and with no forward secrecy. RFC 9001, Section 9.2 is blunt: servers "MUST NOT" treat early data as protected against replay, because a network attacker (or any party who obtains the packet) can capture the first flight and re-send it, and the server cannot distinguish the replay from the original at the cryptographic layer.

Defences exist, and each has a known seam:

| Defence | How it works | Where it breaks |
|---|---|---|
| Reject early data entirely | Server sets its ticket's max early data to 0 or refuses 0-RTT | No replay risk; also no 0-RTT benefit — many operators enable it anyway for latency |
| Idempotency policy | Application only allows safe methods (GET/HEAD) in early data | Application bugs: a "GET" that mutates state (one-click actions, token-redemption links) becomes replayable |
| Single-use tickets / strike register | Server remembers used tickets or client nonces within a freshness window (the TLS 1.3 anti-replay profile in RFC 8446, Appendix E.5) | State must be shared across every instance that can accept the ticket. Per-instance in-memory caches fail open at any load-balanced or multi-PoP edge — replay to a *different* instance succeeds |
| Freshness window only | Server checks the ticket's age (ClientHello `early_data` obfuscated ticket age) | Stops old replays, not immediate ones; a replay milliseconds after capture is inside any window |
| `425 Too Early` at a gateway | A gateway that received a request in early data can refuse to forward non-idempotent requests it cannot verify, per RFC 8470 | Only helps behind the gateway; the edge itself still processed the request |

The HTTP layer adds one more consideration: RFC 9114 permits early data, and intermediaries that forward a request received in early data are expected to mark it (the `Early-Data: 1` header field, RFC 8470) so origins can decide. Whether the target's chain actually does this is testable.

### Test procedure

All replay testing uses your own session tickets, your own accounts, and requests whose duplication is observable but harmless (a counter increment on your own test resource, an idempotency-keyed test endpoint the client has agreed, a draft-object creation you can clean up).

1. **Establish acceptance.** Connect once and save the session ticket; reconnect with 0-RTT attempted and prove from client debug output or qlog whether early data was *accepted* (server proceeds with early application data) or *rejected* (data retransmitted at 1-RTT). The aioquic example client supports both steps directly:

```bash
# Step 1: normal connection; saves the issued session ticket.
python examples/http3_client.py --session-ticket ticket.pkl \
    https://target.example:4433/

# Step 2: reconnect attempting 0-RTT with the saved ticket.
python examples/http3_client.py --session-ticket ticket.pkl --zero-rtt \
    https://target.example:4433/
```

2. **Inventory the early-data reachable surface.** From your test account, issue candidate requests in 0-RTT and note which are processed before handshake completion (timing and server behaviour in the qlog distinguish this; when in doubt, the server's own logs, reviewed with the client, settle it).
3. **Replay.** Capture your own first flight (your key log plus a packet capture of your own traffic), re-send the identical datagram(s), and check whether the application action executes twice. Then re-send to a different anycast PoP or backend instance if the deployment has several — a success there, with a failure against the same instance, is the signature of unshared anti-replay state and is usually the more severe and more interesting result.
4. **Age and context.** Replay after minutes and after the ticket lifetime; replay with a modified source address. Record which checks the server actually performs.
5. **Gateway marking.** Where a gateway sits behind the edge, verify whether requests that arrived in early data reach the origin marked `Early-Data: 1`, and whether the origin's handling of a direct, forged `Early-Data: 1` header from a normal 1-RTT request differs (an origin that trusts the header without an edge that strips it has a separate, simpler bug).

**Status: demonstrated class.** Replay is not a hypothesis; it is a documented property of the design (RFC 9001, Section 9.2; RFC 8446, Section 2.3 and Appendix E.5), and the per-deployment question is only whether the application's early-data surface and the operator's anti-replay deployment contain it. A finding needs the full chain: early data accepted, a non-idempotent action reachable, and a replay that executed it (or that reached a different instance unchallenged). "Server accepts 0-RTT" alone is a configuration note, not a vulnerability.

## Deep dive: connection migration abuse

### The mechanism

A QUIC connection is named by CIDs, not addresses, specifically so it can survive address changes: a phone moving from Wi-Fi to cellular keeps its connections. RFC 9000, Section 9 defines migration, and Section 8.2 defines the control that keeps it safe — **path validation**. When an endpoint sees its peer at a new address, it sends a PATH_CHALLENGE containing 8 unpredictable bytes to that address and only treats the path as validated when a PATH_RESPONSE echoes the bytes. Until validation succeeds, the endpoint must limit what it sends to the new address (the anti-amplification limit applies, RFC 9000, Section 9.3) and must not simply move the connection's return path on the strength of an unvalidated packet. Endpoints must also use a *fresh* DCID on a new path (Section 9.5), so observers cannot trivially link the two paths of one connection.

The attack shapes follow directly from the controls:

- **Redirection by spoofed migration.** If a server moves a connection's return address to any new source address that presents the right DCID, without path validation, then an off-path attacker who learns or guesses a victim connection's DCID can divert the server's side of the connection (and any data in flight) toward an address the attacker chooses. DCIDs are visible in long-header packets and, for short-header packets, on the wire to on-path observers; off-path guessing depends on CID length and entropy, which is why CID generation quality matters. **Status: specified risk.** The RFC anticipates exactly this (Section 9.3.1, "Peer Address Spoofing") and mandates the defence; test the implementation, do not assume it.
- **Reflection via unvalidated paths.** A server that answers PATH_CHALLENGE or connection traffic at a new address beyond the 3x budget turns migration into a reflection channel. Same control, same test as the amplification deep dive, executed on the migration path instead of the handshake path.
- **Linkability and tracking.** A client (or server) that reuses one CID across paths, or a load balancer that encodes a stable identifier in every CID, lets observers correlate a user's connections across networks — a privacy finding rather than an integrity one, but in scope for engagements that include it. RFC 9000, Section 9.5 sets the expectation: new path, new CID.
- **Server-initiated migration surprises.** A server can advertise a `preferred_address` transport parameter. Clients will migrate to it after validation. Check the advertised address belongs to the operator; a misconfigured or stale preferred address sends clients to infrastructure that may no longer be the operator's.
- **`disable_active_migration` ignored.** A peer that sends this parameter is forbidding active migration. An endpoint that migrates anyway is violating an explicit peer instruction; some load-balanced deployments depend on the parameter for correctness.

### Test procedure

All migration tests run on connections you own.

1. Baseline: migrate your own connection legitimately (change source port by rebinding; change source address in the lab or via a second network interface) and confirm the connection survives, that the peer ran PATH_CHALLENGE/PATH_RESPONSE (visible in qlog), and that a fresh DCID was used on the new path.
2. Negative control: from a second socket, send a packet bearing your connection's DCID from a new address, without completing path validation, and observe: does the server send your connection's data to the new address, and if so, how much? Anything beyond the anti-amplification budget, or any application data at all before validation, contradicts RFC 9000, Section 9.3.
3. Observe CID hygiene across several connections and migrations: length, uniqueness, reuse, and visible structure feed the QUIC-LB analysis below.
4. Record whether the server accepts migration at all when it also sent `disable_active_migration` (a self-contradiction worth reporting), and whether the client's preferred-address handling points where the operator intends.

Do not test redirection against another user's connection, and do not spoof addresses you do not control; the negative control above uses your own DCID and your own second address, which proves the property without touching anyone else's session.

## Deep dive: connection IDs and QUIC-LB routing

### Why load balancers are different here

A TCP load balancer can route on the 4-tuple and, for connection-level stickiness, that is enough. A QUIC connection deliberately changes its 4-tuple (migration, NAT rebinding), so a QUIC load balancer must route on the DCID. The server chooses the CIDs its peer will use — but the load balancer, not the server, knows the routing topology. QUIC-LB (the IETF QUIC working group's load-balancer draft series, `draft-ietf-quic-load-balancers`) resolves this by standardizing encodings of routing information *inside* server CIDs: given shared configuration parameters, a server generates CIDs that a low-state load balancer can decode to a server ID, without per-connection state. The draft defines the tension explicitly: the encoding must be unintelligible to observers who lack the parameters (else CIDs become tracking identifiers and a backend map), and later CIDs for a connection are delivered inside encrypted NEW_CONNECTION_ID frames precisely so a load balancer without keys cannot follow them unless the encoding scheme lets it.

### What to test

**Status: specified risk / design-level.** QUIC-LB is a draft framework and many large operators run proprietary variants; there is no single "QUIC-LB vulnerability" to cite. The findings in this area are per-deployment and come from measurement:

1. **CID structure analysis.** Collect CIDs from many of your own connections (the SCID the server assigns you is in the handshake, in the clear). Measure: length; entropy per byte position; whether leading bytes are constant per backend; whether sequential connections from the same client yield sequential or related values. A fixed per-backend prefix confirms routable encoding (expected, if QUIC-LB-style); a fixed per-*client* or globally constant component is a tracking identifier (a finding); low-entropy or counter-like server-ID fields let you enumerate how many backends exist.
2. **Routing manipulation.** Using DCIDs from your own connections, test whether the load balancer routes packets with a *modified* server-ID portion to a different backend, and whether that backend accepts a packet for a connection it does not own (it should drop or statelessly reset; what it must not do is deliver data into another connection's context). Test also the drain case: a backend removed from rotation should stop receiving new work even when presented with its old CIDs.
3. **First-flight versus later CIDs.** Initial routing usually keys on the server-generated CID from the handshake; later CIDs arrive encrypted. Deployments that solve this by keeping large CID mapping tables have a state-exhaustion angle (Phase 7 discipline applies); deployments that solve it by encoding have the analysis angle above. Identify which design you face before testing either.
4. **Stateless reset behaviour.** Resets are authenticated by a per-CID token derived from connection keys, so a load balancer generally cannot forge one — but an assessor should still confirm that arbitrary UDP junk to the load balancer's address does not elicit resets for live connections (an unauthenticated reset oracle would be a trivial connection-killing primitive). Send junk bearing random DCIDs and confirm your own live connection is untouched.

Report CID findings with samples: the number of connections sampled, the byte positions that varied and how, and the routing behaviour observed. "CIDs look structured" without measurements is not a finding.

## Deep dive: UDP amplification, reflection, and address validation

### The mechanism

QUIC inherits UDP's core problem: source addresses are forgeable, so a server that answers a small unauthenticated request with a large response is a reflector. RFC 9000, Section 8.1 caps the damage by design: **until an endpoint has validated its peer's address, it MUST NOT send more than three times as many bytes as it has received.** Clients pad Initial datagrams to at least 1,200 bytes, so a server's pre-validation budget is at least 3,600 bytes — enough for a handshake flight, not enough for a flood. A server that wants to send more, sooner, uses a Retry packet: the client must echo the Retry token, proving it can receive at its claimed address, and the address is validated.

Three failure modes recur in the real world, all demonstrated:

1. **Accounting errors.** The cap is on bytes, and implementations must decide what counts: per packet or per datagram, including or excluding overhead, credited once or per coalesced packet. Cloudflare's post-mortem of a broadcast-address amplification bug describes how per-core listeners each applying their own accounting multiplied responses far beyond 3x for a single Initial sent to a broadcast address. An OpenSSL advisory (CVE-2026-35191, as catalogued by Rapid7) describes the mirror-image bug: a datagram containing several QUIC packets had its *full length credited once per packet*, inflating the server's view of bytes received and so its send budget.
2. **Token handlers that validate anything.** Address validation via Retry only works if `validateToken` actually validates. Netty's default `NoQuicTokenHandler` returned success for *any* non-empty client token (CVE-2026-44894 / GHSA-cmm3-54f8-px4j): a client could present garbage as a token, be treated as address-validated, and lift the 3x cap entirely — the difference between a capped handshake and an uncapped certificate flight aimed at a spoofed address. The lesson generalizes: in any stack, find the token validation path and test what it accepts.
3. **Retry disabled for latency.** Operators can and do turn Retry off (NGINX, for example, ships `quic_retry off` by default). That is legal — the 3x cap still applies — but it raises the value of verifying the cap, because it is now the only control.

### Test procedure (no spoofing, ever)

You prove amplification properties from your own address, by accounting:

1. From a fresh source port, send one padded Initial (a normal client's first flight, via aioquic or the raw-probe pattern) and capture everything the server returns before you send anything else. Sum the bytes. Repeat with: a coalesced datagram of several Initials; an Initial carrying a random non-empty token (where you control the client code to add one); and an Initial to each advertised address and port.
2. Compare each total against 3x the bytes you sent. A consistent overage is a finding with the capture as evidence; the per-datagram versus per-packet variants tell you which accounting the stack got wrong.
3. If the server uses Retry, complete a normal connection, then test token handling at the margins your client allows: an expired token, a token issued for a different source address, a truncated token. Each must result in a fresh Retry or a capped response — never in silent "validated" treatment.
4. Record, do not exploit, the reflection factor: the report states the measured ratio and the conditions. You never redirect the traffic at a third party; the measurement from your own address establishes the property completely.

**Status: demonstrated.** The 3x rule is specified; its violation in shipping code is documented by vendor post-mortems and CVEs. This is one of the highest-confidence sections of this skill.

## Deep dive: state exhaustion and denial-of-service classes

Honesty rule for this whole section: these are **denial-of-service classes**, assessed at proof-of-concept level. The assessor's job is to show that a limit is absent, miscounted, or bypassable using the smallest measurement that proves it, and to report the measured per-unit cost. Running any of these at a volume that actually degrades the target is outside this skill, outside most rules of engagement, and unnecessary — a server that leaks state per packet has the vulnerability whether you leak a kilobyte or a gigabyte of it.

### Class 1: pre-handshake memory exhaustion — QUIC-LEAK (demonstrated)

QUIC servers must allocate state for packets that arrive before any handshake, from unauthenticated senders. LSQUIC (the QUIC library behind LiteSpeed Web Server and OpenLiteSpeed) mishandled coalesced datagrams: a datagram could carry several Initial packets, the first with a valid DCID and the rest with DCIDs that matched no connection. LSQUIC correctly ignored the invalid packets for protocol purposes but failed to free their packet structures (the `packet_in` allocation, roughly 96 bytes each, was never returned via `lsquic_mm_put_packet_in`). Memory grew at a large fraction of the attacker's send rate, before any handshake, bypassing every post-handshake limit, until the process died. Imperva's Offensive Team published this as QUIC-LEAK, CVE-2025-54939 (CVSS 7.5), fixed in LSQUIC 4.3.1 / OpenLiteSpeed 1.8.4 / LiteSpeed Web Server 6.3.4.

Assessment pattern (generalizes to any stack):

- Identify whether the stack's pre-handshake path is reachable in the target's build and version.
- In a lab instance of the same version, send a *counted, small* number of coalesced datagrams of the trigger shape and measure process memory before and after. A linear, non-recovering increase is the proof.
- Against production, if authorized at all, limit yourself to confirming the version and the reachability of the code path; the lab measurement carries the finding.

### Class 2: half-open connection and handshake state

Every started-but-unfinished handshake holds server state until a timeout fires. QUIC's mitigations are Retry (cheap, stateless validation before allocating) and handshake timeouts. Test: open a small fixed number of Initial-only connections from your own address, hold them, and observe (a) whether the server applies Retry under load thresholds, (b) the timeout after which state is retired, (c) whether source-address diversity changes the behaviour (per-address limits). Report the measured holding cost and timeout; do not scale the test until the service degrades.

### Class 3: stream and flow-control state

Post-handshake, the budgets are explicit: `initial_max_streams_bidi`, `initial_max_data`, per-stream windows. Implementation bugs live at the edges: streams that are reset or abandoned but whose state is not freed (the QPACK blocked-stream leak below is the documented example), flow-control credit granted twice, MAX_STREAMS handling that lets a peer exceed the advertised count. Test at the advertised limits with your own connection: open streams to the limit, abandon them by every available mechanism (RESET_STREAM, STOP_SENDING, closing with unread data, letting them block on QPACK), and check whether the budget returns. A budget that only ever decreases is a leak with a per-connection bound — report it as such, with the bound.

### Class 4: QPACK-driven exhaustion

Covered in the QPACK deep dive: blocked streams are deliberately parked state, and their accounting is the control. CVE-2026-48748 is the worked example.

### Class 5: congestion-control and ACK abuse (survey depth)

RFC 9002's loss detection trusts ACK information from the peer. A malicious endpoint that acknowledges packets it never received ("optimistic ACK") can drive a sender's congestion controller into sending far faster than the path supports, turning the *sender* into the traffic source. Cloudflare's quiche received CVE-2025-4820 for an acknowledgement-handling flaw in this family, as reported in public hardening write-ups. Assessment of this class is mostly relevant where the target *initiates* QUIC connections to parties a tester controls (fetchers, webhooks over QUIC, inter-service links): run a malicious-server lab, have the target connect, and observe its sending behaviour under crafted ACKs. For ordinary server-side targets this class is low priority and is included at survey depth so it is recognized, not because it is routinely testable.

### What "good" looks like (for the report's remediation section)

Retry (or equivalent validation) enabled or the 3x cap verifiably enforced; per-address and global handshake-state limits; handshake and idle timeouts that actually fire; stream and blocked-stream budgets enforced and *released* on every teardown path; memory-safe or fuzz-hardened stack versions (next deep dive).

## Deep dive: HTTP/3 request smuggling at translation gateways

### Why the seam, not the protocol

On a pure HTTP/3 path, classic smuggling has no mechanism: messages are framed by DATA frame lengths on separate streams, there is no chunked coding, and there is no "next request" queued behind yours on the same byte stream. Anyone who tells you "HTTP/3 is immune to smuggling" is describing that path — which almost no production traffic takes. In production, the edge terminates HTTP/3 and re-encodes each request for an HTTP/2 or HTTP/1.1 backend. That re-encoding is a parser-to-parser handoff between two different grammars, and it re-creates every precondition smuggling needs:

- The gateway must synthesize HTTP/1.1 framing (a Content-Length or chunked body) from HTTP/3 framing (frame lengths and FIN). Any disagreement it introduces between the two is a desync it manufactures itself.
- Field validation rules differ. HTTP/3 field names are lowercase, binary-carried, and validated by the HTTP/3 layer; HTTP/1.1 field names are text tokens validated by a different parser with different tolerances. A name or value that the HTTP/3 layer passes and the HTTP/1.1 layer interprets structurally (embedded separators, whitespace oddities, empty names) crosses the boundary carrying meaning the front-end never saw.
- Connection reuse returns. The gateway's pooled HTTP/1.1 backend connections are shared across users, so a desync there poisons other users' requests — the impact model is identical to classic smuggling.

### The published record (demonstrated)

- **CVE-2023-25950 (HAProxy).** A malformed HTTP header field name could produce request/response smuggling in HAProxy 2.7.0 and 2.6.1–2.6.7; fixed in 2.6.8 / 2.7.1. Part of the research line its finder dubbed HTTP3ONSTEROIDS, centred on HTTP/3 inputs surviving into downgraded traffic.
- **CVE-2024-53008 (HAProxy).** Inconsistent interpretation of HTTP requests in HAProxy's HTTP/3 handling allowed a remote attacker to reach paths restricted by front-end ACLs — the smuggling primitive used for access-control bypass rather than queue poisoning; fixed in 2.6.19, 2.8.11, 2.9.10, and 3.0.3.
- **Independent HAProxy HTTP/3 research (I0, "HTTP3 Request Smuggling With HAProxy").** Demonstrated in a lab that HAProxy's HTTP/3 implementation did not correctly validate header names and values, forwarding malformed fields to backends (NGINX, Apache, Varnish, Squid, Caddy were compared as downstream parsers) when the request was downgraded to HTTP/1.1 — letting smuggled requests bypass HAProxy ACLs such as a deny on `/admin`. Exploitation required a modified minimal HTTP/3 client holding persistent QUIC connections and sending multiple requests — expect real engagements to need the same custom-client work (aioquic, below).
- **CVE-2026-33555 (HAProxy).** The HTTP/3 parser did not verify that the received body length matched a previously announced Content-Length when the stream was closed by an empty-payload frame, causing desynchronization with the backend usable for smuggling; earliest affected version 2.6, fixed in 3.3.6 and backports. This is the body-length family below, in shipping code.
- The same body-length family has been reported against other major gateway stacks in 2026 disclosures: a request that is *complete* under HTTP/3 framing (HEADERS with FIN, no DATA) while still declaring a non-zero Content-Length leaves the HTTP/1.1 side waiting for body bytes that the front-end will instead supply from its next upstream request. Treat the pattern, not any one vendor, as the test case.

### The test battery

Run each anomaly alone, through the HTTP/3 front door, against routes you are authorized to test, with detection by self-directed follow-up requests only (send your probe, then your own second request on a fresh front-end connection, and watch whether the second request's handling was altered — the standard timing/differential method from classic smuggling work, adapted so no third party's request is ever the detector).

**Field-name and field-value anomalies (front-end accepts, back-end interprets):**

- Header names containing characters outside the HTTP token set that QPACK will happily carry: spaces, control characters, separators such as `@` or `\`, and an empty header name.
- Header values containing CR, LF, or NUL bytes, and values with leading/trailing whitespace variants (space, tab) around security-relevant headers.
- Duplicate singleton headers (`content-length` twice with different values; two `host`-equivalents alongside `:authority`).
- `:authority` disagreeing with a forwarded `host` header, and connection-specific headers (`connection`, `transfer-encoding`, `keep-alive`, `te`) presented over HTTP/3, where RFC 9114, Section 4.2 requires them to be treated as malformed — check what the back-end receives.

**Framing and body-length anomalies (the translation manufactures framing):**

- A request whose HEADERS declares `content-length: N` (N > 0) and ends the stream with no DATA frames — the CVE-2026-33555 / gateway-desync shape.
- A request whose DATA frames total fewer or more bytes than the declared `content-length`.
- A request with a body but no `content-length` at all, where the gateway must choose between synthesizing one and using chunked coding on the downgrade leg — then a second request, watching for chunk-boundary confusion on the reused backend connection.
- Trailer fields after the body carrying framing-relevant names.
- Requests on streams the gateway maps to a backend connection that is also serving another tenant's or user's requests — in scope only where the engagement explicitly includes the shared-pool impact test, and even then detected with your own paired connections, never a stranger's traffic.

**ACL-parity anomalies:**

- The malformed-header variants above aimed at a route the front-end denies (the CVE-2024-53008 outcome): if any variant reaches the backend while its well-formed twin is denied at the front-end, the front-end's validation and the ACL evaluation disagree — a finding even if full queue poisoning is not demonstrated.

### What a positive proves, and what it does not

A confirmed differential (front-end accepts X, back-end treats X as a request boundary or as a different request) proves the desync primitive. Queue poisoning against real users is *not* part of proof; the report extrapolates impact from the primitive plus the observed connection-reuse behaviour, and says so. If only ACL bypass is shown, report ACL bypass. Precision here is what separates an HTTP/3 smuggling finding from a hand-wave.

### Building the probe client

Stock clients will not send malformed field sections — that is their job. The published research used a hand-modified minimal client; aioquic gives you the same capability without modifying the library, because `H3Connection.send_headers` takes the raw field list you give it:

```python
#!/usr/bin/env python3
"""Send one HTTP/3 request whose field block declares a Content-Length
but whose stream ends with no DATA frames, and print the response.
Run only against targets you are authorized to test."""
import argparse
import asyncio
import ssl
from collections import deque
from urllib.parse import urlparse

from aioquic.asyncio.client import connect
from aioquic.asyncio.protocol import QuicConnectionProtocol
from aioquic.h3.connection import H3_ALPN, H3Connection
from aioquic.h3.events import DataReceived, H3Event, HeadersReceived
from aioquic.quic.configuration import QuicConfiguration
from aioquic.quic.events import QuicEvent


class ProbeClient(QuicConnectionProtocol):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._http = H3Connection(self.quic_connection)
        self._waiter: asyncio.Future[deque] | None = None

    def quic_event_received(self, event: QuicEvent) -> None:
        for http_event in self._http.handle_event(event):
            if isinstance(http_event, (HeadersReceived, DataReceived)):
                self._events.append(http_event)
                if http_event.stream_ended and self._waiter is not None:
                    self._waiter.set_result(self._events)

    async def send_probe(self, authority: str, path: str) -> deque:
        self._events: deque[H3Event] = deque()
        self._waiter = asyncio.get_running_loop().create_future()
        stream_id = self.quic_connection.get_next_available_stream_id()
        # The anomaly: content-length promises a body; end_stream=True
        # closes the stream with none. A correct gateway rejects this
        # or forwards a zero-length body; a vulnerable one forwards the
        # declared length and desynchronizes the backend connection.
        self._http.send_headers(
            stream_id=stream_id,
            headers=[
                (b":method", b"POST"),
                (b":scheme", b"https"),
                (b":authority", authority.encode()),
                (b":path", path.encode()),
                (b"content-length", b"44"),
                (b"content-type", b"text/plain"),
            ],
            end_stream=True,
        )
        self.transmit()
        return await asyncio.wait_for(self._waiter, timeout=10)


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--ca-certs")
    args = parser.parse_args()
    parsed = urlparse(args.url)
    configuration = QuicConfiguration(
        alpn_protocols=H3_ALPN, is_client=True
    )
    if args.ca_certs:
        configuration.load_verify_locations(args.ca_certs)
    else:
        configuration.verify_mode = ssl.CERT_NONE
    async with connect(
        parsed.hostname,
        parsed.port or 443,
        configuration=configuration,
        create_protocol=ProbeClient,
    ) as client:
        events = await client.send_probe(
            parsed.netloc, parsed.path or "/"
        )
        for event in events:
            if isinstance(event, HeadersReceived):
                print("response headers:", event.headers)
            elif isinstance(event, DataReceived):
                print("response data:", event.data)


if __name__ == "__main__":
    asyncio.run(main())
```

Adapt the header list — not the structure — for the rest of the battery: each anomaly in this section is a one-line change to the field list or to the `end_stream` / `send_data` sequence.

## Deep dive: QPACK-specific issues

### The accounting that breaks

Recall the mechanism: a header block that references dynamic-table entries the decoder has not yet inserted must wait ("block"), the decoder advertises a budget (`SETTINGS_QPACK_BLOCKED_STREAMS`), and the encoder stream delivers the inserts asynchronously. Three distinct failure shapes have appeared:

1. **Budget check that can never fire (demonstrated).** Netty's HTTP/3 codec (CVE-2026-48748) tracked blocked streams with a check equivalent to `if (blockedStreamsCount == maxBlockedStreams - 1)`. When the dynamic table was enabled but `SETTINGS_QPACK_BLOCKED_STREAMS` was left at its default of 0, the comparison became `blockedStreamsCount == -1` — never true — so the limit was bypassed entirely. Worse, unblocked or closed streams were not removed from the tracking structure and the counter was never decremented, so state leaked for the life of the connection. An unauthenticated peer could exhaust JVM heap: a high-severity, connection-scoped denial of service, fixed in Netty 4.2.15.Final.
2. **Budget not released on abandonment (demonstrated).** A follow-on advisory (GHSA-25w5-4jgp-m94q) showed the fix was incomplete: when a blocked stream was *abandoned* before its inserts arrived, the slot was not released — the decoder sent the QPACK stream-cancellation instruction but left the callback in the blocked map. An attacker fills the budget with streams it then abandons; later legitimate blocked streams on that connection fail with a QPACK error. Availability-only and connection-scoped, hence medium severity — and an excellent example of why teardown paths, not just admission paths, are the test target.
3. **Blocked streams as a race-condition instrument (demonstrated in research).** The "Chaos by Design" research (Black Hat USA 2026) inverted the mechanism: because a blocked request sits fully parsed but undispatched in the server's memory until its encoder-stream inserts arrive, an attacker who controls insert timing can hold many requests in that state and release them simultaneously — server-side race orchestration with the synchronization done by the server itself, rather than by racing packets across a jittery network. The same primitive family includes manipulating HTTP/3 priority signals (RFC 9218) to reorder execution. Where an engagement includes race-condition testing of a state-changing endpoint, an HTTP/3 target with a dynamic-table QPACK configuration offers a materially more reliable primitive than network timing; test it with the same authorization and the same harmless markers as any race test.

### Other QPACK surface to check

- **Table capacity abuse.** `SETTINGS_QPACK_MAX_TABLE_CAPACITY` bounds the dynamic table the peer will maintain. A decoder that accepts capacity-increasing instructions beyond its advertised setting, or that accounts entry size differently from RFC 9204's rule (name length + value length + 32), drifts from its peer and fails — or worse, doesn't fail — in exploitable ways. At minimum, confirm out-of-bounds instructions produce `QPACK_DECOMPRESSION_FAILED` connection errors.
- **Encoder/decoder stream violations.** Instructions arriving on the wrong stream type, a second encoder stream, or a closed encoder stream must be connection errors (`H3_CLOSED_CRITICAL_STREAM` where applicable). Stacks have historically been lenient here during early implementations.
- **Static-table and literal edge cases.** QPACK's static table is indexed from 0 (HPACK's was from 1) and dynamic references use absolute/relative/post-base indexing with a Base value per header block. Off-by-one and Base-confusion bugs are decoder bugs; a differential fuzz pass (same field block to two stacks, compare outcomes) finds them faster than hand-crafting.
- **Compression bombs, honestly labelled.** HPACK had a known "bomb" pattern (tiny compressed input expanding into huge field sections). QPACK inherits the shape; the control is `SETTINGS_MAX_FIELD_SECTION_SIZE`. If a peer advertises no limit, note it and test with a modest expansion ratio in the lab. **Status: theoretical for QPACK specifically** — the mechanism is inherited and the setting exists to bound it, but do not cite an HPACK-era result as an HTTP/3 finding.

### Test procedure

You need a client that controls the encoder stream independently of header blocks — aioquic exposes the QPACK encoder (`aioquic.h3.connection` uses `aioquic.h3` QPACK machinery; for byte-level control, drive the QUIC connection directly and write encoder-stream bytes yourself, or use a stack whose test tooling exposes it, such as the quiche or ngtcp2 test clients in a lab build).

1. Record the peer's QPACK settings. Dynamic table disabled (capacity 0) removes most of this section — record that and move on.
2. Open header blocks that reference a not-yet-inserted dynamic entry, up to the advertised blocked-stream budget, and one beyond it. The over-budget block must error the connection, not queue.
3. Abandon blocked streams by each teardown route and re-run step 2 on the same connection: the budget must be fully available again.
4. Send encoder instructions referencing evicted and never-existing entries; expect connection errors, not hangs.
5. For race-relevant targets (in-scope state-changing endpoints), evaluate whether blocked-stream release gives deterministic simultaneous dispatch; if it does, fold the primitive into the engagement's race-condition methodology and report it as the delivery mechanism, with the application race as the finding.

## Deep dive: Alt-Svc attacks

### The trust model

Alt-Svc (originally RFC 7838, now carried in RFC 9110, Section 10.3.3) lets a server tell a client: "this origin is also available over protocol X at host Y, port Z" — `alt-svc: h3=":443"; ma=86400` is the HTTP/3 case, where an empty host means "same host". Clients cache the advertisement (for `ma` seconds; `persist=1` asks them to keep it across network changes) and will connect to the advertised endpoint *for the original origin's authority*, validating the certificate against the origin name. The security properties follow:

- Alt-Svc is only meaningful from an authenticated origin (over HTTPS) or from the ALTSVC frame on an authenticated connection. An advertisement received over cleartext must not be acted on for an HTTPS origin.
- Whoever can *inject* an Alt-Svc value into a response a client trusts — a compromised or malicious upstream behind a reverse proxy, a shared-hosting neighbour whose headers pass through, an injection flaw in the application itself — can steer future connections for that origin to an endpoint of their choosing. The attacker still needs a certificate valid for the origin to fully impersonate it, which caps the impact for web PKI origins; but steering alone buys traffic analysis, connection-level denial of service, and a downgrade to a protocol the attacker prefers to attack.
- Client-side parsers are part of the surface. A disclosed HackerOne report against curl (report 3483902, closed as informative, reproduced on curl 8.17.0) showed `ma` and `persist` attributes leaking between adjacent service entries in libcurl's Alt-Svc parser, so an `h3` entry could inherit a 30-day `persist=1` lifetime intended only for a neighbouring `h2` entry — a poisoned route that outlives the response and survives network changes. Label it accurately in reports: a real parser flaw with a public reproduction, whose severity the vendor assessed as informative; the lesson for assessors is to test the *client's* Alt-Svc cache behaviour (curl's `--alt-svc` cache file makes entries directly inspectable), not only the server's advertisements.
- Proxies must not forward hop-by-hop headers, and Alt-Svc is on that list in common implementations. Caddy's reverse proxy stripped Alt-Svc (and nine other hop-by-hop headers) on normal responses but leaked them on WebSocket 101 upgrade responses, because that code path returned before the stripping loop ran (CVE-2026-55458, fixed in Caddy 2.11.5). For HTTP/2 and HTTP/3 extended CONNECT, the 101 is converted to a 200 the browser fully processes — making an upstream-injected Alt-Svc practically deliverable. Any proxy in the target's chain deserves the same test: can an upstream you control (a test vhost, an in-scope application that sets response headers) get an Alt-Svc value delivered to clients?

### Test procedure

1. Inventory advertisements per vhost and per path — Alt-Svc is often set inconsistently (apex only, or only on the marketing site, or by one PoP's config).
2. With curl's cache file, make the client's state observable and test what your target's advertisements actually install:

```bash
# Start from an empty Alt-Svc cache and visit the target once.
rm -f altsvc.cache
curl --alt-svc altsvc.cache https://target.example/ -o /dev/null

# Inspect what was cached: protocol, host, port, expiry, persist flag.
cat altsvc.cache

# Revisit and confirm (verbose output) that the cached h3 entry is used.
curl --alt-svc altsvc.cache -v https://target.example/ -o /dev/null
```

3. Where you control any in-scope upstream or header-setting application behaviour, attempt delivery of an Alt-Svc naming a test endpoint you operate, through each proxy path (normal response, upgrade response, error response), and check whether a client caches it.
4. Test downgrade steering: an advertisement that offers only `h2` or only an unusual port for an origin that normally serves `h3` — if a client honours it, an injector can strip HTTP/3 from the origin's future traffic, pushing users onto the fallback control plane (see the downgrade deep dive for why that matters).
5. Check expiry and persistence hygiene: entries should die with `ma`; `persist=1` from the target's own advertisements should be a deliberate choice, not a default nobody noticed.

**Status: demonstrated components, deployment-specific chains.** Injection paths (proxy header leakage) and client parser flaws are individually documented; whether they chain into origin impersonation depends on certificate control, which usually caps severity. Report the component you proved, with the chain as impact analysis, clearly separated.

## Deep dive: implementation bug classes and fuzzing

### Why this section exists

QUIC stacks are young, several are written in C, and the protocol state machine (packet coalescing, multiple encryption levels, stream state, CID lifecycle, QPACK state) is far more intricate than HTTP/1.1 parsing. The result is a steady CVE cadence concentrated in a few recognizable classes. An assessor rarely fuzzes a production target; the assessor's job is (a) recognizing which class a target's version is exposed to, (b) validating exposure safely, and (c) in lab engagements, running the fuzzing the vendors run.

### The classes, with their documented instances

| Class | Documented instance | Pattern to recognize |
|---|---|---|
| Worker crash on crafted QUIC session (memory safety) | NGINX CVE-2024-24989 and CVE-2024-24990 (segmentation fault in a worker processing a specially crafted QUIC session; nginx 1.25.0–1.25.3, fixed 1.25.4; the HTTP/3 module was not compiled by default and was labelled experimental) | C stack, experimental module, crash-only impact still equals availability loss on a shared worker |
| NULL dereference / crash via crafted HTTP/3 requests | NGINX CVE-2024-35200 (plus CVE-2024-31079, CVE-2024-32760 in the same May 2024 advisory set; 1.25.0–1.25.5 / 1.26.0, fixed in 1.27.0 / 1.26.1) | Clusters of same-day QUIC CVEs signal a module under active security review — version-check the whole set, not one ID |
| Memory disclosure tied to packet size handling | NGINX CVE-2024-34161 (worker memory leak/disclosure when MTU is 4096 or greater without fragmentation, same advisory set) | Interaction bugs between QUIC packet sizing and platform MTU — lab reproductions must match MTU conditions or they prove nothing |
| Pre-handshake leak in coalesced-packet handling | LSQUIC CVE-2025-54939 (QUIC-LEAK) | See the state-exhaustion deep dive |
| Anti-amplification accounting error | OpenSSL CVE-2026-35191 (per-packet crediting of full datagram length); Cloudflare broadcast amplification post-mortem | See the amplification deep dive |
| Token validation default-open | Netty CVE-2026-44894 | See the amplification deep dive |
| Blocked-stream accounting error | Netty CVE-2026-48748 and GHSA-25w5-4jgp-m94q | See the QPACK deep dive |
| Gateway translation desync | HAProxy CVE-2023-25950, CVE-2024-53008, CVE-2026-33555 | See the smuggling deep dive |

### Fuzzing, at survey depth

- Major stacks are continuously fuzzed: QUIC and HTTP/3 implementations including quiche and ngtcp2 participate in OSS-Fuzz, and the QUIC Interop Runner exists to cross-test implementations against each other — interop failures and fuzz crashes are the two feeds that produce most pre-CVE fixes. For an assessor, the actionable output is version currency: a target several releases behind a fuzzed stack is carrying an unknown number of already-fixed defects.
- If the engagement includes lab fuzzing of a specific build, mirror the vendor approach rather than inventing one: structure-aware fuzzing of the packet parser (valid long-header scaffolding with mutated frames), the QPACK decoder (mutated encoder-stream instructions and header blocks), and the handshake (mutated CRYPTO fragments and transport parameters). Run against a local build with sanitizers; never point a fuzzer at a production endpoint and call the resulting crashes a methodology.
- Crash triage discipline: a fuzz crash is a lead, not a finding. Minimize it, identify the class (read/write, null deref, leak), check it against the vendor's fixed list, and report the version delta and the minimized reproducer.

### Version validation without exploitation

For the NGINX and LSQUIC lines above, exposure validation is a version-and-configuration exercise: confirm the module is compiled in and enabled (an HTTP/3 handshake that the server completes is sufficient proof the code path is live), confirm the version is in the affected range, and confirm with the client whether a fix is deployed. Sending the actual crash trigger at a production worker to "prove it" converts a configuration finding into an outage you caused; do not do it outside a lab or an explicitly agreed window.

## Tooling

> [!TIP]
> Every tool and flag below is documented by its project. If a flag does not exist in your build, your build differs — check before concluding anything about a target.

| Tool | What it is | Use in this skill |
|---|---|---|
| curl (QUIC-enabled build) | The standard HTTP client; HTTP/3 via the ngtcp2 backend (non-experimental per curl's docs) or the quiche backend (experimental) | Discovery, downgrade matrix, Alt-Svc cache experiments |
| aioquic | Python QUIC + HTTP/3 library with example client/server | Scripted handshakes, 0-RTT tests, custom field-block probes, lab servers |
| quiche | Cloudflare's Rust QUIC + HTTP/3 library; powers Cloudflare's edge and can back curl | Lab client/server (`quiche-client`, `quiche-server` apps), reference implementation for differential tests |
| ngtcp2 + nghttp3 | C QUIC (ngtcp2) and HTTP/3 (nghttp3) libraries from the nghttp2 project; curl's non-experimental backend | Reference stack; the libraries' own example programs serve as lab endpoints |
| LSQUIC | LiteSpeed's C QUIC library (ships `http_client` / `http_server` example programs) | Lab reproduction for LiteSpeed-family targets |
| Wireshark / tshark | Packet analysis with QUIC and HTTP/3 dissectors; decrypts with a TLS key log | Capture analysis, amplification accounting, migration observation |
| qlog tooling | Stacks emit qlog JSON event traces (aioquic `--quic-log`, quiche's qlog support); viewers render packet/flow graphs | Proving handshake details: early-data acceptance, path validation, version negotiation |

### curl commands used in this skill

```bash
curl --version                                # Features line must list HTTP3
curl --http3-only https://target.example/     # HTTP/3 or fail (no silent fallback)
curl --http3 https://target.example/          # HTTP/3 with TCP fallback ("HTTPS eyeballing")
curl --alt-svc altsvc.cache https://target.example/   # use/update an Alt-Svc cache file
curl --http2 https://target.example/          # fallback-leg comparison
curl --http1.1 https://target.example/        # fallback-leg comparison
```

Note what curl cannot do: it will not send malformed field blocks, it will not let you replay a captured first flight, and `--http3` without `-only` hides UDP failure behind fallback. Those jobs belong to aioquic or a raw socket, as in the deep dives.

### quiche lab endpoints

From the quiche project's own documentation, after building the repository:

```bash
# HTTP/3 server on the test certificate (self-signed; lab only).
cargo run --manifest-path=tools/apps/Cargo.toml --bin quiche-server -- \
    --cert tools/apps/src/bin/cert.crt \
    --key tools/apps/src/bin/cert.key

# Client against any HTTP/3 endpoint.
cargo run --manifest-path=tools/apps/Cargo.toml --bin quiche-client -- \
    https://target.example:8443/
```

### aioquic lab endpoints

```bash
# Example HTTP/3 server (from the aioquic repository checkout).
python examples/http3_server.py --certificate cert.pem --private-key key.pem

# Example client, including the ticket and 0-RTT workflow used earlier.
python examples/http3_client.py --ca-certs cert.pem https://localhost:4433/
```

### Capture and decryption

```bash
# Capture the UDP side of your own tests.
tcpdump -i any -w h3-test.pcap 'udp port 443'

# Point Wireshark/tshark at the key log your client wrote
# (aioquic: --secrets-log keys.log) to decrypt your own QUIC traffic.
tshark -r h3-test.pcap -o tls.keylog_file:keys.log -Y http3
```

Decrypt only traffic you generated or are explicitly authorized to inspect; a key log decrypts everything its keys cover.

## Evidence & reporting

QUIC findings are unusually easy to over-claim and unusually easy to prove properly, because the protocol gives you artifacts: handshakes are logged, settings are explicit, and qlog exists. A report in this area should contain:

| Claim | Minimum evidence |
|---|---|
| Target serves HTTP/3 with stated parameters | qlog or keylog-decrypted capture of a full handshake; the transport parameters and SETTINGS as received; date, PoP/edge location, and source address of the test |
| Stack/version identification | At least two independent fingerprint signals, stated as "consistent with", plus the version source (banner, error behaviour, client confirmation) |
| Downgrade inconsistency | The control matrix: same request, same credentials, three protocol versions, outcomes side by side |
| 0-RTT replay | Proof early data was accepted (qlog/client log); the non-idempotent action; the replayed flight (your capture) and the second execution's observable effect on your own test object; whether the replay succeeded same-instance, cross-instance, or both |
| Migration / path-validation flaw | qlog or capture showing the new-address packet and the server's response volume/behaviour before validation completed; the RFC 9000 section the behaviour contradicts |
| Amplification accounting | Byte counts: bytes sent by you, bytes received before validation, the ratio, per variant tested (single Initial, coalesced, token-bearing); the 3x reference from RFC 9000, Section 8.1 |
| Translation smuggling | The exact field block or framing anomaly (client code or byte capture), the front-end response, the back-end interpretation evidence from your own follow-up request, and the affected downgrade leg (which gateway, which backend protocol) |
| QPACK budget flaw | The peer's advertised settings, the number of blocked streams created, the expected error, the observed behaviour, and the budget state after abandonment |
| CVE exposure | Affected version range from the vendor advisory, target version evidence, module-enabled evidence (a completed HTTP/3 handshake), and whether validation was functional (lab) or version-only (production) |

Reporting rules specific to this family:

- **Label the status of every technique** (demonstrated / specified risk / theoretical) in the finding itself, matching the labels in this skill. A specified-risk finding reported in demonstrated language is a fabrication risk, not a style issue.
- **Separate the primitive from the impact.** "Gateway desync exists" and "therefore other users' requests can be poisoned" are two claims; the first is proven by your differential, the second is analysis from connection-reuse behaviour. Write both, labelled as such.
- **DoS findings report the measured unit cost and the missing limit**, never a claim about total capacity you did not test. "Leaks ~96 bytes per coalesced packet, unbounded, pre-handshake, lab-measured" is a complete finding; "could take the site down" is a guess.
- **Name the layer that owns the fix**: stack version, gateway configuration, application idempotency, or client behaviour. QUIC findings die in triage when the reader cannot tell whose bug it is.
- CWE mappings: translation smuggling CWE-444; 0-RTT replay CWE-294; exhaustion classes CWE-400; token-validation and amplification bypasses CWE-346 (with CWE-444 or CWE-400 as the impact-side mapping where relevant). State the mapping as an approximation when it is one.

## Defence notes

For the blue side of the report — each item maps to a deep dive above:

- **0-RTT:** disable early data unless the latency win is measured and needed; if enabled, restrict it to idempotent requests at the edge, deploy a *shared* anti-replay mechanism across every accepting instance (RFC 8446, Appendix E.5 profile), honour and propagate `Early-Data: 1`, and answer unverifiable forwarded early-data requests with `425 Too Early` (RFC 8470).
- **Address validation and amplification:** enable Retry where the latency cost is acceptable; if not, verify your stack's 3x accounting with coalesced and multi-packet datagrams after every upgrade; never deploy a default token handler you have not read — validation must fail closed.
- **Migration:** enforce path validation before moving return traffic, keep the anti-amplification limit on unvalidated paths, issue fresh CIDs per path, and set `disable_active_migration` on deployments whose load balancing cannot tolerate migration.
- **Connection IDs:** generate CIDs with a keyed encoding (QUIC-LB style) rather than plaintext structure; rotate per path; treat CID contents as a backend map and a potential tracking identifier, because to an observer they are both.
- **Translation gateways:** validate HTTP/3 field blocks at least as strictly as the strictest back-end behind the gateway; reject connection-specific headers and framing disagreements (declared Content-Length versus actual DATA) instead of repairing them; prefer HTTP/2 or HTTP/3 to the back-end so no HTTP/1.1 framing is ever synthesized; keep gateway versions current — the HAProxy line shows this class is actively found and fixed.
- **QPACK:** set `SETTINGS_QPACK_BLOCKED_STREAMS` explicitly whenever the dynamic table is enabled (a default of 0 beside a non-zero table capacity is the exact configuration that hid Netty's broken check); set `SETTINGS_MAX_FIELD_SECTION_SIZE`; test budget release on stream abandonment when upgrading the stack.
- **Alt-Svc:** strip Alt-Svc and the other hop-by-hop headers on *every* proxy code path, including upgrade responses; advertise deliberately per vhost; treat unexpected `persist=1` as a configuration smell.
- **Stack hygiene:** track QUIC-stack advisories as their own feed (NGINX, LSQUIC, quiche, Netty, HAProxy all publish them); prefer builds whose HTTP/3 module is no longer labelled experimental for production exposure; remember that TCP-era WAF, IDS, and logging coverage usually sees none of the UDP/443 path — route QUIC telemetry (qlog or stack logs) into the same monitoring the TCP path enjoys.
- **Fallback parity:** every control enforced on HTTP/3 must be enforced identically on the HTTP/2 and HTTP/1.1 legs, because clients move between them without asking you (UDP blocking, RFC 9308, makes fallback a permanent feature, not an edge case).

## Common mistakes

- **Testing HTTP/3 with a client that silently fell back.** `curl --http3` over a blocked UDP path returns a perfectly good HTTP/2 response and a perfectly wrong conclusion. Use `--http3-only` for proof, and check the version line in verbose output.
- **Claiming a smuggling result on a pure HTTP/3 path.** If there is no translation leg, there is no classic desync; a "smuggled" result there means you misread a response. Find the leg first.
- **Reporting "accepts 0-RTT" as a vulnerability.** Acceptance is a feature. The finding is a replayable non-idempotent action, or anti-replay that fails across instances.
- **Proving DoS by doing DoS.** Every exhaustion class here has a unit-cost proof. If your evidence requires the word "sustained", you have left the methodology.
- **Spoofing a source address to "demonstrate" reflection.** Never authorized under this skill; the property is fully proven by accounting from your own address.
- **Fingerprinting from one banner.** Server headers are rewritten, stripped, and lied about. Two independent signals minimum.
- **Assuming the edge and the origin run the same stack.** The edge's QUIC implementation, the gateway's translator, and the origin are three different codebases with three different CVE feeds.
- **Forgetting the fallback is a different security posture.** Half of "HTTP/3 findings" are actually "the HTTP/1.1 leg never got the control". Test the matrix, not the protocol.
- **Treating a fuzz crash as a finding.** Minimize, classify, check the fixed list, report the version delta.
- **Ignoring MTU and network conditions in reproductions.** At least one documented QUIC memory-disclosure class only triggers at MTU ≥ 4096. A lab that cannot reproduce the condition proves nothing about the target.

## Worked walkthrough

A complete amplification-accounting measurement against a QUIC
server the operator runs themselves, proving the RFC 9000 §8.1
property — before address validation, a server sends at most three
times the bytes it received — from the operator's own address, with
no spoofed source and no third party involved. The same script and
arithmetic are then what an authorized engagement runs against an
in-scope target, at single-digit packet counts.

**Lab setup.** Start a local HTTP/3 server from the aioquic checkout
with a lab certificate, and confirm ordinary HTTP/3 works before
measuring anything abnormal. A measurement against a server that
does not complete a normal handshake proves nothing.

```bash
# Terminal 1: lab HTTP/3 server (aioquic example, lab cert only)
python examples/http3_server.py \
    --certificate cert.pem --private-key key.pem --host 127.0.0.1

# Terminal 2: prove the normal path first (no silent TCP fallback)
curl --http3-only -sv --cacert cert.pem https://127.0.0.1:4433/ -o /dev/null
curl --version | grep -o 'Features:.*'   # must list HTTP3
```

**The probe.** One padded Initial-sized datagram carrying an
unsupported version elicits a Version Negotiation response; a
supported-version Initial elicits the server's first flight. Either
way the accounting question is identical: total response bytes
received before the client sends anything else, divided by bytes
sent. The script sends exactly one datagram per variant, waits,
sums everything that arrives, and stops — proof volume, not load.

```python
#!/usr/bin/env python3
"""Measure pre-validation response bytes from your own QUIC server.

Sends ONE padded Initial-sized datagram, sums all response bytes
that arrive within the timeout, and compares against the RFC 9000
Section 8.1 anti-amplification cap of 3x bytes received.
Usage: python3 amp_probe.py 127.0.0.1 4433
"""
import socket
import struct
import sys


def build_initial(version: int, total: int = 1200) -> bytes:
    dcid = bytes(range(0x10, 0x18))   # 8-byte destination CID
    scid = bytes(range(0x20, 0x28))   # 8-byte source CID
    pkt = bytearray()
    pkt.append(0xC3)                  # long header, Initial, 4-byte PN
    pkt += struct.pack("!I", version)
    pkt.append(len(dcid)); pkt += dcid
    pkt.append(len(scid)); pkt += scid
    pkt.append(0)                     # token length 0
    # Length varint (2-byte form) covering packet number + padding.
    payload_len = total - len(pkt) - 2
    pkt += struct.pack("!H", payload_len | 0x4000)
    pkt += b"\x00\x00\x00\x01"        # packet number
    pkt += b"\x00" * (total - len(pkt))   # PADDING frames
    assert len(pkt) == total
    return bytes(pkt)


def measure(host: str, port: int, version: int) -> None:
    probe = build_initial(version)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(2.0)
    sock.sendto(probe, (host, port))
    received = 0
    datagrams = 0
    try:
        while True:
            data, _ = sock.recvfrom(65535)
            received += len(data)
            datagrams += 1
            sock.settimeout(0.5)      # drain the rest of the flight
    except socket.timeout:
        pass
    ratio = received / len(probe) if received else 0.0
    verdict = "within 3x cap" if received <= 3 * len(probe) else "EXCEEDS 3x cap"
    print(f"version=0x{version:08x} sent={len(probe)}B "
          f"received={received}B in {datagrams} datagram(s) "
          f"ratio={ratio:.2f}x -> {verdict}")


if __name__ == "__main__":
    host, port = sys.argv[1], int(sys.argv[2])
    measure(host, port, 0xFF00001D)   # unsupported draft version -> VN
    measure(host, port, 0x00000001)   # QUIC v1 Initial -> first flight
```

```bash
python3 amp_probe.py 127.0.0.1 4433
# Expected shape against a conforming lab server:
#   version=0xff00001d sent=1200B received=<small VN packet> ratio=<1x
#   version=0x00000001 sent=1200B received=<first flight>   ratio=<=3.00x
```

**Variants that separate accounting bugs.** Repeat the measurement
with one change at a time, exactly as the amplification deep dive
prescribes: a coalesced datagram carrying several Initial packets
(per-packet vs per-datagram crediting is where implementations have
miscounted), and — where the client code allows — an Initial
carrying a random non-empty token (a token handler that treats
garbage as address validation lifts the cap entirely). Each variant
is one datagram from your own address; the byte counts are the
evidence.

**Capture cross-check.** Packet counts from a script are corroborated
with a capture of your own traffic, so the report does not rest on
one tool's accounting:

```bash
tcpdump -i lo -w amp-probe.pcap 'udp port 4433' &
sleep 1; python3 amp_probe.py 127.0.0.1 4433; sleep 1; kill %1
tshark -r amp-probe.pcap -T fields -e frame.len -e udp.dstport \
  | awk '{s[$2]+=$1} END {for (p in s) print p, s[p]}'
```

**Result written up.** Report per variant: bytes sent, bytes
received before validation, ratio, datagram count, server stack and
version, and whether Retry was used. A consistent ratio above 3.00x
is the finding, with the capture attached; a ratio within the cap is
an effective control credited as such. At no point is traffic
reflected at a third party or a source address spoofed — the
property is fully established by accounting from your own address,
which is precisely why this proof is safe to run in production scope
at trivial volume.

## Self-check

Before closing an HTTP/3 / QUIC workstream, confirm each line:

- [ ] Authorization record covers the edge tier, UDP probing, source addresses, volume ceiling, and replay of my own flights.
- [ ] Discovery is proven by a completed QUIC handshake, not by an Alt-Svc advertisement alone.
- [ ] Transport parameters and HTTP/3 SETTINGS are recorded for every in-scope origin.
- [ ] Stack identification rests on at least two independent signals and is worded as "consistent with".
- [ ] The H3 / H2 / H1.1 control matrix was executed with identical requests and credentials.
- [ ] Version Negotiation contents were recorded; RFC 9368 support was checked before any downgrade language was used.
- [ ] 0-RTT acceptance was proven from client or qlog evidence, not inferred from ticket issuance.
- [ ] Any replay claim used my own tickets and accounts, and states same-instance versus cross-instance results separately.
- [ ] Migration tests ran only on my own connections; the no-validation negative control used my own DCID and addresses.
- [ ] CID analysis reports sample counts and measured byte-position behaviour, not impressions.
- [ ] Amplification claims are byte-accounted against the RFC 9000 3x cap, per variant, with no spoofed traffic sent.
- [ ] Smuggling claims name the translation leg and rest on self-directed differential detection only.
- [ ] QPACK claims record the advertised settings and test budget release after abandonment, not only admission.
- [ ] Every DoS-class statement reports a measured unit cost at proof volume; nothing was demonstrated at degrading volume.
- [ ] Every technique in the report carries its honest status label: demonstrated, specified risk, or theoretical.
- [ ] CVE claims cite the vendor advisory's affected range and the target's version evidence.
- [ ] No code, flag, or protocol detail appears in the report that is not backed by a source in Sources & references.

## Sources & references

Specifications:

- RFC 8999 — Version-Independent Properties of QUIC.
- RFC 9000 — QUIC: A UDP-Based Multiplexed and Secure Transport (Sections 5, 8, 9, 14, 18.2 used throughout).
- RFC 9001 — Using TLS to Secure QUIC (Section 5, Initial keys; Section 9.2, replay).
- RFC 9002 — QUIC Loss Detection and Congestion Control.
- RFC 9114 — HTTP/3 (Sections 4.2, 7.2; SETTINGS and error-code registries).
- RFC 9204 — QPACK: Field Compression for HTTP/3 (Section 2.1.2, blocked-stream accounting).
- RFC 9110 — HTTP Semantics (Section 10.3.3, Alt-Svc; obsoletes RFC 7838).
- RFC 8446 — TLS 1.3 (Section 2.3 and Appendix E.5, early data and anti-replay profiles).
- RFC 8470 — Using Early Data in HTTP (`425 Too Early`, `Early-Data` header field).
- RFC 9218 — Extensible Prioritization Scheme for HTTP.
- RFC 9221 — An Unreliable Datagram Extension to QUIC.
- RFC 9287 — Greasing the QUIC Bit.
- RFC 9308 — Applicability of the QUIC Transport Protocol (UDP blocking and fallback).
- RFC 9368 — Compatible Version Negotiation for QUIC.
- RFC 9369 — QUIC Version 2.
- IETF QUIC WG draft series — QUIC-LB: Generating Routable QUIC Connection IDs (draft-ietf-quic-load-balancers).

Published research, advisories, and post-mortems:

- Imperva Offensive Team — "QUIC-LEAK (CVE-2025-54939): Pre-Handshake Remote Denial of Service in LSQUIC" (2025), and the LiteSpeed security update fixing LSQUIC 4.3.1 / OpenLiteSpeed 1.8.4 / LiteSpeed Web Server 6.3.4.
- I0 — "HTTP3 Request Smuggling With HAProxy" (i0.rs), building on the HTTP3ONSTEROIDS research line.
- HAProxy / CVE records — CVE-2023-25950 (smuggling via malformed header field name), CVE-2024-53008 (HTTP/3 smuggling bypassing ACLs), CVE-2026-33555 (HTTP/3 parser body-length desynchronization).
- NGINX security advisories — CVE-2024-24989 / CVE-2024-24990 (February 2024) and CVE-2024-31079 / CVE-2024-32760 / CVE-2024-34161 / CVE-2024-35200 (May 2024), all in the experimental ngx_http_v3_module.
- Netty security advisories — CVE-2026-44894 / GHSA-cmm3-54f8-px4j (default QUIC token handler accepting any token), CVE-2026-48748 / GHSA-4grm-h2qv-h6w6 (QPACK blocked-stream memory exhaustion), GHSA-25w5-4jgp-m94q (incomplete fix: abandoned blocked streams).
- Cloudflare Blog — "QUIC action: patching a broadcast address amplification vulnerability" (per-listener amplification accounting post-mortem).
- Rapid7 vulnerability database — CVE-2026-35191 (OpenSSL QUIC anti-amplification crediting error).
- Caddy security advisory — CVE-2026-55458 / GHSA-8qx7-j2v2-x6q5 (hop-by-hop header leakage, including Alt-Svc, on WebSocket upgrade responses; fixed in 2.11.5).
- HackerOne report 3483902 (curl) — Alt-Svc attribute leakage between entries in libcurl's parser; closed as informative; reproduction on curl 8.17.0.
- Chatzoglou, Kampourakis, Kambourakis, Stavrou — "Chaos by Design" (Black Hat USA 2026): QPACK blocked-stream server-side race orchestration and HTTP/3 priority manipulation.
- Zedd Yu — "QUIC and HTTP/3 Request Smuggling: A First Look at Stream-Multiplexing Desync Primitives" (2026): analysis of why the classic primitive does not port to pure HTTP/3 and re-emerges at translation boundaries.

Tool documentation:

- curl — "HTTP/3 with curl" (curl.se/docs/http3.html): backends, `--http3` / `--http3-only` semantics, `--alt-svc`.
- aioquic project — examples/http3_client.py and http3_server.py (flags `--zero-rtt`, `--session-ticket`, `--quic-log`, `--secrets-log`, `--negotiate-v2`, `--ca-certs` as used in this skill), H3Connection API.
- quiche project (Cloudflare) — quiche-apps documentation for `quiche-client` / `quiche-server` invocation.
- ngtcp2 / nghttp3 projects — library and example-program documentation; curl's non-experimental QUIC backend.

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| RFC 9000: QUIC: A UDP-Based Multiplexed and Secure Transport | https://www.rfc-editor.org/rfc/rfc9000.html | Address validation, anti-amplification limit, migration and transport parameters |
| RFC 9001: Using TLS to Secure QUIC | https://www.rfc-editor.org/rfc/rfc9001.html | Initial keys and the explicit 0-RTT replay warning (§9.2) |
| RFC 9114: HTTP/3 | https://www.rfc-editor.org/rfc/rfc9114.html | Stream mapping, SETTINGS, field-section and error-code rules |
| RFC 9204: QPACK: Field Compression for HTTP/3 | https://www.rfc-editor.org/rfc/rfc9204.html | Blocked-stream accounting and encoder/decoder streams |
| RFC 9368: Compatible Version Negotiation for QUIC | https://www.rfc-editor.org/rfc/rfc9368.html | Authenticated compatible negotiation vs unauthenticated VN packets |
| RFC 9369: QUIC Version 2 | https://www.rfc-editor.org/rfc/rfc9369.html | QUIC v2 version value and compatible-pair context |
| RFC 8470: Using Early Data in HTTP | https://www.rfc-editor.org/rfc/rfc8470.html | 425 Too Early and Early-Data header handling at gateways |
| RFC 9110: HTTP Semantics | https://www.rfc-editor.org/rfc/rfc9110.html | Alt-Svc (§10.3.3) and HTTP field semantics the gateway must preserve |
| curl — HTTP/3 with curl | https://curl.se/docs/http3.html | --http3 vs --http3-only fallback semantics and backend status |
| aioquic documentation | https://aioquic.readthedocs.io/en/latest/ | Example client/server flags and H3Connection API used for probes |
| Cloudflare — quiche | https://github.com/cloudflare/quiche | quiche-client/quiche-server lab endpoints and reference stack |
| ngtcp2 | https://github.com/ngtcp2/ngtcp2 | Reference QUIC library behind curl's non-experimental backend |

*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-http3-attacks - HTTP/3 and QUIC exposure checks.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_http3.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py http3 --help
```

Sinopsis: `usage: offensive_http3 [-h] --host HOST [--port PORT] [--h2] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py http3 --host 10.0.0.5
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py http3 --evidence ./evidence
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
| `--h2` | cek h2c upgrade juga |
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
