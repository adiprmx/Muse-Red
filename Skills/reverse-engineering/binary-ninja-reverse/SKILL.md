---
name: binary-ninja-reverse
description: Analyse binaries in Binary Ninja using LLIL, MLIL and HLIL, the Python API, types and annotations, for triage, deep reverse engineering and patch review on authorised targets.
---
# Binary Ninja Reverse Engineering
Use Binary Ninja's layered intermediate languages to move from raw bytes to trustworthy, typed, human-readable logic without losing the ability to drop back to exact machine behaviour.

## Overview
Binary Ninja is built around a single idea: lift machine code once into a
family of intermediate languages, then let each higher layer discard detail
that is irrelevant to the question being asked. The analyst works at the
cheapest layer that can still answer the question, and drops down a layer
whenever the higher layer has abstracted away something that matters.

That design shapes every part of a sound workflow:

- Disassembly stays available, but it is not the primary reading surface.
- Control flow is recovered early, so functions are read as graphs and
  structured code rather than as a linear listing.
- Data flow is explicit in the SSA forms, so questions about where a value
  came from or where it goes are answered by following def-use chains
  instead of mentally simulating registers.
- Types, names and comments are first-class annotations stored in the
  analysis database, so understanding compounds instead of evaporating
  when the session ends.
- Almost everything visible in the user interface is reachable from the
  Python API, so a manual finding can be turned into a repeatable check
  across a whole binary or a whole corpus.

Binary Ninja is most valuable when the target is large enough that linear
reading fails, obfuscated enough that raw disassembly hides intent, or
important enough that conclusions must be reproduced by a script rather
than asserted from memory. It is equally useful as a second opinion: a
function that looks benign in one tool sometimes reads very differently
once its data flow is laid out in SSA form.

Core vocabulary used throughout this skill:

| Term | Meaning |
|---|---|
| BinaryView | The parsed, addressable representation of a target file |
| BNIL | The family of Binary Ninja intermediate languages as a whole |
| LLIL | Low Level IL, close to the architecture, one step above assembly |
| MLIL | Medium Level IL, architecture-neutral, with an SSA variant |
| HLIL | High Level IL, structured, decompiler-like readable output |
| SSA | Single static assignment, each variable version assigned once |
| Lift | The translation from machine code into an IL layer |
| Type library | Shipped or custom definitions for known APIs and structures |
| Workflow | Binary Ninja's extensible analysis pipeline stages |
| Triage | The fast first pass that decides where deep work is worth doing |

## When to use
Use this skill when Binary Ninja is the chosen or available platform and
the work is analysis, not initial acquisition of the sample.

Strong fits:

| Situation | Why Binary Ninja fits |
|---|---|
| Large native binary, unknown entry points | Fast triage view plus incremental analysis |
| Logic hidden by compiler optimisation | HLIL recovers structure that assembly buries |
| Argument and return-value tracing | MLIL SSA makes def-use chains explicit |
| Suspected obfuscation or flattened control flow | Graph view and MLIL expose dispatcher patterns |
| Undocumented file format or protocol parser | Types and structures can be built up iteratively |
| Firmware image with a known load address | Custom segments, architecture and base can be set |
| Patch or update diff at function level | IL comparison is more stable than byte comparison |
| Repeated checks across many samples | Python API and headless runs scale the same logic |
| Library-heavy binary | Type libraries recover meaningful API signatures |
| Vulnerability review of a parser or decoder | Taint-style data-flow questions map to SSA queries |

Weak fits and better alternatives:

| Situation | Better starting point |
|---|---|
| Single tiny shellcode fragment | A plain disassembler or assembler scratchpad |
| Managed bytecode as the primary artefact | A dedicated managed-code inspector |
| Live process behaviour is the only question | A debugger or dynamic instrumentation first |
| Cryptographic constant identification only | A signature scanner before full analysis |
| No licence available on the machine | Another installed analyser rather than a workaround |

Trigger phrases include requests naming Binary Ninja, BNIL, HLIL, MLIL,
LLIL, a Binary Ninja database, a type library, or a headless analysis
job, as well as requests to explain what a compiled function does when
the sample is already open in Binary Ninja.

## Authorization & scope
No active step is taken until the authorization gate is cleared and
written down. Record, before opening the target in an analysis session:

- Target: exact file name, cryptographic hash, size, and source.
- Scope: which binaries, functions, addresses, or behaviours are in
  scope, and which are explicitly out of scope.
