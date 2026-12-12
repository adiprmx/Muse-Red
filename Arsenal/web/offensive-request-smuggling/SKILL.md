---
name: offensive-request-smuggling
description: Detect and confirm HTTP request smuggling and desync flaws including CL.TE, TE.CL, and HTTP/2 variants during authorized web security assessments.
---
# HTTP Request Smuggling

Systematic, authorized methodology for finding, confirming, and reporting HTTP request smuggling and front-end / back-end desynchronization flaws at proof-of-concept level.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** This skill stays at proof-of-concept level. Confirmation uses timing, differential responses, and self-directed follow-up requests on connections the tester controls. It does not require poisoning real users, storing malicious cache entries for victims, or performing destructive actions.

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

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not send a single crafted framing probe until this gate is complete.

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

```mermaid
flowchart LR
    A["1 · Map the request chain"] --> B["2 · Establish a clean baseline"] --> C["3 · Detect disagreement safely"] --> D["4 · Confirm with differential responses"] --> E["5 · Classify the variant"] --> F["6 · Assess impact at proof-of-concept level"] --> G["7 · Report and hand over for remediation"]
```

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

> [!WARNING]
> Never attempt to capture a real user's response. If your own sequence shows an offset, that alone is sufficient evidence.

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

> [!TIP]
> Use tooling appropriate to raw framing control. Normal browsers and high-level HTTP clients normalise headers and bodies, which destroys the exact byte layouts this class depends on.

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

## Full desync taxonomy

The variant names follow a simple convention: the letters before the dot describe how the first-named side frames the message, and the letters after the dot describe the other side. `CL` means the side relies on `Content-Length`, `TE` means it relies on `Transfer-Encoding: chunked`, and `0` means it effectively reads no body at all. The full class list below is the reference taxonomy for classification in Phase 5.

| Variant | Front-end behaviour | Back-end behaviour | Root cause class |
|---|---|---|---|
| CL.TE | Uses CL, ignores TE | Uses TE, ignores CL | Both headers present; precedence differs |
| TE.CL | Uses TE, ignores CL | Uses CL, ignores TE | Both headers present; precedence differs |
| CL.TE (obfuscated TE) | Ignores malformed TE, falls back to CL | Accepts malformed TE as chunked | TE parsing strictness differs |
| TE.CL (obfuscated TE) | Accepts malformed TE as chunked | Ignores malformed TE, uses CL | TE parsing strictness differs |
| TE.TE | Both nominally use TE | Both nominally use TE | Obfuscation accepted by exactly one side, so the other behaves as CL or 0 |
| CL.CL | Uses first CL value | Uses last CL value (or vice versa) | Duplicate CL handling differs |
| CL.0 | Forwards CL body | Ignores body entirely on the endpoint | Endpoint does not consume the body |
| TE.0 | Forwards chunked body | Ignores body entirely on the endpoint | Endpoint does not consume the body |
| H2.CL | HTTP/2 front-end synthesises CL on downgrade | HTTP/1.1 origin trusts that CL | Length data in H2 headers vs DATA frames diverge |
| H2.TE | HTTP/2 front-end passes a TE header through | HTTP/1.1 origin honours TE | TE is invalid in H2 but reappears after downgrade |
| H2.0 | HTTP/2 front-end forwards a body | Origin endpoint ignores the body | CL.0 condition reached over an H2 entry point |
| Response queue poisoning | Any request-side desync | Responses pair with the wrong requests | Consequence class, not a framing class |
| Client-side desync | Browser is induced to send a crafted request | Server connection handling desyncs | Attacker never touches the target directly |

Taxonomy notes:

- RFC 9112 states that a server receiving both `Content-Length` and `Transfer-Encoding` should treat the message as having an error, or replace the CL with the TE-derived length. Real stacks deviate from this in both directions, which is exactly where CL.TE and TE.CL live.
- TE.TE is listed separately because neither side is "wrong" in isolation: both claim to speak chunked encoding, but an obfuscation makes one of them silently drop to a different interpretation. The observable effect is identical to CL.TE or TE.CL.
- A single target can host several variants at once. Different virtual hosts, paths, or methods may route to different back-end pools with different parsers, so classification is per entry point, not per domain.
- Variants compose. A CL.TE primitive plus a shared cache becomes cache poisoning; the same primitive plus response splitting becomes response queue poisoning. Classify the framing flaw first, then the consequence.

### How the two framing mechanisms actually work

Understanding the byte-level mechanics prevents misclassification:

| Mechanism | How the end of the body is determined | Failure mode |
|---|---|---|
| `Content-Length: N` | Exactly N bytes after the blank line are the body; the next byte starts a new request | If N is wrong, surplus bytes become a new request prefix, or the parser eats into the next request |
| Chunked encoding | Repeated `<hex size>\r\n<data>\r\n` blocks; a `0` size chunk ends the body, followed by optional trailers and a final blank line | If one side does not see the chunk structure, it falls back to CL or to zero length |
| Neither header | Requests such as GET conventionally have no body; the request ends at the blank line | A body that is present anyway is either ignored (the `.0` condition) or misread |

Chunk-size parsing is itself a disagreement surface. Parsers differ on whether they accept leading whitespace before the size, chunk extensions after a semicolon, sizes with leading zeros, and extremely large sizes. Each difference is a candidate trigger when the plain variants fail.

## Transfer-Encoding obfuscation in depth

RFC 9112 defines the TE header strictly, but deployed parsers were written against earlier specifications (RFC 2616, RFC 7230) and against each other's behaviour. The obfuscation families below are the documented, repeatedly observed divergence points in real servers and proxies. Test each family in isolation; combining two obfuscations in one probe destroys attribution.

