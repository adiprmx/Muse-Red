---
name: dependency-confusion
description: Test dependency confusion and namespace hijacking safely across package ecosystems using only your own namespaces and inert marker packages.
---

# Dependency Confusion

Safely prove whether a build resolves an internal package name from a public registry instead of its private source, using only names you own and inert markers.

## Overview
Level: Operator

Dependency confusion, also called namespace confusion or substitution attack,
occurs when a package manager is offered the same package name from two
sources and chooses the wrong one. The classic shape is simple:

- An organisation uses a private registry for internal packages.
- The same names are not reserved on the public registry.
- A resolver configured with both sources prefers the public version, often because it carries a higher version number, a fresher timestamp, or a looser source priority.
- Code intended to be internal is therefore replaced at install time, before any application code runs.

The risk is not theoretical cleverness. It is configuration drift:

- A developer adds a public index as a fallback for open-source packages.
- A CI image inherits a default registry configuration from a base image.
- A monorepo mixes scoped and unscoped names across ecosystems.
- A private feed is temporarily unavailable and the resolver fails open to the public feed instead of failing closed.
- Lockfiles are absent, ignored, or regenerated on a machine whose registry order differs from the machine that produced them.

This skill covers authorised testing only. The tester proves resolution
behaviour with packages the tester owns, in namespaces the tester owns,
that do nothing except record that they were resolved and, where the
ecosystem permits it, emit a benign install-time marker. The test never
targets a third-party name, never claims a name belonging to someone
else, and never ships payload code.

What a good test establishes, in order:

1. Which names the target build actually requests.
2. Which sources the resolver consults, and in what priority.
3. Whether an identically named package in the tester's own public namespace would be selected over the private one.
4. Whether version, scope, and pinning controls change that outcome.
5. Whether detection fires when an unexpected source wins.

What a good test does not do:

- It does not publish a package under a name observed in someone else's private build, leak, log, or error message.
- It does not include install scripts that execute arbitrary commands, open shells, read credentials, or exfiltrate files.
- It does not leave marker packages published after the test window without an owner, an expiry note, and a cleanup plan.
- It does not treat a successful resolution in a lab mirror as proof that production CI behaves the same way.

The core discipline is substitution without harm: replace the dangerous
question "could an attacker take this name?" with the safe, answerable
question "does this resolver, in this configuration, prefer the source
we control for a name we control?"

## When to use

Use this skill when one or more of the following is true:

- A build pulls from both a private feed and a public registry.
- Internal packages use unscoped, generic, or predictable names.
- A migration moved packages between registries, scopes, or vendors.
- CI and developer machines use different resolver configurations.
- A new language ecosystem was adopted inside an existing estate.
- Lockfile usage is inconsistent across repositories.
- A vendor build, container build, or code-generation step installs dependencies outside the main application's normal pipeline.
- An audit found references to package names that return no result on the private feed.
- A merger or rebrand created duplicate names across organisations.
- You are designing the private registry layout for a new project and want the confusion resistance proven, not assumed.

Do not use this skill when:

- The names in question belong to a third party and you have no written permission covering them.
- The only way to test would be publishing into a namespace you do not control.
- The build under test is a production system with no test window, no rollback, and no owner present.
- The question is really about a compromised package or maintainer account; that is an incident, not a confusion test.
- The ecosystem in scope has no private-feed concept in use, so there is no source ambiguity to measure.

Typical triggers that justify opening a test case:

| Trigger | Why it matters |
| --- | --- |
| Private feed added as second index | Resolver priority is now the security control |
| Unscoped internal names found | Anyone may claim the same name publicly |
| Version numbers restart at 1.0.0 internally | A public higher version can win naive resolution |
| CI regenerates lockfiles | The regeneration environment decides provenance |
| Base image changed | Default registry configuration may have changed with it |
| New ecosystem adopted | Each ecosystem resolves ambiguity differently |
| Build errors leak package names | Names alone reveal what is unclaimed elsewhere |

## Authorization & scope

Record the target, scope, and permission BEFORE any active step.
No inventory query against a live build, no marker publication,
and no resolver probe happens until this section is complete
in the engagement notes.

Record, at minimum:

- The authorising owner: name, role, and organisation.
- The permission basis: signed scope, ticket, or engagement letter identifier.
- The exact namespaces you own and may publish into, per ecosystem.
- The exact private feeds and repositories in scope for reading configuration.
- The builds in scope: repository, pipeline, environment, and the named test window.
- The names in scope: only names inside your own namespaces, listed explicitly before publication.
- The marker endpoint you control, its data retention period, and who can read its logs.
- The prohibited actions list, agreed with the owner.
- The cleanup owner and the deadline for unpublishing or archiving every marker package.
- The stop condition: any unexpected execution, any resolution by a system outside scope, or any owner instruction to halt.

Hard boundaries for this skill:

- Test ONLY against your own namespaces.
- Publish ONLY inert marker packages.
- A marker may, at most, record the fact of resolution: package name, version, timestamp, resolver host identifier supplied by the test harness, and the test case identifier.
- Where an ecosystem permits an install-time hook, the marker hook may only write a fixed, benign string to the build log or contact the tester endpoint with the fields above. Nothing else.
- Never publish a package targeting a third-party name, even if the name appears unclaimed, even if the intent is defensive, and even if the owner asks informally without written scope.
- Defensive registration of names outside a test is a separate governance decision for the namespace owner, not a test step.
- Never include code that reads environment variables, credential stores, source files, or network destinations other than the single tester endpoint named in scope.
- Never test on a pipeline that builds release artefacts for distribution during the test window.
- If a marker is resolved by a system you cannot identify, stop, preserve the log, and escalate to the owner before continuing.

Scope worksheet:

| Field | Value to record before starting |
| --- | --- |
| Engagement identifier | Ticket or letter reference |
| Namespace owner | Person or team who controls the namespace |
| Ecosystems in scope | Named individually, never "all" |
| Private feed identifiers | Feed name and owning team |
| Public namespace claimed by tester | Exact scope, prefix, or account |
| Marker package names | Full list, approved in writing |
| Marker endpoint | Hostname and owning operator |
| Test window | Start, end, and timezone |
| Builds in scope | Repository and pipeline identifiers |
| Out of scope | Named systems and registries |
| Cleanup deadline | Date and responsible person |

## Workflow

### Phase 1 - Inventory the names

1. Collect package manifests from the repositories in scope.
2. Collect lockfiles, and note where they are absent.
3. List every internal package name and its current source.
4. Separate scoped names from unscoped names.
5. Separate first-party names from third-party dependencies.
6. Record the version ranges requested, not only pinned versions.
7. Note names referenced in build scripts, Dockerfiles, and code-generation steps, not only in manifests.
8. Flag names that resolve to nothing on the private feed.
9. Flag names duplicated across ecosystems.
10. Deliver the inventory to the owner for confirmation before any active step.

### Phase 2 - Map resolver configuration

1. For each build environment, record every configured index, registry, and feed, in order.
2. Record index priority, source mapping, and scoping rules.
3. Record fallback behaviour when the private feed is slow, returns an error, or returns no result.
4. Record whether configuration comes from the repository, the user profile, the machine image, or environment variables.
5. Diff CI configuration against developer workstation defaults.
6. Diff container build configuration against host builds.
7. Note any configuration file that a dependency itself can influence during install.
8. Produce a source-priority map per ecosystem per environment.

### Phase 3 - Design the inert marker

1. Choose a name strictly inside your own namespace.
2. Choose a version scheme agreed with the owner: one marker at the same version as the internal package, one above, and one below, so resolver preference can be isolated.
3. Build the marker with no functional code.
4. Add metadata identifying it as a security test artefact: owner, engagement identifier, expiry, and contact.
5. Where permitted, add the benign install-time marker that contacts only the tester endpoint with the agreed fields.
6. Review the marker package contents file by file.
7. Hash the marker artefact and record the hash in the notes.
8. Have a second person review the marker before publication whenever the engagement allows it.

### Phase 4 - Publish in a controlled window

1. Confirm the test window is open with the build owner.
2. Publish the marker to your own public namespace only.
3. Verify from a clean account view that the published name, version, and metadata match the reviewed artefact.
4. Record publication timestamps and registry responses.
5. Notify the monitoring contact that the window is active.
6. Do not announce the marker name outside the engagement team.

### Phase 5 - Exercise the builds

