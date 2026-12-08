---
name: go-rust-reverse
description: Reverse engineer stripped Go and Rust binaries by recovering runtime metadata, types, symbols, and idioms; use when a sample is a Go or Rust build rather than plain C.
---

# Go / Rust Reverse Engineering
Recover usable names, types, and behaviour from stripped Go and Rust binaries whose runtime metadata survives even when the symbol table does not.

## Overview

- Go and Rust binaries are not C binaries with different names.
- Both carry a large statically linked runtime into every build.
- Both embed metadata that a plain C sample never contains.
- That metadata is the main recovery surface in stripped samples.
- Treating them like C produces misleading decompilation and wasted hours.
- This skill covers identification, metadata recovery, and idiom-aware reading.
- It applies to ELF, PE, and Mach-O builds of either language.
- It covers command-line tools, services, agents, and malware samples.
- It does not replace general triage; it specialises the steps after triage.
- The goal is a defensible map of behaviour, not a perfect source rebuild.

| Property | Typical C binary | Go binary | Rust binary |
|---|---|---|---|
| Runtime size | Small, often dynamic | Large, usually static | Large, usually static |
| Symbol survival after strip | Low | High via pclntab | Medium via strings |
| String model | NUL-terminated char* | Pointer plus length | Pointer plus length, slices |
| Error model | Return codes, errno | Multiple return values | Result and Option enums |
| Concurrency primitive | Threads, locks | Goroutines, channels | Threads, async tasks |
| Dispatch model | Function pointers | Interface tables (itab) | Trait objects (vtable) |
| Panic behaviour | Rare, abort or signal | Runtime panic, stack trace | Panic message, unwind or abort |
| Build metadata | Sparse | Build ID, module data | Panic paths, crate strings |
| Decompiler fit | Good | Poor without recovery | Poor to moderate |
| First recovery step | Symbols, imports | pclntab and moduledata | Strings and demangling |

- Identification must precede deep analysis; the workflows diverge early.
- A wrong language call sends every later step down the wrong path.
- Record the evidence for the language call in the case notes.
- Version matters: recovery tooling is sensitive to compiler version.
- Record the toolchain version estimate alongside the language call.

## When to use

- Use when `file`, strings, or section names suggest Go or Rust.
- Use when a stripped binary is far larger than its visible logic warrants.
- Use when function names like `runtime.` or `core::` appear in strings.
- Use when panic messages reference `.go` or `.rs` source paths.
- Use when the decompiler shows slice, string, or interface artefacts.
- Use when a sample spawns lightweight threads at very high counts.
- Use for Go malware, loaders, agents, and command-and-control implants.
- Use for Rust stealers, loaders, ransomware components, and tools.
- Use for legitimate incident-response review of Go or Rust software.
- Use for CTF binaries written in Go or Rust.
- Use when comparing two builds of the same Go or Rust program.
- Use when porting signatures between Go or Rust samples.

| Trigger observation | Likely language | Confirm with |
|---|---|---|
| `runtime.pclntab` present | Go | pclntab magic and moduledata |
| `go.buildid` note or section | Go | Build ID decode, version string |
| `runtime.main` string present | Go | Function table recovery |
| Goroutine wording in strings | Go | Scheduler symbol remnants |
| `rust_begin_unwind` string | Rust | Panic handler artefacts |
| `core::panicking` path string | Rust | Demangled name recovery |
| `.rs` file paths in strings | Rust | Crate name extraction |
| `cargo` registry path fragments | Rust | Dependency identification |
| Mangled `_ZN` names with `17h` hash | Rust (legacy) | Demangler output |
| Mangled `_R` names | Rust (v0) | v0-aware demangler |
| Huge `.text` with tiny imports | Either | Runtime fingerprinting |
| No libc imports at all | Either, often Go | Syscall pattern review |

- Do not use for ordinary C or C++ samples with no runtime evidence.
- Do not use for .NET or JVM binaries; their metadata model differs.
- Do not use for Go or Rust source review; this is binary work.
- Do not use for packed samples until unpacking has been attempted.
- Escalate to unpacking first when entropy and loader stubs dominate.

## Authorization & scope

