---
name: crypto-implementation-attacks
description: Test cryptographic implementations for padding oracles, nonce and IV misuse, and weak randomness during authorized application and API security assessments.
---
# Cryptographic Implementation Attacks
Systematic, proof-of-concept level testing of how cryptography is implemented in real applications, with emphasis on padding oracles, nonce misuse, and weak randomness.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
> **The principle:** Most production cryptography fails in the implementation, not in the mathematics.

AES, ChaCha20, RSA, and HMAC are strong when used correctly.
Applications break them by choosing the wrong mode, reusing a nonce, trusting
unauthenticated ciphertext, generating keys from predictable values, or leaking
whether decryption succeeded.
This skill covers the assessment of those implementation choices.

The core distinction to carry through every engagement:

- Algorithm weakness: the primitive itself is broken or deprecated, for example
  DES, RC4, MD5 for integrity, or SHA-1 for signatures.
- Mode weakness: a sound primitive used in a mode that leaks structure, for
  example AES-ECB, or AES-CBC without authentication.
- Implementation weakness: correct algorithm and mode undermined by error
  handling, timing, randomness, key storage, or nonce management.
- Protocol weakness: individually sound operations composed in an unsafe order,
  for example encrypt-then-sign mistakes or missing binding between ciphertext
  and context.

What this skill focuses on:

- Padding oracle attacks against CBC decryption endpoints.
- Nonce, IV, and counter reuse in CTR, GCM, CBC, and stream ciphers.
- Weak, seeded, truncated, or predictable randomness for keys, tokens,
  IVs, salts, and session identifiers.
- Related implementation flaws that appear alongside them: ECB patterns,
  unauthenticated encryption, key reuse across purposes, and error oracles
  other than padding.

Expected outcome of a good run:

- An inventory of every place the target encrypts, hashes, signs, or generates
  random values, with algorithm, mode, key source, and trust boundary noted.
- A confirmed or ruled-out verdict for each major flaw class, backed by
  captured evidence rather than by version strings or assumptions.
- A minimal proof of concept that demonstrates impact on test data only,
  for example decrypting one test token or predicting one test value.
- Remediation guidance that names the replacement construction, not just
  the flaw.

## When to use
Use this skill when any of the following appear during an authorized assessment:

- Cookies, tokens, or URL parameters that look like opaque ciphertext:
  long base64 or hex blobs that change per user or per object.
- API responses that return encrypted identifiers, encrypted exports,
  or encrypted backup and password-reset artifacts.
- Error messages that distinguish invalid padding, invalid format,
  invalid MAC, or invalid decryption in any observable way.
- Differences in response time, response size, status code, or redirect
  target between a valid ciphertext and a tampered ciphertext.
- Mobile or desktop clients that encrypt local storage, files, or messages
  and ship the implementation where it can be inspected.
- Source code, configuration, or leaked material showing cipher mode,
  IV generation, random number generation, or key derivation choices.
- Password reset tokens, session IDs, API keys, OTP values, or filenames
  that appear sequential, short, timestamp-derived, or low-entropy.
- JWT, SAML, or custom token formats where encryption or signing is
  implemented by the application rather than a maintained library.
- File encryption, encrypted fields at rest, or encrypted inter-service
  messages where one service can be induced to decrypt attacker input.
- A scope that explicitly includes cryptographic review, secure code review
  support, or validation of a previous cryptography finding.

Do not use this skill as the primary method when:

- The only issue is an outdated TLS version or cipher suite on a server.
- The target is a hardware device requiring fault injection or power analysis.
- No ciphertext, token, or decryption surface can be observed at all; record
  that limitation and pivot to code review questions instead of guessing.
- The engagement forbids active tampering with production data. In that case
  work only on test accounts, test objects, and supplied samples.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission in writing BEFORE any active step.
> No tampering, decryption attempt, or high-volume oracle query runs until
> that record exists.

Authorization record must contain:

| Field | What to record |
|---|---|
| Target | Hostnames, API base URLs, application names, mobile app package IDs |
| In-scope surfaces | Endpoints, cookies, tokens, file formats, or code repositories |
| Out-of-scope surfaces | Endpoints, tenants, users, or environments explicitly excluded |
| Permission source | Signed rules of engagement, ticket, email, or contract reference |
| Permitted techniques | Oracle queries, ciphertext tampering, token prediction attempts |
| Query budget | Maximum oracle requests per hour and per finding, if limited |
| Test data | Test accounts, test objects, and values created for this assessment |
| Data handling | How recovered plaintext or keys must be stored, redacted, and deleted |
| Time window | Start and end dates, plus any freeze or blackout periods |
| Stop conditions | Errors, instability, real user data exposure, or rate-limit signals |
| Contacts | Technical contact and escalation contact for the target owner |

Scope rules for cryptographic testing:

- Use only test accounts and test objects you created or were given.
  If an oracle attack starts returning data that looks like a real user's
  data, stop, preserve a minimal redacted sample, and escalate.
- Never decrypt, predict, or forge a value belonging to a real user as a
  demonstration when a test value proves the same point.
- Respect query budgets. A padding oracle proof needs enough queries to
  recover a small test block, not the recovery of an entire database.
- Do not extract or retain production keys. If a key is recovered, record
  its length, source, and a partial fingerprint, then follow the data
  handling instruction for destruction or handover.
- Do not run randomness prediction against live session tokens of other
  users. Generate your own tokens in volume and analyse those.
- Confirm whether load-generating oracle automation is permitted. Some
  targets require throttling, a fixed source, or a maintenance window.
- If scope is ambiguous about a decryption endpoint, treat it as out of
  scope until the owner confirms it in writing.

## Workflow

```mermaid
flowchart LR
    A["1 · Inventory cryptographic usage"] --> B["2 · Establish baselines"] --> C["3 · Classify the construction"] --> D["4 · Padding oracle validation"] --> E["5 · Nonce, IV, and counter analysis"] --> F["6 · Randomness assessment"] --> G["7 · Adjacent implementation checks"] --> H["8 · Confirmation and retest discipline"]
```

> [!WARNING]
> Follow these phases in order. Do not skip inventory and baseline work;
> oracle results are meaningless without a clean baseline to compare against.

### Phase 1 — Inventory cryptographic usage
1. List every observable cryptographic artifact: cookies, tokens, encrypted
   parameters, encrypted files, signed payloads, hashed values.
2. For each artifact record where it is created, where it is consumed,
   who can submit a modified copy, and what happens on failure.
