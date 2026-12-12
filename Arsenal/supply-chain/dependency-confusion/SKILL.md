---
name: dependency-confusion
description: Test dependency confusion and namespace hijacking safely across package ecosystems using only your own namespaces and inert marker packages.
---

# Dependency Confusion

Safely prove whether a build resolves an internal package name from a public registry instead of its private source, using only names you own and inert markers.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** The core discipline is substitution without harm: replace the dangerous question "could an attacker take this name?" with the safe, answerable question "does this resolver, in this configuration, prefer the source we control for a name we control?"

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

> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission BEFORE any active step.
> No inventory query against a live build, no marker publication,
> and no resolver probe happens until this section is complete
> in the engagement notes.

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

```mermaid
flowchart LR
    A["1 · Inventory the names"] --> B["2 · Map resolver configuration"] --> C["3 · Design the inert marker"] --> D["4 · Publish in a controlled window"] --> E["5 · Exercise the builds"] --> F["6 · Test the controls"] --> G["7 · Clean up and close"]
```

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

> [!TIP]
> Tooling here is described by category and concept. Use the package
> manager's own commands and the registry's own console; do not rely
> on memorised local paths or unofficial mirrors.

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

## Deep dive: resolver behaviour by ecosystem

The table in Techniques summarises ambiguity points. This section
records the actual resolution mechanics behind each one, because a
test that assumes the wrong mechanic produces confident nonsense.
Everything below is documented resolver behaviour; verify it against
the resolver version in scope before relying on a detail, since
defaults have shifted between major versions in several ecosystems.

### npm: scopes and registry configuration

npm configuration is layered. From highest to lowest precedence:
command-line flags, environment variables of the form
`npm_config_*`, the project `.npmrc`, the per-user `~/.npmrc`, the
global `$PREFIX/etc/npmrc`, and npm's built-in defaults. A setting
found in a higher layer wins silently, which is why a project can
look correctly configured while a developer's user-level file
quietly overrides it.

Two keys decide source selection:

| Key | Effect |
| --- | --- |
| `registry` | The default registry for every unscoped package, and for scoped packages with no scope mapping |
| `@<scope>:registry` | The registry used for all packages under `@<scope>`, and only that registry |

Behaviour that follows from those two keys:

- A scoped package with a mapping is requested from the mapped registry only. npm does not fall back to the default registry if the mapped registry returns 404; the install fails.
- A scoped package with no mapping goes to the default registry. If the default is the public registry, the internal scope is effectively unprotected on that machine, and the 404 requests themselves disclose the scope and package names to the public registry operator.
- An unscoped package always uses the default registry. There is no per-package source mapping in npm itself, so an unscoped internal name can only be protected by pointing the default registry at a private registry that itself proxies the public one.
- Within the chosen registry, npm selects the highest version satisfying the semver range in `package.json`, or the version behind the requested dist-tag (default `latest`). It never compares candidates across registries, because it only ever queries one registry per package.
- `package-lock.json` records a `resolved` URL per package. Once a lockfile exists and is honoured, the recorded URL, not the current `.npmrc`, decides where the artefact comes from.
- Publishing an `@scope` package defaults to restricted access; that is an access control on the registry side, not a resolution control.

Yarn and pnpm consume the same model with different file formats:

| Client | Scope mapping mechanism |
| --- | --- |
| npm | `@scope:registry` in `.npmrc` |
| pnpm | Same `.npmrc` keys as npm |
| Yarn Classic | `@scope:registry` in `.yarnrc` |
| Yarn Berry | `npmScopes.<scope>.npmRegistryServer` in `.yarnrc.yml` |

Hosted private registries differ in what they accept. GitHub
Packages, for example, requires npm packages to be scoped and
requires the scope mapping to point at it; an unscoped internal name
cannot be protected through it at all. Always confirm the private
feed's naming constraints during Phase 2, not during the test.

### Python: pip index-url versus extra-index-url semantics

pip has no scopes and no per-package source mapping. Its two index
options are routinely misunderstood, so state them exactly:

| Option | Meaning |
| --- | --- |
| `--index-url` | Replaces the default index (PyPI) entirely |
| `--extra-index-url` | Adds an index alongside the current one; it is not a fallback and not a secondary |

