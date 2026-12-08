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
