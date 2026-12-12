---
name: offensive-idor
description: Test object-level authorization for IDOR flaws by enumerating references, swapping identities, and proving cross-account access on authorized targets.
---
# Insecure Direct Object References

Find object references the server trusts, then prove - with two controlled identities - whether authorization is actually checked per object.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** Unguessability is not authorization. A UUID that appears in a shared link, a search result, a log, an email, or another user's view is a known identifier, and a server that relies on its secrecy alone has no access control on that object.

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

> [!CAUTION]
> **Authorization gate.** Before any active step, record all of the following:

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

```mermaid
flowchart TD
    A["1 · Map object references"] --> B["2 · Create controlled test objects"] --> C["3 · Establish baselines"] --> D["4 · Cross-account read test"] --> E["5 · Cross-account write test (test objects only)"] --> F["6 · Enumeration characterization"] --> G["7 · Variant and bypass testing"] --> H["8 · Characterize impact and stop"] --> I["9 · Report and retest"]
```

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

> [!TIP]
> Use ordinary, realistic tooling; no specialized local setup is assumed.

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

> [!WARNING]
> Never claim bulk exposure you did not demonstrate, and never include a real user's data in a report; if real data was unavoidably seen, describe its type and stop there.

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

## Identifier taxonomy in depth

Not all identifiers fail the same way. Classify the identifier
before choosing a test strategy, because predictability, disclosure,
and enumeration are different problems with different proofs.

| Class | Typical form | Entropy source | Main risk |
|---|---|---|---|
| Sequential integer | `1042`, `1043` | None; order of creation | Trivial neighbour prediction |
| Timestamp-derived | Date plus counter, ticket numbers | Partially public data | Predictable window around a known value |
| Short reference code | 6-8 character booking or case codes | Small charset and length | Feasible search space if unchecked |
| UUID version 1 | Time- and node-based UUID | Clock and MAC-derived node field | Timestamp portion narrows creation time |
| UUID version 4 | Random UUID | Random generator | Not predictable, but often disclosed |
| UUID version 7 / ULID / KSUID | Time-ordered identifier | Leading timestamp segment | Creation order and approximate time leak |
| Hashed identifier | Hash of email, integer, or name | Deterministic input | Recomputable when the input is known |
| Encoded identifier | Base64, hex, or reversed integer | None; encoding is not encryption | Decodes to a predictable core value |
| Signed identifier | Identifier plus MAC or signature | Secret key | Safe only if verified on every route |
| Slug or filename | Human-readable name or file key | User-chosen or generated name | Guessable, reused, or listed elsewhere |
| Composite key | Tenant plus object, parent plus child | Mixed | One part checked, the other trusted |
| Indirect reference | Short-lived map token for a session | Server-side mapping table | Mapping reused, not expired, or not owner-bound |

### Sequential and predictable identifiers

- Sequential integers disclose volume and creation order as a side
  effect: the gap between two of your own test IDs, created minutes
  apart, approximates how many objects were created in between.
- Predictability is proven with your own objects. Create two test
  objects in sequence, record both IDs, and show that the second
  was derivable from the first without any disclosure channel.
- Neighbour probing is a characterization step, not a harvest. A
  small window around your own IDs establishes whether foreign
  objects in that window are reachable; the full range is never
  walked against a live system.

### UUID predictability realities

UUIDs are frequently treated as a complete defence. The reality
depends on the version and on disclosure, not on the label "UUID".

| Version | Structure | Predictability reality |
|---|---|---|
| v1 | Timestamp, clock sequence, node field | The timestamp is recoverable from the UUID itself, so an attacker learns when the object was created; the value is not a secret credential |
| v3 / v5 | Hash of a namespace and a name | Fully deterministic: anyone who knows the input name recomputes the same UUID |
| v4 | Random bits apart from version and variant fields | Not practically predictable when generated by a sound random source; the risk moves entirely to disclosure |
| v7 | Unix timestamp prefix plus random tail | Sortable by creation time by design; the time prefix is public information inside the identifier |
| Non-standard "UUID-like" strings | Home-grown random or hex strings | Often far weaker than they look: short random parts, seeded generators, or an encoded integer underneath |

