---
name: offensive-ssrf
description: Test web applications for server-side request forgery, from URL-parameter discovery through cloud metadata pivots and filter bypass, for authorized assessments of in-scope targets.
---

# Server-Side Request Forgery

Force an application server to make requests on your behalf, then prove where those requests can reach: loopback services, internal networks, and cloud metadata endpoints.

## Overview

Server-Side Request Forgery (SSRF) occurs when an application fetches a URL, host, or resource identifier that an attacker can influence, and the server performs the fetch using its own network position and credentials. The attacker never connects to the internal target directly; the vulnerable server becomes the proxy, the credential holder, and the network insider all at once.

SSRF matters because of where the server sits:

- It can reach loopback and RFC 1918 services that are never exposed to the internet.
- It often runs inside a cloud VPC with an instance metadata service one hop away.
- It may carry ambient credentials: IAM role tokens, internal API keys in headers, or trusted source-IP status on internal services.
- Its outbound requests frequently bypass the perimeter controls that block the attacker's own traffic.

Impact ranges from internal port scanning and service fingerprinting, through reading cloud metadata and temporary credentials, to full cloud account compromise when a metadata credential can be harvested and used. Even "blind" SSRF, where no response body returns, can drive state-changing requests against internal services that trust the server's source address.

> **The principle:** This skill covers discovery of SSRF-prone parameters, confirmation with out-of-band callbacks, mapping reachable internal surface, cloud metadata pivots across the major providers, and the filter-bypass families used when a target has partial defences. All work stays at proof-of-concept level: demonstrate reachability and read the minimum data needed to prove impact, then stop and report.

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites and core concepts for human learners:
- Prerequisite: HTTP fluency — methods, redirects and their status-code semantics (301/302/303 change method behaviour; 307/308 preserve it), headers, and content types, because fetcher behaviour on redirects is a primary bypass surface.
- Prerequisite: DNS fluency — A/AAAA/CNAME chains, TTLs, resolver caching, and the difference between the name a validator checks and the address a connector dials. DNS rebinding (a time-of-check to time-of-use flaw, CWE-367 adjacent) is unintelligible without this.
- Prerequisite: URL parsing — the WHATWG URL model versus the looser parsers in older HTTP libraries: userinfo, fragments, backslashes, control characters, and non-standard IP notations are all parser questions before they are payload questions.
- Prerequisite: cloud fundamentals — what an instance metadata service is, why it lives on a link-local address, and what a workload identity (IAM role, managed identity, service account) can do. SSRF impact in cloud estates is identity impact.
- Core concept — confused deputy (CWE-441): the server is tricked into using its own authority — network position, ambient credentials, source-IP trust — on the attacker's behalf. SSRF is catalogued as CWE-918 and tested as OWASP WSTG-INPV-19.
- Core concept — validation must bind to connection: any design that validates a name or a string and then lets a different component resolve and connect has a structural gap, regardless of how strict the string checks look.
- Core concept — response channel decides methodology: full-response, partial/oracle, and blind SSRF are tested differently, evidenced differently, and reported at different confidence. Classify before probing.
- Core concept — the fetcher is the terrain: the HTTP library, its redirect policy, its scheme support, and its DNS behaviour decide which bypass classes can possibly work. Identify the fetcher before firing bypass families.
- Learning path: callback confirmation on a lab target first, then oracle building, then metadata proof on a deliberately vulnerable cloud lab, then defence validation (rebinding, redirect revalidation, parser differentials) against a hardened target.

## When to use

Use this skill when:

- An application accepts a URL, hostname, IP address, or resource path as input and fetches it server-side.
- Features exist for URL preview, link unfurling, image or avatar import from URL, PDF or screenshot generation from a page, webhooks, feed import, or file download from a remote location.
- An API accepts a callback URL, a redirect target, a `next` / `returnUrl` parameter that the server itself dereferences, or an XML/JSON field containing a URI.
- A scan or code review flags an outbound HTTP client call built from user-controlled input.
- You are assessing a cloud-hosted target and want to test whether the instance metadata service is reachable from application code.
- A target claims an SSRF fix (allowlist, blocklist, DNS check) and you are hired to validate that the fix holds.
- Error messages, timing differences, or response-size differences hint that the server fetches attacker-influenced addresses even though no content is returned.

> [!WARNING]
> Do not use this skill for unauthenticated internet-wide scanning, for testing systems outside the written scope, or for extracting real production secrets beyond the minimum proof described in the authorization section.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the following in your engagement notes. No probe leaves your machine until this gate is complete.

| Field | What to record |
|---|---|
| Target | Exact hostnames, URLs, and API endpoints in scope |
| Scope | Which networks may be probed (loopback only, VPC ranges, metadata endpoints) and which are explicitly excluded |
| Permission | Written authorization: client name, engagement reference, dates, and the named approver |
| Accounts | Test accounts and roles you may use, and any production accounts that are off limits |
| Data limits | What may be read as proof (for example, metadata hostname and instance ID) and what must never be exfiltrated (full credential sets, private keys, customer data) |
| Callback infrastructure | The out-of-band listener domain or collaborator server you are permitted to use, and confirmation it logs only your own test traffic |
| Stop conditions | Conditions that end testing immediately: production instability, access to out-of-scope data, or contact from the client's incident team |
| Reporting channel | Who receives findings, in what format, and within what timeframe for critical issues |

Rules that apply throughout:

- Authorized use only. SSRF testing against systems you do not own and are not contracted to test is illegal in most jurisdictions.
- Prove reachability with the least intrusive request possible. Reading a metadata endpoint's top-level listing proves the pivot; dumping every credential path is not required and may breach your data limits.
- If a metadata credential is returned as part of proof, record its presence, type, and expiry only. Do not use a harvested cloud credential to call cloud APIs unless the scope explicitly authorizes that step in writing.
- Never pivot from SSRF into destructive actions on internal services: no writes, deletes, or administrative calls unless the engagement scope names them.
- Treat any third-party system your callback or redirect chain touches as out of scope by default.

## Workflow

```mermaid
flowchart LR
    A["1 · Inventory candidate inputs"] --> B["2 · Confirm server-side fetching"] --> C["3 · Classify the response channel"] --> D["4 · Map reachable internal surface"] --> E["5 · Cloud metadata pivot"] --> F["6 · Test the defences"] --> G["7 · Demonstrate impact at proof-of-concept level"] --> H["8 · Report and retest"]
```

### Phase 1 — Inventory candidate inputs

1. Walk the application and catalogue every feature that plausibly triggers a server-side fetch: URL import, preview, webhook configuration, image proxying, PDF generation, feed readers, SSO/OIDC discovery URLs, SAML metadata import, file-from-URL upload, and URL shortener or redirect endpoints.
2. Inspect API traffic in Burp Suite and note every parameter whose value looks like a URL, host, IP, port, path on a remote system, or a URI inside XML, JSON, or form data.
3. Record for each candidate: endpoint, method, parameter name, authentication required, and whether the fetched content influences the response.
4. Check secondary carriers: HTTP headers the server may dereference (`X-Forwarded-For` is rarely one; `Referer`-based analytics fetchers sometimes are), stored values fetched later (profile avatar URLs, imported documents), and asynchronous jobs that fetch after the initial request returns.

### Phase 2 — Confirm server-side fetching

1. Point the candidate parameter at a unique URL on your authorized out-of-band listener (for example, a Burp Collaborator subdomain or a controlled VPS running a logging HTTP server).
2. Send the request and watch the listener. A DNS lookup alone proves the server resolved your host; an HTTP request proves a full fetch and reveals the server's egress IP, User-Agent, and any headers it adds.
3. Use a unique token per parameter so callbacks identify exactly which input triggered the fetch.
4. If no callback arrives, vary the trigger: some features fetch lazily on view, on a schedule, or after approval. Revisit the created object, trigger exports, and wait for background jobs.
5. Distinguish a genuine server fetch from your own browser following the URL: confirm the callback source IP and User-Agent differ from your client.

### Phase 3 — Classify the response channel

1. Determine whether the SSRF is full-response (fetched content returned to you), partial (status, size, timing, or error text leaks), or blind (only the out-of-band callback confirms it).
2. For full-response SSRF, fetch a benign page on your listener that returns a unique marker string and confirm the marker appears in the application response.
3. For partial channels, build an oracle: compare responses for a live internal port, a closed port, and an unroutable address, and record the distinguishing signal (status code, byte length, error message, or response time).
4. For blind SSRF, plan to prove impact through the callback channel and through observable side effects only; do not claim content access you cannot demonstrate.

### Phase 4 — Map reachable internal surface

1. Using the oracle from Phase 3, probe loopback first: common service ports on `127.0.0.1` such as 80, 443, 3000, 5000, 8000, 8080, 8443, 9000, 9200, and 2375, adjusting to what the target stack suggests.
2. Probe the host's own network neighbours conservatively: the subnet gateway, known internal hostnames from DNS, error pages, or leaked configuration, and any addresses the application itself references.
3. Fingerprint responding services from banners, error pages, and timing. Record service, port, and the evidence for each.
4. Stay within the scope's network limits. If scope restricts you to loopback and metadata, do not sweep RFC 1918 ranges.

### Phase 5 — Cloud metadata pivot

1. Identify the hosting provider from DNS records, response headers, certificate data, egress IP ranges, and error messages.
2. Request the provider's metadata base path (see the metadata table in Techniques) through the SSRF and observe whether the response differs from a request to a nonexistent external path.
3. Walk only the minimum metadata tree needed for proof: provider identity, instance identifier, and the name (not the secret value) of any attached role, unless scope authorizes more.
4. If the provider requires a token or specific header (IMDSv2, GCP, Oracle), test whether the SSRF lets you set that header or perform the required preliminary request. Inability to do so is itself a finding about the control's effectiveness.
5. Record exactly which metadata paths responded. Stop at the agreed data limit.

### Phase 6 — Test the defences

1. If direct internal addresses are blocked, work through the bypass families in Techniques systematically: encoding, DNS, redirect, and parser-differential classes.
2. Change one variable at a time and log which control each attempt defeats or fails against, so the report can state precisely what the filter does and does not stop.
3. Test whether the validation and the fetch resolve DNS identically (time-of-check to time-of-use), using a hostname whose answer you control and can change between requests.
4. Test redirect handling: point the parameter at your listener and answer with a redirect to an internal address. Record whether the fetcher follows it and whether it revalidates the redirect target.

### Phase 7 — Demonstrate impact at proof-of-concept level

1. Choose the least damaging demonstration that proves the risk class: reading a metadata hostname, fetching an internal health endpoint, or retrieving a non-sensitive internal page that is unreachable from the internet.
2. Capture the full request and response pair in Burp Suite for every proof.
3. Do not chain into credential use, internal administration, or data extraction beyond the agreed limit. Note in the finding what an attacker could do next, labelled clearly as potential rather than performed.

### Phase 8 — Report and retest

1. Write up each confirmed issue using the Evidence -> Finding -> Path format in the reporting section.
2. Include the bypass matrix results so the client can see which defences held.
3. After remediation, retest the original payload and every bypass that previously worked, and confirm the callback listener receives nothing for blocked attempts.

### Worked walkthrough — webhook SSRF to cloud metadata, with defence validation (authorized lab pattern)

Scenario: an in-scope SaaS application lets workspace admins configure a webhook URL that the server POSTs to on events. The target runs on AWS EC2. Scope authorizes loopback and metadata probing, proof limited to instance identity and role name.

