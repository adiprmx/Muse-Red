---
name: container-escape
description: Container escape and runtime misconfiguration testing for authorized assessments: breakout techniques, dangerous capabilities and mounts, and host compromise paths in owned lab and cluster environments.
---

# Container Escape

> Proof-of-concept methodology for testing container breakouts and runtime misconfigurations that let a workload reach the host, in environments you own or are authorized to assess.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites & core concepts: The tester should already be comfortable reading Linux process state under /proc, interpreting capability bitmasks, mount tables, and namespace inodes, and distinguishing a container runtime (runc, crun) from a high-level runtime (containerd, CRI-O, Docker Engine). Core concepts that recur throughout: (1) namespaces isolate visibility (pid, net, mnt, uts, ipc, user, cgroup, time); (2) cgroups limit resources and, in v1, historically exposed a host execution primitive via release_agent; (3) capabilities split root power into discrete bits checked in the initial user namespace for the most dangerous operations; (4) seccomp filters syscalls, LSMs (AppArmor, SELinux) mediate file and capability use, and both are independent layers from namespaces; (5) the runtime and kubelet are privileged host processes whose sockets and APIs are part of the boundary. Without that grounding, a finding such as CAP_SYS_ADMIN cannot be graded correctly.


A container is a set of Linux isolation mechanisms — namespaces, cgroups,
capabilities, seccomp, and a restricted mount table — wrapped around a normal
process. None of those mechanisms is a hypervisor, and every one of them can
be weakened or removed by configuration. A container escape is what happens
when a process that was supposed to see only its own filesystem, processes,
and network instead reaches the host: its files, its processes, its kernel,
its cloud credentials, or the other tenants sharing the node.

This skill covers authorized testing only, at proof-of-concept level, in lab
clusters, owned hosts, and assessment environments where container workloads
are in scope. The goal is to prove that a specific misconfiguration or kernel
exposure breaks isolation, using the smallest demonstration that settles the
question: reading a canary file from the host filesystem, showing the host's
process list, resolving the host's cloud identity, or listing the runtime
socket's containers. It does not cover destructive host modification,
cryptomining-style resource abuse, persistence on shared production nodes,
or escaping from environments the tester is not authorized to test.

Escape paths fall into five families:

- Excessive privilege: privileged containers, added capabilities such as
  SYS_ADMIN or SYS_PTRACE, disabled seccomp or AppArmor, and user-namespace
  settings that hand the workload host-equivalent power by design.
- Dangerous mounts: host filesystem paths, the Docker or containerd socket,
  cloud credential directories, kubelet and runtime configuration, and
  device nodes mounted into the workload.
- Kernel exposure: shared-kernel vulnerabilities, dangerous sysctls, exposed
  /proc and /sys surfaces, and cgroup release mechanisms that turn container
  root into host code execution.
- Runtime and orchestrator abuse: runtime sockets, kubelet APIs, service
  account tokens, and metadata endpoints reachable from the workload, where
  the "escape" is really an API call the platform should never have allowed.
- Image and supply-chain pre-positioning: malicious or trojanized images,
  writable image layers, and entrypoints that run host commands through
  mounted tooling; the escape was planted before the container started.

Key concepts the tester must hold throughout:

- Isolation boundary: the exact mechanism a given path defeats — namespace,
  capability bounding set, mount table, cgroup, or API authorization — named
  explicitly in every finding.
- Container root versus host root: UID 0 inside a user namespace may map to
  an unprivileged host UID; UID 0 without a user namespace is host root
  waiting for a path, and the difference decides severity.
- Effective capability set: what the process can actually do, read from its
  status, not what the deployment file requested.
- Host reach: the graded ladder of impact — host information, host files,
  host processes, host code execution, node credentials, cluster control.
- Shared fate: on a multi-tenant node, one escape endangers every workload
  on the host; blast radius is a property of the node, not the container.
- Detection surface: runtime events, audit logs, and kernel logs that should
  record namespace changes, socket access, and unexpected host interaction.

> **The principle:** A finding is complete only when the starting workload configuration, the specific weakness, the demonstrated host reach, and the cleanup are all recorded.

"Running as privileged" is a configuration observation; it becomes a finding when the tester shows what that privilege reaches.

## When to use

Use this skill when:

- You have shell or code execution inside a container in scope and must
  determine whether the workload is actually isolated from its host.
- A deployment review flags privileged mode, host mounts, host networking,
  or broad capabilities, and the owner wants proof of impact, not opinion.
- A Kubernetes assessment needs the pod-to-host step tested: service account
  abuse, kubelet access, node credential theft, and metadata reachability.
- You are validating a hardening baseline — dropped capabilities, read-only
  root filesystems, seccomp profiles, restricted pod security standards —
  and need to re-run the exact escapes the baseline claims to block.
- A container platform, CI runner, or sandbox product claims tenant
  isolation and the engagement is to test that claim from inside a tenant.
- An incident left a suspicious container on a node and you must establish,
  in a controlled rebuild, what it could have reached.

Do not use this skill when:

- You have no authorized foothold inside any workload; escape testing starts
  from an in-scope container, not from external scanning of a host.
- The node is a shared production host whose other tenants have not agreed
  to testing; an escape proof endangers workloads outside your scope.
- The task is cloud identity escalation with no container position involved;
  use the cloud methodology for that path instead.
- The objective is stealth persistence on a host; this skill demonstrates
  isolation failure, attributed and reversed, nothing more.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record the following before any active step, in the engagement record:

| Item | What to record |
|---|---|
| Environment | Lab cluster, owned host, staging node, or production node, stated plainly |
| Starting workloads | Image, deployment name, namespace, and node for each container in scope |
| Host identity | Hostname, node name, cloud instance identity of the test node |
| Co-tenancy | What else runs on the same node, and whether those workloads are in scope |
| Permitted reach | Information only, canary file read, host command proof, or full node control proof |
| Prohibited actions | Host modification, other-tenant access, persistence, resource abuse |
| Kernel testing | Whether kernel-exploit-class proofs are allowed, or configuration paths only |
| Cleanup owner | Who rebuilds or drains the node if a proof destabilizes it |
| Time window | Start and end, with the timezone used in logs |
| Evidence location | Where configuration dumps, command output, and notes will be stored |

Authorization rules that never bend:

- One node's authorization covers that node. Escaping onto a host does not
  authorize lateral movement to other nodes, the cluster control plane, or
  cloud accounts reachable from the node, unless each is separately listed.
- Other tenants' workloads on a shared node are out of scope even when the
  escape makes them reachable; demonstrate reach with canaries planted in
  advance, never by opening a neighbour's real data.
- Kernel exploitation can panic a host. If the scope does not explicitly
  allow kernel-class proofs, test the configuration paths and report kernel
  exposure as a version-and-configuration analysis instead.
- Prefer a dedicated test node or a drained node for active escape proofs.
  If testing must happen on a live node, agree in advance which proofs are
  read-only and stop at the first sign of node instability.
- Every proof should be reversible in minutes: no modified host binaries, no
  new host users, no scheduled tasks left behind, and a written list of any
  host-side artefact a proof created, for verified removal.

## Workflow

```mermaid
flowchart LR
    A["1 · Establish the starting position"] --> B["2 · Profile the isolation posture"] --> C["3 · Test configuration escape paths"] --> D["4 · Test orchestrator and runtime API paths"] --> E["5 · Grade host reach and blast radius"] --> F["6 · Clean up and verify the node"]
```

### Phase 1 — Establish the starting position

1. Confirm you are in a container and identify the runtime: check for
   container markers, the cgroup path, the runtime socket's presence, and
   the orchestrator's injected environment.
2. Record the workload's identity: user and group IDs, hostname, namespace
   set, and whether the process tree shares the host PID namespace.
3. Record the orchestrator context: namespace, pod or service name, service
   account, node name, and any labels or annotations that describe policy.
4. Snapshot the deployment configuration (pod spec, compose file, run
   command) exactly as deployed; most escapes are visible in this document.
5. Deliverable: a starting-position card per workload: runtime, IDs,
   namespaces, orchestrator context, and the as-deployed configuration.

### Phase 2 — Profile the isolation posture

1. Read the effective capability set, no-new-privileges flag, seccomp mode,
   and user mapping from the process status and configuration.
2. List the mount table and flag every host path, socket, device, and
   credential directory that appears in it.
3. Check namespace sharing: host network, host PID, host IPC, and whether
   the root filesystem is writable or read-only.
4. Check kernel surfaces: writability of /proc and /sys entries, exposed
   sysctls, cgroup version and delegation, and loaded device nodes.
5. Deliverable: an isolation profile marking each boundary as enforced,
   weakened, or absent, with the configuration line responsible.

### Phase 3 — Test configuration escape paths

