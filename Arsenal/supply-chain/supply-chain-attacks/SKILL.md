---
name: supply-chain-attacks
description: Assess software supply chain attacks including dependency confusion, build integrity failures, and SBOM and SCA gaps, with evidence-based testing and remediation paths.
---
# Supply Chain Attacks
Test how an attacker could enter through dependencies, build systems, and distribution, and prove whether integrity controls would stop them.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
A supply chain attack does not start by breaking the application.
It starts by becoming part of the application.
The attacker poisons, replaces, or impersonates something the
project already trusts: a package, a maintainer account, a build
step, a base image, an action, an update channel, or an artifact.
The victim then downloads, builds, signs, and ships the compromise
using its own legitimate pipeline.
That is why supply chain work is different from ordinary scanning.
A vulnerability in a dependency is a defect in code you chose.
A supply chain attack is a failure in how you chose, verified,
built, and distributed that code in the first place.
This skill covers the attack side of that distinction:
dependency confusion, typosquatting, compromised packages and
maintainer accounts, malicious build steps and CI actions,
artifact substitution, unsigned or unverifiable releases, and
weak provenance.
It also covers the measurement side: software bills of materials
(SBOM), software composition analysis (SCA), reachability, and
build integrity frameworks such as in-toto and SLSA-style provenance.
The goal is never to poison a real public registry or a real
user's build. All active tests run in scope: against the target's
own private namespaces, test registries, isolated build tenants,
or deliberately planted canary packages owned by the engagement.
A good assessment answers four questions with evidence:
1. Could an attacker get malicious code into the dependency graph?
2. Could they get it executed during install, build, or update?
3. Would any control detect, block, or attribute that event?
4. If the artifact shipped, could anyone prove where it came from?
> **The principle:** If the answer to the last question is no, the organization does not have a supply chain incident response problem later. It has one now, before anything has happened.

Core vocabulary used throughout:
- Dependency confusion: a build resolves a private package name
  from a public registry because the name, version, or resolver
  priority makes the public source win.
- Typosquat: a public package whose name imitates a legitimate one.
- Dependency graph: direct dependencies plus every transitive
  dependency they pull in, resolved to exact versions.
- SBOM: a machine-readable inventory of components in an artifact,
  commonly in SPDX or CycloneDX format.
- SCA: analysis of that inventory against vulnerability, licence,
  and policy data.
- Provenance: a signed statement of what built an artifact, from
  what sources, by which builder, and when.
- Build integrity: the property that the shipped artifact is
  exactly what the reviewed source and locked inputs produce.

## When to use
Use this skill when:
- An organization builds software from third-party dependencies
  in any language ecosystem and wants its intake tested.
- Private packages exist alongside public registries, which is
  the precondition for dependency confusion.
- A CI or CD pipeline builds, signs, or publishes artifacts and
  its integrity has never been tested end to end.
- An SBOM exists, or is claimed to exist, and its accuracy and
  usefulness need verification rather than assumption.
- SCA results are produced but nobody knows which findings are
  reachable, prioritized, or acted on.
- A release process involves base images, third-party actions,
  plugins, install scripts, or update channels.
- A supplier, vendor product, or acquired codebase needs its
  supply chain posture assessed before trust is extended.
- An incident or near miss involved a package, build, or artifact
  and the entry route needs to be reconstructed.

Typical engagements:
- Dependency confusion test against a private namespace using a
  harmless canary package owned by the engagement.
- Build integrity review: rebuild from locked inputs and compare
  against the shipped artifact.
- SBOM accuracy test: compare generated SBOM against the resolved
  dependency graph and the contents of the shipped container image.
- SCA triage review: sample findings and verify reachability,
  exploitability context, and remediation state.
- CI pipeline assessment: actions and steps pinned or floating,
  secrets exposed to build steps, and isolation between jobs.
- Registry and repository configuration review: resolver order,
  namespace controls, and publish permissions.

Do not use this skill to:
- Publish a malicious or deceptive package to a public registry
  under a name intended to trap unrelated third parties.
- Compromise a real maintainer account or a real open source project.
- Insert code into a production build that reaches real users.
- Test a supplier's systems without that supplier in scope.
- Exfiltrate secrets found in a pipeline beyond the minimum
  evidence needed, or use them outside the engagement.
When a real compromise is discovered mid-assessment, stop active
testing on that path, preserve evidence, and escalate at once.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step.
> No canary is published, no build is triggered, and no registry
> configuration is probed until this section is complete.

Record the following before any active step:
| Field | What to record |
|---|---|
| Sponsor | Name, role, and organization authorizing the assessment |
| Target systems | Repositories, pipelines, registries, and artifacts in scope |
| Ecosystems | Languages and package ecosystems covered, for example npm, PyPI, Maven, Go, containers |
| Private namespaces | Internal package names and scopes that may be tested |
| Canary rule | Canary packages are harmless, clearly owned, and removed after the test |
| Test registry | Isolated or private registry used for active resolution tests |
| Build access | Which pipelines may be triggered, observed, or only read |
| Artifact access | Which artifacts may be downloaded, rebuilt, and compared |
| Publish rule | What, if anything, may be published, where, and by whom |
| Prohibited actions | No public poisoning, no real user impact, no maintainer targeting |
| Secrets handling | How exposed secrets are evidenced, redacted, and reported |
| Window | Dates and hours for active build or resolution tests |
| Owners | Pipeline, registry, and application owners and their contacts |
| Stop conditions | Real compromise found, production impact, scope dispute |
| Cleanup | Canary removal, test branch deletion, token revocation |
| Data handling | Where SBOMs, logs, and graphs are stored and for how long |

Scope rules:
1. Active resolution tests use engagement-owned canary packages
   whose only behaviour is to record that resolution happened,
   for example by a controlled build log marker. No payload,
   no persistence, no credential access.
2. A canary version number strategy must be agreed in advance.
   Inflated versions are exactly what make confusion work, so
   their use is limited to the named private namespace test.
3. Never test confusion against names belonging to third parties.
   Only the sponsor's own private names are eligible.
4. Build triggers stay within agreed pipelines and windows.
   A test that degrades a shared build fleet is out of scope
   in effect, even if the pipeline was in scope on paper.
5. Secrets discovered in pipelines, logs, or packages are
   evidence of exposure, not engagement credentials. Record
   their presence and location, redact values in reports, and
   notify the owner through the sponsor immediately.
6. Third-party maintainer accounts, public project infrastructure,
   and public registry abuse channels are never targets.
7. Cleanup is part of the test, not an afterthought: canaries,
   test tags, test branches, and temporary tokens are removed
   and the removal is verified and logged.

## Workflow

