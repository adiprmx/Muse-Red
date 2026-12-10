# JWTs, Step by Step: Understanding and Testing JSON Web Tokens

*You are here: Library ▸ Auth & Identity ▸ Tokens & Sessions — up to the [Tokens & Sessions index](README.md) · [Auth branch](../README.md) · [Library front door](../../README.md)*
**Level:** <kbd>Going deeper</kbd> — assumes the trunk foundations (Library chapters 01–03); every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"] --> B["Auth & Identity"]
    B --> C["Tokens & Sessions"]
    C --> D["JWTs, Step by Step"]
```


From the foundations you know the basic shape of the modern web: a browser or an app sends requests, and a server answers them. One idea from the trunk carries this whole chapter: HTTP, the protocol those requests travel in, has no memory. Each request arrives alone, and the server, on its own, does not know that this request came from the same person who logged in a minute ago. So applications hand the visitor a <mark>token</mark> — a small piece of text the visitor's app presents with every request, the way you show a wristband every time you re-enter a venue instead of buying a ticket again. The most common token format on the modern web is the JSON Web Token, the JWT. This chapter takes one genuine token apart, slowly and by hand, until you can see exactly what it claims and what proves those claims; then it walks, story by story, through the classic ways real systems have failed to check that proof — and finishes on the defender's side, showing how each failure is prevented and detected.

> [!NOTE]
> **At a glance:** A JWT is three pieces of text — a header, a set of claims, and a signature — and every failure in this chapter is a server accepting claims whose signature did not prove them.
> - The walk: decode a genuine token by hand, then map how the server verifies by changing one thing at a time.
> - The failures: alg=none, RS256-to-HS256 confusion, weak secrets, kid injection, tokens carrying their own keys, and signatures nobody checked.
> - The defence: the server pins the algorithm and the keys, validates every claim on every request, and retests with forged tokens.


**Before you start:** you need the trunk foundations first — [01 · How the web works](../../01-foundations-how-the-web-works.md) and chapters 02 and 03 in the same Library root folder, which cover how a request reaches a server, what headers are, and how responses come back. Everything newer than that — signatures, keys, encoding — is explained in ordinary words at first use in this chapter. You also need permission: everything here is written for systems you own or are explicitly authorized to test, with test accounts created for the work.

> [!CAUTION]
> **The gate:** Decoding a token you were given is one thing; forging one is another, and only the written scope makes the second one testing instead of trespassing.

**The full reference:** this chapter is the guided walk; the complete, dense reference it is drawn from — every attack family in depth, the lab scripts, the full key-management assessment — is the skill file: [Arsenal/auth/offensive-jwt/SKILL.md](../../../Arsenal/auth/offensive-jwt/SKILL.md). When this chapter walks one path, the skill is where the whole map lives.

## First, the permission gate — in plain words

> **The big idea:** Reading and forging are different acts, and only the written scope authorizes the second.

Before any token is touched, the operator — the authorized tester in this story — records the work in writing:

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

The rules that follow from that record, in everyday language:

- A token you can decode is not permission to forge one. Reading and forging are different acts, and only the scope authorizes the second.
- Forge tokens that impersonate only your own test accounts by default. Proving that the server accepts *your own* account with an elevated role proves the flaw completely; impersonating a real user adds harm, not evidence.
- Never use a cracked secret or a forged token to reach real user data. Stop at the first protected response that proves acceptance.
- Treat every captured token as a live credential — because that is what it is. Store it securely, redact it in reports, and never paste a real token into a third-party online decoder website: whoever runs that site would then hold your credential.
- Crack secrets only against tokens issued for the engagement, and run the cracking on your own hardware, never against the live server.
- If a forged token unexpectedly grants access beyond the test scope, stop, preserve the evidence, and notify the escalation contact before continuing.
- Keep a <mark>mutation log</mark>: every token variant you send, the endpoint you sent it to, and the response. JWT findings are only credible when they are reproducible, and the log is what makes them so.

One distinction to fix in your mind before we begin, because blurring it produces bad reports. Three different results are often confused: a token can be *decoded* (that is by design, and is not a finding), a token can *contain sensitive data* (that is an exposure finding), and a modified or forged token can be *accepted* (that is an authentication bypass). Only the third proves a verification failure. This chapter is mostly about the third — and about understanding the first well enough to attempt it honestly.

```diff
- A token can be decoded — that is by design, and is not a finding
+ A modified or forged token can be accepted — that is an authentication bypass
```

## What a JWT actually is

> **The big idea:** Encoding is not encryption — anyone can reverse it with no key and no permission.

A JSON Web Token is three pieces of text joined by two dots:

```text
header.payload.signature
```

That is the entire format. Each piece is <mark>base64url-encoded</mark>, a phrase worth unpacking in plain words. Base64 is a way of writing arbitrary bytes — the raw ones-and-zeroes data a computer works with — using only ordinary printable characters, so the data can travel safely inside text formats like a web address or a header. Base64url is its URL-safe dialect: two characters that would cause trouble in addresses are swapped for safer ones, and the padding characters plain base64 adds at the end are dropped. Encoding is not encryption and not protection of any kind: anyone can reverse it with no key and no permission, the way anyone can read a notice written in a public alphabet. Keep that sentence in mind; half the misunderstandings in this field die right there.

The three pieces, one at a time:

- The **header** is a small JSON object — JSON being the structured text format, built from named fields and values, that web APIs use everywhere. The header names the *algorithm* used to sign the token and may carry hints about which key verifies it. "Algorithm" here means the exact mathematical recipe; the names you will meet, like `HS256` and `RS256`, are explained below.
- The **payload** is another JSON object: the <mark>claims</mark>. A claim is simply a statement the token makes — who this is about, who issued it, when it expires. Claims are assertions, not facts; whether they deserve trust depends entirely on the third piece.
- The **<mark>signature</mark>** is the proof. It is computed over the first two pieces — over the exact encoded text `header.payload` — using a key. If anyone changes so much as one character of the header or payload, the signature no longer matches, and a server that checks properly will refuse the token.

> [!IMPORTANT]
> Two words that sound alike and must not be merged: **signing** and **encryption**. Signing proves *origin and integrity*: "the holder of this key produced this, and it has not been altered." It hides nothing — the payload stays readable by everyone. Encryption proves *confidentiality*: "only the holder of this other key can read this." It is about hiding content. A signed token is a sealed envelope with a glass window; an encrypted token is an opaque envelope. Most JWTs in the wild are signed, not encrypted, which is why the reading you are about to do is possible at all.

```diff
- Signing a token hides its payload from readers
+ Signing proves origin and integrity — the payload stays readable by everyone
```


The specifications — the public rulebooks, called RFCs — give these two shapes names. A signed token is a **<mark>JWS</mark>** (JSON Web Signature, RFC 7515), and it has the three segments you just met. An encrypted token is a **JWE** (JSON Web Encryption, RFC 7516), and it has *five* segments, because encryption needs extra pieces: the key-wrapping information and the initialization material, terms the defender section revisits briefly. The base JWT specification itself is RFC 7519. When a later section says "the RFC 8725 checklist," that is the Best Current Practices document — the rulebook that collects, in one place, how verifiers must behave to avoid every failure story in this chapter.

The algorithm names decode plainly once you see the pattern. `HS256` means an HMAC — a keyed fingerprint, computed with one shared secret — using the SHA-256 hash function. It is <mark>symmetric</mark>: the same secret signs and verifies, so every verifier must hold the secret itself. `RS256` means a signature made with RSA, an <mark>asymmetric</mark> system with two different keys: a private key that signs and is kept secret, and a public key that verifies and can be given to anyone. `ES256` is the same asymmetric idea built on elliptic-curve mathematics instead of RSA. Symmetric versus asymmetric is the single most important fork in this chapter: several classic disasters happen precisely where a system confuses the two.

## Decoding a real token by hand

> **The big idea:** Claims are assertions, not facts; whether they deserve trust depends entirely on the signature.

Enough anatomy — let us read one. This is a genuine token of exactly the shape the skill works with, issued for a test account:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciIsImV4cCI6MTc2NTU4NDAwMH0.fqfkMS8tjJq2k4IWI1Qiw94P95pfJYr0D9sVRKEP6aA
```

