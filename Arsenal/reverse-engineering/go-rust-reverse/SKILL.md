---
name: go-rust-reverse
description: Reverse engineer stripped Go and Rust binaries by recovering runtime metadata, types, symbols, and idioms; use when a sample is a Go or Rust build rather than plain C.
---

# Go / Rust Reverse Engineering
Recover usable names, types, and behaviour from stripped Go and Rust binaries whose runtime metadata survives even when the symbol table does not.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

- Prerequisites: comfort reading stripped C binaries in a disassembler,
  working knowledge of calling conventions and virtual dispatch, basic
  familiarity with ELF, PE, and Mach-O layouts, and enough Go and Rust
  source literacy to recognise standard-library idioms when named.
- Core concepts to hold before starting: both languages embed a runtime
  and self-describing metadata by design, not by accident. Go keeps a
  program-counter line table (`pclntab`), a root `moduledata` structure,
  and runtime type descriptors (`rtype` family) so panics, tracing, the
  garbage collector, and reflection can work without a symbol table.
  Rust keeps no equivalent central table; its recovery surface is
  distributed across panic `Location` records, mangled item paths,
  registry path strings, and vtable data for trait objects.
- A second core concept: neither language uses NUL-terminated strings
  as its native model. Go `string` and Rust `&str` are both a pointer
  plus a length. Any workflow that assumes C strings will truncate,
  merge, or invent values in both languages.
- A third core concept: generic code is compiled per concrete type.
  Go does this with dictionaries and shape-based stencils since Go 1.18;
  Rust does it with full monomorphisation. Function counts therefore
  overstate authored logic in both languages, in different ways.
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

> [!CAUTION]
> **Authorization gate.** The authorization gate applies before any active step is taken.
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

```mermaid
flowchart TD
    A["1 · Intake and hashing"] --> B["2 · Format and architecture triage"] --> C["3 · Language identification"] --> D["4 · Metadata recovery"] --> E["5 · Structural mapping"] --> F["6 · Type and data recovery"] --> G["7 · Behavioural analysis"] --> H["8 · Dynamic confirmation (only if scope allows)"] --> I["9 · Reporting and review"]
```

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

### Worked walkthrough: stripped Go service, first hour

- Step 1: hash the sample, run format triage, confirm a large static
  binary with almost no imports. Record that as suspicion, not verdict.
- Step 2: search the raw bytes for the buildinfo magic (see the
  buildinfo table under Techniques). A hit gives the toolchain version
  string and, when present, the module path and dependency versions
  before any disassembler is opened.
- Step 3: search for a known `pclntab` magic for that version era.
  A hit at a plausible section boundary confirms Go and selects the
  parser layout; no hit after a version-correct search suggests
  packing, encryption, or deliberate magic tampering, in that order.
- Step 4: run GoReSym-class recovery with type and path output enabled.
  Import the JSON into the disassembler with the shipped rename script
  for that disassembler rather than hand-applying names.
- Step 5: filter the recovered set. Everything under `runtime.`,
  `internal/`, and the standard library packages is context; the
  module path found in Step 2 names the author's own packages.
- Step 6: spot-check five recovered names against their call sites.
  If all five sit one function early or late, suspect a systematic
  offset error and stop before drawing behavioural conclusions.
- Step 7: start behaviour work from the user `main` and from panic
  sites in author packages, not from the runtime entry point.
- Expected yield when the tables are intact: near-complete function
  naming, source file paths, and line tables for author code.
- Expected yield when only buildinfo survives: version, module path,
  and dependency inventory, with function naming left to patterns.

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

### Go pclntab structure and version differences (deep)

- Source anchor: Go runtime source, `internal/abi` symtab constants
  and `runtime/symtab.go` (`pcHeader`, `moduledata` validation).
- The table opens with a `pcHeader`: magic, two pad bytes, `minLC`
  (minimum instruction length / PC quantum), `ptrSize`, then counts
  and offsets to the sub-tables named in the earlier table.