Testing rules for UUIDs:

- Identify the version from the version nibble in a sample you own
  before making any claim about predictability.
- For v3 and v5, test recomputation: derive the UUID from a known
  input for your own test object and compare it with the real value.
- For v4, do not claim predictability. Hunt for disclosure instead:
  list responses, exports, shared links, error messages, logs
  exposed to users, and third-party referrers.
- For time-ordered identifiers, record what the timestamp segment
  reveals about your own objects and state that as an information
  disclosure, separate from any authorization flaw.

### Hashed and encoded references

Encoding and hashing are transformations, not authorization.

Worked example — encoded sequential core:

1. Account A owns an object referenced as `b3JkZXItMTA0Mg==`.
2. Decoding the value yields a readable string containing `1042`.
3. Account B re-encodes the neighbour value containing `1043` and
   submits it with B's own session.
4. If the server returns A's neighbouring object, the encoding hid
   nothing: the underlying identifier is sequential and the
   ownership check is missing. Both facts belong in the finding.

| Transformation | Test | Flaw signal |
|---|---|---|
| Base64 or base64url | Decode your own reference, inspect the plaintext structure | Plaintext is a sequential ID, email, or composite key |
| Hex encoding | Decode and compare with your known object ID | Hex form of the same predictable value |
| Reversal or rotation | Reverse your own value and check for a readable core | Obfuscation only, trivially undone |
| Unsalted hash of a public input | Hash your own email or ID and compare | Anyone can compute any user's reference |
| Salted or keyed hash (HMAC) | Try a tampered value and a value from the other account | Tampering accepted, or the other account's valid value accepted without an ownership check |
| Encrypted reference | Swap ciphertext between accounts; flip characters | Cross-account ciphertext accepted, or tampering not detected |

A keyed, verified token can be a sound design. The test is not
whether the value looks opaque, but whether the server verifies
integrity *and* authorization on every route that accepts it.

## Horizontal and vertical failures in depth

The two axes fail for different reasons and need different fixes,
so they are always tested and reported separately.

| Axis | Requester | Object owner | Missing check | Typical root cause |
|---|---|---|---|---|
| Horizontal | Ordinary user B | Ordinary user A | Ownership | Query fetches by ID alone |
| Vertical | Ordinary user | Administrator or system | Role on the object or action | Detail route checks login only, admin action assumed to be reached only from an admin UI |
| Cross-tenant | User in tenant 2 | Tenant 1 | Tenant scope | Tenant taken from a client-supplied header or parameter |
| Cross-role read | Support or read-only role | Another user's object | Operation-level role | Read allowed for a role, write inherits the same loose check |
| Ownership transfer | Ordinary user B | Ordinary user A | Owner verification on reassignment | Update handler accepts an `owner_id` field from the request body |

Worked example — vertical failure hidden behind a horizontal pass:

1. B cannot read A's ordinary order: the ownership check works.
2. B requests an administrator-generated object, such as an internal
   note, refund record, or audit export, by its identifier.
3. The request succeeds because that object type was only ever
   linked from an admin interface, and no role check was added to
   the handler itself.
4. Report this as a vertical failure on that object type only. Do
   not generalise it to the object types that passed.

Rules:

- A pass on one axis never clears the other axis.
- UI hiding is not a control. Every vertical test calls the
  underlying endpoint directly with the lower-role session.
- Role differences must be real test roles created for the work,
  not assumptions about what an admin object "probably" looks like.

## BOLA in REST and GraphQL contexts

Broken Object Level Authorization is the API form of IDOR and is
listed as the first entry in the OWASP API Security Top 10. The
underlying flaw is identical; the surfaces differ.

