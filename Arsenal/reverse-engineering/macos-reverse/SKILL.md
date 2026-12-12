---
name: macos-reverse
description: Reverse engineer macOS Mach-O binaries, app bundles, and dylibs by analysing structure, signing, entitlements, and Objective-C or Swift metadata; use for authorised macOS sample work.
---

# macOS / Mach-O Reverse Engineering
Analyse Mach-O executables, bundles, and libraries through their load commands, signing state, entitlements, and language runtime metadata.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

- Prerequisites: comfort parsing a binary container format by hand,
  working knowledge of dynamic linking, basic familiarity with code
  signing as a concept (hashes, certificate chains, policy checks),
  and enough Objective-C and Swift literacy to read class and type
  names when the metadata hands them to you.
- Core concepts to hold before starting: a Mach-O file is steered by
  its load commands; nearly everything an analyst needs (segments,
  linked libraries, entry point, encryption state, signature
  location) is declared there. Code signing is not an external
  wrapper but a SuperBlob inside the file's `__LINKEDIT` region,
  pointed to by `LC_CODE_SIGNATURE`, holding a CodeDirectory of
  per-page hashes, a requirements blob, an entitlements blob, and a
  CMS signature.
- A second core concept: the platform, not the file alone, decides
  what runs. Quarantine attributes trigger Gatekeeper assessment,
  notarization tickets vouch for provenance, TCC databases grant or
  deny privacy-sensitive access per bundle identity, and XProtect
  signatures can name a sample outright. Static findings must be
  reported alongside that platform state.
- A third core concept: Objective-C metadata is descriptive by
  design and survives stripping, while Swift metadata is rich but
  uses relative pointers and versioned descriptor layouts, so Swift
  recovery is scoped honestly per build rather than promised whole.
- macOS binaries use the Mach-O format, not ELF or PE.
- An app is a bundle directory, not a single file.
- Code signing is part of the format's normal operation.
- Entitlements declare capabilities the platform enforces.
- Gatekeeper and notarization shape how samples arrive and run.
- Objective-C metadata is rich and usually survives stripping.
- Swift metadata is present but harder to fully reconstruct.
- Persistence on macOS centres on launch services, not a registry.
- Library loading follows rpath and dyld rules unique to the platform.
- This skill covers standalone Mach-O files and full app bundles.
- It covers executables, dylibs, frameworks, bundles, and extensions.
- It assumes an isolated macOS analysis host or a static-only setup.
- The goal is a defensible account of what the sample is and does.

| Artefact | Typical location | First checks |
|---|---|---|
| Main executable | Bundle `Contents/MacOS/` | File type, architectures |
| Info property list | Bundle `Contents/Info.plist` | Bundle ID, entry keys |
| Code signature | Embedded or `_CodeSignature/` | Validity, authority chain |
| Entitlements | Embedded in signature | Capability review |
| Frameworks | Bundle `Contents/Frameworks/` | Private vs system frameworks |
| Dynamic libraries | Bundle or system paths | Load commands, rpaths |
| Resources | Bundle `Contents/Resources/` | Scripts, plists, payloads |
| Launch plist | Library LaunchAgents or Daemons | Persistence review |
| XPC services | Bundle `Contents/XPCServices/` | Service names, entitlements |
| App extensions | Bundle `Contents/PlugIns/` | Extension points, targets |
| Helper tools | Bundle `Contents/Helpers/` or similar | Privilege level, signing |

- A universal (fat) binary contains several architecture slices.
- Analysis must state which slice was analysed.
- Modern targets are usually arm64, with x86_64 in older samples.
- Static analysis can proceed on any host; dynamic work needs macOS.
- Record the macOS version of the analysis host in the notes.

## When to use

- Use when the target is a Mach-O executable, dylib, or framework.
- Use when the target is a `.app` bundle or installer package.
- Use when reviewing LaunchAgents or LaunchDaemons for persistence.
- Use when a sample's signing or entitlements are in question.
- Use when Objective-C or Swift metadata needs reconstruction.
- Use when assessing how a sample loads libraries or helpers.
- Use for macOS malware triage and behavioural analysis.
- Use for security review of software the owner is engaged to assess.
- Use for CTF or lab samples targeting macOS.
- Use when comparing two versions of the same macOS product.

| Trigger observation | Likely focus | First step |
|---|---|---|
| Unknown `.app` bundle | Whole-bundle review | Inventory and signing check |
| Single Mach-O file | Binary analysis | Header and load commands |
| Suspicious launch plist | Persistence review | Plist plus target binary |
| Unsigned or ad-hoc binary | Provenance question | Signature and Gatekeeper state |
| Unusual entitlements | Capability abuse | Entitlement-by-entitlement review |
| ObjC class names visible | Runtime metadata work | Class and selector dump |
| Swift symbols mangled | Swift recovery | Demangle and metadata parse |
| Dylib beside executable | Loading hijack review | Load command and rpath audit |
| Helper runs as root | Privilege review | Daemon plist and XPC surface |
| Sample contacts TCC-protected data | Privacy capability review | Entitlements plus API trace |

- Do not use for iOS-only artefacts without noting the differences.
- Do not use for Windows or Linux binaries in macOS packaging.
- Do not execute unknown samples outside the isolated lab.
- Escalate installer packages to full extraction before binary work.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** The authorization gate applies before any active step is taken.
- Record the target, the scope, and the permission before analysis starts.
- Target means the exact bundle or file, its hash, and its source.
- Scope means static only, dynamic execution, network observation, or all.
- Permission means who authorised the work and on what basis.
- Authorized use only: own binaries, CTF targets, or binaries the owner
  is engaged to assess under a written engagement or equivalent record.
- No record means no active steps; static hashing for identification only.
- Dynamic work runs only on an isolated macOS lab host or VM.
- Never run a suspect sample on a host signed into personal accounts.
- Never grant TCC permissions to a sample unless scope requires it
  and the grant, its reason, and its removal are all recorded.
- Disabling SIP or Gatekeeper on the lab host is a scope decision:
  record it, limit it to the lab, and restore it afterwards.
- If the scope excludes execution, do not launch the sample at all.
- If the scope excludes network contact, enforce isolation in writing.
- Installing a LaunchDaemon is an active, persistent change: it needs
  explicit scope coverage and a recorded removal step.
- Record any scope change before acting on it, not after.
- Bundled helpers, updaters, and extensions are separate targets.
- Personal data in plists, logs, or containers is handled as evidence.
- Do not publish bundle IDs, developer IDs, or paths without review.
- Stop conditions: unexpected persistence, privilege escalation, or
  contact with a live service pauses work pending re-authorization.

| Gate item | Must record | Example form |
|---|---|---|
| Target identity | Path, size, SHA-256 per file | Hash manifest of bundle |
| Provenance | Who supplied it and why | Engagement or CTF reference |
| Scope | Static, dynamic, network, install | Explicit list, not implied |
| Permission | Authoriser and date | Named person or ticket |
| Environment | Lab host, macOS version, SIP state | Snapshot and config note |
| TCC grants | Any permission granted to sample | Grant, reason, removal |
| Stop conditions | Events that pause work | Written list before running |

## Workflow

```mermaid
flowchart TD
    A["1 · Intake and hashing"] --> B["2 · Bundle and format inventory"] --> C["3 · Signing and entitlement review"] --> D["4 · Mach-O structural analysis"] --> E["5 · Static code analysis"] --> F["6 · Persistence and privilege review"] --> G["7 · Behavioural analysis"] --> H["8 · Dynamic confirmation (only if scope allows)"] --> I["9 · Reporting and cleanup"]
```

