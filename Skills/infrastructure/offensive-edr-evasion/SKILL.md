---
name: offensive-edr-evasion
description: Assess EDR visibility on owned lab systems by mapping evasion technique families to preconditions and the detection surfaces defenders can validate.
---
# EDR Evasion
Test what endpoint detection can actually see — technique family by technique family — so blind spots are proven in a lab and fixed, not assumed away.

## Overview
Level: Advanced

Prerequisites & core concepts — this file assumes the assessor already understands: (a) Windows internals at the level of processes, threads, virtual memory, the image loader, and the Win32-to-Native API layering (Win32 API -> ntdll.dll -> syscall -> kernel); (b) how a modern EDR is assembled — userland hooks, kernel callbacks, minifilter drivers, ETW providers including ETW Threat Intelligence (ETW-TI), the Antimalware Scan Interface (AMSI), and cloud behavioural analytics; (c) Sysmon event semantics and Windows Security auditing; and (d) detection engineering basics (Sigma rule structure, baselining, false-positive testing). Core concepts used throughout: a technique class is a family of conceptually equivalent routes to the same OS effect; telemetry is what a sensor actually records (distinct from what it alerts on); an analytic is the logic that turns telemetry into a detection; and every class in this file is presented as a triple — class -> telemetry -> analytic — because an evasion claim without its telemetry and analytic is untestable. No ready-to-run bypass code appears in this file; all classes are described at methodology and detection level only, for authorised lab assessment and defender validation.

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

### Worked walkthrough — Emulate, observe, write analytic, retest: indirect syscall class in the lab
This walkthrough shows the full lab validation loop for one class. Host names, times, and verdicts are illustrative lab values; the method is the content.

| Step | Action | Telemetry observed | Interpretation |
|---|---|---|---|
| 0 | Restore clean snapshot LAB-EDR-02 (Windows 11, sensor in production-equivalent policy, detection + blocking as in production); record OS build, sensor version, policy hash | Sensor healthy in console; Sysmon Operational log flowing | Baseline state proven before any claim |
| 1 | Control: benign marker allocates memory and creates a thread via the ordinary library route | EDR alert: none (benign marker allowlisted by hash for control validity); Sysmon 1 + EDR process telemetry record the full call with normal ntdll frames; ETW-TI records the allocation | Control is visible — evasion analysis for this class is meaningful |
| 2 | Variant: identical marker effect via the indirect route (concept level: service call issued so the syscall instruction executes inside ntdll address range) | No userland-hook event (expected — hooks were not traversed); kernel callback telemetry still records the allocation outcome; call-stack telemetry shows a return address outside a loaded module below the ntdll frame | Partial gap: hook layer blind, kernel + stack layers still see the outcome |
| 3 | Compare field by field (Phase 4 method) | Process, target, allocation size, protection identical in both runs; only the stack shape and hook events differ | The gap is precisely scoped: one layer, not "the product is bypassed" |
| 4 | Draft analytic: allocation with executable protection where the thread call stack contains a frame in unbacked executable memory OR the syscall return address does not resolve inside ntdll | Analytic fires on variant run; silent on control run | Candidate detection targets the residue, not the payload |
| 5 | False-positive test: run baseline workload (Phase 0 set) plus common JIT workloads (browser, .NET application) against the analytic | 2 hits from a JIT engine's legitimate unbacked executable frames | Analytic narrowed: require allocation + remote / cross-process effect, not local JIT allocation alone |
| 6 | Retest variant with narrowed analytic in blocking mode | Variant blocked at allocation; control unaffected; sensor healthy | Gap closed for this class, this build, this policy — stated with all three qualifiers |
| 7 | Record in coverage matrix; file control + variant exports side by side | Coverage matrix updated: Indirect syscalls — Alerted (post-tuning) | Result is reproducible by a second assessor from the snapshot |

Lessons the walkthrough enforces:
- The honest result was never "visible" or "invisible" — it was layer-by-layer, and the fix came from the layer that still saw the outcome.
- JIT false positives are the normal cost of stack / unbacked-memory analytics; an analytic that has not been run against JIT workloads is unfinished.
- Every claim carries its qualifiers (class, OS build, sensor version, policy). A claim without qualifiers is marketing, not assessment.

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

### Telemetry architecture — the sensor stack, layer by layer
Understanding any evasion class starts from which layer it acts on and which layers it cannot touch. This is the reference architecture for every triple that follows.

| Layer | Mechanism (documented) | What it records | What can act on it from userland | Residual visibility when it is blinded |
|---|---|---|---|---|
| Userland hooks | EDR DLL injected into processes; inline hooks on ntdll exports (and sometimes Win32) | API arguments, caller context at call time | Same-process code can restore, bypass, or avoid hooked stubs (T1562.001 family) | Kernel callbacks, ETW-TI, memory scans still record the outcome |
| Kernel callbacks | PsSetCreateProcessNotifyRoutineEx, PsSetCreateThreadNotifyRoutineEx, PsSetLoadImageNotifyRoutine, ObRegisterCallbacks, CmRegisterCallbackEx, FltRegisterFilter (minifilter) | Process / thread / image events, handle operations, registry, file operations at kernel level | Nothing in userland directly; requires kernel access (e.g. BYOVD class) to interfere | ETW, hypervisor / cloud analytics, sensor heartbeat loss itself |
| ETW (general) | Providers -> sessions -> consumers; e.g. Microsoft-Windows-PowerShell, Microsoft-Windows-DotNET, Microsoft-Windows-Sysmon equivalents | Script blocks, runtime events, DNS, process data depending on provider | Userland providers can be weakened in-process (patching / session manipulation classes) | Kernel providers and independent callbacks; provider-silence health alerting |
| ETW Threat Intelligence (ETW-TI) | Kernel provider Microsoft-Windows-Threat-Intelligence; consumable only by Protected Process Light (PPL) consumers with appropriate signing | Sensitive operations: remote allocation, memory writes, thread operations, credential-store access patterns | Not patchable from ordinary userland; documented research treats it as the layer that survives userland blinding | It is itself a residual layer; blinding it is a kernel-level act and a high-severity event |
| AMSI | amsi.dll in-process; hosts call AmsiScanBuffer / AmsiScanString; result returned from registered provider | Deobfuscated script / content at execution time (PowerShell, JScript/VBScript, .NET, Office macros, others) | In-process patching / flow manipulation classes act on the in-process copy | Script Block Logging (4104), ETW, post-execution behaviour — AMSI blindness does not erase the execution record |
| Sysmon | Kernel driver (SysmonDrv) + service; events to Microsoft-Windows-Sysmon/Operational | See Sysmon event map below | Config is admin-controlled; driver is signed and tamper-visible | Windows Security log, EDR's own callbacks (Sysmon is a complement, not the EDR) |
| Memory scanning | Periodic / triggered scans of process memory by the sensor | Unbacked executable regions, image-vs-memory mismatches, known patterns in memory | Sleep-obfuscation and timing classes attempt to be clean at scan moments | Trigger-based scans (on allocation / thread creation) reduce the timing window |
| Cloud behavioural analytics | Telemetry aggregated off-host; sequence and graph analytics | Cross-event sequences no single host event reveals | Nothing on-host removes already-shipped telemetry | This layer is why local blindness still produces cloud detections with latency |

