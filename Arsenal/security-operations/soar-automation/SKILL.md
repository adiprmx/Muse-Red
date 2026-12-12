---
name: soar-automation
description: Designing SOAR playbooks and SOC automation: enrichment, triage automation, human-in-the-loop approval gates, and the guardrails that keep automation safe. Use when building or reviewing a playbook or automating a SOC workflow.
---

# SOAR & SOC Automation
Connect the SOC's tools into playbooks that enrich, triage, and — only inside explicit guardrails — act, so analysts spend their judgement on the cases that need it instead of on copy-paste labour.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Purpose | Design, build, test, and govern SOAR playbooks and SOC automation that remove repetitive analyst labour, speed enrichment and containment, and stay safe when inputs are wrong, sources disagree, or integrations fail |
| Primary anchor | NIST SP 800-61 incident handling lifecycle: automation serves preparation, detection and analysis, containment, eradication and recovery, and post-incident activity — it does not replace the lifecycle or the humans accountable for it |
| Other anchors | SANS SOC and automation whitepapers at survey level; vendor documentation for Splunk SOAR, Palo Alto Cortex XSOAR, and Microsoft Sentinel automation; MITRE ATT&CK for naming the behaviours a playbook responds to |
| Core tension | Speed versus blast radius: the same playbook that contains an incident in seconds can isolate the wrong host, disable the wrong account, or block a business-critical domain in seconds, at machine scale |
| Core discipline | Automate the boring, gate the dangerous: enrichment and evidence gathering run freely, destructive actions run behind human approval, allowlists, caps, and a kill switch |

SOAR — security orchestration, automation, and response — is the layer that connects a SOC's separate tools so they can be driven as one workflow. A SIEM detects and correlates. An EDR sees and can act on endpoints. An identity provider owns accounts and sessions. A ticketing or case system owns the work record. None of them, alone, performs the sequence an analyst performs: notice the alert, look up the asset, check the user, query reputation for the indicators, look for related activity, decide, act, document. SOAR exists to run that sequence — or the safe parts of it — as a defined, repeatable, auditable playbook.

Orchestration is the connection part: integrations (called apps, connectors,
or integrations depending on the platform) expose the actions of other tools —
query, enrich, isolate, block, open a ticket, post a message — to the playbook
engine over those tools' APIs. Automation is the execution part: a trigger
(a new case, a field change, a schedule, a manual launch) starts a playbook,
which calls those actions in sequence and in parallel, branches on the
results, and writes outcomes back to the case. Response is the part that
changes state in the real environment, and it is the part that needs gates.

A playbook is therefore not a script with a nicer editor, although scripts are
one way to build automation. A script run from an analyst's laptop acts with
that analyst's credentials, in that moment, under their eyes. A playbook runs
unattended, at any hour, with a standing service account, triggered by data
that may be malformed, stale, or attacker-influenced. That difference —
unattended, privileged, data-driven — is why this skill spends as much space
on authorisation, guardrails, testing, and failure modes as on design
patterns. The engineering is easy compared to the safety case.

SOAR is also not detection content. Writing a correlation rule decides what
the SOC notices; writing a playbook decides what the SOC does about it. The
two disciplines meet — a noisy detection multiplied by an eager playbook is a
self-inflicted denial of service — but they are reviewed, tested, and owned
differently. A playbook review asks: what can this do, with whose credentials,
on what trigger, bounded by what limits, approved by whom, logged where, and
stopped how?

Finally, SOAR is not a headcount argument. The honest value case is narrower
and stronger: the SOC has queues of high-volume, highly standardised work —
phishing reports, indicator enrichment, asset lookups — where analysts perform
the same lookups in the same order hundreds of times, and where delay is pure
loss because nothing about the lookup needs a human. Automating that work
returns minutes to investigation. Automating judgement calls returns
incidents. The maturity ladder and candidate-selection method in this skill
exist to keep a programme on the right side of that line.

## When to use

- A SOC queue contains high-volume, repetitive cases whose handling steps are
  already performed the same way every time, and analysts are the bottleneck.
- Enrichment lookups (asset, identity, reputation, prevalence) are done
  manually and inconsistently, so case quality depends on who picked it up.
- A specific workflow — phishing triage, indicator enrichment, account
  compromise response — needs to be standardised into a playbook.
- An existing playbook needs review: it acts too broadly, fails silently,
  retriggers, or has outgrown its original approval.
- Containment latency matters and a bounded, approval-gated action (host
  isolation, session revocation) is being considered for automation.
- A new tool is being onboarded and its actions need to be exposed to the
  SOC's existing workflows through a connector.
- Automation metrics are being reported and need an honest basis: coverage,
  precision of auto-closures, false-action rate, time saved.
- A platform migration or connector upgrade is planned and regression risk to
  running playbooks must be assessed.
- An automation incident has happened — a wrong action, a loop, a runaway
  bulk job — and the guardrails need redesign, not just an apology.

When NOT to automate:

- The process is not yet stable manually. If analysts handle a case type three different ways, a playbook will encode one arbitrary way and scale the disagreement. Document and settle the manual process first.
- The case type is low-volume and high-judgement: targeted intrusions, fraud investigations, insider-risk matters. Automation may enrich these; it must not disposition them.
- The proposed action is irreversible or business-critical and no approver
  with real authority is available in the loop. A gate nobody staffs is a
  delay, not a control — and pressure will build to remove it.
- The data the decision depends on is unreliable in this environment: an
  asset inventory nobody trusts cannot drive automated isolation.
- The only justification is a vendor demonstration or a headcount target.
  Both produce playbooks that look busy and quietly misfire.
- The environment cannot yet log automated actions end to end. Unlogged
  automation is unaccountable automation; fix observability first.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Automation is not analysis. A playbook acts on production systems with real,
> standing credentials: it can isolate hosts, disable accounts, reset
> passwords, revoke sessions, block indicators at the perimeter, and close
> cases in the system of record. Every one of those is an action that, done by
> a person without authority, would be a disciplinary or legal problem. The
> authorisation model must therefore be settled before the first playbook is
> built, not retrofitted after the first mistake.

The authorisation gate has four parts.

First, ownership. Every playbook has a named owner — a person or role
accountable for what it does, its review date, and its retirement. A playbook
with no owner is decommissioned, not inherited. Ownership is recorded in the
playbook's metadata and in the SOC's automation register, alongside its
trigger, its actions, its credential set, and its approver group.

Second, action-tier approval. Playbooks are approved by tier of their most
dangerous action, not by their average action:

| Tier | Action class | Examples | Approval to build and deploy |
|---|---|---|---|
| 0 | Read-only | Queries, enrichment, lookups, case notes | SOC automation lead or senior analyst |
| 1 | Record-changing | Case creation, assignment, tagging, notification | SOC team lead |
| 2 | Reversible containment | Session revocation, indicator block with expiry, password reset | SOC manager, with the affected service owner informed |
| 3 | Disruptive | Host isolation, account disablement, blocking shared or business-critical indicators | SOC manager plus the asset or service owner, under change control |

A playbook that enriches (tier 0) and also isolates (tier 3) is a tier 3
playbook for approval, review, and change purposes, however rarely the
isolation branch runs.

Third, change control. Playbooks are production code. Changes follow the
organisation's change process proportionately: version control where the
platform supports export, peer review of logic changes, test evidence for
behaviour changes, and a recorded deployment. Emergency changes (disabling a
misbehaving playbook, tightening a cap) are pre-authorised for the on-call
automation owner — stopping automation must never wait for a change board.

