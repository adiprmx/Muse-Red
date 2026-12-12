---
name: edr-xdr-operations
description: Operating EDR/XDR platforms day to day: endpoint telemetry and Sysmon event analysis, alert investigation on hosts, containment and isolation decisions, and exclusion tuning. Use when working an endpoint alert or running an EDR console.
---

# EDR/XDR Operations

Operate endpoint detection platforms as an investigation system, not an alert queue: reconstruct what executed, what it touched, and how far it spread, then contain with the smallest action that actually stops the activity.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Item | Detail |
|---|---|
| Purpose | Investigate endpoint alerts to a defensible verdict, scope activity across the fleet, contain confirmed malicious activity, and tune the platform so the next alert is better than the last |
| Primary anchor | The host timeline: a time-ordered reconstruction of process, file, registry, network, and identity activity on the affected endpoint |
| Other anchors | Fleet-wide prevalence data, sensor health and coverage state, identity and network context from the wider XDR, and preserved host evidence |
| Core tension | Speed versus certainty: isolating early stops spread but can destroy volatile evidence and disrupt the business, while waiting for perfect certainty lets an active intruder move |
| Core discipline | Evidence before action where possible, smallest effective containment, and every operator action logged as part of the record |

An EDR (Endpoint Detection and Response) sensor is a privileged agent on a workstation, server, or virtual machine that records endpoint behaviour continuously and streams or buffers that telemetry to a central console. An XDR (Extended Detection and Response) layer correlates that endpoint telemetry with identity, email, cloud, and network signals so an investigation is not confined to one host. The operator's job sits between the sensor and the business: turn raw telemetry into a verdict, and turn a verdict into proportionate action.

The fundamental difference between EDR and traditional antivirus is the unit of record. Antivirus primarily records verdicts: this file was blocked, that file was allowed. EDR records behaviour regardless of verdict: this process started, loaded this image, opened that process handle, wrote this file, resolved that domain, connected to that address. That behavioural record is what makes retrospective investigation possible. When a new indicator becomes known weeks later, the operator can ask whether any host ever exhibited it, because the behaviour was recorded before anyone knew it mattered.

That power carries a corresponding obligation. Telemetry is voluminous, retention is finite, and sensors are not present or healthy on every host. A skilled operator therefore works with constant awareness of three questions: what does the telemetry actually show, what could have happened where there is no telemetry, and how long will the telemetry that exists remain available before retention expires.

EDR operations is a daily discipline, not only an incident discipline. On quiet days the work is sensor health, coverage gaps, exclusion hygiene, alert fidelity review, and hunting through telemetry for activity that produced no alert. On incident days the same platform becomes the primary evidence source and the primary containment lever. Operators who only touch the console during incidents make avoidable mistakes: they misread normal fleet behaviour as malicious, they isolate the wrong host, or they discover mid-incident that the one server that matters has had a broken sensor for a month.

This skill covers the operating model: the telemetry model and Sysmon as its most widely documented expression, a repeatable investigation method, containment decision-making, response actions, exclusion and tuning discipline, and the metrics that tell you whether the programme is healthy. Vendor platforms are discussed at the level of capabilities that are publicly documented; the method transfers between them even where console layouts and product vocabulary differ.

## When to use

- An EDR or XDR alert fires for a host and someone must determine whether it represents malicious activity, benign activity, or a platform error.
- A threat intelligence report, vendor advisory, or another team's finding supplies an indicator (hash, domain, file name, behaviour) and you must scope whether it ever appeared in your fleet.
- A user reports suspicious host behaviour: unexpected prompts, slowness, unknown software, files renamed or encrypted, or security software warnings.
- Another investigation (identity, email, network) identifies a host as a pivot point and endpoint telemetry must confirm or refute activity on it.
- You must decide whether to isolate a host, block an indicator, disable an account, or take no containment action yet.
- You are collecting a triage package or preparing a host for forensic handover.
- Sensor coverage, sensor health, or tamper events need review and remediation.
- An exclusion is requested by IT, a vendor, or a business unit and must be assessed, scoped, documented, and given an expiry.
- Alert volume or fidelity has degraded and detections, policies, or exclusions need tuning with evidence.
- You are validating recovery: confirming a previously compromised host shows no further malicious telemetry before it returns to normal service.

When NOT to use this skill / what to use instead:

- Do not use endpoint operations as a substitute for full disk or memory forensic analysis of a preserved image; EDR telemetry supports and scopes that work but does not replace it.
- Do not use this skill for detection authoring from scratch; writing new detection rules and analytics belongs to detection engineering, though this skill supplies the tuning feedback that work depends on.
- Do not treat an EDR console as an asset inventory of record; reconcile coverage against the organisation's authoritative inventory and configuration management sources.
- Do not perform malware reverse engineering under this skill; detonate or analyse samples only in an authorised, isolated analysis environment under the applicable procedure.
- Do not use containment features as an IT troubleshooting shortcut (for example, isolating hosts or killing processes to resolve ordinary software faults) outside the platform's authorised use.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** The authorization gate for this skill is explicit: operate only consoles, tenants, and endpoints you are authorised to administer or investigate. EDR consoles are among the most powerful tools in an estate. From one console an operator can typically view process command lines and file activity for every enrolled host, isolate machines from the network, terminate processes, delete or quarantine files, and open remote shells on endpoints. That reach is justified by the defensive mission and by nothing else.

Before investigating:

- Confirm your account, role, and tenant scope in the platform. Many platforms support role-based access and device-group scoping; work within the scope granted to your role and request elevation through the normal process when an incident genuinely requires it.
- Confirm the incident, ticket, or standing operational authority under which you are acting, and record its identifier in your notes. Routine alert triage operates under the security operations mandate; deep investigation of a specific user's host activity should be tied to an alert, incident, or documented request.
- Treat endpoint telemetry as sensitive personal and organisational data. Command lines can contain passwords pasted by mistake, file paths reveal projects and people, and browsing-adjacent telemetry such as DNS queries reveals working patterns. Access it for the investigation, quote the minimum necessary in reports, and never browse telemetry out of curiosity.
- Understand the privacy and works-council or union constraints that apply in your jurisdictions. Some environments restrict what may be collected or how long it may be retained; operate the platform as configured under those agreements, not around them.

Containment is a disruptive action requiring defined authority:

- Network isolation of a workstation, killing a business process, quarantining a business file, and disabling a user account all carry operational impact. Your organisation must define in advance who may take each action, on which device groups, and under what severity conditions. Operate inside that matrix.
- Where the matrix requires approval (commonly for servers, executive devices, operational technology, and domain controllers), obtain and record the approval before acting, or use the documented emergency path and record that you did so.
- If you believe action is required beyond your authority and delay would cause serious harm, escalate immediately to the incident lead or duty manager rather than acting unilaterally or doing nothing.

Evidence preservation duties:

- Operator actions change the evidence. Killing a process ends its in-memory state; isolating a host can prevent cloud telemetry upload; rebooting clears volatile data. Where compromise is credible, preserve before you disrupt whenever the situation allows: export the alert and timeline, capture the telemetry you are relying on, and consider a triage or memory collection before containment, in line with your forensic procedure.
- Never delete, alter, or "clean up" telemetry, files, or logs on an affected host outside the platform's documented response actions and your incident procedure.
- Log every action you take in the console with time, target, and reason. Most platforms record operator actions in an audit log; your incident notes should still carry the decision rationale the audit log cannot.
- Respect legal hold. If legal or HR proceedings attach to a host or user, preservation instructions from counsel override routine remediation, retention, and reimaging.

Scope limits:

- This skill addresses Windows endpoints in greatest depth because Sysmon and the major vendor hunting schemas are best documented there. The method applies to macOS and Linux endpoints, but event sources, process models, and persistence locations differ; verify platform-specific details in vendor documentation rather than assuming Windows equivalence.
- Cloud workloads, containers, and mobile devices expose related but distinct telemetry. Confirm what your sensor actually collects on each platform before drawing conclusions from absent data.

## Workflow

```mermaid
flowchart LR
    A["1 · Preparation and platform readiness"] --> B["2 · Alert intake and scoping"] --> C["3 · Telemetry triage"] --> D["4 · Host investigation"] --> E["5 · Containment decision"] --> F["6 · Eradication support"] --> G["7 · Recovery validation"] --> H["8 · Tuning feedback"]
```

### Phase 0 - Preparation and platform readiness

Objective: be able to investigate on the day it matters.

Actions:

1. Maintain an accurate mapping between console device groups, business units, and criticality tiers, so scoping and containment decisions can be made quickly.
2. Review sensor health reporting on a routine cadence: sensors that are offline, out of date, in reduced-functionality mode, or reporting tamper events.
3. Reconcile enrolled hosts against the asset inventory to find unmanaged or unenrolled machines.
4. Verify your own console access, remote response entitlements, and approval paths before an incident forces the question.
5. Keep a current runbook set: alert triage, isolation authority matrix, evidence collection, escalation contacts, and out-of-hours paths.
6. Know your retention windows for each telemetry type and for raw sensor data, and note them in the runbook.

Exit criteria: coverage and health state are known, access is proven, and authority to act is documented.

### Phase 1 - Alert intake and scoping

Objective: establish what fired, on what, and whether it is already part of something larger.

Actions:

1. Record the alert identifier, platform, detection name, severity, timestamp (with timezone), host name, device group, primary user, and the exact entity (process, file, hash, domain) that triggered it.
2. Read the alert's own evidence first: the process tree fragment, command line, file path, signer, hash, and any automated verdict the platform attached.
3. Check for related alerts: same host in the surrounding hours, same indicator on other hosts, same user on other hosts, and any open incident this alert may belong to.
4. Classify the alert source: malware detection, behavioural detection, reputation verdict, custom detection rule, threat intelligence match, or tamper/health event. The source determines how much independent verification the verdict needs.
5. Assign an initial priority from platform severity adjusted by asset criticality, user privilege, and whether the activity appears to have succeeded (executed and connected) versus merely attempted (written to disk, blocked at launch).

Exit criteria: the alert is characterised, duplicates and parent incidents are identified, and a working priority is set.

### Phase 2 - Telemetry triage

Objective: decide quickly, from telemetry, whether the activity is plausibly malicious, plausibly benign, or indeterminate.

Actions:

1. Reconstruct the immediate process tree around the triggering event: parent, grandparents, children, and siblings within a sensible time window.
2. Read the full command lines. Look for encoded or obfuscated arguments, execution from user-writable paths, scripting interpreters with download or invocation behaviour, and living-off-the-land binaries used outside their normal context.
3. Check prevalence: how many hosts and users have run this file, process, or command line, and when it was first seen in the fleet.
4. Check reputation evidence: file hash lookups, digital signature and signer, and whether the file is a known signed operating system or vendor binary in its expected location.
5. Check what happened next: network connections, DNS queries, files written, persistence mechanisms touched, and any credential-access or injection-adjacent behaviour the telemetry exposes.
6. Form a triage verdict with a confidence level and the evidence for it. If indeterminate, name the specific data that would resolve it and go to Phase 3.

Exit criteria: a recorded verdict of malicious, benign, or indeterminate-with-a-plan.

### Phase 3 - Host investigation

Objective: build the full picture on the affected host.

Actions:

1. Build a timeline from the earliest related event to the present, across process, file, registry, network, image-load, and logon activity.
2. Identify the initial access or initial execution point on this host: the first malicious or precursor event, and what delivered it.
3. Enumerate all malicious or suspicious artefacts on the host: processes, files, scheduled tasks, services, registry modifications, accounts touched, and external destinations contacted.
4. Determine the impact so far: data accessed or staged, credentials potentially exposed, tools transferred, and whether encryption, destruction, or exfiltration behaviour is present.
5. Scope outward from the host's indicators to the fleet (Phase 3 feeds fleet scoping): search all hosts for the same hashes, file names, command-line patterns, domains, and behaviours.
6. Preserve evidence proportionate to severity: export timelines and alert data, collect a triage package where warranted, and engage forensic procedures for high-severity or legally sensitive cases.

Exit criteria: the host's story is coherent, its indicator set is enumerated, and fleet scoping has been launched or completed.

### Phase 4 - Containment decision

Objective: choose and execute the smallest action that stops the confirmed or credibly suspected activity.

Actions:

1. State the objective precisely: stop execution, stop communication, stop spread, stop a specific person's access, or buy investigation time.
2. Evaluate the candidate actions against blast radius and reversibility: isolate host, block hash, block domain or address, disable account, kill process, quarantine file.
3. Check the exceptions before isolating: is this a server, a domain controller, a shared or multi-user system, a medical or operational system, or a host whose isolation would sever the investigation's own access?
4. Confirm authority and approvals for the chosen action and record them.
5. Where volatile evidence matters and the threat allows a short delay, collect it first or in parallel; where the threat is actively destructive, contain first and record why.
6. Execute, then verify in the console that the action took effect on the sensor (isolation state, process terminated, indicator blocked) rather than assuming the click succeeded.

Exit criteria: containment is in effect and verified, or a documented decision has been made not to contain yet, with a named owner and a review time.

### Phase 5 - Eradication support

Objective: support removal of the malicious presence so containment can eventually be lifted safely.

Actions:

1. Supply the remediation team or automated remediation features with the complete artefact list from Phase 3, not only the file named in the original alert.
2. Use platform remediation where it is documented and appropriate: quarantine or delete malicious files, terminate malicious processes, and, on platforms that support it, use remediation and rollback features to reverse changes a threat made.
3. Address persistence explicitly: every autostart, task, service, and account modification found must have a corresponding removal or a documented reason it is legitimate.
4. Address the entry point: the phished user, vulnerable service, or misconfiguration that admitted the activity needs a fix or a tracked risk acceptance, or the host will be revisited.
5. Rotate or reset credentials that were plausibly exposed on the host, coordinated with identity operations.

Exit criteria: each known artefact and persistence mechanism is removed or accounted for, and exposed credentials are handled.

### Phase 6 - Recovery validation

Objective: return the host to service on evidence, not on hope.

Actions:

1. Decide the recovery route with IT and the incident lead: clean in place, reimage, or replace. High-confidence hands-on-keyboard intrusion, credential theft, or kernel-level tampering usually argues for reimage.
2. If the host was isolated, lift isolation deliberately and monitor the host's telemetry closely for a defined watch period.
3. Re-run the fleet and host searches for the incident's indicators after remediation; any hit reopens Phase 3.
4. Confirm sensor health on the recovered host and that the user can work; record business confirmation of restoration.
5. Close the alert and incident records with the verdict, actions, and evidence references attached.

Exit criteria: no further malicious telemetry, sensor healthy, business service confirmed, records complete.

### Phase 7 - Tuning feedback

Objective: make the platform better because this alert happened.

Actions:

1. If the alert was benign and recurring, identify the tuning lever: detection exception scoped to the exact benign behaviour, policy adjustment, or a detection rule change owned by detection engineering.
2. If malicious activity was found by a human rather than a detection, raise the detection gap: what telemetry existed, what analytic should have fired, and what prevented it.
3. If an exclusion was involved (activity ran from an excluded path or matched an excluded process), review that exclusion immediately under the exclusion discipline in the Techniques section.
4. Record false-positive and false-negative outcomes in the platform's disposition fields where supported, so fidelity metrics reflect reality.
5. Feed recurring benign patterns and confirmed malicious patterns into hunting hypotheses for the next cycle.

Exit criteria: every alert leaves the platform unchanged only when it genuinely should.

## Techniques

### The endpoint telemetry model

Every EDR investigation is an exercise in joining event types. No single event type tells the story; the story is the correlation. The core types, and the questions each answers, are as follows.

Process events record execution: image path, command line, parent process, user, integrity level, hashes, and start and stop times. They answer: what ran, who ran it, what launched it, and with what arguments? Process events are the spine of almost every investigation; the process tree built from them is usually the first artefact an operator constructs.

File events record creation, modification, rename, and deletion of files, with the responsible process. They answer: what was written, dropped, staged, modified, or destroyed, and by what? File events connect execution to payloads, tools, staged data archives, and destructive activity such as mass renaming during encryption.

Registry events (on Windows) record key and value creation, modification, and deletion, with the responsible process and the target object. They answer: what configuration or persistence changed? Registry telemetry is central to persistence hunting (autostart locations), defence impairment (security product settings), and application behaviour analysis.

Network connection events record the initiating process, destination address and port, protocol, and direction. They answer: what talked out, to where, and which process owns that communication? Attributing a connection to a process, rather than merely to a host, is one of EDR's decisive advantages over network-only monitoring.

Image-load events record libraries (DLLs on Windows) loaded into a process, with paths and signatures. They answer: what code is inside this process, including code that did not arrive as a standalone executable? Image loads expose side-loading, where a signed executable loads a malicious library from an attacker-controlled location, and they reveal unsigned or unexpectedly located modules inside otherwise trusted processes.

DNS query events record the name a process asked to resolve and the response. They answer: what did this process intend to reach, including connections that then failed or used a different channel? DNS telemetry preserves intent even when the subsequent connection is encrypted, proxied, or blocked.

Additional event families round out the model depending on platform: logon and authentication events, process access events (one process opening a handle to another), thread creation across process boundaries, named pipe events, driver loads, WMI activity, clipboard and screen-capture adjacent events on some platforms, and script content where script-block logging or antimalware scan interfaces are integrated. The operator should know exactly which families their sensor collects per operating system, because an absent family is a blind spot, not evidence of absence.

Three properties make telemetry trustworthy or suspect in an investigation:

- Attribution: every event should be attributable to a process, user, and host with reliable identifiers (process identifiers plus creation times, since process IDs are reused).
- Ordering: events must be orderable in time. Record the clock source and be alert to hosts with skewed clocks; correlate using platform-normalised timestamps and note discrepancies in the timeline.
- Completeness: gaps matter. A sensor that was stopped, a host that was offline and queued telemetry, or a process that ran before sensor start all create windows where absence of events proves nothing.

### Sensor health and coverage gaps

The fleet you can see is the fleet you can defend. Coverage work has four recurring gap types.

Unmanaged and unenrolled hosts. New builds, acquisitions, lab machines, forgotten servers, and shadow IT all produce hosts with no sensor. Reconcile the console against the authoritative inventory on a schedule, investigate every delta, and treat an unenrolled host discovered during an incident as a scoping expansion: you cannot clear it with telemetry you do not have.

Sensor tampering and impairment. Attackers with administrative or kernel-level access attempt to stop, uninstall, blind, or exclude the sensor. Tamper protection features exist to resist this: they protect the sensor's processes, files, registry keys, and uninstall path, and they report attempts. Operate them enabled, alert on tamper and health events as security events in their own right, and treat a sensor that goes silent during suspicious activity as a strong escalation signal. This behaviour maps to MITRE ATT&CK T1562.001 (Impair Defenses: Disable or Modify Tools) when an adversary is impairing security tooling.

Offline queues and delayed telemetry. Sensors buffer telemetry when the host is offline and upload on reconnection, within buffer limits. A laptop that was travelling may deliver its incident telemetry late, and a host isolated as a containment measure may be unable to upload at all until isolation is lifted or a controlled channel is used. Know your platform's behaviour here before an incident teaches you: check the vendor documentation for how your sensor queues, how much it holds, and how isolation affects upload.

Reduced-functionality and passive modes. Some platforms place a sensor into a reduced mode after failures, incompatibilities, or operating system issues, in which it observes less or protects less. Health dashboards expose these states; an operator who never reads them is accepting silent blind spots. Track counts of hosts in degraded states as a standing metric with an owner and a remediation path.

Coverage metrics that matter: percentage of in-scope inventory with a healthy sensor, median sensor version lag behind the approved version, number of hosts unseen for more than a defined period, and number of unresolved tamper events. Report them alongside detection metrics; a low alert count from a half-blind fleet is bad news presented as good.

### Sysmon as the reference telemetry schema

Microsoft Sysmon (System Monitor), part of the Sysinternals suite, is not an EDR product: it is a Windows service and driver that writes rich endpoint events to the Windows Event Log, where they can be collected by a SIEM or used directly. It matters to EDR operators for three reasons. It is the most publicly documented endpoint telemetry schema, so it teaches the event model precisely. Many environments run it alongside a commercial EDR to fill gaps or feed a SIEM. And its event IDs are a shared vocabulary across the industry: an analyst who says "Sysmon 10 against LSASS" is understood everywhere.

Sysmon events are written to the Microsoft-Windows-Sysmon/Operational log. Key fields recur across event types: UtcTime, Image (the responsible or subject executable path), User, ProcessId and ProcessGuid (the GUID disambiguates reused IDs), and Hashes (typically MD5, SHA1, SHA256, and IMPHASH depending on configuration). Sysmon only logs what its configuration file tells it to log, with include and exclude rules per event type; a missing event may mean a missing configuration rule rather than a missing behaviour. Always obtain the deployed configuration before interpreting absence.

The event IDs, accurately, are:

- Event ID 1, ProcessCreate. A process was created. Fields include Image, CommandLine, ParentImage, ParentCommandLine, CurrentDirectory, User, LogonGuid and LogonId, IntegrityLevel, Hashes, ProcessId, and the unique ProcessGuid. This is the single most valuable Sysmon event: it answers what ran, with what arguments, launched by what, as whom. Most process-tree reconstruction is built from ID 1, correlated with ID 5 for termination.
- Event ID 2, FileCreateTime changed. A process changed a file's creation timestamp. The event records TargetFilename, CreationUtcTime, and PreviousCreationUtcTime, plus the responsible Image. Timestamp manipulation is a recognised anti-forensic behaviour; outside backup, restore, and installer activity, ID 2 deserves a second look.
- Event ID 3, NetworkConnection. A process initiated a network connection. Fields include Image, User, SourceIp, SourcePort, DestinationIp, DestinationHostname, DestinationPort, and Protocol. Sysmon logs initiated connections (TCP by default; UDP logging is configuration-dependent). It answers which process owns a connection, complementing firewall and NetFlow records that only see the host.
- Event ID 4, Sysmon service state changed. The service started or stopped and the configuration is reported. Operationally important: unexpected stops align with sensor impairment investigations.
- Event ID 5, ProcessTerminate. A process exited. Fields are minimal (Image, ProcessId, ProcessGuid, User). Its value is correlation: it closes the lifetime opened by ID 1 so durations and parent-child timing can be computed.
- Event ID 6, DriverLoad. A driver was loaded. Fields include ImageLoaded (the driver path), Hashes, Signed, and Signature. Unexpected unsigned or user-writable-path drivers are high interest, including vulnerable legitimate drivers abused to gain kernel access.
- Event ID 7, ImageLoad. A module (typically a DLL) was loaded into a process. Fields include Image (the host process), ImageLoaded, Hashes, Signed, and Signature. Volume is enormous, so configurations usually scope it tightly. It answers side-loading and injection-adjacent questions: what code is inside this process and from where?
- Event ID 8, CreateRemoteThread. A process created a thread in another process. Fields include SourceImage, TargetImage, StartAddress, and StartModule. Cross-process thread creation is a classic process injection signal (ATT&CK T1055, Process Injection), though legitimate software (debuggers, security tools, some updaters) also does it; context decides.
- Event ID 9, RawAccessRead. A process read a disk device directly (the \\.\\ device path pattern). Fields include Image and Device. Raw reads bypass file-system access controls and are associated with credential and data theft tooling reading raw volumes; legitimate backup software is the common benign cause.
- Event ID 10, ProcessAccess. A process opened a handle to another process. Fields include SourceImage, TargetImage, GrantedAccess (the access mask requested and granted), and CallTrace (the stack of modules involved in the call, which helps distinguish a credential tool's access pattern from a system component's). This is the primary Sysmon event for credential-access investigation: access to the LSASS process with a broad GrantedAccess mask from an unusual SourceImage is a well-known investigative pattern. It is also extremely voluminous; configurations typically filter to interesting target processes and access masks.
- Event ID 11, FileCreate. A file was created or overwritten. Fields include Image, TargetFilename, and CreationUtcTime. It answers what was dropped or written and by whom: payloads, scripts, tools, output files, staged archives.
- Event ID 12, RegistryEvent (Object create and delete). A registry key or value was created or deleted. Fields include EventType, Image, and TargetObject (the full key or value path).
- Event ID 13, RegistryEvent (Value Set). A registry value was set. Fields include EventType, Image, TargetObject, and Details (the value data, where recorded). IDs 12 and 13 together expose persistence installation, configuration changes, and security-setting modification.
- Event ID 14, RegistryEvent (Key and Value Rename). A key or value was renamed, with TargetObject and NewName. Less common in investigations but useful for tracking artefact manipulation.
- Event ID 15, FileCreateStreamHash. A named data stream (alternate data stream on NTFS) was created. Fields include TargetFilename, Hash, and Contents where applicable. Alternate data streams can hide payloads or mark files (including the well-known Zone.Identifier stream that records download origin, which is benign and ubiquitous; configuration and context separate the two).
- Event ID 16, Sysmon configuration change. The configuration file changed, with the new configuration reported. Treat unexpected changes as an impairment signal and reconcile them against change records.
- Event ID 17, PipeEvent (Pipe Created). A named pipe was created. Fields include Image and PipeName.
- Event ID 18, PipeEvent (Pipe Connected). A named pipe connection occurred, with Image and PipeName. Pipe telemetry (IDs 17 and 18 together) supports investigation of inter-process communication used by malware frameworks and by legitimate software alike; unusual pipe names and unexpected process pairings are the investigative signal.
- Event ID 19, WmiEvent (WMI Event Filter activity). A WMI event filter was registered or operated, with fields including EventNamespace, Name, and Query.
- Event ID 20, WmiEvent (WMI Event Consumer activity). A WMI event consumer was bound, with fields including Name, Type, and Destination.
- Event ID 21, WmiEvent (WMI Event Consumer To Filter activity). A consumer was bound to a filter, with Consumer and Filter details. IDs 19 to 21 together expose WMI-based persistence, a durable mechanism that survives because few operators look at it; any new filter-consumer binding outside change control warrants review.
- Event ID 22, DNSEvent (DNS query). A process queried DNS. Fields include Image, QueryName, QueryStatus, and QueryResults. It records intent including queries whose connections failed, and it attributes names to processes, which host-level DNS logs cannot do alone.
- Event ID 23, FileDelete. A file was deleted and, where configured, archived by Sysmon. Fields include Image, TargetFilename, Hashes, and Archived status. Deletion telemetry answers anti-forensic clean-up questions and recovers hashes of files that no longer exist.
- Event ID 24, ClipboardChange. Clipboard contents changed; the event can include the clipboard content and its hash. This is sensitive telemetry, often disabled; where enabled, it is relevant to data staging investigations and must be handled under strict privacy controls.
- Event ID 25, ProcessTampering. A process image tampering condition was detected, such as process hollowing or herpaderping patterns, where the on-disk image and the in-memory image diverge. Fields include Image and Type. This event exists precisely because such techniques defeat naive image-path trust.
- Event ID 26, FileDeleteDetected. A file deletion was detected without archiving (contrasting with ID 23, which can archive the deleted file). Fields include Image, TargetFilename, and Hashes. The 23/26 pair lets configurations choose between forensic preservation and lightweight detection.
- Event ID 255, Error. Sysmon itself encountered an error. Operationally, a burst of 255 events signals a sensor-side problem that may be silently degrading collection.

Using Sysmon well in investigations:

- Start from ID 1 and build outward: children via ParentImage and ProcessGuid correlation, network via ID 3, files via ID 11, registry via IDs 12 and 13.
- Use Hashes from any event type to pivot: the same hash in ID 1, 7, 11, 23, or 26 is the same file, letting you follow an artefact even after deletion.
- Treat configuration as evidence. When an expected event is missing, check the deployed configuration's include and exclude rules before concluding the behaviour did not occur.
- Remember what Sysmon is not: it has no built-in response actions, no behavioural blocking, and no console. It is a telemetry source; EDR platforms add detection, response, and management on top of an equivalent or richer event model.

### Process-tree reconstruction

The process tree is the investigation's skeleton. Method:

1. Anchor on the alerting process instance using its unique identifiers (on Sysmon, ProcessGuid; on vendor platforms, their process entity IDs), not merely its name or numeric process ID, which are reused.
2. Walk upward: parent, grandparent, and so on to the session or service root. Record image path, command line, user, and start time at each level. The ancestor chain usually contains the delivery mechanism: a mail client, a browser, a script host, a management agent, or a service.
3. Walk downward: all children and later descendants, including short-lived ones. Attack tooling often appears as grandchildren: an interpreter spawning a shell spawning a discovery command.
4. Walk sideways: sibling processes launched by the same parent in the same window, which may include decoys, parallel payloads, or the legitimate work the parent was doing.
5. Annotate each node with its verdict evidence: signer, path legitimacy, prevalence, and behaviour (network, file, registry, process access).
6. Mark the boundary: the highest node that is malicious or attacker-controlled, and the node above it that is the legitimate entry point. Containment and remediation scope from that boundary.

Parent-child anomalies worth knowing at concept level: office productivity applications spawning shells, script interpreters, or system utilities; browsers spawning shells or unsigned executables outside update activity; script interpreters spawning network tools; service processes spawning interactive shells; and signed system binaries running from user-writable directories. Each is a pattern to investigate, not a verdict: software updaters, macros in legitimate business documents, helpdesk tooling, and developer workflows produce superficially similar trees. The command line and the descendant behaviour separate the cases.

Beware tree-breaking techniques: parent process ID spoofing (where a process falsifies its recorded parent), process hollowing and tampering (Sysmon ID 25 territory), and execution brokered through services, scheduled tasks, WMI, or DCOM, where the recorded parent is a system broker rather than the true initiator. When the tree looks implausibly clean, look for the broker events and correlate by time, user, and logon session instead of by parentage alone.

