---
name: telecom-5g-security
description: Assess telecom and 5G security in lab and private networks, covering SS7 and Diameter concepts, 5G core SBA surfaces, SUPI/SUCI privacy, roaming, SIM/eSIM and signalling firewalls.
---

# Telecom & 5G Security

Assess mobile network security where it can lawfully be assessed: in laboratories, private networks and formal engagements -- from legacy signalling concepts through the 5G service-based core.

## Overview

Level: Advanced

Mobile networks are several networks wearing one name. A subscriber standing
in one place can be served by a 2G-era signalling relationship, a 4G Diameter
interconnect, a 5G standalone core and an eSIM provisioning system, all at
once, because operators run generations in parallel and roam across all of
them. Security assessment that only looks at the newest generation misses
where the exposure actually lives.

| Generation / domain | Core signalling | Identity over the air (legacy problem / fix) | Interconnect protection model |
|---|---|---|---|
| 2G (GSM) | SS7 / MAP over SCCP / TCAP, often via SIGTRAN | IMSI in clear in some procedures; no network authentication of the base station in GSM | Trusted-club assumption; GSMA FS.07 / FS.11 controls retrofitted |
| 3G (UMTS) | SS7 / MAP, SIGTRAN | IMSI exposure remains possible; mutual authentication added | SS7 controls as above |
| 4G (LTE / EPC) | Diameter (e.g. S6a between MME and HSS, 3GPP TS 29.272) | IMSI can be sent in clear before security is established, enabling IMSI catchers | TLS / DTLS / IPsec required by RFC 6733 but hop-by-hop; Diameter Edge Agents; GSMA FS.19 |
| 5G NSA (non-standalone) | 4G EPC core with 5G radio | Inherits EPC identity exposure; SUCI / SEPP benefits of 5GC do not apply | Diameter-era controls still govern the core |
| 5G SA (standalone) | HTTP/2 service-based architecture (SBA) in 5GC | SUPI concealed as SUCI using ECIES (TS 33.501 clause 6.12); never sent in clear by design | SEPP on N32 between PLMNs, TLS plus PRINS application-layer protection (TS 33.501) |
| Provisioning (all generations) | GSMA Remote SIM Provisioning | EID identifies the eUICC; profiles carry IMSI / SUPI and keys | GSMA PKI, SGP.22 (consumer) / SGP.32 (IoT) flows, certified SM-DP+ and eUICC |

The organising facts for this skill:

- Legacy signalling was designed for a closed set of trusted operators.
  SS7 and, to a large degree, Diameter accept messages based on plausible
  addressing and interconnect presence rather than strong per-message
  authorisation. That design assumption, not a single bug, is the threat.
- 5G standalone is a genuine redesign, not a patch. Concealed permanent
  identity (SUCI), home-controlled authentication (5G AKA with AUSF
  confirmation), OAuth 2.0 authorisation between network functions, and a
  security proxy (SEPP) at every roaming border are architectural changes
  defined in 3GPP TS 33.501.
- Most 5G protections are conditional. They depend on standalone deployment,
  on the operator provisioning non-null SUCI protection, on TLS actually
  being enabled between network functions, and on interworking with older
  generations not silently bypassing them. Assessment is largely the work
  of checking whether the conditions hold.
- The 5G core is cloud-native software. Network functions are workloads
  holding X.509 certificates and OAuth tokens, commonly deployed on
  Kubernetes. Container, secrets and API governance failures are now core
  network failures.

Scope of this skill:

| In scope | Out of scope / handled elsewhere |
|---|---|
| SS7 / Diameter threat concepts at architecture level, for defence and assessment | Interception how-to against live networks (excluded absolutely) |
| 5G core SBA surface review (NRF, OAuth, TLS, SCP models) | Radio-layer exploit development |
| SUPI / SUCI configuration and privacy assessment | Baseband firmware reverse engineering in depth |
| Roaming security review (SEPP, N32, PRINS; Diameter / SS7 interworking) | Commercial roaming agreement negotiation |
| SIM / eSIM provisioning surface review (SGP.22 / SGP.32 roles) | SIM manufacturing and personalisation plant operations |
| Signalling firewall rule review against GSMA categories | Operating a production signalling firewall |
| Lab / private 5G assessment methodology (open-source cores, test UEs) | Any testing on live carrier networks without a formal engagement |
| GTP security concepts for roaming / user plane (GSMA FS.20 / FS.37) | Lawful interception system operation |

Governing documents the assessor must be able to name and locate:

| Document | Issuer | What it defines |
|---|---|---|
| TS 23.501 | 3GPP | 5G system architecture; network functions in clause 6.2; communication models in Annex E |
| TS 23.502 | 3GPP | 5G procedures (registration, session management) |
| TS 23.003 | 3GPP | Numbering and identifiers; SUCI format in clause 2.2B |
| TS 33.501 | 3GPP | 5G security architecture: access, SBA, roaming, SUCI (clause 6.12), SEPP (clause 5.9.3.2 in cited releases) |
| TS 33.401 | 3GPP | LTE / EPC security architecture (comparison baseline) |
| TS 29.500 | 3GPP | Technical realisation of the SBA (HTTP/2, JSON, TLS) |
| TS 29.510 | 3GPP | NRF services (registration, discovery, access token) |
| TS 29.573 | 3GPP | N32 interconnect / SEPP-related stage-3 material (as cited in release documentation) |
| TS 29.272 | 3GPP | Diameter S6a (MME-HSS) |
| TS 29.281 | 3GPP | GTP user plane (GTP-U) |
| RFC 6733 | IETF | Diameter base protocol |
| ITU-T Q.700 series | ITU-T | SS7 introduction and architecture |
| FS.07, FS.11 | GSMA | SS7 / SIGTRAN security analysis; SS7 interconnect monitoring and firewall guidelines |
| FS.19 | GSMA | Diameter interconnect security |
| FS.20, FS.37 | GSMA | GTP security (control plane context; GTP-U user plane) |
| FS.21 | GSMA | Interconnect signalling security recommendations (risk-based framework) |
| FS.36 | GSMA | 5G interconnect security |
| FS.40 | GSMA | Private / non-public network security guidance (as cited in 5G guidance) |
| FS.52 | GSMA | Global Title leasing code of conduct (public) |
| IR.77, IR.82, IR.88 | GSMA | GRX / IPX backbone security; SS7 security implementation; LTE roaming guidelines (as summarised by ENISA) |
| SGP.21, SGP.22 | GSMA | eSIM architecture and consumer RSP technical specification |
| SGP.31, SGP.32 | GSMA | IoT eSIM architecture and technical specification (eUICC IoT / eIM model) |
| SGP.23, SGP.24, SGP.25, SGP.33 | GSMA | eSIM test, compliance, protection profile and related assurance material |

Access note: most GSMA FS and SGP documents are member-restricted or
sold / licensed. This skill describes them at the level public GSMA pages,
ENISA summaries and operator guidance make available, and directs the
assessor to work from the licensed current version inside an engagement.

Terminology:

