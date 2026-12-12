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

## Deep dive: the inventory as a data model

A route list in a spreadsheet rots the moment two testers edit it.
Treat the inventory as data with a schema, even if the storage is a
single JSON file under version control for the engagement. Every
later phase — authorization testing, rate-limit checks, retest —
queries this model instead of re-reading prose notes.

> **The principle:** an endpoint you cannot query is an endpoint you
> will forget to test. Model first, prose second.

### Record shape

| Field | Type | Why it exists |
|---|---|---|
| `host` | string | Expansion matrix is meaningless without it |
| `base_path` | string | Separates `/api/v1` from `/internal/v1` |
| `method` | string | A path is not an operation; method + path is |
| `path_template` | string | `/users/{id}`, never `/users/12345` |
| `auth_state` | enum | `none`, `user`, `admin`, `service`, `unknown` |
| `source` | enum | `spec`, `traffic`, `bundle`, `fuzz`, `docs`, `guess` |
| `confidence` | enum | `confirmed`, `probable`, `speculative` |
| `status_seen` | list of int | Every status actually observed, not assumed |
| `params` | list of objects | Name, location, required, example shape |
| `content_types` | list of string | Request and response media types seen |
| `evidence_ref` | string | Capture file, request id, or hash of the spec |
| `first_seen` / `last_seen` | timestamp | Stale entries become visible, not silent |
| `notes` | string | Free text, kept short; structure lives above |

Two rules keep the model honest:

1. `source: guess` entries may exist, but they never count toward
   coverage numbers and never appear in a client-facing appendix
   without the speculative label attached.
2. `confidence: confirmed` requires a live response recorded in
   `evidence_ref`. A route string in a JavaScript bundle is
   `probable` at best until a request proves the server answers it.

### Normalizing path templates

Concrete identifiers pollute inventories. Normalize before merging:

| Observed | Template | Rule |
|---|---|---|
| `/users/12345/orders` | `/users/{id}/orders` | Pure numeric segment |
| `/users/9f2c-…-a1/profile` | `/users/{uuid}/profile` | UUID-shaped segment |
| `/files/report-2026.pdf` | keep literal | Filename may be the resource |
| `/v2/users` | keep literal | Version segments are structure |
| `/tenants/acme/settings` | `/tenants/{tenant}/settings` | Only with a second tenant seen |
| `/search?q=shoes` | `/search` + param `q` | Query never belongs in the path |

The tenant row is the trap: normalizing a single observed tenant
slug into `{tenant}` invents a multi-tenancy claim. Wait for a
second distinct value, or for a spec that declares the parameter,
before templating a word-shaped segment. Numeric and UUID segments
are safe to template on first sight; words are not.

### Merging duplicates without losing evidence

When the same operation arrives from three sources, keep one record
and three evidence references:

```python
import json
from collections import defaultdict

def merge(records):
    """Merge inventory records keyed by (host, method, path_template).

    Sources and evidence accumulate; confidence only ever rises to
    the strongest value any single observation supports.
    """
    rank = {"speculative": 0, "probable": 1, "confirmed": 2}
    merged = {}
    for rec in records:
        key = (rec["host"], rec["method"], rec["path_template"])
        if key not in merged:
            merged[key] = dict(rec)
            merged[key]["sources"] = [rec["source"]]
            merged[key]["evidence_refs"] = [rec["evidence_ref"]]
            continue
        cur = merged[key]
        if rec["source"] not in cur["sources"]:
            cur["sources"].append(rec["source"])
        if rec["evidence_ref"] not in cur["evidence_refs"]:
            cur["evidence_refs"].append(rec["evidence_ref"])
        if rank[rec["confidence"]] > rank[cur["confidence"]]:
            cur["confidence"] = rec["confidence"]
        for status in rec.get("status_seen", []):
            if status not in cur["status_seen"]:
                cur["status_seen"].append(status)
    return sorted(merged.values(),
                  key=lambda r: (r["host"], r["path_template"], r["method"]))

if __name__ == "__main__":
    with open("inventory-raw.json", encoding="utf-8") as fh:
        raw = json.load(fh)
    out = merge(raw)
    with open("inventory.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    print(f"{len(raw)} raw -> {len(out)} merged operations")
```