1. Work the catalogue in the Techniques section in order of safety: socket
   access, dangerous mounts, capability abuse, namespace sharing, then
   cgroup and kernel paths only if the scope allows them.
2. For each path, prove the minimum: read the canary, list the host view,
   resolve the host identity, or run one harmless host-context command.
3. Record the exact configuration item that enables the path before using
   it; if the path works and no configuration explains it, treat it as a
   possible kernel or runtime issue and escalate the analysis.
4. Test the negative controls too: paths that fail show which hardening is
   actually working, and the failure mode (denied, not present, filtered)
   is evidence worth keeping.
5. Deliverable: one escape record per proven path: weakness, mechanism,
   demonstrated host reach, and the configuration citation.

### Phase 4 — Test orchestrator and runtime API paths

1. From the workload, test the service account token: where it is mounted,
   what it can do, and whether it can create pods, read secrets, or exec
   into neighbours.
2. Test the kubelet and runtime endpoints reachable from the workload:
   read-only ports, metrics, logs, and any exec or run capability.
3. Test the cloud metadata endpoint from inside the container, including
   whether network policy or hop limits separate the workload from the
   host's identity.
4. Where a runtime socket is reachable, prove control by listing workloads
   through it; launching a new privileged workload is a separate, explicit
   scope decision, not a default proof step.
5. Deliverable: an API-reach record per endpoint: reachable or not, identity
   used, actions proven, and the control that should have blocked it.

### Phase 5 — Grade host reach and blast radius

1. Place each proven path on the host-reach ladder: information, files,
   processes, code execution, node credentials, cluster control.
2. Establish node credentials exposure: kubelet certificates, cloud instance
   identity, SSH keys, and bootstrap tokens reachable from the escape.
3. Establish co-tenant exposure in the abstract: how many workloads share
   the node and what classes of data they hold, without opening their data.
4. Note persistence and detection implications honestly: what the escape
   would let an attacker plant, and what the runtime actually logged.
5. Deliverable: a blast-radius statement per path that severity can rest on.

### Phase 6 — Clean up and verify the node

1. Remove every artefact: files written to the host, workloads started for
   proofs, tokens copied, and mounts created, item by item against the log.
2. Verify from the host side where access is provided: process list, mount
   table, workload list, and filesystem checks for proof artefacts.
3. Restart or rebuild the test workload to its as-deployed state and
   re-resolve its identity to confirm the environment is back to baseline.
4. Deliverable: a cleanup record signed off per artefact, plus any host
   state that could not be restored, escalated to the environment owner.


### Worked walkthrough — privileged pod to host canary (lab only)

Starting position: a test pod in namespace `escape-lab` on a drained lab node,
image agreed with the owner, service account with no API permissions, spec
contains `privileged: true` and no host mounts. The canary is a file planted
by the owner on the host containing a random marker; its value is not a secret.

| Step | Action (proof level) | Evidence captured | What it proves |
|---|---|---|---|
| 1 | Record pod spec, node name, kernel and runtime versions | Spec YAML, version output | Starting configuration is known |
| 2 | Decode CapEff, Seccomp, NoNewPrivs from process status | Status fields, decoded capability list | Effective privilege matches the privileged flag |
| 3 | List host block devices visible inside the container | Device listing | Privileged mode removed device cgroup restriction |
| 4 | Mount the host root partition read-only in a private test directory | Mount table entry | Host filesystem reach without writing to the host |
| 5 | Read only the planted canary file through that mount | Marker string, timestamp | Host file read rung on the reach ladder |
| 6 | Unmount, delete test directory, delete the pod | Host-side check that no mount remains | Cleanup verified from the host side |
| 7 | Check Falco / runtime logs and host audit log for the mount event | Log lines or explicit no-event note | Detection surface graded honestly |

Grading notes: the same pod without `privileged: true` and with all
capabilities dropped fails at step 3 (no host devices) and step 4 (mount
denied). That negative control is recorded with the same rigour as the
positive proof; it shows the control that breaks the chain is admission
denial of privileged mode, not luck. In production the tester stops after
step 2, cites the spec, and reports the precondition with the lab result
attached, rather than mounting a production host filesystem.

Second walkthrough — socket path (abbreviated): workload with the containerd
socket mounted read-write. Step 1 lists containers through the socket
(control-plane reach proven). Step 2, only if scope explicitly allows it,
creates a short-lived test container with a host bind mount that reads the
same canary and then removes itself. Step 3 removes the test container via
the socket and verifies from the host that no container or file remains.
Listing alone is already a finding; creation is not required to grade it.


## Techniques

### Configuration and privilege paths

| Technique | Required condition | Proof action | Signal it worked | Edge cases |
|---|---|---|---|---|
| Privileged container abuse | privileged: true or equivalent | Read a host device or canary via the unrestricted device cgroup | Host block device or canary content visible | Some platforms label a workload privileged but still apply seccomp; verify effective state |
| Runtime socket control | docker.sock / containerd.sock / crio.sock mounted | List workloads through the socket | Runtime returns the host's workload list | Listing proves control-plane reach; creating a privileged workload is the full escape and needs explicit scope |
| Host root filesystem mount | Host / mounted at any in-container path | Read the planted host canary file | Canary marker returned | Read-only mount still leaks credentials and configuration; writable mount is host code execution via cron, SSH keys, or binaries |
| Host path sub-mounts | /etc, /root, /var/log, kubelet dirs mounted | Read the canary planted in that path | Canary or config content returned | A "harmless" log mount can expose tokens and session data in log lines |
| SYS_ADMIN capability | CAP_SYS_ADMIN in effective set | Perform a mount operation in a test mount namespace | Mount succeeds where it should be denied | SYS_ADMIN plus user namespace settings decides real power; test, do not assume |
| SYS_PTRACE with host PID namespace | CAP_SYS_PTRACE and shared PID ns | List and inspect a host process's metadata | Host processes visible and inspectable | Process injection is beyond proof level; metadata inspection establishes the path |
| SYS_MODULE / SYS_RAWIO / SYS_BOOT | Dangerous capability present | Show the capability in the effective set and cite the kernel surface | Capability confirmed effective | Do not load modules or touch raw devices as proof; capability plus kernel surface is the finding |
| DAC_READ_SEARCH / DAC_OVERRIDE | File-access capabilities broad | Read a host-mounted file the workload UID could not otherwise open | File content returned | Only matters combined with a host mount; record the combination as one path |
| hostNetwork abuse | Pod or container shares host network | Reach a host-only service or metadata endpoint | Host-local service answers the workload | Also removes network policy enforcement in many clusters; test policy separately |
| hostPID / hostIPC abuse | Shared host namespaces | Enumerate host processes or shared memory segments | Host entries visible | Visibility alone can leak secrets from process arguments and environments |
| Writable /proc/sys or sysrq | /proc mounted read-write, masked paths absent | Show writability of a harmless probe entry, without changing system state | Entry accepts a write in a lab node only | Changing sysctls is host modification; in production scope, report exposure without writing |
| cgroup release_agent (v1) | cgroup v1, SYS_ADMIN, writable cgroupfs | Demonstrate the notification mechanism in a disposable lab node | Host-context command marker appears | Classic but destructive-adjacent; lab nodes only, never shared nodes |
| cgroup v2 delegation abuse | Delegated writable cgroup subtree | Show the delegated controls the workload can change | Controller settings readable and writable | Impact varies widely by runtime; document the exact delegated files |
| Kernel vulnerability exposure | Unpatched host kernel, reachable syscall surface | Version and configuration analysis; exploit proof only in a disposable lab | Kernel version matches a known container-relevant flaw | Never run public kernel exploits on shared or production nodes |
| Insecure user namespace mapping | Container root maps to host root | Create a file on a host mount and check ownership from the host side | File owned by host root | The inverse (rootless mapping) is a defence; record which mapping is in force |

### Orchestrator and platform paths

| Technique | Required condition | Proof action | Signal | Notes |
|---|---|---|---|---|
| Service account token abuse | Automounted token with broad RBAC | Query the API with the token; list its permissions | API returns permissions beyond the workload's needs | The most common real pod-to-node path: create a privileged pod, then use the configuration paths above |
| Kubelet API abuse | Kubelet read-only or authenticated port reachable, weak auth | List pods or read logs through the kubelet endpoint | Node's pod list returned | Anonymous kubelet access turns one pod into node-wide log and exec reach on some configurations |
| Node credential theft | Escape or mount exposes kubelet certs or cloud identity | Resolve the node's identity with the stolen material once | Caller identity is the node | Node identities can often list secrets cluster-wide in permissive clusters |
| Metadata from container | IMDS reachable, hop limit above 1, no egress policy | Request the host role's identity document | Host role name returned | Bridges to cloud escalation: the host role is frequently stronger than any workload role |
| Admission and policy gaps | No policy engine, or restricted standards not enforced | Deploy the weakest test workload the API accepts in a lab namespace | Privileged test pod admitted | Admission failure is a platform finding even before any escape is run |
| Image pull and registry abuse | Writable registry, or node pulls by mutable tag | Show the tag can be replaced or the manifest is unsigned | Registry accepts an unsigned replacement in the lab | The escape arrives at deploy time; pair with admission signature checks |
| Tainted node / scheduling abuse | Workload can tolerate all taints or set node affinity freely | Show the workload can schedule onto control-plane or sensitive nodes | Scheduling decision recorded | Reaching a sensitive node multiplies every other path's value |
| Container runtime config exposure | Runtime config or socket directory readable | Read runtime configuration and socket paths | Config content returned | Often the stepping stone that turns information into socket control |

