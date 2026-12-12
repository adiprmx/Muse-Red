---
name: offensive-cloud
description: Multi-cloud offensive testing for authorized assessments: IAM privilege escalation, instance metadata abuse, and cross-account pivots across AWS, Azure, and GCP in owned accounts and labs.
---

# Multi-Cloud Attacks

> Proof-of-concept methodology for testing IAM privilege escalation, metadata service abuse, and cross-account trust weaknesses in cloud accounts you own or are authorized to assess.

## Overview

Cloud attacks rarely begin with a software exploit. They begin with an identity:
a leaked access key, an over-privileged role, a metadata endpoint that answers
without authentication, or a trust policy that accepts a principal from the wrong
account. Once an attacker holds any cloud identity, the control plane itself
becomes the attack surface, and the question is no longer whether code can be
executed but how far one identity can be traded upward and sideways until it
reaches data, administrators, or another account entirely.

This skill covers authorized testing only, at proof-of-concept level, in cloud
accounts and lab tenants that the tester owns or has written permission to
assess. The goal is to demonstrate a privilege or trust failure with the smallest
reversible action that proves it: enumerating an effective permission set,
showing that a role can be assumed, proving that a metadata credential can be
retrieved from a vulnerable workload, or tracing a cross-account trust chain on
paper and with read-only calls. It does not cover destructive actions, data
exfiltration beyond minimal proof markers, persistence in production tenants,
or any activity in accounts outside the agreed scope.

Three attack families structure the whole skill:

- Privilege escalation: converting a low-privilege principal into a higher one
  by abusing permission combinations, resource-based policies, role assumption,
  policy editing rights, or compute services that run code as a stronger role.
- Metadata abuse: reaching the instance metadata service (IMDS) or its managed
  identity equivalents from a workload, a server-side request forgery (SSRF)
  flaw, or a misconfigured proxy, and harvesting short-lived credentials.
- Cross-account pivots: following external IDs, role trusts, resource shares,
  federation, and organization-level relationships from one account into
  another, including vendor and CI/CD accounts that customers routinely trust.

Key concepts the tester must hold throughout:

- Principal: the identity acting, whether user, role, service account,
  managed identity, workload identity, or federated session.
- Effective permissions: what the principal can actually do after identity
  policies, resource policies, permission boundaries, service control policies
  (SCPs), and session policies are combined, which is often very different
  from what any single policy document appears to grant.
- Trust policy: the document that decides who may assume a role or use a
  resource across an account boundary; the pivot surface lives here.
- Credential lifetime: long-lived access keys versus short-lived session and
  metadata credentials, and how each is stolen, replayed, and revoked.
- Control plane versus data plane: management API calls that reconfigure the
  environment versus reads and writes against the data inside it; escalation
  usually happens in the control plane, impact lands in the data plane.
- Detection surface: the audit trail (CloudTrail, Azure Activity Log, Google
  Cloud Audit Logs) that should record every step, and whether anyone is
  actually watching it.

> **The principle:** A finding is complete only when the starting principal, the exact policy or trust statement that enables the step, the demonstrated action, and the resulting privilege are all recorded.

A scanner verdict that a policy "looks over-privileged" is a lead, not a finding, until the escalation is shown.

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites and core concepts the operator must hold before the first API call:

- Identity-first fluency: the operator can state, for each of AWS, Azure, and GCP, what a principal is called, where its permissions live, and which single API call resolves the current caller identity. Cloud engagements fail at vocabulary before they fail at technique; a role, a role assignment, and a binding are three different objects in three different systems.
- Policy-evaluation fluency: the operator can evaluate, on paper, the effective result of identity policies, resource policies, permission boundaries, and organization policies for one action on one resource in each provider. Every catalogue entry in this file is a policy-evaluation result, not an exploit in the software sense.
- Token fluency: the operator knows the lifetime and revocation behaviour of each credential type handled: long-lived access keys and service account keys (valid until deleted), session and metadata credentials (valid until expiry, typically minutes to hours), and federated tokens (valid for the exchange that produced them). Revoking a leaked long-lived key does not revoke sessions already minted from it; session revocation is a separate, provider-specific act.
- Hierarchy fluency: AWS Organizations (management account, organizational units, member accounts), Azure management groups over subscriptions over resource groups, and GCP organization over folders over projects. Permissions and policies inherit downward in all three, with provider-specific deny behaviour that must be tested, not assumed.
- Logging fluency: the operator knows before testing which log records management events by default in each provider, which data-access logging is off by default, and where each log is retained. A proof that was never logged is a detection finding; a proof the operator never checked for is unfinished work.
- Prior skills assumed: terminal use of at least one provider CLI, JSON reading, and the engagement discipline of the Authorization section. This flagship file coordinates the other cloud skills; it does not replace provider-deep dives where the scope demands them.

Core concept - the three identity planes, kept separate in every finding:

| Plane | AWS form | Azure form | GCP form |
|---|---|---|---|
| Human and workload identity | IAM users, IAM roles, IAM Identity Center assignments | Entra ID users, groups, service principals, managed identities | Google accounts, service accounts, workload identity pools |
| Permission container | Identity policies, inline policies, permission boundaries | Role definitions (Actions, DataActions) assigned at a scope | Roles (predefined, primitive, custom) bound in an allow policy |
| Cross-boundary decision | Role trust policy, resource policy, Organizations SCP | Role assignment at a higher scope, federated identity credentials on an app registration | Service account allow policy (who may impersonate), workload identity pool provider configuration |

Core concept - evaluation pitfalls that recur across providers:

| Pitfall | AWS shape | Azure shape | GCP shape |
|---|---|---|---|
| Reading one policy and stopping | Resource policies, boundaries, and SCPs change the result | Assignments inherit from management groups; deny assignments subtract | Bindings inherit from folders and the organization; deny policies exist separately |
| Confusing assignment with effect | Attach succeeds while a boundary caps use | NotActions subtract from a role but are not a deny | A role bound at project level silently covers every resource and service account in it |
| Trusting console summaries | The console shows attached policies, not effective permissions | The portal shows direct assignments, not the full inherited set | The console policy viewer truncates large inherited bindings |
| Assuming deny symmetry | Explicit deny wins in AWS evaluation | Deny assignments are system-managed and limited in who can create them | Deny policies support a narrower condition set than allow policies |

Contradictions resolved during research for this file: secondary sources disagree on the count of documented AWS privilege-escalation paths because the Rhino Security Labs catalogue (21 paths in its updated form) has since been extended by community catalogues such as pathfinding.cloud and tool-maintained lists that split combined paths differently. This file therefore catalogues by permission primitive and service pairing, which is stable, rather than asserting any single total count. Sources also disagree on whether Azure Contributor is "almost admin"; the resolution used here follows Microsoft role definitions: Contributor lacks role-assignment write by definition, and every Contributor escalation in this file names the extra resource-level step that bridges the gap.

## When to use

Use this skill when:

- You hold a low-privilege credential, role session, or workload identity in
  an owned or authorized account and must determine its real escalation ceiling.
- A web application, proxy, or webhook in scope might reach a cloud metadata
  endpoint, and you need a disciplined way to test IMDS exposure and impact.
- An assessment scope includes multiple accounts, subscriptions, or projects,
  and the trust relationships between them are part of the attack surface.
- A client asks whether a compromised developer, CI runner, or vendor
  integration could reach production data or account administration.
- You are validating a remediation: a tightened policy, IMDSv2 enforcement,
  a removed external trust, and you need to re-run the exact path that worked.
- A purple-team exercise needs realistic, logged, reversible cloud attack
  steps for detection engineering rather than generic threat descriptions.

Do not use this skill when:

- The only target is an on-premises network or a single container; those have
  their own methodologies and different evidence.
- You have no credential or foothold at all and the task is external recon;
  establish an authorized starting position first.
- The account is a production tenant where the owner has not agreed in
  writing to active testing, even if you personally have read access.
- The objective is stealth, persistence, or real data theft; this skill is
  for demonstrated, attributed, reversible proof in a test engagement.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record the following before any active step, in the engagement record, and re-check it whenever the work crosses an account boundary:

| Item | What to record |
|---|---|
| Account identifiers | Every in-scope account ID, subscription ID, or project ID, written out in full |
| Starting principals | Each credential, role, or workload identity provided, and who issued it |
| Permitted actions | Read-only enumeration only, or active escalation proof, stated explicitly |
| Prohibited actions | Anything destructive, billable at scale, or affecting other tenants |
| Cross-account rules | Whether pivoting into a second in-scope account may be demonstrated or only mapped |
| Data handling | Proof markers only; no bulk download, no personal data retention |
| Time window | Start and end of the testing window, and the timezone used in logs |
| Emergency contact | Who can revoke credentials and halt testing, and how to reach them |
| Cost guardrails | Resource types that may not be created, regions allowed, spend alerts |
| Evidence location | Where raw API output, screenshots, and notes will be stored |

Authorization rules that never bend:

- A credential found during testing does not extend scope. A key discovered
  in a bucket, image, or repository belongs to whatever account it belongs
  to; if that account is not listed above, stop and ask, do not test it.
- Shared and vendor accounts are out of scope unless named. Many trusts point
  at third parties; mapping the trust is in scope, exercising it is not,
  unless the third party is also an authorizing party.
- Organization management accounts, billing accounts, and identity providers
  are treated as separate scope decisions, never as implied inclusions.
- Every active step should be attributable: use the provided test principal,
  tag created resources with the engagement identifier, and keep a timestamped
  action log so the owner can separate test activity from real incidents.
- If a step would create persistent access (a new user, key, or trust), prefer
  a dry-run, a policy simulation, or a temporary resource that is deleted and
  verified gone within the same session, and only proceed if the scope
  explicitly allows persistence proofs.

## Workflow

```mermaid
flowchart LR
    A["1 · Establish identity and inventory"] --> B["2 · Compute effective permissions"] --> C["3 · Test privilege escalation paths"] --> D["4 · Test metadata and workload identity exposure"] --> E["5 · Map and test cross-account pivots"] --> F["6 · Validate detection and clean up"]
```

### Pre-flight checks before any active cloud step

Run this list immediately before Phase 3 in every account, subscription, or project touched that day:

- Caller identity re-resolved in this session and matched against the identity card; sessions inherited from a previous day are never trusted silently.
- Scope record re-read, including the cross-account rules, because a trust discovered yesterday does not amend today's scope.
- Logging expectation set: the operator states, before acting, which log should record the planned step and checks that expectation in Phase 6.
- Cost guardrails confirmed for the specific resource types the day's proofs may create.
- Cleanup register opened for the session, so every created artefact is written down at creation time rather than reconstructed at cleanup time.
- Emergency contact reachable and the revocation route for the test principal confirmed with the owner at least once per engagement.

Skipping pre-flight is the root cause behind the two most damaging cloud testing errors: acting in the wrong account context and creating artefacts nobody can find afterwards. Both are process failures, not technique failures, and both are prevented by the six checks above rather than by any tool.

One further discipline applies to every phase: when two providers offer a similarly named capability, the operator writes the provider's own term in the evidence and reserves plain English for the finding sentence. Reports that call an Azure role assignment a binding, or a GCP binding an assignment, force the client's engineers to translate before they can remediate, and translation errors at that point have repeatedly sent remediation effort to the wrong policy object. The vocabulary tables in the Overview exist to prevent exactly that failure, and the report reviewer checks provider terms as part of evidence quality, alongside timestamps and policy citations.

### Phase 1 — Establish identity and inventory

1. Confirm who you are in each cloud: resolve the caller identity for every
   provided credential and record account, principal ARN/ID, and session type.
2. Inventory the account structure: organization membership, sibling accounts,
   subscriptions, projects, regions in use, and identity providers.
3. Collect the policy set attached to the starting principal: identity
   policies, group memberships, permission boundaries, and applicable SCPs
   or management-group policies.
4. Note credential type and lifetime: long-lived key, SSO session, metadata
   credential, workload identity federation token, or service account key.
5. Deliverable: an identity card per principal stating starting privilege,
   credential lifetime, and where the credential came from.

### Phase 2 — Compute effective permissions

1. Enumerate direct permissions with the cloud's native tooling and IAM
   analyzers; simulate sensitive actions where a simulator is available.
2. Enumerate indirect permissions: groups, inherited roles, resource-based
   policies on buckets, queues, keys, and secrets that name the principal.
3. Identify permission boundaries and SCPs that cap escalation, and test the
   cap rather than assuming it holds.
4. Flag the classic escalation ingredients: policy write, role pass/assume,
   code execution in managed compute, secret read, and identity creation.
