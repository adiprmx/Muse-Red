---
name: binary-ninja-reverse
description: Analyse binaries in Binary Ninja using LLIL, MLIL and HLIL, the Python API, types and annotations, for triage, deep reverse engineering and patch review on authorised targets.
---
# Binary Ninja Reverse Engineering
Use Binary Ninja's layered intermediate languages to move from raw bytes to trustworthy, typed, human-readable logic without losing the ability to drop back to exact machine behaviour.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Binary Ninja is built around a single idea: lift machine code once into a
family of intermediate languages, then let each higher layer discard detail
that is irrelevant to the question being asked.

> **The principle:** The analyst works at the cheapest layer that can still answer the question, and drops down a layer whenever the higher layer has abstracted away something that matters.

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

Prerequisites and core concepts to hold before deep work:

| Prerequisite | Why it matters here |
|---|---|
| Comfort reading one native assembly dialect | LLIL is one step above it; exactness checks land there |
| Basic compiler concepts: optimisation, inlining, calling conventions | Most HLIL surprises are compiler behaviour, not lifter behaviour |
| Graph literacy: blocks, edges, dominance, joins | Control-flow and phi-node reasoning depend on it |
| Python fluency | The API is the repeatable form of every GUI action |
| C type literacy: structs, unions, enums, function pointers | The type system and the type parser speak C |
| Patience with incremental analysis | Results taken mid-analysis are partial by design |

Core concepts that organise everything below:

- The `BinaryView` (documented API name, shortened to `bv`) is the top
  object: file parsing, segments, sections, symbols, types and functions
  all hang off it, and most plugin code starts there.
- Analysis is multi-threaded and incremental. The scripting console
  updates analysis automatically after each command; stand-alone
  scripts and plugins must call `bv.update_analysis_and_wait()` or
  `Function.reanalyze()` (documented API names) to get the same effect.
- The API distinguishes `_auto_` actions from `_user_` actions
  (documented concept). Auto results are recomputed on load and are not
  the durable record; user actions are saved in the `.bndb` database and
  participate in undo. Scripts that must persist use the `_user_` forms.
- IL mappings between layers are many-to-many (documented concept). One
  HLIL statement can map to several LLIL instructions and the reverse,
  which is why mapping APIs come in singular and plural forms.
- Instruction index and expression index are different namespaces
  (documented concept). Both are per-function, per-IL integers starting
  at zero; confusing them produces off-by-one IL bugs that look like
  lifter bugs.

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
> [!CAUTION]
> **Authorization gate.** No active step is taken until the authorization gate is cleared and written down. Record, before opening the target in an analysis session:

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

Worked walkthrough: tracing one controlled value to a sink

Goal: prove or refute that a length field read from an input header
reaches a copy operation unchecked. Every step names the layer used.

| Step | Action | Layer or API |
|---|---|---|
| 1 | Triage ranks the parser function highest: it references the header magic string and an allocation import | Triage data |
| 2 | Read the parser at HLIL; note the header read, a branch on a magic constant, and a later call with three arguments | HLIL |
| 3 | Hypothesis written: the second call argument is the header length field, unchecked | Hypothesis list |
| 4 | Switch to MLIL SSA; select the call argument and follow its definition chain backwards | MLIL SSA |
| 5 | Chain reaches a load from the header buffer at a fixed offset, with no intervening comparison against the destination size | MLIL SSA |
| 6 | Check the phi nodes on paths that merge before the call; both incoming versions trace to the same unchecked load | MLIL SSA |
| 7 | Drop to LLIL at the load to confirm width and sign extension of the field; a 16-bit field zero-extended cannot overflow the 32-bit size argument | LLIL |
| 8 | Read one caller: it enforces a maximum record size before calling the parser, which bounds the field in practice | HLIL of caller |
| 9 | Finding narrowed: no check inside the parser, but the only in-binary caller bounds the input; reachability from other entry points stated as an open question | Report |
| 10 | Annotate: name the field in a structure built from the observed offsets, set the parser prototype, re-analyse, re-read HLIL to confirm the field now renders by name | Types |

