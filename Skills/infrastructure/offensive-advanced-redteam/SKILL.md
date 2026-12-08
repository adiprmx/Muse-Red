---
name: offensive-advanced-redteam
description: Plan and run authorized advanced red team operations across the full kill chain with resilient C2, strict OPSEC, and evidence-led reporting.
---
# Advanced Red Team Operations
Simulate a capable adversary end to end — from objective setting to controlled impact — so defenders can prove or improve detection and response.

## Overview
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
