---
name: keylogger-development
description: Develop, test, and detect keylogging and input-capture techniques for authorized red-team engagements, lab research, and detection validation framed by MITRE ATT&CK T1056.001.
---

# Keylogger Development

Build, test, and document input-capture tradecraft in an authorized lab so credential exposure can be proved, measured, and defended against.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Keylogging is the capture of keyboard input, and by extension related input events, on a system where the operator has a legitimate reason to observe that input.
In MITRE ATT&CK it is catalogued as T1056.001, Input Capture: Keylogging, a sub-technique of T1056 under the Collection and Credential Access tactics.
That framing matters: the same capture can serve collection of typed content or harvesting of credentials entered at a prompt, in a browser, or in a privileged tool.

This skill treats keylogging as authorized red-team tradecraft only. The legitimate purposes are narrow and concrete:

- Proving, in a controlled engagement, that endpoint controls do not detect or block a documented capture technique.
- Measuring what a capture actually yields in a lab, including its limits around virtual keyboards, password managers, and multi-factor authentication.
- Giving detection engineers a known, documented test case with ground truth, so a sensor or analytic can be validated honestly.
- Supporting forensic and incident-response training with reproducible artefacts rather than live samples.

Three properties separate a professional lab exercise from misuse:

- Capture is bounded: only the named test accounts, test windows, and test applications defined in the scope record are observed.
- Captured material is treated as sensitive from the first byte: encrypted at rest, access-logged, and destroyed on schedule.
- Every technique is paired with its detection surface, so the output of the work is a defensive improvement, not only a proof.

Examples in this skill are conceptual descriptions and short illustrative shapes that name real, documented platform APIs.
They are not complete deployable implants, and they must not be turned into tools against systems outside the recorded scope.

The working discipline is simple:

1. Record authorization before any capture code runs anywhere.
2. Prove the technique against synthetic input you generated.
3. Measure reliability, visibility, and detection as first-class results alongside the captured text itself.
4. Report in a chain a reviewer can check, then destroy the logs.

> **The principle:** A capture characterized across logon sessions, input methods, protected processes, and sensor configurations, with its blind spots named, is a finding.

A capture that works once against a developer typing a test string is a hypothesis.
## When to use

Use this skill when:

- An authorized red-team engagement explicitly includes input capture in its rules of engagement.
- A purple-team exercise needs a documented T1056.001 test case to validate endpoint detection and response coverage.
- A detection engineer needs ground-truth capture telemetry to tune an analytic, a Sysmon configuration, or an ETW consumer.
- A credential-hygiene review must demonstrate, in a lab, why reusable passwords typed on a shared workstation are exposed.
- A product security review must test whether an application that handles secrets is observable by ordinary user-mode capture techniques.
- Incident-response training needs a controlled capture artefact to practise scoping, log handling, and eradication steps.
- A research task compares capture techniques by privilege required, reliability, and detectability on current builds.

Do not use this skill when:

- There is no written authorization naming input capture, even if general penetration testing was approved.
- The target device is shared, personal, or used by anyone who has not consented within the engagement record.
- The goal is to obtain a real person's credentials, messages, or private content for any reason outside the scope record.
- A less invasive proof, such as a canary credential typed by the tester alone, would provide the same evidence.
- The platform, build, or sensor stack is unknown and cannot be obtained from the owner, so results could not be interpreted.
- Legal review is required by the jurisdiction or sector and has not been completed and recorded.

If the use case is unclear, stop at the design and detection discussion stage and clarify scope before building anything.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No hook is installed, no driver is loaded, no tap is created, and no input is captured until the record below is complete. Input capture is among the most intrusive techniques in a red-team programme because it collects content indiscriminately by default; the scope record is what makes it discriminate.

Record these fields in the engagement notes:

| Field | What to record |
|---|---|
| Owner | Person or team that owns the target systems |
| Permission | Written authorization, ticket, or rule-of-engagement reference explicitly naming input capture |
| Legal review | Reviewer and date, where sector or jurisdiction requires it |
| Target | Hostname, build, edition, and sensor versions in scope |
| Test accounts | Synthetic or tester-owned accounts whose input may be captured |
| Applications | Named applications and windows in scope for capture |
| Technique | Named capture method or methods approved for the test |
| Privilege | User-mode, elevated, or kernel-mode, as approved |
| Environment | Lab host, VM, or engagement workstation identifier |
| Allowed actions | Build, install locally, capture synthetic input, observe telemetry, or observe only |
| Forbidden actions | Capturing real user input, real credentials, personal devices, out-of-scope applications |
| Data handling | Encryption, storage location, access list, and destruction date for captured logs |
| Time window | Start and end of the authorized testing window |
| Stop conditions | Real user input observed, sensor alert requiring triage, instability, or scope doubt |
| Contacts | Who to notify on a stop condition or unexpected capture |

