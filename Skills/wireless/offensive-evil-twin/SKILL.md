---
name: offensive-evil-twin
description: Authorized evil twin, KARMA and Mana testing for Wi-Fi networks you own or are contracted to assess, including captive portal proof with tester-owned credentials only.
---

# Evil Twin Attacks
Clone a legitimate access point to prove whether clients, portals, and enterprise authentication can be lured onto an attacker-controlled network in a lab or authorized engagement.

## Overview
An evil twin is an access point that impersonates a legitimate network by SSID, and often by BSSID, channel, security type, and captive portal appearance. The client, not the infrastructure, makes the fatal decision: which network to trust, which certificate to accept, and which portal to type credentials into.

This skill covers the authorized-testing methodology for that decision chain. It treats the evil twin not as a single trick but as a system:

- Discovery: what networks exist, who trusts them, and how they roam.
- Impersonation: how faithfully the twin must match the original.
- Attraction: probe responses, KARMA, Mana, and signal dominance.
- Interception position: association, DHCP, DNS, and gateway control.
- Proof: captive portal capture and enterprise credential challenge handling, strictly with tester-owned test accounts and devices.
- Detection: what the defender saw, or failed to see, while it happened.

Three classic attraction mechanisms dominate the field:

- Plain evil twin: same SSID, stronger or closer signal, open or mismatched security. Works against open networks and poorly profiled clients. Modern clients warn on security mismatch more often than they used to, which is itself a testable control.
- KARMA: the access point listens for directed probe requests in which a client shouts the names of networks it remembers, then answers as if it were that network. Classic KARMA answered every probe. Modern clients randomize MAC addresses and probe less verbosely, so KARMA yield has fallen, but legacy, IoT, and badly configured devices still answer.
- Mana: a refinement that answers probes more selectively and loudly, including a mode that responds to the broadcast probe behaviour of devices looking for any known network, then completes association even when the exact SSID was never broadcast by the twin. Mana also pairs naturally with rogue enterprise authentication, harvesting challenge-response material from clients that auto-connect to a remembered corporate SSID.

The captive portal is the social half of the attack. Once a client associates, the twin controls DHCP, DNS, and the default route, so it can present a portal that mimics the real hotel, airport, cafe, or corporate guest portal. The proof objective in authorized work is narrow and non-negotiable: demonstrate capture using only tester-owned test credentials typed by the tester on a tester-owned device. Never collect, store, or replay a real user's credentials. If a real user associates by accident, stop, disconnect them, and delete any incidental data without reading it beyond what is needed to identify and purge it.

An evil twin engagement answers questions a scanner cannot:

- Will managed devices roam onto an untrusted twin of the corporate SSID?
- Will users accept a cloned portal and enter credentials?
- Does wireless intrusion detection notice a duplicate SSID/BSSID?
- Does the client validate the RADIUS server certificate, or click past?
- How long from twin-up to first association, and who notices first?

Scope discipline matters more here than in almost any other wireless technique, because radio does not respect building walls. Every phase below assumes a shielded lab, a controlled floor, or explicit written authorization covering the location, the SSIDs, and the time window.

## When to use
Use this skill when the engagement explicitly includes wireless trust, rogue access point resilience, or portal social-engineering proof.

- The client owns the target SSIDs and asks whether devices can be lured onto a clone of those SSIDs in a controlled area.
- A guest or venue portal is in scope and the owner wants proof that a cloned portal can harvest input, tested only with test credentials.
- An enterprise WLAN assessment needs a rogue AP with the corporate SSID to test certificate validation and supplicant configuration.
- A red team engagement authorizes physical-adjacent wireless work from a defined position, such as a lobby, car park, or neighbouring floor.
- A blue team wants a controlled twin to validate WIPS/WIDS alerting, containment, and the SOC runbook end to end.
- IoT or OT devices are suspected of aggressive auto-join behaviour and need a safe, isolated twin to observe their association logic.
- A follow-up retest must confirm that fixes, such as enforced server certificate validation or protected management frames, actually hold.

Do not use this skill when:

- The SSID belongs to a neighbour, a coffee shop, or any third party who has not authorized the test, even if the signal reaches you.
- The plan depends on deauthenticating real users off a live network outside the authorized window and device list.
- The objective is harvesting real credentials from real people. That is not a test objective; replace it with tester-owned proof accounts.
- You cannot control RF spill, cannot identify who associated, or cannot shut the twin down instantly.
- Local law or site rules prohibit rogue transmitters in that space, for example hospitals, airports, or industrial control areas.

