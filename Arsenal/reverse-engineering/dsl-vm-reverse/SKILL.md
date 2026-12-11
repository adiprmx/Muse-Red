---
name: dsl-vm-reverse
description: Reverse engineer custom DSL and bytecode virtual machines in JavaScript and native code: locate dispatchers, map opcodes, analyse handlers, recover constants and strings, reconstruct control flow, and devirtualize protected logic under authorization.
---
# DSL VM Reverse Engineering
Recover the hidden program inside a custom interpreter: rebuild its instruction set from the handlers, then read its bytecode as a program again.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
A virtualized program ships two artefacts together.
The first is an interpreter written in a host language the analyst can read.
The second is bytecode: a flat stream of numbers whose meaning exists only in that interpreter.
The original source or native instructions no longer exist in recoverable form.
Unpacking or dumping memory does not restore them, because they were never stored.
That distinction, documented in devirtualization research covering VMProtect,
Themida and Code Virtualizer, is the starting fact of this skill.
Devirtualization means translating virtualized code back into a readable form:
native-like instructions, an intermediate representation such as LLVM IR,
or decompiled pseudocode that is proven equivalent within a declared scope.
It never recovers original source text, names, comments or types.
Those were discarded by compilation before any protector ran.

| Concept | Meaning in this skill |
|---|---|
| Virtual machine (VM) | The custom interpreter embedded in the target |
| Bytecode | The encoded program the interpreter executes |
| Virtual instruction pointer (VIP) | Pointer or index into the bytecode stream; also called virtual program counter (VPC) |
| Virtual stack pointer (VSP) | Pointer into the virtual stack in a stack-based design |
| Virtual context | Virtual registers, virtual stack, flags and saved state handlers read and write |
| Handler | Small routine implementing one virtual instruction |
| Dispatcher | Code that fetches, decodes and routes an opcode to its handler |
| VM entry | Stub that saves native or host state and enters the interpreter |
| VM exit | Handler or stub that restores host state and returns |
| Opcode | Numeric code selecting a handler; mapping is per-build and arbitrary |
| Operand | Data consumed by a handler from the bytecode stream or virtual context |
| Superoperator | Handler formed by merging several primitive operations, as in Tigress superoperators |
| Devirtualization | Translating bytecode back to readable, testable logic |
| Lifting | Translating code into an IR so compiler optimisations can strip interpreter overhead |

Five parts appear in essentially every virtualized function, in JavaScript and native code alike.
First, a VM entry saves state and switches execution into the VM.
Second, a dispatcher fetches the instruction at the VIP, decodes it and selects a handler.
Third, handlers each carry out one virtual operation.
Fourth, a virtual context holds the state handlers mutate.
Fifth, a VM exit restores state and returns to ordinary code.
Rolf Rolles described this same fetch-decode-execute structure at USENIX WOOT 2009
in "Unpacking Virtualization Obfuscators", applied to VMProtect.
Tim Blazytko and later practitioner work name the same components
with VIP, VSP, dispatcher and handler terminology.
The Tigress research obfuscator from the University of Arizona documents
the same anatomy for C: its Virtualize transform emits an interpreter
whose dispatch style is selectable at protection time.

Why this protection is strong:
- The disassembler or pretty-printer shows the interpreter, not the program.
- Opcode assignments are generated per protected application.
  Oreans states that Code Virtualizer's virtual opcodes and VM are unique per application.
- Handlers are shuffled, duplicated and padded between builds.
- Bytecode may be encoded, encrypted or keyed with a rolling key tied to the VIP.
- The interpreter itself is usually obfuscated with cheaper transforms.
- A single original operation can expand into dozens of virtual instructions.

Where virtualization appears:
| Setting | Typical carriers | What is hidden |
|---|---|---|
| Commercial native protection | VMProtect, Themida, Code Virtualizer | Licence checks, proprietary algorithms, DRM logic |
| Research obfuscation | Tigress Virtualize, Obfuscator-LLVM ecosystem | Benchmark and evaluation functions |
| JavaScript source protection | obfuscator.io VM mode, JScrambler-style transforms | Signing, token generation, proprietary client logic |
| Anti-bot and risk control | Kasada, Akamai Bot Manager, DataDome, HUMAN sensor scripts | Fingerprint collection, telemetry encoding, token construction |
| Malware custom VMs | Documented cases include FinFisher / FinSpy and Wslink (ESET research) | Command handling, configuration decoding, payload logic |
| CTF and crackmes | Hand-written interpreters | Flag checks, key validation |
| Game and anti-cheat logic | Custom VMs in native libraries | Integrity checks, entitlement logic |

A JavaScript VM and a native VM are the same problem at different addresses.
In JavaScript the interpreter is a loop over an array or decoded string.
In native code it is a loop over a byte buffer with a handler table of addresses.
The method in this skill is deliberately shared: find the dispatcher,
rebuild the opcode map for this build only, recover the bytecode,
reconstruct control flow, lift or translate, then prove equivalence by testing.

> **The principle:** Nothing about an opcode map transfers between builds unless proven on the new build.

Scope boundaries for this skill:
- Standard WebAssembly with the binary magic bytes 00 61 73 6D is not a custom DSL VM.
  Extract and analyse it as WebAssembly first; return here only if a custom VM runs inside it.
- A plain webpack or browserify bundle is not a VM; split modules first.
- Control-flow flattening alone is not virtualization; its blocks are still host-language code.
- A packer that restores original code at runtime is an unpacking problem first.
  Virtualized functions remain virtualized even after a successful unpack.

## When to use
Use this skill when any of the following holds true.
| Situation | Visible symptom | First move |
|---|---|---|
| Interpreter loop dominates the file | Tight loop reading numbers and branching to many small functions | Locate the dispatcher |
| Logic is missing from readable code | Functions exist but the algorithm is nowhere in text | Treat data as the program; find the bytecode blob |
| Handler table is visible | Array of small functions indexed by a fetched value | Enumerate handlers and their indices |
| Giant encoded string or array ships with a small script | Long numeric array or custom-encoded string plus a loop | Find and reverse the load-time decode step |
| Native function became a dispatch loop | One block with very many successors, handlers returning to it | Mark VM entry, dispatcher and handler range |
| Protector sections or names are present | Section names associated with VMProtect or Themida builds | Confirm virtualization; do not assume version behaviour |
| Anti-bot script resists AST deobfuscation | Babel passes fold nothing; control flow lives in data | Switch from AST cleanup to VM analysis |
| Token or signature is built inside a VM | Hook shows interpreter frames only | Instrument the dispatcher and log virtual instructions |
| Bytecode changes every load or build | Opcode meanings differ between samples | Rebuild the map per sample; automate the rebuild |
| CTF challenge is an interpreter | Challenge ships a VM and a byte program | Recover the ISA, then disassemble the program |

Do not use this skill as the primary route when:
- The code is only minified or name-mangled; ordinary deobfuscation suffices.
- The logic runs server-side and no client interpreter exists.
- The target is standard bytecode with mature public tooling and no customisation,
  such as unmodified CPython bytecode or a stock JVM class file.
- The question is only which network request is sent; observe the request first
  and enter VM analysis only when the builder is genuinely virtualized.

