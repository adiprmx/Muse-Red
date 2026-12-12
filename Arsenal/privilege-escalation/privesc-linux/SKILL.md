---
name: privesc-linux
description: Systematic Linux privilege escalation assessment for authorized lab and owned hosts covering kernel, SUID, capabilities, cron and service abuse with proof-of-concept validation.
---

# Linux Privilege Escalation
Assess a low-privilege Linux account for safe, provable paths to elevated privilege on owned or lab hosts only.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
Privilege escalation on Linux is the movement from an unprivileged
or partially privileged account to a higher privilege level, most
often root, or to another user with materially greater access.
It is not a single bug. It is a chain of small configuration and
trust mistakes that compound until an unprivileged process can
influence code that runs with higher privilege.

> **The principle:** This skill treats escalation as an assessment discipline, not a race to a root shell. The goal is to enumerate every plausible path, validate the safest one at proof-of-concept level, record exact evidence, and leave the host in its original state.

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
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No enumeration script, exploit check, or file change runs until this record exists in your notes or engagement record.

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
```mermaid
flowchart LR
    A["1 · Stabilize and record the starting point"] --> B["2 · System and kernel profile"] --> C["3 · Users, groups, and sessions"] --> D["4 · Privilege configuration inventory"] --> E["5 · Filesystem and credential sweep"] --> F["6 · Candidate ranking"] --> G["7 · Proof-of-concept validation"] --> H["8 · Cleanup and reporting"]
```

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
> [!TIP]
> Use tools already present on the host or provided by the lab first. Terminal-native inspection is auditable, leaves little trace, and works when no additional tooling may be installed.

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

## Race conditions, symlink following, and TOCTOU
This class is distinct from the permission mistakes above. The
file, its permissions, and the privileged program can each look
correct in isolation, yet the path is still exploitable because
a privileged process checks a pathname and then acts on that
pathname later, and an unprivileged user can change what the
pathname points to in between. The relevant weakness classes
are CWE-362 (race condition on a shared resource), CWE-367
(time-of-check time-of-use, TOCTOU), CWE-59 (improper link
resolution, symlink following), and CWE-377 / CWE-378 /
CWE-379 (insecure temporary files). Race paths matter in an
assessment because static permission listings alone will not
surface them: the finding lives in the gap between two
operations, so it is found by reading code and job scripts,
not only by listing file modes.

### How the window opens
A TOCTOU window exists whenever a privileged process does two
separate pathname-based operations on a file an attacker can
influence, and trusts the second operation to refer to the
same object the first one examined. Classic shapes:

| Shape | Check step | Use step | What the attacker changes |
|---|---|---|---|
| Check-then-open | `access()`, `stat()`, or existence test on a path | `open()` or `fopen()` on the same path | Swap the file for a symlink to the real target |
| Create-if-absent | Test that a temp or lock file does not exist | Create it with `O_CREAT` but without `O_EXCL` | Pre-create the name as a symlink |
| Predictable temp name | Program picks a name from PID, time, or a fixed string | Opens, writes, or truncates that name | Pre-plant a symlink or hardlink at the guessed name |
| Truncate-or-append | Program opens a log, PID, or output file by name | Writes privileged output or status into it | Point the name at a file the victim user owns |
| Delete-by-name | Cleanup job lists or stats a path | Later unlinks or recursively removes by path | Replace the entry with a symlink between listing and removal |
| Extract-then-use | Archive tool writes entries to a directory | A later privileged step executes or sources a file there | Plant symlink entries inside the archive itself |
| Two-pass script | Shell script tests a file in one command | A later command in the script reads, copies, or runs it | Win the race between the two commands in the script |

Notes on the shapes:

- The attacker does not need to win often. A privileged job
  that runs every minute, at boot, or on every login offers
  unlimited retries, and a loop that repeatedly swaps a
  symlink in and out makes even a narrow window reliable.
- Shell scripts are especially exposed: every command in the
  script is a separate process, so the window between a test
  and the action that depends on it is wide and easy to hit.
- A race is only a finding if the use step runs with higher
  privilege than the attacker and acts on an object the
  attacker could not touch directly. Record both halves.

### Symlink following by privileged processes
A privileged process that follows a symlink planted in a
directory the attacker controls writes, reads, truncates, or
deletes with the victim's privilege, wherever the link points.