- The authorization gate applies before any active step is taken.
- Record the target, the scope, and the permission before analysis starts.
- Target means the exact file, hash, and source it was obtained from.
- Scope means static only, dynamic execution, network observation, or all.
- Permission means who authorised the work and on what basis.
- Authorized use only: own binaries, CTF targets, or binaries the owner
  is engaged to assess under a written engagement or equivalent record.
- No record means no active steps; static hashing for identification only.
- If the sample origin is unclear, stop and resolve provenance first.
- If the engagement excludes execution, do not run the sample at all.
- If the engagement excludes network contact, enforce isolation in writing.
- Dynamic work runs only in an isolated lab with no production reach.
- Never execute a suspect binary on a workstation used for other work.
- Never let a sample reach a live command-and-control endpoint unless
  the scope explicitly authorises that contact and records why.
- Record any scope change before acting on it, not after.
- Record third-party binaries bundled with the sample separately.
- A bundled updater or driver is a separate target with its own scope.
- Licence terms of recovered dependencies are noted, not assumed.
- Personal data found in strings or config is handled as evidence.
- Do not publish recovered source paths or usernames without review.
- Stop conditions: out-of-scope host contact, unexpected payload drop,
  or any behaviour beyond the recorded scope requires a pause.

| Gate item | Must record | Example form |
|---|---|---|
| Target identity | Path, size, SHA-256 | Hash plus acquisition note |
| Provenance | Who supplied it and why | Engagement or CTF reference |
| Scope | Static, dynamic, network | Explicit list, not implied |
| Permission | Authoriser and date | Named person or ticket |
| Environment | Lab host and isolation | Snapshot ID, network mode |
| Stop conditions | Events that pause work | Written list before running |
| Data handling | Retention and disposal | Case policy reference |

## Workflow

1. Phase 1 - Intake and hashing
   - Hash the file with SHA-256 and record size and timestamps.
   - Preserve a pristine copy; work only on a working copy.
   - Record provenance and the authorization gate items.
   - Note the container format: bare file, archive, installer, bundle.
2. Phase 2 - Format and architecture triage
   - Identify ELF, PE, or Mach-O, plus architecture and endianness.
   - Record section and segment layout before any tool modifies it.
   - Check for packing, compression, or self-extracting stubs.
   - Decide whether unpacking must precede language analysis.
3. Phase 3 - Language identification
   - Search strings for Go and Rust fingerprints from the table above.
   - Check section names, notes, and build identifiers.
   - Estimate the toolchain version from metadata and idioms.
   - Record the language call and the evidence supporting it.
4. Phase 4 - Metadata recovery
   - Go: parse pclntab, moduledata, build info, and type sections.
   - Rust: collect panic strings, source paths, and mangled names.
   - Run the ecosystem recovery tooling before manual reading.
   - Import recovered names into the disassembler database.
5. Phase 5 - Structural mapping
   - Separate runtime code from application code.
   - Identify the true entry point and the user `main` equivalent.
   - Map packages or crates to function clusters.
   - Mark generated code: wrappers, shims, and monomorphised copies.
6. Phase 6 - Type and data recovery
   - Recover struct layouts, interface tables, and enum shapes.
   - Annotate string, slice, map, and channel representations.
   - Rebuild key data structures used by the logic under review.
   - Validate layouts against constructor and accessor code.
7. Phase 7 - Behavioural analysis
   - Trace the functions that implement the behaviour in scope.
   - Follow configuration parsing, network, file, and crypto paths.
   - Note concurrency: goroutines, channels, threads, async tasks.
   - Record decision points, inputs, and observable outputs.
8. Phase 8 - Dynamic confirmation (only if scope allows)
   - Run in the isolated lab under a debugger or instrumentation.
   - Confirm static hypotheses about branches and data flow.
   - Observe syscalls, file access, and network attempts safely.
   - Capture traces as evidence, not as a substitute for reading code.
9. Phase 9 - Reporting and review
   - Assemble evidence, findings, and paths in the reporting format.
   - State confidence and unresolved questions explicitly.
   - Have a second analyst check at least the key findings.
   - Archive the database, recovered symbol file, and notes together.