| # | Obfuscation | Byte-level description | Parser behaviour that creates the gap |
|---|---|---|---|
| 1 | Space before colon | `Transfer-Encoding : chunked` | RFC 9112 forbids whitespace before the colon; lenient parsers still accept the header, strict ones treat the line as an unknown header |
| 2 | Tab before colon | Tab byte in place of the space above | Same divergence, different byte; some parsers handle one and not the other |
| 3 | Leading space in value | Value begins with a space before `chunked` | One side trims optional whitespace, the other compares the raw string and fails to match |
| 4 | Trailing space in value | `chunked` followed by a space | String-equality parsers miss it; tokenising parsers accept it |
| 5 | Tab inside value | Tab used as the separator whitespace | HTTP historically allows horizontal tab as whitespace; not all tokenisers agree |
| 6 | Vertical tab (0x0B) | VT byte inside the value | Some legacy stacks treat VT as whitespace, most modern ones do not |
| 7 | Form feed (0x0C) | FF byte inside the value | Same legacy-whitespace divergence as VT |
| 8 | Underscore in name | `Transfer_Encoding` | Certain application servers and CGI-style environments map underscores and hyphens inconsistently |
| 9 | Missing hyphen | `TransferEncoding` | Name normalisers may still match; strict parsers see an unknown header |
| 10 | Doubled hyphen or extra character | `Transfer--Encoding`, `Transfer-Encodingg` | Typo-tolerant matching in some proxies versus exact matching elsewhere |
| 11 | Case variation in value | `Chunked`, `CHUNKED` | Header names are case-insensitive by spec and values usually are too, but a hand-rolled value comparison can be case-sensitive |
| 12 | Duplicate TE headers | Two TE lines with different values | First-wins, last-wins, join-with-comma, and reject behaviours all exist in the wild |
| 13 | TE repeated in one line | `Transfer-Encoding: chunked, chunked` | List parsing differs from single-token parsing |
| 14 | TE with another coding first | `Transfer-Encoding: identity, chunked` | A parser that checks only the first token misses chunked; one that checks the last token finds it |
| 15 | TE with another coding last | `Transfer-Encoding: chunked, identity` | Per RFC the final coding governs framing; parsers that scan for the word `chunked` anywhere diverge from parsers that check the final token |
| 16 | Chunked not final | `Transfer-Encoding: gzip` combined with a separate chunked line | Ordering rules across multiple header lines are inconsistently implemented |
| 17 | Null byte in header | 0x00 inside the name or value | C-based parsers may truncate at the null, seeing a different header than a parser that rejects or ignores the byte |
| 18 | Line folding (obs-fold) | Header value continued on the next line starting with whitespace | Removed from the spec in RFC 7230 and forbidden in RFC 9112, but legacy parsers still unfold; modern ones reject or treat the continuation as a new line |
| 19 | TE in a second header block position | TE header placed after headers the other side stops scanning at | Header-count or header-size limits cause one side to stop parsing before it sees TE |
| 20 | Chunk extensions | `5; ext=value` style chunk sizes | Extensions are legal; parsers differ on accepting them, and a rejected extension can flip a side out of chunked mode |

Practical rules for obfuscation testing:

- Send one obfuscation per probe, with a matched clean control.
- Record which side rejected, ignored, or accepted — the 400's origin (edge error page versus origin error page) usually tells you which parser objected.
- A front-end that returns 400 for an obfuscation has closed that family at the edge; do not keep pushing variants of it.
- Some obfuscations only matter in one direction. An obfuscation the back-end accepts but the front-end ignores is a CL.TE trigger; the mirror image is a TE.CL trigger. The same byte pattern can therefore be evidence for either variant depending on which side blinked.
- Keep a results matrix (obfuscation × direction × outcome). Patterns in the matrix reveal the parsers' identities faster than individual probes do.

## HTTP/2 downgrade desync in depth

HTTP/2 (RFC 9113) has no chunked transfer encoding. Message length in HTTP/2 comes from the DATA frames themselves, and an optional `content-length` header is supposed to match the actual DATA total. When a front-end terminates HTTP/2 and re-originates the request as HTTP/1.1, it must synthesise HTTP/1.1 framing. Every synthesis decision is a desync opportunity.

### H2.CL

The attacker declares a `content-length` in the HTTP/2 headers that does not match the amount of DATA actually sent.

| Sub-case | Attacker sends | Front-end forwards | Origin behaviour |
|---|---|---|---|
| CL smaller than DATA | CL says 0 or small; DATA carries a full second request | Downgrade writes the declared CL | Origin reads only CL bytes; the surplus DATA content, re-serialised as body bytes, becomes the next request |
| CL larger than DATA | CL exceeds the DATA sent | Downgrade writes the declared CL | Origin waits for bytes that arrive as the next request on the reused connection, absorbing its start as body |

Front-ends are supposed to reject a mismatch between declared CL and DATA length, and many do. The vulnerable ones either trust the header, trust the frames, or check only in one direction.

### H2.TE

`transfer-encoding` is explicitly forbidden in HTTP/2; endpoints must treat its presence as a stream error. Some downgrade paths nevertheless copy the header through into the synthesised HTTP/1.1 request. If the origin then honours `Transfer-Encoding: chunked`, the attacker controls chunk framing that the front-end never saw, because the front-end framed the message purely by DATA frames. The result is a TE.CL-style desync reached over an HTTP/2 entry point.

### Pseudo-header and header injection on downgrade

| Technique | Mechanism | Downgrade effect |
|---|---|---|
| CRLF in a header value | HTTP/2 header values are length-prefixed binary data, so a value can carry CR and LF bytes that are illegal in HTTP/1.1 text | If the downgrade serialises the value verbatim, the CRLF splits headers or injects a whole new request line |
| CRLF in a header name | Same binary tolerance applied to the field name | Can inject header lines or terminate the header block early |
| Pseudo-header abuse | `:method`, `:path`, `:authority` values containing spaces or CRLF | A `:path` containing request-line material can become a second request after serialisation |
| Duplicate pseudo-headers | Repeated `:path` or `:method` fields | Front-end and downgrade layer pick different instances |
| `content-length` duplication | Two CL headers with different values in H2 | The synthesised H1 request may carry both, recreating a CL.CL condition at the origin |
| CONNECT without `:scheme`/`:path` | Extended CONNECT and classic CONNECT have different pseudo-header sets | Downgrade may synthesise an unexpected request line or route |

