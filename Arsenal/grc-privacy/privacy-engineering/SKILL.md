---
name: privacy-engineering
description: Engineer privacy into systems with data-flow mapping, Hoepman and Cavoukian design strategies, LINDDUN threat modelling, DPIAs, consent review and retention controls for real products.
---
# Privacy Engineering
Build and review systems so personal data is minimised, purposeful, visible to the people it describes, and deletable on schedule — by design, not by policy alone.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd> — grc-risk-assessment is Foundations, privacy-engineering is Operator.

| Item | Detail |
| --- | --- |
| Purpose | Translate data protection principles into architecture, code, configuration and process controls |
| Primary outputs | Data inventory and flow map, privacy threat model, DPIA, notice and consent review, retention schedule |
| Legal anchors (EU/EEA exemplar) | GDPR Regulation (EU) 2016/679; ePrivacy Directive 2002/58/EC Article 5(3) for storage/access on user devices |
| Design anchors | Cavoukian Privacy by Design 7 Foundational Principles; Hoepman 8 Privacy Design Strategies; ISO/IEC 31700-1:2023; ISO/IEC 29100 privacy framework |
| Threat modelling anchor | LINDDUN (KU Leuven DistriNet) — PRO for systematic analysis, GO for lightweight elicitation |
| Programme anchor | NIST Privacy Framework 1.0 (2020): Identify-P, Govern-P, Control-P, Communicate-P, Protect-P |
| Assessment anchors | GDPR Article 35 DPIA; EDPB WP248 rev.01 criteria (endorsed WP29 guidelines); ICO DPIA guidance; CNIL PIA methodology; ISO/IEC 29134:2023 |
| Audience | Product engineers, architects, DPOs, privacy counsel, security engineers, data teams |
| Non-goal | Legal advice. This skill structures engineering work; counsel or the DPO decides legal interpretation |

Vocabulary used exactly as sources use it:

| Term | Working definition | Source anchor |
| --- | --- | --- |
| Personal data | Information relating to an identified or identifiable natural person | GDPR Article 4(1) |
| Special category data | Data revealing racial/ethnic origin, political opinions, religion, trade union membership, genetics, biometrics for identification, health, sex life or orientation | GDPR Article 9(1) |
| Controller | Determines purposes and means of processing | GDPR Article 4(7) |
| Processor | Processes personal data on behalf of the controller | GDPR Article 4(8) |
| Processing | Any operation on personal data, from collection to erasure | GDPR Article 4(2) |
| Pseudonymisation | Processing so data can no longer be attributed without additional information kept separately | GDPR Article 4(5) |
| Anonymisation | Rendering data so the person is no longer identifiable; truly anonymous data falls outside GDPR | GDPR Recital 26 test (means reasonably likely to be used) |
| Data flow map | Diagram and register of where personal data originates, moves, rests and ends | NIST Privacy Framework ID.IM-P practice |
| Tracking surface | Any mechanism that observes, stores or transmits identifiers or behaviour: cookies, SDKs, pixels, fingerprinting, IDs | Practitioner term for the inventory unit; mechanisms themselves are standard |
| DPIA | Assessment of impact of envisaged processing on protection of personal data, before high-risk processing | GDPR Article 35 |
| DPO | Data Protection Officer where designated under GDPR Articles 37–39 | GDPR Articles 37–39 |

Security vs privacy — related, not identical:

| Dimension | Security question | Privacy question |
| --- | --- | --- |
| Harm centre | Organisation, systems, assets | Individual: rights, freedoms, autonomy, exposure |
| Core properties | Confidentiality, integrity, availability | Purpose limitation, minimisation, transparency, intervenability, unlinkability |
| Success example | Database encrypted and access-controlled | Database never collected the field at all |
| Failure example | Breach exposes records | Lawfully secured system profiles people without valid basis or notice |
| Threat model | STRIDE-style adversary analysis | LINDDUN privacy threats, including the organisation itself as a source of harm |

## When to use
Use this skill when any row applies:

| Trigger | First artefact to produce | Decision it supports |
| --- | --- | --- |
| New product, feature or data collection | Data-flow map and inventory entries | Build / redesign / do not build |
| New vendor, SDK, analytics or advertising tool | Tracking-surface inventory row and processor review | Approve, configure restrictively, or reject |
| New purpose for existing data | Purpose-compatibility review; DPIA screening | Lawful reuse, new basis needed, or prohibited reuse |
| Large-scale monitoring, profiling or automated decisions | DPIA (likely mandatory, GDPR Article 35(3)(a)) | Proceed conditions and safeguards |
| Special category, children, or vulnerable-group data | DPIA screening plus heightened safeguards review | Proceed / redesign decision |
| New market or jurisdiction launch | Obligation delta review with counsel | Launch readiness |
| Retention backlog or storage growth | Retention schedule and deletion audit | Deletion programme scope |
| Notice, consent banner or preference centre change | Notice and consent review (Techniques) | Ship / fix copy and mechanics |
| Data subject rights complaints or regulator inquiry | Evidence pack from inventory, logs and DPIA records | Response accuracy and remediation |
| AI training or inference on personal data | Data-flow map for training and inference paths; DPIA screening | Training lawfulness, opt-out and retention design |
| Merger or data migration | Combined inventory and purpose review | Migration and deletion plan |

Do not use this skill to:

| Misuse | Correct route |
| --- | --- |
| Certify legal compliance alone | Counsel / DPO determination supported by this skill's evidence |
| Draft binding legal documents from scratch | Counsel drafts; engineering supplies facts |
| Review only the privacy notice text | Notice review without flow mapping misses undisclosed processing |
| Test security controls in depth | Security assessment; privacy review consumes its results |

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Target, scope, and permission recorded before any active step; assessment work only for organizations the owner belongs to or is engaged by; personal data handled per the privacy principles the skill itself teaches.

Record before inspecting any system, log, tag manager, SDK list or data store:

| Gate item | Record exactly | Pause if |
| --- | --- | --- |
| Organisation and role | Controller / processor position for this processing | Role is assumed, not confirmed |
| Engagement authority | Sponsor name, role, date, reference | No recorded authority |
| Systems in scope | Apps, sites, services, pipelines, warehouses, vendors | Scope is "all data" with no boundary |
| Data access allowed | Inventories, configs, schemas, aggregated reports — in that preference order | Review would require raw personal data with no necessity |
| Data access forbidden | Production record content, message content, credentials — unless separately authorised and necessary | Requested step needs content access to prove a structural point |
| DPO / counsel involvement | Named contacts, consultation points in the plan | DPIA planned without DPO advice route (GDPR Article 35(2)) |
| Handling rules | Where notes live, redaction rule, retention and deletion date for working papers | Working papers would become an uncontrolled copy of personal data |
| Publication audience | Who sees findings, including vendor names and screenshots | Audience exceeds engagement terms |