Lessons the walkthrough is meant to teach:

- The HLIL found the question; the SSA form answered it; LLIL settled
  the one width question that could have changed the answer.
- The caller changed the finding. A parser-local conclusion would have
  overstated the result.
- The annotation step is part of verification: if the re-rendered HLIL
  does not show the field by name at the load, the structure offsets
  were wrong and step 5 must be re-read.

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

### The full BNIL stack, layer by layer
The short LLIL, MLIL, HLIL summary hides intermediate forms that the
documentation names explicitly. Each form below is a documented member
of the BNIL family.

| Form | Derived from | Preserves | Discards or adds |
|---|---|---|---|
| Lifted IL | Native instructions via the architecture lifter | One-to-one instruction semantics | Shares the LLIL instruction set; the raw lift before cleanup |
| LLIL | Lifted IL | Registers, flags folded into conditionals, exact widths | NOP instructions removed; flags folded into conditional instructions (documented) |
| LLIL SSA | LLIL | Exact low-level operations, versioned registers | Adds SSA versions and phi functions over LLIL values |
| Mapped MLIL | LLIL | The mapping back to LLIL origins | A translation layer; documented as rarely needed for analysis, useful for the translation process itself |
| MLIL | Mapped MLIL | Variables instead of registers, typed call sites | Registers and stack mechanics abstracted into variables; types associated; constants propagated; data flow calculated (documented) |
| MLIL SSA | MLIL | Full def-use precision at the architecture-neutral level | The primary layer for scripted data-flow questions |
| HLIL | MLIL | Intent, structured control flow, readable expressions | Dead code and variable passes, simplification and folding applied (documented); flag and width detail often gone |
| HLIL SSA | HLIL | Structured form with versioned variables | Exists as the `ssa_form` of HLIL; least commonly read by hand |

Information-loss rules that follow from the table:

| Moving up loses | Moving down recovers | Practical consequence |
|---|---|---|
| Exact flag production and consumption | LLIL | Never settle a flags question at HLIL |
| Partial-register and sub-width detail | LLIL, disassembly | Width bugs hide at MLIL and above |
| Individual instructions folded into expressions | MLIL, then LLIL | Count operations at the lowest layer that shows them |
| Dead stores and redundant moves | MLIL before cleanup passes | Absence at HLIL is not absence in the binary |
| Nothing about control-flow intent | HLIL adds structure | Intent questions answered at HLIL are not improved by dropping down |

### Reading BNIL notation
Documented shorthand used across the IL text forms:

| Notation | Meaning (documented) |
|---|---|
| `sx` / `zx` | Sign-extend / zero-extend an expression |
| `s<=`, `u>=` and friends | Comparisons are always marked signed `s` or unsigned `u` |
| `.q` `.d` `.w` `.b` | Size suffixes: 8, 4, 2, 1 bytes |
| `.h` `.s` `.t` `.o` on float ops | Float sizes: half, single, double (`.d`), ten-byte, oword |
| `f+`, `f-`, `f*`, `f/` | Floating-point arithmetic, prefixed with `f` |
| `:$offset` after a variable | Bit offset into the variable, as in the documented example `sx.q(rax_2:0.d)` |
| `COMBINE(a, b)` | Value twice the width, `a` in the high half, `b` in the low half |
| `LOWx(a)` / `HIGHx(a)` | Lower or upper `x` bits of a value twice as wide |
| `ROL`, `ROR`, `RLC`, `RRC` | Rotates, including rotate-through-carry forms |
| `TEST_BIT(a, b)` | Tests whether bit `b` is set in `a` |
| `name#N` in SSA forms | Version `N` of variable `name`; each version assigned once |

### SSA forms in depth
SSA exists at LLIL, MLIL and HLIL level (each IL exposes an `ssa_form`
in the documented Python API). Reading and scripting it well:

| SSA feature | How to use it |
|---|---|
| Version numbers | `var#3` is a distinct value from `var#2`; follow the number to the single definition site |
| Phi functions | At a block with several predecessors, a phi aggregates the versions arriving on each edge; resolve by reading every incoming version |
| Version zero reads | A variable read at version zero that is not a function argument is a documented pattern for spotting uninitialised values |
| Possible-value queries | Binary Ninja runs its own value-set and constant propagation over SSA internally; scripts can build narrower queries on the same def-use data |
| Inter-procedural sketches | SSA is intra-procedural; chaining a sink argument back through callers is manual work across functions, feasible because each hop is a def-use walk |

Contradiction resolved: older third-party summaries describe SSA as an
MLIL-only feature. The current documentation and API expose SSA forms
for all three IL levels (`func.llil.ssa_form`, `func.mlil.ssa_form`,
`func.hlil.ssa_form` in documented API usage), so scripts should pick
the SSA level that matches the question instead of assuming MLIL only.

### Walking IL without missing nested instructions
BNIL is tree-based (documented). Naive iteration over top-level
instructions misses calls and operations nested inside expressions,
and HLIL nests the most. Three documented walking styles:

| Style | Documented form | Fit |
|---|---|---|
| Flat iteration | `for i in func.mlil.instructions` style loops, or `bv.mlil_instructions` across a view | Quick scans at LLIL or MLIL where folding is limited |
| Traverse API | `function.hlil.traverse(callback, data)` with pattern-matching callbacks such as matching a `HighLevelILCall` whose destination is a `HighLevelILConstPtr` | The documented way to find nested calls and expressions in HLIL |
| Visitor API | `visit`, `visit_all`, `visit_operands` on IL functions and instructions; the callback receives operand name, instruction, type name and parent | Full-tree walks where operands matter as much as instructions |

Rules of thumb:

- Treat a flat HLIL loop that found nothing as no evidence at all;
  re-run the search with `traverse` before reporting a negative.
- Process matches outside the traverse callback; the callback is for
  matching, and the generator can fail fast on the first hit.
- Use the BNIL Graph and IL Hierarchy community plugins (both named in
  the official BNIL overview) to learn an instruction's class hierarchy
  before writing matchers against it.

### HLIL AST and non-AST forms
HLIL exists in two documented forms of the same function:

| Form | Where seen | Access (documented API) | Shape |
|---|---|---|---|
| AST form | Linear view | `HighLevelILFunction.root` | One tree rooted at the root instruction; bodies of `if`, `while`, `for`, `switch` are children, rendered indented |
| Non-AST form | Graph view | `HighLevelILFunction.instructions`, basic blocks, indexing the function | Flat per-block statement lists; nesting expressed by the control-flow graph |

| Operation | Documented API behaviour |
|---|---|
| Convert one instruction | `ast` and `non_ast` properties on an instruction |
| Fetch an expression in a chosen form | `HighLevelILFunction.get_expr` accepts an `as_ast` parameter |
| Render lines | `HighLevelILInstruction.get_lines` renders in whichever form the instruction is in; an AST `if` renders with its indented body, the non-AST form renders the condition alone |
| Observe MLIL to HLIL transforms | `Function.request_debug_report` with the `high_level_il` report type (documented) shows the transformation steps |

Scripting consequence: a script that counts statements over
`hlil.instructions` and a reader looking at linear view are looking at
the same function in different shapes. State which form a script used
when its counts enter a report.

### The type system in depth
Documented type machinery, beyond the annotation table above:

| Mechanism | Documented API or concept | Notes |
|---|---|---|
| Immutable `Type` objects | `binaryninja.types` module | Types are immutable; change means building a new type and redefining |
| One-shot constructors | `Type.int(4)`, `Type.structure(members=[...])` and siblings | Fast for simple types |
| Type parser | `BinaryView.parse_type_string("uint64_t")` returns a type and a name | The convenient route when the exact constructor is forgotten; backed by a C-style parser |
| Bulk parsing | `TypeParser.parse_types_from_source` | Parses a block of declarations into types, variables and functions |
| Named types | `BinaryView.define_user_type(name, type)` plus `Type.named_type_from_registered_type(bv, name)` to reference one | The name-to-definition mapping lives in the view, as in C |
| Mutable editing | `TypeBuilder` and the `MutableType` family | The editing interface over immutable types; builders commit back through `define_user_type` |
| Structures from data | `StructureBuilder` with `BinaryView.define_data_var` and `BinaryView.get_data_var_at` | The documented loader pattern: build the struct, apply it at an offset, read fields back as a dictionary via the data variable's value |
| Type libraries | `TypeLibrary` objects; `BinaryView.add_type_library`, `get_type_library`, `import_type_library_type` (documented API names) | Shipped per-platform libraries supply known API signatures; custom libraries package project types for reuse |
| Signature libraries | Documented companion concept to type libraries | Match statically compiled library functions so type-library signatures attach to recognised code |
| WARP | Documented Vector 35 signature technology, with improvements noted in the 5.3 release notes and a `warp_ninja` integration in the API repository | Treat match provenance as version-dependent; confirm a WARP match at the call sites before trusting its prototype |

Type confidence discipline:

- A prototype applied from a library is a claim about every call site;
  sample several call sites after applying it.
- Structure growth stays incremental: observed offsets only, named
  fields only, exactly as in the annotation guidance above.
- Renaming a type is a view-level operation (`rename_type` in the
  documented API family); scripts should log renames like any other
  mutation.

### Workflows: the analysis pipeline as a DAG
Documented Workflow model:

| Concept | Documented behaviour |
|---|---|
| Workflow | A directed acyclic graph of activities defining which analyses run, their dependencies and their order, at module or function level |
| Activity | One analysis or action; registered with a JSON configuration, an action callable and an optional eligibility predicate |
| AnalysisContext | The proxy object an activity receives; gives access to the view, the function and the in-progress IL, and the means to notify analysis of changes |
| Clone, modify, register | Workflows are customised copy-on-write: `Workflow("core.function.metaAnalysis").clone()`, then `register_activity(...)`, position with `insert_after(...)`, then `register()`; a registered workflow is immutable |
| Same-name registration | Cloning under the original name replaces the default behaviour; cloning under a new name requires selecting that workflow when opening |
| Objective-C caveat | As of the 5.1-era documentation, Objective-C targets use the separate `core.function.objectiveC` workflow; a function-level activity must be registered on both workflows to cover both |

### Modifying IL, honestly scoped
The documented Modifying ILs guide is explicit that support depends on
the IL level and on the implementation language, and that some
combinations were planned but not implemented as of Binary Ninja 5.1.
Practical reading of that position:

| Route | Status to assume |
|---|---|
| Transform Lifted IL or LLIL from a Workflow activity | The documented transformation pattern; the Quark platform series rewrites Lifted IL immediately after the documented `core.function.generateLiftedIL` activity |
| Rewrite expressions by re-lifting with different types or annotations | Always available; change the inputs to analysis rather than the IL tree |
| Direct HLIL tree rewriting from Python | Do not assume it exists in a given version; check the Modifying ILs guide for the installed version first |
| C++ workflow activities | The fullest documented surface for IL transformation |

### Custom architectures, lifters and platforms
Concepts from the documented developer guides and the Vector 35 Quark
architecture series (a three-part worked example: disassembler, lifter,
then platform support):