3. Identify algorithms and modes from length, structure, documentation,
   client code, error messages, or supplied source where available.
4. Note block size clues: ciphertext length in multiples of 8 or 16 bytes
   suggests a block cipher; length equal to plaintext suggests a stream
   mode or CTR-like construction.
5. Record key and IV handling clues: static prefixes, repeated leading
   blocks, IV transmitted with ciphertext, or IV absent entirely.

### Phase 2 — Establish baselines
6. Capture a set of known-good requests using valid test ciphertexts.
7. Record status code, body length, body content type, redirect target,
   timing distribution, and any Set-Cookie or header changes.
8. Repeat each baseline several times so normal variance is understood
   before any tampering begins.
9. Create control cases: empty value, truncated value, non-base64 value,
   and a value from a different test user or object.

### Phase 3 — Classify the construction
10. Test for ECB structure by submitting or obtaining encryptions of
    repeated plaintext blocks where the application allows chosen input.
11. Test whether ciphertext is authenticated: flip one bit in a late block
    and observe whether the failure is a MAC error, a padding error,
    a format error, or silent acceptance with corrupted plaintext.
12. Determine the oracle surface: any observable difference between
    padding-valid and padding-invalid submissions is a candidate oracle.
13. Map nonce and IV behaviour: collect many samples and check for reuse,
    fixed values, counters starting at the same point, or short IVs.

### Phase 4 — Padding oracle validation
14. Confirm the oracle on a single test ciphertext with minimal queries.
15. Distinguish true padding validity from generic input validation by
    using crafted blocks whose padding is controlled byte by byte.
16. Measure reliability: run the distinguishing test repeatedly and record
    the false positive and false negative rates.
17. If reliable, recover a small proof value: one block, or the final
    bytes of a test token, sufficient to prove decryptability.
18. Separately assess forgeability: in CBC, a decryption oracle usually
    also enables encryption of chosen plaintext through block chaining.
    State this in the finding even if forging is not fully demonstrated.
19. Stop at proof level. Do not bulk-decrypt application data.

### Phase 5 — Nonce, IV, and counter analysis
20. Collect a large sample set of IVs, nonces, and initial counter blocks
    from your own test traffic.
21. Check for exact reuse under the same key context, reuse across users,
    reuse after restart if observable, and predictable increments.
22. For GCM, assess the consequence of reuse: authentication key recovery
    risk and XOR leakage of plaintexts under a reused keystream.
23. For CTR and stream modes, test whether two ciphertexts under a reused
    keystream reveal the XOR of their plaintexts on known test data.
24. For CBC, check for predictable IVs, which can leak whether a guessed
    plaintext block matches a previously observed block.

### Phase 6 — Randomness assessment
25. Collect samples of every generated value you are permitted to create:
    session IDs, reset tokens, OTPs, API keys, salts, filenames, UUIDs.
26. Measure length, alphabet, effective entropy, and structure such as
    timestamps, counters, or embedded user identifiers.
27. Identify the generator where possible: language runtime defaults,
    seeded generators, time-seeded generators, or a proper CSPRNG.
28. Test predictability on your own sequence: given several consecutive
    values, can the next value be predicted or the seed recovered?
29. Check truncation and encoding losses: a strong value cut to a few
    digits or characters may still be brute-forceable.
30. Assess rate limiting and expiry that might compensate for low entropy,
    and record whether those controls actually apply to verification.

### Phase 7 — Adjacent implementation checks
31. Check key reuse: same key for encryption and MAC, test and production,
    or multiple purposes and tenants.
32. Check unauthenticated encryption acceptance and downgrade paths where
    a signed or MACed variant can be stripped to a plain variant.
33. Check hash usage: unsalted fast hashes for passwords, MD5 or SHA-1
    where collision or speed matters, and homemade constructions.
34. Check comparison functions for secrets: early-exit string comparison
    of MACs or tokens can create a timing oracle; test only where the
    effect size is realistically measurable and in scope.

### Phase 8 — Confirmation and retest discipline
35. Reproduce each candidate finding from a clean session.
36. Reduce the proof to the smallest request set that still demonstrates it.
37. Record negative results too: surfaces tested with no oracle, no reuse,
    and no predictability found, plus the sample sizes behind the verdict.
38. After a fix, retest the exact original proof and the surrounding
    variants, including timing and error-message variants.

## Techniques
Use these tables to select, execute, and interpret each technique.
All techniques are for authorized proof-of-concept validation on test data.

### Padding oracle family

| Technique | Target construction | Observable signal | Proof standard | Notes |
|---|---|---|---|---|
| Classic CBC padding oracle | AES-CBC, PKCS#7, no MAC | Error, status, or size differs for valid vs invalid padding | Recover last bytes of a test block byte by byte | Works one byte at a time from the end of a block |
| Timing padding oracle | CBC with uniform error messages | Measurable timing gap between padding and other failures | Statistically stable timing separation over many samples | Needs many repetitions; network jitter can mask it |
| Redirect or behaviour oracle | CBC in web cookies or parameters | Login redirect vs error page vs success page | Distinct application state per padding validity | Behaviour differences count even without explicit errors |
| Compression-assisted oracle | Encrypted plus compressed data | Ciphertext length leaks guessed plaintext correctness | Length shift confirms a guessed prefix on test data | Related to CRIME-style leakage; needs chosen plaintext |
| Error-message oracle | Any decrypting endpoint | Verbose errors name padding, MAC, or format failure | Distinct messages mapped to failure stages | Verbose errors also reveal construction details |
| Bleichenbacher-style oracle | RSA PKCS#1 v1.5 decryption | Server reacts differently to conforming ciphertexts | Adaptive queries narrow a test plaintext interval | Many queries required; respect budget strictly |
| CBC bit-flipping | Unauthenticated CBC | Controlled change in next block plaintext | Flip a test field to a chosen value | Demonstrates forgery without full decryption |
| Padding oracle to encryption | CBC with decryption oracle | Oracle answers allow building valid ciphertext | Forge a test token accepted by the server | Follows from decryption capability; state impact clearly |

Padding oracle working notes:

| Step | Action | Why it matters |
|---|---|---|
| 1 | Isolate the block under attack and the preceding block | Padding is checked on the final block; the preceding block controls it |
| 2 | Vary the last byte of the preceding block through all values | Exactly one value normally yields valid 0x01 padding |
| 3 | Resolve ambiguity with the second-to-last byte | Distinguishes true 0x01 from accidental longer paddings |
| 4 | Extend byte by byte with target padding values 0x02, 0x03, and so on | Recovers the intermediate value, then the plaintext via XOR |
| 5 | Log every query and response class | Reproducibility and query count are part of the evidence |

