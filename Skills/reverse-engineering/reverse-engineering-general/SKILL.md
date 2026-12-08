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
- Authorization gate: before any active step, record the target, the scope, and the permission relied on.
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

## Self-check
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
