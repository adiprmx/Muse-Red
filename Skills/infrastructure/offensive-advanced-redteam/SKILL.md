---
name: offensive-advanced-redteam
description: Plan and run authorized advanced red team operations across the full kill chain with resilient C2, strict OPSEC, and evidence-led reporting.
---
# Advanced Red Team Operations
Simulate a capable adversary end to end — from objective setting to controlled impact — so defenders can prove or improve detection and response.

## Overview
Level: Advanced

Prerequisites & core concepts — read this before planning any operation in this file. The operator is assumed to already hold: (a) working fluency in Windows and Linux administration, Active Directory / Entra ID identity, and TCP/IP networking; (b) hands-on experience with at least one prior penetration test lifecycle end to end; (c) literacy in MITRE ATT&CK Enterprise tactics, techniques, and data sources; (d) familiarity with endpoint and network telemetry at the level of Sysmon, Windows Event Log, Zeek, and an EDR console; and (e) a written authorisation workflow. Core concepts that recur throughout this file: objective-based operations (the business effect is the test, techniques are only the vehicle), adversary emulation (replicating the logic and constraints of a named threat profile, not copying a headline tool), assumed breach (starting inside the perimeter to test detection depth), deconfliction (continuous separation of simulated activity from real incidents via a white cell), detection-aware pacing (controlling noise and tempo so detection measurement stays meaningful), and purple teaming (structured replay where red and blue tune detections together). If any prerequisite is missing, the correct action is a scoped penetration test or a purple exercise first — an advanced operation run without them produces theatre, not measurement.

An advanced red team operation is not a vulnerability scan with louder tools.
It is a bounded simulation of how a real adversary would pursue a defined
business objective against people, process, and technology together.
The value is not the number of hosts touched. The value is the tested path:
which controls fired, which stayed silent, and how long response actually took.

This skill covers operations that span multiple kill-chain stages and days
or weeks of elapsed time. It assumes the team already knows basic network,
endpoint, identity, and web testing. The focus here is orchestration:
choosing objectives, sequencing actions, building command and control that
survives scrutiny, preserving operational security, and converting activity
into findings a defender can act on.

Core principles:
- Objective first, technique second. Every action must serve the objective.
- Emulate behaviour, not headlines. Copy adversary logic, not just tooling.
- Stealth is a budget. Spend noise only where the objective requires it.
- Safety outranks realism. No action may create uncontrolled business harm.
- Evidence outranks anecdote. If it is not logged, it did not happen.
- Deconfliction is continuous. The control team can stop the operation at any time.

An operation succeeds when it answers three questions with proof:
1. Could an adversary reach the objective through this environment?
2. At which points could defenders have seen, stopped, or contained it?
3. What specific change most reduces that risk next time?

Advanced operations differ from routine penetration tests in four ways:
- Duration: they run long enough for defenders to detect patterns, not blips.
- Breadth: they cross network, endpoint, identity, cloud, and human layers.
- Adaptivity: operators change approach when a control blocks the first path.
- Measurement: detection and response times are first-class results.

## When to use
Use this skill when:
- Leadership wants a realistic test of detection and response, not a checklist.
- A prior penetration test found issues but did not test whether anyone notices.
- A new detection stack, SOC process, or incident playbook needs validation.
- A merger, cloud migration, or major architecture change reshaped the attack surface.
- Threat intelligence describes a specific adversary relevant to the organisation.
- The organisation claims crown-jewel protections that have never been challenged.
- Tabletop exercises keep ending in assumptions nobody has tested live.

Do not use this skill when:
- The request is a single-system vulnerability test with no detection goal.
- No written authorisation exists, or the authoriser does not own the systems.
- The environment is safety-critical and no controlled test window exists.
- Defenders have no capacity to observe or respond, so nothing would be learned.
- The goal is to embarrass a team rather than to improve a control.
- Legal, privacy, or labour constraints have not been reviewed for the tactics planned.

Good candidate objectives:
- Reach a defined data store and prove controlled read access to a sample record.
- Obtain the ability to move funds in a test workflow without executing a real transfer.
- Gain administrative control of a defined identity plane and hold it for a set period.
- Plant a marker in an isolated production-adjacent segment and remain undetected.
- Trigger and measure the full incident response process from first alert to containment.

Poor candidate objectives:
- "Get domain admin" with no business meaning attached to that access.
- "Test everything" with no priority, boundary, or success criterion.
- Any objective whose proof requires destroying data or stopping a real service.

## Authorization & scope
Record target, scope, and permission BEFORE any active step.
No reconnaissance, scanning, phishing simulation, or infrastructure setup
against the target begins until this section is complete and signed off.

Authorization record must contain:
- Legal name of the authorising organisation.
- Name, role, and contact for the authoriser.
- Name, role, and contact for the operation lead.
- Name and 24-hour contact for the control team / white cell.
- Written statement that the authoriser owns or may authorise testing of the targets.
- Start date, end date, and permitted hours of activity, with time zone.
- Rules for extending, pausing, or aborting the operation.

Scope record must contain:
- In-scope networks, address ranges, domains, cloud accounts, and tenants.
- In-scope identity providers, user populations, and device classes.
- In-scope applications, data stores, and business processes.
- Explicitly out-of-scope systems, networks, vendors, and data types.
- Third parties whose systems may be touched and their separate permissions.
- Permitted tactic categories and any prohibited tactic categories.
- Data handling rules: what may be viewed, copied, sampled, or must never be touched.
- Impact limits: no destructive actions, no real financial movement, no service outage.
- Emergency stop phrase and the channel on which it will be issued.
- Deconfliction procedure for real incidents occurring during the operation.

Scope questions to resolve in writing:
- Are social engineering simulations permitted, and against whom?
- Are physical access attempts permitted, and at which locations?
- Is persistence permitted, for how long, and on which system classes?
- May operators target executives, or are they a protected population?
- What happens if operators discover evidence of a real prior compromise?
- What happens if an action unexpectedly affects an out-of-scope system?
- Who decides whether a discovered critical weakness is exploited further or reported at once?

Abort conditions — stop immediately and contact the white cell if:
- A real incident is declared in the same environment.
- An action causes unexpected outage, data loss, or safety risk.
- Operators reach systems or data clearly outside the recorded scope.
- Law enforcement or a regulator becomes involved.
- A staff member shows genuine distress from a simulation.
- The white cell issues the emergency stop phrase for any reason.

## Workflow
### Phase 0 — Objective and threat model
1. Meet the sponsor and agree the business objective in one sentence.
2. Identify the crown jewels, decisions, or processes the objective represents.
3. Select an adversary profile whose motives match that objective.
4. Document that profile's typical access, movement, and collection behaviour.
5. Agree success criteria: what proof counts, and what proof is forbidden.
6. Agree failure criteria: what result counts as defenders succeeding.
7. Record assumptions about architecture, controls, and staffing to be tested.
8. Deliver a short operation concept for sponsor approval before building anything.

### Phase 1 — Planning and rules of engagement
9. Draft rules of engagement covering scope, timing, tactics, and limits.
10. Assign roles: lead, operators, infrastructure engineer, scribe, white cell liaison.
11. Build the communications plan: primary channel, fallback channel, check-in cadence.
12. Build the safety plan: rollback steps, cleanup steps, and abort triggers.
13. Build the evidence plan: what will be logged, where, and in whose custody.
14. Schedule deconfliction briefings with the white cell only — not with defenders at large.
15. Confirm legal and privacy review for any human-targeted simulation.
16. Freeze the plan version. Later changes are versioned amendments, not verbal edits.

### Phase 1A — Threat intelligence and adversary profile selection
| Step | Action | Output | Detection relevance |
|---|---|---|---|
| 1A.1 | Collect sector-relevant threat intelligence from ATT&CK Groups, vendor reporting, and ISAC sharing | Candidate group shortlist (3-5) | Prevents generic emulation nobody faces |
| 1A.2 | Score each candidate on motive fit, capability fit, and environment fit | Ranked profile with rationale | Documents why this adversary, not another |
| 1A.3 | Extract the profile's documented techniques into a draft ATT&CK Navigator layer | Technique candidate set with source citations | Every technique traceable to reporting |
| 1A.4 | Remove techniques that violate scope, safety, or data rules; record removals | Constrained technique set | Safety outranks fidelity, recorded explicitly |
| 1A.5 | Agree dwell, tempo, and noise characteristics of the real group (burst vs. low-and-slow) | Pacing profile | Sets detection-aware pacing baseline |
| 1A.6 | Brief sponsor on what the profile does NOT do, to bound expectations | Expectation note in concept doc | Prevents attribution-grade overclaiming |

### Phase 1B — Campaign planning mapped to ATT&CK
| Planning artefact | Contents | Owner | Review gate |
|---|---|---|---|
| Campaign plan | Objective, profile, phase sequence, decision points, fallback paths | Operation lead | Sponsor + white cell sign-off |
| ATT&CK coverage map | Planned technique per tactic, with detection hypothesis per technique | Lead + scribe | White cell checks measurability |
| Noise budget | Per-phase noise allowance (low / medium / high) with justification | Lead | Sponsor accepts residual risk |
| Branch plan | For each phase: continue / pivot / withdraw triggers | Lead | Frozen with plan version |
| Measurement plan | Which timestamps define MTTD / MTTR / dwell per phase | Lead + white cell | Agreed before window opens |
| Rollback plan | Per-system restoration steps rehearsed in lab | Infrastructure engineer | Lab proof attached |

Campaign design rules:
| Rule | Rationale | Failure if ignored |
|---|---|---|
| One primary path, two rehearsed branches | Real adversaries adapt; single-path plans collapse on first block | Operation ends at first working control |
| Every technique has a detection hypothesis written before execution | Converts activity into a testable prediction | Reporting becomes anecdote, not measurement |
| No technique without a cleanup entry created at planning time | Cleanup designed, not improvised | Leftover artefacts after close |
| Objective proof defined as minimum viable evidence | Prevents bulk collection creep | Data-handling breach |
| Decision points scheduled, not ad hoc | Preserves pacing and sponsor control | Tempo drifts into unrealistic speed |

