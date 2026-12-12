---
name: api-abuse-rate-limit
description: Assess API abuse and rate limiting controls at proof level, covering limit bypass, batching abuse, quota confusion, and denial-of-service surfaces for authorized testing engagements.
---

# API Abuse & Rate Limiting

Measure whether an API's rate, quota, and concurrency controls actually hold under adversarial use, and prove gaps with small, safe, reproducible evidence.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Rate limiting is not one control. A production API usually stacks several
different limiters that were configured at different times by different teams:

- Per-IP throttles at a CDN, WAF, or load balancer.
- Per-account or per-API-key quotas in an API gateway.
- Per-endpoint application limits in code or middleware.
- Per-resource limits, such as attempts per account, per email, or per order.
- Cost-based limits for expensive operations such as search, export, or AI calls.
- Concurrency limits on in-flight requests, uploads, or long-lived connections.

Abuse findings live in the gaps between those layers. One layer counts by IP
while another counts by key. One layer resets hourly while another resets on a
rolling window. One layer protects the JSON endpoint while the equivalent
GraphQL, mobile, or legacy endpoint has no limit at all. The job of this skill
is to map every limiter that applies to a target endpoint, identify what each
one counts, find the dimension it does not count, and confirm the gap with the
smallest test that proves it.

> **The principle:** Volume is not evidence.

This skill is deliberately proof-level. The goal is never to exhaust a service, degrade it for other users, or generate load that resembles a real attack. A finding is proven when a controlled test shows that requests which should have been throttled were accepted past the documented or observed limit, or that a single logical request can be amplified into disproportionate server work. A handful of requests past the threshold, a timing measurement, or a header sequence is sufficient evidence.

Three abuse families dominate real engagements:

1. Limit bypass: the limiter exists but can be evaded by changing how the
   client identifies itself, how the request is routed, or how it is framed.
2. Batching and amplification abuse: one request does the work of many, so a
   per-request limit no longer reflects real cost.
3. Denial-of-service surfaces: endpoints where a small, cheap request triggers
   expensive, unbounded, or blocking server work. These are assessed by
   measurement and minimal confirmation, never by actually denying service.

A rigorous assessment separates three questions: is there a limit at all, is it
enforced consistently across every equivalent surface, and does it track the
resource that actually costs money or capacity? An endpoint can pass the first
and fail the other two, and those failures are usually the higher-impact ones.

## When to use

Use this skill when:

- An engagement scope includes API abuse, business-logic abuse, or resilience.
- An endpoint handles login, OTP, password reset, coupon, or invite attempts.
- An endpoint is expensive: search, report generation, export, transcoding,
  email or SMS sending, payment attempts, or third-party API calls.
- A client reports scraping, credential stuffing, inventory hoarding, or
  quota exhaustion by a single actor.
- Documentation advertises limits that have never been independently verified.
- A GraphQL, batch, bulk, or multipart endpoint exists alongside single-item
  endpoints.
- A new API version, mobile backend, partner API, or internal API was exposed
  and may not have inherited the gateway policy of the main API.
- A bug bounty program lists rate limiting or abuse in scope explicitly.

Do not use this skill when:

- The scope covers only a static site with no API surface.
- The rules of engagement forbid any request volume above normal browsing.
- The target is a third-party API the client does not own and has not been
  granted testing rights against.
- The only possible proof would require degrading a shared production service.
  In that case, document the design concern from configuration and headers
  alone and mark it as unverified.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission in writing BEFORE any active step.

Before sending a single test request, capture:

| Field | What to record |
|---|---|
| Target | Base URLs, hostnames, API versions, and environments in scope |
| Endpoints | Specific paths or endpoint classes approved for abuse testing |
| Accounts | Test accounts, API keys, and tenants created for this work |
| Permission | Who authorized abuse and rate-limit testing, and in what document |
| Volume ceiling | Maximum requests per minute and total requests agreed with the owner |
| Time window | Approved testing hours, especially for production targets |
| Prohibited actions | Actions explicitly out of bounds, such as real SMS or payment attempts |
| Data rules | Whether responses may be stored, and how long evidence is retained |
| Escalation contact | Who to call if the target degrades during testing |
| Stop condition | The exact signal that ends testing immediately |

Authorization rules for this skill:

- Authorized use only. Never test a public API's limits opportunistically
  because it appears unprotected.
- Stay at proof level. Confirm a bypass with the minimum requests needed,
  typically single digits past the observed threshold.
- Never run an actual denial-of-service test. No flooding, no connection
  exhaustion, no sustained load, no distributed testing from multiple hosts
  unless the engagement is a separately authorized load test with its own plan.
- Never use other customers' accounts, keys, emails, or phone numbers as test
  identities or reset targets.
- Use only test identities for OTP, reset, and notification endpoints. A proof
  that spams a real person's inbox is a harm, not a finding.
- Respect third-party cost. If an endpoint fans out to a paid upstream, treat
  the upstream bill as part of the impact and keep proof volume minimal.
- If the target begins returning widespread 5xx errors or latency spikes that
  affect the whole service, stop, record what was sent, and notify the contact.
- Keep a running request log from the first request. If you cannot account for
  what you sent, you cannot defend the finding or rule out causing an incident.

## Workflow

```mermaid
flowchart LR
    A["1 · Inventory the API surface"] --> B["2 · Establish a baseline"] --> C["3 · Characterize each limiter"] --> D["4 · Test identity and keying bypasses"] --> E["5 · Test routing and surface consistency"] --> F["6 · Test batching and amplification"] --> G["7 · Assess expensive-operation surfaces"] --> H["8 · Validate, bound, and report"]
```

### Phase 1 - Inventory the API surface

1. List every API host, version, and base path in scope.
2. Group endpoints by cost and sensitivity: authentication, recovery,
   verification, search, export, messaging, payment, upload, and admin.
3. Note parallel surfaces for the same function: web, mobile, partner, legacy,
   GraphQL, and internal endpoints reachable from the target.
