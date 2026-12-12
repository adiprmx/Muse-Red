---
name: soc-alert-triage
description: Front-door SOC work: judging alert fidelity and severity, working cases cleanly, tuning out false positives, and escalating on evidence instead of volume. Use when working an alert queue, writing escalation criteria, or reviewing triage quality.
---

# SOC Alert Triage & Escalation
Decide what an alert is worth, prove it with evidence, and hand it on cleanly — or close it honestly — so real incidents are never lost in queue noise.

## Overview
**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Purpose | Sort incoming alerts into evidence-backed dispositions, judge severity consistently, and escalate the cases that need deeper investigation or incident response without drowning responders in noise |
| Primary anchor | NIST SP 800-61 incident handling for the escalation end: triage decides which alerts cross the threshold into declared incidents and formal handling |
| Operational anchor | SANS SOC / incident-handler material: tiered SOC operation, analyst workflow, and incident-handler practice for intake, analysis, and handover |
| Behaviour anchor | MITRE ATT&CK: technique IDs name what the adversary appears to be doing, so severity and escalation rest on observed behaviour, not on alert titles |
| Core tension | Speed versus accuracy: the queue rewards fast closure, but a fast wrong closure of a true positive costs far more than a slow correct one |
| Core discipline | Every disposition is an evidence claim: state what was checked, what it showed, and what would have changed the answer |

### What triage is, and what it is not

| Question | Answer |
|---|---|
| What is triage? | The first structured judgement on an alert: did the detection fire correctly, did the activity happen, did it succeed, and does it matter in this environment |
| What is triage not? | A full investigation, an eradication, or a verdict on attribution; triage scopes and routes, it does not finish the incident |
| What does triage produce? | A disposition, a severity judgement, a documented evidence trail, and either a closure, a tuning action, or a clean escalation |
| Who does triage? | Usually the first tier of a security operations centre (SOC), whether in-house or provided by a managed security service provider (MSSP) |
| What feeds triage? | Alerts from SIEM correlation, endpoint detection and response (EDR), identity, email, network, cloud, and data-loss tooling, plus user reports |
| What does good triage protect? | Analyst attention, which is the scarcest resource in the SOC; every false lead worked at length is time taken from a real one |

### Key terms, defined once and used consistently

| Term | Meaning |
|---|---|
| Alert | A single notification generated when a detection rule, analytic, or sensor matches activity |
| Event | An observable occurrence in telemetry; many events make up the evidence behind one alert |
| Case | The tracked unit of work that holds an alert, its evidence, timeline, and disposition |
| Incident | A confirmed event (or set of events) that meets the organisation's declaration threshold and enters formal incident handling |
| Fidelity | The signal quality of a detection: how reliably its alerts correspond to the behaviour it claims to detect, in this environment |
| Disposition | The analyst's recorded verdict on a case: true positive, benign true positive, false positive, or undetermined |
| Escalation | A documented transfer of a case to a higher tier, a specialist team, or incident response, with context attached |
| Enrichment | Context added to an alert from asset, identity, and threat intelligence sources before or during triage |
| Prevalence | How often the same activity has been seen in the estate, and whether it has previously been judged benign or malicious |
| Dwell time | The interval between an adversary's initial access and detection; triage rarely knows it, but severity judgement should ask about it |

### The triage stance

| Principle | What it means in practice |
|---|---|
| The alert is a claim, not a verdict | The rule author, the vendor severity, and the alert title are inputs to check, not conclusions to confirm |
| Read evidence before labels | Where tooling allows, look at the raw fields before the headline severity anchors the judgement |
| Separate three questions | Did the rule fire correctly? Did the activity succeed? Does it matter here? Keep the answers apart in the case notes |
| Benign needs proof too | Closing as benign requires the evidence that makes it benign, not the absence of evidence that it is malicious |
| Undetermined is honest | When the data cannot decide, escalate or record the gap; never force a closure to clear the queue |
| One case, one story | All evidence, decisions, and communications for an alert live in one case record that another analyst can replay |

## When to use

| Situation | Use this skill? | Notes |
|---|---|---|
| Working a live alert queue on shift | Yes | Workflow and first-questions tables are the working material |
| Deciding whether an alert becomes an incident | Yes | Use the severity and escalation sections; the declaration decision itself belongs to the incident process |
| Writing or revising triage procedures, runbooks, or escalation criteria | Yes | Authorization, workflow, and severity sections are the drafting base |
| Reviewing triage quality, reopened cases, or disputed closures | Yes | Use the disposition definitions, metrics, and failure-mode sections |
| Designing a false-positive tuning programme | Yes | Use the tuning loop; detection changes themselves belong to detection engineering |
| Training or assessing a new analyst | Yes | First-questions checklists and the self-check form the assessment spine |
| A confirmed incident already under formal handling | Partially | Triage is done; hand over to incident response and use this skill only for queue-side follow-up alerts |
| Deep forensic analysis of a host or image | No | That is forensic and incident response work; triage only preserves and routes the evidence |
| Writing or deploying a new detection rule | No | That is detection engineering; triage supplies the disposition data that justifies the change |
| Legal advice on breach notification or disclosure | No | Triage supplies facts and timestamps; counsel owns notification decisions |
| Threat hunting with no triggering alert | No | Hunting starts from a hypothesis; triage starts from an alert. A hunt finding becomes a case and re-enters here |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Authorization is the mandate that defines which queues an analyst may work, which actions they may take on their own authority, and which actions always need a named approver. Work outside that mandate is not initiative; it is unrecorded risk.

### The analyst mandate

| Mandate item | Must be recorded or known before the shift | Why it matters |
|---|---|---|
| Queues in scope | Which alert queues, tenants, and severities the analyst is assigned to work | Prevents both missed queues and work on queues owned by another team |
| Case ownership rule | How an alert is claimed, and that claiming makes the analyst the owner until handover | Unclaimed alerts age silently; double-claimed alerts get contradictory work |
| Closure authority | Which dispositions and severities the analyst may close without review | A first-tier analyst closing a high-severity true positive alone is a control failure |
| Escalation authority | The tiers, teams, and on-call paths the analyst may escalate to directly | Escalation that needs permission first will be delayed exactly when it matters |
| Containment request authority | Whether the analyst may request host isolation, account disablement, or session revocation, and from whom | Triage often identifies the need; the authority to execute is usually held elsewhere |
| Communication authority | Who the analyst may contact directly: asset owners, users, managers, external tenants | Unapproved contact can tip off an adversary or breach a client contract |
| Tooling access | Which consoles, log sources, and enrichment services the analyst is provisioned for | Access gaps discovered mid-case become investigation gaps |
| Shift pattern and handover | Shift boundaries, overlap, and the handover artefact expected | Cases that cross shifts are where context is most often lost |

### Actions by authority level

| Action | Analyst may do alone (typical mandate) | Always needs approval |
|---|---|---|
| Claim, enrich, and investigate a case within assigned queues | Yes | No |
| Close a case as false positive or benign true positive with evidence recorded | Yes, within severity limits set locally | High-severity closures usually need peer or lead review |
| Link cases as duplicates of a master case | Yes | No |
| Request host isolation or account disablement | Request, yes | Execution approval sits with the case owner, incident lead, or asset owner per local policy |
| Disable a user account or revoke sessions directly | Only where the mandate explicitly grants it | Any privileged, executive, or service account |
| Contact the user named in an alert | Yes, using an approved script or template | Contact where insider misuse is suspected; that route goes through management and counsel |
| Suppress a detection or add an allowlist entry | No; file the tuning ticket | Detection changes need detection-owner review and an expiry or review date |
| Declare an incident | No, unless the analyst holds that role | Declaration is a named authority decision; triage supplies the evidence pack |
| Notify external parties, customers, or regulators | No | Always counsel and management owned |
| Access data outside the case scope | No | Any expansion needs a recorded reason and approval |

### Scope and privacy limits

| Limit | Detail |
|---|---|
| Data minimisation | Inspect only the user, host, and time window the alert is about; do not browse a user's wider activity out of curiosity |
| User activity inspection | Authentication, file, and browsing records are personal data in many jurisdictions; access them for the case, record that you did, and retain only what the case needs |
| Content inspection | Reading message or document content needs a stronger justification than reading metadata; if the case does not need content, do not open it |
| Privileged users | Alerts about administrators, executives, or HR and legal staff follow the same evidence standard, with access and escalation handled more discreetly, not more loosely |
| MSSP and tenant boundaries | An analyst working multiple tenants never carries information from one tenant's case into another's, and never confirms one tenant's incident to another |
| Personal devices | Activity on a personal device under a bring-your-own-device policy is inspected only within the policy's stated management boundary |
| Retention | Case evidence is kept for the retention period in local policy and then disposed of; do not keep private copies of case material |
| No self-directed investigation | Do not investigate colleagues, acquaintances, or public figures without a case that assigns the work |

### Stop conditions

| Condition | Required behaviour |
|---|---|
| Evidence suggests insider misuse by the case's likely point of contact | Stop direct contact, preserve the case, and escalate through the alternate path in local policy |
| The alert involves the analyst's own account, team, or close contacts | Declare the conflict and hand the case to another analyst |
| Investigation would need access the mandate does not grant | Record the gap, escalate with the access request stated, and do not work around the control |
| Legal hold, disciplinary process, or law-enforcement involvement is indicated | Preserve, restrict case visibility per local policy, and route through counsel |
| The case may involve child safety or imminent harm material | Do not view or copy content; follow the organisation's immediate escalation route for that category |

## Workflow

```mermaid
flowchart LR
    A["1 · Intake and claim"] --> B["2 · Fidelity check"] --> C["3 · Context assembly"] --> D["4 · Severity judgement"] --> E["5 · Disposition"] --> F{"6 · Escalation or closure"} --> G["7 · Documentation"] --> H["8 · Feedback into tuning"]
```

The workflow has eight phases. Phases 1 to 6 run per alert; phases 7 and 8 close the loop per case and per rule.

### Phase 1: Intake and claim

