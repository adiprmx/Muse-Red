---
name: offensive-race-condition
description: Test web applications for race conditions and TOCTOU flaws: map check-then-act windows, run parallel and single-packet attacks, and prove limit, balance and state bypasses in authorized engagements.
---

# Race Conditions

Find and prove timing flaws in web applications - where concurrent requests slip through check-then-act logic, defeat limits, and corrupt state - at proof-of-concept level, under explicit authorization.

## Overview
Level: Operator

A race condition exists when a system's behavior depends on the timing of
events it does not fully control, and two operations that were designed to
run one after another can be made to overlap. Web applications are full of
implicit sequences: check the balance, then deduct; check the coupon is
unused, then redeem it; check the file does not exist, then create it. Each
sequence has a window between the check and the act. If an attacker can fit
a second request inside that window, both requests pass the check before
either one acts, and the invariant the developer relied on breaks.

The classical name is TOCTOU: time-of-check to time-of-use. The check reads
state at time one; the use acts on that state at time two; nothing guarantees
the state is unchanged in between. Databases without proper transaction
isolation, applications that read-modify-write in application code, file
operations, and multi-step workflows spread across several HTTP requests all
create TOCTOU windows of very different sizes - from microseconds inside one
request handler to days across a business process.

Why this class matters in practice:

- Money: balances, refunds, withdrawals, gift cards, loyalty points.
- Limits: coupon and voucher redemption, rate limits, quotas, trial grants,
  download counts, seat and stock reservations.
- State machines: account activation, password reset, email change, voting,
  likes, follows, one-time actions that stop being one-time under pressure.
- Security controls: OTP and MFA attempt counters, login throttling, invite
  acceptance, permission changes, file checks before processing.

Modern technique has changed the economics of this class. Historically the
attacker fought network jitter: requests sent "at the same time" arrived
spread over tens of milliseconds, wider than most windows. HTTP/2 and
HTTP/3 multiplexing, connection reuse, and especially the single-packet
attack - where an entire burst of requests is framed so it leaves in one
network packet and arrives at the server simultaneously - collapse that
jitter to almost nothing. Windows that were practically unreachable in 2010
are routinely exploitable now. When you test, assume the window is reachable
until measurement says otherwise.

The flip side: races are noisy to test and easy to misread. Concurrent load
produces flaky behavior even in correct applications. This skill therefore
emphasizes baselines, repetition, and state verification after the burst -
the proof is never "one weird response", it is a durable, impossible state
in the system afterwards: two redemptions of one coupon, a balance that went
negative, eleven items where the limit was ten.

## When to use

Use this skill when any of the following is true:

- A feature enforces a numeric limit in application logic: balances, credits,
  stock, seats, downloads, redemptions, attempts.
- A workflow is described as one-time: coupons, invites, reset tokens, votes,
  activations, claims, check-ins.
- A multi-step process spans several requests (reserve, then pay, then
  confirm) and intermediate state is stored server-side.
- Source or behavior suggests read-modify-write: the response echoes a
  counter or balance that the next request then relies on.
- A security control counts attempts (OTP, MFA, captcha, login) and you need
  to know whether the counter is atomic.
- A file operation checks before acting: existence checks, virus-scan-then-
  serve, extract-then-validate, symlink-sensitive paths.
- A previous test showed inconsistent results under light parallel load.

Do not use this skill against features with no check-then-act shape and no
shared mutable state; there is nothing to race.

## Authorization & scope

Gate: before any active step, record the target, the scope and the
permission. No exceptions, and for this class especially, record the load
limits - race testing is load testing's aggressive cousin.

Record, in writing, in the engagement notes:

| Field | What to record |
|---|---|
| Target | Hostnames, application names, environments (prod / staging) |
| Scope | In-scope endpoints and features; explicit out-of-scope items |
| Permission | Who authorized the test, in what document, valid for which dates |
| Load limits | Max concurrent requests, max bursts per minute, total request budget |
| Accounts | Test accounts provided; whether multi-account testing is allowed |
| Value limits | Max monetary or credit value the proof may create or move |
| Data rules | Test data you may create; cleanup duties for created state |
| Stop conditions | Latency, error rates or real-user impact that halt testing |
| Contacts | Who to call if the application degrades during testing |

Rules that follow from the gate:

- Authorized use only. Race tests deliberately stress shared state; on a
  production system that state belongs to real users. Stay on your own test
  accounts and test data unless the scope explicitly says otherwise.
- Proof-of-concept level only: prove the invariant broke (a limit exceeded by
  a small, agreed margin). Do not drain stock, farm credits at scale, or
  convert a proof into real financial gain.
- Clean up: delete or report every artifact your races created - duplicate
  orders, excess redemptions, negative balances - so the client's data is
  left consistent and your findings are reproducible from the report.
- Respect the load budget even when the application looks healthy. A burst
  that tips a shared service hurts users who never consented to the test.
- If you find a race on a money path reachable by ordinary users, prioritize
  reporting over further exploitation.

## Workflow

### Phase 1 - Map candidate operations

1. Walk the application and list every operation that changes shared state:
   purchases, redemptions, transfers, votes, claims, uploads, resets.
2. For each, ask the TOCTOU question: what is checked, when, and what is used
   or written afterwards? Write the check and the act down separately.
3. Note where state lives: database row, cache counter, session, file,
   third-party service. Each store has different atomicity guarantees.
4. Prioritize by value at risk and by window size: multi-request workflows
   and slow backends (reports, imports, external API calls between check and
   act) have the widest windows.
5. Select test accounts and test data you fully control, with known starting
   state you can verify afterwards.

### Phase 2 - Establish the sequential baseline

1. Perform the operation once, slowly, and record the exact request and the
   exact resulting state (balance, count, status) from a reliable read path.
2. Perform it a second time sequentially. Record how the application refuses
   or handles the repeat: error message, status code, silent no-op.
3. Measure normal response time for the endpoint over 10-20 requests; you
   need this to recognize lock contention and queueing later.
4. Confirm the limit or invariant in the application's own terms: read the
   balance back, list the redemptions, count the items. Never trust the
   racing response alone as the state record.
5. Reset or reseed state to the known starting point if the app allows it,
   or note the starting values precisely if it does not.

### Phase 3 - Probe the window with low parallelism

1. Send 2 identical requests as simultaneously as your tooling allows.
2. Compare outcomes: both rejected (window closed or serialized), one
   accepted (expected), or both accepted (invariant broken already).
3. If both are rejected, vary the overlap: same connection vs separate
   connections, HTTP/1.1 vs HTTP/2, requests pipelined vs independent.
4. Escalate gradually: 5, then 10, then 20 concurrent requests, staying
   inside the agreed load budget, verifying durable state after each burst.
5. Record for each burst: size, technique, responses, and verified end state.

### Phase 4 - Apply synchronization techniques

1. If naive parallelism fails, move to connection-level synchronization:
   prepare all requests and release them together (see Techniques).
2. For HTTP/2 targets, use the single-packet attack shape: warm the
   connection, hold the final frame or byte of each request, then release
   all of them at once.
3. For multi-step workflows, race the step that commits, not the whole flow:
   complete the preparation steps sequentially per session, then fire the
   final commit requests together.
4. Where the window sits between two different endpoints (check on one, act
   on another), interleave them deliberately rather than duplicating one.
5. Repeat successful bursts at least twice. A race you cannot reproduce is a
   note, not a finding.

### Phase 5 - Verify impact and bound it

1. Read the final state through a separate, trusted path (account page, API
   read, admin view if provided) and compare against the invariant.
2. Quantify precisely: limit was N, achieved N+k, with k stated. Small k
   proven cleanly beats large k claimed loosely.
