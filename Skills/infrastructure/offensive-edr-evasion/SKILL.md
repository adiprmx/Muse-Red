---
name: offensive-edr-evasion
description: Assess EDR visibility on owned lab systems by mapping evasion technique families to preconditions and the detection surfaces defenders can validate.
---
# EDR Evasion
Test what endpoint detection can actually see — technique family by technique family — so blind spots are proven in a lab and fixed, not assumed away.

## Overview
Endpoint detection and response products observe userland and kernel activity
through hooks, callbacks, telemetry providers, and behavioural analytics.
EDR evasion research, done lawfully, asks a narrow question: for a given
technique family, what does the sensor see, what does it miss, and what
detection would close the gap?

This skill is a methodology for authorised assessment on owned lab systems.
It works at concept and proof level: technique families, preconditions, and
detection surfaces. It deliberately contains no ready-to-run bypass code.
A proof in this skill means a minimal, reversible lab demonstration that a
telemetry gap exists — for example, showing that a sensor records one route
to an operating system service but not an equivalent route — paired with the
log evidence that proves the gap and the detection idea that would close it.

Why this work matters:
- Vendors claim coverage in categories; only testing shows coverage in fact.
- Attackers study the same public technique families defenders study.
- A sensor that is present but blind to a family creates false confidence.
- Detection engineering improves fastest against concrete, reproduced gaps.
- Lab proof lets defenders tune rules without learning from a real incident.

Core principles:
- Lab first, always. Evasion proofs run on owned, isolated lab systems.
- One variable at a time. Change the technique, keep the host and goal fixed.
- Measure the sensor, not the story. The result is what telemetry shows.
- Every evasion proof must ship with its detection surface analysis.
- Reversibility is mandatory. The lab host must return to a known clean state.
- No proof is complete until the same action is repeated with the sensor
  in its normal production-equivalent configuration and the result recorded.

The assessment answers three questions per technique family:
1. What must already be true on the host for this family to be attempted?
2. What does the technique family change about how activity reaches the OS?
3. What could a defender observe — in hooks, callbacks, ETW-style telemetry,
   kernel events, memory scans, or behaviour — to detect it anyway?

## When to use
Use this skill when:
- Validating EDR coverage claims before purchase, renewal, or rollout.
- Building or tuning detections for a SOC or detection engineering team.
- Running an authorised red team operation where endpoint visibility is a goal.
- Investigating why a test payload was or was not alerted on in a lab.
- Comparing two sensor configurations, policy modes, or product versions.
- Training defenders on how userland and kernel telemetry actually differ.
- Checking whether a new tamper-protection or blocking mode changes visibility.

Do not use this skill when:
- The target system is not owned by the assessor or covered by written permission.
- The goal is to deploy an implant on a production system without detection.
- The environment cannot be isolated, snapshotted, and restored.
- The request asks for ready-to-run bypass code for operational use.
- The sensor belongs to a third party who has not agreed to the test.
- Success would require disabling a safety, medical, or industrial control.

Suitable lab goals:
- Prove whether direct and indirect routes to a system service differ in telemetry.
- Prove whether a sensor notices a process claiming a different parent.
- Prove whether userland hook removal changes what the sensor reports.
- Prove whether memory-backed execution is scanned, and at which trigger points.
- Prove whether tamper attempts themselves generate the alerts the vendor promises.

Unsuitable goals:
- Producing a reusable evasive implant for use outside the lab.
- Testing on employee endpoints to "see if anyone notices" without authorisation.
- Combining evasion families into a full intrusion chain against production.

## Authorization & scope
Record target, scope, and permission BEFORE any active step.
No sensor is touched, no proof is executed, and no configuration is changed
until this section is complete for the specific lab systems involved.

