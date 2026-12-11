---
name: secure-code-review
description: Manual secure code review mapped to OWASP ASVS, with per-concern checklists for authentication, authorization, session, cryptography, input handling and logging, diff-focused review, and remediation writing; use for human-led review of owned code and changes.
---

# Secure Code Review

Conduct a human-led security review of source code and code changes — the layer that finds the authorization, business-logic, and design flaws automated scanners structurally miss.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

> **The principle:** Secure code review is the deliberate examination of source code by a person, aimed specifically at security: input handling, authentication, authorization, session management, cryptography, error handling, logging, and the business logic that ties them together. It differs from ordinary peer review in intent and in method. Ordinary review asks "does this work and is it maintainable"; security review asks "how does this fail under an attacker, and what does the attacker gain".

The OWASP Secure Code Review Cheat Sheet states the division of labor plainly:
manual review complements automated testing by focusing where human analysis
provides the most value — business-logic validation, complex security
implementations, and context-specific vulnerabilities. Scanners find patterns.
Reviewers find meaning: a missing ownership check looks like ordinary code to a
pattern matcher and like a breach to a reviewer who knows whose data the code
touches.

Two review shapes cover almost all real work:

| Shape | Scope | Typical triggers |
|---|---|---|
| Baseline review | A whole application, service, or component | New application, major release, legacy onboarding, compliance requirement, post-incident analysis |
| Diff-focused review | One change: a pull request, a commit range, a patch | Daily development flow, feature completion, security-sensitive change, fix verification |

Both shapes share one method — understand the system, map entry points and
trust boundaries, trace data, verify controls against a standard, report with
evidence — and differ in how widely that method is applied.

The standard this skill verifies against is OWASP ASVS 4.0.3, used as a
checklist of verifiable requirements rather than as inspiration:

| ASVS chapter | Review concern in this skill |
|---|---|
| V1 Architecture, Design and Threat Modeling | Security architecture, trust boundaries, threat model currency |
| V2 Authentication | Credential handling, login, recovery, MFA, anti-automation |
| V3 Session Management | Token generation, lifecycle, cookie attributes, invalidation |
| V4 Access Control | Server-side enforcement, deny by default, function- and object-level checks |
| V5 Validation, Sanitization and Encoding | Input validation, output encoding, injection prevention |
| V6 Stored Cryptography | Algorithms, key management, randomness, IV/nonce discipline |
| V7 Error Handling and Logging | Error disclosure, security event logging, log protection |
| V8 Data Protection | Sensitive data handling, caching, disclosure minimization |
| V9 Communications | TLS use, certificate validation |
| V10 Malicious Code | Code integrity, no hidden or time-triggered behavior in reviewed code |
| V11 Business Logic | Workflow integrity, state transitions, limits, race conditions |
| V12 Files and Resources | Upload handling, path safety, resource consumption |
| V13 API and Web Service | API authentication, schema validation, GraphQL limits, method discipline |
| V14 Configuration | Secure defaults, headers, dependency and build configuration |

ASVS levels set review depth: L1 is the floor for any application, L2 is the
default target for applications holding sensitive data, L3 applies to
high-value or safety-relevant systems. Record the target level in the review
record; a review without a stated level cannot be judged complete or incomplete.

Process anchoring comes from NIST SP 800-218 (SSDF) v1.1 practice PW.7:
PW.7.1 asks the organization to decide where human review and where tool
analysis applies; PW.7.2 requires performing the review against the
organization's secure coding standards and recording and triaging every issue
in the team's tracker. This skill is an implementation of PW.7.2 for the human
side of that decision.

Currency note, stated once and applied throughout: the OWASP Code Review Guide
v2 (2017) remains a useful methodology text, but its risk chapters track an old
OWASP Top 10 — use its method with current references (ASVS, the current CWE
Top 25). ASVS 5.0.0 (2025) restructures numbering; this skill cites 4.0.3 IDs
because most checklists, scanner mappings, and contracts still key to them.
Verify any cited ID against the version named in your review record — secondary
summaries disagree with each other on some sub-numbering, and the primary text
is the arbiter.

## When to use

| Situation | Review shape | Why human review is the right tool |
|---|---|---|
| Pull request touches authentication, session, authorization, crypto, file handling, or deserialization | Diff-focused, mandatory security reviewer | These are the areas scanners model worst and errors cost most |
| New public endpoint, new third-party integration, new data store | Diff-focused against the threat model | Trust boundaries moved; only a reviewer can judge the new boundary |
| Change to CI workflows, build scripts, infrastructure definitions | Diff-focused, treated as production code | Pipeline code executes with deployment credentials |
| Dependency addition or major upgrade | Diff-focused (provenance, install scripts, maintainer) plus automated SCA | Review judges trust; SCA judges known vulnerabilities |
| New application or major release | Baseline | Whole-system control verification against ASVS |
| Legacy system onboarding | Baseline, risk-tiered | First risk map must come from reading, not only scanning |
| Post-incident | Baseline over the affected component plus diff review of the fix | The fix and its siblings both need human judgment |
| Very large diff, generated code, first-time contributor | Escalated diff review: split the change or add a second reviewer | Review quality collapses silently on oversized diffs |

Do not substitute this skill for:

| Need | Use instead / in addition |
|---|---|
| Pattern coverage across millions of lines | SAST-led audit workflow; feed its triaged output into review |
| Proof that a suspected flaw is exploitable at runtime | Executable testing (SSDF PW.8): dynamic testing, targeted penetration testing |
| Dependency vulnerability inventory | SCA tooling, with review only for trust and provenance questions |
| A rubber-stamp approval | Nothing in this skill authorizes approving code that was not read |

Trigger phrases:

- "Review this pull request for security issues."
- "Do a secure code review of the auth service."
- "Check this diff — it changes how we handle uploads / sessions / payments."
- "Map this application against ASVS L2 and tell us the gaps."
- "Review the fix for the IDOR we found last month."

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Human review reads the organization's most sensitive asset — its source code —
> and produces findings that are themselves sensitive. The gate below comes
> before any reading beyond what is needed to scope the request.

### Authorization gate

Record before the review starts:

| Field | What to record |
|---|---|
| Target | Repository, component, or change set (pull request / commit range) under review |
| Scope | In-scope paths and concerns; explicit exclusions (generated code, vendored code, out-of-scope services) |
| Permission | Code owner authorization or engagement reference; for a change review, the team's review mandate |
| ASVS target | Level (L1 / L2 / L3) and any chapters explicitly in or out of scope |
| Handling | Where findings are recorded; who may see them; excerpt and redaction rules |
| Timebox and depth | Agreed depth per area so that uncovered areas are a recorded decision |

Standing rules:

- Review only code the owner owns or is engaged to assess. Being able to read a
  repository is not the same as being engaged to audit it for someone else.
- Keep findings inside the agreed reporting route. A critical finding is
  escalated through that route, not broadcast for effect.
- Secrets, credentials, and personal data encountered in code or comments are
  handled as incidents: note type and location, route rotation or removal to
  the owner, never copy values into findings, tickets, or messages.
- Review comments attack code, never people. Assume the author had context you
  may lack; ask before concluding where intent is unclear.
- If scope or permission is unclear, pause the review and resolve the gate.
  Scoping questions are cheap; unauthorized review is not.

### Review record template

```text
SECURE CODE REVIEW RECORD
Target:          <repo / component / PR or commit range>
Reviewer(s):     <names / roles>
Authorized by:   <owner / engagement reference / date>
ASVS target:     <level and chapters>
In scope:        <paths and concerns>
Out of scope:    <paths and concerns, with reason>
Threat notes:    <assets, entry points, boundaries considered>
Tools consulted: <SAST output reviewed, if any, with versions>
Findings filed:  <tracker references>
Coverage limits: <what was not read and why>
```

