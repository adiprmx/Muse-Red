---
name: privesc-windows
description: Systematic Windows privilege escalation assessment for authorized lab and owned hosts covering tokens, services, UAC and credential stores with proof-of-concept validation.
---

# Windows Privilege Escalation
Assess a standard Windows account for safe, provable paths to administrator or SYSTEM on owned or lab hosts only.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
Privilege escalation on Windows is the movement from a standard
or restricted account to a higher integrity or privilege level,
most often local administrator, SYSTEM, or a service account with
materially greater rights. The operating system draws these
boundaries with security identifiers, access tokens, integrity
levels, privileges, service configuration, and access control
lists on files, registry keys, and securable objects.

> **The principle:** Escalation rarely comes from one dramatic flaw. It comes from a writable service binary, an unquoted path, a token privilege left enabled, a credential stored where a standard user can read it, or an installer that always runs elevated. Each item looks minor alone. Together they form a complete path.

This skill treats escalation as an assessment discipline:

- Enumerate the account, token, and system completely first.
- Inventory services, scheduled tasks, startup items, drivers,
  and installed software that run with higher privilege.
- Check access control on every file, directory, registry key,
  service, and named object those privileged components trust.
- Validate one safe path at proof-of-concept level, prove it by
  reading a protected test file or writing a harmless marker as
  the target identity, and stop there.
- Record exact evidence and restore the host to its prior state.



## When to use
Use this skill when all of the following are true:

- You already hold a legitimate standard-user, restricted, or
  service account session on a Windows host.
- The owner, lab brief, or engagement explicitly includes local
  privilege escalation in scope.
- You must answer whether that account can reach administrator
  or SYSTEM, and show exactly how, with evidence.

Typical triggers:

- Hardening review of a workstation image or server build.
- Lab exercise on an owned virtual machine or test domain host.
- Validating a fix for a previously reported service, task, or
  permission weakness.
- Assessing what a compromised standard account or application
  service account could have reached on the same host.
- Pre-production sign-off for a kiosk, point-of-sale, or shared
  workstation build where users must remain standard users.

Do not use this skill when:

- You have no account on the host yet. That is initial access,
  governed by a different phase and authorization.
- Only passive review was approved on a shared production host.
  In that case enumerate read-only and report candidates without
  validating them.
- Validation would require disabling endpoint protection,
  rebooting into an altered state, or risking data loss. Report
  the candidate and stop.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No service change, token test, registry write, or exploit check runs until this record exists.

Record these fields before you begin:

| Field | What to record |
|---|---|
| Target host | Hostname, IP, VM or lab identifier, Windows edition |
| Account start point | Username, domain or local, groups, integrity level |
| Authorizer | Name or role of person or system granting permission |
| Permission basis | Ticket, lab brief, owner request, or engagement letter |
| Scope in | Accounts, services, techniques, and time window allowed |
| Scope out | Accounts, data, domains, or techniques excluded |
| Domain context | Workgroup or domain, and whether domain is in scope |
| Proof allowed | Marker file, test file read, or identity output only |
| Cleanup duty | Services, tasks, files, and settings to restore |
| Stop conditions | Crash, outage, lockout, or out-of-scope discovery |

Authorization rules:

1. Own host or lab host only, unless a written engagement says
   otherwise in explicit terms.
2. Local escalation scope does not automatically include domain
   escalation, other hosts, or other users' data.
3. Never validate from an account obtained outside scope.
4. Prove impact with a planted protected test file or a harmless
   marker, never by reading real user data when a test file
   proves the same point.
5. Changing a service, task, or registry value is an active step.
   It needs to be inside the recorded scope and time window.
6. Disabling or tampering with endpoint protection is out of
   scope unless the authorizer names it explicitly.
7. If you find a path into another tenant, user, or domain
   outside scope, stop, record the boundary, and notify the
   authorizer instead of exploring.
8. Keep a timestamped log of every active step from here on.

## Workflow
```mermaid
flowchart LR
    A["1 · Stabilize and record the starting point"] --> B["2 · System and patch profile"] --> C["3 · Users, groups, and logon sessions"] --> D["4 · Privilege configuration inventory"] --> E["5 · Permission and credential sweep"] --> F["6 · Candidate ranking"] --> G["7 · Proof-of-concept validation"] --> H["8 · Cleanup and reporting"]
```

Work in numbered phases in order. Privileged components on
Windows are numerous and interconnected; skipping enumeration
to chase one lead routinely misses the safest provable path.

### Phase 1 - Stabilize and record the starting point
1. Record hostname, date, timezone, Windows version and build.
2. Capture current identity, groups, and token privileges.
3. Capture integrity level of your session.
4. Note how you arrived: interactive logon, remote desktop,
   remote shell, or service account context.
5. Record whether the session is elevated or filtered by UAC.
6. Save all output to your evidence log with timestamps.

### Phase 2 - System and patch profile
1. Record edition, build, architecture, and install date.
2. List installed hotfixes and last patch date.
3. Identify endpoint protection and its current state, read-only.
4. Note virtualization platform and whether the host is a VM.
5. Record system directories, page file, and drive layout.
6. Check device driver signing and test-signing state, read-only.

### Phase 3 - Users, groups, and logon sessions
1. List local users, enabled state, and last logon where visible.
2. List local groups, especially Administrators and other
   privileged or service-related groups.
3. List current logon sessions and who owns them.
4. Check for shared, generic, or built-in accounts in use.
5. Review profile directories and their access control.

### Phase 4 - Privilege configuration inventory
1. Enumerate all services, their run-as account, start type,
   binary path, and your access rights to each service.
2. Enumerate scheduled tasks that run elevated or as SYSTEM,
   including their actions and triggers.
3. Enumerate startup programs, Run keys, and logon scripts.
4. List installed applications and their install locations.
5. List third-party drivers and their file locations.
6. List listening network services and named pipes with owners.

### Phase 5 - Permission and credential sweep
1. Check access control on service binaries, their directories,
   and every directory in each binary path.
2. Check access control on task files, scripts, and the folders
   that contain them.
3. Check registry keys trusted by services and startup items.
4. Search readable configuration files, scripts, and unattended
   installation files for embedded secrets by type.
5. Review credential stores available to your account and note
   which stores exist; do not extract beyond scope.
6. Record candidates only; do not use any found credential until
   you confirm it is inside scope.

