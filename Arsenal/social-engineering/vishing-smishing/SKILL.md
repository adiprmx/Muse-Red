---
name: vishing-smishing
description: Authorized vishing and smishing simulation for named test populations, covering voice and SMS pretext design, simulated credential flows, measurement, and reporting.
---
# Vishing & Smishing
Simulate voice and SMS social engineering against a named, consented test population to measure human risk without capturing real credentials.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
Vishing is social engineering by voice call.
Smishing is social engineering by SMS or messaging text.
Both rely on the same human factors as email phishing, but
they exploit different trust signals and different time pressure.
A voice sounds immediate, personal, and hard to verify in the moment.
A text message looks short, official, and easy to act on without thinking.
This skill covers authorized simulation of both channels only.
It does not cover real fraud, real credential theft, or contact
with people outside a named test population.
> **The principle:** The purpose of a simulation is measurement and education. You measure who engaged, who reported, and how fast the organization detected and responded. You do not measure success by how much sensitive data you collected. In a well-run simulation, no real credential is ever captured.
Flows are simulated: a target who follows a link or follows a
script reaches a safe landing that records the action and stops.
That design protects the target, the tester, and the sponsor.
It also produces cleaner evidence, because the recorded event
is the decision to engage, not the secret the person typed.
Voice and SMS simulations are intrusive in a way email is not.
A call interrupts work and can frighten or embarrass a person.
A text to a personal number crosses a boundary many staff feel keenly.
For that reason the authorization, population, timing, scripts,
and stop conditions in this skill are not paperwork.
They are the core control that makes the work legitimate.

Key distinctions to keep clear from the start:
- Simulation versus real attack: simulated flows, no real capture.
- Named population versus random public: only listed people, only
  on numbers and devices in scope.
- Approved script versus improvised pretext: testers work from
  scripts the sponsor has read and approved in advance.
- Measurement versus entrapment: no targeting of personal hardship,
  health, family, or financial distress to force compliance.
- Education versus shaming: results are reported in aggregate,
  individuals are coached privately, never publicly exposed.

## When to use
Use this skill when all of the following are true:
- A sponsor with authority over the target population has asked
  for a voice or SMS social engineering simulation in writing.
- The population can be named individually, not described loosely
  as "anyone at the company" or "customers in general".
- The goal is to test detection, reporting, and response, or to
  measure susceptibility so training can be targeted.
- Simulated landing pages, callback numbers, and reply handling
  can be built before any contact is made.
- There is an agreed debrief and support route for people who
  engaged, including people who become distressed.

Typical legitimate engagements:
- A security awareness programme wants a baseline for voice and
  SMS before rolling out new reporting guidance.
- A service desk wants its identity verification procedure tested
  by callers using approved pretexts, without real account changes.
- A finance team wants its payment-change verification callback
  procedure tested with a simulated supplier request.
- An incident response team wants to test whether staff report
  suspicious texts to the correct channel and how fast.
- A follow-up exercise wants to check whether a previous email
  phishing lesson transferred to voice and SMS channels.

Do not use this skill when:
- The target is the general public, customers, patients, students,
  or anyone who has not been placed in scope by an authorized sponsor.
- The request asks for real passwords, one-time codes, payment
  details, or personal data to be collected and handed over.
- The pretext involves law enforcement threats, medical emergencies,
  family emergencies, dismissal, or other severe personal distress.
- The caller would need to impersonate a real named private
  individual rather than a generic organizational role.
- There is no stop mechanism, no debrief plan, or no sponsor
  contact reachable during the exercise window.
- Local law on call recording, caller identification, automated
  messaging, or telecommunications marketing has not been checked.
If any of those conditions apply, stop and escalate to the sponsor.
Do not adapt the exercise informally to work around them.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step.
> No call is placed, no message is sent, and no number is tested
> until this section is completed in the engagement record.

Record the following before any active step:
| Field | What to record |
|---|---|
| Sponsor | Name, role, and organization of the person authorizing the exercise |
| Authority basis | Why that sponsor may authorize testing of this population |
| Written permission | Date, document or ticket reference, and where it is stored |
| Named population | Individual names or a controlled list reference, with count |
| Exclusions | People, roles, sites, and numbers explicitly out of scope |
| Channels | Voice, SMS, or both; inbound callback, outbound call, or both |
| Numbers and devices | Corporate numbers in scope; whether personal devices are excluded |
| Approved scripts | Script identifiers and version approved by the sponsor |
| Pretext boundaries | Roles that may be simulated and topics that are forbidden |
| Simulated flows | Landing page, callback, and reply handling descriptions |
| Data rule | Explicit statement that no real credentials will be captured |
| Exercise window | Dates, hours, and time zone; blackout periods respected |
| Caller ID presentation | What number or name will be shown, as approved and lawful |
| Recording rule | Whether calls are recorded, under what notice and law |
| Stop conditions | Events that halt the exercise immediately |
| Escalation contact | Sponsor contact reachable during the whole window |
| Debrief plan | When and how participants learn it was a simulation |
| Support route | Who a distressed participant can contact, and how fast |
| Data handling | Where logs are stored, who may see them, retention and deletion |
| Legal check | Telecommunications, recording, and privacy review reference |

Scope rules that never bend:
1. Named population only. If a person is not on the list, they
   are not contacted, even if they share a team with a listed person.
2. Wrong numbers and shared phones are a stop for that attempt.
   Log the mismatch, do not improvise with whoever answers.
3. No real credential capture. If a participant tries to volunteer
   a real password or code, the tester interrupts, does not record
   the value, and follows the approved deflection line.
4. No real transactions. No payment, account change, access grant,
   or delivery redirection is ever completed as part of a simulation.
5. No contact outside the exercise window, including "one last
   call" to finish a quota.
6. No repeat pressure. A person who declines, hangs up, or does
   not reply is a recorded outcome, not a target for escalation.