| Vector | Precondition | How to check | Safe proof |
|---|---|---|---|
| Log or output redirection | Root job redirects output into a shared or user directory | Read the job for `>` or appends into writable dirs | Symlink to a planted test file; job overwrites the test file only |
| PID and lock files | Daemon writes a predictable PID or lock path in a shared dir | Inspect init scripts and daemon configs for pidfile paths | Report path and directory writability; no live daemon interference |
| Insecure temp file in `/tmp` | Privileged program uses a predictable name in the sticky shared dir | Search scripts and strings for temp name patterns | Pre-plant a symlink to a test file in a lab account's directory |
| Hardlink to sensitive file | `fs.protected_hardlinks` is off and temp name is predictable | Read the sysctl value; check the program's create flags | Lab only: link to a planted test file, never to a real system file |
| Archive extraction | Privileged extraction of an attacker-supplied tar or zip | Check the tool and flags used, and the destination directory | Archive whose symlink entry points at a test file in the lab |
| Cleanup and rotation jobs | Job deletes or moves files by name in a shared dir | Read cleanup, tmpwatch-style, and rotation configs | Test entry in a scratch directory shows the follow behaviour |
| `chown` / `chmod` by name | Privileged job fixes ownership or modes on user files by path | Read the job for recursive `chown` or `chmod` over shared paths | Symlink inside a test tree; observe mode change on the test target |
| Editor and backup temp copies | Privileged tool writes temp or backup copies next to the target | Tool configuration and observed temp naming | Report only on live hosts; validate naming in the lab |

Detection notes for symlink following:

- Follow every privileged write to its destination directory.
  If any component of that path is writable by a lower user,
  and the final name is predictable, treat it as a candidate
  until the program's open flags are known.
- In source or scripts, look for pathname writes with no
  symlink defence: bare `open()` / `fopen()` on a computed
  name, shell redirection into shared directories, `cp`,
  `mv`, and `install` onto names in user-controlled dirs.
- At runtime in a lab, a file-access trace that shows a
  privileged process opening a path under a shared directory
  is a strong lead, especially when the open lacks
  `O_NOFOLLOW` or follows an `lstat` on the same name.
- Check the four kernel sysctls below before rating severity.
  With the protections on, the classic `/tmp` symlink and
  hardlink attacks from other users' files are largely
  blocked; with them off, the same program bug is directly
  exploitable. Record the values as evidence either way.

### Insecure temporary-file handling
Temporary files are the most common race surface because the
shared sticky directory is world-writable by design.

| Pattern | Why it is unsafe | Safer replacement |
|---|---|---|
| `mktemp(3)`, `tmpnam(3)`, `tempnam(3)` | Name is generated and returned before any file exists; the caller then creates it in a second step | `mkstemp(3)` / `mkdtemp(3)`, which create the file atomically with mode `0600` |
| Fixed name in `/tmp` | Fully predictable; anyone can pre-plant the name | Per-run random name created with `O_CREAT \| O_EXCL`, or a private temp directory |
| `O_CREAT` without `O_EXCL` | Silently opens an existing file or follows an existing symlink | Add `O_EXCL` so creation fails if the name already exists |
| Name built from PID or timestamp | Guessable within a small search space | Random suffix from the OS random source, created atomically |
| Temp file created with a permissive umask | Other users can read secrets written to the temp file even without a race | Create with mode `0600`; widen only after ownership is fixed via the open descriptor |
| Honouring `TMPDIR` blindly in a privileged program | The caller of the privileged program chooses the directory | Use a fixed, root-owned directory, or a per-service private temp namespace |
| Temp path passed to another program by name | The second program re-opens by path, reopening the race | Pass the open file descriptor instead, for example under `/proc/self/fd` |

Detection notes for temporary files:

- In scripts, search for writes under `/tmp`, `/var/tmp`, and
  `/dev/shm` by privileged jobs, and for name patterns built
  from `$$`, `RANDOM` used as the only entropy, dates, or
  fixed strings. In shell, `mktemp` the command is safe (it
  creates the file); a hand-built name followed by `>` is not.
- In compiled code under review, flag `mktemp`, `tmpnam`,
  `tempnam`, and any `access()` / `stat()` guard immediately
  followed by an open of the same pathname.
- Note the service's temp namespace: a systemd unit with
  `PrivateTmp=yes` gets a private `/tmp` and `/var/tmp`,
  which removes the shared-directory attacker entirely.
  Absence of `PrivateTmp` on a root daemon that writes temp
  files is a reportable hardening gap next to the code flaw.

### TOCTOU windows in privileged file operations
Not every race involves `/tmp`. Any privileged operation that
decides based on a pathname and later acts on the pathname
has the same structure:

| Operation pair | Typical setting | Consequence if the swap wins |
|---|---|---|
| Permission check, then execution | Wrapper stats a script, then executes it | Attacker's replacement script runs privileged |
| Ownership check, then `chown` back | Repair or quota tools acting on home directories | Ownership of an unrelated target file is changed |
| Read config, then act on values | Installer reads a path from a user-writable config, then opens it | Privileged open of an attacker-chosen file |
| Mount or bind source check, then mount | Helper validates a source path, then mounts it | Attacker-controlled tree mounted at a privileged location |
| Quota, backup, or sync by path | Job walks a tree, then copies each entry by name | Symlink entries redirect reads or writes outside the tree |
| Setuid helper with a file argument | Helper validates the argument file, then processes it again | Second open reaches a different, protected file |

Detection via code and configuration review:

1. List every privileged program, script, and job from
   Phases 4 and 5 of the workflow, then read each one
   specifically for the two-step pattern: a test, check, or
   listing of a pathname followed by a second use of the
   same pathname. One pass with only this question in mind
   finds races that a general read misses.
2. Mark every object that lives in a directory writable by a
   lower-privilege user. A two-step pattern on a root-owned
   path in a root-owned directory is not exploitable; the
   same pattern under a shared or user directory is.
3. For compiled helpers, review which flags the open uses.
   The presence of `O_NOFOLLOW`, `O_EXCL`, or an `openat2`
   resolve mask is evidence the author handled the race;
   their absence on a shared-directory path is the finding.
4. Check whether the program operates on the open file
   descriptor after opening (descriptor-based calls such as
   `fstat`, `fchmod`, `fchown`) or keeps returning to the
   pathname. Descriptor-based handling after a single safe
   open closes the window; repeated pathname use keeps it
   open.
5. Validate only in the lab or against planted test files:
   pre-plant the symlink, let the job run on its normal
   schedule, and show the effect on the test file. Never
   point a test symlink at a real system file.

### Standard defences against race and link attacks
Recommend these in order: fix the program first, then the
kernel settings, then the service isolation around it.

| Defence | Level | What it actually guarantees |
|---|---|---|
| `O_NOFOLLOW` on open | Program | The open fails with `ELOOP` if the final path component is a symlink; the process never silently follows a planted link |
| `O_CREAT \| O_EXCL` | Program | Creation is atomic: the call fails rather than opening anything that already exists at the name |
| `mkstemp` / `mkdtemp`, `O_TMPFILE` | Program | The temp object is created by the kernel in one step, with restrictive permissions and, for `O_TMPFILE`, no directory entry to race at all |
| `openat` with a directory descriptor | Program | Operations are anchored to an already-opened directory, so renaming or swapping path components above it cannot redirect them |
| `openat2` with a resolve mask | Program | Kernel-enforced resolution policy in one call: `RESOLVE_NO_SYMLINKS` refuses symlinks, `RESOLVE_NO_MAGICLINKS` refuses `/proc` magic links, `RESOLVE_BENEATH` keeps resolution under the starting directory, `RESOLVE_NO_XDEV` refuses crossing mounts |
| Verify after open | Program | `fstat` the opened descriptor and compare device, inode, owner, and type against expectations before trusting the contents |
| `fs.protected_symlinks = 1` | Kernel sysctl | In sticky world-writable directories such as `/tmp`, a symlink may only be followed when its owner matches the follower or the directory owner (available since Linux 3.6) |
| `fs.protected_hardlinks = 1` | Kernel sysctl | A user cannot create a hardlink to a file they do not own and cannot read and write, which blocks the temp-name-to-sensitive-file link (since Linux 3.6) |
| `fs.protected_regular = 1` or `2` | Kernel sysctl | Restricts `O_CREAT` opens of regular files owned by others in sticky world-writable directories; `2` also covers world-writable directories without the sticky bit (since Linux 4.19) |
| `fs.protected_fifos = 1` or `2` | Kernel sysctl | Same protection as `protected_regular`, applied to FIFOs in shared directories (since Linux 4.19) |
| `PrivateTmp=yes` | systemd unit | The service sees its own `/tmp` and `/var/tmp`; other users cannot plant names there at all |
| Root-owned, non-shared work directories | Configuration | A privileged program that never writes into a directory a lower user can write has no link to follow |

Defence notes:

- `O_NOFOLLOW` only covers the final component. A symlink in
  an intermediate directory still redirects the open, which
  is why `openat2` with `RESOLVE_NO_SYMLINKS` or a
  descriptor-anchored walk is the complete fix.
- The `protected_*` sysctls are safety nets, not program
  fixes. They cover the shared sticky directories; a race
  inside a user-owned home or application directory is
  outside their scope, so report the program flaw even when
  the sysctls are on, and note the reduced exposure.
