---
name: offensive-request-smuggling
description: Detect and confirm HTTP request smuggling and desync flaws including CL.TE, TE.CL, and HTTP/2 variants during authorized web security assessments.
---
# HTTP Request Smuggling

Systematic, authorized methodology for finding, confirming, and reporting HTTP request smuggling and front-end / back-end desynchronization flaws at proof-of-concept level.

## Overview
Level: Advanced

HTTP request smuggling exists when two HTTP-aware components in a request chain disagree about where one request ends and the next begins. The front-end (CDN, reverse proxy, load balancer, WAF, or cache) forwards a byte stream to a back-end server. If both sides parse message framing differently, an attacker-controlled prefix can be left in the back-end socket buffer and interpreted as the start of the next victim's request.

The core disagreement is almost always about message length:

- `Content-Length` (CL): the number of body bytes that follow.
- `Transfer-Encoding` (TE): chunked framing, where the body is a series of sized chunks terminated by a zero-size chunk.

When one side honours CL and the other honours TE, or when one side accepts an obfuscated TE header that the other side ignores, the boundary between two requests shifts. That shift is the desync.

Modern variants extend the same idea beyond HTTP/1.1:

- HTTP/2 to HTTP/1.1 translation desync, where a front-end speaks HTTP/2 to clients and downgrades to HTTP/1.1 upstream.
- HTTP/2 pseudo-header and header injection that becomes a smuggled request after downgrade.
- CL.0 and response-queue poisoning, where a body is ignored on one side and treated as a new request or response on the other.
- Connection-reuse desync on keep-alive pools shared between users.

Impact, when confirmed, can include:

- Poisoning the next request on a shared back-end connection.
- Bypassing front-end access controls that only inspect the first request in the stream.
- Web cache poisoning when a smuggled response is stored.
- Credential or header capture when a victim request is appended to an attacker-controlled endpoint.
- Session hijacking and account-level actions in severe cases.

This skill stays at proof-of-concept level. Confirmation uses timing, differential responses, and self-directed follow-up requests on connections the tester controls. It does not require poisoning real users, storing malicious cache entries for victims, or performing destructive actions.

Key terms used throughout:

| Term | Meaning |
|---|---|
| Front-end | First server the client talks to; CDN, proxy, LB, WAF |
| Back-end | Origin or application server behind the front-end |
| Desync | The two sides disagree on request boundaries |
| Smuggled request | Attacker bytes treated as a separate request |
| Socket poisoning | Smuggled prefix prepended to the next request |
| CL.TE | Front-end uses CL, back-end uses TE |
| TE.CL | Front-end uses TE, back-end uses CL |
| CL.0 | Back-end ignores body on certain endpoints entirely |
| H2.CL / H2.TE | HTTP/2 downgrade desync using CL or TE equivalents |
| Response queue poisoning | Responses shift so users receive another response |

## When to use

Use this skill when any of the following conditions apply:

- The target sits behind a CDN, reverse proxy, load balancer, API gateway, or WAF that forwards to a separate origin.
- The stack mixes vendors or versions, for example a cloud CDN in front of a self-hosted application server.
- HTTP/2 is enabled at the edge but the origin only speaks HTTP/1.1, so translation happens somewhere in the chain.
- Keep-alive or connection pooling is shared across users, which is the default for most proxy-to-origin pools.
- A prior scan, banner, or error page hints at two different server technologies handling the same request.
- The engagement scope explicitly includes infrastructure-level web flaws, not only application logic flaws.
- Unexplained intermittent 400 errors, mixed responses, or cache anomalies suggest boundary confusion is already occurring.
- A bug bounty program lists desync, cache poisoning, or proxy behaviour in scope for the target hostnames.

Do not use this skill when:

- The target is a single server with no intermediary and no connection reuse across trust boundaries; test other classes.
- Active testing is not authorized for the hostname in question.
- The only available test window is a fragile production peak where even timing probes could degrade real users and the client has not accepted that risk in writing.
- The scope excludes the CDN or proxy layer that would need to be probed; a desync cannot be attributed without both sides.

