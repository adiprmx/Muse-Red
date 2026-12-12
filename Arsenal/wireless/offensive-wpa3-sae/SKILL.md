---
name: offensive-wpa3-sae
description: Authorized WPA3-SAE assessment covering transition-mode downgrade, Dragonblood-class flaws and timing side channels for lab and owned networks when validating modern Wi-Fi deployments.
---
# WPA3-SAE Attacks
Authorized evaluation of WPA3-Personal (SAE) networks, their transition modes, and the implementation flaws that can return them to WPA2-era risk.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
WPA3-Personal replaces the WPA2 pre-shared key exchange with
Simultaneous Authentication of Equals (SAE), a password-
authenticated key exchange based on the Dragonfly handshake.
SAE was designed to fix the central WPA2-PSK failure: an
observer who captures a handshake can no longer test password
guesses offline at GPU speed, and each session gains forward
secrecy so a password learned later does not decrypt old traffic.

> **The principle:** When SAE is implemented correctly, with a strong password, Protected Management Frames required, and no weaker fallback, the practical attack surface shrinks dramatically.

Real
deployments rarely present that clean picture:

- Early SAE implementations carried the Dragonblood family of
  flaws: timing and cache side channels, group negotiation
  weaknesses, and denial-of-service vectors around the commit
  exchange.

Core protocol facts the operator must hold:

- SAE is a two-phase exchange: a commit phase where both sides
  exchange a scalar and an element derived from the password,
  and a confirm phase proving both derived the same key.
- The password element (PWE) derivation is the sensitive step.
  Hunting-and-pecking iterates a hash until it lands on the
  curve; iteration count leaks through timing. Hash-to-element
  (H2E) derives the element directly and removes that leak
  when actually negotiated and enforced.
- SAE negotiates a finite-field or elliptic-curve group. If a
  client or AP can be steered to a weaker or unsupported group,
  the exchange fails, loops, or in flawed stacks falls back.
- The resulting PMK is bound to the peer MAC addresses and the
  commit values, which is what blocks precomputation and gives
  forward secrecy when ephemeral values are properly generated.
- WPA3-Personal mandates PMF (802.11w). Deauthentication as a
  capture trigger largely disappears; assessments must plan
  for passive observation and protocol-level interaction.
- Transition mode advertises both SAE and PSK AKMs. A WPA2-only
  client uses PSK; crucially, an attacker can often choose the
  WPA2 leg against a transition AP if the same password protects
  both, collapsing WPA3 assurance back to offline cracking.

This skill tests what is actually deployed, not what the
datasheet claims: mode, groups, H2E support, PMF enforcement,
firmware patch level for Dragonblood-class issues, and client
behaviour when the preferred path is refused.

## When to use
Use this skill when all of the following are true:

- The engagement explicitly includes wireless and names the
  target SSID or the WPA3 deployment under review.
- The network advertises WPA3-Personal, WPA2/WPA3 transition,
  or the owner claims a WPA3 migration whose completeness is
  the question under test.
- The objective is to validate downgrade resistance, SAE
  implementation quality, password strength under the SAE
  model, or client handling of hostile AP behaviour in a lab.

Typical triggers:

- An organisation migrated to WPA3 but kept transition mode
  "temporarily" and needs evidence of the residual WPA2 risk.
- New APs or controllers were deployed with vendor-default SAE
  settings that have never been independently checked.
- A vulnerability review flagged Dragonblood CVEs against the
  deployed firmware train and patch status is uncertain.
- A lab exercise requires demonstrating why WPA3 alone does
  not fix a weak, shared, widely known password.

Do not use this skill when:

- The target is WPA3-Enterprise / 802.1X only, with no SAE leg.
  That assessment centres on EAP methods and certificates.
- The network is a third party's, a neighbour's, or otherwise
  outside the written scope, even if it is reachable from site.
- The plan depends on sustained denial of service. SAE commit
  flooding is tested, if at all, as a bounded resilience check
  under explicit authorization, never as disruption.
- Side-channel measurement would require physical access to
  client hardware that the scope does not grant.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. WPA3 testing involves protocol interaction that naive tooling performs aggressively. Each interaction class is authorized separately and logged separately.

Before transmitting any frame, record:

| Field | What to record |
|---|---|
| Authorizer | Name, role, organisation, contact, date of signature |
| Target SSIDs | Exact SSID strings and whether transition mode is expected |
| Target BSSIDs | AP MACs, controller, firmware version if owner discloses it |
| Client fleet | Test clients owned by the lab vs staff devices in production |
| Permitted modes | Passive only / SAE interaction / downgrade attempt / rogue AP in lab |
| Rogue AP allowance | Explicit yes/no, lab-only location, SSID/BSSID to clone if allowed |
| DoS boundaries | Commit-flood testing forbidden or bounded rate, count, duration |
| Location | Site, survey boundary, neighbouring tenants, lab isolation |
| Time window | Start, end, timezone, blackout periods, escalation contact |
| Data handling | Capture storage, encryption, retention, destruction date |
| Stop conditions | Operational impact, complaint, safety system, out-of-scope AP |

Authorization rules:

1. Downgrade testing against production clients can disconnect
   or confuse real users. Prefer lab clients that replicate
   the fleet. Production downgrade attempts need explicit,
   separate permission naming the clients and window.
2. A rogue or cloned AP, even in a lab, is authorized only for
   the named SSID/BSSID, the named room or shielded space, and
   the named duration. Never broadcast a cloned production SSID
   where unconsenting clients may associate.
3. Side-channel work is measurement, not extraction magic. The
   scope must state which device is measured, how many samples
   may be collected, and whether the device is lab-owned.
4. Online password guessing against SAE is rate-limited by the
   protocol and by AP anti-clogging. Do not attempt bulk online
   guessing against production. Password strength conclusions
   come from policy, disclosure review, and lab demonstration.
5. Captures and timing datasets are sensitive evidence. Encrypt
   at rest, hash at creation, and restrict to the engagement.
6. A password recovered via the WPA2 transition leg is a
   credential. Handle it exactly as a recovered PSK: vault
   storage only, redacted in reporting, no opportunistic reuse
   against other systems without separate authorization.
7. Confirm regulatory domain, permitted channels, and transmit
   limits for the country of operation before any active step.

## Workflow

```mermaid
flowchart LR
    A["1 · Preparation and lab replication"] --> B["2 · Passive discovery and mode determination"] --> C["3 · SAE exchange observation"] --> D["4 · Transition-mode downgrade assessment"] --> E["5 · Dragonblood-class implementation review"] --> F["6 · Side-channel measurement (lab only)"] --> G["7 · Password and policy review under SAE"] --> H["8 · Analysis, reporting, and clean-up"]
```
Phases are ordered from passive truth-gathering to increasingly
active protocol interaction. Stop at the earliest phase that
answers the engagement question; activity is not thoroughness.

### Phase 1 - Preparation and lab replication
1. Build or confirm a lab replica: same AP model and firmware
   if possible, same SSID configuration, a set of test clients
   covering the fleet (modern H2E, legacy SAE, WPA2-only).
2. Prove the observation pipeline on the lab network: capture
   a full SAE exchange, identify commit/confirm frames, and
   record group and H2E signalling before going to site.
3. Record adapter, chipset, driver, antenna, host, and tooling
   versions. SAE interaction is driver-sensitive; an adapter
   that cannot send the needed frames invalidates later phases
   if discovered late.
4. Create the engagement evidence directory, naming scheme,
   and encrypted storage. Synchronize clocks across hosts.

### Phase 2 - Passive discovery and mode determination
1. Survey 2.4 GHz, 5 GHz, and 6 GHz as applicable. Note that
   6 GHz operation is WPA3-only by rule, which changes the
   transition analysis per band.
2. For each BSSID advertising the target SSID, record: RSN
   information element, AKM suites (PSK, SAE, or both), pairwise
   and group ciphers, PMF capable/required bits, SAE group
   signalling, and H2E capability in beacons and probes.
3. Classify each AP: WPA3-only, transition, WPA2-only with a
   WPA3 marketing claim, or inconsistent across APs in the
   same ESS. Inconsistency across a roaming set is a finding.
4. Record connected clients and, passively, the AKM each client
   actually negotiates. A transition network where most clients
   already use SAE has a different migration cost than one
   where most still use PSK.
5. Confirm BSSID identity with the owner to exclude neighbours
   using the same SSID string. All later phases bind to BSSID.

### Phase 3 - SAE exchange observation
1. With a lab or authorized test client, perform a normal SAE
   association on the target channel, adapter locked, no hopping.
2. Verify from the capture: commit exchange present, group used,
   H2E used or hunting-and-pecking signalled, confirm succeeds,
   followed by the 4-way handshake that installs session keys.
