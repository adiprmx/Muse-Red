---
name: network-mitm
description: Man-in-the-middle testing for authorized assessments: traffic interception, credential relay, and protocol downgrade techniques to validate encryption, authentication binding, and detection on lab and owned networks.
---

# Man-in-the-Middle

> Systematic, authorized proof-of-concept testing for interception, credential relay, and downgrade weaknesses between clients, services, and gateways.

## Overview
Level: Operator

A man-in-the-middle (MITM) position exists when an attacker sits on the
communication path between two parties and can observe, relay, modify, or
downgrade their exchange while both parties believe they are talking directly
to each other. The position is rarely the finding by itself. The finding is
what the position yields in a given environment: cleartext credentials,
relayable authentication, a session that can be reused, or an encrypted
channel silently negotiated down to a weaker one.

This skill covers authorized testing only, at proof-of-concept level, on lab
or owned networks. The goal is to prove a specific consequence with the
smallest demonstration that establishes it: one lab credential observed in
cleartext, one authentication relayed against a lab target that does not
enforce signing, one session negotiated down from TLS to plaintext in a test
harness. It does not cover harvesting real user credentials, persisting
access, destructive modification of traffic, or interception outside the
recorded scope.

Three distinct consequence classes structure this skill:

- Interception: passive or active observation of traffic content because it
  is cleartext, weakly encrypted, or encrypted to a key the tester controls
  after a validation failure.
- Credential relay: forwarding a live authentication exchange from a coerced
  or intercepted client to a different service that accepts it, without ever
  learning the underlying secret.
- Downgrade: forcing or coaxing peers into a weaker protocol version,
  cipher, authentication method, or plaintext fallback than they would
  otherwise negotiate.

Key concepts the tester must hold throughout:

- Position: how the middle was obtained (segment poisoning, rogue access
  point, proxy configuration, DNS control, or lab topology) and how stable
  and complete it is: one direction or both, one host pair or a segment.
- Visibility: what the position actually exposes. Encryption may reduce a
  full interception to metadata only, and that reduction is a result worth
  reporting precisely.
- Binding: whether the authentication or session is cryptographically bound
  to the channel or endpoint. Relay succeeds exactly where binding is absent.
- Validation behavior: how clients react to wrong certificates, unknown
  authorities, expired credentials, and plaintext offers. The gap between
  the strictest and the most permissive client in an estate is often the
  real finding.
- Detection surface: the proxy logs, certificate transparency signals,
  authentication logs, and anomaly controls that should have noticed.

A finding is only complete when the position, the protocol, the consequence
proven, the client and service configurations involved, and the state of
validating controls are all recorded. Captured traffic volume is not impact;
one proven relay or one accepted forged certificate outweighs gigabytes of
metadata.

Relationship to neighboring work: gaining forwarding position through ARP,
VLAN, routing, or protocol poisoning is Layer 2/3 attack work. This skill
begins where position exists or is hypothesized, and concentrates on what
flows through it and what can be done with that flow.

## When to use

Use this skill when any of the following applies during an authorized
assessment:

- The scope includes an internal network segment, a lab replica, or a
  wireless test environment where interception posture is in question.
- Services on the segment still offer cleartext or optional-encryption
  protocols: HTTP, Telnet, FTP, LDAP simple bind, SMB without required
  signing, SMTP without enforced TLS, or legacy database protocols.
- Authentication protocols known to be relayable (notably NTLM) are in use,
  and the client wants to know which target services accept relayed
  authentication in practice.
- Clients are suspected of accepting invalid certificates: user click-through
  warnings, applications with disabled validation, embedded devices, or
  update mechanisms fetching over plaintext.
- A migration to TLS everywhere, SMB signing, LDAP signing and channel
  binding, or Extended Protection for Authentication needs verification
  evidence rather than configuration assertions.
- Responder-style name resolution poisoning is plausible on the segment and
  its credential-capture and relay consequences need to be proven with lab
  accounts.
- Retesting after remediation: confirming relay now fails against previously
  vulnerable services and downgrade no longer succeeds with the same clients.

