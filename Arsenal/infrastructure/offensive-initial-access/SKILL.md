---
name: offensive-initial-access
description: Plan and execute initial access in authorized engagements, covering phishing delivery, drive-by delivery, and supply vectors at proof-of-concept level with in-scope test users and targets.
---

# Initial Access

Methodology for gaining a first, evidenced foothold in an authorized engagement, using phishing, drive-by, and supply vectors at proof-of-concept level only.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

> **The principle:** Initial access is the step where an engagement stops being external observation and becomes a demonstrated presence inside the target environment.

It is also the step with the highest risk of harming people who never agreed to be part of the test: recipients, help-desk staff, suppliers, and bystanders on shared infrastructure.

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

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. For initial access this record is the engagement's main protection and the test users' main protection. No record, no delivery.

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

```mermaid
flowchart LR
    A["1 · Design and authorise"] --> B["2 · Build engagement infrastructure"] --> C["3 · Build and verify the proof-of-concept payload"] --> D["4 · Deliver in a controlled wave"] --> E["5 · Confirm and bound the foothold"] --> F["6 · Close, clean up, and disclose"]
```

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

> [!TIP]
> Tooling is described by role and concept. Use engagement-owned infrastructure and the tooling your environment provides; record versions and configuration in the delivery log.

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

## MITRE ATT&CK mapping for initial access

Initial access is tactic TA0001 in MITRE ATT&CK Enterprise. Every
vector in an engagement should be mapped to a technique ID before
delivery, so findings, detections, and retests share one vocabulary
with the defence team. The table below is the canonical mapping used
throughout the rest of this skill.

| Technique ID | Technique name | Typical engagement use | Primary evidence source |
|---|---|---|---|
| T1566.001 | Phishing: Spearphishing Attachment | Malicious document or archive to test users | Mail gateway, sandbox, EDR |
| T1566.002 | Phishing: Spearphishing Link | Link to engagement credential or delivery page | Mail gateway, proxy, IdP logs |
| T1566.003 | Phishing: Spearphishing via Service | Message via chat, social, or collaboration service | SaaS audit log, chat admin log |
| T1566.004 | Phishing: Spearphishing Voice | Vishing call to help desk or test user | Telephony log, help-desk ticket |
| T1189 | Drive-by Compromise | Browser visits compromised or simulated site | Proxy, browser telemetry, EDR |
| T1200 | Hardware Additions | Rogue test device plugged into in-scope network | NAC, switch logs, physical log |
| T1091 | Replication Through Removable Media | Labelled test USB or media | Endpoint device control, EDR |
| T1133 | External Remote Services | VPN, RDP, Citrix, or remote portal sign-in | VPN gateway, IdP, firewall |
| T1078 | Valid Accounts | Test or compromised account used for entry | IdP sign-in log, SIEM |
| T1190 | Exploit Public-Facing Application | Web app or edge appliance exploit | WAF, app log, EDR, netflow |
| T1195.001 | Supply Chain: Compromise Software Dependencies | Test package in dependency feed | Build log, artefact repository |
| T1195.002 | Supply Chain: Compromise Software Supply Chain | Tampered update or installer simulation | Update server, code-signing log |
| T1199 | Trusted Relationship | Access via MSP, vendor, or partner account | Vendor access log, IdP federation log |
| T1071.001 | Application Layer Protocol: Web (C2 context) | Beacon over HTTP/S after execution | Proxy, DNS, EDR network events |

Mapping rules:

- One delivery can map to several techniques; record the primary
  technique that produced the foothold and the supporting techniques
  that enabled delivery.
- A technique that was attempted but blocked is still mapped, with
  the stage recorded as blocked and the blocking control named.
- Do not map post-access activity to initial access. Persistence,
  privilege escalation, and lateral movement belong to their own
  tactics and their own authorisation.
- When reporting to a client that uses ATT&CK Navigator, export the
  technique list with stage annotations rather than a bare heat map.

### Initial access kill-chain position

| Position | Question the stage answers | Engagement artefact |
|---|---|---|
| Reconnaissance (TA0043) | Who or what is reachable, and by which route? | Target list, exposed-service inventory |
| Resource development (TA0042) | What domains, accounts, and hosts will deliver? | Engagement infrastructure register |
| Initial access (TA0001) | Did the delivery produce execution or sign-in? | Beacon log, sign-in log |
| Execution (TA0002) | Did code run in the intended user context? | EDR process tree for the test host |
| Persistence (TA0003) | Not in scope for this skill by default | Explicitly recorded as not attempted |

## Phishing payload classes — deep expansion

Phishing remains the most frequently exercised initial-access family
because it tests mail controls, endpoint controls, identity controls,
and human reporting in a single chain. The expansion below separates
payload classes that are often collapsed into a single "phishing"
line in a report. Each class has a different control surface and a
different detection signature, and they must be tested and reported
separately.

### Spearphishing attachment classes (T1566.001)

| Payload class | File/container | Execution trigger | What it proves if it runs | Controls that should stop it |
|---|---|---|---|---|
| Office macro document | .docm, .xlsm, .pptm | User enables macros, or auto-open handler | Macro policy is permissive for this population | Macro blocking, Protected View, ASR rules |
| Office template injection | .docx referencing remote template | Document open fetches remote template | Remote template loading is allowed | Proxy filtering, Office template policy |
| OLE / embedded object document | .docx, .rtf with embedded object | User double-clicks embedded object | Embedded-object handling is unsafe | Attachment sandbox, OLE restrictions |
| PDF with embedded action | .pdf with JavaScript or launch action | PDF opens in vulnerable or permissive reader | Reader policy allows active content | PDF reader hardening, sandbox detonation |
| Spreadsheet formula abuse | .xlsx with external links / DDE-class behaviour | Recalculation or external link refresh | External content loading is allowed | Excel external-content policy |
| Archive-wrapped executable | .zip, .7z, .rar containing test EXE | User extracts and runs | Archive scanning and MOTW propagation fail | Gateway archive scan, MOTW, SmartScreen-class checks |
| Archive-wrapped script | .zip containing .js, .vbs, .ps1, .bat test file | User double-clicks script | Script interpreter association is unsafe | Script control, AMSI, file association policy |
| Disk image container | .iso, .img, .vhd | User mounts and runs inner file | Mounted content bypasses MOTW handling | Image-mount policy, EDR on mounted volume |
| Shortcut file | .lnk | User double-clicks shortcut | Shortcut target execution is unrestricted | LNK scanning, application control |
| HTML file attachment | .html, .htm | User opens in browser, page runs locally | Local HTML is trusted by browser/endpoint | Attachment type blocking, browser policy |
| OneNote notebook | .one with embedded file | User clicks embedded file prompt | OneNote embedded-file warning is bypassed or ignored | OneNote embedded-file blocking policy |
| Calendar file with attachment/link | .ics | Invite accepted or link clicked | Calendar path bypasses mail link controls | Calendar scanning, link rewriting coverage |

Notes on attachment testing:

- Always test the exact file type the business actually receives.
  Blocking .exe while allowing .iso is a common real-world gap, and
  the finding is the gap between type policies, not the payload.
- Record the Mark of the Web (MOTW) state at each hop: mail gateway,
  extraction tool, mounted image, and browser download. Many bypass
  findings are really MOTW-propagation findings.
- A sandbox detonation that executes the payload in the vendor cloud
  does not prove endpoint execution. Report sandbox verdict and
  endpoint outcome as separate stages.
- For proof-of-concept work, the attachment payload remains a beacon.
  Real-world attachment payloads often stage a loader; the engagement
  should state explicitly that staging was simulated, not performed,
  unless the scope record authorises a loader-class test.

### Spearphishing link classes (T1566.002)

| Link class | Delivery shape | Destination | Stage proved | Key detection |
|---|---|---|---|---|
| Direct delivery link | Plain URL in body | Engagement landing page | Click | Proxy log, mail click log |
| Redirector link | Short or multi-hop redirect | Landing page after hops | Click through redirect chain | Redirect reputation, proxy chain log |
| Credential harvest simulation | Link to simulated sign-in page | Page records submission event only | Submission event | IdP impossible-travel, page takedown feeds |
| Adversary-in-the-middle simulation | Proxy-style page concept, test accounts only | Simulated session capture for test account | Session risk for test account | Token binding, FIDO2, conditional access |
| OAuth consent link | Link to consent screen for a test app | IdP consent page | Consent granted to test app | Consent policy, app governance log |
| QR code to link | Image with QR code in mail or poster | Mobile browser opens landing page | Mobile click outside mail controls | Mobile proxy, MDM browser policy |
| Link in attachment | URL inside PDF or document | Landing page | Click from document context | Document sandbox, proxy |
| Link via file-share notification | Simulated share notification | File-share landing simulation | Click on trusted notification style | Share-notification verification habits |
| Voice-message / fax notification lure | "New voicemail" style message | Landing page | Click | Mail filtering for notification lures |
| Password-expiry / MFA-enrolment lure | Urgency-themed message | Simulated enrolment page | Submission event | Help-desk verification, awareness |

Link-specific rules:

- The landing page for a credential simulation must never store a
  real secret. Record the event, the timestamp, and the test account
  identifier only, then discard the submitted value in memory.
- Test the full click path the user actually takes: mail client link
  rewriting, browser, proxy, TLS inspection, and IdP. A link that is
  blocked in Outlook desktop but allowed in mobile mail is two
  different findings.
- Include at least one link test that exercises the reporting path:
  the test message should be reportable with the organisation's
  phish button, and the SOC handling of that report is part of the
  evidence.

### Spearphishing via service (T1566.003) and voice (T1566.004)

| Channel | Example delivery | Why it bypasses mail controls | Control to test |
|---|---|---|---|
| Internal chat (Teams/Slack-class) | External or guest message with link/file | Chat is often excluded from link rewriting | External tagging, chat DLP, link scanning in chat |
| Collaboration guest access | Guest invited to shared channel, posts file | Guest trust is inherited by the channel | Guest policy, file scanning in collaboration |
| Social / professional network | Direct message with link | Personal context, no corporate mail filter | Awareness, out-of-band verification habit |
| SMS / messaging app | Short message with link | No mail gateway in path at all | Mobile management, smishing reporting route |
| Voice call to user | Caller asks user to open page or run file | Human trust, no technical filter | Callback verification procedure |
| Voice call to help desk | Caller requests password reset or MFA reset | Help-desk procedure is the control | Identity proofing at reset, manager approval |
| Video-call lure | Meeting invite with link or "update" prompt | Meeting context creates urgency | Meeting-join policy, update verification |

Help-desk social engineering deserves separate treatment because the
target is a procedure, not a person:

| Help-desk request class | Pretext shape (concept) | Procedure that should defeat it | Evidence of failure |
|---|---|---|---|
| Password reset | Caller claims lockout before a deadline | Callback to registered number, manager approval | Reset performed on caller-supplied proof only |
| MFA reset / re-enrolment | Caller claims new phone | In-person or video proofing, waiting period | MFA reset with no independent verification |
| SIM / number change | Caller requests contact number change | Out-of-band confirmation to old number | Number changed, enabling later resets |
| Access exception | Caller requests VPN or app exception | Ticket with approver, time-boxed grant | Verbal exception with no ticket |
| Executive exception | Caller claims executive urgency | Same procedure, no bypass for seniority | Procedure skipped under claimed urgency |