With both configured, pip queries every index for the project,
merges all candidate files returned through the PEP 503 simple API,
and selects the single best candidate: the highest version that
satisfies the requirement specifier and the environment's
compatibility tags. Consequences:

- An extra index is searched with equal standing. If the private package also exists publicly at a higher version, the public candidate wins.
- Making the private index the `--index-url` and PyPI the `--extra-index-url` changes nothing about selection. The merge still happens; only the set of indexes matters, not which flag carried which URL.
- For an identical version published in two indexes, pip's choice depends on link ordering across the merged candidate list, not on a documented index priority. Treat an equal-version collision as unpredictable and test it empirically rather than assuming the private copy wins.
- Pre-releases are excluded unless the specifier or `--pre` allows them, per PEP 440 ordering. A public pre-release does not beat a private stable release under default settings.
- PyPI rejects uploads whose version contains a local version segment (the `+local` part of PEP 440). Internal builds stamped like `1.4.0+internal.7` therefore cannot be mirrored onto PyPI under the same version string, which changes what an equal-version test can even publish.
- Configuration reaches pip from the command line, from `PIP_INDEX_URL` / `PIP_EXTRA_INDEX_URL` environment variables, and from `pip.conf` / `pip.ini` files at global, user, and site level, with the command line taking precedence. A CI image can therefore carry an extra index that no repository file mentions.
- PEP 503 name normalisation collapses runs of `-`, `_`, and `.` into a single `-` and lowercases. `my_pkg`, `my-pkg`, and `My.Pkg` are the same project to pip and PyPI, even if the private feed treats them as distinct strings.

Other Python tooling adds the source controls pip lacks:

| Tool | Source control | Behaviour |
| --- | --- | --- |
| Poetry | `[[tool.poetry.source]]` with `priority = "primary"`, `"supplemental"`, or `"explicit"` | Explicit sources are used only for packages that name them in `tool.poetry.dependencies`; supplemental sources are consulted after primary ones |
| uv | `[[tool.uv.index]]` plus per-package `[tool.uv.sources]` | The default `--index-strategy first-index` takes versions only from the first index containing the package; `unsafe-best-match` reproduces pip's merged behaviour |
| Pipenv | `[[source]]` blocks in `Pipfile`, per-package `index` assignment | A package assigned to a named source is resolved from that source |

The pip finding to report precisely is therefore not "pip is
insecure" but "this configuration merges indexes, and under a merge
the highest satisfying version wins regardless of origin."

### JVM: Maven and Gradle repository ordering

Maven's effective repository list comes from the super POM (which
contributes Maven Central), the project `pom.xml`, profiles, and
`~/.m2/settings.xml`. Points that decide confusion outcomes:

- Repositories are consulted in declaration order for a given artefact; the first repository that contains the requested version supplies it. Order in the effective POM is therefore a security property, and it can be inspected with `mvn help:evaluate` or the effective-POM output rather than guessed from one `pom.xml`.
- `settings.xml` mirrors rewrite repository URLs before resolution. A `<mirrorOf>*</mirrorOf>` mirror sends every repository, including Central, through one internal host, which is the standard single-entry-point pattern. `mirrorOf` also supports exclusions such as `*,!internal-repo`, so one mis-typed mirror entry can silently exempt exactly the repository that mattered.
- Plugin repositories are a separate list (`<pluginRepositories>`) with their own defaults. An estate can be correctly ordered for dependencies and completely unordered for build plugins, and plugins execute during the build by design.
- Release and snapshot handling differ. Timestamped SNAPSHOT selection uses repository metadata timestamps; release selection does not compare freshness across repositories.
- Maven has no lockfile by default. Without a plugin that records and enforces resolved versions, every clean build re-resolves.

Gradle resolves differently, and the differences matter in a test:

- Repositories declared in the `repositories` block are checked in declaration order. For a fixed version, the first repository providing the module wins; for dynamic versions (`1.+`, `latest.release`) and version ranges, Gradle lists versions across repositories before choosing.
- Repository content filtering lets a repository declare which groups, modules, or versions it may serve (`content { includeGroup "..." }`). `exclusiveContent` goes further: modules matching its filter are resolved only from its repository and are excluded from every other repository. That is Gradle's closest equivalent to source mapping.
- Since Gradle 6.8, `dependencyResolutionManagement` in settings can centralise repository definitions, and `RepositoriesMode.FAIL_ON_PROJECT_REPOS` makes a project that declares its own repositories fail the build. Without it, any module's build script can add a repository.
- `gradle/verification-metadata.xml`, when present and enforced, pins expected checksums per artefact, which detects substitution even when the wrong repository supplied the file.

