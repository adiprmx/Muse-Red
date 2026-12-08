---
name: offensive-parameter-pollution
description: Test HTTP parameter pollution across query, body, and headers to expose parser differentials, WAF bypasses, and logic confusion in authorized web assessments.
---

# HTTP Parameter Pollution

Duplicate, split, or re-encode the same parameter so that different layers of a stack disagree on its value, then prove which layer wins and what security decision it controls.

## Overview

HTTP Parameter Pollution (HPP) is not a single bug. It is a class of parser-differential bugs: two components read the same request, extract a different value for the same parameter name, and each component trusts its own extraction. One component is usually a security control (a WAF, an access check, a rate limiter, a cache key builder, a signature verifier) and the other is the application logic that actually acts on the value. When the control sees a benign value and the application acts on a hostile or privileged value, the control has been bypassed without being broken.

The technique matters because modern stacks are layered by default. A request typically passes through a CDN, a WAF, a reverse proxy, a framework router, application middleware, and a backend service, and each layer may parse query strings, form bodies, JSON, multipart data, cookies, and headers with different rules. Standards leave several behaviours implementation-defined: which occurrence of a repeated parameter wins, whether semicolons separate parameters, how array syntax is interpreted, whether parameter names are case-sensitive, and how malformed encodings are repaired. Every undefined behaviour is a potential differential.

HPP testing is therefore a measurement discipline first and an exploitation discipline second. The tester first fingerprints how each visible layer parses duplicates, delimiters, and encodings, then maps those parsing rules against security-sensitive parameters: identifiers, roles, prices, redirect targets, file paths, cache keys, and filter values. A finding exists only when a differential changes a security outcome, not merely when a duplicate parameter is accepted.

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

Do not use this skill as a substitute for direct injection testing. If a parameter is already exploitable without pollution, report that finding on its own merits and use pollution only to extend or explain it.

## Authorization & scope

Before any active step in this skill, record the following in your engagement notes and confirm each item:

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

## Tooling

Use ordinary, verifiable tooling. No specialised local setup is assumed.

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