Split it at the dots. Three segments. Now decode the first segment from base64url — locally, on your own machine, never on a website, per the gate above. It reads:

```json
{"alg":"HS256","typ":"JWT"}
```

The header says: this token was signed with HS256 — the symmetric, shared-secret recipe — and its type is `JWT`. Decode the second segment:

```json
{"sub":"test-acct-02","role":"user","exp":1765584000}
```

The payload makes three claims. `sub`, the *subject*, says this token is about the account `test-acct-02`. `role` is a custom claim — not one of the standard registered names, but one this application chose for itself — saying the account's role is `user`. And `exp`, the *expiry*, says the token stops being valid at a moment given as a count of seconds since the standard epoch (the counting point all computer timestamps share, midnight at the start of 1970 in UTC); this value lands on 13 December 2025, 00:00:00 UTC. The third segment is the signature: 32 bytes of HMAC output, base64url-encoded. You cannot decode meaning from it; it is not text. Its job is only to match or not match when the server recomputes it.

The registered claim names — the standard vocabulary the RFC defines — are worth meeting once, in a group, because the claim-testing story later edits them one by one:

| Claim | Name in full | What it asserts |
|---|---|---|
| `iss` | Issuer | Who signed and issued this token |
| `sub` | Subject | Who or what the token is about |
| `aud` | Audience | Which service this token is intended for |
| `exp` | Expiration time | The moment after which it must be refused |
| `nbf` | Not before | The moment before which it must be refused |
| `iat` | Issued at | When it was created |
| `jti` | JWT ID | A unique identifier for this token |

Header fields have their own small vocabulary. `alg` you know. `typ` is the token type. `kid`, the <mark>key ID</mark>, tells the server which key to verify with — an innocent-looking label that becomes a whole attack story later. And three fields tell the server where to *fetch* the key or which key the token itself carries: `jku` (a URL of a key set), `x5u` (a URL of a certificate), and <mark>`jwk`</mark> (the key itself, embedded). Remember those three. A token that arrives carrying its own verification key, or directions to fetch one, is a stranger handing you the reference letter they wrote about themselves — and some servers, historically, have accepted exactly that.

> [!TIP]
> The operator's first working phase mirrors what you just did, at slightly larger scale: create test accounts at each privilege level available, capture genuine tokens for each account and each token type, decode header and payload locally, and record the algorithm, key ID, type, and every claim — plus lifetimes, issuers, and audiences. Then map which endpoints accept which token types. No attacks yet. You cannot recognize an abnormal acceptance until you know, precisely, what normal looks like.

```mermaid
flowchart TD
    A["Decode a real token by hand"]
    B["Step 1 · Map how the server verifies"]
    C["Stories 1-3 · none, confusion, weak secret"]
    D["Stories 4-6 · kid, own key, unchecked signature"]
    E["The wider map: services, structure, lifecycle"]
    F["The defender's half"]
    G["Reporting and retest"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

## Step 1 — Map how the server verifies, by changing one thing at a time

> **The big idea:** The server's accept/reject behaviour is a map of its verification logic, and each mutation is a surveyor's pin.

Testing JWT security is methodical rather than exotic, and this phase is the method in its purest form. The operator sends a series of tokens to a protected endpoint — an endpoint that refuses requests without a valid token — and records exactly what the server does with each:

1. Send the genuine token. Record the baseline success response. This is what acceptance looks like.
2. Send the same token with one character of the final signature corrupted. A healthy server rejects it: the signature no longer matches.
3. Send the token with one character of the payload changed, signature untouched. A healthy server rejects it for the same reason — the signature was computed over the original payload, not this one.
4. Send the token with the signature segment removed entirely. A healthy server rejects it, because there is nothing to verify.
5. Record the exact error, status code, and timing for each rejection.

> [!TIP]
> Why record errors so carefully? Because error differences reveal how much of the verification pipeline ran. A rejection that says "algorithm not allowed" tells you the server inspected the algorithm and stopped early. A rejection that says "signature verification failed" on a token whose signature was *absent* tells you something stranger — that the verifier wandered deep into signature checking with no key at all — and it often identifies the software library and its version family. The server's accept/reject behaviour is a map of its verification logic, and each mutation in this phase is a surveyor's pin.

The working direction for everything that follows is from least invasive to most: claim edits with an invalid signature first, then unsigned tokens, then re-signed tokens, then attacker-keyed tokens. Each accepted mutation narrows the forgery that will work. And the proof standard never changes: impact is proven only with test accounts you own, and one accepted forged request is a complete proof. You stop there.

```mermaid
flowchart TD
    A["Token arrives at a protected endpoint"]
    B["Read the header: algorithm and key ID"]
    C{"Is the algorithm on the server allow-list?"}
    D["Reject: algorithm not allowed"]
    E["Load the pinned key for that algorithm"]
    F["Recompute the signature over header.payload"]
    G{"Does the signature match?"}
    H["Reject: signature verification failed"]
    I["Validate every claim: expiry, issuer, audience, type"]
    J{"Do all claims check out?"}
    K["Reject: claim validation failed"]
    L["Accept the request"]
    A --> B
    B --> C
    C -->|"no"| D
    C -->|"yes"| E
    E --> F
    F --> G
    G -->|"no"| H
    G -->|"yes"| I
    I --> J
    J -->|"no"| K
    J -->|"yes"| L