### Signals and how to read them

| Observation | Likely meaning | Next check |
|---|---|---|
| "container" markers absent, host hostname present | Possible host namespace sharing or a VM, not a container | Verify cgroup path and namespace inodes before claiming any position |
| CapEff is all-ones (full set) | Privileged or near-privileged workload | Check seccomp and user mapping to grade real power |
| Seccomp field shows 0 (disabled) | No syscall filtering | Note which dangerous syscalls the finding depends on |
| Socket file exists but connection refused | Socket mounted but runtime ACL or namespace separates it | Record as a partial control; test from the workload's mount namespace only |
| Metadata request times out from container but works on host | Hop limit or network policy is working | Credit the control; test other workload types before generalizing |
| Token exists but API returns forbidden for everything | RBAC is correctly minimal | Record as a working defence, not a failed test |
| Host canary readable but not writable | Read-only host mount | Severity rests on what the readable paths contain: credentials, keys, configs |

### Conditions that change the result

| Condition | Effect on testing |
|---|---|
| Rootless runtime or user-namespace remapping | Container root is an unprivileged host UID; many paths collapse to information-only |
| gVisor, Kata, or microVM isolation | Kernel paths largely disappear; focus shifts to configuration and API paths |
| Pod Security Standards (restricted) enforced | Privileged proofs should fail at admission; an admitted privileged pod is itself the finding |
| Seccomp runtime-default profile | Blocks the riskiest syscalls; record profile name in every capability finding |
| Read-only root filesystem | Limits in-container tooling and staging, but does not stop socket or mount paths |
| Egress network policy | Decides metadata and API reach more than container configuration does |
| Windows containers | Different boundary (job objects, Hyper-V isolation); Linux techniques do not transfer directly |

### Escape precondition catalogue — complete sweep

Use this catalogue as the checklist for Phase 2 profiling. Every row is a
precondition to verify from effective state, not from the manifest alone.

| # | Precondition | How to verify from inside | Host reach if present | Default that should prevent it | ATT&CK / note |
|---|---|---|---|---|---|
| 1 | privileged: true | CapEff all-ones, host devices visible, seccomp often 0 | Full host: devices, mounts, module load | PSS Baseline/Restricted denies it | T1611 Escape to Host |
| 2 | CAP_SYS_ADMIN added | Decode CapEff bit 21 | Mount, cgroup, namespace manipulation | Drop ALL, add back narrowly | T1611; most versatile capability |
| 3 | CAP_SYS_MODULE (bit 16) | Decode CapEff | Kernel module load = host kernel code | Never add for app workloads | Kernel surface, lab proof only |
| 4 | CAP_SYS_PTRACE + hostPID | CapEff bit 19 plus shared pid ns inode | Inspect / signal host processes | No hostPID, no SYS_PTRACE | Metadata leak; injection beyond proof |
| 5 | CAP_NET_ADMIN + hostNetwork | CapEff bit 12 plus host net ns | Interface, route, firewall changes on host net | No hostNetwork for apps | Also weakens network policy |
| 6 | CAP_DAC_READ_SEARCH / DAC_OVERRIDE | CapEff bits 2 / 1 | Bypass file checks on mounted host paths | Drop unless justified, read-only mounts | Matters only combined with a mount |
| 7 | CAP_SYS_RAWIO, CAP_SYS_BOOT, CAP_SYS_TIME | Decode CapEff | Raw device I/O, reboot, host clock change | Never add for apps | Cite capability plus surface; do not exercise reboot |
| 8 | CAP_BPF / CAP_PERFMON (kernel 5.8+) | Decode CapEff | eBPF load, perf tracing of host | Restrict; seccomp and LSM gate BPF | Record kernel version |
| 9 | allowPrivilegeEscalation: true + setuid binaries | Spec field plus setuid scan | In-container privilege gain feeding other paths | Set false, no-new-privileges | NoNewPrivs in status is ground truth |
| 10 | Seccomp unconfined / mode 0 | Seccomp field = 0 | Full syscall surface incl. mount, unshare, keyctl | RuntimeDefault or Localhost profile | ATT&CK T1611 names unshare and keyctl abuse |
| 11 | AppArmor unconfined / SELinux disabled | Profile field, host LSM status | Removes mediation of mounts, sockets | Runtime default profile, SELinux enforcing | CVE-2022-0492 needed LSM disabled in practice |
| 12 | hostPath / (host root, rw) | Mount table | Host file write: cron, SSH keys, binaries | Deny hostPath in admission | Classic bind-mount escape in ATT&CK T1611 |
| 13 | hostPath /var/run, /run, socket dirs | Mount table | Runtime socket discovery | Narrowest sub-path, read-only | Stepping stone to socket control |
| 14 | Docker socket mounted | Socket present, version call succeeds | Create privileged container = host root | Never mount into app workloads | T1609 via T1611 |
| 15 | containerd / CRI-O socket mounted | Socket present, listing succeeds | Same as Docker via crictl / ctr | Same | Socket path varies by runtime |
| 16 | /proc host mount or unmasked /proc | Mount table, maskedPaths absent | sysrq-trigger, kcore, /proc/1/root reach | Masked and read-only paths in runtime defaults | Nov 2025 runc family abused procfs timing |
| 17 | /sys mounted rw, dangerous sysctls | Mount table, sysctl list | Kernel parameter changes | Read-only /sys, allowed sysctl list | Unsafe sysctls are a PSS Baseline check |
| 18 | Device nodes exposed | Device listing | Direct block / GPU / device access | Device cgroup, least-privilege plugins | Grade by device: disk differs from GPU |
| 19 | hostNetwork: true | Net ns inode equals host | Node services, metadata, shim API (CVE-2020-15257 class) | Deny for apps | Abstract socket scope is the net namespace |
| 20 | hostPID: true | Pid ns inode equals host | Host process visibility | Deny for apps | Leaks args and env of host processes |
| 21 | hostIPC: true | Ipc ns inode equals host | Host shared memory and semaphores | Deny for apps | Often overlooked |
| 22 | Shared cgroup namespace (legacy) | Cgroup ns inode | Shim and cgroup surfaces widen | Private cgroup ns default in modern runtimes | Record runtime default |
| 23 | Writable cgroupfs, cgroup v1 | Mount table, release_agent present | release_agent host execution | cgroup v2, read-only cgroupfs, no SYS_ADMIN | Pre-CVE-2022-0492 needed SYS_ADMIN in init userns |
| 24 | Delegated cgroup v2 subtree writable | Delegated files writable | Controller manipulation per delegation | Minimal delegation | Enumerate exact delegated files |
| 25 | User namespace disabled, root = host root | Uid mapping is identity map | Any file/capability path lands as host root | Remapping or rootless runtime | Inverse is a defence; record mapping |
| 26 | Unprivileged userns enabled + vulnerable kernel | Host sysctl, kernel version | Gain CAP_SYS_ADMIN in new userns, widen kernel surface (CVE-2022-0185 class) | Patching, sysctl scoping, LSM | See namespace section |
| 27 | Runtime socket via abstract namespace | Host net ns plus UID 0 | Shim API process creation (CVE-2020-15257) | No hostNetwork, non-root, AppArmor deny abstract sockets | Fixed containerd 1.3.9 / 1.4.3 |
| 28 | Cloud credential dirs mounted | Mount table, env scan | Direct credential use without escape | Never mount host credential dirs | Convenience mount mislabelled as harmless |
| 29 | Writable hostPath to kubelet / static pod dir | Mount table | Static pod manifest = node pod creation | Deny, read-only at most | Lab-only proof |
| 30 | Kernel with known container-relevant CVE | uname, owner inventory | Exploit-class escape, lab only | Patch cadence, minimal host OS | See CVE case-study table |

### Capability deep dive — what each bit actually buys