Fourth, credential authority. The SOAR platform's service accounts are among
the most powerful identities in the estate: one platform holding credentials
that can act in the EDR, the identity provider, the firewall, and the case
system is a single point of total compromise. Each integration gets its own
credential, scoped to the actions the playbooks actually use, stored in the
platform's credential vault, rotated on schedule, and reviewed like any other
privileged account. A connector that demands an unrestricted administrator
key is a procurement finding, not a configuration detail.

Audit duties follow from the same logic. Every automated action must be
attributable: which playbook version, triggered by which event or case, using
which credential, took which action, on which target, with what result, and
— where a human approved — approved by whom. If the audit trail cannot answer
those questions for a given action, the playbook is out of scope for that
action tier until it can.

Scope limits to state explicitly for any programme:

- Which environments the platform may act on (production, or production plus
  named staging tenants) and which it may never touch.
- Which asset classes are excluded from automated action entirely — domain
  controllers, executive and break-glass accounts, safety or clinical or
  operational-technology systems, as applicable to the organisation.
- Which indicators are allowlisted and therefore never auto-blocked, and who
  owns that list.
- The maximum scope of any single run: records touched, hosts isolated,
  accounts disabled, before the run must stop and ask.
- Data handling: what case data and indicators may be sent to external
  enrichment services, under the organisation's intelligence-sharing and
  privacy rules. An indicator lookup is a disclosure; some indicators
  (internal hostnames, user identifiers) must not leave the estate.

## Workflow

```mermaid
flowchart LR
    A["1 · Candidate selection"] --> B["2 · Manual process documentation"] --> C["3 · Design"] --> D["4 · Build"] --> E["5 · Test with fixtures"] --> F["6 · Staged rollout"] --> G["7 · Monitoring"] --> H["8 · Review and retirement"]
```

### Phase 0 - Candidate selection

Inventory the queue before writing anything. For each candidate workflow,
record observed volume over a representative period, the steps analysts
actually perform, the variation between analysts, the decisions involved, and
the most dangerous action in the flow. Score candidates by volume multiplied
by standardisation, divided by blast radius — the method is detailed in the
Techniques section. Pick one or two high-scoring candidates for the first
builds. A programme that starts with the hardest workflow teaches the
organisation to fear automation; a programme that starts with phishing
enrichment teaches it to trust the register, the gates, and the metrics.

Exit criteria: a ranked candidate list with evidence, a named owner per
selected candidate, and the action tier of each candidate recorded.

### Phase 1 - Manual process documentation

Before designing the playbook, document the manual process as it is actually
performed — not as the procedure wiki claims. Shadow analysts, read closed
cases, and capture: the trigger, each lookup in order, the exact fields
consulted, the thresholds analysts apply (including the unwritten ones), the
branch points, the communications sent, and how the case is closed. Capture
the exceptions too: the asset with no owner, the reputation source that is
often down, the domain that must never be blocked.

Exit criteria: a step-by-step runbook a competent analyst could follow to
reproduce the manual outcome, including exception handling, signed off by the
analysts who do the work.

### Phase 2 - Design

Turn the runbook into a playbook design on paper or in the platform's visual
editor as a draft: trigger definition, inputs and their validation,
enrichment steps and their ordering, decision points with explicit
thresholds, action steps with their tier and gate, error handling for every
external call, deduplication and correlation logic, and the case write-back
(what the analyst will see, in what fields). Decide at design time what the
playbook will not do, and write that down. Decide the caps, timeouts, and
expiry values now; they are design decisions, not tuning afterthoughts.

Exit criteria: a reviewed design with thresholds, gates, caps, and failure
behaviour explicit, approved at the tier the design's actions require.

### Phase 3 - Build

Build in a development or staging environment wherever the platform supports
one. Use the platform's native constructs — visual blocks, decision nodes,
sub-playbook calls — before reaching for custom code, because the next
maintainer must be able to read the logic. Parameterise environment-specific
values (queues, groups, thresholds, endpoints); never hardcode an approver's
name or a production URL inside logic. Give every step a name that states its
purpose, and annotate decision nodes with the threshold and its reason. Build
the audit write-back as part of the playbook, not as a later reporting
exercise.

Exit criteria: the playbook runs end to end in the build environment against
test inputs, and a second engineer can read it and explain every branch.

### Phase 4 - Test with fixtures

Test with recorded fixtures and simulation before any live trigger: replay
representative historical cases (true positives, false positives, edge cases,
malformed inputs) with integration responses mocked or recorded, and verify
the playbook reaches the intended branch and takes only the intended actions.
Test the failures deliberately: enrichment source down, source timing out,
sources disagreeing, target asset missing, approver not responding, duplicate
trigger for the same case. Tabletop the destructive branches with the
approvers who will staff the gate. The test set becomes the regression set
for every future change and connector upgrade.

Exit criteria: fixture results recorded, failure behaviour verified as fail
closed, approvers have seen and exercised the gate, and sign-off at the
playbook's tier.

### Phase 5 - Staged rollout

Roll out in stages, each with an observation period: first in shadow mode
(the playbook runs, enriches, and records what it would do, but takes no
action and closes nothing), then live for one queue, shift, or case subtype,
then general. Keep the manual path available throughout; analysts must be
able to work a case the old way the moment automation misbehaves. Announce
each stage to the analysts who will live with it, with the kill-switch
procedure attached.

Exit criteria per stage: error rate, override rate, and sampled decision
quality within the bounds set at design time, or the stage does not advance.

### Phase 6 - Monitoring

Run the playbook like a production service, because it is one. Monitor run
volume, success and failure rate, step-level errors, integration latency and
availability, approval wait times and timeouts, actions taken by type and
target, and auto-closure sampling results. Alert the automation owner on
anomalies: a sudden volume spike, a new error class, a failure-rate climb
after a connector change. Review the metrics on the SOC's normal cadence;
a playbook nobody watches is a liability ageing in place.

Exit criteria: dashboards and alerts exist, the owner reviews them, and the
metrics defined in the Techniques section are being produced.

### Phase 7 - Review and retirement

Every playbook carries a review date. At review, ask: does the manual process
still look like this? Have thresholds drifted from current risk? Have the
integrations, the approver group, or the asset base changed? Is the value —
measured in analyst minutes and latency — still real? Retire playbooks whose
case type has vanished, whose detection upstream was tuned away, or whose
owner has left without a successor. Retirement means disabling the trigger,
revoking or rescoping credentials that only it used, and archiving its logic
and audit history per retention rules. A retired playbook left enabled is an
unattended privileged process waiting for a malformed trigger.

Exit criteria: the automation register is current — every enabled playbook
has an owner, a tier, a review date, and evidence of recent review.

## Techniques

### What orchestration actually is

A SOAR platform provides five capabilities, and a design should be explicit
about which of them each playbook uses:

| Capability | What it does | Design question |
|---|---|---|
| Connectors / apps / integrations | Expose another tool's API actions to playbooks, with stored credentials and input/output mapping | Is the connector vendor-supported or community-built, and who maintains it when the API changes? |
| Playbook engine | Executes defined logic: sequences, parallel branches, decisions, loops over lists, human tasks, sub-playbook calls | Can the logic be read and reviewed by someone who did not build it? |
| Trigger and event handling | Starts playbooks from case creation, field changes, schedules, webhooks, or manual launch | What stops this trigger firing twice, or ten thousand times? |
| Case management integration | Reads and writes the system of record: fields, notes, tasks, dispositions | Does the playbook write evidence an analyst can replay, or just a verdict? |
| Human tasking | Pauses execution for approval or input, via the case, email, or chat tooling | Who can approve, how long does it wait, and what happens on timeout? |

