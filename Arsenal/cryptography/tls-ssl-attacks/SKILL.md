---
name: tls-ssl-attacks
description: Assess TLS and SSL services for protocol downgrade, certificate validation flaws, and configuration weaknesses during authorized infrastructure and application testing.
---
# TLS / SSL Attacks
Methodical, proof-of-concept level assessment of TLS services, covering protocol downgrade, certificate trust failures, and configuration flaws that undermine encrypted transport.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
TLS protects most application traffic, yet its security depends entirely on
negotiation, certificate validation, and configuration choices made by
servers and clients.

> **The principle:** A service can offer strong ciphers and still be broken by accepting SSLv3, trusting any certificate, omitting hostname checks, or falling back silently to plaintext.

This skill covers the assessment of that negotiation and trust layer.

Three failure families dominate real engagements:

- Protocol and cipher downgrade: a client and server that both support
  modern TLS can be pushed toward an old protocol, a weak cipher suite,
  export-grade parameters, or no encryption at all.
- Certificate flaws: expired, self-signed, mismatched, mis-issued, or
  unvalidated certificates destroy authentication even when encryption
  itself is strong.
- Configuration flaws: weak key exchange parameters, missing forward
  secrecy, insecure renegotiation, compression, session handling errors,
  missing HSTS, and mixed content expose otherwise sound deployments.

Key concepts to keep distinct throughout:

- Encryption without authentication is not protection against an active
  attacker; a channel can be encrypted to the wrong party.
- Server configuration and client validation are separate test subjects.
  A perfect server cannot save a client that accepts any certificate,
  and a strict client cannot fix a server offering only weak suites.
- Protocol version support is not the same as negotiated outcome. What
  matters is the weakest outcome an attacker can force, not the best
  outcome a modern browser happens to obtain.
- A finding needs a demonstrated negotiation, validation failure, or
  exploitable configuration, not merely a scanner colour or a version
  string.

Expected outcome of a good run:

- A complete map of TLS endpoints in scope: host, port, service, SNI
  behaviour, certificate chain, protocols, and cipher suites offered.
- A confirmed or ruled-out verdict for downgrade, certificate, and major
  configuration flaw classes per endpoint, with handshake evidence.
- Client validation results where a client application is in scope:
  which invalid certificates it accepts and what traffic that exposes.
- Remediation that specifies minimum protocol, suite policy, certificate
  handling, and the exact retest that proves the fix.

## When to use
Use this skill when any of the following appear in an authorized assessment:

- Any HTTPS website, API, mail, VPN, database, or custom service that
  negotiates TLS and falls inside the engagement scope.
- Scanner or inventory output suggesting old protocols, weak ciphers,
  expired certificates, or self-signed certificates in production.
- A thick client, mobile app, IoT client, or agent that connects over
  TLS and may not validate certificates correctly.
- Services on non-standard ports: TLS is frequently found far beyond 443,
  including admin panels, APIs, message brokers, and database listeners.
- Load balancers, CDNs, reverse proxies, and origin servers where the
  edge and the origin may present very different TLS postures.
- Environments with mail protocols in scope: SMTP submission and STARTTLS,
  IMAP, POP3, and LDAP with StartTLS, where downgrade to plaintext is a
  classic failure.
- Mixed-content, HSTS, or certificate issuance and renewal questions,
  including internal PKI, ACME automation, and wildcard usage.

Do not use this skill as the primary method when:

- The flaw is inside application-layer cryptography such as token
  encryption or password storage; that is implementation crypto testing.
- No active network position is permitted and only passive configuration
  review is allowed; then limit work to handshake observation and state
  clearly which downgrade and interception tests were not performed.
- The target is a private internal service explicitly excluded from scope,
  even if it is reachable from an in-scope host.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission in writing BEFORE any active step.
> Downgrade attempts, interception proxies, and vulnerability probes are
> active techniques and must not run until that record exists.

Authorization record must contain:

| Field | What to record |
|---|---|
| Target | Hostnames, IP ranges, ports, and services in scope |
| Virtual hosts | SNI names and hostnames to test per IP address |
| Permission source | Signed rules of engagement, ticket, email, or contract reference |
| Permitted techniques | Handshake probing, downgrade attempts, interception, active vulnerability checks |
| Client testing | Applications and devices approved for certificate validation testing |
| Interception position | Network point where a test proxy may be placed, if any |
| Test accounts | Accounts for authenticated services reached over TLS |
| Exclusions | Hosts, ports, third-party or CDN addresses, and fragile services excluded |
| Time window | Start and end dates, plus maintenance or blackout periods |
| Stop conditions | Service instability, certificate pinning alerts, user impact, or lockouts |
| Contacts | Technical contact and escalation contact for the target owner |

Scope rules for TLS testing:

- Distinguish first-party infrastructure from shared CDN and third-party
  addresses. Do not actively probe third-party endpoints that merely
  serve the target unless scope names them.
- Test every SNI name separately. A correct certificate and strong
  configuration for one virtual host proves nothing about another.
- Interception testing uses only your own test clients and accounts.
  Never intercept traffic belonging to real users.
- Vulnerability probes that can crash old services, such as malformed
  heartbeat or handshake tests, need explicit permission per target.
- Do not attempt to obtain a fraudulently issued certificate from a real
  public CA. CA validation weaknesses are assessed through the target's
  own issuance process and documented controls, not deception.
- If a private key is exposed by a flaw, record its fingerprint and the
  proof of exposure, handle the material as directed, and escalate at
  once; do not retain or reuse it beyond the agreed proof.
- Respect rate and connection limits. Aggressive handshake scanning can
  exhaust small appliances and embedded listeners.

## Workflow

```mermaid
flowchart LR
    A["1 · Endpoint inventory"] --> B["2 · Baseline handshake profiling"] --> C["3 · Protocol and cipher downgrade testing"] --> D["4 · Certificate validation testing"] --> E["5 · Configuration flaw testing"] --> F["6 · Historical weakness verification"] --> G["7 · Confirmation and reporting preparation"]
```

> [!WARNING]
> Work in order: inventory and baseline first, active downgrade and
> interception only after passive results are understood.

### Phase 1 — Endpoint inventory
1. Build the endpoint list from scope documents, DNS records, certificate
   transparency names supplied by the owner, and approved port discovery.
2. For each IP and port, record the service banner class and whether it
   speaks TLS directly or upgrades via STARTTLS.
3. Enumerate SNI virtual hosts per endpoint and the default certificate
   served when no SNI or an unknown SNI is presented.
4. Record the full certificate chain as served, including intermediates,
   and note whether the chain is complete for common trust stores.

### Phase 2 — Baseline handshake profiling
5. Negotiate with a modern client profile and record protocol, cipher,
   key exchange parameters, ALPN result, and session behaviour.
6. Enumerate offered protocols from SSLv3 through TLS 1.3 as applicable,
   and all cipher suites the server accepts per protocol version.
7. Record certificate details: subject, SANs, issuer, validity dates,
   key type and size, signature algorithm, serial, and transparency or
   revocation information where available.
8. Capture baselines at edge, load balancer, and origin separately where
   all are in scope; differences between layers are findings in waiting.

### Phase 3 — Protocol and cipher downgrade testing
9. Attempt negotiation at each older protocol the server claims to reject
   and confirm rejection is real, not merely unadvertised.
