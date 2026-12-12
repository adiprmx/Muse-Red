---
name: offensive-parameter-pollution
description: Test HTTP parameter pollution across query, body, and headers to expose parser differentials, WAF bypasses, and logic confusion in authorized web assessments.
---

# HTTP Parameter Pollution

Duplicate, split, or re-encode the same parameter so that different layers of a stack disagree on its value, then prove which layer wins and what security decision it controls.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites & core concepts: the tester should already be able to read raw HTTP, use an intercepting proxy and `curl`, and explain how a query string, an `application/x-www-form-urlencoded` body, a JSON body, and a `Cookie` header are each parsed. Core concepts used throughout: (1) a parser differential — two components deriving different values from the same bytes; (2) precedence — first-wins, last-wins, concatenation, or list construction for a repeated name; (3) canonicalisation — decoding and normalising exactly once before validation; (4) the merged parameter map — the framework-level view that combines query, body, and cookies with its own precedence. No finding in this skill requires a payload beyond a duplicated, split, or re-encoded parameter on an owned test account. The anchor references are OWASP WSTG-INPV-04 (Testing for HTTP Parameter Pollution) and CWE-235 (Improper Handling of Extra Parameters), with CWE-436 (Interpretation Conflict) for the wider parser-differential family.


HTTP Parameter Pollution (HPP) is not a single bug. It is a class of parser-differential bugs: two components read the same request, extract a different value for the same parameter name, and each component trusts its own extraction. One component is usually a security control (a WAF, an access check, a rate limiter, a cache key builder, a signature verifier) and the other is the application logic that actually acts on the value. When the control sees a benign value and the application acts on a hostile or privileged value, the control has been bypassed without being broken.

The technique matters because modern stacks are layered by default. A request typically passes through a CDN, a WAF, a reverse proxy, a framework router, application middleware, and a backend service, and each layer may parse query strings, form bodies, JSON, multipart data, cookies, and headers with different rules. Standards leave several behaviours implementation-defined: which occurrence of a repeated parameter wins, whether semicolons separate parameters, how array syntax is interpreted, whether parameter names are case-sensitive, and how malformed encodings are repaired. Every undefined behaviour is a potential differential.

> **The principle:** HPP testing is therefore a measurement discipline first and an exploitation discipline second. The tester first fingerprints how each visible layer parses duplicates, delimiters, and encodings, then maps those parsing rules against security-sensitive parameters: identifiers, roles, prices, redirect targets, file paths, cache keys, and filter values. A finding exists only when a differential changes a security outcome, not merely when a duplicate parameter is accepted.

This skill covers query-string pollution, form and JSON body pollution, header and cookie duplication, delimiter and encoding tricks, array and object injection through parameter syntax, server-side request forgery (SSRF) helper pollution, cache-key pollution, and second-order pollution where a stored value is re-parsed later. All work stays at proof-of-concept level: demonstrate the differential and its security effect with the smallest request that proves it, and stop there.

## When to use

Use this skill when any of the following is true during an authorized assessment:

- An application sits behind a WAF, CDN, or API gateway and direct payloads are blocked, normalised, or stripped.
- The same parameter name appears in more than one location (query string and body, body and cookie, path and query).
- Framework behaviour suggests automatic model binding, mass assignment, or array/object construction from flat parameters.
- Endpoints accept identifiers, roles, prices, quantities, redirect URLs, or callback URLs whose value decides access or money movement.
- A cache fronts dynamic content and cache keys are built from query parameters.
- An internal service is called with parameters forwarded from the edge, especially in microservice or server-side fetch designs.
- A previous test showed inconsistent behaviour: a value accepted in one request shape is rejected in another.
- Duplicate parameters already appear in legitimate traffic, analytics tags, or tracking links, proving the stack tolerates them.
- A signature, token, or integrity check covers some parameters but the full parameter set is unclear.
- You need to distinguish a true WAF block from an application-level rejection before escalating a bypass attempt.

> [!WARNING]
> Do not use this skill as a substitute for direct injection testing. If a parameter is already exploitable without pollution, report that finding on its own merits and use pollution only to extend or explain it.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step in this skill, record the following in your engagement notes and confirm each item:

| Gate item | What to record | Confirmed |
|---|---|---|
| Target | Exact hostnames, base URLs, and API prefixes in scope | Yes / No |
| Scope | Which environments are in scope (production, staging) and which are excluded | Yes / No |
| Permission | Written authorization reference: contract, rules of engagement, or bug bounty programme scope | Yes / No |
| Accounts | Test accounts you own or were issued, with their roles and identifiers | Yes / No |
| Data limits | Whether touching other users' objects is permitted for proof, and the minimal proof accepted | Yes / No |
| Rate limits | Request rate ceiling, concurrency ceiling, and any lockout risk on shared accounts | Yes / No |
| Prohibited actions | Actions explicitly out of bounds, for example payment execution, mass enumeration, destructive writes | Yes / No |
| Stop conditions | Conditions that end testing immediately, such as service degradation or out-of-scope data exposure | Yes / No |

Rules that apply for the whole engagement:

- Authorized use only. Test only targets named in the recorded scope, with the recorded permission.
- Use your own test accounts and objects for pollution proofs wherever possible. If proving an access differential requires referencing another test object, use the second test account you control, not a real user's data.
- Keep proofs minimal. One duplicated parameter that changes one security decision is a complete proof. Do not chain a pollution differential into bulk extraction, persistence, or privilege escalation beyond what the proof requires.
- Respect rate limits. Parser fingerprinting needs only a handful of requests per endpoint. If an endpoint throttles or locks, stop and note it.
- Do not pollute shared or third-party parameters in a way that affects other users of a shared cache or shared link. Cache experiments belong on URLs you control.
- If a differential unexpectedly exposes real user data, stop, capture the minimum evidence needed to show the class of exposure, and escalate through the engagement's reporting channel.

## Workflow

```mermaid
flowchart LR
    A["1 · Inventory parameters and layers"] --> B["2 · Fingerprint duplicate handling per location"] --> C["3 · Fingerprint delimiters and separators"] --> D["4 · Fingerprint encoding and normalisation"] --> E["5 · Target security decisions"] --> F["6 · Test WAF and filter differentials specifically"] --> G["7 · Test cache and forwarding differentials"] --> H["8 · Validate, minimise, and hand off"]
```

### Phase 1 - Inventory parameters and layers

1. List every endpoint in scope and every parameter it accepts, grouped by location: query string, form body, JSON body, multipart, headers, cookies, and path segments.
2. Mark security-sensitive parameters: object identifiers, account identifiers, role or privilege flags, price, quantity, currency, discount, redirect and callback targets, file names, template names, filter and sort fields, and any token or signature field.
3. Map the visible stack from response headers, error pages, and timing: CDN, WAF, proxy, framework, and backend hints. Record product names and versions only when the target itself discloses them.
4. Note content types each endpoint accepts and whether the same route accepts more than one content type.
5. Record the baseline response for each sensitive endpoint with a clean, single-value request: status, length, key fields, and timing.

### Phase 2 - Fingerprint duplicate handling per location

1. For one low-risk parameter per location, send it twice with two distinct harmless values, for example `color=red&color=blue`.
2. Observe which value the application reflects, stores, or acts on: first, last, both joined, both as a list, or an error.
3. Repeat with the order swapped to confirm the rule is positional rather than value-based.
4. Repeat the duplicate test across locations: query plus body, body plus cookie, header plus query.
5. Record a parsing matrix: rows are locations, columns are duplicate behaviours (first wins, last wins, concat, array, error).
6. Test whether the security layer and the application layer can be separated: compare a blocked single-value payload with the same payload delivered as a duplicate.

### Phase 3 - Fingerprint delimiters and separators

1. Test the semicolon as a parameter separator and as a value terminator.
2. Test comma, pipe, and space as intra-value separators where list values are plausible.
3. Test array syntax variants: repeated name, `name[]`, `name[0]`, `name[1]`, and indexed forms.
4. Test object syntax variants: `name[key]`, dotted names such as `name.key`, and nested bracket depth.
5. Test fragment and path-parameter separators: `#`, `;` in the path, and trailing path segments after a semicolon.
6. Record which syntax produces a scalar, a list, an object, or a parse error for each endpoint family.

### Phase 4 - Fingerprint encoding and normalisation

1. Send parameter names with case variation, for example `ID`, `Id`, and `id`, and observe whether they bind to the same field.
2. Send values with single and double URL encoding and observe where decoding happens and how many times.
3. Test encoded delimiters: encoded ampersand, encoded equals sign, encoded semicolon inside a value.
4. Test whitespace handling: leading and trailing spaces, tabs, and encoded whitespace around names and values.
5. Test null byte and control character handling only at proof level and only where the stack is known to be sensitive to it; record errors rather than forcing behaviour.
6. Test Unicode normalisation differences where identifiers contain non-ASCII characters.
7. Record for each trick whether the edge layer, the application, or both applied the transformation.

### Phase 5 - Target security decisions

1. Pick one sensitive parameter and one security decision it controls, for example which account a profile endpoint returns.
2. Build the differential request: the value the control should see first or in its preferred location, and the value the application should act on in its preferred position.
3. Send the clean control request, the clean attack-value request, and the polluted request as a matched set.
4. Compare the three responses. A differential is confirmed only when the polluted response follows the attack value while the control's decision follows the benign value.
5. Repeat for each sensitive parameter class: identifier, role, price, redirect, filter, and file selection.
6. For each confirmed differential, reduce the request to the minimal form that still reproduces it.

### Phase 6 - Test WAF and filter differentials specifically

1. Establish the block baseline: send a known test payload as a single value and record the block response (status, body marker, request identifier if issued).
2. Deliver the same payload split across duplicates, across locations, and across encodings, one variable at a time.
3. For each variant, record whether the WAF blocked, the application accepted, both, or neither.
4. Keep only variants where the WAF decision and the application decision diverge; discard variants that merely evade logging.
5. Confirm the delivered payload actually executed or altered application behaviour; a request that passes the WAF but is neutralised by the application is not a bypass.
6. Document the exact layer pair involved: which component inspected which value, and which component acted on which value.

### Phase 7 - Test cache and forwarding differentials

1. Identify cached responses by repeating a clean request and comparing cache status headers and age.
2. Send a polluted request for a URL you control and observe whether the response is stored under the clean URL's key.
3. Check whether unkeyed parameters, duplicate parameters, or header values influence the stored response without influencing the key.
4. For server-side fetch or forwarding endpoints, test whether a duplicated host, path, or URL parameter changes the internal target while the edge validates the first value.
5. Stop cache work immediately if a stored response could be served to other users with content you did not intend to publish.

### Phase 8 - Validate, minimise, and hand off

1. Re-run every confirmed differential from a clean session to rule out session state as the cause.
2. Confirm the effect is attributable to parsing, not to caching, race conditions, or test-account permissions.
3. Capture the matched request set (baseline, blocked, polluted) and the response excerpts that show the decision change.
4. Classify each result: confirmed security differential, parsing inconsistency with no security effect, or no differential observed.
5. Write up findings in the Evidence -> Finding -> Path format from the reporting section.
6. List endpoints tested with no differential so coverage is auditable.

### Worked walkthrough - identifier differential on a profile endpoint (lab pattern)

This walkthrough is the canonical matched-set proof. It uses two test accounts only: Account A (id `1001`, the session owner) and Account B (id `1002`, a second test account). The endpoint is `GET /api/profile?id=<id>` behind a gateway that logs and authorises the first `id` it sees.

