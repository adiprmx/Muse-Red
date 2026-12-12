---
name: anti-analysis-techniques
description: Catalogue anti-analysis defences from the analyst's perspective: debugger, VM and sandbox detection, timing checks, packing and crypters, obfuscation and environment keying, how each is recognised, and how each is lawfully countered during authorized analysis.
---
# Anti-Analysis Techniques
Recognise every check a protected sample runs against you, name the artefact it reads, and counter it at the cheapest lawful layer inside your own laboratory.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
Anti-analysis is the set of techniques a program uses to detect or resist examination.
It does not hide what the program does in the way encryption hides data.
It changes what the program does when it believes it is being watched:
exiting early, sleeping, taking a decoy branch, refusing to decrypt,
or running only on one intended machine.
MITRE ATT&CK gives the analyst a shared vocabulary for these behaviours.
Debugger Evasion is ATT&CK T1622.
Virtualization and Sandbox Evasion is ATT&CK T1497, with sub-techniques
T1497.001 System Checks, T1497.002 User Activity Based Checks and
T1497.003 Time Based Evasion.
Obfuscated Files or Information is ATT&CK T1027, and Software Packing is T1027.002.
Execution Guardrails is ATT&CK T1480, and Environmental Keying is T1480.001.
This skill uses those identifiers so findings map directly to detection engineering.

The analyst's model is simple and it drives the whole skill.
A debugger, a virtual machine, a sandbox and an instrumentation framework
each leave measurable artefacts: flags in process structures, breakpoints in code,
slower execution, unusual parents, missing user activity, hypervisor fingerprints.
Every anti-analysis check reads one or more of those artefacts and compares
the reading against the value a clean, real, unattended-by-an-analyst run would give.

> **The principle:** Find what the check reads, and the check stops being mysterious.

Countering it means making the sample observe the clean value, at one of four layers:
hide the artefact, patch the check, hook the query, or fix the environment.

Families covered in this skill:
| Family | ATT&CK anchor | One-line essence |
|---|---|---|
| Debugger detection | T1622 | The process asks whether a debugger is attached, directly or indirectly |
| VM and sandbox detection | T1497.001 | The process fingerprints hypervisor and laboratory artefacts |
| User-activity checks | T1497.002 | The process looks for evidence that a human uses this machine |
| Timing checks | T1497.003, also used under T1622 | The process measures time and infers stepping, breakpoints or time acceleration |
| Anti-instrumentation | No single ID; seen with T1622 and T1497 | The process looks for hooks, injected modules and frameworks such as Frida |
| Packing and crypters | T1027.002 | The real code is compressed or encrypted on disk and rebuilt only in memory |
| Code obfuscation | T1027 | Flattening, string encryption, opaque predicates and MBA rewrite code to resist reading |
| Anti-disassembly | T1027 | Bytes are arranged so linear disassembly desynchronises or decoders mislead |
| Anti-dumping and integrity | Related to T1027 | The process resists memory dumping or detects that its code was modified |
| Environment keying | T1480.001 | The payload decrypts or runs only when target-specific environment values are present |
| Execution guardrails generally | T1480, T1480.002 for Mutual Exclusion | Preconditions gate execution before payload logic runs |

Provenance discipline used throughout this skill:
- Techniques are labelled proven in the wild when public incident research,
  vendor reporting or long-running public catalogues document real samples using them.
  The public al-khaser proof-of-concept catalogue (GPL-2.0) and the older Pafish tool
  exist precisely because these checks recur across real malware families.
- Techniques are labelled historical or outdated where modern operating systems,
  hypervisors or processor behaviour have neutralised them. They still appear in
  old samples and in checklists copied from old sources, so they are catalogued,
  but flagged, so analyst time is not wasted treating them as live threats.
- Techniques are labelled laboratory or theoretical where they are published
  as research but rarely observed in real samples.
Contradictions between sources are resolved in favour of primary documentation:
Microsoft documentation and headers for Windows structures and APIs,
Intel and AMD manuals for processor behaviour, the Linux man pages for ptrace,
and ATT&CK for technique taxonomy. Where practitioner sources disagree on a
threshold or a value, this skill gives the range and says it is a range.

A note on intent: the same checks appear in commercial protectors defending
licensed software, in games, in malware, and in CTF challenges.
The analyst's task under authorization is identical in each case:
recognise the check, record it as a finding, and counter it inside the laboratory
only as far as the engagement requires.

## When to use
Use this skill when any of the following holds true.
| Situation | Visible symptom | First move |
|---|---|---|
| Sample exits immediately under a debugger | Clean run works, debugged run quits silently | Check debugger-detection family first |
| Sample behaves in a VM but not on metal, or the reverse | Behaviour differs by environment | Inventory VM and sandbox checks |
| Sample sleeps or stalls in a sandbox | No activity inside the analysis window | Look for timing and user-activity checks |
| Sample is inert everywhere in the laboratory | No payload behaviour at all | Suspect environment keying or a missing guardrail value |
| Static analysis shows almost no code | Few imports, huge high-entropy section | Treat as packed; plan unpacking |
| Decompiler output is nonsense in key functions | Flattened graph, encrypted strings, impossible branches | Classify the obfuscation before reading logic |
| Breakpoints seem to be ignored or cause crashes | Software breakpoints vanish, exceptions misbehave | Look for breakpoint scanning, checksums and exception tricks |
| Code runs before the entry point | Behaviour happens before the first breakpoint | Inspect TLS callbacks and constructors |
| Hooks or Frida scripts are detected | Process dies when instrumentation attaches | Work through the anti-instrumentation family |
| Analysis results differ between runs | Non-deterministic exits or decoy behaviour | Log which check fired; do not guess |

Do not use this skill as the primary route when:
- The sample simply crashes from a genuine bug or a missing dependency.
  Prove the crash is a check before treating it as one.
- The question is purely about a program's ordinary business logic.
- The target is a web script whose only defence is source obfuscation;
  that is a JavaScript deobfuscation task, although the obfuscation
  taxonomy in this skill still helps name what is seen.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission relied upon, in writing.
Active steps include executing an unknown sample, attaching a debugger to a
process on a shared system, patching a binary that will leave the laboratory,
and defeating a licensing or integrity control on software the analyst does not own.
Authorized use only, limited to:
- Own binaries and samples, and samples lawfully obtained for analysis.
- CTF and training targets provided for that purpose.
- Binaries and systems the owner has engaged the analyst to assess.
- Malware samples handled inside an isolated analysis laboratory
  under the laboratory's handling rules, with no route to production networks.

Record the following before proceeding:
| Field | What to record |
|---|---|
| Target | Sample hashes, source of the sample, application and build |
| Scope | Static only, dynamic in laboratory, patching permitted or not |
| Permission | Owner, engagement reference, CTF context or laboratory authority |
| Environment | Laboratory host, VM configuration, network isolation and snapshot state |
| Handling | Malware handling rules, storage, retention and destruction requirements |
| Deliverable | Whether patched binaries may be produced, or analysis notes only |

If any field cannot be recorded, stop and escalate.
Additional hard limits for this skill:
- Never detonate an unknown sample outside the isolated laboratory.
- Never counter a check on a third party's live system or service.
- Patching is an analysis technique on the laboratory copy.
  A patched binary is evidence, not a deliverable, unless the scope says otherwise.
- Kernel-mode anti-anti-debug tooling requires test-signing and a disposable
  laboratory VM; never install it on a workstation that matters.
- Record the sample by cryptographic hash before and after any patch.

## Workflow

```mermaid
flowchart TD
    A["1 · Intake and laboratory preparation"] --> B["2 · Static triage for anti-analysis indicators"] --> C["3 · Classification"] --> D["4 · Controlled first run"] --> E["5 · Debugger-detection counters"] --> F["6 · VM, sandbox and timing counters"] --> G["7 · Unpacking"] --> H["8 · Deobfuscation"] --> I["9 · Environment keying investigation"] --> J["10 · Reporting and closure"]
```

### Phase 1 - Intake and laboratory preparation
1. Record authorization fields from the section above.
2. Hash the sample and preserve a pristine copy.
3. Snapshot the laboratory VM before any execution.
4. Confirm network isolation matches the scope: none, simulated services, or monitored egress.
5. Prepare two environments where possible: the standard analysis VM and a hardened variant.
6. Decide static-first or dynamic-first based on packing indicators.

### Phase 2 - Static triage for anti-analysis indicators
1. Inspect headers, sections, imports and exports with a PE or ELF viewer.
2. Measure per-section entropy and note anomalies using the entropy table in Techniques.
3. List imports associated with checks: debugger APIs, timing APIs, VM artefact queries.
4. Extract strings, including a FLOSS-style pass for encoded strings where available.
5. Search for known artefact strings: hypervisor names, driver names, analysis tool names.
6. Check for TLS callbacks in PE targets before any execution.
7. Check entry-point location and section permissions for packing signs.
8. Record every candidate check in the evidence log with its location.

### Phase 3 - Classification
1. Assign each candidate to a family from the Overview table.
2. Map each candidate to its ATT&CK identifier.
3. Mark each candidate proven, suspected or disproven as evidence arrives.
4. Identify layering order: which check runs first, often in a TLS callback or constructor.
5. Decide the counter layer per check: hide, patch, hook or fix the environment.
6. Prefer counters that cover many checks at once before patching checks one by one.