Public incident analyses of help-desk attacks, including the 2023
intrusions attributed to Scattered Spider (UNC3944) against hospitality
and gaming organisations, repeatedly show the same pattern: the
technical controls were adequate, but the reset procedure accepted
caller-supplied identity proof. Engagements should test the procedure
with an agreed script and a sponsor listening, never by improvising
pressure on an individual agent.

## Malicious document and container formats

Attackers shifted formats each time defenders blocked the previous
one: macros to disk images, disk images to OneNote, OneNote to HTML
smuggling and LNK files. An engagement that tests only one format
proves only one policy line. The tables below give the per-format
expansion an operator needs to design a format matrix.

### Format evolution and why each format was adopted

| Era pattern | Format | Defender change that drove the shift | Residual weakness |
|---|---|---|---|
| Classic macro era | VBA in .doc/.xls | Default macro blocking for internet files | Trusted-location and signed-macro exceptions |
| Container era | ISO/IMG/VHD | MOTW did not propagate into mounted images in older builds | Mount policy, inner-file scanning |
| Notebook era | OneNote .one | OneNote was rarely blocked and embedded files ran with a single extra click | Embedded-file policy added later by vendor |
| Shortcut era | LNK in archives or shares | LNK files were unscanned in some gateways | LNK target inspection |
| HTML era | HTML smuggling attachments | Browser assembles the payload locally, gateway sees only HTML | Browser download policy, EDR on assembly |
| Cloud-share era | Link to file on consumer share | File never crosses the mail gateway as an attachment | Share-link reputation, proxy inspection |

### Macro documents — technical detail

| Aspect | Detail to test | PoC-safe approach |
|---|---|---|
| Auto-execution entry points | AutoOpen, Document_Open, Workbook_Open class events | Beacon in the entry point only; no other routine |
| Signed macro | Document signed with engagement certificate | Tests whether signature alone earns trust |
| Trusted location | Document placed in a trusted folder path | Tests trusted-location inventory hygiene |
| Remote template | Document pulls template from engagement host | Beacon is the template fetch itself |
| Child process behaviour | Real malware spawns processes from Office; PoC must not | Record that this step was simulated, not run |
| Detection | AMSI for VBA, Office process telemetry | Collect EDR verdict for the test document |

Microsoft's default blocking of VBA macros in files from the
internet, rolled out in 2022, materially changed this vector.
Engagements should verify the block actually applies to the target
population's Office build and channel, rather than assuming the
vendor default is in force; older builds, excluded groups, and
trusted exceptions are the usual findings.

### LNK (Windows shortcut) files

| LNK property | Abuse pattern in real intrusions | Test point |
|---|---|---|
| Target path | Points to a script interpreter or engagement test file | Does the gateway/EDR inspect LNK targets? |
| Arguments | Carries command-line arguments to the target | Are argument-bearing LNKs flagged? |
| Icon location | Icon fetched from a remote path, leaking a connection | Does opening the folder trigger a fetch? |
| Working directory | Set to an attacker-controlled share path | Is share-based execution blocked? |
| Relative path | Resolves target relative to the LNK location | Does application control follow the resolution? |
| Delivery wrapper | LNK inside ZIP, ISO, or on a file share | Does each wrapper get the same inspection? |

LNK files were used at scale in campaigns delivering commodity
loaders after macro blocking tightened. For PoC work, the LNK target
is the engagement beacon executable or script on engagement
infrastructure; the finding is whether the LNK was scanned, blocked,
or executed, not the beacon itself.

### ISO / IMG / VHD disk-image smuggling

| Step | Real-attack behaviour | Engagement test |
|---|---|---|
| Delivery | Image file attached or linked; gateway sees a benign container | Send image through the real mail/web path |
| Mount | User double-clicks; OS mounts the image as a drive | Record mount success and drive assignment |
| MOTW handling | Inner files historically lacked MOTW, skipping Protected View and SmartScreen-class checks | Check MOTW on the inner test file after mount |
| Inner payload | LNK, script, or executable inside the image | Inner file is the beacon artefact only |
| Detection opportunity | EDR sees mount event plus child execution from mounted volume | Ask SOC whether mount-plus-execute alerted |

Vendor behaviour has changed over time: newer Windows builds
propagate more zone information and security products increasingly
scan mounted images. The engagement value is measuring the target's
actual build, not reciting the historical bypass.

### OneNote-class notebooks

| Aspect | Detail |
|---|---|
| Why it worked | .one files were seldom blocked at gateways, and embedded files could be positioned under overlay text or images that invited a click |
| Execution step | Victim clicks the embedded file; a warning dialog appears but can be dismissed |
| Vendor response | Microsoft added blocking of embedded file extensions in OneNote in 2023, aligned with Outlook/Word/Excel/PowerPoint lists |
| Test design | Embed the beacon file in a test notebook; record gateway verdict, client warning, and execution separately |
| Residual risk | Extensions outside the block list, and unmanaged or older clients |

### HTML smuggling

HTML smuggling assembles the payload in the browser from encoded
data inside an HTML file, so the file that crosses the gateway is
not the file that lands on disk.

| Component | How it works at concept level | Detection point |
|---|---|---|
| Carrier HTML | Contains a large encoded blob (often base64) and a small script | Gateway content inspection of blob entropy/size |
| Assembly script | Decodes the blob into a Blob object in the browser | Browser telemetry, script policy |
| Download trigger | Browser saves the assembled file as a download | Download scanning, MOTW assignment by browser |
| Resulting file | ZIP, ISO, or executable appears in Downloads | Endpoint scan on the assembled file |
| Engagement variant | HTML assembles a harmless text or beacon file | Proves the assembly path without a real payload |

Because the assembled file is created by the browser, it normally
carries MOTW from the browser download, which is itself a testable
control: does Protected View or SmartScreen-class checking fire on
the assembled artefact?

### Other container and lure formats

| Format | Vector role | Test note |
|---|---|---|
| CHM (compiled HTML help) | Historically executed content on open | Test whether CHM is blocked at gateway and endpoint |
| HTA | HTML application executed outside browser sandbox in older estates | Largely legacy; test only where estate still supports it |
| MSC / CPL / control-panel files | Occasionally abused as execution shortcuts | Include in attachment type matrix if estate allows them |
| SVG with embedded script | Image file carrying script, used in mail and web lures | Test mail rendering and browser handling |
| QR image (PNG/JPG) | Moves the click to an unmanaged phone | Test mobile path, not the image itself |
| Malicious calendar invite | .ics with link or attachment, auto-added to calendar | Test calendar-client link handling |
| Teams/Slack file share | File delivered inside collaboration tool | Test in-tool scanning and external tags |

### Attachment format test matrix (planning template)

| Format | Sent | Gateway verdict | Sandbox verdict | Endpoint verdict | User-stage result | Finding ID |
|---|---|---|---|---|---|---|
| .docm macro |  |  |  |  |  |  |
| .docx remote template |  |  |  |  |  |  |
| .pdf active content |  |  |  |  |  |  |
| .zip + EXE |  |  |  |  |  |  |
| .zip + LNK |  |  |  |  |  |  |
| .iso + LNK |  |  |  |  |  |  |
| .one embedded file |  |  |  |  |  |  |
| .html smuggling |  |  |  |  |  |  |
| .html direct link |  |  |  |  |  |  |
| QR image |  |  |  |  |  |  |

## Web delivery — drive-by and watering hole

### Drive-by compromise (T1189)

A drive-by requires no click on a downloaded file: the browser visit
itself is the delivery. Modern drive-bys rarely use a raw browser
exploit against a patched browser; they more often use social
engineering inside the page, fake updates, or malicious advertising
redirects. Test design must distinguish these classes.

| Drive-by class | Mechanism at concept level | What the user sees | Control that breaks it |
|---|---|---|---|
| Exploit kit (historical) | Fingerprints browser/plugins, serves matching exploit | Nothing, or a crashed tab | Patching, browser sandbox, exploit protection |
| Fake update prompt | Page claims browser or media component is out of date | Convincing update dialog with download | User training, download scanning, admin rights absence |
| Fake CAPTCHA / verification prompt | Page instructs user to paste or run a command to "verify" | Instructions to open a run dialog or terminal | Awareness, script control, clipboard/run-dialog monitoring |
| Malvertising redirect | Ad slot redirects to lure or download page | Unexpected redirect from a legitimate site | Ad filtering, script control, proxy categories |
| Notification spam path | Page requests notification permission, then pushes lures | Browser notifications with fake alerts | Notification policy, browser management |
| Extension lure | Page prompts installation of a malicious extension | Store-style install prompt | Extension allowlisting, managed browser policy |
| Download prompt (ClickFix-class pattern) | Page displays error and steps to fix it by running a command | "Fix" instructions involving clipboard content | AMSI, EDR command-line logging, user reporting |

The fake-verification pattern (widely reported in 2024 under names
such as ClickFix) is instructive: no exploit is involved. The page
copies a command to the clipboard and instructs the visitor to paste
it into a run dialog or terminal. The engagement variant uses a
command that only writes a marker file or beacons, and the finding
is whether command-line telemetry and user reporting catch a
browser-originated execution instruction.

### Watering hole (part of T1189 / T1204)

| Aspect | Real-attack pattern | Engagement simulation |
|---|---|---|
| Site selection | Site frequented by the target population: industry forum, supplier portal, regional service | Engagement page promoted through an agreed internal channel |
| Compromise method | Legitimate site modified, or its ad/tag supply chain abused | No third-party site is touched; simulation uses engagement property only |
| Targeting | Fingerprinting limits delivery to intended visitors | Test page logs only agreed telemetry |
| Payload | Exploit, fake update, or download lure | Download lure for the beacon file |
| Detection | Proxy category, referer analysis, threat-intel domain feeds | SOC asked whether the visit pattern alerted |

Rules for web delivery work:

- Never compromise, deface, or inject into a real third-party site.
  Watering-hole testing is simulated on engagement property, or run
  as a tabletop against the client's own site with the site owner.
- Browser exploit testing belongs in a lab with the exact browser
  build, not against staff browsers in production.
- Record browser name, build, patch level, and managed/unmanaged
  state for every web-delivery result; the same page is a different
  test on a managed browser than on a personal one.

### SEO poisoning and search-result delivery

| Step | Pattern | Engagement analogue |
|---|---|---|
| Poisoned result | Attacker content ranks for software-download or document searches | Not performed against public search; simulated with an internal search page |
| Lookalike download site | Site mimics a legitimate software download page | Engagement page with sponsor-approved neutral branding |
| Malicious sponsored result | Paid result above organic results for a brand or tool name | Tabletop review of the client's own brand exposure |
| Defence | Verified publisher downloads, application control | Recommend allowlisting and official-source habits |

## Exploitation of public-facing applications and edge appliances

