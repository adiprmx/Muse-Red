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