### HTTP/2-specific testing notes

- Verify ALPN actually negotiates `h2` from your test client; some tooling silently falls back to HTTP/1.1 and invalidates the whole test family.
- Verify the downgrade. If the origin itself speaks HTTP/2, framing is frame-based end to end and H2.CL/H2.TE do not apply; test HTTP/2-native issues (such as CONTINUATION handling) separately.
- HTTP/2 rapid-reset and stream-multiplexing behaviour is a denial-of-service class, not a desync class; do not conflate the two in a report.
- Because HTTP/2 multiplexes many streams over one connection, a downgrade desync can affect the pooled HTTP/1.1 connection behind the front-end rather than the attacker's own stream — severity reasoning must account for that shared pool.

## Request tunnelling versus request smuggling

These two terms are frequently confused in reports. They use similar byte tricks but have different preconditions and different impact, and a report that mixes them up misleads remediation.

| Property | Request smuggling (desync) | Request tunnelling |
|---|---|---|
| Core flaw | Two parsers disagree about one request's boundary | A proxy is induced to forward a request it would normally block or inspect |
| Victim | The next user on the shared back-end connection | No second user required; the attacker talks to the origin through the proxy |
| Needs connection reuse across users | Yes, for the classic impact | No |
| Needs a parser disagreement | Yes, always | Not necessarily; may rely on the front-end normalising or not inspecting a tunnelled request |
| Typical goal | Poison another request, poison a cache, hijack responses | Reach internal or restricted endpoints, bypass front-end routing and ACLs as a direct client |
| Example shape | Smuggled prefix prepended to a victim's request | A request whose body contains a complete second request that the front-end treats as opaque data and the back-end executes for the attacker |
| Detection evidence | Differential or timing effect on a follow-up request | Attacker's own request reaches a back-end-only resource |
| Remediation emphasis | Consistent framing, reject ambiguity, drain bodies | Inspect and validate the full forwarded request, restrict tunnel destinations, authenticate proxy use |

Tunnelling matters to a desync assessment for two reasons. First, some CL.0 conditions are more useful as tunnels than as socket poisoning: the attacker reuses their own connection deliberately rather than waiting for a victim. Second, a finding that only demonstrates tunnelling should not be reported with smuggling impact (victim poisoning, credential capture from other users) — report the impact actually proven.

## Consequences in depth

A desync primitive is rarely the end goal. The consequence classes below are how the primitive converts into impact; assess each one explicitly and label proven versus inferred.

### Web cache poisoning via desync

Mechanics: the attacker smuggles a request for URL A. The next request on that back-end connection is a victim's request for URL B, but because of the poisoned socket the back-end effectively answers the smuggled request, and the cache stores that response under B's key. Every later visitor to B receives the attacker's response until the entry expires.

| Factor | Raises impact | Lowers impact |
|---|---|---|
| Cache key | Key excludes headers the smuggled response depends on | Key includes all varying inputs |
| TTL | Long TTL or heuristic caching | Short TTL, `no-store` on sensitive routes |
| Traffic | Popular victim URL | Obscure URL nobody visits |
| Response type | HTML/JS stored and executed in victim origin context | Non-executable or attachment responses |
| Vary behaviour | Missing or wrong `Vary` | Correct `Vary` partitioning |

The stored response can carry a redirect to an attacker site, a script include, or defaced content. In the worst documented pattern, a poisoned JavaScript file URL turns a transient desync into stored cross-site scripting for every visitor.

### Credential and request capture

Mechanics: the smuggled request targets an endpoint that reflects or stores what follows it — for example a comment form, a feedback handler, a search logger, or an endpoint that redirects with the following bytes in a parameter. The victim's real request, including its `Cookie` and `Authorization` headers, is appended as the body or suffix of the attacker's request and lands somewhere the attacker can later read.

| Requirement | Why |
|---|---|
| A capture endpoint the attacker can read back | Without read-back, captured data is lost |
| Victim traffic on the same back-end pool | Capture is probabilistic; volume decides yield |
| Endpoint stores or reflects full request data | Partial reflection may truncate the headers of interest |

This is a real-user impact. In an authorized assessment, demonstrate the mechanism only with your own second session as the "victim" — never harvest a genuine user's credentials, and treat any accidentally captured third-party data as an incident to report and delete under the client's direction.

### Response queue poisoning

When the desync shifts the request stream, the response stream shifts with it: the front-end pairs response N with request N, but the back-end produced response N for a different request. Consequences include a victim receiving a response containing another user's data, or an attacker deliberately queuing a request whose (sensitive) response is delivered to a request the attacker controls. The second pattern — sometimes called response queue hijacking — is how desync can expose data without any cache being involved.

### Access-control and WAF bypass

Front-end enforcement assumes one request in produces one request inspected. A smuggled second request is never inspected by the edge at all, so path ACLs, geo rules, bot checks, authentication injected at the edge, and per-request rate limits all silently fail to apply to it. The bypass is total for that request, not a filter evasion — there is nothing to evade, because the request was never seen.

### Denial of service

A desynced connection typically starts returning errors or mismatched responses until it is recycled, and an attacker can desync pooled connections repeatedly. Even where no data impact is proven, reliable desync of a small origin pool is an availability finding. Report it as such rather than inflating it into an unproven data-theft claim.

## Detection methodology in depth

### Building timing probes

