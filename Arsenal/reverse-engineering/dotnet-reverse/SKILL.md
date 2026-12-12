---
name: dotnet-reverse
description: Reverse engineer .NET and C# assemblies with decompilation, IL analysis, deobfuscation and patching; use for managed PE triage, Sharp-style tools and protected .NET binaries.
---
# .NET / C# Reverse Engineering
Decompile, understand, deobfuscate and safely patch managed .NET assemblies, verifying every claim at IL level.

## Overview
Managed code reverses differently from native code.
The intermediate language, rich metadata and runtime reflection
preserve far more structure than a native compiler leaves behind.
Type names, method signatures, string heaps and resource streams
often survive compilation almost intact.
That richness is the analyst's advantage and the protector's problem.
Obfuscators therefore attack names, strings, control flow and metadata
rather than hiding the code itself.
This skill covers the full managed workflow from first identification
through decompilation, deobfuscation, dynamic observation and patching.
It treats the C# view as a convenience for browsing only.
Ground truth always lives in IL and in observed runtime behaviour.
> **The principle:** A finding is not finished until it has been checked in IL, reproduced where possible, and recorded with evidence.
The skill also covers the cases that look managed but are not,
including NativeAOT output and IL2CPP-based Unity builds,
so effort is not wasted in the wrong tool.
Sharp-style offensive tooling, loaders, stealers and legitimate
commercial applications all share the same underlying format.
The techniques below apply to each, with triage questions
that separate capability, configuration and intent.
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
Prerequisites and core concepts the analyst must already hold:
- PE format literacy: sections, RVA to file-offset mapping, imports,
  and the difference between the native entry point and the CLR header.
- A stack-machine mental model: IL has no registers; every value
  travels on the evaluation stack, and locals and arguments are
  addressed by index, not by name.
- ECMA-335 literacy at working level: metadata tables, heaps,
  coded indexes and tokens (detailed under Techniques below).
  ECMA-335 is the CLI standard that defines the file format,
  the metadata model and the CIL instruction set.
- C# language literacy sufficient to recognise compiler lowering:
  async state machines, iterators, lambdas, LINQ and properties
  are all compiler-generated types and methods in IL.
- Windows execution literacy: AppDomain versus AssemblyLoadContext,
  the GAC and probing paths (Framework era), and fusion logging.
Core concepts that recur through every phase:
- Definition versus reference: TypeDef and MethodDef describe what
  this assembly defines; TypeRef and MemberRef describe what it uses
  from elsewhere. Confusing the two misattributes behaviour.
- Token as address: an IL operand token is a table identifier plus
  a 1-based row identifier (RID). Resolving the token is resolving
  the claim.
- Module initialiser primacy: <Module>.cctor runs before Main and
  before most type constructors; protectors live there.
- Decompiler as hypothesis: the C# view is a reconstruction.
  IL, metadata and runtime observation are the evidence.
> [!WARNING]
> Outdated-assumption warning: material written for .NET Framework only (AppDomain-only loading, GAC-centric resolution, caspol and Code Access Security enforcement, BinaryFormatter ubiquity) does not transfer unchanged to .NET Core and .NET 5 and later, where AssemblyLoadContext replaces AppDomain as the isolation unit, there is no GAC for application assemblies, and CAS is not an enforcement boundary. Flag Framework-only guidance as outdated whenever the target is a Core-era binary, and vice versa.
Work proceeds in a fixed order: identify, detect protection,
clean, analyse statically, observe dynamically, then patch only
when patching is the stated goal.

## When to use
Use this skill when any of the following holds true.
| Situation | Typical artefact | First move |
|---|---|---|
| Unknown Windows executable needs triage | .exe or .dll | Check for a CLR header |
| Source-like recovery is requested | Managed assembly | Decompile and map types |
| Licence or integrity check must be understood | Protected application | Locate check in IL |
| Offensive tool behaviour is in question | Sharp-prefixed binary | Map commands and sinks |
| Loader or stealer sample needs unpacking | Obfuscated assembly | Identify protector, clean |
| Embedded configuration is suspected | Assembly with resources | Inventory resources |
| Patch or keygen task is authorised | Managed binary | Work at IL level |
| Plugin or library behaviour is unclear | .dll without entry point | Enumerate exported types |
| Update diff between two builds | Two assembly versions | Compare metadata and IL |
| Incident artefact is a .NET payload | Dropped file | Hash, identify, decompile |

Do not use this skill as the primary route when:
- The binary has no CLR header and no managed metadata streams.
- The target is an IL2CPP build where game logic is native code.
- The target is NativeAOT output with no recoverable IL.
- The question is purely about native imports or shellcode.
In those cases start with general native reverse engineering
and return here only for any managed companion assemblies.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission relied upon, in writing.
Active steps include running the sample, debugging it,
patching it, extracting keys or configurations for reuse,
and contacting any network endpoint the sample references.
Passive reading of a file already lawfully in hand for triage
still requires the target and permission to be noted.
Authorized use only, limited to:
- Binaries the analyst owns or built.
- CTF and training targets provided for that purpose.
- Binaries the owner is engaged to assess under an engagement.
- Malware samples handled inside an isolated analysis environment
  under an incident response or research mandate.
Record the following before proceeding:
| Field | What to record |
|---|---|
| Target | File name, hash, source and version |
| Scope | Static only, dynamic allowed, patching allowed or not |
| Permission | Owner, engagement reference or CTF context |
| Environment | Isolated lab, network posture, snapshot state |
| Exclusions | Systems, accounts or data explicitly out of scope |
| Handling | Sample storage, sharing limits, destruction date |
If any field cannot be recorded, stop and escalate.
Never execute an unknown managed sample on a production host.
Never use recovered credentials against a live service
unless that service and that action are inside the recorded scope.
Never widen scope because the binary references a new target.

## Workflow

```mermaid
flowchart LR
    A["1 · Intake and hashing"] --> B["2 · Managed identification"] --> C["3 · Protection detection"] --> D["4 · Deobfuscation and cleaning"] --> E["5 · Static analysis"] --> F["6 · Dynamic observation"] --> G["7 · Patching, when authorised"] --> H["8 · Reporting and closure"]
```

