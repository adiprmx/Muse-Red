---
name: rtos-security
description: Assess the security of real-time operating systems on authorized lab devices, covering task and privilege models, MPU isolation, bundled network stacks, IPC abuse, debug exposure, and secure update paths. Use when an engagement targets a device running FreeRTOS, Zephyr, ThreadX, VxWorks, QNX, RIOT, or NuttX and the RTOS layer itself is in scope.
---

# RTOS Security Assessment

> Take an RTOS-based device apart at the layer most testers skip: the kernel that schedules every task, shares one address space between them, and decides what a single memory bug is allowed to become.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Field | Value |
|---|---|
| Slug | rtos-security |
| Title | RTOS Security Assessment |
| Level | Advanced |
| Systems in scope | FreeRTOS, Zephyr, Eclipse ThreadX (Azure RTOS), VxWorks, QNX (as a microkernel contrast), RIOT, Apache NuttX, and the network stacks, bootloaders, and debug interfaces shipped with them |

A general-purpose operating system gives the tester familiar landmarks: processes, users, a kernel boundary enforced by an MMU, a filesystem, package versions. A real-time operating system removes most of them. The typical RTOS product is one statically linked image containing the kernel and every application task, loaded at fixed addresses, running on a microcontroller that may have no MMU at all. Tasks are threads, not processes. There is usually no shell, no user account, and no privilege boundary between a task parsing network packets and the task driving a motor, a radio, or a payment mechanism.

That shape decides the whole assessment:

- One memory bug is usually total. In a flat RTOS build, any task can read and write every other task's stack, the kernel's own data structures, and every memory-mapped peripheral register. There is no process to escape from because there was never a wall.
- The interesting boundary is external input reaching a task. Once attacker-controlled bytes land in a parser task, the question is not "what privilege does this task have" but "what in this image can stop it", and on a default build the honest answer is often nothing.
- Configuration is the security model. Whether an MPU is enabled, whether tasks run unprivileged, whether stack checking and asserts survived into the production build, whether the bundled TCP/IP stack is a version with known remotely exploitable flaws: all of these are build-time choices recorded in configuration headers and linker output, and the assessment is largely the work of recovering those choices from the shipped artefact.
- Patching reality is part of every finding. RTOS code is copied into products, forked by vendors, and frozen for certification. A flaw fixed upstream in 2019 may be present and reachable in a device shipping today, and the report must separate "the RTOS vendor fixed this" from "this product can actually receive the fix".

This skill is the depth companion to survey-level IoT testing. It covers identifying the RTOS and its configuration from a firmware image, modelling its task and privilege structure, testing the surfaces that structure exposes (network stacks, IPC objects, debug and console interfaces, update paths), proving impact on lab hardware, and writing findings that a firmware team can act on.

> **The principle:** Everything here is for authorized engagements on owned lab devices. RTOS-based products include medical, industrial, automotive, and safety-adjacent equipment; the authorization and safety discipline in this skill is not decoration.

## When to use

Use this skill when any of the following applies during an authorized assessment:

- A device under test runs, or its firmware contains, an identifiable RTOS: FreeRTOS, Zephyr, ThreadX, VxWorks, QNX, RIOT, NuttX, or a vendor derivative of one of them.
- A firmware image is a monolithic blob with no filesystem, and the engagement requires task identification, configuration recovery, or attack-surface mapping from the image alone.
- The product's security claims rest on task isolation, MPU use, privilege separation, secure boot, or signed updates, and those claims need validation against the shipped build rather than the documentation.
- A network-facing RTOS device needs its bundled TCP/IP stack and protocol parsers tested against the published disclosure record for that stack.
- A debug or console interface (UART shell, JTAG, SWD, RTOS-aware debug session) is in scope and its real authority over the running system must be established.
- A previous finding needs retesting on a hardened build: MPU enabled, stack checking on, debug locked, or a patched network stack.

Do not use this skill as the primary method when:

- The device runs a full Linux or other MMU operating system with real processes; use the firmware and Linux assessment skills for that layer instead. The contrast cases in this skill exist to keep the two models from being conflated.
- The device is in service, safety-related, or the only unit, and no lab spare exists. Observation-only scoping or vendor evidence review is the correct route.
- The engagement covers only the cloud or mobile side of the product with no device, no firmware image, and no lab access.
- A step would blow fuses, set lock bits, or write bootloaders on a device that must remain a test subject, without separate written approval naming that step.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission. Do not attach a debugger, open a console, send a crafted packet, or feed a malformed input to a parser until this record exists.

Record, at minimum:

| Field | What to record |
|---|---|
| Target | Device make, model, board revision, processor and core type, serial identifier, and firmware version or image hash |
| RTOS identity | RTOS name and version if known, how it was identified, and the configuration evidence available (headers, build artefacts, vendor documentation) |
| Scope | Approved layers: image analysis, console access, debug attach, network parser testing, IPC testing, update-path testing, fault or crash testing |
| Exclusions | Radios, networks, actuators, and techniques explicitly out of scope; any connected equipment the device can affect |
| Permission | Engagement name, authorizer, date window, and evidence the device is owned by the client or the lab |
| Device role | Lab spare, pre-production, or returned unit; confirmation it is not in service and controls nothing real |
| Safety limits | Non-destructive first; no fuse or lock-bit changes, no flash writes, no bricking steps without separate written approval |
| Crash budget | How many device crashes or watchdog resets are acceptable during parser and IPC testing, and who approved that number |
| Stop conditions | Device driving any real load, unexpected behaviour in attached equipment, uncontrolled reset loops, heat or electrical abnormality |
| Data handling | How firmware images, memory dumps, and extracted credentials are stored, and destruction at close |
| Contacts | Device owner, product owner, and escalation contact |

Additional rules for this skill:

- Lab hardware only for active proof. Halting a core, corrupting a task, or crashing the scheduler on a device that supervises anything real is forbidden by scope, with no exceptions.
- The firmware image is evidence. The first complete image obtained is hashed and preserved unchanged; all analysis, patching, and emulation work happens on copies.
- Crash testing is a scoped activity, not a side effect. Fuzzing a parser or abusing an IPC object will reset devices; that is planned, counted, and stopped at the recorded budget.
- Credentials and keys recovered from an image are referenced by location and type, tested only against the lab systems named in scope, and never used against production services.
- A finding about the RTOS is not automatically a finding about every product using it. Fleet claims require the configuration and version evidence to be checked on each product generation claimed.

## Workflow

1. Scope confirmation: complete the authorization record, naming the device identity, the approved layers, the crash budget, and the safety limits.
2. RTOS identification: determine which RTOS the device runs, its version, and its provenance (upstream, vendor fork, or vendor derivative such as a safety-certified variant), from the firmware image, boot logs, documentation, and debug output, in that order of preference.
3. Configuration recovery: extract the build's security-relevant configuration: privilege model in use, MPU state, stack checking, assert behaviour, heap scheme, enabled stacks and services, debug features compiled in. Treat vendor documentation as a claim and the image as the evidence.
4. Task and surface map: enumerate tasks, their priorities, their entry points where recoverable, the IPC objects connecting them, and every path by which external input (network, serial, radio, file, update) reaches a task.
5. Model validation: test the privilege model the map implies. If tasks are claimed isolated, attempt the scoped cross-task accesses that would disprove it. If all tasks are privileged, record that the model offers no containment and shift effort to input surfaces.
6. Network stack testing: identify the exact stack and version, reconcile it against the published disclosure record for that stack, and run scoped parser tests for the classes that record suggests, plus malformed-input handling on the product's own protocol code.
7. IPC and task testing: exercise queues, semaphores, mutexes, event groups, and timers with the abuse cases in this skill: exhaustion, priority inversion, unvalidated lengths and pointers, and cross-task object access where a boundary is claimed.
8. Debug and console assessment: establish what each exposed interface can actually do on the production build: observe, halt, read, write, execute. Record the exact state reached, not the interface name.
9. Update and boot assessment: walk the boot chain and the update path, testing signature verification, rollback behaviour, and the recovery path with packages defective in exactly one respect each.
10. Emulation and offline work: where emulation is viable, use it for triage and reproduction; where it is not, say so and keep dynamic work on hardware-in-the-loop within the crash budget.
11. Reporting and retest support: write findings as evidence, finding, and path; record the configuration facts each finding depends on so a fixed build can be retested against the same claims.

## Techniques

The tables below are the working set. Each row states the conditions under which the technique applies, the signal that confirms it worked, and the edge case most likely to produce a false conclusion.

### RTOS and configuration identification

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| String fingerprinting of the image | Firmware image available offline | Kernel banner strings, task names, assertion file paths, and version strings consistent with one RTOS | Vendor forks rename banners; a missing banner proves nothing, and string hits must be corroborated by structure or behaviour |
| Symbol and structure recovery | ELF image, or a raw image that loads at a known base address | Recognisable kernel objects: task control blocks, queue structures, scheduler function shapes | Stripped and link-time-optimised images blur function boundaries; recovered structures are labelled as inferred, not certain |
| Configuration header recovery | Build artefacts, SDK examples for the exact board, or strings and constants in the image | Configuration values (stack checking mode, heap scheme, enabled features) consistent across two sources | Example configurations from an SDK are not the product's configuration; never report a setting sourced only from an example |
| Boot log observation | Console or debug output accessible passively | Kernel version line, task creation lines, stack and heap reports printed by the product itself | Boot logs may be a debug-build feature; confirm the log comes from the production image under test |
| Behavioural identification | Running device, no image available | Scheduler behaviour, console command set, and error message formats match one RTOS family's documented behaviour | Behavioural matches are weaker than artefact matches; report the identification confidence explicitly |

