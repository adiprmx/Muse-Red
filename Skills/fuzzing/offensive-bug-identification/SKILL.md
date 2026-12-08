---
name: offensive-bug-identification
description: Identify real bugs in authorized codebases through code review patterns and static analysis triggers, separating exploitable defects from noise before any dynamic testing begins.
---

# Bug Identification

Find the defect first, prove it second, and never call a pattern match a vulnerability until a reachable path and a concrete impact have been shown.

## Overview
Level: Operator

Bug identification is the disciplined front end of offensive security work.
Before fuzzing, exploitation research, or a formal report, an analyst has to
answer three plain questions about a piece of code:

1. What exactly is wrong here?
2. Can an attacker-controlled value actually reach the wrong code?
3. What happens, measurably, when it does?

This skill covers the manual and tool-assisted review work that answers those
questions. It is about reading code with an attacker's model of data flow and
a defender's standard of evidence at the same time.

A bug is not a suspicious function name. A bug is not a linter warning. A bug
is a specific place where the program's assumptions about input, state, size,
type, lifetime, or privilege diverge from what can actually occur, in a way
another party can influence.

Key distinctions used throughout this skill:

| Term | Meaning in this skill |
|---|---|
| Defect | Any deviation from intended or safe behaviour in code |
| Bug | A defect confirmed to exist in a specific build or revision |
| Trigger | An input, state, or sequence that exercises the defect |
| Reachability | Proof that attacker-influenced data can reach the defect |
| Vulnerability | A bug with demonstrated security impact under a threat model |
| Finding | A documented bug with evidence, path, and impact assessment |
| False positive | A reported pattern that cannot occur or has no effect |
| False negative | A real bug the review process failed to surface |

Why identification deserves its own discipline: most codebases contain far
more warnings than real bugs, so triage is the work; dynamic testing is
expensive and good identification points it at real targets; a fuzzer finds
crashes while identification explains which crashes matter; and findings
that cannot be reproduced waste engineering trust quickly.

The core method is consistent across languages and platforms: map where
untrusted data enters, follow it through transformations and storage, note
every place a decision trusts it without re-validating it, check the
assumptions at each sink (size, type, lifetime, privilege, state), confirm
with the smallest possible trigger in an authorized environment, and record
the path so another analyst can walk it without your narration.

This skill assumes authorized research only: your own code, a codebase you
have been engaged to review, an open-source target studied under its licence
and disclosure norms, or a deliberately vulnerable training target.

## When to use

Use this skill when:

- Starting a security review of a codebase you have not seen before.
- Triaging output from a static analyser, linter, or dependency scanner.
- Preparing targets and harnesses for a fuzzing campaign.
- Investigating a crash to decide whether it is a security bug or a nuisance.
- Reviewing a patch, pull request, or diff for newly introduced defects.
- Auditing a parser, decoder, deserializer, or protocol handler.
- Checking a service that handles files, archives, images, or documents.
- Following up a bug bounty report or advisory that lacks technical detail.
- Building a threat model and needing concrete defect hypotheses to test.
- Teaching review: turning vague suspicion into a testable claim.

Do not use this skill as a substitute for:

- A full penetration test of a running system you have not scoped.
- Dynamic fuzzing itself, which needs its own harness and corpus work.
- Exploit development beyond confirming reachability and basic impact.
- Legal or compliance sign-off on a product's security posture.
- Review of code you have no right to access or test.

## Authorization & scope

Record target, scope, and permission BEFORE any active step. No exceptions.
Reading code you were given is low risk; running triggers, building modified
binaries, scanning a deployed service, or sharing findings is not.

Before starting, write down:

| Item | What to record |
|---|---|
| Target | Repository, product, component, and exact version or commit |
| Owner | Who owns the code and who can authorize testing of it |
| Permission | Written authorization, engagement letter, or licence basis |
| Scope in | Components, languages, endpoints, and environments included |
| Scope out | Components, third parties, and production systems excluded |
| Environment | Local copy, staging, lab, or production, stated explicitly |
| Data rules | What test data may be used; never real user data by default |
| Disclosure | Who receives findings, in what form, and on what timeline |
| Stop conditions | Events that pause work, such as touching out-of-scope data |
| Time window | When active testing may occur, if a live system is involved |

Authorization rules:

- If permission is verbal, confirm it in writing before active testing.
- If scope is ambiguous, ask the owner; do not resolve ambiguity by testing.
- Open-source code may be read under its licence, but probing a live service
  run by its maintainers is a separate act that needs its own basis.
