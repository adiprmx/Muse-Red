---
name: purple-team-operations
description: Run ATT&CK-mapped purple team exercises jointly with defenders to measure, tune, and retest detection and response end to end.
---

# Purple Team Operations

Collaborative, threat-informed exercises where red emulation and blue detection work in the open to produce measured detection improvement, not a pass/fail verdict.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd> — purple-team-operations

Purple teaming is a function, not a colour and not a single team.
In the Purple Team Exercise Framework (PTEF) associated with Jorge Orchilles
and SCYTHE, the purple team is a virtual team composed of:

| Constituent | Contribution to the exercise |
|---|---|
| Cyber Threat Intelligence (CTI) | Selects adversary, provides TTPs with capability, intent, and opportunity |
| Red team | Builds the adversary emulation plan and executes each procedure |
| Blue team | SOC, hunt team, DFIR, and any MSSP who detect and respond |
| Exercise coordinator | Owns schedule, notes, action items, and the feedback loop |
| Sponsor | Approves scope, budget, risk acceptance, and time out of business-as-usual |

SecurityRisk Advisors' VECTR documentation makes the same point in tooling
terms: the goal is full transparency between offence and defence, training
between team members, and measurable improvement in detection and prevention
success rates over time. VECTR is explicit that activity is tracked over
time with targeted campaigns and iteration, not as a one-off score.

That definition resolves the most common contradiction in the literature:

| Claim A | Claim B | Resolution used in this skill |
|---|---|---|
| Purple team is an event (a 1-5 day exercise) | Purple team is a continuous programme | Both are true at different scales: an exercise is one cycle; a programme is repeated cycles with retest. Never report an event as a programme. |
| Purple team is a dedicated team you hire | Purple team is a virtual team you assemble | PTEF and VECTR both treat it as virtual/functional. A dedicated facilitator helps, but membership is drawn from CTI, red, and blue. |
| Purple team replaces red teaming | Purple team precedes or replays red teaming | SANS guidance (Orchilles and Piazza) recommends purple first to baseline detection, then blind red teaming; purple replay after a blind engagement is also a documented PTEF use. |
| Success is red team objective achieved | Success is detection improved | In purple exercises the measured outcome is blue detection and response per technique. Red success without blue measurement is a red exercise, not a purple one. |

Core properties that distinguish a purple exercise:

| Property | Purple exercise | Blind red team | Penetration test |
|---|---|---|---|
| Blue team forewarning | Full: TTPs table-topped before execution | None by design | Usually none |
| Unit of measurement | Single technique / procedure | Objective / attack path | Vulnerability / finding |
| Feedback timing | Minutes, during execution | At report delivery | At report delivery |
| Fix timing | Same session where safe, then retest | After engagement | After engagement |
| Primary artefact | Per-technique detection record with timestamps | Narrative attack path | Vulnerability report |
| Repeatability | Designed to repeat the same procedure | Path varies by operator | Varies by scope |

The common language is MITRE ATT&CK (Enterprise). Every planned action,
every expected detection, and every result is recorded against an ATT&CK
technique or sub-technique ID. ATT&CK technique pages supply procedure
examples, mitigations, and detection guidance (data sources and analytics
in current ATT&CK releases). MITRE D3FEND can be paired with ATT&CK to
discuss preventive and detective countermeasures for the same technique.

A second contradiction to resolve before planning:

| Metric claim | Problem | Honest form |
|---|---|---|
| 'We cover 80% of ATT&CK' | Denominator is the whole matrix, most of which is irrelevant to the estate | Report coverage over the threat-weighted technique set actually tested, and name the denominator |
| 'Detection rate was 90%' | Mixes prevented, alerted, logged-only, and missed into one number | Report each outcome category separately per technique (see Evidence & reporting) |
| 'MTTD improved 40-60%' (vendor/blog figures) | Unverifiable without the organisation's own baselines | Measure the organisation's own time-to-detect per technique before and after tuning; never import an external percentage as an expected result |

## When to use

| Trigger | Why purple fits |
|---|---|
| New EDR, SIEM, or detection content deployed | Validate that expected telemetry and alerts actually fire per technique |
| Threat intelligence identifies a relevant actor or campaign | Emulate that actor's documented procedures while defenders watch |
| After a blind red team or incident | Replay the exact techniques openly so blue can build detections for them |
| SOC analysts are new or a new MSSP takes over | Train on live techniques with immediate feedback and screen sharing |
| Detection backlog needs prioritisation | Produce evidence-ranked gaps instead of opinion-ranked gaps |
| Control change, merger, or new platform (cloud, identity) | Baseline detection on the new surface before relying on it |
| Regulatory or leadership request for detection evidence | Produce timestamped, per-technique evidence rather than assertions |
| Recurring programme cadence (monthly / quarterly cycles) | Track the same procedures over time and prove improvement or drift |

Do not use a purple exercise when:

| Situation | Better method |
|---|---|---|
| The question is whether an unknown path to an objective exists | Blind red team under separate rules of engagement |
| The question is whether a specific vulnerability is exploitable | Penetration test or focused validation |
| No defender can attend or watch telemetry live | Postpone; execution without blue observation is not purple |
| No telemetry exists at all for the target surface | Fix logging first; an exercise would only prove absence already known |
| Production safety cannot be assured for the procedure | Move to lab / replica, use a micro-emulation, or tabletop only |

Exercise formats, from lowest to highest fidelity:

| Format | What happens | Fidelity | Risk | Best for |
|---|---|---|---|---|
| Tabletop | Red describes each procedure; blue states expected telemetry and response; no execution | Low | None | Scoping, new actors, sensitive techniques, first pass |
| Atomic / unit validation | One procedure at a time (e.g. Atomic Red Team test) with live blue observation | Medium | Low, contained | Detection tuning, regression testing |
| Functional exercise | Chained procedures in kill-chain order on representative hosts, blue responds as if real | High | Medium | Testing handoffs, triage, escalation, and response process |
| Full emulation | Complete actor plan from initial access toward objective, with injects and white-cell control | Highest | Highest in-scope | Mature programmes, ATT&CK Evaluations-style measurement |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** No active step runs until target, scope, and permission
> are recorded in writing and acknowledged by the exercise coordinator, the
> red lead, and the blue lead. The record must contain:

| Field | Required content |
|---|---|
| Authorising authority | Name, role, and organisation of the person who can authorise testing on the systems in scope |
| Exercise identifier | Unique name / ID used in every log, ticket, and report (VECTR Assessment naming follows this pattern) |
| In-scope systems | Hostnames, accounts, cloud subscriptions / projects, networks, and applications explicitly included |
| Out-of-scope systems | Anything explicitly excluded, including third-party and shared services |
| In-scope techniques | ATT&CK technique IDs and the specific procedure variant for each |
| Prohibited actions | e.g. no real data exfiltration, no destructive impact techniques, no targeting of real users without separate approval |
| Time window | Start, end, time zone, and any blackout periods |
| Data handling | What may be collected, where exercise artefacts are stored, retention and deletion |
| Stop conditions | Events that halt execution immediately (see deconfliction below) |
| Emergency contacts | White cell, system owners, and incident response duty contact |