| Step | Request | Expected if no differential | Observed in the vulnerable pattern | What it proves |
|---|---|---|---|---|
| 1. Baseline A | `GET /api/profile?id=1001` with session A | Profile A returned | Profile A returned | Baseline and session ownership |
| 2. Baseline B direct | `GET /api/profile?id=1002` with session A | Denied or scoped to A | Denied | The single-value control enforces ownership |
| 3. Duplicate, A first | `GET /api/profile?id=1001&id=1002` | Denied, error, or Profile A only | Profile B returned; gateway log records `id=1001` | Control read first, application read last (or list element 2) |
| 4. Order swap | `GET /api/profile?id=1002&id=1001` | Same outcome as step 3 if order-independent | Profile A returned | Precedence is positional, not value-based |
| 5. Location swap | `id=1001` in query, `id=1002` in form body on the equivalent POST route | Denied or Profile A | Profile B returned on routes that merge body over query | Merged-map precedence, recorded separately from query-only precedence |
| 6. Minimal reduction | Remove every other parameter; keep only the duplicate pair | Differential disappears if another parameter caused it | Differential persists | Minimal reproducing request for the report |

Reading the result: steps 2 and 3 together are the finding. Step 2 shows the control works for a single value; step 3 shows the same control is satisfied by the first value while the application acts on the second. Step 4 prevents the most common false claim in HPP work — assuming last-wins from framework reputation without swapping order. If step 3 returns Profile A and step 4 returns Profile B, the application is first-wins and the gateway is the layer that diverges; the report must say so in that direction, not the reverse. If both orders return an error, record duplicate rejection as the observed rule and move on; rejection is a defence, not a bypass.

Second worked pattern — WAF split-concatenation (documented ModSecurity pattern in OWASP WSTG-INPV-04): the WSTG records an early case where a ModSecurity SQL-injection rule inspected values separately while the application concatenated them. The lab analogue is: (a) send the test string whole as a single value and record the block; (b) send it split across two occurrences of the same name; (c) confirm in the application response — not merely in the absence of a block — that the joined value was acted on. A pass without an application effect is not a bypass (see Common mistakes).

## Techniques

### Duplicate value precedence

| Variant | Construction | Condition where it matters | Signal of a differential | Edge case |
|---|---|---|---|---|
| First value wins | `?id=own&id=other` | Access check reads first, logic reads last or vice versa | Response follows one value while a log, error, or check follows the other | Some frameworks expose both values to different code paths in the same request |
| Last value wins | `?id=own&id=other` | Most common in PHP-style and many Java bindings | Swapping order flips the returned object | Order dependence must be proven by swapping, not assumed |
| Values concatenated | `?q=a&q=b` becomes `a,b` or `ab` | Search, filter, and signature inputs | Filter behaves as if a combined value was supplied | Concatenation with a comma can silently create a list the UI never offers |
| Values become an array | `?id=1&id=2` binds a list | Code expecting a scalar receives a list | Type error, first-element use, or bulk result set | Array reaching a comparison can make the comparison always false or always true |
| Duplicate rejected | Second occurrence raises an error | Strict parsers and some gateways | Error at the edge while the origin would accept, or the reverse | Error itself can leak framework and version detail |
| Cross-location precedence | Same name in query and body | Gateways inspect one location, apps merge locations | Body value acts while query value is logged or checked | Cookie values often outrank query values in merged parameter maps |

### Delimiter and separator tricks

| Trick | Construction sketch | Where it applies | Signal | Edge case |
|---|---|---|---|---|
| Semicolon separator | `?a=1;b=2` | Servlet-style containers and some proxies | Second parameter appears in application but not in edge logs | Semicolon in the path is a path parameter, a different mechanism |
| Encoded ampersand in value | Value contains `%26name%3Dvalue` | Double-decoding backends | A new parameter materialises after a second decode | Only fires when a component decodes after splitting |
| Encoded equals in name | Name contains `%3D` | Loose name matching | Parameter binds under a name the filter did not match | Can also break binding entirely; record the negative result |
| Comma list splitting | `?id=1,2,3` | Backends that split scalars into lists | Multiple objects returned from a single-value field | Legitimate list features look identical; check the API contract |
| Fragment truncation | Value followed by `#` | Components that strip fragments differently | Edge sees a longer value than the backend | Fragments are never sent by browsers, but server-side fetchers may keep them |
| Trailing delimiter | `?id=1&` or `?id=1;` | Hand-rolled parsers | Empty parameter changes binding or sorting of values | Usually benign; only relevant when it shifts precedence |

### Array and object construction from flat parameters

| Syntax family | Example shape | Framework behaviour to test | Security relevance | Signal |
|---|---|---|---|---|
| Empty brackets | `item[]=a&item[]=b` | Builds an ordered list | List reaches code written for a scalar | Bulk results or type errors |
| Indexed brackets | `item[0]=a&item[1]=b` | Builds a list or map by index | Index gaps or out-of-order indexes change selection | Chosen element differs from displayed element |
| Named keys | `user[role]=x` | Builds a nested object | Nested field reaches model binding | Privileged field set without appearing in the documented schema |
| Dotted names | `user.role=x` | Binds nested property by path | Same as named keys in a different syntax | Filter lists written for bracket syntax miss the dotted form |
| Deep nesting | `a[b][c][d]=x` | Recursive object construction | Parser depth limits differ per layer | Edge truncates, backend honours, or the reverse |
| Mixed scalar and array | `id=1&id[]=2` | Coercion rules decide the final type | Comparison and authorisation logic receive unexpected types | Intermittent behaviour between endpoints sharing a model |

### Encoding, case, and whitespace differentials

| Trick | What differs between layers | Typical target | Signal | Caution |
|---|---|---|---|---|
| Parameter name case | One layer is case-sensitive, the other is not | Allow and deny lists keyed by name | A cased variant bypasses a name-based filter but still binds | HTTP headers are case-insensitive by design; query names are not |
| Double encoding | Edge decodes once, backend decodes twice | Path and value filters | Payload inert at the edge, active at the backend | Confirm the backend effect, not just edge passage |
| Encoded delimiter | Delimiters hidden until a later decode | Parameter splitting | New parameters appear downstream | Overlaps with the separator family; attribute carefully |
| Whitespace padding | Trimming differs per layer | Name matching and value comparison | Padded name evades a list but binds after trim | Some stacks trim values but not names, or the reverse |
| Unicode equivalence | Normalisation form differs | Identifier matching | Two visually identical identifiers resolve differently | Keep proofs on your own test objects with non-ASCII names |
| Plus versus encoded space | Form encoding versus query encoding rules | Signature and search inputs | Same visible value hashes or matches differently | Relevant to signature coverage tests below |

### Location shifting

| Shift | Construction | Why it works | Signal | Edge case |
|---|---|---|---|---|
| Query to body | Move the sensitive value into a form or JSON body | Edge rules often inspect the query only | Block disappears, application behaviour unchanged | Some gateways inspect both; record which layer changed |
| Body to query | Move the value into the query string | Some frameworks merge locations with fixed precedence | Merged value overrides the body value | Logging exposure increases; use test values only |
| Header injection of a parameter | Supply the value in a custom or standard header the app reads | Frameworks that expose headers as parameters | Application acts on a value absent from query and body | Only relevant where the application is known to read that header |
| Cookie as parameter source | Set the name as a cookie | Merged parameter maps often include cookies | Cookie value wins over query and body | Cookie precedence is framework-specific; fingerprint it first |
| Path segment as parameter | Append `;name=value` or an extra segment | Containers parse path parameters separately | Edge route and application parameter disagree | Can also change routing; separate routing effects from binding effects |
| Method override interplay | Pair pollution with a method override parameter or header | Routing and authorisation may key on the original method | A read-shaped request performs a write-shaped action | Treat as its own finding if the override alone changes authorisation |

### WAF and filter bypass patterns

| Pattern | Idea | Precondition | Proof signal | Failure mode to rule out |
|---|---|---|---|---|
| Benign first, hostile last | Duplicate the parameter; control reads first, app reads last | Precedence differs between control and app | Block baseline blocks, polluted request acts on hostile value | App may read first too; then no differential exists |
| Hostile first, benign last | Reverse order for last-reading controls | Control reads last, app reads first | Same divergence in the opposite order | Order swap test is mandatory before claiming either pattern |
| Split across locations | Benign value in the inspected location, hostile in the uninspected one | Control inspects a subset of locations | Control logs the benign value, response follows the hostile one | Confirm the control truly ignores that location |
| Payload split across duplicates | Each duplicate carries a fragment; the app joins them | Concatenation behaviour fingerprinted earlier | Joined value triggers the application behaviour | Joining with a separator can neutralise the payload |
| Encoded duplicate name | Duplicate under an encoded or cased name | Name matching differs per layer | Filter counts one parameter, app binds two | May simply fail to bind; a non-result, not a bypass |
| Content-type shift | Same parameters under a different content type | Parser selection differs per content type | Filter tuned for one parser misses the other | Application may reject the content type outright |

### Logic confusion patterns

| Pattern | Parameter class | Confused decision | Minimal proof | Impact driver |
|---|---|---|---|---|
| Identifier confusion | Object or account ID | Which object is read or modified | Polluted request returns the second test account's object | Sensitivity of the object class |
| Role or flag confusion | Role, admin, verified, approved flags | Whether a privileged branch runs | Flag supplied by pollution changes the branch taken | Whether the flag alone is trusted |
| Price and quantity confusion | Price, discount, quantity, currency | What total is computed or charged | Displayed or checked total differs from the acted total | Whether payment or fulfilment trusts the acted value; never complete a real purchase as proof |
| Redirect confusion | Return URL, callback, next | Where the user or a server-side call is sent | Location header or server fetch follows the polluted value | Open redirect alone is low; chained trust raises it |
| Filter confusion | Status, owner, tenant filters | Which records a list returns | Polluted filter widens the result set to the second test tenant | Breadth of records reachable |
| Signature coverage confusion | Signed versus unsigned parameters | Whether integrity checks cover the acted value | An unsigned duplicate changes behaviour while the signature still verifies | Any security decision made on unsigned values |
| Sort and pagination confusion | Sort field, page size | Cost and exposure of a query | Polluted values force oversized or unsorted result sets | Mostly availability and information exposure; keep rates low |

### SSRF and forwarding helper pollution

| Variant | Setup | Differential sought | Signal | Guardrail |
|---|---|---|---|---|
| Duplicate URL parameter | URL parameter supplied twice to a fetch endpoint | Validator checks first, fetcher uses last | Internal test target reached by the fetcher only | Use only internal targets designated for the engagement or your own listener |
| Duplicate host header style parameter | Host-like parameter duplicated in a forwarding call | Edge routes on one value, backend connects on the other | Response originates from the second target | Never aim forwarding at third-party systems |
| Scheme duplication | Scheme-bearing parameter repeated | Allow list matches one scheme, fetcher honours another | Fetcher follows the unlisted scheme | Proof with a controlled endpoint, not a metadata service, unless the engagement explicitly authorises that check |
| Redirect plus pollution | Polluted parameter controls a redirect target that a fetcher follows | Combined trust failure | Server-side request lands on the polluted target | Stop at the first server-side hit on your listener |

### Cache-key pollution