### Privilege-model validation

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Cross-task memory access test | Lab device; a task under tester control or a scoped input path into one task | A read or write outside the task's granted regions faults, or succeeds; result recorded either way | A fault may come from an unmapped region rather than the MPU; distinguish by testing an address that is mapped but not granted |
| Kernel-object access test | A privilege boundary is claimed between tasks | Access to a queue, semaphore, or device driver without a grant is refused by the kernel | Some kernels check grants only in user mode; a supervisor task succeeding proves nothing about user tasks |
| Privilege-state inspection | Debug access in scope | Core privilege state and MPU region registers read per task and recorded against the vendor's claim | Debugger views can show the state of the halted context only; sample each task of interest, not just the current one |
| Syscall surface review | User-mode tasks exist; kernel source or documentation for the exact version available | Each syscall the task can invoke listed, with its pointer and length validation reviewed | The syscall list differs per version and per build; a list from another version is a hypothesis, not a map |

### Network parser testing

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Disclosure reconciliation | Stack and version identified | Each published flaw for that stack marked present-and-reachable, present-but-unreachable, patched, or not-applicable, with the evidence for the mark | Version strings in embedded stacks are unreliable; where possible, confirm by behaviour or code comparison, not by banner |
| Targeted malformed packets | Lab network; crash budget approved | Device crashes, resets, leaks data, or rejects cleanly; each outcome logged with the exact packet that caused it | A watchdog reset can mask a crash or convert one into a slow reboot loop; log uptime and reset reason where exposed |
| Protocol state confusion tests | Stateful protocol in scope (TCP options, DHCP, DNS, ICMP handling) | Device behaviour diverges from the specification in a way that corrupts state or memory | State confusion in a lab stack build may not reproduce in the product's configuration; confirm on the product build |
| Product protocol fuzzing | Product's own parsers reachable (proprietary protocols, file parsers, AT-style command sets) | Crashes or hangs localised to a parser and input class | A crash is a denial of service until memory corruption is shown; do not upgrade the rating on suspicion |

### IPC abuse testing

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Queue exhaustion | Tester can drive a producer task or an input that enqueues | Behaviour on a full queue observed: block, drop, overwrite, or corrupt; recorded per object | Blocking behaviour may be correct design; the finding is an unbounded or unmonitored block that stalls a higher-priority function |
| Length and pointer validation | Messages carry lengths, pointers, or structures between tasks | An out-of-range length or a pointer to ungranted memory is rejected, or is consumed and corrupts the receiver | In a flat build there is no receiver boundary to violate; the test then measures input validation only, and is reported as such |
| Priority inversion probing | Mutexes or semaphores shared across priority levels | A low-priority holder plus a medium-priority spinner measurably starves a high-priority waiter where inheritance is absent | Timing results are hardware- and load-dependent; report the setup and the measured delay, not a universal claim |
| Event and timer flooding | Event groups, software timers, or notification paths reachable from input | Callback queues grow unboundedly, timer callbacks starve, or the daemon task's queue overflows observably | Some kernels drop excess timer commands silently by design; silent drop of a safety-relevant command is itself the reportable behaviour |

### Debug and console testing

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Console capability mapping | UART or USB console present | Full command list captured; each command classed as observe, configure, or execute; authentication state recorded | A console present on the lab build may be compiled out in production; verify against the production image before rating |
| Debug port state determination | JTAG or SWD pads or connector present | Port responds to identification; read and write attempts return the protection state's documented behaviour | A port that identifies but refuses reads is locked, not dead; a port that reads a fixed pattern may be enforcing readout protection, which is a different result again |
| RTOS-aware session review | Debug attach in scope; RTOS-aware tooling configured | Task lists, per-task registers, and queue contents readable in the session; the session's write capability demonstrated or excluded | RTOS awareness depends on kernel symbols surviving in the image; a session without them still has full raw memory access, which is the more important fact |
| Live memory secret search | Debug session established on a lab device running lab data | Lab keys or tokens located in RAM, referenced by type and region, not by value in the report | Working secrets exist in RAM during use on any system; the finding is the unprotected debug path, stated as such |

### Update-path testing

| Variant | Conditions | Confirming signals | Edge cases |
|---|---|---|---|
| Signature negative tests | Update path in scope; package format understood | Packages with an invalid signature, a wrong key, a corrupted payload, and a valid signature over a corrupted image are each rejected at verification | Rejection must happen before the image is marked bootable; a package rejected only after installation has already failed the test that matters |
| Rollback and downgrade tests | Device accepts updates in the lab | An older, validly signed but known-vulnerable image is accepted or refused; anti-rollback counters observed across attempts | Some products intentionally allow downgrade for service; that is a documented risk decision to record, not automatically a flaw |
| Interrupted update tests | Power control over the lab device | Update interrupted at defined points; device boots the old image, resumes, or bricks; outcome recorded per point | A device that recovers only via a debug or recovery path has a different field impact than one that recovers alone; record which |
| Recovery path parity | A recovery or bootloader update path exists | The recovery path enforces the same signature and version checks as the main path | Recovery paths are the classic bypass: they are tested with the same negative packages, not assumed equivalent |

## The RTOS landscape

The systems below are the ones an assessor will actually meet. Each entry states the properties that matter to security work: the memory model, the privilege story, the networking story, and the honest limits. Vendor marketing names change; the properties are what the assessment turns on.

### FreeRTOS

- Origin and form: a small open-source kernel, distributed as source that is compiled into the application image. There is no standard FreeRTOS product; every device contains a specific kernel version, a specific port for its core, and a vendor- or product-specific configuration header. Identifying "FreeRTOS" without the version and configuration identifies almost nothing.
- Memory model: flat. All tasks share one address space with the kernel. The standard ports run every task privileged.
- Privilege story: the MPU ports (for ARM Cortex-M3/M4/M7 class cores and the ARMv8-M ports) can run tasks unprivileged with per-task memory regions, covered in depth in the privilege-models section. Most shipped products do not use them.
- Networking: FreeRTOS itself is a kernel; networking arrives as FreeRTOS+TCP (the first-party stack), as a vendor stack, or as a third-party stack such as lwIP. Which stack a product uses is a separate identification from which kernel it uses, and the two are routinely confused in reports.
- Derivatives: OpenRTOS and SafeRTOS are commercial derivatives from WITTENSTEIN high integrity systems; AWS FreeRTOS (now continued as FreeRTOS with AWS integrations) added secure connectivity modules. Derivative code shares the kernel's history, including, in the 2018 disclosure below, its flaws.

### Zephyr

- Origin and form: a Linux Foundation open-source RTOS with a Kconfig-based build, a device-tree hardware description, and a large driver and subsystem tree (networking, Bluetooth, filesystems, USB) built in by selection. A Zephyr image can be far larger and more feature-rich than a minimal FreeRTOS image, and its attack surface scales with what the build selected.
- Memory model: flat by default, like its peers. Threads share one address space unless userspace is enabled.
- Privilege story: the most complete of the open-source RTOSes. With `CONFIG_USERSPACE=y` on hardware with an MPU (or MMU/PMP on supported architectures), threads can run unprivileged, confined to memory domains, and reach the kernel only through validated syscalls. The feature is real and documented; whether a given product enables it is a configuration question, answered from the build's configuration output, not from the Zephyr name.
- Networking: a native IPv4/IPv6 stack is part of the project, plus extensive protocol support (MQTT, CoAP, LwM2M and others) as libraries. Zephyr also carries a shell subsystem; a production image with the shell enabled on a UART is a recurring real-world finding.
- Tooling note: Zephyr builds produce rich artefacts (ELF with symbols, configuration output, device-tree output) that make offline analysis markedly easier than a stripped raw binary, when the assessor can obtain them.

### Eclipse ThreadX (Azure RTOS)

- Origin and form: a commercial RTOS originally from Express Logic, acquired by Microsoft in 2019 and renamed Azure RTOS, then transitioned in 2023 to the Eclipse Foundation as Eclipse ThreadX under the MIT licence. All three names describe the same lineage; products in the field carry any of them.
- Memory model: flat by default, with a picokernel design in which only the services an application uses are linked in.
- Privilege story: ThreadX Modules, introduced in 2011, are dynamically loadable application bundles that can run in a separate memory-protected domain using an MPU or MMU, with the Module Manager controlling loading and shared-library access. As with every other system here, the protection exists only where the product actually deploys code as modules; a monolithic ThreadX application has the usual flat model.
- Networking and middleware: the Azure-era components NetX and NetX Duo (IPv4/IPv6), FileX, and USBX ship alongside the kernel and are part of the real attack surface of ThreadX products. Identify the components in use, not just the kernel.

### VxWorks

- Origin and form: Wind River's commercial RTOS, in the field since the 1980s, widespread in industrial, medical, aerospace, and network equipment. Versions matter enormously: the security posture of VxWorks 5.x, 6.x, and 7 differs in structure, not just in patches.
- Memory model: historically the flattest of the set: in VxWorks 5.x and in the kernel-task model of 6.x, tasks run in kernel space with full access. VxWorks 6.x introduced real-time processes (RTPs): user-space process contexts with MMU-enforced separation on processors that have an MMU. VxWorks 7 continues the process model. Many deployed systems, including long-lived industrial ones, still run everything as kernel tasks.
- Privilege story: an RTP-based product has a genuine process boundary to test; a kernel-task product does not, and the assessment should establish which model the target uses before planning any isolation test.
- Networking: VxWorks ships its own TCP/IP stack (IPnet, acquired with Interpeak in 2006). IPnet is the component behind the URGENT/11 disclosure covered below, and IPnet-derived code was also used in other operating systems, which widened that disclosure's reach beyond VxWorks itself.
- Console culture: VxWorks has a long tradition of target shells and the WDB debug agent. On field equipment, a reachable VxWorks shell is effectively a root shell over the whole system; its exposure is assessed as such.

### QNX (the microkernel contrast)

