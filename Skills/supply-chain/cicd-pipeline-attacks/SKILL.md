---
name: cicd-pipeline-attacks
description: Assess CI/CD pipeline exploitation and secrets exposure in owned pipelines and labs, from trigger to artefact, with evidence and hardening.
---

# CI/CD Pipeline Attacks

Systematically test how an owned pipeline can be abused through its triggers, code, runners, secrets, and artefacts, and prove each path in a lab before claiming it.

## Overview

A CI/CD pipeline is privileged automation. It reads source code,
holds credentials, builds artefacts, signs releases, and deploys
to production, usually with more combined access than any single
developer holds. Whoever influences what the pipeline runs, or
reads what the pipeline knows, inherits that access.

Pipeline attacks cluster around a small set of truths:

- Pipelines execute code from repositories, and repository input is not all equally trusted.
- Triggers fire on events that outsiders can often cause: pull requests, comments, tags, schedules, and webhooks.
- Secrets are injected as environment, files, or masked variables, and masking is a display feature, not a security boundary.
- Runners are computers. Shared, persistent, or self-hosted runners carry state between jobs and between trust levels.
- Caches, artefacts, and logs are storage systems attached to the pipeline, and they leak across runs when scoped loosely.
- Third-party actions, plugins, and reusable workflows are code executed with pipeline privileges.
- The build output is trusted downstream: registries, signing systems, and deployment targets accept what the pipeline emits.

This skill is for owned pipelines and lab pipelines only. Every
technique is exercised against infrastructure the tester owns or
is explicitly authorised to test, with test secrets planted for
the purpose wherever a secret is needed. Real production secrets
are never the test material. If a test would expose a real secret
to prove a point, the test is redesigned until a planted canary
secret proves the same point.

The assessment answers, in order:

1. What can trigger this pipeline, and who can cause each trigger?
2. What code runs, from which source, at which trust level?
3. Which secrets, tokens, and identities are reachable from each job, step, and runner?
4. Where can execution escape its intended job, repository, or environment boundary?
5. What does the pipeline produce, who trusts that output, and can the output be influenced or replaced?
6. Would anyone notice? Which logs and alerts cover each path?

A pipeline finding is only as good as its boundary statement.
"Code execution in CI" is not a finding. "An untrusted pull
request title is interpolated into a shell step in a job holding
a deployment token, on a shared runner" is a finding.

## When to use

Use this skill when:

- A pipeline builds or deploys production artefacts.
- Forks, external contributors, or contractors can open pull requests against a repository with CI.
- Self-hosted runners were introduced or their hosting changed.
- A pipeline holds cloud credentials, signing keys, registry push rights, or deployment tokens.
- Third-party actions, plugins, or reusable workflows are used without pinning or review.
- A new CI platform, or a migration between platforms, is planned or has just completed.
- Secrets handling changed: a new vault, masking setup, or environment protection model.
- Artefacts or caches are shared between repositories or between trust levels.
- An incident, near miss, or suspicious job log suggests pipeline misuse.
- A compliance review asks for evidence about build integrity, separation of duties, or provenance.

Do not use this skill when:

- The pipeline belongs to a third party and no written scope covers it.
- The only available test target is a live production deployment path with no lab equivalent and no approved window.
- The task is stealing real credentials from a running system; that is outside any legitimate pipeline assessment.
- The system in question is a developer workstation or a production server with no pipeline component; use the skill that matches that system instead.

Signals that a pipeline deserves priority review:

| Signal | Why it matters |
| --- | --- |
| Privileged pull request triggers enabled | Untrusted code meets trusted secrets |
| Self-hosted runner on a shared host | State and network access persist between jobs |
| Actions referenced by mutable tag | Supplier code can change under the pipeline |
| Long-lived cloud keys in secrets | One leak becomes standing access |
| Manual approval is a comment or label | Social input becomes a deployment gate |
| Logs downloadable by broad audiences | Masked values and metadata leak quietly |
| Cache shared across branches | A low-trust branch can poison a high-trust build |

