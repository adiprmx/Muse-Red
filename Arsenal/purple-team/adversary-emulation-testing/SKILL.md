---
name: adversary-emulation-testing
description: Build and run ATT&CK-mapped adversary emulation with Atomic Red Team and MITRE CALDERA to test detection coverage safely and repeatably.
---

# Adversary Emulation & Detection Testing

Turn threat intelligence about a real actor into an ordered, safety-reviewed set of executed procedures — atomics for unit tests, CALDERA operations for chains — and map every result to detection coverage.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd> — adversary-emulation-testing

Adversary emulation is the disciplined replication of a specific, documented
adversary's behaviour. It differs from neighbouring methods:

| Method | Question it answers | Behaviour source |
|---|---|---|
| Adversary emulation | Would we detect and respond to this actor's documented procedures? | CTI on a named actor or campaign |
| Atomic testing | Does this one technique generate the expected telemetry and alert? | ATT&CK technique, one procedure at a time |
| Breach and attack simulation (BAS) | Do controls still fire on a library of known techniques, on a schedule? | Vendor or open test library, automated |
| Red teaming | Can an operator reach an objective by any allowed path? | Operator judgement, adaptive |
| Penetration testing | Is this vulnerability exploitable, and with what impact? | Vulnerability or misconfiguration |

Two open toolchains cover most of the emulation surface, and this skill
uses both because they answer different scales of question — a synthesis
drawn from their own documentation:

| Layer | Tool | Unit | Strength | Limit |
|---|---|---|---|---|
| Unit | Atomic Red Team (Red Canary) | One atomic test (one procedure for one technique) | Fast, reviewable YAML, explicit cleanup, ideal for detection validation | No chaining, no adaptation, no C2 logic |
| Chain | MITRE CALDERA | Ability -> adversary profile -> operation | Ordered, fact-driven, multi-host operations with planners | Requires agent deployment and operation governance |
| Plan | MITRE CTID Adversary Emulation Library | Full or micro emulation plan | Sourced procedures for named actors, ready to adapt | Plans must still be scoped and safety-reviewed for the local estate |

Contradictions in the sources, resolved:

| Contradiction | Resolution |
|---|---|
| 'Emulation' used for any automated test run vs emulation reserved for actor-faithful chains | Use the strict sense: no named actor or sourced procedure set, no emulation claim. A scheduled atomic run is validation, not emulation. |
| Simulation vs emulation used interchangeably by BAS vendors | Simulation reproduces observable effects with safe proxies; emulation reproduces the actor's tools and procedures as faithfully as safety allows. Record which was done per step. |
| CALDERA described as a MITRE project vs an Apache project | Both, in sequence: built by MITRE, CALDERA entered the Apache Incubator (reported December 2025) and the repository moved toward apache/caldera, with many plugins still under the mitre organisation. Check the current project home before installing. |
| Atomic test success reported as detection success | Execution success only proves the procedure ran. Detection is a separate, blue-side observation. The two results are recorded in separate fields, always. |

CALDERA's documented model (caldera.readthedocs.io, Learning the
terminology and Getting started):

| Concept | Documented meaning |
|---|---|
| Agent | Program requiring no installation that connects to CALDERA for instructions, executes them, and returns results; identified by a unique paw |
| Sandcat (54ndc47) | Default agent, written in Go, communicates through the HTTP contact |
| Manx | Reverse-shell agent communicating via the TCP contact, used for manual red-team engagements |
| Ragdoll | Python agent communicating via the HTML contact |
| Group | Collection of agents; an operation runs against a group |
| Ability | A specific ATT&CK technique implementation (procedure), stored as YAML, loaded at server start; contains platform blocks with command, optional payload, cleanup, parsers, and requirements |
| Adversary | A collection of abilities, optionally grouped into phases executed in order; may also include packs of other adversaries |
| Planner | Module containing the logic for which abilities to run and in what order, using facts gathered so far |
| Fact | An identifiable piece of information about a computer (trait, value, source), used to fill variables in abilities; parsers extract facts from ability output |
| Source | A collection of facts an operation starts with (pre-knowledge) |
| Operation | Running an adversary against a group, with a chosen planner, fact source, and other configuration; results exportable (including JSON reports) |
| Stockpile | Plugin supplying the default abilities and adversary profiles |
| Atomic plugin | CALDERA plugin that imports Atomic Red Team tests as abilities |

Atomic Red Team's documented model:

| Concept | Documented meaning |
|---|---|
| Atomic test | Small, focused test mapped to an ATT&CK technique / sub-technique, defined in YAML in a per-technique folder (e.g. the T1059.001 folder) |
| Definition fields | Name, ATT&CK identifier, supported platforms, executor, command or manual steps, input arguments, dependencies, and cleanup command |
| Invoke-AtomicRedTeam | PowerShell module that is the execution framework: lists tests, shows details, checks or gets prerequisites, executes, and cleans up |
| Executors (documented types) | PowerShell, Command Prompt (command_prompt), sh, bash, and manual, among the executor types used across the library |
| Atomic Runner | Documented functionality for running a configurable list (CSV schedule) of atomics unattended, by default spread over a weekly cycle, to aid prevention and detection reporting |