Do not use this skill as the primary method when:

- No network position is in scope or obtainable under the rules of
  engagement; pure application TLS configuration review is a different task.
- The target environment is a public cloud control plane with no segment
  where a middle position is meaningful.
- Permission covers passive observation only and the planned consequence
  requires active relay, modification, or negotiation interference.
- The credentials that would be captured belong to real users and no lab
  account alternative exists; stop and renegotiate the proof design.

## Authorization & scope

Gate: before any active step, record the target, the scope, and the
permission. Do not position, relay, or interfere with a negotiation until
this record exists.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | Segments, SSIDs, services, host pairs, and protocols in scope |
| Scope | Included interception positions, relay source and target services, downgrade attempts approved |
| Exclusions | Hosts, users, services, and traffic classes explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Accounts | Lab accounts for capture and relay proofs, their privileges, and owners |
| Credential handling | What may be captured (lab only), how hashes are stored, and destruction at close |
| Data limits | Traffic classes that must not be retained; retention period for captures |
| Safety limits | Forwarding must stay enabled; no traffic blackholing; maximum duration per position |
| Stop conditions | Production impact, unexpected real-user traffic in captures, or authentication lockouts |
| Contacts | Network and service owners, escalation contact for suspected impact |

Additional rules for this skill:

- Lab credentials only: capture and relay proofs use accounts created for
  the test. If a real credential appears in a capture incidentally, stop,
  do not use or record its value, and notify the contact per the rules of
  engagement.
- Forwarding discipline: a middle that drops traffic is a denial of service,
  not an interception proof. Verify end-to-end connectivity through the
  position before drawing any conclusion.
- Relay targets are named in advance: relaying authentication to a service
  that was not listed is out of scope even if technically reachable.
- Hash handling: captured authentication material is evidence, stored
  encrypted, referenced by type and source in reports, and destroyed or
  handed over at close as the engagement requires. Reports never contain
  real secrets.
- Time-box every position: state the start, the proof, and the teardown in
  the test log so exposure windows are auditable.

## Workflow

1. Scope confirmation: complete the authorization record, naming capture
   targets, relay source and target pairs, and approved downgrade attempts.
2. Position planning: select the least invasive position that reaches the
   traffic in question (span port or lab topology preferred; active
   poisoning only where the position itself is part of the test).
3. Passive observation: capture the scoped traffic and inventory protocols,
   encryption states, authentication methods, and fallback behaviors actually
   in use, as opposed to those documented.
4. Client and service profiling: for each pair of interest, record versions
   and configurations that decide the outcome: signing requirements, channel
   binding, TLS versions and validation behavior, protocol fallback order.
5. Hypothesis selection: choose one consequence per test: one cleartext
   exposure, one relay pair, one downgrade path. Define the minimal proof
   and the capture or log line that confirms it.
6. Lab rehearsal: where possible, rehearse against lab clients and services
   with identical configuration to tune tooling and confirm no blackholing.
7. Controlled execution: establish the position, verify traffic flows through
   it end to end, perform the single proof, and capture on both sides where
   vantage points allow.
8. Consequence verification: confirm at the destination, not the middle: the
   relay target's log shows the lab authentication; the downgraded session's
   negotiated parameters are recorded by the server; the captured credential
   is the lab account's and no one else's.
9. Control probing: repeat against a hardened peer or with the relevant
   control enabled to establish whether the control blocks, detects, or
   silently permits the same attempt.
10. Teardown: remove the position, restore caches, configurations, and proxy
    settings, and verify normal paths and authentication succeed afterwards.
11. Impact characterization: state exactly what was proven per protocol:
    observed, relayed, reused, or downgraded, for which clients and services,
    and under what configuration conditions.
12. Evidence packaging: assemble filtered captures, target-side logs, and
    configuration excerpts into findings using the Evidence to Finding to
    Path structure in the reporting section.
13. Credential close-out: inventory captured material, transfer or destroy
    it per the authorization record, and note the disposition in the report.

## Techniques

The tables below name variants, the conditions each needs, the signals that
confirm success, and the edge cases that most often produce false conclusions.
All proofs use lab accounts and scoped targets, at minimal duration.