- Most current distributions ship all four `protected_*`
  settings at `1` by default. A value of `0` on an assessed
  host is itself a finding worth recording, with the exact
  sysctl, its current value, and where it is set.

## Capability-based escalation in depth
The capability table in the Techniques section lists the
headline cases. This section gives the per-capability view an
assessor needs to rate a real `getcap` result, because the
risk of a capability depends entirely on which binary holds
it: the same capability is minor on a narrow single-purpose
helper and root-equivalent on an interpreter, a file manager,
or any binary that can be made to run attacker code or act
on attacker-chosen files.

Rating key used below: **Root-equivalent** means a holder
that can be driven by the attacker reaches root or arbitrary
file control directly. **Strong assist** means the capability
does not yield root alone but removes a protection another
path depends on. **Contextual** means the risk turns on what
else the host exposes.

| Capability | What the kernel lets the holder do | Why it escalates when an attacker can drive the holder | Rating |
|---|---|---|---|
| `CAP_SETUID` | Change real, effective, and saved UIDs to any value, including 0 | A drivable holder simply becomes root | Root-equivalent |
| `CAP_SETGID` | Change GIDs to any value, including privileged groups | Become group root, disk, or shadow, then use that group's access | Root-equivalent in effect |
| `CAP_SETFCAP` | Set file capabilities on any file | Stamp `CAP_SETUID` (or any set) onto an attacker-owned binary, then run it | Root-equivalent |
| `CAP_SETPCAP` | Move capabilities between the holder's sets and adjust another thread's capability state within the permitted rules | Can widen the holder's own capability set beyond what was granted | Root-equivalent in effect |
| `CAP_DAC_OVERRIDE` | Bypass file read, write, and execute permission checks | Read or overwrite any file the holder can be pointed at, including protected configs and keys | Root-equivalent in effect |
| `CAP_DAC_READ_SEARCH` | Bypass file read and directory search checks; also used by handle-based opens | Read any file the holder can be pointed at; reading a planted test file proves it | Strong assist to root-equivalent |
| `CAP_CHOWN` | Change file ownership to any user and group | Take ownership of a privileged file, then edit it as its owner | Root-equivalent in effect |
| `CAP_FOWNER` | Bypass permission checks on operations that normally require owning the file, such as changing its mode | Strip or set modes on files the attacker does not own, opening the next step of a chain | Strong assist |
| `CAP_SYS_ADMIN` | A very wide set: mount and unmount, many namespace and BPF-adjacent operations on older kernels, and other administration actions | Mounting an attacker-controlled filesystem or entering privileged namespaces usually reaches root; treat any drivable holder as root | Root-equivalent in practice |
| `CAP_SYS_PTRACE` | Trace and control processes beyond the caller's own, subject to the ptrace scope rules | Attach to a root process and inject or read memory; validate by report only, never by injecting into a real process | Root-equivalent in effect |
| `CAP_SYS_MODULE` | Load and unload kernel modules | A loaded module runs in ring 0; report only, module loading is never a proof step | Root-equivalent |
| `CAP_MKNOD` | Create device nodes with arbitrary major and minor numbers | Create a node for a host disk or memory device, then read it if device cgroup rules allow | Strong assist to root-equivalent |
| `CAP_NET_ADMIN` | Configure interfaces, addresses, routes, firewall rules, and traffic control | Redirect or expose network flows, weaken firewall policy the assessment relies on | Strong assist |
| `CAP_NET_RAW` | Create raw and packet sockets | Spoof and sniff traffic at the holder's privilege level; an enabler, not root by itself | Contextual |
| `CAP_SYS_CHROOT` | Change root directory | Alone it does not grant root, but combined with a setuid binary planted inside the new root it is a known chain step | Contextual |
| `CAP_SYS_RESOURCE` | Raise hard resource limits and override some quota and limit checks | Removes limits other controls depend on; rarely a path by itself | Contextual |
| `CAP_LINUX_IMMUTABLE` | Set and clear immutable and append-only file flags | Clear the immutable flag protecting a file, or lock files against their owner | Strong assist |
| `CAP_AUDIT_CONTROL` | Configure the audit subsystem and its rules | Disable or alter the logging that would record the rest of the chain | Strong assist |
| `CAP_MAC_OVERRIDE` / `CAP_MAC_ADMIN` | Bypass or administer mandatory access control policy (SELinux, Smack) | Defeats the MAC layer that was containing the compromised account | Strong assist |
| `CAP_BPF` | Load and manage BPF programs and maps (split from `CAP_SYS_ADMIN` in Linux 5.8) | Kernel-level observation or interference, depending on program type and helper access | Strong assist |
| `CAP_PERFMON` | Use performance monitoring beyond the restricted unprivileged scope (split from `CAP_SYS_ADMIN` in Linux 5.8) | Kernel and cross-process performance data; mainly an information and enabler risk | Contextual |
| `CAP_KILL` | Send signals to any process | Kill security agents or privileged helpers to open a window; disruptive, not root by itself | Contextual |
| `CAP_NET_BIND_SERVICE` | Bind to privileged ports below 1024 | Impersonate a trusted low-port service; low risk alone, relevant in service-spoofing chains | Contextual |