### Sysmon event map — the defender's index for this file
Source: Microsoft Sysmon documentation (Microsoft Learn / Sysinternals). Event IDs below are the documented schema; field names are as emitted.

| Event ID | Name | Evasion-relevant use |
|---|---|---|
| 1 | ProcessCreate | Parentage, command line, hashes, signer — the workhorse for PPID and LOLBin analytics |
| 2 | FileCreateTime | Timestomping (T1070.006) detection |
| 3 | NetworkConnect | C2 and lateral-movement correlation with process attribution |
| 5 | ProcessTerminated | Short-lived process patterns |
| 6 | DriverLoad | BYOVD hunts: signed status, signature, first-seen driver hash |
| 7 | ImageLoad | DLL loads incl. amsi.dll / EDR DLL mapping; sideloading hunts (tune heavily) |
| 8 | CreateRemoteThread | Cross-process thread creation — primary injection analytic source |
| 10 | ProcessAccess | GrantedAccess masks: LSASS access (~0x1010 / 0x1FFFFF patterns), cross-process VM access |
| 11 | FileCreate | Staging, drops, marker files |
| 12-14 | Registry create / delete / rename / set | Persistence and callback / provider tampering in registry |
| 15 | FileCreateStreamHash | Alternate data stream content |
| 17 / 18 | PipeEvent (created / connected) | Named-pipe C2 and inter-process patterns |
| 19-21 | WmiEvent (filter / consumer / binding) | WMI persistence (T1546.003 family) |
| 22 | DnsQuery | Query name per process — unique telemetry nothing else records identically |
| 23 / 26 | FileDelete (archived / detected) | Cleanup behaviour, anti-forensics sequencing |
| 25 | ProcessTampering | Image replacement — hollowing / herpaderping class detection (Sysmon 13+) |
| 29 | FileExecutableDetected | New executable content appearing on disk |

### Kernel callback inventory — what defenders register and what blinding must remove
| Callback / mechanism | Registered via | Event family | Documented in |
|---|---|---|---|
| Process creation / deletion | PsSetCreateProcessNotifyRoutineEx | Process lifecycle with image, command line, parent | Windows Driver Kit (WDK) documentation |
| Thread creation / deletion | PsSetCreateThreadNotifyRoutineEx | Local + remote thread creation | WDK documentation |
| Image load | PsSetLoadImageNotifyRoutine | EXE / DLL / driver image loads | WDK documentation |
| Handle operations | ObRegisterCallbacks | Process / thread handle opens with access stripping option | WDK documentation |
| Registry operations | CmRegisterCallbackEx | Registry create / set / delete at kernel level | WDK documentation |
| Filesystem operations | FltRegisterFilter (minifilter, altitude-ordered) | File create / write / rename with altitude ordering | WDK / Filter Manager documentation |
| Network filtering | Windows Filtering Platform (WFP) callouts | Connect / accept with process attribution | WDK / WFP documentation |

Blinding reality check: a class that removes or neutralises one callback family leaves the others firing, and the removal act itself — driver load, callback-array change, sensor heartbeat change — is telemetry. Published research on EDRSandBlast (Wavestone, 2021) demonstrated callback removal using a vulnerable signed driver in a lab; the same research is the basis for the defender countermeasure of monitoring driver loads against known-vulnerable-driver lists (LOLDrivers project; Microsoft vulnerable driver blocklist, DriverSiPolicy.p7b).

### Technique-class -> telemetry -> analytic triples (master table)
Read each row as one complete triple. Detail sections follow for the highest-value classes.

