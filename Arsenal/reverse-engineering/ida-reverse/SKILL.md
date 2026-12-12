---
name: ida-reverse
description: Deep static analysis of native binaries with IDA Pro and Hex-Rays: database setup, decompilation, xrefs, type recovery, FLIRT, patching, and IDAPython automation for authorized assessments.
---

# IDA Pro Reverse Engineering

Use IDA Pro and Hex-Rays to turn an unknown native binary into a named, typed, commented database that supports a defensible finding.

## Overview

IDA Pro is an interactive disassembler that builds a persistent database
(the `.i64` file) around a binary: code, data, names, types, comments, and
cross-references all live in that database and improve as the analyst works.
Hex-Rays adds a decompiler that lifts machine code into C-like pseudocode,
which is where most reading happens once the database is healthy.

The value of IDA is not any single view. It is the feedback loop:

- Disassembly gives ground truth at the instruction level.
- The decompiler gives readable control flow and expressions.
- Cross-references connect producers and consumers of data.
- Types and names propagate: fixing one prototype can clean up dozens of
  call sites at once.
- The database records every improvement, so analysis is cumulative and
  can be handed to another analyst without starting over.

This skill covers the full working method:

| Stage | Main question it answers |
|---|---|
| Database setup | Is the binary loaded with the right processor, loader, and base? |
| Survey | What kind of program is this, and where is the interesting logic? |
| Navigation | How do I move between code, data, and references without losing place? |
| Decompilation | What does this function actually compute? |
| Data-flow tracing | Where does this value come from, and where does it go? |
| Type recovery | What are the real structures behind these offsets? |
| Signatures | Which functions are known library code I can stop reading? |
| Patching | What byte change tests or demonstrates the hypothesis? |
| Automation | Which repeated steps should IDAPython do instead of me? |

> **The principle:** IDA is a commercial tool and the database is the deliverable-grade artifact of an engagement.

Treat it with the same care as a report:
save often, keep the original binary untouched, and record provenance.

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites and core concepts the operator is assumed to hold:

| Prerequisite | Why it matters here |
|---|---|
| Assembly fluency for the target processor | The listing is ground truth; pseudocode is checked against it |
| Calling conventions and stack layout | Prototypes, stack-pointer deltas, and argument recovery depend on them |
| The target file format (PE, ELF, Mach-O) | Loader choices, segments, and relocations are format-driven |
| C type system (structs, unions, enums, function pointers) | IDA types are declared in C-like syntax and propagate as C types |
| Comfort with a hex editor and byte patterns | Patching, pattern search, and raw-image work are byte-level |

Core concepts used throughout this file:

| Concept | Meaning in IDA |
|---|---|
| Database (`.idb` / `.i64`) | The persistent analysis artifact; 64-bit databases use `.i64` |
| `ea_t` address | The linear address type every API and note in this file uses |
| Item / head | A database item (instruction, data definition) and its start address |
| Segment | A contiguous address range with class, permissions, and bitness |
| Type library (`til_t`) | The container holding named types; the per-database one is the local types |
| Microcode | The Hex-Rays intermediate representation a function is lifted into before pseudocode is produced |
| Ctree | The abstract syntax tree built from mature microcode that is printed as pseudocode |
| FLIRT | Offline byte-pattern recognition of known library functions |
| Lumina | Online, hash-based function-metadata recognition introduced in IDA 7.2 |

## When to use

Use this skill when:

| Situation | Why IDA fits |
|---|---|
| A native PE, ELF, Mach-O, or firmware image needs deep static analysis | Mature loaders and processor modules for most targets |
| Pseudocode reading speed matters more than raw listing speed | Hex-Rays output is the fastest route to intent |
| A large binary needs long-lived, cumulative annotation | The database persists names, types, and comments |
| Library code must be separated from first-party logic | FLIRT signatures and Lumina-style recognition |
| Precise byte or instruction patching is required | Patching works at address level with an audit trail |
| A script must repeat an analysis step across many functions | IDAPython has full access to the database API |
| Two versions of a binary must be compared function by function | Stable addresses, names, and graphs support diffing |

Do not reach for IDA first when:

| Situation | Better first step |
|---|---|
| Only a file-type or hash triage question exists | A quick file identification pass |
| The binary is managed code (pure .NET or JVM bytecode) | A managed-code decompiler will read it more directly |
| The question is purely dynamic ("what does it do when run?") | A debugger or sandbox trace, then IDA for the static follow-up |
| The sample is a tiny shellcode blob | A lightweight disassembler may be faster to spin up |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the authorization gate in writing:

| Field | What must be recorded |
|---|---|
| Target | Exact file name, size, and cryptographic hash of the binary |
| Scope | Which questions the analysis must answer, and which it must not |
| Permission | Who authorized the work and on what basis |
| Handling | Where the database and any patched copies may be stored |
| Limits | Any ban on execution, patching, or external lookups |

Authorized use only. Work is limited to:

- Binaries the analyst owns or wrote.
- Capture-the-flag or training targets provided for analysis.
- Binaries the owner has formally engaged the analyst to assess,
  within the written scope of that engagement.

Rules that follow from the gate:

- If target, scope, or permission is not recorded, stop at passive
  reading of this skill and record them first.
- A patched binary is a new artifact: never overwrite the original,
  and never distribute a patched copy outside the recorded scope.
- Executing the sample, even under a debugger, is an active step
  separate from static analysis and needs its own scope confirmation.
- Hashes are the identity of the target. If the hash changes, the
  recorded authorization no longer provably covers the file in front
  of you; re-record before continuing.

## Workflow

```mermaid
flowchart TD
    A["1 · Intake and hashing"] --> B["2 · Database creation"] --> C["3 · Survey"] --> D["4 · Anchor and navigate"] --> E["5 · Deep function analysis"] --> F["6 · Cross-reference and data-flow mapping"] --> G["7 · Signature pass"] --> H["8 · Patching (only when in scope)"] --> I["9 · Automation and export"] --> J["10 · Reporting"]
```

### Phase 1 - Intake and hashing