### Phase 1C — Assumed-breach design (when applicable)
Assumed-breach operations start from a granted foothold to test internal detection depth. They do not prove initial-access resistance and must never be reported as if they do.
| Design choice | Options | Consequence to state in report |
|---|---|---|
| Starting position | Standard user workstation / server / cloud identity | Bounds which early-stage controls were untested |
| Starting privilege | Standard user / local admin / service identity | Determines escalation measurement validity |
| Starting knowledge | Black-box internal / partial map / full map | Affects discovery-phase realism |
| Time compression | Real-time dwell / compressed schedule disclosed | Compressed dwell understates low-and-slow detection |
| Notification | White cell only / SOC leadership informed | Informed SOC changes MTTD interpretation |

### Phase 1D — Detection-aware pacing
| Pacing control | Method | Measurement it protects |
|---|---|---|
| Inter-action delay matched to profile | Use profile's documented tempo, not operator convenience | Dwell-time realism |
| Business-hours alignment | Operate when the emulated user population is active | Identity-blending validity |
| Noise budgeting per phase | Louder actions clustered only where objective requires | Per-phase MTTD stays separable |
| Deliberate detection probes | One known-noisy action per phase as a calibration point | Distinguishes blind vs. slow detection |
| Pause-on-alert discipline | When white cell signals an alert fired, log and continue per branch plan, do not accelerate | Prevents unrealistic escalation tempo |
| Weekend / holiday rule | Only if profile is documented to operate then and scope permits | Avoids trivial out-of-hours detection artefacts |

### Phase 1A — Threat intelligence and adversary profile selection
| Step | Action | Output | Detection relevance |
|---|---|---|---|
| 1A.1 | Collect sector-relevant threat intelligence from ATT&CK Groups, vendor reporting, and ISAC sharing | Candidate group shortlist (3-5) | Prevents generic emulation nobody faces |
| 1A.2 | Score each candidate on motive fit, capability fit, and environment fit | Ranked profile with rationale | Documents why this adversary, not another |
| 1A.3 | Extract the profile's documented techniques into a draft ATT&CK Navigator layer | Technique candidate set with source citations | Every technique traceable to reporting |
| 1A.4 | Remove techniques that violate scope, safety, or data rules; record removals | Constrained technique set | Safety outranks fidelity, recorded explicitly |
| 1A.5 | Agree dwell, tempo, and noise characteristics of the real group (burst vs. low-and-slow) | Pacing profile | Sets detection-aware pacing baseline |
| 1A.6 | Brief sponsor on what the profile does NOT do, to bound expectations | Expectation note in concept doc | Prevents attribution-grade overclaiming |

### Phase 1B — Campaign planning mapped to ATT&CK
| Planning artefact | Contents | Owner | Review gate |
|---|---|---|---|
| Campaign plan | Objective, profile, phase sequence, decision points, fallback paths | Operation lead | Sponsor + white cell sign-off |
| ATT&CK coverage map | Planned technique per tactic, with detection hypothesis per technique | Lead + scribe | White cell checks measurability |
| Noise budget | Per-phase noise allowance (low / medium / high) with justification | Lead | Sponsor accepts residual risk |
| Branch plan | For each phase: continue / pivot / withdraw triggers | Lead | Frozen with plan version |
| Measurement plan | Which timestamps define MTTD / MTTR / dwell per phase | Lead + white cell | Agreed before window opens |
| Rollback plan | Per-system restoration steps rehearsed in lab | Infrastructure engineer | Lab proof attached |

Campaign design rules:
| Rule | Rationale | Failure if ignored |
|---|---|---|
| One primary path, two rehearsed branches | Real adversaries adapt; single-path plans collapse on first block | Operation ends at first working control |
| Every technique has a detection hypothesis written before execution | Converts activity into a testable prediction | Reporting becomes anecdote, not measurement |
| No technique without a cleanup entry created at planning time | Cleanup designed, not improvised | Leftover artefacts after close |
| Objective proof defined as minimum viable evidence | Prevents bulk collection creep | Data-handling breach |
| Decision points scheduled, not ad hoc | Preserves pacing and sponsor control | Tempo drifts into unrealistic speed |

### Phase 1C — Assumed-breach design (when applicable)
Assumed-breach operations start from a granted foothold to test internal detection depth. They do not prove initial-access resistance and must never be reported as if they do.
| Design choice | Options | Consequence to state in report |
|---|---|---|
| Starting position | Standard user workstation / server / cloud identity | Bounds which early-stage controls were untested |
| Starting privilege | Standard user / local admin / service identity | Determines escalation measurement validity |
| Starting knowledge | Black-box internal / partial map / full map | Affects discovery-phase realism |
| Time compression | Real-time dwell / compressed schedule disclosed | Compressed dwell understates low-and-slow detection |
| Notification | White cell only / SOC leadership informed | Informed SOC changes MTTD interpretation |

### Phase 1D — Detection-aware pacing
| Pacing control | Method | Measurement it protects |
|---|---|---|
| Inter-action delay matched to profile | Use profile's documented tempo, not operator convenience | Dwell-time realism |
| Business-hours alignment | Operate when the emulated user population is active | Identity-blending validity |
| Noise budgeting per phase | Louder actions clustered only where objective requires | Per-phase MTTD stays separable |
| Deliberate detection probes | One known-noisy action per phase as a calibration point | Distinguishes blind vs. slow detection |
| Pause-on-alert discipline | When white cell signals an alert fired, log and continue per branch plan, do not accelerate | Prevents unrealistic escalation tempo |
| Weekend / holiday rule | Only if profile is documented to operate then and scope permits | Avoids trivial out-of-hours detection artefacts |

### Phase 2 — Infrastructure preparation
17. Design command and control in layers: long-haul, short-haul, and fallback.
18. Separate infrastructure by function so one burn does not burn everything.
19. Prepare redirectors so backend servers are never exposed directly.
20. Configure logging on every infrastructure component the team controls.
21. Test the full chain in a lab that mirrors target egress rules.
22. Prepare payload delivery variants matched to the planned access methods.
23. Prepare cleanup tooling and verify it in the lab before deployment.
24. Record infrastructure inventory in the operation log for later teardown proof.

### Phase 3 — Reconnaissance
25. Collect passive information from public sources without touching the target.
26. Map the external surface: domains, services, cloud exposure, and suppliers.
27. Map the human surface: roles, naming patterns, and public contact routes.
28. Identify likely initial access paths ranked by realism and by noise.
29. Validate passive findings carefully; stale data is the norm, not the exception.
30. Record every reconnaissance source and timestamp in the evidence log.
31. Avoid active probing until the operation window opens, unless explicitly permitted.

### Phase 4 — Initial access
32. Select the access method that best matches the adversary profile.
33. Prepare the lure, exploit path, or credential approach in the lab first.
34. Deliver through the approved channel and within the approved window.
35. On first foothold, stabilise: confirm host identity, user context, and egress.
36. Take the minimum host snapshot needed for evidence, then pause and assess.
37. Decide: continue, pivot to a quieter method, or withdraw and retry later.
38. Log time-to-foothold precisely; defenders' clocks will be compared to it.

### Phase 5 — Establishment and internal discovery
39. Establish a resilient foothold proportionate to the objective, nothing more.
40. Enumerate the local host: identity context, privileges, protections, and tooling present.
41. Enumerate reachable network segments and naming services passively first.
42. Identify where the objective lives and which identities can reach it.
43. Build an internal map from observed facts, marking unknowns explicitly.
44. Prefer living-off-the-land discovery early; custom tooling raises detection surface.
45. Reassess OPSEC after discovery: what did these actions look like to a defender?

### Phase 6 — Privilege escalation and lateral movement
46. Choose escalation paths that match the profile and the control gaps observed.
47. Test each escalation on one host before reusing it anywhere else.
48. Move laterally in small steps, validating access and logging each hop.
49. Separate movement credentials from collection credentials where possible.
50. Avoid touching every reachable host; breadth without purpose is just noise.
51. Track a live path diagram: nodes, edges, credentials, and timestamps.
52. If a path stalls, record why — a working control is a finding, not a failure.

### Phase 7 — Persistence (only if in scope)
53. Select persistence matched to the dwell time the objective requires.
54. Use the least intrusive mechanism that survives the expected reboot or rotation.
55. Register every persistence mechanism in a dedicated cleanup register at creation time.
56. Test persistence recovery once, in a controlled way, and log the result.
57. Never leave persistence whose removal steps have not been rehearsed.
58. Set an expiry: persistence is removed at operation end or earlier, without exception.

### Phase 8 — Objective execution
59. Approach the objective through the path built in earlier phases.
60. Execute the minimum action that proves the objective — sample, marker, screenshot.
61. Do not copy bulk data. Prove access with the smallest defensible sample.
62. Record exact timestamps, identities used, and systems touched at the objective.
63. Notify the white cell through the agreed channel as soon as proof is secured.
64. Freeze further action at the objective unless the sponsor pre-approved extension.

### Phase 9 — Controlled exfiltration simulation (only if in scope)
65. Use a benign marker file or synthetic data set created for the operation.
66. Move it through the planned egress channel at realistic, throttled pace.
67. Measure whether egress controls alert, block, or silently allow the transfer.
68. Stop at the agreed volume. The channel is proven; bulk transfer proves nothing more.
69. Delete simulated exfiltrated material from team infrastructure after reporting.

### Phase 10 — Cleanup, handover, and reporting
70. Remove persistence, accounts, tools, and artefacts using the cleanup register.
71. Verify cleanup host by host with the white cell, not by assumption.
72. Tear down infrastructure in reverse order of sensitivity.
73. Preserve the operation log, evidence store, and path diagram for reporting.
74. Brief defenders with timestamps so they can correlate against their own telemetry.
75. Deliver findings as Evidence -> Finding -> Path, with remediation owners proposed.
76. Run a joint lessons-learned session and agree retest criteria and timing.

### Phase 11 — Purple-team handoff and replay
77. Freeze the red timeline and export the technique list with ATT&CK IDs before any joint session.
78. In the joint session, replay each technique in order while defenders watch live telemetry.
79. For each technique record the purple outcome: detected live / detected on replay / still blind.
80. Tune one detection per blind technique during the session; re-run the identical technique immediately.
81. Record the tuned detection's false-positive behaviour against the benign baseline workload.
82. Agree which tuned detections enter production, which enter hunt-only mode, and their review dates.
83. Document techniques deliberately not replayed (safety or scope) and the compensating hunt proposed.

