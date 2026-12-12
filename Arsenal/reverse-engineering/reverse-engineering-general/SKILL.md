---
name: reverse-engineering-general
description: Universal reverse engineering workflow for triaging, analysing statically and dynamically, and documenting unknown binaries across platforms and CTF targets.
---
# General Reverse Engineering
Understand an unknown binary from first contact to a verified behaviour model, without guessing.

## Overview
- Reverse engineering is the disciplined recovery of behaviour from an artefact.
- The artefact may be an executable, library, firmware image, bytecode file, or script bundle.
- The output is not a guess about intent; it is a model supported by observed evidence.
- Every claim in the final report should trace back to an address, a trace, or a test.
- Work proceeds from cheap, safe observation toward expensive, invasive interaction.
- Triage first, deep analysis second, exploitation or patching only when the model supports it.
- Keep the original artefact untouched; all mutation happens on working copies.
- Record hashes before and after every transformation so results stay reproducible.
- Prefer the simplest explanation that accounts for all observed behaviour.
- Treat decompiler output as a hypothesis, not as ground truth.
- Cross-check critical logic in at least two views: disassembly plus decompilation, or static plus dynamic.
- Note what you did not check; an honest gap is more useful than a confident invention.
- Separate three layers in your notes: what the code does, why it likely does it, and what it means for the task.
- Revisit the model whenever new evidence contradicts an earlier assumption.
- A good session ends with another analyst able to reproduce your findings from your notes alone.
- This skill covers native binaries, managed bytecode, scripts, and mixed targets.
- Platform specifics change the tooling; the workflow itself stays the same.
- Time-box exploration: if a path yields nothing in a set window, record it and move on.
- Curiosity is useful only when it is logged; unlogged insight is lost insight.
- The goal is understanding first; any further action inherits the quality of that understanding.


**Level:** <kbd>Foundations</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites and core concepts. This is the orientation file for all reverse engineering work, so it assumes only: comfort reading hexadecimal and two's-complement arithmetic, a working mental model of CPU registers, the stack, and the heap, basic C (pointers, structs, function calls) because most native targets are usefully modelled as C, and the discipline to keep the original artefact untouched. Core concepts used throughout: an artefact's format (ELF, PE, Mach-O, or a raw firmware image) tells the loader - and the analyst - the architecture, word size, endianness, and entry point; disassembly recovers instructions, decompilation proposes a high-level hypothesis about those instructions, and neither is ground truth until checked against the other or against a run; static analysis sees every path but no runtime values, dynamic analysis sees real values but only on paths actually executed, so a verified behaviour model always needs both; entropy is a measurement of byte randomness that suggests packing or encryption but never proves it; and symbolic execution explores paths with variables instead of concrete inputs, which is powerful inside bounded validators and unreliable as a whole-program method. Analysts who cannot yet explain calling conventions, the difference between the stack and the heap, or why comparison direction matters should build those on small crackmes first - this file's workflow is designed to be practised at that scale before it is used on large targets.

### The universal method in one page

| Step | Question it answers | Cheapest sufficient evidence | Failure if skipped |
|---|---|---|---|
| Preserve | What exactly is the artefact? | SHA-256, size, source, authorization record | All findings attach to an unidentified file |
| Triage | What kind of thing is this? | Format, architecture, entropy, strings, imports | Hours spent in the wrong tool or the wrong assumption |
| Map | Where does the logic live? | Entry-to-main path, function ranking, input/output surfaces | Deep reading of library or loader code that decides nothing |
| Model statically | What does the code claim to do? | Annotated disassembly plus decompiled hypothesis, cross-checked | A decompiler story mistaken for fact |
| Observe dynamically | What does it actually do on given inputs? | Trace, debugger state, hook logs with inputs recorded | Runtime-decoded logic, packers, and environment checks missed |
| Automate selectively | Can a solver/emulator answer a bounded sub-question? | Solver output validated on the real target | Unvalidated solver answers reported as results |
| Synthesise | What is the behaviour model? | Inputs, transforms, decisions, outputs, side effects, unknowns | A pile of notes that cannot predict a new input |
| Verify and report | Can another analyst reproduce it? | Evidence -> Finding -> Path with hashes, addresses, and inputs | Unfalsifiable claims |

### Triage decision tree

Work top to bottom; each answer routes the next action and is recorded in the case notes.

| # | Decision | If yes | If no |
|---|---|---|---|
| 1 | Does the file start with a known container magic (ELF, PE MZ/PE, Mach-O, ZIP, script shebang)? | Parse as that format regardless of the file name or extension | Treat as raw data or firmware; go to the firmware/raw-image path |
| 2 | Is entropy near-maximal across the main executable region with few readable strings? | Suspect packing/encryption; plan a dynamic unpack or memory dump before deep static reading | Proceed to normal static triage |
| 3 | Are meaningful symbols, debug info, or rich managed metadata present? | Use them as anchors, but verify against code; symbols can be stale or planted | Plan for stripped-binary work: anchors are imports, strings, constants, and xrefs |
| 4 | Is the target managed bytecode (.NET, JVM, Python, Wasm) rather than native code? | Start with the managed decompiler for that runtime; return here for any native library it calls | Continue with native disassembly workflow |
| 5 | Does the artefact need another architecture or a hostile environment to run? | Choose emulation or a matched sandbox before any execution attempt | A native sandbox run is available for dynamic phases |
| 6 | Is there a single deciding question (a validator, a format, a protocol)? | Rank functions by that question and time-box everything else | Map the whole surface first; the question will emerge from the map |
| 7 | Does the binary resist the debugger or detect the sandbox in early runs? | Catalogue anti-analysis first (Phase 7) before trusting any dynamic result | Dynamic results can be taken at face value, with inputs recorded |

## When to use
- Use this skill when the primary job is to understand how a compiled or obfuscated target works.
- Use it for crackmes, CTF reversing challenges, and capture-the-flag style validators.
- Use it when assessing a binary you own or are engaged to assess and behaviour is undocumented.
- Use it when a program's file format, protocol, or save format must be recovered from code.
- Use it when malware-like loaders, packers, or self-modifying code block normal analysis.
- Use it when anti-debug, anti-virtualisation, or anti-instrumentation logic must be characterised.
- Use it when a patch, update, or new build must be compared against a known previous version.
- Use it when a crash must be explained at the instruction level rather than merely reproduced.
- Use it when licensing, validation, or key-derivation logic needs to be modelled precisely.
- Use it when interoperating with a closed component requires recovering its interface contract.
- Do not use it when the vulnerability is already understood and only exploitation remains.
- Do not use it for pure log, disk, or network forensics where no binary behaviour is in question.
- Do not use it for standalone cryptography problems where no implementation needs reversing.
- Do not use it as a substitute for source review when full source is available and trusted.
- If the target turns out to be a web-only workflow, hand off to web analysis methods instead.
- If the target is an Android package, start with APK-specific triage, then return here for native parts.
- If the target is firmware, extract the filesystem first, then apply this workflow to its binaries.
- When in doubt, run triage; triage output usually makes the correct next skill obvious.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission relied on.
- Target means the exact artefact: file name, hash, source, and version where known.
- Scope means what may be done: static only, dynamic in a sandbox, network-isolated, or network-observed.
- Permission means who authorised the work and on what basis.
- Authorized use only: your own binaries, CTF targets, or binaries the owner has engaged you to assess.
- Do not proceed to execution, patching, or distribution until that record exists.
- If authorization is unclear, limit work to passive metadata inspection and escalate for clarification.
- Never expand scope silently: a new artefact, device, or account is a new authorization question.
- Run unknown binaries only in an isolated sandbox with no access to production data or credentials.
- Disable or contain network access by default; enable it only when the scope explicitly allows it.
- Do not exfiltrate data recovered from a target beyond the reporting channel agreed in scope.
- Do not redistribute a target or its recovered proprietary logic beyond the engagement terms.
- Secrets found during analysis (keys, tokens, credentials) are evidence, not trophies: record, protect, report.
- Respect licence and legal constraints that apply in the jurisdiction of the engagement.
- If a target appears to be live malware outside scope, stop, preserve evidence, and escalate.
- Document any scope exception immediately, with who approved it and why.
- The authorization record is part of the deliverable; keep it with the case notes from start to finish.

## Workflow

```mermaid
flowchart TD
    A["1 · Intake and preservation"] --> B["2 · Triage and identification"] --> C["3 · Surface mapping"] --> D["4 · Static deep dive"] --> E["5 · Dynamic observation"] --> F["6 · Targeted automation"] --> G["7 · Anti-analysis handling"] --> H["8 · Synthesis and behaviour model"] --> I["9 · Verification"] --> J["10 · Reporting and handover"]
```

1. Phase 1 - Intake and preservation.
   - Copy the artefact into a working directory; never analyse the only copy in place.
   - Compute cryptographic hashes (SHA-256 preferred) and record file size and timestamps.
   - Record where the artefact came from and the exact task question to be answered.
   - Write the authorization record described in the previous section.
   - Decide the sandbox: virtual machine, container, emulator, or bare analysis host.
2. Phase 2 - Triage and identification.
   - Identify file type, architecture, endianness, and word size.
   - Identify the toolchain or language runtime where fingerprints allow it.
   - List sections, segments, or equivalent structural units and their permissions.
   - Measure entropy per region to spot packing, encryption, or compressed payloads.
   - Extract strings in both ASCII and wide encodings; sort, deduplicate, and cluster them.
   - List imports, exports, and dynamic dependencies.
   - Note embedded files, certificates, manifests, and version resources.
   - Form a first hypothesis: what kind of program is this, and where does its logic live?
3. Phase 3 - Surface mapping.
   - Locate the entry point and the path from entry to user-facing behaviour.
   - Enumerate functions; rank them by cross-references, string references, and import usage.
   - Identify input surfaces: command line, files, network, environment, user interface.
   - Identify output surfaces: files written, network calls, exit codes, displayed messages.
   - Mark trust boundaries where untrusted input first reaches parsing code.
4. Phase 4 - Static deep dive.
   - Read the most relevant functions in disassembly and decompiled form side by side.
   - Rename variables and functions as understanding grows; keep a naming log.
   - Reconstruct data structures from access patterns: offsets, strides, and field widths.
   - Follow constants: magic numbers, lookup tables, and embedded blobs usually carry meaning.
   - Trace validation logic end to end, noting comparison direction and transform order.
   - Identify cryptographic or encoding routines by constants and structure, not by name alone.
   - Record dead ends as well as successes so effort is not repeated.
5. Phase 5 - Dynamic observation.
   - Run the target in the sandbox with harmless inputs and observe system-level behaviour.
   - Trace system calls, library calls, file access, and network attempts.
   - Debug interactively: break at comparisons, input handlers, and decoding routines.
   - Hook high-value functions to log arguments and return values without altering flow.
   - Compare behaviour across inputs to isolate which bytes influence which branches.
   - Dump memory at decisive moments, for example after unpacking or after a key is derived.
6. Phase 6 - Targeted automation.
   - Use symbolic execution when a validation routine is branch-heavy but input-bounded.
   - Use emulation when the target resists the sandbox or targets another architecture.
   - Script repetitive extraction instead of repeating manual steps by hand.
   - Use constraint solving for checksums, equations, and invertible transforms.
   - Validate every automated result by running the real target with the candidate answer.
7. Phase 7 - Anti-analysis handling.
   - Catalogue each anti-analysis check found: what it tests, where, and what happens on failure.
   - Decide per check: avoid it, satisfy it, patch it on the working copy, or emulate past it.
   - Re-verify behaviour after any bypass; a bypass that changes semantics invalidates later findings.
   - Keep bypasses minimal and documented so the final model notes every deviation from stock behaviour.
8. Phase 8 - Synthesis and behaviour model.
   - Assemble the behaviour model: inputs, transforms, decisions, outputs, and side effects.
   - Express the model in plain language plus a diagram or pseudocode where it clarifies.
   - Distinguish proven behaviour from inferred behaviour, and label each claim accordingly.
   - List remaining unknowns and the cheapest test that would resolve each one.
9. Phase 9 - Verification.
   - Re-run key experiments from clean notes to confirm they reproduce.
   - Check the model against edge cases: empty input, maximum input, malformed input.
   - Confirm that any patched or hooked run matches the unmodified run except where intended.
10. Phase 10 - Reporting and handover.
    - Write the report using the Evidence, Finding, Path structure defined later in this skill.
    - Attach hashes, tool versions, scripts, and traces needed for reproduction.
    - State scope, authorization, and limitations explicitly in the report.
    - Archive working files in an organised case folder; delete nothing that supports a claim.


