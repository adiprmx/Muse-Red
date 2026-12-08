---
name: offensive-graphql
description: Assess GraphQL APIs for introspection exposure, authorization gaps, batching and alias abuse, and query-cost flaws during authorized security testing engagements.
---

# GraphQL Attacks

Map a GraphQL schema, then test whether authorization, cost controls, and field-level rules hold when queries are batched, aliased, nested, and replayed in shapes the client never sends.

## Overview

GraphQL changes the attack surface of an API rather than simply adding to it. A REST API exposes many endpoints, each with its own authorization checks. A GraphQL API usually exposes one endpoint and a large schema, and authorization must be enforced per type, per field, and per object inside resolvers. Any check that is applied at the operation level but not at the resolver level, or on one field of a type but not on an equivalent field of another type, is a gap an attacker can reach with a single well-shaped query.

Three properties of the protocol drive most findings. First, introspection lets a client ask the schema to describe itself, which can hand a tester the full map of types, fields, arguments, and deprecated paths that developers assumed were hidden. Second, a single request can carry many operations worth of work: batched operations, aliases that repeat the same field under different names, fragments that multiply selections, and deeply nested selections that fan out into expensive resolver trees. Rate limits and cost controls written for one-operation-per-request thinking fail silently against these shapes. Third, GraphQL encourages clients to supply identifiers as arguments everywhere, and every argument is an object reference that needs an ownership check. Aliases make that worse: the same field can be invoked dozens of times in one request with different identifier arguments, turning a single-object authorization test into an efficient enumeration primitive when checks are missing.

This skill covers endpoint discovery, schema recovery with and without introspection, field and type authorization testing, alias-based insecure direct object reference (IDOR), batching abuse, query depth and complexity testing, error and suggestion leakage, persisted query and GET-based query issues, subscription surface review, and federation-specific risks. All work stays at proof-of-concept level: use test accounts and test objects, demonstrate each flaw with the smallest query that proves it, and stop there.

## When to use

Use this skill when any of the following is true during an authorized assessment:

- An application exposes a GraphQL endpoint, or its traffic shows the tell-tale single-endpoint pattern with query and variables in the body.
- A mobile or single-page client ships with embedded queries, operation names, or a persisted query manifest.
- An API migration is under way and REST and GraphQL surfaces expose the same data with possibly different authorization.
- A gateway, federation layer, or schema stitching setup combines schemas from multiple services.
- Previous testing found object identifiers in query variables, arguments, or returned global IDs.
- Error messages from an API leak field names, type names, or "did you mean" suggestions.
- A target claims introspection is disabled and you need to verify what an unauthenticated or low-privilege client can still learn.
- Cost, rate limiting, or abuse controls are in scope, especially on public or freemium API tiers.
- Subscriptions or real-time features are offered and their authorization model is unclear.
- A bug bounty programme or rules of engagement explicitly lists a GraphQL API in scope.

Do not use this skill against an endpoint that has not been confirmed in scope merely because it shares a domain with an in-scope web application. Confirm the endpoint itself is covered by the authorization.

## Authorization & scope

Before any active step in this skill, record the following in your engagement notes and confirm each item:

| Gate item | What to record | Confirmed |
|---|---|---|
| Target | Exact GraphQL endpoint URLs, gateway URLs, and any federation or subgraph endpoints in scope | Yes / No |
| Scope | Which environments, API tiers, and tenant boundaries are in scope and which are excluded | Yes / No |
| Permission | Written authorization reference: contract, rules of engagement, or bug bounty programme scope | Yes / No |
| Accounts | Test accounts you own or were issued, at each privilege level relevant to the API, with their tokens' scope noted | Yes / No |
| Data limits | Whether referencing another test account's objects is permitted as proof, and the minimal proof accepted | Yes / No |
| Rate limits | Request rate and query-cost ceilings, plus any production safeguards or lockout risks | Yes / No |
| Prohibited actions | Actions explicitly out of bounds, for example bulk enumeration, destructive mutations, subscription flooding | Yes / No |
| Stop conditions | Conditions that end testing immediately, such as latency degradation on a shared production API | Yes / No |