| Term | Meaning |
|---|---|
| PLMN | Public Land Mobile Network (one operator network, identified by MCC / MNC) |
| SUPI | Subscription Permanent Identifier (IMSI-based or NAI-based forms) |
| SUCI | Subscription Concealed Identifier; the SUPI concealed with the home network public key |
| SIDF | Subscription Identifier De-concealing Function, in the UDM; recovers SUPI from SUCI |
| 5G-GUTI | Temporary identifier allocated by the AMF |
| PEI | Permanent Equipment Identifier (IMEI-based) |
| SBA | Service-Based Architecture of the 5G core |
| NF | Network Function (AMF, SMF, UPF, AUSF, UDM, NRF, PCF, NEF, SEPP, SCP and others) |
| SBI | Service-Based Interface between NFs (HTTP/2 APIs) |
| SEPP | Security Edge Protection Proxy, at the PLMN border for roaming |
| N32 | Inter-PLMN interface between SEPPs (N32-c control, N32-f forwarding) |
| PRINS | Protection for Inter-PLMN Signalling: application-layer protection for N32-f (JWE encryption, JWS-signed modifications by intermediaries) |
| DEA | Diameter Edge Agent |
| GT | Global Title, SS7 addressing identity whose leasing is governed by GSMA FS.52 |
| IPX | IP Packet Exchange, the inter-operator IP backbone succeeding GRX |
| RSP | Remote SIM Provisioning |
| eUICC | Embedded UICC (the eSIM chip); EID is its identifier |
| SM-DP+ | Subscription Manager -- Data Preparation+ (profile preparation and delivery server) |
| SM-DS | Subscription Manager -- Discovery Service |
| LPA / eIM | Local Profile Assistant (consumer devices) / eSIM IoT remote Manager (IoT model) |

## When to use

| Trigger | Typical deliverable |
|---|---|
| Private / campus 5G network is being deployed or accepted | Lab-grade security assessment of the actual core build and configuration |
| Operator or MVNO engagement covers interconnect security | Signalling firewall and roaming control review against GSMA categories |
| 5G SA migration is planned from NSA / EPC | Gap analysis: which TS 33.501 protections the target design actually activates |
| SUCI privacy claim needs verification | Configuration and test-UE evidence on protection scheme use (null vs Profile A / B) |
| eSIM launch or SM-DP+ vendor selection | Provisioning surface and authorisation review |
| University / research lab builds a cellular testbed | Safe lab design: isolation, licensing, test SIMs, RF containment |
| Incident involving suspected signalling abuse | Architecture-level review of exposure and monitoring gaps (defensive) |
| Product team ships a 5G core component (NF, SEPP, firewall) | Specification-conformance and negative-test review |
| Regulator / auditor asks for interconnect control evidence | Control mapping to FS.11 / FS.19 / FS.21 / FS.36 with evidence |

Do not use this skill to justify activity on networks the tester does not
own or hold a formal engagement for. There is no "light" version of
signalling testing against a live carrier: the authorization section below
is the method, not a preamble to skip.

## Authorization & scope

Authorization gate: target, scope and permission are recorded before any
active step. For telecom work the gate is stricter than for most domains,
because signalling and radio actions can affect third parties and public
safety services.

| Field | What must be recorded |
|---|---|
| Network identity | Lab / private PLMN identifiers (MCC / MNC used), or the engaging operator's network under contract |
| Legal basis | Ownership of the lab network, or formal engagement with the operator / enterprise that owns the private network |
| Spectrum basis | Licensed, licence-exempt test arrangement, shielded / cabled setup, or regulator test licence covering any RF emission |
| Core inventory | Core implementation and version, NF list, interfaces enabled, roaming / interconnect links (must be none to live networks unless explicitly engaged) |
| Subscriber scope | Test SIMs / test eSIM profiles only, with their SUPIs / IMSIs recorded as test assets |
| Permitted actions | Configuration review / passive capture in lab / active test messages inside lab / fuzzing inside lab, each listed explicitly |
| Prohibited actions | Connection to live carrier interconnects, use of production Global Titles or production roaming links, emission outside containment -- prohibited unless the engagement explicitly and separately authorises them |
| Emergency services consideration | Test UEs must not be able to place real emergency calls onto public networks; lab design must address this |
| Data handling | Captures may contain test subscriber data only; any accidental third-party data triggers stop, quarantine and the engagement's disclosure path |
| Stop conditions | Any traffic seen from outside the lab scope, any effect on a non-test subscriber, any loss of RF containment |

Hard boundaries:

- Authorized use only: own lab networks, private networks under ownership
  or contract, or formal engagements with the network operator.
- No testing against live carrier networks -- including signalling probes,
  roaming tests with production identities, or "passive" interconnect
  observation -- outside a formal engagement with that operator.
- No interception activity against live networks is described or performed
  under this skill. SS7 / Diameter material is kept at concept and
  architecture level for defensive and assessment purposes.
- Radio work follows spectrum law in the test location. The default lab
  pattern is cabled / attenuated or shielded (Faraday) RF, test PLMN IDs
  and test SIMs, so no public network can be reached or disturbed.
- Assessment of a production operator (under engagement) is configuration,
  rule and log review plus operator-executed tests. The assessor does not
  inject signalling into a production interconnect personally unless the
  engagement explicitly assigns that role with operator supervision.

Scope worksheet (one per network under assessment):

| Question | Answer to record |
|---|---|
| Deployment model | NSA or SA; vendor / open-source core; release level |
| Generations interconnected | 2G / 3G SS7 present? Diameter present? GTP roaming present? |
| SUCI state | Protection scheme provisioned (null / Profile A / Profile B); home network key provisioning process |
| SBA security state | TLS between NFs on or off per interface; OAuth token use enforced or optional in configuration |
| Roaming state | SEPP deployed? N32 protection mode (TLS only vs PRINS)? IPX provider and its modification role |
| Signalling firewalls | Present for SS7 / Diameter / GTP? Rule basis (GSMA categories)? Last tuning date |
| Provisioning state | Physical SIM process; eSIM SGP.22 / SGP.32 platform and authorisation workflow |
| Monitoring | Signalling monitoring, category alerting, SBA API logging, NRF token issuance logs |

## Workflow

1. Intake and authorization
   - Complete the authorization gate and scope worksheet.
   - Confirm lab isolation in writing: no live interconnect, contained RF,
     test subscribers only.
2. Architecture inventory (documents and configuration, no traffic)
   - Build the network function and interface map from the actual build:
     NFs, SBIs, N2 / N3 / N4, roaming edges, management and orchestration.
   - List every interworking path to older generations; each is a place
     where 5G protections can be bypassed by design.
3. Specification baseline
   - For each security property claimed (SUCI, SBA TLS, OAuth, SEPP /
     PRINS, slice authentication), name the governing clause (TS 33.501
     and friends) and the configuration item that activates it.
   - Mark each property: enforced, supported-but-off, absent, unknown.
4. Configuration review (core and edges)
   - SUCI provisioning, AKA options, NAS / AS security algorithms and
     user-plane integrity activation.
   - SBA: TLS enforcement, certificate issuance and rotation, NRF token
     policy, SCP communication model in use.
   - SEPP / interconnect and signalling firewall rule review.
5. Lab functional security testing (inside the lab only)
   - Test-UE registration behaviour: when SUCI vs 5G-GUTI is used, identity
     request handling, downgrade behaviour toward lab legacy nodes.
   - Negative tests on SBA APIs with invalid / wrong-audience tokens and
     missing client certificates, between lab NFs.
   - Roaming-path tests between two lab PLMNs (or lab SEPP pair) only.
