---
name: offensive-wpa2-psk
description: Authorized WPA2-PSK assessment covering handshake capture, PMKID extraction and offline cracking for lab and owned networks when validating passphrase strength and client behaviour.
---
# WPA2-PSK Attacks
Systematic, authorized testing of WPA2-Personal networks through handshake and PMKID capture and offline passphrase recovery.

## Overview
Level: Operator
WPA2-Personal, defined in IEEE 802.11i and commonly deployed as
WPA2-PSK with CCMP/AES or legacy TKIP, remains the dominant model
for homes, small offices, guest networks, and isolated lab segments.
Its security collapses to a single shared secret: the pre-shared key.
Every client that knows the passphrase can derive the same Pairwise
Master Key, and any observer who captures the right frames can test
passphrase guesses entirely offline, without further interaction
with the access point.

This skill covers the complete authorized assessment chain:

- Passive discovery and precise target identification.
- Capture of the 4-way handshake in a complete, crackable form.
- Clientless PMKID extraction from the first RSN EAPOL frame.
- Conversion, validation, and triage of capture files.
- Offline cracking with rule-based, mask, and targeted wordlist
  strategies calibrated to realistic human passphrase patterns.
- Interpretation of a recovered passphrase as a finding about
  policy, reuse, and segmentation, not as an end in itself.

Core protocol facts the operator must hold:

- PMK = PBKDF2-HMAC-SHA1(passphrase, SSID, 4096 iterations, 256 bit).
  The SSID is the salt, so identical passphrases on different SSIDs
  produce different PMKs and precomputation does not transfer.
- PTK is derived from PMK plus AP nonce (ANonce), station nonce
  (SNonce), AP MAC, and station MAC. It splits into KCK, KEK, and
  temporal keys used for integrity, key wrapping, and encryption.
- The Message Integrity Code in handshake message 2 (and 3) is the
  offline oracle. A candidate PMK that reproduces the MIC is, with
  overwhelming probability, derived from the correct passphrase.
- PMKID = HMAC-SHA1-128(PMK, "PMK Name" || AP MAC || Station MAC).
  When present in the RSN information element of the first EAPOL
  frame, it provides an oracle that needs no connected client and
  no complete 4-way exchange.
- WPA2-PSK has no forward secrecy. A recovered passphrase plus a
  recorded handshake decrypts that session's traffic, and a
  passphrase learned later decrypts previously recorded sessions
  for which handshakes were captured.

The assessment value is not the crack itself. It is the evidence
that a guessable, reused, default, or publicly known passphrase
gives any nearby attacker persistent, unauthenticated-at-layer-3
access to the broadcast domain, bypassing perimeter controls that
assume the radio boundary is trustworthy.

## When to use
Use this skill when all of the following are true:

- The engagement explicitly includes wireless or the target SSID
  is named in the written scope.
- The network is WPA2-Personal (PSK), including WPA2/WPA3
  transition networks operating in WPA2 mode for a client.
- The objective is to validate passphrase strength, default
  credential use, capture feasibility, or client reconnection
  behaviour under controlled conditions.

Typical triggers:

- A client asks whether their office or guest PSK would survive
  an attacker in the car park, corridor, or neighbouring unit.
- A site still uses a passphrase printed on a router label, shared
- An audit found the same SSID and passphrase reused across sites.
- A segmentation review needs proof that wireless access reaches
  internal resources the owner believed were isolated.

Do not use this skill when:

- The target is WPA2/WPA3-Enterprise with 802.1X/EAP. That is a
  different authentication system with different failure modes.
- The SSID belongs to a third party, a neighbour, a coffee shop,
  or any network not listed in the authorization.
- The objective is denial of service. Deauthentication here is
  a narrowly scoped capture aid, not a disruption goal, and is
  forbidden entirely where the scope does not explicitly allow
  active frames.
- The environment is safety-critical (hospital, industrial
  control, transport) and active testing has not been separately
  risk-assessed and scheduled.

## Authorization & scope
Record target, scope, and permission BEFORE any active step.
Passive listening, active probing, deauthentication, PMKID
solicitation, and association attempts have different legal and
operational footprints. Treat each as separately authorized.

Before touching a radio, record in the engagement log:

| Field | What to record |
|---|---|
| Authorizer | Name, role, organisation, contact, date of signature |
| Target SSIDs | Exact SSID strings, case-sensitive, including hidden intent |
| Target BSSIDs | AP MAC addresses if known; note roaming/multi-AP handling |
| Location | Site address, floor, survey boundary, neighbouring tenants |
| Permitted modes | Passive only / PMKID request / deauth allowed / association |
| Client handling | Whether staff devices may be deauthenticated, and when |
| Time window | Start, end, timezone, blackout periods, escalation contact |
| Channels / bands | 2.4 GHz, 5 GHz, 6 GHz allowances and regulatory domain |
| Data handling | Capture storage, encryption, retention, destruction date |
| Stop conditions | Interference, complaint, safety system, out-of-scope AP |

Authorization rules:

1. No capture file leaves the agreed storage location unencrypted.
   Captures contain identifiers and potentially decrypted traffic
   metadata; treat them as sensitive evidence from creation.
2. If discovery reveals SSIDs or BSSIDs outside scope that are
   co-channel and indistinguishable without closer inspection,
   stop active work and clarify. Never deauthenticate an
   unidentified BSSID to "see what happens".
3. Deauthentication, if allowed at all, is minimal: single client,
   single burst, documented time, with immediate cessation if
   any operational impact is reported.
4. PMKID solicitation involves associating or attempting
   association with the AP. Confirm that association attempts
   are in scope; some owners authorize passive capture only.
5. A recovered passphrase is a credential. Store it only in the
   evidence vault designated for the engagement, never in chat,
   tickets, screenshots shared broadly, or the final report body
   in plaintext. Reference it by a redacted form and evidence ID.
6. Confirm the regulatory domain and transmit power limits for
   the country of operation. Monitor mode reception and active
   frame injection are regulated differently by jurisdiction.
7. If the same passphrase is suspected to protect other systems,
   do not test it elsewhere without separate authorization.
   Credential reuse is reported as an observation, not exploited
   opportunistically across scope boundaries.

## Workflow
Follow the phases in order. Do not skip validation steps; most
failed assessments fail on capture hygiene, not cracking power.

### Phase 1 - Preparation and adapter validation
1. Confirm the wireless adapter supports monitor mode and, if
   active steps are authorized, frame injection on the target
   bands. Verify with a known lab AP before travelling to site.
2. Record adapter model, chipset, driver, firmware, antenna, and
   host operating system in the evidence notes.
3. Set and record the regulatory domain. Verify channel list
   matches the site country.
4. Disable connection managers that may switch the adapter out
   of monitor mode or hop channels unexpectedly.
5. Create the engagement capture directory with a naming scheme:
   date, site, SSID label, phase. Enable disk encryption checks.

### Phase 2 - Passive discovery and target confirmation
1. Survey passively across 2.4 GHz and 5 GHz. Record every AP
   advertising the target SSID: BSSID, channel, width, signal,
   security suite, cipher, AKM, PMF status, WPS status.
2. Distinguish legitimate APs from same-SSID neighbours by
   BSSID OUI, channel plan, signal geography, and confirmation
   with the owner. Photograph or note AP locations if permitted.
3. Record connected clients per BSSID (station MAC, signal,
   frames observed) without interacting with them.
5. Note channel width and neighbouring networks. A 40/80 MHz
   wide network may require capturing on the primary channel
   and understanding extension channel behaviour.

### Phase 3 - Capture strategy selection
1. Choose the least intrusive method that meets the objective:
   - Passive handshake wait if clients connect frequently.
   - PMKID request if the AP exposes PMKID and association
     attempts are authorized (clientless, single exchange).
   - Targeted deauthentication only if both above are too slow
     and deauth is explicitly authorized.
2. Document the chosen strategy and its fallback in the log
   before transmitting any frame.

### Phase 4 - Handshake capture
1. Lock the adapter to the target channel. Channel hopping
   during a handshake capture is the leading cause of partial
   captures.
2. Start the capture with a filter for the target BSSID where
   the tooling supports it, but retain enough surrounding EAPOL
   context to diagnose failures.
3. Wait for a natural connection, roaming event, or (if
   authorized) trigger one controlled reconnection.
4. A crackable capture needs at minimum: beacon for the BSSID,
   ANonce from message 1 or 3, SNonce plus MIC from message 2,
   and matching replay counter and MACs. Messages 1+2 or 2+3
   are the usual sufficient pairs.