1. Phase 1 - Intake and hashing
   - Hash every file in the bundle, not just the main executable.
   - Preserve a pristine copy; work only on a working copy.
   - Record provenance and the authorization gate items.
   - Note the distribution form: disk image, package, zip, bare app.
2. Phase 2 - Bundle and format inventory
   - Map the bundle layout against the expected structure.
   - Read the main Info.plist for bundle ID and entry keys.
   - Identify architectures in each Mach-O, including fat slices.
   - List embedded frameworks, helpers, extensions, and services.
3. Phase 3 - Signing and entitlement review
   - Verify the code signature and record the authority chain.
   - Dump and review every entitlement on every signed component.
   - Check Hardened Runtime status and library validation.
   - Assess Gatekeeper acceptance and notarization state.
4. Phase 4 - Mach-O structural analysis
   - Parse headers and load commands for each binary.
   - Record segments, sections, symbols, and linked libraries.
   - Audit rpaths and library load paths for hijack surface.
   - Note encryption state and any leftover FairPlay remnants.
5. Phase 5 - Static code analysis
   - Dump Objective-C classes, protocols, and selectors.
   - Demangle Swift symbols and parse Swift metadata sections.
   - Import recovered names into the disassembler database.
   - Trace entry points: main, app delegate, daemon entry, XPC handlers.
6. Phase 6 - Persistence and privilege review
   - Inventory LaunchAgents, LaunchDaemons, and login items.
   - Map each plist to its target binary and run conditions.
   - Review privileged helpers and their XPC interfaces.
   - Check for cron, shell profile, and other secondary persistence.
7. Phase 7 - Behavioural analysis
   - Trace file, network, process, and TCC-sensitive API use.
   - Follow configuration, update, and command channels.
   - Record data accessed, created, modified, or exfiltrated.
   - Distinguish observed code paths from reachable-but-dead code.
8. Phase 8 - Dynamic confirmation (only if scope allows)
   - Run on the isolated lab host under debugger or instrumentation.
   - Watch file activity, process launches, and unified log output.
   - Observe network attempts under controlled conditions.
   - Snapshot before and after; diff the filesystem and launch state.
9. Phase 9 - Reporting and cleanup
   - Assemble evidence, findings, and paths in the reporting format.
   - Remove any persistence, TCC grants, or installs from the lab.
   - Restore SIP and Gatekeeper settings changed for the analysis.
   - Archive the database, dumps, and notes together.

| Phase | Primary output | Blocks next phase if missing |
|---|---|---|
| 1. Intake | Hash manifest and provenance | Yes |
| 2. Inventory | Bundle map and arch list | Yes |
| 3. Signing | Signature and entitlement record | No, but risky |
| 4. Structure | Load command and library map | No |
| 5. Static code | Recovered names and entry points | No |
| 6. Persistence | Persistence and privilege map | No |
| 7. Behaviour | Traced capability paths | No |
| 8. Dynamic | Confirmation traces and diffs | No |
| 9. Reporting | Evidence-linked findings, cleanup done | Final |

### Worked walkthrough: unknown downloaded .app, first hour

- Step 1: copy the bundle, hash every file in it, and record the
  distribution form (disk image, zip, bare bundle) before opening it.
- Step 2: before any launch, record the quarantine attribute value
  (`com.apple.quarantine`) and run a Gatekeeper assessment and a
  verbose signature verification on the pristine copy. First launch
  mutates this state, so this order is not optional.
- Step 3: dump entitlements for the main executable and every nested
  helper, extension, and XPC service. Note team identifier drift
  between components at this stage; it is cheap to catch now.
- Step 4: list architectures per Mach-O. If the main executable is a
  universal binary, extract the arm64 slice, record that choice,
  and check whether the x86_64 slice carries the same load commands.
- Step 5: dump load commands for the analysed slice. Write down every
  `LC_LOAD_DYLIB` path, every `LC_RPATH` entry, and whether each
  rpath directory exists and is writable in a normal install.
- Step 6: dump Objective-C metadata if present. The class and
  selector lists usually name the sample's real features faster
  than any string search; rename entry-point functions from them.
- Step 7: inventory persistence before behaviour work: LaunchAgents,
  LaunchDaemons, login-item references, and any plist inside the
  bundle that points at a binary outside the bundle.
- Step 8: only now, if scope allows, plan dynamic work on the
  isolated lab host, with snapshot, TCC baseline, and cleanup list
  written before the sample is launched.

## Techniques

### Mach-O structure

| Element | Role | Analyst use |
|---|---|---|
| Mach header | Magic, CPU type, file type, flags | Arch and target identification |
| Fat header | Slice table for universal binaries | Choose and extract one slice |
| Load commands | Ordered directives after header | Map of everything below |
| `LC_SEGMENT_64` | Segment with sections | Memory layout reconstruction |
| `LC_DYLD_INFO` | Bind, rebase, export opcodes | Import and export recovery |
| `LC_SYMTAB` | Symbol and string tables | Names when not stripped |
| `LC_DYSYMTAB` | Dynamic symbol indices | Indirect symbol resolution |
| `LC_LOAD_DYLIB` | Linked library path | Dependency inventory |
| `LC_RPATH` | Run-time search path list | Hijack surface audit |
| `LC_CODE_SIGNATURE` | Signature data location | Signing review entry point |
| `LC_ENCRYPTION_INFO_64` | Encryption range and state | FairPlay remnant check |
| `LC_MAIN` | Entry offset and stack size | True entry point location |
| `LC_FUNCTION_STARTS` | Compressed function addresses | Function boundary recovery |
| `LC_UUID` | Build UUID | Match debug symbols to build |
| `__TEXT` segment | Code and read-only data | Primary analysis region |
| `__DATA_CONST` | Initialised constants | ObjC and Swift metadata |
| `__LINKEDIT` | Linker data, signature, symbols | Metadata recovery region |

- Parse load commands before trusting any tool's summary view.
- Section names in `__TEXT` and `__DATA_CONST` locate runtime metadata.
- Stripped binaries still carry function starts in most builds.
- Fat slices can differ in behaviour; do not assume slices match.
- A replaced or added load command is a tampering indicator.

### Code signing and entitlements

| Check | What it shows | Red flag |
|---|---|---|
| Signature validity | Integrity since signing | Invalid or absent on shipped app |
| Authority chain | Developer ID or App Store origin | Unknown or mismatched authority |
| Team identifier | Signing team | Differs across bundle components |
| Hardened Runtime flag | Runtime restrictions active | Absent on a network-facing app |
| Library validation | Only same-team dylibs load | Disabled without clear need |
| Notarization ticket | Apple malware scan passed | Claimed but not stapled or found |
| Gatekeeper assessment | Launch acceptance state | Quarantine flag mysteriously absent |
| Designated requirement | Identity rule for updates | Weak or overly broad requirement |
| Component consistency | All nested code signed | Unsigned helper inside signed app |
| Timestamp | Secure signing time | Missing on distributed software |