```


## Story one — the algorithm that means "no signature": alg=none

> **The big idea:** A token that chooses none has chosen "do not check me" — and a server that honours the choice accepts anything.

The header field `alg` exists so the verifier knows which recipe to check the signature with. One value in the registry was never meant for real deployments: `none`, which means *no signature at all* — the token asks to be taken on its word.

The failure story writes itself. If a server reads the algorithm from the token — letting the token choose its own verification method — then a token that chooses `none` has chosen "do not check me." Anyone can then write any claims they like: any subject, any role, any expiry, with an empty signature segment, and a server that honours the choice accepts the lot.

```diff
- The header is a safe place to learn how a token should be verified
+ The server pins the algorithm in its own configuration; the token never chooses how it is judged
```


The variants the operator tests, and what each one probes:

| Variant | Header change | Signature segment | Signal of success | Edge case |
|---|---|---|---|---|
| Classic none | alg set to none | Empty, trailing dot kept | Protected endpoint returns 200 | Some servers reject empty but accept missing segment |
| Case variants | None, NONE, nOnE | Empty | Acceptance on any variant | Strict libraries compare case-sensitively and are safe |
| Missing signature | alg unchanged | Segment removed | Acceptance means signature never checked | Some gateways strip empty segments before the app |
| Blank signature | alg unchanged | Whitespace or null byte | Acceptance | Rare parser quirk; note the exact bytes used |
| none with kid | alg none plus a valid kid | Empty | Acceptance shows kid lookup precedes alg checks | May indicate a custom verifier |

Two construction details matter. First, keep the trailing dot: the token still has three segments, the third simply being empty — `header.payload.` — unless the variant being tested is specifically the missing-segment form. Second, build these tokens by hand, encoding exactly the header JSON you want, rather than with a JWT library: libraries refuse to emit malformed headers, and the malformation is the test.

The deeper battery in the skill probes each layer that could catch the attack separately — the JSON parser, the algorithm comparator, and the signature-segment parser — with constructions like whitespace-padded algorithm values (`"alg":" none"`), a Unicode escape inside the JSON (`"alg":"non\u0065"`, where the escape spells the final letter), duplicate `alg` keys in one header object (two values, and different parsers disagree about which wins), and extra or missing dots that split-based parsers miscount. Each variant is its own logged mutation, because a rejection tells you *which layer* caught it only if you changed one thing.

Interpretation discipline for the results: a 401 response — the standard "unauthorized" status — carrying "algorithm not allowed" means the allow-list ran, which is healthy. A 401 carrying "signature verification failed" on an alg=none token means the verifier proceeded into signature checking with no key; record the exact error string. And a distinct, healthy negative is worth reporting as a negative: a server that pins its algorithm and rejects `none` cleanly deserves that on the record.

The dedicated JWT command-line tool the skill standardizes on, jwt_tool, generates the none variants for you:

```bash
# Exploit: alg=none attack — emits none variants of the token
python3 jwt_tool.py "$TOKEN" -X a

