---
name: offensive-initial-access
description: Plan and execute initial access in authorized engagements, covering phishing delivery, drive-by delivery, and supply vectors at proof-of-concept level with in-scope test users and targets.
---

# Initial Access

Methodology for gaining a first, evidenced foothold in an authorized engagement, using phishing, drive-by, and supply vectors at proof-of-concept level only.

## Overview
Level: Operator

Initial access is the step where an engagement stops being external
observation and becomes a demonstrated presence inside the target
environment. It is also the step with the highest risk of harming
people who never agreed to be part of the test: recipients, help-desk
staff, suppliers, and bystanders on shared infrastructure.

This skill therefore treats initial access as a controlled delivery
problem, not a creativity contest:

- A named set of test users or test targets, agreed in advance.
- A benign proof-of-concept payload that proves execution or access
  and does nothing else.
- A delivery route that can be stopped, recalled where possible,
  and cleaned up completely.
- Evidence captured at each step, so the result is reproducible
  by the defence team afterwards.

What a proof-of-concept payload is, in this skill:

- It reports back a minimal beacon: engagement identifier, host or
  user identifier agreed for the test, and a timestamp.
- It may open a controlled test channel to engagement infrastructure
  for the duration of the exercise.
- It does not harvest real credentials for reuse outside the test.
- It does not persist beyond the agreed test window by default.
- It does not move laterally, escalate, or collect data; those are
  separate phases with separate authorization.
- It carries a kill condition: a date, a signal, or a file check
  after which it stops and removes itself where feasible.

Vectors covered:

| Vector family | Examples at concept level |
|---|---|
| Phishing delivery | Mail, message, and voice approaches to in-scope test users |
| Attachment delivery | Documents and archives carrying a PoC payload |
| Link delivery | Engagement-controlled pages that deliver or simulate delivery |
| Drive-by delivery | Compromised or simulated web properties visited by test targets |
| Removable media | Labelled test media placed or handed over under agreed rules |
| Supply vectors | Vendor, update, dependency, and trusted-channel paths |
| Remote service access | Exposed services tested with agreed test accounts |
| Physical delivery | In-person pretexts agreed with the sponsor, within rules |

Out of scope for this skill:

- Targeting anyone not named or described in the scope record.
- Real credential theft, session theft, or account takeover of
  personal accounts.
- Payloads that steal, encrypt, destroy, or ransom data.
- Denial of service against mail, web, or identity infrastructure.
- Impersonating real private individuals, emergency services,
  health providers, or government bodies.
- Any delivery to personal devices or personal accounts, unless the
  scope record names that exact test and the owner consented.

Core principles:

1. The sponsor authorises; the recipient list defines the boundary.
2. Prove the path with the smallest payload that evidences it.
3. Every delivery must be stoppable and every artefact removable.
4. A click is not a compromise; report each stage for what it is.
5. If a non-target is affected, stop, disclose, and clean up first,
   report second.

## When to use

Use this skill when:

- An authorized engagement explicitly includes initial access as a
  phase, with named test users, test targets, or test accounts.
- A client wants to test whether mail, web, endpoint, or identity
  controls stop a realistic delivery, and agrees the test design.
- A phishing-resilience exercise is run with a sponsor inside the
  organisation, agreed communications rules, and a support path for
  staff who are tested.
- A supply-chain review needs a controlled demonstration that a
  trusted channel would carry a payload, using test packages and
  test consumers only.
- A red-team exercise needs a first foothold and the rules of
  engagement name the permitted vectors and the forbidden ones.

Do not use this skill when:

- Permission covers technical systems but no person or team has
  authorised testing that involves staff as recipients.
- The proposed pretext depends on distress, discipline, pay, health,
  or family emergencies.
- The target list cannot be bounded, for example a public mailing
  list or a shared public page with uncontrolled visitors.
- The payload cannot be made benign, stoppable, and removable.
- The engagement cannot support cleanup and disclosure if a
  non-target is affected.

Inputs you should expect:

- A scope record (next section) signed before any delivery.
- A target list or a precise rule that generates it.
- Engagement infrastructure under your control: domains, mail
  sending, hosting, and logging, all registered for the engagement.
- A communications plan: who knows, who does not, who answers if a
  recipient escalates to security or management.
- A cleanup plan written before the first send, not after.

Outputs this skill produces:

- A delivery log per vector: sent, delivered, engaged, executed.
- Beacon and session evidence for each established foothold.
- A list of controls that fired, controls that did not, and the
  evidence for each claim.
- A complete artefact inventory for cleanup and verification.
- Findings written as Evidence -> Finding -> Path.