| Variant | Key question | Test | Signal | Guardrail |
|---|---|---|---|---|
| Unkeyed parameter influence | Does a parameter change the response but not the key? | Request a controlled URL with and without the parameter and compare cache state | Second requester receives the first response variant | Use only URLs and content you control |
| Duplicate in key | Is only the first (or last) occurrence keyed? | Pollute a controlled URL and re-request it clean | Clean request returns the polluted response | Purge or expire the entry after the proof if the platform allows |
| Header influence | Does a header change the response without entering the key? | Vary one header on a controlled URL | Stored response reflects the header variant | Do not store content that would mislead other users |
| Normalisation gap | Do encoded and plain forms share a key but not a response? | Compare both forms on a controlled URL | Key collision between different responses | Record exact encodings used |

### Second-order and stored pollution

| Pattern | Where the value rests | Where it is re-parsed | Signal | Note |
|---|---|---|---|---|
| Stored query string | A saved link, webhook URL, or callback setting | A later server-side fetch or parse | Behaviour changes only when the stored value is used | Distinguish stored injection from pollution; pollution needs a parse differential at use time |
| Imported records | Bulk import or sync jobs | Downstream service parsing imported fields | A field harmless at import acts as multiple parameters downstream | Keep imported test records clearly marked and removable |
| Log and analytics replays | Captured request data | Replay, export, or admin tooling | Admin view or export treats one value as several | Lower severity unless a security decision consumes the replay |
| Signed payload reassembly | Webhook or callback payloads | Receiver rebuilding a parameter map | Receiver's map differs from the sender's signed map | Signature scope is the deciding factor |

### Framework and platform parsing profiles

Use these profiles as hypotheses to test, never as facts about the target. Always prove the behaviour on the target itself.

| Stack hint | Common duplicate behaviour | Common array behaviour | What to fingerprint first |
|---|---|---|---|
| PHP-style runtimes | Last value wins for scalars | `name[]` builds a list, `name[key]` builds a map | Scalar precedence, then bracket syntax |
| Servlet containers | First value wins from the single-value accessor | No native array syntax; repeated values exposed as a list to code that asks | Single-value versus multi-value accessors in different code paths |
| ASP.NET-style binding | Values may be joined or bound as collections depending on the target type | Indexed and named binding into models | Whether the bound model type is scalar, list, or complex object |
| Node with querystring-style parsing | Last value wins or values collect into a list depending on the parser | Parser-dependent; extended parsers build nested objects | Which parser and which mode the framework configured |
| Node with extended parsers | Bracket and dotted syntax build nested objects | Depth and array limits configurable | Nesting depth limits and prototype-adjacent key handling at proof level only |
| Python frameworks | Single-value access often returns the first or last depending on the library | Multi-value access returns a list | Which accessor the view uses versus which the middleware uses |
| Ruby frameworks | Last value wins for scalars | Bracket syntax builds nested hashes | Nested hash construction from flat parameters |
| API gateways | Often validate the first occurrence or the raw string | Usually no array construction; pass-through | Whether the gateway parses at all or only pattern-matches the raw request |
| WAF products | Inspect a normalised copy, rules vary by product | May inspect only the first or the joined value | How many decodes the WAF applies and which occurrence its rules evaluate |

### Chaining differentials safely

| Chain | First differential | Second step | Proof boundary |
|---|---|---|---|
| Pollution to access | Identifier precedence differs | Read the second test account's object | Stop at the read of one test object |
| Pollution to filter bypass | Filter parameter precedence differs | List returns records outside the test tenant filter | Stop at the smallest page that proves widening |
| Pollution to redirect | Redirect parameter checked in one location, used from another | Observe the Location header | Do not follow the redirect into third-party systems |
| Pollution to cache | Unkeyed duplicate influences a response | Clean request receives the stored variant | Controlled URLs only; note expiry or purge |
| Pollution to server-side fetch | URL parameter validated once, fetched from a duplicate | Controlled listener records the fetch | Stop at the first recorded hit |

Chaining rules:

- Prove each link separately before combining. A chain claim built on an unproven link is speculation.
- Report the first differential as the primary finding even when a chain exists; the chain raises impact, it does not replace the root cause.
- Never extend a chain into persistence, payment, or bulk access for proof. The differential plus one controlled effect is enough.

### Server and framework behaviour matrix for duplicate parameters (documented behaviours)

The table below consolidates documented defaults. It is a hypothesis generator, not evidence: versions, middleware, and parser settings change the result, so every row must still be proven on the target by order swapping. The anchor source is the OWASP WSTG-INPV-04 behaviour table, extended with vendor-documented accessors for each stack.

| Stack / component | Documented duplicate handling for `?color=red&color=blue` | Single-value accessor behaviour | Multi-value accessor | Notes that create differentials |
|---|---|---|---|---|
| ASP.NET (classic, IIS) | All occurrences concatenated with a comma: `red,blue` | `Request.QueryString["color"]` returns the comma-joined string | `GetValues` returns the separate values | Concatenation enables payload splitting: neither fragment alone matches a filter, the joined value does |
| ASP.NET Core / Kestrel | All occurrences preserved as `StringValues`; string conversion comma-joins | Model binding to a scalar `string` comma-joins; binding to `string[]` keeps both | `Request.Query["color"]` returns `StringValues` | The bound model type decides the outcome; two endpoints sharing a route but binding different types can disagree |
| PHP (Apache, php-fpm, nginx + PHP) | Last occurrence wins for scalars: `blue` | `$_GET['color']` returns the last value | No native list from plain repeats; `color[]` builds an array | `parse_str` follows the same last-wins rule for scalars; `max_input_vars` silently truncates very long parameter lists, which can drop a trailing control value |
| Java Servlet (Tomcat, Jetty) | First occurrence wins for the single-value accessor: `red` | `getParameter` returns the first value | `getParameterValues` returns all values in order; `getParameterMap` returns the array | Classic split inside one codebase: a filter calling `getParameter` and business code iterating `getParameterValues` (or the reverse) disagree without any second product involved |
| Node.js - `querystring` / Express `simple` parser | Repeated names collect into an array in current Node `querystring` behaviour; older and configured variants differ | Code expecting a string receives an array when duplicates arrive | Array is the native result | Type confusion is the main effect: string comparisons, template concatenation, and signature code each handle an array differently |
| Node.js - Express with `qs` (extended parser, the Express default for much of its history) | Bracket syntax builds nested objects and arrays; plain repeats become arrays | `req.query.color` may be a string, an array, or an object depending on syntax sent | Full parsed object | `qs` options matter: `parameterLimit`, `depth` (default 5), and `arrayLimit` (default 20) are documented `qs` settings; exceeding them changes shape and can diverge from a gateway that counted parameters differently |
| Python - Django | `QueryDict` is a `MultiDict`: single-value access returns the last value | `request.GET['color']` and `.get()` return the last value | `.getlist('color')` returns all values | Django and Flask therefore disagree with each other (see next row) — a Python gateway in front of a Python app is not automatically consistent |
| Python - Flask / Werkzeug | `MultiDict` single-value access returns the first value | `request.args.get('color')` returns the first value | `.getlist('color')` returns all values | Contradiction resolved: secondary summaries that say "Python returns first" and others that say "Python returns last" are both describing real frameworks — Werkzeug is first-wins, Django is last-wins. Record the framework, not the language |
| Python - Starlette / FastAPI | Built on a `MultiDict`-style structure; scalar-typed parameters take a single value and validation can reject or take one occurrence depending on the declared type | Pydantic-typed scalar vs `list` declaration changes the outcome | `query_params.get_list` equivalent via the underlying multidict | Declared type in the route signature is part of the parser; fingerprint per endpoint, not per application |
| Ruby on Rails (Rack) | Last occurrence wins for scalars; bracket syntax builds nested hashes | `params[:color]` returns the last scalar | Repeated `color[]` builds an array | Rack parsing of `a[b]` nesting is the mass-assignment-adjacent surface; a filter written for flat names misses nested forms |
| Go `net/http` + `net/url` | All occurrences preserved: `url.Values` is `map[string][]string` | `Values.Get(key)` returns the first value, or empty if absent | Direct map access returns the full slice | `Request.FormValue` uses the merged form (see below); `URL.Query().Get` is first-wins. Two idiomatic Go accessors in one handler can therefore disagree |
| Go merged form parsing | `ParseForm` merges URL query and POST body; for POST/PUT/PATCH the body parameters take precedence in `Request.Form` ordering | `FormValue` returns the first value in the merged map, i.e. the body value for those methods | `Request.Form[key]` returns body values first, then query values | Documented in the Go standard library: body-over-query precedence is a built-in cross-location differential to test on every Go target |
| Perl (legacy CGI) | Historically all values joined or returned as list in list context | Context-dependent | List context returns all | Mostly of historical interest; flag as outdated for modern-stack claims unless the target proves otherwise |
| API gateways and CDNs (generic) | Frequently no true parsing: pattern match on the raw query string, first-occurrence validation, or normalisation to a sorted single-value map | Varies by product and rule type | Varies | The gateway row is the least predictable; never copy a product claim from documentation into a finding — measure pass/block/forward behaviour directly |

How to use the matrix in an assessment:

| Step | Action | Output |
|---|---|---|
| 1 | Identify the stack only from what the target discloses (headers, errors, cookies, framework artefacts) | A short list of candidate rows, labelled as hypotheses |
| 2 | Run the duplicate pair in both orders on a harmless reflected or stored parameter | Observed precedence for that endpoint |
| 3 | Run the same pair through each accessor surface you can observe (reflected value, stored value, error type, list size) | Whether different code paths in the same request disagree |
| 4 | Compare observed behaviour to the matrix row | Match, mismatch (custom parser or middleware), or indeterminate — all three are reportable observations |
| 5 | Only then test a security-sensitive parameter | Differential mapped to a decision, per Phase 5 |

### HPP-to-impact catalogue

A duplicate parameter is only a finding when it changes a decision. This catalogue maps the differential to the decision it has historically controlled. Each row names the documented pattern class; the proof standard in the Workflow still applies to every row.

