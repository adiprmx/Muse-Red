---
name: ghidra-reverse
description: Structured reverse engineering with Ghidra: project setup, analyzer configuration, decompiler workflow, headless batch analysis, scripting, and version tracking for authorized binary assessments.
---

# Ghidra Reverse Engineering

Use Ghidra to import, analyse, and document a native binary in a shared, scriptable project that another analyst can reopen and continue.

## Overview

Ghidra is a software reverse engineering framework built around a
project model: binaries are imported into a project, analysed by a
configurable set of analyzers, and explored through linked tools -
the Listing, the Decompiler, the Symbol Tree, the Program Trees view,
and the Data Type Manager. Every tool observes the same underlying
program database, so a rename in one window updates all the others.

Three properties shape the working method:

- Analysis is explicit. Import creates a program; analyzers then run
  over it. Knowing which analyzers ran, and with what options, is part
  of knowing how much to trust the result.
- The decompiler is a first-class citizen. Most reading happens in the
  Decompiler window, with the Listing kept beside it as ground truth.
- Everything is scriptable. The same operations available in the GUI
  are available to Java and Python scripts, in the GUI and headless,
  which makes batch work and repeatable reporting practical.

What this skill covers:

| Stage | Main question it answers |
|---|---|
| Project setup | Is the program imported with the right language and base? |
| Analyzer configuration | Which automated passes ran, and what did they change? |
| Decompiler workflow | What does this function do, in readable form? |
| Symbol management | Is the program named well enough to navigate by meaning? |
| Bookmarks and comments | Can another analyst find my key locations instantly? |
| Headless analysis | Can this be repeated over many files without clicking? |
| Scripting | Which manual steps should become a script? |
| Version tracking | What changed between two builds of the same program? |
| Extensions | Which add-ons does this engagement actually need? |
| Collaboration | How is the project shared without corrupting it? |

Ghidra is free and open, which makes it the default choice when a
commercial licence is unavailable, when analysis must run in a
pipeline, or when a whole team needs the same tooling.

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Prerequisites and core concepts the operator is assumed to hold:

| Prerequisite | Why it matters here |
|---|---|
| Assembly fluency for the target processor | The Listing is ground truth for every decompiler claim |
| Calling conventions and stack layout | Prototype recovery and Decompiler Parameter ID results depend on them |
| The target file format (PE, ELF, Mach-O) | Loaders, memory blocks, and language detection are format-driven |
| Basic Java or Python literacy | GhidraScript work is Java-first, with Python routes described below |
| Version-control habits | Shared projects and Version Tracking both assume check-in discipline |

Core concepts used throughout this file:

| Concept | Meaning in Ghidra |
|---|---|
| Program | One imported binary and all analysis state attached to it |
| Language ID | The processor description identifier, of the form `processor:endian:size:variant` (for example `x86:LE:64:default`) |
| Compiler specification (cspec) | The companion description of calling conventions and register use for a language |
| SLEIGH | The processor specification language whose compiled form (`.sla`) drives both disassembly and translation to p-code |
| P-code | Ghidra's register-transfer intermediate language; the decompiler works on p-code, not on machine code directly |
| Analyzer | One named, configurable pass in the auto-analysis stack |
| Data type archive (`.gdt`) | A portable file of data types that can be opened in any project |
| Version Tracking session | The stored comparison state between a source and a destination program |
| BSim | The behavioural-similarity feature (Ghidra 11.0 onward) that fingerprints functions by decompiler-derived feature vectors |

## When to use

Use this skill when:

| Situation | Why Ghidra fits |
|---|---|
| No commercial disassembler licence is available | Full capability without a licence cost |
| Many binaries need the same analysis treatment | Headless analyzer runs are built for batch work |
| A team must share one evolving analysis | Shared projects and version tracking are native |
| An unusual processor is involved | The processor language set is broad and extensible |
| Analysis steps must be scripted and re-run | Java and Python scripting cover the whole API |
| Teaching or documenting method matters | Every step is visible and reproducible |
| Two program versions must be compared | Version Tracking correlates functions between builds |

Do not reach for Ghidra first when:

| Situation | Better first step |
|---|---|
| A thirty-second triage question only | A file identification and strings pass |
| The target is pure managed bytecode | A managed decompiler reads it more directly |
| The binary is already open and mature in another database | Finish there; migrating loses annotation |
| Interactive debugging is the main need | A dedicated debugger, with Ghidra for static follow-up |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Before any active step, record the authorization gate in writing:

| Field | What must be recorded |
|---|---|
| Target | Exact file name, size, and cryptographic hash of each binary |
| Scope | The questions the analysis must answer, and explicit exclusions |
| Permission | Who authorized the work and on what basis |
| Handling | Where the project may live and who may access it |
| Limits | Any ban on execution, scripting against shared projects, or sharing |

Authorized use only. Work is limited to:

- Binaries the analyst owns or wrote.
- Capture-the-flag or training targets provided for analysis.
- Binaries the owner has formally engaged the analyst to assess,
  within the written scope of that engagement.

Rules that follow from the gate:

- Importing and analysing a file inside a local project is a passive
  step; running the sample, or running an untrusted script inside the
  project, is an active step and needs the scope to cover it.
- A shared project widens the audience. Confirm the recorded handling
  rules allow every person with project access to see the target.
- If target, scope, or permission is not recorded, record them before
  importing anything.
- Hashes identify targets. A file whose hash differs from the record
  is a new target, not a revision of the old one.

## Workflow

```mermaid
flowchart TD
    A["1 · Intake"] --> B["2 · Project creation and import"] --> C["3 · Auto-analysis"] --> D["4 · Survey"] --> E["5 · Decompiler-led function analysis"] --> F["6 · Cross-reference mapping"] --> G["7 · Bookmarks and annotation sweep"] --> H["8 · Headless or scripted passes"] --> I["9 · Version tracking (when a second build exists)"] --> J["10 · Reporting"]
```

### Phase 1 - Intake

1. Copy the target into a case folder and compute its hash.
2. Record the authorization gate fields.
3. Decide the project name, location, and whether it will be shared.
4. Note the Ghidra version; project compatibility depends on it.