4. Record documented limits from developer docs, error messages, and headers.
5. Prioritize endpoints where abuse has direct value: money, access, data,
   messages, inventory, or compute.

### Phase 2 - Establish a baseline

1. Send a small series of normal requests to each priority endpoint.
2. Record status codes, response times, and every rate-limit header present.
3. Note the identity the limiter appears to key on: IP, key, account, cookie.
4. Repeat from a second test account or key to see whether counters are shared.
5. Save the baseline transcripts; every later claim is compared against them.

### Phase 3 - Characterize each limiter

1. Increase request count gradually within the agreed ceiling until a limit
   response appears or the ceiling is reached.
2. Record the threshold, the window, and the exact limit response: status,
   headers, body, and whether the response differs from a normal error.
3. Wait and probe to determine whether the window is fixed or rolling.
4. Test whether the counter resets on success, on failure, or on neither.
5. Determine whether the limit is per endpoint, per route group, or global.

### Phase 4 - Test identity and keying bypasses

1. Vary one identity dimension at a time: key, account, IP-forwarding headers,
   user agent, origin, and tenant identifiers.
2. After each variation, check whether the counter restarted or continued.
3. Test identifier framing variants described in the Techniques section.
4. Confirm any apparent bypass by re-running the baseline sequence under the
   varied identity and showing requests accepted past the original threshold.
5. Discard variations that merely produce a different error without acceptance.

### Phase 5 - Test routing and surface consistency

1. Replay the same logical request against every parallel surface found in
   Phase 1.
2. Compare thresholds and limit responses across surfaces.
3. Test path framing variants: trailing slash, case, encoding, method, and
   content type.
4. Check whether limits apply before or after authentication on each surface.
5. Record any surface with no limit or a materially weaker limit.

### Phase 6 - Test batching and amplification

1. Identify batch, bulk, array, and GraphQL surfaces.
2. Send one batch request containing a modest number of operations and compare
   server behaviour with the same operations sent individually.
3. Check whether the batch counts as one request against the limiter.
4. Probe nested, aliased, and repeated operations at small scale.
5. Measure cost signals: response time, response size, and error behaviour.

### Phase 7 - Assess expensive-operation surfaces

1. Identify parameters that control server work: page size, date range, depth,
   resolution, format, filter complexity, and export scope.
2. Increase one parameter at a time in small steps and measure response time
   and size.
3. Look for missing maximums, missing timeouts, and synchronous execution of
   work that should be queued.
4. Stop at measurement. A clear cost curve is the finding; do not push the
   parameter to the point of failure.
5. Note lock and contention surfaces: operations that block a shared resource.

### Phase 8 - Validate, bound, and report

1. Re-run each positive finding once, cleanly, from a fresh counter state.
2. Record the exact request count, identity, and timing that proved it.
3. State the realistic abuse scenario and its business consequence.
4. Separate verified findings from design concerns that could not be proven
   within the agreed volume ceiling.
5. Include remediation guidance mapped to the specific failing layer.

## Techniques

### Identity and keying bypasses

Limiters fail most often because the thing they count is attacker-controlled.

| Variant | Condition | Signal of success | Edge case |
|---|---|---|---|
| API key rotation | Limit is per key, keys are free to create | Fresh key starts at zero counter | Legitimate multi-key use must be distinguished |
| Account rotation | Limit is per account, signup is open | New account bypasses per-account cap | Email or phone verification raises attacker cost |
| No-key fallback | Unauthenticated requests keyed only by IP | Dropping the key changes the bucket | Some gateways bucket all anonymous traffic together |
| Forwarded-IP header spoofing | Gateway trusts X-Forwarded-For | Changing the header resets the counter | Only the first or last hop value may be trusted |
| X-Real-IP / True-Client-IP variants | Proxy sets a different header than the app reads | One header is honoured inconsistently | Behaviour differs between CDN and origin |
| User-Agent keying | Crude bot rules key on agent string | Rotating the agent avoids the block | Rarely the sole key; often a WAF rule only |
| Origin / Referer keying | CORS-oriented rules double as throttles | Changing origin changes enforcement | Browser clients cannot spoof these; native clients can |
| Tenant confusion | Multi-tenant key resolves tenant loosely | Another tenant ID resets or shares quota | Cross-tenant effects can become a data issue |
| IPv6 rotation | Limit is per address, client has a large prefix | Each new address gets a fresh bucket | Per-prefix aggregation defeats naive rotation |
| NAT-shared bucket abuse | Limit is per IP on a shared egress | One actor exhausts the bucket for many users | This is an availability finding, not a bypass |

Key testing notes:

- Change exactly one identity element per run, or the result is uninterpretable.
- A counter that resets is only a finding if the identity element is cheap for
  a real attacker to change.
- Header spoofing only matters when the spoofed value survives to the layer
  that enforces the limit; verify at the origin, not just at the edge.
- Distinguish a bypass from a separate, intentionally higher limit tier.

### Path and routing framing

| Variant | Example pattern | Signal | Edge case |
|---|---|---|---|
| Trailing slash | /login vs /login/ | One form is unlimited | Framework may normalize before routing |
| Case variation | /Login, /LOGIN | Route matches, limiter pattern does not | Mostly affects case-sensitive pattern lists |
| URL encoding | /log%69n | Decoded after limiter matching | Double encoding may reach a different layer |
| Path parameters | /users/1/action vs /users/2/action | Limiter counts per full path | Per-resource limits may be intentional here |
| Method switch | GET vs POST vs HEAD on same route | Only one method is limited | Safe methods may be cached and harmless |
| Content-Type switch | JSON vs form-encoded vs multipart | Parser path differs, limit skipped | Validation may also differ; check both |
| Version drift | /v1 vs /v2 vs unversioned | Older version lacks the policy | Deprecated versions are frequently unmonitored |
| Host header routing | Alternate vhost reaches same app | Gateway policy keyed to main host only | Requires the origin to accept the alternate host |
| Direct origin access | Origin IP bypasses CDN limiter | Edge headers absent, no throttling | Origin lockdown is the real remediation |
| WebSocket / long poll | Upgrade request not counted | Persistent channel sends unlimited messages | Message-level limits may exist inside the channel |