- A bug bounty programme authorizes only what its published policy says,
  on the assets it lists, by the methods it permits.
- Client code stays confidential. Do not paste it into public tools,
  public issue trackers, or external services without explicit approval.
- Test triggers only in an environment you control or are cleared to use.
- If you find data that is not yours, stop, record the fact, and notify
  the authorizing party. Do not explore it to prove a point.
- Keep a working log from the first hour. Memory is not a scope record.

Scope statement, in plain text: target, version or commit, authorized by,
date, in scope, out of scope, permitted methods (code review, static
analysis, local build, local trigger, staging tests, production tests),
data handling, disclosure path, and stop conditions. If any item is blank,
the active part of the work has not started, however much reading is done.

## Workflow

### Phase 1 - Intake and inventory

1. Record authorization and scope using the template above.
2. Obtain a clean, identified copy of the code: commit hash or release tag.
3. Inventory languages, frameworks, build system, and test layout.
4. List entry points: network listeners, file inputs, APIs, CLI arguments,
   environment variables, IPC, message queues, and deserialization points.
5. List trust boundaries: user to service, tenant to tenant, client to
   server, parser to core logic, plugin to host, guest to hypervisor.
6. Note third-party dependencies and their versions for later checking.
7. Identify the security-sensitive sinks present: memory writes, command
   execution, SQL, file paths, template rendering, privilege changes.
8. Write an initial component map, even if it is rough. Revise it later.

### Phase 2 - Threat model in miniature

9. Name the attacker: remote unauthenticated, authenticated low-privilege,
   local user, another tenant, malicious file provider, malicious server.
10. Name what the attacker controls byte-for-byte, and what they only
    influence indirectly.
11. Name the assets at risk: data, integrity, availability, credentials,
    execution, neighbouring tenants.
12. Rank components by exposure times impact. Review in that order.
13. State assumptions the code appears to make about its callers.
14. Mark assumptions that an attacker can violate. Those are hypotheses.

### Phase 3 - Pattern-driven manual review

15. Read entry points first, then follow data inward.
16. Apply the code review patterns in the Techniques section.
17. For each suspicious site, note file, line, variable, and assumption.
18. Track taint manually: source, transformations, sanitizers, sink.
19. Check whether each sanitizer is complete for the sink's context.
20. Look sideways: sibling functions often share a copied defect.
21. Check error paths as carefully as success paths.
22. Check cleanup code: frees, closes, rollbacks, and unlocks.
23. Record dead ends as well as hits, so the work is not repeated.

### Phase 4 - Static analysis

24. Choose analysers matched to the language and defect classes sought.
25. Run them on the exact revision under review, with versioned config.
26. Save raw output before filtering. Filtering is an editorial act.
27. Deduplicate by root cause, not by warning text.
28. Triage each cluster: true pattern, unreachable, guarded, or unknown.
29. Promote unknowns to manual review rather than discarding them.
30. Feed confirmed patterns back as custom rules where the tool allows.
31. Record tool, version, ruleset, and command for reproducibility.

### Phase 5 - Confirmation

32. For each high-value candidate, build the smallest trigger you can.
33. Run triggers only in the authorized local or lab environment.
34. Prefer a unit test, harness, or debugger session over a live service.
35. Observe the failure directly: exception, sanitizer report, wrong
    output, unexpected state change, or information returned.
36. Test the negative case: a neighbouring valid input should still work.
37. Check whether the trigger needs special state, timing, or privileges.
38. Decide: confirmed bug, plausible but unconfirmed, or refuted.
39. Never upgrade a candidate to a finding on pattern evidence alone.

### Phase 6 - Classification and severity

40. Classify the defect using a consistent taxonomy of bug classes.
41. Assess reachability: who can trigger it, from where, with what effort.
42. Assess impact honestly: crash, data exposure, integrity loss,
    privilege change, or only internal inconsistency.
43. Note preconditions and any mitigating controls already present.
44. Assign severity with reasoning, not just a label.
45. Separate severity from priority: an easy fix for a medium bug may
    still be scheduled first by the owner. That is their decision.

### Phase 7 - Reporting and handover

46. Write each finding in Evidence, Finding, Path form (see below).
47. Attach the minimal trigger or the exact steps to reproduce.
48. State the affected versions and the revision tested.
49. Suggest a fix direction at the level of the broken assumption.
50. Hand over through the agreed disclosure path only.
51. Retain your working log and raw tool output until the owner closes
    the finding or the agreed retention period ends.
