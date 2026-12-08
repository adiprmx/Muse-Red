---
name: offensive-fuzzing
description: Coverage-guided fuzzing with libFuzzer, AFL++, and honggfuzz to find memory-safety and parser bugs in authorized targets and owned codebases.
---

# Fuzzing

Find real bugs by feeding a program millions of mutated inputs and watching coverage and sanitizers, not by guessing payloads one at a time.

## Overview
Level: Operator

Fuzzing is automated negative testing at scale.
A fuzzer generates or mutates inputs, runs the target, and records failures.
Coverage-guided fuzzers keep inputs that reach new code.
Over time they walk deeper into parsers, decoders, and state machines.
That depth is why fuzzing finds bugs manual review misses.
It excels on code that parses untrusted bytes.
File formats, protocols, codecs, and archives are classic targets.
The payoff is a concrete crashing input, not a suspicion.
A crash reproduced under a sanitizer is strong evidence.
A crash without a root cause is only a starting point.

Core ideas to hold throughout this skill:

- Coverage is feedback, not a goal by itself.
- Execution speed multiplies everything else.
- Sanitizers turn silent corruption into visible failures.
- A small, fast harness beats a large, slow one.
- Corpus quality decides how deep the search starts.
- Dictionaries teach the fuzzer the grammar of the format.
- Deterministic replay is what makes a finding actionable.
- Fuzzing complements review and testing; it replaces neither.

What fuzzing is good at finding:

- Out-of-bounds reads and writes.
- Use-after-free and double-free errors.
- Integer overflows that become bad allocations or indexes.
- Null dereferences and uninitialized reads.
- Stack exhaustion from unbounded recursion.
- Assertion failures and reachable aborts.
- Hangs and algorithmic complexity blowups.
- Logic errors when paired with differential oracles.
- Parser differentials between two implementations.

What fuzzing does not do well:

- It does not prove the absence of bugs.
- It does not find flaws that need valid credentials and workflow.
- It does not replace threat modelling or code review.

Use this skill on authorized research targets and owned codebases.
Build the target, instrument it, seed it well, and let it run.
Then triage honestly: deduplicate, minimize, root-cause, and report.

## When to use

Use this skill when any of the following are true:

- You own, or are authorized to test, a native parser or decoder.
- A component accepts files, packets, or messages from untrusted sources.
- A library processes images, audio, video, fonts, or archives.
- A protocol implementation handles handshakes or framing.
- A previous crash hints at memory unsafety in input handling.
- A CVE in a similar parser suggests a whole bug class to hunt.
- You are adding fuzzing to CI for a codebase you maintain.
- You need regression coverage for a bug already fixed once.
- A vendor or maintainer has invited fuzzing of a specific target.
- You want measurable assurance before shipping a parser change.

Prefer another approach first when:

- The flaw is purely business logic with no parsing surface.
- The target is a third-party production service with no permission.
- The code is managed and memory-safe, and the risk is elsewhere.
- You cannot build the target with instrumentation or sanitizers.
- A five-minute manual test would answer the actual question.

Good first targets, in rough order of return:

| Target type | Why it pays off | Typical bugs |
|---|---|---|
| Image and media decoders | Large, historic, byte-driven | OOB read/write, integer overflow |
| Archive and compression code | Nested lengths and offsets | Heap overflow, infinite loop |
| Font and document parsers | Complex tables and states | UAF, OOB, recursion depth |
| Network protocol parsers | Length fields and framing | Buffer overflow, state confusion |
| Language and config parsers | Grammar plus edge tokens | Crash, hang, assertion |
| Cryptographic helpers | Strict length and padding rules | OOB read, timing-adjacent faults |
| Command-line file tools | Easy harness, fast runs | All of the above |

## Authorization & scope

Record the target, scope, and permission BEFORE any active step.
Write them down in the engagement notes before building anything.
Do not fuzz first and justify later.

Record, at minimum:

| Field | What to write |
|---|---|
| Target | Repository, binary, library, version, and commit |
| Owner | Person or team who owns the code or system |
| Permission | Who authorized fuzzing, when, and in what form |
| Scope in | Components, harnesses, hosts, and time window |
| Scope out | Components, data, and systems explicitly excluded |
| Environment | Local machine, lab, CI, or isolated cluster only |
| Data rules | No real user data in seeds; synthetic inputs only |
| Resource limits | CPU, memory, runtime cap, and stop conditions |
| Disclosure path | Where findings go and who triages them |
| Stop rule | Who can halt the run and how to reach them |

