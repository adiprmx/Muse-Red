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
A finding is not finished until it has been checked in IL,
reproduced where possible, and recorded with evidence.
The skill also covers the cases that look managed but are not,
including NativeAOT output and IL2CPP-based Unity builds,
so effort is not wasted in the wrong tool.
Sharp-style offensive tooling, loaders, stealers and legitimate
commercial applications all share the same underlying format.
The techniques below apply to each, with triage questions
that separate capability, configuration and intent.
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
Authorization gate: before any active step, record the target,
the scope, and the permission relied upon, in writing.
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

## Tooling
Use the tool that matches the phase; do not force one tool through all phases.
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