Trigger phrases that should route here include custom VM, bytecode interpreter,
opcode dispatcher, devirtualization, virtualized function, DSL engine,
risk-control engine, sensor script VM, and handler table.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the scope, and the permission relied upon, in writing.
Active steps include executing a protected sample, instrumenting a live page,
replaying a token the VM produces, running extracted bytecode against a service,
and automating interaction with a risk-control system.
Authorized use only, limited to:
- Binaries, scripts and samples the analyst owns or operates.
- CTF and training targets provided for that purpose.
- Engagements where the owner has authorised assessment of the binary,
  application or anti-bot control in question.
- Malware samples handled inside an isolated analysis laboratory
  under the laboratory's own handling rules.
- Interoperability research on one's own accounts, devices and traffic.

Record the following before proceeding:
| Field | What to record |
|---|---|
| Target | File hash, script URL and version, application and build identifier |
| Scope | Static only, local dynamic, live-page instrumentation, or replay allowed |
| Permission | Owner, engagement reference, CTF context or laboratory authority |
| Environment | Laboratory VM, browser profile, device and network isolation used |
| Data limits | What telemetry, tokens or personal data may be captured and retained |
| Service limits | Request volume and pacing agreed for any live testing |

If any field cannot be recorded, stop and escalate.
Additional hard limits for this skill:
- Never run an unknown native sample outside an isolated laboratory.
- Never use a recovered token generator against a third-party service outside scope.
- Never harvest other users' fingerprints, tokens or session data during instrumentation.
- Anti-bot analysis in scope is assessment of the control: what it collects,
  how it encodes it, and whether its claims hold. Presenting evasion of a
  third-party defence as a deliverable belongs only inside an authorised
  assessment of that defence, for its owner.
- Record every sample by cryptographic hash before analysis so that
  per-build claims can be checked against the exact build analysed.

## Workflow
### Phase 1 - Intake, hashing and classification
1. Record authorization fields from the section above.
2. Hash every file and save pristine copies; work only on copies.
3. Classify the artefact: JavaScript, native binary, managed assembly, or mixed.
4. Check for standard formats first: WebAssembly magic, archive headers, bundle markers.
5. Measure size, entropy by region, and the ratio of code to data-like blobs.
6. Decide whether the artefact is packed; if so, plan unpacking as a separate first step.
7. Open an evidence log and a VM notebook before reading handlers.

### Phase 2 - Outer deobfuscation of the interpreter shell
1. Beautify or disassemble a copy; never transform the only copy.
2. Resolve the string-array layer if present: recover the decoder and inline its results.
3. Fold constants and remove proven dead code only.
4. Identify bundling structure and split modules where a bundler is present.
5. Rename identifiers provisionally from behaviour, marking every guess.
6. Stop outer cleanup as soon as the interpreter core is readable.
   Endless cleanup of the shell is wasted effort when the program is in the data.

### Phase 3 - Locate the VM entry, dispatcher and bytecode
1. Search for a tight loop that reads from one buffer or array and branches widely.
2. In native code, find the block with an unusually high successor count;
   published detection work on Tigress VMs uses exactly that signal.
3. In JavaScript, find the loop indexing a function table with a fetched value.
4. Trace backwards from the loop to the stub or caller that initialises it: the VM entry.
5. Trace where the fetched bytes come from: that buffer or array is the bytecode.
6. Record the initial VIP value, the bytecode start, length and encoding.
7. Record how execution leaves the VM: return handler, exit stub or exception path.

### Phase 4 - Characterise the VM architecture
1. Decide stack-based versus register-based from handler operand patterns.
2. Identify the virtual context layout: register array, stack array, flags, locals.
3. Identify operand encoding: fixed width, variable length, bit-packed fields, or separate operand stream.
4. Identify opcode width: byte, halfword, word, or bit-field inside a wider instruction word.
5. Identify decoding transforms: XOR key, rolling key advanced with the VIP, table substitution.
6. Identify dispatch style using the dispatch table in the Techniques section.
7. Write the architecture summary before analysing individual handlers.

### Phase 5 - Enumerate handlers and build the opcode map
1. Enumerate every dispatch target and assign it a stable local identifier.
2. Record for each handler: opcode value or values, entry point, size, and exit style.
3. Cluster duplicate handlers; protectors duplicate handlers deliberately.
4. Analyse one handler at a time, statically first.
5. For each handler, record stack or register effect, operand consumption and VIP advance.
6. Symbolically execute small handlers where manual reading is slowed by junk or MBA code.
7. Enter every result in the opcode map with a confidence level and evidence pointer.
8. Treat unanalysed handlers as unknown, never as no-ops.

### Phase 6 - Recover and decode the bytecode program
1. Extract the raw bytecode exactly as the interpreter consumes it.
2. Reverse any load-time decoding: custom base encodings, XOR layers, compression.
3. Apply rolling or VIP-dependent decryption during disassembly, not before it.
4. Write a disassembler driven by the opcode map; unknown opcodes must halt it loudly.
5. Disassemble linearly, then correct boundaries using traced execution.
6. Annotate the listing with handler evidence for every decoded instruction.

### Phase 7 - Trace execution and validate the static picture
1. Instrument the dispatcher to log VIP, opcode, operands and virtual context deltas.
2. Run with representative inputs inside the authorised environment.
3. Compare traced instruction sequence against the static disassembly.
4. Resolve indirect virtual jumps and computed targets from trace evidence.
5. Collect traces for each branch outcome the assessment cares about.
6. State trace coverage explicitly: which paths were observed and which were not.

### Phase 8 - Reconstruct control flow
1. Identify virtual conditional and unconditional jump handlers and their target encoding.
2. Build the virtual control-flow graph from disassembly plus traces.
3. Recover loops, switches and call-return structure inside the virtual program.
4. Identify virtual calls out to host functions and name them from observed arguments.
5. Separate VM-internal calls from host API bridges.
6. Mark unreachable virtual blocks and prove unreachability before discarding them.

### Phase 9 - Recover constants, strings and data
1. Locate the constant pool, string table or data segment the bytecode references.
2. Reverse per-string or per-constant decoding at its point of use.
3. Harvest strings dynamically by logging decoded values at use sites.
4. Cross-check every harvested string against a static decode of the same entry.
5. Record constants with provenance: static decode, trace value, or both.

### Phase 10 - Lift, translate or reimplement
1. Choose the recovery family that fits the evidence; see the method table in Techniques.
2. Translate virtual instructions to an IR or readable pseudocode handler by handler.
3. Apply compiler-style optimisations to the lifted form: constant folding,
   dead-code elimination, copy propagation and expression simplification.
4. Alternatively, reimplement only the proven behaviour in clean host code.
5. Keep the lifted form traceable back to virtual addresses for every statement.

### Phase 11 - Prove equivalence
1. Build input-output test pairs from traced runs of the original VM.
2. Run the recovered form on the same inputs and compare outputs and side effects.
3. Include edge inputs: empty, maximum length, error paths and branch boundaries.
4. Report per-function status: proven, runtime-dependent, unresolved or bounded.
5. Never upgrade a status without a test or a proof that supports it.

### Phase 12 - Reporting and closure
1. Assemble evidence using the Evidence, Finding, Path structure.
2. Publish the opcode map, architecture summary and disassembly as appendices.
3. State build specificity: hashes, dates and whether the map was retested on a second build.
4. Record what remains virtualized and why.
5. Remove captured tokens, telemetry and personal data the scope does not allow retaining.