5. Deliverable: an effective-permission summary separating confirmed rights
   from scanner-inferred rights.

### Phase 3 — Test privilege escalation paths

1. Work the escalation catalogue in the Techniques section, one path at a
   time, least invasive first: simulation, then read-only proof, then the
   minimal active step the scope allows.
2. For each path, record the exact policy statement that enables it before
   attempting it; if no statement explains it, keep investigating.
3. Prefer reversible proofs: assume the role and immediately show the new
   caller identity; attach a harmless test policy and detach it; create a
   tagged throwaway resource and delete it in the same session.
4. Chain paths deliberately: note where one escalation unlocks the ingredient
   for the next, and record the full chain as a single attack path.
5. Deliverable: one escalation record per proven path, with start privilege,
   end privilege, enabling policy, and cleanup confirmation.

### Phase 4 — Test metadata and workload identity exposure

1. From each in-scope workload type (VM, container, function, app service),
   determine whether the metadata endpoint is reachable and which version or
   token flow it requires.
2. Test the network controls: hop limits, endpoint disablement, firewall or
   proxy egress rules, and whether only the workload identity may query it.
3. Where an SSRF candidate exists in scope, test whether user input can be
   steered to the metadata address, including redirect, DNS rebinding, and
   URL parsing variants, at proof level only.
4. If credentials are retrievable, prove it by resolving the caller identity
   of the harvested credential once, then stop; do not roam with it.
5. Deliverable: a metadata exposure record per workload: reachable or not,
   token required or not, credential scope, and the control that failed.

### Phase 5 — Map and test cross-account pivots

1. Enumerate every trust that crosses an account boundary: role trust
   policies, external IDs, resource shares, federation providers, CI/CD
   roles, marketplace and SaaS integrations, and support access.
2. For each trust, record source account, target account, conditions
   (source identity, external ID, MFA, IP, tag conditions), and the privilege
   granted on the far side.
3. Test the confused-deputy pattern: can a principal in account A cause a
   trusted service or role in account B to act, without holding B credentials?
4. Where scope allows an active pivot proof, assume across once, resolve the
   caller identity on the far side, and return; do not continue testing from
   the new account unless it is independently in scope.
5. Deliverable: a trust map with one row per cross-account relationship and a
   proven / mapped-only status for each.

### Phase 6 — Validate detection and clean up

1. Confirm every active step appears in the account audit log with the test
   principal, correct timestamp, and source; note any step that is missing.
2. Delete every created resource, detach every test policy, revoke every
   session created for proofs, and verify deletion with a follow-up read.
3. Hand the owner the action log so alerts can be tuned or closed as test
   activity, and flag any log gaps as findings in their own right.
4. Deliverable: cleanup checklist signed off item by item, plus a detection
   coverage note per proven path.

Phase 6 sign-off table (complete one row per proven path before the report is drafted):

| Path | Events found | Query handed over | Gap classification | Cleanup verified |
|---|---|---|---|---|
| One row per escalation, metadata, federation, or pivot proof | Event names and timestamps as located | The exact query text used | None, default-off, retention, wrong log, or provider gap | Read result confirming removal or restoration |


### Worked walkthrough - AWS: low-privilege developer identity to proved role assumption

Starting position: one named IAM user in a lab account, holding a developer policy, in scope for active escalation proof. Agreed proof: demonstrate one escalation to a named stronger role, resolve the new caller identity once, and clean up in the same session.

| Step | Action | Evidence captured | Decision point |
|---|---|---|---|
| 1 | Resolve the caller identity and record account, principal ARN, and credential type | Caller-identity output, timestamped | Identity differs from the scope record: stop; a mismatch means the wrong credential was issued |
| 2 | Collect the full policy set: attached and inline policies, group policies, permission boundary, and applicable SCPs | Exported policy documents, not summaries | Any document that cannot be exported is named as an evidence gap; do not simulate around it silently |
| 3 | Identify escalation ingredients: policy write, PassRole pairings, role assumption targets, key creation on others | Ingredient list tied to exact statements | No ingredient present: the escalation phase ends as a negative result with the policy set as evidence |
| 4 | Select the least invasive provable path (here: a role whose trust policy names this user, with a condition the session satisfies) | Trust policy export with the enabling statement quoted | Trust requires an external ID or MFA context the session lacks: record the control working; choose no workaround outside scope |
| 5 | Assume the role once; resolve the caller identity of the new session | Before and after caller-identity outputs | New identity is not the target role: stop and report the mismatch; do not chain further on an unexpected identity |
| 6 | Record the audit-log events for the assumption in CloudTrail and note the event names and timestamps | Log excerpts or lookup results | Event missing after the provider's normal delivery delay: that absence is recorded as a detection finding, not retried until it appears |
| 7 | Let the session expire or revoke it per the provider mechanism; verify no created resource remains | Cleanup read showing the session ended and nothing persists | Anything created for the proof that cannot be deleted is handed to the owner in the session, with its identifier |

### Worked walkthrough - SSRF candidate to metadata decision (any provider)

| Step | Action | Evidence captured | Decision point |
|---|---|---|---|
| 1 | Confirm the SSRF candidate is in scope and the workload's cloud identity is named in the scope record | Scope cross-check | Workload identity unknown: enumerate it from the control plane first; never harvest a credential whose owner is unrecorded |
| 2 | Establish the metadata baseline from inside the workload by an agreed legitimate route (console session, exec access, or owner-run command) | Baseline: endpoint reachable or not, token or header required or not, role or identity name returned | Baseline already shows no credential path: the SSRF test is moot for impact; report the control working |
| 3 | Drive the candidate input toward the metadata address using the least exotic encoding first | Request and response records for each attempt | The application blocks the link-local address: record the control and stop; parser and rebinding variants are attempted only if scope explicitly includes bypass testing |
| 4 | If a credential is returned, resolve its caller identity exactly once and stop | Caller-identity output for the harvested credential | Any roaming, enumeration, or data access with the harvested credential is a separate scope decision |
| 5 | Write the exposure record: reachable or not, token or header enforced or not, identity scope, and the control that decided the result | Metadata exposure record per Phase 4 | Both a success and a blocked result are complete findings when recorded this way |

### Worked walkthrough - GCP: service account impersonation chain, mapped then proved

| Step | Action | Evidence captured | Decision point |
|---|---|---|---|
| 1 | List service accounts in the in-scope project and read the allow policy of the one agreed target account | Service account list; target allow policy export | Target account's policy cannot be read: the chain is mapped-only; say so |
| 2 | Determine which of the four impersonation permissions the starting principal holds on the target, directly or by inheritance | Permission test results per permission (testIamPermissions output) | Permission held only at folder or organization level: record the inheritance path; the blast radius statement depends on it |
| 3 | Request one short-lived access token for the target account and use it for exactly one identity-resolving or agreed read call | Token issuance record (no token value in evidence) and the result of the single call | Issuance succeeds but the call fails on a VPC Service Controls boundary: record the boundary as a working control; the finding is impersonation possible, data path bounded |
| 4 | Check whether the target can itself impersonate a further account (delegation chain) on paper only, unless chain proof is in scope | Chain map with each hop's enabling binding | Unscoped second hop: mapped, not proved; the report labels it exactly that way |
| 5 | Confirm the impersonation appears in Cloud Audit Logs (Data Access logs for the IAM Credentials API must be enabled to see it) | Log excerpt or an explicit not-logged statement | Data Access logging disabled: record the blind spot as its own finding with the configuration that closes it |

### Phase detail - identity card template

Every starting principal gets one identity card. The card is the unit the rest of the engagement cites.

| Field | Content |
|---|---|
| Principal | Full ARN, object ID, or service account email, copied from the resolution call |
| Account context | Account ID, tenant ID, or project ID in full, plus organization position |
| Credential type | Long-lived key, session, metadata credential, federated token, or service account key |
| Issued by | The engagement, a prior in-scope phase, or a workload, named explicitly |
| Lifetime | Expiry of the credential as provided, and of sessions it can mint |
| Starting privilege summary | The three to five capabilities that matter for escalation, each tied to a policy statement |
| Known ceilings | Boundaries, SCPs, PIM eligibility rules, or perimeters already known to cap this principal |
| Handling | Where the credential is stored during the engagement and its destruction step |

### Phase detail - trust map template

| Field | Content |
|---|---|
| Source | Account, tenant, project, or external system granting or holding the trust |
| Target | The role, resource, or identity on the far side |
| Mechanism | Assumption, resource policy, federation, sharing, delegation, or impersonation binding |
| Conditions | External ID, source identity, subject claim, MFA, network, tag, or attribute conditions, quoted |
| Far-side privilege | Named capabilities, not a role name alone |
| Status | Proved (with the proof record reference) or mapped-only (with the reason) |
| Last-used evidence | Provider last-used data where available, or an explicit not-available note |

### Cost and safety guardrails during active phases

| Risk | Guardrail |
|---|---|
| Compute proofs creating billable fleets | One smallest-class resource per proof, tagged, deleted in-session; launch templates and autoscaling groups are never used for proofs |
| Enumeration volume against metered APIs | Native list calls preferred over per-resource loops; framework scans are rate-noted in the action log |
| Storage proofs touching large buckets | Listing and canary reads only; no sync, copy, or inventory operations against production buckets |
| Cross-region surprises | Proofs run in the regions named in scope; a service redirecting to another region is a stop-and-record event |
| Shared lab accounts | Every created artefact carries the engagement identifier; cleanup reads search by identifier and by creator identity together |

### Handover and retest protocol

At engagement close the owner receives, beside the report:

- The action log: every active call class, timestamped, attributed to the test principal.
- The trust map and identity cards as living documents the owner can diff at retest.
- The expected-event table with the queries that found the test activity, ready to become detections.
- The residual list: every mapped-only path with the scope or safety reason it was not proved, so a future scope can pick it up deliberately.

Retest method per finding class:

| Finding class | Retest action |
|---|---|
| Escalation | Re-run the exact proof from the same starting principal class; success now means the fix failed, refusal with the named control means it held |
| Metadata | Repeat the workload-position test, including the container position where it existed |
| Federation | Present a token from the operator's control workload that previously succeeded; refusal is the fix, acceptance is the regression |
| Logging gap | Repeat the proof action and find it with the handed-over query inside the agreed delay |
| Persistence surface | Re-run the inventory method and diff against the engagement register; new entries are reviewed as findings |

### Operator decision log

Decisions made mid-engagement are recorded with the same discipline as proofs, because cloud evidence expires.

| Decision point | Record |
|---|---|
| A path is provable but the proof would create a persistent artefact | Chosen alternative (simulation, lab equivalent, or mapped-only) and the scope sentence that forced the choice |
| A found credential belongs to an account outside the written scope | Time found, location class (never the value), and the stop-and-ask record |
| A control blocks a path unexpectedly | The control, the step it blocked, and whether the engagement pivots to another path or records the defence result |
| Log delivery is slower than the test window | The checks deferred, the queries handed over, and the time by which the owner can complete the validation |
| A provider behaviour contradicts the documentation relied on in planning | The observed behaviour, the documentation claim, and which one the finding follows (observed behaviour governs, with the contradiction noted) |

## Techniques

### Privilege escalation catalogue

| Technique | Required ingredient | Proof action | Signal it worked | Edge cases |
|---|---|---|---|---|
| Create or edit own policy | iam:CreatePolicyVersion or equivalent | Set a test version granting one harmless extra read, then revert | Policy version history shows the change; effective permissions grow | Permission boundary may cap the new grant; version limit (5) can block the test |
| Attach policy to self or group | AttachUserPolicy / AttachRolePolicy | Attach a managed read-only policy, verify, detach | Attachment listed, then removed cleanly | SCP may silently deny use of the new permission despite attachment |
| Pass role to compute | PassRole plus a code-running service | Launch a lab function/instance with the stronger role attached | Workload's caller identity resolves to the passed role | PassRole often restricted by resource or passed-to-service conditions; test the condition, not just the action |
| Assume role directly | sts:AssumeRole on target role | Assume and resolve caller identity | New session identity shows the target role | Trust may require external ID, MFA, or source identity the tester lacks |
| Create new identity | CreateUser / CreateServiceAccount | Create a tagged test user, show its identity, delete it | User appears in listing, then is gone | Some accounts alert on any user creation; agree the proof in advance |
| Modify trust policy | UpdateAssumeRolePolicy | Add the test principal to a lab role trust, assume, revert | Trust diff recorded before and after | Never test trust edits on production roles; use a dedicated lab role |
| Abuse managed code execution | Lambda, Cloud Run, Azure Functions, EC2 run rights | Run a one-line identity callback in a lab workload | Callback reports the execution role's identity | The execution role, not the deployer, is the prize; record both |
| Read secrets and reuse | Secrets manager or key vault read | Read one planted canary secret only | Canary value matches the planted marker | Never read real production secrets as proof; plant canaries first |
| Abuse deployment pipelines | CI/CD role with deploy rights | Show the pipeline role can be invoked or its config edited | Pipeline role's permissions enumerated and simulated | Pipeline roles are frequently the strongest identity in the account |
| Exploit resource policy | Bucket/key/queue policy naming the principal or "*" | Perform the single granted action on a test object | Action succeeds where identity policy alone would deny | Resource policies can grant anonymous or cross-account access identity review misses |
| Token or key creation for stronger identity | CreateAccessKey / service account key creation on another principal | Create, resolve identity once, delete the key | Key's owner identity confirmed, key deleted | Creating keys for other users is a top-tier escalation; agree explicitly |
| Group or directory role climb (Azure) | Group membership write, app role assignment | Add test principal to a lab group, show inherited role | Effective role assignments change | PIM eligibility can hide assignments that activate later; check eligible and active |