10. Test whether a client offering only weak suites can still complete a
    handshake, including export-grade, NULL, anonymous, RC4, DES, and
    3DES suites where relevant to the service era.
11. Test fallback behaviour: whether a failed modern handshake retries
    at a lower version in a way an attacker could induce, and whether
    protections such as TLS_FALLBACK_SCSV are honoured.
12. For STARTTLS services, test whether the upgrade is offered, whether
    it can be stripped so the session continues in plaintext, and whether
    the client or server enforces the upgrade.
13. Assess key exchange downgrade surfaces: short or common Diffie-Hellman
    groups, export DH parameters, and static RSA key transport without
    forward secrecy.

### Phase 4 — Certificate validation testing
14. Verify server-side presentation: hostname match, chain to a trusted
    root, validity period, key usage, and signature strength.
15. Where a client application is in scope, present controlled invalid
    certificates from your test proxy: self-signed, expired, wrong host,
    wrong CA, revoked where testable, and missing intermediate.
16. Record precisely which invalid classes the client accepts, whether it
    warns, whether the user can bypass, and whether the bypass persists.
17. Test certificate pinning behaviour if present: does the pin apply to
    leaf or issuer, is there a backup pin, and what happens on rotation.
18. Check for hard-coded trust, custom trust stores, debug validation
    callbacks, and test CAs trusted by production builds, using only
    clients and builds supplied or approved for testing.

### Phase 5 — Configuration flaw testing
19. Test secure renegotiation support and whether client-initiated
    renegotiation is accepted, creating denial-of-service exposure.
20. Test compression at the TLS layer, which enables plaintext recovery
    patterns when attacker input is reflected alongside secrets.
21. Test session ticket and session ID handling: ticket key rotation,
    ticket lifetime, and whether resumption bypasses newer policy.
22. Test for heartbeat extension behaviour indicative of the classic
    over-read flaw class, only with explicit permission per target.
23. Test HSTS on web endpoints: presence, max-age, includeSubDomains,
    preload readiness, first-visit exposure, and HTTP-to-HTTPS redirect
    behaviour.
24. Test mixed content and plaintext fallback in the application layer:
    secure pages loading active content over HTTP, and APIs accepting
    the same credentials over plaintext.
25. Check related headers and cookie flags only as transport context:
    Secure flag on session cookies and redirect hygiene from HTTP.

### Phase 6 — Historical weakness verification
26. For each named historical class relevant to the service profile,
    run the specific protocol test rather than trusting version banners.
27. Distinguish three verdicts: vulnerable as demonstrated, not
    vulnerable as tested, and not testable within the permitted methods.
28. Record library and version evidence separately from protocol proof;
    a patched backport can make version-based claims wrong in both
    directions.

### Phase 7 — Confirmation and reporting preparation
29. Reproduce every candidate finding with a clean handshake capture.
30. Reduce each proof to the minimal connection sequence that shows it.
31. Note compensating controls honestly: a weak suite reachable only
    from a restricted management network has a different path than the
    same suite on a public listener.
32. After remediation, retest the exact forced-negotiation or invalid
    certificate case that originally succeeded, plus its nearest variants.

## Techniques
Select techniques per endpoint type. All active techniques require the
authorization record from the scope section to be complete first.

### Protocol downgrade techniques

| Technique | Target | Method outline | Success signal | Risk note |
|---|---|---|---|---|
| Version rollback forcing | Servers supporting TLS 1.0 or lower alongside modern versions | Offer only the old version as a client; then test whether real clients can be pushed down | Handshake completes at the old version | Old versions may be needed by legacy clients; record business context |
| POODLE-style fallback | TLS stacks with insecure fallback, SSLv3 enabled | Force SSLv3 and exploit CBC padding behaviour in that context | SSLv3 handshake accepted and CBC suite negotiated | Requires many requests for full proof; stop at acceptance plus minimal proof |
| FREAK-style export RSA | Servers accepting export RSA suites | Offer export suite; observe short RSA key in handshake | Export suite negotiated with factorable-size key | Factoring proof on test parameters only, within budget |
| Logjam-style export DH | Servers accepting export DH or weak groups | Offer export DH; inspect parameter size | 512-bit or otherwise weak DH parameters accepted | Precomputation claims need careful, bounded wording |
| Weak group acceptance | Any DH service | Offer or inspect 1024-bit or common shared groups | Short or widely shared prime in use | Assess against traffic value and recording risk |
| Cipher suite stripping influence | Clients with broad suite lists | As test proxy, advertise restricted view and observe client choices | Client accepts a suite below its best available | Only on your own test clients |
| STARTTLS stripping | SMTP, IMAP, POP3, LDAP | As test proxy, remove or block the STARTTLS advertisement | Session continues and authenticates in plaintext | Never on real user traffic; test accounts only |
| Plaintext fallback | Apps and APIs with HTTP and HTTPS endpoints | Submit test credentials or tokens to the HTTP variant | Server accepts sensitive operation without TLS | Test credentials only |
| Downgrade via redirect absence | Web services | Request the HTTP URL and follow behaviour | No redirect, or redirect after sensitive content is served | First-visit exposure combines with missing HSTS |

### Cipher and key exchange assessment

| Property | Strong result | Weak result | How to establish |
|---|---|---|---|
| Forward secrecy | ECDHE or DHE with sound groups on all suites | Static RSA key transport only | Inspect negotiated key exchange per suite |
| Symmetric strength | AEAD suites, AES-GCM or ChaCha20-Poly1305 | RC4, DES, 3DES, NULL, export suites accepted | Suite enumeration per protocol version |
| Authentication | AEAD or sound MAC construction | MD5-based or anonymous suites | Suite enumeration and handshake inspection |
| Anonymous key exchange | Never accepted | ADH or AECDH suites complete a handshake | Offer anonymous suites explicitly |
| Key exchange group | Named groups of 256-bit class or better; DH 2048+ with safe prime | Short, common, or custom unvetted groups | Inspect ServerKeyExchange or TLS 1.3 key share |
| TLS 1.3 posture | Offered, with sound groups and no 0-RTT for sensitive operations | 0-RTT replay accepted for state-changing requests | Protocol tests plus application replay test on test data |
| Signature algorithms | SHA-256 or stronger offered and preferred | SHA-1 or MD5 signatures accepted in handshake | Inspect signature algorithm negotiation |

### Certificate flaw catalogue

| Flaw | Where it appears | Impact | Test |
|---|---|---|---|
| Expired certificate | Server presentation | Strict clients fail; lax clients train users to bypass | Inspect validity dates; test client behaviour |
| Not yet valid certificate | Server presentation, clock issues | Same as expired; signals automation failure | Inspect dates and time source assumptions |
| Hostname mismatch | Server presentation | Authentication is for a different name | Compare SAN list with every in-scope hostname |
| Self-signed in production | Server presentation | No third-party identity binding at all | Chain inspection |
| Missing intermediate | Server configuration | Some clients fail, others may fetch or accept insecurely | Validate chain from a clean trust store |
| Weak key | RSA under 2048 bits, small EC or DSA parameters | Forgery or factoring risk over time | Key inspection |
| Weak signature | SHA-1 or MD5 certificate signatures | Collision risk to trust | Signature algorithm inspection |
| Wildcard overreach | One wildcard covering many sensitivity levels | One key compromise exposes many services | Map wildcard scope against service inventory |
| Shared key across environments | Test key reused in production | Low-assurance environment endangers production | Compare fingerprints across environments in scope |
| Internal names in public cert | SANs listing internal hosts | Information disclosure and issuance policy issues | SAN review |
| Missing revocation path | No OCSP or CRL information | Revoked certificates remain usable | Inspect extensions; test stapling |
| Bad stapling | Expired or invalid stapled OCSP response | Clients may soft-fail and accept | Inspect stapled response during handshake |