## Techniques
### Recognising virtualization
| Signal | JavaScript form | Native form | Strength |
|---|---|---|---|
| Fetch-decode-execute loop | Loop reads array element, calls table entry | Loop reads byte at VIP, indirect jump through table | Strong |
| Handler fan-out | One expression indexes dozens of functions | One block has dozens to hundreds of successors | Strong |
| Data-like program | Huge numeric array or encoded string beside small code | Large high-entropy or encoded blob in data section | Strong |
| Interpreter-only stack | Host stack shows the same loop frames repeatedly | Return addresses cluster inside one function | Medium |
| Missing algorithm | Searched operations never appear as host operations | No native arithmetic matching the expected algorithm | Medium |
| Protector artefacts | VM option names or runtime markers in strings | Protector section names or entry stub shape | Supporting only |
| Per-build mutation | Two samples of same script differ structurally everywhere | Two builds share no handler layout | Supporting only |

Recognition rules:
- One signal suggests; the dispatcher plus a bytecode stream proves.
- A large switch alone may be flattening; check whether case bodies are host logic or handlers operating on a virtual context.
- If case bodies manipulate a separate register or stack array through a program counter variable, it is a VM, not flattening.

### Dispatcher taxonomy
Tigress documents these Virtualize dispatch methods; the same styles recur across protectors and hand-written VMs.
| Dispatch style | Mechanism | Analyst consequence |
|---|---|---|
| Switch dispatch | Central loop with a switch over the opcode | Easiest: one anchor point, one place to instrument |
| Direct dispatch | Handler table indexed directly, often computed goto or threaded array lookup | No switch to find; locate the table and its indexing expression |
| Indirect dispatch | Dispatch through an intermediate table or function pointer layer | Resolve two levels of indirection before mapping handlers |
| Call dispatch | Each handler is called as a function and returns to the loop | Host call graph reveals handlers; return sites mark the loop |
| If-nest dispatch | Nested if-else chain compares opcode values in sequence | No table; extract comparison order and targets from the chain |
| Linear dispatch | Sequential comparisons, effectively a search through opcode values | Handler order may leak opcode frequency or grouping |
| Binary dispatch | Binary-search comparison tree over opcode values | Reconstruct the tree to enumerate all handlers |
| Interpolation dispatch | Interpolation search over sorted opcode values | Rare; documented Tigress option; expect sorted opcode space |
| Threaded dispatch | Each handler decodes the next instruction and jumps directly to its handler; no central loop | Hardest: no dispatcher block exists to anchor on; follow handler tails |
| Call-threaded dispatch | Handlers end by calling the next handler | Deep host stacks; trace depth grows with virtual program length |

Threaded dispatch note: a 2026 study of commercial protectors described by devirtualization
researchers found current products dropping the central dispatcher in favour of
handler-computed successors. Methods that begin by locating a central loop fail there.
Start from the VM entry and from handler tails instead.

### VM architecture dimensions
| Dimension | Variants | How to decide |
|---|---|---|
| Operand model | Stack-based, register-based, hybrid | Stack handlers pop and push implicitly; register handlers name operand slots |
| Virtual registers | Array slots, object fields, dedicated variables, native registers reused | Follow where handler results are stored |
| Instruction width | Fixed 1 byte, fixed multi-byte, variable length, bit-packed word | Measure VIP advance per handler across a trace |
| Opcode width | 8-bit, wider integer, low bits of an instruction word | Inspect decode expression and masks |
| Operand location | Inline after opcode, separate operand stream, encoded in same word | Compare handler reads against stream positions |
| Bytecode encoding | Plain, XOR with fixed key, rolling key, custom base encoding of a string, compressed | Decode a known entry point and check plausibility |
| Handler granularity | One operation per handler, superoperators, native-instruction passthrough | Count distinct effects; FinFisher's documented VM had 34 handlers including native passthrough handlers (ESET) |
| Nesting | Single VM, VM inside VM, VM plus flattened interpreter shell | Re-enter this workflow per layer; Tigress supports two-level virtualization |
| Host bridge | Direct host calls, indexed function table, dynamic property lookup | Log call targets and arguments at bridge handlers |

Bit-packed instruction words:
- Some hand-written and risk-control VMs pack opcode, sub-operation and operand into one integer.
- Typical shape: low bits select the handler family, middle bits select a sub-operation, high bits carry an immediate or register index.
- The exact split is per-target. Prove it by correlating decode expressions in the dispatcher with traced operand values.
- Never import a bit layout from another target, however similar it looks.

### Handler analysis method
| Step | Action | Output |
|---|---|---|
| 1 | Isolate the handler body, including its dispatch exit | Handler boundary |
| 2 | List every read from the bytecode stream | Operand count, widths and order |
| 3 | List every read and write of the virtual context | Data effect |
| 4 | List every host call and its arguments | Bridge behaviour |
| 5 | List every write to the VIP or its equivalent | Sequential, jump, call, return or halt semantics |
| 6 | Simplify junk: remove instructions with no effect on the above | Clean effect summary |
| 7 | Name the operation from the effect, not from appearance | Candidate semantics |
| 8 | Verify against a traced execution of that opcode | Proven semantics or correction |

Handler effect notation that scales:
- Record effects as stack delta or register transfer, for example pop a, pop b, push a+b.
- Record VIP effect separately: advance by instruction length, set to operand, set to popped value, restore from virtual call stack.
- Record flag effects separately where a virtual flags register exists.
- Record memory effects with address source: virtual address, host pointer, or property name.

### Opcode semantic families
| Family | Typical effect | Recognition cue |
|---|---|---|
| Push constant | Places an immediate onto the stack or into a register | Handler reads operand, writes context, no other reads |
| Load variable | Copies a local, argument or captured value | Operand indexes a locals area |
| Store variable | Writes top of stack or a register into a slot | Reverse data direction of load |
| Load property | Reads a named or indexed property of a host object | String or index operand plus host object access |
| Store property | Writes a value to a host object property | Value and object both consumed |
| Arithmetic | Add, subtract, multiply, divide, remainder | Two inputs, one numeric result, possible MBA disguise |
| Bitwise | And, or, xor, not, shifts | Bit operators dominate the simplified effect |
| Comparison | Compares two values and sets flags or pushes a boolean | Result feeds a conditional jump in traces |
| Unconditional jump | Sets VIP to a target | VIP write is unconditional |
| Conditional jump | Sets VIP when a condition holds | VIP write guarded by a popped or flag value |
| Call virtual | Pushes return VIP and jumps inside the bytecode | Virtual call stack grows |
| Return virtual | Restores VIP from the virtual call stack | Virtual call stack shrinks |
| Call host | Invokes a host function through the bridge | Host frame appears; arguments marshalled from context |
| Construct | Creates a host object or array | Allocation plus initialisation in one handler |
| Throw or catch support | Transfers control to a virtual exception handler | Context saves handler VIP; seen in VMs modelling try-catch |
| Halt or VM exit | Restores host state and returns | No dispatch continuation after this handler |
| Nop or junk handler | No semantic effect | Duplicated by protectors to inflate the opcode space |
| Native passthrough | Executes an embedded native instruction or host operation directly | Documented in the FinFisher VM; effect equals the embedded operation |