1. Copy the target into a dedicated case folder; work on the copy.
2. Compute a strong hash and record file size and format.
3. Note the source of the file and the authorization record.
4. Decide in advance where the database, exports, and notes will live.

### Phase 2 - Database creation

1. Open the binary and let the loader dialog appear.
2. Confirm the detected format (PE, ELF, Mach-O, raw binary, firmware).
3. Confirm or correct the processor module (see Techniques).
4. For raw images, set the loading address and segment layout manually.
5. Accept the default analysis options for a first pass unless the
   binary is huge, in which case defer full analysis and load first.
6. Save the database immediately after load so a crash costs nothing.

### Phase 3 - Survey

1. Read the entry points: program start, exported functions, TLS
   callbacks, constructors, and any loader-registered initializers.
2. Review segments: names, permissions, and sizes. Executable data
   segments and writable code segments are both worth a note.
3. Review imports grouped by capability: file, network, crypto,
   process, registry or configuration, memory, and anti-analysis.
4. Review exports for DLLs and drivers; exports are the public contract.
5. Scan strings, then rank them: URLs, paths, error messages, format
   strings, and embedded commands outrank UI text.
6. Note the functions with the highest reference counts; heavily
   referenced helpers are usually worth naming early.

### Phase 4 - Anchor and navigate

1. Pick anchor points from the survey: an interesting string, import,
   or exported function.
2. Follow cross-references from the anchor into the code that uses it.
3. Rename the first functions you understand, even tentatively, using
   a consistent convention (see Techniques).
4. Bookmark or comment every dead end so it is not re-walked later.

### Phase 5 - Deep function analysis

1. Read the decompiler output for the target function end to end.
2. Drop to disassembly wherever pseudocode looks wrong, hides a cast,
   or omits a side effect.
3. Trace arguments backward to callers and the return value forward
   to consumers.
4. Recover structures and prototypes as soon as offset patterns repeat.
5. Re-read the function after each type or rename change; propagation
   often resolves neighbouring functions for free.

### Phase 6 - Cross-reference and data-flow mapping

1. For each key global, buffer, and string, enumerate all references.
2. Classify each reference as read, write, address-taken, or call.
3. Build the producer-to-consumer chain for any value in a finding.
4. Record the chain with addresses so another analyst can replay it.

### Phase 7 - Signature pass

1. Apply FLIRT signatures matching the compiler and libraries in use.
2. Re-check the unknown-function list; it should shrink to mostly
   first-party logic.
3. Manually verify a sample of signature hits before trusting them in
   bulk, especially for statically linked or stripped builds.

### Phase 8 - Patching (only when in scope)

1. State the hypothesis the patch is meant to test.
2. Record the original bytes at the patch address.
3. Apply the smallest patch that tests the hypothesis.
4. Export the patched copy under a new name; never overwrite the input.
5. Diff the patched copy against the original to prove only the
   intended bytes changed.

### Phase 9 - Automation and export

1. Script any step you have done by hand more than a few times.
2. Export function lists, decompilation of key functions, and graphs
   needed for reporting.
3. Save the database and record its hash alongside the target hash.

### Phase 10 - Reporting

1. Convert notes into Evidence -> Finding -> Path entries.
2. Verify every address cited in the report still resolves in the
   saved database.
3. State what was not analysed and why.

### Worked walkthrough - from a string anchor to a proven finding

A complete, small pass over one capability, showing the phases in
sequence. Addresses are illustrative placeholders for the method, not
a real sample.

| Step | Action | Result recorded |
|---|---|---|
| 1 | Hash the target, record authorization gate, copy into case folder | Target hash and scope in notes |
| 2 | Load with the auto-detected PE loader and `metapc` processor; save database immediately | Clean first-pass database |
| 3 | Survey strings; a URL-like string stands out | Anchor string address noted |
| 4 | Open cross-references to the string | One referencing function found |
| 5 | Decompile that function; it builds a request and calls an imported send routine | Tentative name `build_and_send_beacon` applied |
| 6 | The buffer argument shows as raw offset arithmetic in three places | Struct recovery triggered (step 7) |
| 7 | Collect offsets and widths; declare the struct in local types; apply it to the buffer variable | Field accesses replace offset math; two neighbouring functions also clean up |
| 8 | Trace the buffer backward: filled from a decoded config block; forward: passed to the send import | Producer-to-consumer chain recorded with addresses |
| 9 | Verify the load-bearing pseudocode lines in the listing (length check before the copy) | Finding confirmed at instruction level, not just pseudocode |
| 10 | Apply FLIRT for the toolchain; sample-verify hits | Library noise removed from the unknown list |
| 11 | Export the function decompilation and xref list; save database and hash it | Evidence -> Finding -> Path entry written |

Lessons the walkthrough is meant to teach:

- The string anchor, not a guess about `main`, chose the entry point.
- One struct declaration did more work than an hour of renaming.
- The finding was only claimed after the listing check in step 9.

## Techniques

### Processor and loader selection

| Target | Processor module | Watch for |
|---|---|---|
| Windows x86 PE | PC / metapc, 32-bit | Packed imports, TLS callbacks running early |
| Windows x64 PE | PC / metapc, 64-bit | Exception directory drives function boundaries |
| Linux ELF ARM64 | ARM 64-bit | Endianness usually little; check the header, do not assume |
| Linux ELF MIPS | MIPS family | Delay slots change how control flow reads |
| Mach-O universal | Per-slice selection | Pick the slice that matches the device under assessment |
| Raw firmware blob | Manual segment setup | Wrong base address makes every absolute reference wrong |
| Bootloader image | Processor plus manual entry | Vector tables are data first, code second |
| UEFI module | PE with firmware context | Entry point conventions differ from normal applications |

Edge cases:

| Condition | Handling |
|---|---|
| Wrong processor chosen at load | Close without saving, reload; early fixes on a wrong decode poison the database |
| Overlapping or merged segments | Split segments before analysis; segment permissions drive code/data decisions |
| Packed binary, near-empty imports | Static survey is unreliable; note the packer evidence and plan an unpacking step |
| Stripped binary, no symbols | Lean on strings, imports, and call-graph shape; expect slower naming |

