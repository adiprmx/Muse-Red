---
name: offensive-business-logic
description: Test applications for business logic abuse including workflow bypass, pricing manipulation, and multi-step chain flaws during authorized assessments where scanners cannot model intended business rules.
---

# Business Logic Abuse
Find flaws in what an application is supposed to allow, by testing whether its own rules can be skipped, reordered, repeated, or repriced.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites: ability to walk a target flow end to end as a normal
user in every available role, read and replay HTTP requests with a
proxy, recompute a price or balance independently, and read the
application's own rule statements (UI copy, help pages, terms, API
responses) critically. No injection or exploitation tooling skill is
assumed; the core skill is modelling — turning "the business intends
X" into a claim precise enough to violate on purpose.

Core concepts:

| Concept | Working definition | Why it decides outcomes |
|---|---|---|
| Business rule | A statement the business believes is always true (a price, a limit, a required order of steps) | The unit of testing; a finding is a violated rule, quoted verbatim |
| Invariant | A rule restated as a checkable property of persisted state (for example: total refunded never exceeds total paid) | Invariants are what you verify after each test and what developers can encode as tests |
| State machine | The set of states an object may be in and the transitions allowed between them | Most workflow flaws are transitions the machine never intended |
| Trust boundary | A point where a value moves from client influence to server reliance | Every un-recomputed crossing is a hypothesis |
| Side effect | Anything a transition changes besides the object's state (balance, inventory, email, webhook, entitlement) | Repeated or skipped steps are visible in side effects first |
| Idempotency | Performing an action twice has the same effect as performing it once | Its absence is the root of most repeat-step findings |
| Design risk vs confirmed flaw | A risk the business may have accepted (per-account limits) versus a persisted rule violation | Reports that mix the two lose credibility for both |

Standards anchors used throughout: OWASP's Web Security Testing
Guide covers this class as WSTG-BUSL testing; MITRE groups the
underlying weaknesses under CWE-840 (Business Logic Errors) — a
grouping category that MITRE itself marks as prohibited for mapping
individual vulnerabilities, so findings should cite the member
weakness that fits (for example CWE-841 for workflow enforcement,
CWE-837 for single-unique-action enforcement, CWE-602 for
client-side enforcement of server-side security, CWE-770 for
missing limits). OWASP's Top 10 line places the design-level root
under Insecure Design. PortSwigger's Web Security Academy treatment
is the most widely used practitioner taxonomy and is corroborated
against the OWASP and CWE sources above wherever this file relies
on it.

Contradiction resolved — how many WSTG business-logic tests exist:
the stable WSTG v4.2 release lists nine (WSTG-BUSL-01 through -09);
the current maintained edition extends the set to eleven. Neither
number is "wrong"; cite the edition your engagement methodology
uses, and test the substance either way. The substance is stable:
data validation, request forging, integrity checks, timing, process
timing and sequencing, non-repudiation-adjacent checks, defence of
improper flow, uploads as logic, and payment and coupon functions
in the extended set.


Business logic flaws are defects in the intended behaviour
of an application rather than in its code syntax. The code
does exactly what it was told to do - the instructions
themselves are wrong, incomplete, or enforced in the wrong
place. A checkout that trusts a client-supplied price, an
approval flow that can be reached without submitting, a
coupon that can be applied twice, or a limit enforced only
in the browser are all logic flaws, and none of them will
be found by a scanner looking for injection patterns.

These flaws matter because they map directly to money,
entitlement, and trust: free or discounted goods, unearned
refunds, bypassed approvals, exceeded quotas, forged
states in a workflow, and accounts upgraded without the
required conditions. They also survive ordinary patching,
because there is no signature to update - the fix is a
design decision about where a rule lives and what the
server must recompute for itself.

Testing business logic is therefore a modelling exercise
first and a request exercise second. The tester must learn
the intended rules - prices, states, roles, limits, order
of steps, expiry, ownership - well enough to state each
rule as a testable claim, then try to violate that claim
with the application's own legitimate features, in
legitimate formats, at proof-of-concept scale. Almost
every request in a logic test is well-formed; it is the
sequence, timing, repetition, or value combination that
is abusive.

Core principles:

- The server must own every rule. Any price, discount,
  state, role, or limit decided or merely echoed by the
  client is a hypothesis to test, not a fact to trust.
- Every workflow is a state machine. Draw it. Flaws live
  in missing transitions guards: steps skipped, repeated,
  reordered, resumed after expiry, or entered directly.
- Every value has a boundary. Zero, negative, fractional,
  huge, rounded, and currency-swapped values test whether
  validation models the business or just the data type.
- Abuse is usually a chain. A small flaw (reusable coupon)
  becomes material when chained with another (refund to
  original payment method, account resale, quota reset).

> **The principle:** All work in this skill is proof-of-concept level for authorized assessments: demonstrate the rule violation with test accounts and minimal amounts, then stop. Do not complete real purchases for value, drain inventory, move real money, or affect other users' orders or balances.

## When to use

Use this skill when:

- The application sells, books, approves, refunds,
  rewards, or allocates anything of value.
- A workflow has multiple steps, roles, or approvals,
  especially onboarding, checkout, claims, and payouts.
- Prices, discounts, quotas, or entitlements are computed
  across client, API, and server components.
- Previous testing covered injection and access control
  and the engagement now targets logic and abuse cases.
- Fraud, chargebacks, promo abuse, or manual workarounds
  suggest users already exploit a rule gap.
- A new feature changes a flow (express checkout, one-click
  refund, self-service upgrade) and needs abuse review.
- The client asks for abuse-case or misuse-case testing
  alongside functional testing.

Do not use this skill when:

- There is no access to legitimate test accounts or the
  flow cannot be exercised end to end.
- The only way to prove a flaw is to complete a real,
  irreversible transaction with real funds or goods.
  Escalate for a sandbox or test-mode path instead.
- The target flow belongs to a third party (for example
  an embedded payment provider) outside the scope.
- The issue is a plain access-control failure on an
  object or function; that is authorization testing,
  though logic findings often chain with it.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record all of the following in the working notes. No record means no active testing.

| Item | What to record |
|---|---|
| Target | Hostnames, apps, APIs, and exact flows in scope (checkout, refund, approval, etc.) |
| Permission | Who authorized testing, in what document, on what date |
| Test accounts | Accounts per role, owned by the tester or supplied by the client |
| Money rules | Test payment methods, max test amounts, whether orders must be cancelled after |
| Prohibited actions | Flows never to complete, data never to touch, users never to affect |
| Rate / volume limits | Max attempts for repetition and race-adjacent logic tests |
| Cleanup duties | Orders to void, coupons to retire, balances to restore, records to flag |
| Escalation | Contact if a test affects production data or other users |

Additional gate rules:

- Use only tester or client-supplied accounts, payment
  instruments in test mode, and the smallest amounts
  that prove the rule violation.
- Never test against another real user's order, booking,
  balance, or application. If a flaw appears to require
  it, demonstrate with two tester-owned accounts instead.
- Agree in advance what "proof" is for money flows:
  usually reaching the confirmation state in test mode,
  or a server response showing the wrong total accepted.
- Stop and notify if a logic test creates a real charge,
  shipment, payout, or entitlement for a real user.
- Record cleanup as part of the test, not as an afterthought.

## Workflow

```mermaid
flowchart LR
    A["1 · Learn the intended business"] --> B["2 · Model the state machine and trust boundaries"] --> C["3 · Test single-rule violations"] --> D["4 · Test workflow bypass and sequencing"] --> E["5 · Test pricing and value manipulation"] --> F["6 · Chain, confirm, and hand over"]
```

