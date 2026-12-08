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

This skill covers discovery of SSRF-prone parameters, confirmation with out-of-band callbacks, mapping reachable internal surface, cloud metadata pivots across the major providers, and the filter-bypass families used when a target has partial defences. All work stays at proof-of-concept level: demonstrate reachability and read the minimum data needed to prove impact, then stop and report.

## When to use

Use this skill when:

- An application accepts a URL, hostname, IP address, or resource path as input and fetches it server-side.
- Features exist for URL preview, link unfurling, image or avatar import from URL, PDF or screenshot generation from a page, webhooks, feed import, or file download from a remote location.
- An API accepts a callback URL, a redirect target, a `next` / `returnUrl` parameter that the server itself dereferences, or an XML/JSON field containing a URI.
- A scan or code review flags an outbound HTTP client call built from user-controlled input.
- You are assessing a cloud-hosted target and want to test whether the instance metadata service is reachable from application code.
- A target claims an SSRF fix (allowlist, blocklist, DNS check) and you are hired to validate that the fix holds.
- Error messages, timing differences, or response-size differences hint that the server fetches attacker-influenced addresses even though no content is returned.

Do not use this skill for unauthenticated internet-wide scanning, for testing systems outside the written scope, or for extracting real production secrets beyond the minimum proof described in the authorization section.

## Authorization & scope

Before any active step, record the following in your engagement notes. No probe leaves your machine until this gate is complete.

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

## Self-check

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