### Phase 1 - Intake and hashing
1. Record authorization fields from the section above.
2. Hash the sample with SHA-256 and record file size.
3. Preserve a pristine copy; all work happens on copies.
4. Note source, delivery channel and any companion files.
5. Create a case folder structure for notes and exports.
### Phase 2 - Managed identification
1. Inspect the PE headers for the CLR runtime directory.
2. Confirm managed metadata streams are present.
3. Check imports for the managed loader shim.
4. Identify runtime family: Framework, Core, 5+, Mono.
5. Identify architecture and whether the assembly is mixed-mode.
6. Rule out NativeAOT and IL2CPP before committing to this route.
### Phase 3 - Protection detection
1. Scan with an identifier tool for known protectors.
2. Inspect type and member names for renaming patterns.
3. Look for anti-tamper, string encryption and control-flow noise.
4. Check resources for encrypted or compressed blobs.
5. Record protector name, version clues and confidence.
### Phase 4 - Deobfuscation and cleaning
1. Run an automated cleaner matched to the protector.
2. Keep the cleaner output as a separate artefact.
3. Compare cleaned output against the original.
4. Manually resolve anything the cleaner missed.
5. Extract or emulate string decryptors where cleaning failed.
6. Repeat detection on the cleaned file to confirm progress.
### Phase 5 - Static analysis
1. Load the cleaned assembly in a decompiler.
2. Map the entry point and module initialiser.
3. Enumerate types by namespace and role.
4. Trace from entry point to the behaviour under question.
5. Read critical methods in IL, not only in C#.
6. Follow string, configuration and resource references.
7. Record call chains for every claimed behaviour.
### Phase 6 - Dynamic observation
1. Snapshot the isolated environment before execution.
2. Attach a managed debugger or launch under it.
3. Break on the methods identified statically.
4. Capture decrypted strings, configuration and arguments.
5. Observe file, registry, process and network activity.
6. Compare observed behaviour with static predictions.
### Phase 7 - Patching, when authorised
1. State the exact behavioural change required.
2. Prefer the smallest possible IL edit.
3. Save the patched module under a new name.
4. Re-run identification and basic load checks.
5. Test the patched behaviour against the goal.
6. Record a diff of every changed instruction.
### Worked walkthrough - ConfuserEx-protected loader, end to end
The following walkthrough is a composite of the documented
ConfuserEx analysis pattern reported by Unit 42 for a stealer
loader and by practitioner deobfuscation guides; names are
genericised and every step uses only the phases above.
| Step | Action | Observation that decides the next step |
|---|---|---|
| 1 | Hash and copy the sample; record scope | Pristine copy preserved; work copy only |
| 2 | Check CLR header and metadata root | Managed confirmed; runtime string shows Framework era |
| 3 | Scan strings for the watermark attribute | ConfusedByAttribute present: ConfuserEx family |
| 4 | Open in dnSpyEx; read <Module>.cctor first | First call enters a large initialiser: anti-tamper suspected |
| 5 | Inspect a business method body on disk | Body bytes are garbage: method bodies encrypted at rest |
| 6 | Break after the first cctor call under the debugger | Bodies decrypted in memory after the call returns |
| 7 | Open the module from memory (Modules window) | Decrypted module available as a separate artefact |
| 8 | Save the in-memory module; re-run detection | Anti-tamper layer removed; string layer still present |
| 9 | Run a ConfuserEx-aware cleaner fork on the saved copy | Proxies inlined in part; constants still encoded |
| 10 | Locate the string decryptor by its repeated call sites | One helper, many ldstr-replacement call sites |
| 11 | Invoke or emulate the helper over all call sites | Plaintext URL and mutex strings recovered with proof |
| 12 | Reconstruct flattened methods from the switch dispatcher | State variable plus dispatcher loop identified per method |
| 13 | Trace entry point to the recovered URL string | Loader path: entry, config build, download, reflective load |
| 14 | Verify three behaviours in IL on the cleaned file | Call chain, token targets and constants all resolve |
| 15 | Report in Evidence, Finding, Path form | Protector artefacts separated from loader logic |
Lessons the walkthrough enforces:
- Anti-tamper is handled before strings, and strings before flow;
  reversing the order wastes effort on encrypted bytes.
- The dump point is defined by the protector, not by habit:
  after the initialiser call that performs decryption.
- A cleaner is a step, not a verdict; steps 9 to 14 still apply.
### Phase 8 - Reporting and closure
1. Assemble evidence using the Evidence, Finding, Path structure.
2. Separate confirmed behaviour from inference.
3. List unresolved questions and what would resolve them.
4. Package hashes, exports and patch diffs.
5. Clean up samples according to the handling record.

