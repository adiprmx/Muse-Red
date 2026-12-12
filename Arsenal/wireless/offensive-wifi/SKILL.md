---
name: offensive-wifi
description: Authorized 802.11 Wi-Fi security assessment entrypoint covering scoping, reconnaissance, capture, and encryption evaluation for lab and owned networks when a structured wireless review is required.
---

# Wi-Fi Security Overview
Entrypoint for authorized 802.11 assessment: scope first, observe passively, evaluate encryption and configuration, and report with evidence.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites & core concepts. The assessor is expected to already hold: (a) basic networking literacy — MAC and IP addressing, DHCP, DNS, VLANs, and switching — because every wireless finding lands on a wired segment; (b) the ability to read a packet capture at frame level and tell management, control, and data frames apart; (c) symmetric-cryptography vocabulary (block cipher, stream cipher, MIC, nonce, key hierarchy) at recognition level, not derivation level; and (d) one prior passive capture on a network the assessor owns. Core concepts every later section assumes: 802.11 is a family of PHY and MAC standards, not a security protocol — security comes from amendments and certifications layered on it (802.11i for RSN/WPA2, 802.11w for protected management frames, 802.11r for fast transition, 802.11s for mesh, 802.11ax/be for Wi-Fi 6/7 PHYs); a radio can be in managed, monitor, or AP mode and the mode decides what it can see or send; encryption protects data frames after association, while most management frames were historically sent in cleartext and unauthenticated; and a certification label (WPA2, WPA3) describes a set of negotiated features, not a guarantee — the RSN information element in a real beacon is the truth, not the label on the box. If any prerequisite is missing, build it in a home lab first; this file is the map, not the first lesson.

Wi-Fi extends the network boundary beyond walls, cables, and badge readers. Every access point advertises itself, every client probes for networks it remembers, and management traffic historically travelled without the protections applied to data traffic. An assessment that ignores the radio layer therefore misses a real part of the attack surface, even when the wired side is well hardened.

This skill is the entrypoint for that work. It does not replace deep dives into a single protocol family. Instead it gives the assessor a complete, ordered path:

- Confirm authorization and physical scope before any radio is powered on.
- Build an inventory of access points, clients, channels, and bands.
- Classify each network by authentication, encryption, and management
  frame protection.
- Decide, per network, whether passive observation is sufficient or a
  narrowly scoped active check is justified.
- Capture evidence that can be re-examined later without re-entering
  the site.
- Translate observations into findings a network owner can act on.

Three principles govern every step:

1. Passive before active.
   Listening reveals most configuration weaknesses without transmitting
   a single frame and without disturbing legitimate users.
2. Owned or lab only.
   Every technique here is described for networks the assessor owns or
   is explicitly authorized to test, ideally reproduced in a lab.
3. Configuration over cleverness.
   Most real-world Wi-Fi findings are weak passphrases, legacy protocol
   support, missing management frame protection, flat network design,
   or unmanaged rogue devices, not exotic radio exploits.

### What 802.11 assessment covers

- Beacon and probe behaviour: what networks announce, and how loudly.
- Authentication models: open, shared passphrase, enterprise, transition.
- Encryption suites: legacy ciphers still negotiated alongside modern ones.
- Key management: how clients and access points establish session keys.
- Management frame protection: whether deauthentication-style disruption
  and spoofing are resisted.
- Client behaviour: what devices reveal and what they will join.
- Segmentation: what a wireless client can actually reach once associated.
- Physical reality: signal leaking beyond the intended area.

### Core vocabulary

| Term | Meaning in this skill |
|------|-----------------------|
| BSSID | MAC address of a single radio on an access point |
| SSID | Human-readable network name broadcast or hidden |
| ESS | Set of access points sharing one SSID and deployment |
| STA | Station, meaning any Wi-Fi client device |
| Channel | Centre frequency slice the radio operates on |
| Band | 2.4 GHz, 5 GHz, or 6 GHz grouping of channels |
| Beacon | Periodic management frame announcing a network |
| Probe | Client or AP frame searching for or answering network names |
| Association | State where a client is connected to an access point |
| PMF | Protected Management Frames, also called 802.11w |
| PSK | Pre-shared key model used by WPA2-Personal and WPA3 transition |
| SAE | Simultaneous Authentication of Equals, the WPA3-Personal handshake |
| EAP | Extensible Authentication Protocol used in enterprise networks |
| RADIUS | Backend authentication server for enterprise Wi-Fi |
| PMKID | Identifier derived from the pairwise master key, sometimes capturable |
| Handshake | Four-way exchange that proves possession of key material |
| Rogue AP | Unauthorised access point connected to or imitating the network |
| Evil twin | Rogue AP copying a legitimate SSID to attract clients |
| WPS | Wi-Fi Protected Setup enrolment feature with a troubled history |

### The 802.11 security landscape — generations with honest status

Read this table as the map for the whole file. Status is stated as of the
current standards and published research, not as marketing.