5. Validate in near-real time that EAPOL frames are being
   recorded, not merely data frames. Check frame counts per
   message type before leaving the position.
6. Save the capture, hash it, and make a read-only copy. All
   conversion and cracking work happens on copies.

### Phase 5 - PMKID extraction
1. Where authorized, direct a PMKID request at the target BSSID
   and record whether the AP returns a PMKID in its RSN element.
2. A positive result yields a hash line binding PMKID, AP MAC,
   station MAC, and SSID. No client needs to be present.
3. A negative result is informative, not a failure: many modern
   APs do not include PMKID unless roaming features require it.
   Record firmware/configuration context if the owner provides it.

### Phase 6 - Conversion and validation
1. Convert captures to a cracking format that preserves SSID,
   MACs, nonces, and MIC/PMKID exactly. Any conversion warning
   about missing beacons, mismatched replay counters, or zeroed
   nonces must be resolved or the file discarded as evidence.
2. Deduplicate: multiple handshakes for the same BSSID/SSID pair
   do not multiply success probability for the same passphrase,
   but handshakes from distinct SSIDs must be kept separate
   because the SSID salts the PMK.
3. Run a sanity crack against a known-value test hash to confirm
   the cracking host, driver, and format handling are correct
   before spending time on the target hash.
4. Record capture hash, converted hash line count, tool versions,
   and validation outcome in the evidence log.

### Phase 7 - Offline cracking
1. Order strategies by expected value, cheapest first:
   a. Exact candidates: defaults, site name variants, address,
      phone fragments, router label patterns, known shared words.
   b. Curated wordlists filtered to 8-63 printable ASCII and to
      the passphrase policy the owner claims to follow.
   c. Rule-based mutations of the best lists (case, leet-lite,
      year/season suffixes, keyboard walks) with deduplication.
   d. Mask attacks only where a pattern is evidenced (for example
      label format or helpdesk disclosure), not blind brute force.
2. Respect the WPA2 minimum length of 8 characters. Candidates
   shorter than 8 cannot be correct and waste cycles if the
   wordlist was not filtered.
3. Track candidates tested, rate (hashes per second on the
   recorded hardware), elapsed time, and strategy per run. A
   negative result is reported as "not recovered within X
   candidates / Y hours using Z strategies", never as "secure".
4. On success, verify the passphrase by recomputing the MIC or
   PMKID independently and, only if association is authorized,
   by a single controlled association. Record which verification
   was used.
5. Stop at recovery. Do not join the production network and
   browse, pivot, or enumerate unless a separate, explicit
   post-access phase is in scope.

### Phase 8 - Analysis, reporting, and clean-up
1. Translate the technical result into impact: who can recover
   this, from where, in how long, and what access it grants.
2. Correlate with passphrase age, sharing method, staff turnover,
   guest/contractor exposure, and reuse across sites.
3. Recommend rotation, a generated passphrase of adequate length,
   per-site uniqueness, and migration planning toward Enterprise
   or WPA3 where the estate supports it.
4. Securely delete working captures and cracked material per
   the retention agreement; retain only the hashes and redacted
   evidence the report requires.
5. Return any borrowed hardware, restore adapter modes, and
   close the log with start/end times for every active step.

## Techniques
### Capture and oracle variants

| Variant | Frames / data needed | Client needed | Active frames | Reliability signals | Edge cases |
|---|---|---|---|---|---|
| Passive 4-way capture | Beacon + Msg 1+2 or 2+3, nonces, MIC | Yes, connecting | None | Complete EAPOL set, matching replay counter | Quiet networks may need long dwell |
| Deauth-assisted capture | Same as passive, after forced reconnect | Yes, connected | Deauth (if authorized) | Client reconnects promptly, full handshake follows | PMF-required clients ignore deauth |
| Roaming capture | Handshake during BSS transition | Yes, roaming | None | Client moves between APs on same SSID | Fast-transition (802.11r) changes exchange |
| PMKID request | RSN PMKID in first EAPOL response | No | Association attempt | PMKID present, hash line validates | Many APs return no PMKID by design |
| WPS PIN (adjacent) | WPS exchange, not a PSK handshake | No | WPS probing | WPS enabled, unlocked | In scope only if WPS explicitly included |
| Downgrade observation | Client/AP negotiate TKIP or weaker suite | Yes | None (observe) | Beacon/probe shows mixed mode | Mixed mode may be intentional for legacy |