### Worked example - end-to-end validator crackme (training target, own artefact)

A small native crackme accepts a serial string and prints a success or failure message. The full workflow, compressed:

| Phase | Action taken | Observation | Model update |
|---|---|---|---|
| Preserve | Copy the file, record SHA-256 and size, note the task question: recover the serial rule | Hash recorded; original untouched | None yet - deliberately |
| Triage | Identify format and architecture from magic bytes; list sections; measure entropy; extract strings | Native ELF, low entropy outside one data blob, strings include the success/failure messages and a format string | Not packed; the deciding logic is statically readable |
| Map | Follow xrefs from the success and failure strings | Both are referenced from one function; that function reads one input string and loops over its bytes | The validator is a single function; rank it first |
| Static model | Read the validator in disassembly and decompilation side by side | Loop transforms each input byte (XOR with a position-dependent value, then an addition) and compares against a stored blob in read-only data; comparison is transform(input) vs stored, in that direction | Candidate rule: apply the inverse transform to the stored blob to recover a valid serial |
| Static check | Verify comparison direction and transform order on one byte by hand against both views | Decompiler had reordered two operations; disassembly order is authoritative and the hand check matches it | Rule corrected before any solving - the classic direction error avoided |
| Dynamic confirm | Break at the final comparison with a test input of the correct length | Both operands visible; the transformed test input matches the hand-computed transform byte for byte | Static model is dynamically confirmed |
| Solve and verify | Script the inverse transform over the stored blob, run the real, unmodified binary with the result | Success message printed; a wrong-length and a one-character-changed input both fail as the model predicts | Model predicts new inputs correctly - it is a model, not a summary |
| Report | Write Evidence (addresses, comparison trace, script), Finding (the serial rule), Path (the steps above) | Another analyst can reproduce from the notes and the script in the case folder | Unknowns listed: none for the validator; other program functions were out of scope and are named as unchecked |

Lessons this example is chosen to teach: the answer came from reversing a transform, not from patching the comparison (patching would have produced a passing run and no understanding); the decompiler error was caught only because disassembly was checked; and verification used the unmodified binary, because a result that only works on a patched copy proves nothing about the original.

### Worked example - packed sample, first hour

1. Triage shows a tiny executable region, one very high-entropy section, few imports (a loader, a memory-protection change, and a resolver-style pattern), and almost no strings.
2. Decision: do not read the packed bytes statically. Run in the sandbox, break after the unpacking stub transfers control to code in the formerly high-entropy region, and dump the resolved image from memory.
3. In the dump, imports and strings are now visible; re-run triage on the dump and proceed with the normal static workflow, noting in the model that all addresses belong to the dumped image and must be mapped back to the runtime base.
4. If the sample instead detects the sandbox and exits, the next step is the anti-analysis catalogue, not a deeper static read of packed data.


### Phase detail - what done looks like for each workflow phase

| Phase | Done when | Artifact in the case folder | Most common shortcut that invalidates it |
|---|---|---|---|
| 1. Intake and preservation | Hash, source, task question, and authorization are written and the original is read-only in practice | Intake record | Analysing the download in place and later being unable to prove which file the findings describe |
| 2. Triage and identification | Format, architecture, endianness, word size, packing assessment, and capability summary are recorded with their evidence | Triage summary | Trusting the extension or a single packer signature and skipping entropy/import corroboration |
| 3. Surface mapping | Entry-to-behaviour path, ranked function list, and input/output surfaces with trust boundaries are written | Surface map | Ranking by function size instead of by xref and task relevance |
| 4. Static deep dive | Load-bearing functions are read in two views, named with a naming log, and structures are typed from access evidence | Annotated database plus notes | Reading only the decompiler and propagating an early wrong type everywhere |
| 5. Dynamic observation | Each dynamic claim names its input, environment, and observation method | Traces, hook logs, dumps named by moment | Running with an unrecorded input and reporting the behaviour as general |
| 6. Targeted automation | Every solver/emulator output has been run against the real target or is labelled unverified | Scripts plus validation runs | Reporting a solver candidate as the answer |
| 7. Anti-analysis handling | Every check found is catalogued with trigger, location, and handling, and deviations from stock behaviour are listed | Anti-analysis catalogue | Patching first and cataloguing never, so no later result can be trusted as stock behaviour |
| 8. Synthesis | The behaviour model predicts a fresh input's outcome and lists its unknowns with resolving tests | Behaviour model | A summary that restates observations without a prediction |
| 9. Verification | Key experiments reproduce from clean notes, including edge cases (empty, maximum, malformed) | Verification log | Verifying only the happy path that produced the finding |
| 10. Reporting and handover | Every finding is Evidence -> Finding -> Path and the case folder reproduces the work | Report plus reproduction pack | Conclusions in prose with addresses and inputs left in the analyst's memory |

### Session discipline - time-boxing and note hygiene

| Practice | Rule | Reason |
|---|---|---|
| Time-box a reading path | Set a window (for example 45 minutes) for a function or hypothesis; on expiry, record the state and the next cheapest test, then move | Unbounded static reading of one function is the most common way sessions die |
| Log dead ends the same day | One line per dead end: what was tried, what was observed, why it was abandoned | A dead end logged is future time saved; a dead end remembered is a dead end repeated |
| Separate the daily log from the model | The log is chronological and raw; the model is curated and only contains claims with evidence pointers | Mixing them makes the model inherit every discarded guess |
| Snapshot the analysis database | Save versioned snapshots at phase boundaries | A bad auto-analysis rerun or a wrong bulk rename must be reversible |
| Keep a questions queue | Every new question raised mid-task is queued and ranked, not chased immediately | The queue is what the next session, or the report's unknowns section, is built from |
| Record tool versions at first use | One line per tool in the case notes, updated if a tool changes mid-case | Decompiler differences between versions are a real source of irreproducible findings |

## Techniques
| Technique | When it applies | How it works | Edge cases and notes |
|---|---|---|---|
| File identification | Every new artefact | Magic bytes, headers, and metadata reveal format and architecture | Extension lies; trust magic bytes and parser output over names |
| Entropy scanning | Suspected packing or encryption | High entropy regions suggest compressed or encrypted data | Legitimate media assets also score high; correlate with section permissions |
| Strings clustering | First-pass triage | Group strings by theme: paths, URLs, errors, format strings | Obfuscated targets yield few useful strings; absence is itself a signal |
| Import analysis | Native binaries | Imports reveal capability: crypto, network, process, anti-debug APIs | Import hashing and dynamic resolution hide the real import set |
| Cross-reference mapping | Locating logic fast | Follow references from strings and imports to the code that uses them | Indirect calls and jump tables break naive cross-reference graphs |
| Control-flow graphing | Understanding a function | Map basic blocks and branches before reading linearly | Flattened control flow makes graphs wide and shallow; look for the dispatcher |
| Data-flow tracking | Following user input | Track a value from input source to comparison or sink | Implicit flows through memory copies are easy to miss |
| Constant hunting | Identifying algorithms | Known constants identify hashes, ciphers, and CRC variants | Custom constants may be a standard algorithm with tweaked parameters |
| Structure recovery | Parsing-heavy code | Infer field layout from consistent offset access patterns | Packing, unions, and bitfields distort naive offset reading |
| Comparison logging | Validator targets | Break or hook at the final comparison and read both operands | Decoy comparisons appear earlier; the final comparison decides |
| Memory dumping | Packed targets | Let the program unpack itself, then dump the resolved image | Dump too early and imports or relocations are still unresolved |
| Differential running | Input-sensitive logic | Vary one input byte at a time and observe branch or output changes | Timing and randomness can mask deterministic differences |
| Symbolic execution | Bounded validators | Explore paths symbolically and solve for inputs that reach a target state | Path explosion on loops; bound loops and concretise irrelevant inputs |
| Emulation | Foreign architecture or hostile host | Emulate CPU and minimal OS services to run code safely | Missing syscalls or devices stall emulation; stub them deliberately |
| Hooking and tracing | Dynamic insight | Intercept functions to log or adjust arguments and results | Hooking changes timing; timing checks may notice instrumentation |
| Patching (working copy) | Bypassing a check | Flip a branch or NOP a call on the copy to observe downstream behaviour | Patch the copy only; document every byte changed and why |
| Deobfuscation by simplification | MBA and opaque predicates | Algebraically simplify expressions and prove predicates constant | Simplification tools can mis-handle overflow semantics; verify with tests |
| Binary diffing | Version comparison | Align functions between builds to isolate changed logic | Compiler version changes create noise; diff at multiple granularities |

| Anti-analysis signal | Typical mechanism | Recognition cue | Standard response |
|---|---|---|---|
| Debugger detection | Trap flag, timing, or debug registers | Early exit or altered behaviour under a debugger | Identify the check, then satisfy, patch, or emulate past it |
| Ptrace self-attach | Process attaches to itself | Debugger attach fails with a busy error | Analyse statically first; consider emulation for dynamic needs |
| Timing checks | Two timestamps compared around a block | Behaviour differs between fast and slow runs | Keep runs fast, or hook the time source on the working setup |
| Environment checks | VM, sandbox, or hostname probes | Refusal to run in analysis environments | Make the sandbox resemble the expected environment within scope |
| Integrity self-check | Hash of own code compared to a stored value | Patching triggers a failure path | Locate the check before patching; account for it in the patch plan |
| String encryption | Strings decoded at runtime | Few readable strings; decoder loops near startup | Break after decoding and dump, or emulate the decoder offline |
| Control-flow flattening | Dispatcher loop with state variable | One giant switch-like loop dominates a function | Recover the state machine; trace state transitions dynamically |
| Junk and opaque predicates | Dead branches that look live | Branches whose condition is provably constant | Prove constancy, then prune from the reading model |
| Import obfuscation | Hash-based dynamic resolution | Resolver loop walking export tables | Log resolved addresses at runtime and map them back to names |
| Self-modifying code | Code written then executed | Writable plus executable regions; decode loops | Dump after modification; analyse the dumped form |

| CTF pattern | Telltale signs | Fastest reliable route |
|---|---|---|
| Plaintext answer in strings | Readable flag-format string in output | Confirm by running; strings alone can be decoys |
| Simple XOR validator | Short loop, single-byte or repeating key | Recover key from known plaintext format prefix |
| Transform-then-compare | Input transformed, compared to stored blob | Reverse the transform, or log both sides at the comparison |
| Compare-against-transformed-target | Stored blob transformed, compared to raw input | Apply the transform to the blob; the result is the answer |
| Byte-at-a-time check | Early exit on first wrong byte | Timing or trace counting reveals correct prefix length |
| Math-only validator | Equations over input bytes, no stored answer | Model as constraints and solve |
| Custom virtual machine | Fetch-decode-execute loop with bytecode blob | Recover the instruction set, then lift or emulate the bytecode |
| Anti-debug gate | Dies silently under a debugger | Find the gate statically, then choose bypass or emulation |
| Packed challenge | Tiny loader, high entropy payload | Dump after unpacking and analyse the dumped image |
| Decoy flags | Multiple plausible flag strings | Only the value accepted by the final check counts |

| Debugger pattern | Purpose | Practical notes |
|---|---|---|
| Entry-point break | Catch execution before program logic runs | Resolve the real entry; loaders and TLS-style callbacks may run earlier |
| Relative breakpoints | Survive address randomisation | Break relative to a module base or a known function, not absolute addresses |
| Comparison breakpoint | Read both operands at the deciding check | Set input of the correct length first so buffers are fully populated |
| Hardware watchpoint | Catch writes to a buffer or flag byte | Limited count; use on the smallest region that answers the question |
| Conditional breakpoint | Stop only on the interesting iteration | Condition on a counter, length, or a specific input byte value |
| Memory breakpoint | Catch access to decoded data | Useful right after an unpacking or decryption routine finishes |
| Step-over tracing | Record call sequence without drowning in library internals | Log call targets and return values; review the sequence offline |
| Trace recording | Capture an instruction-level history | Large traces need filtering by address range to stay usable |
| Snapshot and rewind | Retry a path without restarting setup | Save state before destructive or one-way operations |
| Scripted debugging | Repeatable breakpoint and dump logic | Keep scripts in the case folder; they are part of the evidence path |

