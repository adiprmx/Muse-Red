---
name: offensive-edr-evasion
description: Assess EDR visibility on owned lab systems by mapping evasion technique families to preconditions and the detection surfaces defenders can validate.
---
# EDR Evasion
Test what endpoint detection can actually see — technique family by technique family — so blind spots are proven in a lab and fixed, not assumed away.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites & core concepts — this file assumes the assessor already understands: (a) Windows internals at the level of processes, threads, virtual memory, the image loader, and the Win32-to-Native API layering (Win32 API -> ntdll.dll -> syscall -> kernel); (b) how a modern EDR is assembled — userland hooks, kernel callbacks, minifilter drivers, ETW providers including ETW Threat Intelligence (ETW-TI), the Antimalware Scan Interface (AMSI), and cloud behavioural analytics; (c) Sysmon event semantics and Windows Security auditing; and (d) detection engineering basics (Sigma rule structure, baselining, false-positive testing). Core concepts used throughout: a technique class is a family of conceptually equivalent routes to the same OS effect; telemetry is what a sensor actually records (distinct from what it alerts on); an analytic is the logic that turns telemetry into a detection; and every class in this file is presented as a triple — class -> telemetry -> analytic — because an evasion claim without its telemetry and analytic is untestable. No ready-to-run bypass code appears in this file; all classes are described at methodology and detection level only, for authorised lab assessment and defender validation.

Endpoint detection and response products observe userland and kernel activity
through hooks, callbacks, telemetry providers, and behavioural analytics.
EDR evasion research, done lawfully, asks a narrow question: for a given
technique family, what does the sensor see, what does it miss, and what
detection would close the gap?

> **The principle:** A proof in this skill means a minimal, reversible lab demonstration that a telemetry gap exists — for example, showing that a sensor records one route to an operating system service but not an equivalent route — paired with the log evidence that proves the gap and the detection idea that would close it.

This skill is a methodology for authorised assessment on owned lab systems. It works at concept and proof level: technique families, preconditions, and detection surfaces. It deliberately contains no ready-to-run bypass code.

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
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No sensor is touched, no proof is executed, and no configuration is changed until this section is complete for the specific lab systems involved.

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

```mermaid
flowchart LR
    A["1 · Lab and baseline preparation"] --> B["2 · Control test: the visible route"] --> C["3 · Technique family selection"] --> D["4 · Proof execution"] --> E["5 · Telemetry comparison"] --> F["6 · Detection surface analysis"] --> G["7 · Tamper and health checks"] --> H["8 · Reporting and restoration"]
```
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
> [!TIP]
> Use only tooling approved for the lab engagement. Roles, not products, define what is needed; never assume a specific local installation or path.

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

## Deep-dive: telemetry-source catalogue (complete reference)
The triples in this file only work if the assessor can name, for every claim, the exact source that produced the evidence. This catalogue is the complete reference set used by the analytics that follow. Every event ID, provider name, and callback routine below is as documented by Microsoft (Sysmon documentation on Microsoft Learn / Sysinternals, Windows eventing documentation, and the Windows Driver Kit). Where a source is version-gated, the gate is stated; an assessor who quotes an event ID the lab's version cannot emit has failed the evidence standard before the exercise begins.

### Sysmon — complete documented event map (IDs 1-29)
Source: Microsoft Sysmon documentation. Sysmon's schema has grown across versions (v12-v15 added the clipboard, process-tampering, and file-block events); the lab record must state the Sysmon version and the configuration file hash alongside any export, because a configuration that does not enable an event class is indistinguishable from a sensor gap.

| Event ID | Documented name | Key fields (as emitted) | Primary evasion-assessment use |
|---|---|---|---|
| 1 | ProcessCreate | UtcTime, ProcessGuid, ProcessId, Image, CommandLine, CurrentDirectory, ParentProcessGuid, ParentProcessId, ParentImage, ParentCommandLine, IntegrityLevel, Hashes, User, LogonGuid | Parentage analytics (PPID class), LOLBin command lines, signer / hash baselining |
| 2 | FileCreateTime | UtcTime, ProcessGuid, ProcessId, Image, TargetFilename, CreationUtcTime, PreviousCreationUtcTime | Timestomping (T1070.006) — creation-time moved backwards or set before the file's plausible origin |
| 3 | NetworkConnect | ProcessGuid, ProcessId, Image, Protocol, SourceIp, SourcePort, DestinationIp, DestinationHostname, DestinationPort, Initiated | Process-attributed egress; correlates an injection target process to its first network effect |
| 4 | Sysmon service state changed | UtcTime, State, Version, Schema | Sensor-health evidence: Sysmon itself starting / stopping is a tamper-relevant event |
| 5 | ProcessTerminated | UtcTime, ProcessGuid, ProcessId, Image | Short-lived process patterns; sequence timing (create -> terminate windows) |
| 6 | DriverLoad | UtcTime, ImageLoaded, Hashes, Signed, Signature, SignatureStatus | BYOVD hunts; first-seen driver baselines; blocklist hash matching |
| 7 | ImageLoad | UtcTime, ProcessGuid, ProcessId, Image, ImageLoaded, Hashes, Signed, Signature, SignatureStatus | Sideloading hunts; amsi.dll and sensor-DLL load verification; unsigned-DLL-in-signed-host analytics |
| 8 | CreateRemoteThread | SourceProcessGuid, SourceProcessId, SourceImage, TargetProcessGuid, TargetProcessId, TargetImage, StartAddress, StartModule, StartFunction | Injection analytics; StartModule empty or unbacked is the classic residue of manual mapping |
| 9 | RawAccessRead | ProcessGuid, ProcessId, Image, Device | Raw disk access (boot-record / shadow-copy tampering family) — rare legitimately outside backup tooling |
| 10 | ProcessAccess | SourceProcessGuid, SourceProcessId, SourceImage, TargetProcessGuid, TargetProcessId, TargetImage, GrantedAccess, CallTrace | LSASS access analytics; cross-process VM access; CallTrace frames expose the caller stack at open time |
| 11 | FileCreate | ProcessGuid, ProcessId, Image, TargetFilename, CreationUtcTime | Dropped artefacts, staging, driver-file landing immediately before a DriverLoad |
| 12 | RegistryEvent (object create / delete) | EventType (CreateKey / DeleteKey), ProcessGuid, ProcessId, Image, TargetObject | Persistence keys, ETW Autologger keys, sensor configuration keys |
| 13 | RegistryEvent (value set) | EventType (SetValue), TargetObject, Details | Run-key values, Image File Execution Options, provider / session configuration changes |
| 14 | RegistryEvent (key / value rename) | EventType (RenameKey), TargetObject, NewName | Rename-based persistence and configuration tampering patterns |
| 15 | FileCreateStreamHash | ProcessGuid, ProcessId, Image, TargetFilename, Hash | Alternate data stream content (Zone.Identifier removal and ADS payload staging) |
| 16 | Sysmon configuration change | UtcTime, Configuration, ConfigurationFileHash | The config itself changing is telemetry: who reconfigured the sensor, and to what |
| 17 | PipeEvent (pipe created) | EventType (Pipe Created), ProcessGuid, ProcessId, PipeName, Image | Named-pipe servers created by injected or LOLBin processes |
| 18 | PipeEvent (pipe connected) | EventType (Pipe Connected), ProcessGuid, ProcessId, PipeName, Image | Inter-process channels, including implant-style pipe communication patterns |
| 19 | WmiEvent (filter) | EventType, Operation, Name, Query | WMI event-filter persistence (T1546.003 family) |
| 20 | WmiEvent (consumer) | EventType, Name, Type, Destination | WMI consumer registration paired with ID 19 / 21 |
| 21 | WmiEvent (consumer-to-filter binding) | EventType, Consumer, Filter | The binding event completes the WMI persistence triple |
| 22 | DnsQuery | ProcessGuid, ProcessId, QueryName, QueryStatus, QueryResults, Image | Per-process name resolution; the only common source that attributes a query to a process |
| 23 | FileDelete (archived) | ProcessGuid, ProcessId, User, Image, TargetFilename, Hashes, IsExecutable | Cleanup sequencing; archived copy preserves the deleted file's hash for correlation |
| 24 | ClipboardChange | ProcessGuid, ProcessId, Image, Session, ClientInfo, Hashes | Clipboard-content change attribution (Sysmon v12+); niche, but the only clipboard source |
| 25 | ProcessTampering | ProcessGuid, ProcessId, Image, Type (e.g. "Image is replaced") | Hollowing / herpaderping class (Sysmon v13+); among the highest-fidelity signals in the set |
| 26 | FileDelete (detected) | ProcessGuid, ProcessId, User, Image, TargetFilename, Hashes, IsExecutable | Delete without archiving — pairs with ID 23 to show which deletions the config archived |
| 27 | FileBlockExecutable | ProcessGuid, ProcessId, Image, TargetFilename, Hashes | Sysmon v15 file-block feature: executable creation blocked by rule |
| 28 | FileBlockShredding | ProcessGuid, ProcessId, Image, TargetFilename, Hashes | Sysmon v15: file shredding blocked by rule (anti-forensic tooling pattern) |
| 29 | FileExecutableDetected | ProcessGuid, ProcessId, Image, TargetFilename, Hashes | New executable content identified on disk regardless of extension |

Reading rules for the map:
- An absent ID in an export means one of three things — the config excluded it, the version cannot emit it, or the action did not occur. The assessment record must state which; "Sysmon saw nothing" is not an acceptable finding sentence.
- Event 10's CallTrace field is a stack captured at handle-open time. It is one of the few Sysmon fields that carries call-origin evidence, and it feeds the stack analytics in the deep-dive sections below.
- Events 4 and 16 are sensor-self events. Any assessment that does not alert on unexpected occurrences of these two has an unmonitored monitor, regardless of how good its other analytics are.

### Native Windows logs that corroborate Sysmon
Sysmon is a complement to, never a replacement for, the native logs. The corroborating sources below are all documented Windows channels; each row names what it proves that Sysmon does not.