### Opcode discovery tactics
| Tactic | When it works best | Limit |
|---|---|---|
| Static handler reading | Small, clean handlers | Junk, MBA and flattening inside handlers slow it |
| Symbolic execution of one handler | Handler is small and self-contained; Triton, Miasm and angr all support this pattern | Host calls and environment reads need models |
| Program synthesis from input-output samples | Handler arithmetic is obfuscated beyond reading; Syntia (USENIX Security 2017) synthesised VMProtect and Themida handler semantics with a reported success rate above 94 percent for arithmetic handlers | Result is a candidate matching samples, not a proof; verify it |
| Differential probing | VM can be fed crafted bytecode in a laboratory build | Only lawful and safe on owned or laboratory targets |
| Trace clustering | Many handlers, little time | Clusters by observed effect on traced paths only |
| Pattern matching to a known protector | Protector and version are identified and stable | Per-build shuffling defeats naive signatures |
| Taint-guided trace simplification | Goal is one function's behaviour, not the whole ISA | Recovers traced behaviour, not the program (Coogan et al., ACM CCS 2011 pattern) |

### Constant and string recovery
| Location | Form | Recovery |
|---|---|---|
| Inline immediates | Operand bytes inside instructions | Disassembler decodes them once operand widths are known |
| Constant pool | Separate array indexed by operand | Dump the pool and join it to referencing instructions |
| String table | Indexed strings, possibly encoded per entry | Decode entries with the table's own decoder |
| Encoded string blob | One long string sliced by offsets | Recover slice boundaries from load or push handlers |
| Runtime-built strings | Character codes pushed and joined | Harvest at the join or at first use in a trace |
| Encrypted constants | Values decoded by a handler before use | Log handler outputs; reimplement its decoder statically |
| Host-provided strings | Property names resolved through the bridge | Log bridge lookups with their index operands |

Rules:
- A string recovered only from a trace is proven for that run; a string decoded statically is proven for the build. Prefer having both agree.
- Property-name strings are the map of what a risk-control VM inspects. Recover them completely before judging data collection.
- Constants that look like keys need test-vector proof before being reported as keys.

### Control-flow reconstruction from dispatch loops
| Problem | Method |
|---|---|
| Instruction boundaries unknown | Learn each handler's operand consumption, then disassemble sequentially |
| Linear disassembly desynchronises | Restart decoding at traced VIP values; traced boundaries are ground truth |
| Indirect virtual jumps | Resolve targets from traces across inputs that take each branch |
| Virtual switch statements | Recover jump tables referenced by a dispatch-like virtual handler |
| Exception regions | Identify handlers that install or clear a virtual exception handler VIP |
| Tail merging in handlers | Separate handler semantics from dispatch tails before building the virtual graph |
| Flattened interpreter shell | Reconstruct virtual flow from VIP transitions, not from host block order |
| Nested VM | Finish the outer VM's map first; treat inner bytecode as data until its dispatcher is located |

Virtual graph construction:
1. Nodes are virtual basic blocks starting at jump targets, call targets and instruction after a jump.
2. Edges come from jump handler semantics plus fall-through.
3. Annotate each edge with the trace count that observed it.
4. Zero-count edges are statically inferred; label them as such.
5. Compare graph shape against the expected algorithm shape before lifting.

### Devirtualization method families
Published devirtualization research groups methods into five families.
| Family | Starting point | Covers | Cannot show alone |
|---|---|---|---|
| Handler analysis and bytecode translation | The interpreter itself | The whole bytecode program, through proven handler semantics | That every handler was understood correctly |
| Trace simplification | A recorded execution | Exactly what ran for the traced inputs | Behaviour on untaken paths |
| Symbolic execution | Symbolic inputs over handlers or traces | Every input on explored paths; Salwan, Bardin and Potet (DIMVA 2018) recovered Tigress-protected hash functions this way | Unexplored paths; formulas too large to solve |
| Program synthesis | Sampled inputs and outputs | A simple expression matching sampled handler behaviour | Equivalence, until the candidate is checked |
| Lifting to an IR plus compiler optimisation | Lifted code with known bytecode | The computation with interpreter overhead optimised away | Paths that were never lifted |

Combination guidance:
- Static and dynamic methods combine well: static map first, trace validation second, lifting third.
- VMHunt (Xu et al., ACM CCS 2018) exemplifies the combination: find virtualized
  boundaries in a trace, then simplify inside them with symbolic execution.
- Yadegari et al. (IEEE Symposium on Security and Privacy 2015) combined taint analysis
  with semantics-preserving transforms to rebuild control flow generically.
- Choose the cheapest family that answers the assessment question.
  A token format question may need only bridge-call traces, not a full ISA recovery.

### JavaScript VM specifics
| Feature | Detail |
|---|---|
| Interpreter location | Usually one large function or a small set of closures sharing a state object |
| State object | Register file, stack and VIP often live as fields or fixed slots of one object; the Nike.com VM analysed publicly in 2023 kept its instruction pointer at a fixed slot of its state object with roughly sixty atomic handlers |
| Bytecode delivery | Numeric array literal, decoded string, fetched resource, or assembled at load from pieces |
| Custom encodings | Public analyses describe bytecode strings in custom base encodings, including a base-50 style encoding in one documented case; always derive the alphabet from the decoder |
| String literals inside bytecode | Often stored XOR-encoded in a slice of the same blob in documented analyses |
| Host bridge | Handlers read DOM, navigator, canvas, WebGL and storage objects directly |
| Polymorphism | Anti-bot vendors rotate opcode assignments and structure between loads or builds; Kasada's client is the widely documented example |
| Self-defence around the VM | Debugger statements, timing checks, function toString integrity checks and formatting detection may guard the interpreter |

JavaScript-specific workflow additions:
1. Peel source-level layers first with AST tooling: string arrays, flattening of the shell, dead code.
2. Expect the VM to survive AST cleanup untouched; that survival is itself a recognition signal.
3. Instrument by editing a local copy of the script or by overriding the dispatcher function, inside scope.
4. Log at the dispatcher, not inside every handler, to keep overhead and detection surface low.
5. Harvest the payload at the host bridge: the final encoded token is often easier to characterise than the whole virtual program.

### Anti-bot and risk-control VM specifics
| Component | What the VM usually does | Analyst focus |
|---|---|---|
| Signal collection | Reads browser and device properties through bridge handlers | Recover the full property list from strings and bridge traces |
| Automation detection | Probes webdriver flags, headless artefacts, function integrity | Map each probe to its virtual instruction range |
| Proof of work | Runs a computational puzzle inside or beside the VM | Identify inputs, difficulty source and output use |
| Payload assembly | Orders, transforms and encrypts collected signals | Trace data flow from collection to envelope |
| Token submission | Posts the payload and receives a clearance cookie or token | Record endpoint, format and lifetime from observation |
| Server correlation | Server compares client claims with network signals such as TLS and HTTP fingerprints | Note that client analysis alone cannot prove server scoring |

Vendor shapes, from public practitioner analyses:
- Kasada: custom bytecode VM with polymorphic mutation, a large encoded string table
  and strings decrypted in memory shortly before use.
- Akamai Bot Manager: sensor telemetry built by heavily obfuscated scripts with
  string-array rotation and switch dispatch in documented analyses.
- DataDome and HUMAN: sensor scripts with layered obfuscation; VM use varies by build.
Treat every vendor statement above as build-specific background, not as a fact about the sample in hand.
Prove the shape on the sample, by hash, before reporting it.