| Instrumentation pattern | Purpose | Practical notes |
|---|---|---|
| Function entry logging | See arguments as the program sees them | Log types conservatively; raw pointers need dereferencing rules |
| Return-value logging | Capture computed results and status codes | Often reveals the decoded or expected value directly |
| Comparison interception | Extract expected values without full reversal | Hook the comparison routine and record both buffers |
| Crypto routine interception | Recover keys, plaintext, and ciphertext together | Hook at the boundary where all three are present in memory |
| Allocator observation | Map structure sizes and lifetimes | Allocation size patterns reveal data structure dimensions |
| File and network interception | See data before encryption or after decryption | The interception point determines whether data is clear or encoded |
| Anti-debug neutralisation | Keep instrumentation alive | Patch or satisfy checks on the working copy only, and log each change |
| Memory scanning | Find decoded strings or keys at runtime | Scan after the suspected decoding moment, not at process start |
| Stalker-style tracing | Follow execution through obfuscated code | Filter to the module of interest to keep traces readable |
| Child-process following | Catch logic moved into spawned processes | Multi-process targets hide checks in the child; follow forks explicitly |

| Symbolic execution tactic | When it helps | Failure mode to watch |
|---|---|---|
| Solve to a target address | Reaching a success branch in a validator | State explosion before reaching the target |
| Avoid-address list | Pruning known failure branches | Over-pruning can remove the only feasible path |
| Concretise environment data | Taming inputs the solver cannot model | Wrong concrete values can make the target unreachable |
| Bound loops explicitly | Keeping exploration finite | Bounds set too low exclude valid solutions |
| Hook heavy library calls | Replacing crypto or hashing with summaries | A wrong summary silently corrupts results |
| Merge states at joins | Reducing path count after branches | Merging can lose precision on the values that matter |
| Verify with concrete run | Confirming a solver-produced input | Skipping verification is the most common symbolic execution error |
| Incremental solving | Exploring one check at a time | Local solutions may conflict with later checks |

| Platform | Format and loader | Analysis notes |
|---|---|---|
| Linux | ELF, dynamic loader | Syscall tracing is rich; PIE and stripped binaries are routine |
| Windows | PE, Windows loader | Import structure and resources carry much metadata; watch early callbacks |
| macOS | Mach-O, dynamic linker | Code signing and entitlements affect what will run and where |
| Android native | ELF shared objects via JNI | Java layer often wraps thin native cores; analyse both layers together |
| iOS native | Mach-O, Objective-C and Swift runtimes | Runtime metadata aids recovery; signing gates execution |
| Firmware | Raw images, assorted filesystems | Identify base address and filesystem offsets before code analysis |
| WebAssembly | Wasm modules | Linear memory and explicit imports simplify data-flow tracking |
| Managed bytecode | .NET, JVM, Python bytecode | Metadata is rich; decompilers are strong; obfuscators target names and flow |
| Scripts and bundles | Packed JavaScript, Lua, shell | Unpack the bundle first; the loader is rarely the logic |

- Cross-platform rule: the workflow is constant, but calling conventions are not.
- Always confirm the calling convention before interpreting argument registers or stack slots.
- Endianness errors corrupt every multi-byte value; verify with a known constant early.
- Word-size assumptions break structure recovery; confirm pointer size from the header.
- When moving a sample between analysts, include architecture and endianness in the handover note.
- Emulation is usually the safest way to run a foreign-architecture sample at all.
- Record the exact runtime or loader version used; behaviour can depend on it.
- Stripped binaries demand more from cross-references and string references; plan time accordingly.
- Symbol-rich binaries should still be verified: symbols can be stale, misleading, or planted.
- Language-specific idioms (exceptions, coroutines, deferred calls) distort naive control-flow reading.
- Managed and native mixed targets need a boundary map: which layer decides, which layer merely calls.
- Rebuilding a behaviour model means restating the program as inputs, transforms, and decisions.
- A model is rebuilt iteratively: draft from static reading, correct it with dynamic evidence, repeat.
- The final model should predict behaviour on a new input before that input is ever run.
- Test the prediction; a model that cannot predict is a summary, not a model.
- Keep the model in the report even when the task only asked for one small answer.
- Future questions about the same target are answered from the model, not from memory.


### Format identification in depth

Trust magic bytes and header fields, never the extension. The first bytes and the fields that follow decide the loader settings, the disassembler processor, and the endianness for everything downstream.

| Format | Magic / signature | Header fields that matter first | Structural units | Typical entry-point story |
|---|---|---|---|---|
| ELF (Linux, BSD, embedded Linux, Android native) | 7F 45 4C 46 (\x7fELF) | EI_CLASS (32/64-bit), EI_DATA (endianness), e_machine (architecture), e_type (EXEC/DYN/REL), e_entry | Program headers (segments, loader view) and section headers (linker view: .text, .rodata, .data, .bss, PLT/GOT) | e_entry points to a start routine that sets up and calls the initialisation path and then main; PIE (ET_DYN) needs a load base |
| PE (Windows) | 4D 5A (MZ) at offset 0, then 50 45 00 00 (PE\0\0) at the offset stored in e_lfanew | Machine (architecture), Characteristics, AddressOfEntryPoint, ImageBase, subsystem | Sections (.text, .rdata, .data, .rsrc, .reloc), import directory / IAT, export directory, resources, TLS directory | Entry point runs after the loader maps imports; TLS callbacks, if present, execute before the main entry point and are a classic early-code hiding place |
| Mach-O (macOS, iOS) | FE ED FA CE / FE ED FA CF (32/64-bit, host order), CA FE BA BE for a universal (fat) archive of slices | cpu type/subtype, file type, load commands | Load commands replace a section table: segments/sections, LC_SYMTAB, LC_DYSYMTAB, code-signature load command | Universal binaries must be sliced first; entry comes from LC_MAIN or LC_UNIXTHREAD; signing and entitlements gate execution on Apple platforms |
| Raw firmware image | No reliable magic; may contain nested signatures (compressed kernel, filesystem such as Squashfs/JFFS2, individual ELF files) | Inferred: architecture, load/base address, endianness - none are given | Whatever the extraction recovers; a bare-metal image may be one flat code blob with a vector table | Linux-class firmware yields a filesystem of ordinary ELF files; bare-metal firmware starts at a reset vector whose address must be deduced |
| .NET assembly | A PE whose CLI header and metadata streams are present | Metadata tables, #Strings/#US heaps, assembly references | Types and methods in metadata; IL in method bodies | Decompilers recover near-source; obfuscators attack names and control flow rather than the metadata model itself |
| JVM class / JAR | CA FE BA BE per class; JAR is a ZIP (50 4B 03 04) | Class-file version, constant pool | Methods as bytecode with rich type metadata | Bytecode decompilation is strong; native JNI libraries return to the ELF/Mach-O path |
| Python bytecode | Version-specific magic per CPython release in .pyc files | Magic identifies the exact interpreter version | Code objects, constants, names | Match the decompiler/unmarshalling tooling to the exact version or output degrades sharply |
| WebAssembly | 00 61 73 6D (\0asm) plus version | Module sections: type, import, function, memory, export, code | Linear memory, explicit imports/exports, structured control flow (no arbitrary jumps) | Validation and structured flow make CFG recovery unusually clean; data flow runs through linear memory |
| Scripts and bundles (JS, Lua, shell) | Shebang or bundle headers; often minified/packed text | Bundle format, source maps if present | The loader/bootstrap is usually small; the payload is encoded or compressed data inside it | Unpack the bundle first; analysing the bootstrap as if it were the logic is the standard beginner error |

ELF reading order that pays: header, then program headers (what will be mapped, with which permissions), then dynamic section (needed libraries, init functions), then section headers for analyst convenience. A writable-plus-executable segment, an entry point inside a non-standard section, or a section/segment mismatch is a triage finding in itself.

PE reading order that pays: DOS header only to find e_lfanew, NT headers for architecture and entry, section table with permissions and entropy per section, import directory for capability, TLS directory for early callbacks, resources for embedded payloads and manifests. Rich header and timestamp metadata can suggest a toolchain but are easily forged - treat them as hints, never as identity proof.

Mach-O reading order that pays: confirm thin vs universal, select the slice for the target architecture, walk load commands for segments and the code-signature blob, and note the library load commands (the Mach-O analogue of imports) before opening the disassembly.

### Entropy and packing assessment

Entropy here is Shannon entropy over byte values, from 0 (constant bytes) to 8 bits per byte (indistinguishable from random). It is a triage signal with known false friends, not a verdict.

| Observed pattern | Likely meaning | Confirming check | False friend |
|---|---|---|---|
| Whole main section above roughly 7.2 bits/byte, few strings, tiny import set | Packed or encrypted payload with a small unpacking stub | Look for the stub pattern: writes to its own region, a protection change to executable, then a jump into the written region | A legitimately compressed installer or a binary that is mostly embedded media |
| One high-entropy region among normal code sections | An embedded encrypted/compressed blob, resource, or payload | Check what code references that region and whether a decoding routine feeds on it | Embedded images, fonts, or a compressed update package carried as data |
| Uniformly moderate entropy, normal imports and strings | Ordinary compiled code | Proceed with normal static analysis | A lightly obfuscated target can still hide its key logic; entropy does not clear a binary |
| Entropy cliff inside one section | Boundary between code and an appended or embedded payload | Align the cliff offset with section data and xrefs; carve and triage the tail separately | Compiler-emitted jump tables and constant pools create smaller, local cliffs |
| Low entropy with long repeated patterns in a supposed payload | Encoding rather than encryption (for example Base64 or hex text), or a sparse structure | Try the encoding decode offline before assuming a cipher | Treating an encoding as encryption wastes the dynamic phase |

Packer identification discipline: known packer signatures (section names, stub byte patterns, tools such as Detect It Easy) name a hypothesis. Confirm by behaviour - the stub must actually unpack - because section names are trivially faked, and because a commercial protector and a simple runtime packer demand completely different effort budgets. Record the packer claim with its evidence class (signature only, stub observed, unpacking observed) in the notes.

### Static analysis craft

#### Disassembly strategies

| Strategy | How it walks code | Strength | Known miss |
|---|---|---|---|
| Linear sweep | Decode sequentially from a start offset | Fast, complete coverage of a region | Inline data (jump tables, literal pools, alignment) decodes as nonsense instructions and can desynchronise the sweep |
| Recursive descent | Follow control flow from known entry points, decoding only reached code | Separates code from data and builds a true CFG | Targets computed at runtime (indirect jumps, function pointers, vtables) are missed until resolved statically or dynamically |
| Hybrid with analyst seeds | Recursive descent plus analyst-supplied targets from xrefs, vtables, and dynamic traces | The working norm in mature tools (Ghidra, IDA, Binary Ninja all allow seeding and manual definition) | Quality depends on the analyst noticing the missed region; an unexplored gap in the function list is the tell |

#### CFG recovery and reading

| CFG situation | Recognition cue | Reading method |
|---|---|---|
| Normal structured code | Blocks map cleanly to if/while/for shapes in the decompiler | Read the decompiler, verify branch conditions in disassembly |
| Switch / jump table | One block dispatches through an indexed table to many small blocks | Recover the table bounds and targets; each case is a separate small reading task |
| Flattened control flow | One dominant dispatcher block, a state variable set at the end of every real block, real blocks all returning to the dispatcher | Recover the state machine: log or statically map state values to blocks, then re-thread the true order; dynamic state tracing is usually faster than pure static recovery |
| Opaque predicates | A branch whose condition is provably always one way, guarding junk on the dead side | Prove constancy (algebra or a solver on the predicate), prune the dead side from the model, and note the proof |
| Tail calls and shared epilogues | Many functions converge on one block that is not a real merge | Do not model the shared tail as shared logic; it is a compiler artefact |
| Exception / cleanup paths | Blocks reachable only via unwind metadata, landing pads, or SEH handlers | Read them separately; they distort naive reachability and function-size rankings |

#### Data-flow tracking discipline

1. Name the source (the exact read, parse, or receive that introduces the value), every transform in order, and the sink (comparison, branch, memory write, API argument).
2. Track width and signedness at every step; a value tracked as an abstract number while the code truncates it to 8 bits or sign-extends it will produce a wrong model at the comparison.
3. Distinguish direct flows (assignments, arithmetic) from implicit flows (a value copied through memory, spilled to the stack, or passed through a helper) - implicit flows are where manual tracking silently loses the value.
4. When a helper sits on the path, decide deliberately: model the helper, hook it dynamically, or treat it as a known library idiom - and record the choice, because the model's confidence inherits it.
5. For taint-style questions (can untrusted input reach a dangerous sink), work backwards from the sink as well as forwards from the source; meeting in the middle is faster and the meeting point is strong report evidence.

#### Type and structure recovery concepts