Common oracle channels to test systematically:

| Channel | How to observe | Strength as oracle |
|---|---|---|
| HTTP status code | Compare 200, 400, 500 across tamper classes | Strong if consistent |
| Response body text | Diff error strings and templates | Strong |
| Response length | Compare byte counts after normalising dynamic fields | Moderate |
| Redirect target | Compare Location headers | Strong |
| Set-Cookie behaviour | Session rotated, cleared, or preserved | Moderate |
| Response timing | Median and distribution over repeated samples | Weak to moderate; needs statistics |
| Downstream behaviour | Different page, email sent, or job queued | Strong but slower |

### Nonce, IV, and counter misuse

| Flaw | Affected modes | Consequence | How to detect |
|---|---|---|---|
| Fixed IV | CBC, CTR, GCM | Identical plaintext gives identical ciphertext; structure leaks | Encrypt same test input twice and compare |
| Zero IV | CBC, CTR | First block keystream or masking is predictable | Inspect transmitted IV or infer from repeated prefixes |
| Predictable IV | CBC | Chosen-plaintext guessing against prior blocks becomes possible | Collect IV sequence and test for counters or timestamps |
| Reused nonce, same key | GCM | Plaintext XOR leaks; authentication key may be recoverable | Collect nonce set and look for collisions |
| Reused keystream | CTR, ChaCha, OFB | XOR of ciphertexts equals XOR of plaintexts | XOR two test ciphertexts and test for readable structure |
| Short nonce | GCM, CTR constructions | Collisions become likely at realistic volumes | Measure nonce length; estimate birthday bound |
| Counter reset on restart | CTR, GCM | Keystream reuse across sessions under same key | Compare samples before and after a controlled restart if permitted |
| IV not transmitted, derived from key or data | CBC, CTR | Deterministic encryption leaks equality of plaintexts | Same input yields same output across accounts or time |
| Random but unauthenticated IV | CBC without MAC | IV tampering flips first-block plaintext predictably | Flip IV bits and observe controlled change in test data |
| ECDSA nonce reuse | ECDSA signatures | Private key recoverable from two signatures sharing r | Compare r values across collected signatures |
| ECDSA biased nonce | ECDSA signatures | Private key recoverable from many signatures with partial nonce leakage | Requires many samples and lattice analysis; specialist work |
| RSA without proper padding | RSA encryption or signatures | Malleability, oracle attacks, forgery variants | Inspect scheme; test conforming vs non-conforming inputs |

### Weak randomness

| Weakness | Typical source | Impact | Detection method |
|---|---|---|---|
| Time-seeded generator | Seed from current time in seconds or milliseconds | Tokens predictable within a small window | Generate tokens at known times; brute force the seed window offline on your own tokens |
| Process or PID seeded | Seed from process ID or similar small value | Tiny seed space, trivially enumerable | Correlate token creation with observable process behaviour |
| Non-crypto PRNG for secrets | General-purpose random functions used for tokens or keys | State recovery after observing outputs | Collect outputs; test known generator families against the sequence |
| Short token | Reset or OTP values of 4 to 6 digits without throttling | Online brute force feasible | Measure space size; check throttling, expiry, and lockout on test accounts |
| Sequential identifiers as secrets | Incrementing IDs used as unguessable references | Enumeration of other objects | Check whether possession of the ID alone grants access |
| Predictable UUID variant | Time-based UUIDs used as bearer tokens | Timestamp and node data leak; guessable range | Decode structure of sampled values |
| Weak salt generation | Small, reused, or predictable salts | Faster offline cracking, rainbow-table style reuse | Compare salts across your test accounts |
| Insufficient entropy at boot | Keys generated on first boot of embedded or cloned images | Shared or predictable keys across devices or instances | Compare keys or fingerprints across instances where in scope |
| Truncated hash as token | First characters of a hash of predictable input | Effective entropy far below hash length | Recompute candidates from known inputs and compare |
| Math random in client code | Browser or mobile client generates codes locally | Attacker runs the same code and predicts values | Inspect client bundle for generator calls feeding security values |
| Biased sampling | Modulo reduction of random bytes without rejection | Some values measurably more frequent | Large-sample frequency analysis on your own generated values |
| Missing expiry compensation | Low-entropy code with long validity and no attempts limit | Brute force window stays open | Record validity period and attempt controls together |

### Mode and construction flaws

| Construction | Problem | Assessment action |
|---|---|---|
| AES-ECB | Equal plaintext blocks give equal ciphertext blocks | Submit repeated-pattern test data; visualise block repetition |
| CBC without MAC | Malleable; padding oracle candidate | Tamper tests plus oracle classification |
| CTR without MAC | Bit flips map directly to plaintext flips | Flip a known test field and observe the exact change |
| GCM with short tag | Forgery probability rises | Record tag length from samples or code; calculate forgery odds |
| Encrypt without context binding | Ciphertext replayable across users or purposes | Replay a test ciphertext in a different context and observe acceptance |
| Homemade XOR cipher | Keystream reuse and trivial analysis | Frequency and known-plaintext tests on test data |
| Static key in client | Anyone with the app has the key | Inspect client resources; prove decryption of a test value locally |
| Key derived from password without KDF work factor | Fast offline guessing | Identify derivation; estimate guessing cost, do not crack real data |
| Deprecated primitives | DES, RC4, Blowfish in new designs | Record usage, key length, and data volume under the key |

### Hash, MAC, and signature misuse

| Misuse | Why it matters | Test focus |
|---|---|---|
| Length extension with plain MD5 or SHA-256 MAC | Secret-prefix MACs can be extended | Test on your own MACed test value with a known structure |
| MAC compared with early-exit equality | Timing side channel | Only where timing resolution makes the effect measurable |
| Same key for encryption and MAC | Cross-protocol and composition risks | Establish from code or documentation; report as design flaw |
| Signatures without domain separation | Signature replay across contexts | Replay a test signature in a sibling context if in scope |
| JWT algorithm confusion context | Application crypto misuse overlaps token handling | Note the overlap; follow token-specific scope if present |

## Tooling
> [!TIP]
> Use ordinary terminal tooling, established scanners, and the proxy available
> in this environment. Concepts matter more than any single command spelling.

Terminal and scripting:

- Use a general scripting language such as Python for oracle automation,
  sample collection, XOR analysis, entropy statistics, and seed-window
  brute force against your own tokens.
