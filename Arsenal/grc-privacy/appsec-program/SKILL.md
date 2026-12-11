---
name: appsec-program
description: Build and run an application security programme — secure SDLC gates mapped to NIST SSDF, vulnerability management lifecycle with CVSS and SSVC triage, SLAs, exceptions, metrics, bug bounty operations, security champions and OWASP SAMM maturity. Use when designing, auditing or improving the organisational system that makes secure software routine rather than heroic.
---

# AppSec Program: Secure SDLC & Vulnerability Management

Individual security tests find individual defects. A programme is what makes
finding, fixing and preventing those defects a property of the organisation
rather than of whoever happened to be on the team that quarter. This skill
covers the operating layer: the policies, gates, triage systems, service
levels, exception governance and metrics that turn scattered testing
activity into a secure SDLC that survives staff changes and audits.

The testing itself — code audit, penetration testing, fuzzing, threat
modeling technique — lives in the specialist skills of this library. This
skill is deliberately one level up. It answers the questions those skills do
not: Where in the pipeline does each check sit, and why there? Who may accept
a risk instead of fixing it, for how long, and on what evidence? How does a
scanner finding become a tracked, verified remediation instead of an email
that dies in an inbox?

The frameworks used are named and public: NIST SP 800-218 (SSDF v1.1) for
SDLC practices, NIST SP 800-40 Rev. 4 for the patch-management boundary,
FIRST CVSS v3.1 and v4.0 for severity scoring, CISA's Stakeholder-Specific
Vulnerability Categorization (SSVC) for triage decisions, OWASP SAMM v2 for
maturity, and the BSIMM studies at overview level. Where this skill gives a
practice, it either maps to one of those sources or is labelled as
practitioner convention the programme must ratify for itself. No statistic
in this skill is invented: maturity and metrics are discussed qualitatively
or by reference to the framework that defines them.

## Overview

**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
| --- | --- |
| Purpose | Design, operate and improve the organisational system — secure SDLC plus vulnerability management — that produces secure software predictably |
| Primary outputs | Programme charter and policy set, SDLC gate definitions, SSDF practice mapping, vulnerability lifecycle procedure, SLA table, exception register, metrics pack, maturity assessment and roadmap |
| Core frameworks | NIST SP 800-218 (SSDF v1.1); NIST SP 800-40 Rev. 4; FIRST CVSS v3.1 / v4.0; CISA SSVC; OWASP SAMM v2; BSIMM (overview) |
| Disclosure standards | ISO/IEC 29147 (vulnerability disclosure), ISO/IEC 30111 (vulnerability handling processes) |
| Audience | AppSec leads, product security engineers, engineering leadership, CISOs, GRC staff, internal audit |
| Operating rhythm | Continuous triage and remediation; gate reviews per release; programme metrics monthly or quarterly; maturity reassessment on a planned cycle |
| Relationship to testing skills | This skill schedules, places and governs the tests; the testing skills perform them |

Key distinctions that prevent category errors:

| Term | Working definition | Source anchor |
| --- | --- | --- |
| Policy | What the organisation requires and who is accountable; stable, short, approved at leadership level | Programme convention |
| Standard | The specific, testable requirement a policy points to (for example, an authentication standard) | Programme convention |
| Procedure | The step-by-step way a team meets a standard in its own stack | Programme convention |
| Gate | A defined point in the SDLC where specified evidence must exist before work proceeds | Programme convention; SSDF PO.4 covers criteria for security checks |
| Paved road | A supported, pre-secured default path — template, pipeline, library set — that makes the secure way the easy way | Practitioner concept; aligns with SSDF PO.3 (supporting toolchains) and PO.5 (secure environments) |
| Security champion | An engineer embedded in a product team who carries security practices into that team, supported by the central AppSec function | OWASP Security Champions guidance |
| Vulnerability | A weakness in a product or system that could be exploited; the unit of work for vulnerability management | NIST SP 800-218 RV practices use the term in this operational sense |
| Triage | The decision process that turns a reported weakness into a prioritised, owned work item — or a documented non-action | SSVC is a triage decision framework, not a score |
| SLA (remediation) | The maximum elapsed time the programme allows between confirmed vulnerability and verified fix, per priority tier | Programme-defined; this skill gives the design method, not universal numbers |
| Exception | A time-boxed, approved deviation from a gate, standard or SLA, with compensating controls and an expiry date | Governance convention; see the exception process below |
| Risk acceptance | A decision by an authorised owner to live with a residual risk for a defined period | Distinct from an exception: acceptance is about the risk, exception is about the rule |

What this skill is not:

| Misuse | Why it fails |
| --- | --- |
| Buying a scanner and calling it a programme | No triage, ownership, SLA or verification loop; findings accumulate unowned |
| A gate that exists only as a slide | If nothing can actually be blocked or excepted through a recorded path, the gate is decoration |
| Severity score used as the remediation decision | A CVSS base score ignores exposure, exploitation and mission context; triage needs those inputs |
| Metrics chosen because they trend upward | Raw finding counts rise when coverage improves; rewarding the trend punishes honesty |
| Maturity model used as a shopping list | SAMM and BSIMM describe and structure practice; adopting every activity regardless of risk wastes the budget the programme exists to allocate |

## When to use

Use this skill when any row applies:

| Trigger | Typical scope | Expected decision |
| --- | --- | --- |
| Organisation has testing activity but no system around it | Pipelines, teams, finding flow | Programme design: gates, triage, SLAs, ownership |
| New AppSec function being stood up | Charter, headcount model, first-year scope | Central team vs champions model, paved-road priorities |
| Audit or customer finding about SDLC or patching | SSDF mapping, evidence of gates | Gap closure plan with owners and dates |
| Vulnerability backlog is unmanageable or untrusted | Intake sources, dedup, asset context | Lifecycle redesign, SLA reset, exception sweep |
| SLA disputes between security and engineering | Severity model, environmental scoring | Adopt CVSS + SSVC decision model, ratify SLA table |
| Exceptions granted verbally or never expiring | Release process, risk register | Formal exception process with authority matrix |
| Bug bounty or VDP being launched or fixed | Scope, rules, triage capacity | Scope document, safe-harbor language, triage rota |
| Leadership asks "are we secure / improving?" | Metrics, maturity state | Honest metrics pack and SAMM-based roadmap |
| Merger or major reorganisation | Inherited SDLCs and backlogs | Programme consolidation plan |
| Regulatory or contractual SSDF attestation pressure | SSDF practice coverage, POA&M-style gaps | Practice-by-practice mapping with evidence per practice |

Do not use this skill as a substitute for:

| Need | Correct route |
| --- | --- |
| Performing a code audit, pentest, DAST scan or fuzzing campaign | The testing and code-audit skills of this library; this skill places and governs that work |
| Threat modeling technique for a specific design | The threat modeling skill; this skill defines the design-phase gate that requires its output |
| Enterprise risk governance, risk registers, appetite statements | The GRC risk assessment skill; programme risk acceptance feeds it, but does not replace it |
| Hands-on patch deployment for infrastructure and endpoints | IT operations under SP 800-40 planning; this skill defines the boundary and the shared SLA language |
| Incident response | Incident process; vulnerability management supplies it with exploited-weakness data afterwards |
| Legal drafting of bounty terms or disclosure policy | Qualified counsel; this skill covers operational content counsel reviews |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Programme work is governance work: it sets rules other teams must follow and
> it can block releases. That power needs a recorded mandate, or the programme
> degenerates into either a rubber stamp or an unaccountable veto.

Record all of the following before designing gates or changing SLAs:

| Gate item | Record exactly | Reject / pause if |
| --- | --- | --- |
| Organisational mandate | Executive sponsor, charter or policy reference authorising the programme | Programme exists by habit with no sponsor |
| Decision authority | Which roles may set policy, approve standards, and change SLAs | Authority is "the security team" with no named accountable role |
| Scope of systems | Products, repositories, pipelines, environments and third-party software in scope | Scope is "everything" with no inventory behind it |
| Gate authority | Which gates may block a release, and who operates the block | Gates claimed but no one may actually stop a non-compliant release |
| Exception authority | Which role may approve each exception tier, maximum durations, escalation path | The team requesting the exception can also approve it |
| Risk acceptance authority | Which role may accept residual risk at each severity tier, and for how long | Acceptance limits undefined; acceptance used to bypass SLAs silently |
| Data handling | Where vulnerability data lives, who may see unremediated findings, retention | Finding data circulated without access control — it is an attack roadmap |
| Reporting line | Who receives programme metrics and maturity results, at what cadence | Results reported only inside the security team |

Scope discipline rules:

| Rule | Practice |
| --- | --- |
| The programme governs its own changes too | Policy, SLA and gate changes are versioned, dated and announced with a transition period |
| Exceptions are data, not favours | Every exception is a record with owner, compensating controls, expiry and approver |
| Vulnerability data is sensitive | Treat the unremediated backlog as confidential; access on need-to-know |
| Scope exclusions are explicit | Systems out of scope are listed with rationale and a review date, never silently omitted |
| Authority scales with risk | The higher the severity or the longer the deviation, the more senior the approver |

Stop conditions — halt and escalate if:

| Condition | Action |
| --- | --- |
| A release gate is overridden without an exception record | Log the override, notify the sponsor; an unrecorded override voids the gate's audit value |
| An exception is requested with no expiry or no owner | Refuse to process until both exist; open-ended exceptions are unowned risk |
| Triage is pressured to downgrade a finding without new technical evidence | Keep the original assessment, record the pressure and the decision-maker |
| A critical, actively exploited vulnerability has no owner | Escalate immediately through the sponsor; ownership gaps at the top of the queue are programme failures |
| Vulnerability data is requested for purposes outside the mandate (performance punishment, blame) | Decline and escalate; misuse of finding data destroys reporting honesty programme-wide |

## Workflow

```mermaid
flowchart LR
    A["1 · Charter and architecture"] --> B["2 · Define the secure SDLC and its gates"] --> C["3 · Build the paved road"] --> D["4 · Stand up the vulnerability lifecycle"] --> E["5 · Operate triage and remediation"] --> F["6 · Run the human layer"] --> G["7 · Measure honestly"] --> H["8 · Assess maturity and plan the next increment"]
```

Numbered phases. Each phase lists entry condition, core actions and exit
artefact. Phases 1–4 build the programme; phases 5–8 are its steady-state
operation and repeat continuously.

### Phase 1 — Charter and architecture

Entry: sponsor identified; mandate record started.

1. Write the programme charter: mission, scope of systems, services offered
   to engineering, and the decisions the programme owns.
2. Choose the operating model: central team, champions-led, or hybrid (see
   Techniques). Record why the model fits the organisation's size and risk.
3. Draft the policy set: one short secure-development policy, with standards
   underneath it. Keep policy stable; expect standards to change.
4. Inventory what already exists: current scanners, pipeline checks, pentest
   arrangements, disclosure inbox. The programme systematises before it buys.

Exit artefact: signed charter, policy skeleton, current-state inventory.

### Phase 2 — Define the secure SDLC and its gates

Entry: charter approved.

1. Walk the organisation's actual SDLC — not the documented one — and mark
   where work really changes state.
2. For each phase (requirements, design, build, test, release, operate),
   define the security activities and the gate evidence (see Deep dive:
   SDLC gates).
3. Map each activity to SSDF practices; record gaps as programme backlog,
   not as team failures.
4. Define the exception process before the first gate goes live. A gate
   without an exception path will be routed around within one release cycle.

Exit artefact: SDLC gate definitions, SSDF mapping, exception procedure.

### Phase 3 — Build the paved road

Entry: gate definitions drafted.

1. Identify the highest-friction requirements and build supported defaults
   for them: pipeline templates with checks pre-configured, base images,
   approved dependency sets, secrets-handling patterns.
2. Publish the paved road as the default for new services; make opting out
   a visible, recorded choice rather than the norm.
3. Instrument adoption: the programme should know which services are on the
   paved road and which are not.

Exit artefact: paved-road catalogue, adoption view.

### Phase 4 — Stand up the vulnerability lifecycle

Entry: at least one intake source producing findings.

1. Connect every intake source — scanners, pentests, bounty, disclosures,
   incident lessons — into one queue with one record format.
2. Define deduplication and asset-context enrichment (see Deep dive:
   vulnerability lifecycle).
3. Ratify the triage decision model (CVSS for severity, SSVC for the
   decision) and the SLA table per priority tier.
4. Define verification: how a fix is confirmed, by whom, and what reopens a
   closed item.

Exit artefact: lifecycle procedure, SLA table, triage rota.

### Phase 5 — Operate triage and remediation

Entry: lifecycle live. This phase never exits; it is the daily programme.

1. Triage new intake within the programme's own triage SLA.
2. Assign every confirmed item an owner and a due date derived from the SLA
   table.
3. Run the exception process for items that cannot meet SLA; never let an
   item silently age past due.
4. Verify fixes by retest; close only on evidence.

Exit artefact (per cycle): triage decisions logged, SLA adherence data.

### Phase 6 — Run the human layer

Entry: programme operating.

1. Recruit and support security champions in product teams; give them
   training, time allocation and a direct line to the central team.
2. Operate disclosure channels: VDP inbox and, if justified, bug bounty
   (see Deep dive: bounty and VDP operations).
3. Feed recurring root causes into training and paved-road improvements —
   the same defect class appearing repeatedly is a programme defect.

Exit artefact: champions roster and activity record, disclosure metrics.

### Phase 7 — Measure honestly

Entry: at least one full remediation cycle of data.

1. Publish the metrics pack (see Deep dive: metrics): MTTR by severity,
   SLA adherence, coverage, escaped-defect rate, exception inventory.
2. Pair every metric with its known distortion and the counter-metric that
   exposes gaming.
3. Review metrics with engineering leadership, not only security
   leadership.

Exit artefact: metrics pack with commentary, reviewed on cadence.

### Phase 8 — Assess maturity and plan the next increment

Entry: programme has operated long enough to assess.

1. Assess current state against OWASP SAMM practices relevant to the
   programme's risks.
2. Select a small number of target improvements for the next period;
   record the rest as consciously deferred.
3. Report programme state upward in business terms (see Evidence &
   reporting).

Exit artefact: maturity assessment, dated roadmap, upward report.

## Techniques

### Programme architecture: policy, standards, paved road

The document stack has three layers, and confusing them is the most common
architecture error:

| Layer | Content | Change cadence | Failure mode if merged with another layer |
| --- | --- | --- | --- |
| Policy | Obligations and accountability: "software we ship must be free of known critical vulnerabilities at release, or carry an approved exception" | Rarely; leadership-approved | Policy rewritten per incident becomes noise nobody reads |
| Standards | Testable specifics: approved authentication patterns, dependency rules, encryption requirements, logging minimums | As technology changes | Standards buried in policy make policy unusable; policy language in standards makes them untestable |
| Procedures / paved road | How this stack meets the standard: pipeline templates, Helm charts, library wrappers, runbooks | Continuously | Procedure treated as standard forces one stack's method onto every team |

The paved road is the enforcement mechanism that actually works at scale.
A standard that requires effort to follow will be followed inconsistently;
a default template that already satisfies the standard is followed by
everyone who does nothing special. Programme effort should be allocated
accordingly: the paved road is a product the AppSec team maintains, with
engineering as its customers, versioning, changelog and support channel
included.

Paved-road components, in typical priority order:

| Component | What it removes from each team's plate |
| --- | --- |
| CI pipeline template | Scanner placement, thresholds, artefact signing, SBOM generation — configured once, inherited everywhere |
| Base container / runtime images | OS patching cadence, hardened defaults, logging agents |
| Approved library and wrapper set | Cryptography, authentication, authorisation checks done once, correctly |
| Secrets-handling pattern | Vault integration, rotation, no secrets in repositories by construction |
| Service scaffold | New services start with security requirements pre-satisfied rather than retrofitted |

