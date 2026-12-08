---
name: offensive-idor
description: Test object-level authorization for IDOR flaws by enumerating references, swapping identities, and proving cross-account access on authorized targets.
---
# Insecure Direct Object References

Find object references the server trusts, then prove - with two controlled identities - whether authorization is actually checked per object.

## Overview
Level: Foundations

Insecure Direct Object References (IDOR), also grouped under Broken
Object Level Authorization (BOLA), occur when an application uses a
user-supplied identifier to access an object - a record, file, order,
message, or account - without verifying that the requesting user is
authorized for that specific object.

The application usually authenticates the user correctly. The flaw is
one layer down: authentication answers "who are you?", while object
authorization must also answer "is this object yours, or otherwise
yours to access?" When the second check is missing, incomplete, or
applied to only some operations, any authenticated user can reach
other users' objects by changing an identifier.

Identifiers appear in many forms:

- Sequential integers in paths, query strings, or request bodies.
- UUIDs and other supposedly unguessable values that leak elsewhere.
- Hashed, encoded, or otherwise obfuscated identifiers that decode
  back to a predictable value.
- Filenames, document keys, tenant slugs, and composite keys.
- Indirect references in exports, signed URLs, and API tokens.

Unguessability is not authorization. A UUID that appears in a shared
link, a search result, a log, an email, or another user's view is a
known identifier, and a server that relies on its secrecy alone has
no access control on that object.

Impact depends on the object and the operation:

| Operation | Typical impact |
|---|---|
| Read another user's object | Privacy breach, data exposure |
| Modify another user's object | Integrity loss, fraud, account damage |
| Delete another user's object | Availability and data loss |
| Attach an object to your account | Ownership transfer, billing or identity abuse |
| Enumerate many objects | Bulk exposure, scraping, profiling |

This skill works at proof-of-concept level with accounts you control.
The standard proof is: Account A accesses Account B's object, where
both accounts and the object were created for the test. Production
user data is never the test fixture.

## When to use

Use this skill when any of the following are in scope:

- URLs, API calls, or request bodies contain object identifiers:
  IDs, keys, slugs, filenames, or reference numbers.
- The application is multi-user or multi-tenant and serves per-user
  records such as profiles, orders, invoices, messages, files,
  tickets, addresses, or payment methods.
- An API returns object identifiers in list, search, or export
  responses that can be fed back into detail, edit, or delete calls.
- Different roles or tenants exist and object access should differ
  between them.
- A mobile or single-page application calls APIs whose authorization
  cannot be judged from the visible interface alone.
- Source or configuration review shows object lookups by ID without
  an obvious ownership or tenant filter.

Do not use this skill when:

- The application has no per-user objects and no tenancy - confirm
  the data model first instead of forcing the test.
- The only second identity available belongs to a real user who has
  not consented; create or request test accounts instead.
- The scope permits read testing only; in that case do not attempt
  write, delete, or ownership-transfer operations, even to prove a
  read finding "would also work" for writes.

## Authorization & scope

Before any active step, record all of the following:

- Target: hosts, API base paths, applications, and features in scope.
- Scope: which object types, operations (read, create, update,
  delete, export, share), roles, and tenants may be tested.
- Permission: the written authorization, its owner, its expiry, and
  the permitted testing window.
- Test identities: at least two accounts you control (Account A and
  Account B), plus an unauthenticated session; note any role or
  tenant difference between them.
- Test objects: objects created by the test accounts for this work,
  with their identifiers recorded before testing begins.
- Data limits: proof uses test objects only. If a request unexpectedly
  returns a real user's data, stop, do not repeat or page further,
  and report immediately.
- Stop conditions: rate limiting, account lockout, production data
  appearing, or any effect on users outside the test accounts.

Rules that apply throughout:

- Authorized use only. No identifier is swapped, guessed, or
  enumerated before the gate above is recorded and complete.
- Never enumerate against production users' objects to build a sample.
  Enumeration technique is proven against the range containing your
  own test objects, at the smallest scale that proves the point.
- Write and delete proofs run only against objects owned by your own
  test accounts, created to be modified or deleted.
- Respect agreed request rates. Authorization flaws do not require
  volume; a handful of controlled requests proves them.
