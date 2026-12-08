---
name: offensive-wifi
description: Authorized 802.11 Wi-Fi security assessment entrypoint covering scoping, reconnaissance, capture, and encryption evaluation for lab and owned networks when a structured wireless review is required.
---

# Wi-Fi Security Overview
Entrypoint for authorized 802.11 assessment: scope first, observe passively, evaluate encryption and configuration, and report with evidence.

## Overview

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

Record target, scope, and permission in writing BEFORE any active step.
Passive listening also needs authorization in most jurisdictions and in
every professional engagement, because captures can contain traffic and
identifiers belonging to third parties.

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

The workflow is numbered and sequential.
Do not skip phases; later phases depend on the records of earlier ones.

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