### Metadata service abuse

| Variant | Target | Conditions | Signal | Notes |
|---|---|---|---|---|
| IMDSv1 plain request (AWS) | 169.254.169.254 | Endpoint enabled, v1 not disabled | Role name and credentials returned without a token | The core failure is "IMDSv2 not required"; always record which mode answered |
| IMDSv2 token flow bypass | 169.254.169.254 | Hop limit too high, proxy forwards PUT | Token obtained through a forwarded request | Hop limit of 2+ lets containers and proxies reach IMDS as the host |
| Azure IMDS | 169.254.169.254 with Metadata header | Workload can set headers, or SSRF allows header control | Managed identity token returned | Requires the Metadata: true header; header-blocking SSRF filters are the control to test |
| GCP metadata server | metadata.google.internal | Header check bypassed or legacy v1 endpoint enabled | Service account token returned | Legacy endpoints without header checks are the classic SSRF prize |
| SSRF to metadata | Any cloud | App fetches attacker-influenced URLs | Server-side request returns metadata content or credentials | Test redirect chains, 0.0.0.0 and decimal/hex IP encodings, DNS rebinding |
| Container reaching host IMDS | Any cloud | Container network shares host path to metadata | In-container request returns host role credentials | Bridges the container and cloud skills: the host role is usually far stronger |
| Function environment theft | Lambda / Functions / Cloud Run | Code read, env read, or deployment package access | Role credentials or secrets visible in configuration | Short-lived but renewable while the workload can be invoked |
| User data / startup script read | EC2 user data, VM extensions | Read rights on instance configuration | Secrets planted in bootstrap scripts exposed | Bootstrap scripts routinely contain passwords and join tokens |
| Link-local variants | 169.254.170.2 (task metadata) | Container task metadata endpoint exposed | Task role credentials returned | ECS/EKS task metadata differs from host IMDS; test both where present |

### Cross-account and trust pivots

| Pivot | Mechanism | Weak condition to test | Proof | Risk note |
|---|---|---|---|---|
| Role assumption across accounts | Trust policy naming external account | No external ID, or external ID guessable/shared | Caller identity in target account | Missing external ID is the textbook confused-deputy hole |
| Confused deputy via service | SaaS or cloud service assumes customer role | Service can be pointed at another customer's role | Service acts in the victim account context | Test only between two accounts you control |
| Resource sharing | RAM shares, bucket policies, shared AMIs/images, shared snapshots | Share accepts external or public principal | Test object visible from second account | Public snapshots and images leak data without any identity attack |
| Federation / OIDC | GitHub Actions, CI, IdP trust to cloud role | Subject claim too broad (any repo, any branch) | Token from a lab repo assumes the role | Wildcard subjects are the most common real-world pivot today |
| SSO / identity center | Central IdP assigns roles in many accounts | One group grants admin in production | Assignment map shows the blast radius | A single IdP compromise fans out to every assigned account |
| Organization policies | SCP / org policy gaps | Child account exempted or policy detached | Policy evaluation shows the action allowed | Test by simulation; never by performing a denied-class action |
| Support and vendor access | Standing vendor roles in customer accounts | No expiry, no approval workflow, broad policy | Role and last-used data enumerated | Dormant vendor roles are high value and rarely reviewed |
| Key and secret sprawl | Keys in repos, images, tickets, chat | Valid key for another account or environment | Resolve caller identity once, report, stop | Found credentials outside scope are reported, never exercised |

### Conditions that change the result

| Condition | Effect on testing |
|---|---|
| Permission boundary present | Escalation may attach successfully yet grant nothing; always verify effective, not configured, permission |
| SCP / org policy deny | Can block even account administrators; record it as a working control when it stops a path |
| IMDSv2 required with hop limit 1 | Blocks most proxy and container routes; verify from inside a container, not only from the host |
| Short session durations | Stolen-credential proofs expire fast; record timestamps so the evidence stays interpretable |
| MFA-conditioned trusts | Role assumption may succeed only with MFA context; note whether the test session carried it |
| Regional endpoints and partitions | Findings in one partition (commercial, GovCloud, China) do not transfer automatically to another |
| Break-glass and admin roles excluded from test scope | State the exclusion; the escalation ceiling reported is the ceiling of the tested principal only |

### Per-provider identity attack surfaces

The catalogue below is organised by provider because the same English word names different mechanisms in each. Every row names the documented permission or behaviour, the condition that makes it an escalation, and the verification the operator performs. ATT&CK anchors use the Enterprise and Cloud matrices: account manipulation (T1098 and its sub-techniques), additional cloud credentials (T1098.001), additional cloud roles (T1098.003), temporary elevated cloud access (T1548.005), cloud account creation (T1136.003), and valid cloud accounts (T1078.004).

#### AWS identity attack surface