52. If the owner disputes a finding, reproduce it together rather than
    arguing from notes.

## Techniques

### Code review patterns

Read for broken assumptions. The table below is the working checklist.
Each row names a pattern, where it hides, and the question that exposes it.

| Pattern | Typical hiding place | Review question |
|---|---|---|
| Length used before it is validated | Parsers, network framing | Can the claimed length exceed the real buffer or payload? |
| Integer arithmetic on sizes | Allocation, copy length, indexing | Can addition or multiplication wrap at this type's width? |
| Signed value used as size or index | Array access, allocation | Can a negative value reach a context expecting unsigned? |
| Length from the input itself | File and protocol headers | Is the declared length checked against bytes actually present? |
| Copy with destination size assumed | String and buffer handling | Is the bound the destination capacity or the source length? |
| Off-by-one in loop or terminator | String building, ring buffers | Does the last iteration write one element too far? |
| Allocation size differs from use size | Struct and array allocation | Do allocation and later writes use the same computed size? |
| Use after free | Async callbacks, error cleanup | Can this pointer be used after any path that releases it? |
| Double free | Shared ownership, error paths | Can two code paths both release the same object? |
| Uninitialized value read | Struct fields, stack buffers | Is every field set on every path before first use? |
| Null dereference after optional lookup | Maps, caches, registries | Is the result checked before use on all paths? |
| Type confusion | Casts, unions, deserialization | Can data of one type be interpreted as another here? |
| Race on shared state | Caches, counters, singletons | Can two threads interleave to break the invariant? |
| Check-then-use gap (TOCTOU) | File access, permission checks | Can the object change between the check and the use? |
| Missing authentication check | Individual handlers or routes | Does every sibling handler enforce the same check? |
| Missing authorization check | Object access by ID | Is ownership verified, or only existence? |
| Trusting a client-supplied role or flag | Request bodies, tokens, headers | Can the caller simply assert the privileged value? |
| Injection through string building | SQL, shell, LDAP, templates | Is user data ever concatenated into a parsed language? |
| Path built from input | File download, upload, include | Can separators or dot segments escape the intended root? |
| Deserialization of untrusted data | Object streams, pickled data | Can the payload specify types or trigger constructors? |
| Unsafe reflection or dynamic loading | Plugin systems, config | Can input name the class, module, or library loaded? |
| SSRF-shaped URL fetching | Webhooks, importers, previewers | Can the caller point the server at internal addresses? |
| Redirect handling without validation | OAuth, login flows | Can the return target leave the trusted domain set? |
| Weak or homegrown cryptography | Token generation, storage | Is a standard primitive used, with a proper random source? |
| Secrets compared unsafely or logged | Auth code, debug logging | Do secrets leak into logs, errors, or timing differences? |
| Error messages revealing internals | API responses, stack traces | Does the error disclose paths, queries, or versions? |
| Default configuration left permissive | Sample configs, installers | Do defaults grant more than a fresh deployment needs? |
| Disabled security control in a branch | Feature flags, debug modes | Does any reachable configuration turn the control off? |
| Parser differential | Two parsers for one format | Can two components disagree on what the input means? |
| Encoding confusion | Unicode, URL, HTML contexts | Is data decoded once, and encoded for the right context? |
| Resource exhaustion without limits | Decompression, XML, image size | Is there a cap on expanded size, depth, and count? |
| Recursion on attacker data | Parsers, tree walkers | Can nesting depth exhaust the stack? |
| Regular expression backtracking | Validation patterns | Can crafted input cause catastrophic backtracking? |
| Time and state confusion | Tokens, sessions, workflows | Can steps be replayed, reordered, or skipped? |

### Static analysis triggers

Static analysis earns its keep when its warnings are treated as triggers
for review, not verdicts. Use these trigger categories deliberately.

