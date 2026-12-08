---
name: offensive-wpa-enterprise
description: Assess WPA-Enterprise and 802.1X deployments for credential relay, rogue RADIUS, and certificate validation flaws during authorized wireless testing.
---

# WPA Enterprise / 802.1X
Authorized methodology for testing WPA2/WPA3-Enterprise authentication — rogue RADIUS, credential capture and
relay, and EAP certificate abuse — in lab and owned networks only.

## Overview

WPA-Enterprise replaces a shared pre-shared key (PSK) with per-user authentication built on IEEE 802.1X and the
Extensible Authentication Protocol (EAP). Three roles participate in every association:

- **Supplicant** — the client device (laptop, phone, IoT node) that presents an identity and credentials.
- **Authenticator** — the access point or wireless controller that passes EAP traffic between supplicant and authentication server and opens the port only after success.
- **Authentication server** — usually a RADIUS server (FreeRADIUS, Microsoft NPS, Cisco ISE, Aruba ClearPass) that validates credentials against a directory such as Active Directory or LDAP and returns the Pairwise Master Key (PMK) material to the authenticator.

Unlike WPA-Personal, there is no single password to crack. The attack surface is the *authentication exchange
itself*: which EAP method is negotiated, how the client validates the server certificate, what inner credential is
exposed, and whether that credential can be replayed, cracked offline, or relayed to a real service.

Common EAP methods encountered in the field:

| Method | Transport | Inner credential | Server cert required | Client cert required |
| --- | --- | --- | --- | --- |
| EAP-TLS | TLS tunnel | Certificate | Yes | Yes |
| PEAP-MSCHAPv2 | TLS tunnel | Username + MS-CHAPv2 challenge/response | Yes | No |
| EAP-TTLS/PAP | TLS tunnel | Username + cleartext password inside tunnel | Yes | No |
| EAP-TTLS/MSCHAPv2 | TLS tunnel | Username + MS-CHAPv2 | Yes | No |
| PEAP-GTC | TLS tunnel | Username + token / password | Yes | No |
| EAP-FAST | TLS / PAC | Username + MS-CHAPv2 or GTC | Optional | No |
| LEAP | No tunnel | MS-CHAPv1-derived response | No | No |
| EAP-MD5 | No tunnel | MD5 challenge/response | No | No |

The security of tunnelled methods (PEAP, EAP-TTLS, EAP-FAST) rests almost entirely on one client-side behaviour:
*does the supplicant strictly validate the RADIUS server certificate before sending the inner credential?* When
validation is absent, set to "do not validate", pinned to the wrong CA, or bypassable by a user prompt, an attacker
who can present a plausible SSID and RADIUS endpoint can harvest credentials without ever touching the real
infrastructure.

Enterprise testing therefore splits into three families:

1. **Credential capture via evil-twin RADIUS** — stand up a rogue AP and RADIUS server, lure supplicants to associate, collect inner authentication material.
2. **Credential relay** — forward a captured or live authentication exchange toward a legitimate service where the credential format permits it, instead of cracking it.
3. **Certificate abuse** — exploit weak enrolment, over-privileged client certificates, missing revocation checks, or CA trust errors in EAP-TLS deployments that appear strong on paper.

A fourth, supporting activity runs through all three: passive reconnaissance of EAP identities, methods, and
certificate details leaked before the tunnel is established.

This skill is written for authorized testing only: a lab you built, a network you own, or a network covered by a
signed engagement with explicit wireless scope. Enterprise authentication testing is noisy and disruptive by nature
— clients will fail authentication, helpdesk tickets may fire, and account lockouts can occur. Plan for that impact
before transmitting a single frame.

## When to use

Use this skill when:

- The engagement scope explicitly includes wireless networks and the target SSID uses WPA2-Enterprise or WPA3-Enterprise (802.1X).
- A client asks whether domain credentials can be harvested over the air from their corporate WLAN.
- You need to validate whether managed devices enforce RADIUS server certificate validation, and whether unmanaged / BYOD devices do not.
- An EAP-TLS deployment needs review: enrolment flow, certificate templates, revocation, and private-key storage on endpoints.
- A previous finding reported "PEAP enabled" and you must determine actual exploitability rather than repeat a scanner label.
- You are building a lab replica of an enterprise WLAN to rehearse detection and response for rogue AP / rogue RADIUS activity.
- A red-team objective requires initial access and the wireless edge is in scope as an entry point to the internal network.