### .NET: NuGet sources and source mapping

NuGet configuration accumulates. `nuget.config` files are applied
from the drive root down to the project directory, then the user
configuration, then the machine-wide configuration, and sources
from every level are combined unless a nearer file clears them.

- Without source mapping, restore queries all enabled sources. Candidates are aggregated across sources, so a version range or a floating version (`1.*`, `1.0.*`) can be satisfied by a higher version from a public source even when the private source holds the intended package. Which source supplies an identical ID and version depends on source order and local cache state, another reason cache control is mandatory in testing.
- A `<clear />` element inside `<packageSources>` removes every source inherited from higher-level configuration files. Its absence is a common finding: a repository ships a correct `nuget.config`, but a user-level file adds the public source back.
- `dotnet nuget list source` shows the effective enabled sources for a directory; run it from the build directory, not from a home directory, or it will show a different answer.

Package source mapping, available since NuGet 6.0, is the
ecosystem's designed control:

- Each `<packageSource>` under `<packageSourceMapping>` lists `<package pattern="..." />` entries. A pattern is either an exact package ID or an ID prefix ending in `*`; `*` alone matches everything.
- When patterns are defined for a source, that source is used only for matching packages. A package that matches no pattern in any source fails restore with an error instead of falling back to an unmapped source.
- If a package matches patterns in more than one source, the longest matching pattern wins, so `Contoso.Library.*` beats `Contoso.*`, which beats `*`.
- Mapping is only as strong as its broadest pattern. Mapping `*` to the public source and a prefix to the private source is the intended shape; mapping `*` to both reintroduces aggregation for everything outside the prefix.

Locking is separate: setting `RestorePackagesWithLockFile` to
`true` generates `packages.lock.json`, and CI restores with
`RestoreLockedMode` (or `--locked-mode` on the CLI) fail if restore
would resolve anything different from the lock file, including a
different version pulled in by a newly visible source.

### Ruby: RubyGems sources and Bundler source blocks

RubyGems keeps a flat, unscoped namespace and a list of remote
sources (`gem sources --list`), with `https://rubygems.org` as the
default. The gem client aggregates metadata across all configured
sources and selects the highest version satisfying the requirement,
so a second source added for one purpose exposes every gem name to
that source's ordering rules, and vice versa.

Bundler narrows this considerably, and the narrowing is the test
surface:

- The Gemfile's top-level `source` is the default for every gem not otherwise assigned. Declaring more than one global source produces a Bundler warning precisely because the resolution becomes ambiguous; treat that warning in a build log as a finding seed.
- A `source "https://private.example/" do ... end` block restricts the gems declared inside it to that source only. Unlike pip's extra index, this is a true per-gem binding: Bundler will not satisfy a block-declared gem from the global source.
- `Gemfile.lock` records each source in its own `GEM` section with its `remote:` line, and lists the gems resolved from it underneath. The lockfile therefore states provenance directly, which makes it one of the easiest ecosystems to audit.
- Mirrors configured with `bundle config mirror.<original-url>` rewrite a source URL at resolution time. A stale mirror entry can redirect a correctly declared private source to a host the estate no longer controls.

## Discovering internal package names

Phase 1 inventory is only complete when it includes names that no
manifest in the repository admits to. Internal names escape through
predictable channels; work through them systematically, using only
artefacts the authorising organisation owns or has published.