Detection notes for capabilities:

- Inventory with a recursive capability listing over the
  mounted filesystems and diff against the distribution
  baseline, exactly as for SUID files. Expected holders are
  few and well known, for example a ping helper holding only
  `CAP_NET_RAW`; anything outside the baseline is a lead.
- Rate the holder, not just the capability: check whether the
  binary is an interpreter or runtime, accepts file arguments
  the attacker chooses, loads plugins or modules, or reads
  configuration from user-writable paths. Any of those turns
  a Strong assist row into a practical root path.
- Decode effective capability sets of running processes as
  well as file capabilities. A service started with a broad
  ambient or inherited set can hold privilege that no file
  listing shows.
- Remember that file capabilities live in the
  `security.capability` extended attribute. Copies or backups
  that drop extended attributes silently drop the capability,
  and restores that preserve them silently restore it; check
  the live file, not the package manifest.
- A capability set that includes `CAP_SETUID`, `CAP_SETFCAP`,
  `CAP_SYS_ADMIN`, or `CAP_DAC_OVERRIDE` on any binary a
  lower user can execute should be reported at the same
  severity as a SUID root binary until proven undrivable.

## sudo wildcard and loader-variable classes in depth
Two sudo classes are routinely under-rated because the rule
looks narrow in the summary listing. Both are decided by the
raw sudoers text, which is why this skill insists on reading
it. Treat every rule below as unproven until the exact rule,
its tags, and the applicable `Defaults` lines are quoted in
the evidence.

### Wildcard classes
sudo matches the command and its arguments against the rule
pattern. A `*` in that pattern is a general match, not a
single safe token: depending on where it sits it can absorb
extra arguments, option flags, path separators, and in the
command position whole other programs. The sudoers manual
itself warns that wildcards in command line arguments must
be used with care.

| Class | Rule shape | How it widens | Detection notes |
|---|---|---|---|
| Wildcard argument tail | A fixed command followed by `*` as the argument pattern | Any arguments at all are accepted, including option flags the author never considered; for many tools one flag runs a command, opens an editor, or reads an arbitrary file | Read the rule, then check the allowed program's option set for command-execution, pager, editor, and file-read options |
| Wildcard inside a path argument | Command allowed on a path containing `*`, such as a log or home directory pattern | The match is not confined to one directory level the way administrators expect; `..` components and deeper paths can fall inside the pattern | Test in the lab with a planted file outside the intended directory; on a live host, reason from the pattern and report it as unvalidated |
| Wildcard command name | The command position itself contains `*`, or a whole directory of commands is granted | Every program the pattern reaches is allowed, including any the user can add if the directory is writable | List every file the pattern currently matches and check the writability of the directory it ranges over |
| Wildcard plus `NOPASSWD` | Any wildcard rule also tagged `NOPASSWD` | The widened path needs no password, so any process running as the user can use it without interaction | Flag the combination explicitly; it converts a local bug in any of the user's processes into silent privilege |
| Wildcard with user-chosen input file | Command pattern allows the user to name the file the privileged command reads, edits, or copies | The privileged program can be pointed at protected files; editors and copy tools then expose or overwrite them | Check whether the program follows symlinks on its input and whether its output path is also user-chosen |
| Empty-argument trap in reverse | Rule written to allow a command with no arguments, but no explicit empty string in the rule | sudo rules that do not pin arguments can accept arguments the author assumed were excluded | Confirm whether the rule pins arguments at all; if it names only the command, assume arbitrary arguments are allowed |

Safe proof for wildcard findings stays minimal: use the
widened match to run `id` as the target user, or to read the
planted protected test file, and nothing more. Quote the raw
rule in the report next to the exact command line used, so a
reader can see the match without trusting the summary.