7. Minors, patients in care settings, and people in known personal
   crisis are excluded unless a specialist sponsor has explicitly
   and lawfully included a controlled equivalent, which is rare.
8. If a real incident is suspected during the exercise, pause the
   simulation and hand over to the sponsor and response team.

Obtain script approval in scope:
- Every script, text template, voicemail variant, and deflection
  line is submitted to the sponsor before use.
- Approval is recorded per script version, not given verbally
  for "something like this".
- Any change to urgency language, authority claim, or requested
  action is a new version and needs fresh approval.
- Landing page wording is part of the script and is approved too.

## Workflow

```mermaid
flowchart TD
    A["1 · Intake and authorization"] --> B["2 · Objective and measurement design"] --> C["3 · Scenario and script design"] --> D["4 · Simulated infrastructure build"] --> E["5 · Pilot"] --> F["6 · Execution"] --> G["7 · Reporting behaviour support"] --> H["8 · Debrief and education"] --> I["9 · Reporting and closure"]
```
Work through these phases in order.
Do not skip the design and approval phases to start calling sooner.

### Phase 1 - Intake and authorization
1. Receive the request and identify the sponsor and authority basis.
2. Complete the authorization and scope record in full.
3. Confirm the named population list and the exclusions list.
4. Confirm the legal check for recording, caller ID, and messaging.
5. Agree stop conditions, escalation contact, and exercise window.
6. Refuse or reshape any element that requires real capture,
   public targets, or distress-based pretexts.

### Phase 2 - Objective and measurement design
1. State the behaviour being measured in one sentence per scenario.
   Example: "Participant reports the text instead of opening the link."
2. Define events that will be counted: answered, engaged, clicked,
   replied, called back, complied with simulated step, reported.
3. Define what counts as a report and which channel is correct.
4. Decide aggregation levels so small teams cannot be identified
   from published results.
5. Set a maximum contact attempt count per person, usually one,
   and a rule for unanswered calls and undelivered texts.
6. Pre-register success criteria for the organization, such as
   reporting rate and time to report, not just engagement rate.

### Phase 3 - Scenario and script design
1. Choose scenarios that mirror plausible threats to this population
   without copying a live criminal campaign in distressing detail.
2. Draft scripts with opening identification, pretext, requested
   simulated action, deflection lines, and a clean closing line.
3. Draft SMS templates within length and link rules agreed in scope.
4. Build variants for voicemail, no-answer, gatekeeper, and challenge
   responses ("How do I know this is genuine?").
5. Write the interruption line for a participant who tries to
   disclose a real secret.
6. Submit all scripts and templates for sponsor approval.
7. Record approved versions and freeze them for the exercise.

### Phase 4 - Simulated infrastructure build
1. Build the simulated landing page: it records arrival, shows a
   clear simulation notice at the point of any form interaction,
   and never stores entered secrets.
2. Prefer a design with no credential form at all: a single button
   or acknowledgement records the engagement event.
3. If a form mock is essential to the lesson, mask input locally,
   discard values client-side, and transmit only an event marker.
4. Set up the callback number and SMS reply handling so responses
   route to the test team, not to real business systems.
5. Test every flow end to end with test team members only.
6. Verify logs record timestamps, scenario, and event type, and
   do not record message content beyond what scope allows.
7. Verify the landing and numbers can be shut down immediately.

### Phase 5 - Pilot
1. Run a small pilot against a tiny subset or sponsor volunteers.
2. Check audio quality, caller ID presentation, SMS delivery,
   link behaviour, and logging accuracy.
3. Check that deflection and interruption lines work in practice.
4. Check timing: calls and texts arrive only inside the window.
5. Fix defects, re-approve any script change, and record the pilot
   outcome before the main run.

### Phase 6 - Execution
1. Work only from the named list, in the approved window.
2. Follow the approved script; do not improvise new claims,
   new urgency, or new requested actions.
3. Log each attempt contemporaneously: time, scenario, outcome.
4. Apply attempt limits strictly; no retries beyond the agreed count.
5. If a participant challenges the contact, use the approved
   challenge response; if they remain uncomfortable, end politely.
6. If a participant tries to disclose a real secret, interrupt,
   do not record it, and advise them to change it if it was real
   and shared elsewhere, per the approved line.
7. If a stop condition occurs, halt all contact and notify the
   sponsor immediately.

### Phase 7 - Reporting behaviour support
1. Monitor the official reporting channel during the window if
   that measurement is in scope.
2. Record time to first report and total reports per scenario.
3. Do not penalize or "correct" reporters during the exercise;
   thank them through the normal channel process if agreed.
4. Distinguish reports about the simulation from reports about
   unrelated real messages, and hand real ones to response at once.

### Phase 8 - Debrief and education
1. Notify participants it was a simulation within the agreed
   debrief timeframe; do not leave people believing it was real.
2. Deliver a short, non-shaming explanation of the cues that were
   present and the correct action to take next time.
3. Offer private coaching for anyone who engaged; never publish
   a named list of who engaged.
4. Provide the support route again in the debrief message.
5. Invite feedback on realism, distress, and clarity, and log it.

### Phase 9 - Reporting and closure
1. Produce the report using the Evidence to Finding to Path model.
2. Aggregate results; suppress cells small enough to identify people.
3. Shut down landing pages, numbers, and reply handling.
4. Delete or archive logs per the retention rule in scope.
5. Record lessons for script, timing, and reporting guidance.
6. Close the engagement only after the sponsor confirms debrief
   completion and data handling.

## Techniques
Techniques are described for simulation design and recognition.
Each entry states the simulated form and the defensive cue it teaches.

