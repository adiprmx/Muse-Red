---
name: kubernetes-security
description: Authorized Kubernetes security testing covering cluster exploitation, RBAC abuse, pod escapes, and hardening validation on owned clusters.
---

# Kubernetes Security
Cluster exploitation, RBAC abuse, and pod escape testing for authorized assessments of clusters you own or are explicitly permitted to test.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites & core concepts: The operator should already understand Kubernetes
objects at the level of reading a Pod spec, a Role and a Binding as YAML, and
should be able to explain the request path: authentication (who), authorization
(RBAC, ABAC, webhook, Node), admission (mutating then validating, including Pod
Security Admission), scheduling, kubelet execution, and etcd persistence. Core
concepts that recur throughout: (1) RBAC is purely additive — there are no deny
rules, so effective permission is the union of all bindings matching a subject,
including group bindings and aggregated ClusterRoles; (2) the API server's
escalation-prevention check is the only thing standing between a role writer
and cluster-admin, and the escalate, bind and impersonate verbs are documented
exceptions to it; (3) a service account token is a bearer credential whose power
is exactly its bindings, and projected tokens (audience-bound, expiring,
rotated by the kubelet) differ materially from legacy Secret-based tokens that
never expire; (4) the kubelet and etcd are separate trust surfaces with their
own authentication, independent of API server RBAC; (5) admission is the last
point where a dangerous workload can be stopped before the kubelet runs it.
Without that grounding, a permission list cannot be turned into an attack path.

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

> **The principle:** The goal is not a list of misconfigurations.

The goal is a verified attack path, stated as Evidence -> Finding -> Path, with the exact permission or setting that enables each step and the smallest fix that breaks the chain.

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
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No enumeration, probing, or token use begins until this section is completed in the engagement notes.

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

```mermaid
flowchart TD
    A["1 · Intake and safety setup"] --> B["2 · External and unauthenticated discovery"] --> C["3 · Identity and permission mapping"] --> D["4 · Workload and manifest review"] --> E["5 · Secrets and configuration review"] --> F["6 · Controlled escalation proofs"] --> G["7 · Node and escape surface validation"] --> H["8 · Network movement review"] --> I["9 · Admission, supply chain, and logging review"] --> J["10 · Reporting and cleanup"]
```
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


### Worked walkthrough — low-privilege identity to canary secret via pod creation

Starting position: a test identity that can create pods and get secrets in
one test namespace only, provided by the owner for the assessment. A canary
secret and a second, deployment service account exist in the same namespace.
No production namespace is used at any step.

| Step | Action | Evidence | What it proves |
|---|---|---|---|
| 1 | Self-review: list own permissions per verb and resource | Server-returned rules review | Starting power is exactly pod-create plus secret-get in the test namespace |
| 2 | Inventory service accounts in the namespace and their bindings | SA list plus binding YAML | The deployment SA holds broader secret access than the test identity was intended to reach directly |
| 3 | Create a harmless test pod specifying the deployment SA, command prints its own identity and exits | Pod object, its log line, audit event | Pod creation lets the caller operate as any SA in the namespace (documented Kubernetes behaviour) |
| 4 | From that pod identity, read only the canary secret | Canary value returned (owner-created, safe to show) | The chain reaches secret access the starting identity should not have had in spirit |
| 5 | Delete the test pod, verify the audit log recorded steps 3-4 with identity, verb, resource | Deletion output, audit lines | Cleanup plus detection surface both verified |

Fix that breaks the chain: remove secret-get from the deployment SA if the
workload does not call the API for secrets, split deployer and runtime
identities, and alert on pod creation that specifies a serviceAccountName
different from the caller's own workload. Negative control: after the fix,
step 4 returns Forbidden and that denial is recorded as the re-test result.

Second walkthrough — kubelet path (lab clone only): from a test pod, the
kubelet API on the node answers an anonymous request for the pod list
because the lab kubelet was started with anonymous authentication enabled
and authorization mode AlwaysAllow. The tester lists pods only, records
the kubelet configuration flags as the finding, and stops; exec via the
kubelet is not run. In production the same check is a configuration review
of kubelet flags, never a probe against a production node's kubelet with a
stolen credential.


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

### API server authorization models — how each model fails differently

| Model | How it decides | Documented failure mode to test | Verification |
|---|---|---|---|
| RBAC (default, recommended) | Union of Role/ClusterRole rules via bindings; additive only | Dangerous verbs (next table), wildcard rules, group bindings, aggregation | SelfSubjectRulesReview plus canary proof per identity |
| Node authorization | Special authorizer for kubelet identities (system:node:*) scoped to their node objects | A stolen node credential reaching beyond its node indicates misconfiguration or a graph bypass | Test node identity against another node's objects in lab |
| ABAC (legacy, static policy file) | Static policy, requires API server restart to change | Over-broad legacy policies surviving migrations; Kubernetes docs mark ABAC as legacy | Read the policy file in scope; flag any wildcard subject |
| Webhook authorization | External service decides | Webhook outage behaviour, cached decisions, over-broad remote grants | Record webhook config and its failure behaviour from owner docs |
| AlwaysAllow / AlwaysDeny | No checks / all denied | AlwaysAllow anywhere outside a throwaway lab is a critical finding | Read API server flags in scope |
| Anonymous authentication | Unauthenticated requests become system:anonymous in system:unauthenticated | A binding to system:unauthenticated or system:authenticated turns anonymity into real access | Unauthenticated request plus binding review; version/health alone is not a finding |

> [!WARNING]
> Authorization order matters: authentication first, then authorization, then admission. A request denied by RBAC never reaches admission, and a request allowed by RBAC can still be denied by admission — testers must name which layer stopped or allowed each proof, or the fix will be applied to the wrong layer.

### RBAC abuse catalogue — documented dangerous verbs and resources

Kubernetes documentation (RBAC good practices) and the API server's own
escalation-prevention design define this catalogue. Treat every row as
administrator-equivalent in its scope until a canary proof shows otherwise.