- Keep both accounts' credentials and session material separate and
  clearly labelled; a swapped-cookie accident invalidates evidence.

## Workflow

1. Phase 1 - Map object references.
   - Browse the application as Account A and record every request
     that carries an object identifier, in path, query, body, header,
     or cookie.
   - Note the identifier format for each object type: sequential,
     UUID, encoded, hashed, slug, filename, or composite.
   - List the operations available per object: view, edit, delete,
     download, export, share, duplicate, and admin actions.

2. Phase 2 - Create controlled test objects.
   - As Account A, create one or more objects of each type in scope
     and record their identifiers, content markers, and timestamps.
   - As Account B, do the same, with distinct content markers so the
     owner of any returned object is unambiguous.
   - Give each object a unique, recognizable title or value that can
     be searched for in responses.

3. Phase 3 - Establish baselines.
   - Record Account A accessing its own object (expected: success).
   - Record Account B accessing its own object (expected: success).
   - Record an unauthenticated request for the same object (expected:
     rejection or login redirect).
   - Record a request for a non-existent identifier (expected: a
     consistent not-found response). This is the comparison point for
     every later probe.

4. Phase 4 - Cross-account read test.
   - Replay Account A's own-object request using Account B's session,
     changing nothing else.
   - If B receives A's object content, cross-account read is proven.
   - Repeat in the opposite direction (A reading B's object) because
     checks are sometimes asymmetric.
   - Test read separately for detail views, downloads, exports, and
     API representations of the same object; they often differ.

5. Phase 5 - Cross-account write test (test objects only).
   - Using Account B's session, attempt a harmless modification to
     Account A's test object (for example, changing its test title).
   - Verify the change as Account A. A persisted change proves write
     IDOR; a success response without persistence is recorded as-is.
   - Attempt deletion only on a test object created for deletion, and
     only if delete is within the recorded scope.
   - Restore or note the final state of every test object touched.

6. Phase 6 - Enumeration characterization.
   - For sequential identifiers, request the neighbours of your own
     test object's ID (a small, agreed window) with the other
     account's session.
   - Determine whether responses distinguish existing-but-forbidden
     objects from non-existent ones by status, body, size, or timing.
   - Stop at characterization. Do not walk the full ID space, and do
     not collect other users' objects if the window reveals any;
     report the window and the signal instead.

7. Phase 7 - Variant and bypass testing.
   - Apply the encoding, method, parameter, and role variants in the
     Techniques section to any object type that initially resisted
     the plain swap.
   - Test horizontal access (same role, different user) and vertical
     access (lower role reaching higher-role objects) separately.
   - Test tenant boundaries in multi-tenant applications as their own
     case, with one test account in each tenant.

8. Phase 8 - Characterize impact and stop.
   - Classify each result per object type and operation: read, write,
     delete, ownership, enumeration, or no flaw found.
   - Note which check appears to be missing (ownership, tenant, role,
     or state) based on what succeeded and what failed.
   - Stop once proof is captured for each in-scope object type.

9. Phase 9 - Report and retest.
   - Write findings in Evidence -> Finding -> Path format, with the
     paired baseline and cross-account requests side by side.
   - After a fix, retest the same pairs: the correct behaviour is a
     uniform rejection (or uniform not-found) for every object the
     requester does not own, across all operations and variants.

## Techniques

### Direct identifier swap (the core test)

| Variant | How it differs | Signal of a flaw |
|---|---|---|
| Path ID swap | Replace the ID in the URL path | Other account's object returned |
| Query parameter swap | Replace an `id`-style query value | Same, via a less visible parameter |
| Body ID swap | Replace the ID in JSON, form, or XML body | Update or action lands on another's object |
| Header or cookie reference | Replace an object reference held outside the URL | Server trusts a client-stored reference |
| Filename swap | Change a document or download filename/key | Another user's file downloads |
| Composite key partial swap | Change one part of a tenant-plus-object key | Tenant check present, object check missing (or reverse) |

Notes:

- Change exactly one thing per request. A swap combined with a method
  or content-type change cannot be attributed cleanly.
- A 200 response is not proof by itself; proof is the other account's
  unique content marker in the response.
- A 403 on the detail view does not clear downloads, exports, or API
  representations of the same object. Test each representation.

### Enumeration

Enumeration establishes whether identifiers can be discovered at
scale, which turns a single-object flaw into a bulk exposure.

| Identifier type | Enumeration approach (bounded) | What to record |
|---|---|---|
| Sequential integers | Probe a small window around your own IDs | Hit rate and response differences |
| Date- or prefix-based keys | Vary the predictable part only | Which part carries the entropy |
| Short codes / reference numbers | Check length and charset from your own samples | Feasible search space, not a brute-force run |
| UUIDs | Do not guess; hunt for disclosure instead | Where the UUID leaks (see below) |
| Encoded IDs (base64, hex) | Decode your own ID, inspect structure, re-encode a neighbour | Whether encoding hides a sequential core |
| Hashed IDs | Check if the hash input is predictable from public data | Whether anyone can recompute another's ID |

Enumeration discipline:

- Prove predictability with your own objects and a minimal window.
  Feasibility plus one cross-account hit is a complete proof.
- Record response fingerprints for exists-forbidden, exists-owned,
  and non-existent IDs; a distinguishable fingerprint is itself an
  enumeration oracle even when content is not returned.
- Never run bulk collection against real users to "measure impact".
  Impact is extrapolated from the proven window and stated as such.

### Identifier disclosure hunting (for unguessable IDs)

When identifiers are not predictable, they are often disclosed.

| Source | What to look for |
|---|---|
| List and search endpoints | Other users' object IDs in results not meant for you |
| Shared links and invites | Object IDs or tokens in URLs others receive |
| Export and report files | Full ID columns for objects outside your account |
| Emails and notifications | IDs and direct object links |
| Public or cached pages | IDs embedded in HTML, JSON, or metadata |
| Referrer and analytics leakage | Object URLs passed to third parties |
| Error messages | IDs echoed from related objects (parent, owner, order) |
| API discovery responses | HATEOAS-style links to objects by ID |

A disclosed UUID plus a missing ownership check is a full IDOR, and
is reported as such - not downgraded because the ID was "hard to
guess" once a realistic disclosure path is shown.

### Authorization bypass variants

When the plain swap is blocked, check whether the block is consistent.

| Variant | Weakness it tests |
|---|---|
| HTTP method change (GET to POST, PUT, PATCH, DELETE) | Check implemented on one method only |
| Method override header or parameter | Framework routes to an unchecked handler |
| Parameter pollution (duplicate ID parameters) | Filter checks the first, handler uses the last |
| Array or JSON wrapper around the ID | Type juggling bypasses the ownership comparison |
| String vs numeric form (`id`, `id/`, trailing slash, `.json` suffix) | Route variants reach different code paths |
| Encoding the ID (URL, double URL, unicode) | Filter and handler decode differently |
| Adding the ID to a different parameter name | Handler falls back to an unchecked alias |
| Removing the ID entirely | Handler defaults to a global or first record |
| Case variation in slugs or keys | Case-sensitive check, case-insensitive lookup |
| Old API version of the same call | Legacy endpoint never received the check |
| GraphQL node query by global ID | Generic node resolver skips per-type authorization |
| Batch or bulk endpoint with an ID list | Bulk path checks the list owner, not each item |

Apply variants one at a time, against test objects, and record which
variant changed the outcome. A variant that works is evidence the
check lives in routing or filtering rather than in the data layer.

### Horizontal, vertical, and tenant escalation

| Axis | Test pair | Flaw meaning |
|---|---|---|
| Horizontal | User A object, User B session (same role) | Missing ownership check |
| Vertical | Admin-owned object, ordinary user session | Missing role check on the object |
| Tenant | Tenant 1 object, Tenant 2 session | Missing tenant isolation |
| State-based | Draft, archived, or paid object accessed out of state | Missing lifecycle/state check |
| Relationship-based | Sub-account or shared object beyond its shared scope | Sharing rules not enforced per object |
| Anonymous | Object URL with no session | Public-by-default or signed-URL misuse |

Keep the axes separate in the report. A single application commonly
passes one axis and fails another, and the fix differs per axis.

### Write, delete, and ownership operations

Reads get the attention, but state-changing IDOR is usually worse.

| Operation | Bounded proof with test objects |
|---|---|
| Update fields | Change the test title on the other account's test object, verify as owner |
| Attach / claim | Attach your test object to the other test account only if reversible |
| Change owner or assignee | Reassign between your two test accounts, then restore |
| Change visibility or sharing | Flip a test object private-to-shared and observe who can now reach it |
| Delete | Delete only an object created for deletion, verify as owner |
| Restore / undelete | Check whether restore paths re-check ownership |
| Payment or address linkage | Link only test payment placeholders or test addresses, never real instruments |

For every write proof, capture the owner's view before and after.
A success status code without a persisted, owner-visible change is
reported as attempted-but-not-confirmed, not as a confirmed flaw.

### Indirect and second-order references

Not every reference is a visible ID in the main request.

| Surface | Pattern to test |
|---|---|
| File download tokens | Token-to-file binding not tied to the requester |
| Signed URLs | Long-lived or reusable URLs functioning as bearer access |
| Export jobs | Job ID swapped to download another user's export file |
| Import / merge features | Merging or importing by ID pulls another user's object in |
| Duplicate / clone actions | Cloning by ID copies an object you cannot view |
| Notifications and webhooks | Object payloads delivered to endpoints you control for objects you do not own |
| Print, share, and embed views | Alternate renderings that skip the main view's check |
| Background job status pages | Job or report IDs readable across accounts |

Second-order cases are found by following an object through every
feature that touches it, not by watching the detail page alone.

### API-specific patterns

| Pattern | IDOR risk |
|---|---|
| REST collection vs item routes | Collection filtered by owner, item route unfiltered |
| Nested routes (`/users/{id}/orders/{id}`) | Parent ID checked, child ID not (or reverse) |
| GraphQL queries and mutations | Field-level checks missing behind a valid query |
| GraphQL batching | Authorization run once for a batch of mixed owners |
| WebSocket subscriptions | Channel subscribed by object ID without a check |
| gRPC or internal APIs exposed at the edge | Service assumes the gateway checked, gateway assumes the service did |
| Mobile API versions | Older contract retained without the newer checks |

For nested routes, test all four combinations of own/foreign parent
and own/foreign child; the mixed cases are where checks usually fail.

### Response analysis and oracles

When content is not returned, response differences still leak access.

| Oracle | Observation | What it proves |
|---|---|---|
| Status code split | 403 for existing foreign IDs, 404 for absent IDs | Which IDs exist (enumeration oracle) |
| Body or size split | Distinct error text or length per case | Same, with more detail |
| Timing split | Ownership check runs only for existing objects | Existence, weakly; use as supporting evidence |
| Redirect split | Foreign objects redirect to login or home, absent ones 404 | Existence plus inconsistent handling |
| Uniform not-found | Identical response for foreign and absent IDs | The hardened pattern; report as good practice |

Oracles matter because they convert a blocked IDOR into a reliable
enumeration channel, which belongs in the finding's impact even when
no object content was obtained.

## Tooling

Use ordinary, realistic tooling; no specialized local setup is assumed.

- Browser: two separate browser profiles or containers, one per test
  account, so sessions never mix; developer tools for request capture.
- Burp Suite via Burp MCP: intercept and replay paired requests,
  swap session material and identifiers systematically, and use
  Repeater and Comparer to diff baseline, cross-account, and
  not-found responses side by side.
- Terminal: `curl` with per-account session files for scripted,
  repeatable paired requests and small bounded enumeration windows.
- Spreadsheet or notes file: the test-object register (owner, object
  type, identifier, content marker) that all evidence refers back to.
- Local notes: a request log recording timestamp, account, object,
  variant, and outcome for every probe, kept as testing proceeds.

Tooling rules:

- Label every request with the account that sent it; unlabelled
  captures are not usable evidence.
- Automate only the bounded windows agreed in scope; manual paired
  requests are the default and are sufficient for most proofs.
- Never point an automated enumerator at the full identifier space
  of a live system.

## Evidence & reporting

Report every result in Evidence -> Finding -> Path format.

Evidence (raw, attributable):

- The paired requests: owner accessing its own object (baseline) and
  the other account accessing the same object (test), full request
  and response for both.
- The test-object register entry: owner, identifier, content marker.
- The not-found baseline for a non-existent identifier.
- For writes: the owner's view of the object before and after.
- For enumeration: the bounded window tested, the response
  fingerprints observed, and the hit that proves cross-account access.

Finding (interpretation):

- Object type, operation, and axis (horizontal, vertical, tenant).
- Whether the flaw is read, write, delete, ownership, or oracle-only.
- Which check appears missing, stated from observed behaviour.
- The identifier type and how it is obtained: predicted, enumerated,
  decoded, or disclosed (with the disclosure source).

Path (how the result was reached and what follows):

- The sequence from mapping to cross-account proof, step by step.
- Impact stated at the level proven: one test object read is proof
  of a class flaw; bulk impact is reasoned from enumeration
  feasibility, not from collected data.
- The remediation pointer (see Defence notes) and the retest pairs
  that should uniformly fail after the fix.

Severity guidance:

- Cross-account read of sensitive records is typically high.
- Cross-account write or delete is typically high to critical,
  depending on the object (billing, identity, and account objects
  weigh most).
- Oracle-only results are typically low to medium, raised when the
  identifier space is small and content flaws exist nearby.
- Unguessable identifiers with no disclosure path and no other flaw
  are informational, with the disclosure hunt documented.

Never claim bulk exposure you did not demonstrate, and never include
a real user's data in a report; if real data was unavoidably seen,
describe its type and stop there.

## Defence notes

For the report's remediation section and for retest criteria:

- Authorize every object access on the server, per request, by
  checking ownership, tenant, role, and state in the data layer -
  not in routing, filtering, or the client.
- Scope database queries by the requesting user or tenant so an
  unauthorized object is indistinguishable from a missing one.
- Return a uniform not-found response for objects the requester may
  not access, eliminating existence oracles.
- Treat unguessable identifiers as defence in depth only, never as
  the access control itself.
- Apply the same checks to every representation and operation:
  detail, download, export, print, share, API, batch, and background
  job outputs.
- Log and alert on repeated foreign-object rejections per account,
  which is the natural detection signal for enumeration attempts.
- Retest must cover all axes and variants in this skill, because a
  fix applied to the detail view alone routinely leaves exports,
  nested routes, and legacy versions exposed.

## Common mistakes

- Testing with one account only, so there is no foreign object to
  aim at and no owner view to verify writes against.
- Calling a 200 response a flaw without the other account's content
  marker in it.
- Clearing an object type after testing only its detail view, while
  its download, export, or API form stays unchecked.
- Enumerating the live identifier space and collecting real users'
  objects as "evidence".
- Proving writes on objects that were not created for the test.
- Mixing up the two accounts' sessions mid-test and reporting the
  resulting confusion as a finding.
- Treating a UUID as safe without hunting for where it is disclosed.
- Missing nested-route asymmetry: checking the parent ID carefully
  while the child object is wide open.
- Reporting an existence oracle as full data exposure, or full data
  exposure as a mere oracle - the two must be stated precisely.
- Forgetting unauthenticated and different-role baselines, so the
  report cannot show which check was actually missing.
- Stopping at the web UI and never testing the underlying API, where
  the interface's hiding of a button is the only "control".
- Leaving modified test objects unrestored and unrecorded at close.

## Self-check

- [ ] Target, scope, permission, test identities, test objects, data
      limits, and stop conditions were recorded before any swap.
- [ ] Two controlled accounts (plus an unauthenticated session) were
      used, with sessions kept separate and labelled.
- [ ] Every test object was created by a test account and registered
      with its owner, identifier, and content marker.
- [ ] Baselines were captured: own-object success, foreign-object
      test, and non-existent-object not-found.
- [ ] Read was tested per representation: detail, download, export,
      and API.
- [ ] Write and delete were proven only on disposable test objects,
      with owner before-and-after views captured.
- [ ] Enumeration was bounded to an agreed window around test IDs,
      and no real user's data was collected.
- [ ] Horizontal, vertical, tenant, and state axes were tested and
      reported separately.
- [ ] Bypass variants were applied one at a time and attributed.
- [ ] Findings are written as Evidence -> Finding -> Path, with
      paired requests attached.
- [ ] Impact claims match what was proven; bulk impact, if stated,
      is reasoned from feasibility, not harvested data.
- [ ] Test objects were restored or accounted for at close.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