- Use hex and base64 utilities to decode, inspect, and re-encode artifacts;
  many findings start with simply decoding a token and measuring its length.
- Use standard hash and checksum tools to fingerprint samples and keys
  without storing raw sensitive values.
- Keep an automation harness that logs request, response class, timing,
  and query count for every oracle interaction; hand-run oracle attacks
  are error-prone and unauditable.
- Apply throttling in your own harness by default, even when the target
  appears to tolerate full speed.

OpenSSL concepts:

- Use openssl command-line modes to build local reference implementations:
  encrypt known test plaintext with a known test key in ECB, CBC, CTR,
  and GCM, and compare structures with target samples.
- Use openssl for decoding certificates, keys, and encoded artifacts found
  during inventory, and for verifying signatures on test data.
- Use openssl s_client style connections only for retrieving artifacts
  in scope; transport configuration assessment itself is a separate skill.
- Never point local reference experiments at production keys or data.

testssl.sh concepts:

- testssl.sh is primarily a TLS configuration scanner; in this skill its
  role is limited to confirming which transport protects a token or cookie
  in transit when that context matters for a finding.
- Do not present testssl.sh output as evidence of an application crypto
  flaw; the two layers are assessed and reported separately.

Burp via Burp MCP:

- Use Burp through the Burp MCP bridge to capture, replay, and tamper with
  requests carrying ciphertexts, tokens, and MACs.
- Use Repeater-style manual tampering first to classify the oracle channel
  before automating anything.
- Use Intruder-style or scripted automation only after the distinguishing
  test is reliable, and set payload and rate controls to the agreed budget.
- Use the proxy history as the evidence backbone: baseline, tampered, and
  control requests should all be retrievable with timestamps.
- Use decoder and comparer functions to diff responses and decode artifacts
  without leaving the proxy workflow.
- Do not invent local file paths for Burp projects or extensions; work
  through the MCP bridge operations available in the session.

## Evidence & reporting
Report in the chain Evidence -> Finding -> Path for every issue.
A claim without captured evidence is an opinion, not a finding.

Evidence standards:

- Preserve baseline and tampered request and response pairs for every
  oracle, tamper, or replay claim, with timestamps and test account IDs.
- Record query counts for oracle proofs: total queries, queries per byte,
  error rate, and the throttling applied.
- For randomness findings, preserve the sample set or a verifiable extract,
  the collection method, sample size, and the analysis that shows weakness.
- For nonce reuse, preserve the colliding samples with their key context
  and the total number of samples collected.
- Redact real user data aggressively. Test data should need no redaction;
  that is one reason proofs run on test data only.
- Store recovered keys or plaintext only as the authorization record
  directs, and note destruction or handover in the report.

Finding structure:

| Element | Content |
|---|---|
| Title | Name the construction and flaw, for example "AES-CBC padding oracle in remember-me cookie" |
| Affected surface | Endpoint, parameter or cookie, application, and environment |
| Evidence | Baseline vs tampered pairs, oracle reliability, samples, query counts |
| Finding | What the evidence proves: decryptability, forgeability, predictability, or reuse |
| Impact | What an attacker gains, bounded by what was actually demonstrated |
| Path | How the flaw chains: entry point, required position, exploitation steps, resulting access or data |
| Severity rationale | Data sensitivity, query cost, authentication needed, and compensating controls |
| Remediation | Replacement construction, library guidance, and retest criteria |

Path examples phrased correctly:

- Unauthenticated attacker obtains a valid test cookie, uses the padding
  oracle to decrypt it, learns the cookie format, forges an administrative
  test identity, and reaches functions the test role could not.
- Attacker creates two test accounts, observes nonce reuse across their
  encrypted exports, XORs the ciphertexts, and recovers known test content,
  proving cross-sample confidentiality loss.
- Attacker requests several password resets for their own account, recovers
  the time-based seed window, predicts a fresh test token, and proves the
  reset flow can be taken over when applied to a victim account.

Reporting discipline: separate confirmed findings, suspected issues needing
code confirmation, and negative results with sample sizes. Never inflate a
one-byte oracle proof into a claim of full database decryption; state exactly
what was recovered and the cost per block. Include reproduction steps a
developer can run against a test value, plus the fix verification test.

## Defence notes
Remediation guidance to include with findings. Prefer maintained libraries
and authenticated constructions over any hand-rolled repair.

Padding and CBC:

- Replace CBC without authentication with an AEAD construction such as
  AES-GCM with a proper nonce scheme or ChaCha20-Poly1305.
- If CBC must remain temporarily, use encrypt-then-MAC with independent
  keys, verify the MAC before any decryption, and return one generic error.
- Ensure error handling, timing, and response size are uniform across all
  decryption failure classes.
- Never expose a decryption endpoint for attacker-supplied ciphertext
  without authentication of the ciphertext first.

Nonce and IV discipline:

- Generate a fresh random nonce of full length for every GCM encryption,
  or use a misuse-resistant construction where operationally justified.
- Never reuse a nonce under the same key; rotate keys before nonce space
  exhaustion becomes plausible at production volume.
- For CBC, use unpredictable random IVs from a CSPRNG, transmitted with
  the ciphertext and covered by the MAC.
- For signatures, use deterministic or properly randomised ECDSA via a
  maintained library, or prefer Ed25519 where the ecosystem allows.

Randomness:

- Generate all security values with the platform CSPRNG: operating system
  entropy via the language's cryptographic random API, never a general
  purpose PRNG, never a time or PID seed.
- Size tokens for the threat: at least 128 bits of entropy for session
  and reset tokens; short codes only with strict attempt limits, short
  expiry, and single use.
- Do not truncate strong values into weak ones; if a short human code is
  required, treat attempt throttling as part of the design, not an extra.
- Generate salts uniquely per record with the CSPRNG at adequate length.

General construction hygiene:

- Keep keys in a managed key store, separate per environment and purpose,
  with rotation and access logging.
- Bind ciphertext to context: include user, purpose, and version in the
  authenticated data so replay across contexts fails.
- Remove deprecated primitives and homemade constructions during the same
  change; partial migrations leave downgrade paths.
- Add regression tests: tamper every byte class of a test ciphertext and
  assert a single uniform rejection.

## Common mistakes
Avoid these errors, which repeatedly weaken assessments and reports:

- Announcing a padding oracle from a single differing response without
  measuring reliability across repeated samples.
- Confusing a generic validation error with a padding-specific signal.
- Running an oracle attack against real user data when a test value would
  prove the same point.