## Techniques
### Managed identification signals
| Signal | Where it appears | Reliability | Notes |
|---|---|---|---|
| CLR data directory non-zero | PE optional header | High | Absent in NativeAOT |
| Metadata streams present | Metadata root | High | Strings, US, Blob, GUID heaps |
| Managed loader import | Import table | Medium | Shim name varies by era |
| Cor flags in CLR header | CLR header | High | Shows IL-only vs mixed-mode |
| Strong name flag | CLR header | Low | Presence proves little |
| Runtime version string | Metadata root | Medium | v2, v4 or Core flavour |
| Assembly references | Assembly table | High | Framework vs Core libraries |
| Entry point token | CLR header | Medium | MethodDef token, not RVA style |
Edge cases:
- Mixed-mode assemblies contain both IL and native code.
- Single-file published apps bundle many assemblies in one exe.
- ReadyToRun images contain both IL and precompiled native code.
- A native launcher may extract and load a managed payload at runtime.
### Decompiler views and when each lies
| View | Best for | Known distortion | Mitigation |
|---|---|---|---|
| C# decompilation | Fast browsing | Async state machines flattened | Read IL for async logic |
| IL disassembly | Ground truth | Verbose, slow to read | Use for checks and patches |
| High-level tree | Type overview | Hides compiler-generated types | Expand generated types |
| Metadata tables | Token resolution | Raw and unlabelled | Cross-check in decompiler |
| Resource view | Embedded data | Binary blobs shown as hex | Export and inspect separately |
Compiler-generated code needs special care:
| Pattern | C# appearance | IL reality |
|---|---|---|
| async and await | Linear-looking method | State machine type with MoveNext |
| yield return | Iterator method | Separate state machine class |
| Lambda | Inline delegate | Cached delegate field and method |
| LINQ query | Fluent chain | Many generated calls, same semantics |
| String interpolation | Concatenation | Format call with object array |
| Property | Field-like access | get and set methods |
| Event | Field-like declaration | add and remove methods |
| Using statement | Simple block | try and finally with Dispose |
### Obfuscator recognition
| Protector family | Name pattern | String behaviour | Control flow |
|---|---|---|---|
| ConfuserEx lineage | Short random names | Encrypted, decrypted in helper | Flattened, switch-heavy |
| Reactor style | Meaningless identifiers | Encrypted resources | Necrobit-style hidden bodies |
| SmartAssembly style | Numeric or unicode names | Encoded in resource | Moderate, proxy calls |
| Babel style | Stripped or scrambled | Encrypted method bodies | Moderate flattening |
| Eazfuscator style | Symbol-heavy names | Encrypted strings | Virtualisation in paid tiers |
| Generic renamer | a, b, c style names | Plain strings remain | Unchanged flow |
| Custom in-house | Mixed patterns | Custom decrypt routine | Varies widely |
Recognition steps:
1. Sample twenty type names and classify the pattern.
2. Search for a repeated string-decryption helper signature.
3. Check whether method bodies exist or are encrypted stubs.
4. Look for anti-tamper checks comparing hashes at startup.
5. Check the module initialiser for early protector code.
6. Note proxy methods that forward every real call.
### Deobfuscation strategies
| Problem | Strategy | Risk | Verification |
|---|---|---|---|
| Renamed symbols | Rename from usage and strings | Wrong guesses propagate | Mark inferred names clearly |
| Encrypted strings | Run or emulate decryptor | Anti-tamper may trigger | Compare many decrypted values |
| Flattened flow | Reconstruct basic blocks | Misordered branches | Test against dynamic trace |
| Proxy calls | Inline the forwarded target | Generic proxies mislead | Check each proxy body |
| Encrypted bodies | Dump after runtime decryption | Dump may be incomplete | Verify method tokens resolve |
| Packed resources | Decompress resource stream | Nested packing layers | Hash inner payloads |
| Anti-tamper | Neutralise check in IL | Breaks strong-name checks | Test load after each edit |
| Junk methods | Prune unreachable types | Shared helpers removed | Re-run reachability check |
Rules that keep cleaning honest:
- Never analyse only the cleaned file; keep the original beside it.
- A cleaner success message is not proof the output is correct.
- Verify at least three known behaviours survive cleaning.
- If cleaning changes constants, treat the output as suspect.
### IL reading essentials
| Instruction family | Meaning | Analyst note |
|---|---|---|
| ldc | Load constant | Licence limits and flags live here |
| ldstr | Load string literal | Follow to string heap entry |
| call | Direct method call | Resolve token to target method |
| callvirt | Virtual dispatch | Target depends on runtime type |
| newobj | Construct object | Constructor may hide initialisation |
| br and brtrue | Branch | Map both targets before concluding |
| switch | Jump table | Common in flattened control flow |
| ldfld and stfld | Field access | Track state across methods |
| box and unbox | Value type conversion | Common in generated code |
| throw and rethrow | Exception flow | Protectors hide paths in handlers |
| ret | Return | Check every return in a check method |
| nop | No operation | Patch residue or deliberate padding |
| ldftn | Load function pointer | Delegate and callback creation |
Reading a check method correctly:
1. List every branch and its condition inputs.
2. List every return value and the path reaching it.
3. Identify constants compared against user-controlled input.
4. Note exception paths; a throw is also an outcome.
5. Confirm the caller actually uses the return value.
### IL patching patterns
| Goal | Patch pattern | Side effect to check |
|---|---|---|
| Force a check to pass | Return true constant early | Callers may expect side effects |
| Remove a check call | Replace call with expected value | Stack balance must be preserved |
| Change a limit | Edit the loaded constant | Other uses of same constant |
| Disable a timer | Short-circuit the comparison | Time logic elsewhere may depend |
| Reveal hidden menu | Flip the visibility condition | Resource loading for that path |
| Bypass expiry | Fix the date comparison result | Signed data may fail validation |
| Remove phone-home | Replace sink with no-op | Error handling may loop |
| Extract algorithm | No patch; copy IL logic | Reimplement and test vectors |
Patching discipline:
- Edit IL, not decompiled C#, whenever the tool allows it.
- Preserve evaluation stack balance on every edited path.
- Save to a new file; never overwrite the only copy.
- Record before and after IL for every change.
- A patched assembly that fails to load proves nothing.
### Assembly loading and reflection
| Behaviour | How it appears | Why it matters |
|---|---|---|
| Load from byte array | Assembly load with byte[] | Payload never touches disk |
| Load from path | LoadFile or LoadFrom | Plugin and dropper behaviour |
| Reflection invoke | MethodInfo Invoke | Hides true call graph |
| Dynamic type creation | Reflection Emit | Runtime-generated code |
| Assembly resolve handler | Resolve event subscription | Loads dependencies from resources |
| Plugin scanning | Directory enumeration plus load | Extensibility or persistence |
| Late-bound COM | Type from ProgID | Bridges to native components |
| Deserialisation load | Type names in data | Gadget and injection risk |
Questions to answer for every reflective load:
- Where do the loaded bytes come from?
- Is the loaded assembly verified, signed or hashed?
- Which types and methods are invoked, with what arguments?
- Does the loaded code gain the host's privileges and network access?
- Is the load conditional on environment or arguments?
### Resources and embedded payloads
| Resource kind | Typical content | Inspection move |
|---|---|---|
| Manifest resource | Config, scripts, blobs | Export and file-type the blob |
| Embedded assembly | Dependency or payload | Extract and analyse as its own case |
| Compressed stream | Packed second stage | Identify compression, decompress |
| Encrypted blob | Configuration or C2 data | Find the reader method and key |
| Satellite resource | Localised strings | Usually benign, still inventory |
| XAML or BAML | UI definitions | Reveals hidden windows and flows |
| Certificate blob | Signing or pinning data | Note thumbprints, not trust |
| Native library | Mixed-mode or PInvoke helper | Analyse natively as well |
Resource workflow:
1. Inventory every resource with name, size and entropy.
2. High entropy plus a small reader method suggests encryption.
3. Trace the code that requests each resource by name.
4. Extract configuration only after the reader logic is understood.
5. Treat embedded assemblies as separate samples with own hashes.
### Configuration and crypto patterns
| Pattern | Typical shape | Analyst action |
|---|---|---|
| Hard-coded config | Static fields or constants | Extract and cite the method |
| Encrypted config | Blob plus decrypt helper | Capture plaintext dynamically |
| AES with static key | Key and IV in fields | Record algorithm, mode, key source |
| DPAPI protected data | ProtectedData calls | Note scope: user or machine |
| Custom XOR | Loop over bytes with key | Reimplement and test on sample |
| Obfuscated strings | Decrypt on each access | Hook or emulate the helper |
| Split configuration | Part local, part remote | Document both halves |
| Environment-derived key | Machine or user based seed | Note portability limits |
Never report a key without stating where it came from
and which data it was proven to decrypt.
### Sharp-style tool analysis
| Analysis axis | What to map | Evidence needed |
|---|---|---|
| Command surface | Every verb and argument | Help output plus code paths |
| Authentication use | Ticket, hash or password handling | Code path per auth mode |
| Output format | Console, file or structured data | Sample output handling notes |
| Privilege need | Token or account requirements | Checks before privileged calls |
| Network behaviour | Protocols and targets contacted | Dynamic trace in the lab |
| Library reuse | Shared internal libraries | Assembly references and types |
| Detection surface | Distinctive strings and services | Strings, service names, logs |
| Safety controls | Confirmation prompts, throttling | Code paths that gate actions |
Treat these tools as dual-use: describe capability precisely,
avoid operational instructions against third-party systems,
and keep testing inside the recorded lab scope.
### .NET-specific protections beyond obfuscation
| Protection | Mechanism | Analyst response |
|---|---|---|
| Strong naming | Identity and tamper evidence | Note it; it is not encryption |
| Authenticode signing | Publisher signature on PE | Verify, record signer |
| Anti-debug | Debugger checks in managed code | Locate check, observe effect |
| Anti-tamper | Hash of method bodies at runtime | Patch order matters |
| Virtualisation | Methods converted to bytecode VM | Focus on entry, data and VM handlers |
| Native wrapper | Managed payload inside native shell | Unpack natively first |
| Single-file bundling | Assemblies compressed in host | Extract bundle contents |
| ReadyToRun | Ahead-of-time native images | Fall back to IL where present |
| Code access checks | Runtime permission demands | Mostly legacy; note if present |
| Integrity via config | Hashes stored in config files | Compare with computed values |

### Metadata tables in depth (ECMA-335)
The metadata is a small relational database defined by ECMA-335.
Tables hold fixed-schema rows; heaps hold variable-length data;
coded indexes let one column point at several possible tables.
| Table | ID (hex) | One row per | Analyst use |
|---|---|---|---|
| Module | 0x00 | Module in the file | Module name, MVID (GUID heap index) |
| TypeRef | 0x01 | Referenced external type | Import surface; what the code expects |
| TypeDef | 0x02 | Type defined here | Type inventory; FieldList and MethodList runs |
| Field | 0x04 | Field definition | State layout; literal fields hold constants |
| MethodDef | 0x06 | Method defined here | RVA to body, signature blob, flags |
| Param | 0x08 | Parameter | Names and marshal info for MethodDef rows |
| InterfaceImpl | 0x09 | Interface implementation | Interface map for a TypeDef |
| MemberRef | 0x0A | Referenced external member | Call targets in other assemblies |
| Constant | 0x0B | Compile-time constant | Licence limits, flags, default values |
| CustomAttribute | 0x0C | Attribute instance | Watermarks, obfuscator attributes, config hints |
| StandAloneSig | 0x11 | Standalone signature | Local variable signatures; calli signatures |
| Event | 0x14 | Event definition | add/remove method linkage |
| Property | 0x17 | Property definition | get/set method linkage |
| ModuleRef | 0x1A | Referenced module | P/Invoke module names (for example kernel32) |
| TypeSpec | 0x1B | Generic instantiation | Constructed generic types used by IL |
| Assembly | 0x20 | The assembly itself | Identity: name, version, culture, public key |
| AssemblyRef | 0x23 | Referenced assembly | Dependency list with expected versions |
| ManifestResource | 0x28 | Embedded resource | Resource inventory with offsets into the resource blob |
| GenericParam | 0x2A | Generic parameter | Constraints on generic types and methods |
| MethodSpec | 0x2B | Generic method instantiation | Constructed generic method call targets |
Reading rules that prevent table-level errors:
- FieldList and MethodList on a TypeDef row are run-encoded:
  the members of a type run from its list value up to, but not
  including, the next TypeDef row list value; the last type
  runs to the end of the target table.
- A coded index packs a table tag in its low bits and a RID
  in the remaining bits; the tag width depends on the coded
  index kind (for example TypeDefOrRef, HasConstant, MemberRefParent).
- The Assembly table has at most one row in a manifest module;
  multi-module assemblies add File and ExportedType rows.
- A zero RVA on a MethodDef row means no body in this module:
  abstract, interface, P/Invoke (ImplMap row), or runtime-provided.