## Authorization & scope
Record target, scope, and permission BEFORE any active step. Passive listening, transmitting a twin, sending deauthentication frames, and presenting a portal are four different risk levels; authorization must name which levels are permitted.

Record, in writing, before you transmit anything:

| Field | What to record |
|---|---|
| Authorizer | Name, role, and contact of the person who owns the SSIDs and the site |
| Target SSIDs | Exact SSID strings, case-sensitive, plus BSSIDs if BSSID cloning is allowed |
| Permitted variants | Plain twin, KARMA, Mana, rogue enterprise AP, portal clone: which are in scope |
| Location | Building, floor, room, and maximum transmit power / antenna constraints |
| Time window | Start and end, including setup and teardown, in local time |
| Tester devices | MAC addresses, hostnames, and owners of every device allowed to associate |
| Test accounts | Tester-owned portal and enterprise test accounts, labelled as test data |
| Prohibited actions | Deauthentication of production clients, credential retention, traffic interception beyond proof |
| Bystander handling | How accidental associations are disconnected, logged minimally, and purged |
| Shutdown | Who can order an immediate stop and how the twin is killed and verified silent |
| Evidence handling | Where captures live, who may see them, and the deletion date for any credential material |
| Legal check | Confirmation that rogue AP transmission and portal imitation are lawful in this jurisdiction and site |

Scope rules that never bend:

- Tester-owned devices and tester-owned credentials only for proof. Provision dedicated test accounts whose passwords are unique, fake, and worthless outside the test. Never reuse a real password as a "test" password.
- No destructive payloads. The portal proves capture; it does not push malware, fake software updates, malicious profiles, or configuration payloads to any device.
- No persistence. The twin exists only inside the window. Teardown includes powering down radios, removing portal data stores, and verifying the SSID is no longer beaconing.
- Minimize interception. Prefer association and portal-hit evidence over full traffic capture. If packet capture is authorized, filter to tester devices by MAC and discard the rest unexamined.
- Deauthentication is a separate permission. Many engagements allow a passive twin that simply waits, and forbid forcing clients off the legitimate AP. Assume forbidden until explicitly granted, and then only against tester devices.
- Stop conditions: a production outage is blamed on the twin, a real user enters real credentials, an uninvolved network is disrupted, or site safety staff object. Any one of these ends the active phase.

## Workflow
Work in numbered phases. Do not skip the passive and teardown phases; most real-world harm from twin testing comes from sloppy edges, not from the twin itself.

### Phase 0 - Authorization and lab design
1. Complete the authorization record from the previous section.
2. Choose the environment: RF-shielded lab first, controlled live floor second, open live environment only with explicit approval.
3. Inventory tester devices and test accounts. Label them in the DHCP and portal logs so evidence is unambiguous later.
4. Agree the proof standard in advance: association alone, portal submission of a test credential, or enterprise challenge captured.
5. Prepare the kill method: physical power removal or radio disable that you have rehearsed, not a menu you hope to find under stress.
6. Brief anyone sharing the space that a look-alike SSID will appear, when, and what to do if their device joins it.

### Phase 1 - Passive reconnaissance
1. Survey the RF environment without transmitting: SSIDs, BSSIDs, channels, signal strengths, security types, and client counts.
2. Map the legitimate AP layout: which BSSIDs serve which areas, and where a twin would need to sit to dominate a target zone.
3. Observe probe behaviour of tester devices: do they send directed probes, for which SSIDs, and with randomized or stable MACs?
4. Record the real portal, if any: redirect flow, domains contacted, page structure, TLS certificate, and terms-of-service step. Capture screenshots from a tester device for later fidelity comparison.
5. Note existing rogue-AP detection: does the site already alert on duplicate SSIDs from your survey tools merely being present?
6. Select channels deliberately. Match the legitimate channel when the test is about roaming, or choose a cleaner channel when the test is about pure attraction. Record the reasoning.