## Workflow

```mermaid
flowchart LR
    A["1 · Prepare"] --> B["2 · Map entry points, trust boundaries, and controls"] --> C["3 · Baseline review sequence"] --> D["4 · Diff-focused review sequence"] --> E["5 · Blast radius and sibling check"] --> F["6 · Verify candidate findings before reporting"] --> G["7 · Report and follow through"]
```

### Phase 1 — Prepare

1. Complete the authorization gate and open the review record.
2. Gather context before code: architecture notes, threat model, previous
   findings and incident history, security requirements, the ASVS target level.
3. Inventory the stack from build manifests (`package.json`, `pom.xml`,
   `pyproject.toml`, `go.mod`, `*.csproj`, `Gemfile`, `composer.json`) so
   framework-specific behavior can be judged correctly.
4. For a baseline review, map the complete boundary: every entry point, every
   data store, every outbound integration.
5. For a diff review, list changed files first and classify each by risk before
   reading any of them in depth (Phase 4 gives the classification table).

### Phase 2 — Map entry points, trust boundaries, and controls

1. Enumerate entry points: routes and handlers, GraphQL resolvers, queue
   consumers, scheduled jobs, file upload handlers, webhook receivers, CLI
   commands, deserialization endpoints.
2. Mark trust boundaries: internet to edge, edge to service, service to data
   store, service to third party, tenant to tenant, user to admin plane.
3. Locate the central controls: authentication filter or middleware,
   authorization enforcement point, input validation layer, output encoding
   defaults, session management, secret loading, logging setup.
4. Note where enforcement is centralized and where it is per-handler. Per-handler
   enforcement is where omissions live; the review will enumerate handlers
   against checks.
5. Apply STRIDE per boundary as a prompt: for Spoofing, Tampering, Repudiation,
   Information disclosure, Denial of service, and Elevation of privilege, name
   the expected control and where it should appear in code.

Exit artifact: entry-point and boundary map with control locations.

### Phase 3 — Baseline review sequence

For a whole-system review, work in this order (following the OWASP Secure Code
Review Cheat Sheet process):

1. Architecture review: look for security anti-patterns — client-side-only
   enforcement, shared god-accounts to data stores, secrets in configuration,
   trust of internal network position alone.
2. Entry point analysis: for each entry point, what input arrives, how is it
   validated, who must be authenticated to reach it.
3. Authentication and authorization verification: work the dedicated checklists
   in Techniques end to end.
4. Data flow tracing: follow sensitive and attacker-controlled data from source
   to sink on the high-risk paths; verify a control exists at each boundary.
5. Business logic analysis: state machines, limits, race conditions, workflow
   bypass (Techniques, business-logic checklist).
6. Cryptographic implementation review: algorithms, modes, keys, randomness,
   storage (Techniques, cryptography checklist).
7. Error handling and logging verification: disclosure, completeness, protection
   (Techniques, logging checklist).
8. Configuration and deployment review: defaults, headers, TLS, debug surfaces,
   dependency state.

### Phase 4 — Diff-focused review sequence

For a change review, work in this order:

1. Read the change description and linked issue first; review the change the
   author intended, then look for the change they actually made.
2. Classify every changed file by risk:

| Risk | Triggers | Depth |
|---|---|---|
| High | Authentication, session, authorization, cryptography, input parsing, deserialization, file upload, value transfer, removal of any existing check | Line-by-line security read; blast-radius check (Phase 5) |
| Medium | Business logic, state changes, new public API surface, new integration | Focused read of changed logic and its callers |
| Low | Comments, tests only, presentation-only changes, logging wording | Skim; confirm the classification is honest (a "logging change" that alters what is logged is not low) |