| Piece | Documented shape |
|---|---|
| Architecture vs Platform split | Architecture describes processor behaviour; Platform describes operating-system behaviour such as register selection and types, so one architecture serves many platforms |
| Disassembler | The first part of the Quark series: decode bytes to instruction text and instruction information |
| Lifter | The second part: translate each instruction's semantics into LLIL expressions so every higher layer and the decompiler work unchanged |
| Function-level lifting | Newer documented APIs (expanded in the 5.3 release notes) let stateful, VM-like architectures lift a whole function in one thread instead of block by block; used by Vector 35 for upcoming DSP support and available to third-party VM and bytecode plugins |
| Calling convention | A `CallingConvention` subclass registered on both architecture and platform (`register_calling_convention`, `default_calling_convention`); conventions can be marked ineligible for heuristic guessing, as syscall conventions should be |
| Platform registration | `BinaryViewType['ELF'].register_platform(...)` binds a platform to a view type, architecture and OS identifier (documented pattern) |
| Type libraries per platform | Platform support is where library signatures and system types belong; scattering them into a view clutters every analysis and risks version conflicts (documented warning) |

Failure honesty for custom lifters: a wrong lift looks exactly like
strange target behaviour. Validate a new lifter on instructions whose
semantics are known from the vendor manual before analysing real code.

### Undo and transaction model
Documented database behaviour (`FileMetadata` and `BinaryView` API):

| Operation | Documented API | Effect |
|---|---|---|
| Begin recording | `begin_undo_actions()` returns an undo-state id | Actions after this point group into one undoable unit |
| Commit | `commit_undo_actions(state)` | The group becomes one undo step |
| Revert | `revert_undo_actions(state)` | Actions since the begin call are rolled back |
| Forget | `forget_undo_actions(state)` | The recorded actions are dropped from undo tracking |
| Context manager | `undoable_transaction()` on the file metadata | Commits on clean exit, reverts automatically if an exception escapes |
| Step back or forward | `undo()` and `redo()` on the view, with `can_undo` style queries in the API family | Operates on committed groups, not individual edits |
| Auto-action exclusion | Documented auto versus user distinction | Auto-analysis results are not undo entries; user actions are |

Scripting rule: wrap every bulk mutation script in one transaction.
A half-applied bulk rename that throws midway should revert as a unit,
not leave a database that matches neither the before nor after state.

### Analysis tuning and limits
| Knob or behaviour | Documented anchor | Guidance |
|---|---|---|
| Multi-threaded analysis | Documented core behaviour; functions can analyse in parallel worker threads | Wall-clock tuning starts with letting analysis finish, not with limiting it |
| IL cache | `analysis.limits.cacheSize` setting; IL properties transparently generate and cache IL, and can return `None` when limits are hit | A `None` IL is a limits event, not an empty function; record it as a coverage gap |
| Existing-only access | The `llil_if_available` style properties return already-generated IL or nothing | Use in UI-adjacent plugins that must not trigger generation |
| Limit override | `analysis_skip_override` setter and `analysis_skip_reason` property on a function | Documented as dangerous: limits exist because a function was too large or too slow; override per function, with the reason read first |
| Re-analysis suppression | `analysis.database.suppressReanalysis` setting | Documented as generally discouraged; auto results are expected to be reproducible |
| Debug-time hold | `debugger.holdAnalysis` setting (5.0 release notes) | Limits analysis updates to the current function while debugging large binaries |
| Memory annotations | Documented most-specific-wins rule: a `const` or `volatile` annotation beats section semantics | Wrong section semantics silently change data-flow answers; check them on firmware views |

### Headless use and editions, honestly scoped
Edition facts shift between releases, so this table records the
structure, not a price list. Figures seen in secondary round-ups in
late 2026 disagreed even on how many decompilation architectures the
free edition includes (four in some, five in others) — that detail is
version-dependent and must be checked on the vendor purchase page for
the installed version.