### Voice pretext families
| Pretext family | Simulated form | Requested simulated action | Cue it teaches |
|---|---|---|---|
| IT support | Help desk role reports a device or account issue | Open simulated link or confirm a mock step | Verify by calling the published help desk number yourself |
| Service desk verification | Caller tests the desk's own verification procedure | Desk follows its identity checks, no real change made | Verification must not be waived under time pressure |
| HR or payroll | HR role mentions a payroll or benefits deadline | Visit simulated portal acknowledgement | Payroll changes only through the official portal and callback |
| Finance supplier | Supplier role claims bank details have changed | Finance follows callback verification, no payment made | Bank detail changes require out-of-band verification |
| Executive assistant | Caller claims to relay an urgent senior request | Participant pauses and verifies through a known channel | Seniority does not replace verification |
| Delivery or facilities | Caller cites a parcel, access, or maintenance issue | Participant confirms via official tracking or facilities line | Unsolicited access requests are verified independently |
| Bank or card team | Generic fraud team role cites suspicious activity | Participant hangs up and calls the number on their card | Banks do not ask customers to move money or share codes |
| Survey or audit | Caller frames contact as a compliance check | Participant confirms the survey through internal channels | Compliance requests arrive through documented channels |

### Voice influence techniques
| Technique | How it appears on a call | Simulation limit | Defensive cue |
|---|---|---|---|
| Authority | Title, department, or system knowledge is asserted | Generic role only, no real private individual | Authority is claimed easily; verify independently |
| Urgency | Deadline, lockout, or loss is said to be imminent | Mild, approved wording only, no threats | Urgency is a reason to slow down, not speed up |
| Familiarity | Caller uses name, team, or recent event details | Only details the sponsor approves for realism | Known details do not prove identity |
| Helpfulness trap | Caller offers to "fix it for you" right now | No real fix or access is performed | Genuine support can be reached by you calling back |
| Reciprocity | Caller claims they already helped or extended a favour | No real favour is performed beforehand | A claimed favour creates no obligation to comply |
| Consistency | Caller references a policy or earlier agreement | Policy references stay generic and approved | Check the actual policy in its official location |
| Scarcity | "Only today" or limited slots are claimed | No false financial or employment consequence | Scarcity claims are unverifiable on the call itself |
| Fear, mild form | Risk of account problem is mentioned | No threats, no family, health, or legal fear | Fear narrows thinking; end the call and verify |

### SMS and messaging techniques
| Technique | Simulated form | Event recorded | Defensive cue |
|---|---|---|---|
| Delivery notice | Short text claims a parcel needs action | Link arrival or reply event | Use the carrier app or site you open yourself |
| Account alert | Text claims sign-in or password action is needed | Link arrival only, no form data | Open the official app directly, never the text link |
| Payment or billing | Text cites a failed payment or refund | Acknowledgement event | Billing is checked inside the official account |
| Appointment prompt | Text asks to confirm or reschedule | Simulated confirmation click | Confirm through the known booking channel |
| Staff notice | Text poses as internal IT, HR, or rostering | Report or engagement event | Internal notices appear in internal systems too |
| One-time code bait | Text asks recipient to share a code they receive | Reply attempt event, code itself never stored | Codes are never shared with anyone who asks |
| QR or short link | Text carries a shortened or obscured destination | Arrival event on simulated page | Obscured destination is itself a warning sign |
| Reply bait | Text invites a YES, STOP, or call reply | Reply event type only | Replying confirms the number is live to a sender |

### Conversation handling techniques
| Situation | Tester handling | Reason |
|---|---|---|
| Participant asks how to verify | Give the approved challenge response, then let them verify | The challenge is a behaviour worth rewarding and measuring |
| Participant becomes distressed | End the call warmly, trigger support route, log and exclude from further attempts | Welfare overrides measurement |
| Participant offers a real secret | Interrupt immediately, do not record the value, use the approved deflection | Prevents real capture by design |
| Gatekeeper answers | Use approved gatekeeper line or end the attempt | Gatekeepers are not targets unless named in scope |
| Wrong person answers | Apologize briefly, end, log mismatch, do not continue | Only named people are in scope |
| Participant recognizes simulation | Acknowledge per approved line, thank them, log recognition | Recognition is a positive outcome, not a failure to hide |
| Voicemail reached | Leave only the approved voicemail variant, or none if not approved | Voicemail persists beyond the window and needs its own approval |
| Participant calls back later | Callback handling follows the approved script and debrief timing | Callbacks outside the window still need controlled handling |
| Participant reports during call | Thank them via the agreed process after the exercise | Reporting must never be discouraged |

### Scenario combinations
| Combination | Why testers pair them | Risk to control |
|---|---|---|
| SMS then voice follow-up | Mirrors real multi-channel pressure | Attempt count and total pressure stay within approved limits |
| Voicemail then SMS | Tests whether a missed call plus text raises trust | Both artefacts need separate approval |
| Email lesson then SMS test | Measures whether training transfers channels | Debrief must name the transfer lesson explicitly |
| Desk inbound test then staff outbound test | Separates procedure weakness from individual susceptibility | Report the two populations separately, never blended |

## Tooling
> [!TIP]
> Tooling is described as concepts and terminal habits.
> Select specific products only from the sponsor's approved
> environment, under the engagement's legal and privacy review.

### Telephony and messaging concepts
| Concept | Purpose in simulation | Control |
|---|---|---|
| Test telephony account | Places calls with approved caller ID presentation | Dedicated account, disabled after the exercise |
| Test messaging account | Sends approved SMS templates to named numbers only | Allow-list of recipient numbers enforced |
| Callback number | Receives participant callbacks in a controlled queue | Routes to test team, recorded handling script |
| Call logging | Records attempt time, scenario, and outcome | No secret values, retention per scope |
| Call recording, if lawful | Quality review of script adherence | Notice, consent basis, storage, and deletion defined |
| Number allow-list | Prevents contact outside the named population | Checked before every batch or call session |
| Shutdown switch | Stops all outbound contact immediately | Tested before execution begins |