### Phase 1 - Learn the intended business

1. Walk each in-scope flow as a normal user, start to
   finish, with each available role.
2. Write down the business rules in plain language:
   what things cost, who may do what, in what order,
   how often, until when, and what happens on failure.
3. Capture pricing inputs: base price, taxes, shipping,
   discounts, loyalty, currency, and rounding rules.
4. Capture lifecycle rules: creation, approval, payment,
   fulfilment, cancellation, refund, expiry, renewal.
5. Note every place the client supplies a value the
   server later relies on. That list is the test plan.
6. Collect rule sources: UI copy, help pages, terms,
   API responses, error messages, and client statements.
   Conflicts between sources are themselves leads.

### Phase 2 - Model the state machine and trust boundaries

1. Draw the states and allowed transitions for the main
   object (order, application, claim, booking, account).
2. Mark which component enforces each transition: browser,
   mobile app, API gateway, server, payment provider,
   or a human approver.
3. Mark every value that crosses from client to server
   and is not recomputed server-side.
4. Mark asynchronous gaps: jobs, webhooks, callbacks,
   and sync steps where state can be changed mid-flow.
5. Rank hypotheses by impact and ease: money first, then
   entitlement, then quota and workflow integrity.

### Phase 3 - Test single-rule violations

1. For each rule, craft the smallest violating request
   or sequence using legitimate features and formats.
2. Change one rule at a time and keep the rest of the
   flow valid, so a failure cannot be blamed on noise.
3. Record the expected result (rule enforced) and the
   actual result (server response and resulting state).
4. Confirm state, not just response: re-fetch the object
   and verify the wrong price, state, or balance persisted.
5. Cancel or clean up each test artefact as you go.

### Phase 4 - Test workflow bypass and sequencing

1. Attempt to enter the flow at each step directly,
   skipping earlier steps, using saved URLs and API calls.
2. Attempt to repeat a step that should happen once:
   submit, confirm, redeem, approve, claim.
3. Attempt to reorder steps where order carries meaning:
   pay before verify, approve before review, refund
   before return.
4. Attempt to resume or reuse an expired, cancelled, or
   completed flow with its original identifiers.
5. Run the flow in two sessions or roles in parallel and
   interleave steps to find state confusion.

### Phase 5 - Test pricing and value manipulation

1. Recompute every total independently and compare with
   what the server charges at each step.
2. Vary quantity, price, discount, tax, shipping, and
   currency inputs one at a time, including edge values.
3. Test coupon and promotion rules: stacking, reuse,
   transfer, expiry, minimum-basket, and product scope.
4. Test refund and credit logic as carefully as purchase
   logic: amounts, destinations, partial refunds, and
   repeated refunds.
5. Keep all monetary proof in test mode or at agreed
   minimal amounts, with screenshots of server totals.

### Phase 6 - Chain, confirm, and hand over

1. Where single flaws are low impact, test whether two
   or three chain into a material outcome, at PoC scale.
2. Re-run each confirmed flaw from a clean account to
   exclude leftover state as the cause.
3. Minimise the sequence to the fewest steps that still
   violate the rule.
4. Complete cleanup: cancel orders, restore balances,
   flag created records for the client.
5. Report with the business rule quoted, the violation
   shown, and the fix expressed as a server-side rule.

### Phase 2A — Invariant definition (do this before any violating request)

Modelling pays off only when rules become checkable. For each flow,
write its invariants in this form before Phase 3:

| Field | Example (checkout) |
|---|---|
| Object | Order |
| Invariant | An order reaches `confirmed` only from `paid`, and `paid` requires a successful payment record for the same order and amount |
| State evidence | Re-fetched order state plus the payment record, by ID |
| Money invariant | Charged total equals the server-recomputed sum of catalogue prices, tax, and shipping, minus only discounts whose terms the final basket satisfies |
| Uniqueness invariant | A single-use code produces at most one redemption record, across all accounts and sessions |
| Cumulative invariant | Sum of refunds for an order never exceeds the amount actually captured for it |
| Entitlement invariant | Premium features are reachable only while a paid or trial entitlement record is active for that account |
| Tenant invariant | No transition reads or writes an object whose tenant differs from the caller's tenant |

Rules for writing invariants:

- One invariant per sentence, one measurable quantity per invariant.
- Name the persisted record that proves or breaks it. If no record
  exists, the invariant is untestable and that itself is a design
  observation.
- Rank invariants by money, then entitlement, then integrity.
- Every Phase 3–5 test names the invariant it attacks. A test with
  no invariant is exploration; label it as such in the log.

### State modelling method (expanded)

1. List every state the object shows in the UI and API, including
   the embarrassing ones: `draft`, `abandoned`, `expired`,
   `partially_refunded`, `on_hold`, `failed`.
2. For each pair of states, ask whether a transition should exist.
   The pairs where the answer is "obviously not" are the test list.
3. For each real transition, record: triggering request, required
   role, required prior state, values the server must recompute,
   side effects, and whether it must be one-time.
4. Mark transitions enforced by a human (approver, reviewer) and
   what the human actually sees — approval flaws often live in the
   gap between what the approver sees and what the record says.
5. Mark asynchronous transitions (webhooks, jobs, provider
   callbacks) and the window in which the object's state is stale.
6. Keep the model in the engagement workspace and update it when a
   test reveals a state or transition the model missed. A model that
   never changes was not tested against.

### Worked walkthrough — checkout with a single-use coupon (test mode)

| Step | Action | Invariant checked | Result recorded |
|---|---|---|---|
| 1 | Walk the normal checkout with one item and the test coupon; record every request, the server totals at each step, and the final persisted order | Baseline for all comparisons | Correct total; coupon marked used; one redemption record |
| 2 | Recompute the correct total independently from catalogue price, tax, and shipping | Money invariant | Matches the server total on the baseline |
| 3 | Start a second order with a fresh test account; apply the same coupon code | Uniqueness invariant | Expected: rejected as already used |
| 4 | On a third order, apply the coupon, then remove items until the basket falls below the coupon's stated minimum, then pay | Money invariant (minimum checked at payment time) | Persisted order re-fetched; discount presence and final total recorded either way |
| 5 | Replay the exact apply-coupon request for an in-progress order a second time (sequential replay, not a race) | Uniqueness and idempotency | Response and persisted discount lines compared with step 1 |
| 6 | Complete an order with the coupon, then refund the order in full and inspect the coupon's state and the refund destination | Cumulative invariant plus clawback behaviour | Whether the code is usable again, and whether the refund equals the amount actually paid after discount |
| 7 | Enter the confirmation step directly for a fresh cart that has not passed through payment | Workflow invariant | Expected: rejected or redirected; actual persisted state recorded |
| 8 | Cancel every test order, retire the test coupon, and confirm balances returned to baseline | Cleanup duty | Cleanup evidence attached to the report |

What this walkthrough teaches: steps 3–7 each attack a different
invariant with the same feature. A coupon implementation can pass
four of them and fail one; the report must name the one, with its
invariant, rather than declaring "coupon abuse" generally.

### Worked walkthrough — approval flow (abbreviated)