| Impact class | Layers that disagree | Parameter classes | Documented pattern | Minimal proof standard | Severity driver |
|---|---|---|---|---|---|
| WAF / filter bypass | WAF inspects each occurrence separately (or only the first); application concatenates or takes the last | Any parameter carrying an injection test string | OWASP WSTG-INPV-04 records the ModSecurity Core Rules impedance-mismatch case from the early HPP research period | Blocked single value + polluted value that the application demonstrably acts on | What the underlying injection reaches; HPP itself is the delivery, not the impact |
| Authentication / authorisation bypass | Access check reads one occurrence or location; action handler reads another | Object ID, account ID, `blogID`-style resource identifiers | OWASP WSTG cites the Blogger case: the check validated the first identifier while the action used the second, allowing action on another user's resource | Second test account's object returned or modified while the check value names the first test account | Sensitivity of the object class and whether writes are possible |
| Cache poisoning interaction | Cache key built from one occurrence (or the raw string); origin response generated from another | Any response-varying parameter on a cached URL | Cache-key pollution rows in this skill; the general class is key/origin interpretation mismatch | Controlled URL only: polluted response stored, then served to a clean request for the same key | Whether the poisoned URL is shared and whether the stored content is attacker-influenced |
| SSRF filter bypass | URL allowlist validator parses the first URL/host value; the fetcher resolves the last, or a duplicated host/scheme parameter | `url`, `host`, `callback`, `redirect_uri` on server-side fetch features | PortSwigger's server-side parameter pollution material covers overriding and injecting parameters in server-side requests to internal APIs (a sibling pattern: input embedded into a backend request without encoding) | Fetcher reaches the assessor's own listener or a designated internal test target using the second value while validation logged the first | Internal reachability of the fetcher; never aim at third-party systems |
| Price / business-logic manipulation | Display or check total computed from one occurrence; charge or fulfilment total computed from another | `price`, `amount`, `quantity`, `discount`, `currency` | The pattern class is logic confusion over duplicated commerce parameters; proofs must stop before a real transaction | Two totals demonstrably derived from the same request, using test products only; never complete a real purchase | Whether the acted total reaches payment or fulfilment |
| Rate-limit / quota confusion | Limiter keys on the first value of an identity or resource parameter; application acts on the second | Account, API key, resource identifiers on limited endpoints | Limiter/application precedence split; distinct from header-based rate-limit bypasses | A small, in-ceiling count showing the limiter counted value A while the action used value B; stop before any abusive volume | Low on its own; relevant when it enables another finding |
| Signature / integrity bypass | Signature covers the first occurrence or a canonical subset; application acts on an unsigned duplicate | Signed API parameters, webhook fields, payment callbacks | Signature-coverage confusion: the verifier's parameter map differs from the application's map | Unsigned duplicate changes behaviour while the signature still verifies, on test credentials only | Every decision made on the unsigned value |
| Filter / tenant widening | List endpoint's authorisation filter reads one occurrence; the query builder reads another | `tenant`, `owner`, `status`, filter fields | Filter confusion pattern | Result set includes the second test tenant's records in the smallest page that proves widening | Breadth and sensitivity of cross-tenant records |
| Open redirect escalation | Redirect validator checks the first `next`/`return` value; the redirector uses the last | Redirect and callback parameters | Redirect confusion pattern; impact rises when the redirect target is trusted by a downstream flow (for example an OAuth-style callback) | `Location` header follows the second value; do not follow it into third-party systems | Trust placed in the redirect by browsers, users, or federated flows |
| Second-order injection enablement | Stored value re-parsed as parameters by a later job, export, or internal call | Webhook URLs, saved links, imported records | Second-order rows in this skill | Behaviour changes only when the stored value is consumed, on records the assessor owns | What the consuming system does with the re-parsed values |

Proven-in-the-wild vs lab-only calibration:

| Claim type | Calibration |
|---|---|
| WAF impedance mismatch and authorisation splits | Proven in the wild historically: documented in OWASP WSTG-INPV-04 with named early cases (ModSecurity rules mismatch; Blogger identifier check) from the period following the original 2009 presentation by Luca Carettoni and Stefano di Paola at OWASP AppSec EU |
| Payload splitting across concatenated duplicates | Documented for concatenating stacks (ASP.NET family); elsewhere it is a lab hypothesis until the target's concatenation is proven |
| Cache and SSRF interactions | Real pattern classes, but target-specific: no generic claim survives without the controlled-URL or controlled-listener proof on that target |
| Exotic delimiter and Unicode tricks | Lab-only until observed; many are parser trivia with no security decision attached. Report as inconsistencies, not findings, when no decision changes |

### Client-side parameter pollution

Client-side HPP is the original 2009 framing (Carettoni and di Paola) and is distinct from the server-side layer split: the polluted value is embedded by the application into links, forms, or sharing URLs that the victim's browser then follows, so the extra parameter acts in the victim's session.

| Variant | Mechanism | Where to look | Signal | Proof boundary |
|---|---|---|---|---|
| Reflected link pollution | A page builds `href` targets by concatenating an unencoded parameter into a URL that already has parameters | Profile, election/voting, and action links built from a request parameter (the NDSS 2011 PAPAS study by Balduzzi et al. used exactly this voting-link pattern) | A supplied value containing an encoded `&name=value` appears unencoded in a generated link, adding or overriding a parameter in the target action | Demonstrate on the assessor's own session: the generated link carries the extra parameter; do not send trigger links to real users |
| Stored link pollution | The polluted value is saved (post, profile, listing) and the extra parameter materialises for every viewer of the generated links | Saved posts or listings whose outbound action links embed a stored field | Same signal, persistent across sessions | Own test content only, removed after the proof |
| Social-sharing pollution | Share widgets build a sharing URL from the page URL or a title parameter without encoding embedded delimiters | Share-to-social and share-by-email components (a case family already in the 2009 research, which examined sharing components on major sites) | The shared URL carries an attacker-chosen extra parameter (for example a different shared URL or text) when the victim shares | Prove the constructed share URL in the assessor's browser; do not publish the polluted share |
| DOM-based pollution | Client-side script parses `location.search` or `location.hash` with its own parser and merges the result into requests or DOM state | Single-page applications with hand-rolled query parsing, analytics and routing code | The script's parsed map differs from what the server or a standard parser derives from the same string (for example `#` handling, `;` handling, or duplicate handling in the script) | Browser-console evidence on a test page state; classify by what the script does with the divergent value |
| Form-action pollution | A form's `action` URL is assembled from an unencoded parameter, so a delimiter in the value adds parameters to the submission | Search and filter forms that reflect the current query into the action | Submission carries the injected parameter alongside the form fields | Own test submissions only |

Client-side detection notes: crawl the generated links and forms, not just the responses — the vulnerability lives in the constructed URL. The PAPAS research (NDSS 2011) automated this by injecting delimiter-bearing values and checking whether generated links gained parameters; the manual analogue is to use a unique marker parameter name and search every generated `href`, `src`, and `action` on the resulting page for it.

### Prototype pollution - adjacent class, kept separate (scoping note)

Scoping note: prototype pollution is NOT HTTP parameter pollution, despite the similar name. PortSwigger's server-side parameter pollution material and the OWASP WSTG prototype pollution test (WSTG-INJT-22) both state the two classes have very little in common. They are kept in this skill only so assessors do not conflate them in reports.

| Dimension | HTTP parameter pollution (this skill) | Prototype pollution (adjacent, out of scope for HPP findings) |
|---|---|---|
| Identifier | CWE-235; OWASP WSTG-INPV-04 | CWE-1321 (Improperly Controlled Modification of Object Prototype Attributes); OWASP WSTG-INJT-22 |
| Mechanism | Two parsers disagree on which occurrence of a repeated name wins | Unsafe recursive merge, clone, or path assignment copies attacker keys such as `__proto__`, `constructor`, `prototype` onto `Object.prototype` in a JavaScript runtime |
| Required condition | A second parser or accessor with different precedence | A merge/clone sink plus a later gadget that reads the polluted property |
| Typical impact | Control bypass, logic confusion (catalogue above) | Per WSTG-INJT-22: denial of service, security-logic bypass, or remote code execution on the server via a gadget; DOM XSS on the client via a gadget (the WSTG cites the Kibana case, CVE-2019-7609, as a server-side example) |
| Where bracket syntax overlaps | `a[b]=x` in HPP tests whether flat syntax builds a nested object the filter missed | The same syntax is only prototype pollution if the resulting keys reach a merge sink and modify the prototype — array/object construction alone is not prototype pollution |
| Correct handling in a report | Report as HPP with the layer pair named | Report separately under its own class, with the sink and gadget named; never file it as an HPP finding to inflate an HPP report |

Assessment rule: when bracket-syntax testing in a Node.js target suggests prototype keys are honoured, stop the HPP line, note the observation, and hand it to the dedicated `offensive-prototype-pollution` skill. Mixing the two classes in one finding is a reporting error.

### Detection methodology - differential testing discipline

| Principle | Practice | Why |
|---|---|---|
| Matched sets only | Every claim rests on a set that differs in exactly one variable: baseline, single-value control, polluted variant, order-swapped variant | Any second difference destroys attribution |
| Response oracles | Choose the oracle before sending: reflected value, stored value read back, object identity returned, error class, list size, `Location` target, cache status, listener hit | "The response looked different" is not an oracle |
| Negative controls | Include a duplicate pair of two benign values and a pair in reverse order | Separates precedence effects from value effects and from WAF keyword blocking |
| Layer attribution | For each variant, record the decision of each observable layer separately (gateway log or block page, cache status, application body) | A finding names a layer pair; unattributed divergence is an inconsistency note |
| Statistical care | Repeat timing-sensitive or cache-sensitive variants; rule out race and cache-warmth explanations before claiming a parsing cause (Phase 8) | Caches and load balancing mimic differentials |
| Coverage accounting | Log every endpoint x location x syntax family tried, including negatives | HPP coverage is auditable only if the negatives are listed |
| Automation limits | Scanners can flag duplicate acceptance; they cannot judge which decision changed. OWASP WSTG-INPV-04 likewise notes HPP testing is primarily manual because business-logic knowledge decides exploitability | Budget assessor time for the decision-mapping step; do not report scanner flags as findings |

Differential test battery per sensitive parameter (minimum):

| # | Variant | Question answered |
|---|---|---|
| 1 | Single benign value | Baseline |
| 2 | Single sensitive value | Does the direct control work at all? |
| 3 | Benign, then sensitive | Does the second occurrence act? |
| 4 | Sensitive, then benign | Does the first occurrence act? |
| 5 | Same pair split across query and body | Merged-map precedence |
| 6 | Same pair split across body and cookie | Cookie precedence in the merged map |
| 7 | Sensitive value split across two occurrences | Concatenation present? |
| 8 | Encoded-delimiter form of the sensitive value | Second-decode parameter creation? |
| 9 | Array form (`name[]`, indexed) of the sensitive value | Type change at the decision point? |
| 10 | Clean re-request after any cache variant | Was the effect stored under the clean key? |

### Framework fingerprinting via pollution behaviour

Pollution responses themselves fingerprint the stack, which is useful when headers are stripped. Each probe is harmless; the fingerprint is a hypothesis to cross-check, never a sole basis for a version claim.

| Probe | ASP.NET-family signal | PHP signal | Servlet signal | Python signal | Node signal | Go signal |
|---|---|---|---|---|---|---|
| `?x=AAA&x=BBB` reflected whole | `AAA,BBB` (comma join) | `BBB` | `AAA` via single accessor | Django `BBB`; Werkzeug `AAA` | Array rendering or `AAA,BBB`-style join in templates | `AAA` via `Get` |
| `?x[]=AAA` | Binds as collection element in model binding | Builds array (scalar access errors or changes type) | No native meaning; literal name or ignored | Usually literal name or ignored | `qs` builds an array under `x` | Literal key `x[]`, distinct from `x` |
| `?x[a]=AAA` | Binds nested model property | Builds associative array | Literal or ignored | Literal or framework-specific | `qs` builds nested object | Literal key `x[a]` |
| `?x=AAA;y=BBB` | Varies | Varies | Path/query semicolon handling historically splits in servlet-style stacks | Varies | Varies | Semicolon in query is rejected by Go `net/url` `ParseQuery` (documented: semicolons in query return an error and the pair is dropped by `URL.Query`) |
| Very many parameters | Varies | Silent truncation at `max_input_vars` (default 1000 in PHP documentation) | Container limits vary | Framework limits vary | `qs` `parameterLimit` changes shape | No default truncation in `url.Values` parsing |
| Cross-location POST (query `x=AAA`, body `x=BBB`) | Merged collections reflect both | Body and query live in separate superglobals; code chooses | `getParameter` merges query and body, query first in the servlet specification ordering for the single value | Framework-dependent | `req.query` and `req.body` are separate objects; merging is application code | `FormValue` returns the body value (body precedence in `Request.Form`) |

Fingerprinting cautions: middleware (a WAF normaliser, a framework plugin, a reverse proxy that rewrites the query) can imitate another stack's signature. Report the fingerprint as "behaviour consistent with X" and keep the security finding independent of the fingerprint.

### Defence deep dive - parser normalisation and allowlist design