| Entitlement | Capability granted | Review focus |
|---|---|---|
| `com.apple.security.app-sandbox` | Sandboxed execution | Absence on consumer software |
| `com.apple.security.network.client` | Outbound network | Paired with data access |
| `com.apple.security.network.server` | Inbound listening | Unexpected listener surface |
| `com.apple.security.files.user-selected.read-write` | User-chosen file access | Broad file entitlements instead |
| `com.apple.security.files.all` style exceptions | Wide file access | Rarely justified, high risk |
| `com.apple.security.cs.disable-library-validation` | Loads unsigned dylibs | Classic hijack enabler |
| `com.apple.security.cs.allow-dyld-environment-variables` | dyld env injection | Injection surface |
| `com.apple.security.cs.allow-jit` | JIT code generation | Needed by engines, abused by loaders |
| `com.apple.security.cs.allow-unsigned-executable-memory` | Unsigned executable memory | Loader and injector trait |
| `com.apple.security.get-task-allowed` | Debugger attach allowed | Should be absent in release |
| `com.apple.security.device.camera` | Camera access | Match against stated function |
| `com.apple.security.device.microphone` | Microphone access | Match against stated function |
| `com.apple.security.personal-information.location` | Location data | Match against stated function |
| `com.apple.security.automation.apple-events` | Control other apps | Scripting abuse potential |
| Keychain access groups | Shared credential access | Cross-app credential reach |

- Entitlements are claims; verify the code actually uses them.
- An unused dangerous entitlement is still attack surface.
- A used capability with no entitlement explains crashes, not malice.
- Compare entitlements across versions; silent additions matter.
- Ad-hoc signing on distributed software is a provenance warning.
- Self-signed and expired chains deserve explicit report notes.

### Objective-C runtime metadata

| Artefact | Location | What it yields |
|---|---|---|
| Class list | `__objc_classlist` | All registered classes |
| Class RO data | `__objc_const` | Names, base methods, ivars |
| Method lists | Per-class structures | Selectors, types, IMP addresses |
| Category list | `__objc_catlist` | Extensions to system classes |
| Protocol list | `__objc_protolist` | Adopted interfaces |
| Ivar layout | Per-class metadata | Object structure recovery |
| Property lists | Per-class metadata | Declared attributes and types |
| Selector references | `__objc_selrefs` | Called methods by name |
| Message send sites | Code calling objc_msgSend | Dynamic dispatch points |
| Block descriptors | Const sections | Block signatures and captures |

- Objective-C names are descriptive; a class dump is a feature map.
- Rename disassembler functions from method names and IMP addresses.
- Categories on system classes reveal hooking-style behaviour.
- Selector xrefs show which APIs a class actually invokes.
- Ivar layouts reconstruct data objects without source.
- Swizzling exchanges IMPs at runtime; look for the exchange calls.
- Associated objects hide state; check their getters and setters.
- KVO and notification observers reveal event-driven logic paths.
- Stripping removes little ObjC metadata; absence suggests packing.
- Swift classes used from ObjC appear with bridged names.

### Swift binaries

| Technique | Condition | Yield | Edge case |
|---|---|---|---|
| Symbol demangling | Mangled names present | Type and function paths | Mixed ObjC/Swift naming |
| Metadata section parse | Standard Swift sections | Type descriptors | Stripped reflection data |
| Conformance scan | Protocol conformances present | Protocol adoption map | Generic conformances repeat |
| Witness table review | Generic code present | Protocol dispatch targets | Hard to attribute manually |
| Bridging header clues | ObjC interop used | Exposed Swift API surface | Only the bridged subset |
| String content review | Swift strings present | Feature and endpoint hints | Value-type strings differ in layout |
| Reflection strings | Type names embedded | Struct and enum field names | Removed in some release modes |
| Runtime version check | Swift runtime references | Toolchain era estimate | Bundled vs OS runtime differs |

- Swift strings are not C strings; respect length and encoding forms.
- Value types copy; decompilation shows many temporary constructions.
- Protocol witness tables are the Swift analogue of vtables.
- Generic specialisations multiply function bodies like Rust generics.
- Error handling uses a dedicated error register convention on arm64.
- `swift_retain` and `swift_release` noise marks reference counting.
- Focus reading on application modules, not the Swift standard library.
- Class and actor isolation annotations rarely survive to binary level.

### Gatekeeper and notarization context

| Mechanism | What it does | Analyst relevance |
|---|---|---|
| Quarantine attribute | Marks files from browsers and downloads | Explains first-launch checks |
| Gatekeeper | Assesses code before first open | Acceptance state is evidence |
| Notarization | Apple-side scan before distribution | Ticket presence supports provenance |
| Hardened Runtime | Enforces signing-based restrictions | Shapes injection feasibility |
| SIP | Protects system locations and processes | Limits dynamic methods on lab |
| TCC | Per-user privacy permissions database | Grants are state to record and clean |
| XProtect | Built-in malware signatures and removal | May remove or flag lab samples |
| Library validation | Restricts dylib loading to signed code | Decides hijack viability |
| App Translocation | Runs quarantined apps from random path | Path-dependent samples misbehave |
| Stapling | Attaches ticket to the artefact | Offline verification possible |

- Record quarantine and assessment state before first launch.
- First launch changes state; capture it before the sample runs.
- A sample that clears its own quarantine flag is noteworthy.
- Notarization is a point-in-time scan, not a safety guarantee.
- State Gatekeeper findings as observations, not as verdicts of intent.

### Persistence review

| Mechanism | Location or form | Review points |
|---|---|---|
| LaunchAgent | Per-user Library LaunchAgents | RunAtLoad, KeepAlive, target path |
| LaunchDaemon | System Library LaunchDaemons | Root execution, plist ownership |
| Login items | Background item management entries | Hidden or renamed entries |
| Launch plist in bundle | Referenced by helper configs | Plist pointing outside bundle |
| Cron jobs | User or system crontabs | Legacy but still used |
| Shell profiles | `.zshrc`, `.zprofile` and similar | Appended launch lines |
| Periodic scripts | System periodic directories | Rare, check on servers |
| Configuration profiles | Installed MDM-style profiles | Can enforce many settings |
| Browser extensions | Browser profile directories | Separate review, note presence |
| Kernel extensions | Legacy system locations | Deprecated; presence is notable |
| System extensions | Endpoint or network extensions | Approval state and entitlements |

- For each plist record: label, program, arguments, triggers.
- KeepAlive plus RunAtLoad is the strongest relaunch combination.
- WatchPaths and StartOnMount create conditional triggers; note them.
- A daemon's XPC interface is its real attack surface; review it.
- Verify the plist target path resolves to the analysed binary.
- Mismatched label and binary names are a common concealment trait.
- Cleanup is part of the finding: confirm removal after dynamic work.

### Dylib loading review

| Loading path | Mechanism | Risk note |
|---|---|---|
| Linked library | `LC_LOAD_DYLIB` at launch | Fixed path loads are auditable |
| Weak library | `LC_LOAD_WEAK_DYLIB` | Optional load may hide fallback |
| Re-export | `LC_REEXPORT_DYLIB` | Indirection hides real provider |
| Runtime load | `dlopen` call sites | Path construction decides risk |
| Bundle-relative | `@executable_path` or `@loader_path` | Planted dylib beside binary loads |
| Rpath-relative | `@rpath` with LC_RPATH entries | Writable rpath entries are hijackable |
| Environment | dyld variables, restricted by SIP | Matters when entitlements allow |
| Plug-in load | Bundle loading APIs | Extensions inherit host process |

- List every rpath and check each directory's writability.
- A dylib planted in a searched path precedes the legitimate one.
- Library validation and Hardened Runtime reduce, not remove, risk.
- Trace `dlopen` path arguments back to their construction.
- Relative paths in daemons resolve differently than in user apps.
- Note load order: first definition wins for many symbol lookups.

### Mach-O load commands in depth

