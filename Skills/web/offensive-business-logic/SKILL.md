---
name: offensive-business-logic
description: Test applications for business logic abuse including workflow bypass, pricing manipulation, and multi-step chain flaws during authorized assessments where scanners cannot model intended business rules.
---

# Business Logic Abuse
Find flaws in what an application is supposed to allow, by testing whether its own rules can be skipped, reordered, repeated, or repriced.

## Overview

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

All work in this skill is proof-of-concept level for
authorized assessments: demonstrate the rule violation
with test accounts and minimal amounts, then stop. Do not
complete real purchases for value, drain inventory, move
real money, or affect other users' orders or balances.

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

Before any active step, record all of the following in
the working notes. No record means no active testing.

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

## Tooling

Business logic testing is mostly manual. Tools record,
replay, and compare; they do not invent abuse cases.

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