### Simulated landing concepts
| Concept | Purpose | Control |
|---|---|---|
| Event-only landing page | Records arrival without collecting secrets | No password field, or input discarded client-side |
| Scenario token | Links an arrival to a scenario without naming the person in the URL visibly | Tokens are opaque and expire at window end |
| Simulation notice | Tells the visitor, at interaction point, that this is a test | Wording approved by sponsor |
| Aggregate dashboard | Shows counts by scenario and outcome | Small-cell suppression for privacy |
| Report channel integration | Correlates reports with scenario timing | Access limited to test and response teams |

### Terminal habits for the test operator
Use a terminal to keep the exercise disciplined, not to automate
contact beyond what scope allows.
- Keep the named population list in a controlled file and check
  a count before each session: `wc -l population.txt` should match
  the authorized count exactly.
- Diff the working list against the authorized list before any
  session: any difference is a stop, not a detail.
- Keep a timestamped operator log with one line per attempt:
  time, scenario identifier, outcome code, and nothing sensitive.
- Use checksums on approved script files so the version used can
  be proven later: record the hash in the engagement log.
- Store logs encrypted at rest where the environment supports it,
  with access limited to the test team and sponsor.
- Never place real credentials, codes, or personal disclosures in
  operator logs, filenames, shell history, or chat messages.
- Do not script bulk dialling or bulk texting beyond the rate and
  attempt limits in scope; automation does not expand permission.
- Keep a single command or procedure ready that disables the
  telephony and messaging accounts, and rehearse it in the pilot.

### Measurement tooling concepts
| Concept | What it measures | Caution |
|---|---|---|
| Attempt log | Who was contacted, when, and with what outcome | Contact is not the same as engagement |
| Engagement events | Arrivals, replies, callbacks, simulated compliance | Define each event before execution |
| Report log | Reports received, channel, and time to report | Reports may concern real messages too; triage them |
| Debrief feedback | Distress, realism, and clarity themes | Collect voluntarily, report in aggregate |
| Script adherence review | Whether testers followed approved scripts | Review a sample, coach deviations privately |

## Evidence & reporting
Use the chain: Evidence -> Finding -> Path.
Evidence is what was logged. A finding is what the evidence means
for this organization. A path is the concrete route from the
current state to a safer state, with an owner and a next step.

### Evidence standards
- Every reported number traces to an attempt or event log line.
- Report denominators honestly: attempted, reached, and engaged
  are three different bases and must not be mixed.
- Keep timestamps in the exercise time zone and state that zone.
- Preserve approved script versions and their hashes as evidence
  that contact stayed within permission.
- Record non-events too: unanswered calls, undelivered texts,
  wrong numbers, and challenges are evidence, not gaps.
- Never include a real secret in evidence. If one was volunteered,
  evidence records only that an interruption occurred.
- Protect participant identity in stored evidence: use the
  controlled list reference, not names in general report files.

### Example findings
| Evidence | Finding | Path |
|---|---|---|
| 31 percent of reached participants opened the simulated link; 9 percent reported it | Detection guidance is weaker for SMS than for email in this population | Publish SMS-specific reporting steps, add them to onboarding, retest one scenario next quarter |
| Service desk waived verification in 3 of 8 simulated calls under deadline wording | The verification procedure fails under time pressure, not from lack of knowledge | Make verification non-waivable in the procedure, add a supervisor escalation line, retest the desk only |
| Median time to report was 4 hours; reports clustered after the debrief notice | Staff are unsure whether reporting a text is worthwhile | State explicitly that reporting is always wanted, add a one-tap report route, measure again |
| Finance participants verified bank detail changes correctly in all attempts | The callback control works for this scenario family | Keep the control, extend the same callback pattern to two adjacent payment processes |

### Report structure
1. Engagement summary: sponsor, window, population size, channels.
2. Authorization summary: scope, scripts approved, data rule.
3. Method: scenarios, attempt limits, event definitions.
4. Results in aggregate: reached, engaged, reported, timing.
5. Findings, each in Evidence -> Finding -> Path form.
6. Procedure findings separated from individual behaviour findings.
7. Welfare and feedback summary: distress reports and handling.
8. Recommendations with owners and suggested retest timing.
9. Data handling statement: what was kept, where, and deletion date.
10. Appendix: script versions and hashes, scenario descriptions.

### Severity and language
- Rate the organizational control, not the person.
- Avoid words like "failed" for individuals; describe behaviours.
- A high engagement rate is a training and design signal first:
  message realism, workload, and unclear reporting routes all
  contribute and should be discussed before blaming staff.
- State limits plainly: one exercise measures these scenarios,
  on these days, for this population, and nothing wider.

## Defence notes
Defence is the point of the exercise. Teach controls that work
under real pressure, on a phone, in a hurry.

Individual controls:
- End the call or ignore the text, then verify independently:
  call the number on the card, in the app, or on the intranet.
- Never share a password or one-time code with a caller or in
  reply to a text, for any reason.
- Treat urgency, authority, and familiarity as cues to pause.
- Open accounts through the official app or a typed address,
  never through a link or number supplied by the message.
- Report suspicious calls and texts through the published route,
  even when unsure; a false report costs little.

Organizational controls:
| Control | What it does |
|---|---|
| Published callback numbers | Gives staff a single trusted verification route |
| Non-waivable verification | Removes discretion that pressure can exploit at desks |
| Payment change callback | Blocks supplier bank detail fraud at the procedure level |
| One-tap reporting | Raises reporting rate by lowering effort on mobile |
| Caller ID policy for internal calls | Lets staff distinguish genuine internal contact patterns |
| No secrets by phone policy | States plainly that IT and banks never ask for codes |
| Debrief without blame | Keeps future reporting and honesty high |
| Repeat, varied simulations | Builds recognition across channels, not just email |
| Support after distress | Maintains trust in the awareness programme itself |