Do not use this skill when:

- The SSID is WPA-Personal / PSK only — there is no 802.1X exchange to test; use a PSK handshake / PMKID methodology instead.
- Scope covers wired 802.1X only and wireless is excluded, or the reverse. Confirm which medium is authorized before testing either.
- You cannot obtain written permission naming the SSIDs, sites, and time windows. Verbal approval is not sufficient for active rogue-AP work.
- The target is a shared or neighbouring tenant network in the same building. Enterprise SSIDs bleed across floors; scoping by SSID alone without BSSID and site confirmation risks testing a stranger's network.
- The client cannot tolerate authentication disruption during the window (for example a hospital ward or production floor). Propose a lab replica or an after-hours window instead.

## Authorization & scope

Record target, scope, and permission BEFORE any active step. Passive listening also requires authorization in many
jurisdictions and under most engagement contracts — do not treat "I only listened" as exempt.

Before testing, capture and store the following in the engagement record:

| Item | What to record |
| --- | --- |
| Authorizing party | Name, role, and contact of the person who can authorize wireless testing |
| Permission artefact | Signed rules of engagement, SOW reference, or ticket ID |
| Target SSIDs | Exact SSID strings, including hidden SSIDs if in scope |
| Target BSSIDs / APs | MAC addresses or controller inventory where available |
| Sites | Physical addresses and floors where testing may occur |
| Time windows | Dates, start/end times, and blackout periods |
| Permitted techniques | Evil twin allowed? Deauthentication allowed? Relay attempts allowed? |
| Prohibited techniques | Explicit exclusions, e.g. no testing against executive or guest devices |
| Credential handling | How captured credentials are stored, who may view them, when they are destroyed |
| Lockout policy | Agreed threshold and stop condition if accounts begin to lock |
| Emergency contact | Person who can halt testing immediately |
| Detection contact | SOC / network team contact, and whether they are pre-notified or blind |

Scope rules for this skill:

- Test only SSIDs and sites named in the permission artefact. If a client device from an out-of-scope SSID associates to your rogue AP by accident, stop, discard its material, and note the event.
- Never retain real user passwords longer than the engagement requires. Prefer storing hashes / challenge-response pairs with usernames redacted in working notes; move full material to the agreed secure evidence store only.
- Never use a captured credential against a system outside scope. Validating a credential against the in-scope RADIUS or directory for proof is different from logging into mail, VPN, or file shares — the latter needs its own explicit authorization.
- Deauthentication, if used at all, must be explicitly permitted, rate-limited, and targeted at test devices first. Many engagements prohibit it outright; the methodology below works without it by relying on natural roaming and new associations.
- If testing uncovers credentials for a third party (contractor, neighbouring tenant), halt that line of testing and escalate to the authorizing party before proceeding.

Pre-flight confirmation checklist:

- [ ] Permission artefact is signed and the window is currently open.
- [ ] Test devices (supplicant laptops / phones) are owned by the testing team or the client test pool.
- [ ] Test accounts are provisioned and marked as test accounts where the client requires it.
- [ ] Evidence storage location and encryption are confirmed.
- [ ] Stop conditions and emergency contact are printed / pinned for everyone on the test team.

## Workflow

The workflow is phased. Do not skip Phase 0 or Phase 1: most failed enterprise wireless tests fail because the
tester transmitted a rogue AP before understanding which EAP methods and certificate settings the real network
uses.

### Phase 0 — Authorization and safety setup

1. Confirm the scope record from the previous section is complete.
2. Agree stop conditions: number of helpdesk tickets, lockout count, or a single call from the emergency contact halts active work.
3. Prepare an isolated lab bench first: one test AP, one test RADIUS server, one test supplicant. Prove your tooling there before taking it on site.
4. Decide credential handling: encrypted evidence volume, naming convention, redaction rule for reports, destruction date.
5. Coordinate RF practicalities: which channels you may use, maximum transmit power, and where the rogue AP may physically sit.