### Timeline building

A timeline converts a pile of events into a narrative a decision-maker can act on. Build it as follows:

- Use one time standard throughout (UTC in the record; local time may be added for readability) and state it. Note any host clock skew you detect.
- Begin before the alert: the earliest related event may precede the alert by minutes (delivery, execution) or by weeks (initial access, dormant persistence). Extend the window until the preceding activity is demonstrably unrelated normal work.
- Include negative space deliberately: "no network connection from the process between 10:02 and 10:40" is a finding when exfiltration is the question.
- Layer event types in one chronological view: logon, process, file, registry, DNS, network, and platform actions (blocks, quarantines, operator actions). Cross-layer correlation is where causation becomes visible: a DNS query (ID 22) one second before a connection (ID 3) from a process created (ID 1) one minute earlier is a chain, not three facts.
- Distinguish observed events from inferred events in the written timeline. Inference is legitimate ("the file was probably delivered by the earlier browser download, based on path and timing") but must be labelled as inference with its basis.

### Prevalence and first-seen analysis

Prevalence is the fastest benign-versus-malicious discriminator an operator has. For any file, hash, process, command-line pattern, or domain, ask:

- How many hosts in the fleet have ever exhibited it? How many users?
- When was it first seen in the fleet, and when first seen on this host?
- Is its distribution patterned (one business unit, one software deployment ring) or scattered?

Interpretation discipline: a file run by ten thousand hosts for two years under a valid vendor signature is almost certainly legitimate, however odd its name. A file first seen yesterday on exactly one host, unsigned, in a user-writable path, is suspicious even if no detection fired. But prevalence is evidence, not a verdict engine. Targeted attacks deliberately use unique artefacts (prevalence of one is expected, not exculpatory or damning by itself), and widespread compromise of a popular tool produces malicious activity with high prevalence. Prevalence answers "is this normal here?", and normality is one input among several.

First-seen analysis also drives scoping: the fleet-wide first-seen timestamp of an indicator bounds the exposure window and tells you how far back timeline and retention questions must reach.

### Hash and signer reputation

For every executable artefact in scope, establish:

- Cryptographic hashes (SHA-256 as the pivot standard; SHA-1 and MD5 for legacy correlation; IMPHASH for import-table similarity on Windows executables where available).
- Signature state: unsigned, validly signed (and by whom), invalid signature, or signed by a revoked or unexpected certificate. A valid signature from the expected vendor for a file in its expected path is strong legitimacy evidence. A valid signature on a file in an unexpected path, or from an unexpected signer for that file type, is not.
- Reputation lookups: the platform's own verdict, your organisation's allow and block lists, and reputable external multi-scanner or intelligence services where policy permits submitting the hash (hashes are safe to query; submitting file contents externally is a separate decision governed by data-handling policy).
- File metadata: original filename, product and company names, version, size, and compile timestamp where available, compared against the file's claimed identity. Mismatches between claimed identity and path, signer, or metadata are a recurring masquerading signal.

Record reputation evidence in the finding, not just the conclusion: "SHA-256 ..., unsigned, first seen in fleet 2026-…, prevalence 1 host" lets a reviewer re-derive your verdict.

### Fleet scoping from one host

One confirmed host is a hypothesis about the fleet. Scoping converts it into an answer:

1. Extract the indicator set from the investigated host: hashes, file paths and names, command-line fragments distinctive to the activity, domains and addresses, registry artefacts, scheduled task or service names, and behavioural patterns (process lineage shapes).
2. Search the fleet for each indicator class over the exposure window (from first-seen minus a safety margin to now). Use the platform's hunting interface; on Defender XDR this is advanced hunting over the Device* tables, on other platforms their equivalent search or hunting modules.
3. Rank hits by corroboration: a host matching a hash plus the behaviour is in scope; a host matching only a common file name is a lead, not a case.
4. For each newly identified host, run the Phase 2 triage and Phase 3 investigation at a depth proportionate to corroboration.
5. Iterate: new hosts yield new indicators (different payload hashes, additional domains), which are re-searched until a full search round produces no new in-scope hosts. Record that closure condition; "we searched once" is not scoping.
6. Report scope as three numbers: hosts confirmed, hosts cleared by search, and hosts unsearchable (offline beyond retention, unenrolled, sensor-impaired) with the plan for each.

### Alert anatomy on major platforms (concept level)

Platforms differ in vocabulary, but the anatomy of an alert is constant: a detection logic matched telemetry, the platform assembled an entity-centred evidence set, assigned severity and a verdict or confidence, and grouped related alerts into an incident or story. The operator's skill is reading that assembly critically: what telemetry underlies it, what the platform concluded automatically, and what remains for the human.

Microsoft Defender for Endpoint and Microsoft Defender XDR. Defender for Endpoint provides endpoint detection with device timelines, automated investigation and response capabilities, and device actions including isolating a device, restricting application execution, and running antivirus scans. Its Live Response feature provides a remote shell session on a device for investigation and remediation commands, with an auditable session record. Defender XDR correlates Defender for Endpoint signals with identity, email, and cloud app signals into unified incidents. Advanced hunting exposes telemetry in documented tables queried with Kusto Query Language (KQL), including DeviceProcessEvents (process creation and related activity), DeviceNetworkEvents (network connections and related activity), DeviceFileEvents (file creation, modification, and related activity), DeviceRegistryEvents (registry changes), DeviceImageLoadEvents (library loads), DeviceLogonEvents, and DeviceEvents (a broad table carrying additional event types in an AdditionalFields payload). Representative real columns include Timestamp, DeviceName, DeviceId, FileName, FolderPath, SHA256, AccountName, InitiatingProcessFileName, InitiatingProcessFolderPath, InitiatingProcessCommandLine, RemoteIP, RemotePort, RemoteUrl, Protocol, TargetObject, and RegistryKey, varying by table. An illustrative, schema-faithful hunting pattern for scoping a hash across the fleet is:

```kusto
DeviceFileEvents
| where SHA256 == "275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f"
| project Timestamp, DeviceName, FileName, FolderPath, InitiatingProcessFileName
| order by Timestamp asc
```

And for reviewing process activity on one device around an alert:

```kusto
DeviceProcessEvents
| where DeviceName == "WS-1042"
| where Timestamp between (datetime(2026-03-14T08:00:00Z) .. datetime(2026-03-14T12:00:00Z))
| project Timestamp, FileName, FolderPath, ProcessCommandLine, InitiatingProcessFileName, AccountName
| order by Timestamp asc
```

Treat these as patterns to adapt in the console, verifying column names against the schema reference in the hunting interface, which is the authoritative source. Device isolation in Defender is performed from the device page or via API, supports selective isolation considerations for servers, and isolated devices retain a controlled channel to the Defender service; verify the current documented behaviour for your tenant before relying on specifics during an incident.

CrowdStrike Falcon. Falcon organises endpoint findings as detections within its console, supported by process and event search over the underlying telemetry, and groups related activity for investigation. Its remote response capability, Real Time Response, gives authorised operators a remote session on a host to run commands and scripts, retrieve and put files, and manage processes and the registry, within role permissions. Falcon's host containment action is network contain: a contained host's network communication is restricted while communication with the Falcon cloud is preserved so the host remains manageable. Detections carry tactic and technique labelling aligned to MITRE ATT&CK. Exact console names and workflows evolve; the operator concepts (detection triage, process graph review, remote response, network containment) are the durable content.

SentinelOne. SentinelOne organises activity into threat records with a storyline concept: a visualised chain of the processes and events associated with a threat, intended to let an operator review the sequence as one object rather than as isolated events. Documented response capabilities include killing malicious processes, quarantining files, disconnecting a device from the network while retaining management connectivity, and remediation and rollback features designed to reverse changes a threat made on Windows endpoints. As with all rollback-style features, treat the capability as documented assistance to eradication, verify its result in telemetry, and do not let its presence substitute for scoping: rollback on one host says nothing about the rest of the fleet.

Elastic Defend. Elastic Defend is the endpoint protection capability integrated with Elastic Security: it provides malware prevention, behavioural detections expressed as alerts in the Elastic Security app, rich host event data in Elasticsearch indices, and response actions including host isolation and process termination for supported hosts, plus a terminal-style response console for running commands on hosts in supported tiers. Its strength in operator terms is that endpoint telemetry lands in the same search platform as other log data, so hunting and correlation use one query environment (KQL and ES|QL in current versions). Verify which response features your licence tier includes before writing them into a runbook.

VMware Carbon Black. Carbon Black Cloud organises findings as alerts and observations over endpoint telemetry, with investigation views built around process trees and event timelines, watchlists and feeds for indicator-driven alerting, and remote response capability historically known as Live Response for shell access to endpoints. Host isolation (quarantine) is a documented response action. Product naming and console structure have changed across versions and ownership; anchor your runbook to the documentation for the version you operate.

Across all platforms, keep vendor claims at the level of well-documented capability, and keep your runbooks versioned against the documentation of the platform you actually run. Console layouts change faster than investigative method.

### ATT&CK mapping in endpoint work

Mapping observed behaviour to MITRE ATT&CK gives investigations a shared language and connects endpoint findings to coverage analysis. Map only what the telemetry plainly supports:

- T1059, Command and Scripting Interpreter: shells and interpreters (command prompt, PowerShell, Windows Script Host, and equivalents) executing attacker commands. The command line in the process event is the supporting evidence.
- T1055, Process Injection: code executing inside another process's space, supported by cross-process thread creation (Sysmon ID 8), suspicious process access patterns (ID 10), or image-load anomalies.
- T1071, Application Layer Protocol: command and control over web or other application protocols, supported by process-attributed network connections to external destinations, especially periodic or long-lived ones from unusual processes.
- T1105, Ingress Tool Transfer: tools or payloads brought onto the host, supported by a process writing an executable or script file shortly after network activity, or a download pattern in file and network events.
- T1562.001, Impair Defenses: Disable or Modify Tools: security tooling stopped, excluded, reconfigured, or blinded, supported by service state changes, tamper events, registry modification of security settings, or sensor health events.
- T1003-adjacent credential access behaviour is supported by process access to credential stores (for example, LSASS access patterns in Sysmon ID 10); cite the specific sub-technique only when the target process and access pattern justify it.

Discipline: a mapping is a claim about behaviour, and it belongs in findings with its supporting event references. Do not decorate reports with technique lists copied from a detection name without verifying the behaviour occurred; the platform's automated labelling is a starting hypothesis, not your finding.

### Containment decisions

Containment is a decision under uncertainty with costs on both sides. The candidate actions, from most to least disruptive in typical cases:

Isolate the host (network containment). The host's network communication is cut or restricted to the management channel. Stops command and control, lateral movement, and exfiltration from that host in one action. Costs: user downtime, loss of access to applications, potential loss of cloud-delivered telemetry upload during isolation, and business impact if the host is shared or a server. Isolation does not stop local destructive activity already running (encryption in progress continues offline), which is why isolation pairs with process termination for destructive threats.

Block a hash. The platform prevents execution of a specific file fleet-wide. Precise and low-impact, but brittle: a recompiled or polymorphic artefact has a new hash, and blocking does nothing about copies already running or about the persistence that launches them.

Block a domain or address. Network-level prevention of communication with known malicious infrastructure, at the EDR, DNS, proxy, or firewall layer. Effective against the known destination; ineffective against alternate channels, and risky when the destination is shared infrastructure (a blocked cloud or content-delivery address can break legitimate services). Prefer domain-level precision over address-level breadth where the platform allows.

Disable an account. Stops an intruder operating through a compromised identity, including on hosts you have not found yet. Costs: locks out the legitimate user, can break services if the account is a service account, and alerts the intruder that they are detected. Coordinate with identity operations and expect a password reset and session revocation to accompany it, or the disable is temporary theatre.

Kill a process / quarantine a file. Surgical, immediate, and often the right first move for a single malicious process or dropper. Insufficient alone when persistence, multiple components, or an interactive intruder is present: the operator who only kills the visible process schedules its return.

Decision factors to work through explicitly, in the record:

- Confidence: how certain is the malicious verdict? High-confidence destructive activity justifies immediate isolation; low-confidence suspicion justifies monitoring and evidence collection with a short review clock.
- Activity state: is the threat active now (running, connected, encrypting) or dormant (a file on disk, a persistence entry)? Active threats compress decision time.
- Asset role: workstation, server, domain controller, shared system, safety or operational system. Servers and domain controllers demand senior approval and often a different play: a domain controller's isolation affects authentication estate-wide, and an intruder on a domain controller is a forest-level incident, not a host incident.
- Evidence state: has volatile evidence been captured or consciously waived? Isolation and process termination both destroy state; for hands-on-keyboard intrusions, memory and live response collection before isolation can be the difference between scoping the incident and guessing at it.
- Reversibility and business window: can the action be undone in minutes if wrong? Who in the business owns the impact, and have they been told?

The standing rule: contain at the level of the problem you have evidenced. One malicious file does not automatically justify isolating a department's server; an interactive intruder on any host justifies isolating that host while you scope. Document decisions not to contain with the same care as decisions to contain.

### Response actions and live response hygiene

Response actions available across major platforms typically include: isolate or contain the host, kill a process, quarantine or delete a file, restore a file from quarantine, collect an investigation or triage package, run an antivirus scan, and open a remote response session (Live Response in Defender terminology, Real Time Response in CrowdStrike terminology, and equivalents elsewhere). Before using any of them in anger, confirm in your platform's documentation: which roles may run them, which device groups they apply to, whether they are queued while a host is offline and executed on reconnection, and how success or failure is reported. Verify effect in telemetry after execution.

Live response hygiene:

- A remote session on a compromised host is itself an event on that host. Everything you run becomes part of the host's telemetry and potentially visible to the intruder. Work deliberately: know the command before you open the session.
- Prefer read-only collection first: list processes, connections, persistence locations, and retrieve identified artefacts. Avoid running discovery tooling that writes extensively to disk on the host.
- Uploading tools to a compromised host is sometimes necessary and always a decision: the tool becomes an artefact on the host, may be interfered with, and must be removed afterwards. Prefer the platform's built-in collection capabilities and signed, known tools from a controlled library when upload is required.
- Collect volatile data in order of volatility when the case warrants it: memory capture before process termination, live connection and session state before isolation, in line with your forensic procedure. Memory collection is heavy (gigabytes, minutes of time, user-visible impact); reserve it for cases whose severity justifies it and where the capability is documented for your platform and role.
- Log every command and its output into the incident record (platforms typically retain session transcripts; export or reference them). An undocumented live response session is an audit failure and an investigative gap.
- Close sessions when done, remove uploaded files, and confirm removal.

Triage packages: most platforms can collect a curated bundle (system information, process and autorun data, logs, and platform-specific artefacts) from a host. Know what your platform's package contains, its size and collection time, where it is stored, who can download it, and its retention. Treat packages as sensitive evidence: they concentrate exactly the data an attacker or a privacy incident would want.

### Exclusions and tuning discipline