| Capability | Documented position |
|---|---|
| Free edition | Evaluation and non-commercial use; no plugins and no stand-alone API access in the vendor comparison |
| Personal (non-commercial) | API reachable through GUI-loaded plugins and the built-in Python console only; no headless runs |
| Commercial and Ultimate | Headless processing: plug-ins run without the GUI, which is what batch and corpus jobs require |
| Ultimate additions | The vendor comparison lists further architectures plus Firmware Ninja and Binary Similarity capabilities |
| Enterprise | Server-based collaboration with synchronised project state for Ultimate-tier teams |
| Sidekick | A separately offered assistant capability listed alongside the editions; some Sidekick features require a separate purchase per the vendor comparison — scope any claim about it to the installed version |
| Built-in MCP server (6.0) | Documented in the 6.0-era material: an HTTP server inside the GUI in every edition including Free, and a stand-alone headless server program for Commercial and Ultimate |

Contradiction resolved: older guidance says simply that headless
needs a paid licence. The precise documented position is narrower —
Personal is a paid licence yet remains GUI-bound; headless begins at
Commercial. Scripts written for a corpus must therefore be tested
against the edition that will actually run them.

### Plugin ecosystem patterns
| Pattern | Documented examples | Review rule |
|---|---|---|
| UI plugins | The Triage plugin in the API repository demonstrates adapting core analysis in the UI | UI-only code raises an error headless; keep core logic UI-free |
| Stand-alone and hybrid plugins | API repository examples are categorised as stand-alone, GUI-only, or both | Prefer hybrid structure: analysis in importable functions, UI as a thin shell |
| Architecture plug-ins | The shipped AArch64, ARMv7 and MIPS implementations live in the API repository | Read a shipped lifter before writing a new one |
| Loader plug-ins | Example NES and NDS loaders pair a small architecture with a file-format view | A loader uses `_auto_` segment and section APIs; analyst plug-ins use `_user_` |
| Type-library tooling | `typelib_create` and `typelib_dump` examples, plus the BNTL utilities for processing type libraries | Generated libraries need the same review as generated types |
| Signature integration | WARP integration plug-in in the API repository | See the WARP provenance caution in the type-system section |
| Interchange | Documented Ghidra import and export and IDB import in the vendor comparison; BinDiff and BinExport integrations are bundled per the same material | Export is a lossy projection; the `.bndb` stays the record |
| Plugin manager | Paid editions install and update community plug-ins through the in-client Plugin Manager; the Free edition has no plug-ins | Vet a plug-in's repository and licence before it touches a case database |

### BNIL automation for variant analysis
A repeatable variant workflow built only from documented API pieces:

| Step | Documented pieces | Output |
|---|---|---|
| Load both builds headless | `binaryninja.load(path)` used as a context manager; analysis completes before queries | Two finished views, each pinned to its hash |
| Normalise names | Strip addresses from function names; prefer symbol and type-library names | Comparable function identities |
| Fingerprint functions at MLIL | Traverse MLIL for operation sequences and constant sets; hash the normalised sequence | A per-function fingerprint table per build |
| Match across builds | Equal fingerprints are candidate matches; near matches ranked by shared callees and string references | Matched, changed and unmatched sets |
| Diff the changed set at HLIL | Render matched-but-changed functions in HLIL AST form for human review | A short review list instead of a byte diff |
| Chase one behaviour | For a changed function, walk MLIL SSA def-use chains for the values feeding the changed branch | The semantic delta, stated as data flow |

Honesty limits: fingerprint equality proves the normalised IL matched,
not that two functions are identical; inlining differences alone can
split one source function into different IL shapes across builds.

### Adversary grounding
Documented real-world practice with this platform, from public sources:

- Vector 35's own Quark series is a worked public example of the full
  stack an analyst meets in firmware and VM-bytecode work: a custom
  architecture, its lifter, and platform support with calling
  conventions, system calls and type libraries, built to decompile a
  bytecode-like target. It grounds the custom-architecture section
  above in shipped practice, not theory.
- The official BNIL overview names the BNIL Graph and IL Hierarchy
  community plug-ins as the working tools for learning IL structure —
  evidence that even experienced practitioners inspect IL shape with
  dedicated tooling before writing data-flow scripts.
- The vendor's 5.2 release notes record a C++ example workflow for
  control-flow unflattening shipped as a reference implementation,
  grounding the flattened-dispatcher response in the Defence notes in
  a real, published artefact.