| Trigger category | Example signal | Manual follow-up |
|---|---|---|
| Taint flow source to sink | Input reaches SQL, shell, or HTML | Verify every sanitizer on the path, in context |
| Buffer operation warning | Unbounded or mis-bounded copy | Compute worst-case length by hand |
| Integer warning | Narrowing, overflow, sign change | Check ranges at the values an attacker controls |
| Lifetime warning | Use after scope, dangling reference | Trace ownership across all exit paths |
| Null warning | Possible null dereference | Find the path where the value is null |
| Concurrency warning | Unsynchronized shared access | Identify the second thread or async path |
| API misuse | Deprecated or unsafe function | Check whether the safe alternative changes semantics |
| Hardcoded secret pattern | String resembling a key or password | Confirm whether it is live, test-only, or a fixture |
| Weak crypto pattern | Weak hash for passwords, weak RNG | Determine what the value protects |
| Injection pattern | String-built query or command | Trace each interpolated variable to its source |
| Path pattern | Input joined into a filesystem path | Test traversal sequences in a local build |
| Deserialization pattern | Unsafe loader on external data | Check type restrictions and integrity checks |
| Missing check pattern | Handler without auth annotation | Compare against sibling handlers |
| Complexity hotspot | Very long function, deep nesting | Read manually; tools and humans both miss things here |
| Churn hotspot | File changed very often | Review recent diffs for rushed fixes |
| Dead validation | Check whose result is unused | Determine what the check was meant to guard |
| Suppressed warning | Analyser suppression comment | Read the justification; verify it still holds |
| Dependency advisory | Vulnerable version in manifest | Check whether the vulnerable code path is used |
| Configuration finding | Permissive policy or header | Confirm the setting reaches production builds |
| Secret in history | Key in an old commit | Treat as live until the owner proves rotation |

Triage discipline: group by root cause (fifty warnings may be one copied
helper), sample each cluster before any bulk disposition, record why each
cluster was closed, treat a suppression as a claim needing evidence, and
re-run after fixes on the same revision baseline to prove closure.

### Source, sanitizer, sink analysis

Most identification work reduces to three lists per component.

| Role | Examples |
|---|---|
| Sources | Request parameters, headers, uploaded files, sockets, environment, database rows written by others, message queues, clipboard, IPC |
| Sanitizers | Length checks, allowlist validation, parameterized queries, output encoding, canonicalization, type checks, range checks, signature verification |
| Sinks | Memory copy, allocation, array index, SQL execution, shell execution, file open, HTML output, template render, privilege grant, deserialization |

Rules for judging a sanitizer: it must run on every path from source to
sink including error paths, match the sink's grammar (HTML encoding does
not fix SQL), run after the final transformation, and follow
canonicalization; an allowlist beats a blocklist, a client-side check is
presentation rather than a sanitizer, and a check in another component is
a claim about that component that still needs verification.

### Diff and patch review

Reviewing a change is higher-yield than reviewing cold code, because the
author's intent is visible and regressions cluster near edits.

| Diff signal | What to check |
|---|---|
| Bounds check removed or loosened | Was it load-bearing? Test the old failing input |
| New parser or format branch | Validation maturity, fuzz target candidate |
| Error handling simplified | Leaked resources, skipped cleanup, swallowed errors |
| Lock removed or narrowed | New race window on shared state |
| Permission check moved | Paths that now reach the sink before the check |
| Dependency upgraded | Behaviour changes, new defaults, advisory history |
| Refactor of size or index math | Overflow, sign, and off-by-one regressions |
| New default in configuration | Deployments that inherit it silently |
| Test deleted or weakened | The behaviour it pinned may now be unguarded |
| Fix for a public advisory | Incomplete variants of the same root cause nearby |

Variant analysis: when one bug is confirmed, search the codebase for its
siblings. The same author, helper, or copied block usually repeats it.
Variant analysis is often the highest-value hour in a whole review.

### Crash triage as identification

| Crash feature | Identification meaning |
|---|---|
| Write out of bounds | Strong candidate for a security finding |
| Read out of bounds | Possible information disclosure or crash |
| Use after free | Lifetime bug; impact depends on control of the object |
| Type confusion signature | Often high impact; prioritize confirmation |
| Stack exhaustion | Availability issue; check attacker control of depth |
| Null dereference only | Usually low impact unless in privileged context |
| Assertion failure | Broken invariant; investigate what else it protected |
| Sanitizer report without crash | Real defect caught early; treat as confirmed bug |
| Crash needs rare state | Record preconditions; do not dismiss on rarity alone |
| Non-reproducible crash | Preserve the input and environment before anything else |

## Tooling

Tooling supports review; it does not replace it. Keep the toolchain small,
versioned, and reproducible, and record exact invocations in the log.

### Terminal workflow

Use a POSIX shell for search, diffing, and builds; `grep -rn` or
`ripgrep (rg)` for pattern and variant searches; `find` and `wc` for file
inventory; `git log`, `git diff`, and `git blame` for history and patch
review when the target arrives as a repository; `file`, `strings`, and a
hex viewer for supplied binary artefacts; any editor with multi-file
search; and `jq` or similar small parsers for structured tool output.

