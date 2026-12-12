---
name: offensive-fuzzing
description: Coverage-guided fuzzing with libFuzzer, AFL++, and honggfuzz to find memory-safety and parser bugs in authorized targets and owned codebases.
---

# Fuzzing

Find real bugs by feeding a program millions of mutated inputs and watching coverage and sanitizers, not by guessing payloads one at a time.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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

> **The principle:** Use this skill on authorized research targets and owned codebases. Build the target, instrument it, seed it well, and let it run. Then triage honestly: deduplicate, minimize, root-cause, and report.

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

> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission BEFORE any active step. Write them down in the engagement notes before building anything. Do not fuzz first and justify later.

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

```mermaid
flowchart TD
    A["1 · Define the target surface"] --> B["2 · Build with instrumentation"] --> C["3 · Write or adapt the harness"] --> D["4 · Build the seed corpus"] --> E["5 · Add a dictionary and structure hints"] --> F["6 · Smoke run"] --> G["7 · Campaign run"] --> H["8 · Triage what the fuzzer found"] --> I["9 · Report and regress"]
```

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

> [!TIP]
> Work from a terminal in a Linux or container environment you control. Install tools from your distribution or official project sources. Do not assume any particular local path layout; verify each tool's location.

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

## Coverage-guided theory in depth

Coverage guidance is the reason modern fuzzers outperform blind mutation.
A blind fuzzer treats every input that does not crash as equally useless.
A coverage-guided fuzzer treats a non-crashing input as valuable if it
exercises code that no previous retained input exercised.
That single feedback loop turns random search into directed exploration.
The fuzzer maintains a corpus of inputs that collectively cover the
program, mutates them, and retains any mutant that expands coverage.

### How edge coverage works

Compilers instrument control-flow edges, not just lines or functions.
An edge is a transition from one basic block to another.
A basic block is a straight-line sequence with one entry and one exit.
Instrumented code updates a shared coverage map on each edge taken.

In AFL-family instrumentation the classic scheme works as follows:

| Step | What happens |
|---|---|
| Compile time | Each basic block is assigned a pseudo-random identifier |
| Run time | On entry, the block id is combined with the previous block id |
| Map update | The combined value indexes a byte in a shared coverage bitmap |
| Hit counting | The byte records a bucketed count of how often the edge fired |
| Comparison | The fuzzer compares the map after a run with the global map |
| Retention | An input is kept if it sets a new bit or a new hit-count bucket |

The bucketing of hit counts is deliberate.
A loop taken 3 times and a loop taken 4 times may follow different
later paths, for example when a count controls a copy length.
A loop taken 1,000 times and one taken 1,001 times rarely differ
in a way that matters for exploration, so counts are grouped into
powers-of-two style buckets: 1, 2, 3, 4-7, 8-15, 16-31, and so on.
That gives path sensitivity where it matters without exploding the
state space with trivially different loop counts.

In LLVM SanitizerCoverage, used by libFuzzer, instrumentation is
inserted by the compiler at function entry or on edges depending on
the selected mode. Common modes include:

| SanitizerCoverage mode | Signal collected | Typical use |
|---|---|---|
| `trace-pc-guard` | Guard variable per edge, callback on first hit | Classic libFuzzer edge coverage |
| `inline-8bit-counters` | Inline counter incremented per edge | Lower call overhead, widely used |
| `inline-bool-flag` | Boolean flag per edge | Cheapest signal, no hit counts |
| `pc-table` | Table mapping counters to program counters | Coverage reporting and mapping |
| `trace-cmp` | Callbacks logging comparison operands | Comparison tracing, see below |
| `trace-div` / `trace-gep` | Division and pointer-index operands | Extra data-flow hints for mutator |

Selection guidance:

- Prefer `inline-8bit-counters` with `pc-table` for new libFuzzer
  targets when the toolchain supports it; it is the common OSS-Fuzz
  configuration and supports coverage reporting.
- Use `trace-pc-guard` when matching older project build scripts.
- Do not stack multiple independent coverage schemes on one binary
  without a reason; overhead rises and signals can conflict.
- Coverage instrumentation and sanitizers are separate passes.
  A typical Clang fuzz build enables both at once, for example
  `-fsanitize=fuzzer,address` for a libFuzzer target, which links
  the engine, coverage, and AddressSanitizer together.

### What coverage does and does not measure

| Coverage can tell you | Coverage cannot tell you |
|---|---|
| Which edges a corpus has reached | Whether reached code was checked correctly |
| Whether search is still expanding | Whether unreached code is reachable at all |
| Which seeds are redundant | Whether two inputs test different data states |
| Where a harness stops early | Whether the oracle would catch a logic bug |
| Relative depth of two campaigns | Absolute security of the target |

Important consequences:

- Two inputs with identical edge coverage can carry very different
  data. A purely coverage-driven queue may discard the second input
  even though its data state is closer to a bug. Schedulers that
  occasionally favour newer or smaller inputs mitigate this.
- Coverage is measured on the instrumented build. Code compiled out,
  code in uninstrumented libraries, and code in child processes is
  invisible unless separately instrumented.
- Maximising coverage percentage is not the goal. The last few
  percent often contain error handlers, platform branches, and
  defensive code that costs enormous effort for little bug yield.
  Bug yield per CPU-hour is the operational metric.

### Comparison tracing and data-flow feedback

Many parser gates are equality checks against multi-byte values:
magic numbers, chunk type tags, keyword strings, version fields,
and checksums approximated by comparisons. Random mutation almost
never guesses a 4-byte magic value in reasonable time: the chance
of hitting one exact 32-bit value by chance is about 1 in 4 billion
per attempt, before accounting for position.

Comparison tracing solves this by observing comparisons at run time:

1. Instrumentation logs the operands of integer and memory
   comparisons (`memcmp`, `strcmp`, and compiler-generated compares).
2. The fuzzer records operand pairs where one side came from input.
3. The mutator tries substituting the other operand's bytes into
   the input at plausible positions.
4. Inputs that pass the gate reach new coverage and are retained.

Implementations of the same idea:

| Mechanism | Engine / tool | Notes |
|---|---|---|
| `trace-cmp` in SanitizerCoverage | libFuzzer | Feeds comparison data to the in-process mutator |
| Value profile (`-use_value_profile=1`) | libFuzzer | Rewards inputs matching comparison operands |
| CmpLog | AFL++ | Separate instrumented build logs comparison operands |
| RedQueen-style input-to-state | AFL++ CmpLog workflows | Substitutes logged operands back into inputs |
| LAF-Intel style splitting | AFL++ / compiler passes | Splits multi-byte compares into byte-wise compares |
| Dictionary auto-extraction | Both families | Constants harvested from comparisons join the token pool |

Practical rules for comparison feedback:

- Enable it when seeds stall at a known header or token check.
- Expect higher per-execution cost; tracing every comparison is
  not free. Measure executions per second before and after.
- CmpLog in AFL++ normally uses a separate binary build for the
  logging pass so the main campaign keeps full speed; follow the
  AFL++ documentation for the two-build pattern.