### Client validation failure catalogue

| Failure | Typical cause | Proof method | Impact |
|---|---|---|---|
| Accepts any certificate | Validation callback returns success unconditionally | Present self-signed test certificate via proxy | Full interception of that client's traffic |
| No hostname verification | Chain checked, name ignored | Present valid-CA certificate for a different host you control | Interception with an easily obtained certificate |
| Accepts expired certificate | Date check missing or bypassed | Present expired test certificate | Revived compromised or abandoned keys stay useful |
| Trusts user-added CA silently | No distinction for sensitive traffic | Install test CA on test device and intercept | Local or coerced CA installation becomes interception |
| Pinning absent where promised | Feature documented but not enforced | Present different valid certificate for the host | Gap between claimed and actual posture |
| Pinning bypass via debug build | Production build retains test hooks | Test only approved builds | Report build provenance precisely |
| Warning click-through persists | One bypass stored indefinitely | Bypass once, reconnect, observe no warning | Single mistake becomes permanent exposure |
| Partial validation on some flows | Login validated, API or WebView flow not | Test each network flow of the client separately | The weakest flow carries the sensitive data |
| WebView validation errors ignored | Error handler proceeds on SSL errors | Load test interception page in the WebView flow | Common mobile interception path |

### Configuration flaw catalogue

| Flaw | Detection | Why it matters |
|---|---|---|
| Insecure renegotiation | Handshake inspection and renegotiation probe | Enables request injection patterns in old designs |
| Client renegotiation allowed without limits | Repeated renegotiation attempts accepted | Single-connection denial of service |
| TLS compression enabled | Compression method negotiated | Plaintext recovery when secrets and attacker input mix |
| Heartbeat over-read class | Extension present plus permitted active probe | Memory disclosure including key material in the historic flaw |
| Long-lived session tickets without rotation | Resumption across long periods and restarts | Ticket key compromise decrypts recorded sessions |
| Session resumption across policy change | Old sessions resume after configuration tightening | Fix appears ineffective until sessions expire |
| Missing HSTS | Header inspection over HTTPS and HTTP behaviour | First-visit and stripping exposure for web clients |
| HSTS with tiny max-age or missing includeSubDomains | Header parsing | Protection window or subdomain coverage is illusory |
| Mixed active content | Page resource audit | Script over HTTP controls the secure page |
| Secure flag missing on cookies | Response inspection | Session cookies leak over any plaintext request |
| TLS terminated early with plaintext backend hop | Architecture review plus backend probing in scope | Encryption exists only on the segment users see |
| Management interfaces with weaker TLS | Per-endpoint comparison | The softest listener often guards the most control |

### STARTTLS and non-web services

| Service | Upgrade command | Stripping consequence | Enforcement check |
|---|---|---|---|
| SMTP submission | STARTTLS | Credentials and mail in plaintext | Server rejects authentication before TLS |
| SMTP relay | STARTTLS | Message interception between servers | Opportunistic vs mandatory policy per peer |
| IMAP | STARTTLS or implicit TLS port | Mailbox credentials and content exposed | Client refuses plaintext login |
| POP3 | STLS | Credentials exposed, often reusable elsewhere | Server disables plaintext authentication |
| LDAP | StartTLS | Bind credentials and directory data exposed | Client validates certificate after upgrade |
| Databases | Driver TLS settings | Queries and results exposed on the hop | Driver requires verified TLS, not opportunistic |

## Tooling
> [!TIP]
> Work from the terminal with established TLS tooling, and use the proxy
> available in this environment for client validation testing.

testssl.sh concepts:

- Use testssl.sh as the primary structured scanner for a single endpoint:
  protocol support, cipher enumeration, certificate data, and named
  historical weakness checks in one repeatable pass.
- Run it per SNI name and per port; a single run against a bare IP does
  not describe every virtual host behind it.
- Treat its severity colours as triage, not findings. Every material
  claim in a report needs a handshake-level confirmation you can show.
- Save the full output with the engagement evidence, and extract the
  specific sections that support each finding.
- Be mindful of scan load on small appliances; use its throttling and
  batching options where the target profile calls for care.

OpenSSL concepts:

- Use openssl s_client style connections to drive controlled handshakes:
  force a protocol version, offer a chosen cipher list, request a
  specific SNI name, and inspect the negotiated result and chain.
- Use openssl x509 inspection on saved certificates for dates, SANs,
  issuer, key, and signature analysis away from the live service.
- Use openssl s_server style listeners locally to present controlled
  invalid certificates to test clients in a lab arrangement.
- Use verification flags and CA file options to reproduce exactly how
  strict and lax clients differ against the same server.
- Capture the handshake transcript lines that prove negotiation claims;
  a screenshot of a scanner summary is weaker evidence.

Terminal and supporting tools:

- Use DNS and port discovery tooling already approved in the engagement
  to find TLS listeners, including non-standard ports.
- Use packet capture on your own test connections where handshake detail
  or stripping behaviour needs wire-level proof.
- Use scripting to normalise and compare large handshake result sets
  across many endpoints, and to diff edge versus origin posture.
- Keep a per-endpoint record file so retests compare like with like.

Burp via Burp MCP:

- Use Burp through the Burp MCP bridge as the interception proxy for
  web and mobile client validation testing.
- Present Burp's CA and controlled test certificates to your test client
  and record which invalid classes are accepted, warned on, or rejected.
- Use proxy history to evidence exactly which sensitive requests the
  client sent over an invalid-certificate connection.
- Use Repeater-style replay to compare HTTP and HTTPS variants of the
  same operation for plaintext fallback findings.
- Do not invent local file paths for Burp projects, certificates, or
  extensions; work through the MCP bridge operations in the session.
- Interception applies to test devices, test accounts, and test traffic
  only, at the network position named in the authorization record.

## Evidence & reporting
Report every issue in the chain Evidence -> Finding -> Path.
Scanner output alone is evidence of a scan, not of a finding.

Evidence standards:

- Preserve the handshake capture or scanner section proving protocol,
  cipher, group, and certificate claims, with host, SNI, port, and time.
- For downgrade findings, preserve both handshakes: the modern baseline
  and the forced weak negotiation an attacker would aim for.
- For client validation findings, preserve the presented certificate,
  the client's behaviour, and the test request that crossed the
  intercepted connection.
- For STARTTLS stripping, preserve the plaintext session transcript from
  your test proxy using test credentials only.
- Record negative results per endpoint: protocols rejected, invalid
  certificate classes refused, and renegotiation or compression absent.
- Redact session content, credentials, and any real traffic. Test traffic
  should carry nothing that needs redaction.

Finding structure:

| Element | Content |
|---|---|
| Title | Name endpoint and flaw, for example "TLS 1.0 and 3DES accepted on payment API listener" |
| Affected surface | Host, port, SNI names, service, and layer: edge, balancer, or origin |
| Evidence | Baseline and forced handshakes, certificate details, client test results |
| Finding | What the evidence proves: downgrade possible, validation absent, or configuration exploitable |
| Impact | Interception, decryption of recorded traffic, credential exposure, or compliance failure |
| Path | Attacker position required, forcing or interception steps, and the resulting access or data |
| Severity rationale | Network position needed, user interaction, traffic sensitivity, compensating controls |
| Remediation | Minimum protocol and suite policy, certificate fix, client validation fix, and retest |

Path examples phrased correctly:

- An attacker sharing a network segment with a victim forces the test
  client down to the accepted legacy protocol, exploits its weak cipher
  behaviour, and recovers the test session cookie, proving session
  hijack is possible against real users of the same service.
- An attacker presents a self-signed certificate to the in-scope mobile
  client, which accepts it without warning and sends test account
  credentials, proving full interception of that client's traffic.
- An attacker strips STARTTLS on the test mail path, the client submits
  test credentials in plaintext, and those credentials are shown to be
  the same pattern used for the main application login.


Reporting discipline: separate confirmed proof from observations and hardening
notes; never claim a historical flaw from a banner alone.

## Defence notes
Remediation guidance to include with findings, stated as concrete policy
rather than general advice to "use strong TLS".

Server policy:

- Set TLS 1.2 as the minimum and prefer TLS 1.3 where clients allow;
  remove SSLv3, TLS 1.0, and TLS 1.1 rather than merely depreferencing
  them.
- Offer only AEAD suites with forward secrecy; remove NULL, export,
  anonymous, RC4, DES, and 3DES suites, and disable static RSA key
  transport where client support permits.
- Use vetted key exchange groups; retire short or shared DH groups and
  generate service-specific parameters where DHE remains in use.
- Disable TLS compression and client-initiated renegotiation; require
  secure renegotiation behaviour from any stack that still supports it.
- Rotate session ticket keys on a short schedule and across restarts,
  or disable tickets where resumption policy cannot be controlled.
- Evaluate 0-RTT carefully: disable it for state-changing operations
  or implement application-level replay protection.

Certificate practice:

- Automate issuance and renewal so expiry never depends on memory;
  monitor days remaining and chain completeness from outside.
- Serve the full chain, match every public hostname with a SAN, and use
  keys and signatures of current accepted strength.
- Keep keys unique per environment and sensitivity level; avoid broad
  wildcards where individual certificates are practical.
- Enable stapling with a valid, fresh response, and publish revocation
  information that clients can actually reach.
- Track every certificate and key location in an inventory so a
  compromise has a defined revocation and replacement path.

Client practice:

- Validate chain, expiry, and hostname with the platform verifier;
  never ship a callback that accepts all certificates, including in
  debug helpers reachable from production builds.
- Fail closed with a clear error; do not offer a persistent bypass for
  validation failures on sensitive flows.
- Where pinning is used, pin with a rotation and backup plan, and apply
  it consistently to every flow, including WebViews and background APIs.
- Require verified TLS in mail, LDAP, and database drivers; disable
  plaintext authentication before upgrade on STARTTLS services.

Web transport hardening:

- Send HSTS with a long max-age and includeSubDomains once every
  subdomain is HTTPS-ready, and redirect all HTTP to HTTPS before any
  content or credential handling.
- Eliminate mixed active content and set the Secure flag on all cookies
  that carry session or preference state with security meaning.
- Extend TLS with verified connections to backend hops; do not let the
  encrypted segment end at the load balancer by default.

## Common mistakes
Avoid these errors, which repeatedly weaken TLS assessments and reports:

- Reporting scanner colours or scores as findings without a handshake
  or validation proof behind them.
- Testing only port 443 on one hostname and declaring the estate sound.
- Forgetting SNI: testing the default virtual host while the real
  application name serves a different certificate and configuration.
- Comparing edge posture only, while the origin accepts direct weak
  connections that bypass the edge entirely.
- Claiming a historical vulnerability from a library version banner
  when backported patches make the claim false, or clearing it the
  same way when the protocol test was never run.
- Testing client validation with only a self-signed certificate and
  missing the wrong-hostname and expired cases.
- Intercepting with accounts or devices outside the approved test set.
- Attempting aggressive active probes against fragile appliances that
  were flagged as excluded or delicate.
- Ignoring STARTTLS and non-web services while focusing only on HTTPS.
- Reporting TLS 1.0 support as critical without establishing whether a
  weak outcome can actually be forced or what traffic it protects.
- Missing that a strong server cannot compensate for a client that
  accepts any certificate, and reporting only one side.
- Overlooking session ticket rotation and resumption when declaring a
  protocol fix complete.
- Storing captured private keys, session cookies, or intercepted test
  credentials in plain notes beyond the agreed evidence handling.
- Recommending "enable HSTS" without checking subdomain readiness,
  which can break services and cause the fix to be rolled back.

## Named attack reference
The historical TLS attacks below recur in scanners and reports, often as
bare names. Each is a specific protocol or implementation behaviour with
specific preconditions; none of them follows from a version banner alone.
Use this section to decide which attacks are even plausible against a
given endpoint before running the protocol test in Phase 6, and to phrase
the finding with the attacker's actual required position.

### Attack summary table

| Attack | Year | Target layer | Core precondition | Effect when exploited |
|---|---|---|---|---|
| BEAST | 2011 | TLS 1.0 CBC records | Attacker-chosen plaintext sent next to a secret in the same connection; predictable chained IVs | Byte-by-byte recovery of secrets such as session cookies |
| CRIME | 2012 | TLS or SPDY compression | Attacker input compressed together with a secret; ciphertext length observable | Recovery of secrets such as cookies from length changes |
| BREACH | 2013 | HTTP response compression | Attacker input reflected in a compressed response body that also contains a secret | Recovery of secrets such as CSRF tokens from length changes |
| Lucky13 | 2013 | CBC suites in TLS / DTLS | Many connections sending crafted records; timing differences in padding and MAC processing measurable | Plaintext recovery through a timing padding oracle |
| POODLE | 2014 | SSLv3 CBC suites | SSLv3 accepted, CBC negotiated, attacker can force fallback and make the victim issue crafted requests | Recovery of secret bytes, classically cookies, one byte at a time |
| DROWN | 2016 | SSLv2 plus RSA key transport | Any server sharing the RSA key or certificate supports SSLv2; attacker records TLS sessions | Decryption of recorded TLS sessions through an SSLv2 padding oracle |
| Sweet32 | 2016 | 64-bit block ciphers (3DES, Blowfish) in CBC | Very large volume of traffic under one key on a long-lived connection | Plaintext block recovery from birthday collisions |
| ROBOT | 2017 | RSA PKCS#1 v1.5 key transport | Server answers distinguishably to invalid PKCS#1 v1.5 padding in RSA key exchange | Decryption of recorded sessions; RSA signing operations against the server key |
| Raccoon | 2020 | Finite-field DH key exchange, TLS 1.2 and earlier | Server reuses DH shares across connections; fine-grained timing measurable over many connections | Recovery of the premaster secret for a recorded session |
| ALPACA | 2021 | Cross-protocol, certificate scope | A second-protocol server (mail, FTP, other) holds a certificate valid for the target web hostname; attacker can redirect the victim's connection | Cross-protocol content confusion, credential or data theft, security-control bypass |