Remediation pattern: replace the wildcard with the exact
command and exact argument list, or move the privileged
action into a small root-owned helper that takes no
user-controlled arguments at all. Where a directory of files
must be served, validate the resolved path inside the helper
rather than with a sudoers pattern.

### LD_PRELOAD and LD_LIBRARY_PATH classes
The dynamic loader reads `LD_PRELOAD` (objects loaded before
all others) and `LD_LIBRARY_PATH` (extra library search
directories) from the environment. If either variable reaches
a process that runs with higher privilege, code from an
attacker-chosen library runs at that privilege. The loader
ignores these variables for setuid binaries themselves
(secure-execution mode), so the real exposure is the paths
that carry the variables into a privileged process that is
not itself protected, or that re-launches other programs.

| Class | Precondition | How to check | Safe proof |
|---|---|---|---|
| `env_keep` preserves loader variables | `Defaults env_keep` lists `LD_PRELOAD` or `LD_LIBRARY_PATH` | Read the raw `Defaults` lines, not the summary | Lab only: test library whose constructor prints a marker, loaded via the allowed sudo command |
| `SETENV` tag on a rule | Rule carries `SETENV`, letting the caller supply environment variables on the command line | Inspect the tags on each rule in the raw policy | Show the variable reaching a harmless test command in the lab |
| `env_check` mistaken for a filter | Policy relies on `env_check` to vet loader variables | Note that `env_check` only rejects values containing `/` or `%` formatting risks in specific ways and is not a substitute for deleting the variables | Report the configuration weakness; no live load needed |
| Privileged non-sudo launcher | A root daemon, cron job, or service starts a helper and passes the caller's environment through | Read the unit, job, and launcher code for environment handling | Marker library in the lab environment of the calling account |
| Writable loader configuration | `/etc/ld.so.preload` or a file under the loader config directories is writable by a lower user | Permissions on the preload file and the config directory chain | Report only; editing loader configuration on a live host is out of scope |
| Writable library search path entry | A directory named by a privileged binary's `DT_RPATH` / `DT_RUNPATH`, or by a root-owned loader config, is user-writable | Inspect the binary's dynamic section and the loader configuration; check each directory's ownership | Lab copy of the binary loads a marker library; report on live hosts |
| Interpreter startup variables | `env_keep` or a service environment preserves variables such as `PYTHONPATH`, `PERL5LIB`, or `RUBYLIB` for a privileged interpreter | `Defaults` and unit environment review, matched against the interpreters in the sudo rules | Test module that writes a marker file only |

Detection notes for loader-variable findings:

- Grep the raw sudo policy for `env_keep`, `SETENV`, and any
  `LD_` string, then check the compiled-in and configured
  `env_delete` behaviour: a correct policy deletes loader
  variables, and any exception needs a written justification.
- Check the service side too: a systemd unit's
  `Environment=` or `EnvironmentFile=` that sets a loader or
  interpreter path variable to a user-writable directory is
  the same finding without sudo being involved.
- Distinguish theoretical from reachable. The finding needs
  a named privileged process the variables actually reach;
  record that process and the rule or unit that carries the
  variable, not just the variable's presence.
- Remediation is deletion, not filtering: remove loader
  variables from `env_keep`, drop the `SETENV` tag, pin
  `secure_path`, and keep loader configuration files and
  every directory in a privileged binary's search path
  root-owned and root-writable only.

## Cron and systemd path hijack classes in depth
Scheduled and service execution repeats the same core flaw in
several distinct shapes: a privileged context resolves a name
through a search path, or expands a pattern, in a place a
lower user controls. Enumerate each shape separately, because
the fix and the evidence differ.

### Cron classes