| Channel | What it reveals | Where to look |
| --- | --- | --- |
| Committed resolver configuration | Private feed hostnames, scope names, index URLs | `.npmrc`, `pip.conf`, `nuget.config`, `settings.xml` in public repositories |
| Lockfiles in public repositories | Exact internal names, versions, and resolved source URLs | Any lockfile committed alongside open-source code that shares build infrastructure |
| JavaScript bundles | Package names and versions embedded in `node_modules` paths inside source maps and bundled licence headers | Published `.js.map` files, Electron application bundles (`app.asar` contains a real `package.json`) |
| Public CI logs | Resolver error text quoting the exact name, and sometimes the feeds searched | Open-source projects built on the same estate, failed public builds |
| Error messages in issues and forums | Copy-pasted resolver failures naming internal packages | The organisation's own public issue trackers and support posts |
| Container images | Manifests and install commands preserved in image layers | Published images from the estate, inspected layer by layer |
| Shipped desktop and mobile apps | Dependency manifests bundled with the product | Installed application contents owned by the organisation |
| Documentation and screenshots | Names in install examples, dashboards, and build screenshots | Public docs, talks, and blog posts from the estate |

Error messages deserve their own pass, because each ecosystem
leaks differently:

| Ecosystem | Characteristic leak |
| --- | --- |
| npm | `npm error 404 Not Found - GET https://registry.npmjs.org/@scope/name` publishes the scope and name to anyone who sees the log |
| pip | `ERROR: Could not find a version that satisfies the requirement name==x.y.z (from versions: none)` confirms the name and the expected version |
| NuGet | Error NU1101 states the package was not found in any source; NU1102 lists the versions that were found per source, disclosing what the private feed holds |
| Maven | `Could not find artifact group:artifact:version in <repository id>` discloses coordinates and the repository identity together |
| Bundler | `Could not find gem 'name (x.y.z)' in source at ...` names both the gem and the private source URL |

Method for turning leaks into an inventory:

1. Collect candidate names from every channel above; record the channel and artefact for each name, because provenance decides how much you trust it.
2. Normalise each name per ecosystem rules (PEP 503 normalisation for Python, case rules for NuGet IDs, hyphen and underscore handling elsewhere) and note collisions created by normalisation itself.
3. Cross-reference candidates against the private feed. A referenced name that the private feed does not hold is the highest-priority inventory item: either the reference is stale, or the build already resolves it from somewhere else.
4. Cross-reference against the public registry only for names inside namespaces you own or are authorised to check, and record existence, never payload.
5. Feed every confirmed name back into the Phase 1 inventory for owner confirmation before any marker work begins.

Discovery stops at names. Reading another organisation's leaked
manifest may be how a name surfaces during research reading, but
testing against a name you do not own is outside this skill, as the
scope section states.

## Version-number strategy: what actually wins

The original published dependency-confusion research popularised
publishing a very high version number so the resolver would prefer
the public package. That works only where the requirement actually
admits the high version. A test that publishes one inflated version
and stops has measured the requirement strings, not the resolver.

| Requirement shape | Does a higher public version win? |
| --- | --- |
| Open range (`>=1.0`, `*`, `latest`) | Yes, in merged-source resolvers; this is the classic exposure |
| Caret / compatible range (npm `^1.2.3`, Bundler `~> 1.2`) | No; the range caps below the next breaking version, so inflation outside the cap is ignored |
| Floating (NuGet `1.*`, Gradle `1.+`) | Only inside the floated segment; `99.0.0` does not satisfy `1.*` |
| Maven range `[1.0, 2.0)` | Only inside the range; versions outside are not candidates |
| Exact pin (`==1.2.3`, `1.2.3` with lockfile enforcement) | No higher version is considered at all |
| Exact pin, no lockfile, private source silent | The same version from another source can be selected; version strategy is irrelevant and source priority is everything |

Realities that complicate the simple picture:

- Prerelease ordering cuts both ways. Internal builds are often stamped as prereleases (`1.4.0-internal.5` in semver, where a prerelease sorts below its own release). A public plain `1.4.0` outranks it under an open range even though the numbers look equal.
- Local version segments in Python sort after the public version they extend, and, as noted above, cannot be uploaded to PyPI at all, so the public twin of an internally stamped version necessarily carries a different string.
- Most resolvers do not compare publication timestamps across sources for release versions. Freshness wins ties only in snapshot-style systems (Maven SNAPSHOT metadata) and in human reasoning, not in npm, pip, or NuGet release selection.
- Registries impose their own ceilings: version strings must parse under the ecosystem's rules, some registries reject implausible or abusive version spam, and a yanked or deleted version may remain resolvable for existing lockfiles while disappearing for fresh resolution. Record the registry's response to each marker version as evidence.
- A lockfile collapses the whole question. When the lockfile is present and enforced, the recorded version and source are installed regardless of what any registry now offers, which is why the lockfile-regenerated variation exists: it is the moment version strategy becomes live again.
- Defensively, raising internal version numbers is an arms race, not a control. It can be a temporary mitigation while source mapping is rolled out, and the report should label it exactly that.