| Capability | Kernel check (concept) | Realistic chain | What blocks it besides dropping the cap |
|---|---|---|---|
| SYS_ADMIN | mount, cgroup, namespace, many ioctls | Mount host fs, write release_agent, create namespaces | Seccomp filtering mount/unshare, LSM, userns scoping |
| SYS_PTRACE | ptrace checks, yama scope | Read host process memory if hostPID shared | yama ptrace_scope, separate pid ns, LSM |
| SYS_MODULE | module load syscall | Load module = arbitrary kernel code | Seccomp blocks finit_module, signed modules, lockdown |
| NET_ADMIN | netlink and device ioctls | Reconfigure host networking if hostNetwork | Separate net ns makes it container-local |
| SYSLOG / SYS_TTY_CONFIG / SYS_PACCT | Misc kernel surfaces | Log reading/clearing, accounting changes | Dropping caps, seccomp |
| BPF (split from SYS_ADMIN in 5.8) | bpf syscall checks | Load tracing/networking eBPF | bpf seccomp, unprivileged BPF disabled sysctl |
| DAC_OVERRIDE + mounted host /etc | File permission checks | Read/write host config regardless of mode bits | Read-only mount, userns remapping |
| MKNOD | Device node creation | Create host device node in mounted dir, then open it | Device cgroup, seccomp, no host mount |

Grading rule: a capability is only as powerful as the namespaces it is
exercised in. CAP_SYS_ADMIN in a private user namespace owned by an
unprivileged host UID is not host SYS_ADMIN; the kernel checks the most
dangerous operations (including the patched release_agent write) for
CAP_SYS_ADMIN in the initial user namespace. Always record the
user-namespace mapping alongside the capability set.

### Mount and socket catalogue — variants reviewers miss

| Mount / socket variant | Why it is dangerous | Review trap |
|---|---|---|
| hostPath /proc from a sub-path bind | Bypasses naive checks for "/" while exposing host proc | Check resolved source, not volume name |
| /var/log host mount (rw or ro) | Log lines contain tokens, session IDs, cloud data | Labelled harmless observability in many charts |
| /etc/kubernetes or kubelet config dir | Contains kubelet certs, bootstrap, static pod manifests | Config read becomes credential theft |
| Docker socket via symlink or renamed path | Scanner looking only for docker.sock misses it | Resolve symlinks in the mount table |
| containerd socket at /run/containerd/containerd.sock | Same control as Docker on containerd nodes | Teams scan only for the Docker path |
| CRI socket /var/run/crio/crio.sock | CRI-O control surface | Runtime identification must come first |
| Podman socket (rootful) | Rootful Podman API equals daemon control | Rootless Podman socket is user-scoped — grade differently |
| gVisor / Kata control sockets | Different boundary; socket reach is not automatically host root | Record isolation technology before rating |
| Cloud metadata via hostNetwork or hop limit >1 | Container inherits node identity documents | Not a mount, but same review pass must catch it |
| Writable /run/secrets or projected token dir overlay | Token theft across pods | Cross-check volume sources against token paths |


### cgroups release_agent — history and version conditions

The release_agent mechanism exists only in cgroup v1. A file at the root of
a v1 hierarchy holds the path of a program the kernel runs, as host root in
the initial namespaces, when a cgroup with notify_on_release set becomes
empty. The classic escape therefore needed: cgroup v1, a writable cgroupfs
mount inside the container, CAP_SYS_ADMIN in the initial user namespace
(typically from a privileged container), a script path visible to the host,
and a child cgroup whose last process exits.

| Era / item | Condition change | Status today |
|---|---|---|
| Classic privileged release_agent (documented since at least 2019) | Privileged container supplies init-userns SYS_ADMIN | Still works in lab on v1 with privileged pod; blocked by dropping privilege and by v2 |
| CVE-2022-0492 (kernel, fixed in 5.17-rc3) | cgroup_release_agent_write lacked a CAP_SYS_ADMIN check in the initial user namespace; a process with SYS_ADMIN only in a new user namespace could write release_agent after mounting cgroupfs via unshare | Outdated on patched kernels; in practice still needed container root, seccomp disabled (to unshare), and AppArmor/SELinux disabled or permissive per Sysdig and Unit 42 |
| cgroup v2 unified hierarchy | No release_agent file exists in v2 | Technique is dead on pure v2 hosts; hybrid hosts must be checked hierarchy by hierarchy |
| Delegated v2 subtrees (rootless, systemd delegation) | Workload may write its delegated controllers | Not release_agent; grade only the delegated files actually writable |
| Falco stable rule for release_agent escapes | Watches writes to release_agent from containers | Detection exists in Falco stable rules; validate it fires |

Outdated-technique flag: tutorials that present release_agent as a generic
modern escape without the v1 + privilege + unpatched-or-privileged
conditions are outdated. On a patched kernel, a non-privileged container on
cgroup v2 has no release_agent path at all.

Worked mini-example (lab, v1, privileged test pod): mount a v1 hierarchy at
a test mount point, create a child cgroup, set notify_on_release, point
release_agent at a host-visible test script that only writes a marker file,
then let the child cgroup empty. The marker appearing with host-root
ownership proves the rung. The same steps on v2 fail at the first file
lookup — record that failure as the negative control.

### Kernel exploit surface scoping

Kernel paths are version-and-configuration analysis in production and proof
only on disposable lab nodes. Scope the surface before naming a CVE.

| Surface | Why containers reach it | Scoping question |
|---|---|---|
| Filesystem drivers (fsconfig, overlayfs) | Mount and image operations exercise them; userns widen reach | Is unprivileged userns creation allowed? Kernel version? |
| Pipe subsystem | Universally available to unprivileged processes | CVE-2022-0847 affected kernels from 5.8 before the fix; it allowed writing to read-only files via pipe buffers |
| Networking stack (netfilter, cls_route) | NET_ADMIN in a userns reaches parsers the host kernel executes | CVE-2022-2588 (cls_route use-after-free) was one flaw used by DirtyCred research (CCS / Black Hat USA 2022) |
| Credential objects (cred) | Every syscall carries them | DirtyCred is a technique, not a CVE: it swaps unprivileged and privileged cred objects by heap reuse, demonstrated on 16 of 24 evaluated CVEs by Lin, Wu and Xing; it has no CVE of its own |
| eBPF verifier / JIT | bpf syscall if not filtered | Is unprivileged BPF disabled? Is bpf in the seccomp profile? |
| keyctl / keyrings | ATT&CK T1611 names keyctl abuse | Is keyctl in the seccomp profile? Docker default blocks add_key/keyctl in current versions — verify profile in force |
| io_uring | Historically bypassed some seccomp/audit visibility | Is io_uring_setup filtered? Record runtime and kernel versions |

Scoping method: (1) record exact kernel version and config facts the owner
provides; (2) list which dangerous syscalls the effective seccomp profile
actually blocks; (3) record whether unprivileged user namespaces are
enabled; (4) only then correlate to named CVEs, and label each correlation
proven-in-lab, version-match-only, or not applicable. Never upgrade a
version match to an escape claim.

### Runtime and kernel CVE case studies (cross-checked)

| CVE | Component and affected range (as documented) | Mechanism in one line | Preconditions that mattered | Fixed in | In-wild vs lab |
|---|---|---|---|---|---|
| CVE-2019-5736 | runc through 1.0.0-rc6, Docker before 18.09.2, CVSS 8.6 per NVD | Container root overwrites host runc binary via /proc/self/exe during exec | Root in container, attacker image or a later docker exec | runc fix using sealed memfd; Docker 18.09.2 | Widely exploited; Hildegard used BOtB tooling for this CVE per ATT&CK S0601 |
| CVE-2020-15257 | containerd before 1.3.9 and 1.4.3 | containerd-shim API on abstract socket reachable from host net namespace; only check was effective UID 0 | hostNetwork plus UID 0 | containerd 1.3.9 / 1.4.3 | Research and tooling proven; requires hostNetwork |
| CVE-2021-30465 | runc before 1.0.0-rc95 | Symlink exchange race could bind-mount host filesystem into a container | Crafted image/volume during creation | runc 1.0.0-rc95 | Lab and advisory proven; creation-time race |
| CVE-2022-0492 | Linux kernel cgroup v1, before 5.17-rc3 fix, CVSS 7.0 | Missing init-userns CAP_SYS_ADMIN check on release_agent write | Root, seccomp and LSM conditions (see above) | Kernel commit requiring CAP_SYS_ADMIN in initial userns | Analysed by Unit 42 and Sysdig; real but condition-heavy |
| CVE-2022-0847 Dirty Pipe | Linux kernel from 5.8, CVSS 7.8 | Pipe buffer flags not initialised, allowing writes into read-only file page cache | Local unprivileged process; does not by itself cross every boundary | Fixes in 5.16.11, 5.15.25, 5.10.102 and later | Exploited in wild for local privesc; container impact depends on reachable files |
| CVE-2022-0185 | Linux kernel fsconfig heap overflow, legacy_parse_param | Heap overflow reachable via a userns with CAP_SYS_ADMIN in that namespace | Ability to create a user namespace | Patched Jan 2022 | Unprivileged userns turned a privileged-looking bug into unprivileged reach; in CISA KEV |
| CVE-2019-16884 | runc through 1.0.0-rc8 | AppArmor check on mount targets incorrect, allowing mount over /proc in crafted images | Crafted image, AppArmor in use | Later runc | Shows LSM bypass and runtime bug can combine |
| CVE-2024-21626 Leaky Vessels | runc 1.1.11 and earlier, CVSS 8.6 | Leaked internal fd gave container process a working directory on host filesystem | Malicious image or runc exec variant | runc 1.1.12 (Jan 2024, Snyk disclosure) | Disclosed with public analysis; unpatched runtimes escape-viable |
| CVE-2024-23651 / 23652 / 23653 | BuildKit, same Leaky Vessels disclosure | Cache-mount race, build-time file deletion, gRPC endpoint weakness during build | Building an untrusted Dockerfile on a host that matters | BuildKit fixes Jan 2024 | Build-time surface: CI runners are the exposed population |
| CVE-2025-31133 / 52565 / 52881 | runc before 1.2.8, 1.3.3, 1.4.0-rc.3 per Nov 2025 advisories | Masked/readonly path handling and procfs write redirection races during setup | Crafted container configuration racing setup | runc 1.2.8 / 1.3.3 / 1.4.0-rc.3 | Advisory-proven; default AppArmor limited some variants |