- The runtime validates that header at startup; a binary whose magic
  was casually patched should not run, which is itself a finding.

| Go release era | pclntab magic | Layout notes for the analyst |
|---|---|---|
| 1.2 - 1.15 | `0xfffffffb` | Header inline in the table; legacy functab form |
| 1.16 - 1.17 | `0xfffffffa` | Separate `pcHeader` pointed to from moduledata |
| 1.18 - 1.19 | `0xfffffff0` | 32-bit offsets in functab; generics era begins |
| 1.20 - 1.24 | `0xfffffff1` | Current-era magic at time of writing; coverage fields added |

- Contradiction resolved: some secondary write-ups swap the 1.18 and
  1.20 magics (`0xfffffff0` / `0xfffffff1`). The runtime source and
  GoReSym's version handling agree: `0xfffffff0` is 1.18-1.19 and
  `0xfffffff1` is 1.20+. Trust the source order, not blog tables.
- A second common error claims `0xfffffffb` is universal. It is only
  the pre-1.16 value; a parser keyed to it alone misses modern builds.
- `minLC` is 1 on x86-64 and 4 on arm64 in normal builds; a mismatch
  between header `minLC` and the file's architecture is a tamper flag.
- Since Go 1.18 the functab uses 32-bit offsets from the text start
  rather than full pointers; pre-1.18 parsers misread modern tables.
- Go 1.20-era moduledata adds coverage counter fields; Go 1.21-era
  moduledata adds initialisation task tracking. Parsers must select
  the moduledata definition by version, not by best fit.
- Garble-class obfuscators may replace the magic with random bytes
  and patch the runtime check to match; the rest of the header often
  stays textbook, so validate `nfunc` and offsets when magic fails.

| pcHeader field | Meaning | Analyst check |
|---|---|---|
| magic | Format era selector | Match against the era table above |
| pad1, pad2 | Must be zero in valid builds | Non-zero suggests tampering |
| minLC | PC quantum for the architecture | Cross-check against file arch |
| ptrSize | 4 or 8, pointer width | Cross-check against file arch |
| nfunc | Function count | Sanity-check against file size |
| nfiles | File table count | Sanity-check; absurd counts mean bad parse |
| textStart (era-dependent) | Base of executable text | Must match the text segment |
| funcnameOffset | Offset to name blob | Names must read as text |
| cuOffset | Offset to compilation-unit table | Paths must read as text |
| filetabOffset | Offset to file table | Paths must read as text |
| pctabOffset | Offset to PC-value tables | Drives line recovery |
| pclnOffset | Offset to function index | Drives function recovery |

### Go buildinfo reading (deep)

| Element | Detail | Analyst use |
|---|---|---|
| Magic | Bytes `0xff` followed by ` Go buildinf:` | Byte-search anchor in any format |
| Pointer size / flags byte | Follows the magic | Endianness and word-size decode |
| Version string | Length-prefixed `go1.x.y` string | Toolchain fingerprint |
| Module data string | Length-prefixed, tab/newline framed | Module, deps, build settings |
| `path` setting | Main module path | Names the author's own packages |
| `mod` setting | Module@version or `(devel)` | Release vs local build signal |
| `dep` entries | Dependency module@version lines | Full dependency inventory |
| `-buildmode` | exe, c-shared, c-archive, plugin | Output-form verdict |
| `-compiler` | Usually `gc`; `gccgo` differs | Toolchain family verdict |
| `-ldflags` remnants | Sometimes recorded | May expose `-s -w` strip choices |
| `CGO_ENABLED` | `0` or `1` in build settings | Predicts cgo surface before code review |
| `GOOS` / `GOARCH` | Target platform settings | Build-tag and syscall expectations |
| `vcs`, `vcs.revision`, `vcs.time` | Source stamp when enabled | Provenance; disabled by `-buildvcs=false` |

- `go version -m <file>` (Go toolchain, `debug/buildinfo`) reads this
  data without executing the sample; prefer it over string guessing.
