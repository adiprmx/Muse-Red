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
