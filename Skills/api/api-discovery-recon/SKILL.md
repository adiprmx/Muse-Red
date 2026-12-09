---
name: api-discovery-recon
description: Discover hidden API endpoints, recover OpenAPI and GraphQL schemas, and map versions, hosts, and parameters for authorized API security assessments.
---
# API Discovery & Recon

Map the real API surface — endpoints, schemas, versions, hosts, and parameters — before any deeper testing begins.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

> **The principle:** API testing fails most often at the map, not at the exploit.

If the inventory is incomplete, the best findings are never even attempted. Discovery builds that inventory from evidence, not guesses.

This skill covers passive and active discovery of REST and GraphQL APIs,
recovery of machine-readable specifications such as OpenAPI and GraphQL
SDL, and disciplined recording of every surface for later testing phases.

Core principles:

- Evidence over assumption: every endpoint in the inventory has a source.
- Passive before active: exhaust what is already observable first.
- One variable at a time: change host, path, method, or header in isolation.
- Reproducibility: another tester can replay every discovery step.
- Non-destructive by default: discovery uses reads, probes, and OPTIONS.
- Coverage is measurable: count hosts, versions, routes, and operations.
- Schemas are hypotheses: a recovered spec must be validated live.
- Differences matter: 401, 403, 404, and 405 each tell a different story.

A complete discovery phase produces:

- A host inventory: production, staging, regional, and legacy hosts.
- A base-path inventory: root, versioned prefixes, and tenant prefixes.
- An endpoint inventory: method, path template, auth state, and source.
- A parameter inventory: query, path, header, cookie, and body fields.
- A schema archive: OpenAPI documents, GraphQL SDL, example payloads.
- A technology note: framework, gateway, WAF, and error fingerprints.
- A list of unknowns: surfaces seen but not yet explained or reachable.

Discovery is not exploitation. Do not chain a discovered endpoint into
data extraction during recon. Record it, classify it, and hand it to the
appropriate testing phase.

## When to use

Use this skill when:

- Starting any API assessment with an incomplete route list.
- The client provides a web or mobile app but no API documentation.
- A provided OpenAPI file may be stale, partial, or generated incorrectly.
- A GraphQL endpoint exists but its schema is not published.
- Multiple versions such as v1 and v2 are suspected to coexist.
- A migration or rebrand may have left legacy APIs live.
- Bug bounty scope names a domain but not its API hosts or prefixes.
- A gateway fronts several backends and routing rules are unclear.
- JavaScript bundles or mobile binaries hint at undocumented routes.
- Previous testing covered UI flows but never the raw API.

Do not use this skill as the primary method when:

- A complete, current, verified specification is already supplied.
- The task is purely authentication or authorization testing.
- The task is load, stress, or denial-of-service testing.
- Active scanning is explicitly excluded by the rules of engagement.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Authorized use only. No exceptions, no implied permission.

Before sending a single active probe, write down:

- Client or program name and the authorizing document or ticket.
- In-scope hosts, domains, IP ranges, and cloud tenants.
- In-scope base paths, versions, and mobile build identifiers.
- Out-of-scope hosts, third-party APIs, and shared infrastructure.
- Permitted techniques: passive only, or active fuzzing allowed.
- Rate limits, request ceilings, and testing windows.
- Test accounts supplied, their roles, and their tenant boundaries.
- Data handling rules: what may be stored, masked, or must be deleted.
- Emergency contact and the stop procedure if production degrades.
- Whether schema endpoints and introspection may be queried at all.

Authorization rules:

1. Publicly reachable does not mean authorized to test.
2. A subdomain is in scope only if the scope text says so.
3. Third-party APIs called by the app are not automatically in scope.
4. If a probe redirects to a new host, stop and check scope for that host.
5. Fuzzing wordlists are active testing; confirm they are permitted.
6. Introspection is a query like any other; confirm it is permitted.
7. Never use credentials found in public code against a live API
   unless the engagement explicitly authorizes credential validation.