- Buildinfo survives `-ldflags -s -w` stripping in normal builds; its
  absence in an otherwise standard build is a deliberate-removal sign.
- A `(devel)` module version plus a local-looking path usually means
  a developer workstation build, not a release pipeline build.
- Dependency versions from buildinfo are exact enough to check each
  dependency against public vulnerability records for that version.

### Go string, slice, and map realities (deep)

| Type | In-memory header | Words (64-bit) | What the analyst must do |
|---|---|---|---|
| `string` | pointer, length | 2 | Read exactly length bytes; no NUL scan |
| `[]T` slice | pointer, length, capacity | 3 | Bounds are length; capacity is allocation |
| Array `[N]T` | Inline elements, no header | N elements | Length is in the type, not the value |
| `map[K]V` | Pointer to `hmap` | 1 | Follow runtime helpers, not raw buckets first |
| `chan T` | Pointer to `hchan` | 1 | Buffer and direction live in the hchan |
| Interface value | itab pointer, data pointer | 2 | Resolve itab before naming the method set |
| Function value | Code pointer, context pointer | 2 | Context pointer carries captured variables |

- Go string data is not guaranteed NUL-terminated and string bytes
  are routinely packed back-to-back in the read-only data segment.
- A C-style string dump therefore both truncates long strings at any
  embedded NUL and invents merged strings across adjacent values.
- Correct extraction walks headers: find the pointer/length pair in
  code or in a `runtime.stringStruct`-shaped constant, then read out.
- String constants built by concatenation may exist only as pieces;
  the joined value is assembled at runtime and never appears whole.
- Since Go 1.20, `unsafe.String`, `unsafe.Slice`, and related helpers
  create headers without copying; their call sites mark code that
  deliberately aliases memory the GC does not own.
- Map iteration order is randomised by the runtime; a sample whose
  output order looks stable is sorting keys or using one-entry maps.
- The `hmap` header carries count, flags, bucket count (as `B`, a
  log2), and hash seed fields; bucket layout changed little, but
  Swiss-table map work in recent Go versions changes the internals
  for new builds, so verify the map runtime names before assuming
  the classic bucket walk applies to a very recent toolchain build.

### Go runtime type recovery (deep)

| Structure | Role | Recovery value |
|---|---|---|
| `rtype` (basic type) | Kind, size, alignment, name anchor | Base of every recovered type |
| `uncommontype` | Package path, methods, embedded flag | Method set and owning package |
| `structtype` | Field names, tags, offsets | Full struct layout incl. JSON tags |
| `maptype` | Key/elem types, bucket size | Protocol and config shapes |
| `chantype` | Element type, direction | Channel payload identification |
| `functype` | In/out type lists | True signatures beyond ABI guesses |
| `interfacetype` | Method names and signatures | Interface contract recovery |
| `arraytype` / `slicetype` | Element type, length (array) | Buffer shape recovery |
| `ptrtype` | Element type | Pointer target naming |
| `typelinks` in moduledata | Index of all types | Enumeration entry point |
| `itab` | Interface + concrete type pair | Dispatch target resolution |

- Struct field tags survive in type data and routinely contain JSON,
  YAML, protobuf, and database field names: a config schema leak.
- Type names include the full package path; that path alone often
  identifies a public dependency and its exact API surface.
- Reflection metadata exists even when the program never calls the
  reflect package directly, because the runtime itself uses `rtype`.
- GoReSym-class `-t` output and the disassembler's own type recovery
  disagree at times; where they disagree, the constructor code that
  allocates the value is the tie-breaker, not either tool.
- Generic instantiations since Go 1.18 carry a dictionary pointer at
  call sites; the dictionary holds the concrete type arguments and
  runtime type pointers for that instantiation.
- A type assertion failure panic prints the concrete and target type
  names; harvesting those strings names types with no table parsing.

### Goroutine and scheduler artefacts in binaries (deep)