Design controls for legitimate communications:
- Send official texts from consistent, published sender patterns.
- Never include credential links in legitimate SMS.
- Make every legitimate request also visible inside the official
  app or portal, so independent verification always succeeds.
- Keep legitimate urgency rare; routine "act now" language trains
  staff to obey it from anyone.

## Common mistakes
| Mistake | Why it matters | Correct approach |
|---|---|---|
| Starting contact before written scope is complete | Contact without permission is indistinguishable from real abuse | Finish authorization and script approval first |
| Capturing real credentials "to prove impact" | Harms participants and breaches the simulation design | Record the engagement event only; interrupt disclosures |
| Using the public or customers as the population | No sponsor can consent on their behalf | Named, sponsored population only |
| Improvising stronger urgency when a script "is not working" | Unapproved pressure is both an ethics and evidence problem | Follow the frozen script; log the outcome as it stands |
| Threat or emergency pretexts | Causes real distress and destroys programme trust | Use mild, approved, work-related scenarios only |
| Publishing named results | Shames individuals and suppresses future reporting | Aggregate reporting, private coaching |
| Retrying people who declined or hung up | Converts a measurement into harassment | A decline is a final outcome for that attempt plan |
| Leaving landing pages and numbers live after the window | Orphaned artefacts can be abused or confuse staff later | Shut down and verify shutdown at closure |
| Counting reports only after debrief as detection success | Inflates the detection result | Separate in-window reports from post-debrief reports |
| Recording calls without a legal basis | Creates legal exposure for sponsor and tester | Complete the recording legal check in scope first |
| Testing personal numbers by default | Crosses a boundary staff did not agree to | Use corporate numbers unless scope explicitly says otherwise |
| One exercise, permanent conclusion | Behaviour varies by scenario, day, and workload | Report limits and plan periodic retesting |

## Deep-dive: channel mechanics defenders must understand

A simulation teaches the wrong lesson if it treats a call or a text
as a neutral envelope. Each channel carries trust signals that real
attackers abuse and that legitimate organisational communication
often trains people to obey. Design scenarios and defences around
the signals, not around the story.

### Voice channel signals

| Signal | Why people trust it | Defensive reality |
|---|---|---|
| Caller ID display | It looks like identity proof | Caller ID can be spoofed; CISA lists vishing as voice social engineering and warns against trusting unsolicited callers |
| A confident human voice | Fluency feels like legitimacy | Fluency is performable; it proves preparation, not authority |
| Knowledge of name or team | "They know who I am, so they are internal" | Names, teams and reporting lines are often public or guessable |
| Live pressure | A call demands an answer now | Urgency is the mechanism, not evidence; ending the call is always available |
| Callback number supplied on the call | It feels like a verification route | A supplied number verifies nothing; verification uses a number already known |
| Voicemail persistence | A recorded message feels official and waits patiently | Voicemail is just another untrusted artefact; it needs the same independent check |

Caller-ID authentication frameworks such as STIR/SHAKEN help
providers verify that caller ID information matches the caller's
number on IP networks, and the FCC requires voice providers to
implement it in IP portions of their networks. That reduces illegal
spoofing; it does not authenticate the caller's claimed role,
employer or intent. Teach the distinction explicitly: an
authenticated number is not an authenticated request.

### SMS and messaging channel signals

| Signal | Why people trust it | Defensive reality |
|---|---|---|
| Short, official tone | Brevity reads as system-generated | Brevity is also how a lure avoids scrutiny |
| Sender name or short code | It resembles legitimate brand messaging | Sender presentation varies by network and can be imitated; appearance is not proof |
| A single link | One tap feels like the designed next step | The link is the payload; the official app is the safe route |
| Thread continuity | A message inside an existing thread feels contextual | Thread placement can mislead; verify inside the official app, not the thread |
| One-time-code arrival | The code feels like proof the request is real | A code proves a sign-in attempt exists, not that the caller is entitled to it |
| Reply keyword (YES/STOP) | Replying feels harmless and reversible | A reply confirms a live number and can start a conversation the sender controls |

### Legitimate-communication hygiene

Organisations train susceptibility every time their real messages
look like lures. Audit legitimate voice and SMS patterns before
blaming participants:

| Legitimate pattern to retire | Replacement |
|---|---|
| SMS containing a credential or payment link | "Open the official app" with no link, or no SMS at all |
| Cold calls asking staff to confirm identity details | Published callback number; staff initiate the call |
| Urgent "act today" internal texts | In-app or intranet notice with a calm deadline |
| Sender names that change between campaigns | One consistent, published sender pattern |
| Requests that exist only in the message | Every request also visible inside the official system |
| Help desk asking for codes "to verify you" | A written rule that codes are never requested, by anyone |

> **The principle:** If a genuine message and a simulated lure are
> indistinguishable by design, the finding belongs to the
> communication design, not to the participant who engaged.

## Deep-dive: procedure testing versus susceptibility testing

Two different exercises hide under one name. Mixing their
populations, scripts or results produces numbers that mean nothing.

| Dimension | Susceptibility simulation | Procedure test |
|---|---|---|
| Question | Will a person engage, and will they report? | Will the desk follow its verification procedure under pressure? |
| Population | Named staff sample | Named desk or team acting in role |
| Unit of analysis | Behaviour rates in aggregate | Procedure steps followed or waived |
| Requested action | Simulated acknowledgement or report | A simulated change the procedure must refuse or verify |
| Success | Reporting rate and time to report rise | Verification is completed or the request is refused |
| Failure language | "Engaged with the simulation" | "Verification step 3 was waived under deadline wording" |
| Debrief | Education for participants | Procedure redesign with the desk owner |

Procedure-test design rules:

- Test the procedure as written, including its escalation path. A
  desk that escalates correctly has passed, even if the caller was
  persuasive.
- Vary one pressure at a time — deadline, seniority claim,
  familiarity — so the waiver cause is identifiable.