### Phase 6 - Candidate ranking
1. List every candidate path from phases 2 to 5.
2. Score each by reliability, impact, noise, and reboot need.
3. Prefer configuration paths over exploit-based paths.
4. Prefer paths needing no modification over paths that do.
5. Prefer paths validatable without a reboot or service outage.
6. Select one primary path and one fallback for validation.

### Phase 7 - Proof-of-concept validation
1. State the hypothesis in one sentence before acting.
2. Predict the expected result before running anything.
3. Validate with the smallest action: show the target identity
   in a process you influenced, read the planted protected test
   file, or write a harmless marker owned by the target account.
4. Capture command, output, timestamp, and file owner.
5. Do not create new administrator accounts, change passwords,
   install persistence, or disable security tooling as proof.
6. If validation fails, record why and return to Phase 6.

### Phase 8 - Cleanup and reporting
1. Restore any service, task, file, or registry value changed.
2. Remove marker files and temporary scripts you created.
3. Verify service states and start types match the start state.
4. Complete the Evidence -> Finding -> Path write-up.
5. List unvalidated candidates separately from proven findings.

## Techniques
The tables below are the core reference. For each technique,
note the precondition, how to check it, and the safe proof.
Nothing here is a finding until Phase 7 validation proves it.

### Tokens, integrity, and privileges

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| Enabled token privilege abuse | Sensitive privilege assigned and enabled | List token privileges for your session | Show privilege present; use only to read test file if in scope |
| Impersonation privilege | Impersonation privilege held by service account | Token review for the service context | Report; impersonation of real users is out of PoC scope |
| Debug privilege held broadly | Debug privilege assigned to standard users | Local security policy assignment review | Policy evidence only |
| Backup privilege misuse | Backup privilege assigned beyond backup role | Policy review plus group membership | Read planted test file via backup intent only, if approved |
| Restore privilege misuse | Restore privilege assigned broadly | Policy assignment review | Policy evidence; no file restore overwrite as proof |
| Create token or assign primary | Rare powerful privilege present | Token privilege listing | Report immediately; do not mint tokens as proof |
| Integrity level confusion | Medium process can write to high object | Check object labels and ACLs on shared objects | Write marker to test object only |
| Session token exposure | Another session token reachable by your ACLs | Session and token access review, read-only | Report exposure; do not steal a real user token |
| Service account over-privilege | App account runs as SYSTEM needlessly | Service run-as review vs app needs | Config evidence plus one proven path |
| Group membership excess | User in powerful local group unknowingly | Group listing vs role expectation | Membership evidence with capability stated |


- Distinguish a privilege being assigned, present in the token,
  and enabled. Only the combination matters for a real path.
- A standard user token filtered by UAC is not the same as the
  elevated token. Record both where the tooling shows them.
- Service accounts deserve the same scrutiny as human accounts;
  they are the most common starting point after a web compromise.

### UAC and elevation

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| UAC set to never notify | Policy lowers or disables prompts | Registry and policy value for consent behaviour | Policy evidence only |
| Auto-elevating binary abuse | Built-in component auto-elevates and trusts user input | Identify component and what it loads or reads | Lab only; marker via test input, no live change |
| DLL loading by elevated app | Elevated app loads from user-writable location | Trace loads and check directory ACLs | Test DLL prints marker, lab host preferred |
| COM elevation moniker abuse | COM object elevates and exposes powerful methods | Enumerate elevatable COM classes, read-only | Query only; method invocation needs approval |
| Fodhelper style registry hijack | Auto-elevate reads a per-user registry key | Check whether the per-user key path is used | Lab only; marker command, restore key after |
| Installer always elevate | Policy installs programs with elevated rights | Policy value for installer elevation | Policy evidence; test package in lab only |
| Credential prompt weakness | User trained to approve or policy is notify-only | Policy and configuration review | Report configuration, never phish the user |
| Split token misread | Tester mistakes filtered token for full rights | Compare filtered and elevated group claims | Evidence note, correct the assessment |


- UAC is a convenience and integrity boundary, not treated by
  its maker as a hard security boundary on its own. Report UAC
  findings with that framing and name the real missing control.
- Auto-elevation issues are version and build specific. Record
  the exact build before claiming a known technique applies.
- Never validate a UAC path by changing a real system setting
  on a live host. Use a lab clone and a marker command.

### Services

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| Writable service binary | You can write the binary a service runs | ACL on binary file and its folder | Report; replace only on lab clone with marker binary |
| Writable service directory | Parent folder writable, binary replaceable | ACL chain for the full binary path | Report; lab validation preferred |
| Unquoted service path | Path with spaces, no quotes, writable segment | Service path review plus folder ACLs | Place marker executable in lab, observe start |
| Modifiable service config | You have change-config rights on service | Service security descriptor review | Show rights evidence; change only in lab |
| Writable service registry key | ImagePath or parameters key writable | ACL on the service registry key | Report; change only in lab with restore plan |
| Weak service DACL | Start, stop, or config rights over-granted | Enumerate service DACLs for your account | Exercise start/stop on a test service only |
| DLL search in service | Service loads DLL from writable directory | Load trace plus directory ACLs | Marker DLL in lab only |
| Service runs unsigned binary | No signature or integrity check on binary | Signature status of service binaries | Report as hardening gap with ACL context |
| Third-party updater service | Updater runs elevated, trusts user folder | Updater config and folder ACL review | Marker via test update in lab only |
| Service account in config | Service config stores reusable credentials | Config review by secret type, redacted | Redacted evidence; single in-scope check |

Service notes:

- Check the whole path, segment by segment. An unquoted path is
  only exploitable where you can actually write.
- Service change rights are often granted to groups nobody
  remembers adding. Always capture the full descriptor.
- Restarting a service to trigger validation can cause outage.
  Prefer start-type or lab validation, or get explicit approval.

### Scheduled tasks, startup, and installers

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| Writable task action file | Elevated task runs a writable script | Task action review plus file ACLs | Marker line in lab copy or approved test run |
| Writable task file itself | You can modify the task definition | ACL on task files and folder | Report; modify only a test task |
| Task runs with highest privileges | Task flag set, action user-controllable | Task properties and run-as review | Combined evidence with writability |
| Startup folder writable item | Elevated logon process uses shared startup | Startup locations and ACL review | Marker shortcut in lab profile only |
| Run key points to writable file | Logon runs a writable target elevated | Registry value target plus file ACLs | Report; lab validation preferred |
| Logon script writable | Domain or local script runs elevated, writable | Script location and ACL review | Report; do not edit a live logon script |
| MSI repair or install abuse | Installed product allows elevated repair actions | Product install context review | Lab test package or repair in lab only |
| Always-install-elevated policy | Both machine and user policy values set | Policy value review in both hives | Policy evidence; lab package proof |
| Unattended install file secrets | Answer file left on disk with passwords | Search install and imaging leftovers by type | Redacted evidence only |
| Software folder writable | App runs elevated from a writable folder | Install folder ACL plus process owner | Report; marker binary in lab only |