| Artefact | Where it appears | Analyst reading |
|---|---|---|
| `runtime.newproc` | Goroutine creation sites | Function argument is the launched routine |
| `runtime.goexit` | Goroutine top frames | Marks goroutine entry wrappers |
| `runtime.schedule` | Scheduler loop | Runtime only; never author logic |
| `runtime.findrunnable` | Scheduler loop | Runtime only; useful breakpoint anchor |
| `runtime.morestack` | Prologue stack checks | Frame growth, ignore for behaviour |
| `runtime.gopanic` / `runtime.panicmem` | Panic paths | Nearby author code caused the fault |
| `runtime.chanrecv` / `runtime.chansend` | Channel operations | Blocking points and protocol steps |
| `runtime.selectgo` | Select statements | Case table lists every waited channel |
| `runtime.makemap` / `runtime.mapassign` | Map writes | Key/value types from call arguments |
| `runtime.deferproc` / defer returns | Deferred calls | Cleanup and unlock paths |
| `g`, `m`, `p` structures | Runtime type data | G=goroutine, M=OS thread, P=logical processor |
| `schedt` global state | Runtime data | Run queues; dynamic-analysis target |

- The scheduler model is documented in the Go runtime's own design
  material: G (goroutine), M (machine / OS thread), and P (processor,
  the execution resource, capped by GOMAXPROCS) are matched at run
  time; each P holds a local run queue (capacity 256) plus access to
  a global queue, and idle Ps steal work from busy ones.
- Static relevance: thread counts in a running sample follow M, not
  goroutine count; thousands of goroutines may sit on a handful of
  OS threads, so "few threads" never means "little concurrency".
- A goroutine dump from a panic or SIGQUIT lists every goroutine with
  its blocking state (`chan receive`, `select`, `IO wait`, `semacquire`
  and similar). Those state words name the protocol step each routine
  was parked in: free behavioural evidence during dynamic work.
- Async preemption (Go 1.14+) means even tight loops can be paused;
  pre-1.14 builds yield only at call and blocking points. The build
  era changes what a debugger single-step session will look like.
- `runtime/cgo` callback wrappers (`_cgo` prefixed symbols) mark the
  cgo boundary; a pure-Go build (CGO_ENABLED=0) has none of them.
- Timer and network-poller goroutines are runtime-owned; author
  goroutines are the ones whose bottom frame is an author package.

### GoReSym-class recovery workflow (deep)

| Step | Action | Failure it catches |
|---|---|---|
| 1 | Confirm version via buildinfo or magic | Wrong-layout parsing |
| 2 | Run recovery with `-t -d -p` equivalents | Missing types/paths otherwise |
| 3 | Inspect JSON counts: user vs std functions | Empty user set means bad module call |
| 4 | Import via the shipped rename script | Hand-import offset errors |
| 5 | Spot-check names vs call context | Systematic misalignment |
| 6 | Re-run with forced version (`-v`) if detection failed | Stripped or odd builds |
| 7 | Fall back to redress-class recovery | Different parser, different failures |
| 8 | Fall back to disassembler Go analyser | Third independent parse |
| 9 | Hand-parse pcHeader offsets | Obfuscated or patched tables |

- GoReSym (Mandiant) is built from the Go compiler/runtime source
  itself, which is why it tracks new layouts quickly; its documented
  support is pclntab parsing from Go 1.2, moduledata location from
  1.2, and type parsing from 1.5 (the moduledata type fields did
  not exist before 1.5, so no tool can recover them there).
- GoReSym explicitly handles stripped binaries, malformed unpacked
  binaries (for example after UPX), and binaries whose data ranges
  are split across sections; a clean failure on such a sample is
  more informative than a confident garbage parse.
- Record the recovery coverage as a number: recovered user functions
  divided by total functab entries. Reports that omit coverage hide
  the difference between a full recovery and a partial one.

### cgo boundaries (deep)