### POODLE (CVE-2014-3566)
POODLE (Padding Oracle On Downgraded Legacy Encryption) targets CBC
suites in SSLv3. SSLv3 does not protect CBC padding bytes with the MAC,
so a server that reveals whether padding is valid becomes a decryption
oracle. The attacker needs a network position, the ability to make the
victim's client issue requests with a secret (classically a cookie) at a
controlled offset, and a way to force the connection down to SSLv3 —
browsers once retried failed handshakes at lower versions, which the
attacker induced by breaking modern handshakes. Each secret byte takes
on the order of a few hundred requests. A later variant hit TLS
implementations that reused SSLv3-style padding handling without fully
checking padding bytes, so "SSLv3 disabled" is the primary verdict and
"TLS padding checked correctly" is the follow-up question. Remediation:
disable SSLv3 entirely; TLS_FALLBACK_SCSV (RFC 7507) additionally lets
clients and servers refuse attacker-induced fallback below their best
shared version.

### DROWN (CVE-2016-0800)
DROWN (Decrypting RSA with Obsolete and Weakened eNcryption) is a
cross-protocol attack: SSLv2 support anywhere the same RSA key or
certificate is deployed turns that SSLv2 endpoint into a Bleichenbacher
padding oracle against RSA key exchange. The attacker passively records
TLS sessions that used RSA key transport, then submits modified versions
of the recorded key-exchange ciphertext to the SSLv2 service and uses
its responses to decrypt the session. General DROWN required large
numbers of SSLv2 connections; a "special DROWN" variant abused an
OpenSSL SSLv2 implementation flaw to cut the cost sharply. The critical
scoping lesson is that the vulnerable service may not be the TLS service
being tested: mail servers, legacy appliances, or forgotten hosts
sharing the certificate are all in play. Remediation: disable SSLv2 on
every service using the key, and prefer forward-secret key exchange so
recorded sessions do not depend on the long-term RSA key at all.

### ROBOT (2017)
ROBOT (Return Of Bleichenbacher's Oracle Threat) showed that the 1998
Bleichenbacher padding oracle against RSA PKCS#1 v1.5 encryption was
still reachable in TLS RSA key transport in many mainstream products,
nearly two decades after countermeasures were published. Implementations
leaked padding validity through distinct alert messages, connection
behaviour, or timing, giving the attacker an oracle strong enough to
decrypt a recorded RSA key-exchange session. Because the oracle performs
an RSA private-key operation on attacker-chosen input, it can also be
abused to produce signatures with the server's key. Testing means
sending crafted ClientKeyExchange messages and comparing error and
timing behaviour across padding-valid and padding-invalid variants — a
dedicated protocol test, not a banner check. Remediation: disable RSA
key transport suites in favour of (EC)DHE, or run a stack with proven
constant-behaviour countermeasures.

### Raccoon (CVE-2020-1968)
Raccoon targets finite-field Diffie-Hellman key exchange in TLS 1.2 and
earlier. When the shared DH secret begins with zero bytes, those bytes
are stripped before the secret feeds the key derivation, and the
resulting computation time differs measurably. A single difference is
far too small to observe, but servers that reuse the same DH share
across many connections let the attacker collect the statistics needed
to turn the timing leak into equations of the Hidden Number Problem and
recover the premaster secret for a recorded session. Preconditions are
therefore specific: static or reused DH shares, DH (not only ECDHE)
suites offered, and an attacker who recorded the target session and can
open many connections to the server. Remediation: never reuse DH
shares, prefer ECDHE, and migrate to TLS 1.3, which derives keys
differently and is not affected in this form.

### ALPACA (2021)
ALPACA (Application Layer Protocol Confusion Attack) exploits the fact
that a certificate authenticates a hostname, not a protocol. If a
non-HTTPS service — classically an FTP or mail server — holds a
certificate valid for a web application's hostname (through a wildcard
or a shared multi-name certificate), an attacker with a network position
can redirect the victim's HTTPS connection to that other service. The
two protocols are confused for each other: attacker-controlled content
uploaded or reflected through the second protocol can be served in the
web origin's context, enabling data theft and bypass of web security
controls. Testing requires mapping every service that presents a
certificate covering an in-scope web hostname, not just web servers.
Remediation: keep certificates scoped per service, use ALPN strictly so
endpoints reject the wrong protocol, and apply the cross-protocol
countermeasures published with the attack, such as protocol-specific
greetings and strict SNI handling.

### BEAST (CVE-2011-3389)
BEAST (Browser Exploit Against SSL/TLS) attacks CBC in TLS 1.0, where
each record's IV is the last ciphertext block of the previous record and
therefore predictable to a network attacker. An attacker who can get
chosen plaintext encrypted adjacent to a secret — the original proof of
concept abused a browser plug-in weakness to escape same-origin limits —
can guess the secret one byte at a time by adjusting the chosen block so
that a correct guess produces a recognisable ciphertext equality. The
attack is historical context for why TLS 1.0 is retired: mitigations
were explicit random IVs in TLS 1.1 and later, and a browser-side record
splitting workaround. In a modern assessment, BEAST matters mainly as
the verdict attached to any remaining TLS 1.0 CBC endpoint, not as a
practical demonstration to reproduce.

### CRIME (CVE-2012-4929) and BREACH (CVE-2013-3587)
CRIME recovers secrets from TLS-level (or SPDY) compression: when
attacker-chosen text is compressed in the same stream as a secret such
as a cookie, a guess that matches secret bytes compresses better, and
the attacker reads the result from ciphertext lengths. BREACH moved the
same oracle one layer up, to ordinary HTTP gzip compression of response
bodies, where the secret is typically a CSRF token and the attacker
input is a reflected request parameter. CRIME is closed by disabling
TLS compression, which every modern stack does. BREACH cannot be closed
by a TLS setting; mitigations are application decisions: do not compress
responses that mix secrets with reflected input, mask tokens with a
per-response random value, add length-hiding padding, and enforce
origin checks so the attacker cannot trigger the victim's requests.
Report the two separately: CRIME is a server TLS configuration verdict,
BREACH is an application behaviour verdict that TLS testing discovers
but application testing confirms.

### Lucky13 (CVE-2013-0169)
Lucky13 is a timing attack on the MAC-then-encode-then-encrypt CBC
construction used by TLS and DTLS. Processing time for a received record
depends on how much padding must be stripped before the MAC check, and
carefully crafted records turn that small difference into a padding
oracle that recovers plaintext after large numbers of sessions against
the same connection context. It demonstrated that CBC in TLS was not
merely old but structurally fragile: correct remediation is constant-time
record processing in the library and, at the configuration level,
preferring AEAD suites and TLS 1.3, which removed CBC suites entirely.
A Lucky13 claim in a report should name the stack behaviour tested; for
patched modern libraries the honest verdict is usually "class closed by
AEAD-only policy", not a fresh timing measurement.

### Sweet32 (CVE-2016-2183)
Sweet32 is a birthday-bound attack on 64-bit block ciphers — 3DES and
Blowfish — used in CBC mode. After roughly 2^32 blocks encrypted under
one key, ciphertext blocks begin to collide, and a collision leaks the
XOR of the two plaintext blocks; with enough known or chosen plaintext
in the stream, the unknown block (for example part of a cookie or a
Basic-auth credential) can be recovered. The original research
demonstrated recovery against long-lived 3DES connections after
capturing hundreds of gigabytes of traffic, so the practical
preconditions are a persistent connection, high volume, and repeated
secret material — VPNs and long-lived tunnels are the realistic
exposure, not a single page load. Remediation: retire 3DES and Blowfish
from TLS entirely; where legacy constraints remain, enforce strict
rekeying limits well below the birthday bound.