### Native VM specifics
| Feature | Detail |
|---|---|
| VM entry stub | Pushes a bytecode pointer or encrypted token, then jumps to shared VM code |
| Context save | Native registers are pushed or copied into the virtual context at entry |
| Handler size | Small, numerous, and often padded with junk and MBA expressions |
| Rolling bytecode keys | Opcode or operand decryption keyed by a value that evolves with the VIP |
| Handler duplication | Several handlers implement the same operation under different opcodes |
| Nested virtualization | A handler may itself enter a second VM |
| Mutation alongside virtualization | Themida and VMProtect also offer instruction mutation; mutated native code is not virtualized and needs ordinary analysis |

### Trace engineering
| Decision | Options | Guidance |
|---|---|---|
| Instrumentation point | Dispatcher, handler entry, bridge calls, VM exit | Dispatcher logging gives the virtual instruction stream with one hook |
| Log content | VIP, raw bytes, opcode, operands, context delta, host calls | Log deltas, not full context, to keep traces readable |
| Overhead control | Conditional logging by VIP range or opcode | Narrow once the region of interest is known |
| Multiple runs | Same input twice, then one-variable changes | Determinism check first, sensitivity analysis second |
| Storage | One trace file per run, named by input and build hash | Traces are evidence; keep them with the case |
| Emulation alternative | Unicorn or Qiling execution of native VM code; Node vm context for JavaScript | Emulation isolates the sample and makes runs repeatable |

### Failure modes and escalation
| Failure | Cause | Escalation |
|---|---|---|
| Disassembly desynchronises | Wrong operand width for one handler | Re-derive that handler from a trace boundary |
| Handler resists reading | MBA, junk, opaque predicates inside the handler | Symbolic execution, then synthesis if needed |
| Opcode map will not stabilise | Rolling key or context-dependent decode | Model the key evolution in the disassembler |
| Trace shows paths static analysis missed | Dynamically generated or decrypted bytecode | Extract bytecode at runtime at the dispatcher |
| No central dispatcher exists | Threaded dispatch | Map handler tails; instrument handler entries |
| Paths explode in symbolic execution | Branch-heavy virtual program | Constrain to one function; use trace-guided exploration |
| Recovered code fails tests | One handler semantics is wrong | Bisect by comparing intermediate context states, not only outputs |
| New build invalidates everything | Polymorphic regeneration | Automate map rebuilding; report per-build cost honestly |

### Worked opcode-map format
Keep the live opcode map in a table with exactly these columns.
| Opcode | Handler location | Name assigned | Operands | Context effect | VIP effect | Confidence | Evidence |
|---|---|---|---|---|---|---|---|
| (value) | (offset or script position) | (verb) | (count, width, meaning) | (stack or register transfer) | (advance, jump, call, return, halt) | (proven, likely, unknown) | (trace id or static note) |

Map hygiene rules:
| Rule | Reason |
|---|---|
| One row per opcode value, even for duplicates | Duplicated handlers hide in merged rows |
| Record raw opcode bytes, not only decimal values | Encodings with keys are byte-sensitive |
| Record handler location in the analysed build only | Locations do not transfer between builds |
| Update confidence only with new evidence | Prevents guess drift across sessions |
| Keep superseded rows with a strike note | Shows why a semantics changed |
| Export the map with the disassembler | The two artefacts must agree or neither is trusted |

### Instruction format variants seen in real VMs
| Format | Layout | Disassembly implication |
|---|---|---|
| Opcode byte plus inline operands | One byte selects the handler; operands follow | Handler consumption defines instruction length |
| Opcode plus index operand | Second field indexes a constant, string or function table | Join disassembly to the referenced table |
| Two-level opcode | Primary opcode selects a family; sub-opcode selects the operation | Map needs family and sub-opcode columns |
| Bit-packed word | Fields for opcode, sub-operation, register and immediate share one integer | Prove field masks and shifts from decode code |
| Operand in virtual register state | Instruction is only an opcode; operands were staged earlier | Trace register state, not just the stream |
| Separate code and data streams | Two pointers advance in parallel | Log both pointers at the dispatcher |
| Compressed bytecode | Stream expands at load or per block | Extract after expansion, at the dispatcher |
| Encrypted blocks | Blocks decrypt on entry and may re-encrypt on exit | Dump at execution, per block, with block identifiers |

### Virtual calling conventions
| Convention | How arguments pass | How returns work | What to log |
|---|---|---|---|
| Stack machine call | Arguments pushed in order, callee consumes them | Result left on stack top | Stack depth before and after the call |
| Register machine call | Argument registers named by the call operand | Designated result register | Register file delta across the call |
| Host bridge call | Context values marshalled to host arguments | Host return written back to context | Host function identity and every argument |
| Closure or callback creation | Handler builds a host callable wrapping a virtual address | Host later re-enters the VM at that address | Wrapped VIP and captured context |
| Exception throw | Handler stores exception value and jumps to handler VIP | Catch handler resumes with the value in context | Throw value and catch target |

### Data-flow recovery inside the virtual program
| Question | Method |
|---|---|
| Where does an input enter the VM? | Log VM entry context and first reads of argument slots |
| Which instructions touch a value? | Taint one context slot in an instrumented run and follow writes |
| Where does the result leave? | Log VM exit context and bridge calls that receive computed values |
| Which branch depends on a secret or check? | Compare traces for passing and failing inputs; diff the VIP sequences |
| Which constants join the computation? | Join push-constant instructions to the taint path |
| Is a value ever stored to host memory? | Watch store-property and bridge calls on the taint path |

### Session, key and token handling inside VMs
| Pattern | What it usually means | Proof required |
|---|---|---|
| Bytecode fetches a server challenge first | Program is bound to a per-session value | Capture challenge and show where it enters the context |
| Key built from collected signals | Token integrity depends on the signal set | Show the derivation inputs in a trace |
| Time value read inside the VM | Token carries freshness or expiry logic | Vary time in a laboratory run and observe the change |
| Random value generated inside the VM | Nonce or padding | Identify the randomness source at the bridge |
| Checksum over bytecode or interpreter | Self-integrity defence | Locate the checksum handler and its coverage range |
| Token assembled in pieces across handlers | Deliberate fragmentation of the final value | Reassemble from a full trace, not from static guesses |

### Multi-layer and hybrid targets
| Layering | Handling order |
|---|---|
| Packed, then virtualized | Unpack first; virtualized functions stay virtualized after dumping |
| Flattened interpreter shell | Note the shell; work on VIP transitions, not shell block order |
| Virtualized handler bodies | Treat a handler that enters another VM as a nested target; map the inner VM separately |
| VM plus native helpers | Analyse native helpers normally; record them as bridge functions |
| VM plus WebAssembly helper | Start from the JavaScript glue and the WASM exports; decide which side owns the algorithm |
| VM regenerated per load | Automate capture, mapping and disassembly; budget effort per load, not per vendor |

### Disassembler construction checklist
| Step | Detail |
|---|---|
| 1 | Implement the bytecode loader exactly as the target loads it, including decoding |
| 2 | Implement rolling-key or stateful decode as a stream, not a preprocessing pass |
| 3 | Encode operand widths from the proven opcode map only |
| 4 | Halt with the VIP and raw bytes on any unknown opcode |
| 5 | Emit virtual addresses on every line |
| 6 | Emit referenced constants and strings as comments with provenance |
| 7 | Emit branch targets symbolically once the virtual graph exists |
| 8 | Diff disassembly against at least one full trace before trusting it |
| 9 | Version the disassembler with the build hash it targets |
| 10 | Re-run the diff after every opcode-map correction |