Run it after every discovery phase, not once at the end. A merge
that suddenly drops the count by half usually means a templating
rule over-fired; a merge that changes nothing after a fuzzing run
means the run found only what traffic already showed.

## Deep dive: OpenAPI recovery and live diffing

A recovered specification is a claim about the API, made by whoever
generated the file, at generation time. The discovery value is in
the diff between that claim and the live surface.

### Reading a specification critically

| Element | Check | Discovery signal |
|---|---|---|
| `openapi` field | 2.0, 3.0.x, or 3.1.x | Tooling and schema dialect differ |
| `servers` | URLs, variables, defaults | Hosts and prefixes the owner declares |
| `paths` | Every template and operation | The declared operation set |
| `security` | Global vs per-operation | Operations overriding to empty security |
| `deprecated: true` | On operations or parameters | Sunset candidates still answering |
| `x-` extensions | Vendor keys | Gateway routing, internal flags, codegen hints |
| `components/schemas` | Object shapes | Field names worth parameter probing |
| `callbacks` / `webhooks` | Outbound calls | Server-initiated surface, often forgotten |

An operation with `security: []` inside an otherwise authenticated
specification is a deliberate public endpoint or a mistake; either
way it goes to the top of the handoff list. A `servers` entry
pointing at a staging host inside a production specification is
the same class of signal.

### Extracting the declared operation set

```python
import json
import sys

METHODS = {"get", "put", "post", "delete", "options",
           "head", "patch", "trace"}

def declared_operations(spec):
    ops = set()
    for path, item in spec.get("paths", {}).items():
        if not isinstance(item, dict):
            continue
        for method in item:
            if method.lower() in METHODS:
                ops.add((method.upper(), path))
    return ops

def main(spec_path, observed_path):
    with open(spec_path, encoding="utf-8") as fh:
        spec = json.load(fh)
    with open(observed_path, encoding="utf-8") as fh:
        observed = {(r["method"], r["path_template"])
                    for r in json.load(fh)
                    if r["confidence"] == "confirmed"}
    declared = declared_operations(spec)
    print("declared only (in spec, never seen live):")
    for method, path in sorted(declared - observed):
        print(f"  {method:7} {path}")
    print("observed only (live, absent from spec):")
    for method, path in sorted(observed - declared):
        print(f"  {method:7} {path}")
    print(f"both: {len(declared & observed)} operations")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
```

Interpretation discipline:

- **Declared only** splits into three buckets: not yet exercised by
  the journeys you drove, genuinely removed but still documented,
  and reachable only with a role you were not given. Probe a sample
  with safe reads before calling any of them dead.
- **Observed only** is the shadow surface: internal, legacy, debug,
  or simply undocumented operations. Each one is a candidate
  inventory finding in its own right.
- Path-template spelling differences (`{id}` vs `{userId}`) create
  false diffs. Normalize parameter names positionally before
  diffing when the two sets disagree suspiciously evenly.

### Specification provenance

Record where each specification came from and when: URL, fetch
timestamp, byte size, SHA-256, and the `info.version` it declares.
Two specifications with the same `info.version` but different
hashes on different hosts prove deployment drift, which is itself
reportable. A specification served only under a versioned prefix
(`/api/v1/openapi.json`) that describes v2 operations is a routing
or generation bug worth one line in the notes, not silent fixing
in your own copy.

> [!NOTE]
> Never edit a recovered specification to make tooling accept it
> without keeping the raw original beside the edited copy. The
> malformation is evidence about the generating pipeline.

## Deep dive: GraphQL schema recovery in practice

### The introspection query that matters

A minimal probe first — does the endpoint answer GraphQL at all,
and in what error dialect?

```bash
curl -sS -X POST 'https://api.lab.example/graphql' \
  -H 'Content-Type: application/json' \
  --data '{"query":"{ __typename }"}'
```