Scope and coordination rules:

- Emulation runs only on systems in the agreed exercise scope.
- The exercise is coordinated with the defending team; in a purple exercise
  that coordination is the point, but any blind inject or replay segment
  must be separately authorised and known to the white cell.
- Deconfliction: the white cell holds the master list of exercise activity
  (source hosts, accounts, time windows, indicators) so that a real incident
  during the exercise is recognised as real, and exercise activity is not
  mistaken for a real incident by staff outside the exercise.
- If a real incident is suspected, exercise execution stops, the white cell
  confirms, and blue pivots to real response. The exercise never competes
  with a live incident.
- Safety rules for live environments:

| Rule | Application |
|---|---|
| No destructive procedures in production | Impact techniques such as T1486 Data Encrypted for Impact are table-topped or run only in an isolated replica |
| No real credential theft from real users | Use planted / exercise accounts and canary credentials where the procedure allows |
| No exfiltration of real data | Exfiltrate only exercise files of known size and content to an exercise-controlled destination |
| Reversible by default | Every procedure lists its cleanup before it runs; cleanup is executed and verified in the same session |
| Rate and blast-radius limits | One host first, then expand; no enterprise-wide execution of a procedure until a single-host run is proven safe |
| Change freeze awareness | Record in-flight changes to EDR/SIEM policy that could confound results |

- Accounts: use dedicated exercise accounts with known privilege, named so
  the SOC and any auditor can distinguish them, and disable or remove them
  at exercise close.
- Third parties: MSSPs, cloud providers, and SaaS owners are notified where
  their service is in scope or may generate abuse alerts.
- Legal and HR boundaries: any social-engineering or phishing procedure
  needs its own explicit approval, target list, and handling rules; it is
  never implied by a general exercise authorisation.

## Workflow

The workflow follows the four PTEF phases — Cyber Threat Intelligence,
Preparation, Exercise Execution, Lessons Learned — expanded into twelve
numbered phases so that measurement and retest are not optional extras.

### Phase 1 — Intake and objectives

1. Record the business question the exercise must answer in one sentence.
2. Identify sponsor, exercise coordinator, red lead, blue lead, CTI lead.
3. Agree success criteria in measurable form (per-technique outcomes,
   time-to-detect, time-to-triage, time-to-contain for functional runs).
4. Complete the authorization gate in Authorization & scope.
5. Decide format: tabletop, atomic, functional, or full emulation.
6. Set the exercise window, communications channel, and white-cell roster.

### Phase 2 — Cyber Threat Intelligence (PTEF phase 1)

1. Select adversaries with capability, intent, and opportunity against the
   organisation, using ATT&CK Groups pages and current CTI reporting.
2. Extract the actor's documented procedures, not just technique names.
   VECTR best practice is explicit: a technique ID alone is not specific
   enough — T1047 Windows Management Instrumentation has many distinct
   procedures, and each needs its own test case.
3. Add techniques from incidents, hunt findings, and detection gaps in the
   previous cycle, even if no named actor uses them.
4. Rank the candidate set by relevance, risk, and testability; cut to a set
   that fits the window at the PTEF exercise-flow pace (present, tabletop,
   emulate, detect, document, tune, repeat — per TTP).
5. Record the source report for every selected procedure.

### Phase 3 — Exercise design

1. Write one test case per procedure with: ATT&CK ID, procedure steps,
   target host class, required privilege, expected telemetry, expected
   detection, safety notes, and cleanup.
2. Sequence test cases: standalone atomics first, chained scenario second.
3. Decide for each case whether blue is told the exact time (tuning mode)
   or only the window (measurement mode). Record the choice; it changes
   what a time-to-detect number means.
4. Build the tracking structure before execution: in VECTR terms, an
   Environment containing an Assessment Group, Campaigns grouped by
   adversary or kill-chain phase, and Test Cases inside each Campaign.
   An equivalent structured tracker is acceptable if it preserves the
   same fields and history.
5. Prepare ATT&CK Navigator layers: a threat layer (actor techniques) and
   a baseline coverage layer (current claimed detections), kept separate.

### Phase 4 — Preparation and tabletop (PTEF phase 2)

1. Verify access: red can execute on target hosts, blue can see EDR, SIEM,
   identity, network, and cloud consoles for those hosts.
2. Verify telemetry prerequisites per technique (see Techniques tables):
   e.g. Sysmon, Windows Event Logs, EDR process telemetry, DNS logs.
3. Run the tabletop for every test case (PTEF exercise flow steps 1-2):
   CTI / coordinator / red presents the adversary and procedure; all
   attendees discuss controls and expectations for that TTP.
4. Blue records, before execution, the detection they expect to fire.
   This pre-commitment is what makes a miss informative.
5. Confirm cleanup, rollback, and stop procedures for each case.
6. Hold the kickoff: scope, schedule, communications, deconfliction, and
   the real-incident stop rule are read back by all leads.

### Phase 5 — Baseline measurement

1. Execute a small baseline set exactly as documented, without tuning.
2. Timestamp every step from a single agreed clock source (UTC recorded,
   local time shown for participants).
3. Record outcome per case in the outcome taxonomy (Evidence & reporting).
4. Do not tune during baseline; tuning during measurement destroys the
   baseline that improvement will be claimed against.

### Phase 6 — Exercise execution loop (PTEF phase 3)

For each test case, run the ten-step PTEF exercise flow:

| Step | Action | Owner |
|---|---|---|
| 1 | Present adversary, TTP, and technical details | CTI / coordinator / red |
| 2 | Tabletop discussion of controls and expectations | All |
| 3 | Emulate the TTP exactly as documented | Red |
| 4 | Detect and respond following normal SOC process | Blue (SOC, hunt, DFIR) |
| 5 | Share screen: alert, logs, or forensic artefacts if the TTP was identified | Blue |
| 6 | Document results: what worked and what did not | Coordinator |
| 7 | Adjust or tune controls to increase visibility, where safe in-session | Blue / detection engineering |
| 8 | Repeat the TTP | Red |
| 9 | Document feedback and action items for lessons learned | Coordinator |
| 10 | Move to the next TTP (return to step 1) | All |

Execution discipline:

- Red announces start and stop of each procedure on the exercise channel
  in measurement mode only as agreed in Phase 3; in tuning mode, red and
  blue work screen-to-screen.
- Red changes nothing about the procedure mid-run without logging the
  variant as a new test case.
- Blue works from normal consoles and processes, not from red's screen,
  when response process is being measured.
- The coordinator timestamps: execution start, first telemetry, first
  alert, analyst acknowledgement, triage decision, containment (if any).

### Phase 7 — Gap diagnosis

Classify every miss before proposing a fix:

| Gap class | Meaning | Typical fix owner |
|---|---|---|
| Telemetry gap | Event never generated (audit policy, agent, or sensor absent) | Platform / endpoint engineering |
| Collection gap | Event generated locally but not forwarded or parsed in the SIEM | SIEM / logging engineering |
| Detection gap | Telemetry present in SIEM/EDR but no analytic matches it | Detection engineering |
| Tuning gap | Analytic exists but threshold, suppression, or scoping prevented the alert | Detection engineering |
| Visibility gap | Alert fired but in a console or queue nobody monitors | SOC operations |
| Process gap | Alert seen but triage, escalation, or response stalled | SOC / IR process owner |
| Prevention gap | Detection worked but a preventive control that should have blocked did not | Control owner |

