---
name: grc-risk-assessment
description: Build defensible risk registers and assessments using ISO 27005, NIST SP 800-30, FAIR and control mapping across ISO 27001, NIST CSF and SOC 2 for any scoped engagement.
---
# GRC & Risk Assessment
Turn scattered threats, controls and business context into a risk register and treatment plan that owners can sign and auditors can test.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd> — grc-risk-assessment is Foundations, privacy-engineering is Operator.

| Item | Detail |
| --- | --- |
| Purpose | Identify, analyse, evaluate and treat information risk in a repeatable way |
| Primary outputs | Scoped risk register, treatment plan, Statement of Applicability input, residual-risk statement |
| Core standards | ISO/IEC 27001:2022, ISO/IEC 27005:2022, ISO 31000:2018, NIST SP 800-30 Rev. 1, NIST SP 800-39, NIST CSF 2.0 |
| Quantitative layer | Open FAIR (The Open Group O-RA and O-RT standards), FAIR-CAM for controls analytics |
| Assurance layer | AICPA SOC 2 Trust Services Criteria (2017 criteria, points of focus revised 2022) |
| Supporting catalogues | NIST SP 800-53 Rev. 5, ISO/IEC 27002:2022, CIS Controls v8 |
| Audience | Risk owners, system owners, CISOs, internal audit, external auditors, boards |
| Cadence | At planned intervals and on significant change (ISO/IEC 27001:2022 Clause 6.1.2 and Clause 8.2) |

Key distinctions that prevent category errors:

| Term | Working definition | Source anchor |
| --- | --- | --- |
| Asset | Anything of value to the organisation, including information, systems, services, people, reputation | ISO/IEC 27005:2022; NIST SP 800-30 Rev. 1 |
| Threat source | Actor or condition with potential to cause harm: adversarial, accidental, structural, environmental | NIST SP 800-30 Rev. 1 Appendix D taxonomy |
| Threat event | Specific occurrence a threat source could initiate against an asset | NIST SP 800-30 Rev. 1 |
| Vulnerability | Weakness or predisposing condition that a threat event could exploit | NIST SP 800-30 Rev. 1 |
| Likelihood | Chance a threat event occurs and succeeds, given capability, intent, targeting and control strength | NIST SP 800-30 Rev. 1 |
| Impact | Magnitude of harm to operations, assets, individuals, other organisations or the nation | NIST SP 800-30 Rev. 1 |
| Inherent risk | Risk before considering existing controls | Practitioner convention; state it explicitly if used |
| Residual risk | Risk remaining after treatment and existing controls are accounted for | ISO/IEC 27005:2022 |
| Risk owner | Person accountable for managing a specific risk and approving its treatment and acceptance | ISO/IEC 27001:2022 Clause 6.1.2 |
| Risk appetite | Amount and type of risk the organisation is willing to pursue or retain | ISO 31000:2018 vocabulary |
| Risk criteria | Terms of reference against which significance of risk is evaluated | ISO 31000:2018; ISO/IEC 27005:2022 |

What this skill is not:

| Misuse | Why it fails |
| --- | --- |
| Vulnerability scan re-labelled as risk assessment | No threat, business impact, likelihood reasoning or treatment decision |
| Compliance checklist re-labelled as risk assessment | Control presence does not equal risk level; context and scenario are missing |
| Heat map with no scales defined | Ratings cannot be reproduced, compared or challenged |
| Single workshop with no evidence | Opinions without artefacts fail audit and decay immediately |
| Vendor questionnaire score treated as risk | Questionnaire answers are inputs, not analysis |

## When to use
Use this skill when any row applies:

| Trigger | Typical scope | Expected decision |
| --- | --- | --- |
| New system, product or major architecture change | System and its integrations, data flows, suppliers | Go / no-go, controls required before launch |
| Annual or periodic ISMS cycle | ISMS scope per ISO/IEC 27001:2022 Clause 4.3 | Refresh register, treatment plan and Statement of Applicability |
| New critical supplier or outsourcing | Supplier service, data accessed, sub-processors | Approve, condition, or reject supplier |
| Material incident or near miss | Affected assets, control failures, blast radius | Corrective action, risk re-rating, disclosure decisions |
| Merger, acquisition or divestiture | Combined estate, inherited liabilities | Integration priorities, retained risk disclosure |
| New regulation or customer requirement | Processes in scope of the obligation | Gap closure plan with owners and dates |
| Board or audit committee request | Enterprise or business-unit view | Prioritised investment and accepted-risk reporting |
| Cloud migration or data-centre exit | Workloads, identity plane, network, resilience | Target architecture and migration sequencing |
| AI system introduction | Model, training data, prompts, outputs, human oversight | Deployment conditions and monitoring |
| Control investment decision | Competing control options for same scenarios | Fund the option with greatest risk reduction per cost |

Do not use this skill as a substitute for:

| Need | Correct route |
| --- | --- |
| Penetration test or vulnerability research | Offensive security engagement with its own authorisation |
| Legal interpretation of a regulation | Qualified counsel in the relevant jurisdiction |
| Financial audit opinion | Licensed auditor under applicable attestation standards |
| Privacy impact assessment for high-risk processing | DPIA under GDPR Article 35 where triggered; see privacy practice |
| Incident response | Incident process; assessment follows after containment |

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Target, scope, and permission recorded before any active step; assessment work only for organizations the owner belongs to or is engaged by; personal data handled per the privacy principles the skill itself teaches.

Record all of the following before interviews, evidence requests or any system inspection:

| Gate item | Record exactly | Reject / pause if |
| --- | --- | --- |
| Sponsoring organisation | Legal name, business unit, ISMS or assessment scope | Sponsor cannot be identified |
| Engagement authority | Name and role of authorising executive, date, reference (ticket, letter, SOW) | Authority is verbal only with no record |
| Assessor identity | Names, roles, employer, conflicts of interest | Assessor audits own controls without disclosure |
| Scope in | Systems, locations, processes, suppliers, data types, time period | Scope is described only as "everything" |
| Scope out | Explicit exclusions and rationale | Exclusions hide known high-risk areas without rationale |
| Methods allowed | Interviews, document review, configuration review, workshops | Method implies intrusive testing not authorised |
| Methods forbidden | Anything not authorised: scanning, exploitation, social engineering | Requested step exceeds written authority |
| Data handling | Where evidence lives, who may access it, retention and deletion date | Evidence would include personal or secret data with no handling rule |
| Reporting audience | Who receives draft, final report and register; distribution limits | Audience includes parties with conflict on acceptance decisions |
| Acceptance authority | Which role may accept each risk tier, with limits | Acceptance authority is undefined |

Scope discipline rules:

| Rule | Practice |
| --- | --- |
| Scope is a decision, not a discovery | Freeze scope for the cycle; log changes as amendments with approver |
| Boundaries follow trust and data flow | Include identity provider, admin paths, backups, logging pipeline and key suppliers |
| Inherited controls are named | Record provider, control, and evidence relied on for shared-responsibility services |
| Out-of-scope dependencies still appear | List them as assumptions or interface risks even when not assessed in depth |
| Personal data minimised in evidence | Request redacted exports, samples and screenshots; never bulk-copy production personal data |
| Secrets never enter the register | Reference a vault entry or ticket; do not paste credentials, keys or tokens |

Stop conditions — halt and escalate if:

| Condition | Action |
| --- | --- |
| Evidence suggests active compromise | Pause assessment, notify sponsor and incident process immediately |
| Interviewee reports ongoing harm or illegality | Record factually, escalate per engagement terms and applicable law |
| Scope owner asks to delete or soften a finding without basis | Keep original wording, log the request, escalate to acceptance authority |
| Access granted exceeds authorisation | Do not use it; report the over-provisioning as a finding |