1. Scan the queue before opening any single alert: look for bursts, repeats of one rule, and alerts sharing a user, host, or source address.
2. Work the queue in the order local policy sets, normally by severity and age together, not by which alert looks easiest.
3. Claim the alert in the case system so ownership is visible; an unclaimed alert is an unworked alert.
4. Read the full alert payload: rule name and description, triggering events, entities involved, timestamps, and any vendor severity or score.
5. Note the alert time, the event time, and any gap between them; a stale alert changes what evidence may still exist.
6. Check immediately whether the same entities already have an open case, and link rather than duplicate where they do.

Exit criteria: the case is owned, the alert is fully read, and related open cases are linked.

### Phase 2: Fidelity check

1. State what behaviour the detection claims to have seen, in plain language, from the rule logic or vendor description.
2. Compare the triggering events against that claim field by field: process, command line, account, destination, file, or API call.
3. Check the data itself: correct parsing, correct time zone, correct asset mapping, and no obvious duplication or replay of old events.
4. Decide provisionally whether the rule fired on what it was designed to fire on; this provisional call drives which checklist to run.
5. If the rule clearly fired on something outside its intent, record the false-positive mechanism now and still complete a light context check before closing.

Exit criteria: the analyst can say, in one sentence, what the rule saw and whether that matches its intent.

### Phase 3: Context assembly

1. Identify the asset: owner, role, criticality tier, operating system, and whether it is a server, workstation, or shared system.
2. Identify the identity: user or service account, role, privilege level, and whether the account is human, shared, or automated.
3. Pull baseline behaviour: is this activity normal for this user, this host, and this hour, based on prior telemetry, not on impression?
4. Check prevalence: first occurrence in the estate, first for this entity, or a routine repeat with prior dispositions.
5. Corroborate across sources: look for the same activity in at least one independent telemetry source where one exists.
6. Add change context: open change records, maintenance windows, deployments, vulnerability scans, and penetration test schedules covering the entities.
7. Add threat intelligence enrichment last, and treat it as a hint about the indicator, not a verdict on the case.

Exit criteria: asset, identity, baseline, prevalence, corroboration, and change context are recorded, including the ones that returned nothing.

### Phase 4: Severity judgement

1. Score the factors in the severity table in Techniques: impact, scope, confidence, asset value, data sensitivity, and adversary progression.
2. Separate confidence from impact: a high-impact, low-confidence case escalates for investigation, not for declaration.
3. Apply the local severity scheme; where this file's example scheme is used, apply its entry criteria as written, not by feel.
4. Record the deciding factors, not only the resulting level; the next analyst must be able to see why.
5. Re-judge severity whenever new evidence changes impact, scope, or confidence; record the change and the reason.

Exit criteria: a severity level is set, with the deciding factors written in the case.

### Phase 5: Disposition

1. Choose one disposition: true positive, benign true positive, false positive, or undetermined.
2. Test the benign explanation explicitly: does an authorised, expected explanation account for all of the evidence, not just part of it?
3. Test the malicious explanation explicitly: what would this activity give an adversary, and is any part of it unexplained by the benign story?
4. If neither explanation accounts for the evidence, the disposition is undetermined; do not average the two into a closure.
5. Record the disposition with the evidence references that support it, in the case, before any closure or escalation action.

Exit criteria: one disposition is recorded, with its evidence, or the case is marked undetermined with the missing evidence named.

### Phase 6: Escalation or closure

1. True positives at or above the local threshold: escalate using the escalation note structure in Techniques, within the response expectation for the severity.
2. True positives below the threshold: route to the owning team as a tracked task (account reset, host rebuild, mailbox review), not as a chat message.
3. Undetermined cases with high potential impact: escalate for investigation with the open questions listed; undetermined with low impact: hold, enrich, or re-queue per local policy, with a review time set.
4. Benign true positives and false positives: close only after the documentation phase is complete, and file the tuning ticket where the pattern is repeatable.
5. Where containment is needed, send the request with the evidence and the specific action asked for; do not assume the escalation alone implies it.

Exit criteria: the case is either with a named receiving owner who has accepted it, or closed with a complete record.

### Phase 7: Documentation

1. Write the timeline: event time, alert time, claim time, key evidence times, disposition time, and escalation or closure time, each with its time zone.
2. Write the summary in plain language: what happened, what was checked, what was decided, and what happens next.
3. Attach or reference the evidence: log extracts, screenshots, query text, and enrichment results, each labelled with source and time window.
4. Record negative results: searches that returned nothing are evidence and stop the next analyst repeating them.
5. Record every external contact made, every approval requested or granted, and every action taken on an asset or account.

Exit criteria: an analyst who has never seen the case can replay the decision from the record alone.

### Phase 8: Feedback into tuning

1. Confirm the disposition coding is accurate; tuning and metrics are only as good as these codes.
2. File or update the tuning ticket for repeatable benign or false patterns, with case examples attached.
3. Flag broken data, missing logs, or failed enrichment as platform defects, separately from detection tuning.
4. Note any runbook gap the case exposed: a missing checklist, a dead link, an access gap, and route it to the runbook owner.
5. Where the case revealed a detection gap (activity seen only by chance), raise it as a detection idea with the evidence attached.

Exit criteria: the case has fed at least one of: a tuning ticket, a platform defect, a runbook fix, a detection idea, or an explicit note that none was needed.

## Techniques

### Alert fidelity: what it means and how to judge it

Fidelity is a property of a detection in an environment, not a property of a single alert. A high-fidelity detection produces alerts that usually mean what they claim, on assets where the claim matters. A low-fidelity detection fires often on activity outside its intent, on broken data, or on behaviour so common that the alert carries no decision value.

| Fidelity signal | High fidelity looks like | Low fidelity looks like |
|---|---|---|
| Match to intent | Triggering events are exactly the behaviour the rule describes | Rule matches substrings, partial fields, or a much broader behaviour than intended |
| Disposition history | A meaningful share of alerts close as true positive or as security-relevant benign activity | Almost all alerts close as false positive with the same mechanism |
| Data quality | Fields parse correctly, assets resolve, timestamps are trustworthy | Mis-parsed fields, wrong host mapping, stale or duplicated events |
| Context completeness | Alerts arrive with user, asset, and process context attached | Analyst must reconstruct basic facts before any judgement is possible |
| Actionability | A true alert points to a concrete next step | Even true alerts leave the analyst with no defined action |
| Stability | Volume and disposition mix are steady week to week | Volume swings with unrelated changes: patch cycles, deployments, scanner schedules |

| Fidelity question | How to answer it during triage |
|---|---|
| Has this rule ever produced a true positive here? | Check disposition history for the rule in this estate, not the vendor's claim |
| What is the commonest benign mechanism? | Read the last several closed cases for the rule before judging this one |
| Is the noise from logic, data, or policy? | Logic: rule matches the wrong thing. Data: inputs are wrong. Policy: behaviour is real and common but authorised |
| Would tuning lose a real detection? | Check whether any past true positive arrived through the same pattern proposed for suppression |

### Dispositions: the four verdicts

| Disposition | Did the behaviour happen? | Was it malicious or unauthorised? | What it says about the detection | Required next step |
|---|---|---|---|---|
| True positive | Yes, as the rule describes | Yes, or credibly suspected on the evidence | The detection worked and has value | Escalate or route for response; preserve evidence; note coverage lessons |
| Benign true positive | Yes, exactly as the rule describes | No: authorised, expected, or test activity | The logic is correct; the alerting policy or context is incomplete | Close with the authorising evidence; consider a scoped tuning action |
| False positive | No: the rule matched something outside its intent, or the data was wrong | No | The detection logic, parsing, or enrichment has a defect | Close with the mechanism stated; file a defect or tuning ticket for the rule owner |
| True negative | No alert was generated, and no malicious activity occurred | No | Correct silence; not an analyst disposition on a case | Not recorded per alert; it is the background condition metrics infer, never a closure code for a fired alert |
| Undetermined | Cannot be established from available evidence | Cannot be established | The evidence, access, or telemetry is insufficient | Escalate, hold with a review time, or record a logging gap; never silently close |

Why benign true positive is its own bucket:

| Reason | Explanation |
|---|---|
| Different owner | A false positive goes to the detection engineer as a defect. A benign true positive goes to a policy decision: should this authorised behaviour alert at all, and at what priority? |
| Different fix | False positives are fixed by correcting logic or data. Benign true positives are fixed by adding context, scoping an exception, or lowering priority. Editing rule logic to hide authorised behaviour can blind a working detection |
| Different risk | Suppressing a benign pattern too broadly creates a hiding place: an adversary who mimics the authorised tool, account, or window inherits the exception |
| Different metric meaning | Counting benign true positives as false positives overstates detection defects and understates how much alert load is a policy choice the organisation can revisit |
| Different evidence | A benign closure must cite the authorisation: change record, test schedule, scanner inventory, job definition, or owner confirmation. A false-positive closure cites the matching or data defect |

Common disposition errors:

| Error | Example | Correction |
|---|---|---|
| Benign recorded as false positive | Admin runs an approved vulnerability scan; rule fires correctly; analyst closes as false positive | Benign true positive, with the scan schedule as evidence |
| False positive recorded as benign | Rule matched a domain as a substring of an unrelated URL; analyst closes as benign | False positive; the behaviour the rule targets never happened |
| Failed attack recorded as false positive | Brute-force attempts all failed; analyst closes as false positive because nothing succeeded | True positive, failed attempt; success is a severity factor, not the disposition test |
| Suspicious recorded as true positive without evidence | Alert title sounds serious; analyst escalates with no corroboration | Undetermined until evidence supports suspicion; escalate for investigation, labelled as such |
| Everything uncertain closed as benign | Queue pressure turns "cannot tell" into "probably fine" | Undetermined exists precisely for this; use it and set a review time |

### First questions: authentication anomalies

Applies to: impossible or unusual travel, brute force, password spraying, repeated MFA prompts or failures, dormant account activity, privilege or password changes outside process.

