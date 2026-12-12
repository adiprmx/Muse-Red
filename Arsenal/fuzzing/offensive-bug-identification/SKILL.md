---
name: offensive-bug-identification
description: Identify real bugs in authorized codebases through code review patterns and static analysis triggers, separating exploitable defects from noise before any dynamic testing begins.
---

# Bug Identification

Find the defect first, prove it second, and never call a pattern match a vulnerability until a reachable path and a concrete impact have been shown.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Bug identification is the disciplined front end of offensive security work.
Before fuzzing, exploitation research, or a formal report, an analyst has to
answer three plain questions about a piece of code:

1. What exactly is wrong here?
2. Can an attacker-controlled value actually reach the wrong code?
3. What happens, measurably, when it does?

This skill covers the manual and tool-assisted review work that answers those
questions. It is about reading code with an attacker's model of data flow and
a defender's standard of evidence at the same time.

> **The principle:** A bug is not a suspicious function name. A bug is not a linter warning. A bug is a specific place where the program's assumptions about input, state, size, type, lifetime, or privilege diverge from what can actually occur, in a way another party can influence.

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

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No exceptions. Reading code you were given is low risk; running triggers, building modified binaries, scanning a deployed service, or sharing findings is not.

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

```mermaid
flowchart LR
    A["1 · Intake and inventory"] --> B["2 · Threat model in miniature"] --> C["3 · Pattern-driven manual review"] --> D["4 · Static analysis"] --> E["5 · Confirmation"] --> F["6 · Classification and severity"] --> G["7 · Reporting and handover"]
```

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

> [!TIP]
> Tooling supports review; it does not replace it. Keep the toolchain small, versioned, and reproducible, and record exact invocations in the log.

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

## Per-bug-class review-pattern catalogue

The Techniques section gives a general checklist. This catalogue goes one
level deeper: for each major bug class it names the concrete code shapes
that produce the defect, the exact questions to ask at the site, the
signals that raise or lower confidence, and the smallest confirmation
step. Work class by class when a component's profile suggests it, and
work pattern by pattern when reading cold code.

A review pattern is only useful if it ends in a decision. For every site
you flag, record one of three states: confirmed candidate (a trigger or
trace exists), refuted (a specific guard or invariant kills it, named in
the note), or open (the deciding fact is not yet known, stated plainly).
Patterns that accumulate as "interesting" without a state are noise.

### Memory safety

Applies mainly to C, C++, Rust `unsafe` blocks, and any language with a
foreign-function interface into native code. The recurring root cause is
a mismatch between three numbers the code believes about a buffer: how
much was allocated, how much the input claims to contain, and how much is
actually copied, read, or indexed.

| Sub-pattern | Code shape to look for | Deciding question |
|---|---|---|
| Stack buffer overflow | Fixed-size local array filled from input, formatted output, or a loop | Can any input make the write index reach the array length? |
| Heap buffer overflow | Allocation sized by one expression, writes bounded by another | Do the allocation size and the write bound derive from the same value? |
| Out-of-bounds read | Index or offset from input used to read a table, packet, or file region | Is the offset checked against the real length before the read? |
| Integer overflow in size math | `count * size`, `len + header`, allocation from parsed fields | Can the multiplication or addition wrap at the integer type's width? |
| Signedness confusion | Signed length or index converted to an unsigned size parameter | Can a negative value become a huge unsigned size at the call? |
| Use after free | Pointer used after an error path, callback, or container removal frees it | Does any path free the object while another reference survives? |
| Double free | Two owners, or cleanup code that runs on both success and failure | Can the same pointer reach a free operation twice? |
| Use after scope / return | Address of a local stored, returned, or captured by an async task | Does the referent outlive the frame that created it? |
| Uninitialized memory use | Struct or buffer read before all fields are set on every path | Is there a path where a field is read before it is written? |
| Null dereference | Result of allocation, lookup, or parse used without a check | Which path makes the value null, and is it attacker-reachable? |
| Type confusion | Cast between unrelated types, union field punning, unchecked downcast | Can attacker data decide which type interpretation is applied? |
| Format string | Input or input-derived string passed as the format argument | Is the format argument a literal under the programmer's control? |
| Off-by-one | Loop bound `<=` against a length, terminator written at index `len` | Does the final iteration touch index `len` in a buffer of size `len`? |
| Length/terminator confusion | Length-delimited data passed to a function expecting NUL termination | Is termination guaranteed, or assumed from the source format? |
| Iterator invalidation | Container modified while an iterator or reference into it is held | Can insertion or erase happen between taking and using the reference? |

Confirmation ladder for memory-safety candidates, cheapest first:

| Step | Action | What it proves |
|---|---|---|
| 1 | Hand-compute the worst case with the largest values the input format allows | The arithmetic can or cannot exceed the bound |
| 2 | Read all callers of the function for the preconditions they actually enforce | Whether the missing check is supplied upstream |
| 3 | Build with AddressSanitizer and UndefinedBehaviorSanitizer and run the project's tests | Whether existing inputs already trip the defect |
| 4 | Write a minimal harness feeding the computed worst case to the function | Direct observation of the sanitizer report |
| 5 | Confirm the negative case: the largest legitimate input still works | The trigger is a defect, not a misuse of the API |

Signals that raise confidence: the size value comes from the input file
or packet itself; the same function handles both trusted internal data
and untrusted external data; the code was ported from a format with
different length conventions; error paths free resources that the success
path also frees. Signals that lower confidence: a single central length
validation at the entry point that every path passes through; the buffer
is sized from a compile-time constant larger than any format-legal input;
the project builds with sanitizers in CI and the path is well covered by
tests — lower, never zero.

CWE anchors for this class include CWE-787 (out-of-bounds write),
CWE-125 (out-of-bounds read), CWE-416 (use after free), CWE-415 (double
free), CWE-190 (integer overflow or wraparound), CWE-191 (integer
underflow), CWE-476 (null pointer dereference), CWE-457 (use of
uninitialized variable), CWE-843 (type confusion), and CWE-134
(uncontrolled format string). Use the CWE as a classification label only
after the defect is confirmed, not as evidence that it exists.

### Injection

Injection is one root cause wearing many grammars: data and control are
carried in the same channel, and the receiving parser cannot tell them
apart. The review task is identical in every grammar — find where
attacker data enters a string or structure that another component will
parse as instructions.

| Grammar | Typical sink | Review question |
|---|---|---|
| SQL | Query built by concatenation or string formatting | Is every value bound as a parameter, on every query in the file? |
| Shell command | Command string passed to a shell or built for one | Does the call invoke a shell at all, and can data change the command structure? |
| OS command (no shell) | Argument array built from input | Can an argument begin with `-` and be read as an option by the target program? |
| LDAP | Filter or DN built from input | Are filter metacharacters escaped for LDAP's escaping rules specifically? |
| XPath / XQuery | Expression built from input | Is the variable bound by the engine or interpolated into the expression text? |
| NoSQL query | Query object or string built from request JSON | Can the caller supply operators (such as `$where`-style keys) instead of values? |
| HTML / JavaScript output | Page, template, or DOM built with unencoded data | Is encoding matched to the exact context: body, attribute, script, URL? |
| Template engine | Template text itself influenced by input | Can the caller control template source, not just template values? |
| Expression language | Rule, filter, or formula strings evaluated at runtime | Can input reach the evaluator as an expression rather than an operand? |
| Log entry | Log line built from unescaped input | Can input forge new log lines or inject control sequences into log viewers? |
| HTTP header | Header value built from input | Can input contain CR or LF and split the response or forge headers? |
| Email header | Subject, recipient, or sender fields from input | Can input inject additional headers through line breaks? |
| Deserialization-adjacent code | Dynamic evaluation, scripting hooks, plugin loading | Does input name or supply code that the process will execute? |

Per-site review procedure:

1. Identify the sink and name its grammar precisely. "A query" is not
   precise; "a SQL string passed to this driver call" is.
