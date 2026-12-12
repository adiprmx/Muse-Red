---
name: binary-diff
description: Cross-version binary diffing and symbol migration with BinDiff, Diaphora, and Ghidra Version Tracking; use when porting names, types, and offsets between two builds of the same program or triaging what changed.
---

# Binary Diffing
Compare two builds of the same program at function, basic-block, and graph level to migrate symbols and isolate the changes that matter.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

| Aspect | What it means in practice |
|---|---|
| Core problem | Two binaries are versions of the same code, but addresses, layout, and compilation details differ, so a name learned in one build does not sit at the same address in the other |
| Core method | Build a mapping (an approximate graph isomorphism) between functions in the old binary and functions in the new binary, then transfer names, types, comments, and offsets along that mapping |
| Foundational work | Thomas Dullien (Halvar Flake) and Rolf Rolles, "Graph-based comparison of Executable Objects" — structural comparison of call graphs and flow graphs, later the basis of zynamics BinDiff |
| Structural idea | A function is identified less by its bytes, which shift with recompilation, than by the shape of its flow graph, its position in the call graph, the strings and constants it references, and the functions it calls |
| Small primes product (SPP) | Assign a distinct small prime to each distinct instruction mnemonic or AST node type, multiply them for a block or function; factorisation recovers the multiset, so reordered instructions still produce a comparable value |
| MD index | BinDiff metric that characterises graph structure top-down and bottom-up; the flow-graph MD index difference carries about 50% of the BinDiff function similarity weight (BinDiff Manual) |
| Primary outputs | Matched function pairs with similarity and confidence, unmatched (added/deleted) functions, basic-block level changes inside matched pairs, and a ported symbol map |
| Primary consumers | Symbol migration after an update, patch triage, malware variant comparison, firmware version comparison, and recovering names for a build whose PDB is unavailable |
| What it is not | A byte diff. Byte diffs (for example `cmp -bl`, `radiff2 -u`) locate differing offsets but cannot tell you which function a byte belongs to or whether the change is semantic |
| Scale reality | A monthly operating system update can touch thousands of functions; the skill is mostly triage discipline, not diffing mechanics |

### Key vocabulary

| Term | Definition as used by the tools |
|---|---|
| Primary / source | The older or better-understood binary; in BinDiff the first BinExport, in Ghidra Version Tracking the source program |
| Secondary / destination | The newer or target binary that receives ported markup |
| BinExport | Google's export format (protocol-buffer based, `binexport2.proto`) holding disassembly, flow graphs, and call graph for one binary; produced from IDA Pro, Ghidra, or Binary Ninja and consumed by the BinDiff differ |
| Flow graph | Control-flow graph of one function: basic blocks as nodes, jumps as edges |
| Call graph | Graph of functions as nodes and calls as edges for the whole program |
| Fixed point | An initial high-confidence match used as an anchor; BinDiff iteratively expands from fixed points to neighbours in the call graph |
| Correlator | Ghidra Version Tracking term for one matching algorithm that scores candidate associations between source and destination items |
| Heuristic | Diaphora term for one matching rule, executed in a defined order because earlier, stronger rules consume matches that weaker rules must not re-use |
| Ratio (Diaphora) | Similarity value for a candidate pair; Diaphora sorts results into best, partial, and unreliable choosers by ratio and heuristic class |
| Similarity (BinDiff) | Weighted score in [0,1]; 1.0 means identical in instructions considered, below 1.0 means parts changed; always read together with confidence |
| Confidence (BinDiff) | Average algorithm confidence for the match, weighted through a sigmoid squashing function; a high similarity from a weak algorithm is discounted by low confidence |
| Markup | In Ghidra Version Tracking, the names, types, comments, and other annotations transferred from source to destination for an accepted match |
| Anchor function | A function matched by an unambiguous means (export name, unique string, unique constant) from which neighbouring matches are derived |

### Why structure beats bytes

| Disturbance between builds | Effect on byte comparison | Effect on structural comparison |
|---|---|---|
| Function moved to a new address | Every absolute reference changes | Flow graph shape unchanged; match survives |
| Register allocation changed | Many instruction encodings change | Mnemonic multiset and graph shape mostly unchanged |
| Instruction scheduling reordered | Byte sequence differs | SPP and MD index are order-tolerant by design |
| Inlining decision changed | One function disappears, caller grows | Match degrades; flagged as unmatched plus a changed caller — a known hard case, not a silent error |
| Compiler version changed | Pervasive encoding and idiom changes | Degraded everywhere; diff adjacent builds from the same toolchain where possible |
| One bounds check added | A few bytes differ inside one function | Function still matches with similarity just below 1.0; the added block is exactly the signal patch triage looks for |
| Identical tiny helper functions | Bytes identical in many places | Ambiguous; needs call-graph context to disambiguate, and may remain genuinely unresolvable |

## When to use

| Situation | Why diffing is the right tool | First move |
|---|---|---|
| Program updated; prior reverse engineering must carry over | Re-analysing from scratch repeats weeks of work; most functions are unchanged | Diff old (annotated) against new, port markup, hand-check partial matches |
| New build's PDB is missing or was withdrawn, old build's PDB exists | Names exist for one side only; structural matching infers the other side | Load old build with PDB, export, diff, transfer inferred names with provenance notes |
| Vendor shipped a security update and the changed code must be found | The fix is a small subset of all changes | Diff the two builds, rank changed functions, hand off to patch analysis |
| Two malware samples are suspected variants | Shared code indicates shared lineage; differences indicate capability change | Diff and compare matched ratio, imports, and unmatched functions |
| Firmware images for two versions of a device | No symbols at all; structure and strings are the only handles | Extract filesystems, identify the changed executables, diff those |
| A supplier binary differs from the binary built from claimed source | Divergence shows where artefact and source disagree | Build from source, diff artefact against build, investigate unmatched regions |
| CTF or lab provides an old, understood build and a new target build | The old build is documentation for the new one | Diff, port names, then analyse only the delta |
| Library was statically linked into two different programs | The same library functions appear in both hosts | Diff to identify library code so effort goes to program-specific code |
| Crash occurs only on the new build | Regression is inside the delta | Diff, then focus dynamic analysis on changed functions on the crashing path |

### When not to use it

| Situation | Better approach |
|---|---|
| Only one binary exists | Single-binary reverse engineering; there is nothing to compare |
| The two binaries are unrelated programs | Similarity scores will be noise; compare behaviours and formats instead |
| Source code for both versions is available | Source diff is cheaper, exact, and carries comments and history |
| The change is in data, configuration, or resources, not code | Compare the data artefacts directly; function diffing will show nothing |
| Builds differ in architecture (for example x86 versus ARM) | Cross-architecture similarity is a research topic; the mainstream tools documented here assume the same architecture family |
| The binary is packed or heavily obfuscated and not yet unpacked | Unpack and normalise first; diffing packed stubs compares the packer, not the program |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Complete every row before any active step.

| Gate item | What must be recorded |
|---|---|
| Target | Exact binary names, versions, build numbers, architectures, and SHA-256 hashes of both sides |
| Scope | Which binaries and which questions are in scope (migration, triage, variant comparison); what is explicitly out of scope |
| Permission | Written basis for working on these binaries: own binaries, CTF or lab targets, vendor patches obtained for defensive research, or binaries the owner is engaged to assess |
| Source of binaries | Where each build came from (vendor update channel, own build system, lab image) and how its authenticity was checked |
| Symbol provenance | Where any PDB, DWARF, or symbol file came from and which build it claims to match |
| Handling | Where working copies, exports, and diff databases live, and who may see the ported results |
| Stop condition | The point at which work pauses: unexpected third-party code, unclear licence or engagement boundary, or a diff that appears to concern a system outside the engagement |

Rules that follow from the gate:

| Rule | Reason |
|---|---|
| Work on copies; keep originals untouched and hashed | A modified original destroys reproducibility of the diff |
| Authorized use only | Diffing is dual-use; the engagement defines whether migration, defensive patch research, or assessment is permitted |
| Patch-diff work stays at vulnerability research for defence and verification, proof-of-concept level only | Locating a fix to verify exposure and build detections is defensive; weaponisation is outside this skill |
| Record inference as inference | A name transferred by structural matching is a hypothesis with a score, not a vendor fact; keep the score with the name |
| Do not redistribute vendor binaries or PDBs beyond the engagement terms | Symbols and binaries remain the vendor's material |

## Workflow

```mermaid
flowchart LR
    A["1 · Frame the question"] --> B["2 · Prepare each binary independently"] --> C["3 · Run the first, exact pass"] --> D["4 · Run structural passes in strength order"] --> E["5 · Triage the result sets"] --> F["6 · Port symbols, types, and offsets"] --> G["7 · Verify the migration"] --> H["8 · Hand off"]
```

### Phase 1 — Frame the question

| Step | Action | Output |
|---|---|---|
| 1.1 | State the decision the diff must support: port symbols, find a fix, prove two samples are variants, or isolate a regression | One-sentence question |
| 1.2 | Identify the exact pair: last known good/old build and first new build; avoid skipping intermediate versions | Version pair record |
| 1.3 | Confirm both binaries are the same architecture, bitness, and broadly the same toolchain generation | Comparability note |
| 1.4 | Hash both binaries (SHA-256) and record file sizes and build identifiers from version resources or ELF notes | Evidence inventory |
| 1.5 | Decide the success threshold in advance: for migration, coverage of named functions; for triage, a ranked shortlist | Acceptance criteria |

### Phase 2 — Prepare each binary independently

| Step | Action | Detail |
|---|---|---|
| 2.1 | Load each binary in the disassembler and let auto-analysis finish | Do not diff half-analysed databases; function discovery differences masquerade as code changes |
| 2.2 | Apply the correct PDB or DWARF where legitimately available | In WinDbg terms, a PDB must match the binary's GUID/age and timestamp; a same-named PDB for another build is wrong symbols (Microsoft Learn, Verifying Symbols) |
| 2.3 | Check function counts and totals per side | Wildly different counts signal an analysis problem, a different build configuration, or a packed side |
| 2.4 | Rename nothing by hand yet on the destination | Manual guesses pollute the match statistics the tools compute |
| 2.5 | Note library and thunk functions | Most tools exclude or mark library functions; knowing the proportion explains match totals |
| 2.6 | Export each side in the format the differ consumes | BinExport for BinDiff; Diaphora SQLite databases from IDA; Ghidra programs for Version Tracking or ghidriff |

### Phase 3 — Run the first, exact pass

| Step | Action | Detail |
|---|---|---|
| 3.1 | Run exact matching first | Identical bytes, identical instructions, identical names — the matches no reasonable method disputes |
| 3.2 | Record global statistics | Matched/unmatched counts and overall similarity frame every later judgement |
| 3.3 | Sanity-check a sample of exact matches | Open several pairs; confirm the tool compared what you think it compared |
| 3.4 | Accept and apply exact markup before weaker passes (Ghidra Version Tracking practice) | Exact correlators first is the documented recommended order; it prevents weaker algorithms from stealing correct matches |

### Phase 4 — Run structural passes in strength order

| Step | Action | Detail |
|---|---|---|
| 4.1 | Run flow-graph and call-graph structural matchers | MD index, prime signature, graph hashes |
| 4.2 | Run reference-based matchers | String references, constants, imported calls, data references; in Ghidra these are the reference and implied correlators |
| 4.3 | Run neighbourhood expansion | Callers and callees of accepted matches become candidates (BinDiff fixed-point expansion; Diaphora local affinity) |
| 4.4 | Only then enable partial and unreliable heuristics | Diaphora separates these explicitly; keep them in their own result set, never merged silently with best matches |
| 4.5 | Re-run statistics after each pass | A pass that adds many low-ratio matches and few plausible ones is hurting, not helping |

### Phase 5 — Triage the result sets

| Set | Meaning | Handling |
|---|---|---|
| Matched, similarity 1.0 | Unchanged function | Port markup automatically |
| Matched, similarity just below 1.0 | Small change — the classic patch shape | Port markup; queue for change review if triaging |
| Matched, mid similarity | Substantial edit, refactor, or a wrong match | Verify by eye before porting; compare callees and strings |
| Matched, low similarity or low confidence | Speculative | Do not port without independent confirmation |
| Unmatched in new binary | Added function, inlined-away survivor, or failed match | Investigate individually for triage; for migration, these are new work |
| Unmatched in old binary | Deleted function or failed match | Confirm deletion by checking callers in the new call graph |

### Phase 6 — Port symbols, types, and offsets

| Step | Action | Detail |
|---|---|---|
| 6.1 | Transfer function names for accepted matches | Keep a mapping table outside the database as evidence |
| 6.2 | Transfer prototypes and parameter names | Ghidra Version Tracking can apply function signature markup; verify calling convention compatibility first |
| 6.3 | Transfer structure types field by field | See the type migration tables in Techniques; never bulk-apply a structure whose size changed without checking offsets |
| 6.4 | Transfer comments and bookmarks selectively | Stale comments on changed functions mislead; port comments for unchanged functions, re-derive for changed ones |
| 6.5 | Record per-item provenance | Source address, destination address, matcher used, similarity, confidence, reviewer decision |

### Phase 7 — Verify the migration

| Step | Action | Detail |
|---|---|---|
| 7.1 | Spot-check ported names against string and import evidence in the destination | A name whose function references none of the expected strings is suspect |
| 7.2 | Follow one known call chain end to end in the destination | Caller and callee names must agree with each other |
| 7.3 | Check that no two source names landed on one destination function | Collisions indicate a matcher error or merged functions |
| 7.4 | Compare coverage against the Phase 1 threshold | Report the real coverage number, including what remains unnamed |

### Phase 8 — Hand off

| Step | Action |
|---|---|
| 8.1 | Deliver the mapping table, statistics, and the list of unresolved functions |
| 8.2 | For patch triage, deliver the ranked changed-function shortlist with the evidence for each ranking |
| 8.3 | Archive exports, diff databases, and tool versions so the diff can be reproduced |

## Techniques

### Reading BinDiff similarity and confidence (BinDiff Manual, Google/zynamics)

| Component of function similarity | Documented weight | Interpretation |
|---|---|---|
| Matched flow-graph edges / total edges | About 25% | Control-flow wiring preserved |
| Matched basic blocks / total blocks | About 15% | Block-level survival |
| Matched instructions / total instructions | About 10% | Instruction-level survival (mnemonics considered, not raw addresses) |
| Flow-graph MD index difference | About 50% | Structural shape; dominant term |
| Final value | Similarity multiplied by confidence | Weak-algorithm matches are discounted even if they look similar |

| Component of whole-binary similarity | Documented weight |
|---|---|
| Matched flow-graph edges / total edges | About 35% |
| Matched basic blocks / total blocks | About 25% |
| Matched functions / total functions | About 10% |
| Matched instructions / total instructions | About 10% |
| Call-graph MD index difference | About 20% |

| Score band (practice, not a vendor guarantee) | Reading | Action |
|---|---|---|
| 1.0 | Identical by the metrics considered | Port automatically |
| 0.95 to 1.0 | Tiny change; typical single-check patch shape | Port; review the delta |
| 0.85 to 0.95 | Moderate edit | Port after visual check |
| 0.70 to 0.85 | Heavy edit or partial mismatch | Verify callees, strings, constants before porting |
| 0.50 to 0.70 | Speculative | Independent confirmation required |
| Below 0.50 | Likely wrong or a rewrite | Treat as unmatched until proven otherwise |

### BinDiff function-matching algorithms (BinDiff documentation)