### Phase 2 - Project creation and import

1. Create a new project (shared only if collaboration is in scope).
2. Import the binary with the importer that matches its format.
3. Confirm the detected language and compiler specification; correct
   them manually if the detection is wrong.
4. Confirm the image base and memory blocks before analysing.
5. For raw images, define memory blocks and the loading offset by hand.

### Phase 3 - Auto-analysis

1. Run auto-analysis and review the analyzer list before accepting.
2. Enable or disable analyzers deliberately (see Techniques).
3. Watch the analysis log for failures, especially decompiler and
   function-identification passes.
4. Let analysis finish before judging code quality; early views of a
   half-analysed program mislead.
5. Save the program once analysis completes.

### Phase 4 - Survey

1. Read the entry points and exports in the Symbol Tree.
2. Review imports grouped by capability.
3. Scan defined strings and follow references from the interesting ones.
4. Use the Function ID and library-matching results to set aside known
   library code.
5. Identify the highest-reference functions as naming priorities.

### Phase 5 - Decompiler-led function analysis

1. Open target functions in the Decompiler window with the Listing
   visible beside it.
2. Read pseudocode end to end, then verify load-bearing lines in the
   Listing.
3. Rename variables and functions as roles become clear; the
   decompiler re-renders with the new names immediately.
4. Recover data types in the Data Type Manager when offset patterns
   repeat, and apply them so field names replace raw offsets.
5. Set plate comments on understood functions summarising purpose,
   inputs, outputs, and side effects.

### Phase 6 - Cross-reference mapping

1. For each key symbol, open its reference list and classify the
   references (read, write, call, address-taken).
2. Use the call graph views to place the function in the program's
   overall structure.
3. Trace key values backward to sources and forward to sinks,
   recording addresses at each hop.

### Phase 7 - Bookmarks and annotation sweep

1. Bookmark every location a report will cite.
2. Add bookmarks for dead ends and unresolved questions too, with the
   reason recorded.
3. Sweep the program for default-named functions on the analysed path
   and rename or explicitly defer each one.

### Phase 8 - Headless or scripted passes

1. Convert any step repeated across functions or files into a script.
2. Test the script in the GUI on one program first.
3. Run it headless over the batch, capturing the console log.
4. Diff a sample of results by hand before trusting the batch output.

### Phase 9 - Version tracking (when a second build exists)

1. Import the second version into the same project.
2. Run the Version Tracking tool and review correlator results.
3. Accept matches in confidence order, verifying low-confidence ones.
4. Port names, types, and comments from the old version to the new.
5. Focus fresh analysis on genuinely new or changed functions.

### Phase 10 - Reporting

1. Convert bookmarks and notes into Evidence -> Finding -> Path entries.
2. Export the decompilation of cited functions for the record.
3. State analyzer configuration and coverage limits in the report.

### Worked walkthrough - headless batch triage, then one deep dive

A complete pass showing the GUI and headless routes cooperating.
File names are illustrative placeholders for the method.

| Step | Action | Result recorded |
|---|---|---|
| 1 | Hash all samples, record the authorization gate | Sample inventory with hashes |
| 2 | Run `analyzeHeadless` importing the sample folder into one project, with a per-file log | Analysed programs plus logs; silent skips visible in the logs, not hidden |
| 3 | Run a post-script exporting function lists and decompilation for every program | Comparable exports across the batch |
| 4 | Hand-sample two exports against the GUI view | Batch output verified before it is trusted |
| 5 | Pick the one sample whose exports show an unknown network routine; open it in CodeBrowser | Deep-dive target chosen from evidence |
| 6 | Follow references from the interesting defined string into its consumer function | Anchor chain recorded with addresses |
| 7 | Re-run Decompiler Parameter ID as a one-shot analysis on the program, then re-read the function | Parameters recovered; pseudocode arguments named |
| 8 | Recover the repeated-offset structure in the Data Type Manager and apply it | Field names replace raw offsets across all consumers |
| 9 | Bookmark every report citation with note text; set a plate comment on the function | Replayable Evidence -> Finding -> Path entry |
| 10 | When a second build arrives, import it and run Version Tracking from the first build | Fresh effort lands only on changed functions (see Techniques) |

Lessons the walkthrough is meant to teach:

- Headless is for repetition across samples; the GUI is for judgement
  about one function. Neither replaces the other.
- The batch was sampled by hand (step 4) before any conclusion used
  it.
- One-shot re-analysis after manual fixes (step 7) is a normal move,
  not an admission that the first analysis failed.

## Techniques

### Import and language selection

| Target | Importer / language | Watch for |
|---|---|---|
| Windows PE | PE importer, matching x86/x86-64 language | Compiler spec choice affects calling-convention display |
| Linux ELF | ELF importer, detected language | Stripped binaries need entry-point verification |
| Mach-O | Mach-O importer | Universal binaries import one architecture at a time |
| Raw firmware | Binary importer with manual language | Base address and block layout are entirely on the analyst |
| Android native library | ELF importer, ARM/AArch64 language | Check endianness and variant against the device target |
| Kernel or driver image | Format importer plus manual blocks | Nonstandard sections often need hand-defined memory blocks |

Edge cases:

| Condition | Handling |
|---|---|
| Wrong language selected | Re-import; analysis on a wrong decode is not salvageable by renaming |
| Loader warnings about sections | Read them; a skipped section is silently missing code or data |
| Overlapping memory blocks | Resolve block layout before analysis, not after |
| Packed or self-modifying code | Expect analysis gaps; record them and plan a dump-based re-import |

### Analyzer options that matter

| Analyzer | Effect | Guidance |
|---|---|---|
| Function Start Search | Finds function boundaries | Core pass; disabling it changes everything downstream |
| Stack Analyzer | Recovers stack variables | Needed for readable decompilation of locals |
| Decompiler Parameter ID | Infers prototypes | Good defaults; re-run after manual prototype fixes |
| Function ID Analyzer | Matches known library functions | Run before manual naming to save effort |
| Data Type Propagation | Spreads types through calls | More valuable after key prototypes are corrected |
| Embedded Media / string passes | Finds strings and media | Cheap and useful for survey |
| Demangler | Restores C++ and Rust-style names | Enable for any binary with mangled symbols |
| Constant Propagation | Resolves computed values | Helps switch and table recovery |
| Aggressive Instruction Finder | Forces code in ambiguous regions | Use selectively; it can create false functions in data |