### Phase 1 — Passive reconnaissance

Goal: learn the target's EAP posture without transmitting.

1. Survey the RF environment: SSIDs, BSSIDs, channels, signal levels, encryption suites (AKM suites in RSN information elements tell you 802.1X vs PSK vs SAE), and whether management frame protection (802.11w / PMF) is required, optional, or absent.
2. Record which EAP methods the real RADIUS infrastructure offers. This is observable by associating a *test* supplicant with a test account and logging the negotiation, or from client configuration profiles the client provides.
3. Capture outer identities. The Phase 1 identity response is sent outside the TLS tunnel; note whether users leak full identities (`user@domain`) or use anonymous outer identities (`anonymous@domain`).
4. Note certificate details presented by the real RADIUS server when a test supplicant connects: issuing CA, subject / SAN, validity, key size, signature algorithm. This is your baseline for judging what a client *should* be validating.
5. Inventory client types in scope: managed Windows, managed macOS, iOS, Android, Linux, printers, VoIP phones, IoT. Each validates certificates differently and needs separate coverage.
6. Deliverable from this phase: an EAP posture table (SSID, EAP methods, outer identity behaviour, server cert baseline, PMF state, client populations).

### Phase 2 — Client configuration review

Goal: determine, per client population, whether rogue RADIUS will work and why — before going active.

1. Obtain the deployed supplicant configuration: Group Policy wireless profiles, MDM profiles (Intune, Jamf, etc.), provisioning files, or manual setup guides given to BYOD users.
2. For each profile record: - Validate server certificate: on or off. - Trusted root CA list: specific CA pinned, or "any trusted CA". - Server name check: exact RADIUS hostname(s) required, or none. - User prompt behaviour: can the user accept a new CA / server? - Outer identity setting. - Inner method allowed (MSCHAPv2, GTC, PAP, TLS).
3. Flag high-risk combinations: validation off; validation on but no server-name check; user able to approve trust changes; PAP allowed.
4. Where configuration cannot be obtained (BYOD), plan to test with representative devices configured by following the client's own user instructions exactly as written.
5. Deliverable: a client validation matrix (population x checks above) with predicted susceptibility.

### Phase 3 — Lab replication

Goal: prove the full capture chain against your own supplicants.

1. Build the rogue stack in the lab: AP broadcasting the test SSID, RADIUS server configured to log inner authentication attempts and to accept the exchange far enough to collect material.
2. Connect each test supplicant type. Confirm which associate, which warn, which silently fail, and which present a user prompt.
3. Confirm what material you actually collect per EAP method: cleartext (PAP), challenge/response (MSCHAPv2), or nothing useful (properly validated TLS, EAP-TLS).
4. Practise offline cracking in the lab so on-site time is not wasted tuning wordlists and rules.
5. Practise evidence capture: timestamps, supplicant MAC, identity, method, and result for every attempt, including failures.
6. Do not proceed on site until the lab run produces a clean, repeatable capture against at least one test supplicant that mimics the target configuration.

### Phase 4 — Controlled active test (evil-twin RADIUS)

Goal: measure real-world susceptibility with minimum disruption.

1. Start with test devices and test accounts only, at the agreed site and time. Place the rogue AP where the real signal is weak enough that roaming is natural; do not overpower the production WLAN across a whole floor.
2. Broadcast only the in-scope SSID. Match the real network's channel plan and security parameters closely enough that supplicants will attempt the expected EAP method — mismatched parameters cause silent failures that look like "not vulnerable".
3. Log every association attempt: time, supplicant, outer identity, inner identity if revealed, method, material type collected.
4. If deauthentication is explicitly authorized, use it sparingly and only against test devices to prompt re-association. Otherwise rely on device sleep/wake, roaming, and fresh arrivals.
5. Watch agreed stop signals continuously: helpdesk chatter, lockout counters, SOC contact. Stop on threshold, not after it.
6. Expand from test devices to the broader population only if the engagement explicitly calls for it and Phase 4 steps 1–5 ran clean.