## Authorization & scope

Record the target, scope, and permission BEFORE any active step.
No trigger is fired, no test commit is pushed, and no runner is
touched until this section is complete in the engagement notes.

Record, at minimum:

- The authorising owner: pipeline owner, repository owner, and platform administrator where they differ.
- The permission basis: engagement identifier or change ticket.
- The pipelines in scope: platform, organisation, project, repository, and workflow identifiers.
- The environments in scope: lab, staging, or named production pipelines with an approved window.
- The branches, forks, and test repositories that may be used to trigger runs.
- The canary secrets planted for the test: names, owners, and the detection method for each.
- The runners in scope, and whether runner hosts may be inspected or only observed through job behaviour.
- The prohibited actions list, agreed with the owner.
- The deployment boundary: which environments the test must never reach, and the technical block that enforces it.
- The stop condition: any real secret observed, any effect on a production deployment, any out-of-scope pipeline triggered, or any owner instruction to halt.

Hard boundaries for this skill:

- Test owned pipelines and lab pipelines only.
- Use planted canary secrets and test identities. Never use a real production secret as the proof of an extraction path.
- If a real secret appears in evidence unexpectedly, stop, minimise the copy, notify the owner through the agreed channel, and treat rotation as the owner's incident call.
- Never trigger a production deployment as a test step unless the written scope names that deployment and its window.
- Never modify a shared runner host beyond the scope recorded; job-level observation is the default.
- Never use pipeline access gained in a test to reach systems outside the pipeline scope.
- Never leave test branches, tokens, webhooks, or self-hosted runners registered after the test without an owner and a cleanup date.
- Third-party actions and reusable workflows are reviewed as code in scope for reading; exploiting their maintainers' infrastructure is never in scope.

Scope worksheet:

| Field | Value to record before starting |
| --- | --- |
| Engagement identifier | Ticket or letter reference |
| Pipeline owner | Named person or team |
| Platform and organisation | Exact identifiers |
| Repositories in scope | Named individually |
| Workflows in scope | Named individually |
| Trigger methods allowed | Pull request, push, comment, schedule, manual |
| Canary secrets planted | Names and detection method |
| Runners in scope | Hosted pool or named self-hosted runners |
| Deployment boundary | Environments never to reach |
| Test window | Start, end, and timezone |
| Cleanup owner and deadline | Named person and date |

## Workflow

### Phase 1 - Inventory the pipeline estate

1. List every workflow, pipeline definition, and reusable component for the repositories in scope.
2. List every trigger per workflow and the events that fire it.
3. List every runner pool, label, and self-hosted host class.
4. List every secret, variable, and identity available per environment, by name only, never by value.
5. List every third-party action, plugin, image, and reusable workflow, with its current reference style.
6. List every artefact, cache, and log destination.
7. List every deployment target and its approval mechanism.
8. Deliver the inventory to the owner for confirmation.

### Phase 2 - Build the trust map

1. For each trigger, record who can cause it: maintainer, contributor, fork author, anonymous user, scheduler, or external system.
2. For each job, record the trust level of the code it runs.
3. Mark every place untrusted input meets a privileged job.
4. Mark every secret reachable from each job and step.
5. Mark every runner shared between trust levels.
6. Mark every cache and artefact shared between trust levels.
7. Mark every output that a downstream system trusts.
8. Present the map to the owner and agree the test paths.

### Phase 3 - Plant canaries and prepare the lab

1. Create canary secrets with unique, recognisable values that grant nothing real.
2. Register canary detection: log alert, endpoint callback, or vault access alert, as appropriate to the design.
3. Create test branches and, where needed, a test fork under the tester's control within the scoped organisation.
4. Confirm the deployment boundary is technically enforced, not only agreed on paper.
5. Snapshot current pipeline definitions for later diffing.
6. Confirm log access for the tester for the test window.

### Phase 4 - Test trigger and input handling