| Step | Action | Evidence captured | Decision point |
|---|---|---|---|
| 1 | Inventory: the webhook feature, its test-fire button, and the saved-delivery path are recorded as separate candidates | Candidate register with both trigger paths | Test button and delivery path may use different clients; both must be tested |
| 2 | Confirm fetching: webhook pointed at a unique-token URL on the tester listener; test-fire pressed | Listener logs a POST from an egress IP that is not the tester's, with a server-side User-Agent | Server-side fetch confirmed; fetcher fingerprinting starts from the User-Agent and header set |
| 3 | Classify the channel: the application response shows only "webhook delivered" with a status the tester listener chose | Delivered status is not echoed; response length is constant | Channel is blind for content, so impact proof must come from the callback side and from provider-side evidence the scope allows |
| 4 | Direct metadata attempt: webhook URL set to the IMDS base path | No callback is possible from metadata (it is not the listener); the application reports a delivery failure distinct from the external-success case | A distinguishable failure is an oracle seed, not proof; do not claim metadata reachability from one error string |
| 5 | Redirect pivot: listener answers the webhook POST with a 307 redirect to the IMDS path | Application reports a different result than step 4; listener log proves the first hop only | Redirect following is demonstrated for the first hop; the second hop's effect is inferred from the application-side difference — label it as such |
| 6 | Defence check — IMDSv2: the instance is reconfigured (by the client, in the lab) to require IMDSv2 | The same redirect chain now fails at the metadata hop, because the fetcher cannot perform the token PUT with its header from a URL-only input | Control success recorded precisely: IMDSv2 blocks URL-only SSRF that cannot set headers or methods |
| 7 | Defence check — egress: client adds an egress rule blocking the link-local range for the application role | Direct and redirect attempts both fail identically | Defence-in-depth layer verified independently of the application fix |
| 8 | Report: finding states the webhook parameter, the blind channel, the redirect-following behaviour, and the metadata reachability as proven in the pre-fix configuration, with steps 6–7 recorded as the retest | Raw requests, listener logs with tokens and timestamps, bypass matrix | Proven and potential impact separated: identity fields were the proof limit; credential use was never performed |

Lessons this walkthrough teaches:
- Blind SSRF evidence is a chain of corroborations, not a single screenshot.
- A redirect is not a detail: the fetcher's redirect policy was the entire bypass.
- Defence validation is layered — application fix, metadata hardening, and egress control were tested as three separate claims.

### Worked walkthrough — blind SSRF port oracle in a URL preview service (condensed)

