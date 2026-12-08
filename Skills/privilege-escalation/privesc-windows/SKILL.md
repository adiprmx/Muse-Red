---
name: privesc-windows
description: Systematic Windows privilege escalation assessment for authorized lab and owned hosts covering tokens, services, UAC and credential stores with proof-of-concept validation.
---

# Windows Privilege Escalation
Assess a standard Windows account for safe, provable paths to administrator or SYSTEM on owned or lab hosts only.

## Overview
Level: Operator
Privilege escalation on Windows is the movement from a standard
or restricted account to a higher integrity or privilege level,
most often local administrator, SYSTEM, or a service account with
materially greater rights. The operating system draws these
boundaries with security identifiers, access tokens, integrity
levels, privileges, service configuration, and access control
lists on files, registry keys, and securable objects.

Escalation rarely comes from one dramatic flaw. It comes from a
writable service binary, an unquoted path, a token privilege left
enabled, a credential stored where a standard user can read it,
or an installer that always runs elevated. Each item looks minor
alone. Together they form a complete path.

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
Record target, scope, and permission BEFORE any active step.
No service change, token test, registry write, or exploit check
runs until this record exists.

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
Start with tools built into Windows. They are present on every
host, leave an auditable trail, and need no installation.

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