| Algorithm | What it matches on | Documented quality | Documented performance |
|---|---|---|---|
| Hash matching | Hash of function bytes/instructions | Very good | Very good |
| Name hash matching | Hash of the function name | Very good | Very good |
| Edges flow graph MD index | MD index over flow-graph edges | Very good | Medium |
| Edges call graph MD index | MD index over call-graph edges | Good | Medium |
| MD index matching, flow graph, top-down/bottom-up | Structural index from entry and exit directions | Good | Very good |
| Prime signature matching | Small-primes signature of instructions | Good | Very good |
| MD index matching, call graph, top-down/bottom-up | Call-graph structural index | Good | Very good |
| Edges proximity MD index | MD index of neighbouring edges | Medium | Poor |
| Call sequence matching (exact / topology / sequence) | Ordered calls to subfunctions | Very poor (per BinDiff docs) | Good |
| String references | Functions referencing the same strings | Useful anchor, not a standalone proof | Good |
| Instruction count | Equal instruction counts | Weak alone; a filter, not a matcher | Very good |
| Address sequence | Relative position in the binary | Weak; breaks when layout shifts | Very good |

### BinDiff basic-block matching inside a matched function

| Algorithm | Basis |
|---|---|
| Hash matching | Identical basic-block instruction hash |
| Prime matching | Prime signature of the block's instructions |
| Edge prime product matching | Primes assigned per edge type (conditional, unconditional, and so on) multiplied for the block's edges |
| Call references | Block calls an already-matched function |
| MD index matching | Structural index of the block in its flow graph |
| Entry/exit point matching | Block is the function entry or an exit; lowest confidence, used last |
| Instruction matching after blocks | Longest common subsequence over instructions of matched block pairs |

### Diaphora heuristic families (Diaphora documentation and wiki; order matters)

| Heuristic | Matching basis | Reliability class in Diaphora terms |
|---|---|---|
| Same RVA and hash | Same relative virtual address and same bytes hash (MD5 of function bytes) | Very good |
| Same order and hash | Same ordinal position and same bytes hash | Very good |
| Function hash | Hash of non-relative bytes | Very good |
| Bytes hash and names | Bytes hash plus referenced names | Very good |
| Same name | Identical function name in both databases | Good to perfect where names are real symbols |
| Equal assembly | Identical cleaned (normalised) assembly | High |
| Equal pseudo-code | Identical cleaned Hex-Rays pseudo-code | High |
| Equal microcode | Identical cleaned microcode | High |
| Same address, nodes, edges, mnemonics | RVA plus graph counts plus mnemonic sequence | Good |
| Same rare MD index | MD index equal and rare (one or two occurrences) | Good |
| Same MD index and constants | MD index plus constant set | Good |
| All or most attributes | Graph and non-graph attributes jointly | Good |
| Same constants | Identical constant set | Medium to good |
| Same address, nodes, edges, primes (reordered) | Counts plus primes product tolerant of reordering | Good |
| Nodes, edges, complexity, mnemonics, names, prototype, in/out degree | Full attribute conjunction including cyclomatic complexity | Good |
| Mnemonics small-primes-product | SPP over mnemonics only | Medium to good |
| Small names difference | Edit distance between names is small | Medium; useful after renames |
| Pseudo-code fuzzy hash | DeepToad/kfuzzy-style fuzzy hash of pseudo-code | Good |
| Similar pseudo-code and names | Pseudo-code similarity plus same names/constants | Medium to good |
| Topological sort hash | Tarjan strongly-connected-components order hash of the graph | Medium to good |
| Strongly connected components SPP | SPP over SCCs of the graph | Medium |
| Pseudo-code fuzzy AST hash | SPP over the decompiled AST node types | Good for compiler-idiom tolerance |
| Call graph fuzzy hash | SPP-based hash over call-graph neighbourhood | Medium |
| Same string references | Identical referenced string set | Medium to good anchor |
| Same imported calls | Identical import call set | Medium |
| Loop and switch structure matching | Counts/shapes of loops and switch tables | Partial-class heuristic in Diaphora |
| Compilation-unit / named-function matching | Names from debug or compilation-unit data | Trusted-max class in Diaphora |
| Local affinity | Candidate is adjacent to already-matched pairs | Expansion heuristic, not a primary matcher |

Diaphora result classes, kept separate by design:

| Class | Meaning | Porting rule |
|---|---|---|
| Best matches | Ratio 1.0 or no-false-positive heuristics | Port |
| Partial matches | Ratio roughly 0.5 to 1.0 from ratio heuristics | Verify, then port |
| Unreliable matches | Low ratio or explicitly unreliable heuristics | Never port silently |

### Ghidra Version Tracking correlators (Ghidra documentation)

| Correlator | Matches | Notes |
|---|---|---|
| Exact Data Match | Defined data identical in both programs | Reports similarity and confidence 1.0 for unique exact data |
| Duplicate Data Match | Data whose correspondence is not 1:1 (1:N, M:1, M:N) | Needs analyst disambiguation |
| Similar Data Match | Near-identical data | For data that changed slightly |
| Exact Function Bytes Match | Functions with identical bytes | Run early; accept in bulk |
| Exact Function Instructions Match | Functions with identical instruction sequence ignoring some encoding detail | Run early |
| Duplicate Function Instructions Match | Instruction-identical functions occurring multiple times | Disambiguate with related matches |
| Exact Symbol Name Match | Same symbol name, one-to-one | Strong where symbols are genuine |
| Duplicate Exact Symbol Name Match | Same name occurring multiple times | Disambiguate manually |
| Similar Symbol Name Match | Near-equal names | Catches systematic renames |
| Symbol Name Match (general) | Name-based association family | Inspect parameters before applying signature markup |
| Data Reference Correlator | Uses accepted data matches to propose function matches | Reference class: depends on earlier matches |
| Function Reference Correlator | Uses accepted function matches to propose related matches | Reference class |
| Implied Match Correlator | Items implied by accepted matches (for example via references) | Powerful expansion; errors propagate, so run after exact passes |
| Manual Match Correlator | Analyst-created associations | The escape hatch for algorithmic misses |
| Legacy Import Correlator | Imports matches from earlier tracking data | For continuing long-running projects |

Recommended correlator order (Ghidra Version Tracking workflow documentation): exact data, exact function bytes, and exact function instructions first; then symbol match; then duplicate correlators with manual disambiguation; then reference and implied correlators.

### ghidriff engines (ghidriff documentation, PyPI and project docs)

| Engine | Matching basis | Character |
|---|---|---|
| SimpleDiff | Mostly known symbol names | Fast and predictable with symbols; degrades on stripped binaries |
| StructuralGraphDiff | Structural hashing, including Halvar-style structural graph comparison | Matches on flow shape rather than name |
| VersionTrackingDiff | Ghidra Version Tracking correlators (default in current documentation) | Multiple correlators; documented as the fast, latest implementation |

ghidriff output facts (documented): results stored as JSON and rendered as Markdown, optionally side-by-side HTML; primary use case stated by the project is patch diffing with a single command, suited to automation.

### Anchor selection for manual and semi-automated matching

| Anchor | Strength | Failure mode |
|---|---|---|
| Exported function name | Strongest; name is contractual | Only exported surface is covered |
| Imported API call sequence | Strong for wrappers around known APIs | Common wrappers collide |
| Unique long string reference | Strong | Strings get edited between versions |
| Format string with many specifiers | Strong; high entropy | Localisation changes break it |
| Large distinctive constant (for example a table or magic value) | Medium to strong | Tables get regenerated |
| Error-message string set of a function | Strong in aggregate | Single short strings collide |
| Switch jump table shape | Medium | Compiler changes reshape it |
| Rare instruction idiom (for example a specific crypto round pattern) | Medium to strong | Optimiser variation |
| Ordinal position between two anchored functions | Medium; a constraint, not a proof | Inserted functions shift ordinals |
| File offset or RVA equality | Weak alone | Layout shifts; Diaphora only trusts it combined with a hash |

### Symbol migration: what transfers, and under what check