A timing probe exploits the back-end's wait state. The construction logic, for the CL.TE direction:

1. The front-end is given a `Content-Length` that covers the whole byte stream, so it forwards everything promptly and waits for a response.
2. The body is written as the start of a chunked stream whose chunks never terminate — for example a chunk-size line announcing data, followed by less data than the chunk requires, and no terminating zero chunk.
3. If the back-end honours TE, it sits waiting for the rest of the chunk until its read timeout fires; the response (often a timeout error or a delayed 400) arrives measurably late.
4. If the back-end honours CL instead, it consumes exactly CL bytes as a complete body and answers immediately.

The TE.CL probe mirrors this: the front-end is satisfied by a complete chunked stream, while the declared CL tells a CL-honouring back-end to expect far more body than the chunked stream contains, so the back-end waits.

| Design decision | Guidance |
|---|---|
| Probe body size | Keep it small; the delay comes from the wait state, not from volume |
| Timeout expectation | Know each layer's typical timeout from the baseline phase; the signal is a delay near the back-end timeout, not an arbitrary slowness |
| Repetitions | Minimum of several probe/control pairs; desync timing is usually bimodal (fast versus full-timeout), which makes the pattern obvious once repeated |
| Connection handling | Use a fresh connection per probe where possible; a probe that desyncs leaves the connection in an unknown state |
| Safety | Timing probes are designed to be non-poisoning: the incomplete body is consumed or the connection is dropped when the timeout fires. Verify this assumption on your own follow-up request before scaling up repetitions |

### Differential (confirmation) probes

The classic confirmation smuggles a prefix that changes how your own follow-up request is handled. Reliable oracle designs:

| Oracle design | Smuggled prefix effect | Clean follow-up | Poisoned follow-up |
|---|---|---|---|
| Method corruption | Prefix turns the follow-up's start into an unknown method | 200 | 405 or 400 from the origin |
| Path prefix | Follow-up path is prepended with a known-nonexistent segment | 200 | 404 whose error page matches the origin, not the edge |
| Redirect capture | Smuggled request is a complete request for a redirecting endpoint | Normal page | Follow-up returns the smuggled request's 302 and `Location` |
| Header echo | Smuggled bytes add a distinctive header to the follow-up | Header absent | Header value reflected in the response |
| Store-and-reflect | Smuggled request writes a marker into a page the follow-up reads | Marker absent | Marker present (proves cross-request influence on your own data only) |

Confirmation discipline:

- Always run the three-sequence pattern: normal-then-follow-up (baseline), attack-then-follow-up (test), normal-then-follow-up again (recovery check). The anomaly must appear only in the middle sequence.
- If the recovery check also shows the anomaly, the connection pool is still poisoned or the effect is not desync at all — stop and reassess before sending more probes.
- Use unique markers per run so cached or logged responses from earlier runs cannot masquerade as fresh evidence.

### Error-based and status-based signals

Not every stack reveals desync through timing. Secondary signals worth logging during detection:

| Signal | Possible meaning |
|---|---|
| Intermittent 400s in normal browsing of the target | Other traffic (or earlier probes) is already desyncing connections |
| 400 error page style differs between identical malformed requests | Two different parsers are rejecting on different requests — the chain is heterogeneous |
| Occasional responses that clearly belong to a different URL | Response queue offset occurring naturally |
| `Connection: close` appearing inconsistently | One layer gives up on framing it cannot reconcile |
| Behaviour changes when HTTP/2 is disabled in the client | The flaw lives in the downgrade path |

### Tool-assisted detection

