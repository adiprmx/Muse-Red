---
name: privesc-linux
description: Systematic Linux privilege escalation assessment for authorized lab and owned hosts covering kernel, SUID, capabilities, cron and service abuse with proof-of-concept validation.
---

# Linux Privilege Escalation
Assess a low-privilege Linux account for safe, provable paths to elevated privilege on owned or lab hosts only.

## Overview
Level: Operator
Privilege escalation on Linux is the movement from an unprivileged
or partially privileged account to a higher privilege level, most
often root, or to another user with materially greater access.
It is not a single bug. It is a chain of small configuration and
trust mistakes that compound until an unprivileged process can
influence code that runs with higher privilege.

This skill treats escalation as an assessment discipline, not a
race to a root shell. The goal is to enumerate every plausible
path, validate the safest one at proof-of-concept level, record
exact evidence, and leave the host in its original state.

Core ideas that recur across almost every Linux escalation:

- Privilege is granted by the kernel, by setuid/setgid bits, by
  Linux capabilities, by sudo policy, by service managers, and by
  scheduled or socket-activated jobs.
- Any file, directory, environment variable, or IPC channel that a
  privileged process trusts and an unprivileged user can control
  is a potential escalation boundary.
- Enumeration quality decides success. Most failures are missed
  enumeration, not missing exploits.
- The safest valid proof is reading a protected test file or
  writing a harmless marker as the target user. A full interactive
  root shell is rarely needed to prove impact.

- Kernel version and patch-level issues.
- SUID and SGID binaries, both stock and custom.
- Linux file and process capabilities.
- sudo rules, sudoers fragments, and sudo plugin behaviour.
- Cron jobs, systemd timers, services, and socket units.
- Writable paths, PATH hijacking, and shared library loading.
- NFS exports, Docker and container group membership.
- Credentials left in history, configs, and process arguments.

## When to use
Use this skill when all of the following are true:

- You already have a legitimate low-privilege shell, console
  session, or service account on a Linux host.
- The engagement, lab exercise, or system-owner request explicitly
  includes local privilege escalation in scope.
- You need to answer whether that account should be able to
  become root or another privileged user, and exactly how.

Typical triggers:

- A hardening review of a workstation, server, or golden image.
- A lab or capture-the-flag style exercise on an owned VM.
- Validating that a patch, sudo change, or permission fix closed
  a previously reported escalation path.
- Investigating whether a compromised web or service account
  could have reached root on the same host.
- Building a baseline before deploying a host to production.

Do not use this skill when:

- You have no account on the host yet. That is initial access,
  a different phase with different authorization needs.
- The host is shared production and the owner has only approved
  passive review. Stay with read-only enumeration in that case
  and report candidates without validating them.
- The only available validation would crash the kernel or corrupt
  data. Report the candidate path and stop.

## Authorization & scope
Record target, scope, and permission BEFORE any active step.
No enumeration script, exploit check, or file change runs until
this record exists in your notes or engagement record.

Record these fields before you begin:

| Field | What to record |
|---|---|
| Target host | Hostname, IP, VM or lab identifier |
| Account start point | Username, uid, groups, shell, access method |
| Authorizer | Name or role of person or system granting permission |
| Permission basis | Ticket, lab brief, owner request, or engagement letter |
| Scope in | Users, services, paths, and techniques allowed |
| Scope out | Accounts, data, or techniques explicitly excluded |
| Time window | Start and end time, including timezone |
| Proof allowed | Marker file, test file read, or id output only |
| Cleanup duty | Files to remove, services to restore, accounts to leave |
| Stop conditions | Crash, outage, data risk, or out-of-scope discovery |

Authorization rules:

1. Own host or lab host only, unless a written engagement says
   otherwise in explicit terms.
2. If scope is ambiguous, assume escalation validation is NOT
   authorized and limit yourself to passive reading.
3. Never test escalation from an account that was itself obtained
   outside scope.
4. Never use a found path to read real user data to prove impact
   when a planted test file proves the same point.