### Heaps and streams
| Stream | Contents | Analyst note |
|---|---|---|
| #Strings | UTF-8 names: types, members, namespaces | Renaming rewrites this heap; offsets are byte offsets |
| #US | UTF-16 user string literals (ldstr targets) | String encryption replaces or bypasses these entries |
| #Blob | Signatures, attribute values, constants | Method signatures and local signatures live here |
| #GUID | 16-byte GUIDs, including the module MVID | MVID changes per build; useful for build correlation |
| #~ | Optimised (hot) tables stream | Normal stream in shipped assemblies |
| #- | Unoptimised stream | Seen in edit-and-continue and some tool output |
| #Pdb | Portable PDB stream (embedded) | Embedded debug info; check before assuming no symbols |
Stream-level checks:
1. An unusually small #US heap with many string-like call sites
   suggests strings moved to resources or a decryptor.
2. Extra non-standard streams (a named stream outside the set
   above) are a protector fingerprint; virtualisers add their own.
3. Heap size fields in the stream header explain many off-by-one
   index-width puzzles when comparing two tools output.
### Token system mastery
A metadata token is a 4-byte value: the high byte is the table
identifier and the low three bytes are the 1-based RID.
| Token prefix | Table | Example reading |
|---|---|---|
| 0x01 | TypeRef | Referenced type, row = low 24 bits |
| 0x02 | TypeDef | Defined type, row = low 24 bits |
| 0x04 | FieldDef (Field table) | Defined field |
| 0x06 | MethodDef | Defined method; the entry point token uses this form |
| 0x0A | MemberRef | Referenced field or method in another assembly |
| 0x0B | Signature (standalone context) | Used by calli through a StandAloneSig row |
| 0x1B | TypeSpec | Generic type instantiation |
| 0x2B | MethodSpec | Generic method instantiation |
| 0x70 | String (#US heap offset, not a table) | ldstr operand: offset into #US, not a RID |
Token discipline in practice:
- RID 0 is never a valid row; a token ending in 000000 is a null
  reference for that table (used for example for a null Extends).
- The same numeric RID in different tables is unrelated data;
  always quote tokens with their table: MethodDef 0x06000012.
- Generic instantiations hide the real target one level down:
  resolve MethodSpec to its underlying MemberRef or MethodDef,
  and TypeSpec to its underlying type, before concluding.
- de4dot-class cleaners and dnlib-based editors must remap
  tokens when they rebuild tables; a patch recorded by token
  is valid only for the exact file build it was taken from.
- Runtime tokens (RuntimeTypeHandle and friends) are resolved
  by ldtoken at runtime; the static token still names the row.
Worked token example: a call instruction whose operand reads
0x0A000011 resolves to MemberRef row 0x11 (17 decimal). The
MemberRef row gives a class coded index (often a TypeRef such
as a framework type), a name in #Strings, and a signature blob
in #Blob. The claim "calls framework method X" is proven only
when all three parts have been read, not from the C# view alone.
### IL disassembly reading mastery
IL is a stack machine with typed opcodes defined by ECMA-335.
Mastery is pattern recognition over the following groups.
| Group | Opcodes | Reading habit |
|---|---|---|
| Constants | ldc.i4, ldc.i4.s, ldc.i4.0 to ldc.i4.8, ldc.i8, ldc.r4, ldc.r8, ldnull, ldstr | Note the exact value; short forms hide in plain sight |
| Load and store | ldarg, starg, ldloc, stloc, ldind, stind, dup, pop | Track stack depth across every branch merge |
| Object model | newobj, newarr, ldlen, ldelem, stelem, castclass, isinst, box, unbox, ldfld, stfld, ldsfld, stsfld | isinst yields null on failure; castclass throws |
| Calls | call, callvirt, calli, jmp, ldftn, ldvirtftn | callvirt inserts a null check; call does not |
| Control | br, brtrue, brfalse, beq, bge, blt, switch, ret, throw, rethrow, leave, endfinally | leave clears the stack; br does not |
| Prefixes | volatile., unaligned., tail., constrained., readonly., no. | Prefixes change semantics; decompilers may drop them |
| Exceptions | try, catch, finally, filter blocks in the EH clause table | Method body header points to the EH sections |
Method body structure the analyst must be able to parse:
- Tiny versus fat header: the fat header carries max stack,
  local signature token, and flags for extra data sections.
- Local signature: a StandAloneSig blob listing local types;
  renamed locals in the C# view come from PDBs, not metadata.
- Exception-handling clauses: each clause records try range,
  handler range, handler kind (catch, finally, filter, fault)
  and the catch type token where applicable. Protectors hide
  real paths inside handlers; a method read without its EH
  table is a partial read.
- Branch target arithmetic: short branches are signed 8-bit
  deltas, long branches signed 32-bit, both relative to the
  end of the branch instruction. Hand-verifying one flattened
  dispatcher requires this arithmetic, not guesswork.
Common IL idioms and their source-level meaning:
| IL idiom | Meaning | Trap |
|---|---|---|
| ldtoken, GetTypeFromHandle | Reflection over a named type | Target is the token, not a string |
| ldstr plus call to a helper with an int | Encoded string or resource key | The int is an index or key, not text |
| switch on a single local, many cases | Flattened dispatcher OR a real switch statement | Check whether cases rejoin a dispatcher loop |
| callvirt on an interface token | Interface dispatch | Implementation chosen at runtime |
| ldftn plus newobj of a delegate type | Delegate creation | The real callback is the ldftn target |
| brtrue on a call result stored once | Single-evaluation check | Find the storing call, not the branch |
| leave to a single exit block | Compiler-structured method exit | Protector code often breaks this shape |
### dnSpyEx debugger workflows
dnSpyEx is the maintained fork of dnSpy; it combines a decompiler
(using the ILSpy engine), a managed debugger and an assembly
editor in one interface. The original dnSpy project is archived;
treat dnSpy-only instructions as outdated and use dnSpyEx.
| Workflow | Steps in outline | What it proves |
|---|---|---|
| Break on method entry | Set breakpoint in C# or IL view, start debugging (F5) | Arguments and locals at the real call |
| Conditional breakpoint | Add a condition expression to the breakpoint | Behaviour for one input value among many |
| Tracepoint | Log a message instead of pausing | Call order and frequency without stopping |
| Exception breakpoint | Break on thrown or first-chance exceptions | Protector anti-debug throws and hidden error paths |
| Modules window dump | After decryption, open module from memory | Clean artefact for static follow-up |
| Hex and memory inspection | Inspect byte arrays in the debugger windows | Decrypted buffers, keys and downloaded payloads |
| IL stepping | Switch the method to IL view and step by instruction | Exact branch taken where C# view merges paths |
| Edit and continue caution | Edit method in the editor, save as new file | Editor saves are patches; record them as such |
Debugger discipline:
- Match bitness: use the dnSpyEx build matching the target
  architecture, or breakpoints and attach can silently fail.
- Dynamic methods (Reflection Emit) cannot be debugged in the
  CLR; route Emit-generated code to logging or dumping instead.
- Breakpoints bind by method token and IL offset; after any
  cleaning step, re-bind breakpoints on the new file build.
- The Analyze window (used-by and uses views) is the fastest
  honest call-graph check before trusting a decompiled caller list.
- Attach versus launch matters: launch under the debugger to
  catch module-initialiser behaviour; attach misses early code.
Worked debugger example: to recover a string table, set a
breakpoint on the return of the suspected decryptor helper,
add a tracepoint that logs the return value, run to exit, and
harvest the log. Every recovered string is then proven by a
runtime observation, not by reimplementing the cipher blind.
### ILSpy and ilspycmd workflows
| Capability | ILSpy GUI | ilspycmd (command line) | Analyst note |
|---|---|---|---|
| Decompile to C# | Interactive | Batch project export | Same engine; output should agree |
| IL view | Per method | IL output mode | Use for verification, not browsing |
| Search | Full-text and symbol search | Scripted over exported projects | Export, then search with text tools |
| PDB generation | Supported | Supported | Generated PDBs aid debugger binding |
| Plugin and resolver control | Assembly resolution settings | Reference path options | Unresolved references distort output |
Decompiler disagreement protocol: when dnSpyEx and ILSpy
disagree on a method, trust neither C# view; read the IL in
both, check the token targets, and record which view was wrong
and why (state machine, EH region and generic instantiation
are the three most common causes).
### Deobfuscation by protection family - name obfuscation
Name obfuscation renames types, methods, fields, parameters and
resources to meaningless, unicode, non-printable or colliding
identifiers. The original names are not stored in the output
(except where attributes or serialization contracts leak them),
so renaming can never be fully reversed, only re-annotated.
| Signal | Likely scheme | Analyst procedure |
|---|---|---|
| Single letters and counters | Sequential renamer | Rename by role as types are understood |
| Non-printable or RTL unicode names | Aggressive renamer (ConfuserEx class) | Normalise display; rename early to stay oriented |
| Names identical across scopes | Overload-colliding renamer | Always qualify by declaring type and signature |
| Meaningful strings left in attributes | Partial renaming | Mine attributes, resources and XAML for real names |
| Compiler-generated names mangled too | Deep renaming | Rebuild generated-type roles from IL shape |
Procedure:
1. Export the type list and sort by size and reference count;
   heavily referenced small types are usually helpers.
2. Rename infrastructure first (decryptors, proxies, VM code),
   then entry-point types, then data holders.
3. Mark every analyst-assigned name as inferred in notes;
   never present an inferred name as the original.
4. Use string x-refs and call graphs, not name similarity,
   to group renamed types into functional clusters.
### Deobfuscation by protection family - string encryption
String encryption replaces ldstr literals with encoded blobs,
resource entries or integer keys plus a runtime decryptor.
Documented shapes include ConfuserEx constants protection,
SmartAssembly string encoding in resources, Eazfuscator string
encryption, and .NET Reactor string encryption.
| Shape | Where plaintext appears | Preferred recovery |
|---|---|---|
| Helper call with int key | Return value of the helper | Invoke helper for every key; log returns |
| Helper call with byte array | Decoded UTF-8 or UTF-16 buffer | Emulate the helper over extracted blobs |
| Encrypted resource stream | After resource decryption at startup | Break after resource decrypt; dump plaintext |
| Encoded #US replacement | On first access per string | Force access paths under the debugger |
| Per-string unique key derivation | After key schedule runs | Capture post-derivation buffers in memory |
Procedure:
1. Find the helper by call-site frequency, not by name.
2. Classify its inputs (int, byte array, string) and output.
3. Choose static emulation when the helper is pure; choose
   dynamic invocation when it reads module state or keys.
4. Recover the full set, not a sample; partial recovery hides
   the one string that changes the verdict (usually a URL).
5. Record for each recovered string: call site token, helper
   token, input value and recovered plaintext.
Failure modes: anti-tamper may corrupt output when the file
is modified, so invoke the helper in the original file under
the debugger before invoking it in a cleaned copy.
### Deobfuscation by protection family - control-flow obfuscation
Control-flow protection rewrites method structure: flattening
into a dispatcher loop with a state variable, opaque predicates,
bogus branches, proxy calls and junk blocks.
| Pattern | Recognition | Deflattening move |
|---|---|---|
| Dispatcher switch loop | One switch dominates the method; a local is the state | Map state values to blocks; rebuild edges |
| Opaque predicate | Branch condition on a computation that is constant in effect | Evaluate the predicate; prune the dead side |
| Proxy method flood | Tiny methods that forward one call each | Inline the forward target at each call site |
| Junk and dead blocks | Blocks unreachable from any state value | Reachability sweep from the entry state |
| EH-region flattening | Dispatcher spans try and handler ranges | Treat EH clauses as edges; expect partial recovery |
Procedure:
1. Draw the block graph from IL; do not decompile first.
2. Identify the state variable and every assignment to it.
3. Build the state-to-block table from the switch cases.
4. Rebuild edges: fall-through, conditional state writes,
   and loop-backs to the dispatcher.
5. Validate against a dynamic trace of one execution;
   a rebuilt graph that the trace contradicts is wrong.
Documented tooling behaviour: de4dot-cex (a de4dot fork) adds
ConfuserEx control-flow handling; general de4dot performs CFG
cleanup for several classic obfuscators. Neither guarantees
recovery inside exception regions; report residuals honestly.
### Deobfuscation by protection family - anti-tamper and anti-debug
Anti-tamper encrypts or hashes method bodies and verifies them
at runtime, typically from the module initialiser. ConfuserEx
anti-tamper decrypts method bodies in <Module>.cctor before the
entry point runs (documented by Unit 42 in stealer analysis).
Anti-debug checks query debugger presence and timing;
anti-dump measures frustrate memory dumping of decrypted code.
| Check class | Typical mechanism (managed layer) | Analyst response |
|---|---|---|
| Body encryption | Bodies stored encrypted; decrypted at startup | Dump after initialiser decryption; save module from memory |
| Hash verification | Initialiser hashes body bytes and compares | Remove or satisfy the check before any IL edit |
| Debugger presence | Managed debugger and environment checks | Locate the check in the initialiser; observe, then neutralise in a copy |
| Timing checks | Elapsed-time comparisons around calls | Single-step sparingly; prefer tracepoints |
| Header tampering | Corrupted or misleading header fields | Repair headers in a copy with a metadata editor |
Procedure and patch-order rule: anti-tamper is always handled
first. Any IL patch applied before the tamper check is removed
or satisfied will either fail to load or run corrupted bodies,
and the failure will look like analyst error rather than
protection. Record the tamper mechanism explicitly: what is
hashed or encrypted, where the key or hash lives, and which
initialiser call performs the verification or decryption.
### Deobfuscation by protection family - virtualization
Virtualization (ConfuserEx KoiVM lineage, Eazfuscator VM tiers,
Agile.NET and .NET Reactor virtualization options in vendor
material) translates selected methods into bytecode for a
custom virtual machine embedded in the assembly. The original
IL for those methods is gone; a dispatcher interprets the VM
bytecode stream instead.
| Signal | Meaning | Analyst move |
|---|---|---|
| No readable IL in key methods | Method body is VM data plus a stub | Stop reading IL; identify the VM |
| A large dispatcher with a handler table | VM interpreter core | Map handlers to VM opcodes |
| A named extra stream or blob | VM bytecode store (KoiVM uses a dedicated stream) | Extract and decode the stream format |
| Helper runtime types with no other role | VM runtime | Analyse the runtime as the program |
Recovery options, in honest order of cost:
1. Dynamic observation: the VM still computes real values;
   breakpoints outside the virtualised method recover inputs,
   outputs and side effects without devirtualization.
2. Handler mapping: document each handler semantics from the
   interpreter; this is slow but produces a reusable decoder.
3. Dedicated devirtualizers where they exist for the exact VM
   (OldRod for KoiVM is the documented public example);
   verify any lifted IL against dynamic traces.
4. Partial analysis: report the virtualised method as a black
   box with proven inputs, outputs and effects, and say so.
Never claim a virtualised method was decompiled when only its
wrapper was read. State coverage per method: lifted, traced,
or unexamined.
### Sharp-style tool catalogue analysis
Sharp-prefixed tools are C# reimplementations of offensive
capabilities, largely from the GhostPack collection and the
BloodHound project, designed to run in memory via reflective
loading hosts such as Cobalt Strike execute-assembly
(Cobalt Strike is ATT&CK Software S0154).
| Tool | Documented purpose | Primary ATT&CK techniques (documented use) |
|---|---|---|
| SharpHound | BloodHound ingestor: collects AD objects, sessions, ACLs, trusts via LDAP and native APIs | T1087.002, T1069.002, T1018, T1482, T1106 (via BloodHound S0521) |
| Rubeus (S1071) | Raw Kerberos interaction: roasting, ticket forging, pass-the-ticket | T1558.003 Kerberoasting, T1558.004 AS-REP roasting, T1558.001 Golden Ticket, T1550.003 Pass the Ticket |
| Seatbelt | Host situational-awareness survey: AV, patches, credentials stores, policies | T1082 System Information Discovery, T1518 Software Discovery, T1003-adjacent credential-store checks |
| SharpDPAPI | DPAPI operations ported from Mimikatz concepts: masterkeys, vault, browser data | T1003 OS Credential Dumping family, T1555 Credentials from Password Stores |
| SharpChrome | Chrome and Chromium credential and cookie decryption (DPAPI-based) | T1555.003 Credentials from Web Browsers |
| Certify | AD Certificate Services enumeration and abuse | T1649 Steal or Forge Authentication Certificates (documented AD CS abuse class) |
| SharpUp | Windows privilege-escalation vector enumeration (PowerUp lineage) | T1548 Abuse Elevation Control Mechanism (check class) |
| SharpView | PowerView-style AD enumeration in C# | T1087.002, T1069.002, T1018 (discovery class) |
| SafetyKatz | LSASS dumping via a modified Mimikatz payload (Mimikatz is S0002) | T1003.001 LSASS Memory |
| SharpWMI / SharpMove class | Remote execution via WMI, DCOM or service control | T1047 WMI, T1021.003 DCOM, T1569.002 Service Execution (class) |
Analyst procedure per Sharp tool sample:
1. Confirm the tool identity from metadata and strings, not
   from the file name; renamed copies are the norm in incidents.
2. Enumerate the command surface from the argument parser in IL;
   the help text is data, the parser is evidence.
3. Map each command to its sink APIs (LDAP, LSA, DPAPI, SCM,
   WMI) by resolving MemberRef tokens, not by C# view search.
4. Record the .NET Framework target version; GhostPack-era tools
   target Framework, which constrains the loading host.
5. Note in-memory execution artefacts: these tools are built
   to be loaded by execute-assembly style hosts, so absence on
   disk is expected and proves nothing.
### Reflective loading and Assembly.Load variants in depth
| API or mechanism | Era | Behaviour | Analysis question |
|---|---|---|---|
| Assembly.Load(string) | All | Loads by display name via the default context | Which probing paths and versions satisfy it? |
| Assembly.Load(byte[]) | Framework and Core | Loads from memory into the default context; bytes never touch disk | Where were the bytes built or decrypted? |
| Assembly.LoadFrom(path) | All | Loads from a path with its own load-from context semantics | Which dependencies resolve beside that path? |
| Assembly.LoadFile(path) | All | Loads the exact file; no dependency resolution by default | What breaks or loads twice as a result? |
| Assembly.ReflectionOnlyLoad (Framework) | Framework only; not supported on .NET Core | Metadata-only load for inspection | Framework-only API: flag Core guidance using it as outdated |
| AppDomain.Load and CreateDomain | Framework (remoting-era isolation) | Loads into an AppDomain; Core supports only the default domain | Which domain executes the payload? |
| AssemblyLoadContext.LoadFromAssemblyPath | Core and 5+ | Loads into a chosen (possibly collectible) context | Is the context collectible; can it unload? |
| AssemblyLoadContext.Resolving event | Core and 5+ | Custom resolution callback per context | What does the handler supply and from where? |
| AppDomain.AssemblyResolve event | Framework and Core (default context) | Fallback resolution for the default context | The Costura-style embedded-assembly hook |
| AssemblyDependencyResolver | Core and 5+ | Resolves dependencies from a .deps.json | Which component path anchors resolution? |
| MethodInfo.Invoke / Activator.CreateInstance | All | Late-bound execution of loaded code | Which type and method, with what arguments? |
| Reflection Emit (AssemblyBuilder) | Framework full; Core via run-only support limits | Generates IL at runtime | Generated code cannot be debugged; dump or log it |
Detection-relevant facts for defenders: every load above enters
the runtime through documented loader paths, so assembly-load
telemetry (CLR ETW events and host logs) can record the loading
context, the assembly identity and often the load trigger.
In-memory byte-array loads are the exception that limits
file-based detection, which is why defenders pair load events
with process and network telemetry.
### Resources and embedded assemblies - Costura.Fody pattern
Costura is a Fody add-in that embeds Copy Local dependency
assemblies as compressed manifest resources and injects a
module initialiser that resolves them at runtime.
| Artefact | Documented pattern | Analyst action |
|---|---|---|
| Resource names | costura.<assembly>.dll.compressed (lowercase, with .compressed suffix when compression is on) | List resources; the name alone identifies the pattern |
| Symbol resources | Matching .pdb.compressed resources when PDB embedding is enabled | Extract alongside the DLL for debugger binding |
| Loader injection | Injected initialiser subscribes to AppDomain.AssemblyResolve (Framework) or AssemblyLoadContext.Resolving (.NET 6 and later builds) | Read the injected type in the module initialiser chain |
| Decompression | DEFLATE decompression of the resource stream before Assembly.Load(byte[]) | Extract, decompress, hash each inner assembly |
| Configuration | FodyWeavers.xml in the source project (not shipped) | Infer configuration from resource set: which assemblies were embedded, which were excluded |
Analyst procedure for any embedded-assembly pattern
(Costura, SmartAssembly embedding, Reactor merging, or manual):
1. Inventory resources with sizes; embedded assemblies have
   PE-sized, high-entropy (if compressed) blobs.
2. Identify the resolver handler and read it in IL.
3. Extract every inner assembly to its own case artefact with
   its own hash; analyse the payload, not the container.
4. Check for native embedded libraries: Costura-style loaders
   also extract native DLLs to disk at runtime in some
   configurations, which changes the on-disk artefact story.
5. Distinguish dependency embedding (benign, common in
   legitimate single-file distribution) from payload embedding
   by analysing the inner assembly, never by pattern alone.
### Single-file publishing (.NET Core and .NET 5+) analysis
Microsoft documents single-file deployment (PublishSingleFile)
as bundling application-dependent files into one executable,
for framework-dependent and self-contained apps alike, and
combinable with ReadyToRun and trimming.
| Property | Documented behaviour | Analyst consequence |
|---|---|---|
| Bundle format | A native apphost executable with a bundle header listing embedded files and offsets | The .exe itself has no CLR header; do not declare it non-.NET |
| Managed extraction | Managed DLLs are loaded from memory without extraction to disk in current runtimes | Memory or bundle parsing, not temp-folder hunting, is the route |
| Native libraries | Native binaries may be extracted to disk at runtime depending on version and settings | Check extraction directories only as a secondary source |
| Excluded files | Files can be excluded from embedding and ship beside the exe | Inventory the folder, not only the bundle |
| Runtime files inside | .runtimeconfig.json and .deps.json are included in the bundle | Extract them first: they name the runtime and dependencies |
Procedure:
1. Confirm the bundle by its header signature and file list
   with a bundle-aware tool before assuming packing.
2. Extract all embedded assemblies with a bundle extractor
   or a current ILSpy or dnSpyEx build that opens bundles.
3. Hash and triage each extracted assembly as its own case.
4. Record the publishing properties you can prove (single-file,
   self-contained, trimmed, ReadyToRun) from bundle contents,
   not from file size guesses.
Outdated guidance warning: .NET Core 3.x-era single-file apps
extracted managed assemblies to a temp directory at startup;
current runtimes load managed components from memory. Write-ups
that prescribe temp-folder extraction as the primary route are
outdated for current targets.
### ReadyToRun and NativeAOT scoping
| Format | What is in the file | Correct route |
|---|---|---|
| ReadyToRun (R2R) | IL and metadata PLUS precompiled native code (produced by crossgen2); IL is still present because some scenarios need it (Microsoft documentation) | Decompile the IL normally; ignore the native image except for size and startup questions |
| R2R single-file composite | R2R images combined in a single-file bundle | Extract the bundle, then treat each assembly as R2R above |
| NativeAOT | Native executable with a minimal runtime; no JIT, no IL to decompile; trimming is mandatory; Reflection Emit and runtime assembly loading are not supported (Microsoft documentation) | Route to native reverse engineering; recover strings, types from runtime metadata remnants and behaviour dynamically |
| Trimmed JIT app | IL with unreachable code removed by the trimmer | Decompile normally; expect missing reflection targets |
Scoping decisions:
- R2R is not obfuscation and not a blocker; an analyst who
  routes an R2R file to native tooling has mis-scoped the case.
- NativeAOT detection: no CLR header, no metadata streams,
  presence of .NET runtime strings and type names in a native
  image, and a native entry point. State the evidence.
- Mixed estates are common: a NativeAOT launcher can still
  ship managed plug-in assemblies beside it; inventory the
  whole folder before scoping the case as native-only.
### Patching discipline and defender detection of patches
Patching is an IL-level contract: the verifier, the loader and
the tamper checks all judge the result, not the intention.
| Discipline rule | Why | Verification |
|---|---|---|
| Patch a copy; keep hashes of both builds | Evidence integrity | Hash record in the patch log |
| Preserve stack balance and EH ranges | Invalid IL fails verification or crashes selectively | Load test plus execution of the edited method |
| Respect strong-name and signing consequences | A patched signed assembly no longer validates as signed | Record signature state before and after |
| Expect anti-tamper to react first | Tamper checks compare body hashes | Handle tamper before functional patches (see family section) |
| Keep the patch minimal and reversible | Large rewrites hide unintended changes | Before and after IL diff per method |
| Re-test callers, not only the method | Callers may rely on side effects or exceptions | Caller-path test cases in the log |
How defenders detect patched or tampered assemblies:
| Signal | Source | Note |
|---|---|---|
| Signature validation failure | Authenticode and strong-name verification | Legitimate patching also trips this; it proves change, not malice |
| Hash mismatch against a known-good inventory | File integrity monitoring | Requires a trusted baseline |
| Assembly-load telemetry anomalies | CLR ETW and host logging | Unexpected identities, paths or load contexts |
| Behavioural divergence | EDR observation of the process | A patch that changes network or file behaviour is visible there |
Report patches so a defender could detect them: list every
changed method token (for that file build), the byte-level
effect, and the new file hash. A patch report that could not
be used to find the patched file is incomplete.
### Adversary grounding
Documented offensive .NET tradecraft, stated for analysis and
detection. Every entry below is anchored to public reporting
or to the ATT&CK knowledge base; no capability is asserted
beyond what those sources document.
| Tradecraft | Documented anchor | What the analyst looks for |
|---|---|---|
| In-memory execution of Sharp tools via execute-assembly style hosts | Cobalt Strike S0154 tradecraft in ATT&CK reporting; GhostPack tools built for this host pattern | Assembly.Load(byte[]) paths, no on-disk tool binary, CLR load events in a non-.NET host process |
| BloodHound collection with SharpHound (S0521) | ATT&CK Software S0521 (BloodHound, ingestor SharpHound); techniques T1087.002, T1069.002, T1018, T1482, T1106, T1560 | LDAP-heavy collector assembly, JSON and ZIP output artefacts, collection-method argument parser |
| Kerberos abuse with Rubeus (S1071) | ATT&CK Software S1071; T1558.001, T1558.002, T1558.003, T1558.004, T1550.003 | Kerberos message construction, ticket structures in code, RC4 and AES key handling paths |
| Credential dumping lineage from Mimikatz (S0002) | ATT&CK Software S0002; SafetyKatz and SharpDPAPI are documented C# ports of parts of that capability | LSASS access patterns, DPAPI masterkey handling, LSA secret access in IL call graphs |
| ConfuserEx as malware protection | Unit 42 reporting on a stealer sample protected with ConfuserEx: anti-tamper method encryption, renaming, control-flow and proxy protections, cleaned with a de4dot-cex fork | ConfusedByAttribute watermark, encrypted bodies, initialiser decryption, proxy flood |
| Reflective loading as a technique class | ATT&CK T1620 Reflective Code Loading | Load-from-bytes plus Invoke chains with no file artefact |
| .NET loaders and stealers as commodity payloads | Vendor reporting consistently documents .NET loaders delivering second stages via embedded resources and reflective loads | Resource payloads, resolver handlers, download-then-load call chains |
Analyst rules for adversary material:
- Attribute a sample to a tool only on code evidence (metadata,
  parser, sink graph), never on a file name or a single string.
- Separate the tool capability from the campaign: the same
  SharpHound build serves testers and intruders; the case
  evidence (host, timing, operator artefacts) decides context.
- Feed detection as you analyse: record the distinctive type
  names, resource names and argument strings that survive
  renaming, because those are what defenders can actually use.


## Tooling
> [!TIP]
> Use the tool that matches the phase; do not force one tool through all phases.
| Task | Tool class | Notes |
|---|---|---|
| Identification | PE and metadata inspector | Confirms CLR before decompiling |
| Identification | File-type scanner | Fast protector hints |
| Decompilation | dnSpyEx-style GUI decompiler | Browsing, debugging and IL editing |
| Decompilation | ILSpy-style command-line decompiler | Batch and scripted export |
| Cleaning | de4dot-style automated cleaner | Protector-specific modes |
| Metadata editing | dnlib-style library | Scripted, repeatable IL changes |
| Dynamic debug | Managed debugger in decompiler | Breakpoints at method level |
| Dynamic trace | Process and network monitors | Behaviour outside the assembly |
| Diffing | Assembly diff tooling | Version to version comparison |
| Scripting | dotnet or mono runtime | Runs small harnesses for decryptors |
Working rules for tooling:
- Prefer the GUI decompiler for interactive IL patching.
- Prefer the command-line decompiler for bulk export and search.
- Use REA for structured binary triage alongside decompilers
  when mixed-mode or bundled native parts are present.
- Keep tool versions in the case notes; decompiler output varies.
- Never trust a decompiler's success banner over a load test.
- Export decompiled projects for search, but cite IL for claims.
Terminal usage patterns:
- Hash every artefact before and after each transformation.
- Keep original, cleaned and patched files in separate folders.
- Script repetitive exports so they can be rerun identically.
- Capture debugger observations into notes at the moment they occur.

## Evidence & reporting
Every claim follows the same three-part structure.
Evidence: the concrete artefact observed.
- Decompiled or IL excerpt with type and method name.
- Hash of the exact file the excerpt came from.
- Debugger observation with breakpoint location.
- Extracted resource with size, hash and reader method.
Finding: what the evidence establishes, in plain language.
- State the behaviour, its trigger and its inputs.
- State confidence and what remains unproven.
- Separate protector artefacts from application logic.
Path: how the behaviour is reached.
- Entry point to the method, step by step.
- Conditions, arguments and configuration required.
- Downstream effects: files, network, processes, output.
Reporting checklist:
| Item | Required content |
|---|---|
| Sample identity | Name, hashes, size, runtime family |
| Protection summary | Protector, techniques, cleaning result |
| Capability map | Commands, features, sinks |
| Configuration | Values, source method, decryption proof |
| Patch record | Goal, IL before and after, test result |
| Dynamic results | Observed behaviour versus static claims |
| Limitations | What was not tested and why |
| Reproduction | Steps another analyst can follow |
Write findings so a reader with the same sample
can reach the same method in under two minutes.
Quote IL sparingly and precisely; paraphrase C# freely.
Never report a decrypted value without its decryption path.
Never report a capability that was only seen in dead code
without labelling it as unreachable or unconfirmed.

## Defence notes
Understanding managed protections helps defenders more than attackers.
| Observation | Defensive use |
|---|---|
| Plaintext strings in metadata | Scan assemblies for leaked secrets |
| Weak string encryption | Treat obfuscation as no protection |
| Hard-coded keys | Rotate and move to protected storage |
| Reflection loading | Monitor assembly load events |
| Embedded payloads | Scan resources in file gateways |
| Unsigned plugins | Enforce signature checks at load |
| Verbose error paths | Reduce information disclosure |
| Predictable config crypto | Replace with managed key storage |
Guidance for owners of .NET software:
- Obfuscation raises analysis cost; it is not a security boundary.
- Keep secrets server-side or in platform protected storage.
- Sign assemblies and verify plug-ins before loading them.
- Log assembly loads and reflection-based invocation in services.
- Treat client-side licence checks as deterrents, not enforcement.
- Design assuming the IL will be read by a competent analyst.
- Use supported runtime versions so security fixes apply.
- Minimise embedded configuration; prefer short-lived tokens.

## Common mistakes
| Mistake | Why it fails | Correction |
|---|---|---|
| Trusting the C# view for a check | State machines distort logic | Verify in IL |
| Analysing the obfuscated file directly | Names and flow are noise | Clean first, compare both |
| Patching decompiled C# | Recompilation often breaks | Patch IL instead |
| Overwriting the original sample | Evidence destroyed | Work on copies only |
| Reporting strings as behaviour | Strings may be dead or decoy | Trace code that uses them |
| Ignoring the module initialiser | Protector code runs there first | Read it before Main |
| Missing reflection loads | Call graph looks incomplete | Search load and invoke APIs |
| Skipping resources | Payloads hide there | Inventory every resource |
| Assuming strong name means secure | It proves identity only | Treat as metadata, not crypto |
| Running samples on a work host | Managed malware is still malware | Isolated lab, always |
| Declaring NativeAOT as corrupt .NET | It has no IL by design | Route to native workflow |
| One constant, many uses | Patch breaks unrelated logic | Find all references first |
| Trusting cleaner output blindly | Cleaners mis-handle edge cases | Load-test and spot-check |
| Forgetting mixed-mode parts | Native code hides behaviour | Inspect native sections too |

## Self-check
- [ ] Authorization, target, scope and permission recorded before active steps.
- [ ] Sample hashed and pristine copy preserved.
- [ ] Managed identity confirmed, NativeAOT and IL2CPP ruled in or out.
- [ ] Protector identified with named evidence, not a guess.
- [ ] Cleaning performed on a copy and verified against the original.
- [ ] Entry point and module initialiser both examined.
- [ ] Every critical check verified in IL, not only in C#.
- [ ] Resources inventoried and embedded assemblies treated as samples.
- [ ] Reflection and dynamic loading paths searched and answered.
- [ ] Dynamic observations compared against static predictions.
- [ ] Patches, if any, are minimal IL edits with before and after records.
- [ ] Findings written in Evidence, Finding, Path structure.
- [ ] Unconfirmed claims labelled as such, with what would confirm them.
- [ ] No live system contacted outside the recorded scope.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
- ECMA-335, Common Language Infrastructure (CLI) standard:
  metadata tables, heaps, coded indexes, tokens and the CIL
  instruction set that this skill treats as ground truth.
- Microsoft Learn, .NET documentation: Assembly.Load and
  AssemblyLoadContext class documentation; single-file
  deployment overview (PublishSingleFile, bundle behaviour);
  ReadyToRun documentation (IL retained alongside native code,
  crossgen2); Native AOT deployment overview (no JIT, trimming
  mandatory, dynamic loading and Reflection Emit unsupported).
- dnSpyEx project documentation and repository (maintained fork
  of dnSpy): debugger, decompiler (ILSpy engine), assembly
  editor, BAML decompiler, bitness and dynamic-method limits.
- ILSpy project documentation: decompiler engine and ilspycmd
  command-line batch decompilation and project export.
- de4dot project documentation (archived upstream) and the
  de4dot-cex fork documentation: supported obfuscator list
  (Agile.NET, Babel.NET, .NET Reactor, Eazfuscator.NET,
  SmartAssembly and others) and ConfuserEx handling notes.
- dnlib library documentation: programmatic assembly reading,
  writing and token handling used by cleaners and editors.
- ConfuserEx and ConfuserEx2 (mkaring fork) project material:
  anti-tamper, anti-debug, anti-dump, renaming, constants,
  control-flow and reference-proxy protections; ConfusedByAttribute.
- Unit 42 (Palo Alto Networks), DarkCloud Stealer reporting:
  ConfuserEx protections observed in the wild and the
  deobfuscation sequence applied (anti-tamper removal, then
  de4dot-cex cleaning).
- Practitioner deobfuscation research on ConfuserEx2
  (Iterasec guide and linked tooling): module-initialiser dump
  points, string decryptor recovery and proxy removal.
- Costura.Fody project documentation (Fody add-in, maintenance
  mode): resource naming (costura.<name>.dll.compressed),
  module-initialiser injection and AssemblyResolve and
  AssemblyLoadContext.Resolving resolution behaviour.
- MITRE ATT&CK: Software S0521 BloodHound (SharpHound ingestor),
  S1071 Rubeus, S0002 Mimikatz, S0154 Cobalt Strike; Techniques
  T1620 Reflective Code Loading, T1558.001 to T1558.004,
  T1550.003, T1087.002, T1069.002, T1106, T1560.
- Eziriz .NET Reactor public product material (NecroBit and
  virtualization concepts) and KoiVM and OldRod public research
  (ConfuserEx VM and its devirtualizer) as behaviour references
  only; no third-party code or text is reproduced.
Contradictions resolved during research:
- dnSpy versus dnSpyEx: the original dnSpy is archived;
  dnSpyEx is the maintained tool. This file names dnSpyEx.
- Single-file extraction: Core 3.x-era temp extraction versus
  current in-memory managed loading; the current behaviour is
  stated and the older route is flagged as outdated.
- ReflectionOnlyLoad: Framework-only and unsupported on .NET
  Core; it is listed as a Framework-era API, not a general one.
- ConfuserEx support in de4dot: upstream de4dot does not list
  modern ConfuserEx; the de4dot-cex fork carries that support.
  This file attributes the capability to the fork.



Primary entry points (verified):

- [Ecma International, ECMA-335 Common Language Infrastructure (CLI)](https://ecma-international.org/publications-and-standards/standards/ecma-335/) — metadata tables, heaps, tokens and CIL ground truth.
- [Microsoft Learn, AssemblyLoadContext Class](https://learn.microsoft.com/en-us/dotnet/api/system.runtime.loader.assemblyloadcontext) — assembly loading and resolution contexts.
- [Microsoft Learn, Single-file deployment](https://learn.microsoft.com/en-us/dotnet/core/deploying/single-file/overview) — PublishSingleFile bundle behaviour.
- [Microsoft Learn, ReadyToRun deployment](https://learn.microsoft.com/en-us/dotnet/core/deploying/ready-to-run) — IL retained alongside native code, crossgen2.
- [Microsoft Learn, Native AOT deployment](https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/) — no-JIT, trimming and unsupported dynamic loading.
- [ILSpy (icsharpcode/ILSpy)](https://github.com/icsharpcode/ILSpy) — decompiler engine and ilspycmd.
- [dnSpyEx (dnSpyEx-Project/dnSpy)](https://github.com/dnSpyEx-Project/dnSpy) — maintained dnSpy fork: debugger, editor, BAML decompiler.
- [dnlib (0xd4d/dnlib)](https://github.com/0xd4d/dnlib) — programmatic assembly read/write and token handling.
- [de4dot (de4dot/de4dot)](https://github.com/de4dot/de4dot) — archived upstream deobfuscator and supported-obfuscator list.
- [ConfuserEx (yck1509/ConfuserEx)](https://github.com/yck1509/ConfuserEx) — protections and ConfusedByAttribute origin.
- [Costura.Fody (Fody/Costura)](https://github.com/Fody/Costura) — embedded-assembly resource naming and resolution.
- [MITRE ATT&CK, Reflective Code Loading (T1620)](https://attack.mitre.org/techniques/T1620/) — reflective-loading technique page.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

dotnet-reverse - inspect a .NET assembly without a decompiler.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/dotnet_reverse.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py dotnet-reverse --help
```

Sinopsis: `usage: dotnet_reverse [-h] [--decompile] [--out OUT] [--show SHOW] [--timeout TIMEOUT] [--evidence EVIDENCE] binary`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py dotnet-reverse /bin/ls
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py dotnet-reverse --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--decompile` | — |
| `--out OUT` | — |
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