| Channel / source | Event ID(s) | What it records | Corroboration role in evasion assessment |
|---|---|---|---|
| Security | 4688 (process creation, with command-line auditing enabled) | New process, creator, command line when the audit policy enables it | Independent process record when Sysmon is absent, excluded, or itself the tamper target |
| Security | 4689 | Process termination | Create / terminate pairing independent of Sysmon 1 / 5 |
| Security | 4624 / 4634 | Logon / logoff with logon type and session ID | Session-mismatch analytics for PPID and token-context classes |
| Security | 4657 | Registry value modification (requires SACL-based object auditing) | Registry tamper corroboration where Sysmon 12-14 are not deployed |
| Security | 4663 | Object access attempt with access mask (requires object auditing) | Handle-access corroboration for process-access claims |
| Security | 4697 | Service installed in the security log | Pairs with System 7045 for driver / service installation sequences |
| Security | 5156 / 5157 | Windows Filtering Platform permitted / blocked connection | Network effect independent of both Sysmon 3 and the EDR's own network telemetry |
| System (Service Control Manager) | 7045 | Service installed, with image path and start type | The driver-service landing event in every BYOVD sequence analytic |
| System (Service Control Manager) | 7036 | Service entered running / stopped state | Sensor-service stop corroboration for tamper categories |
| Microsoft-Windows-PowerShell/Operational | 4103 | Module logging: pipeline execution detail | Script visibility independent of AMSI |
| Microsoft-Windows-PowerShell/Operational | 4104 | Script Block Logging: deobfuscated script content | The AMSI-independent script record; the control that survives the AMSI tamper classes |
| Microsoft-Windows-PowerShell/Operational | 4105 / 4106 | Script block start / stop markers | Sequence framing for 4104 content |
| Microsoft-Windows-CodeIntegrity/Operational | 3076 / 3077 and related | Code integrity policy evaluation and block events | Blocklist and WDAC enforcement evidence for driver-load tests |
| Microsoft-Windows-AppLocker/EXE and DLL (and MSI/Script) | 8002-8007 family | AppLocker allow / audit / block decisions per channel | Application-control corroboration for sideload and LOLBin tests |
| Microsoft-Windows-Windows Defender/Operational | 1116 / 1117 | Malware detected / action taken | Whether the platform antimalware layer (separate from the EDR under test) saw the artefact |
| Microsoft-Windows-Windows Defender/Operational | 5007 | Defender configuration change | Platform-AV tamper corroboration |
| Microsoft-Windows-TaskScheduler/Operational | 106 / 129 / 200 family | Task registration, launch, action completion | Persistence corroboration outside the registry sources |
| Microsoft-Windows-WMI-Activity/Operational | 5857-5861 family | WMI provider activity and errors | Corroborates Sysmon 19-21 WMI persistence records |

### ETW provider classes — catalogue by function
ETW is not one feed; it is a provider ecosystem with different trust levels, consumer restrictions, and tamper surfaces. The catalogue below groups the documented providers detections actually depend on by function class. The class matters more than the individual provider: a tamper class that acts in-process can only reach user-mode providers in its own process, while kernel providers and Threat Intelligence keep emitting.

| Provider class | Documented providers (examples) | Trust / consumer model | What the class feeds | Tamper surface |
|---|---|---|---|---|
| Threat Intelligence (kernel) | Microsoft-Windows-Threat-Intelligence | Kernel provider; consumers must run as Protected Process Light with the appropriate signing and the provider's access controls satisfied | Remote and local virtual-memory allocation and protection changes, memory writes, thread creation and context operations, APC operations, credential-store access patterns | Not reachable from ordinary userland; interfering is a kernel-level act (BYOVD class) and is itself critical telemetry |
| Kernel process / thread / image | Microsoft-Windows-Kernel-Process | Kernel provider; broad consumer availability for authorised real-time sessions | Process and thread lifecycle, image loads at ETW fidelity, complementary to the callback layer | Session-level only (administrator); the provider itself cannot be patched from userland |
| Kernel file / network | Microsoft-Windows-Kernel-File, Microsoft-Windows-Kernel-Network | Kernel providers | File I/O and network I/O at ETW fidelity for consumers that register | Session-level only |
| Scripting and runtime (user-mode, in-process) | Microsoft-Windows-PowerShell, Microsoft-Windows-DotNET (runtime events), Microsoft-Windows-Windows Script Host equivalents via host logging | Providers run in the assessed process for the in-process members of this class | Script blocks, module loads, assembly loads, runtime method / assembly events | In-process patching classes can silence the in-process copy — which is why 4104 is also written through the PowerShell logging path and why behaviour must be an independent detection |
| Antimalware scan interface | Microsoft-Antimalware-Scan-Interface | AMSI's ETW provider; events emitted around scan calls | Scan submissions and results metadata | Silencing this provider hides scan metadata, not the scan; the inverse (scan absent where a host should have submitted) is the analytic |
| DNS client | Microsoft-Windows-DNS-Client | Service-hosted provider | Name queries and results at resolver level | Complements Sysmon 22; disagreement between the two is itself a finding |
| WMI activity | Microsoft-Windows-WMI-Activity | Service-hosted provider | WMI operation detail, provider loading, errors | Corroborates Sysmon 19-21 |
| Code integrity / AppLocker | Microsoft-Windows-CodeIntegrity, Microsoft-Windows-AppLocker | Kernel / service providers behind the corresponding Operational logs | Policy decisions on images and drivers | Policy change is the tamper act; the logs above are its record |
| Security auditing | Microsoft-Windows-Security-Auditing (the Security channel) | LSASS-hosted, itself PPL-protected on supported configurations | The 46xx / 47xx / 51xx event families in the table above | Audit-policy change events exist precisely so this feed's weakening is recorded |
| Sensor-private providers | Vendor-specific (not standardised) | Vendor consumer, often PPL | The EDR's richest internal telemetry, including stack captures and memory-scan verdicts | Out of public documentation by design; the assessment treats them as a black box and judges only their console-visible outputs |

ETW mechanics the assessor must state correctly in any finding:
- The path is provider -> trace session -> consumer. A provider can be enabled in several sessions; disabling one session does not silence the provider, and patching an in-process provider function affects only that process's copy.
- Autologger sessions (registered under the Autologger registry key) start providers at boot. Changes to Autologger configuration are registry events (Sysmon 12-14 territory) and are a documented tamper indicator for the session-manipulation class.
- Keyword and level filtering decide what a session receives. A consumer receiving nothing may be a filtering outcome, not provider silence; findings must record the session's keyword / level configuration before claiming a gap.
- Real-time consumers and file-based (trace-file) consumers see the same events with different latency. Latency findings must name which consumption mode produced them.

### Kernel callback categories — complete working inventory
Kernel callbacks are the layer userland classes cannot reach. The inventory below extends the earlier callback table with the categories' observation content and the specific way each category's loss would present, because "a callback was removed" is only a finding if the assessor can say what stopped arriving.

| Category | Registration mechanism (documented) | Observation content | What its loss looks like in telemetry | Independent corroboration |
|---|---|---|---|---|
| Process lifecycle | PsSetCreateProcessNotifyRoutineEx | Creation and exit with image name, command line, creating thread / process, parent information as reported to the kernel | Process appears in ETW / Sysmon with no corresponding EDR process record | Sysmon 1, Security 4688, Kernel-Process ETW |
| Thread lifecycle | PsSetCreateThreadNotifyRoutineEx | Local and remote thread creation and exit, with creating process | Remote-thread effects visible (Sysmon 8) with no EDR thread record | Sysmon 8, ETW-TI thread events |
| Image load | PsSetLoadImageNotifyRoutine | Every image (EXE, DLL, driver) mapped into a process or the kernel, with full path and image base | Code executing from an image the EDR never recorded loading | Sysmon 7 (user images), Sysmon 6 (drivers) |
| Object / handle operations | ObRegisterCallbacks | Process and thread handle creation / duplication, with the option to strip requested access rights before the handle is granted | Handles granted with access the policy should have stripped (e.g. full access to a protected process) | Sysmon 10 GrantedAccess values, ETW-TI |
| Registry operations | CmRegisterCallbackEx | Key and value operations at kernel level, pre- and post-operation | Registry persistence present in Sysmon with no EDR registry record | Sysmon 12-14, Security 4657 (where audited) |
| Filesystem (minifilter) | FltRegisterFilter with an assigned altitude | File create / write / rename / delete at the filter's position in the altitude stack | File effects in Sysmon 11 with no EDR file record; altitude position determines what the filter can see relative to other filters | Sysmon 11 / 23 / 26, Kernel-File ETW |
| Network (WFP callouts) | Windows Filtering Platform callout registration at the documented layers | Connect / accept / send with process attribution at flow-establishment time | Flows in Security 5156 / Sysmon 3 with no EDR network record | Sysmon 3, Security 5156 / 5157 |
| Driver / image integrity policy | Code Integrity (CI) checks enforced at load; blocklist policy (DriverSiPolicy.p7b) | Whether an image or driver was permitted at all | A driver that policy should have blocked loading successfully — a policy finding, not a sensor finding | CodeIntegrity Operational log, Sysmon 6 |

Minifilter altitude bands relevant to assessment (documented load-order groups): filters load in altitude order, highest first. The bands an assessor most often needs are FSFilter Anti-Virus (altitudes 320000-329999), FSFilter Activity Monitor (360000-389999), FSFilter Top (400000-409999), and FSFilter Encryption (140000-149999). A sensor's altitude relative to an encryption or virtualisation filter decides whether it sees plaintext or ciphertext and real or virtualised paths — an altitude finding is a legitimate assessment outcome and must be recorded with the filter list (fltmc output) in the configuration record.

Callback reality rules:
- Callbacks observe outcomes, not intent. A process-notify callback sees that a process exists with a given command line; it cannot see which userland API route created it. Analytics built on callbacks therefore target effects and sequences, which is exactly why the syscall classes do not defeat them.
- Callback registration is itself enumerable and its disruption is disruptive: the BYOVD research lineage (EDRSandBlast, 2021) is the documented proof that removal is possible with kernel access, and the same lineage is why driver-load analytics and heartbeat alerting — not callback invulnerability — are the engineered defence.
- PatchGuard (Kernel Patch Protection) on 64-bit Windows protects selected kernel structures; it is not a general callback-integrity guarantee and must not be cited as one in a finding.

### Telemetry-source selection matrix — which source proves which class
Use this matrix when drafting a finding: the primary source is where the analytic lives; the corroboration source is what the reviewer checks when the primary is disputed.