| Verb / resource | Why it is dangerous (documented) | Proof (smallest) | Scope note |
|---|---|---|---|
| escalate on roles / clusterroles | Bypasses the escalation-prevention check: the holder can create or update a role with permissions it does not itself hold | Create a test role in a test namespace granting one extra harmless verb, then delete it | With create/update on clusterroles this is cluster-admin in one extra call |
| bind on roles / clusterroles | Bypasses the check that a binder must already hold the role's permissions | Create a test binding to an existing powerful role in a test namespace | bind on clusterroles plus binding creation is cluster-admin |
| impersonate on users / groups / serviceaccounts | Holder acts as the impersonated subject, including its groups | Impersonate a test subject and run a self-review showing the new identity | Unscoped impersonate of groups reaches system:masters holders; resourceNames scoping is the documented mitigation |
| impersonate on userextras / scopes (subresources) | Extends impersonation with extra attributes some authorizers honour | Record the subresource grant; test only with owner-provided subjects | Often missed because reviews list only the core resources |
| create / update on pods | Run any image as any service account in the namespace, mount secrets, and (if admission allows) use host namespaces and hostPath | Harmless test pod as a second SA (walkthrough above) | Namespace-scoped, but the namespace's most powerful SA sets the ceiling |
| create on pods/exec, pods/attach | Execute commands inside running pods, inheriting their identity, mounts and network | Exec a harmless identity print into a test pod only | Production pod exec is a finding even without a further chain |
| update / patch on pods/ephemeralcontainers | Add an ephemeral container (often with elevated sharing) to a running pod | Record the grant; demonstrate only on a test pod in lab | Ephemeral containers share process namespace options with the target |
| get / list / watch on secrets | list and watch return full secret contents in scope, not just names | Read the canary secret only | Cluster-wide secret list is a direct credential dump |
| create on serviceaccounts/token (TokenRequest) | Mint a token for any service account in the namespace, with chosen audience and lifetime within limits | Mint a short-lived token for a test SA and use it for one self-review | The sharp edge since Kubernetes 1.24 removed auto-generated SA token secrets |
| get / create on certificatesigningrequests and update on certificatesigningrequests/approval | Approve CSRs, including for kubelet and client certificates | Record grants; never approve a real pending CSR as a proof | CSR approval for the kubernetes.io/kube-apiserver-client signer is identity creation |
| create / update on clusterrolebindings / rolebindings | Grant roles to subjects | Create and delete a test binding in a test namespace | Combined with bind, this is the escalation itself |
| get on nodes/proxy | Proxy arbitrary requests through the API server to kubelets, reaching kubelet endpoints the caller could not reach directly | In lab, proxy a read-only kubelet health request via a test node | Widely granted to monitoring stacks; 2026 practitioner reporting (Graham Helton disclosure, January 2026) argued get on nodes/proxy is functionally cluster-wide code execution via kubelet exec endpoints — treat the grant as admin-equivalent and verify in lab, do not assume |
| create / update on daemonsets, deployments, statefulsets, cronjobs | Place workloads on nodes (DaemonSet: every node), persist via CronJob, or run as powerful SAs | Create a harmless test workload in a test namespace | DaemonSet creation in kube-system is node-compromise class |
| create / update on mutatingwebhookconfigurations / validatingwebhookconfigurations | Inject into or intercept every admitted object, read request contents sent to the webhook | Record the grant only in production; config change only in lab | Webhook write access is admission control over the whole cluster |
| update on namespaces (finalizers / status subresources) | Manipulate namespace lifecycle and, via subresources, bypass some expectations | Record grants verbatim; no production demonstration | Subresource grants are routinely missed in YAML-only reviews |
| Wildcard * on verbs, resources, or apiGroups | Union semantics make the true scope whatever the wildcard covers | Self-review for a sensitive verb the role was not intended to grant | Distinguish a wildcard on one low-risk resource from a wildcard everywhere |
| Aggregation labels on ClusterRoles (rbac.authorization.k8s.io/aggregate-to-*) | Rules from new ClusterRoles are automatically added to aggregated roles such as admin, edit, view | Create a test ClusterRole with an aggregate label in lab and watch the aggregated role grow | The role grows without any binding change; reviews that diff bindings miss it |
| list / watch cluster-wide on any sensitive resource | Watch streams leak object contents continuously and aid targeting | Record the grant; one list call on a canary type only | Watch is not read-lite; it returns the same contents as list |

Escalation graph method: nodes are identities, edges are the rows above.
Build the graph from server responses (can-i checks per subject, using
impersonation only where the owner has granted it for the assessment),
then prove only the shortest path to the highest-value canary. A graph
built from YAML alone misses group bindings, aggregated roles, and webhook
authorizer decisions, in that order of frequency.


### Admission controller gaps — where the last gate fails open

Admission runs after authentication and authorization, in two phases:
mutating first, then validating. Pod Security Admission (PSA) is the
built-in successor to PodSecurityPolicy, which was deprecated in 1.21 and
removed in 1.25 — any guidance or tooling still referencing PSP is outdated.

| Gap | Condition | Effect | Verification |
|---|---|---|---|
| Namespace has no PSA labels | No pod-security.kubernetes.io/enforce label | Privileged pods admitted by default | Submit the non-compliant test manifest to a test namespace |
| PSA in audit or warn mode only | enforce level absent or set to privileged | Violations are logged or warned, not denied | Record the mode per namespace; audit is not enforcement |
| PSA exemptions too broad | User, runtimeClass, or namespace exemptions cover app workloads | Exempted workloads bypass the profile entirely | Read the AdmissionConfiguration exemptions in scope |
| Webhook failurePolicy: Ignore | Validating/mutating webhook (Gatekeeper, Kyverno, or custom) times out or errors | Requests are admitted when the webhook is unavailable (fail-open) | Configuration review in production; failure test only in lab |
| Webhook timeout too long / replicas unavailable | Webhook service down or slow | Same fail-open effect, or API latency that pressures operators to set Ignore | Record webhook service health and timeout values |
| Webhook namespaceSelector / objectSelector excludes workloads | Policy engine never sees some namespaces or objects | A policy that exists but does not apply | Compare selector coverage against the namespace inventory |
| Mutating webhook can be written by non-platform identities | RBAC grant on webhook configurations | Attacker rewrites admission itself (see RBAC catalogue) | RBAC review of webhook configuration resources |
| Policy engine in dry-run / audit mode (Gatekeeper audit, Kyverno Audit mode) | Violations reported, not denied | Same practical effect as PSA audit mode | Record the enforcement mode per policy, not per engine |
| Image verification not wired into admission | No signature/provenance check (for example Sigstore policy-controller, Kyverno verifyImages, or Gatekeeper constraints) in enforce mode | Unsigned or replaced images run if the registry allows the pull | Unsigned test image in a lab namespace: admitted or denied |
| Exemptions for system namespaces leak | kube-system exempt and an identity can create pods there | Exemption becomes the escalation path | Combine PSA review with the RBAC pod-create review for kube-system |