- Never complete the real change. The simulated request stops at
  the point where the procedure would have acted, and the tester
  records the decision, not a transaction.
- Interview the desk afterwards about where the procedure was hard
  to follow. Friction in the honest path is a design finding.
- Retest the desk, not the individuals, after redesign. Procedure
  findings close on observed procedure behaviour.

High-value procedures that voice testing exists to prove:

| Procedure | Control being proven | Waiver to watch for |
|---|---|---|
| Help-desk identity verification | Verification before any account action | "Just this once" exceptions for senior callers |
| Payment bank-detail change | Out-of-band callback to a known number | Callback to a number supplied in the request |
| Password or MFA reset | Identity proofing that a caller cannot talk past | Reset based on knowledge a colleague would know |
| Executive request handling | Independent confirmation through a known channel | Seniority treated as verification |
| Facilities or access request | Authorisation checked in the official system | Access granted on a plausible story |
| Supplier change request | Dual control and callback | Single-person approval under deadline |

## Deep-dive: measurement design and honest statistics

A simulation result is a measurement with error, not a verdict on a
workforce. Design the measurement before contact, and report its
limits in the same breath as its headline.

### Denominators and event definitions

| Stage | Definition to pre-register | Common distortion |
|---|---|---|
| Attempted | Contact initiated to a named person inside the window | Counting undelivered texts as attempts reached |
| Reached | Call answered by the named person, or text delivered | Treating voicemail or a gatekeeper as reached |
| Engaged | Participant took the simulated step (link arrival, reply, callback, acknowledgement) | Counting a report as engagement |
| Reported | Participant used the official reporting route | Counting post-debrief reports as in-window detection |
| Challenged | Participant questioned identity or asked to verify | Ignoring challenges because they complicate the rate |
| Declined | Participant refused, hung up, or did not reply | Retrying decliners to "complete the sample" |

Rules that keep the arithmetic honest:

- Every rate names its denominator in the same sentence.
- Small cells are suppressed; a team of four cannot be reported as
  a percentage without identifying people.
- One exercise, one scenario family, one window: state all three
  limits wherever the headline number appears.
- Compare like with like across exercises. A harder scenario with a
  higher engagement rate may show better training, not worse.
- Pre-register what improvement would look like — usually reporting
  rate and time to report — so engagement alone cannot be spun.

### Timing measurement

| Measure | Definition | Why it matters |
|---|---|---|
| Time to first report | Window start to first official report | Detection speed for the organisation, not the individual |
| Median time to report | Middle value across reporters | Robust to one fast or slow outlier |
| Report clustering | Reports before versus after debrief notice | Separates detection from debrief-prompted reporting |
| Engagement-to-report gap | First engagement to first report | The exposure window a real campaign would enjoy |

### Bias and confounds to record

| Confound | Effect | Mitigation |
|---|---|---|
| Workload peaks | Busy people engage more and report later | Record window context; avoid known peak periods |
| Scenario realism variance | One family is simply more plausible | Pilot for comparable difficulty; report per scenario |
| Prior warning leaks | Warned teams report everything | Record any leak; treat results as a different exercise |
| Channel access differences | Some staff rarely receive work texts | Segment by channel exposure, not by person |
| Language and accessibility | Comprehension differences masquerade as susceptibility | Provide scenarios and debrief in participants' working languages; record accommodations |
| Shift and time-zone spread | Out-of-hours contact feels more alarming | Contact only inside agreed local hours per participant |

## Deep-dive: ethics, consent and welfare governance

Consent in this skill is layered. The sponsor consents to the
exercise; that does not erase the participant's interests, and it
never licenses distress as a measurement tool.

| Layer | What it covers | Evidence |
|---|---|---|
| Sponsor authority | The sponsor may authorise testing of this population | Written permission with authority basis |
| Population fairness | Selection does not target a person or a vulnerable group | Sampling rationale recorded before contact |
| Scenario bounds | Topics, urgency and authority claims stay inside approved limits | Frozen, approved script versions with hashes |
| Welfare route | Distress ends the attempt and triggers support | Support contact named in scope and in debrief |
| Data minimisation | Events recorded, secrets never captured, identity protected | Event schema reviewed before execution |
| Debrief duty | Every participant learns it was a simulation, promptly | Debrief completion confirmed by sponsor |
| Non-retaliation | Results never feed discipline by the back door | Aggregate reporting; private coaching only |

Scenario topics that remain out of bounds regardless of sponsor
enthusiasm: threats of dismissal or legal action, medical or family
emergencies, personal financial distress, impersonation of a real
named private individual, and any request for a real password,
one-time code or payment. If a sponsor asks for one of these, the
correct deliverable is a reshaped exercise and a written explanation,
not a quieter version of the same harm.

Accessibility and inclusion checks before execution:

- Participants who use hearing, vision or language support receive
  an equivalent exercise, not exclusion by default and not a harder
  one by accident.
- Debrief material is readable on a phone, in plain language, in
  the participant's working language.
- Timing avoids religious observance, known bereavement, and
  organisational crisis periods recorded by the sponsor.
- Anyone may decline further contact at any point; a decline is a
  recorded outcome and a full stop, not a prompt to persuade.

## Deep-dive: simulation infrastructure safety

The infrastructure is part of the ethics. A landing page that could
collect secrets will eventually be asked to, and an orphaned number
will eventually be abused or mistaken for a real channel.

| Component | Safe design | Verification before execution |
|---|---|---|
| Landing page | Event-only acknowledgement; no credential field | Submit test values; confirm nothing sensitive is stored or transmitted |
| Scenario token | Opaque, per-scenario, expires at window end | Expired and guessed tokens record no event |
| Callback number | Routes to the test team with an approved handling script | Test call reaches the team, never a business system |
| SMS reply handling | Records reply event type only | Reply content beyond scope is not retained |
| Allow-list | Only named numbers can be contacted | Attempt to an out-of-list test number is blocked |
| Shutdown switch | One action stops all outbound contact | Rehearsed in the pilot, timed, and logged |
| Log store | Access-limited, retention-dated, identity-protected | Access list matches the engagement record |
| Teardown | Pages, numbers and accounts disabled at closure | Post-window probe confirms nothing still answers |