For marker design this means the three-version ladder in Phase 3
is not ceremony. Publish the equal, higher-in-range, and
higher-out-of-range variants your scope permits, and let the
results show which requirement shapes in the real manifests are
actually exposed.

## Prevention configuration by ecosystem

Each ecosystem has exactly one configuration shape that removes
ambiguity rather than reducing it. Anything weaker should be
reported as partial.

### npm: pin the scope, or own the default registry

```ini
# .npmrc, committed with the project
@myorg:registry=https://npm.internal.example.com/
//npm.internal.example.com/:_authToken=${NPM_TOKEN}
registry=https://registry.npmjs.org/
```

Scoped names are safe under this shape. Unscoped internal names
are not protected by it at all; for those, `registry` itself must
point at the private registry, with the private registry proxying
public packages, so no install ever talks to the public registry
directly.

### pip: one index that aggregates, never two that merge

```ini
# pip.conf
[global]
index-url = https://pypi.internal.example.com/simple
```

There is deliberately no `extra-index-url` line. Because pip
merges indexes, the only sound pip-native posture is a single
index: an internal repository manager that hosts private packages
and proxies the public ones. Where that is impossible, move the
project to a tool with per-package source binding (Poetry explicit
sources or uv `[tool.uv.sources]`) and record pip itself as the
residual risk. Adding `--require-hashes` with a fully hashed
requirements file additionally pins artefact content, so a
same-version substitution fails verification.

### Maven and Gradle: one entry point, enforced order

For Maven, route everything through the internal repository
manager in `settings.xml`:

```xml
<mirrors>
  <mirror>
    <id>internal</id>
    <mirrorOf>*</mirrorOf>
    <url>https://maven.internal.example.com/repository/group</url>
  </mirror>
</mirrors>
```

For Gradle, combine centralised repositories with exclusive
content for internal groups:

```groovy
// settings.gradle
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        exclusiveContent {
            forRepository {
                maven { url 'https://maven.internal.example.com/repository/private' }
            }
            filter { includeGroup 'com.myorg.internal' }
        }
        mavenCentral()
    }
}
```

### NuGet: source mapping with a cleared source list

```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <packageSources>
    <clear />
    <add key="nuget.org" value="https://api.nuget.org/v3/index.json" />
    <add key="internal" value="https://nuget.internal.example.com/v3/index.json" />
  </packageSources>
  <packageSourceMapping>
    <packageSource key="internal">
      <package pattern="MyOrg.*" />
    </packageSource>
    <packageSource key="nuget.org">
      <package pattern="*" />
    </packageSource>
  </packageSourceMapping>
</configuration>
```

The `<clear />` is load-bearing: without it, sources from user and
machine configuration files join the list the mapping was written
for. Commit this file with the solution and enable locked-mode
restore in CI.

### RubyGems and Bundler: source blocks, one global source

```ruby
# Gemfile
source "https://rubygems.org"

source "https://gems.internal.example.com" do
  gem "myorg-internal-toolkit"
end
```

Keep exactly one global source. Every internal gem lives in a
source block, which binds it to the private source exclusively,
and the resulting `Gemfile.lock` sections make the binding
auditable after the fact.

### Control strength summary

| Ecosystem | Full-strength control | Weaker substitute often mistaken for it |
| --- | --- | --- |
| npm | Scope mapping committed per project, or private default registry | Reserving the name on the public registry |
| pip | Single aggregating index, or a tool with explicit per-package sources | Ordering index flags, or trusting version numbers |
| Maven | `mirrorOf=*` to an internal group repository | Declaring the private repository first in one `pom.xml` |
| Gradle | `exclusiveContent` plus `FAIL_ON_PROJECT_REPOS` | Repository order alone |
| NuGet | Package source mapping with `<clear />` and locked restore | Disabling a source on one developer machine |
| Bundler | Source blocks for every internal gem | A second global source listed first |

## Detection: registry monitoring and lockfile auditing