| Technique class | Primary source | Corroboration source | Source that does NOT prove the claim |
|---|---|---|---|
| Userland hooking tamper | EDR memory-integrity telemetry (vendor) | ETW-TI outcome events for the same process | The process's own API behaviour (the tampered layer reporting on itself) |
| Direct syscalls | EDR stack / syscall-origin telemetry | Kernel callback record of the operation's outcome | Hook-layer logs (not traversed by definition) |
| Indirect syscalls | Deep stack telemetry (EDR) | ETW-TI outcome events | Top-frame-only stack inspection |
| Sleep masking | Memory-scan verdict history + scan-trigger logs | Timer / thread artefacts in EDR telemetry | A single point-in-time memory snapshot |
| Call-stack spoofing | Deep-unwind stack validation (EDR) | Allocation history correlation (ETW-TI) | The presented stack taken at face value |
| PPID spoofing | Kernel process callback creator data (EDR) | Sysmon 1 parent fields + Security 4624 session data | The console process tree |
| AMSI tamper | ETW-TI / EDR memory-protection telemetry on amsi.dll | PowerShell 4104 (content still logged) | AMSI scan results (absent by construction of the class) |
| ETW tamper (in-process) | Provider-health monitoring (consumer side) | Kernel ETW providers + sibling-process provider volume | The silenced provider's own silence, unscoped |
| ETW session manipulation | Registry telemetry (Sysmon 12-14) on Autologger / session keys | Security audit-policy events | The affected session's event flow alone |
| Hollowing | Sysmon 25 | Memory-vs-disk comparison (EDR scan) | Process name / image path |
| Manual mapping | ETW-TI allocation + protection telemetry | Sysmon 8 StartModule / StartAddress analysis | Image-load logs (no load occurred) |
| BYOVD | Sysmon 6 + System 7045 | LOLDrivers / blocklist hash intelligence + heartbeat monitoring | The blinded host's own post-load telemetry |

## Per-class detection analytics — deep dives
Each class below is stated as a triple with its full analytic treatment: the class in one line, the signals ranked by reliability, the data sources that carry them, the false-positive population that must be engineered around, and the tuning decision the detection engineer has to make explicitly. Nothing here is a procedure for performing a class; it is the detection engineering for recognising one.

### Class A — Userland hooking tamper classes
Class in one line: in-process modification, restoration, or avoidance of the sensor's user-mode hooks in a monitored library (the ntdll hook layer is the documented centre of this class).

| Signal | Reliability | Data source | Why it fires |
|---|---|---|---|
| In-memory .text of the monitored library differs from the on-disk image for the same module | High | EDR memory-integrity telemetry | A clean in-memory copy or a restored stub changes bytes the sensor itself placed or can compare against disk |
| Hook bytes absent where the sensor's own inventory says they were installed | High | Sensor self-inventory / heartbeat detail | The sensor knows what it wrote; absence is a direct tamper measurement, not an inference |
| Sensitive operation outcome recorded by kernel layers with no preceding hook-layer event for the process | Medium-high | Correlation: kernel callbacks / ETW-TI vs hook-layer log | The outcome proves the call happened; the missing hook event proves the monitored path was not used |
| Fresh private mapping of a system library image followed by execution continuing in the original process | Medium | ETW-TI / EDR memory telemetry | Library re-mapping is the visible residue of the "clean copy" variant of the class |
| Process reads the on-disk system library file directly, outside loader activity | Medium-low alone | Sysmon 11-adjacent file telemetry / EDR file events | Benign readers exist; value is as a corroborating signal in sequence |

Analytic shape: alert when (integrity mismatch OR hook-inventory loss) is recorded for a process, and raise severity when a sensitive outcome (allocation with executable protection, cross-process operation, thread creation) from the same process follows within a short window. The tamper alone is a medium; tamper plus effect is a high.
False-positive population: sensor self-updates and library servicing (Windows Update replacing the on-disk image mid-session produces a legitimate disk-vs-memory difference until the process restarts) — window the analytic around servicing events and scope the integrity comparison to the hook-bearing pages, not the whole image.
Tuning decision to record: whether the integrity check is continuous, on-sensitive-operation, or periodic. Each choice changes both the detection latency and which variants (restore-then-rehook) can slip between checks; the assessment must state which mode the product under test implements.

### Class B — Direct syscall classes
Class in one line: the system-service transition instruction executes from memory the caller controls rather than from the monitored library, so no library frame exists for the call.