| Marker | Meaning | Review focus |
|---|---|---|
| `import "C"` preamble remnants | cgo package present | Linked C code is in the binary |
| `_cgo_gotypes.go`-style symbols | Generated bindings | Names the wrapped C API |
| `runtime/cgo` package functions | Callback and handle machinery | C-to-Go callback surface |
| `C.CString` / `C.GoString` call sites | String conversion copies | Allocation/free pairing |
| `runtime.cgoCheckPointer` | Pointer-rule enforcement | Marks Go pointers passed to C |
| External linker in build | Dynamic linking likely | Imports reappear; check them |
| `CGO_ENABLED=0` in buildinfo | Pure Go build | No cgo surface exists; do not hunt it |

- cgo moves the trust boundary into C: the linked C code has none of
  Go's bounds or lifetime guarantees, and its bugs are memory bugs.
- Go pointers passed to C must follow the cgo pointer rules (C may
  not retain a Go pointer after the call, with narrow exceptions);
  violations are where use-after-free hides in mixed binaries.
- CVE-2023-29402 is the documented build-time lesson: the go command
  could generate unexpected code when using cgo with directory names
  containing newline characters (fixed in Go 1.19.10 / 1.20.5 era
  releases). It is a build-system flaw, not a runtime one; cite it
  when assessing whether a sample's toolchain era matters.
- In analysis, treat every cgo wrapper as an FFI audit point: check
  who frees C allocations, and whether lengths crossing the boundary
  are the Go length or a C-side NUL assumption.

### Rust panic infrastructure and its information yield (deep)

| Element | Form in the binary | Information yield |
|---|---|---|
| `core::panic::Location` | `&str` file + `line: u32` + `col: u32` | Exact source position per panic site |
| Panic message string | Adjacent `&str` constant | The asserted condition in words |
| `core::panicking::panic` | Shared panic entry | Xref hub for all explicit panics |
| `panic_bounds_check` | Bounds-failure entry | Index sites with their Location |
| `panic_any` / payload path | Dynamic payload machinery | Custom panic payload types |
| `rust_begin_unwind` | Unwind entry (panic=unwind) | Thread unwind start points |
| `rust_eh_personality` | Landing-pad personality | Unwind builds vs abort builds |
| `panic = "abort"` profile | No unwind machinery | Panic ends the process; no catch |
| `PanicHook` / default hook output | `thread '<name>' panicked at ...` | Thread names leak at runtime |
| `RUST_BACKTRACE` handling code | std backtrace machinery | Symbolised traces when symbols remain |

- The `Location` layout point is documented by practitioner work on
  panic metadata: the record is a string-slice reference (pointer,
  length) followed by two 32-bit integers, but field order in the
  compiled binary is not guaranteed stable, so verify against a
  known string before trusting offsets across a whole sample.
- Every `unwrap`, `expect`, explicit `panic!`, and bounds check in
  reachable code contributes a Location; together they reconstruct
  the source tree layout of the author's crates without any symbols.
- Panic strings from dependencies do the same for the dependency:
  registry paths (`cargo/registry/src/.../<crate>-<version>/`) name
  the crate and its exact version, a ready-made dependency inventory.
- The compiler commit hash appears in paths of the form
  `/rustc/<40-hex-hash>/library/...` for standard-library frames;
  that hash identifies the exact rustc build in public records.
- A sample with panic messages but no Location strings has usually
  been built or post-processed to trim them; note the asymmetry.

### Rust crate and version fingerprinting (deep)

| Fingerprint | Source in binary | Precision |
|---|---|---|
| rustc version string | `rustc version X.Y.Z` remnants | Release-level |
| `/rustc/<hash>/` path prefix | std panic locations | Exact compiler commit |
| Registry path fragments | Dependency panic locations | Crate + version, per crate |
| `.comment` / producer notes | ELF notes where present | Toolchain family |
| Allocator choice | jemalloc vs system allocator symbols | Build-era and profile hint |
| Panic strategy | Unwind vs abort machinery | Cargo profile hint |
| Debug-info remnants | Partial DWARF in release builds | Variable and type names |
| Feature-specific strings | Crate error messages | Enabled features, indirect |