| Purple replay record field | Example content (illustrative) |
|---|---|
| Technique | Valid Accounts (T1078) — cloud console logon |
| Red timestamp | Operation day 3, 10:14 (operation time zone) |
| Blue live result | No alert; log present in IdP audit |
| Replay result | Alert fires after correlation rule enabled |
| Tuned analytic | Impossible-travel + first-seen ASN correlation |
| Retest outcome | Detected in 4 minutes on re-run |
| Residual gap | Service-principal logons still unalerted; hunt created |

### Phase 12 — Measurement and reporting of detection outcomes
84. Compute per-phase MTTD: first defender-visible event timestamp minus first operator action timestamp for that phase.
85. Compute per-phase MTTR / MTTC: containment action timestamp minus detection timestamp, using defender records only.
86. Separate three outcome classes for every step: prevented, detected-and-acted, detected-but-not-acted, not detected.
87. Report dwell time per segment, not only total dwell; a single total hides where detection failed.
88. Report detection source per step: which telemetry or human report first surfaced it.
89. Report near-misses: events logged but never alerted or triaged — these are tuning findings, not tooling failures.
90. Attach the measurement table to the report; narrative without the table is not accepted.

| Metric | Definition | Source of truth | Common distortion to avoid |
|---|---|---|---|
| MTTD per phase | Detection time minus phase start | Defender SIEM / ticketing timestamps | Using operator log as detection time |
| MTTC per phase | Containment time minus detection time | IR ticket / EDR isolation record | Counting alert acknowledgement as containment |
| Dwell time | Objective time minus initial access time | Correlated red + blue timeline | Excluding weekends the SOC was unstaffed without noting it |
| Detection coverage | Techniques detected / techniques executed | Purple replay record | Counting log presence as detection |
| Alert fidelity | True operation alerts / total alerts in window | SOC triage records | Ignoring alerts closed as benign |
| Escalation latency | Time from first alert to incident declaration | IR records | Backdating declaration to first alert |

### Worked walkthrough — Emulation and detection: valid-account path to a finance data store (lab-to-live pattern)
This walkthrough is a complete, bounded example of how one objective is planned, executed, measured, and replayed. It is illustrative of method; host names and times are synthetic lab values.

| Step | Operator action (concept level) | ATT&CK | Telemetry defenders should see | Analytic idea | Purple outcome (illustrative) |
|---|---|---|---|---|---|
| 1 | White cell grants assumed-breach foothold: standard user on workstation WS-LAB-04 | — (starting position) | Logon Type 10 / IdP sign-in, host inventory | Baseline: new logon session for dormant workstation | N/A — starting condition |
| 2 | Passive internal discovery: directory queries for finance group membership and share names, throttled over 40 minutes | Discovery T1087.002, T1135 | LDAP query volume from workstation, DC event 4661 / directory access where audited | Workstation LDAP query rate > baseline for role; first-seen share enumeration | Logged, not alerted — hunt created |
| 3 | Authenticate to file server with granted user (no privilege escalation attempted) | Valid Accounts T1078.002 | SMB logon 4624 Type 3, share access 5140 | First-seen user-to-server pairing for finance share | Logged, not alerted |
| 4 | Open the designated marker record only; photograph proof with host + clock in frame | Collection T1005 | File access 4663 on marker object where SACL set | Single-object access by non-finance user outside change window | Alerted via DLP canary rule in 11 min |
| 5 | Stage marker copy in workstation temp folder; no exfiltration (out of scope for this objective) | Collection T1074.001 | FileCreate (Sysmon 11) in temp path | Finance-marked file appearing on non-finance host | Not detected — memory / file hunt proposed |
| 6 | White cell declares objective proven; operators freeze, begin cleanup per register | — | Cleanup actions logged | — | Objective met; MTTD (step 4) 11 min, steps 2-3 blind |

Lessons the walkthrough is designed to surface:
- Identity and share-access logging existed but no correlation analytic joined them; the fix is a correlation rule, not a new sensor.
- The canary / DLP control was the only alerting control — single-point detection is a finding even when it fires.
- Discovery throttling did not defeat logging; it defeated only volume-based alerting, which is why behaviour-based baselining is recommended.
- The purple replay re-ran step 2 with the new LDAP baseline analytic enabled and it alerted in 6 minutes, proving the tuning closed that specific gap.

### Phase 11 — Purple-team handoff and replay
77. Freeze the red timeline and export the technique list with ATT&CK IDs before any joint session.
78. In the joint session, replay each technique in order while defenders watch live telemetry.
79. For each technique record the purple outcome: detected live / detected on replay / still blind.
80. Tune one detection per blind technique during the session; re-run the identical technique immediately.
81. Record the tuned detection's false-positive behaviour against the benign baseline workload.
82. Agree which tuned detections enter production, which enter hunt-only mode, and their review dates.
83. Document techniques deliberately not replayed (safety or scope) and the compensating hunt proposed.

| Purple replay record field | Example content (illustrative) |
|---|---|
| Technique | Valid Accounts (T1078) — cloud console logon |
| Red timestamp | Operation day 3, 10:14 (operation time zone) |
| Blue live result | No alert; log present in IdP audit |
| Replay result | Alert fires after correlation rule enabled |
| Tuned analytic | Impossible-travel + first-seen ASN correlation |
| Retest outcome | Detected in 4 minutes on re-run |
| Residual gap | Service-principal logons still unalerted; hunt created |

### Phase 12 — Measurement and reporting of detection outcomes
84. Compute per-phase MTTD: first defender-visible event timestamp minus first operator action timestamp for that phase.
85. Compute per-phase MTTR / MTTC: containment action timestamp minus detection timestamp, using defender records only.
86. Separate three outcome classes for every step: prevented, detected-and-acted, detected-but-not-acted, not detected.
87. Report dwell time per segment, not only total dwell; a single total hides where detection failed.
88. Report detection source per step: which telemetry or human report first surfaced it.
89. Report near-misses: events logged but never alerted or triaged — these are tuning findings, not tooling failures.
90. Attach the measurement table to the report; narrative without the table is not accepted.

| Metric | Definition | Source of truth | Common distortion to avoid |
|---|---|---|---|
| MTTD per phase | Detection time minus phase start | Defender SIEM / ticketing timestamps | Using operator log as detection time |
| MTTC per phase | Containment time minus detection time | IR ticket / EDR isolation record | Counting alert acknowledgement as containment |
| Dwell time | Objective time minus initial access time | Correlated red + blue timeline | Excluding weekends the SOC was unstaffed without noting it |
| Detection coverage | Techniques detected / techniques executed | Purple replay record | Counting log presence as detection |
| Alert fidelity | True operation alerts / total alerts in window | SOC triage records | Ignoring alerts closed as benign |
| Escalation latency | Time from first alert to incident declaration | IR records | Backdating declaration to first alert |

### Worked walkthrough — Emulation and detection: valid-account path to a finance data store (lab-to-live pattern)
This walkthrough is a complete, bounded example of how one objective is planned, executed, measured, and replayed. It is illustrative of method; host names and times are synthetic lab values.

| Step | Operator action (concept level) | ATT&CK | Telemetry defenders should see | Analytic idea | Purple outcome (illustrative) |
|---|---|---|---|---|---|
| 1 | White cell grants assumed-breach foothold: standard user on workstation WS-LAB-04 | — (starting position) | Logon Type 10 / IdP sign-in, host inventory | Baseline: new logon session for dormant workstation | N/A — starting condition |
| 2 | Passive internal discovery: directory queries for finance group membership and share names, throttled over 40 minutes | Discovery T1087.002, T1135 | LDAP query volume from workstation, DC event 4661 / directory access where audited | Workstation LDAP query rate > baseline for role; first-seen share enumeration | Logged, not alerted — hunt created |
| 3 | Authenticate to file server with granted user (no privilege escalation attempted) | Valid Accounts T1078.002 | SMB logon 4624 Type 3, share access 5140 | First-seen user-to-server pairing for finance share | Logged, not alerted |
| 4 | Open the designated marker record only; photograph proof with host + clock in frame | Collection T1005 | File access 4663 on marker object where SACL set | Single-object access by non-finance user outside change window | Alerted via DLP canary rule in 11 min |
| 5 | Stage marker copy in workstation temp folder; no exfiltration (out of scope for this objective) | Collection T1074.001 | FileCreate (Sysmon 11) in temp path | Finance-marked file appearing on non-finance host | Not detected — memory / file hunt proposed |
| 6 | White cell declares objective proven; operators freeze, begin cleanup per register | — | Cleanup actions logged | — | Objective met; MTTD (step 4) 11 min, steps 2-3 blind |

Lessons the walkthrough is designed to surface:
- Identity and share-access logging existed but no correlation analytic joined them; the fix is a correlation rule, not a new sensor.
- The canary / DLP control was the only alerting control — single-point detection is a finding even when it fires.
- Discovery throttling did not defeat logging; it defeated only volume-based alerting, which is why behaviour-based baselining is recommended.
- The purple replay re-ran step 2 with the new LDAP baseline analytic enabled and it alerted in 6 minutes, proving the tuning closed that specific gap.

## Techniques
Techniques are described at family level. Selection always follows the
adversary profile, the scope, and the noise budget for that phase.