## Workflow
Numbered phases. Each phase lists entry condition, core actions and exit artefact.

### Phase 1 — Establish context and mandate
1. Confirm authorisation gate above and file the record.
2. Identify the decision the assessment must support (funding, launch, certification, acceptance).
3. Capture organisational context: objectives, obligations, stakeholders (ISO 31000:2018 Clause 6.3; ISO/IEC 27005:2022 context establishment).
4. Capture external context: legal, regulatory, threat landscape, market and supplier dependencies.
5. Define ISMS or assessment scope boundary and interfaces.
6. Name risk owners per asset or process area before any scoring begins.
7. Record assumptions, constraints and exclusions in writing.
8. Exit artefact: context and scope statement signed by sponsor.

### Phase 2 — Set risk criteria and scales before seeing risks
1. Define likelihood scale with written anchors (see Techniques).
2. Define impact scale across financial, operational, legal, safety and reputational dimensions.
3. Define risk matrix or quantitative thresholds and appetite line.
4. Define acceptance tiers: who may accept low, moderate, high and very high risk.
5. Define assessment approach per scenario family: qualitative, semi-quantitative or quantitative (FAIR).
6. Define time horizon (typically 12 months for operational scenarios; state it).
7. Pilot the scales on two known scenarios with two independent raters; reconcile differences.
8. Exit artefact: approved risk criteria sheet, versioned and dated. Scales set after scoring starts are invalid.

### Phase 3 — Inventory assets, services and data flows
1. List business services first, then supporting systems, then components.
2. Record asset owner, custodian, location, and criticality for each item.
3. Map data types per asset, including personal data categories at a high level.
4. Map trust boundaries, entry points, admin paths and third-party connections.
5. Record existing controls per asset from policy, configuration and prior audits.
6. Reconcile inventory against independent sources: CMDB, cloud accounts, finance supplier list, code repositories.
7. Flag shadow assets discovered during reconciliation as findings, not silent additions.
8. Exit artefact: asset and service inventory with owners and reconciliation notes.

### Phase 4 — Identify threat sources and threat events
1. Enumerate threat sources using NIST SP 800-30 Rev. 1 taxonomy: adversarial, accidental, structural, environmental.
2. For adversarial sources, record capability, intent and targeting relevant to this organisation.
3. Use current threat intelligence appropriate to sector and geography; date every source.
4. Draft threat events as scenarios: source + action + asset + outcome.
5. Cross-check scenarios against incident history, near misses and audit findings.
6. Cross-check against MITRE ATT&CK techniques where adversary behaviour detail helps precision.
7. Remove scenarios with no plausible path; record why they were removed.
8. Exit artefact: scenario catalogue, each scenario in testable language.

### Phase 5 — Identify vulnerabilities and predisposing conditions
1. For each scenario, identify technical vulnerabilities, process weaknesses and architectural gaps.
2. Distinguish vulnerability (exploitable weakness) from predisposing condition (context that raises likelihood or impact).
3. Gather evidence: configurations, scan summaries, prior test reports, exception registers.
4. Record control state per scenario: absent, designed only, implemented, operating with evidence.
5. Note compensating controls and state whether they were tested or merely asserted.
6. Exit artefact: vulnerability and control-state notes linked to scenario IDs.

### Phase 6 — Analyse likelihood and impact
1. Rate likelihood using defined anchors, citing evidence per rating.
2. Rate impact using defined anchors, taking the highest credible dimension unless criteria say otherwise.
3. For quantitative scenarios, decompose with FAIR: Loss Event Frequency and Loss Magnitude (see Techniques).
4. Use calibrated estimates and ranges where data is thin; record estimator and date.
5. Record uncertainty explicitly: confidence, data quality, known unknowns per scenario.
6. Have a second rater independently score a sample; log and resolve divergences.
7. Exit artefact: scored scenario list with rationale per score, not just numbers.

### Phase 7 — Evaluate risk against criteria
1. Combine likelihood and impact per the approved model into a risk level.
2. Rank scenarios; break ties by impact first, then by velocity and detectability if criteria allow.
3. Compare each risk to appetite and acceptance tiers.
4. Identify risks requiring treatment, risks eligible for acceptance, and risks requiring escalation.
5. Check aggregation: clusters of moderate risks sharing a root cause may form one high risk.
6. Exit artefact: evaluated register draft with appetite comparison.

### Phase 8 — Decide treatment with owners
1. For each risk above appetite, select treatment: modify, avoid, share, or retain (ISO/IEC 27001:2022 Clause 6.1.3; ISO 31000:2018 Clause 6.5).
2. Define control actions, owner, due date, cost estimate and expected residual risk.
3. Compare candidate controls by risk reduction, cost, and new risk introduced.
4. Sequence treatments; note dependencies and interim mitigations for long programmes.
5. For retained risks, obtain signed acceptance with expiry date from authorised role.
6. For shared risks, record contract or insurance instrument and what it does not cover.
7. Exit artefact: risk treatment plan approved by risk owners.

### Phase 9 — Map controls and build the applicability view
1. Select controls from risk treatment first, then compare against ISO/IEC 27001:2022 Annex A (Clause 6.1.3(d)).
2. Record inclusion or exclusion with justification for each Annex A control in the Statement of Applicability (Clause 6.1.3(d)).
3. Map each organisational control once to NIST CSF 2.0 outcomes and SOC 2 criteria it supports.
4. Label each mapping relationship: equivalent, broader, narrower, partial, or related only.
5. Identify controls with no mapping need: internal controls may exist without framework coverage.
6. Exit artefact: control library with crosswalk and Statement of Applicability draft.

### Phase 10 — Communicate results
1. Brief decision-makers before circulating the written report (NIST SP 800-30 Rev. 1 Step 3).
2. Present top risks in business language: scenario, consequence, treatment cost, residual risk.
3. State accepted risks and their expiries in the same briefing as treated risks.
4. Record decisions, dissents and conditions in meeting minutes linked to the register.
5. Exit artefact: communication record and decision log.

### Phase 11 — Report and hand over
1. Issue report using Evidence -> Finding -> Path structure (see Evidence & reporting).
2. Deliver register, treatment plan, criteria sheet and evidence index as one pack.
3. Confirm evidence retention and deletion schedule with sponsor.
4. Exit artefact: final report with version, date, authors and distribution list.

### Phase 12 — Maintain and reassess
1. Monitor treatment progress monthly or per governance cadence (NIST SP 800-30 Rev. 1 Step 4).
2. Track triggers for reassessment: incidents, major change, new threats, expired acceptances.
3. Re-score changed scenarios only; preserve prior scores with history.
4. Review criteria and scales annually for calibration drift.
5. Exit artefact: living register with change history; no silent overwrites.

## Techniques
Dense reference tables. Apply in phase order; do not skip scale definition.

### Risk register construction
Minimum columns per register row:

| Column | Content rule | Example form (illustrative, not real data) |
| --- | --- | --- |
| Risk ID | Stable, never reused after closure | R-014 |
| Scenario | Source + event + asset + outcome in one sentence | External actor phishes staff to obtain mailbox access |
| Asset / service | Named inventory item with owner | Email service; owner named |
| Threat source | Category plus specific source where known | Adversarial — organised crime |
| Vulnerability | Specific weakness the event exploits | No phishing-resistant authentication on remote access |
| Existing controls | Controls operating today, with evidence reference | Training, filtering, conditional access |
| Likelihood (inherent / residual) | Rating per defined scale, both values if criteria require | Separate columns, never one blended value |
| Impact (inherent / residual) | Highest credible dimension, named | Financial / operational / legal |
| Risk level | Derived by approved matrix or model, not free-typed | Formula or lookup, locked |
| Appetite comparison | Within / above appetite | Above |
| Treatment | Modify / avoid / share / retain | Modify |
| Treatment actions | Control, owner, due date, status | One row per action or linked plan ID |
| Residual risk | Expected level after treatment completes | Re-scored, not assumed |
| Acceptance | Acceptor name, role, date, expiry | Required for retained and residual-above-appetite |
| Review date | Next scheduled review | Date, not quarter label |
| Evidence links | Artefact references supporting every rating | Ticket, report or record IDs |