### Window and counter logic

| Weakness | How to detect | Signal | Edge case |
|---|---|---|---|
| Fixed window burst | Send at the end of one window and start of next | Double the nominal limit accepted in seconds | Acceptable for low-risk endpoints |
| No rolling memory | Pause briefly, then resume | Counter fully reset after a short pause | Short windows may be a deliberate trade-off |
| Success resets counter | Interleave valid and invalid attempts | Failed-attempt limit never reached | Dangerous on login and OTP endpoints |
| Failure-only counting | Send malformed requests | Malformed floods are never counted | Validation cost may still be significant |
| Counter increments after work | Trigger slow requests in parallel | Many requests pass before any count lands | Race window grows with response time |
| Distributed counter lag | Hit different regions or nodes quickly | Each node allows the full limit | Eventually consistent stores cause this |
| Negative or overflow values | Send crafted quota parameters if accepted | Limit behaves erratically | Rare; only test where parameters are exposed |
| Retry-After ignored by design | Read the limit response | No Retry-After or reset header present | A usability flaw that worsens client retries |

### Race conditions and concurrency

> [!WARNING]
> Concurrency abuse is assessed with very small parallel batches, typically two to ten simultaneous requests, never with load-generation tooling.

| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Parallel attempt burst | Limit checked before request completes | More attempts accepted than the cap | Needs identical timing; repeat to confirm |
| Check-then-act quota | Balance or quota read, then spent | Quota overspent by parallel requests | Classic on coupon and credit endpoints |
| Single-use token race | Token invalidated after use | Same token accepted twice in parallel | Requires true simultaneity |
| Inventory race | Stock decremented non-atomically | Oversell at tiny parallel volume | Business impact depends on fulfilment |
| Lock missing on resource | Same object edited in parallel | Lost update or duplicated effect | May be a data integrity finding instead |

### Batching and amplification abuse

| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| JSON array batch | Endpoint accepts an array of operations | One request performs many operations | Batch size cap may exist deeper in the stack |
| Bulk endpoint asymmetry | Bulk route lacks the single-route limit | Bulk route accepts large jobs freely | Bulk may be an authenticated partner feature |
| GraphQL aliases | Same field aliased many times | One query repeats an expensive resolver | Alias count limits are the usual fix |
| GraphQL batching | Array of queries in one request | Limiter counts the HTTP request only | Some servers disable array batching |
| Nested depth abuse | Deeply nested relational query | Response time grows sharply with depth | Depth limits and cost analysis mitigate |
| Field duplication | Same field repeated | Resolver executes repeatedly | Depends on server deduplication |
| Multipart multiplication | Many file parts in one upload request | Per-request upload limit bypassed | Per-part and total-size limits both needed |
| Pagination amplification | Page size parameter unbounded | One page returns the entire dataset | Also a data exposure concern |
| Export amplification | Export scope parameter unbounded | One request generates a huge report | Async job queues change the risk profile |
| Fan-out amplification | One request triggers many upstream calls | Upstream quota or cost consumed rapidly | Webhook and notification fan-out are common |

Measurement guidance for batching:

- Start with a batch of five to ten operations. That is enough to show whether
  the limiter counts requests or operations.
- Compare response time and completeness against the same operations sent one
  by one.
- If the batch is counted as one, state the multiplier as the finding; do not
  escalate batch size to find the breaking point.
- Note partial-failure behaviour: batches that retry the whole set multiply
  work further.

### Expensive-operation and denial-of-service surfaces

Assessment only: measure cost curves with small steps and stop early.

| Surface | Cost driver | Safe measurement | Stop signal |
|---|---|---|---|
| Search endpoints | Wildcards, regex, broad filters | Time small vs slightly broader queries | Latency rising non-linearly |
| Sorting and aggregation | Unindexed sort, full-table aggregation | Compare response time across sort keys | Timeout or error on modest input |
| Report generation | Date range, grouping depth | Widen the range one step at a time | Generation time doubling per step |
| File conversion | Format, resolution, duration | Convert the smallest test file | Worker time far exceeds request size |
| Archive handling | Nested or highly compressed uploads | Use a tiny, benign test archive | Extraction ratio clearly unbounded |
| Image processing | Dimensions, filters | Request one modest resize | No dimension ceiling visible |
| Regular expressions | User-supplied patterns | Submit a mildly nested pattern | Disproportionate response time |
| XML / JSON parsing | Deeply nested documents | Send a small nested document | Parser accepts arbitrary depth |
| Password hashing | Login with expensive hash parameters | Time a single attempt | Hash cost with no attempt limit compounds risk |
| Email / SMS sending | One request, many recipients | Send to one test recipient only | Recipient count parameter unbounded |
| Cache-busting | Unique query strings defeat cache | Compare timing of repeat vs unique requests | Origin serves every unique request |
| Slow request bodies | Server waits on incomplete requests | Observe timeout headers only | Do not hold connections open in numbers |
| Unbounded result sets | No default page limit | Request one default listing | Full dataset returned in one response |
| Lock contention | Long transaction on a shared row | Observe behaviour of one long operation | Other test requests queue behind it |

Rules for this family:

- Never send decompression bombs, fork-style payloads, or any artifact whose
  purpose is to exhaust memory or disk, even at small scale. Reason about
  the ratio from documented behaviour and tiny benign inputs.
- Never hold many connections open. Connection-exhaustion is a load test and
  belongs in a separately authorized engagement.
- A single request that takes thirty seconds of server time is already a
  complete finding with timing evidence. Nothing further is required.
- Prefer endpoints in a staging environment for any cost-curve work that
  cannot be bounded confidently in production.