Hard boundaries:

- Fuzz only code and systems inside the recorded scope.
- Never point a fuzzer at a production service you do not own.
- Never fuzz a shared or third-party service to "see what happens".
- Keep fuzzing traffic and processes inside the lab environment.
- Do not use real customer files, captures, or credentials as seeds.
- Sanitize any seed derived from a real file before use.
- Respect licence and embargo terms attached to the authorization.
- If a crash exposes real data, stop, preserve, and escalate.
- If scope is ambiguous, pause and get it clarified in writing.
- A crash on an out-of-scope target is still out of scope: report, do not pursue.

Resource safety is part of authorization:

- Agree CPU, memory, and disk ceilings before long campaigns.
- Agree whether overnight or multi-day runs are permitted.
- Never borrow shared CI capacity for unbounded fuzzing.

## Workflow

### Phase 1 - Define the target surface

1. List every entry point that consumes untrusted bytes.
2. Rank them by reachability, complexity, and historic bug density.
3. Pick one narrow surface for the first campaign.
4. Record the exact version and commit under test.
5. Note the input format, size limits, and required structure.
6. Identify checksums, magic bytes, and length fields up front.
7. Decide the oracle: crash, sanitizer report, timeout, or differential.
8. Write the target and scope record from the section above.

### Phase 2 - Build with instrumentation

9. Build with coverage instrumentation for the chosen engine.
10. Build a second binary with AddressSanitizer enabled.
11. Consider a third build with UndefinedBehaviorSanitizer.
12. Consider MemorySanitizer only for fully instrumented stacks.
13. Keep optimization moderate; heavy optimization hides little and slows builds.
14. Disable or stub network, disk, and time dependencies in the harness path.
15. Confirm the instrumented binary runs a known-good input cleanly.
16. Confirm a deliberately bad input is actually caught.

### Phase 3 - Write or adapt the harness

17. Write the smallest harness that reaches the target surface.
18. Feed bytes directly; avoid files on disk in the hot loop.
19. Initialize once outside the per-input path where the engine allows.
20. Reset or isolate state that would leak between inputs.
21. Reject oversized inputs early with a cheap length check.
22. Return cleanly on invalid input instead of exiting the process.
23. Keep the harness deterministic: no randomness, clocks, or network.
24. Test the harness standalone on valid and invalid samples.

### Phase 4 - Build the seed corpus

25. Collect small, valid, representative inputs for the format.
26. Add edge cases: empty, one byte, truncated, and maximal sizes.
27. Add one input per distinct feature or code path you know of.
28. Strip seeds of any real or sensitive data.
29. Deduplicate and minimize the corpus before the first run.
30. Check corpus coverage with a coverage tool before fuzzing.
31. Keep seeds in version control alongside the harness.

### Phase 5 - Add a dictionary and structure hints

32. Extract magic values, keywords, and tags from the specification.
33. Add tokens from the source: string literals and constants.
34. Add boundary integers: 0, 1, maximum, maximum plus one, negative encodings.
35. For structured formats, consider a custom mutator later, not first.
36. Keep the dictionary small; oversized dictionaries dilute mutations.

### Phase 6 - Smoke run

37. Run for a few minutes, not hours.
38. Watch executions per second and new coverage growth.
39. Confirm crashes save correctly and replay deterministically.
40. Fix harness crashes that are harness bugs, not target bugs.
41. If coverage plateaus instantly, the harness is probably shallow.
42. If executions per second are tiny, profile before scaling.

### Phase 7 - Campaign run

43. Run multiple workers or instances with distinct seeds.
44. Use one instance to explore and others to exploit, where supported.
45. Sync corpora between instances on a schedule.
46. Set memory and per-input timeout limits explicitly.
47. Log coverage, execution count, and crash count over time.
48. Let a healthy campaign run for hours to days, not minutes.
49. Do not babysit; check in at planned intervals and record state.

### Phase 8 - Triage what the fuzzer found

50. Deduplicate crashes by stack trace and sanitizer signature.
51. Replay each unique crash three times to confirm determinism.
52. Discard crashes that do not reproduce on the clean build.
53. Minimize each reproducer while preserving the failure.
54. Classify: memory error, assertion, timeout, out-of-memory, logic.
55. Rank by exploitability signals and reachability, honestly.
56. Root-cause at least the top findings to a function and line.

### Phase 9 - Report and regress