Comparative verdict on engines: PSA costs nothing, is always present in
1.25+, and expresses exactly three profiles — it is the correct floor for
every cluster. Gatekeeper (Rego, ConstraintTemplates) and Kyverno (YAML
policies, mutation and generation) add fine-grained, cross-resource and
image-verification policy at the cost of a webhook in the request path and
its failure modes above. The documented failure pattern is not choosing
the weaker engine; it is running any engine in audit mode, or with
failurePolicy Ignore, and reporting it as enforcement.

### Kubelet API surfaces — complete enumeration

The kubelet listens on every node. Its HTTPS API (port 10250) is the
authenticated surface; the legacy read-only port (10255) is deprecated and
disabled by default in modern clusters — finding it enabled is itself a
result, and tutorials treating 10255 as a current default are outdated.

| Endpoint / surface (documented kubelet API) | What it exposes | Auth reality to test | Severity driver |
|---|---|---|---|
| GET /pods | Pod list for this node with specs, including env var names and volume sources | Anonymous if --anonymous-auth=true and authorization mode AlwaysAllow; kubeadm defaults disable anonymous and use Webhook authorization | Spec disclosure aids every other path |
| GET /logs/... (container and system logs via kubelet) | Container and node log files | Same as above | Logs contain tokens and session data |
| POST /run/<ns>/<pod>/<container>, /exec/... | Run a command in a container on this node | Authenticated kubelet access with exec rights is node-workload code execution | Hildegard entered this way via an anonymous kubelet (Unit 42) |
| /attach, /portForward | Interactive and forwarding access to pod containers | Same | Port-forward reaches pod-local services |
| GET /metrics, /metrics/cadvisor, /stats/summary | Node and container metrics and inventory | Often reachable more broadly than exec endpoints | Reconnaissance and targeting |
| GET /healthz, /readyz | Health only | Low sensitivity | Not a finding alone |
| Read-only port 10255: /pods, /metrics, /spec | Unauthenticated subset over plain HTTP | No authentication by design | Any reachability from a pod network is a finding |
| Kubelet credentials on the node (cert, kubeconfig under /var/lib/kubelet) | Node identity (system:node:<name>) for the API server | Reachable after a node escape or via hostPath | Node identity scope is checked by Node authorization; overreach indicates misconfiguration |
| Static pod manifest directory (default /etc/kubernetes/manifests on the node) | Pods the kubelet runs directly, outside API admission | Writable only from the host or via a hostPath mount | Lab-only proof: a marker manifest appears as a node-managed pod |

Kubelet hardening verification: anonymous authentication disabled,
authorization mode Webhook, read-only port 0, serving and client CA
configured, --protect-kernel-defaults and file permissions per CIS (see
hardening section). Record the kubelet configuration file values, not the
distribution's claimed defaults, per node pool.

### etcd exposure — the datastore bypasses every API control

etcd holds every cluster object, including Secrets, which are only
base64-encoded in the API representation and are unencrypted at rest in
etcd unless an EncryptionConfiguration with a real provider is configured.

| Exposure | Condition | Consequence | Verification (in scope only) |
|---|---|---|---|
| Client port 2379 reachable without client-certificate authentication | --client-cert-auth=false or absent, listen URLs bound beyond control-plane interfaces | Full read/write of all objects, including every Secret, with no Kubernetes audit event, because the API server never sees the request | Inspect the etcd static pod manifest flags and test reachability from the agreed position only |
| Peer port 2380 without TLS | Peer communication unencrypted / unauthenticated | Cluster membership and replication abuse | Manifest and flag review |
| etcd backup or snapshot left readable (files, object storage) | Snapshot contains the same data as etcd itself | Same as direct etcd read, offline | Owner-provided backup inventory and permissions review |
| Encryption at rest using aescbc with the key stored on the same host / in the same config | Key sits adjacent to the data it protects | Snapshot theft still yields plaintext | Read the EncryptionConfiguration provider chain; KMS (v2 in current Kubernetes) or an external provider is the documented stronger option |
| identity / no encryption provider (default) | Secrets stored as plaintext in etcd | Any etcd or backup read is a secret read | Owner configuration evidence |
| Managed control plane | Provider abstracts etcd entirely | This surface is the provider's; do not probe provider-owned etcd out of scope | Confirm the boundary from provider documentation the owner supplies |

Note the detection consequence: etcd-direct access produces no API server
audit log. A cluster whose detection plan is audit-log-only is blind to
its most valuable datastore; etcd access logging and network restriction
to the API server only are compensating controls to verify.

### Service account token realities — projected versus legacy

| Property | Legacy Secret-based token | Projected token (TokenRequest, BoundServiceAccountTokenVolume) |
|---|---|---|
| Lifetime | Never expires by default; valid until the Secret or SA is deleted | Short-lived (kubelet requests typically 3600s; API warns below 3600 and the kubelet rotates before expiry); --service-account-extend-token-expiration extends some cases — record it |
| Audience | None | Bound to an audience (default the API server); other audiences possible for external systems |
| Binding to a pod | No; the Secret can be copied anywhere | Bound to the pod object; invalidated when the pod is deleted |
| Storage | A Secret object in etcd, readable by anyone with secret-get in the namespace | Projected volume only; no Secret object exists |
| Default since | Pre-1.21 behaviour; auto-generated token Secrets were removed as the default in 1.24 (LegacyServiceAccountTokenNoAutoGeneration) | Default kubelet mounting since 1.21, generally available and the documented recommendation |
| Theft value | Permanent cluster credential until revoked | A stolen token is a short window, still fully usable inside that window from anywhere the API is reachable |
| Inventory action | List Secrets of type kubernetes.io/service-account-token and treat each as a standing credential | Confirm automountServiceAccountToken settings and per-pod audiences |