- Comparison tracing does not fix checksums. A CRC or hash gate
  needs the harness or a custom mutator to recompute the value,
  because no observed operand equals a valid checksum for mutated
  data until the checksum itself is repaired.
- Splitting comparisons changes the compiled code. Always confirm
  a crash found on a split-compare build reproduces on the normal
  sanitizer build before reporting it.

### Feedback beyond edges

| Feedback type | Signal | Strength | Cost |
|---|---|---|---|
| Edge coverage | New control-flow edge | General exploration | Low |
| Hit-count buckets | New loop-count range | Length and loop logic | Low |
| Comparison operands | Near-miss equality data | Magic values, tokens | Medium |
| Function / context coverage | Same edge in new call context | Shared helpers, dispatchers | Medium |
| Data-flow / taint hints | Input bytes reaching sinks | Targeted mutation placement | High |
| State coverage | Protocol state visited | Stateful targets | Requires modelling |
| Sanitizer feedback | Near-miss memory errors | None by default; sanitizers are oracles | Build-dependent |

Use the cheapest feedback that unblocks the target.
Adding exotic feedback to a target that has not yet exhausted edge
coverage plus a dictionary is wasted complexity.

## Fuzzing paradigms compared

"Fuzzing" names a family of strategies, not one technique.
Choosing the wrong paradigm for a format wastes whole campaigns.

### Mutational fuzzing

Mutational fuzzing starts from real seed inputs and applies
structure-blind edits: bit flips, arithmetic on integers, block
insertion, deletion, duplication, and splicing of two inputs.

| Property | Assessment |
|---|---|
| Setup cost | Lowest; needs only example inputs |
| Format knowledge needed | None to start |
| Depth reached | Good for lenient parsers, poor past strict gates |
| Best paired with | Coverage guidance, dictionaries, comparison tracing |
| Typical engines | AFL++, libFuzzer, honggfuzz in default modes |
| Failure mode | Stalls at checksums, compression, and encryption layers |

Mutational fuzzing is the correct default for most native parsers.
Its weakness is validity: most mutants are rejected early, so the
effective search concentrates near the entry validation code unless
feedback and structure hints push it deeper.

### Generational fuzzing

Generational fuzzing creates inputs from scratch from a model of
the format, rather than mutating existing files.

| Property | Assessment |
|---|---|
| Setup cost | High; a generator or model must be written |
| Format knowledge needed | Detailed specification knowledge |
| Depth reached | Deep, because generated inputs are mostly valid |
| Best paired with | Strict formats, protocol message sequences |
| Typical tools | Boofuzz, custom generators, Peach-style models |
| Failure mode | Model blind spots: the generator never emits what it does not know |

Generational fuzzing explores the space the modeller imagined.
It systematically misses malformed-structure bugs in dimensions the
model treats as fixed. Combining generation for structure with
mutation for field values is a common and effective hybrid.

### Grammar-based and structure-aware fuzzing

Grammar-based fuzzing mutates a parsed representation, then
serialises it back to bytes. The input is decoded into a tree or
object model, nodes are swapped, duplicated, or edited, and the
result is re-encoded so structural invariants survive.

| Layer | Example formats | Mutation unit |
|---|---|---|
| Text grammar | JSON, XML, HTML, SQL, config languages | Token, node, subtree |
| Binary structure | PNG chunks, ELF sections, archive members | Record, chunk, field |
| Message grammar | Protocol frames, RPC messages | Message, field, sequence |
| Program grammar | JavaScript, Lua, shader languages | AST node, statement |

Routes to structure awareness, from cheapest to most involved:

1. Dictionary plus mutational fuzzing. Often enough for formats
   with magic values but lenient structure.
2. Custom mutator. The engine calls target-supplied code to mutate
   an input. libFuzzer supports this through
   `LLVMFuzzerCustomMutator`, and optionally
   `LLVMFuzzerCustomCrossOver` for combining two inputs.
   AFL++ supports custom mutators written in C or Python through
   its documented mutator interface.
3. Structure-aware harness. The harness parses the input into
   fields and interprets bytes as decisions (which branch, how
   many records) rather than feeding raw bytes to the parser.
4. Full grammar generator with mutation of the generation tree.

Custom mutator contract, in general terms:

| Requirement | Why it matters |
|---|---|
| Deterministic given the same seed value from the engine | Replay and minimisation depend on it |
| Respects the maximum size passed by the engine | Oversized outputs are truncated or rejected |
| Returns the new size, never writes past the output buffer | A mutator bug corrupts the fuzzer itself |
| Repairs checksums and lengths after edits | Keeps mutants valid enough to go deep |
| Falls back to ordinary mutation sometimes | Preserves exploration outside the model |

### Black-box, grey-box, and white-box

| Approach | Knowledge of target | Feedback | When to choose it |
|---|---|---|---|
| Black-box | None; inputs and outputs only | Exit status, timing, responses | Closed binaries, remote systems in a lab |
| Grey-box | Instrumented binary | Coverage plus crash oracle | Default for owned native code |
| White-box | Source and semantics | Symbolic or concolic execution aids | Small critical functions, gate solving |

Grey-box coverage-guided fuzzing dominates practice because it
balances cost and depth. White-box techniques such as symbolic
execution solve individual hard branches well but scale poorly as
whole-program fuzzers; they are best used to unblock a specific
gate a grey-box campaign has identified.

### Snapshot and in-memory techniques

Restarting a process or re-initialising a large application per
input caps throughput. Snapshot fuzzing restores a memory snapshot
taken after initialisation instead of repeating setup.

- Persistent mode (AFL++ and libFuzzer in-process loops) is the
  simplest form: initialise once, loop over inputs in one process.
- Forkserver mode starts children from a stopped, initialised
  parent, avoiding repeated dynamic loading and setup.
- Full snapshot fuzzing, used for kernels, hypervisors, and large
  applications, restores registers and memory; it is powerful but
  requires specialised tooling and careful state hygiene.
- The trade-off is always the same: the faster the reset, the
  greater the risk that state leaks between inputs and produces
  false crashes or hides real ones. Verify determinism explicitly.

## Corpus science

The corpus is the fuzzer's memory. Campaign quality is bounded by
corpus quality more often than by mutator cleverness.

### Seed selection principles

| Principle | Practice |
|---|---|
| Small | Prefer the smallest input exercising each feature |
| Valid first | Start from inputs the target accepts end to end |
| Diverse | One seed per feature, option, version, and sub-format |
| Independent | Avoid near-duplicates; they add time, not coverage |
| Synthetic | Build seeds by hand when real files carry sensitive data |
| Documented | Record where each seed came from and what it covers |

Seed sources, in rough order of value:

1. The project's own test files and conformance suites.
2. Minimal hand-built examples, one per documented feature.
3. Specification examples and interop test vectors.
4. Files produced by the target's own encoder or writer.
5. Sanitised, minimised samples from bug trackers for the format.
6. Generated inputs from a format generator, coverage-filtered.

Anti-patterns:

- Seeding with a few multi-megabyte real-world files. The fuzzer
  spends its budget parsing bulk data instead of exploring logic.