1. Run the in-scope build in its normal configuration.
2. Capture the full resolver log, not only the final result.
3. Record which source supplied each internal name.
4. Record whether the marker endpoint received a callback, and correlate it by timestamp and test case identifier.
5. Repeat with the private feed returning no result, in a lab or staging build only, if that scenario is in scope.
6. Repeat with each marker version variant.
7. Repeat on each environment class: CI, workstation image, and container build.
8. Stop immediately if an out-of-scope system resolves the marker.

### Phase 6 - Test the controls

1. Apply scoped-source mapping and re-run the build.
2. Apply exact pinning or lockfile enforcement and re-run.
3. Apply private-feed-only resolution for internal names and re-run.
4. Confirm each control changes the outcome it claims to change.
5. Confirm the build fails closed, with a clear error, when the private source is unavailable and no fallback is allowed.
6. Record control results separately from the initial finding; a fixed configuration is a retest result, not the finding.

### Phase 7 - Clean up and close

1. Unpublish or archive the marker packages per registry rules.
2. Where unpublishing is impossible, publish a final tombstone version with clear test metadata if the owner approves, and record the limitation honestly.
3. Revoke any credentials created for the test.
4. Delete or archive marker endpoint logs per the retention period recorded in scope.
5. Verify no build still references the marker version.
6. Confirm cleanup with the owner in writing.
7. Close the case only when evidence, findings, and cleanup are all recorded.

## Techniques

### Resolver behaviour by ecosystem

| Ecosystem | Ambiguity point | Typical failure | Safe test focus |
| --- | --- | --- | --- |
| npm | Multiple registries, scope mapping | Unscoped internal name resolves publicly | Scope-to-registry mapping for your own scope |
| PyPI / pip | Extra index URL option | Extra index is searched equally, not as fallback | Index priority with your own test index |
| NuGet | Multiple package sources | Source mapping absent, all sources queried | Source mapping for your own package prefix |
| Maven / Gradle | Repository order | Public repository listed first wins | Repository order in a lab build |
| RubyGems / Bundler | Source blocks | Global source used for internal gems | Per-gem source pinning in scope |
| Go modules | Module path and proxy | Proxy fallback fetches unexpected path | Proxy and direct settings for your own module path |
| Cargo | Registry replacement | Sparse index confusion across registries | Alternate registry mapping for your own crate |
| Composer | Repository priority | Canonical repository settings misunderstood | Repository ordering in a test project |

### Test variations

| Variation | Change one thing | What it isolates |
| --- | --- | --- |
| Baseline | Normal configuration | Current real-world behaviour |
| Equal version | Marker matches internal version | Source priority alone |
| Higher version | Marker version above internal | Version-preference behaviour |
| Lower version | Marker version below internal | Whether any public presence is selected |
| Private feed empty | Lab private feed returns no result | Fail-open versus fail-closed |
| Private feed slow | Lab private feed delayed | Timeout and fallback behaviour |
| Lockfile present | Pinned resolution enforced | Whether pins are honoured in CI |
| Lockfile regenerated | Fresh resolution in CI image | Regeneration environment provenance |
| Scoped mapping on | Source mapping applied | Control effectiveness |
| Offline mirror | Vendor mirror only | Mirror synchronisation gaps |

### Marker design rules

| Rule | Reason |
| --- | --- |
| No functional library code | Nothing to exploit if resolved elsewhere |
| No dependency of its own | Dependencies widen the blast radius |
| Fixed callback fields only | Data minimisation by design |
| Test identifier in version metadata | Correlation without guessing |
| Expiry in package description | Later readers know it was a test |
| Owner contact in metadata | Anyone who finds it can ask |
| Reviewed artefact hash | Published bytes match reviewed bytes |
| One endpoint, named in scope | No ambiguous network behaviour |

### Observation points

| Signal | Where to observe it | Strength |
| --- | --- | --- |
| Resolver log names the source | Build log | Strong, direct |
| Lockfile records source URL | Lockfile diff | Strong, durable |
| Marker endpoint callback | Tester endpoint log | Strong if fields correlate |
| Artefact hash in build output | Cache or artefact store | Strong |
| Package appears in SBOM with source | SBOM output | Moderate to strong |
| Install-time marker line in log | Build log | Moderate |
| Registry download statistics | Registry console | Weak, delayed, aggregate |
| Developer recollection | Interview | Weak, never sufficient alone |

### Name-risk triage