6. Provisioning review
   - Walk the eSIM lifecycle with test profiles: issuance authorisation,
     activation code handling, download, enable / disable, transfer,
     revocation and audit trail.
   - Review physical SIM and test-SIM key management for the lab itself.
7. Monitoring and detection review
   - Confirm what the firewalls, SEPP and core actually log; run lab test
     cases that should alert, and verify the alert fires and is routed.
8. Findings, paths and reporting
   - Build Evidence -> Finding -> Path chains (see Evidence & reporting).
   - Distinguish design gaps (specification allows it), configuration gaps
     (control exists but is off) and implementation gaps (control on but
     behaving wrongly). Remediation differs for each.
9. Close-out
   - Remove test subscribers, test profiles and lab credentials created for
     the work; restore configurations; archive captures per data handling.

Phase exit criteria:

| Phase | Exit criterion |
|---|---|
| Intake | Authorization, spectrum basis and isolation confirmed in writing |
| Inventory | NF / interface map matches the running build, not the design slide |
| Baseline | Every claimed TS 33.501 property mapped to its activating configuration |
| Lab testing | Each negative test has a recorded expected vs observed result |
| Reporting | Each finding labelled design / configuration / implementation |

## Techniques

### Legacy signalling: architecture-level threat concepts

This section stays at concept and architecture level by design. It names
what defenders must screen for; it does not provide message construction,
addressing or procedures for use against any live network.

SS7 stack, as a defender needs it:

| Layer / element | Role | Security note |
|---|---|---|
| MTP / SCCP | Transport and addressing (Global Titles, point codes) | Addressing is an identity claim, not an authentication |
| SIGTRAN (SCTP-based adaptation, e.g. M3UA) | Carries SS7 over IP | IP carriage widens reachability; FS.07 analyses stack-layer security |
| TCAP | Transaction framing for MAP / CAP | No built-in sender authorisation |
| MAP | Mobility, SMS routing, subscriber data procedures | Operation classes are what FS.11 categorises for filtering |
| CAP | IN / prepaid charging control | Fraud-relevant; monitored under the same interconnect programme |

Threat concept classes (GSMA / ENISA framing):

| Concept class | What it means at architecture level | Primary defensive controls |
|---|---|---|
| Subscriber information disclosure | Interconnect queries that return subscriber state or location beyond what the requester needs | Category filtering, home-network checks, velocity limits, monitoring (FS.11) |
| SMS interception / redirection risk | Routing manipulation that diverts message delivery away from the legitimate serving node | SMS home routing, category filtering on routing / location operations, plausibility checks |
| Call / session manipulation risk | Signalling that alters where calls or sessions terminate | Origin and subscriber-state cross-checks at the firewall |
| Fraud enablement | Signalling abuse supporting bypass, premium or roaming fraud patterns | FS.11 / FS.21 monitoring, GT leasing discipline (FS.52), partner management |
| Denial of service against core nodes | Malformed or high-volume signalling aimed at HLR / HSS / MSC-class nodes | Rate limiting, screening at the edge, STP / DEA hygiene |
| Reconnaissance for other attacks | Probing that maps subscribers, nodes or GT allocations | Monitoring, uniform responses, minimal information return |

GSMA FS.11 category model (as summarised publicly by ENISA and industry
sources -- work from the licensed document in an engagement):

| Category | Definition (general terms) | Firewall treatment |
|---|---|---|
| Category 1 | Operations intended only for use inside one operator's own network | Block on arrival from interconnect partners without a specific agreement |
| Category 2 | Operations legitimate only from the subscriber's home network | Verify the sender's network matches the subscriber identity in the message |
| Category 3 | Operations partners legitimately send (e.g. location updating, authentication-related requests for roamers) | Stateful plausibility checks: roaming state, velocity (could this subscriber have moved there in the elapsed time?), partner agreement |

Public ENISA survey results cited in industry summaries found monitoring
coverage uneven -- roughly three quarters of respondents monitoring
Category 1 and well under half for Categories 2 and 3 in that survey.
Treat those figures as dated survey context, not current state; the
assessment point is to verify per-category coverage in the actual firewall.

Diameter: what changed and what did not:

| Property | SS7 / MAP | Diameter (4G) |
|---|---|---|
| Transport security | None native; SIGTRAN protections are deployment choices | RFC 6733 requires support for TLS / DTLS / IPsec, but protection is hop-by-hop and deployment-dependent |
| Trust model | Closed-club assumption | Largely inherited closed-club assumption over IPX |
| Key interfaces | MAP over TCAP | S6a (MME-HSS, TS 29.272), plus charging, policy and roaming interfaces |
| Edge element | STP screening | Diameter Edge Agent (DEA) screening and topology hiding |
| GSMA guidance | FS.07 (stack), FS.11 (interconnect firewall) | FS.19 (Diameter interconnect security) |
| Screening logic | Operation categories, GT checks | Origin-Realm / Origin-Host consistency with subscriber identity and arrival link, per FS.19-style checks |

GTP (roaming and user plane), concept level:

| Element | Note |
|---|---|
| GTP-C / GTP-U | Session control and user-plane tunnelling across GRX / IPX and within the core (TS 29.281 for GTP-U) |
| GSMA FS.20 | GTP security guidance for attacks arriving via GRX / IPX or the internet |
| GSMA FS.37 | GTP-U user-plane attack guidance |
| Assessment point | GTP interfaces historically lack built-in authentication / integrity; exposure control (private APN / backbone separation, filtering, TEID handling) is the review surface. Lab research on open-source cores (Black Hat USA 2025, Shaik and Jaschek) demonstrated identifier enumeration and encapsulation issues against lab cores -- cite as lab evidence about implementation hygiene, never as live-network results |

2G-era claims to flag as outdated in any source or report:

| Claim pattern | Why it is outdated |
|---|---|
| "IMSI catchers work the same on 5G" | SA 5G with non-null SUCI removes the cleartext permanent-identity exposure the classic catcher relies on; NSA and fallback paths are the accurate caveat |
| "SS7 is the whole signalling risk" | Diameter, GTP and now HTTP/2 SBA / N32 are co-equal interconnect surfaces in modern networks |
| "Encryption on the radio link protects the subscriber" | Radio ciphering never addressed interconnect trust or identity exposure before authentication |
| Tooling / tutorials built for GSM-only test networks | They do not exercise EPS / 5GS procedures and cannot evidence 5G claims |

### 5G security architecture (TS 33.501) property map