- Permission: who authorised the work, on what basis, and for what
  purpose. Acceptable bases are the analyst's own binaries, a capture
  the flag or training target provided for that purpose, or a binary
  the owner has engaged the analyst to assess.
- Handling limits: whether patching, saving a modified database,
  executing the sample, or contacting any network service it names
  is permitted, and any date or environment limits on the engagement.

Authorized use only. If the target, scope, or permission cannot be
recorded, stop at the gate: do not analyse, patch, re-host, or execute
the binary, and report what is missing. A file merely being present on
a machine, downloadable, or handed over by a third party who is not
its owner is not permission.

Working rules that follow from the gate:

- Analyse a copy where the tooling supports it, and keep the original
  artefact untouched and hashed.
- Patching and saving a modified binary are separate, explicitly
  authorised actions, not a side effect of analysis.
- Never execute an unknown sample as a shortcut to understanding it;
  execution needs its own authorisation and an isolated environment.
- Keep third-party and unrelated binaries out of the database unless
  they are named in scope as dependencies.

## Workflow
Work in numbered phases. Do not skip triage to chase an interesting
string, and do not declare a conclusion before the cross-check phase.

1. Record the gate. Write down target, scope, permission, hash, and
   handling limits. Confirm the artefact on disk matches the hash.
2. Open and identify. Load the copy, note the detected platform,
   architecture, entry points, segments, and whether analysis ran to
   completion or stalled on an unusual region.
3. Triage sweep. Collect imports, exports, strings, symbols, sections,
   entropy hotspots, and the largest and most referenced functions.
   Rank candidate functions by reference count and by proximity to
   interesting imports and strings.
4. Map entry paths. Follow from the entry point, exported functions,
   initialisers, and any registered callbacks toward user-reachable
   code. Note which inputs an attacker or user can actually control.
5. Form hypotheses. Write each hypothesis as a testable claim, for
   example that a function validates a licence, parses a header, or
   dispatches commands. Attach the evidence that suggested it.
6. Read at HLIL. For each candidate function, read the HLIL first for
   intent: branches, loops, calls, and error paths. Rename variables
   provisionally as their roles become clear.
7. Drop to MLIL SSA for data flow. When a value matters, switch to the
   SSA form and follow its definitions and uses. Confirm argument
   order, buffer sizes, and which checks guard which operation.
8. Drop to LLIL or disassembly for exactness. Use the lowest layer
   whenever flags, calling-convention edge cases, inline assembly,
   unusual instructions, or suspected lifter gaps could change the
   answer.
9. Annotate as you go. Apply names, types, structures, and comments
   at the moment a fact is established, with the address preserved.
   Re-run analysis after significant type changes and re-read the
   affected HLIL.
10. Verify independently. Cross-check each material conclusion with a
    second source of evidence inside the binary: a caller, a callee,
    a data cross-reference, a constant, or a second IL layer that
    agrees for a different reason.
11. Patch only if authorised. Record original bytes, new bytes, the
    address, and the reasoning. Re-analyse the patched region and
    confirm the new IL matches the intended change and nothing else.
12. Report and preserve. Export the evidence set, save the database
    state if permitted, and write findings in the Evidence, Finding,
    Path structure described later in this skill.

Phase notes:

| Phase | Exit condition |
|---|---|
| Gate | Target, scope, permission and hash are written down |
| Triage | Candidate functions are ranked with reasons |
| Entry mapping | Reachable entry paths are listed, unreachable ones noted |
| HLIL reading | Each candidate has a stated, testable hypothesis |
| MLIL SSA | Every load-bearing value has a traced origin |
| LLIL check | No unresolved lifter or flag ambiguity remains |
| Annotation | Names and types reflect proven facts, not guesses |
| Verification | Material claims have two independent supports |
| Reporting | Another analyst can reproduce each finding |

## Techniques
### Choosing the IL layer
The single most consequential habit in Binary Ninja is picking the
right layer for the question in front of you.

| Question | Layer | Why |
|---|---|---|
| What does this function do overall? | HLIL | Structure and intent are clearest |
| Where does this argument come from? | MLIL SSA | Def-use chains are explicit |
| Which branches can reach this call? | MLIL | Control and data are both visible |
| Is this comparison signed or unsigned? | MLIL, then LLIL | IL shows the operation, LLIL confirms |
| What exactly does this instruction do? | LLIL or disassembly | No abstraction stands in the way |
| Are flags or status bits consumed later? | LLIL | HLIL usually discards flag detail |
| How large is the buffer being written? | MLIL SSA | Size expressions stay traceable |
| Is this loop a known library idiom? | HLIL | Idioms read as familiar patterns |
| Did the lifter misread this region? | Disassembly | Ground truth is the bytes themselves |
| What changed between two versions? | MLIL or HLIL | More stable than raw byte diffs |