## Authorization & scope

Record target, scope, and permission BEFORE any active step. For
initial access this record is the engagement's main protection and
the test users' main protection. No record, no delivery.

Record, in writing, before starting:

| Item | What to record |
|---|---|
| Engagement | Client, engagement name, dates, operator names |
| Sponsor | Named internal sponsor and their authority over the test |
| Permission holder | Person authorising staff-facing testing |
| Test users | Named users, or a bounded group with an exact rule |
| Test targets | Hosts, accounts, mailboxes, and applications in scope |
| Excluded people | Executives, HR cases, new starters, or others excluded |
| Excluded accounts | Personal accounts and personal devices, by default |
| Permitted vectors | Each vector family allowed, listed explicitly |
| Forbidden vectors | Anything not listed is forbidden by default |
| Pretext rules | Approved themes, banned themes, impersonation limits |
| Payload limits | PoC behaviour allowed; data access explicitly forbidden |
| Infrastructure | Engagement domains, senders, hosts, and their owners |
| Time windows | Sending windows, working hours, blackout periods |
| Volume limits | Maximum messages, maximum recipients, rate limits |
| Stop conditions | Events that halt delivery immediately |
| Escalation path | Who answers a recipient, a manager, or the SOC |
| Data handling | What telemetry is kept, where, and for how long |
| Cleanup duties | Artefacts, accounts, rules, and redirects to remove |
| Disclosure plan | How and when tested staff are told afterwards |

Authorization rules:

- A general penetration-test permission does not automatically
  include phishing or staff-facing testing; it must be named.
- Impersonation is limited to roles and brands the sponsor has the
  right to authorise. Third-party brands are out unless the record
  names a permitted simulation approach that does not abuse them.
- Test accounts are preferred over real staff accounts wherever a
  vector can be proven with a test account.
- Where real staff are recipients, the sponsor owns the duty of care:
  support, disclosure timing, and a no-blame rule for results.
- Results are reported in aggregate by default. Naming an individual
  in a report needs a specific reason agreed with the sponsor.
- Extending the target list, adding a vector, or changing a pretext
  theme needs a written scope update before the next delivery.
- Keep the record with the delivery log; an auditor should be able
  to match every send to a line in the record.

Stop immediately if:

- A message reaches someone outside the recorded target list.
- A recipient shows real distress or believes a real emergency,
  disciplinary, or financial event is happening.
- The payload behaves in any way outside its recorded limits.
- Engagement infrastructure is reported as abusive by a provider
  and the sponsor cannot be reached to decide next steps.
- A real incident is declared in the target environment.
- The sponsor or the escalation contact asks you to stop.


## Workflow

### Phase 0 — Design and authorise

1. Complete the authorization record from the previous section.
2. Choose the smallest vector set that answers the engagement
   question; more vectors is not a better test by default.
3. Write the success criteria per vector in stage terms: delivered,
   engaged, executed, or established — and which stage is enough.
4. Write the cleanup plan and the disclosure plan.
5. Agree the no-blame rule and the aggregate reporting rule with
   the sponsor, in writing.
6. Prepare a dry-run: send to engagement-owned test mailboxes and
   devices first, and verify logging, beacon, and cleanup there.

### Phase 1 — Build engagement infrastructure

7. Register or allocate engagement domains and hosting under
   engagement control, with correct mail authentication records so
   delivery tests measure the target's controls, not your setup.
8. Stand up logging before sending anything: delivery, web, and
   beacon logs with a single agreed clock.
9. Build landing and delivery pages that collect only the telemetry
   the record allows — no real credential collection.
10. Where a credential step must be tested, use a simulated page
    that records that a submission happened, discards the secret,
    and tells the exercise team only the agreed fact.
11. Test the full chain on your own accounts end to end.
12. Verify the kill condition and the cleanup procedure on a test
    host before any target sees the payload.

### Phase 2 — Build and verify the proof-of-concept payload

13. Build the minimal payload for the chosen vector: beacon only,
    plus a controlled test channel only if the record allows it.
14. Hard-code the engagement identifier and the expiry condition.
15. Confirm the payload does not persist, harvest, spread, or alter
    data beyond its recorded behaviour, by testing in a lab host.
16. Run the payload past the same classes of controls the target
    uses, where a lab equivalent exists, and record the results.
17. Package the payload in the delivery format the vector needs,
    and hash every artefact for the inventory.
18. Record exactly what execution proves: code ran as a given user
    on a given host class — nothing more.

### Phase 3 — Deliver in a controlled wave