| Name pattern | Risk posture | Recommended action |
| --- | --- | --- |
| Scoped to owned organisation scope | Lower | Keep mapping enforced and tested |
| Unscoped, distinctive coined word | Moderate | Reserve in your own namespace, monitor |
| Unscoped, generic dictionary word | High | Migrate to a scoped name |
| Unscoped, matches a public package | Critical | Treat as active confusion, fix source mapping first |
| Internal name leaked in public logs | High | Assume it is known, prioritise controls |
| Name differs by hyphen or underscore only | High | Normalisation differs by ecosystem, test each |

## Tooling

Tooling here is described by category and concept. Use the package
manager's own commands and the registry's own console; do not rely
on memorised local paths or unofficial mirrors.

Core categories:

- Package manager clients: the ecosystem's standard client, used with verbose or debug resolution logging enabled.
- Registry consoles: the public registry account view for your own namespace, and the private feed administration view in scope.
- Manifest and lockfile parsers: structured parsing of manifests and lockfiles rather than text searching alone.
- A tester endpoint: a simple HTTPS endpoint you operate that logs timestamp, marker name, version, and test case identifier, and nothing else.
- SBOM generation: a generator that records package source or download location, where the ecosystem supports it.
- Configuration diffing: a plain diff workflow for resolver configuration files across environments.
- Hashing utilities: standard file hashing to bind the reviewed marker artefact to the published artefact.
- Build log capture: the CI platform's native log export, retained unedited as evidence.

Concepts to be fluent in before testing:

| Concept | Why it matters |
| --- | --- |
| Index versus extra index | Equal search is not fallback search |
| Scope-to-source mapping | The main control in several ecosystems |
| Canonical repositories | First matching source may suppress others |
| Version comparison rules | Prerelease and local segments compare differently |
| Lockfile generation environment | Whoever generates the lock decides provenance |
| Cache poisoning by name | A cached public artefact can persist after a fix |
| Mirror synchronisation | Mirrors may lag, omit, or add sources |
| Namespace reservation policy | Registries differ on name reuse after deletion |

Operating rules for tooling:

- Run resolver queries from the same image the build uses.
- Clear caches deliberately and record when you do; a warm cache can hide confusion or imitate it.
- Prefer read-only registry queries during inventory.
- Keep the tester endpoint logging minimal and access-controlled.
- Never point a third party's build at your marker endpoint.
- Never scan public registries for other organisations' internal names as part of this skill.

## Evidence & reporting

Use the chain: Evidence -> Finding -> Path.

Evidence: the raw material, preserved unedited.

- Resolver logs showing the source chosen for each internal name.
- Lockfiles before and after the test build.
- Marker endpoint logs correlated by timestamp and test identifier.
- Registry publication records for the marker.
- Configuration files or console exports showing source priority.
- Hashes of the marker artefact reviewed and published.
- Screenshots only as a supplement to logs, never as a substitute.

Finding: the interpreted result, stated narrowly.

- Which build, in which environment, selected which source.
- Which single variable changed the outcome in each variation.
- Which control fixed it, and which control only appeared to.
- The exposure window: which builds ran while the configuration was vulnerable, if that can be established from logs.
- An explicit statement of what was not tested.

Path: how the issue is reached and how it is closed.

- The configuration path: manifest, resolver setting, registry response, selected artefact.
- The remediation path: mapping, pinning, namespace migration, or fail-closed configuration, in the order to apply them.
- The retest path: the exact variation set to re-run after a fix.

Report structure:

1. Scope and authorisation summary, including namespaces owned.
2. Inventory of internal names and their intended sources.
3. Source-priority map per environment.
4. Test variations and outcomes, one row per run.
5. Findings, each tied to evidence identifiers.
6. Control and retest results.
7. Cleanup confirmation, including any registry limitation on unpublishing, stated plainly.
8. Residual risk and monitoring recommendations.

Severity guidance:

| Situation | Suggested severity |
| --- | --- |
| Public source wins for an internal name in release CI | Critical |
| Public source wins in developer builds only | High |
| Confusion possible only with private feed unavailable | Medium, higher if fail-open is silent |
| Unscoped names but mapping enforced and retested | Low, with monitoring |
| Names reserved, mapping tested, lockfiles enforced | Informational |

Write findings in plain language. Name the configuration, not a
person. State the resolver behaviour you observed, not the attack
you imagine.

## Defence notes

