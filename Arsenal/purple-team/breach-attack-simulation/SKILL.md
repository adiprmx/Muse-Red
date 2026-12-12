---
name: breach-attack-simulation
description: Running breach and attack simulation (BAS): platform methodology, continuous control validation, and turning simulation results into verified fixes. Use when evaluating or operating a BAS platform or validating controls continuously.
---

# Breach & Attack Simulation

Breach and attack simulation (BAS) runs real attack techniques, safely and
repeatedly, against production controls so an organisation can prove — not
assume — that its prevention and detection stack actually works.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Purpose | Continuously validate that preventive and detective controls fire against real attack techniques, and drive each gap to a verified fix |
| Primary anchor | MITRE ATT&CK — the taxonomy simulation libraries are mapped to and results are reported against |
| Other anchors | Atomic Red Team and MITRE CALDERA (open emulation frameworks), the EICAR anti-malware test file, vendor platform documentation from Picus Security, SafeBreach, AttackIQ, and Cymulate |
| Core tension | Simulations must be realistic enough to mean something, yet safe enough to run against production without becoming the incident they imitate |
| Core discipline | Every verdict is proven against telemetry, every gap is retested after the fix, and no result is reported that the evidence cannot support |

A BAS platform is, at its core, an automation system for a simple question:
if an attacker did this, right now, on this machine, would anything stop
them — and would anyone find out? Vulnerability scanners answer a different
question (what known weaknesses exist). Audits answer another (what does the
configuration claim). BAS answers the behavioural question by executing the
behaviour and watching what the control stack does with it.

The typical platform has three parts. A lightweight agent or sensor is
deployed to endpoints (and sometimes servers) that represent the estate. A
central console schedules simulations, collects results, and correlates them
with security tooling. A content library holds the simulations themselves —
thousands of discrete technique executions in mature commercial libraries,
each mapped to MITRE ATT&CK, updated by the vendor as new threat behaviour
is published. The operator selects techniques, scopes them to agents, runs
them once or on a schedule, and reads per-technique verdicts.

The safety model is what makes this a distinct discipline rather than
repackaged malware. Simulations are engineered to exercise the same control
points real attacks exercise — process creation, script interpretation,
credential-store access patterns, network egress, file encryption behaviour —
without carrying a real payload to a real destination. A ransomware
simulation may create and encrypt its own sacrificial files in a controlled
folder; it does not touch user data. An exfiltration simulation sends
synthetic data to infrastructure controlled by the platform vendor; it does
not move real records. An execution simulation may drop a harmless file
that triggers the same signatures and behavioural analytics as a malicious
one. The EICAR test file is the oldest public example of this idea: a
harmless, standardised file whose only job is to prove an anti-malware
control reacts at all.

BAS sits between several neighbouring disciplines, and confusing them leads
to bad buying decisions and bad programmes.

Manual adversary emulation — frameworks such as Atomic Red Team and MITRE
CALDERA, driven by a skilled operator — executes real techniques too, often
with more depth and adaptability than a packaged simulation. It is
human-driven and point-in-time: the quality depends on the operator, the
run happens when the operator is there, and repetition costs skilled hours.
BAS trades some of that depth for breadth, repeatability, and cadence: the
same technique can be re-run after every fix, every week, on every
representative host, without booking an operator.

Purple-team exercises are collaborative, facilitated sessions where
attackers and defenders work a technique together in the open, tuning
detections live and teaching each other how the other side sees the event.
They produce the deepest learning per technique of any method here. They do
not scale to thousands of techniques or run unattended at 03:00 after a
policy push. BAS and purple teaming are neighbours, not substitutes: BAS
finds and re-checks gaps at scale; purple sessions are where the hardest
gaps get understood and engineered away. A mature programme uses BAS output
to decide which techniques deserve a purple session.

MITRE Engenuity ATT&CK Evaluations are something else again, and the
distinction matters. ATT&CK Evaluations are independent evaluations of
commercial security products, run by MITRE Engenuity against a defined
adversary scenario, with published results. They are not a BAS platform,
not a product an organisation operates, and not a validation of any
specific organisation's deployment. An evaluation result says how a product
performed in that evaluation; a BAS result says how your controls, with
your configuration, on your hosts, performed this week. Citing an ATT&CK
Evaluation as proof your environment is covered is a category error this
skill treats as a reporting defect.

Automated penetration-testing tools overlap at the edges but optimise for a
different outcome. Their centre of gravity is exploitation depth: chaining
weaknesses to demonstrate impact and reach an objective. BAS optimises for
control-validation breadth: many techniques, each judged on whether the
control prevented, detected, logged, or missed it. A pentest tool proving
domain dominance once does not tell you whether Tuesday's EDR policy change
silently broke the detection for a single common technique; a BAS
regression run does.

Vulnerability scanning remains complementary. A scanner finds the unpatched
service and the misconfiguration cheaply and at full-estate scale. It does
not execute behaviour, so it cannot tell you whether the EDR would block
the exploit, whether the egress proxy would stop the callback, or whether
the SOC would ever see an alert. BAS starts where scanning stops: with
behaviour, against controls, producing verdicts.

The honest summary of what BAS is for: controls decay. Policies drift,
agents fall behind, exclusions accumulate, products are retuned, estates
change. A control that was proven once is a historical claim. BAS exists to
make control effectiveness a continuously measured property of the
environment instead of an annual opinion — and to keep measuring after the
fix, which is where most validation efforts quietly stop.

## When to use

- You need to know whether EDR, AV, or endpoint controls actually block or
  detect specific ATT&CK techniques on your real fleet configuration.
- A control has changed — product upgrade, policy push, new exclusions,
  agent rollout — and you need regression evidence that detections survived
  the change.
- A remediation was applied for a known detection gap and you need a
  targeted retest of the same technique to verify the fix before closing it.
- Leadership or an auditor asks for tested control coverage, and you need
  measured results rather than configuration screenshots.
- You are evaluating endpoint, email, web, or network security products in
  your own environment and want repeatable, comparable technique runs
  instead of a vendor demonstration.
- Threat intelligence highlights a technique in active use against your
  sector and you want to know, this week, whether your stack handles it.
- You run purple-team exercises and want data to select which techniques
  deserve scarce facilitated session time.