3. Record failure behaviour: wrong password produces a clean
   failure without fallback to PSK on a WPA3-only SSID. Any
   silent fallback is documented frame by frame.

### Phase 4 - Transition-mode downgrade assessment
1. Confirm the precondition: transition AP offers both AKMs
   and the same password is believed to protect both legs.
   If passwords differ by design and that is proven, the
   classic downgrade-to-crack path is closed; record the proof.
2. Using a test client, associate via the WPA2-PSK leg to the
   transition AP. Capture the ordinary WPA2 4-way handshake.
3. Treat that handshake exactly as a WPA2-PSK capture: convert,
   validate, and crack offline within the agreed budget. The
   WPA3 strength of the SAE leg is irrelevant if the PSK leg
   yields the shared password.
4. Test client steering: in the lab, present conditions where
   a dual-capable client is offered only the PSK leg (rogue
   element only if separately authorized) and record whether
   the client accepts, warns, or refuses based on its stored
   profile. Modern clients that have used SAE for a network
   may refuse PSK for it; older profiles often do not.
5. Report downgrade as a chain, not a slogan: transition on,
   shared password, PSK handshake capturable, crack cost
   measured, password therefore protects the SAE leg in name
   only.

### Phase 5 - Dragonblood-class implementation review
1. Establish firmware and supplicant/hostap versions for APs
   and representative clients from owner records and observed
   signalling. Map them to the Dragonblood disclosures:
   CVE-2019-13377 (timing, hunting-and-pecking), CVE-2019-13456
   and related EAP-pwd issues where relevant, group downgrade
   handling, and commit-flood resource exhaustion.
2. Where versions are patched and H2E is negotiated, the
   historical side channel is expected to be closed. Verify
   H2E in captures rather than trusting the version string.
3. Where legacy hunting-and-pecking is still negotiated, plan
   Phase 6 measurement on lab hardware only.
4. Test group negotiation in the lab: offer an unsupported or
   weaker group first and record whether the peer retries with
   a stronger group cleanly, loops, or can be pinned weaker.
   Never run negotiation abuse against production clients.

### Phase 6 - Side-channel measurement (lab only)
1. State the hypothesis before measuring: for example, that
   PWE iteration count, and therefore response timing, differs
   measurably by password candidate on the unpatched stack.
2. Fix every variable except the candidate: same device, same
   AP, same channel conditions, same group, wired timing
   reference where possible. Wireless timing is noisy; the
   experimental design must average and interleave samples.
3. Collect commit-response timings for a small, authorized
   candidate set that includes the known lab password as a
   control. Randomize order and repeat enough to estimate
   variance honestly.
4. Analyse statistically: report distributions, overlap, and
   classification accuracy with confidence, not a single
   cherry-picked trace. A side channel that needs thousands
   of samples per bit of information is reported with that cost.
6. If the target stack uses H2E, demonstrate the absence of
   the hunting-and-pecking timing signal as the positive
   control that the mitigation works.

### Phase 7 - Password and policy review under SAE
1. SAE blocks offline cracking of its own exchange, but a weak
   password remains vulnerable to online guessing throttled by
   the AP, to recovery via the transition leg, and to simple
   disclosure because it is still one shared secret for all users.
2. Review generation, length, sharing, storage, and rotation
   with the owner. Interview evidence and document review are
   the method here; do not run bulk online guessing in production.
3. In the lab, demonstrate online-guess throttling: a handful
   of wrong attempts, their latency, any lockout or clogging
   response, and the log/alert the owner actually receives.
4. Check for password reuse from the WPA2 era: a network that
   "migrated" but kept the same password kept its old exposure,
   including every previously captured WPA2 handshake.

### Phase 8 - Analysis, reporting, and clean-up
1. Separate findings by layer: configuration (transition, PMF,
   groups), implementation (firmware, H2E, Dragonblood patch
   state), and secret management (password quality and reuse).
2. For each finding give the measured cost to an attacker:
   proximity, equipment class, samples or candidates needed,
   and time on recorded hardware.
3. Recommend an ordered exit from transition mode: client
   inventory, H2E-capable fleet threshold, WPA3-only SSID in
   parallel, migration date, and only then transition shutdown.
4. Securely delete captures, timing data, and any recovered
   password material per retention terms; log the deletion.
5. Restore adapters, lab APs, and test client profiles, and
   close the activity log with every active step accounted for.

## Techniques
### Deployment mode variants

| Variant | AKMs advertised | PMF | Offline crack of SAE leg | Main residual risk |
|---|---|---|---|---|
| WPA3-only, H2E, patched | SAE only | Required | No (by design) | Weak/shared password, implementation bugs |
| WPA3-only, legacy PWE | SAE only | Required | No, but timing leak possible | Dragonblood timing on unpatched stacks |
| Transition, shared password | SAE + PSK | Optional for PSK leg | No, but PSK leg fully crackable | Downgrade collapses to WPA2 risk |
| Transition, distinct passwords | SAE + PSK (different secrets) | Optional | No; PSK leg cracks its own secret only | Confusion, PSK segment still weak |
| WPA2-only (mislabelled WPA3) | PSK only | Optional/disabled | Yes, ordinary WPA2 path | Entire WPA2-PSK exposure |
| 6 GHz WPA3-only | SAE (or OWE/Enterprise per design) | Required | No | Client support gaps, misconfiguration |

### Downgrade and steering techniques

| Technique | Precondition | Signal of success | Conditions / limits | Edge cases |
|---|---|---|---|---|
| Passive PSK-leg capture | Transition on, WPA2 client connects | WPA2 handshake for target BSSID | No active frames needed | No WPA2 clients in window: dwell or lab client |
| Lab client PSK association | Transition on, test client, scope allows | Association via PSK AKM completes | Proves leg is open, not that staff clients use it | Some APs restrict PSK by MAC/policy |
| Client profile steering (lab rogue) | Rogue AP authorized, lab only | Dual-capable client accepts PSK for known-SAE SSID | Client profile dependent | Patched clients remember SAE and refuse |
| RSN element mismatch probe | Lab AP/clients | Client/AP accept inconsistent RSN info | Implementation flaw, not configuration | Behaviour varies sharply by supplicant version |
| Band steering observation | Same SSID on 2.4 (transition) and 6 GHz (WPA3-only) | Client picks weaker band/leg | Passive observation | Band preference is often driver policy, not user choice |
| Group downgrade attempt (lab) | SAE peer with multiple groups | Peer pinned to weaker group or loops | Lab only, bounded | Correct stacks reject and retry stronger |

### Dragonblood-class flaw families

| Family | Root cause | Observable | Affected posture | Mitigation to verify |
|---|---|---|---|---|
| Timing side channel (hunting-and-pecking) | PWE loop count depends on password and MACs | Commit timing correlates with candidate | Unpatched, H2E absent | H2E negotiated, patched supplicant/hostap |
| Cache side channel | Branch/cache behaviour in PWE derivation | Co-located measurement leaks iteration info | Shared-device lab setups | Patch level, H2E, no co-location in production |
| Group downgrade | Negotiation not authenticated early enough | Weaker group accepted after refusal | Multi-group peers, old stacks | Current firmware, restricted group policy |
| Commit-flood exhaustion | SAE commit is CPU-expensive, pre-auth | AP stops serving SAE under bounded load | No/weak anti-clogging | Anti-clogging tokens observed, firmware current |
| Invalid curve / element handling | Insufficient validation of peer element | Exchange crash or abnormal confirm | Specific old implementations | Vendor patch, lab validation only |
| Transition downgrade | Same password, two AKMs | PSK leg yields password (see above) | All shared-password transition nets | Distinct secrets, then WPA3-only migration |
| EAP-pwd analogues | Same Dragonfly flaws in EAP-pwd | Similar timing/group issues | Only where EAP-pwd deployed | Scope check; not an SAE-Personal finding by default |

### Side-channel measurement design

| Design element | Good practice | Common flaw |
|---|---|---|
| Control candidate | Known lab password interleaved as control | Measuring only unknown candidates, no ground truth |
| Sample count | Pre-registered count based on variance pilot | Stopping when a graph "looks separated" |
| Randomization | Candidate order randomized per block | Fixed order confounds drift with candidate effect |
| Environment | Fixed channel, fixed positions, quiet RF window | Measuring during busy production RF |
| Statistic | Distribution comparison with effect size and CI | Single mean difference quoted as proof |
| Cost statement | Samples and time per candidate decision stated | Claiming "password recovery" from a 1-bit distinguisher |

### SAE exchange signals in a capture