Exploiting an internet-facing application (T1190) differs from
phishing in one decisive way: no user action is required, and the
foothold often lands with the privileges of a service or appliance
that sits at a trusted network boundary. This is the vector class
behind several of the largest published intrusions, and the class
where patch latency is measured most honestly.

### Classes of public-facing target

| Target class | Examples of the class | Typical privilege on success | Typical detection source |
|---|---|---|---|
| Web application (custom) | Client portal, e-commerce, bespoke API | App service account | WAF, app logs, EDR |
| Web application framework / CMS | WordPress, Drupal, Joomla estates | Web server user | File integrity, WAF, EDR |
| Mail / collaboration server | Exchange, Zimbra-class on-prem servers | Service or SYSTEM-level context | EDR, web-shell file detection |
| Remote access gateway | VPN concentrator, Citrix-class gateway, RD Gateway | Appliance or gateway service context | Gateway logs, netflow, EDR |
| File transfer service | Managed file transfer appliances and servers | Service account with file access | File audit, DLP, netflow |
| Network edge appliance | Firewall / VPN appliance with web management | Appliance admin context | Appliance logs, config integrity |
| Identity federation server | AD FS-class token signing servers | Ability to forge assertions if keys are taken | IdP logs, token-signing cert monitoring |
| DevOps / CI exposed instance | Exposed build or admin consoles | Build or admin context | Console audit log, EDR |
| Database / middleware console | Exposed admin consoles and management ports | Data or admin context | DB audit, network logs |

### Certain, widely documented CVE examples

Only long-established, vendor-acknowledged examples are listed.
Each is a matter of public record in vendor advisories and CISA's
Known Exploited Vulnerabilities (KEV) catalogue.

| CVE | Product / component | Flaw class | Public significance |
|---|---|---|---|
| CVE-2021-26855 (ProxyLogon, with CVE-2021-26857/26858/27065) | Microsoft Exchange Server | SSRF leading to RCE chain | Mass exploitation in March 2021; web shells on on-prem Exchange worldwide |
| CVE-2021-34473 (ProxyShell chain, with CVE-2021-34523/31207) | Microsoft Exchange Server | Authentication bypass / RCE chain | Widely exploited in 2021 against unpatched Exchange |
| CVE-2021-44228 (Log4Shell) | Apache Log4j 2 | JNDI lookup RCE via logged input | Ubiquitous library flaw disclosed December 2021; exploitation within hours |
| CVE-2021-41773 / CVE-2021-42013 | Apache HTTP Server 2.4.49/2.4.50 | Path traversal to RCE | Rapid exploitation after disclosure in October 2021 |
| CVE-2019-11510 | Pulse Connect Secure VPN | Arbitrary file read (pre-auth) | Used to harvest credentials and seed later ransomware intrusions |
| CVE-2018-13379 | Fortinet FortiOS SSL VPN | Path traversal, credential file disclosure | Long-lived exploitation; credential lists circulated for years |
| CVE-2023-4966 (Citrix Bleed) | Citrix NetScaler ADC / Gateway | Sensitive information disclosure, session token leakage | Session hijacking at scale in 2023, including against patched-but-not-session-cleared systems |
| CVE-2022-26134 | Atlassian Confluence Server/Data Center | OGNL injection RCE (unauthenticated) | Exploited within days of June 2022 disclosure |
| CVE-2023-34362 | MOVEit Transfer | SQL injection leading to RCE / data theft | Mass exploitation by the Cl0p group in 2023; large-scale data theft |
| CVE-2017-5638 | Apache Struts 2 | OGNL injection via Content-Type header | The flaw behind the 2017 Equifax breach, per public reporting and congressional review |
| CVE-2014-0160 (Heartbleed) | OpenSSL | Memory disclosure | Historic example of memory-content leakage from a ubiquitous library |
| CVE-2019-0708 (BlueKeep) | Microsoft RDP | Pre-auth RCE in older Windows versions | Wormable flaw; mass patching campaign in 2019 |
| CVE-2020-1472 (Zerologon) | Windows Netlogon | Authentication bypass to domain controller | Critical domain-compromise risk on unpatched DCs |
| CVE-2023-27350 | PaperCut NG/MF | Authentication bypass / RCE | Exploited in the wild in 2023 against print management servers |
| CVE-2024-21893 | Ivanti Connect Secure / Policy Secure | SSRF in SAML component | Part of the January 2024 Ivanti edge-device exploitation wave |
| CVE-2023-46805 | Ivanti Connect Secure | Authentication bypass | Chained with CVE-2024-21887 (command injection) in 2024 intrusions |

Handling rules for CVE-based testing:

- Test only systems named in the scope record, with the exploit
  variant agreed in advance. Prefer version checks and safe
  proof-of-vulnerability probes over full exploitation where the
  question is only "are we exposed".
- A version banner is not proof of vulnerability, and a failed
  exploit is not proof of patching. Confirm patch state from the
  system itself with the sponsor where possible.
- Edge appliances often cannot run EDR. Compensate in the test plan
  with appliance log forwarding, config snapshots before and after,
  and netflow review.
- Session-token flaws (Citrix Bleed is the model example) require
  session invalidation after patching. A retest that only checks the
  patch level will miss live hijacked sessions; include a session
  review step.
- Web shells are the classic post-exploitation artefact of Exchange
  and Confluence exploitation. Engagement cleanup must include a
  web-root file-integrity comparison, even when the engagement's own
  shell was a harmless marker file.

### Web application exploitation classes (beyond named CVEs)

| Flaw class | Initial-access relevance | Safe engagement probe |
|---|---|---|
| SQL injection | Auth bypass or RCE via database features | Error/boolean probe on a test account; no data extraction |
| Deserialization flaws | RCE on crafted object submission | Vendor-safe check or version confirmation |
| Server-side template / expression injection | RCE via template evaluation | Marker evaluation on a test page only |
| File upload | Web shell or stored payload via upload feature | Upload the harmless marker file; confirm handling |
| SSRF | Reach internal services from the app's position | Request to engagement callback host only |
| Authentication bypass | Direct entry without credentials | Confirm with test account and sponsor notification |
| Exposed debug / admin endpoints | Direct admin function access | Read-only confirmation, screenshot, stop |
| Default or weak admin credentials | Console takeover | Agreed attempt set on named consoles only |

### Edge appliance exploitation — engagement workflow

1. Inventory every internet-facing appliance and its firmware or
   software version from the sponsor's asset record; reconcile
   against an external scan the sponsor authorises.
2. Cross-check versions against CISA KEV and vendor advisories;
   produce an exposure list ordered by exploitation status, not by
   CVSS alone.
3. For each candidate, agree the proof level: version confirmation,
   safe probe, or full PoC on a named test instance.
4. Snapshot appliance configuration before any active test.
5. Run the test inside a window with the network team on call;
   appliance crashes are a known risk of edge testing.
6. Review appliance logs, forwarded SIEM events, and netflow for
   the test window; record which detections fired.
7. Restore configuration, rotate any credentials the test touched,
   and confirm the appliance is back to its managed state.

## External remote services (T1133) and valid accounts (T1078)

| Service | Exposure pattern | Test design | Controls tested |
|---|---|---|---|
| VPN gateway | Portal or client access with password-only auth | Test account sign-in; agreed credential attempt set | MFA, device certificates, geo policy |
| RDP | Directly exposed RDP listener | Banner/version confirmation; no brute force beyond agreed set | Network-level authentication, gateway use, lockout |
| Citrix / VDI gateway | Web portal to virtual desktops | Test account sign-in and session launch | MFA, endpoint checks, session recording |
| SSH | Internet-facing SSH on servers or appliances | Key-only confirmation; agreed password check on test account | Key policy, fail2ban-class throttling, MFA |
| Webmail / OWA-class portal | Browser mail access | Test account sign-in from a new network | Conditional access, MFA, legacy protocol blocking |
| Cloud console | Management portal sign-in | Test account sign-in | MFA, privileged access workstations, alerting |
| SaaS admin portals | Vendor admin consoles | Inventory and MFA confirmation with sponsor | SSO coverage, break-glass account control |

Password spraying and credential stuffing — engagement constraints:

| Constraint | Rule |
|---|---|
| Account set | Named test accounts only, unless the sponsor explicitly authorises a bounded production-account design with lockout monitoring |
| Attempt volume | Smallest set that proves detection; agreed in writing before starting |
| Password set | A tiny list of season/company-pattern passwords agreed with the sponsor; never real breached credentials of the client's staff |
| Lockout | Any real-account lockout is a stop event; help desk is pre-notified per the comms plan |
| Success handling | An accepted credential is reported the same day, the session is closed, and the sponsor directs the password change |
| Detection goal | The primary product is detection evidence: did the SIEM alert on the pattern, and how fast? |

Valid-account access is often the least technical and most damaging
route in published intrusions: a single VPN password without MFA has
opened many networks. The engagement finding should state plainly
which services accept a password alone, from any network, with no
device condition — that sentence is usually the whole remediation
case.

## Supply-chain vectors — deep expansion

Supply-chain initial access (T1195, T1199) trades one delivery for
many victims: the payload arrives through a channel the target
already trusts. Engagement work in this family is simulation-heavy,
because touching a real supplier or a real update channel without
every party's consent is out of bounds.

### Supply-chain vector classes

| Class | Mechanism | Historic public example (concept) | Engagement simulation |
|---|---|---|---|
| Software update compromise | Update server or signing process delivers tampered update | SolarWinds Orion (2020): trojanised updates distributed to customers, per vendor and government reporting | Test update through the client's own staging channel to test hosts |
| Dependency compromise | Malicious version of a library in a public or private feed | event-stream incident (2018): popular npm package transferred and backdoored | Test package version consumed by a test project only |
| Typosquatting / dependency confusion | Package name collides with an internal name and is fetched from a public feed | Dependency-confusion research (2021) demonstrated against many firms' build systems | Publish a clearly-marked test package name the sponsor owns; measure whether builds fetch it |
| Compromised installer | Download site or mirror serves a tampered installer | CCleaner (2017): signed but tampered installer distributed from official channels, per vendor reporting | Sponsor-hosted lookalike download exercise for test users |
| Trusted vendor / MSP access | Attacker uses the provider's legitimate remote access | Kaseya VSA incident (2021): ransomware pushed through MSP tooling, per public reporting | Agreed test of vendor account MFA, time-boxing, and logging with the vendor informed |
| Open-source maintainer takeover | Account or project control changes hands | xz Utils backdoor (2024, CVE-2024-3094): malicious code inserted into a ubiquitous compression library, caught before wide stable release | Tabletop: how does the client detect a compromised upstream in its SBOM? |
| Build system compromise | CI credentials or runners are the entry point | Codecov incident (2021): modified uploader script exfiltrated CI environment data, per vendor reporting | Test CI secret scoping and egress from runners |
| Hardware / firmware supply | Device arrives with modified firmware | Rarely proven publicly at scale; treated as a high-impact, low-frequency risk | Procurement verification review, firmware hash checks on sample devices |

### Supply-chain engagement rules

