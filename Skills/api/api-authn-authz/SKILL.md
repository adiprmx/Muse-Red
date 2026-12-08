---
name: api-authn-authz
description: Test API authentication and authorization for BOLA, BFLA, broken token handling, and role-matrix failures using controlled accounts in authorized assessments.
---
# API Authentication & Authorization

Prove who the API believes you are, what it lets you do, and where that enforcement breaks — with controlled accounts only.

## Overview
Level: Operator

Authentication answers who is calling. Authorization answers what that
caller may see or do. APIs fail at both, and the failures differ.

Authentication failures include weak token validation, leaked or
long-lived credentials, broken session handling, and login flows that
can be confused or bypassed. Authorization failures include accessing
another user's objects (BOLA), invoking functions reserved for higher
roles (BFLA), and crossing tenant boundaries.

This skill provides a PoC-level, authorized-testing methodology built
around controlled test accounts, explicit role matrices, and pairwise
comparison. Every claim is proven by replaying the same request with
different identities and comparing the results.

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

Record target, scope, and permission BEFORE any active step.
Authorized use only. No exceptions, no implied permission.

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

Terminal discipline: script the pairwise replays so owner, peer, and
anonymous runs differ only in the credential, and log every request
count. Never point an automated sweep at real user IDs.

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

Never invent local paths for tools or extensions. Refer to tools by
name and role; obtain them only through approved, documented channels
for the engagement.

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

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