Dedicated desync tooling (for example Burp Suite's built-in desync checks in its scanner, and the HTTP Request Smuggler extension) automates probe generation across the obfuscation families and both directions, and is the practical way to cover the full matrix. Rules for tool-assisted work:

- Run automated detection only after the manual baseline exists; otherwise you cannot interpret its timings.
- Treat a tool's "probable" verdict as a lead, not a finding — confirm manually with the differential pattern before reporting.
- Log the tool's exact probe bytes; a finding that cannot be reproduced by hand cannot be retested after a fix.
- Watch the tool's request rate against the agreed limits; automated matrices are the easiest way to accidentally exceed them.

## Per-architecture risk notes

Desync risk is a property of the chain, not of any single product. The notes below summarise where each common architecture concentrates risk; they are assessment heuristics, not claims that a named product is vulnerable — parser behaviour changes between versions and configurations, and only probing settles the question.

| Architecture | Where the disagreement usually lives | Assessment focus |
|---|---|---|
| CDN in front of a separate origin | Edge terminates client HTTP/2 and TLS, re-originates HTTP/1.1 over a shared pool to the origin | Downgrade variants (H2.CL, H2.TE), pool sharing across many customers' traffic patterns, cache interaction |
| Cloud load balancer in front of app servers | LB parses for routing, then forwards to heterogeneous app servers behind one listener | TE obfuscation divergence between the LB parser and each app framework's parser; per-target-group differences |
| Reverse proxy (nginx, Apache httpd, HAProxy style) in front of an app server | Proxy and application runtime are different codebases with different header tolerance | Duplicate-header handling, whitespace-before-colon, chunk extension acceptance, CL.0 on proxied static or redirect locations |
| Apache httpd in front of Tomcat-style back-ends (AJP or HTTP) | Two mature parsers with long, different histories of edge-case handling | Header normalisation differences, obs-fold and control-byte handling |
| API gateway in front of microservices | Gateway rewrites and re-emits requests; each service framework parses again | Whether the gateway validates framing or trusts it; services that ignore bodies on GET-like routes (CL.0 hunting ground) |
| WAF in front of an origin it does not proxy for framing | WAF inspects but the origin connection is managed by another layer | WAF sees one request stream, origin sees another; inspection bypass rather than pool poisoning may be the primary impact |
| Service mesh / sidecar proxies | Every hop re-parses; configuration is generated and changes frequently | Config drift between sidecar versions, downgrade between mesh-internal protocol and edge protocol |
| Serverless / platform routers | Opaque managed front-end with a function runtime behind it | Limited probe surface; rely on timing and vendor documentation, and report the managed layer as a scope dependency |
| Single-server stack (no intermediary) | No second parser, no shared pool | Classic smuggling does not apply; redirect effort to other classes |

Cross-cutting architecture factors:

- **Pool size and sharing.** A small, busy origin pool means a poisoned connection is reused by another user quickly (high impact, and high chance your own probes affect others — extra care). A large pool dilutes both impact and detectability.
- **Keep-alive timeouts.** Long idle timeouts keep poisoned connections alive longer; short timeouts and aggressive recycling shrink the exploitation window.
- **Health checks.** Load-balancer health checks share the pool on some configurations and can themselves become the "next request" that a smuggled prefix corrupts — a useful, low-risk oracle when the health-check response is observable.
- **Retries.** A front-end that automatically retries failed requests can mask desync symptoms or, conversely, amplify them by replaying requests onto a poisoned connection.

## Client-side desync

Client-side desync (also called browser-powered desync) moves the vulnerable connection from a server-side pool to the victim's own browser connection. The attacker cannot open a raw socket to the target from the victim's browser — browsers forbid the byte-level control smuggling normally needs — but the attacker may not need to: if the attacker can make the victim's browser issue a crafted request to the target (for example by exploiting how a particular browser and server pair handle a request with a body on a redirect, or a pause in a streamed body), the leftover bytes sit on the browser's reused connection to the target, and the browser's next request to that target — made by a legitimate page — gets poisoned.

Key distinctions from server-side desync:

| Aspect | Server-side desync | Client-side desync |
|---|---|---|
| Poisoned connection belongs to | The front-end's pool to the origin | The victim's browser |
| Attacker delivers the trigger via | Their own raw requests | A page the victim visits |
| Victims affected | Whoever is next on the pool | The specific visiting user |
| Requires | Parser disagreement in the chain | A browser/server interaction quirk plus a server that leaves bytes unread |
| Typical impact | Cache poisoning, mass credential capture | Targeted session hijack, poisoning of the victim's next request |

Assessment posture: client-side desync depends on specific browser behaviour that changes between releases, so treat it as a specialist follow-on investigation when a server shows body-handling quirks (especially CL.0-style ignored bodies) but no pool-level desync can be confirmed. Proof requires a controlled browser and your own test accounts on both sides; never deploy a live browser-delivered proof against real visitors.

## Worked walkthroughs

The walkthroughs below use placeholder hosts and harmless oracles. Byte layouts are described structurally; reproduce them with raw tooling, not a browser.

### Walkthrough 1 — Confirming a suspected CL.TE

Preconditions: Phase 1 mapped a CDN in front of a separate origin; Phase 2 baseline shows ordinary POSTs answer in roughly 40–80 ms and the origin's read timeout appears to be about 10 seconds.

1. Send the CL.TE timing probe: a POST whose `Content-Length` covers the full stream, with a body that begins a chunked transfer — a chunk-size line, a short partial chunk — and never sends the terminating zero chunk.
2. Observe: the response arrives after roughly 10 seconds with an origin-style timeout error. The matched control (same request with a correctly terminated chunked body) answers in 60 ms.
3. Repeat the probe/control pair four more times, interleaved. Result: 5/5 probes slow, 5/5 controls fast. Timing signal established.
4. Switch to differential confirmation. Send an attack request whose surplus bytes form the start of a request with a deliberately invalid method, then immediately send your own normal GET.
5. Observe: the follow-up GET returns an origin 400/405 page instead of its baseline 200. Run normal-then-GET and the follow-up returns 200. Run attack-then-GET again and the 400 returns.
6. Conclude: confirmed CL.TE socket poisoning, self-directed only. Classify, record the minimal bytes, and stop active confirmation — impact reasoning (shared pool confirmed in Phase 1) goes in the report as inference.

### Walkthrough 2 — TE.CL behind a TE obfuscation

Preconditions: plain TE.CL timing probes were fast, suggesting the front-end and back-end agree on the plain headers. The chain map shows the edge is a different vendor from the origin framework.

1. Build the obfuscation matrix: for each family in the obfuscation table, send a TE.CL timing probe using that obfuscation, plus a control.
2. Most rows are fast. One row — the value carrying a leading tab before `chunked` — times out on 4/4 repetitions while its control stays fast.
3. Deduce the parsers: the front-end's tokeniser accepts the tabbed value as chunked; the back-end's value comparison does not, so the back-end falls back to `Content-Length` and waits for body bytes the chunk stream never supplies in CL terms.
4. Confirm differentially with a harmless smuggled path prefix and your own follow-up request, using the same tabbed TE form.
5. Report as TE.CL with the specific obfuscation named; remediation must call out strict value parsing at the back-end, not generic "fix smuggling" advice.

### Walkthrough 3 — H2.TE through a downgrading edge

Preconditions: the site negotiates HTTP/2; response headers and error styles indicate an HTTP/1.1-only origin.

1. Verify downgrade first: send a benign HTTP/2 request containing a header the origin echoes, and confirm the origin's behaviour matches HTTP/1.1 handling.
2. Send an HTTP/2 request that includes a `transfer-encoding: chunked` header (a spec violation the edge should reject) with DATA frames whose content is a chunked stream encoding a harmless marker request followed by padding.
3. If the edge passes the TE header through on downgrade and the origin honours it, the origin parses the chunk stream, executes the marker request as a separate request, and the response pattern shifts — observable with your own follow-up stream or a marker stored on your own test resource.
4. Control: the identical request without the TE header produces a single normal response.
5. Report as H2.TE, noting the dual fault: the edge failed to reject a forbidden HTTP/2 header, and the downgrade path forwarded it.

### Walkthrough 4 — CL.0 on a redirect endpoint

Preconditions: a legacy endpoint is known to answer POSTs with a 302 redirect to a landing page.

1. Baseline: POST with a small body to the endpoint returns 302 quickly; a following GET on a fresh workflow returns 200.
2. Test: POST to the endpoint with a body that is itself a complete, harmless GET request for a marker URL you control, with `Content-Length` set to cover the body.
3. If the origin's redirect handler never reads the body and the front-end returns the connection to the pool, your next ordinary request may instead return the marker URL's response — the stored body was parsed as a request.
4. Confirm with the three-sequence pattern (baseline, test, recovery) and unique markers per run.
5. Report as CL.0 scoped to that endpoint; note that the fix is endpoint-specific (drain or close) even if the wider stack is sound.

## Defence and mitigation in depth

The Defence notes section lists the headline controls. This section expands them into an implementable programme, ordered by how completely each measure removes the class.

### Eliminate ambiguity at the edge

| Measure | Implementation detail |
|---|---|
| Reject dual framing | Any request carrying both CL and TE is rejected with 400 and the connection is closed, per the spirit of RFC 9112 — never "prefer one and continue" |
| Reject malformed TE | TE values other than a well-formed token list ending in `chunked` (where chunked is expected) are rejected; no trimming, unfolding, or guessing |
| Reject duplicate CL | Multiple CL headers, or a CL with a comma-joined value, are rejected unless every value is byte-identical — and safest is to reject outright |
| Reject whitespace anomalies | Space or tab before a header colon, control bytes in header lines, and obs-fold continuations are all hard rejects |
| Validate on downgrade | The synthesised HTTP/1.1 request from HTTP/2 is validated with the same rules as an external HTTP/1.1 request; TE headers arriving over HTTP/2 are stripped or rejected, and CL is regenerated from the actual DATA length or the stream is rejected on mismatch |

### Make every hop parse identically

- Prefer a single vendor/parser family across edge and origin where the architecture allows it; where it does not, place a normalising layer at the front-end that fully parses the request and re-emits it in exactly one canonical framing before forwarding.
- Keep parser-bearing components patched together; a desync is often a fixed bug on one side and an unpatched instance on the other.
- Pin and review configuration: many proxies have compatibility toggles that relax header parsing for legacy clients. Each such toggle re-opens obfuscation families and must be treated as a security decision.

### Contain the blast radius

| Measure | Effect |
|---|---|
| Close connections on any framing error | A poisoned or suspect connection never returns to the pool |
| Do not reuse connections after timeouts or partial bodies | Removes the main vehicle for socket poisoning |
| Drain or close on body-ignoring endpoints | Removes CL.0 conditions route by route |
| Avoid sharing origin pools across trust boundaries | Limits cross-tenant impact where one edge serves many sites |
| Cache hardening | `no-store` for authenticated responses, correct `Vary`, and cache keys that include inputs the response depends on reduce desync-to-poisoning conversion |
| Disable HTTP/1.1 where feasible | HTTP/2 or HTTP/3 end to end removes CL/TE framing entirely; where the origin cannot, isolate the downgrade behind the strict validation above |

### Detect and regress

- Log and alert on framing anomalies: rejected dual-framing requests, TE parse failures, and 400 spikes per connection. A sudden rise is either an attack or a mis-deployed parser change — both need attention.
- Add desync probes (timing and differential, against a staging clone) to the regression suite that runs on every proxy, CDN configuration, or origin upgrade.
- After any fix, retest with the exact byte sequences from the original finding plus the full obfuscation matrix, because a fix that special-cases the reported bytes while leaving the parser divergence in place will fail the neighbouring rows of the matrix.

### Severity and remediation priority guidance

| Situation | Suggested priority |
|---|---|
| Confirmed desync + shared cache + public high-traffic URLs | Critical path: fix or mitigate before other work |
| Confirmed desync + shared pool, no cache | High: credential-capture and bypass potential |
| Confirmed desync, tunnelling only (no cross-user effect proven) | Medium-high: real flaw, bounded proven impact |
| Timing-only probable desync, unconfirmable within scope | Medium: schedule a controlled confirmation window |
| Obfuscation accepted but no desync achieved | Low/informational: parser hardening recommendation |

## Sources & references — research landmarks

The technique class has a documented public history. Knowing it helps an assessor judge which variants a given stack generation is likely to exhibit and defend a finding's plausibility in review.

| Year | Landmark | Why it matters to this skill |
|---|---|---|
| 2005 | HTTP request smuggling first publicly documented (Watchfire whitepaper, Klein, Linhart, Heled, Orrin) | The original CL/TE disagreement class against the proxy and server combinations of the era |
| 2016–2019 | Regilero and others revive interest with modern proxy/server pairings | Showed the class had survived in contemporary stacks, not just legacy ones |
| 2019 | James Kettle, "HTTP Desync Attacks: Request Smuggling Reborn" (PortSwigger Research) | Systematised CL.TE/TE.CL detection, TE obfuscation hunting, and large-scale real-world confirmation; the modern taxonomy in this skill descends from it |
| 2020 | Follow-on desync research into response queue poisoning and cache poisoning at scale | Established consequence classes as first-class assessment targets |
| 2021 | Kettle, "HTTP/2: The Sequel is Always Worse" | Documented downgrade desync: H2.CL, H2.TE, pseudo-header and CRLF injection through translation layers |
| 2022 | Kettle, "Browser-Powered Desync Attacks" | Introduced client-side desync, moving the poisoned connection into the victim's browser |
| 2022 | RFC 9112 (HTTP/1.1) and RFC 9113 (HTTP/2) published | Current normative references: RFC 9112 tightens framing rules and error handling; RFC 9113 forbids TE in HTTP/2 |

Primary references for further study:

| Source | Use it for |
|---|---|
| RFC 9112, especially the message framing and robustness sections | What conforming HTTP/1.1 parsers must accept, reject, and do on error |
| RFC 9113, field validity and the HTTP/1.1 translation guidance | HTTP/2 field rules and what a downgrade must not emit |
| RFC 9110 (HTTP Semantics) | Header field definitions, `Content-Length` semantics |
| PortSwigger Research desync publications and Web Security Academy request-smuggling labs | Worked examples, probe shapes, and safe lab practice |
| Vendor release notes for the specific edge and origin in scope | Parser behaviour changes between versions; a variant may exist only in a version window |

- Verified entry points: RFC 9112: HTTP/1.1 https://www.rfc-editor.org/info/rfc9112/ · RFC 9110:
  HTTP Semantics https://www.rfc-editor.org/info/rfc9110/ · RFC 9113: HTTP/2
  https://www.rfc-editor.org/info/rfc9113/ · RFC 9114: HTTP/3
  https://www.rfc-editor.org/info/rfc9114/ · CWE-444: Inconsistent Interpretation of HTTP Requests
  https://cwe.mitre.org/data/definitions/444.html · OWASP HTTP Request Smuggling Prevention Cheat
  Sheet
  https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Request_Smuggling_Prevention_Cheat_Sheet.html
  · PortSwigger Web Security Academy, Exploiting HTTP request smuggling vulnerabilities
  https://portswigger.net/web-security/request-smuggling/exploiting · PortSwigger Research, HTTP
  Desync Attacks: Request Smuggling Reborn
  https://portswigger.net/research/http-desync-attacks-request-smuggling-reborn · PortSwigger
  Research, HTTP/2: The Sequel is Always Worse https://portswigger.net/research/http2 · PortSwigger
  Research, Browser-Powered Desync Attacks
  https://portswigger.net/research/browser-powered-desync-attacks

## Expect, interim responses, and bodies that arrive after rejection

`Expect: 100-continue` splits a request into two acts: the client sends the
header section and waits, and only sends the body after a `100 Continue`
interim response — or after its own wait timer expires, which real clients
do, so a server cannot assume a withheld body stays withheld. RFC 9110
defines `100-continue` as the only expectation value; a server that cannot
meet an expectation answers `417 Expectation Failed`, and a server that
rejects the headers (authentication, size, media type) answers with that
final error instead of `100`. The desync-relevant question is what each layer
does with a body that arrives *after* a final response has already been sent
for its headers. RFC 9112 is explicit about the obligation: a server must
read the entire request body or close the connection after sending its
response, because otherwise the remaining bytes on a persistent connection
would be misinterpreted as the next request. Every layer in the chain owes
that duty independently, and a layer that forwards the headers, receives the
origin's rejection, returns it to the client, and then keeps the pooled
origin connection open while the client's body is still in flight has built a
CL.0-shaped desync out of entirely well-formed requests.

| Geometry | What disagrees | Observable signal | Test discipline |
|---|---|---|---|
| Front-end answers `100` itself, origin would have rejected | Client sends the body to a front-end that already knows the origin will not read it | Body bytes surface as a spurious request at the origin, or the pooled connection errors on the next legitimate request | Self-directed follow-up only; the body content is a harmless marker request line, never a real action |
| Origin rejects after headers, front-end keeps the pooled connection | Origin closes or drains; front-end assumes reuse is safe | Next request on the pool receives a `400` it did not earn, or a response offset by one | Three-sequence pattern: baseline, rejection-with-late-body, baseline again; anomaly only in the middle |
| Client timer expires and body is sent anyway | Server expected no body after its final response; client was entitled to send it | Same signals as above, triggered without any malformed bytes | Vary the delay before sending the body; the race window is the finding's precondition and must be measured, not assumed |
| Unknown expectation value | One layer returns `417`, another ignores the header and processes the request | Request succeeds through one path and is refused through another | Compare edge and origin error-page styles to attribute which layer answered |
| `Expect` on a request with no body semantics (for example `GET`) | Layers differ on whether a body may follow at all | A body sent after `100` is read as a new request by one side | Keep the trailing bytes a marker; classify with the CL.0 family if the body is simply ignored |

Interim responses more generally are a pairing hazard. A `1xx` response
(except `101 Switching Protocols`, which is final for the upgraded protocol)
is not the answer to a request; the client must keep waiting for the final
response, and a front-end must not pair an interim response with the next
request in a pipeline. A layer that treats `100` or `103 Early Hints` as
final shifts every subsequent response on that connection by one position —
response queue poisoning produced by status-code handling rather than by
body framing. When a differential shows responses offset by one but request
framing probes are all clean, test whether an interim response was present in
the exchange before concluding the flaw is in CL/TE handling.

## No-body responses: HEAD, 1xx, 204, 304, CONNECT, and Upgrade

Response framing has its own rule that overrides header values: a response
to `HEAD`, and any response with a `1xx`, `204`, or `304` status, ends at
the blank line after the header section regardless of what its
`Content-Length` says (RFC 9112 §6.3; RFC 9110 §6.4 states the same content
rule). `Content-Length` on a `HEAD` or `304` response is metadata — the
length the corresponding `GET`/`200` would have carried — not a byte count
to read. RFC 9110 further forbids sending `Content-Length` at all in `1xx`
and `204` responses and in a `2xx` response to `CONNECT`, where the
connection becomes a tunnel and any counted body would be tunnel bytes
misread as HTTP. Each of these is a place where two parsers can disagree
about where a response ends, which desyncs the *response* stream even when
request framing is perfect.

| Case | Conformant behaviour | Divergence that desyncs | Where it bites |
|---|---|---|---|
| `HEAD` response with `Content-Length: N` | Read zero body bytes; `N` describes the hypothetical `GET` | A layer reads `N` bytes, consuming the start of the next response | Health checks and cache revalidation issue `HEAD` constantly, so the poisoned pairing is exercised by infrastructure, not only by attackers |
| `204` with a body or a non-zero `Content-Length` | Response ends at the blank line; the header must not be sent | Origin emits body bytes a conformant front-end treats as the next response's start | APIs that return `204` from handlers that also wrote a body — a framework bug class, found by raw-socket inspection of the origin response |
| `304` with `Content-Length` | Length describes the stored `200`; no bytes follow | A cache or client that reads the declared length desyncs its connection | Conditional requests are high-volume; one bad pairing corrupts a pooled connection for subsequent users |
| `1xx` treated as final | Client keeps waiting for the final response | Response pairing shifts by one for the rest of the connection | `103 Early Hints` in front of a layer written before it existed |
| `2xx` to `CONNECT` with framing headers | Tunnel begins immediately after the blank line | Bytes counted as a body are actually the first tunnel bytes, or vice versa | Proxy chains where one hop tunnels and another inspects |
| `101` Upgrade (for example WebSocket) | HTTP framing ends; the upgraded protocol owns the byte stream | A layer keeps applying HTTP body rules, or forwards bytes that arrived with the handshake as if they were a body | Handshake requests carrying a body, or pipelined bytes after the upgrade request, are the probe shape; keep them markers |

Assessment notes: these cases are primarily *response*-side, so the oracle is
your own next response on the same connection arriving shifted, truncated, or
headed by bytes from the previous exchange. They are also the cases most
likely to be triggered accidentally by legitimate infrastructure (health
checkers, revalidation, early hints), so when a target shows intermittent
mismatched responses in normal use, check the no-body cases before assuming
an attacker-shaped CL/TE flaw. Remediation is the same discipline as the
request side: emit no framing headers that contradict the status, never emit
a body the status forbids, and close — never reuse — a connection whose
response boundary was ambiguous.

## Detection and telemetry for desync

Desync is unusually detectable after the fact, because a poisoned connection
produces evidence in two places at once: the request stream and the response
pairing. The minimum useful telemetry is per-hop, since a single layer's logs
describe a self-consistent fiction.

| Signal | Where it is visible | Why it matters | Tuning note |
|---|---|---|---|
| Requests carrying both `Content-Length` and `Transfer-Encoding` | Edge request log, if raw headers are preserved | The CL.TE/TE.CL precondition arriving at the door | Legitimate clients essentially never send both; alert rather than count |
| `Transfer-Encoding` values that are not exactly `chunked` (whitespace, casing, codings, duplicates) | Edge header logging with values intact | Obfuscation probing, or a client library generating non-conformant framing | Baseline first: some legacy clients are merely sloppy, and the fix differs |
| Duplicate `Content-Length` with differing values | Edge and origin logs | CL.CL precondition | Identical duplicates are a client bug; differing values are a probe |
| Framing `400`s at the origin that the edge did not predict | Origin error log joined to edge log by connection or request ID | The origin's parser rejected what the edge forwarded — the disagreement, observed directly | Requires the join key; without it this signal is invisible |
| Response status/length pairing anomalies on pooled connections (a request answered with the previous request's redirect or error style) | Front-end access log with upstream connection ID | Response queue offset in production, whether from attack or from a no-body framing bug | Log the upstream connection ID or this cannot be reconstructed |
| Body bytes remaining after a final response to `Expect: 100-continue` rejections | Front-end and origin connection handling logs | The late-body desync geometry, exercised by real clients on timers | Correlate with `417`/rejection responses on the same connection |
| Sudden `400` clusters from one pooled connection followed by recovery on recycle | Front-end pool metrics | A desynced connection serving errors until it is dropped | Distinguish from origin deploys, which produce the same shape once |

Two architectural requirements underpin all of it. First, **preserve raw
framing headers in logs**: a logging pipeline that normalises
`Transfer-Encoding: chunked ` (trailing space) to `chunked`, or collapses
duplicate `Content-Length` lines into one value, destroys exactly the bytes
that distinguish a probe from a request. Second, **log a connection
identifier for the upstream hop** alongside the client-facing request ID, so
an assessor or incident responder can reconstruct which requests shared a
pooled connection and in what order. With those two in place, the detections
above are simple queries; without them, desync investigation is archaeology.
During an assessment, ask whether your own probes are visible in this
telemetry and correctly attributed — the same test as the WebSocket skill's
handshake-log check, and for the same reason: monitoring that cannot see the
assessor cannot see the attacker.

## Probe recording template

Record every probe, including negatives, in a table like this. A complete probe log is what makes a finding reproducible, a negative result defensible, and a retest mechanical.

| Field | Content |
|---|---|
| Probe ID | Sequential ID referenced from the report |
| Date / time / timezone | When the probe was sent |
| Target | Hostname, port, entry protocol (H1 or H2), path, method |
| Hypothesis | The variant and obfuscation under test |
| Request bytes | Pointer to the preserved raw request |
| Control pairing | Probe ID of the matched control |
| Result | Status, length, timing, and error-page origin for probe and control |
| Repetitions | Count of probe/control pairs and how many matched the hypothesis |
| Follow-up effect | Differential result, if a confirmation step was run |
| Verdict | Confirmed, probable (timing only), negative, or inconclusive — with the reason |
| Safety note | Any sign of pool or cache impact on others, and the action taken |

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

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-request-smuggling - desync proof, not just detection.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_request_smuggling.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py request-smuggling --help
```

Sinopsis: `usage: offensive_request_smuggling [-h] [--timeout TIMEOUT] [--raw] [--evidence EVIDENCE] url`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py request-smuggling 'https://target.tld/item?id=1'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py request-smuggling --evidence ./evidence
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
| `--raw` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