# Exploit: null signature — strips the signature, keeps the original alg
python3 jwt_tool.py "$TOKEN" -X n
```

> [!NOTE]
> Mode discipline, in the skill's own terms: <kbd>-X a</kbd> and <kbd>-X n</kbd> output *candidate* tokens — they do not send them. Each emitted variant still goes through your mutation log and one-at-a-time submission, because jwt_tool emits several encodings and only the per-variant responses tell you which parser layer reacted.

## Story two — the public key that became a secret: RS256 to HS256 confusion

> **The big idea:** The server has been made to treat a published value as a secret, so anyone can sign anything.

This is the most instructive failure in the chapter, so take it slowly.

Recall the fork: RS256 is asymmetric. The issuer signs with a private key it keeps, and every verifying service uses the *public* key — public precisely because it is safe to share. It is published, on purpose, at a standard address: the <mark>JWKS endpoint</mark>, `/.well-known/jwks.json`, where JWKS (JSON Web Key Set) is simply the published list of verification keys in JSON form. Anyone may fetch it. That is the design, and the design is sound.

HS256 is symmetric: one shared secret both signs and verifies.

Now the bug. Suppose the verifier, instead of insisting "tokens here are RS256 and are checked with this RSA public key," asks the token which algorithm it used — and suppose its verification routine accepts one key object for all algorithms. An attacker fetches the public key (legitimately — it is public), changes the token's header to say `HS256`, and signs the token with HMAC *using the public key's bytes as the shared secret*. The server, following the token's instruction, verifies an HMAC using its RSA public key as the secret — and the signature matches, because the attacker used exactly the same bytes. The server has been made to treat a published value as a secret. Anyone can sign anything.

The test, step by step:

| Step | Action | What it proves |
|---|---|---|
| 1 | Obtain the public key from the JWKS endpoint, a certificate, or docs | The key material is public, as designed |
| 2 | Re-encode the key exactly as the server-side library would load it | Byte format is the usual failure point |
| 3 | Set alg to HS256 and sign the token with the public key bytes | Tests whether the verifier follows token alg |
| 4 | Submit to a protected endpoint | Acceptance proves key-type confusion |
| 5 | Vary key formatting (PEM with/without headers, trailing newline) | Identifies the exact library behaviour |

> [!WARNING]
> Step 2 deserves its own paragraph, because it is where honest testers wrongly conclude "not vulnerable." An RSA public key can be written down in several byte formats: the PEM block — the text form with `-----BEGIN PUBLIC KEY-----` header and footer lines — exactly as published, with or without its final newline; with different line-ending characters; as the raw base64 body with no header or footer; or as DER, the binary form of the same structure. HMAC does not care about any of this structure — it treats its secret as an opaque pile of bytes — so the attack only works if the pile you sign with is *byte-for-byte* the pile the server's key loader produces. The skill prescribes trying six formats, in order, each as a separate logged mutation: the PEM exactly as published; the same with the trailing newline stripped; the same with CRLF line endings; the raw base64 body; the DER bytes of the SubjectPublicKeyInfo (obtainable with `openssl pkey -pubin -in pub.pem -outform DER`); and, if the server exposes the key as a JWK, the exact serialization its loader would rebuild. jwt_tool automates the attempt with the target's public key file:

```bash
# Exploit: key confusion (RS->HS) — needs the target's public key file
python3 jwt_tool.py "$TOKEN" -X k -pk lab-public.pem
```

`-X k` tries the public key in the encodings it knows; if it fails, the manual byte-format iteration above is the fallback, not a dead end.

And the failure analysis, stated with the honesty the skill demands: if all six formats are rejected with *signature* errors (rather than algorithm errors), the verifier probably does pin the algorithm per key — but you have not proven it, because a key-typed verifier and a wrong-byte-format attempt produce identical responses. Report "confusion not achieved across six key encodings," never "not vulnerable," unless you also hold an algorithm-rejection error for the HS256 header itself. The conditions that make success likely or unlikely, for the report:

| Condition | Likelihood of success | Notes |
|---|---|---|
| Server selects algorithm from the token header | High | Root cause of the classic confusion attack |
| Library API takes one key object for all algorithms | High | Common in older or loosely typed stacks |
| Server pins the algorithm in configuration | Low | Correct defence; record as a negative |
| Separate keys per algorithm enforced by key ID | Low | kid binding to key type defeats confusion |

The root cause, named by RFC 8725 sections 3.1 and 3.2: verifiers must use an explicit <mark>allow-list</mark> of algorithms and must not let the token select among key types. Every story in the next sections is a different way of smuggling that same influence — the token choosing how it will be judged — past a verifier that only looks compliant.

## Story three — the secret that was guessable: weak-secret cracking

> **The big idea:** Cracking succeeds against provenance, not against entropy.

Return to our decoded token. It is HS256: one shared secret signs and verifies. That design is legitimate — many systems use it well — but it concentrates all security into one question: *how strong is the secret?*

If the secret is a long, randomly generated value, the answer is "strong enough that guessing is hopeless." If the secret is a word a human picked — a product name, a tutorial's example value, the word `secret` itself — then anyone holding one genuine token can play an offline guessing game, and the game is rigged in the guesser's favour. Here is why. The signature is a fingerprint of `header.payload` under the secret. Given a genuine token, a guesser can take a candidate secret, recompute the fingerprint on their own machine, and compare. Match: the secret is found, and it can now sign *anything*. No match: guess again. The server is never involved, so nothing is logged, nothing is rate-limited, and millions of candidates can be tried. That is what "<mark>offline</mark>" buys the attacker, and it is why the defence is <mark>entropy</mark> — genuine randomness — rather than vigilance.

> [!WARNING]
> The operator's method, in order. First, a short list of default and vendor-documented secrets — few and cheap to test. Then secrets derived from the target: product name, company name, hostnames, values seen in public configuration or error messages. Then a real dictionary attack, time-boxed, with a standard password wordlist. And throughout, one verification habit: before trusting the setup, confirm it recovers a secret you control, on a token you made yourself. A mis-encoded input file fails silently as "no hits," and a silent failure looks exactly like a strong secret.

Where weak secrets actually come from — the provenance table the skill builds the candidate list from:

| Provenance | Concrete examples of the pattern | Where you lawfully find them |
|---|---|---|
| Framework/tutorial defaults | `your-256-bit-secret` (the jwt.io debugger default), `secret`, `mysecret`, `changeme`, `supersecret` | jwt.io defaults, library README examples, getting-started guides for the identified stack |
| Copied example code | Secrets appearing verbatim in high-traffic tutorials and Q&A answers for the target's framework | Public code search for the framework's signing call with a string literal |
| Environment leakage | `.env` files, `docker-compose.yml`, CI variables committed to public repos of the target organisation | In-scope public repositories and exposed-config findings from the wider assessment |
| Mobile/desktop client bundles | The secret shipped inside an APK/IPA/JS bundle because the client also "verifies" tokens | Static analysis of the in-scope client application |
| Target-derived | Product name, company name, hostname, project codename, with year/case/suffix mutations | Engagement knowledge; feed through hashcat rules rather than by hand |
| Cross-environment reuse | The staging secret, obtained legitimately from a staging token in scope, tried against production | Your own staging test accounts |

Cracking succeeds against provenance, not against entropy — that sentence is the section in miniature. The tooling the skill prescribes is hashcat, the standard password-recovery tool, whose mode <kbd>16500</kbd> is dedicated to JWTs: it takes the complete token as its input and tests candidate secrets by recomputing the HMAC and comparing signatures, handling HS256, HS384, and HS512 automatically based on signature length.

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

The operational notes that separate a real run from theatre:

- Verify the rig first: mint a token with a secret you choose, confirm hashcat recovers it from a wordlist containing that secret, and only then run against the captured token.
- The token in the hash file must be byte-exact: no trailing whitespace beyond the newline, no line wrapping from a terminal paste. Check its length against the token length you expect.
- Time-box and record the run: wordlist name and size, ruleset, duration, and candidate rate go in the report, so "not cracked" is quantified — not in N candidates over T hours at a measured rate — never stated as a strength claim.
- HS512 is not meaningfully harder to crack than HS256 for a weak secret: the bottleneck is candidate count, not the hash width. Do not let a report imply otherwise.

jwt_tool performs the same attack without GPU acceleration; it is the right tool for small curated lists, where hashcat's startup cost is pointless, and it verifies a found secret against the token in the same run:

```bash
# Dictionary crack against a captured token
python3 jwt_tool.py eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciJ9.gtqRWTFzLXgWQVwekJIDi1Zh_yA2P6rmA1KEz8k2cRU -C -d /usr/share/wordlists/rockyou.txt