5. If you discover access to another tenant, customer, or user
   outside scope, stop, record the boundary, and escalate to the
   authorizer instead of exploring further.
6. Kernel exploit validation needs separate, explicit permission
   because of crash risk, even on lab hosts.
7. Keep a timestamped log of every active step from this point on.

## Workflow
Work in numbered phases. Do not skip enumeration to chase a
single promising lead; real hosts often have several paths and
the first one found is rarely the intended or safest one.

### Phase 1 - Stabilize and record the starting point
1. Record hostname, date, timezone, and your session source.
2. Capture `id`, `whoami`, `groups`, `hostname`, `uname -a`.
3. Capture environment: `env`, `umask`, current directory.
4. Note how you arrived: SSH, console, web shell, service account.
5. Check whether the session is a container, VM, or bare metal.
6. Save all output to your evidence log with timestamps.

### Phase 2 - System and kernel profile
1. Identify distribution and release from standard release files.
2. Record kernel version, architecture, and boot parameters.
3. List loaded kernel modules if readable.
4. Check patch recency against the distribution security tracker.
5. Note virtualization, secure boot state, and lockdown mode.
6. Record mounted filesystems and mount options such as nosuid.

### Phase 3 - Users, groups, and sessions
1. List local users with login shells and home directories.
2. List groups with elevated meaning: sudo, wheel, adm, docker,
   lxd, disk, shadow, systemd-journal, and site-specific groups.
3. Check which users are currently logged in or have active jobs.
4. Review home directory permissions for other users.
5. Check for shared accounts or generic service accounts.

### Phase 4 - Privilege configuration inventory
1. Dump effective sudo rights for the current user.
2. Enumerate SUID and SGID files across mounted filesystems.
3. Enumerate files and binaries with Linux capabilities set.
4. List cron files, cron directories, and systemd timers.
5. List running services, their user context, and unit files.
6. List listening sockets and Unix domain sockets with owners.

### Phase 5 - Filesystem and credential sweep
1. Search for world-writable files and directories.
2. Search for files owned by root but writable by your user or
   group, and for writable parent directories of privileged files.
3. Review shell history, backup files, and configuration files
   that are readable beyond their intended audience.
4. Check environment files, application configs, and deployment
   scripts for embedded secrets relevant to privilege.
5. Record candidates only; do not use found credentials yet
   without checking they are inside scope.

### Phase 6 - Candidate ranking
1. List every candidate path found in phases 2 to 5.
2. Score each by reliability, impact, noise, and crash risk.
3. Prefer configuration paths over kernel exploits.
4. Prefer paths that need no file modification over paths that do.
5. Prefer reversible validation over any state-changing test.
6. Select one primary path and one fallback path for validation.

### Phase 7 - Proof-of-concept validation
1. Re-state the exact hypothesis in one sentence.
2. Predict the expected output before running anything.
3. Validate with the smallest possible action: run `id` as the
   target user, read the planted protected test file, or create
   a harmless marker file owned by the target user.
4. Capture command, output, timestamp, and resulting file owner.
5. Do not install persistence, create new privileged accounts, or
   change passwords as proof.
6. If validation fails, record why and return to Phase 6.

### Phase 8 - Cleanup and reporting
1. Remove marker files and any temporary scripts you created.
2. Restore any file, permission, or service you changed.
3. Verify the host is back to its starting state.
4. Complete the Evidence -> Finding -> Path write-up.
5. Note unvalidated candidates separately from proven findings.

## Techniques
The tables below are the core reference. For each technique,
understand the precondition, the check, and the safe proof.
A technique is a candidate until Phase 7 validation proves it.