19. Send a first small wave to a subset of the recorded target list.
20. Watch delivery, engagement, and escalation channels live.
21. Confirm no non-target received anything; reconcile the sent list
    against the recorded list before continuing.
22. If the first wave behaves as designed, continue within the
    recorded volume and window limits.
23. Log every send with timestamp, recipient identifier from the
    record, vector, and artefact hash.
24. Honour opt-out and escalation immediately: a recipient who
    contacts the exercise path is removed from further waves.

### Phase 4 — Confirm and bound the foothold

25. When a beacon arrives, verify it matches an in-scope target and
    an expected delivery; an unmatched beacon is investigated, not
    celebrated.
26. Establish only the access the record allows: typically a short
    controlled session to prove the channel works, then close it.
27. Record host, user context, start time, and end time per session.
28. Do not pivot, escalate, or collect data in this phase; hand the
    evidenced foothold to the next authorised phase, if one exists.
29. If no execution occurs, record the negative result with the same
    care: which control stopped which stage is a valid finding.

### Phase 5 — Close, clean up, and disclose

30. Stop all delivery at the end of the window or on any stop event.
31. Execute the cleanup plan: remove artefacts, disable test
    accounts, remove mail rules and redirects, retire infrastructure
    or hand it to the sponsor as agreed.
32. Verify cleanup from a second position: mailbox search, endpoint
    check, and infrastructure log review.
33. Run the disclosure step with the sponsor: tested staff are told
    it was an exercise, what was collected, and what happens to it.
34. Delete or archive telemetry under the recorded retention rule.
35. Convert logs into evidence and findings (see later section).

## Techniques

### Phishing delivery concepts

| Technique | Concept at PoC level | Stage proved | Key control tested |
|---|---|---|---|
| Plain mail with link | Message to test users linking to an engagement page | Delivered, engaged | Mail filtering, web filtering, user reporting |
| Mail with attachment | Benign document or archive carrying the PoC | Delivered, opened, executed | Attachment sandboxing, endpoint controls |
| Simulated credential page | Page records a submission event, discards secrets | Engaged, submitted | Awareness, page detection, MFA design |
| Reply-chain simulation | Message styled as a continuing thread for test users | Delivered, engaged | Thread trust, display-name controls |
| QR-code delivery | Code in a message points to the engagement page | Engaged | Mobile path controls, out-of-band browsing |
| Messaging-platform delivery | Message via an in-scope internal chat tool | Delivered, engaged | Chat tool controls, external-tagging |
| Voice callback design | Message asks the test user to call an engagement number | Engaged | Callback verification habits |
| Help-desk pretext | Agreed script used with the service desk as test target | Engaged, action taken | Verification procedure at the desk |
| Calendar invite delivery | Invite carrying a link or attachment for test users | Delivered, engaged | Invite handling, link controls |

### Payload packaging concepts

| Format concept | Typical use | PoC behaviour | Notes |
|---|---|---|---|
| Document with macro-equivalent test | Attachment tests | Beacon on open where platform allows | Many estates block this; a block is a result |
| HTML attachment | Mail delivery tests | Opens engagement page locally | Tests attachment handling, not mail links |
| Archive with test executable | Endpoint tests | Beacon on run | Use only where the record names executables |
| Script-based test file | Admin-population tests | Beacon on run | Match the population's real tooling habits |
| Link file / shortcut artefact | File-share delivery | Opens engagement resource | Tests share and shortcut controls |
| Installer-shaped test package | Software-request pretexts | Beacon during simulated install | Test packages only, signed as agreed |
| Browser-delivered test file | Drive-by and download tests | Beacon on run after download | Tests download scanning and mark handling |

### Drive-by and web delivery concepts

| Technique | Concept at PoC level | Stage proved | Key control tested |
|---|---|---|---|
| Simulated watering hole | Engagement page linked where test targets will visit | Engaged | Web filtering, browser controls |
| Test site with download prompt | Page offers the test file as a normal download | Engaged, executed | Download scanning, user judgement |
| Browser prompt simulation | Page shows a fake update or codec style prompt, clearly bounded to test targets | Engaged | Awareness of prompt-based lures |
| Redirect chain test | Short link or redirect through engagement hops | Delivered, engaged | Redirect and reputation controls |
| Ad-slot simulation | Engagement creative placed in an internal test channel | Engaged | Content and script controls |

### Supply vector concepts