## Authorization & scope

Gate: before any active step, record the target, the scope, and the permission. Do not send a single crafted framing probe until this gate is complete.

Record, in the engagement notes, at minimum:

| Field | What to record |
|---|---|
| Target hostnames | Every hostname and port to be probed |
| IP / CDN scope | Whether edge IPs and CDN nodes are in scope |
| Permission source | Signed rules of engagement, ticket, or program policy |
| Named authorizer | Person or program that granted permission |
| Test window | Dates, times, and timezone for active probing |
| Source identity | Source IP, test account, and user-agent marker |
| Rate limits | Maximum request rate agreed with the client |
| Prohibited actions | Cache poisoning of real users, persistence, DoS |
| Data handling | How captured evidence is stored and who sees it |
| Stop conditions | Errors, latency, or client contact that halt testing |
| Emergency contact | Who to reach if production behaviour changes |

Authorization rules for this technique class:

- Authorized use only. Probing framing behaviour on systems you do not own or have no written permission to test is out of bounds.
- Timing and differential probes come first. Socket-poisoning confirmation that could affect another user is the last step, is performed only if the scope explicitly allows it, and uses the smallest possible proof.
- Never intentionally poison a shared cache entry or a shared connection in a way that serves attacker content to real users outside a controlled, self-directed confirmation.
- If a probe appears to affect other users, stop, preserve the evidence, notify the client contact, and do not repeat it.
- Mark test traffic clearly where the client requests it, for example with an agreed header or user-agent token, so defenders can distinguish testing from genuine attack traffic.
- Respect scope boundaries between hostnames. Permission for one subdomain does not imply permission for the CDN configuration shared with another subdomain.

## Workflow

### Phase 1 - Map the request chain

1. Resolve the target and note CDN, DNS, and certificate signals.
2. Record response headers that identify layers, such as `Via`, `Server`, `X-Cache`, and vendor-specific edge headers.
3. Compare responses fetched over HTTP/1.1 and HTTP/2.
4. Note whether the edge terminates TLS or passes it through.
5. Identify likely origin technology from errors and headers.
6. List every hostname sharing the same edge configuration.
7. Build a simple chain diagram: client, edge, cache, origin.
8. Mark which hops are in scope and which are third-party.

### Phase 2 - Establish a clean baseline

1. Send repeated ordinary GET requests and record status, length, and timing distributions.
2. Send ordinary POST requests with a correct `Content-Length` and record the same measurements.
3. Send a well-formed chunked POST where the stack supports it.
4. Note how the stack treats duplicate headers on benign input.
5. Record default timeout behaviour for slow or incomplete bodies.
6. Save raw request and response pairs for later comparison.
7. Confirm the test account and session behave normally.
8. Verify no WAF rule blocks the baseline traffic itself.

### Phase 3 - Detect disagreement safely

1. Start with timing-based detection, which does not poison a socket for the next user.
2. Send a CL.TE timing probe: a request crafted so that, if the back-end honours TE, it waits for chunk data that never fully arrives and times out measurably.
3. Send the mirrored TE.CL timing probe for the opposite pairing.
4. Send control requests that should never time out, interleaved with probes, to rule out general slowness.
5. Repeat each probe several times; a single slow response is noise, a repeatable pattern tied to one probe shape is signal.
6. Vary one element at a time so the trigger stays attributable.
7. Record exact byte layout, timing, and response for each probe.
8. Stop detection here if timing results are inconclusive and the scope does not allow stronger confirmation.

### Phase 4 - Confirm with differential responses

1. Use a probe designed to produce a visible, self-directed difference, such as a smuggled method or path prefix that changes the status code of a follow-up request you send.
2. Send the attack request followed immediately by your own normal request on the same workflow where tooling allows it.
3. Compare the follow-up response against the Phase 2 baseline: status, length, redirect target, and reflected content.
4. Repeat the sequence: attack-then-normal and normal-then-normal. The anomaly should appear only after the attack request.
5. Test a second follow-up path to rule out endpoint quirks.
6. Keep the smuggled prefix harmless: an invalid method, a known 404 path, or a header that only changes your own response.
7. Do not use a victim account, a real user session, or stored content as the confirmation oracle.
8. If confirmation would require affecting other users, stop and report the timing evidence as a probable finding instead.