### Phase 2 - Twin build and self-test
1. Build the twin on isolated hardware or a dedicated interface that has no bridge into any production network.
2. Configure SSID, security type, and capabilities to match the target profile chosen for the test. Mismatches are findings, not accidents: decide whether each mismatch is intentional and document it.
3. Stand up supporting services in order: DHCP with a tester-only lease pool, DNS that resolves portal names to the twin, and a default route that goes nowhere production-reachable.
4. Build the portal clone to the fidelity the engagement calls for: visual clone, flow clone, or minimal marker page that clearly proves the position without imitating a brand more than necessary. Follow the authorizer's instruction on brand and logo use.
5. Wire portal logging to record only what proof requires: timestamp, tester device identifier, field names submitted, and a one-way hash or masked form of the test credential, never a real user's secret.
6. Self-test with a tester device end to end: associate, obtain a lease, trigger the portal, submit the test credential, confirm the log line, confirm no other network is reachable through the twin.
7. Verify containment: from the associated tester device, confirm you cannot reach internal systems unless the engagement explicitly tests post-association reachability from an isolated segment.

### Phase 3 - Attraction testing
1. Bring the twin up at the agreed power and location. Start a timed log: twin-up time is the zero point for every detection metric.
2. Plain twin test: wait for tester devices to roam or auto-join. Record which devices joined, how fast, and what the user interface showed, including any security-mismatch warning.
3. KARMA test: with probes enabled on tester devices, observe whether the twin answering directed probes causes association to SSIDs the twin was not statically configured with. Log every SSID answered.
4. Mana test: enable the more aggressive probe-response behaviour and compare yield and false-positive SSIDs against the KARMA run. Keep the two runs separate in evidence; conflating them ruins the report.
5. Signal contest test, if authorized: vary twin power or position in defined steps and record the threshold at which tester devices prefer the twin over the legitimate AP.
6. Deauthentication-assisted test only if separately authorized and only against tester devices: force a tester device off the real AP and record whether it lands on the twin, and what it does next.
7. Throughout, watch for bystander associations in real time. Disconnect any non-tester device immediately and note the event for the purge and reporting steps.

### Phase 4 - Portal and authentication proof
1. From an associated tester device, reproduce the victim journey: open a browser, observe the captive portal detection behaviour of the operating system, and follow the redirect to the cloned portal.
2. Submit the tester-owned test credential. Confirm the capture log, the success or error page behaviour, and what happens after submit: does the portal grant "internet" (a walled marker page), loop, or reveal the next step an attacker would abuse?
3. Test portal edge cases with test data only: wrong password, empty fields, voucher-code format, social-login buttons, and the terms-only path. Record which paths leak more trust than intended.
4. Enterprise variant, if in scope: present the rogue RADIUS-backed SSID and let a tester-configured supplicant attempt connection. Record whether the client validated the server certificate, which inner method was negotiated, and whether challenge-response material for the test account was produced. Never attempt this against a real user's supplicant or real account.
5. Attempt the downgrade questions the report must answer: will the client fall back to an open twin of a secured SSID, to a weaker cipher, or to PAP inside the tunnel if the server asks? Test data only, tester device only.
6. Close the proof cleanly: mark the exact log lines, screenshots, and captures that constitute proof, and separate them from ambient noise.

### Phase 5 - Detection and response validation
1. With the twin still up, or in a scheduled second run, ask the defence side what fired: WIPS alerts, NAC events, helpdesk calls, certificate-error reports, or nothing at all.
2. Measure time-to-detect and time-to-contain from twin-up. If containment means an analyst deauthenticating the twin's clients, observe whether it also hits the legitimate AP's clients.
3. Test the user-reporting path: have a tester "user" report the odd portal through normal channels and time the response.
4. Record false negatives precisely: twin configuration, duration, client count, and which controls stayed silent. A silent control with a weak twin is a different finding from silence against a faithful twin, so fidelity notes matter here.

### Phase 6 - Teardown and purge
1. Kill the twin by the rehearsed method and verify silence with a fresh scan: no beacon, no probe response, no portal answering.
2. Disconnect any remaining associations and shut down DHCP and DNS.
3. Purge incidental bystander data without analysis. Retain only the minimal event record needed to state that it happened and was purged.
4. Secure tester evidence: captures filtered to tester MACs, portal logs with masked test credentials, screenshots, and the timed log.
5. Restore any tester device profiles changed for the test, especially supplicant settings weakened deliberately for a downgrade test.
6. Confirm with the authorizer that the window is closed and no twin component remains running on any interface or forgotten process.

## Techniques
The tables below are the working core. Each variant lists the condition that makes it viable, the signal that it is working, and the edge cases that change the result or the risk.

### Attraction variants