| Generation | Year / basis | Cipher & integrity | Key establishment | PMF | Honest status |
|------------|--------------|--------------------|-------------------|-----|---------------|
| Open (no security) | 1997, 802.11 | None | None | No | No confidentiality or authentication; acceptable only behind a captive portal with OWE considered and a segmented guest design |
| WEP | 1997, 802.11 | RC4, CRC-32 (not a MIC) | Shared static key, 24-bit IV | No | Broken and deprecated in 2004; Fluhrer-Mantin-Shamir (2001) and later PTW attacks recover keys from captured IVs; presence alone is a critical finding — OUTDATED, do not treat as a live control |
| WPA (v1) | 2003, Wi-Fi Alliance interim, draft 802.11i | RC4 via TKIP, Michael MIC | PSK or 802.1X, 4-way handshake | No | Deprecated; TKIP was a firmware-compatible stopgap for WEP hardware; Beck-Tews (2008) and Ohigashi-Morii (2009) showed practical TKIP decryption/injection of short packets; Alliance deprecated TKIP in 2012 — OUTDATED |
| WPA2 | 2004, 802.11i ratified; mandatory for certification from 2006 | AES-CCMP-128 (GCMP on some newer suites) | PSK or 802.1X, 4-way handshake | Optional (capable/required per profile) | Current minimum baseline when patched and configured with AES only, TKIP disabled, strong PSK or enterprise auth, and PMF where clients support it; protocol-level research (KRACK, FragAttacks) is patched in maintained firmware, not a reason to abandon WPA2 overnight |
| WPA3-Personal | 2018, Wi-Fi Alliance WPA3 spec | AES-CCMP-128; GCMP-256 in newer/extended-key modes | SAE (Dragonfly PAKE), H2E derivation required on 6 GHz / Wi-Fi 7 | Required in WPA3-only mode; capable in transition mode | Stronger than WPA2-Personal when in WPA3-only + H2E mode: offline dictionary resistance and forward secrecy by design; transition mode re-exposes WPA2 weaknesses (see Dragonblood) |
| WPA3-Enterprise | 2018, WPA3 spec | AES-CCMP-128; optional 192-bit suite uses GCMP-256, ECDH/ECDSA P-384, SHA-384 (Suite B profile) | 802.1X with SHA-256 AKM; EAP method decides real strength | Required in WPA3-Enterprise-only mode | Strength depends entirely on the EAP method and supplicant validation; WPA3-Enterprise with PEAP-MSCHAPv2 and unvalidated certificates is weaker in practice than WPA2-Enterprise with correctly validated EAP-TLS |
| Enhanced Open (OWE) | RFC 8110 (2017); Wi-Fi CERTIFIED Enhanced Open 2018 | AES-CCMP-128 | Unauthenticated Diffie-Hellman (ECDH) during association, then 4-way handshake | Required on the OWE BSS | Encrypts against passive sniffing, authenticates nobody; an active attacker can still present a twin OWE BSS; it fixes eavesdropping, not impersonation |
| WPS (enrolment, not encryption) | 2007, Wi-Fi Protected Setup | n/a — enrolment method that delivers PSK | PIN, push-button, NFC/USB variants | n/a | PIN mode is design-broken: the PIN is validated in two halves and the last digit is a checksum, reducing the search to about 11,000 attempts (CERT VU#723755, 2011; Reaver-era research); Pixie Dust (2014) exploits weak nonces on some chipsets; disable WPS, PIN mode first |

Contradiction resolved — "WPA3 is broken" vs "WPA3 is mandatory": both
headlines circulated after 2019. The research record is narrower.
Dragonblood (Vanhoef & Ronen, IEEE S&P 2020) found downgrade paths in
transition mode, side channels in the original hunting-and-pecking
password-element derivation, group downgrade, and a commit-frame
denial-of-service cost — real flaws, patched by H2E, group policy, and
anti-clogging, and most potent against early implementations and
transition deployments. That is not a break of SAE as deployed today
with H2E required. Assessors report the mode actually negotiated
(transition vs only, HnP vs H2E), never the headline.

### Frame and protocol realities the map depends on

| Element | What is true | Why the assessor cares |
|---------|--------------|------------------------|
| Beacon / Probe Response | Cleartext, unauthenticated in all generations; carries RSN, vendor, WPS, and (for OWE transition) paired-BSS elements | Anyone can read the security offer and anyone can forge the same offer on a twin; beacon contents are claims to verify, not proof of wired-side truth |
| Probe Request | Clients broadcast names they remember (directed probes) or wildcard probes; modern OSes randomize MAC and limit directed probes, older/IoT clients still leak lists | Client history disclosure is a privacy finding and the input to Karma-style answering in a lab; do not over-claim it on modern phones without observing it |
| Authentication / Association | Open System authentication in WPA2/WPA3 is a formality; real proof happens in SAE or the 4-way / 802.1X exchange after association | "Connected" in a scan does not mean authenticated; record which exchange actually completed |
| 4-way handshake (WPA2-PSK) | Proves possession of PMK derived via PBKDF2-HMAC-SHA1, passphrase + SSID, 4096 iterations; messages 1-2 alone can be enough for offline testing when the MIC can be verified | One captured handshake converts proximity into unlimited offline guessing; passphrase strength is therefore the whole control |
| SAE commit/confirm (WPA3-Personal) | Password-authenticated key exchange (Dragonfly, RFC 7664 family design); each guess requires a live interaction by design, and the session key is not derivable from a passive capture alone | Passive capture alone should not yield an offline dictionary oracle on a correct H2E implementation — if it does in the lab, that is an implementation finding, not "WPA3 working as designed" |
| PMKID | PMKID = HMAC-SHA1-128(PMK, "PMK Name" \|\| AP MAC \|\| STA MAC); some APs include it in message 1 / (re)association for PMK caching / 802.11r roaming | Clientless capture path disclosed by the hashcat project in 2018: an assessor's own association attempt can elicit crackable material with no victim client and no deauth; not all APs expose it — absence is a negative result to record, not a failure of method |
| EAPOL | Carries 802.1X/EAP and key handshakes over the air (EtherType 0x888E on wired side) | The dissection point for enterprise method, identity leakage, and handshake completeness |
| Data frames | Encrypted with CCMP/GCMP under per-session keys after key establishment; A-MSDU/A-MPDU aggregation and fragmentation are MAC features, not security features | FragAttacks showed aggregation/fragmentation handling itself was an attack surface across generations (see research table below) |

### Bands, channels, and regulatory realities

| Band | Channels / plan (examples, domain-dependent) | Security-relevant facts |
|------|-----------------------------------------------|-------------------------|
| 2.4 GHz ISM (2.400-2.4835 GHz) | 1-11 in FCC domains, 1-13 in most ETSI domains, 14 Japan 802.11b only; only 1/6/11 are non-overlapping at 20 MHz in FCC plan | Longest range and wall penetration = largest leakage footprint; most crowded (Bluetooth, microwave, legacy IoT); legacy/WEP/TKIP estates concentrate here; never skip it |
| 5 GHz U-NII | U-NII-1 ch 36-48, U-NII-2A ch 52-64 (DFS), U-NII-2C ch 100-144 (DFS), U-NII-3 ch 149-165; 20/40/80/160 MHz widths | DFS channels require radar detection and vacating (CAC and in-service monitoring); an AP that vanishes may be obeying DFS, not failing; wider channels consume the plan faster and widen the capture-width requirement |
| 6 GHz U-NII-5 to -8 (5.925-7.125 GHz in FCC domain) | 59 x 20 MHz channels in the US allocation; LPI indoor operation without AFC, standard-power operation requires AFC geolocation coordination | WPA3 or Enhanced Open only — WPA2 is not permitted in 6 GHz under the WPA3 specification; PMF required; H2E required; no legacy fallback to hide behind, which makes 6 GHz inventories cleaner and misconfigurations more visible |
| Channel width | 20 MHz baseline; bonding to 40/80/160 (and 320 MHz in Wi-Fi 7 / 802.11be) | Capture width must match or exceed the BSS width or frames are missed/truncated; report the width observed, not assumed |
| Regulatory domain | Country code sets legal channels, max EIRP, DFS duty, and indoor/outdoor classes (FCC Part 15, ETSI EN 300 328 / EN 301 893 families) | An adapter set to the wrong domain will miss legal channels or transmit illegally on others; record `iw reg get`-equivalent state in the equipment log; never assess on a channel the domain forbids transmitting on |

Survey consequence: channel dwell time trades against completeness.
A fast hop cycle (for example ~1 channel per second across all bands)
finds loud APs and misses quiet, DFS, and intermittently active ones.
A defensible survey states dwell, hop order, bands covered, and total
duration per area, and repeats the route at a different time of day
before calling an inventory complete.

### Personal, enterprise, and open architectures — how they differ

| Architecture | Who proves what | Credential at risk | Typical failure that matters most | Specialist depth lives in |
|--------------|-----------------|--------------------|-----------------------------------|---------------------------|
| WPA2-Personal (PSK) | Anyone with the passphrase proves group membership; no per-user identity | One shared passphrase for the whole SSID | Weak/unchanged/shared passphrase + captured handshake or PMKID + offline guessing | PSK handshake/PMKID methodology |
| WPA3-Personal (SAE) | Same group model, stronger exchange | One shared password, but not offline-testable from a passive capture on correct H2E | Transition-mode downgrade to WPA2-PSK; HnP-only legacy; weak password still guessable online / via side channels on flawed builds | SAE methodology |
| Enterprise (802.1X/EAP) | Per-user or per-device proof to RADIUS; AP/controller is authenticator pass-through | Individual credentials or client certificates, often domain credentials | Supplicant not validating the RADIUS server certificate, so a rogue RADIUS harvests the inner credential | Enterprise/EAP methodology |
| Open + captive portal | No link-layer proof; portal is a web gate after association | Portal credentials / session, plus all traffic if unencrypted | Treating the portal as encryption; open BSS traffic is readable and injectable by anyone in range | Guest/portal review within this file's segmentation phases |
| Enhanced Open (OWE) | No proof, encrypted session per client | No credential; session confidentiality only vs passive listeners | Assuming OWE authenticates the network — it does not; active twin still possible | This file's OWE rows |
| Mesh / repeater (802.11s, vendor mesh, WDS) | Nodes authenticate to each other (SAE mesh variant exists) plus client-facing BSSes | Mesh peering credential plus each front-haul PSK | A forgotten mesh/repeater node broadcasting a weaker or open backhaul/front-haul variant of a strong SSID | Rogue/anomaly phase of this file |
| Point-to-point bridge (vendor WDS/bridge) | Link passphrase between bridges | Bridge PSK, often set once and forgotten | Bridge pair on a roof/parking structure extends the "internal" network far outside the building at full strength | Signal-walk / perimeter phase |

### How the specialist topics fit together

This file is the map; specialist work hangs off it in a fixed order.
Recon and inventory decide which networks exist. Classification by
RSN/AKM decides the branch: PSK branch goes to handshake/PMKID and
offline evaluation; SAE branch goes to SAE/H2E/downgrade checks;
enterprise branch goes to EAP method, certificate-validation, and
RADIUS review; WPS presence goes to WPS enrolment review; twin/rogue
suspicion goes to evil-twin and WIDS work. Every branch rejoins at
segmentation verification — what the joined client can reach — and at
reporting. Skipping the map and jumping to a favourite branch is how
assessments crack a guest PSK loudly while missing an enterprise SSID
whose clients accept any certificate.

## When to use

Use this skill when one or more of the following is true:

- A client asks for a wireless security review as a standalone engagement.
- A broader infrastructure assessment includes office or warehouse Wi-Fi.
- A new site, floor, or access point fleet has just been deployed.
- An organisation migrated, or plans to migrate, between WPA2 and WPA3.
- Enterprise authentication is being introduced, replaced, or audited.
- A rogue access point or unknown SSID has been reported on site.
- Guest and corporate networks are suspected to be insufficiently separated.
- A previous assessment raised wireless findings that need retesting.
- A lab reproduction is needed before changing production configuration.
- Compliance work requires documented evidence of wireless controls.

Do not use this skill when:

- There is no written authorization naming the networks and the site.
- The only target is a neighbour, cafe, airport, or other third-party
  network.
- The request is to disrupt service for legitimate users.
- The request is to obtain a passphrase for personal access.
- The environment is safety-critical and no maintenance window exists,
  for example live clinical or industrial control areas without approval.
- The assessor cannot physically distinguish in-scope from out-of-scope
  signals and no filtering plan exists.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission in writing BEFORE any active step. Passive listening also needs authorization in most jurisdictions and in every professional engagement, because captures can contain traffic and identifiers belonging to third parties.

### Minimum authorization record

| Field | What to record |
|-------|----------------|
| Client / owner | Legal name of the network owner |
| Authorizer | Named person with authority over the network and premises |
| Site | Address, floors, and areas covered |
| SSIDs in scope | Exact names, plus rule for unknown SSIDs found on site |
| BSSIDs in scope | Known list, or method to confirm newly found radios |
| Out of scope | Neighbouring networks, tenants, personal hotspots rule |
| Permitted techniques | Passive only, or named active checks allowed |
| Prohibited techniques | Anything explicitly banned, recorded verbatim |
| Time window | Dates, hours, and timezone for on-site work |
| Client devices | Whether staff or guest devices may be interacted with |
| Data handling | Storage, encryption, retention, and deletion of captures |
| Stop contact | Person and phone number who can halt testing |
| Emergency rule | What to do if production service is affected |

### Hard boundaries

- Never transmit deauthentication or disassociation frames against a
  production network outside an agreed window with the owner present.
  This skill describes such checks at methodology level only for lab
  reproduction.
- Never associate to a network that is not named or confirmed in scope.
- Never capture with the intent of reading other people's payload data.
  Assessment needs headers, handshakes, and management frames, not content.
- Never retain captures longer than the agreed retention period.
- Never test from a position where in-scope and out-of-scope networks
  cannot be separated by BSSID filtering.

## Workflow

```mermaid
flowchart TD
    A["1 · Intake and authorization"] --> B["2 · Desk review"] --> C["3 · Equipment preparation"] --> D["4 · Passive reconnaissance"] --> E["5 · Configuration analysis"] --> F["6 · Scoped active checks"] --> G["7 · Segmentation verification"] --> H["8 · Rogue and anomaly review"] --> I["9 · Analysis and reporting"] --> J["10 · Retest support"]
```

> [!WARNING]
> The workflow is numbered and sequential. Do not skip phases; later phases depend on the records of earlier ones.

### Phase 1 - Intake and authorization

1. Obtain the signed authorization record described above.
2. Confirm the site, the window, and the stop contact by phone or email.
3. Agree the permitted technique list in plain language.
4. Agree capture handling, retention, and deletion dates.
5. Record any safety-critical areas that are excluded entirely.

Deliverable: authorization record stored with the engagement files.

### Phase 2 - Desk review

1. Review the provided SSID list and intended design.
2. Review access point inventory and controller configuration exports
   if the client can provide them.
3. Note intended band, channel width, and transmit power policy.
4. Note intended authentication and segmentation per SSID.
5. List questions and contradictions to resolve on site.

Deliverable: expected-state table to compare against observation.

### Phase 3 - Equipment preparation

1. Charge and update the assessment laptop in advance.
2. Verify the wireless adapter supports monitor mode and injection
   is not required unless explicitly scoped.
3. Verify capture storage has free space and encryption enabled.
4. Set the laptop clock from a reliable time source; timestamps matter.
5. Prepare a capture naming convention before the first file exists.
6. Test the full capture chain in a lab or at home on your own network.

Deliverable: equipment checklist signed off by the assessor.

### Phase 4 - Passive reconnaissance

1. Survey each in-scope area with a broad channel sweep.
2. Record every observed BSSID, SSID, channel, band, and signal level.
3. Record advertised security parameters from beacons and probe responses.
4. Record client probe behaviour at a summary level only.
5. Compare observed state against the expected-state table.
6. Photograph access point placements where permitted.

Deliverable: airspace inventory with deltas against expected state.

### Phase 5 - Configuration analysis

1. Classify each network by authentication and cipher suites offered.
2. Flag legacy support: WEP, WPA1, TKIP, WPS enabled, open networks.
3. Flag transition modes and what they silently permit.
4. Check whether management frame protection is required, optional,
   or absent per network.
5. Check band steering, channel reuse, and obvious overlap problems.
6. Check whether guest and corporate networks appear bridged or separate
   at the radio layer; confirm at the wired layer in Phase 7.

Deliverable: configuration findings list, each tied to a BSSID.

### Worked walkthrough — one floor, start to finding (illustrative, lab-shaped)

This walkthrough shows the phases chained on a single realistic pass.
Names, addresses, and passphrases are illustrative test values.

1. Intake (Phase 1): scope names SSIDs `Corp`, `Corp-Legacy`, and
   `Guest` on floor 3, window 18:00-21:00, passive plus own-client
   active checks, no deauthentication of production clients.
2. Desk review (Phase 2): expected state says `Corp` is
   WPA3-Enterprise-only with PMF required, `Guest` is OWE, and
   `Corp-Legacy` was decommissioned last quarter.
3. Passive survey (Phase 4), 40 minutes, all bands, dwell recorded:
   - `Corp` appears on 5 GHz ch 44 and 6 GHz ch 37, RSN shows
     802.1X-SHA256 + CCMP, MFPR=1 — matches expected state.
   - `Guest` appears as an OWE transition pair (open BSS plus hidden
     `_owetm_`-style paired BSS) — matches expected state; note the
     open half has no encryption by design of transition mode.
   - `Corp-Legacy` is still beaconing on 2.4 GHz ch 6 from a BSSID not
     in the controller inventory, RSN shows WPA2-PSK + TKIP offered.
     This is now the priority delta, found passively, no transmission.
4. Configuration analysis (Phase 5): the legacy BSSID's signal is
   strongest near a storage room, weak at the controller-managed AP
   positions — consistent with a forgotten standalone AP, not a
   controller radio. TKIP offered means the weakest negotiated suite
   drags the finding above a simple "old SSID" note.
5. Scoped follow-up (Phases 6-8, next window, owner present): the
   owner confirms the BSSID is a decommissioned AP that was never
   unplugged from its wired port. No passphrase attack is needed or
   performed: the finding is already complete — a live, wired,
   unmanaged AP offering a deprecated cipher for a network the owner
   believed was gone. Reachability is proven by the owner's own
   switch-port record for that drop, recorded as evidence.
6. Report (Phase 9): Evidence = beacon capture + RSN parse + signal
   walk + switch-port record. Finding = unmanaged rogue-class AP
   (benign origin, hostile opportunity) bridging the corporate wired
   segment behind WPA2-PSK/TKIP. Path = anyone in the car park in
   range of ch 6 attacks the weakest branch (PSK material) instead of
   the hardened `Corp` SSID. Fix = unplug and inventory-sweep, not a
   passphrase rotation alone. Retest = repeat the same route/dwell;
   closure requires zero frames from that BSSID.

Lesson the walkthrough is there to teach: the highest-value finding
on the floor required no cracking at all. The map found it; a
specialist branch would not have, because nobody would have pointed
a PSK workflow at an SSID believed not to exist.

### Phase 6 - Scoped active checks

Only checks named in the authorization record, only in the window.

1. Reconfirm with the stop contact that the window is open.
2. Associate a test client, owned by the assessor or the client, to
   each in-scope SSID using provided test credentials.
3. Verify the test client receives the expected address range.
4. Verify which internal resources the test client can and cannot reach,
   using only agreed probe targets.
5. Where passphrase strength evaluation is authorized, capture the
   handshake material for the test network or a lab clone and evaluate
   it offline; never brute force against the live access point.
6. Where enterprise authentication is in scope, test the test client
   against a misconfigured profile in the lab to show what a poorly
   validated certificate prompt would accept; do not harvest real user
   credentials.
7. Stop immediately on any unexpected production impact and escalate.

Deliverable: active check log with time, target, action, and result.

### Phase 7 - Segmentation verification

1. From the wireless test client, confirm the default gateway and DNS.
2. Attempt only the agreed reachability checks: internet, guest segment,
   corporate segment, management segment, printer or IoT segment.
3. Record results as a reachability matrix, not as exploitation.
4. Confirm management interfaces of access points are not reachable
   from guest or standard client networks.
5. Confirm client-to-client isolation settings by testing between two
   test clients, never between a test client and a real user device.

Deliverable: reachability matrix signed against the intended design.

### Phase 8 - Rogue and anomaly review

1. List observed BSSIDs that match no inventory record.
2. For each, determine whether it is a neighbour, a personal hotspot,
   a legitimate forgotten device, or genuinely unexplained.
3. Check for SSID impersonation: same name, different BSSID, different
   security parameters.
4. Check for access points on unexpected channels or bands.
5. Escalate unexplained wired-connected rogues to the client as a
   priority finding; do not attempt to disable them yourself.

Deliverable: anomaly register with disposition per device.

### Phase 9 - Analysis and reporting

1. Convert captures and notes into evidence items with stable IDs.
2. Write findings in Evidence, Finding, Path form (see below).
3. Rate severity by reachability and data exposure, not by novelty.
4. Attach remediation that a network administrator can apply directly.
5. Delete or archive captures exactly as the authorization record says.

Deliverable: report plus evidence index.

### Phase 10 - Retest support

1. Keep the original inventory and captures available for comparison.
2. Repeat the same survey route and capture settings where possible.
3. Diff old and new state explicitly: fixed, unchanged, regressed, new.
4. Close findings only on observed evidence, not on assurance alone.

## Techniques

Techniques are described at proof-of-concept methodology level for
authorized lab and owned-network work.
Variants differ mainly in how much they transmit and what they prove.

### Technique matrix - discovery and classification

| Technique | Transmits? | What it proves | Best condition | Key signal in capture | Edge case |
|-----------|------------|----------------|----------------|-----------------------|-----------|
| Beacon analysis | No | Advertised security and capabilities | Any survey | RSN information element | Vendor elements can mislead parsers |
| Probe response review | No | How AP answers client searches | Busy client area | Probe responses per SSID | Directed probes reveal client history |
| Channel sweep survey | No | Full airspace inventory | Multi-floor sites | Per-channel BSSID list | Fast sweeps miss quiet APs |
| Fixed-channel capture | No | Deep view of one network | Targeted analysis | Complete frame sequence | Wrong channel width truncates data |
| Signal walk | No | Leakage and coverage shape | Perimeter review | RSSI gradient per location | Body and orientation skew readings |
| Spectrum review | No | Non-Wi-Fi interference | Troubled areas | Energy not decoded as 802.11 | Needs separate spectrum hardware |
| Client census summary | No | Device population shape | Capacity and risk review | Unique client counts per BSSID | Randomised MACs inflate counts |

### Technique matrix - authentication and encryption evaluation

| Technique | Transmits? | What it proves | Best condition | Key signal | Edge case |
|-----------|------------|----------------|---------------|------------|-----------|
| RSN parsing | No | Cipher and AKM suites offered | Every network | Pairwise and group cipher fields | Transition mode hides downgrade |
| Handshake capture (own client) | Yes, own client only | Material for offline strength test | Authorized PSK review | Four-way handshake frames | Incomplete capture wastes effort |
| PMKID observation | Minimal | Whether AP offers PMKID in first exchange | Lab or owned AP | RSN PMKID field in frame one | Not all APs expose it |
| Offline passphrase evaluation | No, offline | Passphrase resists dictionary and rules | Captured material plus permission | Crack time estimate per policy | Never run against live AP |
| SAE observation | Yes, own client only | WPA3 handshake behaviour | WPA3 test network | Commit and confirm frames | Transition mode falls back to PSK |
| EAP method inventory | No or own client | Which enterprise methods are offered | Enterprise sites | EAP type in identity exchange | Outer identity may be anonymous |
| Certificate validation check | Own client, lab | Client accepts wrong certificate or not | Lab clone only | Client behaviour on bad cert | Never harvest real credentials |
| WPS feature check | No | Whether WPS is advertised | Every network | WPS element in beacon | Push-button vs PIN differ greatly |

### Technique matrix - resilience and segmentation checks

| Technique | Transmits? | What it proves | Best condition | Key signal | Edge case |
|-----------|------------|----------------|---------------|------------|-----------|
| PMF status review | No | Management frames protected or not | Every network | MFPC and MFPR flags | Optional PMF protects only some clients |
| Lab deauth resistance test | Lab only | Client and AP honour PMF under test | Lab clone only | Protected frames ignored when spoofed | Banned on production without window |
| Association reachability test | Own client | Segmentation as experienced by a client | Agreed targets only | Reachability matrix result | Firewall rules may be time-based |
| Client isolation test | Two test clients | Peer-to-peer blocking works | Two owned clients | No traffic between test clients | Some designs allow selected services |
| Management plane check | Own client | AP admin not reachable from client VLAN | Agreed targets only | Connection refused or filtered | Out-of-band management may exist |
| Rogue impersonation detection | No | Twin of legitimate SSID exists | Survey data | Same SSID, mismatched security | Legitimate multi-vendor ESS can look similar |
| Downgrade observation | Own client, lab | Client accepts weaker network variant | Lab only | Client joins weaker clone | Modern clients warn inconsistently |

### Choosing passive versus active

| Question | If yes | If no |
|----------|--------|-------|
| Is the weakness visible in beacons alone? | Stay passive | Consider scoped active check |
| Does the check need association? | Needs test credentials and window | Stay passive |
| Could the check disturb real users? | Lab clone or defer | Proceed within window |
| Is offline analysis possible instead? | Capture own-client material, analyse offline | Document why not |
| Is the target safety-critical? | Stop and escalate | Proceed as scoped |

### Published research that changed the baseline — what each actually proved

| Research | Year / venue | What it proved | What it did NOT prove | Assessor action today |
|----------|--------------|----------------|-----------------------|-----------------------|
| Fluhrer-Mantin-Shamir + PTW vs WEP | 2001 paper; PTW 2007 | RC4 key-scheduling in WEP's IV construction leaks the key statistically; PTW recovers 104-bit keys from tens of thousands of frames | Nothing about WPA2/WPA3 | Any WEP = critical, no further proof needed |
| Beck-Tews / Ohigashi-Morii vs TKIP | 2008 / 2009 | Short-packet decryption and limited injection against TKIP/Michael in minutes-scale work | Full TKIP key recovery as a general break | TKIP offered = finding; TKIP required by a client population = isolate that population |
| WPS PIN design flaw (Viehbock; CERT VU#723755) | 2011 | PIN validation leaks half-PIN correctness; checksum digit cuts search to ~11,000 online attempts; lockouts are vendor-variable | Push-button mode has the same online math — it has a different (physical-presence) model | WPS PIN enabled = finding even if a lockout is observed; test lockout behaviour in lab, not by brute-forcing production |
| Pixie Dust vs WPS | 2014, D. Bongard | Some chipsets generate weak/ predictable nonces (E-S1/E-S2 recoverable), making the PIN recoverable offline from one exchange | All WPS implementations are Pixie-Dust vulnerable | Record chipset/firmware where known; do not claim Pixie Dust from "WPS enabled" alone |
| KRACK (Vanhoef & Piessens) | 2017, ACM CCS; CVE-2017-13077 through CVE-2017-13088 family | Replaying handshake message 3 can force nonce/key reinstallation in the 4-way, group-key, FT, and related handshakes; wpa_supplicant on Linux/Android could be forced to install an all-zero key | It does not recover the passphrase, and it is not an argument that patched WPA2 is unusable | Check firmware patch level / version evidence; in a lab, reproduction belongs on test clients only; report unpatched fleets by version, not by re-running KRACK on production users |
| PMKID disclosure (hashcat project, Steube) | 2018, hashcat forum / tool docs | Some APs return PMKID in message 1, enabling clientless offline PSK testing from the assessor's own association attempt | All APs expose PMKID — many do not, especially without PMK caching/roaming features | Always try the clientless path first in scope: it needs no victim, no deauth, and is the quietest capture |
| Dragonblood (Vanhoef & Ronen) | 2019-2020, IEEE S&P 2020; CVE-2019-9494, CVE-2019-9495, CVE-2019-9496 family, CVE-2019-13377 (Brainpool timing), CVE-2019-13456 (FreeRADIUS EAP-pwd leak) | Transition-mode and security-group downgrades; timing/cache side channels in hunting-and-pecking (and later Brainpool) PWE derivation enabling password-partitioning offline attacks; SAE commit flooding DoS at low frame rates; related flaws in EAP-pwd | A passive break of correctly implemented H2E SAE | Record HnP vs H2E, groups offered, transition vs only, and AP anti-clogging behaviour; H2E-only + WPA3-only is the closure state |
| FragAttacks (Vanhoef) | 2021, USENIX Security; design flaws CVE-2020-24588 (A-MSDU flag unauthenticated), CVE-2020-24587 (mixed-key fragment reassembly), CVE-2020-24586 (fragment cache not cleared), plus implementation CVEs CVE-2020-26139 to -26147 family | Aggregation/fragmentation design flaws present since 1997 affect WEP through WPA3; every tested device had at least one flaw; practical impact usually needs a victim interaction or a hotspot/rogue position and yields packet injection / exfiltration in specific conditions | That WPA3 encryption is generally decryptable, or that every device is remotely exploitable from the internet | Patch-level finding class: inventory firmware, confirm vendor FragAttacks fixes, note mitigations (disable fragmentation / pairwise rekey workarounds are partial and vendor-specific) |
| SAE H2E downgrade / hostapd advisories | 2022-2024, w1.fi advisories | Early H2E fixes left residual timing differences in some crypto-library paths; implementations needed further constant-time work | H2E as a design is unsound | Prefer current hostapd/wpa_supplicant and vendor firmware; record SAE implementation versions in enterprise/lab reproductions |

Proven-in-the-wild vs lab-only — state which in every finding:
KRACK, PMKID/handshake capture with offline guessing, WPS PIN online
guessing, and rogue-AP credential capture are all documented in real
incident and tooling practice. Dragonblood side channels and
FragAttacks injection chains are rigorously demonstrated research
with public test tooling, but their field exploitation is far less
commonly documented; report them as patch/configuration exposure
with the research conditions named, not as "actively exploited on
this site" without site evidence.

### Capture methodology — getting evidence that survives re-examination

| Decision | Options | Rule |
|----------|---------|------|
| Sweep vs lock | Channel-hopping sweep for inventory; fixed-channel lock for a handshake/SAE/EAP sequence | Never judge a handshake "absent" from a hopping capture — hopping misses frames by design; lock, with correct width, before concluding |
| Capture format | pcapng with radiotap preserved | Radiotap carries channel, rate, and RSSI; stripping it destroys location and channel evidence |
| Completeness check (PSK) | Verify the capture can actually be tested offline (sufficient handshake messages with matching replay counters / a PMKID line) before leaving site | A capture that looks like a handshake in a frame list but fails the offline-tool parse is not evidence of passphrase strength either way |
| Completeness check (SAE) | Record commit + confirm for the test client, the group negotiated, and H2E status code / RSNXE advertisement | SAE evidence is about mode and downgrade, not about an offline oracle |
| Completeness check (enterprise) | Record full EAP exchange for the test supplicant: identity, method negotiation, server certificate presented, inner method outcome | Outer identity alone proves leakage, not credential capture; do not conflate them |
| Filtering discipline | Capture broad in the lab, BSSID-filtered on a shared site; document the filter used | Unfiltered neighbour captures create legal and trust exposure; filtered captures must state the filter so absence claims are scoped |
| Time discipline | Sync capture clock, log timezone, correlate with controller/RADIUS/DHCP timestamps | A five-minute clock skew can make a rogue look legitimate and vice versa in log correlation |
| Conversion discipline | Convert with hcxtools-class tooling (hcxpcapngtool to hashcat 22000 format for PSK material) and record tool + version | Legacy formats/modes (2500/hccapx, 16800) are superseded by 22000 for combined PMKID+EAPOL; mixing them silently drops captures |

Documented tool behaviour to rely on (and to verify per version):
hcxdumptool elicits PMKIDs and handshakes by interacting with APs
within its filter list and writes pcapng — its flags and attack modes
have changed materially between major versions, so the lab run must
pin the version. hashcat mode 22000 is the current unified
WPA-PBKDF2-PMKID+EAPOL mode; mode 22001 skips PBKDF2 when the PMK is
already known. airodump-ng sweeps or locks and writes captures;
aireplay-ng replay/deauth functions are active transmission and are
lab/window-only in this skill. None of these behaviours makes a
technique authorized — scope does.

### Management-frame realities (802.11w / PMF) in depth

| PMF state (RSN capabilities) | MFPC / MFPR reading | What is protected | What still works against the network |
|------------------------------|---------------------|-------------------|--------------------------------------|
| Absent / disabled | MFPC=0, MFPR=0 | Nothing at management layer | Spoofed deauth/disassoc disruption and handshake-forcing; beacon/probe spoofing (beacons are not protected by classic 802.11w) |
| Capable / optional | MFPC=1, MFPR=0 | Deauth/disassoc/action frames for clients that negotiated PMF (BIP for broadcast, CCMP for unicast management) | Clients that did not negotiate PMF remain spoofable on the same BSS — a mixed estate has a mixed verdict, per client |
| Required | MFPC=1, MFPR=1 | All associated clients must negotiate PMF or fail association | Legacy clients that cannot do PMF are excluded (by design); initial association-phase frames before key establishment still have limits — PMF is not whole-management-plane authentication |
| WPA3-only / 6 GHz | Required by specification | As above, for every client | Transition-mode SSIDs elsewhere on the same ESS can still offer the unprotected path |

Notes that prevent false claims:
- PMF protects robust management frames after key establishment; it
  does not encrypt beacons and does not authenticate an AP before
  association. "PMF required, therefore evil twin is impossible" is
  false — PMF raises the cost of disruption-assisted twins, it does
  not bind SSID to identity. Enterprise cert validation and SAE do
  that job, each in its own architecture.
- Security Association teardown, SA Query, and BIP key (IGTK)
  handling are implementation surfaces; a client that claims PMF but
  mishandles IGTK is a lab finding to demonstrate on test clients,
  not a beacon-reading inference.
- Beacon protection (802.11be / Wi-Fi 7 era, BIGTK) is a newer,
  separate mechanism; do not report it as present from PMF flags.

### Client-side attack scoping — what may be tested, and how it is bounded

| Client behaviour | Observation method (passive first) | Active lab check (own/test clients only) | Finding shape |
|-------------------|------------------------------------|------------------------------------------|---------------|
| Directed probing for remembered SSIDs | Summarize probe names seen; do not publish personal SSID lists in reports | Test client probes for a lab SSID; check whether it answers/joins a lab twin of that SSID | Privacy + join-behaviour finding scoped to the client population observed |
| Auto-join of open twins | Note saved-network behaviour from test devices configured as users configure them | Lab twin of an open SSID the test client remembers; record join, portal behaviour, and whether traffic is sent before any portal login | Client will join an unauthenticated twin — path is AiTM on that client's traffic (ATT&CK T1557.004) |
| Karma-style probe answering | n/a passive (the answering is the transmission) | Lab only, explicit scope line: rogue answers probes for multiple SSIDs | High collateral in shared airspace; absence of this scope line means this variant is not performed, full stop |
| Downgrade joining (enterprise/PSK) | Compare production RSN offer vs what the test client accepts in the lab | Lab twin offering a weaker variant (WPA2 for a WPA3 client, PAP/GTC inner for an enterprise client); record accept/refuse per OS/profile | Per-population verdict; one OS accepting says nothing about another |
| MAC randomization quality | Observe whether addresses rotate per SSID / per connection / on a timer, and whether probe identifiers defeat rotation | Reconnect test client repeatedly in the lab and diff identifiers | Tracking-resistance verdict; enterprise SSIDs often intentionally use the real MAC for NAC — that is a design trade-off to name, not automatically a flaw |
| Certificate prompt behaviour | Review managed profile policy | Lab rogue RADIUS with wrong cert; record fail-closed vs user-approvable prompt per population | The enterprise branch's central finding; see enterprise methodology for depth |

### Rogue AP taxonomy — same words, different findings

| Class | Definition used in reports | Evidence that separates it | Priority |
|-------|----------------------------|----------------------------|----------|
| Wired rogue | Unknown AP bridged/router-connected to the managed wired network | Switch-port / DHCP / ARP correlation plus RF observation | Highest — it is a network breach with a radio attached |
| Wireless-only impersonator (evil twin) | Transmits a managed SSID, not on the managed wired network (or wired state unknown) | Same SSID, foreign BSSID, mismatched RSN/channel/location; ATT&CK T1557.004, and T1200 (Hardware Additions) when a device was added | High — credential/AiTM path even without wired connection |
| Benign forgotten AP | Owned AP left live after decommission, lab AP left transmitting, printer/IoT AP-mode left on | Owner confirms asset; configuration is stale, not hostile | High until unplugged — opportunity does not care about intent (see walkthrough) |
| Neighbour / tenant AP | Another organisation's legitimate AP in shared airspace | No wired correlation, stable identity, plausible tenancy | Informational — record and filter; never pursue |
| Personal hotspot / tethering | Phone/laptop hotspot, often a person's name or a saved SSID | Intermittent, mobile signal pattern, no wired correlation | Policy matter, not an incident, unless it bridges to the managed network |
| Soft AP on a managed client | A managed laptop/phone itself offering an AP (mobile hotspot, Wi-Fi Direct, legacy hosted-network) | BSSID correlates to a known client MAC family; appears when the client is present | Medium — it can bridge managed and unmanaged worlds on one device |
| Mesh/repeater orphan | Extender or mesh node still broadcasting a managed SSID with weaker settings | RSN mismatch vs the main ESS on the same SSID | Medium-high — weakest-variant problem with an owned device |

### Wireless IDS / detection — what good looks like, so assessments can judge it

| Detection capability | Signal it uses | Tooling class (behaviour, not endorsement) | Blind spot to probe |
|----------------------|----------------|--------------------------------------------|-----------------|
| Rogue/twin alerting | Managed SSID from an unregistered BSSID; RSN mismatch on a known SSID; sudden signal-location change | Controller-native WIDS/WIPS; Kismet-class passive WIDS with alerts such as APSPOOF, CRYPTODROP, DEAUTHFLOOD | Sensors only on some channels/floors miss rogues elsewhere; ask for sensor coverage map, not just "WIDS enabled" |
| Deauth/disassoc flood detection | Rate thresholds per BSSID/client (for example tens of frames per minute sustained) | WIDS fed to SIEM with per-BSSID counting | PMF-required BSSes should show attempts failing — detection should distinguish attempted vs effective disruption |
| Wired-side rogue correlation | New MAC/DHCP fingerprint on access ports correlated with RF sightings | NAC / switch telemetry joined to WIDS events | RF-only or wired-only detection alone leaves the wired-rogue question open |
| Client-side anomaly | Managed client associating to a foreign BSSID of its home SSID; EAP failure spikes | RADIUS + controller logs | BYOD clients are usually invisible here — state the population covered |
| Containment (WIPS active) | System transmits deauth/containment toward rogues | Vendor WIPS containment feature | Containment is itself active transmission with legal/neighbour risk; many sites disable it deliberately — disabled containment with good alerting is not automatically a flaw |

Kismet-class behaviour (documented): a passive detector that never
transmits, builds AP/client/probe inventories over time, and raises
named alerts for deauth floods, AP spoofing, and crypto downgrades.
Its value in an assessment is longitudinal — a one-hour snapshot
cannot support "no rogue exists" claims, and neither can the
assessor's own one-hour survey. Match the claim to the observation
window, in both directions.

### Chaining — how small wireless findings combine (report the chain, not just the rows)

| Chain | Steps | Why the chain outranks its parts |
|-------|-------|----------------------------------|
| Perimeter leakage -> offline PSK | Strong signal beyond the building + handshake/PMKID capture from public space + weak passphrase cracked offline | No step needs entry to the building; segmentation after joining is the only remaining control |
| PMF absent -> twin -> credential harvest | Spoofed deauth moves a test client, twin with matching SSID receives it, enterprise client without cert validation sends inner credential to rogue RADIUS | Each control (PMF, cert validation) breaks the chain at a different link; report which links held on which population |
| Legacy SSID -> flat segment | Forgotten TKIP/PSK AP still wired + weak/unchanged PSK + no segmentation from corporate segment | The hardened main SSID is irrelevant; the chain enters through the weakest BSS |
| Probe leakage -> targeted twin | Directed probes reveal a home/branch SSID, twin of that SSID is stood up in the lab, test client auto-joins | Shows client behaviour, not AP configuration, as the entry point |
| Guest -> management plane | Guest client reaches AP/controller management addresses left on a client-reachable VLAN | Wireless was only the door; the finding is a management-plane exposure |

### Passpoint / Hotspot 2.0 and carrier offload — the hybrid case

| Element | What changes vs a normal enterprise SSID | Assessment consequence |
|---------|------------------------------------------|------------------------|
| Discovery | ANQP (802.11u GAS) queries before association advertise roaming consortium, venue, and authentication options; the SSID alone tells less of the story | Inventory must record ANQP/roaming-consortium data where Passpoint is present, not only RSN |
| Authentication | Often EAP-SIM/AKA (carrier credentials), EAP-TLS, or TTLS, selected by client profile/policy rather than by a user typing a password | Credential-capture methodology for password methods does not transfer to SIM/AKA populations — classify the population first |
| Profile trust | The Passpoint profile (installed by carrier, venue, or MDM) carries the CA/name policy | Same rule as enterprise: the profile is the control; a Passpoint label is not validation |
| OWE on open Passpoint-adjacent SSIDs | Some venues pair an open/OWE onboarding SSID with the Passpoint SSID | Treat the onboarding SSID as its own BSS with its own verdict; do not let the strong SSID's verdict cover it |

### Adversary grounding

Public adversary behaviour, stated only where public sources support
it. MITRE ATT&CK is the anchor vocabulary:

- Evil Twin is its own ATT&CK sub-technique: T1557.004
  (Adversary-in-the-Middle: Evil Twin), under Credential Access and
  Collection. ATT&CK describes adversaries hosting a seemingly
  genuine AP reusing a legitimate SSID, using stronger signal or
  blocking access to the legitimate AP to coerce connection,
  answering probe requests from preferred-network lists, deploying
  tooling such as the Wi-Fi Pineapple for ease and range, using
  captive-portal pages to capture credentials, and using custom
  certificates to attempt interception. Detection guidance in
  ATT&CK centres on spotting the same SSID from unexpected
  BSSIDs/MACs, stronger-than-expected signal, and inconsistent
  encryption settings; mitigations named are wireless intrusion
  prevention and user training.
- Adjacent ATT&CK techniques that complete the wireless chain:
  T1040 (Network Sniffing) for passive capture of traffic and
  handshakes; T1110 (Brute Force) for the offline/online guessing
  phase against recovered material — offline cracking itself is
  better described in findings as credential-access preparation
  than forced into a single technique; T1200 (Hardware Additions)
  for a physically planted rogue device; T1498 (Network Denial of
  Service) for deauth flooding when disruption is the goal rather
  than the means; T1557 (parent AiTM) for the relay position once a
  client is on the twin.
- Group attribution honesty: ATT&CK links the parent AiTM technique
  (T1557) to several named groups for AiTM behaviour generally
  (for example APT28 / G0007 is listed among groups using T1557
  family techniques). That does NOT establish that any named group
  ran an evil twin against a given site, and this file makes no
  such claim. Wireless-specific, publicly documented practice is
  dominated by red-team, criminal hotspot, and opportunistic
  credential-harvest activity as described in vendor and CERT
  reporting — assessors should ground a site's threat model in
  proximity (who is physically in range: shared buildings, car
  parks, conferences, transport hubs) rather than in named-group
  theatre.
- Proven-in-the-wild summary: handshake/PMKID capture plus offline
  guessing, WPS PIN abuse, open/evil-twin hotspot credential and
  session theft, and rogue APs as initial access in shared-tenant
  buildings are all repeatedly documented in practitioner and
  incident literature (HackTricks wireless chapter as a practitioner
  index; DEF CON Wireless Village rogue-hunting talks as survey
  practice). KRACK/FragAttacks/Dragonblood are primarily research-
  demonstrated with public test tools; treat their wild use as
  unproven for a specific site unless site telemetry shows it.

## Tooling

Tooling is described by role and concept.
Use distribution packages from your own assessment platform; this skill
does not depend on any local file path.

### Terminal and operating system basics

- A Linux assessment platform is the norm, physical or virtual with
  USB passthrough for the adapter.
- Terminal utilities for interface state: interface listing, link
  state, driver and chipset identification.
- Privilege separation: capture as a privileged user only where the
  driver requires it, analyse as a normal user.
- Scripting for repeatability: survey commands and capture naming
  scripted in advance, not improvised on site.
- Time synchronisation before capture; unsynchronised clocks destroy
  correlation with controller and RADIUS logs.

### Wireless adapter concepts

| Property | Why it matters |
|----------|----------------|
| Monitor mode support | Capture frames not addressed to you |
| Chipset and driver maturity | Stability across channels and widths |
| Band coverage | 2.4 only adapters miss half the modern estate |
| Channel width support | 40 and 80 MHz channels need matching capture width |
| Antenna connector | External antenna helps directional and perimeter work |
| Second adapter | One sweeps while one stays locked on a target channel |

### Capture and analysis - Wireshark concepts

- Capture filters versus display filters: decide what to store, then
  decide what to view; they are different decisions.
- Radiotap headers carry signal, channel, and rate metadata; preserve
  them, they are evidence.
- Display filters by BSSID keep in-scope analysis clean when the
  airspace is shared with neighbours.
- Management, control, and data frame separation is the first triage
  step in any capture.
- Decryption for your own test network, with credentials you were
  given, turns an encrypted capture into a segmentation proof.
- Export only the frames a finding needs; whole raw captures rarely
  belong in a report appendix.

### aircrack-ng suite concepts

The suite is a set of single-purpose tools commonly used together:

| Concept | Role in assessment |
|---------|--------------------|
| Interface mode manager | Places adapter into monitor mode cleanly |
| Capture tool | Sweeps or locks channels and writes capture files |
| Analysis tool | Summarises networks, clients, and handshake presence |
| Offline key evaluation tool | Tests passphrase candidates against captured material |
| Replay concepts | Lab-only study of frame handling, never production disruption |

### Survey, WIDS, and offline-evaluation tooling concepts (expanded)

| Role | Documented behaviour to rely on | Assessment use | Caution |
|------|---------------------------------|----------------|---------|
| Kismet-class detector | Passive, non-transmitting detector/IDS; long-duration AP/client/probe logging; named alerts for deauth flood, AP spoof, crypto downgrade | Longitudinal inventory, rogue hunting, detection-capability review | One sensor sees only the channels/areas it dwells on; coverage is a claim to verify |
| hcxdumptool / hcxtools family | Interacts with in-filter APs to elicit PMKID/handshake material, writes pcapng; hcxpcapngtool converts to hashcat 22000 | Clientless PMKID path and unified conversion | Version-sensitive flags/modes; filter list is mandatory discipline on shared sites |
| hashcat (offline) | Mode 22000 = WPA-PBKDF2-PMKID+EAPOL (current unified); 22001 = PMK-known variant; legacy 16800/2500 superseded | Measured offline evaluation: state wordlist/rules class, hardware class, rate, duration | A rate without a policy context is not a verdict; long random passphrases are expected to resist — report that as a pass when measured |
| hostapd / wpa_supplicant (w1.fi) | Reference AP/supplicant implementations; configuration exposes SAE/H2E (`sae_pwe` 0=HnP, 1=H2E-only, 2=both), PMF (`ieee80211w` 0/1/2), groups, and AKM selection directly | Lab clones that vary exactly one variable (H2E on/off, PMF required/optional, transition on/off) | Lab results transfer to production only at the level of client behaviour and protocol logic, not vendor firmware quality |
| Wi-Fi Pineapple-class platform | Portable twin/Karma-style platform cited by ATT&CK under T1557.004 | Lab demonstration of probe-answering and portal behaviour where explicitly scoped | Its ease is the point of the demonstration and the reason it stays lab-only |
| Spectrum analyser (Wi-Spy / vendor class) | Shows RF energy that is not decodable 802.11: jamming, non-Wi-Fi interference, radar/DFS events | Separates interference findings from attack findings | A protocol capture alone cannot prove jamming; do not claim it without spectrum evidence |

### Lab kit

| Item | Purpose |
|------|---------|
| Spare access point, current firmware | Clone production design safely |
| Spare access point, old firmware | Show legacy behaviour clients still meet |
| Two test clients, different vendors | Client behaviour varies more than AP behaviour |
| Dedicated test phone | Probe and joining behaviour observation |
| RF-quiet space or shielded enclosure | Repeatable results without neighbours |
| Labelled cables and power | Boring, and the difference between calm and chaos |

## Evidence & reporting

Reporting follows one chain for every finding:
Evidence -> Finding -> Path.
Evidence is what was captured or observed.
Finding is what it means for this network.
Path is how an attacker or a failure would move from that evidence to
impact, and how the owner closes it.

### Evidence standards

| Item | Standard |
|------|----------|
| Capture files | Named by site, date, band, channel, and target BSSID |
| Screenshots | Include clock, interface, and filter visibly |
| Notes | Timestamped, factual, no speculation mixed into observation |
| Inventory | One row per BSSID, no merged or guessed rows |
| Signal readings | Location noted per reading, device orientation noted |
| Configuration exports | Source and export time recorded |
| Test credentials | Recorded as provided-for-test, never real user passwords |

### Finding template

- ID and short title.
- Affected SSIDs and BSSIDs.
- Evidence references: capture file, frame range, timestamp.
- Plain-language explanation of the weakness.
- Path: who could exploit it, from where, with what effort.
- Business relevance: data, systems, or people reachable.
- Severity with reasoning, not just a label.
- Remediation steps an administrator can apply.
- Retest method: exactly what observation would close the finding.

### Example finding shapes

| Finding | Typical evidence | Typical path | Typical fix |
|---------|------------------|--------------|-------------|
| Shared passphrase unchanged for years | Interview plus offline evaluation | Former staff or visitors retain access | Rotate, move to per-user or enterprise auth |
| WPA2 transition mode on WPA3 network | Beacon RSN fields | Downgrade to weaker handshake | WPA3-only for capable estate, separate legacy SSID |
| PMF not required | Beacon capability flags | Disruption and spoofing of management frames | Require PMF where clients support it |
| Guest reaches corporate segment | Reachability matrix | Guest device becomes internal foothold | Firewall and VLAN correction |
| WPS PIN enabled | Beacon WPS element | Slow online guessing against PIN design | Disable WPS entirely |
| Legacy cipher still offered | Beacon cipher list | Weakest client defines floor for all | Remove TKIP and WPA1 support |
| AP management on client VLAN | Reachability test | Client attacks controller or AP admin | Dedicated management network |
| Strong signal beyond perimeter | Signal walk readings | Parking-area attacker in range of handshakes | Power tuning, placement, antenna choice |

### Severity reasoning

- High: unauthenticated or guest position reaches sensitive internal systems, or network credentials are feasibly recoverable.
- Medium: weakness needs proximity plus meaningful effort, or exposes a limited segment.
- Low: hardening gap with compensating controls present and verified.
- Informational: observation worth recording, no current path to impact. Proximity never dismisses a finding: car parks and shared buildings are in range of someone.

### Worked finding — transition-mode downgrade, written correctly

- Evidence: beacon/RSN parse for the in-scope SSID shows both PSK and
  SAE AKMs offered (transition mode), MFPR=0; in the lab, a test
  client configured for that SSID completes a WPA2 4-way handshake
  against a lab twin offering only PSK, and the resulting capture is
  accepted by the offline evaluation tool (parse-verified, no
  passphrase recovered in the test window).
- Finding: the WPA3 deployment does not deliver SAE's offline-
  dictionary resistance to clients that can be steered to the PSK
  path; passphrase strength, not SAE, is the effective control for
  those clients until transition mode is removed.
- Path: an attacker in range captures PSK material from a steered
  or naturally WPA2-associated client and guesses offline without
  further interaction with the site.
- What this finding does NOT claim: that SAE/H2E was broken, that
  any production passphrase was recovered, or that WPA3-only clients
  on a WPA3-only SSID share the exposure. Each of those would need
  its own evidence.
- Retest: RSN parse showing SAE-only + H2E, MFPR=1, and the same lab
  client refusing the PSK-only twin.

### Evidence pitfalls specific to wireless

| Pitfall | Why it misleads | Correct handling |
|---------|-----------------|------------------|
| SSID-only screenshots | Hide BSSID, channel, RSN, and PMF — the actual findings | Capture-frame references with the RSN element visible |
| Signal strength without position | -40 dBm means nothing without where the receiver stood | Position + orientation + adapter recorded per reading |
| "Handshake captured" without parse proof | Frame lists can look complete while replay counters/nonces make the set untestable | Offline-tool parse verification recorded before leaving site |
| Controller inventory as observation | Controllers report what they manage, not what is on air | Label claimed vs observed; the rogue is by definition not in the controller list |
| Single-pass absence claims | Quiet, DFS, and intermittent BSSes are missed by design of a single sweep | State windows, dwell, and repetitions behind every absence claim |

## Defence notes

Assessment exists to make the network stronger.
These notes are the defensive counterpart to every technique above.

- Prefer WPA3 where the client estate supports it; isolate genuinely
  legacy devices on their own SSID and segment instead of weakening
  the main network for them.
- Require Protected Management Frames on networks whose clients
  support it; track the exceptions explicitly.
- Move from shared passphrases to per-user or enterprise authentication
  as organisations grow; a shared secret shared forever is not a control.
- For enterprise Wi-Fi, enforce server certificate validation on clients
  through managed profiles; user-clicked trust prompts are not validation.
- Segment by purpose: corporate, guest, IoT, voice, and management
  traffic each in its own network with firewall rules between them.
- Enable client isolation on guest and IoT networks.
- Disable WPS, legacy ciphers, and unused SSIDs and radios.
- Tune transmit power and access point placement to the intended area;
  more power is rarely more security or more performance.
- Centralise logs: controller, RADIUS, DHCP, and firewall logs together
  make wireless incidents investigable.
- Monitor for rogues and impersonation continuously, not once a year;
  alert on same-SSID different-security and on wired rogues especially.
- Rotate shared passphrases on staff changes and after any assessment
  in which the passphrase was handled by additional people.
- Patch access point and controller firmware on a schedule and record
  versions in the inventory.
- Test backups of controller configuration; wireless outages are often
  configuration accidents, not attacks.

### Defence by generation — migration decisions, stated plainly

| Starting point | Destination that actually improves security | Anti-pattern to call out |
|----------------|---------------------------------------------|--------------------------|
| WEP or WPA/TKIP anywhere | Remove the BSS; replace hardware that cannot do AES-CCMP at minimum | "Isolating" a WEP BSS on the same wired segment and calling it contained without wired-side proof |
| WPA2-PSK, weak/shared passphrase | Rotate to a long random passphrase as an immediate step; plan per-user/enterprise or WPA3-SAE for the durable fix | Rotating one weak human phrase for another and closing the finding on the rotation alone |
| WPA2/WPA3 transition, estate is actually WPA3-capable | WPA3-only per SSID, H2E required, PMF required; park genuinely legacy devices on a separate, segmented legacy SSID | Leaving transition mode on indefinitely "just in case" — transition is a migration tool with an end date, not a steady state |
| WPA2-Enterprise, PEAP with loose validation | Strict validation enforced by managed profile first; EAP-TLS migration as the structural fix | Announcing "WPA3-Enterprise" while leaving the same unvalidated PEAP profile in place — the label changed, the harvest did not |
| Open guest | OWE-only where clients support it, otherwise OWE transition with a dated plan; portal on a segmented segment either way | Treating a portal's terms-and-conditions page as a security control |
| Flat wireless segment | Per-purpose SSID/VLAN segmentation with firewall rules tested from a wireless client, not assumed from a diagram | VLANs drawn on a diagram that no reachability test has ever verified |

### Survey and assessment methodology — quality bar

| Practice | Minimum for a defensible result |
|----------|---------------------------------|
| Route design | Walk every area where clients work, plus perimeter and car-park positions for leakage; record the route |
| Repetition | At least two passes at different times for any "complete inventory" or "no rogue" claim; state both windows |
| Band completeness | 2.4, 5, and 6 GHz where the estate or the adapter supports them; state explicitly any band not covered and why |
| Evidence linkage | Every inventory row links to a capture file and timestamp range; rows from controller exports are labelled as claimed, not observed, until seen on air |
| Negative claims | "Not observed in N windows totalling T minutes per area with dwell D" — never a bare "does not exist" (absence needs the observation effort stated) |
| Client population | Sample each OS/management population present; AP-side excellence does not predict client-side behaviour |
| Retest comparability | Same route, same adapter class, same dwell, same filters; diffs are only meaningful when the method is held constant |

## Common mistakes

| Mistake | Why it hurts | Better practice |
|---------|--------------|-----------------|
| Starting capture before scope is signed | Legal and professional exposure | Authorization record first, always |
| Scanning everything in a shared building | Neighbour traffic captured, trust lost | Filter and document by BSSID |
| Reporting an SSID name as a network | One SSID can be many BSSIDs and sites | Report per BSSID and location |
| Calling a network WPA3 without reading RSN | Transition mode misreported as strong | Parse the actual suites offered |
| Judging passphrase strength by length alone | Long predictable phrases fall fast | Offline evaluation with realistic rules |
| Testing with a real user's device | Privacy breach and user harm | Test clients only |
| Deauthenticating production to force a handshake | Disrupts users, often unauthorised | Own-client reconnect or lab clone |
| Keeping captures forever on a laptop | Growing sensitive data store | Retention and deletion as agreed |
| Ignoring the 2.4 GHz band | Legacy and IoT estates live there | Survey every band the estate uses |
| Ignoring client behaviour | AP-only view misses half the risk | Include probe and joining behaviour |
| Writing findings without evidence IDs | Unverifiable, unrepeatable report | Evidence -> Finding -> Path, always |
| Promising a retest date without the route | Different survey, incomparable results | Record route, channels, and settings |
| Treating signal strength as coverage truth | One adapter, one orientation lies | Multiple positions, noted method |
| Confusing interference with attack | Wrong remediation, wasted effort | Spectrum and timing analysis first |

## Self-check

Every named technique in this file is real and sourceable; nothing is invented for length.

Before closing the engagement, confirm every item:

- [ ] Authorization record completed and stored before any active step.
- [ ] Scope lists SSIDs, BSSIDs, site areas, window, and stop contact.
- [ ] Out-of-scope networks were filtered and not pursued.
- [ ] Equipment and monitor mode were validated in a lab first.
- [ ] Passive reconnaissance completed before any active check.
- [ ] Every observed BSSID appears once in the inventory.
- [ ] Observed state was compared against the expected-state table.
- [ ] Authentication and cipher classification read from captures, not
      from SSID names or client recollection.
- [ ] PMF status recorded per network as required, optional, or absent.
- [ ] Active checks used test clients and test credentials only.
- [ ] No disruption was caused to production users, or any incident was
      stopped, recorded, and escalated immediately.
- [ ] Offline evaluation, if any, used captured material with explicit
      permission and was never run against a live access point.
- [ ] Segmentation results recorded as a reachability matrix.
- [ ] Rogue and anomaly items each have a disposition.
- [ ] Every finding follows Evidence -> Finding -> Path.
- [ ] Every finding has a retest method that would close it.
- [ ] Captures are stored encrypted and scheduled for deletion on the
      agreed date.
- [ ] Defence notes and remediation are specific enough for an
      administrator to apply without guessing.
- [ ] The report distinguishes observed fact from assessor opinion.

- [ ] Generation and mode recorded per BSS from RSN (transition vs only, HnP vs H2E, PMF state), not from labels.
- [ ] PMKID path attempted in scope before any client-involving capture, and its result (exposed / not exposed) recorded.
- [ ] Research-class findings (KRACK / Dragonblood / FragAttacks) stated as patch/mode exposure with conditions, not as site exploitation without site evidence.
- [ ] Regulatory domain, bands, channels, widths, and dwell times recorded for every survey claim.
- [ ] Rogue items classified by the taxonomy in Techniques (wired, twin, benign forgotten, neighbour, hotspot, soft AP, mesh orphan).

## Sources & references

Authoritative and primary sources the expanded content is anchored to:

- IEEE 802.11 family and amendments as the standards basis: 802.11i (RSN/WPA2), 802.11w (Protected Management Frames), 802.11r (Fast Transition), IEEE 802.11-2020 (SAE Hash-to-Element definition).
- Wi-Fi Alliance: WPA3 Specification (v3.x series; WPA3-Personal Only vs Transition modes, PMF requirements, 6 GHz rules, 192-bit Enterprise suite) and Wi-Fi CERTIFIED Enhanced Open Technology Overview (2018).
- IETF RFC 8110 (Opportunistic Wireless Encryption / OWE), RFC 7664 (Dragonfly PAKE, the SAE design family), RFC 2865 (RADIUS, for the enterprise architecture contrast).
- Vanhoef & Piessens, "Key Reinstallation Attacks: Forcing Nonce Reuse in WPA2", ACM CCS 2017 — KRACK; CVE-2017-13077 to CVE-2017-13088; CERT VU#228519.
- Vanhoef & Ronen, "Dragonblood: Analyzing the Dragonfly Handshake of WPA3 and EAP-pwd", IEEE Symposium on Security and Privacy 2020, and the Dragonblood project page — CVE-2019-9494 / -9495 / -9496 family, CVE-2019-13377, CVE-2019-13456; CERT VU#871675.
- Vanhoef, "Fragment and Forge: Breaking Wi-Fi Through Frame Aggregation and Fragmentation", USENIX Security 2021 (FragAttacks) — CVE-2020-24586, CVE-2020-24587, CVE-2020-24588 and implementation CVE family.
- Fluhrer, Mantin & Shamir (2001) on RC4 key scheduling in WEP; Tews, Weinmann & Pyshkin (PTW, 2007); Beck & Tews (2008) and Ohigashi & Morii (2009) on TKIP.
- CERT/CC VU#723755 (WPS PIN design) and Viehbock (2011) on the split-PIN validation flaw; Bongard (2014) on Pixie Dust.
- hashcat project documentation and 2018 PMKID disclosure (Steube): PMKID derivation, hcxdumptool/hcxtools behaviour, hashcat modes 22000/22001 (superseding 16800/2500).
- w1.fi hostapd and wpa_supplicant documentation and security advisories, including SAE/H2E configuration (`sae_pwe`, `ieee80211w`) and the 2019-2024 SAE advisories.
- aircrack-ng suite documentation (airmon-ng, airodump-ng, aireplay-ng, aircrack-ng roles and monitor-mode behaviour).
- MITRE ATT&CK: T1557.004 (Evil Twin), T1557 (Adversary-in-the-Middle), T1040 (Network Sniffing), T1110 (Brute Force), T1200 (Hardware Additions), T1498 (Network Denial of Service).
- HackTricks, "Pentesting WiFi" — practitioner index for PMKID, handshake, WPS, and enterprise capture workflows, cross-checked against the primary sources above.
- DEF CON Wireless Village materials, including rogue-AP hunting talks (DEF CON 27, hunting stationary and mobile rogue APs) — survey and fox-hunting practice.
- Cisco and Cisco Meraki WPA3 deployment/configuration guides — vendor statements of WPA3, H2E, 6 GHz, and PMF requirements, used for deployment practice and cross-checked against the WPA3 Specification.
- Regulatory references: FCC Part 15 (including 47 CFR 15.407 for U-NII) and ETSI EN 300 328 / EN 301 893 families; 6 GHz LPI / standard-power AFC framework as described in FCC rules and vendor deployment guides.
- Kismet documentation — passive detector and wireless IDS behaviour and alert classes.

- Verified entry points: KRACK Attacks https://www.krackattacks.com/ · Dragonblood
  https://dragonblood.mathyvanhoef.com/ · FragAttacks https://www.fragattacks.com/ · CERT/CC
  VU#228519, WPA2 key reinstallation (KRACK) https://www.kb.cert.org/vuls/id/228519 · Wi-Fi
  Alliance, Wi-Fi CERTIFIED WPA3 Technology Overview
  https://www.wi-fi.org/system/files/Wi-Fi_CERTIFIED_WPA3_Technology_Overview_202101.pdf · RFC 8110:
  Opportunistic Wireless Encryption https://www.rfc-editor.org/info/rfc8110/ · RFC 7664: Dragonfly
  Key Exchange https://www.rfc-editor.org/info/rfc7664/ · hashcat https://hashcat.net/hashcat/ ·
  hcxtools (ZerBea) https://github.com/ZerBea/hcxtools · Aircrack-ng https://www.aircrack-ng.org/ ·
  hostapd (w1.fi) https://w1.fi/hostapd/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-wifi - wireless attack orchestrator (commands, not radio).

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_wifi.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py wifi --help
```

Sinopsis: `usage: offensive_wifi [-h] [--mode {recon,wpa2,pmkid,wps,enterprise}] [--iface IFACE] [--bssid BSSID] [--channel CHANNEL] [--essid ESSID] [--list] [--run] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py wifi --mode 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py wifi --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--mode {recon,wpa2,pmkid,wps,enterprise}` | — |
| `--iface IFACE` | — |
| `--bssid BSSID` | — |
| `--channel CHANNEL` | — |
| `--essid ESSID` | — |
| `--list` | hanya cek adapter + tools |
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