- Bulk-decrypting far beyond proof level and inflating both risk and
  report severity beyond what was needed.
- Ignoring query budgets and rate limits, destabilising the target or
  triggering lockouts that end the assessment.
- Claiming nonce reuse without establishing that the samples share a key.
- Reporting a nonce collision without the total sample size or context.
- Declaring randomness weak from token length alone, without analysing
  the generator or demonstrating prediction.
- Declaring randomness strong because it passed a statistical test suite;
  statistical tests do not measure unpredictability.
- Treating ECB detection as cosmetic; pattern leakage on structured data
  is a real confidentiality failure.
- Testing only status codes and missing timing, redirect, or behavioural
  oracle channels.
- Forgetting that a CBC decryption oracle normally also implies a
  forgery capability, and under-reporting the impact.
- Storing recovered plaintext, keys, or full token sets in plain notes
  or tickets contrary to the data handling instruction.
- Recommending "add a MAC" without specifying encrypt-then-MAC, key
  separation, and verification before decryption.
- Skipping retest of adjacent variants after a fix, leaving a second
  oracle channel open on the same endpoint.

## Deep dive: padding oracle arithmetic and query economics

The padding oracle is worth understanding quantitatively, because the
numbers decide both severity and how small a proof can be.

CBC decryption of block `i` is `P_i = D_K(C_i) XOR C_{i-1}`. The attacker
controls a copy of `C_{i-1}` (call it `C'`) and submits `(C', C_i)`. The
server decrypts the final block and checks PKCS#7 padding: the last
byte `n` must satisfy `1 <= n <= blocksize` and the last `n` bytes must
all equal `n`.

To recover the last plaintext byte:

1. Vary the last byte of `C'` through all 256 values.
2. Exactly one value normally makes the final decrypted byte `0x01`,
   which is always valid padding. Call that submitted byte `g`.
3. Then `D_K(C_i)[last] = g XOR 0x01`, and the real plaintext byte is
   `P_i[last] = D_K(C_i)[last] XOR C_{i-1}[last]`.
4. Ambiguity: a second value may accidentally produce longer valid
   padding (for example `02 02`). Resolve it by changing the
   second-to-last byte of `C'` and re-querying: true `0x01` padding
   stays valid, accidental longer padding breaks.
5. For the next byte, force the last byte to decrypt to `0x02`, vary
   the second-to-last byte until both decrypt to `02 02`, and repeat
   with target padding values `0x03`, `0x04`, and so on.

Query economics, per byte and per block:

| Quantity | Value | Consequence |
|---|---|---|
| Guesses per byte | 256 worst case, ~128 average | A 16-byte block costs roughly 2,048 queries on average |
| Queries per token (say 3 blocks) | Roughly 6,000 | Trivial for an unthrottled endpoint; visible in any sane log |
| Proof-level subset | Last 2-4 bytes of one test block | A few hundred queries maximum; usually far fewer with early hits |
| With rate limiting at 10/min | Full block takes hours | Throttling is a real compensating control; record it |
| With a reliable timing oracle | Same count, each query repeated for statistics | Cost multiplies by the repetition factor; jitter decides feasibility |

Two reporting consequences follow. First, "decryptable" is a rate, not
a binary: state queries per byte observed, the endpoint's throttling,
and the resulting time to recover a realistic token. Second, a proof
that recovers four bytes of a test token has already established the
mechanism; recovering the whole token adds queries, not knowledge.

Forging is the same machinery run backwards. To encrypt a chosen final
block `P`, pick an arbitrary block `C_n`, use the oracle to learn
`D_K(C_n)`, then set `C_{n-1} = D_K(C_n) XOR P`. Chain backwards to
build a full ciphertext with a chosen IV. This is why a CBC decryption
oracle is normally reported as decrypt-and-forge, even when only
decryption was demonstrated on test data.

### CBC malleability without any oracle

Even with no observable error difference, unauthenticated CBC is
malleable in a precisely controllable way:

| Tamper | Effect on plaintext | Assessment use |
|---|---|---|
| Flip bit `j` of IV | Flips bit `j` of first plaintext block, nothing else | Change a known first-block field (role, amount digit) on a test token |
| Flip bit `j` of `C_{i-1}` | Flips bit `j` of `P_i`; block `P_{i-1}` becomes garbage | Useful when the garbled block is ignored, padding, or a field not validated |
| Truncate final block | Server decrypts a shorter message; padding check applies to the new final block | Tests length handling and error uniformity |
| Replay an earlier block | Splices plaintext structure from another message under the same key | Cross-context replay test with two test tokens |
| Swap blocks between two ciphertexts | Hybrid plaintext if format checks are weak | Context-binding test: user, purpose, version must be authenticated |

The worked XOR: if a test token's first block contains `role=user`
at known offset, and the IV is transmitted, then
`IV' = IV XOR (known_plaintext XOR desired_plaintext)` at that offset
produces `role=root` after decryption — no key, no oracle. The proof
uses a test account whose role change is observable and reversible,
and the finding is the missing authentication, not the role string.

### GCM nonce reuse: what exactly leaks

AES-GCM encryption is counter-mode encryption plus a polynomial
authenticator (GHASH) over the ciphertext and associated data, keyed
by `H = E_K(0^128)`. Reusing a nonce under one key repeats the
counter-mode keystream, so `C1 XOR C2 = P1 XOR P2` for the overlapping
length — the classic two-time-pad leak. GCM reuse is worse than CTR
reuse because the two authentication tags also give equations in `H`:
with two message/tag pairs under one nonce, an attacker can solve for
candidate `H` values and then forge tags for that nonce. That is why
the remediation for observed GCM nonce reuse is key replacement, not
merely "stop reusing nonces": the authentication key material must be
treated as exposed.

Assessment arithmetic for random 96-bit nonces: collisions follow the
birthday bound. NIST SP 800-38D caps the probability of an IV repeat
under one key at 2^-32 and limits a key using random IVs to at most
2^32 invocations. In practice the assessor checks three things:

1. Nonce construction: random 96-bit, deterministic counter, or
   derived from something repeatable (timestamp, record ID, process
   restart state)?
2. Volume per key: how many encryptions happen under one key across
   all writers, and is there a rotation trigger tied to count?
3. Writer count: many services encrypting under one shared key with
   local counters will eventually collide unless counter ranges are
   partitioned.

Deterministic counters fail in their own ways: VM snapshot restore,
backup restore, cloned containers, and multi-writer races can all roll
a counter back. A counter that is not durably allocated before use is
a nonce-reuse incident waiting for a restore event.