2. List every interpolated or concatenated variable reaching the sink.
3. Trace each variable to its source. Mark which are attacker-controlled,
   which are server-generated, and which are mixed.
4. For each attacker-controlled variable, find the neutralization step and
   judge it against the grammar: parameter binding is structural and
   preferred; escaping is correct only if it matches the grammar's rules
   and the connection's encoding; an allowlist of values is strong when
   the value is meant to be one of a fixed set (identifiers, sort keys,
   table names that cannot be bound as parameters).
5. Check the second-order path: data stored safely today may be read
   later and concatenated into a sink by a different component that
   assumes stored data is trusted. Stored data written by an attacker is
   still attacker data.
6. Check partial parameterization: a query where most values are bound
   but one — often a table name, column name, sort direction, or limit —
   is interpolated is still an injection site.

Common false alarms in this class: values that pass through a strict
allowlist before interpolation; identifiers quoted by a framework's
query builder that the reviewer did not recognize; test and migration
code that never runs against production data. Common misses: injection
through headers and filenames rather than body fields; the administrative
or reporting query nobody reviewed because it is "internal"; error-based
paths where a failed cast still leaks query structure.

CWE anchors: CWE-89 (SQL injection), CWE-78 (OS command injection),
CWE-90 (LDAP injection), CWE-643 (XPath injection), CWE-943 (improper
neutralization in data query logic, covering several NoSQL cases),
CWE-79 (cross-site scripting), CWE-113 (HTTP response splitting), and
CWE-94 (code injection).

### Authorization and access control

Authorization bugs rarely look dangerous line by line. The defect is
usually an absence: a check that exists on nine handlers and not the
tenth, an ownership test applied to reads but not writes, a role verified
at login and then trusted from a client-supplied field ever after.

| Sub-pattern | Where it hides | Deciding question |
|---|---|---|
| Missing function-level check | One route or handler among many similar ones | Does this handler enforce the same check as its siblings? |
| Missing object-level check (IDOR/BOLA) | Handlers taking an object ID from the request | Is the object's owner compared to the caller, or only its existence? |
| Privilege via client assertion | Role, admin flag, or tenant ID taken from request data | Is the privileged value read from server-side session state or from the request? |
| Tenant confusion | Queries scoped by a tenant ID the caller supplies | Is the tenant scope derived from the authenticated identity? |
| Check after action | Handler performs the operation, then verifies permission | Does any effect occur before the check can fail the request? |
| Inconsistent enforcement layer | Check in the UI or client, absent at the API | Does the API itself reject a direct call that skips the client? |
| Verb or method gap | Read endpoint protected, write/delete endpoint not | Are all methods on the resource checked, not just the common one? |
| Indirect reference exposure | Predictable IDs, sequential IDs, IDs in shared URLs | Can an attacker enumerate or guess references to others' objects? |
| Forced browsing | Unlinked administrative or debug endpoints | Does an unlisted route still respond to a direct request? |
| Workflow step skipping | Multi-step processes validated only by page order | Can a later step be invoked without completing an earlier control step? |
| Mass assignment | Request body bound directly to a model object | Can the caller set fields the form never offered, such as role or balance? |
| Authorization in the wrong tier | Microservice trusting a header set by the gateway | Can the service be reached without the gateway, header intact? |

Review method for this class is comparative, not line-by-line:

1. Build the enforcement matrix first: rows are handlers or operations,
   columns are the checks the codebase intends (authenticated, role,
   ownership, tenant scope, step-up confirmation). Fill it from the code,
   not from documentation.
2. Empty cells in the matrix are the candidate list. An empty cell is a
   hypothesis; the deciding test is a direct request as a lower-privilege
   or different-owner identity in an authorized environment.
3. Compare sibling handlers mechanically. Frameworks make the check
   visible as a decorator, annotation, middleware entry, or explicit
   call — whichever form it takes, diff the set of handlers that have it
   against the full handler list.
4. Follow the identity. Trace where the caller's identity and role are
   established, and flag every place a handler re-derives them from
   request data instead.
5. Check the data layer separately: queries that filter by owner in the
   handler's happy path may have sibling queries — exports, batch jobs,
   search, administrative views — that do not.

CWE anchors: CWE-862 (missing authorization), CWE-862's sibling CWE-863
(incorrect authorization), CWE-639 (authorization bypass through
user-controlled key, the IDOR class), CWE-862/863 for function level, and
CWE-915 (improperly controlled modification of dynamically-determined
object attributes, the mass-assignment class).

### Race conditions and concurrency

Concurrency defects need two facts established: shared mutable state, and
an interleaving that breaks an invariant the code relies on. A lock
missing from one function is not yet a bug; it becomes one when a second
execution context can actually run concurrently and the broken invariant
has an observable effect.

| Sub-pattern | Code shape | Invariant at risk |
|---|---|---|
| Check-then-act (TOCTOU) | Test a condition, then act on it in a separate step | The condition still holds when the action runs |
| Read-modify-write | Load a counter or balance, compute, store the result | No update is lost to a concurrent writer |
| Non-atomic compound operation | Two or more updates that must appear together | Other readers never see the half-updated state |
| Lazy initialization race | Singleton or cache created on first use without synchronization | Only one instance is created and safely published |
| File TOCTOU | Check a path (existence, permission, type), then open it | The object opened is the object that was checked |
| Symlink race | Temporary or output file created at a predictable path | No attacker-planted link redirects the write |
| Signal / callback re-entry | Handler or callback mutates state the main flow is using | State is consistent when the interrupted flow resumes |
| Async ordering assumption | Two asynchronous operations assumed to finish in call order | The second does not read state the first was meant to set |
| Lock scope too narrow | Lock held for the read but released before the dependent write | The decision and the action are one atomic unit |
| Inconsistent lock ordering | Two locks acquired in different orders in different functions | The program cannot deadlock under concurrent load |
| Missing memory synchronization | Plain flag or field used to signal another thread | The waiting thread actually observes the update |

Review procedure:

1. Inventory the shared state: globals, singletons, caches, files,
   database rows, and any object reachable from more than one thread,
   request, process, or host.
2. For each item of shared state, list every writer and reader and the
   synchronization each one uses. Asymmetry — one accessor locked, one
   not — is the strongest static signal in this class.
3. Name the invariant each compound operation assumes, in one sentence.
   If the invariant cannot be stated, the candidate stays open.
4. Identify the second actor: a parallel request, a background job, a
   signal, another process, or an attacker who can submit the same
   request twice concurrently. No second actor, no race.
5. For confirmation, prefer a stress harness that runs the two operations
   concurrently in a loop with synchronization barriers over hoping a
   single manual attempt collides. ThreadSanitizer reports on C/C++
   builds and the race detector in Go builds turn many races from
   timing luck into direct observation.
6. Judge impact by the invariant, not the crash: a raced balance check,
   a double-spend of a one-time token, and a raced permission flag are
   security findings even when nothing crashes.

Business-logic races deserve explicit attention in application reviews:
one-time vouchers redeemed twice, withdrawal limits checked then debited
in separate steps, seat or stock reservations confirmed concurrently.
The deciding question is always whether the check and the consumption of
the checked resource happen atomically, in the database or in code.

CWE anchors: CWE-362 (concurrent execution using shared resource with
improper synchronization), CWE-366 (race condition within a thread),
CWE-367 (time-of-check time-of-use), CWE-377 (insecure temporary file)
and CWE-379/CWE-378 for predictable temporary names, and CWE-662
(improper synchronization).

### Cryptographic misuse

The review question in this class is almost never "is the mathematics
broken" — it is "is a sound primitive being used in a way that voids its
guarantees." Review the construction, the randomness, the key handling,
and the comparison and error behaviour around the primitive.

