---
name: fuzzing-harness-engineering
description: Design and maintain fuzzing harnesses, seed corpora, and crash triage pipelines that make coverage-guided fuzzing fast, deterministic, and actionable.
---

# Fuzzing Harness Engineering

Build the harness, corpus, and triage pipeline that decide whether a fuzzing campaign finds deep bugs or just burns CPU on the entry screen.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

The fuzzer is the engine; the harness is the vehicle.
A harness is the small program that hands fuzzer bytes to target code.
It decides which code is reachable, how fast, and under what state.
Most failed campaigns are harness failures, not engine failures.
A shallow harness fuzzes argument parsing and nothing else.
A slow harness wastes a million executions on setup work.
A stateful harness produces crashes nobody can reproduce.
Harness engineering is the discipline of fixing all three.

This skill covers the full support system around the engine:

- Harness design: entry shape, lifecycle, state, and isolation.
- Corpus management: seeds, minimization, growth, and hygiene.
- Dictionaries and mutators: teaching the engine the format.
- Performance work: measuring and removing per-input overhead.
- Triage pipelines: dedup, replay, minimize, classify, and route.
- Regression practice: turning every fixed bug into a permanent test.
- Campaign operations: layout, naming, metrics, and handover.

The principles are engine-neutral.
They apply to libFuzzer, AFL++, and honggfuzz targets alike.
They scale from a single parser to a fleet of fuzz targets.

Design goals, in priority order:

1. Reachability - the harness must reach the risky code.
2. Determinism - the same input must do the same thing every time.
3. Speed - per-input overhead must be as close to zero as possible.
4. Isolation - one input must not poison the next.
5. Observability - failures must be attributable and reproducible.
6. Maintainability - the harness must survive refactors of the target.

> **The principle:** A harness that violates the first three goals is not finished. A pipeline that loses reproducers is worse than no pipeline. Treat both as engineering products with owners and tests.

## When to use

Use this skill when any of the following are true:

- A fuzzing campaign plateaus at shallow coverage.
- Executions per second are far below what the hardware allows.
- Crashes reproduce in the campaign but not in isolation.
- Different runs produce different results for the same input.
- The corpus has grown huge, slow, and mostly redundant.
- Triage is a manual pile of undeduplicated crash files.
- A new parser, codec, or protocol handler needs its first harness.
- An existing harness breaks every time the target is refactored.
- Fuzzing is moving from a laptop experiment into CI or a fleet.
- Maintainers complain that reported reproducers do not work for them.

Signs you need harness work, not more compute:

| Symptom | Likely harness cause |
|---|---|
| Coverage flat within minutes | Entry point too shallow or gates unpassed |
| Very low executions per second | Setup, I/O, or logging inside the hot loop |
| Many crashes, one stack trace | No deduplication stage in the pipeline |
| Crashes that will not replay | Leaked state, randomness, or time dependence |
| Corpus in the gigabytes | No minimization or retention policy |
| Harness crashes, target fine | Harness mishandles lengths or null cases |
| Results differ across machines | Environment, locale, or path dependence |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record the target, scope, and permission BEFORE any active step. Harness work involves running untrusted-input code at scale. That running happens only inside the authorized environment.

Record, at minimum:

| Field | What to write |
|---|---|
| Target | Codebase, component, version, and commit under test |
| Owner | Team or person who owns the target and the harness |
| Permission | Who authorized the fuzzing work and its form |
| Scope in | Components, harnesses, machines, and time window |
| Scope out | Data, services, and components excluded |
| Environment | Local, lab, CI, or isolated cluster; never production |
| Data rules | Synthetic seeds only; no real user data or captures |
| Resource limits | CPU, memory, disk, and campaign duration ceilings |
| Artifact handling | Where corpora and crashes are stored and who may see them |
| Disclosure path | Where confirmed findings are filed |

Hard boundaries:

- Build and run harnesses only against in-scope code.
- Never attach a harness to a live production service.
- Never seed a corpus with real customer files or traffic captures.
- Strip and sanitize any real-world sample before it becomes a seed.
- Keep crash artifacts private; minimized reproducers can be exploits.
- Run long campaigns only on machines approved for that load.
- If a harness reaches an out-of-scope dependency, stop and record it.
- Respect embargo and disclosure terms attached to the authorization.
- Ambiguity in scope means pause and clarify, not proceed and hope.

Harness-specific safety notes:

- A harness runs attacker-shaped input; sandbox it like hostile code.
- Set memory and time limits before the first long run, not after.
- Isolate campaign storage so a runaway corpus cannot fill shared disks.

## Workflow

```mermaid
flowchart TD
    A["1 · Map the target surface"] --> B["2 · Design the harness contract"] --> C["3 · Implement the minimal harness"] --> D["4 · Prove determinism"] --> E["5 · Build and curate the corpus"] --> F["6 · Add dictionaries and mutators"] --> G["7 · Measure and optimize performance"] --> H["8 · Build the triage pipeline"] --> I["9 · Wire in regression and CI"] --> J["10 · Operate and hand over"]
```

### Phase 1 - Map the target surface

1. Identify the exact function or API the harness will drive.
2. Trace what a real caller does before and after that call.
3. Note required initialization, global state, and teardown.
4. List format constraints: headers, lengths, checksums, ordering.
5. Decide the input model: raw bytes, file, stream, or message sequence.
6. Record the scope and authorization before writing code.

### Phase 2 - Design the harness contract

7. Choose the engine entry signature the harness will implement.
8. Decide what happens once at startup versus per input.
9. Decide how state resets between inputs, explicitly.
10. Decide size limits and early-rejection rules.
11. Decide which dependencies are stubbed, faked, or excluded.
12. Write the contract down as comments at the top of the harness.

### Phase 3 - Implement the minimal harness

13. Implement the smallest version that reaches the target call.
14. Pass bytes in memory; avoid temporary files in the hot path.
15. Guard the target call with a cheap maximum-size check.
16. Handle empty and one-byte inputs without harness errors.
17. Return normally on invalid input; never exit inside the harness.
18. Keep logging out of the per-input path entirely.
19. Compile it against the target and run one valid seed by hand.

### Phase 4 - Prove determinism

20. Run the same seed many times and compare behaviour.
21. Remove or freeze clocks, randomness, and environment lookups.
22. Fix leaked state: caches, globals, singletons, temp files.
23. Sort or pin anything that iterates unordered containers.
24. Pin locale, timezone, and working directory in the runner.
25. Re-test until repeated runs are boringly identical.

### Phase 5 - Build and curate the corpus

26. Gather small valid inputs covering each known feature.
27. Add boundary inputs: empty, truncated, oversized, deeply nested.
28. Remove duplicates and near-duplicates.
29. Minimize the corpus while preserving its coverage.
30. Measure corpus coverage and record the baseline.
31. Store the corpus in version control with the harness.

### Phase 6 - Add dictionaries and mutators

32. Draft a dictionary from the format specification.
33. Mine constants and string literals from the target source.
34. Add boundary integers and common error values.
35. Identify gates the dictionary cannot pass: checksums, compression.
36. For those gates, design a custom mutator or harness-side repair.
37. Test that dictionary inputs measurably raise coverage.

### Phase 7 - Measure and optimize performance

38. Measure executions per second on a fixed short run.
39. Profile the harness to find where per-input time goes.
40. Move one-time setup out of the per-input path.
41. Remove file I/O, allocations, and logging from the hot loop.
42. Shrink oversized seeds; input size is execution time.
43. Re-measure after each change and record the numbers.
44. Stop optimizing when the target code dominates the profile.

### Phase 8 - Build the triage pipeline