Platforms differ in emphasis — some grew from dedicated SOAR products, some
from SIEM-native automation, some from general workflow tools adopted by
security teams — but any serious evaluation tests these five capabilities
against the SOC's own candidate workflows, not against a feature checklist.

### The automation maturity ladder

| Rung | Form | Human role | Typical risk |
|---|---|---|---|
| 0 | Manual runbook: documented steps, analyst executes | Does everything | Inconsistency, slowness |
| 1 | Scripted actions: analyst launches a script or one-click enrichment | Launches, reviews output, decides | Script quality, credential handling on endpoints |
| 2 | Triggered playbook, enrichment only: automation gathers and writes context; analyst decides and acts | Decides and acts | Bad data presented confidently |
| 3 | Triggered playbook with approval gates: automation proposes actions; a human approves each destructive step | Approves or rejects per case | Gate fatigue, rubber-stamping |
| 4 | Bounded autonomy: automation acts without per-case approval inside strict caps, allowlists, and expiry, with full audit and sampling QA | Owns the bounds, reviews samples | Bound design becomes the whole safety case |

Most SOCs should stop one rung earlier than they want to. The pull toward
rung 4 is real — it is where the latency and labour numbers look best — but
each rung removes a human checkpoint that was quietly catching data problems:
the wrong asset record, the stale reputation verdict, the indicator that is
also the payroll provider. Rung 4 is defensible only where all of the
following hold: the action is reversible, its scope is capped, its inputs are
validated, its precision has been measured at rung 3 over a meaningful
volume, and sampled QA continues after promotion. If any condition is
missing, the honest rung is 3, and rung 3 done well already captures most of
the available value: enrichment is instant, the decision is prepared, and the
human spends seconds approving instead of minutes gathering.

Movement down the ladder is also a technique. When a playbook's environment
changes — a detection is retuned, an enrichment source degrades, an incident
traces back to an automated action — demote the playbook a rung while the
cause is understood. Demotion is a normal control, not an admission of
failure, and the rollout plan should name who may order it.

### Candidate selection in detail

Score each candidate workflow on three factors, using observed data rather
than impressions:

- Volume: cases per week of this type, from the case system, over a period
  that includes normal peaks. Volume is what makes automation pay.
- Standardisation: the fraction of recent cases handled with the same steps
  and the same decision logic. Sample closed cases and count. High volume
  with low standardisation is a process problem first and an automation
  candidate second.
- Blast radius: the worst credible outcome of the playbook acting on wrong
  input. Enrichment-only candidates have near-zero blast radius. Candidates
  whose actions touch shared infrastructure, senior staff accounts, or
  safety-relevant systems have a blast radius that no volume justifies
  without gates.

The working rule is: automate the boring, gate the dangerous. Boring means
high-volume, standardised, low-variation lookups and record-keeping.
Dangerous means state-changing, hard to reverse, or broad in scope — those
steps may still be automated in their preparation (collect the evidence,
identify the target, draft the action) while their execution waits for a
human.

Measure the prize honestly before building. Time a sample of analysts doing
the manual workflow; the saving per case is the automatable portion only —
typically the lookups and write-back, not the judgement. Multiply by volume,
subtract the build, test, and maintenance cost, and record the estimate in
the design. Programmes that promise implausible savings lose credibility at
the first review and take the good playbooks down with them.

Anti-candidates — workflows to refuse early, with reasons recorded:

- Anything whose decision depends on unstructured context the playbook cannot
  see (a phone call, a business negotiation, an ongoing investigation).
- Anything where the upstream detection is under active tuning; automating
  disposition of a moving detection bakes today's noise into closures.
- Anything whose action set includes a step nobody can explain the need for.
  Steps copied from a vendor template without a local reason are removed at
  design, not discovered at incident time.

### Playbook design patterns

#### Enrichment-first pattern

The default shape for almost every SOC playbook: on trigger, gather context
before any decision or action is even considered. A typical enrichment set
for an alert case:

- Asset context: hostname, owner, criticality, business function, patch or
  agent status, whether the asset is in scope for automated action at all.
- Identity context: account owner, role, privilege level, recent
  authentication pattern, manager or approver for gated actions.
- Indicator context: reputation and classification from the organisation's
  intelligence sources, first-seen and prevalence inside the estate.
- Case context: prior cases for the same asset, user, or indicator; whether
  an incident is already open that this case belongs to.
- Detection context: the raw event fields behind the alert, preserved before
  any normalisation overwrites them.

Enrichment writes into defined case fields, not only into notes, so that
decisions — automated and human — can key off structured values, and so that
metrics can later ask how often each source was decisive. Enrichment that
fails must mark the field as unavailable, never leave a stale or default
value that a decision node will read as fact.

#### Decision diamonds with explicit thresholds

Every branch point states its rule in numbers or enumerated values, with the
reason recorded: "route to approval if asset criticality is high or
critical", "auto-close only if all consulted sources return benign and the
sender domain is older than the organisation's chosen threshold". Thresholds
are configuration, reviewed like code. Avoid two failure shapes: thresholds
copied from a template with no local basis, and hidden thresholds — a
decision buried inside a script block or a filter nobody documented. If a
reviewer cannot list every decision the playbook makes and the rule behind
each, the design is not finished.

A decision table is often clearer than a flowchart for multi-input rules:

| Sources malicious | Asset criticality | Prevalence in estate | Disposition |
|---|---|---|---|
| None | Any | Any | Eligible for auto-close with sampling QA |
| One, unconfirmed | Low | First seen | Analyst review, enriched |
| One or more, corroborated | Low or medium | Any | Analyst review, priority raised |
| One or more, corroborated | High or critical | Any | Escalate toward incident handling |

The table is an example shape, not a universal rule: each SOC sets its own
rows from its risk position, and the table in the design document must match
the logic in the built playbook exactly.

#### Parallel enrichment

Independent lookups run in parallel, not in sequence: reputation, asset,
identity, and prevalence queries have no dependency on each other, and serial
execution multiplies latency and timeout exposure. Design rules: set a
per-call timeout and an overall enrichment deadline; decide in advance which
sources are required (decision cannot proceed without them) and which are
optional (decision proceeds, case marked as partially enriched); never let
the slowest optional source delay containment preparation. Where the platform
supports it, gather results into a single enrichment record with per-source
status — success, empty, error, timed out — so the decision logic and the
analyst see the same picture.

#### Deduplication and case correlation

Automation must not multiply work faster than the queue can absorb it:

- Trigger-level deduplication: the same alert delivered twice (a common SIEM
  and webhook behaviour) must not create two cases or two playbook runs.
  Deduplicate on a stable key — source, alert ID, indicator, asset, and a
  time window — chosen per integration and tested.
- Case correlation: a new case matching an open case on asset, user, or
  indicator attaches as related evidence rather than opening a parallel
  investigation. Playbooks check for open related cases before creating new
  ones and before proposing actions already in progress.
- Action deduplication: before blocking an indicator or isolating a host,
  check current state. Blocking what is already blocked wastes change
  windows and pollutes metrics; isolating an already isolated host can
  overwrite the original reason and owner.

