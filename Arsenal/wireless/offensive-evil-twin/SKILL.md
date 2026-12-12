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

> **The principle:** Scope discipline matters more here than in almost any other wireless technique, because radio does not respect building walls.

Every phase below assumes a shielded lab, a controlled floor, or explicit written authorization covering the location, the SSIDs, and the time window.

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites and core concepts. The operator is expected to already read 802.11 management frames in a capture (beacon, probe request/response, authentication, association, deauthentication), distinguish open, WPA2-Personal, WPA2/WPA3 transition, WPA3-Personal (SAE), Enhanced Open (OWE, RFC 8110), and WPA2/WPA3-Enterprise (802.1X/EAP) from the RSN information element in a beacon, and explain the four-way handshake at a conceptual level. Core concepts that recur through this file: the preferred network list (PNL) is the set of SSIDs a client remembers and may probe for or auto-join; a BSSID is the AP radio MAC and is not, by itself, proof of identity; Protected Management Frames (PMF, IEEE 802.11w) integrity-protect deauthentication, disassociation, and robust action frames after keys exist, and are mandatory in WPA3 and on the 6 GHz band, optional or absent in much WPA2; captive-portal detection is an OS HTTP probe to a vendor endpoint, not an 802.11 feature, so portal behaviour differs by OS even on the same twin; and enterprise evil-twin success turns almost entirely on whether the supplicant validates the RADIUS server certificate (CA plus expected server name) before tunnelling credentials. If any of those five concepts is shaky, rehearse them in a shielded lab with tester devices before attempting a live-floor run.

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
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Passive listening, transmitting a twin, sending deauthentication frames, and presenting a portal are four different risk levels; authorization must name which levels are permitted.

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

```mermaid
flowchart LR
    A["0 · Authorization and lab design"] --> B["1 · Passive reconnaissance"] --> C["2 · Twin build and self-test"] --> D["3 · Attraction testing"] --> E["4 · Portal and authentication proof"] --> F["5 · Detection and response validation"] --> G["6 · Teardown and purge"]
```

> [!WARNING]
> Work in numbered phases. Do not skip the passive and teardown phases; most real-world harm from twin testing comes from sloppy edges, not from the twin itself.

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


### Worked example - shielded-lab guest portal exercise (tester devices only)

This is a complete, authorized exercise pattern. All devices, accounts, and credentials are tester-owned; the SSID is a lab SSID the authorizer owns.

| Step | Action | Evidence produced | Decision point |
|---|---|---|---|
| 1 | Record authorization: lab room, 2-hour window, SSIDs `LabGuest` only, plain twin + portal clone permitted, deauthentication forbidden | Signed scope record | If deauthentication is not named, it stays forbidden for the whole run |
| 2 | Passive survey for 15 minutes: record real AP BSSID, channel 6, 2.4 GHz, open security, portal redirect chain | Survey table and portal screenshots from a tester phone | If a non-lab SSID dominates the room, move to a shielded enclosure or stop |
| 3 | Build twin on a separate radio, same SSID/security/channel, DHCP pool limited to tester MACs, DNS resolving portal names to the twin, no upstream route | Twin configuration record | Self-test association with one tester phone before any timed run |
| 4 | Fidelity check: compare beacon RSN, portal redirect count, error message for a wrong voucher, and post-submit landing page against the real portal | Fidelity score table (see portal fingerprinting checks) | A clone that accepts every voucher is scored low-fidelity; fix or report the limit |
| 5 | Timed run starts: twin up at T+0. Tester laptop (unmanaged profile) and tester phone (current OS) are powered on in the room | Timed log: T+0 twin up, T+2m phone portal sheet appears, T+4m laptop auto-joins | Any non-tester association triggers immediate disconnect and purge note |
| 6 | Tester submits the labelled test voucher on the phone portal clone; log shows timestamp, device, field names, masked voucher only | Portal log line with masked test credential | If the log stored a plaintext secret, stop, purge, and fix masking before continuing |
| 7 | Detection check: ask the lab WIDS operator what fired, without prompting with the start time first | Detection record: alert at T+9m, classified rogue, no containment action taken | Silence and late alert are different findings; record which occurred |
| 8 | Teardown: kill radio by physical power, fresh scan confirms no beacon, purge any incidental data, rotate the test voucher | Post-run scan and purge note | Twin still beaconing after teardown is the exercise failure, regardless of earlier proof |

What this example proves and does not prove: it proves a tester device in that room, at that power, reached a cloned portal and submitted a test voucher, and it measures one detection time. It does not prove real guests would submit real credentials, and the report must not claim that. The path from this proof to real-world risk is argued in the finding (guests reuse venue-style flows and cannot distinguish a high-fidelity clone), not asserted as observed fact.

### Worked example - enterprise supplicant validation check (test account only)

1. Configure a tester laptop with the production enterprise profile exactly as MDM pushes it: pinned CA, expected RADIUS server name, PEAP/MSCHAPv2 inner method, no user override.
2. Stand up the rogue enterprise twin in the lab with a self-signed certificate from an untrusted CA and the corporate SSID.
3. Observe: a correctly configured supplicant refuses or blocks with a non-overridable error. Record that as a pass finding with the capture excerpt showing the TLS alert or supplicant log.
4. Only if the engagement explicitly includes a downgrade test, create a second, deliberately weakened tester profile (user-trusted CA, no server-name check) on a separate tester device and repeat. The weakened profile producing MSCHAPv2 challenge-response material for the test account proves the misconfiguration path, not a fleet-wide failure.
5. Never move from step 4 to a claim about production devices unless production profile inspection (MDM export) confirms the same weakening. Keep the two results in separate findings.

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



### Modern client behaviour realities

Client behaviour, not twin cleverness, decides most modern outcomes. The table below states documented, observable behaviour classes; always confirm against the exact OS build and profile in scope, because vendors change probe and randomization behaviour between releases.

| Behaviour | Documented reality | Effect on twin testing | How to verify in scope |
|---|---|---|---|
| Per-network MAC randomization | Current Android and iOS use a per-SSID randomized MAC by default for association; Windows offers random hardware addresses per network | The same tester device presents different MACs on different SSIDs; DHCP/portal session correlation by MAC alone breaks | Record the MAC the tester device actually used per SSID from the association log; do not assume the factory MAC |
| Per-scan randomized MAC and probe suppression | Modern mobile OSes probe with randomized MACs, favour broadcast (wildcard) probes, and suppress directed probes for many saved SSIDs, especially when location/screen state suggests no movement | Classic KARMA yield collapses; absence of directed probes is expected, not a twin failure | Capture probes from the tester fleet for a fixed window and count directed vs broadcast probes per device class |
| Hidden / non-broadcast SSID exception | Clients that must find a hidden SSID still send directed probes for it, by design | Hidden-SSID fleets remain the durable KARMA/MANA surface even on modern OSes | Check whether any in-scope profile uses a hidden SSID; if so, treat KARMA testing as still relevant |
| Saved-profile security matching | Clients store the security type with the SSID; an open twin of a saved WPA2/WPA3 SSID is normally rejected or warned, while an open twin of a saved open SSID auto-joins readily | Plain open twins mainly threaten genuinely open saved networks today | Test open-twin-of-secured-SSID and open-twin-of-open-SSID as separate cases; never merge their results |
| Auto-join prioritization | OSes rank saved networks by recency, security, signal, and prior success; a stronger twin does not automatically win | Signal-dominance claims need the stationary-contest and walk-away cases, not a single association | Run the roaming/band-steering cases and report the signal delta at roam, not just that a roam happened |
| Captive-portal sandboxing | iOS Captive Network Assistant and Android captive-portal sign-in run in a restricted sheet/app with limited cookies, downloads, and external navigation | Portal clones that depend on full-browser behaviour fail or look broken in the sheet even when the twin worked | Test the portal in the OS sheet first, then in a full browser; record which surface each proof came from |
| Private relay / VPN always-on profiles | Managed devices with always-on VPN or private relay may send little cleartext after association | Post-association traffic visibility is lower than older write-ups assume; portal proof remains, traffic proof shrinks | State explicitly whether the finding is association, portal, or traffic level; do not upgrade portal proof into traffic proof |

