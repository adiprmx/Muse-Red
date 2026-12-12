---
name: offensive-wpa-enterprise
description: Assess WPA-Enterprise and 802.1X deployments for credential relay, rogue RADIUS, and certificate validation flaws during authorized wireless testing.
---

# WPA Enterprise / 802.1X
Authorized methodology for testing WPA2/WPA3-Enterprise authentication — rogue RADIUS, credential capture and
relay, and EAP certificate abuse — in lab and owned networks only.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites & core concepts. The assessor is expected to already hold: (a) the Foundations wireless map — RSN/AKM parsing, PMF states, capture discipline, and rogue taxonomy — at working level; (b) TLS at working level: certificate chains, SAN/CN matching, CA trust stores, and why validation is a client decision made before any credential is sent; (c) RADIUS architecture literacy: supplicant, authenticator (AP/controller/switch), and authentication server, plus proxying and realm routing; and (d) directory literacy: what an NT hash is, why MSCHAPv2 needs it, and why PAP needs a directory that can check a plaintext password. Core concepts every later section assumes: EAP is a framework, not a method — the method negotiated decides everything; tunnelled methods have two independent security questions (is the tunnel authenticated by strict server-certificate validation, and is the inner method itself strong) and either one failing can be sufficient for capture; the authenticator learns only success/failure and keying material, it does not see the inner credential; and 802.1X controls a port/BSS association, it does not encrypt or authorize anything beyond that gate — segmentation and per-service authentication remain separate controls. If TLS validation cannot yet be explained from first principles, rehearse it in the lab phase of this file before any site work.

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

### EAP method catalogue — full properties, not just names

EAP type numbers are assigned by IANA and appear in captures; use them
to name what was actually negotiated, not what a design document hoped
for.

| Method | EAP type | Standard / origin | Tunnel | Inner proof | Mutual auth | Offline material if tunnel is to a rogue | Honest status |
|--------|----------|-------------------|--------|-------------|-------------|------------------------------------------|---------------|
| EAP-TLS | 13 | RFC 5216, updated by RFC 9190 (TLS 1.3) | TLS itself is the method | Client certificate private-key proof in the handshake | Yes — certificates both ways | None — no password exists in the exchange; rogue gets a public cert at most | Strongest widely deployed method when enrolment, revocation, and key custody are sound; the target state for migration |
| PEAPv0 / EAP-MSCHAPv2 | 25 / inner 26-family | Microsoft/Cisco/RSA proposal, never an RFC standard; dominant in Windows/AD estates | TLS (server cert) | MSCHAPv2 challenge/response | Server only, via cert — and only if the supplicant validates it | MSCHAPv2 challenge/response: dictionary attack plus a structural weakness (see MSCHAPv2 note below) | Workable only under enforced strict validation; the most common enterprise finding is its validation failure, not its cryptography alone |
| PEAPv0 / EAP-GTC | 25 / inner 6 | Cisco variant lineage | TLS (server cert) | GTC: password or token response in cleartext inside the tunnel | Server only, via cert | Cleartext-equivalent password/token if the rogue can steer negotiation to GTC (downgrade) | GTC must be explicitly refused by profile unless a token design requires it; a client that accepts GTC when configured for MSCHAPv2 is a downgrade finding |
| PEAPv1 / EAP-GTC | 25 | Cisco PEAPv1 | TLS | GTC | Server only | As above | Rare outside legacy Cisco estates; record version where observable, do not assume v0 behaviour |
| EAP-TTLSv0 / PAP | 21 | RFC 5281 | TLS (server cert) | PAP: username + password as AVPs inside the tunnel | Server only, via cert | Cleartext password — no cracking step exists | PAP inside a strictly validated tunnel can be a legitimate design (directories without NT hashes); PAP reaching a rogue is the worst capture outcome in this file |
| EAP-TTLS / MSCHAPv2, MSCHAP, CHAP | 21 | RFC 5281; inner methods carried as AVPs, EAP or non-EAP | TLS | Challenge/response family | Server only | Challenge/response per inner method; MSCHAPv1/CHAP are weaker than MSCHAPv2 | Flexibility is TTLS's virtue and its risk: every inner method the server and client will accept must be listed and justified |
| EAP-TTLS / EAP-MSCHAPv2 | 21 | RFC 5281 with an EAP inner method | TLS | MSCHAPv2 inside an inner EAP header | Server only | Same MSCHAPv2 material | Distinguish in reports from non-EAP MSCHAPv2-in-TTLS; the capture and cracking path is the same, the negotiation evidence differs |
| EAP-FAST | 43 | RFC 4851 (Cisco origin, published as Informational) | TLS established from a PAC (Protected Access Credential) instead of, or in addition to, a server cert | Usually MSCHAPv2 or GTC inside | Depends on provisioning: PAC-based, server cert optional | If anonymous in-band PAC provisioning is accepted, a rogue can provision/intercept and reach the inner exchange (see FAST note) | Mostly encountered in existing Cisco estates; provisioning mode decides its security more than its tunnel does |
| EAP-pwd | 52 | RFC 5931 (Dragonfly-based) | No TLS tunnel; PAKE is the method | Password proof via Dragonfly exchange | Yes, by PAKE design | No passive offline oracle by design; Dragonblood-class side channels hit early implementations (CVE-2019-13456 is a FreeRADIUS EAP-pwd information leak) | Niche deployment (some eduroam/Linux populations); assess implementation/patch level, not just presence |
| TEAP | 55 | RFC 7170 | TLS (server cert, client cert optional) | Compound: inner EAP method(s) plus cryptographic binding to the tunnel, machine + user chaining is a design goal | Server via cert; binding ties inner auth to the tunnel | Material depends on inner method if validation fails; binding is designed to make tunnel-relay/MITM harder than in PEAP/TTLS | Modern successor design to FAST/PEAP/TTLS ideas; deployment is still uncommon — record it accurately when found, do not mislabel it as PEAP |
| EAP-SIM / AKA / AKA-prime | 18 / 23 / 50 | RFC 4186 / 4187 / 5448; 3GPP lineage | Method-internal keying from SIM credentials | SIM/AKA challenge from carrier credentials | Yes, network and subscriber authenticate | No password material; attacks belong to the cellular credential domain, not rogue-RADIUS password harvest | Encountered in carrier offload / Passpoint designs; out of scope for credential-capture methodology — say so rather than forcing it into the PEAP model |
| LEAP (EAP-Cisco Wireless) | 17 | Cisco proprietary, pre-standard | None | MSCHAPv1-derived challenge/response in the clear of any tunnel | Claimed mutual, weakly realised | Challenge/response, fast dictionary attack (ASLEAP-era tooling, 2003-2004 disclosures) | Broken legacy; presence alone is a finding — OUTDATED, must not be offered by a modern RADIUS |
| EAP-MD5 | 4 | RFC 3748 base type | None | MD5 challenge/response | No — one-way only, no key derivation for WLAN use | MD5 response, dictionary attack | Legacy only; provides no mutual authentication and no session keys — its acceptance for WLAN access is a finding |
| EAP-OTP / generic GTC alone | 5 / 6 | RFC 3748 family | None (standalone) | One-time password / token response | No | Token value, time-limited | Standalone use without a tunnel exposes what tunnelled GTC at least tries to protect; context decides severity |