| Property | Mechanism | Clause anchor (TS 33.501) | Activation condition to verify |
|---|---|---|---|
| Permanent identity privacy | SUPI concealed as SUCI with ECIES under the home network public key; de-concealment only by SIDF in the home UDM | 6.12, Annex C | Home network key provisioned on USIM; non-null protection scheme configured |
| Primary authentication | 5G AKA (6.1.3.2) or EAP-AKA' (6.1.3.1); home control with AUSF confirmation to UDM | 6.1 | Method selection in UDM; serving network receives only the anchor key via SEAF in the AMF |
| Key hierarchy | Long-term key K in USIM / ARPF derives K_AUSF, then K_SEAF, K_AMF and NAS / RRC / UP keys; K_AUSF stays in the home network | 6.2 and Annex material | Correct derivation is a vendor property; assessor verifies algorithm configuration and test vectors in lab |
| NAS and AS security | NAS ciphering / integrity between UE and AMF; RRC and UP security between UE and gNB | 6.6 and related | Algorithm lists configured; null algorithms restricted to permitted cases (e.g. unauthenticated emergency) |
| User-plane integrity | Integrity protection for user traffic UE-gNB, new relative to 4G | 6.6.4 area (as cited in guidance) | Support is mandatory, activation is a policy choice -- record which |
| SBA authorisation | OAuth 2.0 client-credentials flow; NRF as authorisation server issuing signed (JWS) access tokens; TLS with mutual authentication between NFs | 5.9.2, 13.4 and related (as cited in guidance) | TLS actually enabled intra-PLMN; token validation enforced by producer NFs |
| Roaming edge security | SEPP as non-transparent proxy on N32; mutual authentication between SEPPs; topology hiding; sender / identity consistency checks; rate limiting | 5.9.3.2 area, clause 13 material | SEPP deployed on every roaming path; no Diameter / SS7 side path bypassing it for the same partner |
| Slice-specific authentication | NSSAAF relays slice-specific authentication / authorisation to an external AAA where used | 14.4 / 16 area (as cited in guidance) | Only where slice-specific AAA is part of the design |

### SUPI / SUCI in detail

SUCI construction (TS 23.003 clause 2.2B; TS 33.501 clause 6.12):

| Field | Concealed? | Purpose |
|---|---|---|
| SUPI type | No | IMSI-based, NAI-based and other defined types |
| Home network identifier (MCC / MNC or domain) | No | Routing toward the home network -- deliberately visible |
| Routing indicator | No | Routes within home-network de-concealment infrastructure |
| Protection scheme identifier | No | 0 = null scheme; 1 = Profile A; 2 = Profile B |
| Home network public key identifier | No | Which home key was used; 0 if and only if the null scheme is used |
| Scheme output | Yes (the protected part) | Concealed MSIN portion plus ephemeral-key material and MAC per profile |

| Profile | Construction (TS 33.501 Annex C) |
|---|---|
| Null scheme | No concealment. Permitted only in defined cases: unauthenticated emergency session without a 5G-GUTI, home network configuration, or no key provisioned. Any other routine use is a finding |
| Profile A | ECIES with Curve25519 (X25519), AES-128-CTR and HMAC-SHA-256 in the published profile description |
| Profile B | ECIES with NIST P-256 (secp256r1), AES-128-CTR and HMAC-SHA-256 in the published profile description |

When a SUCI is used at all (TS 33.501 rules, as summarised in guidance):
initial registration when the UE has no valid 5G-GUTI for the PLMN, identity
response (where the UE never sends the SUPI itself), and de-registration in
the no-GUTI initial case. Otherwise the 5G-GUTI, allocated by the AMF, is
the over-the-air identity, and the shortened 5G-S-TMSI is used for paging.

Assessment checks:

| Check | Method (lab / configuration) | Finding shape |
|---|---|---|
| Null scheme in routine use | Test USIM / profile configuration; lab registration capture with a test UE | Privacy control absent despite SA deployment |
| Key provisioning process | Who generates home network key pairs, how public keys reach USIMs, rotation and key-identifier management | Process gap: keys unrotated, shared across test and production, or undocumented |
| SIDF placement | De-concealment only inside home UDM; SUPI not exposed to visited network beyond specification need | Architecture deviation |
| Identity-request behaviour | Lab test: UE response to identity requests in defined states | UE or network requesting / sending permanent identity outside the specified cases |
| Downgrade path | Lab interworking test toward EPC / legacy: what identity the UE exposes there | Expected-by-design exposure that must be documented as residual risk, not hidden |
| Emergency-session handling | Configuration review of unauthenticated emergency handling | Null-scheme use bounded to the permitted case |

Quantum note, stated carefully: SUCI concealment rests on elliptic-curve
cryptography (ECIES), and N32 protection rests on TLS. GSMA post-quantum
guidance treats these as migration surfaces (harvest-now / decrypt-later
reasoning for identity privacy). An assessor records algorithm agility and
vendor roadmap statements; claims that a current deployment is
"quantum-broken" are not supportable and must not be made.

### 5G core SBA surfaces

Network functions and their assessment surface (TS 23.501 clause 6.2):

| NF | Job | Primary security review points |
|---|---|---|
| AMF | Registration, mobility, NAS termination, SEAF anchor | NAS security policy, identity handling, N2 (NGAP) peer validation |
| SMF | Session management, UPF control via N4 (PFCP) | PFCP peer scope, session authorisation from AMF / PCF context |
| UPF | User-plane forwarding, N3 / N6 / N9 | GTP-U handling, N6 exposure, separation from SBI network |
| AUSF | Home authentication, AKA confirmation | Key handling, UDM interaction, confirmation enforcement |
| UDM / UDR | Subscription data, SIDF de-concealment, ARPF credentials | Data access authorisation, credential storage protection |
| NRF | NF registry, discovery, OAuth authorisation server | Token issuance policy, registration authorisation, registry integrity |
| PCF | Policy control | Policy API authorisation, charging / QoS manipulation impact |
| NEF | Controlled exposure to external application functions | The internet-facing edge: authentication of AFs, exposure scope, rate limits |
| NSSF | Slice selection | Slice identifiers handling, selection integrity |
| NSSAAF | Slice-specific AAA relay | External AAA trust and credential handling |
| SCP | Service Communication Proxy for indirect communication | Routing / delegation policy in models C and D |
| SEPP | Roaming edge proxy on N32 | See roaming section below |

SBA mechanics to verify (TS 29.500 realisation):

| Mechanic | Expected state | Weak state (finding) |
|---|---|---|
| Transport | HTTP/2 over TCP, JSON bodies, TLS with mutual authentication between NFs | Plain HTTP inside the cluster "because it is internal" with no compensating network security, contrary to the TS 33.501 condition that TLS may only be omitted where security is provided by other means |
| Discovery | NFs register with NRF (Nnrf_NFManagement) and discover producers via NRF | Static hard-coded peer lists bypassing registry and token scope |
| Authorisation | Consumer NF obtains an NRF-issued OAuth 2.0 access token (client credentials), scoped to producer service; producer validates token (audience, scope, expiry, signature) | Tokens accepted without validation; one shared token for all NFs; tokens with excessive scope or lifetime |
| Communication model | One of TS 23.501 Annex E models A-D is chosen and documented (direct without / with discovery; indirect via SCP without / with delegated discovery) | Model unclear; SCP present but policy-free |
| Certificates | Per-NF X.509 identity, managed issuance, rotation and revocation | Shared wildcard certificate across NFs; manual certificate handling with no rotation |
| API errors | Problem-details style errors without internal detail leakage | Stack traces, internal addresses or subscriber data in error responses |

Cloud-native layer (assess as part of the core, not as an afterthought):