8. Never retain real user data recovered during discovery.
9. If scope is ambiguous, test passively and ask; do not guess active.
10. Log the exact time active discovery started and stopped.

## Workflow

```mermaid
flowchart TD
    A["1 · Intake and scope freeze"] --> B["2 · Passive collection"] --> C["3 · Application traffic capture"] --> D["4 · Client artifact analysis"] --> E["5 · Specification recovery"] --> F["6 · Active endpoint discovery"] --> G["7 · Method, version, and host expansion"] --> H["8 · GraphQL surface mapping"] --> I["9 · Parameter and content-type mapping"] --> J["10 · Validation, coverage, and handoff"]
```

### Phase 1 — Intake and scope freeze

1. Copy the scope record above into the working notes.
2. List every supplied artifact: docs, specs, apps, accounts, URLs.
3. Note gaps explicitly instead of filling them with assumptions.
4. Freeze a dated scope snapshot; changes require re-confirmation.

### Phase 2 — Passive collection

5. Search public code, docs, changelogs, and status pages for base URLs.
6. Review DNS names that suggest APIs: api, gateway, graphql, rest.
7. Check certificate transparency names for sibling API hosts.
8. Collect archived documentation and older specification versions.
9. Record every candidate with its source; do not probe yet.

### Phase 3 — Application traffic capture

10. Drive the web or mobile app through its normal user journeys.
11. Capture all HTTP traffic in the proxy, including background calls.
12. Tag requests by journey: auth, browse, search, checkout, settings.
13. Note calls made before login, after login, and after logout.
14. Export the observed endpoint list as the seed inventory.

### Phase 4 — Client artifact analysis

15. Extract base URLs and route strings from JavaScript bundles.
16. Inspect source maps when the application serves them.
17. Review mobile application network configuration and strings.
18. Search artifacts for feature flags that gate hidden routes.
19. Cross-check every extracted route against live traffic evidence.

### Phase 5 — Specification recovery

20. Probe the well-known specification locations listed later.
21. Download and archive any OpenAPI, Swagger, or SDL document found.
22. Validate the document syntax and note its declared servers.
23. Diff declared operations against observed operations.
24. Mark operations as declared-only, observed-only, or both.

### Phase 6 — Active endpoint discovery

25. Confirm active techniques and rate limits are authorized.
26. Fuzz common base paths and route words with a small list first.
27. Classify responses by status, length, content type, and timing.
28. Expand only around confirmed hits, one directory level at a time.
29. Stop expanding a branch that returns uniform soft-404 responses.

### Phase 7 — Method, version, and host expansion

30. For each confirmed route, test which HTTP methods are accepted.
31. Try documented version prefixes against confirmed route shapes.
32. Try confirmed routes against sibling in-scope hosts.
33. Record every combination as tested, hit, miss, or blocked.

### Phase 8 — GraphQL surface mapping

34. Confirm the GraphQL endpoint path and its HTTP behaviour.
35. Test whether introspection is enabled, with permission.
36. If disabled, reconstruct types from errors and known queries.
37. Archive the recovered SDL with a note on how it was obtained.

### Phase 9 — Parameter and content-type mapping

38. For each endpoint, catalogue query, path, header, and body inputs.
39. Note accepted content types and response formats.
40. Record pagination, filtering, sorting, and search parameters.
41. Record undocumented parameters only when evidence supports them.

### Phase 10 — Validation, coverage, and handoff

42. Normalize path templates: replace concrete IDs with placeholders.
43. Merge duplicates differing only by host, case, or trailing slash.
44. Re-request a sample of entries to confirm the inventory is live.
45. Separate confirmed, probable, and speculative entries clearly.
46. Count coverage: hosts, versions, operations, auth states.
47. List unknowns and the reason each remains unknown.
48. Prioritize handoff: admin, export, bulk, and legacy surfaces first.
49. Write findings for discovery issues in their own right, if any.
50. Archive the inventory, schemas, and raw evidence together.