| # | Technique class (concept level) | ATT&CK anchor | Telemetry that survives | Analytic idea (defender) |
|---|---|---|---|---|
| 1 | Userland unhooking (restore clean ntdll in-process) | Impair Defenses T1562.001; Native API T1106 | ETW-TI allocation/thread events; memory-integrity comparison (in-memory .text vs on-disk) | Alert on ntdll .text mismatch + subsequent sensitive allocation from same process |
| 2 | Direct syscalls (syscall instruction in own memory) | Native API T1106; Process Injection T1055 | Kernel callbacks on outcome; stack telemetry showing syscall RIP outside ntdll | Syscall-origin analytic: sensitive operation whose instruction pointer is outside any loaded module |
| 3 | Indirect syscalls (syscall instruction borrowed inside ntdll) | Native API T1106 | Kernel outcome telemetry; stack shows non-ntdll return address below the ntdll frame | Deep stack validation: return addresses must resolve to loaded modules through the full chain |
| 4 | SSN resolution families (Hell's Gate 2020, Halo's Gate 2021, Tartarus Gate, SysWhispers2/3, FreshyCalls — documented research lineage) | Dynamic API Resolution T1027.007 (family) | The resolution reads themselves (ntdll memory reads); the resulting calls' kernel outcomes | Hunt processes reading many ntdll stubs at startup + later sensitive outcomes with thin stacks |
| 5 | AMSI patching class (in-process scan-function patch) | Impair Defenses T1562.001 | Script Block Logging 4104 (independent of AMSI); VirtualProtect on amsi.dll memory; provider health | Alert on protection change to RX in amsi.dll region + script execution in same process |
| 6 | AMSI patchless / hardware-breakpoint class (VEH + debug registers; CrowdStrike VEH research, Black Hat MEA 2023) | Impair Defenses T1562.001 | Debug-register / VEH registration telemetry in advanced sensors; post-execution behaviour | Correlate vectored-handler registration + debug-register set with subsequent unscanned script execution (low base rate, tune carefully) |
| 7 | ETW userland patching class (in-process provider-function patch) | Impair Defenses T1562.001 | Kernel ETW providers unaffected; provider-silence health signal; memory-integrity on the patched function | Alert on silence from a normally chatty provider scoped to one process + integrity mismatch |
| 8 | ETW session / provider manipulation (admin-level) | Impair Defenses T1562 / T1070 family | Autologger / session registry changes (Sysmon 12-14), Security auditing of log config | Alert on any ETW session or provider registration change outside change windows |
| 9 | PPID spoofing (extended process-creation attributes) | Defense Evasion via T1055 family context; documented under process-creation abuse research | Kernel process callback records true creator PID; Sysmon 1 ParentImage vs creator mismatch | Parentage analytic: claimed parent never opened the child; session / creator mismatch |
| 10 | Process hollowing T1055.012 | Process Injection T1055.012 | Sysmon 25 ProcessTampering; memory-vs-disk image mismatch; suspended-create-resume sequence | Sysmon 25 (Type: Image is replaced) + parent anomaly correlation |
| 11 | Process doppelganging / herpaderping concepts T1055.013 / file-manipulation family | Process Injection T1055.013 | Sysmon 25 (herpaderping covered); transactional / file-state telemetry; image-load of a file whose on-disk content then changes | Image file content hash at load vs shortly after; mismatch = analytic hit |
| 12 | Reflective / manual mapping (no loader) | Process Injection T1055.001/.002 family | Allocation + protection-change telemetry; unbacked executable memory; thread start in unbacked region (Sysmon 8 StartAddress analysis) | Unbacked RX memory + thread start inside it, from a non-JIT allowlist process |
| 13 | Remote thread / APC / thread-hijack injection family | Process Injection T1055 (incl. T1055.003, T1055.004) | Sysmon 8 CreateRemoteThread; Sysmon 10 ProcessAccess masks; ETW-TI thread operations | Source-target pair analytic: non-system source creating remote thread into a sensitive target |
| 14 | Callback removal via vulnerable driver (BYOVD class) | Exploitation for Privilege Escalation T1068; Impair Defenses T1562.001; driver service T1543.003 | Sysmon 6 DriverLoad; Security 7045 service install; Microsoft blocklist hits; sensor heartbeat / telemetry gap after load | Driver-load analytic against LOLDrivers / blocklist hashes + telemetry-gap alerting within minutes of load |
| 15 | EDR process termination via vulnerable driver (EDR-killer pattern; Qilin / Warlock reporting 2025-2026, Kasseika 2024) | Impair Defenses T1562.001 | Driver load precedes termination; cloud console heartbeat loss; 7045 + Sysmon 6 sequence | Sequence analytic: new driver service + security-process termination / heartbeat loss in short window = highest severity |
| 16 | Sleep obfuscation concepts (memory encryption during sleep; Ekko / Foliage / DeathSleep research lineage) | Defense Evasion (obfuscation T1027 family) | Timer / APC / thread-pool artefacts of the sleep mechanism; scan-on-thread-create triggers; periodic-scan timing residue | Hunt the sleep mechanism's own artefacts (unusual timer queues / thread patterns), not the payload |
| 17 | Stack spoofing concepts (synthetic frames to fake a plausible call stack) | Defense Evasion (T1027 family context) | Stack frames that do not match allocation / return-address history on deep unwind | Deep-unwind validation against module ranges + frame-sequence plausibility (research-stage analytic, expect tuning cost) |
| 18 | DLL sideloading / search-order abuse | Hijack Execution Flow: DLL Side-Loading T1574.002 | Sysmon 7 ImageLoad of unsigned / first-seen DLL from application directory | Sideload analytic: signed host loading unsigned DLL from writable path |
| 19 | Signature-avoidance: signing / timestomp / masquerade classes | Masquerading T1036; Timestomping T1070.006 | Sysmon 2 FileCreateTime; signer validation; icon / version-resource vs behaviour mismatch | Behaviour-over-identity rule: never clear an alert on name / signer alone |
| 20 | Living-off-the-land execution (signed native tools) | System Binary Proxy Execution T1218 family | Command-line logging (Sysmon 1), parentage, script logging | Parent + command-line analytic per LOLBin (documented LOLBAS patterns as an index) |

