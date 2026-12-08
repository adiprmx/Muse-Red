---
name: container-escape
description: Container escape and runtime misconfiguration testing for authorized assessments: breakout techniques, dangerous capabilities and mounts, and host compromise paths in owned lab and cluster environments.
---

# Container Escape

> Proof-of-concept methodology for testing container breakouts and runtime misconfigurations that let a workload reach the host, in environments you own or are authorized to assess.

## Overview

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

A finding is complete only when the starting workload configuration, the
specific weakness, the demonstrated host reach, and the cleanup are all
recorded. "Running as privileged" is a configuration observation; it becomes
a finding when the tester shows what that privilege reaches.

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

Record the following before any active step, in the engagement record:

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

## Tooling

Work from a terminal inside the test workload and, where the scope provides
it, from the host. Prefer the runtime's own tooling and small, auditable
utilities over opaque exploit bundles, and record versions in the evidence.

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

Redact real tokens, keys, and credentials from reports; a token's existence,
type, and permissions are the evidence, never its value.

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