### Authentication and verification endpoint abuse

| Endpoint | Abuse | Why limits matter | Proof standard |
|---|---|---|---|
| Login | Credential stuffing, password spraying | Account takeover at scale | Attempts past stated cap on a test account |
| OTP verification | Code guessing | Small code space, fast exhaustion | Attempts accepted past cap without lockout |
| OTP request | Message flooding, toll fraud | SMS cost and victim harassment | Repeated sends to one test number |
| Password reset | Reset flooding, account enumeration | Victim inbox flooding, privacy | Repeated requests to one test address |
| Magic link | Link request flooding | Inbox flooding, link harvesting | Repeated issuance without cooldown |
| Coupon / promo | Code brute force | Discount discovery | Sequential guesses accepted on a test cart |
| Invite | Invite spam, referral farming | Reputation and reward abuse | Repeated invites from one test account |
| CAPTCHA fallback | Unlimited fallback to weaker check | Bot defence collapses | Fallback path accepts unlimited attempts |
| API key creation | Unlimited key minting | Defeats per-key limits entirely | Multiple keys created by one test account |

### Header and response analysis

Rate-limit headers are evidence even before any bypass is attempted.

| Header | What it reveals | What to check |
|---|---|---|
| X-RateLimit-Limit | Nominal ceiling | Matches documentation |
| X-RateLimit-Remaining | Live counter | Decrements as expected per identity |
| X-RateLimit-Reset | Window reset time | Fixed vs rolling behaviour |
| Retry-After | Required backoff on limit | Present only on limit responses |
| RateLimit-* (standardized) | Combined limit fields | Consistency with X- headers |
| Via / Server | Proxy layers in path | Which layer likely enforces |
| CF-* and vendor headers | CDN presence | Edge vs origin enforcement split |
| Age / X-Cache | Cache involvement | Cached responses may skip counters |
| Set-Cookie | Session identity | Whether limits bind to the session |

Inconsistencies to report: headers present on some routes only, remaining
counts that never decrement, reset times that never arrive, and limit responses
that leak whether an account exists.

## Tooling

Terminal:

- curl for single, inspectable requests with full header output; the baseline
  tool for every limiter characterization.
- A shell loop or seq-driven script for small, counted request series with a
  hard-coded maximum, so a test can never run away.
- jq for parsing JSON responses and extracting counters, tokens, and errors.
- time or curl timing variables for response-time measurement on cost curves.
- openssl s_client and plain DNS tools for confirming alternate hosts and
  direct-origin reachability where scope allows.
- A local text log or spreadsheet for the request ledger: time, identity,
  endpoint, count, status, and headers for every test run.

Browser:

- Browser developer tools network panel to observe real client behaviour,
  header sets, and how the official client handles limit responses.
- A clean browser profile per test account so cookies and sessions never mix
  identities silently.
- Browser timing views to corroborate cost measurements on search and export
  endpoints.

Burp Suite via Burp MCP:

- Proxy history to capture the real application flows before crafting tests.
- Repeater to replay one request while varying a single identity or framing
  element at a time.
- Intruder, at the lowest request rate it offers, only for tiny counted series
  where a scripted client is impractical, and only within the agreed ceiling.
- Comparer to diff limit responses, error bodies, and baseline responses.
- Sequencer-style manual review of OTP and token issuance where message
  flooding or predictable issuance is suspected.
- Site map and target scope settings to keep every sent request inside the
  authorized scope.

Custom scripting:

- A small Python or shell harness with explicit rate caps, a total request
  budget, automatic stop on repeated 5xx responses, and full logging is the
  safest way to run counted series.
- Build the stop conditions into the harness before the first run, not after
  the first surprise.
- Never point a general load-testing tool at a target under this skill; those
  tools exist for separately authorized load engagements.

## Evidence & reporting

> [!TIP]
> Structure every result as Evidence -> Finding -> Path.

Evidence:

- The baseline transcript: normal requests, headers, and counters.
- The test transcript: the exact counted series, the identity used, the
  threshold crossed, and the server's responses past that threshold.
- Timestamps and the request ledger entry for every run.
- Screenshots or saved responses for limit headers and limit error bodies.
- Timing measurements for cost findings, with the small inputs that produced
  them.

Finding:

- Name the failing layer and the dimension it fails to count: identity, route,
  operation, or cost.
- State the documented or observed limit, and the behaviour actually proven.
- Describe the realistic abuse scenario: who would exploit this, at what cost
  to them, and what they gain.
- Rate impact honestly. An unlimited OTP verification endpoint and an
  unlimited public search endpoint are not the same severity.
- Distinguish a missing limit, a bypassable limit, an inconsistent limit, and
  a limit that does not track cost. Each has a different fix.

Path:

- Show the reproduction sequence step by step, with counts small enough for a
  reviewer to repeat safely.
- Show the remediation path: where the control belongs, what it should count,
  and how to verify the fix.
- Include a retest recipe: the same counted series, the expected limit
  response, and the header behaviour that proves closure.

Report hygiene:

- Never include live credentials, session tokens, or real user data in a
  report; redact and reference the request ledger instead.
- State the total number of requests you sent during the whole assessment.
  Owning the volume is part of the credibility of a proof-level engagement.
- Mark anything not proven within the volume ceiling as a design concern,
  clearly separated from verified findings.

## Defence notes

- Enforce limits at the gateway and in the application. Gateway limits stop
  volume; application limits understand accounts, resources, and cost.
- Count operations, not just requests. A batch of one hundred operations must
  cost one hundred units of quota.
- Key limits on the strongest stable identity available: authenticated
  account or key first, IP as a secondary signal only.
- Never trust client-supplied forwarding headers unless they are overwritten
  by your own edge, and enforce the same policy at the origin.
- Apply one policy consistently across web, mobile, partner, legacy, and
  GraphQL surfaces; generate surface policies from a single source.