| Artefact | Transfer condition | Extra check |
|---|---|---|
| Function name | Accepted match, no collision | Callees and strings agree |
| Function prototype | Match accepted and calling convention unchanged | Parameter count in decompilation agrees on both sides |
| Parameter names | Prototype transferred | Register/stack locations correspond |
| Return type | Prototype transferred | Use sites in callers agree |
| Local variable names | Same function body structure | Only for near-1.0 similarity; locals are compiler-shaped |
| Structure type definition | No size change, or size change fully explained | Every field offset re-verified (see below) |
| Enum values | Underlying constants unchanged in destination | Search destination for the constant set |
| Global variable name | Data match accepted | Referencing functions match the expected set |
| Comment | Function unchanged (similarity 1.0) | For changed functions, re-derive the comment |
| Bookmark / analysis note | Tied to an accepted match | Note must not assert behaviour the delta removed |

### Type and structure migration in detail

| Observation in destination | Likely meaning | Migration action |
|---|---|---|
| Structure size identical, field offsets identical | Type unchanged | Apply type as-is |
| Size grew by one pointer-sized field at the end | Field appended | Apply old fields; mark tail as unknown, investigate appends |
| Size identical, one field's type width changed in use | Field repurposed or split/merged | Do not apply blindly; map field uses one by one |
| Field offset shifted, later offsets shifted equally | Field inserted or removed before it | Rebuild the layout from access patterns, then apply |
| Access pattern shows two 32-bit accesses where one 64-bit access existed | Field split (for example a 64-bit counter split into halves) | Model as two fields; note the change |
| New alignment padding appears | Wider field inserted or alignment rule changed | Recompute layout with the platform alignment rules |
| Vtable gained an entry | Virtual function added (C++ ABI layout is implementation-defined; order is not portable) | Map entries by matching the pointed-to functions, not by slot alone |
| Vtable entry moved slots | Interface reordered or a function inserted | Match by target function identity |
| Embedded sub-structure offset changed | Container changed, not necessarily the sub-structure | Verify the sub-structure internally before moving it |
| Reference-count field accesses moved to a different offset | Header layout changed | Treat all lifetime reasoning as stale until re-derived |

### Missing-PDB inference

Situation: the old build has a matching PDB; the new build's PDB is unavailable, withdrawn, or never published. The inference is a diffing problem, not a guessing problem.

| Step | Method | Evidence produced |
|---|---|---|
| 1 | Load the old build with its verified PDB (Microsoft Learn: symbols must match the binary; use the symbol server path form `srv*<cache>*https://msdl.microsoft.com/download/symbols` and verify with module listing commands such as `lm` in WinDbg) | Named old database |
| 2 | Export the old build (BinExport or Diaphora database) with names intact | Export artefact |
| 3 | Analyse the new build without symbols; do not hand-name anything yet | Clean new database |
| 4 | Diff exact passes first; most unchanged internal functions match by hash | High-confidence map |
| 5 | Expand structurally from exports and string anchors | Growing map with scores |
| 6 | For each target internal function (for example a non-exported helper called by an exported wrapper), follow the call edge from an anchored caller | Candidate identification with the call path as evidence |
| 7 | Confirm by comparing the candidate's callees, strings, constants, and prototype against the old function | Confirmation note |
| 8 | Apply the inferred name with a provenance marker distinguishing it from vendor symbols | Auditable database |
| 9 | Report coverage honestly: matched with symbols, matched structurally, unmatched | Coverage statement |

| Inference risk | Mitigation |
|---|---|
| Two near-identical helpers swapped | Compare full callee sets and every call site, not just the body |
| Function inlined in the new build | Look for its body inside callers; record "inlined, no standalone address" instead of forcing a match |
| Function split into hot/cold parts by the optimiser | Expect two destination fragments; map the entry fragment and note the split |
| PDB was for a different build than claimed | Verify symbol identity first (GUID/age, timestamp); wrong symbols are worse than none (Microsoft Learn, Verifying Symbols) |
| Name inferred from an unreliable match | Keep it out of the database until independently confirmed |

### Call-graph comparison

| Comparison | What it reveals |
|---|---|
| Call-graph MD index difference (BinDiff) | Global structural drift of the program |
| In-degree change for a function | New callers appeared — new reachability, possibly new attack surface |
| Out-degree change | Function now calls more helpers — decomposition, new checks, or new functionality |
| New edge from an input-facing function to a changed function | The change is reachable from input; raises triage priority |
| Edge removed | A path was retired or rerouted; check the replacement path |
| New strongly connected component | New recursion or a new mutual-call cycle |
| Function became a leaf | Its work was inlined, moved, or deleted |
| Leaf became internal | Previously standalone logic now orchestrates helpers |

### Flow-graph comparison inside one function

| Change shape | Typical meaning |
|---|---|
| One basic block added on one path, containing a comparison and an early return | Added validation — the classic security-fix shape |
| Block count same, instruction count changed | Statement-level edit without new branching |
| New loop | New iteration over a collection; check its bound |
| Loop bound expression changed | Off-by-one fix or a behaviour change |
| Edge removed between two blocks | A path was eliminated (check removed, case deleted, or short-circuit changed) |
| Switch gained or lost a case | Protocol or state-machine change |
| New call inside a block, graph otherwise same | Helper extracted or a new check delegated |
| Exception-handling edges changed | Error-path rework; check for swallowed errors |

### Triaging a large diff to the security-relevant changes

Rank in this order; stop when the question is answered, and record why each candidate was kept or dropped.

| Rank signal | Why it matters |
|---|---|
| Changed function is reachable from untrusted input (exports, parsers, IOCTL handlers, network handlers) | Reachability decides exploitability more than the change itself |
| Change adds a bounds, length, index, or integer check | Directly indicates the previous code lacked it |
| Change adds locking, reference counting, or lifetime handling | Indicates a race or use-after-free class fix |
| Change adds an access check or object-type validation | Indicates missing authorisation or type confusion fix |
| Change touches parsing of a complex format | Parser deltas concentrate memory-safety risk |
| Function's imports changed to include a safer API variant | Intent to harden that path |
| Change is in a function with a history of CVEs in this component | Vendors fix sibling bugs in clusters |
| Change is large but purely structural (renames, reordering) | Deprioritise after confirming no semantic delta in decompilation |
| Change is in initialisation or version-reporting code | Usually noise for security triage |
| Added function with no old counterpart in a sensitive component | New feature code; review as new surface, not as a fix |

### Cross-checks that catch wrong matches

| Check | Procedure |
|---|---|
| String cross-check | Destination candidate references the same distinctive strings as the source |
| Import cross-check | Imported API sets agree, or differences are explained by the delta |
| Callee cross-check | Matched callees in the destination correspond to the source's callees |
| Caller cross-check | Callers correspond; a helper used by networking code should not land in the UI tree |
| Constant cross-check | Distinctive constants appear in both |
| Size plausibility | Destination size within a plausible edit distance of the source size |
| Prototype plausibility | Argument counts and calling conventions agree in decompilation |
| Negative check | The candidate is not a better match for a different source function |

### Compiler and build noise: recognising it

| Noise source | Signature in the diff | Handling |
|---|---|---|
| Compiler version change | Pervasive low-grade changes everywhere | Diff adjacent builds; if impossible, rely on exact and name anchors first |
| Optimisation level change | Inlining differences, vanished helpers | Expect unmatched helpers; map by body-in-caller evidence |
| Link-time code generation change | Whole-program inlining and cloning | Treat clones (identical bodies, multiple addresses) explicitly |
| Profile-guided optimisation change | Hot/cold splitting changes | Map entry fragments; note splits |
| Security flags added (for example stack cookies, CFG instrumentation on Windows) | New prologue/epilogue patterns in many functions | Normalise: most tools' cleaned comparisons already strip some of this; verify on a sample |
| Address sanitizer or instrumentation build mixed in | Calls to instrumentation runtime everywhere | Do not diff instrumented against non-instrumented builds |
| Different build configuration (debug/release) | Assert strings, extra checks, different inlining | Not a valid pair for migration |