- You operate a SOC and want to find silent telemetry failures — controls
  that log locally but never deliver an alert to the queue — before a real
  incident finds them for you.
- You need trend data: is control effectiveness improving, flat, or
  decaying across quarters, measured the same way each time?

When BAS is the wrong tool:

- You need to know whether an attacker can reach a specific objective by
  chaining weaknesses creatively. That is an adversary emulation or red
  team engagement; simulations do not improvise chains.
- You need exploitation proof against a specific vulnerability. That is
  penetration testing territory; a simulation verdict is about controls,
  not about whether the target is exploitable.
- You have no authority to execute attack techniques, even simulated ones,
  against the environment. BAS without written authorisation is not
  validation, it is an incident.
- Your basic telemetry pipeline is known-broken and unfixed. BAS will
  rediscover that expensively; fix the pipeline, then validate it.
- You want a compliance checkbox with no intention of fixing what fails.
  BAS produces a list of proven gaps; buying it to ignore it only creates
  documented, unremediated risk.
- The estate in question cannot tolerate any agent or any simulated
  malicious behaviour — some safety-critical and legacy environments are
  legitimately out of bounds, and a production-like replica is the honest
  alternative there.

## Authorization & scope

Simulations execute real attack techniques. The payloads are engineered to
be safe, but the behaviours are deliberately malicious-shaped: they are
supposed to trip the same controls an actual intrusion trips. That makes
authorisation the gate for the entire discipline, not a formality in front
of it.

> [!CAUTION]
> **Authorization gate.** Written authorisation. Before the first agent is deployed, obtain written
> authorisation that names the platform, the technique categories in scope,
> the environments in scope, and the accountable owner. Verbal approval from
> a team lead is not sufficient for a tool whose normal operation is
> "run attacker behaviour on production endpoints."

Defined scope. Scope is expressed in concrete terms:

- Which agents, hosts, and host groups may run simulations.
- Which technique categories may run on each group (a technique appropriate
  for a workstation test group may be excluded from a fragile server class).
- Which environments are in scope — production, production-like, or both —
  and which are explicitly excluded.
- Which integrations the platform may query (SIEM, EDR console) and with
  what level of access.
- Which user accounts, if any, simulations may involve, and the standing
  rule that real user credentials are never harvested or used as payloads.

Safety rules for payloads in production. Record, in the authorisation or
its referenced runbook:

- Only vendor-supplied or reviewed simulations from the platform library
  run in production; custom simulations are proven in a lab first.
- No simulation may exfiltrate real data, harvest real credentials, encrypt
  real files, or contact infrastructure outside the platform's controlled
  destinations.
- Simulations with user-visible effects (blocked-message popups, quarantined
  test files) are listed so the helpdesk can recognise the calls they cause.

Change windows and load. Agree when simulations may run. Continuous low-rate
scheduling is the goal state, but initial library runs, full-estate runs,
and runs against sensitive host classes belong in agreed windows until
their behaviour is understood. Respect business peaks: a validation
programme that degrades the month-end close will lose its authorisation,
deservedly.

Who can halt a run. Name the people and roles who can abort any run
immediately — the BAS operator, the SOC duty lead, and the environment
owner at minimum — and make sure the halt mechanism is tested, not assumed.
A kill switch that has never been exercised is a hope, not a control.

SOC communication model. Decide per run or per programme whether runs are
announced to the SOC in advance or run blind. Announced runs test controls.
Blind runs test the whole pipeline including human triage, and they require
explicit leadership authorisation because they consume real incident
response effort and can trigger real escalation. Record which model each
run used; a verdict from an announced run must never be reported as if it
were blind.

Data handling. Simulation results are a map of exactly where your controls
fail. Classify and store them accordingly: restricted distribution, defined
retention, and no casual export into tickets, chats, or slide decks beyond
what the audience is cleared to see.

Expiry and renewal. Authorisation carries an expiry and a renewal trigger:
scope change, platform change, new technique category, or a fixed review
date, whichever comes first. An expired authorisation means runs stop,
however inconvenient the timing.

## Workflow

```mermaid
flowchart LR
    A["1 · Scope and safety setup"] --> B["2 · Agent deployment"] --> C["3 · Baseline library run"] --> D["4 · Result triage"] --> E["5 · Remediation"] --> F["6 · Retest and verification"] --> G["7 · Continuous scheduling"] --> H["8 · Reporting"]
```

### Phase 0 - Scope and safety setup

Confirm the authorisation from the section above is signed, current, and
matches the intended first run. Translate scope into platform objects:
host groups, technique-category assignments per group, exclusion lists,
and run windows. Agree the verdict scale (defined in the Techniques
section) and the evidence standard — which SIEM and EDR sources will be
consulted to prove each verdict — before any simulation executes, so the
standard cannot drift to fit the results afterwards.

Deliverables: signed authorisation, scope definition, verdict scale,
evidence standard, halt contacts, SOC communication model for the run.

### Phase 1 - Agent deployment

Deploy the platform agent to a small pilot group first: a handful of
representative workstations and, if in scope, one server of each in-scope
class. Apply the allowlisting the platform requires so the agent itself
can operate — the agent must be trusted enough to launch simulations —
and record every allowlist entry and exclusion created, with its reason.
Keep exclusions as narrow as the platform allows: per-agent or per-group,
never a blanket estate-wide trust of simulation behaviour, because a broad
exclusion teaches the control to ignore exactly the behaviours being
tested and quietly invalidates the results.

Verify on each pilot host: agent healthy and reporting, simulations can be
launched, results return to the console, and the host's normal controls
remain fully active against everything except the agent's own operation.

Deliverables: pilot agents live, allowlist and exclusion register,
deployment notes for wider rollout.

### Phase 2 - Baseline library run

Run the platform's baseline set — the broad library of techniques the
vendor or the programme defines as the standard measuring stick — against
the pilot group. Expect the first baseline to be slow, noisy, and full of
surprises; that is its job. Do not tune controls mid-baseline to improve
the numbers: a baseline you intervene in measures your intervention, not
your posture.

Capture, per technique: the verdict, the agent host, the run identifier,
timestamps, and the telemetry references that support the verdict. Freeze
the baseline result set as the comparison point for every later claim of
improvement.

Deliverables: frozen baseline results, per-technique verdict table,
list of telemetry gaps discovered while trying to prove verdicts.

### Phase 3 - Result triage