| Signal | Where seen | Meaning |
|---|---|---|
| Authentication frame, algorithm SAE (3) | Auth sequence | SAE in progress, not legacy Open/Shared |
| Commit frame with group ID | First SAE auth frame | Group under negotiation; record it |
| H2E status / RSN extension | Beacon, probe, association | Hash-to-element supported/used |
| Confirm frame with send-confirm counter | Second SAE auth phase | Both sides derived matching keys |
| Anti-clogging token present | Commit under load | AP invoked clogging defence |
| Follow-on 4-way handshake | EAPOL after association | Session keys installed; SAE itself already succeeded |
| SAE failure then PSK attempt | Same client, same SSID, short interval | Potential fallback behaviour: investigate and document |

### Password attack economics under SAE

| Path | Attacker cost | Defender lever |
|---|---|---|
| Offline crack of SAE capture | Not available by design | Keep it that way: no transition fallback |
| Offline crack via transition PSK leg | GPU cost identical to WPA2 | Remove transition or separate passwords |
| Online guessing vs SAE | One exchange per guess, AP throttling | Strong generated password, alerting, rate handling |
| Timing distinguisher (unpatched) | Many samples per candidate, lab-grade conditions | Patch, enforce H2E |
| Disclosure / reuse | Near zero if password is posted or reused | Generation, distribution discipline, rotation on exposure |

## Tooling
> [!TIP]
> Tools are described by role. SAE tooling is less mature and more driver-sensitive than WPA2 tooling; validate every active capability against the lab replica and record versions.

### Roles

| Role | Concept | Representative tools |
|---|---|---|
| Survey / capture | Monitor-mode capture, RSN parsing | Wireshark, tshark, airodump-ng, Kismet |
| SAE interaction | Crafted SAE commit/confirm exchanges, group and downgrade probes | Custom supplicant builds, dedicated SAE test harnesses, Scapy-based lab scripts |
| Transition capture | Ordinary WPA2 handshake capture on PSK leg | hcxdumptool, airodump-ng |
| Conversion / cracking (PSK leg only) | pcapng to 22000 format, GPU cracking | hcxpcapngtool, hashcat |
| Rogue AP (lab only) | Controlled AP with configurable AKM/RSN | hostapd on a lab adapter |
| Client behaviour | Configurable supplicant profiles per network | wpa_supplicant with per-network blocks |
| Timing measurement | Timestamped commit/response logging, statistical analysis | tshark timestamps, scripting in Python with a stats library |

### Concepts that matter
- Wireshark dissectors label SAE authentication frames and the
  subsequent EAPOL handshake distinctly. Learn to separate a
  failed SAE (a finding about configuration) from a failed
  capture (a finding about your position or adapter).
- hostapd and wpa_supplicant configuration exposes the exact
  levers under test: AKM selection, group lists, H2E forcing,
  PMF mode, and transition behaviour. In the lab, the config
  file is part of the evidence for every behaviour claimed.
- hashcat and the hcx conversion chain apply ONLY to material
  from the WPA2 leg (handshake or PMKID). There is no hashcat
  mode that cracks a pure SAE exchange offline; any workflow
  claiming one has confused the legs or invented a capability.
- SAE test harnesses that implement commit flooding, group
  manipulation, or invalid-element probes are lab instruments.
  Their use is bounded by the DoS and lab-only clauses recorded
  in the authorization, and their parameters are logged.
- Timing work needs monotonic timestamps and a written analysis
  script retained as evidence. Notebook-only analysis that
  cannot be re-run does not support a side-channel finding.

### Capture and lab hygiene
- Lock the channel; SAE exchanges are short and hopping loses them.
- Capture beacons and probes, not only auth frames: the RSN and
  H2E signalling in management frames is half the evidence.
- One experiment, one capture file, one config snapshot, hashed
  and logged together.
- The lab rogue SSID is broadcast only inside the authorized
  space and window, at the minimum power that reaches the test
  clients, and is shut down and verified off at window end.

## Deep dive: SAE (Dragonfly) mechanics

The workflow phases above treat SAE as an observable exchange.
This section opens the exchange up: what each frame carries,
where the password enters the mathematics, and exactly which
step each known attack class touches. The protocol definition
is RFC 7664 (Dragonfly itself); IEEE 802.11 profiles it into
SAE, and hostapd / wpa_supplicant behaviour is what a tester
actually observes in a capture.

### The exchange, frame by frame

SAE runs as two pairs of 802.11 authentication frames
(algorithm number 3) before association:

1. Commit (peer A to peer B): a finite cyclic group
   identifier, a commit-scalar, and a commit-element. Scalar
   and element are generated fresh for every attempt and form
   that peer's public contribution to the key exchange.
2. Commit (peer B to peer A): the second peer's own group,
   scalar, and element. The commits are symmetric; neither
   side is "the server" in the WPA2 sense, which is why SAE
   works identically for AP-to-client and mesh peer-to-peer.
3. Confirm (one in each direction): a send-confirm counter
   and a confirm value — an HMAC, keyed with a key derived
   from the shared secret, computed over both scalars and
   both elements. Matching confirm values prove both sides
   derived the same key, and therefore hold the same
   password, without either side revealing a password
   verifier the other could replay or crack later.
4. Association and the ordinary 4-way handshake follow,
   using the PMK that SAE produced exactly as WPA2 uses a
   PSK-derived PMK: PTK derivation, MICs, and GTK delivery
   are unchanged. A capture therefore shows SAE auth frames,
   then association, then EAPOL — three distinct stages that
   must not be conflated when reporting. A failed SAE is not
   a failed capture, and a completed 4-way handshake after
   SAE says nothing new about password strength.

While an exchange is open, a retransmitted commit reuses the
same scalar and element; a genuinely new attempt generates
fresh ones. Repeated identical commits in a capture are
retransmissions or anti-replay probes, not new guesses.

### Deriving the password element: hunting-and-pecking

Both peers must map the shared password to a group element —
the password element (PWE) — before the commit exchange can
start. The PWE is bound to the specific pair of MAC
addresses: the derivation seed combines both peers' MACs (in
a canonical order), the password, and, where configured, a
password identifier. The same password therefore yields a
different PWE for every AP/client pair, which is why
side-channel samples collected against one BSSID do not
transfer to another, and why an attacker measuring a leak
spoofs many source MACs to obtain independent samples.

The original derivation, hunting-and-pecking, works as a
search:

1. Hash the seed (MACs, password, and a counter starting
   at 1) and expand the output to the size of a candidate
   x-coordinate for the negotiated group.
2. Test whether that x-coordinate corresponds to a valid
   group element: for an elliptic-curve group, whether the
   curve equation yields a y (a quadratic-residue test);
   for a MODP group, whether the candidate lies in the
   correct subgroup.
3. If the test fails, increment the counter and repeat.
   For curve groups each candidate succeeds with
   probability near one half, so the loop usually runs a
   handful of iterations — but the count is a deterministic
   function of the password and the two MAC addresses.

That last property is the Dragonblood wound: iteration count
is observable through response timing (and, on shared
hardware, through cache behaviour), and it is a function an
attacker can compute locally for any password candidate.
The leak converts SAE back into an offline oracle — not by
breaking the key exchange, but by giving the attacker a
password-dependent value to match against candidate
simulations. Section "Dragonblood at mechanism level" below
develops this.

### Deriving the password element: hash-to-element (H2E)

Hash-to-element replaces the search with a direct,
constant-shape derivation built on the CFRG hash-to-curve
suites (now RFC 9380). The password and both MAC addresses
are fed through an expand-and-map construction
(expand_message_xmd with SHA-256 for the P-256 class of
groups, followed by the SSWU map and the group's isogeny
map) that always performs the same sequence of field
operations and always produces a valid curve point. There
is no counter, no rejection loop, and no password-dependent
iteration count to leak.

H2E is negotiated, not assumed:

- Support is signalled in the RSN Extension element (RSNXE)
  in beacons, probe responses, and association frames.
- An AP configured H2E-only sets the corresponding RSNXE
  capability and rejects hunting-and-pecking commits; the
  tester verifies this by offering a legacy commit from a
  lab client and capturing the refusal.
- A client or AP that silently accepts hunting-and-pecking
  on an H2E-capable network re-opens the timing surface on
  unpatched stacks, so the capture — not the datasheet —
  decides which method was used for each BSSID.

H2E applies to the elliptic-curve groups. The MODP groups
never received an equivalent direct mapping in the SAE
profile and retain the loop derivation, one more reason
current deployments should not offer them at all.

### Commit exchange, shared secret, and anti-clogging

In the commit phase each peer generates two ephemeral
values, a random and a mask, and combines them into its
commit-scalar (their sum modulo the group order). The
commit-element is the PWE blinded by those ephemeral values.
On receipt, each side combines its own ephemeral secret with
the peer's scalar and element; the blinding cancels and both
sides arrive at the same shared secret, a group element that
depends on both peers' randomness and on the PWE. Three
consequences define the security model:

- A passive observer sees scalars and blinded elements but
  cannot recover the shared secret without solving the
  discrete logarithm problem in the negotiated group.