- Seeding only with invalid inputs. The search starts at the
  rejection path and must rediscover validity by chance.
- Seeding with files that require external resources (linked
  files, network fetches) the harness cannot provide.

### Corpus minimisation

Minimisation keeps, for each covered edge, the smallest and
fastest input known to cover it, and discards the rest.

| Tool / mode | Engine family | What it does |
|---|---|---|
| `afl-cmin` | AFL++ | Selects a small subset of a corpus preserving coverage |
| `afl-cmin.bash` | AFL++ | Parallel-friendly variant of the same idea |
| `-merge=1 NEW_DIR OLD_DIRS...` | libFuzzer | Merges corpora, keeping inputs that add coverage or features |
| `-minimize_crash=1` | libFuzzer | Minimises a single crashing input (crash mode, not corpus mode) |
| `afl-tmin` | AFL++ | Minimises a single input while preserving its behaviour |

Run minimisation:

- Before the first long campaign, on the hand-collected seeds.
- After merging corpora from multiple instances or campaigns.
- Before committing a corpus to version control or CI.
- Periodically during very long campaigns, on a copy, never on
  the live queue of a running instance unless the engine's own
  documentation describes a safe procedure for it.

Cautions:

- Minimisation is coverage-relative. A corpus minimised against
  one build may discard inputs that matter for another build,
  another sanitizer, or a differential oracle.
- Keep an unminimised archive of interesting inputs separately.
  Minimised corpora are for speed, not for historical record.
- libFuzzer merge also considers feature sets beyond raw edge
  coverage in some modes; read the merge output rather than
  assuming only file count matters.

### Corpus merging and sharing

| Situation | Procedure |
|---|---|
| Multiple AFL++ instances, one host | Use main/secondary instance layout; instances sync via the shared output directory structure |
| Multiple libFuzzer workers | Point workers at the same corpus directory, or merge per-worker corpora periodically |
| Two separate campaigns | Minimise the union, then coverage-check against the current build |
| Importing a public corpus | Sanitise, minimise, and coverage-check before use; treat files as untrusted |
| Regression corpus | Append-only in practice: add fixed-bug inputs, remove only with review |

Corpus health indicators:

- Total files and total bytes both stay modest for the format.
- Average input size does not creep upward over the campaign.
- A fresh minimisation run discards only a small fraction.
- Coverage of the corpus alone (no fuzzing) is close to the
  coverage the last campaign reached.

### Corpus lifecycle

1. Collect: gather seeds from the sources above.
2. Sanitise: remove real data, credentials, and personal files.
3. Minimise: reduce to a coverage-preserving starter set.
4. Version: store harness, dictionary, and corpus together.
5. Grow: let campaigns add inputs; sync and merge on a schedule.
6. Prune: re-minimise when size or run time degrades.
7. Retire: when the format version changes, re-validate every
   seed against the new build instead of assuming continuity.

## Dictionary construction

A dictionary is a set of tokens the mutator inserts or substitutes
as whole units: magic bytes, keywords, tags, and boundary values.
Dictionaries are the cheapest depth upgrade available.

### Token sources

| Source | Examples |
|---|---|
| Format specification | Magic numbers, chunk names, field tags, opcodes |
| Source code literals | String constants, comparison constants, error strings |
| Protocol definitions | Method names, header names, status values |
| Existing seeds | Distinctive substrings extracted from valid files |
| Documentation and tests | Example keywords, option names, enum values |
| Comparison tracing output | Constants the code compares input against |

### Format and syntax

AFL++ and libFuzzer share a compatible dictionary text format.
Each entry is a named token on its own line:

```text
# Comment lines start with a hash.
magic_png="\x89PNG\r\n\x1a\n"
tag_IHDR="IHDR"
kw_true="true"
len_0=""
```

Rules that apply in practice:

- Names are labels for humans; the byte value is what matters.
- Byte values are quoted strings supporting hex escapes such as
  `\x89` and common escapes such as `\r` and `\n`.
- AFL++ also supports an optional level suffix on entries used by
  some dictionary workflows; plain entries work in both engines.
- libFuzzer loads a dictionary with `-dict=FILE` and reports how
  many dictionary entries it applied during runs.
- AFL++ loads dictionaries with `-x FILE` (or a directory of
  dictionary files) on the `afl-fuzz` command line.
- honggfuzz accepts dictionaries through its own documented
  dictionary option; check the installed version's help.

### Sizing and tuning

| Dictionary size | Expected effect |
|---|---|
| 0 entries | Fuzzer must discover every constant by chance |
| Tens of entries | Right size for most binary headers and tag sets |
| Low hundreds | Reasonable for keyword-rich text formats |
| Thousands | Usually dilution: most tokens are never useful |
| Tens of thousands | Mutator spends budget inserting irrelevant tokens |

Tuning procedure:

1. Build a first dictionary from the specification and source
   literals only.
2. Run a smoke campaign and note which gates still block progress.
3. Add tokens for those gates specifically.
4. Remove token groups that produced no new coverage across a
   long run when dictionary size is a suspected problem.
5. Keep separate dictionaries per sub-format rather than one
   giant merged file, and run separate targets where practical.

Boundary values worth including for integer-heavy formats:

- Encodings of 0, 1, and the field's maximum value.
- Maximum plus one, where the encoding can express it.
- All-`0xFF` patterns at each field width (1, 2, 4, and 8 bytes).
- Values at power-of-two boundaries in both endiannesses.
- Negative values in signed encodings, for example `\xff\xff`.

> [!WARNING]
> Do not put whole files or long prose into a dictionary. Tokens are building blocks, not seeds.

## Sanitizer integration matrix

Sanitizers are compile-time instrumentation that turns latent
memory and undefined-behaviour errors into immediate, diagnosable
failures. Fuzzing without a sanitizer misses silent corruption.

### Capability matrix

| Sanitizer | Detects | Misses | Relative slowdown | Build notes |
|---|---|---|---|---|
| AddressSanitizer (ASan) | Heap, stack, and global OOB; UAF; double-free; stack overflow | Uninitialised reads; data races; logic errors | Roughly 2x typical | Default fuzzing build; pairs with LSan |
| LeakSanitizer (LSan) | Leaks at process exit | Leaks in long-running persistent loops unless checked explicitly | Low | Bundled with ASan on Linux; can be disabled at run time |
| MemorySanitizer (MSan) | Uninitialised reads | Everything ASan catches | Roughly 2-3x typical | Needs all code, including libraries, MSan-instrumented |
| UndefinedBehaviorSanitizer (UBSan) | Signed overflow, bad shifts, misalignment, invalid enum/bool loads, null dereference checks (per options) | Memory errors outside its checks | Low | Enable per-check options deliberately; recovery vs halt mode matters |
| ThreadSanitizer (TSan) | Data races, some lock-order problems | Memory errors outside race detection | Roughly 5-15x typical | Separate campaign; incompatible with ASan in one binary |
| Control Flow Integrity (CFI) | Invalid indirect calls | Data-only corruption | Low-medium | Needs link-time optimisation builds |
| HWAddressSanitizer (HWASan) | Similar classes to ASan on supporting hardware | Same blind spots as ASan conceptually | Lower than ASan where supported | Platform-specific (AArch64 focus) |