45. Define the artifact layout: incoming, unique, minimized, filed.
46. Automate crash collection with build and commit metadata.
47. Deduplicate by sanitizer signature and stack trace.
48. Replay every unique crash on a clean build, repeatedly.
49. Minimize confirmed reproducers automatically.
50. Classify each finding by bug class and affected component.
51. Route findings to owners with reproducer and trace attached.
52. Track time from discovery to confirmed, filed, and fixed.

### Phase 9 - Wire in regression and CI

53. Add every fixed bug's reproducer to the regression corpus.
54. Run the regression corpus on relevant changes in CI.
55. Add a short smoke fuzz job with a strict time budget.
56. Schedule longer campaigns outside CI on dedicated capacity.
57. Fail the build on sanitizer findings from corpus replay.
58. Document how to run everything in the harness README section.

### Phase 10 - Operate and hand over

59. Monitor coverage growth, execution rate, and unique crashes.
60. Re-minimize the working corpus on a regular schedule.
61. Retire seeds that no longer add coverage.
62. Review harness quality whenever the target API changes.
63. Record campaign statistics and decisions in the run log.
64. Hand over artifacts, metrics, and open findings to the owner.

## Techniques

### Harness shapes

| Shape | Description | Best for |
|---|---|---|
| Single-function | Bytes go straight into one API call | Parsers, decoders, decompressors |
| File-based | Bytes written to a file, tool invoked | CLI tools that only read files |
| Stdin-based | Bytes piped to a process | Legacy tools without a library API |
| Stateful sequence | Input split into ordered steps | Protocols, session handlers |
| Differential | Same bytes fed to two implementations | Format and codec mismatches |
| Round-trip | Parse, serialize, re-parse, compare | Serializers and codecs |
| Persistent | Process stays alive across inputs | Speed-critical campaigns |
| Forkserver | Child forked per input from a ready parent | Isolation with good speed |

### Lifecycle design

| Stage | Do once or per input | Notes |
|---|---|---|
| Load configuration | Once | Parsing config per input wastes most of the budget |
| Build lookup tables | Once | Freeze them; mutation of shared tables breaks isolation |
| Open read-only resources | Once | Only if inputs cannot corrupt them |
| Allocate scratch buffers | Once, reuse | Grow-only reuse beats repeated allocation |
| Parse the input | Per input | This is the work being tested; keep it whole |
| Reset parser state | Per input | The most commonly forgotten step |
| Free per-input objects | Per input | Leaks look like memory bugs in the target |
| Flush logs and metrics | Neither, ideally | Aggregate outside the hot loop |

### State reset strategies

| Strategy | Isolation quality | Speed cost |
|---|---|---|
| Fresh process per input | Highest | Highest |
| Fork per input | High | Moderate |
| Explicit state reset function | Good if complete | Low |
| Recreate the parser object | Good | Low to moderate |
| Snapshot and restore memory | High | Setup complexity |
| No reset, stateless target only | Fine when truly stateless | None |

### Corpus management

| Practice | Purpose | Cadence |
|---|---|---|
| Seed curation | Start deep, not at the entry gate | At harness creation |
| Coverage measurement | Prove seeds reach distinct code | Before first campaign |
| Corpus minimization | Keep only coverage-adding inputs | Before campaigns, then regularly |
| Deduplication | Remove identical and equivalent files | On every import |
| Growth review | Understand why new inputs were kept | Weekly on long campaigns |
| Retention policy | Cap size and age of working corpora | Defined before scaling |
| Regression split | Separate fixed-bug inputs from seeds | At every filed fix |
| Cross-pollination | Share corpora between related targets | When targets share a format |

### Seed selection criteria

| Criterion | Good seed | Bad seed |
|---|---|---|
| Size | Small, ideally under a few kilobytes | Multi-megabyte real-world file |
| Validity | Mostly valid, exercises real features | Random bytes that die at the header |
| Coverage | Adds paths no other seed reaches | Duplicates an existing seed's paths |
| Variety | One of several covering distinct features | Twenty near-identical samples |
| Provenance | Synthetic or sanitized, documented | Untraceable file of unknown origin |
| Freshness | Matches the current format version | Written for an obsolete format revision |

### Dictionary and mutator techniques

| Technique | What it does | When to use it |
|---|---|---|
| Token dictionary | Supplies magic values and keywords | Formats with headers and tags |
| Integer dictionary | Supplies boundary sizes and counts | Length- and offset-heavy formats |
| Source-mined constants | Extracts literals from the code | Closed specs, open code |
| Comparison tracing | Learns gate values at runtime | Strict equality checks |
| Checksum repair | Recomputes checksums post-mutation | Checksummed containers |
| Decompress-mutate-recompress | Mutates the inner payload | Compressed or packed formats |
| Grammar mutator | Edits a parsed tree, re-serializes | JSON, XML, and similar formats |
| Splice-friendly layout | Keeps records self-delimiting | Chunked and record-based formats |

### Performance techniques

| Bottleneck | Fix |
|---|---|
| Process startup per input | Persistent mode or in-process harness |
| File I/O per input | In-memory input delivery |
| Repeated initialization | Hoist setup above the input loop |
| Logging per input | Remove, sample, or aggregate logging |
| Oversized inputs | Early size gate plus smaller seeds |
| Expensive teardown | Pool or arena-allocate per-input objects |
| Debug build overhead | Profile-guided build settings for fuzz builds |
| Sanitizer overhead | Accept it; measure with it on, always |

### Triage pipeline stages

| Stage | Input | Output |
|---|---|---|
| Collect | Raw campaign output | Timestamped crash artifacts with metadata |
| Group | Crash files | Buckets by signature and stack hash |
| Replay | One crash per bucket | Confirmed or rejected reproducer |
| Minimize | Confirmed reproducer | Smallest input still triggering the fault |
| Classify | Minimized reproducer and trace | Bug class, component, severity estimate |
| Root-cause | Classified finding | Function, line, and faulty assumption |
| File | Root-caused finding | Issue with reproducer and trace attached |
| Regress | Fixed finding | New regression corpus entry |

### Deduplication keys

| Key | Precision | Notes |
|---|---|---|
| Crash file hash | Exact duplicates only | First pass, nearly free |
| Sanitizer error type | Coarse | Groups overflows separately from UAF |
| Top stack frame | Moderate | Good default bucket key |
| Top three frames | Better | Resists inlining noise |
| Full normalized trace | High | Brittle across build changes |
| Faulting address pattern | Low | Use only as a secondary signal |

## Tooling

> [!TIP]
> Work from a terminal in an environment you control. Install tools from official project or distribution sources. Verify locations on your own system; no local path is assumed here.

Engines the harness must serve:

| Engine | Harness interface | Notes for harness authors |
|---|---|---|
| libFuzzer | Single entry function receiving bytes and size | Keep state reset explicit; process is long-lived |
| AFL++ | File, stdin, or persistent shared-memory mode | Persistent mode rewards careful lifecycle design |
| honggfuzz | File or persistent entry, engine-dependent | Check the installed version's expected interface |

Build and instrumentation:

- Clang or GCC with coverage and sanitizer support.
- AddressSanitizer for the primary fuzz build.
- UndefinedBehaviorSanitizer for a companion build.
- Source-based coverage tooling from the compiler toolchain.
- A debugger such as GDB or LLDB for root-cause stages, plus symbolizers.

Corpus and minimization tools:

| Tool class | Use |
|---|---|
| Corpus minimizer from the engine | Shrink corpora while keeping coverage |
| Crash minimizer from the engine | Shrink reproducers while keeping the fault |
| Coverage differ | Compare corpora and find coverage gaps |
| Hashing and dedup utilities | Exact-duplicate removal at import |
| Format validators | Check seeds are valid before campaigns |
| Hex and structure editors | Hand-craft seeds for tricky features |