### Registry, files, and DLL loading

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| Writable autostart registry value | Value writable, target runs elevated | ACL on key plus value target review | Report; change test value in lab only |
| Image execution options abuse | Debugger value writable on target image | ACL on image execution key | Report only on live host |
| App paths or shell open hijack | Per-user class overrides machine entry | Compare per-user and machine registrations | Marker in lab user hive only |
| DLL search order flaw | App searches writable dir before system dir | Load order trace and directory ACLs | Marker DLL in lab only |
| PATH directory writable | Elevated context uses a PATH you control | PATH review for services and tasks | Marker helper in that context, lab preferred |
| Writable driver file | Driver loads at boot, file writable | Driver list plus file ACLs | Report only; never replace a live driver |
| Weak driver with known flaw | Vulnerable signed driver installed | Driver version vs vendor advisory | Version evidence; exploit needs lab approval |
| File association hijack | Elevated workflow opens your file type | Association and handler review | Harmless test file opens marker app in lab |
| Named pipe squatting or weak ACL | Privileged client connects to your pipe | Pipe list and ACL review, read-only | Report; do not impersonate real clients live |
| Symlink or junction in privileged path | Elevated process follows links in your folder | Behaviour review in lab clone | Lab marker only |

### Credential stores and secrets

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| Credential Manager entries | Saved entries exist for your account | List entry names and targets only | Names evidence; reveal needs explicit scope |
| Saved RDP or mapped drive creds | Client saved credentials for other systems | Saved logon listing by target name | Target names only, redacted |
| Browser stored logons | Browser profile holds saved logons | Note store presence, not contents | Report presence; extraction out of PoC scope |
| Unattended and sysprep files | Imaging files contain local admin secrets | Search imaging paths by secret type | Redacted evidence only |
| Group policy preference secrets | Legacy preference files store passwords | Search policy shares and local cache by type | Redacted evidence; note legacy status |
| Application config secrets | Config readable, holds service passwords | Config permission and content type review | Redacted evidence; one in-scope check |
| Scripts with hard-coded passwords | Admin scripts contain reusable secrets | Script search by pattern type | Redacted evidence only |
| Cloud and deployment tokens on disk | Token files readable by standard user | Token file locations and ACL review | Note file and type; do not use token out of scope |
| LSASS access over-granted | Non-admin can read process memory by ACL | Policy and protection state review, read-only | Report; memory extraction is not PoC |
| SAM or shadow copies accessible | Standard user can reach copies or backups | ACL on copies and backup locations | Report access; do not extract hashes as proof |

Credential notes:

- Listing that a store exists is usually enough evidence for a
  hardening finding. Extraction is a separate, higher bar that
  needs explicit scope.
- Redact values in all notes and screenshots. Record the type,
  location, owner, and who can read it instead.
- A found password proves a storage problem. Trying it against
  other hosts is lateral movement, not local escalation proof.

## Tooling
> [!TIP]
> Start with tools built into Windows. They are present on every host, leave an auditable trail, and need no installation.

Terminal and built-in tooling:

| Need | Native approach |
|---|---|
| Identity, groups, privileges | Built-in identity and token display commands |
| System and patch level | System information and hotfix listing utilities |
| Services and DACLs | Service control and security descriptor queries |
| Scheduled tasks | Task scheduler query tools |
| Registry inspection | Console registry query tools |
| File and folder ACLs | Built-in ACL display utilities |
| Users and groups | Local user and group management commands |
| Processes and sessions | Task and session listing utilities |
| Installed software | Registry uninstall keys and product queries |
| Event evidence | Event log queries for service and logon events |

Enumeration assistance concepts:

- WinPEAS concept: a broad automated enumerator that collects
  system, user, service, task, registry, and credential-store
  data in one pass and flags risky patterns. Treat every flag as
  a lead; verify it manually before calling it a finding.
- Access-checking concepts: utilities that test effective access
  across many files, folders, services, and keys at once help on
  large builds, but effective access still needs interpretation
  against the privileged component that trusts the object.
- Sysinternals-style concepts: process, handle, and access
  inspection tools from the system vendor's toolkit are the
  standard way to see what an elevated process loads and trusts.
  Use copies supplied by the lab or the vendor only.

Tooling rules:

1. Never invent local paths. If a tool is absent, say so and
   fall back to built-in commands.
2. Do not download or install tools on a target without explicit
   approval; download and execution both change host state.
3. Prefer read-only enumeration modes and know which checks in
   any suite are active before running it.
4. Save raw output as evidence, then write your own verified
   interpretation separately.
5. Be aware that enumeration tools may trigger endpoint alerts.
   Note that possibility in the authorization record.
6. Remove tool copies and output files from the target at the
   end of the engagement, unless the owner asks to keep them.

## Evidence & reporting
Report in the chain Evidence -> Finding -> Path. A reader must
be able to follow raw output to conclusion without trusting
your summary alone.

Evidence standards:

- Timestamped output for starting identity, groups, privileges,
  and integrity level.
- Exact ACL, descriptor, policy value, registry value, or
  service configuration that creates the path, captured verbatim.
- Validation output showing the target identity, or the planted
  test file read, with timestamp and file owner.
- Before and after state for anything you changed, plus cleanup
  confirmation.

Finding format:

| Field | Content |
|---|---|
| Title | Short name of the escalation path |
| Severity | Impact and ease, in the engagement's own scale |
| Starting point | Account, groups, and integrity before escalation |
| Evidence | Commands, outputs, ACLs, paths, and timestamps |
| Finding | What is wrong, in one or two sentences |
| Path | Ordered steps from start account to target privilege |
| Proof | Marker or test file result, with owner and timestamp |
| Affected scope | Hosts, images, or users sharing the condition |
| Remediation | Specific change that closes the path |
| Retest | Exact steps to confirm the fix |

Path writing rules:

1. Number every step, naming the actor, the action, and the
   object or privilege it touches.
2. Mark any step you did not validate as unvalidated.
3. Redact real secrets. Describe type and location, not value,
   unless the authorizer requires the value via a secure channel.
