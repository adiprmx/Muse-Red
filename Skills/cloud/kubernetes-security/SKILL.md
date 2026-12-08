---
name: kubernetes-security
description: Authorized Kubernetes security testing covering cluster exploitation, RBAC abuse, pod escapes, and hardening validation on owned clusters.
---

# Kubernetes Security
Cluster exploitation, RBAC abuse, and pod escape testing for authorized assessments of clusters you own or are explicitly permitted to test.

## Overview
Kubernetes concentrates risk in a small number of powerful surfaces: the API server, etcd, kubelet, admission control, identity and access bindings, workload specifications, and the container runtime on each node. A single overly broad binding, a privileged pod, or an exposed dashboard can turn a low-privilege foothold inside one container into control of a namespace, a node, or the entire cluster.

This skill provides a complete, authorized-testing methodology for evaluating a cluster from three starting positions: an external tester with only network reachability, an authenticated user or service account with limited permissions, and a compromised or test pod already running inside the cluster. Each position has a different discovery path, a different set of safe checks, and a different escalation graph. Treating them as one generic scan misses most real findings.

The work is deliberately evidence-driven. Permission checks are read-only first. Escalation is demonstrated with the smallest possible proof: creating a harmless test pod, reading a canary secret created for the assessment, or listing a resource the identity should not reach. Destructive actions, persistence in production namespaces, and exfiltration of real secrets are never the proof. A canary, a test namespace, and a recorded command transcript prove the same path without harming workloads.

Coverage spans:
- API server, etcd, kubelet, dashboard, and cloud metadata exposure
- Authentication: service account tokens, OIDC, certificates, and cloud IAM integration
- Authorization: Role, ClusterRole, RoleBinding, and ClusterRoleBinding review
- Workload hardening: privileged containers, host namespaces, hostPath, capabilities, and resource limits
- Secrets handling, image supply chain, and admission control gaps
- Network policy, ingress exposure, and east-west movement between pods
- Node compromise paths from a pod, and cluster compromise paths from a node
- Logging, audit, and detection gaps that let the above paths run silently

The goal is not a list of misconfigurations. The goal is a verified attack path, stated as Evidence -> Finding -> Path, with the exact permission or setting that enables each step and the smallest fix that breaks the chain.

## When to use
Use this skill when:
- You own a cluster, or hold written permission to test it, and need a security assessment before production use.
- A penetration test scope explicitly includes a Kubernetes platform, a namespace, or containerized workloads.
- You need to validate whether a suspected RBAC grant, pod security setting, or network policy actually allows escalation.
- An incident review asks how an attacker inside a pod could have moved, and you need to reproduce the path safely in a lab or staging clone.
- A platform team wants a pre-release gate: image, manifest, RBAC, and admission checks on a new workload.
- A cloud review finds the cluster is the pivot point, for example a pod that can reach the cloud metadata service or assume a node IAM role.
- You are benchmarking a cluster against CIS Kubernetes Benchmark controls and need exploitation context for each failure, not just a pass or fail flag.
- A red team exercise, on an authorized range or dedicated test cluster, includes container escape or cluster takeover as an objective.

Do not use this skill when:
- The cluster belongs to a third party and you have no written authorization naming it.
- The task is ordinary application testing of a web service that merely happens to run in Kubernetes, with no platform scope.
- The task is day-to-day cluster administration, capacity planning, or troubleshooting unrelated to security.
- The environment is a shared managed control plane where the provider forbids testing of control plane components. In that case limit work to the customer-controlled surfaces the provider allows and record that boundary.

## Authorization & scope
Record target, scope, and permission BEFORE any active step. No enumeration, probing, or token use begins until this section is completed in the engagement notes.

