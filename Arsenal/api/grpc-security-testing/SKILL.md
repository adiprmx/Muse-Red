---
name: grpc-security-testing
description: Test live gRPC services for reflection abuse, broken authentication and authorization, input and streaming abuse, and transport weaknesses in authorized assessments. Use when a running gRPC endpoint, its reflection service, or its protobuf methods are in scope for security testing.
---
# gRPC Security Testing

Test the service that is actually running — not the `.proto` file on disk.

A gRPC service looks quiet from the outside: no routes to crawl, no
pages to inspect. Underneath it is still an API — methods that take
input, check identity, enforce (or fail to enforce) authorization,
and return data that may belong to someone else. The difference is
the wire: binary Protocol Buffers messages over HTTP/2, identity in
metadata, and four streaming shapes, each with its own abuse case.

This skill tests a live gRPC service as a live API surface: recover
the method inventory from server reflection, test authentication in
metadata and TLS client certificates, translate object- and
function-level authorization failures into RPC method terms, and
probe the input, streaming, and resource behaviours that exist
because gRPC is framed, streamed, and binary. Every technique runs
against a running server, with controlled test accounts and test
data, under explicit authorization. Offline dissection of
descriptors or binaries belongs to the protocol reverse-engineering
skill; this skill starts with a reachable endpoint and permission
to call it.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Skill | gRPC Security Testing |
| Slug | grpc-security-testing |
| Level | Operator |
| Surface | Live gRPC services over HTTP/2 (h2 / h2c) |
| Primary transport | HTTP/2 with Protocol Buffers (proto3) serialization |
| Primary tools | grpcurl (fullstorydev/grpcurl); ghz (bojand/ghz) for load shape |
| Framework anchors | OWASP API Security Top 10 (2023), CWE-306, CWE-862, CWE-863 |
| Schema recovery | Server reflection first; descriptor / `.proto` recovery as fallback |

gRPC is a remote procedure call framework. A client calls a method
on a server as if it were local; the framework handles transport,
serialization, deadlines, cancellation, and status reporting. Three
layers matter to a tester:

- **Transport — HTTP/2.** Each call is an HTTP/2 stream: headers
  carry metadata, DATA frames carry length-prefixed protobuf
  messages, trailers carry the final status. Cleartext HTTP/2
  without TLS is h2c; gRPC normally expects TLS (ALPN `h2`).
- **Serialization — Protocol Buffers.** Messages are defined in
  `.proto` files and encoded by field number, not field name. The
  format is compact and typed, but neither encrypted nor
  self-describing: without the schema, a payload is opaque bytes.
- **Application — services and methods.** A fully qualified method
  name takes the form `package.Service/Method`, for example
  `shop.v1.Orders/GetOrder`.

Four call shapes exist, and each changes the test plan:

| Shape | Request | Response | Typical abuse angle |
|---|---|---|---|
| Unary | One message | One message | Classic request/response authz and input tests |
| Server streaming | One message | Stream of messages | Amplification, unbounded result sets, slow reads |
| Client streaming | Stream of messages | One message | Unbounded uploads, resource exhaustion, late validation |
| Bidirectional streaming | Stream of messages | Stream of messages | Stream holding, interleaved authz, state confusion |

Two cross-cutting concepts appear in almost every finding:

- **Metadata** is per-call key-value data, analogous to HTTP
  headers. Keys are ASCII, conventionally lowercase; values are
  strings, or bytes for keys ending in `-bin`. Tokens normally
  travel here (`authorization: Bearer <token>`); metadata is the
  first place to look for identity.
- **Deadlines and status.** A call may carry a deadline; expiry
  ends it with `DEADLINE_EXCEEDED`. Every call ends with a
  standardized status code (see Techniques) and a free-text status
  message — a frequent source of leakage.

Core principles: recover the real method inventory first; test
only with accounts and objects you own; change one variable per
call (identity, object, tenant, or payload); an `OK` status alone
proves nothing — read the returned messages; treat reflection as
both a tool and a finding; keep resource tests measured and
bounded; record the expected result before each call.

## When to use

Use this skill when:

- An assessment scope names a gRPC endpoint, port, or service.
- A client application is observed speaking gRPC to a backend.
- Server reflection is enabled and a schema can be recovered live.
- Internal microservice methods may be reachable from a less
  trusted position, or a protobuf API has no REST gateway.
- Prior findings mention unauthenticated internal services,
  plaintext channels, or missing per-method authorization.
- A gRPC-Web gateway exposes the same methods to browsers and
  parity between gateway and backend matters.

Do not use this skill as the primary method when:

- The task is offline dissection of protobuf payloads, descriptors,
  or binaries with no live server — use the protocol
  reverse-engineering skill instead.
- The surface is REST or GraphQL — use the API skills for those.
- No authorization to call the service exists. Reflection counts
  as calling the service; do not probe first and ask later.
- The only goal is load testing at scale; the load-shape checks
  here are small, bounded security probes.
- The service is a third party's system named only as a dependency.
  Scope must name the endpoint explicitly.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Authorized use only. No exceptions, no implied permission. Before the first call, write down:

- Client or program name and the authorizing document or ticket.
- In-scope endpoints: host, port, TLS or plaintext.
- In-scope services and methods, or a statement that the full
  reflected inventory is in scope.
- Every test account and credential: identity, role, tenant, and
  the objects each account owns.
- mTLS status, and which test client certificates were issued,
  with subjects and expiry.
- Whether reflection may be queried and schemas retained.
- Data rules: test objects only, masking, retention, deletion.
- Resource-test bounds: messages per stream, message size,
  concurrent streams, testing windows, and stream-hold duration.