Exclusions are deliberate blind spots. Every platform supports them because legitimate software sometimes cannot coexist with default inspection: exclusions exist for performance, for compatibility, and for false-positive control. Every exclusion is also an attacker's map: activity placed in an excluded path, or performed by an excluded process, may be uninspected and unalerted. Exclusion management is therefore a security control, not an administrative convenience.

Exclusion types (vocabulary varies by platform):

- Path exclusions: a file, folder, or wildcard path exempted from some or all inspection. The broadest and most dangerous type, especially when the path is user-writable. A folder any user can write to, excluded from scanning, is a standing invitation.
- Hash exclusions (allow-listing by hash): a specific file version is permitted. Precise, but brittle across updates; the exclusion silently stops applying (safe failure) or, worse, is broadened by an operator tired of updating it (unsafe drift).
- Signer or certificate exclusions: files signed by a given certificate are trusted. Efficient for large vendors; risky when the signer is broadly used or when the exclusion ignores path and behaviour entirely.
- Process exclusions: activity by a named process is exempted from inspection or from specific protections. Dangerous in proportion to what that process can be made to do: excluding a scripting host, a shell, or a LOLBin-capable binary removes oversight of exactly the processes investigations depend on.
- Behavioural or detection-specific exceptions: a specific detection is suppressed for a specific entity or scope. Usually the best-scoped tool for false positives, because the blind spot is one analytic on one entity rather than a whole path for all analytics.

Discipline rules:

1. Every exclusion requires a documented business or technical justification, a named requester and approver, the exact scope (paths, hosts or device groups, protection layers affected), a creation date, and an expiry or review date. No permanent, unexplained exclusions.
2. Scope to the smallest unit that solves the problem: one device group before the fleet, one detection before all protections, one exact path before a wildcard.
3. Never exclude user-writable locations broadly, never exclude entire drives, and never exclude a process that can execute arbitrary code unless a senior approver accepts the risk in writing.
4. Review on a cadence: report exclusion count, age distribution, and exclusions with no review in the period. Expire by default; renewal requires the justification to still be true.
5. Monitor excluded territory: periodically search telemetry for other processes writing to or executing from excluded paths. Attackers who learn the exclusion list (from a compromised admin account, a leaked configuration, or trial and error) stage tooling there. Unexpected executables in excluded backup, database, or line-of-business folders are a detection opportunity precisely because nobody watches them.
6. Vendor-recommended exclusions (for databases, mail systems, and similar) are a starting set, not an exemption from the rules: apply them scoped, document the vendor source, and review them like any other.
7. Reconcile exclusions after incidents: if an incident touched an excluded path or process, that exclusion is reviewed as part of the incident, not at the next quarterly cycle.

Alert tuning loop: dispositions feed metrics; metrics identify the noisiest and least faithful detections; each noisy detection is resolved by fixing the underlying benign behaviour, scoping an exception to the exact entity, adjusting policy, or escalating a detection change to detection engineering with the evidence attached. Never tune by suppressing a detection fleet-wide to make a dashboard quieter: the metric improves and the defence worsens, and the record of why must be able to survive review.

### Tamper protection and sensor evasion awareness

Defensive survey level: once an intruder holds administrative or kernel-level control, the sensor is an obstacle to remove. Documented adversary behaviour includes stopping or disabling security services, modifying security product registry settings, adding exclusions, uninstalling agents, booting into reduced environments, and abusing vulnerable signed drivers to gain the kernel access needed to blind tooling. The operator's counters are architectural, not heroic:

- Tamper protection enabled on every policy, with attempts alerted and triaged as security events.
- Sensor health as a monitored signal: a host whose sensor stops reporting during suspicious activity is escalated, not merely queued for IT repair.
- Defence in depth around the sensor: administrative privilege minimised on endpoints, application control limiting what can execute, and network telemetry independent of the host so a blinded host is still visible from the wire side.
- Configuration change auditing: platform policy changes, exclusion additions, and sensor configuration changes (compare Sysmon ID 16 in Sysmon estates) reconciled against change records.

The operator does not need offensive detail here. The operational point is that sensor silence and sensor tampering are findings, and the investigation plan must include what to do when the primary evidence source is the thing under attack: fall back to network, identity, and adjacent-host telemetry, and treat the affected host's recovery as a reimage-class decision.

### Persistence mechanisms as seen in telemetry

Persistence is where eradication succeeds or fails, so the operator needs a working catalogue of what persistence looks like in endpoint telemetry on Windows, expressed as observable artefacts rather than as theory.

Autostart extensibility points in the registry. Registry value sets (Sysmon IDs 12 and 13, DeviceRegistryEvents on Defender) under well-known Run and RunOnce keys, service configuration keys, and logon-related keys are the classic signal. The investigative value is in the combination: the writing process, the target object, and the value data pointing to a binary path. A legitimate software install writes many such values from an installer process during a change window; a single value written by an interpreter or an office application pointing into a user profile path is a different object entirely.

Scheduled tasks. Task creation produces file events (task files in the system tasks directory), registry artefacts, and process events for the task tooling or the Task Scheduler service. Telemetry questions: which process created the task, what action does it run, what trigger, and as which account? Tasks running user-writable binaries at logon or on a short interval are a recurring intruder pattern.

Services. New service installation appears as registry activity under the services hive, file creation of the service binary, and, in Windows eventing, service installation records. The EDR view joins these: a non-installer process writing a service binary and its registry entry, followed by the service host spawning the payload, is a coherent persistence and execution chain.

WMI event subscriptions. Sysmon IDs 19, 20, and 21 exist for this. A new filter, consumer, and binding triple created outside systems-management change activity is high-interest persistence, because it survives reboots and is invisible to operators who only check Run keys and tasks.

Startup folders, logon scripts, and profile artefacts. File creation in per-user and all-users startup locations by a non-installer process is directly visible in file events. Correlate with the next logon's process events to prove the mechanism actually fired.

DLL search-order and side-loading persistence. Image-load events showing a trusted signed executable loading an unsigned library from its own application directory in a user-writable location indicate a persistence-and-execution pairing that survives because the launcher looks legitimate. The file event that placed the library there is usually in telemetry and identifies the dropper.

Account and access persistence. New local accounts, group membership changes, and remote access tooling installations extend persistence beyond the host's artefacts. Endpoint telemetry shows the processes that performed them; identity telemetry confirms the result. Both views belong in the eradication checklist.

For every mechanism found, the investigation record needs three entries: the artefact itself, the evidence event that proves it, and its removal or legitimacy justification. A persistence list built only from the original alert's artefacts is the most common reason "eradicated" hosts are re-compromised within days.

### Credential access investigation patterns

Endpoint telemetry is often the first place credential theft becomes visible, because the theft is a host behaviour before it is an identity event.

The LSASS pattern. Tools that dump credentials from the Local Security Authority process memory must open a handle to that process with access rights sufficient to read its memory. In Sysmon terms this is Event ID 10 with TargetImage being the LSASS executable, an unusual SourceImage, and a GrantedAccess mask consistent with memory reading. In vendor telemetry the equivalent is a process-access event or a dedicated credential-theft detection. Legitimate accessors exist and are few: known security products, system components, and some backup or management agents, each with stable paths and signers. Any new accessor is investigated the same day it is first seen, whether or not a detection fired.

Other credential stores leave other traces: file reads or copies of the SAM, SYSTEM, and SECURITY hives; volume shadow copy creation followed by reads of hive files from the shadow device; access to browser credential and cookie stores by processes that are not the browser; and reads of credential vault files by unsigned or user-path processes. File and raw-access events (Sysmon IDs 11 and 9, plus process events for shadow-copy tooling) carry this evidence.

Response implications are identity-shaped, not host-shaped. If credential access plausibly succeeded on a host, every credential that was live on that host is in scope for reset or review: the interactive user's, any administrative accounts used on it, and service accounts running there. The endpoint operator's job is to produce the list of accounts exposed (from logon events and process user fields) and hand it to identity operations with the evidence; declaring the host clean without that handoff leaves the incident open in the place the intruder will actually use.

### Lateral movement signals on endpoints

Lateral movement is a fleet pattern, but it is proven host by host.

Inbound evidence on the target host: logon events of a new or remote type for an account that does not normally use the host; service installation and remote service execution artefacts; administrative share access followed by file creation in system locations; remote scheduled task creation; and broker processes (services, WMI, DCOM, remote management tooling) spawning shells or payloads. The tell is the parent: a shell whose ancestor chain roots in a service or broker rather than in an interactive logon is a remote execution artefact until proven otherwise.

Outbound evidence on the source host: a single process or user authenticating to many hosts in a short window, remote administration tools or interpreters spawning network connections to internal addresses on administrative ports, and file writes to administrative shares on other hosts.

Scoping discipline: when one host shows hands-on-keyboard activity, assume movement until the telemetry says otherwise. Search for the intruder's tooling hashes and command-line patterns on all hosts, search identity data for the involved accounts' logons across the fleet in the window, and prioritise hosts where the account is privileged. The endpoint record and the identity record must agree at closure; discrepancies are open questions, not rounding errors.

### Destructive and ransomware behaviour in telemetry

Destructive activity compresses every timeline in this skill, and its telemetry signature is distinctive enough to pre-authorise action in most authority matrices.

Observable pattern, in rough sequence: discovery commands from a single process tree (account, group, network, and system enumeration utilities); defence impairment attempts (security service stops, backup and shadow copy deletion commands, exclusion changes); staging or tool transfer (new executables in user-writable paths); then mass file impact: one process opening, renaming, or overwriting files across many directories at high rate, extension changes at scale, ransom note files created in many folders, and shadow copy deletion if it did not happen earlier.

Operator actions on credible observation of the mass-impact phase: isolate the host immediately and terminate the encrypting process where the platform allows, in parallel rather than in sequence; expand scoping to every host the involved account and tooling touched, because encryption is rarely a single-host event; preserve the note files, samples, and hashes for intelligence and decryption research channels; and engage the incident's business continuity path, since recovery is now a restore problem as much as a security problem. Evidence niceties that apply to quiet intrusions do not delay containment here, and the record should say so plainly.

### Benign patterns that mimic attacks

Fidelity improves when operators learn the fleet's legitimate attack-shaped behaviour. Recurring examples:

- Software deployment and management agents run shells, execute unsigned-looking scripts, create services and tasks, and spawn trees that resemble intrusions. Their defence is identity: stable paths, stable signers, patterned fleet-wide prevalence tied to deployment rings, and change records.
- Backup and restore software performs raw disk reads (Sysmon ID 9 territory), changes file timestamps (ID 2), and touches enormous file counts. Schedule and process identity separate it from theft tooling.
- Vulnerability scanners and IT inventory tools perform process access, remote service activity, and broad enumeration from known scanner hosts and service accounts.
- Developers and administrators legitimately run interpreters, download tooling, compile unsigned binaries in user paths, and access credential stores for their own tooling. Their hosts and accounts need the same investigation when the pattern deviates, and faster clearance when it matches their established baseline.
- Updaters for browsers and line-of-business applications write executables and load new modules on schedules that correlate with vendor release cycles.

The method for all of them is identical: establish the baseline (prevalence, signer, path, schedule, change record) and disposition against it. "Known tool" is a conclusion reached from evidence, recorded once, and re-verified when any element changes; it is never a standing verbal exemption.

### Hunting in endpoint telemetry

Hunting is investigation without an alert: forming a hypothesis from intelligence or from this skill's patterns, and testing it against telemetry.

A workable hunt cycle:

1. State the hypothesis as observable behaviour: "an unsigned process executing from a user-writable path that spawns an interpreter and makes an external connection," not "find the APT."
2. Translate it into the platform's query language over a defined window and scope, using documented tables and fields only, and save the query with the hunt record.
3. Triage hits with the same Phase 2 method as alerts. Most hits in a well-formed hunt are baseline noise the hypothesis failed to exclude; refine the hypothesis, not just the query.
4. Record outcomes in all cases: hits investigated, true activity found, baseline patterns identified (which feed tuning), and the residual gap (telemetry that would be needed to test the hypothesis properly).
5. Promote proven hunts: a hypothesis that repeatedly finds real risk becomes a candidate custom detection for detection engineering, with the hunt evidence attached.

Hunts that reliably pay in endpoint data: rare parent-child pairings, first-seen executables with network activity, process access to credential stores, new persistence artefacts fleet-wide, execution from excluded paths, and sensor-health anomalies correlated with user-reported issues.

### Servers and special-role hosts

Servers concentrate risk and break workstation assumptions, so they get explicit treatment.

- Change correlation is stronger and more available: server changes flow through change management, so unexplained artefacts have fewer legitimate hiding places. Use the change record aggressively in triage.
- Isolation is a business decision with service owners, maintenance windows, and clustering or failover implications. Know for each critical service whether isolation of one node is survivable, and pre-agree the authority path.
- Domain controllers are identity infrastructure. Hands-on-keyboard compromise of a domain controller is treated as compromise of the identity system itself: containment, credential resets, and recovery follow the identity incident plan, and clean-in-place is rarely the answer.
- Multi-user hosts (terminal servers, shared jump hosts) complicate user attribution: process and logon session identifiers, not host identity, carry the investigation.
- Operational technology and medical or safety systems may prohibit isolation, scanning, or agent actions entirely under their own safety regimes. The endpoint operator's role there is evidence and escalation into the specialist regime, not improvisation.

### Severity adjustment in practice

Platform severity is a property of the detection; operational priority is a property of the detection in your environment. Adjust deliberately, and record the adjustment factors so another operator reaches the same priority from the same alert.

Factors that raise priority:

- The affected account is privileged, or the host provides a privileged service.
- Execution clearly succeeded: the process ran, spawned children, and communicated, rather than being blocked at launch.
- The behaviour chain is multi-stage: delivery, execution, persistence, and communication present together indicate an operator or a capable automated intrusion, not a stray unwanted program.
- Corroborating signals exist in other XDR domains for the same user or host in the same window.
- The host or its peers show sensor impairment in the same window.

Factors that lower priority (never to automatic closure):

- The artefact matches an established baseline exactly: same signer, path, hash lineage, prevalence pattern, and a matching change or deployment record.
- The detection is a reputation or intelligence match for a file that telemetry shows was never executed on any host.
- The behaviour is fully explained by a documented business process whose owner confirms it for this occurrence.

Potentially unwanted programs and adware-class detections deserve a middle path: they are rarely incidents, but their presence proves a delivery channel (bundled installers, drive-by downloads, permissive software habits) that the next, worse payload can reuse. Disposition them, remove them through normal software management, and count their recurrence rate as an exposure metric.

### Handling offline, missing, and reappearing hosts

Hosts vanish mid-investigation: laptops close, virtual machines are suspended, servers are rebuilt by teams who have not heard about the incident. Procedure for each case:

- Offline but enrolled: queue the needed actions where the platform supports queued device actions, set a reappearance watch, and pursue the user or asset owner through IT channels in parallel. Record the host as unsearchable, not cleared.
- Reappearing after absence: expect a burst of queued telemetry upload. Re-run the scoping searches for the full absence window before dispositioning anything, because the decisive events may have only just arrived.
- Rebuilt or reimaged before investigation completed: the host evidence is gone; record what was lost, shift the investigation's weight to network, identity, and peer-host telemetry for the relevant window, and feed the process failure (a rebuild happened without security clearance) into the incident's lessons learned.
- Never found: escalate through asset management. A host that appears in identity or network records, was in an incident's scope, and cannot be located is an open risk item with a named owner until resolved.

### Correlating endpoint findings with identity and network context

XDR correlation is a method, not only a product feature. For any confirmed endpoint finding, the operator assembles three views and checks that they tell one story.

Identity view: which accounts were active on the host, where else those accounts authenticated in the window, whether those authentications succeeded, and whether any account shows impossible or unusual patterns (new device, new location, privilege change) near the endpoint events.

Network view: what the host's traffic looks like from off-host sources (proxy, DNS resolver, firewall, flow records) for the same window. Agreement between host-attributed connections and network records raises confidence in both; disagreement is investigated, because it can indicate host telemetry gaps, traffic channels the sensor does not attribute, or simple clock problems that must be fixed before the timeline is trusted.

Email and cloud view, where licensed and authorised: whether the involved user received a plausible delivery vehicle, and whether the involved accounts show new rules, grants, or application consents in the window. These findings frequently re-order the incident's true start time earlier than the first endpoint event.

The correlation is written into the Path section of the report: which external views were checked, what they added, and what they ruled out. An endpoint-only closure for an incident with identity-shaped evidence (credential access, lateral movement) is an incomplete closure.

### Metrics that describe the programme

- Sensor coverage: percentage of in-scope inventory with a healthy, current sensor; count of hosts unseen beyond the threshold; count in degraded modes. Owner: platform operations. Reviewed routinely, not only at incidents.
- Mean time to triage and mean time to contain: measured from alert creation to recorded verdict, and from confirmed malicious verdict to verified containment. Segment by severity; a single blended number hides the cases that matter.
- Alert fidelity: percentage of alerts closed as true positive, benign positive (real behaviour, legitimately present), and false positive, by detection. Fidelity by detection drives the tuning loop; fidelity overall describes analyst load.
- Exclusion posture: total exclusions, exclusions by type, median age, count past review date, count scoped fleet-wide. A rising count with rising age is accumulating blind risk.
- Scoping completeness: for confirmed incidents, the ratio of hosts found in the first search round to hosts found in total. Repeated late discoveries mean indicator extraction or search practice needs work.
- Evidence completeness: percentage of contained incidents with timeline, indicator set, and action log attached at closure. This is the metric that determines whether the next team, auditor, or court can use your work.

## Tooling

> [!TIP]
> Capability first, example tools second. Any platform or tool listed must be validated against your environment, licensing, and documentation before operational use.

Endpoint detection and response platforms (the console of record):

- Capability required: continuous behavioural telemetry collection, alerting, fleet-wide search or hunting, device actions (isolate, kill, quarantine), remote response, role-based access, audit logging, health and tamper reporting.
- Examples: Microsoft Defender for Endpoint (with Defender XDR for correlation and advanced hunting), CrowdStrike Falcon, SentinelOne Singularity, Elastic Defend, VMware Carbon Black Cloud. Select and operate per your organisation's deployment; the investigative method in this skill is platform-independent.

Telemetry sources and collection:

- Capability required: rich operating-system event collection to complement or extend the EDR sensor, centralised and queryable.
- Examples: Microsoft Sysmon with a maintained configuration (the Sysinternals distribution is the canonical source; community-maintained configuration projects are widely used starting points and must be reviewed before deployment), Windows Event Forwarding, osquery for fleet-wide state queries, and the audit frameworks native to macOS and Linux estates.

Investigation and analysis support:

- Capability required: timeline assembly, hash and reputation lookup, log and event querying at scale, and case documentation.
- Examples: the XDR/SIEM hunting interface of your platform (KQL in Defender XDR advanced hunting and in Elastic where applicable), spreadsheet or notebook tooling for timeline work on small cases, Velociraptor for authorised fleet-wide forensic artefact collection in environments that operate it, and your organisation's case management system.

Evidence collection:

- Capability required: triage package collection through the EDR platform, and, where justified and authorised, memory capture and disk imaging under forensic procedure.
- Examples: platform-native investigation packages and live response collection; dedicated forensic tooling selected and validated by your forensic function. Tool choice here is procedure-driven, not operator preference.

Validation and lookup:

- Capability required: verify hashes, signatures, and file identity locally before trusting external reputation.
- Examples: operating-system signature verification utilities (such as Sigcheck from Sysinternals on Windows), local hash utilities, and your threat intelligence platform of record for indicator context.

## Operations deep dives

The sections above define the investigation method. The sections below are the standing operations that keep the platform trustworthy between incidents: sensor lifecycle, detection content lifecycle, queue operations, per-telemetry investigation workflows with working queries, response tradecraft, the platform protection features (ASR, controlled folder access, exploit protection), multi-tenant patterns, and the failure modes that quietly degrade programmes.

### Sensor deployment rings and version governance

Treat the sensor like production software with a blast radius, because it is one: a defective sensor update can impair thousands of endpoints at once, and a sensor fleet left unpatched carries known detection gaps.

- Ring structure. Maintain at least three rings: a lab ring (test machines and representative images), a pilot ring (IT and security staff workstations plus a sample of each server role, roughly 1–5% of the fleet), and a broad ring (everyone else). Promote on evidence, not on calendar: a ring advances when the pilot ring shows no new sensor-health regressions, no CPU or boot-time regression beyond the agreed threshold, and no spike in tamper or crash events for a defined soak period (48–72 hours is a workable default for client operating systems, longer for servers).
- Health gates between rings. The gate metrics are queryable, not impressions. On Defender, current state per device is in the DeviceInfo advanced hunting table:

```kusto
DeviceInfo
| where Timestamp > ago(1d)
| summarize arg_max(Timestamp, *) by DeviceId
| summarize Devices = count() by SensorHealthState, OnboardingStatus
| order by Devices desc
```

Healthy fleets show the overwhelming majority as Active and Onboarded. Any growth in "Impaired communications", "Impaired functionality", or "No sensor data" during a ring promotion halts the promotion until explained.

- Version lag as a tracked number. Record median and 90th-percentile sensor version lag against the approved version weekly. A fleet where the median is current but the tail is six months old has a coverage problem concentrated exactly where nobody looks: rarely used servers, lab machines, and laptops that are offline during update windows.
- Rollback and pause. Know, before you need it, how your platform pauses a rollout and whether sensor downgrade is supported or requires reinstall. Record the procedure in the runbook; discovering it during a bad update doubles the incident.
- Change records. Every ring promotion is a change with a ticket, so that when an incident timeline crosses a sensor update, the operator can distinguish "the sensor changed" from "the adversary acted" — the two produce superficially similar health and telemetry gaps.

### Tamper protection management

Tamper protection is the control that keeps endpoint policy endpoint-proof: with it on, local administrators (and malware running as one) cannot disable real-time protection, modify exclusions, or change security settings outside the management plane. Operating it well is mostly about the exceptions process.

- Default posture: on, everywhere, managed centrally (Intune, Group Policy, or the Defender portal for Defender; console policy for other platforms). A device where tamper protection is off is a finding, reported alongside sensor health, not a configuration footnote.
- Troubleshooting mode is the sanctioned exception. Defender's troubleshooting mode lets an authorised administrator make temporary local changes on a device for diagnosis; it is time-boxed (up to 12 hours) and requested through the Defender portal. The operational rule: troubleshooting mode is granted per device, per ticket, and its expiry is verified. A device still in troubleshooting mode at the next health review is escalated, because the window it opens is exactly the window an intruder needs.
- Tamper attempts are telemetry. Attempts to stop the sensor or modify protected settings surface as tamper and health events in the console. Triage them like detections: most are curious administrators or broken scripts, but the pattern — repeated attempts from one host or one account — is an impairment precursor and maps to ATT&CK T1562.001 when adversarial.
- Build and recovery edge cases. Devices reimaged, restored from backup, or migrated between tenants can silently lose tamper protection state. Add "tamper protection verified on" to the post-build checklist and to the recovery validation phase of any incident that touched the host.

### Exclusion governance as a risk process

The Techniques section states the discipline rules; this is the operating process that enforces them at scale.

1. Intake. Exclusion requests arrive on a form, not in chat: requester, business justification, exact path, process, hash, or signer, device group scope, protection layers affected, expected duration, and the vendor or engineering evidence that the exclusion is required. Incomplete forms are returned, not negotiated in the console.
2. Risk scoring. Score each request on three axes before approval: writability (can standard users write to the excluded path?), executability (can the excluded item run arbitrary code — interpreters, shells, and script hosts score maximum), and scope (single device group versus fleet-wide). Any request scoring maximum on writability or executability requires senior security approval with written risk acceptance, regardless of the requester's seniority.
3. Compensating monitoring. Every approved broad exclusion ships with a watch: a scheduled hunt over the excluded territory (see the hunting integration section) searching for processes other than the intended one writing to or executing from the excluded path. An exclusion without a watch is an unmonitored blind spot.
4. Expiry mechanics. Exclusions are created with an expiry or review date, and the register — not memory — drives renewal reviews. Renewal requires the requester to re-justify; silence expires the exclusion. Track "exclusions expired without review" as a defect count, not an administrative statistic.
5. Register reconciliation. Monthly, export the platform's actual exclusion set and diff it against the approved register. Differences in either direction are findings: unregistered exclusions are unauthorised blind spots; registered-but-absent exclusions mean the business problem silently returned as alert noise or broken software.

### Detection content lifecycle

Detections are content with a lifecycle, and operations owns most of it. Rule authoring syntax and Sigma conversion belong to the detection-engineering skill; this section is the operational lifecycle wrapped around that work.

- Intake of detection ideas. Sources: incident findings (the Phase 7 feedback loop), hunt promotions, threat intelligence behaviours, and vendor gaps observed in validation exercises. Each idea is recorded with the behaviour it targets, the ATT&CK technique it maps to, the telemetry it needs, and the benign triggers expected in this fleet — a detection whose benign triggers nobody listed will be tuned blind later.
- Authoring workflow. Detections are managed as code (detection-as-code): the rule lives in version control, is reviewed like code, is tested against recorded benign and malicious telemetry samples before deployment, and ships first in alert-only or low-severity mode where the platform supports staged rollout. The deployment record links rule version, author, reviewer, test evidence, and the incident or intelligence that motivated it.
- False-positive taxonomy. Disposition every closed alert into exactly one class, because each class has a different fix:
  - True positive, malicious: the behaviour occurred and was hostile. Fix: none to the rule; record it as detection success.
  - True positive, benign: the behaviour occurred exactly as the rule describes and is legitimate here (an administration tool doing administration things). Fix: scope an entity-level exception or add environment context to the rule; do not weaken the logic for everyone.
  - False positive, logic error: the rule matched something its author did not intend — an over-broad path match, a missing parent-process constraint. Fix: correct the rule. An exception here papers over a defect that will recur in new shapes.
  - False positive, telemetry artefact: the event matched because of how the sensor records the world — a brokered parent process, a system binary renamed during servicing. Fix: rule or platform context, documented so the next operator recognises the artefact class.
- Tuning backlog. Maintain a ranked backlog: detections ordered by alert volume × benign rate × analyst minutes per disposition. Work the top of the list weekly. A detection generating 400 benign alerts a month at 6 minutes each consumes roughly 40 analyst-hours a month; that arithmetic, not frustration, is the case for tuning it first.
- Retirement. Detections whose telemetry source vanished, whose threat is obsolete, or whose signal is fully duplicated by a platform detection are retired through the same review as creation. Unowned zombie rules still fire, still page, and still teach analysts to ignore the queue.
- Validation. Periodically re-test production detections against known-bad behaviour in a lab (Atomic Red Team-style technique tests are the common pattern) and confirm the alert fires, routes to the right queue, and carries enough evidence to triage. A detection that exists but no longer fires is worse than none: it is still counted in coverage reporting.

### Alert queue operations and SLA design

- Queue segmentation. Work the queue by severity lanes, not as one list. Critical and high alerts get a named owner on receipt; medium alerts are batched into triage blocks; low and informational alerts are reviewed in aggregate for pattern — a rising low-severity trend is often a tuning problem or intrusion probing, and is invisible if each alert is closed individually.
- SLA design (a starting point; adjust to staffing reality and record the adjustment). Critical: triage verdict within 15 minutes, containment decision within 1 hour. High: verdict within 1 hour, containment decision within 4 hours. Medium: verdict within 1 business day. Low: disposition within 5 business days, or governed auto-closure with sampled human review. The SLAs that matter are time-to-verdict and time-to-containment-decision, not time-to-close: closing is paperwork, verdicts are safety.
- Measure from platform timestamps, not ticket edits: alert creation to first recorded disposition for verdict time; malicious-verdict timestamp to verified containment action for containment time. On Defender XDR the raw material is the AlertInfo table; a queue-shape view starts as:

```kusto
AlertInfo
| where Timestamp > ago(30d)
| summarize Alerts = count() by Severity, Category, DetectionSource
| order by Severity asc, Alerts desc
```

- Handoff discipline. Alerts do not hand off as "still looking at it". A handoff carries: current verdict and confidence, evidence gathered, searches already run (so they are not repeated), containment state, and the specific next question. Across shifts and time zones this is the difference between an investigation and a relay race that drops the baton nightly.
- Queue hygiene metrics: alerts awaiting first touch older than their lane SLA (the ageing count), alerts reopened after closure, and percentage of alerts closed without disposition. All three are reviewed weekly by the queue lead; all three predict alert fatigue before analysts report it.

### Investigation workflow: process tree and command-line analytics

Given a suspicious process instance, the workflow is mechanical:

1. Anchor the instance by its unique process identifier and creation time, then pull the full descendant set for the session window, not just direct children — payload chains hide at grandchild depth.
2. Extract every distinct command line in the tree and read them as the intruder's script: discovery commands reveal what they were looking for; encoded or concatenated strings reveal what they were hiding.
3. For each node, record signer, path class (system directory, program files, user-writable, temporary), and fleet prevalence of the exact command line, not just the binary: `powershell.exe` is everywhere, while `powershell.exe -nop -w hidden -enc` followed by a long base64 string is a fingerprint.

Command-line analytics that pay rent as standing queries. Encoded and download-cradle PowerShell across the fleet:

```kusto
DeviceProcessEvents
| where Timestamp > ago(7d)
| where FileName in~ ("powershell.exe", "pwsh.exe")
| where ProcessCommandLine has_any ("-EncodedCommand", "-enc ", "FromBase64String", "DownloadString", "DownloadFile", "Invoke-Expression", "Net.WebClient")
| project Timestamp, DeviceName, AccountName, ProcessCommandLine, InitiatingProcessFileName, InitiatingProcessCommandLine
| order by Timestamp desc
```