| Technique | Concept at PoC level | Stage proved | Key control tested |
|---|---|---|---|
| Test package in a dependency feed | A benign test version consumed by a test project | Established in build | Dependency pinning, provenance checks |
| Vendor-portal simulation | Engagement page stands in for a supplier download | Engaged, executed | Supplier verification habits |
| Update-channel simulation | Test update offered to test hosts through the real channel design | Executed | Update signing and approval workflow |
| Shared-template delivery | Document template carrying the test behaviour, shared internally | Opened, executed | Template sourcing controls |
| Managed-service path test | Agreed test through a provider's access route, with the provider informed where required | Established | Third-party access control and logging |

### Remote service access concepts

| Technique | Concept at PoC level | Stage proved | Key control tested |
|---|---|---|---|
| Test account sign-in | Agreed test account used on an exposed service | Established | MFA, conditional access, logging |
| Default-credential check | Vendor defaults tried on in-scope lab or test devices | Established if accepted | Build and commissioning process |
| Password-spray simulation | A tiny, agreed attempt set against test accounts only | Attempt recorded | Lockout, detection, MFA coverage |
| Exposed portal review | Public portal features tested without sign-in | Engaged | Pre-auth surface, information leakage |

Rules for this family: attempt volumes are agreed in advance and
kept tiny, lockout of a real user is a stop event, and any accepted
credential is reported to the sponsor the same day and changed
under the sponsor's direction.


## Tooling

Tooling is described by role and concept. Use engagement-owned
infrastructure and the tooling your environment provides; record
versions and configuration in the delivery log.

### Engagement infrastructure

| Role | Tooling concepts | Notes |
|---|---|---|
| Mail sending | Engagement mail server or service with correct SPF, DKIM, DMARC | Broken authentication invalidates filter tests |
| Domains | Engagement-registered lookalike-neutral domains | Neutral names; do not squat a real brand |
| Web hosting | Engagement host for landing, delivery, and redirect pages | TLS on every page; log every request |
| Beacon receiver | Minimal logging endpoint for PoC callbacks | Accept only the agreed fields; reject the rest |
| Test channel | Controlled remote-session tooling for the foothold proof | Time-boxed, logged, closed at phase end |
| Telephony | Engagement number for callback designs | Record only with the sponsor's agreed notice |

### Build and analysis

| Role | Tooling concepts | Notes |
|---|---|---|
| Terminal work | A shell for build, packaging, hashing, and log review | Hash every artefact before delivery |
| Payload build | Scripting and document tooling for test artefacts | Build in a lab VM, not on a daily-use machine |
| Protocol analysis | Packet and mail analysers for delivery debugging | Confirm headers, routing, and filter stamps |
| Log analysis | Structured log queries over delivery and beacon logs | One clock across all infrastructure |
| Endpoint lab | Test hosts matching target configuration classes | Verify beacon, kill condition, and cleanup here first |

### Engagement management

| Role | Tooling concepts | Notes |
|---|---|---|
| Target list handling | A controlled list matched to the scope record | The send log must reconcile to this list exactly |
| Wave tracking | A simple tracker per wave and stage | Delivered is not engaged; keep stages separate |
| Evidence store | Access-controlled storage for logs and artefacts | Contains staff-related data; handle accordingly |

## Evidence & reporting

Use the chain Evidence -> Finding -> Path for every reported item,
including negative results where a control stopped the attempt.

### Evidence

Collect, for each vector and wave:

- The scope record lines authorising the vector and target list.
- The send log: timestamp, recipient identifier, artefact hash.
- Delivery evidence: mail or platform delivery records.
- Engagement telemetry: opens, clicks, submissions, callbacks,
  each as a separate stage with timestamps.
- Beacon records: engagement identifier, host and user identifiers
  as agreed, execution timestamp.
- Session records for any established foothold: start, end, actions.
- Control evidence: filter verdicts, sandbox results, alerts, and
  SOC notes where the sponsor shares them.
- The cleanup record and its verification.

Evidence handling:

- Staff-related telemetry is personal data: minimise it, restrict
  access, and follow the recorded retention rule.
- Store the target list and results separately from the general
  engagement evidence where the sponsor requires it.
- Timestamps use the single agreed clock; note any source that
  cannot be synchronised.

### Finding

Write each finding with:

| Field | Content |
|---|---|
| Title | Vector, stage reached, and control gap in one line |
| Affected scope | Population or systems tested, in aggregate terms |
| Evidence | Send, telemetry, beacon, and control references |
| Preconditions | Position and access an actor needs to repeat this |
| Demonstrated stage | The furthest stage actually proved, named exactly |
| Untested stage | What was not attempted, and why |
| Control performance | Which controls fired, which did not, with evidence |
| Impact framing | What this stage enables in a real attack, stated plainly |
| Remediation | Specific mail, web, endpoint, identity, or process change |
| Retest criterion | The repeat test and result that closes the finding |