### Phase 5 - Classify the variant

1. Determine which side honoured which framing header.
2. Identify the exact obfuscation or condition that triggered it.
3. Test whether the flaw needs a specific endpoint, method, or header combination, or applies site-wide.
4. Check whether HTTP/2 entry points change the result.
5. Check whether the flaw also yields response queue poisoning or only request socket poisoning.
6. Record the minimal byte sequence that reproduces the desync.
7. Name the variant using the taxonomy in the Techniques section.

### Phase 6 - Assess impact at proof-of-concept level

1. Show, with your own requests only, that a follow-up request can be influenced: redirected, errored, or reflected.
2. Reason explicitly about what the same primitive would allow against shared connections, and label that reasoning as such.
3. Check whether front-end-only controls, such as path ACLs or header-based routing, can be bypassed in your own test case.
4. Check whether a cache sits in the chain; note the poisoning potential without storing content for real users.
5. Do not harvest credentials, tokens, or other users' data.
6. Record severity drivers: shared pooling, cache presence, authentication endpoints in scope, and edge ubiquity.

### Phase 7 - Report and hand over for remediation

1. Assemble evidence using the Evidence and reporting format.
2. Include the minimal reproduction, timings, and differentials.
3. State the affected hostnames, endpoints, and protocol paths.
4. State clearly what was proven and what was only inferred.
5. Recommend the defence measures from the Defence notes section.
6. Agree a retest window and the exact probes to be re-run.
7. Delete or hand over any test artefacts as the client directs.

## Techniques

### CL.TE and TE.CL basics

In CL.TE, the front-end forwards based on `Content-Length` while the back-end parses chunked encoding. The attacker sends a body whose CL value covers only part of the chunked stream; the rest is left as the start of the next request on the back-end socket.

In TE.CL, the roles reverse. The front-end parses chunks and the back-end reads only CL bytes, again leaving a remainder behind.

| Variant | Front-end honours | Back-end honours | Typical signal |
|---|---|---|---|
| CL.TE | Content-Length | Transfer-Encoding | Timeout or poisoned follow-up |
| TE.CL | Transfer-Encoding | Content-Length | Timeout or poisoned follow-up |
| CL.TE with obfuscation | CL, ignores odd TE | TE, accepts odd TE | Same as CL.TE, filter-dependent |
| TE.CL with obfuscation | TE, accepts odd TE | CL, ignores odd TE | Same as TE.CL, filter-dependent |
| Duplicate CL mismatch | First CL value | Second CL value | Length disagreement, 400 or desync |
| CL.0 | Forwards body | Ignores body on endpoint | Body parsed as next request |

### Transfer-Encoding obfuscation

Back-ends and front-ends differ in how strictly they parse the TE header name and value. A header that one side treats as valid chunked encoding may be ignored entirely by the other side. Each obfuscation below is a hypothesis to test one at a time.

| Obfuscation family | Example pattern (descriptive) | Why it can desync |
|---|---|---|
| Whitespace before colon | Space between header name and colon | Lenient parser accepts, strict ignores |
| Whitespace in value | Leading space or tab in the value | Value matching differs per parser |
| Trailing whitespace | Space after the value `chunked` | One side trims, the other rejects |
| Vertical tab / form feed | Non-standard whitespace bytes | Rarely handled identically |
| Underscore in name | `Transfer_Encoding` style separator | Some parsers normalise, some do not |
| Hyphen variation | Missing or doubled hyphen | Name matching differs |
| Case variation | Mixed-case header name or value | Usually safe; test before assuming |
| Duplicate TE headers | Two TE headers with different values | First-wins vs last-wins vs reject |
| TE plus identity value | Combined values in one header | One side sees chunked, other does not |
| Chunked with extension | Chunk extensions present | Extension handling differs |
| TE over HTTP/2 field | Lowercase field translation issue | Downgrade layer may re-add framing |
| Null or control byte | Control byte inside the header line | Parser truncation differs |
| Line folding legacy | Obsolete folded header continuation | Legacy parsers still accept it |
| TE in trailers | Framing signalled late | Rarely parsed consistently |