### REST patterns

| REST pattern | Where the check is often missing | Test focus |
|---|---|---|
| `GET /items/{id}` | Item route after a correctly filtered list route | Swap the ID on the item route only |
| `PUT` / `PATCH` / `DELETE /items/{id}` | Write handlers added after the read handler was secured | Repeat the read swap per method, on test objects |
| Nested `GET /users/{id}/orders/{id}` | Child lookup ignores the parent, or the reverse | All four own/foreign parent-child combinations |
| `POST /items/{id}/actions` | Action sub-resources such as share, duplicate, pay | Each action is its own authorization decision |
| Bulk `POST /items/bulk` with an ID list | List-level check instead of per-item check | Mixed list: one own ID and one foreign test ID |
| Export `GET /exports/{jobId}` | Job result treated as a bearer file | Swap the job ID across accounts |
| Versioned routes `/v1/...` vs `/v2/...` | Fix applied to the current version only | Replay the same swap against every live version |

REST testing notes:

- Record the HTTP status and body for the same foreign ID across
  every method. A method-by-method split is strong evidence the
  check lives in individual handlers rather than a shared layer.
- Check function-level authorization separately: a user may be
  allowed to call a function, yet not on another user's object.
  BOLA is about the object; broken function-level authorization is
  about the function. Findings should name the correct one.

### GraphQL patterns

GraphQL concentrates many object types behind one endpoint, which
changes where checks hide.

| GraphQL surface | Risk | Test focus |
|---|---|---|
| `node(id:)` or `nodes(ids:)` relay-style query | One generic resolver fetches any type by global ID | Request the other account's object through the generic node field, not only through the typed query |
| Typed query such as `order(id:)` | Resolver fetches by ID without owner scoping | Swap the ID argument with each account's session |
| Mutation with an object ID argument | Mutation trusts the supplied ID | Attempt a harmless field change on the other account's test object |
| Field-level access on a parent object | Parent is authorized, sensitive child fields are not | Request nested fields for a foreign parent ID |
| Aliases in one operation | One operation fetches many objects under different aliases | Mix own and foreign test IDs in a single operation and compare per-alias results |
| Batching and persisted queries | Authorization assumed to run once per operation | Place the foreign ID in the second and later positions, not only the first |
| Introspection and error messages | Schema and errors disclose type and field names and sometimes IDs | Use disclosed names only to target tests on your own test objects |
| Global ID encoding | Global IDs often encode type plus internal ID | Decode your own global ID; if it exposes a sequential internal ID, state that as identifier disclosure |

Worked example — GraphQL node resolver:

1. As Account A, query your own object through the typed field and
   through the generic node field. Record both responses.
2. As Account B, repeat both queries using A's object ID.
3. A common split result: the typed field rejects B, while the
   generic node field returns the object, because the generic
   resolver was built for flexibility and never received the
   per-type ownership check.
4. Report the resolver that failed, the type tested, and the paired
   responses. Retest after a fix must include the node field.

GraphQL-specific discipline:

- Test per type, not per endpoint. One endpoint can pass for one
  object type and fail for another.
- Errors differ per field in GraphQL: a partial response with one
  field nulled and another populated is itself evidence of
  inconsistent field-level checks. Capture the full response body.

## Mass-assignment interplay

Mass assignment (also called auto-binding or object injection)
becomes an IDOR-class problem when a client can set fields that
control ownership, tenancy, or visibility.

| Field a client should never set freely | Effect if accepted | Bounded test |
|---|---|---|
| `owner_id` / `user_id` | Object created or moved under another user | Create a test object naming the other test account, verify as that account |
| `tenant_id` / `org_id` | Object placed inside another tenant | Create or move a test object across your two test tenants |
| `role` / `is_admin` on a profile object | Privilege change through an object update | Attempt on your own test profile only; record acceptance or rejection |
| `parent_id` | Object attached under another user's parent object | Attach your test child to the other account's test parent |
| `status` / `state` | Lifecycle checks bypassed by setting a final state directly | Set a test object to an approved or paid state without the normal flow |
| `price`, `balance`, or quota fields on an order-like object | Financial integrity loss | Change only on your own test object, with test values |