## Techniques

### Passive sources

| Source | What it yields | Signal of value | Edge case |
|---|---|---|---|
| Public documentation | Declared routes and examples | Versioned examples | Docs describe a future release |
| Public code repositories | Base URLs, route constants | Internal hostnames | Repos contain dead staging URLs |
| Certificate transparency | Sibling hostnames | api-legacy, api-dev names | Wildcard certs hide names |
| DNS records (passive) | Service naming patterns | graphql, gateway, rest | Names resolve to third parties |
| Changelogs and blog posts | New and removed endpoints | Migration announcements | Posts predate a rollback |
| Status pages | Regional hosts, incidents | Per-region API hosts | Status host differs from API host |
| Archived web pages | Old docs and old specs | Retired version docs | Archived spec was never live |
| App store listings | Backend hints, support URLs | Linked developer docs | Listing links marketing only |

### Traffic-driven discovery

| Technique | How it works | Strong signal | Pitfall |
|---|---|---|---|
| Full journey capture | Use every UI feature once | Calls unseen in docs | Lazy features load later |
| Role-differentiated capture | Repeat journeys per role | Admin-only calls appear | Roles share one cached session |
| Error-path capture | Trigger validation failures | Error and support endpoints | Errors call third-party trackers |
| Idle capture | Leave the app open, logged in | Polling, sync, heartbeat calls | Background OS traffic noise |
| Logout capture | Record calls during sign-out | Token and session endpoints | Session already expired |
| Deep-link capture | Open shared or emailed links | Public and tokenized routes | Links point at expired routes |

Always compare pre-auth and post-auth traffic sets. Endpoints reachable
in both states are a priority note for authentication testing.

### JavaScript and client artifact extraction

| Artifact | Extract | Tooling signal | Caution |
|---|---|---|---|
| JS bundles | Route strings, base URLs | `/api/` literals, fetch wrappers | Minified names mislead |
| Source maps | Original file and route names | Full module paths | Maps may be stale builds |
| Environment config | API hosts per build | Staging host in prod build | Config may be templated |
| Service workers | Cached route lists | Offline route tables | Cache reflects older version |
| Mobile app strings | Endpoints, host pins | Hardcoded legacy hosts | Strings include libraries |
| Mobile network config | Cleartext and domain rules | Exception domains listed | Config lists ad networks too |

### Specification location discovery

| Location pattern | Document type | Notes |
|---|---|---|
| `/openapi.json` | OpenAPI 3, JSON | Most common modern path |
| `/openapi.yaml` | OpenAPI 3, YAML | Check both extensions |
| `/swagger.json` | Swagger 2 or OpenAPI | Legacy frameworks default here |
| `/swagger-ui/` or `/swagger-ui.html` | Interactive UI | UI presence implies a spec URL |
| `/api-docs` | OpenAPI JSON | Common framework default |
| `/v3/api-docs` | OpenAPI 3 | Spring-style default path |
| `/redoc` | Rendered docs | Page source names the spec URL |
| `/docs` | Rendered docs | FastAPI-style default path |
| `/api/openapi.json` | OpenAPI under prefix | Repeat checks under each prefix |

### Active content discovery (fuzzing)

| Dimension | Variants to try | Hit signal | False-positive trap |
|---|---|---|---|
| Base path | api, rest, service, gateway | New status family | Catch-all SPA fallback 200 |
| Version | v1, v2, v3, beta, internal | Different error shape | Gateway rewrites all versions |
| Resource word | users, orders, admin, export | 401 or 403 instead of 404 | WAF returns 403 for everything |
| Action word | list, search, bulk, download | JSON error body | Static asset server replies |
| File word | openapi, swagger, graphql, health | Spec or JSON content type | Honeypot or placeholder files |
| Depth | One level, then expand hits | Tree of real routes | Soft-404 trees expand forever |