### Expanded class detail — BYOVD and callback manipulation
| Aspect | Detail |
|---|---|
| Concept | A legitimately signed but vulnerable kernel driver is loaded, then its flaw is used from userland to gain kernel-level effect: terminating protected processes, removing callbacks, or weakening ETW-TI. The signature is valid; the vulnerability is the weapon (see Druva / Cisco Talos and Trend Micro reporting on Qilin, Warlock, and Kasseika). |
| Preconditions | Local administrator (driver load is an admin-to-kernel step, not an initial-access step); a signed vulnerable driver not yet on the Microsoft blocklist or an allowlist gap; service creation permitted |
| What changes | Kernel observation itself is degraded — the only class in this file that acts at the same layer as the strongest telemetry |
| What still works for defenders | Everything recorded BEFORE the driver was exploited: Sysmon 6, Security 7045, file-create of the driver, service registry events — plus off-host signals (heartbeat loss, network / identity telemetry that never transited the blinded host) |
| Detection surfaces (ranked) | 1) Driver-load analytic vs LOLDrivers catalogue + Microsoft blocklist hashes. 2) Sequence: driver service install -> security-process death / telemetry gap. 3) Heartbeat-loss alerting independent of the host agent. 4) HVCI / Memory Integrity and blocklist policy enforcement (preventive) |
| Lab proof shape | In the isolated lab only: load a known, blocklisted test driver and verify (a) the load is logged, (b) the blocklist / policy behaviour matches production claims, (c) heartbeat-loss alerting fires on simulated sensor silence. No callback removal is performed outside a vendor-supported test harness. |
| Outdated note | Pre-blocklist-era claims that "any signed driver loads silently" are outdated under current defaults: Windows 11 with Memory Integrity ships the vulnerable-driver blocklist enabled by default for new installs — the lab must record whether it was actually enabled, because upgrades and policy exceptions differ. |
| Defender fix direction | Enable and verify the Microsoft vulnerable driver blocklist + HVCI; alert on ALL first-seen kernel drivers on servers; treat telemetry gaps as incidents, not as quiet hosts |

### Expanded class detail — AMSI and ETW research grounding (named, documented)
| Research / source | Year / venue (as published) | Contribution used in this file | Defender takeaway |
|---|---|---|---|
| Matt Graeber — AMSI documentation research and the original AMSI bypass write-ups | 2016 onward, public research | Established that AMSI is an in-process interface and therefore in-process patching is architecturally possible | AMSI is one layer; Script Block Logging and behaviour must be independent detections |
| "AMSI and Bypass" lineage incl. AmsiScanBuffer patching (widely documented) | 2016 onward | The classic patch class (row 5) | Protection-change telemetry on amsi.dll is a durable analytic |
| CrowdStrike — Patchless AMSI bypass and VEH² research | Black Hat MEA 2023, AVAR 2023, RHC² 2025 (as reported by CrowdStrike) | Hardware-breakpoint / VEH class avoids memory patching entirely (row 6) | Memory-integrity-only AMSI defence is insufficient; behaviour correlation is required |
| Adam Chester and others — ETW provider patching research (EtwEventWrite patching class) | Public research, 2019 onward | Userland ETW functions are in-process and patchable (row 7) | Kernel providers + provider-health monitoring are the residual defence |
| Hell's Gate (Paul Laîné / smelly__vx) | 2020, public research | Dynamic SSN resolution by reading ntdll stubs (row 4) | SSN-resolution reads are themselves huntable |
| Halo's Gate (Sektor7 / Reenz0h) | 2021, public research | Neighbour-stub SSN inference when the target stub is hooked | Hooking one stub does not end the class; kernel outcomes remain the detection |
| SysWhispers / SysWhispers2 / SysWhispers3 (Jackson T. and contributors) | 2020-2022, public repositories (learning index only) | Systematised direct (v2) and indirect (v3) syscall generation | The direct-vs-indirect stack distinction in rows 2-3 |
| EDRSandBlast (Wavestone) | 2021, public research | Callback removal + ETW-TI weakening via vulnerable signed driver in a lab | BYOVD countermeasures: blocklist, driver-load analytics, heartbeat alerting |
| LOLDrivers project (community catalogue, maintained) | Ongoing | Index of known vulnerable / malicious signed drivers with hashes | The operational hash source for the row 14 analytic |
| Microsoft — Vulnerable and Malicious Driver Reporting Center + blocklist documentation | Ongoing, Microsoft Learn | Blocklist (DriverSiPolicy.p7b) criteria and deployment | Verify blocklist enablement; do not assume it |

Contradiction resolved: practitioner sources disagree on whether indirect syscalls "bypass EDR" — the resolution used in this file is layer-specific: indirect syscalls bypass userland hooks and naive stack checks, and do NOT bypass kernel callbacks, ETW-TI outcome telemetry, or cloud sequence analytics. Any source claiming total invisibility for the class is treated as outdated or product-version-specific and is not generalised here.

Proven-in-the-wild vs lab-only: AMSI patching, ETW patching, direct syscalls, process hollowing, and BYOVD are all documented in real intrusions in ATT&CK procedure examples (notably under T1562.001, T1106, T1055.012, T1068). Stack spoofing refinements and some sleep-obfuscation variants are primarily research / lab-proven with thinner in-the-wild reporting — this file labels them as such and weights their severity accordingly (see Severity guidance).

### Adversary grounding
Real actor tradecraft for endpoint evasion, anchored to MITRE ATT&CK Groups and Software. Only documented behaviour is listed; lab-only refinements are not attributed to real groups.

| Group / Software (ATT&CK ID) | Documented evasion-relevant tradecraft | Techniques anchored in ATT&CK | What it proves for defenders |
|---|---|---|---|
| Lazarus Group (G0032) | Extensive process injection, defence impairment, and custom tooling across financial and destructive campaigns | Process Injection T1055, Impair Defenses T1562, OS Credential Dumping T1003 | Injection + impairment sequencing is a real-group pattern, not a lab invention — sequence analytics are justified |
| FIN7 (G0046) | Script-heavy execution with defence evasion, long-running financially motivated operations | Command and Scripting Interpreter T1059, Obfuscated Files T1027, Impair Defenses T1562 | Script telemetry (AMSI + 4104) coverage is a front-line control |
| APT29 (G0016) | Patient operations with strong OPSEC, valid-account use, and tooling designed to minimise endpoint artefacts | Valid Accounts T1078, Impair Defenses T1562 | Low-artefact operations shift detection weight to identity and cloud telemetry |
| Qilin and Warlock ransomware operations (vendor reporting: Cisco Talos, Trend Micro, 2026) | Industrialised BYOVD: signed vulnerable drivers used to terminate or blind 300+ security products before encryption (vendor counts as reported) | Impair Defenses T1562.001, Exploitation for Privilege Escalation T1068, Windows Service T1543.003 | BYOVD is a standard pre-encryption step in current ransomware — driver-load analytics are ransomware controls |
| Kasseika ransomware (Trend Micro reporting, January 2024) | Loaded viragt64.sys (TG Soft VirIT driver) via a service to terminate 991 processes (count as reported) before encryption | T1543.003, T1562.001, Inhibit System Recovery T1490 | The driver-load -> mass-termination sequence is the analytic, not any single event |
| Software: Cobalt Strike (S0154) | Beacon with documented injection, in-memory execution, and evasion features, widely abused | Process Injection T1055, Application Layer Protocol T1071 | In-memory / injection hunts have a concrete, documented target class |
| Software: Mimikatz (S0002) | Credential dumping whose LSASS access pattern defines the Sysmon 10 analytic | LSASS Memory T1003.001 | ProcessAccess mask analytics are calibrated on real, documented tooling |