Contradiction resolved: some summaries call Dirty Pipe a container escape
and others say it is not. Both are partly right. Dirty Pipe gives an
unprivileged process write access to read-only files; inside a container
that can mean overwriting a reachable host-relevant file only when such a
file is reachable across the boundary (shared mount, host binary). Without
that reach it is local privilege escalation inside the container context.
This file grades it by demonstrated reach, never by name alone. A second
contradiction: DirtyCred is often listed with a CVE number in blogs. It has
none; CVE-2022-0847 is Dirty Pipe, and CVE-2022-2588 is one underlying flaw
the DirtyCred demonstrations used. This file follows the CCS 2022 paper.

### Namespace and user-namespace realities

| Reality | Consequence for testing |
|---|---|
| Namespaces isolate visibility, not the kernel: all containers share one kernel | A kernel flaw is a host flaw; namespace counts do not grade kernel risk |
| User namespace: UID 0 inside can map to UID 100000+ outside | File writes on host mounts land unprivileged; many escapes collapse to information-only |
| Rootless runtime: the runtime itself runs as the user | Even socket control is scoped to that user's containers, not host root |
| Creating a user namespace grants CAP_SYS_ADMIN inside that namespace | By design, not host SYS_ADMIN; but it widens kernel attack surface (CVE-2022-0185, CVE-2022-0492 pre-patch) |
| Some distributions disable unprivileged userns creation (sysctl, AppArmor userns restrictions in Ubuntu 23.10+) | Kernel-via-userns paths may be dead even on an old kernel; test the sysctl |
| PID namespace sharing removes process isolation but not filesystem isolation | hostPID alone leaks metadata; hostPID plus SYS_PTRACE or privileged is the dangerous combination |
| Network namespace sharing removes the abstract-socket boundary | CVE-2020-15257 class bugs become reachable only in this configuration |
| Time and cgroup namespaces are rarely the escape vector | Record for completeness; do not inflate into a finding |
| Nested containers (Docker-in-Docker, privileged sidecars) | Inner boundary is usually privileged by design; grade the outer workload |


### Detection — syscall and behaviour signals

| Signal | Source | Escape paths it catches | Tuning note |
|---|---|---|---|
| mount, umount2 syscalls from a container | Falco / eBPF sensor | SYS_ADMIN mounts, release_agent setup, host fs mounts | Storage sidecars mount too; allowlist by image and target |
| unshare, setns, clone with NEWNS/NEWUSER flags | Falco, auditd | Namespace creation/entry, userns kernel paths, nsenter | Name-based rules are bypassable by renamed binaries; match syscall and flags |
| Write to a path containing release_agent or notify_on_release | Falco stable rule | cgroup v1 escapes incl. CVE-2022-0492 attempts | Path differs on hybrid hierarchies; test the rule fires |
| Open/connect to a runtime socket from an app container | Falco, LSM audit | Socket control paths | Build/monitoring sidecars may legitimately connect; scope by workload |
| ptrace attach to a process outside the container pid view | Falco, yama logs | SYS_PTRACE + hostPID abuse | Debuggers in dev images create noise; production should have none |
| Write to /proc/sysrq-trigger, /proc/kcore access, core_pattern write | Falco, AppArmor denials | Procfs escapes, Nov 2025 runc family post-exploitation | Any occurrence from an app container is high confidence |
| finit_module / init_module / delete_module attempts | Seccomp audit, Falco | SYS_MODULE abuse | Should be zero for application workloads |
| bpf syscall from an unprivileged container | Falco, seccomp audit | eBPF loading paths | Observability agents are the main legitimate exception |
| keyctl / add_key attempts | Seccomp audit | Keyring secret theft named in ATT&CK T1611 | Blocked by current Docker default seccomp; attempt still signals intent |
| New privileged container or pod created | Kubernetes audit log, runtime events | Socket and service-account chains (T1610) | Alert on creation, not only runtime behaviour |
| Container process executing nsenter targeting PID 1 | Falco | hostPID + nsenter host entry | Also a legitimate node-tool pattern — scope by namespace |
| Unexpected egress to link-local metadata address | Network policy logs, CNI telemetry | Metadata identity theft | Deny-and-log beats allow-and-log |

Detection validation method: run each proof in the lab, record which rows
produced an event, with sensor and rule name, and which produced nothing.
A proof with no event is a detection finding with the same weight as the
escape finding. Falco by default loads its stable rules; incubating and
sandbox rules must be enabled deliberately, so record which rule sets were
active during validation.

### Hardening verification — seccomp, AppArmor, rootless, runtime selection

| Control | Verification (not just presence) | Pass evidence |
|---|---|---|
| Seccomp RuntimeDefault | Seccomp field = 2 (filter); attempt a blocked syscall in lab (for example keyctl) and observe denial | Status field plus denied-syscall log |
| Custom seccomp profile | Diff against RuntimeDefault; confirm mount, unshare, bpf, module syscalls handled as intended | Profile file plus lab denial tests |
| AppArmor profile enforced | Profile name in process attr, not unconfined; denied mount in lab produces DENIED log | Attr value plus denial log |
| SELinux enforcing with container labels | getenforce, process label is a container type | Label output; SELinux container_t limited some CVE-2019-5736 impact |
| Drop ALL capabilities | CapEff decodes to empty/minimal set; bounding set matches | Decoded CapEff |
| No-new-privileges | NoNewPrivs = 1 in process status | Status field; setuid test does not gain privilege in lab |
| Read-only root filesystem | Mount table shows / as ro; write attempt fails | Mount output plus failure mode |
| Rootless or userns remapping | Uid mapping is not identity; runtime shows rootless mode | Mapping file contents |
| Runtime selection for untrusted tenants | gVisor (runsc), Kata, or microVM class for untrusted namespaces; kernel paths re-tested and failing | RuntimeClass in spec plus negative results |
| Runtime patch level | Runtime version compared against CVE case-study fix versions | Version inventory with fix comparison |
| PSS Restricted enforced (not audit/warn) | Namespace labels show enforce=restricted; privileged test pod denied | Denial message quoting violated checks |
| Image provenance | Digest pinning and signature verification at admission; unsigned test image denied in lab | Admission denial for unsigned image |

Runtime selection verdict (comparative): for trusted first-party workloads,
a well-patched runc with Restricted PSS, seccomp, and LSM profiles is a
defensible baseline and keeps operational cost low. For multi-tenant or
untrusted code (CI runners, customer code, agent sandboxes), the same
baseline leaves the entire shared-kernel and runtime CVE history in scope,
so a syscall-interposing runtime (gVisor) or a hardware-virtualised runtime
(Kata, microVM) is the stronger choice — the kernel case studies above
mostly become inapplicable rather than merely patched. The cost is
performance and compatibility testing, which must be measured per workload.

### Chaining escapes — how single findings compose

| Chain | Steps | Why it matters for grading |
|---|---|---|
| Token to privileged pod to host | Automounted token with pod-create, deploy privileged pod, use any configuration path | Most common real Kubernetes chain; grade the chain |
| hostNetwork to shim to host | hostNetwork pod as UID 0, shim abstract socket (pre-patch), new host process | Network flag becomes code execution on old runtimes |
| Metadata to cloud to cluster | Container reaches IMDS, node role broad, cloud credentials list cluster access | Container finding becomes cloud finding; record each hop |
| Log mount to token to API | Read-only /var/log mount leaks token in logs, token calls API | Read-only does not mean safe; content decides |
| Image to admission to node | Unsigned mutable image admitted, entrypoint uses mounted tool or socket | Escape planted at build time; admission is failed control |
| Host write to scheduled execution (lab description only) | Host file write via hostPath can plant scheduled execution | Named so defenders hunt for it; testers use a canary file only |

