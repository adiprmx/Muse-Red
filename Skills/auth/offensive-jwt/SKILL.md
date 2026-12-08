---
name: offensive-jwt
description: Test JSON Web Token implementations for algorithm confusion, weak secrets, key handling flaws, and claim tampering during authorized security assessments of web and API targets.
---

# JWT Attacks

Break JWT authentication the way real implementations fail: confused algorithms, trusted headers, weak secrets, and claims the server never re-checks.

## Overview
Level: Operator

A JSON Web Token is three base64url segments joined by dots: a header that
names the algorithm and key hints, a payload of claims, and a signature that is
supposed to prove the first two segments were issued by a trusted party and
never modified. Every JWT attack is a way of making a server accept a token
whose signature does not actually prove that.

Implementations fail in predictable places:

- The server lets the token choose its own verification algorithm.
- The server verifies with the wrong kind of key, or with a key the attacker
  can supply, fetch, or guess.
- The signing secret is weak, leaked, reused, or left at a default value.
- The server checks the signature but never validates the claims inside:
  expiry, issuer, audience, subject, or token type.
- The server accepts tokens from the wrong issuer, the wrong tenant, or a
  sibling application that shares a key.
- Library defaults are permissive, and application code never tightened them.

The practical consequence is usually severe. A forged token can impersonate
any user, elevate a role claim to administrator, extend a session indefinitely,
or cross from a low-privilege application into a high-privilege one. JWT flaws
are rarely "medium" findings once a forged token is accepted by a real
protected endpoint.

Testing JWT security is methodical rather than exotic. Collect genuine tokens,
decode them, map exactly how the server verifies them by changing one element
at a time, and record which mutations are accepted and which are rejected. The
server's accept/reject behaviour is a map of its verification logic, and each
accepted mutation narrows the forgery that will work. Work from the least
invasive mutations (claim edits with an invalid signature) toward full forgery
(unsigned tokens, re-signed tokens, attacker-keyed tokens), and prove impact
only with test accounts you own.

Separate three results that are often blurred: a token can be decoded (by
design, not a finding), a token can contain sensitive data (an exposure
finding), and a modified or forged token can be accepted (an authentication
bypass). Only the third proves a verification failure.

## When to use

Use this skill when:

- An application authenticates with Bearer tokens that have three segments.
- A mobile app, SPA, or API client stores JWTs and sends them to an API.
- A session, SSO, or federation flow issues JWT access or ID tokens.
- A previous review found tokens with long lifetimes, rich role claims, or
  embedded user data.
- A target uses a well-known identity library or framework whose JWT defaults
  have never been audited.
- Tokens appear in URLs, logs, referrals, or third-party analytics, raising
  theft and replay questions alongside forgery questions.
- Microservices validate tokens independently and may not validate them the
  same way.
- An engagement explicitly includes authentication bypass or privilege
  escalation testing.

Do not use this skill when:

- The tokens in use are opaque reference tokens with no client-readable
  segments; test the introspection and session handling instead.
- The scope excludes authentication testing or the accounts involved.
- The only available tokens belong to real users and no test account can be
  created. Decode-only analysis may still be in scope; forgery attempts are
  not.

## Authorization & scope

Record the target, scope, and permission in writing BEFORE any active step.

Before testing any token, capture:

| Field | What to record |
|---|---|
| Target | Hosts, API base paths, and services that accept the tokens |
| Issuer | The identity provider or service that signs the tokens |
| Permission | Who authorized authentication testing, and in what document |
| Test accounts | Accounts created for this work, with their roles and IDs |
| Token types | Access, ID, refresh, and any custom token types in scope |
| Prohibited actions | Accounts, roles, or endpoints that must not be targeted |
| Impersonation rule | Forgery may target only your own test accounts unless the scope explicitly says otherwise |
| Data rules | How captured tokens are stored, redacted, and destroyed |
| Time window | Approved testing hours for active forgery attempts |
| Escalation contact | Who to notify if a forged token affects a real session |

Authorization rules for this skill:

- Authorized use only. A token you can decode is not permission to forge one.
- Forge tokens that impersonate only your own test accounts by default. Proving
  acceptance with your own elevated test token proves the flaw completely;
  impersonating a real user adds harm, not evidence.
- Never use a cracked secret or forged token to access real user data. Stop at
  the first protected response that proves acceptance.
- Treat every captured token as a live credential: store it securely, redact
  it in reports, and never paste real tokens into third-party online decoders.
- Crack secrets only against tokens issued for the engagement, and run
  cracking locally on your own hardware, not on the target.
- If a forged token unexpectedly grants access beyond the test scope, stop,
  preserve the evidence, and notify the escalation contact before continuing.
- Keep a mutation log: every token variant sent, the endpoint it was sent to,
  and the response. JWT findings are only credible when they are reproducible.

## Workflow

### Phase 1 - Collect and decode genuine tokens

1. Create test accounts at each privilege level available to you.
2. Capture genuine tokens for each account and each token type.
3. Decode header and payload locally; record alg, kid, typ, and every claim.
4. Note token lifetimes, issuers, audiences, and key identifiers.
5. Map which endpoints accept which token types.

### Phase 2 - Map verification behaviour

1. Send each genuine token to a protected endpoint and record the baseline
   success response.
2. Send the same token with a corrupted final signature character.
3. Send the token with one payload character changed, signature untouched.
4. Send the token with the signature segment removed entirely.
5. Record the exact error, status code, and timing for each rejection; error
   differences reveal how much of the verification pipeline ran.

### Phase 3 - Test algorithm handling

1. Set the header alg to none with an empty signature and test acceptance.
2. Test case and spelling variants of the none algorithm.
3. If the genuine token is asymmetric, test algorithm downgrade to a symmetric
   algorithm using the public key as the signing secret.
4. Test whether the server honours an alg value that differs from its own
   issued tokens at all.
5. Record which library-style error messages appear; they identify the stack.

### Phase 4 - Test key handling

1. Inspect kid, jku, and x5u header parameters for attacker influence.
2. Test kid values pointing to predictable files, empty values, and injection
   characters, using only benign markers.
3. Test whether a token signed with a key from your own test JWKS endpoint is
   accepted when jku or x5u can be redirected.
4. Compare key identifiers across environments and sibling applications.
5. Check whether tokens from a development or staging issuer are accepted in
   production.

### Phase 5 - Test secret strength

1. Try a short list of default and vendor-documented secrets first.
2. Try secrets derived from the target: product name, company name, hostnames,
   and values seen in public configuration or error messages.
3. Run an offline dictionary attack against one captured token signature with
   a standard password wordlist, locally and time-boxed.
4. If a secret falls, re-sign an unmodified token and confirm acceptance
   before changing any claim.
5. Record the secret's source category in the report, never its raw value in
   shared channels.

### Phase 6 - Test claim validation

1. Edit one claim at a time and re-test with a validly signed token if you
   have a working signing path, or note where claim tests are blocked by
   signature verification.
2. Test expiry, not-before, issuer, audience, subject, role, scope, tenant,
   and token-type claims as detailed in the Techniques section.
3. Test tokens issued for one service against sibling services.
4. Test refresh and access token interchangeability.
5. Record which claims the server clearly never inspects.

### Phase 7 - Prove impact with test accounts

1. Forge or modify a token for your own low-privilege test account.
2. Elevate the role or change the subject to your own second test account.
3. Call one protected endpoint and record the accepted response.
4. Stop there. One accepted forged request is a complete proof.
5. Re-run the same request with the genuine token to show the contrast.

### Phase 8 - Report and support retest

1. Assemble the mutation log into a minimal reproduction sequence.
2. Identify the precise verification failure for each finding.
3. Provide the defence fix mapped to that failure, not generic advice.
4. Supply the forged test token recipe so a reviewer can retest after the fix.
5. Confirm your stored tokens and cracked material are destroyed or archived
   per the data rules.

## Techniques

### Algorithm none attacks

The none algorithm means "no signature". A server that accepts it accepts
anyone's claims.