### Navigation essentials

| Action | Method | Use |
|---|---|---|
| Jump to address | Go-to-address dialog | Returning to a recorded address from notes |
| Follow reference | Double-click a name or address | Walking from data to code and back |
| Cross-reference list | Xref view on a symbol | Enumerating every user of a function or global |
| Back / forward | Navigation history | Retracing a walk without losing the thread |
| Function list filter | Name substring search | Finding candidates in a large database |
| Graph view | Flow chart of one function | Reading branch-heavy logic |
| Proximity view | Call/data neighbourhood graph | Seeing how anchors connect |
| Text search | Search over listing text | Finding instructions, constants, or comments |
| Byte pattern search | Hex pattern with wildcards | Locating code or data by signature bytes |
| Immediate value search | Search for a constant | Finding every site that uses a magic number or flag |

### Reading Hex-Rays decompilation

| Pseudocode signal | Likely meaning | Verify in disassembly |
|---|---|---|
| `__int64` returns everywhere | Prototypes not yet recovered | Check the actual register use at returns |
| Casts stacked on one value | Type conflict the decompiler cannot resolve | Inspect the memory access width |
| `LOBYTE`, `HIBYTE` noise | A wider value accessed by parts | Look for the full-width access nearby |
| While(1) with breaks | Switch or state machine flattened | Compare against the jump table |
| Missing call arguments | Wrong or absent prototype | Count pushed or register arguments at the call site |
| Variable reused for unrelated values | Two source variables merged | Check live ranges; split by renaming and retyping |
| Signed/unsigned confusion | Comparison semantics guessed | Read the actual conditional jump mnemonic |
| Function shown as data call | Indirect call through a table | Resolve the table entry type |

Decompiler discipline:

- Pseudocode is a hypothesis. Any line that carries a finding must be
  confirmed against the disassembly at least once.
- Fix prototypes before fighting expressions; most noise is type debt.
- Rename variables by role (`socket_fd`, `key_len`), not by type alone.
- Use the decompiler's local variable mapping to jump between a
  pseudocode variable and its assembly occurrences.

### Cross-references and data-flow tracing

| Xref type | Meaning | Typical use |
|---|---|---|
| Code call | One function calls another | Building the call graph |
| Code jump | Control transfer without call semantics | Switch targets, tail calls, thunks |
| Data read | Code reads the item | Finding consumers of a constant or table |
| Data write | Code writes the item | Finding producers and initializers |
| Data offset | Address of the item is taken | Tables, callbacks, vtables, string pointers |

Tracing method:

1. Backward trace: from a value's use, follow definitions until a
   source appears (input, constant, import return, global init).
2. Forward trace: from a source, follow every use until sinks appear
   (comparison, copy, network send, file write, free).
3. At each function boundary, record the argument register or stack
   slot carrying the value; boundaries are where traces get lost.
4. Mark sanitizers and validators on the path explicitly; a finding
   usually turns on whether one exists and whether it is correct.

Edge cases:

| Condition | Handling |
|---|---|
| Value passes through a heap struct | Recover the struct first; offsets are the trace |
| Value transformed by a helper | Analyse the helper once, name it, reuse the conclusion |
| Indirect call breaks the chain | Resolve the function pointer's assignments, then continue |
| Trace explodes in size | Bound the depth, record the cut point, and say so in the report |

### Struct and type recovery

Signals that a structure exists:

| Signal | Interpretation |
|---|---|
| Repeated `[reg + constant]` accesses from one base | Fields of one allocation |
| Same offsets used across several functions | A shared type, worth declaring once |
| A size constant passed to an allocator near the accesses | Approximate struct size |
| Constructor-like function zeroing many offsets | Field map plus initialization order |
| Paired getter/setter functions | Field semantics and naming hints |

Recovery procedure:

1. Collect every offset used with the base pointer and its access width.
2. Draft the struct in the local types editor with placeholder names.
3. Apply the type to the base variable in the decompiler.
4. Re-read: correct fields turn arithmetic into named field accesses.
5. Iterate on misfits; a cast that survives typing usually marks a
   union, a nested struct, or a wrong offset.
6. Recover enums the same way: repeated small constants compared
   against one field are an enum until proven otherwise.

| Type fix | Payoff |
|---|---|
| Correct function prototype | Arguments appear at every call site |
| Pointer depth corrected | Double dereferences stop looking like arithmetic |
| Array type on a buffer | Indexing replaces raw offset math |
| Function pointer typedef | Indirect calls become readable and traceable |
| Signedness corrected | Comparisons in pseudocode match the real jumps |

### Renaming and commenting discipline

| Element | Convention |
|---|---|
| Function, understood | Verb-led name: `parse_config_block` |
| Function, tentative | Name plus uncertainty kept in the comment, not the name |
| Global | Noun with scope: `g_session_table` style prefix if the project uses one |
| Local variable | Role name: `retry_count`, `header_len` |
| Struct field | Domain term from strings or usage, else offset-based placeholder |
| Label | Only for states or loop roles a comment cannot carry |

Comment rules:

- Comment the why and the evidence, not a restatement of the instruction.
- Put repeatable comments on items referenced from many places.
- Record negative results ("checked: no other writers") - they save
  the next analyst real time.
- Never let a comment claim more certainty than the analysis has.

### FLIRT signatures

| Step | Detail |
|---|---|
| Identify the toolchain | Compiler and library hints from strings, imports, and code idioms |
| Apply matching signatures | Use the signature sets for that compiler and runtime |
| Review collisions | Name conflicts get resolved in favour of verified hits |
| Verify samples | Decompile several matched functions and confirm they behave as named |
| Create local signatures | For a recurring in-house library, build a signature file from a known build |

Limits: signatures identify known code; they say nothing about whether
that code is used safely. A matched crypto routine is still worth a
call-site review.

### Patching