### Phase 4 - Controlled first run
1. Run the sample without a debugger and observe baseline behaviour.
2. Run under the debugger with anti-anti-debug protection enabled from the start.
3. Log process exits, exception behaviour and timing anomalies.
4. If the sample goes inert, identify the earliest divergent point between runs.
5. Compare behaviour between the standard VM and the hardened VM.
6. Never conclude a sample is benign from a laboratory run that checks may have suppressed.

### Phase 5 - Debugger-detection counters
1. Enable the user-mode hiding layer first (ScyllaHide class tooling).
2. Verify PEB fields and API answers read clean values inside the target.
3. Escalate to kernel-mode hiding (TitanHide class tooling) only when user-mode hooks are insufficient.
4. Patch individual checks that survive, one at a time, retesting after each patch.
5. Use hardware breakpoints where software breakpoint scanning is present.
6. Record every counter applied, so behaviour claims can be scoped to it.

### Phase 6 - VM, sandbox and timing counters
1. Harden the VM using the artefact checklist in Techniques.
2. Provide realistic user activity and machine history where checks require it.
3. Defeat sleep acceleration artefacts by letting real time pass or by correcting clock answers consistently.
4. Re-run environment test tooling (al-khaser or Pafish class) against the hardened VM and record remaining detections.
5. Treat a check that still fires as a finding about the laboratory, not only about the sample.

### Phase 7 - Unpacking
1. Confirm packing with entropy, section and import evidence together.
2. Try the packer's own unpacker where one exists, as with UPX and its documented decompression option.
3. Otherwise run to the original entry point (OEP) under a debugger, dump memory and rebuild imports.
4. Validate the dump: entry point, imports, strings and at least one known function must read correctly.
5. Keep the packed original and the dump as separate hashed artefacts.
6. Re-run static triage on the dump; virtualized or obfuscated functions may remain inside it.

### Phase 8 - Deobfuscation
1. Recover strings first; they unlock context for everything else.
2. Simplify MBA expressions with a simplifier or symbolic execution.
3. Prove and prune opaque predicates; remove only proven-dead branches.
4. Deflatten control flow by recovering dispatcher state transitions.
5. Verify every transform against runtime samples before trusting the cleaned output.
6. Analyse behaviour only from the deobfuscated form, never from the obfuscated form.

### Phase 9 - Environment keying investigation
1. Identify what environment values the sample reads before its payload stage.
2. Determine weak form (keyed decision) versus strong form (keyed decryption) using the table in Techniques.
3. For weak form, patch or satisfy the comparison inside the laboratory.
4. For strong form, recover the required values from engagement evidence or declare the payload unrecoverable without them.
5. Never guess target values and present a failed decryption as a negative finding about the payload.

### Phase 10 - Reporting and closure
1. Assemble evidence using the Evidence, Finding, Path structure.
2. List every check found, its family, its ATT&CK mapping and the counter that defeated it.
3. List checks suspected but not proven, separately.
4. State laboratory limitations plainly: what the environment could not satisfy.
5. Restore snapshots and dispose of samples per the recorded handling rules.

## Techniques
### Debugger detection: API-based checks (Windows)
All values in this section are documented in Microsoft documentation, the Windows
headers, or the widely used anti-debugging literature that ScyllaHide's own
documentation corroborates.
| Check | Mechanism | Clean value | Debugged value | Primary counter |
|---|---|---|---|---|
| IsDebuggerPresent (kernel32) | Returns the PEB BeingDebugged byte | 0 (FALSE) | 1 (TRUE) | Hook the API to return 0, or clear the PEB byte |
| CheckRemoteDebuggerPresent (kernel32) | Internally queries ProcessDebugPort for a supplied process handle | FALSE written to the output BOOL | TRUE written | Hook the API or the underlying native query |
| NtQueryInformationProcess, ProcessDebugPort (class 7, 0x07) | Kernel reports the debug port handle | 0 | Non-zero | Hook the native query and return 0 for this class |
| NtQueryInformationProcess, ProcessDebugObjectHandle (class 30, 0x1E) | Kernel reports the debug object handle; success itself indicates debugging | Call fails with STATUS_PORT_NOT_SET on a clean process per practitioner documentation | Call succeeds and returns a handle | Hook and force the clean failure for this class |
| NtQueryInformationProcess, ProcessDebugFlags (class 31, 0x1F) | Returns the inverse of the debug-inherit flag; semantics are inverted | Non-zero (commonly 1) | 0 | Hook and return the clean non-zero value |
| NtQuerySystemInformation and object queries | Enumerating handles or objects can reveal a debug object | No debug object present | Debug object present | Kernel-level hiding where user-mode hooks cannot reach |
| OutputDebugString behaviour | Last-error and delivery behaviour differ when a debugger listens; a classic documented check | No listener behaviour | Listener behaviour | Covered by ScyllaHide-class hooking of the API |
| NtClose with an invalid handle | Raises an exception only when a debugger is present, a documented trick | No exception | Exception raised | Hook NtClose handling or handle the exception in the debugger |
| DebugActiveProcess and self-debugging | Sample attaches a debugger to itself or a child attaches to the parent, occupying the single debugger slot | Slot free for the analyst | Slot occupied | Block the child attach, or analyse and neutralise the watchdog child |
| NtSetInformationThread, ThreadHideFromDebugger (class 17, 0x11) | Hides the calling thread from the debugger so breakpoints and events stop arriving for it | Thread visible | Thread hidden after the call | Hook the call and make it a no-op, as ScyllaHide does |

Inverted-value warning: ProcessDebugFlags is the classic analyst error.
Its debugged value is 0 and its clean value is non-zero, the opposite of ProcessDebugPort.
A hook written from the wrong row of this table announces the debugger it meant to hide.

### Debugger detection: direct structure reads (Windows)
These checks read the same facts without calling a hookable API.
The PEB is reached at FS:[0x30] on x86 and GS:[0x60] on x64.
| Field | Offset x86 | Offset x64 | Clean value | Debugged value | Counter |
|---|---|---|---|---|---|
| PEB.BeingDebugged | 0x02 | 0x02 | 0 | 1 | Clear the byte in the target process |
| PEB.NtGlobalFlag | 0x68 | 0xBC | 0 | 0x70, the combination FLG_HEAP_ENABLE_TAIL_CHECK (0x10), FLG_HEAP_ENABLE_FREE_CHECK (0x20) and FLG_HEAP_VALIDATE_PARAMETERS (0x40) | Clear the field |
| Heap Flags (via PEB ProcessHeap) | Layout varies by Windows version | Layout varies | Ordinary flag combination | Debug flag combination present | Normalise through ScyllaHide-class handling |
| Heap ForceFlags | Layout varies | Layout varies | 0 or minimal | Heap validation forces set | Normalise through ScyllaHide-class handling |
| PEB.ProcessParameters and environment | Varies | Varies | Ordinary parent and command line | Debugger path, name or flags visible | Launch from a clean parent; rename laboratory tools where lawful |

Recognition cue: a read of GS:[0x60] or FS:[0x30] followed by a small-offset byte or
dword read, with no corresponding API import, is the signature of a manual PEB check.
Searching disassembly for those segment accesses finds most structure-based checks in one pass.

### Debugger detection: Linux and macOS
| Check | Mechanism | Clean value | Traced value | Counter |
|---|---|---|---|---|
| ptrace(PTRACE_TRACEME) | Linux permits one tracer per process (ptrace(2) man page); the call fails with EPERM when a tracer already exists | Call succeeds | Call fails with -1 and errno EPERM | Patch the call, or interpose ptrace with an LD_PRELOAD shim returning success for this request |
| /proc/self/status TracerPid | procfs reports the tracer PID | TracerPid: 0 | Non-zero PID | Interpose file reads for that path, or patch the parsing branch |
| /proc/self/stat state field | Reports tracing stop state while traced | Ordinary state | Tracing stop state | Same interposition family as TracerPid |
| Forked watchdog child | Child attaches to the parent with PTRACE_ATTACH or PTRACE_SEIZE; failure means an external tracer holds the slot | Child attaches | Child attach fails | Analyse the child, then neutralise the watchdog mechanism |
| Signal-based checks | Process raises SIGTRAP or another signal and observes whether a handler runs or the debugger consumes it | Own handler runs | Debugger intercepts first | Configure the debugger to pass the signal to the process |
| LD_PRELOAD and /proc/self/maps inspection | Sample looks for analyst shims and unexpected mapped libraries | No shim artefacts | Shim or framework artefacts present | Keep interposition minimal; prefer debugger-side counters where possible |
| macOS ptrace(PT_DENY_ATTACH) | BSD ptrace request that denies later attachment and is documented in Apple's ptrace manual; ATT&CK records real-world use | Not set | Attachment denied | Analyse statically, or counter inside an authorised laboratory build |
| macOS sysctl kinfo_proc check | Reading the process flags reveals the P_TRACED flag when traced | Flag clear | P_TRACED set | Hook or patch the flag test in the laboratory copy |