### Defender countermeasures and hardening — consolidated
| Control | Type | Classes it degrades | Verification method |
|---|---|---|---|
| Microsoft vulnerable driver blocklist + HVCI / Memory Integrity | Preventive | BYOVD (14, 15) | Policy audit + lab load test with a blocklisted driver |
| Credential Guard | Preventive | LSASS-access payoff for injection / dumping chains | Configuration audit; Sysmon 10 analytic still required |
| Attack Surface Reduction rules (e.g. LSASS credential-stealing block, Office child-process rules) | Preventive | Injection chains, Office-spawned execution | ASR audit log review; lab control runs |
| Protected Process Light for the sensor + tamper protection | Preventive | Userland termination, casual tampering | Tamper test category (Phase 6) with authorisation |
| Script Block Logging + AMSI provider health alerting | Detective | AMSI / ETW classes (5-8) | Silence-injection drill: stop a provider in lab, confirm health alert |
| Sysmon with a maintained config (SwiftOnSecurity baseline as a starting index) covering IDs 1, 6, 7, 8, 10, 22, 25 | Detective | Nearly all classes (telemetry foundation) | Config diff vs production; event-flow health check |
| EDR heartbeat / telemetry-gap alerting independent of the agent | Detective | BYOVD, termination, any successful blinding | Simulated silence drill in lab |
| Application control (WDAC / AppLocker) with DLL rules | Preventive | Sideloading (18), manual mapping loaders, LOLBin abuse scope | Policy audit; sideload lab proof |

### Lab validation methodology — scoring rubric
| Score | Meaning | Evidence required |
|---|---|---|
| Detected + blocked | Sensor prevented the effect and alerted | Blocking record + alert + control comparison |
| Detected (alert) | Effect occurred; alert fired within the agreed latency window | Alert timestamp vs action timestamp |
| Logged only | Effect occurred; telemetry exists, no alert | Raw event export; analytic draft is mandatory output |
| Absent | Effect occurred; no telemetry in any checked source | All sources listed as checked (console, local logs, OS logs) |
| Inconclusive | Runs disagree or lab drift suspected | Drift investigation record; no gap claim permitted |

Latency rule: an alert arriving after the lab's agreed window (default: the assessment plan states it; many teams use the SOC triage SLA) is scored as Logged only with a latency finding attached. Latency is part of detection.

### Detection analytic sketches — concept level (adapt to local schema before use)
These sketches state the logic a detection engineer implements in Sigma, KQL, Splunk SPL, or the EDR's custom-rule language. They are logic sketches, not deployable rules — field names differ per pipeline and every sketch requires the Phase 5 false-positive test before production use.

| Analytic | Logic sketch | Data source | Expected false positives | Severity when tuned |
|---|---|---|---|---|
| LSASS access | ProcessAccess where TargetImage ends with lsass.exe AND GrantedAccess indicates read + VM access AND SourceImage is not a known security / backup signer | Sysmon 10 / EDR process-access telemetry | Backup agents, AV self-scans (allowlist by signer) | High |
| Remote thread into sensitive target | CreateRemoteThread where TargetImage in (explorer, svchost, lsass, winlogon, browser) AND SourceImage not in security-tool allowlist | Sysmon 8 | Debuggers, accessibility tooling | High |
| Unbacked executable thread start | Thread start address does not resolve to any loaded module for the target process AND source process is not a known JIT host | EDR thread telemetry / Sysmon 8 StartModule empty pattern | JIT engines, packers in legitimate software | Medium-high |
| ntdll integrity loss | In-memory ntdll .text differs from on-disk image for a process that subsequently performs a sensitive allocation | EDR memory-integrity telemetry | Rare; sensor self-activity must be excluded by the vendor | High |
| AMSI region protection change | Protection change to writable / executable on memory backed by amsi.dll followed by script execution in the same process | ETW-TI / EDR memory telemetry | Very rare legitimately | High |
| Provider silence (per-process) | A process that historically emits a provider's events stops emitting while continuing to execute scripts | ETW consumer health + script telemetry | Provider updates during patching (window the rule) | Medium |
| Driver load — first seen + vulnerable | DriverLoad where driver hash is in LOLDrivers / blocklist set OR driver is first-seen on servers outside a change window | Sysmon 6 + threat-intel hash feed | New legitimate hardware drivers (window + signer checks) | Critical for blocklist hits; high otherwise |
| Telemetry gap after driver load | Driver service install (7045) followed within minutes by EDR heartbeat loss or security-process termination on the same host | Security 7045 + Sysmon 6 + console heartbeat | Maintenance windows (correlate with change records) | Critical |
| PPID creator mismatch | ProcessCreate where the recorded creator PID differs from the claimed ParentProcessId, or the claimed parent holds no handle history to the child | Sysmon 1 enriched with kernel creator data / EDR | Rare; some installers use attribute-based creation legitimately (tune by signer) | Medium-high |
| Sideloaded DLL | ImageLoad where a signed application loads an unsigned DLL from its own (writable) directory or a user-writable path | Sysmon 7 (tuned) | Plugin architectures (scope by application) | Medium |
| Hollowing tampering | ProcessTampering Type indicates image replacement | Sysmon 25 | Very rare legitimately — among the highest-fidelity Sysmon signals | High |
| Sleep-mechanism artefacts | Unusual timer-queue / thread-pool patterns correlated with periodic memory-protection flips in a non-system process | Advanced EDR telemetry (product-specific) | Media / game engines with similar timing (expect a tuning cycle) | Medium (research-stage) |