| Patch kind | Example use | Risk |
|---|---|---|
| Single conditional jump inversion | Test a check's effect on behaviour | Easy to invert the wrong branch; verify polarity in the listing |
| NOP out a call | Skip a reporting or integrity routine for a test | Side effects of the call are also skipped |
| Return-value stub | Force a function to a fixed result | Callers may depend on its other outputs |
| Byte edit in data | Change a constant, limit, or flag | May be covered by integrity checks elsewhere |
| Instruction replacement | Swap one operation for another | Length differences require padding discipline |

Patching rules:

- Record address, original bytes, new bytes, and reason for every patch.
- Apply patches to a copy and export through the apply-patches function
  so the change list is explicit.
- Re-disassemble the patched region before running anything.

### IDAPython automation patterns

| Pattern | Use |
|---|---|
| Iterate functions | Apply a check or rename rule database-wide |
| Iterate xrefs | Collect every call site of a target API |
| Read bytes and decode | Extract a config blob or table for offline parsing |
| Batch rename from a map | Apply names produced by another analysis pass |
| Prototype application | Set types from a prepared declaration list |
| Comment sync | Push findings from notes into the database |
| Headless run | Execute a script against a database without the GUI |

Scripting discipline:

- Keep scripts idempotent: running one twice must not corrupt names
  or duplicate comments.
- Print a summary count of changes and write it into the notes.
- Guard destructive loops with a dry-run mode that only reports.
- Use the documented IDA API modules for the installed version; API
  names change between major releases, so verify against the local
  installation rather than memory.

### Database hygiene and recovery

The database is the work product; hygiene failures lose hours.

| Practice | Detail |
|---|---|
| Save at phase boundaries | A saved database survives crashes, bad scripts, and wrong bulk edits |
| Keep the unpacked working files | IDA may keep database components unpacked while open; do not delete them mid-session |
| Pack / snapshot before risky passes | A packed copy taken before a bulk script or signature pass is the rollback point |
| One binary, one database lineage | Never copy a database across different builds of a target; start fresh and port markup |
| Record IDA and decompiler versions | Output differs between releases; the version is part of reproducibility |
| Watch for database corruption signs | Missing items, impossible xrefs, or repeated internal errors mean: reload from the last good save, not more edits on top |
| Keep the original binary read-only | Prevents any tool or script from mutating the evidence file |

### Processor modules and loaders in depth

IDA separates three decisions that are easy to conflate:

| Decision | Owned by | Consequence if wrong |
|---|---|---|
| File container parsing | The loader (for example the PE, ELF, or Mach-O loader) | Missing sections, wrong image base, imports not reconstructed |
| Instruction decoding | The processor module (for example `metapc`, ARM, MIPS) | Every downstream view decodes garbage |
| Compiler / ABI assumptions | Compiler settings and type libraries | Wrong argument passing, wrong struct alignment, misleading pseudocode |

Loader-specific notes:

| Loader situation | Documented behaviour to rely on |
|---|---|
| PE with PDB available | Symbol information can name functions and types; verify it matches the binary version before trusting it |
| ELF with relocations | Relocation handling decides whether absolute addresses resolve; stripped does not mean relocation-free |
| Mach-O universal (fat) binary | One slice is loaded per database; record which slice was chosen |
| Raw binary / firmware | No loader metadata exists: the analyst supplies processor, base, segments, and entry points, and every one is a hypothesis to record |
| Bochs configuration (`bochsrc`) | A dedicated loader path exists for disk-image debugging setups; the disk image, not a PE, is the load unit |

Re-analysis triggers: after fixing segments, entry points, or the
processor choice, re-run analysis explicitly; IDA does not silently
redo work invalidated by a setup change.

### Hex-Rays microcode and maturity levels

The decompiler does not translate assembly directly to C. It lifts a
function to microcode (`mba_t`, an array of micro-blocks `mblock_t`
holding micro-instructions `minsn_t` with micro-operands `mop_t`),
optimises it through documented maturity levels, then builds the
ctree that is printed as pseudocode. The maturity levels, from the
Hex-Rays SDK enumeration `mba_maturity_t`:

| Level | Documented meaning |
|---|---|
| `MMAT_ZERO` | Microcode does not exist yet |
| `MMAT_GENERATED` | Microcode generated from the disassembly |
| `MMAT_PREOPTIMIZED` | Preoptimization pass complete |
| `MMAT_LOCOPT` | Local optimisation of each basic block complete; control-flow graph ready |
| `MMAT_CALLS` | Call arguments detected |
| `MMAT_GLBOPT1` | First pass of global optimisation performed |
| `MMAT_GLBOPT2` | Most global optimisation passes done |
| `MMAT_GLBOPT3` | All global optimisation complete; microcode is fixed |
| `MMAT_LVARS` | Local variables allocated; ready for ctree generation |

Operator uses of maturity:

| Use | Why the level matters |
|---|---|
| Reading microcode dumps for a stubborn function | Earlier levels show what the lifter actually produced before optimisation hid it |
| Writing a microcode optimiser plugin (`optinsn_t`, `optblock_t`, `optval_t` hooks) | A rule must fire at the level where its pattern still exists; firing too late means the pattern was already rewritten |
| Diagnosing a decompiler artefact | Knowing whether a merge happened in local or global optimisation tells you where the wrong assumption entered |
| Deobfuscation work | Published microcode tooling operates at named levels; matching the documented level is what makes a recipe reproducible |

Contradiction resolved: some third-party material lists maturity
names with extra or renamed stages. The SDK enumeration above is the
authority; plugin frameworks that add their own pass labels are
describing their passes, not new Hex-Rays levels.

### Type system in depth - `tinfo_t`, UDTs, and type libraries

Per the IDAPython reference for `ida_typeinf`, types are represented
by `tinfo_t` objects, which can describe a simple type, a complex
type (structure, enum, union, typedef), an array, or a function
prototype. The key containers:

| Object | Role |
|---|---|
| `til_t` | A type information library holding types in serialized form |
| `tinfo_t` | One type; queried with methods such as `is_struct()`, `get_size()`, `get_named_type()` |
| `udt_type_data_t` | The details of a structure or union: a vector of members (`udm_t`), obtained via `get_udt_details()` |
| `enum_type_data_t` | The details of an enum: a vector of members (`edm_t`), via `get_enum_details()` |
| `func_type_data_t` | The details of a function prototype, via `get_func_details()` |
| `ptr_type_data_t` / `array_type_data_t` | Pointer and array details, via `get_ptr_details()` / `get_array_details()` |