| Step | Evidence to pull first | Pivot questions | Fast benign explanations to rule out |
|---|---|---|---|
| Confirm the events | Identity provider sign-in log: result, source address, device, client, MFA outcome, for the full window, not only the alerted event | Did any attempt succeed? Which account, from where, on what device? | Corporate VPN or proxy exit making locations appear foreign |
| Establish success | Successful sign-ins interleaved with failures; session and token issuance records | Was there a success after failures, a new MFA registration, or a token granted to a new client? | User travelling, with matching calendar, manager confirmation, or helpdesk ticket |
| Check account context | Account type, privilege, dormancy, owner, recent password and MFA changes | Is this a service account authenticating interactively? A dormant account waking up? | User on a new device or after a phone replacement, with helpdesk contact |
| Look sideways | Same source address against other accounts; same account from other addresses | Is this one user targeted, or one source spraying many accounts? | Password manager or mail client retrying with an old password after a change |
| Check what followed | Actions taken by any successful session in the following window | Mailbox rules, consent grants, group changes, or data access after sign-in? | Scheduled sync clients and mobile mail producing repeated failures |
| Decide | Disposition and severity from success, privilege, and follow-on activity | Failed attempts only, or an authenticated adversary? | Benign story must explain the source, the timing, and the failures together |

### First questions: EDR and malware alerts

Applies to: malware detection, suspicious process execution, credential dumping behaviour, process injection, defence tampering, ransomware behaviour notes.

| Step | Evidence to pull first | Pivot questions | Fast benign explanations to rule out |
|---|---|---|---|
| Read the process tree | Full parent-child chain with command lines, signer, hashes, and user context | What launched this, and what did it launch? Does the chain make sense for the user? | Signed administrative tooling: remote management, software deployment, backup agents |
| Verify the detection target | Which behaviour or file the engine flagged, and its verdict category | Behaviour, reputation, or signature? Blocked, quarantined, or only observed? | Security testing, red team activity, or a scheduled detection-validation exercise on record |
| Check prevalence | Hash and behaviour prevalence in the estate and in the vendor console | First seen here, or present on many hosts with the same deployment source? | A business application whose installer or updater behaves like a dropper |
| Inspect follow-on activity | Network connections, file writes, persistence actions, and credential access attempts after the flagged event | Did anything happen after the flag, or did the activity stop at the blocked action? | Developer activity: compilers, debuggers, and scripts producing suspicious-looking chains |
| Check the host role | Asset role, user role, and whether the flagged tool fits either | Would this user, on this host, ever legitimately run this? | IT administration from a designated admin workstation using dual-use tools |
| Decide | Disposition from behaviour evidence, not from the malware family name in the title | Confirmed malicious behaviour, authorised dual-use activity, or a matching defect? | Benign story must name the tool, its owner, and its business purpose |

### First questions: phishing user reports

Applies to: user-reported suspicious email, helpdesk phishing referrals, automated phish-button submissions, mailbox rule or forwarding alerts with an email trigger.

| Step | Evidence to pull first | Pivot questions | Fast benign explanations to rule out |
|---|---|---|---|
| Preserve the message | Original message with full headers from the mailbox or gateway, not a screenshot or a forward | Is the preserved copy the message as delivered, with headers intact? | A forwarded copy of a real phishing example used in training |
| Check delivery scope | Gateway and mailbox search: who else received the same message, and who opened or clicked | One target or a campaign? Any replies, clicks, or credential submissions? | A legitimate bulk sender with poor authentication hygiene: marketing mail failing checks |
| Analyse the lure | Sender authentication results, display-name versus address, link destinations, attachment types | Does the message ask for credentials, payment changes, or secrecy? | Internal phishing simulation on the published schedule |
| Check authentication outcomes | Sign-in logs for recipients in the window after delivery | Any successful sign-in from an unusual source after a click? | A real vendor or bank notification the user found unfamiliar |
| Check mailbox artefacts | New inbox rules, forwarding, delegates, or consent grants for reporting and clicking users | Was a rule created to hide replies or forward mail out? | User's own pre-existing rules misread as new |
| Decide | Disposition per message and per user outcome, recorded separately | Delivered phish closed as one case, or per-user compromise cases linked to it? | Benign story must explain sender, content, and authentication results together |

### First questions: network detections

Applies to: command-and-control indicators, DNS anomalies, beaconing, scanning, data transfer alerts, IDS and NDR detections, firewall and proxy alerts.

| Step | Evidence to pull first | Pivot questions | Fast benign explanations to rule out |
|---|---|---|---|
| Identify both endpoints | Internal host and owner; external destination ownership, category, and first-seen date | Who owns each end, and is the destination shared infrastructure? | Content delivery, cloud, or software-update infrastructure with rotating addresses |
| Characterise the traffic | Volume, frequency, duration, protocol, and whether connections succeeded | One failed lookup, or a sustained successful pattern? How much data moved, in which direction? | Authorised vulnerability scanning, asset discovery, or monitoring health checks |
| Check the process or service | Host telemetry tying the traffic to a process, service, or scheduled job | Which process generated this, and does it explain the destination? | Backup, replication, or telemetry upload jobs on their normal schedule |
| Check indicator quality | Source of the indicator, its age, and whether it is an exact match or a substring or shared-hosting match | Is this indicator specific, or does it match a domain used by many tenants? | Threat feed entries that are stale, overly broad, or based on shared infrastructure |
| Look for corroboration | Endpoint, proxy, DNS, and flow records for the same host and window | Do independent sources agree, or does only one sensor see this? | Security research, threat intelligence collection, or sandbox detonation traffic from a known system |
| Decide | Disposition from endpoint plus traffic evidence together | Malicious channel, authorised service, or an indicator-quality false positive? | Benign story must explain destination, process, volume, and timing |

### First questions: cloud control-plane alerts

Applies to: cloud audit log detections, IAM changes, new keys or roles, policy changes, logging changes, public exposure changes, unusual API calls.

| Step | Evidence to pull first | Pivot questions | Fast benign explanations to rule out |
|---|---|---|---|
| Read the audit record | Full cloud audit event: principal, source, API action, target resource, result, and request parameters | Who or what called which API, on which resource, and did it succeed? | Infrastructure-as-code deployment roles making planned changes |
| Identify the principal | Human user, assumed role, service account, or managed identity; its normal scope and owners | Does this principal normally make this call, from this source? | Automation: provisioning, scaling, backup, or policy-remediation pipelines |
| Check change context | Deployment pipelines, change records, and recent releases touching the account or subscription | Is there a release or change that produces exactly this call pattern? | A cloud provider managed service acting under its own principal |
| Assess blast radius | What the change grants or exposes: privilege, network access, data access, logging reduction | Did this weaken a control, widen access, or only rearrange resources? | Console exploration by an engineer with no change in effective access |
| Check for concealment | Logging, alerting, or audit configuration changes near the event | Was anything done to reduce visibility at the same time? | Cost or lifecycle automation deleting genuinely unused resources |
| Decide | Disposition from principal, change record, and effect together | Unauthorised change, authorised change alerting by design, or a rule matching normal automation? | Benign story must cite the pipeline, change, or owner, not only the principal name |

### First questions: DLP alerts

Applies to: data loss prevention alerts for email, endpoint, cloud storage, and web upload channels; sensitive data movement detections.

| Step | Evidence to pull first | Pivot questions | Fast benign explanations to rule out |
|---|---|---|---|
| Identify the data | Classification matched, pattern type, sample context permitted by policy, and volume | What data class, how much, and is the match a real document or a pattern collision? | Test data, templates, or documents containing example values that match the pattern |
| Identify the channel and destination | Channel (mail, upload, sync, removable media), destination ownership, and whether it is internal, partner, or personal | Where was the data going, and is that destination approved for this data class? | Approved transfer to a partner, auditor, regulator, or customer under contract |
| Identify the actor and business context | User, role, project, ticket, or process the transfer belongs to | Does this user handle this data, for this destination, in their normal work? | HR, legal, finance, or migration activity with a documented business process |
| Check the match quality | Whether the detection matched content, metadata, or a fingerprint, and its confidence indicators | Exact document fingerprint, or a generic pattern that fires on ordinary documents? | Documents that legitimately contain identifiers: invoices, statements, identity documents in an HR workflow |
| Assess policy intent | The policy the alert enforces and its owner | Is this policy aimed at exfiltration, at mis-addressing, or at records handling? | A user sending their own data (payslip, contract) through an approved route the policy does not model |
| Decide | Disposition separating data sensitivity, authorisation, and channel risk | Unauthorised disclosure, authorised transfer alerting by design, or a pattern false positive? Route suspected disclosure to the privacy and incident path, not a quiet closure | Benign story must cite the business process and the destination approval |

### Context assembly in depth

| Context source | What to pull | What it changes | Limit or trap |
|---|---|---|---|
| Asset inventory and CMDB | Asset role, owner, criticality, data classes, exposure (internal, internet-facing) | Severity: the same behaviour on an identity server and a test workstation are different cases | Inventory data is often stale; a mismatch between inventory and observed behaviour is itself a finding to record |
| Identity context | Role, privilege tier, manager, employment status, account type | Whether the activity fits the person's job, and how much a compromise would grant | Role titles lag reality; verify privilege from group membership and entitlements, not from the title |
| Behaviour baseline | Prior sign-ins, processes, destinations, and volumes for this user and host | Whether this is novel, rare, or routine for this entity | Baselines built from short windows mislabel monthly and quarterly processes as anomalies |
| Prevalence in the estate | Count of hosts or users showing the same activity in a defined window | One host suggests targeting or a local cause; many hosts suggest a deployment, a campaign, or a broken rule | Estate-wide prevalence can also mean estate-wide compromise; prevalence lowers suspicion only when a benign mechanism is identified |
| Corroboration | The same activity in a second, independent source: EDR plus proxy, identity log plus cloud audit | Confidence: two agreeing sources support a firmer disposition and severity | Sources that share one underlying feed are not independent; note when corroboration is really the same data twice |
| Change and maintenance records | Changes, releases, scans, tests, and maintenance windows covering the entities and window | The commonest single source of benign explanations | Absence of a change record does not prove malice; informal work happens. Presence of a record does not prove the specific activity was part of it |
| Threat intelligence | Indicator reputation, known campaign or tool associations, first-seen and last-seen dates | Priority and pivot direction: where to look next | Intel describes the indicator, not your case. Reputation can be stale, shared-infrastructure noise is common, and a clean reputation never clears observed malicious behaviour |
| Business calendar | Payroll runs, audits, migrations, marketing sends, enrolment or closing periods | Explains volume and sensitivity spikes in DLP, mail, and access alerts | Calendar explanations must still match the specific user, data, and destination |