| Variant | How it attracts | Best condition | Success signal | Edge cases |
|---|---|---|---|---|
| Plain open twin | Same SSID, open security, strong signal | Target network is genuinely open | Client auto-joins with no warning | Clients with per-SSID profiles may refuse security mismatch for saved secured SSIDs |
| Security-matched twin | Same SSID and same advertised security type | PSK known to tester or network is open/OWE | Seamless roam, no UI warning | Wrong PSK causes silent failure; clients retry the real AP and the test looks negative |
| BSSID clone | Twin also spoofs the legitimate AP MAC | Clients or WIPS key on BSSID | Client treats twin as the same AP | Some WIPS flag duplicate BSSID on two channels instantly; roaming logic may flap |
| Channel twin | Twin sits on the same channel as the real AP | Testing roam decisions and co-channel behaviour | Client roams without a scan gap | Co-channel interference can degrade the real network; higher bystander risk |
| KARMA | Answers directed probes for remembered SSIDs | Devices that still send directed probes | Association to an SSID never beaconed by the twin | MAC randomization and probe suppression in modern OSes sharply reduce yield |
| Mana | Aggressive probe response plus permissive association | Legacy, IoT, and misconfigured supplicants | Associations across many probed SSIDs in one run | Highest bystander risk; answers probes from devices you do not own, so lab use preferred |
| Loud Mana / known-SSID list | Responds using a curated list of common SSIDs | Testing fleets with known saved networks | Hits on corporate, hotel, and carrier SSIDs from the list | List-driven hits prove saved-profile risk, not general KARMA weakness; report them separately |
| Rogue enterprise twin | Corporate SSID with attacker RADIUS | Clients with weak supplicant validation | EAP exchange starts; test challenge material captured | Correctly validated certificates stop this cold; that stop is a pass finding, record it |

### Client behaviour matrix

| Client type | Typical behaviour | What to observe | Common surprise |
|---|---|---|---|
| Modern phone, updated OS | Randomized MAC, few directed probes, portal pop-up sandbox | Whether the captive network sheet appears and what it allows | Portal sheet may block downloads and external links, limiting portal fidelity needs |
| Laptop, managed supplicant | Strict profile, pinned CA and server name | Certificate error handling and fallback prompts | A single user click-through may be cached and reused silently |
| Laptop, unmanaged | User-chosen networks, saved open profiles | Auto-join to open twins of saved SSIDs | OS may auto-join open twins even when a secured profile exists under a similar name |
| IoT / embedded device | Aggressive reconnect, broad probing, no UI | Association with no human in the loop | No portal interaction possible; device may fail silently or leak traffic in cleartext |
| Vehicle / infotainment | Saved venue and carrier SSIDs, auto-join | Which remembered SSIDs it hunts for | Long memory of one-time venue networks creates durable KARMA surface |
| Guest kiosk / display | Fixed SSID, watchdog reconnect | Whether it joins the twin and what content path follows | May display the portal publicly, creating visible bystander impact |

### Captive portal proof techniques

| Technique | Purpose in test | Proof artifact | Guardrail |
|---|---|---|---|
| Visual clone portal | Prove users cannot distinguish the portal | Side-by-side screenshots, tester submission log | Tester credentials only; brand use as authorized |
| Minimal marker portal | Prove interception position without brand imitation | Log line showing tester reached attacker page | Preferred when brand imitation is not authorized |
| OS portal-detection trigger | Prove DHCP/DNS control forces the portal sheet | Recording of the pop-up on a tester device | Some OSes pin expected detection domains; log which check was answered |
| Credential form capture | Prove the form would harvest real input | Masked or hashed test credential in the log | Never store real secrets; mask at capture time, not later |
| Voucher / room-number form | Prove venue-style portals leak the same way | Test voucher submission record | Use a fabricated voucher issued for the test |
| Post-submit behaviour | Show what an attacker gains after capture | Note of the grant, loop, or upsell page shown | Do not actually grant routed internet to bystanders |
| Portal TLS test | Check whether users notice an HTTP or bad-cert portal | Record of warnings shown and tester action | A valid cert for a look-alike domain is a separate finding; do not register deceptive public domains without explicit approval |
| Session continuation | Show portal session survives MAC or browser change | Second-device or second-browser log correlation | Tester devices only; this proves session design, not user compromise |

### Enterprise twin techniques