### Adversary grounding

Real-world use below is drawn only from public vendor and MITRE ATT&CK
reporting. It describes what defenders and testers must expect; it is not a
claim that every technique in this file has been used in the wild.

| Actor / malware (public reporting) | Documented container behaviour | ATT&CK mapping |
|---|---|---|
| TeamTNT (G0139; Adept Libra per Unit 42) | Scanned for exposed Docker APIs (2375/2376) and anonymous kubelets, deployed privileged containers with host mounts, harvested cloud and Kubernetes credentials, ran XMRig miners; used Weave Scope as a management backdoor per Intezer | T1610 Deploy Container, T1611 Escape to Host |
| Hildegard (S0601, TeamTNT per Unit 42, Jan 2021) | Entered via misconfigured kubelet allowing anonymous access, used kubelet run endpoint, scanned internal kubelets with masscan, used BOtB tooling for CVE-2019-5736, searched for SSH/Docker/Kubernetes credentials, queried instance metadata | T1611, T1068, T1613 per ATT&CK S0601 |
| Kinsing (S0599) | Spread via misconfigured open Docker daemon API ports and other exposed services, deployed miners, spread to other containers/hosts per Trend Micro and vendor reporting | T1610, T1496 Resource Hijacking |
| Doki (Intezer) | Delivered through exposed Docker APIs in TeamTNT-linked operations | Cited in ATT&CK T1610 procedure examples |
| Siloscape (Unit 42, 2021) | Documented by Unit 42 as primarily targeting Windows containers, escaping via a privileged Windows container to the Kubernetes node | Shows Windows boundary differs; Linux grading does not transfer |
| Generic cryptomining operations (Sysdig, Aqua, Unit 42 annual reporting) | Recurring pattern: exposed dashboard/kubelet/Docker API, privileged pod/container, miner, credential theft, lateral scan | T1610 and T1611 are pivotal; kernel exploits are the exception, misconfiguration is the rule |

Proven-in-the-wild versus lab-only: privileged containers, host mounts,
exposed runtime sockets, anonymous kubelets, and credential theft from
containers are proven in the wild at scale. The runc and kernel CVEs in the
case-study table are proven vulnerabilities with public tooling, and
CVE-2019-5736 is documented in malware use; most other kernel paths are
lab-proven and version-conditional, and must be reported as such. The
release_agent path is historically real and still lab-viable under its v1
conditions, but modern reporting does not show it as a common in-the-wild
primitive compared with simple privileged pods.


### Edge cases and false positives — grading discipline

| Observation | False-positive risk | Disambiguation check |
|---|---|---|
| CapEff full but Seccomp = 2 and userns remapped | Privileged label overstates host power | Decode bounding set, check uid mapping and LSM profile together |
| Socket file present in mount table but connect fails | Mounted in a different mount namespace or ACL filtered | Test only from the workload mount namespace; record failure mode |
| hostPath present but source is an emptyDir-like staging path on some platforms | Volume name alone misleads | Resolve the host source path from the node, not the pod spec name |
| Kernel version matches a CVE but config disables the vulnerable code path | Version-only correlation inflates severity | Check config and syscall filtering; label version-match-only |
| Privileged sidecar in a pod, app container unprivileged | Pod-level grading conflates containers | Grade per container; the shared namespaces and volumes decide cross-container reach |
| Runtime reports gVisor/Kata but RuntimeClass is not actually applied | Label in a chart is not enforcement | Read the pod's runtimeClassName and node runtime from the API |
| Windows container with hostProcess: true | Linux tables do not apply | hostProcess containers are host-privileged by design on Windows; grade under Windows rules |
| Image runs as root but drops caps and has no mounts | Root alone is not an escape | Root matters combined with a boundary weakness; record the combination |

### Runtime differences that change every result

| Runtime / stack | Socket and control surface | Default posture notes to verify |
|---|---|---|
| Docker Engine + runc | /var/run/docker.sock, dockerd as root | Default seccomp and AppArmor docker-default in current versions; verify, older installs differ |
| containerd + runc (Kubernetes default in most distributions) | containerd.sock, CRI socket, shim per container | Shim abstract socket history is CVE-2020-15257; private cgroup namespace is a modern default |
| CRI-O + runc/crun | crio.sock | crun is a C implementation of the OCI spec; CVE correlation must name the actual low-level runtime |
| Podman rootless | User-scoped socket | Socket control is user-scoped, not host root; grading must reflect that |
| gVisor (runsc) | Sentry intercepts syscalls in userspace | Kernel CVE table largely inapplicable; focus on config, API and Sentry version |
| Kata Containers | Lightweight VM per pod | Host kernel shared surface removed; hypervisor and agent surfaces replace it |
| Docker Desktop / kind / minikube | VM boundary under the cluster | Escape reaches the VM first; host reach is a second step and must not be conflated |

### Proof hygiene — minimum evidence per escape claim

| Evidence item | Why it is required |
|---|---|
| As-deployed spec plus effective state (caps, seccomp, mounts, mappings) | Shows requested and actual state agree, or names the drift |
| Runtime, kernel, and orchestrator versions with fix-version comparison | Lets a reader judge CVE applicability without trusting the tester |
| Canary definition: who planted it, where, and its marker type | Proves host reach without exposing real data |
| Negative control result for the hardened variant, where available | Shows the named control breaks the chain |
| Detection record: event found (sensor, rule, timestamp) or explicit no-event | Converts the exercise into detection value |
| Cleanup verification from the host side | In-container checks cannot see host artefacts |


### Syscall surface — the short list that decides most kernel paths

| Syscall / family | Escape relevance | RuntimeDefault posture (verify in force) |
|---|---|---|
| mount / umount2 / pivot_root | Host and cgroup mounts, release_agent setup | Allowed only with caps in Docker default; blocked or gated in stricter profiles — the capability check is the real gate |
| unshare / clone (namespace flags) | New user/mount/cgroup namespaces for kernel and cgroup paths | Profile and LSM decide; Ubuntu AppArmor userns restrictions add a second gate |
| setns | Enter host namespaces when a host ns fd is reachable | Rarely needed by apps; any use is a detection signal |
| ptrace | Host process inspection/injection with hostPID | Gated by caps and yama; Falco-visible |
| init_module / finit_module / delete_module | Kernel code loading with SYS_MODULE | Blocked in default profiles |
| bpf | eBPF load; verifier surface | Gated in default profiles and by unprivileged-BPF sysctl |
| keyctl / add_key / request_key | Keyring access named in ATT&CK T1611 | Blocked in current Docker default profile |
| io_uring_setup and related | Alternate syscall channel | Profile coverage varies by version; record explicitly |
| open_by_handle_at / name_to_handle_at | Filesystem handle tricks across mounts | CAP_DAC_READ_SEARCH gated |
| kexec_load | Boot a new kernel with SYS_BOOT | Blocked in default profiles |
| swapon / swapoff, quotactl, acct | Host resource administration with SYS_ADMIN | Rarely legitimate in containers |
| perf_event_open | Host perf tracing with PERFMON/BPF caps | Gated by caps and perf_event_paranoid on the host |

Reading the table correctly: a syscall being reachable does not make an
escape. The chain is always syscall reach plus the capability or namespace
condition that makes the kernel honour the request plus a host-visible
target. Findings must name all three links; a missing link is a
precondition, not a proof.

### Lab build notes — reproducing the catalogue safely

| Lab element | Minimum standard |
|---|---|
| Node | Single disposable VM or drained node, snapshotted before proofs |
| Workloads | One test workload per precondition, changed by one variable at a time |
| Canaries | Host file, host process, and metadata canaries planted by the owner, logged in the scope record |
| Sensors | Falco (stable rules noted) plus host audit logging enabled before the first proof |
| Version matrix | At least one current patched runtime and, where CVE reproduction is in scope, one deliberately old runtime on its own node |
| Teardown | Snapshot restore or node rebuild after kernel-class proofs, verified against the starting-position card |


Additional note: when a lab cannot reproduce a precondition because the
platform already denies it at admission, that denial is itself the test
result for that row of the catalogue. Record the admission message verbatim,
the policy source (PSS label, webhook name, or runtime default), and the
workload spec that triggered it. Do not weaken the lab platform to force a
positive result and then report that result as if it described production.
The catalogue is a measurement instrument, not a score to maximise.

### Runtime extension points — OCI hooks, NRI, and device toolkits

The catalogue above treats the runtime as a fixed boundary. Modern stacks
deliberately open that boundary at container-creation time: OCI hooks run
host-side programs at lifecycle points, containerd and CRI-O expose the Node
Resource Interface (NRI) so plugins can adjust container specifications as
containers are created, and device toolkits (GPU, RDMA, FPGA) inject device
nodes, driver libraries, and hooks into workloads. Each extension point is
privileged host code acting on attacker-influenced input — the image, its
environment, its annotations — which makes it an escape surface distinct
from both configuration and kernel flaws.