### Coverage metrics for a VM engagement
| Metric | Definition | Why it matters |
|---|---|---|
| Handler coverage | Proven handlers divided by enumerated handlers | Shows ISA completeness |
| Bytecode coverage | Disassembled bytes divided by total bytecode bytes | Shows extraction completeness |
| Path coverage | Observed virtual edges divided by inferred virtual edges | Shows dynamic completeness |
| Bridge coverage | Named bridge functions divided by observed bridge calls | Shows how much host interaction is understood |
| String coverage | Decoded table entries divided by total entries | Shows data recovery completeness |
| Equivalence coverage | Functions with passing tests divided by functions in scope | The headline honesty metric |

### Handler playbooks by family
| Handler family | Static proof | Dynamic proof | Common trap |
|---|---|---|---|
| Push constant | Operand read then context write | Trace shows the constant entering the context | Operand is an index, not the value itself |
| Arithmetic | Simplified expression over two context values | Known inputs give the expected result | MBA form hides which operation it is |
| Comparison | Result feeds flags or a boolean slot | Both orderings traced | Comparison is signed in one build, unsigned in another |
| Conditional jump | Guarded VIP write | Both outcomes observed across inputs | Target is relative, not absolute |
| Virtual call | Return VIP saved before the jump | Call stack grows then shrinks symmetrically | Arguments pass in registers staged earlier |
| Host call | Bridge index resolved to a host function | Host frame observed with marshalled arguments | Bridge table is rebuilt at load time |
| Property load | Host object plus name or index consumed | Returned value matches the live object | Name string is decoded only at use |
| Throw | Exception value stored, VIP set to catch target | Error input follows the catch path | Finally-style handlers run on normal exits too |

### Risk-control data inventory
When the VM belongs to a risk-control or anti-bot engine, inventory data before algorithms.
| Data class | Examples of signals documented in public anti-bot analyses | Where it surfaces in the VM |
|---|---|---|
| Navigator surface | User agent, platform, languages, webdriver flag | Bridge property loads |
| Screen and window | Dimensions, colour depth, device pixel ratio | Bridge loads plus arithmetic normalisation |
| Graphics fingerprint | Canvas rendering, WebGL parameters and renderer strings | Bridge calls returning hash inputs |
| Audio fingerprint | Audio context processing values in some vendor scripts | Bridge calls and floating-point handling |
| Installed surface | Plugins, codecs, fonts in older designs | Enumeration bridge calls |
| Storage state | Cookies, local storage, IndexedDB presence | Bridge loads and existence checks |
| Behaviour | Mouse, keyboard, scroll and timing patterns | Event listeners registered by handlers |
| Network claims | Values the server can cross-check against TLS and HTTP signals | Payload fields with no client-side source |

Inventory rules:
- List every signal, its source API, and the payload field it feeds.
- Mark signals claimed by the script but never observed in traces as unproven.
- Note which signals a server can verify independently; client code alone cannot prove server scoring.
- Treat the inventory itself as a privacy-relevant finding in the report.

### Native handler signatures
| Signature in disassembly | Likely meaning |
|---|---|
| Handler reads a byte at the VIP, advances it, then dispatches again at its tail | Threaded handler; measure its operand appetite from the reads |
| Handler pops two stack values, pushes one, returns to dispatcher | Binary operation on a stack machine |
| Handler copies a context slot to the stack top using an operand index | Load from virtual register file |
| Handler writes the VIP from a decoded operand and does not return to the loop head | Jump or exit; decide from the target range |
| Handler calls an imported function with context values | Host bridge; log it before deeper handler work |
| Handler is byte-identical to another handler | Deliberate duplication; map both opcodes to one semantics |
| Handler differs from a twin by one constant | Same operation over a different register bank or width |
| Handler contains only a dispatch continuation | Junk or nop handler inflating the opcode space |

### Choosing the end state
| End state | When it is enough |
|---|---|
| Opcode map plus disassembly | The assessment asks what the program does, in detail |
| Bridge trace plus data inventory | The assessment asks what data is collected and sent |
| Lifted pseudocode | The algorithm must be reviewed by non-specialists |
| Clean reimplementation | Behaviour must run in a laboratory harness for testing |
| Differential test harness only | The program is too large to lift, but its decisions must be characterised |

### First-pass classification heuristics
| Check | VM-indicating result | Non-VM result |
|---|---|---|
| File head inspection | Interpreter scaffolding, alias assignments for host functions, large data literal follows | Ordinary application code from the first lines |
| Zero-byte ratio in a script file | Near zero in text scripts; the program hides as numbers or encoded text | Binary magic or high zero ratio suggests a binary format instead |
| Constant-table references | Repeated indexed lookups into one large table for functions and strings | Direct literals and named imports throughout |
| Export or registration tracing | Public entry points delegate immediately into an interpreter call | Public functions contain their logic directly |
| Call-pattern search | Host functions are invoked indirectly through an indexed table | Host calls appear as direct named calls |
| Size profile | Small readable code plus a disproportionately large data blob | Code and data in ordinary proportions |

Classification discipline:
- Run these checks in minutes, before committing hours to handler work.
- A hand-written DSL engine and a protector VM classify the same way; intent does not change method.
- If classification is ambiguous, trace one public entry point: a single dispatcher
  entry in the trace settles the question faster than further static reading.
- Record the classification evidence in the log so a later analyst can re-derive it.
- Re-run classification after any unpacking step; the inner artefact may classify differently.

## Tooling
> [!TIP]
> Use the least exotic tool that can produce the next piece of evidence.
| Task | Tool class | Notes |
|---|---|---|
| Hashing and triage | Terminal utilities and file inspection | Record hashes before any execution |
| JavaScript beautification | Formatter and AST tooling based on Babel parser, traverse and generator | Work on copies; verify transforms against runtime samples |
| JavaScript deobfuscation first pass | Dedicated deobfuscators such as webcrack, REstringer and synchrony | They peel source-level layers; they do not solve the VM itself |
| Native disassembly and decompilation | REA for structured binary analysis; disassembler and decompiler of choice | The dispatcher graph and handler boundaries are the deliverable |
| Dynamic instrumentation | Frida, including Interceptor for hooks and Stalker for block tracing | Spawn mode reaches code that runs before entry points |
| Native tracing | QBDI, DynamoRIO or debugger tracing | QBDI provides deterministic per-instruction replay in documented workflows |
| Emulation | Unicorn for code snippets, Qiling for whole-binary emulation with OS hooks | Emulation needs environment models; missing APIs are findings, not noise |
| Symbolic execution | Triton for dynamic symbolic execution, angr for multi-path exploration, Miasm for IR lifting and symbolic execution | Triton follows concrete paths and resists path explosion; angr explores paths and suffers it |
| SMT solving | Z3 or another solver behind the symbolic tools | Prove handler equivalence and opaque predicate constancy |
| Lifting | LLVM-based lifters such as Remill; VTIL as used by the NoVmp lineage | Optimisation passes strip interpreter overhead after lifting |
| Protector-specific devirtualization | NoVmp and NoVmpy for the VMProtect versions they support | Version-bound: public notes report NoVmp unmaintained since 2021 and unlikely to handle recent VMProtect builds; verify on the sample |
| Scripting | Python or Node.js for disassemblers, trace parsers and differencing | The custom disassembler is usually a script the analyst writes |