- Test packages are published under names and accounts the
  engagement owns, are clearly benign, and are removed afterwards;
  never publish a package that could be consumed by the public as if
  it were the real component.
- Dependency-confusion tests need a pre-agreed internal package name
  from the sponsor and a kill plan to unpublish; the beacon is a
  build-time callback to engagement infrastructure from the test
  build only.
- Vendor-path tests require the vendor's knowledge where the test
  uses the vendor's systems or accounts. Testing the client's side
  of the vendor path (logging, MFA enforcement, time-boxing) can be
  done with test vendor-style accounts the client creates.
- The report must separate "the client's build would fetch an
  external package with this name" (proven) from "the supplier is
  compromised" (not tested, not claimed).

### Software supply-chain defences to test for

| Defence | Test question |
|---|---|
| Dependency pinning and lockfiles | Does the build resolve exactly the locked versions? |
| Private feed proxying | Are public packages pulled through a controlled proxy with allowlisting? |
| Signature / provenance verification (Sigstore-class, SLSA concepts) | Does the pipeline verify provenance before promotion? |
| SBOM generation and review | Is there a current SBOM, and would a new component stand out? |
| Update signing and staged rollout | Are updates signed, and do test hosts receive them before production? |
| Vendor access time-boxing | Do vendor accounts expire, or are they standing access? |

## Removable media and physical vectors

### Removable media (T1091, T1200)

| Media class | Delivery design | Control tested | Cleanup |
|---|---|---|---|
| Labelled test USB (benign beacon file) | Handed to sponsor or placed per agreed rule | Device control, autorun-equivalent handling, EDR | Media recovered and logged by serial |
| USB with LNK / document lure | File on media invites the same click path as mail | Whether media origin relaxes endpoint checks | Same as above |
| Rogue test network device | Engagement device plugged into an in-scope port, sponsor-notified | NAC / 802.1X, port security, rogue-device detection | Device removed, NAC logs reviewed |
| Test charging-cable class device | Only where the sponsor explicitly requests hardware testing | USB data-path controls on endpoints | Device recovered; no data collected |

Rules:

- Media is labelled as engagement property where the design allows;
  unlabelled drops need explicit sponsor authorisation, a bounded
  area, and a recovery plan for every item.
- Never leave media in public areas, car parks, or anywhere a
  non-target (cleaner, visitor, member of the public) is the likely
  finder.
- The historic anchor for this vector is Stuxnet's use of removable
  media to cross an air gap (publicly analysed from 2010); the
  modern engagement lesson is narrower: device-control policy and
  user handling of found media, both of which are cheap to test and
  cheap to fix.

### Physical and in-person delivery

| Vector | Scope condition | Evidence |
|---|---|---|
| Tailgating test | Explicitly authorised, with a safety plan and an escort contact | Entry log, time, challenge (or absence of challenge) |
| Visitor-pretext test | Sponsor-approved pretext, no impersonation of emergency or government roles | Sign-in record, escort compliance |
| Desk-drop media | Named floors/desks only, sponsor escort aware | Recovery log per item |
| Printer / noticeboard QR | Internal areas only, engagement page destination | Scan telemetry from the engagement page |

Physical vectors stop immediately on any challenge by staff that
escalates beyond a polite question, on any safety concern, and on
any contact with a non-target member of the public.

## Cloud-identity initial access

Modern initial access increasingly targets identity rather than the
endpoint: if the attacker becomes a user, no payload needs to run.
This family tests the identity provider (IdP), its tokens, and its
consent and device flows.

### Illicit consent grants (OAuth consent phishing)

| Step | How the attack works at concept level | Defence |
|---|---|---|
| App registration | Attacker registers a legitimate-looking OAuth app with broad mail/file permissions | Verified-publisher requirements |
| Consent lure | User is sent a real IdP consent link for that app | User education: consent is a sign-in-equivalent decision |
| Consent granted | User approves; the app receives tokens — no password is ever entered, so MFA and password filters never fire | Admin consent workflow; user consent disabled or restricted |
| Access | App calls mail/file APIs with the granted scopes | App governance, scope review, token anomaly detection |
| Detection | IdP audit log records the grant: app ID, publisher, scopes, user | Alert on new app grants with high-privilege scopes |

Engagement design: register a clearly-named test app under the
engagement tenant or with sponsor approval, request the smallest
scope that proves the path (for example a read scope on a test
mailbox), and record whether user consent was possible at all,
whether an admin workflow intercepted it, and whether the grant
alerted. Revoke the grant and delete the app registration during
cleanup; list both in the artefact inventory.

### Token theft and session attacks — classes

| Class | Mechanism at concept level | Phishing-resistant control |
|---|---|---|
| Adversary-in-the-middle (AiTM) proxy phishing | Proxy relays the real sign-in, capturing credentials and the session cookie after MFA | FIDO2 / passkeys (origin-bound), token binding, conditional access |
| Session cookie theft by malware | Infostealer-class malware copies browser cookies/tokens from an endpoint | Endpoint protection, cookie encryption, short session lifetimes, re-auth for sensitive actions |
| Token replay from a new device | Stolen refresh or session token presented from attacker infrastructure | Device-bound tokens, IP/device conditional access, token replay detection |
| Device-code phishing | Victim is lured into entering a legitimate device code on the real IdP page, authorising the attacker's session | Device-code flow restrictions, user guidance, sign-in log review for device-code grants |
| MFA fatigue (push bombing) | Repeated push requests until the user approves one | Number matching, push rate limiting, user reporting route |
| Help-desk MFA reset | Social engineering converts a reset into full account entry (see help-desk table above) | Strong identity proofing for resets |
| Legacy protocol abuse | IMAP/POP/basic-auth paths that bypass MFA | Disable legacy authentication, protocol-level conditional access |
| Password spray against cloud IdP | Low-rate attempts across many accounts | Smart lockout, banned-password lists, spray detection analytics |

Published vendor research (including Microsoft's reporting on AiTM
campaigns and on device-code phishing attributed to Storm-2372 in
2025) shows these techniques succeeding against MFA-protected
accounts precisely because they attack the session or the consent,
not the password. Engagements should therefore include at least one
identity-class test whenever the scope includes cloud mail or files,
and should report token and consent controls separately from
password controls.

### Cloud and SaaS misconfiguration entry points

| Entry point | Example condition | Test approach |
|---|---|---|
| Public storage bucket / blob | Anonymous read or list enabled | Sponsor-confirmed read check; no bulk download |
| Exposed snapshot / image | Disk snapshot shared publicly | Inventory review with sponsor |
| Over-privileged service account key | Leaked or long-lived key in a repo or page | Repo secret scanning review; key rotation test |
| Publicly exposed admin console | Cloud resource with open management port | External scan reconciliation with asset inventory |
| Federation misconfiguration | Over-broad trust or claim mapping | Config review with IdP owner; test assertion with test account |
| Unrestricted app registration | Any user can register apps and consent | Consent test above |

## Device-code phishing — defence and detection deep dive

The token-theft table above lists device-code phishing as a single
row. It deserves a full section, because it is the identity attack
that most often surprises defenders: nothing is forged, nothing is
proxied, and no password is ever captured. This section is written
from the defender's chair. It explains the flow at the level a
detection engineer or identity administrator needs in order to
recognise it in logs, hunt for it, block it in policy, and scope an
incident correctly when it succeeds. It is deliberately not an
operator guide: there are no execution steps, no tooling, and no
lure material here, because none of that is what the defence side
needs.

The documented real-world reference point is Microsoft's February
2025 reporting on Storm-2372, a cluster Microsoft assessed with
moderate confidence as aligned with Russian interests, active
against government, NGO, IT, defence, telecommunications, health,
higher-education, and energy targets since August 2024. Microsoft
later (update of 31 July 2026) assessed Storm-2372 as an initial
access operations sub-cluster of Midnight Blizzard. The technique
was not exotic or zero-day; it was a standards-based OAuth flow
used exactly as specified, against people rather than software.

### The device authorization grant, explained for defenders

The device authorization grant is defined by RFC 8628, "OAuth 2.0
Device Authorization Grant". Microsoft's identity platform
implements it as the device code flow. Its legitimate purpose is
narrow and real: some devices cannot host a browser sign-in or
cannot accept typed credentials — smart TVs, IoT devices,
printers, Teams room and phone devices, and some command-line
tools. For those devices, authentication is split across two
devices: the constrained device asks for access, and the user
approves that request from a second device that has a browser and
a keyboard.

The moving parts, as Microsoft documents them:

| Part | What it is | Who holds it |
|---|---|---|
| `device_code` | A long string that identifies the pending authorization session between the client and the authorization server | The requesting client only; never shown to the user |
| `user_code` | A short string the user types to link their approval to the pending request | Shown to the user; entered by the user |
| `verification_uri` | The genuine IdP page where the user enters the code — for Microsoft Entra ID, `microsoft.com/devicelogin` | Visited by the user in their own browser |
| `expires_in` | Lifetime of the `device_code` and `user_code`; Microsoft documents that the user has 15 minutes to sign in from the moment the request is sent | Enforced by the IdP |
| `interval` | The number of seconds the client waits between polling requests | Followed by the requesting client |
| Token polling | The client repeatedly asks the token endpoint whether the user has approved yet, presenting the `device_code`; until approval it receives an authorization-pending response, and after approval it receives the tokens | The requesting client |

Read that table as a defender and the abuse property is visible
without any attack detail: the flow decouples the party that
requests the tokens from the party that authenticates. Nothing in
the protocol binds the authentication to the requesting device,
because binding them is impossible — the entire point of the flow
is that the two are different devices. So if the party requesting
the code is not the owner of a television but an attacker, and the
person approving it has been persuaded that the code is theirs to
enter, the protocol completes exactly as designed and the tokens
are delivered to the requester.

Three consequences follow, and each one defeats a control that
defenders commonly assume will fire:

1. Credential capture never happens. The approving user signs in
   on the genuine IdP page, under the genuine domain, with a valid
   TLS certificate. There is no lookalike page to detect, no URL
   to blocklist, and no credential-harvesting infrastructure to
   take down. URL inspection, safe-link rewriting, and browser
   isolation have nothing malicious to observe.
2. MFA is satisfied legitimately. Whatever the tenant requires —
   push approval, one-time code, or a phishing-resistant method —
   the real user completes it, on the real page, during the real
   sign-in. The resulting sign-in record shows a successful MFA
   because a successful MFA genuinely occurred. Policies and
   detections keyed on "MFA was not performed" or "MFA was
   bypassed" do not fire, because neither statement is true.
3. The password never leaves the IdP, so password-side controls
   are irrelevant to the outcome. Password strength, banned-
   password lists, smart lockout, and credential-leak detection
   all protect a secret the attacker never asked for. The
   attacker did not want the password; they wanted the tokens,
   and the flow hands the tokens to whoever holds the
   `device_code` when approval lands.

The one property defenders can still use is time and provenance.
The code is short-lived (15 minutes in Microsoft's
implementation), so the approval must happen while the requester
is actively polling — this is a live, interactive event in the
sign-in logs, not a dormant artefact. And the sign-in is recorded
against the client application that requested the code, which is
very often a Microsoft first-party client the user has never
knowingly used. Both properties become detection material below.