### Operating models: central team, champions, hybrid

| Model | How it works | Fits when | Breaks when |
| --- | --- | --- | --- |
| Central AppSec team | Specialists perform reviews, run tooling, own gates | Few products, high regulation, deep review needs | Team count grows; central team becomes a review queue and a bottleneck |
| Champions-led | Embedded engineers carry practices; tiny central function supports | Many teams, strong engineering culture, modest central budget | Champions get no time, training or recognition; coverage becomes whoever volunteered |
| Hybrid (most common) | Central team owns paved road, tooling, deep reviews and triage; champions own in-team practices | Most organisations beyond a handful of teams | Boundaries left undefined, so work falls between the two layers |

Whatever the model, three functions must have a named home: gate operation,
vulnerability triage, and exception approval. If a function is "shared"
without a named owner, it is unowned.

### Security champions programme design

OWASP's Security Champions guidance describes the pattern: a champion is a
developer or engineer inside a product team who acts as the local point of
contact and practice carrier for security, backed by the central team.

| Design element | Practice |
| --- | --- |
| Selection | Volunteers with engineering credibility in their team; appointed sceptics produce compliance theatre |
| Time | A recorded allocation of working time; a champion role added on top of a full sprint load is fictional |
| Training | Structured path: secure coding for their stack, threat modeling basics, triage literacy; refreshed, not one-off |
| Community | Regular champions sessions run by the central team: new defect classes, tooling changes, lessons from incidents |
| Recognition | The role appears in role descriptions and review criteria; invisible work stops |
| Escalation | Champions know exactly which findings they may disposition locally and which must reach central triage |
| Measurement | Coverage = teams with an active champion; activity = reviews assisted, trainings delivered — not findings counted against their own team |

### Requirements engineering for security

Security requirements fail in two directions: absent, or written as vague
aspirations ("the system shall be secure"). Working requirements are
testable statements derived from three sources:

1. **Standing requirements** — the standards every product inherits
   (authentication, session, logging, data protection baselines).
2. **Feature-derived requirements** — each new capability implies its own:
   a file-upload feature implies type validation, storage isolation and
   malware scanning decisions; a sharing feature implies authorisation
   checks on every shared object.
3. **Abuse cases** — for each significant use case, write how it is abused:
   who abuses it, what they gain, what the system must do about it. Abuse
   cases are the requirements-phase ancestor of threat modeling and are
   cheap precisely because the design does not exist yet.

Record requirements where the team already tracks work, tagged so the
design and test phases can trace them. A security requirement with no
downstream test or review is a wish; the release gate samples traceability
rather than re-checking everything.

## Deep dive: SDLC gates

A gate is a checkpoint with three parts: the evidence required, who checks
it, and what happens when it is missing (block, or exception through the
recorded path). Gates defined without the third part are status meetings.

### Gate table by phase

| Phase | Security activities | Gate evidence | Typical failure this gate exists to catch |
| --- | --- | --- | --- |
| Requirements | Security requirements selected; abuse cases for significant features; data classification of new data types | Requirements record with security items tagged; abuse-case notes | Feature ships with no authorisation model because nobody asked |
| Design | Threat model for new or materially changed architecture; security architecture review for high-risk designs | Threat model artefact filed; mitigations converted to requirements or accepted risks | Trust-boundary error discovered in production, where it is most expensive |
| Build | SAST and SCA in CI; secrets scanning; secure coding standards via paved-road libraries | Pipeline results attached to the build; blocking rules per tuning policy below | Known-vulnerable dependency or committed credential merged unnoticed |
| Test | DAST against running build for web-facing systems; targeted manual review and pentest per cadence rules | Scan reports triaged; pentest findings entered into the vulnerability queue | Runtime-only flaws (auth flow, headers, config) invisible to static checks |
| Release | Sign-off criteria checked; open findings within SLA or excepted; artefact integrity verified | Release record: criteria checklist, exception references, sign-off name | Critical finding "to be fixed next sprint" ships silently |
| Operate | Monitoring and disclosure intake feed findings back; post-incident lessons enter backlog | Findings in the single queue; lesson actions tracked to closure | Production learns the same lesson repeatedly, one incident at a time |

### The design gate and threat modeling

The design gate does not teach threat modeling — the threat modeling skill
does that. The gate defines *when* a model is mandatory (new system, new
trust boundary, new data class, material architecture change), *where* the
artefact lives, and *what happens to its output*: each identified threat is
either mitigated by a requirement, transferred to the vulnerability queue
if already present, or recorded as an accepted risk through the acceptance
path. A threat model whose outputs go nowhere is the design-phase version
of an untriaged scanner report.

### Build-phase tooling placement and tuning reality

| Check | Placement | Why there | Tuning reality |
| --- | --- | --- | --- |
| Secrets scanning | Pre-commit hook *and* CI | Pre-commit is fast feedback; CI is the control, because hooks can be skipped and not every path to the repository passes a developer machine | Any detected live credential is treated as compromised: revoke and rotate first, argue about true/false positive second |
| SAST | CI on pull request, full scan on merge or schedule | PR placement gives feedback while the code is in front of the author | Out-of-the-box rulesets produce noise that trains developers to ignore the tool; start with a high-confidence blocking subset, expand as precision is proven, and measure dismissal reasons |
| SCA (dependency analysis) | CI, plus scheduled rescans of released artefacts | New vulnerabilities are published against old dependency versions; the build-time result decays | Reachability and deployment context decide urgency; an unreachable vulnerable function in a batch job is not the same work item as the same library in an internet-facing service |
| IaC / configuration scanning | CI on infrastructure changes | Misconfiguration is cheaper to reject than to remediate live | Baseline accepted deviations explicitly, or every scan re-litigates them |
| DAST | Test phase against a deployed build; scheduled against production-like environments | Needs a running system; finds what static analysis cannot | Authenticated scanning is the hard part — unauthenticated DAST on an app whose surface sits behind login measures the login page |

Blocking policy: a check may block merges only for finding classes the
programme has tuned to high precision and for which a fix path or exception
path exists. Blocking on untuned output produces one of two outcomes, both
bad: developers route around the pipeline, or the threshold is quietly
lowered until the gate means nothing.

### Release sign-off criteria

A release record answers, with evidence links:

1. All gate evidence for earlier phases exists or carries exception
   references.
2. No open vulnerability exceeds its SLA at this release's priority tier
   without an approved exception.
3. Artefacts are built by the controlled pipeline and their integrity is
   verifiable (SSDF PS.2).
4. For high-risk changes, the required manual review or pentest is complete
   and its findings are in the queue — completion of the test, not absence
   of findings, is the criterion.
5. A named individual signs. Collective sign-off by a channel or a meeting
   is not sign-off.

### Pentest cadence as a programme decision

Penetration testing is scheduled by rule, not by enthusiasm. A workable
cadence rule combines: a periodic baseline for in-scope systems, an
event-driven trigger (major release, architecture change, new integration,
post-incident), and a risk tier that sets depth (time-boxed assessment vs
full-scope engagement). The code-audit and testing skills are the deep
layer that executes; the programme's job is coverage accounting — which
systems were tested, when, at what depth, and which have never been
touched.

## Deep dive: SSDF mapping (NIST SP 800-218)

The SSDF v1.1 defines 21 practices in four groups. It is a framework of
practices, not tools or gate mechanics; the programme maps its own SDLC
onto the practices and keeps evidence per practice. The table below states
each practice at working level and where it lands in this skill's SDLC.

### Prepare the Organization (PO)