Tooling rules:
- Record tool versions; handler analysis results are version-sensitive.
- A protector-specific tool's output is a hypothesis until equivalence tests pass.
- Prefer dispatcher instrumentation over modifying handlers; fewer edits, fewer artefacts.
- Keep the analyst-written disassembler and trace parsers with the case evidence.
- When a tool fails on a build, record the failure mode; it is evidence about the build.

REA usage in this skill:
- Use REA to open native targets, inspect the dispatcher graph, annotate handler
  boundaries, and cross-reference bytecode buffers with the code that reads them.
- Use REA scripting to label handlers once semantics are proven, so the opcode map
  and the binary view stay in sync.
- For JavaScript targets, REA is not the primary surface; AST tooling and a
  browser or Node runtime are. Use REA when a companion native module or a
  WebAssembly component carries part of the VM.

## Evidence & reporting
Every claim follows the same three-part structure.
Evidence: the concrete artefact observed.
- Dispatcher location, with file offset or script position.
- Raw bytecode extract and its hash.
- Opcode map rows with the trace or static proof behind each row.
- Trace excerpts showing VIP, opcode and context effect.
Finding: what the evidence establishes, in plain language.
- The VM architecture and dispatch style.
- What the virtual program does, function by function.
- Which data the program collects, computes or returns.
Path: how the result is reached.
- VM entry to dispatcher to the virtual function in question.
- Virtual call chain and host bridge calls in order.
- Transform chain applied to inputs before the result leaves the VM.

Per-function status vocabulary, aligned with devirtualization practice:
| Status | Meaning |
|---|---|
| Proven | Recovered form tested equivalent within the declared input scope |
| Runtime-dependent | A specific input or environment value is still needed to settle the function |
| Unresolved | The function was inspected but the evidence does not settle its behaviour |
| Permanently bounded | The function lies outside an explicit analysis limit set for the engagement |

Reporting checklist:
| Item | Required content |
|---|---|
| Target identity | File or script hashes, build or capture date, protector if identified |
| Architecture | Operand model, opcode and operand encoding, dispatch style, context layout |
| Opcode map | Every opcode, semantics, confidence and evidence pointer |
| Bytecode | Extraction method, decoding layers, disassembly coverage |
| Control flow | Virtual graph, observed versus inferred edges |
| Data recovery | Strings and constants with provenance per item |
| Equivalence | Test inputs, outputs compared, per-function status |
| Build sensitivity | Whether a second build was tested and what changed |
| Limitations | Unrecovered handlers, untaken paths, environment dependencies |
| Reproduction | Steps and scripts another analyst needs to replay the work |

Reporting rules:
- Never report an opcode meaning without its handler evidence.
- Never report whole-program recovery from a single-path trace.
- Quote bytecode and trace values exactly; one wrong byte invalidates a disassembly.
- State plainly when a result covers one build only.

## Defence notes
For owners building or buying VM-based protection:
| Observation | Defensive use |
|---|---|
| Virtualization delays, it does not hide forever | Protect only functions whose delay value justifies the performance cost |
| Per-build polymorphism raises analyst cost | Rotate opcode maps and bytecode encodings per release or per tenant |
| Handler semantics leak through traces | Assume a determined analyst will instrument the dispatcher; keep secrets server-side |
| Client VMs run in hostile territory | Never let a client VM hold a key or decision the server cannot verify |
| Anti-bot VMs are fingerprinted themselves | Expect public analyses of the sensor; plan rotation and server-side correlation |
| Performance cost is real | Protector vendors themselves warn virtualized code runs significantly slower; virtualize selectively |
| Strings recovered at use sites | Minimise sensitive strings and data collection inside the VM |
| Equivalence testing defeats hand-waving | Test a protection by attempting devirtualization under controlled conditions before relying on it |

Design guidance:
- Keep authoritative checks, keys and rate decisions on the server.
- Bind tokens to server-side state and short lifetimes.
- Collect the minimum telemetry the risk decision needs, and disclose it.
- Treat any client-side VM as public code with a reading delay, not as a vault.

## Common mistakes
| Mistake | Why it fails | Correction |
|---|---|---|
| Reading the interpreter as if it were the program | The logic is in the bytecode data | Recover the ISA, then disassemble the data |
| Importing an opcode map from another build | Assignments are per-build and shuffled | Rebuild and re-prove the map per build |
| Assuming fixed instruction width | Handlers consume variable operands | Learn consumption per handler from traces |
| Decoding encrypted bytecode statically in one pass | Rolling keys depend on VIP evolution | Decode during disassembly with the key model |
| Trusting a protector-specific tool blindly | Version drift silently corrupts output | Verify with equivalence tests on the sample |
| Analysing handlers in file order | Order is shuffled and meaningless | Analyse by traced frequency and by call importance |
| Calling an unanalysed handler a no-op | Junk handlers exist, but so do rare critical ones | Mark unknown as unknown until proven |
| Lifting before the map is stable | Errors multiply through the lifted output | Stabilise and test the map first |
| Reporting trace coverage as program coverage | Traces show taken paths only | Label observed versus inferred behaviour |
| Ignoring the host bridge | The bridge is where data enters and leaves | Log bridge calls early; they frame the program's purpose |
| Fighting the outer obfuscation for days | The shell is not the program | Clean only until the interpreter core is readable |
| Beautifying or patching the only copy | Self-defending code and checksums punish edits | Always work on hashed copies |
| Guessing a bit-packed layout | Similar VMs use different splits | Prove the layout from decode code plus traces |
| Stopping at a working reimplementation for one input | Fragile match hides wrong semantics | Test across branch and edge inputs |

## Worked walkthrough

Build your own tiny VM, virtualize a known function into it, then reverse
it blind. Owning the target makes the exercise authorised, and knowing
the original semantics makes your opcode map checkable — the two things
real engagements never give you, which is exactly why the lab matters.

### Step 1 - Write the lab VM

A stack machine with eight opcodes is enough to practise every phase:
fetch, decode, dispatch, handler analysis, bytecode disassembly, and
equivalence proof.

```python
#!/usr/bin/env python3
"""Lab stack VM: the 'protected' program is a bytecode list."""
OPCODES = {0x01: "PUSH", 0x02: "ADD", 0x03: "XOR", 0x04: "DUP",
           0x05: "STORE", 0x06: "LOAD", 0x07: "JNZ", 0xFF: "HALT"}

def run(bytecode, inputs):
    stack, memory, pc = [], {}, 0
    while pc < len(bytecode):
        op = bytecode[pc]; pc += 1
        if op == 0x01:      # PUSH imm8
            stack.append(bytecode[pc]); pc += 1
        elif op == 0x02:    # ADD
            b, a = stack.pop(), stack.pop(); stack.append((a + b) & 0xFF)
        elif op == 0x03:    # XOR
            b, a = stack.pop(), stack.pop(); stack.append(a ^ b)
        elif op == 0x04:    # DUP
            stack.append(stack[-1])
        elif op == 0x05:    # STORE addr
            memory[bytecode[pc]] = stack.pop(); pc += 1
        elif op == 0x06:    # LOAD addr (0 = first input byte)
            addr = bytecode[pc]; pc += 1
            stack.append(inputs[0] if addr == 0 else memory.get(addr, 0))
        elif op == 0x07:    # JNZ addr: pop, jump if non-zero
            addr = bytecode[pc]; pc += 1
            if stack.pop() != 0:
                pc = addr
        elif op == 0xFF:    # HALT, result on stack top
            return stack[-1] if stack else None
        else:
            raise ValueError(f"unknown opcode {op:#04x} at {pc - 1}")
    return stack[-1] if stack else None

# Program: result = (input + 0x2A) XOR 0x5C, computed in the VM.
PROGRAM = [0x06, 0x00,        # LOAD input
           0x01, 0x2A,        # PUSH 0x2A
           0x02,              # ADD
           0x01, 0x5C,        # PUSH 0x5C
           0x03,              # XOR
           0xFF]              # HALT

if __name__ == "__main__":
    for value in (0x00, 0x10, 0xFF):
        expected = ((value + 0x2A) & 0xFF) ^ 0x5C
        got = run(PROGRAM, [value])
        print(hex(value), hex(got), "ok" if got == expected else "MISMATCH")
```