| Surface | Review point |
|---|---|
| Kubernetes platform hosting NFs | API server exposure, RBAC, admission control, image provenance for NF images |
| Secrets management | Long-term subscriber credentials must never appear in the orchestration layer; NF TLS keys and OAuth client secrets in a managed store with rotation |
| Management and orchestration (MANO) | Who can deploy or reconfigure an NF is equivalent to who can rewire the core; MFA and audit logging required |
| Logging pipeline | SBI access logs, NRF token issuance logs and SEPP logs centralised, tamper-evident and retained per policy |
| Exposure inventory | NEF APIs, management UIs and monitoring endpoints inventoried; nothing internet-reachable by accident |

Lab negative tests (lab NFs only):

| Test | Expected result |
|---|---|
| SBI request with no access token | Rejected by producer NF |
| SBI request with a token issued for a different producer / service (wrong audience / scope) | Rejected |
| SBI request with an expired token | Rejected |
| SBI request over TLS with an untrusted client certificate | Connection rejected |
| NF registration attempt by an unauthorised workload | Rejected by NRF; event logged |
| NEF API call from an unauthenticated external client | Rejected; rate limiting observable on repeated attempts |

Network slicing checks:

| Check | Note |
|---|---|
| S-NSSAI handling | Slice identifiers (SST / SD) are selection labels, not secrets; security comes from authorisation of the subscription to the slice, verified in UDM data |
| Slice isolation claim | Ask what enforces it: resource, transport and NF-instance separation vary widely; record the mechanism, not the marketing term |
| Slice-specific AAA | Where NSSAAF / external AAA is used, review that trust path separately |

### Roaming security

Roaming path by generation:

| Path | Protection elements | Residual review points |
|---|---|---|
| SS7 roaming (2G / 3G) | FS.11 firewall categories, SMS home routing, GT management (FS.52) | Category 2 / 3 coverage, partner GT inventory |
| Diameter roaming (4G) | DEA screening, FS.19 checks, IPsec / TLS between edges where deployed, IPX provider controls | Origin consistency checks, S6a and related interface exposure, IPX hop trust |
| GTP roaming (data) | FS.20 / FS.37 controls, backbone separation | GTP-U exposure, APN separation |
| 5G roaming (N32) | SEPP pair, N32-c security negotiation over TLS, N32-f protected by TLS or PRINS | PRINS vs TLS-only choice, intermediary modification policy, topology hiding verification |

SEPP duties to verify (TS 33.501 SEPP requirements, as summarised in
public guidance): acts as a non-transparent proxy for inter-PLMN SBI
messages; mutually authenticates the peer SEPP; negotiates the protection
mode; hides internal topology; verifies the sender is entitled to use the
network identity asserted in the message; applies rate limiting and
message filtering at the border.

PRINS, stated precisely: on N32-f, PRINS provides application-layer
protection so that roaming intermediaries (IPX providers) can make only
authorised modifications, recorded as signed patches (JWS) to the
JWE-protected message, rather than seeing or altering plaintext freely.
TLS-only N32-f protection instead trusts each hop. The assessor records
which mode each roaming relationship uses and which intermediary
modifications are authorised -- that authorisation list is a security
decision, not a transport detail.

Roaming review questions:

| Question | Why |
|---|---|
| Is every roaming relationship actually traversing the SEPP / DEA / firewall, with no legacy side path? | A single bypass path voids the border model |
| Which partners still interconnect via SS7 / Diameter only, and what categories are enforced for them? | Interworking partners define the real minimum security |
| What does the IPX provider log, modify and retain? | The provider is inside the trust boundary on TLS-hop models |
| Are inbound messages checked for identity consistency (sender vs subscriber home) on every protocol? | This is the FS.11 Category 2 / FS.19 principle generalised |
| Is outbound signalling monitored too? | Compromised internal elements misuse outbound trust |

### Signalling firewall assessment

Rule-review structure (any protocol):

| Dimension | What to extract from the rule set |
|---|---|
| Category coverage | Which FS.11 / FS.19 categories are blocked, which are monitored only, which are unhandled -- per partner direction |
| Identity consistency | Rules comparing claimed origin (GT, Origin-Realm / Host, SEPP identity) with subscriber home and arrival link |
| State and plausibility | Roaming-state cross-checks and velocity checks for Category-3-class traffic |
| Rate and volume | Per-partner and per-operation thresholds; behaviour on breach (block, alert, both) |
| Logging and alerting | Every block and category alert logged with partner, operation and subscriber reference (protected), routed to a monitored queue |
| Change control | Who can change rules, test process before production, last review date |
| Test evidence | Operator-run test messages per category in a test window, with expected vs observed handling recorded |

Common firewall findings:

| Finding | Explanation |
|---|---|
| Category 1 only | The easiest category is blocked; Categories 2 / 3 (where most abuse lives) are unmonitored |
| Rules without partner scoping | A rule correct for one partner is applied, or missing, for all |
| Firewall present, monitoring absent | Blocks occur but nobody reviews trends, so tuning and attack detection never happen |
| Test / lab GTs trusted in production rules | Leftover trust entries from integration testing |
| No GTP coverage beside SS7 / Diameter | The data-plane roaming path was never brought into the same programme (FS.20 / FS.37) |

### SIM and eSIM provisioning surfaces

Physical SIM baseline (brief, because it anchors eSIM comparisons):

| Element | Security property |
|---|---|
| Ki / K and OPc | Long-term key material personalised onto the card; transport and personalisation-bureau security protect it before issue |
| OTA platform (SMS / BIP-based card management) | Card content management uses secured OTA channels; platform authorisation is the control |
| SIM swap process (retail / care) | Identity proofing at swap is the dominant fraud control; technical card security does not compensate for weak proofing |

Consumer RSP architecture (GSMA SGP.21 architecture, SGP.22 technical):

| Role | Function | Assessment surface |
|---|---|---|
| eUICC | Tamper-resistant element holding profiles; identified by EID; holds GSMA CI-rooted certificates | Certification state (GSMA eUICC Security Assurance / eSA, protection profile SGP.25), EID handling in logs and systems |
| LPA (Local Profile Assistant) | Device-side component bridging user consent, eUICC interfaces (ES10 family) and server communication (ES9+ family) | Device implementation provenance; consent prompts cannot be bypassed by another app |
| SM-DP+ | Prepares, binds and delivers encrypted profile packages to a specific EID; mutual authentication with the eUICC under the GSMA PKI (certificate policy in SGP.14 material) | Issuance authorisation (who may order a profile for which subscriber), activation-code handling, server certification state |
| SM-DS | Discovery: tells a device where a waiting profile lives | Low data sensitivity by design; availability and integrity still reviewed |
| Profile | The operator credential set (IMSI / SUPI, keys, file system, applets) delivered as a bound, encrypted package | Binding to EID, package protection (including SCP03-based protection in the documented flow), install confirmation |

IoT RSP differences (SGP.31 / SGP.32): no user interface on the device, so
the model adds the eIM (eSIM IoT remote Manager) and fleet-manager
authorisation; the privileged identities are platform accounts and APIs,
which makes their credential governance the primary review target.

eSIM assessment checks:

| Check | Finding shape if weak |
|---|---|
| Profile issuance authorisation | Care / retail / API flow can issue an activation code with weak subscriber proofing -- the RSP cryptography is sound and irrelevant to this fraud path |
| Activation code treatment | Codes are bearer material until used; check binding to EID where supported, expiry, single use, and whether a confirmation code is required |
| QR / activation-code distribution channel | Codes sent over channels the subscriber does not control, or stored in CRM notes |
| Transfer flow (device change) | Treated with SIM-change-level proofing and notification, or silently self-service |
| Audit trail | Issuance, download, enable and delete events attributable to an operator, channel and subscriber verification event |
| Revocation / number recycling | Deleted profiles and recycled numbers cannot resurrect access to accounts that used the number as an identifier |
| SM-DP+ / platform credentials | Vendor and operator API credentials for profile ordering are vaulted, scoped and rotated; fleet (IoT) manager accounts have MFA and role separation |

Research context, stated with its limits: Aalto University researchers'
security analysis of the consumer RSP protocol (SGP.22 v2.3), presented at
Black Hat Europe 2024, modelled the protocol and reported that its security
goals hold between honest endpoints, with discussed scenarios assuming a
compromised SM-DP+ or eUICC endpoint. GSMA's published response concurs on
the honest-endpoint result and points to TLS integrity and the eSIM
certification process as mitigations. Assessor takeaway: endpoint and
issuance-process compromise, not protocol cryptanalysis, is the realistic
eSIM risk focus -- which matches the issuance-authorisation checks above.

SIM-swap / port-out adjacent controls (assess, do not conflate with RSP):

| Control | Note |
|---|---|
| Swap / port proofing and cooling-off notifications | Subscriber notified on a pre-existing channel before or immediately at change |
| Account-recovery dependence on SMS | High-value accounts relying on SMS codes inherit swap risk; NIST SP 800-63B treats PSTN out-of-band as restricted -- relevant context for enterprise findings |
| Carrier account credentials | The carrier account itself is now a provisioning credential; its MFA state belongs in the review |

### Lab and private network assessment methodology

Reference lab shapes (all isolated, test subscribers only):

| Shape | Components (documented open-source / commercial options) | Use |
|---|---|---|
| Core-only lab | Open-source 5G core (e.g. Open5GS, free5GC, OAI CN5G) on virtualised / container hosts; emulated or software UE | SBA, NAS and configuration testing without RF |
| SDR lab | srsRAN (or OAI RAN) gNB with a software-defined radio (e.g. USRP-class hardware) inside RF containment; commercial test UEs and programmable test SIMs | Full registration, identity and downgrade behaviour |
| Dual-PLMN lab | Two core instances with a lab SEPP pair / lab interconnect | N32 / PRINS and roaming-rule testing |
| Legacy lab | Osmocom-based GSM / EPC elements for interworking study | Interworking and downgrade documentation (GSM-era behaviour is studied here, not generalised to 5G) |
| Firewall lab | Signalling firewall (commercial or operator-provided) fed with recorded / generated lab signalling | Category rule testing before production change |

Published lab-research anchors for methodology:

- Stateful NGAP fuzzing research (Kookmin University, published 2026)
  derived AMF state models from 3GPP specifications and evaluated four
  open-source cores with hundreds of scenarios per implementation,
  reporting specification violations including security-relevant ones, all
  responsibly disclosed. Method lesson: specification-guided stateful
  testing finds logic flaws that crash-only fuzzing misses.
- Black Hat USA 2025 work (Shaik and Jaschek) tested multiple lab cores
  (open-source and commercial) with an SDR gNB and real phones, examining
  user-plane identifier handling and encapsulation. Method lesson: include
  the user plane (UPF / GTP-U) in scope; control-plane-only assessments
  miss a demonstrated class.
- Laboratory NAS / RRC test frameworks built on real UE stacks and SDR
  (2026 conference work) found parsing crashes in open-source cores using
  lab-only malformed signalling, explicitly not tested on live networks.
  Method lesson: robustness testing belongs in the lab build of the exact
  core version under assessment.

Lab test catalogue (minimum):

| Area | Tests |
|---|---|
| Identity | SUCI scheme observed; GUTI refresh behaviour; identity-request handling; emergency registration handling |
| Authentication | Wrong-key test USIM rejected; AKA confirmation failure handling; algorithm negotiation matches policy |
| SBA | Token negative tests (table above); TLS negative tests; NRF registration authorisation |
| Roaming (lab pair) | SEPP identity checks; PRINS modification accounting; topology hiding (internal NF addresses not leaked across N32) |
| Interworking | Behaviour toward lab EPC / legacy nodes documented as residual risk |
| Robustness | Specification-guided fuzzing of the interfaces the lab exposes (NGAP, NAS handling, SBI parsers), crash and recovery observation |
| Monitoring | Each negative test above should produce a log / alert; verify, do not assume |

Private-network specifics: enterprise private 5G often uses shared or
local spectrum, an on-premise or cloud-hosted core, and integration with
enterprise identity. GSMA FS.40 addresses non-public network security;
non-AKA authentication such as EAP-TLS with certificates is an option
noted in guidance for private deployments. Assess the enterprise IdP
integration, the management plane's reachability from the corporate LAN,
and SIM / device onboarding for operational technology endpoints with the
same rigour as the radio design.

## Tooling

| Tool | Documented role in this work | Limits / notes |
|---|---|---|
| Wireshark (with telecom dissectors) | Analysis of lab captures: Diameter, GTP, NGAP, NAS, HTTP/2 SBI, SCTP / SIGTRAN in lab environments | Decryption of TLS requires lab key material, which the lab design should provide |
| tshark / tcpdump | Scripted capture and filtering on lab hosts | Capture scope must stay inside the lab; interface selection is an authorization-relevant setting |
| Open5GS | Documented open-source 4G EPC and 5G core implementation used for labs and private networks | Lab findings describe that implementation and version, not "5G" generally |
| free5GC | Documented open-source 5G core (academic origin) used in labs and research | Same version-scoping rule |
| OAI (OpenAirInterface) CN5G / RAN | Open-source core and RAN used in research labs | Configuration complexity is itself a review item |
| srsRAN | Documented open-source RAN (eNB / gNB) used with SDRs in labs | RF use only inside containment / licensing |
| Osmocom (OsmoMSC / OsmoHLR family and related) | Open-source legacy cellular elements for interworking study | GSM-era behaviour studied for contrast; do not generalise results to 5G |
| Software-defined radios (USRP-class, bladeRF-class) | Lab radio front ends for gNB / test-UE work | Transmission regulated; containment and test PLMN configuration required |
| Programmable test SIMs / sysmoSIM-class cards and card readers | Lab subscriber provisioning with known test keys | Test keys must be lab-only and never reused toward any real network |
| Commercial UE / modem test devices | Repeatable registration and protocol behaviour observation | Use devices whose logging the assessor can read |
| Burp Suite / OWASP ZAP | NEF and management-API assessment under engagement, and SBA API exploration in lab | SBA testing primarily uses direct HTTP/2 clients; proxies need HTTP/2 support configured |
| HTTP/2 clients and API tooling (curl with HTTP/2, scripted clients) | NRF token flows and SBI negative tests in lab | Scripts and token material are lab credentials; handle and delete accordingly |
| Kubernetes / container tooling (kubectl, image scanners) | Platform review of cloud-native core deployments | Scope is the lab / private deployment under assessment |
| Certificate tooling (openssl, step-ca / internal CA tooling) | Inspecting NF certificates, chains, expiry and SANs in configuration review | Read-only inspection by default |
| Signalling firewall consoles (vendor) | Rule extraction and test-evidence review with the operator | Assessor reviews; operator executes production changes |
| GSMA / 3GPP specification libraries | Primary source verification for every clause cited | Use the current release version in the engagement; clause numbers shift between releases |