Analyzer discipline:

- Record which non-default options were used; results are only
  reproducible with the configuration attached.
- Re-run analysis after major manual fixes (new prototypes, corrected
  function boundaries) so dependent passes can use them.
- One analyzer's failure in the log is a coverage gap, not a footnote.

### Decompiler window workflow

| Habit | Payoff |
|---|---|
| Keep Listing and Decompiler side by side | Pseudocode claims stay one glance from ground truth |
| Rename from the decompiler | Names propagate to Listing, Symbol Tree, and future output |
| Hover and highlight tokens | All uses of a variable or field light up together |
| Use the decompiler's graph view | Branch structure of complex functions becomes visible |
| Override a signature in place | Fixed prototypes clean up every call site at once |
| Watch for compiler idioms | Division-by-multiplication and similar patterns stop looking like logic |

Reading checks:

| Pseudocode signal | Likely cause |
|---|---|
| Extra parameters never used | Prototype inferred too wide |
| Return value ignored everywhere | Wrong return type or a void function misread |
| Casts on every access to one variable | Data type not yet recovered |
| Unreachable-looking blocks | Switch or jump table not fully resolved |
| Variables named by register leftovers | Stack analysis incomplete for that function |

### Symbol Tree and navigation

| Symbol Tree branch | Use |
|---|---|
| Functions | Full function inventory, filterable by name |
| Labels | Analyst- and analysis-created location names |
| Classes / Namespaces | Recovered C++ structure |
| Imports | External functions, grouped by library |
| Exports | The program's public entry points |
| Data Types (via Data Type Manager) | All known and recovered types |

Navigation habits:

- Filter the Symbol Tree instead of scrolling; large programs have
  tens of thousands of symbols.
- Use the listing's navigation history to retrace a walk.
- Open the references window on a symbol before renaming it, to see
  the blast radius of the change.
- Use search-by-address and search-by-text deliberately; each answers
  a different question.

### Bookmarks and comments

| Annotation | Use it for |
|---|---|
| Bookmark: Analysis | Locations the report will cite |
| Bookmark: Warning | Suspicious or unresolved code needing a second look |
| Bookmark: Error | Broken analysis - bad boundaries, bad decode |
| Plate comment | Function summary: purpose, inputs, outputs, side effects |
| EOL comment | A note tied to one address or line |
| Pre / Post comments | Context around a block in the Listing |

Rules: bookmarks without a note text are wasted; write the reason at
creation time. A bookmark set that only holds successes misleads -
dead ends belong there too.

### Headless analyzer usage

| Element | Role |
|---|---|
| Headless launcher | Runs Ghidra without the GUI from the terminal |
| Project location and name arguments | Select or create the target project |
| Import flag | Brings files into the project for analysis |
| Process flag | Re-runs analysis or scripts on an existing program |
| Pre-scripts and post-scripts | Scripts run before and after analysis |
| Script path | Points at the folder holding custom scripts |
| Log and report options | Capture what the run did for the record |

Headless discipline:

- Treat headless output as untrusted until sampled by hand.
- Pin the Ghidra version for a batch; mixed versions produce mixed
  project formats.
- Keep per-file logs; a silent skip looks exactly like a success in a
  summary count.
- Use headless for repetition, the GUI for judgement.

### Scripting with Java and Python

| Route | Strengths | Limits |
|---|---|---|
| Java scripts | Full API access, best performance, native to the platform | Compile-and-place workflow is heavier |
| Python via Jython | Fast to write, interactive in the GUI console | Jython dialect lags current Python; some libraries unavailable |
| PyGhidra-style runs | Modern Python driving Ghidra from outside | Setup-sensitive; verify the environment before a batch |

Common script patterns:

| Pattern | Use |
|---|---|
| Iterate all functions | Apply naming, checks, or metrics program-wide |
| Follow reference managers | Collect call sites or data users of a symbol |
| Read memory blocks | Extract tables or blobs for offline parsing |
| Apply data types | Set recovered structs across the program |
| Export decompilation | Produce readable output for every function of interest |
| Rename from a mapping | Import names produced by another pass or analyst |

Scripting discipline:

- Scripts run with full access to the program database: review any
  script from outside the engagement before running it.
- Make scripts idempotent and have them print change counts.
- Test on a copy of the project before running against the shared one.

### Version tracking basics

| Concept | Meaning |
|---|---|
| Source / destination programs | The known build and the new build |
| Correlators | Algorithms proposing function matches |
| Match confidence | How strongly the evidence supports a pairing |
| Accepted match | Analyst-confirmed pairing enabling markup transfer |
| Markup transfer | Porting names, types, and comments across versions |

Practice:

- Accept high-confidence matches in bulk; hand-verify the tail.
- Exact-instruction correlators fail on recompiled code; data-type
  and mnemonic correlators carry more of that load.
- Changed functions are the analysis target; unchanged functions with
  transferred markup usually need only a skim.

### Extension points

| Extension kind | Examples of purpose |
|---|---|
| Analyzers | Custom automated passes over programs |
| Importers / loaders | Support for new file formats |
| Processor languages | Support for new instruction sets |
| Scripts | Analyst-level automation without a full module |
| Plugins | New windows, providers, and tool actions |

Only install extensions the engagement needs, from sources the
engagement trusts: an extension runs with the analyst's privileges
inside the analysis environment.

### Collaboration notes

| Practice | Why |
|---|---|
| Use a shared project on a Ghidra server for team work | Check-in/check-out prevents silent overwrites |
| Check in with a comment describing the analysis change | History becomes a readable work log |
| Never edit the same program concurrently outside version control | Conflicts in a program database are painful to merge |
| Agree naming conventions at project start | Mixed conventions make the Symbol Tree unreliable |
| Keep private projects for scratch work | Experiments stay out of the shared record |

### Analyzer stack in depth

