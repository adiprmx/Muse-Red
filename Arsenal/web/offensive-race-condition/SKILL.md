---
name: offensive-race-condition
description: Test web applications for race conditions and TOCTOU flaws: map check-then-act windows, run parallel and single-packet attacks, and prove limit, balance and state bypasses in authorized engagements.
---

# Race Conditions

Find and prove timing flaws in web applications - where concurrent requests slip through check-then-act logic, defeat limits, and corrupt state - at proof-of-concept level, under explicit authorization.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** The flip side: races are noisy to test and easy to misread. Concurrent load produces flaky behavior even in correct applications. This skill therefore emphasizes baselines, repetition, and state verification after the burst - the proof is never "one weird response", it is a durable, impossible state in the system afterwards: two redemptions of one coupon, a balance that went negative, eleven items where the limit was ten.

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

> [!WARNING]
> Do not use this skill against features with no check-then-act shape and no shared mutable state; there is nothing to race.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope and the permission. No exceptions, and for this class especially, record the load limits - race testing is load testing's aggressive cousin.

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

```mermaid
flowchart LR
    A["1 · Map candidate operations"] --> B["2 · Establish the sequential baseline"] --> C["3 · Probe the window with low parallelism"] --> D["4 · Apply synchronization techniques"] --> E["5 · Verify impact and bound it"] --> F["6 · Document and clean up"]
```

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

> [!TIP]
> Recommend fixes that close the window, not fixes that narrow it.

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

## TOCTOU theory in depth

The theory underneath everything above is worth holding precisely, because
it tells you where to look next when the obvious burst fails. Two weakness
classes in the CWE catalogue frame the whole topic:

| Identifier | Name | Core idea |
|---|---|---|
| CWE-362 | Concurrent Execution Using Shared Resource with Improper Synchronization | Two or more execution contexts use a shared resource without proper synchronization, so the outcome depends on scheduling |
| CWE-367 | Time-of-check Time-of-use (TOCTOU) | A condition is checked at one moment and acted on later; the condition can change in the interval, invalidating the check |
| CWE-366 | Race Condition within a Thread | Even a single logical thread can race itself through callbacks, signals, re-entrancy or interleaved async steps |
| CWE-368 | Context Switching Race Condition | State saved and restored across a context switch lets an interleaved operation observe or alter intermediate state |

CWE-367 is the special case that dominates web work: the "resource" is a
database row, a counter, a token or a file, and the "context switch" is
simply another HTTP request handled concurrently.

### Why check-then-act fails: the interleaving argument

A check-then-act sequence is only correct if it is *atomic* - if no other
operation on the same state can interleave between the check and the act.
Without atomicity, two executions of the same correct-looking code produce
an outcome no sequential execution could produce. Consider two requests,
A and B, redeeming the same coupon, where `S` is the coupon state:

| Step | Request A | Request B | Coupon state |
|---|---|---|---|
| 1 | Read state | - | unused |
| 2 | - | Read state | unused |
| 3 | Check passes (unused) | - | unused |
| 4 | - | Check passes (unused) | unused |
| 5 | Write: redeemed, credit A | - | redeemed |
| 6 | - | Write: redeemed, credit B | redeemed (twice) |

Every individual step is "correct". The bug is purely in the interleaving:
both checks were evaluated against a state that the other request was
already committed to changing. This is why code review alone so often
misses races - each request handler reads as sound in isolation. The flaw
lives in the schedule, not in any single line.

Three theoretical properties follow, and each has a testing consequence:

| Property | Meaning | Testing consequence |
|---|---|---|
| Non-determinism | The same inputs produce different outcomes on different runs | A single failed burst proves nothing; repeat and count successes statistically |
| Schedule dependence | Exploitation requires the attacker's operations to land inside a specific window | Synchronization technique, not request volume, is the primary lever |
| Invariant framing | The bug is defined by the invariant it breaks, not by any error message | Always state the finding as "invariant X, expected at most N, achieved N+k" |

### Window anatomy

Not all windows have the same shape. Locating which kind you face decides
the technique:

| Window type | Where the gap lives | Typical size | Primary technique |
|---|---|---|---|
| Intra-request | Between two statements/queries inside one handler | Microseconds to milliseconds | Single-packet burst of the same endpoint |
| Inter-request | Between two requests of a multi-step flow | Seconds to days | Hold sessions at the commit step, fire together |
| Inter-process | Between a web request and a background worker that completes it | Milliseconds to minutes | Race the trigger and the worker's read; burst the trigger |
| Inter-service | Between two services that each hold part of the state | Milliseconds to seconds | Burst both services' endpoints in an interleaved pattern |
| Human-in-the-loop | Between an automated check and a manual approval or batch job | Minutes to days | Submit conflicting operations before the batch runs |

### Substates: the hidden half of the state machine

PortSwigger's race-condition research (James Kettle, "Smashing the state
machine", 2023) added a second, subtler idea to the classical model: while
a request is being processed, the objects it touches often pass through
*transient substates* that the developer never intended to be reachable -
a record that exists but is not yet fully initialized, a flag that is set
before its companion flag, a session that is valid before its permissions
are attached. A second request that arrives during that processing can
interact with the half-built object and observe or use state that does not
exist at any point in the sequential design.

| Substate shape | How it arises | What a racing request may gain |
|---|---|---|
| Created-but-uninitialized | Row inserted first, fields populated by later statements | Object readable/usable with default or null security fields |
| Flag-before-data | A "verified/approved" flag is written before the data it certifies | Action taken on unverified data |
| Session-before-permissions | Session token issued, role assignment happens in a follow-up step | Brief window of default (sometimes elevated) privilege |
| Deleted-but-referenced | Object deleted in one step, dependent records cleaned later | Use of an object that should no longer exist |
| Multi-store skew | Cache updated, database write still in flight (or vice versa) | Two read paths disagree; the permissive one wins |