### Debugger detection: exception, breakpoint and integrity tricks
| Trick | Mechanism | Recognition | Counter |
|---|---|---|---|
| INT 3 (0xCC) scanning | Sample scans its own code for 0xCC bytes left by software breakpoints | Read loop over code pages comparing against 0xCC | Use hardware breakpoints (DR0-DR3) instead of software breakpoints |
| INT 2D | The kernel debug-service interrupt behaves differently with and without a debugger; a long-documented Windows trick | INT 2D instruction followed by exception-dependent control flow | Configure exception passing; ScyllaHide-class handling covers common forms |
| UD2 and deliberate invalid instructions | Execution relies on who handles the resulting exception | UD2 (0F 0B) or privileged instruction in user code | Pass the exception as the sample expects |
| Trap flag single-step check | Sample sets or tests the trap flag and counts resulting exceptions | Pushf or popf manipulation near exception handlers | Debugger settings for trap-flag visibility |
| Hardware register inspection | Thread context is read (GetThreadContext or the native equivalent) and DR0-DR3 and DR7 are tested | Context structure examined after a context query | Hook the context query and return cleared debug registers |
| Code checksum or CRC | Sample hashes its own code pages; breakpoints or patches change the hash | Hash loop over code followed by a comparison | Patch after the check, use hardware breakpoints, or correct the expected value where proven |
| Debugger window and process enumeration | FindWindow, EnumWindows, CreateToolhelp32Snapshot and process iteration search for debugger titles and names | String list of tool names near enumeration calls | Rename or hide laboratory tools; patch the comparison |
| Parent process check | Sample reads its parent PID (ProcessBasicInformation class 0 in NtQueryInformationProcess) and resolves the parent name | Parent name compared with explorer or shell names versus debugger names | Launch the sample from an ordinary shell |

### Early execution: TLS callbacks and constructors
| Mechanism | Detail | Analyst action |
|---|---|---|
| PE TLS callbacks | Listed in the TLS data directory, IMAGE_DIRECTORY_ENTRY_TLS, directory index 9; the Windows loader calls them on process start before the optional-header entry point, with DllMain-style reasons including DLL_PROCESS_ATTACH (1) | Inspect the TLS directory in static triage; configure the debugger to break on TLS callbacks, not only on the entry point |
| ELF constructors | Functions in .init_array run before main under the dynamic loader | Break at the loader or list constructors during triage |
| .NET module initializers and static constructors | Run before the touched type is used | Note them when a managed sample acts before its entry point |
| Driver and library entry routines | DllMain and equivalents run on load, before most breakpoints are set | Break on module load events when behaviour precedes analysis |

Missing a TLS callback is the most common reason a sample "already detected the debugger"
before the analyst believes execution started. The check ran first because it was placed first.

### VM and sandbox detection: processor checks
Processor behaviour is defined by the Intel and AMD manuals and the hypervisor CPUID interface.
| Check | Mechanism | Bare-metal result | Hypervisor result | Status and counter |
|---|---|---|---|---|
| CPUID leaf 1, ECX bit 31 | The hypervisor-present bit, reserved by Intel and AMD and set by conformant hypervisors | 0 | 1 | Proven in the wild; counter by hypervisor configuration that masks the bit where supported, accepting that masking may break guest features |
| CPUID leaf 0x40000000 | Hypervisor vendor signature in EBX, ECX, EDX; documented signatures include "VMwareVMware", "KVMKVMKVM", "Microsoft Hv" and "XenVMMXenVMM" | No valid signature | Vendor string | Proven in the wild; same masking family |
| CPUID timing (VM exit) | CPUID causes a VM exit under virtualization; bracketing it with RDTSC shows a much larger delta than on bare metal | Small delta, tens of cycles class | Large delta, hundreds to thousands of cycles class | Proven in the wild; no complete user-mode counter; reduce noise and accept residual risk |
| Red Pill: SIDT, SGDT, SLDT | Joanna Rutkowska's 2004 technique compared descriptor-table register values with expected bare-metal ranges | Era-specific values | Different values under era hypervisors | Historical and outdated: unreliable on multiprocessor systems and modern 64-bit platforms; do not treat as a live check |
| VMware backdoor I/O port | Communication through I/O port 0x5658 with magic value 0x564D5868 ("VMXh") in EAX, documented in VMware-era research | IN instruction faults or returns nothing | VMware responds | Historical in most contexts: requires privileges and faults on modern configurations; catalogued for old samples |
| Invalid opcode and hypervisor behaviour probes | Rely on undocumented differences in emulation | Native behaviour | Emulator behaviour | Mostly laboratory; corroborate per sample |

False-positive warning that resolves a common source contradiction:
older checklists state the hypervisor-present bit is always clear on bare metal.
On a modern Windows host with Hyper-V, Virtualization-Based Security or Hypervisor-Enforced
Code Integrity enabled, the operating system itself runs above a hypervisor, so the bit is set
on physical hardware. A sample keying only on this bit will refuse to run on such hosts.
Record the host configuration before calling this check a detection of the laboratory.

### VM and sandbox detection: artefacts
| Artefact class | Documented examples | Query mechanism | Laboratory counter |
|---|---|---|---|
| Registry keys and values | VMware Tools and VirtualBox Guest Additions keys under HKLM\SOFTWARE; service keys for guest drivers; BIOS strings containing VMware or VBOX values under HARDWARE\DESCRIPTION | RegOpenKeyEx and RegQueryValueEx family | Remove guest additions where possible; rename or omit artefacts in a hardened VM |
| Driver and tool files | vmmouse.sys, vmhgfs.sys, VBoxMouse.sys, VBoxGuest.sys and guest tool executables | File existence checks, CreateFile probes | Minimal guest tooling in the analysis VM |
| Device and service names | Guest services and devices enumerated through service and device APIs | Service enumeration, EnumSystemFirmwareTables and device queries | Hardened VM configuration; record what cannot be hidden |
| MAC address OUI prefixes | VMware 00:05:69, 00:0C:29, 00:1C:14, 00:50:56; VirtualBox 08:00:27; Hyper-V 00:15:5D; Parallels 00:1C:42; QEMU and KVM commonly 52:54:00 | GetAdaptersInfo, GetAdaptersAddresses, WMI network adapter queries | Assign a MAC outside known hypervisor OUI ranges |
| WMI and CIM properties | Win32_ComputerSystem Model and Manufacturer, Win32_BIOS serial and version strings containing virtual platform text | WMI queries from script or native code | Firmware and SMBIOS customisation where the hypervisor supports it |
| Firmware tables | ACPI and SMBIOS strings naming the hypervisor vendor | EnumSystemFirmwareTables, GetSystemFirmwareTable | Hypervisor-level customisation; often only partially possible |
| Hardware profile | Very low CPU count, tiny RAM, small disk, single low-resolution display | GlobalMemoryStatusEx, GetSystemInfo, disk size IOCTLs, display enumeration | Size the laboratory VM like a real workstation |
| Hostname and username lists | Known sandbox hostnames and generic analysis usernames in public catalogues | Environment and account queries | Use plausible, engagement-specific names |
| Installed software profile | No browser history, no recent documents, empty user folders | File and registry enumeration | Seed the VM with realistic user history |
| Analysis tool processes | Debuggers, monitors, sniffers and system utilities enumerated by name | Process enumeration | Keep tools on a separate host or rename where lawful |
| Sandbox product artefacts | Product-specific files, drivers, hooks and named objects documented per product | Mixed queries | Per-product hardening; verify with al-khaser-class testing |

### User-activity checks (T1497.002)
| Check | Mechanism | Sandbox tell | Counter |
|---|---|---|---|
| Mouse movement | GetCursorPos sampled twice with a delay; identical positions suggest no human | Cursor never moves | Scripted realistic cursor movement during detonation |
| Mouse clicks and keystrokes | Counters or hooks observe input volume | Zero input events | Simulated input with human-like timing |
| Recent files and applications | Recent documents folder, run history and prefetch-like artefacts | Empty history | Seeded user profile with plausible history |
| Uptime | GetTickCount or equivalent shows a freshly booted machine | Minutes of uptime | Let the VM age, or accept and record the limitation |
| Screen resolution and colour | Unusual small or single display | Default sandbox geometry | Workstation-like display configuration |
| Clipboard content | Clipboard is empty or never changes | Empty clipboard | Seed clipboard content in detonation scripts |
| Foreground window behaviour | No window changes or interaction | Static desktop | Drive a realistic session during analysis |

### Timing checks (T1497.003 and debugger timing)
| Clock or method | Mechanism | What betrays analysis | Counter |
|---|---|---|---|
| RDTSC pair | Two timestamp-counter reads bracket code; a large delta implies stepping or breakpoints | Single-stepping inflates the delta enormously | Run at full speed between breakpoints placed outside the timed region; correct the delta at a breakpoint after the second read where needed |
| RDTSC around CPUID | Combines the VM-exit cost with a timing read | Hypervisor exit overhead | No complete counter; see processor checks |
| GetTickCount and GetTickCount64 | Millisecond wall-clock deltas around work or sleeps | Debugger pauses; sandbox sleep skipping | Keep clock answers consistent; do not skip sleeps in detonation tooling |
| QueryPerformanceCounter | High-resolution counter deltas | Same family as GetTickCount with finer grain | Same consistency discipline |
| NtQuerySystemTime and time APIs | Native time queries under the Win32 clocks | Hooking one clock but not others creates contradictions | Counter all clocks the sample reads, consistently, or none |
| Sleep verification | Sample sleeps, then verifies that at least most of the requested time elapsed; documented samples compare elapsed time against a threshold below the requested sleep | Sandboxes that fast-forward or skip sleeps fail the comparison | Let real time pass; design detonation windows around real sleeps |
| Long sleeps and stalling loops | Delays exceed sandbox time budgets | Analysis window ends before payload runs | Extended detonation, or patch the delay in the laboratory copy with the patch recorded |
| ICMP or network time checks | External time source compared with local clock | Laboratory clock manipulation | Keep laboratory clocks honest; use simulated services consistently |