### Phase 8 — Remediation in-session

1. Apply only reversible, scoped fixes in-session (new or tuned analytic,
   corrected log forwarding for the target hosts, adjusted EDR policy for
   the exercise group).
2. Record the exact change: rule name / ID, query or logic summary, author,
   timestamp, and scope.
3. Anything requiring change control, broad rollout, or new telemetry
   collection becomes a tracked action item, not an in-session change.
4. Note false-positive risk introduced by each new analytic and the data
   that will be used to judge it over the following days.

### Phase 9 — Retest

1. Re-execute the identical procedure (same variant, same host class, same
   privilege) after the fix.
2. Record the retest outcome separately; never overwrite the first result.
   VECTR's model of local test cases as timestamped executions of a
   template exists precisely to preserve this history.
3. If the retest detects, mark the case 'detected on retest' — distinct
   from 'detected on first run'.
4. If the retest still misses, return to Phase 7 with the new evidence.

### Phase 10 — Lessons learned (PTEF phase 4)

1. Hold the wrap-up while memory is fresh; coordinator circulates the
   per-technique record, action items, and owners.
2. Separate lessons into people, process, and technology (the three
   dimensions PTEF exercises are designed to measure).
3. Assign every action item an owner and a date; untracked lessons are
   not lessons.
4. Agree which procedures become regression tests for the continuous
   programme and at what cadence they will re-run.

### Phase 11 — Reporting and coverage update

1. Publish the Evidence -> Finding -> Path report (Evidence & reporting).
2. Update the ATT&CK Navigator coverage layer from measured results only;
   never from claimed or intended detections.
3. Update the detection backlog with gap-classified items ranked by
   threat relevance and risk, not by ease of fixing.
4. Brief leadership on the threat-weighted result and the trend since the
   previous cycle, with denominators stated.

### Phase 12 — Continuous validation programme

1. Schedule the next cycle at design time; a programme is a cadence, not
   a hope. Documented VECTR assessment examples include an 'SOC — Ongoing
   Continuous Purple Team' assessment group alongside dated event groups.
2. Between exercises, re-run a rotating subset of atomic tests after
   relevant changes (EDR policy, SIEM content, log pipeline, identity
   configuration) as regression validation.
3. Feed new CTI into the backlog continuously; a newly reported actor
   procedure enters as a candidate test case, not as an emergency exercise
   unless risk demands it.
4. Track drift: a procedure detected last quarter and missed this quarter
   is a finding in itself and triggers gap diagnosis.

## Techniques

The tables below are the working technique surface for purple exercises.
IDs are MITRE ATT&CK Enterprise. 'Expected telemetry' names the data
sources defenders should check first; it is a starting point, not a
guarantee that a given product emits all of it.

### Initial Access and Execution

| Technique | ID | Example procedure focus | Expected telemetry | Common gap |
|---|---|---|---|---|
| Phishing: Spearphishing Attachment | T1566.001 | Malicious attachment opened on exercise host | Email gateway, endpoint process creation, Office child process | Attachment detonated but no process lineage retained |
| Phishing: Spearphishing Link | T1566.002 | Exercise link to controlled landing page | Email gateway, web proxy, DNS | Click logged, landing and download not correlated |
| Valid Accounts | T1078 | Logon with exercise account from unusual host/time | Authentication logs, identity provider sign-in logs | Successful logon not alerted when context is anomalous |
| Exploit Public-Facing Application | T1190 | Safe probe of in-scope application (lab) | WAF, application logs, web server logs | WAF logs not forwarded to SIEM |
| External Remote Services | T1133 | Logon via exercise remote-access path | VPN / gateway authentication logs | Gateway logs separate from identity analytics |
| User Execution: Malicious File | T1204.002 | User runs exercise file | Process creation, file creation, code signing events | File event present, no analytic on unsigned binary in user folder |
| Command and Scripting Interpreter: PowerShell | T1059.001 | Documented PowerShell procedure variant | PowerShell Script Block Logging (Event ID 4104), process creation | Script block logging disabled by policy |
| Command and Scripting Interpreter: Windows Command Shell | T1059.003 | Documented cmd procedure variant | Process creation (Sysmon Event ID 1 / Security 4688) | Command line not captured (4688 command-line logging off) |
| Command and Scripting Interpreter: Unix Shell | T1059.004 | Documented shell procedure variant | Shell history, auditd / endpoint telemetry | Linux hosts outside EDR coverage |
| Windows Management Instrumentation | T1047 | Remote or local WMI execution variant | WMI activity logs, process creation (WmiPrvSE child) | WMI provider activity not collected |
| System Services: Service Execution | T1569.002 | Exercise service runs payload | Service creation (Security 4697 / System 7045), process creation | Service events collected but never alerted |

### Persistence and Privilege Escalation

| Technique | ID | Example procedure focus | Expected telemetry | Common gap |
|---|---|---|---|---|
| Scheduled Task/Job: Scheduled Task | T1053.005 | schtasks creation with exercise task name | Security 4698, Task Scheduler Operational log, Sysmon | 4698 not enabled or not forwarded |
| Boot or Logon Autostart Execution: Registry Run Keys / Startup Folder | T1547.001 | Run key added for exercise binary | Registry modification (Sysmon Event ID 13), autoruns data | Registry auditing absent on the host class |
| Create or Modify System Process: Windows Service | T1543.003 | New exercise service | System 7045, Security 4697 | Service creation analytic tuned only for known-bad names |
| Account Creation: Local Account | T1136.001 | Create exercise local account | Security 4720 | Local account creation on workstations not monitored |
| Hijack Execution Flow | T1574 | DLL search-order variant in lab | Image loads (Sysmon Event ID 7), file creation | Image-load logging disabled for volume reasons |
| Process Injection | T1055 | Documented injection variant in lab only | Process access (Sysmon Event ID 10), EDR injection telemetry | Telemetry present in EDR, absent in SIEM |
| Valid Accounts (privilege context) | T1078 | Exercise admin account used outside its normal scope | Privileged logon events, PAM logs | Privilege use not distinguished from routine admin work |

### Defence Evasion and Credential Access