Pipeline and operations tooling:

- Scripting language for pipeline glue, reporting, and metrics.
- A task runner or CI system for replay and regression jobs.
- Artifact storage with retention controls for crash corpora.
- An issue tracker integration for filing confirmed findings.
- Containers or VMs to isolate campaign and replay environments.

Example shapes, to adapt to your installed versions:

```text
# Replay one input through the harness binary
./fuzz_target path/to/input

# Run the harness over the whole regression corpus
./fuzz_target REGRESSION_CORPUS_DIR -runs=0

# Merge a corpus into a new, coverage-minimized corpus directory
# (libFuzzer form: the first directory after -merge=1 is the
# destination, the remaining directories are the sources)
./fuzz_target -merge=1 NEW_CORPUS_DIR CORPUS_DIR
```

Flags and interfaces differ between engines and releases.
Read the local help output before scripting against any of them.
A pipeline built on guessed flags fails silently and expensively.

## Evidence & reporting

Follow the chain: Evidence -> Finding -> Path.
The pipeline exists to protect that chain from loss and exaggeration.

Evidence the harness programme must preserve:

- Harness source, its version, and the target commit it tests.
- Build flags for every fuzz, replay, and coverage build.
- Seed corpus manifest with provenance for each seed group.
- Dictionary and custom mutator sources.
- Baseline coverage for the seed corpus before campaigning.
- Every unique crash with its sanitizer trace and metadata.
- Minimized reproducer paired with its original crash input.
- Replay logs showing reproduction count and environment.

From evidence to finding:

| Question | Evidence that answers it |
|---|---|
| Is it real? | Repeated replay on a clean, pinned build |
| Is it the target's fault? | Trace localizes outside harness code |
| Is it new? | Dedup key absent from filed findings |
| How bad is it? | Bug class, reachability, and input requirements |
| Can others verify it? | Minimized reproducer plus exact run instructions |
| Is it fixed? | Reproducer passes and corpus replay is clean |

Harness quality reporting:

Report harness health alongside campaign results.
A campaign report without harness metrics is incomplete.

| Metric | Why it matters |
|---|---|
| Executions per second | Detects harness slowdowns after refactors |
| Seed corpus coverage | Shows how deep the campaign starts |
| Coverage growth per day | Shows whether the search still learns |
| Unique crashes per period | Raw discovery signal, before triage |
| Confirmed-to-raw crash ratio | Measures pipeline and harness noise |
| Replay success rate | Measures determinism in practice |
| Mean time to triage | Measures pipeline usefulness to owners |

Finding report contents:

- Bug class and affected component in the first line.
- Target version, commit, and build configuration.
- Minimized reproducer attached, plus replay instructions.
- Full sanitizer trace from the reporting build.
- Harness name and version used to find it.
- Root-cause summary and the faulty assumption involved.
- Reachability and impact, stated separately and conservatively.
- Regression corpus entry added once the fix lands.

Reporting discipline:

- Never file an unreplayed crash as a confirmed finding.
- Never merge distinct root causes because traces look similar.
- Never split one root cause into many issues to inflate counts.
- Keep unminimized crash corpora access-controlled.
- Record harness bugs as harness bugs; do not hide them.
- Publish metrics with their measurement method, not bare numbers.

## Defence notes

Harness engineering is defensive infrastructure built with offensive tools.
Its output should be fewer bugs, faster fixes, and permanent tests.

For development teams:

- Own harnesses like production code: review, test, and version them.
- Write the harness when the parser is written, not after release.
- Keep harnesses in the same repository as the code they test.
- Run corpus replay in CI so refactors cannot silently break reach.
- Treat a drop in harness coverage as a defect, not a curiosity.
- Design new parsers for fuzzability: no hidden globals, clean reset.
- Accept fuzz targets from contributors and maintain them visibly.

For security teams:

- Fund triage capacity; an untriaged crash queue is unspent budget.
- Measure confirmed findings, not raw crash volume.
- Keep the regression corpus as the programme's institutional memory.
- Extend harnesses toward newly attacked surfaces first.
- Periodically re-fuzz old targets after dependency upgrades.

For defenders reading fuzzing results:

- A mature fuzzing programme lowers, but never zeroes, residual risk.
- Absence of crashes after short runs is weak evidence; say so.
- Coverage reports show where assurance exists and where it does not.
- Harness gaps are assurance gaps; track them as known limitations.
- Pair fuzzing with review, static analysis, and sandboxing in depth.

## Common mistakes

- Reaching only the argument parser and calling it fuzzing the target.
- Initializing the whole application inside the per-input path.
- Reading input from disk when the engine can deliver it in memory.
- Letting global state, caches, or singletons leak between inputs.
- Using clocks, randomness, or network calls inside the harness.
- Exiting or aborting in the harness on invalid input.
- Logging every input and blaming the target for being slow.
- Accepting unbounded input sizes and drowning in giant seeds.
- Seeding with huge real-world files full of redundant coverage.
- Seeding with real user data or unsanitized traffic captures.
- Never minimizing the corpus, until runs crawl and syncs fail.
- Writing a dictionary from imagination instead of the specification.
- Ignoring checksum and compression gates instead of engineering past them.
- Optimizing speed before proving determinism.
- Counting crash files instead of deduplicated root causes.
- Filing unreplayed, unminimized crashes on maintainers.
- Losing the link between a crash, its build, and its harness version.
- Letting the triage queue age until nobody trusts or reads it.
- Breaking the harness in a refactor and noticing months later.
- Treating the harness as a one-off script with no owner.
- Declaring a target "fuzzed" after one short, shallow campaign.

## Harness design patterns by target type

The harness shape follows the target's input model, not the engine.
Each target class below has a canonical pattern, a set of traps that
are specific to that class, and the adaptations that make the pattern
work at campaign scale. Choosing the wrong pattern is the most common
reason a campaign plateaus: a file-based harness on an in-memory API
wastes most of its budget on I/O, and a single-shot harness on a
stateful protocol never reaches the interesting states.

### File parsers (images, documents, archives, media)

The canonical shape is the single-function harness: the engine's
bytes become the parser's input buffer directly, with no file in
between. Most modern parsers expose a memory-based entry point even
when their public API is file-based — look for the "parse from
memory", "load from buffer", or stream-based overload before falling
back to writing a temporary file.

| Pattern element | Practice |
|---|---|
| Entry point | Prefer the buffer-based API over the file-based API |
| Size handling | Pass the engine's size through unchanged; never truncate silently |
| Format selection | If the parser auto-detects format, let it; if it needs a hint, take the first byte(s) as the selector |
| Multi-format targets | Dispatch on a selector byte to each sub-parser so one harness covers the family |
| Partial parses | Also exercise the streaming/incremental API when one exists; state machines there differ |
| Validation depth | Run the parser to the same depth a real consumer does, including materialising the result |
| Cleanup | Destroy the parsed object every iteration so leaks and use-after-free surface in the harness, not in production |

Traps specific to file parsers:

- Parsers that lazily decode (thumbnails, metadata-only modes) leave
  the deep decode paths unfuzzed. Force full decode in the harness.
- Parsers with a "fast path" for trusted input may skip the checks
  the fuzzer exists to test. Use the untrusted-input entry point.
- Archive parsers that extract to disk turn the harness into a
  filesystem test. Extract to an in-memory sink or a per-run temp
  directory with strict quotas.
- Image and media parsers often accept a maximum dimension or size
  policy from the caller. Set the policy a real deployment uses, not
  an unlimited one, or the campaign finds only resource exhaustion.

Selector-byte dispatch example, libFuzzer style:

```c
#include <stddef.h>
#include <stdint.h>
#include <string.h>

int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  if (size < 1) return 0;
  uint8_t selector = data[0];
  const uint8_t *payload = data + 1;
  size_t payload_size = size - 1;

  switch (selector % 3) {
    case 0: ParsePngFromMemory(payload, payload_size); break;
    case 1: ParseJpegFromMemory(payload, payload_size); break;
    case 2: ParseWebpFromMemory(payload, payload_size); break;
  }
  return 0;
}
```

The selector costs one byte of every input and buys coverage of the
whole format family in a single target. Keep the number of branches
small: each branch dilutes the corpus, so split into separate targets
once a family grows beyond a handful of formats.

### Network services and protocol handlers

Network code has two harnessable layers, and they need different
harnesses. The message layer (framing, parsing, dispatch) fuzzes
well as a pure function of bytes. The session layer (handshake,
authentication, state transitions) needs a stateful-sequence harness
that interprets the input as an ordered series of messages.

| Layer | Harness input model | What it finds |
|---|---|---|
| Framing / codec | One raw message per input | Length-field, framing, and decode bugs |
| Message dispatch | One message plus a fixed session state | Handler bugs reachable after setup |
| Full session | Input split into a message sequence | State-machine, ordering, and lifecycle bugs |
| Server socket path | Bytes delivered through a fake transport | Bugs in the real I/O and buffering glue |

Rules for protocol harnesses:

- Never open real sockets in the harness. Feed bytes through the
  transport abstraction, an in-memory pipe, or a fake connection
  object. Real sockets add latency, flakiness, and port collisions.
- Split the input into messages with a length prefix the harness
  controls, so the mutator can grow, shrink, and reorder messages:

```c
/* Input layout: repeated [2-byte big-endian length][message bytes].
 * The harness walks the records and feeds each one to the session
 * handler in order, exactly as if they arrived on a connection. */
while (size >= 2) {
  size_t msg_len = ((size_t)data[0] << 8) | data[1];
  data += 2; size -= 2;
  if (msg_len > size) msg_len = size;   /* truncated final message */
  SessionHandleMessage(session, data, msg_len);
  data += msg_len; size -= msg_len;
}
```

- Drive the session through its real setup first (handshake with a
  fixed, synthetic peer) so post-authentication handlers are
  reachable, and use a selector byte to choose which pre-state the
  session starts in: unauthenticated, authenticated, mid-renegotiation.
- Include connection teardown in the per-input path. Half of the
  session-layer bugs live in close, timeout, and error paths that a
  harness which only ever "receives messages" never executes.
- Cap the number of messages per input (for example 32). Unbounded
  sequences spend the budget re-walking the early states.

### APIs and library entry points

Library fuzzing is harness engineering in its purest form: there is
no file format, only a call sequence. The input must be translated
into a series of API calls with plausible arguments.

| Technique | Practice |
|---|---|
| Call-sequence encoding | Reserve input bytes to select which API call happens next (the "FuzzedDataProvider" pattern in libFuzzer) |
| Argument derivation | Consume integers, strings, and booleans from the byte stream in a fixed order so mutations map to argument changes |
| Object lifecycle | Create, use, and destroy objects within one input; never carry objects across inputs |
| Invariant checks | Assert documented invariants after each call (sizes, sortedness, reference counts) |
| Error-path coverage | Do not bail out on the first error return; real callers continue, and later calls on a degraded object are where bugs hide |
| Threading | Keep the harness single-threaded unless the API contract is explicitly concurrent |

libFuzzer ships `FuzzedDataProvider` (in `Fuzzer/FuzzedDataProvider.h`)
for exactly this: it consumes bytes from the end of the input for
choices and from the front for bulk data, offers bounded integers,
booleans, floats, strings, and byte vectors, and keeps the mapping
from mutation to behaviour stable. AFL++ and honggfuzz harnesses use
the same idea with a small hand-rolled cursor struct.

```cpp
#include <Fuzzer/FuzzedDataProvider.h>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  FuzzedDataProvider fdp(data, size);
  Cache *cache = CacheCreate(fdp.ConsumeIntegralInRange<size_t>(1, 64));

  while (fdp.remaining_bytes() > 0) {
    switch (fdp.ConsumeIntegralInRange<int>(0, 2)) {
      case 0: {  /* insert */
        auto key = fdp.ConsumeRandomLengthString(16);
        auto val = fdp.ConsumeBytes<uint8_t>(fdp.ConsumeIntegralInRange<size_t>(0, 64));
        CacheInsert(cache, key.data(), key.size(), val.data(), val.size());
        break;
      }
      case 1: {  /* lookup */
        auto key = fdp.ConsumeRandomLengthString(16);
        CacheLookup(cache, key.data(), key.size());
        break;
      }
      case 2: CacheEvictOldest(cache); break;
    }
  }
  CacheDestroy(cache);
  return 0;
}
```

### Embedded and firmware targets

Embedded code cannot usually run on the fuzzing host as-is: it
expects registers, interrupts, DMA, and peripherals. The harness
becomes a small hardware-abstraction shim.

| Need | Approach |
|---|---|
| Peripheral access | Stub or model the HAL: reads return fuzzer bytes, writes are discarded or logged |
| MMIO registers | Back register ranges with ordinary memory; seed status bits to plausible values |
| Interrupts | Deliver them deterministically (fixed points in the run) or not at all; never from a real timer |
| RTOS services | Run the target task on a host port of the RTOS, or stub queues/semaphores with direct calls |
| Flash / NVRAM | Back with a fixed-size in-memory buffer, re-initialised per input |
| Watchdogs and clocks | Freeze them; a watchdog reset mid-input destroys determinism |
| Cross-compiled code | Recompile the component for the host with the HAL shimmed (host-based fuzzing), or use emulation-based fuzzing where host compilation is impossible |

Host-based recompilation is strongly preferred when the component
can be isolated: it gives full sanitizer and coverage support and
runs at native speed. Emulation-based fuzzing (full-system or
user-mode emulation) reaches code that cannot be separated from its
hardware, at a large speed cost, and is a second resort. Either way,
the harness contract is unchanged: bytes in, deterministic run,
explicit state reset, no real time, no real hardware.

### Command-line tools and file-only targets

Some targets have no library API at all. The escalation ladder is:

1. Refactor or link the tool's core as a library and fuzz that.
2. Use the engine's file mode with the file on a RAM-backed
   filesystem (`/dev/shm` or equivalent) to cut I/O cost.
3. Use persistent mode (below) so process startup is paid once.
4. As a last resort, forkserver mode: the parent initialises once
   and forks per input, so each run still gets a clean process.

Whichever rung is used, fix the argument vector: fuzz the file
content, not the flags, unless flag parsing itself is the target.
A harness whose argv mutates spends its budget in the option parser.

## Persistent-mode and in-memory fuzzing

Process-per-input execution is the baseline and the bottleneck: for
a small parser, process startup, dynamic linking, and target
initialisation can cost more than the parse itself. Persistent mode
removes that cost by keeping one process alive across many inputs.

### How the engines do it

| Engine | Mechanism | Harness author's job |
|---|---|---|
| libFuzzer | The process is persistent by design: it calls the entry function in a loop in one process | Reset all state per call; tolerate thousands of calls in one process; leaks accumulate and are reported (LeakSanitizer runs at exit and periodically) |
| AFL++ | Persistent mode via `__AFL_LOOP(N)` around the target call, with input delivered through shared memory (`__AFL_FUZZ_TESTCASE_BUF` / length) | Mark the loop, read the shared-memory buffer instead of a file, reinitialise per iteration |
| AFL++ | Deferred forkserver: `__AFL_INIT()` placed after expensive one-time initialisation | Put initialisation before the marker so forked children inherit it |
| honggfuzz | Persistent mode feeds inputs to a long-lived process over its control channel | Same reset discipline as libFuzzer |