| Extension point | How it can break isolation | What to verify |
|---|---|---|
| OCI hooks (prestart / createContainer / poststart) | A hook runs as a privileged host process while handling container-controlled paths, environment, or files; a hook that follows symlinks or loads libraries from the container filesystem executes attacker code on the host | Which hooks exist on the node, who installed them, what input each consumes, and whether hook binaries and libraries resolve only from host paths |
| NRI plugins | NRI's own security model treats plugins as part of the runtime: access to the NRI socket is effectively full access, including injecting OCI hooks and altering mounts, with no granular access control inside the protocol | Socket permissions and mount exposure, plugin inventory, and whether any workload can reach the socket path |
| CDI device injection | Container Device Interface specifications describe device nodes, mounts, and hooks to inject; a writable or attacker-influenced CDI spec directory turns device requests into arbitrary injection | Who can write CDI spec directories, which devices are advertised, and whether specs are generated from trusted state |
| GPU toolkit hooks (NVIDIAScape class) | CVE-2025-23266: the NVIDIA Container Toolkit's `enable-cuda-compat` OCI createContainer hook inherited container environment, letting a crafted image load a malicious library into the privileged hook and gain host root; affected toolkit up to 1.17.7 (CDI mode only before 1.17.5), fixed in 1.17.8, disclosed by Wiz in July 2025 | Toolkit and GPU Operator versions against the fixed releases, CDI versus legacy mode, and whether untrusted images run on GPU nodes at all |
| Device plugins and resource drivers | A device plugin that allocates host devices on request, or a DRA driver that prepares host state, can hand a workload devices (or host paths) beyond its allocation | Allocation is checked against the pod's resource request, and prepared state is cleaned up and not shared across pods |
| Runtime handler / shim extensions | Custom handlers and shim options execute host binaries chosen by pod fields such as runtimeClassName or annotations | Which handlers exist, who may select them, and whether annotation-driven options reach host command lines |

Testing discipline for this family: the proof is version-and-configuration
analysis plus, in a lab, a benign marker — for example a test image whose
environment or files would be consumed by the hook, showing whether host-side
execution touches attacker-controlled content. Do not run public
hook-exploitation images on shared or production nodes; a crafted image that
escapes is indistinguishable from an attack to every sensor on the node.
Grade by reachability: a vulnerable toolkit version on a node that only runs
first-party signed images is a patching finding, while the same version
behind a multi-tenant image-submission path is an isolation failure.

Detection additions for extension points: alert on new or changed files in
hook, CDI, and NRI plugin directories; on runtime configuration changes that
add handlers; and on container creation that requests devices or runtime
classes outside the workload's normal profile. Creation-time telemetry is
the only place hook abuse is visible, because by the time the workload runs,
the host-side step has already finished.

### Additional kernel-adjacent controls — Landlock, idmapped mounts, seccomp notify

Three mechanisms increasingly appear in sandbox claims and must be verified
rather than credited from a feature list.

| Mechanism | What it actually restricts | Verification | Limit that changes grading |
|---|---|---|---|
| Landlock (stackable LSM, kernel 5.13+) | Lets an unprivileged process restrict its own filesystem access (and, in later ABI versions, TCP bind/connect and other rights); rules apply to the enforcing thread and its children | Confirm the workload actually enforces a ruleset (denied open of a canary path in the lab), and record the ABI version the kernel reports | It is self-restriction: a workload that never applies a ruleset gains nothing, already-open file descriptors are outside the rules, and it does not mediate syscalls, capabilities, or namespace creation by itself |
| Idmapped mounts | A mount whose ownership is remapped through a user namespace, so files appear with shifted UIDs inside the container | Compare ownership of the same host file inside and outside; confirm the mapping matches the intended host UID range | Mapping errors can make host files writable by the wrong identity; the mount is only as safe as the mapping chosen |
| Seccomp user notification | A supervisor process receives selected syscalls and decides their fate, used by some sandboxes to emulate or gate operations | Identify the supervisor, which syscalls notify, and what happens when the supervisor dies or times out | A supervisor that approves by default on error, or that can be raced between check and execution (TOCTOU on pointer arguments), converts the control into a bypass surface |

Verdict for sandbox claims: Landlock plus seccomp plus a user namespace is a
meaningfully stronger in-kernel sandbox than any one layer, because the
layers fail independently — but it remains a shared-kernel design, so the
kernel CVE table still applies. Credit it as defence in depth for
first-party workloads, not as a substitute for a syscall-interposing or
virtualised runtime where untrusted tenants are the threat model.



### Bound tokens and image-credential plumbing

Two credential mechanisms decide whether a contained workload stays
contained, and both are routinely misread from the pod spec alone.

Projected service-account tokens are bound, audience-scoped, and expiring:
the kubelet requests a token for a specific audience with a lifetime, bound
to the pod (and, where configured, the node), so the token stops working
when the pod is deleted instead of living as a permanent Secret. Legacy
Secret-based tokens have none of those properties. The tester records which
form each workload actually carries, the audience and expiry decoded from
the token (never the token value), and whether automounting is disabled for
workloads that never call the API. A token whose audience is the API server
but which is accepted by another in-cluster service shows that service is
not validating audience — the same failure shape as token passthrough in
agent stacks, graded here as an API-reach finding.

| Check | Pass evidence | Failure signal |
|---|---|---|
| Token form | Projected volume with audience and expirationSeconds in the spec, matching the mounted token's claims | A long-lived Secret token mounted where a bound token was claimed |
| Automount | `automountServiceAccountToken: false` on workloads with no API need, and no token file present | Token present in every pod by default, including batch and sidecar containers |
| Audience validation | Token rejected by a test service it was not minted for | Any in-cluster service accepts the API-server token as caller identity |
| Binding | Token rejected after the test pod is deleted and recreated | Token survives pod deletion; binding is not in force |
| RBAC scope | `auth can-i --list` for the service account shows only the workload's verbs and resources | Pod-create, secret-read, or exec rights that turn token theft into the token-to-privileged-pod chain |

Image-pull credentials are the mirror surface. Kubelet credential-provider
plugins are host executables the kubelet runs to obtain registry credentials,
configured in a host-side file; a plugin binary or configuration that a
workload can influence is host code execution at pull time, before any
container starts. Likewise, imagePullSecrets are readable by anyone who can
read Secrets in the namespace and are often shared far beyond the workload
that needs them. Verify plugin binaries and config are host-owned and not
writable from any workload mount, pull secrets are namespace-scoped and
rotated, and private-registry credentials cannot be used from outside the
cluster if they leak. Evidence is configuration and ownership listings from
the node, plus a lab pull with a deliberately wrong credential showing the
failure mode — never a real registry password in the report.

## Tooling

> [!TIP]
> Work from a terminal inside the test workload and, where the scope provides it, from the host. Prefer the runtime's own tooling and small, auditable utilities over opaque exploit bundles, and record versions in the evidence.

| Tool | Purpose | Typical use |
|---|---|---|
| capsh / capability inspection | Decode the effective capability set | Turn the CapEff bitmask into named capabilities |
| amicontained concepts | Container introspection checks | One-shot posture summary: namespaces, caps, mounts |
| Deepce concepts | Container privilege enumeration | Scripted checks for sockets, mounts, and privilege flags |
| kubectl | Kubernetes workload and RBAC review | Pod specs, service account permissions, policy objects |
| crictl / ctr / docker CLI | Runtime interaction where a socket is legitimately available | Listing workloads and images during socket-control proofs |
| kube-bench concepts | Node and cluster CIS configuration checks | Host-side runtime and kubelet configuration review |
| Trivy | Image vulnerability and configuration scanning | Known-vulnerable images and misconfiguration findings |
| Falco concepts | Runtime detection | Verifying that escape steps generate runtime alerts |
| nsenter (lab only) | Namespace entry for proof and cleanup | Entering a namespace on a disposable lab node to verify state |
| Standard shell utilities | Mount, namespace, and cgroup inspection | Reading /proc/self/status, mount tables, cgroup files |
| Cloud CLIs | Node identity resolution | Proving which cloud identity a stolen node credential yields |

Tooling discipline:

- Bring static, hash-verified binaries into restricted workloads; do not
  install packages from the network inside a production-adjacent container.
- Treat automated enumeration as a map, not a verdict: every script claim
  about privilege or escape must be confirmed with a direct read or call.
- Do not run exploit frameworks against shared nodes; kernel-class tooling
  belongs on disposable lab nodes named in the scope.
- Keep in-container tooling artefacts on the cleanup list from the moment
  they are introduced; a forgotten scanner binary in a workload is a
  finding about the tester, not the platform.