Auto-analysis is an ordered stack of named analyzers. The table below
expands the short list above with the passes an operator must be able
to reason about individually. Names are the documented analyzer
names shown in the Analysis Options dialog.

| Analyzer | Purpose | Operator notes |
|---|---|---|
| ASCII Strings | Finds ASCII string candidates and creates defined strings | Feeds the survey; false positives in data-heavy firmware are normal |
| Apply Data Archives | Applies types and function signatures from open data type archives (including the generic archives) | The route by which known API types enter a fresh program |
| Call Convention ID | Infers calling conventions for functions | Wrong results poison prototypes downstream; spot-check |
| Call-Fixup Installer | Installs compiler-specific call fixups | Matters on targets whose calls need decompiler correction |
| Constant Propagation Analyzer | Propagates constants to resolve computed operands | Helps switch, table, and address recovery |
| Create Address Tables | Finds jump and address tables | A missed table reads as unreachable code |
| Create Function | Creates functions at known entry points | Seeded by symbols, exports, and references |
| Data Type Propagation | Propagates data types through the program | Pays off most after key prototypes are fixed by hand |
| Decompiler Parameter ID | Uses the decompiler to create parameters and local variables for functions | Documented warning: it can take a significant amount of time, and it is off by default for large programs; also runnable later as a one-shot analysis |
| Demangler Analyzer (GNU / Microsoft variants) | Demangles C++ and similar symbols into readable names and applies them | Run before manual naming of any C++ target |
| Disassemble Entry Points | Disassembles at entry points and follows flow | The seed pass everything else builds on |
| Embedded Media Analyzer | Finds embedded media and known file-format blobs | Survey value; also prevents media being misread as code |
| External Entry References | Creates references from external symbols into the program | Connects imports to call sites |
| Function ID Analyzer | Matches functions against Function ID databases (`.fidb`) of known library code | The Ghidra analogue of signature recognition; run before manual naming |
| Function Start Search | Searches for function-start byte patterns | Finds functions flow analysis missed; pattern set is processor-specific |
| GCC Exception Handlers / exception-model passes | Recovers exception handling structure for the target's ABI | Broken exception models make C++ functions read as spaghetti |
| Non-Returning Function - Discovered / - Known | Marks functions that never return so callers analyse correctly | An unmarked non-returning callee truncates its callers, same failure shape as in any decompiler |
| Operand References / Address Table variants | Creates references for operands and tables | Reference completeness decides whether tracing works at all |
| Reference Analyzer | Creates and repairs references program-wide | Re-run after manual boundary fixes |
| Scalar Operand References | Creates references for scalar operands that match addresses | Finds address-taken data that pointer operands miss |
| Stack Analyzer | Analyses function stacks to recover stack variables | Prerequisite for readable locals in the decompiler |
| Subroutine References | Creates subroutine (call) references | Call-graph completeness depends on it |
| Windows PE-specific passes (for example x86 PE Exception Handling, WindowsResourceReference, external parameter propagation) | Recover PE exception data, resources, and Windows API parameter names/types at call sites | PE-only; their absence on an ELF target is expected, not a failure |
| Windows x86 PE RTTI Analyzer | Recovers MSVC run-time type information and class structure | High value on C++ PE targets |

Analyzer-stack discipline:

- The stack is ordered and interdependent: reference creation feeds
  function discovery, which feeds the decompiler passes. Disabling a
  middle pass to save time usually costs more time downstream.
- Record the full non-default configuration, not just the passes you
  remember touching.
- One-shot analysis (Analysis -> One Shot) is the documented route
  for re-running a single analyzer, such as Decompiler Parameter ID,
  after manual fixes.

### Decompiler parameter and p-code concepts

Every processor module describes its instruction set in SLEIGH. The
compiled specification drives two consumers at once: the disassembler
that prints the Listing, and the translator that lifts each
instruction into p-code, the register-transfer language the
decompiler consumes. That single fact explains most of Ghidra's
behaviour:

| Concept | Documented shape |
|---|---|
| Address spaces | P-code varnodes live in named spaces: `ram`, `register`, `unique` (temporaries), `const`, and processor-specific spaces |
| Raw p-code | The near one-to-one translation of each instruction; visible by enabling the p-code field in the Listing |
| High p-code | The decompiler-processed form after its analysis actions: SSA-shaped, with operations such as `MULTIEQUAL` (the phi-node) that never appear in raw p-code |
| Core operation families | Data movement (`COPY`, `LOAD`, `STORE`), arithmetic (`INT_ADD`, `INT_MULT`, and siblings), logic (`INT_AND`, `INT_XOR`, shifts), comparison (`INT_EQUAL`, `INT_SLESS`, unsigned counterparts), control (`BRANCH`, `CBRANCH`, `CALL`, `CALLIND`, `RETURN`) |
| Decompiler actions | The decompiler simplifies p-code through named action groups; documented simplification styles include `decompile`, `normalize`, `jumptable`, `paramid`, `register`, and `firstpass` |
| Parameter identification | The `paramid` style simplifies just enough to recover function parameters; the Decompiler Parameter ID analyzer applies its results as real parameters and locals |

Operator consequences:

| Observation | P-code-level explanation | Action |
|---|---|---|
| Two very different instructions produce identical pseudocode | Both lift to the same p-code operation sequence | Normal; judge behaviour at p-code level, not mnemonic level |
| A parameter appears only after Decompiler Parameter ID runs | The parameter existed in high p-code analysis but was never committed to the program database | Run the analyzer (or apply params from the decompiler view) and re-read |
| An indirect call shows no target | `CALLIND` with an unresolved varnode | Trace the varnode's producers; a typed function-pointer structure usually resolves it |
| A switch is missing cases | Jump-table recovery (the `jumptable` action) failed on the table's shape | Verify the table in the Listing and repair the data, then re-analyse |

Version note: p-code internals write-ups based on Ghidra 10.x
describe the same architecture; specific action lists and analyzer
defaults are release-dependent and must be checked against the
installed version's help.

### Version tracking in depth

Version Tracking compares a source program (the analysed build) with
a destination program (the new build) inside a session, using
correlators - matching algorithms - to propose function and data
matches, each carrying a similarity score and a confidence score.