Authorization rules:

- Work only on systems and accounts named in the record.
- Type only synthetic test strings and canary credentials that you created for the test; never solicit real input.
- If real input is captured by accident, stop, quarantine the log, notify the contact, and record the incident.
- Keep capture code and logs inside the named lab environment; never sync either to personal or shared storage.
- Do not bypass a platform permission prompt by social means; a denied permission is a result, not an obstacle to defeat.
- Do not test kernel-mode capture on a host that also serves other users or workloads, even inside the time window.
- Treat engagement rules as scope: time limits, named hosts, and any prohibition on credential access all bind the work.

> [!WARNING]
> Scope changes require a new record, not an edit in place. Note what changed, who approved it, and when. In particular, moving from user-mode to kernel-mode capture, or from synthetic input to any broader capture, is always a new authorization decision, never a minor variation.
## Workflow

```mermaid
flowchart TD
    A["1 · Define the proof"] --> B["2 · Characterize the target"] --> C["3 · Select the technique"] --> D["4 · Build a test harness"] --> E["5 · Implement the capture in the lab"] --> F["6 · Test reliability and blind spots"] --> G["7 · Observe the detection surface"] --> H["8 · Handle, encrypt, and review captured data"] --> I["9 · Compare and, if scoped, repeat per technique"] --> J["10 · Package, report, and clean up"]
```

### Phase 1 - Define the proof

1. State in one sentence what the capture test must prove.
2. Choose the smallest observable success marker, such as a known synthetic string appearing in the test log.
3. Prefer markers you type yourself, on a test account, in a named test application, inside the lab.
4. Reject markers that require another person's input, a real credential, or capture outside the named application.
5. Write down the failure markers too: no events, partial events, wrong window attribution, or sensor block.

Exit criteria: the proof, success marker, and failure marker are written before any code is written.

### Phase 2 - Characterize the target

1. Identify operating system, build, edition, and patch level.
2. Identify session model: console, remote desktop, virtual desktop, or fast user switching in use.
3. Record the endpoint sensor, its version, and its policy.
4. Record input methods in use: physical keyboard, on-screen keyboard, IME composition, and accessibility tools.
5. Record protected surfaces: secure desktop, credential UI, and any application with input isolation.
6. Note the privilege the test is approved to run with.
7. Enumerate what must not be captured on this host.

Exit criteria: a target sheet exists with build, session, sensor, input methods, protected surfaces, and privilege.

### Phase 3 - Select the technique

1. List candidate techniques that fit the target sheet.
2. Score each by privilege required, session coverage, window attribution quality, and known detection surface.
3. Prefer the least privileged technique that proves the point.
4. Record why more invasive candidates were rejected.
5. Confirm the chosen technique is named in the scope record.
6. Plan the detection observation for the same technique.

Exit criteria: one primary technique and one fallback are chosen, justified, and matched to a detection observation plan.

### Phase 4 - Build a test harness

1. Build a minimal local harness that generates synthetic input on a schedule or on tester command.
2. Add a dedicated test window that is the only intended capture target, clearly titled as a lab window.
3. Add logging for capture start, stop, event counts, and the foreground window title at each event batch.
4. Test the harness with capture disabled to confirm the input generator itself behaves as expected.
5. Snapshot the harness and target so tests are repeatable.
6. Verify the log store is encrypted and access-logged before any real capture run takes place.

Exit criteria: the harness generates known input, the log store is protected, and a disabled run produces an empty log.

### Phase 5 - Implement the capture in the lab

1. Start with the smallest capture that reaches the marker.
2. Add window and process attribution before adding content.
3. Handle shift state, dead keys, and IME composition explicitly; record where the technique cannot do so.
4. Add an automatic stop at the end of the time window.
5. Add a visible local indicator during lab runs, unless the scope explicitly approves a detection-blind run and records who approved it and for how long.
6. Review the code once for accidental out-of-scope capture paths, such as global capture where window-scoped capture was approved.

Exit criteria: the capture records the synthetic marker with correct attribution and stops on schedule without assistance.

### Phase 6 - Test reliability and blind spots