| Technique | Target weakness | Signal | Edge case |
|---|---|---|---|
| Rogue RADIUS, PEAP | Clients not validating server certificate | MSCHAPv2 challenge-response for the test account | Material proves offline-cracking exposure of the test password only; use a weak test password deliberately to show crackability, then state the control, not just the crack |
| Tunnel downgrade prompt | Supplicant allows inner-method change | Client agrees to a weaker inner method | Some supplicants negotiate silently; packet capture is the only reliable witness |
| Certificate look-alike | CA trusted but server name unchecked | Client accepts a cert for the wrong name from a trusted CA | Requires a test CA the tester device trusts; scope it to that device |
| Anonymous identity leak | Outer identity exposes real username format | Capture shows identity format of the test account | With test accounts this proves format disclosure, not a real user leak |
| Fallback to open | Profile allows open twin of the same SSID | Client joins open twin after enterprise failures | Rare but severe; verify it is the profile, not user action, before claiming it |

### Signal and placement factors

| Factor | Effect on result | Test discipline |
|---|---|---|
| Transmit power | Higher power wins more clients and more bystanders | Step power in defined increments; record each step |
| Antenna direction | Shapes the spill footprint | Prefer directional antennas aimed into the test area |
| Distance to real AP | Nearer the client than the real AP usually wins | Test from the authorized position, not the ideal position, for honest results |
| Channel congestion | Busy channels slow association and portal loads | Record channel utilization during each run |
| Band (2.4 vs 5 GHz) | Clients prefer 5 GHz when both are offered | Test bands separately; a 2.4-only twin under-reports risk for dual-band fleets |
| Protected management frames | PMF blunts deauthentication assistance | Note PMF status before claiming a deauth-assisted result either way |

### Detection surfaces to probe

| Surface | What good looks like | What failure looks like |
|---|---|---|
| WIPS / WIDS | Alert within minutes, twin classified as rogue | No alert for the full run, or alert with no owner |
| NAC / DHCP logs | Unknown gateway and DNS flagged | Twin leases invisible because the twin serves its own DHCP off-infrastructure |
| User reports | Helpdesk recognizes the pattern and escalates | Reports treated as generic Wi-Fi complaints |
| Certificate telemetry | Supplicant errors centrally visible | Click-throughs leave no trace anywhere |
| Portal brand monitoring | Look-alike portal domains or pages detected | Only relevant if the portal is web-hosted; lab clones test the concept, not the monitoring |

### Portal fingerprinting and clone fidelity checks

Fidelity is measurable. Before any attraction run, score the clone against the real network on each row below using a tester device, and record the score in the twin configuration record. A low-fidelity clone that fails proves little; a high-fidelity clone that fails is strong evidence the controls work.

| Check | Real network behaviour to match | How to verify | Fidelity risk if wrong |
|---|---|---|---|
| SSID string and encoding | Exact bytes, including spaces, case, and Unicode | Side-by-side scan output from the same survey tool | Clients treat a near-match as a different network and never roam |
| Security and cipher suite | Same RSN information element, AKM, and pairwise ciphers | Compare beacon and probe-response captures frame by frame | Supplicants reject or warn, changing the behaviour under test |
| Supported rates and capabilities | Same HT/VHT/HE capability elements as the real AP class | Beacon capture diff against a legitimate AP of the same model | Sophisticated clients and WIPS fingerprint the mismatch instantly |
| Channel and bandwidth | Same primary channel and channel width | Survey and capture on the watching radio | Roaming logic behaves differently across widths and channels |
| Portal redirect chain | Same number of redirects, same domains, same order | Record the full chain from a tester device on both networks | Users notice an unfamiliar jump; OS portal checks may fail open or closed differently |
| Portal TLS posture | Same HTTP/HTTPS choice and certificate expectations | Observe warnings and address-bar state on phone and laptop testers | A new certificate warning trains the exact behaviour the test condemns |
| Portal page weight and timing | Similar load time on the same device class | Time both portals on the weakest tester device | A slow clone reads as broken, not as malicious, and users abandon it |
| Post-login destination | Same landing page or app deep link after success | Submit test credentials on both and compare the landing state | The post-submit moment is where attentive users catch clones |
| Error behaviour | Same message for a wrong test password or expired voucher | Submit a deliberately wrong test credential on both portals | Clones that accept everything are detectable by any user who mistypes |
| Idle and session timeout | Similar re-authentication interval | Stay associated and record when each portal demands re-entry | A twin that never times out, or times out instantly, diverges from lived experience |

### Roaming and band-steering test cases

Run each case as its own timed run. Mixing cases in one run makes the resulting finding unassignable to a cause.