3. Check for side effects outside your target: duplicated emails, webhooks,
   ledger entries, downstream sync jobs. Races often corrupt more than the
   primary record.
4. Stop at the agreed proof margin. Do not scale the burst to "see how far
   it goes" on production value paths.

### Phase 6 - Document and clean up

1. Write up each finding in Evidence -> Finding -> Path format.
2. List every artifact created (order IDs, redemption IDs, account changes)
   and either delete them or hand the list to the client for cleanup.
3. Note the exact technique that worked (protocol, burst size, connection
   strategy) so the client can reproduce the fix verification.
4. Re-run the sequential baseline after any fix to confirm normal behavior
   is unchanged, when fix verification is in scope.

## Techniques

### The TOCTOU model

Every race in this skill reduces to the same skeleton. Name the parts in
your notes before you send a single parallel request.

| Part | Question to answer | Example |
|---|---|---|
| Check | What condition is read before acting? | "Coupon status = unused" |
| Window | What happens between check and act? | DB write, external call, second query, file operation |
| Act | What write relies on the check? | "Mark coupon used, credit account" |
| Shared state | Where does the raced value live? | Row, cache key, file, session, third party |
| Invariant | What must always remain true? | "A coupon credits exactly once" |
| Serialization point | Is there any lock, transaction or unique constraint? | Often none; sometimes partial |

Window-widening factors to look for (they turn theory into practice):

| Factor | Why it widens the window |
|---|---|
| External API call between check and act | Network latency sits inside the window |
| Email or webhook sent mid-operation | Slow, retrying side effects stretch the sequence |
| Multiple sequential queries in the handler | Each query is a gap another request can land in |
| Read from replica, write to primary | Replication lag means the check reads stale state |
| Cache-then-database patterns | Two stores updated non-atomically |
| Long transactions with low isolation | Other transactions see pre-commit state |
| Background job completes the act | Check is synchronous, act is queued - race the queue |
| Human or batch step in the workflow | Windows measured in minutes or hours, not milliseconds |

### Race shapes by target type

| Target | Check | Act | Typical proof |
|---|---|---|---|
| Coupon / voucher | Code unused, balance of code > 0 | Redeem, decrement | One code redeemed 2+ times |
| Balance spend | Balance >= price | Deduct, fulfill | Balance negative or double fulfillment |
| Stock / inventory | Stock >= quantity | Reserve or ship | Oversold: orders exceed stock |
| Gift card / wallet transfer | Funds available | Move funds | Same funds spent twice |
| Rate limit / quota | Counter < limit | Increment, allow | Requests beyond limit accepted |
| OTP / MFA attempts | Attempts < max | Verify code | More guesses than max allows |
| One-time token | Token unused | Consume token | Token accepted twice |
| Vote / like / follow | Not yet voted | Record vote | Duplicate votes from one account |
| Signup bonus / trial | No prior bonus | Grant bonus | Bonus granted repeatedly |
| File upload | File scanned / name free | Store and serve | Unscanned or overwritten file served |
| Password reset | Token valid, unused | Set password | Token reused, or reset races login state |
| Seat / booking | Seat available | Book seat | Same seat sold twice |

### Synchronization techniques

The core skill is making requests arrive inside the same window. Options,
from weakest to strongest:

| Technique | How it works | Strengths | Limits |
|---|---|---|---|
| Naive parallel threads | N threads fire at once from the client | Simple, fine for wide windows | Network jitter defeats narrow windows |
| Connection pre-warming | Open and prepare all connections first, then send | Removes connect/TLS time from the spread | Send timing still varies |
| Last-byte synchronization | Send each request except its final byte; release all final bytes together | Requests complete near-simultaneously | Needs low-level client control |
| HTTP/2 multiplexed burst | Many streams on one connection, frames interleaved | Server sees requests back-to-back | Server may still process sequentially |
| Single-packet attack | Frame the burst so it leaves in a single TCP packet (HTTP/2, using stream and frame control) | Arrival spread near zero; defeats most jitter | Needs supporting client tooling; HTTP/2 only |
| HTTP/3 / QUIC burst | Multiplexed streams over one QUIC connection | Similar arrival properties to HTTP/2 | Tooling less mature |
| Pipelined HTTP/1.1 | Requests queued back-to-back on one connection | Useful on legacy targets | Many servers process strictly in order |
| Local-network positioning | Test from a host close to the target (with permission) | Cuts jitter at the source | Rarely available in external tests |