| Signal | Reliability | Data source | Why it fires |
|---|---|---|---|
| Syscall instruction pointer outside any loaded module at the moment of a sensitive service call | High | EDR syscall-origin / stack telemetry | Legitimate service transitions originate inside the system library; an origin in private memory is the class's defining residue |
| Call stack for a sensitive operation contains no system-library frame where the documented call chain requires one | High | EDR stack capture on the operation; Sysmon 10 CallTrace for handle opens | The kernel outcome is normal; the stack shape is not |
| Executable private memory in a process with no JIT profile, created shortly before sensitive operations | Medium | ETW-TI allocation telemetry + process profile | The transition stub needs somewhere executable to live |
| System-service numbers resolved at runtime from library memory reads (many stub reads in a short window) | Medium | EDR memory-read telemetry where available | The documented resolution families (Hell's Gate lineage) read the library to learn numbering; the reads cluster observably |

Analytic shape: sensitive operation (from the ETW-TI / callback outcome set) AND stack lacks the expected library frame OR transition origin is unbacked. Require the sensitive-operation leg — stack anomalies alone fire on legitimate low-level software.
False-positive population: some security products, anti-cheat components, and low-level system utilities make direct transitions legitimately. The allowlist is by signer and image path, reviewed on the same quarterly cadence as the injection allowlists, and its staleness is reported as a finding.
Tuning decision to record: which operations count as "sensitive" for the stack requirement. Extending the set raises coverage and false positives together; the assessment records the set used so the verdict is reproducible.

### Class C — Indirect syscall classes
Class in one line: the transition instruction executes inside the monitored library's address range (borrowed from a legitimate stub), while the call is framed from caller-controlled memory — defeating origin checks that only verify the transition address.

| Signal | Reliability | Data source | Why it fires |
|---|---|---|---|
| Return address immediately below the library frame does not resolve to a loaded module | High | Deep stack walk (EDR) | The borrowed transition returns into the caller's framing code, which is unbacked in the classic shape of the class |
| Stack chain is implausibly short or skips documented intermediate frames for the claimed operation | Medium-high | EDR stack telemetry compared against the control run's stack for the same operation | The control run defines the expected chain; deviation is measured, not guessed |
| The library stub used for the transition belongs to a different service than the operation performed | High where observable | Advanced EDR telemetry correlating stub identity with the service number in effect | Borrowing is easiest from a convenient stub; a mismatch between stub identity and requested service is a strong residue when the sensor can see both |
| Sensitive outcome present in kernel telemetry with hook-layer silence (shared with Class A correlation) | Medium-high | Kernel callbacks / ETW-TI vs hook log | The class still cannot hide the outcome |

Analytic shape: identical outcome leg to Class B, but the stack leg requires the deep walk: alert when any frame in the chain fails module resolution, or when the chain deviates from the control-derived template for that operation. Top-frame checks are explicitly insufficient and a finding must say so if the product only performs them.
False-positive population: tail-call optimisation and legitimate hand-written assembly in system utilities can produce short chains; JIT frames fail module resolution by design. The analytic therefore requires the sensitive-outcome leg and excludes known JIT hosts by signer + role, exactly as tuned in the worked walkthrough earlier in this file.
Tuning decision to record: stack-walk depth. A walk truncated at a fixed small depth can be satisfied by padding frames; the assessment records the product's walk behaviour where the vendor documents it, and marks it "undocumented — judged on observed behaviour" where it does not.

### Class D — Sleep-masking classes
Class in one line: the artefact's sensitive memory content is transformed (encrypted or re-protected) while the thread sleeps, so a scanner that inspects during the sleep window sees benign-looking memory; the documented research lineage includes Ekko, Foliage, and DeathSleep-style timer / wait-based designs.

| Signal | Reliability | Data source | Why it fires |
|---|---|---|---|
| Repeated protection flips on the same private region in a sleep-correlated rhythm (executable -> non-executable / no-access -> executable) | Medium-high | ETW-TI protection-change telemetry over time | The masking cycle must restore executability to run and remove it to hide; the rhythm is the residue |
| Timer-queue, APC, or thread-pool artefacts arranged so a callback re-protects memory at wake | Medium | Advanced EDR telemetry (product-specific) | The documented designs need a wake mechanism; the mechanism's shape differs from ordinary application timers |
| Region content entropy / pattern verdict changes between scans of the same region at different phases | Medium-high where the sensor scans repeatedly | Memory-scan verdict history | A region that is alternately pattern-matching and clean across scans is exhibiting the class's defining behaviour |
| Thread whose wait pattern is long, regular, and paired with the protection rhythm above | Low alone, corroborating in sequence | EDR thread telemetry | Ordinary software sleeps constantly; only the correlation with protection flips carries weight |

Analytic shape: sequence analytic over a rolling window — count protection transitions on private executable regions per process, alert on rhythm + region reuse, and escalate when a scan verdict for the region has ever been non-clean. Single-scan products are structurally blind to this class between scans; the honest assessment verdict for such a product is "coverage depends on scan timing," recorded as a limitation, not a pass.
False-positive population: garbage-collected and JIT runtimes cycle protections; some game engines and media software use timer-heavy designs. Baseline per host role and require the region-reuse + verdict-history legs before alerting.
Tuning decision to record: scan-trigger policy. Trigger-based scanning (on allocation, on thread creation, on protection change to executable) shrinks the masking window far more than any periodic interval; the assessment records which triggers the product implements.

### Class E — Call-stack spoofing classes
Class in one line: synthetic frames are constructed so a captured stack appears to originate from legitimate loaded modules, targeting analytics (like Classes B and C) that validate stacks.

| Signal | Reliability | Data source | Why it fires |
|---|---|---|---|
| Frames resolve to module addresses that are not valid return sites (not preceded by a call instruction) | High where the sensor validates return sites | Deep-unwind validation (EDR, research-stage in several products) | Synthetic frames typically point at plausible addresses, not at instruction-accurate return addresses |
| Stack contents inconsistent with the thread's allocation and execution history (frames claim calls into regions never executed) | Medium-high | Correlation of stack capture with ETW-TI / execution telemetry | The spoof fabricates history; the sensor's own event history is the cross-check |
| Frame sequence violates documented call-chain ordering for the operation (a callee appears without its only legitimate caller) | Medium | Control-derived stack templates per operation | Templates from control runs make implausible sequences measurable |
| Stack base / unwind metadata inconsistencies (frames that cannot be unwound through registered unwind data) | Medium-high | EDR stack walker diagnostics | Fabricated frames rarely carry coherent unwind metadata through the whole chain |

Analytic shape: this is the counter-analytic layer for B and C, and it is honestly labelled research-stage: several products implement partial return-site validation, few implement full history correlation. The assessment scores what is observed (which validation legs fire on the lab's spoofed-stack proof) rather than what the class theoretically permits, and reports the class's severity as lab-weighted, consistent with the proven-in-the-wild labelling earlier in this file.
False-positive population: hand-optimised assembly, some packers / protectors in legitimate software, and Fibers / coroutine-style execution that legitimately produces unusual stacks. Expect a tuning cycle; an analytic shipped without one is unfinished.
Tuning decision to record: fail-open vs fail-closed on unwalkable stacks. Fail-closed converts stack corruption (including accidental corruption) into alerts; the assessment records the product's behaviour on a deliberately corrupted-stack benign control.

### Class F — PPID spoofing (detection treatment)
Class in one line: process creation attributes name a parent other than the creating process, so lineage displays mislead; the kernel's own creation record is not fooled.

| Signal | Reliability | Data source | Why it fires |
|---|---|---|---|
| Creating process recorded by the kernel process callback differs from the reported parent PID | High | EDR process telemetry built on PsSetCreateProcessNotifyRoutineEx (which receives creating-thread / process identity) | The callback sees the creator; the attribute only changes the reported parentage fields consumers display |
| Claimed parent never held an open handle to the child around creation time | Medium-high | ObRegisterCallbacks-derived handle telemetry / EDR | Attribute-based creation does not require the claimed parent to have opened the child in the ordinary way |
| Parent and child logon sessions differ, or the claimed parent's session predates / postdates implausibly | Medium | Security 4624 session data + Sysmon 1 LogonGuid / User fields | Donor parents are often chosen from a different session (e.g. a system process) than the creator's |
| Claimed parent has no baseline history of spawning this child image, while the true creator does | Medium | Baseline parent-child frequency table from Sysmon 1 | Lineage baselining converts a one-off anomaly into a scored signal |

Analytic shape: Sysmon 1 / EDR process-create where claimed parent is a high-value donor (system shell, service host, or logon process) AND (creator mismatch OR session mismatch OR zero baseline frequency for the pair). Single-leg versions of this rule are the classic false-positive generators — some installers and system components legitimately create processes with extended attributes.
False-positive population: documented legitimate users of creation attributes include some installers, debuggers, and system management tooling. Allowlist by signer + the specific parent-child pair, never by child image alone.
Tuning decision to record: whether creator data comes from the EDR's callback telemetry (strong) or is inferred from handle / timing correlation (weaker). Findings must state which; an inference-based verdict is labelled as such.

### Class G — AMSI tamper classes
Class in one line: the in-process scan path is patched, its result path is altered, or the scan is avoided by execution shapes the host never submits — while the script still runs.

| Signal | Reliability | Data source | Why it fires |
|---|---|---|---|
| Protection change making amsi.dll's code region writable, or content change in that region | High | ETW-TI / EDR memory telemetry scoped to the amsi.dll mapping (Sysmon 7 proves the mapping exists) | The classic patch class must touch the loaded scan function's memory; legitimate writers to that region are effectively nonexistent |
| Script execution proceeds in a host process with zero AMSI scan events where the host's baseline always scans | Medium-high | Microsoft-Antimalware-Scan-Interface ETW / provider health + 4104 volume correlation | Absence scoped per-process against that process's own baseline is measurable; global absence is not |
| Scan results uniformly benign from a process whose 4104 content includes high-risk documented patterns | Medium | 4104 content analytics vs AMSI result stream | The result-path variant leaves the scan occurring but lying; content-vs-verdict disagreement is the residue |
| Vectored exception handler registration plus debug-register manipulation shortly before unscanned script execution (patchless class) | Medium-low alone | Advanced EDR telemetry (product-specific) | The documented patchless lineage (CrowdStrike VEH research) avoids memory writes, so the handler / debug-register artefacts are what remains; base rate demands correlation, never a single-leg alert |

Analytic shape: three independent legs — (1) memory leg: any write / protection change to the amsi.dll region outside servicing; (2) absence leg: host process executes scripts (4104 present) with no scan events against its own baseline; (3) disagreement leg: 4104 content severity vs scan verdict mismatch. Any leg alone pages at medium; two legs are a high. This structure is the direct implementation of "AMSI is one layer" from the architecture section.
False-positive population: AMSI provider updates and antimalware servicing legitimately touch the provider, not the in-process scan function — scoping the memory leg to amsi.dll (not the provider's own binaries) keeps servicing out. Hosts that never scan (native binaries) are excluded by the per-host baseline, not by a global host list.
Tuning decision to record: whether 4104 content analytics run independently of AMSI verdicts in the local pipeline. If the SIEM suppresses 4104 analysis when AMSI says benign, the disagreement leg cannot exist and the finding must say so.

### Class H — ETW tamper classes
Class in one line: event flow is weakened either in-process (patching the user-mode event-writing path in the assessed process) or at session level (administrator manipulation of sessions, providers, or Autologger configuration).

| Signal | Reliability | Data source | Why it fires |
|---|---|---|---|
| In-process provider silence: a process that historically emits a provider's events stops, while sibling processes on the same host keep emitting | Medium-high | Consumer-side per-process provider volume baselining | In-process patching is scoped to one process by construction; the sibling comparison isolates it |
| Memory-integrity mismatch on the user-mode event-writing function in a process | High where the sensor checks it | EDR memory-integrity telemetry | The in-process patch class modifies a known function in a known library |
| Autologger or session registry keys created / modified outside change windows | High | Sysmon 12-14 on the documented Autologger and session configuration keys | Session-level manipulation is a registry act before it is a telemetry gap |
| Audit-policy or log-configuration change events | High | Security auditing of policy change (documented event family) | Weakening the Security feed itself is an audited act on a correctly configured host |
| Telemetry gap: a normally chatty host or provider goes silent entirely | Medium | Consumer-side volume monitoring independent of the host agent | Silence is weak evidence alone (crashes, patching) and strong evidence in sequence with any signal above |

Analytic shape: health analytics, not content analytics. Maintain per-provider, per-host-role volume baselines; alert on scoped silence (one process, one provider, one host) with the scope itself as the severity driver — process-scoped silence suggests in-process tamper, host-scoped silence suggests session manipulation or agent failure, fleet-scoped silence suggests a consumer / pipeline fault and routes to the platform team, not the SOC queue.
False-positive population: patching windows (providers restart), application updates changing event rates, and legitimate session administration. Change-window correlation and per-role baselines are mandatory; a silence rule without them trains the SOC to ignore silence rules.
Tuning decision to record: the silence threshold per provider. Chatty providers (PowerShell 4104 on an automation host) tolerate short thresholds; sparse providers need long ones. The assessment records the thresholds in force, because "provider silence alerting exists" without a threshold is an untestable claim.

## Memory-scan detection concepts
Memory scanning is the layer every class in this file eventually meets, because every class must at some moment exist as executable content in memory. This section states what scanners actually look for, when they look, and what the honest limits are — at concept level, as detection engineering, so an assessor can predict and verify a product's scan behaviour instead of treating it as magic.

### Scan triggers — when memory gets inspected
| Trigger | What it catches well | What it structurally misses | Assessment check |
|---|---|---|---|
| On allocation / protection change (event-driven, typically fed by ETW-TI) | Freshly prepared executable regions at the moment they become executable — the preparation step of injection and manual-mapping classes | Content that becomes malicious only later without further protection changes | Proof allocates and protects a marker region; record whether a scan verdict or alert references it without any thread being created |
| On thread creation (especially remote) | Thread start addresses in unbacked or freshly protected memory — the execution step of injection classes | Dormant staged content with no thread yet | Marker thread started in a prepared region; record whether the scan verdict precedes or follows execution |
| On process creation / image load | Suspended-process tampering (hollowing family) before resume; image-vs-memory divergence at start | Processes that are clean at creation and modified later | Hollowed-marker proof (Sysmon 25 correlation); record scan timing relative to resume |
| Periodic / scheduled | Long-lived resident content; raises the cost of sleep-masking by sampling at unaligned phases | Short-lived content between intervals; content masked at the sampled phase | Record the product's documented interval behaviour; test with a marker resident across several intervals |
| On suspicion (triggered by another analytic) | Deep, expensive inspection (full stack + region analysis) applied where a cheaper signal already fired | Anything whose precursor signal is also evaded | Chain test: fire a low-severity precursor and observe whether scan depth visibly increases in the console |
| On access to a protected asset (e.g. a handle to a credential store being granted) | Just-in-time inspection of the accessor at the moment of maximum relevance | Accessors already resident and previously scanned clean | LSASS-access proof correlation with Sysmon 10: does a scan verdict for the accessor appear in the same window |

Design rule: a product whose only trigger is periodic has a timing window every sleep-aware class can reason about; a product with event-driven triggers forces the class to be clean at the exact moments it acts. The assessment records the trigger set as a headline configuration fact, next to sensor version and policy.

### What scanners evaluate — the inspection checklist
| Inspection | Concept | Classes it exposes | Known legitimate collisions |
|---|---|---|---|
| Region inventory vs VAD structure | Enumerate the process's virtual address descriptors: type (image / mapped / private), base, size, current protection | Manual mapping, injection staging, hollowing residue | Large runtimes with complex private arenas (browsers, JVMs) — baseline per process role |
| Unbacked executable test | Executable region whose pages are not backed by an image section | Reflective / manual loading, direct-syscall stub placement, injected code | JIT output, some protectors / packers in legitimate software |
| Image-vs-memory comparison | Compare in-memory image pages against the on-disk file (accounting for relocations and legitimate in-memory patching such as hooks) | Hollowing (content replaced), unhooking (hook bytes removed), in-place patching of system libraries | The sensor's own hooks and hot-patching by servicing — the comparison must whitelist known patchers, starting with the sensor itself |
| PE-structure presence in private memory | A region in private memory that parses as a portable-executable header / section layout | Manually mapped images that retain their headers | Embedded resources and some document renderers; a corroborating signal, not a verdict |
| Pattern / signature matching in memory | Byte-pattern and string matching (the in-memory analogue of file signatures, including YARA-style rules run over process memory by some products and by standalone memory-forensics tooling) | Known tooling resident in memory regardless of how it was loaded | Pattern collisions are handled by rule quality; the assessor tests with the lab marker, not with real samples |
| Thread start and stack inspection | For each thread: start address's backing, and stack frames' module resolution | Injection execution step, stack-spoofing classes (as the validation target) | Fiber / coroutine runtimes, as recorded in Class E |
| Entropy and content-shape heuristics | Statistical profile of a region (e.g. uniformly high entropy in a region that also flips protections) | Encrypted-at-rest payloads between wake cycles, packed content | Legitimately encrypted buffers (TLS libraries, DRM) — never a single-leg alert |
| Handle and intent context | What the process holds open and what it has recently done (sequence context from callbacks / ETW-TI) | Separates a suspicious region in a suspicious process from the same region in a JIT host | Context is the discriminator, which is why scan verdicts must be stored with the process's recent event history |

### Memory-scan limits — stated honestly in every report
- Scanning is sampling. Between scans, and outside trigger moments, memory content is unobserved; a report that says "the product scans memory" without triggers and depth has said almost nothing.
- Scanning has a performance budget. Full-process deep scans are expensive; products sample, prioritise (executable private regions first), and skip — the prioritisation order is a legitimate assessment question for the vendor.
- Scanning sees content, not provenance. A region's bytes do not say which class placed them; provenance comes from correlating the scan verdict with allocation / thread / handle telemetry. Scan-only findings are therefore drafted as hunts, not verdicts, until correlated.
- Protected and anti-tamper boundaries cut both ways: a user-mode scanner cannot inspect everything a kernel component can, and PPL boundaries restrict which processes may be opened for scanning at all. The assessment records the scanner's privilege level (user-mode service, PPL, kernel-assisted) as part of the configuration record.
- Sleep-masking (Class D) is the designed counter to this layer, and the designed counter to sleep-masking is trigger diversity plus scan-phase randomisation. The assessment verdict for the pair is always stated together: scan triggers observed, masking rhythm observed, and whether the two ever coincided during the exercise window.

### Memory-scan analytic concepts (for the detection backlog)
| Analytic concept | Logic | Primary source | Maturity note |
|---|---|---|---|
| Fresh-RX-then-thread | Private region transitions to executable and a thread starts inside it within a short window, in a process with no JIT profile | ETW-TI + thread callbacks | Production-proven pattern family; the core injection hunt |
| Scan-verdict escalation | Any process whose region verdict changes from clean to pattern-matching across scans, regardless of current state | Scan verdict history | Directly targets sleep-masking; requires verdict history retention |
| Image divergence watch | Process whose image pages diverge from disk beyond the known-patcher whitelist | Memory-integrity telemetry | Catches hollowing and library patching with one analytic |
| Orphan executable region ageing | Unbacked executable region that persists across multiple scan cycles in a process that never executes from it | Region inventory history | Staging behaviour; low severity alone, valuable in sequence |
| Scanner-blindness self-test | The lab marker region is prepared and the team records whether ANY scan artefact (verdict, log line, console note) references it | Console + local logs | A meta-analytic: if the self-test marker is invisible, every other memory claim for that product is unverified |

## Purple-team validation methodology
Purple teaming is where this file's triples become a repeatable organisational practice rather than a one-off assessment. The methodology below assumes the lab discipline of the earlier phases (authorisation, snapshots, control runs) and adds the joint red / blue working pattern, the exercise lifecycle, and worked analytic examples in Sigma-style descriptive form.

### Roles and ground rules
| Role | Responsibility in the exercise | Explicitly not their role |
|---|---|---|
| Red (emulation) | Execute exactly one in-scope class per round, from the clean snapshot, at the agreed time, with full local logging | Improvising additional classes mid-round; touching anything outside the lab segment |
| Blue (detection) | State predictions before the round, monitor live, tune exactly one analytic per round, and own the false-positive test | Tuning during the prediction window; claiming detections that arrived after the agreed latency window as real-time |
| Facilitator / scorer | Hold the authorisation record, run the clock, score outcomes against the rubric, and own the coverage matrix update | Executing or tuning — the scorer never plays |
| Vendor liaison (optional, only if named in the authorisation) | Answer product-behaviour questions and receive the agreed findings | Receiving proof detail beyond what the authorisation names |

Ground rules that keep the exercise honest:
- Predictions are written before execution. A prediction revised after telemetry arrives is recorded as revised, with the original kept — the gap between prediction and reality is the training value.
- One variable per round. Red changes the class or blue changes the analytic, never both in the same round; combined changes make the round unscorable.
- The control run is part of every round, including retest rounds. A round without a control is a demonstration, not a validation.
- Latency is scored, not just presence. The round record states time-to-telemetry and time-to-alert separately.
- Every round ends with the snapshot restored and the matrix updated before the next round is scheduled. Matrix debt is exercise debt.

### Exercise lifecycle
| Phase | Joint activity | Entry criteria | Exit artefact |
|---|---|---|---|
| 1. Select | Pick one class from the coverage matrix, prioritising Logged only and Absent cells with low preconditions | Matrix current; authorisation covers the class | Round charter: class, hypothesis, predicted telemetry |
| 2. Predict | Blue writes which sources will fire, at what severity, within what latency; red writes the expected residue | Charter signed by both leads | Sealed prediction record |
| 3. Execute | Control run, then variant run, from the clean snapshot; facilitator timestamps both | Lab health verified; logging confirmed flowing | Raw exports for both runs |
| 4. Compare | Field-by-field comparison against the prediction; every miss classified as sensor gap, analytic gap, pipeline gap, or prediction error | Exports complete | Comparison table with miss classifications |
| 5. Tune | Blue drafts or adjusts exactly one analytic; red re-executes the identical variant immediately | Analytic drafted in Sigma-style descriptive form with FP notes | Before / after verdicts for the identical proof |
| 6. Validate | Baseline workload run against the tuned analytic; false positives counted and dispositioned | Baseline set unchanged from Phase 0 definition | FP count with dispositions |
| 7. Record | Matrix updated; hunt or backlog item created for any residual gap; retest date set | All prior artefacts filed | Updated matrix row + backlog reference |

Miss classification discipline (Phase 4) matters because each class of miss has a different owner: a sensor gap goes to the vendor conversation, an analytic gap to detection engineering, a pipeline gap (event generated but lost / delayed in transit) to the platform team, and a prediction error to training. Exercises that lump all four into "we missed it" produce no fixes.

### Cadence and coverage planning
| Cadence | Scope | Purpose |
|---|---|---|
| Per sensor major version | Full matrix re-run | Regression: version changes silently move cells in both directions |
| Monthly | Two to four classes, rotating by precondition-weighted risk | Keeps low-precondition classes (the ones that matter most) continuously verified |
| After any analytic change | The affected class plus its nearest neighbour class | Catches overfitting and collateral false positives |
| After any incident touching a class | That class, with the incident's observed variant shape | Converts incident lessons into standing coverage |
| Quarterly | One combined exercise: two classes in sequence, explicitly labelled as combined | Tests sequence analytics (e.g. tamper followed by injection) that single-class rounds cannot |

### Worked example 1 — PPID creator-mismatch analytic (Sigma-style descriptive form)
Purpose: detect the PPID spoofing class (Class F) using Sysmon process creation enriched with creator data.

Descriptive rule sketch (adapt field names to the local pipeline; this is logic, not deployable YAML):
- Title: Process creation with claimed parent inconsistent with recorded creator.
- Log source: process creation — Sysmon Event ID 1, or the EDR process-create event where it exposes creator identity.
- Selection (all must hold):
  - The child image is a script host, shell, or system utility commonly abused as a spoofed child (team-maintained list).
  - The claimed parent image is a high-value donor: a logon / session process, a service host, or the desktop shell.
  - At least one inconsistency leg holds: recorded creator PID differs from claimed parent PID; OR parent and child logon GUIDs differ; OR the claimed parent-child pair has zero occurrences in the trailing 30-day baseline for this host role.
- False-positive management: allowlist pairs by signer + parent + child triple observed from documented legitimate attribute-based creation (installers, debuggers); review the allowlist quarterly.
- Level: high when the creator-mismatch leg holds; medium for session / frequency legs alone.

Round record (illustrative lab values):
| Step | Observation |
|---|---|
| Prediction | Blue predicted: Sysmon 1 shows the donor parent; EDR creator field exposes the true creator; analytic fires on the mismatch leg |
| Control | Ordinary child of the same image created normally — no legs hold, analytic silent |
| Variant | Spoofed-parent child created — creator-mismatch and session legs both hold; analytic fired in under the agreed latency window |
| Baseline FP test | 14-day baseline replay: 2 hits, both a documented installer pair; allowlisted as a triple with an expiry review date |
| Verdict | Class F cell moves from Logged only to Alerted for this host role; retest scheduled with the sensor's next major version |

### Worked example 2 — AMSI-region protection-change analytic (Sigma-style descriptive form)
Purpose: detect the classic AMSI patch class (Class G, memory leg) independently of AMSI's own results.

Descriptive rule sketch:
- Title: Memory protection change on the AMSI library region followed by script execution.
- Log source: memory protection telemetry — ETW Threat Intelligence as surfaced by the EDR, or the EDR's equivalent memory event.
- Selection (all must hold):
  - The target region is backed by the AMSI library image loaded in the process (the mapping's existence is corroborated by Sysmon Event ID 7 for the same process).
  - The protection transition makes the region writable, or writable-and-executable, or the region's content is written by the owning process.
  - The same process produces script-block telemetry (PowerShell 4104 or equivalent) within a short window after the transition.
- Exclusions: antimalware servicing windows identified by the platform team's change feed; the AMSI provider's own processes are out of scope for this rule (the rule watches assessed hosts' script processes).
- False-positive management: expected near-zero legitimate population; any hit outside the lab is investigated rather than allowlisted on first sight.
- Level: high.

Round record (illustrative lab values):
| Step | Observation |
|---|---|
| Prediction | Blue predicted: protection telemetry fires; 4104 still records the script (AMSI-independent); the analytic's correlation window is the risk |
| Control | Benign script run — AMSI scans normally, no protection transition, analytic silent, 4104 present |
| Variant | Patch-class proof followed by the same script — protection transition recorded, scan events absent for the process, 4104 present; analytic fired on the correlation |
| Baseline FP test | Baseline workload including antimalware definition updates: 0 hits (servicing touched the provider, not the in-process library region, as designed) |
| Verdict | Class G cell moves to Alerted via the memory leg; the absence leg is additionally drafted as a medium-severity hunt |

### Worked example 3 — Unbacked-executable thread-start analytic (Sigma-style descriptive form)
Purpose: detect the execution step shared by the manual-mapping and injection classes, using thread telemetry rather than file telemetry.

Descriptive rule sketch:
- Title: Thread starts in executable memory with no backing image.
- Log source: thread creation — Sysmon Event ID 8 (StartModule / StartFunction empty pattern for cross-process cases) enriched by EDR thread telemetry for local cases.
- Selection (all must hold):
  - The thread's start address does not resolve to any image loaded in the target process.
  - The containing region is private and executable at thread start.
  - The target process is not on the JIT-host list for this host role (JIT list maintained by signer + image + role, not by image name alone).
- Correlation boost: raise severity when the same target process received a cross-process allocation or handle access (Sysmon Event ID 10) from the thread's creator shortly before.
- False-positive management: the JIT list is the whole game — build it from a 14-day baseline of thread-start resolution rates per process before enabling alerting; run in hunt mode until the list stabilises.
- Level: medium-high; high with the correlation boost.

Round record (illustrative lab values):
| Step | Observation |
|---|---|
| Prediction | Blue predicted: Sysmon 8 fires for the cross-process variant with an empty start module; the local variant depends on EDR thread telemetry depth |
| Control | Ordinary plug-in load in the target — thread starts resolve to the loaded image; analytic silent |
| Variant | Marker thread started in a prepared unbacked region — cross-process variant fired as predicted; local variant fired in EDR telemetry but not in Sysmon 8 (Sysmon 8 is a cross-process source — recorded as a source-scope lesson, not a sensor gap) |
| Baseline FP test | Browser and .NET workloads produced thread starts in unbacked memory at high volume until the JIT list was applied by signer + role; post-list FP rate: zero across the baseline set |
| Verdict | Class cell (manual mapping execution step) moves to Alerted for cross-process, Logged only -> hunt for local; the source-scope lesson is added to the team's Sysmon field guide |

### Worked example 4 — Driver-load sequence analytic (Sigma-style descriptive form)
Purpose: detect the BYOVD opening move as a sequence, because the single driver-load event cannot separate a vulnerable driver from a legitimate one quickly enough.

Descriptive rule sketch:
- Title: First-seen or catalogued-vulnerable driver load followed by sensor-health degradation.
- Log sources: Sysmon Event ID 6 (driver load), System Event ID 7045 (service install), and the EDR console's heartbeat / health feed (off-host source).
- Selection (sequence, in order, within a short window):
  - A driver loads whose hash appears in the LOLDrivers catalogue or the Microsoft blocklist set, OR which is first-seen across the fleet on a server-class host outside a change window.
  - Followed by any of: security-process termination, sensor heartbeat loss, or a telemetry-volume drop for the host beyond the silence threshold.
- Single-leg behaviour: the driver leg alone fires at high for blocklist / catalogue hash hits and at medium for first-seen; the sequence completion raises either to critical.
- False-positive management: change-window correlation for the first-seen leg only; catalogue hash hits are never windowed out.
- Level: critical (sequence), high / medium (single leg as above).

Round record (illustrative lab values):
| Step | Observation |
|---|---|
| Prediction | Blue predicted: Sysmon 6 and 7045 both fire for the blocklisted test driver; the load is blocked by policy, so the sequence's second leg is exercised via the simulated-silence drill instead |
| Control | A current, fleet-common driver loads during a maintenance action — no legs hold outside the change window logic; analytic silent |
| Variant | Blocklisted test driver load attempted — blocked by code-integrity policy; CodeIntegrity Operational log and Sysmon 6 both record it; single-leg high fired |
| Sequence drill | Simulated sensor silence after a benign driver load — heartbeat-loss leg fired within the threshold; sequence analytic reached critical in the drill console |
| Verdict | Class (BYOVD) cell recorded as Blocked for the load leg and Alerted for the sequence leg, stated as two separate cells so neither overstates the other |

### Scoring and reporting the exercise programme
| Programme metric | Definition | Healthy direction |
|---|---|---|
| Matrix coverage | Percentage of in-scope classes with a current (this sensor version) verdict | Rising; any class without a current verdict is reported as unknown, never as covered |
| Prediction accuracy | Rounds where blue's sealed prediction matched observed telemetry on the primary source | Rising over time; persistent overconfidence is a training finding |
| Time-to-detect trend | Median alert latency per class across rounds | Falling or stable; a rising trend after a version change is a regression flag |
| FP cost per analytic | Baseline false positives per analytic per validation run | Falling after first tuning; an analytic whose FP cost never falls is redesigned, not endured |
| Residual-gap ageing | Days since each Logged only / Absent cell was last worked | No cell ages silently; ageing is reported with an owner |

The programme's output is the coverage matrix, kept current. Everything else — round records, predictions, exports — exists to make the matrix trustworthy.

## Telemetry pipeline and latency — the stages between action and alert
A detection is not an event; it is a chain. Every stage below can add latency or lose the event entirely, and an assessment that only checks the final console cannot tell a sensor gap from a pipeline gap. Phase 4's miss classification depends on this table.

| Stage | What happens | Typical failure mode | How the assessor isolates it |
|---|---|---|---|
| 1. Generation | Callback, provider, or hook produces the record on the host | The layer was blinded or never registered for this event class | Compare against an independent on-host source (Sysmon vs EDR vs native log) for the same action |
| 2. On-host buffering | The agent queues the record for transport | Buffer loss under load or during agent restart; tamper that stops the agent stops the queue | Local agent logs; deliberate load test in the lab; heartbeat correlation |
| 3. Transport | The record leaves the host for the console / cloud | Network isolation, proxy failure, or throttling drops or delays records | Timestamp comparison: host event time vs console receipt time across the round |
| 4. Ingestion and parsing | The platform parses fields into its schema | Field truncation (long command lines), schema mismatch dropping custom fields, clock skew corrupting sequence analytics | Raw export vs parsed view comparison for one known long-command-line control |
| 5. Analytic evaluation | Rules / hunts evaluate the parsed record | Analytic absent, mis-scoped (wrong host role), or suppressed by an exclusion | The Phase 5 draft-analytic test; exclusion inventory review |
| 6. Alert presentation | The alert reaches a human queue | Severity mapping buries it; deduplication merges it into an unrelated incident | Console search by the round's timestamps; alert-queue audit with the facilitator |
| 7. Retention | Records remain searchable for the investigation window | Short retention silently expires the evidence before the retest | Retention policy record in the configuration pack; retest exports reference the original round's IDs |

Latency budget discipline: the assessment plan states an expected budget per stage for the lab (generation-to-console is the figure most teams track). A round that meets its alert SLA overall but shows one stage consuming nearly all of it is recorded as a latency risk, because production load widens exactly that stage first.

Clock discipline: sequence analytics are only as good as the clocks. The configuration record states each source's timestamp semantics (UTC in Sysmon's UtcTime field; local time in some console views) and the lab hosts' synchronisation state. A "sequence" finding built on mixed time bases is withdrawn and re-derived — this has invalidated real exercise results and the rule exists because of that pattern.

## Sequence analytics — classes are single, intrusions are chained
Single-class analytics are the unit of validation; sequence analytics are the unit of real detection. Documented intrusion reporting (including the BYOVD ransomware pattern in this file's adversary section) chains classes: a tamper class opens, an injection class delivers, a script class executes. The sequences below are the standing correlation drafts the purple-team programme maintains; each names its legs by the class letters used in the deep-dive section.

| Sequence | Legs (in order) | Window | Why the sequence out-scores its legs |
|---|---|---|---|
| Tamper then execute | Class A or G or H signal in a process, followed by sensitive execution from the same process | Minutes | Each leg alone has a servicing / admin explanation; the order removes most of them |
| Driver then silence | Driver-load leg (Sysmon 6 / 7045), followed by heartbeat loss or telemetry-volume collapse | Minutes | Worked example 4; the ransomware pre-encryption pattern as reported |
| Spoof then inject | Class F parentage anomaly at creation, followed by Class B/C-style sensitive operations or a remote thread from the child | Tens of minutes | The spoofed lineage was chosen to hide exactly this follow-on; correlating them defeats the purpose of the first leg |
| Stage then mask | Fresh executable private region (memory-scan concepts), followed by Class D protection rhythm on the same region | One sleep cycle | Staging alone is common in legitimate loaders; staging plus masking rhythm is not |
| Access then move | Sysmon 10 sensitive-target access, followed by the accessor's first network connection (Sysmon 3) or first child process | Minutes | Credential-access tooling must eventually use what it took; the follow-on is the confirmation |
| Silence then act | Provider-silence leg (Class H) scoped to a host, followed by script or LOLBin execution on that host with reduced logging | Hours | The silence was purchased to hide the action; any action inside the window inherits suspicion |

Sequence engineering rules:
- Every leg must be independently logged. A sequence built on an alert-only leg cannot be hunted retrospectively; build sequences from telemetry, and let the sequence itself be the alert.
- Windows are set from baseline inter-leg timing, not from intuition, and are recorded in the analytic draft next to the FP counts.
- A sequence that fires is investigated as its own incident shape, with the legs as chapters — responders who split it back into single events lose the context that made it fire.

## Hunt library — standing hunts derived from this file's classes
Hunts are the logged-only cells' working form: scheduled queries over retained telemetry that look for a class's residue without alerting. Each hunt below names its class, its residue, and its promotion rule (when a hunt becomes an alert).

| Hunt | Class | Residue sought | Data source | Promotion rule |
|---|---|---|---|---|
| Library integrity drift | A | Processes whose monitored-library pages diverge from disk outside servicing windows | EDR integrity telemetry | Promote when a divergence coincides with a sensitive outcome in the same process |
| Orphan stub regions | B | Small executable private regions in non-JIT processes that never host a thread | ETW-TI allocation history | Promote on co-occurrence with any sensitive operation |
| Thin-stack operations | B / C | Sensitive operations whose stacks fall below the control-derived frame template | EDR stack telemetry | Promote after the template is validated per operation type in two consecutive exercises |
| Protection rhythm | D | Private regions with repeated protection transitions in a regular cadence | ETW-TI protection history | Promote when a scan verdict for the region was ever non-clean |
| Unwound-stack anomalies | E | Stacks failing return-site or unwind validation in otherwise ordinary processes | EDR stack diagnostics | Stays a hunt until the product's validation depth is documented or exercise-proven |
| Donor-parent children | F | Children claiming high-value donor parents, scored by baseline pair frequency | Sysmon 1 + baseline table | Promote the creator-mismatch leg (worked example 1); keep frequency-only hits as hunts |
| Scan-absent script hosts | G | Script hosts with 4104 volume but no corresponding scan events against their own baseline | 4104 + AMSI provider telemetry | Promote the memory leg (worked example 2); absence alone stays a hunt |
| Scoped provider silence | H | Per-process / per-host provider volume drops against role baselines | Consumer-side volume monitoring | Promote host-scoped silence in sequence with execution (sequence table above) |
| First-seen drivers, fleet-wide | BYOVD | Driver hashes never before seen on any fleet host, ranked by signer rarity | Sysmon 6 aggregated | Catalogue hits alert immediately; first-seen stays a hunt outside server change windows |
| Unbacked region ageing | Mapping | Unbacked executable regions persisting across scan cycles without executing | Scan region inventory | Promote on thread-start or protection-change escalation |
| Sensitive-target access census | Injection support | All non-allowlisted accessors of credential-store and security processes, weekly census | Sysmon 10 | Census is the allowlist's audit; new accessor shapes become candidate analytics |
| Autologger drift | H | Any change to Autologger / session configuration keys, diffed weekly against the golden record | Sysmon 12-14 | Any unexplained diff promotes immediately — the legitimate change rate is near zero |

> [!WARNING]
> Hunt governance: every hunt has an owner, a cadence, and a written disposition for its hits (benign-explained, promoted, or escalated). A hunt whose hits are never dispositioned is deleted at the quarterly review — undispositioned hunts are how residue libraries become noise archives.

### Worked example 5 — Indirect-syscall stack analytic (Sigma-style descriptive form)
Purpose: detect the indirect syscall class (Class C) by validating the full stack chain on sensitive operations, extending worked example discipline from the earlier walkthrough into a standing analytic.

Descriptive rule sketch:
- Title: Sensitive operation with a stack frame that does not resolve to a loaded module.
- Log source: EDR stack capture attached to sensitive memory / thread operations (the ETW-TI outcome set as surfaced by the sensor).
- Selection (all must hold):
  - The operation is in the sensitive set recorded for Class B / C tuning (cross-process allocation or write, remote thread creation, protection change to executable on a remote or freshly allocated region).
  - The captured stack, walked to the product's documented depth, contains at least one frame whose address resolves to no loaded module in the process, OR the return address below the system-library frame is unbacked.
  - The process is not a JIT host for this role (signer + role list, as in worked example 3).
- Exclusions: documented low-level system utilities by signer, each with a named owner and review date.
- False-positive management: two exercise cycles in hunt mode before alerting; frame-resolution failures caused by the sensor's own walk limits are classified as pipeline findings, not detections.
- Level: high.

Round record (illustrative lab values):
| Step | Observation |
|---|---|
| Prediction | Blue predicted: hook layer silent (by construction), kernel outcome present, stack leg is the whole question |
| Control | Identical operation via the ordinary library route — full chain resolves; analytic silent |
| Variant | Indirect-route operation — outcome identical in kernel telemetry; the frame below the library frame unbacked; analytic fired |
| Variant-of-variant | The neighbouring variant with additional synthetic framing (Class E overlap) — return-site validation leg fired where frame resolution alone would have passed; recorded as the Class E hunt's first exercise evidence |
| Baseline FP test | Browser + .NET + a signed low-level utility: JIT hosts excluded by list; the utility produced one hit, dispositioned to the signer exclusion with a review date |
| Verdict | Class C cell moves to Alerted (this build, this policy, this walk depth — qualifiers recorded); Class E cell remains Logged only with a hunt, honestly reflecting its research-stage status |

Lesson carried into the matrix: Classes B, C, and E are one detection problem at three depths — origin, chain, and authenticity. The matrix keeps them as separate rows because products genuinely differ per depth, but the analytic backlog treats them as one epic, and a fix at the deeper level is retested against all three rows.

### Detection-engineering pitfalls specific to this domain
| Pitfall | Why it happens | Consequence | Counter-practice in this file |
|---|---|---|---|
| Alerting on the tampered layer's own report | The hook / provider log is the easiest source to query | The class that blinds the layer blinds the detection | Every analytic names a source outside the layer its class acts on (selection matrix) |
| Treating absence as a sensor gap without checking configuration | Exclusions and disabled event classes look identical to blindness | Vendor escalations for the team's own config | The Sysmon reading rules: absent ID has three causes; the record states which |
| Writing the analytic against the proof artefact instead of the class | The proof is concrete; the class is abstract | The next variant walks past a rule fitted to one sample | Variant retest rule in the regression discipline: one neighbouring variant after every fix |
| Ignoring the sensor's own footprint | The sensor hooks, injects, and scans — it is part of the memory landscape it inspects | Integrity analytics fire on the sensor itself; scan comparisons whitelist nothing and drown | Known-patcher whitelists begin with the sensor and servicing, stated explicitly in the scan concepts |
| Severity inflation for research-stage classes | Rare classes make impressive findings | SOC attention misallocated away from low-precondition classes | Severity guidance weights by precondition and in-the-wild evidence; Class E is labelled research-stage in every artefact |
| Letting the coverage matrix become a compliance exhibit | Matrices are easy to present and hard to keep honest | Cells stay green after the version that earned them is gone | Per-version verdicts and the quarterly regression rule; a stale cell is reported as unknown |

## Field-level reference — the events the analytics are built from
Analytics fail at the field level more often than at the concept level. These tables fix the exact fields used by this file's analytics for the three highest-value Sysmon events, plus the operation classes of the Threat Intelligence provider as documented in Microsoft's and published sensor research. Field names are as emitted; where a field's semantics are commonly misread, the misreading is called out.

### Sysmon Event ID 1 (ProcessCreate) — fields that carry analytic weight
| Field | What it actually contains | Analytic use | Common misreading |
|---|---|---|---|
| ProcessGuid | A GUID unique to this process instance across the host's Sysmon lifetime | Join key for every other event about this process | Treating ProcessId as a stable join key — PIDs are reused; the GUID is the identifier |
| ParentProcessGuid | GUID of the reported parent process instance | Pair-frequency baselining for Class F | Assuming it identifies the creator — it identifies the reported parent, which is the field the spoofing class influences |
| ParentProcessId / ParentImage / ParentCommandLine | The reported parent's identity as recorded at creation | Donor-parent selection legs in worked example 1 | Reading ParentImage as ground truth rather than as a claim to be corroborated |
| Image / CommandLine | The child's image path and full command line as created | LOLBin and script-host analytics | CommandLine can be modified in memory after creation; the event records the creation-time value, which is precisely its evidentiary value |
| IntegrityLevel | The child's mandatory integrity level | Session / privilege mismatch legs | Ignoring it — a medium-integrity child of a system donor is a scored anomaly input |
| Hashes | Configured hash algorithms over the image (e.g. SHA256, IMPHASH when configured) | Image identity independent of path | Assuming hashes exist when the configuration did not enable the algorithm |
| LogonGuid / User | The logon session and account context | Session-mismatch legs (Class F), identity correlation | Comparing User strings across sources with different formatting instead of comparing session GUIDs |
| CurrentDirectory | The child's working directory at creation | Writable-directory execution legs | Rarely collected in summaries, yet it separates installed-tool execution from staged execution |

### Sysmon Event ID 10 (ProcessAccess) — fields that carry analytic weight
| Field | What it actually contains | Analytic use | Common misreading |
|---|---|---|---|
| GrantedAccess | The access mask actually granted (after any object-callback stripping), as a hexadecimal mask | The LSASS and cross-process access analytics; documented analytic masks for credential-store access cluster around read + virtual-memory operation rights | Alerting on the requested access when the source records granted — the granted mask is what the accessor can actually use, and stripping by a registered callback is visible exactly here |
| SourceImage / TargetImage | Accessor and target images | The source-target pair analytics | Scoping by target alone — the same mask to the same target is routine for the sensor and anomalous for an unsigned accessor |
| CallTrace | Stack of the accessor at open time, as symbolised addresses with module offsets | Stack legs for access analytics; frames outside loaded modules corroborate Classes B / C in sequence | Discarding it as decoration — it is the only stack Sysmon itself ships |
| SourceProcessGuid / TargetProcessGuid | Instance-stable identifiers for both parties | Sequence joins (access-then-move) | Joining on PID and silently merging two process lifetimes |

### Sysmon Event ID 8 (CreateRemoteThread) — fields that carry analytic weight
| Field | What it actually contains | Analytic use | Common misreading |
|---|---|---|---|
| StartAddress | The address the remote thread begins executing | Unbacked-start analytics (worked example 3) | Treating the address as meaningful without resolving its backing region in the target |
| StartModule | The module containing StartAddress, when it resolves | Empty StartModule with a resolvable-looking address is the manual-mapping residue | Assuming an empty StartModule means a sensor failure — it is the signal |
| StartFunction | The function name when symbol resolution succeeds | Legitimate-injection discrimination (known framework entry points) | Expecting it populated for private code — it will not be, by construction |
| SourceImage / TargetImage | Creator and target of the remote thread | Source-target allowlist pairs (debuggers, security tooling) | Allowlists keyed on target only, which blind the rule to new sources |

### ETW Threat Intelligence — operation classes (as surfaced by PPL consumers and EDRs)
The provider's events are consumed through protected consumers, so most assessors meet them as EDR telemetry rather than raw ETW. The operation classes below are the documented vocabulary for that telemetry; findings should name the class, not paraphrase it.

| Operation class | What it records | Classes it serves |
|---|---|---|
| Remote virtual-memory allocation | Cross-process allocation with size and protection | Injection staging, manual mapping (Classes B / C outcome leg) |
| Local virtual-memory allocation (sensitive cases) | Allocation patterns the provider flags for local processes | Staging within the accessor's own process |
| Virtual-memory protection change | Protection transitions, local and remote, with the new protection | Sleep-masking rhythm (Class D), preparation steps of mapping classes |
| Cross-process memory write | Writes into another process's memory | Injection delivery step |
| Remote thread creation | Thread creation into another process at provider fidelity | Injection execution step; corroborates Sysmon 8 |
| Thread context operations | Getting / setting thread context cross-process | Thread-redirection family |
| Asynchronous procedure call operations | APC queuing to threads in other processes | APC-based injection variants |
| Credential-store access patterns | Operations against the credential store process's memory as surfaced by the provider | The ETW-TI leg of the LSASS analytics |

Reading rule: ETW-TI records that the operation occurred and its parameters; it does not record which userland route requested it. That asymmetry — outcome visible, route invisible — is the single most important fact in this file, and it is why outcome-based analytics survive every userland class.

## Per-class assessment question bank
Before any round, the lead assessor answers these questions in writing for the class under test. They are the Phase 2 hypothesis discipline made concrete; a round whose questions are unanswered does not start.

| Class | Questions that must be answered before execution |
|---|---|
| A — Hooking tamper | Which libraries does this sensor hook, per its documentation? Does it self-check hook integrity, and at what trigger? What does its heartbeat report when integrity is lost? Which kernel source will corroborate the outcome leg? |
| B — Direct syscalls | Which operations does the sensor treat as sensitive enough to capture stacks for? What walk depth and resolution does it document? Is the JIT-host exclusion list current for this host role? |
| C — Indirect syscalls | Does the sensor validate below the top frame? Does it compare against per-operation stack templates or only module resolution? What did the control run's stack for this exact operation look like? |
| D — Sleep masking | What are the product's scan triggers and, if periodic, its interval behaviour? Does it retain per-region verdict history? Can the lab observe a verdict change across the masking cycle? |
| E — Stack spoofing | Which validation legs exist (return-site, unwind, history correlation) per vendor documentation, and which are only claimed in marketing material? What is the fail-open / fail-closed behaviour on unwalkable stacks, proven by the corrupted-stack control? |
| F — PPID spoofing | Does the EDR's process record expose the kernel creator, or only the reported parent? Which legitimate attribute-based creators exist in this environment, by signer? What is the baseline pair-frequency table's coverage window? |
| G — AMSI tamper | Does 4104 analysis run independently of AMSI verdicts in the local pipeline? Is the amsi.dll region's protection telemetry available, and from which source? What is each script host's scan-event baseline? |
| H — ETW tamper | Which providers feed which production detections (the inventory, filled in for this environment)? What are the per-provider silence thresholds? Who owns Autologger configuration changes in change management? |
| BYOVD | Is the blocklist enabled and current on this exact host (verified, not assumed)? Is HVCI on? What is the heartbeat-loss threshold, and has the simulated-silence drill ever been run before this assessment? |

## Coverage quick-reference card
The whole file compressed to the card an assessor carries into the lab. If a claim in a finding contradicts this card, the finding is wrong or the card is out of date — either way, one of them gets corrected before the report ships.

| If the class acts on… | It cannot hide… | So the analytic lives in… |
|---|---|---|
| Userland hooks (A) | Kernel outcomes, its own integrity residue | Integrity telemetry + outcome correlation |
| The transition route (B, C) | The operation's kernel outcome, the stack's deep shape | Stack validation on sensitive outcomes |
| Its own memory at rest (D) | The protection rhythm, verdict history across scans | Trigger-based scanning + sequence analytics |
| The presented stack (E) | Return-site accuracy, unwind coherence, execution history | Deep validation, honestly labelled research-stage |
| Reported parentage (F) | The kernel's creator record, session facts | Creator / session / baseline correlation |
| The in-process scanner (G) | 4104 content, the scan region's memory telemetry | Three-leg structure: memory, absence, disagreement |
| The event feed (H) | Sibling feeds, session configuration records, scoped silence itself | Provider-health monitoring with thresholds |
| The kernel itself (BYOVD) | Everything recorded before the driver loaded, and the silence afterwards | Driver-load analytics + independent heartbeat alerting |

## Analytic lifecycle — from draft sketch to standing detection
The analytics drafted in exercises decay unless they are managed as artefacts with a lifecycle. This section is the management discipline that connects the purple-team rounds to production detection content.

| Stage | Artefact state | Entry test | Exit test |
|---|---|---|---|
| Sketch | Sigma-style descriptive form in the exercise record | Names its sources, legs, and expected false positives | A second engineer can implement it without asking the author a question |
| Hunt | Scheduled query, hits dispositioned by an owner | Runs against retained telemetry for at least one full baseline cycle | FP population is enumerated, not estimated |
| Candidate alert | Alerting in the lab / staging pipeline only | FP rate measured against the baseline workload set | FP rate inside the team's agreed budget for its severity |
| Production alert | Live in the SOC queue with a runbook reference | Runbook states the class, the legs, and the first three investigation steps | First production firing (true or false) is reviewed and the review is filed |
| Tuned | Adjusted after production evidence | Change recorded with the evidence that motivated it | Retest round for its class is scheduled (regression discipline) |
| Retired | Removed or replaced | A named successor analytic or a documented decision that the class is covered elsewhere | Coverage matrix updated in the same change — a retired analytic with a green matrix cell is a false claim |

Lifecycle rules:
- An analytic's severity is set by its measured FP rate and the class's precondition weighting, not by the author's enthusiasm at draft time.
- Every production analytic carries its creation provenance: which exercise round, which control and variant exports, which sensor version. Provenance is what makes a later regression verdict possible.
- Exclusions and allowlists inside an analytic are sub-artefacts with their own review dates; the analytic's review is incomplete if its allowlists were not reviewed with it.
- When a sensor version changes, analytics do not automatically re-validate. The quarterly regression re-run is what re-earns their production status, and the matrix records the version each analytic was last validated against.

### Worked example 6 — Hollowing corroboration analytic (Sigma-style descriptive form)
Purpose: detect the process image replacement class by corroborating Sysmon's dedicated tampering event with creation context, rather than relying on either alone.

Descriptive rule sketch:
- Title: Process tampering event with anomalous creation context.
- Log sources: Sysmon Event ID 25 (ProcessTampering) as the primary leg; Sysmon Event ID 1 for the same ProcessGuid as the context leg.
- Selection:
  - Primary: Event ID 25 records an image-replacement type for the process.
  - Context boost (any one raises severity): the creating parent is a script host or LOLBin-class process; the child's command line is empty or minimal relative to its image's baseline; the child makes a network connection (Sysmon Event ID 3) or creates a remote thread (Event ID 8) shortly after the tampering event.
- False-positive management: the legitimate population for image replacement is near zero; hits are investigated, not allowlisted, on first sight. Any recurring legitimate source discovered is documented with its vendor explanation before any exclusion is written.
- Level: high; critical with the network or remote-thread boost.

Round record (illustrative lab values):
| Step | Observation |
|---|---|
| Prediction | Blue predicted: Event ID 25 fires (the lab's Sysmon version supports it); the open question was console correlation, not generation |
| Control | The same host image created and run normally — no tampering event; analytic silent |
| Variant | Benign marker run under the replaced-image proof — Event ID 25 fired with the replacement type; the EDR console surfaced its own memory-divergence record for the same process; both legs present |
| Baseline FP test | Full baseline workload plus the software-distribution cycle: zero tampering events |
| Verdict | Class cell (hollowing) recorded Alerted with two independent sources named; the finding notes the version gate (Sysmon v13+ for Event ID 25) so the verdict is not generalised to older deployments |

Lesson: the highest-fidelity events still earn their severity from corroboration. Event ID 25 alone would have been a high; Event ID 25 plus the creation context is what lets a responder act without a second verification round — and stating the version gate in the verdict is what keeps the claim true outside this lab.

### Programme roles in the analytic lifecycle — who signs what
| Decision | Owner | Evidence they sign against |
|---|---|---|
| Sketch accepted as a hunt | Detection engineering lead | The exercise record and its FP expectations |
| Hunt promoted to candidate alert | Detection engineering lead + SOC representative | Measured FP rate over the baseline cycle |
| Candidate promoted to production | SOC lead | Runbook exists; first-firing review is scheduled |
| Analytic tuned after production evidence | Analytic author | The firing review or exercise retest that motivated the change |
| Analytic retired | Detection engineering lead | Successor coverage named; matrix updated in the same change |
| Class cell marked covered in the matrix | Facilitator / scorer | A current-version exercise verdict — never an analytic's existence alone |

The signature table exists because the most common programme failure is a coverage claim with no accountable name attached. Every green cell in the matrix traces to a person, a round, and a sensor version; a cell that cannot produce all three on demand is reclassified as unknown at the next review, without debate.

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



Primary entry points (verified):

- [MITRE ATT&CK, Impair Defenses: Disable or Modify Tools (T1562.001)](https://attack.mitre.org/techniques/T1562/001/) — technique page, procedure examples and detections.
- [MITRE ATT&CK, Process Injection (T1055)](https://attack.mitre.org/techniques/T1055/) — injection sub-techniques cited above.
- [MITRE ATT&CK, Native API (T1106)](https://attack.mitre.org/techniques/T1106/) — native-API execution technique page.
- [MITRE ATT&CK, OS Credential Dumping: LSASS Memory (T1003.001)](https://attack.mitre.org/techniques/T1003/001/) — LSASS access technique page.
- [Microsoft Learn, Sysmon](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon) — Sysmon event IDs and schema.
- [Microsoft Learn, Antimalware Scan Interface reference](https://learn.microsoft.com/en-us/windows/win32/amsi/antimalware-scan-interface-reference) — AMSI enumerations, functions and interfaces.
- [Microsoft Learn, Antimalware Scan Interface functions](https://learn.microsoft.com/en-us/windows/win32/amsi/antimalware-scan-interface-functions) — AmsiScanBuffer and related scan functions.
- [Microsoft Learn, Event Tracing for Windows (ETW)](https://learn.microsoft.com/en-us/windows/win32/etw/event-tracing-portal) — ETW provider/session model behind ETW-TI telemetry.
- [Microsoft Learn, PsSetCreateProcessNotifyRoutineEx](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntddk/nf-ntddk-pssetcreateprocessnotifyroutineex) — kernel process-creation callback documentation.
- [SigmaHQ, Sigma rule repository](https://github.com/SigmaHQ/sigma) — Sysmon Event 8/10/25 detection-pattern index.
- [LOLDrivers](https://www.loldrivers.io/) — vulnerable/malicious driver catalogue for BYOVD analytics.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-edr-evasion - generator for the evasion stack.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_edr_evasion.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py edr-evasion --help
```

Sinopsis: `usage: offensive_edr_evasion [-h] [--out OUT] [--only [ONLY ...]] [--show SHOW] [--list]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py edr-evasion --out 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py edr-evasion --evidence ./evidence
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
| `--show SHOW` | — |
| `--list` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