`{"data":{"__typename":"Query"}}` (root type name varies) proves a
live GraphQL endpoint. A validation error naming `__typename`
proves the same thing with introspection partially restricted.
An HTML error page proves you are probably not talking to GraphQL.

If introspection is in scope and enabled, fetch the full schema in
one request and archive the raw JSON before converting:

```bash
curl -sS -X POST 'https://api.lab.example/graphql' \
  -H 'Content-Type: application/json' \
  --data @introspection.json -o schema-raw.json
sha256sum schema-raw.json
```

where `introspection.json` carries the standard introspection query
(`__schema` with `queryType`, `mutationType`, `subscriptionType`,
`types` including `fields`, `args`, `inputFields`, `enumValues`,
and `directives`). Use the query your tooling ships rather than
hand-typing a shortened one: a truncated introspection query
silently produces a truncated schema, and the missing pieces —
usually deprecated fields and directive arguments — are exactly
where legacy surface hides.

### When introspection is disabled

| Signal | What it proves | Next step |
|---|---|---|
| Error naming introspection | Deliberate hardening | Record it; move to query-driven mapping |
| `__schema` null, `__typename` works | Partial restriction | Map from client queries and errors |
| Field suggestion in error | Suggestions enabled | Mine candidate names carefully |
| No suggestions, generic errors | Hardened errors | Client artifacts are the schema source |
| Persisted-query-only responses | Allowlisted operations | Inventory operation hashes from clients |

Field-suggestion mining is slow and noisy. Budget it: collect
suggestions only for root fields and for types already confirmed
from client traffic, and label every mined name `probable` until a
valid query uses it successfully. A suggestion is the server
guessing what you meant; it is not a schema.

### What to record beyond the SDL

- Root operation types and whether mutations exist at all.
- Directives beyond the built-ins (`@include`, `@skip`,
  `@deprecated`): custom directives often encode authorization or
  feature-flag behaviour.
- Scalars with unusual names (`Upload`, `JSON`, `DateTime`):
  upload scalars mean file handling inside GraphQL.
- Deprecated fields and their `deprecationReason` text, which
  frequently names the replacement and the removal date.
- Federation markers (`_service`, `_entities` fields): the endpoint
  is a gateway and the real surface is the union of subgraphs.
- Batching, GET queries, and persisted-query behaviour, each tested
  once and recorded as behaviour, not assumed from the framework.

## Deep dive: mining client artifacts without fooling yourself

### HAR files as a discovery source

A browser or proxy HAR export is a structured traffic record.
Extract the operation set mechanically instead of eyeballing the
Network panel:

```python
import json
import re
import sys
from urllib.parse import urlparse

UUID = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE)

def template(path):
    parts = []
    for seg in path.split("/"):
        if seg.isdigit():
            parts.append("{id}")
        elif UUID.match(seg):
            parts.append("{uuid}")
        else:
            parts.append(seg)
    return "/".join(parts)

def main(har_path):
    with open(har_path, encoding="utf-8") as fh:
        har = json.load(fh)
    seen = set()
    for entry in har["log"]["entries"]:
        req = entry["request"]
        url = urlparse(req["url"])
        seen.add((url.netloc, req["method"], template(url.path)))
    for host, method, path in sorted(seen):
        print(f"{host}  {method:7} {path}")
    print(f"# {len(seen)} distinct operations", file=sys.stderr)

if __name__ == "__main__":
    main(sys.argv[1])
```

Filter the output to in-scope hosts before it enters the inventory;
a HAR file also contains analytics, fonts, and third-party calls
that are not the target's API no matter how API-shaped they look.

### JavaScript bundle mining