- Fingerprint before deep reading: the rustc era decides which
  mangling scheme dominates and which demangler version is required.
- Dependency versions from registry paths can be checked against
  public advisory databases for those exact crate versions; a known
  vulnerable dependency version is a finding, not a curiosity.

### Rust trait objects and vtable analysis (deep)

| Vtable slot family | Typical content | Analyst use |
|---|---|---|
| Drop glue | `drop_in_place` for the concrete type | Names the concrete type first |
| Size / align words | Two integer constants | Sanity-check candidate types |
| Method slots | One pointer per trait method, in trait order | Map calls to trait methods |
| Supertrait vtables | Referenced or inlined base tables | Trait hierarchy recovery |

- A trait object is a fat pointer: data pointer plus vtable pointer.
  In decompilation it appears as a paired load before an indirect
  call through a fixed vtable offset.
- The first vtable entries are the reliable anchor: destructor,
  size, and alignment precede the methods, so a candidate vtable
  can be validated by checking that slot 0 points at plausible
  drop glue for the suspected concrete type.
- Method order in the vtable follows the trait definition order,
  not the implementation order; recover the trait from a known
  dependency's source when the crate is public.
- `dyn Trait` dispatch is the Rust analogue of a Go itab call and
  of a C++ virtual call; the recovery move is the same in all
  three: enumerate vtables, name their owners, rewrite call sites.

### Rust monomorphisation effects on analysis (deep)

- Each concrete instantiation of a generic function is a separate
  compiled body. `Vec<u8>::push` and `Vec<String>::push` differ in
  element size, drop behaviour, and inlined helpers, but share shape.
- Analysis method: cluster by body shape (basic-block structure and
  call pattern), analyse one representative per cluster in depth,
  and propagate the verdict to the cluster with the type parameter
  recorded. Never report cluster members as separate authored logic.
- v0 mangling preserves the generic arguments in the name itself,
  which makes clustering mechanical; legacy mangling hides them
  behind the trailing hash, which makes clustering shape-based.
- Inlining across crate boundaries blurs ownership: a function whose
  name names a dependency may contain inlined author code and the
  reverse. Attribute behaviour by data flow, not by name alone.
- Binary size comparisons between two Rust samples are meaningless
  until the monomorphised standard-library share is discounted.

### Async Rust state machines (deep)

| Element | Compiled form | Analyst reading |
|---|---|---|
| `async fn` body | A generated future struct + `poll` impl | The struct fields are the locals |
| Await point | A state discriminant value | One state per await, in order |
| `poll` function | Switch on the state discriminant | The switch skeleton is the source order |
| Future struct layout | Saved locals across awaits | Rebuilds the variable set |
| Waker / Context argument | Passed to every `poll` | Executor machinery, not logic |
| Executor loop | Runtime crate code (for example tokio) | Library code; skip to task bodies |
| `Pin` projections | Pointer pinning helpers | Safety machinery around self-reference |

- Scope honestly: full async reconstruction is slow. Map the state
  discriminant values to await points, name the states, and read
  only the states on the path relevant to the behaviour in scope.
- A state that stores a network future plus a buffer field is a
  request/response step; a state storing a timer future is a delay
  or timeout step. Field types name the step before code is read.
- Panic Locations inside poll states still fire; harvest them per
  state to label states with source lines.

### Unsafe block and FFI hunting in Rust (deep)

| Hunt target | Why it matters | Where it concentrates |
|---|---|---|
| `unsafe` block remnants (via debug info / patterns) | Memory guarantees suspended | Parsers, codecs, FFI wrappers |
| `extern "C"` function declarations | FFI boundary | Platform API and library wrappers |
| Raw pointer arithmetic patterns | Manual bounds responsibility | Slice and buffer construction |
| `transmute` call patterns | Type reinterpretation | Serialisation and protocol code |
| `unsafe impl Send/Sync` effects | Thread-safety asserted by hand | Shared-state structures |
| Crate-level `#![forbid(unsafe_code)]` absence | No signal either way | Do not infer safety from silence |