Example search patterns, adapted to the codebase under review:

```bash
# Dangerous sink candidates in C and C++
rg -n 'strcpy|strcat|sprintf|gets|memcpy|alloca' src/

# String-built queries and commands in application code
rg -n 'execute\(|query\(|system\(|popen\(|eval\(' src/

# Handlers and routes, to compare their authorization checks
rg -n 'route|handler|endpoint' src/

# Suppressed warnings and disabled checks
rg -n 'nosec|noqa|SuppressWarnings|eslint-disable' src/
```

### Static analysis

| Tool class | Use it for | Notes |
|---|---|---|
| Semgrep | Custom pattern and taint rules per codebase | Write rules for confirmed bug patterns; keep rules in version control |
| CodeQL | Deep data-flow queries across a built database | Strong for source-to-sink proof; budget time for database builds |
| Compiler warnings | Lifetime, sign, format, and unused-result defects | Build with warnings visible; treat new warnings in review as triggers |
| Language linters | Unsafe APIs, style-level defect patterns | Useful triage layer, weak as sole evidence |
| Dependency scanners | Known-vulnerable components | Exposure still depends on local usage; verify reachability |
| Secret scanners | Keys and credentials in code and history | A hit is a claim to verify, including rotation status |
| Type checkers | Nullability and type confusion in managed code | Stricter settings surface real defect classes |
| Sanitizer builds | Confirming memory and undefined-behaviour bugs | ASan, UBSan, MSan, TSan builds turn suspicion into observation |

Semgrep and CodeQL guidance: start with maintained official or community
rule packs, then add project-specific rules for your inventoried sources
and sinks; tune rules that fire constantly on safe code, test rules that
never fire against a known bad sample before trusting a clean run, save
the exact ruleset version with the results, and prefer queries that model
your actual sources and sinks over generic packs.

### Build and confirmation tooling

Use the project's own build system unmodified first, a debugger for
stepping a confirmed trigger to the defect site, sanitizer-instrumented
builds, the project test suite extended with a regression test per finding,
a minimal harness or unit test as the durable form of a trigger, and
coverage tooling when available to prove a trigger reached the code. Never
invent local paths, internal tool names, or infrastructure in a report;
describe tools by their real names and versions.

Note-taking: keep one dated working log per engagement and one candidate
register (ID, location, pattern, status, disposition), keep raw outputs
separate from triaged summaries, and reuse the same IDs in the final report
so every finding traces back to its first observation.

## Evidence & reporting

Reports follow the chain: Evidence -> Finding -> Path.

- Evidence: what was observed, where, on what revision, with what input.
- Finding: the defect claim the evidence supports, stated precisely.
- Path: the route from attacker-controlled source to the defect and to its impact, step by step, so a reader can reproduce the reasoning.

### What counts as evidence

| Evidence type | Strength | Notes |
|---|---|---|
| Sanitizer report on a local build | Strong | Names the defect type and location directly |
| Debugger session showing the bad state | Strong | Shows values, not just a crash address |
| Minimal trigger input with observed effect | Strong | Must be reproducible by the reader |
| Test that fails before and passes after a fix | Strong | The ideal closing artefact for a finding |
| Source-to-sink trace with code citations | Medium | Proves reachability on paper; confirm dynamically when possible |
| Analyser warning with manual path trace | Medium | Two independent signals agreeing |
| Analyser warning alone | Weak | A trigger for review, not a finding |
| Pattern match alone | Weak | Never report as a vulnerability |
| Analogy to a bug elsewhere | Weak | A hypothesis, useful for variant search only |

### Finding format

Each finding carries: ID; title naming component, defect class, and
function or handler; severity with one-line reasoning; affected product,
versions, and commit range; location (file, function, line range);
evidence as dated observations with revision and environment; the path
numbered from attacker-controlled source, through transformations and
sanitizer gaps, to the sink where the assumption breaks, ending with the
observed impact; the minimal trigger or steps; preconditions; a fix
direction naming the assumption to restore; and a status of confirmed,
plausible, or refuted.

### Reporting rules

Report the revision tested, separate observed facts from labelled
inference, state preconditions plainly, never claim unobserved impact,
include negative results from neighbouring cases, keep triggers minimal,
write for the engineer who must fix the bug, keep one finding per root
cause with variants listed inside it, show the inputs to any severity
score, and deliver only through the agreed disclosure path.