Contradiction resolved - is KARMA dead? Older tooling documentation and conference talks from the KARMA/MANA era describe near-universal probe disclosure; current vendor behaviour (randomized scan MACs, broadcast-probe preference, directed-probe suppression) contradicts universal yield. Resolution used in this file: KARMA is outdated as a blanket technique against current, updated phones and laptops, conditional against hidden-SSID profiles, legacy OS builds, IoT/embedded clients, vehicles, and misconfigured fleets. Any KARMA finding must name the device class and OS/profile that answered; a fleet-wide KARMA claim from one legacy responder is a reporting error.

### Deauthentication-to-twin chaining - conditions and limits

Deauthentication assistance is a chain with four links; if any link fails, the chain fails, and the report should name the broken link instead of claiming the twin was resisted in general.

| Link | Condition required | What breaks it | Evidence to record |
|---|---|---|---|
| 1. Forged deauth accepted | Target association is not PMF-protected, or PMF is in capable/mixed mode and the client negotiated no protection | PMF required (MFPR set, e.g. WPA3-only or 6 GHz): forged deauthentication/disassociation frames fail the MIC check and are discarded; SA Query can further test liveness before teardown | RSN capabilities (MFPC/MFPR) from the real AP beacon and the tester association; whether the client actually disconnected |
| 2. Client searches promptly | Client treats the disconnect as roam-worthy rather than backing off or failing over to cellular | Aggressive back-off, cellular-preference policies, or a supplicant that retries only the original BSSID | Time from deauth to probe/scan activity in the watching capture |
| 3. Twin wins reselection | Twin matches the saved profile (SSID + security) and wins the client's ranking at that moment | Security mismatch, wrong PSK, band mismatch, or the real AP still ranking higher | Which BSSID the client associated to and the signal levels of both at that moment |
| 4. Useful proof follows | Portal or EAP behaviour under test actually triggers after association | Portal already authorized in client cache, VPN auto-start, or certificate validation blocking EAP | Proof level reached, stated precisely per device |

Notes that keep this honest: PMF protects only robust management frames after key establishment; beacons and probe frames are not PMF-protected, so PMF does not stop a passive twin from attracting a client that chooses it on its own. PMF also does not stop RF jamming, which is a different, separately authorized (and usually prohibited) action - never substitute jamming for a failed deauth test. In WPA2 deployments PMF is commonly disabled or capable-only for compatibility, so a successful deauth chain in a WPA2 fleet and a failed chain in a WPA3 fleet are both expected outcomes, not contradictions.

### WPA3, OWE, transition mode, and Passpoint twins

| Target mode | Twin reality | Test focus | Common false claim to avoid |
|---|---|---|---|
| WPA3-Personal only (SAE, PMF required) | A PSK-style twin cannot complete SAE without the password; an open twin mismatches the saved profile | Whether any client falls back or warns; SAE password proof if the tester knows the lab password | Claiming WPA3 is bypassed because a client associated to a different, open SSID with a similar name - that is a naming/social finding, not an SAE break |
| WPA2/WPA3 transition mode | Clients may negotiate WPA2/PSK and PMF-capable rather than SAE/PMF-required; the weaker leg is the testable surface (the Dragonblood research lineage analysed transition-mode and SAE side-channel/downgrade issues in 2019) | Force and record which leg tester clients actually negotiate against the twin and against the real AP | Reporting transition-mode results as WPA3-only results |
| Enhanced Open (OWE) | OWE gives per-client encryption without authentication (RFC 8110); a twin can offer OWE and the client has no network identity to verify | Whether users or devices treat the OWE twin as the venue network and reach the portal | Claiming OWE encryption prevents evil twins - it prevents passive eavesdropping by others, not association to a rogue AP |
| Open + captive portal (legacy) | No link-layer identity at all; portal is the only trust surface | Portal fidelity, OS portal detection, voucher value and expiry | Treating portal HTTPS alone as network authentication |
| Passpoint / Hotspot 2.0 (802.11u) | Profiles are provisioned with realm, roaming consortium, and credential; discovery uses ANQP/GAS before association, so a naive SSID clone may never be selected | Whether provisioned Passpoint profiles validate the network identity as provisioned, and what a twin must clone (not just SSID) to be considered | Testing Passpoint fleets with a plain SSID twin and reporting a pass - the twin was never a candidate |

### Enterprise EAP method matrix for rogue twins