Fuzzing discipline:

- Start with a short, high-signal wordlist; grow only from hits.
- Send a known-bad control path first to learn the miss signature.
- Treat status, body length, and content type as one fingerprint.
- Throttle to the authorized rate; log request counts per host.
- Never fuzz with destructive verbs on unknown routes.
- Re-check surprising hits with a clean, single manual request.

Interpreting status codes during discovery:

| Status | Usually means | Next step |
|---|---|---|
| 200 | Route exists and served content | Record shape and auth state |
| 201 | Route exists, created something | Stop; review what was created |
| 204 | Route exists, empty success | Record method and headers |
| 301 / 302 | Route or host moved | Follow only if target in scope |
| 400 | Route exists, input rejected | Note required parameters hinted |
| 401 | Route exists, auth required | Record scheme from headers |
| 403 | Route exists, access refused | Record; hand to authz phase |
| 404 | No route, or hidden by design | Compare with control-path body |
| 405 | Route exists, method wrong | Allow header lists valid methods |
| 429 | Rate limited | Back off; record the limit |
| 500 | Route exists, server error | Record; avoid repeating blindly |

### HTTP method and content negotiation

| Check | Variant | Signal |
|---|---|---|
| OPTIONS request | On a confirmed route | Allow header enumerates methods |
| HEAD vs GET | Same route | Existence without body transfer |
| Method swap | GET route tried as POST | 405 confirms method binding |
| Accept header | JSON, XML, CSV values | Alternate serializers exposed |
| Content-Type swap | JSON vs form-encoded | Parser differences, legacy support |
| Trailing slash | With and without slash | Framework routing differences |
| Case variation | Lower vs mixed case path | Case-insensitive backend routing |

Record method results per route; do not assume REST uniformity. A route
accepting PUT or DELETE is a priority for authorization testing, even
when the UI only ever reads.

### GraphQL discovery and SDL recovery

Locating the endpoint:

| Candidate path | Notes |
|---|---|
| `/graphql` | Most common |
| `/api/graphql` | Common under an API prefix |
| `/graphql/v1` | Versioned GraphQL |
| `/query` | Used by some frameworks |
| App traffic | Authoritative when a client queries it |

Recovery methods, in order of preference:

| Method | When to use | Yield | Limit |
|---|---|---|---|
| Published SDL file | Schema hosted as a document | Complete, exact | May lag deployment |
| Full introspection query | Introspection enabled | Complete SDL after conversion | Often disabled in production |
| Partial introspection | Only some meta-fields allowed | Types reachable from queries | Gaps remain unnamed |
| Known-query replay | App supplies real queries | Fields the client uses | Only client-used surface |
| Error suggestion mining | Field errors suggest names | Candidate fields and types | Slow; suggestions may be off |
| Argument error probing | Wrong args return schema hints | Argument names and types | Requires many careful probes |

GraphQL-specific notes:

- Send a minimal valid query first to learn the error format.
- POST rejected but GET accepted (or the reverse) is itself a note.
- Batching support and persisted queries expand the surface.
- Record federation hints: gateways may stitch several services.
- Note directives, subscriptions, and upload scalars when present.
- Convert introspection JSON to SDL and archive both forms.
- If introspection is disabled, say exactly that; never claim full schema.
- Field suggestions in errors are evidence; quote them in the notes.

### Version and host expansion

| Expansion | Example shape | Why it matters |
|---|---|---|
| Older version | v2 route tried under v1 | Old auth rules often persist |
| Newer version | v1 route tried under v2 | Pre-release surface may be live |
| Unversioned | Version prefix dropped | Default routing may hit oldest code |
| Regional host | Region subdomain variant | Data residency and patch drift |
| Staging host | Staging name, in scope only | Weaker controls, real data risk |
| Legacy host | Pre-rebrand domain | Forgotten but reachable backends |
| Direct backend | Gateway bypass, if in scope | Gateway checks may be the only checks |