- Unsafe Rust is where Rust samples hide C-class memory bugs; the
  review priority order is FFI first, then unsafe in author crates,
  then unsafe inside well-known dependencies (usually already audited).
- A Rust sample is not memory-safe by slogan: the unsafe and FFI
  share is the attack surface, and it is enumerable from the binary.

### Cross-language comparison (deep)

| Question | Go answer | Rust answer |
|---|---|---|
| Where do names survive strip? | pclntab functab | Panic strings, remaining symbols |
| Central metadata root? | Yes: moduledata | No single root |
| Type recovery source | rtype graph via moduledata | DWARF remnants, panic paths, vtables |
| String model | Pointer + length header | Pointer + length (`&str`, `String` adds capacity) |
| Dispatch table | itab | Trait-object vtable |
| Generic strategy | Stencils + dictionaries (1.18+) | Full monomorphisation |
| Panic yield | Stack traces with file/line | Location records with file/line/col |
| Build fingerprint | buildinfo block | rustc strings, registry paths |
| Concurrency artefact | Goroutines, channels, G/M/P | Threads, async tasks, executors |
| FFI boundary name | cgo | `extern "C"`, FFI crates |
| Strip resistance | Very high (runtime needs tables) | Medium (distributed remnants) |
| First tool move | GoReSym-class recovery | Demangle + panic harvest |

### Adversary grounding

- Public reporting consistently shows Go as a cross-platform implant
  language: Mandiant's GoReSym release material (Google Cloud /
  Mandiant, 2021) was motivated by the volume of Go malware whose
  symbols analysts needed back, and its worked examples are Go
  implants, loaders, and backdoors rather than benign utilities.
- ATT&CK software entries written in Go include cross-platform
  backdoor families used across Windows, Linux, and macOS from a
  single codebase; the analytic consequence is that GOOS in buildinfo
  describes this build only, and sibling builds for other platforms
  should be expected and hunted, not treated as hypothetical.
- Rust adoption by adversaries is documented in public reporting on
  Rust stealers, loaders, and ransomware components, and in the
  BlueNoroff/Lazarus reporting on RustBucket (macOS, 2023 era), a
  Rust backdoor distributed in a trojanised PDF-reader lure; the
  Rust skill set in this file is what that sample class requires.
- Group-IB's RustyAttr reporting (2024) describes a Lazarus-linked
  macOS trojan built with the Tauri framework (Rust backend) hiding
  script in extended attributes; framework fingerprints (Tauri,
  tokio, reqwest-class crates in registry paths) are therefore
  adversary-relevant fingerprints, not trivia.
- Technique anchors that recur across both languages in ATT&CK:
  T1071 (application layer protocol, the C2 these implants exist
  for), T1059 (command and scripting, via os/exec and process
  crates), T1027 (obfuscated files or information, garble-class Go
  obfuscation and Rust string encryption), and T1497 (virtualisation
  / sandbox evasion, the environment-scan clusters listed earlier).
- Grounding rule: cite the family or campaign only when the sample's
  own artefacts match public reporting; language choice alone is
  never attribution, because both languages are mainstream tooling.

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
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- Go project source: `internal/abi` symtab constants and
  `runtime/symtab.go` for pclntab magic values, pcHeader layout, and
  moduledata validation; `runtime` scheduler design material for the
  G / M / P model, run queues, and preemption behaviour.
- Go project documentation: `debug/buildinfo` and the `go version -m`
  behaviour for buildinfo layout; cgo documentation for pointer rules
  and string conversion ownership.
- Mandiant GoReSym project and its Google Cloud / Mandiant release
  write-up (2021): recovery scope, version support floors (pclntab
  from Go 1.2, types from Go 1.5), and rename-script workflow.