### ECDSA and DSA nonce failures

ECDSA signing computes `s = k^-1 (h + r*d) mod n`, where `d` is the
private key, `h` the message hash, `k` the per-signature nonce, and
`r` derived from `k`. Two signatures with the same `k` share the same
`r`, and the private key falls out of two equations:

```text
k = (h1 - h2) / (s1 - s2)   (mod n)
d = (s1*k - h1) / r         (mod n)
```

Detection is therefore cheap and non-invasive on collected signatures:
group signatures by `r` value. Any repeated `r` under one public key
is a critical finding on its own. Biased nonces (for example the top
bits of `k` always zero, or `k` generated by a weak RNG) leak the key
across many signatures via lattice attacks; that analysis is specialist
work, but the assessor's collection task is the same: gather a large
signature sample from test operations, check `r` collisions, and record
the signing library and its nonce generation method (deterministic
RFC 6979-style derivation or a maintained library's random generation
are the acceptable answers; hand-rolled nonce code is not).

The same family includes Ed25519 implementations that deviate from the
deterministic nonce derivation, and Schnorr-style schemes with nonce
reuse. The pattern to report is uniform: signature security rests on
nonce uniqueness and unpredictability exactly as AEAD security rests
on nonce uniqueness.

### RSA padding oracles and scheme confusion

| Scheme / flaw | Oracle or attack shape | Modern expectation |
|---|---|---|
| RSA PKCS#1 v1.5 encryption (Bleichenbacher, 1998) | Server distinguishes conforming from non-conforming decrypted blocks; adaptive queries narrow the plaintext interval | OAEP for encryption; v1.5 decryption endpoints treated as oracle suspects |
| Manger's attack on OAEP | A single-bit oracle (whether the decrypted integer is below a bound) suffices when error handling leaks it | Uniform errors; constant-time decoding in maintained libraries |
| Textbook RSA (no padding) | Deterministic, malleable: multiplying ciphertext by `s^e` multiplies plaintext by `s` | Never acceptable for encryption |
| PKCS#1 v1.5 signatures with lax verification | Parser accepts trailing garbage after the DigestInfo structure; forgery with small public exponent in classic variants | Strict verification in a maintained library; PSS where the ecosystem allows |
| Same RSA key for encryption and signing | Cross-protocol oracle: decryption service becomes signing oracle or vice versa | Separate keys per purpose, enforced by key-usage metadata |
| Small private exponent / shared primes | Mathematical key recovery from public material | Keys generated by maintained libraries at approved sizes; check modulus GCD across a fleet where in scope |

Query counts separate these from CBC oracles: Bleichenbacher-style
attacks historically need very large query volumes, so the assessor
usually proves the oracle's existence and reliability on a test
ciphertext and reports decryptability as a bounded claim with the
throttling context, rather than running the full interval narrowing
against production.

### Compression oracles: when length is the leak

If plaintext is compressed before encryption, ciphertext length leaks
how well a guessed string compresses against secret data in the same
compression context. CRIME (TLS compression), BREACH (HTTP response
compression reflecting attacker input beside a secret), and related
length-oracle work share one precondition set:

1. Attacker-controlled input and a secret share a compression context.
2. The attacker can trigger many encryptions with chosen guesses.
3. Ciphertext (or response) length is observable per guess.

Assessment is by construction review plus a small length experiment on
test data: submit guesses of equal length, one matching a known test
secret's prefix and one not, and compare lengths over repetitions.
Defences are equally structural: disable compression where secrets and
reflected input mix, separate secrets into their own responses, add
length randomisation/padding, or rate-limit the guessing channel.
Report which precondition was actually demonstrated; a compressed
response with no reflected input is not BREACH.

### Timing oracles: measuring honestly

Timing claims fail more often from method than from physics. A
defensible timing measurement has all of the following:

| Requirement | Practice |
|---|---|
| Interleaving | Alternate the two classes (valid-padding vs invalid) request by request, so drift and load affect both equally |
| Repetition | Enough samples per class that the median is stable; report the count |
| Statistic | Compare medians and spread, not single fastest/slowest samples |
| Effect size | State the gap in absolute time and as a fraction of total response time |
| Controls | Same endpoint, same size, same session state; only the padding validity differs |
| Network honesty | Local/lab measurement and remote measurement are different claims; label which one was made |
| Negative control | Two classes that should not differ, measured the same way, to prove the harness does not invent gaps |

Constant-time comparison of MACs and tokens is the corresponding
defence, and it only counts when the comparison covers the full value
with no early exit and no length leak that matters for the secret's
format. Where a maintained library offers a constant-time compare
primitive, the finding's remediation names it.

### Randomness assessment: entropy arithmetic

Length is not entropy. The assessor computes effective space size from
the generation process, then compares it with the guessing channel:

| Artefact | Nominal size | Effective space question | Guessing channel |
|---|---|---|---|
| 6-digit OTP | 10^6 | Uniform over all values, or biased? | Online attempts before expiry/lockout |
| 8-character alphanumeric token | 62^8 if uniform | Generated per character from a CSPRNG, or truncated hash of predictable input? | Online, rate-limited or not |
| UUIDv4 | 122 random bits | Actually version 4 (check version/variant bits), or time-based v1/v6? | Unguessable if truly v4 from a CSPRNG |
| Session ID, 128-bit hex | 2^128 | CSPRNG output, or hash of timestamp + counter? | Unguessable only in the first case |
| Reset token from `random()` seeded by time | Looks long | Seed space is the real space: seconds in the plausible window | Offline seed search against one captured test token |
| Salt, 64-bit, unique per record | 2^64 | Unique is the requirement; secrecy is not | Offline cracking cost per password |

Birthday arithmetic for collisions: with `b` bits of random value,
collisions become likely around `2^(b/2)` samples. That bound governs
nonce collision risk, token collision across a user base, and truncated
identifier uniqueness. State the sample volume the system will actually
reach; a 64-bit random ID is fine for thousands of records and a
collision plan is needed for billions.

Seed-window recovery, the standard proof for time-seeded generators:
request several tokens for your own test account at recorded times,
then offline, for each candidate seed in the window around those
times, run the same generator algorithm and compare outputs. A match
proves predictability and identifies the generator in one step. The
search runs entirely on your own tokens and your own hardware.

### Key derivation and context separation