Rules that apply for the whole engagement:

- Authorized use only. Query only endpoints named in the recorded scope, with the recorded permission.
- Prove authorization flaws across two accounts you control: an owner account and a non-owner account. Never enumerate or extract real users' objects to prove an IDOR class.
- Keep query-cost proofs small. Demonstrate that depth, alias, or batch multipliers work with the smallest multiplier that shows the effect; do not run a query designed to degrade a shared service.
- Treat mutations with extra care. Prefer read queries for proofs. When a mutation flaw is the finding, execute it only against objects your test accounts own, and reverse the change where possible.
- Introspection results are a map, not a trophy. Record the schema facts you need for testing and reporting; do not republish a full proprietary schema beyond what the report requires.
- If a query unexpectedly returns real user data, stop, retain only the minimum redacted evidence of the exposure class, and escalate through the engagement's reporting channel.

## Workflow

### Phase 1 - Discover and fingerprint the endpoint

1. Locate candidate endpoints in client traffic, JavaScript bundles, mobile app requests, and common paths such as `/graphql`, `/api/graphql`, and versioned variants.
2. Send a minimal valid query, for example a simple field on the query type, and record the response shape: data wrapper, errors array format, and extension fields.
3. Send a deliberately malformed query and record the error format. Error verbosity is itself evidence and guides later phases.
4. Determine which HTTP methods the endpoint accepts: POST with JSON body, POST with form encoding, and GET with query parameters.
5. Record transport details: content types accepted, whether batched JSON arrays are accepted, and whether multipart requests (used for file uploads in some GraphQL setups) are enabled.
6. Note gateway and server hints disclosed by the target itself in headers or errors, and whether an interactive playground or IDE is exposed on the endpoint or a sibling path.

### Phase 2 - Establish authentication context

1. Send the baseline query with no credentials and record exactly which fields resolve and which error.
2. Repeat with your lowest-privilege test account and then with each higher-privilege test account.
3. Build an access matrix skeleton: rows are representative types and fields, columns are anonymous, low-privilege, and higher-privilege contexts.
4. Test how credentials are carried: authorization header, cookie, or API key, and whether the endpoint accepts more than one mechanism with different results.
5. Check whether authentication is evaluated once per request or per operation when multiple operations are sent together.
6. Record token handling observations: whether expired or malformed tokens fail closed, fall back to anonymous, or error inconsistently.

### Phase 3 - Recover the schema

1. If introspection is enabled, run a standard introspection query and store the resulting schema locally in your notes for the engagement.
2. Extract from the schema: all query, mutation, and subscription root fields; types with identifier arguments; fields returning sensitive scalar classes (email, address, financial, health-adjacent, tokens); and deprecated fields.
3. If introspection is disabled, verify the claim in each auth context from Phase 2; a common flaw is introspection disabled for anonymous users but enabled for any authenticated one, or disabled on the gateway but enabled on an origin endpoint.
4. Where introspection is genuinely off, rebuild a partial schema from error suggestions, client-shipped queries, persisted query manifests, and documentation the target publishes.
5. Use field suggestion errors methodically: probe candidate field names on a known type and record which names the error messages confirm or correct.
6. Mark every recovered field that takes an identifier argument; that list drives the authorization phases.

### Phase 4 - Test field and type authorization

1. For each sensitive type, query it as the owner test account and record the legitimate response.
2. Repeat as the non-owner test account and as anonymous, changing nothing else.
3. Test authorization at three depths: the root field, a nested field reached through a legitimate parent object, and the same object reached through a different root field such as search, export, or admin-adjacent queries.
4. Test field-level differences within one type: a type may guard its summary fields but expose detail fields, or the reverse.
5. Test mutations symmetrically: attempt the update and delete mutations for the second account's object using your non-owner account, on objects your test accounts own.
6. Record every cell of the access matrix with the exact query and response excerpt that supports it.

### Phase 5 - Test alias-based IDOR and enumeration resistance