| Variant | Header change | Signature segment | Signal of success | Edge case |
|---|---|---|---|---|
| Classic none | alg set to none | Empty, trailing dot kept | Protected endpoint returns 200 | Some servers reject empty but accept missing segment |
| Case variants | None, NONE, nOnE | Empty | Acceptance on any variant | Strict libraries compare case-sensitively and are safe |
| Missing signature | alg unchanged | Segment removed | Acceptance means signature never checked | Some gateways strip empty segments before the app |
| Blank signature | alg unchanged | Whitespace or null byte | Acceptance | Rare parser quirk; note the exact bytes used |
| none with kid | alg none plus a valid kid | Empty | Acceptance shows kid lookup precedes alg checks | May indicate a custom verifier |

Testing notes: keep the trailing dot structure unless the variant is the
missing-segment form; test none against every validating service, not just
the main API; a distinct "algorithm not allowed" 401 is a healthy negative.

### Algorithm confusion: RS256 to HS256

When a token is signed with an asymmetric algorithm, the server verifies with
a public key. If the server can be made to treat that public key as a
symmetric HMAC secret, the attacker signs with material anyone can obtain.

| Step | Action | What it proves |
|---|---|---|
| 1 | Obtain the public key from the JWKS endpoint, a certificate, or docs | The key material is public, as designed |
| 2 | Re-encode the key exactly as the server-side library would load it | Byte format is the usual failure point |
| 3 | Set alg to HS256 and sign the token with the public key bytes | Tests whether the verifier follows token alg |
| 4 | Submit to a protected endpoint | Acceptance proves key-type confusion |
| 5 | Vary key formatting (PEM with/without headers, trailing newline) | Identifies the exact library behaviour |

| Condition | Likelihood of success | Notes |
|---|---|---|
| Server selects algorithm from the token header | High | Root cause of the classic confusion attack |
| Library API takes one key object for all algorithms | High | Common in older or loosely typed stacks |
| Server pins the algorithm in configuration | Low | Correct defence; record as a negative |
| Separate keys per algorithm enforced by key ID | Low | kid binding to key type defeats confusion |

Edge cases:

- The exact byte representation of the public key matters. Try the PEM block
  as served, the raw base64 body, and forms with and without a trailing
  newline before concluding the attack fails.
- Some servers fetch the key per kid; a forged kid that resolves to a
  symmetric key in the same store can produce the same result by a different
  route.

### Weak and default secret cracking (HS256 / HS384 / HS512)

Symmetric tokens are only as strong as the shared secret.

| Source of candidate secrets | Examples of the category | Testing approach |
|---|---|---|
| Vendor defaults | Documented example secrets in framework docs | Try first; they are few and cheap to test |
| Tutorial values | Secrets copied from popular walkthroughs | Include in a small curated list |
| Target-derived words | Product, company, hostname, project names | Build a small custom list per engagement |
| Leaked configuration | Public repos, exposed env files, mobile apps | Use only material lawfully obtained in scope |
| Standard wordlists | Large password dictionaries | Offline cracking, time-boxed |
| Rule-based mutations | Capitalization, suffixes, years, leetspeak | Apply to target-derived base words |

Cracking method: extract the signing input (header.payload) and expected
signature from one genuine token; verify your setup recovers a secret you
control on a self-made token; run the dictionary attack locally, never against
the live server; on success, re-sign the unmodified genuine token and confirm
acceptance before altering any claim, so rejections are attributable.

Signals and interpretation:

| Observation | Interpretation |
|---|---|
| Secret found in a small wordlist within minutes | Secret is human-chosen and weak |
| Secret equals a documented default | Deployment never changed the example config |
| Same secret works across environments | Secret reuse; rotation and scoping failure |
| No hit after a time-boxed large list | Report as "not cracked within effort", never as "strong" |

### Key identifier (kid) attacks

The kid header tells the server which key to use. If it is trusted naively,
the attacker chooses the key.