Signals and edge cases for obfuscation testing:

| Observation | Likely meaning |
|---|---|
| Probe times out only with one obfuscation | That form is accepted by one side only |
| Front-end returns 400, back-end never reached | Edge rejects; try a different family |
| Both sides accept and respond normally | No disagreement for that form |
| Behaviour differs by endpoint | Per-route proxy rules change parsing |
| Behaviour differs by user-agent or host | Virtual-host routing reaches other origins |

### Timing-based detection

Timing probes are the safest first oracle because a request that leaves the back-end waiting for a body that will never complete produces a measurable delay without needing a victim request.

| Probe shape | Expected if vulnerable | Control expectation |
|---|---|---|
| CL.TE partial chunk | Back-end timeout delay | Fast normal response |
| TE.CL short CL body | Back-end timeout delay | Fast normal response |
| Well-formed equivalent | Fast normal response | Fast normal response |
| Invalid framing control | Immediate 400 or close | Immediate 400 or close |

Good timing practice:

- Measure the baseline distribution before sending any probe.
- Run probes and controls interleaved, not in separate blocks.
- Repeat enough times to separate signal from network jitter.
- Use a delay threshold decided before looking at the results.
- Record client-side and, if provided, server-side timings.
- Treat a single outlier as noise, never as confirmation.

### Differential confirmation

Differential confirmation compares a follow-up request sent after an attack request with the same follow-up sent after a normal request. A repeatable difference proves socket poisoning.

| Follow-up oracle | Poisoned result | Clean result |
|---|---|---|
| Status code | Unexpected 404, 405, or 400 | Normal 200 |
| Redirect target | Redirect to smuggled path | Normal target |
| Response length | Markedly different length | Baseline length |
| Reflected path | Smuggled prefix reflected | Own path reflected |
| Header reflection | Smuggled header echoed | No extra echo |
| Error page origin | Back-end error style | Front-end error style |

Edge cases that create false differentials:

- Load balancing across origins with different configurations.
- Caching of the follow-up response from an earlier test.
- Rate limiting or WAF scoring triggered by probe volume.
- Session-dependent content that changes between requests.
- A/B tests or geographic routing changing the response body.

Control for each by repeating, alternating order, clearing cache influence with unique query markers, and slowing the rate.

### HTTP/2 desync and downgrade

When the edge accepts HTTP/2 and downgrades to HTTP/1.1, framing is synthesised during translation. That synthesis is a rich source of disagreement, because HTTP/2 has no chunked encoding and expresses length differently.

| Variant | Mechanism | Signal |
|---|---|---|
| H2.CL | Injected or mismatched length on downgrade | Origin reads wrong body length |
| H2.TE | TE header passed through on downgrade | Origin honours TE the edge ignored |
| Pseudo-header injection | Value contains request-line material | Extra request appears at origin |
| Header value CRLF | Newlines in a header value survive | Split request after downgrade |
| CONNECT / authority quirks | Tunnel semantics mistranslated | Routing or framing confusion |
| CONTINUATION handling | Header block fragmentation differs | Parser state divergence |
| Content-Length mismatch | H2 DATA length vs declared CL differ | One side trusts the declaration |

HTTP/2 testing notes:

- Confirm the entry protocol actually negotiates HTTP/2.
- Confirm downgrade happens; some stacks are HTTP/2 end to end, which removes this entire variant family.
- Treat pseudo-header and header-value tests as injection tests first and desync tests second; classify by observed effect.
- Record the exact frames-level behaviour your tooling reports, not only the HTTP/1.1 reconstruction.