AFL++ persistent-mode skeleton:

```c
#include <unistd.h>
#include <string.h>

__AFL_FUZZ_INIT();

int main(void) {
  __AFL_INIT();                 /* forkserver starts after setup */
  unsigned char *buf = __AFL_FUZZ_TESTCASE_BUF;

  while (__AFL_LOOP(10000)) {     /* recycle process every N inputs */
    int len = __AFL_FUZZ_TESTCASE_LEN;
    if (len < 1) continue;
    ParseFromMemory(buf, len);  /* target call */
    ResetParserState();         /* explicit reset, every iteration */
  }
  return 0;
}
```

The loop count matters: recycling the process after a bounded number
of iterations (AFL++ documentation commonly uses values in the
thousands) bounds the damage from slow leaks and creeping state,
while keeping the amortised startup cost negligible. If the target
cannot be made leak-free, shorten the cycle rather than abandoning
persistent mode.

### In-memory input delivery

Persistent mode only pays off if the input also stays in memory:

| Delivery path | Relative cost | Notes |
|---|---|---|
| Shared-memory buffer (AFL++ persistent) | Lowest | Zero copies beyond the engine's own |
| Direct function argument (libFuzzer) | Lowest | The engine hands over its own buffer; never retain the pointer past the call |
| RAM-backed temp file (`/dev/shm`) | Low | For file-only APIs; one open/write/close per input |
| Regular file on disk | High | Acceptable only for forkserver baselines and triage replay |
| Standard input pipe | Moderate | Kernel copies plus short-read handling in the target |

Rules that keep persistent, in-memory fuzzing honest:

- Treat the input buffer as borrowed and read-only. Engines may
  reuse or move it between iterations.
- Any file the target demands must be created once and rewritten in
  place, or placed on a RAM filesystem; never create-and-delete per
  input on a real disk.
- Close the determinism gap persistent mode opens: a bug that needs
  500 prior inputs to manifest is a state-leak bug in the harness
  until proven otherwise. Replay every persistent-mode crash with a
  fresh process (`-runs=1` style single execution) before filing.
- Watch resident memory across a run. Steady growth means the reset
  is incomplete even when behaviour looks deterministic.

## Snapshot fuzzing

Snapshot fuzzing generalises the forkserver idea: instead of
restarting or resetting by hand, the system records the target's
full state (memory, and in whole-system setups CPU and device state)
at the point just before input delivery, runs one input, then
restores the snapshot. Reset correctness stops depending on the
harness author remembering every global, because the restore is
mechanical.

| Approach | Snapshot granularity | Typical use |
|---|---|---|
| Forkserver | Process state at fork point | The classic snapshot: copy-on-write makes restore nearly free |
| User-mode snapshot engines (e.g. Nyx, SnapFuzz-class designs) | Process memory and file state at a defined point | Fast reset of targets with heavy or hard-to-undo initialisation |
| Whole-system / hypervisor snapshot fuzzing (e.g. Nyx-Net, kAFL-class designs) | Full VM state | Kernel, hypervisor, firmware, and driver targets that cannot run as a host process |
| In-process checkpoint/restore | Selected heaps and globals | Research setups and targets with a well-understood state footprint |

When snapshot fuzzing is worth its complexity:

- Initialisation is expensive and cannot be hoisted or stubbed
  (large model loading, JIT warm-up, database schema setup).
- The target's state is too entangled for a trustworthy manual
  reset (legacy code, third-party binaries, whole kernels).
- The target is a binary with no source, where coverage and reset
  must come from emulation or virtualisation instead.
- Inputs arrive through a stateful channel (network service) and the
  snapshot is taken after the handshake, so every input starts from
  the same authenticated session state.

Costs and limits to state honestly:

- Snapshot/restore machinery is itself a system to build, pin, and
  debug; for a simple parser it is pure overhead.
- Restore is not automatically complete: state outside the snapshot
  (files written to real disk, external services, kernel state in
  user-mode setups) still leaks between inputs.
- Throughput depends on how much memory each input dirties;
  copy-on-write helps until the target touches most of its working
  set per input.
- Crashes still need a non-snapshot replay path for triage, or the
  pipeline inherits the whole snapshot stack as a dependency.

The decision rule: exhaust manual reset and forkserver first.
Snapshot fuzzing earns its place when reset correctness, not raw
speed, is the thing blocking the campaign.

## Structure-aware harnesses

Byte-level mutation is weak against formats with structure: a random
byte flip in a protobuf, JSON document, SQL query, or media container
usually produces an input the parser rejects at the first field.
Structure-aware fuzzing mutates the parsed structure instead, then
re-serialises, so almost every generated input is well-formed enough
to reach deep code.

### The protobuf-mutator pattern

Google's libprotobuf-mutator is the reference implementation of this
class. The workflow it establishes:

1. Define the input format as a protocol-buffer message that mirrors
   the structure the target consumes (or the target's own schema,
   when the target itself speaks protobuf).
2. The mutator parses the fuzzer's bytes as that message. Bytes that
   do not parse are treated as a near-empty message, so the campaign
   still starts from nothing.
3. Mutations operate on fields: scalars are perturbed, strings and
   bytes get dictionary-style edits, repeated fields gain, lose, and
   swap elements, and sub-messages are crossed over between inputs.
4. The harness receives the re-serialised message (or the decoded
   structure directly) and passes it to the target.
5. A post-processor hook lets the harness fix up anything mutation
   cannot keep consistent — checksums, length fields, cross-field
   invariants — after each mutation.

With libFuzzer, this is wired in by defining a custom mutator
(`LLVMFuzzerCustomMutator`) that delegates to the protobuf mutator,
and a test-one-input function that parses the mutated bytes into the
message type before calling the target. The corpus then stores
serialised messages, which stay human-inspectable with the schema.

```cpp
#include "libprotobuf-mutator/mutator.h"

// Message type generated from the target's .proto definition.
#include "target_format.pb.h"

DEFINE_PROTO_FUZZER(const target::Input &input) {
  // `input` arrives parsed and structurally valid; translate it
  // into target calls here. (Macro provided by libprotobuf-mutator;
  // it registers both the mutator and the libFuzzer entry point.)
  RunTargetWithStructuredInput(input);
}
```

### Choosing the level of structure awareness

| Level | Technique | Cost | Payoff |
|---|---|---|---|
| 0 | Raw bytes plus dictionary | None | Fine for simple, forgiving formats |
| 1 | Harness-side repair (checksums, lengths) | Small | Passes container gates |
| 2 | Grammar/tree mutator for text formats (JSON, XML, SQL) | Moderate | Deep coverage of recursive parsers |
| 3 | Schema-driven mutation (protobuf-mutator class) | Schema must be written and maintained | Near-total structural validity |
| 4 | Generator-based harness (input bytes drive a builder API) | Highest | Semantic validity: inputs are meaningful, not just well-formed |

Level 4 deserves a note: instead of mutating a serialisation, the
harness interprets fuzzer bytes as instructions to a builder that
constructs valid objects through the target's own API (the approach
used by many JavaScript-engine and database harnesses). It produces
the deepest inputs and the most harness code; reserve it for targets
whose interesting behaviour only exists far past parsing.

Structure-aware pitfalls:

- A schema that is stricter than the real format blinds the fuzzer
  to everything the schema forbids — including the malformed-input
  handling that may be the buggiest code. Keep a raw-bytes harness
  alongside the structured one.
- Re-serialisation can normalise away the exact byte patterns that
  trigger parser bugs (duplicate keys, odd whitespace, integer
  overflow spellings). Text-format targets often belong at level 2,
  not level 3.