Substate hunting changes the target selection: instead of duplicating one
request, you pair two *different* requests - one that drives an object
through its transient state, and one that consumes the object - and you
fire the consumer repeatedly while the producer runs. Expect a low hit
rate; substate windows are usually the narrowest of all, which is exactly
why the single-packet technique matters for them.

## The modern web race taxonomy

Contemporary practice, following the taxonomy established in PortSwigger
Web Security Academy material and the research behind it, groups web race
conditions into three families. Classify the target before testing: the
family decides the burst shape.

| Family | Shape | Canonical examples | Burst design |
|---|---|---|---|
| Limit-overrun | One endpoint, one check, duplicated in parallel | Coupon redemption, balance spend, attempt counters, quota checks | N identical requests, maximally synchronized |
| Multi-endpoint | Invariant spans two or more endpoints, or a multi-step state machine | Reserve-then-pay flows, email-change plus password-reset, opposing operations | Prepare all branches to the commit step, then interleave or fire the commits together |
| Synchronization-critical (single-packet) | Window so narrow that ordinary network jitter exceeds it | Substate exploitation, intra-request windows on fast backends | Single-packet attack over HTTP/2; arrival spread compressed to near zero |

Cross-cutting dimensions that refine any of the three families:

| Dimension | Variants | Why it matters |
|---|---|---|
| Same session vs many sessions | One account duplicated, or many accounts against shared state | Some checks are per-session, others per-account or global; test the scope the check actually uses |
| Same object vs sibling objects | One coupon, or two coupons drawing on one shared pool | Pool-level invariants break even when per-object checks are sound |
| Read path | Primary DB, replica, cache, search index | A check served from a lagging replica races the primary's writes without any concurrency bug in the handler |
| Commit path | Synchronous write, queued job, webhook-driven | Asynchronous commits stretch the window and add a second race surface at the worker |

## Single-packet attack mechanics

The single-packet attack is the technique that made narrow windows
practically reachable. Understanding its mechanics tells you when it will
work, when it cannot, and how to adapt when a first attempt fails.

### The problem it solves

Requests sent "simultaneously" from a client do not arrive simultaneously.
Connection setup, TLS negotiation, client scheduling and network jitter
spread an ordinary parallel burst across tens of milliseconds. A window
inside a fast handler may be open for well under a millisecond. The burst
must therefore be assembled *before* it is sent, so that transit is the
only remaining variable - and ideally so that the whole burst crosses the
network as one unit.

### How it works over HTTP/2

HTTP/2 multiplexes many requests (streams) over one TCP connection as
interleaved binary frames. That structure gives the attacker precise
control over the moment each request becomes *complete* from the server's
point of view:

1. Open one HTTP/2 connection and complete the connection preface and
   settings exchange.
2. For each request in the burst, send its HEADERS frame and all but the
   final fragment of its DATA frame. Each request is now fully received
   except for the one piece that marks it complete (the frame carrying the
   END_STREAM flag).
3. Pause briefly (tens of milliseconds is typical in tooling) so every
   prepared fragment is already buffered at or near the server.
4. Release all of the withheld final fragments together, sized so they fit
   in a single TCP packet. The server completes every stream at almost the
   same instant and dispatches them to its worker pool concurrently.

| Element | Role in the attack |
|---|---|
| Stream multiplexing | Many requests share one connection, so there is one transit path and one arrival moment |
| Withheld END_STREAM fragment | A request is not dispatched for processing until it is complete; withholding completion is withholding dispatch |
| Single TCP packet release | Removes per-request network jitter; arrival spread collapses to the server's own frame-parsing time |
| Small request bodies | The release packet has a hard size ceiling (one packet, roughly one MTU of payload); padding, large cookies and verbose headers can push the release across packets and blunt the attack |

### HTTP/2 server behaviour that helps or hurts

| Server behaviour | Effect on the attack |
|---|---|
| Thread-pool dispatch per stream | Ideal for the attacker: completed streams are processed truly in parallel |
| Per-connection serialization | Some stacks process one connection's streams in order; counter it by racing across several connections, or accept the target may only be vulnerable cross-connection |
| Stream concurrency limits (SETTINGS_MAX_CONCURRENT_STREAMS) | Caps burst size per connection; open more connections when a bigger burst is needed |
| Header compression (HPACK) state | Repeated similar requests compress well, which helps keep the release inside one packet |
| Prioritization and flow-control windows | Can reorder or stall streams; keep burst bodies tiny so flow control never engages |
| Load balancer terminating HTTP/2, HTTP/1.1 to backends | The burst may be re-serialized at the balancer; results vary by deployment - record the behaviour you observe rather than assuming |

The HTTP/1.1 ancestor of the technique is last-byte synchronization: send
every request except its final byte over separate warmed connections, then
send all final bytes at once. Servers cannot dispatch an incomplete
request, so completion - and therefore dispatch - is again simultaneous.
It is weaker than the single-packet form (multiple connections, multiple
packets) but works where HTTP/2 is unavailable.

### Failure diagnosis for synchronized bursts

| Symptom | Likely cause | Adjustment |
|---|---|---|
| Burst arrives spread out (server timestamps differ widely) | Release exceeded one packet, or connections were not warmed | Shrink headers/bodies, pre-warm, reduce per-connection burst size |
| All requests processed, none overlap | Backend serializes per connection or per session | Race across sessions/accounts; target a different serialization scope |
| Only some requests in the burst execute | Stream limit reached, or tokens expired mid-burst | Split across connections; refresh session material immediately before release |
| Success rate falls as burst size grows | Server saturates and queues, stretching effective timing | Smaller, better-synced bursts; the window is about overlap, not volume |
| Works against staging, never production | Different topology: balancer, replicas, caching tier | Re-map the production state stores before concluding |

## Timing-window measurement methodology