1. Choose one field that returns an object by identifier, using identifiers from your two test accounts.
2. Send a single query with the field aliased twice, once per test identifier, and confirm both objects return in one response.
3. Confirm the authorization result per alias as the non-owner: if the non-owner alias returns the owner's object, the IDOR is proven at alias scale.
4. Test small alias multipliers (for example five aliases) to show the per-request yield, and record response size and time.
5. Check whether rate limiting counts requests or operations: compare the effect of one request with many aliases against the same number of single requests.
6. Test identifier formats: sequential integers, UUIDs, and opaque global IDs. For global IDs, decode only your own test objects' IDs to understand the format; never decode and target real users' IDs.
7. Stop at proof. A handful of aliases across two test accounts demonstrates the class; bulk enumeration is out of bounds.

### Phase 6 - Test batching and operation handling

1. Send a JSON array containing two copies of a harmless query and record whether batching is enabled.
2. If enabled, test whether authentication and authorization are applied per entry or only to the first entry.
3. Place a mutation among queries in one batch and observe ordering effects and whether read-your-writes assumptions break.
4. Test operation name handling: send a document with two named operations and no operation name, then with each name, and record selection behaviour.
5. Test whether a batch can mix contexts, for example one entry relying on anonymous access and another on the authenticated account, and whether results cross-contaminate.
6. Record the maximum batch size the endpoint accepts by stepping up modestly, and note whether any limit is documented or enforced.

### Phase 7 - Test query cost: depth, breadth, and complexity

1. Build a nested query along a cyclic type relationship (for example user to posts to author to posts) at small depth and record response time and size.
2. Increase depth one level at a time and record where, if anywhere, the server rejects the query and with what error.
3. Test breadth: alias a moderately expensive field a small number of times and compare server time against the single-alias baseline.
4. Test expensive arguments: large pagination sizes, unbounded list fields, filters that disable indexes where observable, and sorting on costly fields, all at modest scale.
5. Test fragment multiplication: define overlapping fragments that repeat selections and observe whether deduplication or cost analysis catches the expansion.
6. Test introspection cost itself: a full introspection query is heavy; note whether it is excluded from cost accounting.
7. Compare the enforced limits (if any) against the claimed limits in documentation, and record discrepancies with timings.

### Phase 8 - Test mutations, subscriptions, and secondary surfaces

1. For each mutation, test missing authorization, identifier swapping in variables, and mass-assignment style extra fields where the input type allows them.
2. Test whether mutations are reachable over GET or through a persisted query mechanism that would let them ride a cross-site request.
3. Review CSRF posture: whether state-changing operations accept cookie authentication without a custom header or token requirement.
4. If subscriptions exist, connect with each test account and test whether the subscription authorizes at connect time only or also per event, and whether topic or argument filters are enforced server-side.
5. Check sibling surfaces: the playground or IDE, schema download endpoints, health and metrics endpoints that echo schema data, and any REST facade over the same resolvers.
6. For federated setups, test whether subgraph endpoints are directly reachable and whether they enforce the gateway's authorization at all.

### Phase 9 - Validate, minimise, and hand off

1. Re-run every claimed flaw from a clean session with fresh tokens to rule out caching and session artefacts.
2. Reduce each proof to the smallest query that still demonstrates the flaw.
3. Classify each result: confirmed authorization flaw, confirmed cost-control gap, information disclosure (schema or errors), hardening note, or no issue observed.
4. Capture the access matrix, the schema facts relied on, and raw request and response pairs for every claim.
5. Write findings in the Evidence -> Finding -> Path format from the reporting section.
6. List schema areas and operation classes you did not test, and why, so coverage is auditable.

## Techniques

### Schema discovery