| Misuse | Code shape | Why it fails |
|---|---|---|
| Custom cipher or hash | Hand-rolled XOR, rotation, or mixing presented as encryption | Unvetted constructions fall to elementary analysis |
| Weak password storage | Fast general hash (MD5, SHA-1, plain SHA-256) on passwords | Fast hashes make offline guessing cheap after a leak |
| Unsalted password hash | Same fast hash with no per-user salt | Identical passwords are visible and rainbow attacks apply |
| Hard-coded key or IV | Key material as a literal in source or config shipped to clients | Anyone with the binary or repo has the key |
| Static or predictable IV/nonce | IV constant, zero, derived from a counter that resets, or random of too few bits | CBC predictability and CTR/GCM nonce-reuse failures |
| Nonce reuse in AEAD | Same key and nonce encrypting two messages | For GCM, nonce reuse undermines both confidentiality and authenticity |
| ECB mode | Block-by-block encryption of structured data | Equal plaintext blocks produce equal ciphertext blocks |
| Unauthenticated encryption | CBC or CTR with no MAC or AEAD tag verified | Ciphertext is malleable; padding-oracle attacks may apply |
| MAC or signature not verified | Verification result ignored, or verification code unreachable | The integrity control is decorative |
| Verification by string compare | MACs or tokens compared with early-exit equality | Timing reveals the correct value byte by byte |
| Weak randomness for security values | General-purpose PRNG (such as `rand()` or `Math.random()`) for tokens, IDs, salts, or keys | Outputs are predictable from observed values or seed state |
| Short tokens | Session or reset tokens with too little entropy | Online guessing becomes practical at low entropy |
| Certificate validation disabled | Hostname or chain verification turned off, errors ignored | Any presenter of any certificate is accepted |
| Trusting client-side crypto | Encryption or authorization decision performed only in the client | The server accepts data the attacker constructed without the client |
| Roll-your-own protocol | Handshake, key exchange, or token format designed in the codebase | Protocol flaws live in composition, not in the primitives |
| Deprecated protocol or cipher suite | Old TLS versions or known-weak suites left enabled | Known attacks apply to the enabled configuration |

Review procedure:

1. Inventory every cryptographic use and classify its job: password
   storage, data at rest, data in transit, token generation, integrity,
   signatures. Each job has a different correct construction.
2. For password storage, the expected shape is a dedicated password
   hashing function (Argon2id, bcrypt, scrypt, or PBKDF2) with a unique
   per-user salt and a work factor set by policy. Anything else is a
   candidate; record which property is missing.
3. For randomness, trace the generator behind every security value.
   The deciding fact is the source: an operating-system-backed
   cryptographically secure generator is correct; a seeded general PRNG
   is a finding regardless of seed size claims.
4. For encrypted data, ask in order: which mode, is integrity verified,
   where does the IV or nonce come from, where does the key live, and
   what happens on a verification failure. A failure path that proceeds
   anyway converts the candidate to a confirmed design defect.
5. For comparisons of secrets, check for a constant-time comparison
   provided by the platform or library, and check that lengths are not
   leaked by an early length rejection that matters in context.
6. Check key storage and rotation as code facts: keys in source, keys
   in the same store as the data they protect, and absence of any
   rotation path are findings about the system even when the primitive
   use is correct.

> [!WARNING]
> Do not overclaim in this class. A weak construction protecting a low-value, non-sensitive value may be a hygiene note, not a vulnerability. State what the value protects and what an attacker gains from the weakness; if that cannot be stated, the finding is not ready.

CWE anchors: CWE-327 (use of a broken or risky cryptographic
algorithm), CWE-328 (use of weak hash), CWE-916 (password hash with
insufficient computational effort), CWE-759/CWE-760 (hash without salt /
with predictable salt), CWE-338 (use of cryptographically weak PRNG),
CWE-798 (hard-coded credentials) and CWE-321 (hard-coded cryptographic
key), CWE-347 (improper verification of cryptographic signature),
CWE-208 (information exposure through timing discrepancy), and CWE-295
(improper certificate validation).

### Deserialization

Deserialization becomes a security problem when the byte stream can
influence what types are created, what code runs during reconstruction,
or how much resource the reconstruction consumes. Safe cases exist —
data-only formats parsed into fixed structures — so the review must
establish which kind is present.

| Sub-pattern | Code shape | Deciding question |
|---|---|---|
| Native object serialization | Language object streams (Java serialization, .NET binary formatters, Python pickle) read from untrusted input | Can the stream name types whose constructors or callbacks execute during load? |
| Gadget-chain exposure | A powerful type is reachable on the classpath or assembly set during load | Does any loadable type perform dangerous work during deserialization? |
| Unrestricted polymorphic types | Type field in JSON/XML honoured without an allowlist | Can the caller name an arbitrary type for the parser to instantiate? |
| XML external entities | XML parser with DTDs or external entities enabled | Can the document make the parser read local files or fetch URLs? |
| Billion-laughs / entity expansion | DTD entity definitions expanded without limits | Can a small document expand into unbounded memory use? |
| YAML unsafe load | Full object loader applied to untrusted YAML | Does the loader construct arbitrary objects, or only plain data? |
| Unbounded graph depth/size | Recursive structures built without depth or count limits | Can nesting or element count exhaust stack or memory? |
| Deserialization before authentication | Expensive or object-building parse of unauthenticated input | Is attacker input fully parsed before any identity check runs? |
| Integrity assumed, not checked | Signed or MACed blob whose check is absent, optional, or after use | Is integrity verified before any object is constructed or used? |
| Second-order deserialization | Stored blob (cache, queue, session store) later deserialized by a privileged component | Does the consuming component trust the store more than the original writer deserved? |

Review procedure:

1. Find every place bytes become objects: framework entry points,
   session stores, caches, message consumers, file importers, and RPC
   layers, not only obvious "load" calls.
2. Name the format and the loader configuration exactly. In this class
   the configuration — features enabled, types allowed, resolvers
   installed — is usually the whole finding.
3. Establish who can supply the bytes, including indirectly through a
   store another component writes to.
4. Check for an allowlist of types. Denylists of known gadget types age
   badly; an allowlist of the few types the feature needs is the sound
   shape.
5. Check where integrity verification sits relative to construction.
   Verification after object construction does not protect the
   construction step.
6. For confirmation, the minimal trigger is a benign payload that
   demonstrates the mechanism — an unexpected type instantiated, an
   external entity resolved to a harmless local test file, an expansion
   ratio measured on a small input — never a working exploit chain in
   the identification phase.

CWE anchors: CWE-502 (deserialization of untrusted data), CWE-611
(improper restriction of XML external entity reference), CWE-776
(improper restriction of recursive entity references), CWE-400
(uncontrolled resource consumption) for expansion cases, and CWE-434's
neighbour CWE-565 (reliance on cookies without integrity) only where a
serialized state blob is trusted from the client.

### Path and file handling

File handling defects come from treating a path as a string instead of
as a resolution process. The filesystem resolves separators, dot
segments, links, encodings, and platform-specific syntax after the code
has "checked" the string, so the review must follow the resolution, not
the spelling.

| Sub-pattern | Code shape | Deciding question |
|---|---|---|
| Traversal via dot segments | User input joined to a base directory | After canonicalization, does the result stay under the base? |
| Absolute path injection | Input that can itself be absolute replaces the base | Can the input discard the intended prefix entirely? |
| Separator confusion | Checks written for one separator on a platform accepting both | Does the check see the same separators the filesystem sees? |
| Encoding bypass | Percent-encoded, double-encoded, or overlong UTF-8 sequences in names | Is decoding finished before the check, and done exactly once? |
| Symlink following | Operations on paths inside attacker-writable directories | Can a link redirect the operation outside the intended tree? |
| Archive extraction (Zip Slip class) | Entry names from an archive written to disk unchecked | Is each entry's resolved destination validated before writing? |
| Unrestricted upload | Uploaded file stored under a web-served path with its original name or type | Can the upload be later requested and executed or served as active content? |
| Extension / type spoofing | Type decided by filename or caller-supplied content type | Is the type determined from content by the server, and is it enforced? |
| Include / load from input | File path from input passed to include, template, or module loading | Can the caller select code or templates outside the intended set? |
| Null byte and truncation | Legacy runtimes or native calls behind a managed string | Can an embedded terminator cut the checked suffix off the used path? |
| Case and trailing-character tricks | Platforms with case-insensitive filesystems or trailing dot/space rules | Does the check account for how the platform normalizes names? |
| Sensitive file exposure | Download or static-serving features with broad roots | Can the feature reach configuration, key, or source files? |