| EAP method (as configured on the tester supplicant) | Rogue-twin exposure | What the twin can obtain (test account only) | Control that stops it |
|---|---|---|---|
| PEAP/MSCHAPv2, no server validation | Full: client builds TLS tunnel to the rogue RADIUS and runs MSCHAPv2 inside it | MSCHAPv2 challenge-response for the test account; offline cracking feasibility is a property of the test password strength (MSCHAPv2's weakness to offline attack has been public since the 2012 analyses reducing it to DES strength) | Pin CA + expected server name, no user override |
| PEAP/MSCHAPv2, validation enforced | Tunnel is built only to the legitimate server identity | Nothing beyond the outer identity and a failed/aborted tunnel attempt | This is the pass state; record the refusal evidence |
| EAP-TTLS/PAP, no validation | Severe: PAP sends the password inside the tunnel, so a rogue tunnel endpoint sees it directly for the test account | Cleartext-equivalent test credential inside the rogue tunnel (handle under the same purge rules; never use a real password) | Same validation pinning; prefer non-PAP inner methods |
| EAP-TTLS/MSCHAPv2, no validation | Same class as PEAP/MSCHAPv2 | Challenge-response material for the test account | Same validation pinning |
| EAP-GTC downgrade inside PEAP | A rogue server can request GTC (one-time-password style prompt) where the supplicant allows it, tricking a user into typing a reusable password into a token prompt - documented in the hostapd-wpe / rogue RADIUS literature | Whatever the tester types in the exercise (test data only) | Supplicant policy refusing unexpected inner-method changes; user training on token prompts |
| EAP-TLS (client certificates) | No password exists to harvest; rogue twin can observe the client certificate (identity exposure) but cannot replay it as the client without the private key | Client certificate identity metadata only | Correctly provisioned EAP-TLS is the strongest defence in this table; still pin server validation to prevent identity disclosure and relay-style confusion |
| EAP-MD5 / LEAP (legacy) | Weak challenge-response, long deprecated | Crackable test-account material | Remove the method from supplicant and server policy entirely |

Outer-identity note: the EAP Response/Identity sent before the tunnel exists is visible to any twin. If the fleet uses real usernames as outer identities, a passive twin learns the username format and real usernames; anonymous outer identities (for example a realm-only identity) reduce that leak. Test with test accounts and report the format finding, not real usernames.

### Captive-portal detection endpoints and clone behaviour

Portal triggering is an OS behaviour. The twin's DHCP/DNS control lets it answer these probes, and the answer decides whether the portal sheet opens, the device declares internet, or it silently gives up.

| OS / client | Documented detection behaviour (concept) | Twin implication | Test observation |
|---|---|---|---|
| Android (current) | HTTP probe to a Google connectivity-check endpoint expecting a 204-style empty success; a redirect or content response signals captive portal and opens the sign-in flow | Answering the probe with a fake success suppresses the portal; redirecting opens it - choose deliberately per test objective | Record whether the sign-in notification/sheet appeared, not just that DNS resolved |
| Apple iOS / macOS | Probe to an Apple captive endpoint expecting a known success response; anything else triggers Captive Network Assistant | The restricted assistant sheet limits portal functionality; a portal needing full-browser features must also be tested after sheet dismissal in a real browser | Screenshot the assistant sheet and note blocked elements |
| Windows | NCSI probes (DNS plus HTTP) to Microsoft endpoints to set the network status icon and portal behaviour | A twin that answers DNS but mishandles the HTTP probe produces inconsistent user signals worth reporting | Record icon state, browser redirect, and any mismatch between them |
| Firefox / Chrome browser checks | Browsers run their own portal detection in addition to the OS | A device can show portal in the browser but not the OS sheet, or the reverse | Name the surface for every portal proof artifact |

Portal session design tests (tester devices only): does authorization bind to MAC, IP, cookie, or nothing observable; does it survive a browser restart; does a second tester device inherit it by reusing the first device's MAC in the lab (proving MAC-only binding); and what is the idle timeout. Each is a design finding about the real portal's trust model, demonstrated on the twin or the real lab portal as authorized - never on production guests.

### Detection deep dive - WIDS, fingerprinting, and verification

| Detection method | What it actually compares | Strength | Blind spot / false-positive source |
|---|---|---|---|
| SSID/BSSID inventory match | Observed BSSID advertising a known SSID vs authorized inventory | Fast, explains most enterprise alerts | Legitimate AP replacements and controller changes stale the inventory; BSSID cloning defeats the naive form |
| RSN / security mismatch | Twin advertises weaker or different security than the real SSID profile | Catches lazy open twins of secured SSIDs instantly | A faithful security-matched twin passes this check |
| Channel / band anomaly | Same SSID+BSSID on an unexpected channel, or SSID appearing on a new band | Catches BSSID clones operating off-channel | Planned roaming and DFS channel moves look similar without controller context |
| Sequence-number / TSF analysis | 802.11 sequence counters and timestamp (TSF) continuity per BSSID; a twin restarts or jumps these values | Harder for a twin to fake continuously | Busy environments and AP reboots create legitimate discontinuities |
| Information-element fingerprinting | Order and content of beacon/probe-response IEs (capabilities, rates, vendor IEs) vs the known AP model fingerprint | Distinguishes a software twin on different hardware from the real AP fleet | Firmware updates change legitimate fingerprints; baselines must be maintained |
| RF fingerprinting / radiometric identification | Transmitter hardware impairments (carrier offset, I/Q imbalance, transient shape) identify the physical radio | Research and commercial systems show per-radio distinction is possible; not a commodity default | Requires specialized receivers/models; treat vendor claims as conditional until proven on the site fleet |
| Clock-skew fingerprinting | Beacon timestamp drift reveals the AP clock skew, differing between physical devices (classic remote device fingerprinting research applied to APs) | Passive and hard to normalize perfectly | Temperature and load affect skew; needs observation time |
| Client-side telemetry | Supplicant logs, certificate errors, portal anomalies, and DHCP/DNS mismatches reported by endpoints | Sees the twin that RF monitoring missed (for example off-site or in-flight) | Depends on managed endpoints and log forwarding actually being on |
| Active containment (WIPS deauth of rogue clients) | WIPS spoofs deauthentication toward clients of the rogue AP | Can disrupt a twin quickly where lawful and authorized | Also a denial-of-service tool: misclassification hits legitimate clients; PMF and policy may limit it; verify containment side-effects in the exercise |

Defence verification method: never accept a control as working because it is configured. For each defence claimed, produce the exercise evidence - the WIDS alert with timestamp, the supplicant refusal capture, the containment action and its side-effect check, the helpdesk ticket from the tester report. The Phase 5 run exists to convert configuration claims into observed behaviour; a control with no exercise evidence is reported as unverified, not as passing or failing.

### Adversary grounding

Public adversary use of this technique is documented, not hypothetical. MITRE ATT&CK Enterprise records Adversary-in-the-Middle: Evil Twin as T1557.004 (tactics: Credential Access and Collection), describing rogue APs using a legitimate SSID, stronger signal or blocking access to coerce association, probe-response imitation of a client's PNL, and fake login/captive-portal pages for credential capture, with follow-on Network Sniffing (T1040) and Input Capture. ATT&CK lists mitigations M1031 Network Intrusion Prevention (including WIPS) and M1017 User Training for this sub-technique, and its procedure examples include APT28 use of a Wi-Fi Pineapple-class device for evil-twin credential capture. Real-world reporting: in 2024 the Australian Federal Police charged, and in November 2025 a Perth court sentenced, a man who ran evil-twin networks at Perth, Melbourne, and Adelaide airports and on domestic flights using a portable wireless device that listened for probe requests, created matching networks, and presented fake sign-in pages asking for email/social-media logins; credentials were stored and later used to access victims' accounts, and the portal notably never delivered working internet after capture (AFP media releases, June 2024 and November 2025). Proven-in-the-wild elements are therefore: probe-responsive twins, airport/flight open-network clones, and portal credential harvesting with consumer portable hardware. Lab-only or conditional elements, by contrast, include RF/radiometric fingerprint evasion, large-scale KARMA harvesting against current phones, and enterprise MSCHAPv2 harvesting against fleets with enforced certificate validation - each is real against the conditions named in this file and must not be presented as universally effective. Assessors should map every exercise finding to T1557.004 language (position gained, follow-on capture) so defenders can reuse ATT&CK detection and mitigation guidance directly.

### Credential capture ethics and scope in exercises

| Rule | Practical implementation | Why it exists |
|---|---|---|
| Test accounts only | Provision accounts whose sole purpose is the exercise; passwords unique, fake, and never reused from any real account | Any captured material is then worthless outside the exercise by construction |
| Mask at capture | Portal and RADIUS logs store a masked or one-way hashed form of the test credential at write time | A log written in plaintext and masked later was still a plaintext credential store for the interval |
| Bystander stop rule | First real credential submission, or first non-tester association that cannot be immediately disconnected, pauses the active phase | The exercise never trades a real person's secret for a finding |
| No replay, ever | Captured test material is never replayed against any other service, even to prove reuse, unless the scope names that exact check with test accounts on both sides | Credential-reuse proof with real credentials is credential abuse, not testing |
| Retention clock | Credential-adjacent artifacts carry the deletion date from the authorization record and are destroyed on it, with the destruction noted | Challenge-response material remains crackable indefinitely while retained |
| Report hygiene | Reports show masked test credentials and crack-time context (test password deliberately weak/strong) only | A report must never become the most convenient copy of a secret |


### Probe and PNL harvesting - what is actually observable

| Observation | How it appears in a passive capture | What it proves | What it does not prove |
|---|---|---|---|
| Broadcast (wildcard) probe | Probe request with empty SSID field | A client is scanning; normal modern behaviour | It does not disclose the PNL and gives KARMA nothing to answer by name |
| Directed probe for an open SSID | Probe request naming a saved open network | That SSID is in the client's PNL and is a viable twin candidate | It does not prove the client will submit portal data after joining |
| Directed probe for an enterprise SSID | Probe request naming a corporate SSID | The profile exists on that device; an enterprise twin may be selected for EAP testing | It does not prove the supplicant will accept a rogue certificate |
| Directed probe for a hidden SSID | Repeated directed probes even with no AP answering | Hidden-SSID configuration, which forces disclosure by design | It is not a client bug; it is the required discovery method for hidden networks |
| Probe bursts tied to screen/location events | Probe activity clusters when the device wakes, moves, or opens Wi-Fi settings | Scanning is state-dependent; a short capture window can miss a verbose client | A silent 5-minute window does not prove a device never probes |
| Randomized scan MAC rotation | Source MAC changes between scan bursts, locally administered bit set | Per-scan randomization is active; tracking a device across bursts by MAC alone is unreliable | It does not prevent association-time identification once the client joins a twin |

PNL hygiene finding pattern: report the PNL exposure per device class as (directed SSIDs observed) / (observation window and device state), with the SSID classes redacted to type (open venue, corporate, home, carrier) in shared reports. Raw PNL lists are privacy-sensitive even for tester devices when the testers use personal hardware - prefer dedicated tester hardware for KARMA/MANA runs for exactly this reason.

### Known-beacon and list-driven attraction

| Method | Mechanism (documented tooling behaviour) | Best condition | Reporting caution |
|---|---|---|---|
| Known-beacon / known-SSID list response | The twin is configured with a list of common venue, carrier, hotel, and corporate SSIDs and answers or beacons as those networks (a long-standing Wi-Fi Pineapple and hostapd-mana style workflow) | Fleets with long-lived saved open profiles from travel | A hit proves that specific saved profile existed; it does not prove general probe disclosure |
| Beacon flooding for selection pressure | Many SSIDs beaconed at once so a scanning client finds a familiar name in the list | Lab demonstration of PNL breadth | High bystander and spectrum cost; shielded lab only, and the flood itself is trivially detected |
| Single-SSID patient twin | One faithful twin, low power, long window | Honest measurement of natural roaming in the authorized area | Slow; resist accelerating with unauthorized deauth or power escalation |
| Twin plus legitimate-AP shadowing | Twin follows the real AP channel changes (for example DFS moves) during the run | Testing whether channel-following is needed for the roam finding | Record each channel move; a twin left on the old channel silently ends the test |

### Chaining map - how twin techniques combine in exercises

| Chain | Sequence | Added proof over the plain twin | Added risk / permission needed |
|---|---|---|---|
| Passive twin only | Survey, twin up, wait | Baseline auto-join and portal behaviour | Lowest; still needs transmit authorization |
| Twin + deauth (tester only) | Deauth tester device, observe reselection | Measures forced-roam behaviour and PMF gaps | Separate deauth permission; tester devices only; PMF-required fleets should fail at link 1 |
| Twin + portal clone | Association, OS portal trigger, test submission | Proves the social/portal layer, not just association | Brand-imitation authorization for the clone fidelity used |
| Twin + rogue RADIUS | Enterprise twin, supplicant attempt, test challenge capture | Proves supplicant validation posture | Test accounts only; challenge material handled as credential material |
| Twin + post-association segmentation check | Tester device associated, then attempts only the authorized reachability checks from the twin segment | Shows what a successful twin position would reach if the twin also routed (modelled, not granted to bystanders) | Never route bystanders; perform reachability only from tester devices and only to named lab targets |
| Twin + detection exercise (purple run) | Twin run with defenders observing in real time and a shared clock | Converts detection claims into timed, reconciled evidence | Requires a defender liaison and a stop word both sides honour |

### Post-association position - scope-limited observations

Once a tester device is associated, the twin operator controls DHCP options, DNS answers, and the gateway position for that device. In authorized exercises the observations are limited to the following, all on tester devices:

| Position | Observation to make | Finding it supports | Hard limit |
|---|---|---|---|
| DHCP | Which gateway, DNS, domain, and lease time the twin can impose; whether the client accepts a pushed domain/search list | Client trust in network-provided configuration | Tester lease pool only |
| DNS | Whether tester lookups are visible in cleartext DNS, and whether the client uses its own encrypted DNS (DoH/DoT or private DNS) that bypasses the twin resolver | Real traffic-visibility expectations after association | Do not log bystander queries; filter by tester MAC/IP |
| Gateway / AiTM position | Whether tester HTTP (lab site only) can be redirected, and whether HTTPS to the lab site produces a blocking warning | T1557.004 follow-on: sniffing/manipulation potential, bounded to lab destinations | No interception of real third-party traffic, even for tester devices, unless explicitly scoped |
| Portal bypass attempts | Whether the tester device reaches the lab marker page without portal submission via a direct IP, a DNS tunnel test endpoint in the lab, or a pre-authorized MAC | Walled-garden correctness of the real portal design (tested on the lab clone) | Lab endpoints only; this tests garden design, not a licence to bypass production portals |
| Client isolation expectation | Whether two tester devices on the twin can reach each other | Whether the real network's client-isolation expectation is understood and can be compared | Tester devices only |

### 6 GHz and Wi-Fi 6E/7 considerations

| Fact | Consequence for twin testing |
|---|---|
| 6 GHz operation requires WPA3 or OWE and PMF; WPA2 and open-without-OWE are not permitted on the band | Legacy plain twins have no faithful 6 GHz form; a 6 GHz finding is about OWE/WPA3 behaviour only |
| Discovery on 6 GHz uses mechanisms such as Reduced Neighbor Reports, FILS discovery, and out-of-band discovery via 2.4/5 GHz | A twin visible only on 6 GHz may never be discovered the way a 2.4 GHz twin is; test discovery explicitly |
| Many clients still prefer 5 GHz for known networks and use 6 GHz opportunistically | A 2.4/5 GHz-only exercise can still represent most real roaming risk; state the bands actually tested |
| Regulatory transmit rules differ on 6 GHz (for example low-power indoor constraints in many jurisdictions) | Record the regulatory domain and power class in the twin configuration record |

### Twin fidelity failure catalogue

| Failure | Symptom in the run | Root cause class | Fix or report |
|---|---|---|---|
| No associations at all | Beacons visible, zero association attempts | Security/profile mismatch, band mismatch, or clients simply not roaming in the window | Verify with a tester device forced to forget and rejoin manually; if manual join works, the finding is about auto-join, not twin construction |
| Associations but no portal | Tester device associated, no portal sheet, traffic to lab marker fails closed | OS detection probe answered incorrectly (fake success) or DNS not resolving portal names | Correct the probe answers deliberately for the portal objective and re-run |
| Portal opens but login loops | Test submission returns to the login page | Session binding or post-submit redirect mishandled in the clone | This is a clone defect unless the real portal loops the same way; compare against the real flow |
| Enterprise clients ignore the twin | No EAP attempts logged | Passpoint/profile selection never considered the twin, BSSID or realm mismatch, or clients not in range/state | Confirm a tester supplicant manually selecting the SSID starts EAP; separate discovery failure from validation success |
| KARMA answers, nobody joins | Probe responses sent, no associations | Modern clients probing with randomized identities they will not complete on, or security mismatch on the answered SSID | Count probe responses and associations separately; the gap itself is the modern-client finding |
| Detection fires on setup, not on the twin | Alert timestamps precede twin-up | Survey tooling, a second interface beaconing early, or a misconfigured rehearsal twin | Reconcile clocks and interfaces before claiming a detection time |


### Pre-run survey checklist (passive only)

| Item | Record | Skip risk |
|---|---|---|
| All SSIDs visible from the test position, with BSSID, channel, band, RSN summary | Full survey export, not just the target SSID | A neighbouring tenant SSID with the same name turns the run into a third-party test |
| Real AP signal at each tester position | RSSI per position and band | Without it, roam thresholds cannot be interpreted or reproduced |
| Client population estimate per SSID | Associated-client counts from the survey, no payload inspection | Underestimates bystander exposure and the disconnect/purge workload |
| Existing rogue alerts during survey alone | Whether mere survey tooling triggered anything | Establishes the detection baseline before the twin exists |
| Spectrum/channel utilization per candidate channel | Utilization snapshot at the planned run time of day | A channel clean at 09:00 and saturated at 12:00 changes association and portal timing |
| Physical spill map | Where the twin at planned power is still audible (corridor, floor above/below, street) | The authorization covers a location; the radio covers a volume - the map reconciles them |

### Portal clone exercise variants (authorized scope only)

| Variant | What is cloned | Proof objective | Scope note |
|---|---|---|---|
| Full visual clone | Layout, wording, flow, and error behaviour of the real portal | Strongest indistinguishability proof | Requires explicit brand/trade-dress approval from the authorizer |
| Flow clone, neutral branding | Same steps and fields, generic branding | Proves the flow trains users to submit, without brand imitation | Preferred default when brand approval is absent |
| Field-set clone only | Same requested fields (for example email + password vs room + surname) on a minimal page | Proves the field set itself is the risk, independent of artwork | Pairs well with user-education remediation about what the real portal never asks |
| Terms-only / click-through clone | No credential fields; a single accept step | Shows that click-through portals prove position only - there is no credential to harvest | Calibrates severity honestly for venues with no portal credentials |
| Social-login style clone | Buttons mimicking email/social sign-in choices the real portal offers | Tests whether testers choose and complete a social-style flow on a clone (test accounts only) | Never connect the clone to a real identity provider; the flow ends at the test submission log |
| Voucher-sale / upsell clone | A paid-access upsell step resembling the real portal's | Shows whether payment-adjacent trust transfers to a clone (no real payment is ever taken) | Payment fields are never collected, even for test cards, unless the scope and payment handling are explicitly designed for it |

### Report language - claims that must be scoped

| Unscoped claim (do not write) | Scoped replacement |
|---|---|
| KARMA is dead | Against the tested current phones and laptops no directed probes were observed in the stated window; the tested IoT class still answered - see per-class table |
| WPA3 stops evil twins | WPA3-only with PMF required stopped the deauth-assisted and PSK-twin variants tested; an OWE/open look-alike SSID remained selectable by manual choice |
| Users will fall for the portal | A tester using the labelled test account completed the cloned flow without noticing a difference in the recorded fidelity checks; real-user behaviour was not measured |
| The WIDS does not work | No alert was raised for a [fidelity/power/duration] twin in [location]; the same WIDS alerted in [minutes] for the [other variant] run |
| Enterprise Wi-Fi is vulnerable | The deliberately weakened tester profile produced test-account challenge material; the production-profile tester device refused the rogue certificate |
| The twin captured credentials | The twin captured one labelled test credential submitted by the tester on a tester device; no real credential was collected (see bystander statement) |


### Additional field notes - site, safety, and repeatability

- Rehearse the twin in the lab on the exact adapter, driver, and channel planned for the live floor; a driver that drops AP mode under load is discovered in rehearsal or during the window, and only one of those is acceptable.
- Photograph the physical setup (antenna orientation, position, power source) as part of the twin configuration record; a second run from a different position is a different test.
- Keep a single operator as radio owner for the whole window: one person can transmit, change power, or kill the twin, and everyone else knows who that is.
- Announce twin-up and twin-down on the exercise channel with timestamps; those messages become part of the reconciled timeline.
- If the site has medical, industrial, or safety radio systems, obtain the site safety contact's explicit clearance in the authorization record, not just the IT owner's.
- Treat rain, crowd density, and temporary structures as RF variables: a venue at event capacity absorbs and reflects differently from the empty room surveyed earlier.
- For multi-day retests, repeat the passive survey each day; AP layouts and neighbouring networks change overnight in shared buildings.
- Archive the exact portal clone files used, hashed, with the evidence pack; a later dispute about fidelity is settled by the clone as run, not by a rebuilt version.
- Rotate or delete every test account and voucher at teardown even if no proof was captured; test credentials left alive become an unmonitored back door into the venue flow.
- Record the firmware and driver versions of the twin adapter and the OS builds of every tester device; probe and portal behaviour are version properties, not device-model properties.
- When a client fails to associate for an unknown reason, capture the exact management-frame exchange (auth/assoc response status codes) before changing any twin setting; status codes separate client refusal from twin misconfiguration.
- Status and reason codes worth naming in notes: association response status 30 (refused temporarily) and deauthentication reason 7 (class 3 frame from non-associated station) appear in messy roam environments and are evidence, not noise - record them verbatim rather than paraphrasing.
- Never extend the window informally because the run is finally working; an extension is a new authorization entry with a new end time, recorded before the original window closes.
- If law enforcement, venue security, or a neighbouring tenant challenges the transmitter during the window, kill the twin first and explain second; the authorization record is produced after the radio is silent.
- Debrief the tester users the same day: what they noticed, when, and what they would report - those answers are the user-layer detection evidence and they fade within days.

### Retest and regression patterns

| Change claimed by the owner | Retest that verifies it | Evidence compared |
|---|---|---|
| Certificate validation now enforced by MDM | Repeat the enterprise twin run with a fresh production-profile tester device | Refusal evidence vs the original challenge-capture evidence |
| PMF moved from capable to required | Repeat the authorized deauth link test | Client survival vs the original disconnect record, with RSN capabilities from both runs |
| Open SSIDs pruned from managed fleet | Repeat the plain open twin and KARMA runs | Auto-join count per device class vs the original run |
| WIDS tuning improved | Repeat the timed plain twin at the original fidelity and power | Time-to-detect and classification vs the original timeline |
| Portal now issues one-time vouchers only | Repeat the portal clone exercise and inspect the real portal flow | Field set and voucher lifecycle vs the original flow map |
| User training delivered | Repeat the portal exercise with new tester users drawn from the trained population | Completion vs abandon/report behaviour, reported without overstating a small sample |

### RSN information element byte anatomy

"Twin matched the security type" is not a claim until the RSN element (element ID 48) of the real AP and the twin are compared field by field. The element layout, in order: version (2 octets, little-endian, normally 1), group cipher suite (4 octets), pairwise cipher suite count (2 octets) followed by that many 4-octet suites, AKM suite count (2 octets) followed by that many 4-octet suites, RSN capabilities (2 octets), and optionally PMKID count/list and the group management cipher suite. Every suite selector is a 3-octet OUI plus a 1-octet type; the IEEE OUI is `00-0F-AC`, while legacy WPA uses the vendor element with OUI `00-50-F2` — a twin answering with the wrong element family is fingerprintable before association.

Cipher suite types under `00-0F-AC` that decide twin fidelity:

| Type | Suite | Where it appears | Twin consequence |
|---|---|---|---|
| 2 | TKIP | Legacy WPA/WPA2 mixed mode | Advertising TKIP where the real AP dropped it changes which clients will join and signals a clone to a WIDS |
| 4 | CCMP-128 | The WPA2/WPA3-Enterprise baseline pairwise and group cipher | The default expectation; absence is a mismatch, presence proves nothing alone |
| 6 | BIP-CMAC-128 | Group management cipher when PMF is on | A PMF-claiming twin without a group management cipher is internally inconsistent |
| 8 | GCMP-128 | WPA3-era pairwise/group option | Clients may prefer it; a twin offering only CCMP can still attract them, but the negotiated cipher in the association is the evidence |
| 9 | GCMP-256 | WPA3-Enterprise 192-bit mode | Required with AKM 12; offering AKM 12 with CCMP-128 is a configuration no real deployment should produce |
| 10 | CCMP-256 | 192-bit mode alternative | Same consistency check as GCMP-256 |
| 11–13 | BIP-GMAC-128, BIP-GMAC-256, BIP-CMAC-256 | Group management ciphers for stronger PMF | Match the real AP's choice; PMF strength is part of the fingerprint |

AKM suite types under `00-0F-AC` that decide what the client will attempt:

| Type | AKM | Client behaviour the twin inherits |
|---|---|---|
| 1 | 802.1X (SHA-1 key derivation) | Full EAP exchange; the enterprise-twin surface |
| 2 | PSK | 4-way handshake against the passphrase-derived PMK; a twin without the passphrase cannot complete it |
| 3 / 4 | FT-802.1X / FT-PSK | Fast BSS Transition variants; roaming clients may attempt FT authentication instead of a full exchange |
| 5 | 802.1X with SHA-256 | WPA3-Enterprise (non-192-bit) expectation; transition mode advertises 1 and 5 together |
| 6 | PSK with SHA-256 | Management-frame-protection-capable PSK variant seen on some enterprise-grade PSK deployments |
| 8 | SAE | WPA3-Personal; the twin must run the SAE commit/confirm exchange, and PMF is required |
| 9 | FT-SAE | SAE with fast transition; roaming behaviour differs from plain SAE |
| 12 | 802.1X, CNSA suite (SHA-384) | WPA3-Enterprise 192-bit; restricted EAP methods and ciphers, no transition fallback |
| 18 | OWE | Enhanced Open; unauthenticated Diffie-Hellman, PMF required, no credential to capture — the finding class is interception position, not password theft |
| 24 | SAE with variable hash (Wi-Fi 7 era) | Hash-to-element SAE variants; a twin built on older tooling may not even parse what the client expects |

RSN capabilities bits worth quoting in run notes: bit 6 MFPR (PMF required) and bit 7 MFPC (PMF capable) decide whether forged deauthentication can work at all; bit 0 preauthentication and bit 9 peer-key are legacy features whose presence on a twin but not the real AP is a clone tell; bits 2–3 and 4–5 are the PTKSA/GTKSA replay-counter fields. The comparison discipline: extract the RSN element from a beacon of the real BSS and from the twin, decode both with the parser below, and attach the diff to the run record. Any field the twin could not match is listed as a known fidelity gap, so a client that refused the twin is interpreted correctly — refusal may prove the gap mattered, not that clients are safe.

### Roaming assistance: 802.11k, 802.11v, 802.11r and the twin

Modern clients do not roam on signal strength alone, and a twin exercise that ignores roaming assistance measures a network that no longer exists.

| Mechanism | What it does | Twin-exercise implication |
|---|---|---|
| 802.11k neighbor report | The serving AP hands the client a list of neighbor BSSIDs with channels, so the client scans only plausible channels instead of sweeping every band | A twin on a channel the neighbor report never mentions may be discovered late or never; record whether the twin's channel was in the real AP's neighbor list before claiming clients "resisted" |
| 802.11v BSS Transition Management (BTM) | The AP suggests candidate BSSs, optionally with a disassociation-imminent warning; the client decides whether to comply | Load-balancing and band-steering BTM requests from the real infrastructure can push tester clients around during a run; log BTM frames so a roam is not credited to the twin |
| 802.11r Fast BSS Transition (FT) | Within a mobility domain, PMK-R0/PMK-R1 key hierarchy lets the client roam with a shortened exchange folded into authentication/reassociation, over-the-air or over-the-DS | An FT-capable client approaching a twin that cannot do FT falls back to a full authentication — or refuses; either outcome is a distinct test result from a non-FT client associating cleanly |
| PMK caching / opportunistic key caching | The client reuses a cached PMK (identified by PMKID) with an AP it authenticated to before, skipping full EAP | A twin presenting the right BSSID may be offered a PMKID for a PMK it does not hold; the subsequent handshake failure pattern is evidence about cache behaviour, and PMKID exposure itself is recorded, not harvested beyond scope |
| Client-side scoring | Drivers weigh RSSI, band, channel width, security type, prior success, and sometimes throughput history | Two tester devices at the same spot legitimately make different choices; report per-device, per-OS-build outcomes and never average them into a fleet claim |

Test design that respects this: fix the tester client's starting association (which real BSS, which band), walk a defined path or attenuate in defined steps, and timestamp every scan, probe, BTM request, and association attempt. The question "did the twin attract the client" then decomposes into discoverable, considered, attempted, completed — four different verdicts with four different fixes.

### Captive-portal API (RFC 8908 / RFC 8910): the modern portal surface

Portal detection is no longer only "fetch a known URL and see if it redirects". RFC 8910 lets the network advertise a Captive Portal API endpoint through DHCPv4 option 114, DHCPv6 option 103, or the IPv6 Router Advertisement option type 37; the URI points at the RFC 8908 API, which the client queries over HTTPS and which answers JSON (`application/captive+json`) with fields including `captive` (boolean, required), `user-portal-url`, `venue-info-url`, `seconds-remaining`, `bytes-remaining`, and `can-extend-session`.

What this changes for twin exercises:

- A twin that clones the portal page but not the API discovery options produces a different client experience from the real network: supporting clients fall back to legacy probing, open the portal later, or show a different sign-in sheet. That divergence is a fidelity gap to record, and on the defence side it is a detection signal.
- The API is HTTPS with normal certificate validation, so a twin cannot impersonate the real API endpoint without a certificate the client trusts; a twin advertising its own API URI is making a claim the client can check against the venue's expected domain only if the client or user knows it — most do not, which is precisely the social-engineering residue to report honestly.
- Defence verification: confirm the legitimate network actually sends option 114/103/RA-37 consistently across DHCP servers and relays, that the API's `captive` state flips correctly after authentication, and that clients in the fleet consume it. A guest network still relying purely on HTTP interception in 2026 is leaving both usability and detection value on the table.
- Evidence: capture the DHCP offer/ACK and RA the tester client received from both real and twin networks, plus the API response before and after the tester-credential sign-in. Option-level diffs belong in the run record beside the portal screenshots.

### Detection engineering: joins that catch a twin

Single-signal WIDS alerts ("duplicate SSID seen") drown in neighbouring networks. The joins below are what separate a twin from background RF; each is buildable from controller, DHCP, RADIUS, and client telemetry the client already owns.

| Join | Logic | Why it discriminates |
|---|---|---|
| SSID + RSN fingerprint | Alert when a BSSID broadcasting a corporate SSID presents an RSN element (AKM set, cipher set, MFPC/MFPR) that matches no authorised AP profile | Neighbours reuse names; they rarely reuse your exact security profile, and a twin that cannot match it is caught by the mismatch |
| BSSID inventory + first-seen | New BSSID for a known SSID, first seen inside the sensor footprint, sustained beyond a short threshold | Catches faithful clones too; the threshold and footprint keep drive-by hotspots out |
| DHCP server identity | Clients on the corporate SSID receiving leases from a server/MAC outside the authorised DHCP set, or option 114 pointing at an unknown API URI | A twin must serve DHCP to be useful; its server identity is hard to make legitimate |
| RADIUS authentication geography | Successful or failed EAP authentications for the corporate SSID that never touched the real RADIUS, inferred from client reports or missing accounting where association was observed | The enterprise twin's whole purpose leaves an accounting-shaped hole |
| Client-reported BSSID vs controller view | MDM/endpoint agent reports association to a BSSID the controller has never managed, for a managed SSID | Ground truth from the victim side; works even where sensor coverage is thin |
| Portal/API domain watch | Guest clients resolving or contacting portal domains outside the authorised portal set shortly after association | Catches portal clones that passed the RF checks |

Tune each join on the exercise itself: the twin run is labelled ground truth, so report which joins fired, at what delay from twin-up, and which stayed silent. A detection section that only lists product features, without the exercise-derived firing record, has not been tested.

### Offline evidence decoder: RSN element parser

Feed it the RSN element value bytes (after element ID 48 and length) copied from a capture of an authorised BSS. It parses only; it transmits nothing.

```python
#!/usr/bin/env python3
"""Decode an 802.11 RSN information element value from hex."""
import sys

CIPHERS = {0: "Use group cipher", 1: "WEP-40", 2: "TKIP", 4: "CCMP-128",
           5: "WEP-104", 6: "BIP-CMAC-128", 7: "Group traffic not allowed",
           8: "GCMP-128", 9: "GCMP-256", 10: "CCMP-256",
           11: "BIP-GMAC-128", 12: "BIP-GMAC-256", 13: "BIP-CMAC-256"}
AKMS = {1: "802.1X (SHA-1)", 2: "PSK", 3: "FT-802.1X", 4: "FT-PSK",
        5: "802.1X (SHA-256)", 6: "PSK (SHA-256)", 7: "TDLS", 8: "SAE",
        9: "FT-SAE", 12: "802.1X CNSA (SHA-384)", 18: "OWE",
        24: "SAE variable hash"}

def suite(raw: bytes, names: dict) -> str:
    oui = "-".join(f"{b:02X}" for b in raw[:3])
    return f"{oui}:{raw[3]} ({names.get(raw[3], 'unknown')})" if oui == "00-0F-AC" \
        else f"{oui}:{raw[3]} (non-IEEE OUI)"

def parse_rsn(data: bytes) -> dict:
    if len(data) < 8:
        raise ValueError("RSN element too short")
    pos = 0
    version = int.from_bytes(data[pos:pos + 2], "little"); pos += 2
    group = suite(data[pos:pos + 4], CIPHERS); pos += 4
    def suite_list(pos, names):
        if pos + 2 > len(data):
            raise ValueError("truncated suite count")
        count = int.from_bytes(data[pos:pos + 2], "little"); pos += 2
        if pos + 4 * count > len(data):
            raise ValueError("truncated suite list")
        out = [suite(data[pos + 4 * i:pos + 4 * i + 4], names) for i in range(count)]
        return out, pos + 4 * count
    pairwise, pos = suite_list(pos, CIPHERS)
    akms, pos = suite_list(pos, AKMS)
    caps = int.from_bytes(data[pos:pos + 2], "little") if pos + 2 <= len(data) else 0
    return {"version": version, "group_cipher": group,
            "pairwise_ciphers": pairwise, "akm_suites": akms,
            "mfpr_pmf_required": bool(caps & 0x0040),
            "mfpc_pmf_capable": bool(caps & 0x0080),
            "preauthentication": bool(caps & 0x0001)}

if __name__ == "__main__":
    raw = bytes.fromhex(sys.argv[1].replace(":", "").replace(" ", ""))
    for key, value in parse_rsn(raw).items():
        print(f"{key}: {value}")
```

Example: `0100 000fac04 0100 000fac04 0100 000fac08 c000` decodes as version 1, CCMP-128 group and pairwise, AKM 8 (SAE), MFPC and MFPR both set — a WPA3-Personal-only profile. The same SSID decoded as AKM 2 with capabilities `0000` is a WPA2-PSK, PMF-off profile; a client that joins the second while configured for the first has demonstrated a downgrade acceptance that no screenshot of a network list could prove. Attach both decodings, real and twin, to every run record.

### Measurement protocol: sample size and statistical honesty

Twin results are behavioural statistics, and small samples lie confidently. One tester phone joining once proves that phone, that profile, that spot, that minute — nothing about a fleet. Design the run so the numbers can carry the claim:

- **Define the unit before the run.** A trial is one tester device, with a named OS build and network profile, starting from a defined state (associated to a named real BSS, or unassociated with the SSID saved), exposed to the twin for a defined window. Changing any element mid-run starts a new trial series, not a continuation.
- **Report denominators, always.** "3 of 12 trials associated, 2 of those completed the portal proof" is evidence; "clients were attracted" is marketing. Every rate in the report carries its numerator, denominator, and the device/profile mix behind it.
- **Respect small-sample width.** With 5 trials and 1 association, the true rate is consistent with anything from rare to common; say so, or run more trials. As a floor, a fleet-level claim wants double-digit trials across at least two device classes and two OS builds — or the claim is scoped down to what was actually tested.
- **Separate the funnel stages.** Discovered the twin, attempted association, completed association, obtained DHCP, reached the portal/API, submitted the tester credential, roamed back to the real network: each stage has its own count and its own fix. Collapsing the funnel into joined/did-not-join destroys the diagnostic value the exercise was bought for.
- **Control the confounders you can, log the ones you cannot.** Twin transmit power, channel, distance/attenuation, real-AP load, and time of day are recorded per trial; neighbouring networks on the same channel, infrastructure BTM steering, and client battery-saver scan throttling are logged when observed. A result that flips between morning and afternoon runs is a finding about variability, not an embarrassment to average away.
- **Pre-commit the stop rules.** Trial count, window length, and the incidental-association response are fixed in the authorization record before the twin transmits, so a dramatic early success cannot silently extend the exercise into unapproved scope.

| Claim the client wants | Minimum honest evidence |
|---|---|
| "Our managed laptops resist the corporate twin" | Double-digit trials on the managed build/profile, funnel counts per stage, RSN diff attached, detection firing record |
| "Guests will type credentials into a cloned portal" | Tester-credential submissions across device classes, portal/API fidelity gaps listed, time-to-portal per trial |
| "The WIDS catches this" | Labelled twin-up timestamp vs each detection join's firing timestamp, plus the silent joins named |
| "It only worked because of signal strength" | Attenuation/distance series showing where attraction starts and stops, per device class |

## Tooling
> [!TIP]
> Tooling is described by role and concept. Use the standard, well-known open-source wireless tooling your distribution provides; do not trust a tool list that hardcodes local paths, and verify every tool's monitor and injection capabilities against your adapter before the window opens.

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


### Adapter and radio selection - practical criteria

| Criterion | Why it matters for a twin | Pre-flight check |
|---|---|---|
| AP/master mode support in the driver | Monitor mode alone cannot beacon or associate clients as a twin | Confirm the adapter lists AP mode and successfully hosts a test SSID in the lab |
| Injection support on a second radio | Deauth-assisted tests (when separately authorized) and WIPS-style observation need a radio that is not hosting | Confirm injection on the watching interface while the twin is up |
| Band and channel-width support | A 2.4 GHz-only adapter cannot test 5/6 GHz selection, band steering, or wide channels | List supported bands/widths and match them to the test cases planned |
| Regulatory domain correctness | Transmit power, DFS channels, and 6 GHz availability are set by the configured domain | Record the domain in the twin record; a wrong domain invalidates power claims |
| Antenna and attenuation kit | Controlling spill is a scope control, not a convenience | Rehearse the lowest power that reaches the tester position and log it |
| Clock discipline | Detection timing reconciles twin, capture, and WIDS clocks | Sync all clocks to one source before twin-up and note the check in the log |

### Framework behaviour notes (concepts, not endorsements)

| Framework class | Documented behaviour to expect | Operational caution |
|---|---|---|
| hostapd (upstream) | Standards-based software AP: beaconing, RSN configuration, 802.1X/EAP via internal or external RADIUS | No KARMA/MANA probe-response behaviour; a plain twin only |
| hostapd-mana / MANA toolkit | Adds probe-response (KARMA/MANA, loud/selective), rogue EAP logging, and credential logging to files/pipes consumed by companion tooling | Locate every credential output file/pipe before the run; those stores are part of teardown purge |
| hostapd-wpe lineage | Rogue enterprise AP patched to log MSCHAPv2 challenge-response material in crackable formats | Same credential-store discipline; crack only test-account material and only when scoped |
| EAPHammer-class suites | Orchestrates rogue enterprise AP, certificate generation, and portal/hostile variants | Suite defaults may enable more than the scope allows; disable and document every unused module |
| Wifiphisher / airgeddon-class suites | Orchestrate twin, deauth, DHCP/DNS, and portal templates together | Template portals may imitate brands beyond the authorized fidelity; replace or approve templates explicitly |
| Wi-Fi Pineapple-class portable devices | Self-contained probe-responsive twin and portal platform; the same class of device appears in ATT&CK procedure examples and the AFP case | Portable form factor raises spill and loss risk; tether the run to the authorized location and window |
| airbase-ng (Aircrack-ng suite) | Simple software AP with probe-response options, historically used for basic twins and KARMA demonstrations | Limited enterprise and modern RSN support compared with hostapd-based stacks; verify the exact security profile it can advertise before relying on a result |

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


### Timing metrics to report for every run

| Metric | Definition | Why reviewers need it |
|---|---|---|
| Twin-up to first probe response | Time from first beacon to the first KARMA/MANA response sent | Separates attraction latency from client behaviour |
| Twin-up to first association | Time to the first tester association, per device class | The headline reachability number, meaningless without device class |
| Association to portal presentation | Time from association to the OS portal sheet or browser redirect | Shows whether DHCP/DNS/probe handling, not just association, worked |
| Portal presentation to test submission | Time for the tester to complete the labelled test flow | Fidelity signal: a much slower clone flow suggests visible differences |
| Twin-up to first detection | Time to the first defender alert of any kind | Detection headline; must be reconciled with defender logs |
| Detection to containment | Time from alert to an effective containment or shutdown decision | Response quality, distinct from detection speed |
| Bystander count and handling time | Number of non-tester associations and time to disconnect each | Safety record for the run; any number above zero needs the purge note |

### Finding templates by variant

| Variant | Evidence sentence pattern | Finding sentence pattern |
|---|---|---|
| Plain twin | At T+Xm a tester [device class, OS/profile] associated to the twin advertising [SSID] at [power/channel] while the real AP remained visible | Devices of this class select an unauthenticated look-alike of [SSID] in [location] with no warning shown |
| KARMA/MANA | The twin answered directed probes for [SSID classes] from [device class]; [n] associations followed | [Device class] still discloses and auto-joins remembered SSIDs; modern classes in the same run did/did not, as listed |
| Portal clone | The tester submitted the labelled test credential to the clone at T+Xm; the log line is masked and retained as [artifact] | A user cannot distinguish the clone in the tested flow, and the real portal's credential has [reuse value statement] |
| Enterprise twin | The tester supplicant with [profile description] [refused / completed] the tunnel and [did / did not] produce challenge-response material for the test account | Supplicant validation [holds / fails in the named configuration]; fleet scope is [proven scope, not assumed scope] |
| Detection | The twin ran from T+0 to T+Xm at [fidelity/power]; alerts were [list or silence per control] | Detection [meets / misses] the site expectation for a twin of this fidelity, for the reasons in the timeline |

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


### Defence verification checklist (exercise-derived)

| Claimed defence | Verification exercise | Pass evidence | Fail evidence |
|---|---|---|---|
| Supplicant validates RADIUS server certificate | Rogue enterprise twin with untrusted self-signed certificate against a production-profile tester device | Supplicant blocks with no user override; capture/log excerpt retained | Tunnel completes or a click-through exists and is used |
| PMF required on the fleet SSID | Authorized deauth attempt against a tester device on that SSID | Forged deauth discarded; association survives; SA Query behaviour logged if triggered | Client disconnects on forged frames |
| Auto-join to open networks disabled by policy | Plain open twin of a saved open SSID in the lab | Managed tester device does not auto-join; manual join warns per policy | Silent auto-join by a managed device |
| WIDS alerts on rogue SSID/BSSID | Timed plain twin run with a shared clock | Alert within the site target time, correctly classified, with an owner assigned | No alert, misclassification, or alert with no owner after the window |
| WIPS containment is safe | Containment triggered during a run with a legitimate tester AP nearby | Only rogue clients disrupted; legitimate associations unaffected | Legitimate clients deauthenticated or a production AP flagged as rogue |
| Portal issues only low-value credentials | Portal design review plus clone exercise with a test voucher | Voucher is one-time, short-lived, network-only | Portal asks for or accepts reusable email/corporate credentials |
| User reporting path works | Tester user reports the clone through normal channels during the run | Helpdesk recognizes the pattern, escalates, and the report is timed | Report filed as a generic connectivity complaint with no escalation |
| Passpoint profiles validate network identity | Twin attempting to be selected by a provisioned Passpoint tester profile | Profile ignores or rejects the twin at discovery/selection | Profile associates and authenticates to the twin |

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

- Confusing a rogue AP (any unauthorized AP, including a well-meaning employee travel router plugged into the LAN) with an evil twin (a deliberate impersonation of a known SSID): the detection, intent, and remediation differ, and the report must classify which was actually demonstrated.
- Testing only the band the twin adapter supports best and reporting a fleet-wide result; band coverage is part of the result.
- Treating a captive-portal HTTP 200/204 mishandling as a twin failure when the twin was configured for a different objective (attraction vs portal) - state the objective per run.
- Logging the full PNL of a personal device used as a tester and publishing it in the report appendix; PNL data is privacy-sensitive and is summarized by class.
- Assuming a certificate warning seen once will be seen by every user; warning behaviour differs by OS, browser, supplicant, and whether a previous click-through was cached.
- Forgetting that the twin itself needs a teardown verification on every radio used, including the watching radio if it ever transmitted a probe response during Mana runs.

## Self-check
Every named technique in this file is real and sourceable; nothing is invented for length.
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

- [ ] Bands, channels, and power levels tested are stated per run, and untested bands are listed as untested.
- [ ] KARMA/MANA results are reported per device class with OS build and profile, never as a single fleet claim.
- [ ] PMF status (disabled, capable, required) of the real SSID is recorded from beacon evidence for every deauth-related claim.
- [ ] Enterprise results separate production-profile devices from deliberately weakened tester profiles.
- [ ] Portal proof names the surface (OS sheet, Android sign-in, full browser) for every artifact.

## Sources & references
- MITRE ATT&CK Enterprise, Adversary-in-the-Middle: Evil Twin (T1557.004), including mitigations M1031 and M1017 and detection guidance for rogue APs advertising legitimate SSIDs.
- IEEE 802.11w Protected Management Frames (PMF) as integrated into the Wi-Fi Alliance WPA3 specification; PMF required for WPA3 and for 6 GHz operation, optional under WPA2.
- Wi-Fi Alliance WPA3 and Enhanced Open specifications; IETF RFC 8110, Opportunistic Wireless Encryption (OWE).
- IETF RFC 3748 (EAP), RFC 5216 (EAP-TLS), RFC 9190 (EAP-TLS 1.3) and the PEAP / EAP-TTLS practice of tunnelling MSCHAPv2 or PAP inside TLS with server-certificate validation as the decisive control.
- SensePost MANA and hostapd-mana documentation and configuration references: KARMA/MANA probe-response behaviour, loud vs selective modes, and the embedded rogue EAP server logging challenge-response material.
- hostapd and wpa_supplicant project documentation (w1.fi) for host AP configuration, RSN capabilities (MFPC/MFPR), and supplicant server-certificate validation settings.
- hostapd-wpe and EAPHammer tooling documentation as behaviour references for rogue RADIUS, PEAP/MSCHAPv2 capture, and GTC downgrade requests.
- Australian Federal Police media releases (28 June 2024 charge; 28 November 2025 sentencing) on evil-twin networks at Perth, Melbourne, and Adelaide airports and on domestic flights using a portable wireless device, probe-responsive matching networks, and fake sign-in portals.
- Vanhoef and Ronen, Dragonblood research (2019) on WPA3-SAE and transition-mode downgrade/side-channel issues.
- Marlinspike (2012) public analysis reducing MSCHAPv2 challenge-response recovery to DES-strength offline attack.
- HackTricks wireless / rogue AP practitioner notes and DEF CON wireless-village research lineage on KARMA, MANA, and captive-portal exercises, used as practitioner corroboration rather than primary authority.
- NIST SP 800-153, Guide to Wireless Local Area Network Security, for WIDS/WIPS monitoring and rogue-AP response guidance.
- Vendor OS documentation and observed behaviour for captive-portal detection (Android connectivity checks, Apple Captive Network Assistant, Microsoft NCSI) and for per-network/per-scan MAC randomization and probe suppression in current Android, iOS, and Windows clients.

- Vendor documentation for current client operating systems on Wi-Fi scanning, MAC randomization, and captive-portal handling, consulted per exact OS build under test.
- SensePost and practitioner write-ups on the original KARMA work (mid-2000s) and the MANA refinement presented in 2014, used for lineage and applicability limits rather than current yield claims.
- IEEE 802.11 standard family references for management-frame types, RSN information elements, and status/reason codes quoted in run notes.

- Verified entry points: MITRE ATT&CK T1557.004, Evil Twin
  https://attack.mitre.org/techniques/T1557/004/ · RFC 8110: Opportunistic Wireless Encryption
  https://www.rfc-editor.org/info/rfc8110/ · RFC 3748: Extensible Authentication Protocol (EAP)
  https://www.rfc-editor.org/info/rfc3748/ · RFC 5216: The EAP-TLS Authentication Protocol
  https://www.rfc-editor.org/info/rfc5216/ · RFC 9190: EAP-TLS Authentication Protocol with TLS 1.3
  https://www.rfc-editor.org/info/rfc9190/ · NIST SP 800-153, Guide to Wireless Local Area Network
  Security https://csrc.nist.gov/pubs/sp/800/153/final · Wi-Fi Alliance, Wi-Fi CERTIFIED WPA3
  Technology Overview
  https://www.wi-fi.org/system/files/Wi-Fi_CERTIFIED_WPA3_Technology_Overview_202101.pdf · SensePost
  hostapd-mana https://github.com/sensepost/hostapd-mana · EAPHammer
  https://github.com/s0lst1c3/eaphammer · hostapd (w1.fi) https://w1.fi/hostapd/ · Dragonblood
  https://dragonblood.mathyvanhoef.com/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-evil-twin - rogue AP files, generated and ready.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_evil_twin.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py evil-twin --help
```

Sinopsis: `usage: offensive_evil_twin [-h] [--ssid SSID] [--iface IFACE] [--channel CHANNEL] [--psk PSK] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py evil-twin --ssid 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py evil-twin --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--ssid SSID` | — |
| `--iface IFACE` | — |
| `--channel CHANNEL` | — |
| `--psk PSK` | — |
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