| Load command | Value / form | What it declares | Analyst action |
|---|---|---|---|
| `LC_SEGMENT_64` | Segment record | VM/file ranges, protections, sections | Rebuild memory layout from it |
| `LC_UNIXTHREAD` / `LC_THREAD` | Thread state | Legacy entry state | Rare in modern user binaries |
| `LC_MAIN` | `0x28` family | Entry offset + stack size | Locate true entry; replaces LC_UNIXTHREAD |
| `LC_LOAD_DYLIB` | Path string | Required library | Dependency inventory |
| `LC_ID_DYLIB` | Path string | A dylib's own install name | Identity of a library target |
| `LC_LOAD_WEAK_DYLIB` | Path string | Optional library | Weak-hijack candidate if file absent |
| `LC_REEXPORT_DYLIB` | Path string | Re-exported library | Follow indirection to real provider |
| `LC_LOAD_UPWARD_DYLIB` | Path string | Upward dependency | Circular-dependency builds |
| `LC_RPATH` | Path string | One run-path search entry | Writability audit per entry |
| `LC_DYLD_INFO` / `_ONLY` | Opcode streams | Rebase, bind, weak bind, lazy bind, exports | Import/export recovery |
| `LC_DYLD_CHAINED_FIXUPS` | `0x34` family | Chained pointer fixups (modern dyld) | Pointer decoding differs; note presence |
| `LC_DYLD_EXPORTS_TRIE` | Data offset/size | Export trie | Export recovery on modern builds |
| `LC_SYMTAB` | Table offsets | Symbol + string tables | Names when not stripped |
| `LC_DYSYMTAB` | Index ranges | Indirect symbol table | Stub-to-symbol resolution |
| `LC_FUNCTION_STARTS` | Data offset/size | Compressed function starts | Function boundaries in stripped builds |
| `LC_DATA_IN_CODE` | Data offset/size | Data embedded in code regions | Prevents false disassembly |
| `LC_CODE_SIGNATURE` | `0x1d` | Offset/size of signature SuperBlob | Entry to all signing review |
| `LC_ENCRYPTION_INFO_64` | Range + cryptid | FairPlay encryption state | cryptid 0 = not encrypted on disk |
| `LC_UUID` | 16-byte UUID | Build identity | Match to dSYM by UUID only |
| `LC_BUILD_VERSION` | Platform + min OS + SDK | Target platform era | Sets API expectations |
| `LC_VERSION_MIN_MACOSX` | Version words | Legacy minimum-OS declaration | Older-build signal |
| `LC_SOURCE_VERSION` | Version words | Source stamp | Weak provenance hint |
| `LC_LINKER_OPTION` | String list | Auto-link hints in objects | Mostly object-file relevance |
| `LC_NOTE` | Owner + data | Vendor notes (for example kernel) | Context-specific |

- Header flags worth recording: `MH_PIE` (position-independent
  executable), `MH_ALLOW_STACK_EXECUTION`, `MH_NO_HEAP_EXECUTION`,
  `MH_HAS_TLV_DESCRIPTORS`, and `MH_DYLDLINK`. An executable without
  `MH_PIE` on a modern target is an anomaly worth a report line.
- Chained fixups change how pointers in `__DATA` are read: values are
  chains with target, stride, and auth bits encoded, not plain
  addresses. A parser that ignores the format invents pointers.
- On arm64e, pointer authentication (PAC) signs pointers; metadata
  pointers may carry auth bits in high bits that must be masked or
  interpreted per the descriptor format, not treated as corruption.
- Section flags in `__objc` and `__swift5` sections include
  `S_ATTR_NO_DEAD_STRIP`-style hints in some builds; treat section
  presence as a map, then verify each region parses before trusting it.

### Universal / fat binaries in depth

| Element | Detail | Analyst action |
|---|---|---|
| Fat magic | `FAT_MAGIC` / `FAT_CIGAM` (byte order pair) | First-word format verdict |
| `fat_arch` records | cputype, cpusubtype, offset, size, align | Slice inventory |
| Common slices | x86_64, arm64, arm64e | Analyse arm64 first on modern targets |
| Slice divergence | Slices are separate builds | Compare load commands per slice |
| Extraction | Thin a copy, never the pristine file | Record which slice each finding uses |
| Fat32 vs Fat64 | 64-bit offset variant exists | Parser must handle both |

- arm64e differs from arm64 by pointer authentication; a tool that
  conflates them misreads signed pointers throughout the metadata.
- Malware has shipped with one malicious slice and one clean-looking
  slice in documented cases of sloppy analysis; when slices diverge
  in library lists or entitlements-relevant behaviour, say so.
- The signature covers each slice; a fat binary is signed per slice
  inside one bundle-level signing operation, so verify per slice.

### Code signing structure in depth: the SuperBlob

- All multi-byte values inside the signing blob are big-endian,
  unlike the host-order Mach-O around it; parsers that forget this
  produce plausible-looking garbage offsets.
- `LC_CODE_SIGNATURE` is a 16-byte linkedit-data command: command,
  command size, data offset, data size. The blob normally sits at
  the end of `__LINKEDIT`, and the hashed region (`codeLimit`) ends
  where the signature begins: the signature cannot hash itself.

| Blob | Magic | Slot role | Contents |
|---|---|---|---|
| SuperBlob | `0xfade0cc0` | Container | Count + (type, offset) index |
| Requirement (leaf) | `0xfade0c00` | Requirements | Single requirement expression |
| Requirements | `0xfade0c01` | Requirements slot | Requirement set |
| CodeDirectory | `0xfade0c02` | Primary identity | Page hashes, ident, team, flags |
| BlobWrapper | `0xfade0b01` | CMS slot | PKCS#7 / CMS signature |
| Entitlements (XML) | `0xfade7171` | Entitlements slot | XML plist entitlements |
| Entitlements (DER) | `0xfade7172` | Entitlements slot (newer) | DER-encoded entitlements |
| Application specific | `0xfade0b02` family | App slot | Store-era data where present |

| CodeDirectory field | Meaning | Review use |
|---|---|---|
| version | Structure version | Feature expectations (flags, scatter) |
| flags | Signing flags incl. runtime flag | Hardened Runtime verdict (`0x10000` runtime bit family) |
| hashOffset / identOffset | Table and identifier positions | Parse validation |
| nSpecialSlots | Negative-index slot count | Entitlements/requirements are special slots |
| nCodeSlots | Page count | File-size cross-check |
| codeLimit | Bytes covered by page hashes | Tamper boundary |
| hashSize / hashType | Digest size and algorithm | SHA-1 legacy vs SHA-256 modern |
| pageSize | Log2 of page size (commonly 4096) | Page-hash walk |
| teamOffset | Team identifier position | Cross-component team check |
| execSegBase / execSegLimit / execSegFlags | Main executable segment data | Entry segment and `main` flag checks |

- Special slots hash the other blobs: the entitlements, requirements,
  Info.plist, and resource directory each occupy a negative-index
  slot in the CodeDirectory, so editing entitlements invalidates the
  signature even though entitlements are not executable code.
- Modern builds may carry two CodeDirectories (for example SHA-1 and
  SHA-256) for old-OS compatibility; verify the one the running OS
  selects, and note the weaker one as legacy surface, not as forgery.
- The CMS signature signs the CodeDirectory hash; the certificate
  chain inside it is what ties the binary to a Developer ID or to
  Apple's App Store signing hierarchy. Ad-hoc signing replaces the
  chain with a self-referential marker: identity claims end there.
- CDHash (the hash of the CodeDirectory itself) is the short identity
  other systems quote: Gatekeeper records, TCC decisions, and
  Endpoint Security events all refer to code by CDHash or team+ident.

#### Designated requirement (DR) in depth