| Case | Setup | Question it answers |
|---|---|---|
| Walk-away roam | Tester device moves from the real AP toward the twin at walking pace | At what distance and signal delta does the fleet actually roam? |
| Stationary contest | Device sits equidistant; twin power steps up in defined increments | What signal advantage does the twin need when the client is not moving? |
| Band preference | Twin offers 2.4 GHz only, then 5 GHz only, then both | Does band steering protect or expose the fleet on each band? |
| Reconnect after sleep | Device sleeps associated to the real AP, wakes in twin-dominant area | Does wake-up selection repeat the original trust decision safely? |
| Reconnect after reboot | Device restarts with both networks visible | Is first-boot selection stricter or looser than roaming selection? |
| Captive re-entry | Device was already portal-authorized on the real network, then roams | Does the twin inherit, ignore, or re-challenge the portal state? |
| Failback behaviour | Twin is killed mid-session while the real AP remains | Does the client return cleanly, stall, or present errors worth reporting? |
| Multi-device contention | Five tester devices of mixed classes associate at once | Do DHCP, DNS, and portal hold up, and does detection scale with client count? |


## Tooling
Tooling is described by role and concept. Use the standard, well-known open-source wireless tooling your distribution provides; do not trust a tool list that hardcodes local paths, and verify every tool's monitor and injection capabilities against your adapter before the window opens.

### Radio and adapter layer
- A wireless adapter that supports monitor mode and access point / master mode, ideally with two radios: one to host the twin and one to watch the environment independently.
- A second adapter or a separate machine for passive capture, so the twin host is never blind while it transmits.
- Directional and omni antennas, attenuators, and an RF-shielded enclosure or tent for lab runs where available.
- A spectrum or survey view of the site before and after the run to prove the twin is the only new transmitter and that it is gone after.

### Twin and attraction software concepts
- A host AP daemon concept: beaconing, association, and security-mode control for the twin, with logging of association requests.
- KARMA and Mana capable frameworks: tooling that listens for probe requests and synthesizes responses and associations per probed SSID, with per-SSID logging so KARMA and Mana runs stay separable.
- A rogue enterprise stack: host AP plus a RADIUS server configured for the EAP methods under test, logging handshakes for test accounts.
- Framework suites that bundle twin, DHCP, DNS, and portal into one orchestrated setup. Convenient, but verify each component's logging and data retention; suites that store captured credentials in plaintext need their storage located and purged as part of teardown.

### Portal and services layer
- A lightweight web server for the portal, with TLS options for the portal TLS test and vhost handling for the domains the OS captive checks expect.
- DHCP and DNS services under your full control, with lease and query logs filtered to tester devices.
- A walled-garden rule set: before "authorization," the tester client reaches only the portal; after, only a marker page. No real upstream routing is required for proof and should be off by default.
- Portal development kit: the real portal's screenshots and flow map from Phase 1, a local preview device matrix (phone and laptop), and a diff checklist for fidelity sign-off by the authorizer.

### Capture and analysis
- Terminal packet capture on the watching interface, with display filters for management frames: beacons, probes, association, and deauthentication, plus EAPOL for the enterprise runs.
- Wireshark for frame-level truth: radiotap signal data, retry and sequence behaviour, EAP method negotiation, and TLS details on the portal exchange. Save captures filtered to tester MAC addresses for the evidence pack, and keep unfiltered captures only as long as the authorization allows.
- A simple timeline tool or spreadsheet: twin-up, first probe answer, first association, first portal hit, first detection. Most twin findings are timing findings, and memory is not a timeline.
- Hash and screenshot tooling for evidence integrity: timestamped portal screenshots from tester devices, and hashes of capture files recorded in the notes at collection time.

### Safety and control tooling
- A managed power strip or physical switch for the rehearsed kill.
- A pre-run and post-run scan script or checklist that proves the twin SSID is absent before setup and absent after teardown.
- An isolated evidence store: encrypted volume or folder with the retention and deletion dates from the authorization record.

## Evidence & reporting
Report in the chain Evidence -> Finding -> Path. Every claim in the report must trace to a collected artifact, and every artifact must be labelled with run, variant, device, and time.

### Evidence to collect
- Authorization record and scope table, signed or explicitly approved.
- Passive survey: SSID/BSSID/channel map and the real portal flow.
- Twin configuration record: SSID, security, channel, band, power, variant (plain, KARMA, Mana, enterprise), and fidelity decisions.
- Timed run log from twin-up to teardown for each variant, separately.
- Association logs showing tester devices, and any bystander events with their purge confirmation.
- Portal proof: screenshots and the masked test-credential log lines.
- Enterprise proof: EAP negotiation capture excerpts for test accounts and the supplicant's certificate-validation behaviour.
- Detection record: alerts, tickets, and measured times, or an explicit statement of silence per control.
- Teardown proof: post-run scan showing the twin absent, and the data purge note.