## Defence notes

Identification work should end with the defender stronger, not just
informed. For every confirmed bug class, note the control that prevents
the class, not only the instance.

| Defect class | Class-level defence |
|---|---|
| Bounds and length errors | Bounds-checked types and APIs, length validation at entry |
| Integer errors | Checked arithmetic, one canonical size type, range tests |
| Lifetime errors | Clear ownership, RAII or GC, sanitizer runs in CI |
| Injection | Parameterized interfaces everywhere; no string-built grammars |
| Broken authorization | Centralized checks, deny by default, per-object ownership tests |
| Path traversal | Canonicalize, then verify the result stays under the root |
| Unsafe deserialization | Data-only formats, type allowlists, integrity checks |
| SSRF | Egress allowlists, metadata address blocking, resolver checks |
| Resource exhaustion | Limits on size, depth, count, time, and expanded output |
| Race conditions | Single ownership, locking discipline, thread sanitizer in CI |
| Information leakage | Generic external errors, detailed logs kept internal only |
| Weak cryptography | Standard libraries, vetted primitives, managed key storage |

Process defences worth recommending: run static analysis in CI on the
project's own rules, gate merges on new high-severity findings with sampled
triage, keep sanitizer builds in the test pipeline, require a regression
test with every security fix, re-run variant analysis after a fix lands,
track suppressed warnings as debt with owners and expiry dates, review
defaults and sample configurations as production code, and prefer safe APIs
so the easy way to write the code is also the safe way.

## Common mistakes

| Mistake | Why it fails | Do this instead |
|---|---|---|
| Reporting a linter warning as a vulnerability | No reachability or impact shown | Triage to a confirmed or refuted candidate first |
| Ignoring reachability | Unreachable bugs consume the report's credibility | Trace source to sink, or label the gap honestly |
| Reading only the happy path | Defects concentrate in error and cleanup code | Review error paths with equal weight |
| Trusting a sanitizer by its name | The check may not match the sink's context | Verify the check against the sink's grammar |
| Checking the client side only | Attackers do not use your client | Validate again at the trust boundary |
| Stopping at the first bug in a file | Siblings usually share the root cause | Run variant analysis before closing the file |
| Assuming framework defaults are safe | Defaults change and are often permissive | Verify the deployed configuration values |
| Skipping dependencies | Vulnerable library code is still your attack surface | Check advisories and local usage together |
| Testing only on the newest version | Users run older versions; scope may include them | State versions tested and untested explicitly |
| Losing the triggering input | Unreproducible findings stall and get closed | Preserve input, environment, and revision immediately |
| Inflating severity for attention | Engineers learn to discount your reports | Score with shown reasoning; accept downgrades gracefully |
| Downgrading a bug because it is old | Age does not reduce reachability | Assess the current exposure as it stands |
| Fixing code during a review engagement | Blurs evidence and exceeds scope | Report; fix only if the engagement explicitly includes it |
| Sharing findings outside the agreed path | Breaks trust and possibly the law | Use the disclosure path recorded at intake |
| Using real user data as test input | Creates a second incident inside the first | Generate synthetic data that exercises the same path |
| Closing a cluster without sampling it | Bulk closure hides the one true bug | Sample every cluster, record the disposition basis |

## Self-check

Before submitting any identification work, confirm each line:

- [ ] Authorization, target, scope, and disclosure path are recorded.
- [ ] The exact revision under review is stated in every artefact.
- [ ] Entry points and trust boundaries were inventoried before deep reads.
- [ ] Every candidate has a source-to-sink note or an honest gap marker.
- [ ] Analyser output was saved raw, then triaged by root cause.
- [ ] Every cluster closed without a finding was sampled, with reasons.
- [ ] Each confirmed bug has a minimal, reproducible trigger.
- [ ] Triggers ran only in an authorized environment.
- [ ] Negative cases near each trigger were tested.
- [ ] Variant analysis was run for every confirmed root cause.
- [ ] Severity is reasoned from reachability and observed impact.
- [ ] No impact is claimed that was not observed or rigorously derived.
- [ ] Evidence, finding, and path are separated and labelled.
- [ ] Fix directions address the broken assumption, not only the line.
- [ ] No real user data was used as test input.
- [ ] No finding was shared outside the agreed disclosure path.
- [ ] The working log would let another analyst repeat the review.
- [ ] Unconfirmed candidates are labelled plausible, not reported as fact.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