- The mutator becomes a dependency of the campaign: pin its version,
  and keep the `.proto` schema in version control with the harness.
- Structured corpora minimise differently; use the engine's
  minimiser with the custom mutator active, or minimisation will
  "simplify" inputs into ones the mutator would never produce.

## State leakage and nondeterminism pitfalls

A crash that will not replay is almost never the engine's fault.
It is state — leaked between inputs inside the process, or read from
an environment the harness does not control. The tables below are a
field guide: symptom first, then the usual cause and the fix.

### State leakage between inputs

| Leak source | How it manifests | Fix |
|---|---|---|
| Global and static variables | Behaviour depends on how many inputs ran before | Reset them in the harness, or recreate the owning object per input |
| Singletons and lazy initialisation | First input takes a different path from the rest | Force initialisation once at startup, before the first input |
| Caches and memoisation tables | Later inputs hit cached results from earlier ones | Clear caches per input, or size them to one input's working set |
| Memory allocators | Freed chunks reused with stale contents; heap layout drifts | This is partly the point (it surfaces UAF), but reset custom arenas/pools per input |
| Open file descriptors and temp files | "Too many open files" hours into a run; inputs read a previous input's file | Close per input; use one reused temp path or a RAM filesystem |
| Error and errno-style state | A handler checks stale error state from the previous call | Clear target-visible error state in the reset step |
| Signal handlers and timers installed by the target | Handler fires during a later, unrelated input | Block or uninstall per input where the harness controls it |
| Thread pools and worker queues | Work from input N executes during input N+1 | Keep the harness single-threaded, or drain/join per input |
| Logging and metrics buffers | Output interleaves and grows unboundedly | Disable per-input logging; aggregate counters outside the loop |

Detection procedure when leakage is suspected:

1. Replay the crash input alone in a fresh process. If it does not
   reproduce, leakage (or environment dependence) is confirmed.
2. Replay the campaign's input sequence — or the corpus in order —
   to find whether a predecessor input is required.
3. Bisect the predecessor set: the minimal pair (setup input, crash
   input) names the leaked state almost by itself.
4. Fix the reset, then re-run the pair in both orders and repeatedly.
5. Record the leak in the harness's known-pitfalls comment; leaked
   state found once tends to be reintroduced by refactors.

### Sources of nondeterminism

| Source | Typical effect | Pinning strategy |
|---|---|---|
| Wall-clock and monotonic time | Timeouts, expiry, and rate limits flip between runs | Freeze time at a fixed value, or make the harness supply the clock |
| Random number generators | Sampling, jitter, ID generation, hash seeds vary | Seed once with a fixed value at startup; never seed from time or PID |
| Hash-table iteration order | Randomised hashes make traversal order run-dependent | Use ordered containers in the harness path, or pin the hash seed via the runtime's documented knob |
| Address-space layout (ASLR) | Pointer-value ordering and hash-of-pointer results vary | Sort by identity, not by pointer value, anywhere order affects behaviour |
| Environment variables and locale | Parsing of numbers, dates, and collation changes per machine | Set a fixed locale and a minimal, explicit environment in the runner |
| Filesystem state | Directory listing order, leftover files, free-space checks | Run in a fresh, dedicated directory; never enumerate unsorted |
| Network access | Timeouts and external data poison determinism and speed | Remove network from the harness entirely; stub at the transport seam |
| Thread scheduling | Races make the same input crash intermittently | Single-thread the harness; treat intermittent crashes as target race findings, reproduced under a dedicated stress harness |
| Floating-point environment | Rounding and NaN behaviour differ across builds/machines | Pin the fuzz and replay builds to the same flags and architecture |
| Uninitialised memory | Behaviour depends on prior heap contents | Build with memory-initialisation options where available, and treat findings as real bugs, not harness noise |

The governing rule: the harness owns the environment. Anything the
target reads that the harness has not pinned is a future
irreproducible crash report.

## Harness performance tuning

Speed is coverage over time. Doubling executions per second roughly
doubles the search the campaign performs, so performance work is
discovery work — but it is done after determinism is proven, and it
is always measured, never guessed.

### Measuring executions per second

| Practice | Why |
|---|---|
| Measure with sanitizers on, in the real fuzz build | A number from an unsanitised build describes a campaign that will never run |
| Measure on a fixed corpus with a fixed run count or time box | Makes before/after comparisons honest |
| Record the number in the harness README and the run log | A silent 10x regression after a refactor is otherwise invisible |
| Report the distribution, not just the peak | Engines print periodic rates; early numbers include startup and corpus loading |
| Compare against the empty-input rate | Running the harness on zero-length inputs isolates harness overhead from target work |

Both libFuzzer and AFL++ print execution rates continuously
(libFuzzer's `exec/s` in its status lines; AFL++'s `execs_per_sec`
in `fuzzer_stats` and the status screen). Use the engine's own
counter as the source of truth, and note which corpus and build
produced it.

### Where the time goes: bottleneck taxonomy

| Bottleneck | Signature | Fix |
|---|---|---|
| Process startup | Low rate even for empty inputs; forkserver absent | Persistent mode, deferred forkserver init |
| One-time setup in the loop | Profile flat across init functions | Hoist setup above the loop (Phase 7) |
| Input too large | Rate scales inversely with corpus size | Minimise corpus; cap harness size; split deep seeds from bulk seeds |
| Parsing the harness's own encoding | Time in the harness's dispatch/consume helpers | Simplify the encoding; fewer, larger consume operations |
| Target setup per call | Object construction dominates the profile | Pool or cache immutable parts; construct only what the input varies |
| Teardown and destructors | Time in free/destroy paths | Arena allocation per input; bulk-release instead of per-object destruction |
| Sanitizer shadow checks | Uniform slowdown, target-bound | Expected; reduce redundant target work rather than weakening the build |
| Coverage instrumentation on hot utility code | Time in string/memory helpers | Accept, or exclude genuinely input-independent helpers from instrumentation with the compiler's documented mechanisms |
| Disk and logging | Syscalls dominate the profile | In-memory delivery; logging out of the hot loop |

### Tuning procedure

1. Baseline: record exec/s on the seed corpus, unmodified.
2. Profile a short run (perf, a sampling profiler, or the engine's
   own coverage/time hints) and name the top per-input cost.
3. Change exactly one thing from the taxonomy above.
4. Re-measure on the same corpus and build; keep the change only if
   the number moves and coverage does not drop.
5. Repeat until the profile is dominated by the target code under
   test — that is the stopping condition, not a target number.
6. Write the final number and the corpus it was measured on into the
   run log.

Order-of-magnitude orientation (hardware-dependent, for triage of
"is this number absurd", not as targets):

| Target class | Plausible persistent-mode rate |
|---|---|
| Small parser, small inputs | Tens of thousands of exec/s per core |
| Medium parser or codec | Thousands of exec/s per core |
| Stateful protocol harness | Hundreds to thousands of exec/s |
| Whole-program / emulation-based | Tens to hundreds of exec/s |

A rate far below its class row is a harness bug until proven
otherwise. A rate at the top of the range with flat coverage is a
reachability bug instead — speed never substitutes for depth.

## Harness code-review checklist

Review a harness like production code, because it is: it decides
what a whole campaign can and cannot see. Walk this checklist on
every new harness and on every harness change that touches the
per-input path.

### Entry and contract

- [ ] The entry signature matches the engine's documented interface
      for the installed version.
- [ ] The contract comment at the top states the input model, size
      limits, reset strategy, and stubbed dependencies.
- [ ] Empty, one-byte, and maximum-size inputs are handled without
      harness errors.
- [ ] The harness never calls `exit`, `abort`, or their equivalents
      on invalid input; rejection is a normal return.