### Kill chain technique families
| Stage | Technique family | Purpose | Typical noise | Primary detection surface |
|---|---|---|---|---|
| Recon | Public records and certificate mining | Map external surface passively | None on target | None; source-side only |
| Recon | Public code and document leakage review | Find exposed names and architecture hints | None on target | None; source-side only |
| Access | Spear phishing with staged payload | Gain first user-context foothold | Medium | Mail gateway, user report, endpoint |
| Access | External service exploitation | Foothold via exposed application flaw | Medium-high | WAF, application logs, EDR |
| Access | Valid account use from external login | Foothold via legitimate authentication | Low | IdP anomaly, impossible travel |
| Access | Supply-chain or supplier access path | Enter via trusted third-party route | Low-medium | Vendor account monitoring |
| Establish | Living-off-the-land execution | Run actions with signed native tools | Low | Command-line and script logging |
| Establish | Scheduled or service-based execution | Survive reboot within scope limits | Low | Autorun and service creation logs |
| Escalate | Misconfigured privilege assignment | Gain higher local or domain privilege | Low | Identity and privilege change logs |
| Escalate | Credential material reuse | Use already-present credential artefacts | Medium | LSASS-access and auth anomaly logs |
| Move | Remote management protocol movement | Hop using built-in admin channels | Medium | Network flows, logon type logs |
| Move | File share and deployment mechanism abuse | Hop via trusted distribution paths | Medium | Share access, deployment logs |
| Persist | Account creation or modification | Long-term identity-based return path | Medium | Directory change auditing |
| Persist | Startup and logon mechanism registration | Host-based return after reboot | Low-medium | Autorun monitoring, EDR |
| Collect | Local discovery and staged collection | Gather objective data in one place | Medium | File access auditing, DLP |
| Exfiltrate | Egress over approved business channel | Blend with legitimate traffic patterns | Low | Proxy, CASB, egress DLP |
| Impact | Marker placement / controlled proof | Prove objective without real harm | Low | File integrity, application audit |

### C2 infrastructure design
| Layer | Role | Design rule | Burn response |
|---|---|---|---|
| Long-haul channel | Rare, patient check-in for strategic control | Very low frequency, high jitter | Fall back to secondary domain set |
| Short-haul channel | Interactive tasking during active work | Used only inside approved windows | Retire and rebuild, never reuse |
| Redirector | Fronts backend, filters non-target traffic | Only expected paths and methods pass | Replace address; backend stays hidden |
| Backend server | Tasking, logging, evidence intake | No direct exposure, strict access control | Isolate, snapshot, rebuild from inventory |
| Fallback channel | Recovery if primary channels are blocked | Dormant until activated by operator | Treat activation itself as a log event |
| Staging host | Holds tools separate from C2 backend | One-way delivery where possible | Wipe and decommission after use |

C2 channel selection criteria:
| Criterion | Question to answer | Why it matters |
|---|---|---|
| Egress fit | Does the target allow this protocol and destination type out? | A channel that cannot leave is useless |
| Blend | Does the traffic resemble normal business traffic there? | Odd patterns are the first detection |
| Resilience | Does control survive one node being blocked? | Single points of failure end operations |
| Latency | Is responsiveness enough for the task at hand? | Interactive work and patient work differ |
| Logging | Can the team log every task and result reliably? | Evidence quality depends on it |
| Cost of burn | What is lost if defenders identify this channel? | Protect the backend and the objective |

### OPSEC discipline
| Area | Practice | Failure it prevents |
|---|---|---|
| Timing | Work inside agreed windows, vary patterns within them | Predictable schedules defenders pre-empt |
| Tooling | Prefer native tools; introduce custom tools late and rarely | Signature-based detection on first use |
| Accounts | Separate accounts per function; never reuse personal accounts | One compromise mapping the whole team |
| Infrastructure | Compartment by phase and by sensitivity | One burn exposing every asset |
| Data | Minimise collection; encrypt evidence at rest and in transit | Accidental exposure of target data |
| Communications | Team chatter never on target systems or target channels | Operation details leaking to defenders early |
| Artefacts | Track every file, account, and change in the cleanup register | Leftover access after the operation ends |
| Behaviour | Act like the emulated profile, not like a tester in a hurry | Unrealistic speed giving the simulation away |

OPSEC review questions, asked at every phase change:
- What is the loudest action taken so far, and was it necessary?
- What would a defender reviewing only logs conclude right now?
- Which single artefact, if found, reveals the most about the operation?
- Is the current pace realistic for the profile being emulated?
- What is the withdrawal plan from the current position?

### Persistence selection
| Mechanism class | Dwell fit | Visibility | Cleanup complexity |
|---|---|---|---|
| Identity-based (account or token) | Long | Directory-audited, high if monitored | Low — disable and remove |
| Logon / startup registration | Medium | Autorun telemetry, commonly hunted | Low — remove entry, verify |
| Service or scheduled execution | Medium-long | Service creation events, hunted | Medium — stop, remove, verify |
| Application-level (add-in, rule, webhook) | Long | App audit logs, often overlooked | Medium — owner-assisted removal |
| Firmware or boot-level | Out of scope by default | Very high risk, rarely justified | High — exclude unless explicitly approved |

### Defence evasion awareness (assessment level)
Operators must understand evasion families only to plan realistic paths
and to tell defenders what to hunt. Detail belongs in dedicated skills.
- Log awareness: know which actions create which records before acting.
- Timing evasion: spreading actions so single-event alerting misses the pattern.
- Channel blending: using protocols and destinations the business already uses.
- Identity blending: operating as a plausible user for that host and hour.
- Artefact hygiene: reducing leftover tooling, without tampering with evidence systems.
Tampering with logs, disabling security tooling, or destroying evidence is
prohibited unless the scope explicitly authorises a named test of that control,
with the white cell observing in real time.

### Full ATT&CK tactic map for campaign planning
Every campaign plan maps each intended action to exactly one primary tactic below. Secondary tactic tags are allowed for reporting but the primary tag drives the per-phase MTTD bucket.

| Tactic | ID | Campaign question it answers | Representative technique families (concept level) | Primary telemetry families |
|---|---|---|---|---|
| Reconnaissance | TA0043 | What can be learned without touching the target? | Gather Victim Identity Information T1589, Search Open Websites T1593, Active Scanning T1595 (only when permitted) | Source-side only for passive; WAF / edge logs for active |
| Resource Development | TA0042 | What infrastructure and capabilities must exist first? | Acquire Infrastructure T1583, Establish Accounts T1585, Obtain Capabilities T1588 | Registrar / provider logs (operator-side), defender TI feeds |
| Initial Access | TA0001 | How does the first foothold arrive? | Phishing T1566, Valid Accounts T1078, Exploit Public-Facing Application T1190, Supply Chain Compromise T1195 | Mail gateway, IdP, WAF, EDR process creation |
| Execution | TA0002 | How does code or a command run? | Command and Scripting Interpreter T1059, User Execution T1204, Scheduled Task/Job T1053 | Sysmon 1, PowerShell 4104, EDR script telemetry |
| Persistence | TA0003 | How is access retained across reboot / rotation? | Scheduled Task T1053.005, Registry Run Keys T1547.001, Create Account T1136, Office Application Startup T1137 | Sysmon 12-14, Security 4698 / 4720, autoruns diff |
| Privilege Escalation | TA0004 | How is higher privilege obtained? | Abuse Elevation Control Mechanism T1548, Exploitation for Privilege Escalation T1068, Valid Accounts T1078 | Security 4672, EDR privilege telemetry, IdP privilege grants |
| Defense Evasion | TA0005 | How is visibility or enforcement reduced? | Impair Defenses T1562, Obfuscated Files or Information T1027, Masquerading T1036, Process Injection T1055 | EDR tamper events, Sysmon 25, AMSI / ETW health |
| Credential Access | TA0006 | How are secrets obtained? | OS Credential Dumping T1003, Steal or Forge Kerberos Tickets T1558, Brute Force T1110 | Sysmon 10 (LSASS access), Security 4768/4769 anomalies, EDR credential-theft rules |
| Discovery | TA0007 | How is the internal environment mapped? | Account Discovery T1087, Remote System Discovery T1018, Network Share Discovery T1135, System Information Discovery T1082 | LDAP telemetry, Sysmon 1/3, DC directory-access auditing |
| Lateral Movement | TA0008 | How is reach extended to other systems? | Remote Services T1021 (SMB T1021.002, RDP T1021.001, WinRM T1021.006), Use Alternate Authentication Material T1550 | Security 4624 by logon type, Sysmon 3, firewall flows |
| Collection | TA0009 | How is objective data gathered? | Data from Local System T1005, Data from Network Shared Drive T1039, Archive Collected Data T1560 | File-access auditing (4663), DLP, Sysmon 11 |
| Command and Control | TA0011 | How is control maintained? | Application Layer Protocol T1071, Encrypted Channel T1573, Ingress Tool Transfer T1105 | Proxy / DNS logs, Sysmon 3/22, TLS metadata |
| Exfiltration | TA0010 | How does data leave (simulated only in scope)? | Exfiltration Over C2 Channel T1041, Exfiltration Over Web Service T1567 | Egress proxy, CASB, DLP egress rules |
| Impact | TA0040 | What controlled proof closes the objective? | Inhibit System Recovery T1490 and Data Destruction T1485 are PROHIBITED by default; use marker placement only unless separately authorised with white-cell observation | File integrity, backup console, application audit |

### Technique families by stage — expanded variants, conditions, and detection
Each row is one variant. Conditions state when the variant is realistic for the emulated profile; the detection column is the defender surface that must be measured for that variant. No variant is executed without its detection hypothesis written first (see Phase 1B).