| Variant | Method | Condition | Signal | Edge case |
|---|---|---|---|---|
| Full introspection | Standard introspection query against the query root | Introspection enabled for your auth context | Complete type and field listing returned | Partial introspection may expose the query root but not mutations, or the reverse |
| Auth-context split | Repeat introspection per auth context | Controls applied unevenly | Schema visible to any logged-in account but not anonymous, or vice versa | A gateway may strip introspection while an origin endpoint still serves it |
| Suggestion mining | Probe candidate field names and read "did you mean" errors | Suggestions enabled while introspection is off | Error messages confirm real field names and spelling | Suggestions can be rate-limited or fuzzed; treat each confirmed name as evidence |
| Client artefact recovery | Extract queries from shipped JS, mobile bundles, or source maps | Client embeds operations | Real operation shapes, argument names, and variable conventions | Shipped queries may be stale relative to the deployed schema |
| Persisted query manifest | Locate the manifest mapping IDs to operations | Automatic persisted queries in use | Operation inventory without introspection | Manifest access itself may be an information disclosure finding |
| Error-driven type discovery | Trigger validation errors on arguments and inputs | Verbose errors enabled | Error text names types, required fields, and enum values | Error verbosity often differs between gateway and origin |

### Introspection abuse patterns

| Pattern | What the tester does | Why it matters | Proof standard | Note |
|---|---|---|---|---|
| Unauthenticated schema pull | Run introspection with no credentials | Full API map handed to anonymous users | Schema excerpt showing sensitive types, redacted appropriately | Severity depends on what the schema reveals and what authorization then stops |
| Deprecated field inventory | List deprecated fields and their replacement notes | Deprecated fields often keep old, weaker authorization | A deprecated field returning data its replacement guards | Always compare deprecated and replacement fields as a pair |
| Hidden root fields | Look for admin, internal, debug, or export root fields | Fields absent from docs may skip standard checks | A hidden field resolving for a low-privilege account | Names alone are not proof; the field must resolve data |
| Sensitive argument discovery | Find fields taking tokens, emails, or reset codes as arguments | Arguments can turn queries into account actions | A test-account-only demonstration | Never invoke such fields against real accounts |
| Directive and schema metadata review | Inspect directives and descriptions for internal notes | Descriptions sometimes leak internal URLs, team names, or migration notes | Quoted description text in evidence | Treat leaked internal endpoints as leads to confirm in scope, not as new scope |

### Authorization testing patterns

| Pattern | Test shape | Flaw revealed | Signal | Control case |
|---|---|---|---|---|
| Root field direct access | Query the object by ID as non-owner | Missing object-level check | Owner's test object returned to non-owner | Owner query of the same object succeeds legitimately |
| Nested path access | Reach the object through a parent the non-owner can see | Check on the root field only, not on nested resolvers | Same object exposed via the nested path | Direct root query correctly denied, proving the inconsistency |
| Alternative root field | Reach the same type via search, list, or export fields | One entry point guarded, another not | Object appears in the unguarded listing | Guarded entry point denies the same object |
| Field-level gap | Query all fields of a type as non-owner | Some fields checked, others not | Sensitive fields resolve while basic fields error, or the reverse pattern | Full field list tested, not a cherry-picked subset |
| Mutation asymmetry | Call update or delete mutations as non-owner on a test object | Reads guarded, writes not (or the reverse) | Mutation succeeds or its error reveals it reached the resolver | Same mutation by the owner succeeds as the baseline |
| Role field confusion | Query role-gated fields with each test role | Role checked from a stale claim or wrong context | Low role receives high-role field data | High role receives the same data legitimately |

### Alias-based IDOR

| Element | How it is used | Why it defeats naive controls | Evidence to capture |
|---|---|---|---|
| Alias definition | The same field repeated under different response names, each with a different identifier argument | One HTTP request performs many object lookups | The full aliased query and the combined response |
| Per-alias authorization | Each alias resolves independently | A check written for a single lookup may run once, or be absent per alias | Owner versus non-owner results per alias, side by side |
| Yield measurement | Small alias counts with test objects only | Shows per-request extraction rate without bulk abuse | Alias count, response size, and timing at proof scale |
| Rate limit interaction | Aliases versus separate requests compared | Limits counting requests undercount operations by the alias factor | Both request shapes and the limit behaviour observed |
| Error isolation | One alias targets an invalid ID among valid ones | Partial errors reveal which IDs exist without failing the whole query | Data and errors sections of one response |
| Variable versus inline arguments | Identifiers supplied inline per alias instead of via variables | Some validation inspects variables only | Both shapes tested and compared |