Guessing at windows wastes load budget. Measure, in this order:

### Step 1 - Baseline latency profile

Send 20-30 sequential requests to the target endpoint under normal
conditions and record the response-time distribution.

| Statistic | What it tells you |
|---|---|
| Median | The handler's ordinary cost; a rough ceiling for any intra-request window inside it |
| p95 / max | Jitter and slow paths (external calls, cold caches) that widen windows intermittently |
| Bimodality | Two distinct latency clusters usually mean two code paths - for example a fast reject path and a slow commit path; the boundary between them is informative |
| Response time vs. payload/state size | Growth with state size suggests scans or loops inside the handler, which stretch the window as data grows |

### Step 2 - Offset sweeping

Instead of firing the pair at exactly the same instant, fire the second
request at controlled offsets relative to the first (for example -20 ms,
-10 ms, -5 ms, 0, +5 ms, +10 ms, +20 ms, where negative means the second
request is sent first). Repeat each offset several times and record the
success rate of the invariant break.

| Offset pattern in results | Interpretation |
|---|---|
| Success only near offset 0 | Narrow, symmetric window; invest in single-packet synchronization |
| Success across a broad positive range | The first request opens a long-lived state (substate or async commit); the second request merely has to arrive while it lasts |
| Success only when a specific request leads | Ordering matters: one operation creates the condition the other exploits (classic multi-endpoint shape) |
| Success rate climbs with server load | Queueing stretches processing overlap; note the load dependence honestly in the report |

### Step 3 - Contention signatures

Send bursts of increasing size (2, 5, 10, 20) and plot two series: burst
response times and verified end state.

| Observed signature | Meaning |
|---|---|
| Response times grow roughly linearly with burst size, end state always correct | Requests are being serialized on a lock; the per-request increment approximates the serialized section's cost - the window is closed by locking, and you have measured the lock |
| Response times stay flat, end state breaks | No serialization on the raced path; the window is open and roughly the size of the handler's check-to-act span |
| Response times flat, end state correct | Requests may be deduplicated, cached, or rejected on a pre-check outside the raced path; investigate before concluding |
| Deadlocks or lock-timeout errors appear | Real row-level contention exists; the application locks, but possibly on the wrong granularity (per-user lock, account-level invariant) - race sibling objects under the same invariant |

### Step 4 - Success-rate bookkeeping

Record every burst in a table like this; it becomes the evidence backbone
of the finding and the fix-verification baseline.

| Burst # | Technique | Size | Offset | Successes | Verified end state | Notes |
|---|---|---|---|---|---|---|
| 1 | Parallel HTTP/1.1 | 10 | n/a | 0 | Correct | Baseline spread too wide |
| 2 | Last-byte sync | 10 | 0 | 3 | Limit exceeded by 2 | Window reachable |
| 3 | Single-packet HTTP/2 | 10 | 0 | 8 | Limit exceeded by 7 | Reproducible |
| 4 | Single-packet HTTP/2 | 10 | 0 | 9 | Limit exceeded by 8 | Confirmation run |

A finding is solid when the success rate is meaningfully above zero across
repeated bursts and the end state - not the responses - proves the break.

## Database isolation levels and application races

The existing "Database behavior" table covers the essentials. This section
goes deeper, because the single most common analytical error in race work
is blaming - or crediting - the isolation level for behaviour it does not
control.

### The key distinction: inside one transaction vs across transactions

Isolation levels govern how *concurrent transactions* see each other's
uncommitted and committed work. Most web races do not happen inside one
transaction at all: the handler runs the check in one short transaction
(or in autocommit, one statement), releases it, does other work, and runs
the act in a second transaction. Between those transactions there is no
isolation level to appeal to - the gap is fully exposed at every level,
including SERIALIZABLE. Isolation only starts to matter when the developer
*wraps* check and act in a single transaction, and even then the level
decides whether the wrap actually closes the window.

| Level | What it guarantees | Anomalies still possible | Effect on a wrapped check-then-act |
|---|---|---|---|
| READ UNCOMMITTED | Almost nothing; dirty reads allowed | Dirty read, non-repeatable read, phantom, lost update | Window wide open; the check may even read another request's half-finished act |
| READ COMMITTED | Each statement sees data committed as of that statement | Non-repeatable read, phantom, write skew, lost update (without locking reads) | Still racy: the check statement and the act statement can each see different committed states, and two transactions can both pass the check |
| REPEATABLE READ (snapshot isolation in most engines) | All statements in the transaction see one snapshot | Write skew in engines without predicate locking; phantoms handled differently per engine | Check reads a stable snapshot, but two transactions can still both pass and both write - producing write skew unless the writes touch the same row and the engine aborts one |
| SERIALIZABLE | Outcomes equivalent to some serial order; conflicting transactions abort | Serialization failures (the application must retry) | Window genuinely closed *if* the application handles aborts correctly; an unhandled abort that falls through to a success path reopens it |

Engine defaults worth knowing when you assess a target's likely posture
(verify per deployment; frameworks and connection settings override these):

| Engine | Common default isolation | Notes for race work |
|---|---|---|
| PostgreSQL | READ COMMITTED | REPEATABLE READ is snapshot isolation with first-updater-wins on row conflicts; SERIALIZABLE uses predicate locks (SSI) and aborts |
| MySQL / InnoDB | REPEATABLE READ | Adds gap/next-key locking on indexed reads, which closes some phantom-shaped races that other engines leave open |
| SQL Server | READ COMMITTED (locking-based) | Readers block writers by default unless snapshot options are enabled; bursts may manifest as blocking and timeouts rather than corruption |
| Oracle | READ COMMITTED | SERIALIZABLE is snapshot-based; write skew is possible there |
| SQLite | SERIALIZABLE by construction (single writer) | Whole-database write lock serializes writers; races convert into `SQLITE_BUSY` errors under contention - bursts often fail noisily rather than corrupt |