- Record the exact commands used for each proof so the platform team can
  repeat them after remediation without the tester's tooling present.

## Evidence & reporting

Build every result as an Evidence -> Finding -> Path chain:

- Evidence: the as-deployed configuration (pod spec, compose file, or run
  command), the in-container posture output (capabilities, mounts,
  namespaces), the proof command and its output, and timestamps tying the
  proof to the test window.
- Finding: the single isolation failure the evidence proves, stated as a
  condition: which workload, which configuration or kernel exposure, which
  boundary defeated, and what host reach resulted.
- Path: the ordered chain from workload start to impact: foothold in the
  container, weakness used, boundary crossed, host position reached, and
  the node or cluster capability that position unlocks.

Reporting rules:

| Element | Standard |
|---|---|
| Configuration citation | Quote the exact spec lines: privileged flag, capability adds, mount sources, namespace sharing |
| Effective-state proof | Show the runtime state (CapEff decoded, mount table, seccomp mode), not only the requested configuration |
| Host reach grading | State the ladder rung proven: information, files, processes, code execution, node credentials, cluster control |
| Canary discipline | Host-side proofs use planted canaries; reports never reproduce real host secrets or tenant data |
| Blast radius | Name the node, count co-tenant workloads by class, and state the shared-fate implication |
| Cleanup proof | Host-side verification that artefacts, workloads, and files created for proofs are gone |
| Detection note | Which runtime or audit events the proof generated, or an explicit "no event observed" statement |
| Negative results | Paths blocked by hardening are listed with the control and failure mode observed |

> [!WARNING]
> Redact real tokens, keys, and credentials from reports; a token's existence, type, and permissions are the evidence, never its value.

## Defence notes

| Weakness | Primary defences |
|---|---|
| Privileged workloads | Forbid privileged mode outside named system workloads; enforce restricted pod security standards at admission |
| Dangerous capabilities | Drop ALL by default, add back individually with justification; audit SYS_ADMIN, SYS_PTRACE, SYS_MODULE grants |
| Runtime socket mounts | Never mount runtime sockets into application workloads; use socket-free logging and metrics sidecars instead |
| Host mounts | Mount the narrowest sub-path, read-only, and never the host root; scan specs for hostPath and bind mounts in review |
| Namespace sharing | Keep hostNetwork, hostPID, and hostIPC off for application workloads; require exception approval |
| Kernel exposure | Patch host kernels promptly, prefer minimal host OS builds, consider gVisor, Kata, or microVM isolation for untrusted tenants |
| Service account abuse | Disable token automount where unused, scope RBAC per workload, use short-lived projected tokens with audience |
| Kubelet exposure | Authenticated, authorized kubelet access only; no anonymous access; network-restrict node ports |
| Metadata reach | Hop limit 1, workload identity instead of node identity, egress policy denying link-local addresses from pods |
| Weak detection | Runtime detection (Falco-class) alerting on namespace changes, socket access, and capability abuse; centralize node audit logs |
| Image pre-positioning | Signed images with admission verification, immutable tags, private registries with scoped pull credentials |

Defence validation is part of the test: when a control blocks a path, name
the control, the step it blocked, and the observed failure, so the report
distinguishes designed isolation from accidental failure.

## Common mistakes

- Claiming an escape from configuration alone, without demonstrating any
  host reach; a privileged flag is a lead until something on the host side
  is actually touched.
- Confusing container root with host root and overstating severity where a
  user namespace maps root to an unprivileged host UID.
- Testing only from a shell the platform gave you, when the real workload
  runs with a different user, capability set, or mount table.
- Running a public kernel exploit on a shared node and calling the outage
  a finding; the finding was the unpatched kernel, provable by version.
- Opening a neighbouring tenant's data to prove blast radius instead of
  planting canaries on the host before testing begins.
- Forgetting the orchestrator paths: testers chase kernel tricks while an
  automounted service account token could simply create a privileged pod.
- Leaving proof workloads, host files, or copied tokens behind, converting
  a test into the node's worst real exposure.
- Ignoring detection: never checking whether runtime monitoring saw the
  escape wastes the exercise's value for the defence team.
- Generalizing one node's result to a fleet with different kernels,
  runtimes, and policies; state the tested node's identity in every claim.
- Treating a refused socket connection as proof of safety without checking
  whether the socket is reachable from a different workload or namespace.
- Reporting Windows and Linux container results interchangeably; the
  boundaries, tooling, and failure modes are different technologies.
- Skipping cleanup verification from the host side, where in-container
  checks cannot see artefacts the proof left outside the mount namespace.

## Self-check

Every named technique in this file is real and sourceable; nothing is invented for length.

Before closing the engagement, confirm each item:

- [ ] Scope record completed before the first active step, including node
      identity, co-tenancy, permitted host reach, and kernel-testing rules.
- [ ] Every tested workload has a starting-position card with runtime,
      IDs, namespaces, and the as-deployed configuration.
- [ ] Isolation posture was read from effective state: capabilities,
      seccomp, user mapping, mounts, and namespace sharing.
- [ ] Each escape path attempted is recorded with its enabling
      configuration, proof action, and demonstrated host reach.
- [ ] Orchestrator paths were tested: service account token, kubelet,
      runtime endpoints, and metadata reach from inside the workload.
- [ ] Host reach is graded on the ladder, and blast radius states the
      node's co-tenancy without touching other tenants' real data.
- [ ] Kernel exposure was handled per scope: analysis only, or proof on a
      disposable lab node, never improvisation on a shared node.
- [ ] All proofs used planted canaries; no real host secrets or tenant
      data appear in evidence or the report.
- [ ] Every artefact was removed and cleanup was verified from the host
      side, not only from inside the container.
- [ ] Runtime and audit logs were checked for the proof actions, and
      detection gaps are reported as findings.
- [ ] Findings follow Evidence -> Finding -> Path, with exact
      configuration citations and reproducible commands.
- [ ] Working defences that blocked a path are credited with the step and
      control that stopped it.

## Sources & references

- MITRE ATT&CK: T1611 Escape to Host, T1610 Deploy Container, T1609 Container Administration Command, T1613 Container and Resource Discovery; group TeamTNT (G0139), malware Hildegard (S0601) and Kinsing (S0599).
- NVD entries and vendor advisories cross-checked for CVE-2019-5736, CVE-2020-15257, CVE-2021-30465, CVE-2022-0492, CVE-2022-0847, CVE-2022-0185, CVE-2024-21626, the BuildKit CVE-2024-23651/23652/23653 family, and the November 2025 runc advisories for CVE-2025-31133, CVE-2025-52565, CVE-2025-52881.
- Snyk Leaky Vessels disclosure (January 2024) for CVE-2024-21626 and the BuildKit issues; runc maintainer advisories.
- Sysdig and Palo Alto Networks Unit 42 analyses of CVE-2022-0492 and of Hildegard; Unit 42 reporting on TeamTNT and Siloscape; Intezer reporting on Doki and on TeamTNT use of Weave Scope; Trend Micro reporting on Kinsing via exposed Docker daemon APIs.
- Lin, Wu and Xing, DirtyCred: Escalating Privilege in Linux Kernel, ACM CCS 2022 (also Black Hat USA 2022), for the DirtyCred technique and its distinction from CVE-2022-0847.
- Kubernetes documentation: Pod Security Standards, seccomp, AppArmor, and service account token projection; Docker documentation for the default seccomp profile and bind mounts.
- HackTricks cloud and Kubernetes pages, used as a practitioner index and cross-checked against primary sources above.
- Falco documentation and default rules, including the stable rule for release_agent file container escapes.
- CDK and peirates project documentation, consulted only as behaviour references for what enumeration tooling checks; no text or code copied, and neither is a dependency of this methodology.


Verified entry points:

- [T1611 Escape to Host (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1611/)
- [T1610 Deploy Container (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1610/)
- [T1609 Container Administration Command (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1609/)
- [T1613 Container and Resource Discovery (MITRE ATT&CK)](https://attack.mitre.org/techniques/T1613/)
- [Pod Security Standards (Kubernetes)](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [Restrict a Container's Syscalls with seccomp (Kubernetes)](https://kubernetes.io/docs/tutorials/security/seccomp/)
- [Seccomp security profiles for Docker](https://docs.docker.com/engine/security/seccomp)
- [Rootless mode (Docker)](https://docs.docker.com/engine/security/rootless/)
- [Falco Rules documentation](https://falco.org/docs/rules/)
- [CVE-2024-21626 (NVD)](https://nvd.nist.gov/vuln/detail/CVE-2024-21626)

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

container-escape - context detection and escape payloads.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/container_escape.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py container-escape --help
```

Sinopsis: `usage: container_escape [-h] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py container-escape --timeout 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py container-escape --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--timeout TIMEOUT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