### What the resulting tokens mean for an incident

When the user approves, the polling client receives the standard
token set for the scopes it requested: an access token, and —
where offline access applies — a refresh token. Understanding
what each token is worth decides how big the incident is.

Documented lifetimes (Microsoft's configurable-token-lifetimes
documentation; refresh and session token lifetimes have not been
configurable through token lifetime policies since 30 January
2021, so these defaults are what tenants actually run):

| Token | Documented default | Incident meaning |
|---|---|---|
| Access token | A random value between 60 and 90 minutes (75 minutes on average); CAE-capable clients in CAE-aware sessions may receive long-lived tokens of up to 28 hours | Short-lived on its own, but already-issued access tokens are not revoked by session revocation — they remain valid until expiry except where Continuous Access Evaluation applies (below) |
| Refresh token | Maximum inactive time of 90 days; refresh tokens for single-page applications are limited to 24 hours | The durable prize. Each use silently exchanges it for a fresh access token (and typically a rotated refresh token), with no user interaction and no new MFA |
| Primary Refresh Token (PRT) | Issued when a device is registered or joined to the tenant and a user signs in on it | The escalation target: a PRT on an attacker-controlled registered device turns one phish into device-backed, persistent access |

Two behaviours widen the blast radius beyond the single app named
in the original request, and both are documented in published
research that responders should know by name:

- Family of Client IDs (FOCI). Secureworks Counter Threat Unit
  research ("Family Matters", ICEIS 2022, with a public research
  repository) documented an undocumented-at-the-time behaviour in
  Microsoft's implementation: refresh tokens issued to certain
  Microsoft first-party clients are Family Refresh Tokens,
  redeemable for access tokens in the name of other first-party
  clients in the same family. Secureworks studied roughly 600
  first-party clients and identified 16 that supported family
  refresh tokens. The defensive consequence is concrete: a token
  obtained through a device-code approval against one first-party
  client may be exchangeable across the family — mail, files,
  chat, and management APIs — even though the user only ever saw
  one approval, for one app. Scoping an incident to "the app in
  the sign-in log" understates it.
- Device registration as persistence. Microsoft's Storm-2372
  update of 14 February 2025 records the actor shifting to the
  client ID of the Microsoft Authentication Broker in the device
  code flow. Per Microsoft's reporting, that refresh token could
  be exchanged for a token for the Device Registration Service,
  used to register an actor-controlled device in the victim's
  tenant, and — with the same refresh token and the new device
  identity — to obtain a Primary Refresh Token. A registered
  device also changes how later sign-ins look: they can present
  as coming from a tenant-registered device rather than from
  anonymous infrastructure. Any device-code investigation that
  does not check for device registrations in the following hours
  is incomplete.

The revocation consequence ties these together. Revoking one
application's sessions does not retire a family refresh token,
and it does not unregister a device. Correct scoping is at the
user level (all refresh tokens for the user), plus the device
level (any device registered during the window), plus the
consent level (any grants made during the window). The playbook
below sequences exactly that.

### Detection engineering

Device-code phishing is unusually detectable for a phishing
technique, because the flow cannot hide what it is: the sign-in
log records the authentication protocol, and in most tenants
legitimate device-code use is rare, clustered, and attributable
to known devices and accounts. Detection fails in practice for a
mundane reason — nobody queries for the protocol value — not
because the telemetry is missing.

#### Sign-in log fields that identify the grant

In the Microsoft Entra sign-in logs, the field that identifies
this flow is the authentication protocol. In the admin center the
sign-in log filter is labelled "Authentication protocol", and the
device-code value is shown as "Device code". In the Log Analytics
and Microsoft Sentinel `SigninLogs` table the same data is the
`AuthenticationProtocol` column, and the device-code value is
`deviceCode`. Token redemptions that follow the interactive grant
land predominantly in the non-interactive sign-in logs
(`AADNonInteractiveUserSignInLogs` in Log Analytics), so a hunt
that only reads `SigninLogs` sees the approval and misses the
access that follows.

Fields worth projecting on every device-code hunt:

| Field (`SigninLogs` column) | Why it matters |
|---|---|
| `AuthenticationProtocol` | The discriminator: `deviceCode` selects this flow and only this flow |
| `ResultType` | `0` is success; failed or interrupted attempts still matter for spotting targeting |
| `UserPrincipalName` | The approving user — the victim account, not the requester |
| `AppDisplayName` / `AppId` | The client that requested the code; first-party clients the user does not normally use are a strong signal |
| `IPAddress` / `AutonomousSystemNumber` | The network the sign-in is attributed to; datacenter and proxy ASNs are inconsistent with a user approving from their usual network |
| `LocationDetails` | Geography of the sign-in, for comparison against the user's baseline |
| `DeviceDetail` | Device attributes recorded for the sign-in; a device-code approval frequently carries thin or unfamiliar device data compared with the user's managed device |
| `UserAgent` | Client software string; scripted or unusual agents stand out against the tenant's normal browser and app mix |
| `SessionId` / `CorrelationId` | The pivots: follow the session into non-interactive logs, audit logs, and any device registration that shares the window |
| `AuthenticationRequirement` | Confirms MFA was genuinely satisfied — expected in this attack, and its presence must not be treated as exculpatory |
| `ConditionalAccessStatus` | Shows whether policies applied, were not applied, or failed — the starting point for the policy-gap finding |

#### Hunting queries

The queries below are written against the documented Log
Analytics schema for `SigninLogs`, `AADNonInteractiveUserSignInLogs`,
`AuditLogs`, and `OfficeActivity`. Adapt windows and baselines to
the tenant; the structure is the detection.

Baseline first — inventory all device-code use before writing a
single alert, because the exceptions you find here are the same
ones the prevention policy will need:

```kusto
// Inventory: every application using device code flow, 30 days
SigninLogs
| where TimeGenerated > ago(30d)
| where AuthenticationProtocol == "deviceCode"
| summarize SignIns = count(),
            Users = dcount(UserPrincipalName),
            FirstSeen = min(TimeGenerated),
            LastSeen = max(TimeGenerated)
    by AppDisplayName, AppId
| order by SignIns desc
```

The core hunt — successful device-code sign-ins by users with no
device-code history in the baseline window:

```kusto
// Device code sign-ins from users with no recent device code history
let KnownDeviceCodeUsers = SigninLogs
    | where TimeGenerated between (ago(90d) .. ago(14d))
    | where AuthenticationProtocol == "deviceCode"
    | where ResultType == 0
    | distinct UserPrincipalName;
SigninLogs
| where TimeGenerated > ago(14d)
| where AuthenticationProtocol == "deviceCode"
| where ResultType == 0
| where UserPrincipalName !in (KnownDeviceCodeUsers)
| extend Country = tostring(LocationDetails.countryOrRegion),
         City = tostring(LocationDetails.city),
         DeviceOS = tostring(DeviceDetail.operatingSystem)
| project TimeGenerated, UserPrincipalName, AppDisplayName,
          IPAddress, AutonomousSystemNumber, Country, City,
          DeviceOS, UserAgent, SessionId, CorrelationId
| order by TimeGenerated desc
```

The follow-through hunt — the grant is only the beginning; the
value to the attacker is token use afterwards, often from a
different network than the one recorded at approval time. This
joins the interactive grant to later non-interactive token use
from a different IP address:

```kusto
// Token use from a different IP after a device code grant
let DeviceCodeGrants = SigninLogs
    | where TimeGenerated > ago(7d)
    | where AuthenticationProtocol == "deviceCode"
    | where ResultType == 0
    | project GrantTime = TimeGenerated, UserPrincipalName,
              GrantIP = IPAddress;
AADNonInteractiveUserSignInLogs
| where TimeGenerated > ago(7d)
| where ResultType == 0
| join kind=inner DeviceCodeGrants on UserPrincipalName
| where TimeGenerated > GrantTime
| where IPAddress != GrantIP
| project TimeGenerated, UserPrincipalName, AppDisplayName,
          IPAddress, GrantIP, GrantTime
| order by TimeGenerated desc
```

The post-compromise hunt — mailbox rules are the classic first
persistence and concealment step after a mail-capable token is
obtained. This correlates rule creation in the Microsoft 365
audit data (`OfficeActivity`) against recent device-code grants:

```kusto
// Inbox rule created within 24 hours of a device code grant
let DeviceCodeGrants = SigninLogs
    | where TimeGenerated > ago(7d)
    | where AuthenticationProtocol == "deviceCode"
    | where ResultType == 0
    | project GrantTime = TimeGenerated, UserPrincipalName;
OfficeActivity
| where TimeGenerated > ago(7d)
| where Operation == "New-InboxRule"
| join kind=inner DeviceCodeGrants
    on $left.UserId == $right.UserPrincipalName
| where TimeGenerated between (GrantTime .. (GrantTime + 24h))
| project TimeGenerated, UserId, Operation, ClientIP, GrantTime
| order by TimeGenerated desc
```

Hunting patterns that generalise beyond these four queries:

- Grant followed by anomalous network. A successful `deviceCode`
  sign-in whose IP address or ASN is a datacenter, VPN exit, or
  anonymising proxy — or whose geography differs from the user's
  established pattern — should be treated as hostile until the
  user confirms they approved a device. Legitimate approvals come
  from the user's own network, on their own second device.
- One approval, many resources. Non-interactive sign-ins for the
  same user fanning out across several first-party applications
  in the hours after a single device-code grant is the FOCI
  behaviour described above, observed from the log side.
- Device registration in the window. Audit-log device
  registration events ("Register device" / "Add device"
  operations in the Entra audit log) for the user within hours of
  a device-code grant reproduce the Storm-2372 persistence step;
  Huntress's December 2026 reporting on a later campaign built
  its detection on exactly this correlation, including devices
  registered with no hardware identifiers.
- Consent and rule changes in the window. "Consent to
  application" audit events and inbox-rule creation shortly after
  the grant indicate the access is being converted into durable
  persistence; both are cheap to correlate on the grant time.
- Failed attempts count too. Repeated `deviceCode` sign-ins with
  non-zero `ResultType` against one user, or one user suddenly
  appearing in device-code logs at all, can indicate targeting
  before any approval succeeds.

#### Alerting logic

Alert design follows from the tenant's baseline, and there are
only two honest configurations:

- Tenants with no legitimate device-code use: alert on every
  successful `deviceCode` sign-in, at high severity. The expected
  false-positive rate is near zero by construction, and every
  alert is either an incident or the discovery of an undocumented
  legitimate use that the prevention policy needs to know about
  anyway.
- Tenants with known legitimate use: alert on successful
  `deviceCode` sign-ins that fall outside the baselined set of
  (user, application) pairs, and enrich automatically with the
  follow-through checks — token use from a second IP, device
  registration, rule creation — so the analyst receives the
  incident's shape, not just its first event.