Method:

1. Capture a legitimate create or update request for your own test
   object and list every field the client normally sends.
2. Add one extra ownership-relevant field per request, naming the
   other test account or tenant as the value.
3. Verify the result from the other account's view, not from the
   response code alone.
4. Distinguish three outcomes precisely: field ignored, field
   rejected with an error, or field accepted and persisted. Only
   the third is a finding.

Mass assignment and IDOR compound: a read IDOR discloses the
identifiers, and mass assignment lets an attacker reassign or
re-parent the objects. When both are present, report them as
separate findings with the compounding stated in each impact.

## Enumeration methodology and rate-limit realities

Enumeration proves scale. It must be methodical and bounded.

### Methodology

1. Establish the three fingerprints first, using your own objects:
   owned-exists, foreign-exists, and non-existent. Record status,
   body length, body content pattern, and redirect behaviour.
2. Confirm the fingerprint is stable by repeating each case a few
   times. A fingerprint that is not repeatable is not an oracle.
3. Probe the smallest window that demonstrates reachability around
   your own test IDs, at the rate agreed in scope.
4. Record hit rate inside that window only: how many window IDs
   existed, and how many of those were foreign and reachable.
5. Extrapolate in words, with the window size and hit rate stated.
   Never present an extrapolated total as a measured total.

### Rate-limit realities

| Observation during bounded probing | What it means | How to proceed |
|---|---|---|
| No throttling observed at the agreed test rate | Nothing yet about higher rates | Do not raise the rate to "find the limit" unless scope explicitly allows it |
| `429` with a `Retry-After` header | A limit exists and declares its terms | Honour the header, slow down, record the threshold as a defensive observation |
| `429` without guidance, or lockout warnings | Limit enforced aggressively | Stop probing that surface; lockout of test accounts is a stop condition |
| Throttling on one route only | Other representations may be unthrottled | Note the inconsistency as a defence gap; test other routes only at the agreed rate |
| CAPTCHA or step-up challenge appears | Bot controls engaged | Stop automated probing; continue with manual paired requests |
| Responses slow or error rates rise | Possible load effect on the service | Stop. Availability impact is out of scope for an authorization test |

Realities to state plainly in reports:

- Rate limiting slows enumeration; it does not fix a missing
  ownership check. A patient attacker working below a limit still
  reaches foreign objects when identifiers are predictable.
- Conversely, a missing rate limit is not itself an IDOR. It is a
  supporting factor that raises the impact of a proven flaw.
- Account lockout can be weaponised against real users on some
  designs; never trigger lockout behaviour near identifiers that
  are not your own test objects.

## Second-order IDOR in depth

A second-order IDOR stores a foreign identifier in one request and
acts on it later, in a different feature or process, where the
original requester's authorization is no longer re-checked.

| Pattern | First step (stores the reference) | Second step (acts without re-checking) |
|---|---|---|
| Saved export or report | Attacker supplies or swaps a filter or object ID in a saved report definition | Scheduled run generates the report with service-level access and delivers it |
| Import and merge | Import file or merge request names a foreign object ID | Background job merges or copies the foreign object into the attacker's account |
| Notification subscription | Subscription created for a foreign object ID | Change notifications for that object are delivered to the subscriber |
| Webhook registration | Webhook bound to a foreign object or tenant ID | Event payloads containing the object are sent to the attacker's endpoint |
| Support or admin tooling | User-supplied ID stored on a ticket or case | Staff tool or automation acts on the object with elevated privilege |
| Cached or shared rendering | Foreign object rendered into a shared cache, preview, or embed | Other viewers receive the rendered object without any check |
| Async job status | Job created under one account referencing a foreign object | Job output, downloadable by job ID, contains the foreign object |

