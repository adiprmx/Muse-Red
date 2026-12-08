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

A finding is complete only when the starting principal, the exact policy or
trust statement that enables the step, the demonstrated action, and the
resulting privilege are all recorded. A scanner verdict that a policy "looks
over-privileged" is a lead, not a finding, until the escalation is shown.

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

Record the following before any active step, in the engagement record, and
re-check it whenever the work crosses an account boundary:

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

## Tooling

Work from a terminal with the official cloud CLIs and well-known open-source
assessment frameworks. Install tooling only in the test environment, pin
versions where the engagement requires reproducibility, and keep all output
inside the evidence location agreed in the scope.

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
