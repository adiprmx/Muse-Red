---
name: network-mitm
description: Man-in-the-middle testing for authorized assessments: traffic interception, credential relay, and protocol downgrade techniques to validate encryption, authentication binding, and detection on lab and owned networks.
---

# Man-in-the-Middle

> Systematic, authorized proof-of-concept testing for interception, credential relay, and downgrade weaknesses between clients, services, and gateways.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** A finding is only complete when the position, the protocol, the consequence proven, the client and service configurations involved, and the state of validating controls are all recorded. Captured traffic volume is not impact; one proven relay or one accepted forged certificate outweighs gigabytes of metadata.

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

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not position, relay, or interfere with a negotiation until this record exists.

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

> [!TIP]
> Tooling supports the workflow; no tool output is itself a finding. The destination-side log or the peer's recorded negotiation is the evidence.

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

## Deep dive: Layer 2 position attacks

The position-establishment table earlier names the methods; this section
gives each one the operational depth an operator needs: exact protocol
behavior, the tooling that implements it, the signals defenders see, and
the switch features that defeat it.

### ARP spoofing in depth

ARP (RFC 826) has no authentication. A host accepts an ARP reply it never
asked for (a gratuitous ARP) and updates its cache, because the protocol
was designed for a trusted LAN. Two poisoning modes matter:

| Mode | Mechanism | Result |
|---|---|---|
| Gratuitous ARP broadcast | Attacker broadcasts "gateway IP is at attacker MAC" to the whole segment | All hosts that accept it route via the attacker; noisy and easy to detect |
| Targeted unicast replies | Attacker sends forged replies only to the victim (for the gateway) and to the gateway (for the victim) | Bidirectional position on one host pair; far quieter, the normal assessment mode |
| ARP request spoofing | Attacker answers ARP requests for the target IP faster than the real owner | Position without gratuitous traffic, but race-dependent and intermittent |

Operational notes:

- Bidirectional poisoning is required for a stable middle. Poisoning only
  the victim yields a half-duplex view and breaks return traffic unless
  the attacker also forwards correctly.
- The attacker host must have IP forwarding enabled and must relay frames
  with correct MAC addresses; a poisoner that does not forward is a
  denial of service (see Common mistakes).
- Bettercap's `arp.spoof` module and Ettercap's unified sniffing are the
  classic implementations. Bettercap can restrict targets
  (`arp.spoof.targets`) and run in full-duplex mode; its `net.probe`
  module first enumerates live hosts so poisoning is aimed, not sprayed.
- Cache timeouts vary by OS (Windows and Linux both age entries on the
  order of tens of seconds to minutes), so poisoners re-send replies on
  an interval, typically every 10–20 seconds. That periodicity is itself
  a detection feature.
- Static ARP entries defeat poisoning for the pinned pair but do not
  scale and are rarely deployed beyond a handful of critical servers.

ARP spoofing detection surfaces:

| Signal | Where seen | Why it fires |
|---|---|---|
| One IP claimed by two MACs, or MAC flapping between switch ports | Switch CAM logs, arpwatch | The gateway IP alternates between the real and attacker MAC |
| Unsolicited ARP replies at high rate | IDS (Snort/Suricata ARP preprocessor), Zeek `arp.log` anomalies | Legitimate ARP is mostly request-driven; gratuitous storms are abnormal |
| Gateway MAC change without a change ticket | arpwatch new station / changed ethernet address alerts, NAC logs | Gateway hardware rarely changes MAC |
| Duplicate IP / gratuitous ARP rate alarms | Dynamic ARP Inspection syslog on the switch | DAI rate-limits and drops ARP that contradicts the binding table |

The controlling defence is Dynamic ARP Inspection (DAI), which validates
ARP packets against the DHCP snooping binding table (or static ARP ACLs)
and drops contradictions. DAI depends on DHCP snooping being correct;
both are covered in the consolidated defence table below.

### DNS spoofing in depth

On-segment DNS spoofing is a race: the client sends a UDP query, and the
first plausible answer wins. The attacker must match the query name, the
16-bit transaction ID, and the destination port. On the same segment the
attacker sees the query itself, so all three are known and the race is
trivially winnable — this is categorically easier than off-path cache
poisoning of the Kaminsky type, which had to guess the ID and port.

| Variant | Conditions | Notes |
|---|---|---|
| Race the legitimate resolver | Attacker on segment sees the query | Answer arrives first because the attacker is one hop away and the resolver is not |
| Answer for names the resolver would NXDOMAIN | Typos, internal suffixes, search-list expansions | The most reliable interception route: there is no legitimate answer to race |
| Rogue resolver via DHCP | Attacker controls the DHCP offer (see DHCP section) | No race at all; the client asks the attacker directly |
| LLMNR/mDNS substitution | Name never reaches DNS | Covered in the poisoning section below |

Limits that must be recorded honestly in a report:

- DNSSEC-validating stub resolvers reject forged answers for signed
  zones; most enterprise internal zones are unsigned, so this rarely
  saves the internal case.
- DNS over HTTPS / DNS over TLS (RFC 8484 / RFC 7858) to a pinned
  resolver removes the on-segment query entirely. Browsers with DoH
  enabled by default bypass segment DNS spoofing for web names, but OS
  resolution for internal names usually still uses segment DNS.
- A spoofed answer only redirects; what happens next is decided by TLS
  validation on the redirected connection (see TLS interception section).

### DHCP attacks: starvation and rogue servers

DHCP (RFC 2131) is unauthenticated broadcast: a client DISCOVERs, any
server may OFFER. Two attacks follow directly.

| Attack | Mechanism | Consequence | Primary defence |
|---|---|---|---|
| DHCP starvation | Attacker floods DISCOVERs with randomized client MACs (tools: DHCPig, Yersinia, Gobbler) until the pool is exhausted | Legitimate clients get no lease and fall back or fail; sets up the rogue server | Port security limiting MACs per port, DHCP rate limiting, 802.1X |
| Rogue DHCP server | Attacker answers DISCOVERs with its own lease: attacker as default gateway and/or DNS | Full position (gateway) or resolution control (DNS) for every client that accepts the offer | DHCP snooping: only trusted uplink ports may send server messages (OFFER/ACK) |

Notes:

- Starvation alone is a denial of service and is only in scope as the
  setup step for a rogue server proof, with the safety limits from the
  authorization record applying in full.
- The rogue-DNS-only variant is stealthier than rogue gateway: traffic
  still flows through the real gateway, but name resolution is
  attacker-controlled, which converts directly into the DNS spoofing
  position without racing.
- DHCP snooping is the foundation control: it classifies ports as trusted
  (server side) or untrusted, drops server messages on untrusted ports,
  and builds the IP–MAC–port binding table that DAI and IP Source Guard
  consume. A finding that "rogue DHCP succeeded" almost always implies
  snooping is absent or the attacker port was misconfigured as trusted.
- IPv6 has no DHCP dependency for basic addressing (SLAAC), which is why
  the IPv6 attacks below work even on networks that "don't use IPv6".

## Deep dive: name-resolution poisoning and Responder-class tooling

### Protocol-by-protocol behavior

| Protocol | Transport / scope | Who answers | Default state | What the answer elicits |
|---|---|---|---|---|
| LLMNR (RFC 4795) | UDP 5355, multicast 224.0.0.252 / FF02::1:3 | Any host on the link | Enabled on Windows; historically on by default | Client connects to the answerer and typically attempts NTLM authentication |
| NBT-NS | UDP 137, broadcast | Any host on the subnet | Enabled on Windows interfaces unless disabled; NetBIOS over TCP/IP setting decides | Same: connection plus NTLM authentication attempt |
| mDNS (RFC 6762) | UDP 5353, multicast 224.0.0.251 / FF02::FB | Any host on the link | On by default in Windows 10/11 for some name classes, and pervasive in Apple/Linux (Avahi/Bonjour) estates | Service discovery answers steer clients to attacker-advertised services |
| WPAD via LLMNR/NBT-NS/DHCP | Client seeks `wpad` name | Whoever answers for `wpad` | "Automatically detect settings" historically default in Windows/IE lineage; modern Edge/Chrome behavior varies by build | Client fetches `wpad.dat` (a PAC file) from the answerer and routes web traffic per its rules |

Trigger conditions the operator should state precisely: poisoning only
fires when DNS fails — a mistyped hostname, a short name expanded with a
search suffix that does not resolve, a decommissioned server still in a
script, or a single-label name in an application config. Estates generate
these constantly; that background rate is what makes the technique
practical rather than theoretical.

### Responder and Inveigh: what they actually do

Responder (by Laurent Gaffié) listens on the poisoning protocols and
runs a shelf of fake servers. Its relevant, real behaviors:

- Poisoners: LLMNR, NBT-NS, and mDNS can each be toggled; the
  `--disable-ess` and per-protocol settings in `Responder.conf` control
  which servers run (SMB, HTTP, HTTPS, LDAP, MSSQL, FTP, DNS, and
  others).
- Its SMB server elicits NTLMv1/NTLMv2 challenge-response material; its
  HTTP server elicits NTLM or Basic authentication depending on
  configuration. Captured hashes are written per protocol and user in
  its logs, in hashcat-compatible formats (NTLMv2 is hashcat mode 5600,
  NTLMv1 mode 5500).
- Analyze mode (`-A`) listens and reports what it *would* poison without
  answering — the correct first step on an unfamiliar segment, and the
  mode to use when the scope is observation-only.
- Responder's rogue DHCP and WPAD-serving options exist but are separate,
  deliberate escalations, not defaults to leave on.