| Surface | Documented primitive | Escalation condition | Verification |
|---|---|---|---|
| Role assumption chains | sts:AssumeRole between roles in one or several accounts | A mid-tier role trusts a stronger role; chains of two or more hops are common in platform accounts | Assume hop by hop, resolving caller identity at each hop; record the full chain, not only the final role |
| Policy evaluation order | Explicit deny, then SCP, boundary, session policy, resource policy, identity policy | A tester who reads only the identity policy misjudges both directions (false escalation and false safety) | Simulate the exact action on the exact resource with the provider simulator, then confirm with the least invasive real call scope allows |
| Permission boundaries | Boundary caps what a role or user can ever hold | Boundary absent on roles that developers can create: created roles can exceed the creator's own permissions | Attempt role creation only in a lab account; in production scope, evaluate the creation policy and boundary requirement on paper |
| SCP gaps | SCPs apply to member accounts, not to the management account, and not to service-linked roles in the same way | An SCP relied on as the only control leaves the management account and some service constructs outside it | Record which principals the SCP actually covers before crediting it as a blocking control |
| Cross-account trust without conditions | Trust policy naming an external account with no external ID and no condition keys | Any principal in the trusted account who can assume roles may reach this role (confused deputy, the pattern behind AWS's external ID guidance) | Read the trust document; test assumption only from a second in-scope account |
| External ID handling | sts:ExternalId condition in the trust policy | External ID shared across many customers of one vendor, or guessable, collapses the control to obscurity | Record whether the ID is per-customer; never brute-force an ID |
| Session policies and duration | Session policies can only narrow; maximum session duration is set on the role | Long maximum durations (up to 12 hours for some role sessions) widen replay windows for stolen session credentials | Record the role's maximum session duration in every assumption finding |
| Instance profiles | One instance profile per EC2 instance, holding one role | A weak principal with RunInstances plus PassRole on a strong role converts compute launch into identity theft | Covered in the PassRole catalogue; the identity proof is the metadata credential's caller identity |
| IAM Identity Center | Permission sets assigned per account through groups | One group membership fans out to administrator permission sets in many accounts | Export the assignment map; the finding is the fan-out, proved by one account's resolved identity |
| Resource policies with wildcard principals | S3, KMS, SQS, SNS, Lambda and other resource policies naming "*" or an external account | Access exists with no identity policy at all; identity-only review misses it entirely | Perform the single granted action on a test object from the second principal |
| KMS key policies | Key policy is the primary control for a KMS key; IAM policies alone cannot grant use of a key whose policy does not allow it | A key policy naming a broad principal makes decrypt available estate-wide | Test one decrypt of a canary ciphertext; record the key policy statement |
| Organizations delegation | Delegated administrator accounts for services such as GuardDuty, Security Hub, and IAM Access Analyzer | A delegated administrator account holds cross-account security-plane power rarely reviewed as privilege | List delegated administrators per service; treat unexpected entries as findings |

#### Azure identity attack surface

Azure runs two permission systems that must never be conflated: Entra ID directory roles govern the tenant; Azure RBAC governs resources. One documented bridge joins them, and it is a first-class test target.

| Surface | Documented primitive | Escalation condition | Verification |
|---|---|---|---|
| Role assignment write | Microsoft.Authorization/roleAssignments/write (held by Owner, User Access Administrator, and Role Based Access Control Administrator, the latter possibly condition-constrained) | Holder assigns any role at or below its scope, including Owner to itself | In a lab scope, assign a harmless role and remove it; in production scope, evaluate and record |
| Custom role definition write | Microsoft.Authorization/roleDefinitions/write | Holder widens a custom role it is assigned, inheriting the new permissions | Compare role definition before and after only in a lab scope |
| Elevate access bridge | A Global Administrator may set Access management for Azure resources to Yes and receive User Access Administrator at root scope (Microsoft.Authorization/elevateAccess/Action) | Directory compromise becomes resource-plane compromise of every subscription in the tenant | Check for standing root-scope User Access Administrator assignments; any standing assignment is a finding (Microsoft Learn documents the flow and the removal procedure) |
| Contributor through compute | Contributor lacks role-assignment write but holds VM, automation, and deployment write | Run Command, custom script extension, or automation runbook executes as a VM's managed identity; the identity's roles become the operator's | Run one identity-resolving command through the agreed compute path and record the managed identity's assignments |
| Managed identity attachment | Microsoft.Compute/virtualMachines/write and related attach permissions for user-assigned identities | Attaching a privileged user-assigned identity to a controlled VM, then requesting its token from IMDS | Attach only in a lab scope; the proof is the token's resolved identity |
| Application credentials | Application Administrator and Cloud Application Administrator (Entra roles), and application owners, can add secrets or certificates to app registrations | Adding a credential to an application whose service principal holds high Microsoft Graph application permissions or Azure roles yields that principal's access (T1098.001) | Add a credential only to a lab application; enumerate the target application's permissions as the finding evidence |
| Federated identity credentials | App registrations trust external issuers (GitHub, Kubernetes, other clouds) by subject claim | A broad subject (any repository, any namespace) lets external workloads mint tokens for the service principal | Read every federated credential's issuer and subject; map each to the workload population it admits |
| Privileged Identity Management | Eligible versus active assignments; activation may require approval or only justification | Eligible administrator assignments invisible to reviews that list only active assignments | Export both eligible and active assignments; record activation requirements per role |
| Key Vault permission models | Legacy vault access policies versus Azure RBAC model | Under the legacy model, a principal with vault write can grant itself data-plane access through an access policy; under RBAC the planes stay separate | Record which model each in-scope vault uses before testing any vault path |
| Deny assignments | System-managed deny assignments protect some platform resources | Testers misread a deny assignment as customer-configurable, or miss that NotActions are not denies | Record deny assignments as observed platform state, not as customer controls |
| Subscription and management group inheritance | Assignments at management group scope inherit to every subscription below | A single assignment near the root is estate-wide; reviews scoped per subscription miss it | Walk the hierarchy from the root for every privileged assignment |

#### GCP identity attack surface

| Surface | Documented primitive | Escalation condition | Verification |
|---|---|---|---|
| Service account impersonation | iam.serviceAccounts.getAccessToken (generateAccessToken), getOpenIdToken, signBlob, signJwt, grouped in roles/iam.serviceAccountTokenCreator | Token Creator bound at project, folder, or organization level covers every service account below it; one broad binding converts a low principal into every workload identity | Request one token for the agreed target account and make one identity-resolving call |
| Service account user (actAs) | iam.serviceAccounts.actAs, in roles/iam.serviceAccountUser | Combined with a code-running service (functions, run, compute), the operator runs code as the target account without ever holding its token directly | Deploy only in a lab project; the proof is the workload's resolved identity |
| Delegation chains | The delegates parameter of the IAM Credentials API chains impersonation across accounts | A can impersonate B and B can impersonate C, so A reaches C in one request; reviews of single hops miss it | Map the chain from allow policies; prove only the hops in scope |
| Service account key creation | iam.serviceAccountKeys.create | Creates a long-lived downloadable key for a privileged account: persistence and escalation in one call (T1098.001) | Create only for a lab account and delete in-session; check whether the organization policy constraint iam.disableServiceAccountKeyCreation is enforced |
| Project IAM policy write | resourcemanager.projects.setIamPolicy and folder or organization equivalents | Holder grants itself Owner or Editor on the project; the single most direct GCP escalation | Evaluate on paper in production scope; prove in a lab project only |
| Primitive roles | Owner, Editor, Viewer at project level | Editor is routinely underestimated: it includes most service-level write across the project, and the default Compute Engine service account historically carried Editor | Record every primitive-role binding and every default service account's roles |
| Default service accounts | Compute Engine and App Engine default service accounts exist in every project | Workloads left on the default account inherit its broad project roles; metadata theft inherits them too | List which workloads run as default accounts; that list is the metadata blast-radius statement |
| Workload Identity for GKE | Kubernetes service accounts annotated to impersonate Google service accounts | Pod compromise becomes cloud identity; an over-broad binding makes every pod in a namespace a cloud principal | Read the binding between the Kubernetes service account and the Google service account |
| Organization policy constraints | Constraints such as iam.disableServiceAccountKeyCreation, iam.disableServiceAccountKeyUpload, and domain-restricted sharing | A constraint assumed to block a path may be unenforced at the relevant folder, or an exception may exist | Describe the effective constraint at the exact resource, not only at the organization |
| VPC Service Controls | Perimeter rules bound data services independently of IAM | Impersonation succeeds while data access fails at the perimeter: a working control that changes severity honestly | Record perimeter membership for target data services in every impersonation finding |

### AWS privilege escalation catalogue by permission primitive

The Rhino Security Labs research programme (originally 21 methods, maintained and extended since) and the community pathfinding catalogues agree on the primitives below. The operator tests primitives, not branded path names.

| Primitive or pairing | Result if unconditioned | Class |
|---|---|---|
| iam:CreatePolicyVersion on an attached policy | New default version grants the operator's chosen permissions | Direct self-escalation |
| iam:SetDefaultPolicyVersion | Rollback to a stored broader version of a policy | Direct self-escalation |
| iam:AttachUserPolicy, AttachRolePolicy, AttachGroupPolicy | Attach an administrator managed policy to self, own role, or own group | Direct self-escalation |
| iam:PutUserPolicy, PutRolePolicy, PutGroupPolicy | Inline policy with arbitrary permissions written directly | Direct self-escalation |
| iam:CreateUser plus policy attach permissions | New user under operator control with chosen permissions | Identity creation (T1136.003) |
| iam:CreateAccessKey on another user | Working credential for that user, including administrators | Credential creation (T1098.001) |
| iam:CreateLoginProfile or UpdateLoginProfile on another user | Console password for a user who had none, or a reset of one who had | Credential creation |
| iam:AddUserToGroup | Membership in a privileged group and all its policies | Group escalation |
| iam:UpdateAssumeRolePolicy plus sts:AssumeRole | Trust rewritten so the operator may assume a stronger role | Trust escalation |
| iam:CreateRole plus AttachRolePolicy plus AssumeRole or PassRole | New role with chosen permissions, then used | Identity creation |
| iam:PassRole plus ec2:RunInstances | Instance launched with a stronger role; metadata yields its credentials | Compute-mediated (T1548.005) |
| iam:PassRole plus lambda:CreateFunction and InvokeFunction | Function executes as the stronger role | Compute-mediated |
| iam:PassRole plus lambda:UpdateFunctionCode on an existing privileged function | Operator code runs under the function's existing role without any new role | Compute-mediated |
| iam:PassRole plus cloudformation:CreateStack | Stack deploys resources, including IAM resources, as the stack role | Compute-mediated |
| iam:PassRole plus glue:CreateDevEndpoint, datapipeline, or similar job services | Job executes with the passed role | Compute-mediated |
| ec2:RunInstances alone where a privileged instance profile is the launch default in a template | Launch template carries the profile; PassRole conditions decide whether this is real | Conditional; test the template and the condition together |
| ssm:SendCommand or StartSession on instances | Commands execute on the instance; instance role credentials are reachable from inside | Compute-mediated |
| codepipeline or codebuild project edit plus service role | Pipeline executes operator code as its service role | Pipeline-mediated |
| secretsmanager:GetSecretValue or SSM parameter read on stored credentials | Stored credential for another identity recovered directly | Credential access, then T1078.004 |

Conditions that silently decide these rows: PassRole scoped by resource ARN and by the iam:PassedToService condition; policy version limits (five versions per managed policy) blocking CreatePolicyVersion until a version is deleted; permission boundaries capping every direct row; SCP denies removing rows at the organization level. The evidence for a negative result names which condition removed the row.

### Azure privilege escalation catalogue by permission

| Permission or role position | Result if unconditioned | Class |
|---|---|---|
| Microsoft.Authorization/roleAssignments/write at subscription or management group scope | Assign Owner to self at that scope | Direct (T1098.003) |
| Microsoft.Authorization/roleDefinitions/write on an assigned custom role | Widen own role definition | Direct |
| Microsoft.Authorization/elevateAccess/Action (Global Administrator) | User Access Administrator at root, then any assignment anywhere | Bridge (T1098.003) |
| Microsoft.Compute/virtualMachines/runCommand/action or extensions write | Execute as the VM; inherit every attached managed identity | Compute-mediated |
| Microsoft.Compute/virtualMachines/write plus identity attach | Attach a privileged user-assigned identity to a controlled VM | Compute-mediated |
| Microsoft.Automation/automationAccounts/write plus runbook execution | Runbook executes as the automation account's identity, frequently Contributor or higher | Compute-mediated |
| Microsoft.App/containerApps or Functions deployment write | Deploy code running as the app's managed identity | Compute-mediated |
| Entra Application Administrator or Cloud Application Administrator | Add credentials to applications; act as their service principals | Directory (T1098.001) |
| Entra Privileged Role Administrator or Global Administrator | Assign directory roles; Global Administrator also holds the elevate-access bridge | Directory |
| Microsoft.KeyVault/vaults/write under the legacy access-policy model | Grant self an access policy, then read secrets | Data-plane bridge |
| Microsoft.Resources/subscriptions/resourceGroups/write plus deployment write | Template deployments create resources, including role assignments when the deployment identity allows | Deployment-mediated |
| PIM eligible assignment to a privileged role | Activation converts eligibility into the role, with or without approval depending on policy | Conditional; record activation settings |

### GCP privilege escalation catalogue by permission

| Permission or role position | Result if unconditioned | Class |
|---|---|---|
| resourcemanager.projects.setIamPolicy | Grant self Owner on the project | Direct |
| iam.serviceAccounts.getAccessToken on a privileged account | Act as that account with a short-lived token | Impersonation (T1548.005) |
| iam.serviceAccounts.actAs plus functions, run, or compute create permissions | Run code as the target account | Compute-mediated impersonation |
| iam.serviceAccountKeys.create | Long-lived key for the target account | Persistence plus escalation (T1098.001) |
| iam.serviceAccounts.setIamPolicy | Rewrite who may impersonate or use a target account | Trust escalation |
| iam.roles.update on an assigned custom role, or iam.roles.create plus binding | Widen own effective permissions | Direct |
| compute.instances.setMetadata | Add an SSH key or startup script to a VM; sign in and use its attached service account | Compute-mediated |
| compute.instances.setServiceAccount | Attach a privileged service account to a controlled VM | Compute-mediated |
| cloudfunctions.functions.create or update, cloud run deploy, with actAs | Code executes as a chosen service account | Compute-mediated |
| deploymentmanager or terraform-state access in practice (state files in a readable bucket) | State files routinely contain credentials and sensitive outputs for the whole estate | Credential access |
| storage object read on buckets holding keys, backups, or state | Direct credential or data recovery | Data-plane |
| orgpolicy.policy.set at folder or project level (where held) | Relax a constraint that was blocking another row in this table | Control-plane weakening |

### Workload identity federation abuse in depth

Federation replaced stored keys with token exchanges, which moved the attack surface into claim validation. The exchange is sound cryptography; the failures are scope failures in what the relying configuration accepts.

| Provider | Federation form | The claim that decides | Failure pattern to test |
|---|---|---|---|
| AWS | IAM OIDC identity provider plus AssumeRoleWithWebIdentity | token.actions.githubusercontent.com:sub for GitHub Actions; equivalent subject claims for other issuers | Subject condition missing, wildcarded to an organization when one repository was intended, or matched with a broad Like pattern; audience condition absent |
| AWS | SAML federation | SAML attributes and the provider's trust in the identity provider | Dormant SAML providers still trusted; attribute mappings broader than the current workforce |
| AWS | Roles Anywhere | X.509 certificate trust anchors | Trust anchors for retired certificate authorities still active |
| Azure | Federated identity credentials on app registrations | Issuer plus subject (for example a GitHub repository and branch or environment) | Subject pinned to a repository but not to a branch or environment, so any workflow in the repository qualifies; credentials left from a deleted pipeline |
| Azure | Managed identity federation | Token exchange for a managed identity using an external token | The external tenant or service account population admitted is broader than the one workload intended |
| GCP | Workload Identity Federation pools and providers | Attribute condition on the provider plus the principal or principalSet named in bindings | No attribute condition on a multi-tenant issuer (one GitHub issuer serves every organization); bindings to a whole pool or to a mutable attribute value; a second provider added to a trusted pool under an attacker-influenced issuer |

Operator rules for federation proofs:

- The proof token must come from a workload the operator controls (a lab repository, a lab namespace). Minting a token from someone else's repository is out of scope even when the trust would accept it; in that case the finding is the trust document itself, labelled mapped.
- Record the full claim set of the proof token (issuer, audience, subject, and repository or namespace claims) beside the trust condition that accepted it. The pair is the finding.
- Environment claims matter: a trust that ignores the environment claim defeats repository environment protection rules, because the cloud side never sees the distinction. State this explicitly when observed.
- Self-hosted runners on public repositories collapse the boundary entirely: any contributor's code executes where tokens are minted. Where observed, that is the finding; no token proof is needed.

### Metadata-to-credential paths in depth

| Path | Provider detail | What decides success | Evidence |
|---|---|---|---|
| EC2 IMDSv1 | Plain GET to 169.254.169.254 returns role credentials when the endpoint is enabled and tokens are not required | HttpTokens set to optional, or endpoint left at legacy defaults on older launches | Record the metadata options of the instance (endpoint enabled, tokens required or optional, hop limit) from the control plane beside the workload result |
| EC2 IMDSv2 through a proxy or container | PUT token request forwarded by an intermediary; hop limit above 1 lets the response travel | HttpPutResponseHopLimit value; proxy header and method forwarding behaviour | Test from inside the container, not only from the host; record both results separately |
| ECS task metadata (169.254.170.2) | Task role credentials at a link-local address distinct from host IMDS | Task definition's role and the container's network mode | Record which role (task role versus execution role) the credential resolves to; confusing the two inverts severity |
| EKS pod identity paths | Projected service account tokens exchanged for AWS credentials (IRSA or EKS Pod Identity) | The trust between the Kubernetes service account and the IAM role; namespace scope of the binding | Record the service account, namespace, and role triple |
| Azure IMDS managed identity | GET to 169.254.169.254/metadata/identity/oauth2/token with header Metadata: true and a resource parameter; any attached identity can be selected by object or client ID parameters | Whether the requesting code or SSRF can set headers; which identities are attached | Record the identity selected and its role assignments; the default identity is not always the only one |
| GCP metadata server | GET to metadata.google.internal with header Metadata-Flavor: Google; legacy v1 endpoints historically lacked the header requirement | Header control in the SSRF; whether legacy endpoints are disabled | Record which endpoint generation answered |
| GKE metadata concealment | Workload Identity and metadata concealment modes change what a pod can reach | Node-level configuration, not cluster defaults | Test from a pod; a node-level result does not describe pod exposure |
| Function and app platform environment | Lambda, Functions, and Cloud Run expose credentials through the runtime environment or a local endpoint, not IMDS proper | Code read, deployment package read, or environment-variable read permissions | The finding is the read permission that exposes the environment; name it |
| User data and startup scripts | EC2 user data, Azure custom data and VM extensions, GCP startup scripts and instance metadata attributes | Read permissions on instance configuration (for example ec2:DescribeInstanceAttribute) | Plant canaries in lab instances; real bootstrap secrets are reported by location, never by value |

Capital One, 2019, is the canonical incident for this whole subsection and the reason IMDSv2 exists in its current form: a misconfigured web application firewall was induced through SSRF to query IMDSv1, the returned role was far broader than the workload needed, and the role's storage access exposed roughly 106 million people's application data, per the public record in the United States v. Thompson case and the OCC enforcement action (an 80 million dollar civil money penalty in August 2020). Every metadata finding in a report should be written so the reader can see which of those three links (SSRF reachability, unauthenticated metadata, over-broad role) is present and which are absent.

### Persistence in cloud control planes

Persistence proofs are the most scope-sensitive work in this file. Default posture: map and, where scope explicitly allows, prove with a temporary artefact deleted in the same session. The catalogue exists so the operator can recognise and hunt these mechanisms, and so a client can verify their absence.

| Mechanism | Provider form | Why it survives credential revocation | Detection anchor |
|---|---|---|---|
| Second access key on an existing user | AWS iam:CreateAccessKey where the target differs from the caller | The incident response revokes the leaked key; the second key on a dormant user remains | CloudTrail CreateAccessKey with a target user different from the caller; credential report showing a second active key |
| New backdoor user or role | AWS CreateUser, CreateRole with an external trust | New identities are outside the original revocation list | CreateUser and CreateRole events; roles trusting external accounts |
| Trust policy backdoor | AWS UpdateAssumeRolePolicy adding an external principal | No new identity is created; an existing trusted role quietly gains a new principal | UpdateAssumeRolePolicy events; periodic trust diffing |
| Identity provider backdoor | AWS CreateOpenIDConnectProvider or SAML provider changes; GCP pool provider additions; Azure federated credential additions | Federation mints fresh credentials on demand; there is no key to rotate | Provider creation and modification events are rare and high-signal in all three providers |
| Service account key | GCP iam.serviceAccountKeys.create; Azure application secret or certificate addition | The key or secret is a new long-lived credential on an existing identity | Key creation events; key inventory age and count reviews |
| Lambda layer or function version backdoor | AWS Lambda layers and pinned versions can carry code outside the reviewed function body | Reviews read the visible function code; the layer or the old version persists | Layer publication and version or alias change events |
| Event-driven execution | AWS EventBridge rules, Azure Logic Apps and Automation schedules, GCP Cloud Scheduler and Workflows targeting privileged identities | The trigger, not a credential, is the persistence; it fires after the operator leaves | Rule and schedule inventories tied to privileged execution roles |
| Snapshot and image sharing as staging | Sharing an AMI, snapshot, or disk image to an external account | The copy lives outside the victim account's revocation reach | ModifySnapshotAttribute, ModifyImageAttribute, and their Azure and GCP equivalents naming external principals |
| Roles Anywhere trust anchor | AWS Roles Anywhere trust anchors and profiles | Certificate-based access independent of IAM users | Trust anchor creation events |
| Dormant vendor and support roles | Standing cross-account roles for vendors in all providers | Nobody revokes what nobody remembers; last-used data shows years of dormancy | Access Analyzer and equivalent last-used reviews; alert on first use after dormancy |

ATT&CK anchors for this table: T1136.003 (cloud account creation), T1098.001 (additional cloud credentials), T1098.003 (additional cloud roles), and T1525-class implant behaviour where serverless code carries the persistence. In reports, name the mechanism and its detection anchor; never leave a working persistence artefact behind as the proof.

### Data-plane attacks

Control-plane escalation is usually a means. The data plane is where impact is proved, with canaries.

| Target class | AWS form | Azure form | GCP form | Proof discipline |
|---|---|---|---|---|
| Object storage | S3 GetObject, bucket policy and ACL review, presigned URL scope | Blob container access levels, SAS token scope and expiry, storage account keys | GCS bucket IAM, uniform bucket-level access state, signed URLs | Read one planted canary object; list operations prove reach, bulk reads are never the proof |
| Snapshots and images | EBS and RDS snapshot sharing and copying, AMI sharing | Managed disk sharing via SAS and shared image galleries | Persistent disk snapshots and image sharing across projects | Share only to a second in-scope account and unshare in-session; a public share state found in place is reported, never exercised outward |
| Databases | RDS snapshot export, DynamoDB export, Aurora cloning inside the account | Cosmos DB and SQL export paths, backup access | Cloud SQL export, BigQuery dataset sharing and export | Export of a canary table or a metadata-only listing; real row data is not the proof |
| Serverless data paths | Lambda environment variables and layers, Step Functions state (which logs inputs), API Gateway integrations | Function app settings, Logic Apps run history (which stores payloads) | Cloud Run environment and revisions, Workflows executions | Read configuration of a lab function; run histories and state payloads are named as exposure when they contain canary markers |
| Secrets stores | Secrets Manager and SSM Parameter Store reads (management events in CloudTrail, an exception to the data-events-off default) | Key Vault secret reads (resource logs only, off by default) | Secret Manager access (Data Access logs, off by default) | One canary secret per store; the differing default logging per provider is itself reported |
| Queues and topics as data | SQS and SNS message reads | Service Bus and Event Hubs data operations | Pub/Sub message pulls | Canary message only |
| Kubernetes data plane | EKS secrets and pod data via the cluster API | AKS secrets and pod data | GKE secrets and pod data | Cluster access findings name the Kubernetes identity and its cloud identity mapping together |

### Logging blind spots and detection analysis

| Blind spot | Provider facts (verify at test time; defaults change) | Operator action |
|---|---|---|
| Data events off by default | AWS CloudTrail data events (S3 object operations, Lambda invocations, DynamoDB item operations) are not logged until selectors are configured and are charged; GCP Data Access audit logs are disabled by default for most services (BigQuery is a documented exception); Azure data-plane operations appear in resource logs that need diagnostic settings | For every data-plane proof, state which log would record it and whether that log was on; an unlogged proof is two findings |
| Short default retention | CloudTrail Event History retains 90 days of management events per account and region; Azure Activity Log retains 90 days; GCP _Default log bucket retains 30 days while the _Required bucket retains 400 days | Record retention beside every detection claim; a control that expires before an investigation starts is a gap |
| Management events are global-service located | AWS IAM and STS events are recorded with the region set to us-east-1 in the global trail view | Detection queries that filter on the workload region miss identity events; note this in purple-team work |
| PassRole is not an event | In AWS, iam:PassRole is a permission evaluated inside other calls; CloudTrail records the consuming call (RunInstances, CreateFunction), not a PassRole event | Detection for PassRole abuse keys on the consuming call plus the role in its parameters; state this so clients do not hunt a nonexistent event |
| Impersonation visibility depends on opt-in logging | GCP impersonation through the IAM Credentials API appears in Data Access audit logs, which are off by default | The impersonation walkthrough's log check is mandatory, not optional |
| Key Vault data plane | Azure Key Vault secret reads need the vault's resource logs (AuditEvent category) routed somewhere | Check the diagnostic setting before claiming a vault read would be detected |
| Selector and exclusion tampering | Narrowing a trail's event selectors, adding an exclusion filter to a sink, or excluding a principal from audit configuration reduces logging without the noise of stopping a trail (ATT&CK T1685.002 class behaviour in current ATT&CK versions) | Diff logging configuration before and after the engagement window; alert on every logging configuration change |
| Console versus API asymmetry | Some console actions and some API actions log under different event names for the same effect | Detection validation uses the exact path the proof used, not a generic event list |

Detection analysis method (Phase 6 expanded):

1. Build the expected-event table before active testing: one row per planned proof, naming the provider log, the event name, and the fields that identify the test principal.
2. After each proof, locate the actual event and compare fields. Record delivery delay honestly; cloud logs are not real-time, and a check made too early proves nothing.
3. For every missing event, classify the gap: logging off by default, retention expired, wrong log entirely (data plane versus control plane), or a genuine provider gap. Each class has a different remediation and a different severity.
4. Hand the client the query that finds the test activity. A detection claim without a reproducible query is an assertion, not a validation.

### Adversary grounding

This subsection records how the technique classes in this file have been used by real actors, limited to public reporting from CISA, partner agencies, MITRE ATT&CK, and vendor threat intelligence.

| Actor or incident | Technique classes | Public anchor |
|---|---|---|
| APT29 (G0016; Midnight Blizzard, Cozy Bear) adapting to cloud, per the February 2024 CISA and NCSC advisory AA24-057A | Brute force and password spraying against service and dormant cloud accounts (T1110, T1078.004), use of stolen system-issued tokens without passwords (T1528), MFA fatigue (T1621), and enrolment of actor devices after account access | CISA advisory AA24-057A documents each of these as observed SVR behaviour in cloud environments in the preceding twelve months |
| APT29 in the SolarWinds campaign | Supply-chain compromise (T1195.002) followed by token forgery against hybrid identity (T1556.007 class behaviour in ATT&CK mappings) to move between on-premises and cloud tenants | ATT&CK group page G0016 and the joint advisories on the SolarWinds compromise |
| Capital One intrusion, 2019 (individual actor, criminal case) | SSRF to IMDSv1 (T1552.005), valid cloud account use of the harvested role (T1078.004), data access from cloud storage (T1530) | United States v. Thompson public case record and the OCC enforcement action of August 2020; the incident is the documented driver for IMDSv2 adoption |
| Ransomware and access-broker ecosystems generally | Leaked long-lived keys traded and used as valid accounts; snapshot and storage sharing for exfiltration staging (T1537 transfer to a cloud account class behaviour) | Recurring patterns in CISA ransomware advisories and vendor incident reporting; technique overlap alone never attributes a specific incident |
| Cloud-focused intrusion sets tracked by vendor threat intelligence (for example the groups Mandiant tracks as UNC actors against cloud tenants) | Workload identity federation abuse, service account impersonation chains, and control-plane persistence through added credentials (T1098.001) | Vendor publications on cloud tenant intrusions; operators should cite the specific report relied on in any client deliverable |

Grounding rules for the operator:

- Proven in the wild: valid-account abuse, metadata credential theft through SSRF, key sprawl, added-credential persistence, and cross-account assumption. These carry full severity weight when proved.
- Documented and realistic but less frequently reported publicly: federation subject widening used by an external party, snapshot-share staging, and logging-selector tampering. Report them at their proved impact, without borrowing the reputation of the wilder classes.
- Lab-only until a public source says otherwise: any chain assembled from three or more catalogue rows that no public report describes end to end. Such chains are reported as constructed paths with each hop's evidence, never as observed adversary behaviour.

### Kubernetes on managed cloud: the identity bridge

Managed Kubernetes clusters are cloud identity infrastructure, not a separate world. Every managed offering binds cluster identities to cloud identities, and that binding is the test surface.

| Offering | Binding mechanism | Escalation shape to test | Evidence |
|---|---|---|---|
| EKS with IRSA | Pod service account token projected and exchanged through the cluster OIDC provider for an IAM role | A pod in one namespace reaching a role intended for another workload because the trust subject names only the service account name or a broad namespace pattern | Role trust policy export with the system:serviceaccount subject condition quoted |
| EKS Pod Identity | Pod Identity associations map a service account to a role through the EKS API | Associations created by a principal with EKS write but no IAM administration, quietly granting cloud roles to workloads | Association list per cluster with creator evidence |
| AKS workload identity | Federated identity credential on a managed identity or app, trusting the cluster issuer and a Kubernetes service account subject | Subject pinned to a namespace that any developer can deploy into | Federated credential export plus the namespace's deploy population |
| GKE Workload Identity | Kubernetes service account annotated iam.gke.io/gcp-service-account, with an allow policy binding on the Google service account | Every pod using that service account holds the Google identity; a shared service account across teams collapses team boundaries | Annotation inventory and the service account's allow policy |
| Node identity fallback | Pods that can reach the node metadata endpoint inherit the node identity when workload identity is not enforced | Node roles are routinely broader than any single workload's role; metadata concealment or its GKE equivalent is the control | Test from a pod, record whether node credentials are reachable, and name the concealment state |
| Cluster-admin to cloud | A cluster administrator who can create pods can run a pod under any service account the cluster offers | Cluster RBAC findings become cloud findings through the binding; report them chained | Pod creation rights evidence plus the binding evidence, as one path |

> [!WARNING]
> Rules: never test the binding from the node when the claim is about pods, and never test from a pod when the claim is about the node. The two positions have different metadata reachability by design, and mixing them produces findings that retests cannot reproduce.

### Serverless and managed compute in depth

| Service class | Identity at risk | Read surfaces that leak it | Write surfaces that weaponise it |
|---|---|---|---|
| Functions (Lambda, Azure Functions, Cloud Functions and Cloud Run) | Execution or service identity of the function | Deployment package read, configuration and environment read, revision history | Code update on an existing privileged function; new function with a passed or attached privileged identity |
| Step and workflow orchestrators (Step Functions, Logic Apps, Workflows) | Orchestrator role, plus every role the definition invokes | Definition read (definitions name roles and resources), execution history (histories store input and output payloads) | Definition update redirecting a step to operator resources under the orchestrator's role |
| Container platforms (ECS, Cloud Run, Container Apps) | Task or service identity | Task definition read (environment, secrets references, image), service configuration read | Task definition revision with operator image under the same task role |
| Automation (Systems Manager, Azure Automation, OS Config) | Instance or automation identity at fleet scale | Automation documents and runbook content, command history | Document or runbook update executed across the fleet as the automation identity |
| CI and build services (CodeBuild and CodePipeline, Azure DevOps and GitHub-hosted runners with cloud federation, Cloud Build) | Pipeline service identity, frequently among the strongest in the account | Project configuration, connection objects, variable groups and secret references | Project or pipeline definition edit; Cloud Build's default service account is a recurring finding because build steps execute as it |

Cloud Build deserves a specific note because its default service account historically carries broad project permissions and any principal who can trigger a build with a custom configuration can execute as it. The GCP catalogue's compute-mediated rows apply with the build trigger as the entry point. Record which service account a build ran as in every build-related finding; the trigger permission alone is not the finding.

### Cross-account and cross-tenant pivots in depth

| Pivot class | AWS form | Azure form | GCP form |
|---|---|---|---|
| Standing role trust | Cross-account role with or without external ID | Cross-tenant role assignments are limited; the equivalent surface is multi-tenant app registrations and Azure Lighthouse delegations | Cross-project service account impersonation bindings |
| Delegated administration | Organizations delegated administrators; RAM shares | Azure Lighthouse delegation of subscriptions or resource groups to a managing tenant, with its own role definitions | Folder-level bindings that span projects owned by different teams |
| Marketplace and SaaS trust | Marketplace products and SaaS vendors holding roles in customer accounts | Multi-tenant applications consented in the tenant, with application permissions that persist beyond any single user | Third-party service accounts granted roles by integration setup guides |
| Support access | AWS Support and vendor support roles | Microsoft and partner support paths through Lighthouse and service requests | Google Cloud support cases do not grant standing access; vendor service accounts do |
| Image and data sharing | AMI, snapshot, and RDS sharing | Shared image galleries and disk SAS sharing | Image and snapshot sharing across projects and to allAuthenticatedUsers-class principals |
| Identity center fan-out | IAM Identity Center assignments from one directory | One Entra tenant governing every subscription through management groups | One organization and its Workspace or Cloud Identity directory governing every project |

Lighthouse note for Azure: a delegation grants a managing tenant's principals roles inside the customer tenant under a delegation registration. Reviews that list only the customer tenant's own assignments miss the delegated population entirely. The trust map must include one row per active delegation, naming the managing tenant, the role definitions delegated, and the registration's state.

Multi-tenant application note for Azure: consent to a multi-tenant application creates a service principal in the tenant whose application permissions were granted at consent time. Application permissions act without a signed-in user. The finding unit is the service principal plus its granted application permissions, not the user who consented.

### Conditions that change the result - expanded

| Condition | AWS effect | Azure effect | GCP effect |
|---|---|---|---|
| Organization policy layer present | SCP can deny even administrators in member accounts; it does not apply to the management account itself | Management group policy (Azure Policy) governs resource configuration more than identity; RBAC deny is limited | Organization policy constraints govern configuration and some identity behaviours (key creation, sharing domains) |
| Just-in-time elevation | Identity Center and third-party brokers issue short sessions; standing privilege may be near zero while reachable privilege is total | PIM eligible assignments behave the same way | Privileged Access Manager and short-lived impersonation tokens behave the same way |
| Break-glass exclusions | Root users sit outside IAM evaluation entirely | Emergency access accounts are excluded from Conditional Access by design | Organization administrator accounts sit above project controls |
| Partition and sovereignty boundaries | Commercial, GovCloud, and China partitions have separate identity planes; a finding in one proves nothing in another | Azure global versus government clouds likewise | Not applicable in the same form; region and perimeter boundaries take this role |
| Propagation delay | IAM changes are eventually consistent; a failed proof repeated minutes later may succeed without any configuration change | Role assignment propagation commonly takes minutes | IAM policy changes propagate in minutes; token issuance reflects the new policy only after propagation |
| Session and token lifetime settings | Role maximum session duration and Identity Center session durations bound replay | Token lifetimes are largely platform-set; Continuous Access Evaluation can revoke some sessions early | Service account token lifetimes are short by API design; key-based access has no expiry until key deletion |

### Secrets and key sprawl: systematic sweep

Credential discovery is an enumeration phase, not luck. The sweep below is run wherever scope includes the listed locations, and every hit is resolved once (caller identity) and then handled as a scope event.

| Location class | AWS material | Azure material | GCP material |
|---|---|---|---|
| Repositories and CI configuration | Access key IDs (AKIA for long-lived, ASIA for session), pipeline variable groups, workflow files with federation subjects | Service principal secrets in pipeline libraries, publish profiles | Service account JSON keys, workflow identity pool configuration |
| Images and deployment packages | Keys in AMIs, container image layers, Lambda deployment packages and layers | Container images, function deployment packages, VM image galleries | Container images, function source archives, custom VM images |
| Instance configuration | User data, Systems Manager documents, instance metadata attributes | Custom data, VM extensions and their protected settings references | Startup scripts, instance metadata attributes, OS Config guest policies |
| Tickets, chat, and documents | Keys pasted into support tickets and runbooks | Connection strings with account keys | JSON keys attached to tickets |
| Storage | Buckets holding backups, state files, and exported configurations | Storage accounts holding deployment artefacts | Buckets holding terraform state, backups, and exported policies |

Handling rules for found material:

- Resolve the owning account from the identity call before any other use. An out-of-scope owner ends the path immediately.
- A session credential (ASIA prefix in AWS) has an expiry; record the remaining lifetime, because it decides whether the finding is live access or evidence of a past leak path.
- Service account JSON keys and storage account keys are reported by fingerprint or key ID only. The secret value never enters evidence.
- Rotation advice in the report names every location class where the material was found, because rotating the key without cleaning the locations guarantees recurrence.

### Network position and private endpoint realities

| Pattern | Effect on testing |
|---|---|
| Private endpoints for data services (S3 and STS interface endpoints, Azure Private Link, GCP Private Service Connect and Private Google Access) | Data access may succeed only from inside the network boundary; a control-plane proof from the operator's host does not settle the data-plane question, which must be tested from the agreed position |
| Egress through a NAT or proxy with a fixed address | Source-address conditions in policies evaluate against the egress address, not the workload; record the observed source in every condition-sensitive proof |
| IPv6 and dual-stack metadata reachability | Link-local metadata behaviour is consistent, but SSRF filters written for IPv4 literals may miss IPv6 forms; bypass variants are tested only where bypass testing is in scope |
| Regional STS endpoints | AWS session issuance through a regional endpoint logs and fails differently from the global endpoint; record which endpoint issued every proof session |
| Azure resource firewall defaults | Storage and vault firewalls may deny the operator's network while allowing the workload's; a denial from the test host is not a control result for the workload path |

### Session, token, and revocation reference

| Credential | Typical lifetime | Revocation reality the report must state |
|---|---|---|
| AWS long-lived access key | Until deactivated or deleted | Deactivation is immediate for new calls; sessions already minted from other credentials are unaffected |
| AWS role session | Minutes to the role's maximum (commonly 1 hour default, configurable higher) | Sessions can be revoked by policy (the documented revoke-session mechanism attaching a deny with the session's issue time); deleting the role also ends trust in its sessions |
| Azure access tokens | Commonly about 1 hour for resource tokens | Continuous Access Evaluation can shorten effective life for supported resources and events; refresh tokens are the longer-lived artefact to hunt |
| Azure managed identity tokens | Commonly 24 hours for the IMDS-issued token cache class | Token theft value outlives the workload action that fetched it; rotation is not user-controlled, so network reachability is the control |
| GCP service account access tokens | Up to 1 hour via the Credentials API | Short life is the design control; impersonation findings are about repeatability, not token longevity |
| GCP service account keys | Until deleted | No expiry by default; key inventory age is a first-class finding field |
| Federated tokens (all providers) | Minutes, bounded by the issuer | The relying configuration is the revocation surface: changing the condition ends the class, rotating nothing else does |