- Stop procedure and emergency contact if the service degrades.
- Explicit exclusions: production-only, billing, or destructive
  methods, and out-of-scope services sharing the same port.

Authorization rules:

1. Never call a method against a real user's objects or data.
2. Use paired test accounts so owner and peer are both yours.
3. Reflection queries are in-scope calls, not free recon.
4. Resource and streaming tests stay inside the written bounds;
   if a small probe proves the missing limit, stop there.
5. A credential found in a client or public code is reported, not
   used beyond the single agreed proof call, if any.
6. Test client certificates are used only from the agreed test
   position and handed back or destroyed afterwards.
7. Destructive methods run only on test objects in test tenants.
8. If a call unexpectedly returns real data, stop, mask it, and
   report it through the agreed channel.
9. Log every method called, the identity used, and the payload
   class (normal, boundary, oversized) for the final report.

Account plan template:

| Account | Role | Tenant | Credential type | Owns objects |
|---|---|---|---|---|
| A | Standard user | Tenant 1 | Bearer token in metadata | Test objects A1, A2 |
| B | Standard user | Tenant 1 | Bearer token in metadata | Test objects B1, B2 |
| C | Standard user | Tenant 2 | Bearer token in metadata | Test objects C1 |
| D | Admin or operator | Tenant 1 | Bearer token or client cert | None needed |
| None | Anonymous | None | No metadata, no cert | None |
| Cert-only | Service identity | Tenant 1 | Client certificate only | Service objects |

## Workflow

```mermaid
flowchart LR
    A["1 · Scope, accounts, and safety bounds"] --> B["2 · Transport and channel baseline"] --> C["3 · Attack-surface enumeration"] --> D["4 · Authentication testing"] --> E["5 · Authorization testing per method"] --> F["6 · Input, streaming, and resource testing"] --> G["7 · Error, leakage, and confirmation"]
```

### Phase 1 — Scope, accounts, and safety bounds

1. Complete the scope record and account plan above; confirm
   transport (TLS or plaintext, port, server name).
2. Confirm the resource-test bounds and the testing window.
3. Verify each test credential works on a harmless method.

### Phase 2 — Transport and channel baseline

4. Establish whether TLS is required, and which versions and ALPN
   values are accepted; note whether plaintext (h2c) works at all.
5. Record anonymous behaviour: which methods answer, with which
   status codes.
6. Capture one clean unary call per test account as a baseline.

### Phase 3 — Attack-surface enumeration

7. Query server reflection to list services and describe each one;
   save the recovered schemas as the method inventory.
8. If reflection is unavailable, fall back to supplied `.proto`
    files or descriptors recovered under the reverse-engineering
    scope, and mark the inventory as partial.
9. Classify every method by shape, object types touched, and the
    role expected to call it.

### Phase 4 — Authentication testing

10. Replay baseline calls with no metadata, empty metadata, and
    malformed, expired, and wrong-audience tokens.
11. Test each method with channel credentials only, call credentials
    only, and both, to learn which layer actually gates access.
12. Where mTLS is used, test with no certificate, an expired
    certificate, and a valid certificate for the wrong identity.
13. Record the status code and message for every variant.

### Phase 5 — Authorization testing per method

14. Build the expected matrix: roles x methods x object ownership.
15. As account B, call methods against account A's test objects.
16. As a standard user, call operator and admin methods.
17. As account C, repeat key calls across the tenant boundary.
18. Compare every result against the matrix; read response bodies,
    not only status codes.

### Phase 6 — Input, streaming, and resource testing

19. Send boundary inputs per method: oversized messages, deeply
    nested messages, out-of-range enum values, and integer edges.
20. Probe client-streaming methods with bounded long streams and
    server-streaming methods with unbounded result requests, inside
    the agreed limits.
21. Hold a small number of streams open to test idle handling,
    inside the agreed window, then release them.
22. Record limits actually enforced: message size, stream length,
    deadline handling, and the status returned when a limit trips.

### Phase 7 — Error, leakage, and confirmation

23. Collect status messages and error details across failure modes;
    check for internal paths, stack detail, and data hints.
24. Re-run every positive once; confirm it is not a test-account
    configuration error.
25. Clean up test objects, streams, and credentials as agreed.
26. Write findings as Evidence -> Finding -> Path.

## Techniques

### Status codes: the vocabulary of every result

gRPC status codes are defined by the gRPC core specification and
are identical in every language; findings often turn on the
difference between `UNAUTHENTICATED`, `PERMISSION_DENIED`, and
`NOT_FOUND`.

| Code | Name | Numeric | Typical meaning for a tester |
|---|---|---|---|
| 0 | OK | 0 | Call succeeded; read the payload |
| 1 | CANCELLED | 1 | Caller cancelled the call |
| 2 | UNKNOWN | 2 | Unclassified error; often a wrapped server fault |
| 3 | INVALID_ARGUMENT | 3 | Client input rejected as malformed |
| 4 | DEADLINE_EXCEEDED | 4 | Deadline expired before completion |
| 5 | NOT_FOUND | 5 | Requested entity does not exist (or is hidden) |
| 6 | ALREADY_EXISTS | 6 | Create attempted for an existing entity |
| 7 | PERMISSION_DENIED | 7 | Authenticated, but not allowed |
| 8 | RESOURCE_EXHAUSTED | 8 | Quota, rate, or size limit reached |
| 9 | FAILED_PRECONDITION | 9 | System state blocks the operation |
| 10 | ABORTED | 10 | Concurrency conflict, retry may succeed |
| 11 | OUT_OF_RANGE | 11 | Value outside the valid range |
| 12 | UNIMPLEMENTED | 12 | Method or service not implemented on this server |
| 13 | INTERNAL | 13 | Server-side invariant broken; inspect the message |
| 14 | UNAVAILABLE | 14 | Service temporarily unreachable or overloaded |
| 15 | DATA_LOSS | 15 | Unrecoverable data loss or corruption |
| 16 | UNAUTHENTICATED | 16 | No valid authentication was presented |