| Practice | Working meaning | Programme artefact |
| --- | --- | --- |
| PO.1 Define Security Requirements for Software Development | Organisation-level requirements exist and are maintained | Policy and standards set |
| PO.2 Implement Roles and Responsibilities | Everyone in the SDLC knows their security role | Charter, RACI, champions roster |
| PO.3 Implement Supporting Toolchains | Toolchains are chosen, configured and maintained as programme infrastructure | Paved-road pipeline, tooling register |
| PO.4 Define and Use Criteria for Software Security Checks | What must be checked, and what result allows progress, is defined before the check runs | Gate definitions, blocking policy |
| PO.5 Implement and Maintain Secure Environments and Tools | Build and development environments are themselves protected | Environment standards, build-system hardening records |

### Protect the Software (PS)

| Practice | Working meaning | Programme artefact |
| --- | --- | --- |
| PS.1 Protect All Forms of Code from Unauthorized Access and Tampering | Source, binaries and configuration under access control and integrity protection | Repository and artefact-store controls |
| PS.2 Provide a Mechanism for Verifying Software Release Integrity | Consumers can verify a release is authentic and unmodified | Signing and verification procedure |
| PS.3 Archive and Protect Each Software Release | Releases retained with their provenance so any shipped version can be investigated and reproduced | Release archive, SBOM and build provenance |

### Produce Well-Secured Software (PW)

| Practice | Working meaning | SDLC phase |
| --- | --- | --- |
| PW.1 Design Software to Meet Security Requirements and Mitigate Security Risks | Security requirements and risk information shape the design | Design |
| PW.2 Review the Software Design to Verify Compliance with Security Requirements and Risk Information | Designs are reviewed against those requirements | Design gate |
| PW.3 Verify Third-Party Software Complies with Security Requirements | Acquired and open-source components are checked before and during use | Build / operate (SCA) |
| PW.4 Reuse Existing, Well-Secured Software When Feasible Instead of Duplicating Functionality | Prefer proven components over new hand-rolled security functionality | Design / build (paved road) |
| PW.5 Create Source Code by Adhering to Secure Coding Practices | Developers have and follow secure coding standards for their stack | Build |
| PW.6 Configure the Compilation, Interpreter, and Build Processes to Improve Executable Security | Build flags and hardening options are set deliberately | Build |
| PW.7 Review and/or Analyze Human-Readable Code to Identify Vulnerabilities and Verify Compliance with Security Requirements | Code review and SAST are performed and their results actioned | Build / test |
| PW.8 Test Executable Code to Identify Vulnerabilities and Verify Compliance with Security Requirements | Executable testing — DAST, fuzzing, pentest — is performed | Test |
| PW.9 Configure Software to Have Secure Settings by Default | Shipped defaults are the secure settings | Release |

### Respond to Vulnerabilities (RV)

| Practice | Working meaning | Where covered here |
| --- | --- | --- |
| RV.1 Identify and Confirm Vulnerabilities on an Ongoing Basis | Intake and confirmation never stop; disclosure channels are part of it | Vulnerability lifecycle |
| RV.2 Assess, Prioritize, and Remediate Vulnerabilities | Triage, SLA and remediation tracking | Vulnerability lifecycle, SSVC |
| RV.3 Analyze Vulnerabilities to Identify Their Root Causes | Recurring classes drive systemic fixes, not repeated point fixes | Metrics, programme improvement |

Mapping discipline: claim a practice only at the strength the evidence
supports. "SAST runs in CI" evidences part of PW.7; it does not evidence
PW.7 in full if results are never reviewed or actioned. A mapping that
overclaims collapses the first time an assessor samples it.

## Deep dive: vulnerability management lifecycle

Vulnerability management is the programme's production line. Its quality is
measured by a simple test: pick any finding from any source, at random, and
ask what state it is in, who owns it, and when it will be fixed or formally
excepted. If the answer requires archaeology, the lifecycle — not the
finding — is the problem.

### Lifecycle stages

| Stage | What happens | Exit condition |
| --- | --- | --- |
| 1. Intake | Finding arrives from any source into the single queue | Record created in standard format |
| 2. Normalise | Source-specific fields mapped to the common record: asset, weakness, evidence, reporter, date | Record is comparable with every other record |
| 3. Deduplicate | Same weakness on same asset from multiple sources merged; instances across assets grouped under one weakness where remediation is shared | One actionable record per unit of work |
| 4. Confirm | Finding validated: real, in scope, reproducible or evidenced | Confirmed, rejected with reason, or parked pending information |
| 5. Contextualise | Asset criticality, exposure, data sensitivity and compensating controls attached | Record carries the context triage needs |
| 6. Triage / prioritise | Decision made with CVSS severity + SSVC decision points; priority tier and due date set | Owner and due date assigned |
| 7. Remediate | Owner fixes, mitigates, or routes to exception / acceptance | Fix ready for verification |
| 8. Verify | Retest by scanner, reviewer or original reporter path | Fix confirmed, or item reopened with evidence |
| 9. Close & learn | Closure recorded; root-cause class tagged for RV.3 analysis | Record complete; class data available to metrics |

### Intake sources