Tooling rules:

| Rule | Reason |
|---|---|
| Name implementation and version with every lab result | Open-source core behaviour varies sharply by version |
| Keep a tool inventory in the evidence pack | Reproducibility of negative tests depends on the exact client used |
| No tool is pointed at a live carrier address, GT, realm or PLMN from the lab | Lab isolation is the authorization boundary, enforced technically (no route), not just by intention |
| Prefer configuration and log evidence over traffic generation in production engagements | Production networks carry emergency and third-party traffic |

## Evidence & reporting

Evidence model: Evidence -> Finding -> Path. In telecom work a "path" is
the chain across generations, borders or trust domains that turns a local
gap into a subscriber- or network-level outcome.

Evidence record fields:

| Field | Content |
|---|---|
| Evidence ID | Stable identifier |
| Type | Configuration extract, lab capture, log extract, rule-set export, document reference with version |
| Source | System, NF / element, version, collection method |
| Scope proof | Lab identifiers / test subscriber references showing the evidence concerns only scoped assets |
| Integrity | Hash for files; timestamp and collector for extracts |
| Classification | Design / configuration / implementation (pre-tag findings at collection) |

Finding template:

| Field | Content |
|---|---|
| Title | Property and gap, e.g. "SUCI provisioned with null scheme on production-profile USIMs" |
| Class | Design / configuration / implementation |
| Specification anchor | TS / FS / SGP reference with release or version |
| Evidence | Evidence IDs; lab test name and expected vs observed result |
| Affected scope | Exact network, partner relationship, subscriber class or NF set -- never "the network" unqualified |
| Path | Cross-domain chain (see examples) |
| Risk statement | Subscriber privacy, fraud, availability or enterprise impact in concrete terms, without invented statistics |
| Recommendation | The control and its source (e.g. enforce FS.11 Category 2 checks; enable PRINS on named roaming relationships) |
| Retest criterion | Configuration value or lab test result that closes the finding |

Path examples (structure only):

| Path | Composition | Outcome class |
|---|---|---|
| T-1 | Null-scheme SUCI + NSA fallback exposing permanent identity on the EPC path | Subscriber identity privacy loss despite "5G" branding |
| T-2 | SBA TLS disabled intra-PLMN + flat cluster network + exposed orchestration API | NF impersonation / core reconfiguration path |
| T-3 | Category 1-only SS7 firewall + legacy interworking retained for roaming partners | Legacy signalling abuse reaches subscribers served by the 5G core |
| T-4 | Weak eSIM issuance proofing + carrier account without MFA | Number takeover independent of RSP protocol security |
| T-5 | TLS-only N32 with broad intermediary modification rights + no modification audit | Roaming message integrity rests entirely on intermediary trust |
| T-6 | NEF API exposed for an enterprise feature + weak AF authentication | External path into core-adjacent functions |

Reporting rules:

- State the deployment model in the first paragraph of every report: NSA
  vs SA decides which protections can even exist.
- Never convert lab results into live-network claims. Lab findings are
  phrased "in the lab build of X, version Y".
- Cite specifications by number, clause and release where the engagement
  provides them; where clause numbering differs between releases, say so
  rather than silently mixing releases.
- Percentages and survey figures (e.g. ENISA firewall-monitoring survey)
  are dated context, labelled with their source and year, never presented
  as the assessed network's state.
- Subscriber-impact language must be concrete and bounded: which
  subscribers, which data or function, under which preconditions.
- Include a residual-risk section for interworking: exposures that are
  inherent to retaining legacy generations, documented rather than scored
  as fixable findings.

## Defence notes

Operator / private-network defence baseline:

| Layer | Baseline controls |
|---|---|
| Interconnect (legacy) | Signalling firewalls implementing FS.11 (SS7) and FS.19 (Diameter) categories 1-3, SMS home routing, GT inventory and leasing discipline (FS.52), GTP controls per FS.20 / FS.37, all under the FS.21 risk-based framework |
| Interconnect (5G) | SEPP on all roaming paths, PRINS where intermediary modification must be constrained and audited, FS.36 guidance applied, topology hiding verified |
| Identity | Non-null SUCI profiles provisioned and verified, home key management with rotation, SIDF confined to the home UDM |
| Core SBA | Mutual TLS between NFs without silent exceptions, NRF-issued scoped OAuth tokens validated by producers, per-NF certificates with managed rotation, documented communication model (A-D) with SCP policy where used |
| Platform | Kubernetes hardening, image provenance, secrets management, MANO access with MFA and full audit |
| Exposure | NEF as the only external exposure path, authenticated application functions, rate limits, inventory of every published API |
| Provisioning | eSIM issuance with SIM-change-grade proofing, EID-bound activation where supported, full audit trail, SM-DP+ and fleet-manager credential governance |
| Monitoring | Signalling category alerting, SEPP and NRF token logs centralised, SBA anomaly detection, firewall rule review on a schedule |
| Lifecycle | Test GTs / realms / certificates purged after integration, decommissioned partner trust removed, lab credentials never valid in production |

Defence-in-depth synthesis (cross-source): the recurring pattern across
GSMA guidance, TS 33.501 and published incident analysis is that each
generation's controls only hold if the older paths beside them are
controlled too. A defensible posture is therefore expressed as a matrix --
generations (rows) by controls (border filtering, identity privacy,
authentication strength, monitoring) -- and any empty cell is either a
finding or a documented residual risk. Assessors should present that
matrix in every multi-generation report; it is the clearest honest picture
of where a network actually stands.

Private-network defence notes:

| Item | Note |
|---|---|
| Spectrum and isolation | Local / shared spectrum licences do not isolate the core; management-plane reachability is the usual enterprise gap |
| Identity integration | Enterprise AAA (including EAP-TLS options noted in FS.40-related guidance) must be reviewed as core authentication, not IT plumbing |
| Device onboarding | IoT endpoints with SGP.32 provisioning concentrate trust in the fleet platform; segment and monitor it |
| Vendor remote access | Core vendor support tunnels are interconnects for risk purposes; inventory and control them |

## Common mistakes