| Stage | Variant | Conditions / preconditions | Chaining notes | Detection surface (telemetry + analytic idea) |
|---|---|---|---|---|
| Access | Spearphishing Attachment T1566.001 | Target population uses the file type daily; mail gateway permits the type | Chains to User Execution T1204.002, then Execution T1059 | Mail gateway verdict + sandbox detonation; Sysmon 1 Office spawning script host / child process; user-report rate |
| Access | Spearphishing Link T1566.002 | Organisation authenticates via web IdP; lookalike risk reviewed legally | Chains to credential capture or session handling only as scoped; then Valid Accounts T1078 | Proxy click telemetry, IdP first-seen ASN / impossible travel, FIDO / phishing-resistant MFA coverage report |
| Access | Valid Accounts: External T1078 (cloud) | Credential obtained via scoped method or granted for assumed breach | Chains to Discovery in cloud control plane, then Collection | IdP sign-in logs (Entra ID SignIns / CloudTrail equivalent), impossible travel, first-seen device |
| Access | Exploit Public-Facing Application T1190 | In-scope application with known, lab-validated flaw class | Chains to web-shell-equivalent marker or service-account context | WAF request anomalies, application error logs, EDR child process of web worker |
| Access | Supply-chain / trusted connection T1199 | Supplier access path explicitly in scope with supplier permission | Chains to Valid Accounts via vendor account | Vendor account monitoring, jump-host session recording, first-seen source for vendor identity |
| Execution | PowerShell T1059.001 | PowerShell not constrained for the user population under test | Chains to Discovery and C2; high base rate — pair with parentage | PowerShell Script Block Logging 4104, AMSI telemetry, Sysmon 1 parent = Office / browser |
| Execution | Windows Command Shell T1059.003 | Ordinary user tooling includes shell access | Chains to LOLBin discovery sequences | Sysmon 1 command-line logging; analytic on shell spawned by non-shell parent |
| Execution | Scheduled Task T1053.005 (execution use) | Task creation permitted for the operating identity | Also Persistence when reboot survival is the goal; register separately | Security 4698, Sysmon 1 for task host, Task Scheduler Operational log |
| Escalate | Kerberoasting concept T1558.003 (credential access overlap) | Service accounts with weak, crackable service ticket encryption in lab-validated scope | Chains offline — no further target contact until a credential is proven in lab | Security 4769 with RC4 (0x17) ticket encryption, unusual SPN request volume per user |
| Escalate | Unconstrained / constrained delegation abuse concept | Delegation misconfiguration confirmed by directory review first | Chains to Lateral Movement as the impersonated identity | Directory change auditing, 4624 with impersonated identity from unusual host |
| Move | SMB / Admin Shares T1021.002 | Admin share reachable; operating identity has admin on target | Chains to Execution via service or task on target host | 4624 Type 3 + 5140 share access + Sysmon 1 service host child on target within short window (correlation) |
| Move | RDP T1021.001 | RDP permitted between segments under test | Chains to interactive Discovery; high visibility — spend noise deliberately | 4624 Type 10, Terminal Services logs, first-seen user-host RDP pairing |
| Move | WinRM T1021.006 | WinRM enabled for administration in the environment | Chains to PowerShell remoting execution telemetry | WinRM Operational log, 4104 on target, Sysmon 1 wsmprovhost child processes |
| Collect | Network Share Discovery + Collection T1135 / T1039 | Shares reachable from operating identity | Chains to staging T1074.001 then simulated exfiltration if scoped | 5140/5145 share access volume, first-seen share per user, DLP content rules on marker |
| C2 | Application Layer Protocol: Web T1071.001 | Egress via proxy is the normal business path | Long-haul vs short-haul separation; see C2 design tables | Proxy destination rarity per host role, beacon-interval regularity analytic, TLS fingerprint inventory |
| C2 | DNS T1071.004 | DNS egress not fully proxied / logged centrally in target design | Low bandwidth; suitable only for long-haul signalling concepts | DNS query volume and entropy per host (Sysmon 22 / resolver logs), first-seen domain |
| Exfiltrate (simulated) | Exfiltration Over Web Service T1567 | Only with synthetic marker data and agreed volume cap | Terminal step; white cell notified before start | CASB upload to first-seen service, DLP egress, proxy bytes-out anomaly per host |

### Objective-based operation archetypes
| Archetype | Objective sentence pattern | Starting position | Proof standard | Primary risk controlled |
|---|---|---|---|---|
| Crown-jewel data access | Prove controlled read of [store] sample without bulk copy | External or assumed breach, per sponsor choice | Marker / single redacted sample + timestamps | Data-handling breach — minimum sample rule |
| Identity-plane control | Obtain and hold [defined admin capability] for [period] | Assumed breach standard user | Capability demonstrated on test object only | Lockout / directory damage — test objects pre-created |
| Financial-process abuse (simulated) | Reach the point where [test transaction] could be submitted, without submitting a real one | Assumed breach finance-adjacent user | Screenshot at pre-submit step + white-cell witness | Real financial movement — hard stop before submit |
| OT-adjacent reachability (marker only) | Place a marker in [isolated segment] and remain undetected for [period] | External | Marker presence verified with segment owner | Safety — no interaction with control systems, ever |
| Detection-process validation | Trigger the full IR process and measure it end to end | Granted foothold + one deliberate noisy action | IR ticket timeline vs operator timeline | Alert fatigue — single calibration action, not a flood |
| Insider-threat simulation | As a [role] insider, access [out-of-role data] using only granted tools | Granted insider identity | Access log + marker proof | Privacy / labour law — legal review mandatory |

### Chaining and branch logic
| Situation | Branch decision | Logging requirement | Defender-measurement note |
|---|---|---|---|
| Primary access path blocked by a control | Record as positive finding; pivot to branch path only if profile would plausibly do so | Log blocking control, evidence, and time | Blocked path counts in coverage denominator |
| Foothold lands on wrong segment / wrong privilege | Pause, reassess against objective map; do not improvise escalation | Log landing context fully | Discovery measurement starts from actual, not intended, position |
| Detection alert confirmed via white cell | Continue per pre-agreed branch (hold tempo; do not accelerate) | Log alert time from defender record | Enables honest MTTC measurement |
| Credential obtained is out-of-scope population | Do not use; report to white cell and continue without it | Log discovery, non-use decision | Scope discipline is itself reported |
| Objective reached earlier than planned | Freeze at objective; notify white cell; do not extend without amendment | Log early-arrival timestamps | Early success does not authorise extra scope |
| Path requires a prohibited tactic to proceed | Stop that path; record as constrained result | Log constraint and its effect | Report distinguishes defender success from scope constraint |

### C2 resilience and failure modes — expanded
| Failure mode | Cause pattern | Operator response (concept) | Defender opportunity it creates |
|---|---|---|---|
| Single domain / address blocked at proxy | No fallback layer designed | Activate pre-built fallback; log activation time | Block event + fallback first-seen destination are both high-value alerts |
| Redirector fingerprinted and blocked | Reused infrastructure across operations | Retire redirector; backend never exposed | Infrastructure reuse links operations — TI finding |
| Beacon regularity detected by analytic | Fixed interval, no jitter matched to profile | Move to profile-realistic jitter / long-haul only | Interval-regularity analytic is a durable detection; report it as such |
| Egress protocol blocked after policy change mid-operation | Environment changed during window | Pause and re-validate egress in coordination with white cell (no blind retry storm) | Retry storms are themselves a detection; discipline preserves measurement |
| Operator error exposes backend address | Direct connection bypassing redirector | Isolate backend, snapshot, rebuild from inventory | Backend address in proxy logs is a critical defender artefact |
| Clock skew between operator and defender logs | Unsynchronised time sources | Halt measurement claims until skew is quantified | Timeline appendix must state skew; unquantified skew invalidates MTTD |

### OPSEC failure case studies — from public post-mortems and reporting
These are generalised lessons drawn from publicly reported incidents and post-mortems. They are included so operators recognise the failure pattern before repeating it, and so defenders know which artefacts historically exposed operations (both criminal and authorised).

| Case pattern | What happened (public record summary) | OPSEC failure | Artefact that exposed it | Lesson for authorised operations |
|---|---|---|---|---|
| SolarWinds / SUNBURST (2020), attributed to APT29 (G0016) | Supply-chain compromise via build-system intrusion; long dwell before discovery by FireEye | (Adversary side) eventual detection via anomalous identity behaviour, not the implant itself | IdP / identity anomaly: unusual MFA device enrolment reported publicly by FireEye and Microsoft | Identity telemetry outlives implant stealth; operations must assume IdP logs are the durable record |
| Capital One breach (2019), public court and regulator records | SSRF against cloud metadata, then broad storage access | Excessive, rapid collection far beyond any plausible single-purpose need | CloudTrail volume and first-seen API patterns | Collection tempo and breadth are detections in themselves; minimum-sample rule is an OPSEC control |
| Target breach (2013), public post-mortems | Entry via HVAC vendor credentials, then movement to POS segment | Trusted third-party path with weak segmentation monitoring | Vendor account used from unusual context; segmentation gap | Supplier paths need the same identity analytics as staff paths |
| Authorised-operation pattern: infrastructure reuse (recurring in vendor red-team retrospectives) | Domains / certificates reused across clients or operations | Cost-saving reuse links operations and burns all of them together | Certificate Transparency logs and passive DNS linking operations | One operation, one infrastructure set; teardown includes certificates and domains |
| Authorised-operation pattern: help-desk confusion (recurring in TIBER-EU / TLPT lessons-learned reporting) | Simulated phishing coincided with a real incident; SOC could not separate them | Deconfliction channel existed but was not staffed at the moment of overlap | White-cell contact delay recorded in exercise log | Deconfliction is a staffed function with a rota, not a phone number on paper |

### Safety and abort criteria — expanded decision table
| Trigger | Immediate action | Who decides | Resume condition |
|---|---|---|---|
| Real incident declared in same environment | Freeze all operator action; preserve logs; contact white cell | White cell lead | White cell confirms separation or operation ends |
| Unexpected outage plausibly linked to an action | Stop the action class; report symptoms with timestamps | Operation lead + white cell jointly | Root cause understood and sponsor accepts resume |
| Out-of-scope system or data reached | Stop, do not explore further, record exactly what was seen | Operation lead | Sponsor amendment in writing, or path abandoned |
| Staff distress from simulation | Stop that simulation thread immediately | White cell | Sponsor + HR / legal review before any similar thread |
| Evidence of prior real compromise discovered | Stop advancing on that thread; preserve evidence untouched | White cell + sponsor | Handed to IR as a real incident; operation re-planned around it |
| Law enforcement / regulator involvement | Full stop | Sponsor / legal | Legal clearance in writing |
| Cleanup step fails on any host | Halt close-out; host stays in register as open | Operation lead | Verified removal with white cell, host by host |
| Measurement integrity lost (clock skew, log loss) | Continue only if sponsor accepts unmeasured operation, recorded | Sponsor | Otherwise pause until logging restored |

### Adversary grounding
Real actor tradecraft for this class, anchored to MITRE ATT&CK Groups and Software. Emulation selects from documented behaviour only; where reporting is thin, the plan says so instead of inventing procedure detail.