### Position establishment

Interception quality is decided by position. Each establishment method has a
different completeness, stability, and detection profile, and the report must
name which was used.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Passive tap or span in lab | Owner provides mirrored traffic or lab topology routes through tester | Captures contain both directions of scoped conversations | Span ports drop under load and can silently lose one direction; verify completeness with a known test flow |
| ARP-poisoned position | Same segment; poisoning succeeds against lab hosts | Both lab hosts' traffic transits tester; connectivity verified end to end | Asymmetric poisoning shows only one direction and can mislead protocol analysis |
| Rogue access point | Wireless in scope; lab client associates to tester AP | Client traffic routes via tester; captive checks behave as designed | Clients with pinned enterprise profiles will not join; that refusal is a control result |
| Explicit proxy position | Lab client configured, or WPAD answer accepted, pointing to tester proxy | Client requests arrive at proxy with expected headers and CONNECT behavior | Proxy auto-discovery accepted from the network is itself a finding; a manually configured lab proxy proves only protocol consequences |
| DNS-based redirection | Tester can answer or poison resolution for lab names | Lab client resolves service name to tester address and connects | DNSSEC validation, pinned resolvers, and encrypted DNS bypass the position; record which resolver path the client used |
| Gateway position in lab topology | Lab design places tester as router between client and service VLANs | Full bidirectional visibility with no poisoning required | Cleanest proofs; prefer this position whenever the lab allows it |

Technique notes:

- Always prove forwarding before proving interception: a lab ping and an
  application request must succeed through the position.
- Record whether the position sees plaintext, TLS metadata, or nothing but
  link-layer noise; that visibility statement frames every later claim.

### Cleartext protocol interception

Legacy and fallback protocols expose content and credentials directly to any
position on the path. The test inventories what is actually cleartext, not
what policy says should be encrypted.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| HTTP session observation | Lab application served or reachable over HTTP | Lab session token and content visible in capture | Token visible but bound to TLS elsewhere or short-lived; characterize reuse separately rather than assuming it |
| Telnet, FTP, or basic-auth capture | Legacy service in lab use | Lab credentials readable in capture | Presence on an isolated management VLAN reachable only from jump hosts reduces, but does not erase, the finding |
| LDAP simple bind exposure | Directory traffic without TLS or signing on the path | Lab bind credential visible; directory queries readable | SASL binds and StartTLS change exposure completely; record the exact bind type observed |
| SMTP plaintext relay path | Mail flow between lab servers without enforced TLS | Message content and any AUTH exchange visible | Opportunistic TLS that succeeds in baseline must be tested under downgrade separately; do not conflate the two |
| Database protocol cleartext | Lab application queries a database over plaintext protocol | Query text and result rows visible in capture | Some drivers negotiate encryption by default; driver version decides, so record it |
| SNMP community exposure | SNMPv1 or v2c in use on the segment | Community string visible in capture; device data readable | Read-only versus read-write communities carry very different impact; identify which was observed |

Technique notes:

- Use lab accounts and synthetic records only; if real data crosses the
  capture, minimize retention and describe classes of data, not contents.
- A protocol being cleartext on a lab segment proves the protocol choice;
  reachability from attacker-realistic positions is characterized with the
  position evidence, not asserted.

### Name resolution poisoning for interception

On flat segments, link-local name resolution protocols let any host answer
for names that DNS did not resolve, steering clients to the tester and
eliciting authentication attempts.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| LLMNR response poisoning | Windows lab client queries a name DNS misses; LLMNR enabled | Client connects to tester and begins authentication | Correctly spelled, DNS-resolvable names never fall through; proofs rely on the agreed lab name or typo pattern |
| NBT-NS response poisoning | NetBIOS name service enabled on lab client | Client directs connection or authentication to tester | Modern images disable NBT-NS in some configurations; record the client's actual setting |
| mDNS response abuse | Services discover peers via multicast DNS in lab | Lab client accepts tester-advertised service endpoint | Ecosystems differ widely; scope the claim to the client family tested |
| WPAD poisoning | Client seeks proxy configuration via name resolution | Client retrieves tester proxy file and routes web traffic via tester | Browser and OS handling of WPAD varies and has narrowed over time; verify per client build |
| DNS spoofing on segment | Tester can race or poison answers for lab names on the segment | Client resolves lab service name to tester and proceeds | Stub resolvers that validate or use encrypted upstream paths resist; a failed race is not proof of safety, note attempt counts |