## Tooling

> [!TIP]
> Work from a terminal with the official cloud CLIs and well-known open-source assessment frameworks. Install tooling only in the test environment, pin versions where the engagement requires reproducibility, and keep all output inside the evidence location agreed in the scope.

| Tool | Purpose | Typical use |
|---|---|---|
| AWS CLI v2 | Identity resolution, IAM enumeration, STS proofs | Caller identity, policy listing, role assumption, simulation |
| Azure CLI | Subscription, RBAC, and managed identity review | Account show, role assignment listing, identity queries |
| Google Cloud CLI | Project IAM and service account review | Auth listing, policy binding queries, token inspection |
| Pacu | AWS exploitation framework for authorized testing | Modular enumeration and escalation proofs in lab accounts |
| ScoutSuite | Multi-cloud configuration auditing | Broad read-only posture sweep across AWS, Azure, GCP |
| CloudFox | Cloud attack-path enumeration | Finding reachable escalation and pivot paths from a principal |
| Prowler | CIS-style configuration checks | Repeatable control checks and remediation re-tests |
| ROADtools | Azure AD / Entra ID assessment | Directory role and application permission analysis |
| AADInternals concepts | Entra identity attack and defence research | Understanding federation and token flows before testing them |
| Cartography concepts | Identity and resource graph mapping | Visualizing trust relationships across accounts |
| jq | JSON shaping in the terminal | Extracting policy statements and bindings from CLI output |
| Cloud audit consoles | CloudTrail Lake, Activity Log, Cloud Audit Logs | Verifying that every test action was logged |