1. Exercise each in-scope trigger with benign test input.
2. Test event data interpolation: titles, branch names, commit messages, labels, and comment bodies used in shell steps.
3. Test expression evaluation in conditions, names, and paths.
4. Test checkout behaviour for privileged triggers: which ref is checked out, and which code actually executes.
5. Test approval gates: who can approve, and through what action, and whether the gate can be satisfied by the same actor who triggered the run.
6. Record each result against the trust map prediction.

### Phase 5 - Test execution boundaries

1. From a test job, enumerate only what the job itself can see: environment names, mounted paths, metadata endpoints in the lab, and network reachability agreed in scope.
2. Test whether one job can access a different job's files, cache, or artefacts on the same runner.
3. Test runner persistence: whether files or credentials survive between sequential jobs on self-hosted runners in scope.
4. Test container and step isolation claims made by the platform configuration.
5. Test whether a low-trust job can write to a cache or artefact that a high-trust job later consumes.
6. Stop and escalate if a boundary failure reaches outside the lab or the recorded runner scope.

### Phase 6 - Test secrets handling

1. Attempt extraction only of planted canary secrets, through each path the trust map predicts.
2. Test direct printing, encoding transforms, splitting, and log-mask evasion against the canary, in the lab pipeline.
3. Test secrets passed to third-party actions and reusable workflows: which secrets, and whether scoping can reduce them.
4. Test file-based secrets: permissions, lifetime, and cleanup after the job ends.
5. Test token scope: what the job's built-in token can do, from the job, against the scoped repositories only.
6. Test short-lived cloud identity flows where present: audience, subject claims, and repository or environment binding.
7. Record each canary detection event as evidence.

### Phase 7 - Test supply chain and output integrity

1. Test action and image references: mutable tag, branch, and digest or commit pinning behaviour.
2. Test dependency installation inside the pipeline for source control and lockfile enforcement.
3. Test artefact upload permissions: who and what can overwrite an artefact or release asset.
4. Test signing: what identity signs, where the key lives, and whether an unprivileged job can reach the signing step.
5. Test deployment credentials: separation between build-time and deploy-time identities.
6. Verify provenance or attestation output where the platform generates it, and record what it actually attests.

### Phase 8 - Retest controls and clean up

1. Apply the agreed fixes in the lab or scoped pipeline.
2. Re-run each successful test path and record the new result.
3. Confirm fixes did not break legitimate builds.
4. Remove test branches, forks, webhooks, and tokens created for the test.
5. Deregister any test runner and verify it is gone.
6. Rotate any canary secret and confirm detections are closed.
7. If a real secret was observed, confirm the owner's rotation decision is recorded.
8. Close only when evidence, findings, retest, and cleanup are all recorded.

## Techniques

### Trigger and input techniques

| Technique | Target | Lab proof | Primary control |
| --- | --- | --- | --- |
| Privileged pull request trigger abuse | Workflows running on pull request target style events | Test fork runs code with base repository secrets context, canary only | Run untrusted code without secrets, separate privileged job |
| Shell interpolation of event data | Steps embedding titles or branch names in scripts | Canary string appears through crafted title in lab | Pass event data through environment, never inline |
| Expression injection | Workflow expressions in names and conditions | Crafted input alters step behaviour in lab | Validate and allowlist inputs |
| Checkout confusion | Privileged trigger checking out head code | Job executes test fork code in privileged context | Check out the base ref for privileged steps |
| Approval gate bypass | Label, comment, or self-approval gates | Same actor triggers and approves in lab | Separate approver identity and enforced reviewers |
| Schedule and webhook forgery | Cron and external trigger endpoints | Unsigned test request starts a lab run | Authenticate and sign external triggers |

### Execution and runner techniques