### Reading HLIL well

| Pattern in HLIL | Likely meaning | Confirm by |
|---|---|---|
| Long chain of small integer checks | Header or magic validation | Reading the constants as bytes |
| Switch with many small cases | Command or opcode dispatch | Mapping cases to handler calls |
| Loop with index and length guard | Bounded copy or scan | Checking the guard against the size |
| Call followed by test against zero | Status-returning API pattern | Checking the type library signature |
| Paired allocate and free on all paths | Owned buffer lifecycle | Checking error paths for a missing free |
| Repeated xor in a tight loop | Obfuscation or a weak cipher | Inspecting key origin in MLIL SSA |
| Float math with fixed constants | Geometry, audio, or scoring logic | Naming constants from context |
| Early return on a size check | Length validation before parsing | Tracing the size back to its source |

### MLIL SSA data-flow moves

| Move | What it gives you |
|---|---|
| Follow a variable version to its definition | The exact expression that produced a value |
| List all uses of a version | Every place a value can influence behaviour |
| Inspect phi nodes at block joins | How a value differs by incoming path |
| Trace a call argument backwards | The buffer, size, or flag actually passed |
| Trace a return value forwards | Every decision made from a result |
| Compare SSA across an optimisation change | Whether two builds compute the same thing |
| Mark a source, then walk uses transitively | A manual taint path from input to sink |

Edge cases in SSA reading:

- A phi node is not a bug; it is the honest record that a value depends
  on which branch ran. Resolve it by reading both incoming definitions.
- A variable shown as undefined on some path is a genuine finding
  candidate: uninitialised use, or a lifter limitation. Distinguish the
  two at LLIL before reporting.
- Constant folding in HLIL can hide an overflow; the MLIL expression
  usually preserves the widths that make the overflow visible.

### LLIL and disassembly checks

| Check | When it is mandatory |
|---|---|
| Inline assembly or intrinsic sequence | HLIL may summarise it inaccurately |
| Vector or SIMD instruction block | Higher layers may flatten lane semantics |
| Atomic or lock-prefixed operation | Ordering guarantees live at this level |
| Self-modifying or dynamically generated code | Lifted code may be stale or absent |
| Overlapping instructions or odd alignment | The lifter may have chosen the wrong split |
| Deliberate anti-analysis instruction tricks | Intent is visible only at byte level |
| Precise stack or register convention question | HLIL hides the mechanics |

### Types, structures and annotations

| Action | Effect | Caution |
|---|---|---|
| Apply a type library signature to an import | Arguments gain names and types everywhere | Wrong signature poisons every call site |
| Define a structure from access offsets | Field accesses become named in HLIL | Confirm offsets at more than one site |
| Set a function prototype | Callers and callees agree on arguments | Re-check register and stack arguments |
| Rename a variable in HLIL | Name propagates through the function | Rename by role, not by first guess |
| Add a comment at an address | Reasoning survives the session | Keep comments factual and dated by phase |
| Tag or bookmark a function | Triage state stays visible | Agree tag meanings before bulk use |
| Set a variable type to a pointer | Dereferences resolve into fields | A wrong pointer type hides real accesses |

Build structures incrementally: start with the offsets actually seen,
name only the fields actually used, and let later accesses extend the
definition. A partial, correct structure beats a complete, guessed one.

### Control-flow problems

| Symptom | Common cause | Response |
|---|---|---|
| One giant function with a dispatcher loop | Control-flow flattening | Identify the state variable in MLIL SSA |
| Hundreds of tiny blocks jumping to one hub | Flattening or a state machine | Distinguish by whether state drives the hub |
| Function never returns on any path | Exit wrapper or deliberate hang | Check callees for process-exit behaviour |
| Missing blocks after a conditional jump | Indirect jump not yet resolved | Resolve the jump table or target set manually |
| HLIL shows an infinite loop with no exit | Mis-lifted condition or a real watchdog loop | Compare the condition at LLIL |
| Recursive call graph with no base case visible | Base case hidden in a helper | Read helpers before concluding runaway recursion |

### String, data and cross-reference work

| Task | Approach |
|---|---|
| Find who uses a string | Follow its data cross-references to functions |
| Decode an obfuscated string blob | Trace the decoder in MLIL, then script it in Python |
| Identify a lookup table | Check cross-references, element size and index origin |
| Locate configuration data | Look for data referenced near startup and parsing code |
| Find embedded files or resources | Check high-entropy regions and section boundaries |
| Confirm a constant is cryptographic | Size, round structure and table shape together, not one alone |