| Defence layer | Design rule | Verification test for the assessor |
|---|---|---|
| Edge rejection | Reject (400) any request where a name declared single-valued in the API contract appears more than once in any location, counting after one decode | Send each sensitive name twice per location; every variant must 400, including encoded-name variants |
| Single parse point | Parse once at the edge into a typed parameter object; downstream layers consume the object and never re-parse the raw string | A raw duplicate that the edge accepted must not be re-interpretable downstream; test with a value that only a second decode would activate |
| Allowlist design | The contract lists, per endpoint: allowed names, location, type, cardinality (exactly one / list), and value grammar. Anything outside the list is rejected, not ignored | Undocumented names, bracket forms of scalar names, and dotted forms must all reject — "ignored" extra parameters are tomorrow's merged-map surprise |
| Canonical name matching | Compare names after exactly one decode, case-sensitively, with no trimming; reject names that differ from the canonical name only by case, encoding, or padding | Cased, padded, and encoded-name duplicates from Phase 4 must all reject or bind identically to the canonical name |
| Decode discipline | Decode exactly once; reject values that still contain encoded delimiters (`%26`, `%3D`, `%3B`) in positions where a delimiter would change parsing downstream | Double-encoded delimiter battery must not create a parameter at any layer |
| Cache key construction | Build the key from the canonical parsed map (sorted names, single values, declared list order), plus every response-varying header | Encoded and plain forms of the same canonical request share one key; different canonical maps never share a key |
| Signature coverage | Sign the canonical map; verification rejects any request whose raw form parses to more than the signed map | Unsigned duplicate of a signed name must fail verification |
| Framework settings | Pin parser options explicitly: `qs` depth/array/parameter limits, PHP `max_input_vars` awareness, Django/Flask accessor discipline (one accessor used consistently), Go handlers using either `Get` or full-slice validation for sensitive names — never an unexamined mix | Configuration review plus the Phase 2 battery re-run after the settings change |
| Logging | Log the canonical parsed map and the precedence rule applied, alongside the raw request | Incident review can reconstruct the effective values without reimplementing the parser |

### JSON, multipart, and header pollution variants

Duplicate handling does not stop at the query string. Each structured format has its own duplicate semantics, and gateways frequently parse a different format than the one they inspect.

| Format / location | Duplicate semantics to fingerprint | Differential that matters | Test sketch | Note |
|---|---|---|---|---|
| JSON duplicate keys | RFC 8259 says names SHOULD be unique and that behaviour for duplicates is unpredictable; in practice most parsers take the last value, some take the first, and streaming parsers can expose both to different consumers | Gateway or schema validator reads the first key; the application's object mapper binds the last (or the reverse) | Send an object with the sensitive key twice, values benign then sensitive, then swapped | Record the parser pair, not just "JSON HPP": validator library and application mapper are usually different code |
| JSON case and Unicode keys | Keys differing only by case or by Unicode normalisation form are distinct keys to a strict parser and the same key to a case-folding or normalising mapper | Filter allowlist sees a new key; the mapper overwrites the canonical field | Duplicate the field under a case variant and under a composed/decomposed Unicode variant | Keep proofs on test objects; this is the JSON analogue of the name-case battery in Phase 4 |
| Nested JSON arrays vs flat duplicates | A field declared as a scalar that receives an array (or a one-element array) is coerced differently per mapper | Authorisation compares the array form; business logic uses element zero | Send scalar, one-element array, and two-element array forms of the same field | Same type-confusion family as query-string array binding; attribute to the mapper, not to HPP precedence, when no second parser is involved |
| Multipart duplicate fields | Servlet and framework multipart parsers expose parts as lists; single-part accessors take the first part in several common stacks | Upload validation inspects the first file or field part; processing uses a later part | Two parts with the same field name: benign file first, test file second, then swapped | File-content proofs use harmless test files only; the finding is the part-selection split, not the file content |
| Multipart filename parameters | `filename` appears inside `Content-Disposition` parameters, a parameter syntax inside a header-like line | Part-header parsing (quoted-string, encoding) differs between the gateway and the framework | Filename values containing semicolons, quotes, and encoded characters in test files | Overlaps the cookie/header quoted-string family; record which parser split the parameters |
| Duplicate headers | HTTP forbids or merges duplicates depending on the header: many stacks comma-join repeated headers, some take the first, some the last, and intermediaries may add their own copy | A security header decision (client IP, host, content length handling aside) is made from one copy while the application reads another | Send a non-sensitive decision header twice with two test values and observe which the application echoes or logs | Header smuggling is a different class; this row is only about value selection for the same header, not about message boundaries |
| Cookie duplication | The same cookie name can appear twice in one `Cookie` header, and RFC 6265-era parsers plus legacy RFC 2109 handling (including the `$Version` downgrade documented by PortSwigger Research in 2024) disagree on ordering and quoting | Session, preference, or authorisation cookies read differently by the edge and the application | Two cookies with the same name and different test values; then the `$Version`-prefixed form on stacks that support it, in a lab only | Cookie proofs use test accounts only; a session-cookie split that changes identity is a critical finding and stops further testing until reported |
| Path parameters (matrix parameters) | Servlet-style containers parse `;name=value` inside a path segment as path parameters, separate from the query string | Router matches the clean path; the application reads a path parameter the router and WAF never modelled as a parameter | Append `;test=marker` to a test path segment and observe routing vs binding | Separate routing effects from binding effects before claiming either (see Common mistakes) |

### Human-learning layer - reading a stack from its mistakes

Experienced assessors recognise HPP surfaces from how a target fails, before any sensitive parameter is touched. This layer is pattern recognition trained on the batteries above, stated so a learner can practise it deliberately.

| Observation during harmless probing | What it usually means | Next deliberate probe |
|---|---|---|
| A duplicate harmless parameter produces a 500 with a type error naming a list or array | The framework happily built a list and handed it to scalar code | Test whether any security comparison sits behind the same binding (identifier, flag) — with test values only |
| The reflected value shows a comma that was never sent | A concatenating accessor (ASP.NET family signal) | Payload-splitting battery: two benign fragments whose join is observable |
| Swapping order changes nothing, but splitting across query and body changes everything | Per-location parsers agree; the merged map is where the action is | Map merged-map precedence for every location pair before touching sensitive names |
| The WAF block page names a parameter value the application never echoes | The WAF's parsed copy is visible — a free oracle for its precedence | Craft the matched set so the WAF's named value is the benign one, then verify the application effect |
| Errors differ between the form-encoded and JSON forms of the same route | Two parser stacks serve one route | Run the full battery per content type and report per content type; never generalise across them |
| A gateway strips a second occurrence in its log but the application acted on it | The gateway normalises for display, not for forwarding — the raw request reached the origin | Confirm with the cache/forwarding battery whether the raw or normalised form is forwarded |

Deliberate practice loop for this skill (lab only): pick one open-source application per major stack row in the behaviour matrix, run the ten-variant battery from Detection methodology, and write the observed matrix before consulting documentation. The skill is learned when the observed matrix stops surprising you. Do not practise on third-party sites.

### Extended worked walkthrough - cache interaction on a controlled URL

| Step | Request (all on a URL and content the assessor controls) | Observation sought | Decision |
|---|---|---|---|
| 1 | Clean `GET /lab/page?view=plain` twice | Second response shows a cache hit (`Age` or cache-status header) and identical body | Confirms the URL is cacheable |
| 2 | `GET /lab/page?view=plain&view=marked` where `marked` changes the body on the origin | Body shows the `marked` variant | Origin used the second occurrence (or the list) |
| 3 | Clean `GET /lab/page?view=plain` again | If the body is the `marked` variant, the cache stored the polluted response under the clean key | Differential confirmed: key used the first occurrence, origin used the second |
| 4 | Purge or wait for expiry; re-request clean twice | Clean body returns and is served from cache | Proof contained; record the purge/expiry in the report |
| 5 | Repeat steps 2-3 with the order swapped | Outcome flips or disappears | Attributes the effect to precedence, not to the value `marked` itself |

Stop conditions for this walkthrough: if the URL is not fully controlled, if other users can request it during the test, or if the stored content would mislead anyone, the walkthrough is not run. A cache finding that can only be proven on a shared production URL is reported as a code/configuration observation with the proof gap stated, not proven live.

### Parameter inventory and decision-mapping template

Use this template during Phase 1 and Phase 5. One row per sensitive parameter; the row is complete only when the decision column names a real check the assessor observed.

| Endpoint | Parameter | Location(s) accepted | Declared type / cardinality | Decision it controls | Control layer | Acting layer | Battery result (variant numbers) | Classification |
|---|---|---|---|---|---|---|---|---|
| (example) `/api/profile` | `id` | Query, body | Scalar, exactly one | Which profile is returned | Gateway authorisation log | Application handler | 3 acts on second value; 4 flips | Confirmed differential |
| (example) `/search` | `q` | Query | Scalar | Filter keyword only | None observed | Search builder | 7 joins with comma | Inconsistency, no security effect |
| (example) `/checkout/preview` | `amount` | Body | Scalar | Preview total vs charged total | Preview validator | Fulfilment preview | No divergence in 1-10 | No differential observed |

Classification vocabulary (use exactly these three, so reports are comparable across assessors):

| Classification | Meaning | Report placement |
|---|---|---|
| Confirmed security differential | A matched set proves a control and an action read different values and the action's value changed a security outcome | Finding, with Evidence -> Finding -> Path |
| Parsing inconsistency, no security effect | Parsers demonstrably differ, but no security decision consumes the divergent value | Observation section; explicitly not a vulnerability |
| No differential observed | The full battery produced one deterministic value at every observable layer | Coverage note, with the battery numbers tried |

### Session, tenant, and identity parameters - special handling

| Parameter family | Why it is special | Extra test | Extra guardrail |
|---|---|---|---|
| Session identifiers in parameters (legacy designs that accept a session ID as a query or body parameter) | A duplicate can split the authenticated identity from the authorised identity inside one request | Duplicate with the second test session's identifier in each position, on a harmless read endpoint | Two test sessions only; if identity actually switches, stop and report — do not browse the second session beyond the single proof response |
| Tenant / organisation selectors | Often trusted after a single check at the edge and then used as a database filter deep in the application | Cross-tenant read with the second test tenant, smallest page size | Never widen to a list that includes real tenants; use a filter that can only match the two test tenants |
| Role and privilege flags supplied by the client | A well-built application ignores client-supplied flags entirely; pollution matters only when a flag is checked in one location and honoured from another | Flag in query vs body vs cookie, each alone, then duplicated across locations | A flag that works as a single value is a direct authorisation finding, not an HPP finding — report it as such and use HPP only to explain any filter evasion |
| API version selectors | Version parameters can route to an older, less-checked implementation of the same endpoint | Duplicate version values in both orders; compare the control set on each routed version | Older-version behaviour is in scope only if the engagement scope includes it; record the routing explicitly |
| Locale and content-negotiation parameters | Usually harmless, but they select templates, email content, and sometimes the domain used in generated links | Duplicate locale values where generated links or emails are produced | Generated-email proofs go to assessor-controlled mailboxes only |

### Rate, cost, and safety limits for pollution batteries

| Activity | Ceiling used in this skill | Rationale |
|---|---|---|
| Duplicate/order variants per parameter | The ten-variant battery, plus reductions | Covers precedence, location, concatenation, and encoding without fuzzing volume |
| Cache variants | Controlled URLs only, one store-and-check cycle per hypothesis | Each extra cycle risks serving test content more widely |
| Listener-based forwarding tests | First recorded hit ends the test | One hit proves which value the fetcher used |
| Automated generation | Only to enumerate the battery mechanically at the recorded engagement rate ceiling | HPP is a judgement test; volume adds risk, not coverage |