- The DR is an expression in Apple's requirement language stating
  when code should be considered the same signer for updates, TCC
  continuity, and keychain access. A typical Developer ID DR names
  the bundle identifier, requires an Apple anchor, and pins the
  leaf certificate to the team organisational unit.
- A weak DR (identifier only, or `anchor apple generic` without a
  team pin) lets a differently-signed build inherit the identity;
  flag it exactly as the existing table suggests, with the DR text
  quoted in the report as evidence.
- When a sample's DR and its actual certificate disagree, the sample
  was re-signed after its DR was authored: a provenance finding.

### Objective-C metadata recovery in depth (class-dump concepts)

| Concept | How recovery works | Limit |
|---|---|---|
| Class dump | Walk `__objc_classlist` to class RO data | Dynamically registered classes absent |
| Method lists | Small (relative) vs large (absolute) list forms | Newer builds favour relative lists |
| Relative method lists | Name/types/IMP as 32-bit offsets | Parsers must add the field address |
| Selector uniquing | `__objc_selrefs` point at shared name strings | Name equality is by string, not address |
| Category dump | `__objc_catlist` records name the host class | Methods merge into the host at runtime |
| Protocol dump | `__objc_protolist` + protocol RO data | Optional methods marked in the records |
| Ivar offsets | Offset variables in `__DATA` | Runtime fixes them up at load |
| Property attributes | Encoded attribute strings | Decode getter/setter/atomicity flags |
| Swift-bridged classes | Appear with Swift-origin names | Confirm in Swift sections too |

- class-dump-class tooling (the class-dump family and its successors)
  automates exactly this walk and emits header-style declarations.
  Its output is a starting map, not ground truth: verify any method
  that a finding depends on against its IMP address in the binary.
- Method type encodings (for example `v16@0:8` style strings) give
  argument and return types in compact form; decode them when a
  selector's purpose is ambiguous from its name alone.
- Runtime-registered classes and methods (via `objc_allocateClassPair`
  and `class_addMethod` call sites) never appear in a static dump;
  hunting those call sites is the only way to see dynamic behaviour.
- Method swizzling (`method_exchangeImplementations`) swaps IMPs at
  runtime; a static dump shows the original pairing, so a finding
  about which IMP serves a selector must check for swizzle sites.
- `objc_msgSend` call sites with a selector reference are the xref
  gold: they show real usage, while the class dump alone shows only
  capability. Report behaviour from call sites, capability from dumps.

### Swift metadata in depth, honestly scoped

| Section | Holds | Recovery expectation |
|---|---|---|
| `__TEXT,__swift5_types` | Relative pointers to type context descriptors | Type names and kinds recover well |
| `__TEXT,__swift5_proto` | Protocol conformance descriptors | Conformance map recovers well |
| `__TEXT,__swift5_protos` | Protocol descriptors | Protocol names and requirements |
| `__TEXT,__swift5_fieldmd` | Field descriptors for reflection | Field names when reflection kept |
| `__TEXT,__swift5_reflstr` | Reflection strings | Field-name strings |
| `__TEXT,__swift5_typeref` | Symbolic type references | Mangled type encodings |
| `__TEXT,__swift5_assocty` | Associated type descriptors | Generic protocol wiring |
| `__TEXT,__swift5_capture` | Capture descriptors | Closure captured-type info |
| `__TEXT,__swift5_builtin` | Builtin type descriptors | Runtime primitive types |
| `__TEXT,__swift5_mpenum` | Multi-payload enum layout data | Enum layout in hard cases |

- Swift metadata uses signed 32-bit relative pointers: the stored
  value is an offset from the field's own address. Any parser that
  reads them as absolute pointers fails immediately and obviously.
- A context descriptor opens with flags whose low bits give the kind
  (module, extension, protocol, class, struct, enum, and opaque
  forms have distinct documented kind values), then a parent pointer
  and a name pointer. Read the kind before choosing a layout; the
  trailing fields differ per kind.
- A protocol conformance descriptor carries four fields: the protocol
  (an indirectable relative pointer), the conforming type reference,
  the witness table pattern pointer, and conformance flags. The
  witness table it points to is the protocol witness table (PWT):
  one function pointer per protocol requirement, in requirement
  order, preceded by conformance metadata.
- Protocol witness tables are the dispatch reality for generic Swift
  code: a call through a protocol value loads a witness by offset.
  Naming the conformance names both the type and the protocol, and
  the offsets name the requirement; that is the Swift equivalent of
  resolving a Go itab or a Rust vtable, and it is achievable.
- Honest scoping: full Swift layout reconstruction (exact field
  offsets for generic types, multi-payload enum spare-bit packing,
  resilient types whose layout lives in another library) is not
  reliably recoverable statically. Report type and conformance
  structure confidently; report computed layouts as estimates
  unless a metadata accessor or value-witness table confirms them.
- Metadata accessor functions (thunks naming the type) compute or
  fetch a type's metadata at runtime; their call sites enumerate
  the types a function actually instantiates, including generics
  whose descriptors alone do not name the instantiation.
- Reflection metadata level is a build setting: a build compiled to
  strip reflection may keep `__swift5_types` but drop field strings,
  so absent field names are a build choice, not proof of packing.
- Swift demangling (`$s` / `$S` prefixed names, older `__T` forms)
  is a solved step with a current demangler; budget effort for the
  descriptor walk, not for the names.

### dyld shared cache analysis, scoped

- Most system libraries on modern macOS do not exist as standalone
  files on disk; they live inside the dyld shared cache (under the
  system cryptex / cache locations for the OS version). A linked
  library path in a sample therefore often resolves into the cache,
  not into a file the analyst can hash separately.
- Cache work is extraction and comparison: extract the one dylib a
  finding depends on with a cache-aware tool, record the cache build
  it came from, and analyse the extracted image as its own target.
- The cache is pre-linked and slid; addresses in an extracted image
  need the cache slide and the image's cache mapping accounted for
  before xrefs are compared with a running process.
- Scope honestly: whole-cache reconstruction is a platform project,
  not a sample task. Per-sample cache work is bounded to the
  libraries the sample actually binds, plus checking whether a
  sample path shadows a cache library name.
- A sample that ships a dylib whose name matches a system library
  and arranges to be searched first is attempting cache shadowing;
  that is the dylib-hijack class below, recorded with cache context.

### Gatekeeper, quarantine, and notarization mechanics (deep)

| Step | Mechanism | Evidence to capture |
|---|---|---|
| Download marking | `com.apple.quarantine` xattr set by the downloading app | xattr value: flags, timestamp, agent name |
| Quarantine database | Per-user LaunchServices quarantine events store | Download URL and origin URL per event |
| First-open assessment | Gatekeeper (`syspolicyd`) evaluates the bundle | Assessment verdict and reason |
| Signature check | Developer ID / App Store chain required | Authority chain from verification output |
| Notarization check | Ticket stapled to bundle or looked up online | Ticket presence; stapled vs online |
| XProtect scan | Signature match at assessment and on later opens | Match name if the platform reports one |
| User override | Explicit open-anyway paths in system settings | Record if the lab required it |
| Translocation | Quarantined app may run from a randomised path | Real path vs translocated path in traces |

- Quarantine flag bits matter: a cleared or never-set quarantine on
  a file that arrived by download is itself a finding (documented
  bypass classes include archive-extraction flaws such as
  CVE-2021-1810, where over-long paths dropped the attribute, and
  CVE-2022-42821, where an ACL could block attribute writes).