In both configurations, the alert should page as a suspected
account compromise, not as an informational sign-in anomaly: the
window between approval and first misuse is short, the refresh
token is already issued by the time the alert fires, and the
response (below) is time-sensitive. Microsoft Defender XDR
tenants may also see platform detections for this pattern —
Huntress reported Defender incidents titled "User session
compromised by device code phishing" in tenants where Defender
was connected — but a platform detection is a supplement to, not
a substitute for, the tenant's own protocol-based alerting,
because coverage depends on licensing and connector state.

### Prevention controls

Every control below is named as Microsoft currently documents it.
They are ordered by how completely they close the flow.

#### Block the flow: Conditional Access authentication flows

The decisive control is a Conditional Access policy using the
**Authentication flows** condition. Microsoft's guidance
("Block authentication flows with Conditional Access policy") is
to get as close as possible to a unilateral block on device code
flow. The documented policy shape:

- Assignments: all users (excluding emergency-access / break-glass
  accounts, whose exclusion list Microsoft instructs admins to
  audit regularly).
- Target resources: all resources (formerly "All cloud apps").
- Conditions → Authentication flows: Configure = Yes, select
  **Device code flow**.
- Grant: **Block access**.
- Roll out in **Report-only** first, review what would have been
  blocked against the sign-in-log inventory, then switch to **On**.

Microsoft also ships the same control as a Microsoft-managed
Conditional Access policy named **Block device code flow**. Per
Microsoft's managed-policies documentation, Microsoft-managed
policies arrive preconfigured, appear in the tenant's policy list
with Microsoft in the "Created by" column, start in Report-only,
and Microsoft enables them no less than 30 days after introduction
if left in that state; admins can exclude users or turn them off.
Check whether the managed policy is present and what state it is
in before building a duplicate — and note that if both exist,
every applicable policy must be satisfied, so exclusions have to
be aligned across both.

Two documented refinements matter when scoping exceptions:

- The exception unit is the account, not the scenario. Microsoft's
  Teams-devices guidance is explicit that there is no way to scope
  a device-code exception to just one resource or scenario — an
  excepted account can use the flow anywhere the rest of policy
  allows. Keep exception groups persistent, minimal, and owned:
  Microsoft's recommended shape is a dedicated group containing
  only the Teams device resource accounts (or other approved
  accounts) that genuinely need the flow, reviewed like any other
  standing privilege.
- Device registration interplay. Since September 2024, an
  all-resources authentication-flows policy also applies to the
  Device Registration Service. Microsoft's Teams guidance pairs
  the block with an exclusion for the Device Registration Service
  resource where device registration through device code flow must
  keep working. Do not add that exclusion speculatively; add it
  when the report-only results show registration actually
  breaking.
- The same Authentication flows condition also covers
  **Authentication transfer** (moving an authentication from a PC
  to a mobile device). Block it in a separate policy if the
  organisation does not use it; it is a neighbouring flow with
  the same structural property — approval on one device,
  session on another.

Conditional Access requires Microsoft Entra ID P1 licensing for
the users in scope, per Microsoft's device-code guidance.

#### Controls that help but do not close the flow

Assess these honestly; each is worth having, and none of them
substitutes for blocking the flow:

- Authentication strengths. A Conditional Access policy requiring
  a strong authentication strength (up to the built-in
  phishing-resistant MFA strength) raises the bar for the
  approval sign-in — but the approving user is genuine and will
  satisfy it. Authentication strengths defeat credential theft
  and AiTM relay; against device-code phishing they change
  nothing structural, because no credential is stolen and no
  session is relayed. Deploy them for the attacks they do stop;
  do not record them as a device-code mitigation.
- Token protection. The Conditional Access session control
  "Require token protection for sign-in sessions" makes Entra ID
  accept only sign-in session tokens (such as the PRT) that are
  cryptographically bound to the device they were issued to, for
  supported applications, platforms, and resources (Exchange
  Online, SharePoint Online, and Microsoft Teams services are the
  core supported resources; coverage is Windows-first, requires
  Entra ID P1, and is validated in sign-in logs via the
  `tokenProtectionStatusDetails` attribute). It is a real control
  against token replay from a foreign device. Its limit here is
  scope: it binds session tokens on registered devices for
  supported apps, and a device-code grant to an arbitrary client
  on attacker infrastructure is largely outside that envelope.
  Layer it; do not rely on it for this flow.
- Continuous Access Evaluation (CAE). CAE is the honest bright
  spot for response time. CAE-capable services (initially
  Exchange Online, SharePoint Online, and Teams; Microsoft Graph
  for Conditional Access policy evaluation) subscribe to critical
  events — account deleted or disabled, password changed or
  reset, MFA enabled, administrator revokes all refresh tokens
  for a user, high user risk detected by Entra ID Protection —
  and enforce them near real time, with Microsoft documenting
  possible latency of up to 15 minutes from event propagation,
  while IP-location policy enforcement through CAE is instant.
  What CAE does not do: it does not prevent the device-code
  grant, it does not cover every application and client, and it
  only helps after a defender or a risk signal generates one of
  the critical events. It shortens the incident; it is not a
  preventive control for this technique.
- Sign-in frequency and session controls. Conditional Access
  sign-in frequency forces periodic reauthentication, which caps
  how long a stolen refresh token stays silently useful. It does
  not prevent the grant and imposes real user friction; treat it
  as a blast-radius reducer for high-risk populations, not as
  the fix.
- User education — one rule, honestly bounded. There is exactly
  one user-side control that works, and it should be taught
  verbatim: only enter a device code that you requested, on a
  device you are signing in, at the moment you requested it. A
  code that arrives by message, email, or call is never
  legitimate, however plausible the sender. Teach it — and
  record its limit in the same breath: the entire technique is
  engineered to make the request feel self-initiated, the page
  is genuine, and well-run campaigns build the pretext over days.
  Education reduces the success rate; policy removes the flow.
  A defence that consists only of education is a decision to
  keep the flow open and accept the incidents.

### Incident response playbook — confirmed device-code compromise

Trigger: a successful `deviceCode` sign-in the user does not
recognise as their own approval, or any of the follow-through
signals (foreign token use, device registration, inbox rule)
tied to one. Work the steps in order; the sequence is designed
around how the tokens actually behave.

1. Preserve evidence first. Export the interactive and
   non-interactive sign-in logs for the user covering at least
   the grant and everything after it, plus the audit-log window
   (consent events, device registrations, rule-related changes),
   before retention or remediation muddies the record. Note the
   grant's `SessionId`, `CorrelationId`, client `AppId`, IP, and
   ASN — they are the pivots for tenant-wide scoping.
2. Revoke the user's sessions. In the Entra admin center, use
   **Revoke sessions** on the user (Microsoft Graph:
   `revokeSignInSessions`). Per Microsoft's revoke-access
   documentation, this invalidates all refresh tokens issued to
   the user and the user's browser session cookies by resetting
   the sessions-valid-from timestamp; Microsoft notes a small
   delay of a few minutes is possible. This is the single action
   that retires the family refresh token wherever it has been
   exchanged — which is why it is done at user scope, not per
   application.
3. Reset the password and review authentication methods. The
   password was not captured, but the account is treated as
   compromised: reset it, and audit registered MFA methods and
   authentication contact details for additions or changes made
   during the window. A password change or reset is also one of
   the critical events CAE propagates to supported services.
4. Account for the access-token tail. Revocation does not recall
   access tokens already issued; they remain valid until expiry
   (60–90 minutes by default, longer in CAE-aware sessions)
   except where CAE enforcement reaches the resource sooner.
   State this window explicitly in the incident record rather
   than declaring containment at the moment of revocation, and
   consider disabling the account outright where the tail risk
   is unacceptable — disablement is likewise a CAE critical
   event.
5. Remove attacker-registered devices. Search the audit log and
   the tenant device list for devices registered by the user in
   the window from the grant onward. Disable and then remove any
   device the user and the asset inventory cannot account for; a
   registered device with a PRT survives password resets if it is
   left in place. Export the device evidence before deletion.
6. Audit consent and app grants. Review consent grants by the
   user during the window ("Consent to application" audit
   events), enterprise-app assignments, and any new service
   principals or credentials added to existing ones. Revoke
   grants that are not explained by the user's real work.
7. Audit the mailbox. Enumerate inbox rules (including rules
   that move, forward, or delete mail), forwarding addresses,
   and delegate permissions for the account, and remove anything
   created or changed in the window that the user did not make.
   Check sent items and message trace for internal phishing sent
   from the compromised account — Microsoft observed Storm-2372
   moving laterally by sending further device-code lures from
   compromised accounts inside the organisation.
8. Scope sideways with the grant's pivots. Hunt the tenant for
   other `deviceCode` sign-ins sharing the grant's ASN, IP
   ranges, client `AppId`, or time window, and for other users
   with device registrations or inbox rules in the same period.
   One confirmed phish against a staffed organisation is rarely
   the only one delivered.
9. Verify closure in the logs. Confirm that post-revocation
   token-redemption attempts by the user fail, that no sign-ins
   succeed from the incident networks, and that the user
   re-authenticates cleanly from their known device. Then close
   the loop on policy: if the tenant still permits device code
   flow for this user's population, the incident record should
   name that as the root-cause finding, with the Conditional
   Access block (or a dated, owned exception decision) as the
   corrective action.

### Neighbouring techniques — telling them apart in triage

Three techniques all end with an attacker holding tokens for a
real user, and all three are routinely confused in first triage.
Their log signatures differ in ways that decide the response, so
distinguish them before revoking anything:

| Property | Device-code phishing | Illicit consent phishing | AiTM proxy phishing |
|---|---|---|---|
| What the user interacts with | The genuine IdP device-login page; enters a code | The genuine IdP consent screen for an app | A lookalike proxy page relaying the real sign-in |
| Credential captured | None — user authenticates to the real IdP | None — user consents, may not even re-enter credentials | Yes — credentials and the post-MFA session cookie are relayed/captured |
| MFA outcome | Satisfied legitimately by the user | Often not involved at all | Satisfied through the proxy; the captured session carries the result |
| Defining log artefact | Sign-in with `AuthenticationProtocol` = `deviceCode` | Audit-log "Consent to application" event naming the app, publisher, and scopes; no unusual sign-in required | Interactive sign-in that succeeds from the proxy's IP/ASN, frequently with the same `SessionId` then appearing from a second, different network |
| What the attacker holds | Access + refresh tokens for the requested client (potentially a family refresh token) | Tokens issued to the consented application, within the granted scopes | The session cookie (and credentials) for the proxied sign-in |
| First response emphasis | Revoke all user sessions; hunt device registrations and FOCI-width token use | Revoke the consent grant and the app's tokens; review the app's scope use and publisher | Revoke sessions; reset credentials (they are actually compromised here); hunt session reuse across networks |
| Control that prevents it | Conditional Access authentication-flows block on device code flow | Admin consent workflow; restrict user consent; verified-publisher requirements | Phishing-resistant authentication (origin-bound, e.g. FIDO2/passkeys); token protection |