- Origin and form: a commercial microkernel operating system (QNX Neutrino), now under BlackBerry. It is included in this skill as a contrast, because its security model is the inverse of the flat RTOS model and assessors must not import flat-model assumptions into a QNX target, or QNX assumptions into a flat target.
- Memory model: the microkernel itself contains scheduling, memory management, and message passing; drivers, filesystems, and protocol stacks run as separate processes in their own MMU-protected address spaces, communicating by synchronous message passing.
- Consequences for testing: a memory bug in a QNX network driver process compromises that process, not the kernel and not the whole image. The assessment questions become process privilege (QNX processes can run with reduced abilities), message-interface validation between processes, and the resource managers' handling of untrusted clients: a different skill set from task-level RTOS work.
- Practical note: if identification shows QNX, re-plan. The workflow in this skill still applies at the level of scope, evidence, and update testing, but the privilege-model and IPC sections must be read through the process lens, and most flat-model abuse cases do not transfer.

### RIOT

- Origin and form: an open-source RTOS aimed at low-power IoT devices, with a microkernel-inspired architecture, a tickless scheduler, and a strong networking identity: RIOT's GNRC stack provides IPv6 and 6LoWPAN, and RIOT is a common base for research and sensor-network products.
- Memory model: flat. RIOT threads share one address space; RIOT does not provide per-thread memory protection on typical microcontroller targets. Its modularity is a build-time property, not a runtime boundary.
- Assessment focus: the network stack and the radio-facing parsers (6LoWPAN fragmentation and IPv6 handling are historically fruitful parser territory on any stack), the SUIT update framework where used (RIOT supports the IETF SUIT manifest-based update model), and the same flat-model rule: any task compromise is total.

### Apache NuttX

- Origin and form: an open-source RTOS (Apache Software Foundation) with an unusually Unix-like API surface: POSIX-style calls, a virtual filesystem, drivers under a filesystem namespace, and an NSH shell. NuttX products can look deceptively like small Linux systems from a console; they are not.
- Memory model: chosen at build time, and NuttX documents all three honestly. The flat build (`CONFIG_BUILD_FLAT`) links kernel and applications into one unprotected blob and is the most common on Cortex-M class parts. The protected build (`CONFIG_BUILD_PROTECTED`) produces separate kernel and user blobs with an MPU between them and a real syscall boundary. The kernel build (`CONFIG_BUILD_KERNEL`) uses an MMU to give processes their own address environments, approaching a true process model.
- Assessment focus: establish the build mode first; it decides which of this skill's models applies. On a flat build, the NSH shell's exposure and the filesystem-visible drivers are assessed under the flat rule. On a protected or kernel build, the syscall and process boundaries become testable claims.

## The single-address-space security model

This is the section the rest of the skill stands on. Read it before planning tests on any flat-model target.

### What "flat" actually means

In a flat RTOS build, the linker places the kernel, every task's code, every task's stack, the heap, driver state, and the network stack's buffers into one address space, at fixed addresses chosen at link time. Code executes directly from flash at those addresses; data lives in SRAM at those addresses. There is no virtual memory, no per-task mapping, and no loader. The task control blocks, queue structures, and scheduler lists are ordinary data structures in that space, writable by anything that can write memory.

Concretely, on such a system:

- A buffer overflow in any task can overwrite another task's stack, a task control block (including the saved stack pointer and priority fields), a queue's internal pointers, or a function pointer in any structure anywhere in RAM.
- A read primitive in any task can read every key, credential, and session state held anywhere in RAM, because nothing is elsewhere.
- Return addresses and saved registers live on the same stacks the parsers write near. There is no separate kernel stack domain to retreat to.
- Peripherals are memory-mapped. Code execution is not even required for many impacts: a write primitive that can reach a peripheral's registers can drive GPIO, DMA, flash controllers, or radio hardware directly.

### What is absent by default

Assessors arriving from Linux or Windows routinely over-credit RTOS targets with mitigations those targets do not have. On typical microcontroller RTOS builds:

- No ASLR. Code and data addresses are fixed at link time and are identical across every device running the same image. An exploit developed on the lab unit transfers to the fleet without adjustment, which is precisely why lab proof on one unit carries fleet weight here, provided the image is the same.
- No stack canaries by default. Some toolchains offer stack protector options, and some RTOS ports integrate them, but a default FreeRTOS, Zephyr, RIOT, or NuttX build does not place canaries in task stacks. The stack overflow *checking* described later in this skill is a different mechanism: it detects some overflows at context-switch time; it does not protect the return address during the overflow.
- No non-executable stack enforcement unless the MPU is configured for it. On many Cortex-M builds the SRAM region is executable by default, so shellcode placed in a buffer can be executed directly. Where an MPU marks SRAM execute-never, exploitation shifts to code-reuse against the fixed-address image, which the absence of ASLR makes straightforward.
- No heap hardening guarantees. RTOS heap implementations (the several FreeRTOS heap schemes are the canonical example) prioritise determinism and size over corruption resistance; metadata is typically inline and unchecked unless asserts are compiled in.

None of this is a criticism of the RTOS vendors: these are the documented trade-offs of the class. It is a criticism of any report that assesses an RTOS target as if it were a small Linux.

### What an MPU changes, and what it does not

A memory protection unit divides the address space into a small number of regions (eight regions on classic ARMv7-M Cortex-M parts, sixteen on many ARMv8-M parts), each with access permissions, and is reprogrammed on each context switch so the running task sees its own region set. Used by an RTOS privilege model, this buys real things:

- A task's wild write faults instead of corrupting a neighbour, when the target region is not in the task's granted set.
- The kernel's data and other tasks' stacks can be made inaccessible to unprivileged tasks, so a parser bug's blast radius can shrink from "the device" to "this task".
- Execute-never can be applied to RAM, removing the simplest shellcode path.

And it does not buy these things, however it is configured:

- It does not create processes. There is still no per-task address space, no fork, no independent lifetime. A faulted task is usually a system event: most kernels respond to a memory fault in a task by halting or resetting the whole system unless the product has deliberately engineered task restart, so the availability impact of a contained bug is often still total.
- Region count is a hard budget. With eight regions and the kernel's own needs, per-task granularity is coarse: a task typically gets its stack plus a handful of granted regions (three user-defined regions per task in the classic FreeRTOS-MPU model). Designs grant broad regions to make things work, and broad grants quietly restore much of the flat model. The assessment must read the actual grants.
- It does not validate what a task does within its grants. A parser task that legitimately owns the network buffers can still be made to corrupt them, and any task it shares a queue with still consumes whatever it sends. The MPU moves the boundary; the IPC surface crosses it by design.
- DMA bypasses it. A peripheral with DMA can read and write memory the MPU would deny to the core. A task that can program a DMA engine, directly or through a driver that fails to validate its requests, holds a privilege the MPU diagram does not show.
- Privileged tasks remain privileged. Every RTOS privilege model leaves the kernel, drivers, and usually the network stack's core tasks running with full access. The MPU protects the system from the tasks placed below the line; where the product drew the line is the finding.

## Task and privilege models in depth

### FreeRTOS: standard ports and the MPU ports

The standard FreeRTOS ports run all tasks in privileged mode. There is no task-level isolation to test; the assessment records the flat model and moves to input surfaces.

The MPU ports change the model in specific, checkable ways:

- Tasks are created in two classes. Privileged tasks can be created with the normal API; unprivileged tasks can only be created with `xTaskCreateRestricted()`, which takes a `TaskParameters_t` structure carrying the task's stack buffer and up to `portNUM_CONFIGURABLE_REGIONS` memory regions (three user-defined regions on the classic Cortex-M3/M4 MPU port), each described by a `MemoryRegion_t`: base address, length, and access parameters.
- Setting `portPRIVILEGE_BIT` in the priority field of the parameters creates the task privileged; omitting it creates the task unprivileged. Unprivileged tasks receive access to their own stack automatically and to nothing else by default.
- Regions can be changed at runtime with `vTaskAllocateMPURegions()`.
- Unprivileged tasks reach kernel services through MPU-wrapped API variants; the kernel raises privilege for the duration of the call. The wrapper and its parameter validation are part of the trusted computing base and part of the review surface.
- On the ARMv8-M ports (Cortex-M23/M33), MPU support is enabled with `#define configENABLE_MPU 1`, and the port documentation states the same model: unprivileged tasks are created with `xTaskCreateRestricted()`, default to no RAM access beyond their own stacks, and can be granted up to three additional regions.

A minimal restricted-task definition, in the form the kernel documentation uses:

```c
/* Stack for the restricted task, sized in words. */
static StackType_t xTaskStack[ 512 ];

/* One granted region: a peripheral block the task may touch. */
static const MemoryRegion_t xTaskRegions[ portNUM_CONFIGURABLE_REGIONS ] =
{
    { ( void * ) 0x40000000UL, 0x00001000UL,
      portMPU_REGION_READ_WRITE },
    { 0, 0, 0 },
    { 0, 0, 0 }
};

static const TaskParameters_t xTaskParameters =
{
    vTaskFunction,          /* pvTaskCode   */
    "Worker",               /* pcName       */
    512,                    /* usStackDepth */
    NULL,                   /* pvParameters */
    2,                      /* uxPriority: no portPRIVILEGE_BIT,
                               so the task runs unprivileged */
    xTaskStack,             /* puxStackBuffer */
    xTaskRegions            /* xRegions     */
};

/* In the creating code: */
xTaskCreateRestricted( &xTaskParameters, NULL );
```

Assessment checks for an MPU-port product:

- Which tasks are created restricted, and which with the privilege bit. In real products the network-facing parser is often left privileged "temporarily"; that decision is the finding.
- The actual region grants per task: sizes, permissions, and whether execute permission appears anywhere it should not.
- Whether the MPU is enabled at all in the shipped configuration. An MPU-capable port compiled without the feature is a flat build with extra code.
- Fault handling: what the product's memory-fault handler does (log and reset, restart the task, halt) determines the availability rating of every contained bug.

### Zephyr: userspace, memory domains, and syscalls

Zephyr's userspace is the most complete privilege model among the open-source systems in this skill:

- Enabled with `CONFIG_USERSPACE=y` (with the architecture's MPU support, for example `CONFIG_ARM_MPU=y` on ARM targets). Threads are created normally and enter user mode via `k_thread_user_mode_enter()`, or are created with the `K_USER` flag; the transition is one-way.
- Memory is organised as partitions and domains. A partition (`struct k_mem_partition`) is a named region with permissions, declared with macros such as `K_APPMEM_PARTITION_DEFINE()` and populated with `K_APP_DMEM()` / `K_APP_BMEM()` placement macros. A domain (`struct k_mem_domain`) is a set of partitions; threads are added to a domain with `k_mem_domain_add_thread()` and gain exactly its partitions plus their own stack and the shared program text.
- Kernel objects are not implicitly accessible. A user thread may use a specific queue, semaphore, or other object only after a supervisor thread grants it with `k_thread_access_grant()`. Object-level grants are Zephyr's distinguishing feature: the IPC surface is enumerable per thread, and the assessment can test the grant table directly.
- All kernel calls from user mode pass through a syscall layer that validates arguments, including checking that pointers supplied by the user thread refer to memory that thread may access. The syscall implementations and their validation are the review surface, in the same way the FreeRTOS MPU wrappers are.
- Hardware stack protection (`CONFIG_HW_STACK_PROTECTION=y`) uses an MPU guard region (or equivalent) at the stack limit so a stack overflow faults immediately, including in supervisor mode, instead of silently overwriting adjacent memory.

A representative userspace setup, following the documented pattern:

```c
#include <zephyr/kernel.h>
#include <zephyr/app_memory/app_memdomain.h>

/* The parser's private partition and a buffer placed inside it. */
K_APPMEM_PARTITION_DEFINE(parser_partition);
K_APP_BMEM(parser_partition) static char parse_buffer[ 1024 ];

static struct k_mem_domain parser_domain;
K_QUEUE_DEFINE(shared_queue_incoming);

static void parser_setup(void)
{
    k_mem_domain_init(&parser_domain, 0, NULL);
    k_mem_domain_add_partition(&parser_domain, &parser_partition);
    k_mem_domain_add_thread(&parser_domain, k_current_get());
    k_thread_access_grant(k_current_get(), &shared_queue_incoming);

    /* One-way door: this thread is unprivileged from here on. */
    k_thread_user_mode_enter(parser_entry, NULL, NULL, NULL);
}
```

Assessment checks for a Zephyr product:

- Is `CONFIG_USERSPACE` actually set in the shipped build's configuration? Zephyr's build emits the resolved configuration; obtain it or infer the answer from the image, never from the project's intentions.
- Which threads remain supervisor threads. Drivers and the network stack commonly do; each one is outside the boundary by design and must be listed as such.
- The grant table: which user threads hold grants to which objects, and whether any grant is broader than the thread's function needs.
- Whether the shell subsystem is compiled in, and if so whether it runs privileged (it does) and on what interface it listens.

### ThreadX Modules

ThreadX's answer to isolation is the Modules framework: application code packaged as a module, loaded by the Module Manager, and, on MPU/MMU hardware, executed in its own protected memory domain with its own thread set. Shared libraries are resolved by the Module Manager at load time, and a module's access to kernel services passes through a defined interface.

Assessment checks:

- Whether the product uses modules at all, or links everything into one monolithic application (the flat default).
- For module-based products: which code runs inside modules and which runs in the resident kernel domain, the memory attributes assigned to each module, and the module loading path itself: a loader that accepts unsigned or unvalidated modules converts the isolation feature into a code-loading feature for the attacker.
- The data and code regions a module can access beyond its own: the Module Manager's shared-memory configuration decides the real boundary.

### NuttX build modes

NuttX makes the assessor's first question explicit, because the build mode is a named configuration choice:

- `CONFIG_BUILD_FLAT`: one blob, one address space, no boundary. The most common mode on microcontroller targets. Assess as flat.
- `CONFIG_BUILD_PROTECTED`: two blobs, kernel privileged and user unprivileged, MPU between them, user code reaching the kernel only through syscalls. Assess the syscall surface and the MPU split.
- `CONFIG_BUILD_KERNEL`: MMU-based processes with their own address environments; NuttX's closest approach to a general-purpose process model. Assess with process-model methods.

The mode is recoverable from build artefacts (protected builds produce distinct kernel and user images) and from the configuration output. Reporting an isolation flaw against a flat build, or praising the isolation of a protected build the product does not use, are the two symmetric errors this check exists to prevent.

### VxWorks: kernel tasks and real-time processes

- Kernel tasks (the historical model, and still common): tasks run in kernel space, share everything, and any task can call any kernel routine. The target shell, if present, operates at this level.
- Real-time processes (VxWorks 6.x onward, on MMU hardware): an RTP is a process context with its own virtual address space; tasks inside it are confined by the MMU, and the kernel is protected from them. Products built on RTPs present a genuine boundary: test RTP isolation, the system-call and shared-library interfaces into the kernel, and any shared-memory regions mapped into multiple RTPs.
- The assessment's first VxWorks question is therefore "kernel tasks or RTPs, and which components live where", answered from the image and the vendor's architecture documentation for the exact version.

### QNX: the process lens

On QNX every component (driver, stack, filesystem, application) is a process with its own address space, and the kernel's job is message passing between them. The privilege questions become: at what privilege does each process run (QNX supports running servers with reduced abilities rather than as root), which processes accept messages from less-trusted clients, and how each resource manager validates the messages it receives. A flat-model abuse case (overwrite the neighbouring task) has no meaning here; a confused-deputy case (a privileged server performing unvalidated operations on behalf of an unprivileged client) is the characteristic QNX finding.

## Network stacks: the disclosure record

The single most productive RTOS assessment habit is reconciling the target's network stack against the published record. Embedded stacks are licensed, forked, renamed, and frozen into products for a decade; the research community has repeatedly found remotely exploitable flaws in them years after the code shipped. The disclosures below are the verified core of that record. Each is stated with its scope as disclosed; do not extend a disclosure beyond the versions and components it actually names.

### URGENT/11 — VxWorks IPnet (Armis, 2019)

In July 2019 Armis disclosed eleven zero-day vulnerabilities in the IPnet TCP/IP stack of Wind River VxWorks, in all versions since VxWorks 6.5 (a span of roughly thirteen years), with fixes available in the then-current VxWorks 7 release of 19 July 2019. Six of the eleven were critical remote code execution flaws:

- CVE-2019-12256: stack overflow in parsing IPv4 packet IP options.
- CVE-2019-12255, CVE-2019-12260, CVE-2019-12261, CVE-2019-12263: memory corruption from erroneous handling of the TCP Urgent Pointer field.
- CVE-2019-12257: heap overflow in DHCP Offer/ACK parsing in the `ipdhcpc` DHCP client.

The remaining five (CVE-2019-12258, CVE-2019-12259, CVE-2019-12262, CVE-2019-12264, CVE-2019-12265) covered denial of service, logical flaws, and an IGMP information leak. The safety-certification variants (VxWorks 653 and VxWorks Cert Edition) were not affected. Armis later reported that the same IPnet stack had been used, before its 2006 acquisition into VxWorks, by other RTOSes, extending the affected set to products built on ENEA OSE, Green Hills INTEGRITY, ThreadX, Mentor's Nucleus RTOS, ITRON, and IP Infusion's ZebOS.

Assessment lessons:

- The DHCP client flaw is the pattern to remember: a client-side parser, triggered by a response from a server the device chooses to trust (or an attacker positioned to answer first), reachable on devices that expose no listening service at all. "No open ports" is not a network-risk conclusion on an RTOS device.
- The flaws lived in rarely exercised protocol corners (TCP urgent data, IP options, source routing). Stack testing that only exercises the product's happy-path protocols misses exactly the code where these disclosures cluster.

### Ripple20 — Treck TCP/IP (JSOF, 2020)

In June 2020 JSOF disclosed Ripple20: nineteen vulnerabilities in the Treck TCP/IP stack, a commercial embedded stack licensed into products across medical, industrial, enterprise, and consumer sectors (CISA advisory ICSA-20-168-01). Four were critical, including:

- CVE-2020-11896 (CVSS 10.0): improper handling of a length parameter inconsistency in the IPv4/UDP component, remotely exploitable for code execution.
- CVE-2020-11897 (CVSS 10.0): the corresponding IPv6 component flaw, allowing out-of-bounds write.
- CVE-2020-11901 (CVSS 9.0): improper input validation in the DNS resolver, remotely exploitable for code execution.

The remainder ranged across out-of-bounds reads and writes, a use after free (CVE-2020-11900), information exposure in DHCP handling, and denial of service. Fixes were published in Treck TCP/IP 6.0.1.66, but the disclosure's enduring problem is propagation: Treck code is compiled into other vendors' products, sometimes under other names, and many device makers did not know their products contained it.

Assessment lessons:

- Stack provenance is a supply-chain question. The report should name the stack, the evidence for its presence, and whether the product vendor has acknowledged it, because the product vendor may genuinely not know.
- A DNS resolver flaw means the device's own outbound lookups are an attack surface: a lab DNS server answering the device's queries with malformed responses is a legitimate, scoped test setup.

### AMNESIA:33 — four open-source stacks (Forescout, 2020)

In December 2020 Forescout's Project Memoria disclosed AMNESIA:33, thirty-three vulnerabilities across four open-source TCP/IP stacks: uIP, picoTCP, FNET, and Nut/Net (CISA advisory ICSA-20-343-01). Four flaws allowed remote code execution, among them CVE-2020-25111 in Nut/Net's DNS handling and CVE-2020-24338 in picoTCP's domain-name parsing (both CVSS 9.8), and CVE-2020-24336 and CVE-2020-25112 in uIP. Impacts across the set included denial of service, information leak, and DNS cache poisoning. Several of the affected codebases were end-of-life or unmaintained at disclosure, so for products built on them no upstream fix exists to wait for.

Assessment lessons:

- Open-source does not mean maintained. Where the stack is an abandoned codebase, the remediation conversation is about replacement, compensating controls, or vendor patches, and the report should say which.
- These stacks appear inside RTOS products as the networking layer for kernels that ship no stack of their own. Finding "FreeRTOS" or "RIOT" on a device does not close the stack question; uIP and its descendants are exactly the code such products pair them with.

### The 2018 FreeRTOS disclosure set (Zimperium)

In October 2018, Zimperium's zLabs disclosed thirteen vulnerabilities in FreeRTOS's TCP/IP stack (FreeRTOS+TCP) and in the AWS secure connectivity modules, affecting FreeRTOS up to V10.0.1 (with FreeRTOS+TCP) and AWS FreeRTOS up to V1.3.1; the same flaws were present in the WHIS Connect TCP/IP component used by OpenRTOS and SafeRTOS. Four allowed remote code execution (CVE-2018-16522, CVE-2018-16525, CVE-2018-16526, CVE-2018-16528), one was a denial of service (CVE-2018-16523), seven were information leaks (CVE-2018-16524, CVE-2018-16527, CVE-2018-16599, CVE-2018-16600, CVE-2018-16601, CVE-2018-16602, CVE-2018-16603), and one was classed as other (CVE-2018-16598). Patches shipped in AWS FreeRTOS 1.3.2 and in updated WHIS components. Zimperium's later technical write-up stressed a point assessors must copy: FreeRTOS+TCP is highly configurable, some flaws exist only in specific configurations (the impact of CVE-2018-16526, for example, depended on which buffer allocation scheme the build used), so applicability is established per build, not per version number alone.

Assessment lessons:

- Derivatives inherit flaws. A safety-certified derivative's presence in a product is not evidence the product is patched; the disclosure reached SafeRTOS through a shared component.
- Configuration-dependence cuts both ways: do not report a stack flaw as exploitable on a build whose configuration excludes it, and do not clear a build on version grounds when the flaw's configuration conditions are present.

### Working method for stack reconciliation

1. Identify the stack independently of the kernel: from strings and structure in the image, from the product's open-source notices, and from protocol behaviour.
2. Establish the version as precisely as the evidence allows, and record the confidence. Embedded stacks are often vendored without version strings; say so when that is the case.
3. Build the disclosure table for that stack: every published flaw set, the affected versions and configurations, and the fix.
4. Mark each flaw: present and reachable, present but not reachable in this configuration, patched, or indeterminate. Indeterminate is a legitimate mark; a guessed mark is not.
5. Test the reachable set on the lab device within the crash budget, using the original researchers' descriptions as the test design, and record device behaviour per test.

## Memory corruption in tasks

Memory corruption is the dominant bug class on RTOS targets, and its mechanics differ enough from desktop exploitation that the assessment needs its own model.

### Where corruption lands

- Task stacks are the primary target and the primary weapon. Stacks are small (hundreds of bytes to a few kilobytes is normal), adjacent in RAM to other tasks' stacks and kernel structures, and hold saved registers and return addresses. An overflow that would be a footnote on a desktop is, here, a direct path to control of the execution context, and frequently to overwriting the neighbouring task.
- The heap is shared. All tasks allocate from the same heap (or the same few pools), so heap metadata corruption in one task's allocation is a system-wide primitive. Fixed-block pools (ThreadX block pools, FreeRTOS heap schemes, Zephyr memory pools) each have their own metadata layouts; identify the allocator before assessing a heap bug.
- Static buffers in `.bss` and `.data` sit at fixed addresses beside the structures an attacker most wants: credentials, state machines, function-pointer tables, and the network stack's connection state.

### What exploitation looks like here

- Control-flow targets are fixed. With no ASLR and a fully known image (the assessor has the same firmware the fleet runs), return-oriented programming needs no information leak to begin; information leaks matter for reading data, not for finding gadgets.
- A saved stack pointer in a task control block is a high-value target: corrupting it redirects the next context switch's register restore, which is a complete context takeover from a data-only write.
- Interrupt context matters. On Cortex-M class parts, exceptions run on the main stack while tasks run on the process stack; an overflow analysis that ignores which stack a parser's interrupt handler uses will misjudge both reachability and impact.
- Watchdogs shape proof. A corrupted device may reset before the assessor observes the effect; conversely, a payload that does not service the watchdog converts code execution into a reboot loop. Lab proof plans for the watchdog explicitly: observe it, feed it from the proof where legitimate, and never mistake a watchdog reset for a clean rejection of the input.

### Honest mitigation census

For each image, record which of these are actually present, from evidence, per task where they vary:

- Stack overflow checking: enabled, which method, and what the hook or fault handler does.
- Stack canaries from the toolchain: present in which functions (this is checkable in the image by looking for the guard references).
- MPU execute-never on RAM; MPU privilege separation in use.
- Heap asserts and metadata checks compiled in (assert configuration again).
- Fault handlers that log and halt versus handlers that reset silently: the difference decides whether field failures are even visible to the vendor, and belongs in the report.

## IPC objects as attack surface

In a flat system, IPC objects are shared data structures. In a protected system, they are the sanctioned crossings of the boundary. Either way they are where tasks meet, and where input handled by one task becomes authority exercised by another.

### Queues and message queues

- Queues copy fixed-size items by value in FreeRTOS (`xQueueSend()` / `xQueueReceive()`), which bounds the classic overflow risk but creates others: items that are pointers transfer ownership ambiguity (who frees, who validates, what lifetime), and items that are structures with embedded lengths invite the receiver to trust a length the sender never checked.
- Blocking semantics are a denial-of-service surface. A task that blocks forever on a full queue (the default infinite timeout is a common choice) can be stalled by any producer that floods it; a network-facing producer flooding an internal queue is a remote stall of whatever the consumer task does.
- Queue sets, mailboxes, and ThreadX message queues share the model. Zephyr's `k_msgq`, `k_queue`, and `k_fifo` likewise; in Zephyr userspace builds, the object-grant question (which user threads may touch this queue at all) is checked first, and the message-content question second.

### Semaphores, mutexes, and priority inheritance

- Mutexes with priority inheritance (FreeRTOS mutexes created with `xSemaphoreCreateMutex()` inherit; binary semaphores do not) versus plain semaphores used as locks are a classic inversion source. Where a low-priority task holds a resource a high-priority task needs, and a medium-priority task can preempt the holder, the high-priority function misses its deadline: on a real-time system that is a safety-relevant availability finding, provable with a three-task lab harness and timing measurement.
- Counting semaphores used for resource accounting can be given from interrupt context or from the wrong task, inflating the count and admitting more users than the resource supports. Review every give site, not just the take sites.
- Recursive mutex misuse and release-by-non-owner are kernel-checked in some systems and silently accepted in others; the version's documented behaviour is the test oracle.

### Event groups, notifications, and timers

- Event groups and task notifications are small shared state with many writers. A task that sets bits it does not own, or clears bits another task is waiting on, corrupts coordination in ways that look like flaky behaviour rather than a crash; in an assessment, a demonstrated cross-task event manipulation on a claimed-isolated build is an isolation finding.
- Software timers run their callbacks in a timer daemon task's context (in FreeRTOS, the timer service task). A callback that blocks, overruns, or can be made to fire with attacker-influenced arguments affects every other timer in the system, and flooding the timer command queue delays or drops legitimate expiries.
- Direct-to-task notifications used as lightweight signals carry a 32-bit value and a set of action semantics; tasks that use the notification value as a pointer or length without validation hand any notifier a corruption primitive.

### The IPC questions that decide findings

For each IPC object on a path from external input to an effect:

1. Who can write to it, who can read from it, and is that set enforced by a privilege boundary or merely by convention?
2. What does the receiver trust about the message: lengths, pointers, indices, state values? Where is each field validated, if anywhere?
3. What happens at the limits: full queue, empty queue, maximum count, timer flood? Is the behaviour designed, documented, and monitored, or accidental?
4. Can the object be created, deleted, or reset at runtime by a task that should not hold that authority? Object lifetime bugs (use of a deleted queue's handle) are the RTOS analogue of use-after-free and appear wherever handles are passed between tasks.

## Debug and console exposure

Debug interfaces on an RTOS device are not a foothold; they are the whole system. A core halted under a debugger can have any register, any task's stack, and any peripheral examined and modified, and the RTOS has no mechanism to notice.

### UART consoles and shells

- Enumerate what the console actually is: a bootloader prompt, an RTOS shell (Zephyr's shell subsystem, NuttX's NSH, a VxWorks target shell, a vendor CLI), a logging-only output, or an AT-style command parser. These have entirely different authority; the report names the one found, with its command list.
- Zephyr's shell deserves a specific check: it is a subsystem many products enable for development and ship by accident. Its kernel commands alone (for example `kernel threads` and `kernel stacks`) disclose the task map, and products frequently register their own far more powerful commands beside them. Whether the shell is in the production image is determinable from the image itself.
- A VxWorks target shell is a C interpreter with access to any symbol and function in the image; on a kernel-task build, reaching it is equivalent to arbitrary code execution, and it is reported at that severity, not as a "debug feature".
- Authentication on a console is assessed for what it protects: a password prompt whose check can be bypassed by interrupting boot, by a debug attach, or by a second unauthenticated console on another interface protects the prompt, not the device.

### JTAG, SWD, and readout protection

- Determine the port state precisely, in the vocabulary the chip vendor uses: fully open; open for identification only; readout protection at the level that blocks flash reads but permits debug of RAM; or permanently disabled by fuses or option bytes. Each is a different finding (or a credited control).
- Some protections erase flash when an unlock is attempted. Never attempt such an unlock on a device that must remain usable, and never without the separate written approval the scope section requires.
- Record whether the protection is a production state or a lab state: development boards ship open by design, and a finding raised against a dev board's debug port without checking the production unit's state is a false positive the vendor will rightly reject.

### RTOS-aware debugging

RTOS-aware debugging lets the debugger reconstruct the task list from kernel data structures, so the assessor sees the system as the kernel sees it: every task, its state, its stack, and its registers. With OpenOCD, awareness is selected per target with the `-rtos` option; supported values include `FreeRTOS`, `ThreadX`, `Zephyr`, `eCos`, `ChibiOS`, and `auto`. For FreeRTOS targets, OpenOCD needs the symbol `uxTopUsedPriority` present in the image; current FreeRTOS kernels do not define it as a global the debugger can always find, and the standard workaround is to add the documented helper definition to the build (for lab builds) — on a production target, its absence limits awareness but not raw access, and raw access is what the finding rests on.

A representative lab session against a Cortex-M target running FreeRTOS, using an ST-LINK probe:

```tcl
# openocd.cfg additions for RTOS awareness
$_TARGETNAME configure -rtos FreeRTOS
```

```console
$ openocd -f interface/stlink.cfg -f target/stm32f4x.cfg
```

```gdb
(gdb) target extended-remote localhost:3333
(gdb) monitor reset halt
(gdb) info threads
(gdb) thread 3
(gdb) bt
(gdb) thread apply all bt full
(gdb) info registers
```

What the assessor does with the session, in order:

1. Enumerate tasks (`info threads` under awareness, or the kernel's task lists walked manually from the ELF symbols when awareness is unavailable: FreeRTOS exposes its ready and blocked lists as kernel globals, and `vTaskList()` output, where the product itself calls it, gives the same map from the console).
2. Read the MPU configuration registers and the core's privilege state per task context, to test the privilege-model claims against silicon rather than documentation.
3. Dump RAM regions of interest for the secret search, on lab data, and record regions and types rather than values.
4. Demonstrate write authority once, minimally (a lab variable, a GPIO state), to establish that the session is not read-only, then stop: the finding is the access, not an extended manipulation.

## Update and secure-boot integration

An RTOS device's update path is where its long field life is decided. The assessment walks the whole chain, because a strong link beside a weak one is a weak chain.

### The boot chain as found

- Establish the chain from evidence: immutable ROM boot (where the silicon provides it), first-stage bootloader, second-stage or application bootloader (MCUboot is the common open-source choice in the Zephyr and RIOT worlds), and the RTOS image. For each stage, record what it verifies, with what key, stored where.
- MCUboot's model is concrete and testable: application images carry a header and TLV area containing the image hash and a signature; the bootloader holds the public key (or its hash), verifies the signature before booting, and manages two slots with swap modes (swap using scratch, swap using offset/move, or overwrite-only) plus a test-and-confirm flow in which an unconfirmed new image is reverted on the next reset. Each of those behaviours is a test: unsigned image, wrong-key image, corrupted image, unconfirmed image across a reset, and downgrade attempt.
- The development-key trap is specific to MCUboot-based products and worth its own check: MCUboot ships with a sample signing key whose private half is public. A product that never replaced it accepts images signed by anyone. Zephyr's own documentation warns about exactly this; the check is whether the product's key differs from the published sample key.
- Where the bootloader is vendor code instead, the same questions apply with less documentation: what is verified, in what order, and what happens on each failure.

### The update path as found

- Transport is not verification. An update delivered over TLS can still be an unsigned image; an update delivered over plain HTTP to a bootloader that verifies signatures can still be sound. Assess the verification, and report transport separately.
- Anti-rollback is a version comparison somewhere: in the bootloader (MCUboot supports security counters and version checks), in the application, or nowhere. "Nowhere" plus valid signatures still permits reinstalling the oldest signed, known-vulnerable image; that combination is a standard finding.
- The update writer matters: whichever task downloads and stages the image runs with the authority to place bytes in the update slot. In a flat build that authority is universal anyway; in a protected build, staging should be a granted, narrow capability, and the assessment checks whether it is.
- Recovery paths (bootloader serial recovery, USB DFU, vendor service tools) are parallel update paths. MCUboot's serial recovery mode, for example, lets the bootloader itself receive an image over UART; if it is enabled in production, its verification is tested with the same negative packages as the main path.

### Secure-boot failure modes to test

- Signature checked after the image is copied to the boot slot rather than before it is marked valid.
- Hash-only verification presented as signature verification.
- Verification present in the main path, absent in recovery.
- Rollback counter stored in ordinary flash the update itself can rewrite.
- Bootloader itself updatable without verification, converting the root of trust into a writable component.
- Debug access left open, making the entire chain moot: with a halted core, the assessor can simply decline to run the verification.

## Extracting and analysing monolithic RTOS firmware

Most RTOS products ship as one binary: no filesystem, no packages, no per-file boundaries. The analysis method adapts; the questions do not.

### Acquisition recap

Images arrive by the usual routes (vendor update package, console or debug readout, in-circuit or chip-off flash read) under the usual rules: hash on acquisition, preserve the original, analyse copies, and record what each method could not reach (boot ROM, one-time programmable regions, external flash) as coverage gaps.

### First-pass triage

```console
$ file firmware.bin
$ binwalk firmware.bin
$ strings -a firmware.bin | grep -i -E 'freertos|zephyr|threadx|vxworks|riot|nuttx'
$ strings -a firmware.bin | grep -i -E 'assert|config|version' | head -50
```

- Entropy and layout: locate the vector table (on Cortex-M, the first word is the initial stack pointer, typically the top of SRAM, and the second is the reset handler address in flash; this pair is the most reliable single fingerprint that an unknown blob is a Cortex-M image and reveals its load base).
- RTOS fingerprints: kernel banner and version strings; assertion strings carrying source file paths from the kernel build (FreeRTOS asserts name their source files; Zephyr images carry subsystem and shell command strings); task names, which developers choose descriptively and which therefore map the product's functions.
- Stack fingerprints: the bundled components announce themselves the same way — TCP/IP stack banners, TLS library strings, filesystem and bootloader strings. Collect them all before concluding which stack reconciliation table applies.

### Task and structure recovery

- With an ELF (vendor SDK builds, debug units, update packages that carry ELF): symbols name the kernel objects directly. Task control blocks, queue structures, and the scheduler's lists can be read with the debugger or a script, and the task map is exact.
- With a raw binary: load it at the base the vector table implies, let the disassembler's auto-analysis run, then find the kernel by its structures: the current-task pointer global, the ready lists, and the distinctive shapes of the context switch (on Cortex-M, the PendSV handler's register save/restore pattern) identify the scheduler, from which task structures can be walked.
- Configuration recovery from the image: constants and code paths reveal what strings cannot — whether stack checking code is present in the context switch, whether assert macros compiled to real checks or to nothing, which heap implementation was linked, and which optional stack features (DNS, DHCP client, LLMNR, mDNS responders) the network code contains. Each recovered setting is labelled with how it was recovered.

### What the offline analysis must produce

1. The RTOS identification, with version and confidence.
2. The configuration census: privilege model, MPU state, stack checking, asserts, heap scheme, debug features compiled in.
3. The task map: names, entry points where known, priorities where recoverable, and the input paths reaching each task.
4. The component inventory: network stack and version, TLS library, bootloader, filesystem, and third-party libraries with published vulnerability records.
5. The credential and key inventory: locations and types, load paths traced (a key in an example blob the product never loads is inventory, not a finding).
6. The update-mechanism description: package format, verification steps as coded, rollback behaviour as coded.

## Lab methodology: emulation and hardware-in-the-loop

### What emulation can and cannot do

- QEMU supports a small set of microcontroller boards (the `mps2-an385` machine, a Cortex-M3 FPGA prototyping platform, is the usual FreeRTOS and Zephyr emulation target; Zephyr's `qemu_cortex_m3` board target exists for the same purpose). An RTOS image built for one of those boards, or a product whose code can be rebuilt for one, can run under emulation with working scheduling, timers, and in some setups networking.
- A product image built for the product's own board almost never runs under QEMU: the peripherals differ, the memory map differs, and the image's drivers touch hardware QEMU does not model. Claims that a firmware was "tested in emulation" must name the board target and what was stubbed; an emulation that stubs the network peripheral cannot evidence network parser behaviour.
- User-mode emulation of extracted code fragments (running a single parser function against crafted inputs under a harness) is a valid triage technique for crash finding, with the standing caveat that the RTOS's allocator, alignment, and endianness environment must be reproduced faithfully, and any crash found is reproduced on hardware before it is reported as a device finding.
- Full-system emulation frameworks that model the product's specific SoC exist in research and vendor contexts; where one is used, the report states its provenance and its known fidelity limits, the same as for any other tool.

### Hardware-in-the-loop as the ground truth

- The reference setup: the lab device on controlled power (so crashes and interrupted updates are recoverable and resets are observable), a debug probe attached, a UART tap logging continuously, and a lab network on which the assessor controls the servers the device talks to (DHCP, DNS, time, update, and the product's cloud endpoint stand-in where feasible).
- Continuous logging is what converts "the device misbehaved" into evidence: boot banners show reset reasons and uptime, fault handlers print register dumps on many builds, and the sequence of the crafted input, the log, and the reset is the finding's timeline.
- Crash accounting: every crash is logged against the crash budget, with the input that caused it preserved. A parser crash that reproduces deterministically is triaged (fault type, faulting address, task context from the debug probe) before further fuzzing spends more of the budget.
- State hygiene: lab devices accumulate state (staged updates, modified configuration, filled logs). Between test series, restore the device to the recorded starting image and configuration, or record why the current state is the new baseline.

## Tooling

> [!TIP]
> Tools are listed by the job they do. Every tool here is used against lab devices and images obtained under the engagement's authorization.

| Job | Tools and notes |
|---|---|
| Image triage | `binwalk` for embedded structure, `strings` and `xxd` for fingerprints and vector-table inspection, a hex editor for manual layout work |
| Disassembly and structure recovery | Ghidra or IDA Pro with the correct processor module (ARMv7-M / ARMv8-M for Cortex-M targets); load raw images at the base derived from the vector table; ELF images load directly |
| Debug and RTOS awareness | OpenOCD with the target's configuration and `-rtos` awareness where symbols allow; vendor probes (ST-LINK, J-Link, CMSIS-DAP) as the board requires; GDB (the multi-architecture build) as the client |
| Console access | A UART adapter at the measured voltage level and a terminal that logs continuously (for example `picocom` or `minicom` with logging enabled) |
| Network parser testing | A lab network with controlled DHCP/DNS/update servers; Scapy for crafting the malformed packets the disclosure record calls for; Wireshark for capture and for proving exactly what was sent |
| Emulation | QEMU (`qemu-system-arm`) for the board targets it actually supports; function-level harnesses for parser triage, with hardware reproduction before reporting |
| Configuration review | The RTOS's own build artefacts where obtainable: FreeRTOS `FreeRTOSConfig.h`, Zephyr's resolved `.config` and device-tree output, NuttX's `defconfig`; these are evidence when they come from the product build and hypotheses when they come from an SDK example |
| Update testing | The product's own update tooling for the happy path; a hex editor and the package format documentation for building the defective packages the negative tests require |

Crafting a targeted packet with Scapy, for the URGENT/11 class of tests (TCP urgent-pointer handling), looks like this in the lab:

```python
from scapy.all import IP, TCP, Raw, send

# TCP segment with the URG flag set and an urgent pointer of zero:
# the field combination behind CVE-2019-12255 on affected IPnet builds.
pkt = IP(dst="192.0.2.50") / TCP(dport=23, flags="U", urgptr=0) / Raw(b"A")
send(pkt)
```

The packet is a test design, not a verdict: it is sent only to the lab device, within the crash budget, and the device's logged behaviour is the result.

## Evidence & reporting

### The evidence standard for RTOS findings

A finding is complete when it records:

- Device and image identity: model, board revision, image hash, and how the image was obtained.
- RTOS identity: name, version, derivative, and the evidence for each, with confidence where identification was inferential.
- Configuration facts the finding depends on: privilege model in use, MPU state, stack checking, assert behaviour, stack and version — each with how it was established.
- The access required: network adjacency, a lab account, console access, debug access, or physical possession, stated exactly.
- The observed behaviour: logs, fault dumps, task maps, and timings, tied to the exact inputs that produced them.
- The effect, at the level proven: this task, this device, this configuration. Fleet and product-line effects are stated as inferences and labelled with what would confirm them.

### Writing the privilege-model finding

The characteristic report error in this domain is rating a flat system's bug as if a boundary had been crossed. Use this discipline:

- On a flat build, the finding is "external input reaches a memory bug in task X; the system has no containment, so the impact is the whole device". Do not write "privilege escalation" — there was no privilege to escalate from.
- On a protected build, name the boundary the proof crossed or failed to cross. A bug contained in an unprivileged task, causing a task fault and a system reset, is an availability finding plus a credited control; the same bug escaping through an unvalidated syscall or an over-broad memory grant is an isolation failure, and the report identifies the specific mechanism.
- Where a vendor claims a protection the shipped build does not enable, the finding is the gap between claim and build, evidenced from the image — often the most actionable finding in the report.

### Severity calibration

- Remotely exploitable memory corruption in a network stack parser on a flat build: critical. It is unauthenticated code execution on the whole device, at fixed addresses, identical across the fleet.
- The same bug in a stack the product's configuration does not compile in, or a parser the product cannot reach: not a finding about this product; record it in the reconciliation table as not-applicable, with the configuration evidence.
- Debug access on a production unit: severity follows what the session can do and what reaching the port requires (enclosure opening, board access). It is reported as full device compromise requiring physical access, not minimised as a "debug feature" and not inflated into a remote issue.
- Priority inversion and IPC stalls: severity follows the function stalled and the measured delay under the documented lab setup, not the theoretical worst case.
- A watchdog that reliably converts memory corruption into a clean reset is a mitigating fact for exploitation and an aggravating fact for availability (a remotely triggerable reboot loop); report both sides.

### Retest support

Close each finding with the retest recipe: the image identity to retest against, the configuration values that must change, the exact inputs or session steps to repeat, and the behaviour that would show the control now holds. RTOS fixes are configuration and component changes as often as code changes, and the retest must check the shipped build again, not the source tree.

## Defence notes

These notes are written for the product team receiving the report. Every control named here is a real, documented option in the system it is attributed to; none of them is a generic exhortation.

### FreeRTOS

- Keep `configASSERT` defined in production builds, with a handler that records the failure and resets safely. The documented form disables interrupts and halts:

  ```c
  #define configASSERT( x ) \
      if( ( x ) == 0 ) { taskDISABLE_INTERRUPTS(); for( ;; ); }
  ```

  An assert compiled out in production converts kernel-detected misuse into silent corruption.
- Enable stack overflow checking at method 2 during development and keep it wherever the context-switch cost is affordable:

  ```c
  #define configCHECK_FOR_STACK_OVERFLOW  2
  #define configUSE_MALLOC_FAILED_HOOK    1
  ```

  Method 1 checks only that the stack pointer remains in range at switch time; method 2 also checks the pattern written at the end of each stack, catching overflows that come and go between switches. Implement `vApplicationStackOverflowHook()` to log the task name (its second argument) before halting, and monitor `uxTaskGetStackHighWaterMark()` per task to size stacks from measurement rather than guesswork.
- Use an MPU port and run network-facing and parser tasks unprivileged via `xTaskCreateRestricted()`, with the minimum region grants. Treat every task left privileged as a documented decision.
- Choose the heap implementation deliberately: the schemes differ in determinism, coalescing, and whether allocation can draw on the same memory tasks use; record the choice in the security file for the product.
- Track FreeRTOS+TCP (or whichever stack is paired with the kernel) as a separately versioned component with its own disclosure watch; the 2018 set is the standing example of why.

### Zephyr

- Build production images with `CONFIG_USERSPACE=y` where the hardware supports it, place parser and protocol threads in their own memory domains, and grant kernel objects per thread with `k_thread_access_grant()` on a least-privilege basis.
- Enable `CONFIG_HW_STACK_PROTECTION=y` so stack overflows fault at the guard instead of corrupting neighbours, including for supervisor threads.
- Audit the resolved configuration of the shipped build, not the project's `prj.conf` intentions: subsystems such as the shell (`CONFIG_SHELL`) and debug features should be off in production unless they are the product's documented interface, and if the shell ships, it ships privileged — protect it accordingly.
- Use MCUboot with a product-owned signing key (never the sample key), a swap mode with revert, and version or security-counter anti-rollback; confirm new images from the application so a bad update reverts automatically.

### ThreadX

- Where isolation is a product claim, structure the application as ThreadX Modules with memory protection enabled, and audit the Module Manager's shared-region configuration; where the product is monolithic, do not let module-based claims appear in its security documentation.
- Version the middleware (NetX / NetX Duo, FileX, USBX) alongside the kernel in the product's component inventory; the stack is part of the kernel's disclosure surface in practice.

### VxWorks

- Prefer RTP-based designs on MMU hardware for components that parse untrusted input, so a stack or parser compromise is confined to a process; where kernel tasks are unavoidable, treat the IPnet disclosure history as the patching baseline and confirm the product's stack build against it.
- Remove or authenticate the target shell and debug agent in production builds; on a kernel-task system they are equivalent to unauthenticated root.

### NuttX and RIOT

- NuttX: choose the protected or kernel build for products whose threat model includes a hostile parser, and accept the engineering cost deliberately; on flat builds, treat NSH exposure exactly like any other privileged shell.
- RIOT: assume the flat model in the threat model, keep the network stack's enabled features minimal (each enabled GNRC option is parser surface), and where SUIT-based updates are used, verify the manifest signature checks are enforced by the bootloader path that actually boots the image.

### Cross-cutting

- Maintain a component inventory (kernel, stack, TLS, bootloader, third-party libraries) with versions, and a disclosure watch against it. URGENT/11, Ripple20, and AMNESIA:33 were all, in part, failures of inventory: vendors who did not know what they shipped.
- Make fault behaviour a designed feature: log the faulting task and registers to persistent storage before reset, so field crashes are diagnosable and attack attempts are visible.
- Decide the debug story before production: locked, authenticated, or open-with-justification, implemented in the production build's fuses and option bytes, and verified on a production unit.
- Keep the lab build and the production build's security-relevant configuration diffable, and review the diff at release. Most findings in this skill's domain are, at root, a diff nobody read.

## Common mistakes

- Assessing an RTOS target with a process-model mindset: reporting "privilege escalation" on a flat build, or asking what user a task runs as when tasks have no users.
- Identifying the kernel and stopping, leaving the network stack — the component with the disclosure record — unidentified.
- Citing a stack disclosure against a product without checking the affected versions and the build's configuration, or clearing a product on version grounds while the vulnerable configuration is present.
- Reporting a configuration from vendor documentation, an SDK example, or a debug build as if it were the production build's configuration.
- Crediting an MPU with process isolation: it provides neither separate address spaces nor task-lifetime independence, and on many builds a contained fault still resets the device.
- Treating "no listening ports" as a network-risk conclusion while the device runs a DHCP client, a DNS resolver, and an mDNS responder, each of them a parser of untrusted input.
- Conflating a watchdog reset with a clean rejection, and closing a parser test as "handled correctly" when the device actually crashed and rebooted.
- Raising a debug-port finding from a development board without checking the production unit's protection state.
- Testing the main update path's signature checks and assuming the recovery path enforces the same ones.
- Leaving lab state behind: a staged test image, a modified configuration, or an enabled console on a device that leaves the lab.

## Worked walkthrough

End-to-end configuration audit of a tester-owned FreeRTOS lab
build: extract the compile-time security posture from the build
artifacts, prove which protections are actually enabled, and turn
the gaps into findings with retest criteria. Everything runs on
the workstation against files you built; no device is touched.

> [!CAUTION]
> **Authorization gate.** Firmware and configuration files come
> from the engagement record. Auditing a vendor binary you have
> no right to analyse is out of scope even though it is offline.

### Step 1 — Assemble the lab artifacts

```bash
mkdir -p rtos-lab && cd rtos-lab
cat > FreeRTOSConfig.h <<'EOF'
#define configUSE_MPU_WRAPPERS          0
#define configENABLE_MPU                0
#define configCHECK_FOR_STACK_OVERFLOW  0
#define configUSE_MALLOC_FAILED_HOOK    0
#define configASSERT(x)                 ((void)0)
#define configTOTAL_HEAP_SIZE           ( 32 * 1024 )
#define configMAX_PRIORITIES            7
EOF
printf 'FreeRTOS V10.4.6\npxCurrentTCB\nvTaskList\nLAB-MARKER\n' > firmware.strings
ls -l
```

This lab configuration is deliberately weak: no MPU, no stack
overflow checking, asserts compiled out. The audit must find
exactly that, mechanically.

### Step 2 — Audit the configuration mechanically

Save as `audit_rtos.py`. It parses the defines, evaluates each
protection, and emits a finding-shaped report instead of prose
impressions.

```python
import re
import sys

CHECKS = [
    ("configENABLE_MPU", "MPU isolation enabled",
     "Tasks share one address space; one bug reaches the kernel"),
    ("configUSE_MPU_WRAPPERS", "MPU syscall wrappers enabled",
     "Kernel API callable without privilege mediation"),
    ("configCHECK_FOR_STACK_OVERFLOW", "Stack overflow checking on",
     "Task stack overruns corrupt neighbours silently"),
    ("configUSE_MALLOC_FAILED_HOOK", "Malloc-failed hook on",
     "Heap exhaustion fails silently inside tasks"),
]

def parse_defines(path):
    defines = {}
    pattern = re.compile(r"#define\s+(\w+)(?:\([^)]*\))?\s+(.+?)\s*$")
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = pattern.match(line.strip())
            if m:
                defines[m.group(1)] = m.group(2)
    return defines

def main(config_path, strings_path):
    defines = parse_defines(config_path)
    findings = []
    for name, label, impact in CHECKS:
        value = defines.get(name, "absent")
        enabled = value not in ("0", "absent")
        status = "OK  " if enabled else "GAP "
        print(f"[{status}] {label}: {name} = {value}")
        if not enabled:
            findings.append((label, impact))
    assert_def = defines.get("configASSERT", "absent")
    if "void" in assert_def:
        print(f"[GAP ] configASSERT compiled out: {assert_def}")
        findings.append(("Assertions disabled",
                         "Kernel invariant checks removed in release"))
    with open(strings_path, encoding="utf-8", errors="replace") as fh:
        strings = fh.read()
    for symbol in ("pxCurrentTCB", "vTaskList"):
        present = symbol in strings
        print(f"[{'INFO' if present else 'OK  '}] symbol {symbol}: "
              f"{'present (debug/RTOS-aware tooling can attach)' if present else 'absent'}")
    print(f"\n{len(findings)} configuration findings:")
    for label, impact in findings:
        print(f"  - {label}: {impact}")
    return 1 if findings else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
```

```bash
python3 audit_rtos.py FreeRTOSConfig.h firmware.strings
echo "exit code: $?"
```

Expected: four `GAP` lines, the assert gap, both symbols flagged
`INFO`, five findings listed, exit code 1. The exit code is the
point: this audit can gate a build pipeline, not just fill a
report appendix.

### Step 3 — Corroborate against the binary, not just the header

A header describes intent; the shipped image describes reality.
On a real lab build, cross-check three ways before reporting:

| Claim | Header evidence | Binary evidence |
|---|---|---|
| MPU off | `configENABLE_MPU 0` | No MPU region programming in startup code |
| Overflow check off | `configCHECK_FOR_STACK_OVERFLOW 0` | No stack-overflow hook symbol |
| Version | Release notes | Version string in the image |
| Debug symbols | Build flags | `pxCurrentTCB` and friends in the symbol table |

Where header and binary disagree, the binary wins and the
disagreement itself is reported: it means the analysed source is
not what shipped.

### Step 4 — Finding and retest

| Stage | Content |
|---|---|
| Evidence | `audit_rtos.py` output, config hash, strings excerpt |
| Finding | MPU, overflow checking, and asserts all disabled |
| Path | Any task memory bug → kernel and peer tasks, unchecked |

Retest criterion: rerun the audit against the fixed build's
artifacts; exit code 0, with each previously-gap define enabled
or explicitly risk-accepted by the owner in writing.

## Self-check

Before closing an engagement using this skill, confirm every item:

- [ ] Authorization record completed, naming device identity, RTOS identity, approved layers, crash budget, and safety limits, before any active step.
- [ ] RTOS identified with version and derivative, and the evidence and confidence for the identification recorded.
- [ ] Network stack identified independently of the kernel, with its version and provenance recorded.
- [ ] Configuration census completed from the shipped image or product build artefacts: privilege model, MPU state, stack checking, asserts, heap scheme, compiled-in debug features.
- [ ] Task map produced, with the input paths from each external interface to the tasks that consume it.
- [ ] Privilege-model claims tested against the device or image, with cross-task and kernel-object access results recorded either way.
- [ ] Stack reconciliation table completed: every published flaw set for the identified stack marked present-and-reachable, present-but-unreachable, patched, not-applicable, or indeterminate, with evidence.
- [ ] Parser and IPC tests run within the crash budget, every crash logged with its exact input, and watchdog behaviour distinguished from clean rejection.
- [ ] Debug and console results recorded per state reached (identify, read, write, execute), on the production build or with the lab/production difference stated.
- [ ] Update path tested with packages defective in exactly one respect each, on main and recovery paths, including downgrade and interruption behaviour.
- [ ] Emulation claims, if any, name the board target and the stubbed components; device findings rest on hardware reproduction.
- [ ] Credentials and keys referenced by location and type only, tested solely against lab systems in scope.
- [ ] Findings written with image identity, configuration facts, access required, observed behaviour, and effect at the level proven, with fleet claims labelled as inferences.
- [ ] Effective controls credited where they blocked, faulted, or detected a technique.
- [ ] Device restored to its starting image and configuration, or the new baseline recorded; lab accounts, servers, and staged images removed.

## Sources & references

Disclosure research — what bundled stacks actually shipped:

- Armis, *URGENT/11* (2019) — eleven IPnet flaws in VxWorks,
  CVE-2019-12255 through CVE-2019-12265, affecting versions since
  6.5; the canonical case of a stack flaw becoming device takeover.
  https://www.armis.com/urgent11/
- JSOF, *Ripple20: 19 Zero-Day Vulnerabilities Amplified by the
  Supply Chain* (2020), with CISA advisory ICSA-20-168-01 — Treck
  TCP/IP flaws CVE-2020-11896 through CVE-2020-11914, fixed in
  Treck 6.0.1.66; why stack provenance matters more than the RTOS
  name on the datasheet.
  https://www.jsof-tech.com/ripple20/
- Forescout Research Labs, *AMNESIA:33* (2020), Project Memoria,
  with CISA advisory ICSA-20-343-01 — thirty-three flaws across
  uIP, picoTCP, FNET, and Nut/Net.
  https://www.forescout.com/blog/amnesia33-forescout-research-labs-finds-33-new-vulnerabilities-in-open-source-tcp-ip-stacks/
  https://us-cert.cisa.gov/ics/advisories/icsa-20-343-01
- Zimperium zLabs (Ori Karliner), *FreeRTOS TCP/IP Stack
  Vulnerabilities* (2018) — thirteen flaws, CVE-2018-16522 through
  CVE-2018-16603, in FreeRTOS+TCP and AWS secure connectivity
  modules, including their configuration dependence.
  https://zimperium.com/blog/freertos-tcpip-stack-vulnerabilities-details

Kernel and isolation documentation — what protection is available
to enable, per RTOS:

- FreeRTOS, *FreeRTOS-MPU* chapter of the kernel book — task
  privilege, `xTaskCreateRestricted()`, `MemoryRegion_t`, region
  alignment constraints, and stack overflow checking
  (`configCHECK_FOR_STACK_OVERFLOW`, `uxTaskGetStackHighWaterMark()`).
  https://docs.freertos.org/media/MPU_Chapter.pdf
- Zephyr Project, *User Mode* documentation — threat model,
  memory domains and partitions, `CONFIG_USERSPACE`,
  `k_thread_access_grant()`, `k_thread_user_mode_enter()`, and
  hardware stack protection.
  https://docs.zephyrproject.org/3.7.0/kernel/usermode/overview.html
- Eclipse ThreadX documentation — ThreadX Modules and memory
  protection; the Express Logic, Azure RTOS, and Eclipse ThreadX
  lineage that explains which documentation matches a given build.
  https://threadx.io/
- Apache NuttX documentation, *OS Design* — flat, protected, and
  kernel builds (`CONFIG_BUILD_FLAT`, `CONFIG_BUILD_PROTECTED`,
  `CONFIG_BUILD_KERNEL`) and what boundary each actually creates.
  https://nuttx.incubator.apache.org/docs/latest/os/index.html
- Wind River VxWorks documentation (real-time processes, IPnet)
  and QNX Neutrino architecture documentation (microkernel,
  message passing) — the contrast cases for privilege models;
  consult the vendor documentation for the exact release in scope.

Boot, update, and debug tooling:

- MCUboot project, *Design* documentation — image header and TLV
  area, hash and signature TLVs, slot and swap modes,
  test-and-confirm revert, and signing-key management.
  https://docs.mcuboot.com/design.html
- OpenOCD, *User's Guide: GDB and OpenOCD, RTOS Support* — the
  `-rtos` target option, supported kernels, and the symbols each
  RTOS must export for thread-aware debugging.
  https://openocd.sourceforge.io/doc/html/GDB-and-OpenOCD.html

> [!NOTE]
> Disclosure entries prove a flaw class existed in a stack
> version; they do not prove a given device is vulnerable.
> Configuration, compile-time options, and vendor backports decide
> that, and the report must say which were checked.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

rtos-security - identify the RTOS in a firmware image.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/rtos_security.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py rtos-security --help
```

Sinopsis: `usage: rtos_security [-h] [--evidence EVIDENCE] image`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py rtos-security memory.raw
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py rtos-security --evidence ./evidence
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