- The observer also cannot test a password guess against
  the capture: verifying a guess would require unblinding
  an element, which needs an ephemeral secret the observer
  does not have. This is the PAKE property WPA2 lacked.
- Because both sides contribute fresh randomness, the
  resulting PMK is session-unique: forward secrecy holds
  even if the password is learned later, provided the
  ephemeral values were generated and erased properly.

The commit phase is also the expensive phase: PWE derivation
plus scalar multiplication per attempt, before any
authentication succeeds. SAE's defence is the anti-clogging
token. When an AP has more open SAE exchanges than its
threshold (hostapd's `sae_anti_clogging_threshold`, default
5), it answers a new commit with a commit frame carrying
status code 76 (anti-clogging token required) and an opaque
token the requester must echo in a fresh commit. The token
is constructed so the AP can verify it statelessly, forcing
the requester to prove return routability of its MAC
address and to spend a round trip before the AP spends
serious CPU. In captures, token frames under load are the
defence working; their complete absence during a bounded,
authorized load check is a finding about the AP's posture.

### Confirm exchange and key derivation

From the shared secret K, SAE derives a keyseed by hashing,
then expands a 512-bit block with the fixed label
"SAE KCK and PMK" over the sum of the two commit scalars
(modulo the group order). The first 256 bits are the KCK
(key confirmation key); the last 256 bits are the PMK that
the 4-way handshake consumes. The confirm value each side
sends is an HMAC under the KCK over the send-confirm
counter, both scalars, and both elements, so the confirm
simultaneously proves key agreement and binds the PMK to
this exact pair of commits. The send-confirm counter starts
at 1 and increments on retransmission, giving the exchange
its replay protection. Note what the confirm does NOT cover:
any earlier, rejected commit attempts. That gap is what the
group downgrade attack below walks through.

### Groups in play

| Group | Meaning | Tester posture |
|---|---|---|
| 19 | NIST P-256 | Mandatory baseline; the group a healthy deployment negotiates |
| 20 | NIST P-384 | Strong; common on enterprise-grade APs |
| 21 | NIST P-521 | Strong; slower, rarely needed |
| 22, 23, 24 | MODP 2048 / 3072 / 4096 | Off by default in hostapd; the Dragonblood timing-attack surface; finding them offered is a report item |
| 25, 26 | MODP 6144 / 8192 | Rarely implemented; same legacy derivation concerns |
| 28, 29, 30 | Brainpool P-256 / P-384 / P-512 | Site of CVE-2019-13377; removed from current WPA3 certification expectations; should not be offered |

A survey that finds only groups 19-21 offered, with 19
actually negotiated, matches the intended modern profile.
Any MODP or Brainpool group in the AP's accepted set must be
justified by a named legacy client or recorded as exposure.

## Deep dive: Dragonblood at mechanism level

Dragonblood (Vanhoef and Ronen, disclosed April 2019,
published at IEEE S&P 2020) is a family of flaws in early
SAE and EAP-pwd implementations, not a break of Dragonfly
itself. Each class below is stated at mechanism level: what
leaks or fails, what the attacker does with it, and what
closes it. The released research tooling lives in the
authors' dragonblood repository: dragontime (side-channel
measurement), dragondrain (commit-flood denial of service),
and dragonslayer (attacks against EAP-pwd implementations).
They are research instruments for lab reproduction, not a
packaged exploit suite.

### Timing side channel in hunting-and-pecking

Mechanism: the hunting-and-pecking loop count is a
deterministic function of password and MAC pair (see the
mechanics section). An AP (or client) that runs the loop
before answering a commit therefore answers measurably
slower for passwords whose derivation needs more iterations.
The w1.fi advisory splits the exposure precisely: the
timing variant applied to the MODP groups 22, 23, and 24,
which hostapd only offers when they are explicitly listed
in `sae_groups`.

Attack shape: the attacker sends commits to the AP with
spoofed source MACs, timing each response. Every
(password candidate, MAC pair) pair has a predictable
iteration count, so observed timings partition a dictionary:
candidates whose simulated count cannot match the observed
timing are discarded. Repeating with fresh spoofed MACs
yields independent partitions; intersecting them shrinks
the candidate set until a handful of online guesses — or
none, if the partition converges to one candidate — finish
the job. This is an offline attack rebuilt from a timing
oracle, and it is why "SAE cannot be cracked offline" is
only true of correct implementations.

Closure: constant-time PWE derivation work in hostapd /
wpa_supplicant 2.8, completed by the follow-up fixes for
CVE-2022-23303 and CVE-2022-23304 in 2.10, and structurally
by H2E, which removes the loop entirely.

### Cache side channel in hunting-and-pecking

Mechanism: on elliptic-curve groups (including mandatory
group 19), the loop's branch and memory-access pattern
depends on how many candidates were rejected before a valid
point was found. An attacker running code on the same
device — a malicious app, or in the researchers' strongest
variant JavaScript in a browser on the victim device — can
observe cache behaviour (Flush+Reload-style measurement)
and recover the same iteration information the timing
channel leaks remotely (CVE-2019-9494 for SAE,
CVE-2019-9495 for the EAP-pwd analogue).

Attack shape: co-located measurement during a victim's SAE
exchange, then the same dictionary partitioning as the
timing variant. The precondition — hostile code executing
on the client device — is demanding, which is why this
class is reported as an implementation-hygiene finding with
its preconditions stated, never as a drive-by attack.

Closure: the constant-time rework in hostapd /
wpa_supplicant 2.8 (advisory 2019-1) and H2E. Verify by
version plus H2E observation; there is no ethical way to
run cache measurement against production user devices.

### Group negotiation downgrade

Mechanism: group negotiation happens inside the commit
exchange, before any key exists to authenticate it. If a
commit names a group the responder does not support, the
responder rejects it (status code 77, finite cyclic group
not supported) and the initiator retries with another
group. The confirm phase binds only the final, successful
commits — the rejected attempts leave no trace in the key
derivation.

Attack shape: an attacker impersonating the AP (same MAC,
radio range) rejects the victim client's strong-group
commit with a forged status-77 frame. The client retries
with a weaker group the attacker suggests by elimination —
classically a MODP group, where the timing channel then
applies, or a Brainpool group on affected stacks. The
client has no way to distinguish the forged rejection from
a genuine one.

Closure: clients and APs that offer only strong groups have
nothing to be downgraded to; patched stacks additionally
restrict retry behaviour. A 2024 follow-up (w1.fi advisory
2024-2, fixed in 2.11) showed an H2E group downgrade variant
against multi-group H2E deployments, which is why the group
list itself — not just the headline WPA3 label — stays in
scope for every survey.

### Brainpool curve issues (CVE-2019-13377)

The Brainpool groups (28-30) did not reuse the NIST-curve
hunting-and-pecking procedure unchanged: the SAE profile
for Brainpool curves specified a different candidate search
whose execution again varied with the password, and early
implementations ran it without the constant-time care the
mainline curves received. The result was the same class of
timing leak through a second door, assigned
CVE-2019-13377 and fixed in hostapd / wpa_supplicant 2.9.
Brainpool support also complicated validation of peer
elements on some stacks. Current WPA3 certification no
longer expects Brainpool groups for SAE; a deployment still
offering groups 28-30 is carrying legacy surface with no
modern client needing it, and the correct recommendation
is removal, not patching around it.

### Commit flooding and the limits of anti-clogging (dragondrain)

Mechanism: every SAE commit obliges the AP to derive the
PWE and perform scalar multiplication before it can reject
anything. An attacker transmitting forged commits from many
spoofed MAC addresses can therefore spend AP CPU at a rate
the AP cannot match, starving legitimate associations —
a pre-authentication, layer-2 denial of service needing no
credentials at all (the SAE confirm crash, CVE-2019-9496,
gave unpatched APs an even cheaper version: one malformed
confirm could terminate the process).

The researchers' dragondrain work showed the anti-clogging
token defence is partial: tokens prove return routability
of a MAC address, but an attacker on the same medium is
trivially "routable" for every spoofed MAC it owns, can
collect tokens at scale, and still forces the expensive
commit processing on token-bearing retries. Rate handling,
commit cost, and AP CPU class decide real resilience; the
token mechanism alone does not. Testing this is a bounded
resilience check under the DoS clause of the authorization,
in the lab, with the AP's behaviour (association success
rate for a legitimate client during the check) as the
measured output — never a production flood.

### Dragonslayer and the EAP-pwd spillover

SAE's sibling, EAP-pwd, runs the same Dragonfly exchange
inside 802.1X. The dragonslayer tooling demonstrated that
several EAP-pwd implementations accepted invalid curve
points, mishandled reflection of commits, or leaked through
the same PWE side channels (CVE-2019-9495, CVE-2019-9497 to
CVE-2019-9499 family). For this skill the spillover matters
in exactly two places: estates that run EAP-pwd anywhere
inherit the patch question, and a tester who finds EAP-pwd
enabled on the target RADIUS service records it as a
handoff item for the enterprise assessment rather than
folding it into the SAE findings.