Vocabulary that prevents real mistakes:

| Term | Meaning |
|---|---|
| UDT | User-defined type: a structure or union (not an enum) |
| UDM | A member of a UDT |
| EDM | A member of an enum |
| Attached `tinfo_t` | Bound to a type in a `til_t`; editing it edits the library entry |
| Detached `tinfo_t` | Standalone; used freely, but a complex type needs a library context to persist |
| Local types | The per-database type library shown in the Local Types view |
| Ordinal | The numeric identifier of a type within a library |

Type workflows:

| Workflow | Steps |
|---|---|
| Declare from C syntax | Write the declaration, parse it with `ida_typeinf.parse_decl()`, apply with `ida_typeinf.apply_tinfo()` using `TINFO_DEFINITE` for a confident application |
| Build a struct programmatically | Fill a `udt_type_data_t` with `udm_t` members (name, offset, size, member `tinfo_t`), create the `tinfo_t`, then name it into the local library |
| Import a header | Parse a real header through the type parser so offsets and alignment come from the compiler's own layout rules |
| Fix a prototype | Edit the function type, not call sites; propagation repairs every caller the decompiler re-renders |
| Resolve a surviving cast | Treat it as a type-debt marker: wrong member type, a union, a nested struct, or a wrong offset - in that order of likelihood |

Alignment and packing are part of the type, not decoration: a struct
that is one padding byte wrong produces confident, wrong field names
for the rest of the engagement. Verify total size against the
allocator argument or a known `sizeof` use in the code.

### Struct recovery as a project

For a large target, struct recovery is run as its own sub-project:

1. Inventory candidate bases: allocation sites, repeated base
   registers, and globals accessed with many distinct offsets.
2. Rank candidates by offset count multiplied by function count; the
   highest-rank type unlocks the most pseudocode per hour.
3. Draft, apply, re-read, and iterate per the recovery procedure
   above; keep a change note per type (what evidence fixed each
   field).
4. Recover vtables and function-pointer tables as types too: a typed
   table turns indirect calls into named, traceable calls.
5. Export the finished local types so a second database (a new build,
   a sibling binary from the same family) can import them instead of
   restarting recovery.

### Graph views in depth

| View | What it shows | Best use |
|---|---|---|
| Function flow chart (graph view) | Basic blocks and edges of one function | Branch-heavy logic, loop structure, flattened dispatchers |
| Call graph | Function-to-function call edges for the program or a selection | Scoping a subsystem before reading any of it |
| Cross-reference chart | References between selected items | Showing how anchors connect for a report figure |
| Proximity view | Neighbourhood of an item across code and data references | Exploring outward from one anchor without losing context |

Graph discipline:

- A block with many incoming edges and a variable-driven jump is a
  dispatcher until proven otherwise; read its index computation, not
  each case block in order.
- Graph layout is presentation, not evidence; cite addresses, not
  positions.
- When the graph and the listing disagree about reachability, the
  listing wins and the function boundaries are the first suspect.

### Debugging with IDA - local, remote, and Bochs

Executing a sample is a separate, scope-gated step (see
Authorization). When it is in scope, IDA offers:

| Mode | Documented shape |
|---|---|
| Local debugger | Debug a process on the same machine, with breakpoints, tracing, watches, and stack views integrated with the database |
| Remote debugging | A debug server runs on the target system; IDA connects to it, so the sample never runs on the analyst workstation |
| Bochs debugger plugin | The Bochs emulator's internal debugger driven from IDA, in three documented operation modes: Disk Image, IDB, and PE |
| Appcall | Calling functions inside the debuggee with controlled arguments to observe behaviour (documented IDA feature, exposed via `ida_idd` Appcall in IDAPython) |

Bochs plugin facts from the Hex-Rays documentation: it uses the
Bochs internal command-line debugger; documented limits include
breakpoint and watchpoint counts inherited from Bochs, and some
register classes cannot be modified. Its value is full-system,
deterministic, early-boot and firmware work where no OS process
exists yet - the classic documented example is debugging a master
boot record from a disk image loaded at the boot address.

Debugger discipline:

- Breakpoints set in the database are hypotheses about execution;
  record which were actually hit.
- A trace is evidence: keep the trace file with the case, not just
  the conclusion drawn from it.
- Anti-debug checks found statically predict which debugger mode will
  be observed; note them before choosing local debugging.

### IDAPython automation in depth

Modern IDAPython is organised into `ida_*` modules; the legacy flat
`idc` layer still exists but new scripts should use the modules.

| Task | Module (documented) | Representative entry points |
|---|---|---|
| Bytes and data creation | `ida_bytes` | `get_bytes`, `patch_bytes`, `get_flags`, `create_strlit` |
| Functions | `ida_funcs` | `get_func`, `add_func`, `get_func_name`, `get_func_qty` |
| Names | `ida_name` | `set_name`, `get_name`, `demangle_name` |
| Types | `ida_typeinf` | `tinfo_t`, `parse_decl`, `apply_tinfo`, `get_idati` |
| Decompilation | `ida_hexrays` | `decompile`, `gen_microcode`, maturity constants |
| Iteration helpers | `idautils` | `Functions()`, `FuncItems()`, `XrefsTo()`, `Strings()` |
| Imports | `ida_nalt` | Import enumeration callbacks |
| UI and views | `ida_kernwin` | View synchronisation, user prompts |
| Debugger | `ida_idd` / `ida_dbg` | Breakpoints, Appcall, trace control |

Function model worth knowing: a function is one or more chunks; the
entry chunk plus any tail chunks. `get_func()` on a tail address
returns the tail owner. Scripts that assume one contiguous range per
function break on tail-heavy binaries (shared epilogues, optimised
code).

Batch and headless operation, version-resolved:

| Route | Facts |
|---|---|
| Batch mode `-B` | Documented by Hex-Rays as shorthand for autonomous mode plus a stock analysis script: `-A -Sanalysis.idc`; output is a full disassembly listing |
| Custom batch script | `-A -S<script>` runs an IDC or Python script after loading; `-L<logfile>` captures the log |
| Text-mode executable `idat` | Lighter than the GUI executable for batch work; Hex-Rays documents `TVHEADLESS=1` for running it with no terminal |
| Batch decompilation | The decompiler accepts an output option of the documented form `-Ohexrays:<outfile>:<function or ALL>` in batch invocations |
| `idalib` (IDA 9.0 onward) | The IDA library lets Python and C++ programs use the database API without the GUI; this supersedes older "library mode" descriptions |

Outdated material flag: pre-9.0 guides that present separate 32-bit
and 64-bit executables as the current shape, or that treat the GUI
executable as the only batch route, are outdated for IDA 9.x, which
ships a unified executable and `idalib`.

Idempotency patterns (the difference between a tool and a hazard):

| Pattern | Implementation habit |
|---|---|
| Check before set | Read the current name/type/comment; write only if different, and count real changes |
| Deterministic naming | Derive names from addresses or content hashes, never from iteration order or timestamps |
| Dry-run flag | A script-level switch that reports intended changes without applying them |
| Change budget | Abort if the change count exceeds an expected bound; a runaway loop should stop itself |
| Save discipline | Scripts do not auto-save silently; the operator saves after reviewing the change summary |
| Re-runnable exports | Overwrite export files atomically (write new, replace) so a second run cannot append duplicates |

Worked script pattern - enumerate callers of one import, idempotently:

1. Resolve the import's address by name; stop if absent.
2. Iterate `idautils.XrefsTo()` for that address; keep code-call and
   code-jump references.
3. For each caller function, build the desired comment text from the
   call-site address.
4. Apply the comment only where the existing comment differs; count
   applications and skips.
5. Print both counts; a second run must report zero applications.

### FLIRT and Lumina in depth

| Property | FLIRT | Lumina |
|---|---|---|
| Introduced | Long-standing IDA technology | IDA 7.2 |
| Where matching happens | Offline, inside the database | Against a Lumina server (Hex-Rays public server or a private one) |
| What is matched | Byte patterns of functions, stored in signature files (`.sig`, built from pattern files with the FLAIR toolkit) | Hash values computed from functions; the server returns stored metadata |
| Metadata carried | Function names and prototype hints from the signature | Names, prototypes, comments, operand types, and other stored metadata |
| Analyst contribution | Build signature files from known library builds (FLAIR tools such as the pattern generators and `sigmake`-style pipeline) | Push metadata for recognised functions so other users of the server benefit |
| Privacy shape | Fully offline | Only hash values are sent, not function bytes, per Hex-Rays' description |
| Failure mode | Collisions and indecision when several signatures match; compiler variation defeats patterns | No metadata for functions nobody has contributed; server reachability and licensing gate use |

FLIRT working rules:

- Signature files live per processor module; applying a set built for
  the wrong processor or runtime produces confident wrong names.
- A collision (the name already exists) or indecision (conflicting
  matches) is a signal to verify by hand, not to force.
- Custom signatures pay off for in-house and niche runtimes (the
  documented hard case is runtimes whose code generation varies
  widely, where many library builds must be signatured).

Lumina working rules:

- Treat returned metadata as a strong hint with provenance, not as
  ground truth; sample-verify before building findings on it.
- A private Lumina server keeps hashes inside the organisation,
  which matters when the target itself is sensitive.
- Record whether Lumina was used in the case notes; a name that came
  from Lumina has different provenance than a name the analyst proved.

### Patching, binary export, and difference work

| Operation | Documented route | Guardrail |
|---|---|---|
| Patch bytes in the database | Byte patching in the GUI or `ida_bytes.patch_bytes()` | Database-only until exported; the input file is untouched |
| Export a patched file | The apply-patches-to-file function writes a new output file | Always a new filename; diff against the original afterwards |
| Export disassembly | Listing / `.asm` generation, including batch mode | State the IDA version; listings differ between releases |
| Export decompilation | Decompile functions to a C-like file, interactively or in batch | Pseudocode export is not compilable source; label it as pseudocode |
| Export types | Local types can be exported for reuse in another database | Version the export with the case; types are analysis, not evidence of the original source |
| Function-level diffing | Compare databases by address, name, graph, and decompilation | Match by structure and references, not by address alone, across rebuilds |

### Team and versioning workflows

| Era | Mechanism | Status |
|---|---|---|
| Classic | Analysts exchange databases or exports by hand | Always available; merge cost is entirely manual |
| IDA Teams (vault era, from IDA 8.0) | A vault server provided revision control, change attribution, and diff/merge for databases | Superseded |
| IDA Teams (current, IDA 9.4 line) | Git-native versioning integrated in IDA: repositories hold multiple databases, work syncs through any Git provider, with smart auto-merge on pull and deep links that point a teammate at a function, address, string, or type | Current documented shape; a migration utility moves vault databases to Git |

Team discipline that survives either mechanism:

- Commit at finding boundaries, with messages that name the functions
  or types changed.
- Pull before a long session; merge pain grows with divergence.
- Deep links and exported addresses are how reviewers are pointed at
  evidence - never "somewhere near the parser".

### Common decompiler failure modes and manual correction

Documented failure messages and the manual corrections Hex-Rays
prescribes for them:

| Symptom / message | Documented cause and correction |
|---|---|
| `call analysis failed` | The callee's type is unknown; specify the callee type, or for an indirect call set the call operand type / add a cross-reference to a function of the right type |
| `switch analysis failed` | The switch idiom is not recognised; specify the switch idiom manually, or delete and recreate the jump instruction on old databases |
| `invalid basic block` | Function boundaries are wrong, often because a non-returning callee is not marked; mark the callee as non-returning (`noret`) and fix boundaries |
| `positive sp value has been found` | Stack-pointer tracking diverged; inspect SP deltas in the listing and correct the stack pointer at the offending instruction |
| `undefined or illegal type` | A referenced typedef is undefined (often an unloaded type library); define it in Local Types |
| `stack frame is too big` / `too complex function` | Documented hard limits; split the work: analyse callees separately and simplify what the function is asked to carry |
| `too big function` | Governed by the configurable `MAX_FUNCSIZE` decompiler configuration parameter |
| Internal error (`interr`) | Not recoverable in place; reload the database or restart IDA, and report with the database attached |