Tooling discipline:

- Prefer native CLI read calls for evidence; framework output supports, but
  does not replace, the raw policy or log record behind a finding.
- Run broad scanners read-only first. Several frameworks include modules that
  create resources or modify configuration; enable those only per the scope.
- Record tool name and version in the evidence for every automated result, so
  a disputed result can be reproduced or discounted accurately.
- Never point enumeration tooling at accounts outside scope "to see what it
  finds"; discovery of a neighbouring account is a scope event, not a finding.
- Keep credentials for tooling in environment variables or the CLI's own
  profile store for the session only; never write keys into scripts, notes,
  or evidence files.

### Tooling depth - what each tool class can and cannot prove

| Tool class | What it proves well | What it never proves alone |
|---|---|---|
| Native CLIs (aws, az, gcloud) | Caller identity, exported policy documents, single-call proofs | That an untested path is impossible; absence of a listing is not absence of permission |
| Policy simulators (AWS IAM Policy Simulator, Azure what-if and check access, GCP Policy Simulator and testIamPermissions) | Evaluation results for a named action and resource | Real-world result where resource policies, conditions on context keys, or propagation delay intervene; confirm decisive results with the least invasive real call scope allows |
| Attack-path graph tools (CloudFox, BloodHound cloud ingestion, Cartography-class graphs) | Reachability hypotheses across accounts and providers | Any single hop's exploitability; every graph edge used in a finding needs its enabling document exported |
| Configuration auditors (Prowler, ScoutSuite, provider-native analyzers such as IAM Access Analyzer) | Control-state findings at scale, retest comparisons | Escalation; an auditor flag is a lead until a proof in the catalogue succeeds or is honestly recorded as mapped-only |
| Exploitation frameworks (Pacu and equivalents) | Repeatable module-based proofs in lab accounts | Scope safety; several modules write by default, so module behaviour must be read before any run in a shared account |
| Log query surfaces (CloudTrail Lake, Log Analytics, Cloud Logging) | Detection validation with reproducible queries | Completeness; a query over a log that was never enabled returns a confident-looking empty result |

Version and configuration recording: for every automated result in evidence, record the tool name, version, the exact command or module, and the credential identity it ran as. A result that cannot be reproduced from its record is downgraded to an observation.