Realities that survive projection: a token in a compromised pod is still
that pod's full RBAC power for its lifetime; automounting by default still
hands an API credential to workloads that never call the API; and a token
minted via serviceaccounts/token for another account (see RBAC catalogue)
is the modern replacement for stealing a legacy Secret. Fixes in order:
disable automount where unused, per-workload SAs with minimal bindings,
projected tokens with the smallest audience and lifetime, and (for cloud
integration) federation of the projected token to a cloud IAM identity
instead of stored cloud keys.


### Workload misconfiguration catalogue — complete sweep

Pod Security Standards define three profiles. Baseline forbids the known
escalations in the first rows; Restricted adds the hardening rows. The
catalogue below is the review list regardless of which profile is claimed.

| Misconfiguration | PSS profile that forbids it | Node / cluster reach | Common excuse that does not reduce the risk |
|---|---|---|---|
| privileged: true | Baseline | Full node (devices, mounts, modules) | "Only the monitoring agent needs it" — scope the exception to that workload and namespace |
| hostPID / hostIPC / hostNetwork | Baseline | Host processes, IPC, and network identity | Observability is the usual claim; node-level agents belong in a reviewed DaemonSet, not app namespaces |
| hostPath (any), worst: /, /var/run, socket dirs, /etc/kubernetes, kubelet dirs | Baseline (hostPath generally) | Host files, runtime socket, node credentials | "It is read-only" — read-only still exposes credentials and configs |
| CAP_SYS_ADMIN added | Baseline (capabilities beyond a small allowlist) | Mount and namespace operations | The app "needs to mount" usually means a storage design problem |
| CAP_NET_RAW added | Baseline allows NET_BIND_SERVICE only by default; Restricted requires drop ALL | Packet crafting, spoofing within reach | Legacy ping tools are the usual reason |
| CAP_SYS_PTRACE, SYS_MODULE, SYS_TIME, BPF and others | Baseline/Restricted | Per the container-escape capability analysis | Copy-pasted capability lists from tutorials |
| allowPrivilegeEscalation: true (or unset with privileged/root) | Restricted requires false | Setuid and file-capability privilege gain in the container | Unset is not false when the container runs privileged or as root |
| Run as root / runAsUser 0 / runAsNonRoot unset | Restricted requires runAsNonRoot and forbids root | Every other weakness lands as root | "The image only works as root" is an image fix, not an exception |
| Seccomp unset or unconfined | Restricted requires RuntimeDefault or Localhost | Full syscall surface | Profile must be read from effective state, not the chart default claim |
| SELinux / AppArmor unconfined options | Restricted constrains allowed types | LSM mediation removed | Same as seccomp: verify effective profile |
| Writable root filesystem | Restricted does not strictly require read-only rootfs, but CIS and hardening guidance recommend it | In-container staging and tampering | Not an escape alone; it amplifies every other row |
| Unsafe sysctls (for example kernel.shm*, net.core.somaxconn is safe-listed, kernel.msg* and fs.mqueue.* are namespaced; dangerous ones are those outside the safe list) | Baseline restricts sysctls to the documented safe list | Node kernel parameter effects for namespaced sysctls | Record the exact sysctl; "sysctl" alone is not a finding |
| No resource requests/limits | Outside PSS; CIS policy section and quota controls | Noisy-neighbour and node exhaustion (availability) | Prove by spec acceptance in a test namespace, never by exhausting a cluster |
| automountServiceAccountToken left true on a powerful SA | Outside PSS; RBAC/token controls | Any code execution in the pod is API access | See token realities section |
| Image: latest or mutable tag, imagePullPolicy Always with a mutable registry path | Outside PSS; supply-chain controls | Deployed code differs from reviewed code | See supply-chain section |

### Secrets handling — failure catalogue

| Failure | Where the secret ends up readable | Fix direction |
|---|---|---|
| Secret as environment variable | Pod spec, process environment, crash dumps, exec env inspection | Mount as a file or fetch from an external store with a short lease |
| Secret in a ConfigMap | ConfigMaps have no secrecy controls at all | Move to a Secret or external store; rotate what was exposed |
| Secret in image layers or build args | Anyone with image pull access, forever, until rotated | Rotate first; rebuild without the secret; deleting a layer in a new build does not revoke it |
| Secret committed in manifests / Helm values in version control | Every clone of the repository | External secrets integration, sealed or SOPS-encrypted values at minimum, plus rotation |
| etcd unencrypted (see etcd section) | etcd readers and backup holders | KMS-backed EncryptionConfiguration |
| One imagePullSecret or registry credential shared across namespaces | Any namespace reader gains the registry scope | Per-namespace, registry-scoped credentials |
| Long-lived cloud keys stored as Secrets | Pod compromise becomes cloud compromise with no expiry | Workload identity federation using projected tokens |
| Secret readable via logs (app logs its config at startup) | Anyone with pod log access (pods/log) | Log review is part of secrets review; pods/log is a secret-adjacent verb |
| Canary discipline failure (tester side) | Real secrets copied into reports | Canary-only proofs; redact values, keep type and permissions as evidence |

### Network policy gaps — why policy objects do not equal policy

| Gap | Technical reality | Test that settles it |
|---|---|---|
| No NetworkPolicy in a namespace | On most CNIs, default is allow-all ingress and egress | Two test pods in two test namespaces, one connection attempt |
| Policy exists but selects no pods (empty podSelector semantics misunderstood) | An empty podSelector {} selects all pods in the namespace; a policy with no policyTypes may cover ingress only — reading intent from existence is unreliable | Read the selector and types, then test traffic |
| Ingress covered, egress open | Exfiltration and metadata reach survive an "implemented" policy | Test pod egress attempt to an owner-approved external canary and to the metadata address |
| CNI does not enforce policy (or enforces only some types) | Some plugins ignore NetworkPolicy or parts of it silently | Name the CNI and version; the traffic test is the evidence |
| DNS (UDP/TCP 53) forgotten in egress policy, then opened to everywhere as a fix | Broad DNS egress enables tunnelling and hides lookups | Scope DNS to the cluster DNS service; log queries where the owner requires it |
| hostNetwork pods bypass pod network policy assumptions | Host-network traffic is node traffic on most CNIs | Inventory hostNetwork pods separately |
| Node and kubelet ports reachable from the pod network | Policy rarely covers node IPs by default | From a test pod, one connection check to the node's kubelet port (lab) — see kubelet section |
| Ingress controller as the only "policy" | Ingress governs north-south HTTP only; east-west pod traffic is untouched | East-west test between test namespaces |