| Signal in the code | Type conclusion it supports | Confidence note |
|---|---|---|
| Consistent accesses at base+0x00 (4 bytes), base+0x04 (pointer), base+0x0C (2 bytes) across many functions | A struct layout hypothesis with those fields and sizes | Strength grows with the number of independent functions agreeing; one function proves little |
| An access size changing for the same offset in different functions | A union, a mis-typed decompiler guess, or two different structs sharing a base | Stop and resolve before propagating the type; a wrong struct poisons every function that uses it |
| Array stride (same access pattern repeated at base + i*N) | An array of N-sized elements; N is the element size hypothesis | Check the loop bound and index scaling to confirm N |
| A pointer field repeatedly dereferenced and then offset | A nested struct or a linked structure; follow one level at a time | Name the nested type only after its own access pattern is read |
| Float/double instructions (SSE, NEON, FPU) on a value the decompiler typed as integer | The decompiler's type is wrong; retype and re-read | Decompiler type propagation errors are common around unions and reused registers |
| Known library/API argument types at a call boundary | Anchor types that propagate backwards into the calling function | The most reliable recovery seed: start typing at API boundaries and work inward |

Decompiler pipeline, honestly stated: modern decompilers (Ghidra's P-code, Hex-Rays microcode, Binary Ninja's IL family) lift machine code to an intermediate representation, convert to SSA form, run data-flow and type-propagation passes, and structure the result as C-like code. Every stage can err - a wrong function boundary, a missed indirect target, or a bad type guess propagates into readable, confident, wrong C. That is why the standing rule exists: verify any load-bearing decompiled claim in disassembly or dynamically.

### Adversary grounding

Adversaries and commercial protectors actively work against this workflow, and ATT&CK names the pattern: Obfuscated Files or Information (T1027), including Software Packing (T1027.002) and Steganography/encoding variants; Deobfuscate/Decode Files or Information (T1140), where the payload decodes itself only at runtime; Virtualization/Sandbox Evasion (T1497), including time-based and environment checks that defeat naive dynamic runs; and Reflective Code Loading (T1620) and Process Injection (T1055) for code that never exists as a clean file image. The practical consequence for the analyst is procedural, not theatrical: expect the artefact to lie about its format, hide its imports, decode its strings late, and behave differently under observation - and design the workflow so each lie is caught by a different evidence class (headers vs behaviour, static claim vs dynamic trace). Protector research and conference work on control-flow flattening, mixed boolean-arithmetic expressions, and virtualization-based obfuscation (custom VM protectors that translate native code into proprietary bytecode) define the hard end of this spectrum; against a virtualizing protector the correct Foundations-level decision is to analyse at the VM boundary - inputs, outputs, and handler semantics - rather than to attempt a full lift in a first engagement, and to report that scoping honestly.


### Dynamic analysis craft

#### Debugger strategy

| Situation | Strategy | Why |
|---|---|---|
| First run of an unknown native target | Break at the entry point, then at the path to main / the first input handler; observe, do not yet patch | Establishes the real execution skeleton before any assumption hardens |
| Validator or comparison question | Break at the final comparison with a correctly sized test input already supplied | Both operands are fully populated only when the input path has run completely |
| Packed or self-modifying target | Break on the memory-protection change and on the first execution in the written region; dump there | The dump must be taken after unpacking and after imports/relocations resolve, not at process start |
| Anti-debug target | Identify each check statically first; choose per check: satisfy the environment, patch the working copy, or switch to emulation/instrumentation | Blindly stepping into an unmapped check produces behaviour that is an artefact of the debugger, not of the program |
| Multi-threaded target | Break with thread conditions or follow the thread that owns the input surface; log thread IDs in every note | A breakpoint hit on the wrong thread produces confident nonsense |
| Crash explanation | Reproduce under the debugger, record the faulting instruction, the address calculation that produced the bad pointer, and the input that drove it | A crash address without its provenance is not an explanation |

#### Tracing choices

| Trace type | Granularity | Cost | Best question it answers |
|---|---|---|---|
| System-call trace (strace-class on Linux, API monitoring on Windows) | OS boundary events | Low | What does the program do to the system: files, network, processes, registry |
| Library-call trace (ltrace-class) | Shared-library calls and returns | Low | Which library capabilities are actually exercised, with arguments |
| Instruction trace / record | Every instruction in a range | Very high; huge output | Exact path through a small, hot, obfuscated routine |
| Coverage trace (basic-block hits) | Which blocks executed | Moderate | Which code a given input reaches; differential coverage between two inputs |
| Hook log (instrumentation) | Chosen functions only, with arguments/returns | Low to moderate | Values at semantic boundaries: decoded strings, derived keys, comparison operands |

#### Instrumentation decision matrix - Frida vs DBI vs emulation vs debugger

| Approach | Mechanism (real tool classes) | Fidelity | Visibility to the target | Setup cost | Choose it when |
|---|---|---|---|---|---|
| Native debugger (GDB, WinDbg, x64dbg, LLDB class) | OS debug API / ptrace, breakpoints and watchpoints | Native and exact | High: debug registers, timing, and debug ports are all detectable | Low | Interactive exploration, crash work, and comparison breakpoints on a cooperative target |
| Dynamic instrumentation - injection (Frida class) | Injected agent plus JavaScript hooks on functions, with Interceptor/Stalker-style capabilities | Native execution, real environment | Moderate to high: an injected agent and modified code pages can be found by a target that looks | Low to moderate | Fast semantic hooking on a live process, mobile/native targets, and argument/return logging without recompiling anything |
| Dynamic binary instrumentation - JIT DBI (Pin, DynamoRIO class) | All code is translated and instrumented as it runs, no injection into original code pages in the same way | Native semantics, slower; code cache changes timing and addresses | Moderate: translation artefacts and timing are detectable | Moderate | Whole-program instruction/block tracing and custom analyses that must see every instruction |
| CPU emulation of a code region (Unicorn class) | Emulate one function or blob with analyst-supplied memory and registers | Exact for the region if the environment is modelled correctly | None: the target never runs on a real CPU | Moderate to high: every input, pointer, and dependency must be supplied | Calling a hardened routine for its output, unpacking a decoder offline, or running foreign-architecture snippets |
| Full-system / user-mode emulation (QEMU, Qiling class) | Emulate the CPU plus, for Qiling-style frameworks, OS syscalls and environment | Good and improving with stub quality; missing devices/syscalls stall execution | None on the host; the guest may detect emulator artefacts | High | Foreign-architecture binaries, firmware userland, and hostile targets that must not run natively |
| Symbolic / concolic execution (angr class) | Execute with symbolic variables over a lifted IR (VEX), solving path constraints with an SMT solver (Z3 class) | Modelled, not real: library and environment behaviour come from summaries (SimProcedures) | Not applicable - the target does not run | High | Bounded path questions: find an input that reaches this address in this function |

Decision shortcuts that hold up: need values from the real environment, fast - instrument (Frida class). Need every instruction - DBI or a trace. Need the target never to run - emulate. Need an input that satisfies a branchy check - symbolic, bounded. Need to understand, not just obtain - debugger plus static reading, because the fast methods produce answers without a model.

### Symbolic execution, honestly scoped

What angr-class tooling genuinely does well: exploring a bounded validator or parser function, solving for an input that reaches a named success address while avoiding named failure addresses, handling many architectures through one IR, and replacing heavy library calls with summaries so exploration stays finite. These are real, routinely demonstrated capabilities on CTF and crackme-scale targets.

| Limit | Why it happens | Mitigation that actually helps | When to stop and switch methods |
|---|---|---|---|
| Path explosion | Every symbolic branch doubles states; loops over symbolic bounds explode combinatorially | Bound loops, concretise irrelevant inputs, use avoid-addresses, merge states where precision allows | The state count grows for an hour with no target progress: switch to concolic execution from a concrete seed input, or to manual model-plus-solver |
| Environment modelling gaps | Syscalls, files, time, randomness, and threads are summaries, not reality | Hook or summarise only what the target function actually touches; verify the final input concretely | The function's behaviour depends on live environment state the summary cannot represent |
| Solver hardness | Non-linear arithmetic, hash functions, and cryptographic rounds are not invertible by an SMT solver in useful time | Do not symbolically execute through a hash or cipher; hook it, treat it as an oracle, or reverse it as a transform instead | Any design that requires the solver to invert a real hash is dead on arrival - say so in the report |
| Memory modelling blow-up | Symbolic pointers and unbounded symbolic reads create enormous constraint sets | Concretise indices and lengths where the question allows | The question needs one concrete path, not the whole space: use directed concolic execution |
| Summary (SimProcedure) error | A library summary that differs from the real function silently corrupts every downstream state | Verify solver outputs on the real target, always; distrust any result that was never run | A solver answer that fails concretely is evidence about the summary or the model, not about the target |

Standing rule: a symbolic result is a candidate, and the concrete run on the unmodified target is the verdict. Report both, or report the candidate as unverified.

### Patching methodology

Patching is an experiment on a working copy, performed to learn what downstream code does or to prove that a named check is the deciding check. It is not a substitute for understanding, and a patched pass is never reported as the target's real behaviour.

| Step | Discipline |
|---|---|
| State the hypothesis first | Write which check the patch tests and what observation would confirm or refute it, before changing any byte |
| Patch the copy only | The original artefact's hash must remain the one in the intake record; patched copies get their own hashes and names |
| Prefer the smallest change | Flip the deciding conditional or NOP the single call; a large patch destroys the experiment's interpretability |
| Account for integrity checks first | Search for self-hashing or signature checks before patching; a patch that trips an integrity check measures the integrity check, not the target logic |
| Fix up addresses honestly | Byte patches at file offsets vs virtual addresses differ by section mapping; record both the file offset and the virtual address of every change |
| Observe downstream, then discard | The value of the patch is the downstream observation (what the success path does); record it, then return to the unpatched target for any further claim |
| Document byte-exactly | Original bytes, new bytes, offset, reason, and the run that used the patched copy - all in the case notes |
| Never redistribute silently | A patched artefact leaving the case folder is a deliverable decision governed by scope and licence, not an analyst convenience |

Common patch targets, with their traps: conditional jumps (inverting vs forcing - forcing a jump the other way may skip necessary setup on the taken path); return-value edits (clean for API-style checks, misleading when the caller also uses the value as data); string or constant edits (useful for format experiments, dangerous because the constant may be shared); and NOP-ing a call (removes side effects the later code may depend on - prefer a stub that returns the expected value with the expected side effects).

### Cross-platform and cross-architecture notes

#### Calling conventions and reading frames

| Architecture | Argument passing (integer/pointer, in order) | Return value | Notes that change reading |
|---|---|---|---|
| x86-64 System V (Linux, macOS) | RDI, RSI, RDX, RCX, R8, R9, then stack | RAX (and RDX for wide returns) | Red zone below RSP; stack must be 16-byte aligned at calls; variadic functions need AL set |
| x86-64 Windows (Microsoft x64) | RCX, RDX, R8, R9, then stack, with 32 bytes of shadow space always reserved | RAX | The shadow space and different register order are the top cause of misread arguments when moving between Linux and Windows targets |
| x86 32-bit (cdecl, typical) | All arguments on the stack, caller cleans up | EAX | Other conventions (stdcall callee-clean, fastcall registers) exist per function; confirm per target, not per file |
| AArch64 (ARM64, AAPCS64) | X0-X7, then stack | X0 | Link register X30 holds the return address (it is not pushed by a call instruction); leaf functions may never store it |
| ARM 32-bit (AAPCS) | R0-R3, then stack | R0 | LR holds the return address; Thumb interworking means the low bit of an address encodes instruction set state, not a different address |
| MIPS (o32, common in embedded Linux) | $a0-$a3, then stack, with a 16-byte argument area | $v0 | Branch delay slots: the instruction after a branch executes before the branch takes effect - misreading this inverts logic; $t9 holds the called function's address for PIC calls |
| RISC-V (standard calling convention) | a0-a7, then stack | a0 (and a1) | Return address in ra; compressed (RVC) 16-bit instructions mix freely with 32-bit ones, so alignment assumptions from other architectures fail |

Endianness and word-size checks that must happen at triage: confirm endianness from the header (ELF EI_DATA, Mach-O magic variant) and verify it against a known multi-byte constant in the data; confirm pointer size from the class field, because every struct offset and stack-slot calculation inherits it; and on MIPS and older ARM firmware, confirm the exact ABI variant, since the same instruction set with a different ABI passes arguments differently.

#### Platform reading notes