1. Run the capture against the synthetic input at least ten times and record the completeness rate per run.
2. Vary one condition at a time: fast typing, auto-repeat, modifier combinations, punctuation, and non-Latin layouts.
3. Test the named blind spots: on-screen keyboard, password manager auto-fill, secure desktop, and elevated windows observed from a non-elevated capture.
4. Test session transitions: lock, unlock, user switching, and remote session connect and disconnect.
5. Keep every failing case; failures define the technique.
6. Record CPU and polling cost where the technique polls.

Exit criteria: a reliability table exists with blind spots labelled as observed, not assumed.

### Phase 7 - Observe the detection surface

1. Collect endpoint telemetry for the full run window.
2. Record which events the sensor generated, with timestamps correlated to the capture log on a shared clock.
3. Check operating-system telemetry channels named in the Techniques section for matching records.
4. Note what a behavioural analytic would see: process tree, loaded modules, handle access, and timing patterns.
5. Repeat the run with sensor policy at its production setting if the first run used a lab policy.
6. Separate "not detected" from "not collected" in the notes; they are different findings with different fixes.

Exit criteria: every run has a paired detection record, even if that record is an explicit statement that nothing fired.

### Phase 8 - Handle, encrypt, and review captured data

1. Confirm the log was encrypted at rest from creation.
2. Review the log only inside the lab, only for the synthetic markers and any accidental-capture incident.
3. Redact the working notes: report counts, windows, and completeness, not the typed content itself, wherever the finding can be proved without quoting content.
4. Log every access to the capture store with reviewer and time.
5. If a canary credential was used, rotate or retire it even though it was synthetic, and record that it was retired.

Exit criteria: the evidence needed for reporting is separated from raw captured content, and raw content has a destruction date.

### Phase 9 - Compare and, if scoped, repeat per technique

1. If the scope names more than one technique, repeat Phases 5 to 7 per technique without reusing assumptions.
2. Build the comparison table from measured results only.
3. Note where two techniques differ in privilege, reliability, attribution, and detection on this exact build.
4. Do not generalize a comparison beyond the builds tested.

Exit criteria: a comparison table exists that a reviewer can trace back to individual run logs.

### Phase 10 - Package, report, and clean up

1. Freeze the capture source or configuration tested; hash it.
2. Save target sheet, run logs, detection records, and the reliability table together in the scoped storage.
3. Write the finding using the evidence format in this skill.
4. State limits: builds tested, techniques not tested, and blind spots that remain unmeasured.
5. Uninstall the capture, remove hooks or taps, and unload any test driver as the scope directs.
6. Destroy raw captured logs on the recorded date and record the destruction with a witness or a system log reference.

Exit criteria: a reviewer can reproduce the result from the saved materials, and no capture mechanism or raw log remains outside the scoped storage and schedule.
## Techniques

### Framing: MITRE ATT&CK T1056.001

| Element | Value or note |
|---|---|
| Technique | T1056 Input Capture |
| Sub-technique | T1056.001 Keylogging |
| Tactics | Collection, Credential Access |
| Typical data sources | Process monitoring, loaded modules, API and syscall monitoring, file and registry monitoring, sensor telemetry |
| Core question | What input was observable, from which session and window, by code running at what privilege |

ATT&CK is a framing, not a permission slip and not a detection guarantee.
A technique mapped to T1056.001 may be collected by one sensor and invisible to another; the lab run decides what is true for the build and policy under test.

### Conceptual lab walkthrough

The walkthrough below ties the workflow and techniques together in one bounded exercise. It is a design to execute in your own lab, not a deployment recipe.

1. Prepare: build a disposable VM, snapshot it, create a tester-owned account, and complete the scope record naming `WH_KEYBOARD_LL` as the technique.
2. Baseline: run the sensor at production policy for one hour with no capture present and save the telemetry, so later alerts can be compared against a known quiet period.
3. Harness: open the lab test window, start the synthetic input generator, and confirm it types the marker string set, including shifted characters and punctuation, on a fixed schedule.
4. Capture: start the lab capture, let three generator cycles run, then stop the capture on schedule and confirm the log contains the markers with the test window title attached.
5. Blind spots: repeat the cycles using the on-screen keyboard, then while the workstation is at the secure desktop, and record completeness for each condition separately.
6. Detection: export the sensor and Sysmon records for the run window, correlate timestamps, and write down exactly which events fired and which expected events did not.
7. Second technique: repeat steps 4 to 6 with key-state polling at a recorded interval, then compare completeness, CPU cost, and telemetry side by side.
8. Close: uninstall both captures, verify no hook or service remains, retire the canary strings, destroy the raw logs on schedule, and write the finding from the saved tables.