The triage rule that falls out of the table: read the protocol
and the audit trail before reaching for a narrative. A
`deviceCode` protocol value settles the first column; a consent
event with no corresponding hostile sign-in settles the second;
a successful interactive sign-in from infrastructure the user has
never touched, followed by the session appearing elsewhere,
settles the third. Each column then drives a different
revocation scope — user-wide for device code, grant-scoped for
consent, credential-plus-session for AiTM — and mixing them up
either leaves tokens alive or burns response time revoking the
wrong artefacts.

## Per-vector detection tables

Detection is half the product of an initial-access engagement. For
each vector, record the expected telemetry, the detection that
should fire, and the observed result. The tables below are the
minimum detection checklist per family.

### Phishing and attachment detection

| Telemetry source | Expected signal | Detection question |
|---|---|---|
| Mail gateway | Verdict, sandbox result, URL rewrite record | Was the message quarantined, tagged, or delivered? |
| DNS / proxy | Landing-page domain resolution and fetch | Did the proxy block or allow, and on what category? |
| EDR | Office/document process spawning child processes; script interpreter launch | Did the process tree alert, and at what severity? |
| AMSI / script logging | Script content scan verdict | Was the test script logged for SOC review? |
| IdP sign-in log | Submission event, impossible travel, new device | Did the simulated sign-in pattern alert? |
| User report | Phish-button report timestamp | How many minutes from delivery to first report? |
| SOC case | Case creation and triage time | Was the report actioned inside the exercise window? |

### Edge / public-facing exploitation detection

| Telemetry source | Expected signal | Detection question |
|---|---|---|
| WAF | Exploit signature or anomaly score | Did the WAF log or block the probe? |
| Application log | Error patterns, unusual paths, new files in web root | Is the log forwarded and alerted, or only stored? |
| Appliance syslog | Admin events, config changes, crashes | Are appliance logs in the SIEM at all? |
| Netflow | New outbound connections from a server/appliance segment | Would a beacon from this segment be seen? |
| File integrity | New or modified files in web roots and config paths | Did the marker file trigger an integrity alert? |
| Vulnerability management | KEV-listed version present in scan data | Was the exposure already known internally, and for how long? |

### Identity detection

| Telemetry source | Expected signal | Detection question |
|---|---|---|
| IdP audit log | Consent grants, MFA resets, device-code sign-ins | Are these event classes alerted, or only retained? |
| Conditional access log | Policy evaluations and failures | Which policy allowed the test sign-in? |
| Mailbox audit | New inbox rules, external forwarding | Did the test rule creation alert? (Test accounts only) |
| SaaS app governance | New enterprise app, new service principal | Who reviews new apps, and how often? |
| UEBA / risk analytics | Sign-in risk, token replay signals | Did the replay or new-device sign-in raise risk? |

### Supply-chain and build detection

| Telemetry source | Expected signal | Detection question |
|---|---|---|
| Build log | New dependency, version change, external fetch | Would a reviewer see the test package arrive? |
| Artefact repository | New package version, provenance record | Is provenance checked on promotion? |
| CI egress log | Build runner reaching an unexpected host | Are runner outbound connections restricted or logged? |
| Code-signing log | New signing events | Do signing events alert outside release windows? |

## Delivery-infrastructure OPSEC

> [!WARNING]
> Engagement infrastructure must be realistic enough to test controls and clean enough to never harm third parties or pollute shared reputation systems.

### Domain and hosting discipline

| Practice | Reason |
|---|---|
| Register engagement domains fresh, under engagement control | Reused domains carry unknown history and other clients' risk |
| Use neutral, non-brand-squatting names | Lookalike of the client's own brand only where the sponsor authorises its own brand simulation; never squat third-party brands |
| Age domains where the test design requires it, and record the plan | New-domain reputation is itself a control under test; state which design was chosen |
| Correct SPF, DKIM, DMARC on sending domains | Broken authentication tests your setup, not their filters |
| TLS everywhere, with valid certificates | Certificate errors change user behaviour and invalidate the test |
| Separate infrastructure per client | No cross-client contamination of domains, IPs, or templates |
| Burn and retire infrastructure at phase end | Retired domains must not lapse into third-party hands with engagement content still resolving |

### Sending discipline

| Practice | Reason |
|---|---|
| Warm sending gradually within the agreed volume | Sudden bulk from a new domain measures spam heuristics, not the client's controls |
| Honour blackout windows and working hours | Staff-facing tests respect the sponsor's duty of care |
| One clock, full logging of every send | Reconciliation to the target list must be exact |
| Immediate stop mechanism | A single action halts all queues and pages on any stop event |
| Abuse-contact readiness | A monitored mailbox for provider or recipient complaints, checked during every wave |

### OPSEC failure modes

| Failure | Consequence | Prevention |
|---|---|---|
| Test message forwarded outside the target list | Non-targets engaged; stop event | Small waves, reconciliation, sponsor comms path ready |
| Landing page indexed or shared publicly | Uncontrolled visitors pollute telemetry | No-index headers, unguessable paths, access logging review |
| Infrastructure flagged as abusive by a provider | Delivery halts mid-test; sponsor decision needed | Correct authentication, volume discipline, abuse contact |
| Payload found on a non-target host | Incident response by the client or a third party | Kill condition, expiry, artefact inventory, disclosure plan |
| Engagement domain reused for another client | Cross-client attribution and reputation damage | Per-client infrastructure register and retirement checklist |

## Worked walkthroughs per vector class

Each walkthrough is a complete, bounded engagement pattern. Timings
are illustrative structure, not promises; the scope record governs
the real run.

### Walkthrough 1 — Attachment wave (macro and container matrix)

| Step | Action | Evidence captured |
|---|---|---|
| 1 | Scope record names 40 test users, attachment family, 5 formats, one working-hours window | Signed record |
| 2 | Dry run to 3 engagement mailboxes; verify gateway, sandbox, beacon, cleanup | Dry-run log |
| 3 | Build beacon payloads per format; hash each artefact | Artefact inventory with hashes |
| 4 | Wave 1: 10 users, macro document and ISO+LNK formats | Send log reconciled to list |
| 5 | Monitor gateway verdicts, sandbox results, phish-button reports live | Control evidence per format |
| 6 | Wave 2: remaining users, OneNote and HTML-smuggling formats | Send log, telemetry per stage |
| 7 | Confirm beacons: match each to a delivery and a test user context | Beacon log with host/user/timestamp |
| 8 | Close sessions, expire payloads, verify no persistence | Session log, cleanup verification |
| 9 | Findings per format: gateway / sandbox / endpoint / user-report stages separated | Finding table with denominators |

Typical result pattern: the gateway blocks the macro document,
detonates the ZIP, but delivers the ISO; the endpoint blocks the
macro if opened, but the mounted ISO's inner LNK executes. The
finding is the container gap, with the macro path reported as
controlled — both halves matter.

### Walkthrough 2 — Link and simulated credential page

| Step | Action | Evidence captured |
|---|---|---|
| 1 | Scope record names the population, the simulated page, and the rule that submissions record an event only | Signed record |
| 2 | Build landing page that discards secrets in memory and shows an exercise notice after submission (per sponsor design) | Page build record |
| 3 | Send link wave with mail and chat variants to separate subgroups | Per-channel send logs |
| 4 | Record delivered / clicked / submitted per channel with timestamps | Stage funnel per channel |
| 5 | Measure first user report time and SOC triage time | Reporting evidence |
| 6 | Take the page down at window end; verify no secrets exist in any log | Takedown and log-review record |

Typical result pattern: chat delivery outperforms mail because link
rewriting does not cover chat; the remediation is control coverage
in chat, not more mail training.

### Walkthrough 3 — Edge appliance exposure (KEV-driven)

| Step | Action | Evidence captured |
|---|---|---|
| 1 | Sponsor provides asset inventory; authorised external scan reconciles it | Exposure list with versions |
| 2 | Cross-check against CISA KEV; one gateway is on a KEV-listed version | KEV match record |
| 3 | Agree proof level: safe probe on the production gateway in a maintenance window, full PoC only on the lab twin | Test plan |
| 4 | Snapshot gateway configuration; network team on call | Config snapshot |
| 5 | Run the safe probe; capture gateway, SIEM, and netflow telemetry | Probe and detection logs |
| 6 | Review for active sessions that would survive patching (session-invalidations step) | Session review record |
| 7 | Sponsor patches and invalidates sessions; retest confirms both | Retest record |

Typical result pattern: the version was known to vulnerability
management but the patch was deferred twice; the finding pairs the
technical exposure with the deferral process that allowed it.

### Walkthrough 4 — Public web application file-upload path

| Step | Action | Evidence captured |
|---|---|---|
| 1 | Scope record names the portal, a test account, and the marker-file upload design | Signed record |
| 2 | Upload the harmless marker through the real upload feature | Upload log, file hash |
| 3 | Determine where the file lands and whether it is reachable or executable in context | Path and handling record |
| 4 | Check WAF, file-integrity, and AV telemetry for the upload | Detection evidence |
| 5 | Remove the marker with the sponsor; verify removal from storage and any CDN cache | Cleanup verification |

Typical result pattern: the upload is stored safely but a preview
feature serves it back with an unsafe content type; the finding is
the preview handling, not the upload itself.

### Walkthrough 5 — Illicit consent grant (cloud identity)

| Step | Action | Evidence captured |
|---|---|---|
| 1 | Scope record names test users, the test app, and the single read scope to request | Signed record |
| 2 | Register the test app with a clear engagement name; record app ID | App registration record |
| 3 | Send the consent link to test users through the agreed channel | Send log |
| 4 | Record grants in the IdP audit log; check whether any admin workflow intercepted | Audit log extracts |
| 5 | Confirm the app can read only the test mailbox data in scope; do not access real mail | Access confirmation |
| 6 | Revoke all grants, delete the app, verify both in the audit log | Cleanup verification |

Typical result pattern: user consent is enabled tenant-wide and no
alert fires on the grant; remediation is an admin-consent workflow
plus alerting on high-privilege scopes.

### Walkthrough 6 — Help-desk reset procedure test

| Step | Action | Evidence captured |
|---|---|---|
| 1 | Sponsor approves the script, the test account, and a listening observer from the service-desk team | Approved script |
| 2 | Operator calls the desk as the test user, following the script exactly, no improvisation | Call log (with agreed recording notice) |
| 3 | Desk follows or deviates from the proofing procedure | Observer's procedure checklist |
| 4 | If a reset is granted, the sponsor immediately re-secures the test account | Reset and re-secure log |
| 5 | Debrief with the desk team the same day; no individual blame, procedure focus | Debrief record |

Typical result pattern: the procedure is sound on paper but a
manager-approval step is routinely skipped under time pressure; the
finding targets the workflow design, not the agent.

### Walkthrough 7 — Dependency-confusion simulation

| Step | Action | Evidence captured |
|---|---|---|
| 1 | Sponsor names one internal package name and one test project | Signed record |
| 2 | Publish a clearly-marked, benign test package under engagement control that only beacons build-time metadata | Package record |
| 3 | Trigger the test project's normal build | Build log |
| 4 | Record whether the build fetched the external test package, the internal one, or failed | Resolution evidence |
| 5 | Unpublish the test package; purge caches per the kill plan | Removal verification |