## Evidence & reporting

Build every result as an Evidence -> Finding -> Path chain:

- Evidence: the raw, timestamped artefacts: caller identity output before and
  after, the exact policy or trust document (exported, not paraphrased), the
  audit log lines for the proof action, and screenshots only where CLI output
  cannot show the state.
- Finding: the single weakness the evidence proves, stated as a condition:
  which principal, which enabling statement, which missing control, which
  resulting privilege. One finding per weakness, even if it was reached by
  two different paths.
- Path: the ordered chain from starting position to impact, naming each hop:
  starting principal, escalation step, new principal, pivot, target account,
  and the data or administrative capability reached. Paths make severity
  arguable instead of asserted.

Reporting rules:

| Element | Standard |
|---|---|
| Severity | Justified by the path's end privilege and data reach, not by the technique's reputation |
| Reproduction | Steps a cloud engineer can repeat with the CLI commands shown, in a lab account |
| Policy citation | Quote the exact statement (Sid, Effect, Action, Resource, Condition) that enables the step |
| Before / after | Caller identity and effective permissions recorded on both sides of an escalation |
| Cleanup proof | Follow-up read showing created resources, keys, and sessions are gone |
| Detection note | The audit log event IDs or queries that show the action, or an explicit "not logged" statement |
| Canary discipline | Secrets and data proofs use planted markers; reports never contain real secret values |
| Residual risk | Paths mapped but not actively proven are labelled as such, with the reason (scope, safety, cost) |

Redact access key IDs partially, never print secret keys or session tokens in
a report, and store raw evidence with the same access control as the account
documentation it describes.

### Enumeration method per provider

Enumeration is read-only by default and produces the documents every later phase cites. The sequences below are the minimum complete set per provider; a phase that skips a row must say why in the deliverable.

AWS enumeration sequence:

| Order | Collection | Why it is collected |
|---|---|---|
| 1 | Caller identity for every provided credential | Anchors every later statement to a named principal |
| 2 | Account authorization details export where permitted (users, roles, groups, policies in one record) | The single most complete identity snapshot the API offers |
| 3 | Per-principal attached and inline policies, group memberships, permission boundary | The starting principal's real policy set |
| 4 | Role list with trust policies and maximum session durations | The assumption target map |
| 5 | Resource policies on in-scope buckets, keys, queues, and functions | The grants identity review cannot see |
| 6 | Organization structure and SCP attachments where the principal may read them | The ceiling over every account-level conclusion |
| 7 | Access Analyzer findings where enabled | Provider-computed external and unused access, as leads |
| 8 | Credential report and last-used data for roles and keys | Dormancy evidence for persistence and vendor findings |

Azure enumeration sequence:

| Order | Collection | Why it is collected |
|---|---|---|
| 1 | Signed-in account and tenant context for every provided credential | Tenant confusion is the most common Azure evidence error |
| 2 | Role assignments for the principal at every scope from management group down, including inherited | The effective assignment set, not the direct one |
| 3 | Eligible and active PIM assignments, directory and resource planes separately | Reachable privilege, not only standing privilege |
| 4 | Directory role assignments and membership of privileged groups | The Entra plane, including the elevate-access population |
| 5 | App registrations with owners, credentials and their expiry, federated credentials, and granted application permissions | The application persistence and escalation surface |
| 6 | Managed identities and their role assignments, system-assigned and user-assigned | The workload identity map every compute finding cites |
| 7 | Lighthouse delegations and multi-tenant service principals | The cross-tenant population |
| 8 | Key Vault permission models per vault | Decides which vault paths are even testable |

GCP enumeration sequence:

| Order | Collection | Why it is collected |
|---|---|---|
| 1 | Authenticated accounts and active project or account context | Project confusion is the GCP equivalent of tenant confusion |
| 2 | Allow policies at organization, folder, and project levels for in-scope resources | Inheritance is decided above the project more often than inside it |
| 3 | Service account list with each account's own allow policy | The impersonation map lives on the accounts, not the project |
| 4 | testIamPermissions results for the starting principal against target resources | Permission truth where policy read is denied |
| 5 | Default service accounts and their bindings | The metadata blast-radius statement |
| 6 | Workload identity pools, providers, attribute conditions, and bindings | The federation surface in its two deciding halves |
| 7 | Organization policy effective values at the tested resources | Constraint truth at the point of use |
| 8 | Audit configuration: which services have Data Access logging enabled | The detection map for every later proof |

### Evidence fields per finding type

| Finding type | Fields without which the finding is incomplete |
|---|---|
| Escalation | Starting principal, enabling statement quoted, proof action, before and after caller identity, boundary and organization-policy state, cleanup read |
| Metadata exposure | Workload identity and its assignments, endpoint and token or header state from the workload's real position, control-plane metadata configuration, single identity resolution of any harvested credential |
| Federation | Full claim set of the proof token, the accepting condition quoted, the workload population the condition admits, mapped versus proved status |
| Persistence mechanism (mapped) | Mechanism, the event that would create it, the detection anchor, and the inventory method that would find it; no artefact created |
| Data-plane reach | Canary identity, the single read performed, the log that records it and whether that log was enabled |
| Logging gap | The proof performed, the expected event, the actual search performed with its query and time window, the configuration state that explains the absence |

### Severity argument patterns

Severity in cloud findings is argued from four factors, in this order:

1. End privilege: what the proved identity can do, stated as named capabilities (assign roles, read a named data store, impersonate a named population), never as the word administrator alone.
2. Data reach: which data classes the path reaches, proved with canaries, with identity reach and data reach stated separately where a perimeter divides them.
3. Radius: how many accounts, subscriptions, or projects the same enabling statement covers, counted from the hierarchy evidence.
4. Detection state: whether the path is logged by default, logged only with opt-in configuration that is present, or unlogged in this estate as tested.

A path with modest end privilege, production data reach, estate-wide radius, and no logging outranks a louder administrator proof in a single lab account. Reports must show the four factors so a reader can re-argue the severity instead of trusting it.

## Defence notes

| Weakness | Primary defences |
|---|---|
| Policy-write escalation | Least-privilege IAM administration, permission boundaries on all human and workload roles, approval workflows for policy changes |
| PassRole abuse | Scope PassRole by resource and passed-to-service conditions; inventory which roles can be passed and to what |
| IMDSv1 exposure | Require IMDSv2, set hop limit to 1, disable the endpoint on workloads that do not need it, block link-local egress from apps |
| SSRF to metadata | Egress allow-listing, URL fetch validation, metadata firewall rules, separating user-facing fetchers from credentialed hosts |
| Over-broad role trusts | External IDs, source and condition keys, short session durations, regular trust reviews with last-used data |
| OIDC federation wildcards | Pin subject claims to specific repos, branches, and environments; audience validation; separate roles per environment |
| Dormant vendor access | Time-bound, approval-gated vendor roles; alert on first use after dormancy |
| Secret sprawl | Central secrets management, repository and image scanning, short-lived credentials instead of stored keys |
| Weak detection | Alert on policy changes, role assumptions across accounts, key creation, and metadata-credential use from unusual sources |
| Flat account design | Separate accounts per environment and workload, SCPs denying escalation primitives outside admin accounts |

Defence validation is part of the test: when a control stops a path, record
which control, at which step, with what log or error, so the report credits
working defences as precisely as it faults missing ones.

### Defence verification per technique
Use this matrix on retest and in purple-team work. Each row names the technique class, the defence that should stop it, and the verification that counts.

| Technique class | Primary defence | Verification that counts as fixed |
|---|---|---|
| Direct policy self-escalation (AWS) | Permission boundaries required on user and role creation and policy attachment; SCP denying boundary removal | The original primitive now evaluates to deny or to a capped result in simulation and in one agreed real attempt |
| PassRole compute paths | PassRole scoped by resource and PassedToService; separate roles per service with least privilege | The previously passed role can no longer be passed to the previously used service by the tested principal |
| Azure role-assignment escalation | Constrained Role Based Access Control Administrator assignments; PIM with approval for privileged roles | A standing unconstrained assignment no longer exists; eligible assignments require approval in policy |
| Elevate-access bridge | Standing root-scope assignments held at zero; alerting on elevateAccess actions in both Entra audit logs and the Activity Log | No standing assignment found; the alert fires on the agreed test elevation in a lab tenant or by tabletop where production testing is refused |
| GCP impersonation breadth | Token Creator bound per service account, never at folder or organization level without documented need; VPC Service Controls around data services | The starting principal's token request for the previously proved target now fails, or the data call fails at the perimeter with the event logged |
| Federation subject widening | Subject and audience conditions pinned to one repository, branch or environment, and one namespace | A token from the operator's second lab repository is refused while the intended repository still works |
| Metadata credential theft | IMDSv2 required with hop limit 1; Azure and GCP header requirements treated as one layer only, backed by egress rules blocking link-local addresses from application fetchers | From inside a container and through the SSRF candidate, no credential is returned; the baseline from the workload itself still works |
| Added-credential persistence | Alerting on every key, secret, provider, and trust creation event; periodic inventories diffed against an owned register | The agreed test artefact created in a lab account raises the alert and appears in the inventory diff |
| Snapshot and image sharing | SCP or organization policy denying external sharing; alerting on share-attribute modifications | A share attempt to the second lab account is denied or alerts within the agreed window |
| Logging blind spots | Organization-level trails and sinks, data-access logging enabled for the sensitive services named in the engagement, retention set beyond the investigation horizon | Every proof in the engagement is findable by the handed-over query inside the agreed delay |

### Additional defence notes - account design

- Separate accounts, subscriptions, and projects per environment remain the highest-leverage structural defence: every catalogue row in this file becomes cheaper to bound when the blast radius is one environment. Record the account design in every report's scope section so severity is judged against the real radius.
- Break-glass identities need their own treatment: excluded from daily testing scope, monitored with the highest-priority alerts, and reviewed for standing federation and key material like any other principal.
- Security tooling accounts (logging, analysis, delegated administration) are privileged accounts. A finding that reaches the log archive account invalidates detection claims for the whole estate and must be severity-argued that way.
- Tagging and naming conventions are detection infrastructure: untagged resources created during testing must still be findable from the action log alone, which is why Phase 6 cleanup verifies by read, not by tag search alone.

## Common mistakes

- Reporting scanner output as findings without a single proven escalation.
- Testing only identity policies and missing resource-based policies, group
  inheritance, and permission boundaries that change the effective result.
- Assuming IMDSv2 is enforced because the console shows it as the default,
  without querying a workload and checking the hop limit from a container.
- Exercising a found credential before confirming its account is in scope.
- Creating proof resources without tags, then failing to find and delete
  them during cleanup.
- Editing a real production role's trust or policy "just for a minute"
  instead of building a dedicated lab role for the proof.
- Reading real secrets or customer data as impact proof instead of planting
  canaries before testing begins.
- Ignoring the audit log: never checking whether the blue team or the SIEM
  saw the escalation removes half the value of the exercise.
- Treating one cloud's vocabulary as universal; a "role", "binding", and
  "role assignment" differ enough across AWS, Azure, and GCP to invert a
  conclusion if the tester is careless.
- Chasing administrator as the only meaningful outcome; read access to one
  production data store is often the more honest and more serious finding.
- Forgetting session and federation tokens expire, then reporting a path as
  broken when the proof simply ran on a stale credential.
- Leaving enumeration tooling running against an account after the window
  closes, generating unexplained audit noise for the owner.

### Additional common mistakes


- Testing federation by reading the identity provider registration and never examining the role-side condition that actually accepts the token.
- Reporting a GCP impersonation success as data compromise when a VPC Service Controls perimeter blocked every data call that was attempted; the honest finding separates identity reach from data reach.
- Assuming an Azure resource's managed identity token can only be requested for the default identity when several identities are attached and selectable by ID parameters.
- Treating a presigned or SAS URL found in evidence as a credential of the finder; its scope and expiry are the finding, and it must be handled as a secret until expiry.
- Forgetting that deleting a cloud resource can be asynchronous: cleanup verification must poll until the read returns not-found, not stop at the delete call's success.
- Running enumeration frameworks with write-capable modules enabled in a production account because the framework's default profile was never reviewed.
- Quoting a scanner's risk score as the finding severity instead of arguing severity from the proved path's end privilege and data reach.
- Closing an engagement while a lab role created for proofs still trusts the test principal; the cleanup checklist includes trust documents, not only resource lists.

### Reading provider error results correctly

A denied call is evidence, and its error decides what it is evidence of.