Enrichment discipline:

| Rule | Detail |
|---|---|
| Enrich in a fixed order | Identity and asset first, baseline and prevalence second, change context third, external intel last; cheap local facts settle most cases |
| Record enrichment failures | A lookup that timed out or a source with no data is recorded as a gap, not silently skipped |
| Time-box enrichment | Set a local working limit per severity; when the box expires, decide on what exists or escalate as undetermined |
| Do not enrich forever on low severity | A low-impact case closed late with perfect context is worse than a prompt, adequately evidenced closure |
| Treat automated enrichment as unverified | Auto-populated fields (owner, criticality, reputation) are claims to spot-check on any case that will be escalated |

### Severity judgement

Severity is a judgement about impact and urgency, made from factors, recorded with reasons, and revised as evidence arrives. It is not the vendor's label copied into the case, and it is not a measure of how interesting the alert looks.

| Factor | Low end | Middle | High end | Evidence source |
|---|---|---|---|---|
| Impact if true | Nuisance or policy noise | Single user or host affected, recoverable | Service degradation, data loss, or destructive effect in progress | Alert content, asset role, observed effects |
| Scope | One event, one entity | Several events or entities, contained population | Multiple systems, shared services, or spreading | Linked cases, prevalence check |
| Confidence | Weak match, single source, plausible benign story untested | Behaviour confirmed, intent unclear | Behaviour confirmed, success confirmed, benign story excluded | Fidelity check, corroboration |
| Asset value | Test, development, or low-sensitivity system | Business-important workstation or server | Identity, payment, safety-related, or primary revenue system | Asset inventory, criticality tier |
| Data sensitivity | Public or internal data only | Confidential business data | Regulated personal, health, payment, or authentication data | Data classification, DLP context |
| Adversary progression (ATT&CK) | Reconnaissance or a single blocked attempt | Execution, persistence, privilege escalation, or defence evasion established | Lateral movement, collection, exfiltration, or impact behaviour observed | ATT&CK mapping of observed behaviour |
| Success | Attempt blocked or failed | Partial success, unclear effect | Activity succeeded and access or change persists | Result fields, follow-on activity |
| Exposure and urgency | Internal only, no time pressure | Time-sensitive if spreading | Active, ongoing, or with a notification clock potentially running | Timestamps, ongoing activity check |

How to combine the factors:

| Practice | Detail |
|---|---|
| The highest credible factor leads | One high-end factor (confirmed exfiltration, identity-system compromise) sets the floor for severity; do not average it away with low factors |
| Confidence gates the action, not the concern | High impact with low confidence means escalate for investigation at high priority, while labelling confidence honestly |
| Severity and priority are different | Severity describes the case; priority describes its order against other cases given staff and time. Record both where the local system separates them |
| Re-judge on new evidence | A severity set at intake and never revised is a known failure pattern; revisions are recorded, not overwritten silently |
| Vendor severity is an input | Note it, then set local severity from local factors; where they differ, the case note says why |

#### Example severity scheme (example only — adopt or adapt locally)

The scheme below is an example, in the same way incident-response guidance presents example schemes: it is a starting template for a local scheme, not a standard, not a NIST or SANS requirement, and not a promise about any real organisation's response times. Any response expectation in it is illustrative and must be replaced with locally agreed values before use.

| Level | Entry criteria (any one is enough) | Operational effect (example) |
|---|---|---|
| Sev1 | Confirmed compromise of identity infrastructure; confirmed exfiltration of regulated data; destructive activity in progress; critical service down from a security cause | Page the incident lead and on-call responders immediately; open a bridge; notify management through the agreed path; counsel engaged for notification assessment; frequent stakeholder updates |
| Sev2 | Confirmed compromise of a server or privileged account, contained; malware executed with persistence on an important asset; cloud change that materially weakened a control | Page or directly assign to the second tier; incident declaration considered by the named authority; management informed; regular updates until contained |
| Sev3 | Confirmed low-impact true positive: single workstation malware cleaned, single account compromise with no privilege and no data access confirmed; suspicious activity needing same-shift investigation | Assigned to a named analyst or second-tier queue for same-shift work; no bridge; updates in the case and at handover |
| Sev4 | Blocked attempts, low-confidence detections needing review, policy violations with no compromise indicated | Worked in queue order; closed with disposition and tuning feedback; no paging |

What changes operationally per level (example scheme):

| Change | Sev1 | Sev2 | Sev3 | Sev4 |
|---|---|---|---|---|
| Paging | Immediate page to incident lead and responders | Page or direct assignment to second tier | No page; queue assignment | No page; queue order |
| Bridge or war room | Opened | Opened if declared an incident | Not opened | Not opened |
| Management notification | Immediate, through the agreed path | Prompt, same shift | At handover or daily summary | In routine reporting |
| Counsel involvement | Engaged at once for notification assessment | Engaged if data or declaration is in question | On request | No |
| Update cadence | Set by incident lead; short and stated | Stated in the case; at least per shift | At handover | At closure |
| Closure authority | Incident lead after formal closure | Second-tier lead | Analyst with peer review per local rule | Analyst |

### Escalation criteria

Escalation is a transfer of ownership with evidence attached. Escalate on criteria, not on anxiety, volume, or how long an analyst has been stuck without progress to show.

| Destination | Escalate when | Do not escalate when |
|---|---|---|
| Second tier (L2) | Disposition is undetermined after first-tier checks; behaviour is confirmed but scope is unclear; the case needs log sources, access, or techniques outside the first-tier mandate; the same entities keep generating related alerts | The case is fully evidenced and closable at first tier; escalation is being used to avoid writing the closure note |
| Third tier / specialists (L3, DFIR, threat intelligence, platform teams) | Evidence suggests hands-on adversary activity, novel tooling, or estate-wide scope; a detection or logging defect blocks all triage of a class; specialist tooling (memory, disk, malware analysis) is required | A single routine true positive follows a known playbook with a known outcome |
| Incident response (declaration) | Evidence meets the organisation's incident declaration threshold: confirmed compromise, confirmed or credibly suspected data access or exfiltration, destructive activity, or loss of a critical service from a security cause | Suspicion without corroboration: escalate for investigation first, labelled as undeclared, so the declaration decision is made on evidence |
| Management | A Sev1 or Sev2 condition exists; a decision is needed that the SOC cannot take (service shutdown, executive account action, external statement); a notification clock may be running | Routine queue statistics or single low-severity cases with no decision attached |
| Legal / counsel | Personal data breach is confirmed or credibly suspected; extortion or ransom contact; law-enforcement contact; employee investigation implications; disclosure duties under contract or regulation may apply | As a substitute for technical investigation; counsel receives facts and questions, not a request to triage |
| Asset or system owner | A true positive needs owner action: rebuild, patch, credential reset, business validation of activity | The owner is being asked to decide whether activity was malicious; that is the analyst's judgement to make and record |
| User's manager or HR | Only through the path local policy defines, typically for insider-misuse or policy cases, and usually via management, not directly from the analyst | Never as an informal shortcut to verify an alert about a user |

The declaration threshold, tied to NIST SP 800-61:

| Point | Detail |
|---|---|
| What NIST frames | NIST SP 800-61 covers incident handling: organisations define what constitutes an incident, analyse and prioritise, and move qualifying events into formal handling. Rev. 2 (2012) set out the classic four-phase handling lifecycle; Rev. 3 (April 2025) is the current edition and reframes incident response within the NIST Cybersecurity Framework 2.0 |
| What triage owns | The evidence pack for the declaration decision: what happened, what is confirmed versus suspected, scope so far, data involved, and what is still unknown |
| What triage does not own | The declaration itself, unless the analyst holds that authority; notification decisions; external statements |
| The practical test | Would a reasonable incident lead, reading only this case record, have enough to declare or to decline? If not, the escalation is not ready |
| Undeclared escalation is valid | "Escalated for investigation, not yet an incident" is a precise and useful state; it gets responders working without starting formal clocks prematurely |

Breach-notification triggers at concept level:

| Concept | Detail |
|---|---|
| Clocks exist and start on awareness | Several regimes start a notification clock when the organisation becomes aware of a qualifying breach, not when investigation finishes. Triage timestamps are therefore evidence with legal weight; record them exactly |
| GDPR example | Under GDPR Article 33, a controller notifies the supervisory authority without undue delay and, where feasible, not later than 72 hours after becoming aware of a personal data breach, unless the breach is unlikely to result in a risk to individuals. Whether a given case qualifies, and when awareness began, are counsel-owned determinations |
| Other regimes differ | Sector rules, other jurisdictions, and customer contracts set their own thresholds and clocks, some shorter. Triage never assumes the GDPR example is the only or the longest clock |
| The analyst's duty | Surface the possibility early, with facts: data classes, subjects, window, and confirmation state. A late escalation that hides a possible clock is a serious triage failure |
| What never happens | The analyst does not decide that notification is or is not required, does not contact a regulator, and does not reassure a customer about notification; all three belong to counsel and management |

### Handover quality: the escalation note

A good escalation note lets the receiver start work immediately and trust what has already been done.

| Element | Content required |
|---|---|
| One-line summary | What happened, to whom or what, in plain language, without the alert title copied as the summary |
| Disposition and confidence | Current verdict (or undetermined), and what would change it |
| Severity and deciding factors | Level set, and the two or three factors that decided it |
| Timeline | Event, alert, claim, and key evidence times, with time zone |
| Entities | Users, hosts, addresses, resources, and data classes involved, with identifiers copied exactly |
| Evidence checked | Sources consulted, what each showed, and the queries or filters used where re-running them matters |
| Negative results | What was searched and found clean or empty |
| Benign explanations tested | Which were ruled out and by what evidence; which remain open |
| Actions already taken | Contacts made, approvals requested, containment requested or applied, cases linked |
| Open questions | Numbered, each with why it matters and what evidence would answer it |
| Specific ask | The exact decision, access, or investigation the receiver is being asked for |

Shift handover discipline:

| Practice | Detail |
|---|---|
| Handover is an artefact, not a conversation | A written handover list in the case system: open cases, state, next action, and watch items. Conversation supplements it; it never replaces it |
| Every open case has a next action | "Monitoring" is not a next action. State what will be checked, by when, and what result would escalate it |
| New owner acknowledges | The incoming analyst confirms receipt of Sev1 and Sev2 items explicitly; silence is not acceptance |
| Watch items are named | Rules storming, sensors down, pending approvals, and expected re-alerts are handed over as first-class items |
| No case lives only in chat | Anything agreed in chat or on a call is written into the case before the shift ends |
| Overlap is for questions | Use shift overlap to challenge weak dispositions and unclear notes, not only to transfer them |

### Case handling

| Practice | Detail |
|---|---|
| Claim means ownership | The claiming analyst owns progress, documentation, and handover until another analyst or tier accepts the case |
| One case, one story | One alert cluster about one activity gets one case. Splitting one activity across unlinked cases destroys scope; merging unrelated activity destroys the record |
| Timeline entries are contemporaneous | Entries are written as work happens, timestamped, and never silently edited later; corrections are new entries that reference the old |
| Evidence attachment discipline | Every attachment is labelled with source, collection time, time window, and collector. Raw extracts are preferred over screenshots; screenshots are labelled with what they show and when |
| Identifiers are copied exactly | Account names, hostnames, addresses, hashes, and case IDs are copied from the source, never retyped from memory; a mistyped identifier sends the next analyst to the wrong entity |
| SLA clocks, described generically | Organisations set their own acknowledgement and response expectations per severity in local policy. This skill sets none: any numbers in a local scheme are local agreements, not industry standards, and cases should record which clock applied and whether it was met |
| Clock honesty | Clocks are not paused, reclassified, or severity-downgraded to make reporting look better; a missed expectation is recorded and explained |
| Queue hygiene: aging | Aged cases are reviewed on a cadence: every open case is either progressing, waiting on a named party with a chase date, or escalated. Nothing ages silently |
| Queue hygiene: cherry-picking | Working only easy closures while hard cases age is a measurable pattern (closure mix versus case age) and a lead-review item, not a personal style |
| Duplicates | A duplicate is linked to the master case and closed as duplicate with the link recorded; the evidence in the duplicate is preserved or copied before closure |
| Linked cases | Related but distinct cases (per-user compromise cases under one phishing campaign) stay separate, linked both ways, with the relationship stated in each |
| Reopening | A closed case that re-alerts or is contradicted by new evidence is reopened or superseded by a linked new case, with the reason recorded; reopen rate is a quality metric, not an embarrassment to hide |
| Waiting states | A case waiting on a user, owner, or approver records who, since when, and the chase date; waiting is a state with an owner, not a pause button |

### The false-positive tuning loop

Disposition data is the tuning programme's primary input. Every closure code either improves a detection or, if coded carelessly, teaches the programme the wrong lesson.

| Loop step | Action | Output |
|---|---|---|
| 1. Collect | Aggregate dispositions per rule over a defined window: volume, disposition mix, common benign mechanisms, common defect mechanisms | A ranked list of rules by analyst load and by defect rate |
| 2. Classify the cause | For each candidate rule, separate logic defects, data defects, and benign-policy volume; they have different fixes and owners | Cause recorded on the tuning ticket |
| 3. Choose the fix type | Suppression, allowlist or exception, or detection-logic change, per the comparison table below | A proposed change with scope, owner, and expiry or review date |
| 4. Test before release | Replay the change against historical events, including past true positives for the rule; confirm the true positives still fire | Test evidence attached to the ticket |
| 5. Release with a ticket | The change ships under a change or tuning ticket referencing the cases that justify it; never as an undocumented console edit | An auditable change record |
| 6. Measure after | Compare volume and disposition mix for the same rule over a comparable window after the change | Before and after figures on the ticket |
| 7. Review or expire | Exceptions and suppressions are reviewed at their expiry; renewed only with fresh disposition evidence | No permanent silent exceptions |

Suppression versus allowlist versus logic change:

| Fix type | What it does | Best for | Risk | Control for the risk |
|---|---|---|---|---|
| Suppression | Stops alerts for a defined pattern (source, host, time window) from reaching the queue, usually for a fixed period | Scanner windows, maintenance, a known noisy source while a real fix is built | The pattern is broader than intended and hides real activity from the same source; suppressions are forgotten and become permanent | Narrowest possible scope, mandatory expiry, volume monitoring on the suppressed pattern |
| Allowlist / exception | Declares a specific entity, hash, account, path, or destination as expected for this rule | Stable authorised behaviour: a named scanner, a backup agent, a deployment role | Adversary mimicry: an attacker using the allowlisted tool, account, or path inherits the pass; stale entries outlive the system they described | Exact-match values only, named owner, expiry or review date, alerting on allowlist hits at low priority instead of silence where the platform supports it |
| Detection-logic change | Edits the rule itself: fields, thresholds, correlation window, added conditions, severity | Logic defects, overly broad matching, missing context conditions | Breaking the detection: a change that fixes noise can also remove the only coverage for a technique | Version control, peer review, regression replay against past true positives, staged rollout |
| Data fix | Repairs parsing, mapping, enrichment, or a broken log source feeding the rule | False positives whose mechanism is wrong data, not wrong logic | None to detection intent, but slow if misrouted to the detection team | Route to the platform owner with example events attached |
| Retirement | Disables a rule with no remaining decision value | Rules that never produced a true positive, duplicate vendor content, detections superseded by better ones | A coverage gap nobody notices until an incident | ATT&CK coverage note on the ticket: which technique loses coverage and what, if anything, replaces it |

Tuning discipline:

| Rule | Detail |
|---|---|
| Tune with a ticket, not from memory | Every change cites case examples. A change justified by "it is always noise" with no cases attached is rejected |
| One change at a time per rule | Bundled changes make before and after measurement meaningless |
| Measure before and after | FP rate per rule is computed the same way on both sides of the change, over comparable windows, and recorded on the ticket |
| Review cadence is scheduled | Tuning review happens on a set cadence owned by the SOC lead and detection owner together; it is not squeezed in when the queue allows |
| Analysts propose, owners dispose | The triaging analyst supplies evidence and a recommendation; the detection owner approves and ships. Analysts do not edit production rules from the queue |
| Emergency suppression still expires | A same-day suppression to survive a storm gets the shortest expiry and a ticket before the shift ends |

When NOT to tune:

| Situation | Why not | Correct action instead |
|---|---|---|
| The source is low fidelity by design | Some sources (raw IDS signatures, threat-feed matches) are hunting inputs, not queue alerts; tuning them into silence wastes the signal | Re-route the source to a hunting or risk-scoring queue instead of the alert queue |
| The sensor or log source is broken | A rule firing on garbage data is a platform defect; tuning the rule hides the defect and corrupts other rules using the same data | Fix the data; record the affected window as a visibility gap |
| The pattern produced a recent true positive | The same pattern carries real detections; suppressing it trades a known loss for queue comfort | Add context conditions or lower priority; keep the pattern visible |
| Volume is high but dispositions are mostly true positive | That is not noise; that is workload from real activity, possibly an ongoing campaign or an unaddressed root cause | Escalate the pattern itself as a problem; staff or automate the handling, do not tune away evidence |
| The benign mechanism is not understood | Tuning against an unexplained pattern can suppress the one alert that mattered | Investigate to a mechanism first; tune only against a named mechanism |

### Metrics that are actually measurable

Every metric below is defined with its start and end points, because the same acronym is measured differently in different SOCs. A metric without a stated definition is a number waiting to be gamed.

| Metric | Precise definition | What it is for | Gaming failure mode |
|---|---|---|---|
| MTTD (mean time to detect) | Mean interval from the earliest known event time of confirmed incidents to the time the organisation's tooling or staff first detected the activity. State which detection point is used | Detection coverage and telemetry quality over time | Improves artificially if incident start times are recorded late, or if only fast-detected incidents are counted. Report the incident set it was computed over |
| MTTA (mean time to acknowledge) | Mean interval from alert creation in the case system to the alert being claimed by an analyst | Queue responsiveness and staffing fit | Improves if alerts are auto-claimed by tooling or claimed without work starting. Pair with time-to-first-evidence, not used alone |
| MTTR (mean time to respond / resolve) | Ambiguous acronym: define locally as either detection-to-containment or alert-to-closure, and state which. This file uses alert creation to case closure when it appears without qualification | Overall handling speed per severity band | Improves if cases are closed early and reopened later, or if hard cases are reclassified to lower severities. Always read with reopen rate |
| FP rate per rule | For one rule in one window: closures coded false positive divided by all closures for that rule. State whether benign true positives are counted separately (they should be) | Tuning priority and detection quality per rule | Improves if analysts code false positives as benign to protect a rule, or if volume is suppressed without fixing the mechanism. Audit disposition coding on a sample |
| Escalation rate | Escalations divided by cases worked, per tier and per analyst cohort, over a defined window | Whether tiers are balanced: very low can mean over-closing; very high can mean under-skilling or under-authority at the first tier | Improves cosmetically if analysts close borderline cases instead of escalating. Read with reopen rate and quality review results |
| Reopen rate | Cases reopened (or superseded for the same activity) divided by cases closed, over a defined window | Closure quality: the closest thing triage has to a correctness signal | Can be suppressed by opening unlinked new cases instead of reopening. Link discipline in case handling is the control |
| Aging profile | Count and proportion of open cases by age band and severity | Queue health and cherry-picking detection | Improves if old cases are bulk-closed before reporting. Bulk closures are reported as their own line item |
| Disposition mix | Share of closures in each disposition code, per rule and per queue | Detects coding drift and rules whose character has changed | Meaningless if codes are optional; mandatory disposition coding is the precondition for every other metric here |

Metric rules:

| Rule | Detail |
|---|---|
| Report distributions, not only means | A mean hides the long tail where incidents live; report a median and a high percentile alongside any mean |
| Segment by severity and rule | Estate-wide averages blend Sev1 handling with Sev4 noise and describe neither |
| Never set a target on a single metric | A closure-speed target without a reopen-rate guardrail buys speed with correctness |
| State the window and the set | Every reported figure names its period, its case set, and its definition version |
| Metrics review dispositions, not people first | Per-analyst figures are for coaching and workload balance, reviewed with context; used as a league table, they teach gaming within a month |