57. File each confirmed bug with its minimized reproducer attached.
58. Add each fixed bug's input to the regression corpus.
59. Verify the fix against the reproducer and the full corpus.
60. Record campaign statistics: time, executions, coverage, findings.
61. Decide: extend the campaign, deepen the harness, or close it.
62. Hand over artifacts and notes so another person can rerun it.

## Techniques

### Engine selection

| Engine | Model | Strengths | Watch out for |
|---|---|---|---|
| libFuzzer | In-process, coverage-guided | Fast, easy CI, great sanitizer fit | One target per binary, process state care |
| AFL++ | Forkserver and persistent mode | Strong mutators, scaling, custom mutators | Setup complexity, system tuning |
| honggfuzz | In-process and external modes | Good sanitizer and Linux perf support | Smaller community, fewer examples |
| AFL (original) | File and stdin driven | Simple, well understood | Superseded by AFL++ for new work |
| Boofuzz | Generation-based, protocol aware | Network protocols and stateful targets | Slower, not coverage-guided by default |
| Peach / Domato style | Grammar or template based | Structured formats, browsers | Effort to write and maintain grammars |
| Radamsa style | General-purpose mutator | Quick black-box campaigns | No coverage feedback, shallow depth |

### Coverage strategies

| Strategy | How it works | Best for |
|---|---|---|
| Edge coverage | Records which control-flow edges fire | General default for native code |
| Block coverage | Records basic blocks only | Coarse signal, lower overhead |
| Path-sensitive feedback | Distinguishes hit counts per edge | Loops and length-driven parsing |
| Comparison tracing | Logs operands of comparisons | Magic bytes, checksums, token checks |
| Value profiling | Feeds observed constants back as mutations | Passing strict equality gates |
| Data-flow feedback | Tracks taint or data comparisons | Deep structured validation |
| Corpus distillation | Keeps only inputs adding new coverage | Keeping runs fast over time |
| Coverage plateau analysis | Stops or redirects when growth stalls | Deciding when to change approach |

### Mutation strategies

| Mutation | Effect on input | When it helps |
|---|---|---|
| Bit flip | Flips single bits or small groups | Header fields, flags, booleans |
| Byte set | Replaces bytes with interesting values | Lengths, types, opcodes |
| Arithmetic | Adds or subtracts small deltas | Sizes, offsets, counts |
| Block insert | Inserts a chunk from the dictionary | Keywords, tags, records |
| Block delete | Removes a span of bytes | Truncation and missing-field paths |
| Block duplicate | Repeats an existing span | Repeated records, chunk lists |
| Splice / crossover | Combines two corpus inputs | Merging two valid structures |
| Havoc | Stacks many random mutations | Broad exploration after warm-up |
| Custom mutator | Applies format-aware edits | Checksummed or compressed formats |
| Structure-aware edit | Mutates a parsed tree, re-serializes | JSON, XML, and similar grammars |

### Passing hard gates

| Gate | Technique |
|---|---|
| Magic header | Dictionary entries plus seed with a valid header |
| Checksum or CRC | Custom mutator that recomputes after mutation |
| Compression layer | Mutate decompressed form, recompress in harness |
| Length consistency | Mutator that repairs length fields after edits |
| Encryption or signing | Fuzz after the verification step, inside the harness |
| Multi-message state | Harness replays a scripted sequence, fuzzer mutates steps |
| Deep nesting limit | Seeds at several depths plus size caps in harness |

### Sanitizer pairing

| Build | Catches | Notes |
|---|---|---|
| AddressSanitizer | OOB, UAF, double-free, stack overflow | Default choice; expect roughly 2x slowdown |
| UndefinedBehaviorSanitizer | Bad shifts, overflow, misalignment | Cheap; run alongside ASan campaigns |
| MemorySanitizer | Uninitialized reads | Needs fully instrumented dependencies |
| ThreadSanitizer | Data races | Separate campaign; not combined with ASan |
| LeakSanitizer | Memory leaks at exit | Usually bundled with ASan on Linux |
| No sanitizer, release build | Plain crashes only | Fast for breadth, weak for diagnosis |

### Speed techniques

| Technique | Gain | Cost |
|---|---|---|
| Persistent mode | Avoids process restart per input | Harness must reset state correctly |
| In-process fuzzing | Removes fork and exec overhead | A crash kills the fuzzer process itself |
| Shared-memory input | Avoids file I/O per execution | More harness code |
| RAM-backed corpus storage | Faster corpus reads and sync | Needs enough memory headroom |
| Smaller target build | Less code per execution | May exclude the surface you need |
| Early size rejection | Skips hopeless oversized inputs | Must not reject valid large inputs |
| Forkserver tuning | Faster child startup | Platform-specific configuration |