- Notarization is Apple's automated scan at submission time plus a
  revocable ticket; a valid ticket proves a scan happened for those
  bytes at that time. It does not prove the software is benign, and
  Apple has revoked tickets for notarised malware after the fact.
- Since Catalina-era changes, Gatekeeper checks run not only at
  first open; XProtect checks occur on every open of changed code.
  Report the OS version alongside any Gatekeeper observation.
- App Translocation breaks path-dependent samples and confuses
  first-run traces; if a trace shows a long randomised mount path,
  name translocation before inventing a sample behaviour for it.

### TCC database relevance to samples (deep)

| TCC location | Scope | Analyst use |
|---|---|---|
| `~/Library/Application Support/com.apple.TCC/TCC.db` | Per-user grants | Grants for the analysis user |
| `/Library/Application Support/com.apple.TCC/TCC.db` | System-wide grants | Grants incl. Full Disk Access class |
| `access` table | service, client, auth_value rows | Who holds what, and since when |
| MDM / PPPC profiles | Managed grants | Fleet-managed exceptions |

- The `access` table keys grants by service (camera, microphone,
  screen capture, Full Disk Access `SystemPolicyAllFiles`, contacts,
  photos, and similar `kTCCService*` names) and by client identity
  (bundle ID form or absolute-path form), with `auth_value` encoding
  denied / unknown / allowed / limited in current schema versions.
- Reading either database itself requires Full Disk Access for the
  reading process on a live system; on a lab image, read a copy.
- Sample relevance runs three ways: (1) a sample that requests a
  grant reveals its data targets; (2) a pre-existing grant for the
  sample's bundle ID on a victim image is incident evidence; (3) a
  sample that inherits a parent process's responsibility (the
  responsible-process model) can use the parent's grants, which is
  why the launching process belongs in every TCC finding.
- TCC bypass flaws in both Apple's implementation and third-party
  handling have been patched repeatedly across the 2020-2024
  releases; when a sample touches TCC-protected
  data with no grant and no prompt, treat the route as a suspected
  bypass and isolate the exact mechanism before generalising.
- Cleanup is literal: any grant created for a sample during dynamic
  work is deleted and the deletion verified in the database copy.

### LaunchAgents, LaunchDaemons, and login items as persistence review (deep)

| Location | Runs as | Loaded when | Review note |
|---|---|---|---|
| `/System/Library/LaunchDaemons` | root | Boot | Apple-owned; additions imply SIP compromise |
| `/Library/LaunchDaemons` | root | Boot | Prime daemon persistence location |
| `/System/Library/LaunchAgents` | user | Login | Apple-owned agents |
| `/Library/LaunchAgents` | user | Any login | System-wide agent persistence |
| `~/Library/LaunchAgents` | that user | That user's login | Most common malware agent location |
| Background Task Management (BTM) | n/a | macOS 13+ registry | Login items and agents registered here |
| Legacy login items | user | Login | Older mechanism; still inspect |

| Plist key | Meaning | Red flag form |
|---|---|---|
| `Label` | Job identity | Mimics an Apple or vendor label |
| `Program` / `ProgramArguments` | Target and arguments | Target in Downloads, /tmp, or hidden dirs |
| `RunAtLoad` | Start at load | Combined with KeepAlive |
| `KeepAlive` | Restart on exit | Dictionary forms hide conditions |
| `WatchPaths` | Start on path change | Watching a drop location |
| `StartInterval` / `StartCalendarInterval` | Timed start | Beacon-style periodic execution |
| `EnvironmentVariables` | Env for the job | `DYLD_INSERT_LIBRARIES` entry inside |
| `StandardOutPath` / `StandardErrorPath` | Log targets | Paths doubling as payload staging |
| `MachServices` | XPC service names | Daemon's real interface surface |
| `AssociatedBundleIdentifiers` | BTM attribution (newer) | Mismatch with actual bundle |

- ATT&CK anchors: T1543.001 (Launch Agent), T1543.004 (Launch
  Daemon), T1547.015 (Login Items), and T1547.011 (plist file
  modification). Cite the sub-technique that matches the artefact.
- Since macOS 13, Background Task Management records launch items
  and shows them in system settings; a persistence item present on
  disk but absent from BTM state (or the reverse) is a discrepancy
  to resolve, often a sign of partial cleanup or tampering.
- `launchctl` state (loaded vs merely present on disk) decides
  whether a plist is live persistence or a dormant file; record
  both states separately in the persistence map.
- A daemon plist owned by a non-root user, or writable by one, that
  launchd loads as root is a privilege-escalation finding by itself,
  independent of what the target binary does.

### Dylib hijacking classes (documented)

| Class | Mechanism | Preconditions | Platform mitigation |
|---|---|---|---|
| Rpath planting | Writable early `LC_RPATH` dir lacks the dylib | App loads `@rpath` library | Library validation, hardened runtime |
| Weak-dylib planting | `LC_LOAD_WEAK_DYLIB` target file absent | App tolerates absence | Same; absence now checked at assessment |
| `@executable_path` planting | Dylib placed beside a relocated executable | Relocatable / portable app layout | Signed, sealed bundle layout |
| `@loader_path` planting | Dylib placed beside a plugin or helper | Helper loads sibling libraries | Nested-code signing checks |
| DYLD environment injection | `DYLD_INSERT_LIBRARIES` via plist or env | Entitlement or non-restricted target | SIP restricted processes ignore it |
| Plugin / bundle loading | Host loads bundles from a writable dir | App scans a plugins directory | Extension signing and validation |