```mermaid
flowchart TD
    A["1 · Intake and authorization"] --> B["2 · Inventory and mapping"] --> C["3 · Resolver and registry analysis"] --> D["4 · Canary dependency confusion test"] --> E["5 · Build integrity assessment"] --> F["6 · Pipeline assessment"] --> G["7 · SBOM and SCA verification"] --> H["8 · Package and update channel review"] --> I["9 · Reporting and closure"]
```
Work through these phases in order.
Later phases depend on the inventory built in the early ones.

### Phase 1 - Intake and authorization
1. Complete the authorization and scope record in full.
2. Identify pipeline, registry, and application owners.
3. Agree canary rules, test registry, window, and cleanup duties.
4. Confirm which systems are read-only and which may be triggered.
5. Record stop conditions and the real-compromise escalation route.

### Phase 2 - Inventory and mapping
1. Enumerate repositories, services, and published artifacts.
2. For each artifact, record its build pipeline and registry.
3. Collect existing SBOMs, lockfiles, and dependency manifests.
4. Map direct and transitive dependencies per artifact.
5. Map private package names, scopes, and namespaces.
6. Map external inputs beyond packages: base images, CI actions,
   plugins, install scripts, code generators, and update feeds.
7. Record where no inventory exists; absence is a finding input.

### Phase 3 - Resolver and registry analysis
1. Determine resolver order for each ecosystem in use.
2. Check whether private names can resolve from public sources.
3. Check namespace and scope protections on internal registries.
4. Check version selection behaviour: latest, floating ranges,
   and lockfile enforcement in CI versus local builds.
5. Check whether lockfiles are committed, reviewed, and required.
6. Design the canary confusion test for each eligible namespace.

### Phase 4 - Canary dependency confusion test
1. Create the harmless canary in the agreed test location.
2. Trigger the in-scope build or resolution in the agreed window.
3. Record which source won, which version resolved, and where
   the canary marker appears in build logs.
4. Confirm no production artifact consumed the canary.
5. Remove the canary and verify removal.
6. Repeat only for namespaces separately agreed in scope.
7. If resolution reached a real production path, stop and escalate.

### Phase 5 - Build integrity assessment
1. Select a shipped artifact and obtain its claimed source,
   lockfiles, and build definition.
2. Rebuild in an isolated environment from locked inputs.
3. Compare hashes and, where hashes differ, compare contents.
4. Investigate differences: timestamps, embedded paths, floating
   dependencies, unpinned tools, or network-fetched inputs.
5. Check provenance: is there a signed attestation, does it verify,
   and does it match the artifact and its materials?
6. Check signing: what is signed, with what key, stored where,
   and verified at which later step, if any.
7. Record whether a substituted artifact would be detected at
   publish, deploy, or install time.

### Phase 6 - Pipeline assessment
1. Review pipeline definitions for third-party actions and steps.
2. Check pinning: immutable commit or digest versus floating tag.
3. Check permissions per job: least privilege or broad token.
4. Check secret availability: which steps and pull request types
   can reach which secrets.
5. Check isolation: shared runners, caches, and workspaces that
   let one job influence another.
6. Check cache poisoning routes: who can write to build caches
   that later trusted builds consume.
7. Check artifact promotion: what moves an artifact from build
   to release, and what verification gates that move.

### Phase 7 - SBOM and SCA verification
1. Generate an SBOM independently for a sample artifact.
2. Compare it field by field with the provided SBOM, if any.
3. Check completeness: transitive components, OS packages in
   images, and components installed by scripts.
4. Check accuracy: versions, suppliers, hashes, and licences.
5. Run SCA over the verified inventory and collect findings.
6. Sample high-severity findings and assess reachability:
   is the component present, is the vulnerable function used,
   is the artifact exposed in a way that reaches it?
7. Check the triage record: are findings owned, dated, and
   either remediated, mitigated, or formally accepted?

### Phase 8 - Package and update channel review
1. Review install-time code execution: install scripts, hooks,
   and post-install steps in critical dependencies.
2. Review maintainer and publish controls for first-party packages:
   multi-factor authentication, publish tokens, and reviewer rules.
3. Review update mechanisms for shipped software: signature
   verification, downgrade protection, and channel authentication.
4. Review base image intake: source, pinning, scanning, and refresh.
5. Note abandoned or single-maintainer critical dependencies as
   continuity risks, without targeting those maintainers.

### Phase 9 - Reporting and closure
1. Report each issue as Evidence -> Finding -> Path.
2. Separate "attacker can enter" findings from "defect present"
   findings; they need different owners and fixes.
3. Verify cleanup: canaries removed, tokens revoked, branches deleted.
4. Hand over the verified inventory and SBOM comparison as artefacts.
5. Agree retest points for confusion, provenance, and pinning fixes.
6. Close only after the sponsor confirms cleanup and evidence storage.

## Techniques
Each technique states the attack idea, the precondition that
makes it possible, and the control whose presence defeats it.

### Dependency intake attacks
| Technique | How it works | Precondition | Defeating control |
|---|---|---|---|
| Dependency confusion | Private name resolves from a public registry at a higher version | Private name not reserved or resolver prefers public source | Namespace reservation, resolver order private-first, scoped registry mapping |
| Typosquatting | Developer or build selects a lookalike package name | Manual name entry, no allow-list or review | Lockfiles, dependency review on change, name verification |
| Dependency hijack via range | Floating range pulls a new malicious release automatically | No lockfile enforcement in CI | Committed lockfiles built with frozen or immutable install mode |
| Transitive surprise | A direct dependency adds or changes a transitive one unnoticed | Graph not reviewed on update | Graph diff in pull requests, SBOM diff per release |
| Install script execution | Malicious code runs during package installation | Ecosystem allows install hooks and build runs them | Disable scripts where possible, allow-list, sandboxed installs |
| Manifest versus lockfile drift | Build resolves differently from what was reviewed | CI ignores or regenerates the lockfile | CI fails when lockfile and manifest disagree |
| Abandoned package takeover risk | Unmaintained critical package changes hands or lapses | No monitoring of maintainer or ownership changes | Ownership change alerts, vendoring or forking critical components |
| Malicious pull request dependency | A contribution adds a dependency that is itself the payload | Dependency additions are not reviewed as code | Treat manifest changes as high-risk code changes |

### Registry and resolver weaknesses
| Weakness | Evidence to seek | Impact |
|---|---|---|
| Public source listed before private | Resolver configuration order | Confusion succeeds even with correct private publishing |
| No scope-to-registry mapping | Names from any scope can resolve anywhere | Any private name is exposable to public collision |
| Version inflation wins | Resolver picks highest version across sources | Attacker needs only a higher number, not access |
| Missing lockfile in a service | Fresh resolution on every build | Build is non-repeatable and silently changeable |
| Credentials in package configuration | Tokens present in repo or CI files | Registry publish or read access is compromised |
| Publish rights too broad | Many identities can publish release packages | One phished account becomes a release compromise |
| No yank or rollback plan | Team cannot describe removing a bad release | A bad artifact stays installable during an incident |