- Use rolling or sliding windows for sensitive endpoints, and count failed
  authentication attempts regardless of interleaved successes.
- Set explicit maximums on page size, batch size, query depth, export scope,
  upload parts, and request dimensions; reject rather than truncate silently.
- Make expensive work asynchronous with per-account concurrency caps, so a
  single actor cannot occupy every worker.
- Return consistent limit responses with Retry-After, and make the response
  identical whether or not the targeted account exists.
- Alert on abuse patterns, not just volume: identity churn, header anomalies,
  batch multipliers, and cost outliers per account.
- Design for shared-IP reality: per-IP-only limits punish users behind NAT
  and carrier-grade NAT, so pair them with account-level controls.
- Test the limiters in CI with small automated series so a refactor cannot
  silently drop a policy.

## Common mistakes

- Declaring "no rate limiting" after twenty requests when the real limit is
  five hundred per hour; characterize the window before concluding.
- Testing only the web endpoint and missing the unlimited mobile or legacy
  twin.
- Changing three identity elements at once and being unable to say which one
  reset the counter.
- Treating a WAF block page as an application rate limit, or the reverse.
- Counting a cached response as proof the origin has no limit.
- Escalating volume to "be sure" after the threshold was already proven.
- Testing OTP or reset flows against real people's addresses or numbers.
- Ignoring batch and GraphQL surfaces because the REST endpoints looked solid.
- Reporting response-time differences without controlling for caching, warm-up,
  and time of day.
- Forgetting that a per-IP finding may be a shared-bucket availability issue
  rather than a bypass.
- Losing the request ledger, then being unable to prove the test stayed within
  the agreed ceiling.
- Recommending "add rate limiting" without naming the layer, the key, the
  window, and the threshold the fix should implement.

## Deep dive: limiter algorithms and what each one actually promises

Naming the algorithm matters because each algorithm makes a different
promise, fails in a different direction, and needs a different test to
characterise. "100 requests per minute" is not a complete specification
until the algorithm, the key, and the counting point are named.

| Algorithm | State kept per key | Burst behaviour | Boundary behaviour | Typical failure |
|---|---|---|---|---|
| Fixed window counter | One counter, one window start | Full allowance can be spent instantly | Up to 2x allowance across a boundary (end of one window + start of next) | Boundary burst defeats the nominal rate |
| Sliding window log | Timestamp of every accepted request | No burst beyond the true rolling rate | Smooth; allowance returns continuously | Memory cost per key; expensive at scale, so often approximated |
| Sliding window counter | Current + previous window counters, weighted | Near-rolling behaviour, small approximation error | Mostly smooth | Approximation can over- or under-count near boundaries |
| Token bucket | Token count + refill timestamp | Burst up to bucket capacity, then steady refill rate | No window boundary at all | Capacity set too large turns the limiter into a burst permit |
| Leaky bucket (queue) | Queue depth, fixed drain rate | Requests are delayed, not rejected, until queue fills | Smooth output rate | Queueing hides overload as latency; timeouts stack up |
| GCRA (generic cell rate algorithm) | One theoretical arrival time per key | Equivalent to token bucket with less state | Smooth | Implementation errors in the increment/limit arithmetic |
| Concurrency limiter | In-flight count | No rate promise at all; caps parallelism | Allowance returns as requests complete | Slow requests hold slots; one slow client starves others |
| Quota (long window) | Counter over hours/days/billing period | Whole quota can be spent in minutes | Hard stop until period resets | Confused with rate limiting; protects cost, not capacity |

Characterisation tests per algorithm, all at proof-level volume:

1. Fixed window: spend the allowance, note the reset header, then test
   whether a second full allowance is accepted immediately after the
   boundary. Acceptance of roughly double the nominal rate inside a few
   seconds straddling the boundary confirms the fixed-window shape.
2. Token bucket: spend until rejection, then send one request per second
   and record when requests start succeeding again. The recovery cadence
   reveals the refill rate; the initial spend reveals bucket capacity.
   Capacity and refill are separate findings if either is oversized.
3. Sliding window: spend the allowance in two halves separated by half
   the window. A true sliding log frees the first half after half a
   window; a fixed window frees everything at one instant.
4. Concurrency: open a small number of slow test requests (for example a
   report endpoint on a test account) and check whether a further
   request is rejected, queued, or accepted. Never hold connections
   open beyond the agreed small count.
5. Quota: read the documented period and check whether any short-window
   limiter exists alongside it. A daily quota with no per-minute limit
   permits the whole day's abuse in the first minute.

> [!NOTE]
> A limiter can be working exactly as designed and still be the wrong
> design. Report the algorithm, its parameters, and the abuse it permits
> by construction — not only the bypasses that defeat it.

### Counting point: where in the request lifecycle the charge lands

| Counting point | What it protects | What it misses |
|---|---|---|
| On request receipt (before auth) | Edge capacity, connection floods | Authenticated abuse is charged to IP, not account |
| After authentication | Per-account fairness | Unauthenticated floods reach the auth stack uncounted |
| After validation | Only well-formed work consumes quota | Malformed floods are free; parser cost is uncounted |
| On completion / success only | Successful operations (sends, exports) | Failed attempts (login, OTP guesses) are unlimited |
| On downstream call | Third-party spend | Local CPU/memory abuse before the call |
| On response bytes | Bandwidth and data extraction | Request-side cost (search, aggregation) |

The classic composition bug is a success-only counter on a verification
endpoint: correct codes are rare, so the counter almost never moves,
while guesses are never charged. The mirror bug is charging on receipt
for an endpoint whose expensive work happens in a background job, so the
queue grows unbounded behind a compliant-looking limiter. For every
priority endpoint, record the counting point explicitly; it is as much
a part of the control as the threshold.

### Distributed limiter consistency

Production limiters are rarely one counter. The assessor's job is to
establish which consistency model is in force, because the model sets
the real ceiling:

| Model | Real ceiling | Observable signal |
|---|---|---|
| Single central store, atomic increment | The nominal limit | Counter decrements exactly, from every region |
| Per-node counters, no sharing | Limit x number of nodes | Threshold varies between runs as load balancing shifts |
| Per-region counters | Limit x number of regions | Same key gets a fresh allowance per region |
| Asynchronous replication of counters | Limit + replication-lag overshoot | Parallel bursts from two regions both pass |
| Local cache with periodic sync | Limit + sync-interval overshoot | Short bursts exceed; sustained rate converges |
| Fail-open on store outage | Unlimited during outage | Limit disappears when the store is unreachable (test only in staging, or from documented behaviour) |
| Fail-closed on store outage | Zero during outage | Availability risk instead of abuse risk; report as design trade-off |

Atomicity is the other half. A read-modify-write counter ("read count,
compare, increment") admits a race: N parallel requests all read the
same count and all pass. Atomic increment-and-check (for example a
single atomic operation in the store, or a Lua/scripted check-and-set
where the store supports it) closes that race. The proof-level test is
the small parallel batch from the Techniques section: if ten simultaneous
requests against a remaining allowance of one mostly succeed, the
increment is not atomic, whatever the documentation claims.

### Cost modelling: from request counts to resource units

Mature APIs charge in cost units, not requests. Assessing a cost-based
limiter means reverse-engineering the price list:

| Cost driver | How to probe it safely | Finding shape |
|---|---|---|
| Result-set size | Request page sizes 10, 50, 100 on a test collection; compare counter decrement | Counter charges 1 regardless of page size |
| Search breadth | Narrow vs broad filter on test data; compare decrement and latency | Broad scans priced as narrow lookups |
| Export scope | Small vs medium date range on a test account | Export priced as a normal read |
| Fan-out | Operation touching 1 vs 10 child objects (test objects) | Child work unpriced |
| Model/compute tier | Cheapest vs most expensive option on a test key | Premium compute priced as basic |
| Cache miss vs hit | Repeat identical request, then vary one parameter | Cache-busting requests priced as hits |
| Write vs read | Equivalent read and write on test data | Writes priced as reads despite replication cost |

Worked arithmetic for the report: if one request can return 10,000
records and the limit is 100 requests/minute, the data ceiling is
1,000,000 records/minute for that key — state the derived ceiling, not
just the two inputs. Derived ceilings are what make an API4-style
resource-consumption finding concrete: requests/minute x records/request
x bytes/record, or operations/request x downstream cost/operation.

### GraphQL cost analysis in depth

GraphQL collapses many endpoints into one, so route-based limiting sees
a single POST. The controls that replace it, and how to test each at
small scale:

| Control | What it bounds | Small-scale test | Weak form to watch for |
|---|---|---|---|
| Depth limit | Nesting levels | Query nested one level past the documented depth on test data | Depth counted from the operation, not from fragments; fragments hide depth |
| Breadth / field count | Total fields selected | Aliased repetition of a cheap field, modest count | Aliases deduplicated in counting but executed repeatedly |
| Complexity / cost scoring | Weighted resolver cost | Two queries of equal field count, one with an expensive resolver | Flat per-field cost that prices a search resolver as an ID lookup |
| Alias limit | Repetitions of one field | Same field aliased a modest number of times | Limit applied per field name, bypassed by fragment spread |
| Batch limit | Operations per HTTP request | Array of a few operations | Batch counted as one request by the gateway limiter |
| Pagination caps | List sizes inside the query | `first:` argument above the documented cap | Cap enforced on top-level lists, not nested lists |
| Timeout + partial results | Wall-clock execution | Moderately expensive query on test data; observe timeout behaviour | Timeout returns partial data after doing the expensive work anyway |
| Persisted / allowlisted queries | Which documents may run at all | Send a non-allowlisted document | Allowlist enforced in production but a debug endpoint accepts arbitrary documents |

Fragment handling deserves its own probe: a fragment spread inside
itself through other fragments, or the same expensive fragment spread
many times, is where naive depth/field counters undercount. Keep the
probe small — the question is whether the counter sees the expansion,
not how large an expansion the server survives.

### Streaming, WebSocket, and long-lived connection abuse

Request/response limiting does not describe connection-oriented surfaces:

| Surface | Abuse shape | What to check |
|---|---|---|
| WebSocket | One upgrade, unlimited messages; subscription fan-out | Per-connection message rate, subscription count cap, idle timeout |
| Server-Sent Events | Many held connections; expensive per-connection filters | Connection cap per account, filter cost priced at subscribe time |
| gRPC streaming | Long-lived streams carrying unbounded message volume | Stream count, message rate, and deadline enforcement |
| HTTP long polling | Poll frequency as a covert request rate | Poll interval enforced server-side, not by client politeness |
| File download / range requests | Repeated range reads re-serving the same bytes | Byte quota, not request quota; presigned URL lifetime and reuse |
| Presigned upload URLs | URL minted once, reused for many uploads | Single-use or size-bound signatures, expiry, content-length conditions |

For each, the assessment question is identical to the REST case — what
is counted, keyed on what, over what window — but the unit changes from
requests to messages, bytes, subscriptions, or connection-minutes. A
limiter that counts only the upgrade request counts almost nothing.

### Upload and download surfaces

- Declared vs actual size: a `Content-Length` the server trusts without
  enforcing during streaming lets a client declare small and send large.
  Test with a modest overshoot on a test account, never with a huge body.
- Multipart part count: per-file limits without a part-count or total
  limit multiply storage and processing per request.
- Decompression ratio: reason from documented limits and a tiny benign
  archive; never send an actual decompression bomb.
- Image/media dimensions: a small file declaring enormous dimensions
  forces large allocations in decoders; probe with a modest dimension
  step and measure, per the cost-curve rules.
- Download amplification: one request generating a large export, a
  transcoded file, or a signed URL that can be fetched repeatedly by
  anyone holding it. Check expiry, single-use, and whether the URL is
  bound to the requesting account.
- Range-request re-reads: byte-range support without byte accounting
  turns one authorised download into unlimited bandwidth.

### Retries, idempotency, and self-inflicted load

Abuse controls interact with legitimate client behaviour:

| Interaction | Failure mode | Assessment note |
|---|---|---|
| Client retries on 429 without backoff | Retry storm multiplies load exactly when the server is shedding it | Check whether `Retry-After` is present and whether official SDKs honour it |
| Retry of non-idempotent POST | Duplicate sends, charges, or messages | Idempotency keys: are they required, scoped per account, and expired safely? |
| Idempotency key reuse across accounts | One account replays another's key to suppress or duplicate an operation | Keys must be namespaced to the authenticated account |
| Webhook redelivery | Receiver retries cause duplicate processing downstream | Signature + event-ID deduplication on the receiving side |
| Queue redrive / dead-letter replay | Poison jobs loop, consuming worker capacity | Attempt caps and backoff on the job system, visible in config or docs |
| Cache stampede | Many clients miss cache simultaneously and hit origin together | Request coalescing / stale-while-revalidate behaviour, from docs or timing |

A finding here is usually phrased as amplification by design: the
system's own retry machinery converts one attacker request into many
units of work, so the effective limit is the nominal limit multiplied
by the retry factor.

### Identity economics: what a fresh bucket costs the attacker

A per-identity limit is only as strong as the cost of a new identity.
Record that cost explicitly:

| Identity | Cost to mint another | What raises the cost |
|---|---|---|
| IP address (IPv4) | Low to moderate; cloud egress, VPNs, residential proxies | Per-prefix aggregation, reputation, ASN-aware rules |
| IPv6 address | Near zero inside an allocated /64 | Aggregating by prefix (for example /64 or /48) instead of address |
| Anonymous session / cookie | Zero; drop the cookie | Binding limits to something the client cannot discard freely |
| Free account | An email address; minutes | Email/phone verification, CAPTCHA, trial restrictions |
| Verified account | A phone number or payment instrument | Verification strength, velocity checks on signup itself |
| API key under one account | Zero if key creation is unlimited | Per-account aggregate quota across all keys |
| Tenant / workspace | Zero if tenant creation is self-serve | Per-owner aggregate limits across tenants |
| Device fingerprint | Low; fingerprints are spoofable | Treating fingerprint as a signal, never as the sole key |

The derived statement for the report: effective limit = nominal limit x
identities an attacker can mint per unit time x cost tolerance. If
signup itself is unthrottled, every per-account limit downstream is
decorative. Test signup velocity only with test identities you control
and within the agreed volume ceiling.

### Detection and alerting: the defender's half of the finding

Every abuse finding should name the telemetry that would have caught it:

| Signal | Why it matters | Example threshold shape (tune locally) |
|---|---|---|
| 429 rate per endpoint | Limiter engaging at all | Alert on sustained elevation vs baseline, not single hits |
| Identity churn | Many fresh keys/accounts from one source | New identities per source per hour |
| Header anomalies | Forwarded-IP values changing per request | Distinct forwarded values per session |
| Batch multiplier | Operations per HTTP request | p95 operations/request per endpoint |
| Cost outliers | Accounts consuming far above peers | Cost units per account vs cohort percentile |
| Verification failure velocity | OTP/login guessing | Failures per account and per source, both dimensions |
| Signup velocity | Bucket-minting in progress | Accounts per source/ASN per hour |
| Downstream spend | Third-party quota burn | Spend rate vs budget, alert before exhaustion |

If none of these signals exist, that absence is part of the finding:
the limit may hold today, but nobody would know the day it stops holding.

## Worked walkthrough

The harness below is complete and runnable. It starts a tiny local
server with a deliberately naive limiter (per forwarded-IP header,
fixed window), then probes it with a hard request budget and an
automatic stop. Run it against localhost only; adapt the probe half —
never the budget discipline — for an authorised target.

```python
#!/usr/bin/env python3
"""Local rate-limit lab: naive limiter + counted probe. Localhost only."""
import json
import threading
import time
import urllib.request
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, HTTPServer

LIMIT = 5            # requests per window per key
WINDOW = 60          # seconds, fixed window
BUDGET = 40          # hard cap: the probe can never send more than this
counts = defaultdict(int)
window_start = [time.time()]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        now = time.time()
        if now - window_start[0] >= WINDOW:      # fixed-window reset
            counts.clear()
            window_start[0] = now
        # Naive keying: trusts a client-supplied header. This is the bug
        # the probe demonstrates; a real gateway must overwrite it.
        key = self.headers.get("X-Forwarded-For", self.client_address[0])
        counts[key] += 1
        remaining = max(0, LIMIT - counts[key])
        if counts[key] > LIMIT:
            body = json.dumps({"error": "rate_limited"}).encode()
            self.send_response(429)
            self.send_header("Retry-After", str(int(WINDOW - (now - window_start[0]))))
        else:
            body = json.dumps({"ok": True, "marker": "lab-only"}).encode()
            self.send_response(200)
        self.send_header("X-RateLimit-Limit", str(LIMIT))
        self.send_header("X-RateLimit-Remaining", str(remaining))
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # keep lab output readable
        pass


def probe(base, label, headers, n):
    """Send at most n requests; stop early on repeated 5xx."""
    sent = accepted = limited = errors = 0
    for i in range(n):
        if sent >= BUDGET:
            print(f"[{label}] budget reached, stopping")
            break
        req = urllib.request.Request(base + "/lab/otp/verify", headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                status = resp.status
        except urllib.error.HTTPError as exc:
            status = exc.code
        sent += 1
        accepted += status == 200
        limited += status == 429
        errors += status >= 500
        print(f"[{label}] #{i + 1} -> {status}")
        if errors >= 3:
            print(f"[{label}] repeated 5xx, stopping per stop condition")
            break
        time.sleep(0.05)  # stay slow; proof needs counts, not speed
    print(f"[{label}] sent={sent} accepted={accepted} limited={limited}")
    return accepted


def main():
    server = HTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    print(f"lab server on {base}  limit={LIMIT}/{WINDOW}s  budget={BUDGET}")

    # Baseline: one identity spends past the limit and is throttled.
    probe(base, "baseline", {"X-Forwarded-For": "203.0.113.10"}, LIMIT + 3)
    # Variation: change exactly one identity element. If the counter
    # restarts, the limiter keys on a client-controlled value.
    probe(base, "varied-header", {"X-Forwarded-For": "203.0.113.11"}, LIMIT + 3)
    server.shutdown()


if __name__ == "__main__":
    main()
```

Reading the result: the baseline run shows five acceptances then 429s
with `Retry-After`; the varied-header run shows a fresh allowance,
proving the counter keys on a spoofable header. That pair of transcripts
— same endpoint, same count, one element changed — is the complete
evidence shape for a keying finding. On a real engagement the same
harness discipline applies: hard budget in code, stop on repeated 5xx,
one variable per run, full ledger of what was sent.

### Severity calibration for abuse findings

| Scenario | Typical severity driver | Downgrade when |
|---|---|---|
| Unlimited OTP verification | Small code space + no lockout = account takeover | Codes are long, single-use, and expire in minutes with attempt caps elsewhere |
| Unlimited login attempts | Credential stuffing at scale | MFA enforced, breached-password screening, per-account lockout verified |
| Batch multiplier on a read endpoint | Data extraction rate multiplied | Data is public and cacheable; multiplier is small and capped |
| Batch multiplier on a send endpoint | SMS/email cost + victim harassment | Recipients restricted to the account's own verified addresses |
| Expensive search, no cost cap | Capacity exhaustion by few requests | Async execution with per-account concurrency cap verified |
| Per-key limit, unlimited keys | Limit is decorative | Per-account aggregate quota verified across keys |
| Fixed-window boundary burst | 2x nominal rate for seconds | Endpoint is low-risk and the doubled rate is still safe |
| Shared-IP bucket exhaustion | Availability harm to innocent users | Account-level limits carry the real protection |

Severity follows the derived ceiling and the value of what the ceiling
protects, never the raw request count in the proof.

## Sources & references

> **The principle:** Cite the control's own specification before citing
> commentary about it.

- OWASP API Security Top 10 (2023), "API4:2023 Unrestricted Resource
  Consumption" — the taxonomy home for this skill: missing limits on
  operations per request (including GraphQL batching), records per page,
  timeouts, and third-party spend.
  https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption/
- OWASP Cheat Sheet Series, "Denial of Service Cheat Sheet" — layered
  rate limiting, ingress rate and connection controls, load limits.
  https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html
- OWASP Cheat Sheet Series, "GraphQL Cheat Sheet" — depth and amount
  limiting, pagination, timeouts, query cost analysis, batching attacks
  against request-count limiters.
  https://cheatsheetseries.owasp.org/cheatsheets/GraphQL_Cheat_Sheet.html
- IETF RFC 6585, "Additional HTTP Status Codes", Section 4 — defines
  429 Too Many Requests, the `Retry-After` guidance, and the rule that
  429 responses must not be stored by a cache; deliberately does not
  define how the user is identified or counted, which is why keying
  must be tested, not assumed.
  https://www.rfc-editor.org/info/rfc6585/
- IETF RFC 9110, "HTTP Semantics", Section 10.2.3 — `Retry-After`
  syntax: delay-seconds or HTTP-date.
  https://www.rfc-editor.org/info/rfc9110/
- IETF HTTPAPI Working Group, "RateLimit header fields for HTTP"
  (Internet-Draft, draft-ietf-httpapi-ratelimit-headers) — the
  standardising `RateLimit`/`RateLimit-Policy` fields; a draft, so
  record the exact field spellings a target emits rather than assuming
  the current draft text.
  https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/
- OWASP Cheat Sheet Series, "Authentication Cheat Sheet" — throttling
  and lockout expectations for login and recovery endpoints assessed
  in the authentication table above.
  https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
- OWASP Application Security Verification Standard (ASVS) — anti-automation
  and business-logic requirements used as the remediation anchor;
  state the ASVS version cited, as numbering changes between versions.
  https://asvs.owasp.org/
- MITRE CWE-770, "Allocation of Resources Without Limits or Throttling",
  and CWE-400, "Uncontrolled Resource Consumption" — weakness naming
  for findings and scanner-rule mapping.
  https://cwe.mitre.org/data/definitions/770.html

## Self-check

- [ ] Target, scope, permission, volume ceiling, and stop condition recorded
      before the first active request.
- [ ] Every priority endpoint baselined with headers and counters saved.
- [ ] Each limiter characterized: key, threshold, window, and limit response.
- [ ] Identity bypasses tested one variable at a time.
- [ ] Path, method, version, and parallel-surface consistency checked.
- [ ] Batch, bulk, and GraphQL operation counting tested at small scale.
- [ ] Expensive endpoints measured on a cost curve and stopped early.
- [ ] Authentication and verification endpoints tested only with test
      identities.
- [ ] No denial-of-service action taken; all proofs are minimal and counted.
- [ ] Each finding structured as Evidence -> Finding -> Path.
- [ ] Total request volume for the assessment stated in the report.
- [ ] Unproven concerns separated from verified findings.
- [ ] Defence notes mapped to the specific failing layer for each finding.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

api-abuse-rate-limit - map the limiter, then test its bypasses.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/api_rate_limit.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py api-rate-limit --help
```

Sinopsis: `usage: api_rate_limit [-h] --url URL [-n N] [--delay DELAY] [--header [HEADER ...]] [--user-path] [--reset-header] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py api-rate-limit --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py api-rate-limit --evidence ./evidence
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
| `--delay DELAY` | — |
| `--user-path` | — |
| `--reset-header` | — |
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