| Phase | Primary output | Blocks next phase if missing |
|---|---|---|
| 1. Intake | Hash and provenance record | Yes |
| 2. Triage | Format and packing verdict | Yes |
| 3. Identification | Language and version call | Yes |
| 4. Metadata recovery | Recovered name set | No, but costly |
| 5. Mapping | Runtime vs application split | No |
| 6. Types | Annotated key structures | No |
| 7. Behaviour | Traced logic paths | No |
| 8. Dynamic | Confirmation traces | No |
| 9. Reporting | Evidence-linked findings | Final |

## Techniques

### Go identification and metadata

| Technique | Condition | What it yields | Edge case |
|---|---|---|---|
| Build ID decode | Note or section survives | Build hash, sometimes version | Cleared with `-buildid=` flag |
| `go version -m` style read | Module data present | Toolchain, module, dependencies | Fails on very old builds |
| pclntab magic search | Not packed or encrypted | Function table location | Magic changes across versions |
| moduledata parse | First moduledata reachable | Type and function ranges | Garbage-collected layout shifts |
| GoReSym-style recovery | pclntab intact | Names, types, file lines | Obfuscated builds rename packages |
| redress-style recovery | Standard build layout | Symbols and source paths | Non-standard link modes |
| Build settings scan | Build info embedded | Flags, VCS stamp, GOOS/GOARCH | Stripped with `-buildvcs=false` plus strip |
| Section name review | ELF or Mach-O target | `.gopclntab`, `.gosymtab` hints | PE builds name sections differently |
| Runtime string scan | Any unstripped strings | Scheduler and GC vocabulary | String obfuscation defeats it |
| Version fingerprinting | Known magic and layout | Go release range estimate | Forked or patched toolchains |

### Go pclntab and function recovery

| Element | Role | Analyst use |
|---|---|---|
| `functab` | Index of function entries | Enumerate all functions |
| `funcdata` | Per-function metadata | Argument and local sizing |
| `filetab` | Source file table | Recover build paths |
| `pctab` | PC to value tables | Line and inline mapping |
| `moduledata` | Root runtime structure | Anchor for all other tables |
| `types` section | Runtime type descriptors | Struct and interface recovery |
| `itab` tables | Interface to concrete mapping | Resolve interface dispatch |
| String header | Pointer plus length | Correct string extraction |
| Slice header | Pointer, length, capacity | Array and buffer recovery |

- Function names survive stripping because the runtime needs them.
- Panic traces, profiling, and reflection all depend on the tables.
- Recovery quality drops sharply when the tables are encrypted.
- Some protectors rebuild or relocate pclntab; look for copies.
- Inlined functions appear in tables but may have no standalone body.
- Generic functions (Go 1.18+) carry dictionary arguments; note them.
- Recovered line numbers reveal build paths and sometimes usernames.
- Treat recovered paths as evidence, and as a privacy consideration.
- Cross-check recovered names against call targets before trusting them.
- A name attached to the wrong address poisons all later analysis.

### Go runtime idioms in decompilation

| Idiom | Decompiled shape | Correct reading |
|---|---|---|
| String argument | Pointer and length pair | One string, not two values |
| Slice parameter | Pointer, length, capacity triple | One slice value |
| Map access | Runtime call into map helpers | Hash map operation |
| Channel send | Runtime call with channel pointer | Blocking or buffered send |
| Channel receive | Runtime call plus ok flag | Receive with closed check |
| Goroutine start | `newproc` style runtime call | Launches function as goroutine |
| Defer | Deferred call list manipulation | Runs at function return |
| Interface call | itab lookup then indirect call | Method on interface value |
| Type assertion | itab or type comparison | Checked cast, may panic |
| Multiple returns | Extra output slots | Value plus error pattern |
| Error check | Compare second return to nil | Standard error branch |
| Bounds check | Compare and panic call | Slice or array index guard |
| Nil check | Compare and panic call | Pointer dereference guard |
| GC barrier | Write barrier helper call | Pointer write, not logic |
| Stack growth | Prologue compares stack limit | `morestack` path, ignore |

- Stack-based calling in older Go differs from register ABI in Go 1.17+.
- Know which ABI the sample uses before setting argument registers.
- Growable stacks make stack frames look unusual to C-oriented tools.
- A goroutine dump in a panic often names the blocking operation.
- Channel direction and buffer size are visible at construction sites.
- Select statements compile to a runtime call with case tables.
- Closure captures appear as context pointers in function values.
- Embedded structs flatten in type tables; reconstruct the nesting.

