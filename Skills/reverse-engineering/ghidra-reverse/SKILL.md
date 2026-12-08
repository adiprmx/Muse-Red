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

Before any active step, record the authorization gate in writing:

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
