---
name: offensive-wpa3-sae
description: Authorized WPA3-SAE assessment covering transition-mode downgrade, Dragonblood-class flaws and timing side channels for lab and owned networks when validating modern Wi-Fi deployments.
---
# WPA3-SAE Attacks
Authorized evaluation of WPA3-Personal (SAE) networks, their transition modes, and the implementation flaws that can return them to WPA2-era risk.

## Overview
Level: Advanced
WPA3-Personal replaces the WPA2 pre-shared key exchange with
Simultaneous Authentication of Equals (SAE), a password-
authenticated key exchange based on the Dragonfly handshake.
SAE was designed to fix the central WPA2-PSK failure: an
observer who captures a handshake can no longer test password
guesses offline at GPU speed, and each session gains forward
secrecy so a password learned later does not decrypt old traffic.

When SAE is implemented correctly, with a strong password,
Protected Management Frames required, and no weaker fallback,
the practical attack surface shrinks dramatically. Real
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
Record target, scope, and permission BEFORE any active step.
WPA3 testing involves protocol interaction that naive tooling
performs aggressively. Each interaction class is authorized
separately and logged separately.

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
Tools are described by role. SAE tooling is less mature and
more driver-sensitive than WPA2 tooling; validate every active
capability against the lab replica and record versions.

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
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