4. Separate excessive granted privilege from exploitable
   misconfiguration; they remediate differently.
5. Record candidates checked and ruled out, with the reason, so
   retest does not repeat dead ends.
6. State clearly whether the result is local administrator,
   SYSTEM, or another named account. They are not interchangeable.

## Defence notes
Recommend the smallest change that closes the proven path
without breaking the workload that depended on it.

General defences:

- Keep users standard. Local administrator membership should be
  rare, named, and reviewed on a schedule.
- Patch promptly, including third-party software and drivers,
  not only the operating system.
- Fix service hygiene: quote every service path, place binaries
  in administrator-only folders, and set restrictive service
  DACLs that grant change rights only to administrators.
- Run services as dedicated least-privilege service accounts
  instead of SYSTEM wherever the application supports it.
- Assign token privileges narrowly. Backup, restore, debug, and
  impersonation privileges are administrative in effect.
- Keep UAC on with prompt for administrators, disable the
  always-install-elevated policy, and remove auto-elevation
  dependencies from custom software.
- Audit scheduled tasks and startup items like services: owner,
  run-as account, action file, and folder permissions together.
- Remove secrets from scripts, answer files, and configuration
  files; move required secrets to a managed credential store
  with tight access control, and rotate anything found exposed.
- Protect credential memory and stores with the platform's
  built-in credential isolation features where licensing and
  hardware allow, and restrict who can read backup copies.
- Enable auditing for service changes, task creation, privilege
  use, and local group membership changes, and review it.
- Sign custom binaries and scripts, and prefer install locations
  that standard users cannot write to.

Detection ideas:

- Alert on service creation or configuration change outside a
  change window.
- Alert on new scheduled tasks running as SYSTEM.
- Alert on a standard user process spawning an elevated child
  through an unusual parent.
- Alert on changes to Administrators membership and to the
  registry keys used by auto-elevating components.

## Common mistakes
Avoid these errors, which cause most failed or unsafe Windows
escalation assessments:

1. Starting an automated enumerator before recording
   authorization, scope, and the starting token.
2. Reporting every enumerator flag as a confirmed finding
   without checking the actual ACL or descriptor.
3. Claiming an unquoted service path is exploitable without
   checking writability of each path segment.
4. Confusing a filtered UAC token with a full elevated token,
   or the reverse, and misstating the starting point.
5. Calling UAC alone a security boundary and overstating or
   understating a UAC finding as a result.
6. Proving impact by reading a real user's files instead of a
   planted protected test file.
7. Creating a new administrator account or changing a password
   as proof of escalation.
8. Extracting credential stores or process memory when listing
   their presence already proved the storage problem.
9. Using a found password against other hosts and calling it
   local escalation evidence.
10. Restarting or stopping production services to trigger a
    path without explicit approval.
11. Replacing a live service binary or driver instead of
    validating on a lab clone.
12. Forgetting to restore a changed service, task, or registry
    value, leaving the host weaker than you found it.
13. Ignoring service accounts and assessing only human users.
14. Mixing local and domain escalation in one finding, so the
    remediation owner cannot act on it.
15. Writing a report full of technique names with no single
    clear, ordered, proven path.

## Deep dive: token privilege abuse classes
A privilege is a named right carried inside an access token.
Three states matter and they are not interchangeable:

- Assigned: policy grants the privilege to the account or group.
- Present: the privilege is listed in the token of the process.
- Enabled: the privilege is switched on for use. Most privileges
  start disabled in an interactive token; code can enable them
  at will when they are present, so "present but disabled" is
  not a mitigation.

Record all three states per privilege. The table below covers
the privileges that appear again and again in real escalation
paths. Danger ratings assume the privilege is present in a
token a standard user or a low-value service account controls.

| Privilege | What it actually permits | Typical abuse class | Danger |
|---|---|---|---|
| SeImpersonatePrivilege | Impersonate a client's security context after authentication | Coerce or accept a SYSTEM connection (named pipe, RPC, DCOM) and impersonate it; the "Potato" family and print-spooler pipe techniques live here | Critical for service accounts |
| SeAssignPrimaryTokenPrivilege | Assign a primary token to a process | Pair with an impersonation token to spawn a process as the impersonated identity instead of only acting on a thread | Critical |
| SeCreateTokenPrivilege | Create an arbitrary access token from scratch | Mint a token with any SID, group, and privilege set, including a full administrator token | Critical; almost never legitimately assigned |
| SeTcbPrivilege | Act as part of the operating system | Create logon sessions and tokens; trusted computing base access in all but name | Critical |
| SeDebugPrivilege | Open any process regardless of its DACL | Read or inject into SYSTEM and security processes, including credential memory on unprotected builds | Critical |
| SeLoadDriverPrivilege | Load and unload device drivers | Load a signed but vulnerable driver, or any driver where signing policy allows, and cross into the kernel | Critical |
| SeBackupPrivilege | Read any file bypassing its DACL, for backup intent | Read credential stores, configuration secrets, and protected files the account could never open normally | High |
| SeRestorePrivilege | Write and restore files bypassing DACLs, and set arbitrary security descriptors | Overwrite a file a privileged process trusts, replace a service binary, or rewrite an object's owner and ACL | High to critical |
| SeTakeOwnershipPrivilege | Take ownership of any securable object | Take ownership of a protected file, key, or service, then rewrite its DACL to grant yourself full control | High |
| SeSecurityPrivilege | Manage the security event log and audit policy | Clear or alter audit records, weakening every detection that depends on the log | High (anti-forensic) |
| SeManageVolumePrivilege | Perform volume maintenance and direct disk operations | Raw disk access paths that bypass file ACLs entirely on permissive builds | High |
| SeSystemEnvironmentPrivilege | Read and write firmware environment variables | Modify UEFI NVRAM variables, affecting boot configuration on permissive firmware | High |
| SeTrustedCredManAccessPrivilege | Access Credential Manager as a trusted caller | Read stored credentials through the credential backup and restore interface | High |
| SeRelabelPrivilege | Rewrite the integrity label of an object | Raise or lower mandatory labels, defeating integrity-level separation for that object | High |
| SeIncreaseQuotaPrivilege | Adjust process memory quotas and assign tokens in older paths | Supporting privilege in token-assignment chains | Medium |
| SeProfileSingleProcessPrivilege | Profile a single process | Performance profiling interfaces historically abused for information disclosure | Medium |
| SeSystemtimePrivilege | Change the system clock | Break time-based controls, log correlation, and ticket validity windows | Medium |
| SeShutdownPrivilege | Shut down the local system | Availability impact only in most contexts | Low to medium |
| SeUndockPrivilege | Eject the machine from a docking station | Physical convenience right, rarely a path | Low |
| SeChangeNotifyPrivilege | Bypass traverse checking on directories | Granted to Everyone by design; reach objects by full path even without traverse rights on parents | Low by itself; note it in ACL analysis |
| SeMachineAccountPrivilege | Create computer accounts in the domain | Domain-side abuse (account quota), not local escalation by itself | Context dependent |
| SeEnableDelegationPrivilege | Enable delegation on accounts in the domain | Domain trust abuse, not a local path | Context dependent |