# Verify a single candidate secret against the token
python3 jwt_tool.py eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciJ9.gtqRWTFzLXgWQVwekJIDi1Zh_yA2P6rmA1KEz8k2cRU -C -p 'your-256-bit-secret'
```

And when a secret falls, the confirmation order matters: re-sign the *unmodified* genuine token with the recovered secret and confirm the server accepts it, *before* changing any claim. That way, if a later forged token is rejected, you know the rejection is about the claim, not about your signing. Interpretation of the outcome, for the report:

| Observation | Interpretation |
|---|---|
| Secret found in a small wordlist within minutes | Secret is human-chosen and weak |
| Secret equals a documented default | Deployment never changed the example config |
| Same secret works across environments | Secret reuse; rotation and scoping failure |
| No hit after a time-boxed large list | Report as "not cracked within effort", never as "strong" |

Record the secret's source category in the report — "the secret was the jwt.io example default" is an actionable finding with an obvious fix — and never the raw secret value in shared channels.

## Story four — the label that chooses the key: kid injection

> **The big idea:** The attacker is no longer choosing a key — they are programming the lookup.

The `kid` header — the key ID — exists so a server holding several keys can pick the right one. In itself it is a label. The danger is in how the label is *used*: key lookup is implemented with whatever the stack makes easy — a database query, a file path, a map lookup, occasionally a shell command in legacy tooling — and if the attacker's label flows into that machinery unsanitized, the attacker is no longer choosing a key. They are programming the lookup.

**SQL injection through kid.** If the lookup is built by gluing the label into a database query — in effect, "select the key whose ID is '<kid>'" — then a kid carrying SQL grammar can rewrite the query so the database returns a string the attacker chose as the verification key:

```text
' UNION SELECT 'attacker-controlled-secret' -- 
```

The attacker then signs the token with that exact string as the HMAC secret, and the server verifies it against the very value its own database was tricked into returning. The proof standard is acceptance of a token signed with the injected string, or a database error that changes when the quote is balanced versus unbalanced. Do not extract table data; the injection point is the finding. (If the SQL injection craft itself is new to you, this Library's SQL injection walkthrough teaches it from the database's point of view.)

**Path traversal through kid.** If keys are loaded from files named by the label — conceptually `keys/<kid>.pem` — then a kid containing `../` sequences, the "go up one folder" spelling every filesystem understands, walks out of the key folder. A kid of `../../../../dev/null` points at the empty file every Unix-like system has, making the verification key the empty byte string; a traversal to any file whose content is known and stable does the same with that content. Sign with the exact file bytes — including whether a trailing newline is present, which you determine by trying both. This route doubles as a file-existence oracle: the difference between "file exists, wrong key" and "file missing" errors leaks which paths exist, even when no signature ever validates.

**Command injection through kid.** Rare in modern stacks, present in shell wrappers and legacy key-fetch scripts: kid values containing `;`, `$(...)`, or backtick markers — the spellings that make a shell run a second command. The proof standard is a timing or error difference only, or an out-of-band lookup to a domain you control. Stop at the first signal.

> [!NOTE]
> **Fallback quirks.** In loosely typed stacks, kid values like `__proto__`, an empty string, or JSON non-strings — a number, an array, an object in the header where a string belongs — can hit fallback branches: the default key, the first key in the set, or no key at all with verification skipped. Send each as its own mutation and record which branch the error message implies.

The summary table, at proof level:

| Variant | Technique at proof level | Signal | Edge case |
|---|---|---|---|
| Path traversal kid | kid containing ../ sequences toward a known empty or predictable file | Token signed with empty or known content accepted | Only test with benign known-content files |
| SQL injection kid | kid containing a quote and a UNION-style marker | Server error or acceptance with attacker-known key value | Error-based evidence is enough; do not extract data |
| Command injection kid | kid containing shell metacharacters | Timing or error change | Stop at the first behavioural signal |
| Empty / missing kid | Remove kid entirely | Server falls back to a default key | Fallback key may be a documented default |
| Unknown kid | Random kid value | Server ignores kid and uses its only key | Harmless alone; matters with multi-key stores |
| kid to attacker key file | kid as a URL or absolute path to hosted content | Server loads attacker key material | Rare, but critical when present |

The root cause, one more time, is trust in an attacker-controlled header field. The `kid` reaches more sinks — more kinds of machinery — than any other header field, which is why the skill tests it even when the algorithm tests come back clean. Skipping kid because `none` failed is one of the classic mistakes in this work.

## Story five — the token that brings its own key: jwk, jku, x5u, x5c

> **The big idea:** The verifier checks the token against the key the token itself supplied — a self-signed assertion of its own authenticity.

The confusion family reaches its purest form here. Four header parameters let a token influence *where its verification key comes from*:

- **`jwk`** embeds the public key in the token itself (RFC 7515 section 4.3).
- **`jku`** gives a URL where the key set can be fetched (RFC 7515 section 4.2).
- **`x5u`** gives a URL where a certificate can be fetched.
- **`x5c`** carries a certificate chain inline, in the header.

Each exists for narrow, legitimate rollover designs. Each is catastrophic when a general-purpose verifier honours it for arbitrary tokens, for the same reason in every case: the attacker generates a fresh key pair, signs with the private half, supplies or points to the public half, and the verifier checks the token against the key the token itself supplied — a self-signed assertion of its own authenticity. No server-side key material is involved at all.

The embedded-`jwk` test is the shortest story in this chapter: generate an RSA key pair (and, separately, an elliptic-curve P-256 pair) for the engagement; build a token for your test account; sign it with the private key; embed the public key as the `jwk` header; submit. Acceptance is a complete verification bypass. A degraded variant is worth one more mutation: embed a `jwk` whose `kid` matches a legitimate server key ID — some verifiers look the ID up, find nothing contradictory, and still fall back to the embedded key. Any verifier that accepts an embedded `jwk` from an untrusted token fails RFC 8725 section 3.2 outright; there is no legitimate configuration in which a public API should honour it.

The URL variants add a second dimension. The test battery, in escalating order:

| Test | Construction | What it distinguishes |
|---|---|---|
| Plain redirect | `jku` set to your hosted JWKS URL, token signed with your key, matching `kid` in both | No allow-list at all |
| Subdomain lookalike | `jku` on `issuer.example.evil.example` or `evil-issuer.example` | Allow-list implemented as substring/suffix match on the string rather than parsed-host comparison |
| Allowed-host path abuse | `jku` on the real issuer host but a path you control (open redirect, user-content path, misconfigured bucket) | Host-only allow-list with no path constraint |
| Redirect chain | Your URL on an allowed host 302-redirects to your JWKS elsewhere | Fetcher follows redirects without re-validating the final URL |
| URL parser quirks | `https://issuer.example@evil.example/jwks.json`, embedded credentials, `@` confusion, trailing-dot hostnames, mixed case scheme | String-prefix checks vs. real URL parsing |
| Scheme downgrade | `http://` instead of `https://` on an allowed host | Fetcher accepts plaintext key transport |

Proof discipline for this family: use a fresh key pair created for the engagement, impersonate only your test account, and log the target fetching your JWKS — that fetch, recorded by your own server with its source address, user-agent, and timing, is strong evidence the server trusted the header, and it identifies which component did the fetching. jwt_tool's inject mode is how such hand-built tokens are assembled non-interactively, signing with a key you supply:

```bash
# Inject claims non-interactively and sign the result with a known
# secret (lab work): -I selects inject mode, -pc/-pv set payload claims
python3 jwt_tool.py "$TOKEN" -I -pc sub -pv test-acct-02 -pc role -pv admin -S hs256 -p 'lab-secret'
```

> [!WARNING]
> And even when key substitution itself fails — the fetched keys rejected because the `kid` does not match, or certificate chain validation runs — the *fetch* may still be a finding. A verifier that fetches arbitrary URLs from token headers can be pointed at internal addresses in an explicitly in-scope environment — cloud metadata endpoints, internal administration ports — turning the JWT check into a server-side request forgery primitive, a way of making the server send requests the attacker cannot send directly. Log every fetch your server receives; the report describes the oracle honestly, whether or not the forgery completed.