Office applications spawning execution children — the delivery pattern behind most attachment-borne intrusions:

```kusto
DeviceProcessEvents
| where Timestamp > ago(7d)
| where InitiatingProcessFileName in~ ("winword.exe", "excel.exe", "powerpnt.exe", "outlook.exe", "msaccess.exe", "visio.exe")
| where FileName in~ ("cmd.exe", "powershell.exe", "pwsh.exe", "wscript.exe", "cscript.exe", "mshta.exe", "rundll32.exe", "regsvr32.exe", "certutil.exe")
| summarize Executions = count(), Devices = dcount(DeviceName), FirstSeen = min(Timestamp), LastSeen = max(Timestamp) by InitiatingProcessFileName, FileName, ProcessCommandLine
| order by Devices asc, Executions desc
```

Reading the output: the high-device-count rows are the fleet's software baseline; the single-device rows with interpreter children are investigations. Record the baseline rows into the benign-pattern register rather than re-deriving them on every run.

### Investigation workflow: network connection correlation

The endpoint's decisive advantage is attribution: every connection has an owning process. The workflow:

1. From the process tree, list every external destination the tree touched, with first and last connection time per process. A process that connected before it wrote its payload file tells a download story; one that connected only after tells a command-and-control or exfiltration story. The file/network ordering is the finding.
2. Check destination prevalence fleet-wide. A domain contacted by 40% of the fleet is infrastructure; a domain contacted by one host, first seen today, is a lead.
3. Assess periodicity and volume shape. Regular-interval small connections from a non-browser process are beacon-shaped; a single large outbound transfer shortly after archive-file creation is exfiltration-shaped. State the shape in the finding rather than asserting the conclusion outright.

Rare-destination screen — public destinations touched by very few devices, per owning process:

```kusto
DeviceNetworkEvents
| where Timestamp > ago(7d)
| where RemoteIPType == "Public"
| where ActionType == "ConnectionSuccess"
| summarize Devices = dcount(DeviceName), Connections = count(), FirstSeen = min(Timestamp), LastSeen = max(Timestamp) by InitiatingProcessFileName, RemoteIP, RemotePort
| where Devices <= 3
| order by Devices asc, Connections desc
```

Beacon-shape screen — many connections spread over hours from one process to one destination:

```kusto
DeviceNetworkEvents
| where Timestamp > ago(24h)
| where RemoteIPType == "Public"
| where ActionType == "ConnectionSuccess"
| summarize Connections = count(), First = min(Timestamp), Last = max(Timestamp) by DeviceName, InitiatingProcessFileName, RemoteIP, RemotePort
| extend WindowMinutes = datetime_diff("minute", Last, First)
| where Connections >= 20 and WindowMinutes >= 120
| extend MeanIntervalMinutes = round(WindowMinutes * 1.0 / Connections, 1)
| order by Connections desc
```

Caveat recorded with any beacon finding: update checks, product telemetry, and presence clients are legitimately periodic. The discriminator is the owning process and the destination's baseline, not periodicity alone.

### Investigation workflow: file and registry timeline building

When the question is "what did this host do between T1 and T2", build one merged timeline instead of four separate console views. In advanced hunting the union pattern is:

```kusto
let TargetDevice = "WS-1042";
let WindowStart = datetime(2026-03-14T08:00:00Z);
let WindowEnd = datetime(2026-03-14T12:00:00Z);
union
    (DeviceProcessEvents
     | where DeviceName == TargetDevice and Timestamp between (WindowStart .. WindowEnd)
     | project Timestamp, Source = "Process", Detail = strcat(FileName, "  ::  ", ProcessCommandLine), Actor = InitiatingProcessFileName),
    (DeviceFileEvents
     | where DeviceName == TargetDevice and Timestamp between (WindowStart .. WindowEnd)
     | project Timestamp, Source = ActionType, Detail = strcat(FolderPath, FileName), Actor = InitiatingProcessFileName),
    (DeviceRegistryEvents
     | where DeviceName == TargetDevice and Timestamp between (WindowStart .. WindowEnd)
     | project Timestamp, Source = ActionType, Detail = strcat(RegistryKey, " \\ ", RegistryValueName, " = ", RegistryValueData), Actor = InitiatingProcessFileName),
    (DeviceNetworkEvents
     | where DeviceName == TargetDevice and Timestamp between (WindowStart .. WindowEnd)
     | project Timestamp, Source = ActionType, Detail = strcat(RemoteIP, ":", tostring(RemotePort), " ", RemoteUrl), Actor = InitiatingProcessFileName)
| order by Timestamp asc
```

Read the merged output for causality seams: a registry value set immediately followed by a process start of the value's target proves a persistence mechanism fired; a file created in a startup path followed at next logon by that file executing proves the mechanism end to end. Mark each seam in the written timeline — seams are what eradication checklists are built from.

The hash pivot that starts most fleet scoping is the same shape in every hunting interface. The hash below is the SHA-256 of the EICAR anti-malware test file, used so the pattern can be validated safely; substitute the investigation's hash in real work:

```kusto
DeviceFileEvents
| where Timestamp > ago(30d)
| where SHA256 == "275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f"
| project Timestamp, DeviceName, FileName, FolderPath, InitiatingProcessFileName, InitiatingProcessCommandLine
| order by Timestamp asc
```

### Vendor-neutral query patterns: CrowdStrike Event Search (SPL)

CrowdStrike's Event Search uses Splunk-style SPL over named event classes; the durable skill is the field model. `event_simpleName` selects the event class (ProcessRollup2 for process execution, DnsRequest for DNS queries, NetworkConnectIP4 for IPv4 connections), and fields such as ComputerName, UserName, FileName, CommandLine, and SHA256HashData carry the record. The same encoded-PowerShell hunt as the KQL above, in SPL:

```spl
event_simpleName=ProcessRollup2 FileName=powershell.exe (CommandLine="*EncodedCommand*" OR CommandLine="*DownloadString*" OR CommandLine="*FromBase64String*")
| stats count AS executions, dc(aid) AS hosts, earliest(_time) AS first_seen, latest(_time) AS last_seen BY ComputerName, UserName, CommandLine
| sort - executions
```

Rare-domain screen over DNS telemetry — domains resolved by very few hosts in the fleet:

```spl
event_simpleName=DnsRequest
| stats dc(aid) AS hosts, count AS queries BY DomainName
| where hosts <= 3
| sort - queries
```

Hash prevalence — the first question for any artefact, in any console (again the EICAR test hash, for safe validation of the pattern):

```spl
SHA256HashData=275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f
| stats dc(aid) AS hosts, count AS events, values(event_simpleName) AS event_types BY ComputerName
```

Note: Falcon's newer LogScale-based search uses a different query language over the same event model. Verify which search your console exposes and translate the field logic, not the syntax, between them.

### Response tradecraft: host isolation decision criteria

Work these signals explicitly in the incident record; they convert the containment discussion from instinct into a reviewable decision.

- Destructive behaviour in progress (mass file modification, shadow-copy deletion commands already run): isolate the host and terminate the encrypting process in parallel, immediately, on pre-authorised authority. Evidence collection does not precede this.
- Interactive intruder session active (hands-on-keyboard process tree, live external connections) on a workstation: isolate now; collect volatile evidence through live response first only if it can start within minutes and the threat is not destructive.
- Credential access plausibly succeeded and the host holds privileged logon sessions: isolate, and start the account disablement sequence below in the same hour — the host is contained but the identity is not.
- Host is a domain controller or tier-zero server: do not isolate on a single operator's call. Isolation has estate-wide effects, and compromise at this tier is already an identity incident; escalate to the incident lead and follow the identity recovery plan.
- Evidence is a single reputation or intelligence hit on a file that telemetry shows was never executed: do not isolate. Scope the fleet, monitor the host, and set a short review clock.
- Know what isolation does not do before relying on it: it does not stop local destructive activity already running, does not remove persistence, and on some platforms restricts the sensor's own telemetry upload. Release from isolation is also a decision: it requires eradication verified, exposed credentials handled, and a defined watch period after release — not merely "the ticket is old".

### Response tradecraft: account disablement sequencing

Order matters; performing these steps out of sequence leaves the intruder a working session.

1. Identify every account in scope from host logon and process telemetry: the interactive user, administrative accounts that logged on during the exposure window, and service accounts running on the host.
2. Disable the account in the identity provider (or in Active Directory for on-premises accounts). This stops new authentications.
3. Revoke existing sessions and refresh tokens — in Microsoft Entra ID, revoke the user's sign-in sessions. Disabling alone does not kill sessions already issued; an intruder mid-session keeps working until token expiry if this step is skipped.
4. Reset the password, coordinated with identity operations. Where directory-level compromise is suspected, deeper resets (such as the double KRBTGT password reset in Active Directory recovery) are identity-team actions under the identity incident plan — the endpoint operator's job is to deliver the exposed-account list with its evidence, not to improvise directory recovery from the EDR console.
5. Hunt the account, not just the host: search identity logons and endpoint telemetry for the account on every host in the window. A disabled account's failed logon attempts afterwards are a scoping gift — they reveal where the intruder tries next.
6. Re-enable only through the identity team's process, with the legitimate user verified out of band, and record who approved re-enablement and when.

### Live response sessions: documented command patterns

Defender Live Response. Sessions run basic commands and library scripts on the device; scripts and files must first be uploaded to the Live Response library, and whether unsigned scripts may run is a tenant setting. Core documented commands and their investigative use:

```text
connections                                   :: list the device's active network connections
persistence                                   :: enumerate common persistence locations
drivers                                       :: list loaded drivers
findfile update.exe                           :: locate a file by name across the device
getfile C:\Users\jdoe\Downloads\update.exe    :: download a file for analysis; hash it on receipt and record the hash
putfile Collect-Triage.ps1                    :: upload a library file to the device
run Collect-Triage.ps1 -parameters "-HostName WS-1042"   :: run a library script with parameters
remediate file C:\Users\jdoe\Downloads\update.exe  :: remediate a file through the platform's remediation action
registry HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run   :: inspect a registry key's values
```

CrowdStrike Real Time Response. The documented command set covers files, registry, processes, and network state within the operator's role permissions:

```text
ps                                                        :: list running processes
netstat                                                   :: active connections with owning processes
reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run"   :: read a Run key
filehash C:\Users\jdoe\Downloads\update.exe               :: hash a file in place before touching it
get C:\Users\jdoe\Downloads\update.exe                    :: retrieve the file to the console
runscript -CloudFile="Collect-Triage"                     :: run a script stored in the RTR script library
kill 4812                                                 :: terminate a process by PID
```

Session hygiene for both platforms: one operator drives while a second logs, where staffing allows; every command and its purpose goes into the incident record alongside the platform's own session transcript; uploaded files are removed before the session closes and removal is verified by listing the target directory; sessions are closed explicitly, never left open on a compromised host.

### Forensic package collection and handover

- What the platform package is, and is not. Defender's investigation package, collected from the device page or through Live Response, bundles system information, process and network state, drivers, scheduled tasks, registry data, event logs, and forensic-relevant artefacts into a downloadable archive; CrowdStrike and SentinelOne offer equivalent collection through their response tooling. It is a triage package: excellent for scoping and sufficient for most investigations, but it is not a bit-for-bit forensic image, and it does not capture full memory unless the platform and your procedure specifically do so.
- Collection order under time pressure. First, start package collection early — it takes minutes and runs while you think. Second, where severity justifies it, capture volatile data (memory, live connection and session state) before any process termination or isolation that would destroy it. Third, retrieve identified artefacts individually with getfile-style collection, hashing each on receipt.
- Chain of custody basics that survive review: record who collected, from which device (the console device ID, not only the hostname), at what UTC time, and by which console action; hash every retrieved file with SHA-256 at receipt and record the hash in the case; store packages in access-controlled evidence storage, never on an analyst's workstation or in a chat thread; log every subsequent access or copy.
- Retention alignment. Console-side packages and session artefacts expire on platform schedules that know nothing about your legal hold. Export what the case needs into evidence storage before closure; a package that aged out of the console is evidence lost by process, not by adversary.

### Threat hunting integration

Hunting is a scheduled programme fed by EDR telemetry, not an incident afterthought. The operating pattern:

- Hunt calendar. Maintain a rolling calendar of hypothesis-driven hunts. Each entry names the hypothesis in observable terms, the ATT&CK techniques it tests, the telemetry and saved query, the window, and the owner. A small number of deep hunts weekly beats a daily shallow sweep; intelligence triggers — a new technique write-up matching your stack — insert ad-hoc hunts with priority.
- Standing hunt set, drawn from this skill's patterns: rare parent-child pairings; encoded-interpreter command lines; LSASS-pattern process access; new persistence artefacts fleet-wide; execution from excluded paths; rare external destinations per process; and sensor-health anomalies — hosts whose telemetry volume drops sharply against their own baseline are a hunting signal for impairment, not only an operations ticket.
- Hunt outputs are routed, not filed. True activity becomes an incident. Baseline noise becomes a tuning input, with the baseline recorded. A hypothesis that cannot be tested becomes a telemetry gap with an owner (sensor configuration, retention, or a new log source). A hunt producing none of the three was not written tightly enough — rewrite the hypothesis.
- Promotion rule. A hunt that finds real risk twice, or once with high impact, is promoted to a candidate detection through the detection content lifecycle above, with the hunt evidence attached. Hunts that stay manual forever are a staffing leak; detections that were never hunt-validated are a fidelity risk. The two programmes feed each other, or both decay.

### XDR correlation: what it joins, and where it fails

XDR correlation joins endpoint events to identity, email, and cloud events on shared keys: user principal, device identity, session and sign-in identifiers, and time. Understanding the join keys is understanding the failure modes.

- Identity resolution mismatch. The endpoint records a local or on-premises account name; the identity plane knows a cloud principal. Where the mapping between them is incomplete — shared workstations, local administrator accounts, service accounts with no cloud twin — correlation silently drops events instead of erroring. Symptom: an incident timeline showing endpoint activity with no identity context for exactly the account that matters. Counter: maintain the account-mapping table as operations data, and treat unmapped accounts appearing in incidents as a finding in their own right.
- Device identity mismatch. The same physical host can exist as an EDR device record, a directory computer object, an identity-provider device record, and an MDM record, with different identifiers and sometimes different names after rebuilds and renames. Correlation keyed on any single identifier under-joins. Counter: during scoping, search by every identifier the host has ever had, and record the identifier set in the case.
- Time and ingestion skew. Sources ingest at different latencies — email and identity events often land minutes to tens of minutes after endpoint events — and host clocks skew. An early correlation pass can miss the email that delivered the payload simply because it has not arrived yet. Counter: re-run correlation at defined intervals during an incident (initial pass, +1 hour, +24 hours) and record which pass produced each link; never close correlation on the first pass for a confirmed intrusion.
- Session and incident grouping boundaries. Correlation groups by session and incident heuristics; an intruder who changes account, host, or channel mid-operation can split one intrusion into two "unrelated" incidents, each looking smaller than the whole. Counter: the operator's fleet scoping — indicator and account searches — is the backstop, because it does not depend on the platform's grouping. That independence is why this skill treats scoping as a human phase, not a console feature.
- Where correlation genuinely wins: delivery-to-execution chains (email event → file event → process event on one timeline), identity-driven scoping (every host an account touched), and combinations neither plane proves alone, such as an unusual sign-in followed within minutes by endpoint behaviour change. Build the incident narrative from those joined chains, and cite both planes' evidence for each link.

