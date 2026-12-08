---
name: macos-reverse
description: Reverse engineer macOS Mach-O binaries, app bundles, and dylibs by analysing structure, signing, entitlements, and Objective-C or Swift metadata; use for authorised macOS sample work.
---

# macOS / Mach-O Reverse Engineering
Analyse Mach-O executables, bundles, and libraries through their load commands, signing state, entitlements, and language runtime metadata.

## Overview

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

- The authorization gate applies before any active step is taken.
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