Handling rules that apply throughout (practising the skill's own principles):

| Principle (GDPR Article 5) | Applied to the review itself |
| --- | --- |
| Minimisation (Art. 5(1)(c)) | Collect schemas, counts and samples with identifiers masked; never export full datasets for a design review |
| Purpose limitation (Art. 5(1)(b)) | Evidence gathered for this review is not reused for performance, marketing or unrelated investigations |
| Storage limitation (Art. 5(1)(e)) | Working papers deleted or archived per engagement record at closure |
| Integrity and confidentiality (Art. 5(1)(f)) | Notes and screenshots in access-controlled storage; secrets redacted on sight |
| Transparency | Participants told what is reviewed, why, and where findings go |

Stop conditions:

| Condition | Action |
| --- | --- |
| Undisclosed large-scale tracking or sale-like sharing discovered | Record factually, notify sponsor and DPO promptly; do not quietly normalise it in the inventory |
| Evidence of active breach involving personal data | Pause, hand to incident process; GDPR Articles 33–34 clocks are legal matters for controller and counsel |
| Request to design deceptive consent or notice patterns | Decline that design; propose compliant alternative (see dark-pattern table) |
| Request to access a named individual's data without necessity and authority | Decline; structural evidence suffices for engineering review |

## Workflow

```mermaid
flowchart TD
    A["1 · Mandate, scope and roles"] --> B["2 · Build the data inventory"] --> C["3 · Map data flows"] --> D["4 · Inventory tracking surfaces"] --> E["5 · Privacy threat modelling (LINDDUN)"] --> F["6 · Apply privacy-by-design review"] --> G["7 · DPIA screening and, where triggered, DPIA execution"] --> H["8 · Notice and consent review"] --> I["9 · Minimisation and retention engineering"] --> J["10 · Report, remediate and re-verify"]
```
Numbered phases. Do not start threat modelling or DPIA writing before the flow map exists.

### Phase 1 — Mandate, scope and roles
1. Complete the authorisation gate and file the record.
2. Confirm controller / processor roles per processing activity with sponsor and DPO.
3. List systems, products and vendors in scope; list explicit exclusions.
4. Agree review depth per system: full flow map, surface inventory only, or document review.
5. Exit artefact: scope and roles note signed by sponsor.

### Phase 2 — Build the data inventory
1. For each processing activity, record the GDPR Article 30 fields (see Techniques) plus engineering fields.
2. Source entries from four directions and reconcile: system owners, code and config, vendor contracts, observed behaviour.
3. Classify data elements: identifiers, contact, behavioural, transactional, special category, children's data, location, inferred data.
4. Record lawful basis per purpose (GDPR Article 6; Article 9 condition where special category applies) — as asserted by controller, flagged where unverified.
5. Record retention rule per activity as currently configured, not as policy claims.
6. Exit artefact: inventory v1 with gaps and unverified entries explicitly marked.

### Phase 3 — Map data flows
1. Draw data-flow diagrams (DFDs) per product area: actors, processes, data stores, flows, trust boundaries.
2. Include non-obvious flows: backups, logs, analytics exports, support tooling, error reporting, data warehouse syncs, model training.
3. Annotate each flow with data categories, purpose, destination party and jurisdiction where known.
4. Annotate each store with retention mechanism: TTL, job, manual, or none found.
5. Validate the map by tracing three real (structural, redacted) journeys: sign-up, a rights request, and a deletion.
6. Exit artefact: versioned DFD set reconciled to inventory; every inventory row appears on a map and vice versa.

### Phase 4 — Inventory tracking surfaces
1. Enumerate cookies, local storage, pixels, tags, SDKs, fingerprinting signals, and server-side event forwarding.
2. For each surface record owner, purpose, identifiers set or read, lifetime, and consent gating state.
3. Compare observed surfaces against the consent tool's declared list; log every mismatch.
4. Review mobile SDK data collection from vendor documentation and app privacy disclosures; flag SDKs with no data-safety information.
5. Exit artefact: tracking-surface register with mismatch list.

### Phase 5 — Privacy threat modelling (LINDDUN)
1. Select depth: LINDDUN PRO for high-risk or complex systems; LINDDUN GO card exercise for early design or workshops.
2. Walk the DFD element by element against the seven LINDDUN categories (see Techniques).
3. Record threats as misuse scenarios centred on the data subject, including the organisation's own over-collection as a threat source.
4. Prioritise by severity to individuals and likelihood, using DPIA risk language where a DPIA will consume the output.
5. Map each prioritised threat to Hoepman strategies, then to concrete controls or redesigns.
6. Exit artefact: threat model table linked to DFD elements and mitigation tickets.

### Phase 6 — Apply privacy-by-design review
1. Review the design against Cavoukian's 7 principles as governance checks.
2. Review the design against Hoepman's 8 strategies as engineering checks; prefer data-oriented strategies first.
3. For each gap, specify the smallest design change that closes it; record rejected alternatives and why.
4. Check privacy defaults: most privacy-protective setting is the out-of-box state (GDPR Article 25(2)).
5. Exit artefact: design review findings with strategy references per finding.

### Phase 7 — DPIA screening and, where triggered, DPIA execution
1. Screen every in-scope activity against GDPR Article 35(3) triggers and the EDPB nine criteria.
2. Record screening outcome for activities not requiring a DPIA, with reasoning — screening records are accountability evidence.
3. For triggered activities, run the DPIA per Techniques: describe, assess necessity and proportionality, assess risk to rights and freedoms, define measures.
4. Seek DPO advice (Article 35(2)); seek views of data subjects or representatives where appropriate (Article 35(9)).
5. If residual high risk cannot be mitigated, stop: prior consultation with the supervisory authority under Article 36 is the controller's legal step before processing.
6. Exit artefact: screening log plus DPIA documents with sign-off and review dates.

### Phase 8 — Notice and consent review
1. Compare each notice layer against the flow map: every purpose, recipient category and retention claim must match reality.
2. Test consent mechanics against GDPR Article 4(11) and Article 7 conditions (see Techniques).
3. Test device storage/access against ePrivacy Article 5(3): prior consent for non-exempt cookies and similar technologies.
4. Verify withdrawal is as easy as giving consent and actually propagates to tags, SDKs and downstream processors.
5. Exit artefact: notice/consent findings with observed-behaviour evidence.

### Phase 9 — Minimisation and retention engineering
1. Challenge every data element: purpose, necessity, less-intrusive alternative.
2. Convert retention policy into configured mechanisms: TTLs, scheduled jobs, legal-hold exceptions.
3. Verify deletion end to end: primary stores, replicas, warehouses, backups (with documented backup-expiry position), vendor copies.
4. Verify rights fulfilment paths (access, rectification, erasure, portability, objection) work against the real architecture.
5. Exit artefact: retention schedule as-configured, deletion test results, rights-path test results.

### Phase 10 — Report, remediate and re-verify
1. Issue report in Evidence -> Finding -> Path form (see Evidence & reporting).
2. Agree owners and dates per finding; high-risk findings gate launch where sponsor so decides.
3. Re-test fixed items against observed behaviour, not against tickets marked done.
4. Schedule re-review triggers: new purpose, new vendor, new data category, incident, or 12-month maximum.
5. Exit artefact: final report, updated inventory and maps, re-verification record.

## Techniques
### Data inventory — Article 30 core plus engineering fields
GDPR Article 30(1) requires controllers to record: name/contact of controller (and DPO), purposes, categories of data subjects and personal data, categories of recipients, international transfers and safeguards, envisaged erasure time limits, and a general description of technical and organisational measures (Article 32(1) measures). Processors record per Article 30(2).

| Field group | Fields to capture | Source of truth |
| --- | --- | --- |
| Accountability | Activity name, owner, controller/processor role, DPO contact | Sponsor + DPO |
| Purpose | Purpose in plain language, linked product feature | Product documentation |
| Lawfulness | Article 6 basis per purpose; Article 9 condition if applicable; legitimate-interests assessment reference where relied on | Counsel / DPO record |
| Data | Data elements grouped by category; special category and children's data flagged | Schema, forms, SDK docs |
| Subjects | Categories and approximate scale of data subjects | Product metrics (aggregated) |
| Flow | Sources, internal stores, processors, sub-processors, countries | DFD + contracts |
| Retention | Rule, mechanism, last deletion run evidence | Config + job logs |
| Rights | How access, erasure, portability, objection are fulfilled for this activity | Support / product tooling |
| Security | Article 32 measures summary: encryption, access control, logging | Security documentation |
| Assessment | DPIA screening outcome, DPIA link, LINDDUN threats linked | This review |

Inventory discovery methods — use at least three and reconcile:

| Method | Finds | Misses |
| --- | --- | --- |
| Owner interviews and questionnaires | Intent, history, manual processes | Shadow tooling, forgotten SDKs |
| Code and configuration review | Actual collection points, feature flags, tag manager contents | Manual and vendor-side processing |
| Network and client observation (authorised, test accounts) | Real outbound destinations, cookies set, SDK calls | Server-to-server sharing |
| Contract and invoice review | Vendors actually paid, sub-processors | Free tools adopted without procurement |
| Rights-request tracing | What can actually be found, exported and deleted | Processing nobody is asked about |

### Data-flow mapping conventions
| DFD element | Privacy annotation required |
| --- | --- |
| External actor | Who: user, visitor, employee, third party; authenticated or not |
| Process | Purpose ID linking to inventory row |
| Data store | Data categories, retention mechanism, location, encryption state |
| Data flow | Data categories carried, protocol/destination party, consent gate if tracking |
| Trust boundary | Jurisdiction change, controller-to-processor change, or internet crossing — label which |

Completeness checks:

| Check | Failure it catches |
| --- | --- |
| Every form field lands in a named store with a retention rule | Orphan collection |
| Every store has an owner and a deletion path | Zombie data |
| Every outbound flow names a recipient category matching the notice | Undisclosed sharing |
| Logs, backups and analytics modelled, not just primary database | Hidden copies that defeat erasure |
| Support and admin access modelled | Back-door access paths invisible to rights fulfilment |

### Tracking surfaces — taxonomy and review points
| Surface | Examples of mechanism | Review points |
| --- | --- | --- |
| First-party cookies | Session, preference, analytics cookies set by the site's own domain | Necessity, lifetime, exempt vs consent-required classification |
| Third-party cookies | Advertising and cross-site measurement cookies | Prior consent (ePrivacy Art. 5(3)), third-party identity, blocking before consent |
| Local / device storage | localStorage, IndexedDB, mobile app storage, ETags used as identifiers | Same ePrivacy rule as cookies for non-exempt storage; persistence after cookie clearing |
| Pixels and tags | Marketing pixels, tag-manager-loaded scripts | Load timing vs consent state; data sent (event payloads often include identifiers and page content) |
| Server-side tagging / event forwarding | Server-to-server conversion and analytics APIs | Invisible to client inspection; requires config and contract review; consent signals must be forwarded and honoured |
| Mobile and CTV SDKs | Analytics, attribution, crash, advertising SDKs embedded in apps | Vendor data collection beyond host app's purpose; SDK version changes; app-store privacy disclosures accuracy |
| Fingerprinting | Canvas, WebGL, font enumeration, audio context, battery and sensor signals, passive header / network signals (W3C fingerprinting guidance) | No storage means no banner visibility — assess necessity, disclose, and treat as tracking; W3C distinguishes active, passive and cookie-like fingerprinting |
| Advertising / device IDs | Mobile advertising IDs, logged-in identifiers, hashed email matching | Reset handling, opt-out honouring, hash is pseudonymous — not anonymous |
| Session replay and heatmaps | Tools recording interactions, keystrokes or screens | Masking of inputs and content; special category leakage via free text |
| Error and performance telemetry | Crash reporters, APM tools capturing URLs, payloads, user context | Payload scrubbing; URLs and bodies frequently carry personal data |

Consent-gating test sequence:

| Step | Test | Pass condition |
| --- | --- | --- |
| 1 | Load product fresh (new profile / device state), interact with nothing | No non-exempt storage or third-party tracking calls before consent |
| 2 | Reject all in the consent interface | Same state as step 1 persists across pages and return visit |
| 3 | Accept selectively by purpose | Only selected purposes activate; others remain off |
| 4 | Withdraw after acceptance | Tags stop firing, stored identifiers deleted or blocked, downstream suppression recorded |
| 5 | Check server-side forwarding in each state | Events forwarded only for consented purposes, with consent state attached |

### Cavoukian — Privacy by Design, 7 Foundational Principles
Ann Cavoukian, Information and Privacy Commissioner of Ontario; principles published 2009, recognised by the International Assembly of Privacy Commissioners and Data Protection Authorities (2010), and reflected in law in GDPR Article 25. Use as governance checks, not as engineering specifications — Hoepman supplies the engineering layer.

| # | Principle | Engineering review question |
| --- | --- | --- |
| 1 | Proactive not reactive; preventative not remedial | Was privacy assessed before build (threat model, DPIA screening), not after launch or complaint? |
| 2 | Privacy as the default setting | With no user action, is the maximum-privacy configuration already in force? (GDPR Art. 25(2) by default) |
| 3 | Privacy embedded into design | Is privacy in architecture and code, or only in policy text and a banner? |
| 4 | Full functionality — positive-sum, not zero-sum | Were false privacy-vs-functionality trade-offs challenged with redesign before accepting loss of either? |
| 5 | End-to-end security — full lifecycle protection | Are collection, use, retention, disclosure and destruction all protected, not just storage? |
| 6 | Visibility and transparency | Can the organisation show, and the individual see, how processing works? |
| 7 | Respect for user privacy — keep it user-centric | Do controls, notices and defaults serve the individual's interests in practice? |

### Hoepman — 8 Privacy Design Strategies
Jaap-Henk Hoepman, Privacy Design Strategies (paper 2012/2014; The Little Blue Book). Four data-oriented strategies (minimise, separate, abstract, hide) and four process-oriented strategies (inform, control, enforce, demonstrate). Naming note resolved: the original paper's fourth data strategy is AGGREGATE; the later Little Blue Book renames it ABSTRACT with the same intent (limit detail: summarise, group, perturb). This skill uses ABSTRACT (AGGREGATE) once, then ABSTRACT, to avoid implying two strategies.

| Strategy | Group | Tactics (Hoepman) | Concrete engineering examples |
| --- | --- | --- | --- |
| MINIMISE | Data | Select, exclude, strip, destroy | Drop unneeded fields; collect coarse location not precise; delete raw events after aggregation |
| SEPARATE | Data | Isolate, distribute | Per-purpose stores and keys; separate identity from behaviour; local processing instead of central collection |
| ABSTRACT | Data | Summarise, group, perturb | Age bands not birth dates; k-anonymity-style generalisation; noise addition / differential privacy where statistically appropriate |
| HIDE | Data | Restrict, obfuscate, dissociate, mix | Encryption in transit and at rest; pseudonymisation (Art. 4(5)); unlinkable tokens; access restriction |
| INFORM | Process | Supply, explain, notify | Layered notices, just-in-time explanations, breach notification support (Arts. 33–34 process) |
| CONTROL | Process | Consent, choose, update, retract (tactic names vary by edition) | Preference centre, consent receipts, self-service export and deletion |
| ENFORCE | Process | Create, maintain, uphold | Purpose checks in access control, policy-as-code gates, vendor contract enforcement |
| DEMONSTRATE | Process | Record, audit, report | Article 30 records, DPIA files, audit logs, conformance tests in delivery pipeline |

Strategy selection order (synthesis, see Sources): exhaust MINIMISE, SEPARATE and ABSTRACT before relying on HIDE — data that does not exist or cannot be linked needs no protection — then wrap remaining processing in INFORM, CONTROL, ENFORCE and DEMONSTRATE.

Common strategy errors:

| Error | Correction |
| --- | --- |
| Calling encryption a complete privacy solution | HIDE only; purpose, minimisation and retention failures remain |
| Hashing an identifier and calling it anonymous | Hashing is pseudonymisation; re-identification via the source list is trivial — treat as personal data |
| Aggregating small groups and calling them anonymous | Small-cell aggregates re-identify; apply thresholds and Recital 26 reasonable-means test |
| Informing without controlling | A notice with no real choice fails CONTROL and, where consent is the basis, Article 7 |

### LINDDUN privacy threat modelling
LINDDUN, developed at KU Leuven (DistriNet research group). Seven threat categories; the acronym was reordered across versions — current canonical categories:

| Letter | Category | Threat question per DFD element |
| --- | --- | --- |
| L | Linkability | Can data items or actions be linked to each other or to a person who should remain unlinkable? |
| I | Identifiability | Can a person be identified from data meant to be anonymous or pseudonymous, alone or combined? |
| N | Non-repudiation | Can a person be unable to plausibly deny an action or receipt where denial matters (e.g. sensitive service use)? |
| D | Detectability | Can an observer detect that an item or action exists (e.g. membership, communication) even without reading content? |
| D | Disclosure of information | Is personal data disclosed to unauthorised parties through access, inference or leakage? |
| U | Unawareness and unintervenability | Is the person unaware of processing, or unable to intervene (access, correct, object, delete)? (Earlier versions: Unawareness alone) |
| N | Non-compliance | Does processing depart from law, policy or stated promises (purpose creep, retention breach, basis failure)? |

LINDDUN variants:

| Variant | Form | Use | Limit |
| --- | --- | --- | --- |
| LINDDUN PRO | Threat trees, DFD walk, structured documentation | Full analysis of complex or high-risk systems | Effort; needs a maintained DFD |
| LINDDUN GO | Card deck (about 33 cards in published sets) with scenario prompts | Workshops, early design, team elicitation | Elicitation aid, not assurance evidence by itself |

Method steps (PRO, condensed):

| Step | Action |
| --- | --- |
| 1 | Build / validate the DFD (Phase 3 output) |
| 2 | Map threat categories to each DFD element type (actor, process, store, flow) |
| 3 | Elicit threats using threat trees / GO cards; document misuse scenarios |
| 4 | Prioritise by risk to individuals; discard implausible threats with reasoning recorded |
| 5 | Select mitigations via Hoepman strategies; convert to controls or redesigns |
| 6 | Record residual threats and feed them into the DPIA risk section where applicable |

LINDDUN vs STRIDE discipline: STRIDE models adversary attacks on system properties; LINDDUN models privacy harm including harm caused by the system's intended operation and by the operator itself. Run both where both harm types exist; neither substitutes for the other.

Worked threat phrasing (illustrative):

| DFD element | Category | Scenario form |
| --- | --- | --- |
| Analytics event store | Linkability | Behavioural events share a persistent ID with the account table, linking anonymous browsing to identity beyond the stated purpose |
| Support ticket store | Identifiability | Free-text tickets contain names and health details searchable by all support staff |
| Consent log | Non-repudiation | Proof-of-consent records expose that a person used a sensitive service, retained indefinitely |
| API flow to vendor | Disclosure | Event payload includes email and page URL with query parameters containing personal data |
| Preference centre | Unawareness / unintervenability | No path exists to object to profiling; notice omits the profiling purpose |
| Warehouse copy | Non-compliance | Copy retained 3 years past the schedule in the Article 30 record and notice |

### DPIA methodology
Legal core — GDPR Article 35:

| Provision | Content |
| --- | --- |
| Art. 35(1) | DPIA required before processing likely to result in high risk to rights and freedoms, in particular using new technologies, considering nature, scope, context and purposes |
| Art. 35(2) | Controller seeks advice of the DPO when carrying out a DPIA |
| Art. 35(3)(a) | Systematic and extensive evaluation of personal aspects based on automated processing, including profiling, producing legal or similarly significant effects |
| Art. 35(3)(b) | Large-scale processing of special category data (Art. 9(1)) or criminal-conviction data (Art. 10) |
| Art. 35(3)(c) | Systematic monitoring of a publicly accessible area on a large scale |
| Art. 35(4)–(5) | Supervisory authorities publish lists of processing requiring / not requiring a DPIA |
| Art. 35(7)(a) | Systematic description of envisaged processing and purposes, including legitimate interests where applicable |
| Art. 35(7)(b) | Assessment of necessity and proportionality regarding the purposes |
| Art. 35(7)(c) | Assessment of risks to rights and freedoms of data subjects |
| Art. 35(7)(d) | Measures envisaged to address risks: safeguards, security measures, mechanisms to ensure protection and demonstrate compliance |
| Art. 35(9) | Where appropriate, seek views of data subjects or their representatives |
| Art. 35(11) | Review DPIA when the risk represented by processing changes |
| Art. 36 | Prior consultation with supervisory authority where DPIA shows high risk that cannot be sufficiently mitigated |

EDPB WP248 rev.01 nine criteria for high-risk processing (rule of thumb: two or more criteria usually mean a DPIA is required; one can suffice in some cases):

| # | Criterion |
| --- | --- |
| 1 | Evaluation or scoring (including profiling and predicting) |
| 2 | Automated decision-making with legal or similar significant effect |
| 3 | Systematic monitoring |
| 4 | Sensitive data or data of a highly personal nature |
| 5 | Data processed on a large scale |
| 6 | Matching or combining datasets |
| 7 | Data concerning vulnerable data subjects |
| 8 | Innovative use or applying new technological or organisational solutions |
| 9 | Processing that prevents data subjects from exercising a right or using a service or contract |

Regulator methods compared — use the controller's jurisdiction method as primary:

| Method | Structure in brief | Distinctive emphasis |
| --- | --- | --- |
| ICO (UK) guidance | Seven steps: identify need, describe processing, consider consultation, assess necessity/proportionality, identify and assess risks, identify mitigations, sign off and record | Pragmatic template; consultation and sign-off discipline |
| CNIL (France) PIA method | Study context; study fundamental principles (proportionality, rights, controls); study risks (feared events, threat sources, severity and likelihood); validate | Separates principles compliance from security-driven privacy risk; severity centred on individuals |
| ISO/IEC 29134:2023 | Process and report structure for privacy impact assessment generally | Jurisdiction-neutral; maps to GDPR DPIA needs without being GDPR law |
| EDPB WP248 rev.01 | Criteria and content expectations | Screening logic used across EEA |

DPIA risk assessment — CNIL-style severity x likelihood, centred on the individual:

| Dimension | Levels anchored on harm to individuals |
| --- | --- |
| Severity | Negligible / Limited / Significant / Maximum — judged by impact on individuals (e.g. inconvenience, financial loss, discrimination, physical harm), reversibility and number affected |
| Likelihood | Negligible / Limited / Significant / Maximum — judged by threat sources, vulnerabilities and existing measures |
| Feared events | Illegitimate access, unwanted modification, disappearance of data — extended with privacy-specific harms from LINDDUN where relevant |

Necessity and proportionality checklist (Article 35(7)(b)):

| Question | Evidence expected |
| --- | --- |
| Is each data item necessary for the purpose? | Field-by-field justification in inventory |
| Could the purpose be met with less data or less often? | Alternatives considered and rejection reasons |
| Is the lawful basis correctly identified and documented? | Basis per purpose; LIA where legitimate interests used |
| Are rights operational (access, erasure, objection, portability)? | Tested fulfilment paths (Phase 9) |
| Are transfers identified with safeguards? | Recipient and country list; Chapter V mechanism where applicable |
| Is retention defined and enforced? | Schedule plus mechanism evidence |

DPIA failure modes:

| Failure | Consequence |
| --- | --- |
| Written after launch as paperwork | Violates "prior to processing" (Art. 35(1)); findings cannot change design cheaply |
| Describes intended processing, not actual | Map-to-reality gaps invalidate necessity and risk sections |
| Risks scored to the organisation only | Article 35(7)(c) requires risks to rights and freedoms of data subjects |
| No DPO advice recorded | Article 35(2) gap; accountability weakness |
| High residual risk with no Article 36 step | Processing proceeds in breach of prior-consultation duty |

### Consent and notice review
GDPR transparency duties: Articles 12 (concise, transparent, intelligible, easily accessible, clear plain language), 13 (information at collection from the subject), 14 (information where data not obtained from the subject).

Notice content checklist (Articles 13–14, as applicable):

| Item | Present and accurate? |
| --- | --- |
| Controller identity and contact; DPO contact | Must match Article 30 record |
| Purposes and lawful basis per purpose | Per purpose, not one blanket basis |
| Legitimate interests pursued, where that basis is used | Specific, not boilerplate |
| Recipients or categories of recipients | Must match flow map and tracking register |
| International transfers and safeguards | Country / mechanism named |
| Retention periods or criteria | Must match as-configured schedule |
| Rights: access, rectification, erasure, restriction, portability, objection | All listed with fulfilment route |
| Withdrawal of consent, where consent is the basis | Route as easy as giving consent |
| Right to complain to a supervisory authority | Named |
| Automated decision-making / profiling information (Art. 13(2)(f), 14(2)(g), 15(1)(h)) | Meaningful information about logic, significance and envisaged consequences where applicable |
| Source of data (Art. 14) | Where data not collected from the subject |

Valid consent — GDPR Article 4(11) definition and Article 7 conditions:

| Condition | Test |
| --- | --- |
| Freely given | No detriment for refusing; no bundling with contract terms beyond necessity (Art. 7(4) conditionality); no consent walls for non-essential processing per regulator guidance |
| Specific | Separate consent per distinct purpose; granular toggles, not all-or-nothing |
| Informed | Notice layer available before the consent action |
| Unambiguous, clear affirmative action | No pre-ticked boxes (Planet49, CJEU C-673/17: pre-ticked checkbox is not valid consent; active behaviour required for cookie consent) |
| Demonstrable (Art. 7(1)) | Record who, when, to what version of notice, by what action |
| Withdrawable (Art. 7(3)) | Withdrawal as easy as giving; effect propagates (Phase 8 test) |
| Age-appropriate (Art. 8) | Child consent age 16 by default, member states may lower to not below 13; reasonable verification efforts |

Dark patterns to flag and redesign (EDPB Guidelines 03/2022 on dark patterns in social media interfaces; generalisable):

| Pattern family (EDPB wording) | Example form |
| --- | --- |
| Overloading | Burying choices under excessive requests and layers |
| Skipping | Designing flow so users forget or skip privacy choices |
| Stirring | Emotional steering or shaming language around choices |
| Hindering | Making refusal or withdrawal harder than acceptance |
| Fickle | Inconsistent interfaces that confuse the privacy choice |
| Left in the dark | Hiding information or controls, ambiguous language |

Note the legal layering: consent for storage/access on the device comes from ePrivacy Article 5(3) (exemptions: communication transmission, and strictly necessary for a service explicitly requested); GDPR then governs the subsequent processing and supplies the consent standard regulators apply. Cookie walls, legitimate-interests claims for advertising cookies, and "accept or pay" models are contested and jurisdiction-sensitive — record the design, escalate the legal call to counsel / DPO; do not settle it in an engineering review.

### Data minimisation and retention engineering
Minimisation decision table per data element:

| Question | If no / weak | Action |
| --- | --- | --- |
| Is the element required for the stated purpose today? | Speculative future use | Do not collect, or collect only on the triggering event |
| Can a coarser value serve? | Exact value stored by default | ABSTRACT: band, truncate, round, aggregate |
| Can it be processed locally or transiently? | Sent to server by habit | SEPARATE / MINIMISE: on-device processing, in-memory only |
| Can identity be separated from behaviour? | Single table holds both | SEPARATE with per-purpose pseudonyms |
| Can collection frequency drop? | Per-second where per-day suffices | Reduce sampling; document utility evidence |
| Can raw data die after derivation? | Raw kept indefinitely | Derive, then destroy raw on a short TTL |

Retention schedule — required columns:

| Column | Content |
| --- | --- |
| Activity / data store | Inventory link |
| Retention rule | Period or trigger event (e.g. account closure + defined period), with legal or business justification |
| Mechanism | TTL, scheduled job, workflow task — named and configured, not aspirational |
| Legal hold | How holds suspend deletion, who authorises, how released |
| Backup position | Backup rotation period after which deleted data ages out; restore-time re-deletion procedure |
| Vendor copies | Processor deletion duty and confirmation route (Art. 28 contract terms) |
| Evidence | Last run logs, deletion sampling results |

Deletion verification tests:

| Test | Method |
| --- | --- |
| Known-record test | Create test subject (authorised test account), run lifecycle, verify erasure across stores |
| Rights-request trace | Follow a real (consented test) erasure request through every mapped store |
| Warehouse check | Query warehouse / lake copies for the test identifier after deletion window |
| Backup statement check | Confirm rotation claim against backup configuration, not policy text |
| Vendor confirmation | Obtain and file processor deletion confirmations for the test record where contract allows |

Anonymisation vs pseudonymisation engineering:

| Technique | Status | Caution |
| --- | --- | --- |
| Pseudonymisation (Art. 4(5)) | Still personal data; a safeguard, not an exit from GDPR | Key separation and access control determine strength |
| Generalisation / suppression (k-anonymity family) | Can support anonymisation in context | k-anonymity alone is vulnerable to homogeneity and background-knowledge attacks; assess with Recital 26 test |
| Differential privacy | Formal guarantee for statistical releases when correctly implemented | Parameter choices and implementation errors decide real protection; expert review needed |
| Aggregation with small-cell suppression | Common release control | Threshold choice must reflect re-identification risk of the dataset |
| Synthetic data | Derived data; may still leak membership or attributes | Test for memorisation / leakage before treating as anonymous |

### NIST Privacy Framework as programme scaffolding
| Function | Use in an engineering programme |
| --- | --- |
| Identify-P (ID.IM-P inventory and mapping; ID.RA-P risk assessment) | Phases 2–3 and DPIA screening discipline |
| Govern-P | Roles, policies, legal-requirement tracking, risk strategy |
| Control-P (CT.DM-P data processing management) | Minimisation, retention, rights and consent operations |
| Communicate-P | Notices, transparency reporting, individual dialogue |
| Protect-P | Security safeguards for personal data, aligned with — not duplicating — the security programme |

The Privacy Framework is voluntary guidance, not a regulation and not a certification; cite it as structure, never as legal authority.

## Tooling
> [!TIP]
> Realistic Muse-assisted tooling; adapt to the organisation's approved stack. No tool output replaces observed-behaviour testing.

| Task | Tooling | Notes |
| --- | --- | --- |
| Inventory and retention schedule | Spreadsheet or GRC / privacy platform already in use | One row per activity; version with each review cycle |
| DFD drafting | Diagram editor (draw.io / diagrams.net class) | Keep source files with the report for re-validation |
| Cookie and storage inventory | Browser developer tools (application / storage panels, network log) on test profiles | Fresh profile per consent state; export HAR only with test accounts |
| Tag and SDK audit | Tag-manager configuration export; mobile app dependency list and vendor SDK documentation | Compare declared vs observed (Phase 4) |
| Consent testing | Manual test scripts per consent state plus consent-platform configuration review | Automate only with test accounts and authorisation |
| Schema and pipeline review | Terminal / shell over schema exports, infrastructure-as-code and pipeline configs (read-only) | Search for personal-data field names, export jobs, retention settings |
| Deletion verification | Database / warehouse query access on test records only (authorised) | Never query real subjects' records to "check" deletion |
| Document drafting | Document editor with version history | DPIA, notices review, screening log |
| Issue tracking | Existing tracker | One ticket per finding with strategy reference |
| Secure notes | Organisation-approved encrypted storage | Screenshots redacted; test-account data only |

Terminal / shell uses (read-only, structural):

| Use | Pattern |
| --- | --- |
| Find collection points | Search codebase for form fields, analytics calls, SDK initialisations by vendor name |
| Find retention config | Search infrastructure and job configs for TTL, lifecycle and purge settings |
| Reconcile vendor lists | Diff contract vendor list against tag-manager and dependency exports |
| Check notice consistency | Extract stated retention and recipient lists from notice text for comparison to inventory |

## Evidence & reporting
Evidence -> Finding -> Path structure for every finding.

| Stage | Content |
| --- | --- |
| Evidence | What was observed: flow map version, config export, consent-state test result, schema, contract clause, dated and sourced |
| Finding | Gap against a named anchor: GDPR article, Hoepman strategy, LINDDUN category, or the organisation's own stated notice / schedule |
| Path | Redesign or control, strategy reference, owner, date, and re-verification test that will prove the fix |

Finding template:

| Field | Content |
| --- | --- |
| Finding ID | Stable ID linked to inventory / DFD element |
| Title | Processing fact in plain language |
| Anchor | Article / strategy / category / internal commitment breached or at risk |
| Evidence | Artefacts and observed-behaviour tests, with dates and consent states |
| Risk to individuals | Harm description in DPIA language (severity reasoning, who is affected, scale) |
| Recommendation | Smallest design change that closes the gap; alternatives considered |
| Owner response | Agreed action and date, or documented risk acceptance by authorised role |
| Re-verification | Test to repeat (e.g. consent-gating sequence step) and result |

Report pack structure:

| Artefact | Contents |
| --- | --- |
| Executive summary | Highest risks to individuals, launch gates, decisions needed |
| Inventory and DFD set | Versioned, gaps marked |
| Tracking-surface register | With mismatch list and consent-gating results |
| Threat model | LINDDUN table with mitigations and residuals |
| DPIA screening log and DPIAs | With DPO advice record and sign-offs |
| Notice and consent review | Checklist results with evidence |
| Retention schedule (as configured) | With deletion test results |
| Findings register | Evidence -> Finding -> Path blocks |

Reporting honesty rules:

| Rule | Detail |
| --- | --- |
| Observed beats asserted | Where config and behaviour disagree with policy, report behaviour |
| Unverified stays labelled | Lawful bases and vendor claims not independently checked are marked unverified |
| Scale is stated | Number of subjects and data volume per finding, aggregated — never implied |
| Residual risk named | Mitigated-but-present privacy risk appears in the summary, not only in detail |

## Defence notes
Controls that defend individuals and the organisation, mapped to strategies:

| Risk | Defensive controls | Strategy |
| --- | --- | --- |
| Excess collection creep | Field-level design review gate; collection inventory in code review | MINIMISE, ENFORCE |
| Linkage across purposes | Per-purpose stores, keys and pseudonyms; join auditing | SEPARATE |
| Re-identification of "anonymous" sets | Recital 26 assessment, generalisation thresholds, differential privacy for releases | ABSTRACT |
| Unauthorised access to personal data | Least privilege, purpose-based access, encryption, logging with review | HIDE |
| Tracking without valid consent | Server- and client-side consent gating, pre-consent blocking tests in release pipeline | ENFORCE, DEMONSTRATE |
| Vendor over-collection | SDK allowlist, contract data terms, version-change review, egress monitoring | ENFORCE |
| Retention drift | Configured TTLs and jobs, deletion evidence sampling, warehouse parity checks | MINIMISE (destroy), DEMONSTRATE |
| Rights-request failure | Subject-data index from inventory, rehearsed fulfilment runbook | CONTROL, DEMONSTRATE |
| Notice drift | Notice generated or checked from inventory at each release | INFORM, DEMONSTRATE |
| Sensitive-data leakage via telemetry | Payload scrubbing rules, URL parameter hygiene, replay-tool masking | MINIMISE, HIDE |

## Common mistakes
| Mistake | Why it matters | Fix |
| --- | --- | --- |
| Starting with the notice instead of the flow map | Notice faithfully describes processing that should not exist | Map first (Phases 2–3), write notice from the map |
| Treating consent as the default basis for everything | Most processing fits another Article 6 basis better; consent is withdrawable and fragile | Choose basis per purpose with counsel; use consent where it is genuinely the basis |
| Banner that loads trackers before choice | ePrivacy Art. 5(3) prior-consent failure; consent records meaningless | Pre-consent blocking plus Phase 8 gating tests |
| Reject path harder than accept path | Hindering dark pattern; consent not freely given | Symmetric choice design; EDPB pattern review |
| Calling hashed or encrypted data anonymous | Both are reversible / linkable; data remains personal | Pseudonymisation language; Recital 26 test for anonymity claims |
| DPIA as a launch-eve form | Article 35 requires prior assessment that can change design | Screen at design stage; DPIA before build completes |
| DPIA risks scored to the company | Article 35(7)(c) centres data subjects | Severity anchored on harm to individuals (CNIL method) |
| Retention policy with no mechanism | Policy text deletes nothing | TTLs, jobs and deletion evidence per store |
| Forgetting logs, backups and warehouses in erasure | Copies defeat rights and retention | Model all stores in DFD; test deletion end to end |
| SDK adopted on a developer's word | Vendor may collect beyond the app's purposes | Tracking register, vendor review, disclosure check before merge |
| Server-side tagging assumed out of scope | Invisible forwarding bypasses client consent state | Include server flows in map and gating tests |
| LINDDUN run as a STRIDE rename | Misses operator-caused and unawareness harms | Use LINDDUN categories and subject-centred scenarios |
| Hoepman cited, HIDE used for everything | Encryption theatre over collection problems | Strategy order: minimise, separate, abstract first |
| One global notice for all jurisdictions | Duties differ; statements become false somewhere | Jurisdiction delta review with counsel |

## Deep dive: de-identification, rights engineering, deletion proof

> [!IMPORTANT]
> Removing names is not anonymisation. Quasi-identifiers — postcode,
> birth date, gender, rare diagnosis, precise timestamps — re-identify
> people in combination, and the combination is exactly what analytics
> datasets preserve.

### Choosing a de-identification technique

| Technique | Guarantee | Fails when |
|---|---|---|
| Direct-identifier removal | None by itself | Quasi-identifiers remain linkable |
| Generalisation / suppression (k-anonymity family) | Each record shares quasi-identifier values with k-1 others | Homogeneity and background-knowledge attacks; does not compose across releases |
| Pseudonymisation with separated key | Reversible only with the key; still personal data under GDPR | Key and data travel together; stable pseudonyms enable profiling |
| Tokenisation / format-preserving encryption | Referential integrity without raw values | Token vault becomes the high-value target |
| Synthetic data | No real records released | Model memorises outliers; utility for rare cases collapses |
| Differential privacy | Formal bound on privacy loss per release, composes via a budget | Budget spent without accounting; epsilon chosen for utility alone |
| Secure enclave / query interface | Data never leaves; only answers do | Query auditing absent; differencing attacks across queries |

Engineering rules that follow from the table:

1. Classify every field as direct identifier, quasi-identifier,
   sensitive attribute, or non-identifying before choosing a technique.
2. State the attacker model: what auxiliary data is assumed available?
3. For differential privacy, keep a privacy-loss budget ledger per
   dataset: epsilon per release, cumulative spend, who approved it.
4. Treat pseudonymised data as personal data in retention, access,
   and breach handling; the key separation is a safeguard, not an exit.
5. Re-test re-identification risk when new auxiliary datasets appear;
   yesterday's safe release is not permanently safe.

### Data-subject rights as engineering surfaces

Rights fail in the plumbing, not the policy. Map each right to the
system behaviour that must exist before a request arrives:

| Right (GDPR) | Engineering surface | Failure to test |
|---|---|---|
| Access (Art. 15) | Export across primary store, warehouse, logs, backups policy, processors | Export omits event/analytics store |
| Rectification (Art. 16) | Update propagation to replicas, caches, search indexes | Corrected value reappears from a stale replica |
| Erasure (Art. 17) | Deletion pipeline incl. soft-delete purge, backups expiry, processor instruction | Soft-deleted row still queryable by support tooling |
| Restriction (Art. 18) | Processing freeze flag honoured by jobs and exports | Nightly batch ignores the flag |
| Portability (Art. 20) | Machine-readable export of provided data | PDF-only export of structured data |
| Objection (Art. 21) | Suppression list checked at send/processing time | Objection recorded in CRM, mailer never reads it |
| Consent withdrawal (Art. 7(3)) | Withdrawal as easy as giving; downstream stop | Withdrawal stops email but not profiling |

Test with a synthetic data subject created for the purpose: seed it
through every surface (account, events, support tickets, warehouse),
exercise each right, and verify from the stores themselves — not from
the admin UI's success toast.

### Proving deletion

"Deleted" needs a definition per store before it can be verified:

| Store class | Deletion definition | Verification |
|---|---|---|
| Primary database | Row removed or crypto-shredded (key destroyed) | Query by subject ID returns nothing; tombstone retained without payload |
| Replicas / caches | Eviction propagated within stated window | Read from replica and cache after window |
| Search index | Document removed, segments merged per policy | Search by unique synthetic marker returns zero |
| Warehouse / lake | Partition rewrite or row-level delete applied | Query across partitions incl. historical snapshots per policy |
| Backups | Expiry on schedule; restore procedure re-applies deletions | Restore drill with deletion list replayed |
| Logs | Retention expiry; no subject payload in new logs | Log search for synthetic marker after window |
| Processors | Instruction sent, confirmation received, spot-checked | Processor attestation plus contractual audit right |

Crypto-shredding (per-subject encryption keys destroyed on erasure)
is legitimate only if key destruction is itself logged, keys are not
backed up alongside the ciphertext, and no plaintext copies exist in
indexes or exports.

### Consent state machine

Model consent as states with transitions, not as a boolean:

| State | Meaning | Allowed processing |
|---|---|---|
| Unknown | No choice recorded | Only strictly-necessary / exempt processing |
| Granted (per purpose) | Affirmative act, timestamped, versioned notice | That purpose only |
| Refused | Negative choice recorded | No consent-based processing; do not re-nag outside policy |
| Withdrawn | Grant revoked, timestamped | Stop that purpose; retain proof of prior lawful period |
| Expired | Retention/refresh period elapsed | Re-ask or stop, per policy |

Record notice version and the exact UI path for each transition; a
consent record that cannot show what the person saw cannot prove the
consent was informed. Pre-ticked boxes and consent-by-scrolling fail
the affirmative-act test (Planet49 line of authority).

### Vendor and sub-processor engineering checks

- Data-processing agreement names purposes, categories, retention, and
  deletion duties; the engineering config must match the paper.
- Sub-processor list changes trigger a review ticket, not an email
  nobody reads.
- Region pinning is verified from actual resource configuration, not
  the vendor's marketing page.
- Exit plan: export format tested, deletion confirmation process
  known, keys and tokens revoked on termination.
- Telemetry SDKs are processors too: inventory what the SDK sends by
  default, before any consent, from network capture on a test device.

### Privacy metrics that mean something

| Metric | Why it is honest |
|---|---|
| Median days to fulfil access/erasure requests | Measures the plumbing, not the policy |
| % of stores with automated deletion verification | Counts proof, not promises |
| Records past retention date, by store | Direct minimisation debt |
| Consent withdrawal propagation time to all processors | Tests the state machine end to end |
| DPIA actions overdue | Governance debt with owners and dates |
| Re-identification test date per released dataset | Freshness of the anonymity claim |

> A privacy programme that reports training completion but not
> deletion proof is measuring attendance, not privacy.

### Privacy review of AI/ML features

- Training data purpose vs original collection purpose: compatibility
  assessment recorded before training, not after launch.
- Memorisation testing: can the model regurgitate synthetic canary
  records planted in training data?
- Inference-time data: prompts and uploads are processing; retention
  and sub-processor terms for the model provider are checked in config.
- Automated decision-making (Art. 22): meaningful human review path
  exists and is staffed, not a rubber-stamp queue.
- Embeddings of personal data are personal data; deletion and access
  duties apply to vector stores too.

### Worked mini-DPIA: product analytics event stream

Scope: a web product adds an analytics SDK sending page views,
clicks, device attributes, and a persistent user ID to a processor.

| DPIA element | Worked entry |
|---|---|
| Purpose | Product usage measurement; no advertising use |
| Lawful basis | Consent for non-essential storage/access; legitimate interests assessed separately for security logs |
| Data categories | Pseudonymous ID, URLs (may contain IDs), referrer, device/browser attributes, IP (truncated at ingestion) |
| Necessity test | Aggregate page counts achievable without persistent ID: ID justified only for funnel analysis, so scope it to that purpose |
| Risks to individuals | Profiling across sessions, URL leakage of tokens/IDs, processor sub-processor drift |
| Mitigations | Consent gate before SDK load, URL scrubbing rules, IP truncation, 13-month retention with automated purge, processor DPA + region pinning verified in config |
| Residual risk | Medium-low if mitigations verified by network capture on a test device; high if SDK fires pre-consent |
| Verification | Pre-consent capture shows zero processor calls; post-withdrawal capture shows calls stop; retention job logs prove purge |

### Retention schedule as code-adjacent artefact

Every category in the inventory gets one row; "keep indefinitely"
requires a named legal basis, not a default:

| Category | Trigger | Retention | Deletion mechanism | Proof |
|---|---|---|---|---|
| Account profile | Account closure | 30 days | Hard delete job | Job log + subject query |
| Security logs | Event time | 12 months | Partition expiry | Partition listing |
| Analytics events | Event time | 13 months | Processor purge + warehouse partition drop | Processor confirmation |
| Support tickets | Ticket closure | 3 years | Anonymise body, keep metadata | Sample re-check |
| Backups | Backup creation | 35 days | Rotation; restore replays deletion list | Restore drill record |

## Worked walkthrough

Authorized lab example: a synthetic product with a synthetic data
subject, exercised through consent, access, and erasure. Use only
test accounts and test data you created for this purpose.

1. **Seed the subject.** Create `privacy-test-001` in the lab build;
   generate activity across account, analytics, support, and
   warehouse surfaces. Record every store the subject touches —
   this list is the deletion checklist later.
2. **Consent gate test.** Load the lab app with a fresh profile and
   capture network traffic before any choice: zero calls to the
   analytics processor is the pass condition. Grant consent for the
   analytics purpose only; confirm calls start and carry the
   pseudonymous ID, not the email address.
3. **Access request.** Export the subject's data through the product
   path and diff the export against the seeded store list. Missing
   surfaces (commonly the event store) are findings, not footnotes.
4. **Withdrawal.** Withdraw analytics consent; capture again. Calls
   must stop, and the consent record must show grant and withdrawal
   timestamps with notice versions.
5. **Erasure.** Delete the account, then verify per store class
   using the deletion-proof table: primary query returns nothing,
   search marker returns zero, warehouse partition no longer holds
   the subject, processor confirmation received.

```sql
-- Verification queries against the LAB database only.
SELECT count(*) FROM accounts        WHERE subject_id = 'privacy-test-001';
SELECT count(*) FROM analytics_events WHERE subject_id = 'privacy-test-001';
SELECT count(*) FROM support_tickets  WHERE subject_id = 'privacy-test-001';
-- Pass: all zero after erasure + propagation window.
-- Tombstone check: a deletion record exists WITHOUT subject payload.
SELECT deleted_at, method FROM deletion_log
 WHERE subject_hash = sha256('privacy-test-001');
```

6. **Report.** State per-surface results, propagation times
   measured (not promised), and any surface where deletion could
   not be verified — unverifiable is a finding, not a pass.

## Self-check
Complete before delivering any privacy engineering pack:

- [ ] Authorisation gate recorded; review used structural evidence and test accounts, not real subjects' data.
- [ ] Inventory reconciles with DFDs in both directions; gaps and unverified entries are marked.
- [ ] Tracking register compared against observed behaviour in each consent state, including server-side forwarding.
- [ ] LINDDUN threats are subject-centred, linked to DFD elements, and mapped to Hoepman strategies.
- [ ] Cavoukian principles used as governance checks; Hoepman strategies used as engineering checks; naming variant (ABSTRACT / AGGREGATE) handled consistently.
- [ ] DPIA screening recorded for all activities; triggered DPIAs contain all Article 35(7) elements and DPO advice.
- [ ] Residual high risk, if any, escalated to the Article 36 prior-consultation decision — not silently accepted.
- [ ] Notice checklist verified against the flow map, not against the previous notice.
- [ ] Consent tested for Article 4(11) / Article 7 conditions and ePrivacy Article 5(3) prior consent, including withdrawal propagation.
- [ ] Retention rules exist as configured mechanisms with deletion test evidence, including warehouse and vendor copies.
- [ ] No anonymity claim stands without a Recital 26 reasonable-means assessment.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
Credibility ranking: (1) regulation and regulator texts, (2) framework originators (Cavoukian, Hoepman, KU Leuven LINDDUN team, NIST), (3) standards bodies, (4) practitioner literature.

Regulation and regulator sources:

| Source | Used for |
| --- | --- |
| GDPR Regulation (EU) 2016/679: Arts. 4, 5, 6, 7, 8, 9, 12–15, 25, 28, 30, 32, 33–34, 35, 36, 37–39; Recital 26 | Principles, bases, consent, transparency, by-design/default, records, DPIA, prior consultation |
| ePrivacy Directive 2002/58/EC, Article 5(3) | Prior consent for non-exempt storage / access on terminal equipment |
| CJEU C-673/17 (Planet49, 2019) | Pre-ticked boxes invalid; active consent for cookies |
| EDPB, WP248 rev.01 DPIA Guidelines (WP29 guidelines endorsed by EDPB) | Nine high-risk criteria, two-criteria rule of thumb |
| EDPB Guidelines 05/2020 on consent | Consent conditions in practice |
| EDPB Guidelines 03/2022 on dark patterns in social media platform interfaces | Six pattern families used in consent review |
| ICO (UK) DPIA guidance and template | Seven-step DPIA process, consultation and sign-off |
| CNIL PIA guides (method, tools, knowledge bases) | Feared events, severity / likelihood centred on individuals |
| W3C, Mitigating Browser Fingerprinting in Web Specifications (Group Note) and Fingerprinting Guidance for Web Specification Authors | Active / passive / cookie-like fingerprinting taxonomy |

Framework originators and standards:

| Source | Used for |
| --- | --- |
| Ann Cavoukian, Privacy by Design — The 7 Foundational Principles (2009; IPC Ontario) | Seven principles table |
| Jaap-Henk Hoepman, Privacy Design Strategies (2012/2014) and Privacy Design Strategies: The Little Blue Book | Eight strategies, tactics, data vs process grouping; ABSTRACT / AGGREGATE naming history |
| LINDDUN framework, KU Leuven DistriNet (linddun.org): LINDDUN PRO threat trees and LINDDUN GO cards | Seven categories, PRO / GO variants, DFD method |
| NIST Privacy Framework 1.0 (2020) | Identify-P, Govern-P, Control-P, Communicate-P, Protect-P structure |
| ISO/IEC 29100 (privacy framework), ISO/IEC 29134:2023 (privacy impact assessment), ISO/IEC 31700-1:2023 (privacy by design for consumer goods and services) | Vocabulary, PIA structure, by-design requirements context |
| IAPP CIPT body of knowledge materials | Practitioner framing of Privacy by Design in engineering programmes |

Practitioner and secondary sources:

| Source class | Use and limit |
| --- | --- |
| Privacy engineering books (Bhajaria; Dennedy et al., The Privacy Engineer's Manifesto; Cronk, Strategic Privacy by Design; Oliver, Privacy Engineering) | Programme and data-flow practice; legal claims re-checked to GDPR text |
| Regulator enforcement summaries and consent-banner studies | Real failure examples for gating tests; individual decisions checked to issuing authority |
| Public repositories used as learning indexes (Awesome Privacy Engineering and similar curated lists; open DPIA templates; LINDDUN GO card decks) | Discovery index for primary sources only; no text copied, no dependency created |

Contradictions resolved in this skill:

| Contradiction | Resolution adopted |
| --- | --- |
| Hoepman AGGREGATE (original paper) vs ABSTRACT (Little Blue Book) | Same strategy; both names shown once, ABSTRACT used thereafter |
| LINDDUN category naming across versions (Unawareness vs Unawareness and unintervenability; acronym ordering) | Current canonical categories used; variant noted in the table |
| Cavoukian principles criticised as too abstract to engineer from | Retained as governance layer only; Hoepman supplies testable engineering layer — the two are complements, not rivals |
| DPIA risk centred on individuals (CNIL / GDPR) vs organisational risk registers | DPIA keeps individual-centred severity; organisational register consumes DPIA output as one input, scores are not merged |
| "Consent for everything" practice vs GDPR basis structure | Basis chosen per purpose; consent reserved for where it is the genuine basis, with ePrivacy consent for device storage handled as a separate layer |

Outdated guidance flagged:

| Item | Status |
| --- | --- |
| Pre-GDPR "implied consent" cookie practice in the EEA | Not valid for non-exempt cookies under current regulator interpretation of ePrivacy + GDPR consent standard |
| NIST Privacy Framework draft function names without -P suffix | Final 1.0 uses Identify-P etc. to distinguish from CSF; use suffixed forms |
| Third-party-cookie deprecation timelines from browser vendors | Repeatedly revised; this skill makes no timeline claim and treats fingerprinting and first-party methods as the durable review surface |
| LINDDUN pre-2023 category lists | Superseded in naming by current linddun.org materials; verify category wording against current source when publishing a threat model |

Synthesis added (cross-source, no new primitives): the mitigation pipeline LINDDUN (find) -> Hoepman strategy order MINIMISE / SEPARATE / ABSTRACT before HIDE (choose) -> DPIA Article 35(7)(d) measures (record) -> consent-gating and deletion tests (prove), scaffolded by NIST Privacy Framework functions for programme ownership. Each element is used exactly as its originator defines it; only the sequencing is this skill's synthesis.

Additional verified references for the deep-dive material:

- EDPB, *Guidelines 4/2019 on Article 25: Data Protection by Design
  and by Default* (version 2.0, adopted 20 October 2020) —
  effectiveness and accountability expectations for Art. 25 measures.
  https://edpb.europa.eu/sites/default/files/files/file1/edpb_guidelines_201904_dataprotection_by_design_and_by_default_v2.0_en.pdf
- NIST SP 800-188, *De-Identifying Government Datasets: Techniques
  and Governance* (2023) — quasi-identifiers, k-anonymity limits,
  differential privacy and disclosure review.
  https://www.nist.gov/publications/de-identifying-government-datasets-techniques-and-governance
- Regulation (EU) 2016/679 (GDPR), Articles 5, 7, 15-21, 25, 28, 35 —
  principles, consent withdrawal, data-subject rights, by-design
  duties, processors and DPIAs.
  https://eur-lex.europa.eu/eli/reg/2016/679/oj


Primary entry points (verified):

- [NIST, Privacy Framework](https://www.nist.gov/privacy-framework/privacy-framework) — framework hub for the 1.0 functions cited above.
- [LINDDUN, Why Use LINDDUN (KU Leuven)](https://linddun.org/linddun/whyuselinddun/) — originator entry point for GO/PRO/MAESTRO variants.
- [Directive 2002/58/EC (ePrivacy), EUR-Lex](https://eur-lex.europa.eu/eli/dir/2002/58/oj) — Article 5(3) terminal-equipment consent text.
- [EDPB, Guidelines 05/2020 on consent under Regulation 2016/679](https://www.edpb.europa.eu/our-work-tools/our-documents/guidelines/guidelines-052020-consent-under-regulation-2016679_en) — consent conditions in practice.
- [W3C, Fingerprinting Guidance for Web Specification Authors](https://www.w3.org/TR/fingerprinting-guidance/) — fingerprinting taxonomy and mitigations.
- [W3C, Mitigating Browser Fingerprinting in Web Specifications](https://www.w3.org/TR/mitigating-fingerprinting-guidance/) — active/passive fingerprinting countermeasures.
- [ICO, Data protection impact assessments](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/data-protection-impact-assessments-dpias/) — regulator DPIA process and template entry point.
- [CNIL, Privacy Impact Assessment (PIA)](https://www.cnil.fr/en/privacy-impact-assessment-pia) — CNIL PIA method, tools and knowledge bases.
- [ENISA, Privacy and Data Protection by Design](https://www.enisa.europa.eu/publications/privacy-and-data-protection-by-design) — from policy to engineering; Hoepman strategies applied.
- [ISO, ISO/IEC 29100 Privacy framework](https://www.iso.org/standard/45123.html) — privacy framework vocabulary entry point.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