Abuse-class notes:

- Impersonation is the single most productive class for service
  accounts. Any service account holding SeImpersonatePrivilege
  that can be reached by, or can be induced to accept, a SYSTEM
  authentication is one coercion step from SYSTEM. The spooler
  pipe technique and the DCOM/RPC "Potato" techniques differ
  only in how the SYSTEM context is brought to the account.
- Backup and restore are a matched pair. Backup alone reads
  secrets. Restore alone writes. Together, or restore alone on
  the right target file, they close a full escalation path.
- Take-ownership is a two-step path, never a one-step one: own
  the object first, then use owner rights to rewrite its DACL.
  Reports that stop at "can take ownership" understate it.
- Debug, load-driver, create-token, assign-primary-token, and
  TCB are administrative in effect even when held by an account
  that is not in Administrators. Treat any of them on a standard
  account as a finding on its own, before any validation.
- A privilege held by a group the user belongs to counts exactly
  like a privilege assigned to the user directly. Check group
  assignments in local security policy, not only user rights
  shown for the account name.

## Deep dive: service misconfiguration mechanics

### How an unquoted path is actually resolved
When a service binary path contains spaces and is not wrapped
in quotation marks, the service control manager must guess
where the executable name ends and its arguments begin. It
tries each space boundary in order, appending the executable
extension at each step. For a path of the form:

`C:\Program Files\Vendor Suite\Agent\agent.exe -run`

the resolution attempts, in order, are:

| Attempt | Candidate actually tried |
|---|---|
| 1 | `C:\Program.exe` |
| 2 | `C:\Program Files\Vendor.exe` |
| 3 | `C:\Program Files\Vendor Suite\Agent.exe` |
| 4 | The full intended path with its arguments |

The path is exploitable only when all three are true: the path
is unquoted, it contains at least one space, and the attacker
can write one of the earlier candidate locations (a directory
in which a candidate executable can be planted, or a writable
candidate file itself). A space in a path whose every parent
directory is administrator-only is a hygiene note, not a path.

### Service DACL access masks that matter
A service security descriptor is read with the service control
tooling and expressed in SDDL. The rights below are the ones
that convert directly into escalation. Everything else is
noise for this purpose.

| Right (SDDL / API name) | What it allows | Escalation value |
|---|---|---|
| SERVICE_CHANGE_CONFIG (CC) | Change ImagePath, run-as account, start type, failure actions | Direct: point the service at your binary |
| SERVICE_START (SS) | Start the service | Turns a config or binary weakness into execution on demand |
| SERVICE_STOP (SO) | Stop the service | Pairs with start; also enables binary replacement while stopped |
| SERVICE_ALL_ACCESS (GA) | Full control of the service object | Direct |
| GENERIC_WRITE (GW) | Maps to change-config on services | Direct |
| WRITE_DAC (WD) | Rewrite the service DACL | Indirect but complete: grant yourself change-config |
| WRITE_OWNER (WO) | Take ownership of the service object | Two-step: own, then rewrite DACL |
| DELETE (SD) | Delete the service | Availability and replacement games; rarely the cleanest path |
| SERVICE_QUERY_STATUS / QUERY_CONFIG | Read state and configuration | Enumeration only |

Common over-grant patterns seen on real builds:

- Interactive Users or Authenticated Users holding change-config
  on a third-party service after a permissive installer ran.
- A broad application support group holding start and stop on a
  service whose binary directory is writable by the same group.
- WRITE_DAC granted through a generic "full control" grant made
  against the service during troubleshooting and never removed.

### Writable binaries, DLLs, and the registry twin
Three objects define what a service runs, and each is checked
separately because fixing one does not fix the others:

| Object | Where it lives | What writability gives |
|---|---|---|
| The binary file itself | Path in ImagePath | Replace the executable the service runs |
| Every directory on the binary path | Each parent folder | Replace, rename, or shadow the binary; plant unquoted-path candidates |
| DLLs the binary loads from its own directory | Service install folder | Code execution inside the service without touching the binary |
| The service registry key | `HKLM\SYSTEM\CurrentControlSet\Services\<name>` | Rewrite ImagePath or Parameters even when the service DACL itself is tight |
| The service DACL | Service object descriptor | Change-config as above |

Notes that decide real findings:

- A tight service DACL with a writable ImagePath registry key
  is still a full path. Always check both.
- Failure actions are part of configuration. A failure command
  pointing at a writable script runs as the service account on
  crash, which an attacker who can stop the service controls.
- Services running as virtual accounts or managed service
  accounts limit blast radius compared with SYSTEM, but a
  writable binary still yields that service identity, its
  database rights, and any impersonation privilege it holds.
- Delayed-start and trigger-start services still count. A
  trigger the attacker can fire (a device event, a network
  event, an RPC call) is as good as start rights.

## Deep dive: DLL search-order hijacking classes
When a program loads a DLL by name without a full path, Windows
searches an ordered list of locations. With safe DLL search
mode enabled (the default since Windows XP SP2), the standard
order for desktop applications is:

1. The directory of the application itself.
2. The system directory (System32).
3. The 16-bit system directory.
4. The Windows directory.
5. The current working directory.
6. Directories on the PATH environment variable.

KnownDLLs are loaded from System32 regardless of this order and
cannot be shadowed this way. Side-by-side assemblies, API set
redirection, and explicit load flags (such as loading with an
altered search path or a requirement to load only from System32
or the application directory) change the picture per binary, so
the order above is the baseline to verify against, not a law.