Consistency rule: timing counters fail when they are half-applied.
A sample reading two clocks needs both to agree. Correcting GetTickCount while
QueryPerformanceCounter still shows debugger pauses produces a contradiction
that is itself detectable.

### Anti-instrumentation and anti-hook checks
| Check | Mechanism | Recognition | Counter |
|---|---|---|---|
| Frida artefact scan | Searches for frida-server ports (default TCP 27042), process names, mapped module names and known agent strings | Port, name and memory scans early in execution | Customised agent deployment inside the laboratory; rename artefacts where the tooling allows |
| Hook byte inspection | Reads the first bytes of API functions expecting original instructions; trampolines and jumps indicate hooks | Function prologues read and compared | Prefer debugger-side or kernel-level counters over inline hooks for such samples |
| Module enumeration | Lists loaded modules looking for analysis DLLs | Module list compared against a name list | Minimal injection; use native debugger facilities |
| Thread enumeration | Looks for threads created by instrumentation frameworks | Unexpected thread start addresses | Spawn-mode instrumentation before sample threads start |
| Named pipe and device scan | Frameworks leave named objects | Object directory enumeration | Laboratory-specific framework configuration |
| Self-instrumentation race | Sample instruments or debugs itself first (see self-debugging) | Attach fails from the start | Neutralise the self-attach mechanism first |

### Packing and crypters (T1027.002)
A packer compresses or encrypts the original program and ships a stub that rebuilds
it in memory, rebuilds its imports, and jumps to the original entry point (OEP).
A protector adds anti-debugging, anti-VM and virtualization on top of packing.
A crypter emphasises encryption and detection evasion for a payload.
The categories overlap in real samples; classify by evidence, not by label.
| Indicator | Packed sign | Ordinary sign |
|---|---|---|
| Section entropy | Commonly above 7.0 bits per byte in packed sections; encrypted or compressed data approaches 8.0 | Compiled code sections commonly sit around 5.5 to 6.5 |
| Section names | UPX0 and UPX1 for UPX; MPRESS1 and MPRESS2 for MPRESS; protector-specific or randomised names otherwise | Standard names such as .text, .rdata, .data |
| Virtual versus raw size | VirtualSize much larger than SizeOfRawData in a key section | Sizes broadly aligned |
| Imports | Very few, typically LoadLibrary, GetProcAddress, VirtualAlloc and VirtualProtect class APIs | Full API surface for the program's function |
| Entry point | Entry point in the last or in a writable-executable section, inside stub code | Entry point in ordinary code section |
| Strings | Almost none readable on disk | Normal string population |
| Resources and icons | Sometimes stripped or anomalous | Ordinary |

Entropy thresholds are ranges, not laws: sources vary between flagging above 7.0
and treating 7.5 to 8.0 as near-certain compression or encryption.
Resolve this by combining entropy with section, import and entry-point evidence.
Entropy alone never proves packing; installers and media-heavy binaries also score high.

Known packer and protector handling:
| Tool | Class | Documented handling |
|---|---|---|
| UPX | Open-source compressor | The project's own unpacking option restores stock UPX output; modified UPX variants defeat it deliberately |
| ASPack, MPRESS, FSG, MEW, Petite | Legacy to mid-tier compressors and packers | Community unpackers exist for some versions; manual OEP dumping is the general route |
| Themida and WinLicense (Oreans) | Commercial protector | Packing plus anti-debugging, anti-VM and code virtualization; no general public unpacker |
| VMProtect | Commercial protector | Packing plus virtualization of selected functions; unpacking does not devirtualize them |
| Enigma Protector, Obsidium | Commercial protectors | Anti-debug and anti-tamper layers over packed code |
| Custom crypters | Bespoke | Stub analysis and memory dumping at the point the payload is fully rebuilt |

Manual unpacking sequence:
| Step | Action |
|---|---|
| 1 | Break on memory-allocation and protection APIs the stub uses, to follow where rebuilt code lands |
| 2 | Watch for the stub's final jump to code in a different region: the tail jump to the OEP |
| 3 | Use a hardware breakpoint on execution at the suspected OEP region where breakpoint scanning is suspected |
| 4 | At the OEP, dump the process image with a dumping tool (Scylla-class) |
| 5 | Rebuild the import address table in the dump and fix the entry point |
| 6 | Validate the dump standalone before analysing it |
| 7 | Record stub behaviour as a finding: allocation pattern, decryption, import rebuilding |

### Code obfuscation (T1027)
#### Control-flow flattening
| Aspect | Detail |
|---|---|
| Shape | Basic blocks become cases of one switch inside a loop, driven by a state variable; the graph looks like a spider or hub |
| Origin | Documented in Obfuscator-LLVM (OLLVM) as the fla pass and in Tigress as the Flatten transform with selectable dispatch |
| Recognition | One dispatcher block, state-variable comparisons against many constants, every case ending by assigning the next state |
| Counter | Recover state transitions per case, then rewire cases in execution order; D-810 and d810-ng automate this for known families; symbolic execution resolves transitions generically |
| Limit | Nested or multi-dispatcher flattening and Tigress indirect dispatch variants need per-function work |

#### Bogus control flow and opaque predicates
| Aspect | Detail |
|---|---|
| Shape | Branches guarded by predicates whose outcome the obfuscator knows but the analyst cannot see statically; dead branches carry junk or clones of real code |
| Documented forms | Algebraic identities such as x times (x minus 1) being always even; structured opaque constructs in Tigress built from lists, arrays and environment data |
| Recognition | Condition depends on values that cannot vary as the expression implies; one branch is never taken across many runs |
| Counter | Prove constancy with an SMT solver (Z3) or symbolic execution, then prune only the proven-dead branch |
| Limit | Environment-dependent predicates are not constant; proving requires the environment values, which links this family to environment keying |

#### Mixed boolean-arithmetic (MBA)
| Aspect | Detail |
|---|---|
| Shape | A simple operation such as addition is rewritten with equivalent combinations of arithmetic and bitwise operators; Tigress documents identities such as x plus y equals (x xor y) plus 2 times (x and y) under EncodeArithmetic |
| Recognition | Dense clusters of xor, and, or, shifts and adds where one simple operation is expected |
| Counter | Expression simplification with dedicated MBA rules (D-810 family), symbolic execution plus solver, or program synthesis for stubborn handlers |
| Limit | Nested MBA over wide values can defeat generic simplifiers; verify simplified forms on sampled inputs |

#### String and constant encryption
| Aspect | Detail |
|---|---|
| Shape | Strings absent from the binary; byte arrays decoded by a small routine just before use; stack strings built byte by byte; constants similarly encoded, as in Hikari-family constant encryption |
| Recognition | A small frequently called decoder; high-entropy byte arrays; strings appearing in memory but not on disk |
| Counter | Identify the decoder and emulate or execute it for every call site; or break after decoding at runtime and harvest clear strings, FLOSS-style |
| Limit | Per-call keys and environment-derived keys defeat bulk static decoding |

#### Instruction substitution and anti-disassembly
| Trick | Detail | Counter |
|---|---|---|
| Instruction substitution (OLLVM sub pass) | Simple operations replaced by longer equivalent sequences | Decompiler plus simplification; recognise the equivalence patterns |
| Overlapping instructions | A jump lands inside another instruction so linear sweep and recursive descent disagree | Trust control flow and runtime traces over linear sweep |
| Misaligned and junk bytes | Bytes inserted after unconditional transfers to desynchronise decoders | Reanalyse from proven entry points |
| Call and return abuse | Call used as a push, return addresses manipulated, stack deliberately unbalanced | Follow execution; annotate manually proven targets |
| Self-modifying code | Code decrypts or rewrites itself at runtime; Tigress documents SelfModify and JitDynamic transforms | Break after modification, dump the modified region, analyse the dumped form |

### Environment keying (T1480.001)
ATT&CK defines environmental keying as deriving encryption or decryption keys from
values in a specific target environment, so the payload cannot run or cannot be
recovered elsewhere. Documented historical examples in ATT&CK citations include
the Gauss malware's keyed payload (Kaspersky research) and the Ebowla framework.
| Form | Mechanism | Analyst consequence |
|---|---|---|
| Weak form: keyed decision | Payload is present in runnable form; an environment value is hashed or compared and execution branches on the result | Patchable or satisfiable inside the laboratory once the compared value is known |
| Strong form: keyed decryption | Payload ships encrypted and the key is never stored; it is derived at runtime from environment values | Without the exact target values there is no correct key and the payload cannot be statically recovered |
| Values used, per ATT&CK | Specific files, network shares, physical devices, software versions, joined Active Directory domains, system time, local and external IP addresses, hostnames, usernames, volume and device identifiers | Inventory every environment read that precedes the payload stage |
| Combined with guardrails | Mutex and instance checks (T1480.002 Mutual Exclusion) often accompany keying | Record guardrails separately from keying; they need different counters |

Investigation method:
1. Log every environment query before the payload stage: files, registry, domain, identity, network and time.
2. Follow which query results feed a hash or key-derivation function.
3. Distinguish a comparison (weak form) from key derivation (strong form) by whether
   a decryption fails or merely a branch is taken when values are wrong.
