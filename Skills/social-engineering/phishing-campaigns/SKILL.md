---
name: phishing-campaigns
description: Design, run, and measure authorized phishing simulation campaigns against a named in-scope test population, with discard-only credential pages and no-blame aggregate reporting.
---

# Phishing Campaigns

Authorized phishing simulation only: design, infrastructure, and measurement for a named test population, with simulated pages that discard secrets and results reported in aggregate without blame.

## Overview
Level: Operator

A phishing simulation is a measurement exercise, not a trap. Its
purpose is to answer specific, pre-agreed questions about how an
organization detects, reports, and responds to deceptive mail, and
how its technical controls perform against realistic lures. It is
not a test of individual worth, and it must never be run as one.

This skill covers the full life cycle of a simulation campaign:

- Campaign design: objectives, hypotheses, population, and timing.
- Pretext design within strict ethical boundaries.
- Infrastructure: sending domains, landing pages, and telemetry.
- Delivery, monitoring, and safe early termination.
- Measurement: rates, comparisons, and statistical honesty.
- Reporting: aggregate, no-blame, and control-focused.
- Follow-up: training, control tuning, and re-test planning.

The defining safety properties of every campaign in this skill:

- Named population only. Every recipient is listed or described
  precisely in the scope record before the first message is sent.
  No address discovered mid-campaign is added without a written
  scope amendment.
- Simulated credential pages discard secrets. A landing page may
  record that a submission event occurred, and which campaign and
  template it belonged to. It must not store, log, transmit, or
  display the password or other secret a person typed. The form
  fields are emptied in memory and the value is dropped before any
  storage or network call that persists data.
- No real account is ever touched. A submission never attempts a
  sign-in against a real identity provider, never validates the
  typed value, and never replays it anywhere.
- No-blame reporting. Results are reported by group, department,
  template, and control outcome. Individual names appear only in a
  restricted handling list used to offer support and training, and
  only where the sponsor's policy, agreed in advance, allows it.
  Names never appear in the headline report, the slide deck, or any
  disciplinary process fed by this exercise.
- Banned pretext themes are absolute. No health, family, or
  payroll-emergency lures, ever, regardless of expected realism
  or click rate. The full banned list is in the Techniques and
  Authorization sections and is not negotiable per campaign.

What a campaign may legitimately measure:

- Delivery rate: how much test mail passed gateway controls.
- Open and click behaviour at aggregate level, with the known
  limits of open tracking stated plainly.
- Report rate: how many recipients used the report button or the
  agreed reporting channel, and how fast.
- Time to first report, and time to defensive action after it.
- Submission events on a simulated page, as an event count only.
- Repeat behaviour across campaigns, reported as group trends.
- Control gaps: authentication failures, missing banners, broken
  reporting paths, or allow-list mistakes the campaign exposed.

What a campaign may not be used for: ranking or disciplining
individuals, harvesting usable credentials or tokens, testing
personal mailboxes or devices, measuring anyone outside the named
population, or justifying a purchase with unsupported numbers.

Core principles:

1. The sponsor authorizes, the population list bounds, and the
   banned-theme list constrains every creative decision.
2. Measure the system first: controls, reporting paths, and
   response times matter more than any single click.
3. The safest page is the one that cannot keep a secret even if
   its code is later misconfigured; discard by design, not policy.
4. A click is data about a moment, not a verdict on a person.
5. If the campaign harms trust, it has failed even if every
   metric looks impressive.

## When to use

Use this skill when:

- A sponsor has commissioned a phishing simulation in writing and
  wants campaign design, delivery, and measurement done properly.
- A security team wants to validate mail gateway controls, external
  sender banners, link rewriting, and the user reporting path with
  realistic but bounded test mail.
- An organization needs a baseline before training, and a repeat
  measurement after it, using comparable templates and populations.
- A red team engagement includes a social engineering phase that
  is limited to simulation, with no real credential capture.
- A defender wants to test incident response: how fast a reported
  simulated phish is triaged, scoped, and closed.

Do not use this skill when:

- There is no written authorization naming the population, the
  sending window, and the sponsor who can stop the campaign.
- The request is to phish real victims, customers, or a competitor.
- The request requires capturing, storing, or reusing real
  passwords, one-time codes, or session tokens.
- The proposed lure depends on a banned theme: health scares,
  family emergencies, payroll or benefits emergencies, bereavement,
  disciplinary threats, or similar distress-based pressure.
- The population includes people in a known vulnerable moment and
  the sponsor will not exclude them.
- The results are intended for individual discipline or ranking.
- Required legal, works-council, union, or privacy review has not
  been completed.

If any "do not use" condition appears mid-campaign, pause delivery,
preserve evidence of what was sent, and escalate to the sponsor.

## Authorization & scope

Record target, scope, and permission BEFORE any active step. No
domain is registered, no template is built for sending, and no test
message is sent until the scope record below is complete and signed
off by the sponsor named in it.

The scope record must contain:

| Field | Required content |
|---|---|
| Sponsor | Named person with authority to start, pause, and stop |
| Requesting team | Team commissioning the work and its contact route |
| Purpose | The questions the campaign must answer, stated plainly |
| Population | Named list or precise rule defining every recipient |
| Population size | Count, and how the count was derived |
| Exclusions | Groups and individuals who must never receive test mail |
| Channels | Mail only, or also message or voice if separately agreed |
| Sending window | Dates, times, time zone, and blackout periods |
| Volume limits | Maximum messages per hour, per day, and in total |
| Pretext themes | Approved theme list, checked against the banned list |
| Landing behaviour | Event-only recording, secret discard confirmed |
| Data handling | What is stored, where, for how long, and who can see it |
| Reporting model | Aggregate reporting confirmed, name handling defined |
| Stop authority | Who can halt the campaign and by what signal |
| Support route | Where a distressed or confused recipient can get help |
| Approvals | Privacy, legal, HR, or worker-representative sign-off |
| Retention | When raw logs are deleted and what summary is kept |

Authorization rules:

- Verbal approval is not authorization. Keep the signed or
  ticket-approved record with the campaign evidence.
- The population rule must be testable: an auditor should be able
  to take the rule and reproduce exactly the recipient list.
- Contractors, interns, executives, and new joiners are in scope
  only if the record names their group explicitly.
- Personal addresses are out of scope by default. A work address
  forwarded to a personal inbox is still one delivery, recorded as
  such; do not follow it further.
- Sending domains and landing domains must be owned or controlled
  by the engagement, registered for the purpose, and retired or
  repurposed only after the campaign closes.
- Lookalike domains that impersonate a real third-party brand for
  delivery to the public are out of scope. Internal simulation
  domains should be clearly owned by the programme and resolvable
  to programme infrastructure only.
- Any scope change after launch (more recipients, a new theme, a
  longer window) needs a written amendment approved before it is
  used, not a chat message after the fact.
- The stop signal must be rehearsed: the operator sending mail
  must know exactly which action halts delivery within minutes.

Pre-launch authorization checks:

- [ ] Scope record complete, approved, and stored with evidence.
- [ ] Recipient list generated from the recorded rule and counted.
- [ ] Exclusion list applied and spot-checked by a second person.
- [ ] Banned-theme review signed off for every template.
- [ ] Landing page discard behaviour tested and evidenced.
- [ ] Reporting path (button, mailbox, phone route) tested live.
- [ ] Support route staffed for the full sending window.
- [ ] Stop procedure rehearsed with the actual operator.
- [ ] Privacy and retention terms match the record.

## Workflow

Phase 1 - Define the questions

1. Write the two or three questions the campaign must answer, for
   example: "Do recipients report faster than last quarter?" or
   "Does the gateway rewrite and detonate simulated links?"
2. Turn each question into a measurable outcome and a threshold
   agreed with the sponsor before any template exists.
3. Decide what decision each outcome will drive: training, control
   tuning, reporting-path fixes, or no action. If no decision
   follows from a metric, drop the metric.
4. Record confounders in advance: holidays, real incidents, major
   announcements, and system migrations that could distort rates.

Phase 2 - Define and freeze the population

1. Generate the recipient list from the recorded population rule.
2. Apply exclusions, deduplicate addresses, and remove leavers,
   shared mailboxes, service accounts, and distribution lists that
   would expand delivery beyond named people.
3. Segment the population only into groups large enough that
   aggregate reporting cannot identify an individual. Small teams
   are merged into larger reporting groups.
4. Freeze the list, hash or version it, and store it as evidence.
   Any later change is a scope amendment.

Phase 3 - Design templates within the theme rules

1. Draft templates only from the approved theme list.
2. Match realism to the question: a control test may need only a
   plain, plausible message; a reporting test needs a message a
   careful person could reasonably flag.
3. Keep pressure low: no countdown threats, no punishment language,
   no fabricated authority over pay, benefits, health, or family.
4. Include no real branding assets beyond what the sponsor permits
   for internal simulation, and never impersonate an external
   authority such as a bank, tax office, or health provider.
5. Have every template reviewed by a second person against the
   banned-theme list and the tone rules, and record the review.

Phase 4 - Build infrastructure

1. Register or allocate sending and landing domains owned by the
   programme, with correct DNS authentication for the test setup
   the sponsor agreed (see Techniques for the deliberate choices).
2. Configure the sending platform with rate limits matching the
   scope record, plus a single-action halt.
3. Build landing pages that record events only, discard secrets by
   design, show an immediate, kind debrief message, and route the
   person to support and training resources.
4. Add campaign identifiers to links and messages so every event
   can be attributed to campaign, template, and segment without
   needing personal data in the link itself.
5. Test the full path with seed accounts inside the test team:
   delivery, rendering, click, landing, debrief, and reporting.

Phase 5 - Pilot

1. Send to a small pilot group drawn from the test team and any
   sponsor-nominated friendly recipients, never to the live
   population as a surprise pilot.
2. Verify telemetry: deliveries, bounces, clicks, report events,
   and landing events reconcile with what was sent.
3. Verify the discard property again under pilot load, including
   logs, analytics, error reporting, and form backends.
4. Fix defects, re-test, and record the pilot outcome. A failed
   pilot stops the schedule; it does not compress it.

Phase 6 - Deliver in controlled waves

1. Send in waves sized to the support and response capacity, not
   in one blast, unless the question specifically requires a
   single-wave design and the sponsor accepted the support load.