## Certificate-validation flaw classes
Beyond the per-certificate catalogue above, validators themselves fail
in recurring classes. Knowing the classes tells you which test
certificates to build; a client that passes the self-signed test may
still fall to one of these.

- Error-code confusion: verification APIs that return rich error values
  are consumed by code that treats any non-exception result, or the
  wrong constant, as success. The 2012 study "The Most Dangerous Code in
  the World" showed this pattern across non-browser TLS stacks, where
  middleware and SDKs silently disabled validation. Test by presenting
  each invalid class separately, because the bug may swallow only some
  error paths.
- Chain-building errors: verifiers that ignore the basicConstraints
  CA flag let any leaf certificate sign for other names; verifiers that
  ignore nameConstraints accept certificates issued outside a
  subordinate CA's permitted subtree; verifiers that skip path-length
  or key-usage checks accept chains no conforming client would. Build
  test chains for each property, not only fully bogus certificates.
- Hostname matching errors: wildcards matched beyond the left-most
  label, wildcards matched against IP addresses, embedded partial
  wildcards, and matching against the deprecated CN field when SANs are
  present. The historic null-prefix class — a CA issuing a name
  containing an embedded NUL byte, which C-string verifiers then
  truncated — is closed in maintained software but still defines the
  test shape: names are compared as the verifier parses them, not as
  they were issued.
- Differential behaviour: the Frankencerts research (2014) generated
  mutated certificates and showed major validators disagreeing on the
  same input. Where a target ships its own validator (embedded,
  appliance, custom stack), expect disagreement with browser behaviour
  and test the target's validator on its own terms.
- Revocation soft-fail: clients that cannot reach a CRL or OCSP
  responder proceed anyway, so a revoked certificate remains usable
  against them. Stapling shifts this to the server; test what the
  client does when the stapled response is absent, expired, or invalid,
  not only whether revocation data exists.

### Certificate Transparency log analysis
CT logs (RFC 6962) record publicly trusted certificates, and they are
an assessment source in their own right, independent of the target's
cooperation:

- Inventory: enumerate every certificate ever issued for in-scope
  domains via public log search (for example crt.sh or Censys). Names
  in SANs routinely reveal forgotten subdomains, staging hosts, and
  internal naming conventions — each is a candidate TLS endpoint for
  Phase 1 that DNS alone may not disclose.
- Issuance control: flag certificates from CAs or ACME accounts the
  owner does not recognise. An unexpected issuer is either shadow IT or
  a mis-issuance indicator, and both need an owner answer. Compare
  against the domain's CAA records (RFC 8659), which state which CAs
  may issue at all.
- Pre-certificates: a logged pre-certificate proves issuance intent
  before deployment, useful for confirming that a suspicious live
  certificate corresponds to a legitimate planned deployment.
- Hygiene: find certificates still logged as valid for decommissioned
  hosts, duplicate keys across environments, and certificates whose
  names expose internal infrastructure in a public log permanently.
- Limit: CT covers publicly trusted issuance. Internal PKI certificates
  never appear, so absence from CT proves nothing about an internal
  service; state that boundary in the report.

## Implementation bug classes
Protocol-correct configurations still fall to library bugs. Three
classes account for the landmark cases and define what to test for in
unmaintained or embedded stacks.

### Memory over-read: the Heartbleed class (CVE-2014-0160)
The TLS heartbeat extension (RFC 6520) lets one side send a payload and
a declared length, and receive the same payload back. OpenSSL's
implementation copied the declared length from peer memory without
checking it against the actual record length, so a crafted heartbeat
request returned up to 64 KiB of process memory per request — repeatedly,
and without any log entry. Returned memory could include session keys,
credentials, and the server's private key, which is why the response to
Heartbleed was key replacement and certificate re-issuance, not patching
alone. Assessment rules for the class: extension support is not proof —
only the permitted active probe distinguishes a patched build; and any
confirmed over-read on a long-unpatched service is reported with the
assumption that key material is compromised until the owner proves
rotation.

### Signature-verification skips
A second class silently skips the check that authenticates the peer:

- Apple's "goto fail" flaw (CVE-2014-1266): a duplicated `goto fail`
  line in SecureTransport's signed-key-exchange verification exited the
  function with a success status before the signature was ever checked,
  so an attacker could present any ephemeral key with an invalid
  signature and be accepted as the server.
- GnuTLS (CVE-2014-0092): error handling inside certificate
  verification returned a success code on a failure path, so invalid
  certificates verified as valid in affected versions.
- BERserk (2014): Mozilla's NSS library failed to check length fields
  correctly when verifying RSA PKCS#1 v1.5 signatures, allowing forged
  signatures that conforming verifiers would reject.

The shared shape is an early exit or an error value misread as success.
These are library-version facts, not configuration facts: establish the
exact library and build in scope, check the vendor's fixed versions,
and where possible prove behaviour with the corresponding invalid-input
test rather than asserting from a banner.

### Handshake state-machine flaws
A third class accepts handshake messages in the wrong state or skips a
state entirely. The OpenSSL ChangeCipherSpec injection (CVE-2014-0224)
let an attacker force early, weak keying material when both peers ran
vulnerable OpenSSL. The SMACK research (2015) systematically found
state-machine skips across stacks, several of which enabled FREAK-style
downgrades by accepting export parameters the client never offered.
Assessment consequence: for embedded and rarely updated stacks, forced-
negotiation tests (Phase 3) double as state-machine tests — a server
that accepts a message sequence no conforming stack would accept is a
finding even if no named attack is attached.

## TLS 1.3 specifics
TLS 1.3 (RFC 8446) removed whole attack families — static RSA and DH key
transport, renegotiation, compression, and CBC suites are gone, and
forward secrecy is mandatory in the (EC)DHE modes. It introduced its own
test surface:

- 0-RTT early data: data sent on a resumed connection before the
  handshake completes is not protected against replay by the protocol.
  RFC 8446 lists server-side mitigations (single-use tickets, recording
  ClientHello values within a freshness window), but the application
  remains responsible: early data must carry only idempotent, safe
  operations. Test by replaying captured early data against the target
  with test accounts and observing whether a state-changing effect
  repeats. A server that accepts 0-RTT for payment, transfer, or
  settings-change requests has a finding regardless of library quality.
- PSK modes: resumption uses pre-shared keys in two modes — psk_ke,
  which provides no forward secrecy for the resumed session, and
  psk_dhe_ke, which mixes in a fresh (EC)DHE exchange. A server willing
  to negotiate psk_ke reintroduces exactly the recorded-traffic risk
  TLS 1.3 was designed to remove. Inspect which modes the server
  accepts, not only whether resumption works. Ticket lifetimes are
  also bounded by the specification (a ticket lifetime above seven
  days is non-conformant) and should be short in policy.
- Downgrade protection: a TLS 1.3-capable server that ends up
  negotiating TLS 1.2 or below embeds a sentinel value in the last
  eight bytes of ServerHello.random — the ASCII string "DOWNGRD"
  followed by 0x01 for TLS 1.2, or 0x00 for TLS 1.1 and below. A client
  that offered TLS 1.3 must check for this sentinel and abort if it
  appears, which converts silent downgrade into a hard failure. Verify
  the sentinel behaviour in handshake captures when testing stacks that
  claim TLS 1.3, and remember TLS_FALLBACK_SCSV still protects the
  older-version fallback path.