4. Source target values only from engagement evidence: victim images, directory data
   or owner-provided configuration, inside scope.
5. If values cannot be sourced, report the payload as bounded by keying.
   That is a finding, not an analysis failure to hide.

### Defence-in-depth layering in real samples
Real samples stack families in a deliberate order.
| Layer order | Typical content | Why the order matters to the analyst |
|---|---|---|
| 1 | TLS callback or constructor checks | Runs before ordinary breakpoints; must be countered first |
| 2 | Packer stub with anti-debugging | Unpacking under an unhidden debugger fails silently |
| 3 | VM, sandbox and timing checks | Gate the unpacked payload on the environment |
| 4 | Environment keying | Withholds the payload even from a perfect laboratory |
| 5 | Obfuscated payload logic | Slows the final behaviour analysis |
Counter in layer order. Defeating layer 4 tooling while layer 1 still fires wastes the session.

### Anti-dumping techniques
| Technique | Mechanism | Recognition | Counter |
|---|---|---|---|
| Header erasure or corruption in memory | Running image's PE header is zeroed or altered after load so dumps lack valid headers | In-memory header differs from the on-disk header | Rebuild headers during dumping; Scylla-class tools handle common forms |
| SizeOfImage manipulation | Optional header image size is altered to truncate naive dumps | Dump ends early or tools report a tiny image | Dump by memory regions rather than trusting the header size |
| Section permission and layout tricks | Sections are merged, renamed or given misleading characteristics at runtime | Dumped sections do not match runtime memory | Compare runtime memory map with the dump before analysing |
| Guard pages and anti-read regions | Payload pages are protected so bulk reads fault | Dump has holes exactly over interesting regions | Dump page by page, handling faults, inside the laboratory |
| Stolen or redirected entry | Entry point code is moved or the OEP is obscured by jumps through rebuilt code | Static entry analysis does not reach real logic | Trace the stub to the true OEP dynamically |

### Managed-code anti-analysis (.NET and Java ecosystems)
| Check | Mechanism | Recognition | Counter |
|---|---|---|---|
| Debugger.IsAttached (.NET) | System.Diagnostics.Debugger property reflects the CLR debugger state | Property read early in execution | Managed debugger configuration or patch the test in the laboratory copy |
| Debugger.IsLogging and launch probes | Related Debugger class members reveal an attached managed debugger | Cluster of Debugger class calls | Same family as IsAttached |
| Native PEB checks from managed code | P/Invoke to IsDebuggerPresent or direct structure reads bypass the managed flag | Unmanaged imports inside a managed assembly | Apply the native counters; the managed flag is only half the surface |
| Anti-tamper in obfuscators | Commercial .NET obfuscators (ConfuserEx lineage is the public example) add debugger, dumping and integrity checks | Runtime exceptions naming protection, sudden exits under a debugger | Analyse with a managed decompiler and debugger configured for the protector |
| JDWP and agent detection (Java) | Sample inspects loaded agents, JVM arguments and debugger interfaces | JVM input arguments and agent lists examined | Laboratory JVM launched without visible agents |
| .NET string and constant decryption | Obfuscators decrypt strings and constants through a runtime helper, as public deobfuscation research documents for ConfuserEx-family protectors | Helper called before nearly every string use | Emulate the helper per call site, as documented deobfuscators do |

### Mobile anti-analysis (Android and iOS)
| Check | Mechanism | Recognition | Counter |
|---|---|---|---|
| Root and jailbreak detection | Checks for su binaries, package managers, writable system paths and known jailbreak files | File and package probes at startup | Laboratory device profile matched to the engagement |
| Frida detection on mobile | Port, process, memory and thread artefacts of the Frida agent, as in the native family | Same artefact classes as desktop anti-instrumentation | Laboratory agent customisation; spawn mode |
| Emulator detection (Android) | Build properties, telephony artefacts, sensor absence and QEMU files naming the emulator | Build.FINGERPRINT and related property reads | Physical laboratory device where properties cannot be made convincing |
| Debugger detection (Android) | android.os.Debug.isDebuggerConnected and waiting-for-debugger state, plus native ptrace checks | Managed call plus native checks together | Counters at both layers; one layer alone is insufficient |
| Signature and integrity verification | App verifies its own signing certificate or file hashes | Certificate or hash comparison before sensitive logic | Analyse the comparison; do not redistribute modified builds outside scope |
| SafetyNet and Play Integrity attestation | Server-verifiable device attestation, documented by Google | Attestation request in network traffic | Client analysis can describe it; verdicts are server-side by design |

### Per-hypervisor artefact notes
| Platform | Documented artefact examples | Notes |
|---|---|---|
| VMware | Vendor CPUID signature, Tools registry key and services, vmmouse and vmhgfs drivers, MAC OUI set in the artefact table | The most catalogued platform in public checklists |
| VirtualBox | Vendor and BIOS strings containing VBOX, Guest Additions keys, VBoxGuest and VBoxMouse drivers, MAC OUI 08:00:27, PCI vendor 0x80EE in device enumeration | Guest Additions removal changes the artefact set materially |
| Hyper-V | Vendor signature "Microsoft Hv", MAC OUI 00:15:5D, virtual device and service names | Also the host hypervisor on many physical Windows machines; see the false-positive warning |
| KVM and QEMU | Vendor signature "KVMKVMKVM", MAC OUI 52:54:00, QEMU device and firmware strings | CPUID leaves can be masked by configuration in documented setups |
| Xen | Vendor signature "XenVMMXenVMM", xen service and device artefacts | Less common in desktop laboratories |
| Parallels | MAC OUI 00:1C:42, guest tool artefacts | Documented in public catalogues |
| Wine | Wine-specific registry keys, DLL exports and version strings documented in public catalogues | Compatibility layer, not a hypervisor; samples check it separately |

### Sandbox-specific evasion beyond VM checks
| Technique | Mechanism | Counter |
|---|---|---|
| Filename and path checks | Sample refuses names or paths typical of submissions, such as sample-like filenames documented in public catalogues | Rename laboratory copies plausibly |
| Execution parent and lineage checks | Sample expects an ordinary document or browser lineage | Detonate through a realistic lineage in the laboratory |
| Network service expectations | Sample requires reachable mail, web or DNS behaviour and goes inert offline | Simulated services with realistic responses |
| Interaction-gated payloads | Payload waits for a click, scroll, document interaction or similar event (T1497.002 family) | Drive the expected interaction during detonation |
| Date and time gates | Payload activates only in a window, or after a date | Record the gate; adjust laboratory time only with the change logged |
| Command-and-control reachability gates | First-stage logic requires a live response before unpacking the next stage | Simulated services; declare the bound when the real service is required and out of scope |
| Multi-stage download keying | Next stage is fetched with a value derived from the environment | Combines keying with staging; analyse both layers separately |

### Delay and stalling tactics catalogue
| Tactic | Mechanism | Analyst handling |
|---|---|---|
| Single long sleep | One Sleep or NtDelayExecution call beyond the sandbox window | Wait it out in extended detonation or patch with logging |
| Many short sleeps | Accumulated delay across loops | Aggregate delay measurement during triage |
| Busy-work loops | Arithmetic or memory loops calibrated to consume minutes | Identify by profiling; skip in emulation where lawful |
| API hammering | Repeated harmless API calls consume analysis time and flood logs | Filter observation to state-changing calls |
| Sleep with verification | Sleep followed by an elapsed-time comparison (see timing table) | Never fast-forward; keep clocks consistent |
| Delayed execution via timers | Timer queues and callbacks defer payload logic | Break on timer creation during dynamic analysis |
| User-mode wait chains | Waits on events or objects that only real usage signals | Signal the expected events in a driven session |

### Anti-disassembly catalogue
| Trick | Effect on tooling | Counter |
|---|---|---|
| Jump into the middle of an instruction | Linear-sweep disassembly desynchronises | Recursive-descent analysis from proven entries plus trace validation |
| Opaque predicate guarding junk | Decoder follows a never-taken path into garbage | Prove the predicate, then mark the dead region |
| Return-address manipulation | Call and return semantics are abused so stack-based analysis misleads | Follow execution traces; annotate manually |
| Exception-driven control flow | Real flow passes through handlers, invisible in the normal graph | Map structured exception handlers as graph nodes |
| Function chunk scattering | One logical function is split across distant regions | Reassemble from call and jump evidence, not from address order |
| Import hashing | APIs are resolved by hash at runtime so the import table hides intent; documented widely in malware tradecraft | Recover the hash algorithm, build the API dictionary, annotate resolutions |

### Check register: worked format
Maintain the register in exactly this shape during an engagement.
| ID | Family | ATT&CK | Location | Artefact read | Action on detection | Counter applied | Status |
|---|---|---|---|---|---|---|---|
| C-01 | (family) | (ID) | (offset or function) | (value or artefact) | (exit, decoy, delay, withhold) | (tool or patch) | (proven, suspected, disproven) |

Register rules:
- One row per check, even when one counter defeats many rows.
- Status changes only on new evidence, with the run identifier recorded.
- Suspected rows are reported as suspected, never silently dropped.
- The register is the backbone of the final report's check table.

