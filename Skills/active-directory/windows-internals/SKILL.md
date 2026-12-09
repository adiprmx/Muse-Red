---
name: windows-internals
description: Explain and assess Windows security architecture — tokens, integrity levels, access checks, UAC, sandboxing, WDAC, CFG/CET, VBS and Secure Boot — as the foundation beneath AD attacks, privilege escalation and endpoint defence.
---
# Windows Internals & Mitigations

Understand the operating system underneath the directory: every AD escalation, privilege escalation and credential theft succeeds or fails at a Windows access check, a token boundary, or a mitigation that was either present and enforced or absent and assumed.

## Overview

Level: Advanced

Prerequisites & core concepts:

- Prerequisites: a recorded authorization gate (see Authorization & scope); a lab or in-scope test host where mitigation state can be changed and rebooted; a test standard user and a test administrator account; and read access to the host's policy, event logs and mitigation settings. No technique in this file assumes domain administrator, kernel code execution, or a hypervisor compromise at the start.
- Core concept - the reference monitor: Windows mediates access to named resources through the Security Reference Monitor (SRM) in the kernel. A subject presents a token, an object presents a security descriptor, and the access check compares them. Almost every other mechanism in this file either builds the token, writes the descriptor, or changes who is trusted to do either.
- Core concept - identity is a token, not a name: a logon session produces an access token containing the user SID, group SIDs, privileges, integrity level, session identifier and related claims. Code does not run "as a person"; it runs with a token, and two processes for the same person can hold materially different tokens.
- Core concept - the object decides: securable objects carry their own security descriptors. There is no single estate-wide permission list for files, registry keys, services, processes or directory objects; each descriptor is evaluated on its own, including inheritance and deny entries.
- Core concept - defence is layered on purpose: integrity levels, UAC, sandboxing, code-integrity policy and virtualization-based security are separate layers with separate failure modes. A finding names the layer that failed; "Windows was bypassed" is not a finding.
- Core concept - a mitigation is not a boundary by default: Microsoft services a defect as a security vulnerability when it crosses a defined security boundary. Several widely deployed features — most famously UAC — are explicitly not defined by Microsoft as security boundaries. Confusing a convenience feature with a boundary produces both false findings and false assurance.
- Core concept - state must be measured, not assumed: a mitigation can be supported by the CPU, present in the OS build, disabled by policy, enabled in audit mode only, or enabled but not locked. Each of those states has a different security meaning, and the report must record which state was actually observed.
- Core concept - user mode and kernel mode are different worlds: user-mode code runs at ring 3 with a token; kernel-mode code runs at ring 0 with effectively unrestricted access to system memory. The kernel boundary is a real security boundary, which is why driver signing, PatchGuard and memory integrity exist to protect it.

Windows security architecture is the substrate beneath the rest of this library. Active Directory decides who a principal is in the directory; Windows decides what that principal's token can actually open on a host, whether code it launches is allowed to run, whether a credential it used remains in memory, and whether a lower-privileged process can influence a higher-privileged one. An assessor who knows only the directory layer will misread both attacks and defences on the endpoint.

The mechanisms in this file were added over decades and they do not form a single clean design. Mandatory Integrity Control arrived with Windows Vista alongside UAC and Session 0 isolation. AppContainer arrived with Windows 8. Control Flow Guard arrived with Windows 8.1 and Windows 10 toolchains. Virtualization-Based Security and Credential Guard arrived with Windows 10. Hardware-enforced stack protection depends on Intel CET-capable hardware that only became common years later. A real estate is therefore a mixture of eras, and the same host name can hide very different protection depending on build, edition, hardware and policy.

This skill is mechanism-first and measurement-oriented:

- Name the mechanism before naming the attack. "Token theft" means nothing until the token type, integrity level and session are stated.
- Measure the live state. Record the policy value, the registry or cmdlet output, and the reboot state that proves a control is enforced rather than merely configured.
- Distinguish audit from enforcement. AppLocker, WDAC and several exploit mitigations can log a violation while allowing it; an audit-mode pass is not a block.
- Separate boundary from hardening. State, for each mechanism, whether Microsoft treats it as a security boundary, a defence-in-depth feature, or a servicing-excluded configuration.
- Map both directions. Every mechanism is presented with the attacker technique class it constrains and the defender configuration that makes it real.

Scope of the families covered:

| Family | One-line essence |
|---|---|
| Securable objects and access checks | Security descriptors, DACLs, SACLs and the kernel access check |
| Tokens and privileges | Who a process is, and which powerful rights its token carries |
| Integrity levels and UIPI | Mandatory labels that limit interaction between processes of different trust |
| Sessions, window stations and desktops | The interactive containers that isolate logons and user interfaces |
| AppContainer and sandboxing | Capability-based confinement for apps and browser renderers |
| UAC internals | Split tokens, consent, elevation and auto-elevation rules |
| AppLocker and WDAC | Which code is allowed to run, decided by policy |
| CFG and CET | Control-flow integrity in software and in hardware |
| Virtualization-Based Security | Hypervisor isolation for credentials and kernel code integrity |
| LSA protection | Protected Process Light applied to the authentication subsystem |
| Secure Boot and TPM measured boot | Proving the boot chain started in a known state |
| Security-boundary definition | Microsoft's servicing criteria for what counts as a boundary at all |

Impact framing: the deliverable is a per-host, per-mechanism state table with evidence, plus the single configuration change that closes each gap found. A list of feature names copied from a product page, without the observed state of each feature on the tested host, is not the product.

## When to use

Use this skill when any of the following are in scope:

- An assessment needs to explain why a privilege-escalation, credential-access or sandbox-escape path did or did not work on a given host.
- An endpoint build, golden image or hardening baseline must be reviewed against the mechanisms it claims to enable.
- A privilege-escalation finding depends on a token, a privilege, a service configuration or an integrity-level interaction that needs to be stated precisely.
- A browser, document reader or other content-processing application is in scope and its sandbox model decides the impact of a content bug.
- Credential-theft feasibility is being assessed and Credential Guard, LSA protection and related isolation states decide the answer.
- Boot-chain, driver-signing or kernel code-integrity questions arise, including Secure Boot, HVCI and TPM attestation.
- A reported "UAC bypass", "sandbox escape" or "mitigation bypass" must be graded against Microsoft's own boundary and servicing definitions before it is reported as a vulnerability.

Do not use this skill when:

- The question is purely about directory rights with no host component; the offensive Active Directory skill owns that layer.
- The target is a non-Windows operating system; the mechanisms here do not transfer, even where similar names exist.
- The only available evidence is a vendor claim with no host to inspect; record the claim as unverified rather than assessing it from documentation alone.
- Kernel exploitation development itself is in scope; this file covers the architecture and mitigations that constrain it, not exploit construction.

## Authorization & scope

Before any active step, record all of the following:

- Target: host names, Windows editions and build numbers, hardware class (CPU family, TPM version, virtualization support), and whether each host is physical, virtual or a lab clone.
- Scope: which mechanisms may be tested actively — in particular whether token manipulation, service reconfiguration, policy changes, driver loading, boot-setting changes and reboot are permitted, forbidden, or permitted only on a named lab host.
- Permission: the written authorization, its owner, its expiry, the testing window, and the named contact for live deconfliction.
- Test identities: a standard user, an administrator in admin-approval mode, and any service or packaged-app identities created for the test, each registered before use.
- Test objects: files, registry keys, services, scheduled tasks, policies and code samples created for proofs, registered before use and removed at close.
- Forbidden actions: for example no disabling of a production host's Secure Boot, no policy change on a shared golden image, no driver loading outside a lab host, no extraction of real users' credentials as a mitigation proof.
- Data limits: mitigation proofs use test identities and test processes. The absence of a protection is proven by configuration evidence and a controlled test process, not by stealing a real credential.
- Stop conditions: a host that fails to boot after a boot-setting change, a policy change that blocks logon or management tooling, unexpected production impact, or any sign that a test policy has escaped to hosts outside scope.

Rules that apply throughout:

- Authorized use only. No active mitigation test, policy change or boot change before the gate above is recorded and complete.
- One mechanism, one host, one proof at a time. A changed state is documented and, where the scope requires, reverted before the next mechanism is touched.
- Reboot honesty: several controls only take effect, or only lock, after a reboot. A setting written but never rebooted into is recorded as configured, not enforced.
- Policy changes for proofs are made in a test policy or on a lab host first, never by editing the production policy that governs other machines.
- If a test would weaken a shared control for other users — disabling memory integrity on a shared host, relaxing a WDAC policy in enforcement — it needs its own explicit gate, not a general permission.

## Workflow

1. Phase 1 - Inventory the host and its trust hardware.
   - Record edition, build, install type, CPU, TPM presence and version, UEFI versus legacy boot, and virtualization extensions.
   - Record whether the host is managed by Group Policy, MDM or local policy alone, because that decides where each setting truly lives.
   - Note the accounts and logon types present: interactive, service, packaged app and virtual accounts.

2. Phase 2 - Measure token and access-check behaviour.
   - For each test identity, capture the token: user and group SIDs, privileges present and enabled, integrity level, session and logon type.
   - Probe a small set of securable objects (a test file, a test registry key, a service, a process) and record allowed and denied results against their descriptors.
   - Confirm deny behaviour and inheritance on a test object rather than assuming them from documentation.

3. Phase 3 - Map sessions and the interactive surface.
   - Enumerate sessions, window stations and desktops for the test logons.
   - Record Session 0 contents (services only, by design) and which interactive session each test process belongs to.
   - Check UIPI behaviour between a lower-integrity and a higher-integrity test process using window messages and clipboard-class interactions at methodology level.

4. Phase 4 - Establish the elevation story.
   - Walk the UAC path for the test administrator: filtered token at logon, consent on the secure desktop, full token after elevation.
   - Record the UAC policy level, auto-elevation boundaries, and whether standard users can supply credentials over the shoulder.
   - Test one packaged and one desktop elevation request and record exactly what the consent prompt displayed.

5. Phase 5 - Test confinement: AppContainer and sandboxes.
   - Identify which in-scope applications run in AppContainer, in a vendor sandbox, or with no sandbox at all.
   - For the worked browser example, record the process tree: browser process, GPU process, utility processes and renderer processes, with each one's integrity level and token restrictions.
   - Prove confinement with a test process or test content, at the level the scope permits, and record what the confined code could and could not reach.

6. Phase 6 - Measure code-allowance policy.
   - Export AppLocker rules and WDAC policies actually applied to the host, not merely authored in a console elsewhere.
   - Record audit versus enforced mode per policy, and test one unsigned test binary, one test script and one test library load.
   - Record the code-integrity event log entries each test produced.

7. Phase 7 - Measure memory and control-flow mitigations.
   - For key processes, read the applied process mitigations: DEP, ASLR policies, CFG, CET compatibility, extension-point and image-load restrictions.
   - Record whether mitigations come from the binary, from system policy, or from exploit-protection settings, because the fix differs per source.
   - Check hardware support separately from OS enablement for CET-class features.

8. Phase 8 - Measure virtualization-based security.
   - Record whether VBS is running, which VTL1 services are present, and whether Credential Guard and HVCI are each running, configured-but-not-running, or absent.
   - Record the lock state (UEFI lock) for Credential Guard and memory integrity where applicable.
   - Correlate with the credential-access question: state which credential classes the observed state does and does not protect.

9. Phase 9 - Measure LSA protection and boot chain.
   - Record the LSASS process protection level, the RunAsPPL configuration and its UEFI lock state.
   - Record Secure Boot state, the boot chain measurements available from the TPM, and BitLocker's relationship to those measurements where disk encryption is in scope.
   - Verify ELAM and driver-signature enforcement state from policy and event logs.

10. Phase 10 - Grade, report, revert, retest.
    - Grade each mechanism against Microsoft's boundary definition before assigning severity.
    - Write each result in Evidence -> Finding -> Path format, with the observed state as the evidence.
    - Revert every test policy, test object and boot change; verify the host returns to its recorded starting state.
    - After fixes, re-measure the same state with the same method; a policy screenshot alone is not a retest.

### Worked walkthrough - one host measured end to end (illustrative, lab host only)

This walkthrough shows the expected depth of measurement for a single host. All accounts and objects are test artefacts on a lab clone; nothing here is a production change.

| Step | Action (methodology level) | Evidence captured | Interpretation |
|---|---|---|---|
| 1 | Record build, edition, CPU, TPM version, UEFI state and management channel | System information output, TPM status output | The ceiling of possible mitigations is now known; absent hardware cannot be reported as a configuration failure |
| 2 | Log on as the test standard user and as the test administrator; capture both tokens, including the administrator's filtered token | Token listings showing SIDs, groups, privileges and integrity levels | The administrator at rest is Medium integrity with administrative groups marked deny-only; this is the expected split-token state, not a fault |
| 3 | Create a test file and a test registry key; set explicit allow and deny ACEs for test groups; probe access from each test token | Descriptor listings before probing, access results per token | Deny ACE and inheritance behaviour are proven on test objects, so later claims about real objects rest on a verified mental model |
| 4 | Trigger one elevation as the test administrator and record the consent prompt, its desktop, and the resulting token | Prompt details, post-elevation token listing showing High integrity and enabled privileges | The elevation path, the secure desktop and the token change are all evidenced, not described from memory |
| 5 | Launch the in-scope browser with test content; enumerate its process tree with integrity level and token type per process | Process listing showing the browser process and its confined renderer processes | Renderer confinement is stated from the observed token, not from the browser's marketing description |
| 6 | Run one unsigned test binary and one test script; record whether each ran, and the code-integrity events produced | Execution result plus event log entries with policy identifiers | Audit versus enforced mode is settled by behaviour; a logged-but-allowed run is reported as audit mode |
| 7 | Read VBS, Credential Guard, HVCI and LSASS protection state; reboot once, where the scope permits, and read the same state again | Pre- and post-reboot state outputs | Controls that only exist after reboot are separated from controls that were merely written to policy |
| 8 | Restore the lab host snapshot; verify token, policy and boot state match step 1 | Post-restore state comparison | The host leaves the engagement in its starting state, and the report's claims remain reproducible from the recorded evidence |

Lessons this walkthrough enforces:

- Hardware, build and policy are three different facts. Reporting one as if it were the others is the most common error in this domain.
- The administrator's filtered token is the normal state, not a misconfiguration; the finding, if any, lives in what can elevate without consent.
- A mitigation that logs is not a mitigation that blocks. Behaviour under a test artefact settles the mode.
- A reboot is part of the measurement. Several protections in this file do not exist until the boot after they are configured.

## Techniques

### Securable objects and access checks

A securable object is any Windows resource the SRM can mediate. The model is uniform even though the objects are not.

| Object class | Examples | Descriptor lives in |
|---|---|---|
| File system objects | Files and directories on NTFS (and other file systems that honour descriptors) | The file's metadata on disk |
| Registry objects | Keys and, by policy, selected values' containers | The registry hive |
| Process and thread objects | Running processes and their threads | Kernel object manager, for the object's lifetime |
| Service objects | Installed Windows services | Service Control Manager database |
| Directory objects | AD DS objects in the directory | The object's security descriptor attribute in AD |
| Kernel and executive objects | Events, mutexes, semaphores, sections, tokens themselves | Kernel object manager |
| Window station and desktop objects | Interactive containers (see the sessions section) | The session's window manager state |
| Network share objects | SMB shares | Server service configuration, layered over the underlying file descriptor |
| WMI and COM objects | Namespaces and launch configurations | Their own stores, evaluated with the same descriptor logic |
| Private objects | Objects created by an application that implements its own checks with the Windows authorization APIs | The application's store |

Anatomy of a security descriptor:

| Component | Meaning | Assessment note |
|---|---|---|
| Owner SID | Who owns the object; the owner can generally rewrite the DACL | An unexpected owner on a sensitive object is a standing path, even if the current DACL looks clean |
| Primary group SID | Present for POSIX-style compatibility; rarely decisive on Windows | Do not confuse it with effective group membership in the token |
| DACL (discretionary ACL) | The allow and deny entries that decide access | A null DACL and an empty DACL mean opposite things: null grants everyone full access, empty grants no one access. Confusing them inverts a finding |
| SACL (system ACL) | Audit entries deciding which access attempts generate events | A perfect DACL with no SACL produces no evidence; detection findings often live here |
| Control flags | Inheritance, protection from inheritance, and audit settings | A protected DACL blocks inherited entries; check the flag before blaming an inherited ACE |
| ACE (access control entry) | One entry: a trustee SID, a mask of rights, a type, and inheritance flags | The unit of analysis. Every claim in a report should resolve to named ACEs |

Principal ACE types:

| ACE type | Effect |
|---|---|
| Access-allowed | Grants the listed rights to the trustee when matched |
| Access-denied | Denies the listed rights; evaluated with precedence over allows in the canonical ordering |
| System-audit | Generates audit events on matching success or failure, per the entry's flags |
| Object-specific variants (allowed-object, denied-object) | Scope the grant to a property set, an extended right, or a child object type — the form AD uses for fine-grained rights |
| Mandatory label ACE | Carries the object's integrity label (see the integrity section) |
| Resource attribute and conditional ACEs | Carry claims and resource attributes used by Dynamic Access Control and conditional expressions |

How an access check runs, in order:

| Step | What happens | Why it matters to an assessor |
|---|---|---|
| 1. Request | A subject opens an object requesting a mask of desired rights (for example read, write, delete, or a generic right) | Generic rights are mapped to specific rights through the object's generic mapping before comparison |
| 2. Token presented | The caller's token (or an impersonation token, if impersonating) supplies user SID, group SIDs, privileges and integrity level | The check is against the effective token at the moment of the call, which may be a client's token, not the service's own |
| 3. Mandatory check | The object's integrity label is compared with the token's integrity level under the mandatory policy (typically no-write-up) | A DACL allow can still fail here; integrity is evaluated as its own gate |
| 4. Owner check | An owner requesting read-control or write-DAC is generally allowed those rights regardless of the DACL | Ownership is a privilege-escalation primitive wherever it can be taken |
| 5. DACL walk | ACEs are evaluated in canonical order: explicit deny, explicit allow, inherited deny, inherited allow | Order is semantic. The same entries in a non-canonical order do not evaluate the same way, and Windows stores descriptors canonically |
| 6. Privilege check | Certain requested rights are satisfied by a held privilege (for example backup semantics) rather than by the DACL | This is why backup and restore privileges are treated as effectively administrative |
| 7. Result and audit | Access is granted in whole or in part; the SACL decides what is logged | Partial grants exist: a caller may receive a subset of the requested mask. "Access denied" in a tool may hide a partial success |

Common descriptor failures:

| Failure | Consequence class |
|---|---|
| World-writable service binary or service descriptor | A standard user replaces or reconfigures code that runs as SYSTEM |
| Unquoted service image path with a writable directory in the search order | The Service Control Manager resolves a different binary than intended, at service privilege |
| Weak DACL on a named pipe or private object | A lower-privileged client reaches a privileged service's interface without the intended check |
| Null DACL left by an installer | Everyone has full access until someone notices |
| Over-broad inherited ACE from a parent directory or OU | One parent entry quietly grants rights over every child, including future children |
| SACL absent on a sensitive object | Abuse of the object produces no event to detect |

### Tokens, SIDs and privileges

A token is the kernel object that answers "who is this, and what may it do by right". Its contents decide both the access check and several independent gates.

Token contents:

| Field | Meaning | Assessment note |
|---|---|---|
| User SID | The security identifier of the account the token represents | SIDs, not names, are what ACEs match. A renamed account keeps its SID and its access |
| Group SIDs | Groups the user belongs to, plus logon-specific groups (for example Interactive, Authenticated Users) | Some entries can be marked deny-only: they participate in deny evaluation but do not grant allows. The UAC filtered token uses exactly this trick |
| Privileges | Named rights held by the token, each enabled or disabled | Holding a privilege and having it enabled are different states; most are disabled by default and enabled on demand by the holder |
| Integrity level SID | The mandatory label of the token (see integrity section) | Travels with the token and is compared at every mandatory check |
| Authentication / logon session ID | Links the token to its logon session | Tokens from different logons for the same user are distinct objects with distinct lifetimes |
| Primary group, default DACL, source | Defaults applied to objects the token's owner creates | A permissive default DACL explains objects that are born over-exposed |
| Claims (where claims are in use) | User and device attribute claims issued at logon | Feed conditional ACEs and Dynamic Access Control decisions |
| AppContainer and capability SIDs | Present on lowbox tokens (see sandboxing section) | Their presence changes the access check: capability checks are added, not substituted |
| Elevation type and linked token | UAC state: whether a filtered token has a linked elevated counterpart | The mechanism split-token UAC is built on (see UAC section) |
| Session ID | The Windows session the token belongs to | Session separation is enforced independently of the DACL |

Token types and impersonation:

| Concept | Meaning | Risk note |
|---|---|---|
| Primary token | Attached to a process; defines that process's identity | A process's primary token is set at creation and is not casually changeable |
| Impersonation token | A thread temporarily adopts a client's token, typically while a service handles that client's request | The classic confusion: a service that fails to revert impersonation, or that uses the client's token at the wrong moment, lends or borrows privilege incorrectly |
| Impersonation level — Anonymous | The server learns nothing usable about the client | Rarely usable for access checks |
| Impersonation level — Identification | The server may identify the client and check its token, but may not act as it elsewhere | Sufficient for an ACL check, not for opening resources as the client |
| Impersonation level — Impersonation | The server may act as the client on the local machine | The normal level for local services; sufficient for local resource access as the client |
| Impersonation level — Delegation | The server may act as the client on remote machines as well | The powerful level; it is what delegation abuse in AD ultimately seeks |

Privileges catalogue — the ones that change an assessment:

| Privilege (constant) | Display name | Why it matters |
|---|---|---|
| SeDebugPrivilege | Debug programs | Read and manipulate other processes, including more privileged ones in many configurations; effectively administrative on a host |
| SeImpersonatePrivilege | Impersonate a client after authentication | Lets its holder impersonate tokens presented to it; the pivot in several service-to-SYSTEM escalation classes. Granted by default to services and administrators |
| SeAssignPrimaryTokenPrivilege | Replace a process-level token | Lets its holder assign a token to a process; pairs with impersonation in escalation chains |
| SeTcbPrivilege | Act as part of the operating system | Marks the holder as trusted computing base; SYSTEM-level by design |
| SeBackupPrivilege | Back up files and directories | Read any file regardless of its DACL, when backup semantics are used |
| SeRestorePrivilege | Restore files and directories | Write any file regardless of its DACL, when restore semantics are used; a code-placement primitive |
| SeLoadDriverPrivilege | Load and unload device drivers | Load kernel code; a direct kernel-boundary crossing for its holder |
| SeTakeOwnershipPrivilege | Take ownership of files or other objects | Take ownership, then rewrite the DACL as owner |
| SeCreateTokenPrivilege | Create a token object | Mint tokens; held by the OS itself in normal operation |
| SeManageVolumePrivilege | Perform volume maintenance tasks | Low-level volume operations that have featured in escalation research; treat as sensitive |
| SeRelabelPrivilege | Modify an object label | Change integrity labels; held narrowly in normal configurations |
| SeIncreaseQuotaPrivilege, SeCreatePagefilePrivilege and similar operational rights | System administration operations | Less directly escalatory, but their holder population belongs in the same inventory |

Privilege assessment rules:

- Inventory privileges per token, not per job title. A service account with SeImpersonatePrivilege and a reachable named pipe is a different risk from the same account without the pipe.
- Record enabled versus held. A proof that required enabling a held privilege is still a proof; the privilege was already granted.
- Treat the combination, not the single entry: impersonation plus primary-token assignment is a chain; either alone may be inert.
- Note deny-only groups in filtered tokens before claiming an administrator "has no access" — after elevation, the same groups are fully enabled.

Logon sessions and how tokens are born:

| Logon type (common values) | Example | Token consequence |
|---|---|---|
| Interactive (2) | Console logon | Full interactive token, subject to UAC filtering for administrators |
| Network (3) | SMB or WinRM access to a service | Token created for the network logon; no interactive profile load by default |
| Batch (4) | Scheduled task configured to run as an account | Token for the task's identity, outside any interactive session |
| Service (5) | Service Control Manager starting a service | Token for the service account, in Session 0 |
| Unlock (7) | Unlocking a workstation | Reuses the existing interactive logon session |
| RemoteInteractive (10) | Remote Desktop session | Interactive-class token in the remote session |

### Integrity levels and UIPI

Mandatory Integrity Control (MIC) labels every process token and every securable object with an integrity level. The default mandatory policy is no-write-up: a subject may read objects at its own level or below in the general case, but may not write to an object at a higher level, regardless of what the DACL alone would allow.

Integrity levels:

| Level | SID form (relative value) | Typical holder |
|---|---|---|
| Untrusted | S-1-16-0 | Rare, explicitly stripped-down contexts |
| Low | S-1-16-4096 | Sandboxed renderers, Internet Explorer Protected Mode historically, AppContainer processes are Low or below in effect |
| Medium | S-1-16-8192 | Standard user processes by default |
| Medium Plus | S-1-16-8448 | Certain UAC-related and service contexts |
| High | S-1-16-12288 | Elevated administrator processes |
| System | S-1-16-16384 | SYSTEM services |
| Protected | S-1-16-20480 | Protected Process Light processes at the highest labels |

How the label is applied:

| Surface | Behaviour |
|---|---|
| Processes | Inherit the creator's level, capped by the executable's requested level and policy; an elevated process runs High, a standard process Medium |
| Files and registry keys | Default to Medium when unlabeled; the label can be set explicitly with integrity tools |
| Objects created by a Low process | Created at Low, so sandboxed code cannot leave Medium artefacts behind by default |
| Pipes and ALPC ports | Labelled like other objects; a Low client writing up to a Medium service is blocked by the mandatory check |

User Interface Privilege Isolation (UIPI):

| Aspect | Behaviour | Why it exists |
|---|---|---|
| Window messages | A lower-integrity process cannot send most window messages to a higher-integrity window | Blocks the historical "shatter attack" pattern of injecting behaviour into a privileged window through its message queue |
| Hooks and journal hooks | Lower-integrity hooks do not apply to higher-integrity processes | Prevents message and input interception across the level boundary |
| Clipboard and drag-and-drop | Mediated and restricted across levels, with defined exceptions | Data theft and injection both travel this path |
| UIAccess exception | A signed, properly installed application with the uiAccess attribute may drive higher-integrity windows | Accessibility tooling needs it; its holder population must be inventoried, because it is a deliberate hole in UIPI |
| Same-level interaction | UIPI does not restrict processes at the same integrity level | Two Medium processes for the same user can interact freely; MIC is not an intra-user boundary (see the boundary section) |

Assessment notes on integrity:

- Verify a process's level from its token, not from its window title or its owner. Tools that display integrity level read the token directly; do the same.
- A browser renderer at Low that can write to a Medium object is a confinement failure worth naming precisely: which object, which ACE or label allowed it.
- Integrity is a write-up control first. Claims that a Low process "cannot read anything" overstate it; read behaviour depends on the DACL and on specific object policies.
- Services running as SYSTEM sit at System integrity; a standard user's path to influencing them runs through descriptors, IPC checks and code-allowance policy, not through MIC alone.

### Sessions, window stations and desktops

Windows separates interactive work into sessions, and each session's user interface into window stations and desktops. These containers are security-relevant because window handles, messages and clipboard data do not cross them freely.

The container hierarchy:

| Layer | What it is | Security property |
|---|---|---|
| Session | An isolated instance of the user environment, created per logon context (services share Session 0) | Processes in different sessions cannot ordinarily interact through the user interface |
| Window station | A container within a session holding desktops, a clipboard and related state; interactive stations are named WinSta0 | Only the interactive window station receives keyboard and mouse input |
| Desktop | A container within a window station holding windows; the Default desktop is where applications run | A process's thread is attached to one desktop; windows do not appear on, or receive input from, another desktop |
| Secure desktop | The Winlogon desktop, used for logon and for UAC consent by default | Application desktops cannot read or inject into it, which is what makes the consent prompt trustworthy |

Session 0 isolation:

| Fact | Consequence |
|---|---|
| Since Windows Vista, services run in Session 0 and the first interactive user gets a later session | A service cannot directly display UI to a user, and a user cannot use window messages against a service's window — the service has none in the user's session |
| Interactive services (a service marked to interact with the desktop) are a legacy pattern | Their presence is a finding: the design they rely on is the design Session 0 isolation removed |
| Shatter attacks are the historical reason for both Session 0 isolation and UIPI | Any modern claim of a message-based attack on a privileged window must first explain how it crosses session and integrity separation |

Assessment checks for this layer:

| Check | What good looks like |
|---|---|
| UAC prompt desktop policy | Prompts appear on the secure desktop (the default); a policy that moves prompts to the user desktop weakens spoof resistance and should be justified |
| Service inventory for Session 0 | Only services; no interactive user process running in Session 0 without a reason |
| Desktop and station descriptors | Default descriptors on WinSta0 and Default; a loosened descriptor is a local escalation surface |
| Remote sessions | Each Remote Desktop logon in its own session; shared-session configurations are recorded as a deliberate exception |

### Logon, LSA and authentication packages — the local picture

The Local Security Authority (LSASS, lsass.exe) is the user-mode home of local authentication. Its position explains why so many mechanisms in this file converge on protecting one process.

| Component | Role |
|---|---|
| LSA (in LSASS) | Enforces local security policy, authenticates logons, issues tokens, holds credential material for active logon sessions |
| Authentication packages (MSV1_0, Kerberos, Negotiate and others) | Implement each protocol's validation inside LSASS |
| Credential material held for sessions | Depending on policy and protections: NT hashes, Kerberos keys and tickets, and — only where the legacy WDigest setting allows it — reversibly protected plaintext |
| SAM database | Local account database, validated by LSASS for local logons |
| DPAPI | Data Protection API: protects stored secrets under keys ultimately derived from the user's credentials and machine keys; it protects data at rest, and its keys' availability follows the logon session |
| Virtual accounts and service SIDs | Per-service identities (for example NT SERVICE\<name>) that let a service run with its own identity without a managed password |

Why LSASS is the centre of credential defence:

- A process that can read LSASS memory in an unprotected configuration can recover material for every logon session on the host, not only its own.
- That is a host-level consequence from a local read primitive, which is why Credential Guard moves secrets out of LSASS's normal address space and why RunAsPPL restricts who may open the process at all.
- The protections are complementary, not interchangeable: one isolates the secrets, the other hardens the process that remains. The credential section of the offensive AD skill covers the attack families; this file covers the platform states that decide them.

### UAC internals

User Account Control exists to make administrators work, by default, with a standard user's effective rights, and to make the transition to full rights explicit. Its internals matter because most misunderstandings about Windows privilege start here.

The split-token model:

| Stage | Token state |
|---|---|
| Administrator logs on | Two linked logon sessions are created: one holding a filtered token, one holding the full token |
| Ordinary work | Processes run with the filtered token: administrative group SIDs are present but marked deny-only, powerful privileges are removed, and the integrity level is Medium |
| Elevation requested | The Application Information service (AppInfo) arranges a consent or credential prompt through consent.exe on the secure desktop |
| Elevation approved | The new process is created with the full token: administrative groups enabled, privileges present, integrity level High |
| Standard user requests elevation | No linked full token exists; an administrator's credentials must be supplied (over-the-shoulder elevation), creating a token for that administrator |

Elevation triggers and decisions:

| Trigger | Behaviour |
|---|---|
| Executable manifest requests elevation (requireAdministrator) | AppInfo prompts; the request cannot be silently granted for a third-party binary under default policy |
| Installer detection heuristics | Legacy installer-like executables without manifests may be treated as requiring elevation, by heuristic |
| Auto-elevation | Certain Microsoft-signed system binaries in protected locations, with specific manifests, elevate without a prompt for administrators in admin-approval mode |
| File and registry virtualization | Legacy applications that write to protected system locations may be silently redirected to a per-user virtual store, instead of elevating |

UAC policy levels (the slider and its policy equivalents):

| Setting | Behaviour for administrators | Assessment note |
|---|---|---|
| Always notify | Prompt on program changes and on Windows settings changes, on the secure desktop | The strictest interactive posture; also the one users most often ask to relax |
| Notify only when programs try to make changes (default class) | Prompt for program elevation; Windows settings changes by the user do not prompt in the same way | The default balance; most bypass discussion targets this level's auto-elevation surface |
| Notify without the secure desktop | Prompt appears on the user desktop, screen not dimmed or switched | Weakens prompt integrity; record it as a distinct finding from the level itself |
| Never notify | Administrators elevate silently; the filtered token concept is effectively disabled for interactive use | Equivalent, for interactive administrators, to running unfiltered. A critical build finding where it appears without justification |

The boundary question, stated precisely:

| Claim | Microsoft's position, as documented in its servicing criteria and UAC documentation |
|---|---|
| "A UAC bypass is a security vulnerability" | Not by itself. Microsoft does not define UAC as a security boundary; a technique that lets an administrator in admin-approval mode elevate without a prompt, using only that administrator's own rights, is treated as a defence-in-depth issue rather than a boundary crossing, and may not receive a security fix on boundary grounds |
| "So UAC is useless" | Incorrect. UAC's stated purposes include reducing the exposure of the full token, making elevation visible, and enabling standard-user operation. It changes real-world risk without being a serviced boundary |
| "A standard user elevating without credentials is the same thing" | No. A standard user obtaining an administrator token without credentials crosses a real privilege boundary and is a different class entirely |
| Reporting rule for this library | Report the class accurately: standard-user-to-administrator is an escalation finding; administrator filtered-to-full without prompt is reported as a hardening and visibility finding unless it also crosses a second boundary (for example into SYSTEM, another user, or a sandbox escape) |

Auto-elevation surface discipline:

- Inventory auto-elevating binaries and the COM objects and file associations they expose, because that indirection is where documented elevation-of-visibility issues concentrate.
- Distinguish a prompt-free elevation that stays inside the same administrator's rights from one that reaches SYSTEM, another session, or a protected process; only the latter classes change the severity.
- Record the UAC level and the secure-desktop policy with every UAC finding. The same technique has different meaning at different levels.

### AppContainer and sandboxing models

AppContainer is Windows' capability-based confinement profile, introduced for packaged and store-class applications and now used well beyond them. It replaces the question "who is this process" with "who is it, and which named capabilities has it been granted".

How an AppContainer token differs:

| Element | Behaviour |
|---|---|
| Package SID | Every AppContainer package has its own SID; the process token carries it, so each package is a distinct principal |
| Capability SIDs | Named capabilities (for example internetClient, internetClientServer, privateNetworkClientServer, and device and location capabilities) are added to the token only when granted |
| Lowbox token | The token type used for AppContainer processes, combining Low integrity with the package and capability SIDs |
| Access check change | In addition to the normal DACL check, objects must grant the package SID or a held capability; a broad grant to Everyone does not by itself satisfy the AppContainer check in the general case |
| File system and registry isolation | Packaged applications receive per-package storage locations and virtualized views, so ordinary writes land in the package's own area |
| Network isolation | Outbound and inbound network access are denied without the corresponding capabilities, and can be further shaped by network isolation policy and loopback rules |
| LPAC (Less Privileged AppContainer) | A further-restricted profile used for especially sensitive brokers and helpers, with a minimal default capability set |

What AppContainer does and does not confine:

| It does | It does not, by itself |
|---|---|
| Give each package a distinct identity that descriptors can allow or deny | Make the application's own logic safe; a granted capability is a real grant |
| Deny network access by default without capabilities | Inspect content; a renderer bug inside the container is still a bug, contained rather than prevented |
| Isolate per-package storage | Protect data the user deliberately grants through a broker (a picked file is intentionally handed in) |
| Compose with brokers: privileged broker processes mediate access to files, devices and system features through defined contracts | Remove the broker as a target; the broker's interface becomes the new attack surface and must be assessed as such |

Broker model, stated plainly:

| Element | Role |
|---|---|
| Confined process | Parses untrusted content or performs the risky work; holds few capabilities |
| Broker process | Runs outside the container at higher privilege; exposes a narrow, validated interface |
| Contract / capability grant | The defined set of objects, devices or operations the broker will perform on request |
| Failure mode to assess | A broker method that accepts an unvalidated path, handle or flag from the confined side converts confinement into a confused-deputy path |

Other Windows sandboxing ingredients that predate and surround AppContainer:

| Ingredient | What it contributes |
|---|---|
| Restricted tokens | Tokens with powerful SIDs removed or made deny-only, and with restricting SIDs added so access requires both a normal allow and a restricting allow |
| Job objects | Group processes and impose limits: kill-on-close, resource limits, and user-interface restrictions that stop a confined process reaching outside desktops and objects |
| Alternate desktops | Run confined UI on a separate desktop so it cannot message or read the user's desktop |
| Integrity levels | Low integrity as the floor for content processes (see integrity section) |
| Process mitigation policies | Per-process restrictions on dynamic code, image loads, extension points and system calls (see mitigation section) |
| Win32k system-call filtering where applied | Reduces the kernel surface reachable from a confined process, notably for browser and reader sandboxes that adopt it |

#### Worked example — browser renderer isolation

A modern Chromium-class browser (Microsoft Edge is the Windows-native instance) is the clearest worked example of these ingredients composed. Firefox's content-process sandbox uses the same Windows primitives with its own levels; the table below describes the composed model, and an assessment records the actual browser and version tested rather than assuming it.

Process model:

| Process | Typical privilege | Role |
|---|---|---|
| Browser (main) process | Medium integrity, normal user token | Owns the profile, downloads, extensions, navigation decisions; the broker for the whole application |
| Renderer processes | Low integrity, restricted token; on current Edge builds, AppContainer-based confinement for renderers is a documented, progressively deployed configuration | Parse and render untrusted web content, one or more sites per process |
| GPU process | Restricted, separately sandboxed | Composites and renders graphics; a frequent boundary because it parses complex graphics data |
| Utility processes (network, storage, audio and others) | Each restricted to its function | Isolate individual services so one parser's compromise is not the browser's compromise |
| Extension processes | Sandboxed separately from renderers | Run extension code with the extension's granted permissions, not the page's |

Site isolation, the second axis:

| Aspect | Behaviour |
|---|---|
| Principle | Different sites are placed in different renderer processes, so a renderer compromise does not automatically expose another site's data in the same process |
| Origin of the design | Deployed broadly in response to speculative-execution attacks (the Spectre class), which showed that process separation is the unit that speculative side channels respect |
| Assessment consequence | "The browser is sandboxed" is two claims, not one: the renderer's confinement from the operating system, and sites' isolation from each other. Report them separately |
| Cost honesty | Site isolation increases memory use; a configuration that disables it for performance is a recorded trade-off, not a silent default |

What a renderer escape must therefore cross, in order:

| Layer | Question for the report |
|---|---|
| Renderer code execution | Assumed: the content bug is the starting point, not the finding |
| Sandbox confinement | Can the code open files, registry keys or pipes outside its token, capabilities and job limits? |
| Broker interface | Can it misuse a browser-process interface (a Mojo-class IPC interface in Chromium) to make the broker act for it? |
| Kernel surface | Can it reach a kernel vulnerability through the system calls still permitted to it? |
| Site isolation | Does the compromise expose only the compromised site's process data, or other sites as well? |
| User profile | Only after the above does the path reach the user's ordinary Medium-integrity world |

Assessment rules for sandboxed applications generally:

- Read the confined process's token live: integrity, restricting SIDs, package and capability SIDs, and its mitigation policies. The token is the sandbox, stated in one object.
- Test with content or a test process at the confined level, and record attempted operations and their results; do not infer confinement from the process name.
- Treat every broker interface as an API security review: parameters, handle passing, path handling and state assumptions.
- Record the fallback: some applications silently run unsandboxed when a component fails or on unsupported configurations. The fallback state, if reachable, is the real posture.

### AppLocker and WDAC — deciding which code may run

Application control answers a prior question to all the above: should this code be allowed to start at all? Windows has two generations of the answer, and they are not equivalent.

AppLocker:

| Aspect | Behaviour |
|---|---|
| Introduction and target | Introduced with Windows 7 / Server 2008 R2 class systems; policy for which executables, installers, scripts, libraries and packaged apps a user or group may run |
| Rule types | Publisher (signed, with product and version conditions), file hash, and path rules |
| Collections | Executable, DLL, script, Windows Installer, and packaged-app rule collections, each enabled separately |
| Modes | Enforced, or audit-only per collection |
| Identity basis | Rules apply per user or group; the same binary can be allowed for administrators and denied for standard users |
| Known structural limit | Path rules over user-writable directories, and rules that permit a broad publisher or a script host, create by-design allowances that attackers have historically lived inside. AppLocker is widely documented as a hardening layer that determined local code execution can often route around, rather than a serviced security boundary |

WDAC (Windows Defender Application Control):

| Aspect | Behaviour |
|---|---|
| Basis | Code Integrity, the same engine that enforces driver signing in the kernel, extended to user-mode code through policies |
| Policy form | XML-authored, compiled to a signed or unsigned policy file deployed to the host; base policies can be layered with supplemental policies |
| Identity basis | Primarily device-based: policy applies to the machine and its code, not per-user in the AppLocker sense |
| Rule sources | Signer rules, hash rules, file attributes, and reputation-assisted options such as the Intelligent Security Graph and the managed-installer concept, which trusts code laid down by a designated installer |
| Modes | Audit or enforced, per policy; multiple policies can coexist with defined precedence |
| Signing and protection | A signed policy can only be replaced by a policy signed by an authorized signer, which is what turns WDAC from a configuration into a control an administrator-level attacker cannot simply rewrite |
| Kernel relationship | Kernel-mode code integrity and HVCI build on the same trust decisions; a WDAC review and an HVCI review overlap by design |

AppLocker versus WDAC, for the report:

| Question | AppLocker | WDAC |
|---|---|---|
| Primary intent | Per-user application rules for managed desktops | Device-wide code integrity enforcement |
| Resists an administrator attacker? | Weakly; policy is comparatively easy to alter or route around | A signed, locked policy is designed to resist exactly that |
| Granularity | User and group scoped | Machine scoped, with supplemental policies for roles |
| Typical finding | User-writable path allowance, DLL collection not enabled, audit mode left on | Unsigned policy an administrator can replace, managed installer too broadly trusted, audit mode reported as enforcement |
| Boundary status | Documented by Microsoft guidance as a defence-in-depth / application-control layer, not a security boundary | Stronger by design, but its guarantee is exactly as strong as its signing and deployment discipline |

Assessment rules for application control:

- Test one unsigned binary, one script and one library; record run-versus-block and the event each produced. Mode claims without a test artefact are intentions.
- Inventory the allowances, not only the denials: every path rule, publisher rule and managed-installer trust is a standing code-execution grant.
- Check the DLL / library collection explicitly; executable-only control leaves the library load path open.
- State who can change the policy and how. If the answer is "any local administrator, silently", grade the control accordingly.

### Process mitigations, CFG and CET

Beyond policy, Windows applies per-process and per-system mitigations that raise the cost of exploiting memory-corruption bugs. These do not decide whether code runs; they decide what a bug in running code can be turned into.

Baseline memory protections:

| Mitigation | Mechanism | Note |
|---|---|---|
| DEP / NX (Data Execution Prevention) | Marks data pages non-executable; code cannot run from stack or heap pages | Policy levels vary (opt-in, opt-out, always-on per process and system settings); record the process's actual policy |
| ASLR (Address Space Layout Randomization) | Randomizes image, heap, stack and other base addresses; includes force-ASLR and bottom-up randomization options | An image that opts out, or a fixed-address library, weakens the whole process that loads it |
| Heap protections | Metadata checks, allocation randomization and guard mechanisms in the Windows heap | Background hardening; relevant when grading a heap-corruption claim |
| Child-process and extension-point restrictions | Process policies that block creating child processes, loading legacy extension points, or loading images from remote or low-integrity locations | Applied by browsers, Office-class applications and exploit-protection profiles |
| Dynamic-code policy | Blocks a process from generating or modifying executable code at runtime | Breaks JIT engines unless they use the defined out-of-process or opt-in patterns, which is why its presence is application-specific |
| System-call and Win32k restrictions | Policies reducing the reachable kernel call surface for a process | A sandbox-strengthening mitigation; its absence in a content process is a depth finding |

Control Flow Guard (CFG):

| Aspect | Behaviour |
|---|---|
| Kind | A compiler and operating-system control-flow integrity scheme, available to binaries built with it from the Windows 8.1 / 10 toolchain era onward |
| Compile time | The compiler identifies legitimate indirect-call targets and emits a check before indirect calls, consulting a per-process bitmap of valid targets maintained with OS support |
| Runtime | An indirect call to an address not marked valid in the bitmap terminates the process |
| Export suppression and strict CFG | Options that reduce the set of valid targets further, including treating exported functions conservatively |
| Limits, honestly | CFG checks indirect calls; it does not validate return addresses (that is the shadow stack's job), its granularity is the bitmap's, and a binary not built with CFG receives none of it. A process is only as covered as the weakest loaded module's participation |

CET — hardware-enforced control flow:

| Aspect | Behaviour |
|---|---|
| Technology | Intel Control-flow Enforcement Technology, exposed in Windows as Hardware-enforced Stack Protection |
| Shadow stack | A hardware-maintained, protected copy of return addresses. On a return, the processor compares the normal stack's address with the shadow stack's; a mismatch faults. This is the return-oriented-programming countermeasure CFG never provided |
| Indirect Branch Tracking (IBT) | Requires indirect branches to land on marked instructions, constraining jump-oriented techniques; Windows support and enablement vary by build and component, and must be verified per host rather than assumed from the CPU name |
| Requirements | A CET-capable CPU, OS support, a compatible binary (CET compatibility marking), and no incompatible module loaded into the process |
| Compatibility reality | One non-compatible module can cause the protection to be off or relaxed for that process. Per-process state, read live, is the only honest report |
| Kernel shadow stacks | Where supported and enabled, the same idea protects kernel-mode stacks; record it as a separate line from user-mode state |

Exploit Protection (system and per-program settings):

| Element | Note |
|---|---|
| Provenance | The configurable successor surface to EMET, delivered as Windows Security exploit-protection settings and deployable by policy and XML |
| Scope | System-wide defaults plus per-program overrides for CFG, DEP, ASLR variants, heap, image-load, system-call and other mitigations |
| Assessment rule | Read the effective settings for the specific in-scope executables. A system default does not prove a per-program override does not exist, in either direction |

Mitigation assessment table, per process:

| Field to record | Why |
|---|---|
| Process name, signer and version | Mitigations attach to binaries and builds |
| Integrity level and token type | Connects this section to the token and sandbox sections |
| DEP, ASLR, CFG state | The baseline trio for any memory-corruption grading |
| CET / hardware-enforced stack protection state and CPU support | Separates "hardware absent" from "policy off" from "module incompatible" |
| Dynamic-code, image-load and system-call policies | The sandbox-depth mitigations |
| Source of each setting | Binary, system policy, or per-program override — the remediation owner differs |


### Virtualization-Based Security, HVCI and Credential Guard

Virtualization-Based Security (VBS) uses the Windows hypervisor to create a second, higher trust world beside the normal operating system. Understanding VBS means understanding its two trust levels.

Virtual Trust Levels:

| Level | Name | Contents |
|---|---|---|
| VTL0 | Normal world | The ordinary Windows kernel and all normal processes, including LSASS in its normal role |
| VTL1 | Secure world | The Secure Kernel, and isolated user-mode trustlets that hold material VTL0 should not be able to read even if VTL0's kernel is compromised |

The design claim, stated carefully: code running in VTL0 — including a compromised normal kernel — cannot directly read VTL1 memory. That is a stronger claim than any user-mode protection in this file, and it is why VBS is the foundation for the two features below. It is also a claim about a specific adversary (compromised VTL0); it does not make the host invulnerable to firmware, hypervisor or physical attacks, which sit outside this model.

HVCI — Hypervisor-Protected Code Integrity (Memory Integrity):

| Aspect | Behaviour |
|---|---|
| Mechanism | VBS enforces kernel code integrity from VTL1: kernel memory cannot be both writable and executable, and executable kernel pages must have passed code-integrity validation |
| Consequence | The classic kernel-tampering pattern — allocate kernel memory, write shellcode, execute it — is blocked structurally rather than detected |
| Compatibility cost | Kernel drivers that violate writable/executable separation fail to load. An estate that "cannot enable HVCI" usually has a named incompatible driver; that driver is the finding |
| UI name | Exposed in Windows Security as Memory Integrity under Core Isolation |
| Verification | State must be read as running, not merely enabled in a settings page; incompatible drivers produce a configured-but-not-running state that is reported as not running |

Credential Guard:

| Aspect | Behaviour |
|---|---|
| Mechanism | A VTL1 trustlet (the isolated LSA process, LsaIso) holds credential material — derived keys, Kerberos material and NT hash material for logon sessions — while the VTL0 LSASS process handles protocol work and asks the trustlet for operations |
| Protected material | Credentials for interactive and remote logon sessions that fall under Credential Guard's documented scope |
| Not protected, by design | Material outside that scope: for example application-specific stored secrets, DPAPI user data generally, credentials of sessions and account types Credential Guard does not cover, and anything obtained by other means entirely (replication rights, directory extraction, a user typing into a spoofed prompt) |
| Requirements | UEFI firmware, Secure Boot (strongly tied to its guarantee), a TPM for key protection, virtualization extensions, and a supported edition and build |
| Lock options | Can be enabled with UEFI lock, so that disabling it requires physical UEFI access rather than an administrator's registry change from inside Windows |
| Compatibility notes | Some legacy authentication protocols and credential-delegation patterns are incompatible; an estate's exception list is part of the finding |

VBS assessment matrix — record each row separately:

| Feature | Possible observed states | Evidence source |
|---|---|---|
| Hypervisor present and VBS running | Running / not running | System information and device-guard status tooling report VBS status and running services |
| Credential Guard | Running / configured but not running / not configured | The same status output lists it among running or configured security services; only "running" protects |
| HVCI / Memory Integrity | Running / configured but not running / not configured | Status output plus the incompatible-driver list when not running |
| UEFI lock | Locked / not locked, per feature | Policy and registry state, verified against documentation for the build |
| Secure Launch (System Guard) | Configured / not configured, on supporting hardware | Firmware and policy state; a separate, deeper boot measurement feature where present |

Credential Guard reporting rules:

- State the protected class precisely. "Credential Guard is on" answers the LSASS-memory question for covered sessions; it says nothing about DCSync-class attacks, ticket theft from a user's own session context, or phishing.
- A host where administrators log on interactively to workstations still exposes those sessions' usable material through legitimate channels; Credential Guard narrows memory extraction, it does not tier an estate by itself.
- Pair the VBS finding with tiering: the control's value is highest where privileged logons occur on lower-trust hosts, which is exactly the practice tiering exists to stop.

### LSA protection (RunAsPPL)

LSA protection applies the Protected Process Light (PPL) model to LSASS. PPL is a signing-based protection level: a protected process can only be opened with restricted access by callers that meet its protection requirements, and only signed, appropriately trusted code may load into it.

How PPL decides:

| Element | Behaviour |
|---|---|
| Protection level | A process is launched with a protection level defined by its signer type; LSASS protected as the LSA signer level |
| Access consequence | Ordinary administrator processes, even with SeDebugPrivilege, cannot open protected LSASS with the memory-read access credential tools expect |
| Code loading consequence | Unsigned or insufficiently trusted DLLs cannot be loaded into the protected process, which also closes the LSA plug-in injection path for non-compliant packages |
| Prerequisites | Secure Boot state and edition/build support affect the guarantee; third-party LSA plug-ins (authentication and password-filter packages) must be properly signed, or LSASS protection cannot be enabled cleanly |

Configuration and verification:

| Item | Note |
|---|---|
| RunAsPPL configuration | Set by policy or by the LsaCfgFlags registry value under the LSA configuration; a value enabling it without UEFI lock can be changed by an administrator, while the UEFI-locked variant persists a variable in firmware |
| Verification | LSASS's protection is observable from process-protection tooling and from the LSA operational state; "the registry value is set" is configuration, "the running process is protected" is enforcement — record the latter |
| Interaction with Credential Guard | Independent controls that are strongest together: Credential Guard removes the secrets from LSASS's normal memory; LSA protection hardens the process that remains. Neither's presence proves the other's |
| What it does not do | It is not a hypervisor boundary. A kernel-level adversary (a loaded malicious or vulnerable signed driver) operates in a different class from the user-mode access PPL blocks. Reports must name the class tested |

### Secure Boot, TPM and measured boot

The boot chain decides whether everything above starts on a trustworthy foundation. A perfectly configured OS booted by compromised firmware or a substituted boot loader is a story told by a liar.

Secure Boot:

| Element | Role |
|---|---|
| UEFI firmware | Verifies signatures before executing boot code, replacing the legacy BIOS trust-anything model |
| Platform Key (PK) | The root key controlling who may update the Secure Boot configuration |
| Key Exchange Keys (KEK) | Keys authorized to update the signature databases |
| Signature database (db) and forbidden database (dbx) | Allowed signers for boot components, and revoked signers respectively. A stale dbx is a known weakness: revoked-but-not-yet-distributed boot loaders remain trusted |
| Windows Boot Manager and winload | Verified components that continue the chain, verifying the kernel and early drivers in turn |
| ELAM (Early Launch Anti-Malware) | A Microsoft-signed early driver that evaluates subsequent boot drivers before they initialize, giving antimalware the first word on driver classification |

Measured Boot and the TPM:

| Element | Role |
|---|---|
| TPM (Trusted Platform Module) | A hardware component providing protected storage, key operations and Platform Configuration Registers (PCRs) |
| PCRs | Registers that can only be extended (a one-way measurement accumulation), not arbitrarily written; each boot component extends its measurement into designated PCRs before executing the next |
| Measured Boot log | The event log of measurements, which together with the PCR values lets a verifier reconstruct what actually booted |
| Sealing | A key sealed to PCR values is released only when the boot state matches; this is how disk-encryption keys are bound to an untampered boot chain |
| Remote attestation / Device Health Attestation | A service evaluates a device's boot measurements and Secure Boot state and reports a health claim that access policy can consume |

BitLocker's relationship to this chain:

| Aspect | Note |
|---|---|
| TPM-only protector | Releases the volume key when PCRs match the expected boot state; no user secret is involved, which is convenient and entirely dependent on boot integrity |
| TPM+PIN and other multifactor protectors | Add a knowledge factor for higher-assurance cases |
| PCR profile changes | Firmware updates, boot-order changes and Secure Boot database updates legitimately change measurements; an estate's recovery-key handling is tested by its first firmware update, not by an attacker |
| Assessment stance | Record protector type, Secure Boot state and recovery-key escrow. "BitLocker on" without the protector type is an incomplete finding |

Driver signing and kernel code integrity (the boot chain's continuation):

| Control | Behaviour |
|---|---|
| Driver Signature Enforcement (DSE) | Kernel drivers must be properly signed (with the attestation / certification requirements of current Windows versions for new kernel drivers) |
| Kernel Patch Protection (PatchGuard) | Periodically verifies the integrity of critical kernel structures and code; a tampering detection bug-checks the machine. It is an integrity tripwire, not a real-time access control |
| Test-signing mode | A boot configuration that accepts test-signed drivers. Its presence on a production host dissolves DSE's guarantee and is a critical finding |
| Vulnerable-driver problem | A properly signed but vulnerable driver is legitimately trusted by DSE and can be abused for kernel access (the bring-your-own-vulnerable-driver class). The defence is revocation and blocklist policy (Microsoft's vulnerable driver blocklist, enforced most strongly with HVCI), not signature checking alone |

Boot assessment checks:

| Check | Evidence |
|---|---|
| Secure Boot state | Firmware state read from the OS (Confirm-SecureBootUEFI class query) plus the host's boot mode |
| Boot configuration | Test-signing and debug settings read from the boot configuration data; both must be off in production |
| dbx currency | Secure Boot revocation database age, where the estate manages it |
| TPM state | Presence, version (2.0 expected on modern estates), and readiness |
| Measured Boot log presence | Whether boot measurement events exist and are collected by the estate's attestation or monitoring |

### The security-boundary definition and servicing criteria

Every severity claim in this library ultimately appeals to this section. Microsoft publishes the criteria by which it decides whether a reported defect is a security vulnerability it will service with a security update. An assessor who grades against a private definition will over- and under-call findings in predictable places.

What Microsoft means by a security boundary:

| Formulation | Substance |
|---|---|
| Core idea | A security boundary is a separation where code and data on one side cannot be trusted by the other side, and the trusted side enforces the separation. Crossing from the untrusted side to the trusted side without authorization is a boundary violation |
| Servicing consequence | A defect that crosses a defined boundary in a default or supported configuration is treated as a security vulnerability. A defect that does not cross one may be fixed as a quality or defence-in-depth improvement, on a different schedule and without the same severity |

Boundaries Microsoft recognizes for Windows (per its published servicing criteria):

| Boundary | Crossing that counts |
|---|---|
| Network boundary | Unauthenticated remote code or data reaching a privileged parser or service without authorization |
| Kernel boundary | User-mode code achieving kernel-mode code execution or equivalent kernel data manipulation |
| Process boundary | Code in one process manipulating another process it should not be able to access, across differing privilege or identity |
| Session boundary | Code in one logon session affecting another session's processes or data |
| Virtual machine boundary | Guest code affecting the hypervisor or another guest |
| Virtual container / sandbox boundary | Confined code (AppContainer, browser sandbox, container isolation) reaching the host or an unconfined context |
| User boundary | One user's code or data affecting another user's, on a shared machine |
| Web / site boundary in the browser | One site's content affecting another site's data or the browser's privileged context |

Configurations and relationships that are NOT security boundaries (per the same criteria and related Microsoft documentation):

| Non-boundary | Why, and what follows |
|---|---|
| Administrator to kernel | An administrator is already fully trusted on the machine; code running as administrator reaching the kernel crosses no boundary, because the administrator could install drivers and services by design. Findings must therefore start from a non-administrator position to claim a kernel crossing |
| Administrator filtered token to full token (UAC) | UAC is not a security boundary (see UAC section). Same-user, same-administrator elevation visibility is defence in depth |
| Same user, same integrity level, between processes | Processes of the same user at the same level are not separated by a serviced boundary; one Medium process interfering with another Medium process of the same user is generally outside the boundary model |
| Same user across integrity levels, in the general case | Integrity levels are a defence-in-depth mechanism; Microsoft's criteria have historically treated same-user integrity crossings as non-boundary, which is why a Low-to-Medium same-user escape is graded differently from a sandbox escape to a different user or to SYSTEM. Grade precisely and cite the configuration |
| Physical access outside the threat model | Many guarantees assume the attacker does not have unrestricted physical access; BitLocker with TPM+PIN changes parts of that model deliberately, and the report must state which physical model applies |
| Denial of service by an already-privileged actor | An administrator shutting down or crashing their own machine is not an elevation; availability findings need an unprivileged starting position |
| Features in non-default or unsupported configurations | A crossing that requires an already-insecure configuration the vendor documents as unsupported may not be serviced as a vulnerability; it remains a configuration finding for the estate that chose it |

How to grade with this, in practice:

| Situation | Correct grading move |
|---|---|
| Standard user gains SYSTEM on a host | A real boundary crossing (user and process boundaries); grade as a privilege-escalation vulnerability |
| Administrator gains kernel execution | Not a boundary crossing by itself; grade the underlying driver or configuration issue, not an escalation |
| Renderer code reaches the user's files at Medium | A sandbox-boundary crossing; grade against the browser's documented sandbox model |
| A tool reads LSASS on a host with no LSA protection and no Credential Guard, from local administrator | The administrator position already implies host compromise for most purposes; the finding is the missing hardening and the credential exposure to other sessions and tiers, not a fresh "vulnerability" in LSASS |
| A WDAC policy in audit mode allows a test binary | Not a bypass; the control was never enforcing. The finding is the mode |
| An AppLocker path rule allows code from a user-writable directory | A by-design allowance being used as designed; the finding is the policy design, graded as hardening unless a lower-privileged user crosses into another user's or SYSTEM's context through it |

Currency and honesty notes for this section:

- Microsoft revises its servicing criteria over time, and individual product teams publish boundary statements for their sandboxes (notably the Edge and Windows sandbox documentation). Cite the criteria version consulted and the date; do not quote a boundary claim from memory in a client report.
- Where a vendor's boundary statement and an estate's expectation differ, report both: "not a serviced boundary per the vendor; still a control failure against the estate's own standard" is a complete and honest sentence.

### Mechanism-to-technique mapping — the consolidated view

Each row joins a mechanism in this file to the attacker technique classes it constrains and the defender configuration that decides it. ATT&CK identifiers are given at the family level where they are stable.

| Mechanism | Attacker technique classes constrained | Defender configuration that decides it |
|---|---|---|
| DACLs and SACLs on objects | Privilege escalation through weak service, file and registry permissions (ATT&CK T1574 family, T1543.003 for services) | Descriptor review on services, binaries, pipes and sensitive keys; SACLs on Tier 0 objects |
| Privilege discipline (least privilege) | Token manipulation and privilege abuse (T1134 family) | Privilege inventory per service account; remove debug, driver-load and backup/restore rights from ordinary identities |
| Integrity levels and UIPI | Window-message injection and cross-level tampering classes | Keep content processes at Low; inventory UIAccess holders; do not loosen labels on sensitive objects |
| Session 0 isolation | Service-to-user UI attacks (historical shatter class) | No interactive services; services remain in Session 0 |
| AppContainer and sandboxing | Sandbox escape as a required second stage after content exploitation (T1189 / T1203 starting points) | Verify confined tokens live; review broker interfaces; keep the sandbox enabled and updated |
| Site isolation | Cross-site data exposure from one renderer compromise, including speculative side channels | Leave site isolation enabled; record any performance-driven exception |
| UAC | Silent use of a dormant full token; commodity malware's casual elevation | Strictest usable level, secure-desktop prompts on, standard-user daily operation |
| AppLocker | Casual execution of unapproved binaries and scripts (T1059 family friction) | Enforced mode, DLL collection on, no user-writable path allowances |
| WDAC | Persistent unapproved code, administrator-level code substitution | Signed enforced policy, narrow managed-installer trust, blocklist current |
| CFG | Return- and call-oriented programming through indirect calls | Build targets with CFG; verify per-process state; retire non-participating modules |
| CET shadow stack | Return-oriented programming against the return address | CET-capable hardware, compatible modules, hardware-enforced stack protection enabled per process |
| HVCI | Kernel code injection and unsigned or tampered kernel code (T1014 rootkit class friction) | Memory Integrity running; incompatible drivers remediated rather than the control disabled |
| Credential Guard | LSASS memory credential extraction for covered sessions (T1003.001) | Running (not merely configured), UEFI-locked where possible, on every host where privileged logons occur |
| LSA protection (RunAsPPL) | LSASS process access and LSA plug-in injection (T1003.001 friction) | RunAsPPL enforced and verified on the running process; signed plug-ins only |
| Secure Boot and measured boot | Bootkit and early-boot tampering (T1542.001 family) | Secure Boot on, dbx current, TPM attestation consumed by access policy |
| Driver signing and blocklist | Kernel access through loaded drivers, including vulnerable signed drivers (T1068 via driver class) | DSE on, test-signing off, vulnerable-driver blocklist enforced |
| DPAPI and credential storage design | Theft of stored secrets from files and profiles (T1555 family) | Minimize stored secrets; understand that DPAPI follows the logon, so session compromise is secret compromise |

Reading the map honestly:

- A mechanism constrains a class; it rarely eliminates it. Credential Guard does not stop phishing, and CFG does not stop a logic bug. Reports that claim elimination invite the next assessor to disprove them.
- The map is per host. The same technique class can be constrained on one host and open on the next; severity follows the population of open hosts that hold valuable sessions.
- Where two mechanisms overlap (Credential Guard and RunAsPPL; WDAC and HVCI), test both. Attackers route to whichever is absent, and single-control reporting hides that.

## Tooling

Use ordinary, realistic tooling; no specialized local setup is assumed.

- System information and status queries: edition, build, TPM, Secure Boot and VBS/Credential Guard/HVCI running state from the operating system's own reporting.
- Token inspection: whoami with its privilege and group switches, and token-listing utilities that show integrity level, SIDs, privileges and AppContainer state for a named process.
- Descriptor inspection: icacls-class file tools, registry-editor and console security views, service configuration queries, and the AccessChk-class utilities for effective rights on files, keys, services and objects.
- Process inspection: Process Explorer-class tooling for integrity, protection level, job limits and loaded modules; Process Monitor-class tracing for access attempts and their results.
- Mitigation readout: Get-ProcessMitigation-class cmdlets and exploit-protection settings export for per-process CFG, DEP, ASLR and CET state.
- Policy tooling: AppLocker policy consoles and cmdlets, WDAC policy tooling and CiTool for effective code-integrity policies, and the CodeIntegrity Operational event log.
- Boot tooling: boot-configuration queries for test-signing and debug state, TPM management reporting, and Measured Boot log review.
- Event logs: Security, System, CodeIntegrity Operational and LSA-related logs, exported with the host's time source noted.
- Notes register: per host, per mechanism — the observed state, the evidence artefact, and the configuration source for every claim.

Tooling rules:

- Prefer the operating system's own status output for enforcement claims; third-party summaries are leads, not evidence.
- Label every capture with host, build, account, and time. An unlabelled mitigation screenshot is not evidence.
- Read running state after a reboot wherever a control is boot-dependent; schedule the reboot inside the window rather than skipping the proof.
- Never install a test driver, test policy or test boot setting on a production host to complete a tooling checklist; lab hosts exist for that phase.

## Evidence & reporting

Report every result in Evidence -> Finding -> Path format, per host and per mechanism.

Evidence (raw, attributable):

- The host inventory line: edition, build, hardware class, TPM and boot mode, management channel.
- Per mechanism: the status output, policy export or token listing that shows the observed state, captured from the host itself.
- For access-check claims: the object's descriptor listing and the live access result from the named test token.
- For confinement claims: the confined process's token and mitigation readout, and the test operation results.
- For code-control claims: the test artefacts used, whether each ran, and the code-integrity events produced.
- For boot claims: Secure Boot state, boot configuration, and measurement or attestation artefacts.

Finding (interpretation):

- The mechanism, its observed state, and the boundary grading for that state, stated in one sentence each.
- The technique classes the state leaves open, named at family level, and the population of hosts sharing the state.
- The single configuration change that closes the gap, and whether an alternate path survives it.

Path (how the result was reached and what follows):

- The measurement sequence actually followed, including mechanisms that could not be measured and why.
- Impact at the level proven: a state proven on one host proves the class for identically built hosts, and is worded exactly that way — with the build identity evidenced, not assumed.
- Retest instructions: the same status query or test artefact, re-run, with the expected enforced result named.

Severity guidance:

- A standard-user path to SYSTEM or to another user's context through a descriptor, service or broker flaw is typically high to critical, graded by population.
- Missing credential isolation (Credential Guard and LSA protection both absent) on hosts where privileged users log on is typically high, because it converts any local foothold on those hosts into reusable credential material.
- A boot-chain failure (Secure Boot off, test-signing on, stale revocation database on an estate that claims boot integrity) is graded on the persistence and stealth it enables, not on the effort of flipping the setting.
- Audit-mode application control reported by the estate as enforcement is a reporting-integrity finding as well as a hardening gap; grade both aspects.
- A prompt-free elevation that stays within the same administrator's rights is graded as hardening, per the boundary section — and the report must show that grading reasoning rather than inflating or hiding it.

Never include real credential material in a report for this skill. Mitigation state, token structure with test identities, and redacted descriptors carry every finding here.

## Defence notes

For the report's remediation section and for retest criteria:

- Run daily work as a standard user. Most mechanisms in this file exist to make that posture survivable; an estate of permanent administrators discards them wholesale.
- Fix descriptors at the source object. An inherited over-grant is fixed on the parent, then verified on the children.
- Hold privileges narrowly: audit service accounts against the privilege catalogue, prefer virtual and managed service accounts, and remove standing debug and driver-load rights.
- Keep content in confinement: browsers and readers updated, sandboxes enabled, site isolation on, and broker surfaces reviewed when applications change.
- Enforce code control in enforced mode, with signed WDAC policy where the estate can sustain it; treat audit mode as a project phase with an end date, never as the control.
- Build binaries with the mitigations they claim: CFG and CET compatibility are toolchain decisions made once and inherited by every deployment.
- Turn on the hypervisor layer where hardware allows: VBS running, Credential Guard running and locked, HVCI running with its incompatible drivers remediated by name.
- Protect LSASS in depth: RunAsPPL verified on the running process, signed LSA plug-ins only, WDigest plaintext retention off, cached-logon counts set deliberately.
- Hold the boot chain: Secure Boot on, revocation database current, test-signing and debug off, TPM-backed protectors with escrowed recovery keys.
- Tier privileged logons away from ordinary hosts. Platform controls narrow what a foothold yields; tiering decides whether a privileged session is present to be yielded at all.
- Retest by re-measurement, not by policy screenshot: the running state after reboot is the fix's evidence.

### Defence verification prompts — per family

Identity and objects family:

- [ ] No ordinary identity holds SeDebugPrivilege, SeLoadDriverPrivilege or SeCreateTokenPrivilege.
- [ ] Service descriptors and binaries for SYSTEM services grant no write-class right to standard users.
- [ ] Ownership of sensitive objects rests with administrator groups, not project or user groups.
- [ ] SACLs exist on the objects whose abuse the estate claims it would detect.

Confinement family:

- [ ] In-scope browsers and readers run their content processes at Low integrity with restricted or AppContainer tokens, verified live.
- [ ] Site isolation is enabled, or its exception is written, dated and owned.
- [ ] UIAccess holders are inventoried and each has a current reason.
- [ ] No interactive services exist; services are in Session 0.

Elevation and code family:

- [ ] UAC is at the strictest usable level with prompts on the secure desktop.
- [ ] Application control is in enforced mode, with the DLL/library surface covered and no user-writable allowances.
- [ ] WDAC policy, where deployed, is signed, and its managed-installer trust is narrow and named.
- [ ] In-scope executables show CFG and, on CET hardware, hardware-enforced stack protection in their live mitigation readout.

Platform family:

- [ ] VBS, Credential Guard and HVCI each report as running, not merely configured, on hosts where privileged logons occur.
- [ ] LSASS reports as a protected process on the running host.
- [ ] Secure Boot is on, test-signing and debug are off, and the revocation database is current.
- [ ] BitLocker protector types are recorded per device class, with recovery keys escrowed and tested.

## Common mistakes

- Reporting a feature as enabled from a settings page when its running state was never read, or when a reboot was still owed.
- Treating audit mode in AppLocker, WDAC or code-integrity logging as if it blocked anything.
- Calling UAC a security boundary, or dismissing it as worthless because it is not one. Both errors produce wrong severity.
- Claiming an administrator-to-kernel path as a privilege escalation, against Microsoft's boundary definition.
- Reading a DACL without its owner, its inheritance flags and its mandatory label, then mis-stating the effective right.
- Confusing a null DACL with an empty DACL — the error inverts the finding.
- Assuming a service runs as the account shown in a console without checking its actual token, privileges and integrity on the running process.
- Assessing a browser's sandbox from its documentation while the installed build runs a renderer unsandboxed, in a fallback, or with site isolation disabled.
- Reporting "Credential Guard on" as "credentials are safe", without stating which credential classes and attack families remain open.
- Enabling HVCI or Credential Guard in policy, hitting an incompatible driver or plug-in, and leaving the estate in configured-but-not-running state while reporting success.
- Forgetting that one incompatible module can disable CET-class protection for a whole process, and reporting the CPU's capability as the process's state.
- Disabling a mitigation to make a legacy application work, without recording the exception, its owner and its expiry.
- Changing a production WDAC or boot setting to "test" a finding, instead of using a lab host and a test policy.
- Leaving test binaries, test policies, test services or loosened descriptors behind at close.

## Sources & references

Primary and high-credibility sources consulted for this file. Claims are anchored inline to documented mechanism names, policy surfaces and Microsoft's published servicing criteria; this list records the source classes and the principal works behind them.

- Microsoft Learn (official documentation): Windows security and the security model (access tokens, security descriptors, access checks); Mandatory Integrity Control and UIPI documentation; AppContainer and package capability documentation; User Account Control technical reference; AppLocker and Windows Defender Application Control documentation; Control Flow Guard and exploit-protection documentation; virtualization-based security, Credential Guard and HVCI (Memory Integrity) documentation; LSA protection (RunAsPPL) documentation; Secure Boot, Measured Boot, TPM and BitLocker documentation.
- Microsoft Security Response Center: the Microsoft Security Servicing Criteria for Windows — the boundary definitions, the list of relationships that are not security boundaries (including administrator-to-kernel and the status of UAC), and the servicing consequences used for grading in this file.
- Microsoft product and security blogs and whitepapers: VBS and Device Guard architecture writing, System Guard and Secure Launch documentation, the vulnerable-driver blocklist documentation, and browser security writing on the Chromium sandbox and site isolation as shipped in Microsoft Edge.
- Chromium project documentation: the sandbox design (restricted tokens, job objects, alternate desktops, broker architecture) and site-isolation design documents, used for the browser worked example's mechanism names.
- Intel documentation: Control-flow Enforcement Technology specification material for the shadow stack and indirect branch tracking, as the hardware basis for Windows hardware-enforced stack protection.
- MITRE ATT&CK: technique families referenced at family level in the mapping table, including T1003.001 (LSASS Memory), T1059 (Command and Scripting Interpreter), T1068 (Exploitation for Privilege Escalation), T1134 (Access Token Manipulation), T1189 and T1203 (initial content exploitation starting points), T1542.001 (Bootkit class), T1543.003 (Windows Service), T1555 (Credentials from Password Stores) and T1574 (Hijack Execution Flow).
- Practitioner and reference works used as learning indexes only: the Windows Internals book series (Russinovich, Solomon, Ionescu and successors) for object manager, token and session architecture terminology; vendor hardening guides for verification phrasing. Behaviour and terminology only — no text copied, and none of these are runtime dependencies.

Contradictions and currency notes resolved during research:

- UAC severity folklore: practitioner material often labels every prompt-free elevation a "UAC bypass vulnerability". Microsoft's own servicing criteria do not treat UAC as a security boundary. This file grades the two classes (same-administrator visibility versus standard-user escalation) separately, as the criteria require.
- Credential Guard scope inflation: summaries often imply Credential Guard protects "credentials" generally. Microsoft's documentation scopes it to defined logon-session material. This file states the protected and unprotected classes explicitly wherever the feature is claimed.
- CET availability confusion: hardware support, OS support, binary compatibility and per-process enablement are four separate facts that marketing summaries merge. This file requires them recorded separately.
- AppLocker versus WDAC equivalence: older guidance presents AppLocker as the endpoint of application control. Current Microsoft guidance positions WDAC as the stronger, device-wide control. This file grades them differently, on purpose.

## Self-check

Every named technique in this file is real and sourceable; nothing is invented for length.

- [ ] Target hosts, builds, hardware, permitted and forbidden tests, test identities, test objects, data limits and stop conditions were recorded before any active step.
- [ ] Token contents, privileges and integrity levels were captured live for each test identity, including the administrator's filtered token.
- [ ] Access-check claims rest on the object's actual descriptor — owner, DACL, SACL, inheritance and label — plus a live access result.
- [ ] Session, window-station and secure-desktop claims were observed, not assumed from defaults.
- [ ] UAC findings state the policy level and secure-desktop setting, and are graded against the boundary definition, not folklore.
- [ ] Sandbox claims rest on the confined process's live token, capabilities and mitigation readout, with the browser example recorded per process.
- [ ] Application-control claims rest on test artefacts and code-integrity events, with audit versus enforced mode settled by behaviour.
- [ ] CFG and CET claims separate hardware support, OS support, binary compatibility and per-process enablement.
- [ ] VBS, Credential Guard and HVCI are each reported as running, configured-but-not-running, or absent — never merged into one claim.
- [ ] LSA protection is verified on the running LSASS process, and its class limits are stated.
- [ ] Secure Boot, TPM, boot configuration and protector types are evidenced per host.
- [ ] Every severity claim names the boundary it alleges was crossed, or is explicitly graded as hardening.
- [ ] Test policies, test objects, test binaries and boot changes were reverted and the starting state verified at close.
- [ ] Retest criteria are re-measurements of running state after reboot, not policy screenshots.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
## Tooling

Tooling in this domain exists to read state that the operating system already maintains. No tool in this section creates a protection, proves a protection by its presence alone, or substitutes for a test artefact. Every tool output cited in a report is recorded with the host, the build, the account context it was run from, and the time, because the same tool run from a filtered token and from an elevated token can legitimately show different things.

Principles that govern tool choice here:

- Prefer the tool that reads the live object over the tool that reads the configuration that was supposed to produce it. A running process, a loaded policy and a booted state outrank a registry value, a console and an intention.
- Prefer Microsoft-shipped or Sysinternals tooling for state reads, because its output vocabulary matches the documentation the findings cite.
- Record the tool version where the output format is version-sensitive, notably for mitigation and device-guard reporting whose fields have changed between builds.
- Run inspection tools from a context that does not itself distort the measurement. A debugger-class tool attaching to a protected process changes what the process will permit, and that interaction is part of the evidence, not a failure of the tool.

### Process inspection — Process Explorer and Process Hacker-class tools

| Tool | What it is | What an assessor uses it for |
|---|---|---|
| Process Explorer (Sysinternals) | A Microsoft Sysinternals process viewer that shows the process tree, handles, loaded DLLs, token properties, integrity level, protection level, job membership and mitigation-related properties for running processes | Reading a live process's token and integrity level; confirming whether LSASS is running protected; seeing which DLLs a process actually loaded rather than which it was expected to load; inspecting handle access between processes |
| Process Hacker and its successor-class inspectors (System Informer) | An open-source process inspection tool of the same class, with detailed token, protection, mitigation and handle views | The same live-state questions as Process Explorer, with in some builds more detailed mitigation and token panes; useful as a second reader when one tool's display is ambiguous |
| Built-in process views (Task Manager, Resource Monitor) | Shipped with Windows and deliberately simplified | A quick sanity check on process identity and session; never the sole evidence for a token, protection or mitigation claim, because they do not expose the fields this file grades |

What process inspection proves and what it does not:

- It proves the state of the process that is running now, under the token it was actually created with. That is exactly the evidence the sandbox, integrity and LSA-protection sections require.
- It does not prove why the process has that state. Provenance — binary opt-in, system policy or per-program override — comes from policy tooling below, and the report joins the two.
- A protection level shown for LSASS is enforcement evidence. A protection level that cannot be displayed because the inspection tool itself was refused access is also evidence, and is recorded as such rather than retried until it succeeds.

### Signature and image verification — Sigcheck

| Aspect | Note |
|---|---|
| Tool | Sigcheck, a Sysinternals command-line utility for file version, timestamp and signature information |
| Uses in this skill | Verifying that a service binary, a driver or an auto-elevating binary is signed, by whom, and whether the signature verifies; reading version and publisher fields that AppLocker publisher rules and WDAC signer rules actually match against |
| Assessment value | Connects policy to artefact: a publisher rule is only as meaningful as the signatures on the files it governs, and an unsigned binary in a trusted path is visible in Sigcheck output before it is visible in an incident |
| Limits | A valid signature proves origin and integrity at signing, not safety. The vulnerable-signed-driver class exists precisely because signed and trustworthy are different claims, and Sigcheck output must be read alongside the blocklist state, not instead of it |

### Code-integrity policy tooling — CiTool and the Code Integrity surface

| Aspect | Note |
|---|---|
| Tool | CiTool, the code-integrity policy management tool shipped with supported Windows builds for listing and managing WDAC policies on a device |
| Uses in this skill | Listing the policies actually active on the host, with their identifiers and state, as the ground truth against which authored policies in a management console are checked |
| Companion surface | The CodeIntegrity Operational event log, which records policy load, audit and block decisions with the policy identity attached; and the policy files themselves on disk, whose presence and signatures are part of the evidence |
| Assessment value | Settles the audit-versus-enforced and authored-versus-applied questions that dominate application-control findings. A policy that exists in a console but not in CiTool's active list is not protecting the host |
| Limits | CiTool reports policy state; it does not grade policy design. A narrow, signed, enforced policy and a broad, unsigned, enforced policy can look equally "active" while differing completely as controls, which is why the allowances inventory in the WDAC section remains a human task |

### Process mitigation tooling — Get-ProcessMitigation and Exploit Protection

| Aspect | Note |
|---|---|
| Tool | Get-ProcessMitigation, a PowerShell cmdlet in the Process Mitigations module shipped with Windows, which reports the mitigation settings that apply to a named process or from system and per-program configuration |
| Uses in this skill | Reading the effective DEP, ASLR, CFG, CET-compatibility, dynamic-code, image-load, extension-point and system-call settings for in-scope executables, and distinguishing settings that come from the system defaults from per-program overrides |
| Companion surface | The Windows Security Exploit Protection settings surface and its exportable policy form, which is where the same settings are authored and reviewed |
| Assessment value | Turns "the application is hardened" into a per-mitigation, per-process record, and separates the three honest explanations for a missing mitigation: the hardware does not support it, the policy does not enable it, or a loaded module is incompatible with it |
| Limits | A mitigation reported as configured for a binary is a statement about the next process created from that configuration as much as about any process already running. Where the distinction matters, pair the cmdlet output with a live process read from the inspection tools above |

### Platform and boot state — msinfo32, TPM tooling and Secure Boot queries

| Tool or surface | What it reports | Assessment use |
|---|---|---|
| msinfo32 (System Information) | OS build and edition, hardware class, Secure Boot state, and the VBS and device-guard summary lines including which security services are configured and which are running | The single fastest honest snapshot of the VBS family: it is the surface that visibly separates "configured" from "running" for Credential Guard and memory integrity |
| tpm.msc (TPM Management console) | TPM presence, readiness, specification version and status on the local machine | Confirming that a TPM exists, is version 2.0 on a modern estate, and is ready for use, before any measured-boot or sealing claim is made |
| TPM PowerShell cmdlets (the TrustedPlatformModule module, including Get-Tpm) | Programmatic TPM presence, readiness, enabled and activated state, and related properties | The scriptable form of the same facts, suitable for fleet-wide collection into the per-host state table |
| Confirm-SecureBootUEFI | Whether Secure Boot is enabled on a UEFI system, run from an elevated context | The direct Secure Boot evidence line in a boot-chain finding, paired with boot-mode information where legacy boot makes the query inapplicable |
| Device-guard status reporting (the Win32_DeviceGuard information exposed through Get-ComputerInfo and related surfaces) | Virtualization-based security status, the security services configured and running, and code-integrity policy enforcement status | The structured counterpart to the msinfo32 summary, used when VBS state must be collected and compared across many hosts |
| Boot configuration tooling (bcdedit) | The current boot entries and their settings, including test-signing and debug state | Evidence for the driver-signing findings: test-signing or kernel debug enabled on a production host is read here, not inferred |
| Event Viewer and the event-log cmdlets | Security, System, CodeIntegrity Operational, DeviceGuard and related channels | The historical record behind every other tool in this section; tool output shows now, the logs show what happened during the test window |

### Descriptor, service and policy inspection

| Surface | Use in this skill |
|---|---|
| Security property pages and descriptor editors in the management consoles | Reading owners, DACLs and SACLs on files, registry keys and directory objects in their native form, including inheritance and protection flags |
| Service configuration tooling (the Services console and the service command-line tools) | Reading a service's account, image path, recovery actions and descriptor, and rehearsing changes on a test service rather than a production one |
| Group Policy and MDM reporting surfaces | Establishing provenance for every setting above: which channel delivered it, and which channel would win on conflict |
| Effective-access evaluation in the consoles | A first estimate of a principal's rights on an object, always confirmed by a live access attempt on a test object where the right is contested |

Tooling honesty rules:

- Name the tool, its source and its version class in the evidence. "A tool showed" is not evidence.
- Never report a state from a screenshot of a settings page when a state tool exists for the same fact. Settings pages show intent; state tools show effect.
- Where two tools disagree, report both outputs and the context each was run from. Disagreement between a configuration reader and a live-state reader is itself the finding in most configured-but-not-running cases.

## Evidence & reporting

The unit of reporting in this skill is one mechanism, on one host, in one observed state. Estate-level prose about "Windows hardening" is not a deliverable. The deliverable is the per-host mechanism state table, the findings that fall out of it, and the single change that closes each gap.

### The Evidence -> Finding -> Path format

Every result is written in three parts, in this order:

| Part | Contents | Rules |
|---|---|---|
| Evidence | The observed state, quoted from the tool or test that produced it: the token listing, the mitigation readout, the policy list, the event produced by a test artefact, the pre- and post-reboot state | Evidence is a measurement, not a summary. It names the host, build, test identity, tool and time. A claim that cannot be pointed at an evidence line does not advance to a finding |
| Finding | What the evidence means, graded against the mechanism's purpose and against Microsoft's boundary definition where severity is claimed | The finding names the layer that failed — descriptor, token, policy, mitigation, isolation or boot — and states the starting position the proof began from, because the same end state is a vulnerability from a standard user and a hardening note from an administrator |
| Path | The concrete route from the observed state to its consequence, and the concrete change that closes it | The path names the object, policy or setting to change, its owner (binary, system policy, Group Policy, MDM, firmware), and the retest that will prove the change. "Enable the feature" without the owner and the retest is not a path |

Worked format example (illustrative, lab values):

| Part | Example |
|---|---|
| Evidence | On the test host (recorded build, TPM 2.0, UEFI), the system information output lists memory integrity among configured security services but not among running services; the incompatible-driver list names one storage driver by file name and version. LSASS is shown by process inspection as running protected. Credential Guard is listed as running. |
| Finding | HVCI is configured but not running because of a single incompatible driver; kernel code integrity therefore rests on ordinary driver-signature enforcement alone. LSA protection and Credential Guard are enforced as configured. Severity is graded as a hardening gap, not a boundary vulnerability, because no unprivileged crossing was demonstrated. |
| Path | Replace or update the named storage driver to its HVCI-compatible version (owner: device management / driver provenance), reboot, and re-read the same system information output. Retest passes only when memory integrity appears among running services and the incompatible-driver list no longer names the driver. |

### The per-host mechanism state table

One row per mechanism, per host. The state column uses the controlled vocabulary below, so tables from different assessors and different engagements can be compared without translation.

| Mechanism | State vocabulary | Minimum evidence for the row |
|---|---|---|
| Access checks and descriptors | Reviewed-clean / weakness-found / not-reviewed | Descriptor listings for the in-scope objects and the test-object access results |
| Privileges | Within-baseline / excessive-found | Token dumps for representative identities joined against the privilege catalogue |
| Integrity and UIPI | As-designed / weakness-found | Live token reads for representative processes at each level in scope |
| Sessions and desktops | As-designed / exception-found | Session inventory and the UAC prompt-desktop policy |
| UAC | Level and secure-desktop state, stated verbatim | Policy export plus one observed prompt |
| AppContainer and sandboxes | Confined-verified / confined-claimed / unsandboxed | Live confined-process token plus test-content or test-process results |
| AppLocker | Enforced / audit / absent, per collection | Policy export, mode per collection, and test-artefact results |
| WDAC | Enforced-signed / enforced-unsigned / audit / absent | Active-policy listing, signature state, and test-artefact results with their events |
| CFG | Per-process: on / off / module-not-participating | Mitigation readout for each in-scope executable |
| CET / hardware-enforced stack protection | Running / hardware-absent / policy-off / module-incompatible | CPU support recorded separately from the per-process state |
| VBS platform | Running / not-running | System information or device-guard status output |
| HVCI / memory integrity | Running / configured-not-running / not-configured | Status output plus the incompatible-driver list where not running |
| Credential Guard | Running / configured-not-running / not-configured, plus lock state | Status output plus policy and lock evidence |
| LSA protection | Enforced-on-running-process / configured-not-running / absent | Process protection read on the running LSASS, not only the configuration value |
| Secure Boot | On / off / legacy-boot | Secure Boot query and boot mode |
| TPM and measured boot | Present-ready with version / present-not-ready / absent; measurements collected or not | TPM status output and the presence of boot measurement data |
| Driver posture | DSE-on with blocklist / DSE-on without blocklist state / test-signing-on | Boot configuration read and blocklist policy state |

### Severity and grading rules

- Grade boundary crossings with the boundary section, starting-position first. The same technique is reported differently from a standard user, from an administrator in admin-approval mode, and from SYSTEM, and the report says which.
- A configured-but-not-running control is a finding about the gap between intention and effect. It is never reported as a bypass of that control, because there was nothing running to bypass.
- An audit-mode policy that allows a test artefact is a finding about mode. It is never reported as a policy bypass.
- A by-design allowance used as designed — a path rule over a writable directory, a managed installer trusted too broadly — is a policy-design finding. Its severity follows who can use the allowance and what context they reach through it.
- Population changes severity. One workstation with a missing control is a row; the same row on every host where administrators log on interactively is an estate finding, and the report promotes it explicitly rather than repeating the row.

### Evidence handling

- Test identities and test artefacts only. A mitigation gap is proven by configuration evidence and a controlled test process; real users' credentials, real users' files and production policy are never the proof.
- Every state change made during testing is logged with its before and after values, and the revert is evidenced with the same tool that evidenced the change.
- Reboot-dependent claims carry pre- and post-reboot evidence. A single post-configuration read, without the reboot, supports only the word "configured".
- Raw tool output is retained with the engagement record. Summaries in the report are derived from it and can be traced back to it line by line.

## Defence notes

Defence in this domain is the discipline of making each layer true, in its running state, on the hosts where the sessions it protects actually occur. The notes below are ordered by the order in which a defender should verify them, which is boot first and content last: a layer built on an unmeasured boot inherits the boot's uncertainty.

- Start at the boot chain. Secure Boot on, revocation database kept current, test-signing and kernel debug off, TPM present and ready, and disk encryption bound to the measured state with a protector appropriate to the host's physical model. Every control above this layer assumes the kernel that loaded was the kernel that was signed.
- Keep drivers boring. Remediate the named incompatible driver rather than disabling memory integrity around it; enforce the vulnerable-driver blocklist; and treat any request to load an unusual signed driver as a code-integrity decision, not an IT convenience.
- Run VBS where the hardware allows it, and verify running, not configured. Credential Guard and HVCI are the two highest-leverage rows in the state table for credential-theft and kernel-tampering resistance respectively, and both fail silently into configured-but-not-running states that only a status read exposes.
- Pair Credential Guard with LSA protection, and pair both with tiering. Isolation protects the sessions that occur; tiering reduces which privileged sessions occur on lower-trust hosts at all. Neither half substitutes for the other.
- Inventory LSA plug-ins as code, because that is what they are. Every authentication package and password filter inside LSASS should be signed, current and owned; an unknown plug-in is a finding before it is anything else.
- Make standard-user operation the default and UAC the backstop, not the reverse. The strictest usable UAC level, prompts on the secure desktop, and administrators working daily from standard contexts reduce the population of full tokens available to be abused.
- Prefer WDAC in signed, enforced form for device-wide code control, and use AppLocker where per-user rules are genuinely the requirement — with the DLL collection enabled, no allowances over user-writable paths, and audit mode treated as a migration step with an end date, never a destination.
- Build with the mitigations and then verify them per process. CFG at build time, CET-compatible modules on CET hardware, and exploit-protection settings reviewed per program rather than assumed from system defaults. One incompatible module quietly relaxing a process is the normal failure mode, and only a per-process readout finds it.
- Treat descriptors as a standing review, not a one-time hardening task. Service descriptors, binary paths, task definitions, pipe descriptors and the defaults objects are born with decide who can reach privileged code tomorrow; installers and updates change them continuously.
- Hold privileges to the catalogue. Debug, driver-load, token-creation, backup and restore privileges are each effectively a route to host control; their holder population should be small, named and reviewed, and service accounts should hold only what their function demonstrably needs.
- Keep sandboxes on and site isolation enabled, and review broker interfaces when the sandboxed application is custom. For in-house content-processing software, the broker is the product's real security boundary and deserves the same review rigour as a network-facing API.
- Consume the telemetry the mechanisms already emit. Code-integrity events, LSASS access attempts, boot measurement changes and policy-change events are high-fidelity precisely because the underlying actions are rare in a healthy estate; a detection gap is closed by configuring the SACL, the forwarding or the tool, and is reported until it is.
- Re-measure after change. Firmware updates, driver updates, feature updates and policy changes all move rows in the state table. The table is a living record with a date, not a certificate issued once.

## Common mistakes

| Mistake | Why it is wrong | The correct move |
|---|---|---|
| Reporting a feature as enabled from its settings page | Several controls in this file have configured, configured-but-not-running and running states with different security meanings | Read the running state with the status tooling and report the exact state word |
| Calling UAC a security boundary | Microsoft does not service UAC as a boundary; findings built on that premise are graded wrongly in both directions | Report administrator filtered-to-full issues as hardening and visibility findings, and reserve escalation severity for real privilege crossings |
| Treating an audit-mode log entry as a block | AppLocker, WDAC and related controls can log a violation while allowing the code to run | Test with an artefact and report behaviour: ran or blocked, with the event as corroboration |
| Confusing a null DACL with an empty DACL | They mean opposite things — everyone full access versus no one any access — so the confusion inverts the finding | State which form was observed, quoted from the descriptor listing |
| Claiming a Low-integrity process "cannot access anything" | Integrity is primarily a write-up control layered over the DACL check; read behaviour depends on the descriptor and object policy | Name the specific object, label and ACE that allowed or denied the tested access |
| Assuming Credential Guard protects all credentials | Its scope is defined and bounded; directory extraction, phishing, uncovered account types and a user's own session context remain outside it | State the protected class precisely and assess the other credential paths separately |
| Treating LSA protection and Credential Guard as interchangeable | One hardens a process; the other removes secrets from that process's world. Each can be present without the other | Measure and report both rows independently |
| Reading LSASS protection from the registry value alone | The configuration value is intent; the running process's protection level is effect, and the two can differ across a pending reboot | Verify protection on the running process and record reboot state |
| Grading an administrator-to-kernel path as privilege escalation | An administrator is already fully trusted on the host; no boundary is crossed | Start escalation claims from a non-administrator position, or grade the underlying configuration issue on its own terms |
| Assuming signed means safe for drivers | Properly signed but vulnerable drivers are a documented kernel-access class; signature checks alone do not address it | Check blocklist enforcement and driver provenance alongside signature validity |
| Reporting "BitLocker on" as a boot-chain finding | The protector type decides the guarantee; TPM-only and TPM+PIN are different physical models | Record protector type, Secure Boot state and recovery-key escrow with the encryption state |
| Inferring sandbox confinement from a process name | Applications can fall back to unsandboxed operation, and renderer models differ by build and configuration | Read the confined process's live token and test with content or a test process at that level |
| Blaming an inherited ACE on the child object | Inheritance flows from parents, and a protected-DACL flag changes the flow entirely | Check the control flags and the parent descriptor before assigning the fix |
| Treating two same-user, same-level processes as separated by a boundary | The boundary model does not separate them; interference between them is generally outside the serviced criteria | Grade same-user claims precisely against the servicing criteria and cite the configuration relied on |
| Skipping the reboot in verification | Several protections do not exist until the boot after they are configured, and some locks only engage then | Reboot where the scope permits and capture pre- and post-reboot state with the same tool |
| Copying a mitigation list from a product page as a result | A feature list is a claim about a product, not a measurement of a host | Produce the per-host state table from live reads; the product page belongs in references, not evidence |

## Deep dive: kernel architecture and executive components

The survey material elsewhere in this file treats individual mechanisms —
tokens, integrity levels, control flow protections, virtualization-based
security — as features. This section treats the substrate underneath them:
how the Windows kernel is layered, which executive component owns which
responsibility, and the execution rules (IRQL, DPC, APC, interrupt and
timer handling, stacks and thread states) that every other mechanism must
obey. A driver bug, a rootkit technique, or a mitigation bypass almost
always reduces, at the bottom, to a violation or an exploitation of one of
the rules described here. Understanding the rules is therefore not academic
background; it is the diagnostic lens for the rest of Windows internals.

Two cautions frame everything that follows. First, most of the structures
named here (`EPROCESS`, `ETHREAD`/`KTHREAD`, `KPRCB`, `KTIMER`, and their
peers) are opaque and version-dependent. Their field layouts change between
releases, are not a programming contract, and should never be hard-coded by
production code. They are named because debuggers, forensic tools, and the
Windows Internals literature use them to explain behaviour, and because
recognising the structure in a dump is often the fastest route to
understanding a crash. Second, the documented programming contract is the
set of `Ke*`, `Ex*`, `Mm*`, `Io*`, `Ob*`, `Ps*`, `Se*`, `Cc*`, and `Po*`
routines in the Windows Driver Kit (WDK) headers. Where this section names
a routine, that routine is part of the documented or long-stable kernel
interface. Where exact field-level detail would be version-specific
guesswork, the description stays structural on purpose.

### Layering: HAL, kernel, executive, and ntoskrnl

Windows separates hardware variation, core scheduling and synchronisation,
and operating-system policy into three cooperating layers that ship, on
most installations, inside a small number of binary images.

| Layer | Image (typical) | Owns | Does not own |
|---|---|---|---|
| Hardware Abstraction Layer (HAL) | `hal.dll` (largely merged into the kernel image on modern x64 builds) | Interrupt controller programming, APIC and timer device details, DMA adapter quirks, firmware interfaces, low-level bus specifics | Scheduling policy, object model, security |
| Kernel (microkernel-like core) | Inside `ntoskrnl.exe` | Thread scheduling, dispatcher objects, IRQL management, trap and interrupt dispatch scaffolding, DPC and APC mechanics, low-level synchronisation primitives | File systems, object namespace policy, security |
| Executive | Inside `ntoskrnl.exe` | Object Manager, Memory Manager, Process/Thread Manager, Security Reference Monitor, I/O Manager, Configuration Manager, Cache Manager, Plug and Play, Power Manager, and executive support services | Device-specific logic (that lives in drivers), Win32 semantics (that lives in user-mode subsystems and `win32k`) |

The distinction between "kernel" and "executive" is architectural, not a
file boundary. Both live in `ntoskrnl.exe` (in its variants such as the
multiprocessor build historically selected at install time), together with
the executive support library and the runtime library. Code in the
executive calls down into kernel primitives for scheduling and
synchronisation; kernel code does not call up into executive policy. That
one-way dependency is what keeps the scheduler small and auditable while
allowing the executive above it to be comparatively large and feature-rich.

Several adjacent images complete the picture and are frequently confused
with the kernel proper:

- `ntoskrnl.exe` — the kernel and executive combined. The debugger symbol
  module is `nt`. Almost every `Ke*`, `Ex*`, `Mm*`, `Io*`, `Ob*`, `Ps*`,
  `Se*`, `Cc*`, `Cm*`, and `Po*` export discussed here comes from this image.
- `hal.dll` — historically a separate load-time selection matched to the
  motherboard and interrupt architecture. On modern x64 systems much of the
  classic HAL surface has been folded into the kernel and into ACPI-driven
  code paths, but the abstraction role remains: the kernel does not program
  a local APIC or an IOAPIC by hand-waving; it goes through HAL services.
- `win32k.sys` (and its split successors `win32kbase.sys` and
  `win32kfull.sys`) — the kernel-mode side of the Windows subsystem: window
  station and desktop objects, GDI, and user-mode callback machinery. It is
  a large body of kernel-mode code, but it is not part of the executive
  component map below, and its historical attack surface is precisely why
  Microsoft has progressively moved parts of it and hardened its system
  call surface.
- `kdcom.dll` / transport-specific kernel debugger DLLs, boot drivers, and
  the boot loader (`winload.efi`) — involved before and alongside the
  kernel during boot, then largely out of the steady-state picture.

#### What the HAL actually hides

The HAL's job is to make the sentence "raise IRQL, mask this interrupt
vector, and acknowledge the interrupt" mean the same thing to kernel code
regardless of whether the machine uses a legacy PIC, a single IOAPIC, or a
modern MSI/MSI-X capable interrupt topology. Concretely, it abstracts:

- Interrupt controller programming and interrupt vector mapping.
- The system clock and high-resolution counter devices used early in boot,
  before the full timer infrastructure is running.
- DMA coherency and adapter mapping details on platforms where they differ.
- Machine check, NMI, and firmware handoff quirks.
- ACPI table parsing support and firmware runtime service access patterns.

The practical consequence for analysis: two machines running the same
`ntoskrnl.exe` build can still take measurably different low-level paths
for interrupt acknowledgement and timer programming. When a problem
reproduces on one hardware family and not another, the HAL/firmware seam
is a legitimate suspect, not an excuse.

#### What the kernel core owns

The kernel core (sometimes called the microkernel layer in the literature,
although Windows is not a microkernel in the Mach sense — executive
services share its address space and privilege level) provides:

- The thread scheduler and dispatcher database (ready queues, priorities,
  affinity, quantum accounting).
- Dispatcher objects: the common header and wait machinery behind events,
  mutexes (kernel mutants), semaphores, timers, queues, and threads and
  processes themselves as waitable objects.
- Trap handling scaffolding: the code paths entered on interrupts,
  exceptions, and system service calls, which then dispatch to the
  responsible handler.
- DPC and APC queueing and delivery mechanics (the policy of *when* to use
  them belongs to callers; the mechanics of queueing belong here).
- IRQL raising and lowering primitives and per-processor control state,
  anchored in the `KPRCB` (kernel processor control block), the
  per-processor structure that holds scheduling, DPC, timer, cache, and
  accounting state for one logical processor.
- Low-level synchronisation: spinlocks, queued spinlocks, push locks'
  lowest layer, and interlocked operations as building blocks.

Everything in the executive is a client of these primitives. When the
Memory Manager needs to wait for a page-in, it waits on a dispatcher
object. When the I/O Manager needs to defer work out of an interrupt
handler, it queues a DPC using kernel mechanics. The layering is visible
in crash dumps: the bottom frames of a kernel stack are almost always
kernel-core dispatch or wait code, with executive and driver frames above.

### Kernel mode, user mode, and the transition surfaces

Windows on x64 and ARM64 uses two of the processor's privilege levels in
steady state: ring 0 (kernel mode) and ring 3 (user mode). The separation
is enforced by the Memory Manager through page-table permissions
(supervisor vs. user pages) and by the processor's rules for privileged
instructions. Kernel-mode code can access all of system space and, subject
to mitigations discussed elsewhere in this file, execute with full
privilege. User-mode code can access only its own process's user address
space and must ask the kernel for everything else.

There are exactly three architecturally distinct ways execution crosses
from user mode into the kernel, plus callbacks in the reverse direction.
Keeping them distinct matters because each has a different validation
burden and a different historical vulnerability pattern.

| Surface | Trigger | Entry concept | Typical payload |
|---|---|---|---|
| System service call | User code executes the architecture's system-call instruction (`syscall` on x64, `svc` on ARM64) via `ntdll` stubs | Kernel system service dispatcher indexes the System Service Descriptor Table (SSDT) | Native system services (`Nt*`/`Zw*`), and, on the shadow table, Win32k services (`win32k` system calls) |
| Interrupt | Hardware device, timer, or inter-processor interrupt asserts | IDT vector dispatches to a trap handler and then to the registered ISR chain | Device attention, clock tick, IPI work (scheduling, TLB shootdown, freeze) |
| Exception / fault | Page fault, access violation, divide error, breakpoint, and other synchronous processor exceptions | Trap handler classifies the fault and dispatches to the Memory Manager, exception dispatcher, or debugger path | Demand paging, copy-on-write, structured exception handling, bugcheck initiation for unrecoverable kernel faults |
| Kernel-to-user callback (reverse) | Kernel component (notably Win32k, and certain executive paths) calls back into user mode | Pre-arranged callback stubs in the calling process | Window message delivery patterns, user-mode APC delivery, image-load and other user-mode hook patterns where designed |

Points that are routinely misunderstood:

- A system service call is not a function call. The user-mode stub in
  `ntdll.dll` loads a service number into the architecturally defined
  register, places arguments according to the system-call ABI, and executes
  the transition instruction. The kernel dispatcher validates the service
  number against the table bounds, locates the service routine, and —
  critically — must treat every pointer and length supplied from user mode
  as hostile until probed and captured. The `PreviousMode` recorded on the
  thread (`UserMode` vs. `KernelMode`) drives how strictly that validation
  is applied, which is why kernel-mode callers using the `Zw*` form (which
  sets `PreviousMode` to `UserMode` semantics for the call) get the safe
  behaviour, while the `Nt*` form invoked from kernel mode trusts its
  caller. Confusing the two forms is a classic driver vulnerability class.
- Kernel-mode drivers do not use the SSDT to call each other. They call
  exported routines directly, use IRPs, or use documented callback and
  filter interfaces. The SSDT is the user-to-kernel gate, not an internal
  kernel API directory. (Historical rootkits patched the SSDT precisely
  because it is the gate; PatchGuard/Kernel Patch Protection, covered
  elsewhere, exists in large part to make that tampering detectable.)
- Interrupts and exceptions enter the kernel asynchronously with respect
  to whatever thread happens to be running. The interrupted thread may be
  any thread, in any process, including the Idle thread. Kernel code
  therefore distinguishes carefully between *thread context* (work that
  belongs to a specific thread and may use its stack and wait) and
  *arbitrary thread context* (interrupt-time code that must not assume
  anything about the thread it borrowed). This distinction returns in the
  DPC and IRQL rules below.
- User-mode threads each have a paired kernel thread object and a kernel
  stack that exists only while the thread is in kernel mode. A thread
  blocked in a system call is still one thread; it has not spawned a
  second execution entity. Its user stack and kernel stack are two halves
  of one logical call history, which is why combined user+kernel stack
  walks in the debugger require both halves to be interpreted together.

### The executive component map

The executive is best learned as a map of ownership. Each component owns a
data domain, a set of routines with a recognisable prefix, and a set of
invariants that other components rely on but do not re-implement.

| Component | Prefix families | Owns (one line) |
|---|---|---|
| Object Manager | `Ob*` | The unified object namespace, handles, object lifetime and access validation plumbing |
| Memory Manager | `Mm*`, much of `Mi*` (internal) | Virtual and physical memory, paging, working sets, page files, memory-mapped files |
| Process/Thread Manager | `Ps*`, much of `Psp*` (internal) | Process and thread objects, creation and teardown, job objects, thread scheduling policy inputs |
| Security Reference Monitor | `Se*`, `Sep*` (internal) | Tokens, ACL evaluation, privilege checks, audit generation — the reference monitor for access decisions |
| I/O Manager | `Io*`, `Iop*` (internal) | IRPs, driver and device object layering, I/O completion, driver loading coordination |
| Configuration Manager | `Cm*` | The registry: hives, keys, values, and their durability and notification machinery |
| Cache Manager | `Cc*` | Unified file data caching, mapped views for file data, lazy writer and read-ahead |
| Plug and Play Manager | `Pp*` / `Pnp*` (internal families) | Device enumeration, driver assignment, device state transitions, removal relations |
| Power Manager | `Po*`, `Pop*` (internal) | System and device power states, power IRPs, idle and sleep transitions, power policy |
| Executive support | `Ex*` | Pools, lookaside lists, push locks, worker threads, handle tables' low-level support, fast mutexes, rundown protection, and assorted runtime services |

No component is an island. A single `CreateFile` call touches the Object
Manager (name resolution), the Security Reference Monitor (access check),
the I/O Manager (IRP creation and dispatch), a file system driver, the
Cache Manager (if the file is cached), and the Memory Manager (if the file
is mapped). The sections below take each component in turn and state what
it owns, what it deliberately does not own, and the routines and structures
an analyst will actually meet.

### Object Manager

The Object Manager (`Ob*`) is the executive's naming, lifetime, and handle
authority. Its central design decision — unusual when NT was designed and
now taken for granted — is that *everything* the executive exposes is an
object with a common header, a type, a security descriptor, a reference
count, and optionally a name in a single hierarchical namespace.

What it owns:

- **The object namespace.** The `\` rooted tree visible in tools such as
  WinObj: directories such as `\Device`, `\GLOBAL??` (the per-session DOS
  device namespace), `\Sessions`, `\ObjectTypes`, `\Registry` (bridged to
  the Configuration Manager), and `\BaseNamedObjects`. Name resolution
  (`ObReferenceObjectByHandle`, `ObReferenceObjectByName`, and the parse
  procedure mechanism that lets a component extend resolution into its own
  domain, as the I/O Manager does for file paths) walks this tree.
- **Object types and their procedures.** Each type (Process, Thread, File,
  Key, Event, Mutant, Semaphore, Timer, Section, Token, Job, Device, and
  many more) registers an `OBJECT_TYPE` with procedures for parse, close,
  delete, security query/set, and okay-to-close semantics. Uniformity of
  lifetime rules comes from the header; diversity of behaviour comes from
  these procedures.
- **Handles and handle tables.** A handle is a per-process (or system)
  index into a handle table entry that holds a pointer to the object, the
  granted access mask, and attributes such as inherit and close-on-exec
  equivalents (`OBJ_INHERIT`, protect-from-close). Handles are the
  user-mode currency of objects: user code never receives a kernel pointer,
  only a handle whose validity the Object Manager checks on every use.
  The kernel itself uses direct object pointers with explicit reference
  counting once an object has been referenced from a handle.
- **Reference counting and lifetime.** Every object carries a pointer
  reference count and a handle count. Creation, `ObReferenceObject*`,
  `ObDereferenceObject`, handle duplication, and handle close adjust these
  counts under strict rules. When both reach zero the type's delete
  procedure runs and the body is freed. The overwhelming majority of
  kernel use-after-free and double-free bugs are, in these terms, reference
  counting errors.
- **Access validation plumbing.** When an object is opened, the Object
  Manager performs the generic part of the access check: it takes the
  caller's token, the object's security descriptor, and the requested
  access mask, and calls into the Security Reference Monitor
  (`SeAccessCheck` and relatives) to decide. Type-specific checks layer on
  top through the type's security procedure.

What it does not own: the *meaning* of any object's body (a File object's
contents belong to the I/O and Cache Managers and the file system), the
access policy itself (that is the SRM's evaluation of a security
descriptor authored elsewhere), or scheduling of any kind.

Analyst anchors: `ObCreateObject` / `ObInsertObject` on the creation path;
`ObReferenceObjectByHandle` as the safe way to turn an untrusted handle
into a validated, referenced pointer with an expected-type check;
`ObDereferenceObject` as the mandatory release; and the debugger's
`!handle`, `!object`, and `!process 0 0` extensions as the read-side view
of this component's state.

### Memory Manager

The Memory Manager (`Mm*`, with a large internal `Mi*` implementation) is
the largest and most intricate executive component. It owns the contract
that every other component programs against: what an address means, when
it is valid, and what happens when it is not.

What it owns:

- **Virtual address space construction.** Per-process page tables (with the
  system space shared across processes), virtual address descriptors
  (VADs) recording each region's commitment, protection, and backing, and
  the section object abstraction that lets the same physical pages be
  mapped as an image, a data file, a page-file-backed shared region, or a
  device mapping.
- **Physical page management.** The page frame number (PFN) database — one
  entry per physical page describing its state (active/valid, standby,
  modified, modified-no-write, free, zeroed, bad, transition) — and the
  page lists that the working set manager, standby list repurposing, and
  zero-page thread draw from. Page colouring, NUMA node awareness, and
  large-page promotion all live here.
- **Demand paging and fault handling.** The page fault handler
  (`MmAccessFault` and its helpers) resolves demand-zero, transition,
  page-file, mapped-file, copy-on-write, and guard-page faults, or
  converts an invalid access into an exception for user mode or a bugcheck
  in kernel mode. Working set trimming, page-out via the modified page
  writer, and page-in clustering are policy layered on this mechanism.
- **Pool allocation substrate.** Nonpaged and paged pool (allocated through
  the executive's `ExAllocatePool2` family, which the Memory Manager backs
  with page supply) — see the IRQL section for the access rules that make
  the paged/nonpaged distinction a correctness issue, not a performance
  preference.
- **Address translation services for drivers.** MDLs (memory descriptor
  lists) describing locked pages for DMA and I/O, `MmProbeAndLockPages` /
  `MmUnlockPages`, contiguous allocation (`MmAllocateContiguousMemory`),
  and mapping of physical/device memory into system space
  (`MmMapIoSpace` family). Probing and locking is the Memory Manager's
  enforcement point for the rule that a user buffer must be validated and
  pinned before a driver touches it at raised IRQL or from another
  thread's context.
- **Memory policy and accounting.** Commit charge, page file sizing,
  memory notifications and priorities, memory combining, compression of
  standby/modified content into the memory compression store on modern
  builds, and the low-memory notification events that subsystems consume.

What it does not own: file data caching policy (Cache Manager, built on
sections), the bytes of any file (file systems), or the decision of which
process should run (scheduler — although memory priority and working set
state feed scheduling inputs such as page-in waits).

Analyst anchors: `!vad`, `!pfn`, `!memusage`, `!pool`, and `!pte` in the
debugger; `MmProbeAndLockPages` misuse and missing MDL cleanup as a
recurring driver bug pattern; and the rule of thumb that any kernel
address validity question is a Memory Manager question, answerable only
with the owning process context in mind for user-space addresses.

### Process and Thread Manager

The Process/Thread Manager (`Ps*`) owns the objects that execute code and
the address spaces they execute in. It is deliberately split from the
kernel-core scheduler: this component owns *policy and lifetime*
(creation, termination, jobs, quotas, image loading coordination), while
the kernel core owns *dispatching* (which ready thread runs next).

What it owns:

- **Process objects (`EPROCESS`).** The executive process block wraps the
  kernel process block (`KPROCESS`: page table root, thread list anchor,
  scheduling base), the handle table, the VAD root, the token pointer, the
  image name, job membership, quota block, and exit state. Processes are
  containers: of an address space, a handle namespace, a security context,
  and a set of threads. A process with no threads is a process in the act
  of dying.
- **Thread objects (`ETHREAD` wrapping `KTHREAD`).** The kernel thread
  block holds scheduling state, kernel stack pointers, APC queues, wait
  blocks, IRQL bookkeeping, and trap frame storage; the executive layer
  adds the owning process, the client ID (process ID + thread ID), the
  token/impersonation state, and termination plumbing.
- **Creation and teardown.** `PsCreateSystemThread` for kernel system
  threads; the user-thread path through process creation
  (`NtCreateUserProcess` at the service layer) with image section mapping,
  process parameters, and subsystem notification. Teardown is a carefully
  ordered rundown: thread exit, handle table destruction, VAD teardown,
  object rundown, and final dereference — the ordering is why "process
  exit" bugs tend to be lifetime bugs in disguise.
- **Notify routines and callbacks (policy hooks).** Process and thread
  creation/termination notify routines (`PsSetCreateProcessNotifyRoutineEx`,
  `PsSetCreateThreadNotifyRoutine`) and image-load notify routines
  (`PsSetLoadImageNotifyRoutine`) are the executive's sanctioned
  observation points, heavily used by security products. Their rules
  (IRQL, what may be blocked, what must not be waited on) are part of this
  component's contract.
- **Job objects.** Resource governance containers (CPU, memory, handle and
  UI limits, kill-on-close) that group processes. Jobs are Object Manager
  objects with Process Manager semantics.
- **System thread infrastructure.** The ability for the kernel and drivers
  to own threads in the System process — the subject of its own section
  below, because so much deferred kernel work depends on it.

What it does not own: the executable format (image loading leans on the
Memory Manager's section machinery and the loader's data structures), the
Win32 process model (subsystem policy in user mode), or the scheduler's
ready-queue decisions.

### Security Reference Monitor

The Security Reference Monitor (SRM, `Se*`) is the executive component that
answers one question, uniformly, for the whole system: *may this security
principal perform this operation on this object?* It is the Windows
realisation of the classic reference monitor concept: tamperproof (it runs
in kernel mode), always invoked (access checks funnel through it), and
small enough to be verifiable relative to the rest of the system.

What it owns:

- **Security identifiers and tokens (evaluation side).** The survey section
  covers token contents; the SRM owns their *use*: `SeAccessCheck`,
  `SePrivilegeCheck`, `SeSinglePrivilegeCheck`, impersonation capture and
  validation (`SeCaptureSubjectContext`, `SeLockSubjectContext`), and the
  fast, cached access evaluation paths used on hot object-open routes.
- **ACL evaluation.** Discretionary ACL walking (allow/deny ordering,
  inheritance already materialised into the descriptor), mandatory label
  evaluation inputs, and the central access policy (CAP) claims evaluation
  hooks where configured. The SRM evaluates; it does not author security
  descriptors — owners and administrators do, through the Object Manager's
  security procedures and user-mode policy tools.
- **Privilege semantics.** The meaning of each `Se*Privilege` value:
  which check a sensitive operation must perform, and the difference
  between *holding* a privilege, *enabling* it in the token, and *passing*
  a privilege check. A large fraction of privilege-escalation write-ups
  reduce to a component that forgot the third step.
- **Audit generation.** The decision points that emit security audit events
  (object access auditing driven by SACLs, privilege use auditing) and
  hand them to the Local Security Authority in user mode for logging.
  The kernel generates; the LSA persists.
- **Impersonation plumbing.** Thread-token assignment and reversion
  semantics that let a server thread act as its client for exactly the
  duration of the client's request, with the Object Manager and I/O
  Manager relying on the SRM's guarantees when they perform checks "as"
  that thread.

What it does not own: authentication (the LSA and authentication packages
in user mode verify credentials and build tokens at logon), account
databases (SAM/Active Directory), or the user-mode policy editors. The
kernel SRM trusts a token because a trusted user-mode authority built it
and a trusted path attached it to a process; protecting that path is a
system-wide property, not an SRM-internal one.

### I/O Manager

The I/O Manager (`Io*`) owns the contract between requesters (ultimately,
user threads and kernel clients) and the layered driver stack that
services them. Its central abstraction, the I/O Request Packet (IRP), is
the most consequential data structure in driver programming.

What it owns:

- **Device and driver objects.** `DEVICE_OBJECT` (a device instance, its
  stack location chain, its flags and characteristics, its attached
  device in a stack) and `DRIVER_OBJECT` (a loaded driver's dispatch table
  of major function entry points, its `DriverEntry` and unload routine,
  and its device list). Loading, initialisation ordering, and unload
  coordination are I/O Manager responsibilities working with the loader.
- **The IRP lifecycle.** Allocation (`IoAllocateIrp`), initialisation,
  dispatch down a device stack (each driver in the stack receives the IRP
  with its own I/O stack location), optional completion routines
  (`IoSetCompletionRoutine`), upward completion (`IoCompleteRequest`),
  and the associated MDL, buffer method (buffered, direct, neither), and
  cancel routine (`IoSetCancelRoutine`) discipline. The four buffering
  methods and their security implications are an I/O Manager contract:
  buffered I/O copies through a system buffer the manager owns; direct
  I/O locks pages behind an MDL; "neither" hands the raw user pointer to
  the driver and transfers *all* probing responsibility with it — the
  historical source of a disproportionate share of driver vulnerabilities.
- **File objects.** The `FILE_OBJECT` bridging Object Manager handles and
  I/O Manager requests: it records the file name, current byte offset,
  sharing state, and the device it belongs to, and it is the context in
  which create/cleanup/close semantics (three distinct operations, in
  that order, with different guarantees) are defined.
- **I/O completion machinery.** Synchronous vs. asynchronous I/O semantics,
  I/O completion ports at the kernel substrate level (the user-mode API
  is a subsystem veneer over executive completion queues), APC-based
  completion delivery to the requesting thread, and the thread-agnostic
  completion paths used when the requester cannot be assumed present.
- **Plug and Play and power IRP routing (transport side).** The PnP and
  Power Managers own policy; the I/O Manager owns the `IRP_MN_*` /
  `IRP_MJ_POWER` dispatch plumbing that carries their state machines
  through driver stacks in the required order (down for power-up
  sequencing in one direction, completion-side for the reverse).
- **Driver verifier integration points and I/O timers/counters** used for
  diagnostics, plus the executive work-queue interfaces
  (`IoAllocateWorkItem`, `IoQueueWorkItem`) that give drivers a sanctioned
  route to PASSIVE_LEVEL system worker threads.

What it does not own: any device protocol (bus and function drivers do),
file system semantics (file system drivers do, above the I/O Manager's
storage stack interface), or caching policy (Cache Manager).

Analyst anchors: `!irp`, `!devstack`, `!drvobj`, and `!fileobj` in the
debugger; the invariant that an IRP is owned by exactly one component at a
time; and the completion rule that whoever completes an IRP must have
accounted for every stack location's completion routine — violations are
the second great family of driver crashes after reference-count errors.

### Configuration Manager

The Configuration Manager (`Cm*`) owns the registry — not as a file format,
but as a transactional, cached, securable namespace of keys and values
backed by hive files.

What it owns:

- **Hives and cells.** A hive is a persistent tree stored as a file of
  cells (allocated and free cell indexes in hive bins). In memory, volatile
  and stable storage are unified behind key control blocks (KCBs) that
  cache name and path information and anchor open key objects. The
  familiar roots (`HKEY_LOCAL_MACHINE`, `HKEY_USERS`, and their peers) are
  user-mode/subsystem views over kernel roots such as `\Registry\Machine`
  and `\Registry\User` in the object namespace.
- **Key objects and handles.** Opening a key produces an Object Manager
  object whose body the Configuration Manager manages; `ZwCreateKey`,
  `ZwOpenKey`, `ZwSetValueKey`, `ZwEnumerateKey`, and their peers are the
  kernel-side service surface, with the same `PreviousMode` discipline as
  every other service family.
- **Durability and recovery.** Hive logging and lazy flush (the registry's
  own flusher thread) that make a power loss survivable to a defined
  point, hive loading/unloading (the classic load/unload path used for
  offline hives and profile hives), and the differencing/overlay facilities
  used by application virtualisation technologies.
- **Change notification.** `ZwNotifyChangeKey` semantics and the kernel
  callback interface (`CmRegisterCallbackEx`) that lets trusted drivers
  observe and, in defined cases, veto registry operations — a heavily
  used security-product hook, with strict IRQL and re-entrancy rules
  (registry callbacks fire in the context of the operating thread and must
  not create registry deadlock cycles).
- **Security.** Keys carry security descriptors evaluated by the SRM
  through the key type's security procedure, exactly like other objects;
  the Configuration Manager owns the mapping from registry-specific access
  rights to that generic machinery.

What it does not own: policy content (Group Policy is a user-mode consumer
that writes values), user profiles (loaded by user-mode services through
this component's hive-load path), or the `.reg` file format (a user-mode
tool concern).

### Cache Manager

The Cache Manager (`Cc*`) owns the system's single, unified cache of file
data. Its design decision — cache file data once, in system virtual
address space, shared by both buffered I/O and memory-mapped access — is
what makes a byte read through `ReadFile` coherent with the same byte
mapped through a section.

What it owns:

- **System cache views.** File data is mapped in view slots in system
  space (view size and cache working set parameters have been tuned across
  releases, but the view-mapping architecture is constant). A private cache
  map per file object and a shared cache map per file stream record which
  views are active, dirty ranges, and valid lengths.
- **The cached I/O fast paths.** `CcCopyRead`, `CcCopyWrite`, and the MDL
  variants (`CcMdlRead`, `CcPrepareMdlWrite`) used by file systems to
  satisfy buffered I/O from cache, pinning pages (`CcPinRead`,
  `CcPreparePinWrite`, `CcUnpinData`) when a file system must modify data
  in place with logging guarantees.
- **Lazy writer and read-ahead.** The Cache Manager's system threads scan
  for dirty pages and flush them in the background (the lazy writer),
  honouring file system callbacks for ordering with metadata journalling;
  read-ahead logic prefetches sequential streams so that the common
  sequential-read pattern rarely waits on storage.
- **Interaction with the Memory Manager.** Cached file pages are Memory
  Manager pages in a section; the Cache Manager is a disciplined client
  that maps, pins, and flushes, while the Memory Manager owns the pages'
  ultimate residence and repurposing. Dirty-page throttling (balancing
  cache dirty data against available memory) is negotiated across this
  seam, and its failure mode — a system that stalls under write load — is
  a joint Cc/Mm behaviour, not a file system bug.

What it does not own: the file system's on-disk layout or journalling
(the file system calls Cc in the order its own consistency model
requires), application-level caching, or the standby-list repurposing
policy that may reuse cache pages under memory pressure.

### Plug and Play Manager

The Plug and Play (PnP) Manager owns device discovery and the device tree:
the system's answer, at every moment, to "what hardware exists, which
driver owns it, and in what state is it?"

What it owns:

- **Enumeration.** Bus drivers report child devices (PDOs — physical
  device objects); the PnP Manager creates device nodes (devnodes),
  matches hardware and compatible IDs against INF-derived driver
  selections (the user-mode PnP service and driver store do ranking and
  installation; the kernel manager owns the resulting binding), loads
  function and filter drivers (FDOs and filter device objects), and calls
  them through `IRP_MJ_PNP` state machine transitions.
- **Device state machine.** Start, stop, query-remove, remove, surprise
  removal, and eject transitions, with strict ordering across a device
  stack and across device *relations* (bus relations, removal relations,
  power relations, eject relations). The difference between an orderly
  remove (query succeeded, stack quiesced, IRPs completed or cancelled)
  and a surprise removal (device physically gone, all bets on outstanding
  I/O resolved by failure) is a PnP Manager contract every bus and storage
  driver lives by.
- **Resource arbitration.** Assignment of interrupt, I/O port, memory, and
  DMA resources among competing devices, including rebalancing when a new
  device cannot be satisfied from free resources.
- **Device interfaces and notifications.** The interface class registration
  (`IoRegisterDeviceInterface`) and arrival/removal notification machinery
  that lets drivers and, through user-mode services, applications react to
  hardware change.

What it does not own: driver installation policy and driver ranking UI
(user-mode PnP/Setup), bus protocols (bus drivers), or power policy
decisions (Power Manager — PnP and Power state machines interleave but
remain distinct, joined by the rule that a device must be in a working
PnP state before meaningful power transitions, and powered appropriately
before PnP start completes).

### Power Manager

The Power Manager (`Po*`) owns system and device power state: sleep,
hibernation, shutdown, and the per-device idle machinery that dominates
battery life on modern hardware.

What it owns:

- **System power states and transitions.** The S0 (working) through S5
  (soft off) model, with sleep states (S3, and Modern Standby's low-power
  idle as a distinct, screen-off S0 discipline on supporting hardware),
  hibernation file coordination with the Memory Manager and crash dump
  stack, and the ordered broadcast of `IRP_MJ_POWER` /
  `IRP_MN_SET_POWER` and `IRP_MN_QUERY_POWER` through every device stack.
- **Device power states.** D0 (fully on) through D3hot/D3cold, per-device
  power IRPs sequenced by the power relations in the device tree (a child
  cannot be powered before its parent bus), device idle detection and
  wake signalling (`PoRegisterDeviceForIdleDetection`,
  `PoRequestPowerIrp`, wake source accounting), and the runtime power
  management framework (PoFx, `PoFxRegisterDevice`) through which devices
  declare component-level (F-state) idle residency on Modern Standby
  systems.
- **Power policy and requests.** The kernel side of power schemes: timeout
  values delivered as policy, power requests and availability requests
  that veto sleep with auditable reasons (the kernel-side power request
  machinery; the user-mode `PowerCreateRequest` API is its visible
  counterpart), and thermal/processor power management coordination with
  the kernel scheduler (P-state/C-state selection inputs, processor power
  profiles via the PPM — processor power management — engine).

What it does not own: the user-visible power settings UI, battery fuel
gauge semantics (battery class drivers and user-mode services), or the
firmware's own platform power logic (ACPI methods execute under contracts
the Power Manager initiates but the platform defines).

### Executive support services

Underneath the named managers sits the executive support layer (`Ex*`),
uncelebrated and load-bearing. Four of its facilities appear in almost
every driver and every crash dump, so they belong on the map:

- **Pool allocation.** `ExAllocatePool2` (the current API; the older
  `ExAllocatePoolWithTag` family is deprecated and, on recent Windows
  versions, mapped onto the new semantics) allocates from paged or
  nonpaged pool with a caller tag for leak tracking. Pool is the kernel's
  heap: type-unsafe, IRQL-sensitive, and the subject of its own rules in
  the IRQL section below. Lookaside lists and slab-like caches
  (`ExInitializeLookasideListEx`, `NPagedLookasideList`/`PagedLookasideList`
  patterns) optimise fixed-size hot allocations.
- **Executive synchronisation.** Fast mutexes, push locks
  (`ExAcquirePushLockExclusiveEx` family), guarded mutexes, and rundown
  protection (`ExInitializeRundownProtection`, `ExAcquireRundownProtection`)
  — the building blocks components use when dispatcher objects would be
  too heavy or when the required IRQL forbids waiting. ERESOURCE
  (`ERESOURCE` structure, `ExAcquireResourceExclusiveLite` family) remains
  the file systems' reader/writer workhorse.
- **Worker threads and work items.** The executive work queues (critical,
  delayed, and hypercritical queues historically; the modern contract is
  expressed through `ExQueueWorkItem` and, for drivers, the I/O Manager's
  work items) provide guaranteed-available PASSIVE_LEVEL thread context
  for work that cannot run at raised IRQL or in arbitrary context. Their
  starvation behaviour under overload is a designed, observable property,
  not an accident.
- **Handle tables, atom tables' kernel substrate, callbacks, and timers'
  executive wrappers** — the miscellaneous substrate every manager consumes.

### The System process and system threads

Process ID 4, the System process, is not a user-mode process that happens
to be privileged. It has no user address space in the ordinary sense, no
image file loaded by a user-mode loader, and no token in the usual logon
sense. It is the home the kernel creates at initialisation for threads
that belong to the system itself rather than to any user session.

Properties that matter:

- **All system threads live here.** A thread created with
  `PsCreateSystemThread` without an explicit process handle is a thread of
  the System process. It runs only in kernel mode, on its own kernel
  stack, with the System process's page tables active for system space
  (which is global in any case) and with no meaningful user-mode context.
  It must terminate itself with `PsTerminateSystemThread`; it cannot be
  usefully terminated by poking it from elsewhere.
- **Named system threads carry the deferred workload of the executive.**
  The canonical set, recognisable in any thread listing (`!process 0 0`,
  Process Explorer's System thread view), includes:
  - The **zero page thread** (priority 0, runs only when nothing else
    can): zeroes free pages so demand-zero faults can be satisfied
    instantly. It is the lowest-priority useful work in the system.
  - The **balance set manager** and its **working set managers** (one per
    memory partition / session grouping as applicable): periodically trim
    and expand working sets, adjust standby and modified list targets,
    and drive memory policy that would be inappropriate on a fault path.
  - The **modified page writer** and **mapped page writer**: write dirty
    pages from the modified list to page file and mapped files
    respectively, converting modified pages to standby pages that can be
    repurposed.
  - The **lazy writer** and other Cache Manager threads (see Cache
    Manager above).
  - The **kernel debugger / bugcheck support threads** where applicable,
    and per-component threads owned by drivers (storage, network, and
    file system drivers routinely own one or more system threads for
    serialised work).
  - The **swapper / page-in threads** and, on modern builds, memory
    compression threads that move content between the compression store
    and physical pages.
- **The Idle process (ID 0) and Idle threads are a separate construct.**
  Each logical processor has an Idle thread, accounted to the Idle
  process, which runs when that processor has no ready work. Idle threads
  execute the idle loop: halt the processor (with the HAL/PPM selecting
  the idle state), process any DPC or timer work that appears, and absorb
  the processor's "free" time in accounting. Confusing Idle with System
  in a CPU accounting argument is a category error.
- **System threads obey the same scheduler and IRQL rules as all threads.**
  Their privilege is positional (they start in kernel mode and never
  leave it), not magical. A system thread that touches paged pool at
  DISPATCH_LEVEL corrupts the system exactly as reliably as a driver
  thread doing the same.

A minimal, real system-thread pattern (driver pseudocode in the documented
WDK style) shows the lifecycle contract:

```c
// Creation: returns a handle and, via ObReferenceObjectByHandle, a
// PETHREAD the creator keeps referenced until the thread signals exit.
PsCreateSystemThread(&threadHandle, THREAD_ALL_ACCESS, NULL,
                     NULL, NULL, WorkerRoutine, context);

// Inside WorkerRoutine, running at PASSIVE_LEVEL in System context:
while (!shutdownRequested) {
    KeWaitForSingleObject(&workEvent, Executive, KernelMode,
                          FALSE, NULL); // NULL timeout = wait indefinitely
    // ... do PASSIVE_LEVEL work: paged pool, waits, file I/O via Zw* ...
}
PsTerminateSystemThread(STATUS_SUCCESS);
```

The three details that make this pattern correct rather than merely
compilable are: the wait uses `KernelMode` (so a user-mode alert or APC
cannot perturb it), the routine runs at PASSIVE_LEVEL (so waiting and
paged memory are legal), and shutdown is *requested* and observed by the
thread itself (so stack and object lifetimes stay ordered).

### IRQL: the interrupt request level model in depth

IRQL — interrupt request level — is the single most important execution
rule in the Windows kernel. It is a per-processor value, recorded in the
`KPRCB` and manipulated through `KeRaiseIrql` / `KeLowerIrql` (and the
spinlock acquisition routines that raise IRQL as a side effect). It is
not a thread property, not a priority, and not a lock. It is a statement
about what the processor may be interrupted by *right now*, and, by
consequence, about what the running code may safely do.

#### The levels

On x64 (the ARM64 model is analogous, with its own device-level ranges),
the architecturally named levels are:

| IRQL | Value (x64) | Name | Who runs here |
|---|---|---|---|
| `PASSIVE_LEVEL` | 0 | Normal thread execution | Ordinary thread code, driver dispatch routines, system threads, almost all executive services |
| `APC_LEVEL` | 1 | APC delivery suppressed (special kernel APCs may still run) | Code inside a critical region or guarded region; file system code holding certain synchronisation; the Memory Manager's fault path segments |
| `DISPATCH_LEVEL` | 2 | Scheduler / DPC level | DPC routines, the scheduler itself, code holding a spinlock |
| Device IRQLs (`DIRQL`) | 3 and above, device-assigned range | Device interrupt levels | Interrupt service routines for a specific device |
| `PROFILE_LEVEL` | 27 | Profiling timer | Profiling interrupt handler |
| `CLOCK_LEVEL` | 28 | Clock interrupt | Clock ISR, tick accounting entry |
| `IPI_LEVEL` | 29 | Inter-processor interrupt | IPI handler (scheduling requests, TLB shootdown, freeze) |
| `POWER_LEVEL` | 30 | Power failure interrupt | Power failure handling (historical; rarely observed on modern hardware) |
| `HIGH_LEVEL` | 31 | Mask everything maskable | Bugcheck code, HAL machine-check paths; almost nothing else may run here by design |

Raising IRQL to level *N* masks interrupts at levels at or below *N* on
that processor (subject to the architecture's exact masking semantics)
and, at DISPATCH_LEVEL and above, disables thread scheduling on that
processor: the scheduler cannot preempt code running at or above
DISPATCH_LEVEL, because the scheduler itself runs at DISPATCH_LEVEL.
This is the mechanism behind both the power and the danger of raised
IRQL: code at DISPATCH_LEVEL owns its processor until it lowers IRQL,
so every cycle it spends is a cycle of added scheduling and DPC latency
for the whole machine.

#### What may and may not be done at each level

The rules are consequences of two facts: (1) the page fault handler and
the scheduler cannot run at DISPATCH_LEVEL or above, and (2) waiting
requires the scheduler. From those facts the entire table follows.

| Capability | PASSIVE (0) | APC (1) | DISPATCH (2) | DIRQL (3+) |
|---|---|---|---|---|
| Access paged pool / any pageable code or data | Yes | Yes (but see APC notes) | **No** | **No** |
| Access nonpaged pool | Yes | Yes | Yes | Yes (with restraint: allocation is not permitted at DIRQL in practice; preallocated resources only) |
| Wait on a dispatcher object (finite or infinite) | Yes | Generally no for waits that can block indefinitely in normal driver contract; short, well-defined waits only where documented | **No** | **No** |
| Cause a page fault safely | Yes | Yes | **No — bugcheck** (`IRQL_NOT_LESS_OR_EQUAL` family if a pageable address is touched) | **No** |
| Call arbitrary executive services | Yes | Restricted set | Small, documented set only | Minimal set only (essentially ISR-safe routines) |
| Be preempted by another thread on same CPU | Yes | Yes | No | No |
| Be interrupted by a device ISR | Yes | Yes | Yes, if ISR's DIRQL > current | Only by higher DIRQL |
| Queue a DPC | Yes | Yes | Yes | Yes (the normal ISR exit path) |
| Allocate pool memory | Paged or nonpaged | Paged or nonpaged, with care | Nonpaged only (`ExAllocatePool2` with nonpaged pool type) | Do not allocate; use preallocated resources |

Three elaborations prevent the table from being misread:

1. **APC_LEVEL is not "almost PASSIVE".** Code raises to APC_LEVEL (by
   entering a critical region with `KeEnterCriticalRegion`, acquiring a
   guarded mutex, or an explicit `KeRaiseIrql(APC_LEVEL, ...)`) to
   suppress normal APC delivery while holding state that an APC routine
   would disturb. Paged memory remains accessible because page faults can
   still be serviced — the fault handler's relevant paths are designed
   for it — but code at APC_LEVEL must not perform waits that depend on
   APC delivery (notably certain I/O completions) or it deadlocks against
   itself.
2. **Spinlocks imply DISPATCH_LEVEL.** Acquiring a spinlock with
   `KeAcquireSpinLock` raises IRQL to DISPATCH_LEVEL for the duration.
   Every paged-memory and waiting prohibition of DISPATCH_LEVEL therefore
   applies inside every spinlock region, whether the author remembered
   to think about IRQL or not. Interrupt spinlocks
   (`KeAcquireInterruptSpinLock`) raise to the device's DIRQL and carry
   the stricter contract. Queued spinlocks
   (`KeAcquireInStackQueuedSpinLock`) provide fairness and cache-locality
   on multiprocessor systems and are the preferred form for contended
   global locks.
3. **Lowering is as contractual as raising.** `KeLowerIrql` must restore
   exactly the value returned by the matching raise; lowering below the
   entry IRQL, or "helpfully" lowering to PASSIVE_LEVEL from a routine
   entered at APC_LEVEL, corrupts the caller's assumptions (APCs fire
   early, critical regions unbalance) and is caught by Driver Verifier's
   IRQL checking as reliably as raising violations. The save/restore
   idiom is not style; it is the contract:

```c
KIRQL oldIrql;
KeRaiseIrql(APC_LEVEL, &oldIrql);
// ... region with APC delivery suppressed ...
KeLowerIrql(oldIrql); // restore exactly; never hard-code PASSIVE_LEVEL
```

And the spinlock form, which is the same contract with the raise folded
into acquisition:

```c
KIRQL oldIrql;
KeAcquireSpinLock(&lock, &oldIrql);
// DISPATCH_LEVEL now: nonpaged data only, no waits, keep it short.
KeReleaseSpinLock(&lock, oldIrql);
```

#### Paged vs. nonpaged pool: the rule behind the rule

Pool comes in two residence classes because of the fault rule above:

- **Nonpaged pool** (`POOL_FLAG_NON_PAGED`, requested via
  `ExAllocatePool2(POOL_FLAGS, size, tag)`) is always resident. It may be
  touched at any IRQL. It is a scarce, system-wide resource; wasting it
  on data only ever touched at PASSIVE_LEVEL pressures every other
  component.
- **Paged pool** (`POOL_FLAG_PAGED`) may be evicted to the page file. It
  may be touched only below DISPATCH_LEVEL, and only in a thread context
  where a fault can be serviced. Code and data can also be pageable:
  driver sections marked pageable (via `#pragma alloc_text(PAGE, ...)`
  discipline and the `PAGE` segment conventions) obey the same rule,
  which is why Driver Verifier's " pageable code called at raised IRQL"
  checks exist.

The symmetric trap is **nonpaged assumptions about pageable inputs**: a
driver that receives a pointer to paged memory (a user buffer described
as "neither" I/O, a pageable structure from another driver) and touches
it while holding a spinlock has written a latent bugcheck that fires only
under memory pressure, when the page happens to be out. "It worked in
testing" carries no information for this bug class; the page was simply
resident during the test.

#### IRQL and multiprocessor reality

IRQL is per-processor. Two threads on two processors can be at different
IRQLs simultaneously, and a spinlock — not IRQL — is what serialises
their access to shared data. IRQL alone only serialises against code on
the *same* processor at equal or lower level (notably, it prevents a DPC
from interleaving with DISPATCH_LEVEL code on that processor). The
complete mental model for any shared datum is therefore a pair: *(which
lock, at which IRQL)*. Data documented as "protected by spinlock X" is
implicitly "touch only at DISPATCH_LEVEL while holding X"; data protected
by a push lock or ERESOURCE is implicitly PASSIVE/APC_LEVEL data. Bug
analyses that state only the lock and omit the IRQL, or vice versa, are
half-finished.

Driver Verifier deserves explicit mention here: its IRQL checking,
pool tracking, and deadlock detection options exist because the rules in
this section are mechanically checkable. A driver that has not survived
Verifier at its target IRQLs has not been tested in any sense the kernel
team would recognise.

### Deferred procedure calls (DPCs)

A DPC is a request to run a specific routine, with a specific context
pointer, on a specific processor, at DISPATCH_LEVEL, at some near-future
moment when that processor drops to DISPATCH_LEVEL. DPCs are the kernel's
universal deferral mechanism: they move work out of contexts that cannot
do it (interrupt handlers at DIRQL, timer expiry, scheduler paths) into
the lowest raised-IRQL context that still cannot wait but *can* call a
useful subset of the kernel.

#### Mechanics

- A `KDPC` object is initialised once with `KeInitializeDpc` (or
  `KeInitializeThreadedDpc` for the threaded variant below), supplying the
  deferred routine and context. The DPC object may be targeted at a
  specific processor with `KeSetTargetProcessorDpc`, given an importance
  (`KeSetImportanceDpc`: low, medium, medium-high, high) that influences
  its position in the per-processor queue and whether an immediate
  DISPATCH_LEVEL interrupt is requested on the target processor.
- Queueing is `KeInsertQueueDpc`. It returns FALSE if the DPC object is
  already queued — a DPC object represents at most one pending execution.
  This single-instance property is a design tool: repeated queue attempts
  from an ISR naturally coalesce into one pending run, and the routine
  must therefore be written to drain *all* work available when it runs,
  not exactly one unit.
- Each processor's `KPRCB` holds its DPC queue (the `KDPC_DATA` structures;
  modern kernels maintain separate queues for DPC types to reduce lock
  contention) and DPC accounting: queue depth, rate, and the DPC watchdog
  thresholds. When a processor's IRQL falls to DISPATCH_LEVEL and its
  queue is non-empty, the DPC interrupt/dispatch path drains the queue,
  running each routine at DISPATCH_LEVEL until the queue empties or the
  watchdog intervenes.
- Removal and draining: `KeRemoveQueueDpc` attempts to dequeue a pending
  DPC; `KeFlushQueuedDpcs` waits until all currently queued DPCs system-
  wide have run — callable only at or below APC_LEVEL for the obvious
  reason that it waits. Teardown code that frees a DPC's context without
  first guaranteeing the DPC cannot run (remove + flush discipline, or
  synchronisation with the routine itself) has written a use-after-free.

#### The DPC contract (rules)

1. **Runs at DISPATCH_LEVEL.** All DISPATCH_LEVEL prohibitions apply:
   nonpaged memory only, no waiting, no pageable code, no calls to
   routines documented as PASSIVE_LEVEL-only.
2. **Arbitrary thread context.** The DPC borrows whatever thread is
   running on its processor. It must not touch the current process's user
   address space, must not assume a process context at all (system-space
   addresses and explicitly referenced objects only), and must not use
   thread-local assumptions.
3. **Must be short and bounded.** DPC time is charged against the
   system's latency budget. The DPC watchdog (historically on the order
   of 100 ms of continuous DPC/ISR time on a processor, with per-DPC
   profiling thresholds far lower) exists to catch routines that violate
   this. Long work belongs in a work item or system thread: the DPC
   should record state, complete what must be completed at DISPATCH,
   and queue the rest downward.
4. **May complete IRPs and signal events** (both are DISPATCH-safe
   operations: `IoCompleteRequest` and `KeSetEvent` are callable at this
   level) — this is in fact the canonical ISR → DPC → completion flow.
5. **Reentrancy is real.** The same DPC routine can run concurrently on
   different processors (if targeted/queued per-processor instances
   exist) and will run again if re-queued while running (the object
   becomes queueable again once dequeued for execution). Shared state
   needs spinlock protection; per-processor state needs none beyond the
   DISPATCH_LEVEL guarantee on that processor.

#### Threaded DPCs

Threaded DPCs (`KeInitializeThreadedDpc`) run in a dedicated real-time-
attributed system thread at a priority above ordinary threads when the
processor is busy at DISPATCH_LEVEL for too long, converting pathological
DPC latency into schedulable thread time. They relax the latency problem,
not the IRQL contract: a threaded DPC routine still runs at
DISPATCH_LEVEL while it executes as a DPC, must obey the same memory and
waiting rules, and gains its benefit only in the specific overload
scenario it was designed for. They are a specialised tool (historically
used by multimedia-sensitive drivers), not a general upgrade.

#### Worked shape: ISR defers to DPC

```c
// ISR at DIRQL: acknowledge hardware, save volatile state, defer.
BOOLEAN Isr(PKINTERRUPT interrupt, PVOID context) {
    // Read device registers, clear interrupt source. DIRQL rules:
    // no allocation, no paged access, microseconds of work.
    CaptureHardwareState(context);
    KeInsertQueueDpc(&deviceContext->Dpc, NULL, NULL);
    return TRUE;
}

// DPC routine at DISPATCH_LEVEL:
void DpcRoutine(PKDPC dpc, PVOID context, PVOID arg1, PVOID arg2) {
    // Drain ALL pending hardware events (single-instance queueing
    // coalesced any repeats). Nonpaged state only. Then complete:
    IoCompleteRequest(pendingIrp, IO_NO_INCREMENT);
    // Long tail of processing? Queue a work item to PASSIVE_LEVEL.
}
```

Every line of that shape is forced by a rule above: the ISR cannot
complete the request's full processing because of DIRQL; the DPC can
complete the IRP because DISPATCH_LEVEL permits it; anything longer must
descend further to PASSIVE_LEVEL.

### Asynchronous procedure calls (APCs)

An APC is a request to run a routine in the context of a *specific
thread*, at a time when that thread's execution can safely be diverted.
Where a DPC is processor-bound and thread-agnostic, an APC is
thread-bound and processor-agnostic. APCs are how the kernel delivers
"run this, in that thread, when it next reaches a suitable point"
semantics: I/O completion notification, thread alerting and termination
mechanics, user-mode APC delivery (`QueueUserAPC` at the Win32 layer),
and various executive internal callbacks.

#### The three kinds

| Kind | Runs at | Delivery condition | Canonical uses |
|---|---|---|---|
| Special kernel APC | APC_LEVEL, in target thread's kernel context | Delivered when thread IRQL drops to PASSIVE_LEVEL and special APCs are not disabled; does not require alertable wait | Kernel-internal thread operations, Rundown/termination steps, certain I/O internal completions |
| Normal kernel APC | PASSIVE_LEVEL, in target thread's kernel context | Requires thread not to be in a critical region with normal APCs disabled; preempts normal user APC ordering per kernel rules | Kernel components requesting in-thread execution (e.g. aspects of process/thread teardown, suspend/resume machinery) |
| User APC | PASSIVE_LEVEL, returns to user mode to run the user routine | Thread must enter an *alertable* wait (or explicitly test for delivery); delivered on wait return with `STATUS_USER_APC` semantics | `QueueUserAPC`, asynchronous I/O completion callbacks, threadpool and CRT facilities built on alertable waits |

`KeInitializeApc` prepares a `KAPC` object with routine pointers for the
normal routine, the kernel routine (invoked on delivery/removal to make
final disposition decisions), rundown routine, mode, and insertion
context; `KeInsertQueueApc` queues it to the target thread's APC queue
(each `KTHREAD` carries separate special and normal APC queues). The
kernel routine / rundown routine split exists so the owner can free or
repurpose the APC object correctly whether it is delivered, removed, or
the thread terminates with it pending — the APC analogue of the DPC
teardown discipline.

#### Delivery conditions and critical regions

Delivery is governed by counters and flags on the thread, and this is
where the architecture becomes concrete:

- **Critical regions.** `KeEnterCriticalRegion` increments the thread's
  kernel APC disable count; `KeLeaveCriticalRegion` decrements it. While
  the count is non-zero, *normal* kernel APCs and user APCs are not
  delivered (special kernel APCs still can be). File systems and the
  executive wrap code that holds per-thread-sensitive resources in
  critical regions for exactly this reason. An unbalanced enter/leave —
  leaving more than entered, or exiting a thread inside a region — is a
  state corruption bug, and the bugcheck `APC_INDEX_MISMATCH` (0x1) is
  the system's verdict when kernel APC disable counts are inconsistent
  at a checked transition (it is also the signature of certain
  mismatched driver enter/leave pairs).
- **Guarded regions** raise IRQL to APC_LEVEL instead of manipulating the
  disable count, suppressing APC delivery by the IRQL mechanism and also
  blocking the scheduler interactions that APC_LEVEL implies; guarded
  mutexes are built on this.
- **Alertable waits.** A wait with the alertable flag set
  (`KeWaitForSingleObject(..., TRUE, ...)` alertable parameter, surfaced
  in user mode through `SleepEx`, `WaitForSingleObjectEx`, and peers with
  `bAlertable = TRUE`) returns `STATUS_ALERTED` / `STATUS_USER_APC` when
  APCs are delivered instead of completing normally. Non-alertable waits
  are not interrupted by user APCs. Whether a given subsystem wait is
  alertable is a semantic decision with visible consequences: code that
  assumes its wait cannot return early "for no reason" breaks under APC
  delivery, and code that requires APC delivery hangs if its wait is not
  alertable.
- **Thread alerting.** `KeAlertThread` / the alert-test machinery
  (`KeTestAlertThread`) forces a check for pending APCs and pending
  thread termination at defined points, used when the system needs a
  thread to notice its queued APCs without waiting for it to block.

#### IRQL constraints for APC programming

- Queueing an APC (`KeInsertQueueApc`) is callable at up to
  DISPATCH_LEVEL for kernel APCs in the documented contract, because
  queue insertion is a list operation under the thread's APC lock
  discipline; *delivery* happens later, at the levels in the table.
- A normal kernel APC routine runs at PASSIVE_LEVEL and may therefore
  wait and touch paged memory — this is its entire advantage over a DPC.
  A special kernel APC routine runs at APC_LEVEL and must respect that
  level's restrictions.
- APC routines run in the target thread's context, with the target
  process's address space current (for user threads). A kernel APC that
  touches user addresses must do so with the same probing discipline as
  any other in-process kernel code; the context being "the right process"
  does not make the pointers trustworthy.

The DPC/APC contrast is worth stating once, plainly, because choosing
wrongly between them is a common design error: **DPC = run soon, on this
processor, in no one's context, without waiting. APC = run eventually, in
that thread's context, with waiting permitted (normal APCs).** Work that
needs a process context or a wait belongs to an APC, a work item, or a
system thread — never to a DPC with the rules wished away.

### Interrupt handling: IDT, trap handlers, ISRs, and DPC queueing

An interrupt is the hardware's asynchronous entry into the kernel. The
path from assertion to driver code has five distinct stages, and most
interrupt bugs are a confusion about which stage owns which obligation.

1. **Vectoring through the IDT.** Each logical processor has an Interrupt
   Descriptor Table mapping vectors to kernel trap handler stubs. The
   HAL and kernel initialise the IDT during processor bring-up; device
   vectors are assigned during interrupt connection so that a vector maps
   to an interrupt object (`KINTERRUPT`) rather than directly to a driver
   routine. Fixed vectors carry the clock, IPI, profiling, spurious, and
   error/machine-check entries; the remaining vectors are the device pool.
2. **Trap handler prologue.** The stub saves volatile state into a trap
   frame on the current kernel stack (switching to a dedicated stack for
   specific vectors such as NMI, machine check, and double fault via the
   architecture's task-state/IST mechanisms where applicable), raises
   IRQL to the interrupt's DIRQL, and thereby masks equal-and-lower
   interrupts on this processor while guaranteeing the interrupted
   thread's kernel code cannot be re-entered unsafely at this level.
3. **Interrupt dispatch.** The dispatcher walks the chain of interrupt
   objects connected to the vector (interrupts can be shared, level-
   triggered being the shareable case), acquiring each object's interrupt
   spinlock and calling its ISR. An ISR returns whether it claims the
   interrupt; the chain stops according to the sharing semantics, and a
   vector that no ISR claims is counted as spurious — a rising spurious
   count is hardware or misconfiguration evidence, not noise.
4. **The ISR itself.** A driver's ISR (registered through the modern
   `IoConnectInterruptEx` interface, which also covers message-signalled
   interrupts, or the legacy `IoConnectInterrupt`) runs at DIRQL in
   arbitrary thread context. Its contract is the strictest in the kernel:
   acknowledge the device and stop it interrupting, capture the minimum
   volatile state into nonpaged memory, queue the DPC, return. Anything
   else — waiting, paged access, lengthy register polling without bound,
   completing full requests inline — violates either the IRQL rules or
   the latency budget every other device on the machine depends on.
5. **EOI, IRQL lowering, and DPC delivery.** The HAL issues end-of-
   interrupt to the controller at the architecturally correct point, the
   trap epilogue lowers IRQL, and on the descent through DISPATCH_LEVEL
   the processor's pending DPC queue is drained (see the DPC section).
   The interrupted thread then resumes as if nothing happened — which is
   exactly the illusion the whole path exists to maintain.

Two structural corollaries: first, **interrupt latency and DPC latency
are separate budgets** — a device can enjoy prompt ISRs while its DPCs
starve behind another driver's long DPC, and performance analysis that
conflates them misdiagnoses the culprit. Second, **MSI/MSI-X change the
topology, not the contract**: message-signalled interrupts give a device
many vectors (per-queue, per-processor affinity becomes expressible),
eliminate line sharing, and still deliver an ISR at DIRQL owing the same
five obligations.

### Timer architecture: clock interrupts, KTIMER, and DPC timers

Windows timekeeping separates *measuring* time, *accounting* time, and
*expiring timers* into three mechanisms that meet at the clock interrupt.

- **Time measurement.** `KeQuerySystemTime` / `KeQueryPerformanceCounter`
  and their precise variants read, respectively, the wall-clock system
  time (100 ns units, maintained against drift by time services) and the
  invariant high-resolution counter used for intervals. Interrupt-time
  code uses only the cheapest, lock-free reads documented for its IRQL.
- **The clock interrupt.** Each processor receives a periodic clock
  interrupt at CLOCK_LEVEL (the classic tick interval is approximately
  15.6 ms at the default timer resolution, adjustable within limits by
  documented timer-resolution requests, and modern builds coalesce and
  make tick behaviour dynamic — tickless idle periods suppress the tick
  on idle processors). The clock ISR performs the minimal accounting
  (system time increment, per-processor time accounting) and queues the
  clock DPC; the heavy work — quantum-end detection, timer expiry
  processing, scheduling decisions — happens at DISPATCH_LEVEL in that
  DPC, not at CLOCK_LEVEL.
- **KTIMER objects.** A kernel timer (`KTIMER`) is a dispatcher object:
  it can be waited on, and it becomes signalled when its due time
  arrives. `KeInitializeTimer` / `KeInitializeTimerEx` (the Ex form adds
  timer type — notification vs. synchronisation — and, on supported
  builds, high-resolution and no-wake attributes), `KeSetTimer` /
  `KeSetTimerEx` (absolute or relative due time, optional period,
  optional associated DPC), `KeCancelTimer`, and `KeReadStateTimer`
  are the programming surface. Timers live in per-processor timer tables
  managed under the PRCB; expiry is processed by scanning due entries as
  the clock advances, which is why timer cost scales with expiry rate,
  not with the number of armed timers.
- **DPC timers vs. waitable timers.** If a `KTIMER` has an associated
  `KDPC`, expiry queues that DPC (the timer-DPC pattern used for device
  timeouts and watchdogs); if it does not, expiry merely signals the
  object and wakes waiters (the pattern used for delays:
  `KeDelayExecutionThread` is built on an internal timer wait). Periodic
  timers re-arm from their period with drift characteristics the caller
  must accept; code needing precise periodic cadence measures elapsed
  time rather than trusting period arithmetic. Timer coalescing — the
  system's deliberate tolerance of small expiry delays to align wakeups
  and save power — means a kernel timer is a *deadline with policy*, not
  a metronome, unless created with high-resolution attributes by a
  caller entitled to spend the power.
- **Watchdogs and bugcheck timers.** The same substrate carries the
  system's self-defence: DPC watchdog, clock-watchdog inter-processor
  checks (the `CLOCK_WATCHDOG_TIMEOUT` bugcheck when a processor fails
  to respond), and deferred-procedure hang detection all reduce to
  "expected timer/DPC progress did not occur" evaluated here.

### Kernel stacks, thread states, and wait reasons

#### Kernel stacks

Every thread owns a kernel stack, allocated from nonpaged memory at
thread creation, whose size is fixed by architecture and build policy
(historically 12 KB on 32-bit x86 and 24 KB on x64, in each case with a
guard page whose touch is a bugcheck, not an extension mechanism).
Structural facts that matter more than the numbers:

- The stack holds, from bottom to top over a system call's life: the trap
  frame from mode transition, executive and driver call frames, and the
  wait blocks for any dispatcher-object wait the thread enters. A blocked
  thread's stack *is* its suspended computation; stack walking a blocked
  thread (`!thread`, `k`/`kv` in the debugger) reads its future resume
  path directly.
- Special stacks exist per processor, outside any thread: the DPC stack
  (DPC routines execute on a dedicated per-processor stack, which is why
  a DPC's stack usage does not consume the interrupted thread's budget),
  and the architecture's panic/NMI/machine-check stacks. Stack overflow
  in kernel mode cannot be handled by growing; it is detected by the
  guard page and by stack-cookie/usage checks and ends in bugcheck
  (`KERNEL_STACK_OVERFLOW` / `STACK_BUFFER_OVERRUN` families).
- The programming consequence is a budget discipline alien to user mode:
  large local buffers, unbounded recursion, and deep call chains through
  layered drivers are kernel defects even when logically correct. Driver
  code passes buffers in pool allocations and keeps per-frame usage
  small, because the sum of every layer's frames must fit one fixed stack.

#### Thread scheduling states

The `KTHREAD` scheduling state machine (exposed read-only to analysts via
`!thread` and thread listings) has a small, stable vocabulary:

| State | Meaning |
|---|---|
| Initialized | Thread object created, not yet inserted into scheduling structures |
| Ready | Runnable, waiting for a processor; sits on a per-priority ready queue |
| DeferredReady | Runnable, but insertion deferred (state used to reduce ready-queue lock contention; will become Ready without a scheduling decision) |
| Standby | Chosen to run next on a specific processor; at most one standby thread per processor |
| Running | Executing on a processor |
| Waiting | Blocked in a wait; one or more wait blocks link it to the dispatcher objects it awaits, with a recorded wait reason (below) |
| Transition | Ready in principle, but its kernel stack is paged out; must be brought in (by system working-set/stack-swap machinery) before it can run |
| Terminated | Execution ended; object persists until its final reference is released |
| GateWait | Waiting on a gate object (a fast, scheduler-internal synchronisation path used where full dispatcher-object cost is unwarranted) |

Priority ties the states together: dynamic priorities (with boosts on
I/O completion and wait satisfaction, and decay over quanta) decide
which Ready thread becomes Standby; processor affinity and ideal-
processor selection decide *where*. None of this is executive policy —
it is kernel-core mechanics consuming policy inputs (base priorities,
job limits, power state) supplied from above.

#### Wait reasons

Every Waiting thread records a wait reason from the `KWAIT_REASON`
enumeration, which is the scheduler's answer to "why is this thread not
running?" The values an analyst will actually meet include: `Executive`
(generic kernel wait), `UserRequest` (the thread's own user-mode wait),
`DelayExecution` (sleeping), `Suspended` (thread suspended), `WrQueue`
(waiting to dequeue from a kernel queue object — the signature of idle
worker threads), `WrEventPair`, `WrLpcReceive` / `WrLpcReply` (ALPC
message waits), `WrPageIn` / `WrPageOut` (memory operations), `WrPoolAllocation`
waits, `EventPairLow`/`EventPairHigh` legacy pairs, and
`MaximumWaitReason` as the enumeration bound. Wait reasons are
diagnostic gold precisely because they are honest: a thread listing
showing hundreds of threads in `WrQueue` is a healthy worker pool; the
same listing showing a thread in `WrPageIn` for the duration of a hang
redirects the investigation to storage and memory, not to the thread's
own code. Combined with the wait blocks (which name the exact objects —
visible via `!thread`'s wait block display) and the kernel stack, the
wait reason completes the triad every hang analysis starts from:
*what is it waiting for, why, and what will it do when it wakes?*

#### References for this section

- Russinovich, M., Solomon, D., Ionescu, A., Yosifovich, P. — *Windows Internals, Part 1* (7th edition, Microsoft Press): architecture, processes and threads, security, and networking chapters.
- Russinovich, M., Solomon, D., Ionescu, A. — *Windows Internals, Part 2* (7th edition, Microsoft Press): memory management, I/O system, startup/shutdown, and crash dump analysis chapters.
- Yosifovich, P. — *Windows Kernel Programming* (2nd edition): driver execution contexts, IRQL, DPCs, APCs, and synchronisation practice.
- Yosifovich, P. — *Windows 10 System Programming, Parts 1 and 2*: kernel structures and executive services in programming context.
- Microsoft Learn — Windows drivers documentation families: "Kernel-Mode Driver Architecture", "IRQL", "DPC Objects and DPCs", "APCs", "Interrupt Service Routines", "Kernel Dispatcher Objects", and the WDK routine reference for the `Ke*`, `Ex*`, `Mm*`, `Io*`, `Ob*`, `Ps*`, `Se*`, `Cc*`, `Cm*`, and `Po*` families.
- Microsoft Learn — "Inside the Windows Kernel" and Windows Internals companion material (Sysinternals): object namespace, handle, and process/thread tooling views referenced in this section.

## Deep dive: the system-call path and the user-mode hook economy

### From Win32 API to the kernel boundary

Almost every operation that matters on Windows eventually crosses
from user mode into kernel mode. Opening a file, allocating memory,
creating a thread, querying a registry key, drawing a window, and
waiting on a synchronization object all require services that only
the kernel can provide safely. User-mode code never touches page
tables, object manager namespaces, or hardware directly. It asks.

The asking follows a layered path that has been stable in outline
since the early NT releases, even though the details of the final
transition instruction have changed with each processor generation.
Understanding that path matters for two practical reasons. First,
it explains where defenders can observe behavior and where they
cannot. Second, it explains why so much offensive and defensive
engineering concentrates on a single library: `ntdll.dll`.

The layers, from the top down, look like this in a typical call:

| Layer | Typical module | Role |
|---|---|---|
| Application code | The process image itself | Calls a documented or undocumented API |
| Win32 API surface | `kernel32.dll`, `advapi32.dll`, `user32.dll`, `gdi32.dll` | Documented functions, parameter validation, client-side caching |
| Subsystem / client DLLs | `kernelbase.dll`, `win32u.dll`, `winsrv.dll` via `csrss` | Splits the old Win32 implementation, forwards graphics and windowing calls |
| Native API surface | `ntdll.dll` | `Nt*` and `Zw*` stubs, the RTL, the loader, the heap manager |
| Transition | CPU `syscall` instruction on x64 | Switches privilege, stack, and instruction pointer under kernel control |
| Kernel dispatcher | `ntoskrnl.exe`, `win32k.sys` and related kernel modules | Validates, dispatches, and executes the requested service |

Not every call visits every layer. A function that can be answered
entirely from user-mode cached data may never leave `kernelbase.dll`.
A native application written directly against `ntdll.dll` skips the
Win32 layer altogether. A graphics call may travel through `win32u.dll`
to the kernel-side windowing subsystem rather than through the main
executive dispatcher. The layering is therefore best read as the
maximum path, with documented shortcuts at each stage.

Consider file creation as a concrete example. An application calls
`CreateFileW` in `kernel32.dll`. In modern Windows, `kernel32.dll`
is largely a forwarder: the implementation lives in `kernelbase.dll`.
`CreateFileW` performs user-mode work such as translating the Win32
path and flags into native form, building an `OBJECT_ATTRIBUTES`
structure and a Unicode string for the NT namespace path, and then
calls `NtCreateFile` in `ntdll.dll`. `NtCreateFile` itself does
almost no work in user mode. It loads a number into a register,
executes the transition instruction, and lets the kernel do the
rest. The kernel validates the arguments, probes user buffers,
resolves the object name, checks access against the caller's token,
and, if all checks pass, creates or opens the file object and
returns a handle value through the output parameter.

Memory allocation follows the same shape with a different service.
`VirtualAlloc` in `kernelbase.dll` eventually reaches
`NtAllocateVirtualMemory` in `ntdll.dll`. Process creation is more
involved and chains several services, including `NtCreateUserProcess`
on modern builds, but the final hop for each individual service is
still a stub in `ntdll.dll`. Thread creation, via `NtCreateThreadEx`,
section mapping via `NtMapViewOfSection`, and registry access via
services such as `NtOpenKey` and `NtQueryValueKey` all share the
pattern.

This convergence is the single most important structural fact in
this section. Thousands of documented Win32 functions funnel into
a few hundred native services, and every one of those services is
reached through a tiny, highly regular stub in one library. Whoever
controls or observes those stubs sits at a choke point for the
whole user-mode interface to the kernel.

#### The Win32 layer is not the security boundary

Microsoft has stated consistently that the Win32 API is not the
security boundary and that the native services are not a stable
contract for application developers. The documented contract is
the Win32 (and newer Windows Runtime) surface. The native API is
semi-documented: `NtQueryInformationProcess`, `NtQuerySystemInformation`,
and a handful of related routines appear in development kits and
in Microsoft Learn documentation for specific scenarios, but the
full set of `Nt*` prototypes has never been published as a stable
application programming interface.

That distinction has engineering consequences:

- Win32 functions may add validation, translation, and caching
  that the native service does not perform. Calling the native
  service directly means accepting responsibility for that work.
- Win32 functions may be implemented partly in user mode and may
  call more than one native service, or none at all.
- The native service interface, especially argument structures
  whose layouts are undocumented, can change between releases
  without breaking the documented Win32 contract.
- Security checks are enforced in the kernel, not in the Win32
  wrapper. A modified or bypassed wrapper does not change what
  the kernel will accept, because the kernel re-validates access,
  object names, and buffer addresses on its side of the boundary.

Defenders internalize the same point from the opposite direction.
Hooking a Win32 function observes only callers who choose to use
that function. Hooking the native stub observes every caller who
reaches the kernel through the normal path, including callers who
skipped the Win32 layer. That is why serious user-mode telemetry
has always gravitated below `kernel32.dll`.

#### The role of the subsystem process

Early NT design envisaged multiple environment subsystems, each
with its own client DLLs and a subsystem server process. In modern
Windows only the Windows subsystem remains practically relevant.
Its server side is `csrss.exe`, the Client Server Runtime Subsystem
process. Some operations still involve `csrss`, notably process
and thread lifecycle notifications, console handling, and certain
window station and desktop operations. The bulk of a modern Win32
call, however, does not round-trip through `csrss`. Graphics and
windowing services that once required a message to the subsystem
server were moved into the kernel in the NT 4.0 era, when the
window manager and GDI engine became `win32k.sys`. Later releases
split `win32k.sys` into `win32kbase.sys` and `win32kfull.sys`, but
the architectural point is unchanged: windowing services are
kernel services reached by system calls, dispatched through a
second service table described below.

### Anatomy of an ntdll stub

#### The stub is a number plus a transition

On 64-bit Windows, a canonical native service stub in `ntdll.dll`
is only a handful of instructions long. Disassembly listings from
debuggers and from public research consistently show the same
shape, with only the service number varying between stubs:

```text
NtAllocateVirtualMemory:
    mov     r10, rcx
    mov     eax, <service number>
    syscall
    ret
```

Some stubs carry additional instructions for specific cases. A
small number of services need special handling because of their
argument patterns or historical compatibility requirements, and
analysis tools occasionally encounter stubs with a preceding
`int 2Eh` fallback path retained for very old compatibility in
32-bit code. On x64, however, the four-instruction pattern above
is the norm, and its regularity is what makes both hooking and
hook evasion mechanically tractable.

Each instruction earns its place:

- `mov r10, rcx` copies the first argument register. The `syscall`
  instruction itself overwrites `rcx` with the return address, so
  the kernel needs the first argument preserved elsewhere. By
  convention the stub places it in `r10`, and the kernel dispatcher
  reads the first argument from there.
- `mov eax, <number>` loads the system service number into `eax`.
  This number is the index the kernel will use to find the service
  routine. Nothing else in the stub identifies the service.
- `syscall` performs the privilege transition. It is the only
  instruction in the stub that changes processor mode.
- `ret` returns to the caller after the kernel returns control to
  the instruction following `syscall`. The service's status value
  arrives in `eax` as an `NTSTATUS`.

The stub does not validate arguments, does not probe buffers, and
does not check access rights. All of that is kernel work. The stub
is deliberately minimal because it runs for every service call in
every process; any extra user-mode work would be pure overhead and
would still not be trusted by the kernel.

#### Nt and Zw: two names, one stub

Most native services exist under two names, `Nt*` and `Zw*`. In
user mode the two names are aliases: the exported `Zw*` entry point
in `ntdll.dll` resolves to the same stub code as the corresponding
`Nt*` entry point, with the same service number. Calling either
name from user mode produces identical behavior.

The distinction matters in kernel mode. A kernel driver calling
the `Zw*` variant informs the executive that the call should be
treated as if it originated from user mode for the purposes of
argument probing and access checking: the previous mode recorded
for the request is set to user mode, so buffers are probed and
access checks use the caller's effective credentials as a user
request would. A driver calling the `Nt*` variant directly asserts
kernel origin, and the service may skip user-mode probing on the
assumption that kernel pointers are being supplied. This is a
classic source of driver vulnerabilities when a driver passes
user-controlled pointers into an `Nt*` routine without probing.

For user-mode analysis the practical takeaway is simpler. Export
listings of `ntdll.dll` show both names, symbol tools may resolve
an address to either name, and disassembly of a stub cannot tell
you which name the caller used. The number in `eax` is the ground
truth of which service was requested.

#### Where stubs live in the image

The stubs occupy a contiguous region of the `.text` section of
`ntdll.dll`, ordered in a way that correlates strongly with service
number order. Neighboring stubs are separated by a fixed stride in
most builds, historically 32 bytes per stub on x64 once alignment
and the small amount of surrounding code are accounted for, though
the exact layout is a build detail and not a contract. This spatial
regularity becomes important later in this section: techniques that
recover one service number from a clean stub can infer the numbers
of adjacent services by walking neighboring stubs, because the
ordering of stubs in the image mirrors the ordering of entries in
the kernel's service table.

Not all exports of `ntdll.dll` are service stubs. The library also
contains the runtime library (`Rtl*` functions), the loader (`Ldr*`
functions), the heap and critical section implementations, string
and time conversion routines, and the user-mode side of debugging
and exception dispatch. Only the subset of exports whose bodies
match the stub pattern perform a direct `syscall` transition.
Tools that classify `ntdll` exports must distinguish a true stub
from an ordinary function that merely calls a stub internally,
because hooking and number-recovery logic apply only to the former.

### System service numbers and the SSDT

#### The System Service Descriptor Table

When the `syscall` instruction transfers control to the kernel,
the kernel must answer one question immediately: which service
routine corresponds to the number in `eax`? The answer lives in a
structure historically called the System Service Descriptor Table,
or SSDT, formally the `KeServiceDescriptorTable` in the kernel.

Conceptually the descriptor table is an array of service tables.
Each service table provides:

- A base pointer to an array of service routine addresses (on
  modern x64 builds, encoded as signed 32-bit offsets relative to
  the table base, scaled during dispatch, rather than raw 64-bit
  pointers).
- A count of entries in that table.
- A pointer to an argument-byte-count table used on architectures
  and calling conventions where the dispatcher must know how many
  bytes of stack arguments to copy or clean up. On x64 this legacy
  element is far less prominent than it was on 32-bit x86, but the
  descriptor structure retains its historical shape.

The first service table describes the executive services provided
by `ntoskrnl.exe` itself: memory management, process and thread
management, object management, I/O, registry, security reference
monitoring, and the rest of the core `Nt*` set. An index into this
table is exactly the number loaded by an `ntdll` stub. If stub
code loads, for illustration, the number assigned to
`NtAllocateVirtualMemory` on a given build, the dispatcher adds
that index to the table base, decodes the routine address, and
transfers control to the executive code implementing the service,
formally the kernel's own `NtAllocateVirtualMemory` implementation.

Two properties of this design deserve emphasis. First, dispatch
is purely numeric. The kernel does not receive a name, a string,
or a hash from user mode. The number is the request. Second, the
table lives in kernel memory that user mode cannot read or write
through any legitimate interface. User mode learns the correct
numbers only because `ntdll.dll`, shipped by the same vendor and
matched to the build, already contains them baked into its stubs.

#### Encoding and dispatch details on x64

On 64-bit builds the service table entries are not stored as full
canonical pointers. Each entry is a 32-bit signed value whose low
bits include flags used historically for tracing-related purposes
and whose remaining bits, after shifting, form an offset from the
service table base to the routine. This encoding saves space and,
as a side effect, means that a raw memory dump of the table does
not read as an array of recognizable code pointers without the
decoding step. Kernel debuggers and research tools implement the
decoding when they display the SSDT.

Dispatch also validates the number. A number outside the range of
the table for the selected service set does not index memory
blindly; the dispatcher compares the index against the table limit
and fails the call with an invalid-parameter style status if the
number is out of range. The high bits of the service number select
which service table applies, as described in the next subsection,
so validation happens per table, not against a single global limit.

#### The shadow SSDT and win32k services

Windowing and graphics services use a second descriptor, commonly
called the shadow SSDT, formally associated with
`KeServiceDescriptorTableShadow`. A process does not have the
shadow table's services available until its first call into the
windowing subsystem, at which point the kernel attaches the win32k
service table to the process's view of the descriptor set. This
lazy attachment is why a minimal native process that never creates
a window or touches GDI may run its entire life with only the base
table relevant to its calls.

Service numbers for win32k routines are distinguished from base
executive numbers by an offset in the numbering space. By long
standing convention, numbers for the second table begin at an
index base of `0x1000` (4096) above the base table's range. The
dispatcher uses the table-index bits in the requested number to
select between the executive table and the win32k table, masks off
those bits to obtain the per-table index, and then proceeds as it
does for a base service. User-mode stubs for win32k services live
primarily in `win32u.dll`, which plays the same role for the
windowing subsystem that `ntdll.dll` plays for the executive: a
library of minimal stubs, each loading its win32k service number
and executing `syscall`.

Representative win32k services include the kernel side of window
creation and message handling, desktop operations, input handling,
and GDI object manipulation, exported from user mode under names
such as `NtUserCreateWindowEx`, `NtUserGetMessage`, and
`NtGdiCreateCompatibleDC` in the `NtUser*` and `NtGdi*` families.
The exact inventory is large, version-dependent, and historically
a significant attack surface, because win32k parses complex user
supplied structures in kernel mode. Microsoft has progressively
reduced that surface with sandboxing policies such as Win32k
system call filtering for sandboxed and browser renderer processes,
which block the win32k table entirely for processes that should
never need to draw, and with moves that return selected GDI work
to user mode.

#### Why two tables matter to tooling

Any tool that resolves service numbers must know which table a
number belongs to. A number that is valid in the win32k table is
meaningless if interpreted against the base table, and monitoring
tools that decode numbers from traces must apply the same table
selection logic as the dispatcher. Conversely, a process under a
win32k lockdown policy that attempts a win32k service will fail in
the kernel regardless of what its user-mode stubs contain, which
makes the policy a genuine kernel-enforced control rather than a
user-mode convention.

### The x64 syscall transition in detail

#### What the syscall instruction does in hardware

The `syscall` instruction is an AMD64 / Intel 64 processor feature
designed for fast, controlled entry to a fixed kernel entry point.
Unlike the older `int 2Eh` interrupt-based entry, which resolved
its target through the interrupt descriptor table and performed a
full stack frame transition, `syscall` is deliberately minimal.
The processor performs only the steps that must be atomic with the
privilege change and leaves everything else to kernel software.

On execution of `syscall` in long mode, the processor:

1. Saves the return instruction pointer into `rcx`.
2. Saves `rflags` into `r11`.
3. Loads the instruction pointer from the `IA32_LSTAR` model
   specific register (MSR), which the kernel set at boot to the
   address of its system call entry routine.
4. Loads the code and stack segment selectors from values derived
   from the `IA32_STAR` MSR, switching the processor to ring 0.
5. Masks `rflags` according to the `IA32_FMASK` MSR, clearing
   flags the kernel does not want set on entry, including the
   interrupt flag handling chosen by the kernel's configuration.

Critically, `syscall` does not switch stacks. At the instant of
entry the processor is running on whatever stack pointer user mode
had, now with kernel privilege. It also does not save general
purpose registers beyond the two noted above, does not build a
trap frame, and does not validate the service number. All of that
is the job of the first instructions of the kernel entry routine.
This minimalism is the source of both the speed of the modern path
and the care with which the entry code must be written: for a few
instructions, the kernel runs on an untrusted stack.

Related MSRs complete the picture. `IA32_LSTAR` holds the 64-bit
entry target. A legacy compatibility MSR, `IA32_CSTAR`, held the
target for compatibility-mode entry on early designs. The `EFER`
MSR's system call extension bit enables the instruction at all.
None of these values are writable from user mode; they are set
once during processor initialization by the kernel and remain
fixed for the life of the boot session under normal conditions.

#### KPCR, KPRCB, and finding per-processor state

The kernel entry code's first problem is locating kernel state
without a trustworthy stack and without clobbering registers that
carry arguments. The solution on x64 relies on the `gs` segment
register. In user mode, `gs` base points to the thread environment
block area used by user code. On kernel entry the processor does
not automatically swap it, so the entry routine's first step is
typically the `swapgs` instruction, which exchanges the current
`gs` base with the kernel `gs` base stored in the
`IA32_KERNEL_GS_BASE` MSR. After `swapgs`, `gs` addresses the
Kernel Processor Control Region, the KPCR.

The KPCR is a per-processor structure. Each logical processor has
its own instance, because much of what the entry path needs first
is processor-local rather than system-global:

- A pointer to the current thread's kernel thread block, the
  `KTHREAD` for the thread now entering the kernel.
- A pointer to the kernel stack to switch to.
- The Processor Control Block, the `KPRCB`, embedded in or pointed
  to from the KPCR, holding per-processor scheduling, interrupt,
  timing, and statistics state.
- Pointers and fields used by interrupt handling, DPC queues, and
  the idle and next-thread bookkeeping for the scheduler.

The `KPRCB` is the larger and more varied of the two structures.
Successive editions of Windows Internals document its role as the
per-processor home for the scheduler's view of that processor:
current, next, and idle thread pointers, DPC state, interrupt
counts, cache and NUMA information, and extensive performance
counters. The system call path touches only a small slice of it,
chiefly through the current thread pointer, but the same structure
is what a kernel debugger displays when an analyst examines
per-processor state with commands that dump the PCR and PRCB.

The `KTHREAD` reached through the KPCR ties the entry to the
calling thread. From it the kernel obtains the thread's kernel
stack base and limit, its owning process (`KPROCESS`, the kernel
side of the executive process object), its previous mode, its trap
frame storage, and its system call related fields. The dispatcher
will later use the thread and process context for access checks,
quota and limit enforcement, and for recording the service call in
thread statistics.

#### KiSystemCall64: the entry routine at a structural level

The routine whose address is placed in `IA32_LSTAR` is the
kernel's system call entry point, known in symbols and in Windows
Internals as `KiSystemCall64`, with closely related entry variants
on some builds for shadow-stack and speculation-mitigation aware
paths. Its internal instruction sequence changes between builds
as mitigations are added, but its structural responsibilities are
stable and can be described in order:

1. **Swap to the kernel GS.** `swapgs` makes the KPCR addressable.
2. **Switch stacks.** The entry code saves the user stack pointer
   in a scratch location in the per-processor data and loads the
   kernel stack pointer for the current thread from its thread
   block. From this instruction onward, pushes and calls are safe.
3. **Build a trap frame.** The routine pushes and stores the user
   mode register state into a `KTRAP_FRAME` on the kernel stack:
   the saved `rcx` return address becomes the frame's instruction
   pointer, `r11` becomes the saved flags, and the remaining
   registers are preserved so the thread can be resumed, debugged,
   or context switched exactly as if it had been interrupted.
4. **Record entry state.** The previous mode is set to user mode
   for this request, the thread's system call state is initialized,
   and any per-thread instrumentation points the build supports are
   accounted for at the documented architectural level.
5. **Select and validate the service.** The dispatcher logic,
   historically centered on `KiSystemServiceHandler` and its
   repeat/copy helpers, examines the service number in `eax`,
   selects the base or shadow table, checks the index against the
   table limit, and decodes the target routine address.
6. **Copy or reference arguments.** Arguments beyond the register
   set live on the user stack. The dispatcher arranges for the
   service to receive its arguments in the kernel calling
   convention, with the first argument recovered from `r10` as
   placed by the stub. Services themselves probe and capture user
   buffers as their semantics require; the dispatcher does not
   deep-copy arbitrary pointed-to data.
7. **Call the service routine.** Control transfers to the decoded
   `Nt*` implementation in `ntoskrnl.exe` or to a win32k routine
   for shadow-table services. That routine runs with the thread's
   kernel stack, at passive level in the normal case, and performs
   the actual work.
8. **Prepare the return.** On completion the service's `NTSTATUS`
   is placed where the return path expects it, thread system call
   statistics and any exit instrumentation are updated, and the
   dispatcher decides whether a direct return is possible or
   whether pending work (for example, an asynchronous procedure
   call or a signal to re-evaluate scheduling) requires the longer
   exit path.

The return half mirrors the entry. In the fast case the kernel
restores registers from the trap frame, reloads the user stack
pointer, executes `swapgs` to restore the user `gs` base, and uses
the `sysret` instruction, which reloads the instruction pointer
from `rcx` and flags from `r11` and drops privilege back to ring
3. In the slow case, taken when the thread has pending kernel
events, is being debugged, or must deliver user APCs, the exit
flows through the general interrupt/exit machinery and may return
via an `iret` frame instead. User code cannot tell which exit was
taken except by timing; the observable contract is only that
control resumes at the `ret` in the stub with `eax` holding the
status.

#### Speculation and CET-era additions to the entry path

Modern builds layer mitigations onto this skeleton. Kernel page
table isolation in the Meltdown era required the entry path to
switch page tables, because the user-mode page table no longer
mapped the full kernel. Retpoline and related Spectre-era work
changed indirect branch handling in dispatch code. More recently,
shadow stack support under Control-flow Enforcement Technology
and supervisor shadow stack handling add steps to entry and exit
on capable hardware and builds. None of these change the contract
visible to the stub: a number in `eax`, arguments in the agreed
registers and stack slots, a status back in `eax`. They do change
the length and content of the kernel entry code, which is one more
reason kernel offsets and entry code bytes are build-specific and
should never be hardcoded by analysis tooling that expects to work
across releases.

#### Argument passing summary

The register and stack contract at the moment of `syscall` is a
frequent source of confusion, because it differs from the ordinary
Windows x64 calling convention used between user-mode functions.

| Element | Ordinary Win64 call | At the `syscall` boundary |
|---|---|---|
| 1st argument | `rcx` | Moved by stub to `r10`; `rcx` is consumed by hardware |
| 2nd argument | `rdx` | `rdx` (unchanged) |
| 3rd argument | `r8` | `r8` (unchanged) |
| 4th argument | `r9` | `r9` (unchanged) |
| 5th and later | Caller stack | User stack slots, read by kernel dispatch logic |
| Service identity | Callee address | Number in `eax` |
| Return value | `rax` | `NTSTATUS` in `eax`/`rax` on return |
| Return address | Stack | Held in `rcx` by hardware during entry |

A tool that constructs a system call without going through a stub
must reproduce this contract exactly, including the `r10` detail.
A tool that inspects a call at the stub can recover the service
identity only from `eax` at the `syscall` instruction, not from
the target address, because every stub targets the same hardware
transition.

#### The older transition mechanisms

Two historical mechanisms are worth recording because analysis of
old binaries and old research still encounters them:

- **`int 2Eh`.** The original NT system call entry used interrupt
  `0x2E`, with the service number in `eax` and a pointer to the
  argument block in `edx`. It remained as a compatibility path on
  32-bit builds long after faster mechanisms appeared.
- **`sysenter`.** On 32-bit x86 systems supporting it, Windows used
  the `sysenter`/`sysexit` pair, with the entry point held in MSRs
  and a user-mode helper in `ntdll` (historically reached through
  the `KiFastSystemCall` code and its `ret` variant chosen at
  process initialization based on processor capability). The shared
  user data page exposed the selected routine so that stubs could
  reach it uniformly.

Neither mechanism is the live path on x64 Windows today. Their
importance is diagnostic: a 32-bit sample or a legacy research
paper that speaks of `KiFastSystemCall` is describing the 32-bit
`sysenter` design, and its details should not be transplanted onto
the 64-bit `syscall` design without translation.

### WoW64: the 32-bit path on a 64-bit kernel

#### Why WoW64 exists in the syscall story

Most 64-bit Windows installations still run large amounts of
32-bit code. The compatibility subsystem that makes this possible
is WoW64, Windows-on-Windows 64. Its user-mode side consists of
three principal DLLs loaded into every 32-bit process:

| Module | Role |
|---|---|
| `wow64.dll` | The main WoW64 engine: thunking, argument translation, exception and APC bridging |
| `wow64win.dll` | Thunks for win32k services used by 32-bit GUI processes |
| `wow64cpu.dll` | CPU mode switching: the code that transitions between 32-bit and 64-bit execution |

A 32-bit process on 64-bit Windows contains both worlds. Its own
image, its 32-bit `ntdll.dll` (kept in the `SysWOW64` directory),
and the other 32-bit DLLs execute in 32-bit compatibility mode.
The WoW64 DLLs themselves are 64-bit code. The process has two
stacks, two thread environment blocks in effect, and a 64-bit
`ntdll.dll` mapped as well, because the final step into the kernel
is always a native 64-bit system call. There is no 32-bit kernel
entry on a 64-bit system; there is only translation followed by
the ordinary 64-bit entry described above.

#### The 32-bit stub and the first transition

Inside the 32-bit world, the stubs look familiar but end
differently. A 32-bit `ntdll` stub loads its service number into
`eax` and calls into a fast system call helper. On WoW64 that
helper does not enter the kernel. Instead it performs a far call
through a gate in `wow64cpu.dll` that switches the processor from
compatibility mode to full 64-bit mode. Control arrives, now
executing 64-bit code, in the WoW64 layer of the same process.

This mode switch is the famous "heaven's gate" in reverse
direction of the usual discussion. The gate is a segment selector
mechanism: 64-bit Windows defines a 64-bit code segment (selector
`0x33`) alongside the 32-bit compatibility segment (selector
`0x23`). A far jump or far call that changes the code segment
selector changes the processor's execution mode for the thread
without changing privilege. Code running in the 32-bit segment can
therefore, if it knows the convention, jump through the gate and
continue as 64-bit code, and 64-bit code returns by jumping back
to the 32-bit segment. WoW64 uses this mechanism as designed
plumbing. The same mechanism attracted research attention because
any 32-bit code can in principle use it directly, stepping outside
the expected WoW64 call flow; defenders consequently treat manual
far transitions and execution in unexpected segments as a signal
worth correlating, not as proof of malice on its own, since the
legitimate WoW64 runtime uses the gate constantly.

#### Translation inside wow64.dll

Once in 64-bit mode, `wow64.dll` performs the work that makes the
compatibility layer honest:

- It identifies the requested service from the number supplied by
  the 32-bit stub. WoW64 maintains its own mapping knowledge,
  because 32-bit and 64-bit service numbering and structures are
  related but the call cannot simply be forwarded blindly.
- It marshals arguments from the 32-bit calling convention into
  their 64-bit forms. Pointers widen, structures containing
  pointers are rebuilt field by field for services whose argument
  structures differ in layout between architectures, and output
  buffers are prepared so results can be translated back.
- It switches the thread to its 64-bit stack.
- It invokes the corresponding 64-bit stub in the 64-bit
  `ntdll.dll`, which executes the ordinary `syscall`.
- On return, it translates output parameters and structures back
  to 32-bit form, restores the 32-bit stack and mode, and returns
  through the gate to the 32-bit caller.

Services whose arguments are simple scalars may need almost no
per-field work. Services passing complex pointer-rich structures,
such as process creation or certain information queries, require
dedicated thunk routines, and the set of hand-written thunks in
`wow64.dll` and `wow64win.dll` is a substantial body of code. An
unthunked or incorrectly thunked service is a compatibility bug
that Microsoft has historically fixed service by service.

#### Consequences for observation and hooking under WoW64

WoW64 doubles several surfaces that the rest of this section
discusses:

- There are two `ntdll.dll` images in the process, a 32-bit one
  and a 64-bit one, each with its own stubs. A security product
  that hooks only the 64-bit stubs still sees every call that
  completes the WoW64 journey, because translation ends there. A
  product that also hooks the 32-bit stubs sees intent earlier,
  before translation, at the cost of maintaining both hook sets.
- A call observed in the 64-bit `ntdll` of a WoW64 process did not
  necessarily originate from 64-bit code. Attribution tools must
  check the calling thread's mode and the return path through the
  WoW64 layer before concluding that native 64-bit code issued it.
- Direct system call techniques written for native 64-bit
  processes do not automatically transfer to WoW64 processes,
  where a hand-built 64-bit `syscall` must also manage the gate
  transition and stack switch correctly. Conversely, techniques
  that jump the gate to execute 64-bit code from a 32-bit process
  bypass the 32-bit stubs entirely and are visible, if at all, at
  the 64-bit layer or in the kernel.

### Why syscall numbers change, and what that costs tooling

#### Numbers are build artifacts, not an interface

The service number baked into a stub is assigned when the
operating system is built. Services are ordered in the kernel's
service table in an order determined by the build's internal
definition files, and the user-mode stubs are generated to match.
When Microsoft adds a service, removes one, or reorders the
definitions, every number at or after the change point can shift.
There is no commitment, and there never has been, that the number
for, say, `NtCreateThreadEx` on one release equals its number on
the next, or even on a different servicing build of the same
release in cases where the table changed.

This is deliberate. Because the native API is not a documented
application contract, Microsoft reserves the freedom to evolve the
table. The supported pairing is version-matched: the `ntdll.dll`
on disk belongs to the kernel on disk, and both are updated
together. Any third party who extracts numbers and reuses them
outside that pairing assumes the compatibility risk themselves.

In practice, numbers are stable across long stretches and change
in jumps at feature updates, which makes the failure mode
insidious. A tool with a hardcoded table may work on the
developer's build, work on most machines in a fleet, and then
issue the wrong service entirely on a differently serviced build.
Calling the wrong service is not a benign error: at best the
kernel rejects the arguments with an error status; at worst the
number lands on a different service whose argument layout overlaps
enough to perform an unintended operation. Responsible tooling
therefore treats hardcoded number tables as per-build data with
an explicit build check, never as constants.

#### How the ecosystem copes

Several established strategies exist for obtaining correct numbers
at runtime, used by legitimate instrumentation, compatibility
tools, and research frameworks alike:

1. **Read the stubs of the loaded `ntdll.dll`.** The number is
   present in plaintext in each stub's `mov eax, imm32` encoding.
   A parser that locates an export, verifies the stub prologue,
   and extracts the immediate obtains the correct number for the
   running build by construction. This is the most robust method
   when the loaded stubs are intact.
2. **Consult a curated per-build table.** Public projects and
   internal engineering teams maintain tables mapping Windows
   build numbers to service numbers, harvested from the stubs of
   each released `ntdll.dll`. Runtime code selects the row for
   the current build, usually obtained from the version resource
   or from `RtlGetVersion`-family queries. The table is only as
   good as its coverage; an unlisted build must be a hard failure,
   not a nearest-row guess.
3. **Derive numbers from ordering.** Because stub order in the
   image follows table order, a tool that can identify the number
   of one known service can compute neighbors by walking stubs at
   the build's stride and extracting each immediate. This is a
   fallback when a specific stub is damaged or hooked, and it is
   the conceptual core of the gate techniques discussed later.
4. **Avoid numbers entirely.** The most supportable tools simply
   call the exported stub and let it supply its own number. Any
   technique that needs the number explicitly is, by definition,
   stepping outside the vendor's intended usage and must justify
   why the ordinary call is insufficient.

Defenders use the same sources in mirror image. A detection
engine that wants to know which service a direct `syscall` in
arbitrary code requested must resolve the number in `eax` against
the correct table for the local build, which it can build at
sensor initialization by parsing its own system's `ntdll.dll`.
Fleet-wide analytics must carry the build number alongside any
recorded service number, because the bare number is meaningless
across builds.

#### Servicing, editions, and other variation

Analysts should also expect variation that is not about the
headline release:

- The base table and the win32k table evolve independently; a
  change in GUI services does not imply a change in executive
  services on the same build.
- The 32-bit `ntdll.dll` on a 64-bit system and the native 64-bit
  `ntdll.dll` are separate images with separately harvested tables,
  even when their numbers happen to agree for many services.
- ARM64 Windows implements the same architecture of stubs, numbers,
  and dispatch with ARM64 instructions and kernel entry code; the
  concepts transfer, the encodings and entry routine names do not.
- Preview and Insider builds can carry tables that never ship in a
  general release. Tables harvested from them must be labeled as
  such and never silently applied to release builds.

### User-mode hooking by security products

#### Why hook user mode at all

Given that the kernel is the true security boundary, an obvious
question is why endpoint security products invest heavily in
user-mode hooks inside every process. The answer is visibility
with context, at the point where intent is still legible.

A kernel component sees the system call after translation: object
names resolved toward NT paths, arguments already marshaled,
callers reduced to a process and thread ID. A user-mode hook in
the process sees the call as the application made it: the original
Win32 path string before conversion, the high-level API that was
chosen, the call stack of application and library frames that led
to the call, and in-process data structures that will never cross
the boundary. For products whose job includes behavioral detection,
exploit mitigation, and forensic reconstruction, that context is
often the difference between an event and an explanation.

User-mode hooks also serve purposes that are not primarily about
telemetry:

- **Exploit mitigation.** A hook or shim in a browser or office
  process can validate dangerous operations, enforce child process
  policies, or block known exploitation primitives at the API
  where they appear, complementing kernel and hypervisor controls.
- **Compatibility and virtualization shimming.** Application
  compatibility fixes and application virtualization products have
  hooked APIs for decades to redirect files, registry keys, and
  object names per application. The mechanism long predates its
  security use, which is one reason the operating system tolerates
  it rather than treating every hook as hostile.
- **Data loss prevention and auditing.** Products that must record
  which user-mode operation touched which data often need the
  pre-translation arguments that only a user-mode vantage gives.

The costs are equally real. Hooks must be injected and maintained
in every protected process, must survive the process updating its
libraries, must not destabilize applications (a crashing hook in a
line-of-business application is a product-ending event), and must
be defended against the process itself, because code running in
the same address space can in principle inspect, overwrite, or
route around any user-mode mechanism. The entire hook economy
described in the rest of this section follows from that last fact:
user-mode hooks are high-context but low-privilege observation,
and every technique on both sides is shaped by the asymmetry.

#### Where the sensor code comes from

A typical modern endpoint sensor pairs a kernel driver with a
user-mode component injected into processes. The driver handles
registration for kernel callbacks, process and image load
notification, and protected communication. The user-mode component,
often a DLL loaded early in process initialization through a
mechanism coordinated by the driver and the loader, installs the
hooks before application code runs in earnest. Early installation
matters: a hook installed after hostile code has already copied or
patched the stubs is racing an opponent who arrived first, a theme
that recurs in the unhooking discussion.

Microsoft provides supported interception points that reduce the
need for raw hooking in some scenarios, including the AppInit and
image load notification mechanisms of earlier eras, the process
mitigation policies that can block third-party DLL loading into
sensitive processes, and, for specific feature areas, documented
extensibility such as the Antimalware Scan Interface (AMSI), which
lets products inspect script and in-memory content at defined
call sites without patching arbitrary code. AMSI is not a syscall
hook, but it belongs in any honest map of the user-mode economy:
it exists precisely because raw hooking is fragile, and it covers
content inspection better than an `ntdll` hook ever could. It does
not replace syscall-level visibility, which is why both coexist.

### Inline hooks in ntdll

#### Mechanics of the inline hook

The most common `ntdll` hook is the inline hook: the first bytes
of a stub are overwritten with a jump to the product's handler.
Because the canonical stub begins with `mov r10, rcx` followed by
the `mov eax` that loads the number, a hook placed at the very
first byte intercepts every caller before the number is even
loaded. The handler typically:

1. Records the call: the intended service (identified by which
   stub was hooked), the arguments, the caller address, and often
   a captured call stack.
2. Applies policy: allow, block by returning a fabricated status,
   or modify arguments.
3. Executes the original stub logic, usually by calling a
   trampoline: a small block of code containing the overwritten
   original instructions followed by a jump back into the stub
   just past the overwritten region, so the real `syscall` still
   executes with the correct number.

Trampoline construction is the fiddly part. x64 instructions are
variable length, so the hook engine must disassemble the stub's
head, copy whole instructions until it has covered at least the
size of the patch, relocate any position-dependent instructions
in the copied bytes, and keep the trampoline executable and
reachable. Mature hooking libraries, both commercial and open
source, exist largely because getting relocation, thread safety
during patching, and concurrent callers right is easy to get
subtly wrong. Patching a live stub while another thread is
executing its first bytes requires either suspending threads,
using an atomic patching sequence, or accepting a crash window;
production engines handle this with considerable care.

#### What an inline hook looks like to an inspector

A hooked stub no longer matches the canonical pattern. Instead of
the expected `mov r10, rcx; mov eax, imm32` bytes, the first bytes
decode as a jump. Any code that reads the stub can observe this,
including the process's own code. There is no way for a user-mode
hook to hide from the process it inhabits; it can only make
inspection less convenient, for example by also hooking the APIs
commonly used to read memory or by placing handlers in memory that
is not trivially attributable. This transparency is structural,
not a product defect, and it is why the literature describes
user-mode hooking as an observation point that a determined
in-process opponent can always, in principle, discover.

Defensive tooling uses the same transparency in reverse. Integrity
checkers compare in-memory stub bytes against the known-good bytes
from the on-disk image of `ntdll.dll` for the same build. Any stub
whose head differs is hooked (by someone) or tampered with, and
the jump target's owning module usually identifies by whom. This
comparison is a standard diagnostic in incident response when an
analyst asks whether a process's view of the native API has been
modified, and it is equally the first step of the unhooking
techniques described later.

#### Hooking above and below ntdll

Inline hooks are also placed in higher libraries: on `CreateFileW`,
on `VirtualAlloc` in `kernelbase.dll`, on specific `WinHttp` or
`WinINet` functions, or on the C runtime. Higher hooks see richer
semantics and fewer distinct functions, but are trivially avoided
by calling one layer lower, so security products treat them as
supplementary. Below `ntdll` there is, in user mode, nothing left
to hook: the next step is the `syscall` instruction itself, which
can be executed from any executable memory in the process. That
floor is the fundamental limit of user-mode hooking and the reason
the direct syscall technique class exists.

### IAT, EAT, and delay-load hooks

#### Import Address Table hooks

Not every user-mode hook patches function bodies. An Import
Address Table (IAT) hook rewrites a pointer instead. Every module
that calls an imported function does so through a slot in its IAT,
filled in by the loader with the target function's address. If a
hook engine replaces the address in one module's IAT slot for, for
example, `NtCreateFile` or for `CreateFileW`, then calls from that
module are redirected to the handler, while calls from other
modules, and direct calls that resolve the address independently,
are unaffected.

IAT hooks have a distinct profile:

- They are per-module, so coverage must be installed module by
  module, including modules loaded later, which requires watching
  image loads.
- They do not modify any code bytes, so code integrity checks on
  `ntdll.dll` do not see them.
- They only catch callers who go through the import mechanism.
  Code that obtains a function address with `GetProcAddress` and
  caches it, or that resolves exports manually by parsing headers,
  bypasses a pure IAT hook without any exotic technique.

For these reasons IAT hooking is more common in compatibility
shimming, API monitoring tools, and research harnesses than as the
primary mechanism of a modern endpoint sensor, which generally
prefers inline hooks for their caller-independent coverage.

#### Export Address Table manipulation

The Export Address Table (EAT) of `ntdll.dll` maps exported names
to function addresses. Altering an EAT entry changes what
`GetProcAddress` and the loader return for that name to future
resolvers, without changing the underlying stub code. As a hooking
technique it is coarse and easily noticed, and its main analytical
relevance is the mirror image: manual export resolution. Code that
wants to find stubs without using `GetProcAddress` can parse the
EAT of the in-memory or on-disk `ntdll` image itself, walking the
name, ordinal, and function tables. That parsing technique is a
building block for several number-recovery and fresh-mapping
methods below, and defenders who see a process parsing `ntdll`'s
export tables in memory should understand it as preparatory
behavior that is also present in some legitimate packers,
profilers, and compatibility tools.

Delay-load imports have their own table and their own resolution
moment (first call rather than load), so a complete IAT-oriented
analysis must include the delay-load directory as well. In
practice this level of completeness matters most to API monitors
and to malware analysts reconstructing what a sample intended to
call, rather than to syscall-path analysis proper.

#### Vectored exception and page-guard style interception

A third family avoids patching code or tables at all. By marking
the page containing target stubs as non-executable or guard, or by
registering a vectored exception handler and arranging a deliberate
fault at the call site, an interceptor can gain control in an
exception handler, inspect the pending call, and then restore
access and single-step past the original instruction. Variants of
this idea appear in research instrumentation and in some
anti-tamper designs. The trade-offs are severe: exception-based
interception is orders of magnitude slower than an inline hook,
interacts badly with debuggers and with the process's own
exception handling, and is highly visible in performance counters
and exception telemetry. It is included here for completeness of
the taxonomy, not because it is a mainstream sensor mechanism.

#### Comparing the placements

| Placement | What is modified | Coverage | Code integrity visible | Typical users |
|---|---|---|---|---|
| Inline hook in `ntdll` stub | First bytes of stub code | All callers through that stub | Yes, stub bytes differ from disk | Endpoint sensors, exploit mitigations |
| Inline hook in Win32 layer | First bytes of wrapper | Callers of that wrapper only | Yes, in that DLL | API monitors, shims, DLP |
| IAT hook | Import pointer in one module | That module's imported calls | No code change | Compatibility, research harnesses |
| EAT manipulation | Export pointer in provider | Future name resolutions | No code change | Redirection, some tamper techniques |
| Exception / guard page | Page protection + handler | Calls that fault as designed | No code change | Research instrumentation |

No placement escapes the floor problem: all of them observe calls
that pass through a known location, and none of them can observe
a `syscall` instruction executed from memory the sensor does not
control. The placements differ in context, cost, and fragility,
not in that fundamental property.

### Unhooking, direct and indirect syscalls, and number recovery

#### Unhooking: restoring the clean stub

Unhooking follows directly from the transparency noted earlier. If hooks are byte patches on stubs whose original bytes are known and publicly available in the on-disk image of the very same library, then code in the process can restore the original bytes and the hooks cease to exist for subsequent calls. The on-disk `ntdll.dll` in `System32` is signed by Microsoft, is the image the loader mapped in the first place, and contains every stub in pristine form. A process able to read that file and write to its own loaded image's pages — both ordinary abilities for code already running in the process — has everything the technique requires at the conceptual level.

Public research outlines the same stages, which defenders should recognize as a pattern: obtain clean stub bytes from a fresh mapping or another source below; locate the corresponding loaded stub; make the target page writable, since code pages are normally execute-read (a protection change that is itself telemetry via `NtProtectVirtualMemory`); copy the clean bytes over the patched head; restore protection and flush the instruction cache. Each stage leaves evidence. Reading `ntdll.dll` from disk outside the loader is uncommon for ordinary applications. Changing protection of `ntdll` code pages is rarer still and is visible to any sensor with a kernel component or a hook on the protection service itself — which creates the recursive bootstrap problem for the unhooker: the service needed to unhook may itself be hooked. For defensive purposes the key point is that the attempt is a high-signal sequence, apart from whether it succeeds.

Sources of clean stubs described in the literature differ in trade-offs, not in principle:

- **Fresh mapping from disk.** Map `System32\ntdll.dll` as a data or image file and read stub bytes from that mapping. Simple and reliable; the file open and mapping are observable through kernel file and section telemetry.
- **The KnownDlls section.** The loader maps core DLLs from pre-created sections under `\KnownDlls`. Opening the known DLL section for `ntdll` yields the same pristine image without a fresh file read. Section opens against `\KnownDlls\ntdll.dll` from unusual callers are a weak but real signal, with the caveat that the loader uses these sections constantly.
- **A newly created suspended process.** A fresh suspended process contains a newly loaded `ntdll` whose stubs reflect whatever injection state existed at creation. If the sensor injects early, the copy may already be hooked; if later, it may be clean. Reading another process's memory is itself heavily monitored.
- **Per-build reconstruction.** If the stub pattern and the service number are known, the stub can be regenerated byte for byte, because it contains nothing else. This merges unhooking into number recovery below.

None of these sources is secret or inherently malicious: debuggers, hot-patching systems, and legitimate security tools also compare or restore image bytes. Detection therefore depends on sequence and context — which process, at what point in its life, touching which pages, followed by what behavior. The ease of conceptual unhooking is exactly why mature products treat user-mode hooks as one layer among several: kernel callbacks cannot be removed from user mode, Protected Process Light restricts handles to sensor processes, and behavioral engines correlate the unhooking sequence itself as an event. The realistic claim for hooks is not "this cannot be bypassed" but "this gives high-fidelity context for the overwhelming majority of code that does not attempt bypass, and bypass attempts are themselves detectable behavior."

#### Direct syscalls

A direct syscall is a system call issued by code that does not call the `ntdll` stub. The calling code supplies the service number itself, arranges arguments per the boundary contract (first argument in `r10`, number in `eax`, remaining arguments in `rdx`, `r8`, `r9`, and the stack), and executes its own `syscall` instruction from its own memory — the main image, a manually mapped library, or a dynamically generated stub.

The technique class is old: hand-assembled stubs were discussed in early-2000s rootkit and anti-rootkit research on 32-bit Windows, where the equivalent meant executing `int 2Eh` or `sysenter` from non-`ntdll` code. Its modern popularity dates from the late 2010s, when public research and tooling — including work published by Outflank and by the Cobalt Strike team — analyzed how endpoint reliance on `ntdll` hooks interacted with red team tooling, and projects appeared that generated per-build stub code automatically from harvested number tables. It is now standard vocabulary on both sides.

What a direct syscall does and does not achieve is frequently misstated:

- It **does** avoid executing any hooked stub, so user-mode hooks on that service do not observe the call at the stub.
- It **does not** avoid the kernel. The call enters the same dispatcher, is subject to the same access checks, and is visible to kernel callbacks, minifilters, registry and object callbacks, and ETW events raised inside the service implementation, exactly as a normal call is.
- It **does not** hide caller identity. The kernel knows the calling process and thread; what changes is the user-mode return address, which points into the caller's own code rather than into `ntdll`.
- It **does** introduce fragility. The number must be right for the build, the argument contract must be reproduced exactly, and any meaningful preparation the user-mode wrapper performs must still be done by the caller.

That return-address point drives detection. Telemetry that records a call often can also inspect the user-mode stack. For a normal call the frame chain is unremarkable: application code, perhaps a Win32 wrapper, then `ntdll`. For a direct syscall, the return address preserved through the trap frame points just after a `syscall` located outside `ntdll`. Sensors performing user stack walking flag exactly this — a service entered with a return address outside the expected stub region. The check is cheap and, against naive implementations, effective. It is also the direct motivation for the indirect variant.

#### Indirect syscalls

An indirect syscall keeps the caller's own number loading and argument setup, but executes the `syscall` instruction located inside the genuine `ntdll` stub for that service, by jumping to the stub at the offset of its `syscall` instruction rather than calling the stub from its first byte. The stub's initial instructions, including any hook on them, never execute, but the transition instruction — and therefore the return address the kernel sees — is the authentic one inside `ntdll`.

A sensor that only checks whether the return address lies inside `ntdll` at a legitimate stub's `syscall` site will classify an indirect call as ordinary. Sensors that walk the full user stack and notice the frame above `ntdll` is not a plausible caller of that stub, or that compare argument patterns against the calling module's imports, retain some signal, but the cheap check is defeated. Public discussion in 2021–2022 research established the standard framing: direct versus indirect is a spectrum of how much of the genuine path a caller reuses, and each step toward reuse trades independence from hooks for resemblance to normal calls. Indirect calls still require the correct number and the stub's `syscall` offset, normally found by parsing the loaded or on-disk stub, and they depend on the bytes around the borrowed instruction being as expected.

| Property | Normal stub call | Direct syscall | Indirect syscall |
|---|---|---|---|
| Number supplied by | `ntdll` stub | Caller | Caller |
| `syscall` instruction in | `ntdll` | Caller's memory | `ntdll` (borrowed offset) |
| Head-of-stub hook executes | Yes | No | No |
| Kernel return address in | `ntdll` | Caller module | `ntdll` |
| Build-specific number needed | No | Yes | Yes |
| Visible to kernel callbacks | Yes | Yes | Yes |
| Visible to in-service ETW | Yes | Yes | Yes |

#### Hell's Gate, Halo's Gate, and dynamic recovery

Both reconstruction-based unhooking and direct or indirect syscalls need correct numbers even when loaded stubs cannot be trusted, because a hooked stub's immediate may be missing (bytes overwritten), relocated (the number lives only in the product's trampoline), or falsified by anti-tamper design. Hardcoded tables solve this only for known builds. The gate techniques, published as public research, solve it by exploiting stub ordering regularity.

The technique published in 2020 by Paul Laîné (smelly_vx) and Ruben Boonen (am0nsec) under the name Hell's Gate demonstrated runtime extraction of service numbers from the process's own `ntdll` at execution time, without a precomputed table. In outline, it parses the export directory of the loaded `ntdll` to locate a target stub, then reads the number from the stub's encoding by pattern-matching the expected instruction sequence and extracting the immediate operand. With the number recovered, it builds the register setup and executes the transition itself. The paper's contribution was not the existence of numbers in stubs, long known, but clean, self-contained runtime recovery that worked across builds without shipping a table. Its limitation follows from its premise: if the target stub is hooked, its first bytes no longer match the expected pattern and the immediate is gone.

The follow-on technique, published by the Sektor7 institute in 2021 under the name Halo's Gate, addressed the hooked-stub case using neighbors. Because stubs are laid out in service-number order at a regular stride, a hooked stub's number can be inferred from the nearest intact stub above or below: read that neighbor's number, count stub positions between neighbor and target, and add or subtract that distance. If immediate neighbors are also hooked, the search expands outward until an intact stub is found, within reasonable bounds. The inference rests on two empirical properties analysts can verify on any build — stub order in the image matches service table order, and the stride between adjacent stubs is regular enough that counting entries is reliable, with each intact stub's immediate confirming the arithmetic. Neither property is a documented contract, but both have held across the x64 builds the research examined. Defensively, the salient observation is behavioral: code that walks `ntdll` stub space reading immediates from many stubs, especially probing around a hooked stub, is performing number recovery — an activity with few benign explanations outside research, instrumentation, and compatibility tooling, which tend to do it once, at initialization, in identifiable modules.

Later public work generalized the same ideas: recovering numbers from a clean copy obtained through KnownDlls rather than the loaded image; harvesting win32k numbers from `win32u.dll` stubs with the same pattern logic; and pre-generating sorted stub source for every service of a target build so runtime code carries its own private stub set. Tooling projects that generate syscall stub source from build-to-number mapping tables — of which SysWhispers and its successors in the open-source ecosystem are the best-known examples — belong to this family even though they use shipped tables rather than runtime inference: the output artifact, private stubs with baked numbers, is the same, and so are the detection surfaces.

Mapping a second, clean copy of `ntdll.dll` deserves separate note. Code may map the on-disk image as a section, locate stubs in the fresh copy, and either copy bytes (unhooking), read numbers (recovery), or in some designs call through carefully relocated fresh stubs. Each variant must contend with the fact that a data-mapped image is not a loader-initialized image: relocations, import resolution, and per-process initialization the loader performs for the real `ntdll` have not run for the copy, which is why most designs use the copy as a reference rather than a live library. Telemetry-wise, the mapping itself — an image section for `ntdll.dll` created by a process that already has `ntdll` loaded — is the salient event, visible to kernel section and image-load telemetry regardless of later use.

#### Detection surfaces, collected

What a bypass attempt cannot hide: the kernel transition itself (callbacks fire, access checks run, minifilters and registry callbacks see the operations); the preparatory footprint (export parsing at scale, reading many stubs, opening `\KnownDlls` sections, mapping a second `ntdll`, changing code-page protections, allocating executable memory for generated stubs — all through ordinary observable interfaces, before the first evasive call); stack and return-address anomalies (direct calls present a return address outside `ntdll`; indirect calls repair that field but present stacks whose upper frames did not call the stub they return through); and behavior after the call, which sequence-scoring engines are structurally indifferent to how any single call entered the kernel.

What a sensor cannot claim: complete user-mode coverage (a stub hook sees stub callers, not calls that never touch the stub — any contrary claim is describing kernel telemetry, not hooks); tamper-proofing in its own address space (code sharing an address space and privilege level with hostile code cannot guarantee its own integrity by software alone; early load, self-protection heuristics, and kernel verification of user-component health make the guarantee probabilistic and operational, not mathematical); and stable hook semantics across builds (hook engines parse and patch code whose bytes change with servicing, so sensor updates track OS updates closely).

Research and high-end products occasionally move observation below the OS entirely — hypervisor-level monitoring of `syscall` MSR configuration and entry, Intel Processor Trace reconstruction, last-branch-record analysis — observing transitions with no in-process code at all. These trade enormous data volume and deployment complexity for independence from guest user mode, and remain specialist tools. Their existence matters here mainly as a reminder that "user mode cannot see it" is not the same statement as "nothing can see it."

### Kernel-side visibility of system calls

#### ETW: the principal tracing fabric

Event Tracing for Windows (ETW) is the OS's built-in, high-performance event infrastructure. Providers throughout kernel and user mode publish structured events to sessions that consumers — security sensors, debuggers, performance tools — subscribe to. For syscall-adjacent visibility the relevant sources are the kernel providers surfaced through the NT Kernel Logger and its modern equivalents, covering process, thread, image load, file I/O, registry, network, and memory-adjacent events, together with specific providers such as the Threat Intelligence provider below. Three properties shape what ETW can do for syscall observation:

1. **ETW events are raised where they are implemented, not at the dispatcher.** There is an event for a file being opened because the I/O manager raises it, for process creation because the process manager raises it, for registry operations because the configuration manager raises them. There is no general ETW event meaning "service number N was invoked with these raw arguments" for arbitrary N. Coverage is rich but semantic and per-subsystem, not a uniform syscall transcript.
2. **Providers decide their payloads.** Argument detail varies by event. Some events carry full paths and flags; others carry identifiers the consumer must correlate with state it maintains. A consumer reconstructing behavior from ETW is joining a stream of subsystem facts, not replaying calls.
3. **ETW is protected in proportion to its value.** Ordinary sessions can be started by administrators; the most sensitive providers can only be consumed by Protected Process Light processes with appropriate signing, precisely because their events would otherwise be a gift to any local observer.

The Threat Intelligence provider (`Microsoft-Windows-Threat-Intelligence`) is the closest Windows comes to a purpose-built syscall-adjacent feed for defenders. It reports sensitive kernel operations, including cross-process memory access and code-injection-adjacent operations, with calling-process context, gated behind PPL so only vetted security products can consume it. Its design confirms the general rule by exception: where Microsoft wanted defenders to have near-syscall visibility, it built a curated, operation-level provider with a trust gate, rather than exposing the raw dispatcher stream.

#### Kernel callbacks as structured interception

Alongside ETW, the kernel offers registration-based callbacks that are true interception points, not just observation. Process and thread creation callbacks (`PsSetCreateProcessNotifyRoutineEx` and thread equivalents) observe and, for process creation in some forms, influence lifecycle events. Image load callbacks (`PsSetLoadImageNotifyRoutine`) report every image mapped into a process, including a second `ntdll` mapping when mapped as an image. Object callbacks (`ObRegisterCallbacks`) let a driver strip handle rights when processes open handles to processes and threads — the mechanism by which sensors blunt cross-process memory access from user mode. Registry callbacks (`CmRegisterCallbackEx`) observe and can block registry operations with full key-path context. File system minifilters, built on the Filter Manager, sit in the file I/O path and see operations with names, offsets, and buffers at a fidelity no user hook can match. None of these is a syscall hook; each subscribes to a subsystem. Collectively they cover most operations defenders care about, which is the architectural reason Windows never needed a general syscall interception API for its security ecosystem to function.

#### Syscall tracing limits on Windows

There is no supported Windows facility that lists, for an arbitrary process, every system service invocation with decoded arguments in real time, in the way a Unix analyst might expect from tracing tradition. The practical approximations are: debugger breakpoints and single-stepping in a controlled analysis environment (complete, but timing-perturbing and trivially detectable by the target); subsystem ETW plus callbacks (covering operations with security meaning, but requiring correlation); API monitoring tools that are themselves user-mode hook engines, inheriting every limitation of that class; and kernel debugging in test environments, including breaking on the dispatcher — feasible on a controlled machine, wholly unsuitable as a production sensor design. The absence is not an oversight a clever tool works around. It reflects a design in which the dispatcher was never intended as an observability surface, and subsystem instrumentation was built instead.

### Windows versus Linux: the ptrace comparison

#### What ptrace provides, and why Windows diverges

On Linux, `ptrace` lets a tracer observe and control a tracee at syscall granularity: stops at syscall entry and exit, inspection and modification of registers and therefore of the syscall number and arguments, and signal-delivery control. Tools such as `strace` are thin presentations over this mechanism. The model is uniform because the Linux syscall interface is a documented, stable contract: numbers are assigned per architecture, published, and treated as user-space ABI the kernel community commits not to break. Every premise of that model is inverted on Windows:

| Dimension | Linux | Windows |
|---|---|---|
| Syscall numbers as ABI | Stable, published, per architecture | Unstable by design, build-specific |
| Documented contract layer | The syscall interface itself | Win32 API above the native layer |
| General user-mode syscall stop | `ptrace` syscall stops | No equivalent facility |
| Debugger's syscall view | Number and registers at stop | Exceptions, breakpoints, and module events |
| Primary production telemetry | Audit subsystem, eBPF, LSM hooks | ETW, kernel callbacks, minifilters |
| Compatibility commitment | Do not break user space at the syscall layer | Preserve Win32 behavior; native layer may evolve |

Windows debuggers are powerful, but their model is event- and breakpoint-based: module loads, exceptions, thread events, and breakpoints the analyst places — including breakpoints placed on `ntdll` stubs, which is in fact how analysts most often watch syscalls on Windows in practice. That is a debugging workflow, not an interposition API: the debugger attaches to one target, its threads stop, and no production program is expected to run its security policy through a debugger attachment. A process can also detect and refuse debugging in ways that have no bearing on kernel callback telemetry — another reason production sensors do not build on the debugger model.

The deeper reason no `ptrace` analogue exists is the same reason numbers are unstable. Microsoft treats the native interface as an implementation detail of the Win32 contract. A general interposition facility would freeze that detail into a public contract, because tools would depend on numbers, argument layouts, and stop semantics. The vendor has consistently declined that commitment, investing instead in subsystem-level surfaces (ETW, callbacks, minifilters, AMSI) whose semantics it can evolve subsystem by subsystem. Consequences for cross-platform work follow directly: portable instrumentation frameworks maintain two unrelated backends; Linux syscall-sequence anomaly research does not transfer, because the observable unit on Windows is usually the subsystem event, not the raw invocation; and tradecraft diverges by platform — the user-mode hook economy in this section is a Windows-specific phenomenon whose Linux analogues are contests around `ptrace` detection, seccomp policy, and library preloading instead.

### Practical guidance

#### For defenders and analysts

- Build the local build's number table at initialization from the system's own `ntdll.dll` and `win32u.dll`; never ship constants, and carry the build number alongside any recorded service number in fleet analytics, because the bare number is meaningless across builds.
- Treat hook bypass attempts as telemetry, not sensor failure. The preparatory sequence — export parsing at scale, second `ntdll` mappings, code-page protection changes on `ntdll` — is detectable with ordinary kernel events.
- Anchor detection in layers user-mode techniques cannot reach: kernel callbacks, minifilters, object callbacks, and the Threat Intelligence provider where the product qualifies for it. Validate user stack return addresses for sensitive services where performance allows, expecting indirect techniques to erode that single check; use it as one feature among many. Keep hooks early, minimal, and crash-averse — a sensor that destabilizes applications will be removed, and a removed sensor has no telemetry at all.
- When disassembly shows a `syscall` outside `ntdll`, determine the number in `eax` and resolve it against the correct table for the target build before concluding anything about intent. When stub bytes in memory differ from disk, identify the hook owner from the jump target before assuming tampering; most hooked processes on a managed endpoint are hooked by their own security product.
- When examining a WoW64 process, establish which `ntdll` an observation belongs to before attributing a call to 32-bit or 64-bit code. Distinguish what a technique actually evades in every report: a direct syscall evades user-mode stub hooks; it does not evade the kernel.

The contest described in this section has no stable end state. OS changes — new mitigations in the entry path, new policies restricting which DLLs may load into sensitive processes, continued movement of win32k surface back to user mode — shift the ground under both hook engines and bypass techniques with each release. Numbers, stub layouts, and entry code must be re-verified per build by anyone whose tooling depends on them. The durable knowledge is the architecture: a numeric dispatcher behind a thin stub layer, a security boundary in the kernel rather than in the library, and an observation economy in user mode whose strengths (context) and weaknesses (same privilege as the observed) follow inevitably from where it sits.

#### References for this section

- Russinovich, M. E., Solomon, D. A., & Ionescu, A. *Windows Internals, Part 1* (7th edition). Microsoft Press. System call dispatching, SSDT, KPCR/KPRCB, WoW64 architecture.
- Russinovich, M. E., Margosis, A., & Solomon, D. A. *Windows Internals, Part 2* (7th edition). Microsoft Press. Win32k, subsystem design, and kernel instrumentation.
- Microsoft Learn. WoW64 documentation family, including "WoW64 Implementation Details": mode switching, thunking, and the roles of wow64.dll, wow64win.dll, and wow64cpu.dll.
- Microsoft Learn. Event Tracing for Windows (ETW) documentation family, and the Microsoft-Windows-Threat-Intelligence provider documentation.
- Microsoft Learn. Windows kernel-mode driver documentation for PsSetCreateProcessNotifyRoutineEx, ObRegisterCallbacks, CmRegisterCallbackEx, and the Filter Manager / minifilter documentation family.
- Laîné, P. (smelly_vx) & Boonen, R. (am0nsec). "Hell's Gate" (2020). VX Underground paper on dynamic syscall number recovery from ntdll at runtime.
- Sektor7 Institute. "Halo's Gate" research material (2021) on inferring hooked syscall numbers from neighboring stubs; RED TEAM Operator: Windows Evasion course.
- Outflank. Public research blog posts on direct syscalls and endpoint detection, including the direct syscalls series and related posts on user-mode hooking (2019-2020).
- Cobalt Strike (HelpSystems) public research and release notes on system calls and user-mode hook interaction (2020-2021).
- Intel Corporation. *Intel 64 and IA-32 Architectures Software Developer's Manual*, Volume 2 (SYSCALL and SYSRET reference) and Volume 3 (system call MSRs: IA32_LSTAR, IA32_STAR, IA32_FMASK, IA32_KERNEL_GS_BASE).
- AMD. *AMD64 Architecture Programmer's Manual*, Volume 2: System Programming. SYSCALL/SYSRET semantics and long mode entry.

## Deep dive: the memory manager

The Windows memory manager (Mm) is not a single allocator.
It is a set of cooperating subsystems that together decide:

- which virtual addresses a process may use
- which physical page, if any, backs each virtual page right now
- what happens when code touches an address that is not resident
- how file data, image data, and private data share physical pages
- when resident pages are taken away, written out, compressed, or reused
- how kernel components obtain memory that will or will not page

Most user-visible APIs are thin wrappers over this machinery.
`VirtualAlloc`, `VirtualProtect`, `MapViewOfFile`, and `ReadProcessMemory`
do not describe memory directly.
They manipulate the structures described in this section:

| Structure | Scope | Short role |
|---|---|---|
| Page tables | Per process, plus kernel and session space | Translate virtual to physical, enforce hardware protection |
| VAD tree | Per process | Record which virtual ranges are committed, reserved, or mapped |
| Section object | System-wide, shareable | Represent a mappable file, image, or pagefile-backed region |
| Prototype PTEs | Per section | Canonical page-table entries shared by all views of a section |
| Working set list | Per process, plus system working sets | Record which pages are currently resident for that owner |
| PFN database | System-wide | One entry per physical page; record state, owner, and linkage |
| Page lists | System-wide | Queues of zeroed, free, standby, and modified pages |
| Pool | Kernel-wide | Kernel heap, split into paged and nonpaged pools |
| MDL | Per I/O or driver operation | Describe locked physical pages behind a virtual range |

A useful mental model is separation of concerns:

- The **VAD** says a range is supposed to exist and how it is protected.
- The **page table** says where a page is right now, or why it is not.
- The **working set** says the page is resident and charged to an owner.
- The **PFN entry** says what the physical page itself is doing.
- The **section** says where the authoritative content lives on backing store.

Confusing any two of those layers is the most common source of error
in both debugging and forensic interpretation.
A page can be committed in a VAD and still fault on first touch.
A page can be on the standby list and still contain a process's data.
A page can be valid in one process and a transition page in another.
None of those states contradict each other; they describe different layers.

### Virtual address space layout on x64

#### The user / kernel split

On 64-bit Windows the canonical address space is far larger than
the physical memory on any current machine.
Windows divides it, conceptually, into a low half and a high half:

| Region | Typical occupant | Accessible from user mode? |
|---|---|---|
| Low canonical range | Process user address space | Yes, subject to page protection |
| Non-canonical hole | Unusable addresses | No; access raises an exception |
| High canonical range | Kernel, session, and system space | No |

Exact boundaries have moved between releases and configurations.
Early x64 Windows exposed 8 TB of user space and 8 TB of kernel space
inside a 16 TB canonical window.
Later releases expanded the usable window substantially.
Analysts should therefore avoid hard-coding a single boundary value
copied from an old book or an old debugger session.
The reliable properties are structural, not numeric:

- User addresses are the low canonical addresses for the process.
- Kernel addresses are the high canonical addresses, sign-extended.
- The same kernel half is mapped into every process address space.
- A user-mode thread cannot read or write the kernel half directly.
- A page-table entry's user/supervisor bit enforces that split in hardware.
- Switching processes changes the low half; the high half stays coherent.

That last property is why a kernel pointer remains meaningful
regardless of which process is current, while a user pointer does not.
It is also why drivers must be careful with user buffers:
the address may be valid only in the calling process's context,
and it may cease to be valid, or change meaning, in another context.

#### Regions inside the user half

A process user space is not one contiguous allocation.
At any moment it typically contains, in no fixed order:

- the image executable and its DLLs, each as image sections
- private committed regions: heaps, thread stacks, and `VirtualAlloc` blocks
- reserved but uncommitted address space between and around allocations
- memory-mapped file views, both image and data sections
- thread environment blocks and process environment block pages
- shared user data and other operating-system-provided mappings

Free space dominates on 64-bit systems.
That is a deliberate contrast with 32-bit Windows, where fragmentation
of a 2 GB or 3 GB user space was a practical application limit.
On x64, address space exhaustion is rarely the first limit reached;
commit charge, working-set policy, and physical memory usually bind first.

Three quantities must not be conflated:

| Quantity | Meaning | Backed by |
|---|---|---|
| Reserved space | Addresses are set aside; no storage promised | Nothing yet |
| Committed space | The system promises storage on demand | Page file, file, or a page itself |
| Resident space | Pages are in RAM and in a working set now | Physical pages |

Reservation is cheap address-space bookkeeping in the VAD tree.
Commit creates an obligation counted against commit charge.
Residency is a momentary physical fact managed by working sets and lists.

#### Kernel space, system space, and session space

The kernel half is itself subdivided.
Names and exact placement vary by release and by boot configuration,
but the functional divisions are stable:

| Division | Contents |
|---|---|
| System process and kernel image area | `ntoskrnl`, HAL, boot drivers, system structures |
| Nonpaged pool | Kernel allocations that must remain resident |
| Paged pool | Kernel allocations that may be paged out |
| System cache | File-system cache views of file data |
| System PTE region | A reserve of PTEs used to map and unmap physical pages on demand |
| Hyperspace | Per-process working-set and page-table mapping helpers |
| Session space | Per-session win32k, desktops, window stations, session pools |
| Driver space | Loaded driver images beyond the boot set |

**Session space** deserves separate attention.
Graphics and windowing state is largely per interactive session:
each logged-on session gets its own session space with its own
win32k image mapping, session paged pool, and desktop heaps.
That isolation lets two sessions have independent desktops,
and it is why a kernel address that is valid in session 0
may not name the same object in session 1.
Debuggers display a session identifier for processes for this reason.
Forensic tools that walk kernel memory must respect session boundaries
when interpreting win32k-related structures.

**Hyperspace** is a small, specialised region used by the memory manager
itself while it works on a process.
Historically its jobs have included:

- mapping the process's working set list so Mm can edit it
- mapping page-table pages while they are being built or torn down
- providing a temporary window onto structures that belong to
  an address space other than the one currently being operated on

Hyperspace is an implementation mechanism, not an allocation target.
Applications and drivers never allocate there.
Its existence explains a recurring debugging puzzle:
the memory manager sometimes needs to modify page tables for a process
that is not the current process, so it needs a controlled way to
make those pages addressable in the current context.

#### Per-process and shared mappings

Two kinds of mapping coexist in one address space:

1. **Private mappings** belong to one process.
   Writing to them is visible only to that process.
   Heaps, stacks, and private `VirtualAlloc` memory are private.
2. **Shared mappings** are views of a section object.
   The same physical pages can appear in several processes at once.
   Shared memory, mapped files, and image pages are shared.

The page tables are per process in both cases.
What differs is the PFN entry and the prototype PTE behind the page:
for a shared page, several process PTEs ultimately refer to one
physical page whose canonical state is tracked once.
That distinction drives copy-on-write, working-set accounting,
and the forensic rule that one physical page may be attributed
to several processes simultaneously without being duplicated.

#### Address-space randomisation at this layer

Address Space Layout Randomisation (ASLR) chooses base addresses
for images, heaps, stacks, and other allocations.
It operates on placement, not on the translation machinery.
ASLR does not change PTE formats, VAD semantics, or fault handling.
Its interaction with the memory manager is limited to:

- selecting image bases when image sections are mapped
- selecting heap, stack, and allocation bases at creation time
- interacting with large-page and alignment requirements

Relocation and ASLR are often confused.
Relocation fixes up an image that could not load at its preferred base.
ASLR deliberately varies the base even when the preferred base is free.
Both end at the same place: a VAD and page tables describing an image
view at whatever base was finally chosen.

### Paging structures: four levels and LA57

#### Why Windows pages at all

Paging gives the memory manager four things segmentation cannot:

- a uniform unit, the page, for allocation, protection, and I/O
- sparse address spaces: unmapped ranges cost no physical page
- sharing at page granularity between processes
- a hardware fault whenever software state and hardware state diverge,
  which is the hook on which demand paging is built

The x64 page size for ordinary mappings is 4 KB.
Larger granularities exist and are covered in the large-pages section.
Everything in this section assumes 4 KB pages unless stated otherwise.

#### The four-level walk

On x64, Windows uses the processor's multilevel page tables.
With four-level paging, a virtual address is split as follows:

| Field | Bits | Indexes |
|---|---|---|
| Sign extension | Top bits | Must replicate the canonical bit |
| PML4 index | 9 bits | Page Map Level 4 table |
| PDPT index | 9 bits | Page Directory Pointer Table |
| PD index | 9 bits | Page Directory |
| PT index | 9 bits | Page Table |
| Byte offset | 12 bits | Byte within the 4 KB page |

Each table holds 512 entries of 8 bytes and occupies one 4 KB page.
The processor begins the walk at the physical base held in `CR3`,
which Windows sets to the process's page-table base on a context switch.
The kernel half of the PML4 is populated so that kernel addresses
translate identically in every process.

Worked example, reading an address by hand:

1. Take the PML4 index and read that PML4 entry from the `CR3` page.
2. If it is not present, the walk stops; there is no lower table.
3. Read the PDPT entry it points to; repeat the present check.
4. Read the PD entry. If its large-page bit is set, the walk ends here
   and the entry describes a 2 MB page.
5. Otherwise read the PT entry. If the PDPT entry had its large-page
   bit set, the walk would already have ended with a 1 GB page.
6. Combine the frame from the final entry with the 12-bit offset.

Windows rarely walks tables in software for ordinary translation;
the processor and its TLBs do that.
Software walks matter in three places: page-fault handling,
debugger translation commands such as `!pte`, and forensic tools
that must translate virtual addresses without the processor's help.

#### Five-level paging (LA57)

Five-level paging adds a fifth table level, PML5, above PML4.
The effect is a wider virtual address: 57 bits instead of 48,
and a correspondingly larger canonical space.
Structural consequences for Windows analysis:

- A translation tool must know which mode the system is using.
  Assuming four levels on a five-level system misreads every address
  whose PML5 index is non-zero.
- The extra level is an extra table page and an extra possible
  point for a not-present entry during a walk.
- Most user allocations still cluster in the low ranges, so in practice
  many walks look identical until the top level is checked.
- Kernel support, processor support, and enablement are separate facts.
  A CPU may support LA57 while a given Windows build or boot
  configuration does not use it for a given process.

The safe analytical rule is to determine the paging mode and the
`CR3` value from the actual system or dump, never from habit.

#### Self-referencing and debugger translation

Windows has historically used a self-referencing PML4 entry:
one PML4 slot points back at the PML4 page itself.
That trick makes all page-table pages appear at computable virtual
addresses, so the memory manager can edit page tables by ordinary
memory accesses instead of by physical addressing.
Modern mitigations and address-space changes have altered details
of this scheme over releases, including randomisation of related bases.
For the analyst, the durable points are:

- Page-table pages are themselves physical pages with PFN entries.
- A debugger's `!pte` output is a software walk of these tables.
- Corruption of a page-table page corrupts translation for a whole
  range, which is why page tables are a high-value integrity target.
- Kernel page tables are protected by hypervisor-enforced mechanisms
  on systems with virtualisation-based security enabled; the memory
  manager still owns their logical content.

#### TLBs in one paragraph

Translation Lookaside Buffers cache recent translations.
They explain performance, not correctness, so they are treated briefly.
When Windows changes a PTE in a way that could be cached stale,
it must invalidate the affected TLB entries, locally or across
processors by inter-processor interrupt.
A stale TLB entry is one of the few ways a correct page table
can still produce a wrong translation, which is why shootdown
behaviour appears in performance traces around mass unmapping.


### Page table entries: hardware, software, transition, and prototype

A page table entry is 8 bytes on x64, but those 8 bytes do not have
one fixed meaning.
Windows reinterprets the same storage depending on the page's state.
That reinterpretation is the single most important idea in this section:
**a PTE is a small tagged union, and the tag is the page's state.**

#### The valid (hardware) PTE

When a page is resident and mapped, its PTE is a hardware PTE.
The processor reads it during translation, so its layout is dictated
by the architecture.
Conceptually it carries:

| Field | Meaning |
|---|---|
| Present / valid bit | The page is resident; translation may proceed |
| Read/write bit | Writes are permitted at this level of the walk |
| User/supervisor bit | User mode may access the page |
| Write-through and cache-disable bits | Caching behaviour for the page |
| Accessed bit | Set by the processor when the page is touched |
| Dirty bit | Set by the processor on a write |
| Large-page bit | In PDPT/PD entries: this entry ends the walk |
| Global bit | Translation survives address-space switches |
| Page frame number | Physical frame backing this virtual page |
| No-execute bit | Instruction fetch is forbidden from this page |

Protection seen by a program is the combination of bits along the walk.
A restrictive bit at an upper level restricts everything beneath it.
Windows maps its own page-protection values, such as `PAGE_READWRITE`
and `PAGE_EXECUTE_READ`, onto these hardware bits, and adds its own
software tracking where the hardware has no bit for a distinction
Windows cares about, for example guard pages and copy-on-write.

Two hardware facts shape memory-manager behaviour:

- The **accessed bit** is free usage telemetry.
  Working-set aging and trimming decisions are built on observing it.
- The **dirty bit** decides whether a resident private or mapped page
  must be written before its frame can be reused.
  A clean page can be discarded or moved to standby cheaply;
  a dirty page cannot.

#### Software PTEs: when the page is not resident

When a page is committed but not resident, the processor must fault
on access, so the present bit is clear.
Windows then owns the entire remaining format and encodes,
in a **software PTE**, everything the fault handler will need:

- that the page is committed and belongs to a valid allocation
- the protection to install when the page is finally made valid
- where the content will come from: demand-zero, the page file,
  a mapped file through a prototype PTE, or a transition page
- for pagefile-backed pages, the page-file identity and slot offset

This is why committed-but-untouched memory is cheap.
A committed private page that has never been touched may exist only
as a software PTE pattern meaning, in effect, "supply a zero page".
No physical page and no page-file slot need exist until first access.

Software PTE subtypes worth recognising in debugger output:

| Subtype | Meaning for the fault handler |
|---|---|
| Demand-zero | Supply a zeroed page; no I/O is required |
| Pagefile | Read the page from the recorded page-file slot |
| Mapped file / prototype | Follow the prototype PTE in the section |
| Transition | The page is still in RAM on a page list; reclaim it |
| Guard / invalid patterns | Raise the corresponding exception instead |

Exact bit layouts of software PTEs are internal and have changed
between releases.
Analysts should read them through tools (`!pte`, Volatility plugins)
that know the layout for the target build, not by memorised masks.

#### Transition PTEs

A **transition PTE** describes a page that is no longer in a working set
but whose physical frame has not been repurposed.
The frame sits on the standby or modified page list.
The PTE retains the frame number, with the present bit clear
and a transition marker set.

Transition is an optimisation with forensic consequences:

- If the owner faults the page back before the frame is reused,
  the fault is resolved in memory with no disk I/O: a soft fault.
- If the frame is reused first, the PTE's information is gone
  and the page must be reconstructed from backing store.
- A transition page still contains the old data in RAM.
  Memory acquisition therefore recovers content from pages that
  no process currently has mapped as valid.
- The PFN entry for a transition page records its list membership,
  which lets forensic tools enumerate standby and modified content
  even when no process PTE points at it as valid.

Transition pages are the bridge between working sets and page lists.
Trimming creates them; soft faults consume them; reuse destroys them.

#### Prototype PTEs

A **prototype PTE** is not in a process page table at all.
It lives in a section object and is the canonical PTE for one page
of that section, shared by every process that maps a view of it.

Why a second, canonical layer exists:

- A file page may be mapped by ten processes or by none.
  Its state must exist independently of any one process's tables.
- The first process to fault a section page does the I/O.
  The others should find the page already resident and share it.
- When no process has the page valid, the prototype PTE holds
  the transition, pagefile, or file-offset state for the page.

On a fault for a mapped view, the handler follows the process PTE
to the prototype PTE, resolves the prototype, and then typically
installs a real frame reference in the process PTE.
For shared pages the process PTE may continue to be treated specially:
Windows uses the prototype to know that the page is shared,
how it is counted, and when copy-on-write must break the sharing.

A debugger shows this distinction directly.
`!pte` on a mapped-file address reports that the PTE points to
a prototype, and a separate command can dump the prototype PTE itself.
Reading only the process PTE and stopping there misdiagnoses
shared pages as absent.

#### PTE states summarised

| State | Present bit | Where the content is | Cost of next access |
|---|---|---|---|
| Valid | Set | In RAM, in a working set | None; translation succeeds |
| Demand-zero | Clear | Nowhere; defined to be zero | Allocate and zero a frame |
| Transition | Clear | In RAM, on standby/modified list | Soft fault; no I/O |
| Pagefile | Clear | In a page-file slot | Hard fault; page-file read |
| Prototype / file | Clear | In the file, or in RAM via prototype | Depends on prototype state |
| Not committed | Clear | No such page in the VAD | Access violation |

The last row matters: not every not-present PTE is a paging opportunity.
If the VAD does not describe the address as committed or mapped,
the fault is an access violation, not a page-in.
### Page faults: what the memory manager does

#### Faults are the normal path, not an error path

Demand paging means the common way a page becomes resident is
by being touched while not resident.
A page fault is therefore a routine, high-frequency event.
The kernel trap handler for a fault passes the address and the
access type to the memory manager's fault handler,
conventionally discussed as the internal `MiAccessFault` path
and its helpers.
Whether the fault is satisfiable is decided by checking,
in order, the structures already described.

#### A fault, step by step

A simplified but faithful sequence for a user-mode read fault:

1. The processor finds a not-present or protection-violating PTE
   and raises the page-fault exception with the faulting address,
   the access type, and the instruction pointer.
2. The kernel fault handler checks the address range.
   Kernel addresses faulted from kernel mode follow stricter rules;
   an unhandled kernel fault is a bug check, not a page-in.
3. The memory manager locates the VAD covering the address.
   No covering committed VAD means an access violation is returned
   to the thread, which becomes a user-mode exception.
4. The PTE for the page is examined and classified by state:
   demand-zero, transition, pagefile, prototype, or invalid.
5. Protection is checked against the VAD and PTE state.
   A write to a read-only or copy-on-write page branches to
   protection-fault handling rather than ordinary page-in.
6. The required frame is obtained:
   from the zeroed list, by reclaiming the transition frame,
   by reading from the page file, or by reading from the mapped file.
7. The PFN entry is initialised or updated, the page is charged,
   and a working set entry is created for the owner.
8. The PTE is rewritten as a valid hardware PTE with the
   protection recorded in the software state.
9. The faulting instruction is restarted and now succeeds.

Steps 6 to 8 happen under synchronisation that other processors
and other threads can collide with, which produces the fault types below.

#### Fault types

| Fault type | Trigger | Resolution |
|---|---|---|
| Demand-zero fault | First touch of a committed private page | Take a zeroed frame; no I/O |
| Transition fault | Page is on standby or modified list | Reclaim the frame; no I/O |
| Collided fault | Another thread is already paging the same page in | Wait for the in-progress page-in, then retry |
| File-backed fault | Page belongs to a mapped file or image | Read via the section and prototype PTE |
| Pagefile fault | Private page was previously paged out | Read from the page-file slot in the software PTE |
| Protection fault | Access violates recorded protection | Copy-on-write, guard-page handling, or exception |
| Guard-page fault | Touch of a guard page | Notify once, convert guard page to normal committed page |
| Access violation | No VAD, or protection truly forbids access | Exception to the process; no page-in |

**Collided faults** are worth understanding because they look odd
in traces: a thread faults, discovers that the page is already
being brought in by another thread, blocks on an event,
and when it wakes the page is valid and the fault simply retries.
No second I/O is issued.
Collisions are normal under multithreaded startup and shared views.

**Hard versus soft faults** is the performance vocabulary for the table:

- A **soft fault** is resolved without disk I/O:
  demand-zero, transition, collided, and copy-on-write faults,
  plus faults on pages already resident in another working set
  or in the system cache.
- A **hard fault** requires reading from disk:
  a page-file read or a mapped-file read of non-resident data.

Performance Monitor's page-fault counters keep this distinction:
total faults include the soft majority, while page reads and
pages input per second expose the hard minority that costs time.

#### Copy-on-write as a protection fault

Copy-on-write (COW) is deliberately implemented as a protection fault.
A shareable page is mapped writable-in-intent but read-only in hardware,
with a copy-on-write marker in the software state.
The first write faults.
The handler sees the marker rather than a true protection violation,
allocates a private frame, copies the page, installs it as a normal
writable valid PTE in the writer's address space, and restarts.
Other processes keep the original page.
COW is examined again with section objects, where it originates.

#### Faults at elevated IRQL and in kernel mode

Kernel code cannot take an ordinary pageable fault at high IRQL.
Above the paging level, the fault handler cannot wait for I/O,
cannot acquire the resources paging requires, and may be running
in a context with no meaningful current process for user space.
The rule that follows is absolute and shapes driver design:

- Code that runs at device IRQL or in interrupt and deferred-procedure
  contexts must touch only resident, nonpaged memory.
- A pageable address touched at high IRQL is not paged in;
  it produces a bug check such as `IRQL_NOT_LESS_OR_EQUAL`
  or a page-fault-in-nonpaged-area class failure.
- Drivers that must access pageable buffers in such contexts
  lock the pages first with an MDL, as described later in this section.

User-mode faults, by contrast, are taken at a level where waiting,
I/O, and exception delivery are all available, which is why the same
not-present encoding is routine in user space and fatal in the wrong
kernel context.

#### Prefetch and clustering around a fault

The fault handler does not always bring in exactly one page.
For sequential file-backed access it may cluster reads,
bringing neighbouring pages in with the faulting page,
and the separate prefetcher (SuperFetch / SysMain lineage) uses
recorded fault patterns from earlier runs to page in working sets
before they are demanded.
Analysts reading fault traces should therefore expect:

- reads larger than 4 KB around a single faulting address
- faults that disappear on a second run because pages are in standby
- startup faults satisfied from standby with no disk activity at all

None of that changes fault semantics; it changes only how often
the expensive rows of the fault-type table are reached.

### Virtual Address Descriptors (VADs)

#### What a VAD is

For every contiguous range of virtual addresses with uniform state,
the memory manager keeps a Virtual Address Descriptor.
The user-mode-facing structure is the `MMVAD` family;
short VADs describe private memory, and longer variants add fields
for mapped views, sections, and subsections.
A VAD records intent and bookkeeping, not physical location:

| Field (conceptual) | What it records |
|---|---|
| Starting and ending VPN | The address range, in virtual page numbers |
| Left / right / parent links | Position in the process's VAD tree |
| Commit charge | Pages of commit charged to this allocation |
| Protection | The current page protection for the range |
| Type (`VadType`) | Private, mapped, image, and related kinds |
| Flags | Committed, reserved, large page, copy-on-write hints, and more |
| Section / control area pointer | For views: which section this range maps |
| First prototype PTE and offsets | For views: where in the section the view starts |

A single `VirtualAlloc` reservation usually creates one VAD.
Committing a subrange can split it.
Freeing a middle range can split it again.
Over a process lifetime the tree grows and fragments along with
the allocation history, exactly as a heap's block list would.

#### The AVL tree

VADs for a process are organised in a self-balancing AVL tree
keyed by starting address, rooted from the process object
(the `VadRoot` in the executive process structure).
Why a balanced tree rather than a list:

- Fault handling looks up the VAD for an address on every fault.
  Lookup must stay logarithmic in a process with thousands of ranges.
- Allocation must find free gaps quickly and reliably.
- Splitting, merging, and deleting ranges are local tree operations.

The balancing is invisible in normal use and very visible in tools:
a debugger walking the tree prints VADs in address order by doing
an in-order traversal, and a corrupted link can make a range
disappear from listings while its page tables still exist.
That discrepancy — page tables present, VAD absent, or the reverse —
is itself a diagnostic and, in forensic work, a classic hiding signal.

#### VadType and what it tells the reader

`VadType` classifies the range.
Exact enumeration values are build-dependent in tools' symbol files,
but the categories are stable:

| Category | Meaning |
|---|---|
| Private (`VadNone` in debugger output) | `VirtualAlloc` memory: heaps, stacks, private data |
| Mapped | A data-section view: a mapped file or shared memory |
| Image | An image-section view: an EXE or DLL |
| Pagefile-backed shared | A section backed by the page file, not a named file |
| AWE / physical | Address Windowing Extensions or direct physical mapping |
| Large page | A range backed by large pages |
| Rotate / special | Less common internal categories shown by tools |

Reading a VAD listing is the fastest way to answer structural
questions about a process:

- Where are its DLLs? Look for image VADs.
- What files does it have mapped as data? Look at mapped VADs
  and follow the control area to the file object.
- How much private committed memory does it own? Sum private VADs.
- Is there an executable private region that no image explains?
  That pattern is routine for JIT compilers and notable in
  injection analysis, because privately allocated executable memory
  is where position-independent injected code normally lives.

#### Protection inheritance and VAD protection

A VAD stores a protection value for its range.
Individual pages may deviate: `VirtualProtect` on a subrange
splits the VAD so each resulting VAD again has uniform protection,
and guard or copy-on-write state is tracked per page in PTE state.
The layering rule for analysts:

- The VAD protection is the declared intent for the range.
- The hardware PTE bits are the enforcement at this instant.
- A page can be temporarily less accessible than its VAD says,
  for example a copy-on-write page mapped read-only in hardware
  whose VAD protection is read/write.
- A page must never be more accessible than policy allows;
  where VAD and PTE disagree upward, something is wrong.

Protection inheritance also applies at creation:
a view inherits a maximum protection from its section,
which inherited a ceiling from how the section was created.
A section opened read-only cannot be viewed read/write,
no matter what protection the mapping call requests.
The failure surfaces early, at view-mapping time, not at fault time.

#### VAD operations in ordinary calls

| User / kernel call | VAD effect |
|---|---|
| `VirtualAlloc` with reserve | Create or split a VAD; mark range reserved |
| `VirtualAlloc` with commit | Update VAD commit state and charge |
| `VirtualFree` | Split, merge, or delete VADs for the range |
| `VirtualProtect` | Split VADs at the subrange boundaries; update protection |
| `MapViewOfFile` / `ZwMapViewOfSection` | Create a view VAD linked to a control area |
| `UnmapViewOfFile` / `ZwUnmapViewOfSection` | Remove the view VAD; tear down its PTEs |
| Image load | Create image VADs, typically several per image |

Kernel code reserves and commits with `ZwAllocateVirtualMemory`
and releases with `ZwFreeVirtualMemory`.
There is no `MmAllocateVirtualMemory`; the `Mm` prefix belongs to
the internal page-level machinery, while address-space reservation
for a process is an executive service reached through the `Zw`/`Nt`
interface or through internal `Mi*` routines.
Keeping that naming straight prevents a common documentation error:
invented `Mm*` allocation APIs that do not exist.

#### How debuggers and forensic tools use VAD walks

The debugger command `!vad` dumps a process's VAD tree:
start, end, level in the tree, type, protection, commit charge,
and, for views, the control area and file name where available.
`!vadump` expands the same information with per-region detail.
Typical investigative uses:

- Reconstruct the true layout of a process from a dump where
  module lists are incomplete or tampered with.
- Find mapped files that no handle table entry explains.
- Measure private commit to corroborate or refute a leak hypothesis.
- Locate the VAD for a faulting address during crash analysis
  before interpreting its PTEs.

Volatility and Rekall both implement VAD walking as a core plugin
family (`vadinfo`, `vadtree`, `vadwalk` in Volatility's naming).
In memory forensics the VAD tree is often more trustworthy than
the process's own loader lists, because it is maintained by the
memory manager for its own operation rather than by user-mode code.
The standard cross-checks are:

1. Compare image VADs against the module lists.
   An image VAD with no module entry suggests manual mapping
   or list unlinking.
2. Compare VAD ranges against page-table presence.
   A VAD claiming committed pages whose PTEs are all absent
   is normal before first touch; the reverse is not normal.
3. Compare VAD protection against PTE protection per page.
   Executable private pages receive extra scrutiny.
4. Follow mapped VADs to their file objects and names.
   A data view of a file the process has no open handle to
   is possible after handle closure and is not, alone, an anomaly.
### Section objects

#### What a section represents

A section object is the kernel's representation of something mappable:
a file's contents, an image, or pagefile-backed shared storage.
User mode meets it as a file-mapping object created by
`CreateFileMapping` and mapped by `MapViewOfFile`;
kernel and executive code use `ZwCreateSection` and
`ZwMapViewOfSection`.
Creating a section does not copy data and does not map anything.
It creates the object from which views can be mapped,
possibly many views, in many processes, at different offsets.

The internal anatomy, at the level tools expose:

| Component | Role |
|---|---|
| Section object | Size, protection ceiling, attributes; the handle target |
| Control area | Links the section to its file object and segment |
| Segment | Owns the array of prototype PTEs for the section's pages |
| Subsections | Describe runs of pages, their file offsets, and protections |
| Prototype PTEs | One per page of the section; canonical state per page |
| File object pointer | Where file-backed content is read from and written to |

An image with code, read-only data, and writable data normally has
several subsections, one per protection and backing run in the file.
A simple data file often has one.

#### File-backed versus pagefile-backed sections

| Property | File-backed section | Pagefile-backed section |
|---|---|---|
| Created from | An open file | No file; size given at creation |
| Content origin | Bytes of the file | Zeros, then whatever writers store |
| Dirty page destination | The file itself (for writable views) | Page-file slots, via prototype state |
| Typical use | Mapped files, images, shared data files | Shared memory between processes |
| Persistence | Survives process exit, in the file | Vanishes with the last reference |

Pagefile-backed sections are the standard shared-memory mechanism.
Two processes map views of the same section and communicate through
the shared physical pages; the page file is only the overflow store
for pages that are trimmed while still referenced by the section.

#### Views: mapping a window onto a section

A view maps a contiguous range of a section into one process
at a chosen base, offset, and length.
Views of the same section are independent in placement and protection
(within the section ceiling) and shared in content.
Key structural facts:

- A view need not cover the whole section, and need not start at zero.
- Two views in one process may overlap the same section pages.
- A view's VAD points at the control area and records the offset,
  letting fault handling compute which prototype PTE a page uses:
  view offset plus page index within the view.
- Unmapping a view tears down that process's PTEs for the range.
  Pages stay alive if the prototype PTE, another view, the cache,
  or a page list still references them.

#### Image sections versus data sections

| Aspect | Image section | Data section |
|---|---|---|
| Created by | The loader / image execution path | Explicit file-mapping creation |
| Subsections | One per image section header, with its protections | Usually uniform |
| Sharing model | Pages shared across all processes running the image | Shared only where views are mapped |
| Copy-on-write | Applied to writable image data such as initialised globals | Applied only to views mapped copy-on-write |
| Relocation / ASLR | Base chosen at map time; fixups are private COW pages | Not applicable |
| Write behaviour | Image file is not written through normal views | Writable views write through to the file |

The image-section model explains a familiar measurement:
loading the same DLL into fifty processes costs little extra RAM
for its code, because the code pages exist once, are described by
prototype PTEs, and appear in fifty sets of process PTEs.
What each process pays privately is its page tables, its VADs,
and any pages it dirties into copy-on-write privacy.

#### Copy-on-write mechanics, end to end

Copy-on-write lets many owners start from one page and diverge lazily.

Initial state:

- The prototype PTE describes the shared page, resident or not.
- Each mapping process has a PTE referring to the shared frame,
  installed read-only in hardware regardless of the view's
  declared write intent, with copy-on-write intent recorded.

First write by one process:

1. The write faults on the read-only hardware protection.
2. The fault handler recognises copy-on-write state rather than
   a genuine protection violation.
3. A private frame is allocated and the shared content copied.
4. The writer's PTE becomes a normal private valid PTE, writable.
5. The shared frame's reference count drops; if it reaches the point
   where only the prototype references it, it stays a section page.
6. Subsequent writes by the first writer no longer fault.

Where COW appears in practice:

- Writable data in images: each process gets private copies of
  global variables only for pages it actually modifies.
- `PAGE_WRITECOPY` views of data files: a process can edit a private
  snapshot of file pages without changing the file.
- Fork-like duplication patterns in subsystems and runtimes
  that emulate them on Windows.

Forensically, a COW page is private memory whose initial content
came from a file.
Diffing a process's writable image pages against the on-disk image
is a standard integrity check precisely because untouched COW pages
should still match the file, and modified ones enumerate themselves
by being private and dirty.

#### The cache manager's relationship to sections

File data in Windows is cached through sections.
The system cache is, structurally, a set of views of file sections
in system space, managed by the cache manager on behalf of file systems.
Consequences that matter for memory analysis:

- A file read may be satisfied by copying from a cache view,
  faulting the data in through the same prototype-PTE machinery
  as any mapped view.
- A "cached" file page and a "mapped" file page are the same
  physical page described by the same prototype PTE.
- Cache working-set accounting is separate from process accounting,
  which is why file activity can grow system cache residency
  without growing any one process's working set.

### Working sets

#### The working set list

A working set is the set of pages currently resident on behalf
of an owner.
Every process has one.
The system has several of its own: for the system cache,
for paged pool, and for kernel code, among others.

The per-process working set list is an array of working set list
entries (WSLEs), conceptually one entry per resident virtual page.
Each WSLE records, in compressed form:

| WSLE content | Purpose |
|---|---|
| Virtual page number | Which virtual page this entry describes |
| Age / access tracking | Input to trimming decisions |
| Lock state | Whether the page is locked in the working set |
| Shared-page information | Whether the page comes from a section |
| Protection-related bits | What the fault handler installed |

The list is indexed through a hash or direct mapping from virtual
address in modern implementations, so the fault handler can find
or create the entry for a page without scanning the array.
The working set list itself lives in hyperspace-mapped structures
for the owning process, which is why editing it for another process
requires the hyperspace mechanism described earlier.

Numbers an analyst meets constantly:

- **Working set size**: pages currently in the list, times page size.
- **Private working set**: resident pages not shared with other processes.
- **Shareable / shared**: resident pages that are, or actually are,
  shared through sections.
- **Peak working set**: the high-water mark since process start.

Task Manager's memory column, Performance Monitor counters, and
`GetProcessMemoryInfo` all report views of these same quantities.
Disagreements between tools are usually definitional —
private versus total, current versus peak — not errors.

#### Trimming

Physical memory is finite, so residency is continuously revoked.
**Trimming** removes pages from a working set.
A trimmed page is not destroyed:

1. Its WSLE is removed and its PTE becomes a transition PTE
   (or a software PTE pointing at the prototype, for shared pages).
2. If the page is clean, its frame goes to the standby list.
3. If the page is dirty and private, it is written to the page file
   by the modified page writer and then goes to standby,
   or it waits on the modified list until written.
4. The frame keeps its content until reused, so a quick re-reference
   is a soft fault with no I/O.

Trimming is driven by memory pressure and by policy:

- When free memory falls, the balance set manager wakes and
  directs working sets to give up pages.
- Aging uses the accessed bit: pages not touched since the last
  scan are preferred victims; touched pages earn reprieves.
- A process can volunteer with `EmptyWorkingSet`, and the system
  trims aggressively on events such as minimisation of a
  foreground application, which is a policy choice, not a leak.
- Locked pages are exempt; a page locked in a working set by
  `VirtualLock` or by a driver stays until unlocked.

A trimmed working set that regrows on next use is normal behaviour.
The pathological pattern is thrashing: trim and hard-fault cycles
fast enough that the process spends its time waiting on paging I/O.
Its signature is high hard-fault rate with low CPU, and the cure is
more RAM, less concurrent commit, or a smaller resident footprint —
not a working-set setting.

#### Working set quotas, structurally

Processes have minimum and maximum working set sizes,
settable through `SetProcessWorkingSetSize` and job objects.
Their structural role is narrower than folklore suggests:

- The **minimum** is a guarantee the trimmer tries to honour
  for an active process under pressure.
- The **maximum** is a cap the fault handler enforces:
  a process at its maximum must give up a page to bring one in.
- Default limits are soft and system-managed; on a machine with
  abundant memory, working sets grow well beyond their minimums
  because standby-backed growth costs nothing until pressure arrives.
- Hard limits via job objects change fault behaviour directly
  and can induce thrashing inside the job while the machine
  still shows free memory.

Quotas ration residency, not commit.
A process can commit far more than its maximum working set;
it simply cannot have it all resident at once.

#### System working sets

Kernel residency is accounted in system working sets.
The same trim and fault machinery applies to pageable kernel code
and paged pool, with the system cache as the largest participant.
When tools report a huge "system" working set on a file server,
they are usually reporting cache residency: file pages held in
the cache working set, most of them also reachable as standby
when trimmed, and all of them reclaimable under pressure.
### Page lists

#### One frame, one list

At any instant, every physical page frame is in exactly one state,
and most states correspond to membership in a system page list.
The lists are threaded through the PFN database entries.

| List / state | Content of the frames | How a frame leaves |
|---|---|---|
| Zeroed | Pages already scrubbed to zero | Taken for demand-zero and other allocations needing zero |
| Free | Available pages whose content is stale | Taken for allocations; must be zeroed before user exposure |
| Standby | Clean pages removed from working sets, content intact | Reclaimed by owner (soft fault) or repurposed after zeroing as needed |
| Modified | Dirty pages removed from working sets, not yet written | Written by the modified page writer, then moved to standby |
| Modified no-write | Dirty pages whose write is deferred or not applicable | Returned to modified handling when writing becomes possible |
| Bad | Frames diagnosed as faulty hardware | Never reused for ordinary allocation |
| Active / valid | Pages in a working set | Trimmed, freed, or written out |
| Transition | Umbrella state for frames between working set and reuse | Resolved by soft fault, write-out, or repurposing |

The distinction between zeroed and free exists for two reasons:
security and speed.
A page handed to user mode or used for sensitive kernel state
must not leak a previous owner's bytes, so it must be zeroed first.
Zeroing eagerly, on an idle-priority zero page thread, keeps a
stock of ready pages so allocations rarely pay the cost inline.
An allocation that cannot wait takes a free page and zeroes it itself.

#### The standby list as cache

The standby list is the system's page cache in the broadest sense.
Every clean page ever trimmed — process pages, image pages,
file-cache pages — lands here with its content and its identity
(recorded in its PFN entry) intact.

Reading the memory counters with this in mind:

- "Available" memory in modern tools is essentially
  zeroed + free + standby: memory that can be reallocated
  immediately or after trivial work.
- A machine showing little "free" memory but much standby is
  not out of memory; it is using spare RAM as a cache.
- Repurposing a standby frame destroys its old identity.
  The previous owner's PTE, if still in transition, must be
  invalidated as part of reuse, which is why reuse includes
  bookkeeping beyond simply taking the frame.
- Standby is organised in priority classes.
  Pages from processes and purposes with lower priority are
  repurposed first; memory assigned a low standby priority,
  for example by `OfferVirtualMemory` or by background tasks,
  is explicitly marked as the first to go.

SuperFetch / SysMain builds on standby: it records which pages
an application faulted in previously and prepoulates standby
with them at launch or in advance, converting future hard faults
into soft faults or into no faults at all.

#### The modified page writer

Dirty private pages cannot be discarded; their content exists
only in RAM and in the promise of a page-file slot.
The modified page writer is the system thread that:

- scans the modified list when memory is needed or periodically
- allocates page-file space for pages that do not have it yet
- writes clusters of modified pages out asynchronously
- moves written frames to the standby list, now clean,
  with their PTEs updated to pagefile software PTEs

Mapped-file dirty pages follow the parallel path through the
cache manager and file systems, written to their files by the
mapped page writer mechanisms rather than to the page file.
A shutdown or crash with a long modified list is lost work
in both cases, which is one reason uncontrolled power loss
corrupts exactly the data that looked safely "in memory".
### The PFN database

#### One entry per physical page

The Page Frame Number database is an array with one entry,
an `MMPFN`, for every physical page frame in the machine.
The index into the array is the frame number itself:
entry *N* describes physical page *N*.
It is built at boot from the firmware memory map and sized
in proportion to installed RAM.

Conceptual contents of an entry:

| Field (conceptual) | What it records |
|---|---|
| List linkage | Flink/blink or equivalent for the page list it sits on |
| PTE pointer | Address of the PTE that maps this page (the "PTE back-pointer") |
| Reference count | How many valid mappings / pins currently reference the page |
| Share count | How many process PTEs map the page as valid |
| Page state / type | Active, standby, modified, free, zeroed, bad, ROM, and related |
| Original PTE contents | The software PTE to restore or consult for non-active pages |
| Flags | Dirty tracking, write-in-progress, cache attributes, and more |

Exact layout is internal and varies by build and architecture;
symbol files and forensic frameworks carry per-build definitions.
The semantics, however, are stable enough to reason with.

Three fields do most of the analytical work:

- The **PTE back-pointer** turns a physical page into the virtual
  address that maps it, in the owning address space.
  It is the foundation of physical-to-virtual attribution.
- The **share and reference counts** distinguish a page mapped by
  many processes from a page merely kept alive by the system.
  A page with a share count of zero that is on standby is cache;
  the same page with a high share count is live shared data.
- The **original PTE** preserves, for a non-resident page,
  the software state the fault handler needs.
  For section pages it leads back to the prototype PTE,
  and through it to the file and offset.

#### PFN states and transitions

A frame's life is a loop through the states already listed:
free or zeroed, then active on allocation and fault-in,
then transition to standby or modified on trim,
then either soft-faulted back to active or repurposed to a new owner.
The PFN entry is rewritten at each transition.
Two invariants hold throughout:

- An active page has a working set entry and a valid PTE somewhere.
- A standby or modified page has no valid PTE, but its PFN entry
  still knows what it was, until the moment of repurposing.

#### What forensic analysis reads from the PFN database

Volatility's and Rekall's PFN-oriented plugins exist because
the PFN database answers questions no process structure can:

- **Attribution**: given a physical offset in an acquired image,
  which process, file, or section did this page belong to?
- **Enumeration of the unmapped**: standby and modified pages
  belong to no valid mapping, yet carry recoverable content.
  PFN state is how tools find and classify them.
- **File recovery**: a standby page whose original PTE resolves
  to a prototype PTE yields a file name and file offset,
  letting a tool rebuild file content from RAM alone.
- **Consistency checks**: a page claimed active whose PFN entry
  says free, or counts that disagree with page tables,
  indicates corruption or tampering.
- **Pool and kernel attribution**: kernel allocations are pages too;
  PFN type information helps separate pool, image, and page-table
  pages during kernel memory analysis.

The limits are equally structural.
The PFN database describes the moment of acquisition only,
its layout must match the exact build that produced the image,
and a page repurposed before acquisition leaves no trace of
its previous owner in its PFN entry.
Claims beyond those limits are interpretation, not readout.


### Memory compression and page combining

#### The compression store

Since Windows 10, trimmed pages have an intermediate destination
besides the page file: the **memory compression store**.
Instead of writing a cold private page out, the memory manager
can compress it and keep the compressed bytes in RAM,
in a store owned by the **Memory Compression** process —
the process Task Manager shows under that name, whose working set
is largely this store rather than ordinary application memory.

The trade is CPU for I/O and capacity:

| Aspect | Page file write | Compression |
|---|---|---|
| Medium | Disk | RAM, at a fraction of the original size |
| Cost | I/O latency, disk wear | Compression and decompression CPU |
| Recovery | Hard fault, disk read | Decompress on fault; no disk I/O |
| Capacity effect | Frees the whole frame | Frees part of the frame's worth of space |

Faulting a compressed page back reverses the process:
the store locates the compressed unit, decompresses it into
a fresh frame, and the page re-enters the owner's working set.
Pages that stay cold can still be written to the page file later;
compression is a tier, not a replacement for paging.
For analysis, the consequence is that a process's true footprint
is its working set plus its share of compressed store,
and its pages in a raw RAM image may be present only in
compressed form, which acquisition tools must decompress
using the store's own bookkeeping to recover.

#### Page combining

**Page combining** attacks a different waste: many frames holding
identical content, classically the zero-rich or duplicated pages
of many similar processes and virtual machines.
A system thread periodically samples candidate pages, hashes and
compares them, and where contents are identical, merges them into
one shared frame mapped copy-on-write into each former owner.
If any owner writes, the COW fault described earlier gives it
a private copy again, so combining is transparent and safe.
The saving is real but workload-dependent; the mechanism matters
to analysts mainly because it explains pages whose share counts
and sharing relationships look section-like despite being private.

### Large pages, AWE, and NUMA

#### Large pages

Where the PD or PDPT entry's large-page bit ends the walk early,
one entry maps 2 MB or 1 GB with one TLB entry.
Benefits are TLB reach and fewer page-table pages; costs are structural:

- Allocation needs a physically contiguous, suitably aligned run,
  so large pages are typically reserved early and can fail under
  fragmentation where 4 KB allocation would succeed.
- The whole large page is one unit for residency and protection;
  there is no per-4 KB faulting, trimming, or copy-on-write inside it.
- User allocation goes through `VirtualAlloc` with
  `MEM_COMMIT | MEM_LARGE_PAGES` and requires the
  lock-pages-in-memory privilege (`SeLockMemoryPrivilege`).

Databases and JVM-class workloads are the usual consumers.
For everyone else, transparent efficiency comes from the ordinary
path plus, on the system side, large-page use inside pool and
image mapping where Windows chooses it internally.

#### Address Windowing Extensions (AWE)

AWE is a legacy mechanism from the 32-bit era that remains
structurally instructive.
`AllocateUserPhysicalPages` allocates physical pages directly,
and `MapUserPhysicalPages` windows them into a reserved virtual
range, letting a process reach more RAM than its address space
could map at once by remapping the window.
On x64 the address space is large enough that new designs map
memory directly instead, but AWE regions still appear as a VAD
type, still require the lock-memory privilege, and their pages
are non-pageable for as long as they are allocated.

#### NUMA, structurally

On a Non-Uniform Memory Access machine, RAM is divided into nodes,
each closest to a subset of processors.
Access to a local node is faster than to a remote node.
The memory manager's structural responses are:

- Prefer allocating a faulting thread's pages from its ideal node.
- Track page locality in PFN-adjacent node information, so tools
  and the balancer know where frames physically live.
- Expose topology through APIs such as `GetNumaHighestNodeNumber`
  and NUMA-aware allocation flags, so large applications can
  place threads and memory together.
- Migrate or interleave only where policy or explicit requests
  call for it; NUMA awareness is preference, not a guarantee.

NUMA changes which frame satisfies an allocation, not the VAD,
PTE, or section semantics built on top of it.

### Pool: the kernel's heap

Kernel components do not use process heaps.
They allocate from **pool**, the kernel's own heap,
in two flavours divided by one property: pageability.

| Pool | Pageable? | Used for | Allocation entry points |
|---|---|---|---|
| Nonpaged pool | No; always resident | IRQL-sensitive state, DMA-adjacent buffers, spin-lock-protected data, MDLs themselves | `ExAllocatePool2` / `ExAllocatePoolWithTag` with nonpaged types |
| Paged pool | Yes | Kernel data touched only at levels where paging is legal | Same APIs with paged types |

Every pool allocation carries a four-byte **tag** chosen by the caller.
Tags are the kernel's allocation accounting: debugger commands
such as `!pool` and `!poolused` group live allocations by tag,
which is how a leaking driver is usually identified —
one tag growing without bound across a workload.
Pool pages are ordinary physical pages with PFN entries marked
for pool use, carved into allocations by the pool manager,
which is built on the same page lists and fault machinery
as everything else in this section.
Pool internals — lookasides, allocation granularity, NX pool,
special pool, and verifier instrumentation — belong to the
driver-development treatment and are deliberately only framed here.

### MDLs and locking pages

#### Why drivers lock pages

A user buffer is pageable and described in one process's addresses.
A device, or a driver at high IRQL, needs the opposite:
the actual physical pages, guaranteed resident, addressable safely.
The **Memory Descriptor List** is the structure that provides that.
An MDL describes the physical pages behind a virtual range:
it records the starting virtual address and byte offset,
the length, flags describing its state, the owning process
where relevant, and an array of the page frame numbers involved.

#### MmProbeAndLockPages and the MDL lifecycle

The canonical sequence for a driver handling a user buffer
handed down with buffered or direct I/O is:

1. `IoAllocateMdl` creates an MDL describing the virtual range.
2. `MmProbeAndLockPages` validates the range in the caller's
   context — probing for the requested read or write access,
   which may itself fault pages in — and then locks the pages:
   their reference counts rise and they cannot be trimmed away.
3. `MmGetSystemAddressForMdlSafe` maps the locked pages into
   system space, giving the driver a kernel virtual address
   valid at any IRQL and in any process context.
4. The device or driver uses the physical frames from the MDL,
   or the mapped system address, for the transfer.
5. `MmUnlockPages` releases the lock, and `IoFreeMdl` frees the MDL.

Relevant MDL flags, conceptually:

| Flag / state | Meaning |
|---|---|
| Mapped to system VA | A system-space mapping exists for these pages |
| Pages locked | Frames are pinned; trimming cannot take them |
| Source is nonpaged pool | The described memory was already nonpaged |
| Partial MDL | Describes a subrange of a larger locked range |
| I/O page read / write marks | Records the direction of the completed transfer |

Skipping the probe is a security bug class of its own:
an unprobed user address can be an invalid or hostile pointer,
and touching it in kernel context converts a user error into
a system crash or an exploitable privilege boundary crossing.
Locking is also not free or unlimited — locked pages are removed
from the pageable economy, which is why `VirtualLock` in user mode
and MDL locking in drivers are both quota- and privilege-sensitive.
MDLs close the loop of this section: they are the mechanism by which
the rest of the kernel and its drivers borrow the memory manager's
guarantees — residency, translation, and physical identity —
for memory the memory manager would otherwise be free to page.

#### References for this section

- Pavel Yosifovich, Alex Ionescu, Mark E. Russinovich, and David A. Solomon, *Windows Internals, Part 1* (7th edition, Microsoft Press) — memory management chapter: virtual address space, page tables, VADs, sections, working sets, page lists, and the PFN database.
- Mark E. Russinovich, David A. Solomon, and Alex Ionescu, *Windows Internals, Part 1* (6th edition, Microsoft Press) — memory management chapter, for the earlier x64 layout and software PTE treatment.
- Microsoft Learn, "Memory Management" documentation family — virtual memory, page files, working sets, large pages, AWE, and NUMA support articles.
- Microsoft Learn, Windows Hardware Developer documentation — `MmProbeAndLockPages`, `IoAllocateMdl`, `MmGetSystemAddressForMdlSafe`, `ExAllocatePool2`, and the MDL reference pages.
- Andrea Allievi, public Windows memory-management research and blog posts on the Windows memory manager, prototype PTEs, and page-table internals.
- The Volatility Foundation, *Volatility 3* documentation — VAD, PFN (`pfn` / `scan` and related plugins), and process memory plugins.
- Rekall Memory Forensic Framework documentation — PFN database and VAD analysis plugins.

## Deep dive: process and thread internals

Windows does not treat a process as a single flat object. A process is a
container built from a small set of cooperating kernel objects, a user-mode
environment block that the loader maintains, and one or more thread objects
that actually execute. The executive process object (`EPROCESS`) and its
embedded kernel process object (`KPROCESS`) live in kernel memory. The
Process Environment Block (PEB) lives in user memory, inside the address
space it describes. Each thread mirrors that split: an executive thread
object (`ETHREAD`) with an embedded kernel thread object (`KTHREAD`) in
kernel memory, and a Thread Environment Block (TEB) in user memory.

The split explains visibility (PEB/TEB are reachable without a privilege
transition; `EPROCESS`/`ETHREAD` require kernel access), lifetime (kernel
fields link, account, and schedule; user-mode fields let the loader, heap
manager, and Win32 work without constant syscalls), and failure modes
(corruption almost always sits in one of these four structures or their
lists). This section stays at field-group level: offsets and field order
change between releases and builds, while the groups are stable. Geoff
Chappell's research documents how fields have moved; Windows Internals
explains why the groups exist. Neither replaces checking the target build.

### EPROCESS and KPROCESS: the process as a kernel object

`EPROCESS` is the executive layer of the process object. `KPROCESS`, also
called the Process Control Block (PCB) in older literature, is embedded as
the first major member of `EPROCESS` and is the part the kernel's dispatcher
and memory manager work with directly. When documentation or a debugger
extension such as `!process` prints a process, it is walking this pair.

The distinction is architectural, not cosmetic:

| Layer | Object | Residence | Primary consumers |
| --- | --- | --- | --- |
| Executive | `EPROCESS` | Kernel (system / paged pool) | Process manager, security reference monitor, I/O manager, object manager |
| Kernel | `KPROCESS` (embedded) | Inside `EPROCESS` | Dispatcher, memory manager, balance set manager |
| User projection | PEB | User address space | Loader (`ntdll`), heap manager, Win32 client code |
| Handle view | Process handle table entry | Object manager | Any component holding a handle to the process |

#### The dispatcher header and object scaffolding

`KPROCESS` begins with a dispatcher header (`DISPATCHER_HEADER`). That
header is what makes a process waitable. A thread can wait on a process
object; when the last thread exits and the process enters its rundown path,
the header is signaled and waiters are released. The header records, at
group level:

- The object type and signal state.
- The wait list head that links `KWAIT_BLOCK` structures for threads
  currently waiting on the process.
- Size and alignment bookkeeping shared by all dispatcher objects (events,
  mutexes, semaphores, timers, threads, and processes share this shape).

Around the header, `EPROCESS` carries the ordinary object-manager
scaffolding: a pointer to the process's object table, creation and exit
bookkeeping, and the links that place the process on the active process
list (`PsActiveProcessHead`). The active process list is a doubly linked
list threaded through `EPROCESS`. Task Manager, `!process 0 0`, and process
notification callbacks all ultimately enumerate processes through this list
or through the handle table of the System process; a process that has been
unlinked from the list is invisible to list-based enumeration, which is
why rootkit literature focuses on it and why cross-view enumeration
(handle scans, thread scans, pool scans) exists as a countermeasure.

#### Memory management field group

The largest field group in `KPROCESS`/`EPROCESS` serves the memory manager:

| Field group | What it records | Why it exists |
| --- | --- | --- |
| Directory table base | Physical address of the top-level page table (and, on x64 with KVAS, the user/kernel pair) | Loaded into the hardware page-table register on a context switch to this process |
| Working set list pointer | Pointer to the working set list (`MMWSL`) for the address space | Tracks which virtual pages are resident, their ages, and fault history |
| Working set size / quota fields | Current size, minimum, maximum, and fault counts | Input to working set trimming and expansion decisions |
| Page fault / VM counters | Cumulative page fault count, peak working set, virtual size, peak virtual size | Performance counters and `PROCESS_MEMORY_COUNTERS` are projected from here |
| Vad root | Root of the Virtual Address Descriptor tree (an AVL tree in modern builds, `RTL_AVL_TREE` / `_MMVAD` root) | Every committed, reserved, and mapped region in the process is a node; `VirtualQuery` walks this tree |
| Address creation / working set locks | Push locks and mutexes guarding the VAD tree and working set | Serialise concurrent faults, allocations, and trimming |
| Clone / fork bookkeeping | Fields used when an address space is copied or shared (section creation, `NtCreateProcess` legacy paths) | Coordinates copy-on-write setup between parent and child address spaces |

1. A context switch is, at its core, a page-table switch plus a thread
   switch. The directory table base in `KPROCESS` is the value the
   scheduler's swap-context path installs. Kernel Virtual Address Shadow
   (KVAS, the Meltdown mitigation) doubled this bookkeeping: there are
   separate user and kernel directory bases, and the swap path chooses
   based on the transition being performed.
2. Private memory accounting is not stored per allocation. It is derived:
   the VAD tree says what exists, page table entries say what is resident
   or committed, and the counters in `EPROCESS` are running totals the
   memory manager maintains as pages move between states.
3. Working set trimming is a per-process decision driven by these fields.
   The balance set manager (covered in the scheduling section) reads the
   size, quota, and age information here when it decides which working
   sets to shrink under memory pressure.

#### Thread list heads

A process owns its threads by list, not by array. `KPROCESS` and
`EPROCESS` together maintain:

- The ready / thread list head in `KPROCESS` that links the `KTHREAD`
  blocks of all threads belonging to the process. The dispatcher uses this
  linkage for process-wide operations such as suspending the process.
- The thread list head in `EPROCESS` (`ThreadListHead`) that links the
  `ETHREAD` blocks. Executive components — the debugger, the process
  manager's exit path, `PspExitProcess` — walk this list.
- The count of active threads, the count of threads currently in rundown,
  and the process exit flag that prevents new threads from being created
  once exit has begun.

#### Quota block

Every process is charged against quotas through a quota block
(`EPROCESS_QUOTA_BLOCK`). The block records charges for:

- Paged pool.
- Nonpaged pool.
- Pagefile (commit charge).
- Optionally, per-process CPU and other extended quota entries in the
  extended quota block used by newer accounting paths.

#### Identity, image name, and session linkage

The identity field group in `EPROCESS` records:

| Field group | Content |
| --- | --- |
| Process ID | The client ID's process component (`UniqueProcessId`); handles and PIDs share a namespace managed by the object manager / `PspCidTable` |
| Parent process ID | Recorded at creation; informational after the parent exits — it is not a live link and is not reparented |
| Image file name | A short (historically 15-character) ANSI name of the image, used for fast display and matching; it is truncated and is *not* the full path |
| Full image path data | Maintained through the process parameters in the PEB and through audit / SeAudit fields in `EPROCESS` for security logging |
| Session ID and session pointer | Which session the process belongs to; session 0 isolation means services and interactive users never share a session |
| Console / subsystem linkage | Pointer to the Windows subsystem process registration (`CSR_PROCESS` on the user side) for Win32 processes |
| Wow64 pointer | Pointer to the WOW64 process structure when the process is a 32-bit process on 64-bit Windows; `NULL` for native processes |

#### Protection, signing, and mitigation state

Modern `EPROCESS` builds carry a protection field group that older
documentation does not show:

- The protection level (`PS_PROTECTION`): a type and signer pair that
  encodes Protected Process Light (PPL) state — for example a process
  signed as an anti-malware service runs at a signer level that prevents
  even administrative processes from opening it with write access unless
  they carry an equal or higher signer level. Access checks consult this
  group in `Obp` and in the process manager's open paths.
- The signature level and section signature level fields, populated from
  code integrity verification of the main image.
- Flags recording whether the process is a protected process, whether it
  is a Pico process (the substrate used by Windows Subsystem for Linux v1),
  and whether it has been flagged as a critical process whose termination
  bugchecks the system (`KeBugCheckEx` with `CRITICAL_PROCESS_DIED` when a
  critical process such as `csrss.exe` or `smhost`-class components exits
  unexpectedly).
- The mitigation flags group, which mirrors the process mitigation policies
  set at creation or by `SetProcessMitigationPolicy` (see the mitigation
  attribute section at the end of this block). The kernel copy is
  authoritative for enforcement; the PEB-visible copy is a projection.

#### Locks and synchronisation in EPROCESS

`EPROCESS` is guarded by several distinct locks, and confusing them causes
real deadlocks in driver code:

| Lock | Protects | Notes |
| --- | --- | --- |
| Process push lock (`ProcessLock`) | General executive fields: thread list changes, handle table pointer swaps, many identity fields | Push locks allow shared/exclusive acquisition; heavily used on create/exit paths |
| Address space lock(s) | VAD tree and working set structures (in the memory management group) | Taken by the memory manager, not by general executive code |
| Rundown protection (`EX_RUNDOWN_REF`) | Keeps the process object alive while external components hold references during exit | Acquire fails once rundown has begun; the canonical "is this process still usable" test |
| Token / security locks | Token pointer swaps (for example during token assignment) | Rarely taken outside security paths |

#### Creation and exit status

The exit status field in `EPROCESS` holds the process's final
`NTSTATUS`-shaped exit code once termination begins. Before exit it holds
a pending sentinel (`STATUS_PENDING`). `GetExitCodeProcess` in user mode is
a projection of this field, which is why a still-running process reports
`STILL_ACTIVE` (the user-mode name for the same sentinel value, 259) and
why a process terminated by an unhandled exception reports the exception
code rather than zero. The field group around it records exit time, the
"delete on close" / object destruction state, and the flags that drive
whether the object is kept alive purely because handles remain open: a
process object survives its own exit until the last handle and the last
pointer reference are released, even though no thread in it will ever run
again.

### ETHREAD and KTHREAD: the thread as a schedulable unit

If `EPROCESS` is a container, `ETHREAD` is the unit of execution. Only
threads are scheduled; processes never run. `KTHREAD` is the embedded
kernel thread object at the start of `ETHREAD`, and it is the object the
dispatcher queues manipulate.

#### Dispatcher header and scheduling group

Like `KPROCESS`, `KTHREAD` begins with a `DISPATCHER_HEADER`. A thread is
waitable: waiting on a thread handle waits for the thread to terminate, at
which point the header is signaled. The scheduling field group in
`KTHREAD` is the largest group and includes:

- Current and base priority, priority decrement counters, and the quantum
  remaining for the current turn on a processor (detailed in the
  scheduling section).
- Thread state (see the state table below).
- Wait reason and wait mode recorded while the thread is blocked, which is
  what diagnostic tools display as the reason a thread is waiting.
- Pointers linking the thread into a ready queue, a wait queue, or the
  per-processor running slot — a thread is on exactly one dispatcher list
  at a time, and the state field says which.
- Affinity masks (group-relative on systems with more than 64 processors):
  the user affinity set by `SetThreadAffinityMask`, the system affinity,
  and the current effective affinity.
- Ideal processor and ideal node numbers, used as placement hints.
- Kernel stack pointers: current kernel stack pointer, initial kernel
  stack, and kernel stack limit. Each thread owns a kernel stack; the
  swap-context path switches to it.
- The trap frame pointer and saved exception state used when returning to
  user mode or delivering exceptions.

#### Thread states

The dispatcher state recorded in `KTHREAD` takes a small set of values.
Names below are the conceptual states used by Windows Internals and by
debugger output; the numeric encoding is an implementation detail.

| State | Meaning |
| --- | --- |
| Initialized | The thread object exists but has never been queued |
| Ready | The thread can run and is on a ready queue, waiting for a processor |
| Deferred Ready | The thread was made ready on a path that deferred final queue selection (used during processor selection optimisation) |
| Standby | The thread has been selected to run next on a specific processor but has not yet been swapped in |
| Running | The thread is executing on a processor |
| Waiting | The thread is blocked on dispatcher objects, a push lock, I/O completion, or another waitable construct |
| Transition | The thread is ready in principle but its kernel stack is paged out / being made resident; it cannot be swapped in until the stack arrives |
| Terminated | The thread has finished execution and is in rundown |
| Gate Waiting | A fast, specialised wait used by keyed-event / gate objects in specific synchronisation paths |

#### Wait blocks

When a thread waits on one or more objects, the wait is materialised as
wait blocks (`KWAIT_BLOCK`):

- A small number of wait blocks are embedded in `KTHREAD` itself (enough
  for the common single-object and few-object waits).
- Waits on many objects allocate an additional wait block array from pool.
- Each wait block links the thread to one dispatcher object's wait list,
  records the wait key (which object in a multi-object wait satisfied the
  wait), and carries the timeout linkage when the wait has a deadline.

#### APC queues in KTHREAD

`KTHREAD` owns the APC state for the thread. The field group includes:

| Field group | Content |
| --- | --- |
| Kernel APC queue | Queue head for kernel-mode APCs pending for this thread |
| User APC queue | Queue head for user-mode APCs pending for this thread |
| APC state structures | Two `KAPC_STATE` contexts: the thread's own (attached-process index 0) and the saved state used while the thread is attached to another process with `KeStackAttachProcess` |
| APC disable counts | Kernel APC disable count and the combined APC-disable / special-APC-disable counters; when non-zero, the corresponding APC class is not delivered |
| APC pending flags | Bits recording that a kernel APC, user APC, or special kernel APC is pending, so the return-to-user and wait-exit paths can test delivery cheaply |
| Alerted flags | Per-mode alerted state set by alerting the thread, forcing alertable waits to complete |

#### Trap frame, exception, and service state

`ETHREAD`/`KTHREAD` carry the machinery for crossing between user and
kernel mode:

- A pointer to the current trap frame (`KTRAP_FRAME`) built when the
  thread entered the kernel via syscall, interrupt, or exception. The
  frame holds the saved user-mode register context that the return path
  restores.
- The previous mode (UserMode or KernelMode) of the current request, which
  access checks and probe checks consult (`ProbeForRead` /
  `ProbeForWrite` behaviour depends on it).
- System service number and argument state during a syscall, used by the
  service dispatch path and by tracing.
- Exception list and debugging state on the executive side, complementing
  the user-mode exception list in the TEB.
- The thread's I/O pending state: a list head for IRPs issued by this
  thread and not yet completed, which is how the I/O manager cancels I/O
  on thread termination and how `!thread` can show outstanding requests.

#### Impersonation information

Impersonation is thread-scoped because access checks are thread-scoped.
`ETHREAD` holds a pointer to impersonation information
(`PS_IMPERSONATION_INFORMATION`) when the thread is impersonating; the
structure records:

| Element | Meaning |
| --- | --- |
| Token pointer | The access token object being impersonated (a reference, not a copy) |
| Copy-on-open flag | Whether the token was copied on open and must not propagate |
| Effective-only flag | Whether only the effective portion of the token applies |
| Impersonation level | SecurityAnonymous, SecurityIdentification, SecurityImpersonation, or SecurityDelegation |

- **Create info and exit status:** creation time, exit time, exit status,
  and the start address recorded at creation (the recorded start address
  is the thread's initial routine as seen by the kernel; it is not
  guaranteed to be the user's function for threads created through the
  thread pool or the CRT, which wrap the real start routine).
- **Rundown protection:** an `EX_RUNDOWN_REF` guarding the thread object
  during termination, used the same way as the process equivalent.
- **Termination port / APC linkage:** the structures used to notify
  registered termination observers and to run thread rundown APCs.
- **Cross-thread flags:** a dense flags group recording facts such as
  whether the thread is a system thread, whether it is being terminated,
  whether it has an associated I/O completion port activity, and whether
  hard errors are enabled for it.
- **Same-thread passages counters:** passive/APC-level passage accounting
  used by executive fast paths (for example in the object and I/O
  managers) to avoid re-validating state within one thread's operation.

### The Process Environment Block (PEB)

The PEB is a single page-sized (historically) user-mode structure, allocated
by the memory manager during process creation, initialised by the kernel
and then by the user-mode loader in `ntdll`. It is mapped into the
process's own address space at an address the kernel chooses; the address
is stored in `EPROCESS` (the `Peb` pointer) and, on x64, is also reachable
from the TEB (the TEB's process-environment-block pointer field), which is
how user-mode code finds it without a syscall.

#### How user-mode code reaches the PEB

There are three canonical routes, and each audience uses a different one:

1. **Win32 / CRT code** calls documented or semi-documented helpers:
   `NtCurrentPeb()` (an `ntdll` inline that reads the TEB pointer field),
   or simply never touches the PEB directly and uses APIs
   (`GetModuleHandle`, `GetCommandLine`) that read it internally.
2. **Debuggers and systems tools** read the PEB of *another* process with
   `NtQueryInformationProcess` using `ProcessBasicInformation`, which
   returns the PEB base address in the target, followed by
   `ReadProcessMemory`. This is exactly how a debugger initialises its
   view of a debuggee's loaded modules before loader notifications arrive.
3. **Position-independent code (shellcode, injected stubs, packer stubs)**
   walks from a register anchor. On x86 the anchor is `FS:[0x30]` (the
   TEB's PEB pointer via the FS segment). On x64 it is `GS:[0x60]`. From
   the PEB, the walk continues into the loader data to enumerate modules
   and resolve exports by hash, avoiding any import table. The technique
   works because the PEB address is available at a fixed segment offset in
   every thread, including a thread the shellcode is running on that it
   did not create.

```c
PROCESS_BASIC_INFORMATION pbi = { 0 };
NTSTATUS status = NtQueryInformationProcess(
    processHandle, ProcessBasicInformation,
    &pbi, sizeof(pbi), NULL);
if (NT_SUCCESS(status)) {
    // pbi.PebBaseAddress is the PEB in the *target* address space.
    PEB remotePeb = { 0 };
    SIZE_T read = 0;
    ReadProcessMemory(processHandle, pbi.PebBaseAddress,
                      &remotePeb, sizeof(remotePeb), &read);
    // remotePeb.ImageBaseAddress, remotePeb.Ldr, etc. are now usable
    // as remote addresses for further reads.
}
```

And the segment-anchor route, shown as compiler intrinsics rather than
raw assembly because that is how modern in-process code expresses it:

```c
// x64: GS base points at the current thread's TEB.
PPEB peb = (PPEB)__readgsqword(0x60);
// x86 equivalent: (PPEB)__readfsdword(0x30);
void *imageBase = peb->ImageBaseAddress;
```

#### Major PEB field groups

| Field group | Representative members (by name) | Purpose |
| --- | --- | --- |
| Debugger / inheritance flags | `BeingDebugged`, `InheritedAddressSpace`, `ReadImageFileExecOptions` | `BeingDebugged` is a byte the kernel sets when a debugger is attached; `CheckRemoteDebuggerPresent` and `IsDebuggerPresent` read it (the latter reads the current process's own byte directly) |
| Image identity | `ImageBaseAddress`, `ImageUsesLargePages` and related flag bits | The preferred/actual load address of the main executable; the loader's anchor for relocations of the main image |
| Loader data | `Ldr` (pointer to `PEB_LDR_DATA`) | Heads the three module lists (see below) |
| Process parameters | `ProcessParameters` (pointer to `RTL_USER_PROCESS_PARAMETERS`) | Command line, image path name, current directory, environment block pointer, window title, desktop info, standard handles |
| Subsystem / session data | `SessionId`, `ProcessInSession` / session pointer fields | Session identity mirrored from the kernel object for user-mode consumers |
| Heap state | `NumberOfHeaps`, `MaximumNumberOfHeaps`, `ProcessHeaps` (array of heap handles), default heap pointer fields | The heap manager's per-process registry; `GetProcessHeaps` projects this array |
| Heap flags / NT global flag | `NtGlobalFlag`, `ProcessHeap` flags group | `NtGlobalFlag` bits enable heap tail checking, free checking, page heap, and loader debugging features; set from the registry `GlobalFlag` value and by debuggers / Application Verifier |
| Critical section timeout | `CriticalSectionTimeout` (a `LARGE_INTEGER`) | Default spin/timeout behaviour source for critical sections created without explicit tuning |
| TLS state | `TlsBitmap`, `TlsBitmapBits`, `TlsExpansionBitmap` and expansion bits | Bitmaps allocating thread-local-storage slot indices for the process (see the TLS discussion below) |
| API set map | `ApiSetMap` (pointer to the API set schema mapping) | The resolved API-set contract-to-host mapping for this process, built by the API-set resolver during process initialisation |
| Shim / appcompat data | `pShimData`, `AppCompatInfo`, compatibility flag groups | Pointers to the application-compatibility database state applied to this process |
| Activation context | `ActivationContextData`, `ProcessActivCtx` related fields | The process-default activation context (manifest-derived) that threads inherit |
| Locale / code page data | `AnsiCodePageData`, `OemCodePageData`, `UnicodeCaseTableData` | Pointers to the NLS tables mapped into the process |
| Environment / timing | `NumberOfProcessors`-adjacent fields, cookie pointer (`ProcessCookie` usage), timing fields | Miscellaneous per-process constants initialised once |
| Tracing / WER / misc pointers | `WerRegistrationData`, tracing and fault-handling pointers | Registration blocks for Windows Error Reporting and related facilities |
| Post-process init flag | `PostProcessInitRoutine` | Optional callback the loader invokes after initialisation (used by subsystems) |

**Loader data (`PEB_LDR_DATA`).** The structure holds the length and
initialisation flag, the loader lock handle, and three list heads, each a
`LIST_ENTRY` threading `LDR_DATA_TABLE_ENTRY` records, one per loaded
module (EXE and each DLL):

| List | Order | Typical consumer |
| --- | --- | --- |
| `InLoadOrderModuleList` | Order modules finished loading | Loader itself; naive module enumeration |
| `InMemoryOrderModuleList` | Order of module base addresses in memory layout terms (link follows load-order insertion in practice) | Shellcode module walks (the links are at a convenient offset from the entry start) |
| `InInitializationOrderModuleList` | Order modules' `DllMain` initialisation completed | Loader initialisation and teardown ordering |

Each `LDR_DATA_TABLE_ENTRY` records, by group: the module's base address
(`DllBase`), entry point, size of image, full DLL path and base DLL name
(`UNICODE_STRING`s), flags (entry processed, load notifications sent,
TLS callbacks processed, and similar), load count / reference state, and
the TLS index assigned to the module. `GetModuleHandle`, `EnumProcessModules`
(in-process form), toolhelp module snapshots, and debugger module lists
are all, at one remove, projections of these entries.

**Process parameters (`RTL_USER_PROCESS_PARAMETERS`).** This block is
built by the creating process (or by `RtlCreateUserProcessParameters`)
before the kernel finishes creating the process, then normalised by the
loader. It holds the maximum/current length bookkeeping, the environment
pointer and size, and the string/handle group: `ImagePathName`,
`CommandLine`, `WindowTitle`, `DesktopInfo`, `ShellInfo`, current
directory path and handle, DLL search path, and the standard input /
output / error handles inherited at creation. Task Manager's "Command
line" column and process explorers read the command line from here (via a
remote PEB read), which is why the displayed command line can be changed
after startup by a process that rewrites its own parameters block — the
kernel never consults it again after creation.

#### TLS in the PEB

Thread Local Storage slot allocation is a process-wide resource managed
through the PEB bitmaps. `TlsAlloc` claims a clear bit in `TlsBitmap`
(for the first 64 slots; `TLS_MINIMUM_AVAILABLE` guarantees at least 64)
or in the expansion bitmap (up to the documented expansion limit, 1088
total slots in the classic accounting: 64 base plus 1024 expansion).
The per-thread *values* do not live in the PEB; they live in the TEB's
TLS slots and the TLS expansion vector of each thread. The PEB bitmap
only decides which indices are in use process-wide. Static TLS — the
`.tls` directory of a module, `__declspec(thread)` variables in C/C++ —
uses a separate, loader-assigned TLS index stored in the module's loader
entry, with per-thread copies built by the loader; it is related to, but
not the same mechanism as, `TlsAlloc` slots.

#### API set map pointer

`ApiSetMap` points at the API-set schema as resolved for the process.
API sets are the `api-ms-win-*` contract DLL names that binaries import;
they are not real files. During process initialisation the API-set
resolver maps each contract to its host implementation (for example a
contract resolving into `kernelbase.dll`) using the schema, and the
resulting map is stored here so the loader can resolve imports without
re-reading the schema from disk. Forwarding and "API set redirection"
behaviour that confuses manual module enumeration — a module name that
appears in imports but never appears as a loaded module entry — is
explained by this pointer: the contract was satisfied by a host module
already loaded under its real name.

#### PEB mutation and its visibility

- Clearing `BeingDebugged` defeats only the shallowest debugger checks;
  the kernel's view (debug port object in `EPROCESS`, queried by
  `NtQueryInformationProcess` with `ProcessDebugPort`) is unaffected. This
  asymmetry is the standard teaching example for "PEB checks are hints,
  kernel state is truth."
- Rewriting `ProcessParameters.CommandLine` changes what remote readers
  display, as noted above. Argument-spoofing techniques build a process
  suspended with a benign parameters block, rewrite it, then resume.
- Unlinking a module from the three loader lists hides it from
  list-based enumeration (`GetModuleHandle` by name, in-process module
  walks) but not from VAD-based enumeration, because the module's pages
  remain committed image regions in the VAD tree. Cross-view tools
  compare the two views; a region with `MEM_IMAGE` type and no loader
  entry is the classic signature of list unlinking.
- Changing `ImageBaseAddress` or heap pointers does not move anything; it
  corrupts the readers that trust the field. The loader and heap manager
  cache their own state and will malfunction in process-specific ways,
  which is why PEB mutation is a spoofing technique against *external
  readers*, not a way to reconfigure the process itself.

### The Thread Environment Block (TEB)

The TEB is a per-thread user-mode structure, one per thread, allocated
with the thread's user stack during thread creation and pointed to by the
thread's segment base: FS on x86, GS on x64. The first fields are the
most-depended-upon memory layout in all of Windows user mode — the
structured exception handling chain and the stack bounds are checked by
the compiler-generated prologues of every native binary.

The TEB is also called the Thread Information Block (TIB) in older
documentation; the `NT_TIB` is the documented prefix of the TEB, and the
two names refer to the same allocation, with `NT_TIB` naming its first,
stable portion.

#### The NT_TIB prefix

| Field group | Representative members | Purpose |
| --- | --- | --- |
| Exception list head | `ExceptionList` (first field of `NT_TIB`) | Head of the per-thread SEH frame chain on x86 (see below); on x64 the field exists but table-based unwinding supersedes the chain |
| Stack bounds | `StackBase`, `StackLimit` | Highest address (base, stack grows down) and current committed limit of this thread's user stack; stack probing (`_chkstk`) and guard-page expansion are driven by these values |
| Subsystem / fiber data | `SubSystemTib`, `FiberData` / version field sharing the slot | Fiber state when the thread is running a fiber; subsystem TIB pointer otherwise |
| Arbitrary user pointer | `ArbitraryUserPointer` | A per-thread scratch pointer used by subsystems and by WOW64 |
| Self pointer | `Self` (pointer to the TEB itself) | Makes the TEB address recoverable from its own first fields; `NtCurrentTeb()` resolves through the segment register to this structure |

#### SEH chain head (x86) and its x64 successor

On 32-bit Windows, structured exception handling is a linked list of
`EXCEPTION_REGISTRATION_RECORD` frames on the stack, and the head pointer
is the first field of the TEB (`FS:[0]`). Each `__try` block pushes a
record (previous record pointer plus handler address); the dispatcher's
user-mode entry (`KiUserExceptionDispatcher` in `ntdll`) walks the chain
from the TEB head when an exception reaches user mode. Corrupting the
head or a record was the basis of the classic SEH-overwrite exploitation
technique, mitigated by SafeSEH (`/SAFESEH` handler table validation) and
by SEHOP (chain integrity validation walking to the known final handler).

On 64-bit Windows the chain is not used for dispatch. Exception handling
is table-based: `.pdata` / `RUNTIME_FUNCTION` entries and `.xdata` unwind
codes describe how to unwind each function, and language handlers are
found through those tables. The `ExceptionList` field remains in the TIB
layout (and is set to a sentinel value) for compatibility, but a tool
that "walks the SEH chain" on x64 is walking a field the system no
longer maintains for that purpose. The TEB still participates in x64
exception handling through its exception-state and dispatch-context
bookkeeping fields further into the structure.

#### Stack fields and the deallocation stack

Beyond `StackBase` and `StackLimit`, the TEB records:

- `DeallocationStack`: the lowest address of the stack allocation — the
  true bottom of the reserved stack region, below the committed portion.
  Thread teardown frees the stack using this address, not `StackBase`,
  because the committed region may have grown. Fibers and code that
  switches stacks must preserve or correctly replace this field; getting
  it wrong frees the wrong region at thread exit.
- Stack guard / commit bookkeeping is maintained jointly by the TEB
  fields and the VAD for the stack region: touching the guard page below
  `StackLimit` commits another page and moves the limit, until the
  reservation floor is reached, at which point the access becomes a
  genuine stack overflow exception (`STATUS_STACK_OVERFLOW`) and the
  thread gets one guard page back to run its handler.

A thread's default stack reserve and commit come from the image header
(`SizeOfStackReserve` / `SizeOfStackCommit`), overridable per-thread at
creation (`dwStackSize` in `CreateThread`, or the corresponding attribute
in `NtCreateThreadEx`). The TEB fields are where those decisions land.

#### TLS slots in the TEB

The per-thread storage for dynamic TLS lives in the TEB:

| Field group | Content |
| --- | --- |
| `ThreadLocalStoragePointer` | Pointer to this thread's static-TLS vector: an array of pointers, one per module with static TLS, each pointing at this thread's copy of that module's TLS template data |
| Inline TLS slots (`TlsSlots`) | The first 64 dynamic TLS values (`TlsAlloc` indices 0–63) stored directly in the TEB |
| `TlsLinks` | List entry linking this TEB into the process-wide list of TEBs the loader maintains for TLS initialisation of newly loaded modules |
| Expansion vector pointer | Pointer to the separately allocated expansion array holding dynamic TLS values for indices 64 and above, allocated lazily on first expansion-slot use |

`TlsGetValue` for a base index is a TEB fetch plus an array index — no
syscall, no lock. That is the design intent: TLS is the cheapest
per-thread state the system offers, cheaper than any keyed lookup, and
libraries (the CRT's per-thread errno and strtok state, OpenSSL's legacy
thread state, COM's per-thread data) are built on that assumption.
Static TLS is more fragile: a module loaded with `LoadLibrary` after
threads already exist must have its TLS block built for every existing
thread (the loader walks `TlsLinks` to do so), and the infamous static
TLS exhaustion limit for early-loaded modules is a consequence of the
vector being sized and copied at thread creation.

#### Last error, and why it lives in the TEB

`LastErrorValue` in the TEB is the storage behind `GetLastError` and
`SetLastError`. Win32 APIs set it on failure (and sometimes on success,
which is why the contract is "call `GetLastError` only when the API's
documentation says the return value indicates failure"). Keeping it in
the TEB means:

- It is per-thread by construction; two threads never race on it.
- Reading it costs a segment-relative load; `GetLastError` is a leaf
  function in `kernelbase` that does exactly that.
- It survives syscalls only if the kernel path preserves it; the NTSTATUS
  to Win32 error translation (`RtlNtStatusToDosError`) writes it on the
  wrapper layer, not in the kernel.

#### Activation context stack

The TEB holds the thread's activation context stack
(`ActivationContextStackPointer` pointing at an
`ACTIVATION_CONTEXT_STACK`): a small stack of frames, each naming the
activation context (manifest-derived side-by-side context) currently
pushed on this thread. `CreateActCtx` / `ActivateActCtx` push, and
`DeactivateActCtx` pops. COM class lookup, DLL redirection, and common-
controls version selection all consult the *top* of this stack at the
moment of the call — which is why activation context bugs present as
"the same `CoCreateInstance` call resolves differently on different
threads": the threads have different stacks because a push on one thread
does not affect any other.

#### Remaining TEB field groups

| Field group | Purpose |
| --- | --- |
| Client ID | This thread's process ID and thread ID, mirrored so user mode can read its own IDs without a syscall (`GetCurrentThreadId` reads the thread ID from here) |
| Current locale / thread name state | Cached locale ID; on current Windows versions, the storage backing `SetThreadDescription` / thread naming is kernel-side, but the TEB carries the user-mode name cache used by some runtimes |
| RPC state | `RpcReserved` / RPC control fields used by the RPC runtime for per-thread call state |
| GDI / USER state | Thread-local GDI batching buffer (`GdiTebBatch`), GDI pen/brush cache fields, and USER message-queue-adjacent state for Win32k threads; a thread that calls into Win32k acquires a much larger effective footprint (and a kernel stack expansion on first GUI call — the thread becomes a "GUI thread") |
| WOW64 state | Pointer to the 32-bit TEB (`Teb32` / WOW64 TEB pointer) inside a WOW64 thread's 64-bit TEB, plus the WOW64 syscall state |
| Exception / dispatch state | Saved exception pointers, dispatch context, and the fields `KiUserExceptionDispatcher` and the APC dispatcher use while delivering user-mode callbacks |
| Callback suppression / guard state | Fields used by Control Flow Guard and by the user-mode APC / callback dispatchers to validate return targets |
| Deallocation / cleanup state | `DeallocationStack` (above), plus the "thread detached" bookkeeping the loader uses during `DLL_THREAD_DETACH` delivery |

### Thread creation: the NtCreateThreadEx path

All user-mode thread creation funnels into `NtCreateThreadEx`. `CreateThread`
and `CreateRemoteThread` in `kernel32`/`kernelbase`, `_beginthreadex` in the
CRT, and the thread pool's thread factory all build parameters and call it
(the CRT wrapper exists to initialise CRT per-thread state and to ensure
`exit` semantics, not to create the thread differently). The path below is
structural; it omits parameter validation detail and focuses on what gets
allocated and in what order, because that order explains most creation-time
failures.

#### Stage 1: user-mode preparation

1. The caller (or `kernelbase` on its behalf) assembles the creation
   parameters: target process handle, desired access, start routine,
   argument, creation flags (notably `CREATE_SUSPENDED`), stack reserve /
   commit sizes, and an attribute list (the same `PS_ATTRIBUTE` list
   mechanism used for processes; for threads it carries items such as the
   client ID out-buffer and, on newer Windows, thread attribute extensions).
2. For a thread in the caller's own process, much of the user-mode side
   (TEB allocation bookkeeping) is prepared by `ntdll` helpers; for a
   remote process, the kernel does the equivalent work against the target
   address space.
3. `NtCreateThreadEx` is invoked. Flags inside the call distinguish a
   "normal" thread from the first thread of a process (created by the
   process-creation path with additional setup) and from system-managed
   threads.

#### Stage 2: kernel object and stacks

Inside the kernel, the thread-creation routine (`PspCreateThread`, reached
from `NtCreateThreadEx`) performs, in substance:

1. **Object creation.** An `ETHREAD` is allocated and initialised through
   the object manager; the embedded `KTHREAD` dispatcher header, lists,
   and scheduling fields are initialised by `KeInitThread`. The thread is
   inserted into the target process's thread lists and into the CID table,
   which assigns the thread ID.
2. **Kernel stack allocation.** A kernel stack of the standard size for
   the architecture (larger for GUI threads on some configurations, and
   expandable for Win32k use) is allocated from kernel address space and
   recorded in `KTHREAD`. System threads and threads that will run at
   high IRQL depend on this stack being resident; ordinary threads'
   kernel stacks can be paged/swapped under memory pressure (the source
   of the Transition state).
3. **User stack allocation.** In the target process's address space, the
   stack region is reserved at the requested reserve size (or the image
   default) and the initial commit is made, with a guard page at the
   growing edge. The stack VAD is created in the process's VAD tree.
4. **TEB allocation and initialisation.** A TEB is allocated in the target
   address space (adjacent bookkeeping to the stack in the classic
   layout), the `NT_TIB` prefix is filled in (stack base/limit,
   deallocation stack, self pointer, client ID), TLS vectors are built
   from the currently loaded modules' static TLS templates, and the
   activation context stack is initialised from the process default
   context.
5. **Initial context construction.** A trap frame / context is fabricated
   on the new thread's kernel stack such that, when the thread is first
   swapped in and returns to user mode, it lands at the user-mode thread
   start thunk in `ntdll` (`RtlUserThreadStart`) with the caller's start
   routine and argument in the architecturally correct registers/stack
   slots. The thread does *not* begin at the user's function directly.

#### Stage 3: user-mode thread start

When the thread is first scheduled (immediately, or after
`NtResumeThread` / `ResumeThread` if created suspended):

1. `RtlUserThreadStart` in `ntdll` runs first. It establishes the
   thread's initial SEH / unwind state, marks the thread as started with
   the loader, and calls the requested start routine.
2. Loader notifications for the new thread are delivered: DLLs that are
   already loaded receive `DLL_THREAD_ATTACH` calls (unless disabled by
   `DisableThreadLibraryCalls`). Static TLS for the thread was already
   built in stage 2; dynamic per-thread initialisation happens here.
3. The start routine's return is a thread exit: `RtlUserThreadStart`
   routes the return value into `NtTerminateThread` semantics
   (`RtlExitUserThread`), delivering `DLL_THREAD_DETACH`, running thread
   rundown (kernel APC rundown, handle cleanup for thread-owned state),
   and finally setting the thread object to the signaled/terminated
   state so waiters and `GetExitCodeThread` can observe the code.

### Scheduling: priorities, quantum, and placement

The Windows scheduler is a priority-driven, preemptive dispatcher built
around per-processor ready queues. It schedules threads, not processes.
Everything in this section is a property of `KTHREAD` scheduling fields
plus per-processor dispatcher state (the Processor Control Block, `KPRCB`,
embedded in the Processor Control Region).

#### The 32 priority levels

Priorities are integers 0 through 31. Higher runs first; a ready thread
at priority 31 preempts a running thread at priority 15 on the target
processor as soon as the dispatcher processes the ready event.

| Band | Levels | Who lives there | Notes |
| --- | --- | --- | --- |
| Idle | 0 | The per-processor idle thread (and the zero page thread at priority 0 in the System process) | Level 0 is reserved; user code cannot set it |
| Dynamic (variable) band | 1–15 | All ordinary user threads and most kernel threads | Priorities in this band move: boosts raise them, decay returns them toward base |
| Real-time (fixed) band | 16–31 | Threads in processes with the real-time priority class, and critical kernel threads | No dynamic decay; a compute-bound thread here can starve the dynamic band indefinitely, including parts of the system |

User-mode code never sets these numbers directly. It sets two inputs:

1. **Process priority class** (`SetPriorityClass`): `IDLE_PRIORITY_CLASS`,
   `BELOW_NORMAL_PRIORITY_CLASS`, `NORMAL_PRIORITY_CLASS`,
   `ABOVE_NORMAL_PRIORITY_CLASS`, `HIGH_PRIORITY_CLASS`,
   `REALTIME_PRIORITY_CLASS`. The class selects the process base priority
   band.
2. **Thread relative priority** (`SetThreadPriority`): `THREAD_PRIORITY_IDLE`,
   `THREAD_PRIORITY_LOWEST`, `THREAD_PRIORITY_BELOW_NORMAL`,
   `THREAD_PRIORITY_NORMAL`, `THREAD_PRIORITY_ABOVE_NORMAL`,
   `THREAD_PRIORITY_HIGHEST`, `THREAD_PRIORITY_TIME_CRITICAL`. The value
   offsets the thread within (or, for the two extremes, to the edges of)
   the band implied by the class.

The kernel combines them through a fixed mapping table into the thread's
base priority in `KTHREAD`. Background-mode processing
(`PROCESS_MODE_BACKGROUND_BEGIN` via `SetPriorityClass`, and thread
background mode) is a separate modifier: it drops the thread to the very
bottom of the dynamic band (priority in the low single digits) and also
lowers its I/O and memory priority, which is why "background mode" is
stronger than merely choosing `BELOW_NORMAL`.

- Entering the real-time band from user mode requires the
  `SeIncreaseBasePriorityPrivilege` privilege in practice (held by
  administrators and services by default assignment). Without it, a
  request for `REALTIME_PRIORITY_CLASS` is silently mapped down to
  `HIGH_PRIORITY_CLASS` by the Win32 layer — a classic source of "I set
  real-time and nothing changed" reports.
- Priority is relative to the processor's ready queues, not a CPU share.
  Windows has no proportional-share fairness in the core dispatcher; CPU
  *rate* fairness, where it exists, is layered on top by job object CPU
  rate control and by the scheduler's accounting for processor groups in
  server scenarios, not by the priority numbers themselves.

#### Dynamic boosts and decay

Threads in the dynamic band do not stay at base priority. The dispatcher
adjusts the *current* priority (base priority itself is not rewritten by
boosts) in response to events that suggest the thread was penalised by
waiting:

| Boost trigger | Typical effect | Rationale |
| --- | --- | --- |
| I/O completion (disk, network, serial, named pipe, etc.) | Boost by an amount that depends on the device type (small for fast devices, larger for slow, human-paced devices such as keyboard/mouse) | The thread waited for hardware; giving it a short head start keeps interactive pipelines responsive |
| Wait satisfied on an event / semaphore | Modest boost (+1 class) | Rewards synchronisation-heavy, bursty threads |
| Foreground window thread wakeup | Additional boost for threads of the foreground process, plus a larger quantum (see below) | The user is looking at this process; latency there is perceived latency |
| GUI wakeup (message arrival) | Boost for the window thread | Same interactive rationale, applied at thread granularity |
| Starvation relief (balance set manager scan) | A thread that has been Ready for several seconds without running is boosted to the top of the dynamic band (15) for one double-quantum | Guarantees forward progress even under sustained higher-priority load in the dynamic band |
| Priority inversion relief | Temporary inheritance-style boost of a low-priority owner (see the inversion discussion) | Unblocks a high-priority waiter |

#### Quantum

Quantum is the maximum time a thread may run continuously at the same
priority before the dispatcher considers giving the processor to another
thread *at the same priority*. It is measured internally in quantum units
(thirds of a clock interval in the classic accounting). Key facts:

- Quantum length is a system policy: workstation builds default to
  short, variable quanta favouring the foreground process; server builds
  default to a long, fixed quantum. The policy is the quantum bits of
  `Win32PrioritySeparation` ("Programs vs Background services").
- Quantum is *not* a guaranteed slice. A higher-priority thread becoming
  ready preempts immediately, mid-quantum. A thread that blocks
  voluntarily forfeits the rest of its quantum.
- Quantum expiry at the same priority causes round-robin rotation among
  equals: the expiring thread goes to the tail of its priority's ready
  queue.
- When a thread uses up quantum repeatedly without blocking, its boosted
  priority decays (above); quantum and decay are the same mechanism seen
  from two sides — the clock interrupt handler charges the running
  thread, and at zero quantum the dispatcher re-evaluates.

#### Affinity and ideal processor

Affinity is a mask of processors a thread is allowed to run on:

| Affinity concept | Set by | Stored / enforced as |
| --- | --- | --- |
| Process affinity mask | `SetProcessAffinityMask`; inherited by new threads | Default mask copied into each new thread |
| Thread affinity mask | `SetThreadAffinityMask`; must be a subset of the process mask | Hard constraint in `KTHREAD`; the dispatcher will never queue the thread on an excluded processor |
| Soft / ideal affinity | `SetThreadIdealProcessor` / `SetThreadIdealProcessorEx` | A hint (ideal processor and, in the `Ex` form, group + number); the dispatcher prefers it for cache warmth but will run the thread elsewhere under load |
| System affinity | Kernel, during power / hotplug / core-parking transitions | Overrides user affinity while active |

On machines with more than 64 logical processors, affinity is
group-relative: a thread belongs to one processor group at a time
(`GROUP_AFFINITY`), and APIs without a group parameter operate on the
thread's current group. Code that assumes a single system-wide mask
silently misbehaves past 64 processors; the `Ex` API family
(`SetThreadGroupAffinity`, `GetThreadGroupAffinity`) exists for exactly
that reason.

#### Ready queues and the dispatch decision

Each processor's `KPRCB` holds ready queues: an array of list heads, one
per priority level, plus a ready summary bitmask recording which levels
are non-empty. Making a thread ready inserts it at the tail (or head, for
certain preemption and boost cases) of its current-priority queue on a
selected processor and sets the summary bit. Selecting the processor is
itself an algorithm:

1. The thread's ideal processor, if it is not running a higher-priority
   thread and is allowed by affinity.
2. The processor that ran the thread last (cache affinity), if suitable.
3. The current processor (the one making the thread ready), for wakeup
   locality in producer/consumer patterns.
4. The first suitable processor found by scanning the thread's group /
   node, preferring idle and non-parked processors.

#### Balance set manager

The balance set manager is a system thread (running in the System process)
that wakes roughly once per second and performs housekeeping the fast
dispatcher paths deliberately avoid:

- **Working set trimming / expansion support:** in cooperation with the
  memory manager, it adjusts working set limits under memory pressure
  (reading the `EPROCESS` working set group described earlier).
- **Ready-queue scan for starvation:** it looks for threads that have
  been Ready for an extended period (on the order of seconds) and boosts
  them to priority 15 for a double quantum, as noted in the boost table.
  This is a safety net, not a fairness algorithm; a workload that depends
  on it is already mis-prioritised.
- **Kernel stack swapping decisions:** it selects Transition / swapped
  threads whose stacks should be brought in or pushed out, coordinating
  with the stack swapper and the modified page writer threads.

#### Priority inversion and its handling

Priority inversion is the classic failure: a high-priority thread H waits
on a resource owned by a low-priority thread L, while a medium-priority
thread M runs and prevents L from making progress. H is effectively
running at M's priority — or worse.

Windows does not implement full priority inheritance in the core
dispatcher for arbitrary synchronisation objects. Its handling is a
combination of narrower mechanisms, and overstating it is a common error:

- **Dispatcher-object waits do not inherit.** Waiting on a mutex does not
  automatically raise the owner's priority in the general case. (Kernel
  mutexes acquired at raised IRQL are a special, constrained world of
  their own; executive resources — `ERESOURCE` — record the owner and
  provide owner information that components can act on, but they do not
  turn the dispatcher into an inheritance protocol.)
- **The starvation / balance-set boost is the backstop.** If L is Ready,
  the balance set manager will eventually boost it, letting it release
  the resource. If L is itself blocked, the chain must resolve by other
  means.
- **Critical sections and SRW locks in user mode** mitigate by spinning
  briefly, by waiter waking order, and — for the specific, well-known
  case — the Win32 priority-boost-on-wait-satisfaction path gives the
  released owner a chance to run when its wait completes. User-mode lock
  implementations (`CRITICAL_SECTION`, `SRWLOCK`) do not perform true
  inheritance either.
- **I/O and push-lock paths** use targeted boosts: certain kernel paths
  explicitly boost an owner thread when a high-priority waiter is known
  to be blocked behind it, because those paths have the owner pointer
  available and the inversion is provable rather than speculative.

### APC delivery mechanics in depth

Asynchronous Procedure Calls are the kernel's mechanism for making a
specific thread execute a function in a specific context. Almost every
"do this to that thread" feature in Windows is an APC underneath:
thread termination delivery, I/O completion callbacks, thread suspension
bookkeeping, rundown, and user-mode APCs queued with `QueueUserAPC`.

An APC object (`KAPC`) records, by group: the target thread, the kernel
routine to run, the rundown routine (called if the thread terminates
with the APC still queued), the normal routine (the user-mode or
kernel-mode payload), the normal context and system arguments, the APC
mode (kernel mode or user mode), and its queue linkage / inserted state.
`KeInitializeApc` fills the object; `KeInsertQueueApc` queues it.
User-mode `QueueUserAPC` is a thin wrapper: `ntdll` allocates / builds
the request and `NtQueueApcThread` (and `NtQueueApcThreadEx` for the
special user APC variants) performs the kernel queueing.

#### The three APC classes

| Class | Mode of payload | Delivery condition | Canonical uses |
| --- | --- | --- | --- |
| Special kernel APC | Kernel routine only; no normal routine in user sense | Delivered at APC level (IRQL `APC_LEVEL`) as soon as the thread runs with special APCs enabled, without waiting for a wait to complete | I/O completion's kernel phase, internal executive work that must run in thread context promptly |
| Normal kernel APC | Kernel routine (normal routine executed in kernel mode) | Delivered when the thread is at passive level with kernel APCs enabled; can be deferred by a non-zero kernel APC disable count (for example inside a guarded region / critical region) | Thread rundown steps, executive operations that need thread context but not urgency |
| User APC | Normal routine is a user-mode address | Delivered *only* when the thread enters an alertable wait (or explicitly tests/alerts), on the wait's exit path, at the moment of return toward user mode | `QueueUserAPC` callbacks, asynchronous I/O completion routines (`ReadFileEx` / `WriteFileEx`), `SleepEx` / `WaitForSingleObjectEx` alertable waits |

The disable counts in `KTHREAD` implement the deferral: entering a
critical region (`KeEnterCriticalRegion`) increments the kernel APC
disable count, deferring normal kernel APCs; guarded regions and
explicit special-APC disable defer special APCs. Code that holds a
disable count elevated for a long time is deferring its own termination
and rundown APCs too — a thread that never re-enables APCs and never
waits alertably can become very hard to terminate cleanly, which is a
real (if crude) anti-termination behaviour and a real driver bug when it
happens accidentally.

#### Alertable waits: the user APC gate

A wait is alertable when the caller asks for it: the `Alertable` parameter
of `KeWaitForSingleObject` in the kernel, and in user mode the `bAlertable`
arguments of `SleepEx`, `WaitForSingleObjectEx`,
`WaitForMultipleObjectsEx`, `MsgWaitForMultipleObjectsEx`, and the
signal-object-and-wait family. The mechanics:

1. The thread blocks with its wait blocks linked and its alertable flag
   set for this wait.
2. A user APC is queued to the thread (`KeInsertQueueApc` sets the user
   APC pending state and satisfies / interrupts the wait because the wait
   is alertable).
3. The wait completes with `STATUS_USER_APC` (projected to user mode as
   `WAIT_IO_COMPLETION`, value 0xC0) rather than with an object-satisfied
   or timeout status.
4. On the return path toward user mode, the user-mode APC dispatcher in
   `ntdll` (`KiUserApcDispatcher`) is invoked with the APC's normal
   routine, its context arguments, and the saved trap frame context. It
   calls the routine in user mode, then resumes the interrupted context
   via `NtContinue`, so after the APC routine returns, the thread resumes
   exactly where the alertable wait left off — with the wait's return
   value already fixed as `WAIT_IO_COMPLETION`.

- A thread that never waits alertably never runs its queued user APCs.
  A worker loop built on non-alertable waits will accumulate APCs
  indefinitely; the queue drains only at the next alertable wait or at
  thread exit (where rundown routines, not normal routines, run).
- `SleepEx(0, TRUE)` and `WaitForSingleObjectEx(..., 0, TRUE)` are used
  as explicit "pump my APC queue" idioms precisely because a zero-timeout
  alertable wait still passes through the delivery check.
- Alerting a thread (`NtAlertThread`, used internally by several APIs)
  forces an alertable wait to complete even without an APC, by setting
  the thread's alerted state; the wait returns as if interrupted. This is
  also how some cancellation patterns wake a specific waiter.
- Kernel code can queue a user APC only to a thread that will reach user
  mode; queueing one to a system thread is meaningless and the APIs /
  object setup prevent the useful form of it.

#### Kernel APC delivery points

Kernel APCs do not need a wait at all. They are checked and delivered:

- When a thread returns from a wait (any wait, alertable or not) with
  APCs pending.
- When a thread is about to return to user mode and kernel APCs are
  pending (the return path checks the pending flags in `KTHREAD`).
- At APC-level interrupt processing: an APC interrupt (at `APC_LEVEL`
  IRQL) is requested on the thread's processor when APCs are queued to a
  running / soon-to-run thread, and the interrupt handler drains the
  deliverable queues.
- When the APC disable count drops back to zero, pending APCs become
  deliverable at the next check point.

#### Rundown protection and APC rundown

Thread termination itself is APC-driven. `NtTerminateThread` on another
thread queues a special kernel APC (the thread-termination APC) to the
target; when delivered, it begins `PspExitThread` in the target's own
context — which is the only context in which the target's user stack,
TLS, and loader state can be torn down correctly. A thread that is stuck
in a non-alertable kernel wait or in uninterruptible I/O may not deliver
that APC promptly, which is the mechanical explanation for threads that
"refuse to die" until their wait completes. Process exit uses the same
primitive per thread, plus the more forceful teardown described in the
`EPROCESS` exit discussion when cooperation fails.

### Job objects in depth

A job object is a named or anonymous kernel object that groups processes
and applies accounting and limits to the group as a whole. A process can
belong to at most one job at a time in the classic model; nested jobs
(Windows 8 and later) relax this into a hierarchy in which a process can
be in a chain of jobs, with the effective limit being the most restrictive
value along the chain for most limit types. Jobs are created with
`CreateJobObject`, configured with `SetInformationJobObject`, queried
with `QueryInformationJobObject`, and populated with
`AssignProcessToJobObject`. Membership is one-way in practice: once a
process is in a job, it cannot leave it (short of the job hierarchy rules
for nested jobs created with the appropriate flags); the process exits
the job only by terminating.

#### Limit classes

`SetInformationJobObject` takes an information class; the limits below
are grouped by the class that carries them, because that is how code
actually sets them.

**Basic limits (`JOBOBJECT_BASIC_LIMIT_INFORMATION`):**

| Limit / flag | Effect |
| --- | --- |
| `ActiveProcessLimit` (`JOB_OBJECT_LIMIT_ACTIVE_PROCESS`) | Maximum number of simultaneously active processes in the job; process creation / assignment beyond it fails |
| `PerProcessUserTimeLimit`, `PerJobUserTimeLimit` (`..._USER_TIME`) | CPU user-time budgets per process or for the job as a whole; expiry terminates (or notifies, depending on configuration) |
| `WorkingSetMinimumSize` / `WorkingSetMaximumSize` (`JOB_OBJECT_LIMIT_WORKINGSET`) | Working set bounds applied to member processes |
| `PriorityClass` (`JOB_OBJECT_LIMIT_PRIORITY_CLASS`) | Forces the priority class of member processes |
| `SchedulingClass` (`JOB_OBJECT_LIMIT_SCHEDULING_CLASS`) | Scheduling weight used by the server-oriented scheduling accounting |
| `Affinity` (`JOB_OBJECT_LIMIT_AFFINITY`) | Restricts member processes' affinity to a subset |
| `JOB_OBJECT_LIMIT_PROCESS_MEMORY` / `JOB_OBJECT_LIMIT_JOB_MEMORY` | Commit limits, carried in the extended limit structure (below) but conceptually basic accounting |
| `JOB_OBJECT_LIMIT_DIE_ON_UNHANDLED_EXCEPTION` | Member processes terminate on unhandled exceptions instead of invoking the system error handling path |
| `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` | When the last handle to the job object closes, all member processes are terminated — the single most-used job flag in practice (it turns job handle lifetime into process-tree lifetime) |
| `JOB_OBJECT_LIMIT_BREAKAWAY_OK` / `SILENT_BREAKAWAY` | Controls child breakaway as described above |
| `JOB_OBJECT_LIMIT_PRESERVE_JOB_TIME` and accounting flags | Preserve accumulated job times across specific operations |

**Extended limits (`JOBOBJECT_EXTENDED_LIMIT_INFORMATION`):** adds
`ProcessMemoryLimit` and `JobMemoryLimit` (commit charge ceilings enforced
through the shared quota/accounting machinery — a member allocation that
would exceed the job memory limit fails the same way a quota failure
does), peak memory usage reporting, and embeds the basic limits plus the
I/O rate accounting counters (`JOBOBJECT_IO_RATE_CONTROL_INFORMATION` is
a separate class on newer Windows for I/O bandwidth control; where
unsupported it degrades to no control rather than failure).

**CPU rate control (`JOBOBJECT_CPU_RATE_CONTROL_INFORMATION`, Windows 8+):**
three modes, selected by flags:

| Mode | Meaning |
| --- | --- |
| Weight-based (`JOB_OBJECT_CPU_RATE_CONTROL_ENABLE` + `..._WEIGHT_BASED`) | The job receives a proportional share of CPU relative to the weights (1–9) of other rate-controlled jobs |
| Hard cap (`..._ENABLE` + `..._HARD_CAP`) | The job's processes may use at most a stated percentage of CPU over the control interval, enforced by throttling (threads are made to wait when the budget is spent) |
| Notify (`..._ENABLE` + `..._NOTIFY`) | No enforcement; the job's completion port receives a message when the job exceeds the stated rate, and the application throttles itself |

CPU rate control is implemented above the dispatcher: it measures the
job's consumed cycles over an interval and, in hard-cap mode, withholds
scheduling from member threads when the budget is exhausted. It is the
closest Windows comes to proportional CPU shares, and it is opt-in per
job — ordinary processes outside any rate-controlled job are unaffected.

**UI restrictions (`JOBOBJECT_BASIC_UI_RESTRICTIONS`, `SetInformationJobObject`
with `JobObjectBasicUIRestrictions`):** a bitmask
(`JOB_OBJECT_UILIMIT_*`) that restricts member processes' interaction
with the user interface:

| Restriction | Blocks |
| --- | --- |
| `JOB_OBJECT_UILIMIT_HANDLES` | Using USER handles (windows, etc.) belonging to processes outside the job |
| `JOB_OBJECT_UILIMIT_READCLIPBOARD` / `WRITECLIPBOARD` | Clipboard read / write |
| `JOB_OBJECT_UILIMIT_SYSTEMPARAMETERS` | Changing system parameters via `SystemParametersInfo` |
| `JOB_OBJECT_UILIMIT_DISPLAYSETTINGS` | Changing display settings |
| `JOB_OBJECT_UILIMIT_GLOBALATOMS` | Using global atoms created outside the job |
| `JOB_OBJECT_UILIMIT_DESKTOP` | Creating / switching desktops |
| `JOB_OBJECT_UILIMIT_EXITWINDOWS` | Calling `ExitWindowsEx` |

**Notification limits (`JOBOBJECT_NOTIFICATION_LIMIT_INFORMATION`):**
thresholds that post messages to the job's associated completion port
instead of (or in addition to) enforcing: job memory approaching limit,
job CPU time approaching / reaching limit, per-process limits, and
active-process count events. Notification is the cooperative alternative
to hard termination and is what well-behaved resource managers consume.

**Security limits (`JOBOBJECT_SECURITY_LIMIT_INFORMATION`, legacy):**
historically allowed filtering a member's token (restricted SIDs, denied
privileges). This class is largely superseded by creating the process
with a restricted token directly and by AppContainer; it is documented
here because older sandbox code still sets it.

#### Accounting

Even with no limits set, a job accounts: the basic and extended
accounting information reports total user time, kernel time, page fault
count, total processes (lifetime), active processes, and processes
terminated by limit. Unlike summing sampled per-process counters, job
accounting captures short-lived children exactly.

#### Job-associated completion ports

`JobObjectAssociateCompletionPortInformation` binds a job to an I/O
completion port with a completion key. The job then posts completion
packets (delivered to threads waiting on `GetQueuedCompletionStatus`)
for events including:

| Message ID (`JOB_OBJECT_MSG_*`) | Meaning |
| --- | --- |
| `JOB_OBJECT_MSG_END_OF_JOB_TIME` | Job user-time limit reached |
| `JOB_OBJECT_MSG_END_OF_PROCESS_TIME` | A member process exceeded its per-process time limit |
| `JOB_OBJECT_MSG_ACTIVE_PROCESS_LIMIT` | An attempt to exceed the active process limit was denied |
| `JOB_OBJECT_MSG_ACTIVE_PROCESS_ZERO` | The last active process in the job exited — the canonical "the whole tree is done" signal |
| `JOB_OBJECT_MSG_NEW_PROCESS` / `JOB_OBJECT_MSG_EXIT_PROCESS` | A process was added to / exited the job (delivered when the corresponding notification subscription is enabled) |
| `JOB_OBJECT_MSG_ABNORMAL_EXIT_PROCESS` | A member process terminated abnormally |
| `JOB_OBJECT_MSG_PROCESS_MEMORY_LIMIT` / `JOB_OBJECT_MSG_JOB_MEMORY_LIMIT` | A member hit the process memory limit / the job hit the job memory limit |
| `JOB_OBJECT_MSG_JOB_MEMORY_LOW` and CPU notification messages | Notification-threshold crossings from the notification limit class |

The `ACTIVE_PROCESS_ZERO` message is the design centre: a supervisor can
create a job with `KILL_ON_JOB_CLOSE`, associate a port, launch one
process, and then treat port messages as the complete lifecycle feed for
an arbitrarily large process tree, with no polling and no missed exits.

#### Silos: jobs as container substrate

A silo is a job object specialised into an isolation boundary.
`IsProcessInJob` and the silo information classes distinguish:

- **Application silo:** the job variant used to give an application its
  own object-namespace / resource view; AppContainer and packaged-app
  isolation build on silo plumbing plus tokens and namespace redirection.
- **Server silo (`JOBOBJECT_SERVER_SILO_*` information, `CreateServerSilo`
  plumbing in the platform):** a job extended with per-silo system state —
  its own object namespace root, device map, and service-table view — so
  that a set of processes sees a private slice of the system. Windows
  Server Containers (process-isolated containers) run their workload
  inside a server silo: the container's processes share the host kernel
  but live in a silo whose namespace and resource governance make them
  behave as a separate machine for most management purposes. Hyper-V
  isolated containers add a utility VM around the same model; the silo
  remains the in-kernel grouping primitive.

### User-mode thread pools: the TP API

The Vista-and-later thread pool API (the "TP" API: `TP_POOL`, `TP_WORK`,
`TP_TIMER`, `TP_WAIT`, `TP_IO`, `TP_CALLBACK_ENVIRON`, in `threadpoolapiset.h`)
replaced the legacy NT thread pool (`QueueUserWorkItem`, `RtlQueueWorkItem`
underneath) as the structured way to run asynchronous work. Services use
it pervasively; the RPC runtime, COM, WinHTTP, and large parts of the
shell are built on it. Its structure is worth understanding because it
decides how many threads exist in a process and what those threads are
doing when a dump is taken.

#### Objects and environment

| Object | Created by | Represents |
| --- | --- | --- |
| `TP_POOL` | `CreateThreadpool` | One pool of worker threads with min/max thread counts (`SetThreadpoolThreadMinimum` / `SetThreadpoolThreadMaximum`), optional thread timeout (`SetThreadpoolThreadTimeout`, newer Windows) and a callback priority default |
| `TP_CALLBACK_ENVIRON` (`TP_CALLBACK_ENVIRON_V3`) | `InitializeThreadpoolEnvironment` | The context a callback runs with: pool, callback group, activation context, cleanup group membership, and the "run long" / library-callback hints |
| `TP_WORK` | `CreateThreadpoolWork` | A submittable unit of code (`SubmitThreadpoolWork`, `TrySubmitThreadpoolWork`); closable with `CloseThreadpoolWork`, waitable with `WaitForThreadpoolWorkCallbacks` |
| `TP_TIMER` | `CreateThreadpoolTimer` | Periodic / one-shot timer callbacks (`SetThreadpoolTimer`, `SetThreadpoolTimerEx`) |
| `TP_WAIT` | `CreateThreadpoolWait` | A callback fired when a waitable handle is signaled or times out (`SetThreadpoolWait`, `SetThreadpoolWaitEx`) |
| `TP_IO` | `CreateThreadpoolIo` | Overlapped I/O bound to a handle; `StartThreadpoolIo` / `CancelThreadpoolIo` bracket each operation, completion invokes the I/O callback |
| Cleanup group (`TP_CLEANUP_GROUP`) | `CreateThreadpoolCleanupGroup` | A cohort of objects closed / cancelled together (`CloseThreadpoolCleanupGroupMembers`), the structured-teardown mechanism |

Every process has a default pool (used when an environment names no
pool), and components can create private pools to isolate their thread
budget from everyone else's. The callback environment is the key design
idea: instead of each API taking a dozen parameters, the caller fills one
environment structure — pool, cleanup group, activation context to push
for the callback (tying back to the TEB activation context stack),
callback priority, and flags such as "this callback may run long" (which
tells the pool to compensate by spinning up a replacement thread sooner)
or "this callback calls into a DLL that may unload" (library-callback
semantics, which coordinate with loader rundown).

#### How the pool runs work

Structurally, a pool is a work queue plus a thread manager:

1. Submission appends the work object to the pool's queue and, if idle
   capacity is insufficient, signals the thread-creation logic.
2. Worker threads are ordinary threads created through the same
   `NtCreateThreadEx` path described earlier, with their start routine
   inside `ntdll`'s thread pool worker entry (`TppWorkerThread`). In a
   dump, a pool worker is recognised by that start address and by its
   stack sitting in a pool wait when idle.
3. The thread manager maintains the pool between its minimum (threads
   kept warm) and maximum (threads that may exist under load). It grows
   when the queue is non-empty and all workers are busy, and it retires
   threads that stay idle past the pool's idle timeout. Growth is
   deliberately not instantaneous: the manager ramps to avoid thread
   storms on bursty queues, which is why a pool can have queued work and
   fewer than maximum threads for a short interval by design.
4. Wait and I/O objects are not polled by workers. Waits are delegated
   to dedicated waiter threads / the kernel wait machinery, and I/O
   completions arrive through an I/O completion port associated with the
   pool; in both cases the resulting callback is queued as work for a
   worker to execute. A worker therefore never blocks on a client handle
   directly — blocking waits are someone else's job.

#### Why services use thread pools instead of raw threads

- **Amortised creation cost:** thread creation (kernel object, two
  stacks, TEB, TLS build) is microseconds-to-milliseconds of work; a pool
  pays it once per worker, not once per task.
- **Bounded concurrency:** the pool maximum is a throttle. A service that
  created a thread per request would create its own denial of service
  under load; a pool queues instead.
- **Unified waiting:** timers, waits, and I/O completions are folded
  into one callback model, so a service does not need separate waiter
  threads per subsystem.
- **Teardown semantics:** cleanup groups give the "wait for everything I
  submitted, then unload" operation that raw threads cannot express.
- **System tuning:** the default pool's sizing reflects the machine
  (processor count, group topology); private pools inherit the same
  heuristics unless overridden.

### Process creation attributes and mitigation policy

Process creation on modern Windows is not a parameter list; it is an
attribute list. `CreateProcess` accepts a `STARTUPINFOEX` whose
`lpAttributeList` is an opaque buffer built by
`InitializeProcThreadAttributeList` and populated by repeated
`UpdateProcThreadAttribute` calls, then passed to the kernel as the
`PS_ATTRIBUTE` list consumed by `NtCreateUserProcess`. Each attribute is
a (number, size, value) triple; the kernel and the user-mode process
loader each consume the attributes addressed to them.

Attributes relevant to process *structure* (as opposed to handles and
desktops, which belong to the creation-mechanics material) include:

| Attribute | Value type | Structural effect |
| --- | --- | --- |
| `PROC_THREAD_ATTRIBUTE_PARENT_PROCESS` | Handle | Creates the process as if parented by the specified process (parent PID recording and some inheritance semantics follow the specified parent, not the caller) — used by supervisors and, abusively, for parent-PID spoofing |
| `PROC_THREAD_ATTRIBUTE_MITIGATION_POLICY` | `DWORD64` mask (and on newer Windows, a second mask via the extended form) | Sets the process mitigation policy bits that land in the `EPROCESS` mitigation flags group (below) |
| `PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY` | `DWORD` flags | Whether the process may create child processes (`PROCESS_CREATION_CHILD_PROCESS_RESTRICTED` and related values); enforced by the kernel on subsequent creations |
| `PROC_THREAD_ATTRIBUTE_JOB_LIST` | Array of job handles | Assigns the new process to one or more jobs atomically at creation, closing the assign-after-create race described in the job section |
| `PROC_THREAD_ATTRIBUTE_PROTECTION_LEVEL` | `DWORD` | Requests a protection level for the new process (subject to signing requirements; an unsigned caller cannot grant itself PPL) |
| `PROC_THREAD_ATTRIBUTE_SECURE_PROCESS_POLICY` / secure-process attributes | Policy structures | Used by secure / enclave-adjacent process types (VBS enclaves and trustlets use their own creation attributes through this same list mechanism) |
| `PROC_THREAD_ATTRIBUTE_WIN32K_FILTER` | Policy structure | Applies the Win32k system-call filter policy (the same policy settable later via mitigation policy) at creation |
| `PROC_THREAD_ATTRIBUTE_MACHINE_TYPE` and architecture attributes (newer Windows) | Machine enum | Selects the emulated / native architecture for the process on heterogeneous systems (for example Arm64EC / x64 emulation choices) |

The list must be built with the two-call sizing pattern
(`InitializeProcThreadAttributeList` first with `NULL` to learn the
required size), updated before creation, and deleted with
`DeleteProcThreadAttributeList`. The list is input-only and is consumed
during creation; changing a policy after the process exists is done with
`SetProcessMitigationPolicy`, not by rebuilding a list.

#### PROC_THREAD_ATTRIBUTE_MITIGATION_POLICY

The mitigation policy attribute carries a 64-bit mask of
`PROCESS_MITIGATION_POLICY`-family bits (the `ProcessCreator` /
`SetProcessMitigationPolicy` enumeration mirrors it). Each bit pair in
the mask is typically an enable/disable pair plus, for some policies, an
"audit" or "always on/off" companion. The policies most relevant to
process structure:

| Policy | What it changes structurally |
| --- | --- |
| DEP policy (`PROCESS_MITIGATION_DEP_POLICY`) | Whether data execution prevention is enabled / permanent for the process; interacts with the `NX` flags in `EPROCESS` and the image's own characteristics |
| ASLR policy (`PROCESS_MITIGATION_ASLR_POLICY`) | Force-relocate images, bottom-up randomisation, high-entropy VA (on 64-bit, enables the full high-entropy address space layout for the process) |
| Dynamic code policy (`PROCESS_MITIGATION_DYNAMIC_CODE_POLICY`) | Prohibits the process from generating or modifying executable code at runtime (`VirtualAlloc` with execute on new code, `VirtualProtect` to executable on writable code, JIT must use the sanctioned `VirtualAlloc2` / map-view-with-placeholder path); enforced in the memory manager against the process's mitigation flags |
| Strict handle check policy (`PROCESS_MITIGATION_STRICT_HANDLE_CHECK_POLICY`) | Invalid-handle use raises an exception instead of returning a failure code |
| System call disable policy (`PROCESS_MITIGATION_SYSTEM_CALL_DISABLE_POLICY`) | Disallows Win32k system calls entirely for the process (the process must never become a GUI thread; the TEB GDI/USER group is never initialised) |
| Extension point disable policy (`PROCESS_MITIGATION_EXTENSION_POINT_DISABLE_POLICY`) | Disables legacy extension points (AppInit DLLs, IME hooks, and similar load-into-process mechanisms) |
| Control Flow Guard policy (`PROCESS_MITIGATION_CONTROL_FLOW_GUARD_POLICY`) | Enables / audits CFG for the process; the loader validates the image's CFG metadata and the kernel records the policy state |
| Signature policy (`PROCESS_MITIGATION_BINARY_SIGNATURE_POLICY`) | Microsoft-signed-only (or store-signed) binary loading for the process: the code integrity path refuses unsigned DLL loads into the process |
| Font disable policy (`PROCESS_MITIGATION_FONT_DISABLE_POLICY`) | Non-system font loading is blocked (removes the GDI font-parsing surface) |
| Image load policy (`PROCESS_MITIGATION_IMAGE_LOAD_POLICY`) | No remote images, no low-integrity images, prefer System32 — constrains which paths the loader may map DLLs from |
| Child process / payload / side-channel policies (later additions) | Child creation restriction, export-address-filtering and payload restriction (anti-injection scrubbing of known payload DLL patterns), and side-channel isolation options on supported builds |

1. **The kernel copy is authoritative.** The bits land in the mitigation
   flags group of `EPROCESS` at creation (from the attribute) or when
   `SetProcessMitigationPolicy` (`NtSetInformationProcess` with the
   mitigation information class underneath) updates them. Enforcement
   points — the memory manager's dynamic-code checks, the loader's
   signature checks, Win32k's syscall filter — read the kernel state,
   not anything in the PEB. A process that patches its user-mode view of
   its policy has changed nothing.
2. **Most policies are one-way.** Once a policy such as dynamic-code
   prohibition or DEP-permanent is enabled, it cannot be disabled for
   that process; the information-class setter rejects attempts to clear
   latched bits. This is deliberate: a policy that compromised code could
   turn back off would not be a mitigation.
3. **Inheritance is policy, not accident.** A child process does not
   automatically inherit every mitigation of its parent; mitigations are
   set per creation (attribute list) or by system-wide policy
   (exploit-protection settings in Windows Security, which the loader /
   kernel apply at creation from the per-image registry configuration —
   the Image File Execution Options exploit-protection values). Auditing
   "why does this child run with different mitigations" therefore starts
   with the child's own creation attributes and its per-image system
   policy, not with the parent's runtime state.

#### References for this section

- Russinovich, M. E., Solomon, D. A., and Ionescu, A. *Windows Internals,
  Part 1* (7th edition, Microsoft Press): process and thread structures,
  `EPROCESS`/`ETHREAD`, scheduling, priorities and quantum, APCs, and job
  objects chapters.
- Russinovich, M. E., Solomon, D. A., Ionescu, A., and Yosifovich, P.
  *Windows Internals, Part 2* (7th edition, Microsoft Press): memory
  management interaction with process structures, working sets, and
  related dispatcher material.
- Yosifovich, P. *Windows Internals: What Every Administrator and
  Developer Should Know*-line and *Windows Kernel Programming* treatments
  of `EPROCESS`, `ETHREAD`, and APC mechanics (used as secondary
  exposition alongside the primary Windows Internals volumes).
- Microsoft Learn: Thread Pools and the thread pool API family
  (`CreateThreadpool`, `TP_POOL`, `TP_WORK`, `TP_TIMER`, `TP_WAIT`,
  `TP_IO`, callback environments and cleanup groups) under the Windows
  Win32 API documentation for Processes and Threads.
- Microsoft Learn: Job Objects family (job object overview, limit and
  accounting information classes, CPU rate control, notification limits,
  job-associated completion ports, and silos) under the Windows Win32 API
  documentation for Processes and Threads / Job Objects.
- Microsoft Learn: Process creation and attribute list family
  (`CreateProcess`, `STARTUPINFOEX`,
  `InitializeProcThreadAttributeList`, `UpdateProcThreadAttribute`,
  `PROC_THREAD_ATTRIBUTE_*` constants) and the process mitigation policy
  family (`GetProcessMitigationPolicy`, `SetProcessMitigationPolicy`,
  `PROCESS_MITIGATION_POLICY`) under the Windows Win32 API documentation.
- Microsoft Learn: `PEB`, `RTL_USER_PROCESS_PARAMETERS`, and `NT_TIB` /
  TEB reference pages, and the `NtQueryInformationProcess` /
  `PROCESS_BASIC_INFORMATION` documentation for the debugger PEB-read
  path.
- Geoff Chappell's documented structure research (geoffchappell.com):
  version-by-version documentation of `EPROCESS`, `KPROCESS`, `ETHREAD`,
  `KTHREAD`, `PEB`, and `TEB` layouts, used as the family reference for
  how field groups have moved across Windows releases.
- Johnson, M. and related Microsoft documentation on API sets
  (`ApiSetMap`, API-set schema and contract resolution) as published in
  Microsoft Learn and Windows SDK documentation.

## Deep dive: the object manager, handle tables and the registry

### The object manager as the kernel's resource broker

The Object Manager is the executive component that gives Windows a single,
uniform model for naming, retaining, securing, and accounting for kernel
resources. Files, processes, threads, events, mutants, semaphores, sections,
ports, devices, drivers, registry keys, tokens, jobs, timers, and dozens of
other resource kinds are all objects. User-mode code never manipulates the
underlying kernel data structure directly. It manipulates a handle that
refers to an object, and the Object Manager mediates every transition
between the handle and the object body.

This uniformity is deliberate. By forcing every resource through one broker,
Windows obtains:

- One namespace in which named objects can be created, opened, and found.
- One reference-counting discipline that decides when storage can be freed.
- One place where security descriptors are attached and checked.
- One handle abstraction that works identically across process boundaries.
- One quota and accounting hook for chargeable resources.
- One lifetime model: an object survives as long as either a pointer
  reference or an open handle keeps it alive.

The companion material on securable objects and access checks covers the
security descriptor evaluation itself. This section goes underneath that
layer: how objects are laid out in memory, how the namespace is organized,
how handle tables translate a small integer in a process into a pointer to
an object with a granted access mask, how drivers can interpose on handle
creation with object callbacks, and how the registry — itself built on top
of the Object Manager — stores keys and values in hives on disk and in
control blocks in memory.

Understanding this machinery matters for security work for three reasons.
First, many privilege and isolation boundaries are not enforced by an
access check in the abstract; they are enforced by which handles a process
actually holds, with which access mask, and whether a callback stripped
dangerous rights before the handle was granted. Second, handle and object
manipulation — duplication, inheritance, and leaks — is a recurring source
of elevation and denial-of-service conditions. Third, the registry is both
a configuration store and a persistence surface, and its on-disk cell
structure and in-memory caching determine what forensic tools can recover
and what filter drivers can observe.

### Object lifetime: pointer references versus handle references

Two distinct counters govern object lifetime, and confusing them is the
root of many misunderstandings.

| Reference kind | Incremented by | Decremented by | Meaning |
|---|---|---|---|
| Pointer reference | `ObReferenceObject`, successful lookup, handle table insertion | `ObDereferenceObject`, object deletion paths | Kernel code currently needs the object body to stay allocated |
| Handle reference | Handle creation (`ObOpenObjectByPointer`, `NtCreate*`, `NtOpen*`) | Handle close (`NtClose`, process exit cleanup) | Some handle table holds an entry that names the object |

An object is not freed when its handle count reaches zero if kernel code
still holds pointer references. Conversely, an object whose pointer count
is still positive but which has been marked for deletion is no longer
reachable by name. The Object Manager destroys the object body only when
the pointer count drops to zero, at which point the type's delete
procedure, if any, runs and the pool allocation is released.

Important consequences:

- Closing the last handle does not guarantee immediate destruction. A
  driver that referenced the object can keep it alive indefinitely.
- Opening a handle always takes a pointer reference for the duration of
  the handle. A handle leak is therefore also a memory retention leak.
- Named objects become unnamed once they are deleted or once the last
  handle to a temporary object closes, but unnamed does not mean freed.
- Process and thread objects linger after termination until all handles
  close and all pointer references drain. This is why a terminated
  process can remain visible to handle holders as a signaled object with
  queryable exit status long after its address space is gone.

### The object body and the object header

Every object consists of two parts in a single pool allocation conceptually
divided as:

```text
+-------------------------------+  <- allocation base (header start region)
| Optional header info blocks   |
|  - name info                  |
|  - quota info                 |
|  - handle info (some types)   |
|  - creator / process info     |
+-------------------------------+
| OBJECT_HEADER                 |
+-------------------------------+  <- pointer returned to most kernel callers
| Object body (type-specific)   |
|  e.g. EPROCESS, ETHREAD,      |
|  FILE_OBJECT, CM key body     |
+-------------------------------+
```

Callers outside the Object Manager normally hold a pointer to the body.
The header sits at a negative offset from the body pointer. Macros and
internal routines recover the header from the body pointer, and recover
optional info blocks from offsets recorded in the header itself. This
layout lets optional information exist only when needed: an unnamed
object pays no storage for name info, and a non-chargeable object pays
no storage for quota info.

#### OBJECT_HEADER fields, by group

The header is not documented as a stable ABI; its exact offsets change
between releases. Its field groups, however, are stable in purpose and
are what analysis, debugging, and driver writing reason about.

| Field group | Representative fields | Purpose |
|---|---|---|
| Lifetime | Pointer count, handle count | Reference counts described above; interlocked updates |
| Type identity | Type pointer | Points to the `OBJECT_TYPE` structure for the object's kind |
| Flags | Header flags bitmask | Marks kernel object, permanent object, exclusive object, object being deleted, and similar states |
| Info mask | Header info mask | Bitmask stating which optional info blocks precede the header |
| Name linkage | Directory entry linkage via name info | Connects a named object into its directory's hash/lookup structure |
| Security | Security descriptor pointer | Encoded pointer to the object's security descriptor (low bits carry flags such as whether the descriptor came from a default or was explicitly set) |
| Quota linkage | Quota block pointer via quota info | Connects chargeable objects to the quota block of the creating process/session |
| Wait linkage | Signal/wait state storage in the body header region | Dispatcher objects embed a wait header in the body so they can be waited on |
| Debug/trace | Object header trace and creator backtrace slots on checked/debug configurations | Aids leak and double-free diagnosis |

Notes on individual groups:

- **Pointer count and handle count.** Both are maintained with interlocked
  operations. Debuggers display them with commands such as `!object` and
  `!handle`. A high pointer count with a zero handle count usually means
  kernel components retain the object; a high handle count means many
  user-visible handles exist across one or more processes.
- **Type pointer.** This is the single most important field for dispatch.
  Given any object body, the Object Manager finds its type, and from the
  type it finds the procedures for parsing, closing, deleting, mapping
  generic rights, and evaluating security. Corruption or confusion of the
  type pointer historically underpinned type-confusion exploitation,
  which is one reason modern Windows protects object headers with pool
  hardening and validates type pointers in sensitive paths.
- **Security descriptor pointer.** The pointer is not stored raw: low bits
  are reused as flags because descriptors are aligned. Code must use the
  Object Manager and Security Reference Monitor helpers to read or assign
  it rather than dereferencing it directly.
- **Info mask.** Each bit corresponds to an optional block type. The
  Object Manager computes the body address by skipping the header, and
  computes each info block address by walking backward according to the
  mask. This is why adding name info to an existing object requires
  care: the allocation layout is fixed at creation.

#### Optional header info blocks

| Block | Present when | Contents, at group level |
|---|---|---|
| Name info (`OBJECT_HEADER_NAME_INFO`) | Object is named | Name string buffer reference, directory pointer, name hash/lookup support |
| Quota info (`OBJECT_HEADER_QUOTA_INFO`) | Object type is chargeable | Paged/nonpaged pool charges and process quota linkage for the object |
| Handle info (`OBJECT_HEADER_HANDLE_INFO`) | Type tracks per-process handle databases (notably process/thread objects) | Handle count database linkage used to enumerate which processes hold handles to the object |
| Process info / creator info | Configurations and types that track creators | Creating process/thread identity for diagnostics and auditing |
| Padding info | Alignment requirements on some architectures/builds | Keeps the body correctly aligned |

The name info block deserves emphasis. The object's name is not stored in
the fixed header. It lives in the name info block, which records the
containing directory object and the Unicode name. Renaming in the kernel
namespace is limited compared with file systems: most object types are
named once at creation and keep that name for life. Registry key names,
by contrast, are managed by the Configuration Manager inside hive cells,
not by the Object Manager name info — a distinction revisited later.

### Object types and type initializers

An object type is itself represented by an `OBJECT_TYPE` structure,
created during initialization by `ObCreateObjectType` (and its internal
variants) from an `OBJECT_TYPE_INITIALIZER`. Built-in types are created
by executive components during phase-0/phase-1 initialization; drivers
historically could create custom types, though modern driver models
strongly prefer the predefined types and framework abstractions.

Representative built-in types include:

| Type name | Body structure family | Typical creation path |
|---|---|---|
| `Process` | `EPROCESS` | `NtCreateProcessEx`, process manager |
| `Thread` | `ETHREAD` | `NtCreateThreadEx` |
| `File` | `FILE_OBJECT` | I/O manager via `NtCreateFile` |
| `Key` | Configuration Manager key body | `NtCreateKey`, `NtOpenKeyEx` |
| `Event` | Event body | `NtCreateEvent` |
| `Mutant` | Mutant body | `NtCreateMutant` |
| `Semaphore` | Semaphore body | `NtCreateSemaphore` |
| `Section` | Section body | `NtCreateSection` |
| `Token` | Token body | Security Reference Monitor |
| `Directory` | Directory body | `NtCreateDirectoryObjectEx` |
| `SymbolicLink` | Symbolic link body | `NtCreateSymbolicLinkObject` |
| `Device` | `DEVICE_OBJECT` | `IoCreateDevice` |
| `Driver` | `DRIVER_OBJECT` | I/O manager at driver load |
| `ALPC Port` | ALPC port body | `NtCreatePort` / ALPC APIs |
| `Job` | Job body | `NtCreateJobObject` |
| `Timer` | Timer body | `NtCreateTimer` |
| `Type` | `OBJECT_TYPE` itself | Object Manager initialization |

#### OBJECT_TYPE_INITIALIZER, field groups

When a type is created, its initializer supplies the behavior contract.
Field groups include:

- **Length and version fields.** Size of the initializer structure so the
  Object Manager can tolerate evolution across releases.
- **Object type flags.** Whether objects of this type support names,
  whether they are allocated from paged or nonpaged pool expectations,
  whether they maintain type lists, whether they support security, whether
  handle databases are maintained, and whether default charging applies.
- **Pool type and charges.** Default pool type for bodies, and the paged
  and nonpaged pool charges attributed to each object and each open
  handle instance.
- **Generic mapping.** Pointer to a `GENERIC_MAPPING` structure (below).
- **Valid access mask.** The full set of access bits meaningful for the
  type, used to reject masks containing undefined rights.
- **Procedure pointers.** The type's callback contract:
  - *Dump procedure* — debugger display support.
  - *Open procedure* — called on handle open for types that need it.
  - *Close procedure* — called when a handle closes, with the counts of
    remaining handles/references so the type can react to last-close.
  - *Delete procedure* — called when the object is finally destroyed.
  - *Parse procedure* — called during name lookup when lookup must
    continue inside the object (central to files and registry keys).
  - *Security procedure* — get/set/query security descriptor handling,
    often the default Object Manager implementation.
  - *Query name procedure* — returns the object's name for callers that
    hold only a body pointer.
  - *Okay-to-close procedure* — veto hook consulted before a handle to
    the object is closed in another process's context in specific paths.

Not every type supplies every procedure. Null entries select default
Object Manager behavior. The parse procedure is the most architecturally
significant: it is what makes the namespace extensible. When name lookup
reaches a file object representing a directory or a key object
representing a registry key, the Object Manager hands the remaining path
to that type's parse routine and lets the owning component — the I/O
manager/file system or the Configuration Manager — resolve the rest.

#### Type lists and object accounting

Types that opt into maintaining a type list link every live object of
that type into a list anchored in the `OBJECT_TYPE`. Debuggers and
diagnostic tools walk these lists to enumerate, for example, all process
objects or all file objects. The type also maintains counters such as
total objects created and high-water marks in some builds, which feed
pool and object diagnostics. These lists are internal bookkeeping, not
an enumeration API for drivers; user-mode enumeration uses documented
system information classes and tools instead.

### Generic mapping and access masks

Access masks are 32-bit values. The low bits are type-specific rights,
a middle band carries standard rights common to all securable objects,
and the high bits carry generic rights and system-defined flags.

| Bit region | Contents |
|---|---|
| Type-specific rights (low 16 bits typically) | e.g. `PROCESS_TERMINATE`, `FILE_READ_DATA`, `KEY_QUERY_VALUE` |
| Standard rights | `DELETE`, `READ_CONTROL`, `WRITE_DAC`, `WRITE_OWNER`, `SYNCHRONIZE` |
| Special flags | `ACCESS_SYSTEM_SECURITY`, maximum-allowed indicator |
| Generic rights | `GENERIC_READ`, `GENERIC_WRITE`, `GENERIC_EXECUTE`, `GENERIC_ALL` |

No component is supposed to store or compare generic rights directly
against a security descriptor. Before an access check, generic rights
must be translated through the type's generic mapping into the concrete
combination of specific and standard rights they stand for. Each
`GENERIC_MAPPING` contains four masks:

| Mapping entry | Meaning |
|---|---|
| Generic read mask | Concrete rights granted when `GENERIC_READ` is requested |
| Generic write mask | Concrete rights granted when `GENERIC_WRITE` is requested |
| Generic execute mask | Concrete rights granted when `GENERIC_EXECUTE` is requested |
| Generic all mask | Concrete rights granted when `GENERIC_ALL` is requested |

Example — a simplified view of how the same generic request expands
differently per type:

| Requested | For a key object expands toward | For a process object expands toward |
|---|---|---|
| `GENERIC_READ` | Query value, enumerate subkeys, enumerate values, notify, read control | Query information, query limited information, VM read, read control (as defined by the process type mapping) |
| `GENERIC_WRITE` | Set value, create subkey, write DAC/owner as mapped | Create thread, VM operation/write, duplicate handle, set information, as mapped |
| `GENERIC_ALL` | Full key access set (`KEY_ALL_ACCESS` family) | Full process access set (`PROCESS_ALL_ACCESS` family) |

Two operational rules follow:

1. **Mapping happens early.** Object creation/open paths call the mapping
   logic (exposed to kernel code through helpers such as
   `RtlMapGenericMask` and performed internally by the Object Manager)
   so that the handle table ultimately stores only concrete rights.
2. **The stored granted mask is concrete.** When a debugger shows the
   access mask on a handle entry, it shows the post-mapping, post-check
   mask — which is why comparing raw requested masks from a trace with
   granted masks from a handle dump can appear inconsistent.

`MAXIMUM_ALLOWED` is a request flag, not a right. It asks the access
check to grant the largest subset of the requested rights that the
descriptor permits. Object callbacks and other post-check filters can
still remove rights from that result, which is central to the handle
stripping discussion below.

### Object directories and the kernel namespace

Named objects live in a hierarchical namespace implemented with directory
objects. A directory object is a container whose body holds a lookup
structure (a hash-indexed table in current implementations) mapping name
strings to object pointers, plus a shadow directory pointer used for
session and namespace isolation in specific cases.

Properties of the namespace:

- Names are Unicode, case-insensitive for lookup, and case-preserving in
  storage, matching the general Windows object naming rule.
- The root directory is named `\`. It has no parent and is created during
  Object Manager initialization.
- Directories can themselves be named and nested, producing paths such as
  `\Device\HarddiskVolume1` or `\Sessions\1\BaseNamedObjects`.
- A directory's security descriptor controls who may create objects in it
  and who may traverse/open objects through it. Namespace isolation for
  sessions and silos is built by giving each session its own directories
  with restrictive descriptors and by redirecting lookups into them.
- Lookup is reference-counted at every step: resolving a path takes
  references on intermediate directories and on the final object so none
  can be freed mid-parse.

The namespace is not the file system namespace and not the registry
namespace, but it is the doorway to both. `\Device` entries are the
device objects that file system and volume drivers attach to, and the
registry's root key objects are anchored under `\REGISTRY`. A file path
such as `C:\Windows\file.txt` becomes an object namespace path during
I/O processing, as described in the symbolic link section below.

#### Well-known directories

| Directory | Contents | Notes |
|---|---|---|
| `\` | Root of the namespace | Created at Object Manager init; holds top-level directories |
| `\Device` | Device objects created by drivers | `IoCreateDevice` names live here; volumes, physical devices, control devices |
| `\GLOBAL??` | Global DOS device namespace | The session-independent backing store for global symbolic links such as drive letters defined for the whole machine |
| `\??` | Per-logon-session DOS device view | A symbolic link or per-session directory view that resolves through session structures to the caller's DOS devices directory |
| `\Sessions` | Per-session namespace roots | `\Sessions\<id>\BaseNamedObjects`, `\Sessions\<id>\Windows`, and related session structures |
| `\BaseNamedObjects` | Legacy/global named-object location in session 0 context | Shared named events/mutants/sections for services; session-scoped variants live under `\Sessions` |
| `\RPC Control` | ALPC/RPC endpoint objects | Named ports used by RPC endpoints appear here |
| `\REGISTRY` | Registry root anchoring | Configuration Manager mounts hive root key objects beneath it |
| `\KernelObjects` | Kernel-internal named objects | Events and objects used by executive components themselves |
| `\Security` | Security subsystem objects | LSA-related objects |
| `\Windows` | Windowing subsystem objects | Win32k-related namespace anchors (session-scoped variants exist) |
| `\KnownDlls` and per-session KnownDlls | Section objects for known DLLs | Speeds loader mapping of system DLLs; session variants under `\Sessions` |
| `\ArcName` | ARC firmware device names | Boot-time device naming compatibility |
| `\Nls` | National Language Support sections | Code page and locale data sections |
| `\FileSystem` | File system driver and recognizer objects | Filter and recognizer registration anchors |

Not every entry exists on every SKU or configuration, and session-scoped
copies multiply several of them. Tools such as WinObj (Sysinternals)
render this namespace live and are the fastest way to build intuition:
expanding `\Device` on a real machine shows the layering of volume,
file system, and filter device objects concretely.

#### Private namespaces

Beyond the built-in directories, applications can create private
namespaces with boundary descriptors (`CreatePrivateNamespace` and
related APIs). A private namespace is a directory object whose access
is gated by a boundary descriptor containing required SIDs. Named objects
created with the namespace prefix are visible only to processes that can
open the namespace with a matching token. This mechanism underpins some
sandboxing and multi-instance designs and is a reminder that "named
object squatting" — pre-creating a well-known named object to intercept
or deny a victim — is mitigated both by directory ACLs and by private
namespaces, not by obscurity of the name.

### Symbolic links and drive-letter resolution

A symbolic link object contains a target path string. When name lookup
encounters a symbolic link, it substitutes the target (plus any
unconsumed remainder of the original path) and restarts or continues
lookup. Links can chain: a link may point into a path containing another
link, and the Object Manager bounds reparsing to prevent infinite loops.

DOS drive letters are symbolic links. The classic resolution chain for
opening `C:\Windows\notepad.exe` from a user process is:

1. The Win32 layer translates the DOS path into an NT path, typically
   `\??\C:\Windows\notepad.exe`, unless the caller uses an explicit
   device path or a path form that bypasses DOS translation.
2. `\??` resolves, for the calling logon session, to that session's DOS
   devices directory (implemented through session namespace structures
   pointing at the appropriate `\GLOBAL??` view and per-session links).
3. `C:` in that directory is a symbolic link object whose target is a
   device path such as `\Device\HarddiskVolume<N>`.
4. Lookup reaches the volume device object. The device object's type has
   a parse procedure (supplied via the I/O manager), so the Object
   Manager invokes parsing with the remaining path `\Windows\notepad.exe`.
5. The file system takes over, resolves directories and the file, checks
   access at each securable step it owns, and on success creates a file
   object and returns a handle.

Other everyday links follow the same pattern:

| Link example | Typical target family | Purpose |
|---|---|---|
| `C:`, `D:` under DOS devices | `\Device\HarddiskVolume<N>` | Volume access by letter |
| `PhysicalDrive<N>` | `\Device\Harddisk<N>` | Raw disk access (highly privileged) |
| `NUL`, `CON`, `COM1`, `LPT1` | Device objects in `\Device` | Legacy DOS device compatibility |
| `\DosDevices` | Alias for the DOS devices directory | Historical name retained for compatibility |
| `\SystemRoot` | Boot volume Windows directory path | Early boot and configuration references |
| Object directory links under `\Sessions` | Session-specific targets | Redirect a generic name to a per-session directory |

Symbolic links are also a security surface:

- **Link target control.** Whoever can create or replace a link in a
  directory that a privileged component parses can redirect that
  component. Directory ACLs on `\GLOBAL??` and session directories are
  therefore security-critical.
- **Per-session shadowing.** A link defined in a user's session namespace
  shadows the global definition for that session only. This is by design
  for drive mappings (network redirector drive letters are per-logon
  links), but it also means a privileged service in session 0 does not
  see an interactive user's mapped drives — a perennial source of
  "works interactively, fails as a service" bugs.
- **Time-of-check issues.** Because links are re-parsed on each open,
  defenses for link-following attacks belong in the parsing component
  (for example, file systems and setup tools re-checking final paths),
  not in a one-time string comparison by the caller.

### Name lookup and ObReferenceObjectByName

Kernel components that need an object by path use
`ObReferenceObjectByName`. At concept level, the routine:

1. Takes a fully qualified object path (`UNICODE_STRING`), the object
   type pointer for the expected type, an access state / desired access,
   a requested access mode (kernel or user), a parse context, and
   related parameters.
2. Walks the namespace from the root (or from a caller-supplied root
   directory handle in the relative variant, `ObOpenObjectByName` /
   handle-based opens).
3. At each directory, looks up the next path element, taking a pointer
   reference on the object found.
4. Follows symbolic links by restarting lookup with the substituted path.
5. When the next object has a parse procedure and path elements remain,
   delegates the remainder to that procedure, which may return a
   different object (for example, a file object) plus the unconsumed
   remainder semantics defined by the parser.
6. On reaching the final object, verifies that the object's type matches
   the expected type. A mismatch fails the call — this type check is a
   deliberate defense against tricking a caller into operating on the
   wrong kind of object.
7. Returns the object pointer with a reference taken. The caller must
   eventually call `ObDereferenceObject`.

User-mode opens (`NtOpenProcess`, `NtOpenKeyEx`, `NtCreateFile`, and the
Win32 wrappers over them) run the same machinery with additional steps:
desired-access mapping, a security check against the final object's
descriptor (and parent directory traversal checks), handle creation in
the caller's handle table, and object callback invocation for the types
that support callbacks.

Two lookup details matter for analysts:

- **Case and separator handling.** Object paths use `\` separators and
  are matched case-insensitively. Trailing and repeated separators are
  normalized by the parser in defined ways; assuming byte-exact path
  equality when comparing logged paths with policy rules is a common
  source of filter bypasses.
- **Partial parses are normal.** A parse procedure can consume only part
  of the remaining path and return a status indicating reparsing is
  needed (classically for file systems returning a new path, for example
  after a mount point or symlink reparse). The Object Manager loops
  until the path is fully consumed, a final object is produced, or the
  reparse bound is exceeded.

### Handle tables: from a small integer to an object

A handle is a process-scoped index into a handle table, not a pointer and not a global identifier. The same numeric handle value in two processes almost always names different objects; a handle value is only meaningful together with the process whose table it indexes — a fact that `DuplicateHandle`, debugging tools, and handle-leak investigations all depend on. Each process (`EPROCESS`) points to its handle table, represented by a `HANDLE_TABLE` structure owned by the Object Manager. The kernel itself uses a separate, system-wide handle table for kernel handles (below). Handle tables provide translation from handle value to entry under a lock discipline that tolerates concurrent creation, duplication, and close; storage of the granted access mask and handle attributes per entry, so the object body need not record who holds what rights; enumeration support for diagnostics (`NtQuerySystemInformation` handle information classes, debugger `!handle`); and cleanup on process exit, where every remaining entry is closed, invoking close procedures and dereferencing objects.

Handle values are multiples of four. The low bits are not part of the index in the classic encoding; handle values step by four as entries are allocated (successive handles commonly appear as `0x4`, `0x8`, `0xC`, ... in a fresh process, though no code may rely on a specific sequence). Free entries are recycled through free lists in the table, so a closed handle value can reappear later naming a completely different object — the classic handle reuse hazard for code that caches handles without lifetime discipline.

#### The three-level handle table

A single flat array sized for the maximum handle count would waste memory for the overwhelmingly common case of processes with a few hundred handles. The handle table is therefore a three-level structure, analogous in spirit to a page table:

| Level | Structure | Role |
|---|---|---|
| Top level (Level 2) | Array of pointers to mid-level tables | Present only in processes with very large handle counts |
| Mid level (Level 1) | Array of pointers to leaf tables | Present once the process exceeds one leaf table |
| Leaf level (Level 0) | Array of handle entries | The actual entries; each leaf covers a fixed block of handle indexes |

A small process has a single leaf table pointed to directly, with the level encoded in the table root pointer's low bits. As the process creates more handles, the Object Manager promotes the table: first allocating a mid-level array whose first entry points at the existing leaf, later a top-level array. Promotion is transparent to handle values already issued; an existing handle keeps naming the same entry. Sizing facts, stated structurally rather than as fixed constants (exact capacities are implementation details that have varied by release and architecture): each leaf table holds a fixed, power-of-two number of entries; each mid-level entry covers one leaf, so the mid level multiplies capacity by the number of pointers per page-sized array; the three levels together support a maximum handle count per process in the tens of millions, far beyond any sane workload; practical limits (pool, memory, per-process handle quotas in specific subsystems such as USER/GDI) bite long before the table structure itself is exhausted; and handle table storage is charged against kernel pool, so a process opening millions of handles consumes real kernel memory even if each object is tiny — handle exhaustion is a kernel resource issue, not merely an application bug.

Lookup walks the levels using successive bit-fields of the handle index: top bits select the mid-level table, next bits select the leaf, low bits select the entry within the leaf. The walk is performed under the handle table's locking scheme — a push-lock based scheme in modern implementations, with a lock-free fast path for entry reference in some operations — because handle operations are extremely frequent and must scale across processors.

#### Handle entry contents

Each leaf entry is a `HANDLE_TABLE_ENTRY`. Like the object header, its exact layout is internal and version-dependent; its information groups are stable:

| Entry group | Contents | Purpose |
|---|---|---|
| Object pointer (encoded) | Pointer to the object header, encoded with flag bits in the low bits | Locates the object; low bits reused because headers are aligned |
| Granted access mask | Concrete (post-mapping, post-check) access mask for this handle | Every later use of the handle is authorized against this mask, not against the descriptor |
| Attributes | `OBJ_INHERITABLE`, `OBJ_PROTECT_CLOSE`-derived state and related per-handle flags | Controls inheritance and close protection |
| Lock/reference state | Entry lock bit / reference tracking encoded with the pointer | Lets a thread pin the entry while dereferencing the object safely during close races |

Key semantics:

- **The granted mask lives in the entry, not the object.** Two handles to the same object in the same process can carry different masks — one read-only, one full control — because each was checked and stored independently. Any API that acts "through a handle" validates the operation against the entry's mask via `ObReferenceObjectByHandle` and its variants.
- **The pointer is encoded.** The stored value is the object header address with low bits used for entry state. Code outside the Object Manager must never fabricate or decode entries directly; `ObReferenceObjectByHandle`, `ObReferenceObjectByHandleWithTag`, and related routines perform the decode, validate the handle, take a pointer reference on the object, and return the body pointer plus, optionally, the granted mask and handle information.
- **Free entries are linked, not meaningfully zeroed.** A free entry's fields participate in the table's free-list linkage. Reading a handle table snapshot therefore requires distinguishing allocated entries from free slots; tools that dump raw tables without this care report phantom objects.

A worked example of the translation, at concept level:

```text
Process P calls NtWriteFile with handle 0x1C
  -> ObReferenceObjectByHandle(0x1C, FILE_WRITE_DATA, *IoFileObjectType, ...)
     - indexes P's handle table at entry for 0x1C
     - finds entry: encoded header pointer, granted mask includes write rights
     - verifies requested access is subset of granted mask
     - increments the FILE_OBJECT pointer count, returns body pointer
  -> I/O manager performs the write using the FILE_OBJECT
  -> ObDereferenceObject(FILE_OBJECT) when done
```

If the granted mask lacks the requested right, the call fails with `STATUS_ACCESS_DENIED` even if the object's security descriptor would have allowed the caller to open a new, more powerful handle. Possession of a weak handle cannot be upgraded in place; the caller must open a new handle and pass a new access check (and new callback filtering).

#### Handle attributes

| Attribute | Set via | Effect |
|---|---|---|
| Inheritable (`OBJ_INHERITABLE` at creation; `HANDLE_FLAG_INHERIT` at Win32 layer) | Object attributes at creation; `SetHandleInformation` | Handle is copied into a child process created with handle inheritance enabled |
| Protect from close (`HANDLE_FLAG_PROTECT_CLOSE`) | `SetHandleInformation`; kernel equivalents | `NtClose`/`CloseHandle` on the handle fails unless close-protection is first removed or a forced-close path is used; used by runtimes to guard critical handles |
| Kernel handle (`OBJ_KERNEL_HANDLE`) | Kernel-mode creation only | Handle belongs to the kernel handle domain (below) |
| Exclusive / audit attributes | Creation flags and security auditing settings | Control exclusivity and whether handle use generates audit records |

The `OBJECT_ATTRIBUTES` structure is how callers supply these at creation/open time: it carries the root directory handle (for relative names), the object name, the attribute flags, and the security descriptor / security quality-of-service for creations. Nearly every `NtCreate*`/`NtOpen*` signature is, at heart, an `OBJECT_ATTRIBUTES` plus type-specific parameters.

### Handle creation, inheritance, and duplication

Handles enter a table by four routes: (1) **create/open by name** — the namespace walk and access check succeed and the Object Manager inserts an entry with the granted mask; (2) **create/open by pointer (kernel)** — a driver holding an object pointer calls `ObOpenObjectByPointer` to mint a handle, subject to access checks appropriate to the supplied access state; (3) **duplication** — an existing entry is copied within or across tables, possibly with a reduced mask; (4) **inheritance** — at process creation, entries marked inheritable are copied from the parent's table into the child's table. In all routes the object's handle count increments and a pointer reference backs the entry for its whole lifetime.

#### Inheritance semantics

Inheritance is opt-in twice over: the handle must be marked inheritable, and the creating process must request inheritance when it creates the child (`bInheritHandles` in `CreateProcess`). When both hold, every inheritable handle in the parent is duplicated into the child with the same granted access mask and the inheritable attribute preserved. The child receives no indication of which values were inherited except by convention: standard handles are passed through startup info, and since Windows Vista-era hardening, an explicit list of handles to inherit can be supplied via a process attribute (`PROC_THREAD_ATTRIBUTE_HANDLE_LIST`). The explicit list is the safe pattern: without it, *all* inheritable handles leak into the child, including handles the developer forgot were inheritable. Sockets and many runtime handles emulate or extend the same model at their own layer; the kernel rule remains the reference point.

Security implications are direct. An inheritable handle to a powerful object (a process handle with broad rights, a file handle to a sensitive file opened before a privilege drop, a token handle) silently extends that power to every descendant. Auditing inheritance flags on handles held by services that spawn child processes is a standard review item. Conversely, non-inheritable handles cannot be passed to a child at creation time at all; the parent must duplicate them explicitly after creation if sharing is intended.

#### Duplication: DuplicateHandle and ZwDuplicateObject

User mode calls `DuplicateHandle`; kernel mode calls `ZwDuplicateObject` / `NtDuplicateObject`. Both funnel into the same Object Manager logic. Parameters that define the operation:

| Parameter | Meaning |
|---|---|
| Source process handle | Process whose table contains the source handle (may be the caller) |
| Source handle | Entry to copy |
| Target process handle | Process whose table receives the new handle (may be the caller, may be another process) |
| Desired access | Mask for the new handle; zero means "same as source" |
| Handle attributes | Whether the new handle is inheritable |
| Options | `DUPLICATE_SAME_ACCESS`, `DUPLICATE_CLOSE_SOURCE` |

Rules enforced by the implementation:

- **Duplication never widens rights.** If `DUPLICATE_SAME_ACCESS` is not specified, the requested mask must be a subset of the source entry's granted mask; asking for more fails. With `DUPLICATE_SAME_ACCESS`, the new entry copies the source mask exactly and the desired-access parameter is ignored.
- **The caller needs rights on both processes.** To duplicate into or out of another process, the caller must hold handles to the source and target processes with `PROCESS_DUP_HANDLE`. This right is therefore one of the most sensitive process rights: possession of `PROCESS_DUP_HANDLE` on a privileged process is effectively a route to every handle that process holds, subject to protected-process restrictions and object callbacks.
- **`DUPLICATE_CLOSE_SOURCE` is atomic with the copy.** The source entry is closed as part of the same operation — the standard pattern for handing a handle to another process exactly once, and for moving (rather than sharing) ownership.
- **Pseudo-handles are special-cased.** Duplicating the current-process pseudo-handle produces a real handle to the process object; similar rules apply to the current-thread pseudo-handle. A pseudo-handle itself is a constant, is not an entry in any table, needs no closing, and cannot be inherited or duplicated as-is.
- **Some object types restrict duplication in effect.** The type's behavior and the granted mask govern what the new handle can do; duplicating a handle does not bypass type-specific rules (for example, duplicating a file handle shares the underlying file object, including its file position semantics for synchronous handles — a frequent surprise when a duplicated handle is used concurrently).

Typical legitimate uses: a broker process passing a file, pipe, or section handle to a worker; a parent preparing a child's standard handles; a monitoring tool duplicating a handle out of a target for inspection (which is exactly why the right is gated). Typical abuse patterns in offensive research revolve around finding a privileged process with a duplicable, overly broad handle and a caller that can obtain `PROCESS_DUP_HANDLE` — defenses are least-privilege process descriptors, Protected Process Light (PPL), and object callback stripping of `PROCESS_DUP_HANDLE` itself on sensitive processes.

### Handle leaks and reliability

A handle leak is a failure to close handles that are no longer needed. Because each entry pins its object with a pointer reference and consumes handle table storage, leaks degrade the whole machine, not just the leaking process:

| Leak scale | Observable effect |
|---|---|
| Hundreds | Noise in handle counts; usually harmless, indicates a bug |
| Tens of thousands | Noticeable pool growth; object-specific pressure (e.g. unclosed file handles keep files locked and undeletable) |
| Hundreds of thousands to millions | Severe pool pressure, slow handle operations, subsystem failures; some object kinds exhaust global resources (desktop heap and USER/GDI quotas fail far earlier for window-related handles) |

Leak-specific hazards by object kind: **file handles** keep the file object alive — deletions pend, sharing violations persist, and volume dismounts can be blocked; **registry key handles** keep key control blocks cached and can block hive unload; **process/thread handles** keep terminated process/thread objects in memory and keep exit-status and accounting data alive; **event/mutant/semaphore handles** keep named objects present in the namespace, changing the behavior of "create if not exists" logic in other components — a leaked named mutant can make a single-instance application believe another instance is running; **section handles** keep the section and its backing store charged.

Diagnosis workflow (defensive/operational): (1) Confirm the leak — watch the process handle count over time (Performance Monitor, Task Manager's Handles column, Process Explorer); a monotonic climb correlated with a repeated operation is the signature. (2) Identify the type — Process Explorer's handle view, or `handle.exe` (Sysinternals) snapshots diffed across an interval, show which object type accumulates. (3) Identify the site — application-level tracing (ETW handle tracing where available, debugger breakpoints on create/close paths in a test environment, or code review of error paths; leaks cluster on early-return branches where a success-path close was skipped). (4) Fix by construction — RAII wrappers in C++, `using`/`try-finally` in managed code, and a rule that every create/open has a textually paired close on all paths. Kernel-side, drivers leak pointer references (`ObReferenceObject` without a matching dereference) more often than handles; the symptom is objects that never free, visible in debugger object listings with inflated pointer counts. The discipline is identical: pair every reference, on every path, and verify with driver verifier's pool and handle tracking where applicable.

### Object callbacks and handle stripping

Object callbacks let a driver interpose on handle creation and duplication for process and thread objects (the types enabled for this mechanism). The facility exists primarily for security products: it is how anti-malware and EDR drivers reduce the rights granted when any process — including a potentially hostile one — opens a handle to a protected process.

#### Registration: ObRegisterCallbacks

A driver builds an `OB_CALLBACK_REGISTRATION` structure containing:

| Registration element | Contents |
|---|---|
| Version | Structure version expected by the OS |
| Operation registration count | Number of `OB_OPERATION_REGISTRATION` entries |
| Altitude string | Unicode string declaring the callback's altitude (below) |
| Registration context | Opaque pointer passed to every invocation |
| Operation registrations | One per object type: the type pointer (`PsProcessType` / `PsThreadType`), the operations of interest, and pre-/post-operation callback pointers |

Each `OB_OPERATION_REGISTRATION` selects operations (`OB_OPERATION_HANDLE_CREATE` and/or `OB_OPERATION_HANDLE_DUPLICATE`), a **pre-operation callback** (`POB_PRE_OPERATION_CALLBACK`) invoked before the handle operation completes while the outcome can still be modified, and a **post-operation callback** (`POB_POST_OPERATION_CALLBACK`) invoked after the operation with the result — observational (logging, ETW, telemetry); it cannot change the granted result. Registration returns a handle that the driver passes to `ObUnRegisterCallbacks` during unload. Drivers using this facility must be signed appropriately and, for process/thread protection scenarios, the loading and eligibility rules tie into the early-launch anti-malware (ELAM) and protected service ecosystems; an unsigned or ineligible driver cannot simply register and start stripping handles on a modern system.

#### The pre-operation callback and stripping

The pre-operation callback receives an `OB_PRE_OPERATION_INFORMATION` describing the operation (create or duplicate), the target process or thread object body, handle parameters for creates (desired access, original desired access), duplicate parameters (source handle's granted access, desired access for the copy, source/target process context), per-invocation call context storage for communicating with its own post-callback, and whether the operation is creating a kernel handle. The callback's power is narrow and precise: it may **reduce** the granted access mask by clearing bits in the parameters' desired-access field. It cannot widen access, cannot redirect the operation to a different object, and (by contract) should not fail the operation outright through this interface — denial is achieved by clearing all meaningful rights or is handled by other layers. The canonical use:

```text
Pre-operation callback for OB_OPERATION_HANDLE_CREATE on a process object:
  if target process is protected and caller is not on the allow list:
     Parameters->DesiredAccess &= ~(dangerous subset of PROCESS_ALL_ACCESS)
     specifically clear, as policy dictates, some or all of:
        PROCESS_CREATE_THREAD
        PROCESS_VM_OPERATION
        PROCESS_VM_WRITE
        PROCESS_DUP_HANDLE
        PROCESS_SUSPEND_RESUME
        PROCESS_TERMINATE
        PROCESS_SET_INFORMATION (selectively)
     leave, if policy allows, query/synchronize rights such as
        PROCESS_QUERY_LIMITED_INFORMATION and SYNCHRONIZE
```

The result: the caller still gets a handle (so naive existence checks succeed), but the handle cannot be used to inject a thread, write memory, or duplicate further handles out of the victim. This is the mechanism behind much of the "access denied when malware opens `PROCESS_ALL_ACCESS` on the AV process" behavior, and it is also why legitimate debuggers and profilers must be allow-listed or signed to expected levels — stripping applies to them equally unless policy exempts them. Complementary layers: **Protected Process Light (PPL)** restricts who may open a protected process at all and with what signer-level-dependent rights; object callbacks operate alongside PPL, including on non-PPL processes that a product chooses to defend. **Thread objects** get the same treatment: stripping `THREAD_SET_CONTEXT`, `THREAD_SUSPEND_RESUME`, and similar rights on duplicate/create blunts cross-process thread manipulation.

#### Altitude

Every callback registration declares an altitude — a decimal string assigned within ranges administered by Microsoft for the relevant callback families. Altitude determines invocation order: for pre-operation callbacks, higher altitudes run first; post-operation callbacks run in the reverse order. The ordering matters because stripping is cumulative and monotonic: once a higher-altitude callback clears a right, lower-altitude callbacks see the already-reduced mask. Products request altitudes in the range assigned for their category (security, encryption, and so on) rather than choosing arbitrary numbers; colliding or squatted altitudes break ordering guarantees and are a supportability problem, not a clever trick.

#### Limits of the mechanism

Only process and thread object handle operations are covered by `ObRegisterCallbacks`. File, key, and token handle operations are policed by their own stacks (file system minifilters, registry callbacks, and security descriptor checks respectively). Stripping happens at handle creation/duplication time; it does not retroactively weaken handles that already exist. A kernel-mode adversary is outside this threat model: callbacks are a defense against user-mode callers, not against other drivers.

### Kernel handles versus user handles

The kernel needs handles too — as a uniform way to hold objects across contexts where a raw pointer plus manual reference counting would be error-prone — but kernel handles must never be confused with handles belonging to whatever process happens to be current.

| Property | User handle | Kernel handle |
|---|---|---|
| Table | The owning process's handle table | The system (kernel) handle table |
| Value marking | Ordinary handle value | Value has the kernel-handle encoding; the system recognizes it regardless of current process |
| Creation | Normal create/open in a process context | Creation with `OBJ_KERNEL_HANDLE` in `OBJECT_ATTRIBUTES`, from kernel mode |
| Valid context | Only in the owning process (or via duplication machinery) | Any process context, because lookup goes to the system table |
| Close | `NtClose`/`CloseHandle` in the owning process | `ZwClose` from kernel mode; user mode must never be handed the raw value |
| Risk if leaked to user mode | Normal handle semantics | Severe: a user process that learns and uses a kernel handle value could act on an object with kernel-granted rights; the kernel validates handle origin in sensitive paths and treats exposure as a bug class |

Rules drivers live by: always create with `OBJ_KERNEL_HANDLE` when a handle will be used in arbitrary process context or stored beyond the current call in a context not tied to one process — omitting the flag creates a handle in the *current* process's table, a classic driver bug whose symptom is failure (or worse, aliasing an unrelated user handle) when the code later runs in a different process context; always close kernel handles with `ZwClose`, and user-context handles with the routine appropriate to how they were created; `ObReferenceObjectByHandle` validates the handle against the caller's declared access mode and handle domain, so passing a kernel handle where a user handle is expected (or the reverse) fails rather than silently translating; and the system handle table is enumerable in diagnostics as the handle list of the System process view, so a driver leaking kernel handles shows up there, unattributed to any user process.

Closely related is the notion of **previous mode** (`KernelMode` vs `UserMode`) threaded through reference-by-handle calls: it controls whether the supplied handle is interpreted as a kernel handle, whether pointers supplied by the caller are probed as user memory, and which access checks apply. Most "confused handle" vulnerabilities reduce to a path where attacker-controlled handle values reached a routine that interpreted them with kernel-mode trust.

### Enumerating handles and objects for analysis

Defensive tooling builds on three documented surfaces:

| Surface | What it shows | Typical tool |
|---|---|---|
| Per-process handle query (system information classes for handles) | Every handle in every process: owning PID, object address, type index, granted mask, handle value | Process Explorer, `handle.exe`, EDR telemetry |
| Object namespace enumeration | Named objects and directories | WinObj, `NtQueryDirectoryObject`-based tools |
| Debugger object commands | Live object headers, reference counts, type info, handle table contents | WinDbg `!object`, `!handle`, `!process`, pool/object extensions |

Analyst notes: type indexes in handle query results are per-boot values mapped through the object type information class — never hard-code a type index across machines or boots; an object's address in a snapshot lets an analyst correlate a handle to a specific object instance (for example, proving that two processes hold handles to the *same* section object); and handle enumeration is a snapshot under change, so entries can close between enumeration and use — tools must tolerate vanishing handles, and conclusions drawn from a single snapshot (for example, "process X holds a handle to Y") should be corroborated when they drive an incident decision.


### The registry: a database built on the Object Manager

The registry is a hierarchical database of keys and values that is also, formally, a set of kernel objects. The Configuration Manager (CM) owns it. When a process opens `HKEY_LOCAL_MACHINE\SOFTWARE\...`, the Win32 registry API translates the path into an NT path under `\REGISTRY`, the Object Manager walks to the appropriate key object, and the key object's parse procedure — supplied by the Configuration Manager — resolves the remainder of the path inside the hive data structures. From then on, the caller holds an ordinary handle whose object is a CM key object, and generic Object Manager rules (handles, access masks, duplication, inheritance) apply unchanged. Layering, top to bottom: Win32 registry APIs (`RegOpenKeyEx`, `RegQueryValueEx`, `RegSetValueEx`, ...) handle path translation (`HKEY_*` predefined keys to NT paths), ANSI/Unicode conversion, and remote registry support; the native API (`NtOpenKeyEx`, `NtQueryKey`, `NtEnumerateKey`, `NtQueryValueKey`, `NtSetValueKey`, ...) is the system-call entry into the Object Manager + Configuration Manager; the Configuration Manager owns key/value semantics, hive management, caching, callbacks, transaction integration, and virtualization and redirection decisions; the hive storage layer maintains the in-memory hive image backed by hive files, log files, and the lazy flusher; and the Object Manager owns key objects, handles, security checks, and namespace anchoring under `\REGISTRY`.

Predefined `HKEY` handles (`HKEY_LOCAL_MACHINE`, `HKEY_CURRENT_USER`, and so on) are not handles in the caller's table at all. They are well-known constants that the API layer translates on every call: `HKEY_LOCAL_MACHINE` maps to `\REGISTRY\MACHINE`, `HKEY_CURRENT_USER` maps through the caller's token to `\REGISTRY\USER\<SID>`, `HKEY_CLASSES_ROOT` is a merged view of machine and user classes keys, and `HKEY_CURRENT_CONFIG` maps into the current hardware profile branch. Kernel code uses the `\REGISTRY\...` paths (or the `Zw*Key` routines with full paths) directly. Canonical root mapping:

| NT path | Common name | Backing |
|---|---|---|
| `\REGISTRY\MACHINE\SYSTEM` | SYSTEM hive | `%SystemRoot%\System32\config\SYSTEM` |
| `\REGISTRY\MACHINE\SOFTWARE` | SOFTWARE hive | `%SystemRoot%\System32\config\SOFTWARE` |
| `\REGISTRY\MACHINE\SAM` | SAM hive | `%SystemRoot%\System32\config\SAM` |
| `\REGISTRY\MACHINE\SECURITY` | SECURITY hive | `%SystemRoot%\System32\config\SECURITY` |
| `\REGISTRY\MACHINE\HARDWARE` | HARDWARE hive | Volatile; built at boot, no backing file |
| `\REGISTRY\USER\<SID>` | User hive (NTUSER.DAT) | `%USERPROFILE%\NTUSER.DAT` |
| `\REGISTRY\USER\<SID>_Classes` | User classes hive | `...\AppData\Local\Microsoft\Windows\UsrClass.dat` |
| `\REGISTRY\USER\.DEFAULT` | Default user hive | `%SystemRoot%\System32\config\DEFAULT` |
| `\REGISTRY\A` and internal application hives | Application hives (Windows Vista and later) | Per-application hive files loaded on demand |

### Hives and hive files

A hive is a self-contained tree of keys and values with one root key. On disk, a hive is a file with a well-defined binary format — the format that forensic tools parse and that the Configuration Manager maps and validates at load. The in-memory image mirrors the file format closely: cells in memory correspond to cells in the file, which is why memory forensics and file forensics for the registry converge on the same structures.

| Region | Contents |
|---|---|
| Base block (first 4 KB) | Signature `regf`, sequence numbers, timestamps, hive format version, root cell index, hive length, hive name, checksum, and boot/recovery metadata |
| HBIN blocks | The bulk of the hive: a sequence of 4 KB-aligned blocks, each introduced by an `hbin` header, containing cells |
| Log files (`.LOG`, `.LOG1`, `.LOG2`) | Redo/recovery data allowing a hive damaged by a crash mid-write to be brought to a consistent state |
| Transaction/log auxiliary files | Additional recovery artifacts depending on version and write history |

Durability model: the Configuration Manager does not rewrite the whole hive on each change. It updates cells in memory, marks the affected HBIN regions dirty, and a lazy flusher writes dirty data to the hive file, using the log files and the base block's dual sequence numbers to make recovery possible after a power loss. `RegFlushKey` and hive unload force the issue; ordinary writes are only as durable as the flush cycle until then. The two sequence numbers in the base block must match for the hive to be considered cleanly written; a mismatch directs recovery to the log — the mechanism forensic examiners check when a hive is described as "dirty". Hive files for loaded system hives are opened exclusively by the system, so offline examination requires a copy (from a forensic image, a volume shadow copy, or the `RegSaveKeyEx` backup API with the appropriate privilege), never the live file read naively through the file system.

#### Cells and cell indexes

The hive's storage unit is the **cell**: a variable-length allocation inside an HBIN. Every structure in the hive — key nodes, value entries, subkey lists, security descriptors, value data — occupies one or more cells. A cell carries a signed size field: positive means a free cell, negative (absolute value) means an allocated cell of that size. A **cell index** is the offset of the cell from the start of the hive bins area (relative to the first HBIN), used everywhere a "pointer" is needed inside the hive; the base block stores the **root cell index** locating the hive's root key node cell. **Free cells** are unallocated space inside HBINs, reused by later allocations — and the source of recoverable deleted keys/values in forensics. Because references inside a hive are cell indexes (offsets), not memory addresses, the same image can be mapped at any address. The Configuration Manager translates a cell index to a memory address by adding the hive's mapping base (with bin mapping granularity handled by its internal bin map). Forensic tools do the identical arithmetic against the file: file offset of a cell = size of the base block (4 KB) + cell index, for the standard layout.

Free-cell reuse explains the central forensic property of hives: deleting a key or value typically marks its cells free without wiping their contents. Until the space is reused or the hive is compacted, the deleted key node, its name, its value entries, and often its data remain recoverable — the basis of deleted-key recovery in registry forensics (Timothy D. Morgan's research and the tooling tradition continued by Eric Zimmerman's Registry Explorer / RECmd documentation are the standard references for this behavior).

#### HBIN blocks

HBINs are the hive's allocation arenas. Each HBIN has a size that is a multiple of 4 KB recorded in its header; a header with signature `hbin`, the offset of this HBIN relative to the first HBIN, its size, timestamps in some versions, and spare fields; and contents consisting of a sequence of cells filling the block. New HBINs are appended as the hive grows, so hive files grow in 4 KB-block increments and rarely shrink without an explicit save/compact operation. When the Configuration Manager needs space for a new or grown cell, it searches free cells (with size-class optimizations internally) and, if nothing fits, extends the hive with a new HBIN. Fragmentation inside hives is thus normal and expected; a long-lived SOFTWARE hive contains a mix of live cells, free cells holding stale deleted data, and cells split or coalesced over years of updates.

### In-memory structures: hives, KCBs, key nodes, and values

For each loaded hive, the Configuration Manager maintains a control structure (the `CMHIVE`, wrapping the hive storage descriptor commonly called the `HHIVE`) recording the hive file handle, log file handles, and file paths; the mapping/bin map translating cell indexes to addresses; dirty tracking (which regions await flushing, and the hive's flush state); the root key object and the hive's mount point under `\REGISTRY`; hive security (the descriptor applied to keys that do not carry their own cell-level descriptor); and flags such as volatile hive, hive being unloaded, hive read-only, or hive loaded as a private/application hive.

#### Key Control Blocks (KCB)

While hive cells are the persistent truth, the Configuration Manager does not walk raw cells for every operation on an open key. For keys that are open or recently used, it builds **Key Control Blocks** (`CM_KEY_CONTROL_BLOCK`, universally shortened to KCB): in-memory, reference-counted control structures, one per distinct key path per hive, shared across all open handles to that key. A KCB records, at group level: identity (pointer to the hive, cell index of the key node cell, parent KCB pointer); the cached key name (with a compressed-name fast form for ASCII names) for path matching without touching the cell; reference/delay state (reference count and delayed-close linkage — KCBs are cached after last handle close and reclaimed under memory pressure or on a delayed close schedule); cached children (subkey index/list caching so enumeration and repeated child opens do not re-parse cell lists); cached values (value list caching for the key's frequently read values); cached security state (pointer to the key's security cell / descriptor state); and flags (volatile key, symbolic-link key, KCB being deleted, and similar state bits).

The KCB cache is why registry performance does not collapse under the open/close churn of real workloads: opening `...\SOFTWARE\Vendor\App` for the hundredth time resolves parent KCBs from cache, validates the final cell index, and creates a key object referencing the shared KCB. It is also why a key can be in a "deleted but still open" state: when a key with open handles is deleted, its cell is marked for deletion and the KCB carries the deleted state; existing handles see the key as deleted for most operations, new opens by path fail, and the cell is finally freed when the last KCB reference drains. The object handed to the Object Manager — the body behind every key handle — is a small CM key body that points at the KCB and records per-open state (the granted access lives in the handle entry as usual, and notify/wait state attaches here for change notification). Multiple handles, even across processes, converge on one KCB; per-handle state stays in the key body and handle entry, shared state lives in the KCB and the cell.

#### CM_KEY_NODE: the on-disk key

The persistent representation of a key is the key node cell (`CM_KEY_NODE`, signature `nk`), with these field groups: signature (`nk`); flags (volatile key, hive-exit/root key, symbolic link key, compressed name, mount-point and other state bits); timestamp (last write time for the key — the timestamp shown by registry editors and used by forensic timelines); parent (cell index of the parent key node); subkeys (count of subkeys and cell index of the subkey list cell, with separate volatile/stable list references in the in-memory view); values (count of values and cell index of the value list cell, an array of cell indexes to value entries); security (cell index of the key's security descriptor cell — `sk` cells, shared and reference-counted within the hive); class name (cell index and length of the key's class name string, rarely used, exposed via `RegQueryInfoKey`); name (name length, and the name bytes stored inline at the end of the node — compressed 8-bit form when the compressed-name flag is set, else UTF-16LE); and bookkeeping (spare/work fields and cached maxima of subkey name, value name, and value data lengths used by query-info calls). Subkey lists are their own cell types, chosen by size and content:

| List signature | Structure |
|---|---|
| `lf` | Fast leaf: array of (cell index, 4-character name hint) pairs |
| `lh` | Hash leaf: same layout with a real hash of the name (later format versions) |
| `li` | Leaf index: array of cell indexes only |
| `ri` | Root index: array of cell indexes to other list cells, for keys with very many subkeys |

The name hints/hashes let lookup compare a 4-byte summary before doing a full string comparison against each child node — the registry's equivalent of a directory index. Forensic parsers must handle all four forms and must not assume a single-level list: large keys (for example, keys with tens of thousands of subkeys) use `ri` indirection.

#### CM_KEY_VALUE: the on-disk value entry

Each value is a value entry cell (`CM_KEY_VALUE`, signature `vk`), with these field groups: signature (`vk`); name (name length and inline name, compressed or UTF-16LE — a zero-length name denotes the key's default, unnamed value); type (the registry type code: `REG_SZ`, `REG_DWORD`, `REG_BINARY`, `REG_MULTI_SZ`, `REG_EXPAND_SZ`, `REG_QWORD`, `REG_NONE`, and the full family); data length (length of the value data, with the high bit used as a flag — data stored inline in the entry's data-offset field when the payload is tiny, up to 4 bytes, and the flag is set); data cell index (cell index of the separate data cell holding the payload, when not stored inline); and flags (compressed name and related bits). Data storage rules that matter in practice: **inline data** — a `REG_DWORD` and any payload of up to four bytes typically lives inside the value entry itself, with no separate data cell to recover, so parsers that look for one will miss the value; **cell data** — larger payloads occupy their own cell whose content is the raw bytes (UTF-16LE, usually null-terminated, for `REG_SZ`; little-endian integers for `REG_DWORD`/`REG_QWORD` read from the inline field; byte strings for `REG_BINARY`); **big data** — very large values (threshold in the ~16 KB class, version-dependent) are segmented, the value entry pointing to a big-data structure (`db`) listing segment cells, each holding a chunk of the payload, which bounds cell growth for outliers such as large certificates or blobs — forensic tools that predate big-data support silently truncate such values; and **types are advisory at the storage layer** — the Configuration Manager stores type + bytes and interpretation is by the reader, so a `REG_SZ` containing an odd byte count or no terminator is stored faithfully and will confuse readers that assume well-formedness. Key security descriptors live in security cells (`sk`) inside the same hive, shared between keys with identical descriptors and reference-counted; deleting the last key referencing a security cell frees the cell, which is why hive-level descriptor analysis is a graph problem, not a per-key field read, and why copying individual key nodes between hives without their security cells produces keys that fall back to inherited/default security.

### Registry layers: volatility, mounting, and special hives

A volatile key exists only in memory; its cells live in a volatile storage class within a hive and are never flushed to the file, and volatility is hereditary — a volatile key's subkeys are volatile. The **HARDWARE hive** is entirely volatile: it is built from scratch by the kernel and HAL during boot from firmware and PnP enumeration (`\REGISTRY\MACHINE\HARDWARE\DESCRIPTION`, `DEVICEMAP`, `RESOURCEMAP`) and discarded at shutdown, so nothing under HARDWARE can persist (persistence hunts ignore it) and device inventory queries trust it only for the current boot. Individual volatile keys can be created under stable hives with the volatile creation option (`REG_OPTION_VOLATILE`); they vanish when the hive unloads (for user hives, at logoff; for machine hives, at shutdown) and are used for runtime state that must look like registry data but must not survive. Stable keys created under a volatile parent are rejected: persistence cannot be anchored in a volatile subtree. Storage classes formalize this split: each hive maintains parallel stable and volatile cell spaces, the key node keeps separate subkey list references per class, and a key lookup consults both.

Hives beyond the boot set are mounted dynamically: **load** (`RegLoadKey` / `NtLoadKeyEx`, requiring backup/restore privileges) mounts a hive file under a chosen name in `\REGISTRY\MACHINE` or `\REGISTRY\USER`, with application hives loading under an internal application root with per-app isolation; **unload** (`RegUnLoadKey` / `NtUnloadKey`) fails while any handle to a key in the hive is open — a common operational blocker traced back to a leaked key handle; **restore** (`RegRestore` / `NtRestoreKey`) replaces hive contents from a saved file, used by recovery tooling; and **save** (`RegSaveKeyEx` / `NtSaveKeyEx`) writes a hive-format file containing a subtree — the sanctioned way to export a live hive for offline analysis. Boot-time mounting order matters: the SYSTEM hive is loaded by the boot loader / early kernel (its `CurrentControlSet` link resolved during boot, below), other machine hives are loaded by the Session Manager phase, and user hives are loaded at logon by the profile service (`NtLoadKeyEx` on NTUSER.DAT, with `UsrClass.dat` mounted under the `<SID>_Classes` root). A hive that fails validation at load (bad checksum with unrecoverable logs) fails the mount, not the whole boot — except for SYSTEM, whose failure is fatal to boot and triggers recovery paths (Last Known Good historically, WinRE in modern installations).

The Configuration Manager also supports key-level symbolic links: a key node flagged as a link stores, in its only value — the unnamed value of type `REG_LINK` — the NT path of the target key, and path resolution inside the CM follows the link transparently. Canonical examples: `\REGISTRY\MACHINE\SYSTEM\CurrentControlSet` links to `\REGISTRY\MACHINE\SYSTEM\ControlSet00<N>` (boot selects the numbered control set, with `Select\Current`, `Select\Default`, `Select\Failed`, and `Select\LastKnownGood` recording the choice, while all software sees the stable `CurrentControlSet` name), and `HKEY_CLASSES_ROOT` backing junctions link toward the SOFTWARE\Classes and user Classes keys for the API-layer merged view. Rules: link keys are created with the create-link option and the `REG_LINK` value set by privileged code — ordinary applications cannot create them; deleting through a link deletes at the target unless the API is told to open the link itself (the `REG_OPTION_OPEN_LINK` flag at the Win32 layer); and forensic tools must resolve (or deliberately not resolve) links consistently, or the same logical key appears twice under different paths. Because `CurrentControlSet` is the most consequential registry link, note the control-set rule explicitly: the SYSTEM hive contains `ControlSet001`, `ControlSet002`, ... plus the `Select` key; services and drivers are defined under the current set's `Services` subkey; and any analysis that reads `ControlSet001` directly without checking `Select\Current` risks analyzing the wrong set.

### Registry reflection, transactions, and their current state

#### Registry reflection (historical)

On 64-bit Windows, certain shared keys historically existed in both a
64-bit view and a 32-bit (`Wow6432Node`) view, and a **registry
reflector** copied changes between the views so that, for example, a
COM class registered by a 32-bit installer became visible to 64-bit
clients. Reflection applied only to a fixed list of keys (COM-related
branches, type libraries, and similar shared configuration).

Reflection was deprecated starting with Windows 7 / Windows Server 2008
R2: the set of reflected keys stopped growing, per-key reflection could
be controlled with `RegEnableReflectionKey` / `RegDisableReflectionKey`
and queried with `RegQueryReflectionKey`, and new shared state was
expected to use the explicit shared keys that are not redirected at all.
On current Windows versions, reflection should be treated as legacy
behavior encountered when analyzing old systems and old documentation,
not as a mechanism to design around. The redirection machinery that
reflection sat beside — `Wow6432Node` — is very much alive and is
covered below.

#### Transactional Registry (TxR) and its deprecation

Transactional Registry layered Kernel Transaction Manager (KTM)
transactions over registry operations: a caller created or enlisted in
a transaction (`CreateTransaction`, transacted registry APIs such as
`RegOpenKeyTransacted` / `RegCreateKeyTransacted`, native transacted
key routines), performed key and value writes inside it, and then
committed or rolled back the whole set atomically with other KTM
resource managers (notably transacted file operations in TxF).

Design intent versus outcome:

| Aspect | Reality |
|---|---|
| Intent | Atomic multi-key updates for installers and system configuration; coordinated registry + file transactions |
| Adoption | Very low outside a few system components and installer technologies |
| Cost | Deep complexity in the Configuration Manager: transacted key objects, isolation between transacted and non-transacted views of the same keys, interaction with hive flushing and callbacks |
| Status | Deprecated: Microsoft documentation marks the transacted registry APIs as deprecated and directs developers away from them; the underlying KTM/TxF ecosystem is likewise deprecated, with TxF explicitly documented as deprecated and discouraged |

Practical guidance for current work:

- Do not build new features on TxR. There is no supported future in it.
- Expect to still *meet* TxR in the field: old installers, legacy
  system components, and forensic artifacts (transaction log files
  associated with hives, such as the `.TxR.*` files seen beside config
  hives from the era when TxR wrote its logs there) are evidence of
  past transacted activity, not corruption.
- Application-level atomicity today is achieved by convention: write to
  a new versioned key and flip a single pointer value, stage changes
  and validate before committing them in one final write, or use a
  real database when transactional guarantees are the point.

### Registry callbacks: CmRegisterCallbackEx

Just as minifilters interpose on file I/O, registry callbacks let a
driver observe and, within limits, influence registry operations system
-wide. Security products use them to protect their own keys, audit
sensitive branches (Run keys, service configuration, LSA and SAM
adjacent branches), and block tampering; some platform features use
them internally as well.

#### Registration model

Legacy registration used `CmRegisterCallback`; the current routine is
`CmRegisterCallbackEx`:

| Registration element | Contents |
|---|---|
| Callback function | `PEX_CALLBACK_FUNCTION` invoked for each registry operation in scope |
| Altitude | Unicode string; as with other callback families, altitude orders multiple registered callbacks and is allocated in ranges by category |
| Driver object | The registering driver's object (binds callback lifetime to the driver) |
| Context | Opaque driver-defined pointer delivered on every invocation |
| Cookie | Output: a `LARGE_INTEGER` cookie identifying the registration, required for `CmUnRegisterCallback` and for `CmRegisterCallbackEx`-family helper calls |

A registered callback receives operations from all processes and all
hives (subject to its own filtering by key path, process, or operation
class). The callback runs synchronously in the context of the thread
performing the registry operation, at the caller's IRQL constraints —
registry callbacks are invoked at `PASSIVE_LEVEL` in the normal case,
and the callback may perform the carefully bounded work the CM contract
allows (querying the operation's parameters, calling specific CM helper
routines such as `CmGetCallbackObjectContext` / object-context
association for key objects, and, for pre-notifications, modifying
defined output parameters or blocking the operation by returning a
failure status where the operation class permits it).

#### Notification structure and operation classes

Each invocation delivers a `REG_NOTIFY_CLASS` value and an
operation-specific structure pointer. The classes come in pre/post
pairs for most operations: a **pre** notification fires before the
Configuration Manager performs the operation (the callback can inspect
arguments and, for many classes, veto or alter results), and a **post**
notification fires after completion with the status and outputs.

Operation families (grouped; this is the family-level map, not an
exhaustive enumeration):

| Family | Representative classes (`REG_*`) | What the filter sees |
|---|---|---|
| Key open/create | `RegNtPreOpenKeyEx`, `RegNtPostOpenKeyEx`, `RegNtPreCreateKeyEx`, `RegNtPostCreateKeyEx` | Full path or root + relative name, desired access, create options/disposition; post: resulting key object, status |
| Key delete | `RegNtPreDeleteKey`, `RegNtPostDeleteKey` | Key object of the key being deleted |
| Value set/delete | `RegNtPreSetValueKey`, `RegNtPostSetValueKey`, `RegNtPreDeleteValueKey`, `RegNtPostDeleteValueKey` | Key object, value name, type, and (for set) the data buffer and length — filters can inspect payloads |
| Value/key query | `RegNtPreQueryValueKey`, `RegNtPostQueryValueKey`, `RegNtPreQueryKey`, `RegNtPostQueryKey`, `RegNtPreEnumerateKey`, `RegNtPreEnumerateValueKey`, and posts | Query class, indexes, buffers (post: returned lengths/results) |
| Rename | `RegNtPreRenameKey`, `RegNtPostRenameKey` | Key object and new name |
| Flush / hive load-unload / save-restore | `RegNtPreFlushKey`, `RegNtPreLoadKey`, `RegNtPostLoadKey`, `RegNtPreUnLoadKey`, `RegNtPreSaveKey`, `RegNtPreRestoreKey`, and posts | Hive/root information, file paths for load/restore/save operations |
| Query security / set security | `RegNtPreQueryKeySecurity`, `RegNtPreSetKeySecurity`, and posts | Security information class and descriptor buffers |
| Callback-context and misc | `RegNtCallbackContextCleanup`, virtualization-related and object-context classes in later versions | Cleanup notices and specialized events |

Working rules for filter authors and analysts:

- **Key objects, not paths.** Most notifications identify the key by
  its key object pointer. Recovering the path requires
  `CmCallbackGetKeyObjectIDEx` (the modern routine returning the full
  path/name information) — path reconstruction has a cost, so filters
  typically filter cheaply on operation class and hive/key identity
  first and resolve paths only for candidates.
- **Pre can block, post cannot.** Returning a failure status from a
  pre-notification (for classes that support it) aborts the operation
  with that status. Post-notifications are observational.
- **Beware recursion.** A callback that itself performs registry
  operations can re-enter itself. The CM provides a mechanism to bypass
  callback notification for the callback's own operations in defined
  circumstances, and disciplined filters mark their own activity; a
  naive filter that opens a key inside every open-key notification
  deadlocks or stack-overflows in testing, not in production, if it is
  tested at all.
- **Performance is global.** Registry operations are extremely frequent
  (process startup performs thousands). A callback that resolves full
  paths and string-matches on every query becomes a system-wide tax;
  production filters cache key-object contexts (associating their own
  context with a key object so subsequent operations on that key are
  recognized in O(1)) and subscribe their attention narrowly by logic
  even though the registration itself is global.
- **Altitude ordering** decides which of several filters sees an
  operation first in pre-notification and last in post-notification,
  following the same higher-first convention as other callback
  families.

#### What a registry filter can and cannot do

Can: audit any branch; protect product keys by vetoing sets/deletes
from unauthorized processes; detect persistence writes in near-real
time; enrich EDR telemetry with value data; enforce enterprise policy
on specific configuration branches.

Cannot (by design or by contract): silently rewrite arbitrary value
data in flight as a general mechanism (some classes permit defined
result modification, notably completing or altering specific query
outputs under documented conditions — this is narrow, not general);
observe operations that occurred before registration; or substitute for
ACLs — a filter is a second line of defense layered over key security
descriptors, and any design that *requires* the filter for basic
correctness breaks when the driver is not loaded (for example, in Safe
Mode or before ELAM-ordered drivers start).

### Registry virtualization

Registry virtualization is a UAC compatibility mechanism, distinct from
both redirection and from any hypervisor technology. Its purpose: allow
a legacy application that assumes it can write machine-wide
configuration to keep working when run by a standard user who cannot
actually write to `HKEY_LOCAL_MACHINE\SOFTWARE`.

Mechanics:

1. **Scope.** Virtualization applies to 32-bit legacy applications
   without a manifest declaring a requested execution level (and to
   the other legacy categories the OS defines), running interactively
   as a standard user. Services, elevated processes, 64-bit processes,
   and manifested applications are outside its scope (64-bit legacy
   processes are handled by related but separately-flagged logic in
   some paths; the canonical case is the 32-bit unmanifested app).
2. **Interception point.** When such a process opens a key under the
   virtualized branch (canonically `HKLM\SOFTWARE`, with defined
   exclusions) with write intent, and the open would fail for lack of
   privilege — or the key is flagged virtualizable — the Configuration
   Manager / API layer redirects the operation to the user's virtual
   store: `HKEY_USERS\<SID>_Classes\VirtualStore\MACHINE\SOFTWARE\...`
   (visible in editors as under `HKEY_CURRENT_USER\Software\Classes\
   VirtualStore`).
3. **Merged reads, shadowed writes.** Reads consult the virtual store
   first: values written virtually shadow the real machine values for
   that user. Writes go only to the virtual store; the real machine
   hive is never modified. Deletes follow defined rules that can create
   "delete flags" in the virtual store masking real values for that
   user without touching the machine key.
4. **Per-key flags.** Virtualization state is stored per key through
   flags controllable with `RegSetKeyFlags`-family operations and
   visible in tooling: whether virtualization is enabled for the key,
   whether child keys inherit the behavior, and whether the key is a
   "virtual root" target. System keys are progressively excluded by
   default flags as Windows versions advance, shrinking the
   virtualized surface.
5. **Failure mode it prevents.** Without virtualization, the legacy app
   fails with access denied at first write and often crashes. With it,
   the app works — but its settings are per-user shadows, invisible to
   other users and to elevated instances of the same app. "The setting
   doesn't stick when I run as admin" and "two users see different
   values for the same HKLM key" are the classic field symptoms, and
   the diagnosis is always to inspect the VirtualStore branch for the
   affected user.

Virtualization is a compatibility bridge in managed decline: manifests
and standard-user-correct application design eliminate the need for it,
and each Windows release narrows defaults. Analysts must still know it
cold, because unexplained per-user divergence in effective HKLM values
is otherwise indistinguishable from tampering.

### WOW64 redirection: Wow6432Node mechanics

On 64-bit Windows, 32-bit processes run under WOW64 and see a redirected
registry view for branches that are architecture-specific. The
mechanism is separate from virtualization and applies regardless of
manifest or elevation.

Core mechanics:

- **Redirected branches.** Opens by a 32-bit process of defined branches
  — canonically `HKLM\SOFTWARE` (with a maintained exclusion list) and
  parts of `HKCU\SOFTWARE` in some eras — are transparently redirected
  to the corresponding `Wow6432Node` subkey:
  `HKLM\SOFTWARE\Vendor\App` as seen by a 32-bit process is stored at
  `HKLM\SOFTWARE\Wow6432Node\Vendor\App` in the hive.
- **Shared branches.** Keys on the shared list (for example, many
  system configuration branches) are not redirected: both views address
  the same physical key. The redirected/shared split is a per-branch
  table maintained by Windows, refined across releases; assuming "all
  of HKLM\SOFTWARE is redirected and everything else is shared" is
  close but not exact — sub-branches of SOFTWARE exist on both lists.
- **Explicit view selection.** Callers can override the default view
  with access-mask flags: `KEY_WOW64_64KEY` opens the 64-bit view,
  `KEY_WOW64_32KEY` opens the 32-bit view, from either bitness of
  caller (subject to the branch being redirectable at all). Installers,
  management tools, and security scanners must use these flags
  deliberately and scan *both* views; a scanner that reads only its
  native view misses half the persistence surface on a 64-bit machine.
- **Last-writer and visibility.** Redirection is a name-translation at
  open/create time. Once a handle exists, it refers to the physical key
  it resolved to; there is no ongoing merged view (contrast with the
  `HKEY_CLASSES_ROOT` merge, which is an API-layer construction over
  two real branches with its own precedence rules).
- **Kernel/driver view.** Kernel code always addresses physical paths;
  redirection is a user-mode/WOW64-layer concern applied in the open
  path for 32-bit callers. A driver reading `\REGISTRY\MACHINE\SOFTWARE`
  sees the 64-bit physical tree and must append `Wow6432Node` itself
  when it intends the 32-bit view.

Field examples:

| Symptom | Likely cause |
|---|---|
| 32-bit app writes a Run value; 64-bit autoruns tool doesn't list it | Value landed under `Wow6432Node\...\Run`; tool didn't enumerate the 32-bit view |
| Installer writes config; service (64-bit) ignores it | 32-bit installer redirected; service reads the 64-bit branch |
| Registry editor shows different content with the same path at different times | Editor bitness or the view flags used by two different tools differ |
| Policy appears set but app ignores it | Policy key is shared (not redirected) while app config key is redirected, or vice versa |

### Symbolic link objects, device objects, and the per-session \?? namespace

This closing part ties the Object Manager half and the registry half
back together through three object kinds that every session depends on.

#### Symbolic link objects as first-class objects

A symbolic link is an object of type `SymbolicLink` with its own
security descriptor, handle semantics, and Object Manager APIs
(`NtCreateSymbolicLinkObject`, `NtOpenSymbolicLinkObject`,
`NtQuerySymbolicLinkObject`, and the kernel `Zw` equivalents; drivers
also create device-interface and DOS-device links through I/O manager
helpers such as `IoCreateSymbolicLink` and
`IoCreateDeviceInterface`-family routines). Properties worth internalizing:

- The link body stores the target as a Unicode string. The target is
  not validated at creation: a link may point at a path that does not
  exist (yet, or ever). Resolution failure occurs at traversal time.
- Opening the link *object itself* (rather than traversing through it)
  requires the open-link semantics; ordinary opens follow the link.
  `NtQuerySymbolicLinkObject` is how tooling (WinObj) displays targets
  without following them.
- Link objects are how late-bound naming works everywhere in the
  system: drive letters, `\SystemRoot`, device interface GUID links
  under `\GLOBAL??\GLOBALROOT`-adjacent trees, and session redirections
  are all the same primitive reused.

#### Device objects as objects

A device object (`DEVICE_OBJECT`) is created by `IoCreateDevice` as an
Object Manager object of type `Device`, optionally named in `\Device`.
Everything said about objects applies: it has a header, a type pointer,
a security descriptor (device objects have their own default security
rules and the `IoCreateDeviceSecure` variant exists precisely to set
them deliberately), and a lifetime governed by references — the I/O
manager, file objects, and device stacks hold references that keep a
device object alive after its driver begins unload until the stack
drains.

Two device-specific notes:

- **File objects point at device objects.** Every open file's
  `FILE_OBJECT` records the device object at the top of the stack it
  was opened on. The parse procedure that the Object Manager invokes
  for a device object is how a namespace path becomes a file object:
  the I/O manager packages the remaining path and the create parameters
  into an IRP and delivers it down the device stack.
- **Attached devices form stacks, not namespace paths.** Filter drivers
  attach their device objects to a target device object
  (`IoAttachDeviceToDeviceStack`), creating the layered stacks visible
  in debugger device views. The namespace shows the named bottom/target
  devices; the stack above them is object linkage, not naming.

#### Construction of \?? at logon

`\??` is the hinge between DOS/Win32 naming and the NT namespace, and
it is per-logon-session state:

1. **Session and logon structures.** Each session has a session
   namespace under `\Sessions\<id>` created by the Session Manager
   (smss) and the Windows subsystem during session initialization.
   Each logon within the session gets DOS device definitions scoped to
   that logon session, identified by the logon session ID in the
   caller's token.
2. **What \?? resolves to.** In a process, `\??` is implemented as a
   symbolic link / directory resolution into the session's DOS devices
   directory for the caller's logon session (the implementation uses
   the session's DOS devices directory object and per-logon link sets).
   Defining a DOS device (`DefineDosDevice`) creates or updates a
   symbolic link in that scope: flags select whether the definition is
   local (this logon session) or global (written to `\GLOBAL??`, which
   requires the appropriate privilege and is how session 0 services'
   drive letters become machine-visible).
3. **Population at logon.** During logon, the system defines the
   standard links for the session: fixed-disk and removable drive
   letters from the mount manager's assignments (themselves persisted
   under the SYSTEM hive's `MountedDevices` key — the registry half of
   this section feeding the object half), network drive letters for
   the user's mapped connections (created by the network provider /
   redirector for that logon session only), and the legacy device
   links (`NUL`, `CON`, aux devices) as appropriate to the session
   type.
4. **Consequences.**
   - Two users logged on simultaneously (Fast User Switching, RDS)
     have disjoint `Z:` drives even on the same machine: different
     logon sessions, different link sets, same global namespace
     underneath.
   - Services in session 0 do not inherit interactive users' mappings;
     code that must share data across that boundary uses UNC paths or
     explicitly global definitions, not letters.
   - A process can change its own session's view with
     `DefineDosDevice` (for example, `SUBST`-style virtual drives are
     DOS device links to file system paths), and such changes are
     visible to other processes in the same logon session — a fact
     that surprises developers who expect per-process drive letters.

The full loop is now visible: the registry (MountedDevices, Services,
per-user keys) stores the durable configuration; at boot and logon the
system materializes that configuration as objects — device objects,
symbolic links, session directories — in the Object Manager namespace;
and handles, guarded by granted masks and callback stripping, are the
only currency with which running code spends that configuration. Object
manager, handle tables, and registry are not three topics. They are
one mechanism seen at three depths.

### Analyst's checklist for this section

| Question | Where to look |
|---|---|
| Which processes hold handles to this object, with what access? | Handle enumeration filtered by object address; `!handle` in a dump |
| Why did this process get a weaker handle than it requested? | Object callback stripping, PPL signer level, descriptor check — in that order |
| Is this handle inheritable, and who inherits it? | Handle attributes in enumeration; child-process creation flags at the call site |
| Is this key deleted data recoverable? | Hive free cells: deleted `nk`/`vk` cells not yet reused; validate with two independent parsers |
| Why do two tools disagree about a key's contents? | WOW64 view flags, virtualization (VirtualStore), link resolution, or the wrong control set — check all four |
| Why won't this hive unload? | An open key handle into the hive; find it by handle enumeration filtered to key objects |
| Why does the service not see drive `Z:`? | Per-logon-session DOS devices: the mapping belongs to a different logon session |
| Is this registry change durable yet? | Hive flush state; change is in cells in memory until the lazy flusher (or an explicit flush/unload) writes it |

#### References for this section

- Russinovich, Solomon, Ionescu, et al., *Windows Internals* (Microsoft
  Press) — Part 1 coverage of the Object Manager, object headers and
  types, handle tables, and the system namespace; Part 1/2 coverage of
  the registry, Configuration Manager, and hive organization.
- Microsoft Learn — Windows drivers documentation: object manager
  routines and structures families (`ObReferenceObjectByName`,
  `ObRegisterCallbacks`, `OBJECT_ATTRIBUTES`, `OB_CALLBACK_REGISTRATION`
  reference pages) and WDM device object creation (`IoCreateDevice`).
- Microsoft Learn — Registry documentation family: "Registry Hives",
  "Registry Structure", registry elements, registry virtualization,
  registry redirection and the WOW64 registry view, and the transacted
  registry API deprecation notices.
- Microsoft Learn — `CmRegisterCallbackEx`, `REG_NOTIFY_CLASS`, and the
  registry callback / filter driver documentation family in the Windows
  drivers library.
- Timothy D. Morgan — registry forensics research papers and tools on
  the Windows NT registry file format (cell, HBIN, `nk`/`vk` structure
  analysis and deleted-key recovery), including the `regfi` project
  documentation.
- Eric Zimmerman — Registry Explorer and RECmd documentation and the
  associated registry forensics writings (hive parsing, deleted record
  recovery, and registry artifact analysis).
- Sysinternals documentation — WinObj (object namespace viewer),
  Process Explorer, and Handle utility documentation (Microsoft Learn /
  Sysinternals library).

## Deep dive: the I/O subsystem and driver security surface

### The I/O manager's model

Almost every interaction between user mode and a piece of hardware — or a piece of software that pretends to be hardware — passes through a single kernel component: the I/O manager. The I/O manager is not a driver. It is the dispatcher, translator, and bookkeeper that sits between the subsystem DLLs and `ntoskrnl.exe` exports that user code ultimately calls (`CreateFile`, `ReadFile`, `WriteFile`, `DeviceIoControl`) and the layered set of kernel-mode drivers that actually satisfy the request. Understanding driver security means understanding this model first, because nearly every vulnerable-driver bug is a failure to respect a contract the I/O manager defines but does not enforce on the driver's behalf.

The design goals explain the shape. Windows I/O is:

- **Packet-based.** A request is packaged as a data structure, the I/O request packet (IRP), and handed from driver to driver. The packet carries its own completion state, so no central scheduler needs to track it.
- **Layered.** Drivers form vertical stacks. A request enters at the top and may be transformed, split, completed, or forwarded at each layer. Layering is how storage, networking, and filesystem functionality is composed from independent binaries.
- **Asynchronous by default.** A driver may complete a request synchronously, but the architecture assumes it may also return `STATUS_PENDING` and complete the request later, from an arbitrary thread context, after the originator has gone on to do other work — or has exited.
- **Uniform.** The same packet format serves a disk read, a named pipe write, a Plug and Play power transition, and a private control operation against a vendor device. The uniformity is why a single bug pattern in one driver family so often recurs in another.

The I/O manager's responsibilities, concretely:

| Responsibility | Mechanism |
| --- | --- |
| Translate a Win32 I/O call into an IRP | `NtCreateFile`, `NtReadFile`, `NtWriteFile`, `NtDeviceIoControlFile` build the packet and select the target device object |
| Resolve names to objects | The object manager parses `\Device\...` and `\??\...` paths; the I/O manager owns the `\Device` namespace directory |
| Enforce the create-time security check | The security reference monitor checks the caller against the device object's security descriptor during `IRP_MJ_CREATE` processing |
| Allocate and initialize IRPs | `IoAllocateIrp`, plus the manager's own allocation on the system-call path |
| Provide buffering services | Copying or locking user buffers according to the transfer method declared by the driver |
| Track completion | Completion routines, the IRP's I/O status block, and APC delivery to the requesting thread |
| Manage driver lifetime | Loading, `DriverEntry` invocation, unload notification, and the driver object that anchors all of it |

What the I/O manager pointedly does **not** do is validate the semantics of a driver's private operations. Once a handle exists, a `DeviceIoControl` call carrying a driver-defined control code is delivered to the driver essentially as-is. The manager checks that the handle is valid and that the buffers are presented according to the declared transfer method; it does not know that control code `0x222000` means "map physical memory" and it does not ask whether the caller *should* be allowed to do that. That gap — manager-enforced handle security versus driver-enforced operation security — is the single most important fact in this section, and it recurs in every bug class below.

#### Why drivers are a security boundary

A kernel driver executes in ring 0 with the full authority of the kernel. There is no sandbox inside kernel mode: a driver that can be induced to write attacker-chosen data to an attacker-chosen kernel address has handed the caller complete control of the machine, bypassing process isolation, code integrity policy (for data-only attacks, at least initially), and every user-mode mitigation. This is why the driver surface is treated as part of the trusted computing base even when the driver ships from a third party, and why Microsoft's own security servicing criteria treat a signed third-party driver that exposes an arbitrary kernel write as a security boundary problem rather than a mere quality defect.

The practical consequence for review work: when you audit a driver, you are not looking for "bugs" in the abstract. You are looking for the specific places where an unprivileged (or differently privileged) caller crosses into ring 0 through a path the driver controls — the dispatch routines, the control codes, the read/write handlers, and the object namespace entries the driver publishes.

### Device objects, driver objects, and device stacks

Three object types structure the whole subsystem. Confusing them is the source of many review errors, so they are worth fixing precisely.

#### The driver object

When the I/O manager loads a driver image, it creates a **driver object** (`DRIVER_OBJECT`) that represents the loaded binary for its lifetime. The driver fills in the object's dispatch table during `DriverEntry` (in WDM) or delegates that work to a framework. Key fields, by purpose:

| Field group | Purpose |
| --- | --- |
| `DriverName` | The `\Driver\<name>` object-manager name of the loaded image |
| `DriverStart`, `DriverSize` | Base and size of the loaded image in kernel memory |
| `DriverExtension` | Driver-owned extension storage; also where `AddDevice` and client/service-key data hang off (`IoAllocateDriverObjectExtension`) |
| `MajorFunction[]` | The dispatch table: one function pointer per major function code, indexed by `IRP_MJ_*` values |
| `DriverStartIo` | Legacy start-I/O routine used by the manager for queued devices (rarely used by modern drivers, which manage their own queues) |
| `DriverUnload` | Optional unload routine; its presence makes the driver unloadable |
| `FastIoDispatch` | Optional pointer to a `FAST_IO_DISPATCH` table, used mainly by filesystem drivers |
| `HardwareDatabase` | Registry path fragment for hardware description data |

The dispatch table is the attack surface in tabular form. Every non-`NULL` entry is an entry point reachable, directly or indirectly, from user mode. Entries the driver leaves pointing at `IopInvalidDeviceRequest` fail requests cleanly; entries the driver populates with its own code must be audited. A review that does not enumerate the populated dispatch entries has not started.

A minimal WDM `DriverEntry` illustrates the pattern:

```c
NTSTATUS
DriverEntry(
    _In_ PDRIVER_OBJECT  DriverObject,
    _In_ PUNICODE_STRING RegistryPath
    )
{
    UNREFERENCED_PARAMETER(RegistryPath);

    DriverObject->MajorFunction[IRP_MJ_CREATE]         = DispatchCreateClose;
    DriverObject->MajorFunction[IRP_MJ_CLOSE]          = DispatchCreateClose;
    DriverObject->MajorFunction[IRP_MJ_DEVICE_CONTROL] = DispatchIoctl;
    DriverObject->MajorFunction[IRP_MJ_READ]           = DispatchReadWrite;
    DriverObject->MajorFunction[IRP_MJ_WRITE]          = DispatchReadWrite;
    DriverObject->DriverUnload                         = DriverUnloadRoutine;

    // For a PnP driver, AddDevice is registered instead of creating
    // device objects directly here:
    DriverObject->DriverExtension->AddDevice           = AddDeviceRoutine;
    return STATUS_SUCCESS;
}
```

Note what is absent: no device exists yet. `DriverEntry` registers capability; device objects arrive later.

#### The device object

A **device object** (`DEVICE_OBJECT`) represents a logical or physical device instance — the thing a handle actually opens. A single driver object typically owns several device objects. Important field groups:

| Field group | Purpose |
| --- | --- |
| `DriverObject` | Back-pointer to the owning driver |
| `NextDevice` | Links all device objects owned by one driver |
| `AttachedDevice` | The device object layered directly above this one, if any |
| `DeviceType` | The `FILE_DEVICE_*` value declared at creation; surfaces in control codes and characteristics |
| `Characteristics` | Flags such as `FILE_DEVICE_SECURE_OPEN`, `FILE_REMOVABLE_MEDIA`, `FILE_READ_ONLY_DEVICE` |
| `Flags` | Includes `DO_BUFFERED_IO` / `DO_DIRECT_IO`, which select the default transfer method for read/write, and `DO_DEVICE_INITIALIZING`, cleared when the device is ready |
| `SecurityDescriptor` (via the object header) | The ACL checked at open time |
| `DeviceExtension` | Driver-owned per-device storage, allocated at creation |
| `StackSize` | How many I/O stack locations IRPs sent to this device must carry |
| `AlignmentRequirement` | Buffer alignment the device demands |
| `CurrentIrp`, device queue fields | Legacy queuing state for start-I/O based drivers |

Device objects come in three functional flavours, and the distinction matters for both architecture and security:

1. **Physical device object (PDO).** Created by the bus driver (PCI, USB, ACPI) when it enumerates a child. It represents the hardware as the bus sees it. The PDO sits at the bottom of the stack.
2. **Functional device object (FDO).** Created by the function driver — the driver that owns the device's primary behaviour — in its `AddDevice` routine and attached above the PDO.
3. **Filter device object (FiDO).** Created by filter drivers layered above or below the FDO to observe or modify traffic: storage filters, encryption filters, monitoring agents, and, historically, a great deal of fragile third-party software.

Separately, many drivers create a **control device object**: a named device that is not part of any PnP stack at all, existing purely so that a user-mode service or application can open it and issue control operations. Control device objects are disproportionately represented in vulnerable-driver findings, because they are pure IOCTL surface with no hardware behaviour to constrain them, and because their security descriptors and symbolic links are chosen by hand rather than inherited from an INF for a hardware ID.

#### Device stacks and attached devices

`IoAttachDeviceToDeviceStack` layers a newly created device object over a target. The result is a **device stack**: an ordered chain in which the topmost device object receives IRPs first. The I/O manager determines the stack size from the chain, and each IRP carries one stack location per layer (plus one for the originator, discussed below).

```c
// Inside AddDevice: create our FDO and layer it over the PDO.
status = IoCreateDevice(DriverObject,
                        sizeof(DEVICE_EXTENSION),
                        NULL,                    // FDOs are usually unnamed
                        FILE_DEVICE_UNKNOWN,
                        FILE_DEVICE_SECURE_OPEN,
                        FALSE,
                        &deviceObject);
if (NT_SUCCESS(status)) {
    extension->LowerDevice =
        IoAttachDeviceToDeviceStack(deviceObject, PhysicalDeviceObject);
}
```

Two rules follow from the stacking model and are frequent sources of bugs:

- **Forward or complete, never both carelessly.** A driver that passes an IRP down must not also complete it, except through the completion-routine mechanism. Double completion corrupts the completion path and is a reliability bug that can become a memory-safety bug.
- **Power and PnP IRPs must travel the whole stack.** A filter that completes a power IRP it does not fully understand can leave lower drivers in the wrong state. The framework discussion below returns to why state machines for these minor functions are so error-prone in raw WDM.

The object namespace ties the stack to user mode. A driver publishes a name in one of two ways:

- A device name such as `\Device\MyDevice`, created by passing a name to `IoCreateDevice` / `IoCreateDeviceSecure`, or assigned by the PnP manager for PDOs.
- A symbolic link in the `\??` (per-session DOS devices) directory — via `IoCreateSymbolicLink`, or a device interface registered with `IoRegisterDeviceInterface` — that lets Win32 code open `\\.\MyDevice` or a GUID-based interface path.

Every name published is an invitation. The security descriptor on the device object decides who may accept the invitation, which is why device ACLs receive their own treatment later in this section.

### How a create request walks a stack

Tracing `CreateFile(L"\\\\.\\MyDevice", ...)` end to end fixes the model concretely. The same skeleton, with different major functions, serves every other operation.

1. **Win32 to native.** `CreateFileW` in `KernelBase` translates the DOS path to an NT path (`\??\MyDevice`), resolves the symbolic link to the target device name (`\Device\MyDevice`), builds an `OBJECT_ATTRIBUTES`, and calls `NtCreateFile`.
2. **Object manager parse.** The object manager walks the path, reaches the device object, and invokes the I/O manager's parse routine. At this point the **security check happens**: the caller's token is compared against the device object's security descriptor for the requested access (`GENERIC_READ`, `GENERIC_WRITE`, or the file-specific rights the caller asked for). If the check fails, no IRP is ever built and the driver never runs. This is the only operation-level check the system performs for free.
3. **File object creation.** On success the object manager creates a **file object** (`FILE_OBJECT`) representing this open instance. The file object points at the top device object of the stack and carries open-instance state: current byte offset (for synchronous handles), `FsContext` / `FsContext2` pointers the driver layers may claim, and flags describing how the handle was opened.
4. **IRP construction.** The I/O manager allocates an IRP with enough stack locations for the stack, fills in the top location with major function `IRP_MJ_CREATE`, places the caller's security context, parameters (desired access, share access, create disposition translated from the Win32 call), and the file object into the packet, and sets the requesting thread.
5. **Dispatch.** The manager calls the top driver's dispatch routine for `IRP_MJ_CREATE` via `IoCallDriver`. Each layer may:
   - complete the request itself (for example, a control device object whose create handler simply succeeds),
   - perform work and forward the IRP to the next-lower device object with `IoSkipCurrentIrpStackLocation` or `IoCopyCurrentIrpStackLocationToNext`,
   - or, for the create path specifically, inspect the file object and record per-open state.
6. **Completion.** The bottom driver (or whichever layer completes the IRP) sets `Irp->IoStatus` and calls `IoCompleteRequest`. Completion routines registered by upper layers run in reverse order as the packet unwinds, the I/O status is copied to the user-supplied `IO_STATUS_BLOCK`, and for a synchronous call the originating thread is signalled. `NtCreateFile` returns a handle bound to the file object.

Three security-relevant observations fall out of the trace:

- **The ACL check is create-only.** Subsequent `ReadFile`, `WriteFile`, and `DeviceIoControl` calls on the handle do not re-check the device ACL. The handle's granted access is checked against the operation in a coarse way (a handle opened read-only cannot be used for a write), but a driver-defined IOCTL is not mapped to any standard right — the manager cannot know whether a given control code is a read-like or write-like operation. Drivers that need per-operation authorization must implement it in the dispatch routine.
- **The create dispatch routine is a second gate — if the driver builds one.** A driver may inspect the caller in its `IRP_MJ_CREATE` handler (token, integrity level, session, the `FILE_OBJECT` name) and fail the create even though the ACL allowed it. Well-designed drivers for sensitive devices do exactly this, because device ACLs are static while policy is often contextual.
- **Per-open state is the driver's bookkeeping.** Anything the driver needs to remember about who opened the device must be recorded at create time (commonly in a context structure hung off `FileObject->FsContext`) and cleaned up at `IRP_MJ_CLEANUP` / `IRP_MJ_CLOSE`. Drivers that keep only global state cannot distinguish callers later — a design flaw that often precedes an authorization flaw.

The distinction between `IRP_MJ_CLEANUP` and `IRP_MJ_CLOSE` matters here: cleanup arrives when the last handle to the file object is closed (the application called `CloseHandle`), while close arrives when the last reference to the file object itself is released, which may be considerably later. State that gates access belongs to the cleanup path; pure reference cleanup belongs to close.

### IRP anatomy

An IRP (`IRP`, opaque outside the kernel but documented structurally in the WDK) divides into a fixed header and a variable array of stack locations.

#### The header

| Header element | Purpose |
| --- | --- |
| `IoStatus` | Final status and information (bytes transferred, etc.) written before completion |
| `AssociatedIrp.SystemBuffer` | The buffered-I/O system buffer pointer (union member; see transfer methods) |
| `MdlAddress` | Pointer to a memory descriptor list describing a locked user buffer for direct I/O |
| `UserBuffer` | The raw user-mode virtual address for `METHOD_NEITHER` and for the output side of some operations |
| `Flags`, `RequestorMode` | Origin metadata; `RequestorMode` records whether the request came from user or kernel mode and drives probe decisions |
| `PendingReturned` | Set by the manager when a lower driver returned `STATUS_PENDING`; completion routines must inspect it and call `IoMarkIrpPending` as required |
| `Cancel`, `CancelRoutine` | Cancellation state (see the cancellation discussion) |
| `UserIosb`, `UserEvent` | Where and how to deliver completion to the originator |
| `Tail.Overlay.Thread` | The requesting thread for the top-level IRP |
| `CurrentLocation`, `CurrentStackLocation` | The manager's cursor into the stack-location array |

Drivers interact with the header through accessors and rules, not by memorized offsets. The rules that matter for correctness and security:

- Never touch an IRP after completing it. Ownership transfers at `IoCompleteRequest`.
- Never assume `RequestorMode` is `UserMode` merely because the device is user-reachable; kernel callers and reflected requests exist. Probe decisions must key off `RequestorMode` and the transfer method, not off assumptions.
- `IoStatus.Information` is part of the contract: for buffered IOCTLs it determines how many bytes the manager copies back to the user output buffer. Setting it larger than the data actually produced leaks kernel pool contents in the tail of the buffer — a recurring information-disclosure pattern.

#### I/O stack locations

Each driver in the stack gets one `IO_STACK_LOCATION`. The current location is obtained with `IoGetCurrentIrpStackLocation(Irp)`; the next-lower driver's location with `IoGetNextIrpStackLocation(Irp)`. A stack location contains:

| Element | Purpose |
| --- | --- |
| `MajorFunction` | The `IRP_MJ_*` code |
| `MinorFunction` | Sub-code, meaningful for PnP, power, WMI, and SCSI families |
| `Parameters` | A union — `Parameters.Create`, `Parameters.Read`, `Parameters.Write`, `Parameters.DeviceIoControl`, and so on — interpreted strictly by major function |
| `DeviceObject` | The device object this location belongs to |
| `FileObject` | The open instance the request acts on |
| `CompletionRoutine`, `Context` | The completion callback the owner of the *next* location registered, and its context pointer |
| Control flags | Including whether the location was copied or skipped, and completion-routine invocation policy (`SL_INVOKE_ON_SUCCESS`, `SL_INVOKE_ON_ERROR`, `SL_INVOKE_ON_CANCEL`) |

Forwarding discipline is expressed in three idioms:

```c
// 1. Pass down untouched: reuse my location for the driver below.
IoSkipCurrentIrpStackLocation(Irp);
return IoCallDriver(lowerDevice, Irp);

// 2. Modify parameters for the driver below, then forward.
IoCopyCurrentIrpStackLocationToNext(Irp);
IoGetNextIrpStackLocation(Irp)->Parameters.DeviceIoControl.IoControlCode
    = NEW_CODE;
return IoCallDriver(lowerDevice, Irp);

// 3. Forward and be called back on the way up.
IoCopyCurrentIrpStackLocationToNext(Irp);
IoSetCompletionRoutine(Irp, MyCompletion, context,
                       TRUE, TRUE, TRUE);
return IoCallDriver(lowerDevice, Irp);
```

Misusing idiom 1 after modifying the current location, or setting a completion routine after skipping, are classic WDM errors: the lower driver sees a location that was never initialized for it, or the completion routine fires with a context the stack layout no longer supports.

#### Associated IRPs and splitting

A driver may need to split one request into several (a large transfer broken across hardware limits, a filesystem write fanned out to an allocation and a data extent). The originating IRP is the *master*; children built with `IoMakeAssociatedIrp` or allocated separately are completed by the driver itself, and the master is completed only when the children finish. The rule set is strict — associated IRPs must be completed by the driver that created them, never returned to the manager independently — and violations produce some of the least diagnosable crashes in the ecosystem. Framework drivers largely hide this machinery; raw WDM storage and filesystem code cannot avoid it.

### Major function codes

The major function code in the current stack location selects the dispatch routine through the driver object's `MajorFunction[]` table. The codes a security reviewer meets most often:

| Code | Win32 / system origin | Stack-location parameters that matter |
| --- | --- | --- |
| `IRP_MJ_CREATE` | `CreateFile`, named-pipe and mailslot opens | `Parameters.Create.SecurityContext`, `DesiredAccess`, `ShareAccess`, `Options` |
| `IRP_MJ_CLOSE` | Last reference to the file object released | None of substance; teardown only |
| `IRP_MJ_CLEANUP` | Last handle closed | None of substance; access-gating state released here |
| `IRP_MJ_READ` | `ReadFile`, `NtReadFile` | `Parameters.Read.Length`, `ByteOffset`, `Key` |
| `IRP_MJ_WRITE` | `WriteFile`, `NtWriteFile` | `Parameters.Write.Length`, `ByteOffset`, `Key` |
| `IRP_MJ_DEVICE_CONTROL` | `DeviceIoControl` (external) | `Parameters.DeviceIoControl.IoControlCode`, `InputBufferLength`, `OutputBufferLength`, `Type3InputBuffer` |
| `IRP_MJ_INTERNAL_DEVICE_CONTROL` | Kernel-originated control, historically SCSI pass-through family | Same parameter block; origin is kernel, which changes trust assumptions |
| `IRP_MJ_QUERY_INFORMATION` / `IRP_MJ_SET_INFORMATION` | `NtQueryInformationFile` / `NtSetInformationFile` | Information class selects the structure |
| `IRP_MJ_DIRECTORY_CONTROL` | Directory enumeration | Minor function selects query/notify |
| `IRP_MJ_FILE_SYSTEM_CONTROL` | `FSCTL_*` operations, mount/dismount, oplocks | `Parameters.FileSystemControl.FsControlCode` |
| `IRP_MJ_PNP` | PnP manager | Minor functions: start, remove, query capabilities, surprise removal, and others |
| `IRP_MJ_POWER` | Power manager | Minor functions: set power, wait/wake, query power |
| `IRP_MJ_SYSTEM_CONTROL` | WMI operations | Minor functions select register/query/data-block operations |
| `IRP_MJ_SHUTDOWN` | System shutdown notification | Registered explicitly via `IoRegisterShutdownNotification` |
| `IRP_MJ_FLUSH_BUFFERS`, `IRP_MJ_QUERY_VOLUME_INFORMATION`, others | Filesystem and volume surface | Class-specific unions |

Notes that matter in review:

- `IRP_MJ_DEVICE_CONTROL` and `IRP_MJ_INTERNAL_DEVICE_CONTROL` share the parameter layout but not the trust model. Code that handles both through one routine must check which code arrived; treating an internal (kernel-originated) request path as reachable with user-controlled buffers, or vice versa, inverts assumptions.
- Filesystem control codes (`FSCTL_*`) are a parallel IOCTL universe with their own `CTL_CODE`-style encoding in `Parameters.FileSystemControl`. Minifilters and filesystems expose large FSCTL surfaces that deserve the same scrutiny as device control.
- PnP and power minor functions are state machines, not operations. A driver does not "handle" `IRP_MN_START_DEVICE` the way it handles a read; it participates in a sequence whose ordering against remove, surprise-remove, and power transitions is where the bugs live. This is the strongest structural argument for framework use, developed below.

#### The dispatch contract

Every dispatch routine, whatever the major function, obeys the same contract:

1. It is called at `PASSIVE_LEVEL` for create/close/cleanup and most control paths, but may be called at up to `DISPATCH_LEVEL` for some completion-adjacent paths; routines must be written to the IRQL their documentation guarantees, not the IRQL they usually observe.
2. It returns an `NTSTATUS`. If that status is `STATUS_PENDING`, the IRP must have been marked pending with `IoMarkIrpPending` and must not have been completed.
3. If it completes the IRP itself, it sets `Irp->IoStatus.Status` and `Irp->IoStatus.Information`, calls `IoCompleteRequest`, and returns the same status it placed in the IRP.
4. If it forwards the IRP, it returns whatever the lower driver returned — including `STATUS_PENDING` — and touches the IRP no further except through a completion routine.

Violations of points 2 and 3 are not style issues. Returning a status that disagrees with `IoStatus.Status`, or returning `STATUS_PENDING` without marking, desynchronizes the manager's completion bookkeeping and can leave a user thread waiting forever or, worse, cause the IRP to be completed twice.

### Completion routines, IoCompleteRequest, and STATUS_PENDING mechanics

Completion is where the asynchronous design becomes concrete — and where a large share of subtle driver defects live.

#### IoCompleteRequest and the unwind

`IoCompleteRequest(Irp, PriorityBoost)` begins the unwind. The manager walks the stack locations from the current one upward, invoking each registered completion routine with the signature:

```c
NTSTATUS
CompletionRoutine(
    _In_     PDEVICE_OBJECT DeviceObject,
    _In_     PIRP           Irp,
    _In_opt_ PVOID          Context
    );
```

A completion routine returns one of two meaningful values:

| Return | Meaning |
| --- | --- |
| `STATUS_CONTINUE_COMPLETION` | Keep unwinding; the manager proceeds to the next location and ultimately frees the IRP |
| `STATUS_MORE_PROCESSING_REQUIRED` | Stop. The routine's owner takes ownership of the IRP and will complete it again later (or free it itself if it allocated it) |

`STATUS_MORE_PROCESSING_REQUIRED` is the mechanism behind synchronous-wait patterns in layered drivers: forward the IRP, wait on an event set by the completion routine, then inspect or modify the result before completing the original request upward. It is also a loaded foot-gun — a driver that stops completion and then fails to resume it leaks the IRP and hangs the originator.

During the unwind the manager also:

- Copies `IoStatus` to the user's `IO_STATUS_BLOCK` for the top-level IRP.
- Queues a special kernel APC to the requesting thread if the operation was asynchronous, delivering completion to the thread's alertable state, I/O completion port, or `OVERLAPPED` event.
- Applies the priority boost to the requesting thread as a scheduling courtesy.

#### STATUS_PENDING mechanics

The pending protocol has three moving parts, and all three must agree:

1. The dispatch routine calls `IoMarkIrpPending(Irp)`, which sets the pending flag in the *current* stack location.
2. The dispatch routine returns `STATUS_PENDING` and does not complete the IRP.
3. Whoever later finishes the work — a DPC, a work item, a worker thread that dequeued the IRP — sets `IoStatus` and calls `IoCompleteRequest` from whatever context it runs in.

The subtlety is propagation. When a lower driver returns `STATUS_PENDING`, the manager sets `Irp->PendingReturned`. A completion routine in an upper driver that sees `PendingReturned` set must call `IoMarkIrpPending` on its own location before returning, so the pending state propagates correctly to the originator. Forgetting this is the canonical "works on my machine, hangs under a filter" bug: the stack only misbehaves when a layer that forwards-and-inspects is present.

A second subtlety is lifetime. Once a dispatch routine returns `STATUS_PENDING`, the caller's buffers, the file object, and any context the completion path needs must be kept alive by reference, not by hope. The originating thread may exit; the process may be torn down; the handle may be closed (triggering cancellation, below). Drivers that stash pointers to stack or process memory in a pended IRP without taking references have use-after-free defects by construction.

#### Synchronous versus asynchronous from the caller's side

Whether user code observes synchronous completion depends on the handle, not the driver alone:

- A handle opened without `FILE_FLAG_OVERLAPPED` makes `ReadFile`/`DeviceIoControl` wait for completion even if the driver pends the IRP; the manager blocks the calling thread.
- An overlapped handle returns immediately with `ERROR_IO_PENDING`, and completion arrives via event, APC, or completion port.

Drivers cannot infer caller patience from the request. A control device that pends an IOCTL indefinitely on a synchronous handle has effectively given any caller a way to pin a thread — and, if the dispatch path holds resources, a denial-of-service primitive. Timeouts, cancellation support, and bounded queues are part of the security design, not polish.

### Buffered, direct, and neither I/O

For `IRP_MJ_READ` and `IRP_MJ_WRITE`, the transfer method is a property of the device object (`DO_BUFFERED_IO`, `DO_DIRECT_IO`, or neither flag), chosen at creation. For `IRP_MJ_DEVICE_CONTROL`, the method is encoded **per control code** — which means a single device routinely mixes methods across its IOCTL surface, and each handler must know which method its own code declares. Getting the method wrong in the handler does not produce a clean error; it produces a handler reading a pointer that means something else entirely.

#### METHOD_BUFFERED

Semantics:

- The I/O manager allocates a single system buffer of `max(InputBufferLength, OutputBufferLength)` bytes from nonpaged pool.
- It copies the user's input into the buffer before dispatch; the driver reads and writes the same buffer (`Irp->AssociatedIrp.SystemBuffer`).
- On completion, the manager copies `Irp->IoStatus.Information` bytes from the buffer back to the user's output buffer.
- The driver runs against kernel memory only. No probing, no user-pointer dereference, no exception handling around buffer access is required of the driver.

Security consequences:

- **Safest default.** There is no user pointer to misuse. This is why buffered I/O is the recommended method for control operations, especially low-throughput ones.
- **Length discipline still applies.** The driver must validate `InputBufferLength` against the structure it expects before reading fields, and must never read beyond the supplied length — the system buffer is at least that large, so an over-read returns adjacent pool data to the driver's logic rather than faulting, and an over-long `Information` on completion discloses pool contents to the caller.
- **One buffer, two directions.** Input and output share storage. A handler that writes a response structure before finishing reading the request structure can overwrite its own input — a logic bug class specific to this method.
- **Copy cost.** Two copies and a pool allocation per operation. Irrelevant for control paths; material for high-throughput data paths, which is the honest reason other methods exist.

#### METHOD_IN_DIRECT and METHOD_OUT_DIRECT

Semantics:

- Input is handled as buffered: a system buffer carries the input to the driver.
- Output (for `METHOD_IN_DIRECT`) or input (for `METHOD_OUT_DIRECT`, the rarer direction) is handled as direct: the manager probes and locks the user's buffer pages, builds an MDL describing them, and places it in `Irp->MdlAddress`.
- The driver accesses the locked buffer via `MmGetSystemAddressForMdlSafe` (or maps it as needed) and must respect the MDL's length.

Security consequences:

- The manager performs the probe-and-lock, so the driver is spared raw user-pointer handling for the direct side — but the driver must still treat the *contents* as hostile. Locked pages are the caller's pages; another thread in the calling process can change their contents at any time. Any value the driver reads twice (a length, an index, a count) can change between reads. Validate once, copy to a local, use the local.
- `MmGetSystemAddressForMdlSafe` can fail (return `NULL`) under resource pressure. Handlers that skip the `NULL` check convert a low-resource condition into a null dereference in ring 0.
- Drivers must not retain the MDL mapping beyond completion and must complete or forward the IRP so the manager can unlock the pages.

#### METHOD_NEITHER

Semantics:

- The manager does essentially nothing to the buffers. The input arrives as a raw user-mode pointer in the current stack location's `Parameters.DeviceIoControl.Type3InputBuffer`; the output is the raw user pointer in `Irp->UserBuffer`.
- No probing, no locking, no copying. The driver receives addresses in the caller's address space and is wholly responsible for safe access.

Security consequences — this is the dangerous method, and the WDK documentation says so in plain language:

- The driver must call `ProbeForRead` / `ProbeForWrite` inside a `__try`/`__except` block, validate lengths and alignment, and capture the data into kernel memory before acting on it. Probing validates that an address range is currently in the user range and (for write) writable; it does **not** freeze the contents.
- **Double-fetch is the endemic flaw.** The canonical vulnerable pattern reads a field from the user buffer to validate it, then reads the same field again to use it. A racing thread in the caller flips the value between the two reads. Lengths, offsets, and pointers harvested this way have produced arbitrary kernel read/write primitives in shipped drivers.
- **Pointer fields inside the buffer are fatal if trusted.** A `METHOD_NEITHER` structure that embeds a pointer the driver dereferences in kernel mode hands the caller a direct arbitrary-address read or write. No amount of probing the outer structure fixes an inner pointer that is never validated — and kernel addresses can never be validated as "safe to write" from a user-supplied value at all.
- The driver's dispatch routine may run in an arbitrary process context for some paths (notably completion-adjacent or pended work resumed elsewhere). A neither-method handler that assumes it runs in the caller's process context and dereferences the user pointer later, from a worker thread, is dereferencing that address in a different address space — at best a crash, at worst a confused-deputy write into an unrelated process or the kernel.

For read/write (as opposed to IOCTL), the equivalent of neither is a device object with neither `DO_BUFFERED_IO` nor `DO_DIRECT_IO` set; the buffer arrives as `Irp->UserBuffer` with the same obligations. Filesystems and the highest-throughput device classes use direct or neither deliberately and build disciplined access wrappers; a general-purpose control device has no such excuse.

#### Method selection summary

| Method | Who probes/locks | Driver sees | Principal risks |
| --- | --- | --- | --- |
| `METHOD_BUFFERED` | Manager copies both ways | `AssociatedIrp.SystemBuffer` | Length validation, shared in/out buffer, `Information` overstatement |
| `METHOD_IN_DIRECT` | Manager: input copied, output locked | System buffer + `MdlAddress` | Content mutation under the MDL, unchecked mapping failure |
| `METHOD_OUT_DIRECT` | Manager: output copied, input locked | `MdlAddress` + system buffer | Same as above, mirrored; rarely appropriate |
| `METHOD_NEITHER` | Nobody | `Type3InputBuffer`, `UserBuffer` raw pointers | Double-fetch, unprobed dereference, embedded pointers, wrong-context access |

Review rule of thumb: every `METHOD_NEITHER` code in a driver's IOCTL table gets a full manual audit of its handler. Every buffered code gets a length-and-`Information` audit. That triage alone orders most of a review correctly.

### IOCTL definition: CTL_CODE and control-code anatomy

`DeviceIoControl` is the general-purpose escape hatch of the I/O model: one system call, an unbounded private protocol. The protocol key is the 32-bit control code, built by the `CTL_CODE` macro defined in the WDK headers:

```c
#define CTL_CODE(DeviceType, Function, Method, Access) \
    (((DeviceType) << 16) | ((Access) << 14) | ((Function) << 2) | (Method))
```

#### Field layout

| Bits | Field | Meaning |
| --- | --- | --- |
| 31–16 | Device type | The `FILE_DEVICE_*` value; must match the device type the device object was created with for manager-routed codes. Values below `0x8000` are Microsoft-reserved; vendor-defined types start at `0x8000` |
| 15–14 | Required access | `FILE_ANY_ACCESS` (0), `FILE_READ_DATA` (1), `FILE_WRITE_DATA` (2), or both (3) |
| 13–2 | Function code | The operation number. Values below `0x800` are Microsoft-reserved; vendor-defined functions start at `0x800` |
| 1–0 | Transfer method | `METHOD_BUFFERED` (0), `METHOD_IN_DIRECT` (1), `METHOD_OUT_DIRECT` (2), `METHOD_NEITHER` (3) |

A typical vendor definition set:

```c
#define IOCTL_VENDOR_READ_INFO \
    CTL_CODE(FILE_DEVICE_UNKNOWN, 0x800, METHOD_BUFFERED, FILE_ANY_ACCESS)

#define IOCTL_VENDOR_WRITE_CONFIG \
    CTL_CODE(FILE_DEVICE_UNKNOWN, 0x801, METHOD_BUFFERED, \
             FILE_READ_DATA | FILE_WRITE_DATA)

#define IOCTL_VENDOR_MAP_SECTION \
    CTL_CODE(FILE_DEVICE_UNKNOWN, 0x802, METHOD_NEITHER, FILE_ANY_ACCESS)
```

The handler receives the code in `Parameters.DeviceIoControl.IoControlCode` and typically decodes nothing — it switches on the full 32-bit value, which implicitly switches on method and access bits simultaneously. Two consequences follow:

- **The method is part of the switch case.** A caller cannot submit code `0x802` "as buffered"; the low two bits are fixed by the constant. But a caller *can* submit any function code with any method bits they like — the resulting 32-bit value simply will not match a defined case and must fall into a default that fails with `STATUS_INVALID_DEVICE_REQUEST`. Handlers whose default case does something other than fail are suspect by construction.
- **Decoding helpers exist and should be used in logging and validation.** `DEVICE_TYPE_FROM_CTL_CODE`, `METHOD_FROM_CTL_CODE`, and `FILE_ACCESS_FROM_CTL_CODE`-style extraction (spelled in the headers as macros over the code) let a handler assert properties generically — for example, rejecting any code whose method is `METHOD_NEITHER` that arrives on a code path not designed for it.

#### IOCTL versus FSCTL

Filesystem control codes use the same `CTL_CODE` construction with device type `FILE_DEVICE_FILE_SYSTEM`. They arrive under `IRP_MJ_FILE_SYSTEM_CONTROL`, not `IRP_MJ_DEVICE_CONTROL`, and are dispatched to filesystems and minifilters. Microsoft-defined FSCTLs (oplocks, reparse points, sparse files, USN journal, encryption) carry semantics the filesystem must honour; vendor FSCTLs on a private filesystem or filter are as much a private protocol as any IOCTL and merit identical review.

#### Input/output length handling

Every IOCTL handler works with four values from the stack location:

| Value | Meaning |
| --- | --- |
| `InputBufferLength` | Bytes the caller actually supplied as input |
| `OutputBufferLength` | Bytes the caller's output buffer can hold |
| `Type3InputBuffer` | Input pointer — meaningful only for `METHOD_NEITHER` |
| `Irp->IoStatus.Information` (set by driver) | Bytes the manager should copy back / report as transferred |

The validation pattern for a buffered handler is fixed and auditable:

```c
case IOCTL_VENDOR_READ_INFO: {
    if (stack->Parameters.DeviceIoControl.InputBufferLength
            < sizeof(VENDOR_REQUEST)) {
        status = STATUS_BUFFER_TOO_SMALL;
        break;
    }
    if (stack->Parameters.DeviceIoControl.OutputBufferLength
            < sizeof(VENDOR_INFO)) {
        status = STATUS_BUFFER_TOO_SMALL;
        break;
    }
    // request/response occupy the same system buffer under
    // METHOD_BUFFERED: copy the request out before writing the reply.
    request = *(PVENDOR_REQUEST)Irp->AssociatedIrp.SystemBuffer;
    // ... perform the operation using the local copy ...
    RtlZeroMemory(Irp->AssociatedIrp.SystemBuffer, sizeof(VENDOR_INFO));
    *(PVENDOR_INFO)Irp->AssociatedIrp.SystemBuffer = info;
    Irp->IoStatus.Information = sizeof(VENDOR_INFO);
    status = STATUS_SUCCESS;
    break;
}
```

Deviations to flag on sight: casting the system buffer to a structure larger than the validated length; returning `Information` equal to `OutputBufferLength` regardless of bytes produced; treating a variable-length field inside the request (a count of following elements) as trusted without checking `count * elementSize` against `InputBufferLength` with overflow-safe arithmetic. Integer overflow in exactly that multiplication is a recurring pool-corruption primitive.

### Access checks: what the code's access bits do and do not do

The most persistently misunderstood part of the IOCTL design is the access field of `CTL_CODE`. The misunderstanding has a specific shape: a developer sets `FILE_READ_DATA | FILE_WRITE_DATA` in the code, observes that the constant looks restrictive, and believes the system now enforces that restriction per operation. It does not — at least, not in the way the developer hopes.

#### What actually happens

The required-access bits are consumed by the I/O manager at **dispatch setup time** in one narrow way: when the manager builds the IRP for `NtDeviceIoControlFile`, it compares the access bits of the submitted control code against the access granted on the handle. If the code demands `FILE_WRITE_DATA` and the handle was opened with read access only, the manager fails the call before dispatch. That is a real check, and it is worth having.

Its limits are decisive:

1. **It is only as strong as the handle's granted access.** The handle's access was decided at create time by the device object's ACL. If the ACL grants `GENERIC_ALL` (or read/write) to `Everyone` — a depressingly common default in hand-rolled drivers — the per-code check compares against an already-wide grant and excludes nobody.
2. **`FILE_ANY_ACCESS` opts out entirely.** Any code defined with access 0 is callable on any handle, including one opened with minimal access. Vendor code tables are full of `FILE_ANY_ACCESS` on operations that plainly mutate state, because the developer copied a sample and never revisited the field.
3. **The bits describe the handle, not the caller.** They cannot express "administrators only", "the owning service only", "callers in session 0 only", or any other identity-based policy. A standard user and an administrator holding handles with the same granted access are indistinguishable to this mechanism.
4. **The check does not exist at all for kernel-originated requests** and does not apply to `IRP_MJ_READ`/`IRP_MJ_WRITE` semantics beyond the handle's basic read/write grant.

The accurate summary, which Microsoft's own driver security guidance states: **the access bits in the control code are not an access check.** They are a coarse handle-compatibility filter. Authorization — deciding whether *this caller* may perform *this operation* — is the dispatch routine's job.

#### Doing the check in the dispatch routine

Drivers that need real authorization implement it explicitly. The available primitives:

| Primitive | What it establishes |
| --- | --- |
| `SeSinglePrivilegeCheck` with a privilege such as `SeLoadDriverPrivilege` | Caller holds a specific privilege (checked against the request's security context) |
| `IoGetCurrentIrpStackLocation(Irp)->Parameters.Create.SecurityContext` / the thread token | Identity material for the create path |
| `SeAccessCheck` against a driver-built security descriptor | Full ACL evaluation against an object-specific policy |
| `IoThreadToProcess`, token queries via `SeQueryInformationToken` | Process/token properties: integrity level, session, elevation, app-container state |
| SID comparison against a well-known SID (`SeLocalSystemSid`, administrators alias) | Caller is SYSTEM or an administrator |
| Client identity captured at create time and stored per file object | Authorization decided once, at the gate, then enforced cheaply per operation |

A representative pattern for a sensitive control code:

```c
BOOLEAN IsCallerPrivileged(_In_ PIRP Irp)
{
    PIO_STACK_LOCATION stack = IoGetCurrentIrpStackLocation(Irp);
    // The create-time security context is not carried on an IOCTL IRP;
    // capture the client identity at IRP_MJ_CREATE into the file
    // object's context, or query the requesting thread's token here.
    return SeSinglePrivilegeCheck(
        SeLoadDriverPrivilege,
        Irp->RequestorMode); // illustrative: real code resolves the
                             // subject context from the request/thread
}
```

(The exact subject-context plumbing varies: production code typically captures a security context during `IRP_MJ_CREATE` from `Parameters.Create.SecurityContext->AccessState`, or duplicates the requesting thread's token. The review point is not the plumbing but the presence of *some* explicit check on the sensitive path.)

Design guidance that follows:

- Put the check **in the handler for the sensitive code**, not only in create. Handles can be inherited, duplicated into other processes (`DuplicateHandle`), or opened by a privileged service on a caller's behalf. Create-time-only checks assume handle custody the system does not guarantee.
- Fail with `STATUS_ACCESS_DENIED`, and fail **before** parsing attacker-controlled structures in depth — both to avoid wasting the privileged parser on unauthorized input and to keep the unauthorized path small.
- Treat "the device ACL is restrictive" and "the handler checks" as defence in depth, not alternatives. The ACL keeps unprivileged callers from obtaining a handle at all; the handler check keeps a wrongly-granted or inherited handle from reaching the dangerous operation.

### Classic vulnerable-driver bug classes

The bug classes below are documented as a *class* — they recur across vendors, years, and product categories, they are the basis of Microsoft's vulnerable-driver blocklist work, and they are what a reviewer is trained to find. Each is described at mechanism level: what the driver does wrong, what primitive the caller gains, and what the correct construction looks like.

#### Class 1: Missing caller access checks in the dispatch routine

Mechanism: the device object carries a permissive ACL (or a symbolic link exposes it broadly), the sensitive control codes are defined with `FILE_ANY_ACCESS`, and the handler performs the operation for anyone who can open the device. No memory corruption is involved; the driver works exactly as written. The vulnerability is the absence of authorization.

Primitive gained: whatever the operation is — configuration change, firmware update, register access, process termination helpers, credential or key material readout — available to any local user, including low-integrity and sandboxed processes that can reach the device name.

Correct construction: restrictive device ACL (below), non-`FILE_ANY_ACCESS` codes where the handle model supports it, and an explicit in-handler privilege/identity check on every sensitive code.

This class is the most common and the least excusable, because the fix requires no redesign. It is also the class most often found in motherboard, RGB/peripheral, overclocking, and hardware-monitoring utilities, whose drivers expose enthusiast features to "the local user" without distinguishing which local user.

#### Class 2: Arbitrary kernel read/write from METHOD_NEITHER pointer handling

Mechanism: a `METHOD_NEITHER` handler takes a request structure from `Type3InputBuffer` containing fields such as a target address, a length, and a value or a buffer pointer, and then:

- copies from the supplied address into the caller's output (arbitrary read),
- copies caller data to the supplied address (arbitrary write),
- or dereferences a supplied pointer directly as a kernel structure.

Variants include handlers that probe the outer structure but not an inner pointer, handlers that validate the address is "in range" against a bound the caller also supplies, and handlers that read fields twice (double-fetch) so the validated address is not the used address.

Primitive gained: arbitrary kernel memory read and/or write — the complete primitive. From there, token manipulation, process-list unlinking, callback removal, and policy tampering are all data-only operations that do not require executing unsigned code, which is why this class remains potent even under HVCI (see below).

Correct construction: do not expose address-bearing structures to user mode at all. If an operation genuinely needs caller data, copy it into a kernel allocation under `__try`/`ProbeForRead`, validate scalar fields from the copy, and never let a user-supplied value become a kernel pointer. Where the operation is inherently "access this hardware address", the address must come from the driver's own configuration (INF, ACPI, BAR enumeration), never from the request.

#### Class 3: Physical memory mapping IOCTLs

Mechanism: the driver offers a code that takes a physical address and length from the request and returns a user-mode mapping of it, typically built on `MmMapIoSpace` / `MmMapIoSpaceEx`, or maps a section over physical memory. The documented purpose is usually legitimate in the vendor's mind — a diagnostic utility inspecting device memory — but the request controls *which* physical memory.

Primitive gained: read/write access to arbitrary physical RAM from user mode. Physical access subsumes virtual access: page tables themselves are in physical memory, so the caller can rewrite the machine's memory management structures, not merely the data they point to.

Correct construction: physical mapping, where unavoidable, must be restricted to the address ranges belonging to the driver's own device (its BARs as enumerated by PnP), with the range computed by the driver, the length clamped to the resource, and the operation gated by privilege. `MmMapIoSpaceEx` with the `PAGE_NOCACHE` and protection parameters chosen deliberately — and never with caller-supplied base/length — is the floor, not the ceiling. On modern Windows, the related `ZwMapViewOfSection` over `\Device\PhysicalMemory` is itself restricted to kernel callers; a driver that re-opens that capability to user mode is re-creating a surface the platform deliberately closed.

A sibling pattern deserves naming: drivers that expose **PCI configuration space** or **BAR contents** by index/offset from the request. The mechanism and fix are the same — the driver must confine offsets to its own device's resources.

#### Class 4: MSR and port I/O exposure

Mechanism: control codes that read/write a model-specific register (`__readmsr` / `__writemsr` semantics surfaced through an IOCTL) or perform port I/O (`READ_PORT_UCHAR` family / `__inbyte` semantics) with the register number or port supplied by the caller.

Primitive gained: MSR write is a well-known route to overwriting architectural state that the kernel relies on — the canonical example class being the system-call entry MSRs — and port I/O reaches legacy device space directly. Even read-only MSR access leaks kernel addresses and configuration useful for defeating KASLR.

Correct construction: there is no safe general-purpose user-mode MSR/port service. A driver that needs one specific MSR for its own feature should hard-code the register, validate the value against the feature's semantics, and gate the code. Anything shaped like "register number in, value out" is a vulnerability by shape, regardless of the vendor's intent.

#### Class 5: Firmware variable and platform-configuration access

Mechanism: IOCTLs that get/set UEFI variables (`GetFirmwareEnvironmentVariable` semantics re-implemented in a driver), write BIOS/UEFI configuration, update firmware, or expose SMBIOS/ACPI data for write. Some are thin wrappers whose only check is that the caller could open the device.

Primitive gained: persistent, below-the-OS configuration control. Malicious firmware-variable writes can alter Secure Boot policy variables (where the variable's own authentication permits), corrupt boot configuration to render the machine unbootable, or persist settings that survive OS reinstallation. Firmware *update* IOCTLs without signature enforcement in the driver duplicate — badly — a check the platform firmware is supposed to own.

Correct construction: rely on the OS's own firmware-variable path, which enforces privilege (`SeSystemEnvironmentPrivilege`) and variable-level authentication; a private driver path must enforce at least the same privilege and must never bypass variable authentication attributes.

#### Class 6: Process and object manipulation helpers

Mechanism: utility drivers that expose operations such as "open process by PID with this access", "terminate process by PID", "read/write another process's memory", or "grant this handle", implemented with `ObOpenObjectByPointer`, `ZwTerminateProcess`, or `MmCopyVirtualMemory` against caller-supplied PIDs and addresses, without verifying that the caller could have obtained equivalent access through the normal object-manager path.

Primitive gained: circumvention of process access control — reading a protected process's memory, terminating security software, or obtaining handles the caller's token would never be granted. This class is the natural tool of choice for tampering with endpoint protection from user mode without any memory corruption at all.

Correct construction: if the operation duplicates an OS facility, call the OS facility and let its access checks run. A driver that opens objects on a caller's behalf must perform `SeAccessCheck` with the caller's context against the target object's descriptor, exactly as the object manager would.

#### Class 7: Memory-safety defects in the handlers themselves

Mechanism: the ordinary C defect catalogue, relocated to ring 0:

- Buffer overflows from trusting a caller-supplied length against a fixed kernel buffer or structure.
- Integer overflow in `count * size` allocation/copy computations.
- Out-of-bounds indexing from a caller-supplied index into a kernel table.
- Use-after-free across the cleanup/close and IOCTL paths when per-open state is freed while operations are pended.
- Race conditions between two handles to the same device mutating shared global state the driver assumed was single-open.
- Uninitialized kernel memory returned to the caller because a response structure was not zeroed and `Information` covers the whole structure (information disclosure; pool residue can include pointers that defeat KASLR).

Primitive gained: ranges from information disclosure to controlled pool corruption. Severity depends on exploitability engineering, but the review stance is uniform: in kernel mode there is no "minor" memory bug, because the blast radius of any corruption is the whole machine.

Correct construction: length validation before use, overflow-checked arithmetic (`RtlULongMult`-family safe functions or equivalent), zeroing of response buffers, per-open state with reference discipline, and locking that matches the actual concurrency the namespace exposure allows.

#### Summary table

| Class | Root cause | Caller gains | Primary fix |
| --- | --- | --- | --- |
| Missing access checks | Permissive ACL + `FILE_ANY_ACCESS` + no handler check | The operation itself, unauthenticated | ACL + in-handler authorization |
| Neither-method pointers | User value used as kernel pointer | Arbitrary kernel R/W | Copy-in, validate scalars, never trust pointers |
| Physical memory mapping | Caller-supplied physical address to `MmMapIoSpace` | Arbitrary physical R/W | Driver-owned ranges only, privilege-gated |
| MSR / port I/O | Caller-supplied register/port | Architectural state control | Hard-code targets or remove the feature |
| Firmware variables | Unprivileged get/set path | Persistent platform tampering | OS path + `SeSystemEnvironmentPrivilege` |
| Process helpers | Object access without `SeAccessCheck` | Cross-process access bypass | Defer to object-manager checks |
| Handler memory bugs | Length/index/race defects in ring 0 | Disclosure to pool corruption | Validation, safe arithmetic, locking |

#### BYOVD: why these classes matter beyond the host product

Bring Your Own Vulnerable Driver (BYOVD) is the operational pattern that turned the classes above from local privilege-escalation bugs into a standard stage of intrusions and ransomware campaigns. The mechanics are simple and worth stating plainly:

1. The attacker, already running code as a standard user or even as administrator without kernel access, brings a **legitimately signed** driver that contains one of the flaws above — often the driver of an unrelated hardware or utility product.
2. Because the signature is valid, driver signature enforcement admits the driver (subject to blocklists, below). Administrator rights, or a separate escalation to obtain the load-driver privilege, are needed to install it; BYOVD is therefore usually a *post-administrator* technique for crossing the last boundary: from admin to kernel.
3. Through the driver's flaw, the attacker obtains kernel execution or arbitrary kernel read/write, and uses it for the goal that user-mode admin rights could not achieve directly: disabling or blinding endpoint protection (terminating its processes, removing its callbacks, corrupting its state), tampering with telemetry, or entrenching below the OS.

The defensive consequences shape platform policy:

- **The vulnerable driver blocklist.** Microsoft maintains a recommended blocklist of known-vulnerable signed drivers, distributed through Windows security intelligence and applied by code integrity; when HVCI (memory integrity) is enabled, the blocklist is enforced as policy. The list is reactive by nature — a driver must be known to be listed — which is why it is a mitigation, not a solution.
- **Load-time friction matters.** Every control that raises the cost of loading an arbitrary signed driver (signature policy, blocklist currency, restricting `SeLoadDriverPrivilege`, monitoring service-install and driver-load telemetry) cuts into the technique's reliability, even though none eliminates it alone.
- **Vendor hygiene is ecosystem hygiene.** A vulnerable driver endangers machines that never installed the vendor's product, because the signed binary circulates on its own. This is the argument reviewers use when a vendor protests that their device "is only used by enthusiasts": the blast radius of a signed flaw is every Windows machine.

For the reviewer, BYOVD reframes priority. A flaw in a driver for a niche device is not a niche finding. If the binary is signed and loadable, the finding's severity is set by the primitive, not by the product's market share.

### Driver frameworks: WDM, KMDF, and UMDF

Writing a driver in raw WDM means implementing every contract in this section by hand: dispatch routines, PnP and power state machines, cancellation, queueing, synchronization, and the pending/completion protocol. The frameworks exist because the industry measured how often that goes wrong.

#### WDM: the raw model

The Windows Driver Model is the substrate everything else builds on. A WDM driver:

- Registers dispatch routines in `DriverEntry`, creates device objects in `AddDevice` (or in `DriverEntry` for legacy/control devices).
- Implements the full PnP minor-function state machine (start, stop, remove, surprise removal, resource requirements, capabilities) and the power state machine (device and system power states, wait/wake), forwarding what it does not handle.
- Manages its own IRP queues, cancel routines, and completion logic.

WDM remains mandatory or natural for some classes — filesystems do not use KMDF; storage and network have their own port/miniport models layered on WDM concepts — but for a general device driver, choosing raw WDM today means voluntarily re-implementing solved problems, each of which is a defect opportunity.

#### KMDF: what the framework absorbs

The Kernel-Mode Driver Framework interposes a framework driver and a runtime library between the OS and the vendor's code. The vendor writes **event callbacks** (`EvtDeviceAdd`, `EvtIoDeviceControl`, `EvtDeviceD0Entry`, and so on) against framework objects (`WDFDEVICE`, `WDFQUEUE`, `WDFREQUEST`, `WDFMEMORY`), and the framework owns the IRP machinery.

```c
// KMDF: the IOCTL surface is a queue callback, not a dispatch routine.
VOID EvtIoDeviceControl(
    _In_ WDFQUEUE   Queue,
    _In_ WDFREQUEST Request,
    _In_ size_t     OutputBufferLength,
    _In_ size_t     InputBufferLength,
    _In_ ULONG      IoControlCode
    )
{
    NTSTATUS status;
    PVOID    inBuffer;
    size_t   actualLength;

    status = WdfRequestRetrieveInputBuffer(
        Request, sizeof(VENDOR_REQUEST), &inBuffer, &actualLength);
    if (!NT_SUCCESS(status)) {
        WdfRequestComplete(Request, status);
        return;
    }
    // ... validate and operate ...
    WdfRequestCompleteWithInformation(Request, STATUS_SUCCESS, bytes);
}
```

What KMDF absorbs:

| Concern | Framework behaviour |
| --- | --- |
| PnP/power state machines | The framework implements the full state machines and calls the driver only at meaningful transitions (`EvtDevicePrepareHardware`, `EvtDeviceD0Entry`, `EvtDeviceD0Exit`, release-hardware) |
| Dispatch and queueing | Requests arrive on configured queues (sequential, parallel, or manual dispatch); the framework enforces the queue's concurrency contract |
| Cancellation | Framework queues are cancel-aware; a request cancelled while queued is removed without driver code, and in-flight cancellation is delivered in an orderly way |
| Completion and pending | `WDFREQUEST` lifetime rules replace raw pending bookkeeping; completing twice or touching a completed request is caught by Driver Verifier framework checks |
| Synchronization | Per-device and per-queue locks with automatic acquisition around callbacks (configurable), replacing hand-rolled spinlock/serialization discipline for common cases |
| Object lifetime | Framework objects are reference-counted with parent/child cleanup and delete callbacks, replacing ad-hoc extension teardown |

What remains the driver's responsibility — and this is the part framework marketing undersells:

- **All IOCTL semantics and authorization.** KMDF delivers the control code and buffers; it does not know which codes are sensitive. `WdfRequestRetrieveInputBuffer` validates minimum length for the caller, but field-level validation, access checks, and method discipline are unchanged obligations. (KMDF also enforces the declared method's buffer presentation, which removes some — not all — `METHOD_NEITHER` hazards; a driver can still request the raw `Type3InputBuffer` equivalent via `WdfRequestRetrieveInputWdmMdl` / format-request APIs and misuse it.)
- **Hardware programming.** Register access, DMA setup (though KMDF provides DMA abstractions), interrupt handling via `WDFINTERRUPT` callbacks.
- **Security descriptor choice.** `WdfDeviceCreate` accepts an `SDDL` string through `WdfDeviceInitAssignSDDLString`; choosing a permissive string is as possible in KMDF as anywhere else.
- **Correct use of the abstractions.** Retrieving an output buffer and reporting a larger information length than written is still an information leak; the framework copies back what the driver claims.

#### UMDF: moving the driver out of the kernel

The User-Mode Driver Framework hosts the driver in a user-mode process (the driver host), with a kernel reflector shuttling IRPs between the device stack and the host. UMDF drivers are written against COM-style interfaces (`IWDFDevice`, `IWDFIoQueue`, `IWDFFile`) in C++.

Security-relevant properties:

- A crash or memory bug in a UMDF driver is contained to the host process: the machine does not bugcheck, and the blast radius of a flaw is a sandboxed-ish user process rather than ring 0. The host runs with restricted privileges by design.
- The surface is deliberately limited: UMDF is appropriate for protocol devices, sensors, printers-adjacent classes, and other devices that do not need direct hardware/DMA access or kernel data structures. A UMDF driver cannot offer an arbitrary-kernel-write IOCTL because it has no kernel write to offer — the worst case is compromise of the host process and whatever the reflector permits.
- The trade is performance and capability: every request crosses a process boundary, and whole categories of kernel integration (filtering in a storage stack, filesystem work) are out of scope.

The architectural lesson generalizes: **the cheapest way to secure a driver is to not have its dangerous parts in the kernel.** Framework selection is a security decision before it is a productivity decision.

#### Framework comparison

| Dimension | WDM | KMDF | UMDF |
| --- | --- | --- | --- |
| Execution context | Kernel | Kernel | User-mode host process |
| PnP/power | Hand-written state machines | Framework-owned; transition callbacks | Framework-owned |
| Queueing/cancel | Hand-written | Framework queues | Framework queues |
| Bug blast radius | Whole machine | Whole machine | Host process (device restart, no bugcheck) |
| IOCTL authorization | Driver's job | Driver's job | Driver's job, but kernel primitive unavailable |
| Typical use | Filesystems, storage/network miniports, legacy | General hardware drivers | Protocol/sensor/class devices without DMA needs |

### Filesystem minifilters

Filesystem drivers in the legacy model — a full `IRP_MJ_*` dispatch implementation layered over a volume stack — were so difficult to write correctly that Microsoft built a dedicated framework for the filtering use case: the **Filter Manager** (`FltMgr`), and drivers written to it are **minifilters**. Antivirus, encryption, backup, data-loss-prevention, and monitoring products are overwhelmingly minifilters today, and the minifilter surface is a security surface in its own right.

#### Registration and altitudes

A minifilter registers with `FltRegisterFilter`, supplying a `FLT_REGISTRATION` structure that declares:

- The operation callbacks it wants: an array of `FLT_OPERATION_REGISTRATION` entries, one per major function, each naming a pre-operation and/or post-operation callback.
- Context registration: the kinds of context the filter attaches to volumes, instances, files, streams, and transactions, with sizes and cleanup callbacks.
- Its unload and instance-setup/teardown routines.

```c
CONST FLT_OPERATION_REGISTRATION Callbacks[] = {
    { IRP_MJ_CREATE,
      0,
      MinifilterPreCreate,
      MinifilterPostCreate },
    { IRP_MJ_WRITE,
      FLTFL_OPERATION_REGISTRATION_SKIP_PAGING_IO,
      MinifilterPreWrite,
      NULL },
    { IRP_MJ_OPERATION_END }
};

status = FltRegisterFilter(DriverObject, &Registration, &FilterHandle);
if (NT_SUCCESS(status)) {
    status = FltStartFiltering(FilterHandle);
}
```

**Altitudes** order minifilters within the stack. An altitude is a numeric string assigned by Microsoft (vendors request allocations; ranges correspond to functional bands — anti-virus near the top of its band, encryption, replication, and so on, with the documented load-order groups ordering the bands themselves). Altitude decides who sees an operation first on the way down and last on the way up, which for security products is not ceremony: an AV filter must scan content before an encryption filter transforms it, and a monitoring filter's view of "what happened" depends on its position relative to filters that modify data.

Instance attach is per-volume: `FltAttachVolume` (or automatic attach via instance-setup callbacks) places the filter on volumes as they mount, and the filter's instance-setup routine decides — by filesystem type, volume properties — whether to attach at all.

#### Pre- and post-operation callbacks

The callback model replaces dispatch:

- A **pre-operation callback** (`FLT_PREOP_CALLBACK`) inspects the operation described by `FLT_CALLBACK_DATA` — the I/O parameters are exposed through the callback data's `Iopb` (`FLT_IO_PARAMETER_BLOCK`), which mirrors the IRP stack-location parameters — and returns a disposition: pass through (with or without a post callback), complete the operation itself, disown it, or queue it to a worker (`FLT_PREOP_CALLBACK_DATA_DIRTY` and related rules govern parameter modification).
- A **post-operation callback** (`FLT_POSTOP_CALLBACK`) runs on completion, sees the final status, and may inspect or modify results. Post callbacks can be called at `DISPATCH_LEVEL` (the dreaded "drain" constraint): a post-op that needs `PASSIVE_LEVEL` must post the work or ask the Filter Manager to drain safely, and mishandling this is a standard minifilter crash source.

Name handling is a minifilter speciality with direct security weight. `FltGetFileNameInformation` returns normalized or opened names for the target of an operation, parsed into components. Security products make allow/deny decisions from these names; the correctness rules (query the name in the right callback, respect the name's validity flags, never cache a name across a rename without invalidation) are where bypasses have historically hidden — for example, deciding on the name in a pre-create callback using a path form that the filesystem later resolves differently.

#### IRP_MJ_CREATE handling and why AV/EDR lives here

The create operation is the control point of filesystem security. Every open of every file by every process funnels through `IRP_MJ_CREATE` down the volume's filter stack. A minifilter's post-create callback runs after the filesystem has resolved the name and established what the file actually is, with the created file object in hand — the ideal vantage to:

- Inspect the caller's identity and the target's identity together.
- Trigger a scan of content (in coordination with pre-read/pre-write callbacks and scan-on-write logic) before the opener proceeds.
- Deny or audit opens of protected locations by protected-process policy.

Endpoint protection lives here, combined with the kernel callback mechanisms outside the filesystem (process/image notify routines and object-manager callbacks covered elsewhere in this file), because this is the only layer that sees *all* file activity with full context regardless of which API the caller used. User-mode hooking sees only processes that cooperate; the minifilter sees the machine.

The same vantage makes minifilter bugs expensive:

- A minifilter is in the path of every I/O on the volume. A deadlock, a leak, or an unhandled status does not degrade one application; it degrades the volume.
- Post-create checks that open the file again (to scan it) must avoid re-entering their own create path — the Filter Manager provides flags and the ecosystem uses reparse/bypass conventions; getting this wrong recurses or deadlocks.
- A minifilter that *modifies* data (encryption, redaction) must keep its pre/post view consistent under cancellation and paging I/O, or it corrupts the very content it protects.

#### Minifilter-specific review points

| Point | What to check |
| --- | --- |
| Callback table | Which operations are intercepted; any operation completed by the filter itself gets full handler scrutiny |
| Name decisions | Decisions made on names obtained and validated per the Filter Manager rules; no decision on raw user-supplied path strings |
| Altitude and load order | Claimed altitude matches the vendor's allocation; product behaviour does not silently depend on being above/below a competitor |
| Context cleanup | Stream/file contexts freed in the registered cleanup callbacks; no cross-open state confusion |
| Paging I/O | Callbacks skip or correctly handle paging I/O (`IRP_PAGING_IO`); security logic must not block the memory manager's own writes |
| Communication ports | `FltCreateCommunicationPort` server ports have their own security descriptor — check it exactly as a device ACL (below) |

That last row deserves emphasis. Minifilters commonly expose a **communication port** for their user-mode service (`FilterConnectCommunicationPort` on the user side). The port object takes a security descriptor at creation. A permissive descriptor lets any local process send messages to the kernel component — re-creating, inside the minifilter, the entire IOCTL authorization problem, in a product whose purpose is security. Review the port descriptor and the message handler's caller checks with the same rigour as any dispatch routine.

### Fast I/O and cached I/O

Not every read or write becomes an IRP. Two structural optimizations sit in front of the IRP path, and a reviewer needs them at the level of "what exists and when it is used", because they explain behaviour that otherwise looks like driver inconsistency.

#### Fast I/O

Filesystem drivers may populate a `FAST_IO_DISPATCH` table on the driver object. When a read or write can be satisfied from the cache without blocking, the I/O manager (via the cache manager's and memory manager's paths) calls the filesystem's fast I/O entry points — `FastIoRead`, `FastIoWrite`, `FastIoCheckIfPossible`, and the query-information family — instead of building an IRP.

Properties that matter:

- Fast I/O is an optimization with a contract: if the operation cannot complete immediately and synchronously, the routine declines (`FALSE` or `STATUS` paths per routine) and the manager falls back to the IRP path. Filesystems must implement both paths consistently; a security check present in the IRP path but absent in fast I/O is a bypass by construction. (In practice, access checks concentrate in the create path, which has no fast I/O equivalent — but data-path checks in a filter or filesystem must account for both routes.)
- Minifilters are insulated: the Filter Manager presents a unified IRP/callback view, and fast I/O from above is translated appropriately — one of the concrete ways FltMgr reduced the legacy filter bug population.
- `FastIoDetachDevice` and the device-control fast path (`FastIoDeviceControl`) exist; the latter is why some IOCTL traffic to filesystems may not appear where a novice expects in a trace.

#### Cached I/O

When a file is opened for cached access, reads and writes are satisfied against the system cache: the cache manager copies between the user buffer and cache pages, and the memory manager faults data in from the filesystem via paging I/O IRPs as needed. The driver's view changes accordingly:

- A cached write may complete to the caller before any IRP reaches the disk stack; the data reaches the device later, as lazy-writer paging I/O, in a system thread context, with `IRP_PAGING_IO` set.
- Noncached I/O (opened with `FILE_NO_INTERMEDIATE_BUFFERING`, or direct device reads) bypasses this and arrives as ordinary IRPs with MDL-described buffers.
- Security logic keyed on thread identity or timing ("who wrote this, when") must be designed against the cached reality: the thread completing a paging write is not the thread that issued the logical write. Products that attribute activity by current thread in the data path misattribute cached I/O as a matter of routine.

### IRP cancellation and cancel-safe queues

Cancellation is where the asynchronous design sends its bill. A caller that supplied an overlapped request can cancel it (`CancelIoEx`), a thread exit cancels its outstanding IRPs, and cleanup of a file object with pended requests forces the issue. The I/O manager signals cancellation by setting the IRP's `Cancel` flag and invoking the **cancel routine** the owning driver registered with `IoSetCancelRoutine`.

The legacy hand-rolled protocol is notoriously racy:

- The cancel routine runs at `DISPATCH_LEVEL` holding the cancel spinlock discipline the manager defines.
- The race between "dispatch routine removes IRP from queue to process it" and "cancel routine removes the same IRP to cancel it" must be resolved exactly once, for every IRP, forever. The historical pattern — interlocked exchange of the cancel-routine pointer to `NULL` as a claim check — is correct only when applied with total consistency.
- Completing a cancelled IRP with `STATUS_CANCELLED` after the caller has freed its context is the mirror-image failure.

The platform's answer is the **cancel-safe queue** (`IO_CSQ`): `IoCsqInitialize`, `IoCsqInsertIrp`, `IoCsqRemoveIrp`, `IoCsqRemoveNextIrp`, with driver-supplied acquire/release lock and peek routines. The library owns the cancel race; the driver owns queue policy. KMDF queues provide the same guarantee at a higher level. A modern review treats a hand-rolled cancel routine in new code the way it treats hand-rolled cryptography: not automatically wrong, but carrying the burden of proof.

Security angles on cancellation, often missed:

- **Cancellation is an attacker-controlled timing signal.** Any local caller can cancel at the worst moment, repeatedly. Code that is only correct when cancellation is rare is incorrect.
- **Pended IOCTLs without cancellation support are a resource-pinning primitive.** A caller opens many handles, pends requests on each, and holds kernel pool and driver state indefinitely. Bounded queues and cancellation support are availability controls.
- **Cleanup must cancel or drain.** The `IRP_MJ_CLEANUP` handler is where a driver learns the handle is gone; per-open pended requests must be completed or cancelled there, or the driver holds references to a file object whose owner has left — the setup for use-after-free when the pended work later completes.

### Worked example: a buffered IOCTL end to end

The pieces above assemble into one concrete trace. Consider a caller issuing:

```c
DeviceIoControl(handle, IOCTL_VENDOR_READ_INFO,
                &request, sizeof(request),
                &info,    sizeof(info),
                &returned, NULL);
```

1. **User-mode front end.** `DeviceIoControl` in `KernelBase` validates its own arguments at the Win32 level and calls `NtDeviceIoControlFile` with the handle, the control code, and the two buffer/length pairs.
2. **Handle and access pre-check.** The executive resolves the handle to its file object, confirms the handle's granted access satisfies the code's required-access bits (the narrow check described earlier), and identifies the top device object from the file object.
3. **Buffer staging.** Because the code declares `METHOD_BUFFERED`, the I/O manager allocates a system buffer sized to the larger of the input and output lengths, copies the caller's input in, and records the user output address for the completion copy-back. A failure to allocate or copy fails the call before any driver code runs.
4. **IRP construction.** The manager allocates an IRP with a stack location per stack layer, sets the top location's major function to `IRP_MJ_DEVICE_CONTROL`, fills `Parameters.DeviceIoControl` with the code and both lengths, points `AssociatedIrp.SystemBuffer` at the staged buffer, and records the requesting thread and `RequestorMode`.
5. **Dispatch.** The top driver's IOCTL dispatch routine runs. If the device is a control device with no lower layer, this driver is both first and last: it validates lengths, performs its in-handler authorization check, copies the request out of the shared system buffer, performs the operation, writes the response, sets `IoStatus.Information`, and completes.
6. **Forwarding variant.** If instead a filter sits above the functional driver, the filter's dispatch runs first. It may inspect the code, set a completion routine, and forward; the functional driver then performs the operation and completes; on the unwind, the filter's completion routine inspects the result before the manager finishes the request.
7. **Completion.** `IoCompleteRequest` unwinds any remaining completion routines, copies `IoStatus.Information` bytes from the system buffer to the caller's output buffer, fills the caller's `IO_STATUS_BLOCK` (surfaced as the `BytesReturned` value), frees the system buffer and the IRP, and signals the caller — inline if the whole path ran synchronously, or via the overlapped completion mechanism if the request pended.

Every security property of the operation is decided at steps 2, 5, and 6: step 2 is the only system-provided authorization, step 5 is where the owning driver must add its own, and step 6 is where a filter can add or accidentally subtract scrutiny. A reviewer reading a trace (from a debugger, ETW I/O tracing, or a tool such as IRPMon-style monitors) maps observed behaviour onto exactly these steps.

### Execution context, IRQL, and reentrancy

Three environmental facts constrain every handler and explain a family of defects that pure logic reading misses.

#### IRQL discipline

Interrupt request levels govern what a routine may do: paging in memory, waiting on objects, and most synchronization primitives require low IRQLs, while completion-adjacent and DPC-context code runs at `DISPATCH_LEVEL` where pageable code and data are off-limits.

| Context | Typical IRQL | Consequences |
| --- | --- | --- |
| Dispatch routines (create, IOCTL, read/write entry) | `PASSIVE_LEVEL` in the caller's thread for the top driver | May wait, may touch pageable memory, may call most executive services |
| Completion routines | Up to `DISPATCH_LEVEL` | Must not wait or touch pageable data; defer real work to a work item |
| DPC routines (interrupt completion) | `DISPATCH_LEVEL` | Same restrictions; this is where pended hardware requests usually finish |
| Cancel routines | `DISPATCH_LEVEL`, cancel-spinlock rules | Minimal work only: dequeue and complete, nothing more |
| Minifilter post-operation callbacks | Up to `DISPATCH_LEVEL` | Must post or drain to reach passive level safely |

Defects follow predictably: a completion routine that calls a wait-capable API, a handler that touches a pageable structure after raising IRQL with a spinlock, or a post-create minifilter callback that performs passive-only work inline. Driver Verifier's IRQL checking exists because these errors are systematic, not occasional.

#### Arbitrary thread context

Only the *first* dispatch of a top-level IRP is guaranteed to run in the requesting thread's context, and not even that holds for every path (kernel-originated requests, reflected requests, and requests resumed after pending all break the assumption). Handlers must therefore never:

- Dereference a user-mode pointer on the assumption that "the caller's address space is current" — for `METHOD_NEITHER` this is the difference between a correct probe-and-capture at dispatch time and a wild dereference later.
- Cache the current process or thread as an implicit identity for later authorization decisions; capture an explicit reference or token at create/dispatch time instead.
- Assume the process that issued a request still exists when pended work completes.

#### Reentrancy

A driver can be re-entered through its own actions: completing an IRP can synchronously trigger the next request from the same caller; a minifilter that opens a file re-enters the create path; a handler that calls into another device can receive a callback before it returns. State machines and locks must be designed for the reentrant case — in particular, never hold a lock across `IoCompleteRequest` or across a call into another driver unless the design explicitly accounts for what the callee can call back into. Deadlocks of exactly this shape are a staple of filter-driver field failures, and in a security product they are availability failures of the protection itself.

### Driver signing and the load surface

The details of the boot chain, Secure Boot, and code integrity policy belong to the boot block of this file; what belongs here is the load surface as the I/O subsystem experiences it — the point where a binary becomes a driver object and its dispatch table becomes reachable.

#### Driver signature enforcement (DSE) at concept level

On 64-bit Windows, kernel-mode code must carry a valid signature to load under normal policy. The signature is verified by code integrity when the image is mapped for loading as a driver (through the service control manager's driver-service path or the PnP installation path). The practical chain for a packaged driver:

1. The vendor builds the `.sys` and signs it — historically with the vendor's own certificate cross-signed or attested, and under current policy for new drivers, through Microsoft's signing programmes (attestation signing or HLK-based submission) so that the binary carries a Microsoft-issued signature chain that policy trusts.
2. The driver package (`.sys`, `.inf`, catalog file) is installed; the catalog anchors the package's integrity.
3. At load, code integrity validates the image signature against policy. Test-signing mode and kernel-debugger-attached states alter this behaviour and are themselves policy-visible states, not silent exceptions.

DSE answers one question only: *was this binary produced and signed through an accountable chain?* It says nothing about whether the binary is safe. A signed vulnerable driver passes DSE cleanly — which is precisely the BYOVD premise — so DSE must be read as an accountability and revocation mechanism (a certificate can be distrusted; a hash can be blocklisted) rather than a quality gate.

#### HVCI interaction and driver compatibility

Hypervisor-protected Code Integrity (HVCI, exposed to users as Memory Integrity under Core Isolation) moves code integrity enforcement into the hypervisor's trust boundary: kernel pages cannot become executable unless code integrity has approved them, and writable-executable kernel memory is eliminated as a policy matter. For drivers, the interaction points a reviewer cares about:

- **Compatibility requirements tighten.** Drivers must be HVCI-compatible: no dynamically generated executable code in the kernel, no writable executable sections, correct section alignment, and no reliance on deprecated practices the hypervisor policy rejects. A driver that fails these checks does not load on an HVCI system — a compatibility failure that surfaces as "the product doesn't work with Memory Integrity on" in vendor support channels.
- **Data-only attacks remain.** HVCI (with DSE) stops unsigned *code* from executing; it does not stop a signed driver with an arbitrary-write flaw from modifying kernel *data* — tokens, callback lists, policy variables that live in writable memory. This is the technical reason the bug classes above retain severity on fully modern systems, and why mitigations such as the vulnerable-driver blocklist are layered on top rather than replaced.
- **Blocklist enforcement rides with HVCI.** As noted in the BYOVD discussion, enabling memory integrity also enables enforcement of Microsoft's vulnerable-driver blocklist, coupling the compatibility requirement to the known-bad list in one user-visible switch.

#### The rest of the load surface

A reviewer mapping how drivers arrive on a machine enumerates:

| Path | Notes |
| --- | --- |
| PnP installation from a driver package | INF-driven; the package's catalog and the device's hardware IDs govern binding |
| Service control manager driver services | `CreateService` with `SERVICE_KERNEL_DRIVER`; requires administrator / `SeLoadDriverPrivilege` |
| `NtLoadDriver` | The native path under the SCM route; the privilege check is the gate |
| Filter/load-order registration | Minifilters and network/storage filters load by group ordering during boot or on demand |
| Boot-start versus demand-start | Boot-start drivers load before most telemetry and policy tooling; their review priority is correspondingly higher |

The privilege gate deserves one line of precision: loading a driver is an administrator-equivalent act *by design intent*, and the security boundary Microsoft services is the one between administrator and kernel only in the presence of additional policy (HVCI, blocklist, Protected Process Light ecosystems). BYOVD lives in that gap between intent and policy, which is why it is discussed as a platform problem rather than a single product's bug.

### What a driver security review actually reads

This closing subsection turns the preceding material into procedure. A driver security review is a bounded, repeatable reading of specific artifacts in a specific order. The order matters: namespace and gates first, then the operation table, then the handlers, then the lifetime code.

#### Step 0: Inventory the binaries and the package

- List every `.sys` in the package, its signer, its version resource, and whether it is a WDM driver, a KMDF driver (look for the framework co-installer / WDF version binding), a minifilter, or a port-model miniport.
- Read the INF: device IDs it binds to, service names, start type, load-order group, and — critically — any security descriptor the INF installs (the `AddReg` / security sections that set device ACLs) and any registry values the driver will later trust as configuration.
- Note co-installed user-mode services and applications: they are the intended clients, and their privilege level tells you what the driver *assumed* its only caller would be. Findings are calibrated against what the driver actually *enforces*, not what it assumed.

#### Step 1: DriverEntry and initialization

Read `DriverEntry` (or the KMDF `EvtDeviceAdd` chain and driver config) for:

- Which dispatch entries are populated — the definitive IOCTL/read/write/create surface.
- Device objects created at load time versus in `AddDevice`; control device objects created in `DriverEntry` are live from the moment the driver loads, before any hardware is present.
- Global state initialization that handlers will trust (tables, lists, locks) and whether it is initialized before the device becomes visible. Publishing the symbolic link before state is ready is a race a caller can win.
- Registry values read from the driver's parameters key and treated as trusted configuration — including any that a standard user could influence through a writable key the installer created.

#### Step 2: Device creation, ACLs, and symbolic links

This is the gate audit, and it decides who can reach everything else.

Device objects are created by one of:

| API / mechanism | ACL source |
| --- | --- |
| `IoCreateDevice` | The default security descriptor for the device type — historically permissive for many types; relying on it is a finding unless justified |
| `IoCreateDeviceSecure` | An explicit SDDL string (from INF registry data under the device's class / the `SDDL` value the API reads) applied at creation |
| `WdfDeviceCreate` with `WdfDeviceInitAssignSDDLString` (KMDF) / device init SDDL APIs | The supplied SDDL string |
| INF-installed ACL | SDDL written by the package's INF sections for the device |
| PnP-assigned defaults for PDOs/FDOs | The device class and bus defaults; function drivers inherit more than they choose |

Read the SDDL itself. The questions are mechanical:

- Which principals hold `GENERIC_ALL`, `GENERIC_WRITE`, or the file rights that map to write access? Any grant to `Everyone`, `Authenticated Users`, or `BUILTIN\Users` on a device whose IOCTLs mutate state is a finding until the handler checks redeem it.
- Does the descriptor distinguish administrators from standard users at all? A device intended for an elevated service should say so in the ACL.
- Is `FILE_DEVICE_SECURE_OPEN` set in the device characteristics? Without it, the create-time check semantics for opens through namespace tricks (opening via a path with trailing components the driver does not expect) weaken; with it, the object manager applies the device's descriptor to the whole open. Control devices should set it.

Then enumerate exposure:

- Every `IoCreateSymbolicLink` call and every device interface registration (`IoRegisterDeviceInterface` / KMDF interface APIs). Record the link names; they are what a user-mode process actually opens (`\\.\Name`). A restrictive device with a second, forgotten symbolic link to the same device object has one ACL — the device's — but the *forgotten link* tells you the vendor lost track of their own surface, which predicts handler findings.
- Minifilter communication ports and their descriptors, as flagged earlier.
- Any additional named kernel objects the driver creates (sections, events, mutant objects) and their descriptors; the device is not the only openable object a driver publishes.

```c
// The secure-creation pattern a reviewer wants to see:
UNICODE_STRING deviceName = RTL_CONSTANT_STRING(L"\\Device\\VendorCtl");
UNICODE_STRING sddl = RTL_CONSTANT_STRING(
    L"D:P(A;;GA;;;SY)(A;;GA;;;BA)");  // SYSTEM and Administrators only

status = IoCreateDeviceSecure(
    DriverObject,
    sizeof(DEVICE_EXTENSION),
    &deviceName,
    FILE_DEVICE_UNKNOWN,
    FILE_DEVICE_SECURE_OPEN,
    FALSE,
    &sddl,
    NULL,
    &deviceObject);
```

An SDDL granting only SYSTEM and the built-in administrators group is the expected shape for an administrative control device. Anything broader must be earned by the handler-level checks.

#### Step 3: The dispatch table and the IOCTL table

From the populated dispatch entries, build the operation table the vendor never wrote down:

| For each entry | Record |
| --- | --- |
| `IRP_MJ_CREATE` handler | Any caller checks beyond the ACL? Per-open state created? |
| `IRP_MJ_READ` / `WRITE` handlers | Transfer method from device flags; length/offset validation; whose data is exposed |
| `IRP_MJ_DEVICE_CONTROL` handler | Full enumeration of the switch: every control code constant, its method bits, its access bits, its handler |
| PnP/power handlers | Framework-owned, or hand-written state machine (raises scrutiny) |
| Unload routine | Present? What it frees, in what order, against pended work |

For the IOCTL table specifically, reconstruct each code from its `CTL_CODE` definition in the vendor's headers (or the binary) and tabulate: function number, method, access bits, input structure, output structure. Codes defined with `METHOD_NEITHER` and codes defined with `FILE_ANY_ACCESS` sort to the top of the audit queue automatically — the intersection of the two is the first code a reviewer reads in full.

#### Step 4: Handler-by-handler audit

For each sensitive handler, in order:

1. **Authorization.** Is there an explicit caller check (privilege, SID, captured create-time identity)? Is it before parsing? Does it cover this code, or only a sibling code the developer remembered to gate?
2. **Length validation.** Are `InputBufferLength` / `OutputBufferLength` checked against the structures used, with overflow-safe arithmetic for variable-length tails?
3. **Method discipline.** Does the handler access buffers exactly as its declared method prescribes — system buffer for buffered, MDL discipline for direct, probe-and-capture for neither? Any use of `Type3InputBuffer` outside a `METHOD_NEITHER` code, or of `UserBuffer` as a kernel pointer anywhere, is a critical finding on sight.
4. **Pointer hygiene.** Does any field of a caller structure become a kernel pointer, a physical address, a register number, a port, or an index — and if so, what validation stands between the field and the use? (This is the bug-class catalogue applied line by line.)
5. **Information accounting.** Is the output structure zeroed before fields are filled? Does `Information` equal exactly the bytes the handler produced?
6. **State and concurrency.** Which locks guard the shared state this handler touches? Can two handles interleave? What happens if the same code arrives during unload or surprise removal?
7. **Completion correctness.** Exactly one completion, correct status propagation, pending marked if returned. (A security review that ignores completion correctness will miss the use-after-free that the reliability reviewer would have caught.)

#### Step 5: Lifetime, unload, and update

- **Unload path:** does the unload routine delete symbolic links before device objects, complete or cancel pended IRPs, and free per-device state after the last handler can run? An unloadable driver with a racy unload is a use-after-free with a service-control trigger.
- **Cleanup/close symmetry:** is everything allocated at create released at cleanup/close, and is access-gating state (the per-open context) invalidated at cleanup so a recycled file object cannot inherit it?
- **Update story:** how does a fixed driver replace a vulnerable one in the field, and does the old binary remain loadable from the product's own directory after update? BYOVD has repeatedly sourced its drivers from *current* product installs that shipped old signed binaries alongside new ones. A review that ends at the current binary misses the inventory question: every signed `.sys` the product has ever placed on the machine is part of the surface.

#### Review checklist (condensed)

| # | Question | Where answered |
| --- | --- | --- |
| 1 | Can a standard user open the device? | Device SDDL, INF, symbolic links |
| 2 | Which operations can that user reach? | Dispatch table, IOCTL table, access bits |
| 3 | Which operations check the caller in-handler? | Handler audit, step 4.1 |
| 4 | Any `METHOD_NEITHER` codes? How are buffers captured? | IOCTL table, handler audit |
| 5 | Any caller-supplied address, physical address, MSR, port, or PID used? | Handler audit, step 4.4 |
| 6 | Are lengths overflow-checked and outputs zeroed? | Handler audit, steps 4.2 / 4.5 |
| 7 | Is per-open state reference-disciplined across cleanup/close/cancel? | Lifetime audit |
| 8 | Framework or raw WDM? Which version? | Package inventory |
| 9 | Minifilter? Altitude, callbacks, comm-port descriptor? | Minifilter audit |
| 10 | Signer, blocklist status, and update/inventory story? | Package inventory, step 5 |

#### A note on tooling posture

Static reading is the spine of the review; tooling supports it. Driver Verifier (with I/O verification and the framework/minifilter-specific options) exercises the completion, pending, and cancellation contracts dynamically. The WDK's code-analysis rules for drivers (the former Static Driver Verifier rule set and its successors in the Windows Driver Kit analysis tooling) encode many dispatch-contract rules mechanically. Fuzzing an IOCTL surface — systematically varying codes, lengths, and structure fields against a test machine with Verifier enabled — is the standard dynamic complement for the handler audit, and it belongs on a disposable test system, never first on a machine anyone cares about. None of these replace the reading order above; they confirm what the reading predicts.

The through-line of this section is simple enough to state in one sentence: the I/O manager guarantees the *shape* of the conversation between user mode and drivers — packets, stacks, methods, completion — and guarantees almost nothing about its *safety*, which is manufactured, or not, inside each driver's dispatch routines, ACLs, and handler discipline. Every mechanism described here exists in the documentation; every bug class exists because a driver treated a documented obligation as optional.

#### How the findings compose: triage order for an unfamiliar driver

Real drivers rarely present a single clean finding; the classes compose, and triage order decides whether the review finds the load-bearing flaw first.

1. **Reachability before severity.** A critical primitive behind an administrators-only ACL and a load gate is a hardening note; a moderate primitive reachable by any local user is the headline. Establish the gate facts (Step 2) before rating any handler.
2. **Authorization gaps amplify everything.** A missing in-handler check does not merely expose its own operation; it exposes every other flaw in the same dispatch routine to unauthenticated callers. When a handler contains both an authorization gap and a memory-safety defect, report them as one composed finding with the authorization gap as the reachability condition.
3. **Information disclosure is an exploit prerequisite, not a footnote.** A handler that leaks kernel pointers (uninitialized output, over-long `Information`, MSR/register readback) removes KASLR from the cost of exploiting a second, otherwise-crude corruption flaw in the same driver. Rate the pair together.
4. **Inventory beats binary.** If the product installs three drivers and the review covers one, the review is unfinished. The weakest signed binary in the package — including legacy binaries left behind by updates — sets the effective security of the whole installation, because BYOVD sourcing does not care which binary the vendor considers current.
5. **Framework presence recalibrates, never clears.** A KMDF driver removes whole categories of state-machine and cancellation findings from expectation, and the review should spend the saved effort on the IOCTL table and ACLs, where KMDF changes nothing. A UMDF driver caps the blast radius and should be rated as such — unless its reflector-adjacent kernel component, if any, reintroduces a kernel surface.

A compact triage matrix for the first hour with an unfamiliar driver:

| Observation | Immediate inference | Next action |
| --- | --- | --- |
| Control device + permissive SDDL | Surface is open to all local users | Enumerate the full IOCTL table before reading any handler |
| Any `METHOD_NEITHER` code | Pointer-handling audit required | Read that handler completely, including called helpers |
| `FILE_ANY_ACCESS` on a state-changing code | Authorization rests entirely on the handler | Search the handler for an explicit check; absence is the finding |
| Hand-written PnP/power in WDM | State-machine defect probability is high | Check remove/surprise-remove against pended IOCTL state |
| Minifilter with a communication port | Second, parallel IOCTL surface exists | Audit the port descriptor and message handler as a dispatch routine |
| Driver is signed, old, and still installed after product updates | Standing BYOVD inventory | Check the binary against the current blocklist and the vendor's fix history |

The review is done when every row of the IOCTL table has a disposition — checked and sound, checked and found, or explicitly out of scope with a reason — and when the gate facts (ACL, links, port descriptors) are recorded alongside the handler findings they condition. Anything less is a sample, not a review.

#### References for this section

- Russinovich, Mark E., Solomon, David A., and Ionescu, Alex. *Windows Internals, Part 1 and Part 2* (7th edition, Microsoft Press) — I/O system chapters: I/O manager, IRPs, device stacks, Plug and Play and power interaction.
- Yosifovich, Pavel. *Windows Kernel Programming* (2nd edition) — driver structure, dispatch routines, IOCTL handling, and communication methods.
- Microsoft Learn, Windows drivers documentation: "Introduction to I/O Request Packets", "I/O Manager", and the WDM driver architecture documentation family.
- Microsoft Learn, WDK reference documentation: `IoCreateDeviceSecure`, `IoCreateSymbolicLink`, `IoCompleteRequest`, `IoSetCompletionRoutine`, cancel-safe queue (`IoCsq*`) reference pages.
- Microsoft Learn, "Control Codes" and "Defining I/O Control Codes" — `CTL_CODE` layout, transfer methods (`METHOD_BUFFERED`, `METHOD_IN_DIRECT`, `METHOD_OUT_DIRECT`, `METHOD_NEITHER`), and access-bit semantics.
- Microsoft Learn, "Buffer Descriptions for I/O Control Codes" and the kernel-mode driver architecture guidance on handling user-mode buffers safely.
- Microsoft Learn, Filter Manager and minifilter documentation: `FltRegisterFilter`, `FLT_REGISTRATION`, operation callbacks, altitudes and load order groups, `FltCreateCommunicationPort`.
- Microsoft Learn, KMDF documentation: framework objects, queues and request handling (`WdfDeviceCreate`, `WdfRequestRetrieveInputBuffer`), and UMDF documentation on the user-mode driver architecture.
- Microsoft Learn, "Microsoft recommended driver block rules" — the vulnerable driver blocklist documentation, its application through Windows security intelligence, and its enforcement with memory integrity (HVCI).
- Microsoft Learn, driver security guidance: "Windows driver security" / driver security checklist documentation family, including device security descriptor (SDDL) guidance and access-check recommendations for dispatch routines.
- Microsoft Learn, "MmMapIoSpace" / "MmMapIoSpaceEx" reference and the physical memory access restrictions documentation.

## Deep dive: the image loader, exception dispatch and error handling

### The user-mode loader and process initialization

The Windows image loader is split across the kernel and user mode. The kernel
(`ntoskrnl.exe`) creates the process object, the initial address space, the
Process Environment Block (PEB) and the initial thread. It maps the main
executable and `ntdll.dll`, then transfers control to user-mode code inside
`ntdll.dll`. Almost everything a developer associates with "loading" — mapping
dependent DLLs, resolving imports, processing relocations, running TLS
callbacks and calling `DllMain` — happens in user mode under the loader in
`ntdll.dll`. This split is deliberate: the kernel enforces protection and
creates the primitive objects, while the flexible, policy-heavy work of
interpreting the Portable Executable (PE) format lives in user mode where it
can evolve without changing the kernel ABI.

The entry sequence for a new process runs at a structural level as follows:

| Phase | Principal actor | Work performed |
|---|---|---|
| Process creation | Kernel (`NtCreateUserProcess`) | Process and thread objects, address space, PEB, initial stack |
| Image section mapping | Kernel memory manager | Section object for the executable, initial mapping |
| Loader bootstrap | `ntdll!LdrpInitializeProcess` | Loader state, KnownDlls, imports of the executable |
| Thread bootstrap | `ntdll!LdrpInitializeThread` / `RtlUserThreadStart` | Per-thread loader and TLS setup |
| Application start | `ntdll!RtlUserThreadStart` -> image entry point | Control reaches the CRT startup, then `main` / `WinMain` |

`LdrpInitializeProcess` is called once per process from the initial thread's
startup path. Its responsibilities include:

- Initialising the loader's internal database and the loader lock (the
  critical section serialising most loader operations for the life of the
  process).
- Creating the heap used by the loader itself and validating the executable's
  PE headers, architecture and subsystem.
- Building the initial entries in `PEB_LDR_DATA` for the executable and for
  `ntdll.dll`, which is always present before user code runs.
- Opening the `\KnownDlls` directory and preparing to map known DLLs from
  section objects rather than from files on disk (see the KnownDlls section
  below).
- Loading the API-set schema and initialising API-set redirection state.
- Walking the executable's import table and recursively loading every
  dependent DLL: mapping it, processing its relocations and imports, and
  queueing it for initialisation.
- Processing static TLS for the executable and its dependencies.
- Applying application-compatibility shims selected for the process (see the
  shim section below).
- Finally calling the initialisation routines — TLS callbacks first, then
  `DllMain(DLL_PROCESS_ATTACH)` — in initialisation order, before returning
  so that `RtlUserThreadStart` can call the image entry point.

Subsequent DLL loads after startup go through the public surface of the same
machinery:

| API | Layer | Notes |
|---|---|---|
| `LoadLibrary` / `LoadLibraryEx` | `kernel32.dll` / `kernelbase.dll` | Policy, search order and flags; forwards to the loader |
| `LdrLoadDll` | `ntdll.dll` | Core loader entry point; takes a search path and flags |
| `LdrGetProcedureAddress` | `ntdll.dll` | Resolves an export by name or ordinal from a loaded module |
| `GetProcAddress` | `kernel32.dll` / `kernelbase.dll` | User-facing wrapper over `LdrGetProcedureAddress` |
| `FreeLibrary` / `LdrUnloadDll` | `kernel32` / `ntdll` | Decrements the reference count; unmaps at zero |
| `GetModuleHandle` / `LdrGetDllHandle` | `kernel32` / `ntdll` | Lookup without incrementing the reference count |

Two properties of this design matter for security work. First, the loader
lock: while a thread holds it (during `DllMain`, TLS callbacks and most
loader calls), other threads cannot complete loader operations. Code that
blocks indefinitely, waits on another thread, or calls back into the loader
in unsafe ways from inside `DllMain` can deadlock the whole process. The
documented `DllMain` restrictions exist precisely because of the loader
lock. Second, the loader is on the path of every code-loading decision, so
it is simultaneously an attack surface (search order, imports, relocations)
and one of the best defensive telemetry points in the system (see the
telemetry discussion below).

### PEB_LDR_DATA and the three module lists

The loader maintains its per-process module database in a structure pointed
to by the PEB: `PEB.Ldr` points to a `PEB_LDR_DATA`. For every loaded image
the loader allocates an `LDR_DATA_TABLE_ENTRY` describing the module: its
base address, entry point, size of image, full and base DLL names
(`UNICODE_STRING` values), reference counts, flags describing its state
(entry processed, TLS callbacks called, and so on), and linkage fields for
several lists at once.

The same set of entries is linked into three principal lists, each ordered
differently because each answers a different question:

| List in `PEB_LDR_DATA` | Ordering key | Question it answers |
|---|---|---|
| `InLoadOrderModuleList` | Order in which modules finished loading | "What was loaded, in load sequence?" |
| `InMemoryOrderModuleList` | Position in the address space traversal used by the loader | "Enumerate modules as laid out in memory" |
| `InInitializationOrderModuleList` | Order in which `DllMain` was / will be called | "In what order did initialisation run?" |

A fourth structure, a hash table of loaded modules keyed by base DLL name,
accelerates lookup by name so that import resolution and
`LdrGetDllHandle` do not walk a list for every query. The hash table and
the lists must stay consistent; tools that observe inconsistency between
them are usually looking at a module that was manually mapped, unlinked,
or only partially loaded.

Why three orders instead of one:

- Load order reflects dependency discovery. The executable is first, then
  its imports in the order the loader processed them, recursively. It is
  the closest thing to a causal history of the load.
- Memory order exists for enumeration efficiency in address order and is
  the order many low-level walkers naturally encounter.
- Initialisation order is a topological order: a DLL's `DllMain` runs only
  after the `DllMain` routines of the DLLs it depends on. Unloading runs
  the detach notifications in reverse initialisation order. Getting this
  order wrong would let a DLL call into a dependency that has not yet
  initialised its globals, or that has already torn them down.

Who reads these lists, and why it matters:

| Reader | What it reads | Purpose |
|---|---|---|
| Debuggers (WinDbg, Visual Studio, x64dbg) | All three lists via the PEB | Module enumeration, symbol loading, breakpoint placement |
| `Toolhelp32` / `EnumProcessModules` (`psapi`) | Loader lists via the target process | User-facing module inventory |
| EDR and AV sensors | Loader lists plus load-image notifications | Detecting injected, manually mapped or unlinked modules |
| Anti-cheat and integrity checkers | Lists cross-checked against memory scans | Finding code present in memory but absent from the lists |
| Malware (offensive use) | `PEB.Ldr` walk from shellcode | Locating `kernel32.dll` base without any import |

The last row explains the lists' notoriety. Position-independent shellcode
classically walks `PEB.Ldr.InMemoryOrderModuleList` (or the load-order
list) to find the base of `kernel32.dll` or `ntdll.dll`, then parses that
image's export table to resolve `LoadLibrary` and `GetProcAddress`
equivalents. Defensive code therefore treats "a thread executing from
memory with no backing `LDR_DATA_TABLE_ENTRY`" and "an entry whose image
in memory does not match the file on disk" as high-value signals.

### Image mapping and section objects

A PE image is not read into memory with ordinary file reads. The loader
asks the memory manager to create or open a section object backed by the
file, with the image flag (`SEC_IMAGE`), and then maps views of that
section into the process. Creating an image section makes the memory
manager parse and validate the PE headers, lay out the image's sections
(`.text`, `.rdata`, `.data`, `.rsrc`, and others) at their virtual
addresses relative to the image base, and apply per-section page
protections derived from section characteristics: executable code pages
start as execute-read, read-only data as read, writable data as read-write.

Consequences of section-based mapping:

- Identical image pages can be shared between processes where protection
  allows, most importantly for system DLLs mapped from KnownDlls.
- Copy-on-write applies to writable image pages that are shared: a write
  to a global in a DLL gives the writing process a private copy while the
  section's shared view remains clean. Debuggers use the same mechanism
  when they plant an `INT 3` (`0xCC`) breakpoint byte into a shared code
  page — the patched page becomes private to the debugged process.
- The file is held open by the section. A loaded DLL's file cannot be
  deleted or replaced in place on Windows, which is why installers must
  schedule replacement on reboot for in-use system binaries, and why
  "delete the running malware binary" fails while it is mapped as an
  image.

If the preferred image base (the `ImageBase` field in the optional
header) is occupied, the loader maps the image at a different base and
must relocate it. Address Space Layout Randomization (ASLR) makes the
"different base" case the normal case for DLLs built with
`/DYNAMICBASE`: the memory manager selects a randomised base per boot
(for system images) or per process, and relocations are applied almost
every load. An image without relocation data cannot be moved; the loader
either gets its preferred base or fails the load. This is one of several
reasons executables historically shipped with stripped relocations only
when they could guarantee first claim on their base address, a guarantee
that no longer exists under ASLR.

### Relocation processing

Relocation fixes up every place in the image that assumed the preferred
base. The `.reloc` section holds a sequence of blocks; each block covers
one page and lists entries describing the type and offset of a fixup
within that page.

| Relocation type | Architecture relevance | Action |
|---|---|---|
| `IMAGE_REL_BASED_ABSOLUTE` | All | Padding; no fixup |
| `IMAGE_REL_BASED_HIGHLOW` | x86 (and general 32-bit) | Add the full base delta to a 32-bit field |
| `IMAGE_REL_BASED_DIR64` | x64, ARM64 | Add the 64-bit base delta to a 64-bit field |
| `IMAGE_REL_BASED_HIGH` / `LOW` | Legacy 16/32-bit split fields | Adjust one half of an address |

The delta is `actual base - preferred base`, signed. The loader (with
support from the memory manager during image mapping) walks the blocks
and patches each listed location. Three practical observations:

- Relocation cost is proportional to the number of absolute addresses in
  the image. Code compiled as position-independent where the platform
  allows it, and data designs that prefer offsets over pointers, reduce
  both load time and the number of pages dirtied by fixups. A dirtied
  page can no longer be shared between processes, so heavy relocation
  also increases private working set.
- On x64, most code references are RIP-relative, so `.text` usually needs
  few fixups; the bulk of `DIR64` entries point into `.data` and `.rdata`
  (vtables, global pointers, initialised function-pointer tables). A
  hand-written parser that only scans code for pointers will miss the
  real relocation surface.
- Stripped relocations plus ASLR is a load failure waiting for a base
  collision. Linkers for executables keep relocations by default; finding
  a modern DLL with no `.reloc` and no fixed-base justification is a
  build-hygiene finding worth reporting.

### Import resolution and the IAT

Static imports are declared in the import directory. Each
`IMAGE_IMPORT_DESCRIPTOR` names one dependent DLL and points to two
parallel arrays of thunks:

| Array | Common name | Content before binding | Content after loading |
|---|---|---|---|
| `FirstThunk` | Import Address Table (IAT) | Mirrors the lookup table initially | Overwritten with resolved function addresses |
| `OriginalFirstThunk` | Import Lookup Table (ILT) / hint-name table | RVAs of `IMAGE_IMPORT_BY_NAME` entries or ordinals | Unchanged; the permanent record of what was requested |

For each imported function the loader determines the target DLL (after
API-set redirection, see below), finds the DLL's export — by name using
the hint as a starting index into the export name table with a binary
search and a string compare to confirm, or directly by ordinal — and
writes the resolved address into the IAT slot. At runtime, call sites do
not call the imported function directly; they call through the IAT:

```asm
; Typical x64 call through the IAT
call    qword ptr [__imp_CreateFileW]   ; slot patched by the loader
; Typical x86 call through the IAT
call    dword ptr [__imp__CreateFileW@28]
```

Because every cross-module call funnels through a writable-then-frozen
table of pointers, the IAT is a natural interposition point:

- Import hooking: patching an IAT slot redirects all calls from that
  module to a replacement function. Debuggers, profilers, shims and
  malware all use the same trick. Its limitation is scope: it affects
  only callers who go through that module's IAT, not direct calls,
  `GetProcAddress` results cached elsewhere, or syscalls.
- Defensive validation: an IAT slot that points outside any loaded
  module, or into a private heap allocation instead of an image, is a
  strong anomaly signal.
- Page protection: after resolution, the loader can restore IAT pages to
  read-only where layout permits. A writable IAT in a fully loaded
  process is easier to patch and worth a second look during audits.

Failure modes are exact. A missing DLL yields `STATUS_DLL_NOT_FOUND`; a
missing export yields `STATUS_ENTRYPOINT_NOT_FOUND` (surfaced to callers
of `LoadLibrary` as `ERROR_PROC_NOT_FOUND`). Both abort the whole load:
Windows has no "load with holes" mode for static imports. Lazy failure
exists only for delay-load imports, which are designed for it.

### Delay-load imports

Delay-load imports move resolution from load time to first use. The
delay-import directory (`IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT`) describes
the dependent DLL and its thunks, but the loader does not load that DLL
at process start. Instead, the linker emits a helper — by default
`__delayLoadHelper2` from the delay-load helper library — and points each
delay-load IAT slot at a thunk that calls the helper.

On first call the helper:

1. Loads the target DLL with the equivalent of `LdrLoadDll` /
   `LoadLibrary` semantics.
2. Resolves the requested function with the equivalent of
   `GetProcAddress`.
3. Patches the delay-load IAT slot with the real address so subsequent
   calls go direct.
4. Tail-jumps to the resolved function so the first call completes.

If any step fails, the helper raises a structured exception with the
dedicated delay-load failure code, carrying a delay-load info structure
(`DelayLoadInfo`) that identifies the DLL and function. An application
that uses delay loading for optional features is expected to install an
SEH handler (or set a failure callback via the delay-load notification
and failure hooks, `__pfnDliNotifyHook2` / `__pfnDliFailureHook2`) and
degrade gracefully:

```cpp
__try {
    OptionalFeatureEntry();          // delay-loaded
} __except (GetExceptionCode() == VcppException(ERROR_SEVERITY_ERROR,
                                                ERROR_MOD_NOT_FOUND)
                ? EXCEPTION_EXECUTE_HANDLER
                : EXCEPTION_CONTINUE_SEARCH) {
    DisableOptionalFeature();        // feature absent: continue without it
}
```

Legitimate uses: optional plug-in DLLs, rarely used features whose
dependencies would tax every startup, and keeping a small, fast-loading
core binary. Security-relevant properties:

- The DLL search for a delay-loaded DLL happens at first-use time, in the
  process's then-current state (current directory, environment, loaded
  modules). Anything that changes search context between startup and
  first use changes what can be planted.
- Failure is an exception, not a null return. Code that delay-loads
  without a handler converts "DLL missing" into a process crash — a
  reliability bug an attacker who can remove or rename a file can turn
  into a denial of service.
- The delay-load IAT is patched lazily, so IAT-integrity checks performed
  only at startup miss later patches, both legitimate and malicious.

### Bound imports and forwarded exports

Bound imports are a historical startup optimisation. A binder tool
(pre-bind with `bind.exe`) precomputed the resolved addresses for a
specific set of dependency versions and stamped the import descriptors
with the dependencies' timestamps. If, at load time, every timestamp
still matched and every DLL landed at its expected base, the loader
could skip export lookup and trust the precomputed IAT.


Modern loaders ignore bound imports when validation fails (ASLR and
servicing invalidate the expected base and timestamps), and current
toolchains do not produce them by default.

Forwarded exports are the opposite: a living mechanism. An export entry
can name not a code RVA in its own DLL but a string of the form
`OtherDll.Function` (or `OtherDll.#ordinal`). The export directory entry
points into the section holding these strings, and the loader recognises
the forwarder by the RVA falling inside the export directory's range.

Classic examples are the forwards from `kernel32.dll` into
`kernelbase.dll` introduced when the API surface was refactored, and
forwards used to keep compatibility names alive after an implementation
moved. Resolution behaviour:

- `LdrGetProcedureAddress` follows the forwarder: it loads (or finds) the
  target DLL and resolves the named export there, following further
  forwards if necessary.
- A forwarder cycle or a forwarder to a missing DLL/function fails
  resolution with the same entry-point-not-found class of error as a
  missing direct export.
- Import resolution treats a forwarded export as a normal resolution; the
  importing module's IAT ends up pointing at the final implementation,
  not at a stub in the forwarding DLL.

For analysts, forwarders explain two common confusions: why a function
"in" `kernel32.dll` disassembles to no code there (there is none — the
export is a string), and why setting a breakpoint on the export address
reported for the forwarding DLL never hits (execution is in the target
DLL). For security reviewers, forwarders are part of the API-set and
refactoring machinery that keeps the documented surface stable while
implementations move — and a reason to resolve the *final* target when
judging which binary actually implements a sensitive function.

### KnownDlls

KnownDlls pre-create section objects for the most commonly used system
DLLs so that every process maps the same, already-validated image
sections instead of reopening the files. During boot, the session
manager (`smss.exe`) creates the `\KnownDlls` object directory in the
object manager namespace and populates it with section objects for the
DLLs listed in the `KnownDlls` registry configuration (under the
session manager's control keys), along with a parallel directory for
32-bit DLLs on 64-bit Windows (`\KnownDlls32`, backing the `SysWOW64`
set). The loader, during `LdrpInitializeProcess`, opens this directory.

When a load request names a DLL that matches a KnownDlls entry:

- The loader uses the existing section object instead of opening the
  file from the system directory.
- The mapping is faster (no file open, no header re-validation from
  disk) and the image pages are shared optimally across processes.
- Crucially, the DLL is exempt from the normal DLL search order. An
  attacker who plants a same-named DLL in the application directory
  does *not* win against a known DLL: the known section is authoritative.
  This is one of the oldest and most effective search-order defences in
  the loader.

Properties and limits worth internalising:

| Aspect | Behaviour |
|---|---|
| Scope | Per session; sections created at boot by `smss.exe` |
| Source of truth | The file in the system directory at boot time |
| Search-order effect | Known DLLs bypass directory search entirely |
| Typical members | Core system DLLs such as `kernel32.dll`, `user32.dll`, `advapi32.dll`, `ntdll.dll` equivalents for each bitness |
| Tamper resistance | Section objects in the object namespace require privilege to replace; the file on disk is additionally protected by Windows Resource Protection for system files |

The known-DLL mechanism is distinct from, and older than, API sets.
KnownDlls answer "which section do I map for this exact DLL name?";
API sets answer "which real DLL implements this contract name?" A single
import can pass through both: the contract name is redirected to a host
DLL, and that host DLL is then mapped from its KnownDlls section.

### API sets and schema redirection

API sets are a naming indirection layer introduced to let the Windows
API surface be refactored without breaking binaries. Instead of importing
`kernel32.dll` directly for everything, newer binaries import contract
names such as `api-ms-win-core-file-l1-1-0.dll`. These contract DLLs do
not exist as real files in the normal case; they are logical names that
the loader resolves to a host DLL (for example `kernelbase.dll` or
another implementation DLL) that actually exports the functions.

The mapping data lives in the API-set schema: a binary database shipped
in the system directory as `apisetschema.dll` (its data section holds
the schema) describing, for every contract name, which host DLL provides
it, and — for extensibility — per-importer overrides in some schema
versions. At process initialisation the loader maps the schema and
builds its runtime view of it.

Resolution, at concept level, proceeds as follows when the loader meets
an import naming an API-set contract:

1. The loader recognises the `api-ms-` / `ext-ms-` prefix pattern of a
   contract name.
2. It consults the schema (the internal resolution path is associated
   with `ApiSetResolveToHostProcess` in the loader's API-set support) to
   translate the contract name into a host DLL name for this process.
3. If a host is found, the load proceeds against the host DLL exactly as
   if the import had named it; exports are resolved from the host.
4. If no host is found for a contract, resolution fails in a controlled
   way rather than falling back to searching directories for a file with
   the contract name.

Design consequences:

- Refactoring freedom: an API family can move from `kernel32.dll` to
  `kernelbase.dll` or to a new DLL by changing the schema and adding
  forwarders, while old and new binaries keep working.
- A smaller, explicit contract surface: the `l1-1-0`-style versioning in
  contract names encodes which revision of the contract the binary was
  built against.
- One more indirection to follow during analysis. A static import listing
  full of `api-ms-win-*` names tells the analyst the *contract*, not the
  implementation. Determining the real code requires resolving through
  the schema for the target OS version — schemas differ between Windows
  releases, so the same binary can resolve to different hosts on
  different builds, by design.
- Redirection is a loader behaviour, not a file-system behaviour. Tools
  that scan directories for the named file will report API-set DLLs as
  "missing" forever; that finding is a tool bug, not a broken system.

### Side-by-side assemblies and activation contexts

Side-by-side (SxS) exists because directory search alone cannot satisfy
"application A needs version 1 of a shared library while application B
needs version 2". SxS gives assemblies — DLLs plus a manifest describing
identity and version — a versioned store (the component store under
`WinSxS`) and a binding step that selects the exact version an
application asked for.

Key artefacts:

| Artefact | Form | Role |
|---|---|---|
| Application manifest | Embedded in the EXE (as a resource) or an external `.manifest` file | Declares dependent assemblies, requested versions, and settings such as DPI and privilege level |
| Assembly manifest | Shipped with the assembly in the store or beside a private assembly | Declares the assembly's identity and the files it contains |
| Publisher configuration (policy) file | Installed with the assembly | Redirects a range of requested versions to a newer serviced version |
| Activation context | Runtime object created from a manifest (`CreateActCtx`) | The binding result the loader consults while the context is active |

At process start the loader and the SxS support (`sxs.dll` participates
in activation-context creation; the loader consumes contexts during DLL
loads) build the process's default activation context from the
executable's manifest. When code loads a DLL that is part of an
assembly, the loader consults the active activation context: if the
context binds that assembly name to a specific versioned path in the
store (or to a private assembly beside the application), the load is
redirected there instead of following plain directory search.

Binding order for an assembly reference is, conceptually:

1. Publisher policy redirection: does an installed policy map the
   requested version to a different (usually newer serviced) version?
2. The version selected after policy is located in the component store
   or as a private assembly.
3. If the DLL is not an SxS assembly at all, normal DLL search rules
   apply (with KnownDlls still taking precedence where applicable).

Activation contexts are also thread-scoped at runtime. `ActivateActCtx`
pushes a context for the current thread (used, for example, by the
common-controls v6 activation that gives an old application themed
controls, and by COM components hosted inside another process that must
load dependencies as if they were the component's own). A DLL loaded
while a temporary context is active binds according to that context —
which means the *same* `LoadLibrary` call can resolve differently
depending on the calling thread's active context. Debugging "it loads
the wrong version only when called from the plug-in" issues starts here.

Failure and security notes:

- A malformed or unfulfillable manifest fails activation-context
  creation; the process may fail to start with an SxS error, logged by
  the SideBySide event source. "Application failed to start because its
  side-by-side configuration is incorrect" is this class of failure.
- Private assemblies beside the application reintroduce a local planting
  surface: whoever can write to the application directory can supply
  the assembly. SxS changes *which* file is chosen; it does not remove
  the need to protect the application directory.

### DLL search order as actually implemented

DLL search order is where loader theory most often diverges from loader
reality, because the implemented order depends on *how* the load was
requested. Three variables decide the search: the API and flags used,
whether the name is a bare name or a path, and process-wide state such
as SafeDllSearchMode and the current activation context.

Absolute and relative paths first: if the caller supplies a full path,
the loader loads that path (subject to SxS and API-set redirection);
no search occurs. If the caller supplies a name containing a directory
separator but not a full path, only that directory is tried. Search
happens only for bare names.

For a bare name loaded with `LoadLibrary` (and no `LOAD_LIBRARY_SEARCH_*`
flags), the standard search order for desktop applications is:

| Step | Location |
|---|---|
| 0 | KnownDlls check and SxS / API-set redirection (these pre-empt search) |
| 1 | The directory of the executable for the process (application directory) |
| 2 | The system directory (`System32`, via `GetSystemDirectory`) |
| 3 | The 16-bit system directory (`System`) |
| 4 | The Windows directory (via `GetWindowsDirectory`) |
| 5 | The current directory |
| 6 | Directories on the `PATH` environment variable |

SafeDllSearchMode — enabled by default since the mid-2000s service-pack
era and controllable per process — is what places the current directory
at step 5 instead of step 2. With SafeDllSearchMode disabled (a legacy
setting no new code should request), the current directory moves up
immediately after the application directory, which historically made
"open a document from an untrusted folder, get its planted DLL loaded"
a reliable attack. The default has been safe for a long time; findings
today usually involve one of the exceptions below rather than the raw
default order.

The `LoadLibraryEx` flags change the contract explicitly:

| Flag | Effect on search |
|---|---|
| `LOAD_LIBRARY_SEARCH_APPLICATION_DIR` | Search only the application's directory (plus system directory for system DLLs per the flag family semantics) |
| `LOAD_LIBRARY_SEARCH_SYSTEM32` | Search only the system directory |
| `LOAD_LIBRARY_SEARCH_USER_DIRS` | Search directories added with `AddDllDirectory` |
| `LOAD_LIBRARY_SEARCH_DEFAULT_DIRS` | Application directory + user directories + system directory |
| `LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR` | Search the directory of the DLL doing the loading |
| `LOAD_WITH_ALTERED_SEARCH_PATH` | Legacy: start search from the directory of the specified file path |
| `LOAD_LIBRARY_AS_DATAFILE` / `LOAD_LIBRARY_AS_IMAGE_RESOURCE` | Map as data/resource; no code execution, no `DllMain`, different resolution rules |

When any `LOAD_LIBRARY_SEARCH_*` flag is used, the standard order and
`PATH` are *replaced*, not extended: the search covers exactly the named
directory sets. `SetDefaultDllDirectories` sets the process-wide default
to the same model (and is the recommended hardening call: a process that
calls `SetDefaultDllDirectories(LOAD_LIBRARY_SEARCH_SYSTEM32 |
LOAD_LIBRARY_SEARCH_USER_DIRS)` and manages `AddDllDirectory` entries
has removed both the current directory and `PATH` from its attack
surface). `SetDllDirectory` and the current directory only affect the
legacy standard search; they are ignored once the flag-based model is in
force for a load.

Exceptions and traps that survive hardening:

- Static imports are resolved at process start with the standard search
  for the executable's dependencies; a process cannot call
  `SetDefaultDllDirectories` before its own imports are loaded. The
  mitigations for import-time planting are KnownDlls, API sets, SxS
  binding, and installing into protected directories.
- Implicitly loaded dependencies of a DLL are searched relative to the
  loading context, not necessarily the executable's directory; the
  `DLL_LOAD_DIR` concept exists to make "load my sibling" explicit.
- Extension DLL mechanisms that take a bare name from configuration or
  the registry (plug-in lists, codec and driver-adjacent user-mode
  lists) inherit whatever search the host process uses. Auditing a
  host's search configuration is part of auditing every plug-in it
  loads.
- A name that is already loaded wins immediately: if a module with the
  same base name is in the loader lists, `LoadLibrary` returns it
  without searching at all. Pre-loading a legitimate module early is
  therefore a real (if blunt) anti-planting technique, and conversely
  an attacker who gets any same-named module loaded first has already
  won the search.

### Thread-local storage and TLS callbacks

Thread Local Storage gives each thread its own instance of declared
variables. Windows implements it in two cooperating parts: static TLS
declared in the image (the `.tls` section) and dynamic TLS allocated at
runtime with `TlsAlloc` / `TlsSetValue` / `TlsGetValue` / `TlsFree`,
backed by slots in the Thread Environment Block (TEB). Static TLS is
the loader's concern; dynamic TLS slots beyond the initial inline array
live in an expansion block the loader/runtime manages.

The `.tls` section (the TLS directory in the PE) contains:

- The range of the raw initialised data that templates each thread's
  copy (start/end addresses) plus the size of the zero-filled tail.
- The address of the thread's index variable: the loader assigns each
  module using static TLS an index, stored through this pointer, and
  generated code reads it to locate its variables for the current
  thread (on x64, via the thread's TLS array reached from the TEB's
  thread-local storage pointer, combined with the module index).
- The address of the array of TLS callbacks, terminated by a null entry.

For every new thread, the loader allocates a block, copies the template,
zero-fills the tail, and publishes it in the thread's TLS array at the
module's index. Processes using static TLS in many DLLs, or creating
threads from code paths that bypass the normal thread-start wrapper,
hit the classic edge cases: a DLL loaded later with `LoadLibrary` must
have its static TLS set up for existing threads as well as new ones,
and threads created by raw `NtCreateThread` without the loader-aware
startup can observe uninitialised TLS. The CRT's thread-start wrappers
exist in part to keep this machinery consistent.

TLS callbacks are the security-relevant part. The array lists function
pointers with the signature of a TLS callback (`PIMAGE_TLS_CALLBACK`:
called with the module handle, a reason — process/thread attach or
detach — and a reserved context). The loader calls them:

- For process attach, before the image entry point runs and before
  `DllMain` of any DLL in the process. Executable TLS callbacks run
  during loader initialisation, ahead of all application code.
- For thread attach/detach, around thread start and exit, again
  independent of `DllMain`.

Why this ordering exists: the callbacks were designed for language
runtimes to initialise per-thread state for statics before any user code
could touch them. Why defenders care:

- Early execution: TLS callbacks in the main executable run before the
  entry point that most analysis starts from. A sample that "does
  nothing at `main`" may have already run its payload, its anti-debug
  checks, or its decryption in a TLS callback.
- Debugger behaviour: a debugger that breaks "at the entry point" or
  "at process start" after loader initialisation has already missed
  TLS callback execution. Correct triage sets the break to the
  earliest loader stage or breaks on the callback addresses taken from
  the TLS directory. Conversely, debuggers that stop at the initial
  loader breakpoint do observe the process before callbacks run —
  knowing which stop you are looking at changes the conclusions.
- Stealth asymmetry: many quick PE scanners historically ignored the
  TLS directory entirely. Any serious triage checklist now includes:
  does the image have a `.tls` section, is the callback array
  non-empty, and where do the callbacks point (they must point inside
  the image; a callback pointing outside the image or into a section
  with mismatched characteristics is an anomaly)?

Legitimate uses are common — C++ thread-local object construction,
runtime initialisation in several language toolchains, and some
protectors use TLS callbacks benignly — so presence alone is not a
verdict. The finding is "execution happens here, earlier than you
thought"; the verdict comes from what the callback does.

### Loader snaps, shims, and the loader as a telemetry point

Loader snaps are the loader's built-in diagnostic trace. Setting the
`ShowSnaps` flag in a process's global flags (`gflags.exe` can set it
per image or system-wide; the flag lives in the image's registry
configuration under Image File Execution Options or the session
manager's global flag value) makes the loader emit its internal
decisions — modules considered, search steps, resolutions, failures —
through the debug output channel (`OutputDebugString` path), visible
in DebugView or a debugger. Snaps exist for exactly the questions this
section covers: which DLL was chosen, from where, after which
redirection, and why a load failed. They are verbose and slow the
loader measurably, so they are a diagnostic tool, not a production
setting; finding snaps enabled on a production image without a change
record is itself worth a question.

The shim engine is the loader's other hidden collaborator. Application
compatibility shims — small fixes that lie to, patch, or redirect an
application that depends on old buggy behaviour — are selected from the
system's shim database (`sysmain.sdb` and custom databases) by the
appcompat infrastructure. The loader participates directly: during
initialisation it loads the shim engine (`shimeng.dll`, with
`apphelp.dll` providing the database APIs) into processes that have
shims assigned, and the engine applies its fixes, which include
redirecting file and registry operations, lying about version
(`GetVersion` shims), and intercepting imports.

Security relevance of shims runs both ways:

- Shims are code injected into a process by configuration. A custom
  `.sdb` installed by an attacker (installation requires privilege)
  was a documented persistence and execution technique; the shim
  database files and their registry registrations belong on the
  audit list for privileged-change review.
- Shimmed behaviour explains otherwise impossible observations: an
  application that reports a different Windows version, writes to a
  redirected path, or loads a compatibility DLL has not necessarily
  been tampered with — check its assigned shims before concluding.
- Image File Execution Options (IFEO) sits adjacent to this machinery:
  values under an image's IFEO key (debugger redirection, global
  flags) are honoured at process creation. The same key family that
  enables snaps can redirect execution, which is why IFEO changes are
  a monitored persistence indicator.

Finally, the loader as telemetry. Because every legitimate image load
funnels through the kernel's image-section creation and the user-mode
loader, defenders get multiple correlated vantage points:

| Source | What it proves |
|---|---|
| Kernel load-image notify (`PsSetLoadImageNotifyRoutine`) | An image section was mapped into a process, with path and base |
| ETW loader / image-load events | Load timing, caller context, per-process history |
| Loader lists in the PEB | The process's own accounting of loaded modules |
| Sysmon-style image-load events (user-mode collection over kernel data) | Searchable fleet-wide load history |

The defensive pattern is correlation: an image-load notification with
no corresponding loader-list entry suggests manual mapping or
unlinking; a loader entry whose file has been deleted suggests a
section kept alive after unlink of the directory entry; code executing
from a region with no image notification at all suggests allocation-
based injection (`VirtualAlloc` + copy) rather than image loading.
Offensively, every one of these has a known evasion, which is why the
loader is described as a telemetry *point* — a place where truth is
cheap to collect — not as a guarantee.

### Structured exception handling on x86

Structured Exception Handling (SEH) is the OS-level mechanism beneath
`__try` / `__except` / `__finally`. The compiler and the runtime build
on it; the kernel and `ntdll.dll` dispatch through it. The x86 and x64
implementations are fundamentally different, and confusing them is a
common source of wrong analysis. This section covers x86 first, where
handling is chain-based.

On 32-bit Windows, every thread maintains a linked list of exception
registration records in its stack. The head of the chain is stored at
`FS:[0]`: the FS segment base points at the thread's TEB (in user mode
on x86), and the first field of the TEB's NT_TIB is
`ExceptionList`. Each node is an `_EXCEPTION_REGISTRATION_RECORD`:

| Field (conceptual) | Purpose |
|---|---|
| `Next` | Pointer to the previous (outer) registration record |
| `Handler` | Pointer to the handler function for this scope |

The compiler emits code at function entry (the classic prologue built
around `__SEH_prolog` in older code, or inline equivalents) that builds
a record on the stack, points it at the previous head, and installs it
at `FS:[0]`; at exit it restores the previous head. Nested `__try`
blocks form a stack of records in strict LIFO order, innermost first —
the chain literally mirrors the dynamic nesting of protected scopes.

When an exception occurs (a fault such as an access violation, or an
explicit `RaiseException`), the kernel delivers it to user mode and
`ntdll!KiUserExceptionDispatcher` calls
`ntdll!RtlDispatchException` with an `EXCEPTION_RECORD` (exception
code, flags, faulting address, parameters) and the thread context.
The dispatcher walks the chain:

1. Starting from `FS:[0]`, it calls each record's handler with the
   exception record, the registration record (establisher frame), the
   context, and a dispatcher context.
2. The handler is typically compiler-generated support
   (`__except_handler3` / `__except_handler4` family for MSVC code)
   which evaluates the `__except` filter expression and consults the
   function's scope table to decide the disposition.
3. The handler returns an `EXCEPTION_DISPOSITION`. If it returns
   `EXCEPTION_CONTINUE_SEARCH`, the walk proceeds to the next (outer)
   record. If the filter chose `EXCEPTION_EXECUTE_HANDLER`, the
   handler returns `EXCEPTION_CONTINUE_EXECUTION` in a special sense:
   the dispatcher then performs a second pass, calling handlers again
   in unwind mode so that `__finally` blocks and C++ destructors for
   the frames being abandoned run, via `RtlUnwind`, and finally
   transfers control to the `__except` block with the stack restored
   to the protected scope's frame.
4. If the walk reaches the end of the chain with no handler accepting,
   the exception is unhandled (see the WER section below).

Two passes — search, then unwind — are the core invariant of all
Windows exception handling, on both architectures. Filters run in the
first pass with the faulting state fully intact and the stack
unmodified; cleanup runs in the second pass as frames are torn down in
order. A filter must therefore be written as if the protected code may
have stopped at *any* instruction with *any* partial state, because
that is exactly the guarantee it gets.

`__finally` blocks are handlers that always take the unwind path: they
run during the second pass whether the exception is handled locally,
handled by an outer scope, or not handled at all, and also on normal
flow through the `__try` (via a local unwind). This is why SEH cleanup
is reliable for releasing locks and handles in C code that predates
RAII — and why a `__finally` that itself faults, or code that uses
`__leave` incorrectly, produces confusing nested-exception traces.

### Safe SEH and SEHOP

The x86 chain design stores handler pointers on the writable stack,
derived from thread state an attacker may control. If an attacker
overflows a stack buffer far enough, they can overwrite a registration
record's `Handler` field; when any exception then occurs — and the
overflow itself often causes one — the dispatcher calls the attacker's
chosen address. This "SEH overwrite" was a reliable exploitation
primitive for years because the chain gives control of a call target
from a single contiguous overflow.

Mitigations arrived in layers:

| Mitigation | Mechanism | Limit |
|---|---|---|
| `/SAFESEH` (SafeSEH) | Linker builds a table of all legitimate handler addresses in the image's load-config data (`.sxdata`); the dispatcher validates a handler against the table of the image containing the record before calling it | Protects only images linked with the option; a record pointing into a non-SafeSEH module historically weakened the check |
| SEHOP (SEH Overwrite Protection) | The chain must terminate in a known final record pointing at the system's default handler; the dispatcher walks to the end and verifies the chain's integrity before dispatching | Must be enabled (system-wide setting, on by default in later Windows versions for most processes); a forged chain that also forges a valid tail can in principle pass, raising the bar rather than ending the class |
| Stack cookies (`/GS`) | A canary checked at function return detects many overflows before the record is used | Detects corruption at return time, not at exception time; does not itself validate the chain |
| DEP + ASLR (context) | Make the forged handler target hard to place and hard to find | Complementary, not specific to SEH |

SEHOP's mechanism deserves precision: it does not validate each
handler. It validates that the chain is *well-formed and complete* —
that walking `Next` pointers reaches the final system record within
the stack bounds. An overflow that replaces one record's handler but
leaves the rest of the chain dangling fails validation and the
dispatcher does not call the forged handler. An attacker must
therefore forge a complete chain, on a stack whose exact contents they
may not fully control, which removed the easy version of the primitive.

For auditors, the practical checks on x86 binaries remain: is
`/SAFESEH` present in the load config, is the binary's exception
surface built from `__except` filters that execute attacker-influenced
code (see the interop section), and does the process run with SEHOP
enabled? On x64, the entire chain problem disappears for a structural
reason explained next — which is one of the strongest architectural
arguments in the 64-bit migration.

### Exception handling on x64: table-based unwinding

64-bit Windows (x64, and ARM64 by the same design) abolished the
runtime registration chain. There is no `FS:[0]` list to walk and no
handler pointer stored on the stack. Instead, every function that can
be involved in unwinding describes itself statically in the image:

| Image artefact | Content |
|---|---|
| `.pdata` section | An array of `RUNTIME_FUNCTION` entries: begin address, end address, and unwind-info address for each function (or function fragment) |
| `.xdata` section | The `UNWIND_INFO` blobs referenced by `.pdata`: version and flags, size of prologue, count of unwind codes, optional frame register, and — depending on flags — the exception handler RVA and its language-specific data |
| Unwind codes | A compact bytecode describing the prologue's stack effects (`UWOP_PUSH_NONVOL`, `UWOP_ALLOC_LARGE` / `UWOP_ALLOC_SMALL`, `UWOP_SET_FPREG`, `UWOP_SAVE_NONVOL`, and others) so the unwinder can reverse them for any instruction pointer inside the function |

Because the data is static and in the image, unwinding a frame is a
pure function of the instruction pointer and the register context:
`RtlLookupFunctionEntry` finds the `RUNTIME_FUNCTION` for an address,
and `RtlVirtualUnwind` interprets the unwind codes to compute the
caller's stack pointer and restore non-volatile registers, stepping the
context back one frame. Repeat per frame and you can walk — or unwind
— any stack without executing a single instruction of the target code
and without trusting any pointer stored on the stack itself.

Dispatch on x64 keeps the two-pass structure but changes the search:

1. `RtlDispatchException` walks the stack virtually. For each frame
   whose `UNWIND_INFO` flags indicate an exception handler
   (`UNW_FLAG_EHANDLER`) or unwind handler (`UNW_FLAG_UHANDLER`), it
   calls the frame's language-specific handler — a single routine per
   image family, such as `__C_specific_handler` for C code compiled by
   MSVC or the C++ handler discussed below — passing the exception
   record and the frame's establisher.
2. The language-specific handler consults its own per-function data
   (for C SEH, the scope table in the handler's language data) to find
   a matching `__try`, evaluate the filter, and return a disposition,
   exactly as on x86 but with tables instead of a chain.
3. If a handler accepts, the unwind pass runs: frames between the
   fault and the handler are unwound with `RtlVirtualUnwind`, their
   unwind handlers and `__finally` blocks run, non-volatile state is
   restored, and execution resumes in the handling scope.

Dynamically generated code has no `.pdata` in an image, so the OS
provides `RtlAddFunctionTable` (and `RtlInstallFunctionTableCallback`
for lazily materialised tables) to register a `RUNTIME_FUNCTION` array
for a JIT-compiled or otherwise dynamic code range. JIT engines and
runtimes must call it: without a function table, an exception through
JIT code cannot be dispatched or unwound correctly, and stack walks
truncate at the dynamic range. Deregistration uses
`RtlDeleteFunctionTable`. Security tooling uses the inverse signal:
code executing from a range with a registered function table that
claims to be a JIT, but whose backing allocation and history do not
match any JIT in the process, deserves scrutiny.

The security delta versus x86 is the point of the design:

- No handler pointers on the stack: the classic SEH overwrite has no
  target. Corrupting a stack frame corrupts data and a return address
  (addressed by other mitigations such as stack cookies, shadow
  stacks, and CFG), not the dispatch machinery itself.
- Unwind data integrity becomes the new trust root. The tables live in
  read-only image sections; corrupting them requires a write primitive
  against protected pages, not a linear overflow. Tooling that parses
  `.pdata` must still validate ranges — a malformed third-party image
  or a hand-crafted function table can send naive unwinders into
  loops or out-of-bounds reads, which is why robust walkers bound
  every step.
- Leaf functions (no stack frame, no non-volatile use) need no
  `.pdata` entry; an address with no function entry is treated as a
  leaf and unwound by a single return-address pop. Analysis tools that
  demand an entry for every address will misreport leaf frames.

### Vectored exception handling

Vectored Exception Handling (VEH) adds a process-wide, first-in-line
handler list in front of the frame-based machinery. A component calls
`AddVectoredExceptionHandler(FirstHandler, Handler)` to register a
callback; `RemoveVectoredExceptionHandler` unregisters it. Handlers
receive a pointer to an `EXCEPTION_POINTERS`-style structure
(`_EXCEPTION_POINTERS` wrapped in the VEH parameter block: exception
record plus context record) and return `EXCEPTION_CONTINUE_EXECUTION`
or `EXCEPTION_CONTINUE_SEARCH`.

Ordering and placement are the whole semantics:

| Property | Behaviour |
|---|---|
| Position in dispatch | Called before frame-based SEH dispatch (after the debugger's first-chance notification, see below) |
| Order among VEH handlers | Handlers registered with `FirstHandler != 0` go at the head of the list; others append at the tail; within each group, most-recent-first for head insertions and registration order for tail appends |
| Continue execution | The thread resumes at the (possibly handler-modified) context; used for emulation, lazy commit, and breakpoint-style tricks |
| Continue search | Dispatch proceeds to the next VEH handler, then to frame-based SEH |
| Scope | Process-wide, all threads; the handler runs on the faulting thread |

Vectored Continue Handlers (VCH), registered with
`AddVectoredContinueHandler`, are the mirror image: they run *after*
frame-based dispatch has failed to find a handler, before the
unhandled-exception path. Fewer components use VCH; debuggers and
runtimes use it as a last observation point.

Legitimate VEH users include runtimes that map OS exceptions onto
language exceptions, garbage-collector write barriers implemented
with page faults, debuggers and profilers, and compatibility layers.
Because a VEH handler can modify the context and resume execution, it
is also a powerful introspection and evasion hook: an early-registered
handler can observe every first-chance exception in the process —
including the `STATUS_BREAKPOINT` and single-step exceptions
debuggers rely on — and can swallow or alter them. During incident
analysis, enumerating registered vectored handlers in a suspect
process (via debugger inspection of the loader/runtime lists in
`ntdll`) is a standard step; an unknown handler at the head of the
list is a finding until explained.

Rules for writing VEH handlers safely:

- They run in the faulting thread's context with the process in an
  unknown state; they must be minimal, must not take locks the fault
  may already hold (the loader lock above all), and must not call
  complex runtime facilities.
- Returning `EXCEPTION_CONTINUE_EXECUTION` after a fault the handler
  did not actually fix creates an infinite fault loop: the same
  instruction faults again, the handler runs again. Handlers that
  resume must either repair the cause (commit the page, fix the
  pointer) or adjust the context's instruction pointer.
- Registration order is a covert dependency. Two components that each
  assume they are "the" first handler will fight; libraries should
  register non-first and handle only the exception codes they own,
  passing everything else on with `EXCEPTION_CONTINUE_SEARCH`.

### First-chance, second-chance, and KiUserExceptionDispatcher

A debugger sees most exceptions twice, and the vocabulary matters:

- First chance: when an exception occurs, if a debugger is attached,
  the kernel stops the process and notifies the debugger *before* any
  in-process dispatch (before VEH and SEH). The debugger may handle
  it (rare, except for breakpoints it owns) or pass it back.
- In-process dispatch: VEH, then frame-based SEH, then VCH, then the
  unhandled filter — as described in this section.
- Second chance: if nothing in the process handled the exception, and
  a debugger is attached, the kernel notifies the debugger again.
  This is the debugger's last opportunity; if it also passes, the
  process is terminated. An exception that reaches second chance in a
  debugging session is by definition unhandled in the process.

`KiUserExceptionDispatcher` in `ntdll.dll` is the user-mode landing
pad for exceptions the kernel delivers to a thread (hardware faults,
`NtRaiseException` results). It receives the exception record and
context on the thread's stack, invokes `RtlDispatchException`, and if
dispatch finds a handler, control never returns here — the unwind
transfers execution away. If dispatch returns (nobody handled it),
`KiUserExceptionDispatcher` proceeds to the unhandled path
(`RtlUnhandledExceptionFilter` / `UnhandledExceptionFilter` and WER,
below). Software exceptions raised by `RaiseException` in-process
enter the same dispatch logic directly in user mode without a kernel
round trip, but the handler-visible semantics are identical — one
reason `RaiseException`-based control flow and hardware faults can
share handlers.

Exception codes follow a layout defined by the OS: severity in the top
bits, a customer flag, and a facility/code portion.
`NTSTATUS`-style codes and Win32-mapped codes both appear in
`EXCEPTION_RECORD.ExceptionCode`. Filters that compare only the low
16 bits, or that treat every code alike, mishandle real cases —
access violations (`STATUS_ACCESS_VIOLATION`, `0xC0000005`) carry two
parameters (read/write/execute kind and the target address) that a
competent filter inspects via `ExceptionInformation` before deciding
it can handle the fault.

### C++ exceptions on Windows

C++ exceptions ride on top of SEH on Windows rather than beside it.
Throwing is implemented by the runtime calling `_CxxThrowException`
(from the MSVC runtime; the ABI is shared across MSVC-compatible
toolchains), which packages the thrown object and its type information
into a runtime-defined exception and raises it as a structured
exception with the well-known C++ exception code
(`0xE06D7363`, whose low bytes spell "msc" — a signature analysts
recognise instantly in dumps) via `RaiseException`. Dispatch then
proceeds through the normal SEH machinery; what differs is the
language-specific handler and the data it consults.

The two historical models:

| Model | Where used | Mechanism in brief |
|---|---|---|
| EH3 | 32-bit x86 MSVC (legacy) | Frame-based: registration records on the stack in the x86 SEH style, with per-function scope tables, try maps and unwind maps interpreted by the C++ handler (`__CxxFrameHandler3`) |
| EH4 | x64 (and modern x86) | Table-based: no stack registration; the `.pdata` / `.xdata` handler is `__CxxFrameHandler4` (or its predecessors), and the per-function data describes catch blocks, types, and unwind actions as offsets relative to the frame, interpreted during the same two-pass dispatch |

In both models, catch matching is data-driven: the handler walks the
throwing function's try map, compares the thrown type's
`ThrowInfo` / catchable-type array against each catch clause's
expected type (including base-class relationships and const
conversions the standard permits), and selects the first matching
clause in source order. Destructors for fully constructed locals run
during the unwind pass, driven by the unwind map / funclet layout:
the compiler splits catch blocks and cleanup code into *funclets* —
separately addressed code fragments that run with the parent frame's
state during dispatch and unwind, then return control to the runtime.

What the compiler emits, in checklist form for reverse engineers:

- A call to `_CxxThrowException` with a pointer to the thrown object
  and a pointer to its `_ThrowInfo`.
- Exception parameters in the raised `EXCEPTION_RECORD`: a magic
  number, the object pointer, the throw-info pointer, and (on x64)
  the image base used to relativise the throw-info's RVAs.
- Per-function handler data reachable from `UNWIND_INFO`'s
  language-specific data: try map, catch map, unwind map (EH3 style)
  or the compressed EH4 equivalents.
- Funclets for each catch clause and each destructor cleanup, entered
  only via the runtime, never by fall-through.

Interoperability rules that follow from the shared substrate:

- A C++ `catch (...)` catches C++ exceptions; whether it also catches
  structured exceptions depends on the compiler option:
  `/EHsc` assumes `extern "C"` functions do not throw C++ exceptions
  and does *not* translate SEH into C++ catches, while `/EHa` treats
  structured exceptions as catchable (an access violation can land in
  `catch (...)`). Code compiled with different `/EH` models linked
  together can disagree about what a given `catch` does — a real
  source of "the handler works in one build configuration only" bugs.
- Throwing across a DLL boundary requires the same runtime (or a
  carefully shared one) on both sides: the type information and the
  thrown object are interpreted by the handler in the catching module,
  and mixing runtimes can make a thrown exception unmatchable, which
  converts it into an unhandled exception and `std::terminate`.
- `std::terminate` is called for exceptions escaping a `noexcept`
  function and for throw-during-unwind (a destructor that throws while
  an exception is already in flight). On Windows this surfaces through
  the runtime's terminate handling into the unhandled-exception path —
  the dump will show a C++ exception in flight, not the original bug,
  unless the analyst recovers the first exception from the record.

### Unhandled exceptions and Windows Error Reporting

When dispatch exhausts every in-process option — no VEH handler
resumed, no SEH scope accepted, no VCH intervened — the thread reaches
the unhandled-exception path:

1. The top-level filter runs: the filter installed with
   `SetUnhandledExceptionFilter` (process-wide, one filter; installing
   returns the previous one) is invoked through
   `UnhandledExceptionFilter` in `kernelbase.dll`, reached from
   `RtlUnhandledExceptionFilter`. The filter receives
   `EXCEPTION_POINTERS` and returns `EXCEPTION_EXECUTE_HANDLER` (the
   runtime should terminate the process after reporting),
   `EXCEPTION_CONTINUE_EXECUTION` (resume — almost always wrong unless
   the filter genuinely fixed the fault), or
   `EXCEPTION_CONTINUE_SEARCH` (fall through to the default).
2. The default path hands the failure to Windows Error Reporting
   (WER). The faulting process is frozen in a controlled way while a
   separate WER process (`WerFault.exe`) collects the report: exception
   record, context, loaded-module list, and — per the system's WER
   settings and the application's registrations — a minidump of the
   process. Applications can customise this with the `WerRegister*`
   family (for example registering a file or memory block to include,
   or `WerRegisterRuntimeExceptionModule` to plug in a runtime-specific
   reporter).
3. The process is terminated with the exception code as its exit
   status. A post-mortem debugger, if one is registered for the system
   (the AeDebug configuration: a debugger command line and an auto
   flag), can be launched by WER instead of, or alongside, the report
   flow, attaching to the dying process image to capture the state
   interactively or produce a dump.

Mechanism-level points that matter in practice:

- The unhandled filter is a single global hook, so it is contested:
  runtimes, crash reporters and frameworks all want it. Well-behaved
  installers chain to the previous filter. A filter that returns
  `EXCEPTION_EXECUTE_HANDLER` without reporting, or that swallows the
  exception to "keep the app alive", destroys the evidence trail and
  usually leaves the process in a corrupt state — crash-suppression
  filters are a reliability anti-pattern and an audit finding.
- In-process crash reporters that generate dumps themselves typically
  use `MiniDumpWriteDump` from `dbghelp.dll` inside the filter or a
  VEH handler. They must do so with minimal allocation and locking:
  the process just faulted, its heap may be the thing that is corrupt.
  Robust reporters pre-open files and pre-load `dbghelp.dll` at
  startup for exactly this reason.
- Just-in-time debugging and the "attach to process" flow reuse the
  same handoff: the AeDebug debugger is started with the process ID
  and an event handle; it attaches with `DebugActiveProcess`, signals
  the event when ready, and the faulting thread resumes into the
  debugger's second-chance handling. When JIT debugging appears
  "broken", the fault is usually in this registration or in WER
  settings that bypass it, not in the debugger.

### Interop mistakes and security consequences

The loader and exception systems meet the rest of the program at
boundaries, and the recurring security bugs live on those boundaries.

Exception-based information leaks:

- A filter or catch block that logs the exception record, the faulting
  address, or register context into a user-visible error, a network
  response, or a shared log discloses address-space layout. One leaked
  module base defeats ASLR for that module for the life of the
  process; a leaked stack or heap pointer narrows brute force for
  others. Error paths must be reviewed with the same disclosure rules
  as success paths — they are usually reviewed less.

Handler overwrites and dispatch corruption (x86):

- Covered in the SEHOP discussion: any stack overflow reaching a
  registration record is a control-flow primitive on x86 if the chain
  validates. The x64 table-based design removes the target, which is
  why "just move to 64-bit" was genuine mitigation advice and not
  merely a capacity upgrade.
- The same class survives wherever code stores handler-like pointers
  in writable memory and trusts them during error paths: custom
  dispatcher tables, `atexit`-style callback arrays, and C++ vtable
  pointers in objects adjacent to overflowable buffers. Error paths
  execute with the process already damaged; every pointer they trust
  must be treated as suspect.

Filter-expression execution contexts:

- An `__except` filter is arbitrary code that runs during the first
  dispatch pass, on the faulting thread, with the faulting state
  intact and the loader lock possibly held (if the fault happened
  inside a loader call). Filters that call complex APIs, allocate
  freely, load DLLs, or wait on other threads can deadlock or recurse
  into a second fault inside dispatch. The documented safe pattern is
  a filter that only inspects the exception record and returns a
  disposition — ideally factored as a small function over the code
  and parameters, with all real work done in the handler block.
- A filter with side effects runs even when the exception is *not*
  ultimately handled by its scope (the filter is evaluated to make
  the decision). State mutated by a filter for an exception that an
  outer scope ends up handling is a classic source of double-free and
  use-after-recovery bugs.
- `GetExceptionInformation()` is valid only inside a filter
  expression (and in the restricted form inside the handler via the
  recorded pointers pattern); using it elsewhere yields undefined
  values. `GetExceptionCode()` is valid in both filter and handler.
  Mixing these up produces handlers that make decisions on garbage —
  which, under attacker-controlled fault conditions, means decisions
  on attacker-influenced garbage.

SEH / C++ interop mistakes:

- Compiling a translation unit with `/EHsc` and expecting
  `catch (...)` to catch an access violation: it will not; the SEH
  exception propagates past the C++ frames (running destructors per
  the model) to an outer SEH handler or the unhandled path. The
  inverse — `/EHa` code that catches a hardware fault and continues
  as if a recoverable error occurred — is worse: the "recovered"
  operation resumes with corrupt state.
- Letting a C++ exception propagate through a C callback boundary (a
  window procedure, a thread procedure, a `qsort` comparator, a DLL
  entry point) whose caller has no C++ handler data: the exception
  reaches frames with no matching catch and typically terminates the
  process. The rule "no exceptions escape a callback or module
  boundary" exists because the substrate is shared but the metadata
  is not.
- Throwing from a destructor during stack unwinding calls
  `std::terminate` — converting a handled error into a process exit
  in the middle of cleanup, with locks and files in whatever state
  the partial unwind left them.

Loader-side mistakes that complete the picture:

- Calling `LoadLibrary` with a caller-controlled bare name, or from a
  directory the caller can write to, re-opens the search-order class
  that KnownDlls, API sets and `LOAD_LIBRARY_SEARCH_*` flags exist to
  close. The fix is always one of: absolute path, flag-restricted
  search, or `SetDefaultDllDirectories` plus `AddDllDirectory` for a
  vetted directory.
- Doing real work in `DllMain` — waiting on threads, loading other
  DLLs outside the dependency graph, calling APIs that themselves
  load DLLs — deadlocks on the loader lock or initialises against
  half-built state. `DllMain` should record state and defer work to
  an explicitly initialised entry point.
- Assuming a delay-loaded DLL's absence is impossible because it
  shipped with the application: delay-load failure is an exception at
  first use, in whatever context the process is then in, and must be
  handled there or not delay-loaded at all.

The common thread across all of these: the loader and the exception
dispatcher are the two pieces of machinery that run when nothing else
can be trusted — before `main`, and after a fault. Code that treats
either as an ordinary subroutine, with ordinary assumptions about
state, locking and input validity, produces the bugs that only appear
in production, under attack, or both.

#### References for this section

- Russinovich, M., Solomon, D., Ionescu, A. — *Windows Internals*
  (Microsoft Press), process/thread and image-loader material across
  editions: process creation, PEB and loader data structures, section
  objects, and the exception-dispatch chapters.
- Microsoft Learn — Dynamic-Link Library Search Order; Dynamic-Link
  Library Security; `LoadLibraryEx`, `SetDefaultDllDirectories`,
  `AddDllDirectory` reference pages (Windows App Development /
  Win32 API documentation families).
- Microsoft Learn — Structured Exception Handling (Win32):
  `__try` / `__except` / `__finally`, exception filters,
  `EXCEPTION_RECORD`, `SetUnhandledExceptionFilter`, and the
  termination-handler documentation family.
- Microsoft Learn — Exceptions and error handling (x64): `.pdata`,
  `RUNTIME_FUNCTION`, `UNWIND_INFO`, `RtlVirtualUnwind`, and the x64
  exception-handling and unwind documentation family.
- Microsoft Learn — Vectored exception handling:
  `AddVectoredExceptionHandler`, `AddVectoredContinueHandler`
  reference pages; Windows Error Reporting and `WerRegister*`
  documentation family; Just-In-Time debugging (AeDebug)
  documentation.
- Pietrek, M. — loader and PE-format writing in *Microsoft Systems
  Journal* / MSDN Magazine ("An In-Depth Look into the Win32 Portable
  Executable File Format" and related loader columns): historical
  reference for import resolution, bound imports and loader behaviour.
- Chappell, G. — documented research on `ntdll` loader internals,
  API-set schema and resolution, and undocumented loader structures
  (Geoff Chappell's research site and notes on Windows internals).
- Microsoft Learn — Side-by-side assemblies and manifests;
  activation contexts (`CreateActCtx`, `ActivateActCtx`); Known DLLs
  and API sets conceptual documentation in the Win32 and Windows
  driver / internals documentation families.

## Deep dive: inter-process communication and the Win32 subsystem

### Why local IPC is its own security boundary

Almost everything a Windows process does that matters leaves the process.

- It asks the Local Security Authority to authenticate a logon.
- It asks the Service Control Manager to start, stop, or query a service.
- It asks the session manager and the Win32 subsystem server to create sessions, connect to a window station, and service subsystem calls.
- It asks the RPC runtime to carry a call to a server in another process, often in another session, often running as a different account.
- It asks the window manager to deliver input, paint requests, clipboard data, and cross-process messages.

None of that traffic crosses a network socket in the ordinary case. It crosses a local inter-process
communication mechanism, and the mechanism is where the security decision actually lives:

- Who may connect in the first place.
- Whose identity the server acts under for a given request.
- Which parts of a message the kernel copies, maps, or merely references.
- What happens when a client dies, lies about a length, or replays a message the server did not expect.
- Which handle, section, or queue the kernel trusts on the second call just because the first call succeeded.

This section goes deep on the two mechanisms that dominate that picture on modern Windows — Advanced Local
Procedure Call (ALPC) and named pipes — then surveys the supporting mechanisms (mailslots, shared sections,
local COM activation, and window messages), and finally turns to the Win32 subsystem itself: win32k, its
session-space structures, its handle tables, and the long programme of attack-surface reduction that has
steadily pushed work out of that driver.

The through-line is simple. Local IPC is not plumbing underneath the security model. On Windows, local IPC
*is* a large part of the security model, and most local privilege-escalation bug classes are, at root,
failures of an IPC contract: a length that was not re-validated, an identity that was assumed instead of
queried, a shared mapping that stayed writable after the handshake, or a name that was predictable enough to
squat on.

### From LPC to ALPC: heritage and design goals

#### The original LPC

Local Procedure Call (LPC) arrived with the first releases of Windows NT as the kernel's fast,
message-oriented IPC primitive. The design goals were inherited from the microkernel-influenced thinking of
the period:

- A client sends a small, self-describing message to a server port.
- The server receives it, does the work, and replies on the same port relationship.
- The kernel mediates every hop, so the kernel — not either party — decides who is connected to whom.
- Large payloads do not get copied byte by byte; they move through shared memory that the kernel helps the parties establish.

LPC underpinned the Win32 subsystem model of early NT, in which the Client/Server Runtime Subsystem (CSRSS)
was a user-mode server process and every Win32 client reached it over LPC. It also underpinned the security
reference monitor's user-mode partners: the Local Security Authority Subsystem Service (LSASS) exposed its
authentication and policy interfaces over LPC ports, and the Security Account Manager (SAM) server did the
same for account lookups.

#### Why LPC was replaced

By the Windows Vista timeframe, classic LPC had accumulated limits that mattered to the teams building on it:

| Limitation in classic LPC | Consequence |
| --- | --- |
| One implicit message model | Hard to express datagrams, requests, and notifications uniformly |
| Limited support for large messages | Callers built ad-hoc shared-memory schemes on top |
| No first-class message attributes | Security context, views, and handles travelled out of band |
| Synchronous bias | Awkward for high-throughput, overlapped local RPC |
| Weak support for connection scaling | Busy servers contended on a small set of port objects |
| No integrated I/O completion model | Completion-port style servers could not use LPC directly |

ALPC — Advanced Local Procedure Call — was the replacement introduced in Windows Vista and documented in the
Windows Internals literature as a ground-up redesign of the port machinery inside the kernel executive. It
kept the core idea (kernel-mediated ports, small messages inline, large messages through shared sections) and
rebuilt almost everything around it:

- A richer port object model with distinct connection, server communication, and client communication ports.
- Explicit message attributes that can carry security context, memory views, handle data, and direct-message information alongside a message rather than inside its payload.
- Support for associating a port with an I/O completion port, so a server built on completion ports can receive ALPC messages through the same queue it uses for file and socket I/O.
- Scatter/gather style message descriptions and a cleaner model for section-backed messages of effectively arbitrary size.
- Better support for asynchronous operation, cancellation, and for the local RPC transport that sits on top of it.

Classic LPC entry points did not survive as the public face of the mechanism. The `NtRequestPort`,
`NtReplyPort`, and related classic routines belong to the older generation; modern code — including the RPC
runtime, CSRSS, LSASS, and the service control manager — speaks ALPC through the `NtAlpc*` and `Alpc*`
families.

#### Where ALPC sits in the stack

ALPC is a kernel mechanism with a thin user-mode surface:

| Layer | What lives there |
| --- | --- |
| Application / service code | Calls a subsystem API, an LSA API, an RPC stub, or a service API |
| Subsystem or runtime DLL | `ntdll.dll` exports, the RPC runtime (`rpcrt4.dll`), `sechost.dll` helpers |
| Native API surface | `NtAlpcConnectPort`, `NtAlpcSendWaitReceivePort`, `NtAlpcCreatePort`, and relatives |
| Kernel executive | Port objects, message queues, section mapping, attribute handling, impersonation support |
| Peer process | Server thread receiving on its communication port |

Two consequences follow from that placement.

First, most developers never call ALPC directly, yet depend on it constantly, because local RPC (`ncalrpc`) is
implemented over ALPC. A flaw in ALPC semantics is therefore a flaw under a very large part of the local
service ecosystem at once.

Second, the documented Win32 surface deliberately hides ALPC. There is no `CreateAlpcPort` in the ordinary SDK
headers for application developers; the native API is the interface, and the primary first-party consumers are
system components and the RPC runtime. That opacity is one reason ALPC research — most visibly the public work
of James Forshaw and other Project Zero and independent researchers — mattered so much: the mechanism was
load-bearing and, for years, under-documented relative to its importance.

### ALPC architecture: ports, queues, and objects

#### The three port roles

ALPC distinguishes port objects by role. The names matter because the security checks and the message flow
differ per role.

| Port role | Created by | Purpose |
| --- | --- | --- |
| Connection port | The server | The well-known, named rendezvous point clients connect to |
| Server communication port | The kernel, on accepted connection | The server's per-client endpoint for that one connection |
| Client communication port | The kernel, on connection | The client's endpoint for that one connection |

The connection port is the only one of the three that normally carries a name in the object manager namespace.
A server creates it with `NtAlpcCreatePort`, supplying an object name such as a path under the object
directory used for ports, plus port attributes that describe limits and behaviour. Clients find that name and
connect to it. Once a connection is accepted, neither side talks on the connection port itself for ordinary
traffic; the connection port goes back to listening for the next client, and the conversation moves to the
pair of communication ports created for that connection.

That separation is the same shape as a listening socket versus an accepted socket, and it exists for the same
reasons:

- The rendezvous point can keep a restrictive, stable security descriptor while per-connection state lives elsewhere.
- One server process can hold thousands of independent conversations without mixing their queues.
- A client disconnect tears down one communication-port pair and leaves every other conversation untouched.
- The kernel can attribute each queued message to exactly one connection, which is what makes per-connection impersonation and cancellation coherent.

#### Port attributes at creation

When a server creates a connection port, it describes the port with an attributes structure (the
`ALPC_PORT_ATTRIBUTES` family). At group level the fields express policy, not payload:

- **Flags** — behavioural switches for the port, including whether the port may be used with the secure connection variant and other connection-time options.
- **Security descriptor / QoS** — the access control that decides who may connect, together with the quality-of-service expectations the port advertises for impersonation.
- **Maximum message length** — the largest message the port will accept in its inline form; this bounds the short-message path and is a real resource limit, not a hint.
- **Memory and pool quotas** — limits on how much kernel pool and how many queued resources a connection may consume, so one hostile or broken client cannot starve the server or the kernel.
- **Total and message pool charges** — accounting knobs that tie the port into the kernel's non-paged and paged pool charging model.

Treat these as the server's first security decision. A connection port created with a permissive descriptor
and generous quotas is an open door with a large room behind it, no matter how carefully the message handlers
behind it were written.

#### Port queues and message delivery

Each communication port owns a queue of pending messages. Sending is, conceptually, an enqueue onto the peer's
queue plus a wakeup of whatever is waiting on it:

1. The sender builds a message — header plus payload, or header plus a description of section-backed data.
2. The kernel validates the sender's access to the target port and the message's size and attribute set against the port's limits.
3. The kernel places the message on the destination port's queue, or completes it directly to a thread already waiting to receive.
4. A receiving thread — blocked in a receive call, or waiting on the completion port associated with the port — is made runnable with the message available.
5. A reply, if any, travels back over the same communication-port pair, correlated by the message identifiers in the header.

Servers choose between two broad receiving shapes:

| Receiving shape | Mechanism | Typical user |
| --- | --- | --- |
| Dedicated receive threads | Threads block in `NtAlpcSendWaitReceivePort` or a receive-only wait | Subsystem servers with a fixed thread pool |
| Completion-port association | Port is associated with an I/O completion port; messages arrive as completions | The RPC runtime and other scalable servers |

The completion-port model is a large part of why ALPC could replace LPC under the RPC runtime: a local RPC
server can now run the same thread-pool discipline for local calls as a network RPC server runs for socket
traffic.

#### Port objects as securable kernel objects

An ALPC port is a kernel object, and it is securable like other executive objects:

- It has an object name (for a connection port) in the object manager namespace.
- It carries a security descriptor; opening or connecting performs an access check against that descriptor.
- Handles to it are process-scoped and are granted specific access rights at open/connect time.
- The kernel tracks references so a port object survives as long as any handle, queued message, or in-flight operation references it.

Access rights for ports follow the pattern of other executive objects: a generic notion of connecting/sending
versus the specific rights the native API checks. The practical rule for a defender is that the connection
port's descriptor is the gate. If an unprivileged caller can connect to a privileged server's port when it
should not be able to, every later message-level check is compensating for a door that was left open.


### ALPC message mechanics

#### The PORT_MESSAGE header

Every ALPC message begins with a header of the `PORT_MESSAGE` family. User-mode code that works with ALPC
directly — and every researcher reading a debugger dump of one — meets this header first. Its fields are best
understood in groups rather than as a flat list:

| Field group | Representative fields | What it is for |
| --- | --- | --- |
| Lengths | Data length; total length | How much payload follows the header, and the size of the whole message |
| Type and info offset | Message type; data-info offset | What kind of message this is, and where any attached data-info block sits |
| Client identity | Client process and thread identifiers (`CLIENT_ID`) | Which process and thread sent the message, as recorded by the kernel |
| Correlation | Message identifier | Ties a reply to the request it answers |
| View / callback size | Client view size or callback identifier (a union member) | Size of a client-side view for section messages, or a callback correlation value |
| Reserved / kernel use | Reserved fields | Space the kernel and future revisions use; senders zero it |

Three properties of this header deserve emphasis.

**The kernel fills in identity.** The client identifiers in the header are recorded by the kernel from the
sending thread, not trusted from user-supplied bytes. That is the foundation on which server-side
impersonation and auditing rest: a server can ask the kernel who sent a message and get an answer the client
could not forge by editing its own buffer.

**Lengths are claims until validated.** The data length and total length describe what the sender says the
message contains. The kernel enforces them against the port's maximum and the actual buffer presented, and the
server must in turn enforce its own message-structure rules: a well-formed ALPC message can still carry a
nonsense payload for the protocol running over it.

**The type field drives dispatch.** Servers switch on the message type before they touch the payload.
Connection requests, ordinary requests, replies, datagrams, and kernel-generated notifications (client died,
port closed) all arrive through the same queue, and treating a notification as if it were a request is a
category of server bug in its own right.

#### Well-known message types

The message-type values are drawn from the `LPC_TYPE` family. The well-known members a reader will meet in
documentation, headers, and research write-ups are:

| Type | Meaning |
| --- | --- |
| `LPC_REQUEST` | An ordinary request expecting work, usually expecting a reply |
| `LPC_REPLY` | A reply correlated to an earlier request |
| `LPC_DATAGRAM` | A one-way message; no reply is expected or awaited |
| `LPC_LOST_REPLY` | Notification that a reply could not be delivered |
| `LPC_PORT_CLOSED` | Notification that the peer port has closed |
| `LPC_CLIENT_DIED` | Notification that the client process or thread has died |
| `LPC_EXCEPTION` | Carries exception information across the port |
| `LPC_DEBUG_EVENT` | Carries a debug event in the debugging use of ports |
| `LPC_ERROR_EVENT` | Carries an error event notification |
| `LPC_CONNECTION_REQUEST` | A client is asking the server to accept a connection |
| `LPC_CONNECTION_REPLY` | Internal completion of the connection exchange |

The exact numeric values belong in the headers, not in prose, and portable code should use the symbolic names.
What matters architecturally is the split:

- **Data-bearing types** (`LPC_REQUEST`, `LPC_REPLY`, `LPC_DATAGRAM`) carry a protocol payload the server parses.
- **Lifecycle types** (`LPC_PORT_CLOSED`, `LPC_CLIENT_DIED`, `LPC_LOST_REPLY`) are generated by the kernel to tell the server that the other end of the conversation has changed state. A server that ignores them leaks per-connection state and, worse, may keep acting on behalf of a client that no longer exists.
- **Handshake types** (`LPC_CONNECTION_REQUEST` and its reply) exist only during connection establishment and carry the connection payload discussed below.

#### Short messages: the inline path

A short message carries its payload inline, immediately after the header, in one buffer. The kernel copies the
data from the sender's buffer into the message as it is queued (or directly into the receiver's buffer when a
receiver is already waiting). This is the fast path for the overwhelmingly common case: most local IPC
payloads — a logon request, a service control command, an RPC call with modest arguments — are small.

Properties of the inline path:

- Bounded by the port's maximum message length.
- No shared memory is established; when the send completes, the sender's buffer is the sender's again.
- The receiver gets a private copy; later edits by the sender cannot change what the server already received.
- Cost scales with payload size, which is exactly why the port maximum exists.

#### Shared-section messages: the large-message path

Copying is the wrong tool for a multi-megabyte payload. ALPC's answer, inherited from LPC and substantially
reworked, is the section-backed message:

1. One party creates a section object (a file-mapping object backed by the paging file or by a file) sized for the data.
2. The section is offered to the peer in connection with a message, described through the message's view/attribute machinery rather than by copying its contents.
3. The kernel maps a view of the section into the receiving process so the receiver can read (and, if the section's protections allow, write) the data in place.
4. A short inline message typically accompanies or follows the view, acting as the control message that says what the mapped data means and how much of it is valid.

Vocabulary that recurs in the ALPC literature:

| Term | Meaning |
| --- | --- |
| Section | The underlying file-mapping object holding the data |
| View | A mapped window onto some or all of a section, in one process's address space |
| Shared section message | A message whose bulk data travels by section/view instead of inline copy |
| Data info | The auxiliary block that can describe regions of data associated with a message |

The performance win is real — large buffers move by mapping, not by memcpy through the kernel — and so is the
security cost, which is why the bug-class discussion below returns to sections at length:

- A view is *shared* memory. Unless the protocol copies what it needs and then stops trusting the mapping, the peer can change the data after the server has validated it. That is a time-of-check to time-of-use gap built into the mechanism, and closing it is the protocol designer's job, not the kernel's.
- The protections on the section and the view decide who can write. A read-write view handed to a less-privileged client is a writable window into whatever the server later reads from it.
- View lifetime is a protocol obligation: unmapping too early breaks the peer; keeping a hostile view mapped and trusting it breaks the server.

#### Direct copying versus shared sections

ALPC also supports a mode in which the kernel copies data directly between the two processes' buffers for a
message, without an intermediate persistent mapping. At concept level, the trade-off table is:

| Property | Direct copy (inline) | Shared section / view |
| --- | --- | --- |
| Best for | Small, self-contained payloads | Large or repeatedly accessed payloads |
| Data ownership after send | Receiver owns a private copy | Both parties may see the same pages |
| Post-validation mutation risk | None from the sender | Real, if the sender retains a writable view |
| Setup cost | None beyond the send | Section creation, mapping, teardown |
| Size ceiling | Port maximum message length | Effectively the section size |

Well-designed local protocols use both: a small inline control message whose fields are copied and therefore
stable, and — only when the payload justifies it — a section whose contents the server copies out or
re-validates at the point of use.

#### Message attributes

ALPC generalises everything that needs to travel *with* a message but is not the payload into message
attributes. Code initialises an attribute buffer with the `AlpcInitializeMessageAttribute` family and queries
a received message with `AlpcGetMessageAttribute`. The attribute families that matter most for this section:

| Attribute family | Carries | Why it matters |
| --- | --- | --- |
| Security context | The sender's security context for the message | Lets the server impersonate or evaluate the exact sender of this message |
| Memory / view information | Description of an associated section view | How large-message data is located and bounded |
| Handle information | Handles being duplicated across the connection | Lets a server pass or receive object handles under kernel mediation |
| Direct message information | Flags describing a direct-copy message | Distinguishes copy semantics from view semantics |
| Work-on-behalf / token information | Identity the sender asks work to be attributed to | Auditing and quota attribution in system services |
| Context / completion information | Association with completion mechanisms | Ties the message into the server's completion-port model |

Attributes are the main structural improvement ALPC made over LPC for security work. Identity, handles, and
memory descriptions travel as kernel-mediated metadata with defined semantics, instead of as integers inside a
payload that a server must take on faith. A handle value inside a payload is just a number in the sender's
handle table; a handle delivered through the handle attribute has actually been duplicated by the kernel into
the receiver's table.

#### Sending and receiving: the core call

The workhorse native routine is `NtAlpcSendWaitReceivePort`. As its name says, it composes three operations
into one kernel transition:

- Send a message on a communication port.
- Optionally wait for a reply on the same port.
- Receive the next message (which may be that reply, or the next request, depending on the flags and the caller's role).

Composing send-and-receive into one call is not a cosmetic saving. The classic subsystem pattern — send a
request, block, wake with the reply — becomes a single transition in each direction, and the kernel can hand
the reply directly to the waiting thread. Flags on the call control whether the wait may be alerted, whether
it may time out, and whether the receive side should accept any message or a specific correlated reply.

Around that core sit the supporting routines:

| Routine family | Role |
| --- | --- |
| `NtAlpcCreatePort` | Create a (usually named) connection port |
| `NtAlpcConnectPort` / secure variant | Connect a client to a connection port |
| `NtAlpcAcceptConnectPort` | Server accepts a pending connection and creates its communication port |
| `NtAlpcSendWaitReceivePort` | Send, optionally wait, and receive in one call |
| `NtAlpcDisconnectPort` | Tear down a communication port |
| `NtAlpcQueryInformation` / `NtAlpcSetInformation` | Inspect and adjust port and message information |
| `NtAlpcCreateSecurityContext` and relatives | Create and manage ALPC security contexts for a connection |
| `NtAlpcImpersonateClientOfPort` and relatives | Adopt the client's identity for request processing (see the security section) |

### The ALPC connection handshake

Connection establishment is where an ALPC protocol's security posture is set, so it deserves a step-by-step
reading.

#### The flow

1. **Server creates the connection port.** With `NtAlpcCreatePort`, the server publishes a named connection port with its chosen security descriptor, maximum message length, and quotas. From this moment, the descriptor is the access gate.
2. **Client connects.** The client calls `NtAlpcConnectPort`, naming the connection port and supplying:
   - its own port attributes and quality-of-service expectations,
   - an optional connection message — a small payload the server will inspect to decide whether to accept,
   - buffers and attribute space for the exchange.
3. **Kernel checks and queues the request.** The kernel performs the access check against the connection port's descriptor and, if it passes, queues an `LPC_CONNECTION_REQUEST` message to the server carrying the client's connection payload and the kernel's record of who the client is.
4. **Server decides.** A server thread receives the connection request, examines the connection message and the client identity, and calls `NtAlpcAcceptConnectPort` — either accepting, which creates the server communication port and completes the client's connect call, or refusing, which fails the client's connect.
5. **Traffic moves to the communication ports.** The client now holds a client communication port; the server holds the matching server communication port. All subsequent messages for this conversation flow between those two.
6. **Teardown.** Either side disconnects, or a process dies; the kernel delivers the lifecycle notifications (`LPC_PORT_CLOSED`, `LPC_CLIENT_DIED`) so the survivor can release per-connection state.

A minimal client-side sketch, at the level of the native calls involved, looks like this in outline:

```c
// Outline only: names and order are the point, not a compilable sample.
// 1. Describe the connection message (protocol version, requested caps).
// 2. Initialise an ALPC message-attribute buffer for the connect.
// 3. NtAlpcConnectPort(&clientPort, &portName, NULL, &portAttrs,
//                     flags, NULL /* required server SID */, &connMsg,
//                     &connMsgLen, attrsIn, attrsOut, &timeout);
// 4. On success, clientPort is a client communication port handle.
// 5. NtAlpcSendWaitReceivePort(clientPort, flags, &sendMsg, attrs,
//                              &recvMsg, &recvLen, attrs, &timeout);
```

And the matching server outline:

```c
// Outline only.
// 1. NtAlpcCreatePort(&connPort, &portName, &portAttrs) publishes
//    the named connection port under its security descriptor.
// 2. A receive loop takes messages from connPort; a message whose
//    type is LPC_CONNECTION_REQUEST is a pending client.
// 3. Inspect the connection payload and the sender identity in the
//    header; decide accept or refuse.
// 4. NtAlpcAcceptConnectPort(&serverCommPort, connPort, flags,
//                            &msgHeader, accept, ... ) completes or
//    rejects the handshake.
// 5. Serve requests on serverCommPort until a lifecycle message
//    (LPC_PORT_CLOSED / LPC_CLIENT_DIED) ends the conversation.
```

#### The secure connect variant

`NtAlpcConnectPortSecure` (and the corresponding server-side expectations) exists for connections where the
client needs stronger assurance about the server's identity — in particular, assurance tied to the server's
security identifier. The ordinary connect path proves to the *server* who the client is, through the kernel.
The secure variant addresses the reverse concern for sensitive system interfaces: a privileged client should
not be tricked into handing its request — and potentially its identity — to an impostor server that managed to
create a port under an expected name. Name-squatting concerns therefore appear on the ALPC side too, in the
same family as the named-pipe squatting discussed later; the defences are the same in spirit: create the
object early, with a tight descriptor, from the most privileged context that will own it, and use the
secure-connect machinery where the interface offers it.

#### What the handshake does not do

Three non-guarantees are worth stating plainly, because server bugs cluster around assuming them:

- **Accepting a connection authenticates nothing by itself.** The kernel records the client's identity, but the server must still check, per connection or per message, that this client is allowed to ask for this operation.
- **The connection message is attacker-controlled bytes.** Version numbers, capability flags, and buffer sizes inside it are claims. Servers validate them exactly as they would validate any request payload.
- **A connection is not a session-long identity proof for every later message.** Connections can be shared, handed off, or used by code running under different thread identities. That is why ALPC provides per-message security context and impersonation machinery instead of asking servers to trust the connect-time identity forever.

### Who uses ALPC: the load-bearing consumers

ALPC's importance is best measured by its consumers. The following are the canonical ones described across the
Windows Internals literature and Microsoft's own documentation families.

#### CSRSS and the Win32 subsystem connection

The Client/Server Runtime Subsystem (`csrss.exe`) is the user-mode server for the Win32 subsystem in each
session. When a Win32 process starts, it connects to its session's CSRSS instance; that connection is an ALPC
connection to a CSRSS connection port (the `\Windows\ApiPort` name is the classic rendezvous associated with
this role). Over that connection flow the subsystem requests that cannot be completed purely inside the client
process or inside win32k: process and thread lifecycle notifications for the subsystem, console-related
requests, and other session-scoped services.

Points that matter for a security reader:

- There is one CSRSS per session, running as SYSTEM in session 0's lineage of subsystem instances, and every interactive process in the session depends on it.
- The client side of this connection is established early, by the subsystem startup code in the client process, before application code runs.
- Because the connection is long-lived and created by the system, it is a poor model for how an ordinary application should design its own ALPC protocol — and a good example of the mechanism carrying infrastructure, not application features.

#### LSASS: authentication and policy over ALPC

The Local Security Authority Subsystem Service (`lsass.exe`) exposes its interfaces over ALPC ports. The
best-known consumer path is authentication:

- A caller that needs to authenticate a logon — directly, or through the SSPI machinery in `secur32.dll` / `sspicli.dll` — ultimately reaches the LSA through its ALPC interface.
- `LsaCallAuthenticationPackage` is the documented entry point by which a caller submits a message to an authentication package loaded inside LSASS. The call is packaged and carried over the LSA connection; the authentication package (for example the MSV1_0 or Kerberos package) processes it inside LSASS and the result returns over the same channel.
- Related documented LSA functions — the family around `LsaLookupAuthenticationPackage`, `LsaLogonUser`, and the policy and trusted-domain APIs — share this shape: a user-mode API in a client DLL, an ALPC exchange with LSASS, privileged work done inside the LSA process.

The security reading: LSASS is a high-value server precisely because its ALPC (and RPC) interfaces concentrate
authentication decisions. Its ports' descriptors, its per-message caller checks, and its validation of the
variable-length structures inside authentication messages are all part of the real attack surface of the logon
system — a fact the long history of LSA interface hardening reflects.

#### The SAM server

The Security Account Manager server, hosted inside the LSASS process, serves account and group lookups and
management for the local account database (and, on domain controllers, its directory role). Clients reach it
through the SAM client DLLs, which carry requests to the server over the local transport machinery — ALPC
directly in the legacy path and local RPC in the modern one. Either way the architectural point stands:
account-database operations from every process on the machine converge on one privileged server through local
IPC, and that server's caller checks are the only thing standing between a low-privileged caller and
operations it must never be allowed to perform directly against the hive.

#### The Service Control Manager

The Service Control Manager (SCM), hosted in `services.exe`, controls service lifecycle: start, stop,
configuration, status, and the service database. Its client API — the `OpenSCManager`, `CreateService`,
`StartService`, and related family in `advapi32.dll` / `sechost.dll` — is an RPC interface whose local
transport is ALPC. When an administrator's tool or an installer's service call "talks to the SCM", the bytes
move as local RPC over an ALPC connection to the SCM's endpoint, and the SCM performs its access checks
(against the SCM's own descriptor and each service object's descriptor) inside `services.exe`.

This layering — RPC interface semantics on top, ALPC transport underneath — is the normal modern pattern, and
it is why the next consumer is the most important one of all.

#### Local RPC: ncalrpc on top of ALPC

The RPC runtime supports several protocol sequences; the local one, `ncalrpc`, is implemented over ALPC. When
a client binds to an `ncalrpc` endpoint:

1. The endpoint name is resolved to the server's ALPC connection port (endpoint mapping for local endpoints is handled through the RPC endpoint infrastructure, with the port name derived from the endpoint).
2. The RPC runtime connects over ALPC, negotiates the binding, and then carries ordinary RPC calls and responses as ALPC messages, using section-backed transfer for large call data.
3. RPC-level security — authentication, impersonation levels, and the server's `RpcImpersonateClient` family — is built on the identity information ALPC provides about the sending client.

Consequences:

- Every local RPC server on the machine — and a default Windows installation runs many, inside `svchost.exe` instances and dedicated service processes — is an ALPC server one layer down.
- Research or hardening aimed at "RPC servers" and research aimed at "ALPC" meet in the middle: the transport contributes the identity, queueing, and section machinery; the RPC layer contributes interface identifiers, operation numbers, and its own access checks.
- The RPC runtime's own robustness (fragment handling, binding checks, callback restrictions) is part of the local IPC attack surface, not a separate topic.

#### WMI and other system services

The Windows Management Instrumentation service (`WmiPrvSE.exe` provider hosts under the WMI service) is
reached locally through COM/DCOM machinery whose local activation and call transport ride the RPC stack —
which, on the same machine, means ALPC underneath. The same is true of a long tail of system services that
expose RPC or COM interfaces locally: task scheduling, event logging, Windows Update components, and many
`svchost`-hosted services. Listing them all is less useful than the pattern:

> If a Windows feature is implemented as "a privileged service plus
> a client DLL", the odds are high that the wire between them is
> local RPC over ALPC, or a direct ALPC protocol in the older
> subsystem style.

#### Summary table

| Consumer | Server process | Client entry point (representative) | Transport |
| --- | --- | --- | --- |
| Win32 subsystem | `csrss.exe` | Subsystem startup / `csrsrv` client side | Direct ALPC |
| LSA authentication | `lsass.exe` | `LsaCallAuthenticationPackage`, `LsaLogonUser` | Direct ALPC |
| SAM server | `lsass.exe` | SAM client APIs | ALPC / local RPC |
| Service Control Manager | `services.exe` | `OpenSCManager`, `StartService` family | RPC over ALPC (`ncalrpc`) |
| Generic local RPC servers | Various services | RPC client stubs | RPC over ALPC (`ncalrpc`) |
| WMI providers | `WmiPrvSE.exe` | COM/WMI client APIs | COM over local RPC over ALPC |

### ALPC security model

#### Port object ACLs: the first gate

The connection port's security descriptor decides who may connect. This is the same object-manager
access-check machinery used for files, keys, and events, applied at connect time:

- A caller without the required access to the connection port cannot establish a communication-port pair at all.
- The check happens in the kernel, before any server code sees a connection request — a refused-at-the-kernel connection never reaches the server's accept logic.
- Descriptors on system ports are set by the owning component at creation; a component that creates its port with a permissive descriptor has made a deliberate, and usually wrong, policy decision on behalf of every user of the machine.

Defensive review of an ALPC server therefore starts with two questions that have nothing to do with message
parsing: who can connect to this port, and what quotas bound a connected but hostile client?

#### Impersonation through ports

Knowing who sent a message is only useful if the server can *act* as that caller for access checks. ALPC
provides impersonation machinery in the same family as the rest of the Windows impersonation model:

- The server obtains a security context for the connection or the message (the `NtAlpcCreateSecurityContext` family and the security-context message attribute).
- `NtAlpcImpersonateClientOfPort` — with the container-aware variant `NtAlpcImpersonateClientContainerOfPort`, and the classic LPC-era `NtImpersonateClientOfPort` as its ancestor — sets the server thread's token to the client's, subject to the impersonation level the client granted and the port's quality-of-service settings.
- While impersonating, the server opens objects, checks access, and reads files *as the client*; the kernel's access checks then enforce the client's rights, not the server's.
- The server reverts to its own token when the request completes.

The impersonation level negotiated for the connection bounds what is possible:

| Level | Server may |
| --- | --- |
| Anonymous | Learn nothing useful about the caller identity |
| Identification | Identify the caller and evaluate its privileges, not act as it |
| Impersonation | Act as the caller on this machine |
| Delegation | Act as the caller beyond this machine (network credentials) |

The classic failure modes are not exotic:

- **Failing to impersonate at all** and performing the operation with the server's (usually SYSTEM) token — the confused-deputy pattern, in which the server's authority is lent to whoever asked.
- **Impersonating, then leaking the impersonation** across a boundary — a thread returned to a pool still impersonating, so the next request inherits the previous client's identity.
- **Checking access under one identity and acting under another** — validating while impersonating, then performing the operation after reverting, or the reverse.
- **Assuming the connect-time identity covers every message** on a connection that is in fact shared or proxied.

The RPC layer reproduces the same discipline one level up with `RpcImpersonateClient` and `RpcRevertToSelf`;
the bugs found in real services live at both layers.

#### Message validation obligations for servers

ALPC gives a server a kernel-delivered message and a trustworthy sender identity. Everything else is the
server's problem. The standing obligations:

1. **Validate lengths before use.** Every length field inside the payload — string lengths, counts, offsets into the message — must be checked against the actual received message length before it is used to copy, allocate, or index.
2. **Treat embedded pointers as offsets, never as addresses.** A client-supplied "pointer" into shared data is meaningful only as an offset into a view the server has itself mapped and bounded.
3. **Copy out of shared views before trusting.** Data in a client-writable section must be copied to server-private memory (or re-validated at the instant of use) so a racing client cannot change it between check and use.
4. **Check the message type before dispatch.** Lifecycle and notification messages must not fall into request handlers.
5. **Bind replies to requests.** Correlation identifiers exist so a server (and a client) can refuse a reply that does not match an outstanding request.
6. **Fail closed on malformed attributes.** A message whose attribute set is inconsistent — a view attribute with no valid section, a handle attribute that did not arrive — is a protocol error, not an invitation to improvise.
7. **Bound per-connection resources.** Quotas at the port are a backstop; the protocol handler must still cap allocations driven by client-supplied counts.

These read as generic IPC hygiene because they are — and the public record of local privilege-escalation fixes
shows each of them being learned the hard way in one component or another.

#### The classic ALPC local-privilege-escalation bug class

Public research into ALPC — with James Forshaw's Project Zero work as the best-known body of it — established
a recognisable bug class around the mechanism's most powerful features. At mechanism level, the recurring
shapes are:

**Shared-section handling errors.** A server accepts a section from a client, maps a view, and then mishandles
some aspect of that mapping:

- Trusting data in the view after validation while the client keeps a writable mapping — the check/use race described above, exploited by flipping fields after the server's check and before its use.
- Mapping a view with protections stronger than intended, or retaining a view longer than the operation requires, widening the window in which the client controls memory the server reads.
- Confusing which section a view belongs to when several messages or connections are in flight, so data from one client's section is interpreted under another client's request.

**Improper view mapping and size confusion.** The view machinery takes sizes and offsets from message data.
Where a component computed a view size from a client-supplied length without reconciling it with the real
section size, or mapped at a client-influenced offset without bounds checking, the result was a server reading
or writing outside the intended region — in a privileged process, that is a direct path to memory corruption
or to disclosure of the server's memory into a client-visible section.

**Attribute parsing errors.** Attributes are structured data parsed by both kernel and server code.
Inconsistent attribute buffers — counts that disagree with the buffer size, a security-context attribute
presented where none was established — historically produced confused state in which a server acted on an
identity or a handle that had not actually been granted.

**Kernel-side port bugs.** Because the port machinery itself runs in the kernel, flaws in the kernel's own
ALPC implementation — reference counting on port objects, handling of messages in flight during disconnect,
races between connection teardown and queued messages — are kernel privilege escalations, not merely service
compromises. This is the category that made ALPC a productive target for kernel research: a single mechanism,
reachable from any process that can connect to any of many ports, implemented in the kernel, with rich state
(queues, views, contexts) to race and confuse.

The defensive conclusions generalise beyond ALPC:

- Prefer the inline/copy path unless the payload genuinely needs a section.
- If a section is necessary, copy the needed fields out immediately, validate the copies, and never read the shared view twice expecting the same answer.
- Treat disconnect and client-death as events that can arrive at any point in a multi-step operation, and make every step safe against them.
- Remember that the server being exploited is usually not the mechanism's owner: ALPC bugs surface in the LSASS, SCM, and RPC services that ride on it, which is why a transport-level weakness becomes a machine-level compromise.


### Named pipes: the file-system-shaped IPC

#### What a named pipe is

A named pipe is an IPC endpoint that presents as a file. The server creates it with `CreateNamedPipe` (or, at
the native level, `NtCreateNamedPipeFile`) under a name in the pipe namespace — conventionally addressed from
Win32 as `\\.\pipe\<name>`, which the object manager resolves into the named pipe file system's namespace (the
`Npfs` driver). Clients open it with `CreateFile` on the same path, exactly as they would open a file, and
then read and write it with the ordinary file APIs.

That file-shaped design is named pipes' great strength and their recurring weakness:

- Strength: the full file-I/O model applies — synchronous and overlapped I/O, completion ports, access checks on open, handles that fit every API that takes a handle.
- Weakness: everything that is true of files is true here, including name-squatting races, the need to set an explicit security descriptor, and the ease with which a developer treats an open pipe as an authenticated channel when it is only a connected one.

The pipe file system (`npfs.sys`) implements the namespace and the pipe objects in the kernel. A named pipe
object has two ends — server end and client end — and the driver moves data between them according to the
pipe's mode settings.

#### Pipe modes: byte versus message

`CreateNamedPipe` takes a pipe mode and, per instance, read and write modes. The distinction that matters
most:

| Setting | Values | Effect |
| --- | --- | --- |
| Type mode | `PIPE_TYPE_BYTE` | Data is a byte stream; write boundaries are not preserved |
| Type mode | `PIPE_TYPE_MESSAGE` | Each write is a discrete message; reads return whole messages |
| Read mode | `PIPE_READMODE_BYTE` | Server reads the stream as bytes |
| Read mode | `PIPE_READMODE_MESSAGE` | Server reads message by message; a too-small buffer returns an error indication (more data remains) rather than silently splitting the message |
| Wait mode | `PIPE_WAIT` | Operations block until they can complete |
| Wait mode | `PIPE_NOWAIT` | Operations return immediately (legacy semantics; rarely right for new code) |

Message mode matters to protocol design because framing is a security property. In byte mode, the server must
frame and parse a stream, and every length-prefix bug pattern from network protocol parsing applies unchanged.
In message mode, the pipe itself preserves write boundaries, so one read corresponds to one client write — a
simpler contract, though the contents of that message still need full validation.

A common real-world pattern is a message-mode pipe carrying a simple request/response protocol: the client
writes one request message, the server reads it, impersonates the client, does the work, writes one reply
message. Much of Windows' own service IPC from the pre-ALPC-dominance era has this shape, and a large amount
of third-party service IPC still does.

#### Instances and the first-instance problem

A named pipe name can have multiple *instances*: the server calls `CreateNamedPipe` repeatedly with the same
name to create parallel endpoints, so several clients can be served concurrently, one per instance. The
maximum instance count is chosen at creation (up to `PIPE_UNLIMITED_INSTANCES`), and each instance is an
independent connection slot.

The flag that carries security weight is `FILE_FLAG_FIRST_PIPE_INSTANCE`. When a server creates the first
instance of a pipe with this flag, creation *fails if the pipe already exists* — that is, if someone else
created it first. This is the primary defence against pipe squatting (below): a privileged service that
creates its pipe with the first-instance flag, at startup, before accepting work, can detect that the name was
taken and refuse to proceed, instead of silently serving clients through — or having its clients served by —
an impostor's pipe.

Without the flag, `CreateNamedPipe` on an existing name simply adds another instance to whoever's pipe got
there first, and the "server" may never learn that the endpoint it believes it owns is shared with, or wholly
owned by, another process.

#### The server lifecycle

A typical server loop, in the documented Win32 calls:

```c
// Outline: the call sequence of a single-instance named-pipe server.
HANDLE pipe = CreateNamedPipe(
    L"\\\\.\\pipe\\ExampleControl",
    PIPE_ACCESS_DUPLEX | FILE_FLAG_OVERLAPPED |
        FILE_FLAG_FIRST_PIPE_INSTANCE,
    PIPE_TYPE_MESSAGE | PIPE_READMODE_MESSAGE | PIPE_WAIT,
    1 /* instances */, 64 * 1024 /* out */, 64 * 1024 /* in */,
    0 /* default timeout */, &securityAttributes);
// Wait for one client:
BOOL ok = ConnectNamedPipe(pipe, &overlapped);
// For each request: ReadFile, validate, ImpersonateNamedPipeClient,
// do the work under the client's identity, RevertToSelf, WriteFile.
// On completion: DisconnectNamedPipe(pipe), then loop or CloseHandle.
```

Supporting calls a reader will meet in real code:

| API | Role |
| --- | --- |
| `CreateNamedPipe` | Create one server instance of a pipe |
| `ConnectNamedPipe` | Wait (synchronously or overlapped) for a client to connect |
| `WaitNamedPipe` | Client-side: wait until a server instance is free |
| `CallNamedPipe` | Client convenience: connect, write one message, read one reply, close |
| `TransactNamedPipe` | Combined write-then-read on a message-mode pipe |
| `PeekNamedPipe` | Inspect buffered data and message sizes without consuming them |
| `DisconnectNamedPipe` | End the client session on a server instance |
| `GetNamedPipeInfo` | Query pipe mode and buffer characteristics |
| `GetNamedPipeHandleState` / `SetNamedPipeHandleState` | Query and change mode, read mode, and timeouts |
| `GetNamedPipeClientProcessId` and server-side relatives | Ask the driver which process is on the other end |
| `ImpersonateNamedPipeClient` | Adopt the connected client's token (next subsection) |

#### Overlapped I/O and scaling

Named pipes support overlapped (asynchronous) I/O when created with `FILE_FLAG_OVERLAPPED`, and pipe handles
can be associated with I/O completion ports. A scalable pipe server therefore looks structurally like a
scalable socket server:

- Create N instances.
- Post an overlapped `ConnectNamedPipe` on each.
- On each connection completion, post an overlapped read.
- On each read completion, process the request (impersonating as required) and post the reply write.
- On write completion, disconnect or post the next read, according to whether the protocol is one-shot or conversational.

The failure mode to avoid is the naive one-thread-per-instance blocking server that also *blocks on untrusted
input lengths* — a client that connects and sends nothing occupies an instance forever unless the server
imposes timeouts and instance limits. Denial of service against a fixed-instance pipe is trivial for a local
caller: connect to every instance and hold them.

#### Pipe impersonation and the privilege-confusion class

`ImpersonateNamedPipeClient` is the named-pipe counterpart of the ALPC impersonation machinery. After a client
has written to the pipe (the documented precondition is that the client has sent data, so there is a definite
client message to impersonate for), the server thread calls it and thereafter runs under the client's token,
until `RevertToSelf`.

Used correctly, this is how a SYSTEM service safely performs work on behalf of ordinary users: every file open
and access check during the impersonated region is evaluated as the user.

The service-client privilege confusion class is what happens when the discipline slips. Its documented shapes
include:

- **No impersonation.** The service performs the requested action — open this file, write this configuration, launch this program, load this library — with its own SYSTEM token. Any local user who can write to the pipe can then direct SYSTEM-level file and process operations: the canonical local privilege escalation through a service pipe.
- **Impersonation at the wrong level.** The client controls the impersonation level it offers when it connects (through the security quality-of-service settings on its open). If a *client* is the privileged party — a privileged process connecting out to a pipe — the direction of danger reverses: a squatting or malicious pipe *server* can impersonate its privileged *client*. This is the pipe variant of the broader "privileged client, untrusted server" problem, and it is why privileged processes must open pipes with a restricted impersonation level and verify the server's identity (for example with `GetNamedPipeServerProcessId` and image checks) when connecting to a pipe they did not create.
- **Check-then-act across the revert boundary.** The service validates a path while impersonating, reverts, and then acts on the path as SYSTEM — with the added twist that the path may have been redirected (symlink, junction, opportunistic lock games) between the two steps.
- **Impersonation leaking across requests** on a pooled thread, as with ALPC: a thread that fails to revert lends the previous client's identity to the next client's request.

The pattern to teach is directional: *whoever connects to a pipe may end up impersonated by whoever serves it,
and whoever serves a pipe may end up acting for whoever connects to it.* Both directions require a deliberate
identity decision, and "the default" is not a decision.

#### Pipe squatting and predictable names

Pipe names live in one machine-wide namespace per session context (with the usual session and `Global\` /
`Local\` considerations inherited from object naming). Names are, in practice, chosen by developers and are
therefore predictable: a service's pipe is commonly named after the product, the service, or the function —
and the name is visible to any local process that enumerates the pipe namespace (the `\\.\pipe\` directory can
be listed like a folder).

**Pipe squatting** is the attack that follows:

1. The attacker learns or guesses the name of a pipe that a privileged service — or, more dangerously, a privileged *client* — will use.
2. Before the legitimate server starts (or after it exits, or in a race at service restart), the attacker creates the pipe first, with a permissive descriptor.
3. Clients now connect to the attacker's pipe. Depending on the direction, the attacker harvests the clients' requests and data, impersonates connecting clients (including privileged ones), or feeds crafted replies to clients that trust the pipe's responses.

Documented defences, all cheap, all frequently omitted in third-party code:

| Defence | What it buys |
| --- | --- |
| `FILE_FLAG_FIRST_PIPE_INSTANCE` on first creation | Server detects a pre-existing pipe and fails instead of joining it |
| Explicit, restrictive security descriptor on the pipe | Only intended clients can connect; squatters cannot serve intended clients convincingly to restricted callers |
| Create the pipe early, at service start, before other work | Shrinks the squatting window to before-service-start |
| Client-side server verification (`GetNamedPipeServerProcessId`, image/signature checks) | Privileged clients refuse to talk to an impostor server |
| Restricted impersonation level on privileged client opens | Even a successful squat yields identification, not impersonation |
| Unpredictable name components where the protocol allows | Raises the cost of guessing; a supplement, never a substitute for the checks above |

The same squatting logic applies, mutatis mutandis, to ALPC port names, section names, and event names — named
pipes are simply where the issue class is most often documented, because pipes are the mechanism application
developers reach for directly.

#### Remote pipes and the SMB dimension

Named pipes also exist over the network: `\\server\pipe\<name>` reaches the pipe namespace of a remote machine
through SMB (the `IPC$` share and the SMB named-pipe support). This section's focus is local IPC, but one
boundary note is necessary: a pipe that is reachable remotely inherits network-facing obligations — SMB
authentication, signing expectations, and null-session history — that a purely local pipe does not. Well-known
remote pipes (the legacy service pipes such as the SAM and LSASS remote interfaces) have their own long
hardening history. A developer who creates a pipe "for local use" but leaves it remotely reachable has changed
the threat model without changing the code.

### Other local IPC mechanisms

ALPC and named pipes dominate, but a complete picture needs the supporting mechanisms — each of which still
appears in real software and real bug reports.

#### Mailslots

A mailslot is a one-way, datagram-oriented mechanism:

- A server creates a mailslot with `CreateMailslot` under a name (`\\.\mailslot\<name>` locally; mailslot messages can also be broadcast or sent to a mailslot on another machine or domain).
- Any number of clients open the mailslot with `CreateFile` and write datagrams with `WriteFile`.
- The server reads datagrams, in arrival order, with `ReadFile`; `GetMailslotInfo` reports queue state and the size of the next message.

Properties that define its niche:

| Property | Consequence |
| --- | --- |
| One-way only | No reply channel; protocols must not need one |
| Datagram semantics | Message boundaries preserved; size limits apply per datagram |
| No connection | No handshake, no per-client state, no built-in client identity |
| Broadcast capable | One write can reach mailslots on many machines (legacy discovery protocols used this) |

The absence of a connection is also the absence of authentication: a mailslot server learns nothing
trustworthy about a datagram's sender from the mechanism itself. Mailslots survive in legacy and
simple-notification roles; using one for anything a caller could profitably forge is a design error, and
modern code should treat the mechanism as deprecated in spirit even where it still works.

#### Shared sections (file mappings) as IPC

The most primitive IPC of all is shared memory itself:

- One process creates a named file-mapping object with `CreateFileMapping` (commonly backed by the paging file via `INVALID_HANDLE_VALUE`), with an explicit security descriptor.
- Both processes map views with `MapViewOfFile` / `MapViewOfFileEx`.
- Data flows by ordinary memory reads and writes; synchronisation is supplied separately, usually by named events, mutexes, or semaphores created alongside.

This is the substrate the ALPC section mechanism is built from, exposed raw. Its security characteristics are
the section characteristics already discussed, without ALPC's mediation:

- The object's security descriptor decides who can open it; a permissive descriptor on a named section is a shared-memory bulletin board for the whole machine.
- Named sections are squattable in exactly the pipe sense: the creator should use `ERROR_ALREADY_EXISTS` detection (`CreateFileMapping` returns a handle and sets the last error when the object already existed) to notice that it has joined someone else's section instead of creating its own.
- Everything written is visible to every holder of a view, with no message boundaries, no sender identity, and no validation — synchronisation bugs and data races become correctness *and* security bugs, because the peer is potentially hostile.
- Copy-out-before-trust applies with full force: a value read from shared memory can change between two reads in the same expression's evaluation, and compilers are entitled to assume it does not unless the code is written to prevent it.

Sections remain the right tool for genuinely high-volume local data (shared frame buffers, large read-mostly
datasets) — paired with a control channel (ALPC, pipe, or RPC) that carries the messages saying what the
shared data currently means.

#### Local COM activation through SCM and RPCSS

Component Object Model activation on the local machine is IPC with an activation step:

- A client calls an activation API (`CoCreateInstance` and relatives) for a class.
- The request reaches the COM Service Control Manager — the SCM functionality hosted in the RPC Subsystem Service (`rpcss.dll` inside a `svchost.exe` instance, historically the DCOM Server Process Launcher lineage) — over local RPC.
- The SCM consults the class registration: which server implements this class, in which process model (in-process DLL, local server executable, or an existing running process), and under which identity (the launch and activation permissions from the class's AppID registration).
- The server process is started if needed, registers its class objects, and the client receives an interface pointer whose calls are proxied/stubbed across processes by the RPC channel — local transport underneath, as established above.

Security-relevant points:

- **Launch and activation permissions are ACLs** stored per-AppID; they are the COM equivalent of the ALPC port descriptor, and overly broad defaults on a custom AppID expose the server to any local caller.
- **The server's identity is a configuration decision** — run as the launching user, as a fixed account, or as SYSTEM — and a class registered to run as a powerful account that any user may activate is a standing privilege-escalation offer.
- **Marshalled interface pointers are capabilities.** Code that hands a powerful interface pointer across a trust boundary has delegated whatever that interface can do; the channel will faithfully carry calls from whoever holds the pointer.
- The historical DCOM hardening changes (raised default authentication requirements for activation) illustrate the general rule: activation is a security operation, and defaults that treat it as mere plumbing eventually get tightened by an incident.

#### Window messages as IPC

Every window on the desktop is also an IPC endpoint. `SendMessage`, `PostMessage`, and their relatives deliver
messages between processes whenever the target window belongs to another process, and a large part of the
Win32 programming model — subclassing, hooks, cross-process control automation, drag and drop's ancestors —
was built on that fact in an era when the desktop was treated as a single trust domain.

**The shatter attack.** In the early 2000s, the shatter-attack research (publicly associated with Chris
Paget's 2002 write-up) demonstrated what that assumption cost. A low-privilege process could send crafted
window messages to a window owned by a privileged process — classically, messages carrying pointers or
parameters the receiving window procedure would act on, such as messages designed to make a list-view or other
control treat attacker data as code-bearing structures — and thereby induce the privileged process to execute
or act on attacker-controlled content. The mechanism was not a memory bug in the usual sense; it was the
*design*: window messages crossed privilege boundaries carrying data the receiver had no safe way to validate,
and the desktop happily delivered them.

**The mitigations that followed**, in layers:

| Layer | Change |
| --- | --- |
| Session separation | Services moved to session 0; interactive users to sessions 1+ (Vista), so service windows and user windows no longer share a desktop at all |
| Window station / desktop ACLs | Desktops are securable objects; cross-desktop message delivery is constrained by access |
| UIPI | User Interface Privilege Isolation: a process may not send most messages *upward* to a window owned by a higher-integrity process |
| Integrity levels | The mechanism UIPI is built on (covered at survey level in the parent file's integrity section) |
| Message filtering | `ChangeWindowMessageFilter` / `ChangeWindowMessageFilterEx` let a higher-integrity window explicitly allow specific messages through, making the exceptions enumerable |

User Interface Privilege Isolation (UIPI) is the direct answer to shatter: integrity becomes a property the
window manager enforces on message delivery. A lower-integrity process can still send the small set of
messages that are always allowed (basic windowing necessities), can receive messages from above, and can be
granted specific exceptions by the higher-integrity window itself through the message-filter APIs — but the
blanket right to drive a privileged window's message loop is gone.

Residual truths worth keeping:

- Same-integrity cross-process messaging is still fully powerful, and still dangerous between two mutually distrusting processes at the *same* integrity level; UIPI is a vertical wall, not a horizontal one.
- Privileged code that calls the message-filter APIs to let a message through has re-opened a hole deliberately and owns the validation for whatever that message carries.
- Clipboard, drag-and-drop, and accessibility/ automation channels are neighbouring cross-process data paths with their own rules; "we fixed window messages" never meant "the desktop is a safe IPC fabric between trust levels".


### Win32k subsystem internals

#### Why win32k is in the kernel at all

The original NT design kept the window manager and graphics engine in user mode, inside CSRSS. Windows NT 4.0
moved them into the kernel as `win32k.sys`, for performance: the call frequency of windowing and drawing
operations made user-mode server round-trips too expensive on the hardware of the day. That single decision
defined a quarter-century of Windows security history, because it placed a very large, very complex,
pointer-rich codebase — window management, the USER subsystem, and the Graphics Device Interface (GDI) engine
— behind a system-call interface reachable from every process with a GUI thread.

The parent file covers sessions, window stations, and desktops at survey level. This subsection goes
underneath them: the module layout, the call dispatch, the session-space structures, and the handle tables
that win32k research revolves around.

#### The module split: win32k.sys, win32kbase, win32kfull

Modern Windows splits the historical monolith:

| Module | Role |
| --- | --- |
| `win32k.sys` | The entry/stub component: system-call dispatch into the subsystem, kept deliberately thin |
| `win32kbase.sys` | The base layer: session and object infrastructure, handle-table and allocation machinery, the parts shared by the rest |
| `win32kfull.sys` | The full implementation: the bulk of USER window management and GDI functionality |

The split (introduced in the Windows 10 era) serves engineering and servicing goals, but it also serves a
security one: the thinner the code that must be resident and reachable in every context, the smaller the
always-loaded surface. When reading crash dumps or research, addresses and symbols distribute across all three
modules; "a win32k bug" in a modern write-up usually means a bug in `win32kfull` or `win32kbase` logic reached
through the `win32k` dispatch.

Supporting pieces around the core:

- `win32kbase` works with the kernel's graphics and input support in `dxgkrnl.sys` (the DirectX graphics kernel) at the boundary where composition and GPU scheduling begin.
- User-mode side, the subsystem DLLs `user32.dll` and `gdi32.dll` (with `winsrv.dll` on the CSRSS side and `win32u.dll` as the direct syscall-stub layer in modern releases) carry calls from application code to the win32k entry points. The appearance of `win32u.dll` as the dedicated home of the raw win32k stubs is itself a marker of the modern layering: application code calls `user32`/`gdi32`, which increasingly forward to `win32u`, which issues the system calls.

#### The shadow SSDT

The kernel dispatches native system services through the System Service Descriptor Table (SSDT) — the table
behind the `Nt*` / `Zw*` services implemented by `ntoskrnl.exe`. Win32k registers a *second*, parallel table:
the shadow SSDT (the KeServiceDescriptorTableShadow structure in kernel research literature), whose entries
are the win32k services — the `NtUser*` and `NtGdi*` families.

Mechanics at concept level:

- A thread that has never made a win32k call begins life as a pure console-style thread; on its first win32k call it is *converted* to a GUI thread — it gains the kernel-side GUI state, a larger kernel stack arrangement, and association with its session's win32k data.
- The system-call dispatcher selects between the base table and the shadow table by the service number's range: win32k service numbers occupy their own index space, and the dispatcher routes them to the shadow table's entries.
- The shadow table is per-system (populated when win32k initialises for the first GUI session), while the *data* the services operate on is per-session, as the next subsection describes.

Why the shadow table matters to a security reader: it is the exact enumeration of the win32k attack surface.
Every entry is a kernel entry point callable from user mode by any GUI thread that policy allows to reach it —
which is why the syscall-filtering mitigation below is expressed as "may this process call into the shadow
table at all", and why win32k vulnerability research so often begins by auditing specific `NtUser*` / `NtGdi*`
handlers.

Representative entry-point families (names only; each family contains many individual services):

| Family | Examples of the kind of operation |
| --- | --- |
| `NtUser*` window services | Create, destroy, and message windows; manage classes and hooks |
| `NtUser*` input services | Keyboard, mouse, raw input, focus and capture management |
| `NtUser*` clipboard / data services | Clipboard formats and contents, drag-related state |
| `NtGdi*` object services | Create and select pens, brushes, fonts, bitmaps, regions, device contexts |
| `NtGdi*` drawing services | Bit-block transfers, text output, path and region operations |

#### Session space

Win32k state is per-session, and the kernel implements that with *session space*: a region of kernel virtual
address space whose contents differ per session, mapped into a process's view when it runs in that session.
When a thread in session 1 calls into win32k, the win32k code sees session 1's window stations, desktops, and
handle tables; the same code running for session 2 sees session 2's.

Consequences:

- Win32k drivers and data are loaded and initialised per session (the first GUI process in a session triggers its win32k session initialisation), with a session-space copy of the relevant structures.
- A bug that corrupts session-space data corrupts the GUI state of that session — every process in it — and session space is kernel memory, so corruption there is kernel corruption for privilege purposes regardless of which session it belongs to.
- Terminal-services / remote-desktop scale (many sessions on one machine) multiplies the instantiated state, which is why per-session resource accounting — above all the desktop heap, below — is an operational topic and not trivia.

#### USER handles and the user handle table

USER objects — windows, menus, hooks, window classes, cursors, icons, and their kin — are referred to from
user mode by handles (`HWND` and friends). Those handles are not pointers; they are indices, with validation
data, into the session's *user handle table*.

The user-mode-visible description of that table is published through the shared information block:

- `gSharedInfo` (the `SHAREDINFO` structure) is the anchor user mode receives — in `user32.dll`'s initialisation — pointing at the structures the client side needs to interpret handles without a kernel transition for read-only queries.
- Its handle-entry array, conventionally called `aheList` (an array of handle entries), holds one entry per USER handle slot. Each entry, at concept level, records: a pointer to the kernel object's header, the object's type, and generation/validation information used to decide whether a handle value still refers to the object it was issued for.
- A second shared structure, the shared delta/handle-count information in the same block, lets user-mode code detect changes and validate cheaply.

Why this design exists: window queries are extremely frequent, and most of them ("what type is this handle, is
it still valid, which process owns it") can be answered from the shared, read-only mapping of the table in
each client process, reserving system calls for operations that change state.

Why researchers care: the handle table is the map of every USER object in the session. A bug that lets an
attacker influence an entry's object pointer or type field converts a mere handle into a type-confusion
primitive against kernel objects — historically one of the most reliable routes from "win32k bug" to "kernel
read/write primitive". The generation counter in each handle value exists precisely to make stale-handle reuse
fail: when an object is destroyed and its slot recycled, the generation changes, and an old handle value no
longer validates. Weaknesses in that validation — paths that skip the generation check, or that trust a
user-controlled index — are therefore a named subcategory of win32k bug.

Principal USER object types met in research and debugging:

| Object type (conceptual) | Examples |
| --- | --- |
| Window | Top-level and child windows |
| Menu | Menus and menu items' backing objects |
| Hook | Installed window hooks |
| Window class backing state | Registered classes' kernel-side data |
| Cursor / icon | Pointer shapes and icons |
| Input-related objects | Hotkeys, input contexts, raw-input registrations |
| Miscellaneous | Callbacks, timers, and other tracked USER allocations |

#### GDI handles

GDI objects — device contexts, bitmaps, pens, brushes, fonts, palettes, regions, paths — have their own handle
space and their own table, managed on the `win32kbase` side of the subsystem. The shape parallels the USER
table:

- A GDI handle encodes an index into the GDI handle table plus validation information (a uniqueness/generation component in the handle's upper bits in the classic description).
- The table entry points at the kernel object (for example the surface object behind a bitmap handle) and records its type and ownership.
- Per-process quotas (the GDI objects quota visible in Task Manager and enforced by the subsystem) bound how many GDI objects one process may hold, because each one consumes kernel pool and session resources; exhaustion is a session-wide denial of service, so the quota is a security control as much as a resource one.

GDI's historical bug density follows from its data: surfaces, regions, and paths are variable-size,
geometry-rich structures parsed and manipulated in kernel mode from user-supplied coordinates and counts.
Integer overflows in size computations for bitmaps and regions, and reference-counting errors on objects
selected into device contexts, are the recurring GDI shapes in the public record — the same validation
obligations as the ALPC section, restated for drawing objects.

#### Atom tables

Atoms are the desktop's string-interning mechanism: a process registers a string with `AddAtom` /
`GlobalAddAtom` (or the class-name and property machinery uses them internally) and thereafter refers to it by
a small integer atom. Two tables matter:

- The *global atom table* (the user atom table maintained by win32k for the session) holds globally registered strings — window class names, clipboard format names beyond the predefined set, window property names, and application-registered atoms.
- Local atom tables (per-process, user-mode in the ordinary atom APIs) serve single-process needs.

Security notes are modest but real: the global table is a shared, finite, session-scoped resource — an
attacker process that floods it can deny service to other processes registering class or format names; and
because class names and clipboard formats are looked up by atom, cross-process confusion about which string an
atom denotes has historically been a source of subtle bugs rather than headline exploits. Treat atoms as
shared namespace hygiene: register what you need, delete what you registered (`GlobalDeleteAtom`), and never
assume an atom you did not create denotes what you hope.

#### Desktop heap

Each desktop has a *desktop heap*: a reserved region of session space from which win32k allocates the memory
for USER objects associated with that desktop — window structures and their associated data. Its properties
drive real operational behaviour:

- The heap is finite and sized by configuration (the well-known `SharedSection` value under the Windows subsystem configuration in the registry, whose fields size the system-wide and per-desktop heaps).
- Exhaustion manifests as a distinctive failure mode: windows fail to create, applications fail to start or to open dialogs, with errors that look unrelated to memory — because the scarce resource is this specific heap, not general RAM.
- Because the heap is per-desktop, creating many desktops (or many window stations with desktops) is a resource decision; services that create interactive desktops carelessly can starve the interactive desktop.
- From the security side, desktop heap allocations are kernel allocations in session space: corruption of heap-resident USER objects is the standard consequence of USER-subsystem memory bugs, and the heap's layout predictability has factored into historical exploitation techniques.

### Win32k attack-surface reduction

No part of the Windows kernel has been the subject of a more sustained reduction programme than win32k. The
logic is forced: the code is large, legacy-rich, and historically reachable from every process including
sandboxed renderers — which made win32k bugs the standard second stage (sandbox escape / privilege escalation)
after a browser or document-parser compromise. The programme has four main moves.

#### Move one: win32k syscall filtering

The decisive mitigation is simply not being able to call win32k.

- A process mitigation policy — set through the process mitigation APIs (`SetProcessMitigationPolicy` with the `ProcessSystemCallDisablePolicy` family) and exposed to job and sandbox frameworks — includes `DisableWin32kSystemCalls`.
- The policy corresponds to the `Win32kSystemCallDisablePolicy` setting in the underlying process-mitigation option set. When it is set for a process, the kernel blocks that process's threads from issuing win32k (shadow-SSDT) system calls: a thread that attempts one fails the call instead of entering win32k.
- A process that enables the policy must therefore not need a GUI: it cannot create windows or use GDI through the kernel path. Broker-style architectures fit naturally — a sandboxed worker process does computation with no win32k access, while a separate, more privileged broker process owns the window.
- Chromium's sandbox famously adopted this for renderer processes, and Microsoft's own sandboxed components (browser renderers, certain Office and PDF surfaces, and other content parsers) followed the same pattern. The effect on the bug economy was direct: an entire class of "renderer compromise plus win32k bug equals SYSTEM" chains lost its second link for those processes, and attackers had to spend rarer bugs elsewhere.

Practical notes:

- The policy is one-way for the process lifetime in practice: it is set early, before the process loads GUI-dependent code, and cannot be treated as a toggle.
- It interacts with thread conversion: a process that never makes a win32k call never converts its threads to GUI threads, which also removes the per-thread GUI state as a target.
- It does nothing for processes that genuinely need a desktop — which is most interactive applications — so it complements, and never replaces, fixing win32k itself.

#### Move two: font parsing leaves the kernel — the UMFD case study

Font parsing is the cleanest case study of the second move: take a dangerous parser out of win32k entirely.

**The problem.** Fonts are complex programs as much as data: TrueType and OpenType contain bytecode hinting
instructions, intricate table structures, and — in colour and variable fonts — layered graphics descriptions.
Historically, significant parts of font parsing and rasterisation ran in kernel mode inside win32k, reachable
by any process that could get a font loaded and text drawn. Font bugs were correspondingly prized: remotely
delivered font data (a web page, a document) could reach a kernel parser.

**The move.** Beginning in the Windows 10 era, Microsoft relocated user-mode font work into a dedicated,
sandboxed user-mode process:

- `fontdrvhost.exe` — the User Mode Font Driver (UMFD) host — runs the font driver components (`fontdrv` / the font driver stack) in user mode, in a restricted context, one host per session context as needed.
- The font drivers themselves are packaged as user-mode driver components under the UMFD framework rather than as kernel code paths inside win32k.
- When an application loads a font and draws text, the requests that need the font driver's parsing and rendering logic are brokered to the font driver host over the subsystem's internal channels; win32k keeps the GDI coordination role but the intricate parsing of font file bytes happens in the sandbox.
- The host runs with reduced privileges and no direct need for the caller's data beyond the font operation, so a parser compromise lands in a low-privilege, disposable process rather than in the kernel.

**Why it is the model case.** Nothing about the font file format became safer. The *consequence* of a font bug
changed category: from kernel privilege escalation to the compromise of a sandboxed helper that the system can
restart. That is the template the whole reduction programme follows — identify the parser or subsystem whose
inputs are attacker-shaped, and change where it runs before trying to make it perfect.

Companion examples of the same template, at family level:

- Print driver processing has progressively moved out of the kernel spooler path into user-mode and isolated driver models, for the same reason (print data and drivers were a recurring kernel and SYSTEM-service bug source).
- GDI's own most dangerous historical paths have been progressively constrained, with some rendering work handled in user mode through the client-side GDI/DirectWrite stack rather than in win32k.

#### Move three: make the remaining surface harder to use

For the win32k surface that must stay, the programme adds friction:

- **Handle and object hardening** — stricter validation of handle generation values, object types, and reference counting in the paths research had shown to be weak.
- **Null-page and allocation defences in the kernel generally** (covered elsewhere in this file) raise the cost of converting a win32k memory bug into controlled execution.
- **CFG and related control-flow mitigations** applied to win32k components raise exploitation cost for the bugs that remain.
- **Reduced default reachability** — services and sandboxed contexts increasingly run in configurations (session 0 isolation, restricted tokens, the syscall filter above) that never touch win32k at all.

#### Move four: keep fixing it — and measure honestly

Win32k and its sibling graphics components still appear regularly in monthly security updates; the reduction
programme changed the *rate and reachability*, not the existence, of bugs. The honest summary for a skill
file:

| Claim | Status |
| --- | --- |
| Win32k is no longer reachable from well-built sandboxes | True, by syscall filtering |
| Font parsing no longer runs in the kernel | True, by the UMFD move |
| Win32k bugs no longer matter | False — every interactive process still reaches it |
| A win32k bug is automatically a kernel compromise | Historically near-true; today it is the start of an exploitation problem, not the end of one |

#### Choosing IPC and GUI exposure: a decision checklist

For a developer or reviewer applying this section:

1. Does this component need local IPC at all — and if so, ALPC via local RPC (identity, ACLs, runtime support) or a hand-rolled pipe protocol (full validation burden on you)?
2. What is the descriptor on the port or pipe, and does creation use first-instance semantics so squatting is detected?
3. Where does the server impersonate, where does it revert, and is any privileged action taken outside the impersonated region?
4. If sections or shared memory are involved, where is the copy-out point, and can the peer still write after it?
5. If this process parses hostile content, is win32k disabled for it — and if it needs fonts or printing, is that work brokered to the sandboxed hosts rather than done in-process?
6. Are window messages, clipboard, or COM activation crossing a trust boundary in this design — and if so, which specific mechanism (UIPI level, message filter, AppID ACL) is the wall?

#### References for this section

- Russinovich, Solomon, Ionescu, *Windows Internals* (7th edition, Parts 1 and 2) — chapters and sections on ALPC, the Win32 subsystem, session space, and win32k.
- Microsoft Learn — *Application Local Procedure Call (ALPC)* documentation family and the Windows driver/internal documentation on ports and LPC/ALPC history.
- Microsoft Learn — *Named Pipes* documentation family under Win32 API: `CreateNamedPipe`, `ConnectNamedPipe`, `ImpersonateNamedPipeClient`, pipe modes, and pipe security and access rights.
- Microsoft Learn — *Process Mitigation Options* and `SetProcessMitigationPolicy` documentation, including the system-call disable policy for Win32k.
- Microsoft Learn — *User Interface Privilege Isolation* and the `ChangeWindowMessageFilterEx` documentation family.
- Microsoft Learn — *Mailslots*, *File Mapping*, and *COM* activation / AppID security documentation families.
- James Forshaw (Google Project Zero) — public ALPC research write-ups and talks, including the Project Zero blog material on Windows ALPC internals and privilege-escalation bug classes.
- Chris Paget — the 2002 "Exploiting design flaws in the Win32 API for privilege escalation" (shatter attack) write-up.
- Recognised researcher write-ups on Windows ALPC and win32k internals from the Project Zero blog and the wider Windows internals research community (handle-table, shadow SSDT, and session-space analyses).

## Deep dive: the kernel visibility surface — callbacks, ETW and PatchGuard

The rest of this skill treats the kernel mostly as something to protect:
Virtualization-Based Security (VBS) isolates secrets, Hypervisor-Enforced
Code Integrity (HVCI) constrains what code may execute, and Credential
Guard moves credential material out of the normal kernel's reach. This
section answers the complementary question: once code is running, how do
defenders *see* what the kernel and the processes under it are doing?

Windows does not give defenders a single telemetry pipe. It gives them a
surface made of several distinct mechanisms, each designed at a different
time, for a different consumer, with different trust assumptions:

- **Kernel callbacks** — synchronous, in-kernel notification routines that
  a signed driver registers for events such as process creation, thread
  creation, image loading, handle operations, and registry operations.
  They run in the context of the operation itself, which makes them both
  powerful (some can influence the outcome) and dangerous (a bug is a
  bugcheck, and latency is added to a hot path).
- **Event Tracing for Windows (ETW)** — an asynchronous, buffered logging
  infrastructure that spans kernel and user mode. Providers publish
  structured events; sessions collect them; consumers read them in real
  time or from files. ETW is optimized for volume and for being cheap
  when nobody is listening.
- **PatchGuard (Kernel Patch Protection, KPP)** — not a telemetry
  mechanism at all, but a self-integrity mechanism that periodically
  verifies that a defined set of kernel structures and code regions has
  not been modified. It exists because the callback and ETW surfaces are
  only trustworthy if the kernel structures underneath them have not been
  quietly rewritten.

Understanding defence in depth on Windows means understanding how these
three layers compose. A process-creation callback tells an endpoint
sensor that a process exists, synchronously, before its initial thread
resumes. An ETW provider tells a collector, asynchronously, that a
suspicious memory operation occurred against a protected process. A
minifilter tells a file-system filter what was written to disk.
PatchGuard, in the background, makes it harder for an attacker who has
already achieved arbitrary kernel write to silently remove the first
two from the picture by patching them out.

None of these mechanisms is complete. Each has documented limits, each
has a documented tamper surface, and each was designed under compatibility
constraints that a purely security-driven design would not have accepted.
This section goes through them one by one, then assembles them into a
visibility matrix that a detection engineer can actually use: for a
given attacker action, which surface sees it, at what fidelity, and
what blinds that surface.

### The callback economy: why callbacks exist at all

Before Windows Vista, a driver that wanted to know when a process was
created had unattractive options: hook the system service table, poll
process lists, or patch kernel functions. All three were fragile, all
three broke across service packs, and all three were indistinguishable
in technique from what rootkits did. Microsoft's response, developed
across the XP x64, Server 2003, and Vista era, was to publish supported
notification interfaces: if the platform offers a legitimate way to be
notified, legitimate vendors have less reason to hook, and the platform
can reserve hooking as a signal of malice.

That bargain — supported visibility in exchange for not patching the
kernel — is the foundation of the modern Windows security ecosystem.
Antivirus, EDR, DLP, application-control, and forensic products are all
built substantially on top of it. Three properties of the bargain matter
for everything that follows.

First, callbacks are a **privilege of signed kernel code**. With the
exception of ETW consumers and a few user-mode notification mechanisms,
everything in this section requires a driver, and since the x64 driver
signing policy, that driver must carry a valid signature chain. The
visibility surface is therefore gated by the same code-signing policy
that gates kernel code execution generally.

Second, callbacks are **synchronous and ordered**. When multiple drivers
register for the same event, they are invoked in a defined order —
registration order for most process/thread/image routines, and an
explicit numeric *altitude* order for object callbacks, registry
callbacks, and minifilters. Ordering is not an implementation detail:
for surfaces that can modify an operation (strip a handle right, block
a registry write, deny a file operation), the order determines whose
decision is applied first and whose view of the operation is pre- or
post-modification.

Third, callbacks are **narrow by design**. Each registration routine
exposes exactly the event family it was built for, with a fixed
information structure. A process-creation callback does not see file
writes. An image-load callback does not see handle opens. There is no
general-purpose "notify me about everything" kernel hook, deliberately:
a general hook would be a general interception point, and Microsoft has
consistently refused to support one. Defenders who want a complete
picture must register for many surfaces and correlate — which is why
real EDR drivers are large, and why gaps between surfaces are where
detection engineering actually happens.

A note on terminology used throughout this section. A callback is
described as *notify-only* if it can observe but not change the outcome
of the operation, and as *interposing* if it can modify, strip, or fail
the operation. Notify-only surfaces are pure telemetry. Interposing
surfaces are enforcement points, and they attract correspondingly more
attacker interest, because disabling or abusing them changes what is
*allowed*, not merely what is *recorded*.

### Process creation callbacks: PsSetCreateProcessNotifyRoutineEx

The process creation callback is the anchor event of endpoint
telemetry. Almost every higher-level reconstruction — process trees,
parent-child lineage, command-line analysis, ancestry-based detection —
starts here.

#### Registration and generations

There are three generations of the interface, and the differences
between them are instructive:

- `PsSetCreateProcessNotifyRoutine` is the legacy form. Its callback
  receives a process ID, a parent process ID, and a boolean indicating
  creation versus termination. It carries no command line, no image
  information, and no ability to influence creation. It remains
  supported for compatibility but is insufficient for modern detection.
- `PsSetCreateProcessNotifyRoutineEx` is the form every modern sensor
  uses. Its callback receives a pointer to a `PS_CREATE_NOTIFY_INFO`
  structure on creation, which is where the value lives.
- `PsSetCreateProcessNotifyRoutineEx2` extends registration so that a
  single routine can be registered for additional notification types
  beyond process create/exit, selected by a type parameter. It reflects
  a gradual consolidation of the notify-routine family rather than a
  change to the creation payload itself.

Removal uses the same registration routine with a remove flag; a driver
that fails to deregister on unload leaves a dangling function pointer
in a kernel list, which is a reliability bug of the first order. The
kernel caps the number of registered process-creation callbacks at a
fixed system limit, which makes the callback list a finite resource —
a fact that matters both for product coexistence and for the
callback-removal techniques discussed later.

#### What PS_CREATE_NOTIFY_INFO reports

On a creation notification, the `PS_CREATE_NOTIFY_INFO` structure gives
the callback, as a group, the following:

- The **size** of the structure itself, so the kernel can extend it in
  later releases without breaking older drivers that check the size
  before reading newer fields.
- A **flags** field, parts of which indicate, for example, whether the
  creation information describes a subsystem process.
- The **parent process ID** and the **creating thread ID** — note that
  the creating thread identifies the thread that created the process,
  which is not necessarily in the parent process in the intuitive sense
  when creation is brokered by a service.
- The **file object** and **file name** for the image being executed,
  allowing the sensor to correlate the process with the exact file on
  disk, including device-path forms of the name.
- The **command line** as a counted Unicode string — the single most
  analytically valuable field, and the one most often abused in
  detection content, because the command line is fully controlled by
  the creator and is trivially spoofed as evidence of intent.
- A writable **creation status** field. This is what makes the Ex form
  interposing rather than notify-only: a callback can set the status
  to a failure code to block the process from being created. This is
  the mechanism application-control products use to veto execution from
  kernel mode.

On a termination notification, the callback receives the exiting
process's ID through the same routine with a null creation structure;
exit telemetry is how sensors close out process lifetimes, reap
per-process state, and emit the "process exited" event that SIEM
content often correlates against.

#### Documented limits and common misunderstandings

Several limits are documented or follow directly from where the
callback sits in process creation:

- The callback fires as part of process object creation. It does not,
  by itself, tell the sensor what the process *does* afterwards; a
  sensor that registers only for process creation is blind to
  injection, file activity, and network activity by construction.
- The command line and image name describe the *request* to create the
  process. Techniques that create a process in a suspended state and
  then replace its image content in memory (the family generically
  called process hollowing) still produce a perfectly ordinary
  creation callback for the original image. The callback is accurate;
  the inference "this process is running that image's code" is what
  fails, and closing that gap is the job of other surfaces — image
  loads, thread callbacks, and ETW memory-operation events.
- Parent PID is the creator at the time of creation and is attacker-
  influenceable through documented creation attributes that let a
  caller select a different parent process handle. Lineage is a useful
  heuristic, never a proof. Detection content that treats parent-child
  relationships as ground truth will both miss spoofed-parent attacks
  and false-positive on legitimate brokered creation by services,
  installers, and job objects.
- Blocking via creation status is powerful and therefore risky: a
  callback that blocks a critical system process during boot can render
  the machine unbootable. Microsoft's guidance and the Early Launch
  Anti-Malware (ELAM) framework exist partly to discipline exactly this
  decision during the boot phase.

A minimal registration, stripped of error handling, looks like this in
shape — the point is the symmetry of register and remove, and the
driver's obligation to keep the callback resident for as long as it is
registered:

```c
// Register (DriverEntry or a controlled initialization path)
status = PsSetCreateProcessNotifyRoutineEx(OnProcessNotify, FALSE);

// Remove (driver unload path) — mandatory before the image leaves memory
status = PsSetCreateProcessNotifyRoutineEx(OnProcessNotify, TRUE);
```

### Thread creation callbacks: PsSetCreateThreadNotifyRoutine

If the process callback answers "what is running", the thread callback
answers "what is executing, and where did this execution begin". Thread
creation is the event that makes remote-thread injection visible as a
first-class signal rather than an inference.

#### What the callback reports

A routine registered with `PsSetCreateThreadNotifyRoutine` is invoked
on thread creation and thread termination. On creation it receives,
as a group:

- The **process ID** in which the thread is being created.
- The **thread ID** of the new thread.
- A **create** boolean distinguishing creation from termination.

Crucially, the callback can determine whether the thread is *remote*:
by comparing the process in which the callback is currently running
(the creator's context) with the process that owns the new thread, a
sensor can identify that a thread was created in a different process
than the one that requested it. Cross-process thread creation is a
normal operating-system event — debuggers, the Windows subsystem, and
various system services do it — but it is also the final common step
of most classic injection chains, which is why the signal is valuable
*in combination* and noisy in isolation.

The callback itself is notify-only. It cannot veto thread creation.
Its value is correlation: a remote thread creation, into a process
that the creator had previously opened with a handle carrying memory
write and thread-creation access, preceded by a memory allocation and
write in the target, is a chain. Each link in that chain is visible to
a different surface, and the thread callback is the link that converts
"suspicious memory operations" into "execution has begun".

#### The non-maskable variant

`PsSetCreateThreadNotifyRoutineEx` allows registration with a type
parameter; one of the types requests **non-maskable** thread
notifications. A non-maskable callback is invoked even in contexts
where ordinary thread notifications are masked during certain phases
of thread creation and termination. The practical consequence is
completeness: sensors that build per-thread state and cannot tolerate
missed create/exit pairs — for example, sensors that track thread
start addresses or maintain call-stack attribution — use the
non-maskable form so that their bookkeeping cannot silently desync.

The start address of a thread is itself a detection primitive. A
sensor examining a newly created remote thread can inspect its start
address and ask whether that address lies inside a legitimately loaded
image, inside privately allocated memory, or inside a region whose
protection was recently changed to executable. None of that comes from
the callback payload alone; the callback is the trigger that tells the
sensor *when* to look, synchronously, before the thread has had a
chance to do much work. Timing is the product: a notification that
arrives after the injected code has run, cleaned up, and exited is
forensically interesting but operationally late.

#### Limits

- Thread creation volume is enormous. Interactive processes create and
  destroy threads constantly. A callback that does non-trivial work per
  thread will measurably slow the system; production callbacks are
  ruthlessly optimized, typically recording minimal identifiers and
  deferring analysis to a work item or a user-mode service.
- The callback reports creation, not intent. Thread pools, asynchronous
  I/O completion, .NET and Java runtimes, and browsers all create
  threads at rates and in patterns that defeat naive threshold rules.
- A thread created by the kernel or by a process acting on behalf of
  the system can be difficult to attribute to an ultimate initiator;
  attribution is a correlation problem across surfaces, not a field in
  a structure.

### Image load callbacks: PsSetLoadImageNotifyRoutine

The image load callback completes the execution triad: processes,
threads, and the code that is mapped to run in them. A routine
registered with `PsSetLoadImageNotifyRoutine` is notified whenever an
executable image — a process's main executable, a DLL, a kernel driver,
or another mappable image — is loaded and mapped into memory.

#### What the callback reports

The callback receives, as a group:

- The **full image name**, in a counted Unicode string, typically in
  device-path form, identifying the file backing the image.
- The **process ID** into which the image is being loaded — zero when
  the image is being loaded into kernel space, which is how this
  callback doubles as a driver-load notification for sensors that do
  not separately enumerate drivers.
- An **image info** structure describing properties of the load: the
  image base address, the image size, and a set of property flags
  indicating, among other things, whether the image is being mapped
  as data rather than executed, whether it is a system image, and
  extended properties in the extended-info form of the structure
  (such as signature-related information where available).

Because the notification occurs when the image is mapped, it fires for
loads performed by the loader through ordinary means. It is the
canonical source for "DLL X loaded into process Y" telemetry, which
underpins detections for search-order hijacking, side-loading, and
unsigned-module introduction into sensitive processes.

#### Limits that shape detection

- **Mapped-as-data versus executed.** The image-info properties exist
  precisely because not every mapping is an execution event. Resources,
  memory-mapped file views of PE files for inspection, and certain
  loader operations map images without running them. Treating every
  image-load event as "code ran" overstates the evidence.
- **Manual mapping is invisible to it.** Code that an attacker copies
  into memory byte by byte and executes without using the image loader
  never produces an image-load notification, because no image was
  loaded in the operating system's sense. The absence of an image-load
  event for executing code is itself a signal — but only to a surface
  that examines thread start addresses or memory regions, not to the
  image callback.
- **Name trust.** The image name is the name of the file as presented
  to the loader. It is strong evidence of what was mapped, but a sensor
  that needs to know *what the bytes are* must hash or verify the
  signature itself; name-based allow-listing alone is a known weak
  control.
- Like thread callbacks, image-load callbacks are notify-only. They
  cannot block a load. Enforcement against unwanted drivers or modules
  belongs to code-integrity policy (HVCI, the vulnerable-driver block
  list, and signature requirements), not to this callback.

Together, the three notify families give a sensor a skeleton of
execution: process created, image mapped, thread started. Everything
else in this section adds flesh — or protects the skeleton from being
quietly removed.

### Object callbacks: ObRegisterCallbacks and handle protection

Process, thread, and image callbacks observe *events*. Object callbacks
observe *access*. Registered with `ObRegisterCallbacks`, they are
invoked whenever a handle to a process or thread object is about to be
created or duplicated, and they can modify the access that handle will
carry. This is the mechanism behind one of the most consequential
defensive behaviours on modern Windows: preventing arbitrary processes
from obtaining powerful handles to sensitive processes such as LSASS.

#### Registration shape

A driver builds an `OB_CALLBACK_REGISTRATION` structure describing,
as a group:

- The **version** of the registration structure.
- A list of **operation registrations**, one per object type of
  interest (`PsProcessType` for processes, `PsThreadType` for
  threads). Each operation registration names the operations to be
  called back on — handle creation, handle duplication, or both —
  and supplies a **pre-operation** callback and optionally a
  **post-operation** callback.
- An **altitude** string, discussed below.
- A registration **context** passed back to the callbacks.

`ObRegisterCallbacks` returns a registration handle that must later be
passed to `ObUnRegisterCallbacks` before the driver unloads. In
practice, object callbacks for process protection are a capability of
properly signed drivers, and the operating system additionally requires
that the registering image opt in through the appropriate linker
characteristics for the pre-operation callback to be honoured for
handle stripping.

#### Pre-operation information and stripping

The pre-operation callback receives an `OB_PRE_OPERATION_INFORMATION`
structure describing, as a group:

- The **operation** (handle create or handle duplicate).
- The **object** being accessed — a pointer to the target process or
  thread object, from which the target's process ID can be obtained.
- The **handle parameters** for the operation. For a creation, this
  includes the **desired access** the requester asked for and the
  **original desired access**; for a duplication, the source and target
  information and the access being carried across.
- A **call context** and a parameters block through which the callback
  communicates modifications back.

The callback's enforcement power is exercised by *editing the granted
access*: it can clear bits from the desired access before the handle
is created. The classic application is a protected process's own
driver, or a security product, stripping access rights such as the
ability to write the target's memory, create threads in it, duplicate
its handles, or read its memory, when the requester is not on an
allow-list. The handle is still created — the requester does not
necessarily receive an error — but it arrives neutered: attempts to
use the stripped rights fail with access denied at the point of use.

This design has a subtle and important consequence for detection. A
sensor that only logs handle *creation* sees a successful open and may
infer capability the requester never actually had. Correct telemetry
records the *resulting* access mask after all pre-operation callbacks
have run, which is why the post-operation callback and the distinction
between desired and granted access matter analytically.

A conceptual view of the stripping decision, at the level a detection
engineer needs it:

| Question the callback asks | Typical source of the answer |
|---|---|
| Who is requesting? | The requesting process object / PID, its signer, its protection level |
| What is the target? | The target process object / PID, its protection level |
| What access is desired? | The desired-access field of the pre-operation parameters |
| Is this requester trusted for this target? | Product policy: signer allow-lists, protection-level comparison |
| What should remain? | Desired access with sensitive bits cleared, or unchanged if trusted |

#### Altitude ordering

Object callbacks are invoked in **altitude** order. An altitude is a
string containing a decimal number, allocated to vendors by Microsoft
on request, in the same conceptual family as minifilter altitudes.
Higher-altitude callbacks run earlier on the pre-operation path. The
purpose is deterministic composition: when an anti-malware product, a
DLP product, and the protected process's own component all strip
handles, the order in which they see and modify the requested access
must be predictable and must not depend on load order accidents.

Altitude allocation is also a governance mechanism. Because altitudes
are assigned rather than chosen freely, a random driver cannot simply
declare itself above the security products. This pattern — the
platform as registrar of ordering — recurs in registry callbacks and
minifilter load-order groups, and it is one of the quieter ways
Microsoft keeps the callback economy orderly.

#### Protected Process Light interplay

Object callbacks do not exist in a vacuum; they compose with the
**Protected Process Light (PPL)** model. A process running at a PPL
protection level already receives platform-enforced handle restrictions:
processes at a lower protection level, or with an untrusted signer at
the same level, cannot obtain handles with sensitive access rights to
it, regardless of callbacks. LSASS running as PPL (the LSA protection
setting) is the canonical case.

The interplay to understand is one of *layers*:

- PPL is a platform rule, evaluated by the kernel based on protection
  levels and signers. It needs no third-party driver.
- Object callbacks are a policy rule, evaluated by whichever drivers
  registered them. They can protect processes that are not PPL —
  including a security product's own user-mode service — and they can
  apply finer-grained policy than the platform rule (for example,
  allowing a specific signed management tool while denying everything
  else).
- Credential Guard, covered elsewhere in this skill, removes the
  secret material from LSASS altogether, which changes the value of a
  handle even if one is obtained.

Attackers therefore face a stack: defeat PPL (for example by running
at an equal or higher protection level, which generally requires
kernel code or a suitably signed component), defeat the object
callbacks (by removing or bypassing the registering driver), or avoid
handles entirely (by operating from kernel mode, where handles are
irrelevant). The detection opportunity is that each of those moves is
itself visible on some other surface — a driver load, a callback
removal attempt against a protected driver, or a suspicious handle
request that was stripped and then retried.

#### Limits

- Object callbacks cover process and thread objects (the registration
  model is generic, but these are the types of defensive significance,
  and the platform restricts which object types can be registered by
  ordinary drivers). They do not observe file, registry, or token
  handle operations; those have their own surfaces.
- A callback can only strip access on operations that pass through
  handle creation or duplication. Code already running *in* the kernel
  does not need a handle to touch a process object; object callbacks
  are a user-mode-access control, not a kernel-integrity control.
- Stripping is a policy decision made synchronously on a very hot
  path — every process handle open on the system. Callbacks must be
  fast, must not block, and must be conservative with kernel resources,
  or the product becomes the outage.

### Registry callbacks: CmRegisterCallbackEx as a monitoring surface

Persistence on Windows overwhelmingly touches the registry: Run and
RunOnce keys, service registrations, image file execution options,
Winlogon values, COM hijacking points, and hundreds of softer
configuration locations. The registry callback is the kernel surface
that makes those writes — and reads, and many other operations —
visible and, where needed, blockable.

#### Registration and operation classes

A driver registers with `CmRegisterCallbackEx`, supplying a callback
routine, an altitude string (again, allocated ordering, here within the
registry callback namespace), a driver object and device-object-related
registration context, and receiving a registration cookie that
identifies the registration for later unregistration with
`CmUnRegisterCallback`. The legacy `CmRegisterCallback` form exists but
lacks the altitude and context discipline of the Ex form and is not
what modern products use.

The callback is invoked with a notification class drawn from the
`REG_NOTIFY_CLASS` enumeration. The classes are numerous; grouped by
purpose, they cover:

- **Key operations** — create, open, delete, rename, enumerate, query
  and set security, load, unload, restore, and save of keys.
- **Value operations** — set, delete, and query of values, including
  the multiple-value variants.
- **Handle and transaction operations** — close of key handles, and
  the transacted-registry operation classes for drivers that
  participate in registry transactions.

For each class, the callback can be invoked in a **pre-notification**
phase (before the operation is performed, with the ability to
influence it) and a **post-notification** phase (after it, with the
result available). The argument structure supplied to the callback
depends on the class; as a group, the pre-operation structures carry
the object or key path context, the value name and data for a set
operation, and a status field the callback can set to take ownership
of the operation's outcome. Returning the designated "bypass"-style
status from a pre-notification tells the configuration manager that
the callback has handled the operation; setting a failure status
blocks the write. That is how a self-defence or tamper-protection
component prevents other code from deleting its own service key or
overwriting its configuration values.

#### What defenders actually do with it

- **Persistence hunting at the source.** A set-value operation against
  a known autostart location, correlated with the calling process from
  the process callback, is a high-fidelity persistence event — far
  stronger than periodically scanning the key's contents, because the
  callback captures *who* wrote it and *when*, including writes that
  are deleted moments later.
- **Self-protection.** Security products protect their own keys:
  service configuration, quarantine settings, and policy stores. A
  pre-notification callback that fails unauthorized set/delete
  operations against those keys converts "attacker deletes the AV's
  configuration" from a trivial step into one requiring kernel access.
- **Hiding and virtualization (rare, specialized).** Because a
  pre-callback can complete an operation itself, the mechanism can be
  used to present modified views of registry content. Legitimate uses
  exist in compatibility and sandboxing products; the same capability
  in an attacker's driver is a classic rootkit behaviour, which is why
  the set of drivers registering registry callbacks is itself an
  inventory worth auditing.

#### Limits

- The registry is *busy*. Query and enumeration classes fire at rates
  that make naive logging self-defeating; production implementations
  filter by key path, operation class, and calling process before
  recording anything, and accept that the filtered-out majority is a
  deliberate blind spot chosen for performance.
- A callback sees operations that go through the configuration
  manager. Direct manipulation of hive files on disk bypasses the
  registry API entirely — it is a file operation, visible (if at all)
  to the minifilter surface, and it generally requires the hive to be
  offline or the attacker to work at the raw-file level. Offline hive
  editing from another OS instance is outside every in-OS surface in
  this section.
- Path representation needs care. Key paths in callbacks can appear in
  object-manager forms that must be normalized before they can be
  compared with the familiar `HKLM\...` notation used in detection
  content; mismatched normalization is a common, mundane cause of
  missed detections.

### Minifilter callbacks: the file-system surface, briefly

File-system visibility belongs primarily to the I/O discussion in this
skill, so this section covers the minifilter only as it completes the
visibility picture, without repeating the I/O model.

A **minifilter** driver registers with the Filter Manager
(`FltRegisterFilter`) and declares, in its registration, which I/O
operations it wants pre-operation and post-operation callbacks for:
creation, reads, writes, cleanup, close, directory control, file
information changes, and others. The Filter Manager owns the I/O
request packet mechanics and calls each minifilter in **altitude**
order — the same allocated-altitude governance as object callbacks,
here within defined load-order groups (for example, the anti-virus
group) that also determine the minifilter's position in the stack at
boot.

For visibility purposes, three properties matter:

- **Pre-operation callbacks can deny or modify.** A minifilter can
  complete an operation with an error (blocking a write to a protected
  file), redirect it, or pend it for scanning. This is the enforcement
  point behind on-access scanning: the create operation for a file
  being executed or written is held while the filter decides.
- **Post-operation callbacks see results.** They observe what actually
  happened, including the final status and, for writes, what was
  written, which is what ransomware-behaviour detection consumes: a
  process rapidly creating, writing high-entropy content to, and
  renaming many files is a minifilter-visible pattern before it is
  anything else.
- **The surface sees file I/O, not intent.** Reads and writes by
  backup software, indexers, compilers, and ransomware overlap heavily
  in shape. Minifilter telemetry is high-volume and low-semantic-value
  until correlated with process and thread context — which is why the
  Filter Manager supplies the ability to query the requesting process
  and thread, and why real products fuse minifilter events with the
  process tree built from process callbacks.

The tamper note, stated once here and developed under ETW and
PatchGuard below: a minifilter's protection of files depends on its
position in the stack and on the integrity of the Filter Manager's
registration lists. Attackers with kernel write do not need to defeat
the scanning logic if they can detach, unload, or sit below the
filter — and defenders counter by protecting the filter's own driver
and service configuration (registry callbacks), watching driver loads
(image callbacks), and relying on code-integrity policy to keep
untrusted filters out in the first place. The surfaces defend each
other; that interdependence is the architecture, not an accident.

### Windows Notification Facility: state names, publishers, subscribers

The Windows Notification Facility (WNF) is the least familiar surface
in this section and the one most often misdescribed, so precision
matters. WNF is a kernel-managed, publish-subscribe mechanism for
named pieces of state, introduced in Windows 8 and used extensively by
Windows itself to decouple components that need to react to system
state changes: network connectivity, user presence, power state,
shell state, servicing state, and many others.

#### The model

- A **state name** identifies a WNF state. State names are 64-bit
  values with an internal structure that encodes properties of the
  state, including its scope. Scopes distinguish, among others,
  machine-wide states, per-user states, per-session states, and
  persistent versus volatile lifetimes. Some state names are
  well-known and stable across boots; others are created dynamically.
- A **publisher** updates a state's data with a new value and a
  monotonically advancing change stamp. Publishing is how a component
  announces "this aspect of the world is now like this".
- A **subscriber** registers interest in a state name and is called
  back (through user-mode or kernel-mode subscription APIs, depending
  on the consumer) when the state's data changes. Subscribers can also
  read the current value of a state directly, subject to the state's
  security descriptor.
- Each state carries a **security descriptor** that governs who may
  read it, who may publish to it, and who may subscribe. WNF is not a
  free-for-all broadcast bus; well-chosen descriptors are what keep a
  sensitive state (for example, one carrying user-specific data) from
  being readable by arbitrary processes.

In user mode, WNF is reached through functions exported by `ntdll`
(such as the `NtUpdateWnfStateData` and `NtQueryWnfStateData` native
functions and their subscription counterparts); in the kernel,
components publish and subscribe through the kernel's WNF support.
The public documentation surface is thin compared with ETW or the
callback families — WNF was built as an internal Windows mechanism
first — and much of the detailed public understanding comes from
researcher reverse engineering of the kernel implementation and of
the state names Windows components use.

#### Why both sides study it

Defenders study WNF for three reasons. First, **coverage**: many
system behaviours that detection content cares about — logon state
changes, network profile changes, device arrival patterns surfaced
through WNF states — are announced through WNF before or instead of
appearing on more familiar surfaces. Second, **integrity**: because
Windows components trust WNF states, a publisher that can write to a
state it should not be able to write to can influence the behaviour of
every subscriber; auditing which states exist, what their descriptors
allow, and which processes publish to them is a genuine attack-surface
review exercise. Third, **detection of abuse**: research has
demonstrated WNF's use as a covert signalling and trigger mechanism —
a process can wait silently on a state change as its trigger instead
of polling or opening conspicuous handles — so a subscriber inventory
is of forensic interest on a compromised machine.

Attackers and red teams study WNF for the mirror-image reasons: it is
a documented-in-effect, little-monitored channel for cross-process
signalling, state storage, and event triggering that most telemetry
pipelines do not collect at all. A WNF subscription does not create a
process, load an image, open a sensitive handle, or write a file; on
the visibility matrix later in this section, WNF activity is close to
a blank row for most products. That asymmetry — heavily used by the
OS, lightly collected by defenders — is precisely why it belongs in a
visibility survey even though it is not, strictly, a telemetry
mechanism. It is part of the kernel's *observable behaviour surface*:
things a thorough defender should know exist, even where collection
is immature.

A discipline note: WNF state names and the data formats of individual
states are largely undocumented and version-sensitive. Detection or
tooling built on a specific state name must be validated per Windows
build, and claims about what a given state "means" should be treated
with the same scepticism as any undocumented-structure claim.

### ETW architecture: providers, sessions, consumers

Event Tracing for Windows is the operating system's general-purpose,
high-performance event infrastructure. It predates the modern EDR era
(it originates in the Windows 2000 period) and was designed for
performance tracing first and security telemetry second — a heritage
that explains both its strengths (it is extraordinarily cheap when
disabled, and fast when enabled) and its weaknesses as a security
boundary (it was not originally designed to resist the process it is
tracing).

#### The four roles

- **Providers** are the components that emit events. A provider is
  identified by a GUID and registers with ETW — in modern code through
  `EtwRegister` in the kernel or `EventRegister` in user mode, often
  via a manifest or TraceLogging. A provider declares **keywords**
  (bit flags that categorize events, so consumers can subscribe to
  subsets such as "audit" or "operational"), **levels** (a verbosity
  scale from critical through verbose), and event descriptors that
  give each event an ID, a version, a channel, an opcode, and a task.
  The provider decides, at emission time, whether any session is
  listening for that keyword/level combination, and skips the work of
  formatting the event if none is — this is the "cheap when disabled"
  property, implemented through enablement state the provider checks
  before logging.
- **Controllers** start and stop trace **sessions** and configure what
  they collect. `logman`, `xperf`/Windows Performance Recorder, the
  `tracert`-era tooling, and programmatically the `StartTrace`,
  `EnableTraceEx2`, and `ControlTrace` APIs are all controllers in
  this sense. A controller enables one or more providers *into* a
  session, selecting keywords and level per provider.
- **Sessions** (also called logger sessions) are the kernel-managed
  collection points. A session owns a set of **buffers** — per-processor
  buffers managed by the ETW runtime — into which providers write
  events. Buffering is what makes ETW fast (providers append to a
  local buffer rather than performing I/O) and what makes it lossy
  under pressure (if consumers do not drain buffers fast enough,
  events are dropped and the session records that loss; ETW telemetry
  is explicitly not guaranteed delivery). Sessions can be **real-time**
  (events delivered to live consumers), **file-based** (events flushed
  to an `.etl` file for later analysis), or both. A small number of
  sessions are special: the system maintains reserved sessions,
  including the NT Kernel Logger described below, and the total number
  of concurrent sessions is a finite system resource.
- **Consumers** read events. A real-time consumer opens a trace for
  processing (with `OpenTrace`) and receives events through a callback
  (via `ProcessTrace`), in timestamp order as ETW reconstructs it
  across the per-processor buffers. A file consumer does the same
  against an `.etl` file. The Trace Data Helper (TDH) APIs let a
  consumer decode events against provider manifests or TraceLogging
  metadata into named fields; without metadata, a consumer sees event
  descriptors and raw payloads, which is why manifest quality
  determines analytic quality.

Two architectural consequences follow for security work.

First, **the provider is in the traced component's address space for
user-mode providers**. A user-mode provider's events are emitted by
code running inside the process being observed. That process — if it
is the attacker's — controls that code. This single fact generates the
entire class of in-process ETW tampering discussed below, and it is
not a bug; it is the design.

Second, **kernel providers are different**. A kernel-mode provider's
code runs in the kernel, and its events describe operations the kernel
performed. A user-mode attacker cannot patch that provider without
first obtaining kernel write, at which point the contest has moved to
a different layer. The security value of ETW is therefore heavily
concentrated in its kernel providers — above all, the
Threat-Intelligence provider — while its user-mode providers are best
treated as high-value but *untrusted* telemetry: useful when present,
suspect when a sophisticated actor controls the emitting process.

#### Event quality: manifests, TraceLogging, and MOF

Three provider technologies coexist, and a consumer's experience
differs sharply across them:

- **Manifest-based providers** declare their events in an XML manifest
  compiled into resources and registered on the system. Events decode
  into named, typed fields; this is the technology behind most of the
  well-known Windows event channels, and it gives the most analytic
  value per event.
- **TraceLogging** providers self-describe: field names and types are
  embedded in the event itself. No separate manifest registration is
  needed, which lowered the barrier for components to add ETW, at the
  cost of larger events and decode work in the consumer.
- **Legacy MOF-based (WMI) providers** are the oldest form, with
  classes declared in MOF files. Mostly of historical and compatibility
  interest now, but still encountered in kernel tracing.

For detection engineering, the practical lesson is that "ETW has an
event for X" is only the beginning of a claim. The questions that
decide whether the event is usable are: which provider and event ID,
at which keyword and level, in which session configuration, decoded
with which metadata, at what volume, and with what loss behaviour
under load. Content written against an event that only fires at
verbose level, in a session nobody enables by default, does not exist
operationally.

### The NT Kernel Logger and kernel tracing sessions

The **NT Kernel Logger** is a special, reserved ETW session that
collects kernel events from the kernel's own built-in provider: process
and thread start/stop, image loads, disk and file I/O summaries,
network send/receive, context switches, and other performance-oriented
kernel events, selected by keyword groups when the session is started.

Its role in the visibility architecture is frequently misunderstood,
so it is worth being precise:

- It is primarily a **performance** facility. Its process and image
  events duplicate, in asynchronous ETW form, much of what the process
  and image callbacks deliver synchronously — but without command
  lines of callback quality, without interposition, and with ETW's
  buffering and loss semantics. A sensor that needs to *decide*
  something at creation time uses callbacks; an analyst reconstructing
  a timeline afterwards may well use a kernel-logger capture.
- Only one session can own the kernel logger's event set in the
  classic model, which historically made it a contended resource
  between profilers. Modern Windows has progressively relaxed how
  kernel events can be collected by additional sessions, but tooling
  should not assume exclusive access.
- Because it is a session like any other, it can be **stopped by an
  administrator** — a fact that appears in the tamper discussion below.
  Its events are trustworthy as far as the kernel is trustworthy;
  they are not protected against an actor who can administer the
  machine, let alone one with kernel write.

Closely related are the special always-on-ish facilities an analyst
should know exist even if they never configure them: the **Circular
Kernel Context Logger** and other internal sessions Windows maintains
for its own diagnostics, and the **Event Log** itself, which is best
understood as a durable ETW consumer: many Windows event channels are
manifest-provider events routed by the Event Log service into log
files with retention and ACLs, which is why "the event log" and "ETW"
so often describe the same underlying event seen at different stages
of the pipeline.

### The Threat-Intelligence provider: EtwTi

The Microsoft-Windows-Threat-Intelligence provider — events emitted
from kernel code paths collectively referred to as **EtwTi** — is the
most security-significant ETW provider in Windows, and the clearest
example of Microsoft deliberately building telemetry for defenders
rather than for performance analysis.

#### What it is

EtwTi events are emitted from within kernel routines that implement
security-sensitive operations. The provider's defining property is its
audience restriction: its events are not available to arbitrary ETW
consumers. A consumer session can only receive Threat-Intelligence
events if the consuming process is itself running at a suitable
**Protected Process Light** level with an appropriate signer — in
practice, the anti-malware / ELAM signer class. This restriction is
the platform acknowledging the sensitivity of the data: EtwTi events
describe, among other things, operations performed *against* protected
processes, and giving that stream to unprivileged consumers would hand
attackers a perfect oracle for whether their injection attempt was
observed.

#### What it reports, at a documented level

Public research and Microsoft's own statements describe EtwTi as
covering, as event families, operations of the following kinds. The
exact event IDs and payload layouts are version-sensitive and partly
undocumented; the families below are the level at which the provider
can responsibly be described:

- **Memory operations against processes** — allocation of memory in
  another process, changes to the protection of memory in another
  process (the transition to executable protection being the
  analytically interesting case), writes to another process's memory,
  and reads from it. These are the kernel-side counterparts of the
  classic injection API sequence, observed where they are implemented
  rather than where they are requested — which is what makes them
  robust against user-mode API hooking games: the event fires in the
  kernel routine performing the operation, regardless of which
  user-mode API or direct syscall path the caller used to reach it.
- **Thread operations** — creation of threads in another process and
  related execution-control operations such as setting thread context
  or queuing asynchronous procedure calls to a thread in another
  process, again observed at the point of implementation.
- **Operations targeting protected processes specifically** — a subset
  of the above filtered to victims that are protected, which is the
  highest-signal, lowest-volume slice of the stream and the one most
  directly aimed at credential-theft defence: an attempt to read the
  memory of a PPL-protected LSASS generates EtwTi evidence even when
  the attempt fails, and even when the attacker never obtains a usable
  handle (composing with the object-callback layer, which may have
  stripped the handle in the first place).
- **Other sensitive kernel-mediated operations** that Microsoft has
  added over successive releases as new abuse techniques have been
  documented — the provider has visibly grown release over release,
  which is itself a design statement: EtwTi is a maintained detection
  surface, not a frozen one.

#### Why EtwTi matters architecturally

EtwTi changes the defender's position in three ways. First, it moves
observation of injection primitives **into the kernel implementation**,
below every user-mode hooking and unhooking contest. Second, its
PPL-gated consumption means the events can be **rich** — the platform
can afford to include detail it would never expose to a general
audience. Third, it gives Microsoft a way to **ship new detection
telemetry in the OS** that every participating EDR can consume, rather
than each vendor independently re-deriving the same signal from
callbacks and heuristics.

Its limits are equally architectural. It reports the operations it was
built to report; a technique that achieves execution without crossing
an instrumented operation produces no EtwTi event, and the history of
the provider is partly a history of coverage being extended after new
techniques were published. It is an ETW provider, so it inherits ETW's
delivery semantics — a consumer that is not running, or a session that
has been interfered with by an administrator-level attacker, yields no
stream (though, as the next section discusses, interfering with this
particular provider from user mode is far harder than interfering
with a user-mode provider). And like all telemetry, it observes
operations, not intent: legitimate software — debuggers, accessibility
tools, game overlays, security products themselves — performs
cross-process memory and thread operations constantly, and the
analytic work of separating those from attacks remains the consumer's.

### ETW tamper surfaces and their detection counters

Because ETW is both ubiquitous and, in its user-mode form, emitted from
inside the observed process, it has a well-documented tamper literature.
The bypass classes below are described at mechanism level — the level a
defender needs in order to build the counter — without operational
detail.

#### Class 1: in-process provider patching

A user-mode provider ultimately emits events by calling functions in
`ntdll` (the `EtwEventWrite` family and its internal worker). Code
running in that process can patch the first bytes of those functions
to return immediately, neutralizing every provider in the process with
a handful of instructions. Variants patch at the provider's own call
sites, or corrupt the provider's enablement state so it believes no
session is listening and skips emission on its own.

*Counters.* The patch lives in the attacker's own process and blinds
only that process's user-mode providers — kernel providers, including
EtwTi, are unaffected, which is the single most important fact in this
section. Defensively: compare in-memory `ntdll` code against the
on-disk image, treat a process whose expected user-mode telemetry
stops abruptly as itself a signal, and weight kernel-sourced events
over user-mode events wherever both describe the same operation.

#### Class 2: session manipulation

An attacker with administrator rights can act as a controller: stop a
real-time session, disable a provider in a session, or exhaust the
finite session capacity so defenders cannot start new sessions.
Autologger sessions configured in the registry can likewise be altered
so a provider is never enabled after reboot.

*Counters.* Session lifecycle changes are themselves administrative
actions that can be audited; the Event Log and service-control events
record security-product service stops; and a sensor whose heartbeat
events stop arriving is detectable from the collector side — absence
of telemetry from a live host is telemetry. Tamper protection in
modern products additionally watches their own sessions and services
from kernel components that an administrator-level user-mode attacker
cannot casually stop.

#### Class 3: consumer and product interference

Rather than touching ETW at all, an attacker can attack the consumer:
terminate or suspend the EDR's user-mode service, starve it of CPU,
or flood a session so buffers overflow and events are dropped. ETW
records buffer loss in the session, but a consumer that is not running
records nothing.

*Counters.* Kernel components that monitor the health of their own
user-mode service (and restart or protect it), PPL protection for the
service itself, and collector-side liveness monitoring. This is also
why serious products do enforcement in the driver and treat the
user-mode service as replaceable analysis capacity.

#### Class 4: callback removal (the adjacent surface)

The same administrator-to-kernel escalation path used against ETW is
used against the callback arrays themselves: with arbitrary kernel
write — typically obtained by loading a signed but vulnerable driver
(the BYOVD pattern) — an attacker can unlink or zero entries in the
process-notify, image-load, or object-callback lists, blinding the
sensor at its synchronous layer too.

*Counters.* This is where the layers in this section meet: the
vulnerable driver's load was visible to the image-load callback and to
code-integrity policy (the Microsoft vulnerable-driver block list
exists precisely to shrink this class); callback-list integrity is
part of what PatchGuard-era kernel self-checks and third-party
kernel-integrity monitoring watch; and a sensor that periodically
self-tests its own registrations can detect silent removal. The honest
summary is that a kernel-write attacker and the kernel-resident
defender are in an integrity contest, not a telemetry contest — which
is why the platform's long-term answer is to move the trust anchor
below the kernel (VBS, below) rather than to keep hardening lists.

#### Why kernel providers are harder to blind

Summarizing the asymmetry: blinding a **user-mode provider** requires
only code execution in one process. Blinding a **session** requires
administrator rights and leaves administrative evidence. Blinding a
**kernel provider** requires kernel write, which requires defeating
signature policy or abusing a signed vulnerable driver, both of which
are themselves heavily instrumented events. Each step up that ladder
is noisier than the last, and detection strategy should be built to
price the steps accordingly rather than treating "ETW bypass" as a
single undifferentiated event.

### PatchGuard in depth: Kernel Patch Protection

PatchGuard — formally Kernel Patch Protection (KPP) — is the
mechanism that defends the integrity of the kernel structures on
which everything above depends. It shipped with the first x64 editions
of Windows (Windows XP x64 Edition and Server 2003 x64, in 2005) and
has been a permanent feature of 64-bit Windows since. It has never
been provided on 32-bit x86 Windows, a historical fact that explains
much of the era's security divergence between the two architectures.

#### What it protects

Microsoft's published statements describe PatchGuard as protecting,
as categories:

- **Kernel code and key data structures** — the kernel image itself
  and other loaded kernel images against modification of their code.
- **The System Service Descriptor Table (SSDT)** and the **Interrupt
  Descriptor Table (IDT)** — the two dispatch tables whose patching
  was the classic rootkit and, historically, the classic security
  product technique.
- **Key processor control structures and MSRs** — including the model-
  specific registers that define system-call entry points, whose
  redirection would reroute every system call on a processor.
- **Global Descriptor Table (GDT)** and a set of critical kernel
  global data and function pointers that the kernel depends on for
  dispatch and memory management.

The precise, complete list of protected regions is deliberately not
published and changes between releases. That opacity is part of the
design, discussed below.

#### How the checks run, at a documented level

PatchGuard's checks are well characterized in outline by Microsoft
statements and two decades of published research:

- Checks are **periodic but not predictable**. They are scheduled
  through kernel timer and deferred procedure call (DPC) machinery
  with randomized timing, so there is no fixed interval an attacker
  can simply work between. The first check occurs some minutes after
  boot rather than immediately, and subsequent checks recur at
  irregular intervals.
- The checking code and its context are **obfuscated and diversified**:
  the verification routines are not a single fixed function at a fixed
  address, their state is encrypted/obfuscated in memory, and the
  implementation varies, so that locating and disabling "the
  PatchGuard function" is not a stable operation across builds.
- On detecting a modification, PatchGuard does not attempt repair. It
  initiates a bugcheck with the code `CRITICAL_STRUCTURE_CORRUPTION`
  (0x109), with a parameter indicating the corruption class. The
  machine crashes rather than continue running a kernel whose
  integrity is known to be violated — a deliberate fail-closed choice
  that trades availability for a hard, unmissable signal.

#### History, including bypass research as a class

PatchGuard's history is a case study in arms-race dynamics. On its
introduction, it broke legitimate products that had hooked the SSDT —
forcing the industry migration to the supported callbacks described at
the start of this section, which was a large part of its purpose.
Published bypass research followed in waves: early work within months
of release demonstrated that an attacker already running kernel code
could locate and neutralize the checks or restore-and-repatch around
them; successive Windows releases diversified the implementation and
closed specific published techniques; researchers responded with new
ones, including approaches that avoid modifying protected structures
at all — for example, abusing unprotected data, abusing legitimate
kernel features, or operating from below the kernel (bootkits and,
later, hypervisor-level techniques), where PatchGuard cannot see.

Two durable lessons emerged from that history, and both are more
valuable than any individual technique. First, **PatchGuard was never
claimed to be unbypassable** — Microsoft's own positioning, repeated
over the years, is that it raises the cost and instability of kernel
patching, deters supported-product hooking, and detects the common
cases; a determined attacker with kernel execution is playing a game
PatchGuard is designed to make expensive and crash-prone, not
impossible. Second, **bypasses are perishable**: because the
implementation changes and is diversified per build, a bypass is a
per-version engineering project with a meaningful chance of producing
bugchecks in the field — and a bugcheck on a customer machine is, for
both malware authors and product vendors, an attribution and
reliability event. Instability is a defensive property.

#### A stability and compatibility mechanism, not only a security one

It is a mistake to read PatchGuard as purely anti-malware. Microsoft's
stated motivations have always included **reliability and support**:
in the 32-bit era, support data attributed a large share of crashes to
third-party kernel patching, and patched kernels were effectively
unsupportable because Microsoft could not know what code was actually
running. By forbidding patching on x64, PatchGuard restored a
contract — the kernel that crashes is the kernel that shipped — and
pushed vendors onto documented interfaces that Microsoft could commit
to keeping compatible. That is why its enforcement is a bugcheck
rather than a quiet repair: the point is to make an unsupported
modification visible and attributable, immediately.

#### Documented non-goals

- PatchGuard does not protect against attackers who never patch: data-
  only attacks, abuse of legitimate functionality, and malicious but
  properly signed drivers are outside its remit (the last is the
  province of signature policy, HVCI, and the block list).
- It does not protect user-mode state, and it does not make the kernel
  invulnerable to exploitation; it constrains *post-exploitation
  modification of specific structures*.
- It is not a supported detection API: products cannot query it, hook
  it, or rely on any specific protected item beyond Microsoft's
  published categories.
- It does not run on, and never protected, 32-bit Windows.

### What none of this sees: kernel telemetry limits

Every surface in this section observes the operating system from
inside the operating system. That sentence defines the limits:

- **Direct hardware and DMA access.** A device (or a compromised
  device firmware) with bus-mastering DMA can read and write system
  memory without executing any instruction the kernel can observe.
  No callback fires; no ETW event is emitted. The mitigations live
  elsewhere: IOMMU-based Kernel DMA Protection, device policies, and
  physical security.
- **Hypervisor-level and below-OS actors.** Code running in a
  hypervisor beneath the OS, in system management mode, or in platform
  firmware observes and can modify the OS from a layer its telemetry
  cannot reach. A guest cannot, in general, instrument its own
  hypervisor. Detection of such actors is a platform and attestation
  problem (measured boot, TPM-backed attestation), not an in-OS
  telemetry problem.
- **Offline manipulation.** A disk edited from another OS or from a
  boot environment leaves no in-OS events; only the *results*
  (changed files, changed hives) are visible after the fact, to boot-
  time integrity measurement and forensic comparison.
- **The pre-sensor window.** Events that occur before a sensor's
  driver loads — early boot, and the ELAM-disciplined phase before it
  — are visible only to surfaces designed for that phase.
- **Semantic blindness.** Even where an operation is perfectly
  observed, none of these surfaces knows whether it was malicious.
  Telemetry supplies operations; detection supplies judgement.

**VBS is the architectural answer** to the first two limits in
particular: by placing a hypervisor beneath the normal kernel and
running sensitive services in an isolated trust level (covered at
survey level elsewhere in this skill), the platform gains a vantage
point that kernel-resident attackers cannot patch from inside the
normal kernel, and a place to enforce code integrity (HVCI) that does
not depend on the normal kernel policing itself. The visibility
surfaces in this section remain necessary — VBS does not replace
process telemetry — but they stop being the deepest line of defence.

### Building the visibility matrix

The matrix below is the working summary of this section. Read a row
as: "when this event happens, these surfaces see it, at this fidelity,
and these actions blind the observation." Fidelity is stated honestly:
*synchronous* means the surface can act during the operation;
*asynchronous* means it learns afterwards.

| Event | Process / thread / image callbacks | Object callbacks | Registry callbacks / minifilter | ETW (incl. EtwTi) | What blinds it |
|---|---|---|---|---|---|
| Process start | Process callback: synchronous; image, command line, parent, creating thread; can block | Not involved | Minifilter sees image file reads at load | Kernel Logger and process providers: asynchronous, thinner fields | Kernel-write callback removal; creating via a path that still fires the callback but spoofing its *fields* (parent, command line) |
| Remote thread creation | Thread callback: synchronous; creator vs. owner comparison marks it remote; start address inspectable | Pre-callback saw the handle that enabled it (desired vs. granted access) | Not involved | EtwTi thread-operation events: asynchronous, kernel-sourced, PPL-gated consumption | Avoiding cross-process thread creation entirely (e.g. executing via an existing thread's context or APC-style paths — which EtwTi separately instruments) |
| Driver load | Image callback with PID 0: synchronous; image name and properties | Not involved | Minifilter sees the file access; registry callback sees the service key creation that usually precedes it | Kernel Logger image events; Code Integrity provider events on signature evaluation | Loading via an already-resident vulnerable driver instead of a new load; boot-time loads before the sensor starts |
| Registry persistence write | Process callback identifies the writer for correlation | Not involved | Registry callback: synchronous; key, value, data, caller; can block or complete the operation | Registry-related providers: asynchronous, generally lower fidelity than the callback | Writing the hive file directly (a file operation); offline hive editing; writing to a location the product filtered out for volume |
| LSASS handle open | Not involved at the open itself | Object callback: synchronous; desired access visible, sensitive rights strippable; PPL adds a platform floor | Not involved | EtwTi reports subsequent memory operations on the protected process, including failed attempts | Operating from kernel mode (no handle needed); running at an equal/higher protection level via a suitably signed component |
| File write (e.g. payload drop, mass encryption) | Process/thread context supplies attribution | Not involved | Minifilter: synchronous pre-op (can deny) and post-op (sees result and content shape) | Kernel Logger file I/O summaries: asynchronous, aggregated | Sitting below the minifilter in the stack; operating from kernel mode; offline modification |
| Cross-process memory write / protection change | Thread callback sees only the eventual thread, not the write | Object callback governed the handle's rights beforehand | Not involved | EtwTi memory-operation events: the primary surface; kernel-sourced, fires at implementation point regardless of user-mode API path | Kernel-mode operation; using an operation class not yet instrumented (the provider's coverage grows release over release) |
| WNF publish / subscribe | Not seen | Not seen | Not seen | Generally not collected by default sessions | Nothing needs to blind it — the gap is collection, not tampering; closing it requires deliberate WNF auditing |

Three rules for using the matrix in real detection work:

1. **No row has a single surface.** Every high-confidence detection in
   the table is a correlation of at least two cells. Content built on
   one cell inherits that cell's blind spot as its own.
2. **Prefer the cell the attacker cannot reach from their position.**
   Against a user-mode attacker, kernel callbacks and EtwTi are out of
   reach; against an administrator, sessions are not; against a
   kernel-write attacker, only the below-kernel layers (VBS, code
   integrity, attestation) remain fully trustworthy. State the assumed
   attacker position in the detection's documentation, or the matrix
   will be misread as absolute.
3. **Absence is a signal only where presence is guaranteed.** A missing
   event means something only for surfaces that were verifiably
   running, healthy, and configured to emit it. The operational work of
   sensor-health monitoring — heartbeats, session audits, self-tests —
   is what converts the matrix from a design diagram into evidence.

#### References for this section

- Russinovich, M. E., Solomon, D. A., & Ionescu, A., *Windows
  Internals* (Microsoft Press) — the standard reference for the kernel
  callback mechanisms, ETW internals, object manager, and registry
  architecture described in this section.
- Microsoft Learn, Windows driver documentation families:
  `PsSetCreateProcessNotifyRoutineEx`, `PsSetCreateThreadNotifyRoutine`,
  `PsSetLoadImageNotifyRoutine`, `ObRegisterCallbacks`,
  `CmRegisterCallbackEx`, and the Filter Manager / minifilter
  documentation — the authoritative API-level statements of parameters,
  structures, and restrictions.
- Microsoft Learn, "Event Tracing" documentation family (ETW concepts,
  providers, sessions, `StartTrace` / `EnableTraceEx2` / `OpenTrace` /
  `ProcessTrace`, TraceLogging) — the authoritative architecture
  reference for the ETW section.
- Microsoft Learn / Windows security documentation on Protected Process
  Light, Early Launch Anti-Malware, Kernel DMA Protection, and the
  Microsoft vulnerable driver block list — for the protection-level and
  platform-policy statements.
- Microsoft's published statements on Kernel Patch Protection,
  including the Microsoft Learn / Windows hardware documentation on
  PatchGuard and the `CRITICAL_STRUCTURE_CORRUPTION` bug check
  reference — for what KPP protects, its enforcement behaviour, and its
  stated purpose.
- Graeber, M., public ETW research and SpecterOps writing on ETW
  (including the "ETW: Event Tracing for Windows" research series and
  related SpecterOps blog material on ETW providers, sessions, and the
  Threat-Intelligence provider) — the principal public research family
  for EtwTi coverage and ETW tamper-surface analysis.
- Public researcher literature on the Windows Notification Facility
  (kernel WNF internals and state-name research, as published by
  Windows internals researchers) — the basis for the WNF model, scopes,
  and security-descriptor discussion, WNF being only thinly covered in
  official documentation.

## Deep dive: kernel pool, debugging internals and credential stores at rest

### Cluster A — Kernel Pool Internals

The kernel pool is the heap of the Windows kernel. Every driver, every executive
subsystem, and large parts of the kernel itself allocate dynamic memory from it.
Understanding pool internals matters for three distinct audiences at once: driver
developers who must allocate correctly, reliability engineers who must diagnose
leaks and corruption from a dump, and security engineers who must understand why
pool corruption was for years one of the most reliable kernel exploitation
primitives and why modern allocator changes have narrowed that path without
closing it entirely.

This cluster traces the pool from its public contract — pool types and allocation
APIs — through its internal evolution from the legacy header-and-lookaside design
to the segment-heap-based allocator introduced around Windows 10 version 2004,
and finally to the bug classes that target it and the mitigations that answer them.

#### Pool types: paged, nonpaged, and nonpaged NX

A pool type answers two questions about an allocation: can the memory be paged
out to disk, and can code execute from it? The answers are constrained by the
interrupt request level (IRQL) at which the memory will be touched and by the
hardware protections the platform enforces.

| Pool type | Resident? | Executable? | Typical consumers |
|---|---|---|---|
| Paged pool | No — may be paged out | No | Most driver data, registry backing, object bodies that are only touched at PASSIVE_LEVEL or APC_LEVEL |
| Nonpaged pool | Yes — always resident | Historically yes, now separated | Interrupt service routine (ISR) data, DPC routines, spin-lock-protected structures, DMA buffer descriptors |
| Nonpaged pool NX | Yes — always resident | No | The default nonpaged allocation on Windows 8 and later; data that must be resident but must never execute |

The IRQL rule is absolute and is the first thing a driver developer internalises:

- At `DISPATCH_LEVEL` or above, only nonpaged memory may be touched. Touching
  paged memory at raised IRQL risks a page fault that cannot be serviced, which
  surfaces as `IRQL_NOT_LESS_OR_EQUAL` (bugcheck `0xA`) or a related fault.
- At `PASSIVE_LEVEL` and `APC_LEVEL`, either pool may be used, but paged pool is
  preferred for anything large or long-lived because it does not consume the
  scarce, permanently resident nonpaged budget.
- Code that allocates at raised IRQL must use nonpaged types and must keep the
  allocation small and bounded, because allocation at `DISPATCH_LEVEL` cannot wait.

Historically there was a single nonpaged pool and it was executable by default.
The split of nonpaged NX arrived with Windows 8 as part of the broader move to
make data memory non-executable across the kernel, mirroring the user-mode DEP
transition a decade earlier. On modern Windows, a driver that genuinely needs
executable nonpaged memory must request it explicitly, and doing so in a new
driver is a finding in any serious code review.

Session pool and other specialised pools exist — the session-space pool backing
win32k allocations per session is the best known — but the three types above
cover the contract that general driver and diagnostic work depends on.

Sizing intuition matters for diagnosis. Paged pool can grow into the gigabytes
on a large-memory server; nonpaged pool is far more tightly budgeted. A leak
that would be a nuisance in paged pool can exhaust nonpaged pool and destabilise
the entire machine, because networking stacks, storage stacks, and the memory
manager itself all compete for the same resident budget. When a machine degrades
under load with allocation failures across unrelated drivers, nonpaged pool
exhaustion belongs near the top of the hypothesis list.

#### Allocation APIs: ExAllocatePool2 and the end of the legacy family

The current allocation entry point is `ExAllocatePool2`. Its contract is the
modern statement of how kernel allocation is supposed to behave:

```c
PVOID ExAllocatePool2(
  POOL_FLAGS Flags,
  SIZE_T     NumberOfBytes,
  ULONG      Tag
);
```

Three properties distinguish it from the family it replaced:

1. **Zero-initialisation by default.** Unless the caller passes
   `POOL_FLAG_UNINITIALIZED`, the returned memory is zeroed. This removes an
   entire class of information-disclosure and uninitialised-use bugs in which a
   recycled pool block carried a previous owner's data — pointers, keys, or user
   data — into a new context that trusted it.
2. **Failure returns `NULL` unless told otherwise.** The legacy pattern in which
   an allocation could raise an exception (`POOL_FLAG_RAISE_ON_FAILURE` carries
   that behaviour forward as an explicit opt-in) made error handling in older
   drivers inconsistent. The modern default is the C-like contract: check for
   `NULL`, fail the operation, unwind.
3. **Pool type is expressed as flags, not as an enum sprawl.** The
   `POOL_TYPE` enumeration accumulated dozens of values over decades (quota
   variants, cache-aligned variants, session variants). `POOL_FLAGS` composes
   the orthogonal properties — paged vs nonpaged, executable vs NX, cache
   alignment, quota charging — instead of multiplying enum members.

The legacy family centres on `ExAllocatePoolWithTag`, with siblings
`ExAllocatePool`, `ExAllocatePoolWithQuotaTag`, and the zeroing convenience
wrappers that accumulated around them. Microsoft has deprecated this family: it
remains exported and functional for binary compatibility, but new code is
directed to `ExAllocatePool2`, and static analysis tooling — the Windows Driver
Kit's code analysis and driver verification workflows — flags the legacy calls.
The deprecation is not cosmetic. The legacy default of returning uninitialised
memory was a recurring root cause in kernel information-disclosure advisories,
and moving the ecosystem to zero-by-default was a deliberate, fleet-wide
hardening decision.

Freeing is done with `ExFreePoolWithTag`, which pairs the free with the tag the
block was allocated under. The pairing is a diagnostic feature as much as an API
contract: a tag mismatch on free is itself a signal of heap confusion in the
calling driver.

Allocation discipline that follows from the API shape:

- Always pass a meaningful, driver-specific tag. A generic tag defeats the
  entire accounting system described in the next section.
- Check every allocation result, including in paths that "cannot fail" —
  pool exhaustion is a system state, not a theoretical one.
- Match allocation pool to the IRQL and lifetime of the data, not to whatever
  the neighbouring line of code used.
- Never assume a size class. Request sizes are rounded by the allocator, and
  code that depends on the exact backing size of a neighbouring allocation is
  code that breaks silently on the next allocator revision.

#### Pool tags and leak diagnosis

Every pool allocation carries a four-character tag, conventionally written in
reverse order in source because of the little-endian storage, and displayed in
its readable form by the tooling. Tags are the accounting unit of the pool:
the kernel tracks, per tag, the number of outstanding allocations and bytes for
both paged and nonpaged pool.

The diagnostic workflow for a suspected leak is one of the most repeatable in
all of Windows performance work:

1. **Observe the symptom in aggregate.** Task Manager's Details view, Performance
   Monitor counters (`Memory\Pool Paged Bytes`, `Memory\Pool NonPaged Bytes`),
   or Resource Monitor shows a pool growing monotonically across hours or days
   while the workload is steady.
2. **Attribute the growth to a tag.** The `pooltag` tool (PoolMon, shipped in
   the WDK) snapshots per-tag usage and, in its sorted diff mode, shows which
   tag's byte count grows between snapshots. A tag growing without bound while
   its allocation count also grows is a classic leak signature; bytes growing
   while count stays flat suggests size creep in a bounded structure instead.
3. **Map the tag to a driver.** Tags are documented in `pooltag.txt` in the WDK
   and, more reliably, can be searched against the binaries in
   `System32\drivers` — the tag string appears in the allocating driver's image.
   Third-party drivers frequently use tags derived from the vendor or product
   name, which makes attribution fast; collisions exist, so attribution is a
   hypothesis to confirm, not a verdict.
4. **Confirm in a dump or live session.** In WinDbg, `!poolused` summarises
   usage by tag, and `!pool` on a specific address decodes the block that lives
   there. Together they move the investigation from "tag X leaks" to "this
   allocation site, in this driver, on this code path".

Useful WinDbg commands at family level:

| Command | What it answers |
|---|---|
| `!pool <address>` | Which pool, size, tag, and neighbours of the block containing this address |
| `!poolused [flags]` | Per-tag consumption summary, sortable by bytes or count |
| `!pooltag <tag>` | Information about blocks under a given tag |
| `!poolfind <tag>` | Scans pool for allocations carrying a tag (expensive; use on dumps, not live targets under time pressure) |

Two cautions belong in every leak write-up. First, growth is not a leak until
plateau behaviour is excluded: caches, handle tables, and connection pools all
grow to a working-set size and stop; the leak signature is unbounded growth
under bounded workload. Second, the tag identifies the allocator, not the
leaker — a driver that allocates on behalf of callers (a filter, a port driver)
will own the tag while the leak's root cause sits in a client's failure to
release. The stack captured at allocation time, available through Driver
Verifier's pool tracking on a test system, resolves that ambiguity; production
diagnosis usually proceeds by bisection and workload correlation instead.

Driver Verifier deserves emphasis here because it is the controlled-environment
half of this discipline. Its pool tracking, special pool, and force-IRQL-checking
options convert latent pool bugs — overruns, use-after-free, IRQL violations —
from rare production corruption into immediate, attributable bugchecks on the
test bench. A driver that has not survived Verifier has not finished its pool
education.

#### The legacy allocator: pool headers and lookaside lists

To understand what changed in Windows 10 version 2004, the legacy design must
be understood on its own terms, because a generation of exploitation technique
and diagnostic folklore was built against it.

**The pool header.** In the legacy allocator, every allocation was preceded in
memory by a small header structure, `POOL_HEADER`. The header carried, in one
compact block, the metadata the allocator needed to manage the chunk: the
previous chunk's size (or an equivalent encoding), the pool index, the block
size, the pool type, and the four-byte tag. Free blocks additionally threaded
free-list links through or near the header region. The design was fast and
memory-efficient — and it placed all of the allocator's control data inline,
immediately before the caller's data, in the same writable pool pages.

**Lookaside lists.** Above the core allocator sat per-processor lookaside
lists: singly linked caches of recently freed blocks in the most common small
size classes. An allocation that could be satisfied from the lookaside list
avoided lock contention and list surgery entirely — pop the head, hand it out.
Lookaside lists were a major reason the legacy kernel pool was fast, and their
single-linked, minimally checked structure made them a prized corruption target:
overwrite the next-pointer of a free block and the next allocation returns an
attacker-influenced address.

**Large allocations and the page allocator.** Allocations too large for the
chunked pool were satisfied directly with whole pages by the memory manager and
tracked separately. The boundary between "chunked pool" and "big pool" matters
in dumps: `!pool` reports big-pool entries differently, and a corruption report
that points into a page-aligned, headerless region is telling a different story
than one inside a chunked page.

The legacy design's properties, stated neutrally, were:

- Metadata inline and adjacent to user data.
- Free-list pointers stored in-band, in freed user space.
- Size classes coarse, layout predictable, grooming reliable: an attacker who
  could allocate and free kernel objects of chosen sizes could arrange the
  pool layout with high fidelity — the technique universally called pool
  spraying or pool grooming (in older literature, pool feng shui).
- Determinism that served defenders too: a dump analyst could walk the legacy
  pool with simple arithmetic, and corruption was often easy to spot because
  the header format was rigid and well documented by the research community.

#### The segment-heap-based kernel pool allocator

Windows 10 version 2004 replaced the kernel pool's internal allocator with one
built on the segment heap architecture that user mode had adopted earlier (the
NT heap's segment heap, visible in `ntdll` since Windows 10's early releases).
Andrea Allievi's published research on the kernel pool is the standard public
reference for this transition and remains the clearest map of the new internals;
Microsoft's own documentation describes the change at the contract level — new
`ExAllocatePool2` semantics — rather than as an internals disclosure.

The architectural ideas that carry over from the segment heap:

**Segment-based backing.** Pool memory is carved from large reserved segments,
subdivided by size class. Different size ranges are served by different
sub-allocators within the segment heap design, so small, medium, and large
allocations follow different code paths with different metadata strategies.

**Variable-sized free lists and bucket organisation.** Rather than a small set
of lookaside caches, the segment heap organises free blocks into buckets by
size with richer bookkeeping, and allocation selects a bucket by size class
before falling back to carving fresh space from a segment.

**LFH-like behaviour.** The user-mode segment heap includes a low-fragmentation
heap (LFH) layer for the hot small sizes: blocks of a given size class are
allocated from dedicated subsegments, allocations within a subsegment are
served at randomised offsets, and a block's neighbours within its subsegment
are overwhelmingly blocks of the same size class owned by the same allocation
pattern. The kernel pool exhibits the same design intent — the research
literature describes the kernel allocator's small-size path in LFH terms —
and the security consequence is the important part: the reliable adjacency
that legacy grooming depended on (my overflow target sits immediately after
my overflow source, at a predictable offset) is deliberately degraded.
Same-size neighbours are not the victim object an attacker wants, and the
offset within the subsegment is not chosen by allocation order alone.

**Out-of-band and encoded metadata.** The direction of travel is consistent:
metadata moves away from "immediately before the data, in the clear" toward
encoded, separated, or minimised forms. Not every metadata field in the modern
kernel pool is out-of-line — the transition is pragmatic, not purist — but the
design centre of gravity shifted, and each field that is encoded or relocated
removes a step from the classic corruption playbooks.

What did not change is equally important for honest assessment:

- The pool is still a heap. Overflow, use-after-free, double-free, and type
  confusion bugs in drivers still corrupt *something*; the allocator changes
  raise the cost and lower the reliability of turning that corruption into
  controlled code execution, they do not repair the underlying bug classes.
- Large allocations still follow a page-based path whose layout properties
  differ from the small-size path, and attackers and defenders alike must
  reason per size class.
- Grooming did not die; it became probabilistic and size-class-aware. Modern
  kernel exploitation research treats allocator behaviour as a distribution
  to be shaped, not a layout to be dictated.

#### Pool header encoding and dynamic stream headers as mitigations

Two mitigation ideas deserve separate treatment because they generalise beyond
the pool itself.

**Header encoding with a cookie.** In the modern allocator, key header fields
are stored encoded — XORed with a per-boot (and in part per-block) cookie
value often described in the research literature as the pool header cookie,
held in a kernel global. A blind overflow that writes attacker-chosen bytes
over a header therefore does not produce a header the allocator will accept:
on free or on neighbour traversal, the decoded values fail consistency checks
and the kernel bugchecks with a pool corruption code rather than following a
forged size or link. The pattern is the heap analogue of the stack cookie:
assume the adjacent write happens, make the forged metadata unlikely to
validate, and convert exploitation into a crash. A crash is a denial of
service; it is not code execution, and for kernel integrity that trade is the
correct one.

**Dynamic stream headers.** The pool is not the only kernel allocator surface
that learned this lesson. Kernel data structures that stream variable-length
entries moved toward dynamically sized, separately validated headers, so that
the length and layout fields an overflow would need to forge are neither at a
fixed offset from the data nor trusted without validation. The generalisable
principle for defenders reading unfamiliar kernel code: ask where the length,
size, and link fields live relative to the data they describe, and whether
they are encoded or checked before use. That question, applied consistently,
finds the exploitable structures in a code review faster than pattern-matching
for known bug names.

Supporting mitigations that complete the picture:

- **Pool page non-executability** removes the "execute the payload where it
  landed" shortcut for nonpaged allocations made through NX types.
- **Zero-initialisation by default** (the `ExAllocatePool2` contract) removes
  stale-pointer reuse from recycled blocks, cutting off a family of
  use-of-uninitialised-data primitives.
- **Driver Verifier special pool** places guard pages around allocations on
  test systems so that even a one-byte overrun faults at the offending
  instruction — a development-time mitigation whose output (a precise,
  attributable crash) is worth more than any post-mortem pool walk.

#### Pool corruption bug classes and their historical exploitation shape

The historical exploitation shape, stated at the level a defender needs:

1. **Overflow into adjacent metadata.** A linear buffer overflow in a pool
   allocation overwrites the following block's header. By forging size and
   free-list fields, the attacker arranges for a subsequent allocation or free
   to write a controlled value at a controlled kernel address — the classic
   write-what-where — and then pivots to code execution by overwriting a
   function pointer: a dispatch table entry, an object's method pointer, or a
   callback registration.
2. **Fake chunk headers.** Where the attacker controls data that the allocator
   or a victim object will interpret as a header, a fully synthetic chunk is
   planted so that a free operation links attacker memory into the free lists;
   the next allocation then returns a block overlapping a chosen kernel object.
3. **Free-list poisoning via lookaside lists.** Corrupting the singly linked
   lookaside head or a block's next pointer redirects the next same-size
   allocation to an arbitrary address, converting a narrow corruption into an
   allocation-over-a-target primitive.
4. **Object-level adjacency attacks.** Even without touching allocator
   metadata, an overflow from one object into a neighbouring *object* — its
   length field, its pointer fields, its reference count — yields primitives
   such as an out-of-bounds read/write object or a confused-deputy pointer.
   This class survives allocator hardening best, which is why modern research
   emphasises object isolation and size-class segregation as the frontier.

Why the modern allocator raised the bar, mechanism by mechanism:

| Legacy property | Modern change | Exploitation cost imposed |
|---|---|---|
| Header inline, in the clear | Encoded header fields, cookie-checked | Forged headers bugcheck instead of validating |
| Predictable adjacency by allocation order | Randomised placement within size-class subsegments | Grooming becomes probabilistic; reliability drops |
| Single-linked lookaside, unchecked | Richer bucket structures with consistency checks | Free-list poisoning needs valid-looking encoded state |
| Uninitialised recycled memory | Zero-init default in `ExAllocatePool2` | Stale-pointer and info-leak primitives removed |
| Executable nonpaged pool | NX by default, executable by explicit request | Payload cannot execute in place in data pools |

The honest summary for a skill file: pool exploitation moved from a
deterministic, tutorialised discipline to a per-build, per-size-class research
problem. The bugs still occur — driver code is still C, and length arithmetic
still overflows — but the distance from bug to reliable privilege escalation
grew by an order of magnitude, and much of the modern kernel defence story
(KMCI/HVCI code integrity, discussed elsewhere in this file) exists precisely
to close off the *pivot* step even when a write primitive is achieved.

#### kASLR and pool address disclosure as the companion primitive

None of the corruption techniques above are useful without addresses. A forged
pointer must point at real kernel objects; a write-what-where must name its
target. Kernel ASLR (kASLR) randomises the kernel image base per boot, and
pool segment placement adds further entropy, so the companion primitive in
nearly every historical pool exploit is an **information disclosure**: a driver
IOCTL, an uninitialised output buffer, or an overly verbose query interface
that returns a kernel pointer to user mode.

Defensive consequences, in priority order:

- Treat any kernel pointer returned to user mode as a disclosure finding,
  including pointers embedded in structures "the caller needs" — hash or omit.
- Treat uninitialised pool memory copied to user mode as the same finding;
  the zero-init default helps only code that uses the new API or zeroes
  explicitly.
- Restrict the query surface: system information classes and per-object query
  IOCTLs that enumerate kernel addresses have been progressively restricted
  to higher privilege levels across Windows releases precisely because they
  fed this primitive.

For the dump analyst, the same fact inverts: a crash dump is a complete map of
kernel addresses, which is why dumps are sensitive artefacts — a theme that
returns in the crash-dump section of Cluster B and in the credential discussion
of Cluster C.

#### Worked example: a nonpaged pool leak, end to end

A file server becomes sluggish after roughly a week of uptime, recovers on
reboot, and repeats. Performance Monitor shows `Pool NonPaged Bytes` climbing
in a straight line while paged pool stays flat — the shape that points at one
tag rather than general pressure.

1. PoolMon in diff mode, snapshots a day apart, attributes nearly all of the
   growth to a single tag whose allocation count rose by hundreds of
   thousands while its average allocation size stayed constant: many small
   blocks, never freed — a per-operation leak, not a cache.
2. The tag string is found in one third-party filter driver binary on the
   system. That makes the driver the allocator of record; the leak could
   still be a client failing to complete operations the filter tracks, so the
   next step is correlation, not conclusion.
3. Growth rate tracks the server's SMB session churn, not its throughput:
   the count rises with connections opened, including connections that
   failed during negotiation. The hypothesis narrows to an error path —
   the filter allocates a per-session context early, and one early-exit
   branch skips the free.
4. On a test system, Driver Verifier with pool tracking enabled for that
   driver, replaying failed-negotiation traffic, reproduces the growth in
   minutes and captures the allocation stack, confirming the branch.
5. The vendor fix is validated the same way it was found: Verifier clean,
   PoolMon flat across the replay, and a week of production counters flat.

The example generalises: symptom in aggregate counters, attribution by tag,
ownership by binary search, mechanism by workload correlation, proof by
Verifier. Skipping from step 1 to "the driver leaks" is how teams end up
replacing the wrong component — the tag tells you where the memory went,
never by itself whose bug lost it.

### Cluster B — Debugging Internals

Debugging on Windows is not a tool feature bolted onto the side of the system;
it is an executive service with its own object type, its own kernel routines,
and its own event protocol. A debugger — WinDbg, Visual Studio's debugger,
x64dbg, or a bespoke analysis harness — is a client of that service. This
cluster maps the service: the debug object model, attach mechanics, the
breakpoint machinery and the anti-debug surface it creates, kernel debugging
transports, and the crash-dump system that serves as debugging's post-mortem
half.

#### The debug object model: DebugPort, Dbgk routines, and the event queue

Every process carries, in its executive process block (`EPROCESS`), a field
historically called the **DebugPort**. At concept level the field's meaning is
simple: when it is set, the process is being debugged, and the value connects
the process to a **debug object** — a kernel object of its own type, created
through `NtCreateDebugObject`, which represents the debugging session itself.

The debug object owns an **event queue**. The kernel-side debugging routines,
collectively the `Dbgk*` family in the kernel, are responsible for turning
things that happen in the debuggee — process and thread creation and exit,
DLL load and unload, exceptions, output-debug-string calls — into **debug
events** and queueing them on the debug object. The debuggee's thread that
generated the event is suspended in place until the debugger answers; this
freeze-in-place property is what makes debugging feel like time stops inside
the target while the rest of the system continues.

The user-mode side of the protocol, at concept level:

- The debugger waits by calling `WaitForDebugEvent`, whose native path runs
  through `NtWaitForDebugEvent` against the debug object handle. The call
  blocks until an event is queued, then returns the event's identity and
  payload: which process and thread, which event kind, and the event-specific
  data (for an exception, the exception code, address, and parameters; for a
  DLL load, the base address and path information).
- The debugger inspects and modifies the frozen target — reads and writes its
  memory, reads and sets its register context — through the ordinary process
  access APIs against the process and thread handles it holds.
- The debugger resumes the target with `ContinueDebugEvent`, whose native path
  records whether the event was handled or should be passed on (the
  distinction that decides, for an exception, whether the debuggee's own
  handlers get their chance). The kernel then unfreezes the thread and, for
  exceptions not handled by the debugger, delivers the exception to the
  process's own structured exception handling chain.

Two consequences of this architecture matter beyond trivia. First, there is
exactly one debug port per process: a process already attached to one
debugger cannot be attached to a second through the same mechanism, a fact
that both multi-tool workflows and anti-debug checks run into. Second, the
event queue is the single chokepoint through which every debug-visible fact
flows — which is why the model is so legible to defenders: the set of things
a debugger can observe is precisely the set of events `Dbgk*` generates, no
more and no less.

Exception events deserve a note on **first chance versus second chance**. The
debugger is offered an exception before the process's handlers run (first
chance) and again, if no handler dealt with it, immediately before the
process would be terminated for an unhandled exception (second chance). Most
exceptions in healthy programs are first-chance noise — handled internally a
moment later — and a debugger configured to break on all first-chance
exceptions will drown its operator; the craft is in the filter set.

#### DebugActiveProcess attach mechanics and protected processes

Attaching to a running process begins with `DebugActiveProcess`, whose native
counterpart associates the caller's debug object with the target process: the
kernel sets the target's debug port, synthesises the initial event sequence
(process creation, thread creations, DLL loads for everything already mapped —
so the debugger can reconstruct the target's state as if it had been present
from birth), and queues those events for the debugger to drain.

The handles involved define the debugger's power:

| Handle | Grants |
|---|---|
| Debug object handle | Receiving events and continuing them; the session itself |
| Process handle (opened at attach) | Memory read/write, context access, termination — the debugger's hands inside the target |
| Thread handles (delivered per thread event) | Per-thread context, suspension and resumption |

Creation debugging — launching the process under the debugger with
`DEBUG_PROCESS` / `DEBUG_ONLY_THIS_PROCESS` creation flags — differs from
attach in one operationally important way: the process is created suspended
inside the debugging relationship from its first instruction, so no
initialisation code runs unobserved. Attach, by contrast, always concedes
whatever the process did before the debugger arrived; malware that performs
its sensitive work in its first milliseconds is exploiting exactly that gap.

**Why debugging a protected process fails.** Access checks gate every step:
opening the target process requires rights that the target's security
descriptor and the caller's token mediate, and for **Protected Process Light
(PPL)** processes the protection is structural, not discretionary. A PPL
process runs with a signer-level protection that the kernel enforces on
handle grants: a caller whose own signer level is lower receives only a
narrow set of rights on the process — critically, not the memory-write and
context rights a debugger needs — regardless of the caller's nominal
privileges, including administrative ones. Anti-malware PPL (the protection
under which registered antimalware services run their user-mode components)
is the common case; the LSASS protection discussed in Cluster C is the same
mechanism applied to the credential store's home. The parent file's treatment
of PPL is the authority; here the point is only the debugging consequence:
`DebugActiveProcess` against a protected target fails with access denied,
and that failure is the mitigation working as designed, not a tooling bug.
Debugging such processes requires either the cooperation of the protected
process's own signer chain or kernel debugging — and kernel debugging a
production machine raises the bar to physical or hypervisor-level control,
which is precisely the intended gradient.

Detachment is a first-class operation (`DebugActiveProcessStop`): the debug
port is cleared, queued events are resolved, and the target continues
unobserved. A debugger that simply exits without detaching takes its
debuggees with it — the kernel terminates processes whose debug object is
destroyed while attached, a behaviour every developer has met once as a
surprise and thereafter as a reason to detach explicitly.

#### Breakpoints: int3, hardware breakpoints, and single-step

A debugger stops a running program at a chosen instruction by one of three
mechanisms, each with a different visibility profile — and that profile is
the whole substance of the anti-debug discussion that follows.

**Software breakpoints (`int3`).** The debugger overwrites the first byte of
the target instruction with `0xCC`, the `int3` opcode, saving the original
byte. Execution reaching that address raises a breakpoint exception
(`STATUS_BREAKPOINT`), which arrives as a debug event; the debugger restores
the original byte, rewinds the instruction pointer by one, sets the context,
and — if the breakpoint is to persist — arranges to re-insert `0xCC` after
the instruction executes. Properties: unlimited in count, usable anywhere
writable-and-executable, and *visible in the target's memory image* — the
byte is really there, readable by the process itself.

**Hardware breakpoints (debug registers).** The x86/x64 debug registers
provide four breakpoint slots, `DR0`–`DR3`, holding linear addresses; `DR7`
is the control register that enables each slot and selects its condition
(execute, write, read/write, and length for data breakpoints), and `DR6` is
the status register reporting which conditions fired. The debugger programs
them by setting the target thread's context. Execution or data access
matching a programmed slot raises a debug exception (`STATUS_SINGLE_STEP`
family delivery). Properties: nothing in memory changes — the code image is
byte-identical — but there are only four slots, they are per-thread, and
they are visible to any code that can read its own thread context.

**Single-stepping (trap flag).** Setting the trap flag (TF) in the thread's
flags register makes the CPU raise a debug exception after exactly one
instruction. This is the mechanism beneath "step into" and "step over"
(step-over being a choreography: breakpoint at the next instruction, or
single-step until a call returns). It is also the slowest way to move through
code and the most event-expensive, which is why tracing a hot loop by
single-step is a beginner's rite of passage and an expert's last resort;
conditional breakpoints and tracepoints exist to avoid it.

The same three mechanisms, viewed as an **anti-debug map** (survey level —
this map serves defenders evaluating detections as much as anyone):

| Surface | What a check observes | Defender's reading |
|---|---|---|
| DebugPort / debug object presence | Whether the process is attached at all (the classic flag queries and native checks all read this fact through different doors) | Presence of a debugger is a weak signal alone — legitimate profiling and crash tooling also attach |
| `int3` bytes in own image | Integrity-checking own code pages finds patched bytes | Code-integrity self-checks also fire on hot-patching and instrumentation; treat as tamper signal, not proof of a debugger |
| Debug registers via thread context | Non-zero `DR0`–`DR3` in a thread that never set them | Stronger signal; few legitimate writers of debug registers exist outside debuggers |
| Timing | Single-stepping and event handling are slow; tight loops measure it | Noisy on loaded machines; usable only as one weighted input |
| Exception-behaviour probes | A debugger's first-chance handling changes which exceptions the process sees | Fragile across debugger configurations; breaks under legitimate crash handlers |

The professional consensus this file follows: anti-debug checks are speed
bumps with detection value, not barriers. Their best use is telemetry —
raising the cost of casual analysis and flagging sessions for a second look —
and any product design that treats them as a security boundary has confused
the two.

#### Kernel debugging: transports, the debug print path, and WinDbg extensions

Kernel debugging attaches a debugger to a *machine* (or virtual machine)
rather than a process: the target kernel itself hosts a debugging stub, the
KD kernel debugger engine, which activates at boot when debugging is enabled
(`bcdedit /debug on` and a configured transport) and on demand at a bugcheck
or a manual break-in.

**Transports.** KD supports several physical and network paths:

| Transport | Character |
|---|---|
| Serial (COM) | The original; slow, universally available, still the fallback on hardware with no other option |
| USB (USB 2.0 debug cable / USB 3.x debug capability) | Faster than serial; requires specific host controller debug support and the matching cable |
| KDNET (network) | The modern default: UDP-based, fast, works over ordinary Ethernet with a supported NIC, authenticated and encrypted with a per-target key exchanged out of band |
| Local / 1394 (historical) | FireWire debugging is legacy; named for completeness when reading old procedures |

Two-machine discipline is the norm — host runs WinDbg, target runs the stub —
with the important exception of virtual machines, where the "cable" is a
virtual serial port or the hypervisor's KDNET equivalent and snapshotting
makes kernel experiments repeatable. **Local kernel debugging** (WinDbg's
local kernel mode on the machine itself) is a restricted cousin: it can read
kernel memory and data structures through a driver-assisted path but cannot
set breakpoints or stop the machine, because the debugger would have to stop
the very kernel it is running on. It answers "what does this structure
contain" questions, not "stop when this happens" ones, and on modern systems
it requires the caller to be running with sufficient privilege (in practice,
elevated, with the local debugging path enabled).

**The debug print path.** `DbgPrint` and its levelled, component-filtered
successors route formatted output to the KD connection when a debugger is
attached, and otherwise into a circular in-memory buffer retrievable with
tools such as Sysinternals DebugView. Production drivers are expected to
keep default-verbosity output near zero: the print path is slow, historically
synchronous, and — a security point — a reliable way to leak pointers and
data into logs if used carelessly during development and left enabled.

**WinDbg extension model.** WinDbg's power is its extension commands — the
`!`-prefixed families implemented by extension DLLs that walk kernel data
structures with type information from symbols:

| Family | Examples | Purpose |
|---|---|---|
| Analysis | `!analyze -v` | Automated crash analysis: probable bucket, faulting stack, first-pass culprit |
| Process/thread | `!process`, `!thread` | Walk process lists, dump per-process detail, inspect stacks |
| Pool | `!pool`, `!poolused`, `!pooltag` | The Cluster A tooling, from the kernel side |
| Memory | `!pte`, `!vtop`, `!address` | Virtual-to-physical translation, address-space layout |
| Locks/sync | `!locks`, `!deadlock` (with Verifier) | Lock ownership and contention diagnosis |
| Object/handle | `!object`, `!handle` | Object manager namespace and handle tables |

Symbols are the substrate: without matching PDBs, structure walks degrade to
raw memory reading. The public Microsoft symbol server supplies OS symbols;
driver vendors supply their own, and a dump triage that begins "first, fix
the symbol path" is not pedantry — half of all wrong crash conclusions are
symbol failures wearing an analysis costume.

#### Crash dumps: types, the dump stack, and bugcheck triage

When the kernel detects an inconsistency from which it cannot safely
continue, it calls `KeBugCheckEx`, which takes a bugcheck code and four
parameters, halts the system in a controlled way, and — if configured —
writes a crash dump. The bugcheck code is a taxonomy, not a diagnosis: each
code names a *family* of failure (`DRIVER_IRQL_NOT_LESS_OR_EQUAL`,
`PAGE_FAULT_IN_NONPAGED_AREA`, `KERNEL_DATA_INPAGE_ERROR`, the pool
corruption family, and so on), and the four parameters carry the code-specific
evidence (addresses, IRQLs, object pointers) that `!analyze` interprets.

**Dump types** trade completeness against size and write time:

| Type | Contents | Typical use |
|---|---|---|
| Small memory dump (minidump) | Bugcheck data, loaded driver list, the crashing context and stack; 64 KB-class artefact in a per-incident file | Fleet telemetry; first-pass bucketing across many machines |
| Kernel memory dump | All kernel-space memory in use at crash time | The workhorse for driver and pool diagnosis |
| Complete memory dump | Entire physical RAM | Required when the fault implicates user-mode state of a process; very large |
| Automatic memory dump | Kernel dump by default, with system-managed paging-file sizing that can expand for complete capture | The modern default on client systems |
| Active memory dump | Complete dump filtered to pages active/relevant at crash time | Datacenter-scale machines where complete dumps are impractical |

**The dump stack.** Writing a dump during a bugcheck happens in a degraded
system — interrupts off, the crashing CPU in a special context — so the I/O
path is deliberately minimal: the crash dump driver stack writes through a
pre-validated path to the paging file on the boot volume (or a dedicated
dump file/device where configured), and the dump is moved to its final
location (`MEMORY.DMP`, or the minidump folder) at next boot. **DumpFilter**
drivers are registered filters permitted to transform data as it is written —
encryption of dump content for compliance is the canonical use — and they
run under severe constraints because they execute inside that degraded path.
Two operational corollaries: a misconfigured or undersized paging file is the
most common reason a fleet "doesn't produce dumps", and a dump is a memory
image of the whole machine — it contains whatever secrets were resident,
which is why dumps are handled as sensitive artefacts in any mature incident
process and why Cluster C's at-rest discussion treats dump access as
credential access.

**Triage discipline for blue screens.** A repeatable order of operations
beats inspiration:

1. **Fix symbols first.** No conclusion outranks a symbol check.
2. **Bucket before you solve.** `!analyze -v` output, the bugcheck code, and
   the faulting module separate "this exact crash, seen fleet-wide after
   Tuesday's driver update" from "one machine, once". Recurrence pattern is
   evidence; a single dump is an anecdote with registers.
3. **Read the stack sceptically.** The top frame is where the inconsistency
   was *detected*, which for pool corruption is routinely a different driver
   than the one that *caused* it — the corrupting write happened earlier, in
   another component, and the victim tripped over it later. Corruption-class
   bugchecks argue for Verifier on a repro system, not for patching the
   driver named on the blue screen.
4. **Correlate with change.** Driver versions, recent updates, new hardware.
   Most production blue screens are change-shaped.
5. **Preserve the artefact and its context.** Dump, `!analyze` output, OS
   build, driver inventory — the set travels together or the investigation
   restarts from zero at every handoff.

#### Choosing the debugging surface: a summary discipline

The sections above reduce to a selection rule that experienced engineers
apply almost unconsciously:

| Question shape | Surface |
|---|---|
| "What is this structure / counter / list right now?" | Local kernel debugging or a live dump snapshot — read-only tools suffice |
| "Stop when this code runs / this memory changes" | Two-machine (or VM) kernel debugging for kernel code; user-mode debugging for process code |
| "Why did it crash last night?" | The dump, with symbols, triaged by the discipline above — never a live session |
| "Why does it misbehave only under load / over days?" | Tracing and logging (ETW, debug print at controlled verbosity), because attaching a debugger changes timing and hides the fault |
| "Can this protected component be inspected?" | Only through its own signer chain or a kernel debugger the platform owner controls — and if neither is available, that unavailability is the mitigation reporting itself |

The last row closes the loop with Cluster A's lesson: across pool hardening,
PPL, and dump handling, modern Windows consistently trades observability for
integrity at the same boundaries — and a security assessment that records
where it *could not* look, and why, is more accurate than one that treats
every closed door as a tooling failure.

### Cluster C — Credential Stores at Rest

Clusters A and B dealt with memory in motion. This cluster deals with
credentials at rest: the hives and protected stores where Windows keeps the
material that proves identity, how that material is encrypted, and — the
grading question for every finding in this area — exactly what access an
attacker needs before "found the store" becomes "recovered the secret".
The recurring discipline is to separate three things that incident reports
constantly conflate: the *location* of a store, the *keys* that protect it,
and the *live process* that can decrypt it on demand. Each store below is
assessed on all three axes.

#### SAM internals: hive structure, F and V values, and the bootkey

The Security Account Manager (SAM) is both a service and a database. The
database lives in the SAM registry hive, loaded at boot from
`%SystemRoot%\System32\config\SAM` and visible — to the system itself — under
`HKLM\SAM`. Ordinary administrators cannot read the hive's account keys
through the registry API while the system is running; the ACLs grant access
to SYSTEM, and the file on disk is locked open by the running system. Both
facts shape the extraction prerequisites discussed at the end of this cluster.

**Structure at concept level.** Under the SAM hive, account data is organised
by domain (the built-in domain and the account domain on a standalone machine;
member machines keep local accounts here while domain accounts live in Active
Directory's database on domain controllers — the SAM on a workstation holds
*local* accounts only). Each account is keyed by its relative identifier
(RID), and each account key carries two values that matter:

| Value | Contents at group level |
|---|---|
| **F value** | Fixed-length account control data: password policy state for the account, logon counters, account flags (disabled, locked, password-not-required), timestamps for last logon, password change, and lockout |
| **V value** | Variable-length descriptor-structured data: the username, full name, comment fields, and — the point of the exercise — the password hashes, stored as a series of length/offset-described entries within the value |

The hashes in the V value are not stored in the clear, and they are not
stored under a single scheme across history. Two hash forms matter:

- The **LM hash**, a legacy construction from the LAN Manager era, is broken
  by modern standards in every respect — it is unsalted, case-insensitive,
  and splits the password into two independently attackable halves. Windows
  has not stored LM hashes by default since Windows Vista-era policy
  (`NoLMHash`), and a V value containing an LM field on a modern system
  almost always contains the well-known empty-LM placeholder rather than a
  real hash. Finding a *real* LM hash is a finding about legacy configuration,
  graded accordingly.
- The **NT hash** is MD4 over the UTF-16LE encoding of the password. It is
  unsalted and extremely fast to compute, which is why a recovered NT hash is
  directly usable in two distinct ways: as input to offline password cracking
  at very high rates, and — because NTLM authentication consumes the hash
  itself as the credential — as a pass-the-hash credential without cracking
  it at all. An NT hash is therefore graded as credential-equivalent, not as
  a hint toward a credential.

**The bootkey (syskey) history and its current state.** The hashes in the SAM
are encrypted at rest under a key derived from the **bootkey**, the value
long known by its tool name, syskey. The bootkey is not stored anywhere as a
contiguous value: it is assembled from pieces held in the class names of
four specific keys in the SYSTEM hive, permuted according to a fixed
permutation. Any offline SAM reader therefore needs *two* hives — SYSTEM for
the bootkey, SAM for the encrypted hashes — a pairing that recurs throughout
this cluster and is worth stating as a rule: **Windows at-rest credential
stores are almost never single-file compromises.**

The syskey feature has a history that confuses older documentation. In its
Windows NT 4 / 2000-era form, the System Key could optionally be protected
further — stored on a floppy disk or gated by a startup password — modes
that survived as a configurable option for many releases. Those optional
modes were removed in later Windows 10 releases: the bootkey encryption of
the SAM remains (hashes are still not plaintext in the hive), but the
floppy/startup-password ceremony is gone, and modern guidance treats the
bootkey as an obfuscation-and-binding layer rather than a user-held secret.
The practical consequence for grading: offline access to SYSTEM+SAM hive
copies is sufficient for hash recovery with public tooling, full stop. The
bootkey raises the requirement from "one file" to "two files from the same
machine"; it does not make hive theft survivable, and reports should not
describe syskey as protecting against an attacker who already has both hives.

**LSASS's role versus offline SAM reading.** While the system runs, the SAM
service (inside LSASS, `lsass.exe`) owns the hive and services authentication
against it. Offline reading — booting other media, or working from hive
copies obtained through Volume Shadow Copy, backup APIs, or a hypervisor —
bypasses the live service entirely and never touches LSASS memory. The two
paths yield overlapping but distinct material:

| Path | Yields | Prerequisites |
|---|---|---|
| Offline SAM (SYSTEM+SAM hives) | Local account NT hashes (and any legacy LM), account metadata | Read access to hive copies: local admin plus a copy mechanism (VSS, backup privilege), offline disk access, or a VM snapshot |
| Live LSASS access | Logon-session credentials for interactive and network logons, tickets, and the material LSASS currently holds for all its providers | Code execution able to open LSASS with the required rights — gated by PPL and Credential Guard where present |

Conflating the two is the most common grading error in this area. "Attacker
can read the SAM" and "attacker can read LSASS memory" are different findings
with different prerequisites, different yields, and different mitigations.

#### DPAPI in depth: master keys, blobs, and backup keys

The Data Protection API (DPAPI) is Windows' answer to a universal developer
problem: an application needs to store a secret — a saved password, a private
key, a token — in a way that survives restarts but is not plaintext on disk.
Applications call `CryptProtectData` and receive an opaque **blob**;
`CryptUnprotectData` reverses the operation. Browsers' stored-password
vaults, credential manager entries, many applications' saved-login stores,
and parts of Windows itself are DPAPI consumers. The public contract is
documented in Microsoft's "Windows Data Protection" documentation family;
what follows is the key hierarchy that contract rests on, because the
hierarchy *is* the security analysis.

**Master keys.** DPAPI does not encrypt blobs directly with a password. Each
user has one or more **master keys** — random keys, stored on disk under the
user's profile in the `Microsoft\Protect\<SID>` directory, each in a file
named by its GUID. A master key file is itself encrypted: for a user master
key, under a key derived from the user's logon password (so a password change
requires re-wrapping, which Windows handles at logon by keeping the
credential history needed to unwrap older master keys — the reason a
*reset* password, imposed administratively without the old password, can
orphan DPAPI data that a *changed* password preserves). The current master
key's GUID is recorded in the `Preferred` file beside the keys.

**User keys versus machine keys.** The scope flag at protect time chooses the
hierarchy:

- **User scope** (the default): the blob is encrypted under the calling user's
  master key. Only that user, on that machine, in a context that can unwrap
  the master key, can decrypt it. This is the scope behind per-user browser
  vaults and saved credentials.
- **Machine scope** (`CRYPTPROTECT_LOCAL_MACHINE`): the blob is encrypted
  under the machine's DPAPI key material, held under SYSTEM's protection in
  the LSA's domain. Any process running as any user *on that machine* that
  can call the unprotect API in an authorised context can decrypt it —
  machine scope trades user binding for service practicality, and findings
  involving machine-scope blobs are graded against "local code execution",
  not against a specific user's compromise.

**Blob structure at group level.** A DPAPI blob is a self-describing
envelope: a version and provider GUID, the GUID of the master key that
protects it, algorithm identifiers for the key derivation and encryption in
use, an encrypted session key, the ciphertext, and an integrity value over
the whole. Nothing in the blob is secret except the ciphertext's content —
the structure tells an analyst exactly which master key to obtain, which is
why DPAPI forensics is always a two-step: identify the blob's master key
GUID, then hunt that master key and the means to unwrap it.

**System and machine material.** The machine-scope keys and the SYSTEM-side
master keys live under the corresponding Protect directories for the machine
accounts, protected in turn by the **LSA key** (see the LSA secrets section
below). The chain is the point: DPAPI machine material depends on the LSA
key, the LSA key depends on the bootkey, and the bootkey depends on the
SYSTEM hive. Every layer is documented behaviour; the chain is what turns
"SYSTEM hive plus the Protect folders" into a full offline decryption kit,
and what makes hive-and-profile theft a graded incident rather than a
curiosity.

**DPAPI-NG.** DPAPI-NG (the "NG" generation, exposed through the
`NCryptProtectSecret`-family APIs) generalises the protection target from
"this user" or "this machine" to a **protection descriptor**: a rule naming
a principal — a user, a group, a machine, a web credential, or a SID — to
whom the secret is protected, evaluated with Active Directory participation
where the descriptor requires it. It is the mechanism behind several modern
Windows and Office protection features where a secret must be openable by a
*set* of identities rather than one key holder. At concept level for this
file: DPAPI-NG findings are analysed by reading the descriptor first, because
the descriptor states the intended access set, and a blob whose descriptor
names a broad group is a different finding than the same ciphertext under a
single-user descriptor.

**Backup keys and the domain DPAPI backup key.** Master keys would be
single points of catastrophic loss — forget the password, lose every saved
secret — so DPAPI includes recovery by design, and the recovery path is part
of the attack surface by the same design:

- **Local backup.** A user master key is additionally wrapped for recovery
  under a local backup mechanism tied to the machine, so that authorised
  local recovery flows can restore access.
- **Domain backup key.** In an Active Directory domain, each user master key
  is also encrypted to a **domain-wide DPAPI backup key**: an RSA key pair
  whose public half is distributed to machines (so master keys can be wrapped
  to it at creation) and whose private half is held on domain controllers,
  in the domain's configuration, protected as one of the most sensitive
  objects in the directory. Possession of the domain backup private key
  unwraps the backup copy of *any domain user's master key*, and therefore
  decrypts that user's DPAPI blobs — all of them, for the lifetime of that
  backup key. Compromise of the domain backup key is graded as a
  domain-persistent, retroactive credential compromise: rotating it does not
  re-wrap master keys already issued, so historical blobs remain decryptable
  to the key's holder indefinitely. This single fact drives the key's
  handling rules on DCs and in backup protection, and it is the standard
  example of why "the DC was only briefly exposed" is not a reassuring
  sentence.

**Why DPAPI findings are graded by access needed to decrypt.** A DPAPI blob
alone is ciphertext under a key the finder does not have. Reports therefore
grade on the decryption prerequisite actually demonstrated:

| Artefact in hand | What it proves | What it does not prove |
|---|---|---|
| Blob only | An application stored a secret with DPAPI; the master key GUID and scope are known | That the secret is recoverable by the finder |
| Blob + the user's live logon session (code running as that user) | Decryptable via the API in context — DPAPI is transparent to same-user code | Anything about other users or the machine |
| Blob + master key file + user's password (or its hash, via the derivation) | Offline decryption, no live session needed | Machine-scope or other-user material |
| Blob + SYSTEM/SECURITY hives + machine Protect material | Machine-scope decryption offline | Per-user blobs without their master keys |
| Domain backup private key | Every domain user's master key backups, hence their blobs | Local-account and non-domain material |

The middle row is the one most often misgraded in both directions: malware
running as a user *can* decrypt that user's DPAPI vault through the API —
DPAPI never promised otherwise, because its threat model is offline theft
and other-user access, not same-user code execution. A finding phrased as
"DPAPI broken" for same-user decryption is wrong; a finding phrased as
"no issue, DPAPI is encrypted" for a report that exfiltrated master keys
plus password hashes is equally wrong. Grade the key material, not the blob.

#### LSA secrets at rest: Policy\Secrets, service accounts, and cached logons

The SECURITY hive holds the Local Security Authority's own store. Its
centrepiece is the `Policy\Secrets` key: a set of named secret entries, each
stored encrypted under the **LSA key**. The LSA key itself is stored in the
SECURITY hive's policy area, encrypted under the bootkey — the same chain
met in the DPAPI section: SYSTEM hive yields the bootkey, the bootkey
unwraps the LSA key, the LSA key unwraps the secrets. An offline reader with
SYSTEM+SECURITY hives therefore recovers LSA secrets wholesale; a live
reader needs SYSTEM-level execution, because the running LSA only exposes
this material to the system itself.

**The practical population of Policy\Secrets.** What actually lives there,
on a typical machine, is operational rather than glamorous — and operational
is what makes it valuable:

- **Service account passwords.** Services configured to run as a user account
  (rather than LocalSystem or the virtual service accounts) need their
  password at service start, before any user logs on. The password is stored
  as an LSA secret (under the service's `_SC_<ServiceName>` entry family).
  Every "run this service as a domain account" configuration decision is
  therefore also a "store that account's plaintext-equivalent password,
  reversibly encrypted, on this machine" decision. The password is
  recoverable in cleartext by anyone who completes the hive chain — LSA
  secrets are *reversible by design*, unlike SAM hashes.
- **Scheduled task credentials.** Tasks configured to run as a specific user
  with a stored password place that credential in the same protected-store
  ecosystem (task credentials are held through the LSA/DPAPI machinery
  depending on the task's configuration). The audit question is identical:
  enumerate tasks and services running as named accounts, and you have
  enumerated the machine's reversibly-stored password population.
- **Auto-logon and legacy application secrets**, where configured, and the
  machine's own account material (below).

The defensive programme writes itself: prefer virtual service accounts,
group Managed Service Accounts (gMSA — whose passwords are managed by the
domain, rotated automatically, and never typed or stored by an admin), and
LocalSystem over named-account services; and audit `Policy\Secrets`
population indirectly by auditing service and task configurations, which are
visible without touching the secrets themselves.

**NL$KM and the machine account.** The machine's own domain account password
— the credential the computer itself authenticates with — is stored as the
`NL$KM` LSA secret. It is long, random, machine-managed, and rotated by the
domain policy; its recovery from hives is primarily significant as proof of
full LSA compromise and as a stepping stone (a machine account is a domain
principal with its own rights), rather than as a human-usable password.

**Cached domain logons: MSCASH2 / DCC2.** When a domain user logs on
interactively to a machine, Windows caches a verifier so the user can log on
again when no domain controller is reachable — the laptop-on-a-plane
requirement. The cached entries live in the SECURITY hive under the
`Cache` area (`NL$` entries), one per cached logon, bounded by the
`CachedLogonsCount` policy. The current format, MSCASH2 (also called DCC2),
is derived as follows at concept level: the user's NT hash is combined with
the lowercased username through PBKDF2-HMAC-SHA1 with **10240 iterations**,
producing the cached verifier. Properties that follow, and that grading
depends on:

- DCC2 is a *verifier*, not the NT hash and not the password: it cannot be
  passed directly in NTLM authentication (no pass-the-hash with a DCC2
  value), because the username is mixed into the derivation.
- It is crackable offline, but at PBKDF2 cost: 10240 iterations of HMAC-SHA1
  over a fast underlying hash makes DCC2 cracking orders of magnitude slower
  per guess than raw NT hash cracking — slow enough that password quality
  actually decides the outcome, unlike the NT hash case where weak and
  mediocre passwords alike fall quickly.
- Its presence is a policy decision: `CachedLogonsCount` can be set to zero
  on machines that never need offline domain logon (fixed workstations,
  servers), removing the store entirely — the cleanest mitigation in this
  whole cluster, and one whose absence on a server is a legitimate,
  precisely-scoped finding.
- The older DCC1 format (MSCASH), where encountered on legacy systems, lacks
  the iterated derivation and is graded far more severely; distinguishing
  the two formats is part of reading a cache finding correctly.

#### SECURITY hive, extraction prerequisites, and the LSASS boundary

The stores above assemble into a single prerequisites table — the reference
form of this cluster's grading discipline:

| Target material | At-rest sources required | Live alternative |
|---|---|---|
| Local account NT hashes | SYSTEM hive (bootkey) + SAM hive | LSASS/SAM service access as SYSTEM |
| LSA secrets (service passwords, NL$KM) | SYSTEM hive (bootkey) + SECURITY hive (LSA key, secrets) | SYSTEM-level code calling the LSA in context |
| Cached domain logons (DCC2) | SECURITY hive (Cache entries); bootkey chain for the store's encryption | — (the cache is an at-rest artefact by nature) |
| Machine-scope DPAPI | LSA key chain + machine Protect directory | Any authorised local context calling unprotect |
| User DPAPI blobs | User Protect directory (master keys) + user's password, its history, the local backup path, or the domain backup key | Code running as that user, calling unprotect |
| Logon-session credentials, tickets, in-memory keys | Not at rest — do not exist in the hives | LSASS memory access (PPL/Credential Guard gated) |

Three closing principles organise the whole cluster:

1. **Hives travel in pairs and chains.** SYSTEM is the root of nearly every
   at-rest chain on the machine. Protecting hive copies — through VSS
   access control, backup ACLs, BitLocker on offline disks, and treating VM
   snapshots and crash dumps as hive-equivalent — is the control that the
   prerequisites table actually prescribes. BitLocker deserves its exact
   credit: it defeats the *offline disk* path completely, and does nothing
   against a live admin copying hives through the running OS, which is why
   both paths appear separately in every honest assessment.
2. **At-rest access and LSASS access are different incidents.** Hive theft
   is a file-access event, detectable in file and VSS telemetry, yielding
   the at-rest population. LSASS memory access is a process-access event,
   gated by PPL and isolated by Credential Guard (which moves the credential
   material into a virtualisation-isolated trustlet the normal kernel cannot
   read — the parent file's VBS treatment is authoritative), yielding the
   live population. Detection engineering, scoping, and credential-rotation
   decisions differ between the two; a report that merges them will rotate
   the wrong secrets.
3. **Rotation scope follows the chain.** If SYSTEM+SECURITY+SAM left the
   building, the rotation set is: every local account password, every
   service/task account password stored on the machine, the machine account,
   and — if user Protect material or the domain backup key is implicated —
   the affected users' passwords *and* their DPAPI-protected stores (a
   password change re-wraps master keys; secrets already decrypted by the
   attacker are rotated individually, because they were, in effect,
   disclosed in plaintext). Scoping rotation from the prerequisites table,
   rather than from whichever artefact a tool happened to print, is the
   difference between an incident that closes and one that recurs.

#### Worked example: grading a hive-theft finding

A monitoring alert reports that a workstation's Volume Shadow Copy was
mounted by an unusual process and that copies of three files left the
machine: `SAM`, `SYSTEM`, and `SECURITY`, together with one user's
`Protect` folder. Graded with this cluster's tables, the finding resolves
into precise statements instead of a generic "credentials compromised":

- SYSTEM+SAM completes the bootkey chain for the SAM: **all local account
  NT hashes are treated as disclosed**, crackable at NT-hash rates and
  usable directly for pass-the-hash where local accounts are shared across
  machines — which converts a one-machine incident into a lateral-movement
  review of every machine sharing those local passwords.
- SYSTEM+SECURITY adds the LSA key: **every LSA secret is treated as
  disclosed in cleartext**, so the rotation list is built by enumerating the
  machine's services and scheduled tasks that run as named accounts, plus
  the machine account itself. The DCC2 cache entries are treated as
  disclosed verifiers — crackable at PBKDF2 cost, so the domain users with
  cached logons on this machine are prioritised by password strength, with
  weak-password accounts rotated first.
- The user's `Protect` folder alone does **not** complete that user's DPAPI
  chain: without the user's password, its history, a live session, or the
  domain backup key, the master keys stay wrapped. The report records the
  user's blobs as *at risk pending password strength*, not as decrypted —
  and flags that if the same actor later obtains the password hash by any
  route, the DPAPI store falls retroactively.
- Nothing in the artefact set touches LSASS memory: logon-session-only
  material (tickets, session keys for users who never had cached logons or
  local accounts here) is **not** in scope of this incident, and the report
  says so explicitly, so responders do not rotate the whole domain on a
  workstation hive theft — nor under-rotate the service accounts that the
  LSA secrets genuinely exposed.

That is the cluster in one paragraph: name the files, walk the chain, state
what each completed chain discloses, state what it does not, and let the
rotation list fall out of the prerequisites table rather than out of alarm.

#### References for this section

- Russinovich, M., Solomon, D., Ionescu, A., et al. *Windows Internals*
  (Microsoft Press) — memory management and pool allocation, the debugging
  support routines and debug object, and the security reference monitor /
  LSA / SAM chapters across the 7th edition volumes.
- Microsoft Learn — `ExAllocatePool2`, `ExFreePoolWithTag`, and the pool
  allocation documentation family, including the guidance deprecating
  `ExAllocatePoolWithTag` and the `POOL_FLAGS` reference.
- Microsoft Learn — "Windows Data Protection" documentation family:
  `CryptProtectData`, `CryptUnprotectData`, DPAPI master key and backup key
  concepts, and the DPAPI-NG / `NCryptProtectSecret` protection descriptor
  documentation.
- Microsoft Learn — WinDbg documentation family: kernel debugging setup
  (KDNET, USB, serial), the debugger extension command reference (`!pool`,
  `!poolused`, `!analyze`, `!process`), local kernel debugging, and the
  crash dump configuration and bugcheck code reference families.
- Allievi, A. — published research on the Windows kernel pool allocator and
  the segment heap transition (Windows 10 version 2004 era), the standard
  public internals reference for the modern kernel pool.
- Microsoft Learn — Driver Verifier documentation family (pool tracking,
  special pool) and the PoolMon / pooltag tooling documentation in the
  Windows Driver Kit documentation.

## Sources & references

All mechanism descriptions, boundary definitions and servicing positions in this file should be checked against the primary Microsoft documentation families below before they are quoted in a client report. Product documentation is the authority for what a mechanism is designed to do; the host's measured state is the authority for what it is doing.

- Microsoft Learn — Windows security documentation: the documentation family covering Windows security baselines, operating-system security architecture, exploit protection, and the configuration references for the policies named in this file.
- Microsoft Learn — Virtualization-Based Security and Credential Guard documentation: the family covering VBS architecture, Credential Guard scope and requirements, memory integrity (HVCI), enablement and lock options, and compatibility notes.
- Microsoft Learn — LSA protection documentation: the material covering running LSASS as a protected process, the RunAsPPL configuration, UEFI lock behaviour and plug-in signing requirements.
- Microsoft Learn — Secure Boot, Trusted Boot and measured boot documentation, together with the TPM documentation family: covering the boot chain, signature databases, Platform Configuration Registers, TPM readiness and device health attestation.
- Microsoft Learn — Windows Defender Application Control and AppLocker documentation families: covering policy design, rule types, audit and enforced modes, policy signing, supplemental policies and deployment.
- Microsoft Learn — access control and authorization documentation: the family covering security descriptors, access checks, tokens, privileges, integrity levels and the authorization APIs that the opening sections of this file describe.
- Microsoft Learn — User Account Control documentation: covering the split-token model, elevation, auto-elevation, policy levels and the secure desktop.
- Microsoft Security Response Center — security servicing criteria for Windows: the published criteria defining the security boundaries listed in this file and the configurations Microsoft does not treat as boundaries. Consult the current version and record the version and date consulted.
- Microsoft Sysinternals documentation: the documentation for Process Explorer, Sigcheck, AccessChk and the related utilities, covering what each tool reports and how to interpret its output.
- Windows Internals (Microsoft Press), by the Russinovich, Solomon and Ionescu author line: the standard reference for the kernel, object manager, security reference monitor, token and session architecture underlying this file.
- Microsoft Learn — Control Flow Guard and Control-flow Enforcement Technology / hardware-enforced stack protection documentation: covering CFG build and runtime behaviour, CET compatibility and per-process enablement.
- Microsoft Learn — Device Guard and Win32_DeviceGuard reporting documentation: covering the status surfaces used to distinguish configured from running security services.
- Browser vendor sandbox documentation for the browser actually in scope — for Microsoft Edge, Microsoft's browser security and sandbox documentation: covering the renderer model, AppContainer-based confinement deployment and site isolation as implemented in the tested build.

- Windows Internals, Part 2 (Microsoft Press): the companion volume covering the memory manager, I/O system, cache manager and the remaining kernel subsystems that the deep-dive sections draw on.
- Windows Kernel Programming (Pavel Yosifovich): the practitioner reference for driver development, kernel callbacks, filter drivers and the I/O model used across the deep dives.
- Microsoft Learn — Windows Driver Kit documentation families: covering the I/O manager, object manager routines, registry callbacks, minifilter development and the kernel-mode API surface named in the deep dives.
- Microsoft Learn — Event Tracing for Windows and kernel-mode ETW documentation: covering providers, sessions, consumers and the Threat-Intelligence provider's documented behaviour.
- Public ALPC research by James Forshaw (Google Project Zero): the reference body for ALPC port mechanics and the historical local-privilege-escalation classes discussed in the IPC deep dive.
- Public kernel pool allocator research by Andrea Allievi: covering the segment-heap-based kernel pool allocator and the header-encoding mitigations described in the pool deep dive.

Reference discipline:

- Cite the documentation family and the specific article title in a report's bibliography; do not cite a search result, a blog summary or another assessor's slide deck for a mechanism definition.
- Where documentation and observed host behaviour disagree, report the behaviour as the finding and the documentation as the expectation. Both halves are required for the finding to be actionable.
- Boundary and servicing claims age. Re-check the servicing criteria at the start of each engagement rather than carrying a previous engagement's copy forward.

## Self-check

Before this file, or any report produced from it, is treated as finished, work through this checklist honestly. An unchecked box is a stated gap, not a detail to smooth over.

- [ ] The whole file was read before editing, including the heading-less tail, and no mechanism is covered twice under different names.
- [ ] The mitigation assessment table ends with complete rows and a closing separator; no partial or dangling row remains.
- [ ] Virtualization-Based Security and HVCI are covered, with configured separated from running.
- [ ] Credential Guard is covered, with its protected scope and its explicit non-scope both stated.
- [ ] LSA protection (RunAsPPL) is covered, including its UEFI lock variant and its distinction from Credential Guard.
- [ ] Secure Boot and TPM measured boot are covered, including PCRs, sealing, revocation currency and the BitLocker protector relationship.
- [ ] Microsoft's security-boundary definition and servicing criteria are covered, including the named non-boundaries.
- [ ] The Tooling section names only real tools, describes their capabilities, and invents no flags, switches or output fields.
- [ ] The Evidence & reporting section defines the Evidence -> Finding -> Path format and the per-host mechanism state table with a controlled state vocabulary.
- [ ] Defence notes, Common mistakes and Sources & references are present, in that order, after Evidence & reporting.
- [ ] Sources are given as documentation families that exist; no reference was invented to fill the section.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.
- [ ] Severity language throughout follows the boundary definition: administrator-to-kernel and UAC filtered-to-full are not reported as boundary crossings.
- [ ] Audit mode is never described as enforcement anywhere in the file.
- [ ] Configured is never described as running anywhere in the file.
- [ ] The final line of the file is the Muse-Red authorship footer, exactly as specified, with nothing after it.

*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