Reading rules: `UNAUTHENTICATED` (16) versus `PERMISSION_DENIED`
(7) separates authentication from authorization findings; a 7 for
anonymous callers is worth recording. `NOT_FOUND` (5) for foreign
and nonexistent objects alike is deliberate existence-hiding;
`NOT_FOUND` for nonexistent but `OK` or 7 for foreign objects
confirms an ownership failure. `UNIMPLEMENTED` (12) for a reflected
method signals schema/server drift. `INTERNAL` (13) matters for its
message content, not the code itself.

### Metadata: where identity and context travel

Metadata keys are case-insensitive on the wire and normalized to
lowercase. Reserved keys begin with `grpc-`; binary metadata uses
keys ending in `-bin`.

What to inspect and test: which keys the real client sends
(capture a legitimate call before inventing metadata); whether the
server accepts identity from unexpected keys beyond `authorization`,
such as directly supplied tenant or user identifiers; whether
gateway-forwarded identity metadata is stripped on direct calls —
a backend trusting a caller-supplied identity key without a gateway
signature or mTLS binding trusts the network, not the caller;
whether metadata size and count limits are enforced (a cheap
resource probe, inside agreed bounds only); and whether sensitive
metadata is echoed in responses, trailers, or error messages.

The usual identity key is `authorization`. Tenant-style keys
(names vary) and correlation keys such as `x-request-id` also
appear; any of them becomes a finding if the server trusts its
value for identity, tenant, or routing decisions.

### The four streaming shapes as attack surface

- **Unary** calls behave most like REST requests; apply the full
  authorization and input matrix here first as the baseline.
- **Server streaming** returns many messages for one request. Test
  whether result count can be driven without bound and whether a
  slow or stopped reader makes the server buffer without limit.
- **Client streaming** accepts many messages before replying. Test
  whether validation is per message or only at the end, and whether
  count and total bytes are capped before the final message.
- **Bidirectional streaming** combines both. Test whether the first
  message's identity and object context govern the whole stream,
  or whether later messages can switch object or tenant context
  mid-stream and confuse server-side state.

## Deep dive: Server reflection and schema recovery

Server reflection describes the server to itself. When enabled it
exposes `grpc.reflection.v1alpha.ServerReflection` (a `v1` variant
exists in newer deployments) with one bidirectional streaming
method, `ServerReflectionInfo`. Clients ask for a symbol's file
descriptor, a file containing an extension, or the list of all
services; the server answers with serialized `FileDescriptorProto`
bytes — the complete schema: services, methods, message fields,
types, and often comments.

Why it matters: reflection turns a black-box endpoint into a fully
mapped API — every later test in this skill depends on the schema.
Anything you can recover, any other caller who can reach the port
can recover too, so reflection enabled on an untrusted-reachable
production service is a finding in its own right: it discloses the
full API contract to unauthenticated callers. Responses also
confirm exact method names, message types, and streaming shapes,
removing guesswork from the authorization matrix.

Procedure: (1) list services — if
`grpc.reflection.v1alpha.ServerReflection` appears, reflection is
enabled; (2) describe every application service and save the output
as the inventory of record; (3) repeat the list call anonymously
and with each test identity — on many servers reflection requires
no authentication even when application methods do; (4) record
reflection as a finding when the endpoint is reachable from an
untrusted position, with the disclosed service list as evidence.

Fallback schema recovery (brief — full method in the protocol
reverse-engineering skill): supplied `.proto` files; descriptors
embedded in binaries, recovered offline and imported as a protoset
for `grpcurl`; schemas reconstructed from a legitimate client's
traffic and code. This skill *uses* a recovered schema against the
live service; recovering it from artifacts is the other skill's
work. A missing reflection service never ends the engagement — it
only makes the inventory potentially incomplete, and the report
must say so.

## Deep dive: Authentication testing

gRPC separates two credential layers (per its authentication
guide); confusing them hides findings. **Channel credentials**
secure the connection: TLS and mutual-TLS client certificates —
"is this connection trusted, and which peer is at the other end?"
**Call credentials** secure the individual call: tokens in
metadata, such as an OAuth 2.0 access token or a JWT — "who is
making this call?" A service may use either, both, or neither
effectively. Test each layer independently.

### Metadata bearer tokens

| Test | Variant | Vulnerable signal |
|---|---|---|
| No token | `authorization` key omitted | Method returns `OK` with data |
| Empty token | Key present, empty or whitespace value | Accepted, or a non-16 error with data |
| Malformed token | Random string of similar length | Accepted, or `INTERNAL` instead of 16 |
| Expired token | Valid format, past expiry | Accepted |
| Wrong audience | Token issued for a different service | Accepted |
| Wrong issuer / signature | One signature character altered | Accepted |
| Peer token | Account B's token on account A's call | See authorization section — identity works, ownership is the question |
| Scheme variants | Token without the `Bearer` prefix, or a different scheme word | Silently accepted where the design declares one scheme |
| Case variants | Key sent as `Authorization` instead of `authorization` | Normally normalized by the framework; note only if behaviour differs between methods |

Rules: use only tokens issued to your test accounts, plus
deliberately corrupted copies of those tokens; change one property
per call (expiry, signature, audience, or scheme); the expected
result for every invalid-token case is status 16 with no
application data — record any other outcome in full.