Record all of the following:
- Cluster identifier: name, provider or self-managed, region, and API server address as provided by the owner.
- Environment: production, staging, lab, or dedicated test cluster. State which one it is in every report.
- Namespaces in scope and namespaces explicitly out of scope.
- Identities provided: kubeconfig, service account, cloud account, or unauthenticated-only testing. Record who issued each identity.
- Permission source: engagement letter, ticket, or written owner approval, with date and approver name or role.
- Allowed actions: read-only review, active enumeration, test pod creation, canary secret creation, controlled escape demonstration in a lab namespace, load or stress actions if any.
- Forbidden actions: deleting or modifying production workloads, reading real production secrets beyond an agreed canary, persistence, denial of service, crypto mining, and egress to systems outside scope.
- Time window and emergency contact who can halt testing and revoke credentials.
- Data handling: where transcripts, manifests, and screenshots are stored, who may see them, and when test artifacts are deleted.
- Cloud linkage: whether the underlying cloud account, node instances, and metadata services are in scope or cluster-only.

Scope rules:
1. Test only the named cluster and namespaces. A kubeconfig that can reach other clusters does not put them in scope.
2. Prefer a staging or lab clone for any escape demonstration. In production, prove the precondition, for example the binding or the privileged setting, and stop before executing the escape.
3. Use canary secrets and test pods you create. Do not copy, decode, or store real application secrets as proof.
4. If a check reveals access well beyond the stated scope, for example cluster-admin from a supposedly read-only token, stop, preserve the single command output as evidence, and notify the contact before continuing.
5. Revoke or delete test identities, pods, and bindings at the end of the engagement and record that cleanup.

## Workflow
### Phase 1 - Intake and safety setup
1. Complete the Authorization & scope record above and confirm the test window.
2. Create a dedicated test namespace and a canary secret and canary ConfigMap inside it.
3. Confirm audit logging is enabled if the owner wants detection validated, and note the log destination.
4. Snapshot the current state you are allowed to read: namespaces, nodes, and your own permissions.
5. Agree on naming for test artifacts so the owner can identify and remove them instantly.

### Phase 2 - External and unauthenticated discovery
1. From the authorized test position only, check reachability of the API server, dashboard, kubelet ports, and etcd ports as listed in scope.
2. Record which endpoints answer without authentication and what they return. An anonymous health or version response is a note; anonymous listing of pods or secrets is a finding.
3. Check for exposed dashboards and metrics endpoints that disclose pod, namespace, or node inventories.
4. Review ingress and LoadBalancer services for administrative interfaces exposed outside the cluster.
5. Do not brute force credentials or tokens. Unauthenticated testing means testing what is reachable with no identity, not guessing identities.

### Phase 3 - Identity and permission mapping
1. Identify the current identity with the API server and record it verbatim.
2. Enumerate what that identity can do, verb by verb and resource by resource, starting with self-review queries.
3. List roles and bindings in scope namespaces and, if permitted, cluster-wide bindings.
4. Map service accounts per namespace, their automounted tokens, and their bindings.
5. Build an escalation graph: each identity, what it can create, impersonate, escalate, or bind, and what that unlocks next.

### Phase 4 - Workload and manifest review
1. List pods and workloads in scope and record images, service accounts, security contexts, and volumes.
2. Flag privileged containers, host network, host PID, host IPC, hostPath mounts, dangerous capabilities, and root execution.
3. Review resource requests, limits, and whether a noisy or runaway test pod could starve neighbours. Testing must not create that condition in production.
4. Inspect manifests and Helm values supplied for review for the same settings before deployment.
5. Check image provenance: registry, tag mutability, digest pinning, and vulnerability scan results provided by the owner.

### Phase 5 - Secrets and configuration review
1. Confirm whether secrets are mounted, passed as environment variables, or fetched from an external store.
2. Test only the canary secret for read access by identities that should not have it.
3. Check whether service account tokens are automounted into pods that do not call the API server.
4. Review etcd encryption at rest configuration as reported by the owner or visible in control plane configuration in scope.
5. Look for secrets committed in ConfigMaps, manifests, container arguments, and image layers supplied for review.