### Write skew: the race that survives snapshot isolation

Write skew is the pattern to test when a target uses transactions and
still misbehaves. Two transactions each read an aggregate condition that
spans multiple rows, then each updates a *different* row. Neither write
conflicts, so snapshot isolation lets both commit - and the aggregate
invariant breaks.

| Element | Worked shape |
|---|---|
| Invariant | At least one doctor must remain on call |
| Transaction A | Reads: two doctors on call. Acts: takes doctor 1 off call |
| Transaction B | Reads (same snapshot): two doctors on call. Acts: takes doctor 2 off call |
| Result | Zero doctors on call; no row was written twice, no lock was violated |
| Web analogue | Two team admins each demote/remove a different "last admin"; two withdrawals approved against one shared pool via different sub-accounts |

Test implication: when per-object races fail against a transactional
target, pivot to sibling objects under one aggregate invariant.

### Locking reads and their observable signatures

| Mechanism | Behaviour | What you observe when testing |
|---|---|---|
| `SELECT ... FOR UPDATE` | Row locks held to commit; concurrent lockers wait | Burst latency grows linearly; end state correct; occasional lock-wait timeouts |
| `SELECT ... FOR SHARE` | Shared locks; blocks writers, not readers | Check-heavy bursts proceed; commit steps queue |
| Optimistic version column | Update includes the expected version; loser affects 0 rows | Losers receive conflict errors; if the app ignores the affected-row count, the race silently "succeeds" without effect - or worse, the app retries internally and re-reads |
| Advisory locks (e.g. PostgreSQL `pg_advisory_xact_lock`) | Application-chosen lock keys | Correct only if every code path takes the same key; a second endpoint that skips the lock reopens the window - test all endpoints, not one |
| Atomic conditional update | `UPDATE ... SET balance = balance - :amt WHERE id = :id AND balance >= :amt` | No window exists to find; verify by the affected-row discipline in responses |

### Replica and cache reads: races without concurrency bugs

| Architecture | Race shape |
|---|---|
| Check reads replica, act writes primary | Replication lag (milliseconds normally, seconds under load) is the window; even perfectly sequential attacker requests can double-spend if sent inside the lag - test with rapid *sequential* pairs, not just bursts |
| Check reads cache, act writes database (or reverse) | Two stores updated in some order, non-atomically; the stale store serves the check until refreshed |
| Counter in cache incremented atomically, limit checked in database | The two halves of the invariant live in different systems; whichever is checked can be desynchronized from whichever is enforced |
| CDN / edge cached authorization or quota responses | A cached "allowed" response replays past the origin's state change |

## Filesystem race patterns in depth

Filesystem races are the original TOCTOU territory (the class was named
for local file checks), and web applications reproduce every classic shape
in upload, processing and serving pipelines.

### The atomicity facts that decide these races

| Operation | Atomic? | Consequence |
|---|---|---|
| Check existence (`stat`/`access`), then open/create | No - two separate operations | The classic gap: the path can be swapped between check and use (CWE-367 in its original form) |
| `open` with `O_CREAT | O_EXCL` | Yes - create-or-fail is one operation | The correct primitive; if the application uses it, this window is closed |
| `rename` within one filesystem | Yes | Safe publication pattern: write to a private temp name, rename into place |
| Following a symlink | Resolution happens at use time | Validating the path string validates nothing about the final target |
| Write to a predictable shared temp path | No | Another process (or an uploaded file, or a second request) can pre-create or replace the content |

### Web-shaped filesystem patterns

| Pattern | Pipeline shape | Test approach | Proof |
|---|---|---|---|
| Upload-then-scan | File lands in a served directory; AV/content scan runs after | Request the file's URL repeatedly during and immediately after upload | File served before (or despite) a malicious verdict |
| Extract-then-validate | Archive unpacked to disk; entries checked afterwards | Craft an archive whose early entries are benign and later entries traverse or overwrite | Traversed/overwritten file exists, or is served, before validation rejects the archive |
| Temp-file prediction | Processor writes intermediate output to a guessable name in a shared directory | Pre-plant or race-replace content at the predicted path via a second upload or request | Processor consumes attacker content, or output leaks another user's intermediate data |
| Symlink swap | Upload or extraction lets the attacker place a symlink inside a tree the application later reads/writes through | Place link, then trigger the processing step that follows it | Application reads or overwrites the link target (within scope-safe targets only) |
| Image/document conversion | Converter reads the upload more than once (probe, then convert) | Replace the file between probe and convert via a second path (shared storage, re-upload same name) | Output derived from the second file while metadata/checks came from the first |
| Log and session files | State kept in files under predictable names | Parallel requests against features that read-modify-write those files | Lost updates: counters or session fields revert or merge incorrectly |
| Download counter via file | "Serve file, then append to a count file" | Burst downloads of a limited file | Downloads exceed the limit recorded in the count |

### Timing notes specific to file pipelines

- File windows are usually *wide*: scanning, conversion and extraction take
  tens of milliseconds to seconds, so naive parallelism often suffices;
  reserve single-packet work for the in-handler races.
- The racing request is frequently a plain GET of the predicted URL. Poll
  at a modest rate inside the load budget rather than bursting blindly.
- Shared storage (NFS, object-storage mounts) adds its own consistency
  lag; a file may be visible on one node before another - the distributed
  cousin of the replica-read race.

## Classic case patterns: worked walkthroughs

The four patterns below account for the large majority of real-world web
race findings. Each is written as a complete walkthrough: the model, the
preparation, the burst, the verification, and the result shapes to expect.
Adapt the numbers to the engagement's agreed limits.

### Pattern 1 - Coupon and voucher redemption (limit-overrun)