General correction order (cheapest and most causal first):

1. Function boundaries: no wild branches, function ends in a return
   or tail call, non-returning callees marked.
2. Stack-pointer deltas: entry and return at zero, both ends of every
   jump equal.
3. The function's own prototype, then prototypes of its callees.
4. Types of referenced globals and struct members.
5. Only then expression-level fighting (renames, variable splits).

Indirect-call correction worth singling out: when the decompiler
guesses arguments for an indirect call through a typed function
pointer, the documented Force call type operation tells it to trust
the pointer's type instead of its guess, which also retypes the
arguments.

### Adversary grounding

How this tooling is used in documented, public, real-world analysis:

| Setting | Documented use |
|---|---|
| Malware analysis teams | FLIRT and Lumina exist precisely because malware statically links standard libraries and runtimes; identifying that code is what lets analysts spend time on the malicious remainder. Public practitioner work documents generating custom FLIRT signatures even for uncommon language runtimes found in malware (Hex-Rays guest material from a Cisco Talos author) |
| Incident and threat research | Lumina's design - hashes out, metadata back, metadata contributed by users - is a collective-defence mechanism: one lab's identified function becomes every connected analyst's identified function |
| Vulnerability research | The decompiler failure-mode discipline above is the daily reality of patch and vulnerability work: a wrong stack delta or unmarked non-returning call hides exactly the function a researcher needs to read |
| Boot and firmware research | The Bochs debugger plugin's documented worked example is master-boot-record development and debugging - full-system code with no operating system underneath it |
| Adversary tradecraft (defensive relevance) | Attackers also reverse defender and competitor binaries; packed imports, flattened control flow, and indirect-branch obfuscation documented in Hex-Rays' own recovery write-ups are adversary techniques the analyst meets in this tool, and microcode-level recovery is the published counter |

Grounding rule: these are documented uses of the tool by defenders
and researchers. The skill teaches the tool; the authorization gate
decides the target.

## Tooling

| Tool | Role in this skill |
|---|---|
| IDA Pro GUI | Primary interactive analysis environment |
| Hex-Rays decompiler | Pseudocode reading for supported processors |
| IDA text and graph views | Listing-level verification and flow reading |
| Local types editor | Struct, enum, and prototype recovery |
| FLIRT signature sets | Library function recognition |
| IDAPython console and scripts | In-database automation |
| IDA headless / library mode | Batch processing of databases where licensed |
| Terminal / shell | Hashing targets, managing case folders, diffing patched copies |
| REA | Independent binary triage or a second opinion on a function before deep IDA work |

Tooling notes:

- Work through the IDA GUI for interactive steps and through the
  terminal for file management; do not script around the GUI for steps
  the GUI makes safer, such as patch export.
- Keep the original binary read-only in the case folder so no tool can
  overwrite it by accident.
- Version matters: record the IDA and Hex-Rays versions in the notes,
  because decompiler output differs between releases.

## Evidence & reporting

Use the Evidence -> Finding -> Path structure for every result.

Evidence: the raw, replayable facts from the database.

| Evidence item | Minimum content |
|---|---|
| Function record | Address, current name, prototype if recovered |
| Decompilation excerpt | Function address and the lines relied on |
| Disassembly excerpt | Address range for any claim pseudocode alone cannot carry |
| Xref list | Source and destination addresses with xref types |
| Type declaration | The struct or enum as declared in local types |
| Patch record | Address, original bytes, new bytes, reason |
| Import / string anchor | The item and the addresses referencing it |

Finding: the conclusion the evidence supports, stated at the strength
the evidence allows. Distinguish "the code does X" (proven in the
listing) from "the code appears to do X" (decompiler reading not yet
verified at instruction level).

Path: the walk a reviewer can replay - entry anchor, the xref chain,
the functions visited in order, and the point where the conclusion was
reached. Addresses are mandatory; a path without addresses is an
opinion, not a report.

Reporting rules:

- Cite the database hash or save point alongside the target hash.
- Include negative results that bound the finding (searched, not found).
- State analysis coverage: which functions or regions were not read.

## Defence notes

Understanding IDA output is also how defenders verify what a binary
really does, independent of source or documentation.

| Defensive use | How this skill supports it |
|---|---|
| Verify a shipped binary matches reviewed source | Compare functions, strings, and imports against expectations |
| Audit a third-party component before shipping it | Survey imports and trace data handling in closed code |
| Confirm a fix actually landed in a build | Locate the changed function and read the new logic |
| Detect unexpected capability | Unexplained network, injection, or persistence imports stand out in survey |
| Harden build settings | Check for stack protection, ASLR-compatible relocations, and signed comparisons |

Analyst-side safety:

- Treat every sample as hostile: analyse in an isolated environment,
  and never run an unknown sample on a workstation holding case data.
- Watch for anti-analysis behaviour in the code itself - debugger
  checks, timing loops, and environment probes change what dynamic
  follow-up will observe.
- A clean decompiler view is not proof of clean behaviour; data-only
  and configuration-driven behaviour can hide outside the code read.

## Common mistakes

| Mistake | Consequence | Correction |
|---|---|---|
| Trusting pseudocode without checking the listing | Findings built on a decompiler guess | Verify load-bearing lines in disassembly |
| Renaming aggressively on first sight | Wrong names propagate and mislead later reading | Tentative names plus honest comments |
| Skipping the survey | Hours spent in library or UI code | Survey and anchor first, always |
| Ignoring segment permissions | Data treated as code or the reverse | Review segments during setup |
| Recovering types too late | Pages of offset arithmetic re-read repeatedly | Declare the struct at the second repeated offset pattern |
| Following only call xrefs | Data-driven behaviour missed entirely | Enumerate data references for key globals |
| Patching the original file | Evidence destroyed, authorization muddied | Patch copies only, with a written patch record |
| Bulk-applying FLIRT without verification | Mislabelled functions trusted downstream | Sample-verify signature hits |
| Non-idempotent scripts | Second run corrupts names or duplicates data | Dry-run mode and change counts |
| Never saving the database | A crash erases hours of annotation | Save at every phase boundary |