Built-in correlators, per the Ghidra help for Version Tracking:

| Correlator family | Members (documented) | Strength |
|---|---|---|
| Exact data | Exact Data Match; Duplicate Data Match; Similar Data Match | Byte-identical defined data; duplicates need disambiguation |
| Exact function | Exact Function Bytes Match; Exact Function Instructions Match; Duplicate Function Instructions Match | Unique exact matches score similarity and confidence 1.0 by construction |
| Symbol name | Exact Symbol Name Match; Duplicate Exact Symbol Name Match; Similar Symbol Name Match | Fast when symbols survive; meaningless on fully stripped pairs beyond defaults |
| Reference-based | Data Reference Correlator; Function Reference Correlator; Combined Reference Correlators | Uses already-accepted matches to imply neighbours - run after exact passes |
| Structural / ID-based | Function ID (FID) based matching; data-type and mnemonic-oriented correlators in the shipped set | Carries recompiled code where exact matching fails |
| Manual and implied | Manual Match Correlator; Implied Correlator | Analyst-asserted matches, and matches implied by accepted ones |

Documented run order (from the Version Tracking workflow help):

1. Run the exact correlators first - Exact Data, Exact Function
   Bytes, Exact Function Instructions - and bulk-accept and apply
   markup; unique exact matches are almost certainly correct.
2. Run the Symbol Match correlator next; accept its matches, then
   inspect individually before applying markup, because parameters
   may not line up exactly.
3. Handle the duplicate correlators with the related-matches tables
   open in both CodeBrowsers; duplicates are where wrong matches
   hide.
4. Run reference and remaining correlators to finish the tail.

Markup transfer discipline:

| Rule | Reason |
|---|---|
| A match must be accepted before its markup is applied | Applying markup to an unaccepted proposal ports names onto a guess |
| Markup items are individually reviewable (names, types, comments, labels) | A correct function match can still carry a stale type |
| Similarity is not identity | A high-similarity changed function is the patch-diff target: read it, do not just port markup over it |
| Session state is evidence | The session records which correlators ran and in what order; results are only reproducible with that record |
| Precondition checks come first | The workflow's precondition panel reports how well each program was analysed; tracking between badly analysed programs produces confident garbage |

### Headless analyzer operations in depth

The headless launcher is `support/analyzeHeadless` (`.bat` on
Windows, extensionless elsewhere). Documented usage shape:
`analyzeHeadless <project_location> <project_name>[/<folder_path>]`
or a `ghidra://` server repository path, followed by options.
`-import` and `-process` cannot both appear.

| Flag (documented) | Effect |
|---|---|
| `-import <file or directory>...` | Import and analyse the given files (wildcards supported) |
| `-process [<project_file>]` | Run analysis and/or scripts on programs already in the project; wildcards supported |
| `-preScript <ScriptName> [args]` | Run a script before analysis, per program |
| `-postScript <ScriptName> [args]` | Run a script after analysis, per program |
| `-scriptPath "<path>[;<path>...]"` | Add directories searched for scripts |
| `-propertiesPath "<path>..."` | Add directories searched for script `.properties` files |
| `-log <path>` | Write the import/process/analysis log to a file |
| `-scriptlog <path>` | Write script output to a separate log file |
| `-overwrite` | Overwrite conflicting existing project files on import |
| `-recursive` | Recurse into directories and project sub-folders |
| `-readOnly` | Process without saving changes |
| `-deleteProject` | Delete the project after processing completes |
| `-noanalysis` | Import or process without running auto-analysis |
| `-processor <languageID>` | Force the language for imported files |
| `-cspec <compilerSpecID>` | Force the compiler specification |
| `-loader <loader name>` | Force a specific loader |
| `-analysisTimeoutPerFile <seconds>` | Bound analysis time per file; a timeout is a coverage gap to report, not a success |
| `-max-cpu <cores>` | Limit CPU cores used |
| `-keystore`, `-connect`, `-p`, `-commit` | Shared-project (server repository) authentication and commit options |

Headless failure discipline, in addition to the basics above:

- A project already open in the GUI blocks headless work against it;
  schedule batch runs against closed projects.
- Passing values between scripts in one run is a documented pattern
  (headless scripts can stash state for later scripts); log what was
  passed, or the run is not reproducible.
- Scripts that call interactive `ask*` methods fail or hang headless;
  headless-safe scripts take arguments instead - this is the single
  most common reason a GUI-tested script dies in a batch.

### Scripting in depth - GhidraScript, Jython, and PyGhidra

| Route | Runtime | Status and use |
|---|---|---|
| Java GhidraScript | The JVM, compiled by Ghidra's script infrastructure | The native route: a script extends `GhidraScript` and implements `run()`; full API, best performance, what the shipped script library is mostly written in |
| Python via Jython | Jython (Python 2.7 dialect) inside the JVM | The long-standing built-in Python route; scripts use the same Java API through Jython; modern Python 3 syntax and CPython libraries are not available - this limitation is real, not a configuration error |
| PyGhidra | CPython 3 driving Ghidra through JPype | Originally developed by the Department of Defense Cyber Crime Center (DC3) under the name Pyhidra; now shipped and integrated with Ghidra (documented for Ghidra 11.3 and later installs), usable standalone (`pip install pyghidra`, `GHIDRA_INSTALL_DIR` set) and from the GUI |

PyGhidra documented entry points:

| Entry point | Use |
|---|---|
| `pyghidra.start()` | Start the JVM/Ghidra connection from CPython, after which `import ghidra` exposes the API |
| `pyghidra.open_program()` | Open (and optionally analyse) a binary with project, language, compiler, and loader parameters, yielding a flat-API handle |
| `pyghidra.run_script()` | Run an existing Ghidra script under CPython; present in earlier releases and deprecated in the newest PyGhidra line in favour of newer helpers - check the installed version's README before relying on it |

Contradiction resolved: older material presents Jython as "the
Python for Ghidra" and newer material presents PyGhidra as a drop-in
replacement for all Python scripting. Both are half-true. Jython
remains the in-GUI interpreter in many installs, while PyGhidra is
the CPython route; a Jython script may need changes to run under
PyGhidra (documented warning), and neither route changes the
underlying Java API the script ultimately calls.