- [ ] The input buffer is treated as borrowed and read-only.

### Reachability

- [ ] Coverage evidence shows the harness reaches the risky code,
      not just the front door.
- [ ] The depth of processing matches a real consumer (full decode,
      full validation, result materialised).
- [ ] Selector/dispatch bytes, if any, are few and each branch is
      exercised by at least one seed.
- [ ] Gates the mutator cannot pass (checksums, compression,
      encryption) have an engineered answer: repair, repair-after-
      mutation, or a documented decision to fuzz below the gate.

### Determinism and isolation

- [ ] No clock, randomness, network, or environment reads in the
      per-input path, or each is pinned and the pinning is visible.
- [ ] Every piece of mutable global state is named in the reset step.
- [ ] Per-input allocations are released or arena-freed per input.
- [ ] File descriptors, temp files, and handles are closed per input.
- [ ] The same input run 1,000 times in one process and once in a
      fresh process behaves identically.

### Performance

- [ ] One-time setup is outside the per-input path.
- [ ] No file I/O, logging, or formatting in the hot loop.
- [ ] Executions per second are recorded in the harness
      documentation, with the corpus and build used to measure.
- [ ] Input size is capped at a value justified by the format, not
      by the engine's default maximum.

### Safety and hygiene

- [ ] Memory and time limits for standalone replay are documented.
- [ ] Seeds are synthetic or sanitised; provenance is recorded.
- [ ] The harness builds with the project's sanitizer flags without
      harness-specific suppressions.
- [ ] Harness-attributed crashes (harness bugs) are filed as such,
      not silently suppressed.

## Worked harness examples

Short, complete-enough examples of the patterns above. Each is
written against documented engine interfaces; adapt names to the
target under test.

### Example 1 — Minimal in-memory parser harness (libFuzzer)

```c
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>

/* Target API (from the library under test). */
typedef struct Parser Parser;
Parser *parser_new(void);
void parser_free(Parser *p);
int parser_feed(Parser *p, const uint8_t *data, size_t len);

static Parser *g_parser;  /* created once, reset by recreation below */

__attribute__((constructor)) static void harness_init(void) {
  g_parser = parser_new();
}

int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  if (size > 64 * 1024) return 0;      /* format's documented cap */
  parser_feed(g_parser, data, size);
  /* This parser has no reset API, so isolation is by recreation:
   * free and rebuild. Measured cost was acceptable; if it were not,
   * the fix is a reset API in the library, not a dirtier harness. */
  parser_free(g_parser);
  g_parser = parser_new();
  return 0;
}
```

Points illustrated: size gate before the target call, one-time
construction hoisted out of the input path, and an explicit,
honest isolation strategy where the library offers no reset.

### Example 2 — Round-trip codec harness

```c
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  /* Decode arbitrary bytes; on success, re-encode and decode again.
   * The second decode must succeed and produce identical bytes —
   * an assertion failure here is a codec bug, not a harness bug. */
  size_t decoded_len = 0;
  uint8_t *decoded = codec_decode(data, size, &decoded_len);
  if (!decoded) return 0;

  size_t reenc_len = 0;
  uint8_t *reenc = codec_encode(decoded, decoded_len, &reenc_len);

  size_t decoded2_len = 0;
  uint8_t *decoded2 = codec_decode(reenc, reenc_len, &decoded2_len);
  if (!decoded2 || decoded2_len != decoded_len ||
      memcmp(decoded, decoded2, decoded_len) != 0) {
    abort();  /* invariant violation: make the engine record it */
  }
  free(decoded); free(reenc); free(decoded2);
  return 0;
}
```

Round-trip harnesses find encoder/decoder asymmetries that a
decode-only harness cannot, at roughly double the per-input cost —
worth it for codecs whose encoder ships to users too. Note the
deliberate use of `abort()` for an invariant violation, in contrast
to invalid input, which returns normally.

### Example 3 — Checksum repair in the harness

```c
/* Container format: [magic 4][payload ...][CRC-32 of payload, LE].
 * Random mutation breaks the CRC ~always, so the harness repairs it
 * after receiving mutated bytes and before calling the parser. The
 * parser's own CRC check is still exercised — with a correct CRC —
 * and CRC-verification bugs are covered by a second, raw harness. */
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  if (size < 8) return 0;
  uint8_t *buf = malloc(size);
  memcpy(buf, data, size);
  uint32_t crc = crc32(buf + 4, size - 8);
  memcpy(buf + size - 4, &crc, 4);   /* store per format's endianness */
  container_parse(buf, size);
  free(buf);
  return 0;
}
```

The trade-off is explicit: repairing in the harness means mutated
payloads reach the deep parser, but the CRC-checking code path now
only ever sees valid checksums from this harness. Pairing a repair
harness with a raw harness (and saying so in the contract comment)
is the standard resolution.

### Example 4 — Stateful protocol harness with pre-states

```c
/* Selector byte chooses the session pre-state; the rest of the
 * input is a length-prefixed message sequence (see the protocol
 * section for the splitting loop). */
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  if (size < 1) return 0;
  Session *s = session_new();
  switch (data[0] % 3) {
    case 1: session_complete_handshake(s); break;
    case 2: session_complete_handshake(s);
            session_authenticate_test_user(s); break;
    default: break;  /* unauthenticated */
  }
  feed_message_sequence(s, data + 1, size - 1, /*max_msgs=*/32);
  session_close(s);          /* teardown is part of the test */
  session_free(s);
  return 0;
}
```

One harness, three campaigns' worth of reachability: the
unauthenticated branch fuzzes the handshake itself, while the other
branches spend most of their budget behind it.

## Worked walkthrough

Building a harness for a small tester-owned TLV record parser, from
target selection to a regression corpus. The parser and marker
(`LAB-MARKER-FUZZ-01`) are lab code written for this walkthrough;
nothing third-party is fuzzed.

> [!NOTE]
> The harness below compiles two ways: with libFuzzer where Clang is
> available, and as a standalone file runner everywhere else. The
> standalone mode is not a toy — it is how crashes are reproduced,
> minimised, and regression-tested outside the fuzzing engine.

### Step 1 — Pick the target surface

The unit under test parses untrusted bytes: a type byte, a
little-endian length, then payload. That is the classic harness
shape — one entry point, byte input, no I/O, deterministic, fast.
State is created and destroyed inside each call, so persistent,
in-process execution cannot leak between inputs.

```c
/* lab_parser.h */
#ifndef LAB_PARSER_H
#define LAB_PARSER_H
#include <stddef.h>
#include <stdint.h>
/* Returns payload length on success, -1 on malformed input. */
static inline int lab_parse_record(const uint8_t *buf, size_t len) {
    if (len < 3) return -1;
    uint8_t type = buf[0];
    uint16_t payload_len = (uint16_t)(buf[1] | (buf[2] << 8));
    if (type < 1 || type > 4) return -1;
    if (payload_len > len - 3) return -1;
    return (int)payload_len;
}
#endif
```

Every length is checked before use; the fuzzer's job is to prove
that claim, not to be told it.

### Step 2 — Write the harness with a standalone fallback

```c
/* fuzz_lab_parser.c */
#include <stddef.h>
#include <stdint.h>
#include "lab_parser.h"

int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
    (void)lab_parse_record(data, size);
    return 0;
}

#ifdef STANDALONE
#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv) {
    if (argc != 2) { fprintf(stderr, "usage: %s FILE\n", argv[0]); return 2; }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror(argv[1]); return 2; }
    uint8_t buf[65536];
    size_t n = fread(buf, 1, sizeof(buf), f);
    fclose(f);
    printf("LAB-MARKER-FUZZ-01 result=%d bytes=%zu\n",
           lab_parse_record(buf, n), n);
    return 0;
}
#endif
```