| Group (ATT&CK ID) | Documented tradecraft relevant to advanced operations | Techniques most cited in ATT&CK for the group | Emulation value | Detection emphasis it justifies |
|---|---|---|---|---|
| APT29 / Cozy Bear / Midnight Blizzard (G0016) | Long-dwell espionage, supply-chain compromise (SolarWinds), well-resourced identity abuse, cloud and on-prem blending | Valid Accounts T1078, Supply Chain Compromise T1195, Phishing T1566, OS Credential Dumping T1003 | Gold standard for patient, objective-first emulation in government / NGO-like targets | IdP anomaly detection, MFA enrolment auditing, supply-chain integrity |
| APT28 / Fancy Bear / Forest Blizzard (G0007) | Credential phishing at scale, VPN / edge exploitation, rapid exploitation of public vulnerabilities | Spearphishing T1566.002/.003, Exploit Public-Facing Application T1190, Valid Accounts T1078 | Tests edge-device and credential-harvesting resilience | Edge device logging, credential-phishing-resistant MFA |
| FIN7 / Carbon Spider (G0046) | Financially motivated, highly organised; front-company history; POS and later ransomware-adjacent operations; strong social engineering | Phishing T1566, Command and Scripting Interpreter T1059, Remote Services T1021 | Best fit for retail / hospitality / finance objective emulation | Mail + endpoint correlation, service-account monitoring |
| Lazarus Group (G0032) | State-linked, financially motivated operations including cryptocurrency theft and destructive elements historically | Phishing T1566, Supply Chain Compromise T1195, Data Destruction T1485 (historical, never emulated destructively) | Tests financial-process and supplier controls; destructive elements are described, never executed | Financial workflow controls, supplier verification |
| Volt Typhoon (G1017) | Pre-positioning in critical infrastructure using living-off-the-land techniques, minimal custom tooling | Valid Accounts T1078, Living-off-the-land via T1059 / T1047 families, Discovery T1018 | Tests LOTL detection — the hardest discovery problem | LOLBin baselining, edge-device credential hygiene |
| Scattered Spider / Octo Tempest (G1015) | Help-desk social engineering, MFA fatigue / SIM-related identity abuse, rapid cloud identity takeover | Phishing T1566, Multi-Factor Authentication Request Generation T1621, Valid Accounts T1078 (cloud) | Tests human identity processes, not just technology | Help-desk verification procedure, IdP conditional access |
| Software: Cobalt Strike (S0154) | Commercial adversary-simulation framework widely abused by real actors; ATT&CK Software page documents broad technique coverage | C2 T1071, Process Injection T1055, Valid Accounts T1078 among many | Using the same framework class as actors is realistic; its default artefacts are also the most hunted | Beacon analytics, named-pipe and process-injection hunts |
| Software: Mimikatz (S0002) | Credential-dumping tool documented across many groups in ATT&CK | OS Credential Dumping: LSASS Memory T1003.001 | Credential-access emulation standard; also the most detected — a calibration point | Sysmon 10 LSASS access analytic, Credential Guard coverage |

Contradiction note (resolved): vendor naming for the same cluster differs (for example APT29 = Cozy Bear = Midnight Blizzard). This file resolves all references to the ATT&CK Group ID as the join key and treats vendor names as aliases only. A second recurring contradiction — whether Lazarus is one group or an umbrella — is resolved by treating G0032 as an umbrella cluster and never attributing a specific procedure to it without a campaign-level source.

Proven-in-the-wild vs lab-only distinction: every technique in the table above is proven in the wild per ATT&CK procedure examples. By contrast, novel chaining invented by the operating team for a specific environment is lab / operation-only until observed — the report must label it as team-devised, not adversary-documented.

### Human-layer operations — design and guardrails
Human-targeted simulation is the highest legal and ethical risk in any operation and requires its own written approval thread, separate from technical scope.

| Simulation type | Approval required | Guardrails | Detection / measurement surface |
|---|---|---|---|
| Phishing simulation (T1566) | Sponsor + legal; population enumerated | No credential harvesting beyond scoped proof; no distressing content; immediate landing-page disclosure after proof where policy requires | Gateway verdict, click / report rates, IdP follow-on telemetry |
| Help-desk social engineering | Sponsor + help-desk leadership via white cell only | No targeting of named individuals without explicit approval; no recording without consent review | Verification-procedure adherence record (white-cell observed) |
| Physical access attempt | Facilities + legal + sponsor; locations enumerated | No tailgating of staff who object; no entry to safety-critical areas; identification carried for challenge | Badge logs, guard challenge record, CCTV review (with permission) |
| Voice phishing (vishing) | Sponsor + legal; numbers enumerated | No financial instruction to real accounts; calls logged by white cell | Recipient report rate, procedure adherence |
| Executive targeting | Explicit sponsor decision recorded (protected population by default) | Separate risk acceptance signature | As per technique used |

Failure modes specific to the human layer:
| Failure | Cause | Prevention |
|---|---|---|
| Simulation coincides with real phishing campaign | No deconfliction check against live mail telemetry | White cell checks live campaigns before each send wave |
| Staff member targeted repeatedly across operations | No cross-operation targeting register | White cell maintains a protected / cooldown register |
| Lure content causes genuine distress | Content not reviewed for distress standard | All lures pass sponsor + HR review before use |
| Results reported by individual name punitively | Report design error | Report by population and rate, never as a name-and-shame list |

### Cloud and identity-plane operations — expanded families
Modern objectives increasingly live in the identity and cloud control planes rather than on a file server. The families below are planned with the same evidence standard.

| Family (concept) | ATT&CK anchor | Preconditions | Telemetry that must be measured | Analytic idea |
|---|---|---|---|---|
| Cloud account discovery | Discovery T1580 / T1087.004 (cloud accounts) | Valid cloud identity in scope | Cloud audit log (CloudTrail / Activity Log / equivalent) API call inventory | First-seen API calls per identity; enumeration burst pattern |
| Cloud storage collection (marker only) | Collection T1530 | Read permission on the marker bucket / container only | Storage access logs + cloud audit | Marker-object read by non-owner identity |
| Persistence via identity federation / app registration | Persistence T1098 (Account Manipulation) family | Permission to register or modify an application — test tenant or test app only | IdP audit: app registration, credential addition, consent grants | New credential on existing app by unusual identity |
| Token / session misuse concept | Valid Accounts T1078 + Steal Application Access Token T1528 (concept level) | Granted test session only; no theft from real users | IdP token-use logs, device / ASN binding | Token used from second device / ASN within session lifetime |
| SaaS inbox rule persistence concept | Persistence T1137 family / T1114.003 (email forwarding rule concepts) | Test mailbox only | Mailbox audit: rule creation events | New forwarding / redirect rule on test mailbox |
| CI/CD pipeline path concept | Supply Chain / Execution via trusted automation | Test repository / test pipeline only | Pipeline audit logs, runner identity logs | Pipeline modification by non-owner; first-seen runner egress |

Cloud-specific safety rules:
- Test tenants and test subscriptions are preferred over production tenants for any persistence or federation change.
- Every cloud change is recorded with its exact revert step at creation time, in the cleanup register.
- Cloud audit log latency is measured and stated; a "not detected" claim is invalid until log latency for that service is known.
- Cost-generating actions require a sponsor-agreed cap; runaway resource creation is an abort trigger.

### Endpoint and network discovery — pacing variants
| Discovery variant | Noise | Information yield | When the profile justifies it | Detection surface |
|---|---|---|---|---|
| Passive only (directory + observed traffic) | Very low | Slow, partial map | Long-dwell profiles (APT29-like) | LDAP / directory telemetry only |
| Throttled active (spread over hours) | Low | Good map, realistic tempo | Default for most operations | Rate-based analytics should still fire on baselining |
| Burst active (minutes) | High | Fast map, unrealistic for patient profiles | Only for smash-and-grab profiles (ransomware affiliates) or as a deliberate calibration probe | Volume alerting; useful as a detection calibration point |
| Living-off-the-land only | Low | Moderate; limited to native tooling views | Volt Typhoon-like LOTL profiles | LOLBin command-line baselining |

### Infrastructure OPSEC — certificate, domain, and hosting hygiene
| Artefact | Hygiene rule | Exposure if ignored |
|---|---|---|
| Domains | Fresh per operation; aged only if profile requires and legally obtained | Passive DNS links operations and clients |
| TLS certificates | Fresh per operation; transparency logs assumed public | CT log search links infrastructure before the operation starts |
| Hosting | Compartmented per layer; no shared backend across operations | One burn maps every operation on the host |
| Redirector rules | Only expected paths / methods forwarded; all else dropped and logged | Scanner traffic reaching the backend fingerprints it |
| Operator access | Separate credentials per operator; full operator-action audit | Unattributable operator actions destroy evidence quality |
| Teardown | Domains released / parked per policy, certificates revoked where applicable, hosts wiped per inventory | Residual infrastructure abused by third parties in the operator's name |

## Tooling
Tooling is described by role. Use the engagement's approved toolset only;
never assume a specific local installation or path.

| Role | Capability needed | Selection notes |
|---|---|---|
| Operation log | Timestamped, append-only activity record | Single source of truth for correlation |
| C2 framework (concept) | Tasking, session management, logging | Choose for logging quality and OPSEC controls |
| Redirector host | Traffic filtering and forwarding | Minimal services, fully logged |
| Passive recon tooling | Public data collection and organisation | No target contact in this phase |
| Network mapper | Host and service discovery when permitted | Rate-limited to scope and window |
| Credential analysis (lab) | Offline analysis of lawfully obtained material | Lab only, never on target systems |
| Visualisation | Path diagram and timeline building | Updated live during the operation |
| Evidence store | Encrypted, access-controlled repository | Chain of custody recorded per item |
| Cleanup verifier | Host checks against the cleanup register | Run jointly with the white cell |

Terminal working practices:
- Keep one terminal per context: infrastructure, target session, and notes.
- Prefix recorded commands with timestamps in the operation time zone.
- Save raw output for key actions; summaries alone are not evidence.
- Name files by date, phase, and host so sorting reconstructs the story.
- Never paste target data into personal notes, chats, or tickets.
- Script repetitive logging, never repetitive exploitation.
- Verify tool versions at operation start and record them in the log.

C2 framework concepts the operator must understand:
- Session model: how agents check in, how tasks queue, how results return.
- Listener model: which component receives connections and what it logs.
- Profile model: how traffic is shaped and which parts defenders can fingerprint.
- Module model: how capabilities load, and what artefacts loading leaves behind.
- Operator model: roles, multi-operator locking, and audit of operator actions.
- Extension model: how community additions are vetted before use in an operation.