| Pattern class | Example shape | Value | False-positive source |
|---|---|---|---|
| Absolute API URL | `https://api.…/v1/` | Host + prefix | Marketing or docs links |
| Template literal route | `` `/users/${id}/orders` `` | Path template directly | Client-side page routes |
| Fetch wrapper base | `baseURL: "/api/v2"` | Prefix for relative calls | Dead config from a template |
| Route constant table | `EXPORT: "/reports/export"` | Named operations | Feature removed, constant kept |
| GraphQL documents | `query GetUser { … }` | Fields and operation names | Persisted hash mismatch |
| Feature flags | `newBilling: false` | Gated surface exists | Flag controls UI only |

Two corroboration rules:

1. A bundle route that also appears in traffic is confirmed surface.
2. A bundle route that never appears in traffic is a question, not
   a finding: probe it once with a safe read if in scope, then
   record the answer either way.

Source maps deserve the same discipline. A served `.map` file
reveals original module paths and often comments naming internal
services; record its presence as an information-disclosure note
only after confirming it is reachable without authentication and
actually corresponds to the deployed bundle.

### Mobile artifacts

- Network security configuration lists domains the app trusts,
  including legacy and staging hosts the current build may no
  longer call.
- Certificate pinning configuration names hosts important enough
  to pin — usually the real API, occasionally a forgotten one.
- Embedded configuration files (`config.json`, plist entries,
  string resources) frequently carry per-environment base URLs.
- Deep-link schemes and associated-domain files reveal web hosts
  that share the account system.

Treat every host from a mobile artifact as a scope question first:
the app calling it does not put it in your scope.

## Deep dive: fuzzing calibration and soft-404 control

Most bad discovery results are calibration failures, not wordlist
failures. Before any fuzzing run, fingerprint the miss:

```bash
# Control probes: paths that cannot exist
for p in /api/v1/zzz-no-such-route-9f2c /api/v1/zzz-no-such-route-71ab; do
  curl -sS -o /dev/null -w '%{http_code} %{size_download} %{content_type}\n' \
    "https://api.lab.example$p"
done
```

Record the tuple — status, size, content type — plus a hash of the
body with volatile fields (request ids, timestamps) removed. That
tuple is the filter. A candidate is interesting only when it
differs from the miss fingerprint in a way a real route would.

| Observation | Likely meaning | Action |
|---|---|---|
| Every path returns 200 HTML | SPA fallback or catch-all | Fuzz API prefixes only; filter by content type |
| Every path returns identical 403 | WAF or gateway deny-all | Stop; confirm with owner before continuing |
| Miss size varies per request | Dynamic error page | Filter on status + content type, hash normalized body |
| Hits cluster at one prefix | Real routing tree | Expand that branch one level |
| 429 appears early | Rate limit below your pace | Back off to the authorized rate; record the ceiling |
| Timing outliers, same status | Backend lookup on some paths | Re-probe singly; timing alone is a lead |

Wordlist construction from evidence beats generic lists:

1. Resource nouns from the specification and traffic (`users`,
   `orders`, plus the client's own vocabulary: `invoices`,
   `shipments`, `tickets`).
2. Action suffixes the API already uses (`export`, `bulk`,
   `search`, `archive`) applied to known resources.
3. Environment and lifecycle words (`internal`, `admin`, `debug`,
   `legacy`, `beta`) applied to known prefixes.
4. Only then, a generic API wordlist, throttled, if the rules of
   engagement allow the request volume it implies.

Estimate the request count before running: wordlist size × prefixes
× methods. If that number exceeds the authorized ceiling, cut the
list, not the rate limit. Log the estimate and the actual count;
the difference is where runaway recursion hides.

> [!WARNING]
> Recursion is the usual budget killer. A fuzzer recursing into
> every 200 — including soft-404s — can multiply a 2,000-word list
> into six figures of requests. Cap depth, disable recursion into
> unfiltered hits, and watch the first minute of any run live.

## Deep dive: coverage accounting that survives review

Report coverage as ratios with named denominators, never as a bare
endpoint count:

| Metric | Numerator | Denominator | Honest reading |
|---|---|---|---|
| Spec coverage | Declared ops probed live | Declared ops | How much of the claim was verified |
| Shadow ratio | Observed-only ops | All confirmed ops | How much surface is undocumented |
| Version matrix fill | Cells tested | Hosts × versions × routes | Expansion completeness |
| Role coverage | Journeys per role | Roles supplied | Whether admin surface was reachable |
| Auth-state split | Ops seen unauthenticated | All confirmed ops | Pre-auth attack surface size |
| Method coverage | Routes with method matrix | Confirmed routes | Verb-level completeness |

A discovery phase that reports "214 endpoints found" says nothing.
One that reports "214 confirmed operations; 31 observed-only
(14%); version matrix 86% filled, gaps on the legacy host which
left scope mid-engagement" can be reviewed, challenged, and
resumed by another tester. The gaps are part of the deliverable.

### Handoff ordering

Hand operations to the next phase in this order, with the reason
attached to each group:

1. Unauthenticated write-shaped operations (POST/PUT/PATCH/DELETE
   answering without credentials).
2. Export, bulk, and report operations in any auth state.
3. Admin and internal-marked prefixes.
4. Legacy-version equivalents of current operations.
5. Operations whose spec entry declares no security.
6. Everything else, grouped by resource.

Ordering is a judgement call; state it as one. What is not
optional is that every confirmed operation appears exactly once in
the handoff, so nothing falls between phases.

## Sources & references

Primary specifications, project documentation, and framework
references behind this skill. Consult the source, not a summary,
before relying on any behaviour in a report.

- OWASP, *API9:2023 Improper Inventory Management* — the inventory
  failure this skill exists to prevent: undocumented hosts,
  deprecated versions, and debug endpoints.
  https://api-security.owasp.org/editions/2023/en/0xa9-improper-inventory-management/
- OWASP, *OWASP Top 10 API Security Risks – 2023* — the full list
  API9 sits in, for handoff context.
  https://api-security.owasp.org/editions/2023/en/0x11-t10/
- OpenAPI Initiative, *OpenAPI Specification v3.1.0* — paths,
  operations, servers, security requirements, and the schema
  dialect a recovered document must be read against.
  https://spec.openapis.org/oas/v3.1.0.html
- GraphQL Foundation, *GraphQL Specification, October 2021
  Edition* — the introspection system (`__schema`, `__type`,
  `__typename`) and type-system definitions.
  https://spec.graphql.org/October2021/
- IETF, *RFC 9110: HTTP Semantics* — method definitions, safe and
  idempotent properties, status codes, and `Allow` semantics used
  in method-matrix work.
  https://www.rfc-editor.org/rfc/rfc9110.html
- IETF, *RFC 5789: PATCH Method for HTTP* — PATCH is defined here,
  not in RFC 9110; needed for a complete method matrix.
  https://www.rfc-editor.org/rfc/rfc5789.html
- ffuf project, *ffuf — Fuzz Faster U Fool* — wordlist fuzzing
  model, `FUZZ` keyword placement, matchers and filters used for
  calibrated content discovery.
  https://github.com/ffuf/ffuf
- OWASP, *Web Security Testing Guide* — API and web-service
  discovery testing structure that this workflow aligns with.
  https://owasp.org/www-project-web-security-testing-guide/
- PortSwigger, *Burp Suite documentation* — proxy history, site
  map, and search behaviour behind the traffic-capture phases.
  https://portswigger.net/burp/documentation
- Mozilla, *HTTP Archive (HAR) format* documentation via the
  HAR 1.2 specification — the structure the HAR extraction above
  parses.
  http://www.softwareishard.com/blog/har-12-spec/


## Worked walkthrough

End-to-end discovery against a tester-owned lab API on loopback.
The lab deliberately hides a legacy export route that its own
OpenAPI document omits; the walkthrough finds it by calibration,
not by luck, and stops at inventory — no data extraction.

> [!CAUTION]
> **Authorization gate.** This walkthrough runs only against the
> loopback lab you start yourself. Against any other host, the
> scope record from Authorization & scope must exist first.

### Step 1 — Start the lab API

Save as `lab_api.py`. It serves two documented routes, one
undocumented legacy route, an OpenAPI document that omits the
legacy route, and a soft-404 for everything else.