### From evidence to finding
Shape each finding the same way:

- Evidence: what the artifact shows, quoted or excerpted precisely. Example: portal log line at 10:42 showing the tester device submitted the labelled test credential to the cloned portal.
- Finding: what it means. Example: a user in this area cannot distinguish the cloned portal from the real one, and the network provides no signal that would help them.
- Path: how an attacker reaches the impact from a realistic start. Example: attacker sits in the public lobby with a twin at moderate power, a roaming guest device associates, the portal harvests venue credentials that guests reuse for email, and account takeover follows outside the venue entirely.

Rate severity by reachability and blast radius, not by cleverness:

| Rating driver | Raises severity | Lowers severity |
|---|---|---|
| Who associates | Managed fleet devices auto-join | Only a tester phone joined after manual selection |
| What is captured | Enterprise challenge material for crackable passwords | A one-time venue voucher with no reuse value |
| Detection | Silent for the full window | Alert and containment in minutes |
| User signal | No warning anywhere in the journey | Clear, blocking warning users cannot click past |
| Spill | Twin dominated a public area | Twin stayed inside a shielded lab at low power |

### Report structure
1. Executive summary: which variants worked, against which devices, and how fast detection responded, in plain language.
2. Scope and authorization, including what was deliberately not done.
3. Findings, each in Evidence -> Finding -> Path form, ordered by risk.
4. Detection and response timeline with twin-up as zero.
5. Bystander and safety statement: accidental associations, handling, and purge confirmation.
6. Remediation summary mapped to the Defence notes, with owners.
7. Appendix: twin configuration, run logs, and capture hashes.

Never include a real credential in a report, even redacted-by-eye. Test credentials may be shown only in masked form, and the report must state that all proof accounts were tester-owned and have been rotated or deleted after the test.

### Worked severity examples

Use these calibrations to keep ratings consistent across runs and testers. They are examples of reasoning, not a scoring formula.

| Scenario proven | Suggested rating | Reasoning |
|---|---|---|
| Managed laptop auto-joins rogue enterprise twin and yields crackable test-account challenge material, no alert in four hours | Critical | Fleet-wide credential exposure with no detection; the path needs only proximity |
| Guest portal clone captures the labelled test credential; portal accounts are one-time venue vouchers | Medium | Real users would be fooled, but captured material expires and unlocks nothing beyond the venue network |
| Modern phones refuse the security-mismatched twin; one legacy IoT device associates and sends cleartext telemetry | Medium | The fleet control works; the legacy device class is the finding and should be scoped to it |
| KARMA run answers probes only from a tester device running a deliberately verbose legacy profile | Low | Proof of mechanism, but no production device class in scope behaved that way |
| Twin detected and contained in six minutes, portal never reached by any tester device | Informational (pass) | The control chain worked end to end; report it as validated defence with the timeline as evidence |

### Evidence handling for credential material

- Store portal logs with test credentials masked at the point of capture; the unmasked test password lives only in the test-account inventory, never in run logs.
- Keep enterprise challenge material for test accounts in the encrypted evidence store, labelled with the account and run, and destroy it on the retention date in the authorization record.
- If offline cracking of the test account is part of proof, record the test password strength, the time taken, and the hardware class used; the finding is about the control, so a deliberately weak test password must be flagged as deliberately weak wherever the crack time is quoted.
- Screenshots that show a test credential in a form field should be retaken with the field masked or cropped before they enter the report pack.


## Defence notes
Defences work in layers: make the twin less attractive, make the client harder to fool, make the portal worthless to clone, and make the whole attempt loud.

Client and supplicant hardening:

- Enforce RADIUS server certificate validation with a pinned CA and expected server name on every managed supplicant. No user override. This single control defeats the rogue enterprise twin.
- Disable auto-join for open networks on managed devices, and prune saved open SSIDs centrally. Every remembered open SSID is KARMA bait.
- Prefer secured onboarding: Passpoint / Hotspot 2.0, OWE for open venues, and enterprise profiles pushed by MDM rather than typed by users, so the trust decision is made once by IT, not daily by users.
- Require protected management frames where the fleet supports them to blunt deauthentication-assisted roaming attacks.
- Turn off legacy EAP methods and weak inner methods; require a strong inner method and refuse downgrade at the supplicant, not just the server.