| Model element | Value |
|---|---|
| Check | Coupon row: status unused, and no redemption row for this user |
| Window | Coupon lookup, eligibility queries, balance update, redemption insert - typically separate statements |
| Act | Account credited; coupon marked used |
| Invariant | One coupon credits one account exactly once |
| Likely serialization | Often none; sometimes a unique constraint on the redemption table (the control to probe for) |

Walkthrough:

1. Baseline: redeem the coupon once on a sacrificial test account; confirm
   the credit and that a second, sequential redemption is refused. Record
   the refusal's status and message.
2. Prepare a fresh coupon and a fresh test account. Capture the exact
   redemption request from the browser flow (coupon code, CSRF token,
   session).
3. Fire a single-packet burst of 20 identical redemption requests.
4. Verify through the account page and the redemption history - not the
   burst responses.

| Observed result | Reading |
|---|---|
| 20 success responses, 20 credits, 20 redemption rows | No serialization anywhere; full limit-overrun |
| 20 success responses, 1 credit, 1 redemption row | Responses are unreliable (handler credits conditionally but reports success); end state is safe - report the misleading response as a minor issue only |
| 1 success, 19 constraint errors, 1 credit | Unique constraint works; check whether the credit step runs *before* the constrained insert anywhere - if a credit ever appears without a matching row, the order is wrong and a partial race remains |
| 2-5 credits | Partial serialization (for example per-connection processing or a cache pre-check); still a finding, quantified exactly |

### Pattern 2 - Balance spend and payment double-spend (limit-overrun / inverse)

| Model element | Value |
|---|---|
| Check | Balance >= purchase amount, read at request start |
| Window | Balance read, order creation, payment-provider call, balance deduction |
| Act | Deduction committed; goods or service delivered |
| Invariant | Total spent never exceeds balance; balance never goes negative unless overdraft is a feature |
| Window wideners | The external payment call between check and act is the classic widener - it can stretch the window to hundreds of milliseconds |

Walkthrough:

1. Fund a test wallet with exactly one purchase's worth of credit (balance
   = price of item X).
2. Baseline: buy X once; confirm balance reaches zero and a second
   sequential purchase is refused for insufficient funds.
3. Refund the account to balance = price. Fire a parallel burst of 10 purchase requests for X. Naive
   parallelism often suffices here because of the payment-call widener;
   escalate to last-byte or single-packet only if needed.
4. Also test the inverse shape: one withdrawal request and one purchase
   request fired together against the same balance - opposing operations
   that each validate against the pre-state.
5. Verify: final balance, order list, and the payment provider's record if
   the engagement provides access.

| Observed result | Reading |
|---|---|
| Balance negative, multiple orders fulfilled | Confirmed double-spend; quantify total value extracted vs balance |
| Multiple orders, one deduction | Fulfilment raced ahead of deduction; check whether a later reconciliation claws it back - test before any cleanup job runs and note the timing |
| One order, multiple deductions | The inverse failure: deduction not idempotent; a funds-integrity finding in its own right |
| All refused except one | Deduction is atomic (conditional update or lock); record as tested-and-closed |

### Pattern 3 - OTP and MFA attempt counters (limit-overrun on a security control)

| Model element | Value |
|---|---|
| Check | Attempts so far < maximum (commonly 3-10) |
| Window | Counter read, code comparison, counter increment - frequently split, and the increment sometimes happens in a separate request path or asynchronously |
| Act | Code accepted, or attempt consumed |
| Invariant | An attacker gets at most the maximum number of guesses per code |
| Special care | You are testing the *counter*, not brute-forcing a real code: use wrong codes throughout, on your own test account, inside the agreed attempt budget |

Walkthrough:

1. Trigger a fresh OTP for the test account. Sequentially submit wrong
   codes up to the stated limit and confirm lockout, recording the exact
   attempt at which refusal begins - this is the true sequential limit.
2. Reset (new code). Fire a burst of 20-30 wrong-code submissions,
   synchronized as tightly as the tooling allows.
3. Count how many submissions were *processed as attempts* (distinct from
   transport errors): responses that say "incorrect code" are processed
   attempts; responses that say "too many attempts" are refusals.
4. If processed attempts exceed the sequential limit, the counter is racy.
   State the finding as "limit N, achieved M guesses in one burst" - do not
   proceed to guess real codes; the counter bypass is the finding.
5. Variants to probe: counter keyed per session (parallel sessions multiply
   guesses without any race), counter incremented only on failure paths
   that a timing or error variant can skip, and counter reset by requesting
   a new code while the old code remains valid.

| Observed result | Reading |
|---|---|
| Processed attempts > sequential limit under burst | Counter check-then-increment is non-atomic; confirmed |
| Processed attempts == limit, extras refused | Counter is atomic (for example a single atomic increment-then-compare); closed |
| Each new session gets a fresh limit, sequentially | Not a race but a counter-scoping flaw; report as its own finding |
| Lockout applies to the account, not the code | Note the denial-of-service angle: an attacker can lock the victim out deliberately |

### Pattern 4 - Inventory and seat reservation (multi-endpoint state machine)

| Model element | Value |
|---|---|
| Check | Stock/seat availability, evaluated at browse, reserve and checkout steps - often authoritatively at only one of them |
| Window | The whole reserve-to-pay interval; plus an intra-request window at the final commit |
| Act | Stock decremented (or not) at commit; order confirmed |
| Invariant | Confirmed orders for an item never exceed stock |
| Shapes to test | Same-account parallel commits; many-account contention (if in scope); reserve-hoarding plus parallel commit |

Walkthrough:

1. Choose or create a test item with stock = 1 (or the smallest stock the
   engagement allows you to manipulate).
2. Walk the flow sequentially: reserve, pay, confirm. Note at which step
   the stock display changes and at which step a second account is first
   told "unavailable".
3. Reset. Prepare two sessions (two test accounts if in scope, else two
   carts in one account) all the way to the final commit step.