| Class | Precondition | How to check | Safe proof |
|---|---|---|---|
| Cron `PATH` hijack | The crontab sets a `PATH` (or inherits cron's default) containing a directory writable by a lower user, and a job calls a command by bare name | Read the `PATH=` line in the crontab and the job's command names; check writability of each `PATH` entry in order | Place a test helper with the called name in the writable entry; it writes a marker on the next scheduled run |
| Cron `SHELL` or home influence | The job's shell or working directory resolves through user-influenced settings | Read the crontab header lines (`SHELL`, `HOME`, `MAILTO`) and the job itself | Report the setting and the resolution chain; validate on a clone |
| Relative command in a root script | A root-run script itself calls helpers by bare name, inheriting whatever `PATH` the scheduler supplied | Read the whole script, listing every bare command name it uses | Same marker-helper proof as the `PATH` class, against the script's own calls |
| Wildcard expansion into options | A root cron command expands `*` in a user-writable directory and passes the names to a tool such as GNU tar, `rsync`, or `cp` | Read the cron command for a glob inside a writable directory and identify the receiving tool's option parsing | In the lab, a file whose name is a tool option (the classic case is a tar checkpoint action) triggers a marker only |
| Writable file in a cron directory | A file inside a periodic directory (`cron.daily` style) or a `cron.d` fragment is writable, or its directory is | Permissions on every file and the containing directory in each cron location | Report; add a marker job only in the lab |
| Run-parts name trap | A periodic directory is writable, so a new file with a run-parts-valid name can be added | Directory writability plus the run-parts naming rules for that directory | Lab only marker job with a compliant name |

Detection notes for cron:

- Reconstruct the environment cron actually supplies: the
  `PATH`, `SHELL`, and `HOME` come from the crontab header
  and cron's own defaults, not from an interactive login.
  Record them verbatim; most `PATH` findings are invisible
  if the assessor assumes the login `PATH`.
- For every job, resolve each bare command name against that
  `PATH` in order and record the first writable directory
  that would win. That resolution table is the evidence.
- Wildcard findings need the receiving tool named. A glob is
  only dangerous when the tool treats a leading-dash filename
  as an option; name the tool and the option class in the
  report instead of claiming the glob alone is exploitable.

### systemd classes

| Class | Precondition | How to check | Safe proof |
|---|---|---|---|
| Unit `PATH` hijack | The unit's `Environment=PATH=` (or the manager's default environment) includes a writable directory, and an `Exec` line names a command without an absolute path, so systemd searches that `PATH` | Show the unit with `systemctl cat` and `systemctl show` for its environment and `ExecStart`; resolve the search order | Marker helper in the writable entry, triggered by an approved service start in the lab |
| Writable unit search path entry | A directory with precedence in the unit search path, such as the system unit directory under `/etc`, is writable by a lower user, allowing a new unit or an override | List the unit search path for the manager and check ownership of each directory in precedence order | Report; creating units on a live host is out of scope |
| Writable drop-in directory | A `<unit>.d` drop-in directory for a privileged service is writable, so an override can change its `ExecStart` or environment | Check drop-in paths reported for the unit and their directory permissions | Report only on live hosts |
| `EnvironmentFile` hijack | The unit loads an environment file that is writable by a lower user, and the file can set `PATH` or loader and interpreter variables used by the service | Read the unit's `EnvironmentFile` lines and the file's permissions | Marker value proven in the lab; report on live hosts |
| `WorkingDirectory` plus relative references | The service runs in a user-writable working directory and its command or configuration refers to files by relative name | Read `WorkingDirectory=` and scan the command line and configs for relative paths | Report the chain; validate relative resolution on a clone |
| Timer driving a weak target | A timer activates a service whose unit, script, or environment has any flaw above | List timers and resolve each one to its target unit, then apply the checks above to that unit | Same proof as the underlying unit flaw, on the timer's normal schedule |
| Generator or hook directory writable | A generator directory in the search path is writable, so a lower user can plant a program the manager runs as root at reload or boot | Check ownership of the generator directories for both managers | Report only |

Detection notes for systemd:

- Always pull the effective unit, not just the fragment on
  disk: drop-ins change `ExecStart` and environment, and the
  finding often lives in a drop-in the first read missed.
- Record `FragmentPath` and the drop-in list for every
  privileged unit in evidence, and check permissions on
  every path in that list, including the directories.
- Check both managers. A user manager unit cannot grant root
  by itself, but a system unit that can be influenced through
  a user-writable `EnvironmentFile`, working directory, or
  data directory is a system finding.
- Remediation follows one rule for both schedulers: absolute
  paths for every command, a `PATH` containing only
  root-owned directories, unit and drop-in files root-owned,
  and environment files treated with the same ownership
  discipline as the unit itself.

## Worked walkthrough

Scenario: a tester-owned lab VM, low-privilege account
`labuser`, and a planted misconfiguration for training: a
copy of the Python interpreter carries a file capability.
A root-owned marker file proves impact without touching
real data. The walkthrough enumerates, ranks, validates
at proof level, and cleans up.

**Step 1 — stabilise and record the starting point.**

```bash
id; hostname; date -u +%FT%TZ; uname -a
ls -l /root/lab-marker.txt 2>&1   # expected: permission denied
cat /root/lab-marker.txt 2>&1     # expected: permission denied
```

**Step 2 — privilege configuration inventory.** The three
classic surfaces, read-only:

```bash
sudo -l 2>/dev/null
find /usr /opt -perm -4000 -type f 2>/dev/null
getcap -r /usr /opt 2>/dev/null
```