Work the baseline from most to least dangerous. For each non-prevented
technique, establish which failure occurred:

- Prevention failure: the control saw the behaviour and allowed it, or
  never engaged with it at all.
- Detection failure: the behaviour executed and no usable detection exists.
- Telemetry failure: something detected locally, but the event never
  reached the SIEM or the alert queue — a pipeline defect, not a content
  defect.
- Process failure: an alert reached the queue but was closed, misrouted,
  or timed out without action (only measurable on blind runs).

Assign each gap an owner — detection engineering, control platform team,
SOC operations, or infrastructure — and a severity grounded in how common
the technique is in the real threat picture and how exposed the affected
hosts are. Resist scoring everything critical; triage that cannot rank
cannot prioritise.

Deliverables: triaged gap list with owners, failure class, and severity.

### Phase 4 - Remediation

Fix gaps at the layer that actually failed. A prevention failure may need
a policy change or a product capability enabling. A detection failure needs
detection engineering: new or tuned analytic logic in the EDR, SIEM, or
both. A telemetry failure needs pipeline work: forwarding, parsing, or
routing. A process failure needs queue and escalation changes, not more
detection content.

Every remediation is recorded against the technique and the original run
that exposed it, so Phase 5 can retest exactly what failed. Where a gap is
accepted rather than fixed, record the acceptance, the approver, and the
review date — an accepted gap is a decision; an unrecorded one is a
surprise waiting for an incident to reveal it.

Deliverables: remediation records linked to techniques and runs,
risk acceptances where applicable.

### Phase 5 - Retest and verification

Re-run the specific techniques that failed, on the same host classes, after
the fix is deployed. The retest verdict — proven the same way as the
original, against telemetry — is the only thing that closes a gap. "The
vendor says the new policy covers it" is not a retest. "We deployed the
rule" is not a retest. The technique ran again and the control prevented
it, or the alert reached the queue, with evidence: that is a retest.

Techniques that still fail return to Phase 4 with the new evidence attached;
the loop is expected, not exceptional. Record time-to-remediate per gap
from first failing run to passing retest — this number, trended, is one of
the most honest health metrics the programme produces.

Deliverables: retest results, closed gaps with evidence, reopened gaps
with new evidence, remediation-time data.

### Phase 6 - Continuous scheduling

Convert the one-off exercise into a programme. Schedule:

- New and updated library content to run soon after the vendor publishes
  it, against the pilot or representative group first.
- A recurring regression set — the techniques that have ever failed, plus
  the core baseline — on a fixed cadence against representative hosts.
- Periodic broader runs across more of the estate, rotating host samples
  so coverage widens over time without running everything everywhere
  every week.

Watch for control drift: verdicts that change without a corresponding
simulation change are signals — a patch cycle, a policy push, an agent
version problem — and each unexplained drift gets investigated, not just
recorded.

Deliverables: run calendar, regression set definition, drift investigation
notes.

### Phase 7 - Reporting