Every expansion result goes in a matrix: host x version x route.
Empty cells are untested, not safe; label them honestly.

### Parameter discovery

| Parameter class | Where found | Discovery method |
|---|---|---|
| Pagination | List endpoints | Page, limit, offset, cursor in traffic |
| Filtering | List and search | UI filters mapped to query keys |
| Sorting | List endpoints | Sort and order parameters |
| Field selection | Detail endpoints | Fields, include, expand parameters |
| Format | Any endpoint | Format or Accept-driven variants |
| Locale | Any endpoint | Language and region parameters |
| Debug | Error responses | Debug or verbose flags hinted in docs |
| Undocumented | Spec vs traffic diff | Keys seen in traffic, absent in spec |

### Error and fingerprint analysis

| Fingerprint | Source | Reveals |
|---|---|---|
| Error body schema | 400 and 500 responses | Framework and validation library |
| Header set | Any response | Gateway, framework, cache layers |
| 404 body style | Control path | SPA fallback vs real API 404 |
| Timing profile | Repeated probes | Cache hits, backend routing |
| TLS and HTTP versions | Handshake | Platform age and configuration |

Use fingerprints to aim wordlists and spec guesses, not to speculate in
the report. A fingerprint is a lead; a live route is evidence.

## Tooling

### Terminal

- `curl` — single, controlled probes; save headers and body separately.
- `jq` — parse JSON responses and introspection results.
- `grep`, `ripgrep` — mine bundles, captures, and wordlists for routes.
- HTTP probers — bulk liveness and title checks within limits.
- Content fuzzers — discovery runs with throttling configured.
- DNS tools — resolve candidates and compare host answers.
- A scripting runtime — normalize, diff, and de-duplicate inventories.

> [!TIP]
> Terminal discipline: keep one command log per host so request counts are auditable, set explicit timeouts and rate flags on every automated run, and save raw output instead of relying on scrollback as evidence.

### Browser

- Developer tools Network panel — ground truth for app API calls.
- View-source and bundle inspection — route strings and config.
- Browser replay of a single request — confirm a fuzzed hit is real.
- Multiple browser profiles — separate per-role traffic captures.
- Disable cache when re-checking whether a route still responds.

### Burp Suite via Burp MCP

- Proxy history — the primary seed inventory for endpoint discovery.
- Site map — visualize host, prefix, and route coverage gaps.
- Search across history — find path fragments and parameter names.
- Comparer — diff control-path and candidate-path responses.
- Repeater — hand-validate individual discovery hits, one at a time.
- Intruder — only for authorized, throttled content discovery runs.
- Export history slices as evidence for the inventory entries.

> [!WARNING]
> Never invent local paths for tools or wordlists. Refer to tools by name and role; obtain binaries and lists only through approved, documented channels for the engagement.

## Evidence & reporting

Evidence discipline:

- Every inventory entry cites its evidence: capture, file, or probe.
- Save request and response pairs, not screenshots alone.
- Timestamp entries in a single stated timezone.
- Hash archived specifications and SDL files.
- Mask tokens, personal data, and secrets in shared evidence.
- Keep raw evidence separate from the polished report.

Evidence -> Finding -> Path:

| Stage | Content |
|---|---|
| Evidence | Raw request/response, spec file, capture excerpt, hash |
| Finding | What the evidence proves: surface, exposure, or weakness |
| Path | How a tester or attacker reaches it, step by step |

Example discovery finding structure:

- Title: Undocumented legacy v1 export endpoint reachable without auth.
- Evidence: Two captured requests, masked response sample, timestamps.
- Finding: The endpoint is absent from the supplied specification
  and returns data to an unauthenticated caller.
- Path: Host -> base path -> route -> observed response.
- Impact note: Deferred to the data and authorization phases, or
  stated plainly when discovery evidence already proves exposure.
- Recommendation pointer: Remove, document, or protect the surface.

Reporting the inventory itself:

- Deliver the endpoint table as an appendix, not buried in prose.
- Columns: method, path template, host, version, auth state, source.
- Mark each row confirmed, probable, or speculative.
- State total counts and the coverage method in the summary.
- List what was NOT discovered and why: disabled, blocked, out of scope.
- Never inflate counts by splitting one template into many IDs.

## Defence notes

- Publish an accurate specification and keep it generated from code.
- Inventory APIs centrally; unknown APIs cannot be protected.
- Disable specification UIs and files in production, or gate them.
- Disable GraphQL introspection and field suggestions in production.
- Return uniform 404 responses for unknown routes at the gateway.
- Retire old versions on a schedule; announce and enforce sunsets.
- Remove staging hosts from public DNS or place them behind access control.
- Strip staging configuration and hosts from production client builds.
- Rate-limit and alert on content-discovery patterns per source.
- Log route, method, and status centrally; review unknown-route hits.
- Apply the same authentication to legacy and internal-marked routes.
- Review source maps: ship them restricted, or not at all.
- Treat mobile binaries as public; never hide secrets inside them.
- Run discovery against your own estate regularly, before others do.

## Common mistakes

- Starting with aggressive fuzzing before passive collection.
- Treating a supplied specification as complete without a live diff.
- Counting a SPA fallback 200 as a discovered endpoint.
- Ignoring the control-path fingerprint, so every path looks like a hit.
- Forgetting pre-auth traffic and only capturing logged-in journeys.
- Capturing one role and assuming all roles call the same endpoints.
- Missing mobile-only endpoints because only the web app was driven.
- Claiming a GraphQL schema is complete when introspection was off.
- Expanding fuzzing into hosts that were never confirmed in scope.
- Using credentials found in public code without explicit permission.
- Recording endpoints without their evidence source.
- Splitting templated routes by concrete ID to inflate the count.
- Dropping version and host dimensions from the inventory.
- Reporting framework fingerprints as vulnerabilities by themselves.
- Storing unmasked production data pulled during discovery.
- Stopping at the first specification found and missing sibling hosts.
- Assuming a 403 means the route is safe to ignore later.
- Assuming a 404 from one method means the route does not exist.
- Never re-validating the inventory, so stale entries drive later work.
- Handing off without marking confirmed vs speculative entries.

## Self-check

Before closing the discovery phase, confirm each item:

- [ ] Scope, permission, limits, and stop rule recorded before active steps.
- [ ] Passive sources exhausted and each candidate carries its source.
- [ ] Full user journeys captured for every supplied role.
- [ ] Pre-auth, post-auth, and logout traffic sets compared.
- [ ] JavaScript and client artifacts mined for routes and hosts.
- [ ] Well-known specification locations checked under every prefix.
- [ ] Recovered specifications archived raw, hashed, and diffed live.
- [ ] Control-path fingerprint recorded before any fuzzing began.
- [ ] Fuzzing stayed within authorized rate, verbs, and hosts.
- [ ] Method matrix completed for every confirmed route.
- [ ] Version and host expansion matrix filled, with gaps labelled.
- [ ] GraphQL endpoint behaviour and introspection state recorded.
- [ ] SDL recovery method stated; completeness not overstated.
- [ ] Parameter inventory covers pagination, filtering, and sorting.
- [ ] Path templates normalized and duplicates merged.
- [ ] Confirmed, probable, and speculative entries clearly separated.
- [ ] Every inventory entry cites retrievable evidence.
- [ ] Tokens and personal data masked in all shared evidence.
- [ ] Unknowns listed with the reason each remains unknown.
- [ ] Handoff prioritizes admin, export, bulk, and legacy surfaces.
- [ ] No out-of-scope host was probed during expansion.
- [ ] No real user data retained beyond the agreed data rules.
- [ ] Discovery findings written as Evidence -> Finding -> Path.
- [ ] Request counts and active-testing windows logged for audit.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