### Build and pipeline attacks
| Technique | How it works | Precondition | Defeating control |
|---|---|---|---|
| Floating action or step | A tag is repointed to malicious code that runs with pipeline secrets | Actions pinned by tag or not at all | Pin to full commit SHA or digest, update deliberately |
| Pull request pipeline abuse | Untrusted code executes in a context that holds secrets | Trigger design exposes secrets to fork or PR code | Separate untrusted build from secret-bearing jobs |
| Cache poisoning | Attacker writes a cache entry a trusted build later restores | Shared cache writable from untrusted jobs | Cache isolation by trust level, cache key discipline |
| Runner contamination | One job leaves state, tools, or credentials for the next | Shared or persistent runners without reset | Ephemeral runners, job isolation, workspace cleanup |
| Build parameter injection | Untrusted input reaches shell steps in the pipeline definition | Inputs interpolated into commands | Parameterize steps, validate inputs, avoid shell interpolation |
| Artifact substitution | Artifact is swapped between build and publish or deploy | No hash or signature verification at promotion | Signed provenance verified at promotion and deploy |
| Signing key exposure | Key is reachable from ordinary build steps | Key stored with broad pipeline access | Isolated signing step, hardware or managed key, short-lived credentials |
| Log secret leakage | Build prints environment or configuration containing secrets | Verbose logging with secrets in scope | Secret masking, log review, minimal secret scope per step |

### Artifact and distribution attacks
| Technique | How it works | Precondition | Defeating control |
|---|---|---|---|
| Unsigned release | Anyone with distribution access can replace the file | No signature, or signature never verified | Sign releases and verify before install or deploy |
| Provenance forgery risk | Attestation can be produced by an untrusted builder | Builder identity is not constrained | Trusted builder identities, verified attestation policy |
| Update channel downgrade | Client accepts an older, vulnerable signed version | No version monotonicity check | Downgrade protection and minimum version policy |
| Mirror or CDN substitution | Copy served from distribution differs from origin artifact | No end-to-end hash verification by the consumer | Published hashes, consumer verification, transparency where available |
| Base image replacement | Floating image tag resolves to a different image | Images referenced by tag only | Pin images by digest, verify and refresh deliberately |
| Container layer surprise | Shipped image contains components absent from source SBOM | SBOM generated from source only, not the image | Generate SBOM from the final image and compare |

### SBOM and SCA failure modes
| Failure mode | What it looks like | Why it matters |
|---|---|---|
| SBOM from manifest only | Lists declared dependencies, misses image and script-installed components | Inventory understates the real attack surface |
| SBOM generated but never compared | File exists for compliance, nobody diffs releases | Substitution and surprise components pass unnoticed |
| SCA without reachability | Hundreds of findings, no prioritization signal | Teams ignore the report, real exposure waits in the queue |
| SCA without ownership | Findings have no owner or due date | Nothing is remediated, the scan becomes decoration |
| Licence data absent | SBOM lacks licence fields | Legal exposure is invisible until procurement or audit |
| Vulnerability data stale | Matching uses an old database snapshot | Newly disclosed issues in shipped artifacts are missed |
| Suppression without expiry | Findings are muted permanently with no review date | Accepted risk quietly becomes forgotten risk |

## Tooling
> [!TIP]
> Tooling is described by category and terminal habit.
> Choose specific products in the sponsor's environment and
> record versions used, because results vary by version and data feed.

### SBOM generation concepts
| Category | Purpose | Notes |
|---|---|---|
| Source SBOM generator | Builds inventory from manifests and lockfiles | Fast, but misses what the build actually assembled |
| Build-time SBOM generator | Captures components as the build resolves them | Closer to truth; needs pipeline integration |
| Image SBOM generator | Inventories the final container image including OS packages | The reference for what actually ships |
| Binary analysis generator | Infers components in an artifact without source | Useful for supplier and acquired software |
| Format conversion | Converts between SPDX and CycloneDX | Verify no fields are lost in conversion |

### SCA and vulnerability matching concepts
| Category | Purpose | Notes |
|---|---|---|
| Vulnerability scanner for dependencies | Matches inventory against advisory databases | Record database date; stale data understates risk |
| Reachability analysis | Checks whether vulnerable code is plausibly invoked | Reduces noise; sampling should verify its claims |
| Licence scanner | Identifies licence obligations and conflicts | Needs the accurate SBOM to be meaningful |
| Policy engine | Fails builds on defined component rules | Rules need owners and an exception process |
| Continuous monitoring | Re-matches shipped SBOMs when new advisories land | A release safe in January may be exposed in March |

### Build integrity concepts
| Category | Purpose | Notes |
|---|---|---|
| Reproducible build tooling | Rebuilds from locked inputs for comparison | Differences must be explained, not waved away |
| Signing tools | Sign artifacts and attestations | Key custody matters more than the algorithm |
| Provenance frameworks | Describe builder, source, and materials in a verifiable form | SLSA-style levels give a maturity language |
| Attestation verification | Checks provenance at promotion or deploy | Verification that nothing enforces is observation only |
| Transparency logs | Provide an append-only record of signatures | Useful for detecting unauthorized signing |

### Terminal habits
- Resolve and freeze the graph before judging it: use the
  ecosystem's lockfile or list command to print the full resolved
  tree, and save that output as engagement evidence.
- Count the graph honestly: total components, direct versus
  transitive ratio, and number of distinct suppliers.
- Hash every artifact examined: `sha256sum artifact` output is
  recorded beside the artifact identifier and source.
- Compare rebuilds mechanically: hash first, then a recursive
  content diff when hashes differ, and classify each difference.
- Inspect package metadata before executing anything: name,
  version, publisher, publish date, scripts, and file listing
  can all be read without installing the package.
- Never run an install from an untrusted or canary package outside
  the isolated test environment; install is code execution.
- Extract archives and images for inspection rather than running
  them: list contents, then read the files that matter.
- Keep downloaded packages, SBOMs, and graphs in an engagement
  directory with a manifest of where each item came from.
- Record tool versions and database dates in every scan output;
  an undated clean result is not evidence.
- Treat any secret printed by a tool as an incident input:
  stop, redact local copies, and notify through the sponsor.