### ETW provider inventory — the feeds detections actually depend on
| Provider (documented name) | Feeds | If weakened, what goes blind | Health check |
|---|---|---|---|
| Microsoft-Windows-Threat-Intelligence | Sensitive memory / thread / credential-store operations for PPL consumers | The residual layer for syscall and injection classes | PPL consumer heartbeat; ETW-TI event volume baseline |
| Microsoft-Windows-PowerShell | Script blocks (4104 pipeline), module and command events | Script content visibility (AMSI-independent) | 4104 volume per host role; silence drill |
| Microsoft-Windows-DotNET | Assembly loads, runtime events | .NET in-memory assembly visibility | Assembly-load baseline for .NET servers |
| Microsoft-Windows-DNS-Client / resolver telemetry + Sysmon 22 | Name resolution per process | C2 domain visibility | Query-volume baseline |
| Microsoft-Windows-Kernel-Process / Kernel-File families | Low-level process and file events for ETW consumers | One of several overlapping process feeds | Cross-check against Sysmon 1 counts |
| Microsoft-Windows-WMI-Activity | WMI operations | WMI execution / persistence visibility | Correlate with Sysmon 19-21 |

Design rule restated with the inventory in view: no production detection may depend on exactly one row of this table. Every high-severity analytic names its fallback feed.

### AMSI architecture — assessment-relevant detail
| Element | Documented behaviour | Assessment implication |
|---|---|---|
| Host integration | AMSI-aware hosts (PowerShell, Windows Script Host, .NET, Office, others) load amsi.dll in-process and submit content buffers | The interface lives in the assessed process — in-process classes are architecturally expected, not surprising |
| Scan point | Content is submitted after deobfuscation by the host and before execution | AMSI sees the best version of the content; bypassing it forfeits nothing for the defender if 4104 + behaviour are independent |
| Provider model | Results come from the registered antimalware provider via COM | Provider health and registration are part of the assessment surface |
| Result handling | Host decides action on the returned result (block / allow) | A class that alters the result path differs from one that alters the scan function — record which in the finding |
| Non-goals | AMSI does not scan native compiled code paths that never submit content | Absence of AMSI telemetry for a native binary is expected, not a gap |

### Assessment session plan — one class per session
| Session block | Duration pattern | Output |
|---|---|---|
| Snapshot restore + health verification | Fixed opening block | Health record with versions and policy hash |
| Control run + export | One run, full export before proceeding | Control evidence pack |
| Variant run + export | One run; no stacking | Variant evidence pack |
| Field-by-field comparison | Same session, while context is fresh | Comparison table (alerted / logged / absent per field) |
| Analytic draft + baseline test | Same day | Draft + false-positive counts |
| Second-assessor reproduction | Separate session from clean snapshot | Reproduction verdict |
| Restore + attestation | Fixed closing block | Restoration attestation signed |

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

### Linux and macOS endpoint note — scope honesty
This file's deep telemetry treatment is Windows-first because the documented evasion research base (ETW, AMSI, Sysmon, kernel callbacks) is Windows-first. The same triple method applies elsewhere with different telemetry; do not transfer Windows verdicts to other platforms.

| Platform | Equivalent telemetry families | Class that transfers conceptually | Class that does not transfer |
|---|---|---|---|
| Linux | eBPF-based sensors, auditd, fanotify, kernel tracepoints | Direct syscall use (same concept, different numbering), process injection via ptrace family (T1055.008 Ptrace System Calls) | AMSI / ETW classes (no equivalent interfaces) |
| macOS | Endpoint Security Framework (ESF) events, unified log | Injection and dylib-loading concepts (T1574 / T1055 families with platform sub-techniques) | ntdll / SSN classes (Windows-specific) |

Any cross-platform claim in a report must name the platform-specific data source that was actually checked (for example ATT&CK data sources per platform, ESF event types, or auditd syscall records).

### Tamper categories — assessment taxonomy (authorisation names these explicitly)
| Category | Concept | Expected healthy-sensor behaviour | Scoring note |
|---|---|---|---|
| Service stop attempt (userland) | Request the sensor service to stop via ordinary service control | Blocked by tamper protection; attempt logged and alerted | Silent success = highest severity |
| Policy / exclusion manipulation | Add an exclusion or weaken a policy locally | Blocked or reverted by cloud policy; change alerted | Local-only success that cloud reverts still counts as a finding on alerting |
| Driver unload / callback interference | Kernel-level interference (lab + vendor harness only) | Blocked by HVCI / blocklist / self-protection; heartbeat alert | Never attempted outside the named harness |
| Log / provider suppression | Silence a telemetry feed (see classes 7-8) | Provider-health alert independent of the feed itself | Tests the "monitor the monitors" control directly |
| Update interference | Block sensor updates / cloud connectivity | Stale-sensor alert after the agreed threshold | Latency of the stale alert is the measurement |

### Glossary — terms as used in this file
| Term | Meaning |
|---|---|
| SSN | System Service Number — the per-build index of a native system service; its runtime resolution is the subject of the Hell's Gate lineage |
| PPL | Protected Process Light — Windows protection level restricting which processes may open a protected process, even for administrators |
| ETW-TI | The ETW Threat Intelligence provider, restricted to suitably signed PPL consumers |
| HVCI | Hypervisor-protected Code Integrity (Memory Integrity) — VBS-based enforcement including the vulnerable-driver blocklist path |
| LOLDrivers | Community-maintained catalogue of known vulnerable or malicious signed drivers, with hashes |
| Unbacked memory | Executable memory with no backing image file — the central residue of manual-mapping and injection classes |
| Control run | The ordinary-route execution that proves baseline visibility before any variant is judged |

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