### Comparison points vs linear disassembly

| Aspect | Linear disassembly reading | Binary Ninja IL workflow |
|---|---|---|
| Reading order | Address order, jumps followed manually | Structured, function-at-a-time |
| Data flow | Simulated mentally in registers | Explicit in SSA def-use chains |
| Effect of a rename | Usually local or cosmetic | Propagates through IL and types |
| Optimised code | Idioms must be recognised by eye | HLIL restates intent directly |
| Cost of a wrong guess | Low, but nothing compounds | Types compound, so errors compound too |
| Best use | Tiny fragments, exact byte questions | Sustained, multi-function analysis |
| Failure mode | Analyst fatigue and missed paths | Over-trusting a lifted abstraction |

The practical rule: use the IL stack for understanding, and the
disassembly as the court of appeal whenever the IL and the bytes could
disagree.

## Tooling
Realistic tooling for this skill is the terminal, Binary Ninja itself,
its Python API, and the REA binary-analysis tooling where a second,
independent view of an artefact is needed.

| Tool | Used for | Notes |
|---|---|---|
| Terminal or shell | Hashing, file identification, scripting, batch jobs | Record commands so runs are reproducible |
| Binary Ninja GUI | Interactive analysis, graph and IL reading, annotation | Primary surface for exploratory work |
| Binary Ninja Python console | One-off API queries inside a live session | Good for testing a query before scripting it |
| Binary Ninja Python API | Repeatable extraction, annotation and reporting | The same objects the GUI manipulates |
| Headless Binary Ninja | Batch analysis of many samples or long jobs | Needs an edition and licence that allow it |
| REA | Independent binary analysis and cross-checks | Use to challenge, not replace, IL findings |
| Type libraries | Known API and platform signatures | Prefer shipped libraries over hand copies |
| Plugin manager | Installing vetted community plugins | Review a plugin before trusting its output |
| Text editor | Writing and reviewing analysis scripts | Keep scripts with the case evidence |

Python API patterns that recur in real work:

| Pattern | Shape of the work |
|---|---|
| Open a view | Load the file, wait for analysis to finish, then query |
| Enumerate functions | Iterate functions, filter by size, refs, or name |
| Walk cross-references | Ask for references to an address, resolve to functions |
| Read IL programmatically | Pull a function's HLIL or MLIL and inspect expressions |
| Bulk rename | Apply a naming rule, then log every change made |
| Extract strings with users | Pair each string with the functions referencing it |
| Export evidence | Write addresses, names and IL excerpts to a report file |
| Apply types in bulk | Set prototypes from a reviewed mapping, not a guess |

Scripting discipline:

- Always wait for analysis completion before querying; results taken
  mid-analysis are partial and look deceptively final.
- Log every mutation a script makes, with addresses, so the database
  can be audited and the run repeated.
- Make scripts idempotent where possible, so re-running after more
  manual annotation does not destroy work.
- Keep headless jobs bounded: one target per job, explicit timeout,
  and output written incrementally so a failure loses little.
- Pin conclusions to addresses and hashes, never to row numbers or
  transient display order.

Plugins and extensions:

| Category | Value | Risk to manage |
|---|---|---|
| Signature and similarity helpers | Faster library recognition | False matches on small functions |
| Import and export enrichers | Better names for known APIs | Stale data for new platform versions |
| Custom architectures and loaders | Support for unusual targets | Lifter bugs that look like target behaviour |
| Exporters | Evidence in other formats | Silent loss of types or comments |
| Workflow extensions | Custom analysis stages | Ordering effects on default analysis |

Headless usage notes:

- Headless runs suit corpus triage, regression checks after a patch,
  and scheduled re-analysis of updated samples.
- Capture the analysis log; warnings about unresolved indirect jumps
  or failed lifts are findings about coverage, not noise.
- Treat a headless result as a starting state for interactive work,
  not as a finished analysis.

## Evidence & reporting
Report every material claim in the Evidence -> Finding -> Path
structure, so a reader can check the claim without trusting the prose.

- Evidence: the concrete artefact. Address, function name, IL layer
  quoted, bytes where relevant, string, import, constant, and the
  target hash. State which IL layer the excerpt came from, because
  the same logic reads differently at each layer.
- Finding: what the evidence establishes, stated narrowly. Separate
  what the code does from why it might do it, and mark inference as
  inference.