### Kernel and system layer

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| Outdated kernel | Kernel older than distro security fix | Compare `uname -r` with distro tracker | Version evidence only unless exploit approved |
| Unpatched local CVE | Specific vulnerable version and config | Version plus required config or module present | Lab-only validation with authorizer approval |
| Writable kernel module path | Module directory or config writable | Permissions on module dirs and modprobe config | Report only; loading modules is out of PoC scope |
| eBPF misconfiguration | Unprivileged eBPF allowed, permissive sysctl | Check eBPF sysctls and helper availability | Config evidence; no custom verifier bypass payload |
| Overlay or mount abuse | Unprivileged user namespaces enabled | Check user namespace sysctls and mount ability | Mount in own namespace only, no host file change |
| Dirty pipe style flaw | Affected kernel range, splice available | Kernel version in affected range | Version evidence; file overwrite is not PoC |
| NFS no_root_squash | Export mounted with root squash disabled | Export options from server config or showmount | Create test file on export, check owner mapping |
| Weak mount options | suid allowed on user-controlled filesystem | Mount table review | Report option; do not plant SUID on prod data |

Kernel notes:

- Version alone is not a finding. Config, mitigations, and patch
  backports by distributions change real exploitability.
- Many distributions backport fixes without changing the base
  version string. Check the distro changelog, not only CVE lists.
- Kernel validation that risks panic belongs in a cloned lab VM,
  never first on the live target.

### SUID, SGID, and capabilities

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| SUID custom binary | Non-standard SUID file present | Find SUID files, filter distro baseline | Run binary help or version as owner context |
| SUID binary with shell escape | Known utility allows command execution | Identify binary, check its feature set | Spawn `id` via the escape, capture output |
| SUID script interpreter flaw | Binary loads user-controlled code | Trace file opens and library loads | Load test code that only prints `id` |
| Relative PATH call in SUID | Binary calls helper without full path | Strings and runtime trace for bare names | Shadow helper in controlled dir prints marker |
| SGID group file access | Group grants read on sensitive files | Check group of target files vs your groups | Read planted test file in that group only |
| Capability cap_setuid | Binary has setuid capability | List capabilities on all binaries | Binary path that yields `id` of target user |
| Capability cap_dac_read_search | Binary can bypass file read checks | Capability listing plus binary behaviour | Read planted protected test file only |
| Capability cap_sys_admin | Broad admin capability on a binary | Capability listing | Report; validate only in lab due to breadth |
| Capability cap_sys_ptrace | Binary can ptrace privileged processes | Capability listing plus process list | Report; do not inject into real processes |
| Writable SUID target | SUID file or its directory is writable | Permission check on file and parent dir | Report; replace only a lab copy, never live binary |

SUID and capability notes:

- Build a baseline of expected SUID files for the distribution.
  Anything outside the baseline deserves first attention.
- A capability on a general interpreter such as a language runtime
  is effectively full privilege for that capability class.
- Check the parent directory, not only the file. A non-writable
  file in a writable directory can still be replaced.

### sudo and authentication policy

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| sudo ALL or broad rule | Rule grants wide command set | List effective sudo rights | Run `sudo id`, capture output |
| sudo wildcard command | Wildcard allows argument injection | Read the exact sudoers rule text | Use wildcard to run `id` only |
| sudo allowed editor or pager | Program can spawn a shell | Identify program and its escape features | Escape to `id`, exit immediately |
| sudo allowed interpreter | Language or tool runs arbitrary code | Rule grants an interpreter or runner | One-line code that prints `id` |
| NOPASSWD rule | No password needed for the rule | List rights, note NOPASSWD tag | Validate in window; note exposure plainly |
| Writable sudoers fragment | Fragment file or directory writable | Permissions on sudoers include paths | Report only; do not edit live sudo policy |
| sudo keep environment | env_keep preserves dangerous variables | Check Defaults lines for env_keep | Show variable reaches a harmless test command |
| LD_PRELOAD via sudo | env_keep or rule preserves loader vars | Defaults and rule inspection | Lab only; test library prints marker only |
| Password reuse | Same password works for another account | Only if credential use is in scope | Single login check, no spraying |
| Weak sudo timestamp or tty | Policy allows reuse across sessions | Defaults inspection for tty_tickets | Report configuration weakness |

sudo notes:

- Always read the raw sudoers text behind the summary output.
  Summaries hide wildcards, tags, and Defaults that matter.