The `x5c` variant mirrors embedded `jwk` with one format trap: the certificates in `x5c` are base64 — standard base64, *not* base64url — of the DER certificate, per RFC 7515. Generate a self-signed certificate for your own key, place it in `x5c`, sign with the private key. It succeeds only if the verifier extracts the public key from the leaf certificate without validating the chain to a trusted root — but that is exactly what several library "get key from header" helpers did historically, because `x5c` looks authoritative. Test both a self-signed leaf and a leaf under a self-issued certificate authority you create; acceptance of either is a full bypass, and acceptance of the chain variant but not the leaf tells you partial chain logic exists.

For completeness, the tamper mode of jwt_tool is the workbench for the claim-editing story that follows — it edits claims and headers interactively and re-signs with a key you supply:

```bash
# Tamper mode: interactive claim/header editing, re-signs with a key you
# supply with -p (password/secret) or -pr (private key file)
python3 jwt_tool.py "$TOKEN" -T
python3 jwt_tool.py "$TOKEN" -T -p 'your-256-bit-secret'

# Decode and fingerprint a token (also fingerprints likely hashcat mode)
TOKEN='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LWFjY3QtMDIiLCJyb2xlIjoidXNlciJ9.gtqRWTFzLXgWQVwekJIDi1Zh_yA2P6rmA1KEz8k2cRU'
python3 jwt_tool.py "$TOKEN"
```

## Story six — the signature nobody checked: verification bugs and claim tampering

> **The big idea:** Test one claim per token, and the matrix tells you exactly which claims the server never inspects.

Some verifiers fail without any header trickery at all: the verification code itself is wrong. These are tested as plain mutations of a genuine token, before assuming the exotic routes are needed:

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

> [!IMPORTANT]
> That last row deserves emphasis, because it is the most common real-world failure of all: most JWT libraries offer two functions, one that merely decodes and one that decodes *and verifies*. Application code that calls the first and treats the returned claims as authenticated has no verification to attack — there is nothing to confuse, crack, or inject. Any forged token at all succeeds. When every exotic test feels unnecessary because the first naive forgery worked, this is usually why.

Two library-pattern notes from the skill, described by mechanism rather than by version banner. In the Node ecosystem, the long-standing failure pattern was applications calling the verify function without the option that pins the allowed algorithms, letting the token's header drive verification — enabling both `none` (in very old versions) and RS→HS confusion. And for elliptic-curve tokens (`ES256`), always test the all-zero signature — the base64url encoding of 64 zero bytes — because of the flaw class made famous by CVE-2022-21449, the "Psychic Signatures" issue in Java's ECDSA verification, where a signature whose two components are both zero verified as valid for any key because the implementation failed to check their range. Any ECDSA verifier that skips range checks falls to a signature you can construct with no key at all.

A related conformance probe: RFC 7515 requires verifiers to reject tokens whose <mark>`crit`</mark> header — a list of *critical* extensions that must be understood to process the token — names extensions they do not understand. A verifier that never reacts to `crit` at all is non-conformant and worth flagging even without a full bypass.

**Claim tampering** is where all of this becomes impact. Signature failures block naive claim edits, so claim tests either follow a working forgery — a cracked secret, a confusion, an accepted embedded key — or they reveal that signature verification is absent. The discipline is one claim per token: a rejected multi-edit token tells you nothing, while a per-claim matrix tells you exactly which claims the server never inspects.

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

The proof sequence for impact, once any signing path works: forge a token for your own low-privilege test account; elevate the role, or change the subject to your own second test account; call one protected endpoint and record the accepted response; stop. Then re-run the same request with the genuine token to show the contrast. One accepted forged request is a complete proof — and impersonating a real user, when a test account proves the same flaw, is the classic mistake this gate exists to prevent.

## The wider map: confusion across services, structure attacks, and the token lifecycle

> **The big idea:** The weakest validator in the fleet defines the real security of all of them.

A forged token is not the only shape of failure. Three further families complete the operator's map, and each is tested with genuine tokens and patience as much as with forgeries.

**Confusion across services and issuers.** Systems rarely have one verifier; they have many, and they drift. A token from a low-value sibling application sharing the same issuer may be accepted by the high-value API because the audience was never checked. A token from the staging environment may be accepted in production because the same keys and issuer configuration were copied across. An OIDC ID token — the token meant to prove identity to the *client* — may be accepted by the API as an access token because type and audience were both unchecked. A refresh token replayed after rotation may mint fresh tokens again, because rotation happened without reuse detection. And a genuine token used after a password change, or after logout, may simply keep working until it expires, because stateless validation has no <mark>revocation</mark> and no version check: "logout" is cosmetic for such tokens. Each variant is its own test, with its own signal, and the weakest validator in the fleet defines the real security of all of them.

**Structure attacks.** These target the layers *around* the signature — parsing and claim handling — and matter most in multi-component systems where a gateway and an application read the same token with different parsers. JSON objects with duplicate keys are the emblematic case: the format allows writing them, parsers disagree on whether the first or last value wins, and a payload carrying the same claim twice can be two different identities to two different components — while the signature, if you hold any working signing path, covers the raw bytes both parsers verify. Type confusion is the sibling: a `role` claim as a string versus an array versus an object; an `aud` claim checked with a "contains" test that accepts a value merely *containing* the expected audience as a substring; an `exp` claim delivered as a string, which some comparisons never evaluate as a number at all. Each is tested by signing the malformed shape and watching which component acts on which reading; a split result — one component logging one identity while another serves another's data — is a <mark>parser-differential</mark> finding even if neither component is "wrong" alone.

**Encrypted tokens, briefly and honestly.** JWE tokens — five segments, encrypted rather than signed — shift the goal from forging a signature to decrypting content, or making the server decrypt attacker-chosen content and behave observably differently. The survey classes: the legacy RSA1_5 <mark>padding oracle</mark>, where distinguishable errors between "padding invalid" and "padding valid, later failure" let adaptive queries recover the encryption key (report the oracle; full decryption is a lab demonstration, not a field requirement); PBES2 parameter abuse, where a token-supplied iteration count can force the server to burn CPU per verification attempt (one token with a moderately raised count and a latency measurement proves the parameter is honoured and uncapped — never production-scale values outside a lab); algorithm downgrades that reintroduce weaker key-wrapping; and compression applied before encryption without a size cap. Boundary discipline: establishing that an oracle *exists*, with a few dozen classified requests, is the assessment deliverable.