### Retest and regression discipline
| Rule | Practice | Failure it prevents |
|---|---|---|
| Same snapshot, same policy | Retests start from the identical recorded state as the original finding | Phantom fixes caused by policy drift |
| Version pinning | Record sensor, OS, and analytic versions on every retest | A vendor update silently changing the result being credited to tuning |
| Variant retest | After a fix, test one neighbouring variant of the same class | Overfitting the analytic to a single proof artefact |
| Baseline re-run | Re-run the benign baseline against every new analytic before sign-off | Production false-positive storms |
| Quarterly regression | Re-run the full coverage matrix on sensor major-version changes | Slow coverage decay nobody notices |

### Report review — questions a reviewer must ask
| Question | Acceptable answer | Reject if |
|---|---|---|
| Where is the control export? | Linked artefact ID with timestamp | Missing, or a screenshot only |
| Which layer saw the outcome? | Named layer (hook / callback / ETW-TI / scan / cloud) | "The EDR saw it" with no layer |
| What is the analytic and its false-positive count? | Logic sketch + baseline counts | Analytic named but never baseline-tested |
| Does the claim carry its qualifiers? | Class + OS build + sensor version + policy | Bare "product X is bypassed" |
| Was the result reproduced? | Second run or second assessor recorded | Single-run claim |
| Is the lab restored? | Attestation with host IDs | Assertion without verification |

### Session safety — lab network and artefact handling
| Control | Standard |
|---|---|
| Network | Lab segment isolated; egress only as recorded in the authorisation; no route to production |
| Artefacts | Benign markers only; stored in the evidence store, never on personal or production systems |
| Snapshots | Clean snapshot taken before any proof family; dirty snapshots labelled and never reused as "clean" |
| Sharing | Proof detail shared only with the audience named in the authorisation (team, named vendor contacts) |
| Disposal | Artefacts deleted from shared storage at close; evidence pack retained per the recorded retention period |

### Worked analytic example — From Sysmon 10 residue to a tuned LSASS rule (concept walkthrough)
| Step | Work | Result (illustrative lab values) |
|---|---|---|
| 1 | Hypothesis: credential-dumping tools must open LSASS with VM-read access; legitimate openers are few and signed | Hypothesis recorded before any run (Phase 2 discipline) |
| 2 | Control: open LSASS with a documented administrative diagnostic tool in the lab | Sysmon 10 fires; GrantedAccess and caller recorded; EDR logs without alert (known tool) |
| 3 | Variant: benign marker opens LSASS with the same access mask from an unsigned, user-writable path | Sysmon 10 fires identically on mask; EDR logs; no alert pre-tuning — the mask alone does not discriminate |
| 4 | Discriminator search: compare caller signer, caller path, and call frequency across 14 days of baseline | Legitimate openers: 3 signed images, fixed paths. Variant properties (unsigned + writable path) never occur legitimately in baseline |
| 5 | Analytic: Sysmon 10 to lsass.exe with VM-read mask AND (unsigned caller OR caller path user-writable) | Fires on variant, silent on control and on 14-day baseline |
| 6 | Retest in blocking mode + second-assessor reproduction from clean snapshot | Variant blocked; control unaffected; reproduced | Finding closed with qualifiers (OS build, sensor version, policy) |

Lesson: the access mask is the telemetry, but signer + path are the analytic. Single-field rules for this class either miss the variant or drown in the baseline — the triple method forces the discriminator search before anyone claims coverage.

### Purple-team use of this file
| Step | Joint action | Artefact |
|---|---|---|
| 1 | Red selects one class from the coverage matrix marked Logged only or Absent | Class + prior evidence pack |
| 2 | Blue states in advance which telemetry they expect to fire | Written prediction (tests understanding, not just tooling) |
| 3 | Red re-executes the single-class proof from the clean snapshot | Fresh control + variant exports |
| 4 | Both compare prediction vs reality field by field | Gap list with layers named |
| 5 | Blue tunes one analytic live; red re-executes immediately | Before / after verdicts for the identical proof |
| 6 | Matrix updated; hunt created for any residual gap | Updated coverage matrix as the session record |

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

### False-positive engineering — benign behaviours that resemble evasion classes
| Benign behaviour | Class it resembles | Discriminator to build into the analytic |
|---|---|---|
| JIT compilation (.NET, Java, browsers) creating unbacked executable memory | Manual mapping (12) | Local-only effect + known JIT process allowlist scoped by signer and path; require cross-process effect for alert |
| Debuggers and profilers opening processes with broad access | ProcessAccess abuse / injection (13) | Known debugger signer + interactive session + target is a child / development process |
| Legitimate software using vectored exception handlers heavily | Patchless AMSI class context (6) | Correlate with script execution and AMSI outcome, never alert on VEH alone |
| Installers / updaters loading first-seen drivers | BYOVD (14) | Change-window + vendor signer + known installer parent; first-seen driver on a server outside a window still alerts |
| Security tooling itself creating remote threads (WerFault, other EDRs, backup agents) | Injection (13) | Source allowlist by signer + image path, reviewed quarterly — allowlists are findings when stale |
| PowerShell administrative automation with encoded commands | Script evasion context | Identity + host-role baseline; encoding alone is never the analytic |

### Outdated techniques — flagged, not taught as current
| Technique claim | Status | Reason |
|---|---|---|
| "Unhooking blinds the EDR" (as a total claim) | Outdated | True only for the hook layer; kernel callbacks, ETW-TI, and cloud analytics are unaffected — modern products are layered by design |
| "Direct syscalls are invisible" | Outdated | Syscall-origin and stack analytics in current sensors specifically target the class; indirect variants reduce but do not remove stack residue |
| "Patch AmsiScanBuffer and PowerShell is clean" | Outdated as a completeness claim | Script Block Logging 4104 is independent of AMSI and records content regardless |
| "Kill the EDR process from admin userland" | Dead under current defaults | PPL + tamper protection block it; current ransomware moved to BYOVD precisely because the userland route closed |
| "Unsigned driver loads with testsigning in production" | Dead where Secure Boot + HVCI are enforced | Record the lab's actual boot policy; results do not transfer across policies |

