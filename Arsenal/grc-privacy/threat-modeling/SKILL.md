---
name: threat-modeling
description: Run structured threat modeling with STRIDE, PASTA, attack trees and LINDDUN to find design flaws, prioritise threats and drive testable mitigations. Use when designing, reviewing or changing a system, application, API or data flow and design-level threats must be found before code or testing begins.
---
# Threat Modeling Methodology
Threat modeling is the disciplined practice of finding flaws in a design while the design can still be changed cheaply. It does not wait for code to exist, it does not depend on a scanner, and it does not produce value by listing generic dangers. Its value is in the decisions it forces: which trust boundaries are real, which data needs which protection, which threats the team will mitigate, which it will accept with eyes open, and which assumptions must be tested before the system ships.

Adam Shostack's *Threat Modeling: Designing for Security* (2014) remains the canonical practitioner text because it treats threat modeling as an engineering activity, not a compliance ritual. A model that sits in a shared drive and changes nothing about the architecture, the backlog, or the test plan has failed, however polished its diagram looks. A model that is short, current, owned, and tied to concrete mitigations and tests has succeeded, even if it fits on a few pages.

This skill is the standalone home for that methodology in this library. Secure code review uses STRIDE as one step inside a code-level review; this skill covers the wider, system-level practice: decomposing any system — application, API, platform, data pipeline, or socio-technical process — enumerating what can go wrong against each part, prioritising honestly, and converting the result into tracked mitigations, residual-risk decisions, and test work routed to the library's specialist testing skills.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
| --- | --- |
| Purpose | Identify design-level threats systematically, prioritise them, and drive mitigations and tests before and alongside implementation |
| Primary outputs | Data-flow diagram with trust boundaries, threat register, mitigation backlog, residual-risk sign-off, test hypotheses for specialist skills |
| Core frame | Shostack's four questions: what are we building, what can go wrong, what are we doing about it, did we do a good job |
| Core methods | STRIDE per element and per interaction, PASTA, attack trees, LINDDUN for privacy, abuse / misuse cases |
| Threat catalogues | Microsoft STRIDE documentation, MITRE CAPEC attack-pattern catalogue, OWASP guidance |
| Privacy method | LINDDUN (imec-DistriNet, KU Leuven): Linkability, Identifiability, Non-repudiation, Detectability, Disclosure of information, Unawareness, Non-compliance |
| Risk-centric method | PASTA (Uceda Vélez & Morana, *Risk Centric Threat Modeling*, 2015): seven stages from business objectives to residual risk |
| Facilitation tooling | Elevation of Privilege card game (Microsoft, created by Shostack), structured workshops, threat-model-as-code with pytm |
| Tooling anchors | OWASP Threat Dragon (open source), Microsoft Threat Modeling Tool, pytm (Pythonic threat modeling) |
| Audience | Architects, product and engineering leads, security engineers, privacy engineers, risk owners |
| Cadence | At design, at major change, and on a recurring review cycle proportionate to system criticality |

What threat modeling is, stated precisely:

| Question | Answer |
| --- | --- |
| Is it a document? | No. Documents are by-products. The product is a set of design and priority decisions, recorded so they can be checked later |
| Is it a vulnerability scan? | No. It reasons about design before or independent of implementation defects; scanners find instances, modeling finds classes and missing controls |
| Is it a penetration test? | No. It hypothesises attack paths; testing validates selected hypotheses. Modeling scopes testing, testing corrects modeling |
| Is it a risk assessment? | Related but narrower. It produces system-specific threats and mitigations that feed an organisational risk register; it does not by itself set enterprise risk appetite |
| Is it a one-time gate? | No. A model decays as the system changes. It is a living artefact with an owner and a review trigger |
| Does completeness mean listing every threat? | No. Completeness means systematic coverage of the modelled elements with a named method, plus an explicit list of what was left out and why |

What a finished exercise produces:

| Output | Minimum content | Consumer |
| --- | --- | --- |
| System decomposition | Data-flow diagram, trust boundaries, entry points, assets, data classification | Whole team; reviewers of later changes |
| Threat register | One row per threat: element, category, scenario, likelihood / impact reasoning, owner, mitigation, status | Engineering backlog, risk owner |
| Mitigation set | Control per accepted-to-mitigate threat, mapped to implementation work and to a verification method | Builders and testers |
| Residual-risk statement | Threats not mitigated, why, who accepted them, expiry or review trigger | Risk owner, product owner |
| Test hypotheses | Falsifiable statements routed to specialist testing skills (API, web, auth, cloud, and others as applicable) | Testers, code reviewers |
| Assumptions log | External dependencies and out-of-scope elements the model relies on | Future modelers; incident reviewers |

The four-question frame (Shostack):

| # | Question | Work it demands | Artefact |
| --- | --- | --- | --- |
| 1 | What are we working on? | Decompose the system: diagram, boundaries, assets, actors | Data-flow diagram and asset inventory |
| 2 | What can go wrong? | Enumerate threats systematically with a named method (STRIDE, LINDDUN, attack trees, PASTA analysis) | Candidate threat list |
| 3 | What are we going to do about it? | Mitigate, eliminate by redesign, transfer, or accept — per threat, with an owner | Threat register with dispositions |
| 4 | Did we do a good enough job? | Validate the diagram against reality, check mitigations were built and tested, review with stakeholders | Review record, residual-risk sign-off, follow-up date |

Skipping question 4 is the most common structural failure. Models that never get validated against the built system teach the team that modeling is theatre, and the next exercise gets less honest input.

## When to use
Use this skill when any row applies:

| Trigger | Typical scope | Expected decision |
| --- | --- | --- |
| New system, product, or major feature in design | Architecture, data flows, integrations, identity design | Design changes and required controls before build |
| New external integration, API consumer, or supplier connection | New trust-boundary crossing and data shared | Approve, condition, or redesign the integration |
| New category of data collected or processed | Data flows, stores, retention, privacy threats | Classification, minimisation, LINDDUN mitigations |
| Authentication, authorisation, or session design change | Identity flows, privilege boundaries | Design approval or required redesign |
| Deployment or network architecture change | New boundaries, exposure, admin paths | Updated model and mitigation backlog |
| Material incident or near miss | Affected flows and boundaries; threats the model missed | Model correction, new mitigations, lessons recorded |
| Pre-test scoping for a penetration test or deep review | Whole system or a high-risk slice | Prioritised test hypotheses and out-of-scope record |
| Periodic review of a critical system | Delta since last model plus full boundary check | Refreshed register, expired acceptances revisited |
| Privacy-sensitive processing design | Personal-data flows end to end | LINDDUN pass, DPIA inputs where a DPIA is separately required |
| Decommissioning or data migration | Residual stores, backups, transferred data | Safe-exit controls and retention decisions |

When NOT to use this skill — route elsewhere:

| Need | Correct route | Why |
| --- | --- | --- |
| Reviewing existing code for flaws, with STRIDE as one lens inside that review | Secure code review skill (`secure-code-review`) | Code review works from implementation; this skill works from design and covers the full methodology |
| Enterprise or ISMS risk register, appetite, treatment governance | GRC risk assessment skill (`grc-risk-assessment`) | That skill owns organisational risk criteria, registers, and framework mapping; this skill feeds it system-level threats |
| A formal privacy impact assessment required by law | Privacy engineering skill and the organisation's DPIA process | LINDDUN finds privacy threats; a DPIA is a legal-accountability artefact with its own required content |
| Hands-on validation of a specific weakness | The relevant specialist testing skill for that surface (API, web, auth, cloud, mobile, and so on) | Modeling hypothesises; testing proves or disproves |
| AppSec programme design: cadence, roles, SDLC gates at organisation scale | AppSec programme material in the governance layer of this library | This skill defines how to run an exercise and its lifecycle triggers, not how to staff and govern a programme |
| Incident response on a live compromise | Incident response process | Model after containment; do not workshop during an active incident except to support containment decisions |

A proportionality rule governs every trigger above: depth follows risk. A small internal tool gets a lightweight model — a diagram, one STRIDE pass, a short register — in under an hour. A payment, identity, health, or internet-facing multi-tenant system gets the full workflow, a PASTA-style business-impact framing, and a LINDDUN pass if it handles personal data. Claiming every system needs the maximum ceremony guarantees the ceremony gets skipped.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Threat modeling is analytical work: it reads diagrams, designs, and documentation and reasons about hypothetical attacks. It involves no probing, scanning, or exploitation, and it must never be used as cover for active testing that has not been separately authorised. Its authorisation gate is therefore about scope, stakeholders, and decision authority rather than about permission to touch a target — but the gate is still recorded, because a model built on the wrong boundary or signed off by the wrong person is worse than no model: it creates false assurance.

Record all of the following before the first workshop:

| Gate item | Record exactly | Pause if |
| --- | --- | --- |
| System under model | Name, version or design state, owning team | The system cannot be named more precisely than a product family |
| Model sponsor | Name and role of the person commissioning the exercise | No sponsor; the exercise is self-initiated with no consumer for its decisions |
| System boundary | What is inside the model, stated as components and flows | Boundary is described only as "the platform" or "everything" |
| Explicit exclusions | Components, flows, or threat classes out of scope, with rationale | Exclusions hide a known high-risk integration without rationale |
| Stakeholders required | Architect or builder, product owner, security, privacy where personal data is in scope, operations | Nobody who can change the design is involved — findings will have no path to action |
| Decision authority | Who may accept residual risk for this system, and up to what level | Acceptance authority is undefined; register rows will stall undecided |
| Inputs relied on | Diagram sources, architecture documents, code or config access if any, with dates | Inputs are undated slideware known to diverge from the built system |
| Data handling | Whether real personal data, credentials, or production samples appear in workshop material | Real secrets or bulk personal data would be copied into modelling artefacts |
| Distribution | Who receives the register and residual-risk statement | Register would go to parties with no need, including external parties by default |
| Review trigger | Date or change event that forces the model to be revisited | No trigger recorded — the model will silently expire |

Scope discipline rules:

| Rule | Practice |
| --- | --- |
| The boundary is the model | Every element outside the boundary is an external entity or an assumption; never model half of a dependency |
| Trust boundaries follow control, not diagrams of convenience | A boundary exists where the controlling party, privilege level, or data sensitivity changes — not where a slide happened to draw a box |
| Admin and operational paths are in scope by default | Support access, CI/CD, logging, and backup flows are frequent attack paths and frequent omissions |
| Third parties appear explicitly | Each supplier or external service is an external entity with named data shared and named assumptions |
| Hypotheticals stay labelled | Threats reasoned from design intent are marked as design-stage; threats confirmed in the built system are marked as observed |
| No active validation under this gate | Any step that would probe a live system needs its own authorisation under the relevant testing skill |

Stop conditions — halt and escalate if:

| Condition | Action |
| --- | --- |
| Workshop material contains live credentials or production personal data | Remove the material, notify the sponsor, record the handling failure |
| Stakeholders ask for a threat to be deleted because it is uncomfortable, without a technical basis | Keep the row, record the disagreement, escalate to the decision authority |
| The diagram is discovered to misrepresent the built system in a security-relevant way | Pause enumeration; fix the decomposition first — threats derived from a false diagram are noise |
| The exercise is asked to certify the system as "secure" | Refuse the framing: the output is a register and decisions, not a security guarantee |

## Workflow

```mermaid
flowchart TD
    A["1 · Frame the exercise"] --> B["2 · Decompose the system"] --> C["3 · Identify assets and security objectives"] --> D["4 · Enumerate threats systematically"] --> E["5 · Analyse and document each threat"] --> F["6 · Prioritise honestly"] --> G["7 · Decide mitigations and dispositions"] --> H["8 · Validate the model and the mitigations"] --> I["9 · Sign off residual risk and hand over"]
```
Nine phases. Each phase lists its core actions and its exit artefact. Phases 1–3 answer "what are we building", Phases 4–5 answer "what can go wrong", Phases 6–7 answer "what are we doing about it", and Phases 8–9 answer "did we do a good job".

### Phase 1 — Frame the exercise
1. Complete the authorisation and scope record above.
2. Name the decision the model must support: launch, redesign, integration approval, test scoping, or periodic assurance.
3. Select method depth: lightweight STRIDE pass, full STRIDE plus attack trees, PASTA for business-critical systems, LINDDUN added whenever personal data is processed.
4. Schedule participants per the facilitation guidance in Techniques; confirm the decision authority will attend or review within an agreed window.
5. Collect inputs: current architecture material, data inventory, identity design, deployment topology, prior incident and test findings.
6. Exit artefact: framing note with scope, methods, participants, decision, and review trigger.

### Phase 2 — Decompose the system
1. Draw the data-flow diagram (DFD) using the element set in Techniques: external entities, processes, data stores, data flows.
2. Draw every trust boundary and label what changes across it: identity, privilege, sensitivity, or controlling party.
3. Number every element so threats, register rows, and tests can reference stable IDs (for example P-01, DS-02, F-07).
4. List entry points and exit points per boundary crossing.
5. Inventory assets and classify the data each flow and store carries (see Techniques for classification guidance).
6. Validate the diagram with a builder who did not draw it; walk one real user journey and one admin journey through it end to end.
7. Exit artefact: versioned DFD with numbered elements, boundary list, entry-point list, and asset / data inventory.

### Phase 3 — Identify assets and security objectives
1. For each asset, state what protection it needs in plain terms: confidentiality, integrity, availability, authenticity, accountability, or privacy properties.
2. Rank assets by harm if compromised; the ranking drives prioritisation in Phase 6, not intuition in the workshop.
3. Record regulatory or contractual duties attached to specific data classes where known; route legal interpretation to qualified counsel, not the workshop.
4. Exit artefact: asset table with owner, classification, and protection objectives.

### Phase 4 — Enumerate threats systematically
1. Run STRIDE per element over the numbered DFD (see Deep dive: STRIDE) and record every credible threat as a scenario sentence, not a category label.
2. Run STRIDE-per-interaction on the highest-risk boundary crossings where per-element coverage feels thin.
3. Add a LINDDUN pass for personal-data flows (see Deep dive: LINDDUN).
4. Build attack trees for the top asset-compromise goals identified so far (see Deep dive: attack trees).
5. Derive abuse cases and misuse cases from the product's own user stories and business rules (see Techniques).
6. Cross-check candidate threats against CAPEC patterns for the relevant surfaces so known attack patterns are not missed by workshop imagination alone.
7. Discard threats with no plausible path through the modelled system; record why each discarded threat was discarded.
8. Exit artefact: candidate threat list, each row tied to a DFD element ID and written as actor + action + element + outcome.

### Phase 5 — Analyse and document each threat
1. For each candidate threat, record the preconditions, the assumed attacker capability, and the existing controls already in the design.
2. Write the threat as a testable statement: a tester or reviewer must be able to prove or disprove it later.
3. Note affected assets and the harm form: financial, operational, safety, privacy, legal, or reputational.
4. Merge true duplicates; keep distinct preconditions as distinct rows even when the outcome is the same.
5. Exit artefact: documented threat list with preconditions, existing controls, and harm forms.

### Phase 6 — Prioritise honestly
1. Apply the prioritisation approach in Techniques: bug-bar first where one exists, otherwise careful likelihood × impact reasoning with written anchors.
2. Record the reasoning per threat, not just the resulting label.
3. Order the register; break ties toward higher impact and toward threats affecting the highest-ranked assets.
4. Flag threats whose rating depends on an unverified assumption; the assumption becomes a validation task in Phase 8.
5. Exit artefact: prioritised threat register draft.

### Phase 7 — Decide mitigations and dispositions
1. For each threat, choose a disposition: mitigate, eliminate by redesign, transfer or share, accept, or defer with a dated decision.
2. Prefer elimination and redesign over bolt-on controls where the design is still fluid; record why when a weaker option is chosen.
3. Assign every mitigation an owner and a due date or milestone; ownerless mitigations are deleted or escalated, never left as decoration.
4. Map each mitigation to how it will be verified: code review, specialist test, configuration check, or operational evidence (see Defence notes).
5. Route testable threats to the relevant specialist testing skills at routing level; the model does not itself perform the tests.
6. Exit artefact: threat register with dispositions, owners, dates, and verification methods.

### Phase 8 — Validate the model and the mitigations
1. Re-walk the built or building system against the DFD; correct every divergence and re-run enumeration on changed elements only.
2. Confirm each mitigation marked complete has verification evidence, not just a closed ticket.
3. Check abuse cases against the implemented business rules; add threats the implementation introduced.
4. Record validation method and date on the register.
5. Exit artefact: validated register and updated DFD, both versioned together.

### Phase 9 — Sign off residual risk and hand over
1. List every accepted, deferred, and unmitigated threat in one residual-risk statement.
2. Obtain sign-off from the decision authority recorded in Phase 1, with an expiry or review trigger per acceptance.
3. Hand the register, DFD, assumptions log, and test hypotheses to their ongoing owners.
4. Set the next review trigger: date, release milestone, or change class that reopens the model.
5. Exit artefact: signed residual-risk statement and handover record.

## Techniques
Reference material applied inside the workflow phases. Read the deep dives for STRIDE, PASTA, attack trees, and LINDDUN in full; this section covers decomposition, scoring, abuse cases, and facilitation.

### System decomposition — the DFD element set
The DFD uses four element types, inherited from structured analysis and standardised for threat modeling in Microsoft's practice and Shostack's text:

| Element | Meaning | Typical examples | Diagram convention |
| --- | --- | --- | --- |
| External entity | Person, system, or organisation outside the modelled boundary that sends or receives data | Customer, administrator, identity provider, payment processor, supplier API | Rectangle |
| Process | Code or a procedure that transforms, routes, or decides on data | Web application, API service, background job, CI pipeline step, human approval step | Circle or rounded rectangle |
| Data store | Data at rest in any form | Database, file store, queue, cache, log store, backup set, configuration store | Open rectangle or parallel lines |
| Data flow | Data in motion between two elements, labelled with what actually moves | HTTPS request with session cookie, SQL query, message-queue event, file export | Labelled arrow |

Decomposition rules that keep the diagram honest:

| Rule | Detail |
| --- | --- |
| One diagram level at a time | Start with a context diagram (system as one process), then decompose the highest-risk processes one level down; do not mix levels on one page |
| Label flows with data, not protocols alone | "POST /orders with bearer token and card token reference" supports analysis; "HTTPS" alone does not |
| Draw the flows nobody demos | Password reset, account recovery, support impersonation, data export, deletion, backup restore, and admin override flows carry disproportionate threat density |
| Queues and caches are stores | Anything that retains data is a data store with its own threats, including message queues, search indexes, and CDN caches |
| Humans can be processes | A manual approval or review step transforms data and can be spoofed, tampered with, or socially engineered; model it when it is a control |
| Every arrow crosses or respects a boundary deliberately | If a flow crosses a boundary, the crossing is an entry point and gets enumerated; if it should not cross, the diagram must not show it crossing |

### Trust boundaries
A trust boundary marks where trust assumptions change. Everything on one side is treated as sharing a trust level; everything crossing the line must be authenticated, authorised, validated, or otherwise justified.

| Boundary type | Example | What must happen at the crossing |
| --- | --- | --- |
| Network exposure | Internet to application tier | Authentication, transport protection, input validation, rate control proportionate to exposure |
| Privilege | Authenticated user to administrator function | Authorisation check per request, step-up authentication where warranted, audit logging |
| Identity provider | Application to external identity provider | Federation validation, token audience and issuer checks, account-linking rules |
| Tenant | One customer's data and functions to another's | Per-tenant authorisation and data isolation enforced server-side |
| Code and data | Data store content rendered or executed by a process | Output encoding, parameterisation, content treated as untrusted until validated |
| Build and deploy | Developer environment to CI/CD to production | Signed artefacts, protected branches, separation of duties on promotion |
| Physical / operational | Office or support tooling to production data | Device and operator authentication, session recording or logging proportionate to access |
| Third party | System to supplier service | Contract-scoped data sharing, credential scoping, egress review |