### Go malware and tool patterns worth hunting

| Pattern | Where it shows | Analyst note |
|---|---|---|
| HTTP client setup | net/http package cluster | Endpoints often nearby in strings |
| TLS config | crypto/tls cluster | Pinning or skip-verify flags matter |
| Exec helpers | os/exec cluster | Command strings often adjacent |
| Persistence helpers | OS-specific package paths | Check build tags via GOOS value |
| Crypto routines | crypto/* standard paths | Standard library, usually not custom |
| Encoding helpers | encoding/json, encoding/gob | Config and protocol shapes |
| DNS resolution | net package resolver code | Custom resolvers stand out |
| Self-delete or move | os package file calls | Trace the path construction |
| Environment scan | os.Getenv call sites | Sandbox and VM checks cluster here |
| Time sleeps | time package calls | Evasion or beacon jitter |

### Rust identification and metadata

| Technique | Condition | What it yields | Edge case |
|---|---|---|---|
| Panic string scan | Panics not stripped of text | Source paths, messages | `panic=abort` still keeps messages |
| Source path extraction | Debug or default build | Crate and module layout | Release builds keep paths too |
| Mangled name demangle | Any symbol remnants | Full item paths | v0 scheme needs newer demangler |
| Crate name harvest | Strings or symbols | Dependency inventory | Renamed crates mislead |
| Version string scan | Compiler artefacts present | rustc version estimate | Distro builds differ |
| `.comment` review | ELF targets | Toolchain provenance | Often stripped |
| Panic handler locate | `rust_begin_unwind` present | Entry to panic machinery | Custom panic handlers exist |
| Allocator fingerprint | jemalloc or system allocator | Build configuration hint | Default changed across versions |
| Cargo path fragments | Registry paths in strings | Dependency versions | Vendored builds use local paths |
| Feature string scan | Library-specific strings | Enabled crate features | Indirect evidence only |

### Rust mangling and demangling

| Scheme | Name prefix | Hash component | Tooling note |
|---|---|---|---|
| Legacy | `_ZN` | Trailing `17h...E` hash | Widely supported |
| v0 | `_R` | Punycode and compressed paths | Needs current demangler |
| Windows legacy | MSVC-style decoration | Varies | Different demangler path |
| Raw export | Plain C name | None | `extern "C"` items only |

- Demangle everything before reading; raw mangled names hide structure.
- The demangled path is a map: crate, module, item, generic arguments.
- Generic arguments in names reveal concrete types at call sites.
- The trailing hash is a disambiguator, not meaningful behaviour.
- Identical names with different hashes are different instantiations.
- Keep both forms in the database: demangled label, mangled alias.
- Trait implementations appear as paths naming trait and type.
- Closure names encode their parent item; use them to cluster code.
- Async functions name their parent but compile to state machines.
- A demangler that fails silently may be too old for the v0 scheme.

### Rust idioms in decompilation

| Idiom | Decompiled shape | Correct reading |
|---|---|---|
| Result handling | Tag check plus payload union | Success or error branch |
| Option handling | Tag or null-pointer optimisation | Present or absent value |
| Iterator chain | Nested closure calls | Pipeline, read as one flow |
| Trait object call | Fat pointer plus vtable load | Dynamic dispatch |
| Generic function | Many near-identical bodies | Monomorphised copies |
| Drop call | Destructor invocation at scope end | RAII cleanup, not logic |
| Bounds check | Compare plus panic call | Index guard with location |
| Unwrap call | Check plus panic with message | Deliberate fail-fast point |
| Unsafe block | Raw pointer arithmetic | Manual memory handling |
| Reference counting | Atomic increment or decrement | `Arc` or `Rc` shared ownership |
| Mutex guard | Lock call plus guard drop | Scoped locking |
| Async poll | State tag switch in poll function | Future state machine |
| Formatting machinery | Large core::fmt call trees | Print or log statement |
| Slice pattern | Pointer plus length pair | Borrowed slice view |

- Monomorphisation bloats the binary; deduplicate by shape, not address.
- Start from strings and panic sites, then walk xrefs into logic.
- Panic locations give exact source file and line for that build.
- `core` and `std` code dominates size; learn its shapes and skip it.
- `alloc` collections code is recognisable and rarely the target logic.
- Trait dispatch through vtables resembles C++ but with Rust layouts.
- Enum layout optimisation hides tags; a null pointer may be the tag.
- Async state machines need state-tag mapping before they read clearly.
- Unsafe and FFI regions concentrate memory bugs; review them closely.
- Optimised release builds inline aggressively across crate boundaries.

### Differences from C binaries

| Aspect | C assumption | Go / Rust reality |
|---|---|---|
| Stripped means anonymous | Mostly true | Metadata often recovers names |
| Strings end at NUL | True | Length-prefixed; NUL scan truncates |
| One return value | True | Go returns tuples; Rust returns enums |
| Imports reveal behaviour | Often | Static runtimes hide library use |
| Entry point is user code | Near enough | Long runtime init precedes main |
| Heap structs are opaque | Often | Runtime type data describes them |
| Panic equals corruption | Rare event | Normal, informative control flow |
| Binary size reflects logic | Roughly | Runtime dominates; logic is a fraction |
| All functions are authored | Mostly | Most are runtime or generated |
| Debugger defaults work | Usually | Runtime threads confuse defaults |

## Tooling

| Tool class | Use | Notes |
|---|---|---|
| Terminal and shell | Hashing, strings, file triage | First pass on every sample |
| REA | Binary analysis and annotation | Import recovered names here |
| Disassembler / decompiler | Deep static analysis | Configure language idioms first |
| GoReSym-style recovery | Go metadata extraction | Match tool to Go version |
| redress-style recovery | Go symbol restoration | Alternative when primary fails |
| Go toolchain utilities | Build info and build ID reads | Works without full symbols |
| Rust demangler | Legacy and v0 name recovery | Keep a current version |
| Cargo artefact knowledge | Crate identification | Registry paths name versions |
| Debugger | Dynamic confirmation | Go and Rust aware settings help |
| Instrumentation framework | Runtime tracing | Watch runtime thread behaviour |
| String extraction tools | Bulk string harvest | Handle length-prefixed strings |
| Hex editor | Table and header repair | For damaged metadata regions |

- Tool versions matter more here than in C work; record them.
- A recovery tool built for older Go may misparse newer tables.
- Keep at least two Go recovery routes; they fail differently.
- Verify recovered output on a known self-built sample when unsure.
- Build small Go and Rust test programs to calibrate your tooling.
- Compile each test with several strip and flag combinations.
- Compare tool output against ground truth from those builds.
- That calibration set is the fastest way to trust a new tool version.
- Avoid uploading samples to online analysers outside the scope.
- Prefer local tooling; samples may contain sensitive indicators.

| Calibration build | Flags varied | What it validates |
|---|---|---|
| Go hello service | Default build | Baseline recovery |
| Go stripped service | Strip plus build ID cleared | pclntab-only recovery |
| Go obfuscated build | Renamed packages | Recovery limits |
| Rust release binary | Default release profile | Panic and path recovery |
| Rust stripped binary | Strip plus panic abort | Minimal metadata recovery |
| Rust async binary | Async runtime included | State machine recognition |

## Evidence & reporting

- Use the Evidence -> Finding -> Path structure for every conclusion.
- Evidence: the concrete artefact observed, with address or offset.
- Finding: what the evidence shows, stated without speculation.
- Path: how the finding was reached and how to reproduce it.
- Every recovered name claim cites the table or string it came from.
- Every behavioural claim cites the function and the path through it.
- Separate recovered metadata from analyst inference in the text.
- State the recovery tool and version behind each symbol claim.
- Note where metadata was absent and names are analyst-assigned.
- Include hashes so the report binds to exactly one sample.
- Include the language and toolchain evidence in every report.
- Screenshots support findings; they never replace addresses.
- Dynamic claims cite the trace or log line that proves them.
- Unresolved questions are listed, not buried in prose.

| Report element | Minimum content |
|---|---|
| Sample identity | Name, size, SHA-256, provenance |
| Authorization | Target, scope, permission record |
| Language verdict | Language, version estimate, evidence |
| Recovery summary | Tools used, names recovered, coverage |
| Key structures | Types and layouts with evidence |
| Behaviour findings | Evidence -> Finding -> Path entries |
| Network indicators | Endpoints with the code path cited |
| Confidence | Per-finding confidence and gaps |
| Limitations | What could not be recovered and why |

- Write findings so another analyst can verify from the hash alone.
- Avoid naming a family or attribution from code similarity alone.
- Distinguish "the code can" from "the code was observed to".
- Report negative results: checked patterns that were absent.
- Keep raw recovered symbol dumps as appendices, not findings.

## Defence notes

- Stripping is not a protection control; assume names are recoverable.
- Go defenders should expect pclntab recovery on any shipped binary.
- Reducing metadata helps marginally but breaks panic diagnostics.
- Obfuscation raises cost; it does not create confidentiality.
- Secrets must never be embedded in binaries of either language.
- Panic messages and paths leak internal layout; review them pre-release.
- Rust release profiles should strip debug data deliberately, not by habit.
- Audit build paths in artefacts; they leak usernames and CI layout.
- Dependency inventories are recoverable; keep dependencies patched.
- Pin and update the toolchain; old compilers leak more and risk more.
- For defenders, recovered symbols speed incident triage of own builds.
- Keep private symbol archives for builds you ship, under access control.
- Sign releases so tampered builds are distinguishable from genuine ones.
- Monitor for your binaries appearing with modified metadata tables.
- Treat any recovered credential in a sample as compromised.

| Defensive action | Language | Effect |
|---|---|---|
| Remove embedded secrets | Both | Removes the highest-value leak |
| Review panic output | Rust mainly | Cuts path and logic leakage |
| Review build info exposure | Go mainly | Cuts module and path leakage |
| Keep private symbols | Both | Speeds own incident response |
| Patch dependencies | Both | Recoverable inventory stays safe |
| Sign release artefacts | Both | Detects tampered redistributions |
| Test recovery on own build | Both | Measures real exposure |

## Common mistakes

| Mistake | Why it hurts | Correct approach |
|---|---|---|
| Reading Go strings as C strings | Truncates and merges values | Use pointer plus length model |
| Trusting the first demangler output | Old tools mangle v0 names | Verify scheme, use current tool |
| Analysing runtime as logic | Burns hours on library code | Split runtime from application first |
| Assuming strip removed all names | Misses the main recovery route | Always attempt metadata recovery |
| Ignoring Go version differences | Tables misparse silently | Fingerprint version before parsing |
| Treating every copy as new logic | Rust generics inflate counts | Deduplicate monomorphised bodies |
| Setting C calling conventions | Arguments land in wrong places | Match the language ABI and build |
| Running the sample to identify it | Unnecessary execution risk | Identify statically first |
| Skipping the authorization gate | Work may be out of scope | Record gate items before active steps |
| Reporting analyst names as recovered | Overstates evidence quality | Label assigned names as assigned |
| Following only `main` | Init and handlers hide logic | Map packages and crates fully |
| Ignoring panic sites | Loses free source references | Harvest panics early, xref them |

- Another frequent error: trusting recovered names without spot checks.
- Verify a sample of recovered names against call context.
- A systematic offset error makes every recovered name wrong.
- Also common: forgetting that both languages embed third-party code.
- Most functions in the binary are not the author's; say so in reports.

## Self-check

- [ ] Authorization gate recorded: target, scope, and permission.
- [ ] Pristine sample preserved and SHA-256 recorded.
- [ ] Language identified with cited evidence, not a guess.
- [ ] Toolchain version estimated and recorded.
- [ ] Packing considered before language analysis began.
- [ ] Go pclntab or Rust metadata recovery attempted.
- [ ] Recovery tool names and versions recorded.
- [ ] Recovered names spot-checked against call context.
- [ ] Runtime code separated from application code.
- [ ] True user entry point identified and named.
- [ ] String and slice models applied correctly in annotations.
- [ ] Key types and structures recovered or marked unrecovered.
- [ ] Interface or trait dispatch sites resolved where relevant.
- [ ] Panic sites harvested and cross-referenced.
- [ ] Behaviour findings use Evidence -> Finding -> Path.
- [ ] Analyst-assigned names labelled as assigned, not recovered.
- [ ] Dynamic work, if any, stayed inside the recorded scope.
- [ ] Negative results and limitations stated in the report.
- [ ] No secrets or personal data exposed beyond the scope.
- [ ] Database, symbol dump, and notes archived together.