- A rule that looks narrow can be broad through arguments. Any
  rule allowing user-controlled arguments needs argument review.
- sudo to another non-root user still counts if that user has
  materially greater access than your starting account.

### Cron, timers, and services

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| Writable cron script | Root cron runs a user-writable script | List cron jobs, check script permissions | Lab copy or marker line that logs `id` output |
| Writable cron directory file | You can add a file to a cron directory | Permissions on cron spool and directories | Add test job that writes a marker file only |
| Cron PATH hijack | Cron PATH includes a writable directory | Read cron environment and PATH order | Place test helper that writes marker, wait one cycle |
| Cron wildcard expansion | Root cron expands a user-controlled glob | Read the cron command for wildcards | Test file name triggers marker action only |
| systemd service writable unit | Unit file writable by your user | Permissions on unit and drop-in paths | Report; reload and restart need approval |
| systemd service writable binary | Service runs a writable executable as root | Service ExecStart plus file permissions | Report; validate on lab clone preferred |
| Service PATH or env file | Service loads writable environment file | Unit EnvironmentFile inspection | Marker via test env value in lab only |
| Socket-activated service | Socket triggers privileged action on input | List socket units and their services | Send harmless test input, observe marker |
| Init script writable | Legacy init script runs as root, writable | Permissions on init script paths | Report only on live host |
| Logrotate or backup job abuse | Privileged job acts on user-controlled files | Review job scripts for unsafe file handling | Test file in lab triggers marker only |
| D-Bus privileged service | Service exposes methods without auth check | List system bus services and policies | Call read-only method; state change needs approval |
| Polkit rule weakness | Rule grants admin actions to your group | Review polkit rules and your groups | Query authorization result, avoid real change |

Service notes:

- For every privileged job, trace the full chain: scheduler entry,
  script, interpreter, config files, and every file the script
  reads or executes. The weakest link is the finding.
- Wait time matters. A cron path may need one full schedule cycle
  to validate; record expected timing instead of forcing a run
  by changing system time or the job itself.
- Restarting a production service to validate is an active change.
  Get it approved or validate on a clone.

### Filesystem, PATH, and loading

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| World-writable root-owned file | Privileged process uses the file | Find writable files, map to processes | Report; edit only a lab copy |
| Writable PATH directory | Privileged context uses a PATH you control | Compare PATH in sudo, cron, service contexts | Test helper writes marker in that context |
| Shared library hijack | Privileged binary loads from writable path | Check library search paths and rpath | Test library prints marker on load, lab first |
| Python or script path hijack | Privileged script imports from writable dir | Inspect module search order and cwd use | Test module prints `id` context to marker file |
| Home directory too open | Target home or dotfiles writable | Permissions on home and startup files | Report; do not modify another user's startup files |
| SSH key exposure | Private key or authorized key path writable | Permissions on key material paths | Report exposure; do not use key outside scope |
| Backup file secrets | Backup or archive readable with secrets | Search readable archives and backups | Note file and type of secret, redact value |
| History file secrets | Shell history readable with credentials | Check history file permissions and content type | Redacted evidence only |

### Groups, containers, and virtualization

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| docker group membership | User in docker group, socket reachable | Group list plus socket permissions | List containers as proof; do not start a root container on live host |
| lxd or incus group | Group can manage local containers | Group list plus daemon socket access | List instances only as proof |
| disk group | Group can read raw block devices | Group list | Report; raw disk read is not PoC |
| shadow group | Group can read password hashes | Group list plus shadow file group | Report; do not crack hashes as proof |
| Container escape candidate | Privileged container or host mounts inside | Inspect mounts, capabilities, cgroup setup | Config evidence; escape validation in lab only |
| Shared host mounts | Host root or sensitive path mounted writable | Mount and container config review | Report mount and writability |

Group notes:

- Group membership is granted privilege, not a bug by itself.
  Report it as excessive privilege with the exact capability the
  group confers, not as a mysterious exploit.
- Container findings need the host context. The same container
  configuration means different things on a single-user lab VM
  and on a multi-tenant host.