Network and portal design:

- Run wireless intrusion detection tuned for duplicate SSID and BSSID anomalies, with an owner and a containment runbook that is rehearsed. Detection without a rehearsed response is a log, not a control.
- Give the real portal properties a clone cannot copy: an app-based or certificate-bound journey where possible, clear user education on exactly what the real portal asks for, and a rule that the portal never asks for email passwords or unrelated credentials. A portal that only ever asks for a room number and surname has little worth cloning if users know that boundary.
- Issue venue credentials with no reuse value: one-time, short-lived, network-only. Harvested test material should expire before it can be replayed anywhere that matters.
- Segment guest and IoT networks so that even a successful twin that mimics post-portal behaviour lands in a low-trust zone, and alert on unexpected gateways advertising your SSIDs' address space.
- Monitor for look-alike portal infrastructure where the brand risk justifies it, and publish a single canonical description of the real connection journey that support staff can quote.

User and process layer:

- Teach the one behaviour that breaks portal phishing: if a known network suddenly asks for credentials it never asked for before, stop and ask. Make reporting that moment a praised, easy action.
- Rehearse the rogue-AP runbook with the SOC and facilities together; physical removal of a twin in a public area is a facilities task as much as a security task.
- Include twin resistance in procurement: supplicant validation behaviour and probe hygiene are testable acceptance criteria for devices, especially IoT devices with no user interface.

## Common mistakes
- Transmitting before the authorization record names the SSIDs, the variants, the location, and the window. "The client said test Wi-Fi" is not authorization for a rogue AP in a live building.
- Testing with real credentials, or letting a colleague "just try their real login to see." One real secret in a portal log converts a test into an incident. Test accounts only, always.
- Leaving credential capture in plaintext and forgetting where the framework wrote it. Know every log and database the tooling creates before the run, and purge by checklist at teardown.
- Running Mana in a live environment and drowning in bystander probes. Mana belongs in a lab or shielded space unless the authorization explicitly accepts bystander contact and handling.
- Forgetting the second radio: hosting the twin and trying to capture on the same interface, then reporting frame-level claims with no trustworthy capture behind them.
- Claiming KARMA is dead because one modern phone stayed silent, or alive because one legacy device answered. Report per device class, with OS and profile details, or the finding is meaningless.
- Deauthenticating production clients without separate permission because the twin alone was "not working." A negative passive result is a result; forcing clients off is a different engagement.
- Cloning a portal more faithfully than authorized, including logos and trade dress the authorizer never approved, or registering a look-alike public domain for realism. Fidelity is a scoped decision.
- Granting real internet through the twin "to make it realistic," which turns the test into an unmonitored access point for anyone.
- Skipping the post-run silence check. A forgotten daemon or second interface still beaconing after the window is the most common real harm from twin engagements.
- Reporting association as credential compromise. Association, portal reach, portal submission, and enterprise challenge capture are four different proof levels; state exactly which level each device reached.
- Ignoring the clock. Without twin-up as a shared zero, detection-time claims cannot be checked and the blue team's account cannot be reconciled with yours.

## Self-check
Before closing the engagement, confirm every line honestly.

- [ ] Authorization record completed before any transmission, naming SSIDs, variants, location, window, and shutdown authority.
- [ ] Proof used tester-owned devices and tester-owned credentials only.
- [ ] No real user's credential was collected, read, stored, or replayed.
- [ ] Any bystander association was disconnected promptly and its data purged, with the event recorded minimally.
- [ ] Deauthentication, if used at all, was separately authorized and limited to tester devices.
- [ ] Plain, KARMA, Mana, and enterprise runs are logged separately with per-device results and OS/profile context.
- [ ] Portal proof level is stated precisely per device: associated, portal reached, test credential submitted, or challenge captured.
- [ ] Detection times are measured from a recorded twin-up zero and reconciled with the defence side's own logs.
- [ ] No destructive payload, fake update, or malicious profile was offered to any device at any point.
- [ ] Twin verified silent after teardown by a fresh scan, on every interface used during the test.
- [ ] All tooling logs and credential stores located and purged or secured per the retention agreement.
- [ ] Tester device profiles restored, and test accounts rotated or deleted after the test.
- [ ] Every report claim traces Evidence -> Finding -> Path to an artifact labelled with run, variant, device, and time.
- [ ] Defence notes give the client a fix for each finding, with the supplicant-validation control first where enterprise was tested.