### Phase 6 - Controlled escalation proofs
1. For each suspected path, write the predicted chain first: starting identity, enabling permission or setting, target resource, resulting identity or access.
2. Execute the smallest proof: create a test pod with a harmless command, read the canary, or list the protected resource once.
3. Capture the exact command, timestamp, identity, and output for each step.
4. Stop at proof. Do not chain into production data, cloud accounts, or other clusters unless that chain is explicitly in scope and uses canaries at each hop.
5. Remove each test artifact immediately after its proof is recorded, or batch cleanup at a checkpoint the owner agrees to.

### Phase 7 - Node and escape surface validation
1. In a lab or staging cluster, validate escape preconditions: privileged mode, hostPath to sensitive locations, writable runtime sockets, excessive capabilities, and kernel exposure.
2. Demonstrate escape only in that isolated environment, to a canary file or a harmless marker on the test node.
3. In production, report the precondition with manifest evidence and rate it by exploitability, without executing the escape.
4. From a test node position, if in scope, check what cluster credentials the node holds and what a node compromise would yield.
5. Record kernel, runtime, and Kubernetes versions for known-issue correlation using owner-provided version data.

### Phase 8 - Network movement review
1. Map services, endpoints, and network policies per namespace in scope.
2. From a test pod, check reachability to the API server, kubelet, metadata service if in scope, other namespaces, and the internet, using single harmless connection checks.
3. Compare observed reachability with the intended policy. A missing policy that allows all traffic is a finding when sensitive services are reachable.
4. Test policy enforcement with a second test pod in another test namespace, not by probing production pods.
5. Record DNS behaviour: whether a pod can resolve and reach services it has no business need for.

### Phase 9 - Admission, supply chain, and logging review
1. List admission webhooks and Pod Security Standards levels per namespace as visible in scope.
2. Submit a deliberately non-compliant test manifest to a test namespace and record whether admission denies it.
3. Review image pull policy, allowed registries, and signature or provenance verification if configured.
4. Confirm your test actions appear in audit logs with identity, verb, resource, and result.
5. Note blind spots: actions that succeeded but produced no log record the owner can find.

### Phase 10 - Reporting and cleanup
1. Convert every proof into Evidence -> Finding -> Path entries.
2. Delete test pods, namespaces created for testing, canary objects if the owner wants them removed, and test bindings.
3. Revoke or hand back test credentials and confirm they no longer authenticate.
4. Walk the owner through the highest-risk path end to end and the smallest fix that breaks it.
5. Re-test fixed items in the agreed window and update each finding status.

## Techniques
The tables below are the core reference. Variants are ordered by how often they decide a real engagement.

### API server and control plane exposure
| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Anonymous API access | Anonymous auth enabled with bindings for system:unauthenticated | Unauthenticated request lists or reads resources | Some managed clusters return version info only; that alone is not a finding |
| Exposed dashboard | Dashboard service exposed via ingress or LoadBalancer without strong auth | Login page or token-less overview reachable externally | Dashboard with OIDC still leaks inventory if guest view is enabled |
| etcd unauthenticated | etcd client port reachable without TLS client certificates | Key listing returns cluster data including secrets | Managed control planes hide etcd; do not probe provider-owned etcd out of scope |
| Kubelet read-only port | Legacy read-only port enabled on nodes | Pod and container inventory readable without auth | Port may answer on node IP only; test from the in-scope pod position too |
| Kubelet authenticated abuse | Stolen or pod-mounted credentials accepted by kubelet | Pod logs or exec-equivalent access via kubelet endpoints | Kubelet auth modes differ; record the mode before rating severity |
| Metrics and health leakage | Metrics endpoints exposed without auth | Full pod, node, and label inventory aids targeting | Treat as reconnaissance aid, not direct compromise |
| Aggregated API abuse | Aggregated layer proxies with excessive trust | Requests forwarded with cluster-level identity | Rare; verify the effective identity, not the front identity |