### Differential and oracle techniques

| Oracle | Signal | Use case |
|---|---|---|
| Crash oracle | Process dies or sanitizer fires | Memory-safety hunting |
| Timeout oracle | Input exceeds time budget | Complexity and hang bugs |
| Memory oracle | Input exceeds memory budget | Allocation bombs, leaks |
| Differential oracle | Two implementations disagree | Parser and decoder mismatches |
| Round-trip oracle | Encode then decode differs | Codec and serializer bugs |
| Invariant oracle | Assertion or self-check fails | Internal consistency bugs |
| Reference oracle | Output differs from a trusted tool | Format conversion code |

## Tooling

Work from a terminal in a Linux or container environment you control.
Install tools from your distribution or official project sources.
Do not assume any particular local path layout; verify each tool's location.

Core toolchain:

- A C and C++ compiler with sanitizer support, such as Clang or GCC.
- Clang is preferred for libFuzzer and source-based coverage.
- A debugger such as GDB or LLDB for root-cause work.
- Build tooling matching the project: Make, CMake, Meson, or Bazel.
- Version control to pin the exact commit under test.

Fuzzing engines:

| Tool | Role | Typical invocation shape |
|---|---|---|
| libFuzzer | In-process coverage-guided engine | Target binary run with corpus directory and flags |
| AFL++ | Coverage-guided engine and toolkit | Instrument, then launch one or more instances |
| honggfuzz | Coverage-guided engine | Target run with input directory and limits |
| afl-cmin / corpus minimizers | Corpus reduction | Run before campaigns and before sharing |
| afl-tmin / reducer tools | Crash minimization | Run per unique crash during triage |

Supporting tools:

- Sanitizers: ASan, UBSan, MSan, TSan, and LSan as described above.
- Coverage reporting: source-based coverage from the compiler toolchain.
- Symbolization tools so sanitizer traces name functions and lines.
- A crash deduplication helper based on stack-trace hashing.
- System monitors for CPU, memory, and disk during campaigns.
- Containers or virtual machines to isolate long-running campaigns.

Environment tuning that commonly matters:

- Raise core dump limits or disable competing crash handlers.
- Set CPU scaling to performance mode on dedicated fuzzing hosts.
- Point temporary and corpus storage at fast, roomy storage.
- Cap per-process memory so one input cannot starve the host.
- Record environment variables that affect target behaviour.

Minimal command shapes (adapt flags to your build):

```text
# libFuzzer-style run: corpus dir, time cap, per-input limits
./fuzz_target CORPUS_DIR -max_total_time=3600 -rss_limit_mb=2048 -timeout=25

# AFL++-style run: input dir, output dir, one named instance
afl-fuzz -i INPUT_DIR -o OUTPUT_DIR -M main -- ./target @@

# Replay a single reproducer under the sanitizer build
./fuzz_target path/to/reproducer
```

Treat every example above as a shape, not a copy-paste recipe.
Check the installed version's own help before a real campaign.
Flags change between releases; the local help text wins.

## Evidence & reporting

Follow the chain: Evidence -> Finding -> Path.
Evidence is the raw artifact. A finding is what it proves.
A path is how the flaw is reached and what follows from it.

Evidence to preserve for every campaign:

- Target name, version, commit, and build configuration.
- Harness source and the exact flags used for each build.
- Seed corpus manifest and dictionary contents.
- Campaign start and end times, and total executions.
- Coverage reached, and how it was measured.
- Every unique crash input, stored unmodified.
- Sanitizer output for the first reproduction of each crash.
- Minimized reproducer and the tool used to minimize it.
- Replay results: how many attempts, how many reproduced.

Turning evidence into a finding:

| Step | Question to answer |
|---|---|
| Reproduce | Does it fail deterministically on a clean build? |
| Isolate | Is the fault in target code, not harness code? |
| Localize | Which function and line does the trace implicate? |
| Explain | What input property triggers the faulty path? |
| Assess | What is the realistic impact, stated without inflation? |
| Fix path | What change removes the root cause, not the symptom? |
| Regress | Which corpus now guards against recurrence? |

A good finding report contains:

- One-sentence summary naming the bug class and component.
- Affected version and configuration, exactly.
- The minimized reproducer, attached as a file.
- Full sanitizer trace from a clean reproduction.
- Root-cause explanation in plain language.
- Reachability: who can supply such an input, in real deployments.
- Impact assessment separated from the technical description.
- Suggested fix or fix direction, if you have one.
- Verification steps the maintainer can run in minutes.