### Retest and fix-verification battery

After a fix, the assessor re-runs the identical matched sets. A fix is verified only when every previously divergent variant now produces one deterministic outcome at every layer.

| Fix pattern claimed by the fixer | Verification that must pass | Common incomplete fix it catches |
|---|---|---|
| Reject duplicates at the edge | Battery variants 3-6 and 8 all reject, including encoded-name and cross-location forms | Edge rejects query duplicates but the application still merges a body duplicate on a route the edge does not inspect |
| Parse once and pass a typed object | A second-decode value (variant 8) is inert at every downstream layer | The typed object is built, but one legacy handler still reads the raw query string |
| Canonical allowlist per endpoint | Undocumented names, bracket forms, and dotted forms of scalar fields all reject | Allowlist checks names before decoding, so an encoded name still slips a second value through |
| Framework parser settings tightened | Array and nesting variants (variant 9) produce the declared scalar behaviour or a rejection | Settings applied to one service instance or one content type only |
| Cache key rebuilt from the canonical map | The cache walkthrough steps 2-3 no longer store the polluted variant under the clean key | Key fixed for query parameters but a response-varying header is still unkeyed |
| Signature covers the canonical map | An unsigned duplicate of a signed name fails verification | Verifier canonicalises differently from the signer, re-creating a smaller differential — re-run the full battery against the verifier specifically |

Record the retest with the same variant numbers as the original finding, so a reader can diff the two runs line by line. A retest that uses different requests than the proof is a new test, not a verification.

### Reporting severity calibration for HPP findings

| Confirmed effect | Typical calibration | What raises it | What lowers it |
|---|---|---|---|
| Authorisation split reaching another test account's sensitive object (read) | High | Write is also possible; object class is financial, medical, or credential material | Object is the assessor's own low-sensitivity test data by design and no path to real data classes is shown |
| Authorisation split reaching a write or state change | High to Critical, per the engagement's scale | Irreversible actions, payment or privilege changes | Action requires a second independent control that was not bypassed |
| WAF bypass delivering a proven underlying injection | Severity of the underlying injection | The injection reaches data or execution | The delivered value is neutralised by application validation (then there is no bypass finding at all) |
| Cache storage of a polluted variant on a shared URL | Medium to High | Stored content is attacker-controlled and the URL is high-traffic | Controlled URL only, short TTL, purge confirmed |
| SSRF validator/fetcher split reaching a designated internal test target | High | Fetcher can reach metadata or internal APIs in the real deployment (state only what the scope proved) | Fetcher is egress-restricted to the test listener pattern |
| Price/total divergence on test products | Medium to High | The acted total reaches a real payment or fulfilment step in the design | Divergence exists only in a preview that is recomputed authoritatively later |
| Parsing inconsistency with no decision attached | Informational | A roadmap change would attach a decision to the parameter | Nothing — it stays informational until a decision consumes it |

Severity is argued from the decision controlled and the data class reachable, never from the cleverness of the encoding. A one-line duplicate that switches accounts outranks an exotic Unicode construction that changes nothing.

### Adversary grounding

Public adversary knowledge for HPP is thinner than for injection classes, and this skill does not inflate it. Grounding, stated precisely:

| Source | What it actually supports | How this skill uses it |
|---|---|---|
| MITRE ATT&CK T1190 (Exploit Public-Facing Application) | Adversaries exploit weaknesses in internet-facing applications for initial access; HPP is one of many input-handling weaknesses that can sit under this behaviour, but ATT&CK has no HPP-specific technique | Findings may be mapped to T1190 only when the differential actually yields access; the mapping is the assessor's, not ATT&CK's endorsement of an HPP technique |
| MITRE ATT&CK T1562 (Impair Defenses), including T1562.001 (Disable or Modify Tools) | Adversaries impair security tools so their activity is not detected or blocked; WAF-bypass via parser differential is conceptually adjacent — the tool is not disabled, it is shown a different value | Use only as an analogy in reporting WAF differentials; do not claim the adversary "disabled" the WAF |
| CWE-235 and CWE-436 | The weakness taxonomy for extra-parameter handling and interpretation conflict between components | Primary taxonomy anchors for findings in this skill |
| CAPEC attack-pattern catalog (parameter-delimiter injection family) | Describes injecting delimiters to manipulate parameter parsing as a known pattern class | Supports treating delimiter injection as a recognised pattern, not a novel discovery |
| OWASP WSTG-INPV-04 case history | Documents that the class was exploited against real systems soon after its 2009 publication (filter mismatch and the Blogger authorisation case) | Establishes proven-in-the-wild status for the two oldest impact rows in the catalogue, and only those rows |
| Balduzzi et al., NDSS 2011 (PAPAS study) | Large-scale measurement found exploitable client-side HPP on real popular sites at the time of the study | Historical measurement, flagged as dated: it proves the class was widespread in 2011, not its prevalence today. Do not quote its percentages as current statistics |

What adversaries demonstrably do, without embellishment: scanner and proxy tooling in routine use sends duplicate and delimiter-bearing parameters when probing WAFs and access controls, because the technique is in every major testing guide. There is no public evidence base for attributing HPP exploitation to a named threat group, and this skill makes no such attribution. Lab-only tricks (exotic Unicode, deep-nesting edge cases) stay labelled lab-only until a target proves them.

## Tooling

> [!TIP]
> Use ordinary, verifiable tooling. No specialised local setup is assumed.

| Task | Tool | How it is used here |
|---|---|---|
| Manual request crafting | Browser developer tools and a plain text editor | Build matched baseline, blocked, and polluted request sets and keep them side by side |
| Request interception and replay | Burp Suite, driven through Burp MCP where available | Intercept, duplicate parameters, replay variants from Repeater, and compare responses in Comparer |
| Bulk variant generation | Burp Intruder or a short script in your terminal language of choice | Generate order, encoding, and location variants from one seed request; keep rates inside the recorded ceiling |
| Command-line probing | curl in a terminal | Scripted matched sets with explicit headers and content types; save raw requests and responses |
| Response diffing | diff tooling in the terminal, or Burp Comparer | Prove that only the intended variable changed between matched requests |
| Cache observation | curl with verbose headers | Track cache status, age, and vary behaviour across polluted and clean requests |
| Server-side fetch observation | A listener or callback endpoint you control | Confirm which value a fetcher acted on without touching third-party systems |
| Note keeping | Engagement notes or a spreadsheet | Maintain the parsing matrix, per-endpoint coverage, and the gate record from the authorization section |
| Encoding helpers | Browser console, curl, or standard library functions | Produce single and double encodings reproducibly and record the exact bytes sent |

Tooling rules:

- Prefer replaying a captured real request over hand-writing one; hand-written requests often differ in headers the framework keys on.
- Change one variable at a time. A variant that changes order, encoding, and location at once cannot attribute its result.
- Save raw traffic for every claimed differential. A screenshot of a response is not a substitute for the request that produced it.
- If Burp MCP is unavailable, the same steps work manually in Burp Suite or with curl alone; the methodology does not depend on one driver.

## Evidence & reporting

Report every result in the Evidence -> Finding -> Path format.

### Evidence

Include, for each claimed differential:

- The gate record summary: target, scope reference, accounts used.
- The matched request set: clean baseline, single-value attack request (and its block or rejection where relevant), and the minimal polluted request, each as raw HTTP.
- The corresponding responses: status, relevant headers, and the body excerpt that shows the decision outcome.
- The parsing matrix rows that support the claim: which layer reads which occurrence, location, or encoding.
- Timestamps and the test account identifiers used, with all real user data redacted.
- A reproduction note stating how many times the differential reproduced and from what session state.

### Finding

State the finding in one short paragraph:

- Which parameter, on which endpoint, parsed differently by which two layers.
- Which security decision the differential controls.
- What the proof demonstrated, at proof-of-concept level, and what it did not attempt.
- Severity reasoning based on the decision controlled and the data class reachable, not on hypothetical chains.

### Path

Give the path an engineer can follow:

1. The exact request sequence to reproduce, in order.
2. The expected result at each step for a vulnerable build.
3. The expected result at each step after a correct fix.
4. The parsing rule the fix should enforce (single value, reject duplicates, or a documented precedence applied identically at every layer).
5. A retest request set the fixer can run without your notes.

### Coverage note

Close the report with endpoints tested and no differential found, the locations and encodings tried on each, and any endpoint you could not test and why. Coverage honesty is part of the deliverable.

## Defence notes

For defenders and fixers reviewing a finding:

- Reject duplicate occurrences of security-sensitive parameters at the edge and in the application, with the same rule in both places. Silent precedence is the root cause of most HPP findings.
- Parse once, centrally. Every layer that re-parses raw input independently is a differential waiting to be found. Pass a typed, already-parsed parameter object between layers.
- Never let a WAF be the only control for a parameter the application also interprets. The application must validate the final value it acts on.
- Bind parameters explicitly by name, type, and location. Disable automatic binding of unexpected array, object, or dotted syntax for fields that should be scalars.
- Treat parameter names as case-sensitive and reject names that differ only by case, encoding, or surrounding whitespace from the canonical name.
- Decode exactly once, at a known point, and reject values that still contain encoded delimiters after that decode.
- Build cache keys from the exact normalised parameter set that produced the response, and include any header that influences the response.
- Cover every security-relevant parameter in request signatures, and reject unsigned duplicates of signed names.
- Log the parsed parameter map the application acted on, not only the raw request line, so investigations see the effective values.
- Add regression tests that send each sensitive parameter twice, in two locations, and under two encodings, and assert a single deterministic outcome.