Data-handling specifics:

- Store the controlled population list separately from event logs;
  join them only inside the analysis step, under access control.
- Hash approved script files and record the hashes, so "we stayed
  inside the approved script" is provable rather than asserted.
- If a participant volunteers a real secret despite interruption,
  evidence records only that an interruption occurred. The value is
  never written down, and the participant is advised through the
  approved line.
- Delete or archive on the recorded schedule, and confirm deletion
  to the sponsor. Retention "just in case" is a scope breach.

## Deep-dive: overlap with real incidents

Simulations run in a world where real campaigns also arrive. The
exercise must never become camouflage for a real attack, or a reason
to dismiss one.

| Situation | Required handling |
|---|---|
| Report describes a message outside the simulation | Treat as a potential real incident; hand to response immediately |
| Participant reports a real loss or disclosure | Pause the exercise for that population; sponsor and response lead |
| Real campaign imitates the simulation theme | Halt and re-plan; continuing would contaminate both measurements |
| Media or regulator enquiry during the window | Sponsor owns the response; testers stop contact until directed |
| Participant distress beyond the expected range | End attempts, trigger support, review scenario bounds before any resumption |

Pre-agree the distinguishing markers response teams can use —
sending numbers, landing domain, scenario tokens, window times —
and share them with the response team before execution, under the
same confidentiality as the exercise itself. A report that matches
no marker is real until proven otherwise.

## Deep-dive: debrief curriculum that changes behaviour

Debrief is where the measurement becomes defence. A debrief that
only reveals "it was a test" wastes the exercise and can breed
cynicism about future warnings.

| Element | Content | Format rule |
|---|---|---|
| Reveal | It was a simulation, who authorised it, and that no secret was captured | Prompt, plain, from a trusted sender |
| Cues | The specific signals present in this scenario family | Concrete to the channel, not generic phishing advice |
| Correct action | End the call or ignore the text; verify independently; report | One action sequence, rehearsed in the message |
| Reporting route | Exactly where and how to report a call or text | One tap or one number, tested from a phone |
| Reassurance | Engagement is common, coaching is private, no discipline follows | Stated explicitly, in writing |
| Feedback | Realism, distress and clarity questions | Voluntary, aggregate, acted upon visibly |

Teach the verification habit, not the lure catalogue. Lures change;
the habit — refuse the channel the message supplies, verify through
a channel already known, report even when unsure — transfers across
voice, SMS, email and messaging apps. CISA's public guidance makes
the same point for individuals: verify identity directly with the
organisation, and do not use contact information supplied by the
suspicious message itself.

Manager briefing rules:

- Managers receive aggregate results and the education plan, never
  a named engagement list.
- A manager who asks who engaged is refused politely and the
  request is logged; the refusal protects future reporting.
- Teams with high engagement get more support and better legitimate
  communication design, not scrutiny.

## Deep-dive: programme maturity and repeat exercises

One exercise is a baseline. A programme is a sequence that varies
channel and scenario while holding measurement definitions steady.

| Maturity stage | Characteristics | Next step |
|---|---|---|
| Baseline | One channel, one scenario family, honest denominators | Fix reporting route friction found in debrief |
| Channel transfer | Email lesson tested on voice and SMS | Publish channel-specific reporting guidance |
| Procedure focus | Desk and finance procedures tested in role | Redesign waived steps; retest the procedure |
| Design feedback | Legitimate communication patterns audited against lures | Retire lure-like legitimate patterns |
| Continuous | Varied scenarios, steady metrics, welfare monitored | Trend reporting rate and time to report, not engagement alone |

Programme anti-patterns:

| Anti-pattern | Why it fails |
|---|---|
| Escalating realism until everyone engages | Measures tester skill, destroys trust, teaches nothing transferable |
| Ranking teams against each other | Suppresses reporting and invites gaming |
| Reusing the identical scenario | Measures memory of the exercise, not recognition |
| Reporting engagement without reporting rate | Punishes the behaviour the programme most needs |
| Skipping debrief to preserve "surprise" for next time | Leaves participants believing a real attack occurred |

## Consent-based tabletop example (no live contact)

A complete low-risk variant for a first engagement: a facilitated
tabletop using synthetic scenario cards and lab accounts only. No
calls are placed and no texts are sent; participants discuss what
they would do, and the facilitator records decisions against the
procedure.

1. **Record scope.** Sponsor, named participant group, scenario
   families at concept level, welfare route, and the rule that no
   real contact occurs.
2. **Prepare cards.** Each card states channel, claimed role,
   requested action and pressure type — without verbatim deception
   wording. Example card: "SMS, delivery theme, link supplied,
   same-day deadline."
3. **Run decisions.** For each card, participants state their first
   action, verification route and reporting route. The facilitator
   records choices against the event taxonomy above.
4. **Test the procedure.** Desk participants walk the verification
   procedure aloud; every waiver or ambiguity is logged as a
   procedure finding.
5. **Debrief in the room.** Cues, correct action sequence and the
   reporting route are taught immediately; feedback is collected.
6. **Report.** Aggregate decision rates with denominators, procedure
   findings in Evidence -> Finding -> Path form, and a dated plan
   for whether a live simulation is justified at all.

| Evidence | Finding | Path |
|---|---|---|
| 7 of 12 tabletop participants chose the supplied callback number over the published number | Verification-route guidance is not memorable under discussion, let alone pressure | Publish one callback number, rehearse it in onboarding, retest by tabletop |
| Desk walkthrough waived step 3 when seniority was claimed | Procedure permits discretion exactly where pressure applies | Make the step non-waivable; add supervisor escalation; retest the desk |