Technique notes:

- Poisoning answers are sent only for the agreed lab names and test window;
  indiscriminate answering for arbitrary names captures unrelated traffic and
  breaches scope discipline.
- The capture that matters is the client's subsequent behavior: connection,
  authentication type offered, and whether the secret-equivalent material is
  relayable or crackable offline. State which, with lab material only.

### Credential capture and offline analysis boundaries

Poisoned or intercepted authentication often yields challenge-response
material rather than plaintext. The proof standard is showing the material
type and its practical strength, using lab secrets of known value.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| NTLMv2 challenge-response capture | Lab client authenticates to tester service | Capture contains challenge and response for the lab account | Capture alone is not compromise; its value depends on password strength and relay options, so test both paths explicitly |
| NTLMv1 capture | Legacy client negotiates NTLMv1 | Response material present and identified as v1 | NTLMv1 is dramatically weaker; its mere enablement is a finding independent of any cracking |
| Kerberos pre-auth capture variants | Lab configuration exposes downgradeable or weakly encrypted material | Ticket material type and encryption type recorded | Modern encryption types resist offline attack; report the type, not a generic Kerberos weakness |
| HTTP basic or form credential capture | Lab login over cleartext or accepted forged TLS | Lab credential observed as submitted | Password reuse claims require separate evidence; never assert reuse from a single capture |

Technique notes:

- Offline cracking, if in scope at all, is attempted only against lab
  accounts with agreed password patterns, to calibrate strength honestly.
- Never attempt to crack or use incidentally captured real-user material.

### Credential relay

Relay forwards a live authentication to a different service in real time.
The tester never learns the password; the target service's acceptance is
the entire proof, which is why target-side logs are mandatory evidence.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| NTLM relay to SMB without required signing | Lab client authenticates; target file service does not require signing | Target log shows lab authentication from tester host; agreed benign action succeeds (directory listing of a test share) | Signing required on the target ends the relay; record that pair as resistant and do not generalize from one pair |
| NTLM relay to LDAP without signing or channel binding | Directory accepts NTLM and does not enforce binding | Directory log records the relayed bind; a pre-agreed read-only query succeeds | Enforced channel binding (EPA) blocks cross-channel relay even where signing is lax; test the two controls separately |
| NTLM relay to HTTP service | Internal web application accepts NTLM authentication | Application log shows lab identity authenticated via tester connection | Applications behind load balancers may vary by node; note which node accepted |
| Relay via coerced authentication | A lab service can be induced to authenticate to tester (printer, file, or WebDAV-style coercion in lab) | Source service initiates authentication without user interaction | Coercion sources are version-specific; a source that fails to coerce is a valid negative for that build |
| Cross-protocol relay | Authentication captured on one protocol accepted by another | Target on the second protocol accepts the relayed exchange | Protocol and service hardening increasingly restrict cross-protocol use; claim only the pair proven |

Technique notes:

- Relay proofs perform one pre-agreed, read-only or synthetic action on the
  target. Creating accounts, changing configuration, or executing commands
  is beyond proof-of-concept unless separately authorized in writing.
- Distinguish authentication accepted from authorization granted: a relayed
  lab identity with no privileges proves the channel flaw but low impact;
  report both halves accurately.
- Session binding is the decisive variable. For every relay pair, record
  signing, channel binding, and EPA state on the target from configuration
  and from observed behavior.

### TLS interception and certificate validation