- Path: how the finding was reached and how it can be reproduced:
  the entry path, the cross-references followed, the script or query
  used, and the steps another analyst can repeat.

Reporting standards:

| Element | Standard |
|---|---|
| Addresses | Always given, in the view's normal base, with function name |
| IL excerpts | Layer labelled, trimmed to the load-bearing lines |
| Types applied | Listed, with the evidence that justified each one |
| Confidence | Stated per finding, with the reason it is not higher |
| Coverage | Functions analysed, skipped, and why, stated honestly |
| Negatives | Checks that found nothing are reported, not omitted |
| Patches | Original and new bytes, address, and post-patch IL shown |

A finding that cannot name its evidence is an opinion; keep opinions
in a clearly marked hypothesis list, never in the findings list.

## Defence notes
Understanding the analysis method also shows how defenders raise its
cost and how analysts should interpret friction honestly.

| Defensive technique | Effect on this workflow | Honest analyst response |
|---|---|---|
| Control-flow flattening | HLIL becomes a dispatcher maze | Work in MLIL SSA on the state variable |
| Opaque predicates | Dead branches pollute HLIL | Prove a predicate constant before pruning |
| String encryption | Triage strings lose value | Shift weight to imports and data flow |
| Import hiding and dynamic resolution | Import table looks empty | Follow resolver functions and call sites |
| Anti-debug and environment checks | Dynamic confirmation is blocked | Stay static, or use an authorised lab setup |
| Heavy inlining and optimisation | Function boundaries blur | Analyse by behaviour cluster, not by symbol |
| Custom or packed code | Initial lift is incomplete | Identify the unpacking stage before deep work |
| Junk code and dead stores | SSA chains fill with noise | Track only values that reach a sink or branch |

Defensive takeaways for builders:

- Most friction techniques raise analyst time, not analyst failure;
  budget and triage discipline matter as much as tool features.
- Clean structure, named exports, and shipped symbols dramatically
  lower analysis cost, which is why stripped and obfuscated releases
  should be a deliberate, documented decision.
- Security through obscurity alone fails against an IL workflow,
  because data flow survives renaming and layout tricks. Real
  protection comes from server-side checks, sound cryptography, and
  least-privilege design, not from hiding client logic.
- Defenders reviewing their own binaries should run this same
  workflow and measure how long triage takes; that time is a rough
  proxy for what an outside analyst will spend.

## Common mistakes
| Mistake | Why it hurts | Correction |
|---|---|---|
| Reading only HLIL | Flag, width and lifter details vanish | Drop a layer for every load-bearing claim |
| Trusting the first type guess | Errors propagate to every call site | Justify types from at least two use sites |
| Renaming by guess early | Later reading inherits the wrong story | Rename provisionally, confirm, then finalise |
| Skipping triage | Hours spent in library or dead code | Rank functions before deep reading |
| Ignoring analysis warnings | Unresolved jumps mean missing code | Treat warnings as coverage gaps to close |
| Concluding from one function alone | Callers often change the meaning | Always read at least one caller and callee |
| Reporting without addresses | Findings cannot be checked | Address and layer on every claim |
| Patching in the analysis session | Original artefact silently changes | Patch a copy, record bytes, re-analyse |
| Running the sample to save time | Safety and authorisation breach | Stay static unless execution is authorised |
| Treating phi nodes as tool bugs | Real path-dependence is missed | Read both incoming definitions |
| Bulk-applying a plugin's output | Unreviewed labels become false facts | Sample-check plugin results before trusting |
| Saving over the only database | Prior annotation state is lost | Keep versioned saves at phase boundaries |

## Self-check
Before reporting any Binary Ninja analysis as complete, confirm:

- [ ] Target, scope, permission and hash were recorded before analysis.
- [ ] The original artefact is untouched and a copy was analysed.
- [ ] Triage ranked the candidate functions and the ranking is recorded.
- [ ] Entry paths from every reachable entry point were mapped.
- [ ] Each material claim was read at the IL layer suited to it.
- [ ] Load-bearing values were traced in MLIL SSA to their origin.
- [ ] Flag, width and lifter-sensitive claims were checked at LLIL.
- [ ] Types and structures are justified by at least two use sites.
- [ ] Every material finding has two independent supports.
- [ ] Analysis warnings and unresolved jumps were addressed or logged.
- [ ] Patches, if any, were authorised, recorded and re-analysed.
- [ ] Findings follow the Evidence -> Finding -> Path structure.
- [ ] Coverage and negative results are stated honestly.
- [ ] No step relied on executing the sample without authorisation.