#### Child playbooks and reusable sub-playbooks

Recurring units — enrich an indicator, enrich an asset, notify an owner,
open a case of a given type — belong in reusable sub-playbooks with defined
inputs and outputs, called by parent playbooks. Benefits are practical:
one place to fix a source's changed output format, one place to update a
threshold, consistent field write-back everywhere. Rules: a sub-playbook has
a contract (inputs, outputs, error behaviour) documented at its head; it does
not reach back into the parent's case except through its outputs; version
changes to a widely used sub-playbook are regression-tested against every
parent that calls it, because a fix in enrichment can silently change
decisions in a containment playbook three levels up.

#### Idempotency

Any step that may run twice — after a retry, a platform restart, a duplicate
trigger — must be safe to run twice. In practice: check state before acting
(block, isolate, disable), make case updates field writes rather than
appends where duplication would mislead, and design notifications so a
repeat is at worst a duplicate message, never a duplicate action. Where an
external tool supports idempotency keys or client-supplied request IDs, use
them. Idempotency is tested, not assumed: the fixture suite includes a
run-it-twice case for every action-bearing playbook.

#### Timeouts, retries, and dead-letter handling

Every external call gets a timeout; unbounded waits stall workers and, in
aggregate, stall the platform. Retries are bounded, backoff-aware, and only
for transient failures — a reputation query may retry; an isolation action
that returned an ambiguous result must not blindly retry, it must reconcile
state first (is the host isolated now?) because the first attempt may have
succeeded. When an integration is down or a run cannot complete, the work
must land somewhere visible: a dead-letter queue, a failed-run view, or a
fallback case task assigned to a human queue with the context attached. The
forbidden outcome is silent disappearance — a case that received no
enrichment and no task because a connector was down, sitting unworked while
the dashboard shows the automation running. Reconciliation is part of the
design: when the integration recovers, what happens to the backlog — replay,
manual review, or expiry — is decided in advance per playbook.

### Canonical starter playbooks

The five designs below are the common starting set. Each is described at
design level: trigger, enrichment, decisions, actions, gates, and failure
behaviour. Adapt thresholds and steps to local process; the shapes transfer,
the numbers must be earned locally.

#### 1. Phishing email triage

- Trigger: a user-reported message (from the report-phishing mailbox or
  button) or an email-security alert creating a case.
- Extraction: parse headers, sender and reply-to domains, authentication
  results as recorded by the mail gateway, URLs, and attachments into
  structured fields. Preserve the original message as case evidence.
- Enrichment (parallel): URL and domain reputation and, where the
  organisation has the capability, detonation or sandbox verdicts for URLs
  and attachments; sender prevalence across the estate (how many recipients,
  who else reported it); whether the sender or lookalike domain has appeared
  in prior cases.
- Decisions: all verdicts benign and no other recipient action needed —
  eligible for auto-close with a report-back message to the reporter, under
  sampling QA. Any malicious or suspicious verdict — escalate to an analyst
  with the verdicts attached, and prepare (not execute) the follow-on
  actions: search for the same message across mailboxes, prepare a purge or
  block proposal.
- Gates: mailbox purge across recipients and sender-domain blocking are
  gated actions; the approver sees the detonation verdicts and the recipient
  count before approving.
- Failure behaviour: detonation unavailable — the case routes to an analyst
  marked "verdict unavailable", never auto-closes. A reported phish is a
  case a human reported; silence is not an acceptable outcome.

#### 2. Indicator enrichment

- Trigger: an indicator (file hash, IP address, domain, URL) arriving from a
  detection, an intelligence feed, or an analyst's manual submission.
- Normalisation: canonical form per type (case, trailing dot, URL encoding,
  defanged forms refanged for lookup only) — detailed under Data handling.
- Enrichment (parallel): reputation and classification from each configured
  source, internal prevalence and first/last seen, related internal cases,
  asset association for internal addresses.
- Output: a single enrichment record written to the case or indicator store,
  with per-source verdicts and disagreement made visible, plus a confidence
  note at concept level (see Data handling). This playbook takes no blocking
  action itself; it feeds decisions elsewhere. Keeping enrichment and action
  in separate playbooks is deliberate: enrichment can run at rung 2
  everywhere, while the blocking playbook that consumes it is gated
  separately.

#### 3. Account compromise response

- Trigger: an identity alert or analyst declaration indicating probable
  account compromise.
- Enrichment: account privilege level, recent authentication events and
  their consistency, active sessions, recent password and MFA changes,
  whether the account is a service account or a human account, and any
  excluded class (break-glass, executive) membership.
- Prepared actions: revoke active sessions and refresh tokens, force a
  password reset at next sign-in, require MFA re-registration where the
  platform supports it, and notify the user and their manager through the
  organisation's verified channel.
- Gates: session revocation and password reset for a standard account may be
  approved by the SOC approver on call; for privileged accounts the gate
  rises to the SOC manager and the identity service owner, and service
  accounts are excluded from automated disablement entirely — breaking a
  service account can stop production, so those go to a human-led path.
  Account disablement, as distinct from session revocation, is a separate,
  higher gate, because it is more disruptive and slower to reverse cleanly.
- Failure behaviour: if session state cannot be confirmed after a revocation
  attempt, the case escalates as unconfirmed containment — the playbook
  reports what it attempted and what it could not verify, and a human owns
  the account until verification succeeds.

#### 4. Endpoint alert enrichment

- Trigger: an EDR alert creating or updating a case.
- Enrichment: asset criticality and owner from the inventory, whether the
  host is a server, workstation, or in an excluded class; user logged on;
  prevalence of the same detection across the estate (a single host versus a
  fleet-wide pattern changes the meaning entirely); related cases for the
  host in a defined lookback.
- Decisions: priority is set from the combination — criticality, prevalence,
  and detection type — using a decision table owned by the SOC. Fleet-wide
  prevalence routes to incident consideration rather than per-host cases;
  the playbook correlates instead of spawning a hundred cases.
- Actions: enrichment and prioritisation only, in the starter form. Host
  isolation is the gated next step, proposed with the enrichment attached,
  and is designed as a separate action step so its gate, cap, and audit are
  distinct. Isolation of servers and excluded classes requires the higher
  approver tier defined in the authorisation model.

#### 5. Blocked-indicator propagation

- Trigger: an approved decision — human or, at higher maturity, a gated
  playbook outcome — that an indicator is to be blocked.
- Pre-checks: allowlist check (absolute; see guardrails), current block
  state on each target control, indicator age and last-seen, and scope
  sanity (a single IP, a domain, or — a red flag requiring re-approval — a
  range or a shared-infrastructure domain).
- Propagation: apply the block to the organisation's enforcement points as
  applicable — firewall or secure web gateway, EDR network control, DNS
  security layer, email gateway — recording per-control success or failure.
  Partial propagation is reported as partial; the case does not claim a
  block that only one of four controls accepted.
- Expiry: every block carries an expiry or a review date set at approval
  time. Blocks without expiry accumulate into an unreviewable rulebase that
  eventually breaks something legitimate and teaches the business that
  security blocks are permanent damage. On expiry, the block is removed or
  re-approved with fresh evidence.
- Failure behaviour: a control rejecting the block (format, policy conflict,
  API failure) raises a task with the rejection reason; the playbook never
  silently substitutes a broader block to make the error go away.

### Human-in-the-loop gates