### Path

Describe the path an actor would take, step by step:

1. Obtain a delivery route to the same population or system.
2. Deliver an artefact of the same class as the test artefact.
3. Reach the demonstrated stage: engagement or execution.
4. Establish the demonstrated access, if that stage was proved.
5. Continue only as far as the engagement actually proved.

Rules for paths:

- A click is reported as a click, execution as execution; never
  upgrade a stage in the narrative.
- Rates are reported with their denominators: executed out of
  delivered, not a bare percentage of an unstated base.
- Where a control stopped a stage, the path says so and stops there.
- Individual results stay out of the path narrative; it describes
  the route, not the people.

## Defence notes

Defences worth recommending, grouped by the stage they break:

| Stage broken | Defence | Notes |
|---|---|---|
| Delivered | Mail authentication enforcement and filtering | DMARC enforcement helps against exact-domain abuse |
| Delivered | Attachment sandboxing and type blocking | Block executable content classes the business does not need |
| Delivered | External sender tagging and display-name controls | Cheap, visible, measurably useful |
| Engaged | Link rewriting and time-of-click analysis | Must cover chat and calendar, not only mail |
| Engaged | Browser isolation or protected browsing for risky links | Breaks the path after the click |
| Engaged | Fast, blameless user reporting with feedback | A report in minutes beats a perfect filter |
| Executed | Application control and script control | Allowlisting beats chasing file hashes |
| Executed | Macro and active-content policy | Default-off, exceptions by group |
| Executed | Endpoint detection with protocol-aware alerting | Alert on beacon-like callbacks from new processes |
| Established | MFA and conditional access everywhere | Phishing-resistant factors for privileged users first |
| Established | Egress filtering and proxy authentication | A beacon that cannot leave is a detection, not a breach |
| Established | Segmentation from user endpoints | Limits what a first foothold can reach |
| Supply path | Dependency pinning, provenance, and signing checks | Verify in the build, not by policy document |
| Supply path | Supplier access review and time-boxed accounts | Standing vendor access is a standing path |
| All stages | Rehearsed response to a reported phish | The exercise should end with the SOC practised, too |

## Common mistakes

Operator mistakes:

- Sending before the scope record names the recipients and vectors.
- Building a payload that does more than the record allows, because
  a standard template does it by default.
- Using a distress, pay, or discipline pretext to lift the click rate.
- Sending to a distribution list whose membership was never checked.
- Collecting real credentials on a test page instead of a submission
  event with the secret discarded.
- Losing the target list reconciliation: sent versus authorised.
- Leaving test accounts, mail rules, domains, or payloads in place
  after the window closes.
- Announcing results to tested staff before the sponsor's disclosure
  step, or never disclosing at all.
- Reusing engagement infrastructure or domains for another client.

Analysis mistakes:

- Reporting opens as compromises and clicks as breaches.
- Quoting a rate without the delivered base it came from.
- Blaming individuals for a path that three controls should have
  broken earlier.
- Claiming a supply path is open after testing only a simulation,
  without stating that boundary.
- Ignoring the negative evidence: a stopped wave is a finding too.

Reporting mistakes:

- Naming staff in a general report without an agreed reason.
- Severity that assumes post-access phases never authorised or run.
- No artefact inventory, so cleanup cannot be verified.
- No retest design, so the exercise cannot be repeated comparably.

## Self-check

Before delivering work from this skill, confirm each line:

- [ ] The authorization record names the sponsor, test users or
      targets, vectors, and limits, and predates any delivery.
- [ ] Staff-facing testing was explicitly authorised, not inferred
      from a general test permission.
- [ ] Every recipient reconciles to the recorded target list.
- [ ] Banned pretext themes were not used, in any wave.
- [ ] The payload is beacon-level PoC, with a tested kill condition.
- [ ] No real credentials were collected, kept, or reused.
- [ ] Delivery stayed inside recorded volume, window, and rate limits.
- [ ] Every established session is logged with start and end times.
- [ ] No pivot, escalation, or data collection happened in this phase.
- [ ] Stages are reported exactly: delivered, engaged, executed,
      established, with denominators for every rate.
- [ ] Each finding follows Evidence -> Finding -> Path.
- [ ] Results are aggregated; individuals are named only as agreed.
- [ ] Cleanup is complete and verified: artefacts, accounts, rules,
      redirects, and infrastructure.
- [ ] Disclosure to tested staff happened with the sponsor, or a
      dated plan for it is recorded.
- [ ] Telemetry retention follows the record, and the evidence
      store access matches the data it now contains.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