| Source | Strength | Known weakness the lifecycle must absorb |
| --- | --- | --- |
| Scanners (SAST, SCA, DAST, infrastructure, cloud configuration) | Volume, repeatability, coverage accounting | False positives, duplicates across tools, no asset context |
| Penetration tests | Depth, chained impact, business-logic flaws | Point-in-time; arrives as a report, not records — someone must convert it |
| Code audit / manual review | Logic and design flaws automation misses | Episodic; findings live in review comments unless deliberately harvested |
| Bug bounty | Continuous external testing of real attack surface | Noise ratio, duplicates, reporter management overhead |
| Vulnerability disclosure (VDP) | Finds what no programme activity scheduled | Unpredictable volume and quality; legal sensitivity |
| Incident response | Ground truth about what is actually exploited | Arrives under pressure; lesson capture competes with recovery |
| Threat intelligence / vendor advisories | Maps the backlog to active exploitation (for example CISA's Known Exploited Vulnerabilities catalog) | Needs asset matching to become actionable |
| Customer / auditor reports | Contractually impossible to ignore | May duplicate internal findings under different wording |

### Deduplication rules

Deduplication is where backlogs quietly double or halve. Rules that keep
it honest:

1. **Same weakness, same asset, multiple tools** = one record, multiple
   evidence entries. The record cites every source; closure requires the
   weakness gone, not one tool silenced.
2. **Same weakness, many assets** = one remediation work item where the fix
   is shared (a library upgrade), with per-asset verification. Closing the
   work item requires the asset list to be worked through, not sampled
   silently.
3. **Scanner re-detection after fix** reopens the original record. A new
   record would reset the SLA clock and falsify MTTR.
4. **Rejected findings stay rejected with reasons.** A false-positive
   decision is recorded with its evidence so the next identical detection
   is dispositioned in minutes, and so the decision can be audited when it
   turns out to have been wrong.

### Asset context: the difference between a list and a queue

A raw scanner export ranks by tool severity. A triage queue ranks by what
the weakness means *here*. The minimum asset context attached at stage 5:

| Context field | Why it changes priority |
| --- | --- |
| Exposure | Internet-facing, partner-facing, internal-only, isolated — the single strongest routine modifier |
| Asset criticality | What business function the asset supports; SSVC's Mission Prevalence input depends on it |
| Data sensitivity | Regulated or high-value data reachable through this asset raises impact |
| Compensating controls | A control that genuinely blocks the exploitation path lowers urgency; one that merely logs it does not |
| Exploit status | Known exploitation in the wild outranks theoretical severity at any score |
| Owner | An unowned asset's findings escalate to programme level immediately — they cannot meet any SLA |

## Deep dive: severity, SSVC and SLA design

### What CVSS does and does not do

FIRST's CVSS is a severity scoring system: it describes the intrinsic
properties of a vulnerability on a 0.0–10.0 scale. The v3.1 qualitative
bands — None 0.0, Low 0.1–3.9, Medium 4.0–6.9, High 7.0–8.9, Critical
9.0–10.0 — are retained in v4.0.

- **v3.1** scores a Base metric group (attack vector, complexity,
  privileges, user interaction, scope, and confidentiality / integrity /
  availability impact), with optional Temporal and Environmental groups
  that most programmes receive but rarely use consistently.
- **v4.0** restructures the model: Base metrics add Attack Requirements
  and split impact into vulnerable-system and subsequent-system impacts;
  Threat metrics (exploit maturity) replace the Temporal group;
  Environmental and Supplemental metric groups refine the score and add
  context such as safety and recoverability. Scores are reported with
  their type — CVSS-B (base), CVSS-BT (base + threat), CVSS-BE (base +
  environmental), CVSS-BTE (all three).

The programme error is treating the base score as the remediation
decision. CVSS itself is explicit that the score is not a measure of risk:
it knows nothing about whether the vulnerable asset is exposed, whether
exploitation is happening, or what the asset does for the organisation.
Programmes therefore pair CVSS (severity of the weakness) with a decision
model that supplies the missing context. That model is SSVC.

### SSVC: decisions, not scores

CISA's Stakeholder-Specific Vulnerability Categorization, developed with
Carnegie Mellon SEI, replaces the question "how bad is it?" with "what
should we do, by when?" It is a decision-tree framework: for each
vulnerability, the analyst records values for a small set of decision
points, and the tree — which the organisation adopts and versions — yields
an action outcome.

The **Deployer** decision model (the one most organisations use for their
own estate) uses these decision points:

| Decision point | Values | Meaning |
| --- | --- | --- |
| Exploitation | None / PoC / Active | No known exploitation; proof-of-concept exists; exploitation observed in the wild |
| Exposure (in SSVC v2, "System Exposure") | Small / Controlled / Open | How reachable the vulnerable component is, from quarantined to internet-facing and uncontrolled |
| Automatable | No / Yes | Whether exploitation can be automated across many targets (wormable, mass-scannable) |
| Technical Impact | Partial / Total | Whether exploitation gives partial control or full control of the affected component |
| Mission Prevalence | Minimal / Support / Essential | How much the organisation's essential functions depend on the affected asset |
| Public Well-being Impact | Minimal / Material / Irreversible | Potential harm to the public if exploited (safety, infrastructure) |
| Mission & Well-being | Low / Medium / High | Derived by combining Mission Prevalence and Public Well-being Impact |

The Deployer tree combines these into one of four outcomes:

| Outcome | Meaning |
| --- | --- |
| Track | No action beyond monitoring the situation for change |
| Track* | Monitor, and the situation may escalate quickly — the asterisk marks awareness of elevated risk of change |
| Attend | Remediate through normal work queues, with management attention |
| Act | Remediate urgently; leadership coordinates, immediate action |

SSVC also publishes Supplier and Coordinator models with their own decision
points (a coordinator, for example, decides about publication and
coordination rather than patching), which is the "stakeholder-specific"
part of the name: each role decides with the information it actually has.

Programme practice for SSVC:

1. Adopt a specific published tree version; record which version produced
   each decision. Trees evolve; an unrecorded version makes past decisions
   unexplainable.
2. Precompute the decision points that are properties of assets (Exposure,
   Mission Prevalence) in the asset inventory, so triage only assesses
   what is specific to the vulnerability (Exploitation, Automatable,
   Technical Impact).
3. Refresh the Exploitation value from threat intelligence; an item parked
   at Track whose exploitation status changes to Active must resurface
   automatically. SSVC decisions are perishable in a way CVSS scores are
   not.
4. Keep the human override, and log it. A tree cannot see the incident in
   progress or the customer commitment due Friday; the override record is
   what keeps the model honest.

### SLA design

An SLA table converts triage outcomes into deadlines. Design principles:

| Principle | Practice |
| --- | --- |
| Tier by decision, not by score alone | Map SSVC outcomes (and CVSS bands as a secondary input) to tiers; an Act outcome never waits for a score debate |
| Clock starts at confirmation | SLA time runs from when the finding is confirmed and owned, not from when a scanner first printed it — otherwise triage speed is punished |
| Every tier has a number | "As soon as possible" is not a tier. If the programme cannot defend a specific number for a tier, it does not have an SLA, it has a sentiment |
| Numbers are ratified, not copied | This skill deliberately publishes no universal day-counts: the right numbers depend on exposure profile, regulatory obligations and engineering capacity, and are set by the sponsor with the AppSec lead. Copying another organisation's table imports its risk appetite by accident |
| Expiry is part of the design | An item that breaches SLA does not vanish into redness; breach triggers escalation and either remediation or the exception path |
| Verification is inside the SLA | The clock stops at verified fix, not at "fix deployed" claims |

A defensible table has, per tier: the triage inputs that place an item in
it, the remediation deadline, the escalation point before breach, the
approver for exceptions at that tier, and the maximum exception duration.

### Exceptions and risk acceptance governance

Exceptions are the pressure valve that keeps gates real. Their governance
is what separates a valve from a hole.

Every exception record contains:

| Field | Requirement |
| --- | --- |
| Deviation | Which gate, standard or SLA is not met, stated precisely |
| Scope | Exact systems, releases or findings covered — never "the product" in general |
| Compensating controls | What reduces the risk in the meantime, and evidence it operates |
| Owner | Named individual accountable for the remediation plan |
| Remediation plan | The work that ends the exception, with a date |
| Expiry | A hard date. Renewal is a new decision, not an edit |
| Approver | Role senior enough for the tier (see authority matrix in Authorization & scope) |
| Review trigger | Conditions that void the exception early — for example, exploitation status changing to Active |

Rules that keep the register honest:

1. **Exceptions expire by default.** The system, not a person's memory,
   surfaces expiring exceptions; an expired exception returns the item to
   breach status automatically.
2. **Renewal count is a metric.** An item on its fourth renewal is not an
   exception; it is an unacknowledged risk acceptance and is escalated to
   the acceptance authority as such.
3. **Risk acceptance is a different instrument.** Acceptance states "we
   understand this risk and choose to carry it for this period," signed by
   the risk owner at the tier's authority level, and reported upward in
   the accepted-risk inventory. Using rolling exceptions to simulate
   acceptance hides exactly the inventory leadership most needs to see.
4. **Compensating controls are tested, not asserted.** "The WAF blocks it"
   is a claim; the exception review samples the evidence like any other
   control claim.

### The patch management boundary (SP 800-40 Rev. 4)

NIST SP 800-40 Rev. 4, *Guide to Enterprise Patch Management Planning*,
frames patching as preventive maintenance for technology and is explicit
that it is a risk-response activity requiring planning, prioritisation and
metrics — not a race to install everything immediately.

The boundary between the AppSec programme and enterprise patch management:

| Concern | AppSec programme owns | Patch management (IT operations) owns |
| --- | --- | --- |
| Vulnerabilities in the organisation's own code and its dependencies | Triage, SLA, verification of the fix in the product | — |
| Vulnerabilities in operating systems, platforms, COTS and firmware | Supplies prioritisation signal (exploitation status, exposure) | Inventory, testing, deployment rings, maintenance windows |
| Shared | Asset inventory accuracy, SLA language, escalation path for actively exploited items | |

The shared failure mode is the seam: a CVE in a platform component that
engineering assumes operations patches and operations assumes ships with
the product. The programme's asset inventory must name, per component
class, which side of the boundary patches it. SP 800-40's planning
questions — what do we have, what is the risk-based order, how do we
verify — apply on both sides; the programme's job is making sure no class
of component answers them with silence.

## Deep dive: metrics that matter

A programme metric is useful if a change in it changes a decision. The set
below is small on purpose; each entry names its distortion and the
counterweight that keeps it honest.

### Core metrics

| Metric | Definition | Decision it drives | How it gets gamed / distorted | Counterweight |
| --- | --- | --- | --- | --- |
| MTTR by severity tier | Mean (report median too — means hide the tail) time from confirmation to verified fix, per tier | Whether SLA tiers are realistic; where remediation stalls | Closing items unverified; reclassifying severity downward | Verification sampling; severity-change log reviewed in triage |
| SLA adherence | Percentage of items verified within their tier deadline | Escalation and capacity decisions | Clock disputes; items parked in "pending info" | Clock rules published (starts at confirmation); parked-state time reported separately |
| Coverage | Percentage of in-scope assets / repositories / services actually scanned, reviewed or tested per period | Where the blind spots are | Scope quietly shrunk to raise the percentage | Scope changes are charter-level decisions, reported with the metric |
| Escaped-defect rate | Findings first detected in production (incident, bounty, disclosure, production scan) as a share of all findings | Whether earlier SDLC phases are working | Production detection under-instrumented, so escapes look rare | Track detection-source mix explicitly; celebrate bounty escapes as detection working, count them as SDLC escapes |
| Backlog age profile | Open items by age band and tier, not just a total | Whether the queue is a queue or a swamp | Mass-closing old items before reporting | Closure-reason breakdown published alongside |
| Exception inventory | Count, total age and renewal count of live exceptions | Whether gates are real | Exceptions replaced by silent non-compliance | Gate override log from Authorization & scope stop conditions |
| Recurrence rate | Share of findings whose root-cause class was seen before (RV.3) | Training and paved-road investment | Class tagging done loosely | Fixed class taxonomy, tagged at closure |

### Vanity metrics, and why they mislead

| Metric | Why it misleads |
| --- | --- |
| Raw vulnerability count | Rises when coverage improves and falls when scanning is reduced; both directions can be "good" or "bad" — the number alone says nothing |
| Number of scans run | Activity, not outcome; a scanner run against the wrong scope counts the same as one against the crown jewels |
| Findings closed (count) | Rewards closing easy items while critical items age; only meaningful split by tier with age profile |
| Lines of code scanned / tests executed | Denominators without findings or coverage meaning |
| Training completions | Attendance is not capability; pair with defect-class recurrence in the trained teams' code |

The general rule: **counts of activity describe effort; ratios with honest
denominators describe the programme.** When leadership is shown a count,
show the denominator and the coverage figure next to it, or do not show it.

### Reporting cadence

Operational metrics (queue state, breaches, expiring exceptions) are
reviewed at triage cadence — weekly is typical. Programme metrics (MTTR
trend, coverage, escape rate, maturity movement) are reviewed monthly or
quarterly with engineering leadership. Mixing the cadences produces either
panic at operational noise or indifference to structural drift.

## Deep dive: bug bounty and VDP operations

A vulnerability disclosure policy (VDP) and a bug bounty are different
instruments. A VDP is a standing invitation to report, with rules and a
commitment to respond; it costs attention. A bounty adds payment for valid
reports; it costs attention and money, and buys continuous external testing
of the real attack surface. ISO/IEC 29147 covers disclosure receipt and
handling; ISO/IEC 30111 covers the internal handling process. Programmes
that launch a bounty before the lifecycle in this skill works will drown:
bounty volume lands on the same triage queue as everything else.

### Scope writing

| Scope element | Practice |
| --- | --- |
| In-scope assets | Enumerated precisely (domains, apps, APIs, versions); "anything of ours you find" invites chaos and legal exposure |
| Out-of-scope | Named explicitly: third-party services, social engineering, physical attacks, denial of service, automated scanning limits where applicable |
| Eligible vulnerability classes | Stated, with the classes that are ineligible (for example, reports without demonstrable impact, or issues in third-party software) |
| Testing rules | Account rules, rate limits, data-handling rules (stop at proof, do not exfiltrate, do not access other users' data) |
| Safe harbor | A clear statement that good-faith research conducted within the rules is authorised and will not be pursued legally — the single most important trust element for researchers, reviewed by counsel |
| Reward structure (bounty) | Ranges by impact, decided before launch; severity for rewards assessed by demonstrated impact, not by the reporter's claimed score |

### Triage load management

1. **Expect duplicates and invalid reports** as the normal texture of the
   programme, and staff triage for them. The first valid report of an
   issue is rewarded; duplicates receive a courteous, fast closure.
2. **Response-time commitments are programme SLAs too** — first response,
   triage decision, and fix timeline communication. Researcher experience
   is the programme's reputation in the community that finds its bugs.
3. **Reports enter the same lifecycle.** A bounty finding is not a side
   channel; it is normalised, deduplicated against internal findings (the
   duplicate may be the scanner's, which is itself useful signal) and
   SLA'd like any other item.
4. **Severity negotiation is normal.** Assess on reproduced impact against
   the published scope; document the reasoning in the report thread so the
   decision is reviewable.
5. **Disclosure coordination** follows ISO/IEC 29147 expectations: agree
   timelines with the reporter, credit as promised, and never let a
   marketing review silently extend an agreed date.

### VDP-only operation

Many organisations should run a VDP long before a bounty: a published
security contact (security.txt per RFC 9116 is the machine-readable
convention), a monitored inbox, the same triage discipline, and public
safe-harbor language. Both feed RV.1.

## Deep dive: maturity models

Maturity models structure improvement. They do not define it — the
programme's own risks do — and the two models below are different kinds of
instrument, which is why they pair well.

### OWASP SAMM v2 — the prescriptive map

SAMM is organised as five business functions, each with three practices,
and each practice assessed across three maturity levels with two activity
streams (A and B):

| Business function | Practices |
| --- | --- |
| Governance | Strategy & Metrics; Policy & Compliance; Education & Guidance |
| Design | Threat Assessment; Security Requirements; Security Architecture |
| Implementation | Secure Build; Secure Deployment; Defect Management |
| Verification | Architecture Assessment; Requirements-driven Testing; Security Testing |
| Operations | Incident Management; Environment Management; Operational Management |

Using SAMM well:

1. Assess current state per practice with evidence, not aspiration — the
   level a practice earns is the level its artefacts demonstrate.
2. Set target levels per practice according to risk, not uniformly. A
   target of the highest level everywhere is a refusal to prioritise.
3. Convert the gap for the next period into a small, funded set of
   activities; SAMM's activity descriptions are written to be adopted as
   work items.
4. Reassess on a planned cycle and report movement per practice, including
   practices that regressed — regression is information, not shame.

### BSIMM — the descriptive benchmark

The Building Security In Maturity Model is built from field studies of
real firms' software security initiatives. It organises observed activity
into four domains and twelve practices:

| Domain | Practices |
| --- | --- |
| Governance | Strategy & Metrics; Compliance & Policy; Training |
| Intelligence | Attack Models; Security Features & Design; Standards & Requirements |
| SSDL Touchpoints | Architecture Analysis; Code Review; Security Testing |
| Deployment | Penetration Testing; Software Environment; Configuration Management & Vulnerability Management |

BSIMM is descriptive — it reports what participating firms actually do —
so its proper use is calibration: "organisations like ours commonly do X;
we do not; is that a deliberate choice or a gap?" Using BSIMM scores as a
league table, or copying the most common activities regardless of fit,
misreads the instrument. SAMM answers "what should we build next?";
BSIMM answers "what do peers actually do?" — different questions, both
useful, neither a substitute for the programme's own risk judgement.

### Maturity reporting discipline

Report maturity as a profile (per practice), never as a single averaged
number: an average hides the one practice at the lowest level that the
next incident will find. State the evidence basis and the assessment date;
a maturity claim without a date is presented as current forever, which no
assessment is.

## Tooling

> [!TIP]
> Capability first, product second. Any tool named in a programme document
> should be replaceable without rewriting the programme.

| Capability class | What it must do for the programme | Selection notes |
| --- | --- | --- |
| SAST | Analyse source / bytecode in CI, support the team's languages, allow rule tuning and baseline management | Precision on the blocking subset matters more than total rule count; measure dismissal rates during pilot |
| SCA | Identify components and known vulnerabilities, track them across releases, support SBOM import/export | Must rescan released artefacts, not only build-time manifests; licence data is a separate concern from vulnerability data |
| Secrets scanning | Detect credentials in repositories and history, integrate pre-commit and CI | Treat true positives as incidents (rotate), which means the alert path matters as much as detection |
| DAST | Test running applications, authenticated, with scan scheduling and finding export | Authenticated coverage is the deciding feature for most real applications |
| IaC / cloud configuration scanning | Check infrastructure definitions and live cloud posture against baselines | Baseline and exception handling decide whether teams keep it enabled |
| Vulnerability management platform | The single queue: intake APIs from every source, deduplication support, asset context, SLA tracking, exception records | This is programme infrastructure, not a scanner console; if findings live in five tool dashboards, the lifecycle in this skill cannot run |
| Asset inventory | Authoritative list of assets, owners, exposure and criticality | Every other capability degrades without it; SSVC's precomputed decision points live here |
| Ticketing / work management integration | Pushes owned, dated work items to where engineering actually works | Two-way status sync, or the vuln platform and the tracker will diverge and both will be distrusted |
| Signing / provenance tooling | Release signing and verification, build provenance (SSDF PS.2, PS.3) | Verify step must be exercised by consumers, not merely available |
| Metrics reporting | Extracts lifecycle data into the metrics pack | If producing the monthly pack is manual archaeology, the metrics will quietly stop |

Tooling anti-patterns: purchasing a capability before the lifecycle stage
that consumes it exists; letting a tool's severity scale become programme
policy by default; counting tool deployment ("rolled out to all repos")
as programme success when the triage queue behind it is unstaffed.

## Evidence & reporting

### Evidence the programme keeps

| Artefact | Proves | Retention note |
| --- | --- | --- |
| Charter and mandate record | The programme's authority | Life of programme |
| Policy / standards versions | What was required, when | Versioned; old versions retained for historical findings |
| Gate records per release | Gates operated, sign-offs named | Per release retention policy |
| SSDF practice mapping with evidence links | Practice coverage claims | Refreshed on mapping change |
| Triage decisions (CVSS vector, SSVC values, tree version) | Why an item has its priority | Life of the finding record |
| Exception register | Deviations, approvals, expiries | Expired records retained; they are the audit trail |
| Verification / retest results | Fixes actually work | Attached to the finding record |
| Metrics packs with commentary | Programme state over time | Kept as published; corrections are new editions, not edits |
| Maturity assessments | State at a date, evidence basis | Superseded versions retained |

### Reporting upward

Executives do not need the backlog; they need the programme's state in
terms of decisions and exposure. A sound upward report contains:

1. **Coverage honesty** — what fraction of the estate the programme
   actually sees, and what it does not see yet.
2. **Risk posture in plain terms** — the small number of themes that carry
   the current risk (an ageing exception cluster, one product line whose
   MTTR is drifting, the actively exploited item being worked), each with
   the action under way.
3. **Accepted risk inventory** — what has been formally accepted, by whom,
   expiring when. This is the section leadership most often sees for the
   first time in an incident; the programme's job is to make sure they saw
   it here first.
4. **Trend with denominators** — MTTR and SLA adherence by tier, escape
   rate, with the distortions named in the same paragraph as the numbers.
5. **Asks** — the decisions or resources the programme needs, stated as
   decisions: fund this, accept that, change this deadline.

Never invent statistics for an upward report. If the data does not exist,
the report says so and names the instrumentation gap as a finding about
the programme itself. A fabricated trend line discovered later costs the
programme the one asset it cannot re-buy: being believed.

## Defence notes

This skill is defensive throughout; the notes below are control-design
guidance for the programme itself — how to keep the programme's own
machinery from becoming a weakness.

| Programme asset | How it is abused or fails | Control design |
| --- | --- | --- |
| Vulnerability backlog | An unremediated-findings list is a targeting roadmap for anyone who obtains it | Access control and need-to-know; export logging; no findings in general-purpose chat or tickets visible estate-wide |
| Scanner credentials | Scanners hold broad read access, often including authenticated application sessions | Dedicated service accounts, least privilege per environment, rotation, monitoring of scanner account activity |
| CI security checks | A compromised or misconfigured check can wave through anything, or be disabled silently | Pipeline definitions under code review; changes to blocking rules alert the AppSec team; gate configuration is itself in the asset inventory |
| Exception register | Becomes a quiet amnesty if approvals are perfunctory | Renewal-count metric, expiry automation, periodic sponsor review of the full register |
| Bounty platform access | Payout and report data are sensitive; researcher communications can be impersonated | Named platform administrators, MFA, finance review of payouts per organisational policy |
| Threat intelligence feeds | Poisoned or stale exploitation data distorts SSVC decisions | Prefer authoritative sources (CISA KEV for exploitation status), record feed source and date on triage decisions |

## Common mistakes

| Mistake | Consequence | Correction |
| --- | --- | --- |
| Launching gates before the exception process exists | First deadline pressure routes around the gate permanently | Exception path first, gate second (Phase 2, step 4) |
| Blocking builds on untuned scanner output | Developers disable, bypass or learn to ignore the tool | High-precision blocking subset; everything else advisory until tuned |
| CVSS base score as the SLA | Internet-facing moderate issues wait behind internal theoretical criticals | CVSS for severity, SSVC for the decision, SLA keyed to the decision |
| SLA clock from first scan print | Triage punished for scanner scheduling; numbers gamed by rescanning | Clock starts at confirmation and ownership |
| One queue per tool | No deduplication, no single truth, MTTR unmeasurable | Single lifecycle queue; tools feed it, they do not replace it |
| Pentest report filed as PDF and forgotten | Findings never enter remediation; next test rediscovers them | Report conversion into records is a scheduled step with an owner |
| Exceptions without expiry | Temporary deviations become permanent architecture | Hard expiry, renewal as new decision, renewal count reported |
| Risk acceptance by the person who missed the deadline | Self-approved risk; audit failure | Authority matrix separates requester and approver |
| Champions appointed, given no time | Role exists on paper; practices do not change | Recorded time allocation and recognition, or do not claim the programme |
| Maturity target set to maximum everywhere | Budget spread thin; nothing reaches depth | Per-practice targets set by risk |
| Reporting raw counts upward | Leadership rewards fewer scans and punished coverage growth | Ratios with denominators; distortions named alongside |
| Treating the paved road as a mandate document | Teams fork it silently; adoption data lies | Maintain it as a product: versioning, changelog, support, adoption telemetry |
| Root causes never analysed (RV.3 skipped) | Same defect classes recur; training and tooling never improve | Class taxonomy at closure; recurrence metric drives systemic fixes |

## Worked walkthrough

End-to-end lab example: run three fictional vulnerability records
through a small SSVC-style triage script, assign outcomes and SLA
clocks, and produce the queue a programme team would actually work.
Records, dates and owners are invented for the exercise.

> [!NOTE]
> The script teaches decision structure, not policy. Real SSVC
> decision points, SLA values and exception authority are ratified
> locally and recorded with the programme charter.

### Step 1 — Record the triage rules before the queue

| Rule | Lab value |
|---|---|
| Act | Known exploited and internet-exposed: fix first, shortest clock |
| Attend | High impact without confirmed exploitation: scheduled priority |
| Track | Everything else: normal queue with a review date |
| Exception | Named approver, expiry date, compensating control — never silent |

### Step 2 — Triage the fictional queue

Save as `triage.py`:

```python
#!/usr/bin/env python3
"""SSVC-style triage for fictional lab vulnerability records."""
RECORDS = [
    {"id": "LAB-1", "kev": True,  "exposure": "internet", "impact": "high"},
    {"id": "LAB-2", "kev": False, "exposure": "internal", "impact": "high"},
    {"id": "LAB-3", "kev": False, "exposure": "internal", "impact": "low"},
]
SLA_DAYS = {"Act": 3, "Attend": 14, "Track": 45}

def triage(r):
    if r["kev"] and r["exposure"] == "internet":
        return "Act"
    if r["impact"] == "high":
        return "Attend"
    return "Track"

for record in RECORDS:
    outcome = triage(record)
    print(f"{record['id']}: {outcome} (SLA {SLA_DAYS[outcome]} days)")
```

```bash
python3 -m py_compile triage.py
python3 triage.py
```

Expected output:

```text
LAB-1: Act (SLA 3 days)
LAB-2: Attend (SLA 14 days)
LAB-3: Track (SLA 45 days)
```

### Step 3 — Findings and closure

| Evidence | Finding | Path |
|---|---|---|
| LAB-1 is known-exploited and internet-exposed | Exploitation status plus exposure outranks raw severity | Act queue with a 3-day lab clock; verify fix by retest, not by ticket closure |
| LAB-2 is high impact but not known-exploited | Impact alone does not create an emergency | Attend queue; refresh exploitation status on the recorded cadence |

Version the rules with the queue snapshot, record who may grant an
exception and when it expires, and review SLA breaches as programme
evidence — a breached clock is a finding about capacity or gating,
not a reason to quietly extend the clock.

## Self-check

- [ ] Charter exists with a named sponsor, and decision, gate, exception
  and acceptance authority are recorded per role.
- [ ] Policy, standards and procedures are separate layers; the paved road
  is maintained as a product with adoption visibility.
- [ ] Every SDLC phase has defined security activities and gate evidence;
  the design gate requires threat model outputs to land somewhere real.
- [ ] Build-phase checks are placed deliberately (secrets pre-commit *and*
  CI; SAST/SCA in CI; DAST against running builds) and blocking rules are
  limited to tuned, high-precision classes.
- [ ] Every intake source feeds one queue with one record format;
  deduplication and reopen rules are written down.
- [ ] Asset context (exposure, criticality, data, owner) is attached
  before triage; unowned assets escalate automatically.
- [ ] Triage records CVSS severity and SSVC decision values with the tree
  version; overrides are logged with reasons.
- [ ] SLA table is ratified locally, keyed to triage decisions, clocked
  from confirmation to verified fix; breaches escalate.
- [ ] Exceptions carry owner, compensating controls and hard expiry;
  renewals are counted; risk acceptance is a separate, signed instrument.
- [ ] The AppSec / patch-management boundary names an owner per component
  class (SP 800-40 seam check).
- [ ] Metrics pack uses ratios with denominators, names distortions, and
  separates operational from programme cadence.
- [ ] Bounty / VDP scope, testing rules and safe harbor are written and
  counsel-reviewed; reports enter the same lifecycle.
- [ ] Maturity is assessed per practice (SAMM) with evidence and a date;
  targets are set per practice by risk.
- [ ] Upward reports contain the accepted-risk inventory and state plainly
  where data does not exist — no invented statistics anywhere.
- [ ] Every named framework practice in this file is real and sourceable;
  nothing is invented for length.

## Sources & references

Credibility ranking used: (1) primary standards and framework owners'
publications, (2) government guidance (NIST, CISA), (3) community framework
documentation (OWASP, FIRST), (4) labelled practitioner conventions.

Primary sources:

| Source | Used for | URL |
| --- | --- | --- |
| NIST SP 800-218, Secure Software Development Framework (SSDF) Version 1.1 (2022) | The 21 practices in four groups (PO, PS, PW, RV) mapped throughout this skill | https://csrc.nist.gov/pubs/sp/800/218/final |
| NIST SP 800-218A | SSDF practices applied to AI systems; context for programmes covering AI development | https://csrc.nist.gov/pubs/sp/800/218/a/final |
| NIST SP 800-40 Rev. 4, Guide to Enterprise Patch Management Planning: Preventive Maintenance for Technology (2022) | Patch management as planned preventive maintenance; the AppSec / operations boundary | https://csrc.nist.gov/pubs/sp/800/40/r4/final |
| CISA, Stakeholder-Specific Vulnerability Categorization (SSVC) documentation and decision trees | Deployer / Supplier / Coordinator models, decision points and outcomes (Track, Track*, Attend, Act) | https://www.cisa.gov/stakeholder-specific-vulnerability-categorization-ssvc |
| CERT/CC SSVC repository and guides (Carnegie Mellon SEI) | SSVC v2 decision point definitions and worked methodology | https://github.com/CERTCC/SSVC |
| FIRST, CVSS v3.1 Specification Document | Base / Temporal / Environmental metrics and the qualitative severity bands | https://www.first.org/cvss/specification-document |
| FIRST, CVSS v4.0 Specification Document | Restructured metric groups (Base, Threat, Environmental, Supplemental) and score nomenclature (CVSS-B / BT / BE / BTE) | https://www.first.org/cvss/v4.0/specification-document |
| CISA, Known Exploited Vulnerabilities (KEV) Catalog | Authoritative exploitation-status input for triage refresh | https://www.cisa.gov/known-exploited-vulnerabilities-catalog |
| OWASP, Software Assurance Maturity Model (SAMM) v2 | Five business functions, 15 practices, maturity levels and streams | https://owaspsamm.org/ |
| OWASP, Security Champions guidance | Champions programme pattern and practices | https://owasp.org/www-community/Security_Champions |
| BSIMM (Building Security In Maturity Model), public reports | Descriptive benchmark: four domains, twelve practices, observed activities | https://www.blackduck.com/bsimm.html |
| ISO/IEC 29147:2018 | Vulnerability disclosure: receipt and handling of reports | https://www.iso.org/standard/72311.html |
| ISO/IEC 30111:2019 | Vulnerability handling processes inside the organisation | https://www.iso.org/standard/69725.html |
| RFC 9116, A File Format to Aid in Security Vulnerability Disclosure (security.txt) | Machine-readable disclosure contact convention for a VDP | https://www.rfc-editor.org/rfc/rfc9116 |
| CISA Binding Operational Directive 20-01 | Reference point for VDP requirements in the US federal context | https://www.cisa.gov/news-events/directives/bod-20-01 |

Conventions in this skill that are practitioner practice rather than any
single standard's text — the paved-road pattern, gate mechanics, SLA table
design, exception register fields, and the metrics set — are presented as
programme design choices to be ratified locally, consistent with SSDF
PO.1–PO.5 and SAMM's Governance practices. Where a convention and a cited
standard's text could be read differently, the standard prevails.


### Additional verified anchors

| Source | Used for | URL |
|---|---|---|
| NIST Secure Software Development Framework (SSDF) project page | SSDF 1.1 practice groups PO, PS, PW and RV, and the warning that SSDF is a basis for a risk-based approach, not a checklist to complete | https://csrc.nist.gov/projects/ssdf |
| NIST SP 800-218 Rev. 1 (initial public draft), SSDF Version 1.2 | Watch item only: a draft dated 17 December 2025; programmes should map to final SP 800-218 until Rev. 1 is final, and record which edition a gate claims | https://csrc.nist.gov/pubs/sp/800/218/r1/ipd |
| OWASP Top 10:2025, *A08 Software or Data Integrity Failures* | Current category language for integrity failures including insecure deserialization (CWE-502), for intake taxonomy and training material | https://top10.owasp.org/2025/A08_2025-Software_or_Data_Integrity_Failures/ |
| MITRE CWE-502, *Deserialization of Untrusted Data* | Weakness-level identity beneath a Top 10 category, so deduplication keys on CWE and sink rather than on a scanner's category label | https://cwe.mitre.org/data/definitions/502.html |
| CISA, *Teach Employees to Avoid Phishing* | Workforce-facing phishing guidance and reporting culture, for the human-layer part of a programme that gates alone cannot cover | https://www.cisa.gov/secure-our-world/teach-employees-avoid-phishing |

Draft-versus-final discipline: when a framework revision is in draft,
name the edition in every mapping, gate rule and maturity claim.
"SSDF-aligned" without an edition is not an auditable statement, and
a draft practice must never silently become a blocking gate.
---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