| Platform | Loader/runtime fact that affects analysis | Analyst consequence |
|---|---|---|
| Linux ELF | PLT/GOT lazy binding means the first call to a library function goes through the resolver | A GOT address read before the first call does not yet hold the library address; dynamic traces must be read with binding timing in mind |
| Windows PE | The IAT is populated by the loader before entry; TLS callbacks run before the entry point | Early malicious or protective logic may already have run before an entry-point breakpoint fires |
| macOS / iOS Mach-O | Code signing, entitlements, and the dyld shared cache shape what can run and where libraries live | Execution may require a matched jailbroken/test environment or emulation; library code may come from the shared cache, not a standalone file |
| Android native | ELF shared objects are called through JNI from a managed layer; the Java/Kotlin side often decides and the native side computes | Analyse both layers and map the JNI boundary explicitly; the deciding check may be in either |
| Bare-metal firmware | No loader, no syscalls; code talks to memory-mapped peripherals at fixed addresses | Addresses that look like data are often peripheral registers; identify the chip memory map before modelling those accesses as memory bugs |


### Firmware and embedded entry points

Firmware work splits into two fundamentally different targets, and confusing them wastes the whole engagement.

| Class | What the image contains | Entry method | Then what |
|---|---|---|---|
| Linux-class firmware (routers, cameras, appliances) | A bootloader, a compressed kernel, and a filesystem image (commonly Squashfs, JFFS2, UBIFS, or a cpio archive) holding ordinary ELF binaries and scripts | Signature-scan and extract (binwalk-class tooling), unpack the filesystem, then triage the binaries inside with this file's normal workflow | The interesting targets are usually the web server, update handler, and custom daemons; check architecture and endianness per binary - a single image can mix them |
| Bare-metal firmware (microcontrollers, DSPs, basebands) | One flat blob, no filesystem, no ELF header, no operating system | Identify the chip, recover the load/base address, and locate the reset vector or vector table | Analysis is register-and-peripheral work; there is no main until the analyst names the initialisation path |

Base-address recovery for raw images, in the order to try it:

| Method | How it works | When it is decisive |
|---|---|---|
| Vector-table reading (ARM Cortex-M class) | The image starts with an initial stack-pointer value (pointing into RAM) followed by reset and exception vectors (pointing into flash, low bit set for Thumb) | The vectors' common high bits reveal the flash base directly |
| Pointer clustering | Histogram the high bits of values that look like absolute pointers; the modal region is where the image believes it lives | Works on most flat images with enough absolute addressing |
| Datasheet / memory map | The chip vendor documents where flash and RAM are mapped (for example STM32 flash at 0x08000000) | Identify the silicon first and the address is a lookup, not a puzzle |
| String-reference sanity check | Load at a candidate base and check whether strings visible in the raw bytes become referenced by code | A wrong base produces coherent-looking disassembly with zero string xrefs - the classic wrong-base tell |