A gate is a designed pause: the playbook assembles the evidence, names the
proposed action and target, and waits for a human with defined authority to
approve, reject, or modify. Gates fail in two directions — absent, so
automation acts alone; and theatrical, so a human clicks approve without the
information or time to judge. Design against both.

Gate design rules:

- The approval request carries the decision, not just the action: key
  enrichment verdicts, asset or account criticality, why the action is
  proposed, what happens if it is not taken, and the reversal path. An
  approver who must open six other screens to judge will stop judging.
- Approval is per action and per target, not per playbook run, where targets
  differ in criticality. Approving enrichment findings for a workstation must
  not silently include isolation of a server in the same run.
- Approval UX should live where approvers already work: the case system, or
  the SOC's chat tooling with buttons that write back to the case. Every
  approval, rejection, and comment is recorded in the case audit trail with
  identity and timestamp — an approval given in a chat that never reaches the
  case record did not happen, for audit purposes.
- Approver authority matrix: publish who may approve what. Example shape:

| Action | Standard target | Approver | Higher target | Approver |
|---|---|---|---|---|
| Indicator block with expiry | External IP or domain | SOC analyst (senior) or team lead | Shared or business-critical domain | SOC manager plus service owner |
| Session revocation | Standard user account | SOC analyst on call | Privileged account | SOC manager |
| Host isolation | Workstation | SOC team lead | Server or excluded class | SOC manager plus asset owner |
| Account disablement | Standard user account | SOC manager | Any privileged or service account | Not automated — human-led path |

- Timeout behaviour: a gate that times out fails closed. The action does not
  happen, the case escalates or queues with the context intact, and the
  timeout is recorded. Auto-approve on timeout converts every staffing gap
  into an approval, and is forbidden at any tier. Set timeouts from the
  action's urgency: a containment gate measured in minutes during an active
  incident, with an escalation to a second approver, is a design choice;
  silently lengthening timeouts to reduce escalations is a control failure.
- Gate fatigue is measured, not vibes: track approval rate, time-to-approve,
  and override or rejection rate per playbook. An approval rate near one
  hundred percent with near-zero review time is evidence the gate is
  decorative, and the correct responses are to improve the evidence pack,
  narrow the playbook's scope, or demote the action's automation — not to
  celebrate throughput.
- Break-glass: a defined procedure for the rare case where waiting for the
  normal gate would cause greater harm — typically a named senior responder
  may authorise an action out of band during a declared incident, with
  mandatory retrospective documentation and review. Break-glass is exercised
  in tabletops so that its first use is not during a real incident, and its
  every use is audited. If break-glass is used routinely, the gate design is
  wrong and gets fixed.

### Data handling

#### Indicator normalisation

Reputation and prevalence are only meaningful if the same indicator is
recognised as the same indicator everywhere. Normalise on ingest:

- Domains: lowercase, strip trailing dot, handle punycode consistently.
- URLs: canonicalise scheme and host case, preserve path case, record both
  the full URL and its host as separate indicators where sources need them.
- IP addresses: canonical textual form; record whether an address is
  internal, external, or shared infrastructure (a content-delivery or cloud
  egress address is not equivalent to a single-actor host).
- File hashes: lowercase, record the algorithm; do not treat different
  algorithms' hashes for the same file as different files when a source can
  correlate them.
- Defanged forms (as pasted by analysts and feeds) are refanged only inside
  the lookup step and never written back into outbound communications or
  block lists in refanged form by accident.

Keep the raw value as received alongside the normalised value. Normalisation
bugs are discovered eventually, and the raw form is what makes re-processing
possible.

#### Reputation disagreement

Sources disagree, legitimately: they see different telemetry, update at
different rates, and classify differently (a source may flag a domain as a
parked page while another flags the same domain for a single malicious URL
beneath it). Design rules:

- Never collapse verdicts into a single score at ingest. Store per-source
  verdict, timestamp, and classification; the decision logic and the analyst
  see the disagreement.