3. Check removed code with special care: a deleted validation, a relaxed
   comparison, a widened permission, a dropped encoding call. Use version-control
   history (`git blame`, `git log` on the file) to learn why the removed control
   existed — differential-review practice from practitioner teams (notably Trail
   of Bits' published methodology) treats removed protections as the highest-signal
   part of a diff, because regressions usually arrive as deletions.
4. Identify new attack surface: new routes, new parameters, new file types, new
   outbound calls, new deserialization, new template rendering.
5. Verify security at modified trust boundaries: does the change move data
   across a boundary with weaker controls than the old path.
6. Check new integrations: what does the third party receive, what is trusted
   from its responses, how are its credentials stored.
7. Confirm no regression in existing controls: run or inspect the tests that
   cover the changed control; a control without a test is a future regression.
8. State coverage honestly in the review record: files read in depth, files
   skimmed, areas not covered.

### Phase 5 — Blast radius and sibling check

A change rarely affects only the lines it touches.

1. Find callers of changed functions, especially changed shared helpers,
   validators, and authorization utilities.
2. If a validator's behavior changed, enumerate everything it validates.
3. If a data model changed, check serialization, logging, export, and cache
   paths for new disclosure of the added field.
4. If a check was removed as "redundant", find the path that relied on it being
   the only check.
5. Search for sibling implementations of the same logic (the same endpoint
   pattern in another service, the twin export path) and note inconsistencies —
   in practitioner audit experience, the inconsistency between two paths that
   should behave identically is frequently the finding.

### Phase 6 — Verify candidate findings before reporting

A pattern match is not a vulnerability. Before any candidate becomes a finding,
confirm all four:

| # | Confirmation | How |
|---|---|---|
| 1 | The input is actually attacker-controlled | Trace to a real entry point: request data, header, cookie, upload, webhook, queue message, third-party response |
| 2 | The sink or decision is reachable with that input | Follow the call path; check routing, feature flags, and preconditions |
| 3 | No intervening control already mitigates it | Read the validation, encoding, parameterization, framework default, or authorization check on the path — in code, not by assumption |
| 4 | The impact is real in this system | Name the asset, the attacker gain, and the affected users or tenants |

If a confirmation fails, the candidate is not a finding. Record it as a
dismissed candidate with the reason when it was plausible enough to check;
that record is what stops the next reviewer re-raising it.

### Phase 7 — Report and follow through

1. Write findings in the Evidence -> Finding -> Path structure (see the
   reporting section), ordered by severity.
2. File every finding in the team tracker (SSDF PW.7.2); a review comment that
   exists only in chat is not a record.
3. Agree disposition with the owner: fix now, fix by date, accept with expiry,
   or dispute with evidence.
4. Review the fix as a new diff review (Phase 4), including the regression test.
5. Close the review record: coverage, findings, dispositions, and lessons that
   should become checklist or tooling changes.

## Techniques

### Data-flow tracing by hand

The core manual technique. For each high-risk path:

1. Identify sources: user input, uploads, API and webhook payloads, queue
   messages, database reads of less-trusted data, deserialized objects.
2. Follow processing: validation, transformation, storage, caching, re-reading.
3. Identify sinks: query execution, command execution, rendering, file writes,
   outbound requests, authorization decisions, log writes.
4. At each trust-boundary crossing, name the control and verify it in code.
5. Classify the data: public, internal, personal, credential, payment. Confirm
   protection matches classification at rest, in transit, and in logs.

Two directions, both used:

| Direction | Start | Best for |
|---|---|---|
| Top-down (entry-point driven) | Routes and handlers | Coverage questions: "is every entry point protected" |
| Bottom-up (sink driven) | Dangerous calls found by search or SAST | Exploitability questions: "can anything untrusted reach this" |

### Pattern searching that supports reading (not replaces it)

Use text search to build the reading list:

| Search target | What it locates |
|---|---|
| Route and handler registrations for the framework in use | The endpoint inventory for the authorization diff |
| Dangerous API names per language (SQL builders, exec calls, deserializers, template renderers) | Bottom-up starting points |
| Encoding and escaping opt-outs (`|safe`, `v-html`, `dangerouslySetInnerHTML`, raw-HTML helpers, ORM raw methods) | Framework escape hatches — in practitioner experience most injection findings live where code opted out of the framework default |
| Authorization annotations, decorators, and middleware names | Where checks exist — and, by diff against the inventory, where they do not |
| Secret-shaped strings and key-loading code | Hardcoded credential candidates (CWE-798) |
| Logging calls near authentication and payment code | Both missing-event and over-logging candidates |
| TODO / FIXME / "temporary" comments near security controls | Known-deferred controls that shipped |

### Authentication checklist (ASVS V2)

| # | Check | ASVS 4.0.3 anchor | Fail signal in code |
|---|---|---|---|
| A1 | Password length and character policy matches ASVS: at least 12 characters required at L2 (V2.1.1 states a minimum of 12), long passphrases permitted, paste not blocked | V2.1.1, V2.1.2, V2.1.5 area | Client-side-only length check; maximum length set very low; paste disabled |
| A2 | Breached-password screening on set and change | V2.1.7 | Any password accepted, including known-compromised ones |
| A3 | Password storage uses Argon2id, bcrypt, scrypt, or PBKDF2 with sound parameters | V2.4.1 | MD5/SHA family fast hash, reversible encryption, or plaintext anywhere on the path (CWE-256 / CWE-916) |
| A4 | Login and recovery responses do not enumerate accounts | V2.2.1 area | Distinct errors or timing for "no such user" vs "wrong password" |
| A5 | Anti-automation on login, registration, and recovery: rate limiting, lockout or equivalent throttling that does not enable trivial denial of service against victims | V2.2.3 | Unlimited attempts; hard lockout an attacker can trigger against any account |
| A6 | Credential recovery uses random, single-use, time-limited tokens delivered out of band; recovery does not reveal security answers or hints | V2.5.x | Predictable tokens, tokens that never expire, recovery by answering public facts (CWE-640) |
| A7 | Password change requires the current credential and invalidates other sessions appropriately | V2.5.x / V3 area | Change by session alone; old sessions survive a compromise-driven reset |
| A8 | MFA is available and enforced where policy requires; MFA enrollment and reset are as strong as login | V2.2.1, V2.8.x | MFA resettable through the same single factor it protects |
| A9 | No hardcoded, default, or shared credentials; service credentials are per-service and least-privilege | CWE-798, V2.10.x area (service authentication) | Credential literals, committed config secrets, one shared key for all callers |
| A10 | Authentication decisions happen server-side on every protected path, including API, websocket, and background-job entry points | V2 / V4.1.1 | A parallel entry point (mobile API, internal route) skips the login filter |

### Authorization checklist (ASVS V4)

| # | Check | ASVS 4.0.3 anchor | Fail signal in code |
|---|---|---|---|
| Z1 | Enforcement on a trusted server-side layer for every function | V4.1.1 | Check present in UI, absent or optional in API |
| Z2 | Deny by default: unmapped or new functionality is inaccessible until explicitly granted | V4.1.3 | Router default allows; new endpoint ships open |
| Z3 | Least privilege: roles and scopes grant the minimum needed | V4.1.1 | Broad roles reused for convenience; admin scope on routine tokens |
| Z4 | Function-level checks on every privileged operation, not only on page load | V4.2.1 | Direct call to the admin operation succeeds for a normal user (CWE-862) |
| Z5 | Object-level checks: every access to a record verifies the caller may access that record | V4.2.2 area | Fetch by client-supplied ID with no ownership or tenant constraint (CWE-639, IDOR) |
| Z6 | Tenant isolation enforced in the data layer, with tenant identity from server-side session context | V4.1.x | Tenant ID taken from request body or header and trusted |
| Z7 | Authorization fails securely: errors and exceptions deny | V4.1.5 | Catch block that proceeds; check returning allow on null |
| Z8 | Role and privilege changes are themselves authorized, logged, and not self-grantable below the required level | V4.2.x | User updates own role field through a general profile-update endpoint (mass assignment, CWE-915) |
| Z9 | Directory and file access follows the same checks as record access | V4.2.x / V12 | Download endpoint checks login but not ownership |
| Z10 | Authorization logic is centralized or consistently applied; per-handler copies are inventoried | V1.4.1 / V4.1.1 | Divergent hand-rolled checks with different semantics per handler |

### Session management checklist (ASVS V3)

| # | Check | ASVS 4.0.3 anchor | Fail signal in code |
|---|---|---|---|
| S1 | Session identifiers are generated by a CSPRNG with at least 128 bits of entropy (OWASP session guidance; ASVS V3.2.1 addresses token generation properties — verify exact wording in the cited version) | V3.2.1 | `Math.random`, time-based, or sequential identifiers; short tokens |
| S2 | A new session identifier is issued on authentication and on privilege change; the old one is invalidated (fixation resistance) | V3.2.1 area | Pre-login session ID survives login unchanged (CWE-384) |
| S3 | Session cookies carry `Secure`, `HttpOnly`, and a restrictive `SameSite`; cookie scope is minimal | V3.4.x | Missing attributes; wildcard domain cookies for session tokens |
| S4 | Logout invalidates the session server-side | V3.3.1 | Logout only clears the client cookie (CWE-613) |
| S5 | Idle and absolute timeouts are enforced server-side and fit the data sensitivity | V3.3.x | Sessions valid indefinitely; timeout only in client code |
| S6 | Tokens are never exposed in URLs, referrers, or logs | V3.1.x area | Session ID as a query parameter; token printed in debug logs |
| S7 | Sensitive operations require re-authentication or step-up | V3 / V2.8 area | Password change, payout-detail change, or MFA reset on a stale session alone |
| S8 | Concurrent session handling matches policy; session creation is auditable | V3.3.x area | Unlimited silent sessions per account with no visibility |

### Input handling and output checklist (ASVS V5)

| # | Check | ASVS 4.0.3 anchor | Fail signal in code |
|---|---|---|---|
| I1 | All untrusted input is validated server-side against an allowlist shape: type, length, range, format | V5.1.x | Validation only in the browser; negative or oversized values flow through |
| I2 | SQL and NoSQL queries are parameterized; identifiers that cannot be bound are allowlisted | V5.3.4 area (SQL injection control) | String-built queries (CWE-89); request objects merged directly into NoSQL queries (CWE-943) |
| I3 | Output is encoded for its context (HTML, attribute, script, URL, CSS) or rendered through auto-escaping templates | V5.3.3 area | Escaping opt-outs on influenced data (CWE-79) |
| I4 | OS commands are executed without a shell, with argument arrays and allowlisted programs | V5.3.x area | Shell string built from input (CWE-78) |
| I5 | File paths from input are canonicalized and contained under an intended base | V5 / V12 | Join-and-open with no containment check (CWE-22) |
| I6 | Deserialization accepts only data-only formats with schema checks, or strictly typed formats with allowlists | V5 / CWE-502 | Native deserializers on untrusted bytes; YAML loaded with unsafe loaders; XML parsed with DTDs enabled (CWE-611) |
| I7 | Server-side request forgery surface is controlled: outbound URLs validated, schemes and hosts allowlisted, redirects re-validated | CWE-918 | Fetch of a user-supplied URL by a general-purpose helper |
| I8 | Mass assignment is prevented: binders accept explicit field allowlists | CWE-915 | Whole request body bound to a model including role, balance, or owner fields |
| I9 | Uploads are validated by content, size-limited, stored outside executable paths, and served safely | V12.1.x area | Extension-only checks; uploads served from the application origin with active content types |
| I10 | Length, count, and rate limits exist on expensive inputs (parsing, search, export) | V5 / V11 | Unbounded result sets, archive bombs, parser exhaustion (CWE-400) |

### Cryptography checklist (ASVS V6)

| # | Check | ASVS 4.0.3 anchor | Fail signal in code |
|---|---|---|---|
| C1 | No custom cryptographic constructions; vetted libraries only | V6.2.1 area (approved algorithms and no home-grown crypto in ASVS intent) | Hand-rolled ciphers, custom MAC-then-encrypt assemblies, invented token formats |
| C2 | Only approved algorithms and modes: authenticated encryption (for example AES-GCM) for confidentiality plus integrity; SHA-256 or stronger for integrity hashes | V6.2.x | DES, RC4, ECB mode, MD5/SHA-1 for security purposes (CWE-327) |
| C3 | Password hashing is not general hashing (see A3) | V2.4.1 | SHA-256 presented as password storage |
| C4 | Randomness for tokens, keys, nonces, and salts comes from a CSPRNG | V6.2.x / CWE-338 | `Math.random`, language default PRNGs, time-seeded randomness for security values |
| C5 | Keys are generated, stored, and rotated through a key-management mechanism, separate from the data they protect; no keys in source | V6 / CWE-321, CWE-798 | Key literals, keys beside ciphertext in the same store with the same access |
| C6 | IVs and nonces follow the mode's rule: unpredictable where required, never reused with the same key in GCM | V6.2.x | Static IV, counter reset per process with a persisted key |
| C7 | Comparisons of secrets and MACs are constant-time where the platform provides it | CWE-208 area | Early-exit string equality on tokens in network-reachable code |
| C8 | Certificate and hostname validation is never disabled in TLS clients | V9.1.3 area | "Accept all certificates" callbacks, verification flags turned off (CWE-295) |
| C9 | Tokens (reset, verification, API) are stored hashed where compromise of the store should not equal compromise of the token | V2.5 / V6 area | Raw reset tokens in the database |

### Error handling and logging checklist (ASVS V7)

| # | Check | ASVS 4.0.3 anchor | Fail signal in code |
|---|---|---|---|
| L1 | Errors shown to users are generic; stack traces, query text, and internal paths stay server-side | V7.4.x area | Exception text returned in API responses (CWE-209) |
| L2 | Security events are logged: login success and failure, authorization denials, password and MFA changes, privilege changes, sensitive operations | V7.1.x area | No record of failed logins or denied access (CWE-778) |
| L3 | Logs never contain passwords, session tokens, full payment data, or unnecessary personal data | V7.1.x area / V8 | Credential or token values in log statements (CWE-532) |
| L4 | User-controlled data in logs is neutralized against line and format injection | CWE-117 | Raw usernames or IDs written into plain-text log lines |
| L5 | Logs are protected: access-controlled, append-resistant, and time-synchronized enough to reconstruct events | V7.2.x / V7.3.x area | Application-writable log store with no integrity or access control |
| L6 | Error handling fails securely: a failed check or crashed dependency denies the operation | V7 / V4.1.5 | Catch-all that continues the transaction |
| L7 | Audit records answer who, what, when, and outcome for sensitive actions | V7.1.x area | "Something happened" entries with no actor or target |

### Business logic checklist (ASVS V11)

| # | Check | Fail signal in code |
|---|---|---|
| B1 | Multi-step workflows enforce step order server-side; later steps cannot be invoked directly to skip verification, payment, or approval | Final-step endpoint callable in isolation |
| B2 | State transitions are validated against the current state (no paying a refunded order, no approving twice) | Transition handler trusts a client-supplied status |
| B3 | Monetary and quota values are computed server-side from trusted data | Price, discount, or credit taken from the request |
| B4 | Check-then-act sequences on shared state are atomic or locked | Balance read, compared, then written in separate steps (CWE-362 race condition) |
| B5 | Idempotency exists where retries are expected (payments, orders, webhooks) | Duplicate webhook deliveries duplicate effects |
| B6 | Limits are enforced: per-user rates, attempt counts, export sizes, sequence quotas | Feature works unbounded for a scripted caller (CWE-770 / CWE-400) |
| B7 | Negative and boundary values are handled: zero, negative quantities, maximum lengths, currency rounding | Negative quantity reduces a total; rounding favors the caller systematically |
| B8 | Time-based logic uses server time and tolerates clock and timezone edges | Client-supplied timestamps trusted for expiry or ordering |

### API and configuration checklist (ASVS V13 / V14)

| # | Check | Fail signal in code |
|---|---|---|
| P1 | Every API endpoint requires the same authentication and authorization discipline as the web surface | "Internal" API reachable without checks |
| P2 | Request schemas are validated for APIs (types, required fields, unknown-field policy), including GraphQL depth and complexity limits where GraphQL is used | Resolver trusts raw variables; unbounded nested queries |
| P3 | HTTP method and content-type discipline is enforced; state changes are not possible via safe methods | Deletion via GET; CSRF exposure on cookie-authenticated state changes (CWE-352) |
| P4 | Security headers and CORS reflect intent: CORS allowlists name origins; wildcard CORS never combines with credentials | Reflected Origin with credentials allowed |
| P5 | Debug modes, sample apps, and development endpoints are absent or gated in production configuration | Debug flag reachable in the production profile |
| P6 | Dependencies are inventoried and free of known vulnerabilities at review time; lockfiles are respected in builds | Floating versions in production builds; unmaintained security-critical library |
| P7 | Secrets come from a managed store at runtime; configuration files in version control contain no live secrets | Live credentials in committed configuration (CWE-798) |

### Review hotspots ranked by historical yield

These are prompts for attention, not statistics. Practitioner literature and
post-incident write-ups repeatedly surface the same areas; treat any numeric
yield claim from a blog as unproven unless it publishes its method.

| Hotspot | Why it yields findings |
|---|---|
| Password reset and account recovery | Combines token generation, expiry, enumeration, and session invalidation in one flow |
| Export, report, and download twins of view endpoints | Authorization is commonly implemented on the view and forgotten on the twin |
| Admin functionality reachable from user routes | Function-level checks are the most commonly omitted control |
| File upload end-to-end (receive, store, serve) | Three boundaries, three chances to lose the control |
| Webhook receivers | Signature verification omitted, replayed, or checked after processing |
| Multi-tenant queries | One missing constraint is a cross-tenant breach |
| Serialization boundaries (DTO mapping, log shaping, cache entries) | New fields leak by default when mapping is implicit |
| Feature-flagged and beta paths | Reviewed less, reachable more often than assumed |

### Severity calibration for review findings

Severity is a judgment the reviewer owns and must be able to defend with the
four confirmations from Phase 6.

| Severity | Calibration |
|---|---|
| Critical | Unauthenticated or low-privilege attacker reaches credentials, payment data, cross-tenant data, or code execution through a default path |
| High | Authenticated attacker crosses a function- or object-level boundary, or a sensitive flow (recovery, session) is reliably bypassable |
| Medium | Exploitation needs meaningful preconditions, chaining, or affects limited data; or a defence-in-depth control is missing where a primary control exists |
| Low | Hardening gaps with no demonstrated path to impact in this system (weak header, verbose error on a non-sensitive path) — still recorded, never inflated |

Do not borrow severity from a scanner label or from the CWE entry. The same
CWE-639 instance is critical on a banking record and low on a public nickname
field; the system decides.

### Remediation writing

A finding the developer cannot act on will not be fixed. Every remediation
follows this shape:

| Element | Standard |
|---|---|
| What to change | The specific code location and the control to add, replace, or remove |
| Why there | Why the fix belongs at that layer (for example, authorization in the data layer so all callers inherit it) |
| Safe pattern | A short example in the codebase's own framework idiom, using its existing helpers where they exist |
| What not to do | The tempting wrong fix, named (for example, "do not fix this by hiding the button") |
| Test | The regression test that fails before and passes after, including the ordinary legitimate case that must keep working |
| Scope of fix | Whether siblings must change too, with the search that finds them |

Tone rules: describe the defect and its effect, not the author. "This handler
returns any record by ID without an ownership check, so any signed-in user can
read another user's invoices" is a finding. Anything about carelessness is not.

### Reviewer and developer workflow

| Practice | Detail |
|---|---|
| Reviewer assignment | Security-sensitive changes route to a trained reviewer or security champion via ownership rules (for example a CODEOWNERS-style mapping for auth, crypto, and pipeline paths) |
| Pull-request template | A short security section in the template: does the change touch authentication, authorization, crypto, input parsing, file handling, or a new integration; what testing was done. The template prompts; it does not replace reading |
| Comment taxonomy | Label comments so authors can triage: blocking security issue, question, suggestion, nit. Never bury a blocking issue among nits |
| Response expectations | Authors respond to every security comment with a fix, a test, or a reasoned disagreement; reviewers re-review the fix diff, not the whole change |
| Disagreement path | Escalate to a named security decision-maker with the four confirmations written down; the decision and its owner are recorded in the tracker |
| Metrics that help | Time-to-review for security-flagged changes, findings by category over time, regression rate of previously fixed classes. Metrics that count comments or approvals measure theater, not review |
| Knowledge loop | Recurring finding classes become checklist items, secure-coding guidance, or scanner rules — in that order of preference for logic flaws, tooling for pattern flaws |

### Language and framework review notes

Per-language danger points the reviewer greps for first, then reads in context.
Every entry below is a documented API behavior or a CWE-anchored pattern.

| Stack | Read first | Recurring defect |
|---|---|---|
| Python / Django / Flask | ORM raw methods, `render_template_string`, `pickle` and `yaml.load` call sites, `subprocess` with `shell=True` | Assuming the ORM protects raw queries too; Django auto-escaping lost when templates are marked safe |
| Java / Spring | Security filter chain order, `@PreAuthorize` coverage per controller, JPA query construction, Jackson polymorphic typing settings | Authorization annotation present on the page controller, absent on the REST twin |
| JavaScript / Express / Nest | Middleware order (authentication before authorization before handlers), template escaping defaults, `child_process` usage, object-merge utilities | Middleware mounted after routes; prototype pollution through deep merge of request bodies (CWE-1321) |
| React / Vue / Angular front ends | Escaping opt-outs, token storage location, postMessage handlers and their origin checks | Tokens in local storage read by any script on the origin; `postMessage` accepted without origin validation |
| Go | `html/template` versus `text/template` choice per output, `database/sql` query building, handler middleware wrapping | Using `text/template` for HTML output removes contextual escaping entirely |
| PHP | Prepared-statement adoption per query site, `unserialize` inputs, include paths built from input | Mixed posture: new code parameterized, legacy code concatenated, both reachable |
| Ruby / Rails | Strong-parameters allowlists, `html_safe` call sites, mass-assignment surface on admin controllers | A permitted-params list widened for one feature quietly widening every action sharing it |
| C# / ASP.NET | Data-protection and antiforgery wiring, EF Core raw SQL methods, model-binding allowlists | Antiforgery validation disabled on one controller for API convenience, applied to cookie-authenticated browser flows too |

### Worked example: reviewing one dangerous diff

A change "adds invoice export as CSV" touches three files. The review runs:

| Step | Action | Result in this example |
|---|---|---|
| 1 | Classify: export of financial records is high risk | Line-by-line read scheduled |
| 2 | Read the new handler | It checks login, then fetches by invoice ID from the query string |
| 3 | Diff against the view handler | The view handler also checks record ownership; the export handler does not |
| 4 | Confirm (Phase 6) | Input is attacker-controlled (any signed-in user), the path is reachable, no intervening ownership control exists, impact is cross-user financial data: confirmed CWE-639 |
| 5 | Blast radius | The same author added a PDF export last month; check it too — it has the same omission |
| 6 | Second defect in the same diff | A customer name field is written into the CSV without neutralizing a leading formula character, so a crafted name can act as a spreadsheet formula when the file is opened (CSV injection; treat as an output-encoding failure under V5 discipline) |
| 7 | Report | Two findings, each Evidence -> Finding -> Path; remediation puts the ownership check in the shared invoice-fetch helper so view, CSV, and PDF paths all inherit it, plus a regression test using a second user's invoice ID |

The example shows the method's compounding: classification drove depth, the
endpoint diff found the first defect, the sibling check doubled it, and reading
the data shaping (not only the access control) found the second class entirely.

### Review depth tiers

| Tier | Applies to | Minimum activity |
|---|---|---|
| Tier 1 — Gate review | Every change | Risk classification, checklist prompts from the change template, automated scans consulted |
| Tier 2 — Focused review | Medium-risk changes, new endpoints, new integrations | Tier 1 plus data-flow read of changed paths and caller check |
| Tier 3 — Deep review | High-risk areas (authn, authz, session, crypto, uploads, payments) and baseline reviews | Tier 2 plus full per-concern checklists, sibling enumeration, history check on removed controls, second reviewer for critical components |

Record the tier used for each area in the review record. Claiming Tier 3
coverage for Tier 1 effort is the single most damaging dishonesty in review
programs, because every later decision trusts the record. When time forces a
lower tier than the risk tier prescribes, that is a legitimate outcome only
when it is written in the record as accepted residual risk with an owner —
the same record-and-triage discipline SSDF PW.7.2 requires for findings
applies to coverage decisions as well.

### Variant analysis: from one finding to its class

One confirmed defect is evidence about a pattern, not only about a line.
GitHub Security Lab popularised the term variant analysis for searching a
codebase for siblings of a confirmed flaw; the manual equivalent belongs in
every Tier 3 review and in every fix re-review.

1. Abstract the defect to its shape: source type, missing control, sink type,
   and the trust boundary crossed. "Invoice export lacks ownership check"
   abstracts to "object fetch by client ID without ownership constraint".
2. Search for the shape, not the string: every fetch-by-ID, every export,
   every handler in the same controller family, every twin surface
   (web, mobile API, GraphQL resolver, background job, admin tool).
3. Classify each hit with the four Phase 6 confirmations. Do not bulk-file
   pattern matches as findings; do not bulk-dismiss them either.
4. Record the search itself (queries, scope, date, commit) in the review
   record so a later reviewer can rerun it after refactors.
5. Prefer a fix at the shared layer (data-access helper, base controller,
   policy object) when variants share one; a per-handler patch leaves the
   next handler to repeat the defect.
6. Add a regression test per variant class, not only per instance, plus a
   negative test proving the legitimate owner still succeeds.

| Variant axis | Question to ask of the confirmed finding |
|---|---|
| Same sink, other sources | Which other entry points reach this query, renderer, or command? |
| Same source, other sinks | Where else does this untrusted field flow (logs, exports, emails, caches)? |
| Same control, other handlers | Which handlers were supposed to call this check and do not? |
| Same data, other tenants | Does the twin path enforce tenant scope where this one did not? |
| Same feature, other roles | Is the check present for users but absent for support or partner roles? |
| Same code, other deployment | Does a feature flag, region, or legacy version expose an older copy? |

### Authorization matrix construction

Per-handler authorization fails by omission, and omission is invisible when
reading handlers one at a time. Build the matrix explicitly:

1. Enumerate routes from the framework's own route table where available,
   not from documentation, which drifts.
2. For each route record: method, authentication required, roles or scopes,
   object-level check, tenant constraint, and rate or step-up requirement.
3. Mark every cell that is empty, inherited, or "assumed from middleware"
   and verify the assumption in the middleware mounting order.
4. Diff the matrix against the intended policy. Every mismatch is either a
   finding or a documented intentional exception.
5. Re-run the diff on every diff review that adds a route; a new route with
   no matrix row is a review blocker until classified.

The mechanical part is small enough to script against an exported route
list; the judgment (which routes *should* be protected) stays human:

```python
def unprotected_routes(routes, protected):
    """Routes with no recorded protection decision.

    routes: iterable of route identifiers from the framework route table.
    protected: iterable of route identifiers with a verified check or a
    documented intentional-public decision.
    Returns the sorted gap list for reviewer triage; an empty list means
    every route has a decision, not that every decision is correct.
    """
    return sorted(set(routes) - set(protected))
```

### OAuth, OIDC, and JWT review points

Token-based flows concentrate subtle defects that generic checklists miss.
Review against the OAuth 2.0 Security Best Current Practice (RFC 9700) and
the OpenID Connect core specification where those protocols are in use:

| # | Check | Fail signal |
|---|---|---|
| O1 | Authorization code flow uses PKCE (required for public clients under RFC 9700, recommended for confidential clients) | Code flow with no `code_challenge`, or `plain` method accepted |
| O2 | `state` is unguessable, bound to the user session, and verified on callback | Missing, static, or unverified `state` (login CSRF, CWE-352) |
| O3 | Redirect URIs are exact-matched against a registered allowlist | Prefix, substring, or wildcard matching; open redirector on an allowed host (CWE-601) |
| O4 | ID tokens are validated for signature, issuer, audience, expiry, and nonce where present | Decode-without-verify libraries; audience unchecked so tokens for another client are accepted |
| O5 | JWT algorithm is pinned server-side; `none` and key-confusion paths are impossible | Algorithm taken from the token header; HMAC secret used as RSA public key or vice versa |
| O6 | Access tokens are short-lived, scoped, and audience-restricted; refresh tokens rotate with reuse detection where the BCP applies | Long-lived bearer tokens with full-account scope; refresh token reusable indefinitely after theft |
| O7 | Tokens are not logged, not placed in URLs, and stored with the session checklist's protections | Bearer tokens in query strings, analytics events, or error reports |
| O8 | Account linking requires proof of control of both accounts | Social login auto-links to an existing account by unverified email match |

### WebSocket, GraphQL, and background-job surfaces

Non-HTTP-request surfaces bypass controls written for request/response code:

| Surface | Review focus |
|---|---|
| WebSocket | Authentication at upgrade *and* authorization per message or channel; origin checking on the handshake where cookies authenticate; message size and rate limits; subscription scope cannot be widened by client-supplied channel names |
| GraphQL | Per-field and per-object authorization in resolvers (not only at the endpoint), query depth and complexity limits, batching and alias abuse against rate limits, introspection posture in production, error messages that leak schema or data |
| Background jobs and queue consumers | Message payloads treated as untrusted input even from internal queues; job arguments cannot name arbitrary classes, files, or URLs; poison-message handling cannot loop or escalate; the job's identity is least-privilege, not the enqueuing user's full rights by default |
| Scheduled and cron tasks | Inputs from files, feeds, or databases validated like request input; overlapping runs cannot double-apply value effects; credentials scoped to the task |
| Webhooks received | Signature verified over the raw body before parsing or processing, timestamp tolerance enforced, replay and duplicate delivery handled idempotently, sender identity not taken from payload fields |

### Parser differentials and canonicalization

Many injection and bypass defects are disagreements between two parsers
about the same bytes. Review every place data is parsed twice, or parsed
by a different component than the one that enforces policy:

| Differential | Example shape | Review move |
|---|---|---|
| URL parsing | Validator and fetcher disagree on host, scheme, or userinfo (SSRF allowlist bypass) | Use one parser; test the validator against the fetcher's interpretation, including `@`, fragments, and encoded slashes |
| Path handling | Check sees `safe/../secret` differently from the filesystem; symlinks resolved after the check | Canonicalize, then contain, then open; re-check after symlink resolution where the platform allows |
| Unicode and encoding | Overlong UTF-8, mixed encodings, or normalization differences between filter and sink | Decode once, validate the decoded form, encode for the sink context |
| Duplicate parameters | Framework takes first, proxy or second handler takes last (parameter pollution) | Decide one winner explicitly; reject duplicates on security-relevant parameters |
| Content-type confusion | Upload checked as image, served or processed as HTML or script | Validate by content, store outside executable paths, serve with a safe content type and disposition |
| JSON and number handling | Duplicate keys, huge integers, `NaN`, or float rounding differ between validator and business logic | Schema-validate with strict types; money and quotas in integer minor units |
| XML and document parsers | External entities, entity expansion, or external schema fetching enabled (CWE-611) | Disable DTDs and external access in parser configuration; verify in code, not defaults |

### Concurrency and time-of-check/time-of-use review

Race defects (CWE-362) hide in code that reads correctly line by line:

1. Find check-then-act pairs on shared state: balance checks, quota counts,
   coupon redemption, seat or stock reservation, one-time token use.
2. Ask what two simultaneous requests do. If both can pass the check, the
   control does not exist under load, however correct it looks serially.
3. Prefer atomic primitives: conditional updates (`UPDATE ... WHERE
   balance >= ?`), unique constraints, compare-and-swap, or serializable
   transactions with retry handling, over application-level locks.
4. Check file and path TOCTOU: existence or permission checked, then the
   path opened later; an attacker who can swap a symlink between the two
   wins. Open first, then check the opened handle where the platform allows.
5. Check token and code redemption: a reset or one-time code must be
   consumed atomically, so parallel redemption cannot create two sessions.
6. Require a concurrency regression test for value-bearing fixes; a serial
   test cannot prove a race fix.

### Secrets, history, and dependency provenance review

| Check | Method | Fail signal |
|---|---|---|
| Secrets in current tree | Secret-scanning output triaged by hand; config and test fixtures included | Live credential in code, fixture, or example that is actually deployed |
| Secrets in history | History search on the reviewed paths; a removed secret is still a disclosed secret | "Removed in a later commit" treated as remediation without rotation |
| Rotation evidence | For any exposed secret, confirm rotation, not only deletion | Finding closed on deletion alone |
| New dependency provenance | Maintainer, release history, install scripts, typosquat check against the intended package name, transitive additions | Postinstall script fetching remote code; package name one character from a popular one |
| Dependency pinning | Lockfile present, respected in CI, and updated deliberately | Floating ranges resolving differently in production than in review |
| Build and CI changes | Workflow files reviewed as production code: trigger conditions, token permissions, third-party action pinning | `pull_request_target` with checkout of untrusted code; actions pinned to mutable tags on sensitive jobs; over-broad workflow token |

### Test adequacy as a security control

Review the tests for a changed control as part of the control:

| Question | Why it matters |
|---|---|
| Is there a negative test (attacker case) as well as a positive one? | Positive-only tests pass when the check is deleted entirely |
| Does the test use a second user or tenant, not only an unauthenticated caller? | Object-level defects need an authenticated wrong owner to surface |
| Would the test fail if the check were removed? | Mutation-style reasoning: mentally delete the control and see which test turns red |
| Are boundary values tested (zero, negative, maximum, expired, replayed)? | Business-logic defects live at boundaries (checklist B7) |
| Are security tests run in CI on every change, not only nightly? | A control whose test runs rarely regresses silently between runs |
| Do mocks bypass the real authorization layer in integration tests? | Green tests over a mocked-away control prove nothing about production wiring |

### Evidence queries reviewers actually run

Record the exact commands in the review record; adapt patterns per stack.
These locate candidates for reading, never findings by themselves:

```bash
# Escape hatches and raw execution sinks (adjust extensions per stack)
rg -n "dangerouslySetInnerHTML|v-html|\|safe|html_safe|raw\(|exec\(|eval\(" --type-add 'code:*.{py,js,ts,rb,php,java,go}' -t code
# Authorization annotations present (diff against the route inventory)
rg -n "PreAuthorize|login_required|permission_required|authorize|RequireRole" .
# Removed controls in a change under review
git diff <base>...<head> -- . | grep -E '^-[^-]' | grep -iE 'auth|permission|valid|escape|encode|verify|check'
# History of a file whose control was deleted
git log --oneline --follow -- <path>
git blame -L <start>,<end> -- <path>
```

A grep hit becomes a finding only after the Phase 6 confirmations; a grep
with no hits proves only that those spellings are absent, not that the
defect class is. State that limit in the record when search was a coverage
argument.

### Reviewing AI-generated and heavily assisted code

Generated code changes the reviewer's priors, not the standard:

| Risk shape | Review move |
|---|---|
| Plausible but invented API calls, flags, or library behaviour | Verify every security-relevant call against the library's real documentation; invented verification that silently does nothing is a known failure shape |
| Security controls present in form, absent in effect | Trace the control's return value: a check whose result is ignored, or a validator never wired into the route, is decoration |
| Volume outrunning reading | Apply the depth tiers by risk, not by line count; generated boilerplate gets Tier 1, generated auth code gets Tier 3 |
| Duplicated logic with divergent checks | Variant analysis across the duplicates; generated copies drift exactly like hand-copied ones |
| Tests generated from the same misunderstanding as the code | Judge tests against the requirement and the negative case, not against the implementation they mirror |

## Tooling

> [!TIP]
> Tooling supports the reviewer; it never signs the review.

| Tool class | Realistic use in review | Documented behavior relied on |
|---|---|---|
| Version control | `git diff`, `git log`, `git blame`, `git show` to scope the change, learn why removed code existed, and review fix commits | Standard git behavior; blame attributes lines to commits |
| Text and structure search | `grep -rn` / ripgrep `rg -n` for dangerous APIs, escape hatches, annotations; editor symbol search for callers | Literal and regex search over the working tree |
| Semgrep | Pre-review sweep for banned patterns and escape hatches; custom rules encoding a past incident | YAML rules with `pattern`, `patterns`, `pattern-either`, `pattern-not`, `pattern-inside`; `semgrep scan --config <pack> .`; `--baseline-commit` for new-findings-only diff scans |
| CodeQL | Deep questions on high-risk paths: does any source reach this sink across functions | Code database plus QL path queries; `codeql database create`, `codeql database analyze ... --format=sarif-latest` |
| Language linters with security rule sets | Fast local signals while reading (for example Bandit for Python, gosec for Go, FindSecBugs/SpotBugs for Java, ESLint security plugins for JavaScript) | Each tool's published rule set; findings are candidates under Phase 6, not verdicts |
| Dependency scanners | SCA output consulted during review for new or changed dependencies | CVE matching against manifests and lockfiles |
| Test runner | Run the tests covering a changed control; add the regression test from the remediation | Project's own test command from its build files |

Rules for tool use in review:

- Record which tool outputs were consulted, with versions, in the review record.
- A clean scanner result never shortens the checklist for high-risk areas.
- A scanner finding never skips Phase 6 confirmation.
- Never invent a tool flag, rule name, or internal script. If it is not in the
  tool's documentation or the project's own build files, it is not used.

## Evidence & reporting

### Structure: Evidence -> Finding -> Path

```text
EVIDENCE
  Change / location:  <file and line range at the reviewed commit; PR reference for diff reviews>
  Code excerpt:       <minimal excerpt, secrets and personal data redacted>
  Context read:       <callers, configuration, and tests inspected>

FINDING
  Title:              <defect in plain language>
  CWE:                <CWE id and name>
  ASVS:               <requirement id(s); version stated>
  Severity:           <Critical / High / Medium / Low> with calibration reasoning
  Confirmations:      <attacker control / reachability / no intervening control / impact>

PATH
  Attacker:           <who, from what position>
  Steps:              <the request or action sequence, each step tied to code>
  Missing control:    <what should exist and at which layer>
  Impact:             <asset harmed, users or tenants affected>
  Remediation:        <specific fix, safe pattern, wrong fix to avoid>
  Regression test:    <test that fails before, passes after>
  Siblings:           <other locations checked for the same defect>
```

### Reporting rules

| Rule | Reason |
|---|---|
| One finding, one defect | Bundled findings get partially fixed and cannot be verified |
| Excerpts are minimal and pinned to a commit | Reviewability now, reproducibility later |
| Dismissed candidates on high-risk paths are recorded with reasons | Prevents re-litigation and documents diligence |
| Coverage and limits are reported with the findings | A review that read 40 percent of a change must say so (a core honesty requirement in practitioner differential-review methodology) |
| Severity order, not discovery order | Readers act on risk first |
| Every finding lands in the tracker with an owner and a disposition date | SSDF PW.7.2: record and triage all discovered issues |

### Review summary template

```text
REVIEW SUMMARY
Target / change:     <...>
Reviewer / date:     <...>
ASVS target:         <level>
Coverage:            <read in depth / skimmed / not covered, by area>
Findings:            <count by severity, tracker links>
Dismissed:           <count, with reasons stored in the record>
Dispositions:        <fix now / fix by / accept with expiry, per finding>
Follow-ups:          <checklist, guidance, or rule changes proposed>
```

## Defence notes

Review exists to get these patterns built. When writing remediations, steer to
the defence in the middle column.

| Weakness found in review | Preferred defence | Insufficient substitute |
|---|---|---|
| Missing object-level authorization (CWE-639) | Ownership or tenant constraint enforced in the data-access layer for every fetch, update, delete, and export | Checking permission on the screen that links to the record |
| Missing function-level authorization (CWE-862) | Server-side check at the operation entry, deny by default | Hiding the feature from unauthorized users |
| SQL injection (CWE-89) | Bound parameters; allowlists for identifiers | Input blocklists, manual escaping |
| XSS (CWE-79) | Keep framework auto-escaping; contextual encoding; sanitize rich HTML with a maintained sanitizer where HTML is a feature | Stripping the word "script" and similar filters |
| Weak session handling (CWE-384 / CWE-613) | CSPRNG tokens, rotation on authentication, server-side invalidation, hardened cookie attributes | Client-side-only logout or timeout |
| Weak password storage (CWE-916) | Argon2id or bcrypt with current cost parameters (ASVS V2.4.1) | Fast hashes, home-grown salting schemes |
| Sensitive data in logs (CWE-532) | Structured logging with field allowlists; redaction at the logger boundary | Asking developers to be careful per call site |
| Missing security logging (CWE-778) | Log authentication and authorization events with actor, target, outcome | Logging only application errors |
| TLS verification disabled (CWE-295) | Default platform verification; pin or restrict only with a documented design | Accept-all callbacks left from debugging |
| CSRF (CWE-352) | Framework anti-CSRF tokens or strict SameSite posture verified per flow, plus origin checks for APIs | Checking the Referer header alone |
| Race condition on value state (CWE-362) | Transactions, atomic updates, idempotency keys | Hoping requests arrive slowly |
| Verbose errors (CWE-209) | Generic client errors with correlation IDs; detail only in protected logs | Returning exception messages "temporarily" |

## Common mistakes

| Mistake | Consequence | Correction |
|---|---|---|
| Reviewing the diff only, never the surrounding code | Misses that the changed function is called from an unprotected path | Phase 5 blast-radius check on every high-risk change |
| Approving large diffs at skim depth without saying so | Silent coverage failure | Split the change, add a reviewer, or record the limit |
| Treating scanner output as the review | Logic and authorization flaws pass untouched | Tools build the reading list; the checklist is the review |
| Reporting pattern matches without Phase 6 confirmation | Developers learn to ignore security review | Confirm attacker control, reachability, no intervening control, impact |
| Ignoring removed code | Regressions ship as deletions | Read every removed check; use history to learn why it existed |
| Checking the view endpoint and missing its export twin | Cross-user data exposure through the side door | Enumerate sibling paths for every sensitive operation |
| Writing findings that shame the author | Authors hide risky changes instead of flagging them | Defect language only; assume missing context; ask first |
| Severity inflation | Real criticals drown among labeled criticals | Calibrate against the table; defend each rating with confirmations |
| Letting findings live only in review comments | No triage, no verification, no audit trail | File in the tracker per SSDF PW.7.2; re-review fixes as diffs |
| Citing ASVS IDs from memory or blog summaries | Wrong requirements drive wrong fixes; summaries disagree on sub-numbering | Verify against the primary ASVS text for the named version |
| Treating the OWASP Code Review Guide's 2013-era risk list as current | Review priorities skew to a decade-old threat picture | Use its method; take risks from current ASVS and CWE Top 25 |
| Skipping the fix re-review | Partial fixes close as complete | Every fix gets a Phase 4 diff review plus its regression test |
| Reviewing generated code line by line while skimming hand-written auth code | Effort spent where risk is not | Exclude generated code explicitly; spend depth by risk tier |

## Self-check

- [ ] Authorization gate completed and the review record opened before reading.
- [ ] ASVS target level stated; checklists worked for every in-scope concern.
- [ ] Entry points and trust boundaries mapped; control locations identified.
- [ ] For diffs: every file risk-classified, removed code read, history checked on removed controls.
- [ ] Blast radius and sibling paths checked for high-risk changes.
- [ ] Every reported finding passed all four Phase 6 confirmations.
- [ ] Every finding uses Evidence -> Finding -> Path with a commit-pinned location.
- [ ] Remediations name the layer, the safe pattern, the wrong fix to avoid, and the regression test.
- [ ] Severity calibrated to this system, not borrowed from a tool or a CWE entry.
- [ ] Dismissed candidates on high-risk paths recorded with reasons.
- [ ] All findings filed in the tracker with owner and disposition (SSDF PW.7.2).
- [ ] Coverage and limits stated in the summary; nothing unread is implied safe.
- [ ] Secrets encountered were routed for rotation and never copied into findings.
- [ ] Fix re-review scheduled or completed for every accepted finding.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Standards and official guidance (primary, highest credibility):

- OWASP Application Security Verification Standard (ASVS) 4.0.3 — chapters V1–V14; authentication (V2, including V2.1.1, V2.1.7, V2.4.1), session (V3), access control (V4, including V4.1.1, V4.1.3, V4.1.5), validation and encoding (V5), cryptography (V6), error handling and logging (V7), business logic (V11), files (V12), API (V13), configuration (V14).
- OWASP Secure Code Review Cheat Sheet — review types (baseline vs diff-based), preparation, review process steps, and checklist organization used in this skill.
- OWASP Code Review Guide v2 (2017) — methodology foundation; used for method only, with its dated risk list explicitly superseded by current ASVS and CWE Top 25.
- OWASP Cheat Sheet Series — Authentication, Session Management, Authorization, Password Storage, Input Validation, SQL Injection Prevention, XXE Prevention, Deserialization, Logging, Error Handling, and related cheat sheets for per-control detail.
- OWASP DevSecOps Guideline, Secure Code Review section — risk-based review triggers, checklist anchoring to ASVS, pull-request template and ownership practices.
- MITRE CWE database — CWE-22, CWE-78, CWE-79, CWE-89, CWE-117, CWE-190, CWE-209, CWE-256, CWE-295, CWE-321, CWE-327, CWE-338, CWE-352, CWE-362, CWE-384, CWE-400, CWE-502, CWE-532, CWE-601, CWE-611, CWE-613, CWE-639, CWE-640, CWE-770, CWE-778, CWE-798, CWE-862, CWE-863, CWE-915, CWE-916, CWE-918, CWE-943, CWE-1321, CWE-1336; CWE Top 25 (2024) for prioritization.
- NIST SP 800-218, Secure Software Development Framework (SSDF) v1.1 — PW.7.1 and PW.7.2 (review/analyze code; record and triage all issues), PW.8 boundary for executable testing.

Tool documentation (primary):

- Semgrep documentation — rule operators and diff/baseline scanning behavior referenced in Tooling.
- CodeQL documentation (codeql.github.com/docs) — database creation, analysis, and path-query behavior referenced in Tooling.
- Git documentation — `diff`, `log`, `blame`, `show` behavior relied on for diff review and history checks.
- Microsoft .NET documentation — dangerous deserializer guidance informing the deserialization checks.

Practitioner and repository sources (learning indexes, corroboration below primary sources; no text or code copied):

- Trail of Bits published differential-review methodology and Semgrep rule packs — risk-first diff review, removed-protection analysis, blast-radius and coverage-honesty practices; open-source material under its stated open licenses (CC BY-SA 4.0 for the skills material consulted).
- GitHub Security Lab research — variant analysis as the bridge between one confirmed finding and its siblings.
- Practitioner knowledge bases used as maps to primary sources: HackTricks and PayloadsAllTheThings (community-maintained, GPL-3.0 family licensing for PayloadsAllTheThings) — consulted to confirm which weakness classes practitioners actively test for; every technique retained here is anchored to an OWASP, CWE, NIST, or tool-documentation source above.
- Public SAST-triage practitioner writing on precision, recall, and baseline suppression — used for the direction of the triage guidance only; this skill deliberately avoids quoting any single study's percentage as a general fact.


Verified entry points for the primary sources named above
(added so every load-bearing claim can be traced to its publisher):

- OWASP — Application Security Verification Standard (ASVS). Current standard, levels, and requirement identifiers. https://asvs.owasp.org/
- OWASP Cheat Sheet Series — Secure Code Review Cheat Sheet. Baseline vs diff-based review process and checklists. https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html
- OWASP Cheat Sheet Series — Index ASVS. Cheat-sheet mapping per ASVS chapter. https://cheatsheetseries.owasp.org/IndexASVS.html
- OWASP — Web Security Testing Guide. Testing methodology cross-reference for review findings. https://owasp.org/www-project-web-security-testing-guide/
- MITRE — Common Weakness Enumeration (CWE). Weakness definitions for every CWE ID cited above. https://cwe.mitre.org/
- MITRE — CWE Top 25 Most Dangerous Software Weaknesses. Prioritization list and scoring method. https://cwe.mitre.org/top25/
- NIST — SP 800-218, Secure Software Development Framework (SSDF) v1.1. PW.7 review/analyze and PW.8 testing practices. https://csrc.nist.gov/pubs/sp/800/218/final
- Semgrep — Documentation. Rule operators and diff-aware scanning behaviour. https://semgrep.dev/docs/
- GitHub — CodeQL documentation. Database creation, queries, and data-flow analysis. https://codeql.github.com/docs/
- OWASP — Code Review Guide. Methodology foundation referenced above (v2, 2017). https://owasp.org/www-project-code-review-guide/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