### Coverage matrix — template with illustrative lab results
| Class | Control visible? | Variant outcome (pre-tuning) | Post-tuning outcome | Analytic shipped |
|---|---|---|---|---|
| Unhooking (1) | Yes | Logged only | Alerted | ntdll integrity + allocation correlation |
| Indirect syscalls (3) | Yes | Logged only | Blocked | Deep stack validation rule |
| AMSI patch (5) | Yes | Logged only | Alerted | amsi.dll protection-change rule |
| PPID spoofing (9) | Yes | Absent in console tree, present in kernel record | Alerted | Creator-mismatch rule on Sysmon 1 + callback data |
| Hollowing (10) | Yes | Alerted (Sysmon 25) | Alerted | Sysmon 25 rule (already covered) |
| BYOVD load (14) | Yes | Alerted (blocklist) | Blocked | Blocklist + first-seen driver rule |

The matrix is the deliverable executives should read. Per-class prose without the matrix hides the overall posture.

### Assessor competency checklist — before leading an assessment
| Competency | Evidence standard |
|---|---|
| Can explain the full call chain (Win32 -> ntdll -> syscall -> kernel callback) without notes | Whiteboard explanation reviewed by a peer assessor |
| Can read a Sysmon export and name the layer that produced each event | Timed exercise on a sample export |
| Can state, for each in-scope class, its preconditions and its strongest residual surface before running it | Written hypothesis per class (Phase 2 artefact) |
| Can write a Sigma-structured analytic sketch and baseline-test it | Prior assessment artefact with false-positive counts |
| Can restore and verify a lab host to a sensor-healthy clean state unaided | Observed restore during lab induction |
| Knows the abort triggers and has stopped a run before when one fired | Prior assessment log or induction attestation |

An assessor who cannot meet a row does not lead that class; they assist while a qualified assessor leads. This is a quality control, not a hierarchy.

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
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

### Close-out sequence — assessment end state
| Order | Action | Proof |
|---|---|---|
| 1 | Final variant exports archived; no new proofs started | Evidence pack index complete |
| 2 | All lab hosts restored from clean snapshots | Per-host health verification in console |
| 3 | Sensor policies confirmed identical to the pre-assessment record | Policy hash comparison |
| 4 | Proof artefacts deleted from shared storage | Deletion record with paths |
| 5 | Coverage matrix and per-class findings delivered | Delivery receipt from the named audience |
| 6 | Vendor briefing held only if named in the authorisation | Briefing record; no detail shared beyond the named audience |
| 7 | Retest dates agreed for every tuning change | Retest plan filed with the findings |

A finding without a retest date is a comment. The assessment closes only when every tuning change has an owner, a retest method, and a date — the same standard the companion operations discipline applies to red team reporting.

### Evidence pack index — required contents per class
| Item | Format |
|---|---|
| Control export (raw, unfiltered) | Native export with timestamps |
| Variant export (raw, unfiltered) | Native export with timestamps |
| Comparison table | Alerted / logged / absent per field |
| Analytic draft + baseline results | Logic sketch + false-positive counts |
| Configuration record | Sensor version, policy hash, OS build |
| Reproduction record | Second run / second assessor verdict |
| Restoration attestation | Host IDs + health verification |

Retention for the evidence pack follows the authorisation record; when it expires, the pack is destroyed and the destruction is attested with the same rigour as its creation.

## Sources & references
- MITRE ATT&CK — Techniques: Impair Defenses: Disable or Modify Tools T1562.001, Native API T1106, Process Injection T1055 (incl. T1055.001, T1055.002, T1055.003, T1055.004, T1055.012, T1055.013), Dynamic / Obfuscated Files T1027 (incl. T1027.007), Exploitation for Privilege Escalation T1068, Windows Service T1543.003, DLL Side-Loading T1574.002, Masquerading T1036, Timestomping T1070.006, System Binary Proxy Execution T1218, OS Credential Dumping: LSASS Memory T1003.001 — attack.mitre.org technique pages (procedure examples, data sources, detections).
- MITRE ATT&CK Groups — Lazarus Group (G0032), FIN7 (G0046), APT29 (G0016); Software — Cobalt Strike (S0154), Mimikatz (S0002) — attack.mitre.org.
- Microsoft Learn — Sysmon documentation and event schema (Event IDs 1-29); AMSI documentation (AmsiScanBuffer, provider architecture); ETW and ETW Threat Intelligence documentation; Windows Driver Kit documentation for kernel callbacks (PsSetCreateProcessNotifyRoutineEx, PsSetCreateThreadNotifyRoutineEx, PsSetLoadImageNotifyRoutine, ObRegisterCallbacks, CmRegisterCallbackEx, FltRegisterFilter); vulnerable driver blocklist and Memory Integrity (HVCI) documentation.
- CrowdStrike — Research on patchless AMSI bypass attacks and VEH² (Black Hat MEA 2023, AVAR 2023, RHC 2025, as published by CrowdStrike).
- Public research lineage cited at concept level: Hell's Gate (2020), Halo's Gate (Sektor7, 2021), SysWhispers / SysWhispers2 / SysWhispers3 (2020-2022), EDRSandBlast (Wavestone, 2021) — used as learning indexes for class definitions and detection residue only.
- SigmaHQ Sigma repository — used as an index of detection patterns for Sysmon Events 8, 10, and 25 and ProcessAccess analytics (rule concepts referenced, no rule text copied as a dependency).
- LOLDrivers project (community-maintained catalogue) and Microsoft Vulnerable and Malicious Driver Reporting Center — driver hash indexes for BYOVD analytics.
- Vendor threat reporting: Cisco Talos and Trend Micro on Qilin / Warlock BYOVD operations (2026 reporting) and Trend Micro on Kasseika (January 2024, viragt64.sys, process-termination counts as reported); Druva and Prophet Security BYOVD detection analyses (2026) for the heartbeat-loss and sequence-analytic framing.


---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