### Ecosystem checks worth scripting
| Check | What a small script can verify |
|---|---|
| Floating reference sweep | Pipeline and image files contain no tag-only references |
| Lockfile presence | Every service has a committed lockfile where the ecosystem supports one |
| SBOM diff | Component changes between two releases are listed for review |
| Pinning audit | Actions and images resolve to SHA or digest pins |
| Licence summary | SBOM licence fields aggregate into a review list |
| Age and maintenance flags | Components unmaintained for a defined period are listed |

## Evidence & reporting
Use the chain: Evidence -> Finding -> Path.
Evidence is the log, graph, hash, or configuration observed.
A finding states what that evidence lets an attacker do, or
what it prevents the organization from proving.
A path is the specific fix, its owner, and how it will be retested.

### Evidence standards
- A confusion result is evidenced by resolver logs and the canary
  marker in the in-scope build, not by assertion.
- A build integrity result is evidenced by two hashes and, when
  they differ, a classified list of content differences.
- An SBOM accuracy result is evidenced by a component-level diff
  between the provided SBOM and the independently generated one.
- An SCA result is evidenced with tool version, database date,
  the verified inventory used, and the reachability sample.
- Configuration findings quote the setting and its location with
  secrets redacted.
- Screenshots are supporting evidence only; primary evidence is
  machine-readable: logs, graphs, SBOMs, and hashes.
- Negative results are reported with the same care: "confusion
  was attempted for these namespaces, under these resolver
  settings, and private resolution won" is a real result.

### Example findings
| Evidence | Finding | Path |
|---|---|---|
| Canary version of an internal package resolved from the public source in the test build log | Any publisher could place code under this private name and have it built | Reserve the namespace, map the scope to the private registry only, retest confusion before closure |
| Rebuild hash differs from shipped hash; diff shows a floating tool version fetched at build time | The shipped artifact cannot be reproduced or fully attributed | Pin the tool by digest, record it in provenance, rebuild and compare again |
| Image SBOM contains 42 components absent from the provided source SBOM | Inventory used for SCA understates shipped attack surface | Generate SBOM from the final image in the pipeline and gate releases on its diff |
| 18 pipeline actions are pinned by tag, 2 hold release secrets | A repointed tag could execute with release capability | Pin all actions to full SHA, split secret-bearing jobs, add update review |
| High-severity SCA finding is in a component whose vulnerable function is not called, verified by sampling | Risk is lower than raw severity suggests, but the component is still unused weight | Remove the unused dependency, keep reachability notes for the remainder |

### Report structure
1. Engagement summary: sponsor, artifacts, pipelines, window.
2. Authorization summary: canary rules, test registry, cleanup.
3. Inventory: artifacts, graphs, private namespaces, external inputs.
4. Confusion test results per namespace, with resolver evidence.
5. Build integrity results: rebuild comparisons and provenance.
6. Pipeline results: pinning, permissions, secrets, isolation.
7. SBOM and SCA results: accuracy diff, findings, reachability.
8. Findings in Evidence -> Finding -> Path form, ordered by
   attacker leverage, not by raw scanner severity alone.
9. Cleanup confirmation and evidence storage statement.
10. Appendix: graphs, SBOM diffs, hashes, tool versions, data dates.

### Prioritization guidance
- Entry findings outrank defect findings: a route that lets an
  attacker add code beats a known vulnerability in existing code.
- Reachable, internet-facing exposure outranks theoretical exposure.
- Integrity absences are systemic: no provenance on one artifact
  usually means no provenance on all of them; say so with evidence.
- Quantify blast radius: how many artifacts share the pipeline,
  registry setting, or base image behind a single finding?

## Defence notes
Defence should make the attack boring: hard to enter, easy to
detect, and provable after the fact.

Dependency intake defences:
- Reserve private namespaces and scopes on public registries
  where the ecosystem supports it, even if nothing public is
  ever published under them.
- Map every private scope to its private registry explicitly and
  make public resolution of private names impossible by design.
- Commit lockfiles, require them in CI, and fail builds that
  would change them silently.
- Review dependency additions and updates as code changes,
  including transitive graph diffs.
- Minimize dependencies; every component is a supplier.
- Disable install scripts by default where the ecosystem allows,
  and allow-list the exceptions.

Build defences:
| Defence | Effect |
|---|---|
| Pin actions and images to SHA or digest | Removes silent repointing |
| Ephemeral, isolated builders | Stops cross-job and cross-build contamination |
| Least-privilege job tokens | Limits what a compromised step can reach |
| Secrets only in jobs that need them | Untrusted code never meets release credentials |
| Signed provenance at build time | Makes origin provable later |
| Verification at promotion and deploy | Converts provenance from record to control |
| Protected release branches and tags | Prevents casual or malicious release redefinition |

Distribution and runtime defences:
- Sign releases and publish hashes through a separate channel.
- Verify signatures and provenance before install and deploy,
  and fail closed when verification fails.
- Build SBOMs from the final artifact, store them with the
  release, and monitor them against new advisories continuously.
- Protect update channels with downgrade resistance and
  authenticated delivery.
- Maintain a tested rollback and yank procedure before it is needed.
- Practise the compromised-package play: revoke tokens, remove
  the artifact, identify consumers from the SBOM, rebuild clean.

Supplier defences:
- Ask suppliers for an SBOM and provenance for the exact version
  delivered, and verify them on receipt rather than filing them.
- Contract for notification when a supplier's build or signing
  environment is compromised.
- Reassess on version change; trust attaches to an artifact,
  not to a logo.

## Common mistakes
| Mistake | Why it matters | Correct approach |
|---|---|---|
| Scanning without an accurate inventory | SCA over a wrong SBOM produces confident nonsense | Verify the SBOM against the final artifact first |
| Treating every SCA finding as equal | Teams drown and ignore the report entirely | Add reachability, exposure, and ownership triage |
| Testing confusion with a real payload | Turns a controlled test into an actual compromise | Harmless canary, agreed namespace, verified cleanup |
| Publishing a canary to trap the public | Harms unrelated third parties and breaks authorization | Engagement-owned names in agreed test locations only |
| Pinning by tag and calling it pinning | Tags move; the reference is still floating | Pin to full commit SHA or content digest |
| Signing artifacts nobody verifies | Cost without control; substitution still succeeds | Verify at promotion, deploy, and install, failing closed |
| Generating the SBOM from source for a shipped image | Misses OS and layer components entirely | Generate from the final image and diff the two |
| Leaving pipeline secrets available to all jobs | One weak step owns the release process | Scope secrets per job and per trigger type |
| Ignoring transitive dependencies | Most of the graph is transitive, and so is most risk | Graph and SBOM diffs on every dependency change |
| Reporting severity without entry analysis | Fixes defects while the door stays open | Order findings by attacker leverage |
| Forgetting cleanup of canaries and tokens | Test artefacts become real attack surface | Cleanup is a workflow phase with verification |
| Accepting supplier SBOMs unverified | A wrong or stale file becomes the record of truth | Regenerate or sample-verify on receipt |