Authorization record must contain:
- Name and role of the authoriser, and proof they own the lab systems.
- Lab host identifiers, operating system versions, and snapshot identifiers.
- EDR product, version, policy mode, and configuration under test.
- Technique families in scope, named explicitly, one by one.
- Technique families explicitly out of scope.
- Permitted sensor interaction: observe only, or policy change allowed for the test.
- Whether blocking-mode tests are permitted, or detection-only mode is required.
- Network isolation statement for the lab and its permitted egress, if any.
- Data rules: only synthetic test artefacts and marker data may be used.
- Restoration procedure and the person who verifies the host is clean afterwards.
- Start and end dates for the assessment window.

Scope boundaries to state in writing:
- Lab hosts only — production endpoints are never evasion test subjects.
- No real malware samples; use benign proof artefacts that mimic one behaviour.
- No credential theft, collection, or exfiltration behaviour in any proof.
- No persistence beyond the single test run unless separately authorised.
- No testing against cloud tenant controls from the lab host unless in scope.
- Vendor support involvement, if any, and what may be shared with the vendor.

Abort conditions — stop and restore the snapshot if:
- A proof behaves unexpectedly outside its single intended behaviour.
- The sensor or host becomes unstable, unbootable, or unmanageable.
- Telemetry shows activity touching anything outside the lab segment.
- The proof artefact cannot be removed with the rehearsed cleanup steps.
- Anyone asks the team to move the proof onto a non-lab system.

## Workflow
### Phase 0 — Lab and baseline preparation
1. Build or select an isolated lab host owned by the assessor.
2. Install the operating system and sensor versions matching production policy.
3. Snapshot the host in a clean, fully patched, sensor-healthy state.
4. Verify the sensor reports healthy and is receiving policy and updates.
5. Run a benign baseline workload: normal logon, browsing of local files,
   office-style document open, and a script the business commonly runs.
6. Export baseline telemetry and confirm where each event type is stored.
7. Record the baseline: which events appear, with what latency, in which console.
8. Prepare benign proof artefacts, each demonstrating exactly one behaviour.

### Phase 1 — Control test: the visible route
9. For the behaviour under study, execute it first by the most ordinary route.
10. Confirm the sensor records it: note event fields, severity, and latency.
11. Save the control evidence. Without a control, a later gap proves nothing.
12. If the control itself is invisible, stop: the finding is a basic telemetry
    gap, and evasion analysis for that family is unnecessary.

### Phase 2 — Technique family selection
13. Pick one technique family from the in-scope list.
14. Write its hypothesis: what the sensor is expected to miss, and why.
15. Write its preconditions: privileges, prior access, and host state required.
16. Write its detection surfaces in advance: where a defender could still see it.
17. Define the proof's single observable success condition before running it.
18. Define cleanup steps for the proof and rehearse them on the snapshot.

### Phase 3 — Proof execution
19. Restore the clean snapshot so each family starts from the identical state.
20. Execute the proof once, at normal speed, with full local logging enabled.
21. Do not stack families. If a proof needs two families, record that as a
    separate, explicitly labelled combined test after single-family results.
22. Observe the host directly: process tree, memory layout claims, and handles,
    using ordinary administrative tooling.
23. Note exact timestamps for every step in the assessment log.

### Phase 4 — Telemetry comparison
24. Export sensor telemetry for the proof window and the control window.
25. Compare field by field: process, parent, command line, image path, signer,
    memory events, thread events, and network events where relevant.
26. Record three outcomes separately: alerted, logged silently, or absent.
27. Check secondary sources: OS event logs, sensor local logs, and cloud console.
28. Have a second assessor reproduce the result from the clean snapshot.
29. If results differ between runs, investigate configuration drift before
    claiming any gap; inconsistent results are a finding about the lab, too.

### Phase 5 — Detection surface analysis
30. For each family, list every surface where the activity remained visible.
31. Rank surfaces by reliability: kernel and callback telemetry usually outrank
    userland hooks, which the technique itself may have altered.
32. Draft the detection the team would write from the strongest surface.
33. Test the draft detection against the baseline workload for false positives.
34. Record the trade-off: coverage gained versus noise and performance cost.