| Flaw | Why it matters | Assessment check |
|---|---|---|
| Password used directly as a key | Human passwords have far less entropy than key length suggests | Identify the KDF and its work factor; estimate offline guessing cost |
| Fast hash as KDF (single SHA-256) | Billions of guesses per second on commodity hardware | Argon2id/bcrypt/scrypt/PBKDF2 with current parameters is the expectation for passwords |
| HKDF without info/context separation | Same derived key reused across purposes | Each purpose gets distinct `info` (and salt where appropriate); keys differ per context |
| Key derived from a public identifier | Anyone can recompute it | Derivation input must contain a secret; identifiers are context, not key material |
| One key for encryption + MAC + tokens | Cross-protocol composition risk | Separate keys per purpose, ideally derived from a master via a KDF with distinct labels |
| Static key across environments | Test compromise becomes production compromise | Per-environment keys; test ciphertext must not decrypt in production |
| No key versioning in ciphertext format | Rotation becomes impossible without downtime | Format carries a key ID/version; old keys decrypt-only during migration |

Envelope encryption is the scalable form: a data key per record or per
tenant, wrapped by a key-encryption key in a managed store. It bounds
nonce volume per key, makes rotation a re-wrap instead of a re-encrypt,
and gives per-tenant crypto-shredding by key destruction. When a design
encrypts everything under one long-lived key with random nonces, the
nonce-volume question from the GCM section becomes the finding.

### Algorithm agility and downgrade paths

- Version fields: ciphertext and token formats should carry an explicit
  version/algorithm identifier inside the authenticated data. An
  unauthenticated version field lets an attacker relabel a strong
  construction as a weak one.
- Downgrade acceptance: if the server accepts both AEAD and legacy CBC
  forms of a token, the security level is the legacy form. Test by
  submitting a test token in the legacy format after migration.
- Library defaults: record the exact library and version. Several
  historical breaks were default-configuration breaks (ECB defaults,
  static IV examples copied into production, insecure random defaults
  in older runtimes).
- Deprecation inventory: DES, 3DES in new designs, RC4, MD5/SHA-1 for
  integrity or signatures, and RSA keys below current approved sizes
  are recorded with data volume and migration path, not as bare names.

## Worked walkthrough

Goal: prove, end to end on a tester-owned lab artefact, that a CBC
padding oracle recovers plaintext byte by byte — then show the fixed
construction rejecting the same tampering uniformly. The lab uses a
small teaching block cipher (a Feistel network keyed with SHA-256
round functions) so the whole experiment runs with the Python standard
library alone. The cipher is a stand-in: the oracle mechanics are
identical for AES-CBC, because they depend only on CBC structure and
PKCS#7 padding, not on the block cipher's internals. Never use the
teaching cipher for real data.

```python
#!/usr/bin/env python3
"""Padding-oracle lab: CBC + PKCS#7 over a teaching Feistel cipher.

Demonstrates (1) byte-by-byte recovery of a test block through a
padding-validity oracle, and (2) encrypt-then-MAC rejecting every
tampered variant with one uniform error. Standard library only.
"""
import hashlib
import hmac
import os

BLOCK = 16
KEY = os.urandom(32)          # lab key, generated per run
MAC_KEY = os.urandom(32)      # independent key for the fixed version


def _round_fn(block: bytes, round_no: int) -> bytes:
    return hashlib.sha256(KEY + bytes([round_no]) + block).digest()[:8]


def encrypt_block(block: bytes) -> bytes:
    left, right = block[:8], block[8:]
    for r in range(8):
        left, right = right, bytes(a ^ b for a, b in zip(left, _round_fn(right, r)))
    return left + right


def decrypt_block(block: bytes) -> bytes:
    left, right = block[:8], block[8:]
    for r in reversed(range(8)):
        left, right = bytes(a ^ b for a, b in zip(right, _round_fn(left, r))), left
    return left + right


def pkcs7_pad(data: bytes) -> bytes:
    n = BLOCK - (len(data) % BLOCK)
    return data + bytes([n]) * n


def pkcs7_unpad(data: bytes) -> bytes:
    n = data[-1]
    if n < 1 or n > BLOCK or data[-n:] != bytes([n]) * n:
        raise ValueError("bad padding")
    return data[:-n]


def cbc_encrypt(plaintext: bytes, iv: bytes) -> bytes:
    data = pkcs7_pad(plaintext)
    out, prev = [], iv
    for i in range(0, len(data), BLOCK):
        block = bytes(a ^ b for a, b in zip(data[i:i + BLOCK], prev))
        prev = encrypt_block(block)
        out.append(prev)
    return b"".join(out)


def cbc_decrypt(ciphertext: bytes, iv: bytes) -> bytes:
    out, prev = [], iv
    for i in range(0, len(ciphertext), BLOCK):
        block = ciphertext[i:i + BLOCK]
        out.append(bytes(a ^ b for a, b in zip(decrypt_block(block), prev)))
        prev = block
    return pkcs7_unpad(b"".join(out))


queries = 0


def padding_oracle(iv: bytes, ciphertext: bytes) -> bool:
    """The vulnerable server: leaks whether padding was valid."""
    global queries
    queries += 1
    try:
        cbc_decrypt(ciphertext, iv)
        return True
    except ValueError:
        return False


def recover_last_block(iv: bytes, ciphertext: bytes) -> bytes:
    """Recover the final plaintext block using only the oracle."""
    prev = iv if len(ciphertext) == BLOCK else ciphertext[-2 * BLOCK:-BLOCK]
    target = ciphertext[-BLOCK:]
    intermediate = bytearray(BLOCK)   # D_K(target), learned byte by byte
    forged = bytearray(prev)
    for pad in range(1, BLOCK + 1):
        idx = BLOCK - pad
        for j in range(idx + 1, BLOCK):        # force known suffix to `pad`
            forged[j] = intermediate[j] ^ pad
        for guess in range(256):
            forged[idx] = guess
            if not padding_oracle(bytes(forged), target):
                continue
            if pad == 1:
                # Reject accidental longer padding: disturb the
                # previous byte; true 0x01 padding stays valid.
                probe = bytearray(forged)
                probe[idx - 1] ^= 0xFF
                if not padding_oracle(bytes(probe), target):
                    continue
            intermediate[idx] = guess ^ pad
            break
        else:
            raise RuntimeError(f"no valid guess at pad={pad}")
    return bytes(a ^ b for a, b in zip(intermediate, prev))


def fixed_decrypt(iv: bytes, ciphertext: bytes, tag: bytes) -> bytes:
    """Encrypt-then-MAC: verify first, one uniform error for all failures."""
    expected = hmac.new(MAC_KEY, iv + ciphertext, hashlib.sha256).digest()
    if not hmac.compare_digest(expected, tag):
        raise ValueError("invalid token")
    try:
        return cbc_decrypt(ciphertext, iv)
    except ValueError:
        raise ValueError("invalid token") from None


def main() -> None:
    secret = b"role=user;uid=1001"          # tester-owned test token
    iv = os.urandom(BLOCK)
    ciphertext = cbc_encrypt(secret, iv)
    print(f"test token: {len(secret)} bytes, ciphertext {len(ciphertext)} bytes")

    recovered_padded = recover_last_block(iv, ciphertext)
    print(f"oracle queries used: {queries}")
    print(f"recovered final block (with padding): {recovered_padded!r}")
    assert pkcs7_unpad(recovered_padded) == secret[-len(pkcs7_unpad(recovered_padded)):]

    # The fix: same tampering now fails uniformly, before decryption.
    tag = hmac.new(MAC_KEY, iv + ciphertext, hashlib.sha256).digest()
    assert fixed_decrypt(iv, ciphertext, tag) == secret
    rejected = 0
    for pos in range(BLOCK):
        tampered = bytearray(iv)
        tampered[pos] ^= 0x01
        try:
            fixed_decrypt(bytes(tampered), ciphertext, tag)
        except ValueError:
            rejected += 1
    print(f"fixed version rejected {rejected}/{BLOCK} tampered variants")
    assert rejected == BLOCK
    print("lab complete: oracle proven on test data; fix verified")


if __name__ == "__main__":
    main()
```