Alias proof template, described rather than executed blindly:

1. Baseline: owner queries its own object by ID in a single unaliased field. Record the response.
2. Control: non-owner queries the owner's object ID in a single unaliased field. Record whether it is denied.
3. Alias test: non-owner sends one query with the field aliased for both test accounts' IDs. Record both result slots.
4. Interpretation: if step 2 is denied but step 3 returns the owner's object, the alias path bypasses the check. If both return it, the flaw is a plain IDOR and aliases only scale it. Report which case you proved.

### Batching abuse

| Variant | Construction | Control it stresses | Signal | Guardrail |
|---|---|---|---|---|
| Array batching | JSON array of operations in one POST | Per-request rate limits and logging | All entries execute; logs show one request | Keep batches small and read-only for proofs |
| Credential guessing shape | Many login mutation entries in one batch, using your own test account and wrong passwords | Authentication throttling | No lockout or slowdown at proof scale | Only ever against your own test account; stop well before any lockout threshold |
| Mixed operation batch | Queries and a mutation in one array | Ordering and transaction assumptions | Mutation effect visible to a later query in the same batch | Mutation only on your own test objects |
| Auth mixing | Entries relying on different auth contexts | Per-request auth evaluation | An entry executes with a context it should not have | Two test accounts only |
| Batch size limits | Step batch size upward modestly | Absent or undocumented caps | Accepted size far above any client need | Stop stepping when the point is proven |

### Depth, complexity, and cost

| Vector | Construction sketch | Resource stressed | Measurement | Safe proof boundary |
|---|---|---|---|---|
| Cyclic nesting | Follow a type cycle (user, posts, author) repeatedly | Resolver execution and database joins | Response time and size per added level | Stop at the first level where cost clearly multiplies; never aim for timeout or outage |
| Alias breadth | Repeat an expensive field under N aliases | Same resolver invoked N times per request | Time ratio versus the single-alias baseline | Small N that shows a clear multiplier |
| Fragment expansion | Overlapping fragments re-select the same fields | Cost analysers that undercount fragments | Executed field count versus analysed cost, inferred from timing | Keep expansions modest and read-only |
| Pagination abuse | Request maximum or absent page sizes on list fields | Memory and query cost per response | Returned count and response size | Use filters that match your test data where possible |
| Expensive filters | Filter arguments that force full scans, judged by timing | Database load | Timing delta against an indexed filter baseline | A few comparative requests only |
| Introspection weight | Full introspection as a repeated query | Schema serialisation cost | Timing versus a normal query | Single executions; no repetition loops |
| Subscription fan-out | One subscription matching many events | Per-event resolver and delivery cost | Events received for a test topic | Your own test events only |

### Error, suggestion, and information leakage

| Leak | Source | What it reveals | Testing note |
|---|---|---|---|
| Field suggestions | Validation errors | Real field names while introspection is off | Mine systematically on types you already know exist |
| Stack and resolver errors | Unhandled resolver exceptions | Internal paths, library names, database error text | Trigger with type-mismatched variables on your own queries |
| Argument validation detail | Input coercion errors | Input type structure, required fields, enum values | Useful for schema recovery; also an information disclosure note |
| Path in errors | The errors array path field | Which alias or field failed, aiding enumeration logic | Note when errors distinguish "not found" from "not authorized" |
| Existence oracle | Different errors for missing versus forbidden objects | Whether an identifier exists at all | Prove with your two test accounts' IDs and one random ID |
| Debug extensions | Extensions blocks with tracing or cost data | Resolver timings and internal service names | Record the extension keys disclosed |

### Persisted queries, GET, and caching