### Operator roles and competency matrix
| Role | Core responsibilities | Minimum competency evidence | May NOT do |
|---|---|---|---|
| Operation lead | Objective, plan, branch decisions, sponsor contact | Led or co-led a prior full operation; ATT&CK fluency | Operate and approve own scope changes |
| Operator | Execute planned techniques within noise budget | Demonstrated lab proficiency per technique family | Improvise unplanned techniques without lead approval |
| Infrastructure engineer | C2 layers, redirectors, logging, teardown | Lab-built and tore down the full chain unaided | Hold objective data on infrastructure hosts |
| Scribe | Contemporaneous operation log, timeline, evidence custody | Logging discipline proven in prior exercise | Reconstruct logs from memory after the fact |
| White cell liaison | Deconfliction, stop authority, defender separation | Direct sponsor mandate; staffed rota membership | Leak operation detail to defenders at large |
| Safety observer (physical / human threads) | Distress and safety monitoring with stop authority | Briefed on abort triggers for that thread | Continue a thread after a distress signal |

### Engagement economics and scoping honesty
| Scoping claim | Honest version | Why it matters |
|---|---|---|
| "Full APT emulation in two weeks" | Selected techniques from the profile, executed well, with measurement | Full-profile emulation takes months; overclaiming destroys report credibility |
| "We tested all of ATT&CK" | We tested the listed techniques; coverage map attached | Matrix completion is not an objective |
| "Undetected means undefended" | Undetected on the executed path, in the executed window, at the executed tempo | Detection is path- and tempo-dependent |
| "Detected means secure" | Detected on this path; branch paths and retest results attached | One detection does not generalise |
| Duration under one week for a dwell-based objective | Dwell claims are invalid; restate as access-path validation | Low-and-slow detection cannot be measured in days |

### Second walkthrough — Purple replay of a lateral-movement step (detection tuning in the open)
Context: during the live operation, an SMB lateral-movement step (T1021.002) was logged but not alerted. The purple session replays it openly to build the missing analytic.

| Replay step | Action | Observation | Tuning decision |
|---|---|---|---|
| 1 | Defenders confirm raw events exist: 4624 Type 3 on target, 5140 share access, Sysmon 1 on both hosts | All three present within a 90-second window | Data exists; the gap is correlation, not collection |
| 2 | Red re-executes the identical movement between the same lab-designated hosts | Events reproduce identically | Proof is stable; analytic can be built against it |
| 3 | Blue drafts correlation: 4624 Type 3 + ADMIN$ access + first-seen user-host pair within 5 minutes | Draft fires on replay events | Candidate analytic accepted for testing |
| 4 | Draft run against 14 days of benign admin baseline | Fires 3 times, all legitimate admin tooling from known jump hosts | Add jump-host + admin-tool allowlist scoped by host pair |
| 5 | Red re-executes a third time from a non-jump host | Analytic alerts in 2 minutes | Gap closed for this variant; recorded in coverage matrix |
| 6 | Variant test: same movement via RDP (T1021.001) instead | Not covered by the SMB analytic (expected) | Separate RDP first-seen analytic created; no false claim of general coverage |

Lesson: purple replay converts one blind step into one proven analytic plus an honest statement of what it does not cover. That honesty is the product.

### Retest design
| Retest type | Design | Proves | Does not prove |
|---|---|---|---|
| Same-path retest | Identical technique, identical hosts class | The specific fix works | General coverage |
| Variant retest | Same tactic, different technique | Family-level coverage | Untested families |
| Blind retest | New operation, defenders uninformed beyond white cell | Operational detection under realistic conditions | Anything about unexecuted paths |
| Tabletop retest | Walk the timeline without execution | Process and escalation readiness | Telemetry coverage |

## Evidence & reporting
Reporting follows one chain for every result: Evidence -> Finding -> Path.

Evidence rules:
- Every claim links to a timestamped artefact: log, screenshot, output, or record.
- Timestamps use one time zone throughout, stated on the report cover.
- Screenshots show host, user context, and clock where the finding depends on them.
- Samples are minimal, redacted for personal data, and stored in the evidence store.
- Operator logs and defender telemetry are correlated, not merged or altered.

Finding format:
| Field | Content |
|---|---|
| Title | The control failure or success, in plain language |
| Evidence | Artefact references with timestamps |
| Finding | What the evidence proves, stated without exaggeration |
| Path | The step sequence an adversary used, and where it could break |
| Detection | What fired, what did not, and measured response times |
| Impact | Business meaning if a real adversary reached the same point |
| Recommendation | Specific control change, with a proposed owner |
| Retest | How the fix will be validated and by when |

Path reporting:
- Present the full attack path as numbered steps with timestamps.
- Mark each step: detected, detected late, not detected, or blocked.
- Mark each step's control owner so remediation lands with the right team.
- Include abandoned paths and why they failed — blocked paths are positive findings.
- Separate "could have gone further" analysis from what was actually done.

Severity guidance:
- Rate by objective impact and detection gap together, not by technique novelty.
- A quiet path to the objective outranks a loud path to a minor system.
- A control that detected but was ignored is a process finding, not a tooling finding.
- Repeat findings from prior operations are escalated one level by default.

Deliverables:
1. Executive summary: objective, outcome, and the three most important fixes.
2. Full technical report in Evidence -> Finding -> Path format.
3. Timeline appendix aligning operator and defender clocks.
4. Attack path diagram with detection status per step.
5. Cleanup attestation signed with the white cell.
6. Retest plan with owners and dates.

## Defence notes
This operation exists to make defence measurably better. Design for that.
- Give defenders fair conditions: real telemetry, normal staffing, no planted hints.
- Measure mean time to detect and mean time to contain per phase, not overall.
- The best outcome for the organisation may be the red team failing early.
- Recommend detections for the path actually used, not generic best practice.
- Prioritise detections that catch families of behaviour over single indicators.
- Indicators age fast; behavioural coverage survives the next operation.
- Where a control worked, say so with evidence — defenders need proof of value too.
- Feed every technique used into threat hunting hypotheses for the next quarter.
- Agree which artefacts defenders may keep as training material, and sanitise the rest.
- A retest that only checks the original path invites gaming; vary the retest path.

High-value detection investments this work usually justifies:
- Centralised identity logging with anomaly alerting on logon patterns.
- Command-line and script-block logging retained long enough to hunt retroactively.
- Egress monitoring that baselines destinations per host role.
- Directory change auditing with alerting on privilege group membership.
- A user reporting channel for suspicious messages that is actually staffed.

### Sector notes — how objectives change by environment
| Sector pattern | Objective emphasis | Special constraint |
|---|---|---|
| Financial services | Payment-process integrity, identity-plane control, TLPT-style objectives under DORA where applicable | Regulator frameworks may mandate control-team structure and purple phase |
| Healthcare | Clinical-system reachability (marker only), medical-record store access proof | Patient safety: clinical systems are fragile assets by default; no action that could affect care delivery |
| Critical infrastructure / OT-adjacent | Segmentation proof between IT and OT-adjacent segments | No interaction with control systems; marker and observation only, with segment owner present |
| SaaS / technology | Cloud identity, CI/CD path, customer-tenant separation proof | Multi-tenancy: any cross-tenant proof uses test tenants only |
| Retail / hospitality | POS-adjacent segmentation, service-account hygiene (FIN7 pattern) | Payment data is never-touch tier; proof uses markers in adjacent segments |
| Government / public sector | Long-dwell espionage emulation (APT29 pattern), supply-chain integrity | Classification handling rules govern evidence storage and audience |

### Evidence handling — chain of custody detail
| Custody event | Record required | Verification |
|---|---|---|
| Artefact created | Creator, timestamp, host, hash where applicable | Scribe log entry at creation time |
| Artefact moved to evidence store | Mover, timestamp, destination | Store access log matches scribe entry |
| Artefact viewed by report writer | Viewer, timestamp | Store access log |
| Artefact redacted for report | Redactor, reason, original retained unaltered | Original hash unchanged |
| Artefact shared with vendor (only if authorised) | Approver, recipient, exact items | Authorisation record names the vendor |
| Artefact destroyed at retention end | Destroyer, method, witness (white cell) | Destruction certificate filed with report |

### Detection engineering handoff — what good looks like
| Handoff item | Minimum standard | Anti-pattern |
|---|---|---|
| Technique list | ATT&CK IDs + procedure summary + timestamps per technique | Narrative-only description with no IDs |
| Telemetry map | Per technique: which source saw it, which did not | Single "detected / not detected" flag |
| Tuned analytics | Analytic logic + baseline tested + false-positive notes | Rule name with no logic or test result |
| Hunt hypotheses | One hypothesis per blind technique, with data source named | Generic "hunt for IOCs" |
| Retest plan | Varied path, named owner, date | Same-path-only retest on an announced date |

### Outdated and constrained approaches — flagged honestly
| Approach | Status under current defaults | Note |
|---|---|---|
| Untargeted mass phishing as "red teaming" | Outdated as an advanced-operation method | Measures mail filtering, not adversary emulation; use targeted, profile-matched lures only |
| Single-path, single-C2 design | Outdated | Collapses on first proxy block; layered C2 is the baseline expectation |
| "Get domain admin" as a standalone objective | Outdated framing | No business meaning; restate as the capability or data the privilege protects |
| Log clearing / evidence destruction as a routine step | Prohibited by default | Only as a separately authorised, white-cell-observed control test, if ever |
| Destructive impact techniques (T1485, T1490) as proof | Prohibited by default | Marker placement proves reach without harm; destruction proves nothing extra |

### Glossary — operation terms as used in this file
| Term | Meaning in this file |
|---|---|
| White cell / control team | The small, sponsor-mandated group that knows the operation is running, holds stop authority, and runs deconfliction |
| Noise budget | The per-phase allowance for defender-visible activity, agreed in planning and spent deliberately |
| Burn | Defender identification of an infrastructure element, account, or channel, requiring its retirement |
| Dwell time | Elapsed time between initial access and detection or objective completion, measured per segment |
| Marker | A benign, uniquely identifiable artefact placed or read to prove reach without real impact |
| Calibration probe | A deliberately known-noisy action used to distinguish blind detection from slow detection |
| Branch plan | The pre-agreed continue / pivot / withdraw options at each decision point |
| Cleanup register | The live list of every artefact, account, persistence mechanism, and change, each with its removal step and proof |