> [!IMPORTANT]
> **The lifecycle around the token.** A perfectly verified token can still be abused if the lifecycle is broken — no forgery required. The tests: present a genuine token after its expiry, and across every sibling service, since validation differs per service; use the same refresh token twice, then replay the *old* one after rotation, because healthy systems detect reuse and revoke the whole token family; present refresh and access tokens in each other's places; and use a token after logout and after a password change. Two abuses must be kept distinct in reports because their fixes differ: <mark>sidejacking</mark> is stealing a token the victim legitimately holds (defence: transport and storage hygiene, short lifetimes, sender-constraining), while <mark>fixation</mark> is implanting a token the attacker already knows into the victim's flow (defence: always mint a fresh token server-side at authentication, never accept client-supplied token identifiers). Conflating them produces remediation advice that fixes neither.

**Key management, assessed as its own workstream.** Forgery is one way in; the key infrastructure is the other. The operator fetches the JWKS and the OpenID discovery document and compares them: does the advertised key location match where keys actually live, and could a stale discovery document point at a decommissioned, re-registerable host — a takeover of the signing trust root itself? They check for keys with no `kid`, duplicate `kid` values across different key material, and keys whose declared use is wrong; they measure how long verifiers cache the key set, because rollover and revocation both lag by that cache lifetime; and during rollover they test whether the retired key remains accepted long after its replacement is published — a retired key that never leaves the set is a permanent second door, and if it was retired *because* of suspected compromise, it is the finding. The provenance questions for the report: where does the private key live, who can read it, is the same key shared across environments or sibling products, and is there a documented rotation that has ever actually been executed? A key that has never been rotated since the project's first commit is a finding even when no forgery succeeded.

**Sensitive data in tokens.** Finally, the quiet finding that needs no forgery at all. Because payloads are readable by design, anything placed in them is exposed to everyone who can read the token — including logs, browsers, and analytics pipelines. Personal data (email, phone, full name, address), internal identifiers, full permission lists, and worst of all secrets themselves — API keys, session secrets, reset flags — all turn token theft into credential theft and teach attackers the privilege model. Delivery and storage compound it: tokens in URLs leak into logs and referrers, tokens in browser local storage are readable by any script on the origin, and tokens without expiry turn any leak into a permanent credential. Report this as what it is — an exposure finding — separately from any forgery finding, and never inflate mere decodability into a vulnerability.

## The operator's toolkit, and the inspection script

> **The big idea:** The mutation log is what turns "I think I sent something like that" into a reproduction a reviewer can re-run.

The tools in this work are ordinary; the discipline around them is the craft. On the terminal — the text-only command window — the operator keeps: a local base64url decode one-liner (base64 with URL-safe translation and padding restored) for header and payload inspection without third-party sites; `jq`, a small tool that pretty-prints decoded JSON and diffs genuine claims against mutated ones; `openssl`, for generating test key pairs, inspecting certificates and public keys, and producing HMAC and RSA signatures by hand; a local JWT library in a scripting language for building precise token variants — custom headers, raw key bytes, deliberate malformations; hashcat or John the Ripper in HMAC-SHA256 mode for the offline, time-boxed cracking of Story three, run locally; and a small local HTTP server, or any static host you control, for hosting a test JWKS during `jku` and `x5u` testing, with access logging enabled — that log being the fetch evidence Story five relies on.

In the browser, the developer tools' application and network panels show where tokens are stored, how they are sent, and which endpoints receive them; a clean browser profile per test account keeps tokens from crossing between accounts; and quick decoding happens in the local browser console, never on an online decoder website. In Burp Suite — the intercepting proxy testers route traffic through, driven here through its MCP bridge — the proxy history collects genuine tokens across flows (login, refresh, password change, privilege changes), Repeater sends mutated tokens one change at a time and compares responses, Comparer diffs accept and reject responses precisely, and Decoder handles quick base64url segment checks inside the testing environment. JWT-focused extensions can flag algorithm, `kid`, and claim issues to speed up triage, but every flag must be verified manually with a controlled mutation before it is reported — the same rule this book applies to scanner alerts everywhere.

The skill carries a complete inspection script that performs exactly the mapping work of the decoding section — it verifies nothing, deliberately, because its job is to show you precisely what the verifier will be working with. Its only external input is a genuine token captured for your test account, passed as an argument:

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

Read it as the chapter so far, mechanized: split on the dots, restore the base64url padding that the format strips, decode header and payload as JSON, measure the signature's true byte length, then fetch the issuer's published key set and mark which key the token's `kid` points at. Nothing in it trusts the token; it only lays the token and the key set side by side, which is the correct posture for everything that follows.

Every variant sent during the stories is recorded in the mutation log the permission gate demanded. Its shape is a simple table, one row per token sent:

| Variant | Header | Changed claims | Endpoint | Status | Response summary |
|---|---|---|---|---|---|
| Baseline genuine | As issued | None | The protected endpoint under test | Recorded | The acceptance every later row is compared against |
| Corrupted signature | As issued | None | Same endpoint | Recorded | Expected: rejection — the control that proves checking happens |
| alg=none | `alg` set to `none` | None | Same endpoint | Recorded | Acceptance is the Story one finding |
| Confusion | `alg` set to `HS256` | None | Same endpoint | Recorded | One row per public-key byte format tried |
| Claim edit | As issued, validly re-signed | Exactly one claim | Same endpoint | Recorded | One row per claim in the Story six matrix |

The log feels like bureaucracy while you keep it and like gold afterwards: it is what turns "I think I sent something like that" into a reproduction a reviewer can re-run after the fix, which is the difference between a finding and an anecdote.

## The defender's half: prevention and detection, failure by failure

> **The big idea:** The server, not the token, decides how tokens are judged.

Every story above has a specific control that closes it. "Use a maintained library" is the precondition, never the whole fix. The mapping the skill prescribes for the report's remediation section:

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

Walked as a checklist, the verifier under test should answer yes to every line of the RFC 8725 review:

- [ ] Algorithms are allow-listed in server configuration; the header cannot select a different one (§3.1).
- [ ] Keys are typed: a key established for one algorithm cannot be used for another, and symmetric/asymmetric confusion is structurally impossible (§3.1–3.2).
- [ ] `jku`/`x5u` are either ignored or restricted to allow-listed HTTPS issuer hosts; embedded `jwk` is rejected (§3.2).
- [ ] The application uses the specific signing method it expects, not "any method this issuer ever uses" (§3.1).
- [ ] `iss` is validated against an exact expected value; `aud` is validated per-service; `exp`/`nbf` are always checked (§3.3/§5).
- [ ] Tokens are not accepted across types: access, ID, and refresh tokens are distinguished by `typ` or equivalent and enforced (§3.3).
- [ ] Symmetric secrets, where used, are strong, per-environment, and never the value from any example or default (§3.2).
- [ ] Sensitive data is absent from payloads, and tokens are transported and stored so theft windows are minimal (§5).