## Attack surface taxonomy across the build lifecycle
Every supply chain attack lands at a specific lifecycle stage,
and the stage determines both the blast radius and the control
that would have stopped it. Assessors should map every finding
to one stage and resist describing the whole pipeline as
generically "insecure": a source-stage weakness and a
distribution-stage weakness need different owners, different
evidence, and different fixes.

| Stage | Trusted assets at this stage | Representative attack classes |
|---|---|---|
| Source | Maintainer identities, repository settings, review process, commit history | Account takeover, malicious commit, review bypass, tag or branch redefinition |
| Dependencies | Manifests, lockfiles, resolver configuration, registry accounts | Confusion, typosquatting, hijacked release, malicious transitive component |
| Build | Build definitions, CI actions, runners, caches, build-time secrets | Compromised build step, cache poisoning, runner contamination, secret exfiltration |
| Publish | Signing keys, provenance generation, registry publish rights, release process | Artifact substitution before signing, stolen publish token, forged provenance |
| Distribute | Mirrors, CDNs, update channels, package indexes, installers | Mirror substitution, update downgrade, unsigned installer replacement |

Two properties make stage mapping useful in a report:
- Trust inheritance: each stage trusts the output of the stage
  before it. A build system faithfully builds a poisoned source
  tree, and a signer faithfully signs a substituted artifact.
  Integrity controls therefore belong at stage boundaries,
  where output is verified before the next stage consumes it.
- Detection asymmetry: the earlier the stage, the fewer
  independent records exist. A distribution substitution can be
  caught by any consumer comparing hashes; a source-stage
  compromise inside a trusted repository may leave no record
  outside that repository at all.

### Source stage notes
- Protect the default branch and release tags with required
  review and status checks, and treat changes to those rules
  as security events in themselves.
- Watch for force pushes, tag moves, and sudden changes to
  build or workflow files inside otherwise ordinary commits.
- A commit signature proves which key signed, not that the
  change was reviewed or benign; review evidence and signature
  evidence answer different questions.

### Dependency stage notes
- The dependency stage is the only stage where an attacker can
  gain entry without touching any system the victim owns: they
  publish to a public registry and wait for resolution to come
  to them. That is why intake controls outrank most others.
- Resolution is a security decision made by a tool, often
  thousands of times per build. The assessor's job is to show
  which rules that tool followed and whether anyone chose them.

### Build stage notes
- The build concentrates trust and secrets in one place: it
  reads source, fetches dependencies, holds signing or publish
  credentials, and produces the artifact everyone else trusts.
  A build-stage compromise therefore defeats controls at every
  later stage that merely check the artifact's signature.
- Ephemeral, single-use builders shrink this stage's exposure:
  there is no persistent environment to contaminate and no
  leftover state for the next build to inherit.

### Publish stage notes
- Signing is a claim, not a guarantee. The publish stage must
  answer: what exactly was signed, by which identity, under
  what policy, and was the artifact compared against anything
  before the signature was applied?
- Publish rights are release rights. Any identity that can
  publish can ship code to every consumer, so publish tokens
  deserve the same custody as signing keys.

### Distribute stage notes
- Consumers rarely fetch from the origin; they fetch from
  mirrors, caches, CDNs, and regional indexes. End-to-end
  verification by the consumer is the only control that covers
  every intermediary at once.
- Update channels are distribution with automatic execution.
  A compromised or downgraded update reaches consumers who
  never made a decision, which raises the required strength of
  channel authentication and downgrade protection.

## Maintainer account compromise classes
Most real-world package compromises did not break cryptography
or exploit the registry. They took over, borrowed, or became
the maintainer. Classify the route precisely, because each
class has a different defence.

| Class | How it happens | Observable signals | Primary defences |
|---|---|---|---|
| Credential phishing | Maintainer is lured to a fake registry or SSO login and enters password and second factor | Login from unusual location or device, followed quickly by a release | Phishing-resistant MFA such as hardware keys, registry login alerts |
| Password reuse without MFA | Credential from an unrelated breach works on the registry account | Release from an account dormant or used from a new network | Mandatory MFA for publish rights, breached-password screening |
| Long-lived token theft | Publish or automation token is stolen from CI, a laptop, or a leaked file | Publish outside the normal pipeline or release pattern | Short-lived, scoped tokens; trusted publishing via OIDC instead of stored tokens |
| Session or machine compromise | Maintainer workstation malware steals sessions, keys, or tokens | Actions consistent with the real maintainer but at odd times or with new tooling | Endpoint protection, hardware-backed keys, step-up confirmation for releases |
| Email domain lapse | An expired maintainer email domain is re-registered, then used for password reset | Maintainer email changes, password reset shortly before a release | Registry recovery controls, alerts on account recovery events, non-email recovery factors |
| Social engineering of the project | An attacker builds trust over time, gains commit or release rights, then ships a backdoor | New maintainer accelerates toward release access; unusual interest in build or release machinery | Slow privilege escalation, continued review of release changes, no single-maintainer release path |
| Ownership transfer abuse | A package is transferred, abandoned, or re-registered and the new owner ships malicious versions | Ownership or maintainer list changes shortly before anomalous releases | Ownership-change alerts to consumers, cooling-off monitoring after transfers |

Realities an assessor must keep in view:
- Account takeover is usually invisible in the artifact itself.
  The malicious release is published through the legitimate
  account, from the legitimate pipeline, with a valid version
  number. Only behavioural signals — timing, provenance gaps,
  graph diffs, code diffs — separate it from a normal release.
- The 2018 event-stream incident in the npm ecosystem followed
  the transfer pattern: a widely used package was handed to a
  new maintainer, who added a malicious dependency aimed at a
  specific downstream application. The lesson is structural,
  not personal: transfer of a popular package is a security
  event for every consumer of that package.
- The 2024 xz Utils backdoor followed the social engineering
  pattern: sustained contribution and pressure on an overstretched
  maintainer preceded release rights, and the backdoor was
  inserted through build machinery in release tarballs rather
  than in the visible repository source. Comparing the shipped
  artifact against the repository — not just reviewing the
  repository — is the control that addresses this class.
- Registries have responded with structural controls worth
  checking for in an assessment: mandatory two-factor
  authentication for maintainers of popular packages on npm
  and PyPI, and trusted publishing, where a specific CI
  workflow exchanges a short-lived OIDC identity for publish
  rights so no long-lived token exists to steal.

## Typosquatting and combosquatting realities
Name-based attacks exploit the moment a human or a tool types
or selects a package name. They are cheap to mount and remain
effective because the selection moment is rarely verified.