### Detection-engineering crosswalk
| Analyst finding | Detection opportunity |
|---|---|
| ProcessDebugPort query from an unsigned process | Endpoint telemetry rule on the query source and lineage |
| Direct GS:[0x60] PEB reads in a decompiler view | Static YARA-style rule over the byte pattern in triage tooling |
| Hypervisor artefact enumeration | Behavioural analytic correlating artefact queries in a short window |
| Sleep-then-verify timing pattern | Sandbox scoring feature, not a standalone verdict |
| Environment reads feeding key derivation | High-fidelity alert when followed by payload decryption |
| TLS callback performing environment checks | Static detection feature in file scanning |

### Counter selection ladder
Apply counters from the top of this ladder downward; stop at the first rung that works.
| Rung | Counter layer | Covers | Cost and risk |
|---|---|---|---|
| 1 | Environment fix | VM artefacts, hardware profile, user activity, naming | No sample modification; may take longest to prepare |
| 2 | User-mode hiding (ScyllaHide class) | API checks, PEB and heap fields, ThreadHideFromDebugger, common timing hooks | Low risk; user-mode hooks are themselves detectable |
| 3 | Debugger configuration | TLS breaks, exception passing, signal passing, hardware breakpoints | No tooling risk; per-check manual effort |
| 4 | Hook the specific query | One stubborn API or native call | Narrow and provable; hook artefacts possible |
| 5 | Kernel-mode hiding (TitanHide class) | Checks that bypass user-mode hooks | Driver risk; disposable VM only |
| 6 | Hypervisor-level hiding | Checks that detect drivers | Highest setup cost; laboratory only |
| 7 | Static patch of the check | Any single check, permanently, in the laboratory copy | Changes the sample; every patch must be registered and retested |
| 8 | Emulation of the checked region | Decoder stubs and small gated functions | Environment modelling effort; results scoped to the model |

### Laboratory hardening playbook
| Area | Hardening action | Verified by |
|---|---|---|
| Guest tooling | Install the minimum guest additions the workflow needs | Artefact scan of files, drivers and services |
| Identity | Plausible hostname, username and domain or workgroup profile | Environment self-test output |
| Hardware profile | Workstation-like CPU count, memory, disk and display | Self-test hardware rows |
| Network identity | MAC outside known hypervisor OUI ranges; plausible adapter name | Adapter enumeration review |
| Firmware strings | Customise SMBIOS and BIOS strings where the hypervisor supports it | WMI and firmware table review |
| User history | Documents, browser profile, recent files and run history seeded | Activity-check rows in self-test |
| Input realism | Scripted mouse and keyboard activity during detonation | Activity checks pass in self-test |
| Time realism | VM aged before detonation; clocks left honest | Uptime and sleep-verification rows |
| Tool placement | Debuggers and monitors run from a host or renamed laboratory paths | Process and window enumeration review |
| Self-testing | al-khaser-class suite run and results recorded before sample work | Dated self-test report in the case file |

Hardening honesty rule: a laboratory that cannot pass a given check is a known
limitation, recorded once and cited in every affected report, not rediscovered per sample.

### False-positive and misdiagnosis catalogue
| Observation | Anti-analysis explanation | Innocent explanation | Discriminator |
|---|---|---|---|
| Process exits under a debugger | Debugger check fired | Genuine bug on the debugged path, missing symbol or dependency | Baseline comparison plus check code at the exit path |
| No network activity in the sandbox | C2 reachability gate or keying | Sample is a dropper for a different stage, or simply quiet | Static evidence of the gated stage |
| Long initial delay | Stalling tactic | Slow legitimate initialisation, large decompression | Profiling shows deliberate delay loops or sleep calls |
| High section entropy | Packing | Installer compression, embedded media, signed overlay data | Combined indicators, not entropy alone |
| Hypervisor bit set | VM detection possible | Host runs Hyper-V or VBS on physical hardware | Host configuration record |
| Strings absent | String encryption | Program genuinely has few strings; data is in resources | Decoder routine and runtime string appearance |
| Flattened-looking graph | Deliberate flattening | Compiler-generated switch over an enum or protocol state | State-variable pattern plus obfuscator artefacts |
| Environment reads at startup | Keying preparation | Ordinary locale, timezone and configuration handling | Reads feeding a hash or key derivation before a payload stage |

### Historical development of the families
| Era | Development | Present-day relevance |
|---|---|---|
| 2004 | Red Pill descriptor-table technique published | Historical; neutralised by modern platforms, still copied into checklists |
| Late 2000s | PEB and API checks standardised in public anti-debugging literature | Fully current; the core Windows family |
| Early 2010s | Pafish systematised sandbox and VM checks for defenders | Superseded by al-khaser-class catalogues; method still current |
| 2012 | Gauss documented with an environmentally keyed payload (Kaspersky) | Strong-form keying remains the hardest family to counter |
| Mid 2010s | ScyllaHide and TitanHide matured user-mode and kernel-mode hiding | Current standard counters |
| Late 2010s | ATT&CK codified T1497, T1622, T1027.002 and T1480.001 | Current shared taxonomy for reporting and detection |
| 2020s | Hyper-V and VBS on ordinary desktops changed hypervisor-bit semantics | Older checklists now produce false positives; this skill flags them |

### ELF and Linux-specific additions
| Check | Mechanism | Counter |
|---|---|---|
| Environment variable inspection | Sample reads LD_PRELOAD, LD_LIBRARY_PATH and debugger-related variables | Clean detonation environment; interposition leaves its own traces |
| /proc/self/maps inspection | Sample lists its own mappings looking for injected libraries and agent code | Minimal injection; debugger-side counters preferred |
| /proc/self/wchan and status fields | Kernel wait channel and status reveal tracing state | Same procfs interposition family as TracerPid |
| Breakpoint byte scan in ELF text | Same 0xCC principle as on Windows, applied to the ELF text segment | Hardware breakpoints via ptrace debug registers |
| Timing via clock_gettime | CLOCK_MONOTONIC deltas around work, the Linux analogue of the Windows clock family | Consistency across clocks; run at full speed |
| prctl-based naming and dumpable tricks | Process name and dumpable flag manipulation complicates attachment and core analysis | Attach early; record the manipulation as a finding |
| Seccomp and personality tricks | Filters and personality flags change the analysis environment's behaviour | Note them in triage; analyse their filters as code |

### Additional documented Windows checks
| Check | Mechanism | Recognition | Counter |
|---|---|---|---|
| AeDebug and postmortem debugger registration | Sample reads the AeDebug registry configuration looking for analysis setups | Registry read of the AeDebug key early in execution | Ordinary laboratory registry profile |
| Image File Execution Options | Debugger entries under IFEO for the sample's own name reveal preconfigured debugging | IFEO key query for the process image name | Clean IFEO state in the laboratory |
| Heap tail and free checks | Beyond NtGlobalFlag, heap block tail and free patterns differ under the debug heap settings the 0x70 flags enable | Heap block inspection after allocation | ScyllaHide-class heap normalisation |
| Process heap flag via PEB | The ProcessHeap pointer in the PEB leads to the same heap Flags and ForceFlags fields catalogued earlier | PEB read followed by a second-level dereference | Same normalisation family |
| Debug register check via exception | Sample deliberately faults and inspects the context the exception presents | Exception handler reading DR fields from the context record | Debugger exception configuration; cleared debug registers |
| Kernel debugger queries | NtQuerySystemInformation classes can report kernel debugger presence and enablement; documented in the native API literature | System information query with a debugger-related class | Kernel-level hiding in the laboratory where required |
| Shared memory and section objects | Some protectors check for known debugger-created shared sections | Section object enumeration | Laboratory tool selection and naming |
| Window class and title scans | Debugger windows are found by class as well as by title | FindWindow calls with debugger class strings | Hide or rename laboratory tool windows |

### ATT&CK mapping examples for reports
| Finding in a sample | Primary mapping | Supporting mapping |
|---|---|---|
| IsDebuggerPresent plus PEB read plus RDTSC pair | T1622 Debugger Evasion | T1497.003 for the timing element |
| CPUID vendor check plus MAC OUI check plus guest driver scan | T1497.001 System Checks | None needed |
| Mouse, uptime and recent-file gates before the payload | T1497.002 User Activity Based Checks | T1480 Execution Guardrails where the gate is absolute |
| UPX-packed payload with a modified stub | T1027.002 Software Packing | T1027 parent technique |
| Flattened, MBA-heavy payload with encrypted strings | T1027 Obfuscated Files or Information | T1140 Deobfuscate/Decode Files or Information describes the analyst-side recovery, not the sample |
| Payload key derived from the Active Directory domain name | T1480.001 Environmental Keying | T1497 where sandbox checks also appear |
| Mutex preventing a second instance | T1480.002 Mutual Exclusion | None needed |
| TLS callback running the first environment check | Map the check itself; the callback is the delivery position, recorded in the Path | Per the check's family |

Mapping discipline:
- Map the behaviour, not the tool the sample resembles.
- One check can carry one primary mapping; supporting mappings must add information.
- Record the ATT&CK version used in the report header when mappings matter to the reader.

### Reading one check end to end: worked sequence
| Step | Action | Evidence produced |
|---|---|---|
| 1 | Spot the divergent exit: debugged run ends where the baseline run continues | Two run logs with the divergence point |
| 2 | Break before the exit path and walk back to the deciding comparison | Comparison location and the compared values |
| 3 | Identify the artefact read that feeds the comparison | Named artefact: flag, port, clock, string or structure field |
| 4 | Classify the check and assign its ATT&CK mapping | Register row in draft |
| 5 | Choose the cheapest counter rung for that artefact | Counter decision with reasoning |
| 6 | Apply only that counter and rerun both baselines | Behaviour change scoped to the counter |
| 7 | Confirm the gated behaviour now executes | Payload or logic evidence past the gate |
| 8 | Close the register row with status proven and the counter recorded | Completed register row |