| Mistake | Why it fails | Correct practice |
|---|---|---|
| Treating "5G" as one security state | NSA deployments inherit the EPC security model; SA features do not apply | State NSA vs SA and verify per-property activation |
| Assuming SUCI is on because SA is deployed | The null scheme is a legitimate configuration state and silently removes the privacy property | Verify protection scheme identifier in configuration and lab registration |
| Claiming IMSI catchers are "solved" without caveats | Fallback, interworking and null-scheme cases retain exposure; non-standalone estates retain it wholesale | Bounded claim: SA + non-null SUCI + no fallback path in the tested configuration |
| Reviewing the 5G core but not interworking | Legacy paths bypass 5G controls by design | Inventory every interworking path and assess its controls |
| Describing SS7 risk with message-level procedures for live networks | Out of scope, unsafe and unlawful without operator engagement | Architecture-level concepts, defensive framing, lab-only practice |
| Treating Diameter TLS as end-to-end | RFC 6733 protection is hop-by-hop; IPX intermediaries terminate hops | Record the hop trust model per roaming relationship |
| Confusing SEPP presence with roaming security | TLS-only mode, broad PRINS modification rights or a bypass path can void the model | Verify mode, modification authorisations and path completeness |
| Scoring a signalling firewall by its purchase, not its rules | Category 2 / 3 coverage and monitoring are where programmes fail | Extract per-category, per-partner rule evidence |
| Blaming the RSP protocol for SIM-swap fraud | Published analysis finds the protocol sound between honest endpoints; issuance proofing is the failure point | Assess issuance authorisation and account proofing |
| Generalising open-source lab results to commercial cores (or the reverse) | Implementations differ; research papers scope their results carefully | Bind every result to implementation and version |
| Quoting 2G-era or undated statistics as current | Generations, deployments and survey bases change | Date and source every figure; flag outdated material explicitly |
| Forgetting the orchestration layer | Whoever can redeploy NFs owns the core, whatever the SBI controls say | Include MANO / Kubernetes access in every core review |
| Leaving lab interconnects or test trust in place after testing | Test GTs, realms and certificates become production attack surface | Close-out purge verified and evidenced |

## Self-check

- [ ] Authorization, spectrum basis and lab isolation are recorded before any active step.
- [ ] Deployment model (NSA / SA) and core implementation / version are stated for every claim.
- [ ] SUCI protection scheme is verified in configuration and, in lab, in observed registration behaviour.
- [ ] Every TS 33.501 property cited is mapped to its activating configuration or marked supported-but-off / absent.
- [ ] SBA review covers TLS enforcement, NRF token issuance and validation, certificate lifecycle and the communication model in use.
- [ ] Roaming review covers SEPP / DEA / firewall path completeness, N32 mode (TLS vs PRINS) and legacy partner categories.
- [ ] Signalling firewall evidence is per category and per partner, with monitoring verified, not assumed.
- [ ] eSIM review separates protocol security from issuance authorisation, and covers activation-code handling and audit.
- [ ] All active testing stayed inside lab / private scope with test subscribers only; no live carrier network was touched.
- [ ] SS7 / Diameter content remains at concept / architecture level with defensive framing throughout.
- [ ] Findings are classified design / configuration / implementation, each with a specification anchor and retest criterion.
- [ ] Outdated or generation-mismatched source material is flagged wherever it was encountered.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

3GPP specifications (consult the current release in an engagement; clause
numbers below follow the releases cited in public guidance):

- TS 23.501, System architecture for the 5G System (network functions, clause 6.2; communication models, Annex E).
- TS 23.502, Procedures for the 5G System.
- TS 23.003, Numbering, addressing and identification (SUCI format, clause 2.2B).
- TS 33.501, Security architecture and procedures for 5G System (security domains; 5G AKA and EAP-AKA', clause 6.1; key hierarchy, clause 6.2; SUCI, clause 6.12 and Annex C ECIES profiles; SBA and SEPP requirements including clause 5.9 and clause 13 material).
- TS 33.401, SAE security architecture (LTE baseline for comparison).
- TS 29.500, Technical realisation of the Service Based Architecture.
- TS 29.510, Network Repository Function services.
- TS 29.573, Public Land Mobile Network interconnection stage-3 material (N32 / SEPP).
- TS 29.272, Evolved Packet System MME and SGSN related interfaces based on Diameter (S6a).
- TS 29.281, GPRS Tunnelling Protocol User Plane (GTPv1-U).
- TS 33.220, Generic Authentication Architecture (key derivation background).

IETF and ITU-T:

- RFC 6733, Diameter Base Protocol (transport security requirements, hop-by-hop model).
- ITU-T Q.700 series, Introduction to Signalling System No. 7.

GSMA documents (member-restricted unless noted; described here from
GSMA's public pages and ENISA summaries):

- FS.07, SS7 and SIGTRAN Network Security.
- FS.11, SS7 Interconnect Security Monitoring and Firewall Guidelines (category model).
- FS.19, Diameter Interconnect Security.
- FS.20, GPRS Tunnelling Protocol (GTP) Security; FS.37, GTP-U security.
- FS.21, Interconnect Signalling Security Recommendations.
- FS.36, 5G Interconnect Security.
- FS.40, 5G private / non-public network security guidance (as cited in 5G security guidance).
- FS.52, Global Title Leasing Code of Conduct (public).
- IR.77 (GRX / IPX security), IR.82 (SS7 security implementation), IR.88 (LTE roaming guidelines), as summarised by ENISA.
- SGP.14 (eSIM certificate policy material), SGP.21 / SGP.22 (consumer RSP architecture and technical specification), SGP.23 / SGP.24 / SGP.25 (test, compliance, eUICC protection profile), SGP.29 (EID definition), SGP.31 / SGP.32 (IoT RSP), SGP.33 and the GSMA eUICC Security Assurance (eSA) scheme.
- GSMA, "Security Analysis of the Consumer Remote SIM Provisioning Protocol" response page (2024), addressing the Aalto University analysis.

Other standards and guidance:

- ENISA, signalling and interconnect security survey summaries (FS.11 category monitoring coverage figures, dated survey context).
- NIST SP 800-63B, Digital Identity Guidelines (PSTN out-of-band authentication treated as restricted; SIM-change risk signals).

Published research and practitioner sources:

- Aalto University, "Security Analysis of the Consumer Remote SIM Provisioning Protocol" (SGP.22 v2.3), presented at Black Hat Europe 2024; protocol goals hold between honest endpoints, with endpoint-compromise scenarios discussed.
- Shaik, A. and Jaschek, R., 5G core lab testing research presented at Black Hat USA 2025 (multiple lab cores, SDR gNB, user-plane identifier and encapsulation analysis).
- Kookmin University researchers, stateful NGAP fuzzing methodology for 5G core security verification (specification-derived AMF state model; four open-source cores; responsibly disclosed violations), published 2026.
- CNIT / University of Rome Tor Vergata laboratory work on controlled NAS / RRC message testing against open-source cores in laboratory settings (ITASEC / SERICS 2026 proceedings), explicitly lab-scoped.
- Open-source project documentation: Open5GS, free5GC, OpenAirInterface, srsRAN, Osmocom, Wireshark telecom dissectors.

Notes on contradictions and currency: public summaries of the GSMA
category model compress FS.11 wording; the licensed document governs in
an engagement. ADAC-style population statistics do not exist for operator
firewall coverage -- the ENISA survey figures used here are explicitly
dated. Claims that "5G encrypts the IMSI" are imprecise shorthand: the
accurate statement is that SA 5G conceals the SUPI as a SUCI under the
stated conditions, and this skill uses the accurate form throughout.
Material describing GSM-only or SS7-only risk as the complete telecom
threat picture is flagged as outdated wherever it would otherwise mislead
a 5G assessment. Post-quantum migration of SUCI (ECIES) and N32 (TLS) is
recorded as a GSMA-tracked planning surface, not as a present break.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