### Supply-chain surfaces in-cluster — image provenance

| Surface | Failure | In-cluster verification |
|---|---|---|
| Mutable tags (latest, branch names) | The reviewed image is not the deployed image | Digest recorded in the pod spec status versus the manifest tag |
| No digest pinning | Registry-side replacement changes running code at next pull | Manifest review plus admission policy check |
| No signature verification at admission | Any image the registry serves will run | Unsigned test image in a lab namespace (see admission section) |
| Provenance / attestation (SLSA, Sigstore) not checked | Build-system compromise is invisible to the cluster | Record whether admission verifies attestations, and for which registries |
| Public registry pulls without an approved-registry policy | Typosquatted or attacker-published images enter via a manifest typo or compromise | Allowed-registry policy in enforce mode |
| Image pull secrets with push-capable or broad registry scope | A read in one namespace becomes registry write | Registry-side scope review provided by the owner |
| Base image vulnerability debt | Known-vulnerable OS/library layers in running images | Scanner output for images actually running, not only CI-scanned tags |
| In-cluster build systems (Kaniko, BuildKit, Tekton tasks) with privileged pods | The build system is a privileged workload by design | Review build namespaces as privileged exceptions with their own RBAC |
| GitOps controller over-privilege | The controller that applies manifests often holds cluster-admin; its repository becomes the cluster's control plane | Record the controller's bindings; a repo write path is a cluster-admin path |


### Detection — audit log analysis in depth

The API audit log is the canonical control-plane detection surface, and it
is blind to two things by design: activity inside a container or on a node
(that needs a runtime sensor such as Falco), and direct etcd access (that
needs etcd and network logging). Audit policy levels decide what can be
detected at all: Metadata records who/what/result without bodies;
Request and RequestResponse record bodies, which are required to recognise
a privileged pod spec or a cluster-admin roleRef. A policy that logs
Metadata only for pods and RBAC objects makes several detections below
impossible — record that as a detection finding.

| Audit signal (verb, resource, subresource) | Attack step it reveals | False-positive source to tune |
|---|---|---|
| create on clusterrolebindings / rolebindings with a cluster-admin roleRef | RBAC escalation and persistence | Platform automation; allowlist by identity and window |
| create / update on roles/clusterroles with escalate, bind, impersonate, or wildcard rules (needs Request level) | Escalation preparation | CI that manages RBAC legitimately |
| Use of impersonate (recorded as the impersonated user with the original user in the audit annotations) | Impersonation in progress | Break-glass admin tooling; should be rare and alerted anyway |
| create on serviceaccounts/token | Token minting for another account | Controllers and cloud federation sidecars mint tokens; alert on human and unexpected SA callers |
| create on pods with privileged, hostPath, host namespaces, or a different serviceAccountName in the body (needs Request level) | Escape precondition admitted, SA theft by pod creation | Node agents and monitoring DaemonSets; scope by namespace |
| create on pods/exec, pods/attach, pods/portforward | Interactive access to workloads | Developer debugging; alert outside change windows and for SAs |
| get / list on secrets across many namespaces in a burst, or list at cluster scope | Credential harvesting | Backup and secrets-management tooling has a recognisable pattern |
| Access via nodes/proxy, especially to kubelet exec/run paths | Kubelet reach through the API server | Monitoring stacks are the main holder; any other caller is high confidence |
| Bursts of SelfSubjectAccessReviews / SelfSubjectRulesReviews and 403 responses | Permission enumeration (kubectl auth can-i tooling and attack tools share this signature) | Legitimate troubleshooting bursts; correlate with what follows |
| create on cronjobs, daemonsets in kube-system, or deployments with miner-like images / unusual registries | Persistence and resource hijacking (T1053.007, T1610 in ATT&CK terms) | Release automation; image and schedule fields discriminate |
| create / update on webhook configurations | Admission tampering | Platform team only; any other identity is critical |
| Audit log gaps: actions known to have occurred with no event | Logging disabled, policy too narrow, or log pipeline loss | Verify with the test actions from this assessment before rating anything else |

Pipeline topologies and their failure modes (from practitioner reporting):
direct webhook from the API server to a detector gives sub-second latency
but couples detector health to the control plane (use batch mode and
adequate buffers); file-based shipping via a forwarder (Fluent Bit, Vector)
to a queue is the resilient default for self-managed clusters; on managed
clusters (EKS, GKE, AKS) audit logs arrive via the provider's logging
service with its own schema and delay, which must be measured, not assumed.
Falco's k8saudit plugin can consume audit events, but Falco's syscall
sensors and the audit stream are complementary, not substitutes.

### Hardening benchmarks (CIS) verification

The CIS Kubernetes Benchmark is organised, in current versions, into
control plane components, etcd, control plane configuration, worker nodes
(kubelet), and policies. CIS publishes distribution-specific benchmarks
(for example for EKS, GKE, AKS, RKE2); on managed clusters the control-plane
and etcd sections are largely the provider's responsibility, and the
policies and node sections remain the customer's. Record the exact
benchmark name and version used; control numbers change between versions,
so this file cites control areas rather than freezing numbers that will rot.

| CIS area | Representative checks to verify from evidence | Evidence source |
|---|---|---|
| API server | Anonymous auth disabled, authorization mode includes RBAC (not AlwaysAllow), admission plugins include PodSecurity and event capture, audit log path and policy set, TLS and service-account key settings, encryption provider configured | API server flags / static pod manifest in scope |
| etcd | Client and peer TLS with client-certificate authentication, data directory permissions and ownership, encryption at rest (see etcd section) | etcd manifest and flags |
| Controller manager / scheduler | Bind addresses not exposed beyond localhost where the benchmark requires it, profiling ports controlled, service-account and root CA settings | Component manifests |
| Kubelet (worker nodes) | Anonymous auth disabled, authorization Webhook, read-only port 0, TLS configured, protect-kernel-defaults, event and file permissions on kubelet config and certificates | KubeletConfiguration per node pool |
| Policies | RBAC: no cluster-admin bindings for workloads, system:authenticated grants reviewed, default SAs have no bindings and no automount; PSS enforced; secrets and network policies per the sections above | API review plus kube-bench output |
| Tooling reality | kube-bench runs the benchmark's audit commands literally on the host it runs on; Kubescape and similar scanners evaluate API-visible posture | Keep raw tool output; a scanner score without output is not evidence |