| Issue | Mechanism | Risk | Test |
|---|---|---|---|
| GET-based queries | Operations sent as URL parameters | Queries land in logs, caches, and referrers | Send a harmless query over GET and check acceptance |
| Mutations over GET | A persisted mutation invoked by ID over GET | Cross-site request forgery potential, since a link can trigger it | Prove acceptance with a mutation on your own test object only, then revert |
| Automatic persisted queries | Hash-to-query registration by any client | An attacker can register and then invoke queries by hash | Register one harmless query and invoke it by hash |
| Cache key gaps | CDN caches GraphQL responses keyed by URL only | One user's response served to another when queries ride GET | Compare cache headers on repeated GET queries with different test accounts |
| Operation allowlist gaps | Allowlist enforced on one endpoint variant only | Non-allowlisted queries run through the unguarded variant | Try the same non-allowlisted query on each endpoint variant in scope |

### Federation and gateway patterns

| Pattern | What to check | Flaw shape | Signal |
|---|---|---|---|
| Direct subgraph access | Whether subgraph endpoints answer external requests | Gateway authorization skipped entirely | A subgraph resolves a query the gateway would deny |
| Entity reference abuse | Whether a subgraph accepts entity keys for objects it should not serve | Cross-service object access by key alone | Your second test account's object resolved via a bare key |
| Gateway versus origin parsing | Whether limits set at the gateway hold at the origin | Depth or batch limits bypassed by hitting the origin | Same oversized query denied at the gateway, accepted at the origin |
| Header trust | Whether subgraphs trust identity headers set by the gateway | Spoofed identity when a subgraph is reachable directly | Test only where the subgraph is in scope; use your test identities |
| Schema composition leakage | Whether the composed schema exposes internal service fields | Internal types visible publicly | Introspection excerpt showing internal-only types |

### Subscription-specific checks

| Check | Method | Flaw | Evidence |
|---|---|---|---|
| Connect-time only auth | Connect as owner, then keep the socket while context changes are simulated only via a second test connection | Events keep flowing after rights would have ended | Documented behaviour with test events only |
| Argument filtering | Subscribe with arguments naming the second test account's object | Server does not enforce per-event ownership | A test event for the second account received by the first |
| Topic enumeration | Subscribe to predictable topic names derived from your test objects | Topics guessable and unguarded | Subscription to your own second test topic succeeding |
| Subscription cost | Open a small number of concurrent subscriptions per account | No per-account subscription cap | Count accepted at proof scale, then close them all |

### Input handling in arguments and variables

| Vector | Where it lands | What to test | Boundary |
|---|---|---|---|
| Identifier type confusion | ID arguments accepting integers, strings, or objects | Whether a differently typed ID bypasses the ownership comparison | Your test objects only |
| Global ID tampering | Opaque IDs that encode type and key | Whether re-encoding your own test ID under another type changes resolution | Decode and re-encode only your own IDs |
| Extra input fields | Input objects accepting undeclared fields in lenient parsers | Privileged fields settable through a mutation input | Test accounts' objects only; revert changes |
| Null and default handling | Arguments where null differs from absent | Whether null skips a filter or check that an absent argument applies | Read queries preferred |
| List argument injection | A scalar argument also accepting a list | One argument turning into many lookups, similar to alias yield | Small lists of your own test IDs |
| String argument injection | Arguments passed into search, sort, or filter backends | Whether the argument reaches a backend query language unsanitised | Proof-level probes only, reported as their own finding class |

### Directive and fragment handling

| Vector | Construction sketch | Flaw it probes | Signal |
|---|---|---|---|
| Conditional inclusion | Use skip and include directives with variables to toggle sensitive selections | Cost analysis or authorization that evaluates the document statically, before variables are known | A field the analyser discounted still executes when the variable flips |
| Repeated directives | Apply the same directive in conflicting ways where the server permits it | Implementations that honour the first or last occurrence inconsistently | Behaviour differs between gateway validation and origin execution |
| Fragment cycles | Define fragments that spread each other in a loop | Servers without cycle detection hang or error verbosely | A clear rejection is the healthy result; a hang is a stop condition, not a trophy |
| Inline versus named fragments | Express the same selection both ways | Cost counters that undercount one form | Timing shows execution the reported cost did not predict |
| Type-conditioned fragments | Select fields through fragments on related types and interfaces | Authorization checked on the parent type but not on the concrete type | Concrete-type fields resolve for a context the parent check would deny |