### Attack surface reduction (ASR) rules: configuration and rollout

ASR rules are Defender's behaviour-blocking layer on Windows: per-rule controls that block specific abusable behaviours — Office child processes, credential stealing from LSASS, WMI-based persistence, script-launched downloads — regardless of file reputation. Each rule is configured independently with a mode: block, audit, warn (the user may bypass after a warning), or off, stored in policy as action values 1, 2, 5, and 0 respectively.

Rollout method, per rule — never all rules, fleet-wide, at once:

1. Inventory the rule's target behaviour in your fleet from telemetry before enabling anything. If the rule blocks Office applications from creating child processes, first find every legitimate line-of-business workflow that spawns one; the Office-children query in the command-line analytics section is the instrument.
2. Enable the rule in audit mode on a pilot device group. Audit and block outcomes land in advanced hunting (DeviceEvents, with ActionType values beginning "Asr") and in the local Windows Defender Operational log — event ID 1122 for audit mode, 1121 for block mode. Review for an agreed soak period; two weeks covers most monthly business cycles.
3. Resolve every audit hit. Legitimate workflow: apply a per-rule file-path exclusion, documented through the same exclusion governance as any other exclusion. Suspicious: investigate it as a detection. Do not promote a rule to block carrying unresolved audit hits and a promise to look later.
4. Promote to block on the pilot group, watch block events (1121) and helpdesk tickets for one cycle, then promote ring by ring under the same deployment-ring discipline as sensor updates.
5. Use warn mode only where a genuine user-judgement workflow exists. Warn mode on a rule whose bypass becomes habitual is audit mode with extra clicks.

Inspecting current state on a device, via the Defender PowerShell module:

```powershell
Get-MpPreference | Select-Object -ExpandProperty AttackSurfaceReductionRules_Ids
Get-MpPreference | Select-Object -ExpandProperty AttackSurfaceReductionRules_Actions
```

The two arrays are positionally aligned: the action at index n applies to the rule GUID at index n (0 = off or not configured, 1 = block, 2 = audit, 5 = warn). High-value rules to prioritise, by the GUIDs as they appear in policy: be9ba2d9-53ea-4cdc-84e5-9b1eeee46550 (block credential stealing from the Windows local security authority subsystem), d4f940ab-401b-4efc-aadc-ad5f3c50688a (block Office applications from creating child processes), 3b576869-a4ec-4529-8536-b80a7769e899 (block Office applications from creating executable content), 7674ba52-37eb-4a4f-a9a1-f0f9a1619a2c (block Win32 API calls from Office macros), 9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2 (block process creations originating from PSExec and WMI commands), 92e97fa1-2edf-4476-bdd6-9dd0b4dddc7b (block persistence through WMI event subscription), 56a863a9-875e-4185-98a7-b882c64b5ce5 (block execution of potentially obfuscated scripts), and 26190899-1602-49e8-8b27-eb1d0a1ce869 (use advanced protection against ransomware).

Fleet-wide audit-hit review while a rule is soaking:

```kusto
DeviceEvents
| where Timestamp > ago(14d)
| where ActionType startswith "Asr"
| summarize Events = count(), Devices = dcount(DeviceName) by ActionType, FileName, FolderPath
| order by Events desc
```

### Controlled folder access and exploit protection operations

Controlled folder access (CFA) restricts which processes may write to protected folders — user document locations by default, extensible to line-of-business data folders — and is aimed squarely at ransomware-style mass modification. Operate it exactly like ASR: audit mode first (outcomes in DeviceEvents with ActionType beginning "ControlledFolderAccess", and locally in the Defender Operational log — event ID 1124 for audit, 1123 for block), resolve the legitimate writers (backup agents, sync tools, and older line-of-business applications are the usual set), allow-list them by path through exclusion governance, then enable in block mode ring by ring.

- The allow-list is the risk. Every allowed application may write protected folders with no further check, so an allowed application that can be made to execute attacker code — script hosts, updaters with plugin models — re-opens the hole the feature closed. Re-review the CFA allow-list on the exclusion cadence.
- State and configuration are ordinary MpPreference operations:

```powershell
Get-MpPreference | Select-Object EnableControlledFolderAccess, ControlledFolderAccessProtectedFolders, ControlledFolderAccessAllowedApplications
Set-MpPreference -EnableControlledFolderAccess AuditMode
Add-MpPreference -ControlledFolderAccessAllowedApplications "C:\Program Files\Contoso\LineOfBusiness.exe"
```

Exploit protection is the per-process and system-wide mitigation layer (DEP, ASLR variants, handle and control-flow checks) inherited from EMET, configured as an XML policy and applied through Group Policy, Intune, or `Set-ProcessMitigation -PolicyFilePath`. Operating discipline: export and version the policy XML like code; grant per-application overrides only after a compatibility test, because a mitigation that breaks a business application gets the whole layer disabled by frustrated IT within a quarter; inspect effective state with `Get-ProcessMitigation -System` and `Get-ProcessMitigation -Name <process name>`. Exploit protection rarely generates alerts — its value appears in intrusions that stop at the exploitation stage — so validate it with lab technique tests rather than waiting for telemetry to praise it.

### Programme metrics that matter

Beyond the programme metrics listed in the Techniques section, run these as standing numbers with named owners:

- MTTD (mean time to detect): from the first malicious telemetry timestamp — established during investigation, not the alert time — to alert creation. This measures the platform itself. The gap between the two timestamps is detection latency, and tracking it exposes rules that fire late in a behaviour chain.
- MTTR, split and never blended: time-to-verdict, time-to-contain, time-to-eradicate, and time-to-recover, each measured separately per severity. A programme can be fast at verdicts and slow at containment for authority reasons; the blended number hides which lever to fix.
- Coverage percentage: healthy-sensor devices divided by in-scope inventory, always reported with the unsearchable-host count beside it, so the percentage cannot be improved by quietly shrinking the denominator.
- Tuning backlog burn: detections in the top-10 noise list, median age of a tuning ticket, and benign-alert minutes consumed per week (benign alerts × mean disposition minutes). Report the minutes — they convert "analysts are busy" into a staffing and tuning argument.
- Exclusion risk surface: count of fleet-wide exclusions, count of exclusions covering user-writable paths, and median days past review date across the register.
- Hunt yield: hunts run, hunts producing incidents, hunts producing tuning changes, hunts producing telemetry gaps. A hunt programme with zero yield in all four columns for a quarter is theatre; one yielding only tuning changes is still paying for itself.

### Multi-tenant and MSSP operations patterns

Where one team operates EDR for multiple tenants or business units, the characteristic failure is cross-contamination — of policies, exclusions, indicators, and attention.

- Tenant isolation of content. Policies, exclusions, custom detections, and block lists are per-tenant objects, reviewed per tenant. A block entry or exclusion created during Tenant A's incident is never bulk-copied to Tenant B without B-specific justification; the exclusion register is per tenant, full stop.
- Platform structures. Defender provides multitenant management in the Defender portal for organisations administering multiple Microsoft 365 tenants. CrowdStrike's Flight Control manages child customer IDs (CIDs) under a parent account. SentinelOne organises management as a Global → Account → Site → Group hierarchy, where policy inheritance flows downward and a change at the wrong level silently re-scopes protection for every site beneath it. In every platform, know which level you are editing before you edit; most multi-tenant EDR accidents are inheritance accidents.
- Analyst access. Per-tenant role assignments at the smallest scope, plus a break-glass cross-tenant role whose every use is alerted. An analyst's standing access never spans all tenants "for convenience": one phished operator account must not become every customer's incident at once.
- Queue design. One shared queue with tenant as a first-class filter and per-tenant SLA clocks — not separate inboxes per tenant, which hide the small tenant's ageing critical alert behind the large tenant's noise. SLA reporting is per tenant; blended SLA reporting is how small tenants get neglected invisibly.
- Evidence separation. Case records, exports, and forensic packages are stored per tenant with no shared folders. It should be technically impossible, not merely procedurally discouraged, to attach one tenant's package to another tenant's case.

### Operational failure modes, and how to detect each

Programmes rarely fail inside incidents; they fail slowly, in operations. Four recurring modes, each with its own detection:

1. Alert fatigue mechanics. Rising alert volume against flat staffing raises disposition-speed pressure; analysts begin closing on pattern recognition ("this detection is always benign") rather than on evidence; eventually a true positive is closed by the pattern. Detection: the disposition-time distribution collapsing toward implausibly fast verdicts, benign rate by detection drifting upward without any tuning change, and the reopened-alert rate rising. Counter: the tuning backlog arithmetic above, plus sampled re-review of closed alerts by a second analyst — the sample audit is the only direct measurement of verdict quality the programme has.
2. Exclusion creep. Each exclusion is individually justified; the aggregate is a map of blind spots nobody has ever seen whole. Detection: a quarterly exclusion census — total count trend, percentage scoped fleet-wide, percentage with no review in 12 months, and the excluded-territory hunt results. A programme that cannot produce the census on demand is already in this failure mode.
3. Sensor drift. Devices fall behind on sensor version, fall out of policy through local changes, failed policy application, or tenant-migration residue, or sit in degraded health states indefinitely because the ticket queue treats them as IT chores. Detection: the version-lag and health-state numbers from the deployment-ring section, trended; any device in a degraded state longer than the agreed threshold (7 days is a workable default) auto-escalates from the IT queue to security review.
4. Unmanaged device blind spots. The inventory the EDR is reconciled against is itself incomplete: network segments, cloud workloads, and acquired companies exist outside it, so "100% coverage of inventory" can coexist with whole populations unmonitored. Detection: reconcile from independent sources — identity-provider device records, DHCP and network access logs, cloud workload inventories, vulnerability-scan discovered assets — against EDR enrolment, and investigate assets appearing in any source but not in the console. A reconciliation that only compares the console to the CMDB proves the CMDB and the console agree, and nothing more.

Each failure mode gets a named owner and a standing report. A failure mode discussed only after an incident is a postmortem item, not a control.

### EDR in block mode and automated investigation operations

Two Defender operating modes change day-to-day operations enough to deserve explicit treatment, because both act on endpoints without an analyst in the loop.

EDR in block mode applies where a third-party antivirus is the primary AV and Defender Antivirus runs in passive mode: Defender for Endpoint's detection capability can then still block malicious artefacts and processes it detects behaviourally, rather than only observing them. Operational consequences: the estate now has two products that can take blocking action, so the incident record must state which product acted (the alert's detection source field carries this); exclusion work splits across both products and must be reconciled in both registers; and a host where the third-party AV is removed silently changes Defender's posture, which belongs in the sensor-health review. Enable block mode deliberately per device group, and record the decision — estates have discovered it was on, or off, only mid-incident.

Automated investigation and response (AIR) is Defender's self-driven triage: on an alert, it collects device data, analyses files, processes, and related entities, reaches verdicts, and — depending on the automation level configured per device group — takes or queues remediation actions such as quarantining files and stopping processes. Operating it well:

- Set automation levels per device group, deliberately: full automation (remediate automatically) suits standard workstation groups; semi-automation (actions require approval in the console's Action center) suits server and sensitive groups. The setting is a risk decision recorded per group, not a tenant-wide default accepted at onboarding.
- Work the Action center as a queue with the same SLA discipline as alerts: pending approvals that age are incidents waiting — an approved-too-late quarantine is a containment delay with extra steps. Every approval or rejection is recorded with its reason, because AIR's verdict becomes part of the incident evidence chain.
- Review AIR's verdicts on a sample, like any analyst's: track its true-positive and benign rates from dispositions. Automation that is never sampled drifts unobserved, and its mistakes arrive at machine speed and fleet scale.
- Know the boundary: AIR investigates alerts; it does not replace Phase 3 scoping. An AIR-remediated host still gets the fleet search for its indicator set, because remediation on one host says nothing about the other hosts the same activity touched.

### Network protection operations

Defender's network protection extends web and network filtering from the browser to any process: connections to destinations with bad reputation — phishing, exploit, and malware infrastructure from Microsoft's reputation service — are blocked or audited at the network layer, attributed to the initiating process. It is configured through the same policy plane as ASR (`Set-MpPreference -EnableNetworkProtection Enabled` or `AuditMode` on a device) and reports locally in the Defender Operational log as event ID 1125 (blocked) and 1126 (audited), with corresponding records in advanced hunting's network events.

Operate it with the same rollout discipline as ASR and CFA: audit mode first, because reputation verdicts occasionally catch line-of-business services hosted on shared or newly re-purposed infrastructure; review audit hits by owning process and destination; resolve false destinations through the platform's indicator allow mechanism, scoped and registered like any exclusion; then enable block mode ring by ring. The recurring operational question is attribution disputes — a user reports "the site is down" and the finding is a block event naming the exact process and destination, which converts a network argument into a five-minute check. Keep block events in the alert queue's aggregate review: a single host accumulating blocks across many destinations is behaving like a host under active direction, not like a user with bad browsing luck.

How the operations interlock: none of these sections stands alone in practice. Sensor rings determine whether the telemetry behind every query in this skill can be trusted; exclusion governance determines how much of the fleet those queries actually see; the detection lifecycle and queue SLAs determine whether findings surface while they are still actionable; ASR, CFA, exploit protection, and network protection determine how much malicious behaviour is stopped before an analyst is involved at all; and the failure-mode census is the audit that the other sections are still true. An EDR programme review should walk the sections in that order — visibility first, then content, then response, then prevention, then the audit — because a weakness in an earlier layer silently taxes every layer after it.

The review cadence that holds it together: sensor health and queue ageing weekly; tuning backlog and exclusion register monthly; ASR, CFA, and network protection audit-hit trends monthly; failure-mode census and detection validation quarterly.
Each review produces the same artefact — a short list of named defects with owners and dates — filed with the programme metrics.
A review that produces only reassurance has not looked closely enough.

## Evidence & reporting

All endpoint work product follows the Evidence -> Finding -> Path structure explicitly.

Evidence: the raw, checkable record. For endpoint work this means: alert identifiers and platform references; exported timelines; specific events cited by type and timestamp (for example, Sysmon ID 1 process creation with the recorded Image and CommandLine, or the equivalent vendor event); hashes in full; screenshots only as supplements to exported data, never as the sole record; sensor health state for the hosts in scope; and the operator action log. Evidence is stored in the case system with retention aligned to the incident's requirements, and any evidence that exists only inside a console view is exported before retention or case closure can strand it.

Finding: the interpretation derived from the evidence, with confidence stated. A finding names the behaviour, the entities, the timeframe, and the ATT&CK mapping where the behaviour plainly supports it. Example shape: "Finding: On host <name>, between <start> and <end> UTC, the process <image> (SHA-256 <hash>, unsigned, fleet first-seen <date>) executed from a user-writable path, spawned <child> with <command-line pattern>, and connected to <destination>. Evidence: process events <refs>, network events <refs>, file events <refs>. Confidence: high, based on direct telemetry for each element. ATT&CK: T1059 (interpreter execution, per the recorded command line), T1105 (tool written to disk following network activity, per file and network event sequence)."

Path: the route from evidence to outcome and onward: how the investigation scoped from this host to the fleet (indicators searched, hosts found, hosts cleared, hosts unsearchable), what containment was chosen and why (including alternatives rejected and the approver), what eradication and recovery steps followed, and what remains open with owners and dates. The Path section is where a reviewer learns whether the scope was actually closed or merely stopped.

Reporting rules:

- Separate observed fact, platform verdict, and analyst inference visibly. The platform's automated verdict is evidence about the platform, not about the host.
- Include the negative results that bound the case: searches run, windows covered, hosts with no hits, and telemetry gaps (offline periods, degraded sensors, retention limits) that qualify the negative.
- Record times in UTC with the source clock noted; record host names, device identifiers, user identifiers, and hashes exactly as they appear in the console.
- Write the summary for a decision-maker first (what happened, what it means, what was done, what is needed), with the Evidence -> Finding -> Path detail following for the technical record.
- Never include credentials, session tokens, or unnecessary personal data discovered in telemetry. Command lines that contain secrets are referenced by event identifier and redacted in prose, and the exposure itself is raised through the appropriate channel as its own finding.

## Defence notes

- Minimise endpoint administrative privilege. Most sensor impairment, exclusion abuse, and credential theft paths require privileges that ordinary users should never hold. EDR is the safety net for this control, not a substitute for it.
- Pair EDR with application control and script control where the environment supports it. Preventing unknown executables and constraining interpreters reduces both incidents and alert load more cheaply than any tuning programme.
- Keep an independent telemetry path. Network and identity logs held off-host let you investigate a host whose sensor was blinded, and let you corroborate host telemetry that an intruder with kernel access could in principle falsify.
- Protect the console like a tier-zero system: phishing-resistant multifactor authentication, least-privilege roles, device-group scoping, alerting on policy and exclusion changes, and regular access reviews. A compromised EDR console is fleet-wide remote access.
- Patch and version the sensor as software, with staged rollout rings and health gates. A sensor fleet stuck on an old version is a known-weakness fleet.
- Test your containment before you need it: isolate a sacrificial host in a drill, confirm the business impact matches expectations, confirm telemetry behaviour during isolation, and time the approval path. Every platform's isolation has edge cases (servers, VPN clients, management tooling) that are far better discovered in a drill.
- Retention is a detection control. Set telemetry retention from your scoping needs (how far back must a first-seen search reach?) rather than from storage convenience, and document the investigative limit the chosen retention imposes.
- Reimage standards matter: define in advance which finding classes mandate reimage over clean-in-place, so the decision is policy executed under pressure, not improvisation.

## Common mistakes

- Reading the alert name as the verdict. Detection names describe what the analytic matched, not what happened; operators who close or escalate on the name alone misjudge both directions.
- Investigating the file instead of the process tree. The alerting file is usually a middle chapter; without the ancestor chain there is no delivery story, and without descendants there is no impact story.
- Trusting a numeric process ID across time. IDs are reused; correlating by ID alone merges unrelated processes into a fictional actor. Use the platform's unique process identifiers or GUIDs.
- Declaring a host clean because a scan found nothing. A scan verdict covers what the scanner knows; the telemetry investigation is what covers what the intruder did. Absence of further alerts is not evidence of eradication.
- Isolating first and asking evidence questions later on a hands-on-keyboard intrusion, destroying the volatile state that would have scoped the incident, when a short collection window was available and the threat was not actively destructive.
- The opposite failure: admiring the evidence while ransomware encrypts. Destructive activity in progress reverses the priority; contain first, document the trade-off.
- Killing the visible malicious process and closing the case, leaving the scheduled task, service, or WMI binding that relaunches it untouched.
- Scoping by file name alone. Names are attacker-chosen and trivially varied; scope by hash, behaviour, and infrastructure together, and iterate until a full round finds nothing new.
- Forgetting the unsearchable set. Offline, unenrolled, and sensor-impaired hosts are not cleared hosts; reporting them as cleared manufactures false assurance.
- Creating a permanent, fleet-wide path exclusion to close a noisy ticket, then never reviewing it. This converts a false-positive problem into a standing blind spot and is the single most common self-inflicted EDR failure.
- Excluding a folder that any user can write to, or excluding an interpreter or shell process, to satisfy a software vendor's support script without senior risk acceptance.
- Ignoring sensor health until an incident reveals the critical host was blind. Health review is operations, not housekeeping.
- Running live response commands from memory and improvising on a compromised host, leaving an undocumented trail and artefacts behind, instead of working from the runbook and logging the session.
- Submitting file contents (rather than hashes) to external services without checking data-handling policy, leaking internal documents or samples the organisation had no right or reason to share.
- Reporting in local time without stating it, mixing console timestamps, Sysmon UTC times, and user-reported times into an incoherent timeline.
- Closing alerts without disposition. Undispositioned alerts poison fidelity metrics and guarantee the tuning loop has nothing true to work from.

## Worked walkthrough

Scenario: a tester-owned Windows lab host enrolled in
Microsoft Defender for Endpoint, Sysmon installed with the
team's configuration, and one benign marker action to
trace end to end: a script writes a marker file and makes
one DNS query to a lab domain. The walkthrough proves the
telemetry chain before any real incident depends on it.

**Step 1 — generate the marker activity** on the lab host:

```powershell
$marker = "C:\Lab\edr-marker.txt"
New-Item -ItemType Directory -Force C:\Lab | Out-Null
"edr walkthrough marker $(Get-Date -Format o)" | Set-Content $marker
Resolve-DnsName lab-marker.example.invalid -ErrorAction SilentlyContinue
Get-Content $marker
```

**Step 2 — confirm local telemetry.** Sysmon Process
Create (Event ID 1) should carry the PowerShell command
line, parent process, hashes, and ProcessGuid:

```powershell
Get-WinEvent -LogName 'Microsoft-Windows-Sysmon/Operational' -MaxEvents 50 |
  Where-Object { $_.Id -eq 1 -and $_.Message -match 'edr-marker' } |
  Select-Object TimeCreated, Id, Message
```

**Step 3 — hunt the same activity in Defender advanced
hunting.** Process, file, and network views are queried
separately and joined on the device and time window:

```kusto
// Process view: the marker command line
DeviceProcessEvents
| where Timestamp > ago(1h)
| where DeviceName == "LAB-EDR-01"
| where ProcessCommandLine has "edr-marker"
| project Timestamp, DeviceName, AccountName, FileName,
          ProcessCommandLine, InitiatingProcessFileName
```

```kusto
// File view: the marker file creation
DeviceFileEvents
| where Timestamp > ago(1h)
| where DeviceName == "LAB-EDR-01"
| where FileName == "edr-marker.txt"
| project Timestamp, ActionType, FolderPath, InitiatingProcessFileName
```

**Step 4 — scope from one host.** The same command-line
fragment is searched fleet-wide to prove the scoping query
works before it is needed under pressure:

```kusto
DeviceProcessEvents
| where Timestamp > ago(7d)
| where ProcessCommandLine has "edr-marker"
| summarize Hosts = dcount(DeviceName), Events = count() by FileName
```

Expected: exactly one host — the lab machine. Any other
host is either a second test or a finding, and is resolved
before the walkthrough closes.

**Step 5 — containment decision, rehearsed not executed.**
The table is walked with the incident lead using the
marker as the pretend scope:

| Question | Marker answer | Real-incident use |
|---|---|---|
| Is the host identified and enrolled? | Yes, `LAB-EDR-01`, sensor healthy | Isolation is available if needed |
| Is activity malicious? | No, tester-generated | Decides isolate vs monitor |
| What breaks if isolated? | Lab only | Business impact recorded before action |
| Release criterion | Walkthrough sign-off | Named owner and evidence required |

**Step 6 — close out.** Marker file removed, queries and
results filed with timestamps, sensor health and Sysmon
config version recorded. Gaps found on the way (a missing
event type, a blind table, a stale sensor) become tuning
tickets with owners — that list is the walkthrough's real
product.

## Self-check

- [ ] I confirmed my authorisation, role scope, and the incident or operational authority for this work before touching the console.
- [ ] I recorded the alert's identifiers, timestamps in UTC, host, user, and triggering entity before forming an opinion.
- [ ] I reconstructed the process tree using unique process identifiers, and identified the legitimate entry point above the malicious boundary.
- [ ] I checked prevalence and first-seen for the key artefacts, and recorded hash, signer, and path evidence for each.
- [ ] I built a timeline that layers process, file, registry, network, and logon events, and labels inference as inference.
- [ ] I scoped the fleet from the host's full indicator set and iterated until a complete search round found nothing new.
- [ ] I named the unsearchable hosts explicitly and did not report them as cleared.
- [ ] Before containment, I considered volatile evidence, asset role, blast radius, and approval authority, and I verified the action took effect.
- [ ] I addressed persistence and exposed credentials, not only the visible process or file.
- [ ] I logged every operator action, including live response sessions, and exported evidence that would otherwise live only in the console.
- [ ] I validated recovery in telemetry over a watch period before closing, and confirmed sensor health on the recovered host.
- [ ] Any exclusion I created or approved is minimally scoped, justified, documented, and carries an expiry or review date.
- [ ] My report follows Evidence -> Finding -> Path, separates fact from inference, and states confidence.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- Microsoft Sysinternals, Sysmon documentation: event ID definitions, field descriptions, and configuration schema (learn.microsoft.com / Sysinternals documentation).
- Microsoft Defender for Endpoint documentation: device actions, device isolation, Live Response, and investigation capabilities (learn.microsoft.com).
- Microsoft Defender XDR advanced hunting documentation and schema reference: DeviceProcessEvents, DeviceNetworkEvents, DeviceFileEvents, DeviceRegistryEvents, DeviceImageLoadEvents, DeviceLogonEvents, and DeviceEvents tables and columns (learn.microsoft.com).
- MITRE ATT&CK: T1055 Process Injection, T1059 Command and Scripting Interpreter, T1071 Application Layer Protocol, T1105 Ingress Tool Transfer, T1562.001 Impair Defenses: Disable or Modify Tools (attack.mitre.org).
- CrowdStrike Falcon documentation: detections, Real Time Response, and network containment (vendor documentation portal, access per licence).
- SentinelOne Singularity documentation: threat storylines, network disconnect, remediation and rollback capabilities (vendor documentation portal, access per licence).
- Elastic Defend / Elastic Security documentation: endpoint protection, response actions including host isolation, and event data model (elastic.co documentation).
- VMware Carbon Black Cloud documentation: alerts and observations, investigation, and Live Response (vendor documentation portal, access per licence).
- NIST SP 800-61 Rev. 2, Computer Security Incident Handling Guide: incident preparation, detection and analysis, containment, eradication, and recovery phases.
- SANS Institute whitepapers and course materials on endpoint threat hunting and Sysmon operationalisation (sans.org).
- Microsoft Learn, Attack surface reduction rules reference: full rule list with GUIDs, per-rule behaviour, and the audit (1122) and block (1121) event IDs in the Windows Defender Operational log (learn.microsoft.com).
- Microsoft Learn, Controlled folder access documentation (including event IDs 1124 audit and 1123 block, and protected-folder and allowed-application configuration) and Exploit protection documentation (mitigation policy XML and Set-ProcessMitigation) (learn.microsoft.com).
- Microsoft Learn, Defender for Endpoint Live Response command reference and investigation package collection; Defender sensor health states and the DeviceInfo advanced hunting schema (learn.microsoft.com).
- CrowdStrike Falcon documentation: Event Search event classes and field model (ProcessRollup2, DnsRequest, NetworkConnectIP4), Real Time Response command reference, and Flight Control multi-CID management for MSSPs (vendor documentation portal, access per licence).
- SentinelOne documentation: management hierarchy (Global, Account, Site, Group) and policy inheritance behaviour (vendor documentation portal, access per licence).
- Sigma specification and rule repository (SigmaHQ): the portable detection rule format that detection-as-code pipelines convert to platform queries (github.com/SigmaHQ/sigma).
- MITRE D3FEND: knowledge base of defensive countermeasures mapped to ATT&CK techniques, used to check that operational controls correspond to recognised countermeasures (d3fend.mitre.org).
- Atomic Red Team (Red Canary): technique-level validation tests used for production detection validation (atomicredteam.io).


Verified primary links for the sources above:

- Microsoft Learn, "Sysmon events" — event categories,
  Process Create (Event ID 1) fields, ProcessGuid
  correlation, log location.
  https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events
- Microsoft Sysinternals, Sysmon documentation — event ID
  definitions and configuration schema.
  https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon
- MITRE ATT&CK Enterprise matrix — T1055, T1059, T1071,
  T1105, T1562.001 technique definitions.
  https://attack.mitre.org/
- MITRE D3FEND — defensive countermeasure knowledge base
  mapped to ATT&CK. https://d3fend.mitre.org/
- SigmaHQ, Sigma specification and rule repository —
  portable detection rule format.
  https://github.com/SigmaHQ/sigma
- Red Canary, Atomic Red Team — technique-level detection
  validation tests. https://atomicredteam.io/
- NIST SP 800-61 Rev. 3, *Incident Response
  Recommendations and Considerations for Cybersecurity Risk
  Management* (2025) — current incident-response framing
  alongside the Rev. 2 handling guide cited above.
  https://csrc.nist.gov/pubs/sp/800/61/r3/final

- Elastic Security documentation — Elastic Defend endpoint
  protection, response actions, and event data model.
  https://www.elastic.co/guide/en/security/current/index.html

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

edr-xdr-operations - operate the defender's own telemetry.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/edr_xdr.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py edr-xdr --help
```

Sinopsis: `usage: edr_xdr [-h] [--triage] [--sigma] [--title TITLE] [--desc DESC] [--uid UID] [--field [FIELD ...]] [--product PRODUCT] [--category CATEGORY] [--level {low,medium,high,critical}] [--tactic TACTIC] [--fp FP] [--out OUT]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py edr-xdr --triage
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py edr-xdr --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--triage` | — |
| `--sigma` | — |
| `--title TITLE` | — |
| `--desc DESC` | — |
| `--uid UID` | — |
| `--product PRODUCT` | — |
| `--category CATEGORY` | — |
| `--level {low,medium,high,critical}` | — |
| `--tactic TACTIC` | — |
| `--fp FP` | — |
| `--out OUT` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