- Encrypted handshake: certificates and most handshake messages after
  ServerHello are encrypted, so passive captures prove less than they
  did for TLS 1.2. Plan evidence collection at the endpoint (server
  logs, client tooling, testssl.sh output) rather than relying on wire
  captures alone.
- Middlebox compatibility mode: TLS 1.3 sessions commonly mimic TLS 1.2
  resumption on the wire (legacy session IDs, injected ChangeCipherSpec
  messages). Do not report these artefacts as TLS 1.2 fallback; confirm
  the negotiated version from the supported_versions extension.

## Mutual TLS misconfigurations
Client-certificate authentication fails quietly: the handshake succeeds
and the application trusts an identity that was never really checked.
Recurring misconfigurations to test explicitly:

- Optional, not required: the server requests a client certificate but
  accepts the connection without one, and the application treats the
  resulting empty identity as authenticated or fails open to another
  mechanism. Present no certificate and confirm the application refuses.
- Over-broad trust store: the server trusts a large public CA bundle
  for client authentication, so any certificate those CAs issue to
  anyone — including an ordinary domain-validated server certificate —
  is accepted as a client identity. Present a certificate from a
  trusted-but-unintended CA and observe.
- Identity mapping errors: the application reads the wrong field (CN
  instead of the SAN that carries the identity), accepts any valid
  certificate as a single shared or administrative identity, or maps
  identities case-insensitively where the issuer does not. Test with
  two distinct valid client certificates and confirm they map to two
  distinct, correct authorisations.
- No revocation for client certificates: server certificates get the
  OCSP attention; client certificates often have no CRL or OCSP
  checking at all, so a departed employee's or lost device's
  certificate keeps working until expiry. Check the configured
  revocation path and the certificate lifetime together.
- Termination header spoofing: TLS terminates at a load balancer that
  passes the client identity to the backend in a header. If the header
  is not stripped from external requests, or the backend is reachable
  directly, an attacker simply sets the header and becomes any client
  identity. Test the backend path and header handling, not only the
  front door.
- Shared and embedded keys: one client certificate shared across a
  fleet, or private keys embedded in a distributed application, means a
  single extraction compromises every holder with no way to revoke one.
- Hardening drift: mTLS endpoints are frequently internal and are
  missed by the protocol and cipher policy applied to public endpoints;
  include them in the same downgrade and suite enumeration.

## Client-side transport failures
Two client-side defences deserve their own tests because their failures
are silent and their configuration lives outside the TLS handshake.

### HSTS preload gaps
HSTS is trust-on-first-use: before the first HTTPS visit, or after the
policy expires, a browser can still be sslstripped (the 2009 technique
of rewriting HTTPS links to HTTP from a network position). The preload
lists shipped with browsers close that first-visit gap, but only for
submitted domains. Check precisely:

- Whether the domain is actually preloaded, not merely "preload ready":
  the header must carry a max-age of at least one year (31536000
  seconds), includeSubDomains, and the preload directive, and the
  domain must have been submitted and accepted.
- Subdomain coverage: preloading the apex with includeSubDomains covers
  subdomains, but a subdomain operated separately may serve its own
  weaker policy; new subdomains created after submission inherit the
  apex policy, which also means an HTTP-only subdomain breaks — the
  usual reason owners resist the fix, and a fact to surface early.
- Removal reality: preload removal takes effect only as browsers ship
  updated lists, over months. Treat preload as a one-way commitment in
  remediation advice.
- Non-web gaps: HSTS and preloading are browser mechanisms. Mail
  clients, APIs, and native apps get nothing from them; their stripping
  defence is enforced TLS in the client configuration itself.

### Pinning failures
HTTP Public Key Pinning (RFC 7469) was deprecated and removed from
major browsers after real sites pinned themselves into outages and the
mechanism proved abusable for hostile pinning. Pinning survives as an
application-level control, mainly in mobile and thick clients, where
its failure modes are:

- No backup pin: pinning a single leaf or intermediate with no spare
  pin means routine rotation either breaks the application or trains
  operators to ship an emergency build with pinning disabled.
- Leaf-only pinning without a rotation plan: the pin breaks at every
  renewal unless issuance is controlled; CA or intermediate pins with
  a backup survive rotation better but widen the trusted set.
- Inconsistent coverage: pinning enforced in the main API client but
  not in WebViews, background sync, analytics, or crash-reporting
  flows, so the interception path simply moves to the unpinned flow.
- Runtime disable switches: configuration flags, remote config, or
  debug hooks that turn pinning off, present in production builds.
- User-CA confusion: on platforms where the application opts into
  trusting user-installed CAs, pinning may be the only control left;
  test both together rather than treating them as alternatives.

## Testing methodology
A repeatable method keeps results comparable across endpoints and
retests. The following workflow assumes the authorization record is
complete and Phase 1 inventory exists.

### testssl.sh workflow
1. Run one full pass per endpoint, per SNI name, per port. A run
   against a bare IP describes only the default virtual host.
2. Work the output in a fixed order: protocols offered, server cipher
   preference, forward secrecy and key-exchange groups, certificate
   chain and transparency, then the named-vulnerability section.
3. Use the individual check flags to isolate a single question on a
   retest (for example the dedicated checks for Heartbleed, ROBOT,
   DROWN, POODLE, Sweet32, or CCS injection) instead of re-running the
   full scan and diffing noise.
4. Remember that testssl.sh ships its own OpenSSL build with legacy
   protocol support: it can offer SSLv3 or export suites that the
   system OpenSSL of a modern distribution cannot. Record the tool
   version with the evidence, since check coverage changes between
   releases.
5. Produce machine-readable output alongside the terminal log (the JSON
   output options) so results across many endpoints can be normalised,
   diffed between edge and origin, and compared exactly on retest.
6. For names resolving to several addresses, test each address; CDN
   and load-balanced fleets routinely present mixed postures.
7. Mind the load: a full pass opens many connections. On small
   appliances use the tool's throttling options and the engagement's
   agreed rate limits, and stop on the agreed instability signals.

### Interpreting grades and scanner verdicts
Public grading services such as SSL Labs score an endpoint across
protocol support, key exchange, and cipher strength, combine the
scores into a letter grade, and then cap the grade when specific
vulnerabilities or obsolete protocol support are present. Used well,
grades are triage; used badly, they become the finding. Rules:

- A grade describes one hostname on one address at one moment. It says
  nothing about other SNI names, other addresses, the origin behind the
  edge, STARTTLS services, or any client's validation behaviour.
- Grades drift as criteria tighten: an unchanged server can lose a
  grade when the rubric retires another protocol or suite. Report the
  underlying facts (protocols, suites, groups, certificate properties)
  so the finding survives rubric changes.
- A top grade does not clear the classes grades cannot see: 0-RTT
  replay, mTLS identity mapping, CT-log surprises, client validation,
  and plaintext backend hops are all invisible to a handshake grader.
- A capped or failing grade is a lead, not a verdict: identify which
  specific check imposed the cap, then confirm it with the forced-
  negotiation or protocol test from the workflow before reporting.