| Technique | ID | Example procedure focus | Expected telemetry | Common gap |
|---|---|---|---|---|
| Impair Defences: Disable or Modify Tools | T1562.001 | Attempt to stop / tamper exercise-scoped agent (lab) | EDR tamper alerts, service state change | Tamper protection present but alert routed to unmonitored queue |
| Indicator Removal: Clear Windows Event Logs | T1070.001 | Clear a log on exercise host (lab) | Security 1102, System 104 | Log-clear event itself not alerted |
| Masquerading | T1036 | Exercise binary renamed to a trusted name | Process creation, file hash, signature status | Analytic keys on filename only |
| Obfuscated Files or Information | T1027 | Encoded exercise payload variant | Script block logging, AMSI / EDR telemetry | Only the decoded stage is logged, and it is not collected |
| System Binary Proxy Execution | T1218 | Documented signed-binary proxy variant | Process creation with parent/child anomaly | Signed binaries allow-listed without child-process checks |
| Deobfuscate/Decode Files or Information | T1140 | Decode exercise file on host | Process creation, file creation | No analytic; treated as normal user activity |
| OS Credential Dumping: LSASS Memory | T1003.001 | LSASS access variant in lab with exercise tooling | Process access to LSASS (Sysmon Event ID 10), EDR credential-theft alerts | Sysmon present but LSASS access rule absent |
| Credentials from Password Stores | T1555 | Exercise browser / vault access variant (lab) | File access, process creation, EDR telemetry | File-access auditing not enabled for the store location |
| Brute Force | T1110 | Rate-limited attempts against exercise account only | Authentication failures (Security 4625), identity logs | Threshold set above the tested rate, or failures not aggregated per account |
| Input Capture: Keylogging | T1056.001 | Lab-only variant | EDR behavioural telemetry | Behaviour occurs below logged API surface; prevention expected, not detection |

### Discovery, Lateral Movement, Collection, C2, Exfiltration, Impact

| Technique | ID | Example procedure focus | Expected telemetry | Common gap |
|---|---|---|---|---|
| System Information Discovery | T1082 | Host inventory commands | Process creation with command line | Discovery treated as benign; no baselining |
| System Owner/User Discovery | T1033 | whoami variants (PTEF workshop example uses T1033) | Process creation | As above |
| Account Discovery: Local Account | T1087.001 | net user / equivalent enumeration | Process creation, command line | Enumeration burst not aggregated |
| Account Discovery: Domain Account | T1087.002 | Domain account enumeration variant | Directory service access, process creation | Directory queries not logged at that detail level |
| Permission Groups Discovery | T1069 | Group membership enumeration | Process creation, directory access | As above |
| Remote System Discovery | T1018 | Host / share discovery sweep (scoped) | Network connections, process creation | Sweep rate below network alert threshold |
| File and Directory Discovery | T1083 | Enumeration of exercise folders | Process creation, file access | File-access telemetry too sparse to reconstruct |
| Remote Services: Remote Desktop Protocol | T1021.001 | RDP logon between exercise hosts | Security 4624 (type 10), Terminal Services logs | RDP from workstation-to-workstation not alerted |
| Remote Services: SMB/Windows Admin Shares | T1021.002 | Admin share access between exercise hosts | Security 5140 / 5145, process creation on target | Share access logs not forwarded |
| Lateral Tool Transfer | T1570 | Copy exercise tool between in-scope hosts | File creation, network connection, share access | Transfer seen as ordinary file copy |
| Ingress Tool Transfer | T1105 | Download exercise tool from controlled server | Web proxy, DNS, process creation, file creation | Download logged, execution not correlated |
| Application Layer Protocol: Web Protocols | T1071.001 | Beacon to exercise C2 endpoint | DNS, web proxy, NetFlow, EDR network telemetry | Beacon interval below correlation window |
| Data from Local System | T1005 | Stage exercise files | File access, process creation | Staging folder activity not monitored |
| Exfiltration Over C2 Channel | T1041 | Send exercise file to controlled endpoint | Proxy, DLP, NetFlow byte counts | Volume too small for threshold-based DLP; content not inspected |
| Data Encrypted for Impact | T1486 | Tabletop or isolated replica only | EDR behavioural, file modification rate | Running it in production — a scoping failure, not a detection gap |

### Detection quality scale

Score each executed procedure with a quality judgement, not only yes/no.
The scale below is synthesised from MITRE ATT&CK Evaluations practice,
which categorises detections by analytic quality (telemetry, general,
tactic, technique), adapted for internal exercise use:

| Outcome | Meaning | Counts as detected? |
|---|---|---|
| Prevented | Control blocked the procedure before completion | Yes — prevention, recorded separately |
| Detected — Technique | Alert named or clearly identified the technique | Yes |
| Detected — Tactic | Alert identified the tactic / behaviour class, not the technique | Yes, lower quality |
| Detected — General | Alert fired on anomalous behaviour without tactic context | Yes, lowest alert quality |
| Telemetry only | Event logged and searchable, no alert fired | No — logged only |
| Missed | No usable telemetry and no alert | No |
| Not executed | Procedure could not run (prerequisite, safety, access) | Excluded from denominator, reason recorded |

### Measurement set

| Metric | Definition | Recorded from |
|---|---|---|
| Time to detect (TTD) | First alert time minus execution start time | Coordinator timestamps |
| Time to triage | Analyst acknowledgement / triage decision minus first alert | SOC ticketing / chat record |
| Time to contain | Containment action minus execution start (functional runs) | IR record |
| Detection quality | Outcome category in the table above | Blue evidence (alert ID) |
| False-positive cost | Analyst minutes spent on exercise-adjacent noise during the window | SOC lead estimate, recorded as such |
| Retest delta | Outcome change between first run and retest of the identical procedure | Tracking record history |
| Threat-weighted coverage | Detected procedures divided by executed procedures in the threat-selected set | Exercise record; denominator always stated |

### Emulation-plan construction from CTI

Phase 2 selects procedures; this is how they become a plan that can be
executed twice, by different operators, with comparable results. The
MITRE Center for Threat-Informed Defense Adversary Emulation Library
distinguishes **full emulation plans** — a specific adversary emulated
from initial access toward objective across many tactics — from **micro
emulation plans**, focused compound behaviours seen across adversaries
(for example webshell handling). Choose deliberately: full plans test
chain-level detection and response handoffs; micro plans are the
regression unit that fits a monthly cycle.

Plan anatomy — every plan, full or micro, carries:

| Section | Content rule |
|---|---|
| Intelligence summary | Actor or behaviour, motivation, targeting, and the dated reports each procedure is sourced from; inferences marked as inferences where reporting is silent |
| Scope and exclusions | Techniques deliberately not emulated (destructive, irrelevant to the estate, unsafe in production) with the reason, so absence is a decision rather than an oversight |
| Operations flow | Procedures sequenced in the order the adversary performs them, grouped into phases with an objective per phase; sequence matters because defenders tune on chains, and a detection that only fires when two steps correlate is invisible to atomics run in isolation |
| Procedure detail | Exact variant, tooling or commands, required privilege, target host class, prerequisites and dependencies |
| Detection expectation | Per procedure: telemetry that should exist, analytic that should fire, and the console where blue will look — written before execution, as in Phase 4 |
| Safety and cleanup | Reversal steps, artefacts created, accounts and infrastructure to retire, stop conditions specific to the procedure |
| Variant queue | The second and third ways the same technique is performed in the wild, scheduled as separate test cases so tuning is not overfitted to one variant |

Fidelity decisions to record, because each one changes what a result
proves:

| Decision | Options | What it changes |
|---|---|---|
| Tooling fidelity | Actor's actual tool family vs functional equivalent vs benign marker | Marker proves telemetry and logic paths; it does not prove prevention against the real tool |
| Timing fidelity | Compressed into one session vs actor-realistic dwell and beacon intervals | Correlation windows and threshold analytics behave differently under compression; a miss under compression may be an artefact, and a detect under compression may not survive real pacing |
| Environment fidelity | Production-representative host vs lab replica vs isolated range | Policy, agent version and log forwarding differences move results between environments; record the deltas |
| Operator knowledge | Red follows the plan exactly vs red adapts when a step is blocked | Adaptation tests blue against an adversary; exact-following tests blue against a procedure. Both are valid, never blended in one measurement |