### mTLS posture and client-certificate gaps

Where channel credentials use mutual TLS, the certificate is an
identity. Test its full lifecycle, not only its presence:

| Test | Expected strong result |
|---|---|
| No client certificate | Handshake fails, or every method returns 16 |
| Expired certificate | Handshake or call rejected |
| Certificate from an untrusted CA | Rejected |
| Valid certificate, wrong identity (test cert for service B calling as service A) | Rejected at authorization, or mapped only to B's permissions |
| Valid certificate, no call credentials | Succeeds only on methods designed for cert-only identity |
| Revoked certificate (where revocation checking is claimed) | Rejected |

Recurring gaps: the server requests a certificate but never binds
it to the identity checked in the handler, so any valid-CA
certificate can call any method (CWE-862 / CWE-863 territory when
method access then goes unchecked); certificate identity is read
from a caller-set metadata key instead of the verified TLS peer;
one shared client certificate is baked into every client build, so
"identity" names a software release, not a caller; TLS terminates
at a balancer while the backend accepts plaintext from anywhere
that can route to it (test reachability only where scope allows).

### Channel credentials vs call credentials: the matrix

Run this four-cell matrix on at least one sensitive method:

| Channel (TLS / cert) | Call (token) | Question it answers |
|---|---|---|
| Absent or invalid | Absent | Is anything accepted with nothing at all? (CWE-306: Missing Authentication for Critical Function, when the method is critical) |
| Valid | Absent | Does the channel alone authenticate the caller? |
| Absent or invalid | Valid | Does the token alone suffice, and is that by design? |
| Valid | Valid | Baseline: the intended combination |

A method succeeding in the first cell is unauthenticated; one
succeeding in the second cell where per-user tokens are required
uses connection identity as user identity — a finding whenever
users share connections or proxies.

## Deep dive: Authorization testing per method

Authorization failures in gRPC are the OWASP API Security Top 10
(2023) failures wearing different clothes. The translation is
direct:

| OWASP API 2023 | REST form | gRPC form |
|---|---|---|
| API1 — Broken Object Level Authorization (BOLA) | Foreign object ID in the path | Foreign object ID in the request message |
| API5 — Broken Function Level Authorization (BFLA) | Admin route called by a user | Admin or operator method called by a standard identity |
| API3 — Broken Object Property Level Authorization | Extra fields read or written | Extra message fields returned, or server-set fields accepted in requests |
| API2 — Broken Authentication | Weak token handling | Weak metadata token or certificate handling (previous section) |
| API4 — Unrestricted Resource Consumption | No rate or size limits | No message, stream, or deadline limits (next section) |

### BOLA translated to RPC methods

Object identifiers in gRPC live inside request messages: a string
or integer field naming an order, account, file, or user. The test
is identical in spirit to the REST version:

1. Account A creates test objects; record their IDs.
2. Account B calls the read method with A's ID. Expected: status 7
   (`PERMISSION_DENIED`) or a consistent 5 (`NOT_FOUND`).
3. Repeat for update, delete, and export-style methods, using only
   test objects, and for list or search methods whose request
   carries an owner or tenant filter field.
4. Repeat with nested identifiers where messages carry them: a
   parent ID of B's with a child ID of A's, and the reverse. A
   server that checks the parent but not the child fails here.
5. Repeat for streaming reads: a server-streaming method that
   returns A's objects to B is the same finding with more data.