Slowdown figures are planning approximations from project
documentation and field experience, not guarantees; measure on
the actual target.

### Combination rules

| Combination | Verdict | Reason |
|---|---|---|
| ASan + UBSan | Recommended default pair | Complementary, low conflict |
| ASan + LSan | Standard on Linux | Leak reports at exit or on demand |
| ASan + TSan | Not combinable in one binary | Both instrument memory access incompatibly |
| MSan + ASan | Not combinable | Different shadow-memory schemes |
| MSan + UBSan | Workable | Common for uninitialised-read campaigns |
| TSan alone | Separate campaign | Race findings need their own triage |
| No sanitizer | Breadth runs only | Finds only crashes the program itself notices |

### Run-time configuration discipline

- Symbolisation must work before a campaign starts. Verify that a
  test crash prints function names and line numbers, not raw
  addresses. Sanitizer symbolisation depends on an external
  symbolizer tool being findable at run time.
- Set sanitizer options explicitly in campaign scripts rather
  than relying on defaults that differ across environments.
  Relevant option families include abort-on-error behaviour,
  halt-on-error for UBSan, leak detection toggles, and
  allocator quarantine sizes for ASan.
- Record the sanitizer options with the campaign evidence.
  A crash that appears only with a large quarantine or a
  specific allocator setting is still real, but maintainers
  need those settings to reproduce it.
- Keep a non-sanitizer build for one purpose only: confirming
  whether a sanitizer finding corresponds to a crash or
  misbehaviour in a production-like build. Never treat absence
  of a plain crash as absence of a bug.
- In CI, treat any sanitizer report as a failure even when the
  process exit code would otherwise look benign, and preserve
  the full report text as a build artifact.

### Oracle quality by build

| Build | Oracle strength | Best use |
|---|---|---|
| ASan + UBSan, coverage | Strongest general oracle | Main campaign |
| MSan, coverage | Strong for uninitialised data | Follow-up campaign on fully built stack |
| TSan, coverage | Strong for races | Targeted campaign on concurrent code |
| Plain coverage build | Weak (crashes and asserts only) | Speed scouting, coverage mapping |
| Release build | Weakest | Exploitability context, never primary search |

## Protocol and stateful fuzzing

Many high-value targets are not single-input parsers.
They are state machines: a handshake, authentication exchange,
or multi-step transaction must happen before deep code is reached.
Feeding one mutated blob to such a target tests only its first
message handler.

### Why stateless fuzzing stalls on protocols

| Obstacle | Effect |
|---|---|
| Sequence checks | Later messages rejected until earlier steps complete |
| Session state | Counters, nonces, and negotiated options gate parsing |
| Checksums and MACs per message | Mutated messages fail integrity checks |
| Encryption after handshake | Post-handshake bytes are opaque to a blind mutator |
| Timers and retries | Slow or flaky execution destroys throughput |

### Approaches

| Approach | How it works | Trade-off |
|---|---|---|
| Sequence-as-input harness | One input encodes a whole message sequence; harness replays it step by step | Keeps coverage guidance; needs harness design |
| Generational protocol fuzzing | A model (for example Boofuzz) defines messages and state graph, mutates fields | No coverage by default; strong structure |
| Recorded-session mutation | Real session transcripts are captured in a lab and mutated per message | Realistic state, but transcripts may contain sensitive data |
| In-process state harness | Harness drives the implementation's internal API through states directly | Fast and deep; bypasses framing code unless included deliberately |
| Snapshot at post-handshake | Snapshot taken after a valid handshake; fuzzing resumes from there | Tests deep states; snapshot tooling required |
| Grammar plus coverage hybrid | Generated structure with coverage feedback from an instrumented build | Most engineering effort, best depth |

Design rules for stateful harnesses:

1. Make state transitions part of the mutated input, not fixed
   script, wherever the goal is exploring state confusion bugs.
2. Reset state fully between inputs. Leaked sessions produce
   crashes that do not replay.
3. Include invalid transitions deliberately: out-of-order,
   duplicated, and skipped messages are where state machines fail.
4. Decide explicitly whether integrity checks are repaired by the
   harness, bypassed inside the build, or left intact. Record the
   choice; it changes which bugs are reachable.
5. Fuzz the pre-authentication surface separately from the
   post-authentication surface. They have different attackers.
6. Watch throughput honestly. A stateful harness doing tens of
   executions per second needs either heavy parallelism or a
   narrower target to be worthwhile.

Protocol-specific attention points:

- Length and framing fields at every message boundary.
- Version and capability negotiation downgrade paths.
- Compression or encoding negotiated mid-session.
- Error handling that leaves the session in a partial state.
- Re-keying, resumption, and reconnection logic.
- Half-open and timeout states, where one side has moved on.

## Kernel fuzzing and syzkaller

Kernel fuzzing differs from userspace fuzzing in target, harness,
and blast radius. A kernel crash is a machine crash, so execution
runs in virtual machines, and the "input" is a sequence of system
calls rather than a file.

### The syzkaller model

syzkaller, originally developed at Google and used continuously
against Linux and several other kernels, is the reference design:

| Component | Role |
|---|---|
| `syz-manager` | Coordinator: starts VMs, distributes work, collects crashes, maintains corpus |
| `syz-fuzzer` | Runs inside or beside each VM; generates and mutates syscall programs |
| `syz-executor` | Executes a generated program: a sequence of syscalls with arguments and return-value reuse |
| syzlang descriptions | Declarative descriptions of syscall interfaces: types, resources, and argument structure |
| KCOV | Kernel coverage interface providing edge coverage from the running kernel to the fuzzer |
| `syz-prog2c` | Converts a crashing program into a standalone C reproducer |

Key ideas to understand:

- Programs, not blobs. A syzkaller input is a typed sequence of
  calls where later arguments can reference resources (file
  descriptors, sockets, handles) returned by earlier calls.
  Mutation operates on calls, arguments, and resource wiring.
- Descriptions define the reachable surface. If a subsystem has
  no syzlang description, the fuzzer cannot reach it. Description
  quality and coverage of new ioctls and interfaces decide what
  gets tested, exactly as harness quality does in userspace.
- Coverage comes from the kernel itself via KCOV, collected per
  thread and compared by the fuzzer in the usual coverage-guided
  loop.
- Crashes are kernel panics, hangs, KASAN reports, lockdep
  reports, and similar. The kernel is built with sanitizers and
  debug checks: KASAN (the kernel counterpart of ASan), UBSan
  equivalents, lockdep for locking errors, and KMSAN for
  uninitialised memory in kernels where it is enabled.
- Reproduction is a separate discipline. syzkaller attempts
  automatic minimisation of the program and generation of a C
  reproducer, and reports whether the crash reproduces reliably,
  because concurrent and racy kernel bugs often do not.

### Kernel campaign discipline