### Special cases

| Case | Approach |
|---|---|
| Stripped binary versus symbolised binary | Name anchors unavailable on one side; lean on exact hashes, SPP, MD index, strings |
| .NET or managed assemblies | Prefer IL-level comparison and metadata tokens; native structural diffing is the wrong layer (documented tool scope: BinDiff/Diaphora/Ghidra VT target native code) |
| Packed binary | Unpack first; diffing the packed form compares packer stubs |
| Firmware with many executables | Diff per executable; identify which executables changed by file hash before deep diffing any of them |
| Shared library version bump consumed by many programs | Diff the library once; reuse the map across hosts |
| Function-identical clones (ICF — identical code folding by the linker) | Multiple addresses share one body; record the clone set rather than a single match |
| Thunks and import stubs | Exclude from statistics; match the real target function |
| Tail-call optimised functions | Flow graph lacks a normal return edge; expect MD index differences against a non-tail-call build |

### Function similarity metrics compared

Different tools score similarity differently; never compare a number from one tool against a threshold learned on another.

| Metric | Used by | What it captures | Blind spot |
|---|---|---|---|
| Flow-graph MD index difference | BinDiff | Structural shape of the function's graph, top-down and bottom-up | Two different small functions can share a shape |
| Call-graph MD index | BinDiff | Position and neighbourhood in the call graph | Library-heavy neighbourhoods look alike |
| Small-primes product of mnemonics | BinDiff (prime signature), Diaphora | Multiset of instruction types, order-tolerant | Loses operand and ordering information by design |
| SPP over decompiled AST | Diaphora | Shape of the high-level statement tree | Depends on decompiler success |
| Fuzzy hash of pseudo-code (DeepToad/kfuzzy family) | Diaphora | Approximate textual similarity of decompilation | Sensitive to decompiler version changes |
| Bytes hash (MD5 of function bytes in Diaphora; hash matching in BinDiff) | Both | Exact identity | Any single-byte change breaks it — that is its purpose |
| Cleaned assembly equality | Diaphora | Identity after normalising addresses and operands | Normalisation choices decide what counts as change |
| SequenceMatcher-style ratio over pseudo-code or assembly | Diaphora ratio computation | Ordered textual similarity | Reordering penalised even when semantics are unchanged |
| Correlator similarity and confidence pair | Ghidra Version Tracking | Per-algorithm score plus a confidence in the association | Scores are per-correlator, not global |
| BSim similarity (Ghidra feature hashing) | Ghidra BSim | Vector-space similarity of function features, designed for large corpora | Needs a BSim database; scores are corpus-relative |

### Data and string diffing (the neglected half)

| Artefact | Comparison method | Signal |
|---|---|---|
| String table | Set difference of referenced and unreferenced strings | New error messages and format strings point at new code paths |
| Import table | Set difference of imported functions per module | New capability or a new safer API variant |
| Export table | Set difference | New or removed public surface |
| Constants and tables | Data correlators (exact, duplicate, similar) in Ghidra; manual comparison elsewhere | Changed lookup tables, crypto constants, state tables |
| Resources (icons, manifests, embedded files) | File-level hash comparison per resource | Version and configuration changes that code diffing misses |
| Debug directory / PDB path | Read from the PE debug directory | Build provenance; also reveals whether symbols should exist |
| Rich header and linker metadata (PE) | Header comparison | Toolchain change detection before trusting a diff |
| ELF build ID and section layout | Header and section comparison | Toolchain and configuration drift detection |
| Initialised global data | Data matching plus referencing-function comparison | Changed defaults, new feature flags, changed limits |

### Working a version series (more than two builds)

| Practice | Detail |
|---|---|
| Diff consecutive pairs, not first-to-last | Each step stays small; the step where a behaviour changed is identifiable |
| Chain the mapping tables | A function's identity across five versions is the composition of four pair maps; keep every link's score |
| Watch for a function that vanishes for one version and returns | Optimiser variance, not necessarily a feature removal |
| Keep a per-component change ledger | Repeatedly changed components are the fragile ones; prioritise them in review |
| Re-baseline after a toolchain upgrade | Scores before and after the upgrade are not comparable; say so in reports |

### Worked triage pattern (generic, no target-specific data)

| Step | Observation sought |
|---|---|
| 1. Global statistics | Overall similarity high (a normal update) or low (toolchain change suspected) |
| 2. Filter matched pairs to similarity below 1.0 | The changed set |
| 3. Remove pairs whose decompilation is textually identical after normalisation | Address-only noise |
| 4. Intersect the changed set with functions reachable from exports and input handlers | The reviewable shortlist |
| 5. Classify each shortlist delta by flow-graph change shape (table above) | Fix-shaped versus feature-shaped |
| 6. Read the top candidates in decompilation on both sides | Semantic confirmation |
| 7. Record kept and dropped candidates with reasons | Audit trail |

### Synthesis: combining matchers into chains no single tool runs by default

These combinations are assembled from the documented primitives above; each step is a real tool feature, the chain is the analyst's design.

| Chain | Steps | Why the combination is stronger than any single step |
|---|---|---|
| Anchor-and-expand by hand | Export-name anchors, then string-set confirmation, then callee-set confirmation, then manual match for the residue | Mirrors BinDiff's fixed-point expansion and Ghidra's implied correlator, but with analyst gates between expansions, so one wrong anchor cannot cascade |
| Hash-then-shape-then-text | Exact hash pass (BinDiff/Diaphora), structural pass for the residue (MD index/SPP), pseudo-code ratio only for the still-unmatched | Each stage is cheaper and stricter than the next; the expensive decompiler comparison runs on the smallest set |
| Cross-tool corroboration | Run BinDiff and Diaphora (or ghidriff VersionTrackingDiff) independently; accept automatically only pairs both tools agree on; queue disagreements | Two independent heuristic families rarely make the same wrong match; disagreement is a precise review queue |
| Data-first for stripped pairs | Match data and strings first (Ghidra data correlators), then use referencing functions as anchors for code matching | On stripped binaries, data often survives better than code shape |
| Series chaining with drift alarms | Consecutive-pair diffs plus per-function score history; flag any function whose similarity drops in a step where its component was not announced to change | Turns a one-off diff into a change-detection system over a product's life |

### Provenance labels for ported symbols

| Label | Meaning |
|---|---|
| Vendor symbol | Came from a verified matching PDB/DWARF for that exact build |
| Exact port | Transferred on an exact (hash/bytes/instructions) match |
| Structural port | Transferred on a structural match at or above the project's acceptance threshold, spot-verified |
| Inferred | Identified by call-path and content reasoning (missing-PDB inference); needs the confirmation note |
| Analyst guess | A working hypothesis only; must never be exported as fact |

### Per-format notes

| Format | Diffing-relevant facts |
|---|---|
| PE (Windows) | Debug directory carries the PDB path and GUID/age used for symbol verification; exports are named and stable anchors; import thunks should be excluded from statistics; Rich header helps detect toolchain changes |
| ELF (Linux) | Symbol table may be present, stripped, or split into separate debug files (the distribution `.debug` / debuginfo model); build ID identifies the exact build; dynamic symbols survive stripping and anchor the dynamic surface |
| Mach-O (macOS) | Symbol table (`LC_SYMTAB`) often present in development builds, stripped in release; Objective-C and Swift metadata sections name classes and methods and act as anchors independent of function symbols |
| Raw firmware blob | No headers to anchor on; the analyst must first identify code regions and entry points, so function-discovery quality dominates diff quality |
| .NET assembly | Metadata tokens and IL are the stable layer; native diffing tools apply only to ReadyToRun or NGen images, and even then IL comparison is primary |
| Java/Android DEX | Method references and class hierarchy are the anchors; native libraries inside the package are diffed as ELF separately |
| Driver (.sys) versus user-mode binary | Same PE mechanics; the difference is triage context — IOCTL dispatchers and callback registration are the reachability anchors for drivers |