Verification discipline: a CIS pass is a configuration statement at a
point in time. Pair every failing CIS area with the exploitation context
from this file (which path it enables) and every passing area that the
assessment relied on with a negative test result, so the benchmark and the
attack-path report corroborate each other instead of duplicating.

### Additional escalation and persistence surfaces — sweep

| Surface | Condition | Why it is in this file |
|---|---|---|
| Cloud metadata + node IAM chain (IMDS) | Pod reaches the metadata service; node role is broad; hop limit above 1 or token enforcement (IMDSv2 on AWS) absent | The cluster finding becomes a cloud-account finding; Wiz and vendor research documented this as a primary Kubernetes-to-cloud path |
| Workload identity over-grant (IRSA, GKE Workload Identity, Azure Workload Identity) | A pod's federated cloud identity holds storage, queue, or admin roles | The cloud role, not the SA, is the ceiling; review both |
| Container registry as persistence | Attacker with push access replaces a mutable-tagged image | Next rollout deploys the attacker's code with the workload's identity |
| Helm / release secrets in kube-system or release namespaces | Chart values in release records contain credentials | A historical Helm v2 / tiller pattern is dead (tiller removed in Helm 3); release Secrets in Helm 3 still hold values — check them, do not hunt for tiller |
| Backup tooling (Velero-class) with cluster-wide read | Backup identity can read all Secrets to back them up | Its credential is a cluster secret dump by design; scope and protect it as such |
| Cluster autoscaler / external-dns and similar controllers | Controllers hold cloud and DNS write permissions from inside the cluster | Compromise or SA theft inherits infrastructure write access |
| Ingress and service mesh control planes | Ingress controllers and mesh control planes hold secrets (TLS) and routing control cluster-wide | Their SAs belong in the escalation graph |
| Node problem / logging / metrics DaemonSets | Node agents run privileged with host mounts by design | They are the standing privileged population; their image and RBAC hygiene decides node risk |
| Ephemeral containers in production pods | pods/ephemeralcontainers update grant plus a debug image | A debugging feature with the target pod's namespaces; alert on use |
| Port-forward to internal services | pods/portforward reaches databases and admin UIs that have no ingress | Network policy does not govern the API-server-proxied path the way testers expect; record it |

### Adversary grounding

Real-world use below is drawn only from public vendor and MITRE ATT&CK
reporting on the Containers matrix and related campaigns.

| Actor / campaign (public reporting) | Documented Kubernetes behaviour | ATT&CK mapping |
|---|---|---|
| TeamTNT (G0139; Adept Libra per Unit 42) | Scanned for exposed Docker APIs and anonymous kubelets, deployed privileged containers and miners, harvested AWS, GCP, Kubernetes, SSH and other credentials; Unit 42 reported close to 50,000 IPs compromised in one 2021 campaign window | T1610 Deploy Container, T1611 Escape to Host, T1613 Container and Resource Discovery |
| Hildegard (S0601, TeamTNT, Unit 42 Feb 2021) | Initial access via a misconfigured kubelet allowing anonymous access; kubelet run endpoint for code execution; masscan discovery of other kubelets on the cluster network; spread to containers on other nodes; BOtB use for CVE-2019-5736; credential search and metadata queries; XMRig mining; tmate reverse shell; LD_PRELOAD process hiding | T1133, T1609, T1046, T1613, T1068, T1611, T1552, T1496 per ATT&CK S0601 |
| Kinsing (S0599) | Spread via misconfigured open Docker daemon APIs and exploited services, deployed miners, spread container to container and host to host per Trend Micro and vendor reporting | T1610, T1496.001 Resource Hijacking: Cryptomining |
| Doki (Intezer) | Delivered via exposed Docker APIs in TeamTNT-linked operations | Cited under T1610 |
| Siloscape (Unit 42, 2021) | Targeted Windows containers, escaped to the Kubernetes node, and used Tor for command and control per Unit 42; notable as an early Windows-container cluster campaign | T1611 in a Windows-container context |
| RBAC-based cluster takeover reporting (Unit 42 and community research on dangerous RBAC verbs) | The escalate/bind/impersonate and pod-creation paths in the catalogue above are the documented primitives; real incidents more often chain a leaked token plus one of these verbs than a software exploit | T1078 Valid Accounts with Kubernetes-native escalation |
| Dashboard and exposed-API cryptomining (Sysdig, Aqua annual reporting) | Recurring pattern across years: exposed dashboard, kubelet, or Docker API, then a privileged workload and a miner, then credential theft | T1610 and T1496 are the monetisation step; initial access is almost always exposure or misconfiguration |

Proven-in-the-wild versus lab-only: exposed kubelets and dashboards,
privileged workload deployment, service-account and cloud credential
theft, and cryptomining are proven in the wild at scale. The individual
RBAC verbs are documented API behaviours whose abuse is proven in research
and incident reporting, but a specific chain in a specific cluster is a
lab or canary proof until the tester demonstrates it there. Kernel and
runtime CVE chains belong to the container-escape methodology and are
version-conditional; they are not the common Kubernetes intrusion path.


### Starting-position deep playbooks — first hour per position

| Position | Hour-one sequence | Evidence discipline |
|---|---|---|
| External, no credentials | API reachability, anonymous responses, dashboard and ingress inventory, kubelet and etcd reachability from the agreed external position only | Record status codes and bodies verbatim; version-only responses are notes, not findings |
| Authenticated low-privilege user | Who-am-I, full self rules review, group membership, namespace list, then the RBAC catalogue sweep against the returned rules | Server responses are evidence; a YAML dump without a can-i check is a lead |
| Pod foothold | Token presence and type (projected vs legacy), SA bindings, metadata reachability, kubelet reachability, network reachability to API and peer namespaces | One harmless check per surface; log each result including denials |
| Namespace admin | Cross-namespace binding check, SA inventory with token-mint check, quota and admission behaviour for that namespace, secrets canary | Namespace admin is not cluster admin; prove the boundary in both directions |
| Node position (lab) | Kubelet config, node identity scope test, static pod directory, runtime socket, etcd reachability from the node | Lab only for active steps; production node work is configuration review |
| CI / deployer identity | Which SAs and roles the pipeline uses, whether it can bind or escalate, whether it deploys to kube-system, image provenance controls in its path | Pipeline identities are the most common over-privileged workload identity in reviews |