| Variant | Technique at proof level | Signal | Edge case |
|---|---|---|---|
| Path traversal kid | kid containing ../ sequences toward a known empty or predictable file | Token signed with empty or known content accepted | Only test with benign known-content files |
| SQL injection kid | kid containing a quote and a UNION-style marker | Server error or acceptance with attacker-known key value | Error-based evidence is enough; do not extract data |
| Command injection kid | kid containing shell metacharacters | Timing or error change | Stop at the first behavioural signal |
| Empty / missing kid | Remove kid entirely | Server falls back to a default key | Fallback key may be a documented default |
| Unknown kid | Random kid value | Server ignores kid and uses its only key | Harmless alone; matters with multi-key stores |
| kid to attacker key file | kid as a URL or absolute path to hosted content | Server loads attacker key material | Rare, but critical when present |

### jku and x5u header injection

These headers tell the server where to fetch the verification key set or
certificate. If the server follows them without an allowlist, the attacker
hosts the keys.

| Variant | Condition | Proof approach | Edge case |
|---|---|---|---|
| jku redirect | Server fetches the JWKS from the token's jku | Host a test JWKS, sign with your key, submit | Domain allowlist may permit subdomains only |
| jku URL tricks | Allowlist checked by substring or prefix | Test lookalike hosts and URL parsing quirks | Redirects from an allowed host may be followed |
| x5u redirect | Server fetches a certificate from x5u | Host a test certificate matching your key | Certificate chain validation may still apply |
| x5c substitution | Attacker supplies the certificate inline | Token carries its own verification cert | Server must also skip chain validation to fall |

Proof discipline: use a fresh key pair created for the engagement, impersonate
only your test account, and log the target fetching your JWKS; that fetch is
strong evidence the server trusted the header.

### Claim tampering

Signature failures block naive claim edits, so claim tests either follow a
working forgery or reveal that signature verification is absent.

| Claim | Tamper to test | What acceptance proves | Risk if unvalidated |
|---|---|---|---|
| sub | Replace with your second test account's ID | Subject never bound to the signature check | Full impersonation |
| role / roles | Add an administrator role | Authorization reads claims blindly | Privilege escalation |
| scope / permissions | Add write or admin scopes | Scope enforcement trusts the token | API-wide access expansion |
| exp | Extend far into the future | Expiry not checked | Sessions that never die |
| nbf | Move into the past | Not-before not checked | Early use of stolen tokens |
| iat | Backdate | Issued-at sanity not checked | Replay of old tokens |
| iss | Replace with an attacker or sibling issuer | Issuer not pinned | Cross-provider token forgery |
| aud | Replace with another service's audience | Audience not checked per service | Cross-service token reuse |
| tenant / org | Switch to another tenant ID | Tenant isolation trusts claims | Cross-tenant data access |
| typ | Swap access and ID or refresh token types | Token type not enforced | Refresh tokens used as access tokens |
| email_verified etc. | Flip verification flags | Step-up state trusts claims | Account recovery bypass |
| Custom business claims | Edit plan, quota, region, feature flags | Business logic trusts claims | Paid features unlocked free |

Claim-testing notes: change one claim per token (a rejected multi-edit token
tells you nothing), keep all other claims identical to a genuine token, and
record per-claim outcomes in a matrix; partial results are meaningful.

### Token confusion across services and issuers

| Variant | Setup | Signal | Why it happens |
|---|---|---|---|
| Sibling app token | Token from a low-value app sharing the issuer | Accepted by the high-value API | Audience never checked |
| Staging token in prod | Token from the staging issuer | Accepted in production | Same keys and issuer config copied |
| ID token as access token | Present the OIDC ID token to the API | API accepts it as a Bearer token | Type and audience both unchecked |
| Access token at userinfo-style endpoints | Present token to identity endpoints | Data returned beyond intended scope | Endpoints assume any valid token suffices |
| Refresh token replay | Reuse a refresh token after rotation | New tokens issued again | Rotation without reuse detection |
| Old token after password change | Use a pre-change token | Still accepted until expiry | No revocation or version check |
| Old token after logout | Use a logged-out token | Still accepted | Stateless validation with no denylist |

### Signature stripping and parser differentials