Reporting discipline:

- Never report an unreproduced crash as a vulnerability.
- Never inflate a denial of service into code execution without proof.
- Separate "crashes reliably" from "is exploitable"; they differ.
- Report duplicates as duplicates; maintainers value honesty.
- Give maintainers the reproducer before any public discussion.
- Follow the disclosure terms recorded in the authorization step.
- Keep raw crash corpora private; they are working exploit material.

Campaign summary template:

```text
Target / version:
Authorization reference:
Duration and executions:
Final coverage:
Unique crashes found:
Confirmed findings filed:
False positives and harness bugs:
Artifacts location:
Next recommended step:
```

## Defence notes

Fuzzing is an offensive technique that exists to make defence real.
Every finding should end as a fix, a test, or a hardened default.

For developers and defenders:

- Fuzz your own parsers before attackers fuzz them for you.
- Run short fuzzing jobs in CI on every relevant change.
- Run long campaigns nightly or weekly on dedicated capacity.
- Keep the regression corpus in the repository, permanently.
- Treat every sanitizer report in CI as a build failure.
- Prefer memory-safe languages for new untrusted-input parsing.
- Where native code is required, isolate parsers in sandboxes.
- Apply least privilege: parsers rarely need network or filesystem.
- Add explicit size, depth, and count limits at format boundaries.
- Validate lengths before allocation, and check integer arithmetic.
- Use hardened allocators and modern compiler mitigations.
- Track fuzzing coverage as a quality metric, not a vanity metric.

For detection and response:

- A fuzzing crash in production telemetry deserves triage, not dismissal.
- Cluster production crashes by signature to spot fuzzing-like probing.
- Keep crash reporting privacy-preserving and opt-in where required.
- Assume any parser bug found internally is findable externally.
- Patch timelines should reflect reachability, not just severity scores.

For programme design:

- Fund corpus and harness maintenance, not just compute.
- Reward deduplication and root-cause quality, not raw crash counts.
- Publish your fuzzing setup so contributors can reproduce results.
- Integrate fuzz targets into continuous fuzzing services when eligible.
- Review harnesses during code review; a shallow harness hides risk.

## Common mistakes

- Fuzzing without written authorization or a defined scope.
- Fuzzing a production service instead of a local build.
- Starting with the whole application instead of one parser surface.
- Writing a harness that shells out or reads files per input.
- Letting global state leak between inputs and poison results.
- Using huge, unminimized real-world files as the only seeds.
- Using real user data as seed material.
- Skipping the dictionary on a format full of magic values.
- Running without sanitizers and calling silent corruption "no bugs".
- Running one instance for ten minutes and declaring the code safe.
- Ignoring a flat coverage line; it means the search is stuck.
- Chasing execution speed while the harness barely reaches the code.
- Reporting every crash file as a separate vulnerability.
- Skipping minimization, so maintainers cannot act on reports.
- Claiming exploitability from a crash alone, without analysis.
- Losing the reproducer or the exact build that produced it.
- Fuzzing an unpinned build that nobody can rebuild later.
- Letting corpora grow unbounded until runs slow to a crawl.
- Forgetting to add fixed bugs to the regression corpus.
- Treating a timeout as unimportant; hangs are availability bugs.
- Disabling sanitizer options to make a crash "go away".
- Publishing crash corpora or reproducers before a fix exists.

## Self-check

Before calling a campaign or a finding done, confirm each item:

- [ ] Target, scope, and permission were recorded before any active step.
- [ ] The build under test is pinned to a named version or commit.
- [ ] The harness is deterministic, in-process where possible, and fast.
- [ ] Seeds are synthetic or sanitized, small, and coverage-checked.
- [ ] A dictionary or structure hints were considered and recorded.
- [ ] A smoke run proved crashes save and replay correctly.
- [ ] Sanitizers were enabled and their output symbolized.
- [ ] Campaign limits for time, memory, and input size were set.
- [ ] Coverage growth was observed, not assumed.
- [ ] Every reported crash reproduces on a clean build.
- [ ] Crashes were deduplicated by signature, not by file count.
- [ ] Each confirmed finding has a minimized reproducer attached.
- [ ] Impact claims match the evidence, with no inflation.
- [ ] Fixed bugs were added to a regression corpus.
- [ ] Artifacts, flags, and statistics were recorded for reruns.
- [ ] Disclosure followed the terms in the authorization record.
- [ ] Nothing outside the recorded scope was fuzzed or pursued.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