| Step | Action | What it proves or excludes |
|---|---|---|
| 1 | Submit a request as the requester role; record what the approver queue shows | The approver's view is the control; note any field the approver cannot see |
| 2 | As requester, call the approve transition directly | Whether the transition checks role server-side at all |
| 3 | Approve legitimately, then replay the approve request | One-time enforcement on the transition (CWE-837 shape) |
| 4 | Edit the underlying request after approval but before fulfilment | Whether approval binds to the approved content or to the object ID alone |
| 5 | Have a second approver act on an already-decided request with the opposite decision | Whether terminal decisions are actually terminal |
| 6 | Act on a request belonging to a second test tenant with the first tenant's approver | Tenant invariant on the approval path specifically |


## Techniques

### Workflow bypass

| Variant | How it works | Condition | Signal of success | Edge case |
|---|---|---|---|---|
| Direct step entry | Call the final step's URL/API without doing earlier steps | Step checks only its own inputs, not prior state | Final state reached (paid, approved, issued) without prerequisites | Some steps are legitimately deep-linkable; check the business rule first |
| Step skipping via parameter | Set a status, step, or flag value supplied by the client | Server trusts a client-supplied state field | Object jumps to a later state | The field may be ignored and state derived elsewhere; verify persisted state |
| Forced browsing to privileged step | Guess or reuse the approver/issuer endpoint as a low role | Role check missing on that step (chains with authz flaws) | Low-role account completes a privileged transition | Distinguish logic flaw from pure access-control flaw in the report |
| Repeat a one-time step | Submit confirm/redeem/claim twice | No idempotency or one-time token enforcement | Double credit, double redemption, duplicate issuance | Double-click protection in UI is not server enforcement |
| Reorder steps | Perform step 3 before step 2 | Later step does not verify earlier completion | Benefit obtained without the gating step | Some reordering is harmless by design; tie to a real rule |
| Resume after terminal state | Reuse identifiers from a cancelled/expired/completed flow | Old state still accepted by an endpoint | Terminal object becomes active or pays out again | Token expiry may be enforced on some endpoints only - test each |
| Parallel sessions interleaving | Advance the same object from two sessions at once | Each session's checks pass against stale state | Combined state neither session could reach alone | Keep counts low; this borders on race testing, coordinate volume |
| Method / channel switch mid-flow | Start in web, finish in mobile/API (or reverse) | One channel enforces a step the other omits | The omitting channel completes the flow | Channel parity gaps are common after feature launches |
| Webhook / callback replay | Replay or forge a payment or verification callback in test mode | Callback lacks signature, freshness, or state checks | Server marks unpaid/unverified object as paid/verified | Only with test-mode provider setup and explicit scope |
| Abandon and reclaim | Abandon a flow holding a resource, then reclaim benefits | Hold/expiry logic releases or duplicates benefits | Duplicate holds, or benefit kept after release | Inventory holds have real-user impact; use test inventory |

### Pricing abuse

| Variant | How it works | Condition | Signal of success | Edge case |
|---|---|---|---|---|
| Client-supplied price tampering | Edit price/total fields in the request | Server charges the submitted amount | Confirmation shows the edited, lower total | Server may display client total but charge correctly via provider - verify the charge record |
| Quantity edge values | Zero, negative, fractional, or very large quantities | Quantity validated as a number, not as a business value | Zero-cost orders, credited negatives, or mispriced fractions | Negative quantity may be a legitimate returns feature in some flows |
| Rounding exploitation | Choose amounts that round in the user's favour repeatedly | Rounding done per item by the client or inconsistently | Small systematic gain, shown at PoC scale with a few items | Materiality needs volume; report the per-unit gap, do not scale it up |
| Currency switching | Pay in a cheaper currency while value is credited in another | Conversion applied at display, not at charge (or stale rate) | Credit exceeds the amount actually paid | Provider may convert correctly downstream; check final settlement record |
| Tax / shipping omission | Remove or zero tax/shipping parameters or choose inconsistent regions | Server trusts submitted tax/shipping or region | Total drops by the omitted component | Some regions legitimately have zero tax; use an inconsistent pair to prove it |
| Item substitution after pricing | Price a cheap configuration, then swap to an expensive one before fulfilment | Post-pricing edits do not trigger repricing | Expensive item fulfilled at the cheap price | Variant/SKU swaps in cart vs checkout are a classic location |
| Discount stacking | Apply multiple promotions the rules say are exclusive | Exclusivity checked in UI only | Combined discount exceeds the allowed maximum | Some stacking is intentional; quote the promotion terms as the rule |
| Coupon reuse | Redeem a single-use code repeatedly or across accounts | Redemption not bound to code state or account | Same code discounts multiple orders | Test with tester accounts only; retire test codes after |
| Coupon enumeration / guessing | Try predictable or leaked code patterns at low rate | Codes are short, sequential, or shared publicly | A valid unintended code is found | Strictly low volume; this is a design observation, not a brute-force exercise |
| Minimum-basket evasion | Add items to qualify for an offer, remove them before payment | Qualification checked before final basket change | Discount kept on a basket below the threshold | Also test the reverse: returns after purchase dropping below threshold |
| Refund-to-different-value | Buy discounted, refund at full or to a more valuable balance | Refund computed from list price or as store credit uplift | Credit exceeds amount paid | Legitimate store-credit bonuses exist; compare against stated policy |
| Partial refund repetition | Request partial refunds that sum beyond the paid amount | Refund tracking is per-request, not cumulative | Total refunded exceeds total paid at PoC scale | Stop at the first over-refund proof; do not extract funds |
| Price change mid-flow | Use a stale price after a catalogue or cart price change | Checkout honours the price captured at an earlier step indefinitely | Old lower price charged after increase | Short staleness windows may be an accepted business choice; note the window size |

### Limits, quotas, and entitlement abuse

| Variant | How it works | Condition | Signal of success | Edge case |
|---|---|---|---|---|
| Limit reset by re-registration | Create a fresh account/identity to reset a per-account limit | Limit bound to account, not to person/payment/device as intended | Benefit obtained again under the new account | Free tiers often accept this risk; report as design risk, not always a flaw |
| Quota check timing | Consume quota in a burst before the counter updates | Counter updated asynchronously | Usage exceeds quota at PoC scale | Coordinate volume; overlaps with race-condition testing |
| Downgrade / upgrade timing | Upgrade for a benefit, downgrade before billing | Billing and entitlement cycles misaligned | Premium benefit kept for a free period beyond policy | Proration rules are subtle; document dates and amounts exactly |
| Trial extension | Restart, convert, or re-enter a trial state | Trial state client-influenced or not tracked server-side | Trial period extends beyond the allowed length | One extension at PoC scale proves it; do not farm trials |
| Entitlement persistence | Cancel or refund but keep access/content | Revocation step missing or asynchronous without enforcement | Access continues after entitlement ends | Grace periods may be intentional; measure and report the duration |
| Referral / reward self-dealing | Refer own second account, cycle rewards between tester accounts | Self-referral and circular referral not detected | Rewards credited for non-genuine referrals | Use only tester accounts; some programmes allow household referrals |
| Balance / points manipulation | Transfer, convert, or redeem points via edge sequences | Conversion rates or transfer rules inconsistent between paths | Points value grows across a conversion cycle | Show one cycle at minimal amounts; do not loop for gain |
| Gift / stored-value abuse | Buy, transfer, refund, or split stored value to duplicate it | Ledger updates not atomic or not cumulative-checked | Stored value exceeds amount loaded | Ledger findings are high impact; preserve exact transaction IDs |

### Multi-step chains

Single logic flaws are often rated low in isolation and
high in combination. Test chains deliberately, but prove
each link separately first so the report can show where
to break the chain.