| Concern | Practice |
|---|---|
| Isolation | Always run executor targets in disposable VMs, never on a host you care about |
| Configuration | Fuzz a kernel configuration close to the one you ship or defend |
| Subsystem focus | Enable and describe the subsystems in scope; disable unrelated noise where possible |
| Crash triage | Separate KASAN reports, panics, hangs, and lockdep splats; deduplicate by report title and stack |
| Bisection | Automated bisection to the introducing commit is standard practice for regressions |
| Disclosure | Kernel findings follow the kernel community's and vendor's disclosure processes |

### Userspace lessons that transfer

- Harness equals description: investment in interface modelling
  pays more than raw execution count.
- Corpus minimisation and program minimisation are the same
  discipline at different layers.
- Sanitizer reports are the oracle; a silent hang is the weakest
  signal and the most expensive to triage.
- Continuous operation finds what one-off runs cannot, because
  new descriptions and new kernel code constantly add surface.

Other kernel and firmware fuzzing approaches exist (syscall
tracing replay, hypervisor-based snapshot fuzzing of drivers, and
emulation-based rehosting), but the syzkaller architecture above
is the proven baseline to understand first.

## Distributed and continuous fuzzing

A laptop run finds shallow bugs. Serious programmes fuzz
continuously, on many machines, for the lifetime of the code.

### The ClusterFuzz and OSS-Fuzz model

ClusterFuzz is Google's fuzzing infrastructure, open-sourced and
also the backend of OSS-Fuzz, the continuous fuzzing service for
open-source projects. Its model generalises to self-hosted setups:

| Layer | Responsibility |
|---|---|
| Project integration | Dockerfile, build script, fuzz targets, seed corpora, dictionary per project |
| Build system | Regular builds of targets with each engine and sanitizer combination |
| Bot fleet | Machines that run fuzzing tasks, corpus pruning, and minimisation tasks |
| Corpus management | Per-target corpora stored, pruned, and shared across bots |
| Crash processing | Deduplication, minimisation, regression-range finding, and issue filing |
| Issue tracker integration | Reports filed with reproducer, stack, and regression range; auto-closed when fixed |
| Verification | Fixed bugs are verified against the reproducer before closure |

OSS-Fuzz integration facts a practitioner should know:

- A project supplies a `project.yaml` (metadata and contacts), a
  `Dockerfile` (build environment), and a `build.sh` that compiles
  fuzz targets and copies them, plus dictionaries and seed corpus
  archives, into the output directory conventionally named `$OUT`,
  with source in `$SRC` and work space in `$WORK`.
- Supported engines in that ecosystem are libFuzzer, AFL++, and
  honggfuzz; supported sanitizers centre on Address, Memory, and
  UndefinedBehaviour, subject to per-engine compatibility.
- Builds must be static-friendly and self-contained enough to run
  on the infrastructure's bots; targets that depend on the build
  machine's environment fail integration.
- CIFuzz is the companion for pull-request level fuzzing: it runs
  affected fuzz targets briefly in CI (GitHub Actions workflows
  are provided) so a change is fuzzed before merge, not only after.

### Scaling patterns for self-hosted campaigns

| Pattern | Shape | When it fits |
|---|---|---|
| Single host, many instances | One engine instance per core with corpus sync | First scale-up from a laptop run |
| Host fleet, shared storage | Workers pull corpus, push crashes and new inputs | Team campaigns on owned hardware |
| Cloud batch | Short-lived workers run time-boxed campaign slices | Bursty capacity, cost-capped programmes |
| Continuous service | ClusterFuzz or equivalent manages everything | Long-lived multi-project programmes |
| CI smoke fuzzing | Minutes-long runs per change in the build pipeline | Regression prevention, not discovery depth |

Scaling rules that hold at every size:

1. Deduplication must be centralised. Ten workers reporting the
   same crash is one finding, not ten.
2. Corpus sync is a feature, not housekeeping. An input found by
   one worker is exploration capital for all of them.
3. Minimisation and pruning are scheduled tasks, not manual
   favours. Unpruned corpora degrade the whole fleet.
4. Crash storage needs retention rules. Raw crash corpora are
   sensitive and bulky; keep minimised reproducers long-term and
   raw outputs on a shorter clock.
5. Metrics aggregate across the fleet: coverage per target,
   executions per second per worker, unique crashes per day, and
   mean time from crash to filed, minimised finding.
6. A worker that finds nothing for days is information: check its
   build freshness and corpus sync before adding more workers.

### Continuous fuzzing programme rhythm

| Cadence | Activity |
|---|---|
| Per change | CIFuzz-style short runs on affected targets |
| Nightly | Fresh build, corpus merge and prune, medium campaigns |
| Weekly | Coverage and plateau review, dictionary and harness updates |
| Per release | Long campaign on the release candidate build |
| On new dependency version | Re-seed and re-run targets covering that component |

## Coverage plateau analysis and campaign metrics

Every campaign plateaus. Skill lies in telling a healthy plateau
(the reachable space is well explored) from a stuck plateau (a
gate, harness flaw, or mutator limit is blocking depth).

### Reading the growth curve

| Curve shape | Likely meaning | Response |
|---|---|---|
| Steady growth, slowing gradually | Healthy exploration | Continue; plan scale or duration |
| Immediate flat line | Harness rejects almost everything early | Fix harness, seeds, or magic gates |
| Growth, then hard flat line | A gate: checksum, state, or strict validation | Dictionary, CmpLog, custom mutator, or deeper harness |
| Staircase: flat, jump, flat | New regions unlocked in bursts | Normal for structured formats; continue |
| Growth with falling exec/sec | Corpus inputs getting larger or slower | Re-minimise corpus, cap input size |
| Flat coverage, rising crashes | One bug family dominating the queue | Triage and fix, then resume on patched build |

### Metrics that matter

| Metric | What it diagnoses |
|---|---|
| Executions per second (per instance and total) | Harness and build efficiency |
| Total executions | Campaign effort actually delivered |
| Edges / features covered, absolute and over time | Exploration progress |
| Corpus size (files and bytes) and median input size | Corpus health and bloat |
| New coverage per hour | Marginal value of continuing unchanged |
| Unique crashes (deduplicated) | Finding rate, honestly counted |
| Crash reproducibility rate | Harness determinism and finding quality |
| Time to first crash on a known-bug build | Sanity check for a new harness |
| Percentage of corpus inputs reaching past entry validation | Harness depth indicator |

Tooling for these numbers:

- AFL++ status is visible per instance in `afl-fuzz`'s status
  screen and summarised across instances with `afl-whatsup`;
  `afl-plot` renders historical graphs from an instance's plot
  data for longer reviews.
- `afl-showmap` runs one input (or a corpus) and shows the edge
  map it produces; it is the standard way to check whether a
  specific input reaches expected code.
- libFuzzer prints periodic statistics lines during a run
  (executions, corpus size, coverage and feature counts, peak
  memory) and fuller summaries with `-print_final_stats=1`.
- Source-based coverage reports (LLVM coverage tooling) map
  corpus coverage back to lines and functions for human review;
  use them at plateau reviews, not as a live dashboard.