Where traffic is encrypted, the middle's power depends on client validation.
Testing maps how each client class reacts to certificates it should reject.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Self-signed certificate presentation | Tester terminates TLS with an untrusted certificate for a lab service name | Client either refuses, warns, or proceeds; behavior recorded per client | A warning the user can click through is a partial control; record how many steps bypass requires |
| Wrong-name certificate | Certificate valid but issued for a different name | Client behavior recorded; strict clients refuse without a bypass path | Some IoT and embedded clients check the chain but not the name; separate the two checks in the report |
| Untrusted authority with installed test CA | Lab device has tester CA installed by design of the test | Full plaintext visibility at the proxy for lab traffic | This proves proxy capability under managed trust, not a client flaw; never report it as one |
| Expired or revoked certificate | Tester presents stale or revoked lab certificate | Client acceptance or refusal recorded | Revocation checking is inconsistent across stacks; soft-fail behavior is itself reportable |
| Application with validation disabled | Code review or behavior shows the lab application accepts any certificate | Application completes the lab transaction over forged TLS without warning | This is a critical client flaw; prove with lab data only and prioritize it in reporting |
| Certificate pinning behavior | Application pins keys or certificates | Forged connection refused even with a locally trusted CA | Pinning with a weak fallback or debug bypass negates the control; check for bypass modes |

Technique notes:

- Test a matrix of the estate's real client classes: managed browser,
  unmanaged browser, mobile application, thick client, embedded device,
  and update agent. The weakest class defines practical risk.
- Never install a test CA on a real user device. CA-based visibility proofs
  belong on lab devices, and the CA is removed and the fact recorded at
  teardown.

### Downgrade attacks

Downgrade exploits negotiation: both peers support something strong, but the
middle persuades them to settle for something weak or clear.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| TLS stripping on HTTP entry point | Lab site accepts HTTP and redirects, without HSTS on first visit | Lab client session continues over HTTP through the middle; content readable and modifiable in transit | HSTS with preload or an HTTPS-only configuration removes the entry point; test first-visit and returning-visit behavior separately |
| STARTTLS stripping | Mail or LDAP path negotiates upgrade via STARTTLS | Peers proceed in cleartext after the upgrade offer is removed; server log confirms no TLS session | Servers that require the upgrade fail closed; record fail-open versus fail-closed per implementation |
| TLS version or cipher downgrade | Middle interferes with handshake parameters | Negotiated version or cipher recorded by server is weaker than both peers support | Modern stacks enforce minimums and downgrade sentinels; success usually indicates legacy configuration, which is the finding |
| Authentication downgrade | Service offers several methods; middle or coercion steers client to the weakest | Client authenticates with NTLMv1, basic, or anonymous where stronger was available | Client policy may fix the method; record policy state alongside behavior |
| SMB dialect or signing downgrade | Client and server support modern dialect with signing; legacy fallback enabled | Session negotiated at legacy dialect or without signing, enabling relay or observation | Disabling legacy dialects is the control; partial estates often keep one legacy server that anchors the weakness |
| VPN or Wi-Fi security downgrade | Lab client can be steered to weaker network security (open SSID twin, weaker EAP) | Client associates or authenticates under the weaker scheme | Managed clients with enforced profiles resist; consumer-style profiles are the realistic risk population |

Technique notes:

- A downgrade proof must show both peers' supported best and the negotiated
  result. A weak session between two legacy peers is legacy exposure, not
  downgrade.
- Record whether the weaker session alarms anywhere: client UI, server log,
  or monitoring. Silent downgrade is materially worse than logged downgrade.

### Session manipulation at the middle

Beyond observation, an active middle may attempt to reuse or alter live
sessions. Proofs stay synthetic: lab sessions, agreed test transactions.

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Session token replay | Token captured from cleartext or downgraded lab session | Service accepts the token from tester host for a read-only lab action | Binding to IP, device, or TLS channel defeats naive replay; record which binding, if any, was present |
| Content modification in cleartext path | Lab transaction traverses middle in plaintext | Receiving lab client displays or processes the agreed modified marker | Any integrity check, however simple, that catches the marker is worth crediting |
| Response injection on plaintext update path | Lab updater fetches over HTTP without signature checks | Updater accepts a synthetic, harmless test payload as genuine | Signature verification done correctly makes this a strong negative; never deliver a functional payload, synthetic markers only |