GhidraScript state the API hands every script:

| Provided state | Meaning |
|---|---|
| `currentProgram` | The program the script runs against |
| `currentAddress` / `currentSelection` / `currentHighlight` | Cursor and selection context (GUI runs); headless scripts must not depend on them |
| `monitor` | The task monitor for progress and cancellation checks in long loops |
| Flat API helpers | Convenience methods layered over the program model (function, reference, and symbol managers) |

Script patterns beyond the basics:

| Pattern | Use |
|---|---|
| Decompiler interface from a script | Programmatically decompile functions and walk high p-code for automated checks (the documented route used by published p-code research) |
| Transaction-wrapped edits | Batch changes inside a program transaction so a failed script leaves no half-applied state |
| Script-to-script chaining | `runScript()` from inside a script, and multiple `-preScript`/`-postScript` entries headless, for staged pipelines |

### Extensions, loaders, and data type archives

| Extension kind | Documented shape |
|---|---|
| Module / extension zip | A Ghidra module (analyzers, plugins, loaders, scripts) installed as an extension and enabled per install |
| Loader | Imports a file format into a program; choosing `-loader` headless or the loader at import decides block layout and language seeding |
| Processor module | A SLEIGH specification plus its compiled `.sla`, `.pspec` (processor spec), `.cspec` (compiler spec), and `.ldefs` (language definitions) files under the processor's `data/languages` directory |
| Data type archive (`.gdt`) | A portable archive of data types, created from a program's types and opened in other projects; the standard way to share recovered types between analysts and engagements |
| Function ID database (`.fidb`) | A database of known-function fingerprints consumed by the Function ID Analyzer; built from analysed library programs |
| Script bundle | A directory of GhidraScripts found via the script directories / `-scriptPath` |

SLEIGH work, at the level an operator needs: adding or fixing a
processor means editing the `.slaspec` source (instruction patterns,
display, and the p-code semantics each constructor emits), recompiling
it to `.sla`, and re-importing - because a wrong p-code semantic is a
wrong decompilation for every binary of that processor, SLEIGH edits
are validated against known instruction encodings before use.

### Shared projects and multi-user workflow

| Element | Documented shape |
|---|---|
| Ghidra Server | Hosts shared repositories; analysts connect from the project window or via `ghidra://` headless paths |
| Check-out / check-in | A program is checked out for editing and checked back in with a comment; version history is kept per file |
| Version history and undo of check-in | Prior versions of a program file can be opened read-only for comparison - a second, coarser diff route alongside Version Tracking |
| Repository users and permissions | Server-administered; project access is an authorization-gate item (see Authorization & scope) |

Multi-user discipline:

- One writer per program at a time is enforced by check-out; respect
  it instead of copying programs sideways to dodge the lock.
- Check in at finding boundaries with comments that name what
  changed; the history is the team's work log.
- A shared project and a headless batch never write at the same time:
  schedule one or the other.

### BSim concepts

BSim (Behavioural Similarity) shipped as a major new feature in
Ghidra 11.0 (December 2023). It finds functions that implement the
same semantics across binaries - including across compilers,
optimisation levels, and architectures - at database scale.

| Concept | Documented shape |
|---|---|
| Feature vector | Each function is reduced by the decompiler to a vector of feature hashes derived from its normalised data-flow (high p-code / SSA graph): operators, operand sizes, and flow relationships are encoded; names, assigned types, and storage locations are not |
| Weighting | Features are weighted by rarity across a corpus; shipped weighting schemes include the 32-bit and 64-bit schemes, a `nosize` scheme that is blind to operand-size differences for cross-bitness matching, and a `cpool` scheme for constant-pool (JIT/bytecode) architectures |
| Similarity and significance | Queries return a similarity score (0 to 1) and a significance score; both matter - a high-similarity match on ubiquitous features is weak evidence |
| Back ends | Feature vectors are stored in a database served separately from the Ghidra Server: H2 for small local use, PostgreSQL or Elasticsearch for scale and sharing |
| Population | The `bsim` command-line utility generates signatures for analysed programs and commits them to the database |
| Querying | From the GUI against a configured BSim database, for the current program's functions |

BSim discipline:

- BSim proposes; the analyst disposes. Open both functions before
  porting a name from a BSim hit.
- A BSim database is only as good as its corpus: record which corpus
  and weighting scheme produced a hit, exactly as with signature
  provenance elsewhere in this skill.
- BSim complements, and does not replace, Version Tracking: BSim
  searches a corpus for similar functions; Version Tracking compares
  two specific programs exhaustively.

### Debugging via the Ghidra Debugger

The Debugger is a separate Ghidra tool (present since Ghidra 10.0)
built on a dynamic-analysis framework: Ghidra itself is not the
debug engine - connectors drive external engines and mirror the
target's state into a trace inside Ghidra, where the static Listing
and the live state are shown together.

| Connector (documented families) | Engine |
|---|---|
| dbgeng connector | The Windows debugging engine behind WinDbg (`dbgeng.dll`) |
| dbgmodel connector | The WinDbg Preview data-model engine (`dbgmodel.dll`), with time-travel debugging support in that engine |
| GDB connector | GNU GDB on Unix-like targets |
| LLDB connector | LLDB, primarily macOS and Unix targets |

Version contradiction resolved - read this before following any
tutorial: Ghidra 11.3 removed the old IN-VM and GADP launchers and
connectors and their supporting API, replacing them with
TraceRmi-based implementations. Material written against Ghidra
10.x-11.2 that tells you to launch "IN-VM" or connect over "GADP" is
outdated for 11.3 onward; the connector families above survive, the
launch mechanics changed. The same release line extended kernel
debugging (LLDB connector against the macOS kernel; dbgeng connector
against a Windows kernel in a VM via eXDI).

Debugger discipline:

- Debugging executes the sample: it needs the execution limb of the
  authorization gate, an isolated environment, and a trace kept with
  the case.
- Emulation is the middle option: Ghidra's p-code emulator
  (`PcodeEmulator`, with a JIT-accelerated `JitPcodeEmulator`
  introduced in 11.3 for scripting use) executes p-code without
  running the native sample at all.