### Patch status summary

| When | Vehicle | What it closed |
|---|---|---|
| Apr 2019 | hostapd / wpa_supplicant 2.8 (w1.fi 2019-1) | Cache side channels (CVE-2019-9494, -9495), SAE confirm crash (CVE-2019-9496), EAP-pwd commit validation (CVE-2019-9497 to -9499) |
| 2019 | hostapd / wpa_supplicant 2.9 | Brainpool timing leak (CVE-2019-13377) |
| Jan 2022 | hostapd / wpa_supplicant 2.10 (w1.fi 2022-1) | Incomplete earlier side-channel fixes (CVE-2022-23303, -23304); H2E support added |
| 2020 onward | Wi-Fi Alliance WPA3 specification updates | H2E made a certification requirement; hunting-and-pecking deprecated for new certifications; SAE-PK introduced |
| 2024 | hostapd / wpa_supplicant 2.11 (w1.fi 2024-2) | SAE H2E group downgrade in multi-group deployments |

Vendor firmware routinely lags upstream by years and often
hides the hostapd version entirely. Patch status is
therefore established by combining owner firmware records,
observed H2E/group behaviour in captures, and — only in the
lab — reproduction attempts against the same firmware train.

## Deep dive: transition mode — the practical attack path

Everything above is, by design, hard. Transition mode is
where real WPA3 assessments are won, because it re-opens the
WPA2 attack surface completely while wearing a WPA3 label.
The precondition chain, each link verified separately:

1. The BSSID advertises both AKMs (PSK and SAE) in its RSN
   element — confirmed from the beacon, not the controller.
2. One password protects both legs. This is the default
   outcome of every vendor "WPA2/WPA3 mixed" wizard, which
   asks for a single passphrase; it is disproven only by
   owner evidence of deliberately distinct secrets, tested
   in step 4 below.
3. A WPA2 client — attacker's own test client is enough —
   can complete the PSK leg against the production BSSID
   inside the authorized window.
4. The resulting capture is an ordinary WPA2 artefact:
   a 4-way handshake, or a PMKID the AP discloses for the
   PSK AKM during association probing. Either converts to
   hashcat mode 22000 and cracks at WPA2 cost; the recovered
   password then authenticates via SAE as well, because it
   is the same secret.

A worked capture against the lab replica (BSSID
02:00:00:00:01:00, channel 36) uses the standard chain:

```bash
# Survey: confirm both AKMs on the target BSSID before any capture
sudo iw dev wlan0 scan | grep -A 20 "BSS 02:00:00:00:01:00"

# Lock onto the BSSID and record everything on its channel
sudo airodump-ng -c 36 --bssid 02:00:00:00:01:00 \
    -w transition-leg wlan0mon

# Associate the lab WPA2-only test client, complete the PSK leg,
# then convert whatever WPA2 material the capture contains
hcxpcapngtool -o downgrade.22000 transition-leg-01.cap

# Crack the PSK leg exactly as a WPA2 capture
hashcat -m 22000 -a 0 downgrade.22000 /usr/share/wordlists/rockyou.txt
hashcat -m 22000 downgrade.22000 --show
```

Notes that keep this honest:

- PMF is typically "capable" rather than "required" on a
  transition BSSID (required would break the WPA2-only
  clients the mode exists for), so management-frame
  protection does not rescue the PSK leg.
- No deauthentication is needed when the test client is
  yours: it associates on instruction and the handshake is
  captured passively. Deauthenticating production clients
  to speed up capture is a separate authorization question,
  and PMF-capable clients will ignore the frames anyway.
- If the PSK leg cracks a password that then fails against
  the SAE leg, the deployment genuinely uses distinct
  secrets — a positive finding that closes this path and
  must be reported with the same prominence as a success.
- Cracking the captured PSK-leg handshake itself —
  conversion validation, rule selection, session handling —
  follows the offensive-wpa2-psk skill exactly; this skill's
  finding is the downgrade chain that produced the capture.

## Deep dive: offline cracking reality — hashcat and SAE

This section exists because tooling folklore claims both
too much and too little about WPA3 cracking. The facts:

hashcat mode 22000 (`WPA-PBKDF2-PMKID+EAPOL`) is a WPA2
format. Its two line types are:

| Line | Layout | Source material |
|---|---|---|
| `WPA*01*` | PMKID, AP MAC, station MAC, ESSID (hex) | PMKID from a WPA2 (or transition PSK-leg) association / EAPOL message 1 |
| `WPA*02*` | MIC, key version, AP MAC, station MAC, ESSID (hex), ANonce, EAPOL frame, message-pair field | WPA2 4-way handshake messages |

Both line types verify a password candidate the same way:
derive the PMK with PBKDF2-HMAC-SHA1 (4096 iterations),
then check the PMKID or MIC locally. That local verifiability
is precisely what SAE removes. hcxpcapngtool run over a pure
SAE capture emits no 22000 line for the SAE exchange — not a
tool failure, but the protocol working as designed: the
capture contains no value a candidate password can be
checked against, because the only password-dependent check
(the confirm HMAC) is keyed by a shared secret that itself
requires an ephemeral secret to compute. Even a party who
actively ran an exchange cannot take the transcript home
and test guesses against it; every guess costs a fresh,
live exchange with the peer. Mode 22001 (`WPA-PMK`) exists
for the adjacent case where a raw PMK was recovered by
other means and EAPOL material must be checked against it;
it does not change the SAE position.

What this means for performance expectations, stated
honestly:

- For the transition PSK leg, mode 22000 performance is
  WPA2 performance: PBKDF2-bound, on the order of a few
  million candidates per second on a current high-end GPU.
  Measure the actual rig (`hashcat -b -m 22000`) and report
  the measured rate with the hardware named; do not quote
  internet benchmarks as engagement results.
- For a pure SAE network there is no GPU number to report.
  The attacker's costs are online (one exchange per guess,
  AP anti-clogging and latency as the throttle) or
  side-channel (thousands of timed samples per partition
  step, lab conditions). Any report that lists an H/s figure
  against SAE itself has measured the wrong leg.
- Online guessing tooling exists — scripted wpa_supplicant
  attempts, and dedicated tools such as wacker that drive
  SAE attempts through a supplicant under the attacker's
  control. Their throughput is bounded by the AP, typically
  to single-digit attempts per second before anti-clogging
  engages, which is why they are dictionary-confirmation
  tools for a handful of likely candidates in the lab, not
  brute-force engines.

## Lab configuration: hostapd reference builds

Every behaviour claimed in a report should be reproducible
against a lab AP whose configuration is filed as evidence.
The builds below are complete, working hostapd
configurations (hostapd 2.10 or later for the H2E controls)
on a lab adapter `wlan1`. Passwords shown are the lab's own
test secrets, chosen per build so captures stay unambiguous.

### WPA3-only, H2E-only — the target posture

```ini
interface=wlan1
driver=nl80211
country_code=ID
ssid=LAB-WPA3-H2E
hw_mode=a
channel=36
ieee80211n=1
ieee80211ac=1
wmm_enabled=1
auth_algs=1
ctrl_interface=/var/run/hostapd
wpa=2
wpa_key_mgmt=SAE
rsn_pairwise=CCMP
ieee80211w=2
sae_password=G7!lab-sae-h2e-2026
sae_groups=19 20
sae_pwe=1
sae_require_mfp=1
sae_anti_clogging_threshold=5
```

`sae_pwe` selects the PWE method: 0 = hunting-and-pecking
only, 1 = H2E only, 2 = both accepted. At `sae_pwe=1` the
AP also advertises H2E-only in its RSNXE and rejects legacy
commits, which is the exact behaviour Phase 5 verifies on
the target fleet. `ieee80211w=2` makes PMF mandatory;
`sae_require_mfp=1` ties that requirement to the SAE AKM
itself so a template change elsewhere cannot quietly relax
it for SAE clients.

### Transition mode, shared password — the pattern under test

```ini
interface=wlan1
driver=nl80211
country_code=ID
ssid=LAB-MIXED
hw_mode=a
channel=36
ieee80211n=1
ieee80211ac=1
wmm_enabled=1
auth_algs=1
ctrl_interface=/var/run/hostapd
wpa=2
wpa_key_mgmt=WPA-PSK SAE
wpa_passphrase=Lab-Horse-legacy-psk-2026
sae_password=Lab-Horse-legacy-psk-2026
wpa_pairwise=CCMP
rsn_pairwise=CCMP
ieee80211w=1
sae_pwe=2
sae_groups=19 20
```