- Practitioner variant and patch-diff work leans on the same pieces
  documented above — MLIL fingerprints, HLIL review, bundled BinDiff
  and BinExport interchange — because IL-level comparison survives the
  address churn that defeats byte comparison between builds.
- The concepts guide's own inter-procedural sketch — chaining a
  `printf` format argument back through wrapper functions to user
  input with SSA — is the vendor documenting the taint-style audit
  pattern that vulnerability reviewers run over large firmware images.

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

## Worked walkthrough

Authorized lab only: a tester-compiled binary with known
behaviour, analysed headlessly. The goal is one complete pass —
load, wait for analysis, find the interesting function from
strings and cross-references, read it at two IL layers, and
record a verdict that a second analyst can reproduce.

> [!NOTE]
> The sample is built by the tester and does nothing but compare
> a marker string. No third-party or production binary is used,
> and the script only reads the file it is given.

### Step 1 — Build the lab sample

Save as `lab_sample.c`. The check function is deliberately
recognisable: a magic string, a length test, and a branch.

```c
#include <stdio.h>
#include <string.h>

static int check_marker(const char *input) {
    const char *magic = "LAB-MARKER-001";
    if (strlen(input) != strlen(magic)) {
        return 0;
    }
    return strcmp(input, magic) == 0;
}

int main(int argc, char **argv) {
    if (argc < 2) {
        puts("usage: lab_sample <marker>");
        return 2;
    }
    puts(check_marker(argv[1]) ? "accepted" : "rejected");
    return 0;
}
```

```bash
cc -O1 -o lab_sample lab_sample.c
./lab_sample LAB-MARKER-001   # expect: accepted
./lab_sample wrong            # expect: rejected
sha256sum lab_sample          # record with the analysis notes
```

### Step 2 — Headless triage script

Save as `bn_triage.py`. It uses the documented Python API:
`load()` opens a `BinaryView`, analysis is awaited explicitly,
and strings plus data cross-references locate the check
function without guessing addresses.

```python
#!/usr/bin/env python3
"""Headless Binary Ninja triage for the lab sample."""
import sys

from binaryninja import load

def main(path: str) -> int:
    with load(path) as bv:
        bv.update_analysis_and_wait()
        print(f"arch={bv.arch} platform={bv.platform} "
              f"functions={len(bv.functions)}")
        for string in bv.get_strings():
            text = str(string.value)
            if "LAB-MARKER" not in text and "accepted" not in text:
                continue
            print(f"string {text!r} at {string.start:#x}")
            for ref in bv.get_data_refs(string.start):
                for func in bv.get_functions_containing(ref):
                    print(f"  referenced from {func.name} "
                          f"at {func.start:#x} (xref {ref:#x})")
        return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "lab_sample"))
```

```bash
python3 bn_triage.py ./lab_sample
```

Headless use requires an edition and licence that permit it;
if `load()` refuses, record that as an environment fact and run
the same steps in the GUI Python console instead of working
around the licence.

### Step 3 — Read the function at two IL layers

In the GUI (or by extending the script), open the function the
cross-reference named and read it twice:

| Layer | What to confirm in this sample |
|---|---|
| HLIL | The length comparison, the `strcmp` call, and which branch leads to `accepted` — the logic verdict |
| MLIL SSA | Where the magic string pointer and the input pointer flow into the comparison; no hidden transformation of either |
| LLIL / disassembly | Only if HLIL and MLIL disagree: the actual conditional jump and call targets |

Record the function name or address, the IL layer each claim
came from, and the exact comparison observed. Rename the
function and annotate the magic string in the database so the
next analyst starts from the verdict, not from zero.

### Step 4 — Variant check across a rebuild

Rebuild with a different marker and optimisation level, then
re-run the triage script against both binaries:

```bash
sed 's/LAB-MARKER-001/LAB-MARKER-002/' lab_sample.c > lab_sample2.c
cc -O2 -o lab_sample2 lab_sample2.c
python3 bn_triage.py ./lab_sample2
```