Practical notes:

- Turbo Intruder (Burp Suite extension) is the standard workbench here: it
  implements connection warming, last-byte sync and single-packet attacks,
  and its request engine is built for exactly this arrival control.
- Gate and timing discipline matter more than burst size. A well-synced
  burst of 10 beats a sloppy burst of 100, and is kinder to the target.
- If the target is behind a load balancer, your burst may scatter across
  backends. That helps when state is per-backend (cache counters) and hurts
  when you needed same-backend contention. Repeat bursts to sample both.
- Some windows only open under specific server load. If a race works once
  and never again, record the conditions honestly rather than forcing it.

### Limit bypass patterns

Limits fail in characteristic ways. Test each shape the feature exposes.

| Pattern | Mechanism | How to test |
|---|---|---|
| Check-then-increment | Counter read, compared, incremented non-atomically | Burst the counted action; count successes |
| Increment-then-check with rollback | Action applied, then undone if over limit | Burst; check for partial or un-rolled-back effects |
| Per-node counters | Each backend counts separately | Burst across connections; watch total vs limit |
| Time-window counters | Fixed window resets at boundary | Straddle the boundary with two half-bursts |
| Negative or overflow values | Quantity fields feed the limit math | Combine race with negative/zero/huge quantities (careful, in scope) |
| Currency / unit confusion | Limit enforced in one unit, charged in another | Race across endpoints using different units |
| Idempotency key reuse | Same key treated as same operation - or not | Replay one key in parallel; then vary keys in parallel |
| Missing idempotency | Retried request applies twice | Parallel-submit the same logical operation |

### Multi-endpoint and cross-operation races

Not every race duplicates one request. Some invariants span endpoints.

| Shape | Description | Example |
|---|---|---|
| Commit-step race | Prepare many times, commit in parallel | Ten reservations held, one payment, ten confirmations |
| Inverse-operation race | Two opposing actions overlap | Withdraw and transfer race so both see the pre-state balance |
| Change-and-use race | A setting changes while it is being relied on | Email change races password reset to the old or new address |
| Delete-and-use race | Object deleted while another flow uses it | Delete account races a purchase completing against it |
| Role-change race | Privilege change overlaps a privileged action | Demotion races an admin action already in flight |
| Cross-account race (if in scope) | Two accounts race shared state | Shared wallet, family plan, team quota consumed twice |

### File and filesystem races

| Pattern | Mechanism | Signal |
|---|---|---|
| Scan-then-serve gap | File served before or during scanning | Upload is downloadable before the scan verdict exists |
| Predictable temp name | Temp file created at a guessable path | Attacker pre-plants or swaps content at the path |
| Symlink following | Check validates a path, act follows a swapped link | Validation passes on one file, processing hits another |
| Extract-then-validate | Archive extracted before entries are checked | Path-traversal or overwrite lands before validation runs |
| Rename / replace race | File replaced between listing and processing | Processor reads attacker-swapped content |
| Existence-check create | "If not exists, create" without atomic create | Two creators both succeed; second overwrites first |

### Database behavior to understand

You do not need to be a DBA, but these facts decide whether a race exists:

| Fact | Consequence for testing |
|---|---|
| Default isolation in many stacks is READ COMMITTED | Non-repeatable reads are normal; app-level check-then-act races thrive |
| SELECT ... then UPDATE in app code is not atomic | The classic window; look for it in behavior and errors |
| Unique constraints are real serialization | If a duplicate insert errors cleanly, the DB is the lock; note it as a control |
| Optimistic locking (version columns) | Second writer fails with a conflict; races convert to errors, not corruption |
| SELECT ... FOR UPDATE serializes on the row | Window closes for that row; try racing a different key or related rows |
| Counters in cache (for example Redis) without atomic ops | GET/SET patterns race; INCR-style atomic ops do not |
| Deadlocks under burst | Signal of real contention; record them, they prove overlap happened |

### Reading results correctly

Concurrent tests produce messy data. Interpret with discipline:

| Observation | Likely meaning |
|---|---|
| All responses success, end state correct once | Server serialized you; no race, or window missed |
| All responses success, end state shows duplicates | Race confirmed; verify via trusted read |
| Mixed success and conflict errors | Partial serialization (constraint or version check) - the control works late |
| Success responses but state unchanged | Requests deduplicated or silently no-opped; check idempotency behavior |
| Timeouts and 5xx under small bursts | Fragile endpoint; stop and reassess load budget before continuing |
| Works on first burst, never again | State changed permanently (expected) or the window needs specific load |
| Different results per backend | Per-node state or staggered deploys; sample more, conclude carefully |

## Tooling

| Tool | Use in this skill |
|---|---|
| Terminal (curl with parallel flags, scripting) | Quick low-count parallelism, baseline timing, scripted bursts |
| Browser | Normal-flow mapping, capturing exact requests and tokens to replay |
| Burp Suite (via Burp MCP) | Capture target requests, manage sessions, compare response sets |
| Burp Repeater with grouped sends | Send a group of requests in parallel or as a single packet (built-in race support in recent versions) |
| Turbo Intruder | The specialist engine: single-packet attacks, last-byte sync, high-control bursts with result tables |
| HTTP/2-aware clients and libraries | Crafting multiplexed bursts where Turbo Intruder does not fit |
| Custom scripts (Python with async HTTP libraries) | Tailored synchronization, multi-session workflows, precise result accounting |
| Collaborator / out-of-band listener | Detecting races whose effect is an asynchronous callback or email |
| Stopwatch discipline (timestamps in logs) | Correlating client send times with server-side effects |
| Application read paths (account pages, APIs) | Trusted post-burst state verification - the actual proof |

Tooling discipline:

- Build the request set offline first: correct cookies, CSRF tokens and
  parameters for every session, verified with single sequential sends.
- Expired tokens mid-burst are the number one cause of false negatives.
  Refresh session material immediately before the burst.
- Log every request in the burst with an index, so responses and end state
  can be matched one-to-one.
- Start every new target with the smallest burst that could prove the point
  and grow only as needed; keep the agreed load budget visible as you work.

## Evidence & reporting

Report every issue in Evidence -> Finding -> Path format.

Evidence (attach, do not paraphrase):

- Sequential baseline: single request, refusal of the second sequential
  attempt, and the verified starting state.
- The burst record: technique used, burst size, protocol, timestamps, and
  the full response set (status codes and key response fields).
- Post-burst state read through a trusted path: balances, counts, redemption
  lists, screenshots or API reads showing the impossible state.
- Repetition record: how many bursts were run and how many succeeded.
- Cleanup record: artifact IDs created and their disposal.

Finding (one per invariant broken, written plainly):

- Title: feature + invariant + result, for example "Coupon redemption race:
  single-use code redeemed 4 times via single-packet burst".
- The check, the window and the act, as identified in your TOCTOU model.
- Preconditions: authentication, account type, any preparation steps.
- Impact stated with exact numbers: limit, achieved count, value at risk,
  and whether real value moved or only test value.

Path (the route an attacker takes, step by step):