4. Fire both commits with single-packet synchronization. Then repeat with
   a burst of commits from sessions prepared identically.
5. Verify from the item's stock read path and the order list.

| Observed result | Reading |
|---|---|
| 2 confirmed orders against stock 1 | Commit step does not re-check or lock; oversell confirmed |
| Both orders created, one auto-cancelled minutes later | A reconciliation job masks the race; still a finding - the invariant broke and refunds/notifications may already have fired |
| Second commit refused with a stock error | Commit performs an atomic conditional decrement; closed at this step - pivot to the reserve step (parallel reserves may still oversubscribe holds) |
| Reserves succeed beyond stock, commits serialize correctly | Oversubscription moved upstream: availability shown to users is wrong under contention; lower severity, real finding |

General lessons the four patterns share:

- The commit step is where value moves; preparation steps are where
  sessions are staged. Confusing the two is the most common testing error.
- Every pattern has a *sequential refusal* that defines the invariant.
  Capture it first; without it, the burst result has no baseline.
- The verified end state is always read from a different path than the one
  raced. The racing endpoint's own responses are the least trustworthy
  evidence in the whole test.

## Detection via timing analysis

Races announce themselves in timing before they announce themselves in
state. These methods serve both sides of the table: the tester hunting a
window, and the defender (or the report reader) looking for evidence that
one exists.

### Tester-side signals

| Signal | How to elicit it | What it indicates |
|---|---|---|
| Latency inflation under small parallel load | Compare median response time at concurrency 1, 2, 5, 10 | Inflation roughly proportional to concurrency indicates serialization on a lock or a single-threaded section; flat latency indicates true parallelism - and therefore exposure |
| Two-cluster response times in one burst | Histogram the burst's response times | The fast cluster usually took a reject or no-op path; the slow cluster executed the full commit. The cluster ratio estimates how many requests entered the window |
| Server timestamps tighter than client send spread | Compare any server-generated timestamps in responses/logs with your send times | If server-side processing start times cluster within a millisecond while your sends spread over 50 ms, something server-side queued and released them together - a natural synchronization point worth targeting |
| Error-type transitions | Watch how failure modes change as burst size grows: clean refusals, then conflict errors, then lock timeouts, then 5xx | The transition points map the defence layers in order: application check, constraint, lock, saturation. Each layer is a separate thing to test around |
| Deterministic first-winner behaviour | Repeat identical bursts and note *which* request (by index) succeeds | If the same positional request always wins, processing is ordered (per-connection or FIFO queue) rather than concurrent - redirect effort to cross-connection or cross-session shapes |

### Statistical discipline

A race with a per-burst success probability of, say, 20 percent is real
but easy to miss or to over-claim. Treat detection as a sampling problem:

| Practice | Reason |
|---|---|
| Run at least 10 bursts before declaring a window closed | At a true 20 percent success rate, 10 bursts still miss roughly 1 time in 9; fewer bursts miss far more often |
| Report successes as "k of n bursts, end state verified each time" | Converts an anecdote into a rate the client can use to verify the fix |
| Keep burst parameters identical across repetitions | Changing size or technique between runs makes rates incomparable |
| Separate "no race found" from "no race exists" in wording | Your result is bounded by your synchronization quality and sample size; say so |
| Re-run the identical harness after a fix | A fix claim is only meaningful against the same success-rate measurement that produced the finding |

### Defender-side detection (for the report's monitoring section)

| Telemetry | Alert shape |
|---|---|
| State-transition logs with object IDs and timestamps | Two "unused -> redeemed" transitions for one object, ever; or any two transitions inside one millisecond from different requests |
| Invariant monitors | Periodic or continuous checks: negative balances, redemptions > 1 per coupon, confirmed orders > stock. These catch races regardless of technique |
| Request-arrival clustering | Many near-identical state-changing requests from one account inside a few milliseconds - the single-packet signature is *tighter* clustering than human or ordinary client behaviour produces |
| Constraint-violation rates | A spike in unique-constraint or serialization-failure errors means someone is colliding with the control - either an attack or a bug |
| Counter-integrity checks | Attempt counters that exceed their configured maximum in stored state prove a counter race after the fact |

## Defences in depth, per pattern

The short Defence notes section states the principles. This section maps
each pattern in this skill to its primary defence, the implementation
shape that actually works, and the verification test that proves it. The
unifying rule: the invariant must be enforced at the lowest layer that
sees all writers - usually the database - because any check that lives
only in application code can be raced by definition.

### Idempotency keys

For operations that clients may legitimately retry (payments, order
submission, webhook handling), the fix is not locking - it is making
repetition harmless.

| Design point | Correct shape | Failure mode if skipped |
|---|---|---|
| Key generation | Client generates a unique key per *logical* operation (UUID); retries reuse it | A new key per retry defeats the mechanism entirely |
| Storage | Unique constraint on (key, endpoint/account scope) in the same store as the effect | A key stored in a separate cache can be lost or raced independently |
| First request handling | Process once, store the response alongside the key | - |
| Replay handling | Return the stored response; do not re-execute | Re-executing "but returning success" still applies side effects twice |
| In-flight duplicate | Second arrival while the first is processing must wait, or receive a defined "in progress" response | Two concurrent first-arrivals both see "no key yet" and both execute - the idempotency store itself needs the unique constraint, not a check |
| Expiry | Keys retained at least as long as the maximum retry horizon of clients | Early expiry reopens the duplicate window for slow retries |

### Locking strategies