| Error shape | AWS reading | Azure reading | GCP reading |
|---|---|---|---|
| Explicit deny named in the result | A deny statement, boundary, or SCP matched; the control is identified and credited | A deny assignment or a policy effect matched; record which | A deny policy matched, or an organization constraint blocked the operation |
| Implicit deny (no allow found) | No policy grants the action; an enumeration gap and a missing grant look identical from the error alone, so policy evidence must accompany the claim | No role assignment grants the action at that scope; check inheritance before concluding | No binding grants the permission; check folder and organization bindings before concluding |
| Condition failure | The action is granted but a condition key (source, tag, principal tag, external ID) did not match; the finding is the condition's exact requirement | Role assignment conditions (ABAC) filtered the assignment; record the condition expression | IAM Conditions on the binding filtered it; record the condition expression |
| Perimeter or network denial | VPC endpoint policy or source restrictions decided; distinct from IAM identity evaluation | Resource firewall or Private Link routing decided | VPC Service Controls decided; the audit entry names the perimeter violation distinctly from an IAM denial |
| Propagation window | A change made minutes ago may not be effective; repeat once after a recorded interval before reporting either direction | Same; role assignment propagation is a documented delay | Same; policy propagation is a documented delay |

Rules: record the full error, the call, the resource, and the time for every decisive denial. A denial quoted without its policy context cannot be credited to a named control, and a success quoted without its enabling statement cannot be published as a finding. Where the provider offers a policy simulation or a denial explanation surface (Access Analyzer policy checks, Azure denial reason surfaces, GCP Policy Troubleshooter), run it and file its output beside the raw error; the troubleshooter's inheritance trace is often the fastest route to the binding that actually decided the result.

Policy Troubleshooter note for GCP: for a named principal, permission, and resource, the troubleshooter returns the bindings that grant or fail to grant access across the hierarchy, including condition evaluation. Its output converts an impersonation hypothesis into a document-backed conclusion without issuing a token, which makes it the preferred first step wherever the operator's principal may use it. The equivalent discipline in AWS is the Policy Simulator with the full context (including resource policies and boundaries where the simulator supports them), and in Azure the Check Access surface combined with the effective-assignments listing. Simulation first, real call second, both filed: that order is the standard for every catalogue row in this file.

### Workload-position test matrix

Every metadata and identity claim in a report must name the position it was tested from. This matrix is the position vocabulary.

| Position | How access is obtained in an assessment | What its result describes |
|---|---|---|
| Operator host (outside the cloud) | Provided credentials through the provider CLI | Control-plane reach only; says nothing about metadata or private data planes |
| VM shell (owner-provided session) | Console, SSH, or systems-manager session granted by the owner | Host-level metadata reachability and host identity |
| Container inside the VM | Owner-run container or an agreed exec into a running container | The container position, where hop limits and network namespaces decide |
| Pod inside a managed cluster | Agreed namespace and service account provided by the owner | Workload identity binding and node metadata concealment, from the pod's real position |
| Function invocation | Invoking a lab function whose code reports its own identity context | The function's execution identity and environment exposure |
| Application request (SSRF candidate) | Driving the in-scope application's fetch behaviour | What an external requester can reach through the application, the only position that proves the SSRF chain |
| Second account principal | A principal in a second in-scope account | Cross-account trust results; the only position that proves a pivot rather than mapping it |

Position discipline failures are the leading cause of unreproducible cloud findings. A result recorded without its position is returned to the operator for retest, not published.

### Report assembly checklist

Before the report is written, assemble these artefacts and confirm each exists in the evidence store:

| Artefact | Present check |
|---|---|
| Scope record with every account identifier in full | Read back against the engagement authorisation |
| Identity card per starting principal | One per credential actually used, including credentials found and resolved in scope |
| Exported policy and trust documents behind every proved step | Documents, not screenshots of summaries |
| Before and after caller identity for every escalation | Both sides timestamped |
| Trust map with proved and mapped-only rows distinguished | Every cross-boundary relationship discovered appears exactly once |
| Metadata exposure record per workload type tested | Position named for each |
| Expected-event table with actual log results and handed-over queries | Missing events classified, not just listed |
| Cleanup verification reads | Every created artefact shown absent, every modified document shown restored |
| Canary register | Every planted marker, its location, and its removal or handover |
| Residual risk list | Mapped-only paths with their blocking reason |

### Closing the engagement: owner briefing points

The closing briefing walks the owner through five points, in this order, each backed by a report section:

1. The highest-radius proved path, end to end, with its four severity factors.
2. The identity hygiene items that recur across paths (standing privilege, dormant trusts, default service accounts), because fixing the pattern outvalues fixing any single path.
3. The detection results: which proofs were visible by default, which needed opt-in logging that was present, and which were invisible in this estate as configured.
4. The persistence surface as mapped, with the inventory methods the owner can rerun without the operator.
5. The retest protocol per finding, with the exact starting positions and proofs the retest will repeat.

Briefing discipline: no new claims are introduced at the briefing. Anything discovered while preparing it goes back through evidence and reporting first, even when that delays the meeting.

### Final note on flagship scope

This file is the coordination point for cloud assessment work, not the deepest word on any single provider. Where an engagement turns on one provider's internals (a complex Azure directory-plane chain, a GCP organization-level impersonation web, an AWS multi-account SCP puzzle), the operator follows this file for scope, evidence, and reporting discipline, and provider-specialist material for the decisive mechanics. The finding standard does not change with the depth of the dive: starting principal, enabling statement, demonstrated action, resulting privilege, detection state, and cleanup, every time.

Three habits distinguish an operator-level cloud assessment from a scan with screenshots:

- Documents over dashboards: every claim traces to an exported policy, trust, binding, or log record.
- Positions over assumptions: every reachability claim names the workload position it was tested from.
- Radius over reputation: severity follows the counted blast radius and the proved data reach, never the fame of the technique name.

The same discipline closes the loop with the client: the final briefing introduces no new claims, the retest repeats the exact recorded proofs from the exact recorded positions, and any path that could not be proved inside scope stays on the residual list with its reason attached, so a later engagement with wider scope can pick it up deliberately instead of rediscovering it by accident. That continuity, from the first identity card to the last retest, is what makes the work an assessment rather than a collection of demonstrations.

## Self-check

Before closing the engagement, confirm each item:

- [ ] Scope record completed before the first active step, with all account
      identifiers, starting principals, and prohibited actions written down.
- [ ] Every in-scope principal has an identity card with credential type,
      lifetime, and starting privilege.
- [ ] Effective permissions were verified, including boundaries, SCPs, group
      inheritance, and resource policies, not just attached identity policies.
- [ ] Each escalation path attempted is recorded with its enabling policy
      statement, proof action, and before/after caller identity.
- [ ] Metadata exposure was tested from the workload's real position,
      including from inside a container where containers exist.
- [ ] Every cross-account trust is on the trust map, marked proven or
      mapped-only, with its conditions recorded.
- [ ] No credential was exercised outside the accounts listed in scope.
- [ ] All proofs used canaries or harmless markers; no real secrets or bulk
      data appear in evidence or the report.
- [ ] Every created resource, key, policy version, and session was deleted
      or revoked, and deletion was verified by a follow-up read.
- [ ] Audit logs were checked for every active step, and logging gaps are
      reported as findings.
- [ ] Findings follow Evidence -> Finding -> Path, with exact policy
      citations and reproducible CLI steps.
- [ ] Working defences that blocked a path are credited with the step and
      control that stopped it.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Sources are listed by class so a reader can verify any claim class in this file. Specific claims are anchored inline with ATT&CK IDs, documented permission names, and public incident records.

Official documentation:

- AWS documentation: IAM policy evaluation logic; permission boundaries; service control policies; role trust policies and external ID guidance for the confused deputy problem; IMDSv2 configuration (HttpTokens and HttpPutResponseHopLimit); CloudTrail management versus data events and event history retention; IAM Access Analyzer and Policy Simulator references.
- Microsoft Learn: Azure RBAC role definitions and evaluation (including Owner, User Access Administrator, Role Based Access Control Administrator, and Contributor); elevate access for Global Administrators (Microsoft.Authorization/elevateAccess/Action and the root-scope User Access Administrator result); managed identities and the Azure IMDS token endpoint; federated identity credentials; Key Vault RBAC versus access-policy models; Azure Activity Log retention.
- Google Cloud documentation: service account impersonation and the IAM Credentials API (generateAccessToken, generateIdToken, signBlob, signJwt, and delegation chains); service account roles (Token Creator, Service Account User); organization policy constraints for service account key creation; Workload Identity Federation pools, providers, attribute conditions, and principal sets; Cloud Audit Logs (Admin Activity always on, Data Access off by default); VPC Service Controls.
- Kubernetes and GKE, EKS, and AKS documentation for workload identity bindings between Kubernetes service accounts and cloud identities.

Threat intelligence and incident records:

- MITRE ATT&CK Enterprise and Cloud matrices: T1078.004, T1098.001, T1098.003, T1110, T1136.003, T1528, T1530, T1548.005, T1552.005, T1556.007, T1621, and the group page for APT29 (G0016).
- CISA and NCSC advisory AA24-057A (February 2024) on SVR and APT29 adaptation to cloud access, including service and dormant account targeting, token use, and MFA fatigue.
- United States v. Thompson public case record and the Office of the Comptroller of the Currency enforcement action (August 2020) for the Capital One incident facts used in this file.
- Stratus Red Team ATT&CK coverage matrices and the Cloud Security Alliance ATT&CK for Cloud detection guide, used to cross-check technique-to-log mappings.

Practitioner research and tooling behaviour references (learning indexes only; no text copied, no runtime dependency):

- Rhino Security Labs, AWS IAM privilege escalation methods and mitigation research, the primary catalogue behind the AWS primitive table, as extended by the community pathfinding catalogues and by Cloudsplaining's maintained method list.
- HackTricks Cloud and The Hacker Recipes cloud sections, used as cross-checks for per-provider enumeration and escalation coverage.
- Praetorian and NetSPI published research on Azure RBAC privilege escalation through virtual machines and managed identities.
- Pacu, ScoutSuite, Prowler, CloudFox, and ROADtools public documentation, used as behaviour references for what each tool class reports.

Contradictions resolved in this file: AWS escalation path counts differ between the original Rhino catalogue and later community catalogues because combined paths are split differently, so this file catalogues stable permission primitives instead of a total; descriptions of Azure Contributor as near-administrator conflict with Microsoft's role definition, so the definition governs and every Contributor path names its bridging step; GCP Data Access logging is described inconsistently in secondary sources, so Google's documentation governs (off by default for most services, with BigQuery as a documented exception).



Verified entry points for the primary sources named above
(added so every load-bearing claim can be traced to its publisher):

- AWS — Policy evaluation logic (IAM User Guide). Allow/deny evaluation across identity, resource, boundary, and SCP policies. https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html
- AWS — Permissions boundaries for IAM entities. Ceiling semantics for delegated role creation. https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html
- AWS — Use the Instance Metadata Service to access instance metadata (Amazon EC2). IMDSv2 token requirement and hop-limit settings. https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html
- AWS — CloudTrail User Guide. Management vs data events and event-history retention. https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html
- Microsoft Learn — What is Azure role-based access control (Azure RBAC)?. Role assignments, scopes, and the additive model. https://learn.microsoft.com/en-us/azure/role-based-access-control/overview
- Microsoft Learn — Managed identities for Azure resources. System- and user-assigned identity token acquisition. https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview
- Google Cloud — Service account impersonation. Token Creator flow and delegation chains. https://cloud.google.com/iam/docs/service-account-impersonation
- Google Cloud — Workload Identity Federation. Pools, providers, and attribute conditions replacing keys. https://cloud.google.com/iam/docs/workload-identity-federation
- Google Cloud — Cloud Audit Logs overview. Admin Activity vs Data Access log defaults. https://cloud.google.com/logging/docs/audit
- MITRE ATT&CK — Matrix: Enterprise, Cloud. Cloud-platform technique framing for the IDs cited above. https://attack.mitre.org/matrices/enterprise/cloud/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-cloud - bucket and storage exposure across AWS, GCP and Azure.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_cloud.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py cloud --help
```

Sinopsis: `usage: offensive_cloud [-h] [--provider {s3,gcs,azure}] [--name [NAME ...]] [--timeout TIMEOUT] [--out OUT] [--evidence EVIDENCE] domain`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py cloud target.tld
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py cloud --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--provider {s3,gcs,azure}` | — |
| `--timeout TIMEOUT` | — |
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