| Class | Mechanism | Typical victim |
|---|---|---|
| Phantom (missing) DLL | The application requests a DLL that does not exist in any searched location; planting it in an early location supplies the code | Services and scheduled tasks requesting optional or legacy DLLs |
| Application-directory planting | Attacker can write the folder the elevated application runs from | Tools installed into user-writable folders that later run elevated |
| Current-directory planting | An elevated process is launched with a working directory the attacker controls, and safe search or load flags do not exclude it | File-association handlers and "open with" elevated workflows |
| PATH planting | A PATH directory writable by standard users is searched by an elevated process loading by name | Services and tasks inheriting a polluted machine PATH |
| Search-order shadowing | A real DLL exists later in the order, but an attacker copy in an earlier location loads first | Applications installed outside Program Files |
| Redirection (.local / SxS) | A redirection file or manifest in the application folder steers loads to a local copy | Legacy applications with redirection enabled |
| DLL proxying | The planted DLL forwards every expected export to the genuine DLL while also running attacker code | Used to keep the victim application functional so the hijack survives casual testing |
| Service DLL load | A SYSTEM service loads a DLL relative to its binary folder, PATH, or a configuration value | Third-party services with plug-in folders |

Assessment notes:

- A hijack claim needs three facts together: the load is by
  name or relative path, the searched location is writable by
  the attacker, and the loading process runs at a higher
  privilege or integrity than the attacker.
- Proxying is why "the application still worked" is not proof
  that no hijack occurred. Check loaded module paths, not just
  application behaviour.
- Modern mitigations to record when present: loading restricted
  to System32 and the application directory by policy or by the
  binary's own load flags, KnownDLLs coverage, signed DLL
  enforcement in protected processes, and installation into
  administrator-only folders.

## Deep dive: UAC bypass classes and their patching history
User Account Control separates a filtered standard token from
the elevated token of the same administrator account. A "UAC
bypass" is any technique that crosses from the filtered token
to elevated code execution without a consent prompt. Microsoft
has consistently treated UAC as an integrity and convenience
boundary rather than a serviced security boundary, which is
why many techniques below were closed by changing the component
behaviour, removing an auto-elevation, or adding detection —
not by issuing a security bulletin with a CVE.