MSCHAPv2 structural note (anchor, not folklore): MSCHAPv2's response
is built from the NT hash (MD4 of the UTF-16LE password) split for
three DES operations. Marlinspike and Hulton (DEF CON 20, 2012,
ChapCrack) showed the construction reduces to the strength of a
single DES operation — the third DES key is largely known padding —
so a captured challenge/response can be reduced to recovering the NT
hash with DES-exhaustion-class work (demonstrated at under a day on
2012 FPGA hardware), independent of password strength, after which
ordinary dictionary work recovers the password itself from the NT
hash. Two consequences for honest reporting: (1) "the password was
strong, so the capture is low risk" is false for the NT-hash-
recovery step and must not be written; (2) dictionary success rates
in findings measure the second step, and the report should say which
step it is quoting. hashcat mode 5500 is the documented NetNTLMv1 /
MSCHAPv2 mode; mode 5600 (NetNTLMv2) is a different format and does
not apply — using the wrong mode silently yields zero cracks.

EAP-FAST provisioning note: Phase 0 PAC provisioning has three modes
with opposite security. Anonymous in-band provisioning uses an
unauthenticated Diffie-Hellman tunnel to deliver the PAC — a rogue
can be the party at the other end of that tunnel. Authenticated
in-band provisioning authenticates the tunnel with a server
certificate, which reintroduces the PKI FAST was designed to avoid.
Out-of-band provisioning delivers the PAC through a management
channel and is the only mode whose security does not depend on the
user's first connection. Record which mode a deployment permits;
"uses EAP-FAST" alone is not a security statement.

Certificate-validation reality by supplicant population (general,
verify per version in the lab — vendors change defaults):

| Population | Historical / common failure | What strict looks like |
|------------|-----------------------------|------------------------|
| Windows (managed, GPO) | Profile deployed without server-name list, or users given manual setup steps that skip it | GPO/MDM profile: validate on, named CA, exact RADIUS server names, user trust changes disabled |
| Windows (unmanaged / manual setup) | Manual WPA-Enterprise setup historically allowed connecting without validation prompts being understood; newer versions warn more strongly but manual flows remain the weak path | Onboarding tool/profile instead of manual steps; manual instructions that omit CA/name steps are themselves a finding |
| macOS / iOS (profile) | First-join trust prompt for the RADIUS cert trains click-through if no profile is pushed | MDM/CAT profile pins CA + server name; no prompt on a correct deployment, prompt = stop condition taught to users |
| Android | Pre-Android-11 manual setups famously offered a "Do not validate" CA option and many users chose it; Android 11+ removed the casual do-not-validate path for new enterprise configs and requires a CA choice, but legacy saved networks and OEM variance persist | Managed/CAT profile with CA and domain (server name) set; test the actual fleet build, not the AOSP ideal |
| Linux (wpa_supplicant / NetworkManager) | Hand-written configs omitting `ca_cert` / `altsubject_match` / `domain_suffix_match` validate nothing or too little; NetworkManager defaults have varied by distribution | Config review plus lab rogue test; the config file IS the evidence — quote the relevant fields (redacting secrets) |
| IoT / printers / VoIP phones | Supplicants with no validation UI, embedded CA stores, or 802.1X not supported at all (falls back to MAB) | Per-device-class decision: EAP-TLS where supported, otherwise MAB + profiling + tight segmentation, honestly labelled as weaker |
| eduroam / federated populations | Users configure manually at a visited institution and accept whatever cert is presented; home institution cannot push policy to the visited airspace | eduroam CAT (Configuration Assistant Tool) profiles from GEANT pin CA + server names per institution; CAT-installed vs manually configured is the population split to report |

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

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. Passive listening also requires authorization in many jurisdictions and under most engagement contracts — do not treat "I only listened" as exempt.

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

```mermaid
flowchart TD
    A["0 · Authorization and safety setup"] --> B["1 · Passive reconnaissance"] --> C["2 · Client configuration review"] --> D["3 · Lab replication"] --> E["4 · Controlled active test (evil-twin RADIUS)"] --> F["5 · Credential validation and cracking"] --> G["6 · Relay feasibility assessment"] --> H["7 · Certificate abuse review (EAP-TLS)"] --> I["8 · Reporting and retest support"]
```

> [!WARNING]
> The workflow is phased. Do not skip Phase 0 or Phase 1: most failed enterprise wireless tests fail because the tester transmitted a rogue AP before understanding which EAP methods and certificate settings the real network uses.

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

### Worked walkthrough — BYOD population fails, managed population holds (illustrative)

Names, accounts, and counts are illustrative test values shaped like a
real result; the structure is what to copy.

1. Phase 1 posture: SSID `Corp` offers PEAP-MSCHAPv2 and EAP-TLS.
   Real RADIUS cert: private-CA issued, SAN `radius.example.internal`,
   baseline recorded. Outer identities are `anonymous@example.internal`
   for managed clients, full user identities for several BYOD clients
   (privacy observation logged separately).
2. Phase 2 matrix prediction: GPO profile (managed Windows) pins the
   private CA and the exact server name — predicted HOLD. The BYOD
   setup guide (a one-page PDF telling users to pick PEAP, enter their
   domain credentials, and tap Connect) names no CA and no server —
   predicted FAIL for any population that follows the guide literally.
3. Phase 3 lab: rogue stack (hostapd-class AP + FreeRADIUS-class
   logging RADIUS, self-signed cert with an unrelated name) captures
   from a lab supplicant configured per the BYOD guide within one
   association; the strict negative-control supplicant refuses and
   sends no inner material. Lab gate passed.
4. Phase 4 site window, test devices only: 6 test devices, 2 per
   population (managed Windows, guide-configured Android, guide-
   configured iOS). Result: managed Windows 0/2 captured (fail-closed,
   no prompt). Android per guide 2/2 captured — MSCHAPv2
   challenge/response logged, no warning shown. iOS per guide 1/2
   presented a trust prompt and the tester following the guide's
   silence on prompts accepted it (capture), 1/2 was stopped by the
   tester at the prompt and recorded as user-dependent, not as a pass.
5. Phase 5 measurement: 3 challenge/responses from test accounts;
   scoped dictionary + rules run, 2 of 3 test passwords recovered in
   40 minutes on the recorded rig class. Report states the step
   honestly: responses were captured because validation failed;
   cracking measured test-account password strength, and the
   MSCHAPv2-to-NT-hash reduction (see catalogue note) means capture
   alone is already credential exposure.
6. Finding split (the point of the walkthrough): ONE SSID produced
   TWO findings — managed population: control verified (positive
   evidence); BYOD-guide population: rogue-RADIUS harvest succeeds
   (high). A single rolled-up "PEAP is vulnerable" line would have
   been wrong about the managed fleet and useless as remediation,
   because the fix is to replace the guide with an onboarding profile
   (CAT/MDM-style) that pins CA + server name, not to touch the
   managed GPO at all.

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

### Rogue RADIUS / hostapd-wpe-class methodology in depth (lab scope)

The class, not a single tool: hostapd-wpe (the Wireless Pwnage Edition
patch set against hostapd, by Brad Antoniewicz, long distributed with
Kali-class platforms), hostapd-mana, and eaphammer-style orchestration
all implement the same architecture — a hostapd AP terminating EAP at
a RADIUS stack that is deliberately permissive and logs inner
material. Assess the architecture; name the actual implementation and
version used in evidence.