Testing method:

1. Map features that accept an identifier now but produce output
   later: exports, imports, subscriptions, scheduled jobs, shares.
2. Supply the other test account's object ID at the storage step,
   using only IDs of objects created for this test.
3. Wait for or trigger the second step, then check whether the
   output reaches the requesting account.
4. Capture both steps as evidence. The storage request alone proves
   nothing; the delivered output is the proof.
5. Also test the reverse direction: whether the legitimate owner's
   later actions leak to the account that stored the reference.

Second-order findings are often missed by fixes that only patch
the synchronous detail route, so retest must replay both steps.

## Per-pattern testing matrices

Use these matrices to keep coverage complete and auditable. Every
row is run with test accounts and test objects only.

### Core matrix — run for every object type

| # | Case | Expected secure result |
|---|---|---|
| 1 | Owner reads own object | Success |
| 2 | Foreign user reads the same object | Uniform not-found or rejection |
| 3 | Unauthenticated request for the object | Rejection or login redirect |
| 4 | Owner updates own test object | Success, change persisted |
| 5 | Foreign user updates the same object | Rejection, no persisted change |
| 6 | Foreign user deletes a disposable test object | Rejection, object still present for the owner |
| 7 | Non-existent ID requested by any account | Same response shape as case 2 |
| 8 | Foreign ID requested via download, export, and API forms | Same result as case 2 on every representation |
| 9 | Foreign ID requested on every live API version | Same result as case 2 on every version |
| 10 | Foreign ID requested with method and encoding variants | Same result as case 2 for every variant |

### Nested and composite matrix

| Parent | Child | Expected secure result |
|---|---|---|
| Own | Own | Success |
| Own | Foreign | Rejection: the child check must hold even under a valid parent |
| Foreign | Own | Rejection: the parent check must hold even for an owned child |
| Foreign | Foreign | Rejection |
| Missing | Own | Rejection or not-found, never the child alone |

### Tenant and role matrix

| Requester context | Object context | Cases to run |
|---|---|---|
| User, tenant 1 | Object, tenant 1, same user | Read, update, delete on test objects |
| User, tenant 1 | Object, tenant 1, different user | Horizontal cases 2, 5, 6 |
| User, tenant 1 | Object, tenant 2 | All read and write cases; tenant taken from session, never from a client parameter |
| Lower role, same tenant | Admin-owned object | Read and each admin action attempted directly by API |
| Read-only role | Any object | Write cases must fail even when read succeeds |

Recording rule: a matrix cell is marked pass, fail, or not
applicable with a reason. Blank cells are unfinished testing, not
passes, and the report must say so.

## Defence patterns in depth

Remediation guidance to include in reports and to verify on retest.

### Per-object authorization checks

- Perform the check in the data layer, at fetch time, for every
  object: load the object scoped to the requester's identity,
  tenant, and permitted roles, rather than loading by ID and
  checking afterwards in presentation code.
- Prefer a scoped query pattern conceptually equivalent to
  "find this object where the ID matches and the owner is the
  current user (or the tenant is the current tenant and the role
  permits it)". An object outside the scope simply does not exist
  for that requester.
- Centralise the check in one policy or authorization layer per
  object type so detail, download, export, batch, GraphQL resolver,
  and background job paths all call the same decision.
- Deny by default: a new object type or a new route starts with no
  access until a policy grants it.
- Test the policy with automated authorization tests that replay
  the core matrix above for every object type on each release.

### Indirect reference maps

An indirect reference map replaces the real identifier with a
per-session or per-user token that the server translates back.