### RBAC abuse paths
| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| create pods | Identity can create pods in a namespace | Test pod runs with a chosen service account | Creating a pod with a more powerful service account is the escalation, not pod creation alone |
| create pods/exec | Exec into running pods allowed | Interactive access inside a production container | Even without exec, log access may expose secrets; check both verbs |
| get/list secrets | Secret read in namespace granted broadly | Canary secret value returned to test identity | Read on one namespace plus pod creation in another often chains |
| impersonate | impersonate verb on users, groups, or service accounts | API accepts requests as the target identity | Impersonating a service account in a powerful namespace equals its full rights |
| escalate | escalate verb on roles or clusterroles | Modified role grants permissions the caller lacked | escalate plus bind together is effectively cluster-admin |
| bind | bind verb on roles or clusterroles | Caller binds a powerful existing role to itself | A harmless-looking existing ClusterRole becomes the payload |
| create rolebindings | Binding creation allowed in namespace | Test binding grants test identity a stronger role | Namespace-scoped creation cannot bind cluster roles beyond namespace effect; verify actual gain |
| serviceaccounts/token | Token creation for other service accounts | API returns a token for a target service account | Short-lived tokens still prove the path; record expiry |
| nodes/proxy | Access to node proxy subresource | Kubelet-equivalent reach through the API server | Often granted for debugging and forgotten |
| Wildcard verbs/resources | * in verbs, resources, or apiGroups | Permission check succeeds for unrelated resources | Wildcard on a single low-risk resource differs from wildcard everywhere; read the full rule |
| Group binding surprise | Binding to a large IdP group or system:authenticated | Many human users silently hold the grant | Test with the group identity the owner provides, not by enumerating staff |
| Aggregated ClusterRole | Label-based aggregation adds rules automatically | New role rules appear in an existing powerful role | Review aggregation labels when a role seems to grow on its own |

### Pod escape and node compromise preconditions
| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Privileged container | securityContext privileged true | Test container sees host devices and full capabilities | In production report the manifest; demonstrate only in lab |
| hostPath to host root | Host filesystem mounted read-write | Test pod can write a canary file visible on the test node | Read-only hostPath to sensitive paths still exposes credentials and configs |
| hostPath to runtime socket | Container runtime socket mounted | Runtime commands list or start host-level containers in lab | Socket path varies by runtime; identify runtime first |
| hostNetwork | Pod shares node network namespace | Test pod reaches node-only services and metadata at node identity | Also bypasses many network policy assumptions |
| hostPID / hostIPC | Host process or IPC namespace shared | Test pod lists host processes or signals test marker process | hostPID plus privileged is near-total node control |
| SYS_ADMIN capability | CAP_SYS_ADMIN added | Mount operations succeed inside test container in lab | Combined with other caps the risk compounds; list all caps together |
| SYS_PTRACE capability | Ptrace of host processes possible with hostPID | Test marker process is inspectable | Alone without hostPID the impact is container-local |
| Writable cgroup or release_agent pattern | Legacy cgroup v1 layout with privileged access | Lab proof writes the canary outside the container | Modern cgroup v2 and hardened runtimes change viability; record versions |
| Kernel exploit surface | Outdated node kernel with known local issues | Version correlation only; no exploit in production | Never run kernel exploits on shared production nodes |
| Unsafe sysctls | Dangerous sysctls allowed by namespace policy | Pod spec accepts the sysctl | Check Pod Security Standards level actually enforced |
| Service account token theft | Token automounted and readable in pod | Token file present and valid for API calls from test pod | Projected short-lived tokens reduce but do not remove in-pod abuse |