Inveigh (by Kevin Robertson) is the Windows-native counterpart: a
PowerShell (legacy) and C# implementation that performs the same
LLMNR/NBT-NS/mDNS spoofing and capture from a compromised or lab Windows
host, where installing Python tooling is impractical. Its detection
profile differs: it runs in userland on an endpoint rather than from an
obvious test laptop, so network-only detection misses it and host
telemetry (process, module loads, raw socket use) becomes the surface.

### Detection surfaces for poisoning and capture

| Layer | Signal |
|---|---|
| Network IDS | Suricata/Snort rules for LLMNR/NBT-NS responses from non-standard sources; Zeek logs showing one host answering for many distinct names |
| Honeypot names | A canary hostname that DNS never resolves: any authentication attempt to it is poisoning or capture by definition |
| Endpoint | Sysmon and EDR telemetry for Responder/Inveigh processes, Python on servers, UDP 137/5355 listeners on workstations |
| Authentication logs | NTLM authentications to hosts that are not servers, or to the same unexpected host from many clients in a short window |
| Responder-specific | Responder's default SMB server has fingerprintable behavior; tools such as Conveigh and Zeek responder-detection scripts look for hosts answering LLMNR/NBT-NS for names they cannot own |

The single most effective preventive control remains disabling LLMNR
(Group Policy: "Turn off multicast name resolution") and NetBIOS over
TCP/IP where they are not needed, plus DNS hygiene (registering the
names clients actually ask for) to shrink the fall-through population.

## Deep dive: WPAD abuse

The Web Proxy Auto-Discovery Protocol lets a client find a PAC file that
dictates, per URL, which proxy to use — or to go direct. Whoever serves
the PAC file controls the victim's web routing. Attack paths:

| Path | Mechanism | Notes |
|---|---|---|
| Name poisoning for `wpad` | LLMNR/NBT-NS/mDNS answer, or a wildcard DNS record | The classic Responder route: its WPAD server returns a PAC pointing HTTP traffic at the attacker's proxy |
| Rogue DHCP option 252 | DHCP offer includes a WPAD URL | Requires the rogue-DHCP position; option 252 is honored by some clients and ignored by others — verify per build |
| PAC as interception policy | PAC sends chosen domains via the attacker proxy, everything else DIRECT | Keeps traffic volume low and avoids breaking the client; the proxy then sees plaintext HTTP and can attempt TLS interception on HTTPS |

Consequences and limits, stated honestly:

- A malicious PAC gives a proxy position, not automatic plaintext:
  HTTPS still arrives as CONNECT tunnels and is only readable if the
  client accepts the proxy's certificate (see TLS section).
- Plain HTTP through the proxy exposes content and any Basic or NTLM
  authentication the site requests; Responder's WPAD setup pairs the PAC
  with an authentication-demanding proxy to harvest NTLM material for
  relay.
- Modern browsers have narrowed WPAD: Chrome and Edge sandbox PAC
  resolution and some configurations ignore network-supplied WPAD, while
  OS-level WinHTTP/WinINET behavior differs. The finding must name the
  exact client and setting tested; "WPAD is enabled" asserted from one
  browser is a common overclaim.
- Defence: disable "automatically detect settings" where proxies are not
  used, publish a legitimate `wpad` record pointing at a controlled PAC
  (or a blocking one), and filter PAC content at managed proxies.

## Deep dive: IPv6 rogue RA and DHCPv6 attacks

Many estates run dual-stack hosts on IPv4-only managed networks. IPv6 is
enabled by default on Windows, macOS, and Linux, and SLAAC (RFC 4861 /
RFC 4862) makes every host trust Router Advertisements from the link.

| Attack | Mechanism | Consequence |
|---|---|---|
| Rogue Router Advertisement | Attacker multicasts RAs announcing itself as a router, optionally with a high preference and an RDNSS (RFC 8106) DNS option | Hosts add the attacker as a default router and/or DNS resolver; traffic and resolution flow through the attacker |
| Rogue DHCPv6 | Attacker answers DHCPv6 solicits with its own DNS (address assignment may still come from elsewhere) | Resolution control without touching routing — the basis of mitm6 |
| mitm6 chain (Fox-IT, Dirk-jan Mollema) | Rogue DHCPv6 sets attacker as DNS for a targeted domain; when the victim resolves the WPAD or target name, attacker answers; NTLM authentication to the attacker's HTTP/LDAP services is relayed (typically with ntlmrelayx to LDAPS/AD) | Domain privilege escalation in default-configured Windows estates: relayed machine or user authentication creating accounts or setting resource-based constrained delegation |
| SLAAC address spoofing / fake prefix | RA announces an attacker prefix | Hosts autoconfigure addresses in the attacker's prefix, routing return traffic through the attacker |

Why this works on "IPv6-free" networks: hosts prefer IPv6 when it
appears, Windows requests DHCPv6 by default, and nothing in the IPv4
control stack (DHCP snooping, DAI) sees RA or DHCPv6 traffic at all.

Defences and detection:

| Control | Effect |
|---|---|
| RA Guard (RFC 6105) on switch ports | Drops RAs from ports not connected to legitimate routers |
| DHCPv6 Guard / snooping | Drops DHCPv6 server messages from untrusted ports |
| Disable IPv6 where genuinely unused | Removes the surface; must be done by policy, not by unbinding alone on Windows, which leaves components active |
| Monitor for new IPv6 routers/DNS | IDS alerts on RAs from unknown sources; DHCPv6 server detection in NAC tooling |
| LDAP signing + channel binding, SMB signing | Breaks the relay half of the mitm6 chain even when the position half succeeds |

## Deep dive: SMB relay in depth

### Why signing is the whole question

NTLM relay works because the NTLM messages are self-contained: the
target's challenge is answered by the victim client, and nothing in the
exchange proves the client intended to authenticate to *that* target.
SMB signing breaks the relay because the session key derived during
authentication is used to sign subsequent messages; the relaying attacker
does not know the session key (it never learns the password or its hash
equivalent for this purpose) and cannot produce valid signatures once
the target requires them.

Signing states and their relay consequences:

| Target configuration | Relay outcome |
|---|---|
| Signing disabled | Relay succeeds; attacker can read, write, and (with privilege) execute via the relayed session |
| Signing enabled but not required ("sign if client agrees") | Relay succeeds: the relay simply does not negotiate signing |
| Signing required | Relay fails at session setup / first signed message; target logs a signing or logon event and the session dies |
| SMB encryption required (per share or server-wide) | Relay fails; encryption, like signing, needs the session key |

Version facts worth recording in findings:

- Windows domain controllers have required SMB signing for SYSVOL/NETLOGON
  access for many releases; member servers and workstations historically
  only *enabled* it.
- Microsoft announced and shipped a change making SMB signing required by
  default in Windows 11 24H2 and Windows Server 2025. An estate mid-migration
  is therefore a mixed matrix: the relay test must enumerate per-target
  state, not assume the estate's posture from its newest member.
- SMB1 changes nothing about signing logic but removes modern dialect
  protections; its presence is reported as its own finding.

### Relay target matrix

ntlmrelayx (Impacket) is the reference relay implementation; its target
modules reflect what each protocol accepts. The matrix below is the
test-planning tool: for every in-scope target class, the control that
decides the outcome and the proof ceiling at proof-of-concept level.

| Target | Deciding control | If relay succeeds, PoC ceiling | Notes |
|---|---|---|---|
| SMB file server | SMB signing required | List a test share; with admin, service creation is possible but beyond PoC without written authorization | The original relay target; SAM/LSA dumping via relay is post-exploitation, not PoC |
| LDAP | LDAP signing required | Read-only directory query | Signing and channel binding are separate settings; test both |
| LDAPS | Channel binding (EPA): "always" vs "when supported" | Bind succeeds only when binding is not enforced | LDAPS without enforced channel binding is relayable despite TLS — a frequent surprise finding |
| HTTP / IIS with Windows Auth | Extended Protection for Authentication (EPA) | Authenticated request as the lab identity | EPA binds the NTLM exchange to the TLS channel; absent EPA, TLS does not stop relay |
| AD CS web enrollment (`/certsrv`) | EPA on the enrollment endpoint | Certificate requested as the relayed identity (the ESC8 technique in the AD CS taxonomy) | A machine-account certificate converts a relay into durable impersonation; highest-impact common target |
| AD CS RPC enrollment | EPA / interface protections | Generally resistant in current builds | Record the build; this surface has been hardened specifically against relay |
| MSSQL | ForceEncryption on the server | Query execution as the login, xp_cmdshell only if separately enabled and authorized | Encryption requirement plays the signing role |
| SMTP / IMAP / POP3 with NTLM | Rarely any binding | Authenticated session as the lab mailbox | Legacy but still found on appliances and multifunction devices |
| WinRM / HTTP management | EPA and Kerberos preference | Session as the lab identity | Frequently overlooked in relay inventories |

### Coercion: making the victim authenticate

Relay needs an incoming authentication. Coercion techniques make a
*server or workstation* authenticate to the attacker with its machine
account, which is far more valuable than a user hash because machine
accounts are privileged in directory operations and certificate
enrollment.

| Coercion source | Mechanism (public, documented) | Authentication elicited |
|---|---|---|
| PetitPotam (MS-EFSRPC) | Calls such as `EfsRpcOpenFileRaw` on the Encrypting File System RPC interface induce the host to authenticate to an attacker-specified UNC path | Machine account NTLM to attacker SMB/HTTP |
| PrinterBug (MS-RPRN) | Print Spooler `RpcRemoteFindFirstPrinterChangeNotification` asks the target to connect back to an attacker printer | Machine account NTLM; requires Spooler running, still common on servers it should not be |
| DFSCoerce (MS-DFSNM) | DFS namespace RPC calls with attacker path | Machine account NTLM |
| ShadowCoerce (MS-FSRVP) | File Server VSS Agent RPC calls | Machine account NTLM |
| WebDAV coercion variant | Coerced connection to an HTTP (WebClient) target instead of SMB | NTLM over HTTP, which matters where outbound SMB is filtered but HTTP is not |