```python
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

SPEC = {
    "openapi": "3.1.0",
    "info": {"title": "Lab API", "version": "1.0.0"},
    "paths": {
        "/api/v1/users": {"get": {"responses": {"200": {"description": "ok"}}}},
        "/api/v1/orders": {"get": {"responses": {"200": {"description": "ok"}}}},
    },
}
ROUTES = {
    "/api/v1/users": (200, {"users": ["lab-user"]}),
    "/api/v1/orders": (200, {"orders": []}),
    "/api/v1/openapi.json": (200, SPEC),
    # Undocumented legacy surface: the discovery target.
    "/api/v0/export": (200, {"export": "LAB-MARKER", "rows": 0}),
}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, body = ROUTES.get(
            self.path, (404, {"error": "not found", "path": self.path}))
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
```

```bash
python3 lab_api.py &
sleep 1
curl -sS http://127.0.0.1:8765/api/v1/openapi.json | python3 -m json.tool
```

Expected: the specification lists `/api/v1/users` and
`/api/v1/orders` only. That is the claim; now measure the surface.

### Step 2 — Calibrate the miss, then probe

Save as `discover.py`. It fingerprints a control path first, then
probes a small evidence-shaped candidate list (versions × resource
words the API already uses) and reports only responses that differ
from the miss fingerprint.

```python
import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8765"

def probe(path):
    try:
        with urllib.request.urlopen(BASE + path, timeout=5) as resp:
            body = resp.read()
            return resp.status, resp.headers.get_content_type(), body
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get_content_type(), exc.read()

# Control probe: learn the miss fingerprint before fuzzing.
miss_status, miss_type, _ = probe("/api/v1/zzz-no-such-route-9f2c")
print(f"miss fingerprint: {miss_status} {miss_type}")

candidates = [
    f"/api/{version}/{word}"
    for version in ("v0", "v1", "v2")
    for word in ("users", "orders", "export", "admin", "openapi.json")
]
found = []
for path in candidates:
    status, ctype, body = probe(path)
    if status != miss_status:
        found.append({"method": "GET", "path_template": path,
                      "status_seen": [status], "source": "fuzz",
                      "confidence": "confirmed"})
        print(f"HIT {status} {path} {body[:60]!r}")

with open("inventory.json", "w", encoding="utf-8") as fh:
    json.dump(found, fh, indent=2)
print(f"{len(found)} confirmed operations written to inventory.json")
```

```bash
python3 discover.py
```

Expected output includes `HIT 200 /api/v0/export` carrying the
`LAB-MARKER` body, alongside the documented routes. The legacy
route is now evidence, not suspicion.

### Step 3 — Diff declared against observed

Feed `inventory.json` and the saved specification into the diff
script from the OpenAPI deep dive above. Expected result:
`/api/v0/export` appears under "observed only". That single line
is the inventory finding: a live, unauthenticated, undocumented
legacy export surface.

### Step 4 — Report and clean up

| Stage | Content |
|---|---|
| Evidence | `discover.py` output, `inventory.json`, saved spec |
| Finding | Undocumented `/api/v0/export` answers unauthenticated |
| Path | Loopback lab → version expansion v1→v0 → export word |

```bash
kill %1
```

Retest criterion: after the lab is "fixed" (legacy route removed
or authenticated), rerunning `discover.py` shows no v0 hit and
the diff's observed-only set is empty.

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

<!-- usage:start -->


## Paket skrip — cara pakai

api-discovery-recon - find the spec, extract the surface, test what is open.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/api_discovery.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py api-discovery --help
```

Sinopsis: `usage: api_discovery [-h] --base BASE [--token TOKEN] [--endpoints ENDPOINTS] [--max MAX] [--out OUT] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py api-discovery --base 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py api-discovery --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--base BASE` | https://api.target.tld |
| `--token TOKEN` | — |
| `--endpoints ENDPOINTS` | file daftar endpoint |
| `--max MAX` | — |
| `--out OUT` | — |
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