This sequence is the unit of work for the whole skill.
Repeat it per check, in layer order, and the sample's defence stack becomes a list
of solved rows instead of a single mysterious refusal.

## Tooling
| Task | Tool class | Notes |
|---|---|---|
| Static triage | PE and ELF viewers (PE-bear, CFF Explorer class), Detect It Easy for packer and entropy signatures | Signatures suggest; combined indicators decide |
| String recovery | strings plus FLOSS-class encoded-string extraction | FLOSS recovers stack and encoded strings statically where its models fit |
| Disassembly and decompilation | REA for structured binary work; decompiler of choice | Annotate every check in the binary view as it is proven |
| Debugging | x64dbg on Windows, GDB on Linux | Configure TLS-callback and entry breaks before first run |
| User-mode anti-anti-debug | ScyllaHide, with plugins for x64dbg, IDA and OllyDbg and a standalone injector | Hooks the documented API family, normalises PEB and heap fields, and neutralises ThreadHideFromDebugger; first counter to try |
| Kernel-mode anti-anti-debug | TitanHide, a kernel driver with an x64dbg plugin | Intercepts at kernel level where user-mode hooks cannot reach; needs test-signing and a disposable VM |
| Hypervisor-level hiding | HyperHide-class tooling | For protectors that detect drivers; laboratory only |
| Dumping and import rebuilding | Scylla (plugin and standalone) | Standard OEP dump and IAT rebuild route |
| Dynamic instrumentation | Frida, Interceptor and Stalker; Frida spawn mode for early code | Expect anti-instrumentation checks against Frida itself |
| Emulation | Unicorn, Qiling, QEMU user mode | Useful for decoder stubs and for samples that refuse the laboratory VM |
| Symbolic execution and solving | Triton, angr, Miasm, Z3 | Prove opaque predicates, simplify MBA, resolve flattened dispatchers |
| Deobfuscation plugins | D-810 and d810-ng for IDA Hex-Rays microcode | Cover OLLVM, Tigress and related flattening and MBA families |
| Environment self-testing | al-khaser (GPL-2.0) and Pafish (older, now unmaintained) | Run against your own VM to measure what it leaks before blaming a sample |
| Behaviour observation | Process and API monitors, simulated network services | Baseline runs without a debugger reveal guardrail behaviour |

Tooling rules:
- Enable anti-anti-debug protection before the first debugged run, not after a detection.
- Record tool and plugin versions and the profile used; results depend on both.
- Kernel and hypervisor tools belong only in the disposable laboratory VM.
- A check countered by a hook is countered for that run; say so, rather than claiming the sample is clean.
- Keep patch lists as data: offset, original bytes, new bytes, reason, retest result.

REA usage in this skill:
- Use REA to inventory imports, strings, sections, TLS callbacks and entropy in one view.
- Use REA annotations as the check register: family, ATT&CK ID, counter and status per check.
- Use REA scripting to search for PEB access patterns (FS:[0x30], GS:[0x60]) and for
  opcode artefacts such as RDTSC and CPUID across the binary.

## Evidence & reporting
Every claim follows the same three-part structure.
Evidence: the concrete artefact observed.
- Import, string, instruction pattern or structure offset that implements the check.
- Baseline versus debugged run logs showing divergent behaviour.
- Entropy, section and import data supporting a packing claim.
Finding: what the evidence establishes, in plain language.
- Which family the check belongs to and which artefact it reads.
- What the sample does when the check fires: exit, decoy, delay or withheld payload.
- Which counter defeated it, at which layer.
Path: how the check is reached.
- Execution order from entry or TLS callback through the check to the gated behaviour.
- Layer position in the sample's defence stack.
- ATT&CK mapping for the check.

Reporting checklist:
| Item | Required content |
|---|---|
| Target identity | Sample hashes, source, protector or packer if identified |
| Check register | Every check: family, ATT&CK ID, location, artefact read, action on detection, status |
| Counter register | Every counter applied: tool or patch, layer, run it applies to |
| Laboratory description | VM configuration, hardening applied, self-test results |
| Packing result | Indicators, unpacking method, dump hash and validation |
| Deobfuscation result | Transforms applied and the runtime evidence verifying them |
| Keying assessment | Weak or strong form, values required, values sourced or missing |
| Limitations | Checks suspected but unproven, environment values unavailable |
| Reproduction | Steps another analyst can follow from the pristine sample |

Reporting rules:
- Never report a sample as benign from a run its checks may have suppressed.
- Never report packing from entropy alone.
- Distinguish a check that was observed firing from a check whose code merely exists.
- A patched run proves behaviour under that patch; label it accordingly.

## Defence notes
For defenders and detection engineers, every check in this skill is also a signal.
| Observation | Defensive use |
|---|---|
| A process queries ProcessDebugPort or reads PEB.BeingDebugged directly | Legitimate software rarely needs this; log and alert in detection rules |
| CPUID timing loops and repeated RDTSC pairs | Behavioural signal for sandbox evasion attempts |
| Enumeration of hypervisor artefacts by an unsigned process | Correlate with process lineage and unsigned status |
| High-entropy payload sections with minimal imports | Packing detection at the endpoint and in mail and web gateways |
| Environment reads feeding a key derivation before any payload activity | Keying is itself a high-fidelity malicious signal |
| TLS callbacks performing checks or decryption | Include TLS callback inspection in static detection |

For software owners using protectors legitimately:
- Expect every user-mode check to be countered by ScyllaHide-class tooling within minutes.
- Layer checks, but budget for the performance and false-positive cost of each.
- The hypervisor-present bit false-fires on Hyper-V and VBS hosts; do not gate paying users on it alone.
- Keep licensing and entitlement decisions server-verifiable; client checks are delays, not walls.
- Test protected builds on hardened analyst VMs and on ordinary customer machines before release.

## Common mistakes
| Mistake | Why it fails | Correction |
|---|---|---|
| Debugging first without anti-anti-debug protection | The earliest check fires and the sample goes inert | Enable hiding before the first debugged run |
| Breaking only at the entry point | TLS callbacks and constructors already ran | Break on TLS callbacks and module load |
| Treating the hypervisor bit as conclusive | Hyper-V and VBS set it on bare metal | Check host configuration before concluding |
| Hooking one clock only | Other clocks contradict the hooked one | Counter all clocks consistently, or none |
| Using software breakpoints against a scanning sample | 0xCC bytes are found and the check fires | Use hardware breakpoints |
| Clearing ProcessDebugFlags to zero | Its clean value is non-zero; zero announces a debugger | Follow the inverted row of the table |
| Concluding benign from a sandbox run | Guardrails and keying suppress behaviour by design | Report suppression risk explicitly |
| Reporting packing from entropy alone | Installers and media also score high | Combine entropy, sections, imports and entry point |
| Pruning branches without proving the predicate | Environment-dependent predicates are not constant | Prove with a solver under stated assumptions |
| Trusting deobfuscated output without tests | A wrong transform silently changes semantics | Verify against runtime samples |
| Patching many checks at once | The effective patch and the breaking patch are indistinguishable | One patch, one retest |
| Running kernel hiding tools on a real workstation | Test-signing and driver risk on a machine that matters | Disposable laboratory VM only |
| Ignoring self-debugging watchdogs | The attach slot is occupied before analysis starts | Neutralise the watchdog mechanism first |
| Guessing environment key values | Strong-form keying cannot be brute-forced by guessing | Source values from evidence or declare the bound |

## Worked walkthrough

A complete analyst loop on a sample the analyst wrote themselves, so
every check is known and the counter can be proven rather than
guessed. The lab sample is a small Linux program with two checks from
the catalogue: a `TracerPid` read from `/proc/self/status` (T1622)
and a timing check bracketing a short computation (T1497.003). It
prints a benign marker only when both checks pass. Nothing here
touches a third-party binary.

```c
/* lab_sample.c - analyst-owned anti-analysis training sample */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int tracer_present(void) {
    FILE *f = fopen("/proc/self/status", "r");
    if (!f) return 0;
    char line[256];
    int traced = 0;
    while (fgets(line, sizeof line, f)) {
        if (strncmp(line, "TracerPid:", 10) == 0) {
            traced = atoi(line + 10) != 0;
            break;
        }
    }
    fclose(f);
    return traced;
}

static long elapsed_ns(struct timespec a, struct timespec b) {
    return (b.tv_sec - a.tv_sec) * 1000000000L + (b.tv_nsec - a.tv_nsec);
}

int main(void) {
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    volatile long acc = 0;
    for (long i = 0; i < 100000; i++) acc += i;
    clock_gettime(CLOCK_MONOTONIC, &t1);

    if (tracer_present()) {
        puts("check fired: tracer present (T1622)");
        return 2;
    }
    if (elapsed_ns(t0, t1) > 500000000L) {   /* 0.5 s: stepped, not run */
        puts("check fired: timing anomaly (T1497.003)");
        return 3;
    }
    printf("marker: clean run, acc=%ld\n", acc);
    return 0;
}
```

**Step 1 — baseline and debugged runs.** Compile with symbols, run
clean, then under GDB. The divergence is the first register row:
clean run prints the marker; debugged run exits at the tracer check
before the timing check is ever reached — layer order made visible.