Design the estate so confusion cannot happen silently:

- Use scoped or prefixed names for all internal packages, in every ecosystem that supports scoping.
- Reserve your namespaces on public registries as a governance action by the namespace owner, separately from any test.
- Map scopes and prefixes to the private source explicitly, and treat that mapping file as security-critical configuration under review.
- Forbid extra public indexes for internal names; where a mixed source list is unavoidable, document why per package.
- Pin with lockfiles, commit them, and fail CI when resolution would change a locked source.
- Generate lockfiles only in controlled environments whose resolver configuration is itself reviewed.
- Prefer private-feed-only resolution for internal names so the public registry is never consulted for them.
- Make resolution fail closed: a missing private package is a build error, never a reason to look elsewhere.
- Sign internal packages and verify signatures or provenance where the ecosystem supports it.
- Alert on the source field, not only the package name, in SBOM and artefact provenance review.
- Monitor your own public namespaces for unexpected publications and your private names for public lookalikes you did not create, through the registry's official channels.
- Keep internal names out of public logs, public error pages, and public documentation.
- Include vendored, generated, and container-build dependency steps in the same controls as the main build.
- Re-run a marker retest after any registry, base image, or package manager upgrade.
- Set cache retention so a confused artefact cannot persist unnoticed after the configuration is fixed.
- Train developers that adding an index is a security change, reviewed like a firewall rule.

Layered control summary:

| Layer | Control | Failure it prevents |
| --- | --- | --- |
| Naming | Owned scopes and prefixes | Name collision in the first place |
| Resolver | Source mapping and priority | Wrong source selection |
| Pinning | Committed, enforced lockfiles | Silent re-resolution |
| Availability | Fail-closed behaviour | Fallback to public on outage |
| Provenance | Signing and SBOM source review | Unnoticed substitution |
| Detection | Source-change alerting | Long silent exposure |
| Governance | Namespace reservation and review | Drift back to ambiguity |

## Common mistakes

- Publishing a marker under a name learned from someone else's build output. That is the attack, not a test of it.
- Including a real install script that runs commands "just to prove execution". The benign marker is the ceiling.
- Testing with a higher version only, then claiming source priority is broken; version preference may explain the result.
- Forgetting caches, then reporting a cache hit as resolution.
- Testing on a workstation and claiming CI behaves identically.
- Leaving marker packages published with no owner or expiry.
- Collecting more callback data than the scope agreed, such as full environment dumps or hostnames outside the harness.
- Treating registry download counts as proof of who resolved the marker.
- Fixing the configuration mid-test and reporting the fixed result as the original finding.
- Ignoring container builds and code-generation steps that run their own installs.
- Assuming scoping in one ecosystem protects the same name in another ecosystem.
- Confusing a typosquat problem with a confusion problem; they have different controls.
- Reporting names of third-party packages observed during inventory in a way that exposes another team's internals.
- Skipping cleanup because the registry makes unpublishing awkward; record the limitation and the tombstone instead.
- Running the test during a release window.
- Writing the report before the retest, then never updating it.

## Self-check

Before closing a dependency confusion test, confirm each item:

- [ ] Target, scope, and permission were recorded before any active step.
- [ ] Every published name sits inside a namespace I own.
- [ ] No package targeted a third-party name at any point.
- [ ] The marker contains no functional code and no dependency.
- [ ] The marker callback sends only the agreed fields to the single endpoint named in scope.
- [ ] Any install-time marker is a fixed benign string or the agreed callback, and nothing more.
- [ ] The reviewed marker hash matches the published artefact.
- [ ] Each test variation changed exactly one variable.
- [ ] Resolver logs, not recollection, support each finding.
- [ ] CI, workstation, and container behaviours are reported separately.
- [ ] Cache state was controlled and recorded for each run.
- [ ] Controls were retested and reported separately from the original finding.
- [ ] Fail-closed behaviour was tested, not assumed.
- [ ] Cleanup is complete or its limitation is recorded plainly.
- [ ] Test credentials are revoked and endpoint logs are handled per the recorded retention period.
- [ ] The report follows Evidence -> Finding -> Path.
- [ ] Nothing in the report exposes a third party's internal names or configuration.
- [ ] The owner has confirmed closure in writing.

If any box cannot be ticked, the test is not finished. Finish
the missing step, or state the gap plainly in the report.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