Expected lab lesson: the hook run should attribute markers cleanly, the polling run should miss some fast transitions at longer intervals, and neither run should capture secure-desktop input.
If the observed result differs, that difference, measured and explained, is the finding.

### Windows user-mode: low-level keyboard hooks

`SetWindowsHookEx` with the `WH_KEYBOARD_LL` hook identifier installs a low-level keyboard hook whose callback receives a `KBDLLHOOKSTRUCT` for each key event before delivery to the target application.
The callback can inspect the virtual-key code, scan code, flags, and timestamp, and must call `CallNextHookEx` to pass the event onward.
Documented properties that shape both use and detection:

| Property | Documented behaviour |
|---|---|
| Privilege | Runs in the installing user's context; no administrator right is required for the user's own session |
| Session scope | Observes input in the caller's desktop and session |
| Message loop | The installing thread must pump messages or the hook times out |
| Removal | `UnhookWindowsHookEx` removes the hook; a killed process loses its hook |
| Timing control | Windows can silently remove a slow low-level hook under the low-level hook timeout policy |
| Protected input | Input to the secure desktop and to higher-integrity processes is not delivered as ordinary session input |

A global hook DLL form also exists through other hook types, where a hook procedure is loaded into target processes.
That form is more invasive, more visible in module telemetry, and rarely necessary to prove the T1056.001 point in a lab.

Illustrative shape only, naming the documented calls in order:

```text
SetWindowsHookEx(WH_KEYBOARD_LL, callback, module, 0)
; callback reads KBDLLHOOKSTRUCT, records vkCode and flags
; callback returns CallNextHookEx(...)
; message loop runs until the scoped stop time
UnhookWindowsHookEx(handle)
```

The snippet shows the concept and lifecycle. It is not a complete capture tool and carries no action beyond the named lab window in the walkthrough.

### Windows user-mode: state polling

`GetAsyncKeyState` returns the state of one virtual key at the time of the call, including whether the key was pressed since the previous call by the same thread.
`GetKeyState` and `GetKeyboardState` provide related state views tied to the calling thread's message queue.
A poller samples these functions in a loop and reconstructs an approximate key stream.

| Property | Consequence for the lab |
|---|---|
| No hook installed | Less hook telemetry, but a distinctive tight polling pattern |
| Sampling bound | Keys pressed and released between samples can be missed |
| CPU cost | Short intervals raise measurable CPU and timer activity |
| Attribution | Foreground window must be sampled separately, typically with `GetForegroundWindow` |
| Reliability | Suitable for a detection test; weak as a completeness claim |

Polling is a real, long-documented technique, and it is also the easiest to characterize honestly: report the sampling interval beside every completeness number it produces.

### Windows user-mode: Raw Input

An application can register for Raw Input with `RegisterRawInputDevices` and receive `WM_INPUT` messages carrying a `RAWINPUT` structure, including `RAWKEYBOARD` data with make codes and virtual-key values.
Raw Input was designed for games and devices that need input below the translated-message layer.

- It observes input directed at the registering application's session and desktop, in the caller's context.
- It provides device-level detail that message hooks do not, including distinguishing some devices.
- Registration is itself an observable act that a sensor or an API monitor can record.
- It still does not cross the secure-desktop or integrity boundaries described for hooks above.

### Windows user-mode: DirectInput

DirectInput, through `IDirectInput8` and a keyboard device created with `CreateDevice` for `GUID_SysKeyboard`, lets an application poll buffered or immediate keyboard state.
It is a legacy game-input API, documented by Microsoft, and largely superseded by Raw Input and XInput for new work.

- Buffered mode uses `GetDeviceData`; immediate mode uses `GetDeviceState`.
- Cooperative level settings govern foreground and background access, and exclusive acquisition is visible behaviour.
- In a modern lab its value is mostly comparative: it shows how a legacy API surface behaves under current sensors.

### Windows: form grabbing as a neighbouring concept

Form grabbing is the capture of data submitted through a form, classically a web form, at the point of submission rather than at the key.
Historically it was implemented by browser hooking of network and encryption functions, so plaintext could be read before transport encryption was applied.
Treat it in this skill as a concept to recognize and defend against, not as a capture method to build in the lab:

- Its ATT&CK home is also T1056, with adjacent sub-techniques describing related web and portal capture behaviour.
- Its detection surface differs from keylogging: browser process module loads, API hooking artefacts, and unexpected readers of form or network buffers.
- The defensive lessons transfer: hardware-backed credential stores, passkeys, and transaction confirmation reduce what any capture at the endpoint can yield.

### Windows kernel-mode: keyboard filter drivers

A keyboard filter driver sits in the device stack for a keyboard class device, built on the Windows Driver Frameworks or the legacy WDM model, conceptually near the documented `kbdclass` and `kbdhid` drivers and the sample filter pattern long published as `kbfiltr`.
At that layer a filter sees scan-code traffic for the device independently of user sessions.

| Property | Consequence |
|---|---|
| Privilege | Requires administrator rights to install and a signed driver on current Windows builds |
| Signing | Test signing and production signing are different trust states; record which was used |
| Coverage | Device-level, session-independent, includes input a user-mode hook cannot see in its session model |
| Risk | A faulty filter can break input for the whole machine; lab-only on disposable builds |
| Visibility | Driver load, service creation, and device-stack changes are high-value telemetry |
| Secure input | Even a filter does not make credential entry safe to capture; scope and law bind first, capability second |

Kernel capture is included so defenders and reviewers can reason about it.
In most engagements the correct lab decision is to describe and detect the class, using a signed sample on a disposable VM, rather than to develop a new filter for the exercise.

### Linux: X11 and XRecord

On X11, the X Record extension provides the `XRecord` API, with calls such as `XRecordCreateContext` and `XRecordEnableContext`, that can observe keyboard events for clients connected to the same X server.
Key points for a lab on a distribution that still runs X11:

- Access follows the X server's authorization model; another user's separate X server is a different boundary.
- The keymap translation problem is real: raw keycodes need the active layout, obtainable through XKB interfaces, to become characters, and layout changes mid-test garble lab logs.
- Wayland's design deliberately removes this global observation ability for ordinary clients; a result on X11 does not transfer to a Wayland session, and that contrast is itself a useful defensive finding.

### Linux: evdev and /dev/input

The kernel input subsystem exposes device events through character devices under `/dev/input/`, conventionally `/dev/input/event*`, delivering `struct input_event` records documented in the kernel's input documentation.
Reading them yields key codes with press, release, and repeat values before any display server translates them.

- Access is governed by file permissions and group membership, commonly the `input` group; that membership is effectively a standing capture capability and should be audited as such.
- Coverage is device-level for the local machine, across graphical sessions on that host.
- Translation from key code to character requires the console or session keymap; the lab must record which map was used.
- `libevdev` is the documented library layer over these devices for production-quality event handling.

### Linux: LD_PRELOAD concepts

`LD_PRELOAD` asks the dynamic linker to load a named shared object before others, so its symbols can interpose on library calls in the processes that inherit the environment variable.
As a concept it explains a class of library-level observation of input-handling functions in dynamically linked programs.

- It affects only processes launched with that environment, under the same user, and not setuid binaries, which the linker protects by ignoring the variable in secure-execution mode.
- It is fragile across static linking, different libraries, and distribution hardening.
- In the lab its primary value is detection training: unusual preload entries in a process environment are a clear signal worth alerting on, and the variable is easy to audit.

### macOS: CGEventTap and its permission model

On macOS, a `CGEventTap` created with functions such as `CGEventTapCreate` can observe or modify Quartz events, including keyboard events, at defined tap points. Its permission model is the lesson:

| Requirement | What macOS enforces |
|---|---|
| Accessibility trust | The process must be trusted for accessibility, managed under Privacy & Security settings and the TCC database |
| Input Monitoring | On current macOS versions, keyboard observation also engages the Input Monitoring permission |
| Listen-only versus active | A listen-only tap that cannot modify events is a distinct, lower-risk mode from an active tap |
| Session versus HID | Tap placement, such as session or HID, changes coverage and required trust |
| User visibility | The permissions are user-visible and revocable, and granting them leaves auditable state |

A denied or ungranted permission is a complete result for a lab report.
Do not treat the system settings flow as an obstacle to route around; the prompt and its audit trail are part of the control being tested.

### Hardware keyloggers

Hardware capture sits outside the operating system entirely:

| Form | How it works | Detection implication |
|---|---|---|
| Inline USB or PS/2 device | Sits between keyboard and host, records traffic to internal storage | Invisible to endpoint software; found by physical inspection and asset checks |
| Keyboard with modified firmware | Capture logic inside a legitimate-looking keyboard | Requires supply-chain and firmware verification to detect |
| Wireless interception class | Observes a wireless keyboard link from nearby | Governed by the link's encryption; modern encrypted links raise cost sharply |
| Built-in or soldered modification | Alteration inside the device or host | Found by tamper inspection, not by software telemetry |