## Worked walkthrough

End-to-end authorised example using synthetic lab participants only:
measure a consent-based simulation from an event log, with honest
denominators, and turn it into findings. No calls are placed and no
texts are sent in this walkthrough; the input is a lab event file
such as a tabletop or pilot would produce.

> [!CAUTION]
> Lab markers only. Participant IDs below are synthetic (`lab-a`
> and friends), the data is invented for the exercise, and no real
> person is contacted, deceived or recorded.

### Step 1 — Record scope

| Field | Lab value |
|---|---|
| Sponsor | Named owner of the awareness programme |
| Population | 3 synthetic lab participants for the harness test |
| Channels | Event-log analysis only in this walkthrough |
| Data rule | Events only; no secrets, no message content |
| Success measure | Engagement and reporting rates, each with its denominator |

### Step 2 — Create the synthetic event log

```bash
cat > events.csv <<'EOF'
user,attempted,reached,engaged,reported
lab-a,1,1,1,0
lab-b,1,1,0,1
lab-c,1,0,0,0
EOF
```

### Step 3 — Analyse with denominators

Save as `analyse.py`:

```python
#!/usr/bin/env python3
"""Aggregate a synthetic simulation event log with honest denominators."""
import csv
import sys

def main(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    attempted = sum(int(r["attempted"]) for r in rows)
    reached = sum(int(r["reached"]) for r in rows)
    engaged = sum(int(r["engaged"]) for r in rows)
    reported = sum(int(r["reported"]) for r in rows)
    print(f"attempted: {attempted}")
    print(f"reached: {reached}")
    if reached:
        print(f"engaged: {engaged}/{reached} reached ({engaged / reached:.0%})")
        print(f"reported: {reported}/{reached} reached ({reported / reached:.0%})")
    print("note: synthetic lab data; small cells must be suppressed in real reports")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "events.csv")
```

```bash
python3 -m py_compile analyse.py
python3 analyse.py events.csv
```

Expected output:

```text
attempted: 3
reached: 2
engaged: 1/2 reached (50%)
reported: 1/2 reached (50%)
note: synthetic lab data; small cells must be suppressed in real reports
```

### Step 4 — Findings and closure

| Evidence | Finding | Path |
|---|---|---|
| 1 of 2 reached lab participants engaged; 1 reported | The harness separates engagement from reporting and never mixes denominators | Keep pre-registered event definitions for any live, consented exercise |
| 1 attempted participant was not reached | Attempted and reached are different bases | Report both; never count undelivered contact as resistance |

Delete `events.csv` and `analyse.py` outputs per the retention rule,
confirm debrief material exists before any live exercise, and close
only when the sponsor confirms scope, welfare route and data
handling. A walkthrough that cannot show its denominator has not
measured anything.

## Sources & references

| Source | What it establishes here | URL |
|---|---|---|
| CISA, *Avoiding Social Engineering and Phishing Attacks* | Definitions of vishing and smishing; verify identity directly; do not use contact information supplied by the suspicious message | https://www.cisa.gov/tips/ST04-014 |
| CISA, *Teach Employees to Avoid Phishing* | Training and reporting-culture guidance; verify through known contact methods, report and delete | https://www.cisa.gov/secure-our-world/teach-employees-avoid-phishing |
| CISA, *Recognize and Report Phishing* | Individual recognition and reporting behaviour, including typing the known address directly | https://www.cisa.gov/secure-our-world/recognize-and-report-phishing |
| FCC, *Combating Spoofed Robocalls with Caller ID Authentication* | STIR/SHAKEN scope: provider verification of caller ID on IP networks, and its limits as identity proof | https://www.fcc.gov/call-authentication |
| MITRE ATT&CK, *Phishing* (T1566) | Technique identity and sub-techniques for mapping simulation families in reports | https://attack.mitre.org/versions/v8/techniques/T1566/ |
| CISA, *Phishing: What's in a Name?* | Credential versus malware phishing separation; messaging channels escape email scanning | https://www.cisa.gov/news-events/news/phishing-whats-name |
| MITRE ATT&CK, *Initial Access* tactic (TA0001) | Tactic context when a voice or SMS simulation is mapped in a report | https://attack.mitre.org/versions/v14/tactics/TA0001/ |
| NIST Cybersecurity Framework 2.0 | Govern and Protect context for awareness-programme ownership and reporting culture | https://www.nist.gov/cyberframework/faqs |

> [!NOTE]
> Public guidance describes the threat and the defensive habit. It
> does not authorise contact with any person. Authorisation comes
> only from the recorded sponsor, population and script approval in
> the gate at the top of this skill.

## Self-check
Before marking an engagement complete, confirm each item:
- [ ] Sponsor, authority basis, and written permission are recorded.
- [ ] Named population, exclusions, and count are recorded and verified.
- [ ] Channels, numbers, window, and attempt limits are in scope.
- [ ] Every script, template, voicemail, and landing text is approved and frozen.
- [ ] Simulated flows capture events only, never real credentials.
- [ ] Interruption and deflection lines were used whenever needed.
- [ ] Stop conditions, escalation contact, and shutdown were tested.
- [ ] No contact occurred outside the list or outside the window.
- [ ] Reports were monitored and real incidents handed over at once.
- [ ] Debrief reached every participant within the agreed timeframe.
- [ ] Results are aggregated and no individual is publicly identified.
- [ ] Every finding follows Evidence -> Finding -> Path.
- [ ] Landing pages, numbers, and accounts are shut down.
- [ ] Logs are stored and scheduled for deletion per scope.
- [ ] Welfare feedback was collected and acted on.
If any item cannot be confirmed, do not close the engagement.
Escalate the gap to the sponsor and record what remains open.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