### Decision log — template fields
| Field | Content |
|---|---|
| Decision ID and timestamp | Sequential ID, operation time zone |
| Decision | What was decided, in one sentence |
| Options considered | Including the rejected options and why |
| Decider | Named role (lead / sponsor / white cell) |
| Scope effect | None / amendment reference if scope changed |
| Measurement effect | How the decision changes MTTD / coverage interpretation |

## Common mistakes
- Starting with techniques and inventing an objective to justify them afterwards.
- Confusing a penetration test report with a red team report; the audiences differ.
- Building single-node C2 that collapses the first time a proxy blocks it.
- Exposing the backend server directly because redirectors felt like overhead.
- Reusing infrastructure, domains, or accounts across operations or clients.
- Moving fast early and loudly, then claiming stealth for the operation as a whole.
- Collecting far more data than the objective proof requires.
- Leaving persistence, test accounts, or tools behind after the closing meeting.
- Logging from memory at the end of the day instead of contemporaneously.
- Screenshots with no host, user, or time context offered as proof.
- Hiding a scope breach or accidental impact from the white cell.
- Reporting only successes and quietly dropping the paths defenders blocked.
- Treating the SOC as an opponent to humiliate rather than the customer of the work.
- Promising attribution-grade adversary emulation from a two-week exercise.
- Skipping the joint lessons-learned session because the report was delivered.

### Detection outcome reporting — worked measurement table (illustrative)
| Step | Technique | First operator action | First defender-visible event | First alert | Containment | Outcome class |
|---|---|---|---|---|---|---|
| Access | T1566.001 | Day 1 09:02 | Day 1 09:03 (gateway log) | Day 1 09:47 (triage) | Day 1 10:20 (host isolated) | Detected-and-acted |
| Discovery | T1087.002 | Day 1 11:10 | Day 1 11:10 (LDAP log) | None | None | Logged, not detected |
| Movement | T1021.002 | Day 2 08:15 | Day 2 08:15 (4624) | Day 2 08:16 (correlation) | Day 2 08:40 | Detected-and-acted |
| Collection | T1005 | Day 2 09:30 | Day 2 09:30 (4663 canary) | Day 2 09:41 | N/A (objective frozen) | Detected-and-acted |
| C2 | T1071.001 | Day 1 09:20 | Day 1 09:20 (proxy log) | None | None | Logged, not detected |

Reading the table: the operation was not "detected" or "undetected" — it was detected at three steps and blind at two, with MTTD ranging from 1 minute to never. Any report that collapses this into a single verdict has destroyed the measurement the operation was bought to produce.

### Report quality gates
| Gate | Check | Owner |
|---|---|---|
| Timeline integrity | Operator and defender clocks reconciled; skew stated on cover | Scribe + white cell |
| Evidence linkage | Every finding links to at least one artefact ID | Lead |
| Negative results present | Blocked / blind / abandoned paths all present | Lead |
| No overclaim | No attribution, capability, or coverage claim beyond what was executed | Sponsor reviewer |
| Cleanup attestation | Signed host-by-host, not bulk-asserted | White cell |
| Retest specificity | Each recommendation has a retest method and date | Lead + control owners |

### Deconfliction log — required fields
| Field | Purpose |
|---|---|
| Date/time (operation zone) | Correlates operator, defender, and real-incident timelines |
| Reporting party (red / white / SOC) | Separates simulated from real activity |
| Description in neutral terms | Avoids leaking operation detail into general IR channels |
| Systems / identities involved | Enables rapid separation decision |
| Decision (continue / pause thread / full stop) + decider | Auditable control record |
| Follow-up action and owner | Prevents dropped deconfliction items |

### Pre-engagement checklist — extended
| Item | Verified by | Evidence |
|---|---|---|
| Authoriser owns or may authorise every in-scope system, including cloud tenants | Legal / sponsor | Signed authorisation record |
| Third-party / supplier permissions obtained separately where their systems may be touched | Lead | Supplier permission letters filed |
| Data-handling rules reviewed against privacy law for the jurisdictions involved | Legal | Review note in plan |
| Fragile-asset list obtained from operations owners (not assumed) | White cell | Fragile list versioned with plan |
| Insurance / liability position confirmed for the operating organisation | Sponsor | Confirmation in engagement file |
| Real-incident deconfliction rota staffed for the full window, including nights if operating then | White cell lead | Rota attached to plan |
| Emergency stop phrase tested end to end before window opens | Lead + white cell | Test log entry |

### Rules of engagement design — clause-by-clause guide
| Clause | Design decision required | Weak version to reject |
|---|---|---|
| Authorisation | Named legal entity + named authoriser + validity window | "The CISO approved it verbally" |
| Scope | Enumerated networks, tenants, identities, applications + explicit exclusions | "Test the corporate environment" |
| Permitted tactics | Categories permitted, categories prohibited, categories requiring real-time white-cell approval | Unbounded "any technique" |
| Timing | Window, hours, time zone, blackout periods | No timing clause at all |
| Data handling | View / sample / never-touch tiers per data class | "Do not steal data" with no tiers |
| Impact limits | Named prohibitions (no destruction, no real transfer, no outage) + fragile assets | Generic "avoid damage" |
| Deconfliction | Staffed rota, channel, response SLA, real-incident precedence | A single phone number |
| Stop conditions | Enumerated triggers + stop phrase + who may invoke | "Stop if something goes wrong" |
| Evidence & retention | Store, custody, retention period, disposal method | Unstated |
| Reporting & disclosure | Audience, classification, vendor-sharing permissions | Unstated |
| Extension / amendment | Versioned written amendment only | Verbal scope growth |

### Final reporting — executive summary structure
| Section | Content rule |
|---|---|
| Objective and outcome | One sentence each; outcome stated as proven / partially proven / not proven with evidence reference |
| What defenders caught | Each detected step with its MTTD; credit given with evidence |
| What defenders missed | Each blind step with the telemetry that existed and the analytic that would close it |
| The three fixes that matter most | Ranked by risk reduction, each with an owner and a retest method |
| What was not tested | Explicit list — scope exclusions, prohibited tactics, unexecuted branches |
| Cleanup and attestation | Register closed, white-cell signed, retention and disposal dates stated |

## Self-check
Before closing an operation, confirm each item in writing:
- [ ] Authorization record is complete, signed, and stored with the report.
- [ ] Scope, out-of-scope list, and abort conditions were recorded before any active step.
- [ ] The objective, success criteria, and failure criteria are stated in one place.
- [ ] Every phase of the workflow was logged with timestamps in one time zone.
- [ ] C2 infrastructure inventory exists and teardown is verified, not assumed.
- [ ] Every persistence mechanism appears in the cleanup register with removal proof.
- [ ] Evidence supports every finding, in Evidence -> Finding -> Path order.
- [ ] Detection status is marked for every step of the attack path.
- [ ] Blocked and abandoned paths are reported, not only successful ones.
- [ ] Data collected is minimal, redacted, encrypted, and scheduled for disposal.
- [ ] Cleanup was verified jointly with the white cell, host by host.
- [ ] Recommendations name a specific control change and a proposed owner.
- [ ] A retest plan exists, and its path will differ from the original.
- [ ] No artefact, account, or access from this operation remains in the target.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

### Operation close-out — final sequence
| Order | Action | Proof |
|---|---|---|
| 1 | Freeze operator activity; final timeline export | Timeline file hash in scribe log |
| 2 | Execute cleanup register top to bottom | Per-item removal proof |
| 3 | Joint host-by-host verification with white cell | Signed attestation |
| 4 | Infrastructure teardown in reverse sensitivity order | Teardown log vs inventory |
| 5 | Defender briefing with correlated timeline | Briefing attendance + materials filed |
| 6 | Report delivery + purple replay scheduling | Delivery receipt |
| 7 | Lessons-learned session; retest dates agreed | Session record filed with report |

Retest dates are tracked as commitments, not aspirations: each date has a named owner, a defined varied path, and a pass condition written before the original operation closes.

## Sources & references
- MITRE ATT&CK Enterprise — Tactics (TA0043, TA0042, TA0001, TA0002, TA0003, TA0004, TA0005, TA0006, TA0007, TA0008, TA0009, TA0011, TA0010, TA0040) and Techniques T1566, T1078, T1190, T1195, T1199, T1059, T1053, T1547, T1136, T1137, T1548, T1068, T1562, T1027, T1036, T1055, T1003, T1558, T1110, T1087, T1018, T1135, T1082, T1021, T1550, T1005, T1039, T1560, T1071, T1573, T1105, T1041, T1567, T1621, T1074 — attack.mitre.org (technique and tactic pages, data sources, and detection guidance).
- MITRE ATT&CK Groups — APT29 (G0016), APT28 (G0007), FIN7 (G0046), Lazarus Group (G0032), Volt Typhoon (G1017), Scattered Spider (G1015); Software — Cobalt Strike (S0154), Mimikatz (S0002) — attack.mitre.org/groups and /software.
- NIST SP 800-115, Technical Guide to Information Security Testing and Assessment — authorisation, planning, and reporting structure for security testing.
- NIST CSRC Glossary (CNSSI 4009-2022 definitions) — red team, blue team, white team definitions.
- ECB TIBER-EU Framework (updated February 2025, aligned with DORA TLPT) and DORA Articles 26-27 — control-team model, threat-intelligence-based red teaming, mandatory purple teaming in TLPT.
- OSFI Intelligence-led Cyber Resilience Testing (I-CRT) Framework — control and coordination requirements for threat-led testing in systemically important institutions.
- Microsoft Defender / Sysmon documentation (Microsoft Learn) — Sysmon event IDs 1, 3, 7, 10, 11, 12-14, 22, 25; Windows Security events 4624, 4663, 4698, 4720, 4768, 4769, 5140, 5145.
- FireEye / Mandiant and Microsoft reporting on the SolarWinds / SUNBURST supply-chain compromise (2020) — identity-anomaly detection lessons.
- Public post-mortem and regulator material on the Capital One (2019) and Target (2013) breaches — collection-tempo and third-party-path lessons, generalised to patterns.
- SigmaHQ Sigma rule repository (as a detection index only) — correlation patterns for logon, share-access, and LDAP discovery analytics referenced at concept level.


---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