Register hygiene rules:

| Rule | Reason |
| --- | --- |
| One scenario per row | Bundled scenarios cannot be scored or owned |
| Risks are scenarios, not control absences | "No MFA" is a vulnerability; the risk is the loss event it enables |
| No risk without an owner | Ownerless risks are never treated or accepted validly |
| No orphan treatments | Every treatment traces to a risk; every above-appetite risk has a treatment or acceptance |
| Closed risks stay visible | Close with outcome and date; never delete rows |
| Duplicates merged, not double-counted | Same scenario in two units is one enterprise risk with local instances noted |

### Qualitative scales — NIST SP 800-30 style
Define anchors before use. Five-level semi-quantitative ranges follow NIST SP 800-30 Rev. 1 Appendix G–I conventions.

Likelihood anchors (adapt wording, keep structure):

| Level | Label | Anchor definition to adopt and publish |
| --- | --- | --- |
| 5 | Very High | Event expected to occur and succeed in most circumstances within the horizon |
| 4 | High | Event likely to occur and succeed in many circumstances |
| 3 | Moderate | Event may occur and succeed in some circumstances |
| 2 | Low | Event unlikely to succeed except in unusual circumstances |
| 1 | Very Low | Event almost certainly will not succeed in the horizon |

Impact anchors — rate each dimension, then combine per criteria:

| Level | Financial guide | Operational guide | Harm guide |
| --- | --- | --- | --- |
| Very High | Loss threatens viability or exceeds board threshold | Core service unavailable for extended period | Severe harm to individuals or major legal breach |
| High | Major unbudgeted loss | Core service degraded or one major service down | Serious harm or reportable breach likely |
| Moderate | Material but absorbable loss | Workarounds exist with significant effort | Limited harm, contained breach possible |
| Low | Minor cost | Minor degradation, routine workaround | Minimal harm |
| Very Low | Negligible cost | No meaningful service effect | No meaningful harm |

Financial bands must be set in local currency by finance; never copy another organisation's bands.

Risk matrix discipline:

| Practice | Detail |
| --- | --- |
| Matrix size | 5x5 is common; 3x3 hides gradation, larger matrices imply false precision |
| Ordinal warning | Levels are ordered labels, not numbers: do not multiply, average or sum ordinal scores as if arithmetic |
| Tie-breaking | Predefine: higher impact outranks higher likelihood at equal level unless criteria state otherwise |
| Colour use | Colour is display only; the level label and rationale carry the decision |
| Known matrix flaws | Range compression, rank reversal and ambiguous anchors are documented critiques; mitigate with written anchors, calibration and second rating |

### Quantitative assessment — FAIR concepts
FAIR (Factor Analysis of Information Risk), maintained as The Open Group Open FAIR standards, defines risk as the probable frequency and probable magnitude of future loss. Use FAIR vocabulary exactly; do not re-label qualitative scores as FAIR.

FAIR decomposition:

| Factor | Meaning | Decomposes into |
| --- | --- | --- |
| Risk (Loss Exposure) | Probable frequency x probable magnitude of loss over a period | Loss Event Frequency x Loss Magnitude |
| Loss Event Frequency (LEF) | Expected number of loss events per period (usually per year) | Threat Event Frequency x Vulnerability |
| Threat Event Frequency (TEF) | Expected number of threat actions against the asset per period | Contact Frequency x Probability of Action |
| Vulnerability (FAIR sense) | Probability a threat action becomes a loss event | Threat Capability vs. Resistance Strength (control strength) |
| Loss Magnitude (LM) | Expected size of loss per event | Primary Loss + Secondary Loss |
| Primary Loss | Loss to the asset owner directly: productivity, response, replacement, fines borne directly | Estimated per loss form |
| Secondary Loss | Loss from secondary stakeholders reacting: reputation, customer loss, regulatory action by others | Secondary Loss Event Frequency x Secondary Loss Magnitude |

FAIR estimation practice:

| Practice | Detail |
| --- | --- |
| Ranges, not points | Every input is a range (e.g. 10th–90th percentile) with rationale; outputs are distributions |
| Calibrated estimation | Train estimators with calibration exercises (known-answer trivia with ranges) before live estimates |
| Monte Carlo simulation | Combine distributions by simulation to produce loss-exceedance view; tool-agnostic step |
| Loss exceedance curve | Shows probability of exceeding a given loss in the period; compare directly to appetite in money terms |
| Annualised view | LEF x expected LM gives an expected annual loss range for prioritisation, not a prediction |
| FAIR-CAM | Controls Analytics Model extension for modelling control effect on frequency or magnitude |
| Data hierarchy | Prefer internal loss data, then sector data, then calibrated expert ranges; label which was used |

When to quantify vs. qualify — resolved position used by this skill:

| Situation | Approach | Rationale |
| --- | --- | --- |
| Portfolio triage across many scenarios | Qualitative with defined anchors | Speed and coverage; precision not yet decision-relevant |
| Choice between expensive controls for one scenario | Quantitative (FAIR) | Decision needs cost vs. loss-reduction comparison |
| Board appetite discussion in money terms | Quantitative for top scenarios only | Full quantification of every row wastes effort and implies false certainty |
| Sparse data, novel threat | Qualitative plus explicit uncertainty note | FAIR ranges would be so wide they add theatre, not insight |
| Regulator expects a named method | Follow that method, add FAIR as supplement if useful | Compliance method is not optional |

Contradiction resolved: qualitative schools value speed and shared language; quantitative schools value comparability and aggregation. Both are legitimate — error is mixing them silently (e.g. multiplying ordinal labels and presenting money-like totals). This skill requires the method per scenario to be named on the register row.

### OCTAVE concepts — where they fit
OCTAVE (Operationally Critical Threat, Asset, and Vulnerability Evaluation), from Carnegie Mellon SEI; OCTAVE Allegro is the asset-focused variant using structured worksheets.

| OCTAVE element | Use in this skill | Limit |
| --- | --- | --- |
| Asset-based threat profiles | Workshop input for scenario identification (Phase 4) | Profiles need external threat data to stay current |
| Impact areas (reputation, financial, productivity, safety, fines) | Cross-check for impact scale dimensions | Adapt areas to sector; do not copy weights blindly |
| Self-directed workshop model | Good for organisations without a central risk team | Facilitator bias risk; use second-rater sampling |
| Risk measurement criteria (Allegro worksheets) | Template for criteria sheet in Phase 2 | Criteria must be approved by sponsor, not just facilitator |

### Threat, vulnerability, likelihood, impact discipline
Scenario writing formula:

| Slot | Question | Weak form to reject |
| --- | --- | --- |
| Threat source | Who or what initiates it? | "Hackers" with no capability note |
| Action | What do they do? | "Attack the system" |
| Asset | What specifically is affected? | "IT" |
| Vulnerability | Which weakness makes it work? | "Weak security" |
| Outcome | What loss event results? | "Breach" with no loss form |
| Loss form | What kind of loss follows? | Unstated |

Likelihood evidence ladder — strongest first:

| Rank | Evidence | Weight |
| --- | --- | --- |
| 1 | Organisation's own incident and attempt data for the scenario | Highest |
| 2 | Sector incident data and regulator or ISAC reporting | High |
| 3 | Threat intelligence on actor capability, intent and targeting of comparable organisations | Moderate–high |
| 4 | Control test results (e.g. phishing simulation, red-team outcome) | Moderate |
| 5 | Expert judgement, calibrated and recorded | Lowest; label as judgement |

Impact estimation checks:

| Check | Question |
| --- | --- |
| Direct cost | Response, recovery, replacement, ransom-related costs where lawful to consider |
| Revenue effect | Downtime x margin on affected service, churn attributable to event |
| Legal / regulatory | Notification duties, investigation cost, plausible penalty range per counsel |
| Contractual | Service credits, liability caps, customer audit or termination triggers |
| Human harm | Safety, distress, financial harm to individuals — never reduced to money alone |
| Second-order | Supplier failure cascade, media amplification, loss of licence or accreditation |

Common scoring errors:

| Error | Correction |
| --- | --- |
| Scoring the vulnerability instead of the scenario | Score the loss event; vulnerability informs likelihood |
| Double-counting controls | A control reduces likelihood OR impact per its mechanism; justify any double effect |
| Best-case impact | Use credible worst case within criteria, not worst imaginable and not expected case alone |
| Likelihood = "we have not seen it" | Absence of internal incidents is weak evidence; check sector data |
| Static scores after major change | Trigger reassessment (Phase 12) |

### Control mapping across frameworks
Framework identities — do not conflate them:

| Framework | Owner / issuer | Nature | Current version anchor | Assurance |
| --- | --- | --- | --- | --- |
| ISO/IEC 27001 | ISO / IEC | ISMS requirements standard; Annex A is a reference control list | 2022 edition; Annex A has 93 controls | Certification by accredited body within stated scope |
| ISO/IEC 27002 | ISO / IEC | Guidance for Annex A controls, with attributes | 2022 edition | None; guidance only |
| NIST CSF | NIST | Outcome taxonomy with Profiles and Tiers | Version 2.0 (Feb 2024), NIST CSWP 29 | No NIST certification exists |
| NIST SP 800-53 | NIST | Control catalogue for federal systems, widely reused | Rev. 5 (cite release; 5.2.0 patch release Aug 2025) | Assessment per SP 800-53A when required |
| SOC 2 | AICPA | Attestation examination against Trust Services Criteria | 2017 TSC, points of focus revised 2022 | CPA opinion: Type I (design, point in time) or Type II (design + operating effectiveness over a period) |

ISO/IEC 27001:2022 Annex A structure (93 controls):

| Theme | Clause range | Count | Covers (summary) |
| --- | --- | --- | --- |
| Organisational | A.5 | 37 | Policies, roles, suppliers, incident management, continuity, legal compliance |
| People | A.6 | 8 | Screening, terms of employment, awareness, discipline, remote working |
| Physical | A.7 | 14 | Perimeters, entry, equipment, cabling, clear desk and screen |
| Technological | A.8 | 34 | Access control, cryptography, logging, backup, change, secure development |

NIST CSF 2.0 Functions (six):

| Function | ID | Outcome focus |
| --- | --- | --- |
| Govern | GV | Organisational context, risk strategy, roles, policy, oversight, supply-chain risk (GV.SC) |
| Identify | ID | Asset management (ID.AM), risk assessment (ID.RA), improvement (ID.IM) |
| Protect | PR | Identity and access (PR.AA), awareness (PR.AT), data security (PR.DS), platform security (PR.PS), resilience (PR.IR) |
| Detect | DE | Continuous monitoring (DE.CM), adverse event analysis (DE.AE) |
| Respond | RS | Incident management (RS.MA), analysis (RS.AN), reporting and communication (RS.CO), mitigation (RS.MI) |
| Recover | RC | Recovery planning (RC.RP), improvement (RC.IM), communications (RC.CO) |

SOC 2 Trust Services Criteria structure:

| Category | Criteria | Always in scope? |
| --- | --- | --- |
| Common Criteria (Security) | CC1–CC9: organisation, communication, risk assessment (CC3), monitoring (CC4), control activities (CC5), logical access (CC6), system operations (CC7), change (CC8), risk mitigation / vendors (CC9) | Yes — CC series underpins every SOC 2 |
| Availability | A1–A3 | Only if committed / in report scope |
| Processing Integrity | PI1 | Only if in scope |
| Confidentiality | C1 | Only if in scope |
| Privacy | P1–P8 | Only if in scope |

Worked crosswalk examples (illustrative mappings; always verify against current texts):

| Organisational control (own wording) | ISO 27001:2022 Annex A | NIST CSF 2.0 | SOC 2 TSC |
| --- | --- | --- | --- |
| Periodic risk assessment performed and documented | Clause 6.1.2 / 8.2 process; A.5.7 threat intelligence supports it | ID.RA; GV.RM | CC3 (esp. CC3.1–CC3.4) |
| Joiner–mover–leaver access lifecycle | A.5.15, A.5.16, A.5.18, A.8.2, A.8.3 | PR.AA | CC6.1, CC6.2, CC6.3 |
| Incident response plan and exercises | A.5.24–A.5.28 | RS.MA, RS.AN, RS.CO | CC7.3, CC7.4 |
| Supplier security assessment and contracts | A.5.19–A.5.23 | GV.SC | CC9.2 |
| Change management with approval and testing | A.8.32 | ID.RA-07 (authentic changes) within Identify | CC8.1 |
| Logging and monitoring | A.8.15, A.8.16 | DE.CM | CC7.2 |
| Backup and recovery testing | A.8.13, A.8.14 | RC.RP, PR.IR | A1.2, A1.3 (if Availability in scope); CC7.4 |

Mapping rules that keep crosswalks honest:

| Rule | Detail |
| --- | --- |
| Map from own controls outward | Write the organisational control once in own words; map frameworks to it, never copy Annex A as the library |
| Version every row | Record framework edition per mapping; a crosswalk without versions expires silently |
| Label relationship type | Equivalent / broader / narrower / partial; most real mappings are partial |
| Evidence reuse is per-test | One artefact may serve three frameworks only if it satisfies each framework's test; check test-by-test |
| No transitive assurance | ISO certification, SOC 2 opinion and CSF profile measure different things; a mapping does not transfer assurance |
| Gaps are findings | A framework requirement with no organisational control is a gap row, not a deleted row |
| Official crosswalks are scarce | NIST publishes informative references via OLIR; AICPA mappings may be member-restricted — verify source and edition before relying on any third-party crosswalk |

### Risk treatment options
Per ISO/IEC 27001:2022 Clause 6.1.3 and ISO 31000:2018 Clause 6.5.2 (seven options in ISO 31000, grouped to four in ISO 27001 practice):

| Option (ISO 27001 grouping) | ISO 31000:2018 options it covers | When appropriate | Required record |
| --- | --- | --- | --- |
| Modify (reduce) | Change likelihood; change consequences; remove risk source | Risk above appetite and reducible at proportionate cost | Control plan, owner, date, expected residual |
| Avoid | Avoid activity; (also: do not start the activity) | Risk intolerable and not reducible; benefit does not justify risk | Decision record, activity stopped or not started |
| Share | Share risk (contracts, insurance, joint arrangements) | Another party can bear part of financial consequence more efficiently | Contract / policy reference, uncovered remainder stated |
| Retain (accept) | Retain by informed decision; take/increase risk to pursue opportunity | Risk within appetite, or consciously accepted above it by authorised role | Signed acceptance, rationale, expiry, monitoring |

Treatment cautions:

| Caution | Detail |
| --- | --- |
| Sharing does not transfer accountability | Outsourcing or insurance shifts money or operations, not regulatory accountability or reputational harm |
| Avoidance can create new risk | Stopping a service may push users to shadow alternatives; assess the substitute |
| Treatment itself introduces risk | New controls add failure modes; record secondary risks from treatment |
| Cost-benefit is explicit | State treatment cost vs. expected loss reduction; FAIR ranges help for large items |
| Interim risk is owned | Long treatments need interim mitigations and a named owner for the gap period |
| Residual risk is re-scored | After treatment, re-run analysis; never assume the planned reduction happened |

Risk acceptance record — minimum fields:

| Field | Content |
| --- | --- |
| Risk ID and scenario | Linked register row |
| Residual level | Per approved scale or FAIR range |
| Business justification | Why operating with this risk is necessary |
| Acceptor | Name, role, authority tier check |
| Date and expiry | Acceptance lapses automatically at expiry |
| Conditions | Monitoring, triggers that void acceptance early |
| Notification | Who was informed (audit, board committee where required) |

### Assessment interview and evidence methodology
Interview design:

| Element | Practice |
| --- | --- |
| Interviewee selection | Process owner, operator, and independent checker for each major area — never owner alone |
| Question form | Open prompts ("walk me through the last change") before closed checks |
| Artefact-first rule | Ask for the artefact the answer implies; an answer without artefact is an assertion |
| Last-instance method | Ask for the most recent real instance (last joiner, last incident, last restore) and trace it end to end |
| Contradiction handling | Log conflicting accounts verbatim; resolve with evidence, not seniority |
| Note-taking | Contemporaneous notes, attributed, dated; share factual summary back for correction |
| No leading on scores | Do not reveal expected rating before evidence is given |

Evidence hierarchy:

| Tier | Evidence type | Strength |
| --- | --- | --- |
| 1 | System-generated records over the full period (logs, tickets, reports) | Strongest for operating effectiveness |
| 2 | Independent test or re-performance by assessor | Strong |
| 3 | Approved documents plus sampled instances | Moderate |
| 4 | Approved documents only (design evidence) | Supports design, not operation |
| 5 | Interview assertion only | Weakest; finding must note evidence limitation |

Sampling discipline:

| Rule | Detail |
| --- | --- |
| Sample from a complete population | Obtain population list first; assessor selects sample, not the auditee |
| Sample size follows purpose | State rationale (period length, frequency, risk); no universal magic number |
| Exceptions expand the sample | One failure triggers expansion and a systemic-cause question |
| Design vs. operating effectiveness | Type I / point-in-time logic vs. Type II / period logic (SOC 2) applies as a general discipline |
| Evidence dating | Every artefact carries date or period; undated screenshots are weak evidence |

Workshop facilitation for scenario identification:

| Step | Facilitator action |
| --- | --- |
| 1 | Present criteria and scales; test with a worked example |
| 2 | Brainstorm scenarios silently in writing first (reduces anchoring and dominance) |
| 3 | Cluster duplicates publicly; keep minority scenarios visible |
| 4 | Score in small mixed groups; compare group scores before plenary |
| 5 | Record dissent where consensus was forced; dissent is data |

### Reporting residual risk honestly
Honesty requirements:

| Requirement | Test |
| --- | --- |
| Residual stated separately from inherent | Reader can see what controls actually bought |
| Accepted risks listed, not buried | Acceptance table with expiries appears in main report |
| Uncertainty visible | Low-confidence ratings flagged; ranges shown where used |
| Unassessed areas named | Scope exclusions and evidence limitations in the report body, not footnotes only |
| No averaged portfolio score | A single blended score hides the tail; report distribution and top risks |
| Treatment slippage shown | Overdue actions listed with age and interim exposure |
| Comparison to prior period | Movement explained by real change vs. method change, labelled as such |

### Bow-tie barrier analysis for top scenarios

A register row scores a scenario; it does not show *what stands between
the threat and the harm*. For the handful of scenarios that drive
appetite decisions, draw the bow-tie (the barrier model set out in
IEC 31010 technique guidance and the CCPS / Energy Institute bow-tie
concept book): threats on the left, consequences on the right, and the
**top event** — the moment control is lost, not the final harm — in the
centre. Preventive barriers sit between each threat and the top event;
mitigative (recovery) barriers sit between the top event and each
consequence.

| Element | Information-security translation | Writing rule |
| --- | --- | --- |
| Hazard | The thing whose uncontrolled release harms: privileged identity plane, bulk personal data, payment authority | Name the asset and its operating state, not a department |
| Top event | Loss of control: attacker holds a valid privileged session; ransomware encryption begins on the file estate | One event, observable in principle, neither threat nor consequence |
| Threat | A credible initiating mechanism that could produce the top event on its own: credential phishing, exploited edge appliance, malicious insider action | Each threat must be independently capable; vague threats hide missing barriers |
| Preventive barrier | Phishing-resistant authentication, patching SLA on edge devices, privileged-access workstation policy | Must interrupt that specific threat path, not merely exist nearby |
| Consequence | Bounded end state: reportable breach, core service down beyond recovery objective, fraudulent payment released | State the loss form the impact scale will price |
| Mitigative barrier | Session revocation and hunt, immutable backups with tested restore, payment recall procedure | Must act after the top event; a preventive control relabelled is a modelling error |
| Escalation factor | The condition that degrades a named barrier: break-glass account exempt from MFA, backup job silently failing, approver on leave with delegation to the requester | Attach to one barrier; generic "human error" explains nothing |
| Escalation control | The safeguard that protects the barrier itself: exemption expiry with alerting, restore-test evidence reviewed monthly | Owned and dated like any treatment |

Barrier quality test — a control counts as a barrier only if it is:

| Test | Question | Failure example |
| --- | --- | --- |
| Effective | Can it perform under the demand the scenario places on it, at the required speed? | Detection rule exists but alert queue is reviewed weekly |
| Independent | Does its failure share a cause with the threat or with neighbouring barriers? | MFA, conditional access and session revocation all depend on the same identity provider that the scenario compromises |
| Auditable | Is there an owner, a performance standard and evidence it operated? | "Staff are vigilant" with no test, metric or owner |

Worked reading: if three preventive barriers on one threat path all
depend on the identity provider, the bow-tie has one barrier drawn
three times. Record that common-cause dependency on the register row;
it changes residual likelihood more than any single barrier's rating.
Re-draw the bow-tie when a barrier's escalation factor materialises —
the diagram is a statement about barrier health on a date, and a stale
bow-tie is evidence of the workshop, not of the control.

### Assurance mapping and the Three Lines roles

Control ownership and control assurance are different jobs. The IIA's
Three Lines Model (2020 update of the Three Lines of Defense) assigns
them as roles, not departments: first-line management owns risk and
operates controls; second-line risk and compliance functions provide
expertise, monitoring and challenge while remaining part of management;
third-line internal audit provides independent assurance to the
governing body. External assurance providers (ISO certification bodies,
SOC 2 auditors) sit outside the lines and report under their own
mandates.

| Role | Owns | Must never do in an assessment |
| --- | --- | --- |
| Governing body | Appetite, oversight, acceptance of the largest residual risks | Delegate acceptance authority without recorded limits |
| First line | The risk, the control design and its daily operation, corrective action | Mark its own homework as independent assurance |
| Second line | Criteria, challenge, portfolio view, monitoring of first-line evidence | Quietly absorb first-line ownership when a control fails |
| Third line | Independent opinion on governance, risk management and control adequacy | Design or operate the controls it will later audit |
| External assurance | Opinion within its standard and scope (certificate, SOC 2 report) | Be cited outside that scope, period or entity boundary |