### Credential and information paths

| Technique | Precondition | How to check | Safe proof |
|---|---|---|---|
| Password in process arguments | Secret visible in process listing | Review process arguments for secret patterns | Redacted evidence; single in-scope check only |
| Password in config file | App config readable beyond need | Permission and content type review | Redacted evidence, note owning service |
| Unattended install answers | Answer file contains initial passwords | Search for install and provisioning files | Redacted evidence only |
| Cloud metadata reachable | Metadata service answers from host | Check link-local metadata reachability | Read instance identity only, no credential use without scope |
| Agent socket exposure | SSH or signing agent socket accessible | Socket permissions and environment | List identities only if in scope |
| Kernel or app logs with secrets | Logs readable and contain secrets | Log permissions and sampled content type | Redacted sample only |

## Tooling
Use tools already present on the host or provided by the lab
first. Terminal-native inspection is auditable, leaves little
trace, and works when no additional tooling may be installed.

Terminal fundamentals:

| Need | Native approach |
|---|---|
| Identity and groups | Standard identity and group listing commands |
| Kernel and release | Kernel version and release file inspection |
| SUID and SGID files | Filesystem search filtered by permission bits |
| Capabilities | Capability listing utilities from the base system |
| sudo rights | Built-in sudo listing for the current user |
| Processes and sockets | Process and socket listing from base utilities |
| Services and timers | Service manager list and unit inspection |
| File permissions | Long listing, ACL display, and stat output |
| Text search | Recursive search over configs and scripts |
| File type triage | File type, strings, and dynamic trace tools if present |

Enumeration assistance concepts:

- LinPEAS concept: a broad automated enumerator that collects
  system, user, privilege, service, and filesystem data in one
  pass and highlights known risky patterns. Treat its output as
  leads, not findings; verify every highlight manually.
- Manual checklists serve the same purpose more quietly. On a
  sensitive host, a short manual pass often fits scope better
  than a full automated sweep.
- Privilege mapping concepts: tools that graph users, groups,
  sudo rules, and file permissions help when a host has many
  accounts, but the graph still needs manual validation.

Tooling rules:

1. Never invent local paths. If a tool is not present, say so
   and fall back to native commands.
2. Do not download or install tools on a target without explicit
   approval; transfer and execution both change host state.
3. Prefer read-only modes. Some enumerators run active checks;
   know which parts are active before running them.
4. Save raw tool output as evidence, then write your own verified
   interpretation separately.
5. Check tool provenance on lab hosts. Use only copies supplied
   by the lab or verified from the original publisher.
6. Clean up any tool copies and output files you placed on the
   target when the engagement ends.

## Evidence & reporting
Report in the chain Evidence -> Finding -> Path. Every proven
finding must be traceable from raw output to conclusion without
trusting your summary alone.

Evidence standards:

- Timestamped command output for the starting identity.
- Exact rule, permission, capability, or version that creates
  the path, quoted or captured verbatim.
- Validation output showing the target identity or the planted
  test file read, with timestamp.
- Cleanup confirmation for every artifact you created.

Finding format:

| Field | Content |
|---|---|
| Title | Short name of the escalation path |
| Severity | Impact and ease, in the engagement's own scale |
| Starting point | Account and access level before escalation |
| Evidence | Commands, outputs, file paths, and timestamps |
| Finding | What is wrong, stated in one or two sentences |
| Path | Ordered steps from start account to target privilege |
| Proof | Marker or test file result, with owner and timestamp |
| Affected scope | Hosts, users, or images sharing the condition |
| Remediation | Specific configuration change that closes the path |
| Retest | How to confirm the fix, step by step |

Path writing rules:

1. Number the steps. Each step names the actor, the action, and
   the privilege or file it touches.
2. Separate proven steps from assumed steps. Mark any step you
   did not validate as unvalidated.
3. Redact real secrets in reports. Describe the type and location
   of a secret, not its value, unless the authorizer requires it
   through a secure channel.
4. Distinguish excessive granted privilege, such as group
   membership, from exploitable misconfiguration.