Report tested coverage and verified fixes, not activity. Leadership
reporting states: which technique areas were tested, on what portion of
the estate, with what verdict distribution; which gaps were found, fixed,
and verified by retest; which gaps remain open and who owns them; and how
verdicts trend against the frozen baseline. Raw simulation counts ("we ran
40,000 simulations") are vanity metrics and are excluded from headline
reporting — they measure the platform's stamina, not the organisation's
safety.

Deliverables: periodic programme report, open-gap register, trend view
against baseline.

## Techniques

This section is the working body of the skill: how simulations are built,
what they test, how verdicts are decided, and how results are read without
fooling yourself.

### Platform architecture at concept level

Understanding the architecture matters because most BAS failure modes are
architectural, not content failures.

Agents and sensors. The agent is a lightweight, persistent service on the
endpoint. It receives simulation instructions from the console, executes
the technique locally, observes the immediate outcome (blocked, allowed,
process killed, file quarantined), cleans up after itself, and reports
back. Because the agent executes locally, it can test controls that only
exist on the endpoint — behaviour-based EDR logic, application control,
script-interpreter protections — that a network-only test could never
reach. Agent health is therefore a first-class programme concern: a host
whose agent is stale or silent produces no verdict, and "no verdict" must
never be silently counted as "passed."

Central console. The console holds scope, schedules, the simulation
library, results, and integrations. It is also the most sensitive
component: an attacker who controlled the BAS console would hold a
sanctioned attack-execution system inside the estate. Treat console access
accordingly — strong authentication, least-privilege operator roles,
audited use, and network placement that reflects its power.

Simulation library and update cadence. The library is the vendor's
translation of observed threat behaviour into safe, repeatable executions.
Its value depends on update cadence: how quickly new published techniques
and campaigns become simulations, and how faithfully each simulation
reproduces the control-relevant behaviour of the real technique. When
evaluating a platform, ask how library items are sourced, how they are
mapped to ATT&CK, and how fast they ship — and verify against techniques
your own threat picture cares about, not against the headline library size.

Integrations for verdict correlation. Platforms integrate with SIEM and
EDR consoles so a simulation's outcome can be checked against what those
systems recorded. This integration is what separates a verdict from an
opinion. Where integration is unavailable for a given tool, the operator
correlates manually: take the run identifier, host, and timestamp window
from the BAS console and search the SIEM/EDR for the corresponding events.
Either way, the rule stands — the verdict is what the telemetry proves,
not what the simulation hoped would happen.

### Safe payload design

A simulation earns the right to run in production by being dangerous in
shape and harmless in effect. The design patterns recur across platforms:

- Simulated malware behaviours. The simulation performs the observable
  actions of a technique — spawning processes in the pattern of the real
  technique, touching the same system facilities, generating the same
  process tree shape — while the payload itself does nothing harmful. The
  control is tested on the behaviour, which is what behaviour-based
  controls claim to judge.
- Harmless trigger files. Files engineered to match signatures or
  heuristics without being functional malware. The EICAR test file is the
  canonical public example: a standardised, harmless file that anti-malware
  products are expected to detect, used for decades to prove a scanner is
  alive. Modern platforms extend the same idea to behavioural triggers —
  files and scripts whose handling exercises quarantine, sandbox detonation,
  and content-inspection paths.
- Sacrificial artefacts. Where a technique's effect is destructive in the
  real world — mass file encryption, shadow-copy deletion patterns — the
  simulation acts only on artefacts it created for the purpose, inside its
  own working area, and restores or removes them afterwards.
- Controlled destinations. Network simulations communicate only with
  platform-controlled infrastructure that mimics the shape of attacker
  infrastructure (a callback, an upload endpoint) without being it. No
  simulation resolves or contacts real malicious infrastructure.
- Self-cleanup and reversibility. Every simulation is expected to remove
  its artefacts, revert its changes, and leave the host as it found it.
  A simulation that leaves residue is a defect; residue found during a
  programme is logged, cleaned, and reported to the vendor or library
  maintainer.

The operator's duty is to confirm these properties hold for the library in
use — by reading vendor safety documentation, by lab-testing new simulation
categories before production use, and by spot-checking hosts after runs —
rather than assuming the word "simulation" guarantees them.

### The verdict model

This skill uses a four-level working scale. Apply it consistently; a
programme that changes its scale mid-year has no trend line.

- Prevented. The control stopped the technique: the process was blocked,
  the file quarantined before execution, the connection denied, the
  behaviour terminated before completing. Prevention is proven by the
  control's own record plus the simulation's observation that it could not
  complete.
- Detected. The technique completed or partially completed, but a
  detection fired and an alert reached the place humans actually work —
  the SOC queue or its equivalent — in a form an analyst can act on.
  Both halves matter. A detection that exists only as a console entry
  nobody is routed is not "detected" on this scale; see below.
- Logged-only. Telemetry of the behaviour exists somewhere — endpoint logs,
  a vendor console, a SIEM index — but no alert reached the working queue.
  The raw material for detection exists; the detection, operationally,
  does not. Logged-only is the most instructive verdict in the catalogue:
  it separates "we bought detection" from "we have detection."
- Missed (not seen). No control prevented the technique and no usable
  telemetry of it can be found. The behaviour executed in the dark. Missed
  verdicts on common techniques are the programme's highest-priority
  output.

Why "detected" needs the alert to arrive. Controls generate far more
internal signal than ever becomes an alert. Vendor consoles record events
that are never forwarded; SIEM ingestion drops or misparses fields;
correlation rules exist but are disabled, mis-scoped, or routed to an
unmonitored queue. In each case the vendor's own console can honestly show
a "detection" while the organisation's defenders never had a chance to see
it. BAS verdicts are therefore judged at the end of the pipeline the SOC
actually works from. Anything short of that is logged-only, however
comforting the vendor console looks.

Proving a verdict. For each run, record the BAS run identifier, host,
technique, start time, and the telemetry references consulted: SIEM event
identifiers or query, EDR alert identifier, timestamps. Correlation is
easiest when the platform's integration stamps its run identifier into
the data it exchanges with the SIEM/EDR; where it does not, correlate on
host plus tight timestamp window plus technique-specific artefacts (file
names, process names, destination) recorded by the simulation. A verdict
that cannot be traced to telemetry on demand is downgraded in reporting
to "unverified" — the programme does not publish verdicts it cannot show.

Partial results. Real runs produce partials: prevented on one host class,
missed on another; detected after a twenty-minute ingestion delay that
would matter in a real intrusion. Report partials as partials, split by
host class and noting delay where it is material. Averaging a fleet into
a single green verdict is how BAS programmes manufacture false confidence.

### Simulation categories

Endpoint execution techniques. The core of most libraries. Simulations
exercise how code gets run and what the endpoint does about it:

- Command and scripting interpreter abuse (ATT&CK T1059): launching
  interpreters and script content in the patterns real intrusions use, to
  test script controls, interpreter logging, and behavioural analytics.
- Process injection behaviour (T1055): performing the observable steps of
  injecting into another process, in simulated form, to test whether the
  EDR watches cross-process behaviour or only process creation.
- Credential-access behaviour (T1003, OS Credential Dumping): simulating
  access to credential stores and the access patterns of dumping tools —
  simulated access only; no real credentials are extracted or exposed.
- Defence-evasion behaviours: tampering patterns such as attempting to
  disable or blind security tooling in simulated form, masquerading file
  names and locations, and other techniques whose only purpose is to test
  whether the control notices being evaded.
- Persistence and privilege-escalation behaviours at the same survey level:
  the common mechanisms, executed safely, judged by the same verdict scale.

Ransomware behaviour simulation. A dedicated category because the business
question — "would ransomware be stopped here?" — is asked so often. The
simulation reproduces the behavioural signature of ransomware, including
rapid modification of its own sacrificial files (the behaviour class behind
ATT&CK T1486, Data Encrypted for Impact), and related precursor behaviours,
without touching real data. Read the verdict precisely: a prevented verdict
means the control stopped this behavioural pattern on this host class. It
is evidence, not a guarantee about every real ransomware family.

Network propagation and lateral movement simulations. Simulations that
test whether movement between hosts would be blocked, detected, or
invisible: attempting the common remote-service and authentication
patterns (including valid-account style movement, the behaviour class of
T1078, executed with simulation accounts inside scope), and observing
segmentation, host firewall, identity, and network detection responses.
These simulations are scoped with particular care — they are the category
most likely to resemble a genuine incident to an uninformed observer, and
the category where the SOC communication model matters most.

Exfiltration simulations. Controlled attempts to move synthetic data out
through the channels real intrusions use: over the command-and-control
style channel (T1041), and over alternative protocols (T1048) such as DNS
or other permitted services pressed into service as data channels. The
verdict tests egress filtering, proxy inspection, DNS security controls,
and data-loss-prevention tooling in one motion. Data used is synthetic and
destinations are platform-controlled; the test is whether the channel is
open and unobserved, never whether real data can be stolen.

Email and web gateway tests. Simulations of the delivery layer: malicious
attachment handling (does the gateway strip, detonate, or deliver it),
malicious URL handling (does the link get rewritten, blocked at click
time, or sailed through), and the endpoint-side follow-through when a
simulated payload is opened. These connect the gateway verdict to the
endpoint verdict — a chain most real intrusions must also survive.

Cloud control simulations, at survey level. Cloud estates expose a
different control plane — identity, storage configuration, management
APIs — and BAS platforms increasingly include simulations that test cloud
detective controls: whether suspicious management-plane actions generate
alerts that reach anyone. Treat this category as younger and thinner than
endpoint simulation; validate what a given platform actually covers
before reporting cloud coverage.

Identity attacks, at survey level. Simulations around authentication and
directory controls: password-spraying patterns against simulation or
scoped accounts, valid-account misuse patterns (T1078 again — the same
technique appears wherever an attacker uses legitimate credentials), and
tests of whether identity tooling detects anomalous authentication.
Real user accounts and real credentials stay out of payloads, always;
identity simulation works with provisioned test identities inside the
authorised scope.

### Safety engineering in depth

Allowlisting without invalidating the test. The agent needs enough trust
to launch simulations; the simulations need no trust at all — they exist
to be caught. The engineering task is keeping that boundary exact. Practical
rules:

- Allowlist the agent's identity and update path, not the behaviours the
  simulations perform.
- Where a control forces broader exclusions, scope them to the agent's
  working directory, its signed binaries, or its process lineage — the
  narrowest handle available — and time-limit them where the control
  supports it.
- Register every exclusion in the programme's records with owner and
  reason. Review the register on a schedule; exclusions accumulate quietly
  and each one is a small hole in the thing being measured.
- Periodically test the boundary itself: confirm that the same behaviour
  performed outside the agent is still prevented or detected. If it is
  not, the exclusion has eaten the control, and every verdict since is
  suspect.

Production-safe payload rules. Restated as operator checks before any new
simulation category runs in production: payloads are vendor-supplied or
lab-reviewed; no real credentials are touched; no real data is moved; no
real external infrastructure is contacted; effects are reversible;
cleanup is verified on pilot hosts before wider runs.

Kill switch and run abort. Every run has a tested abort path: stop the
schedule, halt in-flight simulations, and confirm agents return to idle.
The abort path is exercised during Phase 1, before it is needed. If a
simulation is ever suspected of contributing to a real operational problem,
the standing order is abort first, investigate second — the programme's
credibility depends on never being the reason an incident got worse.

Announced versus blind runs. Announced runs are the default: the SOC knows
the window, can staff for it, and the programme measures controls and
telemetry. Blind runs measure the human pipeline too — triage, escalation,
judgement under uncertainty — and are correspondingly rarer, separately
authorised at leadership level, and followed by a debrief that treats the
SOC as colleagues who were tested, not as failures who were caught. Never
run blind against a SOC already saturated by a real incident period.

Comms plan. For every run class, define who is told, when, and through
what channel: SOC duty lead, helpdesk (for user-visible effects), host
owners for sensitive classes, and the authorisation holder. Keep a run
calendar the SOC can check in seconds when an alert looks odd — the
fastest way to lose a programme is for the SOC to burn an hour
investigating a simulation they could have identified in one lookup, and
the fastest way to lose an estate is the reverse error, so the calendar
identifies simulations without ever being a reason to dismiss an alert
without checking: real attackers do not schedule themselves around your
BAS windows, and overlap happens.

### Reading results without fooling yourself

Per-technique before aggregate. Always read at the level of the individual
technique on the individual host class. Aggregates ("87% prevented") hide
the only thing that matters: which specific, named behaviours walk through.
A programme that reports aggregates first will eventually optimise for the
aggregate.

Trend over time. The baseline exists so change can be measured. Track
verdict distribution per category across runs, and investigate movement in
both directions: improvement should trace to a remediation; deterioration
should trace to a change in the environment. Movement that traces to
nothing is a measurement problem — find it before trusting either number.

Control drift. Estates change constantly: patch cycles alter system
behaviour, product updates change detection logic, policy pushes add
exclusions, agent versions skew across the fleet. BAS earns much of its
keep by catching the day a routine change silently broke a detection.
Treat every unexpected verdict change as a drift alarm: identify the
change, assess its blast radius, and retest the affected technique set.

False confidence traps. The recurring ones:

- Unrepresentative agent hosts. If agents live only on freshly built,
  lightly used machines, verdicts describe those machines. The real fleet
  has older agents, heavier exclusions, and stranger software. Sample the
  real fleet, including its awkward corners, within scope.
- Golden image versus real fleet. A golden image passing every simulation
  proves the image is good. It says nothing about the six-month-old laptop
  with three agent versions in its history. Test both, report separately.
- Vendor pre-tuning. An EDR vendor that knows which simulations a platform
  runs can tune for them, consciously or through ordinary product
  development pressure. Mitigate by varying technique selection, including
  newer library content promptly, and treating any single platform's
  library as one lens, not the whole threat picture.
- Simulation fidelity limits. A simulation reproduces the control-relevant
  behaviour of a technique, not the full ingenuity of an operator wielding
  it. A prevented verdict means this behaviour was prevented. Programmes
  that silently upgrade that to "we are safe from this technique" are
  writing fiction.
- Survivorship in scheduling. If failing techniques quietly drop out of
  the regression set, the trend line improves while the estate does not.
  The regression set only grows by decision, never by drift.

Prioritising by prevalence. Not all gaps are equal. Rank remediation by
how prevalent the technique is in the threat picture relevant to the
organisation — techniques seen in current reporting against the sector,
techniques that appear early in common intrusion chains, techniques whose
success unlocks many follow-on behaviours — weighted by the exposure of
the host classes that failed. A missed verdict on a rare technique on an
isolated host class can legitimately wait behind a logged-only verdict on
a ubiquitous technique on the main workstation fleet.

### The remediation loop

The loop is the programme; everything else is measurement in its service.

1. A simulation produces a failing verdict with telemetry evidence.
2. The gap is classified (prevention, detection, telemetry, process) and
   assigned to the team that owns that layer.
3. The fix is engineered: control policy change, detection content,
   pipeline repair, or process change.
4. The same technique is retested on the same host class; the verdict is
   proven against telemetry again.
5. On a passing retest, the technique joins (or remains in) the regression
   set so the fix is re-verified on cadence, forever.
6. Time from first failure to verified fix is recorded per gap.

Mean time to remediate a simulation gap — measured from first failing run
to passing retest, not to ticket closure — is the loop's key health
metric. Ticket closure measures administration; retest measures reality.
Track the distribution, not just the mean: a programme whose median gap
closes in days but whose tail runs to quarters has a prioritisation
problem the mean will hide.

Detection engineering notes. Many BAS gaps close in detection content
rather than in the control product. When they do, the BAS retest becomes
the acceptance test for the new analytic: the technique that exposed the
gap is the technique the analytic must catch, demonstrated live, not
argued from the rule logic. Keep the pairing explicit in records — gap,
analytic change, retest run identifier — so future analysts can see why
the analytic exists and what breaks if it is removed.

### Programme design

Coverage targets by tactic. Define coverage in ATT&CK terms: for each
tactic area relevant to the organisation's threat picture, which techniques
will be under regular simulation, on which host classes. Coverage targets
are stated as "these named techniques, tested on these host classes, at
this cadence" — never as a percentage of the entire ATT&CK matrix, which
includes techniques irrelevant to the estate and rewards breadth theatre
over depth where it matters.

Run cadence. A workable concept-level rhythm:

- Library deltas: new and updated simulations run against the
  representative group within days of publication, so fresh threat
  behaviour is tested while it is fresh.
- Regression runs: the ever-failed set plus core baseline, weekly or on a
  similar fixed cadence, and additionally after any significant control
  change, whichever comes first.
- Broad runs: wider estate sampling on a slower cycle — monthly or
  quarterly — rotating host samples so the whole estate is touched over
  time.
- Change-triggered runs: targeted technique sets after patch cycles,
  product upgrades, policy pushes, or mergers and acquisitions activity
  that lands new hosts in the estate.

Estate sampling strategy. Representative beats exhaustive for routine runs:
host classes defined by build, role, agent version, and exclusion profile,
with agents in each class including some genuinely old, genuinely used
machines. Document the sampling frame so a reader of any report can see
what the verdicts do and do not describe. Expand sampling when a class
produces surprising verdicts; contract it never merely because results are
inconvenient.

Roles. A BAS programme needs, at minimum: an operator (runs the platform,
owns schedules and evidence), a detection or control owner per gap class
(fixes what fails), a SOC liaison (owns the comms model and reads verdicts
from the defender side), and an authorisation holder (owns scope and can
halt everything). In small organisations one person holds several roles;
the roles still exist and are still named.

Metrics that are not vanity. Report: tested coverage (named techniques by
host class), verdict distribution and trend, verified fixes (gaps closed
by retest), open gaps by age and severity, mean and tail time-to-remediate,
and drift incidents found. Exclude: raw simulation counts, raw library
size, and any "score" that blends verdicts into a single number leadership
cannot interrogate.

## Tooling

> [!TIP]
> Capability first. Whatever the platform, the programme needs these
> capabilities; evaluate any product against the list, in this order:

- A simulation library mapped to ATT&CK, with a documented update process
  and cadence, covering at least the endpoint, network, exfiltration, and
  delivery categories relevant to the estate.
- Safe payload engineering the vendor can describe and document: simulated
  behaviours, controlled destinations, self-cleanup, no real credential or
  data exposure.
- Agent-based execution on the estate's actual operating systems and host
  classes, with central scheduling and scoping.
- Integrations with the organisation's SIEM and EDR for verdict
  correlation, or at minimum complete run metadata (identifiers, hosts,
  timestamps, artefacts) that makes manual correlation reliable.
- Granular scoping and scheduling: per-host-group technique selection,
  run windows, and a dependable abort.
- Reporting at per-technique level with exportable evidence, not only
  dashboard aggregates.
- Role-based access and audit logging on the console, proportionate to
  the power the console holds.

Example platforms, at survey level. The commercial BAS category is
represented by vendors including:

- Picus Security — a BAS platform positioned around security control
  validation, with a simulation library mapped to ATT&CK and integrations
  intended to correlate results with the existing security stack.
- SafeBreach — one of the category's early platforms, positioned around a
  large library of attack simulations (its "Hacker's Playbook") run from
  deployed simulators/agents against production environments.
- AttackIQ — a BAS platform positioned around control validation informed
  by ATT&CK, with scenario and assessment content run through deployed
  agents ("Flex" and related delivery models have varied over time;
  verify current packaging with the vendor).
- Cymulate — a platform positioned around exposure validation, including
  BAS-style simulation across endpoint, network, email, and other vectors
  from cloud-delivered and agent-based execution.

These descriptions are deliberately generic. Capabilities, packaging, and
product names in this category change frequently; verify every specific
against the vendor's current documentation during evaluation, and judge
platforms by running your priority techniques on your own hosts during a
proof of concept — which is, after all, the discipline this skill teaches.

Open-source neighbours, named for contrast. These are not BAS platforms in
the commercial sense, and the distinction is operational, not snobbery:

- Atomic Red Team (Red Canary) — an open library of small, focused tests
  mapped to ATT&CK, executed by an operator. Superb for targeted validation
  and detection development; no built-in continuous scheduling, estate
  management, or verdict correlation at platform scale.
- MITRE CALDERA — MITRE's open adversary emulation platform, with agents
  and automated operation chaining. Built for emulation and research;
  closer to an automated red team tool than to a control-validation
  programme platform.
- Infection Monkey (originated at Guardicore, now associated with Akamai)
  — an open-source tool that tests network resilience by propagating
  between machines like a self-spreading simulation of an attacker. Its
  centre of gravity is network propagation and segmentation testing rather
  than broad endpoint control validation.

Supporting tooling. The BAS platform does not stand alone:

- The SIEM and EDR consoles themselves — the systems of record every
  verdict is proven against.
- Ticketing and tracking tooling where gaps, owners, retests, and risk
  acceptances live.
- A run calendar visible to the SOC.
- The EICAR test file and equivalent standard test artefacts for basic
  "is the control alive at all" checks that predate and complement any
  platform.

## Evidence & reporting

BAS reporting follows one structure, without exception:

Evidence -> Finding -> Path

Evidence. The raw, checkable record: BAS run identifier, technique and its
ATT&CK mapping, host and host class, timestamps, the simulation's own
outcome record, and the telemetry references — SIEM query or event
identifiers, EDR alert identifiers — that an independent reader could use
to reproduce the verdict. Evidence is collected at run time, not
reconstructed at report time.

Finding. The judgement the evidence supports, stated in verdict-scale
language: this technique, on this host class, was prevented / detected /
logged-only / missed, as of this run, with this delay or partial result
where applicable. A finding names the failing layer when triage has
established it (prevention, detection, telemetry, process) and never
claims more than the evidence shows — a finding about one host class is
not a finding about the estate.

Path. What happens next: the remediation assigned and its owner, the
retest that will verify it and when it is scheduled, or the recorded risk
acceptance with its approver and review date. A finding without a path is
an observation, and observations are how gaps go to die of old age.

Worked shape of a single reported item:

- Evidence: Run ID, technique T1059 (Command and Scripting Interpreter),
  workstation host class, run timestamp, SIEM search showing interpreter
  execution events present, no alert in the SOC queue within the agreed
  window, EDR console entry reference.
- Finding: Detected content exists but no alert reached the queue —
  verdict logged-only; failing layer is telemetry routing, not the
  endpoint control.
- Path: Pipeline owner to fix routing; targeted retest of T1059 on the
  same host class scheduled after the fix; gap stays open until the
  retest verdict is detected or prevented, evidenced the same way.

Reporting cadences. Per-run: the verdict table with evidence references,
for the operator and SOC liaison. Per-period (monthly or quarterly): the
programme report described in Phase 7 — coverage, verdict trend against
baseline, verified fixes, open gaps by age, drift incidents. Per-incident:
when a real intrusion uses a technique the programme has data on, the BAS
history for that technique is pulled into the incident review — including
the uncomfortable cases where the gap was known and open.

Handling the results as sensitive material. Evidence packs contain a
precise map of defensive failure. Distribute on need-to-know, store with
the classification the authorisation specifies, and summarise — rather
than copy — when reporting upward: leadership needs verdicts, trends, and
open risk, not run identifiers for every missed technique.

## Defence notes

BAS is an offensive-shaped tool operated for defensive ends; defenders are
its primary customers and its primary safety net.

- For the SOC: treat every simulation alert as real until the run calendar
  proves otherwise. The calendar identifies a simulation; it never
  authorises skipping triage, because real activity can coincide with a
  run window and because "it was probably the BAS" is exactly the
  assumption an informed attacker would want installed.
- For detection engineers: BAS verdicts are acceptance tests for your
  work. A logged-only or missed verdict on your watch is content or
  pipeline work with a ready-made retest — the fastest feedback loop
  detection engineering gets anywhere.
- For control owners: an exclusion you request to make a product "work"
  may be the exclusion that makes its BAS verdicts meaningless. Read the
  exclusion register as part of your own control's health.
- For platform defenders: the BAS console and agents are high-value
  targets. Monitor them like the attack infrastructure they resemble:
  alert on console logins, library changes, scope changes, and agent
  tampering with the same seriousness as any privileged system.
- For everyone: the goal of the programme is verified improvement, not a
  colour on a dashboard. Defend the verdict scale against pressure to
  soften it — the day "logged-only" gets reported as "detected," the
  programme stops measuring and starts decorating.
- Purple-team connection: feed BAS results into collaborative exercises.
  The techniques where simulation shows partial, confusing, or contested
  verdicts are exactly the techniques worth a facilitated session with
  attackers and defenders in the same room.

## Common mistakes

- Buying the platform before the authorisation, scope, and evidence
  standard exist — the tool arrives, the arguments start, the agents never
  deploy.
- Counting "no verdict" hosts as passing. Silent agents are unknown
  posture, not good posture.
- Allowlisting so broadly that simulations are ignored by design, then
  reporting the resulting prevented/detected rates as control performance.
- Reporting raw simulation counts and blended scores to leadership instead
  of tested coverage, verdicts, and verified fixes.
- Calling a result "detected" because the vendor console shows an event,
  without checking whether an alert reached the SOC queue.
- Closing gaps on deployment of a fix without a targeted retest of the
  same technique.
- Letting failed techniques fall out of the regression set, manufacturing
  an improving trend.
- Testing only golden-image or freshly built hosts and reporting verdicts
  as fleet-wide.
- Citing MITRE Engenuity ATT&CK Evaluations as validation of the
  organisation's own deployment. They evaluate products in an evaluation
  setting; they do not run your controls on your hosts.
- Running blind simulations without leadership authorisation, or during a
  real incident period, and burning SOC trust the programme needs to live.
- Treating a prevented verdict as proof of safety against a technique in
  all its real-world forms, rather than against the simulated behaviour
  that was executed.
- Running simulations with real credentials, real data, or real external
  destinations "to make it realistic." Realism lives in behaviour shape,
  never in real exposure.
- Skipping the abort test. The first time the kill switch is used must not
  be the first time it is tried.
- One baseline, proudly reported, then no cadence — a photograph presented
  as a film. Controls drift; a programme that does not re-run does not
  know.
- Hiding unfavourable results from the report. A BAS programme that only
  publishes good news trains leadership to disbelieve the good news too.

## Worked walkthrough

Goal: run one complete, harmless simulation cycle on a lab host —
plan a technique, execute a benign marker action, collect the
telemetry, and render a prevented/detected/logged-only/missed verdict
with evidence. Everything happens on a tester-owned machine against a
localhost collector; nothing leaves the lab.

### Step 1: write the test plan before touching the host

| Field | Value for this walkthrough |
|---|---|
| Technique | MITRE ATT&CK T1059.001 (PowerShell) is Windows-specific; the lab analogue is T1059.004 (Unix Shell) — a script spawning a shell that writes a marker and contacts a collector |
| Hypothesis | The EDR/log pipeline records process creation with command line, and the SOC queue receives an alert for an unknown script contacting a new destination |
| Marker | File `bas-marker-<run-id>.txt` plus one HTTP request carrying the run ID |
| Safety | Lab host only, localhost collector, marker deleted after the run, no persistence, no credential access |
| Verdict rule | Detected only if an alert reaches the working queue; a log line alone is logged-only |

Fixing the verdict rule in advance is what separates simulation from
theatre: the result cannot be renegotiated after the telemetry is seen.

### Step 2: execute the benign simulation

```python
#!/usr/bin/env python3
"""Benign BAS lab cycle: marker file + localhost beacon + verdict log.

Simulates the observable shape of T1059.004 (Unix Shell) execution
followed by T1071.001 (Web Protocols) contact, with a tester-owned
marker and a localhost collector. Standard library only.
"""
import json
import os
import subprocess
import threading
import time
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer

RUN_ID = uuid.uuid4().hex[:8]
MARKER = f"/tmp/bas-marker-{RUN_ID}.txt"
received = []


class Collector(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        received.append({"path": self.path, "at": time.time()})
        body = b"ok"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), Collector)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    started = time.time()

    # The simulated behaviour: a shell writes a marker, then a
    # separate process beacons to the collector with the run ID.
    subprocess.run(
        ["/bin/sh", "-c", f"echo bas-lab-{RUN_ID} > {MARKER}"],
        check=True,
    )
    with urllib.request.urlopen(
        f"http://127.0.0.1:{port}/beacon?run={RUN_ID}", timeout=5
    ) as resp:
        assert resp.status == 200

    time.sleep(0.2)  # let the collector record the request
    evidence = {
        "run_id": RUN_ID,
        "started_epoch": started,
        "marker_file": MARKER,
        "marker_exists": os.path.exists(MARKER),
        "beacon_received": bool(received),
        "collector_path": received[0]["path"] if received else None,
    }
    print(json.dumps(evidence, indent=2))
    assert evidence["marker_exists"] and evidence["beacon_received"]
    os.unlink(MARKER)  # cleanup is part of the simulation contract
    server.shutdown()
    print("simulation executed and cleaned up; now collect telemetry")


if __name__ == "__main__":
    main()
```

Run `python3 bas_lab.py` and keep the JSON output: it is the ground
truth record (run ID, start time, marker path) against which every
telemetry source is checked.

### Step 3: collect telemetry and render the verdict

Within the agreed window, check each source for the run ID, marker
path, or the shell-plus-beacon process pair:

```bash
# Examples — adapt to the lab's actual pipeline; record which ran.
grep -R "bas-marker" /var/log/ 2>/dev/null | head
journalctl --since "-15 min" --no-pager | grep -i "bas-lab" | head
ls -la /tmp/bas-marker-* 2>/dev/null || echo "marker cleaned up"
```

Then score honestly against the pre-agreed rule:

| Observation | Verdict |
|---|---|
| Action blocked before marker/beacon | Prevented |
| Alert in the SOC queue naming the host/process | Detected |
| Process and network logs present, no alert | Logged-only |
| No telemetry found in any source | Missed |

### Step 4: close the loop

A logged-only or missed verdict produces a detection-engineering
ticket containing the ground-truth JSON, the exact telemetry that did
exist, and the proposed rule logic (for example: shell spawned by a
script interpreter writing to a temp path, followed within a minute by
an outbound HTTP request from the same host). After the rule ships,
re-run the identical simulation — same script, new run ID — and
record the new verdict. The before/after pair, not either run alone,
is the purple-team deliverable.

> [!TIP]
> Keep the simulation script under version control with the detection
> rule it tests. When the rule changes, the script is the regression
> test; when the script changes, the verdict history says why.

## Sources & references

- MITRE ATT&CK — the technique taxonomy used throughout this skill:
  https://attack.mitre.org
- MITRE ATT&CK technique pages cited: Process Injection (T1055),
  OS Credential Dumping (T1003), Command and Scripting Interpreter (T1059),
  Valid Accounts (T1078), Data Encrypted for Impact (T1486), Exfiltration
  Over C2 Channel (T1041), Exfiltration Over Alternative Protocol (T1048):
  https://attack.mitre.org/techniques/enterprise/
- MITRE CALDERA — open adversary emulation platform:
  https://caldera.mitre.org
- MITRE Engenuity ATT&CK Evaluations — independent product evaluations
  (explicitly not a BAS platform):
  https://mitre-engenuity.org (ATT&CK Evaluations programme pages)
- Atomic Red Team (Red Canary) — open library of ATT&CK-mapped tests:
  https://github.com/redcanaryco/atomic-red-team and
  https://atomicredteam.io
- Infection Monkey (Akamai / originally Guardicore) — open-source network
  resilience testing tool: https://github.com/guardicore/monkey
- EICAR — the standard anti-malware test file and its specification:
  https://www.eicar.org
- Picus Security — BAS platform vendor documentation and control validation
  material: https://www.picussecurity.com
- SafeBreach — BAS platform vendor documentation, including its simulation
  library ("Hacker's Playbook") material: https://www.safebreach.com
- AttackIQ — BAS platform vendor documentation on ATT&CK-informed control
  validation: https://www.attackiq.com
- Cymulate — exposure validation platform vendor documentation:
  https://cymulate.com

Vendor material above is cited for category positioning and documented
capabilities only; product specifics change and must be verified against
current vendor documentation during any evaluation.
- Verified entry point: MITRE CALDERA documentation
  https://caldera.readthedocs.io/en/3.1.0/index.html

## Self-check

- [ ] Written authorisation is signed, current, and names platform,
      technique categories, environments, and accountable owner.
- [ ] Scope is expressed as concrete host groups and technique categories,
      with exclusions listed and owned.
- [ ] The verdict scale (prevented / detected / logged-only / missed) is
      agreed and applied consistently, with "detected" requiring an alert
      in the working queue.
- [ ] Every verdict in the latest report traces to telemetry evidence via
      run identifier, host, and timestamp.
- [ ] Agent allowlisting is registered, narrow, and periodically tested
      to confirm the same behaviour outside the agent is still caught.
- [ ] The abort / kill-switch path has been exercised, not just documented.
- [ ] No simulation in use touches real credentials, real data, or real
      external attacker infrastructure.
- [ ] Announced versus blind status is recorded per run, and blind runs
      carry leadership authorisation.
- [ ] The baseline is frozen and every improvement claim compares against
      it.
- [ ] Every closed gap was closed by a passing retest of the same
      technique on the same host class, with evidence.
- [ ] The regression set contains every technique that has ever failed,
      and nothing has drifted out of it silently.
- [ ] Agent hosts represent the real fleet, including older and heavily
      used machines, not only golden images.
- [ ] Leadership reporting shows tested coverage, verdict trends, verified
      fixes, and open gaps — not raw simulation counts.
- [ ] Results are stored and distributed as the sensitive material they
      are.
- [ ] Every named technique in this file is real and sourceable; nothing
      is invented for length.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

breach-attack-simulation - scenario, success criteria, stop conditions.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/breach_simulation.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py breach-simulation --help
```

Sinopsis: `usage: breach_simulation [-h] [--out OUT] [--evidence EVIDENCE] {credential-theft,ransomware-rehearsal,exfil-detection,lateral-movement}`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py breach-simulation --out 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py breach-simulation --evidence ./evidence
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