| Strategy | Mechanism | Best for | Costs and caveats |
|---|---|---|---|
| Atomic conditional statement | One `UPDATE ... WHERE <condition>`; verify affected-row count = 1 | Counters, balances, stock, status transitions | The strongest default; requires the condition to be expressible in the statement |
| Unique constraint | Database rejects the second insert | One-time semantics: redemptions, votes, claims | The application must treat the constraint error as a clean refusal, and must order side effects *after* the constrained insert or roll them back |
| Pessimistic row lock | `SELECT ... FOR UPDATE` inside a transaction spanning check and act | Complex multi-row logic that cannot be one statement | Lock ordering must be consistent across code paths or deadlocks follow; lock scope is per-row, so aggregate invariants need a parent row to lock |
| Optimistic locking | Version column; update conditioned on the read version; conflict = retry or refuse | Read-heavy, low-contention objects | Under genuine contention, retries can livelock; the affected-row count must be checked - ignoring it silently drops writes |
| Application/advisory lock | Named lock keyed by the invariant's scope, taken in a transaction | Invariants spanning tables or stores | Every code path must take the same lock; one endpoint that forgets reopens the window. Distributed (Redis-style) locks additionally need fencing or expiry care - a lock that expires mid-operation is a window with extra steps |
| Queue serialization | Route all operations on one object through a single-consumer queue or actor | High-contention single objects (one hot item, one wallet) | Adds latency and infrastructure; ordering guarantees must include the read paths users see |

### Per-pattern defence map

| Pattern (from this skill) | Primary defence | Supporting defences | Verification test |
|---|---|---|---|
| Coupon redemption | Unique constraint on (coupon, user) redemption row, inserted before crediting | Atomic status transition `unused -> redeemed` with affected-row check | Original single-packet burst now yields exactly 1 credit; losers get clean refusals |
| Balance spend | Atomic conditional deduction (`balance >= amount` in the UPDATE) | Idempotency key on the purchase endpoint; ledger written in the same transaction | Burst of 10 against balance-for-1 yields 1 order, balance exactly 0, never negative |
| OTP attempts | Atomic increment-and-compare in one operation (single statement or atomic counter), keyed to the code, not the session | Lockout state transitions conditional on current state; new code invalidates old code atomically | Burst of 30 wrong codes yields exactly the configured maximum processed attempts |
| Inventory / seats | Atomic conditional decrement at commit; reservations carry expiry and are counted by the same atomic path | Unique constraint on (event, seat) for seat maps | Two prepared commits against stock 1 yield exactly 1 confirmed order across repeated runs |
| One-time tokens | Conditional consume: `UPDATE token SET used = true WHERE id = ? AND used = false`, proceed only on 1 affected row | Short expiry; single active token per purpose per account | Parallel token replays: exactly one succeeds |
| Vote / like | Unique constraint on (user, object) | Atomic counter maintained in the same transaction as the vote row | Parallel duplicate votes: one row, counter = 1 |
| File upload pipeline | Serve only from a post-scan location; atomic create-exclusive temp names; rename into place after validation | No symlink following on user-influenced paths; extraction into a private directory with entry validation before any file is reachable | File URL never resolves before scan verdict; traversal archive produces no reachable file |
| Multi-endpoint state machines | Every transition conditioned on the expected prior state, verified by affected-row count | One transaction per transition; invariants re-checked at the commit step, not only at preparation | Interleaved opposing operations: end state is always one of the legal sequential outcomes |

### Anti-patterns that look like fixes

| Proposed fix | Why it fails |
|---|---|
| "Add a check before the existing check" | Two checks race exactly as well as one; only atomicity helps |
| Sleep/delay before the act | Widens the window; occasionally proposed, always backwards |
| Client-side button disabling or request throttling | The attacker does not use the client |
| Rate limiting alone | Slows exploitation but a synchronized burst of 10 inside the rate limit still breaks the invariant |
| Locking in application memory (per-process mutex) | Multiple application instances each hold their own mutex; the race survives horizontally scaled deployments |
| Checking the affected-row count nowhere | Conditional updates whose result is ignored are indistinguishable from no control |

## Worked walkthrough

> [!IMPORTANT]
> One invariant, one lab, one burst. The walkthrough proves a
> limit-overrun against a tester-owned local application, then proves
> the fix with the identical burst. Nothing here touches a third-party
> system, real value, or a production account.

### Lab setup

The lab is a single-use coupon: one account, one coupon, redeemable
once. The vulnerable handler checks `redeemed = 0`, sleeps briefly to
widen the window the way real handlers widen it with ORM round-trips
and template rendering, then writes. The fixed handler makes the
check-and-act a single conditional update and checks the row count.

```python
# lab_race.py -- tester-owned lab, stdlib only (sqlite3 + http.server)
import sqlite3, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DB = "lab_race.db"
lock = threading.Lock()

def db():
    conn = sqlite3.connect(DB, timeout=10)
    conn.execute("CREATE TABLE IF NOT EXISTS coupon "
                 "(id INTEGER PRIMARY KEY, redeemed INTEGER)")
    return conn

def reset():
    with lock, db() as c:
        c.execute("INSERT OR REPLACE INTO coupon VALUES (1, 0)")

def redeem_vulnerable() -> bool:
    with db() as c:
        row = c.execute("SELECT redeemed FROM coupon WHERE id=1").fetchone()
        if row[0]:
            return False
        time.sleep(0.05)          # the check-then-act window
        c.execute("UPDATE coupon SET redeemed=1 WHERE id=1")
        return True

def redeem_fixed() -> bool:
    with db() as c:
        cur = c.execute(
            "UPDATE coupon SET redeemed=1 WHERE id=1 AND redeemed=0")
        return cur.rowcount == 1  # atomic: exactly one winner

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == "/reset":
            reset(); body = b"reset"
        elif self.path == "/redeem-vuln":
            body = b"OK" if redeem_vulnerable() else b"USED"
        elif self.path == "/redeem-fixed":
            body = b"OK" if redeem_fixed() else b"USED"
        else:
            self.send_response(404); self.end_headers(); return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    reset()
    ThreadingHTTPServer(("127.0.0.1", 8766), H).serve_forever()
```