| Design point | Sound practice |
|---|---|
| Mapping scope | Map entries are bound to one user or session, never global |
| Token generation | Tokens are random and unguessable, generated server-side |
| Lifetime | Entries expire with the session or after a short, stated period |
| Coverage | Every route accepts the token, so the real ID never needs to reach the client |
| Failure behaviour | An unknown or foreign token returns the same uniform not-found as a missing object |

Limits to state honestly: an indirect map reduces identifier
exposure, but it is not a substitute for the per-object check. If
the underlying handler still fetches by the real ID without
authorization, any other route that leaks or accepts the real ID
reopens the flaw. Retest must probe both the token path and any
route that still accepts a raw identifier.

### Supporting defences

| Defence | What it does | What it does not do |
|---|---|---|
| Uniform not-found responses | Removes the existence oracle | Does not stop access where the check itself is missing |
| Unguessable identifiers | Raises the cost of guessing | Does not stop use of disclosed identifiers |
| Rate limiting and alerting | Slows and reveals enumeration | Does not fix the underlying authorization flaw |
| Allow-list binding on updates | Stops mass assignment of ownership fields | Does not check ownership on reads |
| Logging foreign-object rejections | Gives detection and investigation data | Is not a preventive control |
| Signed or encrypted references | Detects tampering with the reference | Does not prove the requester owns the referenced object |

The fix is complete only when the per-object check is present on
every operation and representation, the existence oracle is closed,
and the full testing matrices above pass on retest.

## Worked walkthrough

Local lab with two tester-owned accounts and one object each. The server
below is complete and runnable with the Python standard library only; it
ships in a deliberately vulnerable mode and a fixed mode so the same
requests prove the flaw and then prove the repair.

> [!CAUTION]
> Run this only on your own machine or an authorised test environment
> with test accounts. The request pattern is the finding; never replay
> it against objects belonging to real users.

### Step 1 - Start the lab server

```python
#!/usr/bin/env python3
"""IDOR lab: MODE=vuln skips the ownership check, MODE=fixed enforces it."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

MODE = os.environ.get("MODE", "vuln")
# Two tester-owned users, one invoice each. Tokens are lab constants.
USERS = {"token-alice": "alice", "token-bob": "bob"}
INVOICES = {1001: {"owner": "alice", "total": 42, "marker": "ALICE-LAB"},
            1002: {"owner": "bob", "total": 77, "marker": "BOB-LAB"}}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        user = USERS.get(self.headers.get("Authorization", "").removeprefix("Bearer "))
        if user is None:
            return self.reply(401, {"error": "unauthenticated"})
        if not self.path.startswith("/invoices/"):
            return self.reply(404, {"error": "not found"})
        try:
            invoice_id = int(self.path.rsplit("/", 1)[1])
        except ValueError:
            return self.reply(400, {"error": "bad id"})
        invoice = INVOICES.get(invoice_id)
        if invoice is None:
            return self.reply(404, {"error": "not found"})
        # The whole vulnerability is the absence of this check in vuln mode.
        if MODE == "fixed" and invoice["owner"] != user:
            return self.reply(404, {"error": "not found"})
        return self.reply(200, {"id": invoice_id, **invoice})

    def reply(self, status, body):
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    print(f"IDOR lab on http://127.0.0.1:8791 mode={MODE}")
    HTTPServer(("127.0.0.1", 8791), Handler).serve_forever()
```

```bash
MODE=vuln python3 idor_lab.py &
```

### Step 2 - Baseline, then the swap

```bash
# Baseline: Alice reads her own invoice. Expect 200 and ALICE-LAB.
curl -s -H "Authorization: Bearer token-alice" http://127.0.0.1:8791/invoices/1001
# The test: Alice requests Bob's invoice id. In vuln mode expect 200 and
# BOB-LAB, which is the IDOR. Record status and body verbatim.
curl -s -w "\n%{http_code}\n" -H "Authorization: Bearer token-alice" \
  http://127.0.0.1:8791/invoices/1002
# Controls: unauthenticated, and a non-existent id.
curl -s -w "\n%{http_code}\n" http://127.0.0.1:8791/invoices/1002
curl -s -w "\n%{http_code}\n" -H "Authorization: Bearer token-alice" \
  http://127.0.0.1:8791/invoices/9999
```