### Secrets, tokens, and cloud pivot
| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Automounted token by default | Default service account token in every pod | Any compromised app can call the API server | Fix is per-workload opt-out plus least-privilege default account |
| Long-lived token secret | Legacy secret-based token never expires | Token works months after pod deletion | Inventory these explicitly; rotation is part of remediation |
| Secret via environment variable | Secrets injected as env vars | Visible in pod spec, process environment, and crash dumps | Prefer mounted files or external secret stores with short leases |
| Metadata service reachability | Pod can reach cloud instance metadata without hop limits or token enforcement | Metadata endpoint returns node identity material to test pod | Use only the agreed canary or identity name check; do not harvest cloud credentials in production |
| Node IAM overreach | Node role can access storage, queues, or other accounts | Owner-provided policy shows the grant; pod path makes it reachable | Rate the chain, not just the cloud policy in isolation |
| etcd secret exposure | Secrets stored unencrypted in etcd | Owner configuration shows no encryption provider | Managed offerings differ; record provider documentation the owner supplies |
| Image layer secrets | Keys baked into images | Scanner or layer review finds the material in supplied images | Rotate the secret; deleting the layer in a new build does not revoke it |

### Network and admission gaps
| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| No network policy | Default allow between all pods | Test pod reaches test service in another namespace | Some CNIs apply policy only when objects exist; an empty policy set means allow-all on most |
| Policy selects nothing | Policy exists but podSelector matches no pods | Traffic still flows despite a policy object being present | Count policies is not a metric; test traffic is |
| Ingress exposes admin UI | Ingress routes to dashboard, registry, or CI inside cluster | Admin UI reachable from outside with weak or no auth | IP allowlists that include broad ranges weaken the control |
| Admission allows privileged | No Pod Security enforcement or permissive level | Non-compliant test manifest is accepted in test namespace | Audit mode logs but does not deny; record the mode |
| Webhook fail-open | Validating webhook failurePolicy set to Ignore | Killing or timing out the webhook in lab lets bad manifests in | Test only in lab; in production report configuration |
| Mutable image tags | latest or mutable tags with Always pull | Deployed image differs from reviewed image | Digest pinning plus admission verification closes the gap |
| Unrestricted egress | Pods can reach the internet freely | Test pod resolves and connects to an owner-approved external canary | Egress is also the exfiltration path; pair with DNS logging review |

### Enumeration commands used for evidence
| Goal | Read-only style check | What proves it | Caution |
|---|---|---|---|
| Current identity | Authentication self-review via kubectl | Server-returned user and groups | Record the exact kubeconfig context used |
| Own permissions | Self subject access review per verb and resource | Allowed true for a sensitive verb | A single allowed check is a lead; combine with a canary proof |
| Namespace inventory | List namespaces, pods, services, service accounts | Inventory attached to report appendix | Stay inside scoped namespaces for detail |
| Binding review | Get roles, clusterroles, and bindings as YAML | The rule text itself is the evidence | Quote rules verbatim in findings |
| Pod hardening review | Get pod spec with securityContext and volumes | Manifest fields show the precondition | Do not exec into production pods to confirm |
| Policy test | Two test pods, one harmless connection attempt | Success or denial matches intended policy | Use test namespaces only |
| Admission test | Apply non-compliant manifest to test namespace | Denied message or accepted object | Delete the object immediately if accepted |

### Audit, logging, and persistence surfaces
| Variant | Condition | Signal | Edge case |
|---|---|---|---|
| Audit log disabled or minimal | Policy records metadata only or nothing for sensitive resources | Test binding creation leaves no searchable record | Metadata-only logging hides request bodies by design; check resource and verb coverage instead |
| Exec without alerting | pods/exec permitted and unmonitored | Test exec session in a test pod produces no alert | Logging without alerting still aids forensics; rate detection and forensics separately |
| CronJob persistence surface | Workload creation allowed in a namespace | Test CronJob in test namespace runs on schedule | Legitimate batch work uses the same surface; the finding is excessive grant, not CronJobs themselves |
| DaemonSet reach | DaemonSet creation allowed beyond platform team | Test DaemonSet spec would place a pod on every node | Namespace-scoped testers normally cannot create DaemonSets in system namespaces; verify where the grant applies |
| Mutating webhook as foothold | Webhook configuration writable by non-platform identity | Test identity can read or modify webhook configuration in scope | Webhook TLS and failure policy decide how usable the foothold is |
| Static pod directory | Node static pod path writable via hostPath in lab | Marker manifest placed in lab appears as a node-managed pod | Managed nodes restrict this path; lab-only proof |
| Image pull secret sprawl | One pull secret shared across namespaces | Test identity reading it gains registry access beyond its namespace | Registry scoping may limit the gain; record the registry-side scope |
| Resource quota absence | No quota or limit range in tenant namespaces | Test pods can request unbounded resources in test namespace | This is an availability risk, proven by spec acceptance, never by actually exhausting the cluster |