### Handshake completeness matrix

| Messages captured | Crackable | Why / why not | Action |
|---|---|---|---|
| 1 + 2 | Yes | ANonce, SNonce, MIC all present | Convert and validate |
| 2 + 3 | Yes | ANonce in 3, SNonce + MIC in 2 | Convert and validate |
| 1 + 2 + 3 + 4 | Yes, best | Full redundancy, replay checks pass | Preferred evidence form |
| 2 only | No | No ANonce source | Recapture; do not crack |
| 1 only | No | No MIC oracle | Recapture |
| 3 + 4 | Usually no | Msg 4 MIC can help in some tooling, often insufficient | Prefer recapture for clean evidence |
| Multiple partial sets mixed | Risky | MAC/replay mismatch creates false negatives | Separate by station and replay counter |

### Cracking strategy selection

| Strategy | Best when | Candidate source | Cost profile | Failure signal |
|---|---|---|---|---|
| Exact / bespoke list | Default, reused, or disclosed PSK suspected | Labels, docs, site facts (authorized sources only) | Seconds to minutes | Exhausted with no hit: move to curated lists |
| Curated wordlist | Human-chosen passphrase likely | Large password corpora, language-matched | Minutes to hours | Rate stable, list exhausted |
| Rules on wordlist | Base word plus predictable mutation | Wordlist + case/digit/year rules | Hours | Rule explosion without deduplication |
| Mask / pattern | Format is evidenced | Label pattern, policy, owner disclosure | Bounded if pattern is tight | Pattern guess wrong: cost explodes combinatorially |
| Brute force (short) | Numeric or short pattern proven | Character set + length bound | Feasible only for narrow spaces | Never feasible for random 12+ char passphrases |

### Signal and environment factors

| Factor | Effect on capture | Mitigation |
|---|---|---|
| Weak AP signal at capture point | Missed frames, partial handshakes | Move closer, better antenna, reposition |
| Weak client signal | Msg 2/4 lost while 1/3 seen | Position to hear client, not only AP |
| Co-channel interference | Retries, corrupted frames | Choose quieter time, directional antenna |
| Channel width mismatch | Frames on extension channel missed | Lock to primary channel, verify adapter width support |
| Channel hopping left enabled | Handshake split across channels | Disable hopping, single-channel lock |
| PMF required | Deauth ignored, some frames protected | Rely on passive or PMKID path |
| Power-save clients | Delayed or batched reconnections | Longer dwell, patience over escalation |
| Multiple APs, same SSID | Handshake attributed to wrong BSSID | Filter and log per BSSID strictly |

### Passphrase pattern observations (for strategy, not assumption)

| Pattern family | Examples of structure | Why it recurs |
|---|---|---|
| Default / label | Vendor format, printed serial-derived string | Never changed after install |
| Place-based | Business name + street number / year | Easy for staff to share verbally |
| Seasonal / dated | Word + current year or season | Rotation theatre without entropy gain |
| Keyboard walk | Adjacent key sequences | Typed quickly, remembered visually |
| Phrase-lite | Two short words + digits | Human compromise between memory and policy |
| Reused corporate | Same string as a door code or shared account | One secret memorized, applied everywhere |

Record which family a recovered passphrase falls into (without
printing the passphrase) because the remediation differs: a
default needs process change, a reused secret needs rotation
everywhere it was reused, a human pattern needs a generator.

### TKIP, CCMP, and mixed-mode notes

| Configuration | Assessment note |
|---|---|
| CCMP only, PMF required | Strongest WPA2-PSK posture; cracking still applies to the PSK itself |
| CCMP, PMF optional/disabled | Deauth-assisted capture viable where authorized |
| TKIP present (mixed) | Legacy weakness in addition to PSK risk; flag separately |
| WEP transition remnants | Critical finding independent of PSK strength |
| WPA2/WPA3 transition, WPA2 leg | WPA2 handshake still capturable for WPA2 clients; see WPA3 assessment for the SAE leg |

## Tooling
Tooling is described by role and concept. Use maintained,
distribution-packaged or vendor-supplied builds, record exact
versions in the evidence log, and validate the whole chain on a
lab AP before site work. Never rely on an untested pipeline.

### Roles