2. Monitor delivery, complaints, help-desk volume, and report
   rates live during each wave.
3. Pause immediately on: delivery outside the population, a real
   incident colliding with the simulation, distress signals, or
   any sign that secrets are being recorded anywhere.
4. Log every pause, resume, and deviation with time and reason.

Phase 7 - Measure honestly

1. Compute rates from the frozen population and confirmed
   deliveries, not from the raw send count.
2. Separate delivered, opened (with tracking limits stated),
   clicked, reported, and submitted-event rates.
3. Compare like with like across campaigns: same population type,
   similar template difficulty, similar timing.
4. Report uncertainty: small segments get wide ranges or are not
   reported as separate numbers at all.
5. Record control outcomes alongside human outcomes: gateway
   verdicts, banner presence, link detonation, and triage times.

Phase 8 - Report without blame

1. Lead with the questions from Phase 1 and answer each directly.
2. Present aggregate results by segment, template, and control.
3. Describe behaviour in neutral language: "the message was
   reported by X percent within one hour", never labels for people.
4. Include what the organization should change: controls, reporting
   path, training content, and template difficulty next time.
5. Deliver the restricted handling list, if one exists, only via
   the route and to the people named in the scope record.

Phase 9 - Close, clean up, and retain correctly

1. Stop all sending, disable landing forms, and keep debrief pages
   reachable for late visitors for an agreed grace period.
2. Export and verify the evidence set, then delete raw event logs
   and any handling list on the recorded retention schedule.
3. Retire or quarantine domains so a third party cannot reuse
   them to phish for real.
4. Hold a short retrospective on what the numbers do and do not
   mean, and what the next campaign should change.

## Techniques

Template themes: approved, conditional, and banned

| Theme | Status | Notes |
|---|---|---|
| Shared document notification | Approved | Generic, low pressure, tests click and report behaviour |
| Meeting or calendar update | Approved | Plausible in office context, no urgency fabrication |
| IT maintenance notice | Approved | Only if it does not ask for secrets on a tight deadline |
| Training or policy reminder | Approved | Good for reporting-path tests |
| Delivery or facilities notice | Approved | Neutral operational pretext, low emotional load |
| Password expiry notice | Conditional | Only with discard-only page and sponsor approval |
| Sign-in alert mimic | Conditional | Tests detection; debrief must explain the real alert route |
| Vendor invoice or payment topic | Conditional | Internal process topic only, no real supplier impersonation |
| Executive request | Conditional | Use sparingly; high realism, high misuse risk if leaked |
| Health or medical scare | Banned | No illness, test result, vaccination, or exposure lures |
| Family emergency | Banned | No injured, missing, or distressed relative pretexts |
| Payroll or benefits emergency | Banned | No pay-stops-tonight, lost benefits, or bonus panic lures |
| Bereavement | Banned | No death notices or funeral-related pretexts |
| Discipline or termination threat | Banned | No HR action, investigation, or dismissal pressure |
| Legal or police threat | Banned | No warrants, fines, or court-action pressure |
| Charity or disaster appeal | Banned | No exploitation of real disasters or relief appeals |
| Romance or personal relationship | Banned | No dating, gift, or personal favour pretexts |

Difficulty calibration:

| Level | Characteristics | Best used to measure |
|---|---|---|
| Easy | Generic greeting, visible sender mismatch, plain text | Baseline reporting behaviour |
| Moderate | Correct names, plausible internal topic, clean formatting | Everyday detection and reporting |
| Hard | Well-matched context, subtle sender cues, realistic thread | Control depth and careful reporting |
| Targeted variant | Role-relevant content for a named in-scope group | Group-specific process risk |

Never raise difficulty by raising emotional pressure. Difficulty
comes from realism of context and subtlety of cues, not distress.

Infrastructure choices:

| Element | Sound practice | Avoid |
|---|---|---|
| Sending domain | Programme-owned, aged where possible, documented | Fresh lookalike of a real external brand |
| Mail authentication | Deliberate SPF, DKIM, DMARC posture recorded per test goal | Accidental failures that invalidate the question |
| Landing domain | Programme-owned, TLS enabled, clearly logged | Domains resembling real sign-in portals for the public |
| Landing page | Event-only, discard by design, instant debrief | Any storage, analytics, or logging of typed secrets |
| Tracking | Campaign and template IDs, segment-level reporting | Per-person public leaderboards or exposure |
| Rate control | Platform limits matching the scope record | Unthrottled bulk sending |
| Halt mechanism | One action, rehearsed, available to operator and sponsor | Halt that depends on one unavailable person |

Authentication posture is a design variable, stated in advance:

| Posture | What it tests | Caution |
|---|---|---|
| Fully aligned mail | User behaviour and reporting, controls permitting delivery | Do not claim gateway weakness from aligned test mail |
| Misaligned sender | Gateway enforcement of authentication policy | Record exactly which check fails and why |
| Display-name mismatch | Banner and user detection of impersonation cues | Keep the real domain visibly different, not deceptive |
| Reply-to divergence | Process checks before replying with information | Never collect real sensitive replies; auto-respond safely |

Measurement definitions, fixed before launch:

| Metric | Definition | Known limit |
|---|---|---|
| Delivery rate | Delivered divided by sent to the frozen population | Gateway silent drops may be invisible |
| Click rate | Unique clickers divided by delivered | Scanners and previews inflate clicks |
| Report rate | Unique reporters divided by delivered | Depends on how easy reporting is; that is part of the test |
| Time to first report | First report time minus first delivery time | One fast reporter can mask a slow majority |
| Submission-event rate | Submission events divided by landing visits | An event is not a captured credential; none exists |
| Repeat trend | Group rate change across comparable campaigns | Only valid when difficulty is comparable |
| Control block rate | Messages blocked or quarantined divided by sent | Verdict labels differ between gateways |

Debrief design (shown immediately after any landing interaction):

| Element | Requirement |
|---|---|
| Tone | Kind, brief, and free of blame or mockery |
| Disclosure | States plainly that this was an authorized simulation |
| Education | Names the cues that identified the message |
| Next step | Links to short training and the real reporting route |
| Support | Gives a contact for questions or distress |
| Data note | States that no typed secret was stored or used |

## Tooling

Use well-understood, programme-controlled tooling. The categories
below matter more than any single product name.

| Category | Purpose | Selection notes |
|---|---|---|
| Campaign platform | Sending, scheduling, throttling, event collection | Must support a fast halt and segment-level export |
| Mailbox seeds | Test accounts across the organization's mail clients | Cover desktop, web, and mobile rendering |
| DNS tooling | Verify SPF, DKIM, and DMARC records for test domains | Terminal lookups with dig or nslookup are sufficient |
| Header inspection | Confirm authentication results and routing of test mail | Use the mail client's original-message view |
| Link checking | Confirm rewriting, detonation, and landing behaviour | Test every link variant, including mobile |
| Landing host | Serve event-only pages with discard-by-design forms | No form backend, analytics, or error tracker may keep inputs |
| Log review | Prove no secret was stored anywhere in the stack | Review app, proxy, analytics, and error logs, not just the app |
| Statistics | Compute rates and ranges from exported events | A spreadsheet or a small script is enough; fix formulas early |
| Evidence store | Hold the scope record, lists, templates, and exports | Access-limited, retention-dated, separate from mail systems |

Terminal tasks commonly needed: DNS record checks for the sending and landing domains before and after configuration changes; simple log searches for campaign identifiers to reconcile sent, delivered, and event counts; hashing the frozen recipient list and exported evidence so later edits are detectable; and scripted rate calculations so the same formulas are reused and auditable across campaigns.

Sandbox concepts: build and test templates and landing pages in an isolated test tenant or mailbox set before any live wave; detonate simulated links and attachments only in the same kind of sandbox the defence team uses and compare verdicts; never forward a live simulation message to a personal mailbox for testing (use seed accounts instead); and keep test data, seed credentials, and pilot results separate from production campaign data.

Never point any tool at a population, domain, or mailbox that is
not in the scope record, and never use a public bulk-mail service
with a real victim list under any framing of this skill.

## Evidence & reporting

Work in an Evidence -> Finding -> Path chain for every claim.

Evidence: what was captured, preserved, and can be re-checked.

- The approved scope record and any amendments.
- The frozen recipient list (versioned or hashed) and exclusions.
- Final templates as sent, with theme review sign-off.
- Sending configuration: domain, authentication posture, limits.
- Platform exports: sent, delivered, bounced, clicked, reported,
  and landing-event records with timestamps.
- Landing discard test results, including log review notes.
- Pilot results and the go or no-go decision they produced.
- Pause, deviation, and incident log for the campaign.
- Debrief page content as shown to participants.

Finding: what the evidence actually shows, stated narrowly.