### Phase 5 — Credential validation and cracking

Goal: turn captured material into a measured finding, not a pile of hashes.

1. Classify captured material: cleartext password, MS-CHAPv2 challenge/response, NTLM-related material, token, or certificate.
2. For MS-CHAPv2, attempt offline cracking with a scoped wordlist and rules appropriate to the client's password policy. Record time, tool settings, and success rate — "3 of 12 test-account responses cracked within 2 hours" is a finding; "we got hashes" is not.
3. For cleartext (PAP) captures, do not crack — validate handling: confirm the credential works only via the agreed in-scope check, then protect it as a secret in evidence.
4. Never crack production user passwords beyond the agreed proof threshold without explicit permission. Many engagements set a cap (for example first N cracks, or test accounts only).
5. Record negative results with equal care: methods that yielded no usable material because validation held are positive security evidence for the client.

### Phase 6 — Relay feasibility assessment

Goal: determine whether captured or live material can be relayed, without assuming capture equals relay.

1. Identify candidate target services in scope (for example another 802.1X network, a service accepting the same authentication) and confirm relay attempts are explicitly authorized.
2. Check protocol constraints: MS-CHAPv2 relay is constrained by the challenge binding and by whether the target will accept the exchange; modern services with channel binding, EPA (Extended Protection for Authentication), or SMB signing equivalents in their own domains block classic relay patterns.
3. Prefer a lab relay demonstration between two test systems over a live relay against production. If live proof is required, use a test account and a single attempt under observation.
4. Document why relay succeeded or failed in protocol terms, not just tool output.

### Phase 7 — Certificate abuse review (EAP-TLS)

Goal: test the deployment that has no passwords to capture.

1. Review enrolment: who or what can request a client certificate, through which channel (SCEP, EST, MDM, manual), and with what proof of identity.
2. Review templates / profiles: key usage, extended key usage (client authentication present?), subject / SAN construction, key size, validity period, exportability of the private key.
3. Test revocation: does RADIUS actually check CRL / OCSP? Does a revoked test certificate still authenticate in the lab?
4. Test scope bleed: does a certificate issued for one purpose (for example device inventory) also authenticate to the WLAN? Does a user certificate work on an unmanaged device?
5. Check private-key storage on endpoints: TPM / Secure Enclave bound, or exportable file? An exportable key turns one endpoint compromise into a portable network credential.

### Phase 8 — Reporting and retest support

1. Assemble evidence per the Evidence & reporting section below.
2. Separate findings by client population: a managed fleet that holds validation is a different finding from a BYOD population that does not, even on the same SSID.
3. Provide retest hooks: exact SSID, site, supplicant configuration, and steps so the client can verify a fix (for example enforced server-name validation) without rerunning the whole engagement.
4. Destroy captured production credentials per the agreed schedule and record the destruction.

## Techniques

### Evil-twin RADIUS and credential capture

The core technique. A rogue AP advertises the target SSID; a rogue RADIUS server terminates EAP and logs the inner
authentication. The variants differ in how clients are attracted and how closely the rogue mimics the real network.

| Variant | Attraction method | Best condition | Observable signal | Edge cases / limits |
| --- | --- | --- | --- | --- |
| Passive twin | Rogue AP waits for natural association / roaming | Clients already probe for the SSID; weak real signal at test spot | Slow, irregular associations | May collect nothing in a short window; absence of captures is not proof of safety |
| Signal-led twin | Rogue offers stronger signal on a cleaner channel | Supplicants choose by signal quality | Test devices roam within minutes | Overpowering production APs disrupts real users; keep power minimal |
| Karma-style response | Rogue answers probe requests for many SSIDs | Devices probe for remembered open / enterprise SSIDs | Associations to SSIDs you did not explicitly broadcast | High collateral risk; only in lab or with explicit scope for this variant |
| Targeted deauth-assisted | Authorized deauth prompts test device to re-associate | Test device clings to weak real AP | Immediate re-association attempt | Prohibited in many engagements; ineffective where PMF is required; illegal in some jurisdictions without authorization |
| Portal-blended twin | Rogue AP plus captive messaging asking user to "re-enter credentials" | Populations trained to expect prompts | User-submitted credentials in portal logs | This is phishing; needs separate explicit authorization, never assume wireless scope covers it |