### Acceptance thresholds by use case

| Use case | Auto-accept | Review | Reject by default |
|---|---|---|---|
| Symbol migration for own product | Exact matches and name matches | Structural matches in the mid band | Anything from unreliable classes |
| Patch triage shortlist | Nothing is auto-accepted as "the fix" | Every changed function on a reachable path | Unchanged (1.0) pairs, unless the question is about data |
| Malware variant comparison | Exact matches for lineage statistics | Partial matches for capability claims | Capability claims from unreliable matches |
| Missing-PDB inference for a named target function | Nothing | Every candidate, confirmed by call path plus content | Candidates confirmed by body shape alone |
| Regression hunt | Exact and best classes for scoping | Changed pairs on the crashing path | Conclusions drawn from global similarity alone |

### What each result artefact can and cannot prove

| Artefact | Proves | Does not prove |
|---|---|---|
| Similarity 1.0 match | The metrics considered found no difference | The functions are semantically identical in every respect (data and constants outside the metric may differ) |
| Unmatched status | The tool found no acceptable partner | The function is new or deleted |
| A ported name with a high score | A strong hypothesis with recorded evidence | Vendor intent or the function's original source name |
| Global binary similarity | Overall drift between the pair | Anything about a specific function |
| A basic-block delta inside a matched pair | Those blocks differ under the block matcher | The reason for the difference (fix, feature, or compiler) |

### Preparing the destination database after porting

| Step | Detail |
|---|---|
| Re-run analysis after bulk renames | Some disassemblers refine function boundaries and references once names and prototypes land |
| Re-diff after porting (closure check) | Name-based matchers should now confirm the ported set; new conflicts surface immediately |
| Freeze a snapshot of the ported database | Later hand analysis must not silently overwrite the diff evidence |
| Export the final mapping table out of the database | The table, not the database, is the portable deliverable |

### Diagnosing a bad diff

| Symptom | Likely cause | Diagnostic move |
|---|---|---|
| Almost nothing matches | Wrong pair, different architecture or configuration, or one side packed | Verify hashes, headers, and a manual anchor pair before re-running |
| Almost everything matches at 1.0, including functions known to have changed | The same file was exported twice, or exports were swapped | Re-hash the exports; check embedded executable names in BinExport metadata |
| Match rate collapses only in one component | That component was rebuilt with different flags or is a different language runtime | Inspect its headers and a sample function by hand |
| Many matches at mid similarity with low confidence | Toolchain change or heavy optimisation difference | Fall back to name, string, and exact anchors; report reduced confidence honestly |
| One source function matches two destination functions in different runs | Clone set or split function | Inspect both candidates' callers; record the clone/split explicitly |
| Ported names contradict string evidence | A wrong anchor cascaded through expansion passes | Roll back to the last verified pass; re-run expansion with the bad anchor excluded |
| Statistics differ between two runs of the same pair | Tool version or settings changed, or analysis was incomplete in one run | Pin versions and settings; re-export from completed analyses |
| Decompiler-based heuristics fail wholesale | Decompiler unavailable, timed out, or failed on this architecture | Use graph and hash heuristics; note the missing heuristic family in the report |

### Questions a finished diff should answer

| Question | Where the answer lives in the deliverable |
|---|---|
| How much of the old analysis survived? | Coverage by class and component |
| What exactly changed? | Changed-pair shortlist with basic-block deltas |
| What is genuinely new? | Unmatched-in-new list after inlined/split/clone explanations are removed |
| What disappeared? | Unmatched-in-old list with caller evidence |
| Which ported names can be trusted as if they were symbols? | Provenance labels: vendor symbol and exact port versus inferred |
| What remains manual work? | Unresolved list with per-item reasons |
| Can this diff be reproduced? | Archived exports, tool versions, settings, and the decision trail |

### Reading one changed function end to end

| Step | Action | What you are deciding |
|---|---|---|
| 1 | Compare prototypes first | Did the contract with callers change? |
| 2 | Compare the callee sets | Was work delegated, removed, or added? |
| 3 | Compare referenced strings and constants | Did messages, limits, or tables change? |
| 4 | Walk the flow-graph delta block by block | Which path is new, removed, or rewired? |
| 5 | Read the decompilation of both versions side by side | What is the semantic change, stated in one sentence? |
| 6 | Check every caller for changed assumptions | Does the change ripple (new error code, new ownership rule)? |
| 7 | Check error and cleanup paths specifically | Fixes frequently live on paths that testing rarely reaches |
| 8 | Classify the change: fix-shaped, feature-shaped, refactor-shaped, or build noise | The classification drives triage and reporting |
| 9 | Write the one-sentence semantic summary into the mapping table notes | Later readers must not need to redo this reading |
| 10 | If the sentence cannot be written, escalate the pair for deeper single-function analysis | An unreadable delta is a finding in itself |

### Change shapes in decompilation

| Decompiled shape change | Reading |
|---|---|
| New early-return guard at function top | Input validation added at the boundary |
| Guard moved earlier, body unchanged | Validation-order fix (check now happens before use) |
| New temporary variable capturing a field, body uses the temporary | Single-capture fix for a double-read pattern |
| Allocation size expression gains an overflow check or a wider type | Integer-overflow hardening on a size computation |
| Copy length becomes a minimum of two values | Truncation to the destination capacity added |
| Free moved, nulled after free, or guarded by a flag | Lifetime management rework |
| Lock acquired around a previously unlocked region | Synchronisation added |
| Error code returned where a default value was used before | Failure is now propagated instead of swallowed |
| Call replaced by a safer variant of the same API | Targeted hardening of that call site |
| Loop condition gains a second conjunct | Bound tightened |
| Switch default case now returns an error | Previously silent fall-through closed |
| Memset or zeroing added after allocation | Uninitialised-data exposure closed |

### Effort allocation on a typical migration

| Work item | Share of effort | Why |
|---|---|---|
| Pair selection and preparation | Small | Decides everything downstream; a wrong pair wastes the rest |
| Automated passes | Smallest | Machine time, not analyst time |
| Verifying partial matches in security-relevant components | Largest | This is where correctness is actually decided |
| Structure and type migration | Large | Errors here corrupt all later reading of the code |
| Unresolved-function investigation | Medium | Each item is small; the list is long |
| Reporting and provenance | Medium | The deliverable is the audit trail, not the database |

### Minimum viable diff (when time is short)

| Step | Shortcut that stays honest |
|---|---|
| Pair | Adjacent builds only; state that wider pairs were not attempted |
| Passes | Exact plus name anchors plus one structural pass |
| Porting | Exact and best classes only; label everything else unported |
| Triage | Reachable changed functions only, with the reachability method stated |
| Report | Coverage and unresolved lists are still mandatory; brevity is not a reason to omit them |

### Handoff criteria to patch analysis

| Condition | Handoff content |
|---|---|
| A changed function is classified fix-shaped | The pair, both decompilations, the change-shape classification, and reachability evidence |
| Several changed functions cluster in one component | The cluster list, with a note that a single update may carry several independent fixes |
| The delta cannot be classified from the diff alone | The pair plus the specific question dynamic analysis must answer |
| Data-only change in a sensitive table | The data delta and the functions that consume the table |

## Tooling

> [!TIP]
> Use REA for binary analysis where relevant, a terminal for hashing, scripting, and batch work, and the differ that fits the disassembler already in use. Behaviour below is the documented behaviour of each tool.