5. List candidates that were checked and ruled out. Negative
   results prevent duplicate work on retest.

## Defence notes
Every technique in this skill has a configuration defence.
Recommend the smallest change that closes the proven path
without breaking the service that depended on it.

General defences:

- Patch the kernel and userspace on the distribution's security
  cadence, and reboot into new kernels promptly.
- Minimize SUID files. Remove the bit where the workflow allows
  it, and baseline the remainder with integrity monitoring.
- Grant capabilities narrowly. Audit capability assignments like
  sudo rules, and never grant broad capabilities to interpreters.
- Write sudo rules to exact commands with exact arguments. Avoid
  wildcards, NOPASSWD, and env_keep unless each is justified.
- Make privileged scripts, configs, and parent directories owned
  by root and writable only by root.
- Fix PATH in cron and service contexts to absolute, root-owned
  directories only, and use absolute paths inside scripts.
- Review group membership quarterly. docker, disk, and shadow
  style groups are root-equivalent and should be treated as such.
- Set restrictive permissions on history files, configs, backups,
  and key material; rotate any secret found exposed.
- Enable audit logging for sudo, authentication, and privileged
  service changes, and alert on new SUID files or unit changes.
- Use mount options such as nosuid and noexec on filesystems that
  do not need them, where the workload tolerates it.
- Prefer dedicated service accounts with least privilege over
  running services as root.

Detection ideas:

- Alert on new SUID or capability changes outside change windows.
- Alert on sudoers, cron, and unit file modifications.
- Alert on a service account obtaining an interactive root shell.
- Review logs for first-time sudo commands by each user.

## Common mistakes
Avoid these errors, which account for most failed or unsafe
Linux escalation assessments:

1. Running an automated enumerator before recording authorization
   and the starting identity.
2. Reporting every enumerator highlight as a confirmed finding
   without manual verification.
3. Claiming kernel exploitation from version alone, ignoring
   distribution backports and mitigations.
4. Checking a file's permissions but not its parent directory.
5. Reading only the sudo summary and missing wildcards, tags,
   and Defaults in the raw policy.
6. Proving impact by reading real user data instead of a planted
   test file.
7. Creating a new root account or changing a password as proof.
8. Leaving marker files, test scripts, or tool copies behind.
9. Restarting production services or forcing cron runs without
   approval to speed up validation.
10. Testing a kernel exploit on the live host first instead of
    a cloned lab VM.
11. Ignoring escalation to a non-root user who still has far
    greater access than the starting account.
12. Using a found credential broadly, such as trying it on other
    hosts, when scope covered only this host.
13. Forgetting container and namespace context, then misreading
    what root inside a container actually grants.
14. Writing a report that lists techniques tried but never states
    the single clear path that was proven.
15. Skipping retest guidance, so the fix cannot be verified.

## Self-check
Confirm every item before closing the assessment. If any item
fails, the work is not finished.

- [ ] Target, scope, authorizer, and time window were recorded
      before any active step.
- [ ] Starting identity, groups, kernel, and release are captured
      with timestamps.
- [ ] SUID, SGID, and capability inventories were completed and
      compared against an expected baseline.
- [ ] Raw sudo policy was read, not only the summary listing.
- [ ] Cron jobs, timers, services, and socket units were traced
      from scheduler entry to executed file.
- [ ] Writable files, directories, and PATH entries in privileged
      contexts were checked, including parent directories.
- [ ] Group memberships with root-equivalent effect were reviewed.
- [ ] Every candidate was ranked, and unvalidated candidates are
      labelled as unvalidated in the report.
- [ ] Validation used only a harmless marker or a planted
      protected test file, with no persistence and no password
      or account changes.
- [ ] Kernel validation, if any, had separate explicit approval
      and was done on a lab clone first.
- [ ] Evidence -> Finding -> Path is complete for each proven
      finding, with redaction of real secrets.
- [ ] All artifacts were removed and any changed state restored.
- [ ] Defence notes name the specific change that closes each
      proven path, plus a retest method.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