| Chain | Links | Combined outcome | Where to break it |
|---|---|---|---|
| Discount + refund | Stacked discount purchase, then refund at full value | Net credit gain per cycle | Recompute refunds from amount actually paid |
| Coupon + price tamper | Client price edit plus a percentage coupon | Percentage applied to an already false base, compounding the loss | Server-side pricing before any promotion logic |
| Skip verification + payout | Enter payout step without identity/eligibility verification | Payout to an unverified recipient in test mode | Gate payout on persisted verification state |
| Trial + entitlement persistence | Trial access, cancel, access retained, re-trial | Indefinite premium access | Server-side trial ledger plus revocation check |
| Quota reset + automation | Fresh accounts plus scripted legitimate requests | Quota effectively unlimited | Bind limits to a stronger identity signal per policy |
| Cart swap + stale price | Substitute item after pricing during a price rise | Premium item at an old, lower, wrong-SKU price | Reprice and re-validate basket at payment time |
| Referral + refund | Referral reward earned, qualifying purchase refunded, reward kept | Rewards without any retained purchase | Claw back rewards on refund of the qualifying event |
| Partial refunds + coupon return | Partial refunds plus a returned full-value coupon | Refunds and a reusable full coupon from one order | Track cumulative refunds and coupon state together |

Chain-testing rules:

- Prove each link on its own first; a chain built on an
  unproven link is speculation, not a finding.
- Run the full chain once, at the smallest scale, with
  tester accounts and test payments only.
- Report the chain's outcome and each link's individual
  severity, so the client can fix the cheapest link.

### Negative and boundary value testing

| Value class | Examples to try | Rule it tests | Typical flaw signal |
|---|---|---|---|
| Zero | Quantity 0, amount 0, discount 0 vs 100 percent | Zero is a valid business state, not just a number | Free order or full discount accepted |
| Negative | Quantity -1, refund -amount, price -1 | Sign validation tied to business meaning | Balance increases or charge reverses unexpectedly |
| Fractional | 0.5 units, split quantities, partial days | Whether fractional units exist in the business | Mispriced fractional purchase or double rounding gain |
| Very large | Maximum integer, huge quantity, long duration | Overflow, caps, and manual-review thresholds | Total wraps, caps silently, or review never triggers |
| Just at threshold | One unit below/above free-shipping, approval, or discount thresholds | Threshold comparisons (greater-than vs at-least) | Benefit granted below threshold or review skipped at threshold |
| Expired / not-yet-valid | Past and future dates for offers, bookings, validity | Server-side time checks | Expired offer honoured or future entitlement active early |
| Empty / missing | Omit optional-looking fields the calculation needs | Safe defaults | Missing value defaults to zero price or approved state |
| Duplicate submission | Same request sent twice with the same identifiers | Idempotency | Two orders, two charges, or two issuances from one intent |

### Role and state confusion in logic flows

| Variant | Mechanism | Condition | Signal | Edge case |
|---|---|---|---|---|
| Approver equals requester | Same tester account requests and approves via role mixing | Separation-of-duties not enforced server-side | Self-approved request completes | Small teams may accept this; quote the policy that forbids it |
| Role change mid-flow | Start as one role, gain another role, resume the flow | Flow caches the original (or new) role incorrectly | Steps completed with a role mix never intended | Requires a legitimate role-change path; use client-supplied accounts |
| Account state edge | Use suspended, unverified, or closing accounts in flows | State checks applied at login but not per action | Restricted account still transacts | Verify the restriction's stated purpose before calling it a flaw |
| Ownership transfer gap | Transfer an object mid-flow between tester accounts | Checks bind to the original owner only | New owner inherits a state they did not earn | Both accounts must be tester-owned |

### Workflow and state-machine abuse taxonomy (expanded)

| Abuse class | Pattern | CWE anchor | Typical object |
|---|---|---|---|
| Skip | Enter a later step without completing a gating step | CWE-841 | Checkout, onboarding, claims |
| Repeat | Perform a one-time transition twice or more | CWE-837 | Redemption, approval, claim, vote-like actions |
| Reorder | Perform steps in an order that changes their meaning | CWE-841 | Verify-after-pay, review-after-approve |
| Reverse | Move a terminal object back to an editable state | CWE-841 | Orders, applications, invoices |
| Resume | Continue an expired, cancelled, or timed-out flow with its original identifiers | CWE-613 class (insufficient session expiration shape, applied to flow tokens) | Bookings, applications, password-adjacent flows |
| Split | Divide one action across accounts, sessions, or channels so each part passes its check | CWE-837 / CWE-770 class | Quota-bearing actions, threshold approvals |
| Merge | Combine two flows' states so checks from each are satisfied by the other | CWE-841 | Cart plus saved order, draft plus submitted application |
| Substitute | Swap the object, SKU, beneficiary, or account after checks have run | CWE-639 class where a user-controlled key selects the object | Carts, payouts, transfers |
| Downgrade the check | Trigger the transition through the channel, API version, or client that enforces least | CWE-602 | Mobile versus web, legacy API versions |
| Time-shift | Act inside a stale window: before a price change lands, after expiry but before a job runs, during asynchronous sync | CWE-367 class (time-of-check/time-of-use shape in logic form) | Prices, entitlements, inventory holds |

### Coupon and discount stacking — full taxonomy

| Variant | Mechanism | Rule usually violated | Verification |
|---|---|---|---|
| Sequential stacking | Apply codes one at a time when simultaneous application is blocked | Exclusivity enforced per request, not per order | Final persisted discount lines on the order |
| Cross-type stacking | Combine a percentage code, a fixed-amount code, a sale price, and store credit in an unintended order | The order of operations the terms assume | Recompute under the terms' order and under the server's order; the gap is the finding |
| Percentage on a manipulated base | Tamper the base price first, then apply a percentage code | Server pricing must precede promotion logic | Chain test: prove each link separately first |
| Reuse after refund | Refund a discounted order and receive the code back at full value, or keep the code usable | Clawback and code-state tracking on refund | Coupon state after a full refund, checked on a fresh order |
| Cross-account transfer | Use a code issued to test account A on test account B | Per-account binding | Both accounts tester-owned; a positive result is the finding |
| Code applied post-payment | Apply or change a code after payment capture, changing the fulfilment value without changing the charge | Discounts frozen at payment time | Order totals before and after the post-payment call |
| Negative discount field | Submit a discount value with the wrong sign or above 100 percent where the field is client-influenced | Discount range is a business rule, not a number format | Persisted total versus the recomputed floor of zero |
| Threshold gaming with returns | Qualify with a full basket, pay, then return the qualifying items and keep the benefit | Benefit bound to the retained basket | Benefit state after the return completes |
| Loyalty points as a discount layer | Redeem points and a code against the same basket where terms allow only one | Cross-programme exclusivity | Points balance and discount lines together |
| Gift card plus code ordering | Apply stored value and a code in the order that double-counts one of them | Single source of truth for the payable total | Settlement record in test mode |

### Price and quantity manipulation — extended classes