| Step | Action | Evidence | Decision point |
|---|---|---|---|
| 1 | Point the preview URL at the tester listener | Full HTTP callback with server headers | Fetch confirmed; channel initially looks full-response |
| 2 | Point it at a listener path that returns a large, slow body | Preview shows only a thumbnail placeholder and a generic error | For internal targets the useful channel is error and timing, not content |
| 3 | Baseline: five samples each against a known-open internal port (the app's own health port, confirmed with the client), a known-closed port, and an unroutable address | Median times and error strings per state, clearly separated | Oracle validated before any unknown port is probed |
| 4 | Probe the scoped port list at throttled rate using the oracle | Port/state table with sample counts | Any port whose samples overlap the baselines is recorded as indeterminate, not guessed |
| 5 | Fingerprint one confirmed service from its error behaviour and a benign HTTP request the preview fetcher makes to it | Service identity evidence | Stop at fingerprinting; no administrative interaction |


## Techniques

### SSRF classes

| Class | Response channel | What you can prove | Typical evidence |
|---|---|---|---|
| Full-response | Fetched body returned in the application response | Content read from internal services and metadata | Marker string or metadata field visible in response |
| Partial / oracle | Status, length, error, or timing differs by target | Port state, service presence, sometimes content inference byte by byte | Consistent measurable difference between known-open and known-closed targets |
| Blind | No difference in the application response | Outbound reachability only, via callback | DNS or HTTP hit on your listener with the unique token |
| Stored / second-order | Fetch happens later or in another component | Reachability from background workers, which may have wider network access than the web tier | Delayed callback correlated with the stored object ID |
| Redirect-driven | Fetcher follows redirects to unvalidated targets | Bypass of input-only validation | Callback server logs the initial hit; internal target hit inferred from response or second callback chain |

### High-value parameters and features

| Feature | Typical parameter shapes | Why it is interesting |
|---|---|---|
| URL preview / unfurl | `url`, `link`, `target` | Fetches arbitrary pages and often returns content or a screenshot |
| Avatar / image from URL | `image_url`, `avatar`, `src` | Image libraries may follow redirects and accept unusual schemes |
| Webhook configuration | `callback_url`, `webhook` | Server POSTs to the URL, sometimes with signed headers or internal auth tokens |
| PDF / screenshot generation | `page`, `url`, `html` | Headless browsers reach loopback and may expose local files depending on configuration |
| Feed / RSS import | `feed`, `feed_url` | Parsers fetch repeatedly on a schedule, giving a persistent internal foothold |
| File download from URL | `file_url`, `download` | Often runs with service-account privileges and stores the result |
| OIDC / SSO discovery | `issuer`, `discovery_url` | Fetches a JSON document whose endpoints are then fetched in turn |
| XML import | Raw XML body | Overlaps with XXE; external entities can trigger the same internal fetches |
| URL redirector | `next`, `return_to`, `redirect` | If the server fetches rather than redirects the client, validation gaps become SSRF |

### Cloud metadata endpoints

| Provider | Base address | Auth requirement | First proof path | Notes |
|---|---|---|---|---|
| AWS IMDSv1 | `http://169.254.169.254/latest/meta-data/` | None | `iam/info` or `instance-id` | IMDSv1 is the classic SSRF target; check whether it is disabled |
| AWS IMDSv2 | `http://169.254.169.254/latest/api/token` | PUT with `X-aws-ec2-metadata-token-ttl-seconds` header, then token header on GETs | Token request result | SSRF that cannot set headers or use PUT usually cannot pivot through IMDSv2; record that as a control success |
| GCP metadata | `http://metadata.google.internal/computeMetadata/v1/` | Header `Metadata-Flavor: Google` | `instance/id` | Header requirement blocks plain URL-only SSRF; some libraries add the header automatically for this host |
| Azure IMDS | `http://169.254.169.254/metadata/instance?api-version=2021-02-01` | Header `Metadata: true` | Instance compute object | Header-gated like GCP; test whether the fetcher can be made to send it |
| Oracle Cloud | `http://169.254.169.254/opc/v2/instance/` | Bearer token obtained from `/opc/v2/identity/cert.pem` chain (v2) or none (v1) | `instance/id` style paths | Version differences matter; test both path families |
| Alibaba Cloud | `http://100.100.100.200/latest/meta-data/` | None for basic paths; token mode exists | `instance-id` | Different link-local-adjacent address; blocklists built only for 169.254.169.254 miss it |
| DigitalOcean | `http://169.254.169.254/metadata/v1/` | None | `id` | Flat key layout; user-data path may contain sensitive bootstrap material — observe data limits |
| Hetzner Cloud | `http://169.254.169.254/hetzner/v1/metadata` | None | Hostname field | Single-document layout rather than a path tree |
| OpenStack | `http://169.254.169.254/openstack/latest/meta_data.json` | None | Top-level JSON | Also exposes `user_data` in some deployments; treat as sensitive |
| Kubernetes (in-pod) | `https://kubernetes.default.svc` and the kubelet on `10255`/`10250` | Service-account token from the pod filesystem | API server version endpoint | Relevant when the vulnerable workload runs in a cluster; read-only kubelet port is a frequent accidental exposure |

Metadata safety rule: for proof, read identity fields (instance ID, region, role name). Credential material under paths such as AWS `iam/security-credentials/<role>` is recorded by path and role name only, unless the written scope explicitly authorizes retrieving and testing the credential.

### Filter bypass: address representation

Filters that match strings or parse the URL once are defeated by equivalent representations of the same address. Test each variant individually.

| Variant | Example shape | Defeats | Signal it worked | Edge cases |
|---|---|---|---|---|
| Decimal IP | `http://2130706433/` for 127.0.0.1 | String blocklists for dotted quads | Callback or internal response from the decimal form | Some resolvers reject integer forms; behaviour differs by HTTP library |
| Hex IP | `http://0x7f000001/` | Dotted-quad regexes | Same as above | Java, Go, and browser URL parsers differ on acceptance |
| Octal IP | `http://0177.0.0.1/` | Naive parsers that treat parts as decimal strings | Same as above | Many modern parsers reject leading zeros outright |
| Shortened IPv4 | `http://127.1/` | Parsers that require four octets | Same as above | `inet_aton`-style parsers accept it; stricter ones do not |
| IPv6 loopback | `http://[::1]/` | IPv4-only blocklists | Internal response over IPv6 | Fails where the fetcher or service is IPv4-only |
| IPv4-mapped IPv6 | `http://[::ffff:127.0.0.1]/` | Filters that parse IPv6 but compare against IPv4 lists | Same as above | Stack-dependent; dual-stack hosts behave differently |
| URL credentials | `http://expected-host@127.0.0.1/` | Host checks that read the string before `@` | Fetch reaches the address after `@` | Well-implemented parsers handle this; a success indicates a hand-rolled parser |
| Fragment / query confusion | `http://127.0.0.1%09@expected-host/` style tricks | Mismatched parsing between validator and fetcher | Validator approves, fetcher connects elsewhere | Highly library-specific; log exact bytes sent |
| Unicode / IDNA hostnames | Homoglyph or full-width characters in the host | Validators that compare raw strings while the resolver normalises | Resolution to an unexpected address | Depends on IDNA handling in the fetch library |
| Trailing dot hostname | `internal-host.` or a public name with a trailing dot | Exact-string host comparisons | Same host resolved, filter not matched | DNS treats the trailing dot as the root; string filters often miss it |
| 0.0.0.0 forms | `http://0.0.0.0/` or `http://0/` | Loopback lists that only contain 127.0.0.1 | Connection to local services on some stacks | On Linux, 0.0.0.0 often routes to loopback services; on other stacks it fails fast |

### Filter bypass: DNS-based

| Variant | Mechanism | Defeats | Signal | Edge cases |
|---|---|---|---|---|
| Attacker-controlled domain resolving to internal IP | Your public hostname's A record points at 127.0.0.1 or an RFC 1918 address | Filters that only reject literal internal IPs in the input | Server fetches your hostname and reaches the internal address | Some resolvers and libraries apply DNS-rebinding protections or filter private answers |
| DNS rebinding (TOCTOU) | First resolution returns a public IP that passes validation; the fetch re-resolves and receives an internal IP | Validate-then-fetch designs that resolve twice | Callback for the validation-style request, then internal access on the fetch | Requires low TTLs and a resolver that honours them; caching resolvers can break the timing |
| Public domain with internal CNAME | A public name CNAMEs into an internal hostname | Hostname allowlists that do not inspect the resolution chain | Fetch lands on the internal target | Internal names must be known or guessable |
| Wildcard DNS services | Public wildcard DNS that maps encoded IPs to addresses | One-off blocklists | Resolution to the encoded target | Treat third-party wildcard services as infrastructure, not scope; prefer your own domain |
| Localhost name variants | `localhost`, subdomains of localhost-style TLDs, or OS-specific names | Blocklists containing only `127.0.0.1` | Fetch reaches loopback by name | Resolver search domains can make short names resolve unexpectedly |

### Filter bypass: redirects and parser differentials

| Variant | Mechanism | Defeats | Signal | Edge cases |
|---|---|---|---|---|
| Open redirect on an allowed host | An allowed, trusted host redirects to an internal address; the fetcher follows without revalidation | Allowlist-on-input designs | Internal response or timing oracle confirms the second hop | Some clients cap redirect counts or strip cross-host redirects |
| Attacker server 30x | Your listener answers 301/302/307 to the internal target | Same as above | Initial callback logged; internal effect observed | 307/308 preserve method and body, which matters for webhook SSRF |
| Redirect loop to file or gopher-style schemes | Redirect to a non-HTTP scheme | Scheme checks done only on the initial URL | Behaviour change or error indicating the scheme was attempted | Most modern libraries refuse cross-scheme redirects; older stacks and curl-based fetchers may not |
| URL parser differential | Validator and fetcher parse the same string differently (backslashes, whitespace, control characters, embedded credentials) | Any split validate/fetch architecture | Validator logs an allowed host; fetcher connects elsewhere | Test tab, newline, and backslash forms: `http://allowed\` style inputs and whitespace-prefixed hosts |
| 0x09 / 0x0a injection in host | Tab or newline characters inside the URL | String-matching filters | Parser trims or splits at the control character | WHATWG URL parsers strip tabs and newlines; server-side parsers may too — or may not |
| Port confusion | Allowed host with an unexpected port, or default-port elision tricks | Host-only allowlists that ignore the port | Connection to an admin port on an allowed host | An allowlisted host running internal services on high ports is a common real-world failure |

### Protocol and scheme abuse

| Scheme / trick | Where it appears | Proof-level use | Cautions |
|---|---|---|---|
| `file://` | URL fetchers built on curl or permissive libraries | Read a harmless known file (for example, a world-readable version file) to prove local file access | Do not read credential files; stop at the agreed proof file |
| `gopher://` | Legacy curl-based fetchers | Historically used to speak raw TCP to internal services | Destructive potential is high; in modern engagements, note support only if the scheme is accepted, and do not weaponise it without explicit scope |
| `dict://` | curl-based fetchers | Banner-grab internal services with a minimal query | Low impact proof of raw TCP reachability |
| `http://` to non-standard ports | Any fetcher without a port allowlist | Reach internal admin panels, dashboards, and debug endpoints | Stay inside scoped port ranges |
| DNS-only exfiltration channel | Blind SSRF with no HTTP return | Encode a marker (never real data) in subdomain labels to confirm resolution | Only your own tokens in labels; never encode target data |

### Internal target catalogue

| Target | Typical location | What its reachability proves |
|---|---|---|
| Cloud metadata | 169.254.169.254 or provider address | Cloud identity and potentially credential exposure |
| Application admin panels | Loopback or internal hostnames, high ports | Administrative surface reachable without perimeter auth |
| Elasticsearch / OpenSearch | Port 9200 | Unauthenticated data-store access on many default installs |
| Redis | Port 6379 | Unauthenticated in-memory store; SSRF alone usually proves reachability via timing or wrapper protocols only |
| Docker API | Port 2375 (HTTP) or the local socket via file access | Container control plane exposure |
| Kubernetes kubelet | Ports 10250 / 10255 | Pod enumeration and, on 10250 with auth gaps, command execution potential — report, do not execute |
| Internal CI / build servers | Internal hostnames, ports 8080 / 8000 | Source and secret exposure risk |
| Consul / etcd | Ports 8500 / 2379 | Service registry and configuration read potential |
| Actuator / debug endpoints | `/actuator`, `/env`-style paths on the app itself via loopback | Configuration disclosure that is often restricted to internal callers |
| Link-local and cloud-internal services | 169.254.0.0/16 neighbours | Provider-internal surface beyond the metadata address itself |

### Oracle building for blind and partial SSRF

| Signal | Open port | Closed port | Filtered / unroutable |
|---|---|---|---|
| Response time | Fast, consistent | Fast refusal | Long timeout, often the full client timeout |
| Error message | Application-level error or fetched content | "Connection refused" style text | "Timeout" style text or a generic failure |
| Response length | Distinct baseline | Distinct, shorter | Generic error page length |
| HTTP status from the app | Often 200 with content or a proxy-style error | Frequently 502/500 with one message | 504-style or delayed 500 |
| Callback behaviour | Full HTTP request with headers | No callback | DNS-only or no callback |

Method: take at least five samples per state, use medians rather than single measurements, and confirm the oracle against targets whose state you already know before trusting it against unknown ports.

### Fetcher library behaviour

The HTTP library behind the feature decides which tricks are even possible. Identify it from error strings, User-Agent headers in callbacks, and default behaviours, then target your bypass set accordingly.

| Library / stack | Tells | Notable behaviour for SSRF testing |
|---|---|---|
| curl (any language binding) | `curl` User-Agent fragments, verbose error text | Accepts many schemes (`file`, `gopher`, `dict`), integer IP forms, and follows redirects only when configured; scheme tests are worthwhile |
| Python `requests` / `urllib3` | `python-requests/x.y` User-Agent | WHATWG-adjacent parsing via `urllib.parse`; no `file://` support; DNS handled by the OS resolver, so rebinding depends on resolver caching |
| Python `urllib` | Generic errors, `Python-urllib` User-Agent | Follows redirects by default for HTTP; scheme handling differs from `requests` |
| Java `HttpURLConnection` | `Java/x.y` User-Agent | Follows same-protocol redirects only; historically permissive about unusual host forms |
| Java Apache HttpClient | Configurable User-Agent, detailed exceptions | Redirect and DNS behaviour is configuration-driven; `InetAddress` resolution may cache aggressively |
| Node.js `fetch` / `undici` | `node` User-Agent, WHATWG URL errors | Strict WHATWG parsing strips tabs/newlines and normalises hosts; integer IPs normalised; no non-HTTP schemes |
| Node.js legacy `http`/`request` | Older User-Agents | Looser parsing than undici; parser differentials against modern validators are common in mixed stacks |
| Go `net/http` | `Go-http-client/1.1` User-Agent | Follows up to 10 redirects by default in `Client.Get`; strict about some URL forms, permissive about others; DNS via the Go resolver unless cgo is used |
| Ruby `Net::HTTP` / `open-uri` | `Ruby` User-Agent | `open-uri` historically allowed scheme surprises; redirect handling varies by wrapper |
| PHP `file_get_contents` / curl | PHP error text, wrapper errors | Stream wrappers may allow `file://`, `php://`-adjacent tricks, and `expect`-style wrappers on old builds; test scheme acceptance explicitly |
| Headless Chrome (PDF/screenshot) | Browser User-Agent in callbacks, screenshot/PDF output | Reaches loopback like any browser; page JavaScript can issue further internal requests; `file://` depends on launch flags |

### Internal hostname discovery

| Source | What it yields |
|---|---|
| TLS certificate transparency and SANs on internal-facing certificates | Internal hostnames sharing a certificate with a public service |
| DNS zone data exposed through the SSRF itself (fetching internal DNS over HTTP proxies or misconfigured resolvers) | Zone contents and naming conventions |
| Error pages, stack traces, and debug output from the application | Internal hostnames, IPs, and service names in connection strings |
| `Host` header experiments against the server's own IP | Virtual hosts the server answers for |
| Common-name guessing (`admin`, `api-internal`, `db`, `jenkins`, `gitlab`, `vault`, environment prefixes) | Candidate names to test through the oracle, in small numbers |
| Cloud metadata hostname and network fields | The instance's own internal names and subnet neighbours |
| JavaScript bundles and mobile app resources shipped to clients | Hardcoded internal or staging API hosts |

### Second-order and stored SSRF triggers

| Trigger pattern | Where the fetch fires | Testing note |
|---|---|---|
| Profile or organisation avatar URL saved, fetched on render | Every page view that renders the avatar | Set the URL, then browse as another test user to observe the callback's source and timing |
| Document or feed import processed by a queue worker | Background worker, possibly in a different network segment than the web tier | Allow queue latency before concluding no fetch occurs; workers often have broader egress |
| Webhook test button vs. saved webhook | Immediate test call, then real event deliveries | Test both; the delivery path may use a different client configuration than the test path |
| Scheduled report or export generation | Cron-driven job | Create the object and wait for the schedule; correlate callbacks with job timestamps |
| Thumbnail generation on media upload | Media-processing service | The processor may run in a separate, more privileged environment; identify it from callback User-Agent |
| Link preview in chat, comments, or tickets | Preview service on message post or on first view | Editing a message may or may not re-trigger the fetch; test create and edit paths separately |

### Allowlist validation testing

When the target claims an allowlist, test its edges rather than its centre:

| Edge case | Test | Failure it exposes |
|---|---|---|
| Subdomain matching | `allowed.example` vs. `evil-allowed.example` vs. `allowed.example.attacker-domain` | Suffix matching without a dot boundary |
| Userinfo confusion | `https://allowed.example@internal/` | Parser reads the wrong host component |
| Port handling | Allowed host on a non-standard port | Host checked, port ignored |
| Scheme handling | `http` vs. `https` vs. scheme-relative forms | Only one scheme validated |
| Case and encoding | Mixed-case hosts, percent-encoded host characters, Unicode normalisation | String comparison done before normalisation |
| Redirect exit | Allowed URL that redirects off-list | No revalidation on redirect hops |
| DNS exit | Allowed hostname whose record you influence or that CNAMEs elsewhere | Validation on the name, not the resolved address |
| Path-only checks | Inputs validated as relative paths that become absolute URLs downstream | Confusion between path and URL handling in different components |

### Cloud metadata — deep treatment per provider

AWS EC2 Instance Metadata Service (IMDS):
- Address: 169.254.169.254 (link-local); on IPv6-enabled Nitro instances also fd00:ec2::254.
- IMDSv1: plain GETs, no token, no header. Any SSRF that can issue a GET to the address can read it.
- IMDSv2: session-oriented. A PUT to /latest/api/token with the X-aws-ec2-metadata-token-ttl-seconds header returns a token (TTL up to 6 hours); GETs then carry X-aws-ec2-metadata-token.
  - Documented AWS behaviour that matters for SSRF: PUT requests carrying an X-Forwarded-For header are rejected, and the default response hop limit is 1, which is specifically designed so forwarded and container-proxied requests cannot reach it.
  - SSRF consequence: a URL-only fetcher that cannot set methods or headers cannot complete IMDSv2. A fetcher that allows header control, or a webhook system that lets users define headers, must be retested against IMDSv2 explicitly — "we enabled IMDSv2" is not a complete answer for header-capable fetchers.
- High-value paths for proof discipline:
  - Identity proof: instance-id, placement/region, iam/info.
  - Role name: iam/security-credentials/ returns the role name; the role-name path is the proof boundary in this skill.
  - User data: user-data can contain bootstrap secrets; treat as sensitive data under the data limits, not as a proof target.
- ECS task metadata is a different endpoint family: task containers receive a credentials-relative URI via the AWS_CONTAINER_CREDENTIALS_RELATIVE_URI environment variable pointing at 169.254.170.2. An SSRF or file-read primitive inside a task can expose task-role credentials even where EC2 IMDS is hardened; container estates need both endpoints assessed.
- EKS: pods can reach the node IMDS unless blocked; the Kubernetes service-account token path is the other ambient credential. Both belong in a container-estate SSRF assessment.

Google Cloud metadata server:
- Address: metadata.google.internal (resolves to 169.254.169.254).
- Requires the request header Metadata-Flavor: Google on metadata requests; responses carry the same header, a design intended to defeat plain SSRF.
- Legacy endpoints (v1beta1) historically did not require the header; they were deprecated and shut down by Google — flag any methodology that relies on them as outdated.
- Proof path: instance/id, instance/zone, project/project-id.
- Service-account token path: instance/service-accounts/default/token returns an OAuth2 access token — credential material under this skill's data limits.
- Header-capable fetchers, and fetchers whose libraries add the flavor header automatically for this host, defeat the header gate; test, do not assume.

Microsoft Azure Instance Metadata Service:
- Address: 169.254.169.254 with paths under /metadata/instance and an api-version query parameter.
- Requires the header Metadata: true.
- Managed identity token path: /metadata/identity/oauth2/token with resource and client/object/principal identifiers — credential material under data limits.
- Proof path: the compute object (name, location, resource group) at identity level.

Oracle Cloud Infrastructure:
- v1 paths under /opc/v1/ historically required no special header; v2 under /opc/v2/ uses a Bearer authorization flow bootstrapped from instance identity certificates.
- Test both families; version confusion is a real assessment error.

Other providers and platforms:
- Alibaba Cloud: 100.100.100.200 — the standing counterexample to blocklists that contain only 169.254.169.254. A token mode (PUT to obtain a token, analogous to IMDSv2) exists and should be tested the same way.
- DigitalOcean: /metadata/v1/ tree on 169.254.169.254, no header gate; user-data exposure is the sensitive path.
- Hetzner Cloud: single-document metadata and user-data endpoints on 169.254.169.254.
- OpenStack: /openstack/latest/meta_data.json; also the config-drive alternative, which is not network-reachable and therefore not an SSRF target.
- Vultr, Linode (Akamai), and smaller providers each publish their own metadata layouts on link-local addresses; enumerate the provider from evidence before probing rather than spraying every layout.

Metadata defence matrix:

| Control | AWS | GCP | Azure | Effect on SSRF |
|---|---|---|---|---|
| Token/header gate | IMDSv2 required | Metadata-Flavor header | Metadata: true header | Blocks URL-only fetchers; not header-capable ones |
| Hop limit / forwarding rejection | IMDS hop limit 1; X-Forwarded-For PUT rejection | Network-level controls | Network-level controls | Blocks proxy-forwarded and many container paths |
| Workload identity scoping | Least-privilege IAM role | Least-privilege service account | Least-privilege managed identity | Caps the value of a successful theft |
| Network block | Security groups cannot filter IMDS on the host itself; use host firewall, metadata concealment proxies, or egress rules | VPC firewall and metadata concealment patterns | NSG and host rules | Must be implemented at a layer that actually sees the traffic — a common failed control |
| Disable when unused | http_endpoint disabled | OS Login / metadata disablement per instance | Endpoint disablement options | The strongest control where the workload needs no metadata |

### DNS rebinding — deep treatment

| Element | Substance |
|---|---|
| Precondition | The application resolves the hostname at validation time and again at connection time (two resolutions), or validates one component's resolution while another component fetches |
| Attacker infrastructure | An authoritative DNS server for a controlled domain that answers with a public address first and an internal address on the subsequent query, with TTL 0 or near-0 |
| Resolver caching failure mode | If any resolver in the chain caches the first answer beyond the TTL, or the client library pins the first resolution, the attack fails — a failed rebinding attempt does not prove the design is safe, only that this chain cached |
| Library pinning behaviour | Some HTTP clients resolve once and connect to the validated address (safe pattern); others re-resolve per redirect hop, reopening the gap on every hop |
| Redirect-rebinding hybrid | Each redirect hop re-resolves; a hostname that alternates answers can be public for the validated hop and internal for the next |
| IPv6 dimension | Alternating A and AAAA answers can steer a dual-stack fetcher to an IPv6 internal target even when the IPv4 answer was validated |
| Defence that actually closes it | Resolve once, validate every returned address, connect to the validated address, and verify TLS against the original hostname (the OWASP SSRF Prevention Cheat Sheet pattern); plus egress filtering as the backstop |
| Testing discipline | Use your own domain and authoritative server; log every query with timestamps so the report can show the two resolutions and their answers; third-party wildcard rebinding services are acceptable lab infrastructure only when scope permits third-party involvement |

### Parser differentials — expanded matrix

The validator and the fetcher are different parsers in most real stacks (a framework URL class validates; a native client, curl, or a browser engine fetches). Every row is a documented differential class; applicability is library-specific and must be proven per target.

| Differential | Validator commonly sees | Fetcher commonly does | Where documented |
|---|---|---|---|
| Backslash as separator | A path character on an allowed host | Treats backslash as a host delimiter (WHATWG parsers do this for special schemes) | WHATWG URL Standard; PortSwigger URL-parsing research |
| Tab and newline stripping | Rejects or string-matches the raw value | WHATWG parsers strip ASCII tab and newline anywhere in the URL | WHATWG URL Standard |
| Leading control characters and spaces (C0 trim) | String comparison on the untrimmed value | Trims leading C0 controls and spaces before parsing | WHATWG URL Standard |
| Userinfo with encoded characters | Splits on the first @ literally | Percent-decodes userinfo, changing where the host begins | Library-specific; test the exact bytes |
| Fragment in the validated string | Includes the fragment in host matching in hand-rolled checks | Fragments are never sent and terminate the authority in some naive splits | Hand-rolled validator failure class in HackTricks and PayloadsAllTheThings SSRF chapters |
| Scheme-relative and scheme-less inputs | Assumes http on an allowed host | Interprets //host as a new authority | Common in home-grown normalizers |
| Mixed-case and trailing-dot hosts | Exact string compare | DNS is case-insensitive; trailing dot is the root | DNS standards behaviour |
| Non-decimal IP notations | Dotted-quad regex | inet_aton-style parsers accept decimal, hex, octal, and shortened forms; WHATWG parsers accept and normalize them too | WHATWG URL Standard host parser; classic inet_aton semantics |
| Unicode hostnames and IDNA | Compares the Unicode string | Converts to punycode (or the reverse) before resolution | UTS-46 / IDNA processing differences |
| Port elision and default-port confusion | Compares host only | Connects to the stated port on the allowed host | Allowlist design flaw, catalogued in the allowlist section |
| URL in JSON/XML fields re-parsed downstream | Validates the field as a string | A second component parses it as a URL with a different library | Second-order SSRF pattern; see the second-order section |
| Redirect target parsing | Validates the first URL only | Parses each Location header with the fetcher's parser | Redirect revalidation gap |

### Protocol smuggling via gopher and dict — documented treatment

Scope honesty first: gopher and dict support exists almost exclusively in curl-based fetchers (libcurl supports both) and in legacy stacks. Modern HTTP clients (Go net/http, Node undici, Python requests) do not speak gopher at all. Testing for scheme acceptance is cheap; claiming smuggling requires an accepting fetcher plus a reachable internal TCP service.

| Scheme | Documented capability | Realistic internal targets in the literature | Constraints |
|---|---|---|---|
| gopher:// | libcurl sends the URL path (after the item-type character) as a raw byte stream to the target host and port, enabling crafted protocol conversations | The public research corpus (Orange Tsai's SSRF research and the widely cited "A New Era of SSRF" Black Hat USA 2017 work) demonstrated gopher-crafted requests against Redis, FastCGI, and SMTP-class services in lab and real targets | The first byte after the port is the gopher selector and is consumed; payloads must account for it. CRLF control is what makes protocol shaping possible. In engagements: demonstrate scheme acceptance and a harmless banner interaction only, unless scope explicitly authorizes more |
| dict:// | libcurl sends a dictionary-protocol query; against arbitrary ports it effectively sends a single line and returns the response line | Banner grabbing and service fingerprinting of internal TCP services | One line only; it is a fingerprinting primitive, not a general smuggling channel |
| ftp:// | Active/passive FTP semantics can make the server connect to attacker-influenced addresses and ports (the classic FTP bounce pattern, RFC 2577 documents the bounce attack) | Internal port reachability through FTP PORT behaviour in permissive clients | Modern clients default to passive mode and restrict PORT; applicability is legacy |
| file:// | Local file read where the fetcher is curl or a wrapper-permitting runtime | Proof file only, per this skill's data limits | Not a network protocol; classify as local file disclosure through the fetch primitive |
| ldap://, ldaps:// | Some Java and directory-aware clients resolve LDAP URLs server-side | Directory reachability; overlaps with JNDI-class issues, which are their own vulnerability class and must not be conflated with SSRF | Name the class precisely in the report |
| jar:// and netdoc:// (Java) | Historical Java URL handler surface | File and archive reads in legacy Java fetchers | Legacy; verify the runtime before testing |

### SSRF in specific feature classes — deep treatment

Webhooks:
- Both directions exist: outbound webhooks (the server calls the user's URL) and webhook test/ping buttons, which often use a different, less-defended code path than production delivery.
- Signing secrets in headers (HMAC) mean the server will happily sign requests to internal targets; the signature proves origin to the receiver and is irrelevant to SSRF defence.
- Delivery workers run asynchronously with retry queues: a stored webhook URL fires repeatedly, from worker network segments, on a schedule — the second-order profile in this skill's table.
- Header customization features in webhook UIs are the bridge to header-gated metadata (IMDSv2, GCP, Azure): if users can set arbitrary headers on webhook deliveries, the header gates fall.

PDF and document renderers:
- Headless-Chromium renderers (print-to-PDF, screenshot services) fetch every subresource of the rendered page: images, stylesheets, iframes — each is an SSRF primitive with the renderer's network position, and page JavaScript can issue further requests.
- The renderer often runs with flags or in networks that reach loopback admin panels; file access depends on launch flags and must be tested, not assumed.
- Server-side converters in the wkhtmltopdf lineage have their own local-file and internal-reach history; identify the engine from output metadata (PDF producer fields) before choosing tests.
- SVG upload and rendering pipelines: an SVG is an XML document that can reference external resources (external entities in some processors, external references in image/use elements in others) — SSRF and XXE overlap here; test the processor's external-reference policy explicitly.

URL preview, unfurling, and oEmbed:
- Chat and collaboration unfurlers fetch on message post and cache the result; the fetch may be performed by a dedicated preview service with broad egress.
- oEmbed discovery follows links in the target page to provider endpoints, adding a redirect-like second hop that input validation never saw.
- Preview caches create a stored dimension: one user's malicious URL can be fetched repeatedly for every viewer until cache expiry.

Image and media proxies:
- Resizing proxies (imgix-style self-hosted resizers, thumbnail workers) fetch the origin image server-side and often follow redirects and accept unusual content types.
- Content-Type confusion in the proxy response can convert an SSRF into stored content serving; classify each effect separately.

Feed readers and import jobs:
- RSS/Atom import re-fetches on a schedule from a worker; feed XML can also carry the URLs of enclosures that are fetched in turn (a second hop inside the document).
- OPML and CSV imports carry URL lists in bulk; validation, if any, is often applied to the import endpoint and not to each row's fetch.

SSO, OIDC, and SAML flows:
- OIDC discovery URLs, JWKS URIs, and SAML metadata URLs are server-fetched by design; tenant-controlled issuer configuration is an SSRF surface in multi-tenant identity integrations.
- The fetched documents contain further URLs that are fetched in turn (JWKS URI from discovery), a built-in two-hop chain.

AI and agent tooling (current surface):
- LLM-agent URL-fetch tools, browsing features, and retrieval pipelines fetch user-influenced URLs from cloud-hosted workers with workload identities attached.
- Public threat reporting in 2026 (Amazon MadPot decoy research) documented automated agents using SSRF through URL-fetch features of exposed AI applications to reach cloud metadata (ATT&CK T1552.005) — this feature class is now a primary SSRF surface, not an exotic one.
- Test agent fetch tools exactly like webhooks: callback first, metadata second, defence matrix third.

### Internal service fingerprinting — deep treatment

| Signal source | What it yields | Discipline |
|---|---|---|
| Error strings from the fetcher | Library identity, DNS failure versus connect failure versus TLS failure distinctions | Record verbatim; these strings are the oracle's vocabulary |
| Timing distributions | Open versus closed versus filtered discrimination; occasionally service identity (TLS handshake cost, banner delay) | Medians over at least five samples; report indeterminate results honestly |
| Response size classes in full/partial channels | Distinguishes login pages, health endpoints, and API roots by their stable sizes | Build a size catalogue only from confirmed services |
| TLS certificate details where the fetcher validates or reports them | Internal hostnames from SANs | Only where the channel actually exposes them |
| HTTP behaviour of the internal service (redirect targets, header order in proxied responses, status text) | Server product and sometimes version | One benign request per service; no administrative interaction |
| Callback-side fingerprinting of the fetcher itself | Egress IP ranges identify the cloud and region; User-Agent and header set identify the library and version family | This is fetcher fingerprinting; keep it separate from internal-service fingerprinting in the notes |

Fingerprinting limits:
- A timing oracle proves reachability classes, not service identity; do not promote a port guess to a named service without a content or behaviour signal.
- Internal services that rate-limit or tarpit distort timing; re-baseline when behaviour shifts mid-scan.
- Stop conditions from the scope record apply to internal probing first: fragile internal services are the most likely casualty of enthusiastic scanning.


### Blind SSRF detection — deep treatment

| Method | Mechanism | Strength | Weakness |
|---|---|---|---|
| Out-of-band DNS callback | The fetcher resolves a unique attacker subdomain | Proves server-side resolution; survives many egress restrictions because DNS egress is often open | Proves resolution only; a recursive resolver, not the server, may be the source of the query — correlate with HTTP where possible |
| Out-of-band HTTP callback | The fetcher completes an HTTP request to the listener | Proves a full fetch; yields egress IP, User-Agent, headers, method, and body shape | Blocked where HTTP egress is proxied but DNS is not, and vice versa — run both |
| Redirect-to-listener second hop | A public first hop redirects to a second unique listener URL | Proves redirect following and identifies per-hop behaviour | The second hop's token must differ from the first to attribute behaviour |
| Time-based inference | Internal targets that hang, refuse, or answer produce distinguishable total request times | Works with no callback infrastructure at all | Statistical; needs baselines, samples, and honest indeterminate calls |
| Error-based inference | The application surfaces different errors per target state | Often the richest blind channel in practice | Error text can be normalized by frameworks at any deploy; re-validate the oracle during the engagement |
| Response-size inference | Proxied or summarized responses differ in length by target | Stable for static internal pages | Useless against dynamic internal responses |
| Second-order observation | The fetched content influences a later, visible object (a preview image, a stored title, a thumbnail) | Converts blind fetches into visible evidence days later | Correlation discipline: unique tokens per stored object are mandatory |
| Provider-side corroboration | Cloud flow logs or metadata access logs the client can query | The strongest corroboration available for metadata reachability claims | Requires client cooperation and log retention; request it in the report when the channel is blind |

### Defence design — deep treatment

Allowlist design that survives review:
- Allowlist by business destination, not by syntax: enumerate the exact hosts (and where possible the exact URL patterns) a feature needs.
- Resolve the allowlisted host, validate every resolved address against private/link-local/reserved ranges, and connect to the validated address.
- For HTTPS, verify the certificate against the original hostname while connecting to the pinned address (SNI and Host from the original name).
- Revalidate on every redirect hop with the same procedure; cap hops; refuse scheme changes.
- Deny by default: credentials in URLs, non-standard ports, fragments in fetch URLs, and non-HTTP(S) schemes.
- Treat the allowlist as code: changes go through review, and the list is per-feature, not global — a webhook feature and an image proxy have different legitimate destinations.

Egress control design:
- Application servers should have no direct internet egress except through an egress proxy with its own destination allowlist.
- The proxy layer must block link-local and metadata addresses even for allowlisted hostnames that re-resolve (the proxy re-resolves; it must apply the same resolved-address validation).
- Container estates: block metadata at the node and namespace level (iptables rules, metadata concealment proxies, or cloud firewall rules that actually see pod traffic), and set IMDS hop limits to 1.
- Log egress with the initiating feature and user; SSRF detection in production is primarily an egress-log discipline.

Detection engineering for SSRF:

| Detection surface | Signal | Reliability note |
|---|---|---|
| Egress proxy and firewall logs | Application servers connecting to link-local, RFC 1918, or unusual external destinations | The highest-value production detection; requires the egress discipline above to exist |
| Cloud provider logs | Metadata access from unexpected workloads; IMDSv1 usage where v2 is the standard | Providers expose metadata-access and flow logging; alerting on IMDSv1 calls is a documented AWS detection pattern |
| Application logs | Fetch features receiving IP-literal URLs, non-standard ports, or URLs with userinfo | Cheap to implement; catches unsophisticated attempts and misconfigurations |
| WAF inspection | Requests whose parameters contain internal addresses or metadata paths | Blind to stored/second-order fetches and to DNS-name-based internal targeting |
| Canary internal endpoints | Honeypot internal services or canary metadata-style endpoints that alert on any access | Any hit is high-signal because no legitimate path reaches them |
| DNS query logging | Application resolvers querying attacker-shaped or rebinding-shaped domains (very low TTLs, alternating answers) | Rebinding detection lives here, not in HTTP logs |

### SSRF via adjacent primitives

| Primitive | Relationship to SSRF | Classification rule |
|---|---|---|
| XXE (CWE-611) | External entities make the XML parser fetch internal and file URLs | Report XXE as the root cause with SSRF effects enumerated; the fix is parser configuration, not URL validation |
| Open redirect on the target itself | A client redirect is not SSRF; it becomes one when a server-side fetcher follows it | Classify by who fetches |
| CRLF injection in fetch parameters | Injected headers can change the server-side request's shape or target headers (including metadata headers) | A distinct injection class that can unlock header-gated metadata; report both classes with the dependency stated |
| HTTP request smuggling adjacency | A fetcher that reuses connections to internal services can be influenced by smuggled content in shared-connection scenarios | Rare and architecture-specific; claim only with demonstrated connection reuse |
| GraphQL and API aggregation layers | Resolver-level fetching of URLs stored in data (BFF patterns) moves the fetch into the API tier | Inventory resolver fetches like any other fetch feature |
| Server-side template and report engines with include/import of URLs | Template includes that resolve URLs are fetch primitives | Overlaps SSTI; classify by which primitive the tester controlled |

### Severity calibration notes

- Full-response SSRF to IMDSv1 with a broadly privileged role is the critical case, and it is critical because of the role, not the fetch alone.
  - Record the role's privilege level from the client's evidence; an SSRF to a metadata endpoint whose role can do nothing is a lesser finding.
- Blind SSRF that reaches only the public internet is a low finding on its own; its value is as a precondition.
- Blind SSRF with a validated internal port oracle is a meaningful internal-network exposure finding even with no content read.
- SSRF that reaches an internal service but is stopped by that service's authentication is reachability evidence; report the auth control as holding and the network assumption as broken.
- Header-gated metadata that resists a URL-only fetcher is a control success to record in the same report as the SSRF finding — both facts matter to the client's fix plan.
- A fix that blocks the metadata address but leaves internal reachability is a partial fix; retest reports should say exactly which layers closed and which remain open.

### Per-phase tester checklists (field expansion)

Phase 1 expansion — inventory completeness:
- [ ] Webhook test path and production delivery path are separate candidates.
- [ ] Asynchronous and scheduled fetchers are inventoried with their trigger conditions.
- [ ] Identity-integration URLs (OIDC discovery, JWKS, SAML metadata) are inventoried.
- [ ] Document pipelines (PDF, SVG, image resize, archive extraction with remote references) are inventoried.
- [ ] AI/agent fetch tools and browsing features are inventoried where the product has them.
- [ ] Every candidate records: endpoint, parameter, auth required, fetcher identity if known, response channel guess.

Phase 2 expansion — confirmation discipline:
- [ ] DNS and HTTP callbacks are both armed; a DNS-only result is recorded as resolution, not fetch.
- [ ] Callback source IP and User-Agent are compared against the tester's own client before any claim.
- [ ] Lazy triggers (view, export, schedule, approval) are exercised before a candidate is marked negative.
- [ ] One unique token exists per candidate per attempt class.

Phase 5 expansion — metadata discipline:
- [ ] Provider identification evidence is recorded before any metadata path is requested.
- [ ] Only identity paths are walked for proof; role name is the boundary.
- [ ] Header-gate behaviour is tested and recorded either way.
- [ ] ECS/EKS/container metadata surfaces are considered separately from instance metadata.
- [ ] No credential value is stored in notes; presence, type, and expiry only.

Phase 6 expansion — defence testing discipline:
- [ ] Each bypass family is tested with one variable changed at a time.
- [ ] Failed bypasses are logged with the same care as successful ones.
- [ ] Rebinding tests use tester-owned DNS with query logging.
- [ ] Redirect tests cover 301, 302, 303, 307, and 308 behaviour separately where method matters.
- [ ] The bypass matrix in the report names the control each attempt defeated or failed against.

### Historical notes and outdated techniques (flagged)

| Technique or claim | Status | Note |
|---|---|---|
| GCP legacy metadata endpoints without the flavor header | Outdated | The v1beta1 endpoints that skipped the header requirement were deprecated and shut down by Google; current testing assumes the header gate |
| FTP bounce as a general port-scanning primitive | Largely outdated | RFC 2577 documented the bounce and modern clients restrict PORT-based behaviour; legacy stacks only |
| gopher smuggling against modern HTTP clients | Not applicable, often mis-claimed | Go, Node (undici), and Python requests never supported gopher; the class is real only for curl-based and legacy fetchers |
| "Block 169.254.169.254 and SSRF is fixed" | False, perennially | Alibaba's 100.100.100.200, internal RFC 1918 services, and DNS-name-based targeting all survive a single-address block |
| IMDSv1 as the default assumption | Changing | AWS now defaults new instances toward IMDSv2-required in many launch paths; test the actual configuration instead of assuming v1 |
| SSRF limited to URL parameters | Outdated framing | Stored, second-order, identity-integration, document-pipeline, and agent-tool fetches are now the larger share of real findings |

### Adversary grounding

How real actors have used this technique class, from public sources only:

| Actor / case | Documented SSRF use | Anchor |
|---|---|---|
| Capital One breach (2019) — individual actor, DOJ prosecution | An SSRF through a misconfigured web application firewall reached the EC2 metadata service, retrieved IAM role credentials, and those credentials were used to access S3 storage at scale (roughly 100 million US and 6 million Canadian records per court and company disclosures). This is the canonical public post-mortem that moved SSRF to a top-tier cloud risk | US DOJ indictment and Capital One disclosures (2019); the chain maps to ATT&CK T1190 (initial exploitation) and T1552.005 (Cloud Instance Metadata API) |
| Shopify bug bounty disclosure (public HackerOne report) | A researcher demonstrated SSRF in an export/image feature reaching the cloud metadata service of the hosting platform; the public report is a standard teaching example of metadata proof discipline and of why header gates matter on the affected platform | Public HackerOne disclosed report (Shopify programme) |
| TeamTNT (cloud-focused criminal group) | Public vendor research (Cado Security and others) documented TeamTNT campaigns harvesting cloud credentials from exposed metadata services and credential endpoints on compromised containers and hosts, then using them for cryptomining and lateral spread | Vendor TI reporting by Cado Security; ATT&CK T1552.005 describes the metadata credential technique the campaigns rely on |
| Automated agent campaigns against exposed AI applications (2026) | Amazon Threat Intelligence's MadPot decoy research documented autonomous agents using SSRF through URL-fetch features of exposed AI applications (LiteLLM, Dify-class targets) to reach cloud metadata and steal provider keys, alongside file-credential theft | Amazon Threat Intelligence via The Hacker News reporting (November 2026); ATT&CK T1552.005 and T1552.001 in the campaign mapping |
| ARTEX / Storm-3358 activity (2026) | Sophos CTU reporting, surfaced in public detection content, described an agentic exploitation framework probing cloud metadata endpoints via SSRF as part of financial-sector web exploitation | Sophos CTU reporting as reflected in public detection publications (December 2026) |
| Generic ATT&CK framing | SSRF exploitation of a public-facing application is T1190; metadata credential theft is T1552.005, whose ATT&CK description explicitly names SSRF against a public-facing proxy as a route; follow-on cloud API abuse is T1078 (Valid Accounts: Cloud Accounts) when stolen role credentials are used | MITRE ATT&CK T1190, T1552.005, T1078 |

Grounding rules:
- The dominant real-world pattern is metadata-first: actors aim at workload identity, not at internal web pages. Defence priority in reports should follow that order.
- Most public SSRF cases are single-actor or automated, not named APT operations; this file does not inflate the record by attributing SSRF campaigns to APT groups where public reporting does not.
- Lab-only classes (gopher smuggling against modern clients, legacy metadata endpoints) are labelled outdated or inapplicable in this file and have no comparable current in-the-wild record.


### Finding write-up skeleton (field template)

Title:
- Class, endpoint, parameter, and proven reach — one line.
- Example shape: "Blind SSRF in webhook URL reaching EC2 metadata (IMDSv1), redirect-following fetcher".

Summary:
- One sentence naming the controlled input and the server-side fetch it drives.
- One sentence naming the response channel and how it was established.
- One sentence naming what was proven reachable, at the proof limit.

Evidence checklist for this finding:
- [ ] Raw triggering request, verbatim, with the payload parameter highlighted.
- [ ] Callback log entries with unique tokens, timestamps, source IPs, and User-Agents.
- [ ] Oracle baselines and sample counts, for partial and blind findings.
- [ ] Metadata identity evidence at the proof boundary (identity fields, role name).
- [ ] Bypass matrix: every family attempted, the exact payload class, and the result.
- [ ] Defence results: which controls held, recorded with the same prominence as failures.
- [ ] Test account, engagement reference, and timezone statement.

Root cause statement:
- Name the missing validation, the validate/fetch split, or the fetcher behaviour that enables the issue.
- Name the component that owns the fetch.
- State whether sibling features share the fetch component, from enumeration.

Impact statement:
- Proven: the destinations actually contacted and the data actually read, at the proof limit.
- Potential, labelled: the next steps an attacker could take (credential use, internal administration), never written as performed.
- Modifiers: metadata hardening state, role privilege level, egress controls present or absent.

Remediation statement:
- The allowlist or resolved-address validation change required.
- The metadata hardening required (IMDSv2-required, header gates, hop limit, disablement).
- The egress control required.
- The internal-service authentication note, where source-IP trust was part of the chain.

Retest statement:
- Date and tester.
- Original payload replayed: result.
- Every previously successful bypass replayed: result.
- Callback listener confirmed silent for blocked attempts.
- Layers verified separately: application validation, metadata configuration, egress rules.

### Retest matrix (fix validation)

| Original result | Retest must include | Pass condition |
|---|---|---|
| Direct metadata reachability (IMDSv1) | Direct path, redirect path, DNS-name path to the same address | All paths fail; IMDSv2-required confirmed at the instance level, not only in application behaviour |
| Redirect bypass | Every redirect status class that previously worked, plus a cross-scheme attempt | Each hop revalidated; cross-scheme refused |
| DNS rebinding success | The same rebinding domain and query pattern | The fetcher connects only to validated addresses; listener receives no internal effect |
| Parser differential success | The exact differential bytes, plus sibling differentials in the same family | Validator and fetcher agree on the destination, or the fetch is refused |
| Oracle-based internal reachability | The full scoped port set re-probed with fresh baselines | Oracle shows no internal discrimination; baselines re-validated |
| Header-gated metadata reached via header control | The header-setting path retested after the fix | User input can no longer set the gating header on server-side fetches |

### Glossary (working definitions used in this file)

- Fetcher: the HTTP client component that performs the server-side request.
- Response channel: how much of the fetch result the attacker can observe (full, partial, blind).
- Oracle: a repeatable observable difference that answers one yes/no question about an internal target.
- Rebinding: changing a hostname's resolved address between validation and connection.
- Parser differential: a disagreement between the validator's URL parse and the fetcher's URL parse of the same string.
- Proof limit: the agreed maximum data read to demonstrate impact (identity fields and role names for metadata).
- Second-order SSRF: a fetch triggered later or elsewhere from a stored value.
- Egress control: network-layer restriction on where application servers may connect, independent of application code.
- Metadata gate: the token or header requirement a provider places on metadata requests.
- Pinned resolution: connecting to the exact address that was validated, so DNS cannot change the destination afterwards.

### Environment and lab safety notes for SSRF testing

- Callback infrastructure must be tester-controlled and named in the scope record.
  - Unique, unguessable tokens per test case are mandatory; shared tokens invalidate attribution.
- Internal probing is throttled by default.
  - Fragile internal services are a stop-condition risk, not a throughput problem.
- Cloud credentials are never exercised beyond the written scope.
  - Presence, type, and expiry are the record; use is a separate authorization.
- Rebinding domains and redirect listeners are torn down or left harmless at engagement end.
  - A leftover rebinding domain answering internal addresses is a hazard to anyone who later registers or resolves it.
- All timestamps in evidence use one stated timezone.
  - Callback correlation across systems fails silently when timezones are mixed.


## Tooling

| Tool | Use in this skill |
|---|---|
| Terminal (bash/zsh) with `curl` | Quick manual probes, header inspection, timing measurements with `curl -w`, and scripted oracle sampling |
| `dig` / `nslookup` | Verify how hostnames resolve, test your rebinding setup, and confirm TTL behaviour |
| Burp Suite via Burp MCP | Intercept and replay candidate requests, fuzz parameters with controlled payload lists, capture exact request/response pairs for evidence, and drive Collaborator-style out-of-band checks where the bridge exposes them |
| Burp Collaborator or a self-hosted listener | Out-of-band DNS and HTTP callbacks that confirm blind SSRF and identify the fetching component |
| A controlled VPS or container with a logging HTTP server | Redirect chains, rebinding DNS answers, and custom response bodies that a stock collaborator cannot produce; a small Python `http.server`-based logger or netcat listener is enough |
| `python3` | One-off listeners, DNS servers for rebinding tests, and timing-oracle analysis scripts |
| Browser (manual) | Walking application features that trigger fetches, especially stored and second-order flows that only fire from real UI actions |
| Cloud CLIs (read-only commands only) | Only when scope authorizes credential validation: confirm a role name exists; never assume a harvested credential may be exercised |

Tooling notes:

- Keep every probe reproducible: save the exact request (method, URL, headers, body) for each result, not just a screenshot.
- Use unique, unguessable tokens per test case in callback URLs so hits cannot be confused with internet background noise or another test's traffic.
- Prefer your own listener infrastructure for redirect and rebinding work; stock out-of-band services cannot change DNS answers between lookups.
- Never point automated fuzzing at internal ranges at full speed. Throttle, and stop the moment responses suggest a fragile internal service.

## Evidence & reporting

Report each confirmed issue in Evidence -> Finding -> Path format.

### Evidence

- The exact request that triggers the fetch (raw HTTP from Burp Suite), with the payload parameter highlighted.
- The callback log entry: timestamp, source IP, User-Agent, and the unique token tying it to the request.
- The response showing internal content, metadata identity fields, or the oracle measurements (with sample counts) for partial and blind cases.
- The bypass matrix: each defence bypass attempted, the exact payload, and whether it succeeded.
- Timestamps in a single stated timezone, and the test account used.

### Finding

State, in plain language:

- The vulnerability class and the affected endpoint and parameter.
- The response channel (full, partial, blind) and how it was established.
- What was proven reachable: name the internal services and metadata paths actually contacted, distinguishing them from what is merely suspected.
- The severity rationale: network position gained, credentials exposed by name and type, and the realistic next step an attacker would take — labelled as potential impact, not performed action.
- Which defences were present, which held, and which failed, with the failing payload class named.

### Path

The attack path as an ordered chain, for example:

1. Attacker controls the `image_url` parameter of the profile import endpoint.
2. The application fetches the URL server-side without validating the resolved address.
3. A redirect from the attacker listener sends the fetcher to the cloud metadata address.
4. The metadata service returns instance identity and the attached role name.
5. (Potential, not performed) The role's temporary credentials would allow API access at the role's privilege level.

Also include remediation direction in the finding: allowlist destinations by resolved address, block link-local and private ranges at the fetch layer, require IMDSv2-style token flows, disable metadata access for workloads that do not need it, and enforce egress proxying for application servers.

## Defence notes

- Validate destinations by parsing the URL once with a strict parser, resolving the hostname, and checking the resolved address against a deny list covering loopback, RFC 1918, link-local (169.254.0.0/16), and cloud-specific metadata addresses such as 100.100.100.200 — then fetch using the validated address so DNS cannot change between check and use (pin the resolution, and verify TLS against the original hostname where HTTPS is used).
- Prefer allowlists over blocklists: enumerate the exact external hosts or domains a feature legitimately needs.
- Revalidate after every redirect, cap redirect counts, and refuse cross-scheme redirects.
- Restrict schemes to `http` and `https`; reject URLs containing credentials, fragments used for parser confusion, or non-standard ports unless the feature requires them.
- Require the metadata protections the provider offers: IMDSv2 on AWS, header checks on GCP and Azure, and metadata concealment or firewall rules where available. Set cloud metadata hop limits to 1 so containers and forwarded requests cannot reach it unintentionally.
- Give application servers an egress proxy with its own allowlist, so even a successful SSRF in application code cannot reach arbitrary internal addresses.
- Strip or ignore user-supplied headers that could satisfy metadata header requirements, and never let user input control arbitrary request headers on server-side fetches.
- Apply response-size and timeout limits to server-side fetches, and log outbound requests from application servers with the initiating user and feature for detection.
- Treat internal services as hostile-network services anyway: authenticate admin panels, bind debug endpoints to loopback with auth, and never rely on source-IP trust alone.

## Common mistakes

- Declaring SSRF from a DNS callback alone when the task requires proving HTTP fetch or internal reachability — a resolver lookup is weaker evidence than a full request; say exactly what the callback proves.
- Testing only `127.0.0.1` and missing `localhost`, IPv6 loopback, 0.0.0.0, and the provider metadata address.
- Assuming a 403 or an error page means the internal target was not reached; many internal services return errors to unauthenticated callers while still proving reachability.
- Forgetting redirects: reporting a filter as effective after testing direct URLs only, while the fetcher follows a 302 into the internal network.
- Resolving a hostname once during your own test and assuming the server resolves it the same way — server-side resolvers, search domains, and caches differ.
- Using a harvested cloud credential to explore the account when the scope only authorized proving the metadata pivot.
- Probing internal ranges at scanner speed and destabilising fragile internal services that were never designed for hostile traffic.
- Confusing client-side requests (your browser fetching the URL) with server-side fetches; always verify the callback's source.
- Treating IMDSv2, GCP, or Azure header requirements as proof the target is safe without testing whether the SSRF can control headers or use the token endpoint.
- Reporting potential impact (full cloud takeover) as demonstrated impact when only instance identity was read.
- Losing the link between payload and callback by reusing one token across many tests.

### Cloud metadata enforcement realities — IMDSv1 vs IMDSv2, Azure, and GCP compared

The header and token gates described earlier are not equivalent controls. They differ in what the fetcher must be able to do, in how the platform enforces them, and in which SSRF shapes they actually stop. Test the enforcement state, not the provider's marketing label.

AWS — IMDSv1 versus IMDSv2 enforcement:

| Property | IMDSv1 | IMDSv2 |
|---|---|---|
| Request shape | Plain `GET` to `http://169.254.169.254/latest/meta-data/<path>` | `PUT` to `http://169.254.169.254/latest/api/token`, then `GET` with the returned token |
| Required header | None | `X-aws-ec2-metadata-token-ttl-seconds` on the PUT (value 1 to 21600 seconds); `X-aws-ec2-metadata-token: <token>` on subsequent GETs |
| Response to a missing token when tokens are required | Not applicable | `401 Unauthorized` |
| Enforcement setting | Instance metadata options: `HttpTokens=optional` allows both v1 and v2 | `HttpTokens=required` rejects token-less requests; `HttpEndpoint=disabled` turns the service off entirely |
| Default posture | Still reachable wherever `HttpTokens=optional` is set, regardless of what the application team believes | Newer Amazon Linux 2023 images and several current console launch paths default toward v2-required, but existing instances keep the setting they were launched or modified with — verify per instance |
| Forwarding behaviour | A request forwarded through a proxy on the host can still reach it | Documented AWS behaviour: token PUTs carrying an `X-Forwarded-For` header are rejected, and the configurable response hop limit (default 1) drops metadata responses that would travel beyond the host, which is aimed at forwarded and container-proxied requests |
| What stops it as an SSRF target | Nothing at the protocol level; only network or application filtering | Any fetcher that cannot change method to PUT or cannot set a custom header — which is most URL-only SSRF, and no guarantee at all against header-capable fetchers, webhook header editors, or CRLF-style header injection |
| IPv6 form | Also exposed at `fd00:ec2::254` on IPv6-enabled Nitro instances where that endpoint is enabled | Same token flow over the IPv6 address; an IPv4-only blocklist does not cover it |

Practical consequences for testing:

- Record the actual instance metadata options when the client can supply them. "Runs on EC2" says nothing about whether v1 is live.
- A failed IMDSv2 token PUT through an SSRF proves only that this fetcher, in this configuration, could not complete the flow. Log the method and headers the fetcher was able to send before concluding the control held.
- Raising the hop limit to 2 is a documented requirement for many container workloads on EC2. Where that has been done, the container-path protection the default provides is intentionally traded away, and pod- or container-level SSRF must be retested rather than assumed blocked.
- ECS task metadata at `169.254.170.2` (reached through the relative URI in `AWS_CONTAINER_CREDENTIALS_RELATIVE_URI`) and the EKS pod identity paths are separate surfaces from EC2 IMDS. Hardening one does not harden the others.

Azure and GCP — how their gates differ from AWS and from each other:

| Property | AWS IMDSv2 | GCP metadata server | Azure IMDS |
|---|---|---|---|
| Base address | `169.254.169.254` | `metadata.google.internal` (resolves to `169.254.169.254`) | `169.254.169.254` |
| Gate mechanism | Session token obtained by PUT | Single static header check | Single static header check |
| Required header | `X-aws-ec2-metadata-token` after the token PUT | `Metadata-Flavor: Google` on the request; the server returns the same header on responses so callers can confirm they reached the real metadata server and not a proxy | `Metadata: true` on the request |
| Versioning in the request | Path-based (`/latest/`) | Path-based (`/computeMetadata/v1/`) | Mandatory `api-version` query parameter (for example `api-version=2021-02-01`); requests without a valid version are rejected |
| Effect of a missing gate | `401` when v2 is required; silent success when v1 is still allowed | Request rejected; the documented purpose of the header is that a plain URL fetch, which cannot set it, fails | `400` class rejection when the `Metadata: true` header is absent |
| Credential path shape | `iam/security-credentials/<role-name>` returns temporary credentials directly | `instance/service-accounts/default/token` returns an OAuth2 access token for the attached service account | `/metadata/identity/oauth2/token?api-version=2018-02-01&resource=<resource>` returns an access token for the managed identity; the `resource` parameter is required |
| Identity proof paths | `instance-id`, `placement/region`, `iam/info` | `instance/id`, `instance/zone`, `project/project-id` | The `compute` object under `/metadata/instance` (name, location, resource group) |
| Forwarding posture | Hop limit and `X-Forwarded-For` PUT rejection, as above | The metadata server is reachable only from the instance itself; on GKE, the GKE metadata server intercepts metadata requests from pods, serves workload-identity tokens, and blocks access to a documented set of sensitive node metadata paths | Azure documentation states IMDS is only available from within the VM, is not routable, and does not honour requests forwarded from another host; Azure also documents per-VM throttling of IMDS requests |
| SSRF shapes that defeat the gate | Header-capable fetchers, fetchers that can be made to issue the PUT, header injection in a fetch parameter | Header-capable fetchers, and any library or proxy that adds the flavor header automatically for this hostname | Header-capable fetchers; the gate is one well-known static header value, so any header control at all defeats it |

Tester notes on the differences:

- AWS is the only one of the three whose gate is a session flow. A fetcher that can set headers but is locked to `GET` still fails IMDSv2, while it passes the GCP and Azure gates. Report these as different control strengths, not as one "header-gated" bucket.
- On GCP, check both the instance tree and the project tree, and distinguish the numeric instance ID from identity claims. On GKE, record whether the response came from the GKE metadata server rather than the node metadata server; the blocked-path behaviour differs and is itself evidence.
- On Azure, always include a valid `api-version`. A rejection caused by a missing or expired `api-version` value is a versioning error, not evidence that the header gate or a network control held.
- On all three providers, user-data / custom metadata and credential paths are sensitive paths under this skill's data limits. Identity fields are the proof; token and credential bodies are recorded by presence, type, and expiry only.

### DNS rebinding — mechanics, TTL behaviour, and why attempts fail

Rebinding is a sequence, not a payload. The test only means something when every step is logged.

| Step | What happens | What to log |
|---|---|---|
| 1 | The tester registers a domain and runs its authoritative name server | Domain, authoritative server, and the answer policy (which query count or elapsed time flips the answer) |
| 2 | The application validates the URL: its validator resolves the name and receives a public address | The query as seen at the authoritative server: timestamp, resolver source address, query type (A or AAAA) |
| 3 | The public answer passes the validator's address checks | The exact answer and TTL served |
| 4 | The fetcher resolves the same name again to connect | The second query at the authoritative server, and the gap in milliseconds from the first |
| 5 | The authoritative server now answers with a loopback, RFC 1918, or link-local address and a very low TTL | The exact second answer and TTL served |
| 6 | The fetcher connects to the second answer without re-checking it | The internal effect: callback-side evidence, oracle change, or provider-side log the client supplies |

TTL and caching behaviour that decides whether the sequence can work:

| Layer | Documented / observed behaviour | Effect on a rebinding test |
|---|---|---|
| TTL 0 answers | Intended to mean "do not cache", but not every resolver or stub honours it literally; some enforce a minimum cache lifetime | The fetcher may reuse the first (public) answer and never issue the second query — the attack fails at the cache, not at a validation control |
| Low TTL (1–5 seconds) | More widely honoured than 0, but the flip must still land between validation and connection, which are often milliseconds apart | Answer-flipping by query count is more reliable in a lab than flipping by elapsed time |
| Recursive resolver cache (VPC resolver, corporate resolver, public resolvers such as the cloud VPC DNS at the VPC base address plus two, or `169.254.169.253` on AWS) | Serves the cached first answer to both the validator and the fetcher if they share the resolver | Shared-resolver architectures are the most common accidental defence; two queries at the authoritative server may never occur |
| Operating-system stub resolver and `nsswitch` order | Hosts-file entries, search domains, and local caches can answer before or instead of DNS | A name may never reach the authoritative server at all; check for a query before claiming the design resisted rebinding |
| Language-runtime caching | The JVM caches DNS answers according to `networkaddress.cache.ttl` (historically cache-forever under a security manager, otherwise a short default); Go's pure resolver does not cache, but cgo resolution defers to the OS; Python defers to the OS resolver | The same application behaves differently per runtime and per deployment flag — record the runtime before generalising a result |
| HTTP client behaviour | Clients that resolve once and dial the validated address close the gap entirely; clients that re-resolve per request or per redirect hop reopen it at each hop | Test rebinding separately on the direct fetch and on each redirect hop |
| Multiple-address answers | Returning the public and internal addresses together in one answer is a different technique from rebinding: selection order, not timing, decides the target | Do not report round-robin or multi-answer steering as rebinding; name the mechanism that actually occurred |
| Resolver rebinding protection | `dnsmasq`, Unbound, and several enterprise resolvers can strip private addresses from answers to public names | A stripped answer proves resolver-side protection, which is a real control — record which layer provided it |

Failure discipline:

- No second query at the authoritative server means the rebinding was never tested, whatever the application returned. Say so.
- A second query that received the internal answer, followed by no internal effect, points at connection-time revalidation or egress filtering — a genuine control success worth naming precisely.
- Rebinding tests use tester-owned domains and authoritative servers only. Third-party rebinding services mix other parties' infrastructure into the evidence and are not a substitute for query logs.

### Redirect-based filter bypass — mechanics by status code and fetcher policy

Input validation sees the first URL only. Everything after a redirect is the fetcher's policy decision, which is why redirect handling is tested as its own family.

| Status | Documented semantics | SSRF relevance |
|---|---|---|
| `301 Moved Permanently` | Permanent redirect; clients historically change a `POST` to a `GET` on the follow-up request | A webhook `POST` may arrive at the internal target as a bodyless `GET`; the internal effect, not the original method, is what to record |
| `302 Found` | Temporary redirect; the same historical `POST`-to-`GET` rewriting applies in browsers and many libraries | Same as 301 for method rewriting; do not assume the internal service saw the original body |
| `303 See Other` | Explicitly converts the follow-up request to `GET` (except for `HEAD`) | Useful to prove the fetcher follows into an internal `GET`-only endpoint cleanly |
| `307 Temporary Redirect` | Method and body must be preserved | The strongest webhook pivot: a signed or token-carrying `POST` body is re-sent to the redirect target |
| `308 Permanent Redirect` | Method and body must be preserved, permanent form of 307 | Same preservation as 307; support is less universal in older libraries, so a failure here is a library fact, not a control success |

Redirect bypass variants to test individually:

| Variant | Mechanism | What it defeats | Evidence required |
|---|---|---|---|
| Direct redirect to a literal internal address | Tester listener answers `30x` with `Location: http://169.254.169.254/...` or a loopback URL | Validate-first-URL-only designs | First-hop callback log plus the internal effect (oracle change, returned content, or client-side log) |
| Redirect to an internal hostname | `Location` names an internal host that was never in the user input | Both literal-IP blocklists and input host allowlists | Resolution evidence or internal effect naming the host |
| Open redirect on an allowlisted host | A trusted, allowlisted application endpoint redirects to an attacker-chosen target, and the fetcher follows it | Allowlist-on-input, because every hop starts from a trusted host | The allowlisted redirector URL and the final internal effect, shown as a chain |
| Chained redirects | Two or more hops, mixing an external hop with a final internal hop | Filters that revalidate only the first redirect, or that cap revalidation depth below the chain length | Per-hop logs with distinct tokens per hop |
| Scheme downgrade or change on redirect | `https` input redirects to `http`, or to a non-HTTP scheme | Scheme checks applied only to the initial URL | Fetcher behaviour on the second scheme, recorded without weaponising non-HTTP schemes beyond acceptance |
| Cross-host redirect with header carry-over | Some clients forward custom or authorization headers to the redirect target, others strip them on host change — behaviour is library-specific (for example, Go's client strips sensitive headers on some redirects, Python `requests` strips `Authorization` on host change) | Assumptions that internal services will not receive the fetcher's ambient headers — or the reverse assumption | The headers actually observed at a tester-controlled second hop; never assume carry-over in either direction |
| Relative and scheme-relative `Location` values | `Location: /path`, `Location: //other-host/path` | Hand-rolled redirect handlers that concatenate or mis-parse the target | The exact `Location` bytes and the URL the fetcher actually requested next |
| Redirect loop and hop-limit behaviour | Libraries cap hops differently (Go's default client stops after 10 redirects; WHATWG fetch specifies a 20-redirect limit; curl follows only with `-L` / `CURLOPT_FOLLOWLOCATION` and its own cap) | Nothing directly — but hop behaviour fingerprints the library and bounds how long a chain can be | The hop at which the fetcher stopped, used as fetcher fingerprint evidence |

Retest rule: after a fix, replay every status code that previously worked. A fetcher upgrade can change method-rewriting and header behaviour without any application code changing, so the redirect matrix belongs in regression evidence.

### Parser differentials — filter parser versus fetcher parser

A parser differential exists whenever the component that decides "is this URL allowed" and the component that opens the connection disagree about any component of the same string. The classes below are disagreements documented in the WHATWG URL Standard, in RFC 3986, or in the public behaviour of widely used libraries. Each must be proven against the target's actual pair of parsers; none is universal.

| Class | Filter-side reading | Fetcher-side reading | Notes on where the disagreement lives |
|---|---|---|---|
| Multiple `@` signs in the authority | Splits on the first `@`, treats everything after it as host | WHATWG parsing treats the last `@` as the userinfo delimiter; earlier `@` characters become part of the (percent-encoded) userinfo | The single most reliable userinfo differential family; log which host each side connected to or approved |
| No-slash and extra-slash forms (`http:host`, `http:///host`, `////host`) | RFC 3986-strict validators reject or normalise differently from lenient parsers | WHATWG parsers for special schemes accept missing or extra slashes and still extract a host | A validator that rejects the form outright is safe against it; a validator that "fixes it up" may fix it toward a different host than the fetcher reaches |
| Backslash before the authority end (`http://allowed\ @internal/` shapes and `http://allowed\@internal/`) | Treats `\` as an ordinary path or data character | WHATWG parsers treat `\` as a path separator equivalent to `/` for special schemes, which moves where the authority ends | Browser-grade fetchers and WHATWG-based validators usually agree; the gap opens when one side is a regex or a non-WHATWG library |
| Embedded tab, newline, and carriage return | String-matches the raw value, or rejects it | WHATWG parsers remove all ASCII tab and newline characters from the URL before parsing | Removal can join a split hostname back together after the filter has inspected the split form |
| Leading and trailing C0 controls and spaces | Compares the untrimmed string against the allowlist | WHATWG parsers strip leading and trailing C0 controls and spaces | A host that fails an exact-match allowlist in raw form can pass the fetcher as a clean internal host after trimming, and the reverse mismatch breaks naive blocklists |
| Percent-encoded host characters | Compares the encoded string literally | Some parsers percent-decode the host before resolution; WHATWG parsing rejects or normalises several encoded forms instead | Behaviour genuinely diverges by library version; record the exact bytes and the resolved address rather than naming a generic "encoding bypass" |
| Non-decimal IPv4 forms (`2130706433`, `0x7f000001`, `0177.0.0.1`, `127.1`) | Dotted-quad decimal regex only | WHATWG host parsing accepts and normalises decimal, hexadecimal, octal, and shortened IPv4 forms to a canonical address; `inet_aton`-family parsers do the same | Both sides may accept the form while only one side normalises it before comparison — the comparison must happen after normalisation to be sound |
| Out-of-range and overflowing components (ports above 65535, IPv4 parts above 255) | Accepts the string as a harmless name or number | Parsers differ: WHATWG parsing fails on a port above 65535 and on invalid IPv4, while other stacks wrap, truncate, or fall back to treating the host as a DNS name | A "failed parse" on one side and a "treat as hostname" fallback on the other is a differential even when no exotic encoding is involved |
| Fragment and query placement (`#` and `?` inside the authority region) | Includes the fragment in the host string it checks, or splits on `#` first | Fragments are never sent to a server and terminate components differently across parsers | Hand-rolled validators are the usual source; framework parsers rarely disagree here |
| Unicode number and letter forms in IPv4 (for example full-width or circled digits) | Compares the Unicode string | WHATWG IPv4 parsing accepts several non-ASCII digit forms after IDNA/Unicode processing in some implementations | Highly implementation-specific; include the exact code points in evidence when this class is claimed |
| IDNA / punycode asymmetry | Validates the Unicode form of a hostname | Resolves the punycode form, or the reverse | The validated string and the resolved string are different objects; allowlist entries must be stored in the same form the resolver uses |
| Scheme case and whitespace (`HtTp:`, leading spaces before the scheme) | Case-sensitive scheme allowlist on the raw string | Schemes are ASCII case-insensitive per RFC 3986, and lenient parsers trim before reading the scheme | A scheme check that can be stepped around by case alone indicates string matching, not parsing |
| URL stored and re-parsed downstream | Validates the field once, as a string, at write time | A different component (worker, renderer, another service) parses it later with a different library | This is the second-order form of the same flaw; the differential is between two parsers separated in time, not two parsers in one request |

Evidence discipline for this family: capture the raw input bytes, the validator's decision, and the address the fetcher actually connected to (from callback logs, egress logs, or the client). A differential claim without the connected address is a hypothesis.

### SSRF-to-internal-service chaining catalogue

A chain is a sequence where the SSRF is the first hop, not the whole finding. Each row states what the first hop proves, what a second hop would require, and where this skill's proof limit stops the chain.

| Chain | First hop (SSRF proves) | Second hop it enables | Proof-limit stop point |
|---|---|---|---|
| Metadata → workload identity | Read of identity paths on the metadata service | Use of the attached role / service account / managed identity against the provider API | Role or identity name and token presence, type, and expiry; credential use only under explicit written scope |
| SSRF → loopback admin panel of the same application | The application answers on loopback-only routes (debug, actuator-style, or internal admin) that the perimeter never exposes | Configuration disclosure, and on some stacks configuration change, through routes that trust loopback callers | Read of a non-sensitive internal route that proves the trust assumption; no configuration change |
| SSRF → unauthenticated search / datastore HTTP APIs (Elasticsearch/OpenSearch on 9200, Solr, CouchDB-class services) | Service answers HTTP on an internal port with no authentication | Index or document reads over plain HTTP, because these services speak HTTP natively and need no protocol smuggling | Service root or version response and index names; no document extraction beyond the agreed proof |
| SSRF → Docker API on 2375 | Daemon answers unauthenticated HTTP (the TLS-authenticated 2376 form is not this chain) | Container and image enumeration; container creation is the documented escalation | Container list or version response only; no container creation |
| SSRF → Kubernetes kubelet (10250, or the deprecated read-only 10255 where still present) | Kubelet answers on `/pods` or its health endpoints | Pod enumeration, which exposes namespaces, images, and mounted service-account names | Pod list or version evidence; no log or exec endpoints |
| SSRF → service registry / configuration store (Consul on 8500, etcd on 2379, Eureka-class registries) | Registry HTTP API answers without authentication | Service catalogue reads that map the internal estate, and configuration values that may include secrets | Catalogue or version response; configuration values recorded by key name, not by secret value |
| SSRF → internal CI server (Jenkins-class on 8080) | CI web UI or API answers from an internal address | Job and build metadata exposure; script-console style execution is the documented escalation on unauthenticated installs | Version or login-page evidence; no job creation or console use |
| SSRF → internal message or cache services via a smuggling-capable fetcher only (Redis on 6379, memcached on 11211) | Only reachable as a chain when the fetcher speaks a scheme that can shape raw TCP (see the gopher/dict treatment) or an HTTP-speaking proxy fronts the service | Protocol-level interaction that plain HTTP SSRF cannot perform | Scheme acceptance and a harmless banner-class interaction; with a plain HTTP fetcher, record reachability by oracle only and do not claim protocol access |
| SSRF → internal SMTP relay on 25 | Only via a smuggling-capable fetcher or an HTTP-to-mail gateway; plain HTTP cannot hold an SMTP conversation | Mail submission from a trusted internal source | Banner evidence only; no message submission without explicit scope |
| SSRF → cloud-internal neighbours beyond metadata | Other link-local or provider-internal addresses answer from the instance's position | Provider-specific internal services whose trust model assumes only the workload can reach them | One benign reachability proof per service, named individually in the report |
| SSRF → second internal application via stored value | A stored URL is fetched by a worker in a different, more privileged segment | The chain restarts from the worker's network position, with its own metadata and internal surface | Callback attribution to the worker (source address, User-Agent, timing) before any second-segment claim |
| SSRF → OIDC/JWKS or SAML metadata chain | The identity document at a controlled issuer URL is fetched | The endpoints named inside that document are fetched in turn, carrying the chain to addresses that never appeared in user input | The controlled document's fetch and one controlled second-hop fetch, both on tester infrastructure |

Chaining rules:

- Every hop is evidenced separately. A proven first hop plus a plausible second hop is a first-hop finding with labelled potential, not a chain.
- The stop point is set by the scope record before the chain is walked, not improvised at the interesting step.
- Where the second hop requires a different primitive (protocol smuggling, credential use, a write), that primitive needs its own authorization line.

### Blind SSRF — confirmation channels ranked by what they actually prove

Blind does not mean unprovable. It means the proof travels on a channel other than the application's response. Choose the channel by the claim it can support, and watch for the false positives each channel attracts.

| Channel | What a hit proves | What it does not prove | Common false positives / noise |
|---|---|---|---|
| DNS callback to a unique subdomain | Something in the target's resolution path looked up the name | That an HTTP fetch happened, or that the target server itself (rather than its recursive resolver) issued the query | Link scanners, mail and chat prefetchers, and security appliances that resolve URLs on sight; resolver prefetching |
| HTTP callback to a unique URL | A full server-side HTTP request: method, headers, User-Agent, egress source address, and any body shape | Anything about internal targets — this proves outbound fetching only | Corporate egress proxies and TLS-inspection devices can be the apparent source; the source address identifies the egress point, not necessarily the vulnerable host |
| HTTPS callback | The fetch plus TLS behaviour: SNI sent, certificate validation posture observable from handshake completion or failure | Content access on any other target | Middleboxes terminating TLS on the server's behalf |
| Per-hop redirect callbacks (distinct token per hop) | That the fetcher followed the redirect, and how many hops it took | The content of the final internal response | None significant, provided tokens are unique per hop and per test |
| DNS query log on a tester authoritative server (rebinding setup) | The number, order, timing, and answers of the target's resolutions | By itself, that the fetcher connected to the second answer | Shared recursive resolvers answering from cache, so the authoritative server sees fewer queries than the application made |
| Canary-token style URLs (unique generated tokens whose use alerts) | That the exact token URL was dereferenced by something | Which component dereferenced it, without corroborating source data | Token URLs pasted into scanners or shared documents firing outside the test |
| Timing oracle | A repeatable statistical difference between target states | Service identity or content | Network jitter, shared-host load, internal services that tarpit; mitigate with baselines and medians, and report indeterminate states |
| Error-message oracle | Whatever distinction the application's own error vocabulary encodes (refused versus timeout versus TLS failure) | Anything once a deploy normalises error text — revalidate mid-engagement | Framework error pages changing between environments (staging versus production) |
| Second-order visible effect (stored preview, title, thumbnail, or fetched-content field that later renders) | That the fetch happened and that at least the rendered fragment of the content was processed | Full content access; the render may be a lossy summary | Cache hits from another user's identical URL; correlate with unique tokens in the fetched content |
| Provider-side logs supplied by the client (VPC flow logs, metadata access logging, egress proxy logs) | The strongest available corroboration that a specific internal or metadata destination was contacted from the workload | Nothing about application intent — pair with the triggering request | Log delay and sampling; confirm the retention window before relying on absence of a log line |
| Internal canary endpoint (a client-planted internal URL that alerts on any access) | That something inside the network requested the canary, attributable by the unique token to the test | Reachability of any other internal service | Legitimate monitoring that polls the canary; plant canaries per-test, not permanently |

Confirmation discipline:

- Two independent channels agreeing (for example, an HTTP callback plus a provider-side egress log line with the same timestamp and token) support a confirmed blind finding. One channel supports a finding stated at that channel's strength.
- Absence of a callback is not absence of SSRF until lazy triggers, scheduled jobs, and alternate egress paths (DNS-only, proxy-only) have been exercised.
- Every channel's evidence is recorded with its unique token, timestamp in the stated timezone, and source address, so channels can be cross-correlated rather than merely collected.

## Self-check

Every named technique in this file is real and sourceable; nothing is invented for length.

- [ ] Authorization & scope gate completed and recorded before the first active probe.
- [ ] Every candidate fetch-triggering feature and parameter inventoried, including stored and second-order flows.
- [ ] Server-side fetching confirmed with a unique-token callback, and the callback source verified as the server, not my own client.
- [ ] Response channel classified (full, partial, blind) with evidence for the classification.
- [ ] Oracle built and validated against known-open and known-closed targets before use on unknown ports.
- [ ] Loopback, provider metadata address, and in-scope internal surface probed within the scope's network limits.
- [ ] Metadata proof limited to identity fields and role names unless written scope authorized more; no harvested credential used without explicit authorization.
- [ ] Bypass families tested one variable at a time: address representation, DNS, rebinding/TOCTOU, redirects, parser differentials, scheme and port tricks.
- [ ] Header-gated metadata (IMDSv2, GCP, Azure) tested for header control and token-flow reachability.
- [ ] Every proof captured as a raw request/response pair plus callback log with matching token and timestamp.
- [ ] Findings written in Evidence -> Finding -> Path format, with proven impact separated from potential impact.
- [ ] Defence results recorded honestly, including bypasses that failed.
- [ ] No destructive or state-changing request sent to any internal service.

## Sources & references

Authoritative references the expanded content is anchored to:

- OWASP Web Security Testing Guide (WSTG): WSTG-INPV-19 (Server-Side Request Forgery).
- OWASP Cheat Sheet Series: SSRF Prevention Cheat Sheet (resolved-address validation, allowlist design, DNS rebinding defence).
- OWASP Top 10: A10:2021 (SSRF as its own category) and its mapping into A01:2025 Broken Access Control; OWASP API Security Top 10 (SSRF).
- CWE-918 (Server-Side Request Forgery), CWE-441 (Unintended Proxy / Confused Deputy), CWE-611 (XXE).
- WHATWG URL Standard — host parsing, tab/newline stripping, C0 control trimming, and non-decimal IP normalization behind the parser-differential classes.
- Cloud provider documentation: AWS IMDS/IMDSv2 documentation (token flow, hop limit, X-Forwarded-For PUT rejection, ECS task metadata at 169.254.170.2); Google Cloud metadata server documentation (Metadata-Flavor header, legacy endpoint shutdown); Microsoft Azure IMDS documentation (Metadata header, managed identity token path); Oracle Cloud and Alibaba Cloud metadata documentation.
- Orange Tsai, "A New Era of SSRF" (Black Hat USA / DEF CON 2017) — parser differentials and protocol smuggling research; HackTricks and PayloadsAllTheThings SSRF chapters used as practitioner maps, cross-checked against the standards above.
- RFC 2577 (FTP Security Considerations — the bounce attack).
- MITRE ATT&CK: T1190 (Exploit Public-Facing Application), T1552.005 (Unsecured Credentials: Cloud Instance Metadata API), T1078 (Valid Accounts).
- Public post-mortems and disclosures: US DOJ indictment and Capital One disclosures for the 2019 breach; Shopify's public HackerOne SSRF disclosure; Cado Security research on TeamTNT cloud credential theft; Amazon Threat Intelligence MadPot research on automated agents abusing URL-fetch SSRF (2026, via The Hacker News); Sophos CTU ARTEX reporting (2026).

- Verified entry points: OWASP Server Side Request Forgery Prevention Cheat Sheet
  https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html
  · PortSwigger Web Security Academy, Server-side request forgery (SSRF)
  https://portswigger.net/web-security/ssrf · CWE-918: Server-Side Request Forgery (SSRF)
  https://cwe.mitre.org/data/definitions/918.html · CWE-441: Unintended Proxy or Intermediary
  (Confused Deputy) https://cwe.mitre.org/data/definitions/441.html · CWE-611: Improper Restriction
  of XML External Entity Reference https://cwe.mitre.org/data/definitions/611.html · WHATWG URL
  Standard https://url.spec.whatwg.org/ · AWS, Configure the instance metadata service
  https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html ·
  Google Cloud, About VM metadata https://cloud.google.com/compute/docs/metadata/overview ·
  Microsoft Learn, Azure Instance Metadata Service
  https://learn.microsoft.com/en-us/azure/virtual-machines/instance-metadata-service · MITRE ATT&CK
  T1552.005, Unsecured Credentials: Cloud Instance Metadata API
  https://attack.mitre.org/techniques/T1552/005/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-ssrf - server-side request forgery operator.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_ssrf.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py ssrf --help
```

Sinopsis: `usage: offensive_ssrf [-h] [--rhost RHOST] [--rport RPORT] [--path PATH] [--scan SCAN] [--aws] [--gopher {,redis,mysql,smtp}] [--min-len MIN_LEN] [--timeout TIMEOUT] [--evidence EVIDENCE] url`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py ssrf 'https://target.tld/item?id=1'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py ssrf --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--rhost RHOST` | host internal target |
| `--rport RPORT` | — |
| `--path PATH` | — |
| `--scan SCAN` | 21,22,80,3306,6379,8080-8090 |
| `--aws` | ambil kredensial IAM |
| `--gopher {,redis,mysql,smtp}` | — |
| `--min-len MIN_LEN` | — |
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