Review procedure:

1. For each file operation reachable from input, write down the intended
   root and the exact join operation. Most findings are visible at this
   step: a join that an absolute second argument overrides, or plain
   string concatenation with no separator handling.
2. Check the order of operations: decode, canonicalize, then verify the
   canonical result is under the root, then open. A check performed
   before canonicalization, or on the string rather than the resolved
   path, is a candidate.
3. Check the open itself for link behaviour: does the code open the
   checked path by name (re-resolving it) or use a handle obtained
   during the check? The gap between check and open is the symlink race
   covered in the concurrency section.
4. For uploads, trace the file's whole life: stored name, stored
   location, how it is later served, and with what content type and
   disposition. The upload step alone is rarely the whole defect.
5. For archive handling, treat every entry name as raw input and apply
   the same canonicalization test per entry; also record entry count
   and total expanded size limits as a resource-exhaustion check.
6. Confirm with traversal probes against a local build using a harmless
   marker file outside the root. Reading the marker proves escape;
   failing to read it under several encodings lowers, but does not
   zero, the confidence gap.

CWE anchors: CWE-22 (path traversal), CWE-23 (relative path traversal),
CWE-36 (absolute path traversal), CWE-59 (improper link resolution
before file access), CWE-73 (external control of file name or path),
CWE-434 (unrestricted upload of file with dangerous type), and CWE-98
(improper control of file name for include/require statements).

### Cross-class review heuristics

Some signals predict defects across all classes and are worth a pass of
their own on any codebase:

| Heuristic signal | Why it predicts defects |
|---|---|
| A hand-rolled version of something the platform provides (parser, escaper, crypto, session) | Hand-rolled versions miss edge cases the standard one absorbed years ago |
| The same validation written slightly differently in several places | At least one copy usually diverges from the intended rule |
| Security-relevant comments ("caller must check…", "assumes trusted input") | The assumption is a contract nobody may be enforcing |
| TODO / FIXME / "temporary" markers near sensitive code | Temporary states in security code tend to become permanent |
| Error paths visibly shorter than success paths | Cleanup, checks, and rollbacks are most often missing there |
| A component that accepts two formats for the same data | Parser differentials live between the two implementations |
| Recently ported or translated code | Length, encoding, and error conventions differ between languages |
| Code that only its author has ever modified, over years | No second reader has ever challenged its assumptions |
| Tests that cover only valid inputs | Invalid-input behaviour was never specified, so it is accidental |
| Configuration with a "debug", "test", or "dev" mode | Modes built for developers tend to relax exactly the wrong checks |

## Static-analysis triage method

Static analysis output is raw material, not results. This section is the
working method for turning a pile of warnings into a small set of
confirmed candidates and defensibly closed clusters. It assumes the
workflow in Phase 4 and goes deeper on the two tools most worth learning
properly: Semgrep for fast, project-shaped pattern and taint rules, and
CodeQL for deep, whole-program data-flow questions.

### The triage pipeline

Run every analyser output through the same five stages, in order, and
record the count at each stage. The counts themselves are a deliverable:
they show the owner how much noise was filtered and on what basis.

| Stage | Action | Exit condition |
|---|---|---|
| 1. Capture | Save the complete raw output, tool version, ruleset, and exact command | Output stored unmodified in the working log |
| 2. Normalize | Convert results to one register: file, line, rule, message, code snippet | Every result addressable by a stable ID |
| 3. Cluster | Group by root cause: same helper, same copied block, same missing check | Each cluster has one representative read in full |
| 4. Sample-read | Read the representative and at least a small sample of each cluster in real code context | Each cluster labelled candidate, guarded, unreachable, or noise — with a reason |
| 5. Promote or close | Promote candidates to manual confirmation; close the rest with the reason recorded | No cluster closed unread; no candidate left unlabelled |

Triage rules that keep the pipeline honest:

- Never bulk-close by rule name alone. A rule that is wrong ninety-nine
  times can be right once, and the once is the job.
- Sample size grows with cluster size and with the severity the rule
  claims. A cluster claiming memory corruption gets read more deeply
  than a cluster claiming a style issue.
- A result on generated, vendored, or test code is dispositioned by that
  fact explicitly, not silently dropped — generated code ships, and
  vendored code is part of the attack surface.
- Suppressions found in the code (`nosec`, `noqa`, rule-disable
  comments, baseline files) are audited as part of triage: read the
  stated justification and check it still holds at this revision.
- When a cluster is closed as "guarded", name the guard. "Looks safe"
  is not a disposition; "length checked at parser entry, `parse.c:112`"
  is.
- Track the false-positive rate per rule as you go. A rule whose
  precision in this codebase is near zero is a candidate for tuning or
  removal from the project ruleset — after its current output is fully
  triaged, not instead of triaging it.

### Semgrep: rule patterns that earn their keep

Semgrep matches code structure rather than text, and supports taint
tracking with declared sources, sinks, and sanitizers. The shapes below
are described as patterns to write for the codebase under review; adapt
the function names and types to the project's real inventory. A rule
written from the project's own source/sink list outperforms a generic
pack on the same code.

Core building blocks, as documented for Semgrep rules:

| Construct | What it does |
|---|---|
| `pattern` | Matches a code shape; metavariables (such as `$X`) bind the varying parts |
| `patterns` | Combines several conditions that must all hold |
| `pattern-either` | Matches when any one of several shapes matches |
| `pattern-not` / `pattern-not-regex` | Excludes shapes or text that make a match safe or irrelevant |
| `pattern-inside` / `pattern-not-inside` | Requires or excludes an enclosing context, such as a specific function or class |
| `metavariable-regex` | Constrains a bound metavariable's text, for example to names suggesting user input |
| `mode: taint` with `sources`, `sinks`, `sanitizers` | Tracks data flow from declared sources to declared sinks, treating declared sanitizers as barriers |
| `focus-metavariable` | Reports the location of one bound part rather than the whole match |

Rule shapes worth writing for most codebases:

| Rule shape | Pattern idea | Taint idea |
|---|---|---|
| Dangerous call, any arguments | `pattern` naming the call (for example an unbounded string copy) with `...` for arguments | Not needed; the call itself is the trigger for manual review |
| Dangerous call with tainted argument | — | Source: request or file input accessors. Sink: the call, with the dangerous argument position specified |
| String-built query | `pattern-either` over the project's query call sites, with a metavariable bound to a concatenated or formatted expression | Source: input accessors. Sink: query execution call |
| Missing check on handler | `pattern` for the handler shape, `pattern-not-inside` or `pattern-not` for the authorization call's presence | Not applicable; this is a structural absence rule |
| Weak randomness for security value | `pattern` for the general-purpose PRNG call, `pattern-inside` the functions that mint tokens, IDs, or salts | Source: PRNG call. Sink: token or session creation |
| Unsafe deserialization load | `pattern` for the loader call in its unsafe configuration | Source: external byte input. Sink: the load call |
| Hard-coded secret comparison or assignment | `metavariable-regex` on variable names such as `password`, `secret`, `token` combined with a literal assignment | Not applicable |
| Disabled security control | `pattern` for the configuration or call that turns a verification off | Not applicable |

Semgrep working discipline:

- Keep project rules in version control beside the code they scan, with
  a test file per rule: Semgrep rules can carry example code annotated
  with expected match and no-match comments, and the `semgrep --test`
  workflow runs those. A rule with no positive test example is a rule
  you have not proven can fire.
- Start new rules in audit posture: run them, read every result, and
  only promote a rule to a blocking CI check once its precision in this
  codebase is measured.