### Performance tuning for large binaries

| Lever | Effect and guidance |
|---|---|
| Decompiler Parameter ID scope | The most expensive common analyzer; leave it off for the initial pass on large programs and run it one-shot on the regions that matter |
| Analyzer selection | Trimming genuinely irrelevant passes (media, resources) helps; trimming reference or function passes does not - it moves the cost into manual work |
| `-max-cpu` headless | Bounds cores per run; parallelise across files with several bounded runs instead of one unbounded run, within the engagement's resource limits |
| `-analysisTimeoutPerFile` headless | Prevents one pathological file from consuming a batch; every timeout must be reported as a coverage gap |
| Memory | Ghidra's launch configuration sets the JVM heap; large programs need it raised deliberately, and the setting belongs in the case notes for reproducibility |
| Local storage | Projects on local disk during heavy analysis (see Tooling); network filesystems dominate wait time on big programs |
| Program size hygiene | One program per binary; do not import a whole firmware filesystem as a single program to save clicks |

### Adversary grounding

How Ghidra is used in documented, public, real-world analysis:

| Setting | Documented use |
|---|---|
| National-scale malware work | Ghidra was built by the NSA for its own analysts and released publicly at RSA in March 2019; its stated design drivers were scale and teaming on large reverse-engineering efforts - the shared-project and headless features in this file exist for that workload |
| Malware labs | Practitioner malware workflows run samples through import, auto-analysis, and decompiler-led reading in CodeBrowser, with headless batch analysis across sample sets and scripted extraction of configurations and indicators - the batch-then-deep-dive shape of the walkthrough above is the published lab pattern |
| Vulnerability research and patch diffing | Version Tracking's documented purpose includes comparing a patched build against its predecessor so analyst effort lands on the changed functions - the standard public method for locating a vendor fix and the bug it closes |
| Cross-architecture similarity hunting | BSim's documented purpose - matching functions across compilers and architectures from decompiler feature vectors - is used to find known vulnerable or malicious functions inside new binaries and firmware corpora |
| Adversary tradecraft (defensive relevance) | The same openness cuts both ways: attackers use Ghidra against defender tooling and target software. Obfuscation that defeats p-code normalisation, anti-debug logic aimed at the connector engines, and stripped builds that defeat symbol correlators are the documented friction points the analyst plans around |

Grounding rule: these are documented uses by defenders and
researchers. The skill teaches the tool; the authorization gate
decides the target.

## Tooling

| Tool | Role in this skill |
|---|---|
| Ghidra GUI (CodeBrowser) | Primary interactive analysis environment |
| Headless analyzer | Batch import, analysis, and scripting from the terminal |
| Decompiler window | Pseudocode reading and in-place renaming |
| Symbol Tree and Listing | Navigation and ground-truth verification |
| Data Type Manager | Struct, enum, and typedef recovery |
| Version Tracking tool | Cross-build function correlation |
| Script Manager and Python console | Running and developing automation |
| Debugger integration | Dynamic follow-up where the engagement scope allows it |
| Terminal / shell | Hashing, project file management, headless invocation |
| REA | Independent triage or cross-check of a binary before deep Ghidra work |

Tooling notes:

- Record the exact Ghidra version in the case notes; decompiler output
  and project format both vary by release.
- Keep projects on local storage during heavy analysis; network
  filesystems make large programs painfully slow.
- The terminal is the control plane for headless work - GUI and
  headless runs against one project must not overlap in time.

## Evidence & reporting

Use the Evidence -> Finding -> Path structure for every result.

Evidence: the raw, replayable facts from the project.

| Evidence item | Minimum content |
|---|---|
| Function record | Address, current name, signature if recovered |
| Decompilation excerpt | Function address and the lines relied on |
| Listing excerpt | Address range for claims pseudocode cannot carry alone |
| Reference list | Source and destination addresses with reference types |
| Data type record | The recovered type as shown in the Data Type Manager |
| Bookmark export | Location, category, and note text |
| Analyzer record | Analyzer list and non-default options used |
| Headless log | The run's console output for scripted passes |

Finding: the conclusion the evidence supports, at the strength the
evidence allows. A conclusion drawn from decompilation that was never
checked against the Listing is marked as such.

Path: the replayable walk - the anchor symbol, the reference chain,
the functions visited in order, and the point of conclusion, all with
addresses.

Reporting rules:

- Name the project and program, and record the target hash.
- Include the analyzer configuration; without it the work cannot be
  reproduced.
- State coverage honestly: unanalysed regions, failed analyzers, and
  functions deliberately left unread.

## Defence notes

| Defensive use | How this skill supports it |
|---|---|
| Independent verification of a vendor binary | Read the shipped code rather than trusting documentation |
| Pre-release audit of own builds | Survey imports and trace data handling before shipping |
| Regression check between builds | Version Tracking shows exactly which functions changed |
| Incident support | Establish what a suspicious binary can and cannot do |
| Hardening verification | Check mitigations and unsafe API use in the final artifact |

Analyst-side safety:

- Analyse samples in an isolated environment; a Ghidra project is
  data, but the scripts and extensions run inside it are code.
- Review third-party scripts and extensions before first run, exactly
  as you would any downloaded tooling.
- Anti-analysis logic in the sample affects dynamic follow-up, not the
  static record - note it when you see it so nobody is surprised later.

## Common mistakes

| Mistake | Consequence | Correction |
|---|---|---|
| Judging code before auto-analysis finishes | Half-built functions read as broken logic | Wait for analysis, check the log |
| Accepting a wrong language detection | Every view is subtly wrong | Verify language and compiler spec at import |
| Reading only the decompiler | Pseudocode artefacts become findings | Verify load-bearing lines in the Listing |
| Leaving default names on the analysed path | Reports cite meaningless addresses only | Rename as you understand, sweep before reporting |
| Ignoring analyzer options | Results nobody can reproduce | Record the configuration with the evidence |
| Bookmarks without notes | Locations nobody can interpret later | Write the reason at creation time |
| Trusting headless batches unsampled | Silent skips reported as coverage | Hand-check a sample of every batch |
| Running unreviewed scripts in a shared project | Database-wide damage with no author present | Review first, test on a copy |
| Accepting all version-tracking matches | Wrong markup ported to the new build | Verify the low-confidence tail by hand |
| Concurrent GUI and headless edits to one program | Corruption and lost work | One writer at a time per program |