| Variant | Pattern | Example shape |
|---|---|---|
| Typosquatting | One or two characters changed, swapped, or dropped | A transposed-letter variant of a popular library name |
| Combosquatting | Legitimate name combined with a plausible word | The real name plus a suffix such as a feature or platform word |
| Scope or namespace imitation | A public package copies a private or scoped name without the scope | An unscoped public package matching an internal scoped component |
| Hyphen and separator confusion | Ecosystems treat separators differently across normalization rules | Hyphen, underscore, and dot variants of the same name |
| Brand-plus-version lure | Name suggests an official plugin, client, or extension | The vendor or product name plus "official" or "sdk" wording |

Field realities to report accurately:
- Squatting packages usually carry install-time payloads,
  credential stealers aimed at developer environments, or
  simple droppers, because the install step is the one moment
  arbitrary code execution is expected and unremarkable.
- Many squats are discovered by registries and researchers and
  removed quickly; the risk window is the gap between publish
  and removal, and automated builds resolve inside that gap
  without any human seeing the name at all.
- Popularity signals are not proof of legitimacy: download
  counts can be inflated, and a squat that copies the real
  package's description and readme presents as the real thing
  in search results.
- The durable defence is not vigilance at typing time. It is
  removing the typing moment from the trusted path: committed
  lockfiles with hashes, dependency additions reviewed as code,
  allow-listed registries, and private scopes mapped so that
  internal names can never resolve publicly.
- During an assessment, never register a squat of a third
  party's name to prove the point. Demonstrate the weakness
  with the sponsor's own names, resolver configuration
  evidence, and registry search results showing how close a
  collision could be.

## Build-system compromise case patterns
Famous incidents are useful only when described accurately.
The patterns below are drawn from the public post-mortems of
three well-documented cases. Each is stated without invented
figures; the value is the recurring pattern, not the headline.

### SolarWinds Orion (disclosed December 2020)
- What happened: attackers compromised the build environment
  for the Orion IT management platform and inserted a backdoor
  into a legitimate Orion library. The trojanized component
  was compiled, signed with SolarWinds' own certificate, and
  distributed through the normal software update channel to
  Orion customers, who installed it as a trusted update.
- Why it matters here: every downstream control that checked
  "is this update genuinely from the vendor" passed, because
  it was. The failure was build integrity: the shipped artifact
  did not correspond to reviewed source, and no independent
  verification compared the two before release.
- Pattern for assessors: a build-stage compromise converts the
  victim's own signing and distribution trust into the delivery
  mechanism. Ask every target the SolarWinds question: if your
  build environment were compromised tonight, what control —
  not what hope — would stop the artifact from shipping?

### Codecov Bash Uploader (disclosed April 2021)
- What happened: an attacker exploited an error in Codecov's
  Docker image creation process to obtain credentials, then
  modified the Bash Uploader script that customers ran inside
  their own CI pipelines. For a period of roughly two months
  before disclosure, the altered script exfiltrated environment
  variables — which in CI commonly include credentials and
  tokens — from customer build environments to an external
  server.
- Why it matters here: the compromised component was a script
  fetched and executed inside the build, trusted implicitly by
  a large number of pipelines. Customers had outsourced part
  of their build stage to a remote script, and the compromise
  of that script became a compromise of their secrets.
- Pattern for assessors: any build step that downloads and
  executes remote code at build time — uploaders, installers,
  curl-to-shell steps — is a build dependency with publish
  rights over your secrets. Inventory them, pin or vendor them,
  and treat their integrity as part of the pipeline's own.

### tj-actions/changed-files (March 2025)
- What happened: the widely used GitHub Action
  tj-actions/changed-files was compromised and its existing
  version tags were repointed to a malicious commit. Pipelines
  that referenced the action by tag — the normal, documented
  way to consume it — executed the altered code, which was
  designed to expose CI runner memory and write secrets into
  workflow logs. The compromise was assigned CVE-2025-30066,
  and public investigations traced the entry to compromised
  credentials in the project's action dependency chain.
- Why it matters here: no consumer changed anything. Their
  pipeline definitions were identical the day before and the
  day of the attack; the meaning of a floating tag changed
  underneath them. Pinning to a full commit SHA would have
  made the repointing ineffective for those consumers.
- Pattern for assessors: tag pinning is a promise made by
  someone else's account security. Assess the blast radius by
  counting tag-pinned actions that run in jobs holding secrets,
  and assume the tj-actions question — "which of our actions
  could be repointed today, and what would they reach?" — has
  a concrete answer in every pipeline.

### Cross-case patterns
| Pattern | SolarWinds | Codecov | tj-actions |
|---|---|---|---|
| Entry was a trusted build-stage component | Yes | Yes | Yes |
| Artifact or step carried legitimate trust signals | Signed update | Vendor's own script | Existing version tags |
| Consumers changed nothing to become exposed | Yes | Yes | Yes |
| Detection came from outside the normal control set | Yes | Yes | Yes |
| SHA or digest pinning would have reduced exposure | Partly | Partly | Yes |

The shared lesson: in all three cases the victims' pipelines
worked as designed. The design itself trusted a component
whose compromise no control was watching for.

## Provenance and attestation verification
Provenance work fails in one common way: attestations are
generated, stored, and never verified. This section gives the
assessor the vocabulary and the verification workflow to test
provenance as a control rather than as a document.

### SLSA levels in practice
SLSA (Supply-chain Levels for Software Artifacts, slsa.dev)
is a framework maintained by the Open Source Security
Foundation. Its current specification organizes requirements
into tracks; the Build track is the one most assessments use,
with three levels:

| Level | What it requires | What it actually proves |
|---|---|---|
| Build L1: Provenance exists | The build produces provenance describing the builder, build process, and inputs; consumers can obtain it | The artifact has a stated origin that can be inspected and logged; the provenance itself may be unsigned or forgeable, so this is a starting point, not a guarantee |
| Build L2: Hosted, signed provenance | The build runs on a hosted build platform that generates and signs the provenance | Provenance could not be produced by an arbitrary local build; it is bound to the platform's identity, which narrows who could have forged it |
| Build L3: Hardened build platform | The platform provides strong isolation: ephemeral build environments, isolation between builds, and provenance that the build's own steps cannot forge | Even a malicious step inside one build could not alter the provenance or contaminate another build; this is the level that answers build-environment compromise |

Assessment notes on SLSA:
- A level claim attaches to a specific artifact built by a
  specific builder, not to an organization. "We are SLSA L3"
  without an artifact and a builder identity is marketing,
  not evidence.
- Provenance in SLSA follows the in-toto attestation format:
  a signed statement whose predicate describes the build,
  including the resolved input materials. Verification checks
  the signature, the builder identity, and that the materials
  match what the artifact claims to be built from.