What you collect, by inner method, once a supplicant connects to the rogue RADIUS:

| Inner method | Material collected | Offline attack | Notes |
| --- | --- | --- | --- |
| PAP (inside TTLS) | Cleartext username + password | None needed | Worst case for the client; indicates TTLS/PAP is enabled and validation failed |
| MSCHAPv2 (PEAP or TTLS) | Username, server challenge, client response | Dictionary attack; MS-CHAPv2 reduces to DES-strength components and is fast to test at scale | Still the most common enterprise finding |
| GTC | Username + password or token response | Depends: static password is cleartext-equivalent | Often deployed for OTP; a captured OTP is time-limited but proves validation failure |
| EAP-TLS | Client certificate (public) | None — no password material | Capture attempt should fail to yield credentials; record as a control that held |
| LEAP | Username + MS-NT challenge/response variant | Dictionary attack, historically fast | LEAP should not exist in a modern deployment; its presence alone is a finding |
| EAP-MD5 | Username + MD5 response | Dictionary attack | No tunnel, no mutual authentication; legacy only |

### Certificate validation failure modes

The rogue RADIUS succeeds or fails on validation. Test and report the specific failure mode, not just "validation
weak".

| Failure mode | Client behaviour | How you detect it | Severity driver |
| --- | --- | --- | --- |
| Validation disabled | Supplicant accepts any server certificate | Profile review; lab supplicant connects with no warning | Any rogue within RF range harvests credentials |
| No server-name check | Any cert from a trusted CA is accepted | Rogue uses a valid public-CA cert for a different hostname | Attacker needs only a cheap legitimate certificate |
| User-approvable trust | First-connect or mismatch prompt lets user accept | Test supplicant shows prompt; user clicks through | Training-dependent; prompts train users to accept the next, malicious one |
| Wrong CA pinned | Profile pins a public CA instead of the private RADIUS CA | Review pinned CA list in profile | Same effect as no name check |
| Expired / self-signed accepted | Supplicant ignores validity errors | Rogue presents self-signed or expired cert in lab | Indicates validation is cosmetic |
| Correct strict validation | Connection fails closed, no inner credential sent | Lab supplicant refuses rogue; only outer identity seen | Control held — report as positive evidence |

### Credential relay

Relay is narrower in wireless than in wired SMB/HTTP contexts, and honest reporting matters: a cracked password is
not a relay, and a captured challenge/response is not automatically relayable.

| Relay scenario | Precondition | Signal it may work | Common blocker |
| --- | --- | --- | --- |
| Live MSCHAPv2 relay toward another RADIUS-backed service | Target accepts MSCHAPv2 and challenges can be proxied in real time | Lab pair completes authentication end to end | Challenge binding, target uses EAP-TLS only, RADIUS shared-secret boundaries |
| Captured-response replay | Target accepts a static response without fresh challenge | Almost never in correctly implemented 802.1X | Fresh challenges per session make replay fail; report as not feasible if tested |
| Crack-then-authenticate | Offline crack succeeds within window | Cracked test credential authenticates to in-scope service | Strong passwords, lockout, MFA on the target service; this is credential reuse, not protocol relay — label it correctly |
| Certificate relocation | Exportable client private key copied to attacker device | Imported cert authenticates from unmanaged test device | TPM-bound non-exportable keys; device compliance checks at RADIUS |
| Downgrade-assisted capture | Client and rogue negotiate a weaker EAP method than production offers | Supplicant accepts LEAP / MD5 / PAP from rogue though production uses PEAP | Clients with a locked method list refuse; always record negotiated method vs production method |

Rules for relay work in this skill:

- Demonstrate in the lab first, with test accounts at both ends. - One live proof attempt, in scope, beats a
hundred speculative claims. - If relay fails, state the protocol reason (binding, method mismatch, signing / EPA equivalent, fresh challenge) in the finding.
- Never relay toward a service outside the written scope, even if the same credential would work there.