## Self-check

- [ ] Target hash, scope, and permission recorded before import
- [ ] Language and compiler specification verified at import time
- [ ] Image base and memory blocks confirmed before analysis
- [ ] Auto-analysis completed and its log reviewed for failures
- [ ] Analyzer configuration recorded for reproducibility
- [ ] Survey completed: entry points, imports, exports, strings
- [ ] Library code identified so effort lands on first-party logic
- [ ] Load-bearing pseudocode verified against the Listing
- [ ] Repeated offset patterns recovered into named data types
- [ ] Functions on the analysed path renamed with role-based names
- [ ] Key symbols traced backward to sources and forward to sinks
- [ ] Bookmarks placed with note text for every report citation
- [ ] Scripts reviewed, idempotent, and tested on a project copy
- [ ] Headless batch results sampled by hand before being trusted
- [ ] Version-tracking low-confidence matches verified individually
- [ ] Report uses Evidence -> Finding -> Path with addresses throughout
- [ ] Coverage gaps and unanalysed regions stated in the report
- [ ] Version Tracking run in documented correlator order, low tail verified
- [ ] BSim hits verified by reading both functions before any name is ported
- [ ] Debugger material checked against the installed release (TraceRmi era vs IN-VM/GADP era)
- [ ] Python route (Jython vs PyGhidra) named in the notes for every script relied on
- [ ] Headless timeouts and skipped files reported as coverage gaps
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Consulted for this file; credibility ranked, highest first.

| Source | Class | Used for |
|---|---|---|
| NSA Ghidra documentation and help (ghidradocs.com): Headless Analyzer README and class material | Official tool documentation | `analyzeHeadless` syntax and every flag in the headless table |
| NSA Ghidra help: Version Tracking correlators and Version Tracking workflow | Official tool documentation | Correlator families, documented run order, precondition panel |
| NSA Ghidra documentation: SLEIGH language specification | Official tool documentation | SLEIGH, p-code address spaces and operation families |
| NSA Ghidra release notes / What's New (11.3 line) | Official tool documentation | TraceRmi replacing IN-VM/GADP, `JitPcodeEmulator`, PyGhidra integration, JDK 21 requirement |
| NSA Ghidra documentation: PyGhidra README (Ghidra 11.3+ installs; PyPI `pyghidra`) | Official tool documentation | `pyghidra.start()`, `open_program()`, `run_script()` status, DC3 origin |
| NSA Ghidra class material: Debugger getting started; Debugger developer guide | Official tool documentation | Connector families (dbgeng, dbgmodel, GDB, LLDB), framework shape |
| Quarkslab: BSim explained once and for all | Practitioner research (against the Ghidra 12.0 source tag) | Feature-vector construction from high p-code, LSH and cosine-similarity comparison |
| malware.re: A Quick Look at Ghidra BSim | Practitioner material | BSim's Ghidra 11.0 debut, `bsim` utility, H2/PostgreSQL/Elasticsearch back ends, weighting schemes |
| NCC Group research: exploring Ghidra decompiler internals for p-code analysis | Practitioner research (Ghidra 10.1.2) | Raw vs high p-code, Decompiler Parameter ID behaviour and defaults, decompiler action groups |
| Practitioner course and tip material on headless execution and first sessions (Ghidra 11.x based) | Practitioner material | Headless invocation pitfalls, one-shot Decompiler Parameter ID, Function ID usage |
| Public Ghidra script and documentation repositories | Repository as learning index only | Behaviour cross-checks for GhidraScript state and headless patterns; no text copied, no dependency taken |

Outdated material flagged during research: debugger tutorials
written against Ghidra 10.x-11.2 describe IN-VM and GADP launchers
that Ghidra 11.3 removed; Python material predating PyGhidra's
integration describes Jython as the only Python route; BSim material
predating December 2023 cannot exist, since the feature shipped in
Ghidra 11.0 - any older "BSim" claim is about a different tool.


Primary entry points (verified):

- [NSA, Ghidra (NationalSecurityAgency/ghidra)](https://github.com/NationalSecurityAgency/ghidra) — official source, releases and issue tracker.
- [NSA, Ghidra releases](https://github.com/NationalSecurityAgency/ghidra/releases) — release artefacts and What's New per version.
- [Ghidra official site](https://ghidra-sre.org/) — official entry point (redirects to the NSA repository).
- [NSA, Ghidra](https://www.nsa.gov/ghidra) — NSA project page.
- [Ghidra documentation (ghidradocs.com)](https://www.ghidradocs.com/) — hosted help, class material and API javadoc entry point.
- [Ghidra, Getting Started](https://ghidradocs.com/11.4_PUBLIC/GettingStarted.html) — GUI/headless/PyGhidra/BSim modes and requirements.
- [Ghidra, What's New (11.0, BSim introduction)](https://www.ghidradocs.com/11.0_PUBLIC/docs/WhatsNew.html) — BSim debut and Version Tracking changes.
- [Ghidra API javadoc, All Classes and Interfaces](https://www.ghidradocs.com/12.1_PUBLIC/docs/GhidraAPI_javadoc/api/allclasses-index.html) — scripting/API surface index.
- [PyGhidra on PyPI](https://pypi.org/project/pyghidra/) — CPython integration package entry point.
- [NSA, Attention Ghidra Users: Full Source Code Released](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/1805182/attention-ghidra-users-full-source-code-released/) — official source-release announcement.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

ghidra-reverse - headless Ghidra runner and script generator.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/ghidra_reverse.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py ghidra-reverse --help
```

Sinopsis: `usage: ghidra_reverse [-h] --binary BINARY [--out OUT] [--headless HEADLESS] [--run] [--timeout TIMEOUT] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py ghidra-reverse --binary 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py ghidra-reverse --evidence ./evidence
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
| `--headless HEADLESS` | path analyzeHeadless |
| `--run` | — |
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