Red-team use, where scoped at all, is a physical-security test with its own authorization, device inventory, and recovery plan for the capture device.
The lab lesson is procedural: periodic physical inspection of workstations that handle high-value credentials, cable and dongle inventories, and preference for well-managed input devices in sensitive areas.

### Technique comparison

| Technique | Platform | Privilege | Attribution | Main blind spot | Primary detection surface |
|---|---|---|---|---|---|
| WH_KEYBOARD_LL hook | Windows | User | Good, with foreground sampling | Secure desktop, higher integrity | Hook installation, API monitoring |
| GetAsyncKeyState polling | Windows | User | Sampled, approximate | Fast keys between samples | Polling pattern, API monitoring |
| Raw Input | Windows | User | Good for registered app context | Secure desktop | Device registration, message behaviour |
| DirectInput | Windows | User | Application-scoped | Modern titles and protected input | Legacy API and device acquisition |
| Kernel filter driver | Windows | Administrator, signed driver | Device-level | Operational risk, not coverage | Driver load and service telemetry |
| XRecord | Linux X11 | Same-user X access | Good within the X server | Wayland sessions | X protocol observation, process behaviour |
| evdev /dev/input | Linux | Input group or root | Device-level | Keymap translation errors | Device file access, group membership |
| LD_PRELOAD interposition | Linux | Same user, launch control | Process-scoped | Static or setuid programs | Environment and module anomalies |
| CGEventTap | macOS | Accessibility and Input Monitoring trust | Good within granted scope | Ungranted permission | TCC grants, tap creation |
| Hardware device | Any | Physical access | Device-level | None in software | Physical inspection only |

Read the table as a starting hypothesis for a specific build. Every cell must be re-measured in the lab before it is quoted in a finding.

### Log storage, encryption, and handling

Captured input is among the most sensitive artefacts a test can produce, including when the input was meant to be synthetic.

- Write logs only to the scoped store, encrypted with a key held for this engagement, never to a general temp folder.
- Prefer structured records with timestamp, window, process, and event data separated from any free-text content field.
- Minimize content retention: for most detection findings, counts, markers, and completeness rates prove the point and raw content can be destroyed immediately after the run.
- Access-log the store and review the access log in Phase 10.
- Never transmit a raw capture log over chat, email, or a ticketing system; move evidence by the engagement's approved evidence channel only.

### Integration with exfiltration testing

Engagements sometimes pair capture with a separate, separately approved exfiltration test to prove a full chain. Keep the two tests separable in design and in reporting:

- Prove capture with local storage first; a capture finding must stand even if no network test is ever approved.
- If an exfiltration leg is approved, name its destination, protocol, and data substitute in the scope record.
- Use a synthetic marker file of known size and hash as the transferred object in place of any real captured content.
- Report the legs as two findings with two evidence sets, so a reader can see which control failed at which step.

### OPSEC for authorized capture work

OPSEC here means protecting the test, the data, and the people around the test, not hiding authorized work from its owner.

- Keep the engagement owner informed of run windows; a capture test that surprises its own sponsor is a process failure.
- Use named test accounts and windows so any observer, human or sensor, can distinguish test activity from real misuse.
- Avoid capture tooling with unrelated capabilities; a small, reviewable lab build is safer and more credible than a general-purpose implant borrowed for the exercise.
- Clean up completely and verify cleanup: hooks removed, taps gone, services and drivers uninstalled, logs destroyed.
- If a sensor alerts the wider security team mid-test, follow the agreed deconfliction path immediately and record it.
## Tooling

> [!TIP]
> Use ordinary, well-known tool categories. Do not assume a specific local installation path; verify what the lab machine actually provides before relying on it.