### Phase 6 — Tamper and health checks
35. Where in scope, test whether the sensor notices attempts to alter it.
36. Attempt only the named tamper categories in the authorisation record.
37. Record whether tamper attempts alert, block, self-heal, or succeed silently.
38. Restore sensor health and confirm cloud console shows the host healthy.

### Phase 7 — Reporting and restoration
39. Write findings as Evidence -> Finding -> Path for each family tested.
40. Attach control and proof telemetry side by side for every claimed gap.
41. Include the detection draft and its false-positive results per family.
42. Restore all lab hosts from clean snapshots and verify sensor health.
43. Delete proof artefacts from shared storage; retain only the evidence pack.
44. Brief defenders and, where agreed, the vendor, with reproduction details.

## Techniques
Each family below states: what it is at concept level, what it requires,
and what defenders can still see. No family is described as a procedure.

### Family map
| Family | Layer it acts on | Core idea | Primary blind spot it probes |
|---|---|---|---|
| Userland unhooking | Process memory of the monitored image | Remove or bypass in-process sensor hooks | Reliance on userland hooks alone |
| Indirect syscalls | Transition to kernel services | Reach services via an indirect route | Hook-only monitoring of service calls |
| Direct syscalls | Transition to kernel services | Call services without the usual library path | Library-level visibility assumptions |
| PPID spoofing | Process creation metadata | Claim a chosen parent at creation time | Trust in reported parentage |
| Process hollowing concept | Process image and memory | Start a benign image, replace its content | Image-name trust at creation time |
| Reflective / manual mapping concept | Memory loading | Load code without the standard loader | Loader and image-load telemetry gaps |
| Thread context manipulation concept | Thread execution state | Redirect an existing thread's execution | Thread-start and context-change visibility |
| Callback and telemetry awareness | Sensor architecture knowledge | Map what the sensor registers to observe | Over-reliance on one telemetry source |
| ETW-style provider awareness | Event tracing consumers | Understand which providers feed detections | Provider tampering or silence |
| AMSI-style content scan awareness | Script and content inspection | Know when content is scanned and when not | Scan trigger coverage for scripts |
| Stack and call-origin analysis evasion concept | Call stack plausibility | Make execution origin look ordinary | Detections that ignore call stacks |
| Timing and environment checks concept | Execution context | Behave differently under analysis | Sandbox-only validation by defenders |

### Userland unhooking
| Aspect | Detail |
|---|---|
| Concept | Sensor code placed inside a process is altered or circumvented so calls no longer pass through it |
| Preconditions | Code already running in the target process; ability to write to its memory; knowledge of where hooks sit |
| What changes | The monitored library path becomes clean or is avoided within that process only |
| What still works for defenders | Kernel callbacks, event tracing, memory scans, cross-process telemetry, behavioural analytics |
| Detection surfaces | Memory integrity checks comparing in-memory code to on-disk image; unexpected private executable memory; sensor heartbeat reporting hook tampering |
| Lab proof shape | Show sensor records a control action, then show the same action unrecorded after hook state changes, then restore |
| False confidence risk | Assuming unhooking blinds the whole product, when only one telemetry layer is userland |
| Defender fix direction | Treat userland hooks as one signal; alert on hook integrity loss itself |

### Indirect and direct syscalls
| Aspect | Detail |
|---|---|
| Concept | System services are requested without passing through the hooked library functions a sensor watches |
| Preconditions | Code running on the host; knowledge of service numbering for that exact OS build; a way to execute the alternative route |
| What changes | The call still reaches the kernel identically; only the userland path differs |
| What still works for defenders | Kernel-side visibility of the service itself, caller memory analysis, call stack inspection, behavioural sequence analytics |
| Detection surfaces | Threads whose call stacks lack the expected library frames; executable memory regions issuing service calls; unusual origin addresses for service transitions |
| Lab proof shape | Control action via library route is logged; equivalent action via alternative route is compared field by field |
| False confidence risk | Claiming invisibility when the kernel outcome and its logs are unchanged |
| Defender fix direction | Detect on kernel-visible outcomes and implausible call stacks, not library calls alone |