Procedure sourcing discipline: a technique ID copied from a report's
ATT&CK table is a lead, not a procedure. Extract the behaviour (what
was done, to which component, with what observable side effects),
discard vendor tool names where the behaviour is tool-independent, and
where the report lacks the detail to execute, write the gap into the
plan as an explicit assumption with a named variant to try if the first
assumption produces no telemetry.

### Identity and cloud procedure families

The technique tables above are endpoint-heavy because most exercises
start there. Modern intrusions are frequently identity-led, and the
telemetry, gap classes and safety rules differ enough to need their
own procedure set:

| Technique | ID | Example procedure focus | Expected telemetry | Common gap |
|---|---|---|---|---|
| Valid Accounts: Cloud Accounts | T1078.004 | Exercise cloud account signs in from an unusual network or device posture | Identity provider sign-in logs, risk signals, conditional-access evaluation results | Successful sign-in not alerted because only failures are monitored |
| Steal Application Access Token | T1528 | Exercise token replayed from a second host in a lab tenant | Token issuance and use records, session binding signals, sign-in logs with device identifiers | Token use indistinguishable from the original session in available logs |
| Use Alternate Authentication Material: Application Access Token | T1550.001 | Stolen-token variant used against a mailbox or file API | API audit logs, mailbox access records, consent and permission grants | API activity logged in the SaaS console but never forwarded to the SIEM |
| Account Manipulation | T1098 | Exercise account granted an additional role or credential added to a service principal | Directory audit log, role-assignment events, application credential changes | Role changes alerted only for a short list of privileged roles |
| Create Account: Cloud Account | T1136.003 | New exercise account created outside the provisioning workflow | Directory audit log, provisioning system records for correlation | Creation seen, but no analytic compares it against the joiner process |
| Cloud Service Discovery | T1526 | Enumeration of storage, compute and identity resources with exercise credentials | Cloud audit trail read events, API call volume per principal | Read-only discovery below every threshold and unaggregated per principal |
| Transfer Data to Cloud Account | T1537 | Exercise data copied to an external exercise-controlled cloud account | Storage audit logs, sharing and replication configuration changes | Replication or sharing change treated as routine administration |
| Exfiltration to Cloud Storage | T1567.002 | Exercise file uploaded to a controlled external storage service | Proxy and DNS logs, endpoint process and network telemetry, DLP where present | Destination is a reputable cloud domain, so domain-based controls stay silent |

Safety differences from endpoint procedures: identity procedures touch
shared control planes, so scope by tenant, subscription and exercise
principal, and confirm that alerting and any automated response
(account disablement, session revocation) will not lock out real users
sharing the policy. Cleanup means revoking tokens and sessions,
removing role assignments and deleting exercise principals, then
verifying in the audit log that each reversal recorded — a deleted
account with a live refresh token is not cleaned up. Cloud audit
latency is part of the measurement: record event time, ingestion time
and alert time separately, or time-to-detect silently includes the
provider's pipeline delay and the tuning discussion fixes the wrong
stage.

### Measurement honesty with small samples

A purple cycle executes tens of procedures, not thousands. Percentages
from small denominators swing wildly, and reporting them without their
uncertainty manufactures progress and decline alike.

| Trap | Honest practice |
|---|---|
| "Detection improved from 60% to 80%" on ten procedures | Report counts with denominators (6/10 to 8/10) and note that two procedures changing state is within small-sample noise until the regression set repeats it |
| Averaging time-to-detect over detected cases only | A miss is a censored observation, not a zero and not an exclusion: report median TTD for detected cases alongside the miss count, or the average improves precisely when detection gets worse |
| Baseline and retest treated as independent samples | They are paired executions of the same procedure; the retest delta is the finding, not a second vote in a pooled rate |
| Clock disagreement between red host, SIEM and coordinator | Synchronise to one time source before execution and record offsets; a 90-second skew invents or erases most TTD claims at atomic scale |
| Ingestion latency folded into analyst performance | Decompose TTD into execution-to-telemetry, telemetry-to-alert and alert-to-acknowledgement; each segment has a different owner |
| Cherry-picked denominator | Procedures not executed stay listed with reasons; quietly dropping failed-to-run cases inflates every rate |

Where a rate must be communicated, attach a Wilson score interval,
which behaves sensibly at small counts and at 0% or 100% where the
normal approximation collapses:

```python
#!/usr/bin/env python3
"""Wilson score interval for a detection rate from small samples."""
import math

def wilson(detected: int, executed: int, z: float = 1.96) -> tuple[float, float]:
    if executed == 0:
        raise ValueError("no executed procedures: a rate is undefined")
    if not 0 <= detected <= executed:
        raise ValueError("detected must lie between 0 and executed")
    p = detected / executed
    denom = 1 + z * z / executed
    centre = (p + z * z / (2 * executed)) / denom
    margin = z * math.sqrt(p * (1 - p) / executed
                           + z * z / (4 * executed * executed)) / denom
    return max(0.0, centre - margin), min(1.0, centre + margin)

for detected, executed in [(6, 10), (8, 10), (40, 50), (0, 12), (12, 12)]:
    low, high = wilson(detected, executed)
    print(f"{detected}/{executed} = {detected / executed:.0%} "
          f"(95% Wilson interval {low:.0%}-{high:.0%})")
```

Read the output as the discipline it teaches: 6/10 and 8/10 intervals
overlap heavily, so one cycle does not prove improvement; 40/50 at the
same headline rate is a far stronger claim. The interval never replaces
the per-procedure record — it stops leadership arithmetic from
outrunning the evidence.

### Replay and closure purple teaming (TIBER-EU pattern)

Purple work also has a regulated form. In the ECB's TIBER-EU framework
(January 2025, aligned with threat-led penetration testing under DORA),
a covert red team test against live production is followed by a closure
phase containing replay and purple teaming, and the accompanying Purple
Teaming Guidance distinguishes two variants that must never be confused:

| Variant | When | Rules that protect the measurement |
|---|---|---|
| Limited purple teaming | During active testing, as a last resort when the test cannot otherwise continue safely or meaningfully, proposed by the control team and agreed with the test manager | Scope is narrow and specific; the blue team learns only what the unblocking requires, so the remaining covert measurement stays valid |
| Closure purple teaming | After active testing, as a fixed element: red and blue reconstruct selected aspects together, theoretically or practically | Blue is fully aware and cooperates; the goal is learning and remediation design, not a second covert score |

Replay protocol that transfers to any post-incident or post-red-team
purple session:

1. Red presents the chain step by step with timestamps and artefacts;
   blue independently retrieves what their telemetry and tickets show
   for each step before being told the outcome.
2. Each step is classified with the Phase 7 gap taxonomy; steps blue
   detected are recorded with the same care as misses, because they
   identify which analytics to protect during tuning.