### Communications

| Audience | What they need | Form | Cadence discipline |
|---|---|---|---|
| Receiving tier or responder | The full escalation note (see Handover quality) | Case record | At escalation; updates in the case, not in side channels |
| SOC lead / duty manager | Severity, scope, decisions needed, queue impact | Short structured update | Per severity scheme and whenever severity changes |
| Management | Plain-language impact: what is affected, what is being done, what decision is needed, when the next update comes | Approved internal channel | As the local scheme sets for the severity; never improvised per analyst |
| Asset owner | What was found on their system, what action is asked of them, by when, and the case reference | Case-linked message or ticket | At the point the action is needed |
| Affected user | What they must do or stop doing, in plain language, without technical detail they cannot act on | Approved template or script | Once, clearly; repeated analyst improvisation confuses and can tip off |
| Customer or tenant (MSSP) | Contract-defined notification: what was detected in their environment, its status, and the next update time | Contract channel and format | Exactly as the contract states; the analyst never invents a customer commitment |

Plain-language summary rules:

| Rule | Detail |
|---|---|
| Lead with effect, not tooling | "A staff account signed in from an unusual location and read mailbox data" informs; "EDR alert 4521 fired" does not |
| Separate known, suspected, and unknown | Three short lists beat one confident paragraph that blends them |
| Name the next update time | Every stakeholder update ends with when the next one arrives, even if the update is "no change" |
| No blame, no speculation stated as fact | A ticket or update never attributes motive to a user, never names a suspected insider as a fact, and never states attribution of an attack as established when it is inferred |
| Assume the record will be read later | By auditors, counsel, the affected user under a records request, or a court. Write every line to survive that reading |
| Keep speculation labelled | Hypotheses belong in the case as hypotheses, clearly marked, because they guide investigation. The failure is presenting them as findings |

What never goes in a ticket:

| Never write | Why | Write instead |
|---|---|---|
| Speculation stated as fact ("user is stealing data") | It becomes the record, may be disclosable, and prejudices every later reader | The observed activity, the policy it may breach, and the escalation made |
| Blame or commentary on a user's competence | Unprofessional, disclosable, and irrelevant to the decision | The factual action and its context |
| Passwords, secrets, or full personal data extracts | Tickets are widely readable and long-lived | References to where the material is held under proper control |
| Personal opinions about other teams or vendors | They outlive the case and poison handovers | The operational fact: what was requested, when, and what happened |
| A closure reason of "no action needed" with no evidence | It is indistinguishable from an unworked case | The evidence checked and the benign or defect mechanism found |

MSSP and customer communication at survey level:

| Point | Detail |
|---|---|
| Contracts define the channel | Notification content, format, timing, and severity language for a tenant follow that tenant's contract and runbook, which override generic templates |
| Tenant isolation in language | Updates name only that tenant's assets and data; no comparative references to other tenants, ever |
| Severity language is mapped | Internal severity and the customer's severity vocabulary are mapped in the tenant runbook; the analyst uses the customer's terms in customer-facing text |
| Evidence sharing is scoped | Artefacts shared with a customer are that customer's artefacts, reviewed before sending; raw multi-tenant exports never leave the SOC |

### Analyst failure modes

These are system-shaped failures, not character flaws. Each has a structural counter; willpower is not a control.

| Failure mode | Mechanism | Tell in the work | Structural counter |
|---|---|---|---|
| Alert fatigue | Sustained high volume of low-fidelity alerts degrades attention and normalises dismissal; each closure teaches the analyst that alerts are usually nothing | Closure times collapse; notes get shorter as the shift progresses; one rule's alerts are closed unread | Fix fidelity at the source (tuning loop), rotate analysts off the noisiest queues, and have leads sample closures from late in long shifts |
| Automation bias | Over-trusting automated verdicts, enrichment scores, or auto-closure recommendations because they are usually right | Analyst repeats the tool's verdict in the note without citing independent evidence | Require one independently checked evidence item per disposition; sample auto-enriched cases for review |
| Anchoring on the first hypothesis | The alert title, vendor severity, or first pivot becomes the story, and later evidence is fitted to it | The close note restates the alert title; contradictory evidence is absent from the record | Read raw fields before titles where possible; write one competing hypothesis in the case before deciding |
| Confirmation bias | After forming a benign (or malicious) view, the analyst searches only for supporting evidence | Queries all point one way; the "what would change my answer" question was never asked | Before closing, spend a deliberate moment asking what evidence would reverse the disposition, and check for it |
| Closing to clear the queue | Closure count becomes the visible measure of a good shift, so undetermined cases are forced into benign closures | Benign rate spikes near shift end; reopen rate rises days later | Pair closure counts with reopen rate in every review; leads re-open and coach, without blame, on sampled cases |
| Base-rate neglect | A vivid recent incident makes every similar alert look like the start of another one | Escalation rate spikes after a publicised incident, on unchanged evidence quality | Severity factors are scored from the case's own evidence; leads calibrate in review |
| Availability and recency in prevalence | "This rule is always noise" persists after the rule or the estate has changed | Dispositions cite reputation instead of this case's evidence | Fidelity checks read recent disposition history, not reputation; tuning reviews re-baseline per rule |
| Diffusion at handover | Open items are assumed to be someone else's problem across a shift boundary | Handover lists shrink; watch items vanish between shifts | Written handover artefact with explicit acknowledgement for high severities |
| Expertise overconfidence | Experienced analysts skip steps on familiar rules, which is where changed behaviour hides | Short notes specifically on the most familiar rules | Checklists apply to every instance of a class, not only to unfamiliar ones; peer sampling includes senior work |

Self-protection practices that are also quality practices:

| Practice | Detail |
|---|---|
| Rotate high-volume queues | No analyst spends an entire shift on the noisiest queue where rotation is possible |
| Take the break structure seriously | Fatigue effects are measurable within a shift; skipped breaks show up later as closure quality, not as effort |
| Escalate overload as a fact | A queue that exceeds staffing is a management datum; reporting it with numbers is part of the job, not a complaint |
| Debrief hard cases | A short team review of a missed or disputed case, focused on the system conditions, prevents both repetition and blame |

## Tooling

> [!TIP]
> Tooling is described by function and documented behaviour. No console closes a case; the analyst's recorded judgement does.

| Function | Tool class | Documented behaviour relied on | Cautions |
|---|---|---|---|
| Case management | SOAR or ITSM case platform (for example Splunk SOAR, Microsoft Sentinel incidents, ServiceNow Security Incident Response) | Holds the case record, ownership, timeline, disposition codes, SLA clocks, and linked cases in one auditable place | Disposition coding must be mandatory, or metrics and tuning lose their input data |
| Log analytics and alerting | SIEM platform (for example Splunk Enterprise Security, Microsoft Sentinel, Elastic Security, IBM QRadar) | Centralises logs, runs correlation and analytics rules, and presents alerts with the triggering events | Field parsing and asset mapping quality decide triage quality before the analyst starts; verify both on any disputed alert |
| Endpoint telemetry and response | EDR platform (for example CrowdStrike Falcon, Microsoft Defender for Endpoint, SentinelOne) | Records process trees with command lines, network connections, and file activity; supports host isolation and file quarantine from the console | Isolation and response actions are approval-gated in most mandates; telemetry depth varies by licence and sensor health |
| Identity telemetry | Identity provider and directory audit logs (for example Microsoft Entra ID sign-in and audit logs, Okta System Log) | Record sign-ins, MFA outcomes, token issuance, privilege changes, and application consents | Retention and detail vary by licence tier; some investigations are bounded by what the tier keeps |
| Email analysis | Secure email gateway and mailbox audit (for example Microsoft Defender for Office 365, Proofpoint, Mimecast) | Message trace, header and authentication results, delivery scope search, and mailbox rule and forwarding audit | Preserve the original message with headers before any remediation deletes it |
| Network telemetry | NDR, proxy, DNS, and flow platforms (for example Zeek-based tooling, commercial NDR) | Connection, DNS, and protocol logs tying hosts to destinations with volume and timing | Encrypted traffic limits content inspection to metadata; record conclusions at metadata confidence |
| Cloud audit | Cloud provider audit trails (for example AWS CloudTrail, Azure Activity Log, Google Cloud Audit Logs) | API-level record of principal, action, resource, source, and result across the control plane | Audit delivery can lag; a missing event in the first minutes is not proof the action did not happen |
| Data protection | DLP platform (for example Microsoft Purview DLP and comparable endpoint, email, and cloud DLP) | Matches content against classification and pattern policies per channel and records policy, actor, and destination | Pattern matches need the match-quality check in Techniques; a pattern hit is not automatically sensitive data |
| Threat intelligence | Intelligence platforms and feeds, plus open reputation services | Indicator context: associations, first and last seen, infrastructure relationships | Reputation is a hint with an age; record the source and date of any intel relied on in a disposition |
| Detection content format | Sigma rules with sigma-cli / pySigma | Sigma is a vendor-neutral YAML format for log detections; conversion produces target-platform queries | A converted rule still needs local field mapping and false-positive review before it earns queue placement |
| Enrichment automation | SOAR playbooks and enrichment integrations | Auto-attaches asset, identity, prevalence, and reputation context to alerts on creation | Automated enrichment is unverified input; spot-check it on any case being escalated |
| Knowledge base | Runbook and known-error repository | Holds first-questions checklists, benign-mechanism notes per rule, and escalation paths | A runbook nobody updates after a case is a runbook decaying; phase 8 of the workflow feeds it |

Terminal and data-handling work in triage:

| Task | Realistic work | Note |
|---|---|---|
| Extract a case evidence set | Export the alert's triggering events and related log extracts from the SIEM into the case as files | Record the exact query, time window, and time zone used, so the extract can be reproduced |
| Verify an artefact hash | Compute a SHA-256 digest of a flagged file or attachment copy and compare it with the console value | Work on a copy in an approved analysis location; never execute a flagged file to "see what it does" |
| Normalise timestamps | Convert mixed-source timestamps into the case time zone and record the offset applied | Clock and zone errors are a common false timeline; state the zone on every timeline entry |
| Count prevalence | Run a count query for the same indicator, process, or destination across the estate for a defined window | Record the window and the count; "seen elsewhere" without a number is not prevalence evidence |
| Check a rule's history | Query closure records for one rule over a defined window and tally disposition codes | This is the fidelity check's data source; do the tally from records, not from memory |

## Evidence & reporting

Use one structure throughout: Evidence -> Finding -> Path.

| Element | Content required |
|---|---|
| Evidence | The log extract, audit record, telemetry view, or document relied on, with its source system, time window, time zone, and how it was obtained |
| Finding | What the evidence establishes about the alert, stated at the confidence the evidence supports, with the disposition it drives |
| Path | How the finding was reached and what follows: the checks run, the benign and malicious explanations tested, and the closure, routing, or escalation the finding produces |

### Evidence standards for triage

| Standard | Detail |
|---|---|
| Source is named | Every evidence item names its system of record; "the logs show" without a source is not evidence |
| Window is stated | Every extract states its start, end, and time zone; an unbounded claim ("no other activity") without a window is not a negative result |
| Raw over rendered | Attach raw event extracts where the platform allows; screenshots supplement, they do not replace, because they cannot be re-queried |
| Negative results are recorded | Searches that returned nothing are listed with their query scope; they bound the finding and save duplicate work |
| Enrichment is labelled | Intel and auto-enrichment items are marked with source and retrieval time, and are never restated as observed facts |
| User statements are attributed | "The user reports they were travelling" is recorded as a report, with who confirmed it and how, not as an established fact |
| Evidence survives closure | Closing a case never deletes its evidence; retention follows local policy and any legal hold |

### Triage reporting products

| Product | Audience | Timing | Contents |
|---|---|---|---|
| Case record | The SOC, responders, auditors | Contemporaneous with the work | Alert, evidence, timeline, disposition, severity, actions, and outcome, per the workflow |
| Escalation note | Receiving tier, specialists, incident response | At escalation | The full structure in Techniques: summary, disposition, evidence, negatives, open questions, specific ask |
| Shift handover list | Incoming shift | Every shift boundary | Open cases with next actions, watch items, pending approvals, and expected re-alerts |
| Stakeholder update | Management, asset owners, customers per contract | Per severity scheme and at severity changes | Plain-language effect, action under way, decision needed, next update time |
| Tuning ticket | Detection owner | At closure of a repeatable pattern | Rule, cause classification, case examples, proposed fix type, scope, owner, and expiry |
| Weekly or monthly triage summary | SOC leadership | On the reporting cadence | Volumes, disposition mix, metric set from Techniques with definitions stated, aging profile, and top tuning items |

### Writing rules for triage records

| Rule | Reason |
|---|---|
| Write for the replay reader | The test of a case note is whether an analyst who never saw the alert can replay the decision from it alone |
| Facts, inferences, and hypotheses are separated and labelled | Later readers, including counsel and auditors, must see what is proven and what was working theory |
| Confidence words are used precisely | Confirmed, probable, possible, and unknown are different claims; pick the one the evidence supports |
| Times always carry a zone | A mixed-zone timeline is a false timeline |
| Identifiers are copied, never retyped | One wrong character in a hostname, account, or hash invalidates the trail that follows it |
| Closure notes name the mechanism | "Benign: approved scanner, change record referenced" or "False positive: rule matched a substring, defect ticket raised" — never "benign" or "FP" alone |
| Corrections are additive | A wrong entry is corrected by a new entry that references it; the record shows the correction, which is what makes it trustworthy |

## Defence notes

Triage quality is a defensive control. Every pattern below was learned from cases that passed through a queue.

| Lesson from triage work | Defensive change it implies |
|---|---|
| Valid accounts make malicious activity look ordinary (ATT&CK T1078) | Phishing-resistant MFA, conditional access on privilege and novelty signals, and rapid session revocation as a rehearsed action |
| Credential access behaviour is an early, high-value signal (T1003) | EDR coverage verified on all endpoints, alerting on credential-store access, and credential hygiene that limits what one host can yield |
| Persistence is cheap and varied (T1547, T1053, T1543) | Baselining and alerting on new autostart entries, tasks, and services, with triage checklists that always ask the persistence question |
| Defence evasion often starts with the tools themselves (T1562.001) | Tamper protection on security tooling, and alerting on agent stoppage or log-source silence as a first-class detection |
| Phishing remains a primary entry path (T1566) | A one-step user reporting route, rapid delivery-scope search, and mailbox-artefact checks as a standard triage path |
| Exfiltration rides ordinary services (T1567, T1048) | Egress visibility, DLP policies tuned with disposition data, and triage questions that always establish destination ownership |
| Cloud control-plane changes are high leverage (for example T1098, account manipulation) | Alerting on IAM and logging changes with change-record correlation, and least-privilege deployment roles |
| Low-fidelity rules consume the attention real alerts need | A funded tuning loop with disposition data, per-rule FP rates, and expiry on every exception |
| Logging gaps decide what triage can prove | Log coverage and retention treated as detection requirements, with silence monitoring on critical sources |
| Severity inflation destroys the paging signal | Entry criteria per level, calibration in review, and protection of the highest level for cases that meet it |

Outdated or weak practice to flag, not to copy:

| Practice | Status |
|---|---|
| Closing alerts to meet a closure-count target with no quality pairing | Known gaming pattern; any speed measure without a reopen or quality guardrail degrades correctness |
| Treating vendor severity as local severity | Vendor scores know nothing of local asset value, data, or context; local judgement from factors is the standard this skill teaches |
| Permanent suppressions and allowlists with no owner or expiry | Exceptions accumulate into blind spots; expiry and review are the control |
| Triage by alert title and enrichment score alone | Automation bias institutionalised; at least one independently checked evidence item per disposition is the minimum |
| Severity schemes copied from another organisation without local entry criteria | A scheme is a local agreement about paging, staffing, and authority; copied numbers describe someone else's SOC |

## Common mistakes

| Mistake | Consequence | Correct approach |
|---|---|---|
| Closing as benign because no malicious evidence was found | Absence of evidence is treated as evidence of absence; real cases close quietly | Benign requires the authorising evidence; otherwise the disposition is undetermined |
| Recording benign true positives as false positives | Tuning effort is aimed at rule logic that is not broken, and policy volume is hidden | Use the disposition definitions; benign activity gets context or policy fixes |
| Escalating on volume or vendor severity alone | Responders are flooded, paging loses meaning, and real Sev1 cases compete with noise | Escalate on criteria and factors, with the evidence pack attached |
| Writing the escalation as "please investigate" with no work shown | The receiver repeats all triage work, doubling handling time | Use the escalation note structure; show checks, negatives, and the specific ask |
| Investigating only the alerted event | Follow-on activity (success after failures, actions after sign-in) is missed, and scope is understated | Always check what happened before and after the triggering event in the same window |
| Trusting enrichment and intel as verdicts | Stale reputation and wrong asset data become recorded facts | Enrichment is a hint; verify the items the disposition depends on |
| Re-typing identifiers from memory | The next analyst investigates the wrong user, host, or hash | Copy identifiers from the source system into the case |
| Letting cases age without a state | Aged cases surface during incidents as unworked true positives | Every open case has an owner, a next action, and a chase date |
| Cherry-picking easy closures | Hard cases age, metrics flatter the shift, and risk concentrates in the old queue | Leads review closure mix against case age; queue order follows severity and age |
| Tuning from memory without a ticket | Untracked suppressions accumulate and cannot be measured or expired | Every change is ticketed, scoped, tested, measured, and given an expiry |
| Severity downgrade to stop a clock or a page | Reporting improves while risk is unchanged; trust in the scheme collapses | Clocks and severity changes are recorded with reasons and reviewed |
| Putting speculation or blame in the ticket | The record prejudices later readers and may be disclosable | Facts, labelled hypotheses, and the escalation made; nothing else |
| Contacting a suspected insider directly | Evidence is destroyed and the analyst exceeds the mandate | Stop, preserve, and escalate through the alternate path in local policy |
| Assuming a closed peer case covers this alert | Distinct activity hides inside a similar-looking case | Link cases explicitly and state the relationship; close as duplicate only when it is one |
| Skipping handover detail at shift end | Incoming analysts re-triage or miss watch items | Written handover artefact with explicit acknowledgement for high severities |

## Worked walkthrough

Authorized lab only: a synthetic alert set in a training tenant
or exported JSON, test identities, and no production containment
actions. The goal is one complete triage: alert in, disposition
and escalation note out, with every claim tied to evidence.

> [!NOTE]
> The alert below is invented lab data with documentation-range
> addresses. The script only reads a local file and prints a
> triage worksheet; it touches no SIEM, EDR, or identity system.

### Step 1 — Create the lab alert

Save as `lab-alert.json`. It models an impossible-travel style
authentication alert with the context fields triage needs.

```json
{
  "alert_id": "LAB-2026-001",
  "rule": "Impossible travel - successful sign-in",
  "severity": "medium",
  "user": "lab.user@example.test",
  "events": [
    {"time": "2026-01-01T09:00:00Z", "src_ip": "192.0.2.10",
     "country": "ID", "result": "success", "mfa": "push-approved"},
    {"time": "2026-01-01T09:20:00Z", "src_ip": "198.51.100.20",
     "country": "NL", "result": "success", "mfa": "push-approved"}
  ],
  "asset": {"host": "LAB-WS-01", "criticality": "standard"},
  "known_benign": ["corporate VPN egress in NL since 2025-11"]
}
```

### Step 2 — Assemble context mechanically first

Save as `triage_worksheet.py`. It computes the time gap, lists
what is known, and — more importantly — what is still missing
before a disposition is defensible.