- GoReSym version-compatibility documentation: moduledata structure
  evolution per release era and pclntab format changes.
- Rust project: RFC 2603 (v0 symbol mangling), the rustc book chapter
  on the v0 symbol format, the Rust blog post on switching to v0
  mangling on nightly (2025), and `rustc-demangle` behaviour notes.
- Practitioner research: cxiao, "Using panic metadata to recover
  source code information from Rust binaries" (2023), for the
  `core::panic::Location` record layout and its stability caveat.
- Practitioner research: analysis of garble-obfuscated Go binaries
  and pclntab magic tampering (mac.sploit.dk), for the patched-magic
  failure mode and runtime header validation.
- NVD and vendor records for CVE-2023-29402 (Go cgo build-time code
  generation flaw, fixed in the Go 1.19.10 / 1.20.5 era).
- MITRE ATT&CK: T1071, T1059, T1027, and T1497 as adversary anchors;
  ATT&CK software entries for Go and Rust implant families.
- Public campaign reporting: Jamf and vendor reporting on RustBucket
  (BlueNoroff, macOS Rust backdoor); Group-IB reporting on RustyAttr
  (Tauri / Rust macOS trojan, 2024).
- Source credibility order used: language runtime source first,
  official project documentation second, tool-author documentation
  third, named practitioner research fourth, secondary summaries
  last. Where secondary tables conflicted with runtime source on
  pclntab magics, the runtime source was followed.
- Outdated material flagged: pre-2021 guidance treating
  `0xfffffffb` as the universal pclntab magic, and pre-v0 guidance
  treating legacy mangling as the only Rust scheme, are both
  outdated and are called out as such in the techniques above.


Primary entry points (verified):

- [Go Packages, debug/buildinfo](https://pkg.go.dev/debug/buildinfo) — embedded toolchain/module build information.
- [Go Packages, debug/gosym](https://pkg.go.dev/debug/gosym) — pclntab/line-table parsing in the standard library.
- [Go Packages, internal/abi](https://pkg.go.dev/internal/abi) — runtime ABI types behind symtab/pclntab layout.
- [Go source, src/runtime/symtab.go](https://github.com/golang/go/blob/master/src/runtime/symtab.go) — moduledata and pclntab validation in runtime source.
- [Mandiant GoReSym](https://github.com/mandiant/GoReSym) — symbol/type recovery from stripped Go binaries.
- [garble (burrowers/garble)](https://github.com/burrowers/garble) — Go obfuscator whose output this skill analyses.
- [Rust RFC 2603, Rust Symbol Name Mangling (v0)](https://rust-lang.github.io/rfcs/2603-rust-symbol-name-mangling-v0.html) — v0 mangling scheme origin.
- [The rustc book, v0 Symbol Format](https://doc.rust-lang.org/rustc/symbol-mangling/v0.html) — current v0 grammar and demangling guidance.
- [Rust Blog, Switching to Rust's own mangling scheme on nightly](https://blog.rust-lang.org/2025/11/20/switching-to-v0-mangling-on-nightly/) — v0-by-default switch and tooling readiness.
- [rustc-demangle (rust-lang/rustc-demangle)](https://github.com/rust-lang/rustc-demangle) — reference demangler behaviour.
- [NVD, CVE-2023-29402](https://nvd.nist.gov/vuln/detail/CVE-2023-29402) — Go cgo build-time code-generation flaw record.
- [MITRE ATT&CK, Obfuscated Files or Information (T1027)](https://attack.mitre.org/techniques/T1027/) — adversary anchor for packed/obfuscated Go/Rust implants.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

go-rust-reverse - identify and symbolise Go and Rust binaries.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/go_rust_reverse.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py go-rust-reverse --help
```

Sinopsis: `usage: go_rust_reverse [-h] [--show SHOW] [--rustfilt] [--evidence EVIDENCE] binary`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py go-rust-reverse /bin/ls
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py go-rust-reverse --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--show SHOW` | — |
| `--rustfilt` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