### Version and component risk correlation
| Component | What to record | Why it matters | Caution |
|---|---|---|---|
| API server | Full version and build | Known authorization and admission issues are version-specific | Do not test version exploits on a production control plane |
| kubelet | Version per node pool | Kubelet authorization and exec handling vary by version | Node pools often skew; record per pool, not per cluster |
| Container runtime | Runtime name and version | Escape preconditions depend on runtime behaviour | Identify the runtime before rating any socket or cgroup path |
| CNI plugin | Plugin name and version | Decides whether network policy is enforced at all | Some plugins ignore policy objects silently |
| Ingress controller | Controller and version | Admin exposure and request handling findings attach here | Distinguish controller flaws from application routing choices |
| Operating system | Node image and kernel version | Kernel surface decides local escalation viability | Correlation only in production; no local exploit execution |

### Starting-position playbooks
| Starting position | First three checks | Typical first gain | Typical dead end |
|---|---|---|---|
| No credentials, network only | Anonymous API, dashboard, kubelet and ingress exposure | Inventory or an exposed admin surface | Fully private API with authenticated ingress only |
| Low-privilege human user | Self permission review, group bindings, namespace list | One over-scoped namespace | Correctly scoped roles with no create or bind verbs |
| Single pod foothold | Token presence, metadata reachability, network reachability | API access as the pod service account | No automounted token, default-deny network, metadata blocked |
| Namespace admin | Cross-namespace bindings, service account inventory, quota | A more powerful service account in the same namespace | Hard tenant isolation with separate clusters per tenant |
| Node access in lab | Cluster credentials on node, kubelet config, static pods | Cluster-level credential material | Managed nodes with short-lived, node-scoped credentials only |

## Tooling
Use tools the owner approves, from your own test workstation or jump host. Concepts matter more than any single binary; record tool name and version for every result you cite.

Terminal and API access:
- A POSIX shell with a transcript log for every session. The transcript is primary evidence.
- kubectl for API interaction: identity checks, permission self-review, resource listing, manifest retrieval, and test object lifecycle.
- A kubeconfig per identity, kept separate, so results are never attributed to the wrong identity. Never merge test and admin contexts during a proof.
- curl or an equivalent HTTP client for unauthenticated endpoint checks against addresses in scope.
- jq or an equivalent JSON processor for reducing API output to the fields a finding cites.

Static and configuration review:
- kube-bench concepts: CIS benchmark checks for control plane, node, and policy configuration, run only where the owner permits host-level access.
- kubeaudit-style checks: automated review of pod specs for privileged mode, capabilities, and namespace sharing.
- Manifest linters and policy engines in check-only mode against supplied manifests and Helm charts.
- Trivy-style image scanning concepts: operating system and library vulnerabilities, misconfiguration, and secret detection in images supplied for review.
- Cloud CLI in read-only mode, when cloud linkage is in scope, to read the node role policy and network configuration the owner authorizes.

Runtime and proof tooling:
- A harmless test workload image, agreed with the owner, that can print identity, list mounts, and make a single network connection check. No offensive payloads are baked into shared registries.
- Frida and Objection are not Kubernetes tools; do not confuse mobile instrumentation with cluster work. The cluster equivalents are kubectl debug concepts and ephemeral containers, used only where policy and scope allow.
- MobSF is a mobile platform and has no role here; cluster evidence comes from API output, manifests, logs, and scanner reports.
- Packet capture concepts on test nodes or test pods only, when a network finding needs traffic-level proof and the owner approves capture.

