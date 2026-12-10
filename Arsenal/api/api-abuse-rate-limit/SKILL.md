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