Expected in this lab: `getcap` reports the planted line,
of the form `/opt/lab/python3 cap_setuid=ep`. SUID and
sudo results are recorded even when empty — the negative
space is part of the inventory.

**Step 3 — rank the candidate.** `cap_setuid` on an
interpreter is a direct path: the process may set its UID
to 0. It outranks every other candidate because it needs
no race, no writable path, and no second bug. Kernel
exploits are not considered; a configuration path exists.

**Step 4 — proof at marker level.** Read the marker as
root; do not open a shell, do not read anything else:

```python
#!/usr/bin/env python3
"""Lab proof: cap_setuid interpreter reads the root marker.

Run with the capability-bearing interpreter found in Step 2.
Benign target only: /root/lab-marker.txt on the lab VM.
"""
import os

print("before: uid", os.getuid(), "euid", os.geteuid())
os.setuid(0)
print("after:  uid", os.getuid(), "euid", os.geteuid())
with open("/root/lab-marker.txt", encoding="utf-8") as handle:
    print("marker:", handle.read().strip())
```

```bash
/opt/lab/python3 proof_marker.py
```

Expected: UID transitions to 0 and the marker text prints.
That output, plus the `getcap` line, is the complete
evidence chain.

**Step 5 — fix and retest.** The owner removes the
capability; the same proof must now fail:

```bash
# As root on the lab VM:
setcap -r /opt/lab/python3
getcap /opt/lab/python3        # expected: no output
# As labuser again:
/opt/lab/python3 proof_marker.py   # expected: PermissionError
```

**Step 6 — cleanup and report.** Proof script deleted,
marker left in place for the next exercise, timestamps and
commands filed. Finding: file capability `cap_setuid` on
an interpreter binary (MITRE ATT&CK T1548 family) granted
unprivileged-to-root transition; remediation is removing
the capability or replacing the interpreter grant with a
narrow, audited sudo rule.

> [!CAUTION]
> The proof reads one planted marker on a lab VM. The same capability on a production host is reported from enumeration evidence and validated only within the written scope.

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

## Sources & references

- MITRE ATT&CK, *Abuse Elevation Control Mechanism*
  (T1548), including T1548.001 Setuid and Setgid and
  T1548.003 Sudo and Sudo Caching — technique framing for
  SUID, sudo, and capability paths.
  https://attack.mitre.org/techniques/T1548/
- Linux man-pages project, *capabilities(7)* — capability
  list, file capability transformation during execve, and
  per-thread capability sets.
  https://man7.org/linux/man-pages/man7/capabilities.7.html
- sudo project, *sudoers(5)* — sudo security policy,
  user specifications, tags (NOPASSWD, NOEXEC, SETENV),
  credential caching, and logging.
  https://man7.org/linux/man-pages/man5/sudoers.5.html
- Linux man-pages project, *execve(2)* and *credentials(7)*
  — real/effective/saved UID semantics behind setuid
  behaviour. https://man7.org/linux/man-pages/man2/execve.2.html
- systemd project documentation, *systemd.service(5)* and
  *systemd.timer(5)* — unit execution context, user/group
  directives, and timer activation.
  https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html
- cronie / Vixie cron documentation, *crontab(5)* — cron
  table format, environment handling, and PATH behaviour.
  https://man7.org/linux/man-pages/man5/crontab.5.html
- GTFOBins project — curated catalogue of Unix binaries
  whose legitimate functions bypass local restrictions
  when granted via sudo, SUID, or capabilities; used as a
  lookup for grant review, not as proof on its own.
  https://gtfobins.github.io/
- CIS Benchmarks, *CIS Distribution Independent Linux
  Benchmark* — hardening baseline for sudo, SUID, and
  service configuration review.
  https://www.cisecurity.org/cis-benchmarks
- Docker documentation, *Docker daemon attack surface* —
  why docker group membership is root-equivalent.
  https://docs.docker.com/engine/security/
- Linux kernel documentation, *Linux Security Module*
  and user-namespace documentation — container and
  namespace privilege boundaries.
  https://docs.kernel.org/userspace-api/index.html

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

privesc-linux - local enumeration with GTFOBins matching.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/privesc_linux.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py privesc-linux --help
```

Sinopsis: `usage: privesc_linux [-h] [--print-only] [--timeout TIMEOUT] [--max-lines MAX_LINES] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py privesc-linux --print-only
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py privesc-linux --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--print-only` | — |
| `--timeout TIMEOUT` | — |
| `--max-lines MAX_LINES` | — |
| `--out OUT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