- The class was documented publicly by Patrick Wardle (Objective-See)
  in 2015-era research ("dylib hijacking on OS X") and revisited in
  his 2025 "Dead or Alive?" retrospective: Apple's mitigations
  (library validation, Hardened Runtime, SIP restrictions, and
  XProtect's own dylib checks) killed the mass-exploitable form,
  while entitlement-bearing or non-hardened targets remain viable
  in individual cases. Report per-target viability, not a slogan.
- ATT&CK anchors: T1574.004 (dylib hijacking) and T1574.006
  (DYLD_INSERT_LIBRARIES, listed under hijack execution flow:
  dynamic linker searching). Use the sub-technique that matches.
- Detection-side tooling exists in the same public record: the
  Dylib Hijack Scanner (DHS) class of tools enumerates rpath and
  weak-load candidates across installed binaries; its categories
  (rpath issue vs weak-import issue) are a good report vocabulary.
- A planted dylib inherits the host process's TCC grants, code
  identity, and network reputation; that inheritance, not the load
  itself, is why the class mattered and still matters per-target.
- Historical anchor: CVE-2015-3715-era external-dylib handling was
  among the first Apple patches in this class; finding a modern
  equivalent requires an entitlement or validation gap, stated so.

### XProtect and YARA on macOS (deep)

| Component | Form | Analyst relevance |
|---|---|---|
| XProtect signatures | Plist-based name/signature definitions | A match names the family as Apple sees it |
| XProtect.yara | YARA rules shipped inside the XProtect bundle | Read the rule that matched, not just the name |
| XProtectRemediator | Periodic remediation scanner (modern macOS) | Its detections appear in logs after the fact |
| Behavioural XProtect (macOS 14+) | Behaviour-based detections added by Apple | Some verdicts have no static signature to cite |
| MRT (legacy) | Malware Removal Tool, largely superseded | Older images only; note era |

- XProtect data lives in the XProtect bundle under the system
  CoreServices locations (with a protected copy on newer releases);
  it updates independently of OS releases, so record its version
  or date alongside any match claim.
- When XProtect removes or blocks a lab sample, that is platform
  behaviour to record and work around by scope decision (isolated
  host, signature-aware handling), never by silently disabling the
  protection on a non-lab machine.
- Analyst-written YARA is the portable counterpart: rules keyed to
  Mach-O features (load command strings, entitlement keys, ObjC
  class names, Swift section names) travel across cases in a way
  that address-based signatures never do. Keep rules keyed to
  structure, not to one sample's byte runs.

### Sample detonation environments and safety (deep)

| Environment | Strength | Limit |
|---|---|---|
| Dedicated physical Mac, sacrificial account | Full platform fidelity | Hardware cost; reimage discipline |
| macOS VM (Apple-silicon virtualisation) | Snapshots, fast reset | Some anti-VM and hardware checks differ |
| Static-only host (any OS) | Zero execution risk | No behavioural proof |
| Instrumented lab Mac (ES-framework tooling) | Process/file/network telemetry | Tooling itself needs FDA-class grants |

- Safety rules that do not bend: the lab host holds no personal
  Apple ID, no personal keychain, no real mail or messages data,
  and no route to production networks; snapshots are taken before
  detonation and the reset is verified after, not assumed.
- Endpoint Security framework events and unified logs are the
  primary telemetry; capture them during detonation, because the
  unified log ring buffer rotates and yesterday's run is gone.
- TCC state, BTM state, launchd state, and the filesystem are
  diffed before/after; the diff list becomes the cleanup list, and
  cleanup is verified item by item before the host is reused.
- Network observation stays inside the recorded scope: sinkhole or
  controlled egress for C2-shaped traffic, with any live-endpoint
  contact requiring the explicit authorisation recorded at the gate.
- Kernel extensions are deprecated and system extensions need user
  approval by design; a sample that attempts either is making a
  visible, recordable move, and the approval prompt is evidence.

### Adversary grounding

- ATT&CK macOS persistence is dominated in public reporting by the
  mechanisms in this file: T1543.001 Launch Agent procedure examples
  in ATT&CK itself list Bundlore, Calisto, CoinTicker, CookieMiner,
  CrossRAT, Dacls, and Dok, among many others, which is why the
  plist review above is a first-hour task and not an afterthought.
- Dylib hijacking (T1574.004) and DYLD_INSERT_LIBRARIES (T1574.006)
  are documented in ATT&CK with macOS malware procedure examples,
  and Objective-See's long-running research programme (Wardle) is
  the public record for both the technique and its mitigations.
- BlueNoroff/Lazarus macOS reporting (RustBucket, 2023 era; later
  RustyAttr, Group-IB 2024) shows the modern pattern: a signed-
  looking lure application, LaunchAgent persistence, and credential
  or crypto-wallet targeting, with Gatekeeper and notarization
  treated by the adversary as obstacles to route around socially
  (fake prompts, install instructions) rather than to defeat
  cryptographically.
- Objective-See's public malware write-ups (the "Mac Malware of
  the Year" series and per-family posts) are the practitioner
  baseline for what real samples actually do: adware-grade samples
  (Bundlore, Shlayer class) lean on curl-delivered payloads and
  LaunchAgents; stealer-grade samples lean on fake password prompts
  and TCC-protected data stores. Match the sample to that record.
- Gatekeeper-bypass CVEs in the public record (CVE-2021-1810
  archive path handling, CVE-2022-42821 attribute-blocking ACL)
  define the bypass classes to check when a downloaded sample shows
  no quarantine: attribute never set, attribute stripped, or
  attribute blocked, each with a different artefact trail.
- Grounding rule: an ATT&CK ID is cited when the artefact in hand
  matches the technique's documented procedure, not because the
  tactic is plausible; plausible-but-unseen techniques are listed
  as unchecked, in the negative-results section of the report.

## Tooling

| Tool class | Use | Notes |
|---|---|---|
| Terminal and shell | Hashing, plist reading, triage | First pass on every sample |
| REA | Binary analysis and annotation | Import recovered names here |
| System Mach-O utilities | Header, library, symbol dumps | Ship with the platform tools |
| codesign utility | Signature and entitlement dumps | Verbose output is evidence |
| Gatekeeper assessment utility | Acceptance checks | Record output before launch |
| Class dump tools | ObjC metadata extraction | Output quality varies by build |
| Swift demangler | Swift name recovery | Keep a current version |
| Disassembler / decompiler | Deep static analysis | Configure for ObjC and Swift idioms |
| Debugger (lldb-style) | Dynamic confirmation | SIP limits attach targets |
| Instrumentation framework | Runtime tracing | Entitlements may block injection |
| File activity monitors | Dynamic file observation | Capture create, modify, delete |
| Unified log viewer | System and app log review | Subsystem filtering helps |
| Network monitor | Connection observation | Pair with controlled network |
| Plist editors and converters | Launch plist analysis | Convert binary plists first |

- Record tool versions; ObjC and Swift parsers age quickly.
- A class dump tool failing on new metadata is a known failure mode.
- Keep a known-good test app build to calibrate metadata tooling.
- Prefer read-only tool modes against the pristine copy.
- Avoid tools that re-sign or modify the sample during inspection.
- Modification invalidates signature evidence; work on copies.

## Evidence & reporting

- Use the Evidence -> Finding -> Path structure for every conclusion.
- Evidence: the concrete artefact observed, with address or offset.
- Finding: what the evidence shows, stated without speculation.
- Path: how the finding was reached and how to reproduce it.
- Signing claims cite the verification output and component path.
- Entitlement claims cite the entitlement key and owning binary.
- Persistence claims cite the plist path and its full key set.
- Behaviour claims cite the function and the path through it.
- Dynamic claims cite the trace, log line, or filesystem diff.
- Include a hash manifest so the report binds to the exact bundle.
- State which architecture slice each finding comes from.
- Separate platform observations from sample behaviour.
- Note Gatekeeper and TCC state as environment, not as findings alone.
- Screenshots support findings; they never replace file references.
- Unresolved questions are listed, not buried in prose.

| Report element | Minimum content |
|---|---|
| Sample identity | Bundle map, hash manifest, provenance |
| Authorization | Target, scope, permission record |
| Signing summary | Validity, authority, team, per component |
| Entitlement review | Keys, owners, justification assessment |
| Structure summary | Architectures, load commands, libraries |
| Persistence map | Each mechanism with plist evidence |
| Behaviour findings | Evidence -> Finding -> Path entries |
| Dynamic record | Environment, traces, cleanup confirmation |
| Confidence | Per-finding confidence and gaps |
| Limitations | What could not be checked and why |

- Write findings so another analyst can verify from the hashes alone.
- Avoid attribution from developer ID or bundle ID alone.
- Distinguish "the code can" from "the code was observed to".
- Report negative results: mechanisms checked and found absent.
- Report lab state changes and their reversal in the same document.

## Defence notes

- Ship with Hardened Runtime and library validation enabled.
- Request only entitlements the product demonstrably uses.
- Review entitlement additions in every release diff.
- Sign every nested component with the same team identity.
- Notarize through the standard pipeline and staple the ticket.
- Keep rpaths minimal and point them at non-writable locations.
- Load dylibs by absolute or bundle-relative path, deliberately.
- Validate XPC callers in privileged helpers by audit token.
- Give launch items clear labels matching the product and vendor.
- Avoid `get-task-allowed` and dyld entitlements in release builds.
- Audit build machines; embedded paths leak internal structure.
- Monitor for lookalike bundles abusing your bundle ID or name.
- Respond to persistence findings by removing the plist and binary.
- Rotate any credential a malicious sample could have reached.
- Treat TCC grants to unknown software as an incident, not a setting.

| Defensive action | Surface | Effect |
|---|---|---|
| Enable Hardened Runtime | Whole app | Blocks common injection routes |
| Minimise entitlements | Capability set | Shrinks abuse potential |
| Clean rpath list | Dylib loading | Removes hijack positions |
| XPC caller validation | Privileged helpers | Stops privilege escalation |
| Consistent signing | All components | Removes unsigned-helper gap |
| Release entitlement diff | Build pipeline | Catches silent capability growth |

## Common mistakes

| Mistake | Why it hurts | Correct approach |
|---|---|---|
| Hashing only the main executable | Helpers go unidentified | Hash manifest for whole bundle |
| Launching before recording signing state | First launch mutates evidence | Capture signing and quarantine first |
| Ignoring fat slices | Wrong architecture analysed | State and verify the slice used |
| Treating entitlements as behaviour | Claims are not usage | Verify each entitlement in code |
| Skipping nested components | Helpers hide the real logic | Inventory every Mach-O in bundle |
| Reading Swift strings as C strings | Values truncate or merge | Respect Swift string layout |
| Assuming ObjC dump is complete | Dynamic methods hide | Check runtime registration calls |
| Missing rpath writability | Hijack surface unreported | Check every rpath directory |
| Granting TCC without recording | Lab state silently changes | Record, justify, and remove grants |
| Leaving persistence installed | Lab stays compromised | Cleanup is a workflow phase |
| Trusting notarization as safety | It is a scan, not a guarantee | Report it as provenance context |
| Skipping the authorization gate | Work may be out of scope | Record gate items before active steps |

- Another frequent error: analysing the app but not its installer.
- Packages and disk images can drop files the bundle never shows.
- Also common: reporting the daemon's name from its plist label alone.
- Always resolve the plist program path to the actual binary.

## Self-check

- [ ] Authorization gate recorded: target, scope, and permission.
- [ ] Hash manifest covers every file in the bundle.
- [ ] Pristine copy preserved; work done on a copy only.
- [ ] Bundle inventory complete: helpers, extensions, services.
- [ ] Architecture slice for each finding stated.
- [ ] Signature verified per component and recorded.
- [ ] Entitlements dumped and reviewed per component.
- [ ] Hardened Runtime and library validation status recorded.
- [ ] Gatekeeper and notarization state captured before launch.
- [ ] Load commands and linked libraries mapped.
- [ ] Rpaths listed and writability checked.
- [ ] Objective-C metadata dumped where present.
- [ ] Swift symbols demangled where present.
- [ ] Persistence mechanisms inventoried with plist evidence.
- [ ] Privileged helpers and XPC surfaces reviewed.
- [ ] Behaviour findings use Evidence -> Finding -> Path.
- [ ] Dynamic work, if any, stayed inside the recorded scope.
- [ ] TCC grants, persistence, and lab changes cleaned up.
- [ ] Negative results and limitations stated in the report.
- [ ] Database, dumps, and notes archived together.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

- Apple Developer Documentation: code signing concepts, the
  Code Signing Requirement Language, entitlements keys, Hardened
  Runtime, notarization, and Gatekeeper documentation.
- Apple platform source-adjacent records: `cs_blobs.h` magic values
  and CodeDirectory layout as documented in the open-source
  apple-codesign specification material and Mach-O references.
- Apple TN2206 ("macOS Code Signing in Depth") as the historical
  baseline for SuperBlob, CodeDirectory, and requirements handling;
  flagged where modern behaviour (DER entitlements, chained
  fixups, BTM) has moved past it.
- Swift project source: `include/swift/ABI/Metadata.h` and the
  reflection records documentation for context descriptors,
  conformance descriptors, and protocol witness tables.
- Practitioner research: Scott Knight, "Swift metadata" (2019),
  for the `__swift5_*` section map; flagged as Swift 5-era, with
  layout details since extended but the section model intact.
- Practitioner research: the swift_reversing documentation set for
  relative-pointer decoding and conformance descriptor layout.
- Objective-See (Patrick Wardle): dylib hijacking research from
  the 2015 Virus Bulletin / DEF CON work through the 2025
  "Dylib Hijacking on macOS: Dead or Alive?" retrospective, the
  Dylib Hijack Scanner tool documentation, and the Mac malware
  write-up series used for adversary grounding.
- MITRE ATT&CK: T1543.001, T1543.004, T1547.011, T1547.015,
  T1574.004, and T1574.006, including their macOS procedure
  examples (Bundlore, Calisto, CoinTicker, CookieMiner, CrossRAT,
  Dacls, Dok, and others).
- NVD and Apple security-release records for CVE-2021-1810 and
  CVE-2022-42821 (Gatekeeper / quarantine bypass classes) and
  CVE-2015-3715 (early dylib-handling patch anchor).
- Public campaign reporting: Jamf and vendor reporting on
  RustBucket (BlueNoroff, 2023 era); Group-IB reporting on
  RustyAttr (2024), for the modern signed-lure plus LaunchAgent
  pattern.
- macOS forensics references for TCC database locations and schema
  (`access` table, `auth_value` meanings) and for quarantine event
  storage, cross-checked against Apple's TCC documentation.
- Source credibility order used: Apple documentation and project
  source first, ATT&CK and NVD records second, named practitioner
  research (Objective-See, Swift RE community) third, secondary
  summaries last. Where older material (TN2206-era, Swift 5-era)
  conflicts with current platform behaviour, the newer behaviour
  is stated and the older source is flagged as era-bound.

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| Notarizing macOS software before distribution — Apple Developer Documentation | https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution | Developer ID, hardened runtime, timestamp and Gatekeeper ticket rules |
| Hardened Runtime — Apple Developer Documentation | https://developer.apple.com/documentation/security/hardened-runtime | Runtime protections vs code injection/DLL hijacking/memory tampering |
| Configuring the hardened runtime — Apple Developer Documentation | https://developer.apple.com/documentation/xcode/configuring-the-hardened-runtime | Runtime-exception entitlements (JIT, DYLD vars, library validation) |
| Entitlements — Apple Developer Documentation | https://developer.apple.com/documentation/bundleresources/entitlements | Entitlements embedded in the code signature |
| Hijack Execution Flow: Dylib Hijacking (T1574.004) — MITRE ATT&CK | https://attack.mitre.org/techniques/T1574/004/ | Dylib hijack classes and macOS procedure examples |
| Create or Modify System Process: Launch Agent (T1543.001) — MITRE ATT&CK | https://attack.mitre.org/techniques/T1543/001/ | LaunchAgent persistence review |
| Create or Modify System Process: Launch Daemon (T1543.004) — MITRE ATT&CK | https://attack.mitre.org/techniques/T1543/004/ | LaunchDaemon persistence review |
| Boot or Logon Autostart Execution: Plist Modification (T1547.011) — MITRE ATT&CK | https://attack.mitre.org/techniques/T1547/011/ | Plist-based autostart modification |
| swiftlang/swift — include/swift/ABI/Metadata.h | https://github.com/swiftlang/swift/blob/main/include/swift/ABI/Metadata.h | Swift context/conformance descriptor layouts |
| Objective-See: DylibHijackScanner | https://github.com/objective-see/DylibHijackScanner | Practitioner scanner for dylib-hijackable binaries |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

macos-reverse - Mach-O triage without otool.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/macos_reverse.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py macos-reverse --help
```

Sinopsis: `usage: macos_reverse [-h] [--evidence EVIDENCE] binary`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py macos-reverse /bin/ls
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py macos-reverse --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