| Class | Mechanism at technique level | Status pattern |
|---|---|---|
| Auto-elevate registry hijack | An auto-elevating binary reads a command, file association, or protocol handler from a per-user registry key the standard token can write (the file-explorer settings helper and its `ms-settings` handler is the best-known instance; an earlier instance abused the event viewer's file association) | Event-viewer variant closed by changing the component; settings-helper variant long treated as by-design, increasingly blocked by Defender signatures and build hardening |
| Elevated scheduled-task abuse | A built-in task that runs elevated silently (the silent disk-cleanup task is the classic case) reads an environment variable the user can set, steering it to a user binary | Mitigated by task and component changes in later builds; verify per build |
| COM elevation | An elevated COM object exposes methods (file copy into protected folders, shell elevation interfaces) callable from medium integrity without a prompt | Individual objects removed, restricted, or re-marked per build; the class is never wholly closed |
| Mock trusted directory | A user-created directory tree mimics a protected system path so an auto-elevating binary copied into it believes it runs from a trusted location and loads a planted DLL | Closed by path-verification hardening after public research disclosure |
| Environment-variable steering | Auto-elevating tools and tasks expand variables such as the Windows directory from the user's environment block | Fixed case by case; each new auto-elevating component must be re-checked |
| Installer / extraction abuse | Elevated installer helpers extract or copy files into user-chosen locations, letting a planted DLL or binary be written into a trusted path | Older instances patched in the Windows 7 era; modern equivalents handled as component bugs |
| Elevated file-operation abuse | Consented elevated operations (copy, rename, delete) are redirected mid-operation by filesystem links to act on protected targets | Mitigated by improved link handling; still build-specific |

Patching-history framing for reports:

| Era | What changed |
|---|---|
| Windows Vista / 7 | UAC introduced with a large auto-elevate surface; many early bypasses closed as component bugs across service packs |
| Windows 8 / 8.1 | Auto-elevate list reduced; several registry-hijack targets changed to read machine hives only |
| Windows 10 (early builds) | Public research systematised the classes above; fixes arrived as component behaviour changes, rarely with CVEs, consistent with the not-a-security-boundary position |
| Windows 10 (later builds) | Additional auto-elevating components hardened or removed; endpoint detection signatures became the primary control for known techniques |
| Windows 11 | Consent experience tightened; Microsoft announced Administrator Protection, moving elevation toward just-in-time, isolated admin tokens instead of a persistent split token, which retires several classes by design rather than by patch |

Report a UAC finding with: exact build, the component and class,
whether a consent prompt appeared, and the missing compensating
control (application control, standard-user separation, or
detection). "UAC bypass exists" without the build is not a
finding, because applicability is build-specific by nature.

## Deep dive: credential-store surfaces

### LSASS and credential isolation states
Whether credentials can be read from the logon process memory
depends on which protection state the build is in. Record the
state before claiming anything about credential exposure.

| State | What it means | Practical effect |
|---|---|---|
| No protection | The logon process runs as a normal process; debug privilege or an administrator token can open it | Credential material in memory is reachable to any local admin or debug-privilege holder |
| LSA protection (RunAsPPL) | The logon process runs as a protected process light; unsigned or non-conforming code cannot load into it, and ordinary admin handles are refused | Memory reading now needs a signed protected-process path or a kernel driver; casual admin tooling fails |
| Credential Guard | Credential material is moved into an isolated virtualization-based environment separate from the normal kernel | Even kernel-adjacent access in the normal environment does not reach the isolated secrets; domain and derived credentials are protected, some legacy protocols lose compatibility |
| Remote Credential Guard / restricted admin mode for RDP | Credentials are not sent to, or not left on, the remote host | Protects the connecting administrator's credentials from a compromised target host rather than the reverse |

Notes:

- LSA protection is off by default on many upgraded builds and
  on by default only for qualifying new installs on recent
  Windows 11 versions; never assume it — read the configuration.
- Protection states stop casual access, not a determined holder
  of kernel execution. Report them as cost-raising controls.
- The assessment action is always to record the state. Opening
  the logon process memory is outside proof-of-concept scope.

### DPAPI scope
The Data Protection API encrypts secrets (saved credentials,
browser logons on Chromium-based browsers, private keys, task
and service secrets in some products) under keys with two
fundamentally different scopes:

| Scope | Key held by | Who can decrypt | Assessment meaning |
|---|---|---|---|
| Current user | A master key in the user's profile, itself protected by a key derived from the user's logon password | That user, in that user's logon context | Any code running as the user can decrypt the user's blobs; malware or a co-resident process needs no elevation at all |
| Local machine | A machine-wide master key protected under SYSTEM-held material | Any process on that machine that can call the API with machine scope — effectively any local user for machine-scope blobs | Machine-scope secrets are only as strong as the weakest local account |
| Domain backup | A copy of user master keys recoverable with the domain backup key held by domain controllers | Domain administrators, via the backup key | A "local" user secret is recoverable domain-side; relevant when judging blast radius, not a local path by itself |

DPAPI findings to look for: blobs stored next to the data they
protect in readable application folders, machine scope chosen
where user scope was intended, and master-key files reachable
because a profile or backup folder ACL is wrong.

### Store inventory beyond the obvious

| Store | Location type | Typical contents | Default protection |
|---|---|---|---|
| Credential Manager (Windows vaults) | Per-user vault files | Network, RDP, and application credentials, web credentials in legacy components | DPAPI user scope |
| Browser password stores | Per-user profile database | Saved site logons | DPAPI user scope (Chromium family); platform keychain equivalents vary |
| LSA secrets | Registry under a SYSTEM-only key | Service account passwords, cached logon material, machine secrets | SYSTEM access only; reachable after SYSTEM is proven, not a path to it |
| SAM database | Registry hive file, locked while running | Local account password hashes | SYSTEM-only live; exposure means backup or shadow-copy ACL failure |
| Cached domain logons | LSA-held cache | Verifiers for offline domain logon | SYSTEM-only; count and presence are the reportable facts |
| Group Policy Preferences files | Domain policy shares and local cache | Legacy embedded passwords | Obfuscated with a key Microsoft itself published when the feature was deprecated (MS14-025 era); treat any such password as plaintext |
| Task and service stored credentials | Task definitions, service configuration | Run-as passwords for automation | DPAPI / LSA protection; presence plus who can read the definition is the finding |
| Third-party clients | Per-user registry keys and config files (terminal, file-transfer, and database clients) | Saved host passwords | Ranges from DPAPI to plain reversible encoding; check per product |

## Per-class detection notes
Detection is recorded per class so the defender reading the
report can map each proven path to a control that would have
seen it. Event IDs below are the standard Windows security and
system log entries and the widely deployed Sysmon schema.

| Class | Primary signals | Notes |
|---|---|---|
| Privilege abuse (impersonation, debug) | Security 4673 / 4674 (privileged service called, operation on a privileged object); 4672 on the resulting special logon | Enable sensitive-privilege-use auditing or these are silent |
| Service config change | System 7045 (service installed); Security 4697 where service-install auditing is enabled; Sysmon 12/13 on the service registry key | Diff ImagePath values against a known-good baseline |
| Service start of a replaced binary | System 7036 state changes plus process-creation 4688 / Sysmon 1 with an unexpected binary path or hash | Hash allow-listing on service binaries catches what ACL review missed |
| Unquoted-path plant | Sysmon 11 (file create) for executables in path-root locations; Sysmon 1 where the parent is the service control manager and the image is not the expected binary | Alert on executable creation directly under drive roots and suite roots |
| DLL hijack | Sysmon 7 (image loaded) showing a module loaded from a user-writable path into an elevated process | Baseline normal module paths per application; deviations are high signal |
| UAC bypass attempts | Sysmon 1 with the consent process or an auto-elevating binary as parent of an unusual child; Sysmon 13 writes to per-user class keys used by known hijacks | Known-technique keys are few and stable; explicit watch-lists work well |
| Scheduled-task creation or edit | Security 4698 (task created), 4702 (task updated); Sysmon file events on the task store | Alert on tasks running as SYSTEM created outside change windows |
| LSASS access attempts | Sysmon 10 (process access) targeting the logon process, especially with broad access masks | One of the highest-value endpoint rules; tune out signed security tooling explicitly |
| DPAPI operations | Security 4692-4695 (master-key backup, recovery, protection, unprotection) where DPAPI auditing is enabled | Rare in normal use at volume; spikes deserve review |
| Credential-store reads | Sysmon 1 / 4688 for vault and credential utilities run by unusual parents; file access auditing on vault and browser store files | Presence of the tool is a lead, not proof; correlate with the account and parent |
| Group and policy change | Security 4732 (member added to a security-enabled local group), 4719 (audit policy change), 4739 / group-policy change events | Membership change to Administrators should page a human |
| Log clearing | Security 1102 (audit log cleared); System 104 | Treat as an incident on its own, not as housekeeping |

Detection-writing rules:

1. Name the event source and ID precisely; "check the logs" is
   not a detection note.
2. State which audit subcategory must be enabled for the signal
   to exist at all. Several signals above are off by default.
3. Pair every proven path in the report with at least one row
   from this table, or state plainly that the path is silent
   under default logging — that silence is itself a finding.

## Worked walkthrough

One complete assessment loop on an owned lab VM: plant a known
misconfiguration as administrator, audit it as a standard user,
prove the path with a harmless marker, fix it, and retest. The
class is the unquoted service path; the discipline -- record the
starting identity, inventory, check ACLs segment by segment, prove
at marker depth, restore -- is the same for every class in this
skill.

> [!CAUTION]
> Owned lab VM only, snapshot taken first. Setup steps run as
> administrator to create the test condition; audit and proof run
> as the standard lab user. Nothing here touches a production
> host, a real service, or another user's data, and the cleanup
> step is part of the walkthrough, not an afterthought.

**Setup (administrator, lab VM).** Create the spaced directory, a
placeholder binary, and a service whose image path is unquoted:

```powershell
New-Item -ItemType Directory -Path 'C:\Lab Test' -Force | Out-Null
Copy-Item "$env:SystemRoot\System32\where.exe" 'C:\Lab Test\svc.exe'
sc.exe create LabTestService binPath= 'C:\Lab Test\svc.exe' start= demand
sc.exe qc LabTestService
```

`sc.exe qc` shows `BINARY_PATH_NAME : C:\Lab Test\svc.exe` -- no
quotes. When the service control manager starts this service, it
tries `C:\Lab.exe` first, then `C:\Lab Test\svc.exe`. Whoever can
write `C:\Lab.exe` controls code the service runs as SYSTEM. That
resolution order is the whole finding; the audit now has to find
it without being told where it is.

**Audit (standard lab user).** Record the starting identity, then
inventory services and flag unquoted paths with spaces, checking
who can write each candidate location:

```powershell
whoami; whoami /groups; whoami /priv
Get-CimInstance Win32_Service |
  Where-Object { $_.PathName -and $_.PathName -notmatch '^\s*"' -and
                 $_.PathName -match '^[A-Za-z]:\\[^"]*\s[^"]*\.exe' } |
  Select-Object Name, StartName, PathName |
  Format-Table -AutoSize
# Who can write the first candidate the SCM will try?
(Get-Acl 'C:\').Access |
  Where-Object { $_.AccessControlType -eq 'Allow' } |
  Select-Object IdentityReference, FileSystemRights |
  Format-Table -AutoSize
```

Expected audit output includes the planted row:

```text
Name           StartName   PathName
----           ---------   --------
LabTestService LocalSystem C:\Lab Test\svc.exe
```

**Proof at marker depth (standard lab user).** Do not plant an
executable and do not start the service. Prove the writable
candidate path with a harmless text marker, which establishes the
same write primitive without executing anything as SYSTEM:

```powershell
'LAB-MARKER: standard user could write the SCM candidate path' |
  Set-Content -Path 'C:\Lab.exe.txt'
Get-Item 'C:\Lab.exe.txt' | Select-Object FullName, Length, LastWriteTime
Remove-Item 'C:\Lab.exe.txt'
```

If the marker write succeeds, the path is proven: an unquoted
SYSTEM service path whose first candidate location is writable by
the standard user. If it fails with access denied, the
misconfiguration is real but not exploitable by this account --
report it as exactly that, because the distinction is the
difference between a finding and a hardening note. Either way,
record the ACL evidence beside the result.

**Fix and retest (administrator, then standard user).** Quote the
path, verify, re-run the audit, and remove the lab condition:

```powershell
sc.exe config LabTestService binPath= '"C:\Lab Test\svc.exe"'
sc.exe qc LabTestService          # BINARY_PATH_NAME now quoted
# re-run the audit query above as the standard user: no LabTestService row
sc.exe delete LabTestService
Remove-Item 'C:\Lab Test' -Recurse -Force
```

Evidence -> Finding -> Path for the report: Evidence -- `sc.exe qc`
output before and after, the audit table, the ACL listing, and the
marker file record. Finding -- unquoted service path for a
LocalSystem service, first candidate writable by standard users.
Path -- starting identity, service inventory, unquoted-path flag,
segment ACL check, marker proof, quoted-path fix, clean retest,
lab condition removed. Detection pairing from the per-class table:
System 7045 on service install, Sysmon 11 on executable creation
in path-root locations, Sysmon 1 with the service control manager
as parent of an unexpected image.

## Sources & references

- Microsoft Learn, "Access Tokens" (Windows security): token
  contents, integrity levels, and how the security reference
  monitor uses them. The authority for the token deep dive.
  https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens
- Microsoft Learn, "Privileges" and privilege constants
  (SeImpersonatePrivilege, SeDebugPrivilege, and peers): what
  each privilege permits and which accounts hold it by default.
  https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges
- Microsoft Learn, "How User Account Control works": split
  tokens, consent and credential prompts, auto-elevation, and
  the explicit statement that UAC is not a security boundary
  against a same-account administrator.
  https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/how-it-works
- Microsoft Learn, "Dynamic-Link Library Search Order": the
  documented search sequence behind the DLL hijacking classes,
  including safe search mode and known-DLLs behaviour.
  https://learn.microsoft.com/en-us/windows/win32/dlls/dynamic-link-library-search-order
- Microsoft Learn, service security and access rights
  (SERVICE_CHANGE_CONFIG and peers), and `sc.exe` reference:
  the DACL masks and configuration commands used in the service
  deep dive and walkthrough.
  https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights
- Microsoft Learn, Windows Security auditing event reference:
  4624/4672 logons, 4673/4674 privilege use, 4697 service
  install, 4698 task creation, 1102 log cleared.
  https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/basic-security-audit-events
- Microsoft Sysmon (Sysinternals) documentation: Event IDs 1,
  7, 10, 11, 12-14 used in the per-class detection table.
  https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon
- MITRE ATT&CK, Privilege Escalation tactic and techniques
  T1548.002 (Bypass User Account Control), T1574.001/.002 (DLL
  search order hijacking / sideloading), T1543.003 (Windows
  Service), T1053.005 (Scheduled Task), T1003.001 (LSASS
  Memory): shared vocabulary for findings.
  https://attack.mitre.org/tactics/TA0004/
- MITRE CWE-428, Unquoted Search Path or Element: the weakness
  definition the walkthrough's finding maps to.
  https://cwe.mitre.org/data/definitions/428.html
- Microsoft Learn, "Credential Guard" and LSASS protection
  documentation: credential isolation states referenced in the
  credential-store deep dive.
  https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/credential-guard
- Microsoft Learn, DPAPI (Data Protection API) documentation:
  user- versus machine-scope protection behind the DPAPI notes.
  https://learn.microsoft.com/en-us/windows/win32/seccrypto/data-protection

## Self-check
Confirm every item before closing the assessment. If any item
fails, the work is not finished.

- [ ] Target, scope, authorizer, domain context, and time
      window were recorded before any active step.
- [ ] Starting identity, groups, privileges, and integrity
      level are captured with timestamps.
- [ ] Windows edition, build, and patch level are recorded.
- [ ] Services were inventoried with run-as account, binary
      path, and your effective rights to each one.
- [ ] Service binary and directory ACLs were checked along the
      full path, segment by segment.
- [ ] Scheduled tasks, startup items, and installers running
      elevated were reviewed with their action file ACLs.
- [ ] Token privileges were assessed as assigned, present, and
      enabled, not just listed.
- [ ] UAC policy and auto-elevation candidates were checked
      against the exact build in use.
- [ ] Credential stores were inventoried by presence and type,
      with values redacted and extraction only if in scope.
- [ ] Every candidate was ranked, and unvalidated candidates
      are labelled as unvalidated in the report.
- [ ] Validation used only a harmless marker or a planted
      protected test file, with no new accounts, no password
      changes, and no persistence.
- [ ] Evidence -> Finding -> Path is complete for each proven
      finding, stating the exact target identity reached.
- [ ] All changed services, tasks, files, and registry values
      were restored and verified against the starting state.
- [ ] Defence notes name the specific change that closes each
      proven path, plus a retest method.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

privesc-windows - enumeration generator and output analyser.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/privesc_windows.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py privesc-windows --help
```

Sinopsis: `usage: privesc_windows [-h] [--parse [PARSE ...]] [--out OUT] [--hints]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py privesc-windows --out 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py privesc-windows --evidence ./evidence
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
| `--hints` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