Detection and logging:
- The cluster audit log viewer or SIEM the owner uses, to confirm each test action is recorded.
- Metrics and alerting dashboards the owner provides, to check whether escalation proofs triggered any alert.
- Version inventory tooling: server version, node version, runtime version, collected once and attached to the report.

Handling rules:
- Install nothing inside production pods or on production nodes.
- Keep scanner and benchmark output; a summary without the underlying output is not evidence.
- Prefer built-in kubectl checks before third-party scanners. The API server response is harder to dispute than a scanner opinion.

## Evidence & reporting
Structure every result as Evidence -> Finding -> Path.

Evidence:
- The exact command or request, the identity used, the timestamp with timezone, and the unedited relevant output.
- Manifest excerpts quoted verbatim for the fields a finding depends on: securityContext, volumes, serviceAccountName, RBAC rules.
- Screenshots only as a supplement for dashboards or consoles; the API output remains primary.

Finding:
- One sentence naming the weakness, the affected namespace, workload, or binding, and the security property it breaks.
- Severity justified by the demonstrated gain: namespace read, namespace admin, node compromise, or cluster compromise. Do not inflate a precondition into a proven compromise.
- The control that should have prevented it: RBAC design, Pod Security Standards, admission policy, network policy, or token configuration.

Path:
- Numbered steps from the starting position to the demonstrated result, each step tied to its evidence item.
- Mark clearly where the chain was proven and where it is inferred from configuration. Inferred steps are labelled as such.
- Name the smallest change that breaks the chain, and any defence-in-depth change that limits it if the first fix fails.

Report contents:
1. Scope and authorization summary, including identities and namespaces tested.
2. Executive summary with the highest-risk complete path first.
3. Findings in Evidence -> Finding -> Path form, ordered by demonstrated impact.
4. Preconditions found but not executed in production, listed separately with the lab result if one exists.
5. Negative results: important checks that held, such as admission denying a privileged test pod.
6. Cleanup confirmation: test objects deleted, credentials revoked, canaries removed or handed to the owner.
7. Appendix: version inventory, full permission listings for tested identities, and scanner outputs.

Handling:
- Redact real secret values everywhere. Canary values may be shown because the owner created them for the test.
- Store the report and transcripts only in the location agreed in the scope record.

## Defence notes
Fixes are ordered by how much chain-breaking value they give for the effort.

Identity and RBAC:
- Grant per workload, per namespace, and per verb. Remove wildcards and delete unused bindings on a schedule.
- Never bind cluster-admin to application service accounts. Break-glass admin should be human, short-lived, and logged.
- Disable token automount for workloads that do not call the API server, and use projected, audience-bound, short-lived tokens where a token is needed.
- Audit impersonate, escalate, bind, and token creation grants as admin-equivalent, because they are.

Workload hardening:
- Enforce Pod Security Standards at the restricted level for application namespaces, with baseline as a transitional floor.
- Deny privileged containers, host namespaces, hostPath to sensitive locations, and added capabilities through admission policy, not convention.
- Run as non-root with a read-only root filesystem where the application allows it, and drop all capabilities by default.
- Pin images by digest, pull from approved registries only, and verify provenance where the pipeline supports it.

Secrets and cloud linkage:
- Encrypt secrets at rest in etcd, prefer an external key management integration, and move long-lived secrets to a dedicated secrets store with short leases.
- Block pod access to the cloud metadata service by default, or enforce token-based metadata with a hop limit of one, and give nodes the smallest IAM role that runs the cluster.
- Rotate any secret that has ever lived in an image layer, a manifest in version control, or an environment variable dump.

Network and detection:
- Default-deny network policy per namespace, then allow named flows. Test the policy with real traffic, not by counting policy objects.
- Keep administrative interfaces off public ingress. Dashboards should sit behind strong identity-aware access or not be deployed at all.
- Ship audit logs off-cluster, alert on role binding creation, token creation for other accounts, privileged pod admission, and exec into pods.
- Keep Kubernetes, node operating systems, and runtimes on a patch cadence, and track version skew between control plane and nodes.