| Technique | Target | Lab proof | Primary control |
| --- | --- | --- | --- |
| Shared runner state reuse | Self-hosted persistent runners | File planted by job one is read by job two | Ephemeral, single-use runners |
| Cache poisoning | Branch-scoped or shared caches | Low-trust job entry consumed by high-trust build | Scope caches by trust level and branch protection |
| Artefact tampering | Artefacts passed between jobs | Modified test artefact reaches deploy job | Hash, sign, and verify between jobs |
| Container escape to host context | Privileged containers and mounted sockets | Lab job reaches host-mounted resource in scope | Drop privileges, never mount host sockets |
| Metadata endpoint reachability | Cloud metadata from runner network | Lab job reads non-sensitive metadata identifier | Block metadata or require hardened access mode |
| Network egress abuse | Unrestricted runner egress | Job contacts tester endpoint with canary marker | Egress allowlist for build networks |

### Secrets techniques

| Technique | Target | Lab proof | Primary control |
| --- | --- | --- | --- |
| Direct log printing | Masked secret variables | Canary appears unmasked in lab log | Never print secrets; masking is not a control |
| Encoding evasion | Masking that matches exact strings only | Canary recovered from encoded lab output | Treat any output of a secret value as exposure |
| Secret inheritance | Workflows passing all secrets to reusable workflows | Canary available in called workflow that does not need it | Pass named secrets explicitly, minimum set |
| Third-party action exposure | Actions receiving broad secrets | Canary reachable inside test action context | Scope secrets per step, review action code |
| Token permission abuse | Built-in job token with broad defaults | Token performs write outside its job purpose in scope | Set minimum token permissions per workflow |
| Cloud identity overreach | Federated identity with loose claims | Token from test branch assumes lab role | Bind claims to repository, environment, and ref |
| File secret residue | Credential files on persistent runners | Canary file survives job end on test runner | Ephemeral runners and verified cleanup |

### Platform concepts matrix

| Concept | Hosted model | Self-hosted model | Review focus |
| --- | --- | --- | --- |
| Runner lifecycle | Usually ephemeral per job | Often persistent per host | State between jobs |
| Secret store | Platform vault or external vault | Same, plus host environment | Host-level leakage |
| Network position | Vendor network | Corporate network | Internal reachability |
| Identity | Platform token and federation | Same, plus host identity | Combined privilege |
| Logging | Platform retained | Platform plus host logs | Coverage gaps |
| Maintenance | Vendor patched | Owner patched | Patch and drift risk |

### Output integrity techniques

| Technique | Target | Lab proof | Primary control |
| --- | --- | --- | --- |
| Release asset overwrite | Mutable release or artefact storage | Test asset replaced after publication | Immutable artefacts and separated upload rights |
| Tag or version confusion | Mutable image or package tags | Test build resolves a replaced tag | Digest pinning and immutable tags |
| Signing key reachability | Signing step in a general build job | Lab job invokes signing path without approval | Isolated signing job with gated identity |
| Provenance forgery | Attestation generated from job claims | Attestation reflects attacker-influenced lab input | Generate provenance from verified platform data |
| Deployment credential reuse | One identity for build and deploy | Build job uses deploy identity in lab | Separate identities per stage |

## Tooling

Tooling is described by category and concept. Use the CI
platform's own interfaces and your organisation's standard
clients; do not rely on memorised local paths.

Core categories:

- Pipeline definition review: structured reading of workflow files, reusable components, and platform settings exports.
- Platform CLI and API: the CI platform's official client, used with a test identity scoped to the engagement.
- Log and audit access: job logs, platform audit logs, vault access logs, and cloud identity logs for correlation.
- Canary infrastructure: planted secrets, a tester endpoint for callback detection, and alerting on canary use.
- Test source control: test branches and a test fork owned by the engagement, inside the scoped organisation.
- Runner inspection: the platform's runner administration view, plus host inspection only where scope explicitly allows it.
- Policy and lint tooling: workflow linters and policy checks for token permissions, pinning, and trigger configuration, used as review aids, never as substitutes for tested proof.
- SBOM and provenance viewers: tools that show what the build attests about its inputs and outputs.