### CL.0 and endpoint-specific desync

In CL.0, the back-end ignores the request body entirely for a specific endpoint, for example a static file handler or a 302 response path, while the front-end forwards the body expecting it to be consumed. The ignored body becomes the next request.

| Condition | Why it matters |
|---|---|
| Endpoint returns redirect and ignores body | Classic CL.0 candidate |
| Static handler ignores POST body | Body left on the socket |
| Front-end reuses the connection after redirect | Poison reaches next request |
| Endpoint behaves differently by method | Test GET, POST, and HEAD forms |

### Response queue poisoning

If desync shifts responses as well as requests, a user can receive the response intended for a different request. Detect this only with your own queued requests: send a known sequence and check whether responses arrive offset by one position.

| Signal | Interpretation |
|---|---|
| Own second request returns first request's response | Queue offset by one |
| Response contains another test marker | Cross-request response leakage |
| Intermittent mismatched lengths | Partial or unstable desync |
| Queue recovers after connection reset | Pool-level, not app-level, fault |

Never attempt to capture a real user's response. If your own sequence shows an offset, that alone is sufficient evidence.

### Cache poisoning via desync

Where a shared cache sits in front of the origin, a smuggled request can cause a response to be stored under another URL. Assess this only in a controlled way:

- Use a unique, unguessable test URL owned by the engagement.
- Use a harmless marker response, never defacement content.
- Check cache headers to confirm storage and ageing behaviour.
- Remove or expire the test entry with the client's agreement.
- Report potential impact for normal URLs as inference, clearly labelled, rather than demonstrating it on live pages.

### Bypassing front-end controls

Front-end controls that inspect only the first request in a stream can be bypassed when the back-end sees a second, smuggled request that the front-end never inspected.

| Control | Bypass condition |
|---|---|
| Path ACL at the edge | Smuggled path never reaches edge rules |
| Header injection by edge | Smuggled request lacks injected auth headers |
| WAF body inspection | WAF sees one request, origin sees two |
| Rate limiting per request | Smuggled request is not counted |
| Routing by first request line | Smuggled request routed by origin default |

Demonstrate bypasses only against your own test resources and only where the scope includes the protected path class.

## Tooling

Use tooling appropriate to raw framing control. Normal browsers and high-level HTTP clients normalise headers and bodies, which destroys the exact byte layouts this class depends on.

| Tool | Use in this skill |
|---|---|
| Terminal with raw socket client | Hand-built byte-exact requests and timing |
| curl | Baseline requests, HTTP version checks, header capture |
| OpenSSL s_client | TLS-layer inspection and manual encrypted sessions |
| Burp Suite via Burp MCP | Crafted repeater requests, desync probes, logging |
| Burp Suite Repeater | Side-by-side probe and control comparison |
| Burp Suite Logger / history | Preserving raw evidence pairs |
| HTTP/2-capable client tooling | Frame-aware HTTP/2 downgrade probes |
| Packet capture on test host | Ground truth for bytes actually sent |
| Stopwatch / timing scripts | Repeatable latency measurement and statistics |
| Text diff tooling | Comparing baseline and follow-up responses |

Tooling rules:

- Verify the tool sends exactly the bytes you intended; some clients silently fix duplicate or malformed headers.
- Disable automatic header normalisation and auto-redirects when probing, or record precisely when they are enabled.
- Keep one tool as the evidence source of truth and export raw requests and responses from it.
- A browser is useful for chain mapping and impact context, not as the primary framing probe tool.
- Where Burp MCP is available, drive Burp Suite through it so probe sequences, timings, and history stay in one record.

## Evidence & reporting

Report every confirmed or probable desync in this format:

```text
Evidence -> Finding -> Path
```

Evidence:

- The exact raw attack request bytes, preserved unmodified.
- The raw control request and its response.
- Timing measurements for probes and controls, with repetitions.
- The follow-up request and its differing response, where used.
- Protocol versions, hostnames, and timestamps with timezone.
- The chain map showing which layers were involved.

