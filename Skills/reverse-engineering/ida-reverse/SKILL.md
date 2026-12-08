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

IDA is a commercial tool and the database is the deliverable-grade
artifact of an engagement. Treat it with the same care as a report:
save often, keep the original binary untouched, and record provenance.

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

Before any active step, record the authorization gate in writing:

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