### PPID spoofing
| Aspect | Detail |
|---|---|
| Concept | A new process is created with a recorded parent different from the process that actually created it |
| Preconditions | Ability to create processes with extended creation attributes; a plausible donor parent that is running |
| What changes | The process tree, as naively read, shows a misleading lineage |
| What still works for defenders | Creation telemetry that records the true creator, token and logon session analysis, timing correlation |
| Detection surfaces | Parent that never opened a handle to the child; parent-child logon session mismatch; child created by a parent with no history of such children; creator PID recorded by kernel process callbacks |
| Lab proof shape | Create a benign child claiming a system parent; compare console process tree against kernel-level creation records |
| False confidence risk | Trusting the displayed tree in incident timelines without creator verification |
| Defender fix direction | Alert on parentage anomalies: creator mismatch, session mismatch, implausible parent-child pairs |

### Process image replacement concepts (hollowing family)
| Aspect | Detail |
|---|---|
| Concept | A process starts as one image and its in-memory content is replaced by different code |
| Preconditions | Ability to create a suspended process and write extensively to its memory |
| What changes | Image name and on-disk path no longer describe the executing content |
| What still works for defenders | Memory scanning, image section versus memory comparison, thread start address analysis |
| Detection surfaces | Process whose memory does not match its disk image; suspended-then-resumed creation pattern; executable private memory in a process that should have none |
| Lab proof shape | Benign marker code runs under a benign host image name; defenders must identify it from memory telemetry alone |
| False confidence risk | Triage that stops at "the process name looks legitimate" |
| Defender fix direction | Periodic memory integrity scanning and creation-pattern analytics |

### Manual mapping and reflective loading concepts
| Aspect | Detail |
|---|---|
| Concept | Code is placed and resolved in memory without the standard image loader |
| Preconditions | A loader-capable artefact already running; memory write and execute permissions in the target |
| What changes | No new image-load event and no backing file for the loaded code |
| What still works for defenders | Memory allocation telemetry, thread creation events, scanning of executable private memory |
| Detection surfaces | Executable memory with no backing image; threads starting inside unbacked regions; allocation-protection change patterns typical of manual loading |
| Lab proof shape | Load a harmless marker module reflectively; check which consoles record anything about it |
| False confidence risk | Assuming "no file, no event" across products that scan memory aggressively |
| Defender fix direction | Hunt unbacked executable memory and anomalous thread start addresses |

### Thread and execution-context manipulation concepts
| Aspect | Detail |
|---|---|
| Concept | An existing thread's execution is redirected, or a new thread is started at an unusual address |
| Preconditions | Handle access to a target process or thread with sufficient rights |
| What changes | Execution appears inside a process that did not start that code itself |
| What still works for defenders | Thread creation callbacks, context-change telemetry in advanced sensors, stack analysis |
| Detection surfaces | Remote thread creation events; thread start addresses in private memory; sudden new behaviour from a previously quiet process |
| Lab proof shape | Start a benign marker thread in a lab process; verify which telemetry records creator, target, and start address |
| False confidence risk | Monitoring process creation only, never thread creation |
| Defender fix direction | Collect and alert on cross-process thread creation as a first-class event |

### Telemetry provider awareness (ETW-style and scan interfaces)
| Aspect | Detail |
|---|---|
| Concept | Detections depend on event providers and content-scan interfaces; each has known coverage and known silence modes |
| Preconditions | Local administrative or in-process access, depending on the provider |
| What changes | A feed feeding detections may be weakened, while the underlying action still occurs |
| What still works for defenders | Kernel callbacks independent of userland providers; provider health monitoring; multiple overlapping feeds |
| Detection surfaces | Provider session changes; unexpected silence from a normally chatty provider; scan-interface call patterns and their absence where expected |
| Lab proof shape | Run a script control that is scanned and logged; compare with an in-scope variant and record whether scan telemetry changes |
| False confidence risk | Single-feed detection design with no health alerting on the feed itself |
| Defender fix direction | Monitor the monitors: alert on provider and sensor health changes |

