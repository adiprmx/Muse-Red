---
name: supply-chain-attacks
description: Assess software supply chain attacks including dependency confusion, build integrity failures, and SBOM and SCA gaps, with evidence-based testing and remediation paths.
---
# Supply Chain Attacks
Test how an attacker could enter through dependencies, build systems, and distribution, and prove whether integrity controls would stop them.

## Overview
Level: Operator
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
If the answer to the last question is no, the organization does
not have a supply chain incident response problem later.
It has one now, before anything has happened.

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
Record target, scope, and permission BEFORE any active step.
No canary is published, no build is triggered, and no registry
configuration is probed until this section is complete.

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
Tooling is described by category and terminal habit.
Choose specific products in the sponsor's environment and
record versions used, because results vary by version and data feed.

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
