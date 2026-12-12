---
name: security-reporting
description: Write professional security engagement reports and coordinated vulnerability disclosures with defensible severity, complete finding anatomy, and retest evidence.
---

# Security Reporting
Turn authorized testing into a report that executives can decide from, engineers can fix from, and a retester can verify months later.

## Overview

**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd> — security-reporting is Foundations

A security report is the durable product of an engagement. The testing ends; the
report is what gets budgeted, ticketed, audited, quoted to customers, and re-read
during an incident.

> **The principle:** A brilliant test with a weak report produces no fix. A modest test with a precise report produces fixes, funding, and a clean retest.

This skill covers two related but distinct deliverables:

| Deliverable | Audience | Trigger | Governing frame |
|---|---|---|---|
| Engagement report | Client leadership, engineering, auditors | Contracted assessment ends | PTES reporting, NIST SP 800-115, OWASP testing guidance |
| Disclosure report | Vendor / program owner, later the public | A vulnerability is found outside a contracted report, or inside a bounty / VDP | ISO/IEC 29147, ISO/IEC 30111, RFC 9116, platform policy (HackerOne, Bugcrowd) |

Both share the same finding anatomy and the same severity discipline. They differ
in consent, timing, and publication: an engagement report is delivered under
contract and stays confidential unless the client publishes it; a disclosure
report is sent privately first and may become public only under an agreed
timeline or policy.

Core principles that run through everything below:

| Principle | Meaning in practice |
|---|---|
| Evidence before assertion | Every claim in the report points to captured evidence a reader can inspect |
| Severity is not risk | A CVSS base score describes technical severity; risk adds exposure, exploitation, and business context |
| Score what was proved | Rate the impact actually demonstrated, not the worst impact imaginable |
| One finding, one root cause | Findings split or merge by root cause and fix, not by scanner output row |
| Write for the retester | Reproduction must work for a competent colleague who was not on the engagement |
| No surprises at delivery | Findings, scope limits, and blockers are communicated during the engagement, not first revealed in the PDF |
| Confidential by default | Credentials, personal data, and third-party secrets are redacted or held in a controlled annex |

Report types you may be asked to produce:

| Report type | Typical length | Distinctive content |
|---|---|---|
| Penetration test report | Full | Executive summary, scope, methodology, detailed findings, appendices |
| Vulnerability assessment report | Full | Broader coverage, more scanner-corroborated findings, less exploitation depth per finding |
| Red team report | Full plus narrative | Objective-based narrative, detection and response observations, timeline of operations |
| Bug bounty / VDP submission | Short, single-finding | One vulnerability, reproduction, impact, suggested severity; platform-formatted |
| Retest report | Short | Per-finding verdicts against the original report, new evidence, residual risk |
| Advisory / coordinated disclosure write-up | Short to medium | Affected versions, fixed version, CVE ID where assigned, timeline, credit |
| Executive briefing / readout deck | Short | Posture, top risks, roadmap; derived from the report, never contradicting it |
| Interim / flash report | Very short | A critical finding that cannot wait for the final report; same anatomy, compressed |

Standards and frames this skill is anchored to (full citations in Sources):

| Frame | What it governs here |
|---|---|
| PTES (Penetration Testing Execution Standard) | Report split into executive summary and technical report; executive summary contents |
| NIST SP 800-115 | Technical security testing and assessment planning, execution, and reporting |
| OWASP Web Security Testing Guide (WSTG) | Web finding categories and reporting expectations |
| FIRST CVSS v3.1 and v4.0 | Severity scoring, vector strings, and the explicit warning that base scores are not risk |
| FIRST EPSS | Probability that a published vulnerability will be exploited in the near term |
| CISA Known Exploited Vulnerabilities (KEV) catalog | Confirmed in-the-wild exploitation status |
| CISA / CERT/CC SSVC | Decision outcomes (Track, Track*, Attend, Act) instead of a bare number |
| Bugcrowd Vulnerability Rating Taxonomy (VRT) | Baseline priority P1–P5 by vulnerability class for bounty contexts |
| ISO/IEC 29147 | Coordinated vulnerability disclosure: receipt, communication, advisory publication |
| ISO/IEC 30111 | Vendor-side vulnerability handling processes that your disclosure enters |
| RFC 9116 | security.txt — how a researcher finds the right reporting channel |
| CWE (MITRE) | Weakness classification for findings |
| CVE / CNA process | Public vulnerability identification for advisories |

## When to use

Use this skill when any of the following is true:

| Situation | Deliverable to produce |
|---|---|
| An authorized assessment is finishing and results must be delivered | Engagement report |
| A single critical issue must be escalated before the final report | Interim / flash report |
| A client fixed findings and asks for verification | Retest report (or retest section) |
| You found a vulnerability in a product covered by a VDP or bounty program | Disclosure submission under that program's policy |
| You found a vulnerability with no program and no prior relationship | Coordinated disclosure following ISO/IEC 29147 concepts |
| A vendor asks for an extension, disputes severity, or goes silent | Disclosure correspondence grounded in the agreed timeline |
| Leadership wants a readout, roadmap, or board summary | Executive layer derived from the technical report |
| An auditor, insurer, or customer requests evidence of testing | Report plus scope and methodology sections, shared under the client's control |
| You are reviewing someone else's draft report before delivery | Apply the quality gates in Evidence & reporting and Self-check |

Do not use this skill as a substitute for:

| Need | Where it belongs instead |
|---|---|
| Performing the test itself | The relevant testing skill for the target type |
| Legal advice on disclosure liability | Qualified counsel in the relevant jurisdiction |
| Incident response communications during a live breach | The incident response process; a pentest report format is not a breach notification |
| Assigning a CVE ID yourself | A CVE Numbering Authority (CNA); researchers request, CNAs assign |
| Publishing exploit code | Governed by the disclosure agreement and policy, not by this reporting skill alone |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, and before any report or disclosure
> is sent, record all three of the following. If any one is missing, stop at
> documentation of what you already hold and escalate; do not test further and do
> not disclose outward.

| Gate item | What must be recorded |
|---|---|
| Target | The exact assets: domains, IP ranges, applications, repositories, accounts, environments (production / staging), and versions where known |
| Scope | In-scope list, explicit out-of-scope list, prohibited techniques, testing window, source addresses, accounts and roles provided, data-handling limits |
| Permission | Who authorized it (name, role), the instrument (signed rules of engagement, contract, program policy, VDP), its date and expiry, and where the record is kept |

Authorized use only. Every statement in a report must be traceable to activity
that permission covers.

Scope interpretation rules:

| Rule | Application |
|---|---|
| The written scope controls | Verbal expansions do not extend scope; get amendments in writing and note them in the report |
| Ambiguity resolves narrowly | If an asset might be third-party or out of scope, treat it as out of scope until clarified in writing |
| A bounty program policy is a scope document | Its in-scope assets, eligible vulnerability types, and rules define permission for that program only |
| security.txt is a contact, not permission | RFC 9116 states explicitly that a security.txt file does not grant authorization to test; permission lives in the linked disclosure policy |
| A VDP is not automatically a bounty | Many VDPs offer recognition only; do not assume payment, and do not assume safe harbor beyond what the policy text says |
| Safe harbor is conditional | Platform and program safe-harbor language (for example HackerOne's Gold Standard Safe Harbor adopted by some programs) protects good-faith, in-scope, policy-compliant research — it does not protect out-of-scope or prohibited activity |
| Production data limits stand | Accessing other users' data beyond the minimum needed to prove impact typically breaches program rules even on an in-scope asset |
| Retest needs permission too | Confirm the original authorization or a retest authorization covers the retest window and assets |

> [!WARNING]
> What to do when work unintentionally lands outside scope — see the full
> procedure in the responsible-disclosure part of Techniques. The short version:
> stop, do not exploit further, preserve a minimal private record, notify through
> the proper channel, and delete data obtained beyond what proving the issue
> required, as the receiving policy directs.

Report handling authorization:

| Question | Must be settled before delivery |
|---|---|
| Who may receive the report? | Named distribution list in the document control block |
| What classification applies? | Label every page / file (for example Confidential) per client policy |
| May findings be shared with third parties (auditors, customers, insurers)? | Only as the engagement terms allow; record the client's decision |
| How long is the report retained, and by whom? | Retention and destruction terms from the engagement agreement |
| May any part be published (blog, talk, advisory)? | Only with written permission and after agreed redaction |

## Workflow

```mermaid
flowchart LR
    A["1 · Capture reporting material during testing"] --> B["2 · Triage and deduplicate"] --> C["3 · Rate severity"] --> D["4 · Draft the technical findings first"] --> E["5 · Draft the executive layer"] --> F["6 · Quality review"] --> G["7 · Deliver and brief"] --> H["8 · Retest and close"]
```

### Phase 1 — Capture reporting material during testing

1. Open the findings register on day one, not at report time.
2. For each candidate finding, capture evidence at the moment of discovery:
   request and response, screenshots, tool output, timestamps with timezone,
   account and role used, and the exact target build or version.
3. Record negative results and blocked areas as you go; limitations written
   from memory at the end are unreliable.
4. Note observations that are not findings (hardening suggestions,
   informational notes) separately so they do not inflate finding counts.
5. Log scope questions and client answers contemporaneously; they become the
   scope and limitations sections.

### Phase 2 — Triage and deduplicate

1. Group raw observations by root cause.
2. Merge duplicates: the same weakness on twelve endpoints with one fix is
   one finding with twelve affected instances, unless different owners or
   different fixes genuinely split it.
3. Split chained findings deliberately: if two weaknesses only matter in
   combination, report the chain as a finding and cross-reference the parts.
4. Discard or demote unproven items: a scanner banner with no verified impact
   is at most Informational, and must say what was not verified.
5. Confirm each surviving finding reproduces from its own notes before writing.

### Phase 3 — Rate severity

1. Compute a CVSS vector for each finding where CVSS applies (see Techniques
   for v3.1 / v4.0 discipline).
2. Add context: exposure, exploitation evidence (KEV, EPSS where a CVE exists),
   data sensitivity, compensating controls observed.
3. Assign the report severity rating and write the rationale in the finding.
4. Cross-check bounty findings against the Bugcrowd VRT baseline where the
   program uses it, and note any deviation with its reason.
5. Have a second tester sanity-check Critical and High ratings before drafting
   is finished (four-eyes rule for top severities).

### Phase 4 — Draft the technical findings first

1. Write detailed findings before the executive summary; the summary must
   summarize facts that already exist, never introduce new ones.
2. Use the finding anatomy in Techniques for every finding, in the same order.
3. Write remediation at the root cause, with a concrete fix and a verification
   step.
4. Keep tone factual and neutral: describe the weakness and its effect, never
   the competence of the people who built the system.

### Phase 5 — Draft the executive layer

1. Write the executive summary last, in plain language, free of unexplained
   jargon and raw tool output.
2. State overall posture honestly, including what went well.
3. Present counts by severity, the top risks in business terms, and a
   prioritized roadmap with suggested timeframes and owners.
4. State scope, exclusions, and limitations in the executive layer too — a
   reader who reads nothing else must not over-claim what was tested.

### Phase 6 — Quality review

1. Run the evidence and traceability checks in Evidence & reporting.
2. Check internal consistency: counts in the summary equal the findings list;
   severities match between summary table and detailed findings; IDs are
   unique and stable.
3. Redaction pass: credentials, tokens, personal data, customer data, and
   third-party secrets removed or moved to a controlled annex.
4. Language pass: no unproven superlatives, no copied scanner text presented
   as analysis, no placeholder text left behind.
5. Independent reviewer sign-off recorded in document control.

### Phase 7 — Deliver and brief

1. Deliver through the agreed channel, in the agreed formats, to the named
   distribution list only.
2. Offer or hold a readout: walk leadership through posture and roadmap,
   engineering through reproduction and fixes.
3. Agree the remediation and retest process at delivery: how fixes will be
   submitted, what evidence the client will provide, and the retest window.
4. Record delivery (date, recipients, report version and hash where the
   engagement requires fixity).

### Phase 8 — Retest and close

1. Verify each reported fix against the original reproduction steps.
2. Test for regressions and for the same weakness in adjacent instances.
3. Issue the retest report with per-finding verdicts (see Techniques).
4. Close findings only on evidence; carry unverified or partially fixed items
   forward as open with an updated note.
5. Archive the report, evidence, and correspondence per retention terms.

### Disclosure workflow (when there is no contracted report)

1. Confirm the reporting channel: the program page, the vendor's disclosure
   policy, or the contact in the site's security.txt (RFC 9116) at
   `/.well-known/security.txt`.
2. Prepare a private disclosure report using the same finding anatomy,
   compressed to one vulnerability.
3. Send privately. Record date, channel, and exactly what was sent.
4. Acknowledge receipt expectations: ISO/IEC 29147 describes vendors
   acknowledging reports and keeping the reporter informed; if no channel
   responds, escalate through a coordinator such as CERT/CC.
5. Agree or invoke the timeline stated in the policy; track it in writing.
6. Coordinate publication: advisory content, CVE request through a CNA where
   appropriate, credit, and the public date.
7. Publish only what the agreement or policy permits, when it permits it.

## Techniques

### Report structure — the full engagement report

| Order | Section | Purpose | Primary reader |
|---|---|---|---|
| 0 | Document control | Version, authors, reviewers, classification, distribution, change history | Everyone |
| 1 | Executive summary | Posture, top risks, counts, roadmap in plain language | Leadership, auditors |
| 2 | Engagement overview | Objectives, dates, team, approach, constraints encountered | Everyone |
| 3 | Scope and rules of engagement | In scope, out of scope, window, accounts, authorization reference | Auditors, anyone disputing coverage |
| 4 | Methodology | Standards followed (PTES, NIST SP 800-115, OWASP WSTG as applicable), phases, tool classes | Technical reviewers |
| 5 | Severity rating explanation | The scale used, what each level means, how context adjusted it | Anyone disputing a rating |
| 6 | Findings summary table | One row per finding: ID, title, severity, asset, status | Remediation leads |
| 7 | Detailed findings | Full anatomy per finding | Engineers, retesters |
| 8 | Attack narrative / chains (where relevant) | How findings combine into realistic paths to impact | Leadership and defenders |
| 9 | Positive observations | Controls that held, good practice observed | Leadership, engineering |
| 10 | Remediation roadmap | Sequenced, owned, time-boxed fix plan across findings | Leadership, project leads |
| 11 | Retest results (or separate report) | Per-finding verdicts with evidence | Auditors, project leads |
| 12 | Appendices | Tool output extracts, test checklist, accounts used, evidence index | Technical reviewers |

PTES divides reporting into an executive summary and a technical report, and
lists executive summary contents as: background, overall posture, risk ranking,
general findings, recommendation summary, and a strategic roadmap. NIST
SP 800-115 likewise treats the written report as a core output of a security
assessment, not an optional extra. Follow that split even when the deliverable
is a single document: two layers, one set of facts.

### Executive writing vs technical writing

| Dimension | Executive layer | Technical layer |
|---|---|---|
| Question answered | What does this mean for the organization, and what should we do first? | What exactly is broken, how is it proved, and how is it fixed? |
| Language | Plain, business terms; jargon defined or avoided | Precise technical terms, protocol and code detail welcome |
| Impact framing | Money, customers, regulation, operations, trust | Confidentiality / integrity / availability effect on the specific asset and data |
| Evidence style | Counts, themes, one illustrative example at most | Full requests, responses, screenshots, logs, code references |
| Recommendations | Prioritized themes with owners and timeframes | Per-finding concrete fix plus verification step |
| Length discipline | Short enough to be read fully (commonly 1–3 pages) | As long as completeness requires |
| Numbers | Severity counts and trends, no raw scanner tallies | Exact versions, parameters, payloads (redacted as needed) |

Executive summary failure modes:

| Failure | Why it hurts |
|---|---|
| Copy-pasting finding titles as the summary | Leadership gets jargon, not decisions |
| Alarm without proportion ("everything is critical") | Nothing gets prioritized; credibility is lost |
| Reassurance the evidence does not support | The client under-fixes and owns the surprise later |
| Omitting scope limits | Readers assume untested areas were tested and passed |
| Burying the one systemic cause among twenty symptoms | The funded fix treats symptoms; the cause survives |
| Introducing claims absent from the findings | Inconsistency an auditor or the client will find |

Name systemic causes in the executive layer when the findings support them —
for example repeated authorization flaws across endpoints usually indicate a
missing central authorization check, and repeated injection flaws usually
indicate missing parameterized data access. That synthesis, grounded in the
findings, is the most valuable paragraph in the report.

### Finding anatomy — every detailed finding, same order

| Field | Content standard |
|---|---|
| ID | Stable, unique, never reused (for example F-01); retests and tickets reference it |
| Title | Specific and factual: weakness + location + effect, without hype |
| Severity | Report rating plus CVSS vector string and score where scored |
| Classification | CWE ID and name; OWASP category where applicable; VRT category for bounty contexts |
| Affected assets | Exact hosts, endpoints, parameters, versions, roles; every instance or a stated sampling method |
| Description | What the weakness is and why it exists (root cause), in the tester's own words |
| Evidence | Captured proof: requests / responses, screenshots, logs, output extracts, each labelled and dated |
| Reproduction steps | Numbered, minimal, complete: preconditions, account, steps, expected vs observed result |
| Impact — demonstrated | What was actually done and shown during the test |
| Impact — potential | What a realistic attacker could plausibly do next, clearly labelled as not demonstrated |
| Risk context | Exposure, data involved, exploitation evidence, compensating controls, business relevance |
| Remediation | Root-cause fix, concrete steps or code pattern, effort note where useful |
| Verification | How the fix will be checked on retest |
| References | Vendor guidance, CWE entry, relevant standard or advisory |
| Status | Open / fixed / partially fixed / accepted risk / not reproducible — updated at retest |

Title formula that works in both engagement and bounty reports:

| Pattern | Example shape |
|---|---|
| Weakness in location allows effect | "Missing authorization check in [endpoint] allows [role] to [action] on [object]" |
| Class + component + consequence | "Stored cross-site scripting in [field] executes in the browser of [victim role]" |
| Avoid | "Critical vulnerability found", "SQL injection!!!", scanner names as titles |

### Evidence inside a finding

| Evidence type | Capture standard |
|---|---|
| HTTP request / response | Full method, path, relevant headers, body; redact tokens and credentials; keep the parts that prove the point |
| Screenshot | Shows the result state, the account / role, and enough context to locate it; annotate copies, keep originals unedited |
| Tool output | Tool name and version, command or configuration class, target, timestamp; extracts, not unfiltered dumps |
| Log extract | Source system, time window, timezone; highlight the proving lines |
| Code reference | Repository, file, line or function, and the commit or version tested |
| Video / recording (bounty reports often accept them) | Short, narrated or captioned, shows reproduction end to end without exposing unrelated data |

Evidence rules:

| Rule | Reason |
|---|---|
| Prove impact, do not maximize it | Access one or a few records to prove an authorization flaw; mass extraction breaches program rules and ethics |
| Use your own accounts first | Cross-account proof with two accounts you control is the cleanest demonstration for access-control flaws |
| Redact third-party data in the report | Proof does not require publishing a real customer's personal data |
| Date and attribute every artefact | Undated evidence cannot be retested or defended |
| Keep raw evidence with the engagement record | The report contains extracts; the underlying evidence must remain retrievable for disputes and retest |

### Severity rating discipline

CVSS is an input, not the verdict. FIRST states this in its own material:
CVSS measures severity, not risk, and base scores (CVSS-B in v4.0 labelling)
should not be used alone for patch prioritization. A report that prints a
calculator number with no rationale has outsourced its judgement.

| System | Owner / source | Output | Best use in a report |
|---|---|---|---|
| CVSS v3.1 | FIRST | 0.0–10.0 score + vector; Base, Temporal, Environmental groups | Widely understood technical severity; still the most common in existing programs |
| CVSS v4.0 | FIRST (published 1 Nov 2023) | 0.0–10.0 + vector; Base, Threat, Environmental, Supplemental groups; labels CVSS-B / -BT / -BE / -BTE | Current standard for new scoring; finer impact model (vulnerable system vs subsequent systems) |
| EPSS | FIRST | Probability (0–1) that a CVE will be exploited in the next 30 days | Threat context for findings that map to published CVEs |
| CISA KEV | CISA | Binary listing: confirmed exploited in the wild, with a remediation due date for federal agencies | Escalation trigger: a KEV-listed issue is not theoretical |
| SSVC | CERT/CC (SEI) with CISA | Decision: Track, Track*, Attend, Act (CISA tree) | Prioritization conversations with stakeholders who need an action, not a number |
| Bugcrowd VRT | Bugcrowd (open taxonomy) | Baseline priority P1 (Critical) to P5 (Informational) by vulnerability class | Bounty triage consistency; a baseline to adjust with context, explicitly not a final rating |

CVSS v4.0 changes that matter to a report writer (from the v4.0 specification):

| Change from v3.1 | Reporting consequence |
|---|---|
| Scope metric removed; impact split into Vulnerable System (VC/VI/VA) and Subsequent Systems (SC/SI/SA) | Do not paste v3.1 vectors into a v4.0 claim; recompute and state the version used |
| New metric Attack Requirements (AT) | Deployment preconditions (for example a race that must be won) are scored here, not folded into Attack Complexity |
| User Interaction gains values None / Passive / Active | Distinguish a victim merely viewing content (Passive) from performing a deliberate action (Active) |
| Temporal group renamed Threat, reduced mainly to Exploit Maturity (E) | State exploit maturity honestly: unreported / proof-of-concept / attacked |
| Supplemental metrics added (for example Safety, Automatable, Recovery) | Optional context that does not change the numeric score; use in narrative, not as score inflation |
| Score labels CVSS-B, CVSS-BT, CVSS-BE, CVSS-BTE | Label which metric groups your number includes, so readers know what the score does and does not contain |

Severity bands (identical numeric bands in CVSS v3.1 and v4.0):

| Rating | Score range |
|---|---|
| None | 0.0 |
| Low | 0.1 – 3.9 |
| Medium | 4.0 – 6.9 |
| High | 7.0 – 8.9 |
| Critical | 9.0 – 10.0 |

Scoring discipline rules:

| Rule | Application |
|---|---|
| Always publish the vector string with the score | FIRST requires the vector to accompany the score so others can see the derivation |
| Score the demonstrated impact | If you proved read access to one table, do not score full database compromise; note the plausible extension as potential impact |
| Score the end state you are confident in | Each metric value should point at evidence in the finding |
| One vulnerability, one score | Chains get their own assessment of the combined effect; do not sum component scores |
| Record your assumptions | Where a metric was debatable, the finding states the value chosen and why |
| Keep the version consistent | Do not mix v3.1 and v4.0 vectors inside one report without labelling each |
| Context adjusts priority, transparently | If business context raises or lowers remediation priority versus the CVSS band, say so explicitly instead of silently editing the score |
| Informational is a real category | Hardening gaps and unproven scanner output belong there, not rounded up to Low or Medium |

Common severity disputes and how a good report pre-empts them:

| Dispute | Pre-emption in the finding |
|---|---|
| "That requires authentication, so it cannot be Critical" | State the privileges required in the vector (PR) and show the role used; let the vector carry the argument |
| "Nobody would find that parameter" | Obscurity is not a CVSS input; note discoverability in risk context only |
| "The scanner said 9.8" | Scanner scores are unverified inputs; the report score reflects verified impact |
| "It is only a proof of concept" | Exploit Maturity in the Threat group captures exactly this; use it rather than arguing |
| "Our WAF blocks it" | Record the compensating control, test result against it, and reflect it in environmental scoring or priority — with evidence either way |

### Remediation guidance quality

A remediation line that says "fix the vulnerability" or "apply input
validation" without specifics fails the engineer who receives it.

| Quality test | Pass looks like |
|---|---|
| Root cause addressed | The fix removes the weakness class, not only the reported instance |
| Concrete | Names the mechanism: parameterized queries, server-side authorization check on the object, output encoding in the specific context, a named configuration setting |
| Located | States where the fix belongs: which layer, component, or shared library |
| Pattern-level | Where a shared helper caused many instances, the fix targets the helper |
| Defence in depth noted separately | Compensating controls (for example a WAF rule) are labelled as mitigation, not as the fix |
| Verification included | The retest step is stated: repeat reproduction steps 1–n and expect the defined safe result |
| Reference-backed | Links CWE guidance, vendor documentation, or framework documentation |
| Effort-aware | Where two valid fixes differ greatly in effort, both are given with the trade-off |

Remediation anti-patterns:

| Anti-pattern | Replacement |
|---|---|
| "Sanitize user input" | Name the exact encoding / validation / parameterization for the exact context |
| "Update the software" (no version) | Name the fixed version or the advisory that identifies it |
| "Follow best practice" | State the practice, the setting, and the expected value |
| Copy-pasted generic text identical across findings | Rewrite per finding; generic text signals the fix was not thought through |
| Fix that breaks the proof only | Address the class: sibling endpoints and parameters are in scope for the fix |

### Retest reporting

| Element | Standard |
|---|---|
| Reference | Every verdict cites the original finding ID, title, and original severity |
| Method | State whether retest repeated the original steps exactly, and note any environment or version change |
| Verdict set | Fixed / Partially fixed / Not fixed / Not reproducible (with reason) / Accepted risk (with the client's recorded decision) / No longer applicable (asset retired, feature removed) |
| Evidence | Fresh evidence per verdict, dated within the retest window; a "fixed" verdict with no evidence is an assertion, not a retest |
| Regression check | The fix must not be credited if the same weakness survives on a sibling instance listed in the original finding |
| New issues found during retest | Reported as new findings with new IDs, cross-referenced, never silently folded into the old finding |
| Residual risk statement | What remains open, what it means, and the agreed next step or acceptance |
| Summary counts | Original counts vs closed vs remaining, reconciled so the arithmetic is visible |

Retest traps:

| Trap | Correct handling |
|---|---|
| Client says "fixed" and provides a screenshot | Retest independently; client evidence is an input, not the verdict |
| Finding cannot be retested because access was withdrawn | Verdict: not verified — record the blocker; do not mark fixed |
| Fix works on the reported instance only | Partially fixed, with the surviving instances listed |
| Original finding was wrong | Say so plainly, correct the record, and keep the correction visible in the retest report |

### Responsible disclosure — coordinated disclosure in full

This section is required practice whenever a vulnerability is disclosed
outside a contracted engagement report: bounty programs, VDPs, and direct
vendor disclosure. It is written for the researcher acting in good faith —
the "gray-hat" position of finding real flaws in systems you do not own,
where your protection comes entirely from staying inside the published rules
and documenting that you did.

#### The normative frame

| Source | What it establishes |
|---|---|
| ISO/IEC 29147 (Vulnerability disclosure) | The external interface of disclosure: how vendors should receive reports, communicate with reporters, and publish advisories; roles of finder, vendor, and coordinator |
| ISO/IEC 30111 (Vulnerability handling processes) | The vendor-internal process your report enters: receipt, verification, resolution, release |
| CERT/CC coordinated disclosure guidance | Long-standing coordinator practice, including a default 45-day disclosure guideline when a vendor is unresponsive, and multi-vendor coordination |
| Google Project Zero policy (2021 "90+30" edition) | 90 days for a vendor to fix, then technical details held a further 30 days after a fix for patch adoption; 7 days for issues actively exploited in the wild, with a short grace on request. Note: Project Zero revises its policy periodically — check the current published policy rather than assuming any edition is permanent |
| RFC 9116 (security.txt) | The standardized way to find a vendor's disclosure contact and policy link |
| HackerOne disclosure guidelines and platform policy | Reports stay private by default; disclosure is requested through the platform and happens only with the program's agreement or per policy |
| Bugcrowd program briefs and VRT | Program-specific scope, eligible types, and baseline priorities that define the researcher's permission on that platform |
| disclose.io community framework | Shared language for disclosure policies and safe-harbor terms used by many programs |

Contradiction resolved — whose timeline is "the standard"? None of these
documents sets one universal deadline, and they must not be conflated:

| Claim often heard | What the sources actually say |
|---|---|
| "ISO requires 90 days" | False. ISO/IEC 29147 establishes a process and communication expectations; it does not mandate a fixed number of days |
| "90 days is the industry standard" | It is a widely adopted convention popularized by Google Project Zero, not a clause in ISO/IEC 29147 |
| "CERT/CC uses 90 days too" | CERT/CC's long-standing guideline is 45 days from initial contact in its coordinator role, extendable by agreement |
| Correct practice | The timeline that governs your report is the one in the receiving program's policy or the one you and the vendor agree in writing; where neither exists, state the timeline you propose in your first report and track responses against it |

#### Coordinated disclosure timeline — the working model

| Stage | Researcher action | Typical expectation (program policies vary — the policy text governs) |
|---|---|---|
| 0. Pre-report | Verify the issue reproduces; minimize data accessed; prepare the report | No public mention of the issue anywhere |
| 1. Private report | Send through the designated channel with full reproduction and impact | Keep the report ID / ticket reference |
| 2. Acknowledgement | Confirm receipt; if none, follow up through an alternate published channel | Many policies target acknowledgement within a few business days; ISO/IEC 29147 expects vendors to acknowledge and keep reporters informed |
| 3. Triage dialogue | Answer questions, provide additional evidence, join a call if offered | Do not re-test aggressively or expand scope during triage without permission |
| 4. Fix period | Wait; check in at agreed intervals; test a fix only if invited or the program allows retest | The agreed deadline runs from the report date unless the policy says otherwise |
| 5. Extension handling | Evaluate extension requests against progress shown | Short, dated extensions with a concrete ship date are reasonable; open-ended silence is not |
| 6. CVE / advisory coordination | Cooperate on advisory wording; request a CVE via the vendor or another CNA where the issue qualifies | Credit wording agreed before publication |
| 7. Public disclosure | Publish only the agreed material, on or after the agreed date, or per the policy's default when a vendor is unresponsive past the deadline | Never publish exploit detail early as leverage |
| 8. Post-disclosure | Correct errors in your write-up if the vendor identifies them; link the official advisory | Keep private correspondence private unless policy permits sharing |

Timeline discipline:

| Rule | Reason |
|---|---|
| The clock and its start date are written down at stage 1 | Most disclosure disputes are really disputes about when the clock started |
| Extensions are granted in writing, with a new date | Verbal extensions cannot be enforced or evidenced |
| Active exploitation changes the tempo | In-the-wild exploitation is the recognized case for sharply shortened timelines (Project Zero's 7-day track is the best-known example) |
| Multi-vendor issues go through a coordinator | CERT/CC exists for exactly this: one flaw, many vendors, one coordinated date |
| Silence is escalated, not published into | Escalation order: program support / platform mediation, then a coordinator, then — only after the stated deadline passes — disclosure per policy |
| Embargoed details stay embargoed | Sharing details with third parties "in confidence" during the embargo is still disclosure |

#### Safe harbor and scope interpretation

| Concept | Correct interpretation |
|---|---|
| Safe harbor | A policy commitment that the organization will not pursue legal action, and will support the researcher if third parties complain, for good-faith research that complies with the policy. HackerOne publishes a Gold Standard Safe Harbor text that some programs adopt verbatim; others write their own — read the actual text on the program page |
| Good faith | Research aimed at finding and reporting flaws without harming users, data, or availability, and without extortion or public pressure |
| Scope lists | In-scope assets are the permission boundary. Out-of-scope assets, vulnerability types listed as ineligible, and prohibited techniques (for example social engineering or denial-of-service testing on most programs) are outside the permission, however interesting the result |
| "Make a good faith effort to avoid privacy violations, destruction of data, and interruption or degradation of service" | Standard program language (HackerOne program rules use this formulation widely): it is an operational limit, not boilerplate — design proofs to touch the least data and load possible |
| One vulnerability per report | Standard platform rule (HackerOne and Bugcrowd alike): chain multiple weaknesses in one report only when the chain is needed to show impact |
| Own accounts only | Programs routinely require testing with accounts you own; enrolling other users, or acting on their data, voids protection |
| No post-exploitation wandering | Proving access is the finding; using that access to pivot, persist, modify, or explore unrelated data is outside every mainstream program's rules |

Interpreting ambiguous scope — decision table:

| Ambiguity | Action |
|---|---|
| Asset is a subdomain not listed either way | Check the policy's wildcard wording; if unclear, ask the program before testing, or test nothing beyond passive confirmation that it belongs to the organization |
| Asset appears to be third-party / SaaS-hosted | Treat as out of scope unless the policy explicitly includes it; a CNAME to a SaaS provider does not transfer permission |
| Vulnerability type is not listed as eligible or ineligible | Report only if you can show real security impact; expect triage discretion, and accept a "not applicable" outcome without escalation |
| Policy is silent on automated tooling | Many programs prohibit high-volume automated scanning; assume rate limits and low volume unless the policy permits automation |
| New asset launched mid-program | In scope only if the policy's wording covers it (for example "all subdomains of X"); otherwise wait for the scope list to update |

#### When you unintentionally land outside scope

This happens in real research: a redirect leads to a sibling property, an API
returns another tenant's data, a mis-scoped asset turns out to belong to a
third party. Handled correctly and immediately, an honest accident documented
in good faith is treated very differently from deliberate out-of-scope testing.

| Step | Action |
|---|---|
| 1. Stop | Cease the activity the moment you recognize you are outside scope. Do not run one more confirming request "to be sure" |
| 2. Do not expand | No enumeration, no pivoting, no downloading beyond what was already returned to you unavoidably |
| 3. Minimize | Note exactly what was accessed: time, asset, data classes, approximate volume. Delete locally held third-party data you do not need to describe the accident |
| 4. Preserve a minimal private record | Keep your own contemporaneous note of what happened and when — for your protection and for the report. This note is not published |
| 5. Notify promptly | Report through the program / vendor channel: state plainly that the access was unintentional, what was touched, that you stopped, and what you deleted |
| 6. Follow instructions | If the program asks for deletion confirmation, a statement, or a specific report format, comply and keep the correspondence |
| 7. Do not publish | An out-of-scope accident is not material for a blog post or a disclosure claim without the owner's written agreement |
| 8. Adjust method | Record the cause (for example an unscoped redirect target) and change your testing setup so it cannot recur silently |

What not to do:

| Misstep | Consequence it creates |
|---|---|
| Continuing to explore "since I am already in" | Converts an accident into unauthorized access in most policy readings |
| Sitting on the discovery and reporting weeks later | Destroys the good-faith timeline your own notes would otherwise prove |
| Demanding a bounty for the out-of-scope issue | Programs may treat this as extortionate; report first, let the program decide any recognition |
| Posting a teaser publicly to pressure a response | Breaches disclosure guidelines on every major platform and can end safe-harbor protection |

#### Documentation discipline for disclosure

| Record | Keep from day one |
|---|---|
| The policy itself | Save a dated copy or screenshot of the scope and rules as they read when you tested; policies change mid-disclosure |
| Submission record | Report ID, date and time with timezone, channel, and the exact report content as sent |
| Correspondence log | Every message in and out, with dates; summarize calls in a follow-up message so the agreement exists in writing |
| Timeline tracker | Agreed deadline, extensions granted, fix date, advisory date, publication date |
| Evidence set | The same minimal, redacted evidence standard as an engagement finding |
| Deletion record | What third-party data was deleted, when, and at whose request |
| Publication draft | The exact text you intend to publish, shared with the vendor before the date where the policy expects coordination |

#### Disclosure report — the single-finding submission

| Field | Standard |
|---|---|
| Title | Same formula as an engagement finding: class + location + impact |
| Asset | The exact in-scope asset, named as the program names it |
| Classification | Program's taxonomy selection (VRT category on Bugcrowd; the platform's weakness type on HackerOne) plus CWE |
| Summary | Two or three sentences: what, where, so what |
| Steps to reproduce | Numbered, from account creation preconditions to observed result; a triager with no context must succeed |
| Impact | Demonstrated impact first; realistic extension second, labelled |
| Suggested severity | Your rating with vector / VRT baseline and one paragraph of rationale |
| Attachments | Minimal redacted evidence; video where the platform supports it and the issue is interaction-heavy |
| Disclosure intent | State that you will follow the program's disclosure process and timeline |

### Writing quality — language that survives review

| Habit | Example direction |
|---|---|
| Active, specific verbs | "The endpoint returns records for any account ID" — not "security was found to be lacking" |
| Observed vs inferred labelled | "We observed X. This suggests Y." Two sentences, two epistemic levels |
| No marketing language | Cut "world-class", "cutting-edge", "robust" unless quoting a requirement |
| No blame language | Describe systems and controls, never named individuals' competence |
| Consistent terminology | One name per component, role, and weakness class throughout the report |
| Quantify honestly | "12 of 12 sampled endpoints" beats "many endpoints"; state the sampling method |
| Uncertainty stated | "Not tested because access was not provided" is a finding about coverage, and it belongs in limitations |

Synthesis — the layered severity paragraph (cross-source combination used by
mature programs): present, in one short block per Critical / High finding, the
CVSS vector (technical severity, FIRST), the exploitation signal (KEV listing
and EPSS where a CVE exists), the VRT baseline where a bounty context applies,
and an SSVC-style recommended action (Act / Attend / Track). Each system
answers a different question, so the combination removes the usual dispute:
the number describes the flaw, the signals describe the threat, and the action
tells the reader what to do. This is a reporting synthesis, not a new scoring
system — never average the inputs into an invented composite number.

Synthesis — evidence-first drafting order: findings written before the
executive summary, severity rationales written inside findings before the
summary table is built, and the roadmap assembled from finding remediation
fields. PTES's two-layer split plus NIST SP 800-115's audit-trail expectation
together imply this order; it prevents the most common integrity failure in
reports, an executive layer that promises more than the technical layer proves.

### Report QA: mechanical consistency checks before human review

Human review catches weak reasoning; it is bad at catching arithmetic. The
checks below are mechanical, so run them mechanically — against the findings
register, before the report is rendered — and treat every failure as a
defect in the deliverable, not a formatting preference.

| Check | Failure it catches |
|---|---|
| Finding IDs unique, sequential, never reused after deletion | Cross-references and retest records pointing at the wrong finding |
| Summary-table severity counts equal register counts | The executive layer promising a different risk picture than the findings prove |
| Every finding has severity, affected asset, evidence reference, remediation, and status | Findings that cannot be ticketed, retested, or closed |
| Every Critical/High finding appears in the executive layer | A headline summary that understates the report's own contents |
| Roadmap items map 1:1 to finding IDs | Remediation advice floating free of the finding that justified it |
| Retest section covers exactly the findings in scope for retest | Silent scope shrinkage between report versions |
| Version, date, and classification marking consistent on every page/section | A draft escaping as a final, or a marked report losing its marking |
| No placeholder text, TODO markers, or unresolved cross-references | Draft artefacts reaching the client |

The register is the input, so keep it machine-readable (CSV/JSON export from
whatever tracker holds it) and validate that export. This validator is
complete and dependency-free; it checks the register-level invariants above
and exits non-zero on any failure, so it can gate a delivery checklist.

```python
#!/usr/bin/env python3
"""Validate a findings register (JSON list) before report delivery.

Each finding: {"id", "title", "severity", "asset", "evidence",
"remediation", "status", "in_executive_summary" (bool)}.
Usage: validate_register.py register.json [summary_counts.json]
summary_counts.json, if given: {"Critical": n, "High": n, ...} as printed
in the report's summary table. Exit 1 if any check fails.
"""
import json
import sys
from collections import Counter

SEVERITIES = {"Critical", "High", "Medium", "Low", "Informational"}
REQUIRED = ("id", "title", "severity", "asset", "evidence",
            "remediation", "status")
OPEN_STATUSES = {"open", "retest-pending"}


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as fh:
        findings = json.load(fh)
    errors: list[str] = []

    ids = [f.get("id", "") for f in findings]
    for fid, count in Counter(ids).items():
        if count > 1:
            errors.append(f"duplicate finding id: {fid} (x{count})")

    for f in findings:
        label = f.get("id") or "<no id>"
        for field in REQUIRED:
            if not str(f.get(field, "")).strip():
                errors.append(f"{label}: missing/empty field '{field}'")
        if f.get("severity") not in SEVERITIES:
            errors.append(f"{label}: unknown severity {f.get('severity')!r}")
        if f.get("severity") in ("Critical", "High") and \
                not f.get("in_executive_summary"):
            errors.append(f"{label}: {f['severity']} finding absent from "
                          "executive summary")
        text = " ".join(str(f.get(k, "")) for k in REQUIRED)
        for marker in ("TODO", "TBD", "XXX", "Lorem"):
            if marker in text:
                errors.append(f"{label}: placeholder marker {marker!r} present")

    counts = Counter(f["severity"] for f in findings
                     if f.get("severity") in SEVERITIES)
    if len(argv) == 3:
        with open(argv[2], encoding="utf-8") as fh:
            printed = json.load(fh)
        for severity in sorted(SEVERITIES):
            if printed.get(severity, 0) != counts.get(severity, 0):
                errors.append(
                    f"summary count mismatch for {severity}: report prints "
                    f"{printed.get(severity, 0)}, register holds "
                    f"{counts.get(severity, 0)}")

    open_count = sum(1 for f in findings
                     if f.get("status") in OPEN_STATUSES)
    print(f"findings={len(findings)} open={open_count} "
          f"counts={dict(sorted(counts.items()))}")
    if errors:
        print("FAIL")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("PASS: register is internally consistent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
```

What the validator cannot do matters as much: it proves the report agrees
with itself, not that a severity is right, evidence is sufficient, or a
remediation would work. Those remain human judgements, made in the quality
review phase. Record the validator output (or its failure list and the
fixes) in document control, so "checked" is an artefact, not an assertion.

## Tooling

> [!TIP]
> Realistic tooling for this skill is document and evidence tooling, used
> generically. No tool writes the report for you; tools keep facts consistent.

| Tool class | Use in reporting |
|---|---|
| Word processor / document editor | The client-facing report where the engagement requires formatted documents; use styles and a locked template so structure stays uniform |
| Markdown editor and a document converter | Drafting in plain text with version control, then rendering to the delivery format |
| Spreadsheet | Findings register during the engagement: ID, title, severity, asset, status, owner — the single source the summary table is generated from |
| Terminal / shell | Hashing the delivered report file where fixity is required, listing evidence files, checking timestamps, converting formats |
| Screenshot and screen-recording tools | Evidence capture; prefer tools that include the full window and system clock context |
| HTTP proxy with history export | Source of request / response evidence in a reproducible form |
| CVSS calculators (FIRST's official calculators for v3.1 and v4.0) | Compute and double-check vectors; record the vector string, not just the number |
| EPSS and KEV lookups (FIRST EPSS data, CISA KEV catalog) | Threat context for CVE-mapped findings |
| Bugcrowd VRT reference (published taxonomy) | Baseline priority check for bounty findings |
| Ticketing system | Remediation tracking after delivery; finding IDs map to ticket IDs |
| Bug bounty platform report forms (HackerOne, Bugcrowd) | The disclosure deliverable itself in program contexts |
| Encrypted email / platform messaging | Delivering confidential reports and disclosure correspondence through the agreed channel only |

Tooling rules:

| Rule | Reason |
|---|---|
| One findings register, many views | The summary table, counts, and roadmap must derive from the same register or they will diverge |
| Template is versioned | Record which report template version produced the deliverable in document control |
| No client data in personal tooling accounts | Evidence and drafts live in engagement-approved storage only |
| Calculator output is checked by hand | A mis-clicked metric is a severity error; the rationale paragraph is the check |

## Evidence & reporting

The Evidence -> Finding -> Path structure governs how proof supports claims:

| Layer | Definition | Quality test |
|---|---|---|
| Evidence | A dated, attributed artefact: request / response pair, screenshot, log extract, tool output, configuration capture | Could a stranger confirm this artefact shows what the finding says it shows? |
| Finding | A structured claim built on one or more evidence items: weakness, location, demonstrated impact, severity rationale | Does every sentence of impact trace to an evidence item or is it labelled as potential? |
| Path | The realistic sequence connecting findings (and existing access) into an end-to-end effect: entry point, chain steps, final impact | Is each step a demonstrated finding, or is the speculative step explicitly marked? |

Traceability rules:

| Rule | Check |
|---|---|
| Every finding cites its evidence | No orphan findings |
| Every evidence item in the report is used | No decorative screenshots |
| Every path step cites a finding ID | No narrative leaps |
| Summary counts reconcile with the findings list | Count twice, from the register |
| Severity in the summary equals severity in the finding | Diff the two before delivery |
| Retest verdicts cite new evidence, not the original artefacts | Fresh proof per verdict |

Report integrity practices:

| Practice | Application |
|---|---|
| Document control block | Version, date, authors, reviewers, classification, distribution on the first pages |
| Change history | Every post-delivery revision listed with reason; never silently replace a delivered report |
| Fixity where required | Record a SHA-256 hash of the delivered file in the delivery note when the engagement requires it |
| Redaction log (internal) | Note what classes of data were redacted and where unredacted evidence is held |
| Retention statement | Where the report and evidence are kept, and for how long, per engagement terms |

Delivery checklist:

| Item | Done when |
|---|---|
| Classification label on the deliverable | Present and matching the engagement terms |
| Distribution list | Matches the agreed recipients exactly |
| Formats | Agreed formats only (for example PDF plus the findings register) |
| Delivery channel | The agreed secure channel, not a personal account |
| Readout offered / held | Recorded in the delivery note |
| Retest process agreed | Dates or trigger conditions recorded |

## Defence notes

A report should leave the defended organization stronger, including against
the next test. Defence-facing content belongs in every report:

| Defence element | Where it goes |
|---|---|
| Detection opportunities | In the finding or narrative: what log, alert, or telemetry would have caught this activity |
| Positive observations | Controls that worked are named so they are not "fixed" away later |
| Systemic fixes | The roadmap prefers the central control (shared authorization check, shared data-access layer) over per-instance patches |
| Compensating controls labelled honestly | A WAF rule or monitoring alert reduces exposure; it does not remediate the weakness, and the report must not let it be closed as a fix |
| Retest as a control | Scheduling retest is itself a roadmap item with an owner and a date |

For defenders reading a disclosure about their own product:

| Practice | Note |
|---|---|
| Publish a disclosure policy and a security.txt | RFC 9116 contact plus a policy page is the minimum viable intake; ISO/IEC 29147 describes the fuller practice |
| Acknowledge fast, even before triage completes | Acknowledgement is cheap and is the single strongest predictor of a smooth disclosure |
| Do not shoot the messenger in triage | Severity disputes are settled with vectors and evidence, not with threats or silence |
| Credit researchers as agreed | Credit costs nothing and buys the next report arriving privately too |

Common report-driven defence failures to warn clients about:

| Failure | Consequence |
|---|---|
| Closing findings on developer assertion without retest | The weakness ships again in the next release |
| Fixing only the reported instance | The class survives on sibling endpoints and returns as a "new" finding next year |
| Treating the report as the risk register | The report is a snapshot of tested scope at a point in time, not a live inventory |
| Sharing the full report too widely | The report is itself a sensitive attack map; distribution discipline is a defence control |

## Common mistakes

| Mistake | Why it fails | Correct practice |
|---|---|---|
| Writing the report from memory in the final week | Evidence is missing, timestamps blur, findings shrink or grow | Capture into the register during testing (Phase 1) |
| Scanner output pasted as findings | Unverified, duplicated, and scored by someone else's defaults | Verify, deduplicate by root cause, score what was proved |
| CVSS number with no vector and no rationale | Unverifiable and indefensible in a dispute | Vector string plus a rationale paragraph per finding |
| Treating CVSS as risk | FIRST explicitly warns base scores are not risk and not a patch queue | Add exposure, exploitation, and business context; label priority separately |
| Mixing CVSS v3.1 and v4.0 silently | Vectors are not interchangeable; Scope exists in one and not the other | State the version per score; keep one version per report where possible |
| Severity inflation to get attention | Destroys credibility; everything becomes background noise | Rate honestly; use the executive layer and roadmap to drive urgency |
| Demonstrated and potential impact merged | The client cannot tell what was proved; disputes follow | Two labelled impact fields in every finding |
| Remediation written as slogans | Engineers cannot act; retest fails on the same class | Concrete, located, root-cause remediation with a verification step |
| Executive summary written first | It promises what the findings do not prove | Draft findings first; summarize last |
| No limitations section | Untested areas are assumed tested | Scope, exclusions, blockers, and assumptions stated in both layers |
| Credentials and personal data left in evidence | The report becomes a breach in a PDF | Redaction pass before review, every time |
| Publicly posting findings before the client / vendor timeline allows | Breaches contract or program policy and can end safe-harbor protection | Publish only per agreement or policy, on the agreed date |
| Testing "just outside" scope because the flaw looks serious | Unauthorized activity; safe harbor does not apply | Stop, ask in writing, or report the concern without testing it |
| Keeping research going after recognizing an out-of-scope accident | Converts accident into deliberate unauthorized access | Follow the stop–minimize–notify procedure immediately |
| Inventing a composite severity score | A made-up number has no standard behind it and will not survive review | Present CVSS, threat signals, and recommended action side by side, unmerged |
| Losing the policy snapshot in a disclosure | The program's current page may not match the rules you tested under | Save a dated copy of scope and rules at test time |


## Worked walkthrough: one finding, from raw note to report-ready

> [!TIP]
> Structure is a quality gate, not formatting. If a finding cannot
> fill every field below, the testing is not finished or the claim is
> too big; shrink the claim or go back and prove the missing field.

Start from the raw tester note: "token file readable by everyone on
the shared workstation, replayed it from the second profile, worked."
That note contains a finding but not yet a report. Force it through
the anatomy with a generator that refuses incomplete input. Save as
`report_gen.py`:

```python
#!/usr/bin/env python3
"""Generate one finding in Evidence -> Finding -> Path form from JSON."""
import json, sys
finding = json.loads(sys.argv[1])
required = ["title","severity","evidence","finding","path","remediation","retest"]
missing = [k for k in required if not finding.get(k)]
if missing: raise SystemExit(f"missing fields: {missing}")
print(f"### {finding['title']} [{finding['severity']}]\n")
for key in required[2:]:
    print(f"**{key.capitalize()}:** {finding[key]}\n")
```

```bash
python3 report_gen.py '{
  "title": "Session token readable by all local users",
  "severity": "High (shared-workstation context)",
  "evidence": "Test VM, build 4.2.1: token store ACL grants read to all local users; token replayed from a second profile returned the test account session.",
  "finding": "Session credentials are stored without OS protection, so any local user or process can impersonate the signed-in user.",
  "path": "Standard user on a shared workstation reads the token file, replays it from another machine, operates the session until expiry; no password or second factor required.",
  "remediation": "Store tokens in the OS credential manager scoped per user; shorten refresh-token lifetime; bind sessions to a per-install device key.",
  "retest": "Clean VM, fixed build: second-profile read fails, replay of a pre-fix token is rejected server-side."
}'
```

Then apply the editorial pass the generator cannot: severity states
its context instead of hiding behind a bare label; evidence names
the build and the exact proof; the path starts from an attacker's
real position; remediation fixes the root cause and names the
mechanism; retest replays the original proof rather than checking a
version number. Finally reconcile: the executive summary may say
"one high finding affecting shared-workstation deployments" only
because the technical layer proves exactly that, no wider. Counts,
severities, and scope statements must match across both layers
before delivery, and the independent reviewer checks the match, not
just the prose.

## Self-check

Before any report or disclosure leaves your hands, confirm every line:

- [ ] Authorization, target, and scope are recorded, and every reported activity falls inside them
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.
- [ ] Every finding follows the full anatomy, in the same field order
- [ ] Every finding cites dated evidence, and demonstrated impact is separated from potential impact
- [ ] Every CVSS score carries its vector string, its version (v3.1 or v4.0), and a written rationale
- [ ] Severity was scored on demonstrated impact, with context adjustments stated openly
- [ ] Findings are deduplicated by root cause and chained deliberately where a chain is the real risk
- [ ] Remediation is concrete, located, root-cause, and includes a verification step
- [ ] The executive summary introduces no claim absent from the technical findings
- [ ] Counts and severities reconcile between the summary, the summary table, and the findings
- [ ] Scope, exclusions, limitations, and assumptions are stated in both layers
- [ ] Credentials, tokens, personal data, and third-party secrets are redacted
- [ ] Document control, classification, and distribution list are complete and correct
- [ ] For a disclosure: the channel, policy snapshot, timeline, and correspondence log are recorded
- [ ] For a disclosure: nothing has been published, and nothing will be, outside the agreed timeline
- [ ] For an out-of-scope accident: stop, minimize, notify, and deletion steps are documented
- [ ] For a retest: every verdict carries fresh evidence and the residual risk is stated
- [ ] An independent reviewer has read the deliverable and their sign-off is recorded

## Sources & references

Authoritative references this content is anchored to. Publication numbers,
policy names, and positions are stated as published by their owners.

| Source | What was taken from it |
|---|---|
| PTES — Penetration Testing Execution Standard, Reporting section (pentest-standard.org) | Two-layer report split; executive summary contents: background, posture, risk ranking, general findings, recommendation summary, strategic roadmap |
| NIST SP 800-115, Technical Guide to Information Security Testing and Assessment (2008) | Assessment reporting as a core output; planning, execution, and post-execution documentation expectations |
| OWASP Web Security Testing Guide (WSTG) | Web finding categories and reporting guidance |
| FIRST, CVSS v3.1 Specification and User Guide | Metric groups, vector requirement, and the User Guide position that CVSS measures severity, not risk |
| FIRST, CVSS v4.0 Specification (v1.2, 2024; standard published 1 Nov 2023) and v4.0 FAQ / User Guide | Vulnerable vs subsequent system impacts, Attack Requirements, User Interaction values, Threat group, Supplemental metrics, CVSS-B / -BT / -BE / -BTE labels, and the statement that base scores should not be used alone for patch prioritization |
| FIRST, Exploit Prediction Scoring System (EPSS) documentation | EPSS as a data-driven probability of exploitation in the next 30 days for published CVEs |
| CISA, Known Exploited Vulnerabilities (KEV) Catalog | Confirmed exploited-in-the-wild listing and its role as an escalation signal |
| CERT/CC (Carnegie Mellon SEI) with CISA, Stakeholder-Specific Vulnerability Categorization (SSVC); CISA SSVC Guide (Nov 2022) | Decision points and the CISA outcomes Track, Track*, Attend, Act |
| Bugcrowd, Vulnerability Rating Taxonomy (VRT) | Baseline priorities P1–P5 by vulnerability class, published as an open taxonomy and explicitly a baseline adjustable with context |
| ISO/IEC 29147:2018, Vulnerability disclosure | Disclosure roles, receipt and communication expectations, advisory publication — process standard; it does not mandate a fixed disclosure deadline |
| ISO/IEC 30111:2019, Vulnerability handling processes | Vendor-side handling: receipt, verification, resolution, release |
| CERT/CC, Coordinated Vulnerability Disclosure guidance | Coordinator practice, including the 45-day default disclosure guideline for unresponsive vendors and multi-vendor coordination |
| Google Project Zero, Policy and Disclosure: 2021 Edition ("90+30") | 90-day fix deadline, 30-day post-fix adoption period, 7-day track for in-the-wild exploitation, 14-day grace mechanics in earlier editions; noted as periodically revised by its owner |
| RFC 9116, A File Format to Aid in Security Vulnerability Disclosure (2022) | security.txt at /.well-known/security.txt; required Contact and Expires fields; the explicit note that the file does not itself grant authorization to test |
| RFC 2142, Mailbox Names for Common Services, Roles and Functions | The security@ mailbox convention referenced by disclosure practice |
| HackerOne, Disclosure Guidelines; HackerOne program policies and Gold Standard Safe Harbor | Private-by-default reporting, disclosure by agreement through the platform, conditional safe harbor for good-faith in-scope research, one-vulnerability-per-report and good-faith data-minimization program rules |
| Bugcrowd, program briefs and platform documentation | Scope-as-permission, VRT-based triage, one-report-per-vulnerability practice |
| disclose.io, community disclosure framework | Shared safe-harbor and policy language adopted across programs |
| MITRE, Common Weakness Enumeration (CWE) | Weakness classification used in finding records |
| CVE Program (CVE.org) and CNA Rules | CVE IDs are requested from and assigned by CVE Numbering Authorities, not self-assigned by researchers |
| Dradis, "Penetration Testing Report: What Goes In, How to Write It" (practitioner guide comparing published reports against PTES, NIST SP 800-115, OWASP, and PCI guidance) | Cross-check that the report sections used here match what published engagement reports actually contain |
| SWGDE published best-practice documents (referenced for evidence-handling overlap) | Corroboration that dated, attributed, integrity-protected evidence underpins defensible findings |


Verified entry points for the load-bearing references in the table
above, so severity and disclosure claims can be traced to their
publishers:

- FIRST — CVSS v4.0 User Guide. Severity-not-risk position, metric
  groups, and CVSS-B / -BT / -BE / -BTE nomenclature.
  https://www.first.org/cvss/user-guide.html
- FIRST — Exploit Prediction Scoring System (EPSS). Thirty-day
  exploitation-probability model and daily scores.
  https://www.first.org/epss/
- CISA — Known Exploited Vulnerabilities Catalog. Confirmed
  exploited-in-the-wild listings used as an escalation signal.
  https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- RFC 9116 — A File Format to Aid in Security Vulnerability
  Disclosure. The `security.txt` format and its required fields.
  https://www.rfc-editor.org/rfc/rfc9116
- NIST SP 800-115 — Technical Guide to Information Security Testing
  and Assessment. Assessment reporting expectations.
  https://csrc.nist.gov/pubs/sp/800/115/final
- OWASP — Web Security Testing Guide. Finding categories and
  reporting guidance. https://owasp.org/www-project-web-security-testing-guide/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

bounty-workflow - discover, scope, track, and gate a bounty submission.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/bounty_workflow.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py bounty-workflow --help
```

Sinopsis: `usage: bounty_workflow [-h] [--discover] [--scope SCOPE] [--url URL] [--out OUT] [--check CHECK] [--scope-file SCOPE_FILE] [--track TRACK] [--add TITLE URL SLA_DAYS] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py bounty-workflow --discover
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py bounty-workflow --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--discover` | — |
| `--scope SCOPE` | URL halaman program |
| `--url URL` | alias --scope |
| `--out OUT` | file scope yang ditulis |
| `--check CHECK` | host/URL untuk dicek terhadap scope |
| `--scope-file SCOPE_FILE` | — |
| `--track TRACK` | CSV ledger |
| `--timeout TIMEOUT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |

## Paket skrip — cara pakai

security-reporting - CVSS, report body, and the bounty submission gate.



Berkas alat: `scripts/security_reporting.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py security-reporting --help
```

Sinopsis: `usage: security_reporting [-h] [--vector VECTOR] [--title TITLE] [--endpoint ENDPOINT] [--summary SUMMARY] [--repro REPRO] [--impact IMPACT] [--fix FIX] [--score SCORE] [--severity SEVERITY] [--url URL] [--scope SCOPE] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py security-reporting --vector 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py security-reporting --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--vector VECTOR` | AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N |
| `--title TITLE` | — |
| `--endpoint ENDPOINT` | — |
| `--summary SUMMARY` | — |
| `--repro REPRO` | — |
| `--impact IMPACT` | — |
| `--fix FIX` | — |
| `--score SCORE` | — |
| `--severity SEVERITY` | — |
| `--url URL` | — |
| `--scope SCOPE` | — |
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