## When to use

| Trigger | Emulation / testing response |
|---|---|
| CTI reports a relevant actor campaign | Build or adopt an emulation plan for that actor (CTID Library first) |
| A detection is created or changed | Validate with the atomic(s) for that technique before closing the ticket |
| A new log source or EDR is rolled out | Run a technique spread across tactics to baseline real coverage |
| Leadership asks for ATT&CK coverage evidence | Execute a threat-weighted set and publish a Navigator layer from results |
| A red team or incident used specific procedures | Replay those exact procedures as regression tests |
| Preparing for a purple exercise | Pre-validate procedures atomically so exercise time is spent on gaps, not on broken tests |

Do not use when the procedure cannot be made safe for the target, when no
sourced procedure exists (inventing an actor's procedure is fabrication),
or when the host is out of scope. Tabletop the technique instead.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Target, scope, and permission recorded before any
> active step:

| Field | Required content |
|---|---|
| Authorisation | Named approver, date, and reference for the testing window |
| Target hosts / agent group | Explicit host list or CALDERA group name; no wildcard groups in production |
| Accounts | Exercise accounts and privilege level per host |
| Techniques in scope | ATT&CK IDs plus the specific atomic test numbers or CALDERA ability IDs to be used |
| Techniques excluded | Impact, destructive, and real-exfiltration procedures excluded by default unless separately authorised for a lab |
| Coordination | Defending team notified; white-cell / deconfliction contact named for any live-environment run |
| Safety controls | Cleanup owner, rollback, stop conditions, and the person who can call a stop |
| Data rules | No real data exfiltration; exercise payloads and files only; captured facts treated as sensitive |

Safety and deconfliction rules for live environments:

- Review every atomic YAML and every CALDERA ability command by eye before
  execution. Neither library guarantees a test is safe for a given estate;
  the Atomic Red Team documentation model puts review, prerequisite checks,
  and cleanup on the operator.
- Run in a lab or on a representative test host first. Expand to live hosts
  only after a clean lab run, cleanup included.
- CALDERA agents are a real footprint: inventory every agent by paw, group,
  and host, and remove agents at the end of the operation window. An
  orphaned emulation agent is a real C2 channel left behind.
- Protect the CALDERA server as a high-value target: it holds credentials
  in configuration (documented default and local configuration files), can
  task every agent, and its reports contain gathered facts. Restrict its
  network reach, change default credentials, and never expose it broadly.
- Deconfliction: defenders and the duty incident contact know the window,
  source hosts, exercise accounts, and indicators, so exercise activity is
  not escalated as a real incident and a real incident is not dismissed as
  exercise activity.
- Stop immediately on: unexpected production impact, activity outside the
  named group or host list, a suspected real incident, or loss of contact
  with an agent that has executed a payload.

## Workflow

```mermaid
flowchart TD
    A["1 · Select the threat profile"] --> B["2 · Extract and map techniques"] --> C["3 · Build the emulation plan document"] --> D["4 · Vet atomics (Atomic Red Team path)"] --> E["5 · Vet abilities and build the adversary (CALDERA path)"] --> F["6 · Lab run"] --> G["7 · Coordinated execution"] --> H["8 · Cleanup and agent recovery"] --> I["9 · Map results to detection coverage"] --> J["10 · Retest and regression"]
```

### Phase 1 — Select the threat profile

1. Choose the actor or behaviour set from CTI: ATT&CK Groups pages, vendor
   or government reporting, and internal incident history.
2. Check the MITRE Center for Threat-Informed Defense Adversary Emulation
   Library before building from scratch. Documented full plans include
   APT29, FIN6, FIN7, Carbanak Group, menuPass, OilRig, Sandworm, Turla,
   and Wizard Spider; micro plans cover compound behaviours seen across
   actors (e.g. Active Directory enumeration, webshell activity).
3. If no library plan fits, build the profile from primary reporting:
   extract discrete behaviours in the order the actor used them.
4. Record for the profile: actor, sources, target sectors, platforms, and
   why this actor is relevant to the estate. A plan that cannot name its
   source profile is not an emulation plan.

### Phase 2 — Extract and map techniques

1. Break reporting into procedures, then map each procedure to an ATT&CK
   technique or sub-technique ID.
2. Follow CISA's Best Practices for MITRE ATT&CK Mapping discipline:
   map the behaviour actually described, at the most specific sub-
   technique the evidence supports, and record the source passage.
3. Order the techniques as the actor executed them (attack flow), grouped
   by tactic, noting dependencies (e.g. credential access before lateral
   movement with those credentials).
4. Mark each technique: testable atomically, testable in a chain, lab-only,
   or tabletop-only, with the reason.

### Phase 3 — Build the emulation plan document

One row per procedure, before any tooling is touched:

| Column | Content |
|---|---|
| Step | Sequence number in actor order |
| Procedure | What will be done, in plain language specific enough to re-run |
| ATT&CK ID | Technique / sub-technique |
| Source | Report and passage the procedure comes from |
| Implementation | Atomic test (technique + test number) or CALDERA ability ID, or manual steps |
| Platform / executor | Windows / Linux / macOS / cloud; PowerShell, cmd, bash, sh, or manual |
| Inputs | Input arguments and values (exercise values only) |
| Expected telemetry | Data sources and example events / log types |
| Detection hypothesis | The analytic expected to fire, named before execution |
| Safety | Blast radius, prerequisites, cleanup, abort criteria |

### Phase 4 — Vet atomics (Atomic Red Team path)

1. Import the module and inspect before executing (documented switches):
   `Invoke-AtomicTest <ID> -ShowDetailsBrief` to list tests for a technique,
   `Invoke-AtomicTest <ID> -ShowDetails` for full metadata and commands.
2. Read the YAML: executor, command, input arguments and defaults,
   dependencies, and cleanup command. Reject or adapt any test whose
   defaults point at real infrastructure or real data.
3. Check prerequisites without executing: `-CheckPrereqs`; where the test
   supports it, `-GetPrereqs` fetches documented dependencies — use it
   only in the lab, after reviewing what it will download.
4. Select the exact test with `-TestNumbers <n>`; never run 'all tests for
   a technique' blind in a live environment.
5. Supply inputs explicitly with the documented input-argument mechanism
   for that test, using exercise values.
6. Confirm the cleanup command exists and matches what the test changes.
   A test with no cleanup for a persistent change does not run live.

### Phase 5 — Vet abilities and build the adversary (CALDERA path)

1. Browse abilities in the GUI or via the API and filter by technique ID,
   platform, and executor.
2. Vet each ability YAML: command, payload (if any), parser, requirements
   (fact relationships that must hold first), and cleanup.
3. Prefer Stockpile abilities and Atomic-plugin abilities whose content
   you have read; treat any custom ability as new code requiring review.
4. Assemble the adversary profile: abilities in actor order, grouped into
   phases where a later ability depends on facts from an earlier one
   (the documented reason for phases).
5. Define the fact source: which facts the operation starts with and
   which it must discover. Do not seed facts the actor would not have.
6. Choose the planner deliberately (see Techniques): the documented
   planners include atomic (sequential, in profile order), batch (all
   abilities at once), and buckets (grouped by tactic / fact buckets).
   Atomic is the default choice for measurement because order is
   deterministic and results are attributable per step.
7. Set operation parameters: group (in-scope agents only), adversary,
   planner, fact source, and any obfuscation only if the plan calls for
   testing it — obfuscation changes what defenders see and must be
   recorded as a variant, not silently enabled.

### Phase 6 — Lab run

1. Deploy agents only to lab hosts: Sandcat for the standard case; Manx
   when a manual reverse-shell session is the documented need.
2. Run atomics first, then the CALDERA operation, on the lab group.
3. Verify: every step executes or fails for an understood reason, facts
   are parsed as expected, cleanup reverses every change, and no step
   contacts anything outside the lab and exercise infrastructure.
4. Fix the plan, not the lab: a procedure that only works with undocumented
   manual help is rewritten or marked manual.

### Phase 7 — Coordinated execution

1. Confirm the authorization gate and defender coordination for the live
   or representative-environment window.
2. Execute in plan order, timestamping each step (UTC): start, completion,
   and execution outcome.
3. Defenders record per step: telemetry present?, alert fired?, alert ID,
   detection quality, and time to detect.
4. Pause between phases in a chained operation if a phase produces an
   unexpected result; a chain that continues past a failed dependency
   produces uninterpretable results.
5. Invoke the stop conditions without debate if any is met.

### Phase 8 — Cleanup and agent recovery

1. Run cleanup for every atomic (`Invoke-AtomicTest <ID> -TestNumbers <n> -Cleanup`)
   and every CALDERA ability that defines a cleanup step.
2. Verify cleanup per host: accounts, tasks, services, files, registry
   values, and payloads created by the plan are removed or restored.
3. Remove or stop all CALDERA agents deployed for the operation and
   confirm the server shows no remaining active agents for the group.
4. Record any artefact that could not be removed as a finding with an
   owner, not as a footnote.

### Phase 9 — Map results to detection coverage

1. Score each executed procedure with the outcome taxonomy (Techniques).
2. Build or update an ATT&CK Navigator layer from measured results:
   one layer for the threat profile, one for measured coverage; use
   scores and comments to carry the test date, evidence reference, and
   detection quality per technique.
3. Compute coverage only over the executed set, with the denominator
   stated, and separately over the full threat profile (executed plus
   unexecuted) so untested techniques are visible as untested.
4. Convert every telemetry-only or missed result into a detection-
   engineering backlog item classified by gap type.

### Phase 10 — Retest and regression

1. After detection fixes, re-run the identical atomic or ability and
   record the new outcome alongside, never instead of, the first.
2. Promote stable, safe atomics into a scheduled regression set. The
   documented Atomic Runner supports a CSV schedule of tests run
   unattended over a cycle (weekly by default in its documentation);
   CALDERA operations can likewise be re-run against a lab group.
3. Treat a regression (previously detected, now missed) as a finding
   about change, not only about detection.

## Techniques

### CALDERA planners — documented behaviour

| Planner | Documented behaviour | Use for measurement when |
|---|---|---|
| atomic | Executes abilities sequentially, in adversary-profile order | You need deterministic order and per-step attribution (default for exercises) |
| batch | Runs abilities in parallel / all at once | Stress or speed matters more than attribution (rarely for detection measurement) |
| buckets | Groups abilities by tactic / fact buckets and runs bucket by bucket | You want tactic-phase grouping while keeping some ordering |

Planner names and behaviour vary by CALDERA version and installed plugins;
confirm the planners present in the deployed server before writing a plan
that depends on one. Never name a planner in a report that was not the
planner recorded in the operation.

### Atomic execution — documented Invoke-AtomicRedTeam pattern

| Step | Documented invocation pattern | Purpose |
|---|---|---|
| List | Invoke-AtomicTest T1059.001 -ShowDetailsBrief | See which tests exist for the technique |
| Inspect | Invoke-AtomicTest T1059.001 -ShowDetails | Read commands, inputs, dependencies before any execution |
| Prerequisite check | Invoke-AtomicTest T1059.001 -TestNumbers 1 -CheckPrereqs | Verify requirements without running the test |
| Get prerequisites | Invoke-AtomicTest T1059.001 -TestNumbers 1 -GetPrereqs | Fetch documented dependencies (lab only, after review) |
| Execute one | Invoke-AtomicTest T1059.001 -TestNumbers 1 | Run exactly one vetted test |
| Cleanup | Invoke-AtomicTest T1059.001 -TestNumbers 1 -Cleanup | Run the test's documented cleanup |
| Custom path | -PathToAtomicsFolder | Point the module at a reviewed local copy of the atomics library |

### Technique test catalogue — high-value procedures by tactic

Each row is a real ATT&CK technique commonly covered by both the Atomic
library and CALDERA Stockpile / Atomic plugin. 'First telemetry to check'
is the starting point for the detection hypothesis, not a guarantee.

| Tactic | Technique | ID | First telemetry to check |
|---|---|---|---|
| Initial Access | Phishing: Spearphishing Attachment | T1566.001 | Email gateway detonation, Office / reader child process, process creation |
| Initial Access | Valid Accounts | T1078 | Authentication success with anomalous source, time, or device context |
| Execution | Command and Scripting Interpreter: PowerShell | T1059.001 | PowerShell 4104 script block, 4103 module logging, process creation |
| Execution | Command and Scripting Interpreter: Windows Command Shell | T1059.003 | Process creation with full command line (Sysmon 1 / Security 4688) |
| Execution | Command and Scripting Interpreter: Unix Shell | T1059.004 | auditd / endpoint shell telemetry, shell history |
| Execution | Windows Management Instrumentation | T1047 | WMI activity, WmiPrvSE child process creation |
| Execution | System Services: Service Execution | T1569.002 | Service start, process creation for the service binary |
| Persistence | Scheduled Task/Job: Scheduled Task | T1053.005 | Security 4698, Task Scheduler Operational log |
| Persistence | Boot or Logon Autostart Execution: Registry Run Keys / Startup Folder | T1547.001 | Registry value set (Sysmon 13), file creation in Startup |
| Persistence | Create or Modify System Process: Windows Service | T1543.003 | System 7045 service installed, Security 4697 |
| Persistence | Web Shell | T1505.003 | Web process spawning shell / unexpected child, file creation in web root (CTID micro-plan topic) |
| Privilege Escalation | Process Injection | T1055 | Process access (Sysmon 10), EDR injection telemetry |
| Defence Evasion | Impair Defences: Disable or Modify Tools | T1562.001 | EDR tamper alert, security service state change |
| Defence Evasion | Indicator Removal: Clear Windows Event Logs | T1070.001 | Security 1102 audit log cleared |
| Defence Evasion | Masquerading | T1036 | Process / file name mismatch with hash and signature |
| Defence Evasion | Obfuscated Files or Information | T1027 | Script block content, decoded command line, AMSI telemetry |
| Credential Access | OS Credential Dumping: LSASS Memory | T1003.001 | Process access to lsass.exe (Sysmon 10 with LSASS target), EDR credential-access alert |
| Credential Access | Credentials from Password Stores | T1555 | Access to browser / vault credential stores by an unusual process |
| Credential Access | Brute Force | T1110 | Aggregated authentication failures per account (Security 4625) |
| Discovery | System Information Discovery | T1082 | Inventory command lines from a single host in a short window |
| Discovery | Account Discovery: Local Account | T1087.001 | Local account enumeration command lines |
| Discovery | Account Discovery: Domain Account | T1087.002 | Directory enumeration queries and command lines (CTID micro-plan topic: AD enumeration) |
| Discovery | Remote System Discovery | T1018 | Discovery sweep network pattern plus process telemetry |
| Discovery | Permission Groups Discovery | T1069 | Group enumeration command lines and directory queries |
| Lateral Movement | Remote Services: Remote Desktop Protocol | T1021.001 | Security 4624 logon type 10, Terminal Services logs |
| Lateral Movement | Remote Services: SMB/Windows Admin Shares | T1021.002 | Security 5140/5145 share access, remote process creation |
| Lateral Movement | Lateral Tool Transfer | T1570 | File write via share followed by execution on the target |
| Collection | Data from Local System | T1005 | Bulk file access / staging in a single directory |
| Command and Control | Application Layer Protocol: Web Protocols | T1071.001 | Periodic web beacons to a rare external destination, proxy and DNS logs |
| Command and Control | Ingress Tool Transfer | T1105 | Download by a scripting / signed binary, file creation, then execution |
| Exfiltration | Exfiltration Over C2 Channel | T1041 | Outbound volume to the C2 destination using exercise files only |
| Impact | Data Encrypted for Impact | T1486 | LAB / TABLETOP ONLY — mass file modification behavioural telemetry |

### Outcome taxonomy for mapping results

| Outcome | Evidence required | Navigator treatment |
|---|---|---|
| Prevented | Control block event naming the procedure | Score as prevented, comment with control and event ID |
| Detected — Technique | Alert identifying the technique | Highest detection score for the exercise scale, comment with alert ID and date |
| Detected — Tactic | Alert identifying the tactic / behaviour class | Mid score, comment with alert ID |
| Detected — General | Generic anomaly alert correlated by time and host | Low detection score, comment noting quality |
| Telemetry only | Searchable log, no alert | Logged-only score, backlog item for an analytic |
| Missed | No telemetry, no alert | Zero for the executed set, gap finding required |
| Not executed | Reason recorded (safety, prerequisite, platform) | Unscored / disabled in the layer, never counted as covered or missed |

This taxonomy is a synthesis: ATT&CK Evaluations categorises vendor
detections by analytic quality (telemetry through technique-level), and
purple-team tracking in VECTR records red outcome and blue detection as
separate dimensions. Combining the two — red outcome, blue quality, and
timestamp in one record — is what makes a coverage layer defensible.

### Fact discipline in CALDERA operations

| Fact practice | Why it matters |
|---|---|
| Name traits consistently and record the source ability for each fact | Later abilities consume facts by trait; inconsistent traits silently stall a chain |
| Review parsers on custom abilities | A parser decides what output becomes facts; a wrong parser invents or loses the values the chain depends on |
| Do not seed facts the actor would have to discover | Seeding inflates the chain past the point a real actor — or your detection at the discovery step — would reach |
| Treat gathered facts as sensitive | Facts can contain real hostnames, users, and paths from the estate; operation reports inherit that sensitivity |
| Record requirements that blocked an ability | A skipped ability is a result: it tells you the chain dependency, not a detection, blocked the step |

### Safety controls for automated emulation

| Control | Atomic path | CALDERA path |
|---|---|---|
| Pre-execution review | Read YAML, ShowDetails | Read ability YAML, payload, parser, cleanup |
| Single-step first | One test number, one host | One agent, atomic planner, one phase at a time |
| Scheduling guardrails | Runner schedule reviewed; no unattended live runs without a named owner | Operation window, named operator watching the operation |
| Network containment | Exercise destinations only | Agent contacts only the CALDERA server / documented contact; C2 procedures point at exercise infrastructure |
| Cleanup verification | -Cleanup run and change verified | Ability cleanup run, agent removed, server group emptied |
| Kill switch | Stop the PowerShell session; revert the recorded change | Stop the operation, stop / remove agents, and if needed isolate the server |

## Tooling

| Tool | Documented behaviour used in this skill | Cautions |
|---|---|---|
| Atomic Red Team library | Per-technique YAML tests with executor, inputs, dependencies, cleanup; organised by ATT&CK ID | Library breadth varies by platform; a technique may have no test for your platform — that is a gap to record, not to fill by invention |
| Invoke-AtomicRedTeam (PowerShell module) | ShowDetails / ShowDetailsBrief, CheckPrereqs, GetPrereqs, execution by test number, Cleanup, custom atomics path | Run from an authorised host with the privilege the test documents; review before GetPrereqs downloads anything |
| Atomic Runner | Runs a CSV schedule of atomics unattended over a cycle (documented default: weekly spread) for prevention / detection reporting | Unattended execution raises the bar: lab or designated test hosts, reviewed schedule, named owner |
| MITRE CALDERA server | Core C2 server with web UI and REST API (documented /api/v2 endpoints for agents, abilities, operations), plugin architecture | High-value target; restrict access, change default credentials from the documented configuration files, patch it |
| Sandcat agent | Go agent, HTTP contact, cross-platform | Inventory by paw; remove after use |
| Manx agent | TCP-contact reverse shell for manual engagements | Manual sessions are operator actions — log them like manual procedures |
| Ragdoll agent | Python agent, HTML contact | Confirm the deployed CALDERA version's agent set before planning around it |
| Stockpile plugin | Default abilities and adversary profiles | Read every ability you use; 'stock' does not mean safe for production |
| CALDERA Atomic plugin | Imports Atomic Red Team tests as CALDERA abilities | An imported atomic inherits Atomic's review and cleanup requirements inside CALDERA |
| ATT&CK Navigator | Layer JSON with per-technique score, colour, and comment for threat and coverage views | Pin the ATT&CK version; keep threat and coverage layers separate |
| VECTR | Assessment / campaign / test-case tracking of emulation outcomes over time | Useful when results must persist across exercises and retests |
| Terminal / shell on this workstation | Inspecting YAML, layer JSON, and exported operation reports (JSON); searching and diffing result sets | Keep exports in the exercise record; reports contain sensitive facts |

## Evidence & reporting

Use Evidence -> Finding -> Path for every result set.

### Evidence (per executed procedure)

| Field | Content |
|---|---|
| Plan reference | Emulation plan step number and CTI source |
| Technique | ATT&CK ID and procedure variant |
| Implementation | Atomic technique + test number, or CALDERA operation + ability ID, or manual steps |
| Target | Host, agent paw (CALDERA), account, platform, executor |
| Timestamps | Start and completion (UTC), planner and operation ID for CALDERA runs |
| Execution outcome | Succeeded / failed / skipped (with the requirement or error that caused it) |
| Facts produced | Traits and values an operation step created (sensitivity noted) |
| Blue evidence | Telemetry reference, alert name and ID, detection quality, time to detect |
| Cleanup | Cleanup run, verification result, agent removed (CALDERA) |

### Finding (per coverage gap)

- Technique and variant, the outcome category, and the gap classification
  (telemetry, collection, detection, tuning, or process).
- Chain consequence: what this step enables next in the actor's flow if
  it stays invisible (state the next documented step, not a hypothetical).
- Scope of the gap: the host classes and platforms where the same result
  was measured, separated from where it is only inferred.

### Path (to coverage)

- The telemetry or analytic change required, with an owner.
- The retest: identical implementation (same test number / ability ID),
  target class, and date.
- Whether the procedure joins the scheduled regression set (Atomic Runner
  schedule or recurring CALDERA lab operation), and at what cadence.

### Coverage reporting rules

| Rule | Reason |
|---|---|
| Report execution and detection as separate columns | A run test is not a detected test |
| State both denominators: executed set and full threat profile | Hides nothing about what was not tested |
| Publish the Navigator layer file with the report | A heatmap image without its layer JSON cannot be re-checked or diffed next cycle |
| Date every score | Coverage decays; an undated layer reads as current forever |
| List lab-only and tabletop-only techniques explicitly | Prevents a plan from silently shrinking to only the easy tests |

## Defence notes

- Detection hypotheses come from ATT&CK technique pages (detection
  guidance and data sources) and from the CTID plan's own notes, written
  before execution — a hypothesis written afterwards explains everything
  and predicts nothing.
- Prefer behaviour analytics over artefact indicators: an atomic that
  uses a fixed file name will be 'detected' by a name rule and missed by
  the actor's renamed variant. Note which kind of analytic fired.
- Use D3FEND alongside ATT&CK when a step is telemetry-only: the fix may
  be a preventive countermeasure, not only a new alert.
- Regression sets are the durable output: a small, safe, scheduled set of
  atomics that re-proves critical detections after every relevant change
  is worth more than a large, one-off emulation.
- Protect emulation infrastructure in the estate's own asset inventory:
  CALDERA server, Atomic test hosts, and exercise C2 endpoints are real
  attack surface while they exist.

## Common mistakes

| Mistake | Consequence | Correct practice |
|---|---|---|
| Running all tests for a technique without -TestNumbers | Unvetted variants execute, including ones with unsuitable defaults | Select one vetted test number at a time |
| Skipping -ShowDetails and YAML review | Payloads, downloads, and persistent changes surprise the operator | Review is a workflow phase, not a preference |
| Skipping -CheckPrereqs | Failures misread as detections ('it was blocked' when it never ran) | Record execution outcome separately; a prerequisite failure is not a block |
| No cleanup, or cleanup without verification | Test artefacts become real persistence and future false alerts | Cleanup plus verification per host, recorded |
| Leaving CALDERA agents deployed | A live C2 channel remains in the estate | Agent inventory, removal, and server confirmation at close |
| Exposing or leaving default credentials on the CALDERA server | The emulation platform becomes the easiest intrusion path | Restrict, rotate, and patch; treat the server as Tier 0 for the exercise duration |
| Seeding unrealistic facts | Chain succeeds past points the actor (and detection) would have reached | Seed only what the plan documents, with a source |
| Using batch planner for a measurement exercise | Parallel execution destroys per-step timing and attribution | Atomic planner for measurement; record the planner in evidence |
| Building a profile from technique lists with no actor source | Generic noise that teaches defenders nothing about a real threat | Start from a named actor, a CTID plan, or documented incident procedures |
| Counting unexecuted techniques as covered because a test exists | Library existence is not estate coverage | Only executed procedures with blue evidence score coverage |
| Inventing a procedure and attributing it to an actor | Fabrication that corrupts CTI and the exercise | If it cannot be sourced, label it a generic technique test or omit it |


### Additional technique rows — identity, cloud, and Linux

| Tactic | Technique | ID | First telemetry to check |
|---|---|---|---|
| Initial Access | Exploit Public-Facing Application | T1190 | WAF and application logs for the in-scope lab application |
| Persistence | Account Manipulation | T1098 | Directory change events for exercise account attributes |
| Persistence | Create Account: Domain Account | T1136.002 | Security 4720-equivalent domain account creation on the DC |
| Privilege Escalation | Valid Accounts: Domain Accounts | T1078.002 | Privileged logon from an unusual workstation for the exercise account |
| Privilege Escalation | Valid Accounts: Cloud Accounts | T1078.004 | Cloud sign-in logs with anomalous location or client for the exercise identity |
| Defence Evasion | Use Alternate Authentication Material | T1550 | Authentication events using the alternate material type under test |
| Discovery | Cloud Infrastructure Discovery | T1580 | Cloud API calls enumerating compute, storage, or network resources |
| Discovery | Permission Groups Discovery: Cloud Groups | T1069.003 | Directory / identity-provider group enumeration by the exercise identity |
| Lateral Movement | Remote Services: SSH | T1021.004 | sshd authentication and session logs on the target Linux host |
| Execution | Command and Scripting Interpreter: Python | T1059.006 | Process creation for the interpreter with the exercise script path |
| Persistence | Scheduled Task/Job: Cron | T1053.003 | Cron file modification and daemon logs on the Linux host |
| Credential Access | Unsecured Credentials: Credentials in Files | T1552.001 | File access to the planted exercise credential file only |
| Collection | Archive Collected Data | T1560 | Archive utility process creation over the exercise staging folder |
| Command and Control | Application Layer Protocol: DNS | T1071.004 | DNS query volume and entropy to the exercise-controlled domain |
| Exfiltration | Exfiltration Over Alternative Protocol | T1048 | Outbound transfer of the exercise file over the tested protocol |
| Impact | Account Access Removal | T1531 | LAB ONLY — account state change events for exercise accounts |
| Discovery | Network Service Discovery | T1046 | Scoped port-scan pattern from the exercise host, rate-limited |
| Discovery | System Network Configuration Discovery | T1016 | Network configuration command lines from the exercise host |
| Execution | Native API | T1106 | EDR API-call telemetry where the product exposes it |
| Defence Evasion | Reflective Code Loading | T1620 | LAB ONLY — EDR memory / loading telemetry for the documented variant |
| Credential Access | Steal or Forge Kerberos Tickets | T1558 | LAB ONLY — Kerberos service ticket requests with anomalous properties |
| Lateral Movement | Exploitation of Remote Services | T1210 | LAB ONLY — target service logs and crash / exploit telemetry |
| Persistence | Office Application Startup | T1137 | LAB / representative host — Office startup persistence artefact creation |
| Privilege Escalation | Abuse Elevation Control Mechanism | T1548 | LAB ONLY — elevation mechanism telemetry for the documented variant |
| Discovery | Process Discovery | T1057 | Process enumeration command lines and API telemetry |
| Discovery | System Service Discovery | T1007 | Service enumeration command lines |
| Collection | Input Capture | T1056 | LAB ONLY — EDR behavioural telemetry; prevention expected |
| Command and Control | Remote Access Software | T1219 | Installation and network telemetry for the exercise remote-access tool |
| Defence Evasion | Signed Binary Proxy Execution | T1218 | See T1218 row in the main catalogue; parent/child anomaly is the signal |
| Execution | Inter-Process Communication | T1559 | LAB ONLY — IPC telemetry where the EDR exposes it |

### CALDERA operation configuration — record every field

| Field | What to record | Why |
|---|---|---|
| Operation name | Name containing the exercise ID and actor profile | Traceability across server, report, and tracker |
| Group | Exact agent group name used | Proves execution stayed inside the authorised group |
| Adversary | Profile name and version / ability list snapshot | A profile edited later must not rewrite history |
| Planner | Planner actually selected for the run | Determines order and attribution quality |
| Fact source | Source name and the facts it seeded | Seeded facts change what the chain proves |
| Obfuscation | Setting used, or explicitly none | Obfuscation is a variant that changes defender visibility |
| Visibility / stealth settings | Operation options as set in the deployed version | Any option affecting agent behaviour belongs in evidence |
| Start / stop | UTC timestamps and operator name | Timing and accountability |
| Report export | Export format and file reference (documented JSON export) | The export is evidence; the summary is not |

### Detection hypothesis — worked pattern per step

| Element | Example pattern (generic, fill from the actual plan) |
|---|---|
| Procedure | The documented variant for the step, in one sentence |
| Expected data source | The ATT&CK data source named for that technique |
| Expected event | The concrete log or EDR event the data source should produce |
| Expected analytic | The named rule or analytic expected to fire, with its ID |
| Expected quality | Technique, tactic, or general — predicted before execution |
| Fallback check | The manual query defenders will run if no alert fires |
| Abort signal | The observation that stops this step (safety or dependency failure) |

Writing the hypothesis in this seven-field form for every step is the
synthesis this skill recommends: it merges the CTID plan structure (sourced
procedure per step) with the VECTR record structure (red outcome and blue
outcome kept separate) and with ATT&CK Evaluations quality grading, so a
single plan document serves execution, measurement, and reporting without
rework.

### Emulation plan patterns (supplement to Workflow Phase 3)

| Plan pattern | Structure | When it fits |
|---|---|---|
| Full actor plan (CTID style) | Initial access through objective, in actor order, sourced per step | Mature team, lab plus representative hosts, multi-day window |
| Micro plan (CTID style) | One compound behaviour (e.g. AD enumeration, webshell use) in depth | Focused detection work, short window, single behaviour class |
| Incident replay | The exact procedures from an internal incident or red team, in their order | Regression after a real event |
| Tactic slice | All testable procedures for one tactic from the threat profile | Detection sprint on one tactic (e.g. Credential Access) |
| Regression set | Fixed small set of safe atomics, scheduled | Continuous validation between exercises |

### Actor selection checklist (supplement to Workflow Phase 1)

| Check | Evidence to record |
|---|---|
| Actor targets this sector or technology | CTI reporting naming the sector / technology |
| Actor procedures are publicly documented in enough detail | Named reports with procedure-level detail, or a CTID plan |
| Actor platforms match the estate | ATT&CK Groups / plan platform list vs estate inventory |
| Procedures are testable safely somewhere in the estate or lab | Per-procedure testability marking from Phase 2 |
| No equally relevant actor is being ignored for fashion | Short note on alternatives considered |

## Self-check

- [ ] Authorization, scope, target hosts / agent group, and stop conditions are recorded before execution.
- [ ] Every procedure traces to a named CTI source or a CTID Library plan.
- [ ] Every atomic YAML and CALDERA ability was read before it ran.
- [ ] Prerequisites were checked and execution outcome is recorded separately from detection outcome.
- [ ] The planner, operation ID, and fact source are recorded for every CALDERA run.
- [ ] Detection hypotheses were written before execution.
- [ ] Cleanup was run and verified, and all agents were removed.
- [ ] Coverage states its denominators and excludes unexecuted techniques.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- MITRE CALDERA documentation (caldera.readthedocs.io): Getting Started (red, blue, and manual engagement flows, agent deployment, adversary selection, operation creation, JSON report export) and Learning the Terminology (agents Sandcat / Manx / Ragdoll, abilities, adversaries and phases, planners, facts, sources, operations, Stockpile).
- Apache / MITRE CALDERA project — governance transition reporting (Apache Incubator entry, December 2025) noted as a check-before-install item, not as operating guidance.
- Red Canary, Atomic Red Team documentation and Invoke-AtomicRedTeam documentation (atomicredteam.io): test YAML structure, ShowDetails / ShowDetailsBrief, CheckPrereqs / GetPrereqs, TestNumbers, Cleanup, PathToAtomicsFolder, and Atomic Runner CSV scheduling.
- MITRE ATT&CK Enterprise — technique, sub-technique, Groups, and detection-guidance content (attack.mitre.org).
- CISA, Best Practices for MITRE ATT&CK Mapping (January 2023) — mapping discipline for behaviour-to-technique assignment.
- MITRE Center for Threat-Informed Defense, Adversary Emulation Library — full plans (APT29, FIN6, FIN7, Carbanak Group, menuPass, OilRig, Sandworm, Turla, Wizard Spider, among others) and micro emulation plans (including Active Directory enumeration and webshell topics).
- MITRE ATT&CK Navigator project documentation — layers, scores, comments, and layer JSON.
- MITRE ATT&CK Evaluations (MITRE Engenuity) — detection categorisation by telemetry and analytic quality.
- MITRE D3FEND — countermeasure mapping for ATT&CK techniques (d3fend.mitre.org).
- SecurityRisk Advisors, VECTR documentation — test-case and outcome tracking model for emulation results over time.
- Microsoft Sysinternals Sysmon documentation — event IDs cited for process creation, image load, process access, registry, and DNS telemetry.

Source credibility ranking used for this skill: official project
documentation (CALDERA, Atomic Red Team / Invoke-AtomicRedTeam, ATT&CK,
Navigator, CTID Library) first; government mapping guidance (CISA)
second; practitioner and vendor material only for context, never as the
sole source for a tool behaviour. Where secondary summaries disagreed
with official documentation on CALDERA terminology or Atomic switches,
the official documentation was followed. Outdated-material note: older
CALDERA documentation versions (2.x terminology pages still indexed)
describe the same core concepts but may differ in UI and API detail from
the 5.x Getting Started documentation; version-specific detail in a plan
must be checked against the deployed server version.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