Build an **assurance map** for material risks so coverage gaps and
duplicated testing are both visible:

| Column | Content rule |
| --- | --- |
| Risk / control | Register ID and control ID, one row per control |
| First-line evidence | Self-assessment, control operation records, date produced |
| Second-line activity | Monitoring, challenge or testing performed, with date and result |
| Third-line / external coverage | Audit or attestation reference, period covered, opinion or exceptions |
| Reliance decision | Whether the assessor relies on that work, and the basis: competence, objectivity, scope match, recency |
| Gap flag | Material control with no assurance activity in the period, or three parties testing the same control while a neighbour is untested |

Reliance is a decision with criteria, not a courtesy: prior work is
reusable only when its scope matches the scenario, its period is
current, its method is inspectable and its provider is sufficiently
objective for the claim being made. Record non-reliance reasons too;
"we re-tested because the SOC 2 period ended nine months ago" is an
audit trail, whereas silent re-testing looks like distrust and silent
reliance looks like negligence.

### Key risk indicators, appetite thresholds and escalation

Appetite that cannot be observed cannot be enforced. For each material
risk family, define key risk indicators (KRIs) that move *before* the
loss event (leading) and confirm exposure after it (lagging), each with
a threshold tied to the acceptance tiers from Phase 2.

| KRI design element | Rule |
| --- | --- |
| Linkage | Every KRI names the register scenarios it informs; an indicator without a scenario is a vanity metric |
| Leading vs lagging | Prefer leading indicators for escalation (privileged accounts without phishing-resistant authentication; overdue critical patches on edge assets); lagging indicators (incidents, losses) validate that the leading ones predict anything |
| Threshold bands | Green / amber / red bands set in advance from appetite, with the action each band triggers and the role notified |
| Data source and owner | System-generated where possible; a named owner accountable for the feed, not just the number |
| Frequency and lag | Measurement cadence matched to how fast the risk moves; state the data lag so a green reading is not mistaken for current safety |
| Anti-gaming check | Ask how the metric improves while risk worsens (closing tickets without fixing, reclassifying severity) and pair it with a counter-metric |

Escalation discipline:

| Band breach | Required response |
| --- | --- |
| Amber once | Owner explains cause and expected return to green at next governance review |
| Amber repeated or red once | Treatment plan or acceptance decision escalated to the tier that owns that appetite line |
| Red with expired acceptance | Risk is operating unaccepted; record it as such until a decision is signed |
| KRI feed broken | Treat as amber by default — absence of measurement is not evidence of safety |

Review KRIs themselves annually: an indicator that never moves, or
moves without any relationship to incidents and near misses, is retired
and replaced, with the change logged so trend breaks are explainable.

### Aggregation, correlation and concentration

Phase 7 clusters moderate risks; this is the method behind that step.
Individual rows understate enterprise exposure when scenarios share a
cause, a dependency or a consequence.

| Aggregation pattern | Detection question | Example shape |
| --- | --- | --- |
| Common cause | Would one failure raise likelihood across many rows at once? | Single identity provider compromise enabling mailbox, VPN and cloud-admin scenarios simultaneously |
| Common dependency | Do many services rely on one supplier, region, library or person? | One managed service provider holding admin access to most of the estate |
| Consequence stacking | Do separate scenarios land on the same balance sheet, service or regulator in the same period? | Breach notification, contractual credits and customer churn from one event priced in three rows as if independent |
| Control concentration | Does one control carry the residual rating of many rows? | EDR coverage assumed in twelve scenarios; its outage re-rates all twelve |
| Temporal correlation | Do risks peak together (year-end processing, major release, supplier renewal)? | Change freeze exceptions clustering in the highest-revenue week |

Method:

1. Tag each register row with its key dependencies (identity, supplier,
   platform, control, location) from the Phase 3 inventory.
2. Group rows by shared tag and re-read the cluster as one scenario:
   what single event activates the group, and what is the combined
   credible consequence?
3. For qualitative registers, record the cluster as its own row with
   its own owner; do not sum ordinal levels.
4. For FAIR-quantified clusters, model the shared driver explicitly —
   sampling each scenario independently understates the tail, because
   in reality the losses arrive together. State the correlation
   assumption in the model notes even if it is a simple shared-driver
   scenario rather than a correlation coefficient.
5. Run one stress scenario per material cluster: the dependency fails
   during the organisation's worst plausible week. If the combined
   consequence breaches appetite, treatment targets the dependency
   (diversification, exit plan, compensating control), not each row.
6. Supply-chain concentration follows the same logic at programme
   level: NIST SP 800-161 Rev. 1 integrates cybersecurity supply chain
   risk management into enterprise risk management across organisational
   levels, which is the frame for deciding which suppliers warrant
   deep assessment, contractual flow-down and joint incident planning
   versus light-touch review. Criticality, not spend, sets the depth.

## Tooling
> [!TIP]
> Realistic tooling for a Muse-assisted engagement. All tooling is generic; adapt to the organisation's approved stack.

| Task | Tooling | Notes |
| --- | --- | --- |
| Register and treatment plan | Spreadsheet application or GRC platform already in use | Lock formula cells for risk level; keep change history |
| Quantitative modelling | Spreadsheet with Monte Carlo add-in or scripting runtime (Python with standard scientific libraries) | Store input ranges and rationale beside the model |
| Document drafting | Document editor with tracked changes and version history | Report, criteria sheet, acceptance records |
| Evidence index | Ticketing / case system already in use; shared drive with restricted access | Index references artefacts; do not duplicate sensitive evidence |
| Inventory reconciliation | Terminal / shell queries against CMDB exports, cloud inventory exports (CSV / JSON) | Read-only exports; record query date and source |
| Data-flow diagrams | Diagram editor (draw.io / diagrams.net class of tool) | Version diagrams with the register cycle |
| Threat intelligence lookup | Browser research against regulator, ISAC and vendor sources | Date and cite every intelligence claim |
| Interview notes | Plain-text or document notes with attribution | No audio recording without explicit consent of participants |
| Secure file handling | Organisation-approved encrypted storage | Evidence pack access limited to reporting audience |
| Scheduling and tracking | Calendar and task tracker already in use | Treatment due dates as tracked tasks with owners |

Terminal / shell uses appropriate to this skill (read-only, evidence-oriented):

| Use | Example pattern (generic) |
| --- | --- |
| Count and reconcile inventory exports | De-duplicate asset lists, compare CMDB export to cloud export by key column |
| Validate register consistency | Check for rows missing owner, acceptance expiry in the past, or treatment without due date |
| Aggregate scores for reporting | Produce counts by level and owner from the register export |
| Hash evidence files | Record checksums in the evidence index at collection time |

Never use terminal access to scan, probe or modify in-scope systems unless the authorisation gate explicitly permits that method.

## Evidence & reporting
Evidence -> Finding -> Path structure. Every finding follows it without exception.

| Stage | Content |
| --- | --- |
| Evidence | Artefacts examined: name, date / period, source, tier (per hierarchy above), sample details |
| Finding | What the evidence shows, stated as scenario + control state + risk consequence, with rating rationale |
| Path | Treatment path: option chosen, control actions, owner, dates, expected residual risk, acceptance if retained |

Finding template:

| Field | Content |
| --- | --- |
| Finding ID | Stable ID linked to Risk ID |
| Title | Scenario in plain language |
| Criteria | Framework clause, policy or criteria-sheet reference the condition violates or relates to |
| Condition | Factual state found, with evidence references |
| Cause | Root cause where evidence supports one; otherwise "cause not determined" |
| Effect / risk | Likelihood and impact reasoning per approved scales |
| Evidence list | Artefacts, tiers, samples, interview attributions |
| Recommendation | Treatment options with assessor's preferred option and rationale |
| Management response | Owner's agreed action, date, or acceptance with expiry |
| Residual risk statement | Expected level after agreed action; confidence and unknowns |