### Step 2 - Reverse it as if unknown

Cover the opcode table. From the dispatcher alone, enumerate handlers,
note each handler's stack effect and operand width, and rebuild the map
in the worked opcode-map format from the techniques section. Then write
a disassembler from your recovered map — not from the source — and check
it decodes `PROGRAM` to a listing whose semantics you can state.

### Step 3 - Trace and prove equivalence

Instrument your copy of the dispatcher to log pc, opcode, and stack top
per step. Run the three test inputs, confirm the trace matches your
static listing, then prove equivalence: your lifted expression
`((x + 0x2A) & 0xFF) ^ 0x5C` must match VM output for all 256 input
bytes, which is a complete proof for this input width.

```python
# Exhaustive equivalence for the lab program's one-byte input.
for value in range(256):
    assert run(PROGRAM, [value]) == ((value + 0x2A) & 0xFF) ^ 0x5C
print("equivalence proven for all 256 inputs")
```

### Step 4 - Scale one dimension

Repeat with one complication at a time: opcode values permuted per build,
operands XOR-encoded with a rolling key, a superoperator fusing ADD+XOR,
or a second VM layer interpreting the first. Each variant teaches which
phase of the workflow absorbs it — handler analysis, trace engineering,
or synthesis — before a commercial protector teaches you under deadline.

| Lab stage | Skill proven | Failure it prevents |
|---|---|---|
| Dispatcher-only handler enumeration | Opcode map from evidence | Guessing semantics from names |
| Disassembler from recovered map | Bytecode listing you can defend | Hand-decoding errors at scale |
| Trace versus static listing | Dynamic validation | Dead-code and decoy-handler traps |
| Exhaustive equivalence | Proof, not sampling | "Looked right on three inputs" |


## Sources & references

- Rolles, R. "Unpacking Virtualization Obfuscators", USENIX Workshop on
  Offensive Technologies (WOOT), 2009 — foundational handler analysis
  and bytecode translation applied to VMProtect.
- Blazytko, T., Contag, M., Aschermann, C. and Holz, T. "Syntia:
  Synthesizing the Semantics of Obfuscated Code", USENIX Security
  Symposium, 2017:
  https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/blazytko
  — program synthesis of VMProtect and Themida handler semantics.
- Coogan, K., Lu, G. and Debray, S. "Deobfuscation of
  Virtualization-Obfuscated Software", ACM CCS, 2011 — trace
  simplification for virtualized code.
- Yadegari, B. et al. "A Generic Approach to Automatic Deobfuscation of
  Executable Code", IEEE Symposium on Security and Privacy, 2015 —
  taint analysis plus semantics-preserving transforms.
- Xu, D., Ming, J., Fu, Y. and Wu, D. "VMHunt: A Verifiable Approach to
  Partially Virtualized Binary Code Simplification", ACM CCS, 2018 —
  trace boundaries plus symbolic simplification.
- Salwan, J., Bardin, S. and Potet, M.-L. "Symbolic Deobfuscation: From
  Virtualized Code Back to the Original", DIMVA, 2018 — Triton-based
  recovery of Tigress-virtualized code to LLVM IR.
- "Devirtualization Methods for VM-Based Obfuscation", Devirt:
  https://devirt.re/research/devirtualization — five method families,
  static versus dynamic coverage, and their limits.
- Tigress project documentation: https://tigress.wtf — Virtualize
  transform, dispatch methods, and superoperators; reference for
  building lab VMs.
- Oreans Technologies, Code Virtualizer:
  https://www.oreans.com/CodeVirtualizer.php — vendor description of
  per-application virtual machines and virtual opcodes.
- MITRE ATT&CK T1027 Obfuscated Files or Information and T1027.002
  Software Packing — packing-versus-virtualization boundary.
- Tool documentation for Triton, angr, Miasm, Frida, QBDI, Unicorn, and
  Qiling — consult each project for flags and licences before use.

## Self-check
- [ ] Authorization, target, scope and permission recorded before active steps.
- [ ] Every sample hashed and pristine copies preserved.
- [ ] Packing, standard formats and flattening ruled in or out before VM work.
- [ ] VM entry, dispatcher, bytecode location and VM exit identified.
- [ ] Dispatch style named from the taxonomy and evidenced.
- [ ] Architecture summary written: operand model, encodings, context layout.
- [ ] Every handler enumerated, including duplicates and unknowns.
- [ ] Opcode map records semantics, VIP effect and evidence per opcode.
- [ ] Bytecode extraction and decoding layers reproduced from a clean copy.
- [ ] Disassembler halts loudly on unknown opcodes instead of guessing.
- [ ] Traces validate static disassembly at instruction boundaries.
- [ ] Virtual control-flow graph separates observed from inferred edges.
- [ ] Strings and constants carry provenance: static, traced, or both.
- [ ] Host bridge calls logged and named from observed arguments.
- [ ] Recovery family chosen deliberately and its limits stated.
- [ ] Equivalence tested per function with edge inputs included.
- [ ] Per-function status reported as proven, runtime-dependent, unresolved or bounded.
- [ ] Build sensitivity tested or explicitly declared untested.
- [ ] Findings written in Evidence, Finding, Path structure.
- [ ] No token, account or service used outside the recorded scope.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.



Primary entry points (verified):

- [MITRE ATT&CK, Obfuscated Files or Information (T1027)](https://attack.mitre.org/techniques/T1027/) — packing-versus-virtualization boundary.
- [MITRE ATT&CK, Software Packing (T1027.002)](https://attack.mitre.org/techniques/T1027/002/) — software-packing sub-technique page.
- [Triton documentation](https://triton-library.github.io/) — concolic/symbolic execution library cited for handler semantics.
- [angr documentation](https://docs.angr.io/) — symbolic execution and CFG recovery.
- [Miasm (cea-sec/miasm)](https://github.com/cea-sec/miasm) — reverse-engineering framework and IR lifting.
- [Frida documentation](https://frida.re/docs/home/) — dynamic instrumentation for handler tracing.
- [QBDI documentation](https://qbdi.quarkslab.com/) — dynamic binary instrumentation framework.
- [Unicorn Engine](https://www.unicorn-engine.org/) — CPU emulation for isolated handler execution.
- [Qiling documentation](https://docs.qiling.io/) — OS-aware emulation framework.
- [VMProtect (VMPSoft)](https://vmpsoft.com/) — vendor entry point for the virtualization protector cited above.
- [Oreans Technologies, Themida](https://www.oreans.com/Themida.php) — vendor description of the protector cited in Syntia work.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