| Class | Examples | Server-side rule that should exist |
|---|---|---|
| Direct field tampering | `price`, `total`, `subtotal`, `tax`, `shipping`, `discount` fields in the request | Totals are computed from identifiers (SKU, quantity, region), never accepted |
| Identifier/price split | Send a premium SKU identifier with a basic SKU's price field (or the reverse pair across two parameters) | Price is looked up from the identifier alone |
| Quantity type confusion | Fractional quantities for indivisible goods; string quantities parsed leniently; quantities as arrays or duplicates where the parser takes the last (or first) value | Quantity is an integer in a business range, parsed once, strictly |
| Unit confusion | Price per unit versus per pack, per night versus per stay, per seat versus per booking | The unit is part of the server-side product definition |
| Currency and locale confusion | Amounts entered in one currency, credited in another; decimal-comma locales parsing `1,99` differently per layer | One currency per transaction, conversion at a named server-side rate and moment |
| Rounding direction | Per-line rounding that always rounds in the customer's favour, repeated across many lines | A single documented rounding policy applied at a single layer |
| Stale price windows | Cart priced at add time honoured indefinitely; price-drop guarantees applied to price rises asymmetrically | A stated staleness window, repricing at commitment |
| Bundle unbundling | Buy a bundle at the bundle price, then refund or swap components at component prices | Component values derive from the bundle allocation, not list prices |
| Deposit/balance split abuse | Pay a small deposit on manipulated terms, with the balance computed on different terms | Both legs computed by the same server-side calculation |
| Zero-price via empty state | Missing or null price fields defaulting to zero rather than erroring | Missing values are errors, never zeros, in money paths |

### Account lifecycle flaws