Finding:

- The named variant, for example CL.TE with a stated obfuscation.
- Which side honoured which framing, and how that was deduced.
- Preconditions: endpoint, method, protocol, or header needs.
- What was proven with self-directed requests, stated plainly.
- What impact is inferred for shared connections or caches, labelled as inference rather than observation.
- Severity with its drivers: pooling, cache, auth surface.

Path:

- The sequence from first probe to confirmed effect, step by step.
- How an attacker would reach the vulnerable entry point.
- The remediation path: consistent framing, rejection rules, protocol choices, and the agreed retest probes.

Reporting cautions:

- Do not paste live session tokens or other users' data into a report; redact and reference evidence securely instead.
- Distinguish a timing-only probable finding from a confirmed differential finding; they carry different confidence.
- State negative results for variants tested and not found, so retest scope is clear.

## Defence notes

Defences that address the root cause, for the report:

- Use one framing signal only: reject requests that carry both `Content-Length` and `Transfer-Encoding`.
- Reject, never silently normalise, ambiguous TE headers, duplicate CL headers with differing values, and any header with whitespace or control-byte irregularities.
- Parse framing identically at every hop; prefer the same hardened parser or a strict validation layer at the edge.
- Prefer HTTP/2 or HTTP/3 end to end where possible; where downgrade is unavoidable, validate the synthesised HTTP/1.1 request as strictly as an external one.
- Strip or reject TE headers arriving over HTTP/2.
- Do not reuse back-end connections after an error, a timeout, or a request whose body was not fully consumed.
- Disable connection reuse for endpoints that ignore bodies, or ensure the body is drained before reuse.
- Normalise at the front-end by rewriting the request into a single unambiguous form before forwarding.
- Log framing anomalies centrally and alert on their spikes.
- Include desync probes in regression testing after proxy, CDN, or origin upgrades and configuration changes.
- Keep both sides patched; many desyncs are fixed parser bugs in one layer of an otherwise sound design.

## Common mistakes

- Sending probes before the authorization gate is recorded.
- Trusting a single slow response as proof of a timing desync.
- Using a high-level client that silently normalises the very malformed headers under test, then reporting a false negative.
- Testing only CL.TE and never the mirrored TE.CL pairing.
- Ignoring obfuscation families after the plain variant fails.
- Assuming HTTP/2 entry means HTTP/2 end to end.
- Poisoning a shared socket or cache in a way that reaches real users, instead of confirming with self-directed requests.
- Confusing load-balancer variance with a true differential.
- Forgetting cache, A/B, or session effects on follow-up checks.
- Reporting a bypass or poisoning impact as proven when only the desync primitive itself was demonstrated.
- Omitting the exact byte layout, making the finding impossible to reproduce or retest.
- Stopping at detection and never classifying the variant, which leaves remediation advice generic and unactionable.
- Repeating aggressive probes after the client reports impact, instead of stopping and escalating.

## Self-check

Before closing the assessment, confirm each item:

- [ ] Target, scope, and permission were recorded before probing.
- [ ] The request chain was mapped and in-scope hops identified.
- [ ] A clean baseline of status, length, and timing was saved.
- [ ] Timing probes were interleaved with controls and repeated.
- [ ] Both CL.TE and TE.CL pairings were tested.
- [ ] Relevant TE obfuscation families were tested one at a time.
- [ ] HTTP/2 downgrade variants were considered where applicable.
- [ ] CL.0 endpoint behaviour was checked on likely endpoints.
- [ ] Confirmation used only self-directed follow-up requests.
- [ ] No real user, session, or live cache entry was poisoned.
- [ ] The variant was classified and the minimal repro recorded.
- [ ] Proven impact and inferred impact are stated separately.
- [ ] Evidence follows the Evidence -> Finding -> Path format.
- [ ] Defence notes are specific to the observed variant.
- [ ] Negative results are recorded for variants not found.
- [ ] A retest plan with the exact probes is agreed.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