```python
#!/usr/bin/env python3
"""Build a triage worksheet from one lab alert JSON file."""
import json
import sys
from datetime import datetime
from pathlib import Path

def parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))

def main(path: str) -> int:
    alert = json.loads(Path(path).read_text())
    events = sorted(alert["events"], key=lambda e: e["time"])
    gap_min = (parse(events[-1]["time"]) - parse(events[0]["time"])
               ).total_seconds() / 60
    countries = {e["country"] for e in events}
    print(f"alert {alert['alert_id']}: {alert['rule']}")
    print(f"user={alert['user']} severity={alert['severity']}")
    print(f"events={len(events)} gap_minutes={gap_min:.0f} "
          f"countries={sorted(countries)}")
    print("known benign context:")
    for item in alert.get("known_benign", []):
        print(f"  - {item}")
    print("still to verify before disposition:")
    for question in [
        "Does the second source IP belong to the documented VPN egress range?",
        "Was the MFA push approved on the user's enrolled device?",
        "Any mailbox rule, token grant, or password change after sign-in?",
        "Does EDR on the asset show matching logon activity?",
        "Has the user confirmed travel or VPN use via a known channel?",
    ]:
        print(f"  [ ] {question}")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "lab-alert.json"))
```

```bash
python3 triage_worksheet.py lab-alert.json
```

Expected shape: a 20-minute gap across two countries, which is
the alert's claim — and a checklist that prevents closing it on
that claim alone.

### Step 3 — Corroborate in a second source

In the lab tenant, check the same user and window in one
independent source: identity sign-in logs for the MFA device and
result, VPN gateway logs for the NL egress address, and EDR for
logon activity on `LAB-WS-01`. Record each result verbatim with
its timestamp; "checked, nothing found" is evidence only when
the query and window are written down.

| Check | Benign outcome | Escalating outcome |
|---|---|---|
| Source IP ownership | Documented VPN egress range | Unknown hosting or residential proxy range |
| MFA result | Approved on enrolled device, number match | Push approved with no device match, or MFA fatigue pattern |
| Post-sign-in actions | None | Mailbox rule, OAuth grant, password or MFA change |
| Endpoint corroboration | Logon matches user activity | No endpoint activity, or token use from a second host |
| User confirmation | Confirms via known channel | Denies, or unreachable within the SLA |

### Step 4 — Disposition and escalation note

Write the disposition from the table, not from the alert title:

- All benign outcomes: **benign true positive** — the travel was
  real in the data, explained by VPN egress. Tuning action:
  allow-list the documented egress range in the rule, with the
  change ticket referenced.
- Any escalating outcome: **true positive** (or undetermined if
  checks are still pending), escalate with the note below.
- Rule fired on wrong data (stale geo-IP, duplicated event):
  **false positive**, with the data defect named for detection
  engineering.

```text
Escalation note — LAB-2026-001
User: lab.user@example.test  Asset: LAB-WS-01
Claim: successful sign-ins ID 09:00Z and NL 09:20Z, MFA push both.
Verified: <source IP ownership result, MFA device result,
post-sign-in action check, EDR result, user contact result —
each with query window and timestamp>
Disposition: <true positive / benign true positive /
false positive / undetermined> because <evidence, not severity>
Requested action: <session revoke / password reset / monitor>
```

### Step 5 — Close the loop

File the worksheet, queries, and note with the case; record the
tuning action or the reason none was taken; and confirm no lab
artefact (test user session, exported alert) remains in any
production queue. The walkthrough is complete when a second
analyst can re-derive the disposition from the filed evidence
without asking the first analyst anything.

## Self-check

- [ ] Mandate confirmed: queues, closure authority, escalation paths, and approval-gated actions known for this shift
- [ ] Every worked alert was claimed, so ownership was visible while it was in progress
- [ ] Fidelity checked before disposition: the analyst can state what the rule saw and whether that matches its intent
- [ ] Three questions kept separate: rule fired correctly, activity succeeded, activity matters here
- [ ] Context assembled: asset, identity, baseline, prevalence, corroboration, and change context recorded, including empty results
- [ ] First-questions checklist for the alert class was run, not improvised
- [ ] Severity set from factors, with deciding factors recorded, and revised when evidence changed
- [ ] Example severity schemes and response expectations labelled as local examples, never presented as standards
- [ ] Disposition is one of true positive, benign true positive, false positive, or undetermined, with its mechanism and evidence stated
- [ ] Benign closures cite the authorising evidence; false-positive closures cite the logic or data defect
- [ ] Undetermined cases were escalated or given a review time, never silently closed
- [ ] Escalations contain the full note: summary, timeline, evidence, negatives, open questions, and a specific ask
- [ ] Possible notification clocks were surfaced to management and counsel early, as facts, without the analyst deciding notification
- [ ] Privacy limits observed: only the user, host, and window the case needed were inspected
- [ ] Timeline entries are contemporaneous, timestamped with a zone, and corrections are additive
- [ ] Identifiers in the case are copied exactly from source systems
- [ ] Duplicate and linked cases are recorded both ways with the relationship stated
- [ ] Repeatable noise produced a tuning ticket with case examples, a proposed fix type, and an expiry
- [ ] Metrics quoted anywhere carry their definition, window, and case set
- [ ] Stakeholder text is plain language, separates known from suspected from unknown, and contains no blame or speculation stated as fact
- [ ] Handover artefact written, with a next action per open case and explicit acknowledgement for high severities
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- NIST SP 800-61 Rev. 2, Computer Security Incident Handling Guide (2012): the classic incident-handling lifecycle (Preparation; Detection and Analysis; Containment, Eradication and Recovery; Post-incident Activity), incident definitions, and prioritisation factors. Withdrawn 3 April 2025.
- NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile (April 2025): current NIST incident response guidance, reframing incident response within the NIST Cybersecurity Framework 2.0 functions (Govern, Identify, Protect, Detect, Respond, Recover). DOI 10.6028/NIST.SP.800-61r3.
- NIST Cybersecurity Framework 2.0 (CSF 2.0, 2024): the function structure Rev. 3 maps incident response onto, including the Detect and Respond functions most relevant to triage.
- SANS Institute, SOC and incident-handler material: the SANS SOC survey series (annual survey of SOC staffing, alert volume, and operational challenges), SANS incident handler training and the Incident Handler's Handbook tradition (tiered handling, PICERL operational sequencing), and SANS whitepapers on SOC metrics and analyst workflow, cited at survey and course level rather than for any single statistic.
- MITRE ATT&CK, Enterprise matrix: tactic and technique names and IDs used for behaviour mapping in severity and escalation, including T1078 (Valid Accounts), T1110 (Brute Force), T1003 (OS Credential Dumping), T1566 (Phishing), T1547 (Boot or Logon Autostart Execution), T1053 (Scheduled Task/Job), T1543 (Create or Modify System Process), T1562.001 (Impair Defenses: Disable or Modify Tools), T1098 (Account Manipulation), T1567 (Exfiltration Over Web Service), and T1048 (Exfiltration Over Alternative Protocol).
- MITRE, 11 Strategies of a World-Class Cybersecurity Operations Center (2022): SOC strategy, metrics, and analyst-development practice, including treatment of alert quality and SOC operating models.
- Regulation (EU) 2016/679 (GDPR), Article 33: notification of a personal data breach to the supervisory authority without undue delay and, where feasible, not later than 72 hours after becoming aware of it, unless the breach is unlikely to result in a risk to the rights and freedoms of natural persons; Article 34 covers communication to affected individuals.
- SigmaHQ, Sigma specification and rule repository: vendor-neutral detection rule format, including the falsepositives field convention that documents known benign triggers per rule — the format-level expression of the benign true positive concept.
- Richards J. Heuer Jr., Psychology of Intelligence Analysis (CIA, 1999): structured analytic techniques, including Analysis of Competing Hypotheses, and the cognitive-bias treatment (anchoring, confirmation bias) adapted in the failure-modes section.
- Splunk, Microsoft, Elastic, and IBM QRadar product documentation: documented behaviour of SIEM alerting, case and incident objects, disposition and status handling, and SLA tracking relied on in the Tooling section, described at function level.
- CrowdStrike, Microsoft Defender for Endpoint, and SentinelOne product documentation: documented EDR telemetry (process trees, command lines, network connections) and response actions (host isolation, quarantine) relied on in the Tooling section.
- AWS CloudTrail, Microsoft Entra ID, Okta System Log, Azure Activity Log, and Google Cloud Audit Logs documentation: documented audit record fields (principal, action, resource, source, result) relied on for identity and cloud control-plane triage.
- Vendor-neutral SOC practice literature on disposition taxonomy: the true positive / benign true positive / false positive distinction as used across SIEM and detection-engineering practice, where a benign true positive denotes activity that occurred as the rule describes but was authorised, and a false positive denotes a rule or data defect.

- NIST, *Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management* (SP 800-61 Rev. 3) — canonical DOI
  landing page for the current lifecycle guidance cited above.
  https://doi.org/10.6028/NIST.SP.800-61r3
- NIST, *The NIST Cybersecurity Framework (CSF) 2.0* (CSWP 29) —
  Govern/Identify/Protect/Detect/Respond/Recover structure that
  Rev. 3 maps triage and escalation onto.
  https://doi.org/10.6028/NIST.CSWP.29
- MITRE, *11 Strategies of a World-Class Cybersecurity Operations
  Center* (2nd edition) — SOC structure, metrics, and analyst
  workflow practice behind the tuning and metrics sections.
  https://www.mitre.org/news-insights/publication/11-strategies-world-class-cybersecurity-operations-center
- MITRE ATT&CK, *Enterprise Matrix* — tactic/technique IDs used
  for behaviour mapping in severity and escalation notes.
  https://attack.mitre.org/matrices/enterprise/
- SigmaHQ, *Sigma Rules* documentation — the `falsepositives`
  field convention: known benign triggers documented per rule to
  help analysts triage, not parsed by converters.
  https://sigmahq.io/docs/basics/rules.html
- Regulation (EU) 2016/679 (GDPR), Articles 33–34 — 72-hour
  breach-notification clock that bounds escalation timing where
  personal data is involved.
  https://eur-lex.europa.eu/eli/reg/2016/679/oj

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

soc-alert-triage - turn a raw alert into a decision.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/soc_triage.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py soc-triage --help
```

Sinopsis: `usage: soc_triage [-h] [--out OUT] [--evidence EVIDENCE] alert`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py soc-triage <alert>
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py soc-triage --evidence ./evidence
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