### Call stack and origin plausibility
| Aspect | Detail |
|---|---|
| Concept | Many detections judge an action by the stack that produced it; implausible stacks are a signal in themselves |
| Preconditions | Varies by family; generally code execution with control over how calls are framed |
| What changes | Naive stack inspection may see an ordinary-looking origin |
| What still works for defenders | Deep stack walking, return address validation, correlation with allocation history |
| Detection surfaces | Stacks with frames in unbacked memory; missing expected frames; return addresses that do not resolve to loaded modules |
| Lab proof shape | Compare stacks for control and variant actions using the sensor's own stack telemetry |
| False confidence risk | Writing detections that trust the top frame only |
| Defender fix direction | Validate stacks against loaded module ranges as part of the rule |

### Summary: preconditions versus payoff
| Family | Privilege needed | Prior foothold needed | Sensor layer most stressed | Strongest remaining surface |
|---|---|---|---|---|
| Unhooking | Same-process code exec | Yes | Userland hooks | Memory integrity, kernel callbacks |
| Indirect / direct syscalls | Code exec | Yes | Library monitoring | Kernel outcome, call stacks |
| PPID spoofing | Process creation rights | Yes | Process tree displays | Kernel creator records |
| Hollowing concept | Process creation + write | Yes | Image trust | Memory vs disk comparison |
| Manual mapping concept | Code exec + memory rights | Yes | Image-load telemetry | Unbacked executable memory hunts |
| Thread manipulation | Cross-process handle | Yes | Process-only monitoring | Thread creation callbacks |
| Provider awareness | Admin or in-process | Often | Single-feed detections | Feed health monitoring |
| Stack plausibility | Code exec | Yes | Shallow stack rules | Deep stack validation |

## Tooling
Use only tooling approved for the lab engagement. Roles, not products,
define what is needed; never assume a specific local installation or path.

| Role | Capability needed | Selection notes |
|---|---|---|
| Lab hypervisor / snapshot tool | Fast restore to a known clean state | One snapshot per family tested |
| Sensor console | Search and export of endpoint telemetry | Export raw events, not only alert views |
| OS event viewer | Native log review and export | Correlate sensor and OS clocks first |
| Process inspector | Process tree, handles, memory regions, signer info | Administrative tooling already on the host |
| Memory inspector | Region permissions and backing-image comparison | Lab use only, on owned hosts |
| Script host | Running benign control and variant scripts | Log script content hash with each run |
| Timeline builder | Side-by-side control versus proof comparison | Every claim links to a timestamp |
| Evidence store | Encrypted repository for exports and notes | Access limited to the assessment team |

Terminal working practices:
- Record sensor version, policy, and OS build at the start of every session.
- Timestamp every action in one time zone and note the host clock offset.
- Save raw telemetry exports before filtering; filters hide gaps.
- Name artefacts by family, date, and run number for exact reproduction.
- Keep proof artefacts benign: a marker output is enough to prove execution.
- Never bring artefacts from the lab onto production or personal systems.
- Restore the snapshot between families, even when a run "looked clean".

Assessment configuration concepts:
- Detection-only versus blocking mode changes results; record which was active.
- Tamper protection on or off is a test variable, not a convenience setting.
- Cloud-delivered protection state affects verdicts; record it per run.
- Exclusions are findings: any lab exclusion must mirror production exactly,
  or the result does not transfer to production claims.

## Evidence & reporting
Reporting follows one chain for every result: Evidence -> Finding -> Path.

Evidence rules:
- Every gap claim requires a control run and a proof run, both exported.
- State sensor version, policy mode, and OS build on every evidence item.
- Distinguish three outcomes precisely: alerted, logged without alert, absent.
- Latency matters: record time from action to console visibility.
- A single unreproduced run is an observation, not a finding.