- Ask which level is claimed, then verify down from the claim:
  fetch the provenance for a shipped artifact, verify it, and
  check whether any deployment step actually required it.
- SLSA says nothing by itself about whether the source was
  good — only about whether the build faithfully recorded and
  protected how the artifact was produced. Provenance is an
  attribution control, not a code review substitute.

### Sigstore verification workflow
Sigstore is the OpenSSF-backed signing infrastructure used
widely in open source. Its components work together:
- Fulcio: a certificate authority that issues short-lived
  signing certificates bound to an OIDC identity, such as a
  person's identity or a CI workflow identity. This enables
  keyless signing: no long-lived private key is stored.
- Rekor: an append-only transparency log that records signing
  events, giving public, auditable evidence that a signature
  was created at a claimed time by a claimed identity.
- Cosign: the tool that signs artifacts and verifies
  signatures and attestations against certificates and the log.

A verification workflow an assessor can execute and evidence:
1. Obtain the artifact exactly as a consumer would, from the
   distribution point, and record its digest.
2. Fetch the signature and any attestations published with it,
   and record where they were published from.
3. Verify the signature with cosign, requiring a specific
   expected identity — for example the exact CI workflow and
   repository that are authorized to release — rather than
   accepting any valid Sigstore signature.
4. Confirm the signing event appears in the Rekor transparency
   log and that the certificate was valid at signing time.
5. Verify the provenance attestation separately from the
   artifact signature: check the builder identity, the source
   repository and commit, and the materials against the release.
6. Record the negative test: present a wrong digest or an
   artifact signed by an unauthorized identity and confirm
   that the promotion or deploy step rejects it. A verifier
   that has never been seen to fail is not yet a control.
7. Check enforcement placement: verification must sit at a
   boundary the artifact cannot cross unsigned — admission to
   a registry, promotion to a release channel, or deployment —
   and must fail closed.

Common Sigstore findings:
| Finding | Why it matters |
|---|---|
| Signature valid but identity never checked | Any Sigstore user could sign a replacement artifact and pass |
| Attestation present, provenance predicate never inspected | The artifact is signed, but nothing confirms it was built from the claimed source |
| Verification runs in CI but not at deploy | The verified artifact and the deployed artifact can diverge after the check |
| Keyless signing used, but releases also accept an old long-lived key | The weaker path remains open and will be the one an attacker uses |
| Transparency log never monitored | Unauthorized signing by a legitimate identity goes unnoticed |

### Provenance questions that separate control from ceremony
- Which artifacts in this release carry provenance, and which
  do not? Partial coverage usually means the uncovered path is
  the manual or emergency path — the one an attacker prefers.
- Who or what is allowed to be a builder, and where is that
  allow-list enforced?
- If provenance verification failed at 2 a.m., what exactly
  would stop, page, or proceed? The answer reveals whether
  verification is wired to a decision.
- Can the team produce, for one shipped artifact chosen by the
  assessor, the full chain: source commit, builder identity,
  materials, provenance, signature, and log entry? Inability
  to produce the chain on demand is the finding.

## Per-stage defence tables
Use these tables to close an assessment: for each stage, the
defences that belong there, and the evidence that a defence is
operating rather than merely documented.

### Source stage defences
| Defence | Evidence it is operating |
|---|---|
| Phishing-resistant MFA on maintainer and owner accounts | Account security report showing hardware-key or passkey factors for publish-capable accounts |
| Branch and tag protection with required review | Repository settings export plus a blocked test change |
| Ownership and maintainer change alerts | Alert history or a tested notification on a test repository |
| CODEOWNERS review for build and workflow files | Pull request history showing enforced review on pipeline files |

### Dependency stage defences
| Defence | Evidence it is operating |
|---|---|
| Private scopes mapped to private registry only | Resolver configuration plus a failed public resolution test |
| Lockfiles with hashes, enforced in CI | CI failure log when lockfile and manifest disagree |
| Dependency changes reviewed with graph diffs | Pull request history showing graph diff discussion |
| Trusted publishing instead of stored registry tokens | Registry configuration showing OIDC-bound publish with no long-lived token |
| Continuous monitoring of shipped SBOMs | Re-match alert for an advisory published after release |

### Build stage defences
| Defence | Evidence it is operating |
|---|---|
| Actions and steps pinned to full SHA or digest | Pinning audit with zero tag-only references in secret-bearing jobs |
| Ephemeral, isolated runners | Runner configuration and a test showing no state survives a job |
| Secrets scoped per job and absent from untrusted triggers | Pipeline review plus log evidence that fork builds receive no secrets |
| No download-and-execute build steps without pinning | Inventory of remote scripts, each pinned, vendored, or removed |
| Cache partitioned by trust level | Cache configuration and a failed cross-trust restore test |

### Publish stage defences
| Defence | Evidence it is operating |
|---|---|
| Signing in an isolated step with managed or hardware keys | Signing step definition showing no other step can reach the key |
| Provenance generated by the builder, not by release scripts | Provenance whose builder identity is the platform, verified independently |
| Publish rights limited to the release workflow identity | Registry audit log showing publishes only from that identity |
| Release requires verified provenance from the build stage | A blocked publish attempt using an artifact without provenance |

### Distribute stage defences
| Defence | Evidence it is operating |
|---|---|
| Consumers verify signature and digest before install or deploy | Deploy log showing verification, plus a rejected tampered artifact |
| Downgrade protection on update channels | Client test refusing an older signed version |
| Hashes published through a channel separate from the artifact | Release page or API serving hashes independently of the download mirror |
| Transparency log monitored for unauthorized signing | Monitoring alert history or a tested alert on a test signing event |
| Tested yank and rollback procedure | Incident exercise record or a past yank with timings |

Reading the tables as an assessor: a defence with no evidence
column entry is a claim. The assessment's value is converting
claims into evidence, stage by stage, until every stage of the
lifecycle has at least one control that has been seen to work —
and at least one that has been seen to fail closed.

## Worked walkthrough

End-to-end dependency-integrity audit of a tester-owned lab
project: inventory what the lockfile actually pins, prove whether
hashes are enforced, and catch a dependency-confusion-shaped name
before it reaches a public registry. Everything is local; nothing
is published, and no package name is registered anywhere.

> [!CAUTION]
> **Authorization gate.** Never register a lookalike or private
> package name on a public registry to "prove" confusion without
> explicit written permission covering that registry. This
> walkthrough proves the exposure from the project's own files.

### Step 1 — Build the lab project