Boundary mistakes to challenge in review: boundaries drawn around network segments while the real privilege change happens inside one segment; boundaries that exist on the diagram but have no enforcing component; and a single "trusted internal network" region containing both low-privilege services and crown-jewel stores.

### Entry points and exit points
Enumerate entry points per boundary, because threats attach to crossings, not to boxes in the abstract:

| Entry-point class | Examples to enumerate |
| --- | --- |
| User-facing | Login, registration, password reset, file upload, search, public API endpoints, webhooks received |
| Partner-facing | Supplier callbacks, federation endpoints, data-import feeds, support access |
| Operational | Admin consoles, deployment endpoints, feature-flag changes, database administration paths |
| Machine | Message consumers, scheduled jobs reading external data, email or document ingestion |
| Physical and removable media | Where in scope: device ports, media import, on-site maintenance access |

Exit points matter for disclosure and repudiation analysis: exports, reports, emails sent, logs shipped, backups taken off-site, and data returned in API responses beyond what the caller needs.

### Assets and data classification
Model assets before threats; a threat without a harmed asset is a technique looking for a reason to care.

| Asset class | Examples | Typical protection objectives |
| --- | --- | --- |
| Credentials and keys | Password hashes, session tokens, API keys, signing keys, encryption keys | Confidentiality, integrity, controlled use |
| Identity data | Accounts, roles, entitlements, authentication factors | Integrity, confidentiality, accountability |
| Personal data | Contact details, identifiers, behavioural records, special-category data where present | Confidentiality, privacy properties per LINDDUN, retention limits |
| Financial data | Payment references, balances, transaction records | Integrity first, then confidentiality and availability |
| Business data | Pricing, contracts, product plans, source code | Confidentiality, integrity |
| Operational data | Logs, metrics, audit trails, backups | Integrity and availability; logs also need confidentiality |
| Availability itself | The service as an asset for denial-of-service analysis | Availability, graceful degradation |
| Reputation and trust | Brand, customer confidence | Harmed indirectly through the classes above; name the mechanism, do not score it vaguely |

Use the organisation's existing data-classification scheme where one exists (commonly Public / Internal / Confidential / Restricted or an equivalent). Where none exists, adopt a minimal four-tier scheme for the exercise, record it in the framing note, and hand the gap itself to the GRC risk assessment process as a finding. Never invent classification labels per workshop; inconsistent labels make registers incomparable across systems.

Classification drives concrete modelling questions per tier: where may this data flow, where may it be stored, how long may it be retained, who may access it, and what must be logged. A flow carrying a higher tier than its destination store is authorised for is a threat candidate on sight.

### Scoring and prioritisation — honesty rules
Prioritisation exists to order work, not to manufacture precision. Three approaches are legitimate in this skill; mixing them silently is not.

| Approach | What it is | Strength | Limit |
| --- | --- | --- | --- |
| Bug-bar | A pre-agreed severity threshold defining what must be fixed before release, by threat class and exposure (Microsoft SDL practice) | Fast, consistent, decision-ready; no per-threat scoring debate | Requires the bar to be written before the exercise and owned by the decision authority |
| Qualitative likelihood × impact | Rated likelihood and impact against written anchors, combined by matrix lookup | Communicable, comparable within one register | Ordinal labels are not numbers; see cautions below |
| DREAD | Microsoft's older scoring mnemonic: Damage, Reproducibility, Exploitability, Affected users, Discoverability, each scored and averaged | Historically useful as a discussion prompt | Retired from Microsoft's own recommended practice; averaging hides disagreement and Discoverability rewards obscurity — see the critique below |

DREAD — known weaknesses, stated plainly:

| Weakness | Detail |
| --- | --- |
| Subjective inputs, precise-looking output | Five guessed 0–10 scores averaged to a decimal imply a measurement nobody made |
| Discoverability is perverse | Scoring a threat lower because it is hard to find assumes attackers will not find it; obscurity is not a control |
| Averaging erases the signal | A catastrophic-but-narrow threat and a moderate-but-broad threat can average to the same number while demanding opposite responses |
| No calibration anchor | Without written anchors, two raters routinely differ by several points on the same threat |
| Organisational status | Microsoft moved away from DREAD toward bug-bar and qualitative approaches; presenting DREAD scores as current Microsoft practice is outdated |

If a team insists on DREAD for continuity with an old register, record the five sub-scores and the raters' disagreements alongside the average, and never use the average alone to defer a high-damage threat.

Risk as likelihood × impact, done carefully:

| Rule | Practice |
| --- | --- |
| Define anchors before scoring | Likelihood anchors name frequency or attacker conditions ("expected to be attempted routinely against internet-facing systems"); impact anchors name harm forms per asset class |
| Score the scenario, not the category | "Tampering with the order total in transit" can be scored; "Tampering" cannot |
| Separate likelihood of attempt from likelihood of success | A routinely attempted attack with strong controls differs from a rarely attempted attack with none; record both factors in the reasoning |
| State the time horizon | "Within 12 months of operation" or another explicit horizon; likelihood without a horizon is meaningless |
| Use credible worst-case impact, not worst imaginable | Impact is the harm if the threat succeeds through the modelled path, bounded by what the path can actually reach |
| Record uncertainty | Low-confidence ratings are flagged; a flagged rating creates a validation task, not a quiet downgrade |
| Never multiply ordinal labels and present the product as a quantity | Use a matrix lookup for the combined level; if leadership needs quantities, that is a FAIR-style quantitative assessment under the GRC risk assessment skill, not arithmetic on labels |
| Break ties by impact, then by asset rank | Pre-agree the tie-break so ordering disputes end |

Bug-bar construction (adapt thresholds to the system; the structure is the point):

| Severity tier | Illustrative bar content | Release consequence |
| --- | --- | --- |
| Must fix before release | Spoofing of an administrator or cross-tenant authorisation bypass on an internet-facing flow; tampering with financial records without detection | Release blocked until mitigated or formally accepted at the highest authority |
| Fix in current cycle | Authenticated-user privilege escalation within a tenant; sensitive-data disclosure to other authenticated users | Scheduled before or immediately after release with a dated commitment |
| Backlog | Disclosure of non-sensitive metadata; denial of service requiring sustained attacker resources against a degradable function | Tracked in the register with review at next model refresh |
| Accept with record | Threats requiring physical access outside the modelled threat profile, with compensating operational controls | Signed acceptance with expiry |

### Abuse cases and misuse cases
Use cases describe what legitimate users do. Abuse cases describe what an attacker does with the same features; misuse cases describe legitimate functionality used in ways that harm the system, other users, or third parties — including by insiders and by careless users. Deriving them from the product's own stories catches business-logic threats that STRIDE per element routinely underweights.

Derivation method:

| Step | Action |
| --- | --- |
| 1 | Take each user story or business rule and invert it: who benefits from breaking this rule, bypassing this limit, or reusing this flow out of order? |
| 2 | Vary the actor: unauthenticated outsider, authenticated low-privilege user, privileged insider, compromised account, automated bot operator, abusive legitimate customer |
| 3 | Vary the dimension: quantity (limits, quotas, rate), sequence (steps skipped or replayed), identity (another user's objects), time (expired offers, race windows), and value (negative, zero, or overflow amounts) |
| 4 | Write each surviving abuse case as a scenario with preconditions and the business harm, then link it to the DFD elements it traverses |
| 5 | For each abuse case, name the control class that defeats it: server-side rule enforcement, per-object authorisation, idempotency, reconciliation, anomaly detection, or human review |

Illustrative abuse-case patterns (adapt to the system; these are shapes, not a checklist to copy):

| Feature | Abuse / misuse case shape |
| --- | --- |
| Discount or voucher | Stacking, replay, or transferring a single-use benefit; generating benefits through a refund or cancellation path |
| File upload | Uploading content that harms other users or the platform when stored, transformed, or served |
| Password reset | Using recovery to take over an account whose primary authentication is strong |
| Invitation or referral | Farming invitations for value, or using invitations to enumerate accounts |
| Export or report | Extracting other users' data by manipulating report parameters or scope |
| Free tier or trial | Industrial-scale account creation to consume the free resource or to gain disposable identities |
| Support tooling | A support flow that lets an operator view or change more than the support task requires |

### Facilitation and process
Who attends, and why each seat exists:

| Seat | Contribution | Failure if absent |
| --- | --- | --- |
| Facilitator (security) | Runs the method, enforces systematic coverage, records dissent | Workshop becomes an unstructured brainstorm dominated by the loudest voice |
| Architect or senior builder | Owns the diagram's truth and can commit to design changes | Diagram diverges from reality; mitigations are unbuildable |
| Product owner | Owns business rules, abuse-case realism, and disposition trade-offs | Business-logic threats missed; mitigations deprioritised silently |
| Decision authority / risk owner | Accepts residual risk or escalates it | Register ends undecided |
| Privacy engineer or DPO delegate | Required when personal data is in scope; owns the LINDDUN pass quality | Privacy threats reduced to a confidentiality afterthought |
| Operations / SRE | Owns logging, availability, admin-path and recovery realism | Operational attack paths and detection gaps missed |
| Tester or reviewer | Converts threats into test hypotheses live | Model and test plan drift apart |

Workshop discipline:

| Practice | Detail |
| --- | --- |
| Diagram first, threats second | Never enumerate threats against a system the room has not agreed it is modelling; fix the DFD on the wall before opening STRIDE |
| Silent generation before discussion | For per-element passes, have participants note threats silently, then cluster — reduces anchoring on the first speaker |
| One element at a time | Finish an element's categories before moving on; jumping around destroys coverage confidence |
| Park implementation debates | Record the threat; mitigation design gets its own time in Phase 7. Arguing the fix during enumeration suppresses threat reporting |
| Record rejected threats | A threat the room considered and rejected, with its reason, is valuable evidence of coverage; an unconsidered threat is a gap |
| Timebox by risk | Spend time in proportion to asset rank and boundary exposure, not evenly across the diagram |
| End with owners | No session closes without dispositions drafted and owners named for the top threats |

Cadence and lifecycle placement:

| Placement | Practice |
| --- | --- |
| Design stage | Full model for new systems; lightweight model per major feature. Design stage is where elimination by redesign is still cheap |
| Sprint or change level | Delta model for changes that add a boundary crossing, a data class, an integration, or a privilege change; no model needed for changes that touch none of these |
| Pre-release | Validation pass (Phase 8) against the built system for high-criticality systems |
| Periodic | Scheduled refresh proportionate to criticality and rate of change; expired acceptances force the review |
| Event-driven | Incident, near miss, new threat intelligence affecting the system's surfaces, or supplier change reopens the relevant slice |
| Programme level | How modeling cadence, gates, and staffing are governed across an organisation belongs to the AppSec programme layer; this skill supplies the per-system method that such a programme schedules |

### Delta modeling: keeping the model alive between workshops

Full re-modeling on every change guarantees modeling stops. Delta
modeling reopens only the affected slice, triggered by change class:

| Change class | Delta required |
|---|---|
| New trust-boundary crossing, integration, or supplier | Enumerate the new crossing per interaction; update assumptions log |
| New data class, purpose, or retention period | Re-run asset classification and the LINDDUN pass for affected flows |
| Identity, privilege, or tenancy model change | Re-run Spoofing and Elevation rows for every affected element |
| Deployment or network topology change | Re-validate boundaries against the new topology; check admin paths |
| Incident, near miss, or relevant threat intelligence | Add the observed path as a register row; ask which rows it invalidates |
| Mitigation removed, weakened, or replaced | Reopen every threat that mitigation dispositioned |
| Acceptance expiry reached | Re-decide with current exposure; silent renewal is prohibited |

Delta procedure: mark changed elements on the DFD, re-run enumeration
only there, diff the register (new, changed, retired rows), and record
the delta as a dated entry so the model's history stays auditable.

### Assumptions log and validation

Every model rests on assumptions; unrecorded ones become false
assurance. Keep them as first-class rows:

| Field | Content |
|---|---|
| Assumption | Stated so it can be false: "the identity provider enforces MFA for administrators" |
| Relied on by | Register rows whose rating depends on it |
| Evidence | Configuration, contract clause, or test result, with date |
| Owner | Who re-verifies it |
| Expiry or trigger | When it must be checked again |

An assumption with no evidence and no expiry is a hope. Phase 8 turns
each load-bearing assumption into a validation task; Phase 9 sign-off
lists assumptions still unverified as part of residual risk.

### Detection and response mapping

Mitigations prevent; detection bounds the damage when prevention
fails. For each high-priority threat, record the detection that would
reveal it, mapped where useful to MITRE ATT&CK technique names so the
security operations team can build or confirm coverage:

| Register field | Content |
|---|---|
| Observable | The log, metric, or event the attack would produce |
| Source | Which component emits it, and whether the attacker can suppress it |
| Alert or hunt | Who is notified, or which hunt query covers it |
| Response | The first containment action and its owner |

A threat with prevention but no observable is accepted blindness;
record it as such rather than implying coverage. Conversely, a
detection with no response owner is telemetry, not a control.

### Register quality gate (scriptable)

The register is data; check it mechanically before sign-off. The
validator below is complete and runnable as-is against rows exported
as dictionaries:

```python
def validate_register(rows):
    """Return a list of register defects; empty means the gate passes.

    Each row needs id, element, scenario, owner, disposition and
    verification. Accepted risks additionally need an expiry, so no
    acceptance can silently become permanent.
    """
    errors = []
    for row in rows:
        for field in ("id", "element", "scenario", "owner",
                      "disposition", "verification"):
            if not row.get(field):
                errors.append(f"{row.get('id', '?')}: missing {field}")
        if row.get("disposition") == "accept" and not row.get("expiry"):
            errors.append(f"{row.get('id', '?')}: accept without expiry")
    return errors
```

Run it in the same pipeline that versions the model; a failing gate
blocks sign-off the way a failing test blocks a release. The gate
checks form, never truth: a complete row can still be wrong, which is
what Phase 8 validation exists to catch.

### Model quality metrics that do not lie

| Metric | Honest reading |
|---|---|
| Register rows by disposition and age | Aging mitigations and expiring acceptances are the actionable signal |
| Threats found after release that the model missed | Each one is a model defect; trend it, do not hide it |
| Mitigations verified with evidence versus closed on ticket state | The gap is unproven assurance |
| Delta models per boundary-changing release | Coverage of change, not workshop count |
| Assumptions past expiry | Direct measure of decaying assurance |

Avoid counting workshops held, diagrams drawn, or threats listed as
success; all three rise when modeling gets worse as easily as when it
gets better.

## Deep dive: STRIDE
STRIDE is Microsoft's threat-classification mnemonic, developed in the late 1990s (associated with Loren Kohnfelder and Praerit Garg) and documented in Microsoft's threat modeling guidance. It classifies threats by the security property they violate, which is what makes per-element enumeration systematic instead of imaginative.

| Letter | Threat | Property violated | Core question |
| --- | --- | --- | --- |
| S | Spoofing | Authentication | Can an attacker pretend to be a user, a process, or a system they are not? |
| T | Tampering | Integrity | Can data be altered in transit, at rest, or in process without authorisation or detection? |
| R | Repudiation | Non-repudiation / accountability | Can an actor deny an action because logging or proof is insufficient? |
| I | Information disclosure | Confidentiality | Can data reach a party not authorised for it, directly or by inference? |
| D | Denial of service | Availability | Can a legitimate function be made unavailable or unusably degraded? |
| E | Elevation of privilege | Authorisation | Can a lower-privilege actor gain higher-privilege capability? |

### STRIDE per element
Not every category applies meaningfully to every element type. The per-element tables below follow Microsoft's documented applicability and give the working questions and example mitigations per cell. An "—" means the category is not applied to that element type in the standard method; threats of that shape are analysed on the interacting elements instead.

Processes (services, applications, jobs, human steps) — all six categories apply:

| Category | Working questions for a process | Example mitigation directions |
| --- | --- | --- |
| Spoofing | Can a caller impersonate a legitimate caller or the process's own identity be impersonated to callers? Are service identities authenticated mutually? | Mutual authentication, workload identity, signed requests, channel binding |
| Tampering | Can inputs, configuration, code, or in-memory state be altered? Can the process be made to act on attacker-controlled data as if trusted? | Input validation, signed code and configuration, integrity checks, least-privilege execution identity |
| Repudiation | Does the process log security-relevant actions with actor, time, and outcome, protected from the actor it logs? | Append-only or shipped-off-box audit logging, synchronised time, log integrity protection |
| Information disclosure | Does the process leak data through responses, errors, logs, timing, or side channels? Does it return more than the caller needs? | Response minimisation, generic external errors with detailed internal logging, constant-shape responses where warranted |
| Denial of service | Can expensive operations be triggered cheaply or repeatedly? Are quotas, timeouts, and queue bounds enforced? | Rate limits, quotas, timeouts, bulkheads, graceful degradation |
| Elevation of privilege | Can the process be induced to act with its own (higher) privilege on an attacker's behalf — confused-deputy shapes, injection into privileged operations? | Per-request authorisation, privilege separation, sandboxing, dropping privileges, parameterised interfaces |

Data stores — Tampering, Repudiation (where the store is a log), Information disclosure, and Denial of service apply; Spoofing and Elevation of privilege are analysed on the processes that access the store:

| Category | Working questions for a data store | Example mitigation directions |
| --- | --- | --- |
| Spoofing | — (analyse on accessing processes and their authentication to the store) | — |
| Tampering | Can stored data be altered directly, bypassing the owning process — via weak store permissions, backup manipulation, or direct network access? | Store-level access control, integrity checks or signing on critical records, backup integrity and access control |
| Repudiation | If this store is the audit trail: can entries be altered, deleted, or never written? Who can touch the trail? | Write-once or append-only configuration, separation between application and log administration, external log shipping |
| Information disclosure | Can data be read by parties or processes beyond its classification — including via backups, replicas, search indexes, and exports? | Encryption at rest with managed keys, per-tier access control, backup and replica governance, export controls |
| Denial of service | Can the store be filled, locked, corrupted, or exhausted (connections, storage, IOPS) to deny the system? | Quotas, capacity alerts, retention enforcement, connection limits, tested restore |
| Elevation of privilege | — (analyse on accessing processes; store permissions that grant a low-privilege process broad data access surface here as a Tampering / Disclosure enabler and are recorded as such) | — |

Data flows — Tampering, Information disclosure, and Denial of service apply; Spoofing, Repudiation, and Elevation of privilege are analysed on the endpoints and the crossing:

| Category | Working questions for a data flow | Example mitigation directions |
| --- | --- | --- |
| Spoofing | — (analyse on the endpoints: is each endpoint authenticated to the other?) | — |
| Tampering | Can data be altered, replayed, reordered, or injected in transit? Is integrity protected end to end or only hop by hop? | Transport integrity (TLS or equivalent), message signing where hops are untrusted, idempotency and replay protection, sequence or nonce checks |
| Repudiation | — (analyse on the sending and receiving processes and their logging) | — |
| Information disclosure | Can the flow be observed by unauthorised parties — in transit, at intermediaries, in queues, or in flow metadata? Does the flow carry more data than the destination needs? | Transport encryption, payload minimisation, private network paths where appropriate, metadata awareness for sensitive flows |
| Denial of service | Can the flow be flooded, blocked, or exhausted (bandwidth, queue depth, connection pools)? | Rate shaping, queue bounds with back-pressure, redundant paths for critical flows |
| Elevation of privilege | — (analyse on the receiving process and the authorisation it performs on arrival) | — |

External entities — Spoofing and Repudiation apply; the remaining categories are analysed on the system's own elements that interact with the entity:

| Category | Working questions for an external entity | Example mitigation directions |
| --- | --- | --- |
| Spoofing | Can an attacker impersonate this entity to the system — a user, a partner system, the identity provider? How strong is the proof the system demands? | Authentication strength proportionate to privilege, federation validation, callback authentication and signing |
| Tampering | — (analyse on the flows from the entity and the receiving processes) | — |
| Repudiation | Can this entity deny requests, approvals, or submissions it made? Does the system keep proof it controls? | Signed submissions where warranted, server-side audit records of entity actions, receipts |
| Information disclosure | — (analyse on the flows to the entity: does the system disclose only what this entity is authorised to receive?) | — |
| Denial of service | — (analyse on the receiving processes and flows; an entity flooding the system is a process / flow availability threat) | — |
| Elevation of privilege | — (analyse on the receiving processes and their authorisation of the entity's requests) | — |

Per-element working rules:

| Rule | Detail |
| --- | --- |
| Work element by element, category by category | The table structure is the coverage guarantee; free-form brainstorming has none |
| Write scenarios, not letters | A register row reading "T — database" is useless; "Attacker with read-only reporting access alters the balances table directly because the store accepts connections from the reporting network" is a threat |
| Existing controls do not erase the row | Record the threat and the control; the control informs likelihood and disposition, not existence |
| Cross-element threats get a primary home | Assign the row to the element where the mitigation belongs, and cross-reference the others |
| Stop at credible | A threat requiring three independent control failures plus physical access, for a low-value asset, is recorded briefly and deprioritised — not debated for an hour |

### STRIDE-per-interaction
STRIDE-per-interaction (Shostack's variant) analyses each interaction — a flow together with its source, destination, and boundary crossing — against the categories relevant to that interaction as a whole, instead of element by element. It suits teams whose per-element passes produce fragmented rows for what is really one end-to-end attack shape, and it pairs well with use-case-driven workshops.

| Aspect | Per element | Per interaction |
| --- | --- | --- |
| Unit of analysis | Each DFD element against its applicable categories | Each source → flow → destination interaction, including its boundary crossing |
| Coverage argument | Mechanical completeness over elements | Completeness over the interactions the team enumerates — depends on enumerating them all |
| Typical strength | Finds store- and process-local threats (backup tampering, log repudiation) | Finds end-to-end shapes (spoofed partner callback accepted by a trusting process) |
| Typical blind spot | End-to-end chains split across rows | Stores and processes with no interesting interaction in the session get skipped |
| Best use | Default method; required for high-criticality systems | Supplement for integration-heavy systems, or the primary method for small systems with disciplined interaction lists |

The two combine safely: run per element as the baseline, then run per interaction over the highest-risk boundary crossings and compare. Disagreements between the two passes are findings about the model, not embarrassments.

### Elevation of Privilege — the game as facilitation tooling
Elevation of Privilege (EoP) is a card game created by Adam Shostack at Microsoft, released under a Creative Commons licence, that turns STRIDE enumeration into a structured, competitive workshop. The deck maps suits to STRIDE categories (with an additional Elevation of Privilege suit structure in the original design), each card naming a concrete threat prompt; players play cards against elements of the diagram on the table, and a played threat that the room accepts is recorded.

| Aspect | Working detail |
| --- | --- |
| What it solves | Silent or dominated workshops; junior participants who will not volunteer threats in open discussion; teams new to STRIDE who need concrete prompts instead of abstract categories |
| How a round runs | Deal cards; a player plays a card matching an element in the diagram and states the threat scenario aloud; the room accepts, refines, or rejects it with a reason; accepted threats are recorded against the element ID; play passes; scoring rewards the highest applicable card per element and the last threat found per category |
| What it does not solve | Prioritisation, mitigation design, or diagram truth. The game enumerates; Phases 6–7 still have to happen, and a wrong diagram yields a well-facilitated wrong model |
| Variants and relatives | The original deck is freely available from Microsoft / Shostack's site; community and commercial variants exist, including privacy-oriented play derived from LINDDUN concepts — verify the licence and provenance of any deck before organisational use |
| Facilitator cautions | Keep the scenario-writing rule: a played card becomes a register candidate only when stated as a scenario against a numbered element. Log rejected plays with reasons, as in any workshop |

## Deep dive: PASTA
PASTA (Process for Attack Simulation and Threat Analysis), developed by Tony Uceda Vélez and Marco M. Morana and set out in *Risk Centric Threat Modeling: Process for Attack Simulation and Threat Analysis* (Wiley, 2015), is the risk-centric counterpart to STRIDE's design-centric enumeration. Where STRIDE starts from the diagram, PASTA starts from business objectives and impact, and ends with a residual-risk decision — which makes it the right frame when the model's consumer is a business decision, not only an engineering backlog. Its seven stages:

| Stage | Name | Core work | Output |
| --- | --- | --- | --- |
| 1 | Define objectives | Identify business objectives for the system, security and compliance requirements attached to them, and business impact if objectives fail. Gather artefacts: business impact analysis, prior assessments, requirements | Objectives and impact statement that later stages must trace back to |
| 2 | Define the technical scope | Decompose the technical environment: components, services, infrastructure, dependencies, boundaries — the PASTA analogue of DFD decomposition, typically broader (network and platform included) | Technical scope and dependency inventory |
| 3 | Application decomposition and analysis | Analyse the application itself: DFDs, use cases, actors, assets, entry points, existing controls and how they are actually implemented | Decomposition with controls mapped to flows |
| 4 | Threat analysis | Analyse the threat landscape for this system: threat intelligence, sector reporting, incident data, and probable threat agents with capability and motive relevant to the business objectives from Stage 1 | Threat-agent profiles and prioritised threat scenarios grounded in evidence, not imagination alone |
| 5 | Vulnerability and weakness analysis | Identify vulnerabilities and design weaknesses attached to the scenarios: scan and test results where available, known weakness classes, control gaps found in Stage 3 | Scenario-to-vulnerability mapping |
| 6 | Attack modeling and simulation | Build attack trees and attack simulations for the surviving scenarios; determine which attack paths are feasible and what they reach | Attack models with feasible paths and reached assets |
| 7 | Risk and impact analysis | Analyse risk per scenario against the Stage 1 business impact, decide countermeasures, and state residual risk for business sign-off | Risk-ranked countermeasure plan and residual-risk statement |

Honest working notes on PASTA:

| Point | Detail |
| --- | --- |
| Cost | PASTA is heavy. Stages 4–6 demand threat intelligence, vulnerability data, and analyst time that a small team may not have. Run it fully for business-critical systems; run a compressed form (Stages 1–3 and 7 with STRIDE supplying Stages 4–6 inputs) for the rest, and say which form was run |
| Distinctive value | The Stage 1 → Stage 7 trace: every countermeasure justifies itself against a business objective and a quantified or qualified business impact. STRIDE-only exercises routinely lose this trace |
| Threat-agent discipline | Stage 4 forces the question "which agents plausibly target this, with what capability" — the corrective to modelling nation-state attacks against a low-value internal tool, and to modelling only vandals against a payment system |
| Overlap honesty | Stages 2–3 duplicate decomposition work any good STRIDE exercise already does. Do not run two decompositions; run one and feed both methods |
| Evidence standard | PASTA claims risk-centric rigour; honour it by dating and sourcing threat intelligence and by separating observed vulnerabilities from hypothesised weaknesses in Stage 5 |

## Deep dive: attack trees
Attack trees, formalised by Bruce Schneier (1999, building on earlier fault-tree and threat-logic work), model how an attacker reaches a goal by refining the goal into sub-goals and alternative paths. They complement STRIDE: STRIDE enumerates broadly across a system; an attack tree drills deeply into one high-value goal.

Construction method:

| Step | Action |
| --- | --- |
| 1 | State the root goal as the attacker achieving a concrete harm against a named asset ("obtain another customer's order history", not "break the API") |
| 2 | Refine: list the distinct ways the goal could be achieved; connect alternatives with OR (any one suffices) |
| 3 | Refine each way into its required steps; connect jointly required steps with AND (all must succeed) |
| 4 | Continue until leaves are concrete attacker actions a tester could attempt or a control could block |
| 5 | Annotate leaves (see below), then compute path properties bottom-up: cheapest path, easiest path, lowest-skill path |
| 6 | Decide mitigations by cutting high-value paths: a control placed high in the tree prunes every path beneath it; record which paths each mitigation cuts |
| 7 | Hand surviving feasible paths to the register as threats (or link them to existing rows) and to testers as hypotheses |

Node semantics and annotation:

| Construct | Meaning | Working rule |
| --- | --- | --- |
| OR node | Any child achieving the sub-goal suffices | Attacker chooses the weakest child; defence must address all plausible children or accept the residual |
| AND node | All children are required | Defence needs to break only one child reliably; attackers need every step to work |
| Leaf annotation — cost | Estimated attacker cost (money, time, access) in ranges | Use ranges and label estimates as estimates; false precision corrupts path comparison |
| Leaf annotation — skill | Minimum skill tier (opportunistic, skilled, well-resourced) | Aligns the tree with the threat-agent profile from scoping or PASTA Stage 4 |
| Leaf annotation — detectability | How visible the step is to existing monitoring | Low-detectability paths deserve priority even at moderate cost to the attacker |
| Leaf annotation — control state | Existing control on the step and its assessed strength | A leaf marked "controlled" without evidence is an assumption; flag it for validation |
| Path roll-up | For OR: the minimum cost / skill across children. For AND: the sum (cost) or maximum (skill) across children | State the roll-up rule used; different rules answer different questions |

Worked mini-tree (text form; the worked example later in this skill uses register form):

```text
GOAL: Read another customer's invoices (OR)
├── Guess or enumerate invoice identifiers (AND)
│   ├── Obtain a valid session (leaf: credential stuffing — low skill, low cost, detectable)
│   └── Request invoices by identifier with no per-object authorisation check
│       (leaf: succeeds only if authorisation is missing — control state is the question)
├── Abuse the support role (AND)
│   ├── Social-engineer or compromise a support account (leaf: medium skill)
│   └── Use support lookup that returns full invoice documents (leaf: control = lookup scoping)
└── Read the invoice export store directly (AND)
    ├── Gain network reachability to the export bucket (leaf: misconfiguration-dependent)
    └── Read objects with no per-object access control (leaf: control = bucket policy)
```

Reading the tree: the first path is cheapest if the authorisation check is missing, so the per-object authorisation control — placed at the shared step — is the highest-value mitigation and the first test hypothesis. That single inference is the tree earning its keep.

Attack-tree pitfalls:

| Pitfall | Correction |
| --- | --- |
| Tree for everything | Trees are deep-dives for top goals only; building one per STRIDE row collapses under its own weight |
| Infinite refinement | Stop at testable or controllable leaves; a leaf nobody can test or control is decoration |
| Invented probabilities | Do not attach precise success probabilities without data; cost, skill, and detectability annotations carry the prioritisation honestly |
| Static tree | Revisit leaves when controls change; a tree whose control states are a year old misleads path choice |
| Defender-blind tree | Annotate detection per leaf; a tree that ignores monitoring overstates stealthy paths and understates noisy ones |

## Deep dive: LINDDUN
LINDDUN is a privacy threat modeling framework from imec-DistriNet at KU Leuven (principal researchers including Kim Wuyts and Wouter Joosen; the name is pronounced as an acronym of its seven categories). It does for privacy what STRIDE does for security: a category system, applied per DFD element, with a catalogue of threat types and mitigation patterns. Privacy threats are not a subset of information disclosure — several LINDDUN categories describe harms where no data is "breached" at all, which is exactly why a separate pass exists.

The seven categories:

| Letter | Category | Property at risk | Core question |
| --- | --- | --- | --- |
| L | Linkability | Unlinkability | Can data items, actions, or sessions be linked to each other or to a person when they should not be linkable? |
| I | Identifiability | Anonymity / pseudonymity | Can a person be identified from data meant to be anonymous or pseudonymous, directly or by combination? |
| N | Non-repudiation (as a privacy threat) | Plausible deniability | Can a person be held to proof of an action they should be able to plausibly deny — for example logs that prove sensitive behaviour? |
| D | Detectability | Undetectability / unobservability | Can an observer detect that an item, action, or communication exists at all, even without reading its content? |
| D | Disclosure of information | Confidentiality | Is personal data disclosed to unauthorised parties — the overlap zone with STRIDE's Information disclosure |
| U | Unawareness | User awareness and control | Are people unaware of what is collected, why, or how to exercise choices and rights over it? |
| N | Non-compliance | Compliance with policy and law | Does the processing diverge from stated policy, consent, purpose limitation, or regulatory requirements? |

Note the deliberate inversion in the third category: in security work, non-repudiation is usually a goal; in privacy work, the ability to prove a person's sensitive action against them can itself be the threat. Holding both views at once — accountability for operators, deniability where the design promises it — is a design decision to record, not a contradiction to hide.

LINDDUN per element (working applicability, following the framework's mapping guidance):

| Category | External entity | Process | Data store | Data flow |
| --- | --- | --- | --- | --- |
| Linkability | Applies | Applies | Applies | Applies |
| Identifiability | Applies | Applies | Applies | Applies |
| Non-repudiation (privacy) | Applies | Applies | Applies (logs especially) | Applies |
| Detectability | Applies | Applies | Applies | Applies |
| Disclosure of information | — (analyse flows to the entity) | Applies | Applies | Applies |
| Unawareness | Applies (the person is the entity) | Applies | — | — |
| Non-compliance | Applies | Applies | Applies | Applies |

Working method (LINDDUN's documented process, in brief):

| Step | Action |
| --- | --- |
| 1 | Reuse the system DFD; annotate which flows and stores carry personal data and of what kind. No second diagram |
| 2 | Map applicable categories per element using the table above |
| 3 | Analyse each applicable cell against LINDDUN's threat-type catalogue (the framework publishes detailed threat trees per category) and select the types credible for this system |
| 4 | Document selected threats as scenarios in the same register as STRIDE output, tagged with their LINDDUN category so privacy coverage stays auditable |
| 5 | Select mitigations from LINDDUN's solution patterns — data minimisation, unlinkability techniques, transparency and control mechanisms, retention limits — and record pattern limits honestly (a pattern mitigates; it rarely eliminates) |
| 6 | Route legal-compliance questions raised under Non-compliance to the DPIA process and qualified counsel; the model records the design facts those processes need |

LINDDUN worked prompts per category (illustrative, system-adapted in use):

| Category | Prompt example |
| --- | --- |
| Linkability | Can purchase records and support tickets be joined on a shared identifier to build a profile the design never intended? |
| Identifiability | Can the "anonymised" analytics export be re-identified by joining timestamps and coarse location with public data? |
| Non-repudiation | Do retained logs prove a user's sensitive in-app actions to anyone with log access, beyond the retention the purpose needs? |
| Detectability | Can a network observer detect that a user contacted this service at all, where that fact itself is sensitive? |
| Disclosure | Does the mobile crash-reporting flow include personal data the user never sees leave the device? |
| Unawareness | Does the interface state, at collection time, what is collected and why — or only in a policy page nobody opens? |
| Non-compliance | Is data collected for purpose A reused for purpose B without a recorded basis? Is retention in practice longer than the stated schedule? |

LINDDUN versus a DPIA, kept distinct: LINDDUN is an engineering analysis that finds privacy threats in a design. A Data Protection Impact Assessment is an accountability process required by GDPR Article 35 for specified high-risk processing, with prescribed content and organisational sign-off. A LINDDUN pass is excellent input to a DPIA; it is not a DPIA, and labelling it one misstates both.

## Deep dive: worked example — small web application and API, end to end
A complete lightweight model for a realistic small system. Names and details are illustrative but structurally real: every artefact below is the shape a real exercise should produce.

### The system
"Northwind Orders" — a small B2B ordering application. Registered business customers browse a catalogue, place orders, and view their invoices. A small operations team administers products and orders. A payment processor takes card payments by hosted redirect; the application never handles raw card numbers.

Components and actors:

| ID | Element | Type | Notes |
| --- | --- | --- | --- |
| E-01 | Customer user (browser) | External entity | Authenticated business customer; one account may have several staff logins |
| E-02 | Operations administrator | External entity | Internal staff, higher privilege |
| E-03 | Payment processor | External entity | Hosted payment pages; sends signed payment-result callbacks |
| E-04 | Email provider | External entity | Sends order confirmations, invoices, and password-reset mail |
| P-01 | Web application and API | Process | Single deployable serving the UI and a JSON API; enforces authentication and authorisation |
| P-02 | Order and invoicing job | Process | Nightly job that finalises orders, generates invoice PDFs, and emails them |
| DS-01 | Application database | Data store | Accounts, catalogue, orders, invoice records; Restricted data (financial records), Confidential (account data) |
| DS-02 | Invoice file store | Data store | Generated invoice PDFs, retained 7 years per finance policy; Restricted |
| DS-03 | Application and audit logs | Data store | Shipped to a separate log service; audit events retained 1 year |
| F-01 | Browser ↔ P-01: HTTPS UI and API calls with session cookie | Data flow | Crosses the internet boundary |
| F-02 | P-01 ↔ DS-01: queries over private network | Data flow | Application identity only |
| F-03 | P-01 → E-03 redirect; E-03 → P-01 signed callback | Data flow | Payment initiation and result |
| F-04 | P-02 → DS-02: write invoice PDFs; P-02 → E-04: send invoice email with PDF link | Data flow | Link carries an unguessable token, valid 30 days |
| F-05 | Admin browser ↔ P-01: admin functions over the same application, role-gated | Data flow | Same boundary as F-01, higher privilege |

Trust boundaries:

| ID | Boundary | Crossing flows | What changes |
| --- | --- | --- | --- |
| TB-1 | Internet ↔ application | F-01, F-03, F-05 | Unauthenticated network to authenticated application; all input untrusted |
| TB-2 | Application ↔ data tier | F-02, P-02 store access | Only application identities may reach stores; no direct user reachability |
| TB-3 | Customer ↔ administrator privilege | F-05 functions inside P-01 | Role change; per-request authorisation and audit required |
| TB-4 | System ↔ third parties | F-03, F-04 | Data leaves organisational control; callbacks enter it |

Assets (ranked): (1) invoice and order financial records in DS-01 / DS-02; (2) account credentials and sessions for E-01 and E-02; (3) administrator capability in P-01; (4) availability of ordering during business hours; (5) personal data of customer staff (names, work emails, order history) — LINDDUN applies.

### STRIDE pass (selected rows — a real pass produces more; these show the register-ready form)
Each row was written as a scenario during enumeration, then carried into the register below. Categories and elements use the per-element tables from Deep dive: STRIDE.

| Threat ID | Element | Category | Scenario as written in the workshop |
| --- | --- | --- | --- |
| TM-01 | F-01 / P-01 | Spoofing | An attacker replays or stuffs credentials against the login endpoint, which has no rate limiting or breached-password screening, and takes over a customer account |
| TM-02 | P-01 | Elevation of privilege | A customer calls admin API endpoints directly; if any endpoint relies on UI hiding rather than a server-side role check, the customer gains administrator capability |
| TM-03 | P-01 / DS-01 | Information disclosure + Tampering enabler | An authenticated customer changes the account identifier on the invoice-view request and reads another customer's invoices, because the API authorises the session but not the object |
| TM-04 | F-03 | Tampering / Spoofing | An attacker forges or replays the payment-result callback so an unpaid order is marked paid; depends entirely on signature verification and idempotency in P-01 |
| TM-05 | DS-02 / F-04 | Information disclosure | Invoice PDF links emailed via E-04 are bearer tokens: anyone holding a forwarded email reads the invoice for 30 days, and links are guessable if tokens are short or sequential |
| TM-06 | P-02 | Tampering | The nightly job runs with a database identity that can also alter catalogue prices; a flaw or compromise in the job becomes price and invoice tampering |
| TM-07 | DS-03 | Repudiation | Administrators can alter orders, but audit events are written by the same application identity into a store the application can also modify, so an admin (or an attacker with application access) can erase the trail |
| TM-08 | P-01 | Denial of service | The catalogue search endpoint performs an unbounded query per request; a small request rate degrades ordering for all customers |
| TM-09 | DS-01 | Tampering | Backups of DS-01 are stored with broader access than the database itself; altering or restoring a manipulated backup bypasses application integrity controls |
| TM-10 | P-01 (LINDDUN: Linkability / Unawareness) | Privacy | Order-confirmation emails and the analytics export share the account's sequential customer number, letting the email provider and any export recipient link all activity per customer; customers were never told order data feeds the analytics export |

### Threat register (extract, fully formed rows)

| Field | TM-03 | TM-04 | TM-07 |
| --- | --- | --- | --- |
| Scenario | Authenticated customer reads another customer's invoices by changing the object identifier | Forged payment callback marks an unpaid order as paid | Administrator alters an order and the audit trail does not survive scrutiny |
| Element / category | P-01 / DS-01 — Information disclosure | F-03 — Tampering | DS-03 — Repudiation |
| Asset | Invoice financial records (rank 1) | Order and payment integrity (rank 1) | Accountability over financial records (rank 1 support) |
| Preconditions | Valid low-privilege session; predictable identifiers; missing per-object check | Callback endpoint reachable; signature check absent, weak, or not covering amount and order binding; no idempotency key | Admin access or application compromise; log store writable by application identity |
| Existing controls | Session authentication; TLS | Processor documents signing; implementation unverified at model time | Audit events are written; retention set to 1 year |
| Likelihood reasoning | High: routinely probed pattern on B2B portals; low attacker cost; horizon 12 months | Moderate: requires integration-specific knowledge; high attacker payoff sustains attempts | Low–Moderate: requires insider or prior compromise; impact drives priority despite likelihood |
| Impact reasoning | High: cross-customer financial disclosure; contractual and regulatory consequences | High: direct financial loss per forged order; reconciliation may catch it late | High: loss of accountability undermines dispute handling and fraud investigation for all orders |
| Priority | Must fix before any new customer onboarding (bug-bar) | Must fix before launch of the payment flow | Fix in current cycle |
| Disposition | Mitigate | Mitigate | Mitigate |
| Mitigation | Server-side per-object authorisation on every invoice and order access; non-sequential public identifiers as defence in depth (never as the control) | Verify callback signatures; bind callback to order, amount, and currency; idempotency on callback processing; daily reconciliation against processor reports | Ship audit events to the separate log service under a write-only application credential; alert on audit-pipeline gaps; separate log administration from application administration |
| Owner | Application lead | Application lead with finance reviewer | Operations lead |
| Verification route | API authorisation testing and secure code review of the authorisation layer | API testing of callback handling; code review of verification logic; reconciliation test in staging | Configuration review of log pipeline; operations evidence of write-only access |
| Status at sign-off | Mitigation built; test routed | Mitigation built; reconciliation operating | Mitigation built; pipeline alert tested |

### Mitigations mapped to controls and to testing skills (routing level)
The model routes validation; it does not perform it. Routing names the library skill that owns the test method — no test procedure is duplicated here.

| Threat(s) | Control theme | Routed validation |
| --- | --- | --- |
| TM-01 | Authentication hardening: rate limiting, breached-password screening, MFA for administrators | Auth testing skills (session and credential-attack coverage) and secure code review of the login flow |
| TM-02, TM-03 | Server-side authorisation, per-object and per-function | API authorisation testing skill (`api-authn-authz`) plus secure code review |
| TM-04 | Webhook / callback integrity and idempotency | API testing skills for callback handling; secure code review |
| TM-05, TM-10 | Token design, data minimisation, retention, third-party sharing limits | Secure code review; privacy engineering skill for the LINDDUN follow-through |
| TM-06 | Least-privilege service identities, separation of duties | Cloud / infrastructure configuration review skills as applicable to the hosting platform |
| TM-07 | Log integrity and separation of administration | Security operations and logging review material in this library |
| TM-08 | Resource quotas and query bounds | API abuse and rate-limit testing skill (`api-abuse-rate-limit`) |
| TM-09 | Backup access control and integrity | Infrastructure review; restore test owned by operations |

### Residual risk in the example
After mitigation, TM-05 retains a recorded residual: emailed invoice links remain bearer tokens by business choice (customers forward invoices to their accountants). The risk owner accepted a reduced form — 30-day expiry, per-invoice tokens, download logging, and a customer-facing notice — with a 12-month review trigger and a standing alternative (authenticated portal download) costed for the next cycle. TM-10's analytics sharing was eliminated by redesign (pseudonymous export identifiers and a collection notice), not accepted. Both decisions, with names and dates, sit in the residual-risk statement — which is what "decisions, not documents" means in practice.

## Tooling
> [!TIP]
> Capability first, tools second. Any tool that cannot export the register and diagram in open formats is a liability, whatever its workshop features.

| Capability needed | What good looks like | Tooling notes |
| --- | --- | --- |
| Diagramming with element IDs | DFD elements typed (entity / process / store / flow), boundaries drawable, IDs stable across versions | OWASP Threat Dragon models DFDs with STRIDE (and LINDDUN / CIA) per element and stores models as files that version-control cleanly |
| Threat enumeration support | Per-element category prompts; register generation from the diagram | Threat Dragon generates per-element threats from the chosen methodology; Microsoft Threat Modeling Tool provides template-driven analysis with Microsoft's threat library and reporting |
| Model as code | Model defined in code, generated in CI, diffs reviewable like code | pytm (Pythonic threat modeling) defines systems in Python, renders DFDs, and applies its threat library; fits teams that review everything as pull requests |
| Game facilitation | Physical or printable deck; no tooling dependency | Elevation of Privilege deck (print-and-play, Creative Commons) — the lowest-tech tool in this skill and often the highest-yield for a first workshop |
| Register tracking | Owned, dated, statused rows linked to backlog items | The organisation's existing backlog or GRC tooling; a spreadsheet is acceptable at small scale if it has an owner and change history |
| Diagram reality check | Comparison against deployed architecture and traffic | Cloud and platform inventory exports, API specifications, and gateway route tables — read-only evidence, gathered under the relevant authorisations |

Tool-specific notes, kept at capability level where the vendor's surface changes faster than this skill should:

| Tool | Status and fit | Cautions |
| --- | --- | --- |
| OWASP Threat Dragon | Free and open source (OWASP project); desktop and web forms; STRIDE, LINDDUN, and CIA methodologies; GitHub-integrated model storage in the web form | Confirm the version's methodology coverage before promising a LINDDUN pass inside the tool; the register discipline in this skill applies regardless of tool |
| Microsoft Threat Modeling Tool | Free Microsoft tool with template-based analysis, a Microsoft-maintained threat library, and report generation; historically Windows-desktop centred | Templates encode assumptions — review the template's element and threat defaults against your system instead of accepting generated threats uncritically |
| pytm | Open-source Python framework ("pytm — A Pythonic framework for threat modeling") by Izar Tarandach, long-time threat-modeling practitioner; model-as-code with a bundled threat library and DFD generation | Code-defined models suit engineering teams; non-coding stakeholders need rendered outputs and a facilitated review, not a repository link |
| Generic diagram editors (draw.io / diagrams.net class) | Perfectly serviceable for the DFD itself | No enumeration support: coverage discipline comes entirely from the facilitator and the per-element tables in this skill |

Selection rule: choose the least tooling that keeps the model versioned, reviewable, and re-runnable at the next trigger. A model trapped in a departed employee's proprietary file is an expired model.

## Evidence & reporting
The threat register IS the evidence artefact of a threat modeling exercise. The diagram proves what was modelled; the register proves what was decided; the residual-risk statement proves who owns what remains. Reporting exists to keep those three honest and readable.

Threat register — required fields per row:

| Field | Content rule |
| --- | --- |
| Threat ID | Stable, never reused; prefixed per model (for example TM-03) |
| Scenario | Actor + action + element + outcome in one or two sentences; category labels alone are not scenarios |
| DFD reference | Element ID(s) and boundary ID(s) the threat attaches to |
| Method and category | STRIDE / LINDDUN category, PASTA stage, attack-tree path, or abuse-case source — coverage must be auditable by method |
| Asset and harm form | Named asset from the asset table; harm stated as financial, operational, safety, privacy, legal, or reputational with the mechanism |
| Preconditions and assumed attacker | Capability and access the threat requires; aligned with the exercise's threat-agent profile |
| Existing controls | Controls in the design or built system, with their evidence state (asserted, designed, implemented, tested) |
| Priority and reasoning | Bug-bar tier or likelihood / impact level, plus the written reasoning and horizon — never the label alone |
| Disposition | Mitigate / eliminate by redesign / transfer / accept / defer with date |
| Mitigation | The control or redesign, stated specifically enough to build and to test |
| Owner | Named person or role accountable for the mitigation or the acceptance |
| Due date or milestone | Date or release milestone; "later" is not a value |
| Verification method and route | How completion will be proven, and which specialist skill or review owns the validation |
| Residual risk | Expected remaining exposure after mitigation, in the same language as the priority reasoning |
| Acceptance | For accepted or deferred threats: acceptor name, role, date, expiry or review trigger |
| Status and history | Open / in progress / mitigated-verified / accepted / closed, with dated changes; no silent edits |

Report pack structure:

| Section | Content |
| --- | --- |
| Framing summary | Scope record, participants, decision authority, methods used, review trigger |
| Diagram and decomposition | Versioned DFD, boundary list, asset and classification table, assumptions log |
| Register | Full threat register as above; rejected-threat list with reasons as a coverage appendix |
| Prioritisation summary | Distribution by tier; the top threats in business language for decision-makers |
| Mitigation backlog view | Mitigations grouped by owner and milestone, with verification routes |
| Residual-risk statement | Every accepted, deferred, and unmitigated threat with acceptor and expiry — in the main pack, never an appendix afterthought |
| Validation record | Phase 8 checks performed, diagram divergences found and corrected, mitigations verified vs merely closed |

Quality gates before sign-off:

| Gate | Check |
| --- | --- |
| Coverage | Every numbered DFD element appears in at least one enumeration pass, or carries an explicit "no credible threat — reason" note |
| Traceability | Every register row traces to an element; every top threat traces to a disposition, owner, and verification route |
| Honesty | Ratings carry reasoning; low-confidence rows are flagged; DREAD-style averaged scores, if inherited, carry their sub-scores |
| Currency | Diagram version matches the system version or design state named in the framing summary |
| Authority | Residual-risk sign-off is by the recorded decision authority, with expiries |

## Defence notes
In this skill, defence is mitigation selection and verification discipline: how the exercise chooses controls that actually cut the threat, and how it proves they exist. The register's verification column is where defence claims go to be tested.

Mitigation selection principles:

| Principle | Practice |
| --- | --- |
| Eliminate before you mitigate | Removing the feature, flow, or data removes every threat attached to it; in design stage this is often the cheapest strong move and the one workshops resist for non-security reasons — record the trade-off explicitly |
| Prefer controls at shared steps | A control where many attack paths converge (per-object authorisation at the API layer, signature verification at the callback boundary) prunes more than the same effort scattered per endpoint |
| Defence in depth for crown-jewel assets | For the highest-ranked assets, layer independent controls so one failure is not the whole story; name the independence — two checks in the same code path are one control |
| Match the control to the category | Spoofing falls to authentication strength; Tampering to integrity protection and authorisation; Repudiation to protected logging; Disclosure to authorisation, minimisation, and encryption in the right place; Denial of service to quotas and degradation design; Elevation to per-request authorisation and privilege separation |
| Compensating controls are labelled | A monitoring alert compensates; it does not prevent. Registers that record detection as prevention overstate residual safety |
| New controls enter the model | Every significant mitigation is itself a process, store, or flow with its own threats (the admin console that fixes everything is also the new crown jewel) |

Verification discipline:

| Claim in register | Acceptable verification |
| --- | --- |
| "Authorisation enforced server-side" | Specialist API / application testing against real objects and roles, plus code review of the enforcement point |
| "Callbacks verified" | Negative testing with forged, replayed, and amount-altered callbacks in a test environment |
| "Logs are tamper-evident" | Configuration evidence of write-only or append-only access, plus a witnessed alteration attempt in test |
| "Data encrypted at rest" | Platform configuration evidence naming the mechanism and key custody — the phrase alone is not evidence |
| "Rate limiting in place" | Measured behaviour under load-shaped test traffic, with limits recorded in the register |
| "Mitigation complete" (any) | Evidence from the routed skill or review, linked from the register row; a closed ticket without evidence returns the row to open |

Defence mapping table — from threat family to first-line defensive priorities (starting points for Phase 7, adapted per system):

| Threat family | Defensive priorities |
| --- | --- |
| Account takeover (Spoofing) | Phishing-resistant MFA for privileged users, rate limiting and breached-password screening for all, session binding and revocation |
| Authorisation bypass (Elevation, Disclosure) | Centralised server-side authorisation, per-object checks, negative tests in CI for cross-tenant and cross-user access |
| Data tampering (Tampering) | Parameterised data access, integrity checks on critical records, signed or verified external inputs, reconciliation for financial state |
| Callback and integration forgery | Signature verification with full-payload binding, idempotency, least-privilege integration credentials, egress and ingress allow-listing where stable |
| Audit evasion (Repudiation) | Off-system log shipping under separate credentials, gap alerting, separation of log administration |
| Resource exhaustion (Denial of service) | Quotas per identity and per endpoint, bounded queries, timeouts, queue bounds, tested degradation |
| Privacy harms (LINDDUN set) | Minimisation, pseudonymous identifiers in exports, retention enforcement, transparency at collection, purpose binding |

## Common mistakes
| Mistake | Why it matters | Fix |
| --- | --- | --- |
| Modelling everything at maximum depth | The exercise collapses under its own weight and gets skipped next time | Proportionality: lightweight by default, full depth where asset rank and exposure demand it |
| No owner per threat or mitigation | Unowned rows are never built, tested, or accepted — they are decoration | Owner and date are required register fields; ownerless rows are escalated or deleted in the session |
| No follow-through after the workshop | The model becomes a document; the system ships unchanged | Phase 8 validation and Phase 9 sign-off are part of the exercise, not optional extras; verification evidence closes rows |
| Diagram drawn from slideware, never validated | Threats are enumerated against a system that does not exist; real flows go unmodelled | Builder-validated DFD in Phase 2; Phase 8 re-walk against the built system |
| Writing threats as category labels | "Tampering — database" cannot be prioritised, mitigated, or tested | Scenario sentences with actor, action, element, and outcome, always |
| Brainstorming without a method | Coverage is whatever the room happened to imagine; quiet surfaces are missed | Named method per pass (STRIDE per element baseline), rejected threats recorded |
| Skipping admin, recovery, and support flows | These flows concentrate privilege and are the real attack surface | Decomposition rules require drawing them; entry-point table includes operational paths |
| Scoring theatre: averaged DREAD or multiplied ordinals presented as measurement | False precision drives wrong deferrals and cannot be defended | Bug-bar or anchored qualitative reasoning with written rationale; uncertainty flagged |
| Treating the model as a one-time gate | The model expires silently as the system changes | Review triggers recorded at framing; delta modeling for boundary, data, integration, and privilege changes |
| Privacy reduced to "encryption" | Linkability, identifiability, detectability, and unawareness harms survive encryption untouched | LINDDUN pass for personal-data systems, in the same register, tagged by category |
| Facilitation by the loudest voice | Junior and quiet participants hold real threats that never surface | Silent generation, per-element structure, or the Elevation of Privilege game |
| Threats deleted under social pressure | The register stops being evidence and becomes public relations | Rejections need technical reasons, recorded; disagreements escalate to the decision authority |
| Mitigations recorded as aspirations | "Implement MFA" with no owner, scope, or verification is a wish | Specific control, owner, date, and verification route per row |
| Confusing the model with a guarantee | Stakeholders hear "threat-modeled" as "secure" | The output is decisions and residual risk, signed as such; say so in the report summary |

## Self-check
Complete before signing off any threat model produced with this skill:

- [ ] Scope record complete: system, boundary, exclusions, stakeholders, decision authority, and review trigger are all recorded.
- [ ] The DFD was validated by a builder, covers admin, recovery, support, and third-party flows, and every element carries a stable ID.
- [ ] Assets are inventoried and ranked, and data classification uses the organisation's scheme or a recorded minimal scheme.
- [ ] STRIDE was applied per element with the standard applicability tables; threats are scenario sentences, not category labels.
- [ ] Personal-data systems received a LINDDUN pass, recorded in the same register and tagged by category.
- [ ] Top goals received attack-tree analysis where depth was warranted, with cost / skill / detectability annotations kept as ranges.
- [ ] Prioritisation used a bug-bar or anchored qualitative reasoning; no averaged or multiplied ordinal score stands alone as the rationale.
- [ ] Every register row has a disposition, an owner, a date, and a verification route; accepted risks have a named acceptor and an expiry.
- [ ] Mitigations are mapped to controls and routed to the specialist testing or review skills that will validate them.
- [ ] Phase 8 validation compared the model to the built or building system, and divergences corrected the model.
- [ ] The residual-risk statement lists every accepted, deferred, and unmitigated threat in the main report pack.
- [ ] Every named method, framework, and tool in the delivered model is real and sourceable; nothing was invented for completeness.

## Sources & references
Primary sources for the methods in this skill. Editions and project states should be re-verified at use time; framework documentation evolves.

| Source | Used for | Reference |
| --- | --- | --- |
| Adam Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014) | Four-question frame, STRIDE-per-interaction, Elevation of Privilege game, practitioner method throughout | https://shostack.org/books/threat-modeling-book |
| Microsoft, Threat Modeling and STRIDE documentation (Microsoft Learn / SDL resources) | STRIDE categories, per-element applicability, bug-bar practice, Threat Modeling Tool | https://learn.microsoft.com/en-us/security/engineering/threat-modeling-tool and https://www.microsoft.com/en-us/securityengineering/sdl/threatmodeling |
| Microsoft, Elevation of Privilege game (created by Adam Shostack) | Facilitation tooling, deck structure and play | https://shostack.org/games/elevation-of-privilege |
| OWASP, Threat Modeling Cheat Sheet | Process guidance, decomposition and enumeration practice | https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html |
| OWASP, Threat Dragon project | Open-source modeling tool, methodology support (STRIDE, LINDDUN, CIA) | https://owasp.org/www-project-threat-dragon/ |
| Tony Uceda Vélez and Marco M. Morana, *Risk Centric Threat Modeling: Process for Attack Simulation and Threat Analysis* (Wiley, 2015) | PASTA's seven stages and risk-centric framing | Publisher: Wiley, ISBN 978-0470500965 |
| LINDDUN framework, imec-DistriNet, KU Leuven (Kim Wuyts, Wouter Joosen, et al.) | Seven privacy threat categories, per-element mapping, threat-type catalogue and solution patterns | https://www.linddun.org/ |
| MITRE, CAPEC (Common Attack Pattern Enumerations and Classifications) | Attack-pattern catalogue for cross-checking candidate threats | https://capec.mitre.org/ |
| Bruce Schneier, "Attack Trees" (Dr. Dobb's Journal, 1999) and *Secrets and Lies* (2000) | Attack-tree construction, AND / OR refinement, annotation practice | https://www.schneier.com/academic/archives/1999/12/attack_trees.html |
| pytm project (Izar Tarandach et al.) | Threat modeling as code: model definition, DFD generation, threat library | https://github.com/OWASP/pytm |
| OWASP, Application Threat Modeling guidance (OWASP Testing Guide lineage) | Corroboration on process and integration with testing | https://owasp.org/www-community/Application_Threat_Modeling |

Contradictions and dated material, resolved openly:

| Item | Resolution in this skill |
| --- | --- |
| DREAD still appears in older Microsoft-derived material | Presented with its documented weaknesses and retired status; bug-bar and anchored qualitative reasoning are the recommended defaults |
| STRIDE per element vs per interaction presented by different sources as "the" method | Both retained: per element as the coverage baseline, per interaction as a supplement for integration-heavy systems |
| Non-repudiation as a security goal vs a privacy threat | Both retained, context-labelled: accountability for operator actions (STRIDE Repudiation), deniability where design promises it (LINDDUN) |
| PASTA presented as a full replacement for STRIDE | Rejected: PASTA supplies business framing and risk analysis; STRIDE supplies enumeration inside it. One decomposition feeds both |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

threat-modeling - STRIDE over a system description.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/threat_modeling.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py threat-modeling --help
```

Sinopsis: `usage: threat_modeling [-h] [--out OUT] [--evidence EVIDENCE] [components ...]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py threat-modeling --out 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py threat-modeling --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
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