### Certificate abuse (EAP-TLS focus)

EAP-TLS removes passwords but moves trust into issuance and endpoint key custody. Abuse cases to test:

| Abuse case | Condition | Test signal | Impact if confirmed |
| --- | --- | --- | --- |
| Open / weakly authenticated enrolment | SCEP/EST endpoint accepts requests with a shared or guessable challenge | Lab enrolment with minimal proof yields a client cert | Attacker mints a valid network identity |
| Over-broad template | One template grants client-auth EKU plus other usages | Issued cert authenticates to WLAN and to unrelated services | One cert, many doors; lateral movement aid |
| SAN spoofing in request | Requester can place another user/device in SAN | Lab cert issued with a test victim identity in SAN | Impersonation of that identity on the WLAN |
| Missing revocation check | RADIUS ignores CRL/OCSP or caches stale status | Revoked lab cert still authenticates | Deprovisioned devices retain access |
| Exportable private key | Endpoint key marked exportable / stored as file | Key exported from test device and used elsewhere | Portable, undetectable credential copy |
| Shared device certificate | Same cert/key imaged onto many devices | Inventory shows identical cert thumbprint across fleet | No per-device accountability; revocation breaks the fleet |
| Long validity, no rotation | Certs valid for many years, no renewal telemetry | Template validity review | Stolen key has a long useful life |

### Identity and privacy observations

Not every finding is a captured password. Record these as supporting or standalone privacy findings:

| Observation | Where seen | Why it matters |
| --- | --- | --- |
| Full identity in outer response | Phase 1 identity, cleartext | Enables user enumeration and targeted tracking before any tunnel exists |
| Stable device MAC (no randomization) on enterprise SSID | Association frames | Enables movement tracking across APs and visits |
| Hostname leaked in DHCP / identity | Post-auth traffic or logs | Reveals device owner / role naming conventions |
| Failed-auth verbose errors | RADIUS responses / client logs | Distinguishes "user not found" from "bad password", aiding enumeration |

## Tooling

Tooling is described by role and concept. Use versions your lab has validated; enterprise EAP behaviour changes
between releases, so pin and record versions in evidence. Never assume a tool path or install location from memory
— install and verify in your own environment.

| Role | Concept / representative tools | What it does in this skill |
| --- | --- | --- |
| RF survey | Monitor-mode survey with a standard wireless capture stack | SSID/BSSID inventory, RSN/AKM analysis, channel and PMF survey |
| Packet capture | 802.11 monitor-mode capture with EAPOL dissection | Records EAP negotiation, outer identities, certificate exchange |
| Rogue AP | hostapd-based AP, including hostapd-mana style patches | Broadcasts the twin SSID, hands EAP to the rogue RADIUS, logs association attempts including probed SSIDs |
| Rogue AP + RADIUS framework | eaphammer-style orchestration | Wraps AP, RADIUS, certificate generation, and credential logging into one workflow for lab and site use |
| RADIUS server | FreeRADIUS configured for logging inner methods | Terminates PEAP/TTLS, records challenge/response or PAP material, controls accepted methods |
| Certificate tooling | OpenSSL or an internal lab CA | Mints rogue server certificates (self-signed, public-CA-style, expired, wrong-name variants) to test each validation failure mode |
| Offline cracking | General-purpose hash cracking rig with MS-CHAPv2 support | Dictionary + rules attacks against captured challenge/responses; record rate and duration |
| Supplicant test pool | Managed-profile laptops, iOS/Android devices, Linux wpa_supplicant clients | Represents each client population; wpa_supplicant with hand-written profiles is the reference for precise validation experiments |
| Analysis | Protocol dissector with EAP / TLS / RADIUS decoders | Proves which method was negotiated and what crossed the air in cleartext |

Tooling notes:

- **hostapd-mana concepts** — the mana-style modifications automate responding to probes and logging EAP credentials. Understand the underlying hostapd configuration (SSID, AKM, RADIUS endpoint, certificate files) rather than treating the wrapper as magic; when a capture fails, the fault is usually in that configuration.
- **eaphammer concepts** — orchestration frameworks generate a CA and server certificate, launch the AP and RADIUS together, and collect credentials. Inspect the generated certificate before use: its CA, hostname, and validity *are* the test variable for validation checks.
- **FreeRADIUS configuration discipline** — enable only the inner methods you intend to test, log enough detail to reconstruct each attempt, and protect the log as credential material from the first entry.
- **Cracking rig honesty** — report hardware class, wordlist class, rules, duration, and attempts. A crack result without those is not reproducible and not a measurement.
- **RF adapter** — use an adapter that supports AP mode and monitor mode on the bands in scope (2.4 GHz and 5 GHz; 6 GHz where WPA3 / Wi-Fi 6E is deployed). Verify AP mode in the lab; many adapters capture well but cannot host a stable twin.
- Keep a dedicated lab SSID and lab CA. Never reuse a certificate or configuration generated for one engagement on another engagement.

## Evidence & reporting

Use the chain **Evidence -> Finding -> Path** for every result. A claim without its evidence chain does not go in
the report.

### Evidence to collect

| Evidence item | Minimum content |
| --- | --- |
| Scope record | Permission artefact reference, SSIDs, sites, windows, permitted techniques |
| RF survey | SSID/BSSID list, channels, AKM suites, PMF state, timestamps |
| EAP posture table | Methods offered, outer identity behaviour, real server cert details |
| Client validation matrix | Per-population profile settings with source (GPO/MDM export, setup guide, observed behaviour) |
| Capture logs | Time, supplicant identifier, outer/inner identity (redacted in report), method negotiated, material type |
| Packet captures | EAPOL exchange for at least one representative success and one failure per population |
| Certificate artefacts | Rogue cert details used per test (CA, SAN, validity) and the real cert baseline |
| Cracking record | Material count, cracked count, duration, wordlist/rules class, hardware class |
| Relay record | Lab setup, target, single live result if authorized, protocol reason for success/failure |
| Negative results | Populations / methods that held, with the capture showing no inner material leaked |

### Writing the finding

Each finding states:

1. **Evidence** — what was observed, with timestamps and artefacts. Example shape: "At 10:42 during the authorized window, a test laptop configured from the client's BYOD guide associated to the rogue AP and completed PEAP-MSCHAPv2; a challenge/response for the test account was logged (capture ref W-03)."
2. **Finding** — the security conclusion drawn from the evidence, scoped to the population it applies to. Example shape: "Devices configured per the BYOD guide do not validate the RADIUS server certificate; domain credentials for those devices can be harvested by any rogue AP using the corporate SSID within RF range."
3. **Path** — what an attacker does next with this, stated plainly and without exaggeration. Example shape: "Harvested MS-CHAPv2 responses are cracked offline; recovered passwords provide authenticated WLAN access and, where passwords are reused, a candidate credential for other single-factor services."

### Reporting rules

- Redact production usernames and never print a production password or a full crackable response in the report body. Reference the secure evidence store instead.
- Report rates, not just existence: attempts, associations, captures, cracks — each as a count over a stated denominator and window.
- Separate "configuration predicts vulnerable" from "observed vulnerable". Both are reportable; they are not the same strength.
- Include the controls that held as positive findings. A client who fixes only the broken population needs to know the managed fleet was verified, not assumed.
- State disruption honestly: number of real authentication failures plausibly caused, tickets raised, lockouts observed.

## Defence notes

Recommendations to offer the client, ordered by leverage:

- **Prefer EAP-TLS** with per-device or per-user certificates, TPM-bound non-exportable keys, automated enrolment, and short validity with monitored renewal. It removes the harvestable password from the air entirely.
- **If PEAP/TTLS must remain**, enforce strict validation by policy: pin the private RADIUS CA, require exact server name(s), disable user-approvable trust changes, and fail closed. Push by GPO/MDM; never rely on user setup guides.
- **Use anonymous outer identities** so user identities are not leaked before the tunnel is established.
- **Disable legacy methods**: LEAP, EAP-MD5, and TTLS/PAP should not be offered by RADIUS or accepted by clients.
- **Harden MSCHAPv2 exposure** where it cannot yet be removed: strong password policy raises cracking cost, but treat any captured response as eventually crackable and plan migration accordingly.
- **Certificate hygiene for RADIUS servers**: private CA, correct SANs, monitored expiry; an expired server cert trains users and admins to bypass validation.
- **Enrolment controls (for EAP-TLS)**: authenticated enrolment only, templates with least-privilege EKU, no requester-supplied SAN without verification, and RADIUS-side CRL/OCSP checking that is tested, not assumed.
- **Detection**: wireless intrusion detection for duplicate SSIDs on foreign BSSIDs, rogue RADIUS certificate changes, sudden spikes in authentication failures, and EAP method downgrades. Alert on a new BSSID advertising a corporate SSID from an unregistered location.
- **Segmentation**: treat WLAN access as untrusted until device and user posture are proven; place wireless users in a segment where a harvested credential alone does not reach crown-jewel systems, and require MFA on services beyond the WLAN.
- **User guidance**: teach users never to accept a new network certificate prompt for the corporate SSID and to report it — then remove the prompt's ability to succeed by policy, so guidance is a backstop, not the control.

## Common mistakes

- **Going active before passive recon.** Broadcasting a twin before knowing the real EAP methods and cert baseline produces silent failures misread as "secure".
- **Testing only one client type.** A managed Windows fleet passing says nothing about BYOD Android. Report per population or do not generalize.
- **Mismatched twin parameters.** Wrong AKM suite, channel behaviour, or PMF setting means supplicants never attempt authentication. Match production parameters first, then vary one test variable.
- **Calling every capture a relay.** Capture, crack-then-use, replay, and live relay are different claims with different preconditions. Label the one you actually demonstrated.
- **Cracking without a measurement.** No wordlist, duration, or rate means the finding cannot be compared at retest.
- **Ignoring lockout and helpdesk impact.** Enterprise auth testing touches real users fast. Not monitoring stop signals turns a test into an incident.
- **Overpowering the production WLAN.** High transmit power to "win" associations disrupts the whole floor and exceeds most scopes.
- **Storing captured credentials in plain notes.** Rogue RADIUS logs are credential material from the first line. Encrypt, restrict, and destroy on schedule.
- **Accepting a user prompt as a pass.** If a test user could click "accept" on a new certificate, the control failed — even if your test user happened to click "cancel".
- **Forgetting the negative control.** Always run one supplicant with known-strict validation against your rogue. If it also "captures", your rogue or logging is wrong, not the client's fleet.
- **Reporting an SSID, not a system.** Findings must name the RADIUS configuration, client profile, and population — "Wi-Fi is weak" is not actionable.
- **Reusing engagement artefacts.** Certificates, logs, or credentials from one client must never appear in another client's lab or report.

## Self-check

Before closing an engagement using this skill, confirm each item:

- [ ] Authorization, SSIDs, sites, windows, and permitted techniques were recorded before any active step, and testing stayed inside them.
- [ ] Passive recon produced an EAP posture table and a real server certificate baseline.
- [ ] Every client population in scope was tested or explicitly listed as untested with a reason.
- [ ] Lab replication succeeded before on-site active testing began.
- [ ] A negative-control supplicant with strict validation was run against the rogue stack.
- [ ] Captures are counted with denominators: attempts, associations, captures, cracks, each over a stated window.
- [ ] Capture, crack, replay, and relay claims are labelled correctly and each rests on its own evidence.
- [ ] Certificate abuse checks (enrolment, template, revocation, key exportability) were performed for EAP-TLS deployments or marked not applicable with a reason.
- [ ] Production credentials were handled as secrets: encrypted in evidence, redacted in the report, destroyed on schedule.
- [ ] Disruption (failed authentications, tickets, lockouts) is reported honestly.
- [ ] Every finding follows Evidence -> Finding -> Path.
- [ ] Defence notes name a migration or strict-validation path, not only a warning.
- [ ] Retest steps are specific enough for the client to verify a fix without rerunning the full engagement.