Prevention drifts. Detection is what notices the drift, and it has
three independent vantage points; a mature estate runs all three.

### Watch the public registries for your own names

- Poll the public registry's official API or metadata endpoint for each internal name on a schedule: the npm registry document for the package, the PyPI JSON API, the NuGet registration and search APIs, the RubyGems API, and Maven Central's search API. A name that returns a result you did not publish is a detection event, not a curiosity.
- Track the owning account, not just existence. A name held by your own organisation's public account is the governance reservation working; the same name held by any other account is an incident.
- Include normalisation variants in the watchlist: hyphen, underscore, and dot forms in Python; case variants for NuGet IDs; hyphenated and concatenated forms elsewhere.
- Watch the private feed's side too. Repeated not-found requests for an internal name in the private feed's access log mean some client is resolving without the private configuration, or resolving in the wrong order, and is one public publication away from confusion.

### Audit lockfiles for source, not just version

Lockfiles are the estate's own record of what was actually
installed. Audit the source field per ecosystem:

| Ecosystem | Where the source is recorded |
| --- | --- |
| npm | `resolved` URL per package in `package-lock.json`; the hostname must be the expected registry |
| Yarn Berry | `resolution` and checksum entries in `yarn.lock`, with the registry implied by the resolver protocol recorded per entry |
| pip (raw) | Nothing; a plain `requirements.txt` records no source, which is itself an audit finding |
| Pipenv | `Pipfile.lock` records the source name per package where multiple sources exist |
| Poetry | `poetry.lock` carries a `source` block per package resolved outside the primary source |
| Maven | No lockfile by default; audit the effective repository list and build logs instead |
| Gradle | Build logs and `verification-metadata.xml`; repository of origin is otherwise not persisted |
| NuGet | `obj/project.assets.json` records the restore sources and the package paths used |
| Bundler | `Gemfile.lock` groups gems under `GEM` sections headed by their `remote:` |

A CI gate that fails when a lockfile's recorded source leaves an
allowlist of hostnames converts this audit from a periodic review
into a standing control. Pair it with a lockfile-diff review rule:
any pull request that changes a package's source while keeping its
name and version is escalated, because that diff is the exact
signature of a confusion event.

### Alert on resolution behaviour in CI

- Capture resolver logs centrally and alert when an internal name is recorded against a public source hostname, whatever the build outcome.
- Generate an SBOM per build and diff the supplier and download-location fields against the previous build; a source change for an unchanged version is the highest-signal diff an SBOM can produce.
- Keep marker retests scheduled after registry, base-image, and package-manager upgrades, and treat a retest that suddenly reaches the marker endpoint as a Sev-worthy regression.
- Retain private feed query logs long enough to reconstruct which builds asked for a name during a suspected exposure window; without them, the exposure window in the report is guesswork.

## Worked walkthrough

Local-only lab: two package indexes on your own machine, one private name,
and a resolver configuration that merges them. No public registry is
touched, nothing is published, and the marker package only prints its
origin. This proves the resolution mechanism and the fix, which is the
whole finding.

> [!CAUTION]
> Never publish a confusion package to a public registry outside a
> written authorisation naming that exact act. The lab below needs no
> publication at all.

### Step 1 - Build two local indexes

Create two folders laid out as simple indexes, each holding one wheel of
the same private name at different versions. The "private" index holds
version 1.0; the "public" stand-in holds version 9.9 with a marker.

```bash
mkdir -p lab/private-index/lab-internal-lib lab/public-index/lab-internal-lib
# Build minimal wheels with a build backend you already trust, or place
# pre-built lab wheels here. Each wheel's package prints its origin:
#   private 1.0 -> "origin: private index"
#   public  9.9 -> "origin: PUBLIC index (confusion marker)"
ls lab/private-index/lab-internal-lib lab/public-index/lab-internal-lib
```

Serve each folder over local HTTP or reference it as a file index,
following pip's documentation for `--index-url` and
`--extra-index-url`. Record exact URLs in the lab register.

### Step 2 - Reproduce the merge