Field-level variant (API3): check whether responses return fields
the role should not see (internal notes, cost fields, other
tenants' identifiers) and whether requests accept fields the client
should never set (owner, role, balance, status). `grpcurl` accepts
full JSON payloads — add one field at a time and compare results.

### BFLA translated to RPC methods

1. From the inventory, identify methods a standard user never
   calls from the real client: administration, user management,
   refund or approval actions, internal maintenance, debug methods.
2. Call each as a standard user, then anonymously. Expected: 7 or
   16, with no side effect.
3. Test co-hosted internal services explicitly: bound to the same
   port, they inherit the public service's network reachability.
4. Confirm side effects, not just status: a method returning 7
   after performing the action is still a finding. Verify with the
   higher-role account whether the test action took effect.

### Tenant isolation

- As account C (Tenant 2), repeat the BOLA set against Tenant 1
  objects, including list and search methods with no tenant field:
  tenant must come from the identity, and a request field that can
  override it is itself a finding.
- If a caller-supplied `tenant`-style metadata key changes which
  data answers, the boundary depends on caller honesty.
- Check server-streaming exports and reports; bulk paths are where
  tenant filters are most often forgotten.

### Interceptor bypass patterns

Most gRPC servers enforce authentication and authorization in
interceptors (the framework's middleware). Failures cluster in
predictable places. Test only patterns that are documented
framework behaviour or directly observable in the target:

- **Registration gaps.** An interceptor applied to one service but
  not a second service on the same server leaves the second open.
  Run the anonymous baseline against *every* reflected service.
- **Streaming methods skipped.** An interceptor written for unary
  calls but not correctly registered for streaming handlers leaves
  streaming methods weaker. Run anonymous and peer baselines on
  streaming methods explicitly; never infer them from unary results.
- **Method-name matching errors.** Interceptors matching the full
  method string (`/package.Service/Method`) can be sensitive to how
  that string is formed. Where the target framework's documentation
  describes normalization or routing behaviour, test the documented
  variants and record actual behaviour. Never assume a casing or
  path variant bypasses anything; claim it only when the live
  server demonstrates it, with both captures as evidence.
- **Health and reflection services.** Both are commonly registered
  without the application's interceptors. Test both anonymously
  and record them separately.
- **Error-path skipping.** A handler acting before the
  authorization result is applied shows up as a side effect under
  a denied status. Verify side effects, as in BFLA.

## Deep dive: Input attacks in proto3 semantics

Protocol Buffers has its own edge cases. They differ from JSON APIs
because proto3 has default values, field numbers, and no required
fields.

### Message size and nesting

- **Oversized messages.** Servers enforce a maximum receive size
  (4 MB by default in many implementations; services may change
  it). Send a message just over the limit, inside agreed bounds.
  Expected: `RESOURCE_EXHAUSTED` (8) or `INVALID_ARGUMENT` (3),
  cleanly, with no partial processing. No limit at all maps to
  OWASP API4 (Unrestricted Resource Consumption).
- **Deeply nested messages.** Send a bounded deep structure and
  watch for `INTERNAL` errors, stack detail, or disproportionate
  cost. Stop at the agreed depth; a crash there is already proof.
- **Repeated-field flooding.** A very large element count in a
  repeated field tests per-field limits independently of size.

### Field semantics

- **Unknown fields.** Send a request carrying a field that does
  not exist in the schema (a plausible privileged field name in
  JSON form). It must not change server behaviour, be stored, or
  be echoed to other callers.
- **Enum out-of-range.** Proto3 enums are open: parsers accept
  numeric values with no named member. Send an undefined number.
  Expected: validation and rejection (3) — not silent storage,
  silent defaulting in a security decision, or a crash. Test
  role-, state-, and type-gating enums first.
- **Integer edge cases.** Test boundaries on security-relevant
  numeric fields: zero where a positive ID or amount is expected,
  negatives on signed fields that index or price something, and
  the maximum of the declared type (`int32`/`int64`/`uint32`/
  `uint64` and fixed-width forms). In proto3 an unset numeric
  field is indistinguishable from explicit zero; a handler that
  treats zero as "unspecified" in one path and as a real value in
  another has a logic finding.
- **Default-value confusion.** The same rule covers strings
  (empty), booleans (false), and enums (zero). Test update methods
  with all-default messages: a method that cannot distinguish
  "leave unchanged" from "set to default" may wipe fields.
- **Duplicate and merged fields.** Singular message-typed fields
  merge on repeated occurrence per the parsing rules. Where a
  gateway translates JSON to protobuf, sending a field in two
  forms is a parser-differential probe; claim findings only on
  observed behaviour, with captures.

### Type and encoding level

- Malformed wire data (truncated varints, invalid field numbers
  such as zero) only where scope explicitly includes parser
  robustness, in bounded single calls. Expected: a clean transport
  or `INVALID_ARGUMENT` failure, never a server-process crash.
  See the fuzzing section for the disciplined version.

## Deep dive: Streaming abuse and resource consumption

Streaming is where gRPC resource testing differs most from REST.
Every probe below stays inside the bounds written in the scope
record; the goal is to prove a missing limit with the smallest
demonstration that shows it.

### Unbounded client streams

- Open a client-streaming call and send messages slowly without
  closing. Record whether per-stream message count, total bytes,
  or a maximum stream lifetime (deadline) is enforced.
- Check whether validation and storage happen incrementally or
  only on close, and cancel mid-stream to verify server state:
  partial data must be discarded or clearly marked, never silently
  committed as complete.

### Stream holding (slowloris-style)

- Hold a small, agreed number of streams open with minimal
  activity (one message, then silence). Note whether idle
  timeouts, per-connection stream caps, and the server's advertised
  HTTP/2 `MAX_CONCURRENT_STREAMS` bound the exposure. Release all
  streams afterwards and confirm recovery. Report the missing
  limit, not a DoS claim beyond what was demonstrated.

### Server-stream amplification

- Call server-streaming methods with the broadest legitimate
  filters (empty filter, maximum page size). Measure messages
  returned per request sent; a one-message request returning an
  unbounded result set with no pagination or cap is the finding.
- Cancel mid-stream and observe whether server work stops or runs
  to completion unseen. Check slow-reader behaviour only inside
  the agreed window; unbounded buffering behind a slow reader is
  a memory-exhaustion path.

### Deadlines and timeouts

- Call with a very short deadline: expect `DEADLINE_EXCEEDED` (4)
  with no side effect. A write that completes before the deadline
  is noticed is a transactional finding.
- Call with no deadline against long-running methods: a server
  imposing no ceiling of its own accepts unbounded work per call.
- Test deadline propagation only where downstream services are in
  scope; a non-propagating deadline fans one call out into
  unbounded downstream work.

## Deep dive: Error and status leakage

gRPC errors carry a status code, a status message, and optional
binary error details. Test all three.

- **Status messages.** Trigger each failure class per method and
  read the messages. Leakage includes stack traces, file paths,
  query fragments, internal hostnames, and version strings;
  `INTERNAL` (13) is the usual carrier.
- **Existence oracles.** Compare status and message for nonexistent
  vs foreign vs own objects. Any consistent difference revealing
  existence across an authorization boundary is a finding, even
  when no data is returned.
- **Error details payloads.** Rich error details (the
  `google.rpc.Status` convention) can carry debug data; inspect
  them for internal identifiers beyond what the caller needs.
- **Metadata and trailers on error.** Check failed-call metadata
  and trailers for internal routing or tracing values.
- **Support services.** Reflection and health error behaviour
  counts too; a reflection error returning file paths or build
  information is leakage from an often-forgotten service.

## Deep dive: Plaintext channels and h2c contexts

gRPC is designed for TLS. Plaintext appears in three contexts, and
the test differs for each:

- **Network-facing plaintext.** A production endpoint accepting
  h2c from an untrusted network exposes tokens and data in
  cleartext and removes server authentication. Confirm with a
  plaintext baseline call; report with the capture.
- **Internal plaintext.** "Internal" services often skip TLS on a
  trusted-network assumption. Test it only from in-scope positions:
  can a caller outside the service's own tier reach the port and
  call methods? A yes makes every missing interceptor reachable.
- **Termination gaps.** Where TLS terminates at a balancer, check
  whether the plaintext backend port is reachable directly and
  whether the backend can tell a proxied call from a direct one.
  Record front-door TLS basics: versions accepted, certificate
  validity and hostname match, and rejection of invalid client
  certificates where mTLS is claimed.

Name exactly who can reach the channel and what they gain:
metadata tokens are bearer credentials, so a readable channel is
a credential-theft path, not a formality.

## Deep dive: Fuzzing protobuf payloads

Fuzzing here is documented and bounded: structure-aware mutation
of valid messages against in-scope methods, inside the resource
bounds, in a test environment wherever possible.

Approach:

1. Start from valid messages captured from the real client or
   built from the recovered schema. Structure-aware fuzzing mutates
   fields while keeping messages decodable, so inputs reach handler
   logic instead of dying in the parser.
2. Mutate one field class at a time — string lengths and encodings,
   integer boundaries, enum numbers, repeated-field counts, nesting
   depth — the manual input classes, automated.
3. Generate and validate variants with schema tooling: descriptor
   sets from `buf build` feed `grpcurl` (via `-protoset`) when
   reflection is unavailable; `protodump`-style inspection of
   captured payloads maps field numbers to meanings first.
4. Watch the oracle: status codes, response times, and, where
   provided, server logs or crash telemetry. A crash, hang, or
   `INTERNAL` storm is a stop-and-report event.
5. Minimize each interesting case and re-run it once cleanly
   before reporting.

Boundaries: no production fuzzing without explicit written
permission naming fuzzing; no unbounded corpora or durations; no
fuzzing methods whose side effects cannot be contained to test
data. Otherwise the manual input tests are the ceiling — say so.

## Tooling

> [!TIP]
> Capability first: (1) schema recovery and method listing, (2) scripted invocation with full control of metadata, TLS, and payloads, (3) bounded load-shape probes, (4) traffic inspection. Tools second — the commands below cover those capabilities.

### grpcurl — enumeration and invocation

`grpcurl` (fullstorydev/grpcurl) is the primary tool. It uses
reflection by default; with `-protoset` or `-proto` it works
without reflection. `-plaintext` selects h2c; omit it for TLS.

```bash
# List all services via reflection (plaintext lab endpoint)
grpcurl -plaintext localhost:50051 list

# List methods of one service
grpcurl -plaintext localhost:50051 list shop.v1.Orders

# Describe a service, a method, and a message type
grpcurl -plaintext localhost:50051 describe shop.v1.Orders
grpcurl -plaintext localhost:50051 describe shop.v1.Orders.GetOrder
grpcurl -plaintext localhost:50051 describe shop.v1.GetOrderRequest

# Unary call with a JSON payload
grpcurl -plaintext -d '{"id":"A1"}' localhost:50051 shop.v1.Orders/GetOrder

# Call with a bearer token in metadata (account B baseline)
grpcurl -plaintext -H "authorization: Bearer $TOKEN_B" \
  -d '{"id":"A1"}' localhost:50051 shop.v1.Orders/GetOrder

# TLS endpoint: server verification on by default; -insecure skips it (lab only)
grpcurl -cacert ca.pem -d '{"id":"A1"}' api.example.test:443 shop.v1.Orders/GetOrder

# mTLS: present a test client certificate and key
grpcurl -cacert ca.pem -cert client-b.pem -key client-b-key.pem \
  -d '{"id":"B1"}' api.example.test:443 shop.v1.Orders/GetOrder

# No reflection: supply the schema explicitly
grpcurl -plaintext -import-path ./protos -proto orders.proto \
  -d '{"id":"A1"}' localhost:50051 shop.v1.Orders/GetOrder
grpcurl -plaintext -protoset descriptors.pb \
  -d '{"id":"A1"}' localhost:50051 shop.v1.Orders/GetOrder

# Verbose output (-v headers/status, -vv adds wire detail) for evidence
grpcurl -plaintext -v -d '{"id":"A1"}' localhost:50051 shop.v1.Orders/GetOrder

# Deadline and defaults: fail fast, show default-valued fields
grpcurl -plaintext -max-time 5 -emit-defaults \
  -d '{"id":"A1"}' localhost:50051 shop.v1.Orders/GetOrder

# Server-streaming call: stream the response messages as they arrive
grpcurl -plaintext -H "authorization: Bearer $TOKEN_A" \
  -d '{"owner_id":"A"}' localhost:50051 shop.v1.Orders/ListOrders
```

Note: method arguments accept `package.Service/Method` and
`package.Service.Method` forms; save `describe` output verbatim.

### ghz — load-shape checks

`ghz` (bojand/ghz) sends bounded call volumes to check limits and
deadline behaviour. Keep runs small and inside agreed bounds.

```bash
# Bounded unary probe: 200 calls, 10 concurrent, JSON report
ghz --insecure --proto protos/orders.proto --call shop.v1.Orders.GetOrder \
  -d '{"id":"A1"}' -n 200 -c 10 --metadata '{"authorization":"Bearer $TOKEN_A"}' \
  -O json -o ghz-getorder.json localhost:50051

# Rate-shaped probe against a streaming method, via a protoset
ghz --insecure --protoset descriptors.pb --call shop.v1.Orders.ListOrders \
  -d '{"owner_id":"A"}' --rps 20 --total 200 -c 5 localhost:50051
```

Read the status-code distribution: a healthy service answers
limit probes with `RESOURCE_EXHAUSTED`, not growing latency,
`INTERNAL`, or silent success at any volume.

### Burp Suite and other tooling

- **Burp Suite** — capability level only: Burp's strength is HTTP,
  and native gRPC (HTTP/2 with binary protobuf bodies) is not a
  first-class Burp workflow. A gRPC-Web gateway's HTTP traffic *is*
  testable in Burp (Proxy, Repeater, Comparer). For native gRPC use
  grpcurl as the primary client; never claim native gRPC coverage
  from a Burp session that only saw the gateway.
- **`buf`** — `buf build` produces descriptor sets for
  reflection-less testing; `buf lint` supports schema hygiene.
- **Wireshark** — HTTP/2 and protobuf dissection of in-scope
  captures. **openssl s_client** — TLS version, ALPN, cert checks.

## Evidence & reporting

- Save reflection `list`/`describe` output as the inventory, and
  full grpcurl captures (`-v`) for every finding: method, identity
  used (token masked beyond the claim needed), payload, status
  code and message, and response messages.
- State account, role, tenant, and credential layer for each call;
  record expected vs actual matrix results. For resource findings,
  record the bound tested and limit observed. One timezone; test
  data only.

| Stage | Content |
|---|---|
| Evidence | Paired captures: owner call, peer or anonymous call, both results |
| Finding | The check that is missing and the boundary it protects |
| Path | Identity -> method -> object or payload -> observed result |

Example: *Peer can read owner's order via GetOrder (BOLA).*
Owner and peer calls both return test order A1; anonymous returns
16. Finding: authentication without an ownership check (API1:2023;
CWE-862). Path: B token -> `GetOrder` -> A1 -> full response.

## Defence notes

- Disable server reflection in production, or gate it behind the
  same authentication and authorization as application methods.
- Authenticate every call: validate call credentials in unary
  *and* streaming interceptors, registered for every service on
  the server, deny by default.
- Authorize per method and per object server-side; derive identity
  and tenant from validated credentials, never from caller-supplied
  metadata or message fields.
- Require TLS everywhere and mTLS for service identity; bind the
  verified peer identity to authorization — never trust an identity
  metadata key in place of the peer.
- Set explicit limits: max receive/send message sizes, per-stream
  message counts, max concurrent streams, metadata size, and
  server-side timeouts where clients omit deadlines.
- Validate semantics, not only types: reject out-of-range enums,
  invalid negative or zero values, implausible nesting/repetition.
- Return uniform, minimal errors; hide object existence across
  authorization boundaries.
- Remove debug, admin, and stale services from production servers,
  or bind them to a separate, restricted listener.
- Log denials with method and identity; alert on reflection
  queries and denial spikes; test the authorization matrix in CI.

## Common mistakes

- Testing only unary methods and assuming streaming methods behave
  the same way behind the interceptors.
- Treating an `OK` status as proof of a flaw — or of safety —
  without reading the returned messages.
- Confusing channel and call credentials, then reporting the wrong
  layer as broken or as sound; skipping anonymous baselines.
- Enumerating only the main service and missing co-hosted internal
  or support services listed by reflection.
- Mis-rating reflection: "low" without noting it hands every
  caller the full test map, or "critical" on a private lab endpoint
  with no untrusted reachability.
- Sending oversized or flooding probes without written bounds.
- Changing identity and payload in the same call.
- Trusting a client-supplied tenant or user metadata key in your
  own conclusions about how identity works.
- Claiming a method-name or casing bypass from documentation alone,
  without a live pair of captures proving it.
- Using real user object IDs; leaving test credentials behind.

## Worked walkthrough

Scenario: a tester-owned lab gRPC service,
`lab.v1.Orders`, with reflection enabled and two test
accounts. Account A owns order `lab-order-1`; account B
owns `lab-order-2`. The question is the BOLA translation:
can B read A's order by changing one field?

**Step 1 — recover the method inventory** from reflection,
exactly as an outsider would:

```bash
grpcurl -plaintext 127.0.0.1:50051 list
grpcurl -plaintext 127.0.0.1:50051 list lab.v1.Orders
grpcurl -plaintext 127.0.0.1:50051 describe lab.v1.Orders.GetOrder
```

**Step 2 — baseline calls.** Each account reads its own
order; both must return `OK` with the expected marker
payload. Identity travels in `authorization` metadata:

```bash
grpcurl -plaintext -H "authorization: Bearer LAB-TOKEN-A" \
  -d '{"order_id": "lab-order-1"}' \
  127.0.0.1:50051 lab.v1.Orders/GetOrder
grpcurl -plaintext -H "authorization: Bearer LAB-TOKEN-B" \
  -d '{"order_id": "lab-order-2"}' \
  127.0.0.1:50051 lab.v1.Orders/GetOrder
```

**Step 3 — the one-variable change.** Account B asks for
account A's order. Nothing else changes:

```bash
grpcurl -plaintext -H "authorization: Bearer LAB-TOKEN-B" \
  -d '{"order_id": "lab-order-1"}' \
  127.0.0.1:50051 lab.v1.Orders/GetOrder
```

| Result | Reading |
|---|---|
| `PERMISSION_DENIED` or `NOT_FOUND`, no payload | Object-level authorization holds; record as the passing control |
| `OK` with A's marker payload | BOLA confirmed on this method; the payload, not the status, is the evidence |
| `UNAUTHENTICATED` | Identity handling differs per method; test the interceptor matrix next |

**Step 4 — no-identity control.** The same call with no
metadata separates authentication failure from
authorization failure:

```bash
grpcurl -plaintext -d '{"order_id": "lab-order-1"}' \
  127.0.0.1:50051 lab.v1.Orders/GetOrder
```

**Step 5 — automate the matrix** so every method gets the
same treatment and the result is a table, not a memory:

```python
#!/usr/bin/env python3
"""BOLA matrix for the lab Orders service via grpcurl.

Benign markers only: lab-order-1 (A), lab-order-2 (B).
Prints one row per (identity, object) pair with the status.
"""
import subprocess

CALLS = [
    ("A", "LAB-TOKEN-A", "lab-order-1"),
    ("B", "LAB-TOKEN-B", "lab-order-2"),
    ("B", "LAB-TOKEN-B", "lab-order-1"),   # cross-account probe
    ("none", None, "lab-order-1"),          # no-identity control
]

for who, token, order in CALLS:
    cmd = ["grpcurl", "-plaintext", "-d", f'{{"order_id": "{order}"}}']
    if token:
        cmd[2:2] = ["-H", f"authorization: Bearer {token}"]
    cmd += ["127.0.0.1:50051", "lab.v1.Orders/GetOrder"]
    out = subprocess.run(cmd, capture_output=True, text=True)
    status = "OK" if out.returncode == 0 else out.stderr.strip().splitlines()[-1]
    print(f"{who:>4} -> {order}: {status}")
```

**Step 6 — report.** Evidence: reflection listing, the
four calls with full status and payload, server build.
Finding stated per method, never generalised to the whole
service. Retest criterion: the cross-account row returns
`PERMISSION_DENIED`/`NOT_FOUND` with no payload, while
both baselines still return `OK`.

## Self-check

- [ ] Scope, accounts, credential layers, and resource bounds recorded first.
- [ ] Transport baseline done: TLS required or not, h2c accepted or not.
- [ ] Full method inventory recovered (reflection or descriptors) and saved.
- [ ] Every service tested, including reflection and health.
- [ ] Token matrix run: none, empty, malformed, expired, wrong audience.
- [ ] Channel vs call four-cell matrix run on a sensitive method.
- [ ] mTLS gaps tested: none, expired, untrusted, wrong-identity certs.
- [ ] Authorization matrix built first; BOLA, BFLA, tenant cases per method.
- [ ] Nested-object, list/search, streaming-read authorization covered.
- [ ] Input edges run: size, nesting, unknown fields, enums, integers, defaults.
- [ ] Streaming probes bounded: stream length, holding, server-stream size.
- [ ] Deadline behaviour and error leakage / existence oracles checked.
- [ ] Every positive re-run once; side effects verified.
- [ ] No real user data accessed; test artifacts cleaned up.

## Sources & references

- gRPC documentation — *Core concepts*: HTTP/2 transport, call
  shapes, metadata, deadlines, status.
  https://grpc.io/docs/what-is-grpc/core-concepts/
- gRPC documentation — *Authentication guide*: channel vs call
  credentials, TLS, mTLS, token authentication.
  https://grpc.io/docs/guides/auth/
- gRPC documentation — *Server reflection protocol*:
  `grpc.reflection.v1alpha.ServerReflection` and
  `ServerReflectionInfo`. https://grpc.io/docs/guides/reflection/
  and `doc/server-reflection.md` in the grpc/grpc repository.
- gRPC documentation — *Status codes*.
  https://grpc.io/docs/guides/status-codes/
- Protocol Buffers documentation — *Proto3 language guide* and
  *Encoding*: field numbers, defaults, open enums, unknown fields.
  https://protobuf.dev/programming-guides/proto3/ and
  https://protobuf.dev/programming-guides/encoding/
- OWASP API Security Project — *API Security Top 10 (2023)*:
  API1–API5 as mapped in this skill.
  https://owasp.org/www-project-api-security/
- MITRE CWE-306 *Missing Authentication for Critical Function*,
  CWE-862 *Missing Authorization*, CWE-863 *Incorrect
  Authorization*. https://cwe.mitre.org/data/definitions/306.html,
  https://cwe.mitre.org/data/definitions/862.html,
  https://cwe.mitre.org/data/definitions/863.html
- grpcurl documentation (fullstorydev/grpcurl): reflection,
  `-protoset` / `-proto`, metadata, TLS, and mTLS flags.
  https://github.com/fullstorydev/grpcurl
- ghz documentation (bojand/ghz): call, concurrency, rate, and
  reporting flags. https://ghz.sh/ and https://github.com/bojand/ghz
- Buf documentation: `buf build`, `buf lint`, descriptor sets.
  https://buf.build/docs/


- OWASP Cheat Sheet Series, *gRPC Security Cheat Sheet* —
  transport security, mTLS, interceptor authentication,
  message-size limits, reflection in production.
  https://cheatsheetseries.owasp.org/cheatsheets/gRPC_Security_Cheat_Sheet.html
- OWASP Web Security Testing Guide, *Testing gRPC*
  (WSTG-APIT-10) — endpoint identification, reflection-based
  schema recovery, per-method and per-call-type auth checks.
  https://wstg.owasp.org/latest/16-API_Testing/10-gRPC/
- gRPC documentation, *Performance and load testing* and
  the `grpc.health.v1.Health` / channelz service references
  in the grpc/grpc repository — built-in services to check
  for unintended exposure alongside reflection.
  https://grpc.io/docs/guides/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

grpc-security-testing - detect the service, list methods, test auth.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/grpc_security.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py grpc-security --help
```

Sinopsis: `usage: grpc_security [-h] --host HOST [--port PORT] [--tls] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py grpc-security --host 10.0.0.5
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py grpc-security --evidence ./evidence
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
| `--tls` | pakai TLS/ALPN h2 |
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