1. How the attacker prepares the operation to its commit point.
2. How the requests are synchronized (technique in plain words).
3. What the server does concurrently that it was designed to do serially.
4. The resulting state and what it can be converted into.
5. What a defender would observe: log patterns, duplicate records, timing.

Severity guidance:

| Demonstrated level | Typical severity |
|---|---|
| Money or credit invariant broken, repeatable, ordinary account | High to Critical |
| One-time token or security counter (OTP/MFA) bypassed | High |
| Stock/quota oversell with business impact | Medium to High |
| Low-value gamification counts (likes, points with no value) | Low to Medium |
| Race suspected, reproduced once, state ambiguous | Informational with method notes |

## Defence notes

Recommend fixes that close the window, not fixes that narrow it.

- Make check-and-act atomic: perform the condition and the write in one
  database statement or transaction (for example, an UPDATE with the
  condition in its WHERE clause that must affect exactly one row).
- Use unique constraints for one-time semantics: one redemption row per
  coupon per user, enforced by the database, not by application hope.
- Use atomic counters: database increments or atomic cache operations
  instead of read-modify-write in application code.
- Apply idempotency keys on state-changing endpoints so retries and
  duplicates collapse into one operation.
- Lock deliberately where atomic statements do not fit: row locks
  (SELECT ... FOR UPDATE) or optimistic version columns with conflict
  handling that fails closed.
- Design state machines so transitions are conditional: an update that only
  applies from the expected prior state, verified by affected-row count.
- For file operations: use atomic create-exclusive semantics, unpredictable
  temp names, and do not follow symlinks on paths users influence; serve
  files only after scanning completes.
- Add detection: alert on duplicate redemptions, negative balances, and
  affected-row anomalies; these are cheap invariants to monitor forever.
- Test the fix under the same burst that broke it; a race fix that was only
  read, not raced, is unverified.

## Common mistakes

- Reporting a race from response codes alone, without verifying durable end
  state through a trusted read path.
- One burst, one weird result, one finding. Races need repetition; flaky
  infrastructure needs ruling out.
- Blowing the load budget with huge bursts when a synced burst of ten would
  prove the point - and degrading the target for real users in the process.
- Racing with stale CSRF tokens or expired sessions and concluding the
  window is closed when the requests never executed.
- Racing the preparation step instead of the commit step in multi-step
  flows, then missing the actual window.
- Ignoring the load balancer: concluding "no race" from bursts scattered
  across backends with per-backend state, or vice versa.
- Forgetting side effects: duplicate emails, webhooks and ledger entries
  that persist after the main record is cleaned.
- Treating a unique-constraint error as "not vulnerable" without checking
  whether the rest of the operation (credit, fulfillment) still applied.
- Testing only same-account races when the scope and the design also allow
  shared-state races across accounts.
- Leaving duplicated orders, credits or redemptions in place after the test
  without a cleanup list for the client.
- Confusing application slowness with a race window; slow is not the same
  as non-atomic, and the fix differs.

## Self-check

- [ ] Target, scope, permission AND load/value limits recorded before testing.
- [ ] Candidates mapped with an explicit check, window, act and invariant.
- [ ] Sequential baseline recorded, including how a second attempt is refused.
- [ ] Starting state verified through a trusted read path, not the race target.
- [ ] Bursts started small and stayed inside the agreed load budget.
- [ ] Session and CSRF material refreshed immediately before each burst.
- [ ] Synchronization technique named and appropriate (parallel, last-byte,
      single-packet) for the window size.
- [ ] Every successful burst repeated at least once more.
- [ ] End state verified after every burst via a separate read path.
- [ ] Impact quantified exactly (limit vs achieved), not estimated.
- [ ] Side effects (emails, webhooks, ledger entries) checked.
- [ ] Each finding written in Evidence -> Finding -> Path format.
- [ ] All created artifacts deleted or listed for the client.
- [ ] Defence notes prescribe atomicity (constraint, transaction, atomic op),
      not merely "add a check".

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