| Component | What it must do for a valid test | Failure that invalidates the test |
|-----------|----------------------------------|-----------------------------------|
| AP (hostapd-class) | Broadcast only the in-scope SSID with RSN/AKM/PMF parameters matching production (then vary one variable per run) | Mismatched AKM/PMF means supplicants never attempt the expected method — silence is a config error, not a pass |
| RADIUS terminator | Accept the tunnel far enough to reach the inner method; log identity, method, challenge/response or PAP material with timestamps; offer ONLY the inner methods under test per run | A RADIUS that offers every method at once cannot attribute a capture to a specific negotiation weakness |
| Rogue certificate set | A planned set, one per validation question: self-signed unrelated name; valid public-CA cert for a wrong name; expired cert; cert from the wrong (public) CA with the right-looking name where obtainable in lab; correct-name cert from an untrusted CA | Using one self-signed cert for every run collapses five different failure modes into one vague "validation weak" claim |
| Credential log handling | Encrypted evidence store from the first entry; usernames redacted in working notes; destruction date set | Plaintext log files on the test laptop are a credential spill created by the assessment itself |
| Negative control | One supplicant with known-strict validation runs against every rogue configuration | Without it, a logging fault that "captures" from everyone (including the strict client) goes undetected and every result is suspect |

hostapd-wpe documented behaviour to anchor on: it patches hostapd so
the EAP server logs MSCHAPv2 challenge/response material (and, for
methods that carry it, cleartext) in a form directly usable by
asleap / hashcat-class offline tools, and it will complete
authentication for supplicants regardless of the credential presented
in typical WPE configuration — which is exactly why a capture log,
not a successful association, is the evidence unit. eaphammer-class
orchestration adds certificate generation wizards, GTC-downgrade
negotiation options, and PMKID/hostile-portal modes around the same
core; inspect its generated certificate before use, because the cert
IS the test variable. FreeRADIUS as a rogue terminator is the most
configurable option and the easiest to mis-log; enable only the inner
methods under test and log deliberately.

### Credential capture conditions — decision table

Capture is not binary. State the row that occurred.

| Condition observed | Material obtained | What it proves | What it does not prove |
|--------------------|-------------------|----------------|------------------------|
| Supplicant validates strictly, rogue refused | Outer identity only (or anonymous outer identity) | Control held for that population + rogue cert variant | That other populations, or other cert variants, also hold |
| Supplicant shows a trust prompt, tester accepts (following user-realistic behaviour) | Full inner material per method | User-approvable trust is a capture path; severity scales with how the prompt is worded and how users were trained | That an aware user could not have stopped it — the finding is that the system makes security depend on that decision |
| Supplicant silently accepts self-signed rogue | Full inner material, no user signal | Validation absent/disabled for that population | Nothing about populations not tested |
| Supplicant accepts only the wrong-name public-CA variant | Full inner material for that variant | CA pinned (or system store trusted) but server-name check missing | That a self-signed attacker also succeeds — a different, cheaper attacker model; report the variant that worked |
| Negotiation steered to GTC/PAP from an MSCHAPv2 profile | Cleartext(-equivalent) password | Downgrade acceptance: profile does not lock the inner method | That production RADIUS offers GTC/PAP — the rogue offered it; the client-side acceptance is the finding |
| EAP-TLS supplicant reaches the rogue | Client public certificate, no password material | No credential harvest via this path (positive evidence) | That enrolment/revocation/key-custody are sound — those are Phase 7 questions, unanswered by this test |
| No supplicant associates at all in the window | Nothing | Nothing yet — check parameter match, signal, and window before concluding | Safety. Absence of captures in a short or mismatched test is the classic false negative of this discipline |

### Supplicant certificate-validation failures — root-cause taxonomy

| Root cause | Where it lives | How it is usually introduced | Durable fix class |
|------------|---------------|------------------------------|-------------------|
| Validation never enabled | Profile / manual setup | Setup guide written for "fewest support calls" | Replace manual setup with a generated profile (MDM/GPO/CAT) |
| CA pinned to a broad public CA | Profile | RADIUS cert bought from a public CA and profile set to "system CAs" | Private RADIUS CA pinned, or public CA plus exact server-name enforcement as an interim |
| Server name not checked | Profile | CA step done, name step skipped (the most common partial fix) | Exact SAN list enforced; test with the wrong-name variant at retest |
| User can change trust | OS/profile policy | Profile installed as user-editable; prompt offers a persistent accept | Managed profile locks trust settings; prompt becomes report-only for users |
| Expired production cert normalized bypass | Operations | An outage "fixed" by telling users to accept a new/expired cert once | Cert lifecycle monitoring + renewal before expiry; every bypass instruction is logged as a security event, not a helpdesk tip |
| Multiple RADIUS servers, inconsistent certs | Infrastructure | Secondary server with a different CA/name never added to profiles | One CA + name set across all RADIUS nodes; profile lists every legitimate name |
| Onboarding portal teaches bad habits | Process | BYOD portal instructs "if asked, tap Trust/Accept" | Portal distributes a profile instead of instructions; the instruction text itself is a reportable finding |

### RADIUS infrastructure review — beyond the air