Embedded-specific analysis notes: stripped firmware binaries frequently statically link their C library, so function-identification signatures (FLIRT / Function ID class) are the difference between reading application logic and drowning in library code; update images may be signed or encrypted, in which case the update handler on the device - not the image - is the productive target; hardware interaction (UART/JTAG/SWD) belongs to a hardware engagement and its own authorization, and a firmware file alone never authorizes touching a physical device; and emulation of a single extracted binary (QEMU user-mode with the firmware's own root filesystem as the sysroot) is usually the fastest dynamic path, with missing devices and NVRAM access stubbed deliberately and logged.

### Extended CTF and challenge pattern catalogue

The earlier CTF table covers the common validator shapes. These additional patterns recur across challenge sets and crackme collections; each entry names the tell and the fastest reliable route, and every route ends with verification on the real target.

| Pattern | Telltale signs | Fastest reliable route |
|---|---|---|
| Serial derived from a name or machine value | The validator reads a username, volume serial, or date before the check | Model the derivation as a function of that input; the answer is per-input, not a single string |
| Time-bombed or date-gated logic | Date/time APIs feed a comparison before the real logic | Read the date comparison statically; test dynamically with the sandbox clock set deliberately, and record the clock used |
| Self-checksumming binary | A routine hashes a code region before the validator runs | Locate the checksum before patching anything; solve by understanding or by satisfying the check, in that order |
| Multistage loader | A small first stage decodes or downloads the real challenge logic | Analyse each stage as its own artefact with its own hash; the stage boundary is a case-folder boundary |
| Fork / parent-child split | The deciding check runs in a child process while the parent prints the result | Follow children in the debugger or instrument both processes; a parent-only trace will never show the check |
| Signal- or exception-based control flow | Intentional faults (divide by zero, invalid access) transfer control to handlers that continue the logic | Map the handler registration first; single-stepping without that map reads as random crashes |
| Floating-point validator | SSE/NEON arithmetic and float comparisons decide the result | Track exact float semantics; integer approximations of the model will disagree at the comparison |
| Bitwise / MBA-obfuscated check | Long chains of AND/OR/XOR/NOT with no obvious constants | Simplify algebraically or with a solver over the expression; verify the simplification on random concrete inputs before trusting it |
| Language-runtime challenge (Go) | Large static binary, goroutine and channel idioms, runtime strings and type metadata survive | Use the runtime metadata: recovered type and function-name information is unusually rich in Go binaries; model channels/goroutines as concurrency, not as ordinary calls |
| Language-runtime challenge (Rust) | Panic strings carry source paths, monomorphised generics bloat the function list, trait dispatch is indirect | Anchor on panic strings and string xrefs; expect many near-duplicate generic instantiations and rank by xref, not by size |
| Unity / IL2CPP-style managed-native mix | A managed metadata file plus a native library holding the compiled game/application logic | Recover the metadata-to-native mapping first; without it the native code is anonymous, with it the native functions are named |
| License file or activation blob parser | A file parser feeds structured fields into signature or checksum verification | Recover the file format from the parser (offsets, lengths, magic) before attacking the cryptography; most failures are format errors, not crypto errors |
| Network protocol challenge | The binary speaks first: a handshake, framing, and a checksum or MAC per message | Recover framing from the send/receive code, implement a small client, and let the real target grade each hypothesis |
| Hidden flag in a decoded resource | A resource or asset decodes at runtime into the checked value | Break after the decode, dump the decoded buffer, and still verify by running the unmodified target with the recovered value |

### Documentation and behaviour-model writing

The behaviour model is the deliverable that outlives the session. Write it so a second analyst can predict the target's behaviour on an input neither of you has tried.

| Model element | Content standard | Example phrasing discipline |
|---|---|---|
| Inputs | Every input surface with format, length limits, and the exact inputs used in dynamic work | Name the input, not "some input": the model must be testable |
| Transforms | Each transform in execution order, with direction, width, and signedness | State transform(input) compared against stored, or input compared against transform(stored) - never leave direction implicit |
| Decisions | Every branch that changes observable behaviour, with the condition in plain language and its address | One decision per line; compound conditions are split |
| Outputs and side effects | Files, network, exit codes, displayed text, and state changes, each tied to the decision that produces it | Side effects are findings, not afterthoughts |
| Constants and tables | Magic numbers, lookup tables, and embedded blobs with their role in the model | A constant without a role is listed under unknowns, not silently dropped |
| Anti-analysis catalogue | Each check, its location, its trigger, and the handling chosen | State the deviation from stock behaviour that every bypass introduces |
| Unknowns | What was not checked, why, and the cheapest resolving test | An unknowns list is mandatory; an empty one is a claim that needs defending |
| Reproduction pack | Hashes, tool versions, scripts, hook code, solver scripts, and the inputs for every dynamic claim | If it is not in the pack, the claim it supports is downgraded to inferred |

Writing discipline: keep three vocabularies separate in the notes and the report - observation (what a trace, dump, or listing shows), inference (what the observation suggests), and speculation (what might be true and is listed only under unknowns). Rename functions and variables in the analysis database as understanding grows, but keep a naming log that records the evidence for each significant rename, because a confident early rename silently becomes a false fact for every later reader, including the author.

### Tool selection verdicts by question type

| Question | First tool class | Verdict and reason |
|---|---|---|
| What is this file? | File/header utilities plus a signature scanner | Fastest and safest; a disassembler is wasted until format and architecture are known |
| Is it packed? | Entropy measurement plus section/segment permissions plus import inspection | The three signals together decide; any one alone misleads |
| What can it do? | Import analysis plus capability matching (capa-class) plus strings clustering | Capability is read from the boundary (imports, APIs) faster than from internal logic |
| Where is the validator? | String and import xrefs ranked by the task question | Anchored search beats linear reading on any non-trivial target |
| What does this function really compute? | Disassembly and decompilation side by side, with a debugger confirm on one concrete input | The two-view rule exists because each view has a characteristic error the other catches |
| What input passes this check? | Manual model plus a constraint solver for the arithmetic; symbolic execution if the check is branchy and bounded | Solver on a hand model is more predictable than whole-function symbolic execution when the model is small |
| What does it do at runtime? | Syscall/library tracing first, debugger second, hooks third | Cheapest observation that answers the question wins; deep tooling first is how sessions stall |
| How do two builds differ? | Binary diffing (graph-based: BinDiff / Ghidra Version Tracking class) after independent triage of both | Graph matching isolates semantic change; byte diffing drowns in compiler noise |
| What is in this firmware? | Extraction (binwalk-class) then per-binary triage | Never analyse the container when the payload is extractable |
| Can I call this hardened routine without understanding it? | Emulation of the region (Unicorn class) or live instrumentation RPC (Frida class) | Output-without-understanding is a legitimate, explicitly scoped outcome; report it as such, not as a behaviour model |

Toolchain honesty notes: Ghidra is the default free, full-capability static platform (disassembler, P-code decompiler, scripting, version tracking) and is sufficient for the whole Foundations workflow; IDA Pro with Hex-Rays and Binary Ninja are commercial alternatives whose decompilers and databases some teams prefer - the method in this file is tool-independent and transfers between them; radare2/Rizin with Cutter provides a scriptable open-source alternative whose CLI suits batch triage; capa, Detect It Easy, FLOSS-class string extraction, and binwalk are triage specialists, not analysis platforms; Frida is the default dynamic-instrumentation choice across desktop and mobile; angr is the reference symbolic-execution framework and Z3 the reference SMT solver beneath most such tooling; Unicorn (CPU emulation), QEMU (system/user emulation), and Qiling (emulation with OS-layer modelling) cover the emulation spectrum. Naming a tool in a report requires its version, because decompiler output and analysis results vary between releases.


### Managed and interpreted targets in depth

| Runtime | What survives compilation | Primary recovery route | Obfuscation that actually appears |
|---|---|---|---|
| .NET (C#, F#) | Full metadata: type and method names, signatures, string heaps, unless obfuscated | IL decompilation to near-source (dnSpy / ILSpy class); then native workflow only for P/Invoke or native libraries | Name obfuscation, control-flow obfuscation, string encryption, and packer-style assembly loading (ConfuserEx lineage) |
| JVM (Java, Kotlin) | Class files with constant pools, signatures, and often line metadata | Bytecode decompilation (CFR / FernFlower / Procyon class); JNI libraries return to the native workflow | Name and string obfuscation; the bytecode structure itself remains highly regular |
| CPython | .pyc code objects with constants and names; source often recoverable for older versions | Version-matched unmarshalling and decompilation; newer CPython versions resist generic decompilers and may need bytecode-level reading | Bytecode is usually shipped unobfuscated; the protection, when any, is in packaging (frozen bundles) rather than the code objects |
| Go (native) | Runtime type metadata, function names in the pclntab (unless stripped with extra tooling), module paths | Runtime-aware recovery in the disassembler; string and type recovery from the runtime structures | Stripping and garbling tools exist, but a default Go build is one of the most information-rich native targets |
| Rust (native) | Panic messages with source file paths and line numbers, mangled symbols encoding rich type information | Demangling plus panic-string anchoring; expect heavy inlining and monomorphisation | Little deliberate obfuscation in ordinary targets; the difficulty is volume and inlining, not concealment |
| WebAssembly | Typed modules with explicit imports/exports and structured control flow; names section when present | Wasm decompilation and text format (WAT) reading; data flow through linear memory | Minification and name stripping; the structured format limits how much flow obfuscation is possible |

Boundary rule for mixed targets: draw the layer map before deep work - which layer receives input, which layer decides, which layer merely calls across the boundary (JNI, P/Invoke, FFI, Wasm imports). Most mixed-target confusion is a boundary error: the analyst reverses the computing layer exhaustively while the deciding comparison sits in the calling layer, or the reverse.

### Binary diffing in depth

| Granularity | What is compared | Signal quality | Use it for |
|---|---|---|---|
| Bytes | Raw file bytes | Poor alone: one recompilation changes everything | Confirming a known small patch at a known offset |
| Functions by hash | Exact instruction sequences per function | Good for unchanged functions; brittle to any edit | Eliminating the unchanged majority quickly |
| Basic blocks and CFG shape | Block counts, edges, cyclomatic complexity, call-graph position | Robust to register reallocation and small edits | Matching functions between builds (BinDiff / Ghidra Version Tracking correlators work at this level) |
| Constants and string references | Which functions reference which constants and strings | Strong semantic anchor | Confirming a graph match is the same logic, not a look-alike |
| Data flow and semantics | What a function computes, independent of shape | Strongest and most expensive | The final verdict on the few candidate functions the cheaper levels isolate |

Patch-diffing discipline (1-day analysis): triage both builds independently first, diff second, and read the changed functions in full - a diff tells you where the change is, never what it means. Compiler or toolchain version changes between builds create structural noise across the whole binary; when that is detected, diff at the semantic level only and say so in the report. A security patch usually changes little: input validation, a bounds check, an allocation size, or a state transition - expect the decisive change to be small and surrounded by unchanged logic that supplies its context.

### Anti-analysis catalogue - extended mechanisms

| Mechanism class | Concrete mechanisms (documented) | Detection cue for the analyst | Handling menu |
|---|---|---|---|
| Debugger presence | Debug-flag reads (PEB BeingDebugged on Windows, tracer PID in status on Linux), debug-register inspection, INT3 / trap-flag tricks, timing a short block | Behaviour diverges only under a debugger; static search finds the flag/API checks | Satisfy (environment), patch the working copy, use DBI/emulation that does not present the same surface, or analyse statically |
| Self-debugging | The process attaches to itself (ptrace) so an external debugger cannot | Debugger attach fails as already-traced while the process runs normally alone | Emulation, DBI, or kernel-level approaches within scope; often static analysis is simply faster |
| Virtualisation / sandbox detection | CPU and device fingerprints, known VM MAC or disk names, low resource counts, absence of user artefacts, hypervisor timing | Refusal or decoy behaviour only in the sandbox; environment probes cluster near startup | Make the sandbox resemble the expected environment within scope, or satisfy individual checks once catalogued |
| Timing checks | Two timestamp reads around a block compared against a threshold; sleep-skipping detection | Behaviour depends on run speed; single-stepping changes outcomes | Run at full speed to the breakpoint of interest; hook the time source on the working setup when justified |
| Integrity checks | Hash or checksum of code sections compared to a stored value; signature verification of own image | Patching or hooking triggers a failure path disconnected from the patched logic | Locate before patching; include the check in the patch plan or satisfy it by patching the expected value on the copy, documented |
| String and import hiding | Runtime string decoding, hash-based import resolution walking export tables | Few static strings/imports; a resolver loop and decoder stubs near startup | Break or hook after resolution/decoding and dump the resolved tables; analyse the dumped state |
| Control-flow virtualisation | Native code translated to a custom bytecode interpreted by an embedded VM (commercial protector class) | A fetch-decode-execute dispatcher dominates; the original functions disappear into bytecode | Analyse at the VM boundary first (inputs, outputs, handler semantics); a full devirtualisation is a specialist project, not a Foundations task - scope and report accordingly |
| Environment keying | Decryption key derived from a target-specific value (hostname, file presence, domain) so the payload only opens on the intended host | The sample is inert everywhere except one environment; a key-derivation routine reads environment values | Identify the keying inputs statically; reproduce them in the sandbox only within scope, or analyse the encrypted stage as a documented unknown |

### Fuzzing-assisted and differential techniques as RE aids

These are understanding techniques, not exploitation: they answer behavioural questions about a target whose logic is too large or too branchy to read exhaustively.

| Technique | RE question it answers | Method in brief | Limit |
|---|---|---|---|
| Coverage-guided differential running | Which input bytes influence which branch or output byte | Vary one byte at a time, record coverage or output deltas | Timing, randomness, and state between runs can mask deterministic differences; reset state per run |
| Snapshot fuzzing for a parser model | What input grammar does this parser accept before it errors | Feed structured mutations, log the deepest error or the first accepting path | Acceptance depth is a proxy for grammar, not the grammar itself; confirm by static reading of the parser states found |
| Crash triage as behaviour evidence | Where does malformed input first break the program's assumptions | Reproduce the crash under a debugger and read the faulting computation back to its input source | A crash proves a broken assumption at that point, not exploitability - keep the claim at that level |
| Oracle use of the real target | Does my recovered model agree with the target on new inputs | Generate inputs from the model, run the unmodified target, compare predictions | The strongest verification in this file; a model that survives oracle testing on fresh inputs earns the proven label |


### Reading compiler idioms - pattern recognition that speeds static work

| Idiom in the disassembly | What the compiler emitted | Reading shortcut |
|---|---|---|
| A multiplication by a constant where a division was expected (for example multiply by a magic number, then shift) | Division by a constant compiled to multiply-high and shift | Recognise it as division; do not model it as a mysterious transform - the magic constant identifies the divisor |
| A sequence of shifts and additions replacing a multiplication | Strength reduction for a small constant multiplier | Fold it back to the multiplication in the model |
| Switch lowered to a jump table, a bit-test sequence, or a binary search of comparisons | Three different lowerings of the same source construct, chosen by case density | Identify which lowering is present before counting cases; a comparison tree is still one switch |
| Inlined string and memory routines | memcpy/memset/strlen expanded inline as vector or word operations at the call site | Recognise the idiom and name the block as the library routine; reading it instruction by instruction is wasted effort |
| Stack canary load, store, and check around a function frame | A stack-protector instrumentation pattern, not application logic | Note the mitigation and move on; the canary check is not a validator |
| Position-independent addressing (call/pop or RIP-relative / ADR patterns) to reach data | PIC/PIE code computing its own base | Resolve the base once and record it; every absolute-looking address in that function is relative to it |
| Exception frames, landing pads, and cleanup calls interleaved with normal flow (C++) | Compiler-generated unwind machinery | Read the normal path first and the cleanup path separately; merging them produces a false model of the logic |
| Tail-call jump instead of call/return at a function end | A sibling call optimisation | The jumped-to function returns directly to the original caller; call-graph depth in the model must reflect that |

### Constant and algorithm identification

| Constant or structure observed | Algorithm family it indicates | Verification step |
|---|---|---|
| 0x67452301, 0xEFCDAB89 and related initial values, 64-byte block processing | MD5-class initialisation | Confirm the round structure before naming the hash; initial values alone are strong but the claim needs the compression pattern |
| 0x6A09E667 and the K-table of fractional cube-root constants, 64-byte blocks | SHA-256-class initialisation | Same discipline: constants plus message schedule plus rounds |
| A large table beginning 0x00000000, 0x77073096, 0xEE0E612C | CRC-32 (IEEE) lookup table | A short known-input check against the table-driven loop confirms the polynomial |
| 0x9E3779B9 (golden-ratio derived) appearing in rounds | TEA/XTEA-family or a hash mixing step | Identify the surrounding round structure; the constant alone appears in several unrelated designs |
| S-box tables of 256 bytes with a fixed known pattern, key-schedule rounds of 10/12/14 | AES with the standard S-box and the key length implied by the round count | Confirm SubBytes/ShiftRows/MixColumns structure or a call to a known AES implementation before claiming AES |
| Base64 alphabet string or its characteristic encode shifts | An encoding layer, not encryption | Decode a sample offline; never report an encoding as a cipher |
| XOR loop with a short repeating key over data that then parses cleanly | Repeating-key XOR obfuscation | Known-plaintext from the expected file magic usually recovers the key immediately |

Identification rule that prevents embarrassment: name the algorithm at the confidence the evidence supports - "a CRC-32 table and loop, confirmed on known input" is a finding; "AES-like" from one table is a hypothesis and belongs in the log until the round structure is read.

### Input-surface and parser analysis patterns

| Pattern | Where it appears | Analysis focus |
|---|---|---|
| Length-prefixed fields | Network protocols, file formats, IPC | Whether the length is trusted before validation, and whether the length's width and endianness in the model match the code |
| Type-length-value (TLV) records | Protocols, firmware update formats, key files | The dispatch on the type field: enumerate every type value the code handles, including the default/error case |
| Delimiter- and line-based parsing | Config files, text protocols | How malformed or over-long lines are handled, and where the buffer boundary actually is |
| Compression before encryption (or the reverse) | Update packages, save formats, C2-style protocols in challenges | The order decides the recovery route: decompress-then-decrypt and decrypt-then-decompress are different pipelines and the code states which |
| Checksums at the end vs the start of a structure | File formats and packets | A trailing checksum can be recomputed after modelling the body; a header checksum that covers the header itself implies a zeroed-field convention to discover |
| State-machine parsers | Protocol handlers, file format readers | Recover the state table or the state variable's values; the states, not the byte handlers, are the model |


### Function ranking and cross-reference strategy in depth

| Ranking signal | What it indicates | Weight and caution |
|---|---|---|
| Referenced by the entry-to-main path | Reachable application logic | High: unreachable code rarely decides the task question |
| References a task-relevant string (error, prompt, format) | Directly tied to observable behaviour | High: string xrefs are the most reliable stripped-binary anchor |
| Calls a task-relevant import (file, network, crypto, comparison) | Sits on a capability boundary | High for capability questions; library wrappers inherit a medium weight |
| High fan-in (called from many places) | A shared utility or a core routine | Ambiguous: utilities are usually modelled once and then treated as known |
| High fan-out (calls many functions) | An orchestrator or dispatcher | Worth an early structural read even before its details matter |
| Contains a final comparison, a checksum, or a state transition | A deciding function for validator and protocol questions | Highest for those questions; verify it is the final decision, not a decoy or a preliminary filter |
| Large size alone | Volume, not importance | Low: generated, inlined, and library code is large; size without xrefs is a trap |
| Referenced only by data (vtable, callback table, init array) | Indirectly invoked logic that recursive descent may have missed | Medium-high: these functions are exactly the ones naive analysis overlooks |

### Library code identification and exclusion

| Method | How it works | Failure mode |
|---|---|---|
| Signature matching (FLIRT in IDA, Function ID in Ghidra) | Byte and structure patterns match known library functions from known compilers and libraries | Custom or differently versioned libraries miss; a false match misnames application code as library code - spot-check matches on the task path |
| String and constant fingerprinting | Library routines carry characteristic constants, tables, and error strings | Shared constants (crypto tables) appear in both library and application code |
| Behavioural recognition | Idiomatic shapes: allocator arenas, string builders, formatting engines have recognisable structures | Takes analyst experience; log the recognition as an inference until a signature or a second signal confirms it |
| Dynamic import boundary | Statically linked code has no import boundary; dynamically linked code does | In a static binary, assuming everything is application code inflates the surface map by an order of magnitude |

Exclusion discipline: excluded library code is listed in the surface map as identified-and-excluded with its identification method. Code that was merely not read is listed as unread. The two lists are different claims and the report's limitations inherit the second one.

### The analyst learning loop (human layer)

Reverse engineering skill compounds only when each case deliberately trains the next one. This loop is part of the method, not professional decoration.

| Loop step | Practice | What it builds |
|---|---|---|
| Predict before running | Before any dynamic run, write the expected observation and the address or trace that would confirm it | Converts runs from exploration into experiments and exposes model errors immediately |
| Read one idiom per session deliberately | Pick one compiler idiom, protector pattern, or architecture quirk encountered in the case and study it until it can be recognised on sight | Pattern vocabulary is the real speed multiplier in static work |
| Re-derive, do not recall | For any technique used from memory (a transform inversion, a convention, a constant), re-derive or re-verify it against the artefact in front of you | Prevents the most dangerous error class: a remembered fact applied to a target where it does not hold |
| Keep a personal pattern journal in the case notes | Record each newly recognised pattern with the artefact hash and address where it was seen | A private, evidence-linked pattern library that survives tool changes |
| Teach-back the model | Explain the final behaviour model aloud or in writing as if to a second analyst who will test it | Gaps that silent reading hides become obvious in explanation; this is the cheapest verification in the file |
| Review one past case per new case | Re-read one earlier report's unknowns and check whether the current case's methods would have resolved them | Calibrates confidence labels over time, which is what makes proven vs inferred trustworthy |

### Scope honesty - what this Foundations workflow does not do

| Out-of-scope claim | Honest Foundations-level position |
|---|---|
| Full devirtualisation of a commercial VM protector | A specialist, multi-week technique; this file scopes work at the VM boundary and reports that scoping |
| Whole-program symbolic execution of a large binary | Not a real capability of current tooling; symbolic work here is function-bounded and verified concretely |
| Defeating a hardware-backed or server-backed check from the client artefact alone | The deciding evidence is not in the artefact; the correct finding is that the artefact does not contain the decision |
| Kernel, hypervisor, and secure-world targets | They reuse this workflow's logic but need platform-specific loading, debugging, and authorization that a Foundations file does not supply |
| Guaranteed identification of every algorithm by constants | Constants nominate hypotheses; structure and known-input tests confirm them, and some custom constructions remain honestly unidentified |


### Header and metadata fields that repay attention

| Artefact | Field or feature | What the analyst gains |
|---|---|---|
| ELF | e_machine and EI_DATA together | The exact processor selection for the disassembler; a mismatch produces plausible garbage, so this pair is checked before any reading |
| ELF | Program header permissions per segment | The memory map the loader will create, including any writable-executable anomaly |
| ELF | Dynamic section: NEEDED, INIT/INIT_ARRAY, PLT relocation types | The library set, the code that runs before main, and whether imports bind lazily |
| ELF | Absence of a section header table | Legal for a stripped runtime image; sections are a convenience, segments are the truth - switch the reading to segments |
| PE | TLS directory presence | Code that runs before the entry point exists and must be read before any entry-point claim |
| PE | Import directory delay-load table | A second, easily missed import set whose functions resolve on first use |
| PE | Resource directory | Embedded payloads, manifests (privilege and DPI claims), icons, and version data that often name the product and build |
| PE | Debug directory | A PDB path that can leak build-machine paths and project names even in a stripped release |
| Mach-O | LC_CODE_SIGNATURE and entitlements | What the platform will allow the binary to do and whether it will run at all in the chosen environment |
| Mach-O | LC_LOAD_DYLIB list and the dyld shared cache | The real library provenance; on modern Apple systems most system libraries come from the cache image, not from files |
| Any | Build timestamps | A hint about build order and patch cadence only; timestamps are trivially forged and are never identity evidence |
| Any | Compiler and linker fingerprints (comment sections, Rich-header style metadata, build IDs) | Toolchain hypotheses that guide idiom expectations; always labelled as inference |

### String analysis beyond the first extraction

| String class | Where it leads | Handling note |
|---|---|---|
| Format strings | The exact argument types a logging or printing call expects, which types the surrounding variables | A format string is a type-recovery gift; record the inferred types in the naming log |
| Error messages | The failure branches of the code that references them, and often the condition that produces each | Follow each error string's xref to enumerate a function's failure modes systematically |
| File paths and registry/key names | The target's persistence, configuration, and data surfaces | Paths are input/output surface evidence and belong in the surface map |
| URLs, domains, and user-agent strings | Network surfaces and protocol hints | Record them as surfaces; contacting them is a scope decision, not an analysis step |
| Encoded-looking blobs among plain strings | A possible encoded payload, key, or expected value | Test the encoding hypothesis offline (Base64/hex decode) before assuming encryption |
| Wide (UTF-16) strings in a mostly ASCII binary | Windows-facing or internationalised components and their code paths | Extract both encodings at triage or this entire class is invisible |
| Strings that appear only in a memory dump | Runtime-decoded strings, with the decoder's location implied by the dump moment | The dump moment and the decoder address are part of the evidence for every such string |

### Verification test design for behaviour models

| Model claim type | Cheapest strong test | What a failure means |
|---|---|---|
| A transform and its direction | Hand-compute one byte or one block and compare with a debugger observation at the comparison | The model has an order, width, or direction error - fix the model, not the test |
| A branch condition | Two inputs that differ only across the condition's boundary, run on the unmodified target | The condition as modelled is incomplete; look for the second condition or the state it depends on |
| A file or protocol format | Generate a fresh instance purely from the model and have the real target accept and act on it | Acceptance is the format model's equivalent of a proof; rejection localises the error to the first field the target faults on |
| A state machine | Drive the target through a transition the model predicts is impossible | An impossible transition observed means a missing state or a missing guard in the model |
| An anti-analysis claim | Run with and without the named condition (debugger, environment value) and record both outcomes | A claim based on one run only is downgraded to inferred |
| Completeness of the input surface | Fuzz the modelled surface briefly and watch for a code path the model does not contain | An unmodelled path found this way is a finding about the model, and it is cheaper to find it in verification than in review |


### Quick-reference - first thirty minutes on any new artefact

| Minute band | Actions in order | Output that must exist at the end of the band |
|---|---|---|
| 0-5 | Preserve the artefact, hash it, write the intake and authorization record, choose the sandbox | Intake record with SHA-256 |
| 5-10 | Identify format and architecture from magic and headers; record endianness and word size; per-section entropy | Format line in the triage summary with its evidence |
| 10-15 | Extract strings in both encodings; list imports, exports, and dependencies; note embedded files and resources | Capability and theme summary from strings and imports |
| 15-20 | Decide packed vs ordinary from the three-signal assessment; decide managed vs native; decide the dynamic feasibility (native, emulation, or static-only) | Three explicit decisions with reasons in the log |
| 20-25 | Load into the disassembler with the confirmed processor and base; let auto-analysis run; locate the entry-to-main path | A navigable database with the main path identified |
| 25-30 | Rank the first five functions by xref and task relevance; write the first behaviour-model skeleton (inputs, outputs, unknowns) | Surface map draft and the session's first questions queue |

This schedule is a discipline aid, not a promise: a packed, virtualised, or bare-metal target legitimately spends its first thirty minutes on unpacking or base-address recovery instead, and the log should show that substitution explicitly rather than pretending the standard bands were met.

## Tooling
- Terminal and shell: file identification, hashing, hex inspection, text search, and scripting glue.
- Use the shell for triage commands first; record exact commands in the case notes.
- REA: use for binary analysis sessions where structured exploration of a target is needed.
- Disassemblers: use a full disassembler with cross-references and graphing for static work.
- Decompilers: use alongside disassembly; verify decompiler output against instructions for critical logic.
- Debuggers: use a native debugger appropriate to the platform for interactive dynamic analysis.
- Debugger extensions that visualise registers, memory, and control flow materially speed up work.
- Use system-call and library-call tracers for a fast behavioural overview before deep debugging.
- Use a dynamic instrumentation framework for hooking when a debugger alone is too slow or too visible.
- Use symbolic execution tooling when validation logic is bounded and branch-heavy.
- Use emulation tooling for foreign architectures or for code that must not run on a real host.
- Use a hex editor for header repair, blob extraction, and inspecting dumped images.
- Use scripting (Python is the common choice) for parsing, solving, and repeatable extraction.
- Use version control inside the case folder to track notes, scripts, and patched copies.
- Pin tool versions in the report; output formats and decompiler quality vary between versions.
- Prefer tools already present and verified on the analysis host over installing new ones mid-case.
- When a tool is missing, record the gap and choose the closest available alternative.
- Never let tool familiarity dictate method: pick the tool that fits the current question.

| Task | Tool category | Typical output |
|---|---|---|
| Identify target | File and header utilities | Format, architecture, entry point |
| Triage content | Strings and import listers | Capability and theme summary |
| Static reading | Disassembler plus decompiler | Annotated functions and call graph |
| Dynamic tracing | Syscall and library tracers | Behaviour timeline |
| Interactive debugging | Native debugger | Register, memory, and branch evidence |
| Hooking | Dynamic instrumentation | Argument and return-value logs |
| Path solving | Symbolic execution engine | Candidate inputs for target states |
| Foreign-arch runs | Emulator | Execution trace without native hardware |
| Bulk extraction | Scripts | Parsed structures and recovered blobs |

## Evidence & reporting
- Structure every result as Evidence, then Finding, then Path.
- Evidence: the raw, reproducible observation - an address, a trace excerpt, a hash, a dump, a log line.
- Finding: what the evidence proves, stated narrowly, with confidence labelled.
- Path: how the finding was reached, step by step, so another analyst can reproduce it.
- Keep evidence immutable: store original traces and dumps, annotate copies.
- Reference evidence by stable identifiers: file hash plus address, or trace name plus timestamp.
- Separate observation from interpretation in the text; never blend them in one sentence.
- Include negative evidence: checks performed that found nothing are part of the record.
- Report inputs used for every dynamic claim; behaviour without stated input is not reproducible.
- When behaviour differs between runs, report both outcomes and the suspected cause.
- Include tool names and versions for every generated artefact.
- State limitations plainly: untested paths, unresolved unknowns, and environment differences.
- A minimal report contains: target identity, authorization summary, method summary, findings, and unknowns.
- A full report adds: the behaviour model, anti-analysis catalogue, scripts, and reproduction steps.
- Write for a reader who has the artefact but not your memory.
- Avoid absolute language where evidence is partial; use measured confidence terms consistently.
- If a claim cannot be tied to evidence, either gather the evidence or remove the claim.

| Report element | Must contain | Common omission to avoid |
|---|---|---|
| Target identity | Name, hash, size, source | Reporting on an unhashed, possibly wrong file |
| Authorization | Target, scope, permission basis | Starting work with no recorded basis |
| Method | Tools, versions, phases followed | Listing tools with no link to findings |
| Findings | Evidence, Finding, Path per item | Conclusions with no supporting observation |
| Unknowns | Open questions and resolving tests | Presenting inference as settled fact |
| Reproduction | Inputs, commands, environment | Steps that only work on the author's machine |

| Confidence level | Meaning | Evidence standard |
|---|---|---|
| Proven | Directly observed and reproduced | Trace or dump plus a confirming re-run |
| Strongly supported | Observed once, consistent with static reading | One dynamic observation plus matching code |
| Inferred | Deduced from structure, not yet observed | Named as inference, with the test that would prove it |
| Speculative | A working hypothesis only | Never presented as a finding; listed under unknowns |

- Keep a running evidence log during the session, not a reconstruction afterwards.
- Timestamp major observations so dynamic sequences can be reordered correctly.
- Save debugger scripts, hooks, and solver scripts alongside the report they support.
- Name dumps with the moment they were taken, for example after-unpack or at-compare.
- Record failed approaches briefly; they prevent repeated work and explain method choices.
- Quote small excerpts only; link or attach full traces instead of pasting them into prose.
- When two tools disagree, report the disagreement and the tie-breaking observation.
- Redact recovered secrets in shared versions of the report; keep full detail in the protected case file.
- Review the report once as a hostile reader: could each claim be challenged, and does evidence answer it?
- Archive the case so the report, evidence, and scripts stay together as one unit.


### Sandbox and environment design for dynamic work

| Design choice | Default for this workflow | Reason |
|---|---|---|
| Network | Isolated or sinkholed by default; real network only when scope names it | An unknown target's first network action must be an observation, not an incident |
| Snapshots | Snapshot the clean sandbox before the first run and between major phases | Every run must be repeatable from a known state; state accumulated across runs invalidates comparisons |
| Shared folders and clipboard | Disabled or read-only toward the sandbox | Removes accidental data paths in both directions |
| Credentials in the environment | None that are real | Anything a target can read must be assumed readable in the report |
| Time | Record the sandbox clock and timezone; set it deliberately for date-gated targets | Time is an input; an unrecorded clock makes time-dependent findings irreproducible |
| Instrumentation residue | Note every agent, hook, and patched byte present in a run | A run under instrumentation is a different environment from a clean run and the report must say which produced each claim |

### Evidence patterns - worked Evidence -> Finding -> Path entries

| Evidence (observation) | Finding (narrow claim) | Path (reproduction) |
|---|---|---|
| At the final comparison in the validator, the transformed test input and the stored blob match byte for byte for the script-derived serial, and the unmodified binary prints its success message for that serial only | The serial rule is the inverse transform documented in the model | Intake hash, validator address, comparison breakpoint log, solver script, and the three verification runs (valid, one-byte-changed, wrong length) in the case folder |
| A memory dump taken after the protection change contains readable strings and a populated import table that the on-disk image lacks | The on-disk image is packed and self-unpacks to the dumped image before its main logic runs | Entropy and import triage, stub trace, dump hash, and the dump's own triage summary |
| Coverage traces for two inputs differing in one header byte diverge at exactly one parser branch, and static reading shows that branch selects the record type handler | That header byte is the record-type selector for the format | The two coverage traces, the branch address, and the parser function annotation |
| The solver returns a candidate input that the real binary rejects, while static reading shows a checksum the symbolic model did not include | The symbolic model was incomplete; the candidate is not a valid input (reported as a negative result) | Solver script, the failing concrete run, and the checksum function's address - kept in the report so the method's limit is on record |

## Defence notes
- Knowing how analysis works tells defenders exactly where casual inspection succeeds.
- Keep secrets out of binaries: embedded keys and tokens are recovered by routine triage.
- Assume strings, imports, and error messages will be read; write them accordingly.
- Client-side validation is observable and bypassable; enforce critical checks server-side.
- Obfuscation raises analysis cost but does not create a security boundary.
- Integrity checks help detect tampering but must be paired with a response that matters.
- Anti-debug tricks slow analysts slightly and break legitimate debugging often; use sparingly.
- Protect the update and licence channels, not just the binary: metadata leaks are common.
- Minimize sensitive logic on the client; the safest code to reverse is code that is not shipped.
- Log security-relevant events server-side so client tampering is visible to operators.
- Design error messages to help users without mapping internal logic for an analyst.
- Test releases with the same triage in this skill; if triage reveals too much, fix the build.
- Treat build artefacts, symbols, and debug info as publications; strip or protect them deliberately.
- Remember that defenders benefit from this workflow too: it is the fastest audit of your own binary.


### Defender's reading of common RE findings

| Finding an analyst makes easily | What it tells the builder | Build-time fix |
|---|---|---|
| A secret or key is recovered by strings triage alone | Secrets were compiled into the artefact | Move secrets server-side or derive them at runtime from a provisioned credential; treat any shipped secret as public |
| The validator is understood from one comparison breakpoint | All deciding logic and the expected value are client-side | Enforce the decision server-side; client checks are user experience, not security |
| A one-byte patch flips the outcome | The check is a single point with no integrity or server corroboration | Add integrity and server-side verification where the threat model justifies it, and accept the maintenance cost honestly |
| Strings map the internal architecture | Error messages and logging name internal components, endpoints, and logic | Review shipped strings as a publication step in the release pipeline |
| An old build diffs cleanly to the patched build, revealing the bug | Patch diffing is available to everyone who receives both builds | Ship patches promptly and broadly; the defence is fast fleet-wide updating, not diff resistance |
| Debug symbols or a PDB path ship in the release | Build artefacts were published without a strip/protect decision | Make symbol handling an explicit release checklist item |

## Common mistakes
- Analysing the only copy of the artefact in place and corrupting the evidence.
- Running an unknown binary on a production or personal machine instead of a sandbox.
- Trusting the file extension instead of the file's actual format.
- Reading decompiler output as truth without checking the underlying instructions.
- Chasing the first comparison found instead of the final, deciding comparison.
- Ignoring comparison direction and reversing a transform the wrong way.
- Spending hours statically on a packed binary that would unpack itself in seconds dynamically.
- Hooking or patching before mapping control flow, then misreading altered behaviour as original.
- Treating high entropy as proof of malice rather than a prompt for closer inspection.
- Forgetting to record inputs, so a dynamic finding cannot be reproduced.
- Solving a challenge input by hand when a small script would be reliable and repeatable.
- Confusing a decoy string or decoy branch with the real validation path.
- Reporting conclusions without addresses, traces, or hashes to support them.
- Expanding scope to new artefacts or systems without revisiting authorization.
- Leaving secrets recovered during analysis in unprotected notes or shared folders.
- Declaring a behaviour model complete while known unknowns remain unlisted.
- Assuming a function is unimportant because its name looks generic or library-like.
- Reading only the decompiled view of a hot function and missing a compiler-introduced check.
- Treating a single successful run as proof when timing or randomness may have helped.
- Dumping memory at process start instead of after the decoding moment.
- Following a call graph into third-party library code when the answer lives in application code.
- Renaming functions aggressively early, then trusting those guesses as facts later.
- Ignoring exit codes and stderr, which often carry the validator's real decision.
- Mixing artefacts from two builds in one case folder and cross-contaminating findings.
- Reporting a solver-produced input without ever running the real target on it.
- Forgetting that a hook changes timing, then misreading a timing check as core logic.

### Common mistakes - additional entries from the expanded techniques

- Loading a raw firmware blob at base zero by default and reporting the resulting nonsense disassembly as obfuscation; a wrong base is the analyst's error, not the target's defence.
- Naming an algorithm from a single constant and building the rest of the model on that name.
- Symbolically executing through a hash function and waiting for a solver that cannot, in useful time, invert it.
- Treating an emulator's missing-syscall stub as the target's real behaviour for that syscall.
- Applying a recovered type across the whole database before verifying it in a second function that uses the same structure.
- Reading a MIPS delay slot as if it executed after the branch, or an ARM Thumb address's low bit as part of the address.
- Confusing the managed layer's decision with the native layer's computation in a mixed target and reversing the wrong layer to completion.
- Reporting patch-diff results from two builds compiled with different toolchain versions as if every structural difference were a deliberate code change.
- Keeping solver scripts, hook scripts, or the naming log outside the case folder, so the report's claims cannot be replayed.
- Declaring a virtualised (VM-protected) function understood because its inputs and outputs were observed; boundary behaviour is a valid result, but it is a different claim from understanding the protected logic.


## Self-check
Every named technique in this file is real and sourceable; nothing is invented for length.
- [ ] Authorization record exists: target, scope, and permission written before active steps.
- [ ] Original artefact preserved untouched, with SHA-256 hash recorded.
- [ ] File type, architecture, and entry point identified from evidence, not extension.
- [ ] Strings, imports, and entropy reviewed and clustered into a triage summary.
- [ ] Input and output surfaces mapped, with trust boundaries marked.
- [ ] Critical logic verified in two views (static plus dynamic, or disassembly plus decompilation).
- [ ] Comparison direction and transform order confirmed for any validator finding.
- [ ] Anti-analysis checks catalogued, with the handling chosen for each.
- [ ] Every dynamic claim lists the exact input and environment used.
- [ ] Automated results validated against the real, unmodified target.
- [ ] All patches applied only to working copies and documented byte by byte.
- [ ] Report follows Evidence, Finding, Path for every finding.
- [ ] Unknowns and limitations stated explicitly, with resolving tests proposed.
- [ ] No scope expansion occurred without a new authorization note.
- [ ] Case folder is organised so another analyst can reproduce the work from notes alone.

- [ ] Format, architecture, endianness, and word size were confirmed from header evidence and verified against a known constant or string reference.
- [ ] Packing assessment combined entropy, permissions, and imports, and its evidence class is stated.
- [ ] Any symbolic or solver result was validated on the unmodified target, or is explicitly labelled unverified.
- [ ] Instrumentation choices (debugger, injection, DBI, emulation) are recorded per run with their known visibility limits.
- [ ] Types and structures were verified in at least two independent functions before being propagated.
- [ ] The behaviour model was tested by predicting a fresh input's outcome before running it.
- [ ] Firmware work states the image class (Linux-class or bare-metal), the base address, and how that address was derived.
- [ ] Cross-architecture readings state the calling convention and ABI variant assumed.

### Closing note on method

The workflow in this file is deliberately conservative: preserve first, triage before reading, read in two views, observe with recorded inputs, automate only bounded questions, and verify every automated answer on the real target.
That conservatism is what makes its results portable.
A finding produced this way survives a change of tool, a change of analyst, and a hostile re-reading of the report.
A finding produced by a shortcut survives none of those.
When time pressure argues for a shortcut, take it consciously, record it in the log, and downgrade the affected claim's confidence label to match.
The labels exist so that speed and honesty can coexist in the same report.
Future work on the same artefact starts from the behaviour model and the unknowns list, not from a blank database.
That continuity - case to case, analyst to analyst - is the real product of the method.

## Sources & references
- Ghidra project documentation and NSA Ghidra course materials: loader behaviour, P-code intermediate representation, decompiler pipeline, Function ID, and Version Tracking correlators.
- Hex-Rays and Binary Ninja documentation on decompilation, microcode and IL families, used for the tool-independent description of how decompilers lift, convert to SSA form, and structure code.
- angr documentation (Project, SimState, SimProcedures, exploration strategies, and the Unicorn engine option) and Z3 solver documentation, for the symbolic-execution capabilities and limits stated here.
- Frida documentation (Interceptor, Stalker, and injection model), Intel Pin and DynamoRIO documentation for JIT dynamic binary instrumentation, and Unicorn Engine, QEMU, and Qiling documentation for the emulation spectrum.
- ELF specification (Tool Interface Standard / System V ABI), Microsoft PE/COFF specification, and Apple Mach-O documentation for the format headers, magics, and loader behaviour described.
- Architecture ABI references: System V AMD64 ABI, Microsoft x64 calling convention, ARM AAPCS and AAPCS64, MIPS o32 ABI, and the RISC-V standard calling convention, for the register and stack rules in the cross-architecture tables.
- MITRE ATT&CK Enterprise: Obfuscated Files or Information (T1027, including Software Packing T1027.002), Deobfuscate/Decode Files or Information (T1140), Virtualization/Sandbox Evasion (T1497), Reflective Code Loading (T1620), and Process Injection (T1055).
- binwalk and firmware-analysis practitioner literature on Linux-class versus bare-metal firmware, filesystem extraction, vector-table and pointer-clustering base-address recovery, and vendor memory maps (for example STM32 flash mapping).
- Binary diffing literature and tool documentation for BinDiff and Ghidra Version Tracking: byte, function-hash, CFG/graph, and semantic comparison levels and patch-diffing (1-day) practice.
- Compiler and algorithm references for the constants cited: FIPS 180-4 (SHA-256 initial values and K constants), RFC 1321 (MD5), the IEEE CRC-32 table, and the AES S-box and round structure in FIPS 197.
- Practitioner field guides and CTF/crackme literature for the validator, transform-then-compare, custom-VM, and anti-debug pattern catalogue, corroborated against the primary tool and format documentation above.

- radare2/Rizin, capa, Detect It Easy, FLOSS, and binwalk project documentation for the triage-specialist behaviours attributed to those tool classes.
- SensePost, SpecterOps, and conference research on virtualisation-based protectors and control-flow flattening, used for applicability limits and the VM-boundary scoping rule.
- Standard references for Shannon entropy as applied to byte distributions in packer and payload triage.
- Vendor ABI and architecture manuals for ARM, MIPS, and RISC-V delay-slot, link-register, and compressed-instruction behaviour quoted in the cross-architecture notes.
- Public crackme and CTF write-up corpora used only as pattern indexes for the challenge catalogue; every pattern retained here is independently verifiable against a target artefact.
- IETF and IEEE material is not required for this file's core method; where a target implements a network protocol, the protocol's own specification becomes a primary source for that case and is cited in the case report.
- Microsoft and Apple platform documentation on PE TLS callbacks, Mach-O code signing, and the dyld shared cache, for the platform reading notes.
- Linux man-pages and ABI supplements for ptrace, process status, and ELF auxiliary-vector behaviour referenced in anti-analysis handling.

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| NationalSecurityAgency/ghidra | https://github.com/NationalSecurityAgency/ghidra | Official Ghidra SRE framework, loaders/decompiler/Version Tracking |
| Binary Ninja documentation | https://docs.binary.ninja/ | IL families (LLIL/MLIL/HLIL) and decompilation model |
| angr documentation | https://docs.angr.io/en/latest/ | Project/SimState/SimProcedures and exploration strategies |
| Frida documentation | https://frida.re/docs/ | Interceptor/Stalker dynamic instrumentation model |
| PE Format — Microsoft Learn | https://learn.microsoft.com/en-us/windows/win32/debug/pe-format | PE/COFF headers, sections and TLS directory |
| Obfuscated Files or Information (T1027) — MITRE ATT&CK | https://attack.mitre.org/techniques/T1027/ | Packing/obfuscation incl. Software Packing T1027.002 |
| Deobfuscate/Decode Files or Information (T1140) — MITRE ATT&CK | https://attack.mitre.org/techniques/T1140/ | Decode-then-execute behaviour model |
| Virtualization/Sandbox Evasion (T1497) — MITRE ATT&CK | https://attack.mitre.org/techniques/T1497/ | Anti-analysis checks catalogue anchor |
| mandiant/capa | https://github.com/mandiant/capa | Capability identification rules for triage |
| radareorg/radare2 | https://github.com/radareorg/radare2 | CLI RE framework used in triage-specialist comparisons |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

reverse-engineering-general - binary triage without external tools.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/re_triage.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py re-triage --help
```

Sinopsis: `usage: re_triage [-h] [--strings] [--max-strings MAX_STRINGS] [--evidence EVIDENCE] binary`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py re-triage /bin/ls
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py re-triage --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--strings` | — |
| `--max-strings MAX_STRINGS` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