- Answer each Phase 1 question with its number, its population,
  and its limits ("report rate rose; open rate is unreliable due
  to image blocking and is not used as a conclusion").
- Separate human behaviour findings from control findings; a
  gateway gap is not a user failure.
- State difficulty honestly: results from an easy template do not
  predict results against a hard, targeted real attack.
- Flag anomalies (scanner clicks, shared-mailbox deliveries) and
  how they were handled in the counts.

Path: what should happen next, owned and dated.

- Control fixes: authentication enforcement, banner coverage,
  reporting-path repair, allow-list cleanup.
- Training changes tied to the exact cues participants missed.
- Support or coaching offers for groups with low report rates,
  framed as help, never as sanction.
- Re-test plan: comparable template, comparable population, and a
  date far enough out that improvement can be real.

Reporting format:

| Section | Content |
|---|---|
| Summary | Questions, headline answers, population, window |
| Method | Templates, difficulty, authentication posture, waves |
| Results | Aggregate rates by segment and template, with limits |
| Control outcomes | Gateway, banner, detonation, and triage results |
| Findings | Evidence-linked statements, narrowly worded |
| Recommendations | Owned, dated fixes and training changes |
| Handling note | Who holds any restricted list, and its deletion date |
| Appendix | Definitions, formulas, and deviation log |

Handling rules for the report itself:

- No individual names, screenshots of a named person's actions,
  or small-group breakdowns that identify anyone.
- No language of failure, carelessness, or blame anywhere in the
  document, including chart labels and file names.
- Store the report where the scope record says, for as long as it
  says, and record when raw data behind it was deleted.

## Defence notes

A simulation programme is also a defensive investment. Use each
campaign to strengthen the controls that make real phishing fail:

- Enforce DMARC at reject for real domains, and monitor alignment so legitimate mail is not the thing being trained against.
- Keep external sender banners and first-contact safety tips on, and test that they actually render on mobile clients.
- Make reporting one click: a report button that works on every client, feeds triage directly, and thanks the reporter.
- Reward reporting publicly and in aggregate; a fast report is the single most valuable behaviour a campaign can build.
- Tune gateway rules on campaign evidence: attachment handling, link rewriting, lookalike detection, and quarantine release.
- Feed reported-message triage metrics into the same review as campaign metrics, so real and simulated performance are compared.
- Publish the programme's own rules (named populations, banned themes, no-blame reporting) internally; transparency builds the trust that makes people report real mail faster.
- Rotate template topics so training teaches cue recognition, not recognition of last quarter's test message.
- Treat a low click rate with a low report rate as a warning, not a win: silent non-clickers may simply be ignoring mail, which fails against the one message that matters.

## Common mistakes

- Sending before the scope record is complete, or to a list that was "basically the same" as the approved population.
- Letting a landing page, its analytics, or its error tracker store a typed password, then calling the campaign "simulated".
- Using a banned theme because it "gets results": health, family, and payroll-emergency lures are banned regardless of results.
- Naming individuals in the report, the deck, or a manager summary, or breaking results down until a person is identifiable.
- Feeding campaign results into discipline or performance reviews, contrary to the programme's stated no-blame model.
- Counting scanner and preview clicks as human clicks, inflating both click and submission narratives.
- Comparing campaigns of different difficulty as if they were the same measurement, then claiming improvement or decline.
- Running one giant wave with no staffed support route, so confused recipients flood the help desk or panic about real accounts.
- Leaving landing domains live and reusable after the campaign, so a third party can adopt them for real phishing.
- Keeping raw event logs and handling lists forever, long past the retention date in the scope record.
- Testing only the click and ignoring the report path, then concluding people "failed" when reporting was broken.
- Announcing the programme as a gotcha contest, which teaches people to hide mistakes instead of reporting real mail.

## Lure taxonomy by pretext class

MITRE ATT&CK groups most phishing under Phishing (T1566), with
sub-techniques for Spearphishing Attachment (T1566.001),
Spearphishing Link (T1566.002), Spearphishing via Service
(T1566.003), and Spearphishing Voice (T1566.004). A pretext class
is narrower than a sub-technique: it is the story the message
tells. Classify every template by class before approval, because
the class decides which controls should have stopped it, which
detection signals are realistic, and whether the theme is even
permitted in a simulation.

| Pretext class | Typical delivery | Attacker goal in real attacks | Simulation status |
|---|---|---|---|
| Credential harvest (fake sign-in) | Link to a cloned login page | Password, then reuse or resale | Conditional: discard-only page only |
| Session capture (AiTM lure) | Link to a reverse-proxy login clone | Authenticated session cookie, MFA already satisfied | Teach and simulate the lure only; never proxy a real IdP |
| Document-share notification | Link or attachment mimicking a share notice | Click, sign-in, or file download | Approved when generic and low pressure |
| Invoice / payment process | Attachment or link, finance pretext | Payment diversion, loader delivery, credential entry | Conditional: internal process topic, no real supplier impersonation |
| IT helpdesk / account notice | Mail, chat, or voice | Password reset, MFA approval, remote-tool install | Conditional: no tight fabricated deadline |
| MFA fatigue setup | Repeated real push prompts plus a follow-up message | One approved push (ATT&CK T1621, MFA Request Generation) | Explain in training; do not generate real push floods |
| Executive request (BEC style) | Short mail or chat from a spoofed or compromised account | Urgent payment, gift-card purchase, sensitive data reply | Conditional: sparing use, sponsor approval, no pay or family pressure |
| Meeting / calendar invite | Invite with a link or attached invite file | Click, credential entry, malware delivery | Approved when no urgency is fabricated |
| Delivery / logistics notice | Mail or message with a tracking link | Credential entry, payment detail entry, download | Approved as a neutral operational pretext |
| Software update / IT tooling | Mail, chat, or fake update prompt | Installer or remote-access tool execution | Conditional: never deliver a real executable |
| OAuth consent request | Link to a real consent screen for a malicious app | Granted app permissions and mailbox or file access (related: T1528, Steal Application Access Token) | Conditional: use a mock consent screen, never a live malicious app grant |
| Reply-chain hijack | Reply inside a real, previously legitimate thread | Trust transfer to a malicious link or attachment | Design discussion and tabletop use; do not hijack real threads in simulation |
| QR-code lure (quishing) | QR image in the body or in a PDF attachment | Scan on a personal phone, then credential entry | Conditional: landing must be discard-only and mobile-safe |
| Callback lure (TOAD) | Benign-looking mail or notice with only a phone number | Victim calls the attacker, who talks them into access or payment | Conditional: agreed number only, staffed by the test team |
| Collaboration-platform lure | Teams or Slack message, invite, or file share | Click, download, consent, or chat-based social engineering | Conditional: only inside the agreed test tenant or workspace |
| Attachment loader | Malicious document, archive, or shortcut file | Code execution and follow-on intrusion | Out of scope for this skill's simulations beyond inert test files |

Taxonomy rules:

- One template, one primary class. A lure that is both a document
  share and a credential harvest is recorded as the class of its
  final payload step, with the entry step noted separately.
- The class, not the subject line, drives the expected-control
  column in the report: a consent lure should be judged against
  app-consent policy, not against link rewriting.
- Banned themes override class approval. An invoice lure that
  threatens pay stoppage is a banned payroll-emergency lure,
  whatever its class label says.
- Record difficulty per class, not per campaign in aggregate, so
  a later comparison never mixes an easy delivery notice with a
  hard reply-chain scenario.

## Adversary-in-the-middle phishing

Adversary-in-the-middle (AiTM) phishing replaces the static clone
page with a live reverse proxy between the victim and the real
identity provider. It matters because it defeats several widely
deployed second factors, and any modern simulation programme must
teach it accurately instead of pretending a password page is the
whole threat.

How a modern AiTM session capture works, step by step:

| Step | What happens |
|---|---|
| 1. Lure delivery | The victim receives a link to an attacker-controlled domain that visually matches the target service |
| 2. Proxy connection | The kit fetches the genuine sign-in pages from the real provider in real time and relays them to the victim |
| 3. Credential relay | The victim types their password into the genuine-looking flow; the kit forwards it to the real provider and logs it |
| 4. MFA relay | A one-time code, push approval, or other interactive challenge is relayed the same way, in real time |
| 5. Session issuance | Because authentication genuinely succeeded, the real provider issues normal session cookies or tokens |
| 6. Cookie harvest | The kit copies the session cookies as they pass through the proxy |
| 7. Session replay | The attacker imports the stolen cookies into their own browser session and resumes the authenticated session without repeating MFA |
| 8. Post-compromise use | The hijacked session is used for mailbox rules, data access, payment fraud, or further internal phishing |

Kit classes seen in published research and vendor reporting:

| Kit class | Examples documented publicly | Characteristics |
|---|---|---|
| Open-source reverse-proxy frameworks | Evilginx, Modlishka, Muraena | Configurable phishlets or templates per target service; operator-hosted |
| Phishing-as-a-service (PhaaS) platforms | EvilProxy, Tycoon 2FA, Rockstar 2FA | Subscription access, hosted infrastructure, built-in lure templates and session capture |
| Static clone kits (pre-AiTM) | Countless credential-harvest page packs | Copy the page only; cannot relay a live MFA challenge or capture a valid session |
| Hybrid kits | Clone front end plus real-time operator chat | A human operator talks the victim through MFA or consent steps the automation cannot handle |

Resistance facts, stated precisely:

| Authentication method | AiTM outcome | Why |
|---|---|---|
| Password only | Captured and replayed | The proxy sees and forwards the secret |
| SMS or voice code | Captured and relayed in real time | The code is entered into the proxied genuine flow |
| TOTP authenticator code | Captured and relayed in real time | Same relay property; the short validity window is enough for a live proxy |
| Push approval (approve / number matching) | Can be relayed or socially engineered in the live session | The victim is completing a real sign-in, just through the wrong origin |
| FIDO2 security key / passkey (WebAuthn) | Resists AiTM relay | The authenticator signs a challenge bound to the legitimate relying-party ID and origin; on the phishing domain the origin does not match, so no usable assertion for the real service is produced |
| Certificate-based / device-bound credentials | Resists casual replay | The credential is tied to a device or key the proxy does not hold |

Two qualifications keep the FIDO2 statement honest. First, the
protection is origin binding: a passkey registered for the real
service is simply not offered, or produces an assertion the real
service will reject, when the ceremony runs on the attacker's
domain. Second, AiTM resistance at sign-in does not fix a session
stolen by other means (endpoint malware, token theft from a
device), which is why token binding, device compliance checks,
and Continuous Access Evaluation remain complementary controls.

Detection signals defenders actually use against AiTM:

| Signal | Where it is observed | Notes |
|---|---|---|
| Newly registered or lookalike sign-in domain | DNS, certificate transparency, gateway | AiTM needs a plausible domain with valid TLS |
| Sign-in from an unfamiliar ASN, geography, or device | Identity provider sign-in logs | The victim's session and the replayed session rarely match |
| Impossible or improbable travel between sign-in and use | IdP risk detection | Cookie replay often happens from a different network entirely |
| Session used without a corresponding fresh sign-in pattern | IdP and application logs | Imported cookies skip the expected authentication telemetry |
| TLS and HTTP fingerprint mismatch for the claimed client | Proxy and application logs | The kit's relay stack differs from a real browser |
| Token replay flagged by risk engines | IdP (for example, Microsoft Entra ID Protection token-theft signals) | Detection quality varies by licence and configuration |
| Sudden mailbox-rule creation or unusual app consent after sign-in | Mailbox and audit logs | Common first post-hijack actions in BEC cases |

Simulation boundary for AiTM: an authorized programme teaches the
mechanics above, may show a clearly controlled demonstration
against a test tenant and test accounts owned by the programme,
and may send AiTM-style lures that land on discard-only mock
pages. It must never proxy a production identity provider, never
relay a real person's authentication, and never capture, import,
or replay a real session cookie.

## QR-code phishing (quishing)

In quishing, the malicious URL is encoded in a QR image instead
of written as a clickable link. Published gateway-vendor research
through 2023-2024 documented this as a fast-growing delivery
class precisely because it moves the click off the managed
device and around controls built for visible URLs.

| Property | Why it helps a real attacker | Defensive consequence |
|---|---|---|
| URL hidden inside an image | Classic URL extraction and rewriting never see the destination | Gateways need QR decoding and image analysis, not only link scanning |
| QR placed in a PDF attachment | Body-text and link inspection both miss it | Attachment rendering must include image-content inspection |
| Victim scans with a personal phone | The landing page opens outside corporate proxy, EDR, and browser controls | Mobile and unmanaged-device policy becomes part of mail defence |
| Small, plausible pretexts | Parking, MFA enrolment, document access, and HR notices suit a "scan to continue" story | Training must name the scan itself as the click-equivalent |
| Destination can chain through redirects | First hop looks benign to scanners that do decode it | Detonation must follow the full redirect chain |

Detection and control notes:

- Gateways that decode QR images can extract, rewrite, and
  detonate the destination like any other URL; verify this
  capability in a campaign instead of assuming it.
- A QR code in external mail is itself a reportable cue worth
  teaching: legitimate internal processes rarely require scanning
  a code from an email to reach a sign-in page.
- Landing telemetry for a quishing simulation must record the
  scan event separately from a click, because the device, client,
  and network are usually different.
- Report-rate measurement stays valid: the recipient can report
  the mail from the inbox without ever scanning the code, and
  that report is the behaviour the programme wants.

## Collaboration-platform phishing

Phishing has followed users into chat platforms. ATT&CK covers
much of this under Spearphishing via Service (T1566.003), and
vendor reporting has documented state-linked and criminal
campaigns abusing Teams external access and chat invites.

Microsoft Teams classes:

| Class | Mechanism | Primary control |
|---|---|---|
| External-tenant chat lure | A message or meeting invite arrives from an external tenant with a convincing display name | External access policy, tenant allow-listing, external sender labelling |
| Malicious file via chat or channel | A file is shared directly or via a SharePoint or OneDrive link | File detonation, sharing-link policy, download controls |
| Meeting-invite lure | A calendar or meeting invite carries the malicious link or dial-in story | Invite link scanning, lobby and join policies |
| Helpdesk impersonation in chat | An attacker posing as IT asks for MFA approval, a reset, or a remote tool | Verified internal helpdesk process, no-approval-by-chat rule |
| Guest-invite lure | A guest invitation pulls the victim into an attacker tenant where content is staged | Guest access review, tenant restrictions |

Slack classes:

| Class | Mechanism | Primary control |
|---|---|---|
| Slack Connect lure | A shared-channel invitation from an external workspace carries the pretext | Slack Connect approval settings, external workspace review |
| Malicious app / consent lure | A victim is asked to install or authorize a workspace app | App installation approval, OAuth scope review |
| Webhook or bot impersonation | A message appears to come from a trusted internal bot or integration | Webhook secret hygiene, app identity verification |
| File-share lure | A malicious file or link is posted in a channel the victim trusts | File scanning, link expansion, channel membership review |
| Direct-message social engineering | A spoofed executive or IT persona chats in real time | Display-name caution training, out-of-band verification habit |

Simulation notes for both platforms: run the exercise only
inside the agreed tenant or workspace, with test accounts where
the platform allows it; record message delivery, click, and
report events from the platform's own audit tooling; and agree
in advance how a recipient reports a suspicious chat message,
because many organizations have a mail report button but no
equivalent chat reporting path — finding that gap is a legitimate
campaign finding in itself.

## Callback phishing

Callback phishing, also called telephone-oriented attack delivery
(TOAD) in vendor reporting, removes the link and the attachment
entirely. The message — often an invoice, subscription renewal,
or order notice — gives only a phone number and a reason to call
it. The social engineering happens in the voice call, where a
fake agent talks the victim into installing remote-access
software, visiting a page, or making a payment. Campaigns in
this pattern were widely reported from 2021 onward, including
operations that later handed victims off to ransomware affiliates.

| Property | Consequence for defence |
|---|---|
| No URL and no attachment | Link rewriting, detonation, and attachment sandboxing have nothing to evaluate |
| Benign message content | Content filters see a short, clean notice; the malice is in the phone call |
| Victim initiates the call | The victim arrives pre-persuaded that the number is legitimate |
| Voice channel pressure | Real-time conversation defeats the pause-and-inspect habit taught for mail |

Simulation boundaries: use only a number controlled by the test
team, staffed during the sending window; script the call to the
same banned-theme rules as any template (no pay, health, family,
or legal threats); record call volume and time-to-report as the
metrics, never the caller's identity in the headline report; and
end every call with the same kind debrief as a landing page.

## Email authentication interplay by class

SPF, DKIM, and DMARC answer one narrow question: is this message
authorized to use the domain in its visible From header? They do
not judge whether the message is honest. The per-class realities
below are the ones a campaign report must state correctly.

Mechanics, briefly:

| Mechanism | What it checks | Alignment requirement |
|---|---|---|
| SPF | Whether the sending IP is authorized for the envelope sender (MAIL FROM) domain | DMARC passes if the authenticated domain aligns with the From domain |
| DKIM | A cryptographic signature over headers and body, keyed by the signing domain (d=) | DMARC passes if the signing domain aligns with the From domain |
| DMARC | Policy for the From domain when neither aligned SPF nor aligned DKIM passes | Policy is none, quarantine, or reject; subdomain and organizational-domain rules apply |

Per-class interplay:

| Attack or lure class | SPF / DKIM / DMARC reality |
|---|---|
| Direct spoof of a protected domain | Fails alignment and is rejected or quarantined where the receiver enforces the published policy |
| Lookalike (cousin) domain | Passes all three for its own domain, because the attacker controls that domain's DNS; authentication proves domain control, not legitimacy |
| Compromised legitimate account | Passes all three; the mail genuinely comes from the real account and infrastructure |
| Legitimate third-party service abused | Often passes, because the service is an authorized sender for its own or the customer's domain |
| Reply-chain hijack | Passes; it is sent from the real account inside a real thread |
| Display-name impersonation (real address differs) | Authentication may fully pass for the actual sending domain; only the display name carries the impersonation |
| Forwarded legitimate mail | SPF commonly breaks on forwarding; DKIM usually survives if the message is unmodified — a false-failure reality, not an attack signal by itself |
| Mailing-list mail | SPF breaks and DKIM may break when the list rewrites the body or subject; ARC was designed to carry the original results through such handling |
| QR, callback, and collaboration lures | Authentication is often fully passing or simply not applicable to the channel; the lure's danger sits outside what these protocols evaluate |

Report wording rule: never write that a message "passed DMARC,
so it looked legitimate" as if that were a control failure.
State which class applied — for a lookalike domain or a
compromised account, passing authentication is the expected
result, and the failed control, if any, is elsewhere: lookalike
detection, banner coverage, account protection, or reporting.

## Per-class detection and reporting metrics

For an authorized simulation programme, measure detection and
reporting per lure class, not only in aggregate. Aggregate-only
numbers hide exactly the classes the organization is worst at
catching.

| Class | Technical detection to validate | User-reporting metric to track |
|---|---|---|
| Credential harvest | Gateway verdict, link rewriting, landing-page block | Report rate and time to first report for the template |
| AiTM lure | Lookalike-domain detection, IdP impossible-travel and token-replay signals on test accounts | Report rate; whether any reporter named the wrong-domain cue |
| Document share | Share-link detonation, attachment sandbox verdict | Report rate, split by link clickers versus non-clickers |
| Invoice / payment | Attachment verdict, payment-process verification control | Report rate plus finance-team escalation rate |
| OAuth consent | App-consent policy prompt, admin approval workflow, audit alert on new grant | Rate of decline-and-report versus silent abandonment on the mock consent screen |
| QR code | QR decoding in gateway, decoded-URL detonation, mobile landing block | Report rate without scanning; scan rate recorded separately |
| Callback | Gateway note that no scannable payload exists; call-centre report path | Rate of reports about the message; calls placed to the test number |
| Collaboration platform | Platform audit log, external-sender labelling, file detonation | Chat-report rate via the agreed path; time to first chat report |
| MFA fatigue (training scenario) | IdP push-flood detection, number-matching enforcement | Rate of deny-and-report behaviour in the tabletop or drill |
| Reply-chain scenario | Thread-anomaly detection, if any is deployed | Out-of-band verification rate in the tabletop exercise |

Cross-class metric rules:

- Report click-to-report and report-to-click ratios per class: a
  class can show a low click rate and still be a failure if
  almost nobody reported it.
- Track time to first report per class, and time from first
  report to defensive action; both are system metrics, not
  individual scores.
- Record control outcomes beside human outcomes for every class,
  so a class that the gateway blocked outright is not credited
  to user vigilance.
- Compare classes only within the same campaign and population;
  difficulty and context differ too much across classes for
  league-table reporting.
- State explicitly where a class was taught or tabletop-tested
  rather than live-simulated (AiTM, MFA fatigue, reply-chain),
  so nobody mistakes a discussion result for a measured rate.

## Self-check

- [ ] Scope record complete and approved before any active step.
- [ ] Population named, frozen, exclusions applied and checked.
- [ ] Every template passed the banned-theme review (no health,
      family, payroll-emergency, or other banned lures).
- [ ] Landing pages discard secrets by design, proven in app,
      proxy, analytics, and error logs.
- [ ] No typed secret was stored, validated, or replayed anywhere.
- [ ] Pilot completed on seed and friendly accounts only.
- [ ] Waves sized to support capacity, halt rehearsed and logged.
- [ ] Metrics computed from delivered counts, with limits stated.
- [ ] Report is aggregate and no-blame, with no identifiable
      small-group breakdowns.
- [ ] Evidence -> Finding -> Path chain holds for every claim.
- [ ] Domains retired or quarantined, raw data deletion scheduled.
- [ ] Defence follow-ups are owned, dated, and control-focused.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