| Tool | Role | Documented behaviour and limits |
|---|---|---|
| BinDiff (Google, open source since version 8, Apache-2.0) | Primary structural differ | Consumes BinExport files from IDA Pro, Ghidra, or Binary Ninja; matches functions, then basic blocks, then instructions (LCS); reports similarity and confidence as defined in its manual |
| BinExport (Google) | Exporter | Produces the BinExport2 protocol-buffer representation: deduplicated instructions, basic blocks, flow graphs, and call graph; the format explicitly deduplicates shared blocks/instructions to resist adversarial blow-up |
| Diaphora (Joxean Koret, open source) | IDA-based differ with decompiler heuristics | Exports SQLite databases per binary; runs dozens of heuristics in a fixed order; separates best, partial, and unreliable matches; can port symbols between databases; includes pseudo-code and microcode comparisons when Hex-Rays is present |
| Ghidra Version Tracking (NSA Ghidra) | Integrated matching and markup transfer | Session-based; correlators produce scored associations; accepted matches apply markup (names, types, comments) to the destination; precondition checks warn when analysis quality is too low for good results |
| ghidriff (clearbluejar, open source) | Headless, scriptable diffing on Ghidra | Command line: two binaries in, JSON plus Markdown (optional side-by-side HTML) out; engines SimpleDiff, StructuralGraphDiff, VersionTrackingDiff; suited to batch triage |
| QBinDiff (Quarkslab, experimental) | Research differ | Formulates matching as a network-alignment / quadratic assignment problem; treat as experimental, corroborate its matches with a mainstream differ |
| radiff2 (radare2) | Lightweight CLI diffing | Modes include byte diffing, code diffing (`-C` graphdiff over analysed projects), and graph diff of a named function (`-g sym`); `-A` analyses before diffing, which improves matching on stripped binaries; JSON output with `-j` |
| DarunGrim | Patch-focused differ (historical) | Early patch-analysis differ; largely superseded by BinDiff/Diaphora/ghidriff workflows — do not present it as the current default |
| turbodiff | Lightweight IDA diffing plugin (historical) | Small-scale function comparison; superseded for large work by Diaphora/BinDiff |
| WinDbg plus Microsoft symbol server | Symbol verification on Windows | `.sympath` / `.symfix` configure the path; `lm` lists modules with symbol status; noisy symbol loading (`!sym noisy`) diagnoses mismatches (Microsoft Learn) |
| sha256sum / Get-FileHash | Identity of artefacts | Hash every binary and export before and after the work |

### Tool selection

| Constraint | Choice |
|---|---|
| IDA Pro with Hex-Rays already in use | Diaphora for pseudo-code heuristics; BinDiff for graph statistics |
| No IDA licence | Ghidra Version Tracking interactively, or ghidriff headless, or BinDiff via the Ghidra BinExport plugin |
| Hundreds of binary pairs (monthly update sweep) | ghidriff or BinDiff in batch; interactive tools only for the shortlist |
| One function must be compared quickly in a terminal | `radiff2 -g <symbol>` or a saved-project code diff `radiff2 -C` |
| Managed or bytecode target | None of the above as primary; use IL/metadata comparison |
| Results must be archived as text for review | ghidriff Markdown/JSON, or Diaphora/BinDiff exports plus a written mapping table |

### Batch discipline

| Practice | Reason |
|---|---|
| Pin tool versions in the report | Heuristic sets change between versions; results are version-relative |
| Export once, diff many times from the exports | Re-analysis is the slow step; exports are reusable evidence |
| Keep exact-pass statistics per pair in a table | Trends across a version series expose toolchain changes |
| Automate only the exact and best classes | Partial and unreliable classes are where analyst judgement is the product |
| Fail loudly on architecture or bitness mismatch | ghidriff documents a force option for mismatched inputs; forcing a diff does not make it meaningful |

## Evidence & reporting

Structure every deliverable as Evidence -> Finding -> Path.

### Evidence

| Item | Contents |
|---|---|
| Artefact inventory | Both binaries: name, version, build, architecture, SHA-256, source, symbol status |
| Tool record | Differ name and version, disassembler and version, export format, settings that affect matching (heuristics enabled, correlators run, order) |
| Raw outputs | Diff database or JSON/Markdown output, statistics screenshots or logs, mapping table with per-pair similarity and confidence |
| Verification notes | Which spot checks were run (strings, callees, call chains) and their outcomes |

### Finding

| Field | Contents |
|---|---|
| Summary | What the diff establishes, in one paragraph |
| Coverage | Functions total per side; matched identical; matched changed; unmatched per side; named coverage after migration |
| Changed-function shortlist | For triage: each candidate with reachability and the change shape observed |
| Inferences | Every ported name that is an inference, with its matcher and score |
| Unresolved | Functions that could not be matched, with the reason (inlined, split, clone, genuinely new) |

### Path

| Step | Contents |
|---|---|
| Reproduction | Exact sequence: hashes, exports, differ invocation, passes in order |
| Decision trail | Which match classes were accepted automatically, which were reviewed, which were rejected and why |
| Handoff | Where the annotated database, mapping table, and raw outputs live |

### Mapping table format (one row per ported function)

| Source address | Source name | Destination address | Matcher / heuristic / correlator | Similarity | Confidence or ratio | Reviewer decision |
|---|---|---|---|---|---|---|
| (address) | (name) | (address) | (named matcher) | (value) | (value) | Accepted / verified / rejected |

## Defence notes

| Defensive use | How diffing supports it |
|---|---|
| Verifying a vendor fix actually shipped | Diff the claimed fixed build against the vulnerable build; the expected check must be present in the expected function |
| Detecting a silently unpatched branch or backport | Diff the branch build against the known fixed build for the target function only |
| Regression detection in own products | Diff every release pair in CI with a headless differ; alert on unexpected changes in security-sensitive components |
| Supply-chain artefact verification | Diff a distributed binary against a locally built binary from the claimed source; investigate unmatched code |
| Malware variant tracking | Matched-ratio trends and unmatched-function review show capability evolution without re-analysing shared code |
| Reducing false confidence | A name ported by a weak matcher, treated as fact, corrupts later analysis; provenance discipline in this skill is a defensive control |
| Safer defaults for own builds | Shipping symbol packages to legitimate customers and keeping build provenance records makes authorised diffing accurate and unauthorised inference less necessary to rely on |

## Common mistakes

| Mistake | Consequence | Correction |
|---|---|---|
| Diffing binaries from different toolchains or configurations | Noise drowns the real delta | Pair adjacent builds from the same build system |
| Diffing before auto-analysis finished | Phantom added/deleted functions | Complete analysis on both sides first |
| Reading similarity without confidence | Weak matches look strong | Always read the pair of values (BinDiff Manual) |
| Bulk-accepting partial or unreliable matches | Wrong names propagate and self-confirm in later passes | Keep Diaphora's classes separate; review before accepting |
| Porting a structure type whose size changed, without offset checks | Every later field access is misread | Rebuild layout from accesses first |
| Assuming an unmatched function is new code | It may be inlined, split, cloned, or a failed match | Work the unresolved list explicitly |
| Assuming a matched function is unchanged at 0.99 similarity | The 0.01 is exactly where patches live | Review the basic-block delta |
| Hand-naming destination functions before diffing | Guesses bias matcher statistics and anchor sets | Diff the clean database first |
| Using a PDB that does not match the binary | Systematically wrong names with high apparent authority | Verify symbol identity (Microsoft Learn: GUID/age and timestamp must match) |
| Treating RVA or offset equality as identity | Layout shifts silently mis-map functions | Require a hash or structural corroboration |
| Ignoring library and thunk functions in statistics | Coverage numbers mislead stakeholders | Report library/thunk handling explicitly |
| Reporting coverage as a single percentage | Hides that the unnamed residue is the security-critical part | Report coverage by component and by match class |
| Copying a mapping table from a neighbouring version pair | Offsets and matches are pair-specific | Recompute per pair; reuse only as candidate hints |

## Worked walkthrough

A complete patch-diff pass on two tester-built binaries: frame the
question, prepare both sides, run the exact pass, then read the one
changed function until the vendor's fix is legible. The binaries are
built locally from the source shown, so the loop runs anywhere with
gcc, binutils, and bash; on a real patch, BinDiff/Diaphora/Ghidra
Version Tracking replace the `objdump` diff at the structural step,
and everything before and after it is unchanged.