One secret in both fields is deliberate: this build exists
to demonstrate the downgrade chain end to end. `ieee80211w=1`
(PMF capable, not required) is what real transition
deployments ship, because requiring PMF would exclude the
WPA2-only clients the mode serves. A distinct-secrets
variant is built by changing only `sae_password`, and the
pair of builds together proves or refutes the shared-secret
link on any target that claims the safer variant.

### Legacy PWE with MODP and Brainpool — Dragonblood reproduction

```ini
interface=wlan1
driver=nl80211
country_code=ID
ssid=LAB-WPA3-LEGACY
hw_mode=a
channel=36
ieee80211n=1
ieee80211ac=1
wmm_enabled=1
auth_algs=1
ctrl_interface=/var/run/hostapd
wpa=2
wpa_key_mgmt=SAE
rsn_pairwise=CCMP
ieee80211w=2
sae_password=Lab-Horse-legacy-pwe-2026
sae_groups=19 22 28
sae_pwe=0
```

Groups 22 (MODP 2048) and 28 (Brainpool P-256) plus
`sae_pwe=0` recreate the conditions the Dragonblood
measurement phases need. This build runs only in the lab,
only against lab clients, and pairing it with an unpatched
hostapd build (2.7-era, in a VM or spare AP) is how the
timing partition is demonstrated rather than asserted.

### OWE — the open-network build (see the OWE section below)

```ini
interface=wlan1
driver=nl80211
country_code=ID
ssid=LAB-OPEN-OWE
hw_mode=a
channel=36
ieee80211n=1
ieee80211ac=1
wmm_enabled=1
auth_algs=1
ctrl_interface=/var/run/hostapd
wpa=2
wpa_key_mgmt=OWE
rsn_pairwise=CCMP
ieee80211w=2
owe_groups=19 20
owe_ptk_workaround=1
```

### Verifying a build before trusting it

```bash
# AP side: what the running hostapd believes it configured
sudo hostapd_cli -i wlan1 get_config
sudo hostapd_cli -i wlan1 all_sta

# Air side: what the BSSID actually advertises (the report's truth)
sudo iw dev wlan0 scan | grep -A 20 "BSS 02:00:00:00:01:00"
```

If `get_config` and the scan disagree, the scan wins in the
report and the disagreement itself is recorded — controller
templates and per-BSS overrides produce exactly this class
of surprise on production estates.

## Lab configuration: wpa_supplicant test clients

Client behaviour is half of every finding, so the lab keeps
one supplicant profile per client class under test. Global
settings live in `wpa_supplicant.conf`; `sae_pwe` there sets
the client's own PWE policy (same 0/1/2 semantics as
hostapd) for builds that support it:

```ini
ctrl_interface=/var/run/wpa_supplicant
update_config=1
country=ID
sae_pwe=1
```

Modern client, WPA3-only network:

```ini
network={
    ssid="LAB-WPA3-H2E"
    key_mgmt=SAE
    sae_password="G7!lab-sae-h2e-2026"
    ieee80211w=2
    pairwise=CCMP
    group=CCMP
    sae_groups=19 20
    scan_freq=5180
}
```

Dual-capable client against the transition network — the
profile whose steering behaviour Phase 4 records:

```ini
network={
    ssid="LAB-MIXED"
    key_mgmt=WPA-PSK SAE
    psk="Lab-Horse-legacy-psk-2026"
    sae_password="Lab-Horse-legacy-psk-2026"
    ieee80211w=1
    pairwise=CCMP
    group=CCMP
}
```

OWE client for the open-network build:

```ini
network={
    ssid="LAB-OPEN-OWE"
    key_mgmt=OWE
    ieee80211w=2
    pairwise=CCMP
    group=CCMP
}
```

Legacy client for Dragonblood reproduction is the first
block with `sae_pwe=0` set globally and `sae_groups=19 22 28`
in the network block; pairing it against the legacy AP build
above, on the unpatched stack, produces the measurable
timing signal, and flipping only the AP to `sae_pwe=1`
(with an H2E-capable supplicant) is the positive control
that closes it.

Driving and reading the client during tests:

```bash
sudo wpa_cli -i wlan0 status        # negotiated AKM, PMF state, freq
sudo wpa_cli -i wlan0 scan_results  # what the client believes is on air

# Dissect a captured exchange: SAE auth frames, then the EAPOL stage
tshark -r lab-sae.pcapng -Y "wlan.auth.algorithm == 3"
tshark -r lab-sae.pcapng -Y "eapol" -T fields \
    -e frame.number -e wlan.sa -e wlan.da
```

`wpa_cli status` reporting `key_mgmt=WPA2-PSK` against the
transition SSID, from a client whose profile lists SAE
first, is steering evidence in one line — quote it verbatim
in the finding rather than paraphrasing.

## H2E-only networks and SAE-PK (survey)

Two later WPA3 refinements appear in the field often enough
that a tester must recognize them, even though attacking
them is rarely the engagement's centre.

H2E-only networks are WPA3 deployments that have finished
the PWE migration: RSNXE advertises H2E-only, hunting-and-
pecking commits are refused, and the Dragonblood timing and
cache classes are structurally absent rather than patched
around. The assessment reduces to verification — capture a
legacy commit attempt being rejected, confirm group 19 or
stronger is negotiated, and confirm no sibling BSSID in the
ESS still accepts the legacy method. Inconsistency between
APs of the same ESS, not the H2E mechanism, is the finding
when one appears.

SAE-PK (SAE public key) addresses the one problem plain SAE
cannot: in a venue whose password is printed on the wall,
anyone can stand up an evil twin with the same SSID and
password. Under SAE-PK the password is not arbitrary text —
it encodes a fingerprint of the AP's ECDSA public key, in a
checksummed encoding designed to be typed and compared by
humans. During the confirm phase the AP signs the handshake
transcript with the matching private key and presents the
public key; the client accepts only if the key's
fingerprint matches the value carried in the password and
the signature verifies over the exchange. A rogue AP that
knows the wall password but not the venue's private key
fails, which converts the shared-password evil twin from
undetectable to detectable. Support exists in hostapd /
wpa_supplicant builds with SAE-PK compiled in; client
support in commodity operating systems remains uneven, so
the survey records where it is deployed and enforced, and
treats "SAE-PK configured but not required" like transition
mode — a bridge posture with a residual twin risk to state.

## OWE (Enhanced Open) assessment

Opportunistic Wireless Encryption (RFC 8110, marketed as
Wi-Fi Enhanced Open) is SAE's neighbour, not its variant:
an open network that runs an unauthenticated Diffie-Hellman
exchange (in an OWE-specific authentication frame) so each
client gets individually encrypted traffic despite there
being no password at all. PMF is mandatory. The assessment
questions are narrower than SAE's:

- Is OWE actually negotiated, or did the client fall back
  to cleartext open? OWE transition mode advertises a
  hidden OWE BSSID from the open BSS via the OWE Transition
  Mode element; clients that ignore it join in cleartext,
  silently. Survey both BSSIDs and record which one real
  clients land on.
- What does the owner believe OWE buys? It defeats passive
  eavesdropping and nothing else: with no authentication,
  an evil twin is indistinguishable and active interception
  is fully possible. Reports must not let "encrypted" be
  read as "authenticated".
- Are the OWE groups sane (19/20, as in the lab build) and
  is `owe_ptk_workaround` behaviour understood — it exists
  for buggy early clients and slightly changes PTK
  derivation; its presence is noted, not faulted.
- Captive-portal interaction: OWE encrypts the link, the
  portal still harvests whatever it harvests. State both
  layers separately.

## 6 GHz and WPA3-only realities

The 6 GHz band (Wi-Fi 6E/7) removes the migration excuses
by rule: WPA3-only operation — no WPA2, no transition mode,
PMF required, and H2E mandatory with hunting-and-pecking
prohibited. An SAE finding on 6 GHz is therefore almost
never "transition downgrade"; the tester's focus shifts:

- Discovery is different. Clients find 6 GHz BSSs largely
  out of band: a 2.4/5 GHz AP advertises its co-located
  6 GHz BSS in a Reduced Neighbor Report (RNR) element, and
  in-band scanning concentrates on the Preferred Scanning
  Channels (the primary 20 MHz channel of each 80 MHz block)
  plus FILS discovery frames where deployed. A survey that
  only scans will under-report the band; record the RNR
  contents of the co-located 5 GHz BSSIDs as survey evidence
  and reconcile them with what is actually on air.
- Co-location consistency: the same SSID may be transition
  on 2.4 GHz, WPA3-only on 5 GHz, and WPA3-only/H2E on
  6 GHz. Band steering then has security semantics — a
  client pushed to 2.4 GHz inherits the weakest posture.
  Report posture per band and test which band representative
  clients actually choose.
- Client support gaps are the real-world risk: fleets with
  partial 6 GHz support roam unpredictably between bands
  and postures. The finding is the fleet matrix, not a
  protocol flaw.