```bash
# Vulnerable shape: main index private, extra index public.
# pip documents no priority between indexes; best version wins.
python3 -m venv lab/venv-vuln
lab/venv-vuln/bin/pip install \
  --index-url http://127.0.0.1:8801/simple/ \
  --extra-index-url http://127.0.0.1:8802/simple/ \
  lab-internal-lib
lab/venv-vuln/bin/python -c "import lab_internal_lib; print(lab_internal_lib.ORIGIN)"
```

Expected lab result: version 9.9 installs and the marker prints the
public origin, although the private package existed all along. Capture
the resolver output verbatim; it is the evidence.

### Step 3 - Apply the fix and re-test

```bash
# Fixed shape: one index only, aggregating public packages through a
# proxy you control that blocks public versions of private names.
python3 -m venv lab/venv-fixed
lab/venv-fixed/bin/pip install \
  --index-url http://127.0.0.1:8801/simple/ \
  lab-internal-lib
lab/venv-fixed/bin/python -c "import lab_internal_lib; print(lab_internal_lib.ORIGIN)"
```

Expected lab result: version 1.0 from the private index. Then repeat the
pair for one more ecosystem you use — npm scope mapping or NuGet source
mapping from the prevention section — because each resolver fails and is
fixed differently.

### Step 4 - Turn the lab into controls

- Inventory private names and check each against the public registry
  read-only; unclaimed names are the risk register.
- Grep build configuration for merge shapes: `--extra-index-url`,
  unscoped internal npm names, multiple NuGet sources without mapping.
- Add lockfile source auditing to CI: a version bump is routine, a
  source change for the same name is an alert.
- Reserve or scope names where the ecosystem allows, and record which
  names remain unresolvable-by-design versus merely unclaimed today.

| Lab artefact | Proves | Client equivalent |
|---|---|---|
| Two local indexes, one name | Merge mechanism, no publication needed | Resolver config review |
| Marker origin print | Which source won, unambiguously | Inert marker under authorisation |
| Fixed single-index install | Control closes the gap | Proxy index with name blocking |
| Config grep results | Where merge shapes hide | CI check for regression |


## Sources & references

- Birsan, A. "Dependency Confusion: How I Hacked Into Apple, Microsoft
  and Dozens of Other Companies", February 2021 — original disclosure
  across npm, PyPI, and RubyGems; summarised in CSO Online, "Dependency
  confusion explained":
  https://www.csoonline.com/article/570433/dependency-confusion-explained-another-risk-when-using-open-source-repositories.html
- pip documentation, "pip install":
  https://pip.pypa.io/en/latest/cli/pip_install/ — no priority between
  indexes; the best version match wins, the confusion mechanism itself.
- npm documentation, "npmrc":
  https://docs.npmjs.com/cli/v8/configuring-npm/npmrc/ — scoped
  registry mapping in `.npmrc` and per-registry credential scoping.
- Microsoft Learn, "NuGet 6.0 Release Notes":
  https://learn.microsoft.com/en-us/nuget/release-notes/nuget-6.0 —
  package source mapping introduced against dependency confusion.
- Microsoft Learn, "NuGet Warning NU1507":
  https://learn.microsoft.com/en-us/nuget/reference/errors-and-warnings/nu1507
  — multiple sources without source mapping, and the recommended fix.
- MITRE ATT&CK T1195.001 Compromise Software Dependencies and
  Development Tools — the supply-chain technique this weakness enables.
- Huntrule, "What Is Dependency Confusion?":
  https://huntrule.com/blog/what-is-dependency-confusion — resolver
  behaviour per ecosystem, pip's warning quoted.
- Safeguard, "Anatomy of an npm Dependency Confusion Attack":
  https://safeguard.sh/resources/blog/anatomy-of-an-npm-dependency-confusion-attack
  — npm-side mechanics and scope-based defence.
- Feed-vendor guidance (Azure Artifacts, Artifactory, Nexus) on upstream
  sources and blocking public versions of private names — consult the
  current documentation for your exact product.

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

<!-- usage:start -->


## Paket skrip — cara pakai

dependency-confusion - supply-chain exposure in manifests and CI.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/dependency_confusion.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py dependency-confusion --help
```

Sinopsis: `usage: dependency_confusion [-h] [--max MAX] [--squat] [--timeout TIMEOUT] [--evidence EVIDENCE] [root]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py dependency-confusion --max 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py dependency-confusion --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--max MAX` | — |
| `--squat` | generate typosquat kandidat |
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