- Define in the decision table what disagreement means per action: for
  enrichment display, show all; for auto-close, any malicious verdict from a
  consulted source blocks auto-close; for blocking actions, require the
  corroboration level the SOC has chosen, and treat a stale verdict (older
  than the design's freshness bound) as no verdict.
- Record which sources were consulted and which were unavailable for every
  decision, so a later review can tell a genuinely benign consensus from a
  consensus of the two sources that happened to be up.

#### Confidence scoring, at concept level

A confidence value can help route work — high-confidence malicious goes one
way, low-confidence goes to a human — but it must be presented honestly. Any
scheme a SOC builds is a local heuristic, not a measured probability, unless
it has been calibrated against labelled local outcomes. An example scheme,
labelled as an example: start from the strongest single source verdict, raise
confidence when independent sources corroborate, lower it when verdicts
conflict or are stale, and raise it again when internal prevalence or a
detonation verdict supports the external picture. Whatever scheme is used:
document it in the design, show its inputs on the case, and never let a
confidence value alone authorise a destructive action — confidence routes
and prioritises; gates authorise.

#### Allowlist supremacy

The allowlist outranks every reputation source and every playbook. Indicators
and targets on it — the organisation's own infrastructure, critical SaaS and
payment and identity providers, update and telemetry endpoints the estate
depends on, and anything added by the service owners — are never
auto-blocked, and an attempted automated block on an allowlisted item stops,
alerts, and becomes a case for review of how the proposal arose. Allowlist
changes are themselves change-controlled and dual-reviewed: adding an entry
is a security decision, and removing one re-exposes the item to automation.
Playbooks read the allowlist at run time from its system of record, never
from a copy baked into the playbook at build time.

#### Expiry and freshness

Blocks expire (see the propagation playbook). So does trust in data: asset
records, account privilege flags, and reputation verdicts all carry the
timestamp they were fetched, and decision logic treats data older than its
design bound as missing rather than true. A playbook that isolates based on
a week-old criticality flag has automated a guess.

### Failure modes and guardrails

Automation fails in characteristic ways. Each failure mode below has a named
guardrail; a design review checks for the guardrail, not just for awareness
of the risk.

| Failure mode | How it happens | Guardrail |
|---|---|---|
| Automation loop | A playbook's output (a case update, a tag, a notification) re-satisfies its own trigger or another playbook's, and runs cascade | Trigger conditions exclude automation-generated changes where the platform allows; loop detection on run frequency per case; a per-case run cap after which a human is paged |
| Enrichment outage | A reputation or inventory API is down, slow, or rate-limited; decisions proceed on partial data | Required versus optional source design; fail closed for auto-close and actions when a required source is unavailable; health alerting on integration errors |
| Stale reputation | A source verdict is old; an indicator has been cleaned, or newly weaponised | Freshness bounds per source; verdict timestamps displayed and consumed by decision logic |
| Wrong-asset action | Inventory maps an alert to the wrong host; a hostname is reused; an IP has been reassigned | Pre-action state verification (resolve the target fresh, confirm identity fields), human gate for high-criticality targets, post-action verification |
| Credential sprawl | The platform accumulates broad, unrotated keys for every tool; one compromise reaches everything | Per-integration least-privilege credentials, vault storage, rotation, periodic access review, alerting on platform authentication anomalies |
| Runaway bulk action | A trigger storm or a list-processing bug acts on hundreds of targets | Per-run caps on actions and targets, rate limits, a bulk-action threshold above which the run stops and asks, anomaly alerts on action volume |
| Silent failure | A run errors mid-playbook and the case sits untouched | Dead-letter handling, failed-run alerting, case state that shows automation status honestly |
| Approval theatre | Gates are rubber-stamped under time pressure | Evidence pack quality, gate metrics, sampled review of approvals, willingness to demote |
| Template drift | A vendor content update changes a sub-playbook or threshold unnoticed | Version control and diff review of content updates, regression fixtures run after every content or connector change |

The kill switch deserves its own paragraph. There must be a documented,
tested way to halt all automation quickly: disable triggers at the platform
level, in an order that stops new runs while letting in-flight runs reach a
safe state or be terminated deliberately. The procedure names who may pull
it (the on-call automation owner and the SOC manager, without waiting for
change approval), where it is documented, and how the SOC works manually
while automation is off. It is tested on a schedule — an untested kill switch
is a hope. Partial halts matter too: the ability to disable one playbook, one
integration, or one action type without stopping enrichment estate-wide.

Audit logging is the guardrail that makes the others reviewable. For every
run, retain: trigger source and triggering event ID, playbook name and
version, inputs as received, enrichment results and their timestamps,
decisions taken and the rule that fired, approvals with approver identity,
actions with target and result, errors and retries, and the case ID written
back. Logs go to a store the automation itself cannot alter, with retention
set by the organisation's incident and audit requirements. When an automated
action is ever disputed — by an asset owner, an auditor, or an incident
review — this log is the difference between an answer and an argument.

### Testing playbooks

Playbooks are tested like software that can touch production, because they
are.

- Fixture-based unit tests: for each decision branch, a fixture case with
  recorded or mocked integration responses, asserting the branch taken, the
  fields written, and the actions proposed or taken. Fixtures come from real
  historical cases, sanitised, so the test set reflects the estate's actual
  mess — missing owners, conflicting verdicts, malformed indicators.
- Simulation or dry-run mode: where the platform offers a mode that executes
  logic without performing actions, use it for every change's first pass;
  where it does not, point the playbook at staging tenants of the integrated
  tools, or at action steps replaced by log-only stubs in the test build.
- Tabletop walkthroughs: the owner, an analyst, and an approver walk the
  design through scenarios including the ugly ones — approver unavailable,
  source down, wrong asset in inventory, indicator allowlisted — and the
  design changes where the walkthrough finds a gap. Tabletops test the
  human system around the playbook, which fixtures cannot.
- Staging tenants: integrated tools with test tenants (a test identity
  group, a non-production firewall policy, a sandbox mailbox) let action
  steps execute for real without production effect; the cost of maintaining
  them is repaid at the first connector upgrade.
- Canary rollout: one queue, one shift, one case subtype first, with the
  manual path intact, as set out in the Workflow section.
- Regression after change: connector upgrades, platform upgrades, vendor
  content-pack updates, and threshold changes all re-run the fixture suite
  before deployment. The most dangerous automation changes are the ones
  nobody in the SOC made: an upstream API changing a field name or a verdict
  vocabulary, silently flipping a decision node's behaviour.

### Metrics that matter

Report fewer metrics, defined precisely, over vanity totals:

| Metric | Definition | What it catches |
|---|---|---|
| Automation coverage | Share of eligible cases in a queue touched by automation (enriched, triaged, or actioned) | Whether the programme reaches the work it claims to |
| Auto-close precision | From a random sample of auto-closed cases, the share an independent reviewer agrees were correctly closed | The real safety of rung 3–4 disposition; the single most important automation quality number |
| False-action rate | Automated actions (blocks, isolations, revocations) later judged wrong, divided by total automated actions | Guardrail failures with real-world effect |
| Mean time to enrich | Trigger to completed enrichment written to the case | The core latency promise of enrichment automation |
| Mean time to contain (automated path) | Trigger to completed containment for cases on the gated automated path, including approval wait | Whether gates are staffed; separates machine time from waiting time |
| Playbook failure rate | Runs ending in error, divided by total runs, per playbook | Integration health and design fragility |
| Approval metrics | Approval rate, rejection rate, median time to approve, timeout count per gate | Gate theatre and staffing gaps |
| Analyst minutes saved | Sampled manual time for automated steps, multiplied by automated volume, minus maintenance time | The honest value case, stated with its method |
| Override rate | Share of automated decisions or proposals a human reverses | Drift between playbook logic and analyst judgement — in either direction |

Metrics are reviewed with the playbooks they measure. A rising failure rate
after a connector change, a falling auto-close precision, or a climbing
override rate each trigger the review-and-demote conversation, not just a
dashboard annotation. Never report minutes saved without the sampling method,
and never report coverage without precision beside it: a programme can
maximise either alone by cheating, and has no reason to cheat when both are
required together.

## Tooling

> [!TIP]
> Capability comes first; platforms are interchangeable examples of how the
> capabilities are packaged. When evaluating or describing any SOAR tooling,
> ask for these capabilities in this order:

| Capability | What to verify |
|---|---|
| Connector library and extensibility | Coverage for the estate's actual tools; a supported way to build a custom connector against a documented API; who maintains community connectors |
| Visual and code authoring | Playbooks readable by reviewers; version control or export; support for sub-playbooks, parallel branches, and human tasks |
| Human tasking | Approval steps with configurable approvers, timeouts that fail closed, and approval records written to the case |
| Testing support | Simulation or dry-run execution, fixture or test-case support, staging deployment path |
| Observability | Run history with step-level detail, error and dead-letter views, metrics export to the SOC's reporting |
| Credential management | Vault storage, per-integration credentials, rotation support, least-privilege scoping |
| Access control | Role-based control over who can view, edit, approve, and deploy playbooks, separated so builders cannot silently deploy their own destructive logic |
| Kill switch and disable controls | Fast disable at playbook, trigger, integration, and platform level |
| Audit export | Complete run and action logs exportable to the SIEM or log store |

Example platforms, at survey level, described by documented capabilities:

- Splunk SOAR (formerly Phantom): a dedicated SOAR platform with visual
  playbook editing (including a block-based editor), a large library of
  apps (its connector concept) connecting to third-party tools, and case
  handling through its Mission Control and event/case views. Commonly paired
  with Splunk Enterprise Security, where detections feed SOAR for enrichment
  and response. Playbooks can also be authored in Python for logic the
  visual editor expresses poorly.
- Palo Alto Networks Cortex XSOAR: a dedicated SOAR platform with visual
  playbooks, structured incident fields and layouts, and a marketplace of
  content packs — prebuilt integrations, playbooks, and automations
  maintained by Palo Alto Networks and partners. Automation scripts in the
  platform are commonly written in Python or JavaScript. Its incident model
  treats the case as a first-class object that playbooks read and write.
- Microsoft Sentinel automation: the cloud SIEM provides automation rules
  that run when incidents are created or updated — triage actions such as
  assignment, tagging, status change, and task addition — and playbooks
  built on Azure Logic Apps for richer workflows and external actions, with
  a connector ecosystem inherited from Logic Apps. Sentinel's model suits
  estates already centred on Microsoft identity and cloud tooling.
- Shuffle: an open-source SOAR platform with a visual workflow editor and a
  community app ecosystem, designed to be self-hosted; often used by smaller
  teams and MSSPs that need orchestration without enterprise licensing.
- Tines: a cloud workflow-automation platform widely adopted by security
  teams, built around stories (its workflow unit) assembled from actions,
  with a strong emphasis on analyst-built automation and human-in-the-loop
  steps via forms and email actions.
- Torq: a security automation platform offering no-code workflow building
  with prebuilt integrations and templates, positioned around rapid
  deployment of SOC automations including approval steps.
- Swimlane: an enterprise SOAR platform with low-code playbook building and
  case management, long established in large SOC and MSSP deployments.

Open and adjacent lanes worth knowing at name-and-role level: TheHive with
Cortex (case management with analysers and responders that complement a
SOAR), n8n and similar general workflow engines adopted for light security
automation, and the integrated automation features inside modern EDR and
SIEM products, which cover single-vendor workflows without a separate
platform. The selection question is never which logo is best; it is which
platform's connectors cover this estate, whose playbook model the team can
review and maintain, and whether its gates, testing, and kill switch satisfy
the authorisation model above.

## Evidence & reporting

Automation work is reported in the Evidence -> Finding -> Path structure,
used explicitly. Automation makes this structure more important, not less:
a playbook produces volume, and volume without evidence discipline produces
confident summaries nobody can check.

Evidence is what the systems recorded: the triggering event and its ID, the
playbook run record with version, the enrichment responses with timestamps
and per-source verdicts, the decision rule that fired, the approval record,
the action requests and the target systems' responses, and the case history.
Evidence is quoted with its identifiers — run IDs, case IDs, event IDs —
so any claim can be replayed.

Finding is the judgement the evidence supports, stated at the strength the
evidence allows: "the playbook auto-closed 212 phishing cases this month; a
sample of 30 reviewed by an analyst found 29 correctly closed and 1 that
should have been escalated" is a finding. "Automation is working well" is
not. For an automation incident, the finding states what the playbook did,
on what inputs, under which rule, and which guardrail was absent or failed.

Path is what follows: the remediation or next step, its owner, and its
verification — a threshold change with the fixture that now covers the
failure, a demotion to a lower rung pending re-measurement, a credential
rescope with the access review that confirms it, or a retirement decision
with the register updated.

A worked example, in the structure:

- Evidence: Playbook run record for the indicator-blocking playbook shows a
  block propagated to three of four enforcement points; the DNS layer
  returned an error recorded in the run log; the case note written by the
  playbook stated "indicator blocked".
- Finding: The block was partial, and the case record overstated it. The
  design flaw is in the write-back step, which summarised the intended
  outcome rather than the per-control results; the guardrail gap is that no
  task was raised for the failed control.
- Path: Change the write-back to record per-control status and to raise a
  task on any failure; add a fixture with one rejecting control to the
  regression set; sample the last quarter's block cases for the same
  overstatement and correct the records; verify by re-running the fixture
  suite and one live gated block.

Programme reporting follows the same shape at aggregate level: the metrics
table from the Techniques section, each number with its method and sample,
the period's automation incidents with their findings, and the register
changes (new, demoted, retired playbooks) as the path record.

## Defence notes

Automation is defensive infrastructure, and defenders should also think
about how it is attacked and abused, because the platform concentrates
privilege by design.

- The SOAR platform is a high-value target. It holds credentials for the
  estate's security tooling and can act through all of them. Defend it
  accordingly: strong authentication and role separation on the platform
  itself, network restriction of its management interface, monitoring of
  its own logs into the SIEM, and alerting on playbook edits, credential
  changes, and off-hours deployments with the same suspicion applied to
  any privileged system change.
- Attackers benefit from predictable automation. If blocking behaviour is
  automatic and observable, an adversary can probe its thresholds, trigger
  it deliberately to cause disruption (submitting indicators that are also
  legitimate infrastructure is the classic shape), or flood the queue to
  exhaust analysts and integrations alike. Allowlist supremacy, caps,
  corroboration requirements, and rate limits are therefore anti-adversary
  controls, not just safety controls.
- Every automated action should be reversible or expiring where the
  underlying control allows it: blocks with expiry, isolations that an
  analyst can lift from the EDR console without the playbook's help,
  revocations whose recovery path is documented. Irreversible automation is
  a design smell requiring explicit, recorded justification.
- Detection content and automation must be reviewed together. A new
  high-fidelity detection feeding an existing gated playbook changes that
  playbook's real-world behaviour; a retuned detection can starve or flood
  it. Change review crosses the boundary in both directions.
- Manual fallback is a defensive capability. The SOC must retain the
  skills, access, and documented procedures to run its core workflows with
  the platform down — because the platform will be down one day, possibly
  during the incident that most needs it. Periodic manual-mode exercises
  keep that fallback real.
- Post-incident review includes the automation's part in the timeline:
  what it did, when, on what data, and whether its actions helped, hindered,
  or need redesign. Blameless review applies to playbooks as to people;
  the fix is in the design, the guardrails, or the data — find which.

## Common mistakes

- Automating an undocumented or disputed manual process, encoding one
  analyst's habits as estate-wide behaviour.
- Starting with containment instead of enrichment, because containment demos
  better — and meeting the organisation's first automation incident in week
  one.
- Treating a vendor template playbook as production-ready: thresholds,
  approver groups, allowlists, and caps are all local decisions the template
  cannot make.
- Building approval gates that show the approver only the action, not the
  evidence — then blaming approvers for rubber-stamping.
- Auto-approve on timeout, or timeouts so long that gates are quietly
  bypassed by working the case manually and closing the gate task later.
- Collapsing multi-source reputation into one score at ingest, destroying
  the disagreement information the decision needed.
- No expiry on blocks, so the enforcement rulebase becomes an archaeological
  record of every incident ever worked.
- One shared, broad service account for all integrations, never rotated,
  owned by nobody.
- Measuring success as runs executed or minutes "saved" without sampling
  the quality of automated decisions — coverage reported without precision.
- No dead-letter path: failed runs invisible, cases silently unenriched,
  discovered weeks later during an unrelated review.
- Playbooks with no owner, no review date, and no retirement path, still
  enabled and still privileged.
- Testing only the happy path; the first malformed indicator or unavailable
  source is met in production.
- Letting a connector or content-pack upgrade reach production without
  re-running the fixture suite.
- Keeping the kill-switch procedure in the head of the person who built the
  platform.
- Sending internal indicators, hostnames, or user identifiers to external
  enrichment services without a data-handling decision on record.
- Confusing the playbook's case note with evidence: the note is a summary
  the playbook wrote; the evidence is the run record and the target systems'
  own logs.

## Worked walkthrough

End-to-end lab example: run a synthetic alert through an enrichment
and human-gate playbook simulation. Nothing connects to a real SOC
tool, no account is disabled, and the only action taken is printing
the decision the playbook would request.

> [!CAUTION]
> Simulation only. Documentation-range addresses and lab IDs are
> used throughout; a real playbook earns action authority from
> incident-response governance, never from a template gallery.

### Step 1 — Record the playbook contract

| Field | Lab value |
|---|---|
| Trigger | Synthetic high-severity alert `LAB-1` |
| Enrichment | Asset criticality and user risk from lab tables |
| Action tier | Human approval required before any containment |
| Blast radius | Zero: print-only simulation |
| Rollback | Not applicable; no state changed |

### Step 2 — Simulate enrichment and the gate

Save as `playbook_lab.py`:

```python
#!/usr/bin/env python3
"""Print-only SOAR playbook simulation with a human approval gate."""
ALERT = {"id": "LAB-1", "src": "203.0.113.10", "user": "lab-user",
         "severity": "high"}
ASSETS = {"203.0.113.10": "lab-workstation (documentation range)"}
USER_RISK = {"lab-user": "elevated (synthetic)"}

def run(alert):
    print(f"alert {alert['id']}: severity={alert['severity']}")
    print("enrichment asset:", ASSETS.get(alert["src"], "unknown"))
    print("enrichment user risk:", USER_RISK.get(alert["user"], "unknown"))
    if alert["severity"] == "high":
        print("decision: human-approval gate before containment")
        print("proposed action (not executed): isolate lab-workstation")
    else:
        print("decision: auto-enrich and queue for analyst review")
    print("state changed: none (simulation)")

if __name__ == "__main__":
    run(ALERT)
```

```bash
python3 -m py_compile playbook_lab.py
python3 playbook_lab.py
```

Expected output:

```text
alert LAB-1: severity=high
enrichment asset: lab-workstation (documentation range)
enrichment user risk: elevated (synthetic)
decision: human-approval gate before containment
proposed action (not executed): isolate lab-workstation
state changed: none (simulation)
```

### Step 3 — Findings and closure

| Evidence | Finding | Path |
|---|---|---|
| Enrichment completed before any decision was printed | Analysts receive context, not a bare alert | Keep enrichment structured; mark unavailable data as unavailable |
| High severity stopped at a human gate | Automation proposed, a human would dispose | Action tiers recorded in the automation register with owner and review date |

Log the simulation run with playbook version, and promote to real
tooling only through the register: owner, action tier, guardrails,
rollback and review date recorded before the first live action.

## Self-check

- [ ] Every playbook in scope has a named owner, an action tier, and a
  review date in the automation register.
- [ ] Candidate selection used observed volume, standardisation, and blast
  radius — not enthusiasm or a vendor demonstration.
- [ ] The manual process was documented as actually performed before the
  playbook was designed.
- [ ] Enrichment runs before any decision, writes structured fields, and
  marks unavailable data as unavailable.
- [ ] Every decision point has an explicit, documented threshold or rule a
  reviewer can read without opening a script block.
- [ ] Destructive actions sit behind approval gates staffed by approvers
  with named authority, and gates fail closed on timeout.
- [ ] The allowlist is checked at run time and outranks every source and
  every playbook.
- [ ] Every block carries an expiry or review date; every run respects
  per-run caps and rate limits.
- [ ] Steps are idempotent or state-checked; retries are bounded and never
  blind for state-changing actions.
- [ ] Failed runs land in a visible dead-letter path with a human fallback.
- [ ] The fixture suite covers true positives, false positives, edge cases,
  malformed inputs, source outages, and run-it-twice behaviour — and it is
  re-run after connector, platform, and content changes.
- [ ] Rollout was staged (shadow, canary, general) with the manual path
  available throughout.
- [ ] Auto-close precision and false-action rate are measured by sampling,
  and reported beside coverage and minutes saved.
- [ ] Per-integration credentials are least-privilege, vaulted, and rotated;
  the kill switch is documented, authorised, and tested.
- [ ] Every automated action is attributable in an audit log the automation
  cannot alter: playbook, version, trigger, approver, target, result.
- [ ] Reporting used the Evidence -> Finding -> Path structure, with run,
  case, and event identifiers quoted.
- [ ] Every named technique in this file is real and sourceable; nothing is
  invented for length.

## Sources & references

- NIST SP 800-61 Rev. 2, "Computer Security Incident Handling Guide" —
  the incident handling lifecycle used as this skill's process anchor:
  preparation; detection and analysis; containment, eradication, and
  recovery; and post-incident activity.
  https://csrc.nist.gov/pubs/sp/800/61/r2/final
- NIST SP 800-61 Rev. 3, "Incident Response Recommendations and
  Considerations for Cybersecurity Risk Management" (2025) — the updated
  incident response guidance, mapping incident response to the NIST
  Cybersecurity Framework 2.0 functions.
  https://csrc.nist.gov/pubs/sp/800/61/r3/final
- NIST Cybersecurity Framework 2.0 — the Govern, Identify, Protect, Detect,
  Respond, and Recover functions referenced when placing SOC automation in
  an organisation's risk governance.
  https://www.nist.gov/cyberframework
- SANS Institute whitepapers and SOC survey publications on security
  operations and automation — survey-level grounding for SOC operating
  models, analyst workflow, and automation adoption.
  https://www.sans.org/white-papers/
- Splunk SOAR documentation — playbooks, apps, automation, and case
  concepts for Splunk SOAR (the platform formerly known as Phantom).
  https://docs.splunk.com/Documentation/SOAR
- Palo Alto Networks Cortex XSOAR documentation — playbooks, incidents,
  content packs, and the marketplace model.
  https://docs-cortex.paloaltonetworks.com/
- Microsoft Learn, "Automation in Microsoft Sentinel" — automation rules
  and playbooks based on Azure Logic Apps.
  https://learn.microsoft.com/en-us/azure/sentinel/automation
- Shuffle documentation — open-source SOAR workflows, apps, and
  self-hosted deployment.
  https://shuffler.io/docs
- Tines documentation — stories, actions, and human-in-the-loop patterns
  for security workflow automation.
  https://www.tines.com/docs
- MITRE ATT&CK — the behaviour taxonomy used to name what a playbook is
  responding to.
  https://attack.mitre.org/


### Source-to-decision map

Strengthening note: SP 800-61 Rev. 3 (final, 3 April 2025) supersedes
Rev. 2 and reframes incident response as a CSF 2.0 community profile —
preparation lives in Govern, Identify and Protect; response itself is
Detect, Respond and Recover, with Improvement feeding all Functions.
Playbooks written against the Rev. 2 four-phase lifecycle should be
re-mapped, not merely re-cited.

| Decision in this skill | Governing source | URL |
|---|---|---|
| Which lifecycle a playbook claims to implement | NIST SP 800-61 Rev. 3 announcement and supersession of Rev. 2 | https://CSRC.NIST.gov/News/2025/nist-revises-sp-800-61 |
| Where automation sits in risk governance | NIST CSF 2.0, six Functions including Govern | https://www.nist.gov/cyberframework/faqs |
| What behaviour a playbook is responding to | MITRE ATT&CK technique pages, e.g. Phishing T1566 | https://attack.mitre.org/versions/v8/techniques/T1566/ |
| Whether a vulnerability-driven playbook fires | CISA Known Exploited Vulnerabilities Catalog | https://www.cisa.gov/known-exploited-vulnerabilities-catalog |
| How staff reporting feeds automation intake | CISA, *Teach Employees to Avoid Phishing* | https://www.cisa.gov/secure-our-world/teach-employees-avoid-phishing |

> [!WARNING]
> A vendor playbook gallery proves a workflow can be built. It does
> not prove the workflow should act without a human gate in your
> environment. Authority for action tiers comes from your incident
> response governance (SP 800-61 Rev. 3 / CSF 2.0 Govern), never from
> a marketplace template.
---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

soar-automation - playbook generator and local runner.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/soar_automation.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py soar-automation --help
```

Sinopsis: `usage: soar_automation [-h] [--template {,phishing,bruteforce,malware}] [--playbook PLAYBOOK] [--alert ALERT] [--execute] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py soar-automation --template 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py soar-automation --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--template {,phishing,bruteforce,malware}` | — |
| `--playbook PLAYBOOK` | — |
| `--alert ALERT` | — |
| `--execute` | — |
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