```bash
gcc -O0 -g -Wall -Wextra -o lab_sample lab_sample.c
./lab_sample; echo "exit=$?"
gdb -q -batch -ex run -ex 'info registers rip' ./lab_sample
```

**Step 2 — static triage.** Confirm the checks from the binary, not
from memory of the source: the `/proc/self/status` and `TracerPid:`
strings, and the `clock_gettime` import, are the artefacts a real
sample would leak the same way.

```bash
strings -a lab_sample | grep -E 'TracerPid|/proc/self/status|marker'
nm -D lab_sample | grep -E 'clock_gettime|fopen'
```

**Step 3 — counter at the cheapest rung.** The check reads a file;
interpose the read. An `LD_PRELOAD` shim that rewrites the
`TracerPid:` line is itself detectable (maps inspection, see the
Linux table), so for this training sample the cleaner counter is
debugger-side: break after `tracer_present` returns and force the
return value, leaving the sample unmodified on disk.

```bash
gdb -q ./lab_sample <<'EOF'
set pagination off
break tracer_present
run
finish
set $rax = 0
continue
quit
EOF
# Expected: "marker: clean run" printed under the debugger.
```

Forcing `$rax` after `finish` works because the System V AMD64 ABI
returns the `int` result in `rax`; on another architecture the
register differs and the register row must say so. The timing check
is countered by *not* single-stepping through the timed region:
breakpoints sit outside it, execution runs at full speed between
them, and the measured delta stays honest. That is the consistency
rule in practice — no clock is hooked, so no clock can contradict
another.

**Step 4 — check register, closed with evidence.**

| ID | Family | ATT&CK | Location | Artefact read | Action on detection | Counter applied | Status |
|---|---|---|---|---|---|---|---|
| C-01 | Debugger detection | T1622 | `tracer_present` | `TracerPid` in `/proc/self/status` | Exit 2, marker withheld | GDB: force return value 0 | Proven |
| C-02 | Timing | T1497.003 | `main` timed loop | `CLOCK_MONOTONIC` delta > 0.5 s | Exit 3, marker withheld | Full-speed run; no breakpoints in timed region | Proven |

**Step 5 — limits stated.** The counter proves behaviour of *this*
sample under *this* counter. It does not prove a real sample with
the same check lacks a second, independent tracer test (a
`PTRACE_TRACEME` call would still fail under GDB and would need its
own register row and its own counter). The pristine sample hash,
compiler flags, and GDB commands are filed with the register so
another analyst can reproduce the loop from scratch.

## Self-check
- [ ] Authorization, target, scope and permission recorded before active steps.
- [ ] Sample hashed, pristine copy preserved, laboratory snapshot taken.
- [ ] Static triage covered headers, sections, entropy, imports, strings and TLS callbacks.
- [ ] Every candidate check assigned to a family and an ATT&CK identifier.
- [ ] Baseline run without a debugger completed and logged.
- [ ] Anti-anti-debug protection enabled before the first debugged run.
- [ ] PEB, API, timing, VM, activity and instrumentation families each considered.
- [ ] Historical checks flagged as historical rather than treated as live.
- [ ] Counters applied at the cheapest effective layer, in layer order.
- [ ] Timing counters applied consistently across every clock the sample reads.
- [ ] Packing claims rest on combined indicators, not entropy alone.
- [ ] Dump validated before analysis if unpacking was performed.
- [ ] Deobfuscation transforms verified against runtime evidence.
- [ ] Environment keying classified as weak or strong form with evidence.
- [ ] No benign conclusion drawn from a potentially suppressed run.
- [ ] Check register and counter register complete in the report.
- [ ] Findings written in Evidence, Finding, Path structure.
- [ ] Laboratory restored and samples disposed of per handling rules.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
- MITRE ATT&CK: T1622 Debugger Evasion; T1497 Virtualization/Sandbox Evasion with T1497.001 System Checks, T1497.002 User Activity Based Checks and T1497.003 Time Based Evasion; T1027 Obfuscated Files or Information; T1027.002 Software Packing; T1480 Execution Guardrails with T1480.001 Environmental Keying and T1480.002 Mutual Exclusion.
- Microsoft documentation and Windows headers (winnt.h and related): IsDebuggerPresent, CheckRemoteDebuggerPresent, GetTickCount and GetTickCount64, QueryPerformanceCounter, Process Environment Block layout, IMAGE_TLS_DIRECTORY and IMAGE_DIRECTORY_ENTRY_TLS (directory index 9), ThreadHideFromDebugger and the NtQueryInformationProcess information classes ProcessDebugPort (7), ProcessDebugObjectHandle (30) and ProcessDebugFlags (31).
- Intel 64 and IA-32 Architectures Software Developer Manuals and the Intel and AMD hypervisor CPUID interface: CPUID leaf 1 ECX bit 31 (hypervisor-present), CPUID leaf 0x40000000 hypervisor vendor signature, RDTSC semantics; Microsoft Hypervisor Interface specification for the same leaves.
- Linux man pages: ptrace(2) for PTRACE_TRACEME single-tracer semantics; proc(5) for /proc/self/status TracerPid. Apple ptrace manual for PT_DENY_ATTACH.
- Rutkowska, J. "Red Pill... or how to detect VMM using (almost) one CPU instruction", 2004. Historical SIDT technique, flagged outdated in this skill.
- ScyllaHide documentation and source (x64dbg project): user-mode anti-anti-debugging coverage of the API, PEB, heap, timing and ThreadHideFromDebugger families. TitanHide documentation: kernel-level equivalent.
- al-khaser public proof-of-concept catalogue of anti-debugging, anti-VM, timing, human-interaction and anti-disassembly checks (GPL-2.0), and Pafish (Paranoid Fish), the earlier sandbox-detection test tool, used as learning indexes for the in-the-wild check inventory.
- Unprotect Project database of evasion techniques, and Check Point research including InviZzzible, for sandbox artefact inventories.
- UPX project documentation: section layout and the project's own decompression behaviour. Detect It Easy signatures for packer identification.
- Collberg, C. and the Tigress project, University of Arizona (tigress.wtf): Flatten, AddOpaque, EncodeArithmetic, EncodeData, SelfModify, JitDynamic and Virtualize transforms and their documented identities.
- Obfuscator-LLVM (OLLVM) project documentation: bogus control flow (bcf), control-flow flattening (fla) and instruction substitution (sub) passes; Hikari and related forks for string and constant encryption; D-810 and d810-ng documentation for MBA simplification and unflattening coverage.
- Huntress and other incident research on environmentally keyed payloads; Kaspersky research on Gauss, cited by ATT&CK under T1480.001; Ebowla project documentation on environmental keying.
- Practitioner references used for corroboration: the anti-debugging catalogue at reverseengineering.app, HackTricks and PayloadsAllTheThings as maps to primary sources, and vendor sandbox-hardening guides describing Pafish and al-khaser testing.

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| MITRE ATT&CK® — Debugger Evasion (T1622) | https://attack.mitre.org/techniques/T1622/ | Debugger-check family, procedure examples and detection guidance |
| MITRE ATT&CK® — Virtualization/Sandbox Evasion (T1497) | https://attack.mitre.org/techniques/T1497/ | System, user-activity and time-based evasion sub-techniques |
| MITRE ATT&CK® — Obfuscated Files or Information (T1027) | https://attack.mitre.org/techniques/T1027/ | Packing (T1027.002) and obfuscation taxonomy |
| MITRE ATT&CK® — Execution Guardrails (T1480) | https://attack.mitre.org/techniques/T1480/ | Environmental keying (T1480.001) and mutual exclusion (T1480.002) |
| Microsoft Learn — IsDebuggerPresent function (debugapi.h) | https://learn.microsoft.com/en-us/windows/win32/api/debugapi/nf-debugapi-isdebuggerpresent | Authoritative semantics of the API-based debugger check |
| Microsoft Learn — CheckRemoteDebuggerPresent function (debugapi.h) | https://learn.microsoft.com/en-us/windows/win32/api/debugapi/nf-debugapi-checkremotedebuggerpresent | Remote/process-handle debugger query semantics |
| Linux man-pages — ptrace(2) | https://man7.org/linux/man-pages/man2/ptrace.2.html | PTRACE_TRACEME single-tracer semantics on Linux |
| Linux man-pages — proc_pid_status(5) | https://man7.org/linux/man-pages/man5/proc_pid_status.5.html | TracerPid field definition in /proc/self/status |
| x64dbg — ScyllaHide | https://github.com/x64dbg/ScyllaHide | User-mode anti-anti-debugging coverage claimed for the counter layer |
| LordNoteworthy — al-khaser | https://github.com/LordNoteworthy/al-khaser | Public catalogue of anti-debug/anti-VM checks used as a laboratory self-test |
| UPX — the Ultimate Packer for eXecutables | https://upx.github.io/ | Packer identity and its own decompression route for stock UPX |
| Tigress — C Obfuscator | https://tigress.wtf/ | Flatten, opaque-predicate, arithmetic-encoding and self-modify transform names |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

anti-analysis-techniques - find what the sample does to resist you.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/anti_analysis.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py anti-analysis --help
```

Sinopsis: `usage: anti_analysis [-h] [--evidence EVIDENCE] binary`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py anti-analysis /bin/ls
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py anti-analysis --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