- Regulatory domain decides which 6 GHz channels and power
  rules apply at the site; confirm the domain before
  transmitting, as authorization already requires.

## WPA3-Enterprise 192-bit mode (survey)

WPA3-Enterprise has an optional 192-bit mode aligned to the
CNSA suite: AKM 00-0F-AC:12, GCMP-256 for pairwise and group
traffic, BIP-GMAC-256 for management-frame protection, PMF
required, and EAP-TLS restricted to P-384 ECDHE/ECDSA (or
RSA of at least 3072 bits) with SHA-384. In hostapd terms
this is `wpa_key_mgmt=WPA-EAP-SUITE-B-192` with
`rsn_pairwise=GCMP-256` and `group_mgmt_cipher=BIP-GMAC-256`;
in wpa_supplicant the same AKM name appears as the network
block's `key_mgmt`. The survey-level duties in this skill
are only to recognize the mode from the RSN element, record
whether 192-bit is actually negotiated or merely selectable
alongside weaker enterprise AKMs (a downgrade question of
the same shape as transition mode), and hand off. Full
enterprise assessment — EAP negotiation, certificate
validation, rogue RADIUS — is covered by the
offensive-wpa-enterprise skill.

## Detection and defence verification

Defence claims are tested, not transcribed. Each control
below pairs the claim with the observation that proves it.

- PMF actually enforced: from the lab station, transmit
  forged deauthentication frames at an associated SAE
  client and confirm the session survives and the frames
  are ignored (an SA Query exchange may appear instead).

  ```bash
  sudo aireplay-ng --deauth 5 -a 02:00:00:00:01:00 \
      -c 02:00:00:00:02:00 wlan0mon
  ```

  A client that disconnects on the forged frames, on a
  BSSID whose RSN element claims PMF required, contradicts
  the capture and becomes a finding with both artefacts
  attached.
- H2E enforcement: run the legacy client profile
  (`sae_pwe=0`) against the production BSSID inside the
  window. Association must fail. If it succeeds, the
  network is not H2E-only regardless of what the design
  document says, and the Dragonblood patch question
  re-opens for that BSSID.
- Downgrade twin detection: the defensive mirror of the
  transition attack is a WIDS/WIPS rule that alarms on the
  SSID being advertised by an unknown BSSID, or by a known
  BSSID suddenly offering a PSK-only RSN element. Verify
  the rule exists and fires by standing up the lab twin
  during the window and collecting the alert as evidence;
  an unmonitored transition network is one rogue AP away
  from silent harvesting at any time, not only during the
  engagement.
- Commit-flood resilience evidence: the bounded lab check
  from Phase 5/6 records legitimate-client association
  success during the load, the point at which anti-clogging
  tokens appear in captures, and AP CPU behaviour the owner
  can observe. "Tokens enabled" without the load behaviour
  is an unverified claim.
- Transition-mode risk acceptance, if the owner keeps it:
  acceptance is defensible only when all of the following
  are documented — the WPA2-only client population is
  inventoried and shrinking; the SAE password is proven
  distinct from every current and historical WPA2 password
  for the SSID (or the shared-secret exposure is explicitly
  accepted in writing); PMF is required on the SAE leg;
  twin detection above is live; and the acceptance carries
  an expiry date tied to a migration milestone. Missing any
  item, the report recommends against acceptance rather than
  merely noting the gap.
- SAE password policy that matches the model: generated,
  not invented — at least 20 random characters or a
  five-plus-word generated passphrase; unique per SSID and
  per site; never equal to any password the SSID has used
  under WPA2; distributed by managed onboarding or DPP
  (Wi-Fi Easy Connect) QR provisioning rather than shared
  documents; rotated on staff churn in bulk-access roles
  and immediately on any suspected disclosure, with the
  rotation treated as a fleet event, not a config tweak.



## Evidence & reporting
Use the chain Evidence -> Finding -> Path for every claim.
WPA3 reports fail most often by asserting protocol properties
("WPA3 is secure") instead of demonstrating deployed behaviour.

### Evidence items

| ID pattern | Item | Contents |
|---|---|---|
| EV-SUR-nn | Survey record | Per-BSSID RSN, AKMs, ciphers, PMF, H2E, band, channel |
| EV-SAE-nn | SAE capture | Commit/confirm frames, group, H2E signal, outcome |
| EV-DWN-nn | Downgrade record | PSK-leg capture, conversion summary, crack log if run |
| EV-TIM-nn | Timing dataset | Raw timestamps, analysis script, sample counts, statistics |
| EV-CFG-nn | Configuration evidence | Owner-supplied firmware/config or lab replica configs |
| EV-AUTH-nn | Authorization record | Scope extract for each active class actually used |

### Finding structure
Each finding states:

- Title: the deployed weakness in one line, for example
  "Transition mode with shared password nullifies SAE" or
  "Fleet APs negotiate legacy PWE without H2E".
- Evidence: EV IDs, frame references, versions, and measured
  values. For a downgrade, the crack budget and result for the
  PSK leg are stated as in a WPA2 report, with the password
  itself redacted and vaulted.
- Path: the attacker's sequence: proximity, leg or flaw chosen,
  samples or candidates required, and the access obtained.
  Distinguish a demonstrated path from a version-inferred path.
- Impact: what the recovered password or accepted downgrade
  actually reaches, given segmentation as tested or as stated
  by the owner (label which).
- Remediation: ordered, migration-aware steps with the client
  support threshold that makes each step safe to take.

### Honest negatives and limits
- "No downgrade demonstrated" must state whether passwords are
  proven distinct, clients refused PSK, or the window simply
  produced no WPA2 client. These are different conclusions.
- A timing result reports effect size, samples, and accuracy.
  "No leak observed" is bounded by sample count and noise floor;
  it is not proof the implementation is constant-time.
- Version-based Dragonblood exposure without a lab demonstration
  is reported as "exposed by version, not demonstrated", with
  patch verification as the recommendation.
- If rogue-AP or commit-load testing was not authorized, the
  report says so plainly and does not speculate on outcomes.

## Defence notes
- Finish the migration: transition mode is a bridge with a
  demolition date. Inventory clients, replace or isolate the
  WPA2-only tail on its own SSID, and move the main network
  to WPA3-only.
- Until migration completes, use a different, independently
  generated password for the SAE network than any WPA2 network
  has ever used. Reusing the old PSK imports its entire history
  of captures and disclosures.
- Require PMF. It is mandatory for WPA3, but verify it is
  actually enforced per BSSID after controller template changes.
- Prefer and, where the fleet allows, require H2E. Track client
  supplicant currency as a security property, not IT trivia.
- Patch APs, controllers, and clients on the Dragonblood-era
  disclosures and their successors; record firmware trains in
  asset inventory so exposure questions are answerable in hours.
- Restrict SAE groups to strong, current groups the fleet
  supports; do not offer legacy groups for compatibility that
  no inventoried client needs.
- Generate the SAE password like a WPA2 one should have been:
  generated, long, unique per site and purpose, distributed
  through managed onboarding (for example QR-based provisioning)
  rather than whiteboards and shared documents.
- Segment as if the shared secret will leak, because with any
  shared-secret model it eventually does. Wireless access must
  not silently equal internal trust.
- For estates needing per-user accountability or instant
  revocation, plan WPA3-Enterprise with a modern EAP method.
  SAE improves the shared-secret model; it does not become an
  identity system.

## Common mistakes
- Declaring a network "WPA3" from the SSID or controller label
  without reading the RSN element per BSSID and per band.
- Testing only the SAE leg of a transition network and missing
  that the PSK leg hands an attacker the same password offline.
- Trying to crack a pure SAE capture with WPA2 tooling and
  reporting the inevitable failure as proof of password strength.
- Claiming Dragonblood from a version string alone, with no H2E
  observation, no patch check, and no lab demonstration, or the
  reverse: dismissing it because "WPA3 is patched by definition".
- Running commit-flood or negotiation abuse against production
  APs or clients without a bounded, written DoS allowance.
- Broadcasting a cloned production SSID outside a controlled lab
  space where unconsenting clients can join.
- Side-channel claims from a handful of traces, no control
  candidate, no statistics, and no cost statement.
- Forgetting client diversity: one modern laptop succeeding via
  SAE/H2E says nothing about the phones, printers, and IoT that
  share the SSID.
- Recommending "switch to WPA3-only today" with no client
  inventory, stranding the legacy tail the owner still needs.
- Reporting a recovered transition-leg password in plaintext in
  the report body, tickets, or chat instead of the vault.

## Worked walkthrough

Scenario: a tester-owned lab access point and client in
an RF-quiet room. The AP runs WPA3-Personal transition
mode (SAE + WPA2-PSK, shared lab passphrase); the question
is whether the deployment can be steered onto the WPA2 leg
and what the capture proves. Every device and passphrase
here belongs to the tester.