- Scanner severity colours inside testssl.sh follow the same rule:
  they rank what to confirm first. The report cites the handshake
  evidence, and the scanner output is attached as supporting material.

### Order of work and retest discipline
- Sequence every endpoint the same way: passive observation, baseline
  handshake, forced negotiation, named-attack checks, client tests,
  then confirmation captures. Identical order makes negative results
  meaningful and retests diffable.
- Retest after remediation with the exact case that succeeded before
  (same SNI, same forced version or suite, same invalid certificate),
  plus the nearest variant, because fixes frequently close one path
  and leave its sibling open.
- Record tool names and versions, system time, and the address actually
  tested for every run; TLS results against anycast and load-balanced
  names are otherwise impossible to reproduce or dispute.

## Worked walkthrough

End-to-end authorised lab example: stand up a loopback TLS server
with a self-signed lab certificate, connect with full verification,
and record the negotiated protocol and cipher. Everything runs on
`127.0.0.1` with tester-owned keys; no external service is probed.

> [!CAUTION]
> Lab keys only. The certificate below is self-signed for
> `localhost`, valid for one day, and must never be reused outside
> this exercise. Verification stays on: the client trusts the lab
> certificate explicitly, which is how a private CA is modelled —
> not by disabling verification.

### Step 1 — Record scope

| Field | Lab value |
|---|---|
| Target | `127.0.0.1:8443`, loopback only |
| Certificate | Self-signed, SAN `DNS:localhost,IP:127.0.0.1`, 1-day validity |
| Minimum protocol | TLS 1.2 floor on the server |
| Pass condition | Verified handshake; negotiated version and cipher recorded |

### Step 2 — Create the lab certificate

```bash
openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem \
  -days 1 -nodes -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
openssl x509 -in cert.pem -noout -subject -dates -ext subjectAltName
```

### Step 3 — Serve and connect with verification

Save as `tls_lab.py`:

```python
#!/usr/bin/env python3
"""Loopback TLS lab: verified handshake, negotiated parameters printed."""
import socket
import ssl
import threading

ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.minimum_version = ssl.TLSVersion.TLSv1_2
ctx.load_cert_chain("cert.pem", "key.pem")

srv = socket.socket()
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", 8443))
srv.listen(1)

def serve():
    conn, _ = srv.accept()
    with ctx.wrap_socket(conn, server_side=True) as s:
        s.sendall(b"lab-ok\n")

threading.Thread(target=serve, daemon=True).start()

cctx = ssl.create_default_context(cafile="cert.pem")
with socket.create_connection(("127.0.0.1", 8443), timeout=5) as raw:
    with cctx.wrap_socket(raw, server_hostname="localhost") as s:
        print(s.version(), s.cipher()[0], s.recv(64).decode().strip())
```

```bash
python3 -m py_compile tls_lab.py
python3 tls_lab.py
```

Expected output shape (cipher may vary by library version):

```text
TLSv1.3 TLS_AES_256_GCM_SHA384 lab-ok
```

### Step 4 — Negative checks and findings

Repeat the connection with a wrong hostname expectation and with
an untrusted CA file; both must fail verification. Record failures
as evidence — a client that accepts either is a finding, not a
convenience.

| Evidence | Finding | Path |
|---|---|---|
| Verified handshake negotiated TLS 1.3 with an AEAD cipher | Lab server meets the modern baseline | Keep TLS 1.3 default; TLS 1.2 only for stated compatibility |
| Wrong-hostname and untrusted-CA attempts rejected | Client validation is actually enforced | Never ship a verification-off fallback; test validation per release |

Delete `key.pem`, `cert.pem` and `tls_lab.py` at closure, and
record library versions with the result: TLS behaviour is
version-scoped evidence.

## Sources & references

| Source | What it establishes here | URL |
|---|---|---|
| RFC 8446, *The Transport Layer Security (TLS) Protocol Version 1.3* | The TLS 1.3 specification; obsoletes RFC 5246 (TLS 1.2) as the current protocol definition and sets new requirements for TLS 1.2 implementations | https://www.rfc-editor.org/rfc/rfc8446.html |
| OWASP Cheat Sheet Series, *Transport Layer Security* | Implementation guidance: default to TLS 1.3, TLS 1.2 for compatibility, disable TLS 1.0/1.1 (deprecated by RFC 8996) and SSLv2/SSLv3; disable null, anonymous, EXPORT and non-forward-secret suites | https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html |
| NIST SP 800-52 Rev. 2, *Guidelines for the Selection, Configuration, and Use of TLS Implementations* | Federal selection and configuration guidance, certificate and extension guidance; note the announced revision plans before citing it as current policy | https://csrc.nist.gov/Pubs/sp/800/52/r2/Final |
| Mozilla, *Security/Server Side TLS* | Maintained server configurations (Modern, Intermediate, Old) with protocol, cipher, curve and HSTS choices per client audience | https://wiki.mozilla.org/index.php?title=Security/Server_Side_TLS&oldid=1246509&mobileaction=toggle_view_mobile |
| MITRE CWE-502, *Deserialization of Untrusted Data* (adjacent integrity reference) | Weakness-level identity when a TLS finding is really a data-integrity failure beneath the transport | https://cwe.mitre.org/data/definitions/502.html |
| CISA Known Exploited Vulnerabilities Catalog | Exploitation-status evidence when prioritising a TLS library or appliance vulnerability | https://www.cisa.gov/known-exploited-vulnerabilities-catalog |
| RFC 8996, *Deprecating TLS 1.0 and TLS 1.1* | Formal deprecation and Historic status for TLS 1.0/1.1 and DTLS 1.0 | https://www.rfc-editor.org/info/rfc8996/ |
| OpenSSL documentation, *openssl-s_client* | Diagnostic client flags, including `-verify_return_error` so verification failure aborts instead of continuing | https://docs.openssl.org/4.0/man1/openssl-s_client/ |

> [!NOTE]
> A configuration guideline proves what a server should offer. It
> does not prove what a given endpoint negotiated. Protocol and
> cipher verdicts rest on forced-negotiation tests against the
> endpoint itself, with the guideline cited for the expected state.

## Self-check
Confirm every item before closing the assessment or submitting the report:

- [ ] Target, scope, and permission were recorded before any active step.
- [ ] Every in-scope TLS endpoint was inventoried by host, port, SNI,
  and layer, including non-standard ports and STARTTLS services.
- [ ] Baseline handshakes were captured before downgrade attempts.
- [ ] Protocol and cipher verdicts rest on forced negotiation tests,
  not on advertised support or scanner summaries alone.
- [ ] Certificate claims cite the actual chain, dates, SANs, key, and
  signature as served.
- [ ] Client validation, where in scope, was tested against self-signed,
  expired, wrong-host, and wrong-CA certificates separately.
- [ ] Interception and stripping tests used only test clients, test
  accounts, and the approved network position.
- [ ] Historical weakness claims name the protocol test performed and
  distinguish vulnerable, not vulnerable, and not testable verdicts.
- [ ] Each finding follows Evidence -> Finding -> Path with retrievable,
  redacted evidence.
- [ ] Negative results are reported per endpoint with the tests behind them.
- [ ] Remediation states minimum protocol, suite policy, certificate
  action, and the exact retest case for each finding.
- [ ] Exposed key material, if any, was handled and escalated exactly as
  the authorization record directed.
- [ ] No third-party or excluded endpoint was actively probed.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