| Category | Examples of the kind of tool | Used for |
|---|---|---|
| Terminal and shell | A POSIX shell or PowerShell, core file utilities | File handling, hashing, evidence movement |
| Compiler and SDK | MSVC with the Windows SDK, GCC or Clang, Xcode command-line tools | Building lab capture and harness code |
| API documentation | Microsoft Learn, Linux man-pages and kernel documentation, Apple Developer documentation | Confirming documented behaviour before coding |
| Debugger | WinDbg, GDB, LLDB, or Visual Studio debugger | Breakpoints, event flow, and failure inspection |
| API monitor | A documented API monitoring tool for the platform | Observing hook, polling, and registration calls |
| System telemetry | Sysmon, Event Viewer, auditd, unified log | Detection observation and correlation |
| ETW tooling | Windows Performance Recorder and Analyzer, logman, or xperf | Tracing documented ETW providers |
| Input generator | A scripting tool that sends synthetic keystrokes to the test window | Repeatable reliability runs |
| Log protection | A vetted encryption tool and access-logged storage | Protecting captured artefacts |
| Version control | A private lab repository | Freezing tested source with its hash and notes |

Tooling rules:

- Pin compiler, SDK, and target build in the notes; API behaviour and sensor results differ across builds.
- Read the platform documentation for every API you call; never code a capture from memory of a blog post alone.
- Keep the debugger and monitor configuration with the run log.
- Never download a ready-made keylogger for an engagement; unreviewed capture code is an unacceptable data risk.
- Never install tooling from an untrusted source mid-engagement.

## Evidence & reporting

Report in the chain: Evidence -> Finding -> Path.

Evidence is the raw, checkable material:

- Hash of the capture build or configuration and of the harness build used to generate synthetic input.
- Target sheet: build, session model, sensor and policy.
- Run log with timestamps, event counts, and attribution.
- Reliability table: runs attempted, markers captured fully, markers partial, markers missed, per condition varied.
- Detection record paired to each run, including explicit no-alert results with the channels that were checked.
- Data-handling record: where logs lived, who accessed them, and the destruction entry at the end of the engagement.

Finding states what the evidence proves, in bounded language:

- Name the exact build, technique, and privilege tested.
- Name the session and application context, not general terms.
- State completeness as a measured rate, not as a claim that "keystrokes were captured" without qualification.
- State which blind spots were observed and which were not tested at all.
- State the data-handling outcome for any accidental capture.

Path explains how the result was reached and how it could be reached again or closed:

- The phase-by-phase route from scope record to final run.
- The decision points: why this technique, why this privilege, and what less invasive options were considered.
- The defensive change that would break this path, such as removing standing input-group membership or enforcing a permission the technique depends on.
- The retest steps a reviewer can run from the saved materials.

Example finding shape:

```text
Evidence: Run log and Sysmon record for capture build hash
[recorded], 10 synthetic-input runs against target build
[recorded], sensor policy [recorded], shared-clock correlation.
Finding: The named user-mode technique captured the synthetic
marker completely in [n] of 10 runs in the named test window,
with no sensor alert in the channels checked. Secure-desktop
input was not captured and was not in scope to attempt.
Path: Capture ran at the recorded privilege in the recorded
session; the route and its controls are described in the
target sheet. Enforcing [named control] removes the condition
the technique depends on.
```

Never report:

- A capture claim without the build, privilege, and session.
- A completeness claim without the run count behind it.
- A "not detected" claim without naming the channels checked.
- Any real typed content in the report itself.

## Defence notes

Understanding keylogging is primarily valuable for stopping it.

| Defence | What it breaks or exposes | Notes |
|---|---|---|
| Endpoint detection and response | Hook, polling, driver, and device-access behaviour | Tune on documented lab runs with ground truth |
| Least privilege | Kernel capture and device-level access | Standing administrator rights turn a user technique into a platform technique |
| Input-group and device permission hygiene on Linux | Standing evdev capture capability | Audit group membership as a credential-equivalent |
| macOS TCC discipline | Ungranted event taps | Deny by default; review Accessibility and Input Monitoring grants regularly |
| Wayland session adoption | Global X11 observation by ordinary clients | A concrete, architectural reduction in capture surface |
| Secure desktop and credential UI | Ordinary session capture of credential entry | Keep credential prompts on protected surfaces |
| Password managers and auto-fill | Typing itself | What is never typed cannot be keylogged; pairing with phishing-resistant unlock matters |
| Passkeys and FIDO2 authenticators | Reusable credential value | A captured PIN does not replay as a password does |
| Multi-factor authentication | Value of a captured password alone | Prefer phishing-resistant factors for high-value accounts |
| Virtual and on-screen keyboards | Some, not all, capture paths | A partial control; state its limits honestly in guidance |
| Physical inspection | Hardware capture devices | Scheduled inspection for sensitive workstations |
| Application input protection | Capture of a specific high-value app | Protected input modes raise cost for that application only |

Detection ideas for defenders:

- Alert on low-level keyboard hook installation by processes with no accessibility or input-method purpose.
- Alert on tight, sustained polling of key-state APIs from a process that is not a game, IME, or accessibility tool.
- Alert on reads of `/dev/input/event*` by processes outside the expected display and input stack on Linux.
- Alert on new Accessibility or Input Monitoring grants and on event-tap creation on macOS.
- Alert on keyboard filter driver loads and on new services that install one, outside a managed change window.
- Use ETW where it helps: documented providers covering threat intelligence, process, and image-load events give defenders a channel that user-mode capture code cannot simply avoid by choosing a quieter API, when the sensor consumes it.
- Treat behavioural analytics as correlation, not magic: a capture process is identified by the combination of input access, attribution sampling, log writing, and timing, and tuning needs lab ground truth to separate it from real accessibility software, which shares some of the same acts.
- Pair any single signal with process lineage and purpose; accessibility tools, IMEs, remote-support tools, and games legitimately touch input, and careless rules will drown a queue in false positives while missing the test case.

For a client report, recommend fixing the enabling condition first: excess privilege, standing device access, unreviewed permission grants, and reusable passwords are the reasons a capture technique had value, ahead of any single sensor gap.
## Common mistakes

- Building or running capture code before the scope record explicitly names input capture as an approved technique.
- Treating a general penetration-testing authorization as if it automatically includes keylogging.
- Capturing on a shared or personal device "just to test".
- Typing or soliciting a real credential as a test marker.
- Keeping raw captured content when counts and markers would prove the same finding.
- Storing capture logs unencrypted or in synced storage.
- Reporting "not detected" after checking only one channel.
- Confusing "not collected" by the sensor with "not detected" by an analytic that never received the telemetry.
- Assuming a user-mode result transfers across integrity levels, sessions, or the secure desktop.
- Assuming an X11 result transfers to a Wayland session.
- Ignoring IME composition, dead keys, and layout changes, then reporting garbled output as a sensor success.
- Testing once and reporting completeness without a run count.
- Using an unreviewed third-party keylogger in an engagement.
- Forgetting cleanup: hooks, taps, services, drivers, group memberships, and permission grants left behind after a test.
- Leaving a hardware capture device unaccounted for after a physical test has ended.
- Reporting a general claim from a single-build test.
## Sources & references

Consult primary documentation; do not rely on summaries alone.

- MITRE ATT&CK, Technique T1056.001, Input Capture: Keylogging, for the framing, tactics, and data sources.
- Microsoft Learn documentation for `SetWindowsHookEx`, `WH_KEYBOARD_LL`, and `KBDLLHOOKSTRUCT`.
- Microsoft Learn documentation for `GetAsyncKeyState`, `GetKeyState`, and `GetForegroundWindow`.
- Microsoft Learn documentation for Raw Input, `RegisterRawInputDevices`, and `WM_INPUT`.
- Microsoft Learn documentation for DirectInput, `IDirectInput8`, and keyboard device acquisition.
- Microsoft Windows driver documentation for keyboard class drivers, filter drivers, and driver signing requirements.
- The Linux kernel documentation for the input subsystem and `struct input_event`, and the `libevdev` documentation.
- X11 documentation for the Record extension and XKB.
- Apple Developer documentation for `CGEventTapCreate`, Accessibility trust, and Input Monitoring permissions.
- Vendor documentation for the endpoint sensor in use, read for its actual collection and analytic behaviour.
## Self-check

Before closing the work, confirm each item:

- [ ] Authorization, target, scope, and stop conditions were recorded before any active step, and the record names input capture explicitly.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.
- [ ] The proof and its synthetic success marker were defined before any capture code was written.
- [ ] Only synthetic input from test accounts was captured.
- [ ] The target sheet lists build, session, sensor, input methods, protected surfaces, and privilege.
- [ ] Reliability is reported as a count over repeated runs.
- [ ] Blind spots are labelled as observed or not tested.
- [ ] Every run has a paired detection record naming the channels checked, including ETW where it was used.
- [ ] Captured logs were encrypted, access-logged, and are destroyed or scheduled for destruction on record.
- [ ] Any accidental capture was quarantined, reported, and recorded as an incident.
- [ ] The report follows Evidence -> Finding -> Path.
- [ ] Limits and untested builds are stated plainly.
- [ ] Cleanup is verified: no hook, tap, service, driver, or raw log remains outside the scoped storage.
- [ ] Defence notes name an enabling-condition fix, not only a sensor tuning suggestion.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