| Stage | Flaw pattern | Test shape | Impact shape |
|---|---|---|---|
| Registration | Bonus, trial, or credit granted at signup and re-grantable by re-registering with trivially varied identifiers | Register a second test account varying one identifier element at a time | Bonus farming at design-risk or confirmed-flaw level depending on the stated rule |
| Email/identity verification | Features usable before verification completes, or verification of one identifier unlocking another | Use premium or payout features from an unverified test account | Entitlement without the identity the business required |
| Password and credential changes | Sensitive actions (payout destination, email change) performed without re-authentication or without invalidating other sessions | Change the payout destination, then check old sessions and notifications | Account-takeover-shaped logic impact without any technical bug |
| Deactivation and deletion | Deleted or deactivated accounts retaining entitlements, API keys, or recoverable value; or deletion that strands shared assets | Deactivate a test account holding a balance or a shared object; probe its keys and recovery path | Value loss, value retention, or orphaned-object abuse |
| Reactivation | Returning accounts regaining expired trials, bonuses, or grandfathered pricing the terms exclude | Reactivate a test account whose trial lapsed | Trial and bonus rules bypassed by lifecycle rather than by request |
| Merge and duplicate accounts | Merging two accounts summing balances, trials, or quotas that should not sum | Merge two tester accounts each holding a benefit | Benefit duplication through a support-shaped feature |
| Dormancy and expiry | Balances, codes, or holds that should expire remaining spendable (or expiring early in the provider's favour) | Probe use after the stated expiry with a test artefact | Either direction is reportable; quote the stated term |
| Role lifecycle | Former approvers, staff, or partners retaining transition rights after role removal | Remove the role, then attempt the transition in the same and a fresh session | Separation-of-duties failure that survives password changes |

### Multi-tenant boundary logic

Tenant flaws here are logic flaws, not only object-authorization
flaws: the question is whether business rules are evaluated against
the right tenant's data.

| Pattern | Mechanism | Distinguishing test |
|---|---|---|
| Tenant context from the client | Tenant selected by a header, subdomain, or body field the server trusts without membership checks | Switch the tenant value between two tester tenants and observe whose data prices, limits, and states apply |
| Shared quotas pooled wrongly | A per-tenant quota enforced per user (or reverse), letting one side multiply it | Consume quota as two users in one tenant and as one user in two tenants; compare |
| Cross-tenant coupons and credits | Codes, credits, or gift balances issued in one tenant spendable in another | Issue in tenant A (test), attempt redemption in tenant B (test) |
| Plan limits evaluated on the wrong tenant | A high-plan tenant's limits applied to actions recorded against a low-plan tenant after a context switch | Perform the switch mid-flow and record which plan's limit governed |
| Billing-tenant versus actor-tenant split | Charges land on one tenant while benefits accrue to another via a substituted billing field | Trace the settlement record and the entitlement record separately |
| Export and reporting aggregation | Reports aggregating across tenants leak totals or let one tenant trigger another's export job | Compare report contents with single-tenant ground truth |
| Support and impersonation modes | A support view that persists after the support session should end, or that grants transitions the UI hides | End the support mode and re-attempt the transition |

Boundary rule for reporting: demonstrate cross-tenant effects only
between two tenants you own or were supplied. Inferring a third
party's data from an identifier pattern is a design observation,
not a confirmed finding.

### Approval workflow bypass — deep patterns

| Pattern | Mechanism | Evidence that separates flaw from design |
|---|---|---|
| Self-approval via role accumulation | One person legitimately holds requester and approver roles and the system never checks they differ on the same object | Policy text requiring separation, plus a self-approved test object |
| Approval of unseen content | Approver sees a summary; the fulfilled record contains fields the summary omits (amount in a note field, a second beneficiary) | Side-by-side capture of the approver view and the fulfilled record |
| Edit-after-approval | The object remains editable after approval; fulfilment uses the edited values | Approved value versus fulfilled value on the same object ID |
| Threshold splitting | A large request split into pieces each below the approval threshold, fulfilled as a whole | The policy's threshold and the set of split test objects |
| Decision replay | An approval token, link, or request replayed for a second object or a second decision | Two objects decided by one approval artefact |
| Timeout and default-approve | Pending items auto-approve after a period, or an approver's absence routes to the requester | The documented default and a test item left pending |
| Delegation abuse | Delegated approval rights set by the delegatee, or delegation that survives role changes | Delegation record versus the role state at decision time |
| Parallel decision race-adjacent | Two approvers act simultaneously with opposite decisions; the outcome depends on write order rather than a rule | Both decision records and the final state; keep volume minimal and agreed |
| Notification-only approval | The "approval" is an email or message whose link performs the action without an authenticated session check | The action completed from the link in a clean session (test accounts only) |


### Time and race-adjacent logic

Full race-condition exploitation has its own discipline; this skill
covers the logic side: rules whose correctness depends on time or
on operations happening one at a time, tested at the smallest volume
that proves the window exists.

| Pattern | Window | Minimal proof shape |
|---|---|---|
| Check-then-act on a balance or code | Between the check read and the update write | Two near-simultaneous requests at agreed low volume; persisted result shows both acted on the pre-check state |
| Async counter lag | Usage counted by a job or queue that trails real usage | A short burst within the agreed limit; usage record versus quota at a fixed later time |
| Expiry enforced by a job, not at use | Expired codes, trials, or holds remain usable until a cleanup job runs | One use attempt in the gap, with the job schedule noted from behaviour |
| Timezone and day-boundary drift | Daily limits, offer windows, or validity computed in different timezones per layer | Act at a boundary in each plausible timezone interpretation; record which one the server used |
| Clock-dependent pricing | Peak/off-peak, early-bird, or last-minute rules evaluated from a client-supplied timestamp | Submit the flow with a shifted client timestamp; compare with server-time behaviour |
| Hold and release timing | Inventory or seat holds that release late, early, or twice | Hold with a test artefact, observe release, attempt the reclaim once |
| Billing-cycle misalignment | Entitlement starts immediately; billing starts at cycle end; cancellation proration computed on a third date | Document the three dates exactly for one test subscription |
| Scheduled state changes | Price rises, plan changes, or offer ends scheduled ahead and applied to in-flight flows inconsistently | Start the flow before the change, commit after it, record which terms governed |

Volume discipline: agree the maximum parallel count before testing
any race-adjacent pattern, start with two requests, and stop at the
first proof. A window proven with two requests does not need fifty.

### Feature abuse — referrals, trials, quotas, and rewards

| Feature | Abuse pattern | Rule source to quote | PoC bound |
|---|---|---|---|
| Referrals | Self-referral between two tester accounts; circular referrals A to B to A; reward kept after the qualifying purchase is refunded | Programme terms on self-referral and clawback | One cycle, two tester accounts |
| Referrals | Referral counted on signup events that never convert (fake-activity farming shape) | Terms defining a qualifying referral | Design-risk report unless a reward was actually credited |
| Trials | Trial restarted by re-registration, by plan switching, or by payment-method failure states that extend access | Trial terms: one per person, household, or payment instrument | One extension proven, then stop |
| Trials | Trial entitlement persisting through cancellation and into a paid downgrade | Cancellation and downgrade policy | Measure the persistence duration exactly |
| Quotas | Quota bound to the weakest identity signal (per account where the policy intends per person or per payment instrument) | Policy's stated binding | Report as design risk unless the policy is explicit |
| Quotas | Quota consumed against a cheap action but credited against an expensive one (unit mismatch between check and use) | Feature documentation of what one unit means | One mismatched cycle at minimal scale |
| Rewards and points | Conversion cycles between currencies of value (points to credit to points) with a rounding or rate gap | Published conversion rates | One cycle; compute the per-cycle gap, do not loop |
| Rewards and points | Points earned on amounts later refunded, with no clawback | Rewards terms on refunded purchases | One purchase/refund cycle in test mode |
| Waitlists and allocations | Position or allocation claimed multiple times via parallel or split identities | Allocation terms | Tester identities only |
| Price guarantees and matching | Guarantee claimed against a manipulated comparison (a listing the claimant controls) | Guarantee terms | Report the mechanism; do not complete a claim against a real third-party listing |
| Review and rating incentives | Incentivized actions performed by the seller's own tester accounts where the platform forbids it | Platform policy | Observation and mechanism only; no public posting as part of a test |

### Real-world case patterns (corroborated public patterns)

The patterns below are drawn from public post-mortems, bug-bounty
write-ups, and the OWASP and PortSwigger corpora. They are stated as
patterns, not as claims about a named company's current state:
implementations change, and a pattern's presence in write-ups does
not establish that any specific live service is vulnerable today.

| Pattern | Public record shape | Lesson for testers |
|---|---|---|
| Limit-overrun races on gift cards and single-use codes | PortSwigger's research and academy material documents the class: parallel redemption requests each read the pre-redemption state | Any check-then-act on stored value is a first-day test |
| Coupon races converting a bounded promotion into outsized credit | Public bug-bounty write-ups repeatedly describe single-use codes redeemed many times in parallel against non-atomic redemption | Test the redemption endpoint's atomicity, not only its sequential reuse |
| Negative-quantity carts producing negative totals | A long-running disclosure pattern across e-commerce platforms, including named open-source carts in public advisories | Quantity lower bounds are a money control, not a UX nicety |
| Refund abuse where refunds are computed from list price rather than captured price | Recurring theme in payment-abuse post-mortems and write-ups | Always test the refund leg with a discounted purchase |
| Referral rewards surviving refund of the qualifying purchase | A staple of bounty write-ups on referral programmes | Chain referral tests with refund tests by default |
| Workflow skips in multi-step verification and payout flows | WSTG case material and write-ups describe payout or issuance steps reachable without the verification step | Direct-entry tests belong on every gated flow, not only checkout |
| Trial and quota resets through fresh accounts | Widely documented as an accepted risk by some providers and a paid finding by others, depending on stated policy | The policy text decides the severity label; quote it |

Contradiction resolved — are these findings or accepted risks:
public write-ups disagree on per-account limit resets and trial
re-registration, some programmes paying and others closing them as
informative. Both are right about their own programme. The deciding
artefact is the target's own stated rule; this file's reporting
section therefore requires quoting it.

### Adversary grounding

Business-logic abuse differs from most web classes in who the real
adversary is:

- There is no clean one-to-one MITRE ATT&CK Enterprise technique
  for "abused a coupon rule." ATT&CK models intrusion tradecraft
  against networks and endpoints; logic abuse is primarily fraud
  and abuse tradecraft against a business process. Forcing an
  ATT&CK ID onto a pricing finding misleads the reader. Where a
  logic flaw is one link in an intrusion (for example a workflow
  skip that grants an administrative approval), describe that link
  in plain language and map only the intrusion steps that genuinely
  fit ATT&CK.
- The proven-in-the-wild adversaries for this class are organized
  promo and refund abusers, resale-oriented fraud rings, and
  ordinary customers who discover and share a flaw. Public vendor
  and platform reporting on promotion abuse, refund fraud, and
  account-takeover-adjacent lifecycle abuse describes operations
  that run the same primitives in this file — reusable codes,
  refund-to-credit gaps, trial farming — at industrial volume,
  with automation and many identities. The tester's job is to prove
  one cycle; the adversary's advantage is repetition, which is why
  per-transaction impact and scalability notes belong in every
  report.
- Insider and semi-insider abuse is part of the grounding:
  approval-workflow and separation-of-duties flaws are most often
  exercised by people who already hold one legitimate role. That is
  why self-approval and edit-after-approval tests use real roles,
  not only anonymous or low-role accounts.
- Detection grounding: defenders detect this class through business
  telemetry, not exploit signatures — redemption rates per code,
  refund-to-purchase ratios per account, discount depth
  distributions, trial creation per payment instrument, and
  approval-latency anomalies. A good report names the telemetry
  that would have caught the abuse, which is the logic-flaw analogue
  of a detection note in intrusion work.

### Detection and telemetry notes (for the defence handover)

| Flaw class | Telemetry that catches it in production |
|---|---|
| Coupon reuse or races | Redemptions per code per minute; orders whose discount exceeds the code's terms |
| Price tampering | Orders whose charged total differs from a server-side recomputation at audit time |
| Workflow skips | Objects reaching a state with no recorded predecessor transition |
| Repeat transitions | Duplicate side effects per object (two redemption records, two issuance events) |
| Refund overpayment | Accounts whose cumulative refunds exceed cumulative captures |
| Trial and referral farming | Trials or rewards per payment instrument, device, or address cluster |
| Approval anomalies | Self-approvals, sub-threshold request clusters per requester, edit-after-approval events |


### Ledger, reservation, and partial-fulfilment invariants

Money and stock systems fail in a shape single-request tests miss:
every individual response looks plausible, but the *sum* of recorded
movements no longer equals the balance it claims to explain. Test
the accounting identity, not only the endpoint.

- **Double-entry check.** For any balance the target exposes
  (wallet, loyalty points, gift-card value, credit), list every
  movement your test account caused — top-up, spend, refund,
  expiry, manual adjustment — and verify
  `opening + credits - debits = closing` from the target's own
  history view. A refund that credits the wallet without a matching
  debit to the original payment instrument, or a cancellation that
  restores points *and* keeps the discount, breaks the identity
  even though each screen looked correct.
- **Partial refund arithmetic.** Refund one line of a multi-line
  order that carried a percentage discount, shipping, and tax.
  Recompute the line's share of each component independently;
  common flaws refund the undiscounted line price, refund shipping
  on every partial refund, or apply tax on the pre-discount amount.
  Repeat with a second partial refund: the sum of partial refunds
  must never exceed the original capture.
- **Reservation expiry and release.** Where checkout reserves stock
  or a seat for a window, let the reservation lapse, then complete
  payment on the stale checkout. Also cancel after reservation and
  check the unit returns to sellable stock exactly once — a double
  release inflates inventory, a missing release is an availability
  bug the client will want reported as such, not as a security flaw.
- **Split tender and remainder handling.** Pay part gift-card, part
  card; then refund. Verify each tender is credited back in
  proportion (or per stated policy) and that the gift-card portion
  cannot be converted to cash/card credit if policy forbids it.
  Remainder cases (balance smaller than the order, exact-balance
  spend, one-minor-unit remainder) expose rounding and
  negative-balance paths that round numbers hide.
- **Currency and minor-unit rounding.** Repeat a discounted total
  in a zero-decimal currency (for example JPY) and a three-decimal
  one (for example KWD) if the target supports them. Percentage
  discounts computed in floating point and rounded per line versus
  per order diverge by minor units; the finding is only real if the
  charged amount differs from the target's own stated rounding
  policy, so quote that policy in the evidence.

```python
def ledger_balances(opening_minor: int, movements: list[int],
                    closing_minor: int) -> bool:
    """movements: signed minor units (+credit, -debit) for one account."""
    return opening_minor + sum(movements) == closing_minor

# Partial refunds must never exceed the original capture.
def refunds_within_capture(capture_minor: int,
                           refunds_minor: list[int]) -> bool:
    return all(r >= 0 for r in refunds_minor) and \
        sum(refunds_minor) <= capture_minor
```

Record both checks with the target's own numbers in the evidence:
the identity, the inputs, and the discrepancy in minor units. A
one-unit discrepancy that repeats deterministically is a logic
flaw; a one-unit discrepancy that matches the stated rounding
policy is a negative result — report it as tested-and-correct so
the client does not re-litigate it.


## Tooling

> [!TIP]
> Business logic testing is mostly manual. Tools record, replay, and compare; they do not invent abuse cases.

| Tool / surface | Use in this skill | Notes |
|---|---|---|
| Browser with developer tools | Walk flows, inspect client-supplied values, storage, and hidden fields | The UI's own validation messages often state the intended rule - quote them |
| Burp Suite via Burp MCP | Intercept and replay step requests, edit values, resend sequences, compare responses | Ideal for step-skipping, replay, and value tampering with a full request log |
| Terminal HTTP client | Replay saved API requests outside the browser to remove UI enforcement | Proves whether a rule lives in the UI or on the server |
| Second browser profile / second device profile | Parallel sessions, second roles, interleaved flows | Use tester accounts only; keep session separation clean |
| Mobile app (if in scope) | Channel-parity testing against the web flow | Different release cycles make parity gaps common |
| Spreadsheet / notes in the engagement workspace | Rule inventory, state machine, price recomputation, hypothesis tracker | The model is the main deliverable before any request is sent |
| Calculator / independent recomputation | Verify totals, tax, discounts, and conversions by hand | A finding needs the correct total shown next to the charged total |
| Test-mode payment tooling (provider sandbox) | Safe money proof without real charges | Confirm test mode is active before every money test |
| Screen / response capture | Evidence of states, totals, and confirmations | Capture the persisted state after the flow, not only the submit response |

Tooling rules:

- Never use bulk automation for logic abuse. Sequences
  are short, deliberate, and logged by hand.
- Keep a hypothesis log: rule, test, expected, actual.
  It becomes the skeleton of the final report.
- Verify test mode and account ownership before any
  step that touches money, inventory, or entitlements.

## Evidence & reporting

Report every flaw in Evidence -> Finding -> Path format.

Evidence (collect for each confirmed flaw):

- The business rule as stated by the application or
  client (screenshot, help text, terms, or ticket quote).
- The normal flow: steps, requests, and correct totals.
- The violating flow: exact sequence and requests, with
  the manipulated value, skipped step, or repetition marked.
- The persisted result: re-fetched order/account/object
  showing the wrong price, state, balance, or entitlement,
  with IDs and timestamps.
- Independent recomputation of what the total or state
  should have been.
- Cleanup confirmation: orders cancelled, balances
  restored, test artefacts flagged.

Finding (write it plainly):

- Lead with the business impact in business language:
  "any customer can check out at a self-chosen price",
  not "parameter tampering in the total field".
- Name the missing server-side control: recompute price,
  enforce state transition, enforce one-time redemption,
  track cumulative refunds.
- Quantify per-transaction impact and note whether the
  flaw scales, without scaling it during testing.
- Separate confirmed flaws from design risks (for example
  per-account limits) and label each accordingly.

Path (the abuse sequence, at PoC level):

- Number the steps exactly as performed, including the
  legitimate steps, so a retester with a fresh test
  account can reproduce it.
- State where the chain can be broken cheapest if it is
  a multi-step chain.

Reporting cautions:

- A UI-only anomaly is not a finding until the server
  persists the wrong state. Always re-fetch the object.
- Do not report intended behaviour as abuse. Check the
  promotion terms, proration policy, and grace periods.
- Include amounts, currencies, and timezones exactly as
  displayed and as recorded server-side when they differ.

## Defence notes

For the client and for retest planning:

- Recompute everything server-side: prices, discounts,
  tax, shipping, totals, and eligibility, from server
  data at the moment of commitment.
- Model workflows as explicit state machines on the
  server; reject transitions that are not allowed from
  the current persisted state.
- Make one-time actions idempotent and token-bound:
  redemption, confirmation, approval, and claim.
- Track cumulative values: total refunded vs total paid,
  total redeemed vs issued, usage vs quota, atomically.
- Bind promotions to their terms in code: exclusivity,
  minimum basket at payment time, expiry, per-account
  and per-code state, and clawback on refund.
- Enforce separation of duties and role checks on every
  transition, not only at flow entry.
- Log rule decisions (price computed, transition allowed,
  coupon applied) with inputs, so abuse is detectable
  and tester evidence can be correlated.
- Add abuse-case tests to functional testing: every new
  rule ships with its violation test.


### Defence in depth — invariant testing and server-side state authority

The two defences that retire the most of this file:

1. **Server-side state authority.** The persisted server record is
   the only source of truth for state, price, entitlement, and
   cumulative totals. Clients propose; the server disposes. Every
   transition re-reads the persisted state, re-checks the caller's
   role and tenant against it, and recomputes every derived value
   at the moment of commitment.
2. **Invariant testing.** Each invariant written during testing
   (see the Workflow's invariant phase) becomes an automated test
   in the product's own suite: total refunded never exceeds total
   captured; a single-use code yields at most one redemption;
   no object reaches a state without its predecessor. Invariant
   tests survive refactors in a way payload-shaped regression
   tests do not.

Supporting controls, mapped to flaw classes:

| Flaw class | Control | Implementation note |
|---|---|---|
| Repeat transitions | Idempotency keys on every one-time action, enforced in the data layer | A unique constraint, not an application-level check, so parallel requests cannot both pass |
| Race-adjacent windows | Atomic check-and-update | Conditional updates or row locks at the point of commitment; the check and the write are one operation |
| Coupon stacking | A promotion engine that evaluates the whole basket at payment time | Exclusivity, minimum basket, and expiry evaluated once, server-side, on the final basket |
| Refund overpayment | Cumulative refund ledger per order | Every refund request validates against the ledger, not against the single request |
| Approval flaws | Approval binds to a hash or version of the approved content | Any edit after approval invalidates the approval automatically |
| Tenant confusion | Tenant derived from the authenticated session, never from request data | Request-supplied tenant fields are ignored or rejected |
| Lifecycle abuse | Entitlement checks at use time, not only at grant time | Deactivation, expiry, and role removal take effect on the next action, not the next login |
| Time windows | Server clock is the only clock for validity, pricing tiers, and limits | Client timestamps are display data |
| Threshold splitting | Aggregate checks per requester per period, not only per request | Splitting only works when each piece is judged alone |

Abuse-case review cadence: every new flow ships with its state
machine, its invariants, and at least one violation test per
invariant. A flow that cannot state its invariants is not ready
for a logic review — or for production.


## Common mistakes

- Starting with requests before learning the business,
  then reporting intended behaviour as a flaw.
- Trusting the submit response instead of re-fetching
  the persisted object state.
- Testing only the web UI while the API or mobile channel
  enforces less - or never checking channel parity at all.
- Changing several values at once, so the effective
  manipulation cannot be identified or reproduced.
- Completing real transactions for value when test mode
  or a minimal amount would have proved the rule.
- Affecting real users' orders, balances, or inventory
  instead of using two tester-owned accounts.
- Reporting "no server validation" without quoting the
  business rule that was violated.
- Ignoring refunds, cancellations, and conversions,
  where logic flaws are often more valuable than at purchase.
- Scaling a flaw to prove impact (mass coupons, many
  accounts) instead of proving one cycle and quantifying.
- Forgetting cleanup, leaving test orders, balances, and
  coupons polluting production data.

## Self-check

Every named technique in this file is real and sourceable; nothing is invented for length.

- [ ] Target flows, permission, test accounts, and money rules recorded before any active step
- [ ] Intended business rules written down, with their sources, before testing
- [ ] State machine and client-supplied value inventory completed
- [ ] Each test changed one rule at a time against a valid baseline flow
- [ ] Every claimed flaw verified in persisted server state, not just in a response
- [ ] Pricing findings include an independent recomputation of the correct total
- [ ] Workflow tests covered skip, repeat, reorder, resume, and channel switch
- [ ] Chains proven link by link, then run once at minimal scale
- [ ] All money proof in test mode or at agreed minimal amounts, tester accounts only
- [ ] No real user's order, balance, or entitlement affected
- [ ] Cleanup completed and confirmed for every test artefact
- [ ] Findings reported in Evidence -> Finding -> Path format, with design risks labelled separately
- [ ] Invariants were written before testing, and each finding names the invariant it violates
- [ ] Race-adjacent tests stayed within the agreed volume and stopped at first proof
- [ ] Cross-tenant and lifecycle tests used only tester-owned accounts and tenants
- [ ] Design risks are labelled separately from confirmed flaws, with the target's own stated rule quoted for each

## Sources & references

Credibility ranking applied: standards bodies and primary framework
documentation first (OWASP, MITRE CWE), then the most widely used
practitioner academy material (PortSwigger) where it corroborates
the standards, then public post-mortems and bug-bounty write-ups used
only for pattern-level claims, never for claims about a named
service's current state.

- OWASP Web Security Testing Guide, Business Logic Testing section
  (WSTG-BUSL): v4.2 lists nine tests (BUSL-01 to -09); the current
  maintained edition extends the set to eleven. Data validation,
  request forging, integrity checks, timing, sequencing, and payment
  functions as cited in the Overview.
- OWASP Application Security Verification Standard (ASVS):
  business-logic limits and validations documented per user and
  globally (requirement line V2.1.3 in the 5.0 line), and server-side
  workflow enforcement expectations.
- OWASP Top 10, Insecure Design category: the design-level framing
  for missing or flawed control design, including business-limit
  examples.
- MITRE CWE: CWE-840 (Business Logic Errors grouping; marked by
  MITRE as prohibited for mapping individual vulnerabilities),
  CWE-841 (Improper Enforcement of Behavioral Workflow), CWE-837
  (Improper Enforcement of a Single, Unique Action), CWE-602
  (Client-Side Enforcement of Server-Side Security), CWE-639
  (Authorization Bypass Through User-Controlled Key), CWE-770
  (Allocation of Resources Without Limits or Throttling), CWE-367
  (time-of-check/time-of-use shape), and CWE-613 class for
  insufficient expiration, as anchored in the technique tables.
- PortSwigger Web Security Academy, business logic vulnerabilities:
  practitioner taxonomy covering excessive trust in client-side
  controls, unconventional input, workflow validation, and
  limit-overrun race conditions on stored value and single-use
  codes.
- Public bug-bounty write-ups and platform post-mortems on coupon
  races, referral clawback gaps, refund computation errors, and
  trial farming, used at pattern level only and corroborated across
  at least two independent accounts before inclusion.
- Payment-provider documentation on test mode, idempotency keys,
  and refund semantics, for the money-handling rules in the
  Authorization and Workflow sections.

Contradictions resolved during research and recorded in place: the
WSTG test count (nine in v4.2 versus eleven in the current edition),
the status of CWE-840 (a grouping, not a mappable weakness), and
the severity of per-account limit resets (a paid finding or an
accepted design risk depending on the target's own stated rule).

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| OWASP WSTG v4.2: 4.10 Business Logic Testing | https://wstg.owasp.org/v4.2/4-Web_Application_Security_Testing/10-Business_Logic_Testing/ | BUSL-01..09 test set in the stable edition |
| OWASP WSTG: Test Business Logic Data Validation (WSTG-BUSL-01) | https://wstg.owasp.org/v4.2/4-Web_Application_Security_Testing/10-Business_Logic_Testing/01-Test_Business_Logic_Data_Validation/ | Server-side logical data validation |
| OWASP WSTG (latest): Introduction to Business Logic | https://wstg.owasp.org/latest/14-Business_Logic/00-Introduction_to_Business_Logic/ | Current maintained business-logic test framing |
| CWE-841: Improper Enforcement of Behavioral Workflow | https://cwe.mitre.org/data/definitions/841.html | Workflow step skipping/reordering weakness |
| CWE-837: Improper Enforcement of a Single, Unique Action | https://cwe.mitre.org/data/definitions/837.html | Single-use action (coupon/vote/referral) enforcement |
| CWE-602: Client-Side Enforcement of Server-Side Security | https://cwe.mitre.org/data/definitions/602.html | Trusting client-side controls/prices |
| CWE-639: Authorization Bypass Through User-Controlled Key | https://cwe.mitre.org/data/definitions/639.html | Object-key authorisation bypass in logic flows |
| CWE-840: Business Logic Errors | https://cwe.mitre.org/data/definitions/840.html | Grouping category (prohibited for individual mapping) |
| Business logic vulnerabilities — PortSwigger Web Security Academy | https://portswigger.net/web-security/logic-flaws | Excessive trust, workflow validation and limit-overrun taxonomy |
| A04:2021 – Insecure Design — OWASP Top 10 | https://owasp.org/Top10/A04_2021-Insecure_Design/ | Design-level missing/flawed control framing |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-business-logic - value tampering engine.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_business_logic.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py business-logic --help
```

Sinopsis: `usage: offensive_business_logic [-h] --url URL --field FIELD [--value VALUE] [--method METHOD] [--data DATA] [--coupon COUPON] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py business-logic --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py business-logic --evidence ./evidence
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
| `--field FIELD` | — |
| `--value VALUE` | — |
| `--method METHOD` | — |
| `--data DATA` | — |
| `--coupon COUPON` | — |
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