```bash
mkdir -p supply-lab && cd supply-lab
cat > requirements.txt <<'EOF'
requests==2.32.3
acme-internal-utils==1.4.0
EOF
cat > pip.conf <<'EOF'
[global]
extra-index-url = https://pypi.org/simple
index-url = https://packages.lab.example/simple
EOF
ls -l
```

Two planted weaknesses: no hashes anywhere, and a private-sounding
package (`acme-internal-utils`) resolved with a public index as
`extra-index-url` — pip will happily take the highest version
from either index, which is the dependency-confusion shape.

### Step 2 — Audit mechanically

Save as `audit_supply.py`. It checks pinning, hash enforcement,
index configuration, and flags names that look private while a
public index is in play.

```python
import configparser
import re
import sys

PRIVATE_HINTS = ("internal", "private", "corp", "acme-")

def audit_requirements(path):
    findings = []
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if "--hash=" not in text:
        findings.append("no --hash= entries: integrity not enforced")
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "-")):
            continue
        name = re.split(r"[=<>!~ ]", line)[0]
        if "==" not in line:
            findings.append(f"{name}: not pinned with ==")
        if any(hint in name for hint in PRIVATE_HINTS):
            findings.append(
                f"{name}: private-looking name, check index scoping")
    return findings

def audit_pip_conf(path):
    findings = []
    parser = configparser.ConfigParser()
    parser.read(path)
    extra = parser.get("global", "extra-index-url", fallback="")
    if "pypi.org" in extra:
        findings.append(
            "extra-index-url points at public PyPI: "
            "dependency-confusion exposure")
    return findings

def main():
    findings = audit_requirements("requirements.txt")
    findings += audit_pip_conf("pip.conf")
    for finding in findings:
        print(f"[GAP] {finding}")
    print(f"{len(findings)} findings")
    return 1 if findings else 0

if __name__ == "__main__":
    sys.exit(main())
```

```bash
python3 audit_supply.py
echo "exit code: $?"
```

Expected: three findings — missing hashes, the private-looking
name, and the public extra index — and exit code 1.

### Step 3 — Fix and re-audit

Apply the standard remediation shape and prove the audit closes:

```bash
cat > pip.conf <<'EOF'
[global]
index-url = https://packages.lab.example/simple
EOF
python3 - <<'PY'
import hashlib
# Stand-in hash for the lab; real hashes come from the lock tool.
digest = hashlib.sha256(b"lab-marker").hexdigest()
with open("requirements.txt", "w", encoding="utf-8") as fh:
    fh.write(f"requests==2.32.3 --hash=sha256:{digest}\n")
    fh.write(f"acme-internal-utils==1.4.0 --hash=sha256:{digest}\n")
print("requirements rewritten with hashes")
PY
python3 audit_supply.py
echo "exit code: $?"
```

Expected now: only the private-name advisory remains (it is a
prompt to verify scoping, not a failure), the confusion and
integrity gaps are gone. In a real project the hashes come from
`pip-compile --generate-hashes` or the lockfile tool of record,
never from a hand-computed stand-in.

### Step 4 — Finding and retest

| Stage | Content |
|---|---|
| Evidence | `audit_supply.py` output before/after, pip.conf, lockfile |
| Finding | Public extra index + unhashed private package name |
| Path | Attacker publishes higher version publicly → build resolves it → code execution in CI and product |

Retest criterion: audit exits with no confusion or integrity
findings on the committed configuration, and the private index
is the only index the build can reach.

## Sources & references

Primary specifications, standards, and project documentation
behind this skill. Consult the source, not a summary, before
relying on any control behaviour in a report.

- SLSA project, *Provenance* (specification v1.0) — the in-toto
  predicate describing where, when, and how an artifact was
  produced, and what a verifier must check.
  https://slsa.dev/spec/v1.0/provenance
- NIST, *SP 800-218: Secure Software Development Framework
  (SSDF) Version 1.1* — practices for protecting software,
  verifying third-party components, and release integrity.
  https://doi.org/10.6028/NIST.SP.800-218
- OWASP, *CycloneDX* project — the bill-of-materials standard
  (ECMA-424) for SBOM, VEX, and attestation formats.
  https://owasp.org/projects/cyclonedx
- Sigstore, *Verifying Signatures* (Cosign documentation) —
  keyless and key-based verification, certificate identity and
  OIDC issuer pinning, attestation verification.
  https://docs.sigstore.dev/cosign/verifying/verify/
- Sigstore, *Cosign Quickstart* — signing and verifying blobs
  and container images end to end.
  https://docs.sigstore.dev/quickstart/quickstart-cosign/
- OpenSSF, *Scorecard* — automated checks for repository supply
  chain posture (branch protection, pinned dependencies, tokens).
  https://github.com/ossf/scorecard
- PyPA, *pip documentation: Secure installs* — hash-checking
  mode, index configuration, and why `extra-index-url` is a
  dependency-confusion hazard.
  https://pip.pypa.io/en/stable/topics/secure-installs/
- npm, *package-lock.json* documentation — lockfile integrity
  fields and resolved-URL pinning for JavaScript dependencies.
  https://docs.npmjs.com/cli/v10/configuring-npm/package-lock-json
- GitHub, *About artifact attestations* — build provenance
  attestations for Actions-built artifacts and their verification.
  https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds
- CISA, *Defending Continuous Integration/Continuous Delivery
  (CI/CD) Environments* — joint guidance on build-system
  hardening, secrets, and pipeline integrity.
  https://www.cisa.gov/resources-tools/resources/defending-cicd-environments

> [!NOTE]
> A provenance or SBOM document proves what its producer
> claimed. Verification — signature, identity, digest match —
> is the step that turns the claim into evidence.

## Self-check
Before marking an assessment complete, confirm each item:
- [ ] Sponsor, targets, ecosystems, and namespaces are recorded.
- [ ] Canary rules, test registry, window, and cleanup are agreed.
- [ ] No active step happened before authorization was complete.
- [ ] Inventory covers direct, transitive, image, and script inputs.
- [ ] Resolver order and scope mapping were tested, not assumed.
- [ ] Confusion tests used harmless canaries on owned names only.
- [ ] Rebuild comparison was performed and differences classified.
- [ ] Provenance and signatures were verified, not just located.
- [ ] Pipeline pinning, permissions, secrets, and isolation were reviewed.
- [ ] SBOM accuracy was proven by independent generation and diff.
- [ ] SCA findings carry tool version, data date, and reachability notes.
- [ ] Every finding follows Evidence -> Finding -> Path.
- [ ] Secrets found were redacted and escalated through the sponsor.
- [ ] Canaries, test branches, tags, and tokens are removed and verified.
- [ ] Retest points are agreed for entry and integrity fixes.
If any item cannot be confirmed, do not close the assessment.
Record the open item, its owner, and the evidence still needed.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