## Tooling

Tooling supports the workflow; no tool output is itself a finding. The
destination-side log or the peer's recorded negotiation is the evidence.

| Category | Tooling concepts | Use in this skill |
|---|---|---|
| Packet capture | Wireshark, tcpdump, tshark with protocol dissectors and TLS key-log support for lab sessions | Visibility inventory, cleartext proofs, negotiation records |
| Poisoning and responder tooling | Name-resolution responder frameworks with per-protocol toggles and logging | LLMNR, NBT-NS, mDNS, and WPAD proofs limited to lab names |
| Relay tooling | NTLM relay frameworks with target lists, protocol modules, and action limits | Named relay pairs with read-only proof actions |
| Interception proxies | HTTP and TLS proxies with per-client certificate generation and full logging | Certificate validation matrix, stripping and modification proofs |
| Frame and packet crafting | Scripted packet construction for races and negotiation interference | DNS races, STARTTLS interference, dialect steering |
| Rogue infrastructure | Lab access point, DHCP, DNS, and directory services under tester control | Rogue AP and redirection positions in isolated lab space |
| Validation clients | Instrumented lab clients per estate class with known configurations | Comparable validation and downgrade behavior across client classes |
| Log collection | Target service authentication and negotiation logs, proxy logs, client logs | Destination-side confirmation for relay and downgrade findings |

Tool discipline:

- Configure responder and relay tooling to answer only the agreed lab names,
  targets, and accounts before starting; default configurations are usually
  indiscriminate and out of scope.
- Disable credential logging beyond what the evidence requires, and protect
  capture files as sensitive from the moment of creation.
- Verify the tool's own forwarding and cleanup behavior in rehearsal; a tool
  that leaves proxy settings, routes, or poisoned state behind creates the
  next incident.
- Keep versions and configurations of test tooling in the test log; relay and
  downgrade outcomes are sensitive to both.

## Evidence & reporting

Report every finding in the chain Evidence -> Finding -> Path.

Evidence: the artifacts that prove the fact.

- Filtered capture excerpts showing the position, the protocol exchange, and
  the consequence, with full captures retained under the data limits.
- Destination-side logs: relay target authentication records, server
  negotiation logs showing downgraded parameters, directory bind records.
- Configuration excerpts for both peers: signing, channel binding, TLS
  minimums, validation settings, fallback order.
- A per-test log: position method, start and stop times, lab accounts used,
  and teardown confirmation.

Finding: the precise statement of weakness.

- Name the position, protocol, and consequence in one sentence. Example
  shape: "From a poisoned name-resolution answer on the lab segment, a
  Windows lab client's NTLMv2 authentication was relayed to the lab file
  server, which does not require SMB signing; the server accepted the
  session and logged the lab identity."
- State configuration conditions exactly: which client build, which target
  settings, which controls absent or present.
- Separate the three consequence classes. Observation, relay, and downgrade
  are different findings even when one position enabled all three.

Path: how the weakness composes into risk.

- Chain the steps an attacker would need in this environment: obtain
  position, elicit or intercept authentication, reach an accepting target,
  and act with the resulting privileges, noting where a real control breaks
  the chain.
- State the privilege actually proven with the lab account and how impact
  scales with the privileges of accounts that use the same path, without
  asserting unproven privilege.
- Record detection: which logs captured the event, whether alerts fired,
  and how distinguishable the test traffic was from normal failures.

Severity guidance:

- Relay accepted by a privileged service, or validation disabled in a
  deployed application, rates highest in this skill.
- Cleartext exposure rates by the sensitivity of what actually crossed:
  credentials and session tokens above content, content above metadata.
- Downgrade rates by the distance between supported best and negotiated
  result, and by whether the downgrade was silent.
- A position that yields only encrypted metadata is reported as a limited
  result, with the encryption credited as an effective control.

## Defence notes

Defences are recorded so findings can be retested and effective controls
receive credit in the report.