- Use taint mode when the question is flow ("can input reach this
  call"), and plain patterns when the question is presence ("does this
  call exist at all", "is this check missing"). Choosing the wrong mode
  is the most common cause of useless rules.
- Record the exact ruleset — registry pack names and versions, plus the
  local rules directory — in the working log. "Ran Semgrep" is not
  reproducible; the command line is.

### CodeQL: query concepts for data-flow proof

CodeQL treats the codebase as a database built from a compiled or
extracted snapshot, and queries are written in the QL language over
language libraries that model data flow and taint tracking. Where
Semgrep answers "where does this shape occur", CodeQL's strength is
"prove or refute a flow across the whole program, through calls,
fields, and containers, as the libraries model them."

Concepts a reviewer needs before writing or judging a query:

| Concept | Meaning |
|---|---|
| Database | The extracted snapshot of one revision; query results are only about the revision it was built from |
| Source / sink definitions | Classes or predicates identifying where tainted data enters and where it must not arrive |
| Local data flow | Flow within a function, step by step through expressions |
| Global data flow | Flow across function boundaries through arguments, returns, and fields |
| Taint tracking | Data flow plus propagation through operations that derive new values from tainted ones (concatenation, formatting, encoding) |
| Barriers / sanitizers | Nodes a flow path may not pass through because a check or transformation neutralizes the taint for the sink in question |
| Additional taint steps | Project-specific propagation the standard library does not model, such as a custom container or wrapper |
| Path queries | Queries that return the full step-by-step path, so the reviewer reads the route rather than trusting a verdict |
| Models as data / framework models | Descriptions of how a framework's APIs move data, which decide whether flows through that framework are seen at all |

Query work method:

1. Start from the maintained query suites for the language (the
   standard security queries published with CodeQL) and run them
   unmodified. Record which queries fired and which were silent.
2. For each silent query that matters to the threat model, test the
   query against a small sample of deliberately vulnerable code in the
   same language. A query that cannot fire on a known-bad sample proves
   nothing by its silence on the real code.
3. Adapt sources and sinks to the project: the framework's real input
   accessors, the project's own wrappers around dangerous operations.
   Most missed flows are unmodelled wrappers, and most false flows are
   generic sources that are not actually attacker-controlled here.
4. Read path results end to end. A CodeQL path is evidence of the
   "source-to-sink trace" grade: strong support for a candidate, still
   short of a dynamic trigger, and exactly the artefact to hand to the
   confirmation phase.
5. When a flow stops at an unmodelled call, decide explicitly: model it
   (additional step or barrier) or flag the candidate as open. Never let
   a modelling gap silently become a "no flow" conclusion.

Choosing between the tools, honestly:

| Question | Better first tool |
|---|---|
| Does this exact dangerous call appear anywhere? | Semgrep pattern, or plain `rg` |
| Can input reach this sink in this service's code? | Semgrep taint rule with project sources and sinks |
| Can input reach this sink anywhere in a large multi-module program? | CodeQL global taint query |
| Is this handler missing the check its siblings have? | Semgrep structural rule, or a scripted comparison |
| Is this warning's flow real through our custom wrappers? | CodeQL with project models, confirmed by reading |
| Quick scan of a diff before commit | Semgrep on changed files |
| Deep audit artefact for a report | CodeQL path output attached to the finding |

### Other analysers in their place

Compiler warnings at high strictness, language-native linters, type
checkers in strict mode, dependency scanners, and secret scanners all
feed the same triage pipeline. Two rules keep them useful: their output
enters the register with the same ID discipline as everything else, and
a dependency advisory is dispositioned by local reachability — is the
vulnerable function or code path actually used by this codebase — not by
the advisory's existence alone.

## Reachability and data-flow confirmation

Reachability is the difference between a defect and a vulnerability, and
it is where weak findings die. This section is the method for proving —
or honestly failing to prove — that attacker-influenced data reaches a
defect with enough control to matter.

### The reachability argument, in five parts

A complete reachability note answers all five. A note missing a part
names the missing part as the open question.

| Part | Question | Typical evidence |
|---|---|---|
| Entry | Where does attacker data enter the process or component? | Route table, parser entry, file import path, message consumer |
| Control | Which bytes or fields does the attacker set exactly, influence, or merely observe? | Format spec, request schema, protocol definition |
| Route | What is the chain of calls and transformations from entry to the defect site? | Code citations per hop, or a tool-produced path |
| Barriers | What validation, encoding, or checks sit on the route, and do they hold for this sink? | The check's code, read against the sink's grammar |
| Trigger conditions | What state, role, timing, or configuration must hold for the route to execute? | Config values, feature flags, required prior steps |

### Degrees of control

Not all reachability is equal. Grade the attacker's control, because it
drives both severity and the confirmation strategy:

| Grade | Meaning | Example shape |
|---|---|---|
| Full byte control | Attacker sets the exact bytes reaching the sink | A raw file body parsed by the target decoder |
| Field control | Attacker sets named fields within a structure others build | A JSON field used as a length, path, or query fragment |
| Influence | Attacker affects the value within limits set by other code | A counter they can increment, a name they can choose from a list |
| Second-order | Attacker's stored data is later consumed by another component | A profile field rendered by an admin console, a queued message parsed by a worker |
| Environmental | Attacker controls something adjacent: filename, ordering, timing, count | Archive entry names, upload ordering, request concurrency |

### Confirmation techniques, ordered by strength

1. **Dynamic trigger.** Run the smallest input through the real code in
   an authorized environment and observe the defect: sanitizer report,
   wrong output, unauthorized data returned, state changed that should
   not change. This settles reachability for the tested configuration.
2. **Instrumented trace.** Run a valid input under a debugger or with
   logging at the defect site and show the attacker value arriving.
   Settles the route even when the full defect needs a rarer state.
3. **Tool path plus manual verification.** Take a Semgrep taint result
   or CodeQL path and read every hop in the source, confirming each
   call resolves as the tool modelled it. Settles the route on paper.
4. **Test-suite evidence.** An existing test drives attacker-shaped
   input to the site. Useful supporting evidence; tests rarely aim at
   the defect itself.
5. **Analogy.** A sibling component with the same structure is
   confirmed. Raises priority for confirmation work; proves nothing
   about this site on its own.

### Where reachability arguments usually break

| Break point | What to check |
|---|---|
| Dead code | The function exists but no caller reaches it in any shipped configuration; check build variants and feature flags before concluding |
| Guarded upstream | A framework filter, gateway, or entry-point validation neutralizes the value before the route starts; verify it runs on this route, not just somewhere |
| Sanitizer mismatch | A barrier exists but matches a different grammar than the sink's; the flow is real despite the check |
| Type or range narrowing | A parse step constrains the value (for example to a small integer range) below what the defect needs |
| Privilege wall | The route exists but only for a role that already has equivalent power; impact collapses, though the defect may matter for defence in depth |
| Configuration dependence | The route is live only under a non-default configuration; state which configurations are affected rather than dropping the finding |
| Async hand-off | Data crosses a queue or store and the consumer re-validates; check the consumer, not the producer's assumptions |

### Writing the reachability note

Keep it short and falsifiable: entry point with file and route, the
field or bytes controlled, the hop list with one citation per hop, each
barrier named and judged, the trigger conditions, and the control grade.
End with the confirmation technique used and its result, or the exact
experiment that would settle the open part. A note written this way lets
a second analyst refute you quickly — which is the point.

## Variant analysis: finding the siblings

One confirmed bug is evidence about the codebase, not just about one
line. The same author, helper, copied block, framework habit, or
misunderstood API usually produced the same defect elsewhere. Variant
analysis is the systematic search for those siblings, and it routinely
produces more confirmed findings per hour than cold review of new code.

### When to run it

- Immediately after any bug is confirmed, before closing the file it was
  found in.
- After a fix lands, to check the fix was applied to every instance.
- When an external advisory describes a bug in a component this codebase
  resembles or embeds.
- When a static-analysis cluster suggests a pattern but only one
  instance has been confirmed so far.

### Method

1. **Abstract the root cause.** State the defect in one sentence without
   file names: "a length field from the record header is used to bound a
   copy without being checked against the remaining input." The
   abstraction decides what counts as a sibling.
2. **Extract the signature.** Note the concrete shapes that express the
   root cause here: the function or API involved, the variable's origin,
   the missing check, the surrounding idiom. Signatures are usually a
   combination, not a single token.
3. **Search mechanically.** Use `rg` for textual signatures, a Semgrep
   pattern for structural ones, and a CodeQL query when the signature is
   a data flow. Search the whole repository, including branches of the
   code the original bug was not in: other parsers, other services, the
   mobile or embedded sibling of a server component.
4. **Widen in rings.** First ring: same file and same function family.
   Second ring: same component, other callers of the same helper.
   Third ring: whole codebase, other components using the same API or
   idiom. Record when each ring was searched, even if it found nothing.
5. **Disposition every hit.** Each search hit becomes a candidate with
   the standard states: confirmed, refuted (with the guard named), or
   open. A variant search that ends with unexamined hits is unfinished
   work, not a clean result.
6. **Check the negative space.** Ask where the pattern *should* appear
   and does not: a handler family where one member lacks the call, a
   parser that skips the validation step its siblings perform. Absence
   is a signature too.
7. **Feed the pattern back.** Add the signature to the project Semgrep
   rules or CodeQL models so the class is scanned for in CI from now
   on, and record the rule name in the finding.

### Search-signature table

| Root cause shape | Mechanical search that finds siblings |
|---|---|
| One dangerous call used unsafely | `rg` for the call name; read each call site for its bound or check |
| Missing authorization check | List all handlers; diff against the list of handlers containing the check call or annotation |
| Sanitizer applied inconsistently | Search the sanitizer's name; the sinks *not* preceded by it are the candidates |
| Copied parsing block | Search a distinctive literal, error string, or comment from the original block |
| Unsafe API idiom | Semgrep pattern for the idiom, run repository-wide |
| Flow from a source family to a sink family | Semgrep taint rule or CodeQL query with the source and sink sets widened |
| Same dependency misused | Search for the dependency's dangerous entry points across all modules |

### Stopping rule

Variant analysis stops when two consecutive widening rings produce no
new candidates, or when the remaining hits are all dispositioned. State
the rings searched in the finding. "Variants: searched same file, same
component, and all callers of `read_record` repository-wide; two further
instances confirmed, listed below" is a claim a reviewer can check.
"Variants: none found" with no search described is not.

## Patch-diffing as a discovery method

A security patch is a map drawn by someone who already found a bug. It
points at the defect class the maintainers cared about, the component
they considered reachable, and — frequently — the neighbouring code
where an incomplete fix or a sibling defect remains. Reviewing diffs is
therefore a discovery method in its own right, not only a regression
check.

### What a security diff tells you

| Diff element | What to extract from it |
|---|---|
| Files and functions touched | The component and code region the maintainers judged vulnerable |
| The check or change added | The assumption that was broken, stated by the fix itself |
| Tests added with the fix | A working trigger shape, often the closest thing to a proof of concept that is public |
| The commit message and linked advisory | The defect class, affected versions, and the reporter's framing |
| What the fix did *not* change | Candidate ground: adjacent inputs, sibling functions, other callers of the same helper |
| Release timing and backports | Which older branches received the fix and which did not |

### Incomplete-fix patterns to hunt

| Pattern | Shape |
|---|---|
| Fix at one call site | The helper is fixed for one caller; other callers pass the same bad value |
| Fix for one input variant | The reported encoding, method, or field is checked; an equivalent variant is not |
| Fix checks the symptom | A crash site gains a null check while the state corruption upstream remains |
| Fix in one layer | The web layer validates, the API or worker layer consuming the same data does not |
| Fix without the sibling sweep | The reported instance is patched; copied instances elsewhere are untouched |
| Fix that narrows, not closes | A limit is raised or a range trimmed so the published trigger fails but a larger or shifted input still works |
| Regression beside the fix | New code in the same diff introduces a fresh instance of a different class |

### Method

1. Obtain the fixing diff and the advisory or report behind it. Read
   the trigger or test first; it defines the confirmed instance.
2. Reproduce the original defect on the pre-fix revision in a local
   build, where the engagement permits. A defect you cannot reproduce
   is a weak base for variant claims.
3. Read the fix as a claim: "this check restores the broken
   assumption." Test the claim's edges — values just inside and just
   outside the new check, the same value arriving by a different route.
4. Run variant analysis (previous section) seeded with the patched
   pattern across the fixed revision.
5. Diff the component's history around the fix: rushed follow-up fixes
   to the same function in the following weeks often mark where the
   first fix fell short.
6. Report any residual instance as its own finding, citing the original
   advisory and the fixing commit so the owner sees the lineage.

### Patch-diffing older versions

When the target is an older release, diffing it against the next
release's security fixes is the fastest inventory of its known defects:
each security fix in the later release names a bug present in the
target. This is standard practice for assessing exposure of a deployed
version. Keep the direction straight in the report — the bug is
*present in the target because the fix is absent*, and the evidence is
the diff, plus local confirmation where the engagement allows it.

### Ethics and scope note for diff work

Studying public patches of open-source software is ordinary research.
Applying the same method to a system you are not authorized to test, in
order to attack it before it is patched, is outside this skill's scope
entirely. The authorization rules in this skill govern diff-derived
triggers exactly as they govern any other trigger.

## False-positive elimination workflow

Every identification method produces false positives. The discipline is
not avoiding them — it is eliminating them with named reasons, at a
known rate, without eliminating real bugs in the same motion. A finding
list that has survived this workflow is shorter and far more credible.

### The elimination ladder

Apply the steps in order. A candidate exits the ladder at the first step
that refutes it, and the exit step is recorded as the reason.

| Step | Test | Refutation it can produce |
|---|---|---|
| 1. Exists | Does the flagged code exist at the reviewed revision and ship in a built configuration? | Dead code, test-only code, generated code not in the build |
| 2. Reachable | Is there a route from any entry point to the site? | No caller, feature removed, route behind an unshipped flag |
| 3. Attacker-influenced | Can an attacker affect the value or condition the defect needs? | Value is constant, server-generated, or constrained by a trusted component |
| 4. Unguarded | Is there really no effective check on every route? | A check exists upstream or in a framework layer and matches the sink |
| 5. Effective | If triggered, does anything observable or security-relevant happen? | The bad state is discarded, overwritten, or has no consumer |
| 6. Not already accepted | Is this a documented, accepted design decision with compensating controls? | Recorded risk acceptance by the owner (still reported, labelled as such) |

Steps 1–5 refute the candidate as a vulnerability. Step 6 does not
refute the defect; it changes who owns the decision. Keep that
distinction visible in the register.

### Elimination techniques per step

- **Exists:** build the project and check the site is in the built
  artefact; search for the feature flag or build tag that gates it.
- **Reachable:** trace callers upward to an entry point; for handlers,
  confirm the route is registered; for library code, confirm an
  in-scope consumer calls it.
- **Attacker-influenced:** read where the value originates; check parse
  and schema layers for the constraints they actually impose (a field
  declared as a string in a schema may still arrive as another type if
  the parser is lenient — verify, do not assume either way).
- **Unguarded:** follow the route looking specifically for the check,
  including in middleware, base classes, and framework defaults that
  were verified against the deployed configuration.
- **Effective:** run the trigger, or trace the bad value forward to its
  consumer. A corrupted value that nothing reads is a code-quality
  defect, recorded as such, not a security finding.

### Protecting true positives during elimination

| Risk | Guard |
|---|---|
| Refuting on a check that exists but is bypassable | Judge the check against the sink's grammar before accepting it as a guard |
| Refuting on "internal only" exposure | Record who "internal" includes; shared hosting, tenants, and support tooling widen it |
| Refuting because the trigger is awkward | Awkward is not impossible; note the effort in severity instead |
| Refuting a cluster by its weakest member | Disposition the strongest instance separately before closing a cluster |
| Refuting on a developer's assurance | Ask for the code, config, or test that carries the assurance, and cite it |
| Eliminating under time pressure at the end | The ladder's order is the time-saver; skipping steps is how real bugs get closed |

### Recording eliminations

Each eliminated candidate keeps a register entry: ID, location, the
claim as originally made, the ladder step that refuted it, and the
evidence (file and line of the guard, the build fact, the caller
trace). Eliminated candidates are audit value, not waste: they show the
owner the review was thorough, and they stop the next reviewer from
re-reporting the same pattern. Report the elimination rate per tool or
rule alongside findings — a ruleset whose output is ninety percent
eliminated is a tuning task for the owner, stated factually.

## Severity and prevalence estimation

Severity answers "how bad is this one instance"; prevalence answers
"how much of this is there". Both are estimates, and both must show
their inputs. A severity label without its reasoning, or a prevalence
claim without its search method, is an opinion wearing a number.

### Severity inputs

Score from observed facts, in this order, and write each one down:

| Input | Question |
|---|---|
| Reachability grade | Who can trigger it: unauthenticated remote, authenticated user, another tenant, local user, or only an operator? |
| Control grade | How precisely does the attacker shape the triggering value (see the reachability section)? |
| Preconditions | What state, configuration, timing, or prior steps must hold, and how common are they in real deployments? |
| Impact type | What was observed: code execution, data read, data modification, privilege change, denial of service, or internal inconsistency only? |
| Impact scope | One record, one user, one tenant, the whole service, or neighbouring systems? |
| Existing mitigations | What already blunts it: sandboxing, privilege separation, rate limits, monitoring, platform exploit mitigations? |
| Exploitability effort | Beyond triggering the defect, what further work stands between the trigger and the impact claimed? |

Where the owner uses CVSS, produce the vector from these inputs and
show it; where they use a simpler band (critical / high / medium / low),
map the same inputs to the band and say what would move it one band in
either direction. Never average away a disagreement between inputs —
a remotely reachable defect with only a crash observed is not the same
finding as a remotely reachable defect with data exposure observed,
even if a formula gives them similar numbers.

Rules for honest severity:

- Score the impact you observed or rigorously derived, and list the
  stronger impact you suspect as a separate, labelled hypothesis with
  the experiment that would settle it.
- Preconditions reduce severity only when they are actually rare in the
  deployed population, not merely when they exist.
- "Requires authentication" reduces severity less when accounts are
  self-service; say which is true for this target.
- A defect in a component the owner ships but a given deployment does
  not enable is scored for the configurations where it is live, and the
  report names them.
- Disclose uncertainty as a range ("medium, high if the second-order
  consumer runs with service privileges — unconfirmed") rather than
  picking the dramatic end.

### Prevalence estimation

Prevalence work reuses variant analysis, but the question changes from
"find the siblings" to "how widespread is this class here". Method:

1. Define the class by its root-cause sentence (the variant-analysis
   abstraction).
2. Build the best mechanical search available for it — pattern, taint
   rule, or query — and state its known blind spots.
3. Run it over a stated scope: these components, this revision.
4. Disposition a sample of hits in full and report the confirmed rate
   in the sample, not an extrapolated certainty.
5. Report prevalence as: confirmed instances (listed), sampled estimate
   for the remainder (with the sample size), and unsearched scope
   (named). Three numbers, each honest about what it is.

Prevalence shapes the recommendation. One instance is a fix. A class
confirmed across many components is a platform recommendation: a safer
API, a central control, a CI rule, or a targeted re-review — and the
report should say so at that level rather than filing thirty identical
findings.

## Handoff to fuzzing

Identification and fuzzing feed each other. Identification tells the
fuzzer where the interesting code is and what shape of input it fears;
fuzzing returns crashes that identification then explains. A good
handoff package contains:

| Item | Content |
|---|---|
| Target functions | The parsers, decoders, and state machines ranked by exposure and assumption density |
| Entry format notes | The input format's structure: headers, length fields, checksums, compression, nesting — and which fields the review flagged |
| Suspect list | Candidate sites from review, with the assumption each one makes, so crashes near them are recognized fast |
| Seed guidance | Valid sample files or messages to start from, plus the smallest hand-made inputs that reach deep code |
| Build guidance | The sanitizer-instrumented build configuration that worked, with exact flags or targets |
| Oracle notes | What counts as a signal here: sanitizer reports, assertion failures, hangs, output anomalies, state inconsistencies |
| Exclusions | Code already proven unreachable or guarded, so fuzzing effort is not spent re-proving it |

And the return path: every fuzzing crash comes back through crash
triage (see Techniques), gets a reachability note, and either becomes a
finding or an explained non-finding. A crash the team cannot classify
is an identification task, not a fuzzing success.

Choose fuzz targets from identification evidence, in this order of
expected yield: parsers of complex formats with length and offset
fields; code where review found hand-rolled bounds or state handling;
components recently changed in ways the diff review flagged; interfaces
where two implementations must agree (differentials live there);
deserialization and decompression paths with attacker-shaped nesting.

## Handoff to exploitation research

Identification ends at demonstrated reachability and observed impact.
When a finding is handed to exploitation research — by the same analyst
under a scope that includes it, or to another team — the package is:

| Item | Content |
|---|---|
| The finding | Evidence, Finding, Path in the standard format, with the minimal trigger |
| Environment facts | Exact revision, build options, platform, and configuration the trigger was observed under |
| Control facts | The control grade: which bytes the attacker sets, and where control is lost or transformed |
| Mitigation inventory | The platform and application mitigations actually present in the tested build, verified, not assumed |
| State requirements | Accounts, roles, prior objects, or timing the trigger needs |
| Open questions | The specific unknowns exploitation must resolve, stated as questions |
| Boundaries | What the authorization covers for exploitation work and what remains out of scope |

Two rules govern this handoff. First, the identification analyst does
not inflate the package: a crash is handed over as a crash, with the
control facts as observed, and turning it into more is the next phase's
work to demonstrate, not this phase's to promise. Second, if
exploitation work is outside the engagement's scope, the handoff stops
at the finding and the trigger, delivered through the disclosure path —
the existence of a next phase never expands the current one's
authorization.

## Worked examples

Short, synthetic examples. Each follows the same arc: the code shape,
the review observation, the reachability note in brief, the confirming
step, and the disposition. They are illustrations of method, not
reports of real products.

### Example 1 — Memory safety: length field trusted in a record parser (C)

```c
struct record { uint16_t len; char data[]; };

int handle_record(const uint8_t *buf, size_t buflen) {
    struct record *r = (struct record *)buf;
    char out[256];
    memcpy(out, r->data, r->len);   /* len comes from the input */
    return process(out, r->len);
}
```

- Observation: the copy bound is the input's own `len` field; nothing
  compares it with `buflen` or with the destination's 256 bytes. This
  is the "length from the input itself" pattern.
- Reachability: entry is the network message handler feeding
  `handle_record`; the attacker sets `len` byte-for-byte (full byte
  control); no barrier on the route.
- Hand check first: the format permits `len` up to 65535; the
  destination holds 256. The arithmetic alone confirms the candidate.
- Confirmation: an AddressSanitizer build plus a harness feeding a
  record with `len` 300 produces a stack-buffer-overflow report at the
  `memcpy`. Negative case: `len` 200 processes normally.
- Disposition: confirmed finding, CWE-787. Variant analysis: search
  every use of header length fields as copy bounds across the parser.

### Example 2 — Injection: one unbound value in a parameterized query

```python
def search_orders(db, user_id, sort_key):
    rows = db.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY " + sort_key,
        (user_id,),
    )
    return rows
```

- Observation: `user_id` is bound correctly; `sort_key` is interpolated
  because column identifiers and sort directions cannot be bound as
  parameters in typical SQL drivers. Partial parameterization — the
  classic miss in this class.
- Reachability: `sort_key` arrives from the request's query string
  (field control); the route has no barrier.
- Review judgement: the correct neutralization here is an allowlist —
  the handler should accept only the column names the UI offers and map
  them to fixed SQL fragments. Escaping is the wrong tool for an
  identifier position.
- Confirmation: in a local instance, a `sort_key` value that appends a
  boolean expression changes the result ordering observably, proving
  the value is parsed as SQL structure, not data.
- Disposition: confirmed finding, CWE-89. Variant analysis: search for
  every string concatenation into SQL across the service, including
  reporting queries.

### Example 3 — Authorization: the export handler nobody checked

A service has twelve handlers under one resource. Eleven carry the
framework's role-check decorator. The twelfth, an export endpoint added
later, does not — and it returns the same records in bulk.

- Observation method: this bug is found by the enforcement matrix, not
  by reading the handler, which looks innocuous in isolation. Build the
  handler list mechanically, then list which handlers carry the check;
  the difference is the candidate list.
- Reachability: the route is registered and responds to any
  authenticated low-privilege identity; control is not the question
  here — presence of the route plus absence of the check is.
- Confirmation: in the staging environment, a request with a
  low-privilege test account returns records the account's role should
  not see. Negative case: the eleven sibling handlers reject the same
  account.
- Disposition: confirmed finding, CWE-862. The fix direction is
  structural: move the check into shared routing or middleware so the
  thirteenth handler cannot repeat the omission, and say so in the
  report.

### Example 4 — Race condition: one-time voucher, checked then redeemed

```text
on redeem(code):
    voucher = load(code)
    if voucher.redeemed: reject
    apply_discount()
    voucher.redeemed = true
    save(voucher)
```

- Observation: check and consumption are separate steps with no lock,
  transaction, or atomic conditional update between them. Two
  concurrent requests can both pass the check.
- Reachability: the second actor is the same customer submitting two
  requests concurrently — no special privilege needed. The invariant at
  risk: a voucher is consumed exactly once.
- Confirmation: a small script fires pairs of simultaneous redemption
  requests against a local instance; a proportion of pairs both
  succeed. The proportion does not matter; one double redemption
  confirms it.
- Disposition: confirmed finding, CWE-362. Fix direction: make the
  redemption a single atomic operation — for example a conditional
  update that succeeds only while the voucher is unredeemed — rather
  than adding retries around the racy shape.

### Example 5 — Cryptographic misuse: reset tokens from a general PRNG

A password-reset flow generates tokens with the language's standard
random function intended for simulations and games, seeded from the
current time, and the tokens stay valid for hours.

- Observation: two stacked defects — a cryptographically weak generator
  (CWE-338) and a predictable seed. Either alone deserves a note;
  together they make token prediction a practical attack rather than a
  theoretical one.
- Reachability: anyone can request a reset for an account they name,
  so the attacker can also generate their own tokens and observe
  outputs from the same generator family and seeding scheme.
- Confirmation standard for this class is analytical, not a live
  attack: document the generator, the seed source, and the token
  lifetime from the code, and state the resulting search space. Do not
  build a predictor against a real service in the identification phase.
- Disposition: confirmed design-level finding. Fix direction: tokens
  from the operating-system-backed secure generator, with enough
  entropy for the token's job, stored hashed, single-use, and
  short-lived.

### Example 6 — Deserialization: XML parser with external entities on

An import feature parses uploaded XML with the platform parser's
defaults, and the deployed configuration leaves DTD processing and
external entity resolution enabled.

- Observation: the loader configuration is the finding's centre. The
  code contains no suspicious call; the parser factory settings, read
  alongside the upload route, are the defect.
- Reachability: the attacker supplies the whole file (full byte
  control) through an authenticated import feature.
- Confirmation: a test document whose external entity points at a
  harmless local marker file created for the test. The imported output
  containing the marker's content proves resolution. No external
  network reference is needed to prove the mechanism.
- Disposition: confirmed finding, CWE-611. Variant analysis: find every
  parser instantiation in the codebase and compare their feature
  settings; parsers are usually configured in more than one place.

### Example 7 — Path handling: archive extraction without a root check

```java
while ((entry = zip.getNextEntry()) != null) {
    Path out = targetDir.resolve(entry.getName());
    Files.copy(zip, out);
}
```

- Observation: entry names are attacker data in archive handling, and
  nothing verifies the resolved path stays under `targetDir`. An entry
  named with `../` segments resolves outside it.
- Reachability: the attacker authors the archive (full byte control of
  entry names); the extraction runs with the service's file
  permissions, which decide the impact scope.
- Confirmation: a test archive with one entry named to land in a
  scratch directory outside the target, containing a marker string.
  The marker file appearing outside the root confirms the escape.
- Disposition: confirmed finding, CWE-22 (the Zip Slip shape). Fix
  direction: canonicalize each resolved destination and require it to
  remain under the canonical target root before writing, plus limits on
  entry count and total expanded size.

### Example 8 — A false positive, eliminated properly

A scanner reports a SQL injection in a reporting module: a query built
with string formatting. The elimination ladder runs:

| Step | Result |
|---|---|
| Exists | The code ships, in the admin reporting service |
| Reachable | The route is registered, admin role required |
| Attacker-influenced | The formatted value is a report-type key from the request — candidate survives this step |
| Unguarded | Reading the handler shows the key passes through a fixed mapping from three allowed values to three constant SQL strings; any other key is rejected before the query is built |
| Disposition | Eliminated at step 4. Register entry names the mapping code as the guard |

Note what the elimination did and did not do: it did not close the
candidate because "admin only" (step 3 is about influence, and an admin
role in a multi-admin or support-staffed system is still a trust
boundary worth stating), and it did not close it on the scanner's low
confidence. It closed on a named, verified guard. The finding that
*does* emerge is smaller and real: the report records that the guard is
a hand-maintained mapping, and recommends the pattern be kept when new
report types are added.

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

## Sources & references

- MITRE, CWE-787: Out-of-bounds Write — definition, consequences, and detection methods for the most common parser finding. https://cwe.mitre.org/data/definitions/787.html
- MITRE, CWE-121: Stack-based Buffer Overflow — stack variant with its own detection and mitigation notes. https://cwe.mitre.org/data/definitions/121.html
- MITRE, CWE-416: Use After Free — lifetime-error class that sanitizer reports name directly. https://cwe.mitre.org/data/definitions/416.html
- MITRE, 2025 CWE Top 25 Most Dangerous Software Weaknesses: prevalence and severity context when arguing finding priority. https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html
- LLVM Project, AddressSanitizer (Clang documentation): report formats, error classes, and build flags for reproducing memory findings. https://releases.llvm.org/22.1.0/tools/clang/docs/AddressSanitizer.html
- LLVM Project, libFuzzer — a library for coverage-guided fuzz testing: crash artefact handling and regression-corpus practice. https://llvm.org/docs/LibFuzzer.html
- OSS-Fuzz documentation: how production fuzzing infrastructure deduplicates, minimises, and tracks crash findings. https://google.github.io/oss-fuzz/
- CISA, Known Exploited Vulnerabilities Catalog: known-exploited status used when arguing real-world severity of a bug class. https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- FIRST, Exploit Prediction Scoring System (EPSS): exploitation-probability input for prioritising confirmed findings. https://www.first.org/epss/
- OWASP, Web Security Testing Guide: authorised testing framing, finding classification, and reporting structure. https://owasp.org/www-project-web-security-testing-guide/


---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-bug-identification - triage a crash directory into findings.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_bug_identification.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py bug-identification --help
```

Sinopsis: `usage: offensive_bug_identification [-h] [--binary BINARY] [--mode {stdin,argv-file}] [--timeout TIMEOUT] [--out OUT] [--evidence EVIDENCE] dir`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py bug-identification <dir>
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py bug-identification --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--binary BINARY` | untuk reproduksi dan stack hint |
| `--mode {stdin,argv-file}` | — |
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