Run it with `python3 padding_oracle_lab.py`. Expected shape of the
output: the recovered final block contains the tail of the test token
plus its PKCS#7 padding bytes, the query count lands in the low
thousands at most (typically far less, since each byte needs ~128
guesses on average), and the fixed version rejects every tampered
variant with the same error. Mapping back to a real engagement: the
oracle function is the target endpoint's observable behaviour, the
query counter is the budget ledger, and the recovered block is the
proof — collected from a test token, at proof-level volume, with the
fix verified by re-running the identical tamper set.

> [!TIP]
> Structure every result as Evidence -> Finding -> Path. Here the
> evidence is the query ledger plus the recovered test block; the
> finding is unauthenticated CBC with a padding-distinguishing error;
> the path is decrypt-and-forge against any token the endpoint accepts.

## Sources & references

> **The principle:** The construction's own specification states its
> preconditions; most implementation attacks are precondition violations.

- Serge Vaudenay, "Security Flaws Induced by CBC Padding — Applications
  to SSL, IPSEC, WTLS...", EUROCRYPT 2002 — the original padding oracle
  result and its query complexity.
  Springer LNCS 2332; cite by title and venue.
- NIST SP 800-38D, "Recommendation for Block Cipher Modes of Operation:
  Galois/Counter Mode (GCM) and GMAC" (2007; revision in progress) —
  IV uniqueness requirement, the 2^-32 repeat-probability bound, the
  2^32 random-IV invocation limit, and tag-length guidance.
  https://csrc.nist.gov/pubs/sp/800/38/d/final
- IETF RFC 5116, "An Interface and Algorithms for Authenticated
  Encryption" — the AEAD contract: distinct nonce per key, associated
  data authenticated but not encrypted, failure returns no plaintext.
  https://www.rfc-editor.org/info/rfc5116/
- IETF RFC 8439, "ChaCha20 and Poly1305 for IETF Protocols" — the
  ChaCha20-Poly1305 AEAD construction and its nonce-uniqueness rule.
  https://www.rfc-editor.org/info/rfc8439/
- OWASP Cheat Sheet Series, "Cryptographic Storage Cheat Sheet" —
  authenticated modes first (GCM/CCM), encrypt-then-MAC with independent
  keys where AEAD is unavailable, ECB avoidance, CSPRNG requirements.
  https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html
- OWASP Cheat Sheet Series, "Key Management Cheat Sheet" — key
  lifecycle, separation of duties between key types, and the NIST
  SP 800-57 framing used in the derivation section.
  https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html
- NIST SP 800-90A Rev. 1, "Recommendation for Random Number Generation
  Using Deterministic Random Bit Generators" — what a CSPRNG must be,
  against which seeded general-purpose generators are judged.
  https://doi.org/10.6028/NIST.SP.800-90Ar1
- NIST SP 800-57 Part 1 Rev. 5, "Recommendation for Key Management:
  General" — key states, cryptoperiods, and separation by purpose.
  https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final
- Daniel Bleichenbacher, "Chosen Ciphertext Attacks Against Protocols
  Based on the RSA Encryption Standard PKCS #1", CRYPTO 1998 — the
  RSA padding oracle; cite by title and venue.
- IETF RFC 6979, "Deterministic Usage of the Digital Signature
  Algorithm (DSA) and Elliptic Curve Digital Signature Algorithm
  (ECDSA)" — deterministic nonce generation that removes the
  repeated-`r` failure class.
  https://www.rfc-editor.org/info/rfc6979/
- MITRE CWE-327, "Use of a Broken or Risky Cryptographic Algorithm",
  CWE-338, "Use of Cryptographically Weak Pseudo-Random Number
  Generator (PRNG)", and CWE-347, "Improper Verification of
  Cryptographic Signature" — weakness naming for findings.
  https://cwe.mitre.org/data/definitions/327.html

## Self-check
Confirm every item before closing the assessment or submitting the report:

- [ ] Target, scope, and permission were recorded before any active step.
- [ ] Every cryptographic artifact observed was inventoried with its
  algorithm, mode, and trust boundary, or marked as unknown.
- [ ] Baselines were captured and repeated before any tampering began.
- [ ] Oracle claims are backed by reliability measurements and query counts.
- [ ] All proofs used test accounts and test data only.
- [ ] Nonce and IV verdicts state sample size and key context.
- [ ] Randomness verdicts state sample size, method, and whether prediction
  was actually demonstrated or only suspected.
- [ ] Each finding follows Evidence -> Finding -> Path with redacted,
  retrievable evidence.
- [ ] Negative results are reported with the coverage behind them.
- [ ] Remediation names a concrete replacement construction for each flaw.
- [ ] Recovered keys or plaintext were handled and destroyed or handed
  over exactly as the authorization record directed.
- [ ] Retest criteria are written for every confirmed finding.
- [ ] No production user data was decrypted, predicted, or forged.
- [ ] Query volumes stayed within the agreed budget, or deviations were
  recorded and explained.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