| Weakness | Primary defences | Verification signal |
|---|---|---|
| Cleartext protocols | TLS everywhere with HSTS for web, LDAPS, encrypted database drivers, retirement of Telnet and FTP | Captures on the segment show no readable credentials or content |
| Name resolution poisoning | Disable LLMNR and NBT-NS where unused, DNS hygiene to reduce fall-through queries, segmentation | Poisoned answers elicit no client connection or authentication |
| Credential relay to SMB | Require SMB signing on clients and servers, disable NTLMv1, restrict NTLM where possible | Relay attempt fails with signing errors in target log |
| Credential relay to LDAP and HTTP | LDAP signing plus channel binding, Extended Protection for Authentication, Kerberos preference | Relayed bind or logon rejected as unbound |
| Weak authentication material | Disable NTLMv1 and weak Kerberos encryption types, strong password policy, tiered administration | Captures contain only strong material for lab accounts |
| Certificate validation failures | Managed trust stores, no user bypass for critical applications, pinning for high-value applications, validation enforced in code | Forged-certificate matrix refused across all client classes |
| Downgrade | TLS minimum versions, fail-closed STARTTLS policies (for example MTA-STS style enforcement), disable legacy dialects and fallbacks | Interference produces connection failure, not a weaker session, and the failure is logged |
| Position acquisition | Port security, dynamic inspection and snooping ecosystem, 802.1X, wireless intrusion detection | Poisoning and rogue infrastructure attempts blocked or alarmed quickly |
| Detection | Centralized authentication logging, impossible-travel and source anomaly alerts, TLS and proxy telemetry | Relay and downgrade tests appear in monitoring within the agreed window |

Note the binding principle for clients: encryption alone does not stop
relay, and authentication alone does not stop observation. Signing, channel
binding, and validation are what convert a middle position from a
consequence into a mere vantage point.

## Common mistakes

- Capturing first and scoping later: running an indiscriminate responder
  that harvests authentication from hosts and users never in scope.
- Reporting captured hashes as compromised accounts without testing relay
  or strength, or the reverse: dismissing captures that relay cleanly.
- Proving relay with a privileged personal account instead of a lab account
  with agreed, minimal privileges and a read-only proof action.
- Blackholing traffic by poisoning without forwarding, then reporting the
  outage as an interception success.
- Installing a test CA on a real device, or leaving one installed on a lab
  device that returns to service.
- Testing certificate validation with one browser and generalizing to an
  estate of mobile, thick, and embedded clients.
- Claiming downgrade where both peers were legacy; no negotiation was
  actually weakened.
- Conflating opportunistic encryption absence with downgrade: a pair that
  never attempts TLS is a cleartext finding, not a stripping proof.
- Leaving relay tooling running after the window, continuing to answer
  name queries and collect material unattended.
- Storing captures and hashes unencrypted, or pasting lab credential values
  into reports and tickets.
- Asserting password reuse or lateral movement that was never demonstrated
  with the relayed identity.
- Skipping teardown verification, leaving poisoned caches, proxy settings,
  or routes that distort the client's network after the test.

## Self-check

Before closing an engagement using this skill, confirm every item:

- [ ] Authorization record completed, naming relay pairs and downgrade attempts, before any position was taken.
- [ ] All capture and relay proofs used lab accounts only.
- [ ] Responder and relay tooling restricted to agreed names, targets, and window.
- [ ] Forwarding verified end to end through every active position.
- [ ] Relay consequences confirmed in destination-side logs, not tool output alone.
- [ ] Downgrade proofs show both peers' best supported and the negotiated result.
- [ ] Certificate validation tested per client class, not generalized from one.
- [ ] Incidental real-user material, if any, handled per the authorization record and never used.
- [ ] Positions torn down, caches and settings restored, normal paths verified.
- [ ] Test CA, if used, removed from lab devices and the removal recorded.
- [ ] Captured material inventoried and destroyed or transferred as agreed.
- [ ] Findings written as Evidence -> Finding -> Path, separating observation, relay, and downgrade.
- [ ] Effective controls credited where they blocked or detected an attempt.
- [ ] No finding asserts privilege, reuse, or movement beyond what was proven.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