Concepts to be fluent in before testing:

| Concept | Why it matters |
| --- | --- |
| Trigger privilege model | The same event can run in two trust contexts |
| Expression language evaluation | Input becomes code in more places than scripts |
| Masking versus redaction | Display masking never made a value safe to print |
| Token permission defaults | Defaults are usually broader than any one job needs |
| Federated identity claims | Loose claims turn any branch into a cloud role |
| Cache key design | Keys decide which trust levels share state |
| Artefact retention and access | Artefacts are a distribution channel |
| Environment protection rules | Gates only work if the platform enforces them |

Operating rules for tooling:

- Use a dedicated test identity with the minimum platform role that can perform the test.
- Prefer the platform's audit log over job logs for who did what; job logs show only what the job chose to print.
- Keep canary values out of tickets and chat; reference canaries by name.
- Never run a pipeline scanner against an organisation you are not scoped for; inventory comes from the owner.
- Preserve original workflow files before any test modification, and diff against them at cleanup.

## Evidence & reporting

Use the chain: Evidence -> Finding -> Path.

Evidence: preserved, timestamped, and minimally copied.

- The workflow definition version that ran, with its commit or configuration identifier.
- The trigger event record: actor, event type, and input values used in the test.
- Job logs showing the test behaviour, with canary names visible and real values never copied.
- Canary detection records correlated by time and run identifier.
- Platform audit log entries for approvals, secret access, and configuration changes during the test.
- Runner identifiers and job placement records.
- Artefact hashes before and after integrity tests.
- Screenshots only as a supplement to logs.

Finding: stated as a boundary failure, not a vibe.

- Which actor class can reach which capability.
- Which secret class, token, or identity is exposed, proven with a canary.
- Which runner, cache, or artefact boundary failed.
- Which output a downstream system trusts without verification.
- The business consequence in one plain sentence.
- An explicit statement of what was not tested.

Path: the route in, and the route to closure.

- The attack path: trigger, code or input, job, privilege, and impact, step by step.
- The remediation path: the specific configuration, permission, or architecture change per step.
- The retest path: the exact test that must now fail.

Report structure:

1. Scope and authorisation summary.
2. Pipeline inventory and trust map.
3. Test cases and outcomes, one row per path.
4. Findings, each tied to evidence identifiers.
5. Secrets findings stated by name and class, never by value.
6. Output integrity and provenance results.
7. Retest results after fixes.
8. Cleanup confirmation.
9. Residual risk and monitoring recommendations.

Severity guidance:

| Situation | Suggested severity |
| --- | --- |
| Untrusted contributor path reaches deployment identity | Critical |
| Canary secret extractable by a low-trust trigger | Critical |
| Built-in token can write outside its repository purpose | High |
| Cache poisoning across trust levels proven in lab | High |
| Mutable action references in a privileged workflow | Medium, higher with broad secrets present |
| Verbose logs expose non-sensitive internal metadata | Low |
| Pinning, least privilege, and gates all retested clean | Informational |

Never paste a real secret value into a report, a ticket, or a
chat message. If a value must be identified, use the secret's
name, its store location, and a partial fingerprint supplied by
the vault, and let the owner perform rotation.

## Defence notes

Design pipelines so untrusted input and privileged execution
never share a job:

- Split workflows by trust: untrusted code runs with no secrets and a read-only token; privileged steps run separately on reviewed refs.
- Never interpolate event data into shell. Pass it through environment variables and treat it as data.
- Check out the code you intend to run, and make privileged triggers prove which ref executed.
- Set the built-in token to minimum permissions per workflow, defaulting to read-only.
- Replace long-lived cloud keys with short-lived federated identity, bound tightly to repository, environment, and ref.
- Plant canary secrets permanently and alert on any use; a canary that fires in normal operations means the boundary already failed.
- Pin actions, images, and reusable workflows to full commit or digest references, and review updates like dependency upgrades.
- Pass secrets to reusable workflows and steps by name, in the minimum set, never by inheritance of the whole store.
- Use ephemeral single-use runners. Where self-hosted runners must persist, isolate them by trust level and treat the host as production infrastructure.
- Scope caches by branch protection and trust level; never let a fork build write a cache a release build reads.
- Verify artefact integrity between jobs with hashes or signatures, and make release artefacts immutable.
- Isolate signing and deployment into gated jobs with their own identities, unreachable from build steps.
- Require enforced reviewers for environment approvals, and forbid the triggering actor from approving their own run.
- Restrict runner network egress to the destinations the build needs, and block cloud metadata endpoints or harden them.
- Retain audit logs centrally and alert on secret access, workflow changes on protected branches, and runner changes.
- Protect the workflow files themselves: changes to pipeline definitions deserve the same review as production code.
- Scan pipeline definitions in review with policy checks for privileged triggers, broad tokens, and unpinned actions.
- Rehearse secret rotation. A pipeline secret that cannot be rotated quickly will not be rotated during an incident.

Layered control summary:

| Layer | Control | Failure it prevents |
| --- | --- | --- |
| Trigger | Trust-split workflows | Untrusted code meeting secrets |
| Input | Data-only handling of event fields | Command and expression injection |
| Identity | Least-privilege tokens and federation | Standing broad access from one leak |
| Runner | Ephemeral, isolated runners | Cross-job and cross-trust contamination |
| Storage | Scoped caches, verified artefacts | Poisoning between runs |
| Supply chain | Pinning and review | Silent supplier code changes |
| Output | Isolated signing, immutable artefacts | Trusted output replaced or forged |
| Detection | Audit logs and canaries | Silent, long-lived misuse |

## Common mistakes

- Testing with a real production secret because a canary felt like extra work. The canary is the professional method.
- Claiming a pipeline is exploitable from a configuration reading alone, without a lab proof against the trust map.
- Triggering a production deployment to prove a gate is weak.
- Forgetting fork and comment triggers while reviewing only push triggers.
- Reviewing workflow files but not platform-level settings, where defaults for tokens and approvals actually live.
- Treating log masking as a secrets control.
- Testing secret extraction but never testing what the job token itself can do.
- Leaving test forks, branches, webhooks, or runners behind.
- Copying a real secret into evidence while documenting a leak.
- Fixing one workflow and declaring the estate fixed, while reusable workflows carry the same flaw everywhere.
- Ignoring caches and artefacts because they are not code.
- Assuming hosted runners and self-hosted runners share a threat model.
- Reporting "CI compromised" without the actor, path, and boundary that make the finding actionable.
- Skipping the retest, or retesting a different path than the one that originally succeeded.
- Letting the test identity keep its platform role after the engagement closes.

## Self-check

Before closing a CI/CD pipeline assessment, confirm each item:

- [ ] Target, scope, and permission were recorded before any active step.
- [ ] Every pipeline, trigger, and runner tested is in scope.
- [ ] All secret extraction was proven with planted canaries.
- [ ] No real secret value appears in any evidence or report.
- [ ] Any unexpectedly observed real secret was escalated to the owner through the agreed channel.
- [ ] No production deployment was triggered outside the named scope and window.
- [ ] Each finding names the actor, path, boundary, and impact.
- [ ] Trigger, input, runner, cache, artefact, and output paths were each considered against the trust map.
- [ ] Token permissions and federated identity claims were tested, not only read.
- [ ] Third-party actions and reusable workflows were inventoried with their reference styles.
- [ ] Fixes were retested on the same paths that succeeded.
- [ ] Test branches, forks, webhooks, tokens, and runners are removed or have an owner and cleanup date.
- [ ] The report follows Evidence -> Finding -> Path.
- [ ] Cleanup and the owner's rotation decisions are recorded.
- [ ] The owner has confirmed closure in writing.

If any box cannot be ticked, the assessment is not finished.
Finish the missing step, or state the gap plainly in the report.