Report structure:

| Section | Content |
| --- | --- |
| Executive summary | Top risks, appetite breaches, decisions needed — one page |
| Scope and method | Scope statement, criteria, scales, methods, limitations |
| Register summary | Distribution by level, owner, treatment status; movement since last cycle |
| Findings | One Evidence -> Finding -> Path block per material risk |
| Treatment plan | Consolidated actions, owners, dates, costs |
| Accepted risks | Full acceptance table with expiries |
| Appendices | Criteria sheet, inventory summary, evidence index, interview list |

Quality gates before issue:

| Gate | Check |
| --- | --- |
| Traceability | Every rating traces to evidence; every treatment traces to a risk |
| Consistency | Same scenario scored once; terminology matches criteria sheet |
| Arithmetic | Matrix lookups and any FAIR inputs re-checked by second person |
| Language | No finding softened without evidence basis; changes logged |
| Distribution | Recipient list matches authorisation record |

## Defence notes
How the assessed organisation defends against the risks this skill surfaces — include the relevant rows in treatment advice.

| Risk family | Defensive priorities |
| --- | --- |
| Credential theft and account takeover | Phishing-resistant authentication (FIDO2 / WebAuthn), conditional access, rapid revocation |
| Ransomware and destructive malware | Segmented and tested backups (A.8.13, A.8.14), least privilege, EDR coverage, rehearsed recovery (RC.RP) |
| Supplier compromise | Supplier tiering, contractual security terms, access minimisation, exit plans (A.5.19–A.5.23, GV.SC) |
| Insider misuse | Least privilege, separation of duties, logging with independent review (A.8.15, A.5.3) |
| Data breach via misconfiguration | Configuration baselines, continuous monitoring (DE.CM), change control (A.8.32, CC8.1) |
| Availability loss | Capacity and redundancy per business impact analysis, tested continuity (A.5.29, A.5.30) |
| Fraud via process weakness | Dual authorisation, out-of-band verification, anomaly review of payments |
| Slow-burn governance failure | Register maintenance cadence, expiring acceptances, overdue-treatment escalation |

Defence notes for the assessment process itself:

| Threat to assessment quality | Defence |
| --- | --- |
| Auditee cherry-picks evidence | Assessor-selected samples from complete populations |
| Workshop groupthink | Silent writing first, second-rater sampling, recorded dissent |
| Score inflation before audits | Criteria frozen in advance; score changes require new evidence |
| Register decay | Named register owner, monthly hygiene checks, expiry automation |
| Crosswalk over-claiming | Relationship labels and per-test evidence checks (see mapping rules) |

## Common mistakes
| Mistake | Why it matters | Fix |
| --- | --- | --- |
| Starting scoring before defining scales | Ratings are incomparable and indefensible | Phase 2 before Phase 6, always |
| Writing risks as missing controls | No scenario, no likelihood reasoning possible | Rewrite as source + event + asset + outcome |
| Multiplying ordinal likelihood x impact into a pseudo-score | Ordinal labels are not arithmetic quantities | Use matrix lookup; if numbers needed, use FAIR properly |
| Presenting FAIR outputs as predictions | FAIR gives probability ranges, not forecasts | Show distributions and loss-exceedance, state horizon |
| Copying another organisation's impact bands | Bands encode that organisation's appetite and finances | Set bands with local finance and board thresholds |
| Treating SOC 2, ISO certificate and CSF profile as interchangeable | They are different assurance kinds | State what each artefact does and does not prove |
| Mapping controls by keyword match | Similar words, different tests and intent | Map by control objective and test procedure |
| Accepting risk with no expiry | Acceptance becomes permanent by default | Every acceptance carries an expiry and review trigger |
| Sharing risk and closing the row | Accountability and residual harm remain | Keep row open with residual and uncovered remainder |
| Interviewing only management | Design described, operation untested | Interview operators; trace last instances |
| One rater, no calibration | Scores reflect one person's anchors | Calibration exercise plus second-rater sample |
| Hiding accepted and unassessed risks in appendices | Decision-makers miss real exposure | Surface both in executive summary |
| Updating scores silently | History and trend become meaningless | Version the register; log every change with reason |
| Assessing everything at equal depth | Effort spent where decisions do not need it | Tier depth: triage all, quantify few |
| Ignoring aggregation of moderate risks | Shared root cause creates enterprise exposure | Cluster review in Phase 7 |

## Worked walkthrough

End-to-end lab example: build a two-scenario risk register for a
fictional service, score one scenario qualitatively and one with a
FAIR-style loss-event calculation, and compare both against a stated
appetite. All organisations, figures and owners below are invented
for the exercise.

> [!NOTE]
> The numbers teach method, not truth. In a real assessment every
> input carries a source, a range and an owner; a point estimate
> without its rationale is an opinion wearing a spreadsheet.

### Step 1 — Record scope and criteria first

| Field | Lab value |
|---|---|
| Sponsor | Fictional service owner |
| Scope | One fictional customer portal and its identity store |
| Appetite | Expected annual loss above 25,000 currency units needs treatment or signed acceptance |
| Method | Qualitative triage for all scenarios; FAIR-style quantification for the top scenario |

### Step 2 — Score with a small, auditable script

Save as `register.py`:

```python
#!/usr/bin/env python3
"""Score lab risk scenarios: qualitative band plus FAIR-style ALE."""
APPETITE = 25_000

scenarios = [
    {"id": "R-1", "name": "Credential phishing against portal admins",
     "tef": 2.0, "vuln": 0.30, "loss": 50_000, "owner": "lab-owner-a"},
    {"id": "R-2", "name": "Dormant supplier account misuse",
     "tef": 0.5, "vuln": 0.20, "loss": 40_000, "owner": "lab-owner-b"},
]

for s in scenarios:
    lef = s["tef"] * s["vuln"]          # loss event frequency / year
    ale = lef * s["loss"]               # annualised loss expectancy
    band = "above appetite" if ale > APPETITE else "within appetite"
    print(f"{s['id']} {s['name']}")
    print(f"  LEF={lef:.2f}/yr  ALE={ale:,.0f}  {band}  owner={s['owner']}")
```

```bash
python3 -m py_compile register.py
python3 register.py
```

Expected output:

```text
R-1 Credential phishing against portal admins
  LEF=0.60/yr  ALE=30,000  above appetite  owner=lab-owner-a
R-2 Dormant supplier account misuse
  LEF=0.10/yr  ALE=4,000  within appetite  owner=lab-owner-b
```

### Step 3 — Treatment decision in Evidence -> Finding -> Path form

| Evidence | Finding | Path |
|---|---|---|
| R-1 ALE 30,000 exceeds the 25,000 appetite at stated inputs | Phishing-resistant authentication for admins is the treatment that moves vulnerability, not just awareness | Owner lab-owner-a; implement, then re-score with the same inputs and record the delta |
| R-2 ALE 4,000 sits within appetite | Dormant-account risk is accepted at current inputs, with monitoring | Quarterly account review; re-open if threat frequency changes |

### Step 4 — Closure

Version the criteria, inputs and script together; record who
approved the appetite; and set the review date. An assessment that
cannot be re-run from its recorded inputs is a presentation, not a
register.

## Self-check
Complete before delivering any assessment pack:

- [ ] Authorisation gate recorded: sponsor, authority, scope in/out, methods, audience, acceptance tiers.
- [ ] Risk criteria and scales were approved before scoring and are versioned.
- [ ] Every register row is a scenario with owner, evidence-linked ratings and appetite comparison.
- [ ] Method per scenario (qualitative / semi-quantitative / FAIR) is named; no ordinal arithmetic presented as quantification.
- [ ] FAIR terms, if used, follow Open FAIR decomposition (LEF, TEF, Vulnerability, LM) with ranges and rationale.
- [ ] Annex A comparison done after treatment selection; Statement of Applicability justifies every inclusion and exclusion.
- [ ] Crosswalk rows carry framework versions and relationship labels; no transitive assurance claimed.
- [ ] Every above-appetite risk has a treatment plan or a signed, expiring acceptance.
- [ ] Samples were assessor-selected from complete populations; evidence tiers noted per finding.
- [ ] Residual risk, accepted risks, unassessed areas and uncertainty are stated in the main report.
- [ ] Personal data in evidence is minimised, access-limited and scheduled for deletion.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
Credibility ranking used: (1) primary standards and regulator texts, (2) framework owners' publications, (3) peer-reviewed and professional-body material, (4) practitioner guides used only for worked-example conventions.

Primary standards and official guidance:

| Source | Used for |
| --- | --- |
| ISO/IEC 27001:2022, Clauses 4–10 and Annex A (93 controls: A.5 x37, A.6 x8, A.7 x14, A.8 x34) | ISMS risk process (6.1.2, 6.1.3, 8.2), Statement of Applicability |
| ISO/IEC 27002:2022 | Control guidance and attributes for mapping |
| ISO/IEC 27005:2022 | Information security risk management process: context, identification, analysis, evaluation, treatment |
| ISO 31000:2018, Clauses 5–6 (esp. 6.3 scope/context/criteria, 6.5 treatment with seven options) | Enterprise risk process and treatment vocabulary |
| NIST SP 800-30 Rev. 1 (2012), Guide for Conducting Risk Assessments | Four steps (Prepare, Conduct, Communicate, Maintain), threat taxonomy, likelihood/impact tables |
| NIST SP 800-39 | Enterprise risk framing: frame, assess, respond, monitor |
| NIST SP 800-37 Rev. 2 (RMF) | Lifecycle context where assessments feed authorisation |
| NIST Cybersecurity Framework 2.0 (2024), NIST CSWP 29 | Six Functions GV, ID, PR, DE, RS, RC and Categories |
| NIST SP 800-53 Rev. 5 and SP 800-53A | Control catalogue referenced in mapping discussions |
| AICPA Trust Services Criteria (2017, points of focus revised 2022) | SOC 2 CC1–CC9 and A, PI, C, P categories; Type I vs Type II |
| The Open Group, Open FAIR: O-RA (Risk Analysis) and O-RT (Risk Taxonomy) standards; FAIR Institute materials | FAIR decomposition, calibrated estimation, loss forms |
| Carnegie Mellon SEI, OCTAVE and OCTAVE Allegro method materials | Asset-based threat profiles, Allegro worksheets and impact areas |
| MITRE ATT&CK knowledge base | Adversary behaviour detail for scenario precision |
| IEC 31010 (risk assessment techniques) and CCPS / Energy Institute bow-tie concept book | Bow-tie barrier model: top event, preventive and mitigative barriers, escalation factors |
| The IIA, The Three Lines Model (2020 update of the Three Lines of Defense) | First/second/third-line roles, governing-body oversight, assurance mapping |
| NIST SP 800-161 Rev. 1 (2022, updated 2024), Cybersecurity Supply Chain Risk Management Practices | C-SCRM integration into enterprise risk management; supplier criticality and concentration |

Practitioner and secondary sources consulted for conventions and critiques:

| Source class | Examples of material | Use and limit |
| --- | --- | --- |
| Professional GRC guides comparing NIST SP 800-30 and ISO/IEC 27005 | Side-by-side process comparisons | Confirmed process equivalence; standards text prevails on conflict |
| FAIR practitioner literature (Jack Jones, Measuring and Managing Information Risk) | Critique of qualitative matrices, calibration practice | Framing of qual vs quant trade-off; method claims checked to Open FAIR |
| Risk-matrix critique literature | Range compression, rank reversal, ordinal arithmetic problems | Basis for matrix discipline rules |
| Crosswalk analyses of ISO 27001 / CSF 2.0 / SOC 2 | Mapping fidelity and assurance-difference studies | Basis for relationship labels and no-transitive-assurance rule |
| Public repositories used as learning indexes | Awesome GRC / risk register template collections, FAIR example models, CSF profile examples on public code hosts | Structure ideas only; no text copied, no dependency created |

Contradictions resolved in this skill:

| Contradiction | Resolution adopted |
| --- | --- |
| Qualitative speed vs quantitative comparability | Both retained; method named per scenario; triage qualitative, major decisions quantitative |
| ISO 31000 lists seven treatment options; ISO 27001 practice groups four | Both shown, with explicit grouping map |
| "Transfer" language vs ISO "share" | "Share" used as primary term; transfer noted as common synonym; accountability never transfers |
| Third-party crosswalks imply equivalence | Rejected: mappings labelled partial by default; assurance kinds kept distinct |
| Inherent risk scoring: some methods omit it | Retained as optional but, if shown, kept in separate columns from residual |

Outdated guidance flagged:

| Item | Status |
| --- | --- |
| ISO/IEC 27001:2013 Annex A (114 controls, 14 domains) | Superseded by 2022 edition (93 controls, 4 themes); 2013 mappings must be re-based |
| NIST CSF v1.1 (five Functions, no Govern) | Superseded by CSF 2.0 (2024) with six Functions |
| SOC 2 criteria pre-2017 editions | Superseded by 2017 TSC with 2022 revised points of focus |
| OCTAVE Original (large-organisation, three-phase) | Largely superseded in practice by OCTAVE Allegro for asset-focused work |

Synthesis added (cross-source, no new primitives): the tiered-depth model — qualitative triage for the full portfolio, FAIR quantification reserved for top scenarios and control-investment decisions, OCTAVE Allegro workshops as the scenario-elicitation front end, and a single own-worded control library mapped outward to ISO 27001, CSF 2.0 and SOC 2 with relationship labels — combines the four source families without inventing any framework element.


### Verified primary-source anchors (URLs)

The table above names the standards; the anchors below pin the
load-bearing ones to the publisher's own page so an auditor can
re-check edition and status without trusting this skill.

| Anchor | Publisher page | What to re-verify there |
|---|---|---|
| NIST SP 800-30 Rev. 1, *Guide for Conducting Risk Assessments* | https://csrc.nist.gov/pubs/sp/800/30/r1/final | Final status, September 2012 publication, and that it amplifies SP 800-39 rather than replacing enterprise risk framing |
| NIST Cybersecurity Framework 2.0 (CSF 2.0) | https://www.nist.gov/cyberframework/faqs | Six Functions including Govern; how CSF 1.1 elements moved, so old crosswalks are re-based rather than copied |
| ISO/IEC 27005:2022, *Guidance on managing information security risks* | https://www.iso.org/standard/80585.html?ref=blog.ecotrust.io | Edition 4 (2022-10), published status, and its stated role supporting an ISO/IEC 27001 ISMS aligned with ISO 31000 |
| MITRE ATT&CK, *Phishing* (T1566) as a scenario-precision example | https://attack.mitre.org/versions/v8/techniques/T1566/ | Technique identity and sub-techniques when a register scenario needs adversary-behaviour precision instead of a generic "phishing" label |

> [!NOTE]
> A publisher page proves a standard exists and which edition is
> current. It does not prove an organisation implemented it. Keep
> "standard cited", "control designed" and "control operating" as
> three separate evidence claims in every register row.
---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