Chaining, as proven in public research and reproduced in labs:

1. Coerce a domain controller or server machine account (PetitPotam-class).
2. Relay it to AD CS web enrollment (ESC8) to obtain a certificate for
   that machine account.
3. Use the certificate to request a Kerberos TGT for the machine account
   (PKINIT), converting a one-shot relay into reusable authentication.
4. With a DC's machine account, directory replication (DCSync-class
   operations) becomes possible — this last step is impact demonstration
   territory and is named in reports, not executed, at PoC scope.

Microsoft's PetitPotam mitigations are the defence checklist for this
chain: disable NTLM where possible, require SMB signing, enable EPA on
AD CS and IIS, apply KB5005413 guidance (disable the EFS RPC behaviors /
NTLM on domain controllers per the advisory), and stop the WebClient
service on servers. Note the honest limit: several coercion interfaces
remain reachable in current builds; the chain is broken at the *relay*
link (signing/EPA) more reliably than at the coercion link.

### Reflection is not relay

NTLM *reflection* — bouncing a host's authentication back to itself —
was closed by MS08-068 for SMB. Later research (including the 2025
CVE-2025-33073 class of bypasses involving crafted DNS records and
reflection to other local services) shows the boundary is still actively
probed. Reports must distinguish: cross-host relay (this skill's core),
same-host reflection (a patching finding), and local NTLM bypasses.

## Deep dive: Kerberos relay and binding notes

Kerberos resists classic relay better than NTLM because service tickets
are issued for a specific SPN: a ticket for `cifs/fileserver` cannot be
presented to `ldap/dc`. The residual surfaces an operator should know:

| Surface | Reality |
|---|---|
| SPN-agnostic services | Where a service accepts tickets for multiple or wildcard SPNs, or where HTTP services share SPNs loosely, cross-service presentation has been demonstrated (the KrbRelay / KrbRelayUp research line) |
| Local privilege via relay | KrbRelayUp chained resource-based constrained delegation locally: relay a machine's own Kerberos authentication to LDAP to configure RBCD on itself, then impersonate an administrator to the same host. This is a local escalation chain, mitigated by LDAP signing/channel binding on DCs and by restricting who can set RBCD attributes |
| Downgrade to NTLM | The most practical "Kerberos relay" in estates is avoiding Kerberos: reach the service by IP address (SPN lookup fails, client falls back to NTLM) or poison name resolution so the SPN is attacker-chosen. Defence: restrict NTLM, and note that IP-based access is itself an audit signal |
| Channel binding for Kerberos | Kerberos supports channel binding via the authenticator; EPA enforcement on the receiving service is what makes it decisive, same as for NTLM |

Rule of thumb for reports: Kerberos findings are almost always
*fallback* findings (NTLM was reachable) or *configuration* findings
(RBCD writable, EPA absent), not breaks of Kerberos itself. State them
that way.

## Deep dive: TLS interception realities

### Why classic sslstrip mostly fails now

sslstrip (Moxie Marlinspike, 2009) rewrote HTTPS links in plaintext HTTP
pages to HTTP and proxied the real HTTPS connection itself. It depended
on the victim starting on HTTP. Three changes collapsed that assumption:

| Change | Effect |
|---|---|
| HSTS (RFC 6797) | After one secure visit, the browser refuses HTTP for the host for the policy lifetime; the strip never gets its plaintext page |
| HSTS preload lists | Major browsers ship built-in HSTS entries for popular domains, so even the *first* visit is HTTPS — the first-visit gap sslstrip needed is closed for preloaded sites |
| HTTPS-First / HTTPS-Only modes | Browsers attempt HTTPS by default and warn or block on fallback, shrinking the population of genuine HTTP entry points |

What remains testable today, honestly framed:

- Sites and internal applications that still serve an HTTP entry point
  with no HSTS: the strip still works there, and the finding is the
  missing HSTS / HTTP listener, not sslstrip itself.
- Non-browser clients: mobile apps, update agents, IoT, and API clients
  with their own HTTP stacks often have no HSTS at all. Internal names
  are never preloaded. This is where downgrade proofs still land.
- HSTS applies per host and only after a *successful* HTTPS visit over a
  trusted connection; it never protects the very first visit to a
  non-preloaded host, and `includeSubDomains` gaps leave sibling hosts
  strippable.

### What interception actually requires in 2026 estates

| Path | Requirement | Honest characterization |
|---|---|---|
| Enterprise proxy CA installed | Managed trust store contains the proxy CA | Legitimate architecture; testing verifies scope (which categories are bypassed, e.g. finance/health) and pinning exceptions |
| Test CA installed on lab device | Tester controls the device trust store | Proves visibility capability only, per the earlier technique notes |
| Client validation flaw | App disables validation, accepts any chain, or checks chain but not hostname | The real finding class; test per client build |
| User click-through | Browser warning bypassed by the user | A human-factors result: modern browsers make this multi-step and hide it behind interstitials; record the exact steps, do not equate with silent interception |
| Protocol downgrade to plaintext service | Service offers plaintext fallback (LDAP simple bind, SMTP without TLS) | Not a TLS break; a fallback finding |

Certificate warnings are data, not obstacles to narrate around: the
report records which clients hard-fail (HSTS errors and pinning failures
cannot be clicked through in mainstream browsers), which warn with a
bypass, and which proceed silently. Certificate Transparency also means
a publicly trusted certificate issued for the victim name by a real CA
would be publicly logged — one reason interception at scale uses private
CAs on managed devices rather than mis-issued public certificates.

## Deep dive: captive portals

Captive portals are deliberate MITM infrastructure, and testing them
checks the boundaries of that legitimacy.

How detection works (the endpoints are public and stable):

| OS | Probe | Expected result |
|---|---|---|
| Android / ChromeOS | `http://connectivitycheck.gstatic.com/generate_204` | HTTP 204 with empty body |
| Windows | `http://www.msftconnecttest.com/connecttest.txt` | Body `Microsoft Connect Test` |
| Apple | `http://captive.apple.com/hotspot-detect.html` | Page containing `Success` |

Any other response tells the OS a portal exists, and it opens a
restricted browser view (Captive Network Assistant on Apple, the Android
sign-in activity, Windows' NCSI flow). Test points:

- Pre-authentication reach: what resolves and connects before login
  (DNS is usually open; DNS tunneling through the portal is the classic
  pre-auth escape and a real finding where it works).
- Session binding: is portal authorization bound to MAC, IP, or a token?
  MAC cloning of an already-authorized lab device is the standard bypass
  proof — the portal sees the authorized MAC and admits the clone.
- TLS behavior: the portal may redirect HTTP probes but must not
  intercept HTTPS; a portal (or rogue AP imitating one) that presents
  certificates for real sites tests user click-through in its purest
  form.
- Rogue portal risk: any AP can imitate a portal login page and harvest
  credentials entered into it. The control is user behavior plus
  enterprise profiles that never join open SSIDs; the test proves how
  indistinguishable the imitation is, using lab credentials only.

## Deep dive: 802.1X and NAC bypass concepts

802.1X authenticates a *port* (or session) before granting network
access. Bypass concepts target the gap between "the port is authorized"
and "this specific device was authenticated".

| Concept | Mechanism | Condition |
|---|---|---|
| Piggyback behind an authenticated device | Attacker inserts a hub/bridge between an authenticated endpoint (often a VoIP phone with a pass-through port, or a workstation) and the switch; the attacker's traffic rides the open port | Switch port configured for single-host mode without per-device re-authentication; multi-auth mode defeats it |
| MAC spoofing of an authorized device | Attacker clones the MAC of a printer or phone admitted via MAB (MAC Authentication Bypass) and takes its port when it is offline, or duplicates it where checks are lax | MAB in use for headless devices; printers are the classic weak identity |
| MAB profiling abuse | NAC admits devices by fingerprint (DHCP options, CDP/LLDP, HTTP user agent); attacker mimics a printer's fingerprint | Profiling-based NAC without cryptographic identity |
| Fail-open behavior | When the RADIUS server is unreachable, ports fall back to a critical/auth-fail VLAN — test whether that VLAN is more privileged than intended | Misconfigured critical VLAN |
| Guest / remediation VLAN escape | The restricted VLAN still reaches internal services (DNS, update servers) that provide a pivot | Over-broad ACLs on the restricted segment |

Honest framing: 802.1X with EAP-TLS and per-device certificates,
multi-auth port mode, and certificate-based (not MAC-based) admission
for headless devices close most of these. MAB is an admission that the
device cannot authenticate; every MAB entry is a standing spoofing
invitation and belongs in the finding inventory as such, with the
compensating controls (profiling, port security, restricted VLAN)
recorded beside it.

## Consolidated detection and defence matrix

One row per technique in this skill: the control that prevents it, the
telemetry that detects it, and the retest signal that proves the control
works. This is the table to copy into a remediation plan.

| Technique | Prevention | Detection | Retest pass signal |
|---|---|---|---|
| ARP spoofing | DAI + DHCP snooping; static ARP for critical pairs; 802.1X | arpwatch MAC changes; switch DAI drop logs; IDS gratuitous-ARP rate | Poisoning replies dropped at the port; victim cache never changes |
| DHCP starvation | Port security (max MACs per port); DHCP rate limiting; 802.1X | DHCP pool exhaustion alarms; DISCOVER rate per port | Pool survives the flood window; legitimate client still leases |
| Rogue DHCP server | DHCP snooping trusted-port discipline | Rogue-server detection in NAC/IDS; clients reporting unexpected gateway/DNS | Attacker OFFER dropped; no client accepts a rogue lease |
| DNS spoofing | DoH/DoT to managed resolvers; DNSSEC validation; segmentation | Resolver answer anomalies; IDS on-segment answer races | Forged answers ignored or never seen by the client |
| LLMNR/NBT-NS poisoning | Disable both protocols by GPO; DNS hygiene | Honeypot-name authentications; Zeek/IDS responder alerts | No client connects or authenticates to the poisoner |
| mDNS abuse | mDNS gateway scoping; disable where unused | Unexpected service advertisements in discovery logs | Attacker-advertised service not accepted by lab clients |
| WPAD abuse | Disable auto-detect; publish controlled `wpad`; DHCP option 252 governance | PAC fetch logs to non-corporate hosts; proxy config drift alerts | Lab client fetches only the managed PAC or none |
| IPv6 rogue RA | RA Guard; DHCPv6 Guard; disable IPv6 by policy where unused | IDS RA-from-unknown-source alerts; new-router monitoring | RAs dropped at access ports; no rogue default route installed |
| DHCPv6 / mitm6 | DHCPv6 Guard; LDAP signing + channel binding (breaks the relay half) | Rogue DHCPv6 server alerts; unexpected IPv6 DNS in client configs | Victim keeps legitimate DNS; relay to LDAP fails binding check |
| NTLM capture | Disable LLMNR/NBT-NS; restrict NTLM; strong passwords (length over complexity theatre) | Honeypot authentications; NTLM-to-non-server alerts | No material captured in the test window |
| NTLM relay to SMB | Require SMB signing (default in Windows 11 24H2 / Server 2025); disable SMB1 | Signing-failure and anomalous-source logons on targets | Relay dies at session setup; failure logged server-side |
| NTLM relay to LDAP/LDAPS | LDAP signing + channel binding "always" | Bind anomalies; DC security logs for unbound NTLM binds | Relayed bind rejected with binding error |
| Relay to AD CS (ESC8) | EPA on enrollment endpoints; prefer RPC enrollment; restrict enrollment permissions | Certificate requests from unusual sources/hosts for machine accounts | Relayed request rejected; no certificate issued |
| Coercion (PetitPotam-class) | Disable NTLM on DCs per KB5005413 guidance; patch; stop WebClient on servers; EPA/signing at relay targets | Machine-account logons to unexpected hosts; EFS/Spooler RPC anomaly monitoring | Coerced authentication, if elicited at all, cannot be relayed anywhere useful |
| TLS stripping | HSTS with preload submission; HTTPS-only listeners; no HTTP entry point | HTTP requests for the application in proxy logs | Client never completes a plaintext session |
| STARTTLS stripping | Require TLS (implicit TLS ports, MTA-STS / enforced StartTLS policies) | Sessions without TLS in mail/LDAP logs | Interference yields connection failure, logged |
| Captive portal bypass | Bind authorization to per-session token, not MAC alone; restrict pre-auth DNS | Multiple IPs/devices per authorized identity; DNS tunnel heuristics | Cloned-MAC lab device not admitted |
| 802.1X bypass | EAP-TLS; multi-auth port mode; certificate identity for headless devices; least-privilege critical VLAN | NAC logs for duplicate MACs, fingerprint changes on a port | Piggybacked/cloned device gets no access or lands in the restricted VLAN |

## Worked walkthrough: relay chain in a lab estate

A complete, minimal proof combining the sections above. All hosts are lab
builds; the account is created for the test.

Environment:

| Role | Build / configuration |
|---|---|
| Client | Windows 11 lab workstation, LLMNR enabled, standard user `LAB\relay.tester` |
| File server | Windows Server 2019 member server, SMB signing enabled but not required |
| Domain controller | LDAP signing not required; channel binding set to "when supported" |
| AD CS | Enterprise CA with web enrollment published, EPA not enabled on `/certsrv` |
| Tester | Linux host on the same segment running Responder and ntlmrelayx |

Steps and evidence:

1. **Scope check.** Authorization record names the segment, the lab
   account, the file server and AD CS as relay targets, and a read-only
   proof ceiling. Responder is configured to answer only the agreed
   test name; ntlmrelayx target list contains only the two named hosts.
2. **Passive baseline (30 minutes).** Capture shows background LLMNR
   fall-through from several lab hosts for decommissioned names —
   confirming the trigger population exists before any active step.
3. **Capture proof.** The lab client is directed (per the test plan) to a
   mistyped share name. Responder answers the LLMNR query; the client
   authenticates with NTLMv2. Capture file records the lab account's
   challenge-response only. Finding half one: poisoning elicits
   relayable material from a default-configured client.
4. **Relay proof to SMB.** The exchange is repeated with ntlmrelayx
   relaying to the file server. The server accepts the session and lists
   the agreed test share. The *server's* security log shows the lab
   logon sourced from the tester host — the destination-side evidence
   the report requires. Control probe: the same relay against a second
   server with signing required fails at session setup, proving the
   control, not luck, decides the outcome.
5. **Coercion + AD CS escalation proof (named separately in scope).** A
   PetitPotam-class call induces the lab file server's machine account
   to authenticate to the tester; ntlmrelayx relays it to the AD CS web
   enrollment endpoint, which issues a certificate for the machine
   account. The CA's issued-certificates log is the evidence. This is
   recorded as a separate, higher-severity finding: the chain converts a
   segment position into durable machine impersonation. No use is made
   of the certificate beyond confirming issuance; it is revoked at
   teardown and the revocation recorded.
6. **Negative proofs.** Relay to LDAPS fails once channel binding is set
   to "always" on a test DC — recorded as an effective control. The
   IPv6 path is tested with a rogue RA: RA Guard on the lab switch drops
   it; recorded as an effective control with the switch log excerpt.
7. **Teardown.** Responder and relay stopped; poisoned caches expire and
   are verified clear by a fresh resolution test; the certificate is
   revoked; captured material inventoried and destroyed per the
   authorization record; normal authentication from the lab client to
   both servers verified.
8. **Findings written.** Three findings, separated by consequence class:
   (a) poisoning elicits NTLMv2 from default clients (capture);
   (b) SMB relay accepted where signing is not required (relay);
   (c) coercion-to-AD CS chain yields a machine certificate (relay with
   durable consequence). Each cites its destination-side log, names the
   exact configuration state, and maps to the defence matrix row that
   closes it.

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

## Sources & references

> [!NOTE]
> Primary sources first: MITRE ATT&CK for technique taxonomy,
> Microsoft documentation for signing/channel-binding/EPA behaviour,
> and RFCs for the protocols being poisoned, relayed, or downgraded.
> Tool behaviour is cited to the tool's own project.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| MITRE ATT&CK® — Adversary-in-the-Middle (T1557) | https://attack.mitre.org/techniques/T1557/ | MITM family taxonomy, including LLMNR/NBT-NS poisoning and SMB relay (T1557.001) |
| MITRE ATT&CK® — Adversary-in-the-Middle: LLMNR/NBT-NS Poisoning and SMB Relay (T1557.001) | https://attack.mitre.org/techniques/T1557/001/ | Poisoning-to-relay chain and its detection guidance |
| Microsoft Learn — Control SMB signing behavior | https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-signing | SMB signing states, defaults, and why required signing breaks relay |
| Microsoft Learn — LDAP signing for Windows Server | https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/ldap-signing | LDAP signing requirements and audit events for unsigned binds |
| Microsoft Security Advisory ADV190023 — Guidance for enabling LDAP channel binding and LDAP signing | https://msrc.microsoft.com/update-guide/vulnerability/ADV190023 | Channel-binding token requirements ("when supported" vs "always") |
| Microsoft Learn — Extended Protection for Authentication overview | https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/extended-protection-for-authentication-overview | EPA binding of authentication to the TLS channel (IIS, AD CS enrollment) |
| Microsoft KB5005413 — Mitigating NTLM Relay Attacks on Active Directory Certificate Services (AD CS) | https://support.microsoft.com/en-us/servicing/os/windows-server/2021/07/kb5005413-mitigating-ntlm-relay-attacks-on-active-directory-certificate-services-ad-cs | PetitPotam/ESC8 mitigation checklist: EPA, SMB signing, NTLM restrictions |
| RFC 826: An Ethernet Address Resolution Protocol | https://www.rfc-editor.org/rfc/rfc826.html | ARP's unauthenticated cache-update behaviour behind ARP spoofing |
| RFC 4795: Link-Local Multicast Name Resolution (LLMNR) | https://www.rfc-editor.org/rfc/rfc4795.html | LLMNR query/answer model that poisoning answers exploit |
| RFC 6762: Multicast DNS | https://www.rfc-editor.org/rfc/rfc6762.html | mDNS responder behaviour and link-local scope |
| RFC 2131: Dynamic Host Configuration Protocol | https://www.rfc-editor.org/rfc/rfc2131.html | Unauthenticated DHCP offer model behind rogue-server position |
| RFC 6797: HTTP Strict Transport Security (HSTS) | https://www.rfc-editor.org/rfc/rfc6797.html | Why classic sslstrip fails after a secure visit; first-visit boundary |
| Responder (lgandx) | https://github.com/lgandx/Responder | Poisoner toggles, analyze mode (`-A`), and fake-server behaviour |
| Impacket (Fortra) | https://github.com/fortra/impacket | ntlmrelayx target modules, `-smb2support`, interactive (`-i`) relay mode |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

network-mitm - build the interception stack for your own lab segment.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/network_mitm.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py network-mitm --help
```

Sinopsis: `usage: network_mitm [-h] [--iface IFACE] [--targets TARGETS] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py network-mitm --iface 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py network-mitm --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--iface IFACE` | — |
| `--targets TARGETS` | — |
| `--out OUT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
