---
name: tls-ssl-attacks
description: Assess TLS and SSL services for protocol downgrade, certificate validation flaws, and configuration weaknesses during authorized infrastructure and application testing.
---
# TLS / SSL Attacks
Methodical, proof-of-concept level assessment of TLS services, covering protocol downgrade, certificate trust failures, and configuration flaws that undermine encrypted transport.

## Overview
Level: Operator
TLS protects most application traffic, yet its security depends entirely on
negotiation, certificate validation, and configuration choices made by
servers and clients. A service can offer strong ciphers and still be broken
by accepting SSLv3, trusting any certificate, omitting hostname checks,
or falling back silently to plaintext.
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
Record the target, scope, and permission in writing BEFORE any active step.
Downgrade attempts, interception proxies, and vulnerability probes are
active techniques and must not run until that record exists.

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
Work in order: inventory and baseline first, active downgrade and
interception only after passive results are understood.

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
Work from the terminal with established TLS tooling, and use the proxy
available in this environment for client validation testing.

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