**Step 1 — survey what the AP actually advertises.** The
air-side truth, not the config file:

```bash
sudo iw dev wlan0 set type managed
sudo ip link set wlan0 up
sudo iw dev wlan0 scan | grep -A 12 "LAB-WPA3"
```

Record the RSN information: both AKMs present (SAE and
PSK) confirms transition mode; PMF capability bits are
noted for the report.

**Step 2 — capture on the AP's channel** with a monitor
interface, locked to the lab BSSID:

```bash
sudo iw dev wlan1 set type monitor
sudo ip link set wlan1 up
sudo iw dev wlan1 set channel 36
sudo tcpdump -i wlan1 -w lab-wpa3.pcapng \
  "wlan addr3 02:00:00:00:00:01"
```

(`02:00:00:00:00:01` stands in for the lab AP's BSSID;
substitute the real lab address and record it.)

**Step 3 — associate the WPA2-only test client.** A client
profile restricted to WPA2-PSK joins the transition-mode
AP, exercising the downgrade leg with the tester's own
passphrase:

```text
# wpa_supplicant lab profile (WPA2 leg only)
network={
    ssid="LAB-WPA3"
    key_mgmt=WPA-PSK
    psk="lab-passphrase-marker"
}
```

```bash
sudo wpa_supplicant -i wlan2 -c lab-wpa2.conf
```

**Step 4 — dissect the capture.** SAE authentication
frames (802.11 authentication, subtype 11) versus the
WPA2 four-way handshake tell the two legs apart:

```bash
tshark -r lab-wpa3.pcapng -Y "wlan.fc.type_subtype == 0x0b" \
  -T fields -e frame.number -e wlan.sa -e wlan.da
tshark -r lab-wpa3.pcapng -Y "eapol" \
  -T fields -e frame.number -e wlan.sa -e wlan.da
```

Expected: the WPA2-only client produces EAPOL frames and
no SAE commit/confirm exchange — the downgrade leg exists
and was used, by design of the configuration.

**Step 5 — offline-cracking reality check, own capture
only.** The WPA2 leg's material converts to hashcat mode
22000 format; the lab passphrase is recovered from a
one-word lab wordlist to prove the path, at lab scale:

```bash
hcxpcapngtool -o lab.22000 lab-wpa3.pcapng
grep -c '^WPA\*' lab.22000
echo "lab-passphrase-marker" > lab-wordlist.txt
hashcat -m 22000 lab.22000 lab-wordlist.txt
```

No SAE material converts this way — that asymmetry is the
finding's core: transition mode reintroduces the offline
dictionary attack SAE was designed to remove.

**Step 6 — fix and retest.** AP reconfigured WPA3-only,
H2E required (the target posture from the lab builds
above); the WPA2-only client must now fail to associate,
and a fresh capture shows SAE commit/confirm with no
EAPOL-only leg. Report states AKMs observed before/after,
capture hashes, and the retest result.

## Self-check
Before closing the engagement, confirm each item in writing:

- [ ] Authorization recorded SSID, BSSIDs, modes, lab/rogue and
      DoS boundaries, and time window before any active frame.
- [ ] Every BSSID was classified by observed RSN/AKM/PMF/H2E,
      not by label, and inconsistencies across the ESS are noted.
- [ ] SAE behaviour was demonstrated per AP/client class with
      captures that show group and PWE method.
- [ ] Transition analysis states whether passwords are shared
      or proven distinct, with evidence for the claim made.
- [ ] Any PSK-leg cracking followed WPA2 evidence standards:
      validated conversion, budget, rate, and redacted handling.
- [ ] Dragonblood findings separate version inference from lab
      demonstration and name the mitigation verified (H2E/patch).
- [ ] Side-channel claims, if any, carry sample counts, controls,
      statistics, and a samples-per-decision cost statement.
- [ ] No production DoS, rogue broadcast, or bulk online guessing
      occurred outside the written bounds, and the log proves it.
- [ ] Findings follow Evidence -> Finding -> Path with EV IDs.
- [ ] Defence notes give an ordered, client-aware exit from
      transition mode, not an instant WPA3-only demand.
- [ ] Recovered secrets are vaulted and redacted; captures and
      timing data are retained or deleted exactly as agreed.
- [ ] Lab APs and rogue configurations are shut down and verified
      off, adapters restored, and the activity log is closed.

---
## Sources & references

- Harkins, D., "Dragonfly Key Exchange", RFC 7664, IETF,
  November 2015 — the PAKE that SAE profiles: commit/confirm
  structure, hunting-and-pecking derivation, group model.
- IEEE 802.11-2020 — SAE as deployed (clause 12.4), the RSN
  Extension element and H2E signalling, PMF (802.11w), and
  the 6 GHz operating rules that mandate WPA3 and H2E.
- Vanhoef, M., and Ronen, E., "Dragonblood: Analyzing the
  Dragonfly Handshake of WPA3 and EAP-pwd", IEEE Symposium
  on Security and Privacy, 2020 (disclosed April 2019) —
  timing and cache side channels, group and transition
  downgrades, anti-clogging limits; tooling (dragontime,
  dragondrain, dragonslayer) in the authors' dragonblood
  repository.
- Wi-Fi Alliance, WPA3 Specification (version 3.x, 2020
  onward) — H2E as a certification requirement, SAE-PK,
  transition-mode definitions, and the 192-bit enterprise
  mode profile.
- Faz-Hernandez, A., Scott, S., Sullivan, N., Wahby, R.,
  and Wood, C., "Hashing to Elliptic Curves", RFC 9380,
  IETF, August 2023 — the hash-to-curve suites (expand_message_xmd,
  SSWU) that H2E is built from.
- Harkins, D., and Kumari, W., "Opportunistic Wireless
  Encryption", RFC 8110, IETF, March 2017 — the OWE
  exchange assessed in the OWE section.
- Harkins, D., and Zorn, G., "Extensible Authentication
  Protocol (EAP) Authentication Using Only a Password",
  RFC 5931, IETF, August 2010 — EAP-pwd, the enterprise
  sibling whose Dragonblood exposure is tracked as spillover.
- Malinen, J., hostapd and wpa_supplicant documentation —
  the sample `hostapd.conf` and `wpa_supplicant.conf`
  references for `sae_password`, `sae_pwe`, `sae_groups`,
  `ieee80211w`, and the OWE options used in the lab builds;
  w1.fi security advisories 2019-1 (SAE/EAP-pwd side
  channels), 2022-1 (CVE-2022-23303, CVE-2022-23304), and
  2024-2 (SAE H2E group downgrade).
- hashcat project, "Cracking WPA/WPA2" (hashcat wiki,
  https://hashcat.net/wiki/doku.php?id=cracking_wpawpa2) —
  the mode 22000 hash format: `WPA*01` PMKID lines and
  `WPA*02` EAPOL lines, and the mode 22001 PMK variant.
- ZerBea, hcxtools and hcxdumptool documentation
  (github.com/ZerBea/hcxtools) — hcxpcapngtool conversion
  behaviour, including which capture material does and does
  not yield 22000-format lines.


Verified primary links for the sources above:

- Harkins, D., "Dragonfly Key Exchange", RFC 7664, IETF,
  2015. https://www.rfc-editor.org/info/rfc7664
- Faz-Hernandez, A., et al., "Hashing to Elliptic Curves",
  RFC 9380, IETF, 2023 — hash-to-curve suites behind H2E.
  https://www.rfc-editor.org/info/rfc9380
- Harkins, D., and Kumari, W., "Opportunistic Wireless
  Encryption", RFC 8110, IETF, 2017.
  https://www.rfc-editor.org/info/rfc8110
- Harkins, D., and Zorn, G., "Extensible Authentication
  Protocol (EAP) Authentication Using Only a Password",
  RFC 5931, IETF, 2010.
  https://www.rfc-editor.org/info/rfc5931
- Vanhoef, M., and Ronen, E., "Dragonblood: Analysing
  WPA3's Dragonfly Handshake" — disclosure site with paper,
  CVE overview, and tooling. https://wpa3.mathyvanhoef.com/
- hostap project security advisories, w1.fi — 2019-1
  (SAE/EAP-pwd side channels), 2022-1, and 2024-2 (SAE H2E
  group downgrade). https://w1.fi/security/
- CERT/CC Vulnerability Note VU#871675, "WPA3 design
  issues and implementation vulnerabilities in hostapd and
  wpa_supplicant" — coordinated-disclosure record.
  https://kb.cert.org/vuls/id/871675/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-wpa3-sae - what still works against WPA3.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_wpa3.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py wpa3 --help
```

Sinopsis: `usage: offensive_wpa3 [-h] [--scan SCAN] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py wpa3 --scan 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py wpa3 --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--scan SCAN` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