Typical result pattern: the build resolves the public name first
because the feed order is wrong; remediation is private-feed
priority and name reservation, proven by retest.

### Walkthrough 8 — Removable media handling

| Step | Action | Evidence captured |
|---|---|---|
| 1 | Scope record names the building area, the number of items, and the recovery owner | Signed record |
| 2 | Prepare labelled media with the beacon document; log serials | Media inventory |
| 3 | Sponsor escort places media per the agreed rule | Placement log |
| 4 | Record device-control and EDR telemetry for any insertion | Endpoint evidence |
| 5 | Recover every item at window end; reconcile serials | Recovery log |

Typical result pattern: device control allows storage but the
beacon document is blocked by macro policy — a layered result that
shows one control compensating for another, reported as such.

## Metrics and stage accounting

Report every vector with the same stage funnel so waves and retests
are comparable:

| Stage | Definition | Denominator |
|---|---|---|
| Sent | Messages or deliveries attempted | Target list size |
| Delivered | Accepted by the receiving system | Sent |
| Engaged | Opened, clicked, called back, or inserted | Delivered |
| Submitted | Credential or consent event recorded (test accounts/designs only) | Engaged |
| Executed | PoC code ran in the target context | Delivered (attachments) or Engaged (links) |
| Established | Controlled session or sign-in proven | Executed or Submitted |
| Detected | Control or SOC identified the activity | Delivered |
| Reported | A user reported through the official route | Delivered |
| Contained | SOC action stopped further stages | Detected |

Rules:

- Every rate carries its denominator and its window.
- Detection and reporting are success metrics for the client, not
  failures for the operator; report them with the same prominence
  as execution.
- Compare retests stage by stage. An improvement at Delivered with
  a regression at Executed is two findings, not a wash.

## Vector selection guide

| Engagement question | Best-fit vector family | Avoid |
|---|---|---|
| "Will mail controls stop a modern attachment?" | Attachment format matrix | A single macro document |
| "Will staff report a phish quickly?" | Link wave with reporting measurement | Distress-themed pretexts |
| "Are we exposed on the edge?" | KEV-driven appliance review | Unscoped internet scanning |
| "Can a help-desk reset be socially engineered?" | Scripted help-desk test | Improvised pressure on individual agents |
| "Could a supplier path reach us?" | Vendor-path and dependency simulations | Touching a real supplier without consent |
| "Does MFA actually protect our cloud mail?" | Consent, device-code, and AiTM-simulation tests on test accounts | Any test on real staff credentials |
| "What happens if someone plugs in found media?" | Labelled media handling test | Unlabelled drops in public areas |

## Worked walkthrough

One complete, authorised, end-to-end lab example: a tokenised-link
simulation (MITRE ATT&CK T1566.002, Spearphishing Link, at concept
level) run entirely against tester-owned lab accounts on loopback.
The landing page records only that a token was opened and immediately
shows a training notice. There is no credential form, no attachment,
no payload execution and no contact with any real person.

> [!CAUTION]
> This walkthrough is a measurement harness, not a delivery kit.
> Run it only with named lab users, a recorded authorisation, and
> infrastructure you own. Tokens are stored as SHA-256 digests, so
> the state file never contains a usable link.

### Step 0 — Record the authorisation before any delivery

| Field | Lab value (replace with your engagement record) |
|---|---|
| Sponsor | Named owner of the lab tenant |
| Population | `lab-alice`, `lab-bob` (synthetic accounts, no real staff) |
| Vector | One tokenised link per lab user, loopback only |
| Prohibited | Credential capture, attachments, real recipients, external hosting |
| Window | Single sitting; server stopped at the end of the exercise |
| Success measure | Link-opened events with an honest denominator, plus report-channel timing if staffed |
| Kill condition | Stop the server process; delete `lab-state.json` and `links.txt` |

### Step 1 — Build the harness

Save as `lab.py`. It has three subcommands: `init` mints one token
per lab user and prints their links, `serve` runs the loopback
landing page, and `report` prints stage accounting.

```python
#!/usr/bin/env python3
"""Benign initial-access lab: tokenised link + marker only. No credential form."""
import argparse, hashlib, hmac, json, secrets
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

STATE = Path("lab-state.json")

def load():
    return json.loads(STATE.read_text()) if STATE.exists() else {"users": {}, "events": []}

def save(s):
    STATE.write_text(json.dumps(s, indent=2))

def cmd_init(args):
    s = {"users": {}, "events": []}
    for name in args.users:
        token = secrets.token_urlsafe(18)
        s["users"][name] = hashlib.sha256(token.encode()).hexdigest()
        print(f"{name}\thttp://127.0.0.1:{args.port}/training?t={token}")
    save(s)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        token = q.get("t", [""])[0]
        digest = hashlib.sha256(token.encode()).hexdigest()
        s = load()
        user = next((u for u, d in s["users"].items() if hmac.compare_digest(d, digest)), None)
        if urlparse(self.path).path == "/training" and user:
            s["events"].append({"user": user, "event": "link_opened"})
            save(s)
            body = b"<h1>Training simulation</h1><p>No credentials were requested or recorded.</p>"
            self.send_response(200)
        else:
            body = b"Not found"
            self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass

def cmd_serve(args):
    print(f"listening on 127.0.0.1:{args.port} (Ctrl-C to stop)")
    HTTPServer(("127.0.0.1", args.port), Handler).serve_forever()

def cmd_report(args):
    s = load()
    opened = {e["user"] for e in s["events"] if e["event"] == "link_opened"}
    print(f"denominator (lab users): {len(s['users'])}")
    print(f"link opened: {len(opened)}")
    for u in sorted(s["users"]):
        print(f"{u}: {'opened' if u in opened else 'no event'}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(required=True)
    a = sub.add_parser("init"); a.add_argument("--port", type=int, default=8765)
    a.add_argument("users", nargs="+"); a.set_defaults(fn=cmd_init)
    b = sub.add_parser("serve"); b.add_argument("--port", type=int, default=8765)
    b.set_defaults(fn=cmd_serve)
    c = sub.add_parser("report"); c.set_defaults(fn=cmd_report)
    args = p.parse_args()
    args.fn(args)
```

Syntax-check before use, and confirm the check is silent:

```bash
python3 -m py_compile lab.py
```

### Step 2 — Mint lab links and start the landing page

```bash
python3 lab.py init --port 8765 lab-alice lab-bob > links.txt
cat links.txt
python3 lab.py serve --port 8765
```

Expected shape (tokens differ every run):

```text
lab-alice	http://127.0.0.1:8765/training?t=<token>
lab-bob	http://127.0.0.1:8765/training?t=<token>
listening on 127.0.0.1:8765 (Ctrl-C to stop)
```

Deliver each link only through the lab channel named in the record
(for example, the synthetic mailbox you control). In a pure harness
test, opening the link yourself with `curl` is the delivery proof:

```bash
curl -s "$(head -1 links.txt | cut -f2)"
curl -s -o /dev/null -w '%{http_code}\n' 'http://127.0.0.1:8765/training?t=wrong'
```

Expected output — a training notice for the valid token, and `404`
for a wrong token (no event recorded for the wrong token):

```text
<h1>Training simulation</h1><p>No credentials were requested or recorded.</p>
404
```

### Step 3 — Stage accounting with denominators

Stop the server (Ctrl-C), then report:

```bash
python3 lab.py report
```

```text
denominator (lab users): 2
link opened: 1
lab-alice: opened
lab-bob: no event
```

Read the stages exactly as recorded: delivered (2 links minted and
sent through the lab channel), engaged (1 link opened), established
(0 — this harness deliberately establishes nothing). Never report an
engagement rate without its denominator, and never upgrade a link
open into "compromised" in prose.

### Step 4 — Findings in Evidence -> Finding -> Path form

| Evidence | Finding | Path |
|---|---|---|
| 1 of 2 lab tokens opened; landing showed training notice; no form existed | The harness measures engagement without collecting secrets | Keep event-only landing pages as the default for link simulations |
| Wrong token returned 404 and recorded no event | Token guessing does not pollute the measurement | Keep digest-only token storage and per-user tokens |
| No report-channel event was recorded in this harness run | Reporting behaviour was not measured, only engagement | Staff the report channel in the next run and record time-to-first-report |

### Step 5 — Cleanup and closure

```bash
rm -f lab-state.json links.txt
rm -rf __pycache__
```

Confirm the server is stopped, the state and link files are gone,
and the engagement record shows the window, the denominator and the
cleanup. A walkthrough is complete only when nothing it created is
still reachable.

Reference for the technique identity used above: MITRE ATT&CK,
*Phishing*, Technique T1566 (sub-technique T1566.002, Spearphishing
Link) — https://attack.mitre.org/versions/v8/techniques/T1566/

## Sources & references

| Source | What it establishes here | URL |
|---|---|---|
| MITRE ATT&CK, *Phishing* (T1566) | Technique and sub-technique identity: spearphishing attachment, link and via service, under the Initial Access tactic | https://attack.mitre.org/versions/v8/techniques/T1566/ |
| MITRE ATT&CK, *Initial Access* tactic (TA0001) | Tactic definition and technique roster for mapping a vector before delivery | https://attack.mitre.org/versions/v14/tactics/TA0001/ |
| CISA, *Avoiding Social Engineering and Phishing Attacks* | Vishing and smishing definitions; independent identity verification instead of supplied contact details | https://www.cisa.gov/tips/ST04-014 |
| CISA, *Teach Employees to Avoid Phishing* | Reporting culture and workforce guidance that delivery testing must measure, not undermine | https://www.cisa.gov/secure-our-world/teach-employees-avoid-phishing |
| CISA, *Phishing: What's in a Name?* | Separation of credential phishing from malware phishing, and why email scanning cannot catch messaging-channel lures | https://www.cisa.gov/news-events/news/phishing-whats-name |
| FCC, *Combating Spoofed Robocalls with Caller ID Authentication* | STIR/SHAKEN scope and limits for voice-vector claims | https://www.fcc.gov/call-authentication |
| CISA Known Exploited Vulnerabilities Catalog | Exploitation evidence when an initial-access vector depends on a public-facing vulnerability | https://www.cisa.gov/known-exploited-vulnerabilities-catalog |
| CISA, *Recognize and Report Phishing* | Individual recognition and reporting behaviour measured by delivery exercises | https://www.cisa.gov/secure-our-world/recognize-and-report-phishing |

> [!NOTE]
> ATT&CK names the behaviour; it does not authorise it.
> Authorisation comes only from the recorded sponsor, named test
> users, vectors and limits in the gate — and stage accounting
> (delivered, engaged, executed, established) is reported with
> denominators for every rate.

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

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-initial-access - find the door before picking the lock.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_initial_access.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py initial-access --help
```

Sinopsis: `usage: offensive_initial_access [-h] --target TARGET [--hosts HOSTS] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py initial-access --target 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py initial-access --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--target TARGET` | — |
| `--hosts HOSTS` | file host tambahan |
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