| Variant | What changes | Signal | Edge case |
|---|---|---|---|
| Truncated signature | Signature shortened | Acceptance means loose comparison | Very rare in maintained libraries |
| Extra segment | A fourth segment appended | Acceptance reveals a lenient parser | Gateway and app may parse differently |
| Duplicate header fields | Two alg values in the header JSON | Servers disagree on which wins | JSON parser differential between layers |
| Non-canonical base64 | Padding or alphabet variations | One layer decodes, another rejects | Useful mainly as a parser map |
| Unicode in claims | Confusable characters in identifiers | Account matching behaves unexpectedly | Depends on downstream comparison logic |
| Oversized token | Very large claim values | Parser or header-size failures | Availability note only; do not stress |
| alg as non-string | alg set to a number, array, or object | Crash or fallback behaviour | Error evidence only; keep it benign |

### Sensitive data in tokens

Decoding is not an attack, but token contents are a finding on their own when
they expose data to anyone who can read the token, including logs and browsers.

| Data type | Example claims | Why it matters |
|---|---|---|
| Personal data | Email, phone, full name, address | Tokens are logged and stored widely |
| Internal identifiers | Database IDs, internal usernames | Aids further attacks on other endpoints |
| Authorization detail | Full permission lists, group memberships | Reveals the privilege model to attackers |
| Secrets | API keys, session secrets, reset flags | Token theft becomes credential theft |
| Business data | Plan, billing state, feature entitlements | Supports targeted claim tampering |

Also assess delivery and storage: tokens in URLs leak into logs and referrers,
tokens in local storage are readable by any script on the origin, and tokens
without expiry turn any leak into a permanent credential.
## Tooling

Terminal:

- A local base64url decode one-liner (base64 with URL-safe translation and
  padding restored) for header and payload inspection without third-party
  sites.
- jq to pretty-print decoded JSON and diff genuine against mutated claims.
- openssl for generating test key pairs, inspecting certificates and public
  keys, and producing HMAC and RSA signatures by hand.
- A local JWT library in a scripting language for building precise token
  variants: custom headers, raw key bytes, and deliberate malformations.
- hashcat or John the Ripper in HMAC-SHA256 mode for offline, time-boxed
  secret cracking against a captured token, run locally.
- python3 with a small HTTP server, or any static host you control, for
  hosting a test JWKS during jku and x5u testing, with access logging enabled.

Browser:

- Developer tools application and network panels to find where tokens are
  stored, how they are sent, and which endpoints receive them.
- A clean profile per test account so tokens never cross between accounts.
- Local-only decoding in the browser console for quick inspection; never paste
  real tokens into online decoder websites.

Burp Suite via Burp MCP:

- Proxy history to collect genuine tokens across flows: login, refresh,
  password change, and privilege changes.
- Repeater to send mutated tokens one change at a time and compare responses.
- Comparer to diff accept and reject responses precisely.
- Decoder for quick base64url segment checks inside the testing environment.
- Extensions conceptually: JWT-focused extensions that flag alg, kid, and
  claim issues can speed triage, but every flag must be verified manually
  with a controlled mutation before it is reported.

JWT tooling:

- A dedicated JWT command-line tool for signing, verifying, and cracking
  workflows in one place; configure it with your own keys and wordlists.
- jwt.io-style local decoding is acceptable only when run locally or offline;
  the public website is not a safe place for live tokens.
- Custom scripts for the confusion attack, where the exact public-key byte
  format must be iterated quickly.
- A mutation log template: variant, header, changed claims, endpoint, status,
  and response summary for every token sent.

## Evidence & reporting

Structure every result as Evidence -> Finding -> Path.

Evidence:

- The genuine token's decoded header and payload, redacted to show structure
  and claims without exposing a live credential.
- The mutation log: each variant sent, the endpoint, and the response.
- The paired responses: genuine token accepted, corrupted token rejected,
  forged token accepted. The three together prove the verification gap.
- For cracked secrets: the token type, the wordlist category, and the time to
  crack, with the secret itself handled per the data rules.
- For jku or x5u: your server log showing the target fetching your key set.

Finding:

- Name the exact verification failure: algorithm not pinned, key type
  confusion, attacker-controlled key source, weak secret, or unvalidated
  claim.
- State the impact in account terms: which test account was impersonated or
  elevated, and what the forged token could reach.
- Identify every service that accepted the forged token; shared verification
  flaws multiply impact.
- Separate the forgery finding from any sensitive-data-in-token finding.

Path:

- Give the minimal reproduction: take test token, apply this mutation, send
  to this endpoint, observe this response.
- Give the remediation path: the specific library setting, key-handling
  change, or claim check that closes the hole.
- Give the retest recipe: the same forged token must be rejected with a
  signature or claim error after the fix, while genuine tokens still work.

Report hygiene:

- Redact signatures and secrets in shared reports; keep full tokens only in
  the engagement's secure evidence store.
- Never report "token can be decoded" as a vulnerability. Report what a
  forged or modified token achieved.
- State negative results for the major families you tested. A server that
  pins its algorithm and rejects none cleanly deserves that on the record.

## Defence notes

- Pin the algorithm in server configuration. The token header must never
  choose the verification method.
- Use asymmetric signing for tokens that multiple services verify, and keep
  private keys in a managed key store with rotation.
- Bind each kid to one key of one type, and reject unknown or mismatched key
  identifiers.
- Never fetch key material from token-supplied URLs. jku and x5u must be
  disabled or restricted to an exact allowlist of issuer domains.
- Use long, randomly generated secrets for symmetric signing, unique per
  environment, stored in a secrets manager, and rotated on suspicion.
- Validate every claim on every request: signature, exp, nbf, iss, aud, typ,
  and the subject's current standing.
- Keep lifetimes short, rotate refresh tokens with reuse detection, and
  provide revocation for logout, password change, and incident response.
- Validate tokens identically in every service; share one hardened
  verification library or verify at a single trusted gateway.
- Put no sensitive data in the payload. Treat the payload as public.
- Deliver tokens in Authorization headers over TLS, store them in memory or
  in protected cookies, and never place them in URLs.
- Log verification failures with the failure reason, and alert on spikes in
  signature errors, algorithm rejections, and unknown kid values.
- Test the verifier in CI with a fixed suite of forged tokens: none,
  confusion, wrong key, expired, wrong audience, and wrong type must all be
  rejected on every release.

## Common mistakes

- Pasting live tokens into public online decoders and leaking credentials.
- Reporting decodability or visible claims as a critical finding by itself.
- Concluding the confusion attack fails after trying only one public-key
  byte format.
- Changing several claims at once and learning nothing from a rejection.
- Testing forgery against only the main API while a sibling service accepts
  the token.
- Impersonating a real user when a test account would prove the same flaw.
- Submitting candidate secrets to the live login endpoint instead of cracking
  offline.
- Forgetting refresh, ID, and legacy token types while testing only the
  access token.
- Ignoring kid and jku because the algorithm tests came back clean.
- Claiming a secret is strong because one wordlist missed it.
- Losing the mutation log, making the finding impossible to reproduce or
  retest.
- Recommending "use a library" without naming the exact configuration change
  the failing verifier needs.

## Self-check

- [ ] Target, scope, permission, and test accounts recorded before testing.
- [ ] Genuine tokens collected for every account level and token type.
- [ ] Header and claims fully decoded and mapped locally.
- [ ] Baseline accept and corrupted-token reject responses recorded.
- [ ] none algorithm and its spelling variants tested on every validator.
- [ ] RS256-to-HS256 confusion tested with multiple public-key formats.
- [ ] kid traversal, injection, empty, and unknown variants tested.
- [ ] jku and x5u redirection tested with an engagement-owned key server.
- [ ] Default and target-derived secrets tried; offline cracking time-boxed.
- [ ] Every claim tested individually, with a per-claim results matrix.
- [ ] Cross-service, cross-environment, and token-type confusion tested.
- [ ] Impact proven only with test accounts, with one accepted forged call.
- [ ] Findings structured as Evidence -> Finding -> Path, tokens redacted.
- [ ] Defence notes mapped to the exact verification failure found.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