The defence notes, gathered into plain habits, say the same thing from the builder's side: pin the algorithm in server configuration, because the token header must never choose the verification method; prefer asymmetric signing when multiple services verify, and keep private keys in a managed key store with rotation; bind each `kid` to one key of one type and reject unknown or mismatched identifiers; never fetch key material from token-supplied URLs; validate *every* claim on *every* request — signature, expiry, not-before, issuer, audience, type, and the subject's current standing; keep lifetimes short, rotate refresh tokens with reuse detection, and provide revocation for logout, password change, and incident response; validate tokens identically in every service, ideally through one hardened verification library or at a single trusted gateway; put no sensitive data in the payload and treat the payload as public; deliver tokens in Authorization headers over TLS and store them in memory or in protected cookies, never in URLs; log verification failures *with the failure reason* and alert on spikes in signature errors, algorithm rejections, and unknown key IDs; and test the verifier in continuous integration with a fixed suite of forged tokens — none, confusion, wrong key, expired, wrong audience, wrong type — all of which must be rejected on every release.

## Reporting, retest, and the mistakes that undo good work

> **The big idea:** One accepted forged request is a complete proof — impersonating a real user, when a test account proves the same flaw, is the classic mistake.

A JWT finding is structured as Evidence → Finding → Path. The evidence is the genuine token's decoded header and payload, redacted to show structure without exposing a live credential; the mutation log, each variant with its endpoint and response; and the paired responses that together prove the gap — genuine token accepted, corrupted token rejected, forged token accepted. For a cracked secret, the evidence records the token type, the wordlist category, and the time to crack, with the secret itself handled under the data rules. For a `jku` or `x5u` finding, it is your server log showing the target fetching your key set. The finding names the exact verification failure — algorithm not pinned, key type confusion, attacker-controlled key source, weak secret, unvalidated claim — states the impact in account terms (which test account was impersonated or elevated, and what the forged token could reach), and identifies every service that accepted the token, because shared verification flaws multiply impact. The path gives the minimal reproduction, the specific fix mapped to that failure, and the retest recipe: the same forged token must be rejected with a signature or claim error after the fix, while genuine tokens still work. Report hygiene closes the loop: redact signatures and secrets in shared reports, keep full tokens only in the engagement's secure evidence store, state negative results for the major families you tested, and destroy or archive your stored tokens and cracked material under the data rules when the work ends.

And the common mistakes — each one a real way this work goes wrong — are worth reading as a final self-check. Pasting live tokens into public online decoders and leaking credentials. Reporting decodability or visible claims as a critical finding by itself. Concluding the confusion attack fails after trying only one public-key byte format. Changing several claims at once and learning nothing from a rejection. Testing forgery against only the main API while a sibling service accepts the token. Impersonating a real user when a test account would prove the same flaw. Submitting candidate secrets to the live login endpoint instead of cracking offline. Forgetting refresh, ID, and legacy token types while testing only the access token. Ignoring `kid` and `jku` because the algorithm tests came back clean. Claiming a secret is strong because one wordlist missed it. Losing the mutation log, making the finding impossible to reproduce or retest. And recommending "use a library" without naming the exact configuration change the failing verifier needs.

## The story, retold in one breath

> **The big idea:** Read every token the same way: header, claims, signature — and ask what actually proves this.

> A token is three pieces of text: claims anyone can read, and a signature that is supposed to prove those claims were issued by a trusted party and never modified.

Every failure in this chapter is a way a server accepted a token whose signature did not actually prove that — because the token chose its own algorithm, or chose "none"; because a published public key was treated as a secret; because the secret was a guessable word and one genuine token was enough to guess it offline; because a key label was allowed to program the key lookup, or the token simply brought its own key and was believed; or because nobody checked the signature at all, and the claims — role, subject, expiry, audience — were trusted as decoration. The defence is the mirror image: the server, not the token, decides how tokens are judged; keys are typed, pinned, strong, and rotated; every claim is validated on every request; and the whole verifier is retested with forged tokens on every release. Learn to read a token the way you did at the start of this chapter — header, claims, signature, and the question "what actually proves this?" — and you hold the entire subject in one habit of mind.

## Sources & further reading

- RFC 7519 — JSON Web Token (JWT). The base specification: claims, compact serialisation, and the registered claim names (`iss`, `sub`, `aud`, `exp`, `nbf`, `iat`, `jti`). https://www.rfc-editor.org/rfc/rfc7519
- RFC 8725 — JSON Web Token Best Current Practices. The normative defence reference for this chapter: algorithm allow-listing, key typing, `jku`/`x5u` restrictions, and lifecycle guidance. https://www.rfc-editor.org/rfc/rfc8725
- RFC 7515 — JSON Web Signature (JWS). Header parameters (`alg`, `jku`, `jwk`, `kid`, `x5u`, `x5c`, `crit`) and the signing/verification model every confusion attack abuses. https://www.rfc-editor.org/rfc/rfc7515
- RFC 7516 — JSON Web Encryption (JWE). Five-part compact form, `alg`/`enc` key management modes (RSA1_5, RSA-OAEP, PBES2, key wrapping), and the `zip` parameter. https://www.rfc-editor.org/rfc/rfc7516
- RFC 7517 — JSON Web Key (JWK). Key representation and JWKS set format used by issuer discovery endpoints. https://www.rfc-editor.org/rfc/rfc7517
- RFC 7518 — JSON Web Algorithms (JWA). The algorithm registry (HS256/384/512, RS256, ES256, RSA1_5, PBES2) and its implementation requirements. https://www.rfc-editor.org/rfc/rfc7518
- OWASP Cheat Sheet Series — JSON Web Token Cheat Sheet for Java. Practical implementation guidance on storage, validation, and the none-algorithm and weak-secret failure modes. https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html
- jwt_tool (ticarpi) — documentation and source for the `-T`, `-X a`, `-X n`, `-X k`, `-C`, and `-S` modes used in this chapter. https://github.com/ticarpi/jwt_tool
- hashcat — mode 16500 (JWT) documentation and example hashes, for the offline cracking workflow and benchmark figures. https://hashcat.net/wiki/doku.php?id=example_hashes
- CVE-2022-21449 — Java ECDSA signature verification flaw (the "Psychic Signatures" issue), the mechanism reference for the all-zero ES256 signature test. https://nvd.nist.gov/vuln/detail/CVE-2022-21449

The full reference for everything in this chapter — the algorithm confusion family in full depth, the signature-verification flaw catalogue, token structure attacks, the JWE survey, key management assessment, and the runnable lab scripts — is the skill file linked at the top: [Arsenal/auth/offensive-jwt/SKILL.md](../../../Arsenal/auth/offensive-jwt/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