## Tooling

Use ordinary, verifiable tooling. No specialised local setup is assumed.

| Task | Tool | How it is used here |
|---|---|---|
| Manual query work | Browser developer tools and the target's own playground if the target exposes one | Draft queries, inspect real client operations, and compare contexts quickly |
| Request interception and replay | Burp Suite, driven through Burp MCP where available | Capture real operations, swap tokens between test accounts, replay alias and batch variants from Repeater |
| Schema capture | A standard introspection query sent via curl or Burp, saved to your engagement notes | Produce the schema inventory that drives the access matrix |
| Schema browsing | A GraphQL IDE or viewer of your choice, pointed at your saved schema or the endpoint with your test token | Explore types, deprecations, and argument patterns without hand-parsing raw introspection JSON |
| Scripted matrices | A short script in your terminal language of choice using an HTTP library | Run the access matrix across accounts and fields reproducibly and save raw results |
| Cost timing | curl timing output or Burp response times | Compare depth, alias, and batch multipliers against baselines at proof scale |
| Subscription testing | A WebSocket client in the browser or terminal | Open test subscriptions, send test events, and record per-event authorization behaviour |
| Diffing responses | diff tooling in the terminal, or Burp Comparer | Prove that owner and non-owner responses differ only where authorization says they should |
| Note keeping | Engagement notes or a spreadsheet | Maintain the gate record, access matrix, and coverage list |

Tooling rules:

- Work from real captured operations wherever possible. Hand-written queries often miss directives, fragments, and variables the real client relies on, and the flaw may live exactly there.
- Keep two token sets clearly labelled by account and role. Most GraphQL authorization mistakes in testing come from replaying with the wrong token and misreading the result.
- Save the schema version you tested against, with the date. Schemas change during engagements, and a finding must name the schema it was proven on.
- If Burp MCP is unavailable, every step in this skill works manually in Burp Suite, a GraphQL IDE, or curl. The methodology does not depend on one driver.

## Evidence & reporting

Report every result in the Evidence -> Finding -> Path format.

### Evidence

Include, for each claimed flaw:

- The gate record summary: endpoint, scope reference, accounts and roles used.
- The exact query document (including aliases, fragments, and variables) and the raw response, with real user data redacted and test object IDs intact.
- The control case: the same query in the context where it behaves correctly (owner, correct role, or guarded entry point).
- The relevant schema excerpt: the type, field, and arguments involved, quoted minimally.
- For cost findings: baseline and multiplied timings and sizes, the multiplier used, and the limit claimed versus observed.
- Timestamps and the schema date or version noted during testing.

### Finding

State the finding in one short paragraph:

- Which field, type, or operation is affected, and which authorization or cost control is missing.
- In which contexts it was proven (anonymous, non-owner, low role) and against which test objects.
- What the proof demonstrated at proof-of-concept level, and what it deliberately did not attempt (no bulk enumeration, no real-user data, no destructive mutation).
- Severity reasoning based on the data class and the multiplier available, not on hypothetical chaining.

### Path

Give the path an engineer can follow:

1. The exact query sequence to reproduce, in order, naming which test account runs each step.
2. The expected result at each step for a vulnerable build.
3. The expected result at each step after a correct fix.
4. The control the fix should add and where it belongs: resolver-level authorization, per-operation cost accounting, alias and batch accounting, or schema exposure policy.
5. A retest query set the fixer can run without your notes.

### Coverage note

Close the report with the access matrix, the schema areas not covered (for example subscriptions untested because none exist), and any endpoint variants you could not test and why. Coverage honesty is part of the deliverable.

## Defence notes

For defenders and fixers reviewing a finding:

- Authorize in resolvers, per object and per field. Operation-level checks cannot see which objects a nested selection actually touches.
- Treat deprecated and alternative entry points as first-class surface. Search, export, and legacy fields need the same checks as the primary field.
- Disable introspection and field suggestions for unauthenticated and unprivileged contexts in production, and verify the setting on every endpoint variant, including origins behind a gateway.
- Account cost per operation, not per request. Count aliases, batch entries, fragment expansions, and resolver invocations in one budget, and enforce depth and breadth limits together.
- Apply rate limiting and authentication throttling to operations, so batching and aliasing cannot multiply attempts for free.
- Make "not found" and "not authorized" indistinguishable for object lookups, to remove existence oracles.
- Reject mutations over GET, require a custom header or equivalent for cookie-authenticated state changes, and treat persisted query registration as a privileged act.
- For federation, never expose subgraph endpoints without their own authorization, and never let subgraphs trust identity headers from anything but the gateway.
- Authorize subscriptions per event, not only at connect time, and enforce topic and argument ownership server-side.
- Log the operation name, a hash of the query, the authenticated identity, and per-operation cost, so abuse shapes are visible in review.
- Add regression tests that replay the owner and non-owner query sets from the finding against every release candidate schema.

## Common mistakes

- Reporting introspection alone as a critical finding. Introspection is exposure; its severity comes from what it reveals and what authorization then fails to stop.
- Testing authorization only on root fields. Nested paths, search, and export fields are where the gaps concentrate.
- Proving IDOR with real user identifiers. Two test accounts prove the class; anything more is exposure, not evidence.
- Confusing a plain IDOR with an alias bypass. Run the unaliased control first; aliases may only scale a flaw that already exists.
- Declaring a denial-of-service risk from one deep query that returned quickly. Cost findings need baseline-versus-multiplier measurements.
- Running cost proofs at destructive scale. The smallest multiplier that shows the effect is the correct proof; degradation is a stop condition, not a result.
- Testing batching only for acceptance. The interesting questions are per-entry authorization, auth mixing, and what the rate limiter counts.
- Forgetting endpoint variants. A locked-down gateway over an open origin, or a guarded POST beside an open GET, invalidates the headline claim.
- Mixing up test tokens and then reporting the confusion as a vulnerability. Label contexts and re-run from a clean session before claiming.
- Ignoring mutations because queries were the focus. Write paths frequently carry weaker checks than read paths on the same type.
- Treating a federation's composed schema as the whole surface. Subgraphs are endpoints too, when they are reachable and in scope.
- Skipping the negative results. The access matrix with its correct denials is what makes the incorrect allowances believable.

## Self-check

Before submitting work from this skill, confirm every item:

- [ ] Gate record completed before the first active query: endpoint, scope, permission, accounts, limits, stop conditions.
- [ ] Endpoint variants enumerated and each tested or explicitly marked untested with a reason.
- [ ] Introspection checked in every auth context, not just anonymous.
- [ ] Schema inventory recorded with its date, including deprecated fields and identifier-taking fields.
- [ ] Access matrix built across anonymous, non-owner, owner, and each role, at root, nested, and alternative entry points.
- [ ] Alias IDOR proven with the unaliased control first, using only test accounts' objects, at proof scale.
- [ ] Batching tested for acceptance, per-entry authorization, auth mixing, and rate limit accounting.
- [ ] Cost claims backed by baseline-versus-multiplier timings at the smallest effective scale.
- [ ] Mutations tested for identifier swapping and authorization, executed only on test objects, and reverted where possible.
- [ ] GET, persisted query, caching, and CSRF posture checked for state-changing operations.
- [ ] Subscriptions and federation surfaces tested where they exist and are in scope, or marked not applicable.
- [ ] Error and suggestion leakage recorded, including any existence oracle, with test identifiers only.
- [ ] Evidence -> Finding -> Path format used, with raw queries, responses, and control cases attached.
- [ ] No bulk enumeration, no real-user data beyond the permitted minimal proof, no destructive-scale queries.
- [ ] Coverage note lists untested schema areas and endpoint variants honestly.