Additional defence verification checklist (for the fixer's self-test before requesting a retest):

| # | Check | Pass condition |
|---|---|---|
| 1 | Every endpoint's contract declares cardinality for each parameter | No parameter has an undocumented duplicate behaviour |
| 2 | Duplicate rejection returns the same status and error shape at the edge and in the application | No layer silently applies precedence while another rejects |
| 3 | Parser options are pinned in configuration and covered by a configuration test | A dependency upgrade that changes a parser default fails a test, not production behaviour |
| 4 | Generated links and form actions encode every embedded parameter value | The client-side battery finds no delimiter breakout in generated URLs |
| 5 | Server-side fetch code builds backend requests from a parameter map with explicit encoding, never by string concatenation of raw input | The PortSwigger-style injection, truncation, and override probes are all inert |
| 6 | Cache keys are derived from the canonical map in code review and in the live cache walkthrough | Both reviews agree; a live divergence overrides a code-review pass |


Note on scope discipline: when a battery reveals a differential on a parameter that also carries a direct injection, a direct authorisation flaw, or a prototype-pollution sink, file each class separately and cross-reference the evidence sets. Bundling classes hides the fix each one needs.

### OAuth 2.0 and OpenID Connect duplicate parameters

Federated-login endpoints are the highest-value HPP surface in many estates,
because the parameter set *is* the security decision: which client, which
redirect target, which scopes, which account the resulting token belongs to.
They also come with a normative baseline most application parameters lack.
RFC 6749 states, for both the authorization endpoint (§3.1) and the token
endpoint (§3.2), that request and response parameters **MUST NOT** be included
more than once, that parameters sent without a value are treated as omitted,
and that the authorization server must ignore unrecognized parameters. A
server that silently applies first-wins or last-wins to a duplicated OAuth
parameter is therefore not merely inconsistent — it is non-conformant in a way
a report can cite precisely. That still does not make acceptance a finding:
the finding is a duplicated parameter changing an authorization outcome.

| Parameter | Endpoint | Differential to test | Oracle that proves it | Guardrail |
|---|---|---|---|---|
| `client_id` | Authorization and token | Edge or consent screen resolves one client; token issuance binds another | Consent screen names client A; issued token's audience/client claim names client B (test clients only) | Register both clients yourself; never borrow a production client ID |
| `redirect_uri` | Authorization | Validator checks the first value against the registered list; the redirector uses the second | `Location` header of the authorization response, observed without following it to a third party | Point the second value at a listener you control, or stop at the `Location` header |
| `response_type` | Authorization | One layer reads `code`, another reads a token-bearing type | Response shape: code in query versus token in fragment, on a test account | Do not harvest a live token into evidence; record its presence and shape, then revoke |
| `scope` | Authorization and token | Consent displays a narrow scope set; the granted token carries the wider duplicate | Granted scope in the token response or introspection result versus the consent screen | Request only scopes your test client is entitled to hold |
| `state` / `nonce` | Authorization | CSRF/replay binding checked against one occurrence, echoed from the other | Returned `state` value versus the value the client session generated | A mismatch that the client accepts is a client finding; a mismatch the server manufactures is a server finding — say which |
| `code` | Token | Redemption consumes one occurrence; replay detection records the other | Second redemption of the same test code succeeding, or failing against the wrong record | Test codes only, redeemed inside their normal lifetime |
| `grant_type` | Token | Routing or client-authentication policy keyed on one value; handler dispatched on the other | Error class or token shape inconsistent with the declared grant | Stay inside grants your test client may use |
| `code_verifier` (PKCE) | Token | Verifier checked against the challenge for one occurrence; a second occurrence ignored or substituted | Token issued when the *checked* verifier is wrong but a duplicate is right, or the reverse | Proves the check reads a different occurrence than the audit log does |

Geometry matters as much as precedence. The same parameter can arrive in the
query string, in a form body (token endpoint, or `response_mode=form_post`),
in the fragment of a redirect response, and — in deployments that support
pushed authorization requests or signed request objects — inside a second,
separately parsed container whose contents are supposed to override or
replace the outer parameters. Each container is another parser. The test
matrix is therefore: duplicate inside one container, duplicate across
containers, and outer-versus-inner disagreement where the inner container is
signed. A signed inner object that the server merges with unsigned outer
parameters instead of treating as authoritative is the OAuth form of the
signature-coverage confusion catalogued earlier, and it is proven the same
way: an unsigned duplicate changes the outcome while the signature still
verifies.

Two interpretation rules keep OAuth HPP reports honest:

- **Rejection is conformance.** An authorization server that rejects a
  duplicated parameter with `invalid_request` is behaving as RFC 6749
  intends. Record it as a negative result and move on; do not escalate into
  encoding tricks against a conformant endpoint unless a second layer in
  front of it (gateway, WAF, consent UI) demonstrably parses differently.
- **The consent screen is a layer.** If the consent UI renders the first
  `scope` or `client_id` and the token endpoint honours the second, the
  victim is the consenting user even when every server-side check is
  internally consistent. Capture both artefacts — screen and token — because
  neither alone shows the differential.

### Schema-driven APIs: OpenAPI serialization as a parser contract

Where an API is described by an OpenAPI document, the document itself defines
how multi-valued parameters are supposed to arrive, and a gateway or
validator generated from that document becomes one parser while the framework
remains another. OpenAPI parameter serialization is governed by `style` and
`explode`: `style` defines how values are delimited, `explode` defines
whether arrays and objects generate separate parameters per item or property.
The defaults are the trap — query parameters default to `style: form` with
`explode: true`, so an array is repeated keys (`?tag=a&tag=b`), while most
other locations default to `explode: false`, so the same array is one
comma-joined value.

| Declared serialization | Wire form for `[a, b]` | What a mismatched layer does | Test |
|---|---|---|---|
| Query `form`, `explode: true` (the default) | `?tag=a&tag=b` | A validator expecting a scalar sees a duplicate and may check only the first; the framework binds both | Duplicate a *scalar-declared* parameter and see whether the validator or the handler notices |
| Query `form`, `explode: false` | `?tag=a,b` | A framework that splits commas binds a list the validator treated as one string | Send the comma form and the repeated form; compare result sets |
| `spaceDelimited` / `pipeDelimited` | `?tag=a%20b` / `?tag=a\|b` | Delimiter handling exists in one layer only; the other sees a single opaque value | One value containing the delimiter versus two repeated values, matched pair |
| `deepObject` | `?filter[status]=x&filter[owner]=y` | Bracket syntax builds an object in the framework while the validator sees unknown flat names; nested-object behaviour is undefined in the specification, so implementations diverge legitimately | Add a nested property the schema does not declare and see whether it binds |
| Path `label` / `matrix` | `/users/.a,b` / `/users/;id=a;id=b` | Router, gateway, and framework split the path segment differently | Matrix form with a duplicated name inside one segment |
| Header / cookie `form` | Comma-joined or repeated header lines | Header joining rules (comma concatenation) collide with list syntax | Repeated header versus comma-joined header, same values |

The assessment procedure is contract-first: extract every parameter whose
schema type is array or object, plus every scalar parameter a security
decision depends on, and record the declared `style`/`explode` pair. Then
send each parameter in its declared form (baseline), in the *other* canonical
form (repeated instead of joined, or joined instead of repeated), and
duplicated with two different values. Three outcomes matter: the validator
rejects what the framework would accept (availability and consistency note),
the validator accepts and checks one value while the handler acts on another
(the finding), and both layers agree (negative result). Generated clients
make this surface larger than it looks: a client library that serializes an
array as repeated keys against a server documented as comma-joined produces
duplicates in legitimate traffic, which normalises duplicate acceptance in
logs and hides the malicious case inside the benign one.

### GraphQL and JSON-body parameter duplication

JSON looks immune to HPP because it has no query-string grammar, but it has
two duplication surfaces of its own. First, duplicate keys inside one JSON
object: the JSON grammar permits an object to contain the same name twice,
and parsers resolve it differently — most keep the last occurrence, some keep
the first, strict parsers reject. Second, the same logical parameter arriving
in two JSON-adjacent places at once: a GraphQL operation sent by GET with
`query`, `variables`, and `operationName` in the query string versus by POST
with the same fields in a JSON body, or a REST endpoint that accepts a field
both as a query parameter and as a JSON body property and merges them.

| Surface | Construction | Differential sought | Oracle |
|---|---|---|---|
| Duplicate JSON keys | `{"id":1001,"id":1002}` in one body | Gateway/WAF JSON parser and application parser keep different occurrences | Object returned follows one ID while the gateway log or rule evaluation recorded the other |
| Duplicate keys, nested | Duplicated key inside a nested object or inside `variables` | Shallow inspection at the edge, deep binding in the application | Nested value acted on differs from the value any shallow check could have seen |
| GraphQL GET versus POST | Same operation with `variables` in the query string and a conflicting body | Transport layer merges or prefers one source; authorization middleware reads the other | Resolver receives variables from the source the middleware did not check |
| `operationName` duplication | Two operation names, or a name in query and body | Persisted-query lookup or allowlist keyed on one name; executor runs the other operation | Executed operation differs from the allowlisted one, proven by response shape on test data |
| Variables type shifting | A variable sent once as a scalar and once inside an array/object form | Coercion at the GraphQL layer versus validation at the gateway | Validation passes a shape the resolver interprets as a different value |
| Batching arrays | A JSON array of operations where one element duplicates another's identity fields | Per-element authorization checked once for the batch | Second element acts with authority only the first was checked for |

Duplicate-key testing needs byte-level control: most HTTP clients and JSON
serializers will not emit duplicate keys, so the body must be hand-built as
raw text with a correct `Content-Length`. That constraint is itself evidence
to record — if producing the request requires raw bytes, the realistic
attacker is a non-browser client, and severity reasoning should say so
rather than implying a browser-delivered attack. Conversely, the GET-versus-
POST GraphQL geometry *is* browser-reachable, which is why it outranks the
raw duplicate-key case when both are present.

### Cookie name shadowing: duplicates the browser manufactures

Cookies are the one location where duplicate names occur without any attacker
crafting, because a browser keys cookies by name, domain, *and path*: the
same name set at `Path=/` and at `Path=/account` are two cookies, and a
request under `/account` carries both. RFC 6265 specifies the serialization
order a user agent should use — longer paths first, then earlier
creation-times first — while simultaneously warning that servers should not
rely on that order. Server frameworks resolve the duplicate by their own
rules (first occurrence in some, last in others), and a gateway, WAF, or
session middleware may resolve it differently from the application handler.
That is a parser differential the platform builds for you.

| Scenario | How the duplicate arises | Differential | Proof |
|---|---|---|---|
| Path shadowing | A sibling application or a less-trusted path sets the session cookie name at a longer path | Middleware authenticates the first occurrence; the handler reads the second (or the reverse) | Two test sessions, one per cookie value; the response identity follows one while access logs record the other |
| Domain shadowing | Cookie set for a parent domain and a host-only cookie with the same name | Edge resolves one, origin resolves the other | Same matched-pair method, varying only which value is valid |
| Stale-cookie persistence | An old cookie at one path survives a logout that only cleared the other path | Post-logout request still authenticates from the surviving occurrence | Logout, then request the longer-path route and observe authenticated state |
| Quoting and encoding | One value quoted, one not; percent-encoding in one occurrence | One parser strips quotes/decodes, the other compares raw | Value that authenticates in one position and not the other, order swapped |

The defensive read is part of the finding: session cookies should be set with
a single canonical path and domain, cleared at every path they were ever set,
and — where the platform supports them — use name prefixes that bind the
cookie to secure, host-only issuance, so a sibling path cannot mint a
shadowing twin. Test the fix by re-issuing the shadowing pair and confirming
both layers now resolve the same occurrence or reject the duplicate.

### Signed requests: canonicalization is a parser

HMAC-signed APIs, signed webhooks, and pre-signed URLs all reduce a parameter
set to a canonical string and sign that. Every canonicalization choice —
sort order, percent-encoding alphabet, treatment of empty versus missing
values, whether duplicates are included once, twice, or joined, whether the
query string is signed raw or re-serialized from a parsed map — is a parsing
decision, and the verifier and the application must make it identically. The
HPP test is to find a parameter set whose canonical form is unchanged while
its application meaning changes, or whose meaning is unchanged while a second
value rides along unsigned.

| Canonicalization gap | Construction | Signal |
|---|---|---|
| Duplicate excluded from signature | Sign `id=1001`, send `id=1001&id=1002` | Signature verifies; application acts on the second value |
| Duplicate collapsed before signing | Verifier parses to a map (last-wins), application reads the raw list (first-wins) | Same request, two meanings, one valid signature |
| Empty versus missing | `flag=` added to a signed request that omitted `flag` | Verifier treats empty as omitted; application treats presence as true |
| Encoding alphabet | Value re-encoded with a different unreserved set (`%7E` versus `~`, `+` versus `%20`) | Canonical string identical after one layer's decode, different value after the other's |
| Ordering instability | Parameters reordered where the verifier sorts but the application is order-sensitive (first-wins) | Reordered signed request changes which duplicate wins |
| Location escape | Signed query parameters plus an unsigned duplicate in body or cookie that the merged map prefers | Signature covers the query; the acted value came from elsewhere |

Work only with test credentials and signatures you generate yourself. The
proof standard is strict: show the exact canonical string, show the signature
verifying over it, and show the application acting on a value that canonical
string does not contain (or contains with a different meaning). Anything less
is a canonicalization observation, not a bypass.

### Detection engineering: making duplicates visible in telemetry

Most HPP goes undetected not because the requests are stealthy but because
the logging pipeline parses the query string into a map before storing it,
collapsing duplicates into whichever occurrence the log parser keeps. The
first detection requirement is therefore architectural: log the raw query
string and raw body parameter names (values redacted where sensitive)
alongside any parsed form, or the evidence needed to see a differential is
destroyed at ingest. With raw parameters preserved, the useful signals are
narrow and cheap:

| Signal | Why it matters | False-positive source to tune out |
|---|---|---|
| Same parameter name twice in one request, on an endpoint whose schema declares it scalar | The precondition for every precedence differential | Generated clients serializing arrays as repeated keys against a comma-joined contract (see the OpenAPI section) |
| Duplicate name with two *different* values | Identical duplicates are usually client bugs; differing values are the differential shape | Tracking parameters appended by two layers of a redirect chain |
| Sensitive name (`id`, `role`, `amount`, `redirect_uri`, `client_id`, tenant or account identifiers) duplicated in any location | Narrows review to parameters that control a decision | Legitimate multi-value filters that happen to share a sensitive-sounding name |
| Same name present in two locations at once (query and body, query and cookie) | Cross-location precedence is where merged-map surprises live | Frameworks that deliberately mirror a value into a cookie |
| Duplicate name where one occurrence is encoded, cased, or whitespace-padded differently | Name-matching differentials are rarely produced by legitimate clients | Hand-built integration URLs from partners |
| Authorization or consent decision logged against a different value than the action that followed | The differential already fired; this is incident evidence, not a probe signal | Clock or sampling gaps between the two log streams |

A minimal detector over exported request records — one JSON object per line
with `method`, `path`, `query` (raw string), and optionally `body_params`
(list of names) — illustrates the logic. It flags differing-value duplicates
and cross-location repeats for a configurable sensitive-name set, and it
deliberately does not decode values beyond one pass, because a detector that
decodes more aggressively than the application manufactures alerts the
application never acted on.

```python
#!/usr/bin/env python3
"""Flag duplicate-parameter shapes in exported HTTP request records.

Input:  JSON Lines, each with method, path, query (raw, no leading '?'),
        and optional body_names / cookie_names lists.
Output: one JSON object per flagged request, naming the signal.
"""
import json
import sys
from collections import defaultdict
from urllib.parse import parse_qsl

SENSITIVE = {
    "id", "user_id", "account_id", "tenant", "role", "amount", "price",
    "quantity", "discount", "redirect", "redirect_uri", "next",
    "callback", "client_id", "scope", "response_type", "grant_type",
}


def analyse(record):
    pairs = parse_qsl(record.get("query", ""), keep_blank_values=True)
    by_name = defaultdict(list)
    for name, value in pairs:
        by_name[name].append(value)
    signals = []
    for name, values in by_name.items():
        if len(values) > 1 and len(set(values)) > 1:
            kind = "sensitive-duplicate" if name in SENSITIVE else "duplicate"
            signals.append({"signal": kind, "name": name, "values": values})
        # Same logical name under different case/encoding spellings.
        spellings = {n for n in by_name if n.lower() == name.lower()}
        if len(spellings) > 1 and name == sorted(spellings)[0]:
            signals.append({"signal": "name-spelling-variant",
                            "name": name.lower(),
                            "spellings": sorted(spellings)})
    for location in ("body_names", "cookie_names"):
        for name in record.get(location, []):
            if name in by_name:
                signals.append({"signal": "cross-location", "name": name,
                                "locations": ["query", location]})
    return signals


def main(stream):
    for line in stream:
        line = line.strip()
        if not line:
            continue
        record = json.loads(line)
        for signal in analyse(record):
            print(json.dumps({"method": record.get("method"),
                              "path": record.get("path"), **signal}))


if __name__ == "__main__":
    main(sys.stdin)
```

Tuning guidance that keeps this detector honest: baseline it against a week
of legitimate traffic before alerting, because the benign duplicate rate is
a property of the client ecosystem, not of the detector; alert on the
sensitive-name and cross-location signals first and treat plain duplicates as
a hunting query; and join flagged requests against the authorization decision
log by request ID, since a duplicate that changed no decision is a
consistency bug to fix in the client, while a duplicate whose logged decision
value differs from the acted value is the incident. Retest after remediation
by replaying the matched sets from the finding through the same pipeline and
confirming the signal fires and the differential does not.

## Common mistakes

- Claiming a vulnerability because a duplicate parameter was accepted. Acceptance without a changed security decision is an inconsistency note, not a finding.
- Testing only the query string. Body, cookie, header, and path locations hold many of the real differentials.
- Changing several variables at once and then attributing the result to one of them.
- Assuming first-wins or last-wins from framework reputation instead of proving it by swapping order on the actual target.
- Confusing a WAF pass with a bypass. If the application neutralises the value, nothing was bypassed.
- Confusing routing differences with binding differences when path parameters are involved.
- Ignoring content type. The same bytes parse differently as form data, JSON, and multipart; a result in one says little about the others.
- Overlooking the merged parameter map: frameworks that merge query, body, and cookies have their own precedence that beats per-location intuition.
- Using real user identifiers as the second value. Two test accounts prove the same differential.
- Hammering an endpoint with generated variants until it throttles, then reporting the throttle as a finding.
- Forgetting session state. A differential that only appears when logged in as a privileged test role may be a permissions artefact, not a parsing one.
- Reporting cache pollution from a shared URL that other users actually visit. Keep cache proofs on controlled URLs.
- Treating array binding as automatically exploitable. An array that reaches a type check and dies there is a robustness note.
- Skipping the negative results. Without the coverage list, a reader cannot tell what was actually tested.

## Self-check

Every named technique in this file is real and sourceable; nothing is invented for length.

Before submitting work from this skill, confirm every item:

- [ ] Gate record completed before the first active request: target, scope, permission, accounts, limits, stop conditions.
- [ ] Every test used accounts and objects I control, or the minimum cross-account proof the engagement explicitly permits.
- [ ] Baseline, single-value, and polluted requests captured as a matched set for each claim.
- [ ] Precedence proven by order swapping, not assumed from framework reputation.
- [ ] Each location tested separately: query, body, cookie, header, and path where applicable.
- [ ] Delimiter, array/object syntax, encoding, case, and whitespace variants each tried or explicitly marked not applicable.
- [ ] WAF claims show both halves: the control's decision and the application's action on the delivered value.
- [ ] Cache and forwarding tests used only controlled URLs, targets, and listeners.
- [ ] Each confirmed differential reduced to a minimal reproducing request.
- [ ] Non-security parsing inconsistencies labelled as such, not upgraded into findings.
- [ ] Evidence -> Finding -> Path format used, with raw requests and response excerpts attached.
- [ ] Coverage note lists endpoints with no differential and anything untested, with reasons.
- [ ] No destructive payloads, no bulk extraction, no real-user data beyond the permitted minimal proof.
- [ ] Rate limits respected throughout; any throttling or lockout encountered is recorded.

## Sources & references

- OWASP Web Security Testing Guide, WSTG-INPV-04: Testing for HTTP Parameter Pollution — behaviour table (ASP.NET concatenation, PHP last-wins, Servlet first-wins, Python list handling), ModSecurity filter-mismatch case, Blogger authorisation case, and the note that HPP testing is primarily manual.
- OWASP Web Security Testing Guide, WSTG-INJT-22: Prototype Pollution — the explicit statement that prototype pollution and HTTP parameter pollution are unrelated, plus CWE-1321 and the Kibana CVE-2019-7609 example. Used only for the separation note.
- MITRE CWE-235: Improper Handling of Extra Parameters; CWE-436: Interpretation Conflict; CWE-1321: Improperly Controlled Modification of Object Prototype Attributes.
- Carettoni and di Paola, HTTP Parameter Pollution, OWASP AppSec EU 2009 — original presentation of the class, client-side and server-side forms, sharing-component cases.
- Balduzzi, Gimenez, Balzarotti and Kirda, Automated Discovery of Parameter Pollution Vulnerabilities in Web Applications, NDSS 2011 (PAPAS) — client-side detection approach and historical measurement; treated as dated for prevalence.
- PortSwigger Web Security Academy, Server-side parameter pollution — parameter injection, truncation, and overriding in server-side requests to internal APIs, and the explicit separation from prototype pollution.
- PortSwigger Research, Bypassing WAFs with the phantom $Version cookie (Zakhar Fedotkin, December 2024) — cookie-parser discrepancies as the same differential family in headers.
- Vendor and standard-library documentation consulted for accessor behaviour: Go `net/url` and `net/http` (`url.Values`, `Values.Get`, `ParseForm` body-over-query precedence, semicolon handling), Django `QueryDict`, Werkzeug `MultiDict`, `qs` parser options, PHP `$_GET` and `max_input_vars`, Java Servlet `getParameter` / `getParameterValues`, ASP.NET Core `StringValues`.
- MITRE ATT&CK: T1190 Exploit Public-Facing Application; T1562 Impair Defenses (T1562.001) — used with the limits stated in Adversary grounding.
- Contradictions resolved: "Python first-wins vs last-wins" resolved by framework (Werkzeug first, Django last); "Node duplicates" resolved by parser (`querystring` vs `qs` and its options); gateway behaviour treated as unresolvable from documentation and therefore always measured. Outdated material flagged: 2011 prevalence figures and legacy Perl/CGI behaviour are historical only.

- Assessor note on currency: framework defaults change between major versions. Any behaviour claim in a report must carry the target-observed evidence from the test window, with documentation cited only as the hypothesis that prompted the probe.

- Verified entry points: OWASP WSTG, HTTP Parameter Pollution
  https://wstg.owasp.org/latest/11-Injection/01-HTTP_Parameter_Pollution/ · PortSwigger Web Security
  Academy, Server-side parameter pollution
  https://portswigger.net/web-security/api-testing/server-side-parameter-pollution · CWE-235:
  Improper Handling of Extra Parameters https://cwe.mitre.org/data/definitions/235.html · CWE-436:
  Interpretation Conflict https://cwe.mitre.org/data/definitions/436.html · CWE-1321: Improperly
  Controlled Modification of Object Prototype Attributes
  https://cwe.mitre.org/data/definitions/1321.html · OWASP Prototype Pollution Prevention Cheat
  Sheet
  https://cheatsheetseries.owasp.org/cheatsheets/Prototype_Pollution_Prevention_Cheat_Sheet.html ·
  Go package net/url https://pkg.go.dev/net/url · Django, Request and response objects
  https://docs.djangoproject.com/en/stable/ref/request-response/ · Werkzeug, Data Structures
  https://werkzeug.palletsprojects.com/en/stable/datastructures/ · PHP Manual, Variables From
  External Sources https://www.php.net/manual/en/language.variables.external.php · MITRE ATT&CK
  T1190, Exploit Public-Facing Application https://attack.mitre.org/techniques/T1190/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-parameter-pollution - HTTP parameter pollution.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_parameter_pollution.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py parameter-pollution --help
```

Sinopsis: `usage: offensive_parameter_pollution [-h] [--value VALUE] [--post-body POST_BODY] [--timeout TIMEOUT] [--evidence EVIDENCE] url`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py parameter-pollution 'https://target.tld/item?id=1'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py parameter-pollution --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--value VALUE` | nilai kedua yang disisipkan |
| `--post-body POST_BODY` | body form untuk uji HPP di body |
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