## Self-check

- [ ] Target hash, scope, and permission recorded before any active step
- [ ] Processor module and loader settings verified against the file format
- [ ] Database saved immediately after load and at each phase boundary
- [ ] Survey completed: entry points, segments, imports, exports, strings
- [ ] Imports grouped by capability and recorded as evidence
- [ ] Anchors chosen from survey evidence, not from guessing
- [ ] Load-bearing pseudocode claims verified in the disassembly
- [ ] Key globals traced with both backward and forward data flow
- [ ] Repeated offset patterns recovered into named types
- [ ] Renames follow the convention and tentative names are marked as such
- [ ] FLIRT hits sample-verified before being relied on
- [ ] Every patch recorded with address, original bytes, and reason
- [ ] Scripts are idempotent and were dry-run before a full pass
- [ ] Report uses Evidence -> Finding -> Path with addresses throughout
- [ ] Unanalysed regions and negative results stated in the report
- [ ] Microcode maturity level named when microcode evidence is cited
- [ ] Every type applied verified for size and alignment against code evidence
- [ ] FLIRT and Lumina provenance recorded for names not proven by hand
- [ ] Decompiler failure messages resolved by the documented correction, not worked around silently
- [ ] Batch and headless runs logged, with the IDA version recorded
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Consulted for this file; credibility ranked, highest first.

| Source | Class | Used for |
|---|---|---|
| Hex-Rays official documentation (docs.hex-rays.com), IDA 9.x user guide, including the Bochs debugger pages | Official tool documentation | Bochs modes and limits, FLIRT signature loading, debugger shape |
| Hex-Rays IDAPython reference (python.docs.hex-rays.com): `ida_typeinf`, `ida_funcs` | Official API documentation | `tinfo_t`, `til_t`, UDT/UDM/EDM vocabulary, function chunks and tails |
| Hex-Rays C++ SDK documentation (cpp.docs.hex-rays.com): `mba_t` | Official SDK documentation | Microcode maturity enumeration `mba_maturity_t` |
| Hex-Rays blog: Igor's tips on batch mode, stack-pointer fixing, and Force call type | Vendor practitioner material | `-B` as `-A -Sanalysis.idc`, `idat` and `TVHEADLESS=1`, SP-delta correction, indirect-call typing |
| Hex-Rays blog: Bochs MBR debugging; indirect-branch obfuscation recovery with microcode | Vendor practitioner material | Bochs worked example, microcode recovery method |
| Hex-Rays: Teams, Git-native versioning (IDA 9.4 line) | Vendor product material | Vault-to-Git transition, deep links, auto-merge |
| Hex-Rays guest post (Cisco Talos author): generating signatures for Nim and other non-C languages | Practitioner material | FLAIR workflow, FLIRT limits under compiler variation |
| Synacktiv: Investigating IDA Lumina | Practitioner research | Lumina introduced in IDA 7.2, hash-based metadata, protocol behaviour |
| Decompiler failure reference material derived from Hex-Rays' failures documentation | Tool-behaviour reference | Failure messages and prescribed corrections |
| Public IDAPython script and cheatsheet repositories | Repository as learning index only | Behaviour cross-checks for module organisation (`ida_*` vs legacy `idc`); no text copied, no dependency taken |

Outdated material flagged during research: The IDA Pro Book, 2nd
edition (2011) documents the IDA 6-era debugger and scripting shape
and predates Lumina, `idalib`, and the unified IDA 9 executable; it
was used only for durable concepts, never for current API or menu
facts. Pre-9.0 batch guides assuming separate 32/64-bit executables
are likewise outdated.

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| Hex-Rays Docs | https://docs.hex-rays.com/ | IDA user/developer/admin guides, FLIRT loading and Lumina entry points |
| ida_hexrays — IDAPython references documentation | https://python.docs.hex-rays.com/ida_hexrays/index.html | Microcode (mba_t) and ctree representations behind decompiler work |
| ida_typeinf — IDAPython references documentation | https://python.docs.hex-rays.com/ida_typeinf/index.html | tinfo_t/til_t type system and UDT vocabulary |
| ida_funcs — IDAPython references documentation | https://python.docs.hex-rays.com/ida_funcs/index.html | Function chunks/tails and function-level automation |
| ida_ua — IDAPython references documentation | https://python.docs.hex-rays.com/ida_ua/index.html | Instruction decoding (ana/emu/out) for processor-module work |
| Hex-Rays IDA C++ SDK reference | https://cpp.docs.hex-rays.com/ | SDK headers incl. microcode maturity enumeration |
| Microcode in pictures | https://hex-rays.com/blog/microcode-in-pictures | Vendor visualisation of microcode maturity/optimisation |
| Hex-Rays decompiler primer | https://hex-rays.com/blog/hex-rays-decompiler-primer | Vendor primer on pseudocode generation and correction |
| HexRaysSA/ida-sdk | https://github.com/HexRaysSA/ida-sdk | Official SDK/IDAPython source layout (ida_* modules) |
| IDA Pro | https://hex-rays.com/ida-pro/ | Product/decompiler/Teams/Lumina positioning and editions |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

ida-reverse - IDAPython script generator and batch runner.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/ida_reverse.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py ida-reverse --help
```

Sinopsis: `usage: ida_reverse [-h] --binary BINARY [--out OUT] [--ida IDA] [--run] [--show SHOW] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py ida-reverse --binary 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py ida-reverse --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--binary BINARY` | — |
| `--out OUT` | — |
| `--ida IDA` | path idat64 |
| `--run` | — |
| `--show SHOW` | — |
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