### Step 3 - Prove the fix with the identical requests

```bash
kill %1
MODE=fixed python3 idor_lab.py &
curl -s -H "Authorization: Bearer token-alice" http://127.0.0.1:8791/invoices/1001
curl -s -w "\n%{http_code}\n" -H "Authorization: Bearer token-alice" \
  http://127.0.0.1:8791/invoices/1002
kill %1
```

Fixed mode returns Alice's invoice normally and 404 for Bob's — the same
response as a non-existent id, so existence is not leaked. That pair of
transcripts is the complete finding and retest evidence.

### Step 4 - Generalise to the matrix

For a real application, repeat the swap for every object type and verb:
read, update, delete, export, share. Add a second tenant and a
lower-privileged role, swap identifiers in path, query, body, and
headers independently, and record the matrix cell by cell. One green
cell proves nothing about its neighbours.

| Request | Vuln mode | Fixed mode | Meaning |
|---|---|---|---|
| Alice -> invoice 1001 (own) | 200 ALICE-LAB | 200 ALICE-LAB | Baseline works |
| Alice -> invoice 1002 (Bob's) | 200 BOB-LAB | 404 | The IDOR, then its repair |
| No token -> invoice 1002 | 401 | 401 | Authentication still enforced |
| Alice -> invoice 9999 | 404 | 404 | No existence oracle in fixed mode |


## Sources & references

- OWASP Cheat Sheet Series, "Insecure Direct Object Reference
  Prevention":
  https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html
  — three ingredients, scoped-query fixes, identifier complexity as
  defence in depth only.
- OWASP API Security Top 10, "API1:2023 Broken Object Level
  Authorization":
  https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/
  — BOLA framing, exploitability, and API prevention.
- OWASP API Security Top 10, "API3:2023 Broken Object Property Level
  Authorization":
  https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization/
  — property-level sibling: excessive exposure and mass assignment.
- OWASP Web Security Testing Guide, "Testing for Insecure Direct Object
  References" (WSTG-ATHZ-04):
  https://wstg.owasp.org/latest/09-Authorization/04-Insecure_Direct_Object_References/
  — test objectives and multi-user method.
- OWASP Cheat Sheet Series, "GraphQL":
  https://cheatsheetseries.owasp.org/cheatsheets/GraphQL_Cheat_Sheet.html
  — node and edge authorization, IDOR through global object IDs.
- OWASP Cheat Sheet Series, "Multi-Tenant Application Security":
  https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html
  — tenant context, composite scoping, 404-versus-403 choices.
- OWASP Cheat Sheet Series, "Authorization Regression Testing":
  https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Regression_Testing_Cheat_Sheet.html
  — multi-user replay matrices for CI.
- MITRE CWE-639 Authorization Bypass Through User-Controlled Key — the
  weakness classification for IDOR and BOLA in reports.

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

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-idor - object authorization tester with two real sessions.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_idor.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py idor --help
```

Sinopsis: `usage: offensive_idor [-h] --url URL --token TOKEN --token2 TOKEN2 [--header HEADER] [--method METHOD] [--data DATA] [--range RANGE] [--values VALUES] [--min-len MIN_LEN] [--max-hits MAX_HITS] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py idor --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py idor --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | https://t/api/orders/FUZZ |
| `--token TOKEN` | — |
| `--token2 TOKEN2` | — |
| `--header HEADER` | — |
| `--method METHOD` | — |
| `--data DATA` | — |
| `--range RANGE` | 1-100 |
| `--values VALUES` | uuid1,uuid2 |
| `--min-len MIN_LEN` | — |
| `--max-hits MAX_HITS` | — |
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
