---
name: telecom-5g-security
description: Assess telecom and 5G security in lab and private networks, covering SS7 and Diameter concepts, 5G core SBA surfaces, SUPI/SUCI privacy, roaming, SIM/eSIM and signalling firewalls.
---

# Telecom & 5G Security

Assess mobile network security where it can lawfully be assessed: in laboratories, private networks and formal engagements -- from legacy signalling concepts through the 5G service-based core.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Mobile networks are several networks wearing one name. A subscriber standing
in one place can be served by a 2G-era signalling relationship, a 4G Diameter
interconnect, a 5G standalone core and an eSIM provisioning system, all at
once, because operators run generations in parallel and roam across all of
them.

> **The principle:** Security assessment that only looks at the newest generation misses where the exposure actually lives.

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

> [!CAUTION]
> **Authorization gate.** Target, scope and permission are recorded before any
> active step. For telecom work the gate is stricter than for most domains,
> because signalling and radio actions can affect third parties and public
> safety services.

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

### SIM swap and port-out fraud: deep dive

The table above is the short version. This section is the long one,
because SIM swap is the fraud path assessors are most often asked about
and most often describe badly -- as a "SIM card hack", an RSP failure or
an SS7 problem. It is none of those. A SIM swap is an administrative
change in the carrier's own systems: the binding between a subscriber's
number (MSISDN, and behind it the subscription) and a SIM identity
(ICCID / eUICC profile) is moved to a SIM the attacker controls. No
signalling is exploited, no card cryptography is broken and the victim's
handset is never touched. The control that failed is identity proofing
in a customer-service process, and the asset that is actually stolen is
not the number itself but everything that treats control of the number
as proof of identity: SMS and voice one-time codes, password-reset and
account-recovery flows, and phone-number-based account lookup.

That is why the topic belongs in this skill even though it uses no
telecom protocol attack at all. The carrier's swap and port processes
are provisioning operations (see the issuance-authorisation checks
above), and their compromise converts directly into subscriber-level
account takeover outside the carrier. Assessment therefore covers the
process the way the sections above cover a firewall rule set: channel
by channel, proofing step by proofing step, with evidence.

Definitions, kept separate because the controls differ:

| Term | What actually changes | Who executes it |
|---|---|---|
| SIM swap (SIM change) | The number is rebound to a different SIM / eSIM profile at the same carrier; the old SIM loses service | The victim's own carrier |
| Port-out fraud | The number is transferred to a different carrier, onto an account the attacker opened there; the victim's account at the original carrier is closed or loses the line | The gaining (attacker's) carrier initiates; the losing (victim's) carrier releases the number |
| eSIM transfer | A SIM change or device change executed by issuing a new eSIM profile for the number, delivered digitally (activation code / QR, in-app or device-to-device transfer) instead of by handing over a physical card | The victim's carrier, increasingly via self-service |
| Carrier account takeover (as a precursor) | The attacker gains control of the subscriber's online carrier account (portal / app) and uses its self-service functions; no swap has happened yet | The attacker, against the carrier's customer-account authentication |
| Call forwarding / simultaneous-ring abuse | Calls (and sometimes messages) are redirected to the attacker's device without moving the number | The victim's carrier, at the attacker's request or via account access; noted by the FBI as a related social-engineering variant |

SIM swap vs port-out -- the distinction that decides the control set:

| Dimension | SIM swap | Port-out |
|---|---|---|
| Relationship abused | The victim's existing relationship with their own carrier | The number-portability process between two carriers |
| Attacker's prerequisite | Enough of the victim's data (or insider help) to pass the home carrier's swap proofing | An account at the gaining carrier plus the porting credentials the losing carrier requires (account identifiers and any port-out / transfer PIN the subscriber set) |
| Where proofing happens | Entirely inside one carrier: retail, care line, chat, app or portal | Split: the gaining carrier collects the request, the losing carrier validates and releases; each side sees only part of the picture |
| Victim's visible symptom | Service on the old SIM stops; the account otherwise still exists | Service stops and the line leaves the carrier entirely; the victim's carrier can no longer simply "swap it back" without a return port |
| Primary controls | Swap authentication, account lock on SIM changes, change notifications, employee-side gating | Port-out authentication, port lock / freeze, pre-release notification to the customer, inter-carrier fraud signalling and a return-port remediation path |
| Regulatory anchor (US example) | CPNI rules, 47 CFR 64.2010(h) | Local number portability rules, 47 CFR 52.37 |
| Assessment consequence | Test one carrier's channels against each other | Test both sides of the handover and the seam between them; a strong losing-carrier check can be undermined by a gaining carrier that submits requests carelessly, and vice versa |

The legitimate process, channel by channel. A swap is a routine,
high-volume customer-service operation -- lost phones, broken SIMs,
upgrades and eSIM conversions generate far more legitimate requests
than fraudulent ones, which is precisely the pressure the fraud abuses.
Identity proofing does not happen in one place; it happens (or fails)
independently in each channel, and the attacker only needs the weakest
one:

| Channel | Legitimate flow | Where proofing actually happens | Structural weakness the assessor records |
|---|---|---|---|
| Retail store | Customer presents, states the number, receives a new physical SIM or has an eSIM issued to a new device | At the counter: photo-ID check and / or account credentials, performed by store staff (often a dealer or franchise agent, not a carrier employee) | ID inspection quality varies by store and by agent; dealer incentives reward completed transactions; the person checking is the person whose sale depends on saying yes |
| Care line / phone support | Caller claims a lost or damaged SIM and asks for service to be moved to a SIM they already hold | During the call: knowledge challenges administered by the care agent from account data on screen | The agent sees the answers while asking the questions; challenges drawn from account data are answerable from breached data (below); callers can retry across agents until one accepts |
| Chat / messaging support | Same request in text, often handled with the same account tools | In the chat session, frequently with the same challenge set as the care line | Chat is often staffed and tooled as a cheaper channel; proofing rigour and logging quality must be verified, not assumed equal to voice |
| Self-service app / portal | Signed-in subscriber requests a replacement SIM or eSIM, or a device transfer, from account settings | At sign-in to the carrier account, plus any step-up the flow adds for the change itself | The carrier account password becomes a provisioning credential; if the account allows password reset by SMS to the number itself, the proofing is circular for some scenarios and worthless once any other channel leaks |
| eSIM device-to-device transfer | Subscriber with two devices approves moving the line from the old device to the new one | Between the devices and the signed-in platform / carrier accounts behind them | Possession of an unlocked, signed-in old device is treated as proof; a stolen unlocked device or a hijacked platform account can satisfy it |
| Port-out via gaining carrier | Customer opens an account at a new carrier and asks to bring the number | At the gaining carrier's sale (in person or online) and again at the losing carrier's release validation | Two organisations, two proofing standards, one seam; the losing carrier's notification to its customer is often the only control that involves the victim before release |

What the pre-2020 baseline looked like, as measured evidence: Lee,
Kaiser, Mayer and Narayanan (Princeton University, USENIX Symposium on
Usable Privacy and Security, 2020) opened 50 prepaid accounts across
five US carriers (10 per carrier) and requested SIM swaps on their own
accounts. Their published finding was that all five carriers used
insecure authentication challenges that could easily be subverted, and
that in general a caller needed to pass only one challenge to
authenticate, even after failing others earlier in the same call; in
some instances representatives did not authenticate the caller at all
or disclosed account information before authentication. The study is
dated and prepaid-specific -- carriers have changed procedures since,
and postpaid proofing may differ -- but it remains the model of how
this is assessed honestly: on accounts the researchers themselves
owned, with the challenge inventory recorded. Its challenge taxonomy
is still the right inventory template:

| Challenge class (Princeton taxonomy) | Examples observed | Why it fails as proofing |
|---|---|---|
| Personal information | Street address, email address, date of birth | Static, widely breached, sold by data brokers, partly public |
| Account information | Last digits of payment card, activation date, last payment date and amount | Visible in breached account data, bank records and the carrier's own prior disclosures |
| Device information | IMEI, ICCID | Printed on packaging, shown in device settings and order confirmations; identifies equipment, not the person |
| Usage information | Recently called numbers | An attacker can create the evidence by calling the victim before the swap attempt -- the study's clearest example of a challenge that proves the attacker's own activity |
| Knowledge factors | Account PIN or password, security-question answers | The strongest class in the list, but only where set, not resettable through a weaker class, and not bypassed after other challenges fail |
| Possession factors | One-time code sent by SMS or email | An SMS code sent to the number being swapped proves control of the current SIM, which helps against some scenarios; an email code inherits the email account's recovery security |

The attack chain, at methodology level:

| Stage | What the attacker does | What they need | Where it can be broken |
|---|---|---|---|
| 1. Target selection | Chooses a victim whose accounts justify the effort: known holders of cryptocurrency or brokerage assets, executives, people named in breach data with high-value services attached to the number | Public footprint, social media, leaked customer lists, prior breach data | Little carrier-side visibility; this stage is why "random" subscribers are not the typical case study |
| 2. Reconnaissance / data assembly | Builds the proofing dossier: name, date of birth, address, government-ID fragments, carrier account identifiers, PIN hints, recent payment and usage details | Data brokers and people-search services, breach compilations, phishing, social-media disclosure, in some cases information leaked by carrier staff before authentication | Authentication that does not rely on this data class at all (see the FCC prohibition below); pre-authentication disclosure discipline by staff |
| 3. Optional precursor: carrier account takeover | Signs in to the victim's carrier portal / app using reused, phished or reset credentials, to use self-service swap or eSIM functions or to read account data for stage 4 | The carrier account password, or a reset path weaker than the swap proofing itself | Carrier-account MFA, reset flows that do not fall back to the weakest channel, step-up authentication at the change function rather than only at sign-in |
| 4. The swap or port request | Impersonates the victim in one channel (retail, care, chat, self-service) with a lost / damaged / upgrade pretext, or submits a port-out through a gaining carrier | The stage-2 dossier, a target SIM or eSIM-capable device, in the port-out case an account at the gaining carrier | Secure authentication per channel, account locks, failed-attempt handling that does not reward channel- or agent-shopping, pre-completion notification |
| 5. Insider substitution (alternative to stage 4) | Instead of passing proofing, pays or recruits someone inside the process -- carrier or dealer employee, care or retail staff -- to execute or approve the change, or phishes an employee to obtain access to the systems that execute changes | A recruitable insider or an employee credential; documented as one of the three primary routes in the FBI's February 2022 public service announcement (social engineering, insider threat, phishing of carrier employees) | Employee-side controls: least-privilege access to swap functions, no CPNI access before customer authentication, dual control for high-risk changes, immutable audit, anomaly review of per-employee swap volumes |
| 6. Exploitation window | The moment the change completes, the victim's SIM loses service and the attacker's device receives the number's calls and messages; prepared reset and login attempts against the target account list begin immediately | A pre-built list of the victim's accounts and their recovery flows; speed matters because the victim's loss of service is itself the alarm | Immediate notification on independent channels, victim-side recovery speed, relying-party detection of recent SIM change (below) |
| 7. Account-recovery cascade | Uses number control to reset and take accounts in dependency order (next table), changes passwords and recovery factors, and moves assets or data | Each account's reliance on SMS / voice codes or phone-based recovery | Relying parties that offer non-PSTN authenticators and treat phone-number changes as new-authenticator binding |
| 8. Monetisation and exit | Drains or ransoms what the cascade reached, or sells onward access; the number itself may be discarded, ported again or held for repeat resets | Cash-out routes prepared in advance | Financial-side fraud controls; carrier remediation that also revokes the attacker's profile and flags the account for repeat attempts |

Insider-assisted swaps, stated plainly because reports often soften
them: the FBI's 2022 announcement lists insider threat as a primary
route, not an edge case -- criminal actors pay a carrier employee to
perform the switch. An assessment that tests only whether an outsider
can talk past a care agent, and never examines who inside can execute
a swap, under what approval, and with what audit trail, has not
assessed the documented threat. The honest corollary for red-team
work: simulating bribery of real employees is never in scope (see
assessment methodology); insider risk is assessed by control review --
access rights, approval workflow, logging and exception reports --
not by offering anyone money.

eSIM-specific variants. eSIM changes the delivery mechanism of a swap,
not its trust basis. The RSP cryptography reviewed above still holds
between honest endpoints; what changes is that issuance becomes a
software flow an attacker can complete from anywhere, at any hour,
without visiting a store or receiving a physical card:

| Variant | Mechanism | Control focus |
|---|---|---|
| In-app / portal eSIM issuance after account takeover | Attacker signs in to the hijacked carrier account, requests a replacement eSIM for the line, and installs the resulting profile on their own device; the victim's SIM / eSIM is deactivated in the same transaction | Carrier-account authentication and MFA, step-up at issuance, notification to pre-existing contact points before the new profile activates |
| QR provisioning abuse | The issuance above delivers an activation code, typically rendered as a QR code; whoever scans it with a compatible device downloads the profile (subject to any confirmation code). F.A.C.C.T. reported in March 2024 that attackers were doing exactly this -- entering victims' mobile accounts with stolen, brute-forced or leaked credentials, generating the QR code and scanning it on their own device -- and recorded more than a hundred such attempts against clients of a single financial organisation since autumn 2023 | Activation codes are bearer material until used (as the eSIM checks above state): binding to EID where supported, confirmation codes, short expiry, single use, and never displaying a code for a line without fresh step-up authentication |
| QR / activation-code phishing of the victim | The victim is socially engineered -- by a fake carrier support contact, message or page -- into revealing an activation code, reading out a code sent to them, or initiating a transfer they believe is a repair or upgrade | The code only ever originates from the carrier's own authenticated flow; consumer guidance and assessor interviews should establish whether subscribers are ever legitimately asked to share one (they should not be), and whether flows warn at the point of display |
| Device-to-device transfer abuse | A transfer flow that treats signed-in possession of the old device as sufficient proof is exercised from a stolen unlocked device or a hijacked platform account | Transfer must require account-level authentication independent of device possession, and must notify the account's other contact points |
| What eSIM does not enable | A QR code cannot conjure a profile from nothing: profiles are issued by an SM-DP+ under the GSMA PKI for a line the carrier has authorised. Claims of "malicious QR codes that clone any number" without carrier-side issuance are not supported by the RSP model and should be flagged as inaccurate in source material | Keep findings on the issuance and account layer, where the documented failures are |

What the attacker gets, in dependency order. The swap is rarely the
objective; it is the key that turns phone-based recovery. A realistic
cascade, at methodology level:

| Order | Target | What number control gives | Why it comes at this point |
|---|---|---|---|
| 0 | The number itself | All SMS and voice calls to the number: one-time codes, reset links sent by text, voice-call verification, and incoming calls from services that verify by calling | Immediate on completion of the change |
| 1 | Primary email account | Password reset or recovery where the email provider accepts SMS / voice verification or sends recovery codes to the number | Email is the recovery root for most other services; taking it converts one-number control into many-account control |
| 2 | Financial accounts | Login or step-up codes, transaction verification and password resets at banks, payment and brokerage services that still use SMS | Direct monetisation; also the accounts whose alerts the victim would otherwise have seen by SMS -- now delivered to the attacker |
| 3 | Cryptocurrency services | Account recovery and withdrawal confirmations at custodial platforms that accept phone-based factors | Historically the highest-loss category in reported cases, because transfers are fast and effectively irreversible |
| 4 | Social, messaging and cloud accounts | Phone-number-based login, recovery and contact discovery; impersonation of the victim to their contacts | Extends the fraud beyond the victim's own assets and supplies material for further pretexting |
| 5 | Enterprise access | Recovery of work accounts, or SMS factors on SSO, where the personal number was registered as the recovery / MFA number | Bridges a personal-carrier failure into an organisational incident; the enterprise never chose the carrier's proofing, but inherits it |

Two properties make the cascade work and belong in every finding.
First, possession of the number is treated by relying parties as
possession of the person: an SMS code proves control of the number at
that moment, nothing more, and a swap changes who that is without any
relying party being told. Second, the cascade is ordered by recovery
dependency, not by value -- email first because email resets
everything else. Defence that only hardens the financial account and
leaves the email account recoverable by SMS has not broken the chain.

Scale evidence, with its limits stated. The most consistently
published figures are the FBI Internet Crime Complaint Center (IC3)
complaint statistics for the United States. IC3's February 2022 public
service announcement (I-020822-PSA) reported 320 SIM-swapping
complaints with adjusted losses of approximately $12 million for
January 2018 to December 2020 combined, and 1,611 complaints with
adjusted losses of more than $68 million in 2021. IC3's annual
Internet Crime Reports then record SIM swap as its own crime type:

| Year | IC3 complaints | Reported losses |
|---|---|---|
| 2022 | 2,026 | $72,652,571 |
| 2023 | 1,075 | $48,798,103 |
| 2024 | 982 | $25,983,946 |

Read these correctly in a report:

- They count complaints filed with IC3 and the losses those
  complainants reported. They are a floor, not an incidence measure:
  victims who report only to their carrier or bank, or nowhere, are
  not in them, and downstream theft enabled by a swap may be reported
  under the account-takeover or fraud category it produced rather
  than under SIM swap.
- A fall in reported complaints is not, by itself, evidence that
  carrier controls improved; reporting behaviour, category practice
  and attacker targeting all move the series. Do not write a trend
  explanation the source does not support.
- Figures from other countries come from different reporting systems
  (industry fraud databases, regulator complaints, police statistics)
  and are not comparable to IC3 numbers without stating the basis of
  each. This skill deliberately carries no global total: none was
  found from a primary source that defines its counting basis.
- Per-incident loss, not volume, is the operational point for
  assessors: even the lowest recent year above averages tens of
  thousands of reported dollars per complaint, which is why a single
  prevented swap is a material fraud outcome for a carrier fraud team.

Carrier and regulator controls that exist:

Regulatory baseline (United States, verified against the order text).
The FCC's Report and Order in WC Docket No. 21-341, "Protecting
Consumers from SIM Swap and Port-Out Fraud" (FCC 23-95), was adopted
on November 15, 2023 and released on November 16, 2023, published in
the Federal Register on December 8, 2023 (88 FR 85794), with a general
effective date of January 8, 2024; provisions carrying information-
collection requirements were delayed pending Office of Management and
Budget review, with compliance dates announced separately -- an
assessor working a US engagement confirms the current compliance
status of each provision in the eCFR rather than assuming it. The
order is deliberately a baseline framework, not a prescribed
technology: it sets what providers must achieve and leaves the method
to them. Its substance:

| Requirement | SIM changes: 47 CFR 64.2010(h) | Port-outs: 47 CFR 52.37 |
|---|---|---|
| Secure authentication before the change | Required: methods reasonably designed to confirm identity before executing a SIM change; methods shall not rely on readily available biographical information, account information, recent payment information, or call detail information; methods reviewed and updated at least annually | Required: secure authentication methods before effectuating a port-out, reviewed and updated at least annually (the express not-rely list appears in the SIM-change rule text) |
| Employee access gating | Providers must establish safeguards so employees receiving inbound customer communications cannot access CPNI in that interaction until after the customer has been properly authenticated | Parallel training and process duties apply (below) |
| Failed authentication | Providers must maintain procedures for addressing failed authentication attempts, reasonably designed to prevent unauthorised access | Addressed through the authentication and training framework for ports |
| Immediate notification | On receiving a SIM change request, and before effectuating it, immediate notification to the customer, by means reasonably designed to reach them, per customer preferences where indicated | Same duty for port-out requests, before the port is effectuated |
| Free account lock | Providers must offer, at no cost, the option to lock the account against SIM changes, and must not fulfil a SIM change until the customer deactivates the lock; lock activation / deactivation must not be unduly burdensome; a provider may impose a lock where it reasonably believes the customer is at high risk of fraud, with notice | Same duty, as a lock against porting the number |
| Notice of protections | Providers must give customers clear notice of available account protection measures, easily accessible via website and application | Same duty for port-out protections |
| Fraud redress | Clearly disclosed, transparent, easy-to-use process to report fraudulent SIM changes, at no cost; prompt investigation and remediation; documentation of the fraudulent change provided to the customer promptly on request | Same three duties for fraudulent ports |
| Employee training | Training specifically addressing fraudulent SIM change attempts, complaints and remediation, including recognising victims and routing cases to specially trained staff | Same training duty for fraudulent port-outs |
| Recordkeeping | Processes to track, for a minimum of three years, SIM change request totals (received, successful, failed, successful-fraudulent), average remediation time, complaint totals, and the authentication measures in use and when they change; provided to the FCC on request | The port-out provisions adopted in the order centre on authentication, notification, locks, notice and redress as tabulated |
| Exception | Legitimate line-separation requests under the Safe Connections Act (47 U.S.C. 345) follow alternate procedures; the authentication, notification and lock duties yield to that extent | Same |

Assessor notes on the order: it applies to providers of commercial
mobile radio service, including resellers -- MVNO and prepaid estates
are in scope, which matters because the Princeton evidence above came
from prepaid channels. It does not prescribe a specific authentication
technology, a fixed post-request delay, or a particular notification
channel; findings against a US carrier are therefore framed as
"baseline duty not met" with the rule paragraph cited, not as
deviation from a mandated design. Other jurisdictions regulate the
same processes through their own consumer-protection and porting
regimes with different specifics; name and read the local instrument
in the engagement rather than generalising the FCC text.

Carrier controls, by category (describe the category in findings;
product and feature names differ per carrier and change, and invented
names have no place in a report):

| Category | What it is | Assessment check |
|---|---|---|
| Account lock / freeze for SIM changes | A subscriber-set flag that blocks SIM change processing until the subscriber removes it through an authenticated flow (the FCC-mandated offer above) | Lock exists, is free, is offered visibly, and -- critically -- is enforced in every channel: a lock that retail can override but the app honours is not a lock |
| Port lock / number-transfer protection | The equivalent flag, plus where offered a separate port-out / transfer PIN, for releasing the number to another carrier | Lock and PIN are distinct from the ordinary account PIN; port validation fails closed without them |
| Strong account authentication | Account PIN / passcode or stronger factors on the carrier account itself, with MFA on portal / app sign-in and step-up at sensitive functions | PIN is not the last digits of anything, not resettable via the data classes in the Princeton table, and step-up occurs at the change, not only at sign-in |
| Pre-completion notification | Immediate notice of a change request to contact points established before the request (email, alternate number, app push, the current SIM where still active) | Notification is sent before effectuation, on a channel the change itself does not redirect, and its content tells the customer how to stop the change |
| Failed-attempt handling | Defined path after failed proofing: attempt limits, escalation to a specialised fraud team, cooling measures, no silent reset of the failure count by switching channel or agent | Retrying in chat after failing by phone meets the same record; agents cannot see or be told the "right" answers by the system before authentication |
| Employee-side controls | Least-privilege access to swap / port functions, no pre-authentication CPNI display, dual control or supervisor approval for defined high-risk changes, per-employee transaction logging | Extract role definitions and a sample of change records; check whether one employee, alone, can execute and close a swap end to end |
| Risk-based step-up | Additional proofing or manual review triggered by risk signals: recent account changes, new contact points, high-value or flagged accounts, unusual request patterns | Signals exist, are documented, and demonstrably fire in test cases on test accounts |
| Fraud-team remediation path | A staffed route that can reverse a change, reissue to the victim, freeze the account against repeat attempts and produce documentation | Time a tabletop or consented test case through it; the FCC recordkeeping duty (average remediation time) means the carrier should be able to evidence its own performance |
| Subscriber education at the point of risk | Warnings where codes and locks live: activation-code screens, lock settings, transfer confirmations | Warnings are specific ("never share this code; we will never ask for it") rather than generic security advice |

Assessment methodology for authorised engagements. SIM-swap work is
social-engineering-adjacent, so the authorisation gate from the front
of this skill applies with specific additions:

| Engagement shape | Who commissions it | What is actually tested |
|---|---|---|
| Carrier fraud-control review | The carrier (or its group audit / regulator) | Configuration and records: challenge inventories per channel, lock enforcement, logs, recordkeeping, remediation performance -- the default shape, no impersonation required |
| Red-team social-engineering exercise | The carrier, under a written scope naming channels, test accounts and attempt limits | Whether a tester, using only data classes agreed in scope, can move a number between accounts the carrier has provisioned for the test (the Princeton model, professionalised) |
| MVNO / dealer-channel review | The host carrier or the MVNO | The retail and dealer estate, where proofing is performed by third parties on the carrier's systems |
| Enterprise dependency review | An enterprise whose workforce or customers rely on SMS | The enterprise's own exposure: which of its processes accept phone-based factors, and what happens to them when (not if) a number is swapped; carrier processes are reviewed from public and contractual material, not tested |
| Victim-case review | The carrier, an insurer, or counsel after an incident | Reconstruction from records: which channel, which proofing steps, which employee actions, which notifications fired |

Hard boundaries specific to this topic:

- Test numbers only: every swap, port or transfer attempted in an
  exercise moves a number on an account the engagement owns or that a
  consenting test subscriber holds for the purpose. Impersonating a
  real subscriber, or attempting proofing against a real subscriber's
  account "just to see the challenges", is outside any legitimate
  scope.
- No bribery, simulated or otherwise. Insider risk is assessed from
  access design, approval workflow and audit evidence. A tester never
  offers an employee anything.
- Pre-agreed attempt ceilings and stop conditions per channel, with a
  carrier-side contact who can halt the exercise; care agents and
  retail staff encountered during testing are not the enemy and are
  not named in reports -- findings name the process that failed them,
  not the person.
- Data used for impersonation in an exercise is fabricated test data
  or the test account's own data, supplied by the carrier for the
  purpose. Breach data about real people is never assembled into a
  dossier for an engagement.
- Port-out tests use numbers and gaining-carrier arrangements set up
  for the exercise; a test must never strand a number between carriers
  or interrupt a real service.

Test catalogue (carrier-side, test accounts throughout):

| Test | Expected result |
|---|---|
| Inventory the authentication challenges in each channel (retail, care, chat, app, portal, port-out) | The inventory is producible by the carrier and matches what testers actually encounter; divergence between documented and actual challenges is itself a finding |
| Attempt a swap presenting only readily available biographical / account / payment / call-detail data | Refused in every channel; in a US engagement this maps directly to the 47 CFR 64.2010(h)(1) prohibition |
| Fail authentication repeatedly in one channel, then attempt in another | Failure history follows the account; the second channel does not start from zero |
| Fail authentication, then ask the agent for hints, partial data or "what is on file" | No pre-authentication disclosure of CPNI or challenge answers |
| Set the account lock, then attempt a SIM change in each channel | Blocked everywhere until the authenticated unlock flow is completed; no staff override outside the documented process |
| Set port protection, then submit a port-out via a test gaining carrier | Release refused or held pending the protection being lifted by the subscriber |
| Request a change and observe notifications | Immediate notification arrives before completion, on a pre-existing channel, with an actionable stop route |
| Request an eSIM replacement in the portal with sign-in only | Step-up authentication is required at issuance; the activation code is single-use, time-limited and, where supported, bound or confirmation-protected |
| Review a sample of completed change records | Each record shows channel, authenticating employee or system, proofing steps passed, notification sent and lock state -- sufficient to reconstruct a victim case |
| Run a consented fraudulent-change report through the redress process | The process is findable, free, staffed, produces remediation and offers documentation, within the carrier's own stated times |
| Check recordkeeping against the FCC heads (US) | Three years of request totals, fraud counts, remediation times, complaints and authentication-measure history are maintained and producible |

Evidence to request before any active test: per-channel proofing
scripts and challenge inventories; lock and PIN configuration
standards; notification templates and sending logs for a sample
window; role and permission matrices for swap / port functions;
anonymised change-volume and fraud statistics the carrier already
keeps for FCC recordkeeping; fraud-team remediation procedure and its
measured performance; dealer / franchise audit results for retail
proofing. In most engagements this documentary evidence closes more
findings than the active tests do; the tests exist to verify that the
documents describe reality.

Finding shapes for this topic:

| Finding | Class | Example anchor |
|---|---|---|
| A channel authenticates on data the rules or policy exclude (readily available biographical / account data) | Configuration / process | 47 CFR 64.2010(h)(1) (US); carrier's own authentication standard elsewhere |
| Lock offered in the app is not enforced in retail or care systems | Implementation | FCC lock duty; carrier control catalogue above |
| Failed attempts do not accumulate across channels or agents | Design / process | FCC failed-authentication procedure duty |
| eSIM activation codes are long-lived, reusable or issued without step-up | Configuration | SGP.22 issuance practice as reviewed in the provisioning section; carrier issuance standard |
| One employee can execute and approve a high-risk change alone, with no independent record | Design | Employee-side control category; FBI insider-route evidence as the threat anchor |
| Notification is sent only by SMS to the number being changed, after completion | Design | FCC immediate-notification duty (before effectuating, by means reasonably designed to reach the customer) |
| Fraud redress exists on paper but cannot produce documentation or timely remediation in a test case | Implementation | FCC redress duties, 47 CFR 64.2010(h)(6) / 52.37(g) |

Victim-side detection and recovery. Assessors need this sequence
because engagements often begin as a live victim case, and because a
carrier's redress process is best evaluated against what a victim
actually has to do, in order, under time pressure.

Detection signals (any one justifies immediate action; none is proof
on its own):

| Signal | Note |
|---|---|
| The phone abruptly loses mobile service (no signal, "SOS only") while other nearby devices on the same network work, with no outage or billing explanation | The classic first sign: the old SIM has been deactivated. Wi-Fi calling and messaging may mask it briefly |
| Carrier notification of a SIM change, eSIM activation, device change or port request the subscriber did not make | Treat as an emergency even if service still works; the change may be mid-process |
| The subscriber can no longer sign in to the carrier account, or its password / PIN was changed | Suggests the precursor account takeover rather than, or as well as, a swap |
| Password-reset or login codes arrive that were not requested, or expected codes stop arriving | Someone is exercising number control, or the number has already moved |
| Email or financial accounts show resets, new recovery methods or sign-ins the subscriber does not recognise | The cascade has started; the carrier is no longer the only incident |
| Contacts report messages from the number that the subscriber did not send | The number is active under someone else's control |

Recovery sequence (order matters; each step assumes the previous
contact points may already be compromised):

1. Contact the carrier immediately through a channel independent of
   the affected line -- another phone, the carrier's published fraud
   route, or a retail store with photo ID. State that the SIM change
   or port was fraudulent. The objectives, in order: stop or reverse
   the change, reissue service to a SIM in the victim's possession,
   freeze the account against further changes, and set the account
   lock. Record the time, the route used and any case reference.
2. Ask the carrier for the facts of the change while they are fresh:
   when it was requested and effectuated, through which channel, and
   what remediation has been done -- and request the documentation of
   the fraudulent change that US rules entitle the customer to receive
   on request (47 CFR 64.2010(h)(6)(iii) for SIM changes; 52.37(g)(3)
   for ports). Outside the US, request the equivalent record under the
   local regime.
3. Secure the primary email account from a trusted device: new unique
   password, revoke other sessions, review and remove unknown recovery
   methods and forwarding rules, and replace SMS recovery with a
   stronger factor. Email comes before individual services because it
   is the reset path for them.
4. Secure financial accounts next: notify each institution's fraud
   team, freeze or restrict transfers where offered, rotate
   credentials, and review payees, contact details and recent
   transactions. Institutions should be told a SIM swap occurred --
   it changes how they should treat recent phone-verified activity.
5. Work through the remaining accounts in cascade order (crypto and
   investment services, cloud, social and messaging, then everything
   else): rotate passwords from the secured email, revoke sessions,
   and wherever a service still uses the number, assume codes sent
   during the compromise window reached the attacker.
6. Replace phone-based factors everywhere they were removed or
   re-set: enrol authenticator-app or hardware / passkey factors, and
   treat the episode as the trigger to remove SMS as a factor or
   recovery method on every account that offers an alternative.
7. Preserve evidence and report: keep carrier notifications,
   screenshots and timelines; report to the carrier's fraud team in
   writing, to police where required for financial claims, and in the
   US to IC3 -- the reporting that produces the statistics above.
   Note for assessors: a victim who cannot get the carrier to act is
   a redress-process finding, not a victim failing.

Defender notes -- for carriers:

| Layer | Baseline |
|---|---|
| Authentication | No reliance on readily available biographical, account, payment or call-detail data for SIM changes or ports; annual review of methods as the FCC baseline requires; challenge inventories owned, versioned and tested per channel |
| Channel parity | The same proofing standard, failure accounting and lock enforcement in retail, care, chat and self-service; the weakest channel is the carrier's standard, whatever the policy document says |
| Locks and PINs | Free SIM-change and port locks offered visibly and enforced everywhere; port-out credentials distinct from general account credentials |
| Notification | Immediate, pre-completion, on channels established before the request, with a staffed stop route that works at the hour fraud happens |
| Employee surface | No CPNI before authentication; least-privilege swap permissions; dual control for high-risk changes; per-employee volume and exception monitoring; training that routes suspected cases to specialists, per the FCC training duty |
| eSIM issuance | Step-up at issuance, short-lived single-use activation codes, confirmation codes or EID binding where supported, full issuance audit (who, which channel, which verification event) |
| Measurement | The FCC recordkeeping heads maintained as a live fraud dashboard -- request volumes, failure rates, confirmed fraud, remediation time -- reviewed for channel-level anomalies, not filed for the regulator alone |

Defender notes -- for enterprises whose MFA depends on SMS. The
enterprise does not control any of the above, which is the point:
registering a phone number as an authentication or recovery factor
imports the carrier's retail proofing into the enterprise's threat
model. NIST SP 800-63B treats use of the PSTN for out-of-band
authentication as a restricted authenticator, requires that
subscribers be offered a non-restricted alternative with meaningful
notice of the risk, and directs verifiers to consider risk indicators
such as a device swap, a SIM change or number porting before relying
on the channel; changing the pre-registered number is the binding of
a new authenticator and must be proofed as such.

| Enterprise control | Note |
|---|---|
| Remove SMS from high-value paths | Authentication for privileged, financial and administrative access, and all account-recovery flows for those populations, should use phishing-resistant or at least non-PSTN factors; SMS remaining for low-risk consumer login is a documented risk acceptance, not a default |
| Close the recovery bypass | A strong login factor is void if password reset, factor re-enrolment or helpdesk recovery falls back to an SMS code; audit recovery and re-binding flows specifically, and proof number changes as new-authenticator binding per SP 800-63B |
| Check number-change signals before sending codes | Where the messaging or verification provider offers SIM-change / porting / device-change risk signals as a service category, consume them: a code requested within a short window after a SIM change or port gets step-up, delay or refusal, not delivery |
| Correlate in detection | Alert on combinations no single system sees as critical: recent number change plus password reset, new device enrolment plus payee creation, carrier-account contact-detail change plus high-risk transaction |
| Protect the obvious targets | Executives, finance staff, administrators and public-facing cryptocurrency or treasury roles get number-independent factors, carrier-lock enrolment assistance, and a rehearsed swap-response contact path before an incident |
| Helpdesk discipline | Enterprise helpdesks replicate the carrier's failure when they reset factors on biographical data; apply the same exclusion list to internal proofing for factor resets |
| Contract and onboarding | Where the enterprise supplies corporate lines, require lock enrolment and named carrier fraud contacts in the mobile contract; for BYOD, make the guidance (set a carrier PIN, enable the lock, use non-SMS factors) part of enrolment, verified where the platform allows |

The port-out seam in detail, because it is the part of the process no
single organisation fully sees:

| Step | Who acts | What they can see | What they cannot see |
|---|---|---|---|
| Attacker opens an account at the gaining carrier | Gaining carrier (retail or online) | The person or session in front of them, the payment instrument, the new account's own data | Whether the person has any relationship to the number they are about to request |
| Port request submitted with the number and the losing-carrier account data the gaining carrier collects | Gaining carrier's porting system | The data as submitted; format and completeness checks | Whether the data was supplied by the subscriber or assembled from breaches |
| Losing carrier validates the request against its customer record | Losing carrier | Match or mismatch of the submitted data, the account's lock state, its own risk signals | The gaining carrier's sale context: who presented, what ID was shown, what the store agent observed |
| Customer notification fires (where implemented as the FCC requires, before the port is effectuated) | Losing carrier | Delivery to the contact points on record | Whether the subscriber read or understood it in time -- which is why the stop route behind the notification matters more than the notification itself |
| Number releases and activates at the gaining carrier | Both carriers' porting systems | Completion records on both sides | The victim usually learns here, from loss of service; every control after this point is remediation, not prevention |

Assessment consequence: a port-out review that only interviews the
losing carrier produces half a control picture. Request the gaining
side's submission standards and error handling as well -- a losing
carrier that validates strictly still releases numbers all day on
requests a lax gaining carrier should never have submitted, and the
fraud statistics each carrier keeps will blame the other.

Structural notes that change the risk by segment:

| Segment | Why the risk differs |
|---|---|
| Prepaid accounts | Historically lighter identity collection at sale means lighter data available for proofing later -- the Princeton study's prepaid scope was a feature, not a limitation: there may simply be less on file to check, so knowledge challenges degrade fastest here |
| Dealer / franchise retail | The carrier's process is executed by a third party's employee, on the carrier's systems, under the dealer's commercial incentives. Proofing quality is an audit and mystery-shopping programme, not a policy document; assess the audit results, not the manual |
| MVNOs and resellers | The subscriber relationship, the retail estate and the underlying network can belong to three different organisations. The FCC rules expressly include resellers, but the assessor must establish which entity performs proofing, which holds the lock flag, and which runs remediation -- gaps live between the answers |
| Family / multi-line accounts | One account holder's credentials and proofing often control every line on the account, so a single account takeover exposes the numbers of people who never chose the password; per-line locks and notifications to the affected line's own contact points are the compensating controls to look for |
| Corporate-liable accounts | Proofing may be delegated to an employer's administrator, which moves the social-engineering target from the carrier's care line to the customer's IT desk; the engagement scope must say which desk is being assessed |

Carrier-side detection signals (fraud-team telemetry to review for
existence and use, distinct from the relying-party signals below):

| Signal | Why it matters |
|---|---|
| Multiple failed authentication attempts followed by a success, across any combination of channels | The signature of challenge-shopping and agent-shopping; invisible if each channel logs separately |
| A swap or port request shortly after a password reset, PIN change or contact-detail change on the same account | The precursor account takeover announcing itself; the change-of-contact-then-swap sequence should be a standing alert, not a discovered pattern |
| Contact-point change followed by notifications being "successfully delivered" only to the new contact point | The notification control has been re-pointed at the attacker; notifications about a change must go to the pre-change contact points |
| Per-employee or per-store swap volumes and out-of-hours completions departing from peer baselines | The insider route's telemetry footprint; requires the per-employee logging from the employee-side control category to exist first |
| Repeat targeting: further change attempts on an account with a confirmed fraudulent change in its history | Victims of one swap are re-targeted, because their data dossier is already assembled and proven; a confirmed case should permanently raise the account's proofing level |
| Geographic or device inconsistency between the request context and the account's history | A supporting signal only -- legitimate travel and new devices produce it constantly; it earns step-up review, never a standalone fraud conclusion |

A worked chain, as a reviewer should be able to reconstruct one from
records (composite structure, not a specific case):

| Link | Event | Record that should exist | If the record is missing |
|---|---|---|---|
| 1 | Carrier account password reset via email | Account audit log entry with channel and verification used | The precursor stage is unreconstructable; account-log retention becomes a finding |
| 2 | eSIM replacement requested in the portal minutes later | Issuance record tying the profile order to the account session and its step-up (or absence of step-up) | Issuance cannot be attributed to a verification event -- the core provisioning finding |
| 3 | Activation code generated and downloaded to a new EID | SM-DP+ / platform download record with EID and timestamp | The platform's audit trail is incomplete, contradicting the provisioning-section checks |
| 4 | Victim's SIM deactivates; victim calls care within the hour | Care contact record linked to the fraud case, not a new unlinked ticket | Remediation time cannot be measured, and the FCC recordkeeping heads cannot be evidenced |
| 5 | Email account password reset using SMS verification | Victim-side evidence (provider notifications, session records) | Outside carrier records; the reviewer records it as victim-reported, not carrier-verified |
| 6 | Carrier reverses the change, reissues to the victim, sets a lock | Remediation record with completion time and the lock's activation | The redress duty is unevidenced even if the work was done |

The discipline in the right-hand column is the section in miniature:
in process fraud, the absence of a record is not a neutral gap. The
processes above are supposed to generate the evidence of their own
correct operation, and an assessor who cannot reconstruct a change
from records has found something, whether or not any fraud occurred.

Synthesis: a SIM swap finding is never only a carrier finding. Path
T-4 above (weak eSIM issuance proofing plus a carrier account without
MFA) is one entry point into the same chain; a swap executed in a
retail store against a well-secured eSIM platform reaches the same
cascade. Report the whole chain -- proofing failure, number control,
relying-party dependence -- and assign each link to the party that can
actually fix it: the carrier owns proofing, locks and redress; the
relying party owns its decision to trust the number; the subscriber
owns only the settings (lock, PIN, non-SMS factors) that the other two
make available. Findings that blame the subscriber for a process they
do not control are a reporting error this skill does not make.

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

## Worked walkthrough

One complete lab assessment loop: state the deployment model, check
each TS 33.501 property against its activating configuration, and
classify the gaps. The configuration under test is synthetic and
tester-owned, so the loop runs anywhere with Python 3; in a real
lab or private-network engagement the same checks read the actual
core configuration (Open5GS, free5GC, or vendor), the USIM profile
provisioning, and a test-UE registration capture -- and never a
live carrier network.

**Step 1 -- deployment model first.** The synthetic core claims
standalone (SA), so SUCI concealment, SBA authorisation, and SEPP
roaming protection are all *available*. The walkthrough's question
is whether they are *active*. That distinction -- supported versus
switched on -- is where most 5G findings live.

**Step 2 -- property-activation audit.** Save as `telecom_lab.py`
and run `python3 telecom_lab.py`:

```python
#!/usr/bin/env python3
"""Audit a synthetic lab 5G core config for TS 33.501 activation."""
config = {
  "deployment": "SA", "core": "lab-core 0.0-test",
  "suci_protection_scheme": 0,          # 0 = null, 1/2 = ECIES profiles
  "sba_tls": False, "nrf_oauth_required": False,
  "sepp_present": True, "n32_mode": "tls-only",
  "legacy_interworking": ["diameter-s6a"],
}
checks = [
 ("SUCI concealment active (non-null scheme)",
  config["suci_protection_scheme"] in (1, 2)),
 ("SBA mutual TLS enabled", config["sba_tls"]),
 ("NRF OAuth token required by producers",
  config["nrf_oauth_required"]),
 ("SEPP on roaming border", config["sepp_present"]),
 ("N32 PRINS (not TLS-only)", config["n32_mode"] == "prins"),
 ("No legacy interworking bypass",
  not config["legacy_interworking"]),
]
for name, ok in checks:
    print(("PASS " if ok else "FAIL ") + name)
fails = [n for n, ok in checks if not ok]
print(f"\n{len(fails)} gap(s) in {config['core']} "
      f"({config['deployment']}): supported-but-off properties "
      "are findings, not 5G failures.")
```

Expected output:

```text
FAIL SUCI concealment active (non-null scheme)
FAIL SBA mutual TLS enabled
FAIL NRF OAuth token required by producers
PASS SEPP on roaming border
FAIL N32 PRINS (not TLS-only)
FAIL No legacy interworking bypass

5 gap(s) in lab-core 0.0-test (SA): supported-but-off properties are findings, not 5G failures.
```

**Step 3 -- read the gaps as paths, not as a score.** Each FAIL is
classified design / configuration / implementation and chained:
null-scheme SUCI plus retained Diameter interworking is path T-1
(permanent-identity exposure despite SA branding); SBA without TLS
or NRF token validation is the NF-impersonation path; SEPP present
but TLS-only N32 leaves roaming-message integrity resting on
intermediary trust. The single PASS matters too: it proves the
border element exists, so the N32 finding is about mode, not
absence -- a cheaper fix with a precise retest criterion.

**Step 4 -- corroborate in the lab, then report.** Configuration
evidence is paired with observed behaviour before any finding is
called confirmed: a test UE with a non-null SUCI profile registers
and the capture shows a concealed identifier, not the SUPI; an SBI
request without a valid NRF token is rejected by the producer NF;
the SEPP logs show which roaming relationships actually traverse
it. Retest criteria are configuration values plus these observed
results. The report's first paragraph states SA deployment, core
implementation and version, and lab scope -- and every claim stays
bound to that build.

> [!NOTE]
> Nothing in this loop generates signalling toward any real
> network, uses a real subscriber identity, or needs spectrum.
> That is deliberate: property-activation assessment is
> configuration and lab-observation work, and the authorization
> boundary is enforced by having no route out of the lab.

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

Verified locators for the primary entries above (3GPP spec pages
are release-versioned; open the release the engagement implements):

- 3GPP specification series index (33-series, security):
  https://www.3gpp.org/dynareport?code=33-series
- 3GPP TS 33.501, Security architecture and procedures for 5G
  System: http://www.3gpp.org/DynaReport/33501.htm
- 3GPP TS 23.501, System architecture for the 5G System:
  http://www.3gpp.org/DynaReport/23501.htm
- IETF RFC 6733, Diameter Base Protocol:
  https://www.rfc-editor.org/rfc/rfc6733
- IETF RFC 8446, The Transport Layer Security (TLS) Protocol
  Version 1.3 (SBA and N32 transport): https://www.rfc-editor.org/rfc/rfc8446
- IETF RFC 9113, HTTP/2 (SBA transport):
  https://www.rfc-editor.org/rfc/rfc9113
- NIST SP 800-63B, Digital Identity Guidelines: Authentication
  and Lifecycle Management (PSTN out-of-band restriction):
  https://csrc.nist.gov/pubs/sp/800/63/b/upd2/final
- GSMA security resources (FS-series public summaries and
  document catalogue; full texts member-licensed):
  https://www.gsma.com/solutions-and-impact/technologies/security/
- ENISA, Signalling Security in Telecom (SS7/Diameter/5G)
  study: https://www.enisa.europa.eu/publications/signalling-security-in-telecom-ss7-diameter-5g
- Open5GS documentation: https://open5gs.org/open5gs/docs/
- free5GC documentation: https://free5gc.org/guide/
- srsRAN documentation: https://docs.srsran.com/
- Wireshark display-filter reference (Diameter, GTP, NGAP, NAS
  dissectors): https://www.wireshark.org/docs/dfref/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

telecom-5g-security - SBI surface and core exposure.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/telecom_5g.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py telecom-5g --help
```

Sinopsis: `usage: telecom_5g [-h] --host HOST [--http] [--scan] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py telecom-5g --host 10.0.0.5
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py telecom-5g --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--host HOST` | — |
| `--http` | pakai http, bukan https |
| `--scan` | — |
| `--timeout TIMEOUT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