Finding format:
| Field | Content |
|---|---|
| Title | The family and the visibility result, in plain language |
| Evidence | Control export and proof export references with timestamps |
| Finding | Exactly what the sensor saw and missed, without exaggeration |
| Path | The concept-level steps of the proof, in order |
| Detection surface | Where defenders could still see it, ranked by reliability |
| Draft detection | The rule or hunt the team would deploy, with false-positive notes |
| Impact | What an adversary gains if this gap exists in production |
| Retest | Configuration or rule change after which the proof is rerun |

Path reporting:
- Path means the proof's conceptual sequence, not operational instructions.
- Mark each step: alerted, logged, absent, or blocked.
- Note which layer produced each observation: hook, callback, provider, scan.
- Include families that were fully detected — coverage proof is a result.

Severity guidance:
- Rate by production consequence: a gap on a common, low-precondition family
  outranks a gap on a rare, high-precondition family.
- A gap plus no compensating surface is more severe than a gap with one.
- Tamper success without any alert is always reported at the highest level.
- Configuration-caused gaps are reported separately from product-caused gaps.

Deliverables:
1. Coverage matrix: families tested versus alerted / logged / absent.
2. Per-family findings in Evidence -> Finding -> Path format.
3. Draft detections with false-positive test results.
4. Configuration record proving lab matched production policy.
5. Restoration attestation for every lab host used.

## Defence notes
The purpose of evasion assessment is stronger detection, not clever offence.
- Prefer kernel and callback telemetry for high-value detections; userland
  hooks are useful but are the layer the techniques themselves act upon.
- Alert on the evasion attempt, not only on the payload that follows it.
  Hook tampering, provider silence, and parentage anomalies are events.
- Layer surfaces so no single family defeats every signal at once.
- Validate detections against benign administrative tooling, which often
  resembles evasion families closely enough to cause false positives.
- Keep sensor health alerting independent of the sensor's own reporting path.
- Memory scanning triggers matter: on allocation, on thread creation, on a
  schedule, and on suspicion each catch different families.
- Call stack validation is underused and catches several families at once.
- Feed the coverage matrix into purple team planning: red proves, blue tunes,
  both re-run the identical proof until the outcome changes.
- Publish coverage honestly internally. A known gap with a hunt in progress
  is safer than an assumed coverage nobody has tested.

## Common mistakes
- Testing without a control run, then claiming a gap that was never visible.
- Stacking several evasion families and being unable to attribute the result.
- Running proofs on a host whose sensor policy differs from production.
- Forgetting to record blocking versus detection-only mode for each run.
- Using real malware samples in a lab built for benign proof artefacts.
- Claiming a product is "bypassed" from one family on one version.
- Ignoring latency: an alert that arrives a day later is a detection gap too.
- Leaving proof artefacts, exclusions, or weakened policy on the lab host.
- Reporting the evasion without the detection surface analysis.
- Testing tamper protection without explicit authorisation for that category.
- Trusting the console process tree without checking kernel creator records.
- Skipping reproduction: one run, one screenshot, one sweeping conclusion.
- Sharing proof details outside the agreed audience, including with a vendor
  who was not named in the authorisation record.

## Self-check
Before closing an assessment, confirm each item in writing:
- [ ] Authorization record names the lab hosts, sensor, and families in scope.
- [ ] Scope and abort conditions were recorded before any active step.
- [ ] Every family tested has a control run proving baseline visibility.
- [ ] Proofs ran one family at a time, from a clean snapshot each time.
- [ ] Sensor version, policy mode, and OS build are recorded per run.
- [ ] Outcomes distinguish alerted, logged silently, and absent.
- [ ] Every claimed gap was reproduced by a second run or second assessor.
- [ ] Each finding follows Evidence -> Finding -> Path.
- [ ] Each family includes preconditions and ranked detection surfaces.
- [ ] Draft detections were tested against the benign baseline workload.
- [ ] No ready-to-run bypass code appears anywhere in the deliverables.
- [ ] All lab hosts were restored and verified sensor-healthy afterwards.
- [ ] Proof artefacts were deleted from shared storage after reporting.