### Worked example of a complete path
The pattern below shows the expected depth of a finished finding. Names are placeholders from a test engagement, not real targets.

Evidence:
- E1: Self-review shows the test service account may create pods and get secrets in the payments-test namespace.
- E2: A test pod created with a second, deployment service account starts successfully and prints its own identity.
- E3: The canary secret in the same namespace is returned to the second identity, which the application code never needs to read directly.
- E4: The audit log contains the pod creation but no alert fires within the agreed observation window.

Finding:
- The deployment service account is over-privileged and reachable by any identity that can create pods in its namespace, collapsing the intended separation between deployer and runtime identities.

Path:
1. Start as the low-privilege test identity in the scoped namespace.
2. Create a harmless test pod specifying the deployment service account (proven by E2).
3. Operate with the deployment identity for the remainder of the chain.
4. Read the canary secret, proving the secret access the runtime never required (proven by E3).
5. Inferred, not executed: in production the same step would reach real secrets in that namespace. Labelled inferred because only the canary was read.

Fix:
- Remove secret read from the deployment account, disable token automount where the API is not called, and alert on pod creation that specifies a service account different from the caller's own workload.

### Severity calibration
| Demonstrated result | Typical severity | What lowers it | What raises it |
|---|---|---|---|
| Inventory disclosure only | Low | No sensitive labels or secrets in output | Output maps secrets, nodes, or admin surfaces precisely |
| Canary secret read in one namespace | Medium to High | Namespace holds no production data | Same grant exists in production namespaces |
| Pod creation with a stronger service account | High | Target account is itself tightly scoped | Target account reaches secrets, nodes, or cloud roles |
| Node compromise in lab from a pod precondition | High | Precondition absent in production | Identical manifest runs in production |
| Cluster-admin-equivalent binding | Critical | Grant is time-boxed, human-only, and alerted | Grant is held by a workload token or a large group |
| Admission bypass for privileged pods | High | Compensating runtime detection proven | No detection and internet-facing workloads present |

## Common mistakes
- Starting with a scanner and reporting hundreds of low items while never testing whether any permission actually escalates.
- Testing with a cluster-admin kubeconfig and attributing its powers to an application identity.
- Decoding and quoting a real production secret as proof instead of using a canary.
- Creating a privileged pod in production to prove escape when the manifest and a lab proof already establish the path.
- Confusing a policy object existing with a policy being enforced, especially network policy and Pod Security in audit mode.
- Forgetting group bindings and aggregated roles, then declaring an identity least-privilege from its direct bindings alone.
- Leaving test pods, bindings, tokens, and namespaces behind after the engagement.
- Probing a managed provider control plane or another tenant surface that was never in scope.
- Rating every privileged container critical without checking namespace, network reach, and token exposure that decide exploitability.
- Writing findings as tool output pasted into a report, with no path, no starting identity, and no fix.
- Ignoring negative results. A control that held is evidence the owner needs for risk decisions.
- Running load, fuzzing, or brute force against the API server. It is a shared control plane, not a test target for volume.

## Self-check
Before claiming this assessment is complete, confirm each item honestly:
- [ ] Authorization, cluster, namespaces, identities, and forbidden actions were recorded before any active step.
- [ ] Every active test used an identity and namespace inside the recorded scope.
- [ ] Permission claims rest on server responses and at least one canary proof, not on assumption.
- [ ] Escalation paths are written as Evidence -> Finding -> Path with proven and inferred steps distinguished.
- [ ] Escape claims distinguish production preconditions from lab demonstrations.
- [ ] No real production secret value appears anywhere in notes, transcripts, or the report.
- [ ] Network and admission controls were tested with real test traffic and test manifests, not counted.
- [ ] Audit logging was checked for the test actions actually performed.
- [ ] All test pods, bindings, tokens, and namespaces were removed and credentials handed back or revoked.
- [ ] The report lists negative results and the smallest fix that breaks each proven chain.