### Version-specific notes — what changed and what is now outdated

| Change | Version / date (documented) | Testing consequence |
|---|---|---|
| PodSecurityPolicy removed | Deprecated 1.21, removed 1.25 | Any PSP-based check, tutorial, or tool output is outdated; PSA is the baseline |
| Auto-generated SA token Secrets removed as default | 1.24 (LegacyServiceAccountTokenNoAutoGeneration on by default) | Finding a token Secret is now an explicit inventory item, not an expected default |
| Bound projected tokens GA and default kubelet mounting | 1.21 onward | Legacy-token findings must distinguish a deliberate Secret from an old cluster remnant |
| Kubelet read-only port disabled by default | Modern kubeadm and distributions | 10255 answering is a finding; assuming it as a default check wastes time |
| EncryptionConfiguration KMS v2 | Stable in 1.29 per Kubernetes documentation | Prefer KMS v2 in recommendations for current clusters; v1 KMS still appears in older clusters |
| ValidatingAdmissionPolicy (CEL-based, built-in) | GA in 1.30 per Kubernetes documentation | A third built-in policy option besides PSA and webhooks; check whether the cluster uses it before recommending a webhook engine |
| Structured authentication configuration and CEL authorization improvements | Recent Kubernetes releases | Managed and current self-managed clusters may not use flag-based auth config; read the cluster's actual configuration source |

### Ingress, Gateway and service exposure — review sweep

| Surface | Check | Risk |
|---|---|---|
| Ingress to admin UIs (dashboard, registry, CI, monitoring with write actions) | Reachability from outside, authentication strength, IP allowlist breadth | An admin UI behind weak auth is an API-equivalent surface |
| LoadBalancer services in app namespaces | Cloud load balancer created per service, often internet-facing by default on some clouds | Inventory every LoadBalancer; an unexpected one is an exposure finding |
| NodePort range exposure | Cloud firewall or node firewall treatment of the NodePort range | A single NodePort can expose a service cluster-wide externally |
| Gateway API / mesh ingress | Gateway listeners and route bindings | Newer surface with the same admin-UI and allowlist questions |
| kubectl port-forward and proxy habits | Ad-hoc forwards of internal services by operators | Not a cluster configuration, but a recurring real exposure in incident reviews; note it in interviews, not scans |
| Exposed metrics (kube-state-metrics, Prometheus, node-exporter) without auth | Inventory and label disclosure, sometimes SA token adjacency | Reconnaissance aid; grade by what the metrics reveal |

### Multi-tenancy reality check

| Tenancy claim | Test |
|---|---|
| Namespaces isolate tenants | Namespace admin in tenant A cannot read, bind, or mint tokens in tenant B; no shared SA or pull secret bridges them |
| Network isolation between tenants | Test pods in two tenant namespaces cannot connect except through approved services |
| Node isolation for sensitive tenants | Scheduling controls (taints, node pools) actually keep tenant workloads off shared nodes; a toleration grant defeats it |
| Quota isolation | One tenant cannot exhaust node or API resources for others; proven by spec acceptance limits, never by exhaustion |
| Admission isolation | Exemptions and webhook selectors do not silently exempt one tenant from the shared baseline |


### Cloud-managed cluster differences — who owns which surface

| Surface | Self-managed | EKS / GKE / AKS reality for the tester |
|---|---|---|
| API server flags and audit policy | Directly reviewable in scope | Exposed as provider settings (logging toggles, authorized networks); verify via provider configuration the owner supplies |
| etcd | Tester reviews flags and reachability | Provider-owned; do not probe; confirm the boundary from provider documentation |
| Control plane nodes | In scope if named | Never in scope; provider responsibility |
| Kubelet configuration | Per-node review | Largely provider-managed in managed node groups; custom node images and self-managed node groups return it to scope |
| IAM integration | Cloud IAM mapped to Kubernetes identities via the provider's mapping mechanism (aws-auth or EKS access entries, GKE IAM plus RBAC, Azure AD integration) | A cloud IAM grant can be a cluster-admin grant; the escalation graph must include cloud identities |
| Metadata service | Node configuration decides | Provider workload-identity systems (IRSA, GKE Workload Identity, Azure Workload Identity) are the intended path; raw IMDS reachability from pods is the failure to test |

### Reporting calibration — preconditions versus proven paths (extended)

| Claim wording | When it is allowed |
|---|---|
| "Identity X can reach cluster-admin via bind" | A test binding to a test role was created and deleted, or a can-i plus binding-creation proof in a test namespace demonstrates each step |
| "Workload Y is escape-ready" | Its spec contains a Baseline-violating precondition and the lab clone demonstrated the corresponding escape; production wording stays "precondition present" |
| "Secrets in namespace Z are exposed" | The canary secret in Z was read by an identity that should not read it; real secrets were never opened |
| "The cluster has no network isolation" | Test pods in two test namespaces connected in both directions, and the CNI is named |
| "Admission does not enforce Restricted" | A non-compliant test manifest was accepted in a test namespace, with the PSA labels and webhook modes recorded |
| "Detection is absent for exec" | A test exec in a test pod produced no alert in the agreed window and no searchable audit or runtime record the owner could find |


### Operator checklist — dangerous grants sweep in one pass

Run these as permission questions per identity, in this order, and record
the server answer for each. The order is by escalation value, so an early
positive usually decides the engagement's highest-risk path.

| Order | Question (concept) | If yes |
|---|---|---|
| 1 | Can the identity impersonate users, groups, or service accounts without resourceNames scoping? | Admin-equivalent; prove with a test subject only |
| 2 | Can it escalate or bind on clusterroles? | Admin-equivalent; test-namespace proof only |
| 3 | Can it create clusterrolebindings, or rolebindings in kube-system? | Grant path exists; combine with row 2 for the full chain |
| 4 | Can it create pods in kube-system or in a namespace holding a powerful SA? | SA theft plus possible node-agent adjacency |
| 5 | Can it create serviceaccounts/token for a powerful SA? | Direct token theft without a pod |
| 6 | Can it get or list secrets cluster-wide, or in a production namespace? | Credential dump; canary proof only |
| 7 | Can it create pods/exec or update pods/ephemeralcontainers in production? | Workload code execution with workload identities |
| 8 | Can it get nodes/proxy? | Kubelet reach through the API server; lab verification |
| 9 | Can it create daemonsets, or deployments in kube-system? | Node-level workload placement |
| 10 | Can it update webhook configurations or namespaces? | Admission or lifecycle tampering |
| 11 | Can it approve certificate signing requests? | Identity creation |
| 12 | Can it create cronjobs in a powerful namespace? | Scheduled persistence with that namespace's SA |