### Plateau response playbook

Work these steps in order; stop when growth resumes:

1. Confirm the build is current and the corpus is syncing.
2. Run `afl-showmap` or a coverage report on recent corpus inputs
   and find where execution stops.
3. Read the stopping point in source. Name the gate precisely.
4. If the gate is constants: extend the dictionary, enable
   comparison tracing (CmpLog or value profile).
5. If the gate is integrity: add checksum repair to the harness
   or a custom mutator.
6. If the gate is structure: move to a structure-aware mutator
   or a sequence-as-input harness.
7. If the gate is state: apply the stateful approaches above.
8. If no gate is visible and growth is genuinely exhausted:
   record the plateau, bank the corpus, and redirect effort to
   a new surface. That is a result, not a failure.

### When to stop a campaign

Stop or redirect when any of these holds:

- New coverage per hour has been negligible across a full
  plateau playbook pass.
- All unique crashes are triaged, minimised, and filed, and no
  new unique crash has appeared in a long window.
- The target version is superseded; continued results would not
  apply to code anyone ships.
- Compute is needed for a higher-value surface and this corpus
  is banked for later resumption.

Never stop on a calendar promise alone ("we fuzzed it for a
week") without the metrics above recorded.

## Target chapters

Different target families share the engine mechanics and differ
in harnesses, seeds, oracles, and traps. Four recurring chapters:

### Parsers and file formats

| Aspect | Guidance |
|---|---|
| Harness | Feed the buffer API directly; avoid the file-opening front end unless that is the target |
| Seeds | Minimal valid file per feature; one file per chunk/record type |
| Dictionary | All tags, chunk names, and field constants from the spec |
| Classic bugs | Length-field arithmetic, unchecked offsets, recursive nesting, signed/unsigned confusion |
| Oracle notes | ASan plus UBSan; add round-trip differential checks where an encoder exists |
| Traps | Built-in decompression or checksum layers hiding the real parser behind a gate |

Checklist for a new format target:

- [ ] Header and magic handling identified.
- [ ] Every length-bearing field listed.
- [ ] Nested container behaviour understood (formats inside formats).
- [ ] Maximum nesting and total size limits known.
- [ ] Encoder available for seed generation and round-trip oracles.

### Media codecs (audio, video, image)

| Aspect | Guidance |
|---|---|
| Harness | Decode one frame or one stream segment per input where the API allows; full-file decode is slower |
| Seeds | Tiny valid streams per codec, profile, and container variant |
| Dictionary | Start codes, sync words, codec configuration constants |
| Classic bugs | Integer overflow in dimension arithmetic, OOB in prediction and filtering, uninitialised output on error paths |
| Oracle notes | ASan essential; watch for silent visual corruption that no sanitizer sees — differential decode against a reference implementation helps |
| Traps | Hardware acceleration paths differ from software decode; fuzz the software path, note the difference |
| Performance | Codec fuzzing is CPU-heavy; per-input time limits must be generous enough for legitimate complex frames |

Dimension arithmetic deserves special attention: width times
height times bytes-per-pixel calculations overflow in exactly
the code that allocates frame buffers, so seeds and dictionary
entries should stress dimension fields at boundary values.

### Browsers and script engines

| Aspect | Guidance |
|---|---|
| Surface split | DOM and rendering, media, and the JavaScript engine are separate fuzzing programmes |
| Generation | Grammar and template generators (Domato-style for DOM, language fuzzers for JS) dominate because random bytes are not valid programs |
| Structure tools | Token and AST level mutation; type-aware generation for JIT bug hunting |
| Classic bugs | Type confusion in JIT tiers, UAF in DOM object lifecycles, sandbox escape chains starting from renderer bugs |
| Oracle notes | ASan builds of the engine; release-build confirmation matters because JIT behaviour differs by tier and flags |
| Traps | Enormous build times and resource needs; shallow harnesses test only the parser, never the optimiser |
| Programme shape | This is specialist, continuous, fleet-scale work; small efforts should target embedded JS engines and parsers instead |

For most teams the practical browser-adjacent targets are the
components they embed: the image, font, PDF, and media libraries
inside the browser, fuzzed as ordinary parser targets.

### Embedded and firmware targets

| Aspect | Guidance |
|---|---|
| Execution | Emulation or rehosting of the firmware image, or on-device harness where tooling exists |
| Harness | Peripheral and HAL interactions must be modelled or stubbed; unmodelled peripherals block execution |
| Seeds | Captured protocol frames and configuration blobs from a lab device, sanitised |
| Classic bugs | Stack overflows in protocol handlers, unchecked lengths in update-image parsing, unsafe C string handling |
| Oracle notes | Sanitizers may be unavailable; rely on crash detection, watchdogs, and emulation exceptions, and add checks manually where possible |
| Traps | Timing and interrupt behaviour rarely survive emulation faithfully; findings need on-device confirmation |
| Performance | Emulated execution is slow; narrow the harness to one handler or parser |

Firmware update image parsers are the highest-value embedded
target: they parse complex untrusted data, often before signature
verification completes or in code that also handles legacy
unsigned formats, and they run at high privilege.

## Worked walkthrough: AFL++ campaign

A complete, ordinary AFL++ campaign against a fictional but
representative target: a C library `libimgx` that parses a binary
image format, with a small command-line decoder tool.
All commands are shapes to adapt; verify flags with the local
`afl-fuzz -h` and the AFL++ documentation for your version.

### Step 1: Build with AFL++ instrumentation

```text
# AFL++ provides compiler wrappers; afl-cc selects modes.
export CC=afl-cc
export CXX=afl-c++

# Sanitizers are requested through AFL++'s documented env support
# or added to flags per the project's build instructions.
export CFLAGS="-O1 -g"
export CXXFLAGS="-O1 -g"

make clean
make -C libimgx
make -C tools imgx_decode
```

Notes:

- Build in a dedicated directory or copy of the tree; AFL++
  instrumented objects must not mix with the normal build.
- For CmpLog later, a second build is produced with the CmpLog
  instrumentation enabled per AFL++ documentation, kept in a
  separate directory.
- Confirm the instrumented binary runs: feed it a valid sample
  and check for a clean exit.

### Step 2: Write a fast target mode

The decoder reads a file path argument. Two execution modes:

| Mode | Invocation shape | Speed | Use |
|---|---|---|---|
| File argument | `./imgx_decode @@` where `@@` is replaced by the input file path | Slowest; process per input | Smoke tests, compatibility |
| Persistent mode | Harness loops with the AFL++ persistent-mode macros around the parse call | Fastest | Main campaign |

A persistent harness in outline:

```c
// Outline only: adapt to the AFL++ persistent-mode documentation.
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>

unsigned char *imgx_parse(const unsigned char *data, size_t len);

__AFL_FUZZ_INIT();

int main(void) {
    __AFL_INIT();
    unsigned char *buf = __AFL_FUZZ_TESTCASE_BUF;
    while (__AFL_LOOP(10000)) {
        int len = __AFL_FUZZ_TESTCASE_LEN;
        imgx_parse(buf, (size_t)len);
    }
    return 0;
}
```

The loop count bounds how many inputs one process handles before
restarting, which limits the damage from slow state leaks.
The exact macro names and shared-memory test-case mechanism are
defined by the installed AFL++ version's documentation and its
example harnesses; copy those, do not improvise them.

### Step 3: Prepare seeds and dictionary

```text
mkdir -p in out dict
# Minimal valid files, one per feature, all small:
cp seeds/*.imgx in/
# Reduce the seed set to a coverage-preserving minimum:
afl-cmin -i in -o in_min -- ./imgx_decode @@
```

Dictionary file `dict/imgx.dict`:

```text
magic_imgx="IMGX"
chunk_meta="META"
chunk_data="DATA"
ver_1="\x00\x01"
len_max="\xff\xff\xff\xff"
```

### Step 4: Launch instances

```text
# Main instance: performs deterministic stages and corpus curation.
afl-fuzz -i in_min -o out -M main -x dict/imgx.dict -- ./imgx_decode @@

# Secondary instances in other terminals or under a supervisor:
afl-fuzz -i in_min -o out -S worker1 -x dict/imgx.dict -- ./imgx_decode @@
afl-fuzz -i in_min -o out -S worker2 -x dict/imgx.dict -- ./imgx_decode @@
```

Instance discipline:

- Exactly one main (`-M`) instance per output directory; all
  others are secondaries (`-S`) with unique names.
- Secondaries skip deterministic stages and explore randomly,
  which is why the mix outperforms identical instances.
- Set per-instance memory (`-m`) and timeout (`-t`) limits to
  values agreed in the authorization record; `none` for memory
  is only appropriate inside a container or VM with its own cap.
- On multi-core hosts, bind instances thoughtfully and leave a
  core for the operating system and triage work.
- System tuning prompts from `afl-fuzz` at startup (core pattern,
  CPU governor) are real operational requirements on dedicated
  fuzzing hosts; follow the tool's own guidance there.

### Step 5: Monitor and interpret

```text
# Fleet summary across the output directory:
afl-whatsup out

# Coverage check for one interesting input:
afl-showmap -o showmap.txt -- ./imgx_decode seeds/example.imgx
```

Watch, in order: executions per second per instance, total
executions, paths found over time, and crashes saved.
A healthy first hour shows steady path growth.
A flat path count with high speed means a gate; a low speed
with growth means the harness needs performance work before
more instances will help.

### Step 6: Triage the results

```text
# Crashes land under each instance's crashes directory:
ls out/main/crashes/

# Replay one crash on the ASan build:
./imgx_decode_asan 'out/main/crashes/id:000000,sig:11,src:000123,time:4521,execs:30122,op:havoc,rep:8'

# Minimise it while preserving the crash:
afl-tmin -i 'out/main/crashes/id:000000,sig:11,src:000123,time:4521,execs:30122,op:havoc,rep:8' -o minimised.imgx -- ./imgx_decode @@
```

Deduplicate by the sanitizer report's top frames, replay each
unique crash three times, and only then write findings.
Add each confirmed reproducer to the regression corpus.

## Worked walkthrough: libFuzzer campaign

The same `libimgx` library, this time with an in-process
libFuzzer target — the shape used by most OSS-Fuzz projects.

### Step 1: Write the fuzz target

```c
#include <stdint.h>
#include <stddef.h>

unsigned char *imgx_parse(const unsigned char *data, size_t len);

int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
    if (size < 8) return 0;  // Too small to contain a header.
    imgx_parse(data, size);
    return 0;
}
```

Contract points:

- The function must return 0; the return value is otherwise
  ignored by the engine.
- It must be deterministic and must not call `exit()` on bad
  input; crashing is the sanitizer's job, not the harness's.
- Expensive global setup belongs in a constructor or a lazily
  initialised static, not in the per-input path.
- Keep inputs bounded: libFuzzer's `-max_len` controls the
  largest input generated; set it near the format's real limits.

### Step 2: Build

```text
# Clang links the libFuzzer engine and ASan together:
clang -O1 -g -fsanitize=fuzzer,address,undefined \
    fuzz_imgx.c -o fuzz_imgx -limgx

# Verify: run the target on one valid seed.
./fuzz_imgx seeds/example.imgx
```

A clean run on a single file executes that input and exits
without findings. A sanitizer report here means the seed itself
triggers a bug or the harness is wrong; resolve that before
any campaign.

### Step 3: First run

```text
mkdir -p corpus_new corpus_seeds
cp seeds/*.imgx corpus_seeds/

./fuzz_imgx corpus_new corpus_seeds \
    -dict=dict/imgx.dict \
    -max_len=65536 \
    -rss_limit_mb=2048 \
    -timeout=25 \
    -max_total_time=3600 \
    -print_final_stats=1
```

Flag meanings, all standard libFuzzer options:

| Flag | Meaning |
|---|---|
| First directory arguments | Corpora; new findings are written to the first directory |
| `-dict=FILE` | Load the token dictionary |
| `-max_len=N` | Maximum generated input length in bytes |
| `-rss_limit_mb=N` | Kill and save the input if memory use exceeds the limit |
| `-timeout=N` | Per-input time limit in seconds; exceeding inputs are saved as timeouts |
| `-max_total_time=N` | Stop after N seconds of fuzzing |
| `-print_final_stats=1` | Print summary statistics at exit |
| `-jobs=N` / `-workers=N` | Run parallel jobs / worker processes |
| `-fork=N` | Fork-mode fuzzing, more tolerant of crashes in stateful targets |
| `-runs=N` | Run exactly N inputs and exit (smoke tests, CI) |
| `-merge=1` | Merge mode instead of fuzzing (corpus minimisation) |
| `-minimize_crash=1` | Crash-minimisation mode for a single input |
| `-use_value_profile=1` | Use comparison data as extra feedback |
| `-artifact_prefix=DIR/` | Directory prefix for saved crash artifacts |

### Step 4: Smoke-test in CI shape

```text
# Bounded, deterministic CI-style run over the regression corpus:
./fuzz_imgx corpus_regression -runs=10000 -max_total_time=120
```

CI runs are regression nets, not discovery campaigns.
Keep them short, keep the corpus minimised, and fail the build
on any sanitizer report.

### Step 5: Minimise and merge

```text
# Minimise a crash artifact:
./fuzz_imgx -minimize_crash=1 -runs=100000 crash-da39a3ee5e6b4b0d3255bfef95601890afd80709

# Merge a campaign corpus back into the curated corpus:
./fuzz_imgx -merge=1 corpus_curated corpus_new
```

Merge keeps only inputs that add coverage or features.
Run it whenever a campaign ends, then commit the curated corpus
with the harness and dictionary.

### Step 6: Add a custom mutator when structure demands it

If profiling shows most mutants die at the format's checksum:

```c
#include <stdint.h>
#include <stddef.h>
#include <string.h>

// libFuzzer's built-in mutator, declared so the custom mutator
// can delegate the generic byte-level work to it.
size_t LLVMFuzzerMutate(uint8_t *data, size_t size, size_t max_size);

// Custom mutator for the IMGX container. libFuzzer calls this
// instead of its built-in mutator when the symbol is present in
// the target. It delegates to LLVMFuzzerMutate first, then
// repairs the fields random mutation almost always destroys --
// the 4-byte magic, and usually the version -- so mutants reach
// the chunk parser instead of dying at the header check.
size_t LLVMFuzzerCustomMutator(uint8_t *data, size_t size,
                               size_t max_size, unsigned int seed) {
    size = LLVMFuzzerMutate(data, size, max_size);

    // xorshift32 on the caller's seed: every extra choice below
    // is a function of the seed, so a failing mutant replays.
    uint32_t rng = seed ? seed : 0x9e3779b9u;
    rng ^= rng << 13;
    rng ^= rng >> 17;
    rng ^= rng << 5;

    if (size >= 8) {
        memcpy(data, "IMGX", 4);              // restore the magic
        if ((rng & 1u) && size > 8) {         // half the time, also
            data[4] = 0x00;                   // pin the version
            data[5] = 0x01;                   // field to v1
        }
    }
    return size;
}
```

Implementation obligations:

- Use the provided `seed` for any randomness so runs replay.
- Never write more than `max_size` bytes; return the new size.
- After mutating, repair the checksum and length fields so the
  mutant reaches the parser body.
- Delegate to the engine's default mutation
  (`LLVMFuzzerMutate`) for part of the work where possible, so
  the custom logic supplements rather than replaces exploration.

### Step 7: Read a run honestly

A libFuzzer status line reports, among other fields, the number
of executions, corpus size, and coverage/feature counts.
Interpretation mirrors the plateau playbook above:

- Coverage and features rising: keep running.
- Features flat while executions climb: a gate; check dictionary
  and value profile before adding hours.
- Frequent `oom-` or `timeout-` artifacts: fix limits or target
  performance first; those artifacts crowd out memory-error
  findings and are triaged separately.

## Advanced harness patterns

Patterns that recur across engines and targets:

| Pattern | Problem it solves | Caution |
|---|---|---|
| Two-stage harness (validate, then deep-parse) | Separates entry-surface and deep-surface campaigns | Do not silently skip the validation code if it is in scope |
| Encoder-in-harness (round trip) | Generates structurally valid inputs from mutated field data | Encoder bugs become harness bugs; test the harness itself |
| Differential harness (two parsers, compare) | Finds logic and spec-interpretation bugs without crashes | Disagreement is a lead, not automatically a security bug |
| API-sequence harness | Drives library calls in input-defined order | State cleanup between inputs is the hard part |
| Decompression-in-harness | Fuzzes the layer behind a compressed container | Record that the compressed front end is out of this campaign's scope |
| Split corpus per sub-format | Stops one easy sub-format dominating the queue | More campaigns to manage and monitor |

Harness quality tests to run before any long campaign:

1. Seed sweep: every seed runs cleanly on the sanitizer build.
2. Known-bug test: an intentionally introduced or historical bug
   in a scratch build is found quickly. If the harness cannot
   find a planted bug, it will not find real ones.
3. Depth probe: coverage from the corpus reaches the functions
   named in the target definition, verified by a coverage report.
4. Determinism test: the same input run ten times produces the
   same result ten times.
5. Leak test: state and memory return to baseline across many
   loop iterations in persistent mode.

## Triage at scale

When campaigns run continuously, triage becomes a pipeline,
not an event. The pipeline stages are the same as Phase 8,
hardened for volume:

| Stage | Automation that helps | Human judgement still required |
|---|---|---|
| Collection | Central crash storage per target and build | None |
| Deduplication | Stack-trace and sanitizer-signature hashing | Merging distinct bugs with similar stacks |
| Reproduction | Automated replay on the pinned build | Investigating flaky reproducers |
| Minimisation | `afl-tmin`, `-minimize_crash=1`, program minimisers | Checking the minimised input still shows the real bug |
| Root cause | Symbolised traces, bisection for regressions | Naming the actual faulty logic |
| Severity | Reachability and bug-class heuristics | Honest impact assessment |
| Regression | Auto-adding reproducers to corpora | Verifying the fix addresses the root cause |

Flaky crashes deserve explicit handling:

- Replay at least ten times before labelling a crash flaky.
- Record the reproduction rate in the finding.
- Suspect harness state leaks, thread races, and uninitialised
  memory first, in that order.
- A flaky sanitizer report is still evidence; file it as such
  rather than discarding it or overstating it.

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


## Sources & references

Primary tool and project documentation for the engines, sanitizers, and
continuous-fuzzing systems named in this skill; consult the current version
of each, as flags and harness contracts change between releases.

Verified entry points for the primary sources named above
(added so every load-bearing claim can be traced to its publisher):

- LLVM — libFuzzer: a library for coverage-guided fuzz testing. Harness contract, flags, corpus, and dictionary handling. https://llvm.org/docs/LibFuzzer.html
- AFLplusplus — American Fuzzy Lop plus plus. Coverage-guided engine, modes, and instrumentation options. https://github.com/AFLplusplus/AFLplusplus
- Google — OSS-Fuzz documentation. Continuous fuzzing integration and sanitizer builds. https://google.github.io/oss-fuzz/
- Google — ClusterFuzzLite documentation. CI-shaped fuzzing for pull requests and batches. https://google.github.io/clusterfuzzlite/
- Google — ClusterFuzz: libFuzzer and AFL. Job setup, corpus pruning, and dictionary use at scale. https://google.github.io/clusterfuzz/setting-up-fuzzing/libfuzzer-and-afl/
- LLVM — AddressSanitizer documentation. Memory-error detection and report format. https://clang.llvm.org/docs/AddressSanitizer.html
- LLVM — UndefinedBehaviorSanitizer documentation. UB checks and recover/no-recover modes. https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html
- Google — Honggfuzz. Feedback-driven fuzzer and hardware-feedback modes. https://github.com/google/honggfuzz
- Rust Fuzz Book — cargo-fuzz. libFuzzer-backed Rust harness workflow. https://rust-fuzz.github.io/book/cargo-fuzz.html
- Go — Fuzzing (go.dev documentation). Native go test fuzzing, seed corpus, and minimization. https://go.dev/doc/security/fuzz/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-fuzzing - a working mutation fuzzer.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_fuzzing.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py fuzzing --help
```

Sinopsis: `usage: offensive_fuzzing [-h] [--corpus CORPUS] [--iterations ITERATIONS] [--mode {stdin,argv,argv-file}] [--extra [EXTRA ...]] [--seed SEED] [--timeout TIMEOUT] [--out OUT] [--max-crashes MAX_CRASHES] [--evidence EVIDENCE] binary`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py fuzzing /bin/ls
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py fuzzing --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--corpus CORPUS` | — |
| `--iterations ITERATIONS` | — |
| `--mode {stdin,argv,argv-file}` | — |
| `--seed SEED` | — |
| `--timeout TIMEOUT` | — |
| `--out OUT` | — |
| `--max-crashes MAX_CRASHES` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