3. Candidate fixes are drafted in-session but promoted through normal
   change control; closure enthusiasm is not a deployment pipeline.
4. Selected procedures are re-executed practically where safe, turning
   replay findings into measured retests rather than workshop opinion.
5. Root causes are recorded separately from gaps: "no analytic" is a
   gap; "analytic backlog prioritised by rule count, not threat" is a
   cause, and only causes have owners who can prevent recurrence.

The contamination rule generalises beyond TIBER-EU: once blue has seen
a procedure in replay, that procedure can never again measure covert
detection for that team. It moves to the regression set, and covert
measurement requires a new variant or a new chain.

## Tooling

| Tool / platform | Documented role in purple operations | Notes |
|---|---|---|
| MITRE ATT&CK and ATT&CK Navigator | Common language; Navigator layers (JSON) visualise threat, coverage, and gap views with scores and comments per technique | Keep threat and coverage layers separate; pin the ATT&CK version in the layer |
| VECTR (SecurityRisk Advisors) | Open-source tracking for assessments, campaigns, and test cases; records outcomes, timestamps, and detection results over time; heat-map reporting | Data model: Environment > Assessment Group > Campaign > Test Case; test cases map to ATT&CK procedures via templates |
| Atomic Red Team / Invoke-AtomicRedTeam (Red Canary) | Library of small ATT&CK-mapped tests; PowerShell module runs a selected test, shows details, checks prerequisites, and runs cleanup | The unit-test engine for Phase 6 atomics; always review the test YAML before execution |
| MITRE CALDERA | Automated adversary emulation: agents (Sandcat, Manx, Ragdoll), abilities, adversary profiles, planners, and operations | For chained / automated segments; see the companion emulation skill for operating detail |
| SCYTHE | Commercial adversary emulation platform associated with PTEF; used in published PTEF exercises for CTI, red, and exercise roles | Optional; the framework does not require it |
| MITRE CTID Adversary Emulation Library | Published full and micro emulation plans (e.g. APT29, FIN6, FIN7, menuPass, Sandworm, Turla) built from public reporting | Source of ready-made, sourced procedures for Phase 2 |
| Sigma | Vendor-neutral detection rule format | A portable way to record the analytic created or tuned in Phase 8 |
| Sysmon (Microsoft Sysinternals) | Windows endpoint telemetry: process creation (1), image load (7), process access (10), registry (13), DNS query (22), and others | Configuration determines what exists to detect; record the config in the exercise record |
| SIEM / EDR consoles (organisation's own) | Blue team's live detection surface during execution | Blue works from these, not from red's screen, when process is measured |
| Terminal / shell on this workstation | File handling for exercise records, Navigator layer JSON, and result exports; text search over logs and reports | Keep exercise artefacts in the exercise record, named with the exercise ID |

Tooling rules:

- No tool output is a detection result until a human correlates it with
  the blue-side evidence (alert ID, log query, timestamp).
- Record tool versions and configurations that affect results (EDR policy,
  Sysmon config, SIEM content pack) in the exercise record.
- CALDERA and Atomic tooling run only against in-scope agent groups and
  hosts named in the authorization record.

## Evidence & reporting

Use the Evidence -> Finding -> Path structure for every reported item.

### Evidence (per test case)

| Field | Content |
|---|---|
| Exercise / assessment ID | Tracker identifier |
| Test case | Procedure name (specific, per VECTR naming practice: what was done, with what, e.g. 'Manually call schtasks.exe to create a Scheduled Task', not 'Create a Scheduled Task') |
| ATT&CK ID | Technique / sub-technique |
| Source | CTI report or plan the procedure was taken from |
| Target | Host, account, privilege, platform |
| Execution record | Exact commands / tool and test number, start and stop timestamps (UTC) |
| Red outcome | Succeeded, partially succeeded, failed, not executed (with reason) |
| Blue evidence | Alert name and ID, log query and result, console screenshot reference, analyst name |
| Timestamps | Telemetry, alert, acknowledgement, triage, containment |
| Outcome category | Prevented / Technique / Tactic / General / Telemetry only / Missed |
| Gap class | From Phase 7 taxonomy, if not detected |
| Fix applied | Analytic or configuration change, with ID and timestamp, or 'none in-session' |
| Retest | Timestamp, procedure variant confirmation, outcome category |
| Cleanup | Cleanup executed and verified, artefacts removed |

### Finding (per gap or strength)

- Title: technique ID + gap class + affected host class.
- Evidence summary: link to the per-case records that support it (one
  execution is an observation; repeated executions are a finding).
- Impact: what an adversary gains if this gap is used in a real chain
  (state the chain position: e.g. undetected LSASS access enables lateral
  movement with harvested credentials).
- Affected scope: host classes, platforms, or business units where the
  same gap plausibly applies, marked as inferred until tested there.

### Path (remediation and programme path)

- Fix: the specific analytic, telemetry, or process change, with owner.
- Retest plan: the identical procedure, the host class, and the date.
- Regression plan: whether this procedure joins the continuous set and
  at what cadence.
- Residual risk: what remains undetected even after the fix (e.g. a
  variant procedure not yet tested).

### Exercise report outline

1. Executive summary: question asked, threat emulated, headline outcomes
   with denominators, trend since previous cycle.
2. Scope and authorization summary.
3. Adversary and procedure selection, with CTI sources.
4. Per-technique results table (outcome category, TTD, gap class, retest).
5. Navigator coverage layer (updated from measured results).
6. Findings (Evidence -> Finding -> Path).
7. Action items with owners and dates.
8. Procedures added to the continuous regression set.
9. Appendix: full per-case evidence records.

Reporting honesty rules:

- Never aggregate prevented, detected, and logged-only into one number.
- Never claim coverage for a technique that was not executed.
- A variant that was not tested is 'untested', not 'covered by' the
  variant that was.
- Screenshots and log excerpts are evidence; retyped summaries are not.

## Defence notes

- Purple exercises are themselves a defensive control: they convert
  assumed detections into tested detections and keep them tested.
- Prioritise telemetry before analytics: most misses diagnosed in
  exercises are telemetry or collection gaps, and no rule can fire on
  data that never arrives. (Diagnosis order in Phase 7 follows this.)
- Pair ATT&CK with D3FEND countermeasures when discussing prevention,
  so a detection gap and a prevention option are considered together.
- Detection quality matters as much as detection presence: a technique-
  level alert shortens triage; a general anomaly alert may sit in queue.
  Track quality per technique, as ATT&CK Evaluations does.
- Tune for the variant, then test a second variant: an analytic written
  to the exact exercise string (task name, file name) will pass the retest
  and fail the adversary. Coordinators should watch for overfitting and
  schedule a variant retest.
- Protect the exercise record: it is a map of what the organisation
  cannot detect. Store it with the access controls of a sensitive
  security assessment, and share the Navigator gap layer on a need-to-
  know basis.
- Keep blue psychological safety: the exercise measures systems and
  processes, not individuals. Publishing per-analyst league tables
  destroys the transparency the method depends on.

## Common mistakes

| Mistake | Why it fails | Correct practice |
|---|---|---|
| Running red activity without blue in the room | No live feedback, no tuning, no retest — it is a red exercise with extra cost | Blue observes every execution; that is the definition of the format |
| Selecting techniques by matrix completeness | Wastes the window on irrelevant techniques | Select by CTI: capability, intent, opportunity, plus known gaps |
| Naming test cases by technique only | T1047 has many procedures; results become untrackable over time (VECTR best practice) | One test case per specific procedure, named for the exact procedure |
| Tuning during baseline | Destroys the comparison that proves improvement | Baseline first, tune in the loop, keep both results |
| Overwriting the first result with the retest result | Hides whether detection worked before help was given | Preserve timestamped executions; report first run and retest separately |
| Counting logged-only as detected | Inflates coverage; nobody was alerted | Use the outcome taxonomy; telemetry only is its own category |
| Reporting '% of ATT&CK covered' | Meaningless denominator | Report over the executed, threat-selected set with the denominator stated |
| Writing the analytic to the exercise artefact names | Overfitted detection passes retest, fails reality | Detect the behaviour class; schedule a variant retest |
| No cleanup verification | Exercise artefacts become real persistence and real alerts later | Cleanup is a recorded field per case, verified before close |
| No deconfliction list | Real incident confused with exercise, or exercise escalated as a real incident | White cell holds source hosts, accounts, windows, and indicators |
| Skipping lessons learned | Same gaps recur next cycle with no owners | PTEF phase 4 is mandatory; every action item gets an owner and date |
| Treating one exercise as a programme | Gains decay as content and estate drift | Cadence, regression set, and drift tracking (Phase 12) |

### Roles in detail (supplement to Overview and Workflow)

| Role | Before exercise | During exercise | After exercise |
|---|---|---|---|
| Exercise coordinator | Owns plan, schedule, tracker structure | Timestamps, minutes, deconfliction, stop decisions | Lessons learned, action items, report assembly |
| CTI analyst | Actor selection, procedure sourcing | Presents each TTP, answers actor-behaviour questions | Updates threat layer, feeds new procedures to backlog |
| Red lead | Builds emulation plan, vets procedures and cleanup | Executes or supervises execution, logs variants | Confirms cleanup, contributes red evidence |
| Blue lead / SOC lead | Pre-commits expected detections, verifies console access | Directs detection and response, shares evidence screens | Owns detection fixes and retest readiness |
| Detection engineer | Reviews expected analytics, prepares draft tuning | Applies scoped in-session tuning | Hardens analytics, monitors false positives |
| DFIR / hunt analyst | Prepares forensic queries for target hosts | Hunts for the TTP when no alert fires, gathers artefacts | Documents forensic visibility gaps |
| White cell | Holds authorisation, scope, and deconfliction list | Watches for real-incident collision, enforces stop rules | Closes exercise, archives deconfliction record |
| System owner | Approves hosts and windows | Available for safety decisions | Accepts residual artefacts or confirms removal |
| Sponsor | Approves scope, budget, risk | Receives escalation only on stop events | Receives report, owns resourcing of fixes |

### Cadence patterns for a continuous programme

| Cadence | Content | Purpose |
|---|---|---|
| Weekly (automated subset) | Small rotating set of atomic tests on representative hosts | Drift detection after content or policy change |
| Monthly (focused cycle) | One tactic or one actor's procedures, full purple loop | Deep tuning on a theme |
| Quarterly (full exercise) | Chained actor emulation, functional response measurement | Trend measurement, leadership reporting |
| Event-driven | Procedures from a new incident, advisory, or red team replay | Close a known, current gap |
| Change-driven | Retest of affected procedures after EDR, SIEM, identity, or logging change | Regression assurance |

## Worked walkthrough

One complete purple cycle on a single procedure, in a lab tenant with
one Windows workstation, one SOC analyst watching the real SIEM/EDR
consoles, and a coordinator holding the clock. The procedure is
T1053.005 Scheduled Task: create a one-time task that writes a benign
marker file, observe detection, tune, retest the identical procedure,
then clean up. No persistence survives the exercise and no real user
account is used; the exercise account is `LAB\purple.tester`.

**Pre-commitment (before execution).** Blue records the expected
telemetry: Security 4698 (scheduled task created) and/or Sysmon
process creation for `schtasks.exe`, and the analytic expected to
fire. Red records the exact command. The coordinator records the
outcome taxonomy and the denominator: one procedure, executed twice
(baseline and retest), reported separately.

```powershell
# --- Red: baseline execution (lab workstation, exercise account) ---
$MarkerDir = 'C:\LabPurple'
New-Item -ItemType Directory -Force -Path $MarkerDir | Out-Null
schtasks.exe /Create /TN 'LabPurpleMarker' `
  /TR 'cmd.exe /c echo purple-marker > C:\LabPurple\marker.txt' `
  /SC ONCE /ST 23:59 /F
schtasks.exe /Query /TN 'LabPurpleMarker' /V /FO LIST
```

The task is scheduled for 23:59 and is never run by the scheduler
during the exercise; creation is the procedure under test, not
execution of the payload. That keeps the proof at detection of task
creation, which is the gap class being measured.

**Blue observation.** The analyst searches the SIEM for the exercise
window, in this order, and records the first hit at each level:
telemetry present? alert fired? alert named the technique, the
tactic, or only an anomaly? If 4698 is absent, the gap is telemetry
or collection; if present with no alert, the gap is detection; if the
alert fired into an unmonitored queue, the gap is visibility. The
classification is written before any tuning is discussed.

**In-session tuning.** Suppose the diagnosis is a detection gap:
4698 events arrive, no analytic matches task creation by a standard
user outside the approved software-deployment account. Detection
engineering drafts the analytic in Sigma form so it is portable and
reviewable, then implements it in the SIEM's native language:

```yaml
title: Scheduled Task Created By Non-Deployment Account (Lab Purple)
id: 8f2c1a44-0000-4000-8000-000000000001
status: test
logsource:
  product: windows
  service: security
detection:
  selection:
    EventID: 4698
  filter_deployment:
    SubjectUserName: 'svc-software-deploy'
  condition: selection and not filter_deployment
level: medium
tags:
  - attack.persistence
  - attack.t1053.005
```

**Retest — identical procedure.** Red deletes the task, waits for the
coordinator's timestamp, and re-runs the exact creation command.
Nothing about the task name, account, or command line changes; a
variant would be a new test case, not a retest.

```powershell
# --- Cleanup of baseline, then identical retest, then final cleanup ---
schtasks.exe /Delete /TN 'LabPurpleMarker' /F
schtasks.exe /Create /TN 'LabPurpleMarker' `
  /TR 'cmd.exe /c echo purple-marker > C:\LabPurple\marker.txt' `
  /SC ONCE /ST 23:59 /F
schtasks.exe /Query /TN 'LabPurpleMarker' /V /FO LIST
schtasks.exe /Delete /TN 'LabPurpleMarker' /F
Remove-Item -Recurse -Force 'C:\LabPurple'
```

**Scoring.** The coordinator's timestamps are scored by a small
script so time-to-detect is computed, not estimated. Feed it the
recorded UTC times; it refuses to score a retest that overwrote the
baseline because both runs are separate records:

```python
#!/usr/bin/env python3
"""Score one purple test case from coordinator timestamps (UTC ISO)."""
from datetime import datetime

RUNS = [
    # label, execution_start, first_telemetry, first_alert, outcome
    ("baseline", "2026-12-11T10:00:00+00:00", "2026-12-11T10:00:41+00:00",
     None, "telemetry-only"),
    ("retest", "2026-12-11T10:25:00+00:00", "2026-12-11T10:25:38+00:00",
     "2026-12-11T10:26:05+00:00", "detected-technique"),
]

def parse(ts):
    return datetime.fromisoformat(ts) if ts else None

for label, start, telemetry, alert, outcome in RUNS:
    t0 = parse(start)
    ttd = (parse(alert) - t0).total_seconds() if alert else None
    lag = (parse(telemetry) - t0).total_seconds()
    print(f"{label}: outcome={outcome} telemetry_lag={lag:.0f}s "
          f"time_to_detect={ttd if ttd is None else f'{ttd:.0f}s'}")

detected = sum(1 for r in RUNS if r[4].startswith("detected"))
print(f"detected {detected}/{len(RUNS)} executions "
      f"(baseline and retest reported separately, never averaged away)")
```

**Result written up.** Baseline: telemetry-only, gap class =
detection. Fix: Sigma analytic above, implemented as SIEM rule with
its ID recorded. Retest: detected-technique, time-to-detect 65 s.
Cleanup verified: task absent, marker directory removed, exercise
account disabled at exercise close. The procedure joins the monthly
regression set; a second variant (task creation via the Task
Scheduler COM API instead of `schtasks.exe`) is queued as a separate
test case so the analytic is not overfitted to one binary name.

## Self-check

- [ ] Authorization record is complete and signed off before any active step.
- [ ] Every test case names a specific procedure, an ATT&CK ID, and a CTI source.
- [ ] Blue pre-committed expected detections before execution.
- [ ] Baseline was measured before any tuning.
- [ ] Every execution has UTC timestamps for execution, telemetry, alert, and triage.
- [ ] Every miss is classified by gap class before a fix is proposed.
- [ ] Retests used the identical procedure and are recorded separately.
- [ ] Coverage figures state their denominator and separate prevented, detected, and logged-only.
- [ ] Cleanup was executed and verified for every case.
- [ ] The white cell deconfliction list was maintained throughout.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- MITRE ATT&CK Enterprise — technique pages, Groups pages, data sources and detection guidance (attack.mitre.org).
- MITRE ATT&CK Navigator — layer model, scores, comments, and layer JSON (MITRE ATT&CK Navigator project documentation).
- MITRE D3FEND — defensive countermeasures mapped to ATT&CK techniques (d3fend.mitre.org).
- Purple Team Exercise Framework (PTEF) — Jorge Orchilles / SCYTHE: virtual-team definition, four phases (Cyber Threat Intelligence, Preparation, Exercise Execution, Lessons Learned), and the ten-step exercise flow.
- SANS — Jorge Orchilles and Antonio Piazza, 'Building an Internal Red Team? Go Purple First' (2022): purple-first sequencing and PTEF phase summary.
- VECTR Documentation — SecurityRisk Advisors (docs.vectr.io): Important Concepts (Environment, Assessment Groups, Campaigns, Test Cases), Best Practices (procedure specificity, templates, naming, tagging), and the stated goals of transparency and measurable improvement.
- MITRE Center for Threat-Informed Defense, Adversary Emulation Library — full plans (including APT29, FIN6, FIN7, menuPass) and micro emulation plans.
- MITRE ATT&CK Evaluations — detection categorisation practice (telemetry and analytic quality levels) used by MITRE Engenuity evaluations.
- Red Canary, Atomic Red Team and Invoke-AtomicRedTeam documentation — atomic test structure, ShowDetails, CheckPrereqs, and Cleanup behaviour.
- MITRE CALDERA documentation — agents, abilities, adversaries, planners, and operations terminology (caldera.readthedocs.io).
- Microsoft Sysinternals Sysmon documentation — event IDs for process creation, image load, process access, registry, and DNS telemetry.
- Sigma project documentation — generic SIEM rule format for recording analytics created during exercises.
- European Central Bank, TIBER-EU Framework (January 2025) and TIBER-EU Purple Teaming Guidance (January 2025) — limited purple teaming during testing versus closure-phase replay and purple teaming; DORA threat-led penetration testing alignment.

Source credibility ranking used for this skill: official project and
framework documentation (MITRE, CALDERA, Atomic Red Team, VECTR) first;
named practitioner frameworks with published methodology (PTEF, SANS)
second; vendor and blog claims last, and never as the sole source for a
number. Vendor-reported improvement percentages were treated as
unverified marketing claims and were not adopted as expected results.
Outdated-material note: older PTEF slide decks (circa 2020-2021) predate
current ATT&CK sub-technique and detection-guidance structure; the phase
model and exercise flow remain current in later SANS material, while
technique references in those decks must be re-checked against the
current ATT&CK release before use.

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| MITRE ATT&CK® — Enterprise Matrix | https://attack.mitre.org/matrices/enterprise/ | Technique/sub-technique IDs and tactic placement used for every test case |
| MITRE ATT&CK® Navigator | https://mitre-attack.github.io/attack-navigator/ | Layer model for threat vs measured-coverage views; keep the two layers separate |
| MITRE D3FEND™ | https://d3fend.mitre.org/ | Defensive countermeasure pairing for ATT&CK techniques in remediation discussion |
| Purple Team Exercise Framework (PTEF) | https://github.com/scythe-io/purple-team-exercise-framework | Virtual-team definition, phases, exercise flow and maturity model |
| VECTR Documentation | https://docs.vectr.io/ | Environment/Assessment Group/Campaign/Test Case data model and procedure-specific naming |
| SecurityRiskAdvisors/VECTR | https://github.com/SecurityRiskAdvisors/VECTR | Open-source tracker implementation behind the documented data model |
| MITRE Center for Threat-Informed Defense — Adversary Emulation Library | https://github.com/center-for-threat-informed-defense/adversary_emulation_library | Sourced full/micro emulation plans for Phase 2 procedure selection |
| Red Canary — Atomic Red Team | https://github.com/redcanaryco/atomic-red-team | Atomic, ATT&CK-mapped test definitions; review YAML before any execution |
| MITRE CALDERA documentation | https://caldera.readthedocs.io/en/latest/ | Agents, abilities, adversaries, planners and operations terminology |
| Microsoft Sysinternals — Sysmon | https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon | Endpoint event IDs cited for process, image-load, process-access, registry and DNS telemetry |
| SigmaHQ — Sigma | https://github.com/SigmaHQ/sigma | Vendor-neutral detection-rule format for recording analytics tuned in-session |
| MITRE Engenuity — ATT&CK Evaluations | https://attackevals.mitre-engenuity.org/ | Detection-quality categorisation adapted in the outcome scale |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

purple-team-operations - cadence, coverage matrix, and the gap list.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/purple_ops.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py purple-ops --help
```

Sinopsis: `usage: purple_ops [-h] [--inventory INVENTORY] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py purple-ops --inventory 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py purple-ops --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--inventory INVENTORY` | CSV: technique,name,rule |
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