### Evidence pack — what a complete Kubernetes finding carries

| Item | Standard |
|---|---|
| Identity record | Exact user, groups, and SA as returned by the API server, with the kubeconfig context named |
| Permission evidence | Server self-review output for each verb the path uses, not a paraphrase |
| Object evidence | Verbatim YAML excerpts for bindings, roles, pod specs, PSA labels, and webhook configs the finding depends on |
| Proof transcript | Timestamped commands with timezone, one canary action per step, and the API response |
| Audit correlation | The audit event (or explicit absence) for each proof action, with the log destination named |
| Version inventory | API server, kubelet per node pool, runtime, CNI, ingress, and benchmark version |
| Cleanup record | Test objects deleted, tokens expired or revoked, bindings removed, verified by a final list call |

A finding missing the identity record or the permission evidence is a
draft, not a result. A finding whose proof transcript shows a real secret
value is a handling incident, not evidence, and must be remediated by
rotation advice and redaction before the report ships.



Closing note on method: the catalogue in this file is long because the
cluster surface is long, but an engagement is complete when every identity
and namespace in scope has been run through the dangerous-grants sweep,
every workload through the misconfiguration catalogue, and every claimed
control (PSA, network policy, admission webhook, audit logging) has been
tested with real traffic, a real test manifest, or a real canary — not
when every row produced a finding. Negative results close rows. A row
that was not tested stays open in the report, named explicitly, with the
reason (out of scope, provider-owned, or no safe test position) recorded
next to it. That discipline is what separates an assessment from a scan:
the owner can see what was proven, what was disproven, and what remains
unknown, and can fund the next round against the unknown list instead of
re-buying the known one.


## Tooling
> [!TIP]
> Use tools the owner approves, from your own test workstation or jump host. Concepts matter more than any single binary; record tool name and version for every result you cite.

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

Every named technique in this file is real and sourceable; nothing is invented for length.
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

## Sources & references

- Kubernetes documentation: RBAC authorization and RBAC good practices, Pod Security Standards and Pod Security Admission, service accounts and projected tokens (BoundServiceAccountTokenVolume, TokenRequest), kubelet authentication and authorization, etcd operations and encryption at rest, audit logging and audit policy, admission control reference.
- CIS Kubernetes Benchmark (current distribution-specific versions) and kube-bench documentation, for the hardening verification areas.
- MITRE ATT&CK for Containers and Enterprise: T1610 Deploy Container, T1611 Escape to Host, T1613 Container and Resource Discovery, T1609 Container Administration Command, T1053.007 Container Orchestration Job, T1078 Valid Accounts; group TeamTNT (G0139), malware Hildegard (S0601) and Kinsing (S0599).
- Palo Alto Networks Unit 42 reporting on Hildegard, TeamTNT and Siloscape; Intezer reporting on Doki and TeamTNT; Trend Micro reporting on Kinsing; Sysdig and Aqua Security annual container threat reporting.
- NSA and CISA Kubernetes Hardening Guidance, for control-plane, workload, and audit hardening baselines.
- HackTricks Kubernetes pages, used as a practitioner index and cross-checked against the Kubernetes documentation above.
- Graham Helton's January 2026 disclosure on nodes/proxy, cited as practitioner reporting on that grant's practical impact and flagged in the text for lab verification.
- peirates, CDK, rbac-police and kubectl-who-can project documentation, consulted only as behaviour references for what enumeration tooling checks; no text or code copied, and none is a dependency of this methodology.



Verified entry points for the primary sources named above
(added so every load-bearing claim can be traced to its publisher):

- Kubernetes — Using RBAC Authorization. Additive permissions, escalation prevention, and the escalate/bind/impersonate exceptions. https://kubernetes.io/docs/reference/access-authn-authz/rbac/
- Kubernetes — Pod Security Standards. Privileged, Baseline, and Restricted policy definitions. https://kubernetes.io/docs/concepts/security/pod-security-standards/
- Kubernetes — Pod Security Admission. Namespace-level enforcement modes for the standards above. https://kubernetes.io/docs/concepts/security/pod-security-admission/
- Kubernetes — Configure Service Accounts for Pods. Projected bound tokens, TokenRequest, and automount opt-out. https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/
- Kubernetes — Auditing. Audit policy levels, stages, and log/webhook backends. https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/
- Kubernetes — Security Checklist. Baseline cluster-hardening checklist linking each control area. https://kubernetes.io/docs/concepts/security/security-checklist/
- Center for Internet Security — CIS Kubernetes Benchmarks. Distribution-specific benchmark downloads and versions. https://www.cisecurity.org/benchmark/kubernetes
- MITRE ATT&CK — Matrix: Enterprise, Containers. Container-platform tactics and techniques, incl. T1610/T1611/T1613. https://attack.mitre.org/matrices/enterprise/containers/
- Aqua Security — kube-bench. CIS Kubernetes Benchmark checker behaviour and targets. https://github.com/aquasecurity/kube-bench
- Kubernetes — Admission Controllers Reference. Built-in admission plugin inventory and ordering. https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

kubernetes-security - post-compromise cluster enumeration.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/kubernetes_security.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py kubernetes-security --help
```

Sinopsis: `usage: kubernetes_security [-h] [--server SERVER] [--token TOKEN] [--node NODE] [--kubelet] [--kubelet-port KUBELET_PORT] [--show] [--max-secrets MAX_SECRETS] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py kubernetes-security --server 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py kubernetes-security --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--server SERVER` | — |
| `--token TOKEN` | — |
| `--node NODE` | — |
| `--kubelet` | — |
| `--kubelet-port KUBELET_PORT` | — |
| `--show` | decode nilai secret |
| `--max-secrets MAX_SECRETS` | — |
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