### Baseline: sequential behaviour first

```bash
python3 lab_race.py &
curl -s -X POST http://127.0.0.1:8766/reset; echo
curl -s -X POST http://127.0.0.1:8766/redeem-vuln; echo   # OK
curl -s -X POST http://127.0.0.1:8766/redeem-vuln; echo   # USED
```

The sequential baseline matters: the second request is refused, so
any later multi-success burst is a concurrency defect, not a missing
check. Record this pair before bursting; a report without it cannot
distinguish "no limit" from "limit raced".

### The burst

Release N requests from a barrier so they start together; count
successes exactly. Start small (5), then 20, staying inside the load
budget agreed for the lab.

```python
# burst.py -- stdlib only; usage: burst.py <path> <n>
import sys, threading, urllib.request

path, n = sys.argv[1], int(sys.argv[2])
barrier = threading.Barrier(n)
results = []

def hit():
    barrier.wait()                      # synchronised release
    req = urllib.request.Request(
        f"http://127.0.0.1:8766{path}", method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        results.append(r.read().decode())

threads = [threading.Thread(target=hit) for _ in range(n)]
for t in threads: t.start()
for t in threads: t.join()
print(f"{path} n={n} OK={results.count('OK')} USED={results.count('USED')}")
```

```bash
curl -s -X POST http://127.0.0.1:8766/reset >/dev/null
python3 burst.py /redeem-vuln 20
# Expected on the vulnerable handler: OK > 1 (limit is 1).
# Repeat the reset+burst at least twice; record every run, not the best.
```

### Verify end state through a separate read path

Do not trust the burst responses alone. Read the database directly —
the independent path the methodology requires — and confirm the
invariant violation in stored state, not just in status codes:

```bash
python3 - <<'PY'
import sqlite3
print(sqlite3.connect("lab_race.db").execute(
    "SELECT id, redeemed FROM coupon").fetchall())
PY
```

In a real engagement the equivalent read path is a fresh session, an
admin view, or an API read that does not pass through the raced
handler. Quantify exactly: limit 1, achieved N successes, N-1 excess
redemptions, each with its response recorded.

### Prove the fix with the identical burst

```bash
curl -s -X POST http://127.0.0.1:8766/reset >/dev/null
python3 burst.py /redeem-fixed 20
# Expected: OK=1 USED=19, every run.
curl -s -X POST http://127.0.0.1:8766/reset >/dev/null
python3 burst.py /redeem-fixed 20
kill %1
```

The fix is the conditional update plus the row-count check: the
database evaluates `redeemed=0` and writes in one statement, so
exactly one concurrent caller can observe `rowcount == 1`. The same
pattern generalises — unique constraint for one-per-account records,
`UPDATE ... WHERE balance >= amount` for debits, serializable
transaction where several rows must move together. A mutex in one
process, a rate limit, or a faster check would each leave the race
alive under horizontal scaling or a synchronised burst.

### What to write in the report

| Field | Walkthrough value |
|---|---|
| Invariant | Coupon 1 redeemable at most once |
| Sequential baseline | First `OK`, second `USED` |
| Burst | 20 barrier-released POSTs, repeated twice |
| Result | `OK` count per run, stated exactly |
| End state | Stored row read via separate path |
| Fix proven | Conditional update + row count; identical burst yields `OK=1` |
| Cleanup | Lab process stopped, database file deleted, no external calls made |

Primary technique references: PortSwigger Research, *Smashing the
state machine: the true potential of web race conditions* (2023),
https://portswigger.net/research/smashing-the-state-machine and
*The single-packet attack: making remote race-conditions 'local'*
(2023),
https://portswigger.net/research/the-single-packet-attack-making-remote-race-conditions-local
— for widening real network windows beyond this lab's barrier release.

## Sources & references

- James Kettle, PortSwigger Research, *Smashing the state machine:
  the true potential of web race conditions* (2023) — sub-states,
  race windows, single-packet attack, methodology and case studies.
  https://portswigger.net/research/smashing-the-state-machine
- James Kettle, PortSwigger Research, *The single-packet attack:
  making remote race-conditions 'local'* (2023) — HTTP/2 last-byte
  synchronisation and protocol applicability.
  https://portswigger.net/research/the-single-packet-attack-making-remote-race-conditions-local
- PortSwigger Web Security Academy, *Race conditions* — lab-based
  limit-overrun and multi-endpoint race practice.
  https://portswigger.net/web-security/race-conditions
- MITRE CWE-362, *Concurrent Execution using Shared Resource with
  Improper Synchronization ('Race Condition')*.
  https://cwe.mitre.org/data/definitions/362.html
- MITRE CWE-367, *Time-of-check Time-of-use (TOCTOU) Race
  Condition*. https://cwe.mitre.org/data/definitions/367.html
- PostgreSQL Documentation, *Transaction Isolation* — read committed,
  repeatable read, serializable semantics behind database races.
  https://www.postgresql.org/docs/current/transaction-iso.html
- SQLite Documentation, *Atomic Commit In SQLite* and locking model
  — the conditional-update behaviour the walkthrough relies on.
  https://www.sqlite.org/atomiccommit.html
- IETF RFC 9110, *HTTP Semantics* — method safety/idempotency
  properties relevant to replaying raced requests.
  https://www.rfc-editor.org/rfc/rfc9110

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

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-race-condition - single-packet and threaded race engine.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_race_condition.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py race-condition --help
```

Sinopsis: `usage: offensive_race_condition [-h] [--method METHOD] [--data DATA] [--header [HEADER ...]] [--n N] [--mode {packet,thread}] [--timeout TIMEOUT] [--evidence EVIDENCE] url`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py race-condition 'https://target.tld/item?id=1'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py race-condition --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--method METHOD` | — |
| `--data DATA` | — |
| `--n N` | — |
| `--mode {packet,thread}` | — |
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