| Review item | What to check | Why it matters / anchor |
|-------------|---------------|-------------------------|
| Shared-secret quality | Per-client (per authenticator/controller) unique secrets, random, at least 16 octets as RFC 2865 guidance prefers; no site-wide or vendor-default secret; secrets stored in a vault, not in spreadsheets/tickets | The RADIUS shared secret is the only protection classic RADIUS/UDP gives most attributes; a shared secret shared everywhere has the same failure shape as a shared PSK |
| Message-Authenticator enforcement | Required and validated on Access-Requests, especially non-EAP / PAP/CHAP/MSCHAP authentications | BlastRADIUS mitigation (below) and general forgery resistance |
| BlastRADIUS exposure | CVE-2024-3596 (2024, CERT VU#456537): RADIUS/UDP under RFC 2865 lets an on-path attacker forge a response (classically turning Access-Reject into Access-Accept) via an MD5 chosen-prefix collision against the Response Authenticator, where Message-Authenticator is not required. Affects non-EAP RADIUS over UDP; EAP authentications that require Message-Authenticator are not the vulnerable pattern — state that scope precisely | Short-term fix per the researchers/FreeRADIUS guidance: require Message-Authenticator as the first attribute on responses and on requests; long-term fix: carry RADIUS inside an authenticated encrypted channel (RadSec/(D)TLS or IPsec). Report exposure per RADIUS flow (device admin, MAC auth, guest) — the WLAN EAP flow is usually NOT the exposed one, and claiming it is would be an error |
| RadSec deployment | RADIUS over TLS (RFC 6614, TCP 2083, fixed shared secret string `radsec` because TLS carries the security) or over DTLS (RFC 7360, UDP 2083); mutual X.509 authentication between RADIUS peers/clients | Removes MD5/shared-secret reliance hop by hop, enables federated proxying (eduroam) without exposing attributes to the path; note protection is per-hop — each proxy terminates TLS and sees plaintext attributes |
| RADIUS/1.1 direction | RFC 9765 (RADIUS/1.1 over TLS 1.3) removes MD5-based constructions from the exchange | Roadmap item: a deployment planning new RadSec should evaluate RADIUS/1.1 support rather than freezing on classic packet semantics |
| Transport exposure | RADIUS/UDP crossing untrusted links (branch WAN, cloud RADIUS over internet) without RadSec/IPsec | Even without BlastRADIUS forgery, User-Password hiding in classic RADIUS is MD5/secret-based obfuscation, not modern encryption |
| Proxy / realm handling | Outer identity realms route correctly; proxies cannot be induced to route an in-scope realm to an attacker server; accounting and auth proxies use the same trust | Federation is a feature (eduroam) and an attack surface (realm confusion) at the same time |
| Logging and failure visibility | Auth failure reasons logged server-side with method, cert, and supplicant identity; alerting on failure spikes and method downgrades | The rogue-RADIUS test should be visible in hindsight in real RADIUS logs as clients failing/disappearing — if nothing is logged, detection findings follow |
| Availability | RADIUS redundancy tested (secondary actually authenticates, with the same certs/names as primary) | An untested secondary is both an outage risk and the classic source of the inconsistent-cert root cause above |
| Dynamic authorization | CoA/Disconnect (RFC 5176 family) ports authenticated and restricted to legitimate policy servers | An open CoA path lets a network-position attacker disconnect or reauthorize sessions without any radio work |

### NAC / 802.1X bypass classes (documented) — wired sibling, wireless relevance

Wireless 802.1X and wired 802.1X share RADIUS, profiles, and failure
modes. These classes are documented in practitioner literature and
conference work; in a wireless engagement they apply where the same
NAC policy governs WLAN fallback, AP switch ports, or MAB populations
(printers/phones on the WLAN design). Lab/test-port scope only.

| Class | Mechanism (documented) | Anchor / provenance | Control that actually closes it |
|-------|------------------------|---------------------------------|---------------------------------|
| MAB spoofing | MAC Authentication Bypass authenticates a device by its MAC address alone (Cisco documentation describes MAB as MAC-based access for devices without a supplicant, username/password both derived from the MAC by default); an attacker who learns an authorized printer/phone MAC (from labels, captures, or the air) clones it | Cisco MAB configuration documentation; MAC addresses are public identifiers transmitted in cleartext, not secrets | Profiling plus tight segmentation for MAB devices; treat MAB as identification, not authentication; 802.1X wherever the device can support it |
| Port piggybacking / hub behind an authenticated port | 802.1X-2004-era port authorization opens the PORT, not each device behind it; a hub/bridge behind an authenticated device shares its access where the authenticator allows multiple MACs without per-device auth | Classic NAC-bypass literature; mitigated by 802.1X-2010 multi-auth / per-session authentication modes | Per-device authentication mode (multi-auth), single-host enforcement where appropriate, port-security limits |
| Transparent bridge behind a legitimate device (A Bridge Too Far class) | Attacker device bridges between a legitimate supplicant and the switch/AP path, forwards the victim's EAPOL so the port opens, then injects its own traffic sourced to blend with the victim (NAT/MAC adaptation variants; FENRIR and NACkered are public tooling lineages) | Skip Duckwall, DEF CON 19 (2011), "A Bridge Too Far"; Hack In Paris 2017 FENRIR presentation; NACkered project | MACsec (802.1AE, from 802.1X-2010) between supplicant and authenticator is the structural fix and is rarely deployed — say so honestly; detection via duplicate-MAC / traffic anomalies is partial |
| Fail-open and guest-fallback abuse | Ports/BSSes configured to fall back to a guest VLAN, critical-auth VLAN, or open access when RADIUS is unreachable or times out; inducing or waiting for that state grants the fallback segment | Vendor auth-fail / critical VLAN features are documented configuration, not vulnerabilities — the finding is an over-privileged fallback segment | Fallback segments must be as segmented as guest; RADIUS health monitoring so fail-open is an alarmed event, not a silent state |
| Voice-VLAN / auxiliary-VLAN hopping (wired) | Phones placed on a voice VLAN with weaker auth; a device behind/impersonating the phone reaches that VLAN and, in flat designs, beyond | Long-documented VoIP/NAC design issue in practitioner literature | Voice segment segmentation equal to data; phone authentication (802.1X on modern phones) plus profiling |
| AP-port exception | The switch port an AP plugs into is often exempted from 802.1X (the AP IS infrastructure); unplugging the AP and using its port inherits the exemption and often a trunk | Site-survey + switch-config review finding class | 802.1X/MAB+profiling on AP ports where the platform supports it, port descriptions + alerting on AP-port link changes, physical port security |
| Credentialed-but-unmanaged device | A valid user credential or cert on an unmanaged device authenticates fully because RADIUS checks identity, not device posture | Design limitation, observable in Phase 2/7 testing | Device certificate (EAP-TLS) plus user auth where both factors are required; posture/NAC authorization attributes, not authentication alone |

Honesty bound for this table: these are bypasses of port-based
control as commonly configured, demonstrated in conference and
practitioner work over more than a decade. They are not breaks of
EAP-TLS cryptography, and a deployment with per-device auth, MACsec,
profiled MAB, and segmented fallbacks closes most of them — test for
the configuration, report the configuration.

### Detection and telemetry — what a rogue-RADIUS event looks like to defenders

| Signal | Source | Rogue-RADIUS pattern | False-positive shape |
|--------|--------|----------------------|----------------------|
| Duplicate SSID, foreign BSSID | WIDS / controller | Corporate SSID from an unregistered BSSID at a plausible location | Legitimate AP replacement before inventory update — process must make this rare, not routine |
| EAP failure spike | RADIUS logs | Cluster of failures / incomplete tunnels as clients hit the rogue and the real server sees silence from those clients | RADIUS cert expiry produces a similar spike — which is why expiry is also a security event |
| Method downgrade sightings | RADIUS + rogue-test logs | Clients negotiating GTC/PAP/LEAP anywhere | Legacy device population legitimately on an old method — inventory should name them |
| Certificate-change reports | Helpdesk / MDM | Users reporting new-cert prompts for the corporate SSID | Legitimate cert rotation without profile update — again, a process finding |
| Clients associated, no RADIUS record | Controller vs RADIUS correlation | Client "on" the SSID at a time the real RADIUS saw no authentication for it | Captive/guest flows and local-bridging edge cases — correlate before alerting |
| Deauth bursts preceding associations elsewhere | WIDS | Disruption-assisted twin pattern (where PMF is not required) | Faulty AP/client roaming behaviour can mimic low-rate versions |

### Session-key and post-authentication notes the assessor must not confuse

| Item | Truth | Common confusion to avoid |
|------|-------|---------------------------|
| PMK delivery | On success the RADIUS server delivers keying material (MS-MPPE attributes carrying the PMK) to the authenticator over the RADIUS channel; the AP and client then run the 4-way handshake | The RADIUS exchange itself does not encrypt user data — the 4-way handshake and CCMP/GCMP still do that job |
| Fast roaming (802.11r / FT) | FT-EAP reuses PMK-derived key hierarchy (PMK-R0/R1) for fast transition between APs in a mobility domain | FT reduces roam latency; it does not change which EAP method or validation decided trust at full authentication |
| PMK caching / OKC | Cached PMKs let a client skip full EAP on return to an AP, within cache lifetimes | A test that only ever hits a PMK cache never tests full EAP validation — force a full authentication (new profile / cleared cache) for validation verdicts |
| Reauthentication timers | Periodic full or key-refresh reauthentication is a RADIUS/controller policy choice | Very long or absent reauthentication extends the value of a single compromised association; record the timer as a configuration observation |

### Federated and visited-site testing — eduroam-shaped scope problems

| Problem | Why it is different from a single-site test | Scope rule |
|---------|---------------------------------------------|------------|
| The SSID is global, the authorization is local | `eduroam` (and similar federations) is broadcast by thousands of institutions; permission from one institution covers its site and its users, not the federation | Name the institution, site, and user population in the scope record; a capture of a visiting user's credential implicates their home institution — stop and escalate per the third-party rule in Authorization |
| Realm routing decides whose RADIUS answers | The realm in the outer identity (`user@institution`) routes the request through proxy hierarchies (often over RadSec) to the home server | Record the realms exercised with test accounts; never use a realm belonging to an institution outside scope, even with a test username |
| Visited-site rogue affects home credentials | A rogue at a visited site harvests a credential issued by the home institution, which may never learn of the event from its own logs | Reporting must include a federation-aware notification path agreed in advance: who tells the home institution, in what form, with what redaction |
| CAT profile coverage is per-institution | A user protected at home by a CAT profile may be manually configured for a differently named local SSID | Population definition follows the profile on the device, not the building the device is in |

### Adversary grounding

Public adversary behaviour, anchored to MITRE ATT&CK and named
research, with wild-vs-lab honesty:

- The evil-twin + rogue-RADIUS harvest in this file is the
  enterprise form of ATT&CK T1557.004 (Adversary-in-the-Middle:
  Evil Twin; Credential Access and Collection). ATT&CK describes
  SSID reuse, stronger-signal or blocking-assisted coercion,
  preferred-network-list probe answering, Wi-Fi Pineapple-class
  tooling, captive-portal credential capture, and custom
  certificates for interception attempts. Every element of that
  description maps to a row in this file's technique tables.
- Supporting ATT&CK techniques in a full chain: T1040 (Network
  Sniffing) for passive EAP/identity observation; T1110 (Brute
  Force) family for offline guessing against captured MSCHAPv2
  material; T1557 (parent AiTM) and relay discussions for live
  relay positions; T1078 (Valid Accounts) for the use of a cracked
  domain credential after the wireless phase ends — the wireless
  finding's Path should name T1078 as the follow-on, because a
  harvested domain password is rarely valuable only on the WLAN.
- Named research anchors: Schneier & Mudge-era MSCHAP analysis
  (1999) established dictionary exposure; Marlinspike & Hulton
  (DEF CON 20, 2012) reduced MSCHAPv2 recovery to single-DES
  strength (ChapCrack); Antoniewicz's hostapd-wpe and the
  hostapd-mana / eaphammer lineages industrialized rogue-RADIUS
  capture; Duckwall (DEF CON 19, 2011) documented the transparent-
  bridge NAC bypass. These are public, dated, and checkable — the
  opposite of folklore.
- Wild vs lab: rogue-AP credential harvesting against PEAP/TTLS
  populations with unvalidated certificates is a standard,
  repeatedly documented red-team and criminal technique (it is in
  ATT&CK because it is observed). Live MSCHAPv2 relay in the
  wireless context, TEAP-specific abuse, and BlastRADIUS forgery
  (CVE-2024-3596, disclosed 2024 with no widely reported in-the-
  wild exploitation at disclosure) are demonstrated/research-stage
  for most environments — report feasibility with its protocol
  conditions, never as observed activity without site telemetry.
- No named-group claim is made for any specific site. ATT&CK lists
  groups against the parent AiTM technique for AiTM behaviour
  generally; that does not attribute an evil-twin operation against
  a given WLAN to any group, and assessors must not upgrade it
  into one.

### EAP and EAPOL wire anatomy: reading the negotiation, not the brochure

Every verdict in this skill rests on frames an assessor can point to. EAPOL (EtherType `0x888E`) carries four packet types that matter here: `0` EAP-Packet, `1` Start, `2` Logoff, `3` Key. Inside an EAP-Packet, the EAP header is code (1 octet: `1` Request, `2` Response, `3` Success, `4` Failure), identifier (1 octet, matching response to request), length (2 octets), and — for Request/Response only — a type octet naming the method. Success and Failure carry no type and no proof; a capture showing EAP-Success proves the authenticator said yes, nothing about why.

Negotiation details that change findings:

- **Identity (type 1)** is the outer identity, sent before any tunnel exists. Record it verbatim for the test account: a real username here is a privacy observation; an anonymous outer identity (`anonymous@realm`) with the real identity inside the tunnel is the correct pattern. The realm half may be load-bearing for RADIUS proxy routing, so "remove the identity" is not automatically the fix.
- **Nak (type 3)** is a Response-only refusal listing the method types the supplicant will accept. A supplicant that Naks a strong method and offers a weak one, or a server that accepts the Nak and downgrades, is the negotiation-layer version of the downgrade finding — quote the Nak's type list as evidence.
- **Method types to name from the capture, not the design doc:** 13 EAP-TLS, 21 EAP-TTLS, 25 PEAP, 43 EAP-FAST, 53 EAP-pwd (type numbers per the IANA EAP registry; the catalogue earlier in this file gives the full properties). If the capture shows a type the design never approved, that is the finding, whatever the RADIUS policy document says.
- **TLS-based methods fragment.** PEAP/TTLS/EAP-TLS payloads carry a flags octet (length-included, more-fragments, start) and optionally a 4-octet total length, because a certificate chain does not fit one EAP packet. Fragmentation behaviour is where supplicant and server implementations diverge: a rogue server that fragments pathologically is a robustness probe, and a client that mishandles reassembly is a client bug — keep both inside the agreed robustness scope and stop at first instability.
- **Identifier and retransmission discipline:** repeated Requests with the same identifier are retransmissions, not new attempts. Counting them as separate credential guesses inflates a finding; deduplicate by identifier plus payload hash when reporting attempt counts.

### After EAP-Success: PMK, the 4-way handshake, and what it does not prove

EAP success produces keying material (the MSK exported by the EAP method; the PMK is derived from its first 256 bits in the classic construction), delivered from RADIUS to the authenticator inside vendor-specific attributes, and held independently by the supplicant. The 4-way handshake then proves both sides hold the same PMK and installs fresh session keys. It is a separate protocol from EAP, with separate failure modes, and conflating them produces wrong findings.

| Message | Sender | Contents | What failure here means |
|---|---|---|---|
| 1/4 | Authenticator | ANonce, replay counter, no MIC | Client never answers: supplicant has no PMK (EAP actually failed, or PMKSA cache miss handled badly) |
| 2/4 | Supplicant | SNonce, MIC over the frame, RSN element | Authenticator goes silent: MIC mismatch — the two PMKs differ, which on an enterprise network points at key delivery or caching, not a mistyped password |
| 3/4 | Authenticator | ANonce, MIC, encrypted GTK (and IGTK where PMF is on), install instruction | Client rejects: GTK decryption or MIC failure, or RSN element mismatch with what was associated |
| 4/4 | Supplicant | MIC, acknowledgement | Authenticator retransmits 3/4: message 4 lost or rejected; repeated cycles are the key-reinstallation risk pattern to flag for the client vendor, not to exploit beyond scope |

The PTK is derived by a PRF over the PMK, both nonces, and both MAC addresses, then split into KCK (MIC key), KEK (key-encryption key), and TK (data cipher key); lengths grow with stronger AKMs (the CNSA/SHA-384 AKM derives a longer KCK/KEK). Three assessor consequences. First, a rogue authenticator that completed EAP with a captured inner credential still cannot complete the handshake unless it also holds the PMK the real method exported — which is why credential capture and session hijack are different findings with different severities. Second, PMKSA caching and opportunistic key caching let a returning client skip EAP entirely and start at message 1/4 with a PMKID; a capture with no EAP exchange is therefore not proof EAP was bypassed, and the PMKID's presence in message 1/4 or the association request is the tell. Third, FT (802.11r) replaces this with the PMK-R0/PMK-R1 hierarchy inside the mobility domain; an FT roam with no RADIUS traffic is normal, and the assessment question becomes how PMK-R1 material is distributed and protected between authenticators.

### Authorization-result review: the attributes after Access-Accept

Authentication is half the RADIUS decision; the Access-Accept's attributes are the authorization the network actually enforces. Review them with the test account, per population (managed, BYOD, guest, IoT), because a correct EAP method landing users on the wrong segment is a finding the radio work alone will never see.

| Attribute (type) | What to verify | Failure pattern |
|---|---|---|
| Tunnel-Type (64) = VLAN (13), Tunnel-Medium-Type (65) = 802 (6), Tunnel-Private-Group-Id (81) | The VLAN the session is placed on, per population and per SSID | BYOD or guest test account lands on a corporate VLAN; or VLAN assignment silently absent, so the AP's default (often the most privileged) applies |
| Filter-Id (11) / vendor ACL attributes | The named ACL exists on the authenticator and matches the intended policy | RADIUS returns a filter name the controller does not define; many platforms then apply no filter rather than denying |
| Session-Timeout (27) + Termination-Action (29) | Reauthentication interval and whether expiry reauthenticates or disconnects | Timeout absent or effectively infinite on a BYOD SSID: a captured session outlives the credential that created it |
| Idle-Timeout (28) | Idle sessions are torn down | Shared-device sessions persisting between users |
| Acct-Interim-Interval (85) | Accounting updates flow at a sane cadence | No interim accounting means the NAC's view of who is on the network is stale by hours; detection joins built on it are fiction |
| Called-Station-Id (30) / Calling-Station-Id (31) | Format (commonly AP MAC and SSID in Called-Station-Id) is consistent enough for policy and log joins | Inconsistent formats across controllers break location-based policy and every SIEM join that keys on them |
| NAS-Port-Type (61), NAS-IP-Address (4) / NAS-Identifier (32) | The authenticator identity RADIUS policy keys on | Policy keyed on NAS IP ranges that no longer match the controller estate, so the permissive default policy fires |
| Reply-Message (18), Class (25) | Class round-trips into accounting for session correlation | Missing Class breaks the auth-to-accounting join the detection section relies on |
| EAP-Message (79) + Message-Authenticator (80) | Present and validated on EAP-carrying exchanges | Absence on non-EAP flows is the BlastRADIUS exposure pattern already covered; check per flow, not per server |

Method: authenticate the test account on each SSID/population pair in scope, capture the full Access-Accept attribute set from RADIUS logs (not from the air — most attributes never reach the supplicant), then verify the enforced result on the client: IP subnet received, gateway, reachability to one allowed and one disallowed test destination. Attribute, enforcement, and reachability are three separate evidence items; a finding needs at least two of the three to disagree with policy.

### TLS-in-EAP subtleties: resumption, client certificates, and identity exposure

- **Session resumption.** TLS-based EAP methods may resume a previous TLS session, skipping the full certificate exchange. A capture with an abbreviated handshake is not proof the client skipped validation — but resumption tickets issued by a rogue server, or accepted across SSIDs, would be. Test with the lab rogue: complete one full exchange, then observe whether the supplicant offers resumption on the next association and to which server identity it binds the ticket.
- **Client-certificate exposure.** In TLS 1.2 the client's certificate (EAP-TLS) travels in cleartext during the handshake, disclosing device/user identity to any passive listener; TLS 1.3 encrypts it. Record which version was negotiated before making a privacy claim — the same deployment is exposed or not depending on this one field. RFC 9190 covers EAP-TLS with TLS 1.3, including its key-derivation changes; a supplicant that negotiates 1.3 with the real server but accepts 1.2 from the rogue has a downgrade surface worth one line in the matrix.
- **Certificate-request behaviour.** A rogue server can send a CertificateRequest naming acceptable CAs; the supplicant's choice of which client certificate to present (or whether to present one at all to an unvalidated server) leaks enrolment information and, in bad implementations, signs handshake material for the rogue. The signature is over the rogue's handshake transcript, so it is not directly replayable to the real server — report it as information disclosure and policy failure, not credential theft.
- **Alert discipline.** A supplicant that aborts with a TLS alert (for example `bad_certificate` or `unknown_ca`) after rejecting the rogue certificate has behaved correctly and left clean evidence; one that silently disconnects or, worse, retries with validation relaxed has not. Quote the alert description from the capture where present.

### Offline evidence decoder: RADIUS packet attributes

Run against a hex RADIUS packet from lab captures or log exports (tester-owned traffic) to produce the attribute inventory the authorization review requires. It parses structure only and never needs the shared secret; User-Password and keying attributes are reported by length, never decoded.

```python
#!/usr/bin/env python3
"""Decode RADIUS packet header and attribute TLVs from hex (no secret needed)."""
import sys

CODES = {1: "Access-Request", 2: "Access-Accept", 3: "Access-Reject",
         4: "Accounting-Request", 5: "Accounting-Response",
         11: "Access-Challenge", 40: "Disconnect-Request",
         41: "Disconnect-ACK", 42: "Disconnect-NAK",
         43: "CoA-Request", 44: "CoA-ACK", 45: "CoA-NAK"}
ATTRS = {1: "User-Name", 2: "User-Password", 4: "NAS-IP-Address",
         11: "Filter-Id", 18: "Reply-Message", 25: "Class",
         27: "Session-Timeout", 28: "Idle-Timeout", 29: "Termination-Action",
         30: "Called-Station-Id", 31: "Calling-Station-Id",
         32: "NAS-Identifier", 61: "NAS-Port-Type", 64: "Tunnel-Type",
         65: "Tunnel-Medium-Type", 79: "EAP-Message",
         80: "Message-Authenticator", 81: "Tunnel-Private-Group-Id",
         85: "Acct-Interim-Interval", 26: "Vendor-Specific"}
OPAQUE = {2, 26, 79, 80}  # secret-bearing or binary: report length only

def parse_radius(data: bytes) -> dict:
    if len(data) < 20:
        raise ValueError("RADIUS packet shorter than the 20-octet header")
    length = int.from_bytes(data[2:4], "big")
    if length != len(data):
        raise ValueError(f"length field {length} != captured {len(data)} octets")
    attrs, pos = [], 20
    while pos < length:
        atype, alen = data[pos], data[pos + 1]
        if alen < 2 or pos + alen > length:
            raise ValueError(f"malformed attribute at offset {pos}")
        value = data[pos + 2:pos + alen]
        shown = f"<{len(value)} octets, not decoded>" if atype in OPAQUE \
            else value.decode("utf-8", "replace")
        if atype in (27, 28, 61, 64, 65, 85) and len(value) == 4:
            shown = str(int.from_bytes(value, "big"))
        attrs.append(f"{ATTRS.get(atype, 'type-' + str(atype))} ({atype}): {shown}")
        pos += alen
    return {"code": CODES.get(data[0], f"code-{data[0]}"),
            "identifier": data[1], "length": length, "attributes": attrs}

if __name__ == "__main__":
    raw = bytes.fromhex(sys.argv[1].replace(":", "").replace(" ", ""))
    result = parse_radius(raw)
    print(f"{result['code']} id={result['identifier']} len={result['length']}")
    for line in result["attributes"]:
        print(" ", line)
```

Example: an Access-Accept whose decode shows `Tunnel-Private-Group-Id (81): 40` beside `Session-Timeout (27): 28800` is a checkable authorization claim — VLAN 40, eight-hour session — that can be diffed against policy and against the subnet the test client actually received. Keep decodings with the RADIUS log extract they came from; the parser proves structure, the log proves provenance.

## Tooling

> [!TIP]
> Tooling is described by role and concept. Use versions your lab has validated; enterprise EAP behaviour changes between releases, so pin and record versions in evidence. Never assume a tool path or install location from memory — install and verify in your own environment.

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

### Worked finding — GTC downgrade, written correctly

- Evidence: lab supplicant profiled for PEAP-MSCHAPv2 (the production
  method) associates to the rogue stack; when the rogue offers
  EAP-GTC as the inner method instead, the supplicant accepts and
  returns the test account's password as a GTC response (rogue log
  ref, timestamp, negotiated method recorded from the capture, not
  only from the rogue's log).
- Finding: the supplicant profile does not lock the inner method.
  Any rogue RADIUS that can get this population to start PEAP can
  ask for the credential in cleartext-equivalent form, skipping the
  cracking step entirely.
- Path: harvest in range -> immediate credential use as that user
  on the WLAN and, where the same password serves other single-
  factor services in scope, a candidate for T1078 follow-on —
  stated as candidate, not as performed use.
- What this does NOT claim: that production RADIUS offers GTC
  (the rogue offered it; production method inventory from Phase 1
  showed MSCHAPv2 only), or that populations whose profiles lock
  the inner method share the exposure.
- Retest: same rogue, same GTC offer; closure requires the
  supplicant to refuse the inner-method change and send no material.

### Relay — protocol detail that decides feasibility

| Question | Why it decides the outcome |
|----------|----------------------------|
| Is the material a live exchange or a stored capture? | MSCHAPv2 uses fresh challenges per session; a stored response does not replay into a new session on a correct implementation — live proxying and stored replay are different techniques with different verdicts |
| Does the target service use the same inner method and credential domain? | A response meaningful to one RADIUS realm is not automatically meaningful to another service; cross-protocol reuse usually reduces to crack-then-authenticate, which must be labelled as reuse, not relay |
| Is there cryptographic binding between tunnel and inner auth? | TEAP's compound binding exists precisely to tie the inner method to the tunnel; PEAP's optional crypto-binding (MS-Crypto-Binding) is unevenly enforced — record whether the population enforces it before claiming a tunnel-relay position |
| Does the target enforce EPA / channel binding / signing in its own domain? | Those controls belong to the target service (SMB/LDAP/HTTP families) and decide whether a relayed credential exchange completes there; a wireless capture does not override them |
| What did the lab pair actually do? | One observed lab completion between two test systems, with versions and settings recorded, outweighs any amount of "should relay" reasoning; one observed failure with its protocol reason is equally reportable |

wpa_sycophant-class tooling is the documented public lineage for
PEAP relay experimentation (a wpa_supplicant variant built to relay
the inner MSCHAPv2 exchange from a rogue-AP victim toward a real
network association). Name it as lab research tooling, demonstrate
only between test systems, and do not upgrade its existence into a
claim that relay works against a given production configuration.

### Evidence pitfalls specific to enterprise wireless

| Pitfall | Why it misleads | Correct handling |
|---------|-----------------|------------------|
| Counting associations as captures | A supplicant can associate, start EAP, and still refuse the rogue cert — no inner material changes hands | Count attempts, tunnel completions, and inner-material captures as three separate numbers |
| Reporting the rogue's log without a capture | Rogue tooling can log optimistically or mis-parse a failed exchange | At least one representative capture per population corroborates the log |
| Testing with a tester who behaves better than users | A security-aware tester declines prompts real users accept, understating exposure | Tester follows the client's own user instructions literally, including their silences; deviations are recorded |
| One OS, whole-fleet verdict | Validation defaults and prompt behaviour differ per OS, version, and management state | Per-population findings; untested populations are listed as untested |
| Expired-cert noise during the test window | If production RADIUS cert rotation happens mid-test, failures and prompts have a second cause | Record production cert state at window start and end; pause and re-baseline if it changes |

### RADIUS log correlation — minimum joins for a defensible verdict

| Join | Fields that must line up | What a mismatch means |
|------|--------------------------|-----------------------|
| Rogue log <-> capture | Timestamp, supplicant MAC, outer identity, negotiated method | Uncorroborated rogue log — downgrade the claim to tool-reported, not observed |
| Capture <-> real RADIUS log | Same supplicant, same window: real server should show absence or failure while the rogue shows capture | If the real server shows a success for the same window, the client may have used the real network — investigate before claiming capture |
| Controller <-> RADIUS | Association record on a foreign BSSID with no matching real-RADIUS success is the twin signature | Association on a managed BSSID with a RADIUS success is ordinary service, not a rogue event |
| Helpdesk <-> test window | Prompt reports timestamped inside the window support the user-approvable-trust finding | Prompt reports outside the window suggest a separate production cert event — re-baseline |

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

### Certificate pinning guidance — the exact profile contract

A strict supplicant profile is a contract with five clauses. A
retest checks each clause separately, with the cert variant that
tests it (see the rogue methodology table).

| Clause | Exact requirement | Variant that tests it |
|--------|-------------------|-----------------------|
| CA pin | Trust ONLY the issuing CA (ideally a dedicated private RADIUS CA whose key is used for nothing else) | Self-signed rogue and wrong-CA rogue must both fail |
| Server name | Require an exact SAN (or an explicit small list covering every legitimate RADIUS node); substring/regex-any matching is not a name check | Valid public-CA cert with a different name must fail |
| Validation on, fail closed | No inner credential is sent when validation fails; there is no "connect anyway" state in the profile | Every rogue variant must yield zero inner material, not merely a warning |
| User cannot approve trust | Trust changes require admin/MDM action; first-join prompts for the corporate SSID are a defect, not a feature | Tester acting as a cooperative user still cannot connect |
| Lifecycle | Cert renewal is profile-aware: new cert from the same CA + same name needs no user action; CA changes are a managed rollout, rehearsed before the old CA expires | Retest after a rotation, not only in the steady state |

Delivery mechanisms, in preference order: MDM/GPO-generated profile;
onboarding system that installs a profile (eduroam CAT is the
reference public example — GEANT's Configuration Assistant Tool
generates per-institution profiles pinning CA and server names);
certificate-based onboarding that installs both the EAP-TLS client
cert and the validation profile together. A PDF of manual steps is
not a delivery mechanism for validation — the BYOD walkthrough in
Workflow is the standing example of why.

### EAP-TLS migration — phased path that survives contact with a real estate

| Phase | Move | Exit criterion |
|-------|------|----------------|
| 0. Fix validation where you stand | Enforce the five-clause contract on existing PEAP/TTLS populations | Rogue test yields zero captures on every managed population; BYOD moved to profile-based onboarding |
| 1. Stand up issuance | Private CA / AD CS / MDM-SCEP-EST path with least-privilege templates, no requester-supplied SAN without verification, revocation (CRL/OCSP) actually published and checked by RADIUS | Lab cert lifecycle proven end to end: enrol, authenticate, revoke, observe refusal |
| 2. Pilot on the easiest fleet | Managed laptops with TPM/Secure-Enclave key storage, non-exportable keys, short-to-moderate validity with automated renewal | Pilot population authenticates by EAP-TLS for a full renewal cycle with helpdesk load measured, not assumed |
| 3. Dual-run by SSID or by RADIUS policy | Same SSID can offer EAP-TLS and (strictly validated) PEAP during migration, with RADIUS logging method per population so progress is a number | Method mix reported monthly; PEAP population is a named, shrinking list, not an unknown |
| 4. Hard populations | Printers/IoT/phones: EAP-TLS where the supplicant supports it; otherwise MAB + profiling + dedicated segmentation, recorded as accepted weaker auth with an owner and a review date | No device class is silently on the weakest method; every exception has a segment and an owner |
| 5. Retire the password path | Disable MSCHAPv2 inner methods on RADIUS for migrated SSIDs; keep a break-glass lab SSID for regression testing | Rogue-RADIUS test against production SSID has nothing left to harvest: EAP-TLS refusals are the only result |
| Throughout | Keep the rogue test in the calendar | Every profile, cert, or RADIUS change re-runs the negative control and one rogue variant before closure |

What migration does NOT fix, stated so it is not oversold: EAP-TLS
does not segment the network after association, does not authorize
what an authenticated device may reach, and does not protect a
device whose private key was issued exportably and then copied.
Phase 7 checks and segmentation work remain necessary after the
migration is declared done.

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

Every named technique in this file is real and sourceable; nothing is invented for length.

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

- [ ] EAP method recorded by IANA type / negotiated name per population, including inner method and version where observable.
- [ ] Each rogue certificate variant's result recorded separately (self-signed, wrong-name, expired, wrong-CA), not collapsed into one verdict.
- [ ] MSCHAPv2 reporting distinguishes capture, NT-hash reduction, and dictionary password recovery as separate steps.
- [ ] RADIUS review covered shared secrets, Message-Authenticator / BlastRADIUS (CVE-2024-3596) scope, and RadSec state per RADIUS flow.
- [ ] NAC/MAB/fallback classes considered where the same policy governs WLAN exceptions, with configuration evidence rather than assumption.
- [ ] EAP-TLS migration or strict-validation path in Defence notes is phased, with an exit criterion per phase.

## Sources & references

Authoritative and primary sources the expanded content is anchored to:

- IEEE 802.1X (port-based network access control, including the 802.1X-2010 revision and its relationship to MACsec / IEEE 802.1AE); IEEE 802.11i and 802.11w for the WLAN security context.
- IETF RFC 3748 (EAP), RFC 5216 (EAP-TLS) and RFC 9190 (EAP-TLS with TLS 1.3), RFC 5281 (EAP-TTLS), RFC 4851 (EAP-FAST), RFC 5931 (EAP-pwd), RFC 7170 (TEAP), RFC 4186 / RFC 4187 / RFC 5448 (EAP-SIM/AKA/AKA-prime), RFC 7664 (Dragonfly, for EAP-pwd context).
- IETF RFC 2865 (RADIUS), RFC 5176 (Dynamic Authorization), RFC 6614 (RADIUS over TLS / RadSec), RFC 7360 (RADIUS over DTLS), RFC 9765 (RADIUS/1.1).
- BlastRADIUS research and disclosure (2024): CVE-2024-3596, CERT/CC VU#456537, the blastradius.fail disclosure site, and FreeRADIUS guidance (DeKok) on requiring Message-Authenticator — MD5 chosen-prefix forgery against the RFC 2865 Response Authenticator where Message-Authenticator is not required.
- Marlinspike & Hulton, DEF CON 20 (2012), "Defeating PPTP VPNs and WPA2 Enterprise with MS-CHAPv2" (ChapCrack) — MSCHAPv2 reduced to single-DES strength; building on Schneier, Mudge et al. cryptanalysis of Microsoft's PPTP/MSCHAP (1999).
- Vanhoef & Ronen, Dragonblood (IEEE S&P 2020) for the EAP-pwd findings — CVE-2019-13456 (FreeRADIUS EAP-pwd information leak) alongside the SAE family.
- hostapd-wpe (Antoniewicz) documentation and patch behaviour; hostapd-mana and eaphammer project documentation — rogue AP/RADIUS architecture, credential logging, and GTC-downgrade negotiation; w1.fi hostapd / wpa_supplicant documentation as the reference implementation.
- FreeRADIUS documentation — server configuration, inner-method control, logging, RadSec support, and Message-Authenticator enforcement.
- Cisco documentation: MAC Authentication Bypass (MAB) configuration guides (MAC-as-username/password model, standalone and fallback MAB) and EAP-FAST/PAC provisioning material.
- Duckwall, "A Bridge Too Far", DEF CON 19 (2011) — transparent-bridge 802.1X bypass; Legrand / Orange CyberDefense, FENRIR (Hack In Paris 2017) and the NACkered lineage — bridge/NAT bypass tooling practice.
- GEANT eduroam Configuration Assistant Tool (CAT) documentation — generated profiles pinning CA and RADIUS server names as the public reference for onboarding done correctly.
- MITRE ATT&CK: T1557.004 (Evil Twin), T1557 (Adversary-in-the-Middle), T1040 (Network Sniffing), T1110 (Brute Force), T1078 (Valid Accounts), T1200 (Hardware Additions).
- HackTricks wireless / 802.1X chapters and DEF CON Wireless Village practice — practitioner indexes for rogue-RADIUS and NAC-bypass workflows, cross-checked against the standards and research above.
- Android enterprise Wi-Fi documentation (certificate validation requirements and the removal of the casual do-not-validate flow in Android 11-era enterprise configuration) and vendor MDM/GPO profile documentation for Windows, Apple, and Linux wpa_supplicant (`ca_cert`, `altsubject_match`, `domain_suffix_match`) validation fields.

- Verified entry points: RFC 3748: Extensible Authentication Protocol (EAP)
  https://www.rfc-editor.org/info/rfc3748/ · RFC 5216: The EAP-TLS Authentication Protocol
  https://www.rfc-editor.org/info/rfc5216/ · RFC 9190: EAP-TLS Authentication Protocol with TLS 1.3
  https://www.rfc-editor.org/info/rfc9190/ · RFC 5281: Extensible Authentication Protocol Tunneled
  Transport Layer Security Authenticated Protocol Version 0 (EAP-TTLSv0)
  https://www.rfc-editor.org/info/rfc5281/ · RFC 2865: Remote Authentication Dial In User Service
  (RADIUS) https://www.rfc-editor.org/info/rfc2865/ · RFC 6614: Transport Layer Security (TLS)
  Encryption for RADIUS https://www.rfc-editor.org/info/rfc6614/ · RFC 7593: The eduroam
  Architecture for Network Roaming https://www.rfc-editor.org/info/rfc7593/ · BlastRADIUS
  https://www.blastradius.fail/ · FreeRADIUS https://freeradius.org/ · eduroam Configuration
  Assistant Tool (CAT) https://cat.eduroam.org/ · hostapd-wpe
  https://github.com/OpenSecurityResearch/hostapd-wpe

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-wpa-enterprise - 802.1X rogue AP and MSCHAPv2 capture.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_wpa_enterprise.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py wpa-enterprise --help
```

Sinopsis: `usage: wpa_enterprise [-h] [--ssid SSID] [--iface IFACE] [--channel CHANNEL] [--out OUT] [--user USER] [--challenge CHALLENGE] [--response RESPONSE] [--wordlist WORDLIST] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py wpa-enterprise --ssid 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py wpa-enterprise --evidence ./evidence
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
| `--out OUT` | — |
| `--user USER` | — |
| `--challenge CHALLENGE` | — |
| `--response RESPONSE` | — |
| `--wordlist WORDLIST` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
