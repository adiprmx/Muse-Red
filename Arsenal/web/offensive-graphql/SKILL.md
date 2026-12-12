---
name: offensive-graphql
description: Assess GraphQL APIs for introspection exposure, authorization gaps, batching and alias abuse, and query-cost flaws during authorized security testing engagements.
---

# GraphQL Attacks

Map a GraphQL schema, then test whether authorization, cost controls, and field-level rules hold when queries are batched, aliased, nested, and replayed in shapes the client never sends.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites: fluent HTTP (methods, content types, cookies vs. bearer tokens), JSON fluency, ability to read a GraphQL schema in SDL and to write queries, mutations, fragments, and subscriptions by hand, and two test accounts at different privilege levels. Familiarity with the target's server implementation family (Apollo, Yoga/Envelop, graphql-ruby, graphql-java, Hasura, Strawberry, gqlgen, HotChocolate) is a strong advantage because defaults for introspection, batching, suggestions, and CSRF protection differ by implementation and version — fingerprint before assuming.

Core concepts that everything else in this skill depends on:

- One endpoint, client-chosen shape: the client, not the server, decides which fields execute. Authorization and cost therefore live at field/resolver level; route-level controls see a single undifferentiated endpoint (OWASP GraphQL Cheat Sheet; OWASP WSTG-APIT-01, Testing GraphQL).
- Resolvers are the enforcement point: a resolver is ordinary application code that fetches data per field. A check on the root field does not propagate to nested resolvers, alternative root fields, or federation entity resolvers reaching the same object.
- Introspection is a built-in meta-API: `__schema` and `__type` describe the whole graph, and every type also answers `__typename`. Disabling introspection is hygiene, not a boundary — field suggestions (a separate validation feature of graphql-js and its ports), federation's `_service { sdl }`, client-shipped operations, and persisted-query artefacts each leak the schema independently.
- One request is not one unit of work: aliases, array batching, fragments, and nesting multiply resolver executions inside a single HTTP request. Any control that counts HTTP requests — rate limits, brute-force throttles, WAF rules — undercounts by design unless it also counts operations and cost (OWASP API Security Top 10, API4:2023 Unrestricted Resource Consumption).
- Cost must be decided before execution: depth limits, amount/pagination limits, and static cost analysis all operate on the parsed document before resolvers run. A control that measures cost after execution is an accounting log, not a defence (OWASP ASVS 4.3.1 requires at least one of allowlist, depth limit, amount limit, or cost analysis for GraphQL services).
- Identifiers are capabilities until checked: global IDs, Relay `node(id:)` fields, and `_entities` representations all fetch objects by key. Every such path needs the same ownership check as the primary query field (OWASP API1:2023, Broken Object Level Authorization).

> **The principle:** GraphQL changes the attack surface of an API rather than simply adding to it. A REST API exposes many endpoints, each with its own authorization checks. A GraphQL API usually exposes one endpoint and a large schema, and authorization must be enforced per type, per field, and per object inside resolvers. Any check that is applied at the operation level but not at the resolver level, or on one field of a type but not on an equivalent field of another type, is a gap an attacker can reach with a single well-shaped query.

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

> [!WARNING]
> Do not use this skill against an endpoint that has not been confirmed in scope merely because it shares a domain with an in-scope web application. Confirm the endpoint itself is covered by the authorization.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step in this skill, record the following in your engagement notes and confirm each item:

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

```mermaid
flowchart TD
    A["1 · Discover and fingerprint the endpoint"] --> B["2 · Establish authentication context"] --> C["3 · Recover the schema"] --> D["4 · Test field and type authorization"] --> E["5 · Test alias-based IDOR and enumeration resistance"] --> F["6 · Test batching and operation handling"] --> G["7 · Test query cost: depth, breadth, and complexity"] --> H["8 · Test mutations, subscriptions, and secondary surfaces"] --> I["9 · Validate, minimise, and hand off"]
```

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

### Worked walkthrough — introspection off, schema recovered, authorization gap proven

A composite walkthrough at proof scale, using only two tester-owned accounts (Owner A, Non-owner B). It demonstrates how the phases chain and where testers most often stop one step too early.

| Step | Action | Result and decision |
|---|---|---|
| 1 | POST `{ __typename }` to the candidate endpoint | Response carries `"__typename": "Query"` — the universal GraphQL confirmation described by PortSwigger. Endpoint confirmed as GraphQL |
| 2 | Fingerprint the implementation (error-format probes; graphw00f where available) | Error phrasing matches the graphql-js family. Consequence: field suggestions are expected to be present unless explicitly disabled, because suggestion generation is a graphql-js validation behaviour copied by several ports |
| 3 | Send a full introspection query as anonymous and as B | Both refused with an introspection-disabled error. Recorded as "introspection off in both contexts" — and explicitly not recorded as "schema protected" |
| 4 | Probe a deliberately misspelled field on a type known from the shipped web client | Error replies with a "Did you mean …?" suggestion naming a real field the client never calls. Suggestion channel is live |
| 5 | Reconstruct the schema slice that matters (suggestion mining by hand at small scale, or Clairvoyance with a wordlist where scope permits the request volume) | Recovered types include an order type with an identifier argument and a deprecated predecessor field. Testing now targets those, not the whole graph |
| 6 | Baseline: A queries A's own order by ID (unaliased, single field) | Returns A's order. Legitimate path confirmed |
| 7 | Control: B queries A's order ID, unaliased | Correctly denied. A naive report would stop here and call authorization sound |
| 8 | Nested path: B reaches the same order through a list/search field whose resolver does not repeat the ownership check | A's order returns. The flaw is resolver-level inconsistency, proven with the step-7 control as the contrast |
| 9 | Alias scale check: B sends one query with the unguarded field aliased for A's ID and B's own ID | Both slots return in one response, showing the per-request yield without any bulk enumeration |
| 10 | Cost spot-check: the same field aliased five times vs. once, timing compared | Clear multiplier with no cost rejection. Recorded as a cost-accounting gap at proof scale (5x), not as a denial-of-service claim |
| 11 | Write-up | Finding states: introspection disabled (hygiene present), suggestions enabled (schema recoverable), nested-resolver authorization missing (the actual vulnerability), aliasing scales it, cost accounting absent. Each claim carries its query/response pair and its control |

Lessons: a denied direct query is a control case, not a conclusion; the schema-recovery fallback (suggestions) must be tested whenever introspection is off; and severity belongs to the resolver gap, not to introspection's absence or presence.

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

### Implementation fingerprinting — why the engine name changes the test plan

Defaults differ enough by implementation that the same test means different things on different stacks. Fingerprint first (graphw00f automates this by comparing error formats and behaviours across implementations), then interpret results against that implementation's documented defaults.