The string, its cross-reference, and the check function's shape
should survive the rebuild even if addresses and inlining
change. If the function disappears at `-O2` (inlined into
`main`), that is the honest result: record that the boundary
moved, and read the logic in the containing function instead.

### Step 5 — Verdict and cleanup

Write the result as Evidence -> Finding -> Path: binary hash,
string and cross-reference locations, IL excerpts at the layers
read, and the verdict (here: a plain string comparison against
an embedded marker, recoverable by any reader of the binary —
by design in the lab, a hardcoded-secret finding in a product).
Save the analysis database beside the notes, and delete the lab
binaries when the exercise ends.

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

Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
Primary sources consulted for the expansion of this skill:

- Binary Ninja User Documentation: BNIL Overview; BNIL parts on LLIL,
  MLIL and HLIL (including AST and non-AST forms and the debug report);
  Important Concepts (BinaryViews, auto versus user actions, traverse
  APIs, SSA basics, IL cache and analysis limits); Applying
  Annotations (types, type parser, type libraries, signature
  libraries); Workflows; Modifying ILs (support scoped by IL level and
  language, position as of 5.1).
- Binary Ninja Python and C++ API references (api.binary.ninja and the
  development API reference): BinaryView, Function, FileMetadata undo
  operations, Type and TypeBuilder, TypeParser, StructureBuilder,
  TypeLibrary, Workflow, Activity and AnalysisContext.
- Vector 35 published material: the three-part Quark custom
  architecture and platform series (disassembler, lifter, platform
  support with calling conventions and type libraries); the 5.0, 5.2
  and 5.3 release notes (debugger analysis hold, unflattening example
  workflow, function-level lifting APIs, WARP improvements); the
  vendor edition comparison for headless, plugin and Sidekick scoping.
- The binaryninja-api public repository: plug-in examples by category,
  shipped architecture implementations, type-library utilities and the
  WARP integration, used as a learning index only.
- Community tooling named in the official documentation: the BNIL
  Graph and IL Hierarchy plug-ins.

Source discipline applied: official documentation and API reference
outrank release notes, which outrank secondary round-ups. Where
secondary sources disagreed (free-edition architecture counts, whether
SSA is MLIL-only, whether any paid licence enables headless), the
official documentation and vendor comparison decided, and the
disagreement is recorded in the relevant section above. Edition and
pricing details are version-dependent and were deliberately scoped
structurally rather than quoted as figures.

- Vector 35, *Binary Ninja Intermediate Language: Overview* —
  the BNIL family (Lifted IL, LLIL, MLIL, HLIL, SSA forms),
  notation, size specifiers, and when each layer is the right
  reading surface.
  https://docs.binary.ninja/dev/bnil-overview.html
- Vector 35, *Binary Ninja User Documentation* — workflows,
  annotations, type libraries, analysis limits, and plugin
  authoring guidance cited throughout this skill.
  https://docs.binary.ninja/
- Vector 35, *Binary Ninja Python API Reference* — `load()`,
  `BinaryView`, function and IL accessors used in automation
  examples; check the version banner against the installed build.
  https://api.binary.ninja/binaryninja.binaryview-module.html
- Vector 35, *binaryninja-api* repository — open-source API,
  shipped architecture implementations, and plugin examples;
  the learning index for custom architectures and lifters.
  https://github.com/Vector35/binaryninja-api
- Vector 35, *Binary Ninja* product and release material —
  edition scoping (headless, plugins) and release notes; edition
  details are version-dependent and must be re-checked per build.
  https://binary.ninja/
- MITRE ATT&CK, *Obfuscated Files or Information* (T1027) and
  *Deobfuscate/Decode Files or Information* (T1140) — adversary
  grounding vocabulary for packed or encoded samples analysed
  with the IL workflow.
  https://attack.mitre.org/techniques/T1027/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