| Role | Concept | Representative tools |
|---|---|---|
| Monitor mode capture | Adapter in monitor mode, channel-locked packet capture | airodump-ng, tcpdump, Wireshark |
| Discovery / survey | Beacon and probe analysis, client enumeration | airodump-ng, Kismet, Wireshark filters |
| PMKID / handshake harvest | Targeted capture that writes hash-ready files directly | hcxdumptool |
| Conversion | pcap/pcapng to hash format, validation and cleanup | hcxpcapngtool, cap2hashcat equivalents |
| Deauthentication | Single-purpose frame injection for authorized reconnect trigger | aireplay-ng (authorized use only) |
| Offline cracking | GPU/CPU PBKDF2-HMAC-SHA1 candidate testing | hashcat, John the Ripper |
| Analysis | Frame-level inspection, EAPOL dissection, MIC checks | Wireshark, tshark |

### hashcat concepts
- WPA-PMKID-PBKDF2 mode (22000) is the current unified format
  covering both handshake (EAPOL) and PMKID hash lines. Older
  formats (2500 / 16800) appear in legacy evidence; convert
  deliberately and record the conversion.
- A 22000 line encodes the type (PMKID or EAPOL), MIC/PMKID,
  MACs, SSID (hex), nonces, and EAPOL payload. Corruption in
  any field produces silent non-recovery, which is why Phase 6
  validation matters more than raw cracking speed.
- Attack modes: straight wordlist (0), combinator (1), mask (3),
  and hybrid wordlist+mask (6/7). Rules are applied with the
  rule engine flag on supported modes.
- Use session/restore handling for long runs so an interrupted
  crack resumes instead of restarting; log the restore point.
- Benchmark the actual cracking host on the actual mode before
  estimating time for the client. Vendor figures do not transfer
  across GPU generations or thermal conditions.

### hcx tools concepts
- hcxdumptool captures handshakes and PMKID with aggressive
  hygiene: it records only frames useful for hash extraction
  and applies its own filtering. Its output still requires
  conversion and human validation.
- hcxpcapngtool converts pcapng to 22000 lines and reports
  counts that are the primary capture-quality signal: handshakes
  per BSSID, PMKID count, beacon presence, and warnings about
  zeroed or replay-mismatched material. Read the full summary,
  not only the hash count.
- The hcx family assumes the operator understands the difference
  between a hash line existing and a hash line being crackable.
  Treat tool output as a claim to verify, not as proof.

### Capture hygiene rules
- One channel, one BSSID focus, one capture file per attempt.
- Hash every file immediately after capture (SHA-256) and log it.
- Never edit an original capture. Convert and filter copies only.
- Keep clocks synchronized; timestamps correlate captures with
  the authorization log and any client impact reports.

## Evidence & reporting
Use the chain Evidence -> Finding -> Path for every claim.
A claim without its evidence item is an opinion and is labelled
as such or removed.

### Evidence items to collect

| ID pattern | Item | Contents |
|---|---|---|
| EV-CAP-nn | Raw capture | Hashed pcap/pcapng, channel, BSSID, time window |
| EV-HASH-nn | Converted hash set | 22000 lines, conversion summary, tool version |
| EV-CRK-nn | Cracking log | Strategy, candidates tested, rate, duration, outcome |
| EV-SUR-nn | Survey record | AP/client table, ciphers, PMF, WPS, signal, photos if allowed |
| EV-AUTH-nn | Authorization record | Signed scope extract covering each active step taken |

### Finding structure
Each finding states:

- Title: the weakness in one line (for example "Recoverable
  WPA2 passphrase shared across three sites").
- Evidence: the EV IDs that prove it, with the redacted
  passphrase form (length, character classes, pattern family)
  rather than the secret itself in the report body.
- Path: how an attacker reaches the result: proximity needed,
  capture method available to them, offline cost observed on
  recorded hardware, and what network access recovery grants.
- Impact: broadcast-domain access, traffic decryption for
  captured sessions, lateral reach actually authorized and
  demonstrated (or explicitly not demonstrated).
- Remediation: rotation scope, generation method, uniqueness,
  and the migration option appropriate to the estate size.

### Reporting negatives honestly
- "Not recovered" must carry the budget: candidates, strategies,
  hours, and hardware rate. A passphrase that survives a bespoke
  list may fall to a larger corpus; the report says what was
  tried, not that recovery is impossible.
- Distinguish "no PMKID exposed" from "PMKID not tested" and
  "no handshake captured" from "network not crackable". Absence
  of capture is an engagement limitation, not a security property.
- If deauthentication was not authorized, state that capture
  relied on natural reconnections and that an unrestricted
  attacker would not share that limitation.

## Defence notes
Defensive guidance is part of the deliverable. Present it as
measured options with trade-offs, not as a generic checklist.

- Passphrase generation: use a generated passphrase of at least
  16 characters (or 5+ word generated passphrase) from a reputable
  generator. Human-invented "complex" passphrases cluster in
  predictable families that rule-based cracking exploits.
- Uniqueness: one passphrase per site and per purpose. Guest,
  staff, IoT, and operational networks must not share a secret.
- Rotation triggers: staff departure, contractor exposure,
  suspected disclosure, device loss, and any recovery in an
  assessment. Calendar-only rotation of a strong generated
  secret adds little; event-driven rotation matters.
- Distribution: never print the staff passphrase in public areas,
  never reuse the label default, and deliver guest access via
  a separate SSID/VLAN or a captive system with expiry.
- Segmentation: assume the PSK will eventually leak. Place
  wireless clients on a segment whose access to servers, OT,
  and management interfaces is filtered as if it were untrusted.
- PMF: require Protected Management Frames (802.11w) where the
  client fleet supports it. PMF does not strengthen the PSK but
  removes trivial deauthentication and raises capture friction.
- Disable WPS entirely, including PIN and push-button modes left
  enabled by default. Disable TKIP and WPA1 transition modes.
- PMKID exposure: prefer AP firmware/configuration that does not
  emit PMKID unless fast roaming genuinely requires it, and keep
  firmware current; the decision is a trade-off to document.
- Migration path: estates needing per-user revocation, individual
  accountability, or certificate authentication should plan for
  WPA2/WPA3-Enterprise (802.1X) or WPA3-SAE with a strong secret
  and PMF required, rather than stretching PSK beyond its model.
- Monitoring: alert on deauthentication floods, rogue APs with
  the corporate SSID, and repeated association failures. Wireless
  intrusion detection is noisy but the baselines are site-specific
  and learnable.

## Common mistakes
- Capturing with channel hopping enabled and presenting a partial
  handshake as evidence the network resisted cracking.
- Cracking an unvalidated conversion: zeroed nonces, missing
  beacons, or replay mismatches guarantee failure regardless of
  passphrase weakness.
- Reporting "not cracked" without candidates, time, and hardware,
  implying a strength the test never measured.
- Deauthenticating every client on the BSSID repeatedly when one
  targeted, authorized burst was the agreed maximum.
- Confusing SSIDs: cracking a neighbour's handshake because the
  SSID string matched while the BSSID was never confirmed.
- Mixing handshakes from different SSIDs into one cracking run
  and forgetting the SSID is the PBKDF2 salt.
- Using wordlists containing sub-8-character candidates for WPA2
  and counting them as coverage.
- Storing the recovered passphrase in the report, a ticket, or a
  chat message instead of the designated credential evidence store.
- Joining the network after recovery and exploring without a
  separate post-access authorization.
- Treating PMKID absence as a configuration win without noting
  that ordinary handshake capture remains fully available.

## Self-check
Before closing the engagement, confirm each item in writing:

- [ ] Authorization recorded SSID, BSSID, location, modes, and
      time window before any active frame was sent.
- [ ] Every active step taken (PMKID request, deauth, association)
      appears in the log with time, target, and authorizing clause.
- [ ] Target identity was confirmed by BSSID, not SSID alone.
- [ ] Capture files were hashed at creation and worked on as copies.
- [ ] Conversion output was read in full and warnings resolved.
- [ ] A known-value test hash was cracked on the same pipeline.
- [ ] Cracking report states candidates, strategies, rate, and time
      for both positive and negative outcomes.
- [ ] Recovered passphrase, if any, was verified, stored only in
      the credential evidence location, and redacted in the report.
- [ ] No out-of-scope network was deauthenticated, associated with,
      or retained in evidence beyond incidental survey notes.
- [ ] Findings follow Evidence -> Finding -> Path with EV IDs.
- [ ] Defence notes address generation, uniqueness, segmentation,
      PMF, WPS, and a realistic migration path.
- [ ] Working captures and secrets were deleted or retained exactly
      as the retention agreement specifies, and deletion is logged.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