The harness obeys the entry-point contract: tolerates empty and
malformed input, never calls `exit()`, returns 0, and does no file
or network I/O in the fuzzing path.

### Step 3 — Seed corpus and dictionary

Seeds are small, valid, and branch-diverse — one per record type,
plus boundary lengths:

```bash
mkdir -p lab-fuzz/corpus lab-fuzz/regressions
python3 - <<'PY'
import struct, pathlib
corpus = pathlib.Path("lab-fuzz/corpus")
for t in (1, 2, 3, 4):
    (corpus / f"type{t}.bin").write_bytes(
        struct.pack("<BH", t, 4) + b"TEST")
(corpus / "empty-payload.bin").write_bytes(struct.pack("<BH", 1, 0))
(corpus / "truncated.bin").write_bytes(b"\x01\x10")
PY
cat > lab-fuzz/lab.dict <<'EOF'
kw1="\x01"
kw2="\x02"
kw3="\x03"
kw4="\x04"
EOF
ls -l lab-fuzz/corpus
```

### Step 4 — Build both ways and smoke-test the seeds

```bash
# Standalone runner with sanitizers (any C compiler):
cc -std=c11 -g -O1 -Wall -Wextra -DSTANDALONE \
   -fsanitize=address,undefined -fno-sanitize-recover=all \
   -o lab-fuzz/fuzz_lab_parser_standalone fuzz_lab_parser.c
for seed in lab-fuzz/corpus/*.bin; do
  ./lab-fuzz/fuzz_lab_parser_standalone "$seed"
done

# libFuzzer build (Clang):
clang -std=c11 -g -O1 -Wall -Wextra \
      -fsanitize=fuzzer,address,undefined \
      -o lab-fuzz/fuzz_lab_parser fuzz_lab_parser.c
```

Expected standalone results: each `typeN.bin` reports `result=4`,
`empty-payload.bin` reports `result=0`, and `truncated.bin` reports
`result=-1` — malformed input rejected, not crashed on. If a seed
crashes the standalone build, the harness or parser is wrong before
fuzzing even starts; fix that first.

### Step 5 — Run a bounded campaign

```bash
./lab-fuzz/fuzz_lab_parser lab-fuzz/corpus \
    -dict=lab-fuzz/lab.dict \
    -max_total_time=60 \
    -max_len=4096 \
    -artifact_prefix=lab-fuzz/regressions/
```

The bounds are deliberate: sixty seconds, inputs capped near the
protocol's real size, artefacts landing in the regressions
directory rather than the working tree. Watch executions per second
and coverage growth; a flat coverage curve with a tiny corpus means
the harness is not reaching new code — check that the parser is
actually instrumented and that seeds pass the first length checks.

### Step 6 — Triage, regress, and hand over

1. Any crash artefact is reproduced first with the standalone
   build: `./lab-fuzz/fuzz_lab_parser_standalone <artefact>`. A
   crash that only reproduces inside the engine is a harness bug
   until proven otherwise.
2. Minimise with the engine's minimisation mode, then keep the
   minimised input in `lab-fuzz/regressions/` permanently — it
   joins the seed corpus for every future run.
3. The finding handed over is Evidence -> Finding -> Path: the
   artefact and sanitizer report, the root cause in the parser,
   and the input path that reaches it.
4. A clean sixty seconds proves little; the deliverable is the
   harness, corpus, dictionary, and build commands committed
   beside the parser so the campaign can run continuously, in
   OSS-Fuzz or CI, long after this session ends.


## Self-check

Before calling harness work or a pipeline ready, confirm each item:

- [ ] Target, scope, and permission were recorded before any active step.
- [ ] The harness reaches the risky code, proven by coverage.
- [ ] Startup work happens once; the per-input path is minimal.
- [ ] State reset between inputs is explicit and tested.
- [ ] Repeated runs of the same input behave identically.
- [ ] No clocks, randomness, network, or disk I/O in the hot loop.
- [ ] Input size is capped and empty inputs are handled safely.
- [ ] Seeds are small, valid, varied, synthetic or sanitized.
- [ ] Seed corpus coverage was measured and recorded as a baseline.
- [ ] The corpus is minimized, deduplicated, and version-controlled.
- [ ] A dictionary exists and measurably improves coverage.
- [ ] Executions per second were measured and recorded.
- [ ] Crashes are collected with build and harness metadata.
- [ ] Deduplication uses sanitizer signature and stack trace.
- [ ] Every filed finding replayed cleanly and was minimized.
- [ ] Fixed bugs live in a regression corpus that runs in CI.
- [ ] Campaign metrics and open findings were handed to the owner.
- [ ] Crash artifacts are stored privately with access controls.
- [ ] Nothing outside the recorded scope was fuzzed or pursued.

## Sources & references

- LLVM Project, libFuzzer — a library for coverage-guided fuzz testing: fuzz-target entry-point contract, `-fsanitize=fuzzer` builds, combining with AddressSanitizer/UndefinedBehaviorSanitizer, corpus and dictionary handling. https://llvm.org/docs/LibFuzzer.html
- LLVM Project, AddressSanitizer (Clang documentation): memory-error classes detected, `-fsanitize=address` build and link requirements, stack-trace flags. https://releases.llvm.org/22.1.0/tools/clang/docs/AddressSanitizer.html
- OSS-Fuzz, Setting up a new project: project structure, `project.yaml`, Dockerfile and `build.sh` contract, ClusterFuzz review flow. https://google.github.io/oss-fuzz/getting-started/new-project-guide/
- OSS-Fuzz documentation home: supported engines (libFuzzer, AFL++, Honggfuzz, Centipede), sanitizers, and continuous-fuzzing architecture. https://google.github.io/oss-fuzz/
- AFLplusplus project repository: AFL++ instrumentation modes, persistent-mode harness macros (`__AFL_FUZZ_INIT`, `__AFL_LOOP`), CmpLog and custom mutators. https://github.com/AFLplusplus/AFLplusplus
- Honggfuzz usage documentation: persistent mode (`-P`), instrumentation (`-z`), corpus minimisation (`-M`), file and stdin input modes. https://github.com/google/honggfuzz/blob/HEAD/docs/USAGE.md
- Google fuzzing documentation, Structure-aware fuzzing: custom mutators, compression-aware harnesses, and protobuf-based generation with libprotobuf-mutator. https://github.com/google/fuzzing/blob/master/docs/structure-aware-fuzzing.md
- Google fuzzing documentation repository: dictionaries, glossary, and harness-writing guidance maintained beside OSS-Fuzz. https://github.com/google/fuzzing
- MITRE, CWE-787: Out-of-bounds Write — the weakness class most parser harnesses exist to surface, with detection methods including fuzzing. https://cwe.mitre.org/data/definitions/787.html
- OWASP, Fuzzing guidance in the Web Security Testing Guide: where fuzzing sits in an authorised test programme and how findings are reported. https://owasp.org/www-project-web-security-testing-guide/


---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

fuzzing-harness-engineering - generate harnesses that actually build.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/fuzzing_harness.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py fuzzing-harness --help
```

Sinopsis: `usage: fuzzing_harness [-h] [--header HEADER] [--call CALL] [--python PYTHON] [--py-call PY_CALL] [--min-len MIN_LEN] [--max-len MAX_LEN] [--out OUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py fuzzing-harness --header 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py fuzzing-harness --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--header HEADER` | header C untuk cari signature |
| `--call CALL` | baris pemanggilan target |
| `--python PYTHON` | modul python target |
| `--py-call PY_CALL` | — |
| `--min-len MIN_LEN` | — |
| `--max-len MAX_LEN` | — |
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