**Question.** Version 2 claims to fix a buffer overflow in
`copy_name`. Did the fix land in the shipped binary, and is it the
fix the advisory describes?

Save as `diff_lab.sh` and run `bash diff_lab.sh`:

```bash
#!/bin/sh
set -eu
d=$(mktemp -d); cd "$d"
cat > v1.c <<'EOF'
#include <string.h>
int copy_name(char *dst, const char *src) { strcpy(dst, src); return 0; }
int main(void) { char b[16]; return copy_name(b, "lab"); }
EOF
cat > v2.c <<'EOF'
#include <string.h>
int copy_name(char *dst, const char *src) {
    if (strlen(src) >= 16) return -1;   /* vendor-added bounds check */
    strcpy(dst, src); return 0;
}
int main(void) { char b[16]; return copy_name(b, "lab"); }
EOF
gcc -O2 -o prog-v1 v1.c; gcc -O2 -o prog-v2 v2.c
sha256sum prog-v1 prog-v2
echo "--- imports only in v2:"
comm -13 <(nm -D prog-v1 | awk '{print $NF}' | sort -u) \
         <(nm -D prog-v2 | awk '{print $NF}' | sort -u) || true
echo "--- disassembly diff of copy_name:"
diff <(objdump -d prog-v1 | sed -n '/<copy_name>:/,/^$/p') \
     <(objdump -d prog-v2 | sed -n '/<copy_name>:/,/^$/p') || true
./prog-v1; echo "v1 exit=$?"; ./prog-v2; echo "v2 exit=$?"
```

What to read in the output, in order:

| Signal | Reading |
|---|---|
| Different SHA-256 hashes | The builds differ; nothing yet about where |
| `strlen@GLIBC_2.2.5` import only in v2 | New code in v2 measures a string -- consistent with a length check, and a strong anchor for the changed function |
| v1 `copy_name` is a bare `strcpy` call | The vulnerable shape: no length logic at all |
| v2 adds `call strlen`, `cmp $0xf,%rax`, conditional jump to a `mov $0xffffffff,%eax` return | The fix, legible: inputs of length 16+ are rejected with -1 before the copy |
| Both binaries exit 0 on the benign input | Behaviour preserved for legitimate callers; the patch is not a stub or a removal |

> [!NOTE]
> The compiler inlined and unrolled the copy in v2, so the diff is
> long. That is build noise around one semantic change. The
> analyst's job is exactly this separation: the `strlen`/`cmp`/jump
> triple is the patch; the unrolled byte-copy loops are the
> optimiser re-expressing `strcpy`. Structural differs score this
> function as changed-but-similar, which is why similarity alone
> never answers the question -- reading the changed basic blocks
> does.

Verdict in Evidence -> Finding -> Path form: Evidence -- hashes,
the new import, and the disassembly diff above. Finding -- v2
contains a bounds check matching the advisory, rejecting length
>= 16, the destination size. Path -- frame, prepare, exact pass
(imports), structural pass (function diff), read the changed
blocks, confirm benign behaviour. Residual uncertainty to state:
whether every caller passes a 16-byte destination (the check is
only correct if they do), and whether other copies of the pattern
exist elsewhere in the binary -- both are one grep of the call
graph away, and the report says whether they were checked.

## Self-check

- [ ] Authorization gate recorded: target pair, scope, permission, sources, handling, stop condition.
- [ ] Both binaries hashed and inventoried before any analysis.
- [ ] Symbol files verified against their binaries, not assumed from filenames.
- [ ] Auto-analysis completed on both sides before exporting.
- [ ] Exact passes ran before structural passes, and structural passes before partial/unreliable heuristics.
- [ ] Similarity always read together with confidence or ratio class.
- [ ] Partial and unreliable matches reviewed individually; none bulk-accepted.
- [ ] Structure types re-verified field by field where any size or offset changed.
- [ ] Unmatched functions explained (added, deleted, inlined, split, cloned, or unresolved), not silently dropped.
- [ ] Ported names carry provenance: matcher, score, and reviewer decision.
- [ ] Coverage reported by component and class, with the unresolved residue named.
- [ ] Deliverable follows Evidence -> Finding -> Path and reproduces from archived exports.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- Dullien, T. and Rolles, R., "Graph-based comparison of Executable Objects" — foundational structural diffing paper (small-primes product, call-graph isomorphism); hosted in the google/bindiff repository papers.
- Google, BinDiff Manual (zynamics/Google) — similarity and confidence definitions and weights, matching algorithm catalogue, BinExport workflow. https://www.zynamics.com/bindiff/manual/index.html
- google/bindiff (GitHub, Apache-2.0) and google/binexport — differ and exporter source, BinExport2 format definition.
- Haq, I. and Caballero, J., "A Survey of Binary Code Similarity" (ACM Computing Surveys) — systematisation of 61 binary code similarity approaches, history of Dullien's graph approach and SPP.
- Diaphora (joxeankoret/diaphora, GitHub, AGPL-3.0) — documentation, manual (diaphora_help.pdf), and "Heuristics and their explanation" wiki: heuristic catalogue, order, and best/partial/unreliable classes.
- NSA Ghidra Version Tracking documentation — correlator catalogue (exact, duplicate, similar, symbol, reference, implied, manual), recommended correlator order, markup application, precondition checks (Ghidra help, VT_Correlators and Version Tracking workflow).
- ghidriff (clearbluejar/ghidriff, GitHub, GPL-3.0) and its PyPI/documentation pages — engines (SimpleDiff, StructuralGraphDiff, VersionTrackingDiff), JSON/Markdown/HTML outputs, command-line options.
- Quarkslab, QBinDiff and the Quarkslab diffing portal (bindiff module documentation) — experimental network-alignment approach and BinDiff result handling.
- radare2 / radiff2 manual page — `-C` code diffing, `-g` graph diffing, `-A` analysis, `-j` JSON output.
- Microsoft Learn, "Verifying Symbols", "Symbol Path", and "Using a Symbol Server" (Windows drivers / debugger documentation) — PDB identity matching, `srv*` symbol path syntax, public symbol server, `lm` and noisy loading diagnostics.
- KernelSight (splintersfury/KernelSight, GitHub) patch-diffing notes — practitioner workflow for Windows binaries, WinBIndex acquisition, and tool selection per task (used as a practitioner index, cross-checked against tool documentation above).
- backbay-labs/reverend, "Binary Diffing, Function Matching, and Deobfuscation" research survey — tool status and integration survey, cross-checked against the primary tool repositories.
- MITRE CWE (cwe.mitre.org) — weakness vocabulary used for triage labels elsewhere in patch work: CWE-125, CWE-190, CWE-416, CWE-787.

Verified locators for the entries above:

- Google BinDiff (source, Apache-2.0): https://github.com/google/bindiff
- Google BinExport (exporter for IDA Pro, Binary Ninja, Ghidra):
  https://github.com/google/binexport
- Diaphora (joxeankoret/diaphora): https://github.com/joxeankoret/diaphora
- ghidriff (clearbluejar/ghidriff): https://github.com/clearbluejar/ghidriff
- QBinDiff (Quarkslab): https://github.com/quarkslab/qbindiff
- radiff2, radare2 book: https://book.rada.re/tools/radiff2/binary_diffing.html
- Ghidra (NSA), including Version Tracking:
  https://github.com/NationalSecurityAgency/ghidra
- Microsoft Learn, symbol server and symbol path documentation:
  https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/symbol-path
- MITRE CWE: https://cwe.mitre.org/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

binary-diff - compare two builds and say what changed.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/binary_diff.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py binary-diff --help
```

Sinopsis: `usage: binary_diff [-h] [--out OUT] [--evidence EVIDENCE] old new`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py binary-diff <old> <new>
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py binary-diff --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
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