| Implementation family | Documented default / behaviour to verify, never assume | Test-plan consequence |
|---|---|---|
| Apollo Server (Node) | Introspection is disabled automatically when `NODE_ENV=production` in Apollo Server 4-era releases; CSRF prevention is enabled by default and rejects requests lacking a non-simple header or content type; array batching support changed across major versions | An introspection success on Apollo usually means a non-production setting or explicit enablement — record which. Test batching acceptance explicitly; do not assume either way |
| GraphQL Yoga / Envelop (Node) | Introspection and suggestions are controlled by plugins; GraphQL Armor plugins (max-depth, max-aliases, block-field-suggestions, cost limits) are the documented hardening add-ons for Apollo/Yoga/Envelop stacks | Presence or absence of Armor-style rejections (characteristic error messages) is itself a fingerprint and a defence inventory |
| graphql-js (reference implementation) | Field suggestions ("Did you mean …?") are generated during validation; this behaviour is the root of the suggestion-leak class and is ported by graphql-core (Python) and others | If the stack is graphql-js-derived, suggestion mining is the expected schema-recovery path when introspection is off |
| graphql-ruby | Introspection and visibility are class-level configuration; persisted-query and visibility features differ from the JS stacks | Verify per-context visibility (ruby visibility profiles) rather than a single global introspection flag |
| graphql-java | Introspection can be disabled via field-visibility settings (`NoIntrospectionGraphqlFieldVisibility` in the OWASP cheat sheet's Java example); DataLoader is the standard N+1 mitigation | Deep-query cost behaviour depends on whether DataLoader batching is actually wired per field |
| Hasura | The engine generates the schema from database metadata; role-based permissions are declarative per table/field, and remote schemas / actions extend the graph | Authorization testing targets the permission model per role; a field missing a permission rule is the classic Hasura gap, distinct from hand-written resolver bugs |
| Strawberry (Python) / Graphene | Python stacks inherit graphql-core suggestion behaviour; subscription handling is asyncio-based | Subscription-count limits deserve explicit testing: CVE-2026-35526 / GHSA reporting for Strawberry described unbounded per-connection subscription allocation (each subscribe message spawning a task) fixed in 0.312.3 — cited as a pattern to test for, with version verification required before claiming it |

### Schema recovery when introspection is disabled — the full fallback ladder

Work the ladder in order; stop at the first rung that yields enough schema to test authorization, and record which rung worked — it is itself a finding about the target's disclosure posture.

| Rung | Method | Mechanism | Limits and notes |
|---|---|---|---|
| 1 | Introspection over alternate transports | Introspection blocked on POST may still answer over GET, or over form-encoded or `application/graphql` bodies, because the block is sometimes implemented per route/content type (PortSwigger documents retrying over GET and alternate encodings) | Also retry per auth context and per endpoint variant (gateway vs. origin) before declaring introspection off |
| 2 | Naive-filter bypass probes | Filters that block the literal string `__schema` can be evaded by whitespace/newline placement the parser tolerates but the string filter does not (documented by PortSwigger) | A success proves the "disable" was a WAF string rule, not an engine setting — report it as such |
| 3 | Field-suggestion mining | Misspelled-field probes harvest "Did you mean …?" names; Clairvoyance automates the loop with a wordlist and assembles an inferred schema JSON | Recovered schema is inferred, not authoritative: arguments, directives, and authorization behaviour still need direct confirmation. Servers that disable suggestions (for example via GraphQL Armor's block-field-suggestions) close this rung |
| 4 | Federation `_service { sdl }` | Every Apollo Federation subgraph exposes `_service { sdl }` returning its full SDL; disabling core introspection does not disable it, because it is added by the federation layer, not the GraphQL implementation (documented in Apollo's federation model and public RunSybil research) | Applies when a subgraph endpoint itself is reachable; on a correctly isolated subgraph it is unreachable externally — which is precisely the control to verify |
| 5 | Client artefacts | Shipped JS/mobile bundles contain real operations; source maps, `.graphql` files, and persisted-query manifests extend the inventory | Artefact operations may be stale; confirm each recovered field live before building tests on it |
| 6 | Error-driven argument discovery | Coercion and validation errors on known fields reveal argument names, input-object fields, required-ness, and enum values | Slow and partial; sufficient to reach identifier arguments, which is where authorization testing value concentrates |
| 7 | Wordlist field brute force without suggestions | Candidate names tested for the difference between "field does not exist" and any other response | Only viable where error responses distinguish the cases; request volume must stay inside the engagement's rate budget |

Contradiction resolved: "introspection disabled" and "schema recoverable" are routinely both true, because at least four independent mechanisms (suggestions, `_service`, client artefacts, APQ registration below) disclose schema outside the introspection path. Reports must state both facts rather than letting one imply the negation of the other.

### Automatic persisted queries (APQ) and allowlist reality

| Fact (per Apollo's own documentation) | Security consequence to test |
|---|---|
| APQ is a performance protocol: the client sends a SHA-256 hash; on `PersistedQueryNotFound` it resends hash plus full query, and the server caches the mapping | In automatic mode, any client can register arbitrary new queries. Registration is a write into the very cache an allowlist was meant to freeze |
| Apollo documents APQ as providing no security features, and GraphOS safelisting (allowlist-only operation) as mutually exclusive with APQ registration | A target claiming "allowlist via APQ" while registration is open has a contradiction at the configuration level; demonstrate by registering one harmless tester query and invoking it by hash alone |
| Hash-only invocation rides GET in many deployments | A registered mutation invocable by hash over GET inherits the CSRF and cache-logging exposure of GET mutations generally |
| Registration responses and errors can confirm whether arbitrary documents parse and validate | Even failed registrations leak validation detail usable for schema recovery (rung 6 above) |

Persisted-query flavours to distinguish in the report: Apollo APQ (automatic registration), Relay-style persisted queries (server-side manifest generated at build time; no runtime registration in the strict model), and deploy-time safelists/trusted documents. The bypass classes differ: registration abuse applies to the first, manifest exposure and operation-name selection within a multi-operation document apply to the second, and stale-operation/variable abuse applies to all three — a trusted document still takes attacker-chosen variables, so authorization and variable bounds remain necessary (a point the GraphQL trusted-documents guidance makes explicitly).

### GraphQL-specific injection — through the resolver, not the protocol

GraphQL does not sanitise anything: argument values arrive at resolver code exactly as supplied, and the injection sink is whatever the resolver does next (WSTG-APIT-01 makes the same point: test GraphQL arguments with the standard injection methodology).

| Sink behind the resolver | Injection shape | GraphQL-specific amplifier | Proof standard |
|---|---|---|---|
| SQL database, string-built query | Classic SQL injection through `search`, `filter`, sort/order arguments | Sort and filter arguments are frequently concatenated into `ORDER BY` / `WHERE` fragments that parameterised value binding does not cover; test ordering arguments as well as value arguments | Error, boolean, or timing differential on tester-owned data only |
| NoSQL store, object-shaped filter | A JSON/`JSON`-scalar or input-object argument passed through as a database filter lets operator keys (for example `$gt`, `$ne`-style operators in MongoDB-shaped APIs) change the query's logic | GraphQL input objects and permissive JSON scalars give the operator keys a legitimate-looking transport that REST form fields rarely provide | Authentication/authorization differential: an operator-shaped filter returning a tester object that a literal filter does not |
| Search backend (Elasticsearch-style query DSL) | Argument interpolated into a query-DSL string | Search fields concentrate string interpolation and often bypass the ORM layer where parameterisation lives | Error differential naming the backend, at probe scale |
| OS command / file path | Argument reaching a shell call, a file read, or an export/render pipeline | Export, avatar, and report fields are the usual carriers; the GraphQL layer hides the sink behind an innocuous field name | Benign identifier read or `id`-class proof only, under the engagement ceiling |
| Stored XSS via returned data | Mutation stores a string; a client later renders a query result without encoding | GraphQL itself is transport, not the sink — classify honestly as stored XSS delivered through the API, not as a GraphQL protocol flaw | Marker rendering in the consuming client context |
| Second-order SSTI / template rendering | Argument or stored field later rendered by a mail/report template engine | The GraphQL mutation is the delivery vehicle; exploitation belongs to the template layer | Cross-reference the template-injection methodology; prove evaluation in the rendered artefact |

Tool note: `sqlmap` can target a captured GraphQL request (WSTG-APIT-01 notes this), and dedicated scanners in this space exist, but manual argument-by-argument testing with tester data remains the evidence standard; automated injection claims require manual confirmation.

### Authorization at resolver level — the complete gap taxonomy

| Gap | Where it hides | Decisive test |
|---|---|---|
| BOLA / IDOR on the primary field | Object fetched by ID argument with authentication but no ownership check (OWASP API1:2023) | Non-owner reads owner's test object |
| BFLA (function-level) | Admin or privileged mutations present in the schema and callable by low roles (OWASP API5:2023) | Low-role account invokes the mutation against its own test object and observes it reach the resolver |
| Nested-resolver gap | Parent field checked; child resolver returning the same sensitive type unchecked | Reach the object through the parent the non-owner may see (walkthrough, step 8) |
| Alternative-entry gap | Search, list, export, "recent", or Relay `node(id:)` fields resolving the same type with weaker checks | Enumerate every root field returning the sensitive type from the schema and test each one; the `node` field is the most commonly forgotten |
| Field-level gap within a type | Summary fields guarded, detail fields (email, address, financial, token-adjacent) not — or the reverse | Test the type's full field list per role, not a sample |
| Deprecated-field gap | Deprecated predecessor keeps its original (weaker) resolver while its replacement was hardened | Always pair-test deprecated and replacement fields |
| Interface/union gap | Authorization checked on the interface, bypassed through a concrete-type inline fragment (or the reverse) | Re-run the sensitive selection through `... on ConcreteType` fragments |
| Directive illusion | A schema directive such as `@auth` is declared but its implementation does not cover every field it annotates, or is absent on the subgraph that actually resolves the field | Test the field through each subgraph/entry point, not only through the gateway |
| Mass assignment via input objects | Mutation input accepts undeclared or privileged fields (role, ownership, balance flags) in lenient parsers | Add one privileged field to a mutation on a tester object; confirm acceptance and effect, then revert |
| Race via aliased mutations | Aliased copies of a check-then-write mutation execute within one request; non-atomic check/write pairs (coupon redemption, balance, one-time claims) can both pass the check | Two aliases of a tester-owned one-time operation; both succeeding is the proof. Keep at tester scale — this is a logic proof, not a load test |

### Cost attacks — measurement discipline and the full vector set

| Vector | Why naive limits miss it | Correct measurement |
|---|---|---|
| Depth over cyclic types | A depth limit set generously (or only on the gateway) still permits exponential resolver fan-out before the limit | Time/size per added level at small depth; report the growth curve, not a single slow query |
| Alias amplification | Alias count is a separate axis from depth; shallow queries can still invoke one resolver hundreds of times | Single-alias baseline vs. small-N alias timing; state N explicitly |
| Batch amplification | Array batching multiplies operations per HTTP request; some implementations removed or capped it by default, others accept it silently | Acceptance test first, then per-entry accounting test |
| Fragment expansion | Overlapping fragments and fragment cycles stress analysers that count the document rather than the expanded selection set; cycles must be rejected by validation (the spec requires fragment-spread validation) — a hang indicates missing validation, and is a stop condition | Expanded-field count vs. analysed cost, inferred from timing at modest scale |
| List/amount abuse | A single field with an unbounded `first`/limit argument returns the whole table; nested lists multiply (list-inside-list is the quadratic case cost analysers specifically weight) | Returned-count and response-size at modest arguments on tester-filtered data |
| Expensive-argument abuse | Filters/sorts that defeat indexes cost more per resolver than the field's nominal cost | Timing delta: indexed filter baseline vs. suspect filter, a few requests only |
| Introspection weight | Full introspection serialises the entire schema and is sometimes excluded from cost accounting | Single-execution timing vs. a normal query; no repetition loops |
| Subscription fan-out | Cost is paid per event per subscriber, long after the initial request's accounting ended | Tester topics and tester events only; count concurrent subscriptions accepted per account at proof scale |
| Parser/document size | Very large documents, deeply nested fragments, or huge variable payloads cost CPU before any resolver runs | Document-size acceptance test at modest scale; note whether a max document size exists |

Defence-side counterpart (what "good" looks like, for the retest): static cost analysis with per-field weights (list fields weighted by their size argument), a depth limit, an amount limit, alias and batch caps, a document-size cap, execution timeouts, and — for first-party APIs — trusted documents. GraphQL Armor's documented plugin set (max-depth, max-aliases, max-tokens, cost-limit, block-field-suggestions, disable-introspection) is a concrete reference implementation of this bundle on Apollo/Yoga/Envelop stacks; `graphql-depth-limit`, `graphql-cost-analysis` / `graphql-validation-complexity` are the libraries the OWASP cheat sheet names for the JS stack.

### Subscriptions — protocol-aware testing

Two WebSocket subprotocols exist and must not be conflated: the legacy `subscriptions-transport-ws` (Apollo's original, `graphql-ws` as its subprotocol name, with `connection_init` / `start` / `stop` messages) and the modern `graphql-ws` library's protocol (subprotocol `graphql-transport-ws`, with `connection_init` / `subscribe` / `complete` messages). Servers may support either or both, with independent validation wiring — the Mercurius case below is exactly a transport-parity failure.

| Check | Method | Documented failure pattern |
|---|---|---|
| Transport parity of limits | Send the same over-depth / over-cost operation over HTTP and over the subscription transport | CVE-2026-30241 (Mercurius, Fastify's GraphQL adapter): the HTTP handler enforced the configured `queryDepth` limit while the WebSocket subscription handler did not call the depth validator at all, bypassing the control until fixed in 16.8.0. Generalised rule: every validation applied on HTTP must be re-tested on the socket |
| Per-connection subscription caps | Open subscriptions with unique IDs on one connection at proof scale | Strawberry GHSA/CVE-2026-35526 pattern: a task allocated per subscribe message with no per-connection limit, giving linear memory growth from one connection (fixed 0.312.3). Test the pattern; claim the CVE only with matching product and version evidence |
| Connect-time vs. per-event authorization | Authenticate at `connection_init`, then test whether events for objects the account cannot access are filtered per event | The common flaw: identity is checked once at connect, while topic/argument filters naming another tester's object are honoured without ownership checks |
| Token lifecycle on long-lived sockets | Expire or revoke the test token mid-connection and observe whether events continue | Sockets outliving token expiry is a documented design tension; record observed behaviour factually rather than assuming re-authentication |
| HTTP-context smuggling | Compare identity resolution between the HTTP handshake headers/cookies and the `connection_init` payload | Implementations differ in which source wins; a mismatch can let a socket assert an identity its HTTP credentials do not hold. Test with tester identities only |
| Subscription cost accounting | Subscribe to a high-frequency tester event and count deliveries | Per-event resolver cost is real spend; absence of any per-account subscription or event-rate cap is the finding |

### Federation and gateway surfaces — beyond the composed schema

| Surface | Mechanism | Test |
|---|---|---|
| `_service { sdl }` on subgraphs | Federation adds `_service` to every subgraph's Query type; `sdl` returns the subgraph's full SDL regardless of introspection settings | Query it on every reachable subgraph; a reachable subgraph plus this field equals full schema disclosure for that subgraph |
| `_entities` on subgraphs | The router fetches cross-graph objects by sending `_entities(representations: [...])` with entity keys (`__typename` plus `@key` fields). A directly reachable subgraph will typically honour representations from any caller that can reach it, because it was built to trust the router | From the tester context, present a representation naming the second test account's entity key; resolution of that entity proves the subgraph performs router-trusted fetches for non-router callers |
| Identity-header trust | Gateways commonly forward identity to subgraphs as headers; a directly reachable subgraph that trusts those headers accepts asserted identities | Only where the subgraph is in scope: assert a tester identity via the forwarded header and compare with the gateway-authenticated result |
| Composition-time access-control gaps | Federation directives (`@authenticated`, `@requiresScopes`, `@policy` in Apollo Federation) are enforced by the router for explicitly queried fields; fields pulled transitively as dependencies of other fields (via `@requires` / context mechanisms) are a documented subtlety where enforcement has historically diverged | Test protected fields both directly and as dependencies of innocuous fields; a difference between the two results is the finding |
| Gateway/origin divergence | Depth, batch, introspection, and suggestion settings configured at the gateway may not exist at the origin/subgraph | Re-run the Phase 1 and Phase 3 checks against each origin directly, where in scope |
| Tracing extensions | Federation tracing can add per-resolver timing and service detail to response extensions | Record extension keys disclosed to ordinary tester contexts |

### CSRF on GraphQL endpoints — the precise conditions

CSRF against GraphQL is conditional, and the conditions are testable one by one. Apollo Server's documented default is instructive: its CSRF prevention rejects requests that would be "simple requests" (no preflight) unless they carry a non-simple header or content type — which defines the attacker's checklist by negation.

| Condition | Why it matters | Test |
|---|---|---|
| Cookie (ambient) authentication | Bearer-header APIs are not CSRF-able by a cross-site form; cookie-authenticated ones may be | Establish which credential the endpoint actually honours cross-site |
| GET acceptance | A mutation (or a persisted mutation by hash) reachable over GET can be triggered by an image/link navigation | Harmless mutation on a tester object over GET; acceptance is the finding, then revert |
| Simple content types accepted | `application/x-www-form-urlencoded`, `multipart/form-data`, and `text/plain` bodies can be sent cross-site without preflight; if the endpoint parses a GraphQL document out of them, a form can deliver a mutation | Submit the tester mutation form-encoded and as `text/plain` carrying a JSON body; record which content types the endpoint honours |
| Missing custom-header requirement | Requiring any non-simple header (for example an Apollo-style CSRF header or an API-key header) forces a preflight and breaks the simple-request path | Absence of the requirement, combined with the rows above, completes the CSRF proof |
| CORS misreading | A permissive `Access-Control-Allow-Origin` is a data-theft enabler for credentialed reads, distinct from CSRF's write forgery; do not conflate them in the report | Record CORS behaviour separately from the CSRF verdict |

### Caching issues specific to GraphQL

| Issue | Mechanism | Test |
|---|---|---|
| Shared-cache key collapse on GET | CDNs key by URL; GraphQL-over-GET puts operation and variables in the query string, but persisted-hash GETs and header-varying auth can collapse distinct users' responses onto one cache key | Repeat the same GET with both test accounts; inspect cache headers and whether B can receive A's cached response |
| POST responses cached by misconfigured intermediaries | Intermediaries that cache by path alone treat the single endpoint as one resource | Compare cache headers on the endpoint; note any `public` caching on authenticated responses |
| APQ cache as shared state | The APQ cache is shared across clients by design; a registered query is invocable by anyone who learns or guesses its hash | Invoke a tester-registered hash from the second account context; expected for reads, a finding when registration was assumed private |
| Persisted-manifest exposure | A publicly fetchable manifest enumerates every production operation | Check manifest URLs discovered from client artefacts; treat exposure as schema disclosure (rung 5) |

### Severity calibration — rating what was actually proven

| Demonstrated result | Honest framing |
|---|---|
| Introspection enabled, authorization holds everywhere tested | Information disclosure / hardening note; severity from what the schema reveals (hidden surfaces, sensitive argument names), not from introspection alone |
| Schema recovered via suggestions with introspection off | The recovery method is the headline: it refutes the claimed control. Rate as disclosure, and let any authorization gap it enables carry its own rating |
| Non-owner reads owner's test object through any single path | Confirmed BOLA; severity follows the data class of the type, with the path (root, nested, `node`, `_entities`) named because remediation differs per path |
| Low role executes a privileged mutation on a tester object | Confirmed BFLA; typically high, scaled by what the mutation changes |
| Alias/batch multiplier with no per-operation accounting, at proof scale | Cost-control gap demonstrated; a denial-of-service rating requires the scaling evidence from the worked cost measurement, not the multiplier alone |
| Cross-account events received on a subscription | Per-event authorization failure; severity follows the event payload's data class |
| Subgraph answers `_entities` / `_service` externally | Architectural exposure: gateway controls bypassable in principle; rate on the tester objects actually resolved through it, and state the architectural consequence plainly |

### Outdated and version-locked assumptions — flagged

| Assumption | Status | Reality to test instead |
|---|---|---|
| "GraphQL endpoints always accept array batching" | Version-locked | Batching support varies by implementation and major version; several stacks removed, capped, or never implemented it. Acceptance is a test result, never a premise |
| "Introspection is on by default everywhere" | Version-locked | Apollo Server disables it automatically in production mode in its 4-era releases; other stacks default differently. Record the observed state per context instead of citing a universal default |
| "Disabling introspection was a sufficient fix (2019-era advice)" | Outdated | Suggestions, `_service { sdl }`, client artefacts, and APQ registration each recover schema independently; modern guidance treats introspection posture as hygiene layered under resolver authorization |
| "Subscriptions mean the legacy protocol" | Outdated | The legacy `subscriptions-transport-ws` and the modern `graphql-ws` (`graphql-transport-ws`) protocols coexist; a server may expose both with different validation wiring |
| "Rate limiting per IP/request is adequate for login mutations" | Outdated | Aliases and batches multiply attempts inside one request from one IP; only per-operation counting addresses the shape |
| "GraphiQL exposure is the main schema-leak risk" | Outdated emphasis | A hosted playground is one surface among at least five disclosure mechanisms in the recovery ladder; closing it alone changes little |

### Adversary grounding

GraphQL abuse in the wild follows the same shapes this skill tests, at production scale.

- MITRE ATT&CK mapping: schema discovery and endpoint probing map to T1595 (Active Scanning) and T1046-adjacent API discovery behaviour in enterprise terms; exploitation of a public GraphQL endpoint maps to T1190 (Exploit Public-Facing Application). Alias/batch credential guessing maps to T1110 (Brute Force, including T1110.004 Credential Stuffing shapes when lists are replayed) executed through T1078 (Valid Accounts) once a guess succeeds. Cost/depth exhaustion maps to T1499 (Endpoint Denial of Service, T1499.002 Service Exhaustion Flood). BOLA-driven collection maps to T1005 (Data from Local System) / T1213 (Data from Information Repositories) depending on where the data rests. These mappings describe the classes; a given finding usually realises only the first one or two techniques.
- Documented abuse pattern — rate-limit evasion by shape, not volume: PortSwigger's Web Security Academy includes a lab class built on bypassing GraphQL brute-force protection by sending many password guesses as aliases in a single request, reflecting the real defensive failure of counting HTTP requests instead of operations. The same shape applies to OTP and token-verification mutations.
- Vendor measurement: Escape's published audit of 1,000 production GraphQL endpoints (vendor study, GraphQL Security tooling data) reported roughly 95% of scanned endpoints with HTTP-level misconfigurations or CSRF potential and roughly 80% vulnerable to denial-of-service or complexity attacks, with about 20% leaking sensitive information. Treat these as one vendor's scanner-derived figures for reachable, unauthenticated-testable endpoints — directional evidence that the misconfiguration classes are endemic, not population statistics for all GraphQL APIs.
- Federation exposure as an architectural finding: public research (RunSybil, 2025–2026) demonstrated that directly reachable Apollo Federation subgraphs disclose their full schema via `_service { sdl }` despite disabled introspection and accept `_entities` fetches as the router would — a deployment-pattern flaw repeatedly found in real estates, not a protocol bug. That proven-in-the-wild vs. by-design distinction is exactly how federation findings should be framed.
- Subscription resource exhaustion has graduated from theory to assigned vulnerabilities (the Strawberry and Mercurius cases in the subscription table), which is why transport-parity and per-connection-cap testing belong in every subscription review rather than in an appendix.
- Lab-only caution: elaborate multi-hop federation dependency bypasses and fragment-cycle hangs are predominantly researcher-demonstrated; report them with that provenance and require live reproduction on the target before rating them.

### Worked cost measurement — how a defensible cost finding is built

Cost findings fail peer review when they rest on one slow response. The defensible shape is a small, complete measurement set, all against tester-filtered data:

| Measurement | Construction | Example reading (shape, not a target claim) |
|---|---|---|
| Baseline | The expensive field once, warm cache, repeated three times | Median recorded; variance noted so later deltas can be judged against jitter |
| Alias multiplier | The same field at 5 aliases, then 10 if the first step is clean | Time and response size scale near-linearly with alias count and no rejection occurs — the multiplier, not the absolute time, is the evidence |
| Depth step | One added nesting level on a cyclic relationship, repeated once | Each level multiplies returned rows; two steps establish the growth direction without approaching any limit |
| Batch comparison | The same operation as 5 separate requests vs. one 5-entry batch | Both succeed identically, while the rate limiter's counter (where observable, for example via limit headers) advances by 1 for the batch — accounting flaw proven without load |
| Limit discovery | Step the multiplier only until the first rejection or the pre-agreed proof ceiling, whichever comes first | The rejection error (or its absence at the ceiling) is recorded verbatim; testing stops there |

Report format for cost findings: vector, baseline, multiplier used, observed scaling, the limit the documentation claims, and the stop point. A finding written this way survives the "you just sent a big query" objection, because the claim is the missing accounting, demonstrated at the smallest scale that shows it.

### Operation semantics that shape testing

| Semantic | Documented behaviour | Testing consequence |
|---|---|---|
| Queries execute in parallel, mutations serially (top-level fields) | The GraphQL execution model runs top-level mutation fields serially, while query fields may resolve concurrently | Race-condition reasoning differs by operation type: aliased mutations are the serial check-then-write case, while concurrent query resolvers are where DataLoader and connection-pool behaviour shows |
| Partial data with errors | A response can carry both `data` and `errors`; one field's failure does not fail its siblings | Per-alias and per-field results must be read individually — a 200 response with an errors array is not a denial, and a denied field beside returned fields is the field-level gap made visible |
| Non-null propagation | An error in a non-null field nulls its parent, cascading upward | Response shape differences between contexts can leak which field failed; record full responses, not status codes, in the access matrix |
| Variables are data, never document | By design, variable values cannot change the document's structure | Any implementation where variable content alters the executed document (string-substitution resolvers, template-built queries) has reintroduced injection at the GraphQL layer itself — a distinct, high-severity implementation flaw |
| Introspection is ordinary GraphQL | `__schema` and `__type` are fields resolved like any others, which is why per-field visibility controls can govern them | "Disabled" claims decompose into: which contexts, which transports, which endpoint variants — each independently testable |

### Chaining GraphQL findings — honest composition

| Chain | Composition | What the chain proves beyond its parts |
|---|---|---|
| Suggestion recovery → deprecated field → BOLA | Schema rung 3 recovers a deprecated field; the deprecated resolver lacks the ownership check its replacement has | The disclosure hygiene failure and the authorization failure compose into unauthenticated-path data access; rate the composed path, with each link evidenced |
| Introspection → hidden mutation → BFLA | Schema reveals a privileged mutation the client never calls; a low role invokes it successfully on a tester object | Schema knowledge converted a hidden surface into a privilege boundary failure; the mutation, not the introspection, carries the severity |
| Alias IDOR → batch accounting gap | Aliased object fetches multiply per request while the rate limiter counts requests | Enumeration resistance fails multiplicatively; the report quantifies yield per request at proof scale instead of performing enumeration |
| `_service { sdl }` → `_entities` on a reachable subgraph | SDL disclosure identifies entity keys; representations fetch the second test account's entity without the gateway | Gateway authorization is architecturally bypassed, not merely misconfigured on one field — the remediation is network isolation plus subgraph-side verification, and the report must say so |
| GET mutation acceptance → cookie auth → CSRF | The three CSRF conditions compose | No single condition is the finding; the composed exploitability is. Report the conditions table with each row's evidence |

### HTTP transport matrix — every way a document can arrive

GraphQL is transport-agnostic, and each transport is a separate enforcement point. Record acceptance per row; a control proven on one row proves nothing about the others.

| Transport shape | What it is | What to test |
|---|---|---|
| POST `application/json` | The standard body: `query`, `variables`, `operationName`, `extensions` | Baseline for every other comparison |
| POST JSON array | Array batching, where the implementation supports it (support varies by implementation and version — Apollo's behaviour changed across major versions) | Acceptance, per-entry auth, rate accounting |
| GET with query parameters | `?query=...&variables=...&operationName=...` | Query acceptance, mutation acceptance, logging/cache exposure of the URL |
| POST `application/x-www-form-urlencoded` | Form-encoded operation fields | CSRF simple-request path; parser differences vs. JSON |
| POST `text/plain` carrying JSON | A simple content type smuggling a JSON body past content-type checks | Whether the server parses by body rather than by declared type |
| POST `application/graphql` | Raw document as the body (supported by some servers) | Acceptance and whether controls keyed to JSON parsing are skipped |
| Multipart request spec | The GraphQL multipart request specification (`operations` and `map` form fields plus file parts) used for uploads in some stacks | Whether uploads are enabled at all; file-variable paths in mutations; size/type validation behind the resolver |
| WebSocket upgrade | Subscription subprotocols (see the subscription table) | Full validation parity with HTTP |

### File upload through GraphQL — the multipart surface

Where the multipart specification is enabled, a mutation argument can be an uploaded file, and the file handling lives in resolver-adjacent code that GraphQL controls never see.

| Check | Flaw shape | Boundary |
|---|---|---|
| Upload reachability | Upload mutation callable by contexts that should not upload (anonymous, low role) | Tester files only |
| Type and size validation | Validation absent, client-side only, or based on the declared content type rather than content | Harmless marker files at proof scale |
| Stored path and name handling | Original filename flowing into storage paths or later rendering (traversal, stored XSS via SVG/HTML uploads) | Tester filenames; no traversal beyond a proof marker in the tester's own area |
| File-variable mapping abuse | The `map` field pointing one file part at multiple variables, or at variables the operation did not intend as files | Small documents; observe parser behaviour factually |
| Second-order rendering | Uploaded content later rendered by web/PDF/template paths | Cross-reference the relevant rendering methodology; the upload is the delivery vehicle |

### Relay global IDs and the `node` field

Relay-style schemas add a standard object-fetch surface that general authorization testing often misses.

| Element | Behaviour | Test |
|---|---|---|
| Global ID format | Commonly an opaque encoding (frequently base64) of type plus internal key in Relay implementations | Decode only tester objects' IDs to learn the format; never decode third-party IDs |
| `node(id:)` root field | Fetches any node type by global ID through one field | Test `node` with the second account's tester object ID even when every type-specific field correctly denies it — `node` is a separate resolver path |
| Type confusion via re-encoding | Re-encoding a tester ID under a different type name and asking `node` for it | Whether resolution honours the asserted type or the stored object; tester IDs only |
| ID predictability beneath opacity | Sequential internal keys remain sequential after decoding | Report the enumeration consequence using tester IDs at proof scale only |

### Directive and variable edge cases — extended

| Case | Mechanism | Signal |
|---|---|---|
| `@skip` / `@include` with variables | Static cost/authorization analysis sees the document; execution sees the variable values. An analyser that assumes the cheap branch undercounts the expensive one | Cost or access behaviour changes when the controlling variable flips, with an identical document |
| Variable default values | A variable omitted by the client falls back to a schema default that may select broader data (larger page size, wider filter) than any value the real client sends | Omit the variable entirely and compare result scope against explicit values |
| Coercion differences | A variable supplied as a JSON string vs. number vs. list can coerce differently across implementations, changing which resolver branch runs | Test the identifier argument in each JSON type the schema nominally forbids; inconsistent handling is the finding |
| Operation-name selection in multi-operation documents | A persisted or shipped document may contain several operations; the request chooses one by name | Invoke each operation name in a tester-obtained document and confirm each is individually authorized |
| Fragment on an interface vs. concrete type | Already covered in the authorization taxonomy; retest after any schema change, because composition changes silently alter which resolver answers | Regression item in the retest set |

### Error behaviour as an oracle — extended calibration

| Oracle | Construction | What one bit tells you | Calibration requirement |
|---|---|---|---|
| Exists vs. forbidden vs. absent | Query a tester-owned ID as non-owner, a random ID, and an owned ID | Whether the API distinguishes the three states (an existence oracle exists if any two responses differ observably) | All three samples recorded; the fix target is indistinguishable responses for forbidden and absent |
| Suggestion proximity | Field guesses at varying edit distances from a known field | Which candidate names are real, ranked by suggestion behaviour | Treat a suggestion as confirmation of the suggested name only, not of the guessed name |
| Resolver error vs. validation error | A type-mismatched variable (reaches coercion) vs. a well-typed value reaching the resolver and failing there | Whether input reached application code — the injection-testing foothold | Keep probes on tester data; error text quoted minimally in evidence |
| Timing via resolver cost | A field whose resolver cost depends on a condition (for example a search matching tester records) | One boolean per request where no content channel exists | Baseline distribution plus threshold, as with all timing oracles; smallest question set that proves the point |

### Defence verification — persisted queries and cost analysis in depth

Use this table at retest to distinguish a real control from a claimed one.

| Claimed control | Verification | Reality check |
|---|---|---|
| "Introspection is disabled" | Test every transport row, every auth context, gateway and origin, plus `_service { sdl }` on subgraphs | Hygiene, not a boundary; pair it with the suggestion test below |
| "Field suggestions are disabled" | Misspell a known field in each context and transport | Suggestions are a separate feature from introspection (graphql-js validation behaviour); disabling one does not disable the other |
| "Persisted queries only" | Attempt an ad-hoc query; attempt APQ registration of a new harmless query; attempt hash-only invocation of an unregistered hash | If registration is open, the allowlist is writable by attackers and the control fails (Apollo documents APQ and safelisting as mutually exclusive) |
| "Cost analysis is enforced" | Re-run the depth, alias, fragment, and list vectors at proof scale and compare against the claimed budget | Analysis must run before execution and must price aliases, fragments, and list sizes; post-hoc cost logging is not enforcement |
| "Depth limit is set" | Test at the gateway, at the origin, and over the subscription transport | The Mercurius CVE pattern: a limit wired into one transport handler and absent from another |
| "Authorization is resolver-level" | Re-run the full gap taxonomy, including `node`, deprecated fields, nested paths, and `_entities` | One passing entry point does not evidence the others |
| "Mutations cannot ride GET / simple requests" | GET mutation probe and form-encoded / `text/plain` mutation probes with cookie auth | This is the Apollo CSRF-prevention behaviour; verify the target implements an equivalent, whatever its stack |
| "Subscriptions are capped and authorized per event" | Per-connection cap probe at proof scale; cross-account topic probe with tester events | Connect-time-only checks and uncapped per-connection allocation are the two documented failure shapes |
| "Errors are masked in production" | Trigger validation, coercion, and resolver errors in each context | Masking must cover extensions/tracing fields as well as the message text |

### Extended tooling — documented behaviour, not magic

| Tool | Documented behaviour used in this skill | Limits to state in the report |
|---|---|---|
| graphw00f | Fingerprints the GraphQL implementation by comparing error messages and behaviours across engines | A fingerprint is an identification aid; version-level claims need corroboration |
| graphql-cop | One-pass audit probing a fixed checklist: introspection, field suggestions, batching/aliasing posture, GET acceptance, tracing/debug exposure, and related misconfigurations | Checklist findings are leads; each requires the manual control-case proof from this skill before it is reported as a vulnerability |
| InQL (Burp Suite extension and standalone) | Consumes introspection output, generates per-field query/mutation templates, and supports scanning for known GraphQL issues from inside Burp | Depends on a schema source; with introspection off it works from a reconstructed schema and inherits that schema's uncertainty |
| Clairvoyance | Reconstructs an inferred schema from field-suggestion errors using a wordlist, without introspection | Output is inferred and partial by design; servers with suggestions disabled yield little. Request volume must fit the engagement's rate budget |
| BatchQL / CrackQL | Automate batched and aliased brute-force shapes (password and OTP guessing) for controlled testing | Use only against tester accounts and only at proof scale; these tools exist to demonstrate the accounting flaw, not to run real credential attacks |
| GraphQL Voyager | Renders an introspection result as an explorable graph of types and relationships | Visualisation only; it executes nothing and proves nothing by itself |
| Altair / GraphiQL (target-exposed or local) | Interactive query construction; a target-exposed instance in production is itself a hardening finding (schema exploration surface) | Distinguish the tester's local client from a target-hosted playground in the report |
| DVGA (Damn Vulnerable GraphQL Application) and vendor labs | Deliberately vulnerable practice targets for rehearsing every technique here offline | Lab behaviour proves technique, never target behaviour; all findings require target-side reproduction |

### Null propagation and partial data — reading errors precisely

GraphQL execution is not all-or-nothing. When a field declared
non-null (`String!`) errors or returns null, the null propagates
to the nearest nullable parent, and the response carries partial
`data` alongside an `errors` array whose entries name the `path`
of the failing field. This semantics is a testing instrument:

- **Authorization oracles in partial data.** Request a list field
  mixing objects the test account owns with objects it does not
  (where the schema accepts a list of IDs). If unauthorized items
  return as nulls *with* an error path while nonexistent IDs
  return as nulls *without* one — or the reverse — existence of
  other tenants' objects is enumerable from the error shape alone,
  even though no field value leaks. Compare three cases side by
  side: owned, other-tenant (second test account), and random ID.
- **List nullability as a denial shape.** In a `[Item!]!` field,
  one erroring item nulls the whole list; in `[Item]` it nulls
  only itself. If a single poisoned record (created by a test
  account with an extreme value in a field other clients render)
  can null a shared list for everyone, that is an availability
  finding whose proof is the before/after pair of responses, not
  a claim about scale.
- **Error `path` and `extensions.code` calibration.** Record the
  exact `extensions` content for validation errors, coercion
  errors, and resolver errors separately. Codes that distinguish
  "not found" from "forbidden" from "unauthenticated" are an
  enumeration oracle; stack traces, SQL fragments, or internal
  hostnames in `extensions` are information disclosure. Masking
  that covers `message` but leaves `extensions` intact is the
  common half-fix — test all three error classes after any fix.

### Interfaces, unions, and inline fragments

Polymorphic fields hide authorization gaps because the guard is
often written on the concrete type the client normally receives:

- Query an interface field (for example `node(id:)` or a search
  field returning an interface) and spread inline fragments for
  *every* implementing type the schema lists, including types the
  UI never renders. A field authorized on `PublicProfile` may be
  unguarded on `AdminProfile` reached through the same interface.
- `__typename` on every item of a polymorphic list tells the
  tester which concrete types actually occur for other tenants'
  objects; a type name that reveals an internal state (draft,
  flagged, suspended variants) is itself a small disclosure to
  note, not to inflate.
- Fragment type conditions that never match still cost validation;
  more usefully, a fragment on a type the account should not know
  exists confirms schema knowledge — keep that in the coverage
  note rather than reporting schema knowledge as a vulnerability.

### Pagination arguments as a cost and enumeration surface

Connection-style fields (`first`/`after`, `last`/`before`, or
offset/limit arguments) concentrate three distinct tests:

| Argument shape | Test | Flaw it proves |
|---|---|---|
| `first: 100000` | Request far beyond the UI page size; measure items returned, bytes, and time against `first: 10` baseline | Missing server-side page-size cap (resource consumption) |
| `first: -1` / `first: 0` | Negative and zero page sizes | Coercion gaps: error, empty page, or (the finding) an unbounded result |
| Cursor replay across accounts | Take `endCursor` from account A's page, present it as account B | Cursors that encode a raw offset/ID without binding to the authorized filter leak position or skip authorization filtering |
| Cursor tampering | Base64-decode a cursor (many implementations encode plain IDs/offsets), alter, re-encode | Unsigned cursors accepted as authority rather than as a hint the server re-checks |
| `totalCount` on filtered connections | Compare counts between accounts with different visibility | Count computed before authorization filtering discloses other tenants' volume |

Cursors are opaque by contract; decoding one for testing is
legitimate, but the finding is never "the cursor is base64" — it
is what the server *accepts* when the decoded value is changed.

### Variable coercion and input-object edges

Variables are coerced against declared types before execution,
and the coercion rules create testable edges:

- **Single value where a list is declared** is coerced to a
  one-element list by the specification; a resolver that assumes
  the client always sends a list may behave differently for the
  coerced shape. Test both shapes on ID-list fields.
- **Null versus absent.** An explicitly null variable for an
  argument with a default value does *not* trigger the default —
  the argument receives null. Fields where null means "no filter"
  (return everything) while absent means "default filter" invert
  the safe behaviour; test absent, null, and explicit values as
  three separate cases on every filter argument.
- **Input objects with extra or missing fields.** Unknown fields
  in an input object are a validation error in spec-conforming
  servers; a server that silently ignores them may also ignore a
  misspelled authorization-relevant field the client believes it
  sent. Missing non-null input fields must error before the
  resolver runs — if the mutation partially applies, record the
  persisted state, not only the error.
- **Enum and ID coercion.** IDs accept both strings and integers
  by specification; an ID argument that reaches a database layer
  typed differently per shape (string `"1"` versus integer `1`)
  can bypass a comparison the resolver performs in one shape
  only. Test both shapes against the second account's object.

### Operation selection and document-level edges

- A document may contain several operations; `operationName`
  selects one. If an allowlist or cost check inspects the first
  operation while execution runs the named one, a benign first
  operation can front for an expensive or unauthorized second.
  Send a two-operation document both ways (with and without
  `operationName`) and compare what executed.
- Unused variables and unused fragments are validation errors in
  strict servers. A server that executes despite them is not
  thereby vulnerable — but it tells the tester validation is
  relaxed, which raises the prior on other validation-dependent
  controls (depth limits implemented as validation rules among
  them). Record it as a fingerprinting observation.
- Field merging: requesting the same field twice with different
  arguments under one alias is a validation conflict; under two
  aliases it executes twice. Cost accounting that counts unique
  field names instead of executed fields undercounts alias
  multiplication — the alias test in Phase 5 doubles as the
  accounting test when timings are recorded per alias count.

### Incremental delivery (`@defer` / `@stream`)

Where the server supports incremental delivery, `@defer` on a
fragment and `@stream` on a list field return an initial payload
followed by patches (typically `multipart/mixed`). Test whether
authorization and cost controls apply to deferred fragments with
the same strength as to the initial payload: a deferred fragment
containing another tenant's field, delivered after an authorized
initial response, is the same authorization gap with a transport
twist — prove it with the second account's object and quote both
payload parts. Also record whether a client that disconnects
mid-stream leaves resolver work running; that is a cost-accounting
observation to state with timings, not an outage claim.

### DataLoader and per-request cache cross-talk

Batching loaders cache per request by design. The flaw shape is a
loader cache that outlives the request or is keyed without the
viewer: account A's authorized fetch populates a cache that
account B's request then reads. Test sequentially — fetch the
object as its owner, then immediately as the non-owner, then
again after a pause — and compare against the non-owner fetching
first in a fresh session. Order-dependent authorization is the
signature; a single non-owner fetch that fails proves nothing
about the cache, so the sequence *is* the evidence and must be
reported in order with timestamps.

```python
def alias_cost(field_cost: int, alias_count: int) -> int:
    """Executed-field cost when one field is aliased N times.

    A cost limiter that charges field_cost once regardless of
    alias_count undercounts by (alias_count - 1) * field_cost.
    """
    if alias_count < 1:
        raise ValueError("alias_count must be >= 1")
    return field_cost * alias_count

def page_size_capped(requested: int, returned: int, cap: int) -> bool:
    """True when a connection honoured its page-size cap."""
    return returned <= cap or returned < requested
```


## Tooling

> [!TIP]
> Use ordinary, verifiable tooling. No specialised local setup is assumed.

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

### Persisted queries and trusted documents — done right

- Build the allowlist at deploy time from the client's real operations (safelisting / trusted documents); do not let the runtime registration path create it.
- Disable automatic persisted-query registration in any deployment that claims allowlist protection. The two are mutually exclusive by design in Apollo's model, and the same logic applies to any stack with a runtime registration endpoint.
- Bind each registered operation to its schema version, and re-validate the registry on schema deploys; stale operations against a changed schema are an untested surface.
- Remember what trusted documents do not do: they fix the document, not the variables. Authorization, variable bounds (page sizes, identifier ownership), and per-operation cost still require enforcement, because an approved operation with attacker-chosen variables can still reach unauthorized objects or expensive result sets.
- Treat the persisted-query manifest itself as sensitive inventory: it enumerates production operations and should not be publicly fetchable.

### Cost analysis — done right

- Analyse the parsed document before execution and reject over-budget operations without running resolvers; a cost figure computed after execution is telemetry, not a control.
- Price the expanded work, not the written document: aliases multiply resolver invocations, fragments expand before execution, and list fields cost in proportion to their size arguments (list-inside-list is the multiplicative case).
- Combine complementary limits rather than choosing one: maximum depth, maximum aliases, maximum batch entries, maximum document size/tokens, pagination amount caps, and an execution timeout. OWASP ASVS 4.3.1 accepts an allowlist, depth limit, amount limit, or cost analysis as the minimum — production APIs should layer several.
- Apply the identical validation pipeline to every transport, including the subscription WebSocket path and any origin/subgraph endpoint that bypasses the gateway.
- Count authentication-sensitive operations (login, OTP, token verification) per operation and per resolver execution for throttling, so batching and aliasing cannot multiply guesses inside one HTTP request.
- Log operation name, document hash, authenticated identity, analysed cost, and the rejection reason for over-budget operations; cost attacks are otherwise invisible in request-count dashboards.

### Schema and error hygiene — done right

- Disable introspection and field suggestions together in production for private APIs, on every endpoint variant; for public APIs where introspection is part of the contract, authenticate and rate-limit it and defend every resolver as if the schema were public — because it is.
- Remove or guard deprecated fields with the same rigour as their replacements; deprecation is a client-compatibility signal, not a security state.
- Mask resolver errors and strip debug/tracing extensions for unprivileged contexts, while logging full detail server-side.
- Make forbidden and absent objects indistinguishable in responses to remove existence oracles.
- Keep playgrounds, IDEs, and schema-download endpoints out of production deployments, or behind the same authentication as the API's most sensitive operation.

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
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- OWASP Cheat Sheet Series — GraphQL Cheat Sheet (disable introspection system-wide in production, depth/amount limits, cost analysis, batching control, access-control validation per request).
- OWASP Web Security Testing Guide — WSTG-APIT-01, Testing GraphQL (introspection, injection through arguments, batching; sqlmap against a captured GraphQL request).
- OWASP API Security Top 10 (2023) — API1 Broken Object Level Authorization, API4 Unrestricted Resource Consumption, API5 Broken Function Level Authorization.
- OWASP ASVS — 4.3.1 (allowlist, depth limit, amount limit, or cost analysis for GraphQL) and 4.3.2 (production introspection posture).
- PortSwigger Web Security Academy — GraphQL API vulnerabilities (endpoint confirmation with `__typename`, introspection over alternate transports, naive `__schema` filter bypass by whitespace, alias-based brute-force protection bypass, Voyager schema visualisation).
- GraphQL specification and graphql-js validation behaviour — field suggestions ("Did you mean …?") generated during validation, fragment-spread validation requirements, `__schema` / `__type` / `__typename` meta-fields.
- Apollo documentation — Apollo Server CSRF prevention defaults, introspection behaviour under `NODE_ENV=production`, Automatic Persisted Queries protocol and its documented lack of security guarantees, GraphOS safelisting as mutually exclusive with APQ registration, Federation `_service` / `_entities` model and access-control directives (`@authenticated`, `@requiresScopes`, `@policy`).
- RunSybil research — Apollo Federation subgraph exposure: `_service { sdl }` schema disclosure and `_entities` fetching on directly reachable subgraphs despite disabled introspection.
- GraphQL Armor documentation — plugin set for Apollo/Yoga/Envelop stacks (max-depth, max-aliases, cost-limit, block-field-suggestions).
- CVE-2026-30241 — Mercurius: query-depth validation enforced on HTTP but not on the WebSocket subscription handler (fixed 16.8.0); GHSA-HV3W-M4G2-5X77 / CVE-2026-35526 — Strawberry GraphQL: unbounded per-connection subscription allocation (fixed 0.312.3). Both cited as transport-parity and subscription-cap patterns; verify product and version before applying either to a target.
- Escape — "What auditing 1000 endpoints told us about GraphQL security" (vendor scanner study; figures quoted in Adversary grounding with their provenance).
- MITRE ATT&CK — T1190 Exploit Public-Facing Application; T1110 Brute Force; T1078 Valid Accounts; T1499 Endpoint Denial of Service (T1499.002 Service Exhaustion Flood); T1595 Active Scanning; T1005 Data from Local System; T1213 Data from Information Repositories.
- Tool documentation — graphw00f (implementation fingerprinting), graphql-cop (configuration audit checklist), InQL (Burp extension and standalone), Clairvoyance (suggestion-based schema reconstruction), BatchQL and CrackQL (batch/alias brute-force shapes), GraphQL Voyager (schema visualisation), Damn Vulnerable GraphQL Application (practice target).
- HackTricks and PayloadsAllTheThings GraphQL pages — used as practitioner indexes for coverage cross-checking only; every technique retained here was verified against the primary sources above.

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| GraphQL Cheat Sheet — OWASP Cheat Sheet Series | https://cheatsheetseries.owasp.org/cheatsheets/GraphQL_Cheat_Sheet.html | Introspection off, depth/amount limits, batching and access control |
| OWASP WSTG: Testing GraphQL (WSTG-APIT-01) | https://wstg.owasp.org/v4.2/4-Web_Application_Security_Testing/12-API_Testing/01-Testing_GraphQL/ | Introspection/injection/batching test objectives |
| GraphQL API vulnerabilities — PortSwigger Web Security Academy | https://portswigger.net/web-security/graphql | __typename probing, alternate transports, alias brute-force |
| GraphQL Specification (October 2021) | https://spec.graphql.org/October2021/ | __schema/__type/__typename meta-fields and validation rules |
| GraphQL: Introspection | https://graphql.org/learn/introspection/ | Introspection system behaviour |
| OWASP API Security Project | https://owasp.org/www-project-api-security/ | API1/API4/API5 categories applied to GraphQL |
| Apollo GraphQL Docs: Supergraph Security with GraphOS Router | https://www.apollographql.com/docs/graphos/routing/security | Persisted queries and CSRF prevention in the router |
| Escape-Technologies/graphql-armor | https://github.com/Escape-Technologies/graphql-armor | Max-depth/aliases/cost-limit/block-suggestions plugins |
| Exploit Public-Facing Application (T1190) — MITRE ATT&CK | https://attack.mitre.org/techniques/T1190/ | Public GraphQL endpoint exploitation technique |
| dolevf/graphql-cop | https://github.com/dolevf/graphql-cop | Configuration audit checklist tooling |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-graphql - schema extraction and abuse.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_graphql.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py graphql --help
```

Sinopsis: `usage: offensive_graphql [-h] [--url URL] [--token TOKEN] [--token2 TOKEN2] [--schema] [--suggest] [--alias ALIAS] [--field FIELD] [--batch BATCH] [--query QUERY] [--two-token] [--out OUT] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py graphql --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py graphql --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | — |
| `--token TOKEN` | — |
| `--token2 TOKEN2` | — |
| `--schema` | — |
| `--suggest` | — |
| `--alias ALIAS` | password1,password2,... |
| `--field FIELD` | — |
| `--batch BATCH` | — |
| `--query QUERY` | — |
| `--two-token` | — |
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
