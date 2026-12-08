---
name: radare2-analysis
description: Analyse, patch and debug binaries with the radare2 CLI and its companion tools rabin2, radiff2 and rhash2, using ESIL, projects and r2pipe scripting, on authorised targets only.
---
# radare2 Analysis
Drive a complete reverse engineering session from the command line: fast triage, incremental analysis, precise patching and scripted repetition, all in a tool that runs anywhere and costs nothing.

## Overview
radare2, usually invoked as r2, is a modular reverse engineering
framework built around a fast interactive command shell. Where a
graphical analyser front-loads a full analysis database, r2 rewards an
incremental style: open the file cheaply, ask one question at a time,
run only the analysis the next question needs, and keep every step
reproducible as a line of text that can be pasted, scripted, or logged
as evidence.

That philosophy has practical consequences:

- Nothing is hidden behind a dialog. Every action is a command, so a
  session transcript is already most of an audit trail.
- Analysis is layered and on demand. A single command can analyse one
  function; a heavier command analyses everything reachable. The analyst
  chooses the cost.
- The same core drives the interactive shell, batch mode, the companion
  command-line tools, the r2pipe scripting bindings, and the Cutter
  graphical front end, so skills transfer between all of them.
- Patching and debugging are native modes of the same tool rather than
  separate products, which makes verify-then-patch loops short.
- The framework is extensible: ESIL emulation, custom types, signatures,
  and a package manager for plugins and additional tooling.

Core vocabulary used throughout this skill:

| Term | Meaning |
|---|---|
| r2 | The main interactive shell and batch driver |
| Seek | The current address most commands act on by default |
| Flag | A named address, such as an import, string, or entry point |
| aaa | The standard full auto-analysis command sequence |
| afl / pdf | List analysed functions / disassemble the current function |
| ESIL | Evaluable Strings Intermediate Language, r2's emulation IR |
| rabin2 | Standalone binary information and extraction tool |
| radiff2 | Binary comparison tool, byte, code and graph levels |
| rhash2 | Hashing and checksum tool for files and blocks |
| r2pipe | Scripting protocol and libraries that drive an r2 session |
| Project | A saved session: flags, comments, types, and analysis state |
| Cutter | The graphical front end built on the same core |

## When to use
Use this skill when the work is command-line driven, needs to run in a
terminal or script, or needs r2's particular strengths.

Strong fits:

| Situation | Why radare2 fits |
|---|---|
| First triage of an unknown file | rabin2 answers format questions in seconds |
| Terminal-only or remote environment | No display or heavy GUI is required |
| Small budget or teaching setting | Fully open tooling, no licence barrier |
| Quick function and string survey | aaa plus afl and iz gives a fast map |
| Precise byte or instruction patch | Write mode with wa and wx is direct |
| Comparing two builds or a patch | radiff2 works at byte, code and graph level |
| Hashing and integrity checks in a pipeline | rhash2 covers many algorithms in one tool |
| Lightweight emulation of a code fragment | ESIL runs code without executing the sample |
| Repeatable batch extraction across samples | Batch mode and r2pipe script the same commands |
| Debugging on an unusual platform | The built-in debugger covers many targets |
| Exotic or raw binary with a known base | Architecture, bits and load address are settable |

Weak fits and better alternatives:

| Situation | Better starting point |
|---|---|
| Polished decompiler output is the deliverable | A dedicated decompiler front end first |
| Very large binary, first look, no time budget | A GUI analyser's triage view may orient faster |
| Team annotation must be shared live | A collaborative database tool fits better |
| Managed bytecode as the primary artefact | A dedicated managed-code inspector |

Trigger phrases include requests naming radare2, r2, rabin2, radiff2,
rhash2, rasm2, rax2, ESIL, r2pipe, Cutter, or asking for command-line
disassembly, function listing, string or import inspection, patching,
or diffing of a native binary.

## Authorization & scope
No active step is taken until the authorization gate is cleared and
written down. Record, before running any command against the target:

- Target: exact file name, cryptographic hash, size, and source.
- Scope: which binaries, functions, addresses, patches, or debugging
  actions are in scope, and which are explicitly out of scope.
- Permission: who authorised the work, on what basis, and for what
  purpose. Acceptable bases are the analyst's own binaries, a capture
  the flag or training target provided for that purpose, or a binary
  the owner has engaged the analyst to assess.
- Handling limits: whether write mode, patching, debugging or executing
  the sample, emulation, or saving a project that embeds the binary is
  permitted, and any environment or date limits on the engagement.

Authorized use only. If the target, scope, or permission cannot be
recorded, stop at the gate: do not analyse, patch, debug, or emulate
the binary, and report what is missing. A file merely being present on
a machine, downloadable, or supplied by a third party who is not its
owner is not permission.

Working rules that follow from the gate:

- Open read-only by default. Write mode is a separate, deliberate,
  authorised step taken only on a copy.
- Debugging runs the code. It needs explicit authorisation and an
  isolated environment, exactly as any other execution does.
- Hash the original before and after the session to prove that a
  read-only session changed nothing and a patch changed only what
  was intended.

## Workflow
Work in numbered phases, keeping each phase's commands in the session
log so the whole investigation can be replayed.

1. Record the gate. Write down target, scope, permission, hash, and
   handling limits. Confirm the file on disk matches the hash.
2. Recon without analysis. Use rabin2 to capture format, architecture,
   entry point, sections, imports, exports, symbols, libraries, and
   strings. Classify imports by capability before going deeper.
3. Decide the analysis depth. For a small or familiar target, full
   auto-analysis is cheap. For a huge or hostile target, analyse the
   entry region first and expand deliberately.
4. Open interactively, read-only. Seek to the entry point, run the
   chosen analysis level, and list functions, strings, and flags.
5. Map the interesting surface. Follow cross-references from notable
   strings, imports, and exports to the functions that use them.
   Rename and comment those functions as their roles are proven.
6. Read function by function. Disassemble the current function, walk
   its calls, and use graph or visual modes where control flow is
   hard to follow linearly. Record a hypothesis per function.
7. Emulate selectively. Where a small computation decides behaviour,
   such as a decoder loop or a checksum, use ESIL to observe it
   instead of reasoning about every instruction by hand.
8. Diff when a second version exists. Compare the original and the
   variant with radiff2 to focus attention on what actually changed.
9. Patch only if authorised. Switch to a copy in write mode, record
   original bytes, apply the smallest change, re-disassemble, and
   re-hash. Verify behaviour change is exactly the intended one.
10. Debug only if authorised. Set breakpoints at proven addresses,
    inspect registers and memory at each stop, and log the path taken
    through the functions identified statically.
11. Script the repeatable parts. Turn stable command sequences into a
    batch invocation or an r2pipe script so the extraction can be
    re-run on the next sample without manual repetition.
12. Save and report. Save the project if permitted, keep the command
    log, and write findings in the Evidence, Finding, Path structure
    described later in this skill.

Phase notes:

| Phase | Exit condition |
|---|---|
| Gate | Target, scope, permission and hash are written down |
| Recon | Imports classified and recorded as evidence |
| Analysis choice | Depth chosen with a stated reason |
| Mapping | Interesting strings and imports resolve to functions |
| Reading | Each candidate function has a tested hypothesis |
| Patching | Before and after bytes and hashes are recorded |
| Debugging | Breakpoint log matches the static path or explains why not |
| Reporting | Another analyst can replay the session from the log |

## Techniques
### Recon with rabin2
Run these before opening an interactive session. They are cheap, they
do not modify the file, and they decide everything that follows.

| Command | Question it answers |
|---|---|
| rabin2 -I file | Format, bits, architecture, OS, entry point, protections |
| rabin2 -S file | Sections or segments, sizes, permissions |
| rabin2 -i file | Imported functions, grouped by library |
| rabin2 -E file | Exported functions, vital for libraries |
| rabin2 -s file | Symbols, including any surviving debug names |
| rabin2 -l file | Linked libraries |
| rabin2 -z file | Strings, with addresses |
| rabin2 -zz file | Strings with fuller metadata |
| rabin2 -R file | Relocations, useful for position-independent code |
| rabin2 -H file | Header fields for the file format |

Classify imports before deep analysis:

| Import family | Capability it suggests |
|---|---|
| Socket, connect, send, recv | Network communication |
| CreateFile, ReadFile, WriteFile | File access and possible staging |
| RegOpenKey, RegSetValue | Registry persistence or configuration |
| VirtualAlloc, WriteProcessMemory, CreateRemoteThread | Process manipulation, high attention |
| CryptEncrypt, BCrypt, hash APIs | Cryptographic operations |
| LoadLibrary, GetProcAddress | Dynamic resolution, static imports understate behaviour |
| OpenProcess, ReadProcessMemory | Cross-process inspection |

An import table that looks implausibly clean, with only basic runtime
imports, is itself a finding candidate: expect dynamic resolution or
packing, and say so rather than reporting the binary as benign.

### Interactive analysis commands

| Command | Effect |
|---|---|
| aaa | Analyse all: entry, references, function detection, and more |
| aaaa | Deeper analysis, slower, rarely the right first step |
| aac | Analyse function calls in a targeted way |
| afl | List analysed functions with addresses and sizes |
| aflj | Same listing as JSON, for scripts |
| afn name | Rename the function at the seek position |
| s address | Seek to an address, name, or flag |
| pdf | Disassemble the function at the current seek |
| pdc | Pseudo-code style rendering of the current function |
| pd N | Disassemble N instructions from the seek position |
| iz | List strings in data sections |
| is | List symbols |
| ii | List imports inside the session |
| iS | List sections inside the session |
| axt address | Find code references to an address |
| axf address | Find references from an address |
| VV | Visual graph mode for the current function |
| V | Visual panel mode |
| ? | Built-in help; append ? to most commands for their help |

Analysis depth guidance:

| Choice | Use when | Cost |
|---|---|---|
| No analysis, manual seek and pd | Tiny fragment or shellcode | Slowest per insight, zero startup |
| aaa | Default for ordinary binaries | Moderate, usually seconds to minutes |
| Targeted analysis around entry | Huge or hostile sample | Keeps control, risks missing regions |
| aaaa | Small binary, stubborn reference gaps | Highest time, diminishing returns |

### Finding the logic that matters

| Starting point | Method |
|---|---|
| Entry point | Seek to entry0, disassemble, follow the call into real logic |
| A telling string | List strings, then axt on its address to find users |
| A suspect import | List import flags, then axt to find call sites |
| An exported function | Seek to the export, read it and its callees first |
| A magic constant | Search bytes or values, then read the referencing code |
| A file path or URL string | Its users usually reveal staging or network logic |
| The largest function | Often a parser, dispatcher, or generated state machine |
| The most referenced function | Often a shared helper: decoder, allocator, logger |

### Hex, data and search work

| Command | Use |
|---|---|
| px N | Hex dump of N bytes at the seek position |
| pxa | Annotated hex dump with disassembly hints |
| psz | Print the string at the seek position |
| ps | Print a length-prefixed or terminated string variant |
| / keyword | Search for a string in the binary |
| /x hexbytes | Search for an exact byte pattern |
| /a opcode | Search for assembled instruction patterns |
| /R | Search for ROP-style gadget sequences |
| aht and type commands | Apply or inspect data types at an address |
| Cf commands | Define data structures over raw bytes |

### ESIL basics
ESIL expresses each instruction as a stack-based string, which lets r2
emulate code step by step without running the sample natively.

| Command | Effect |
|---|---|
| aei | Initialise the ESIL virtual machine |
| aeim | Initialise ESIL memory |
| aeip | Set the ESIL program counter to the current function |
| aes | Emulate one step |
| aec | Continue emulation until a breakpoint or end condition |
| aer | Show or set ESIL registers |
| ae commands with expressions | Evaluate an ESIL expression directly |
| aef | Emulate the current function and show its effect |

Good ESIL uses and limits:

| Use | Fit |
|---|---|
| Decoder or deobfuscation loop | Strong: observe output bytes directly |
| Checksum or hash input computation | Strong: capture the exact input buffer |
| Branch decision on computed data | Good: see which way computed values go |
| Whole-program behaviour | Weak: emulation is slow and environment is minimal |
| Code depending on OS services | Weak: syscalls and APIs are not a real OS |
| Timing or anti-emulation checks | Weak: the sample may detect the difference |

Always initialise ESIL state deliberately, record the starting
registers and memory you set up, and treat emulated output as evidence
about the emulated path only, not about every possible run.

### Binary patching in write mode

| Step | Command or action |
|---|---|
| Back up | Copy the file, hash both copies |
| Open for writing | Start r2 with the write flag on the copy only |
| Seek | Move to the exact patch address |
| Record | Dump original bytes with px and note the instruction with pd |
| Write assembly | wa followed by the replacement instruction |
| Write raw bytes | wx followed by the hex byte string |
| Fill with no-ops | wa nop, repeated, or a byte fill with wx |
| Verify | Disassemble the region again and compare |
| Close and hash | Quit, hash the patched copy, record the difference |

Patching patterns:

| Goal | Typical change | Caution |
|---|---|---|
| Skip a check | Replace a conditional jump with a no-op or unconditional jump | Check what the skipped block also did |
| Force a branch | Invert or replace the jump condition | Confirm operand sizes match the original |
| Neutralise a call | No-op the call instruction | Return value may be consumed afterwards |
| Change a constant | Edit the immediate or the data it loads | Endianness and width must match |
| Extend a string | Only safe with free space or a new section | Overwriting neighbours corrupts silently |

Never patch the only copy, never patch an address taken from a
different build, and always re-run analysis on the patched region:
offsets and references can shift in meaning even when bytes do not move.

### Debugging with r2

| Command | Effect |
|---|---|
| ood, or start with the debugger flag | Open the target for debugging |
| db address | Set a breakpoint |
| dbl | List breakpoints |
| dc | Continue execution |
| ds | Step into |
| dso | Step over |
| dr | Show registers |
| dm | List memory maps |
| px at a register value | Inspect the buffer a register points to |
| dcu address | Continue until an address is reached |

Debug discipline: derive breakpoint addresses from the static work
first, log every stop with register state, and keep the session inside
the authorised environment. A debugger run that cannot be tied back to
a static hypothesis produces anecdotes, not evidence.

### Diffing and hashing companions

| Tool and form | Use |
|---|---|
| radiff2 old new | Basic byte and function-level difference summary |
| radiff2 -C old new | Code-level diff with graph comparison |
| radiff2 -g function | Graph diff for one function across versions |
| rhash2 -a sha256 file | Standard integrity hash for evidence |
| rhash2 -a md5,sha1 file | Legacy hashes when matching an external report |
| rhash2 on a block with -b | Hash a region rather than the whole file |
| rasm2 -d bytes | Disassemble a byte string quickly |
| rasm2 -a arch -b bits asm | Assemble a snippet for a patch or search |
| rax2 value | Convert between bases, encodings and timestamps |

## Tooling
Realistic tooling for this skill is the terminal, the radare2 family
itself, r2pipe from a scripting language, Cutter when a graph view
helps, and the REA binary-analysis tooling where an independent view
of an artefact is needed.

| Tool | Used for | Notes |
|---|---|---|
| Terminal or shell | Every command in this skill, plus hashing | Keep a transcript as the session log |
| r2 | Interactive and batch analysis, patching, debugging | Read-only by default, write mode deliberate |
| rabin2 | Pre-analysis recon and scripted extraction | Fast enough to run across a whole corpus |
| radiff2 | Version and patch comparison | Prefer code diff over byte diff for meaning |
| rhash2 | Hashes for evidence and integrity | Record algorithm with every hash |
| rasm2 and rax2 | Snippet assembly and conversions | Ideal for preparing patch bytes |
| r2pipe | Driving r2 from Python or another language | Same commands, scripted and repeatable |
| r2pm | Installing reviewed plugins and tools | Review before installing, as with any package |
| Cutter | Graphical view over the same core | Shares analysis concepts with the CLI |
| REA | Independent binary analysis and cross-checks | Use to challenge r2 findings, not replace them |

Batch and non-interactive patterns:

| Pattern | Shape |
|---|---|
| One-shot listing | Run r2 quietly with a command string and quit |
| Startup analysis | Combine the auto-analysis flag with a command string |
| Command file | Feed a prepared list of commands for a repeatable run |
| JSON output | Append j to listing commands and parse the result |
| Corpus loop | Shell loop over samples, one output file per sample |

r2pipe scripting patterns:

| Pattern | Shape of the work |
|---|---|
| Open a session | Start or connect to r2, then issue commands as strings |
| Parse listings | Request JSON forms and work with structured results |
| Extract a function set | List functions, filter, disassemble each, store output |
| Annotate in bulk | Apply renames and comments from a reviewed mapping |
| Close cleanly | Quit the session explicitly so state is flushed |

Scripting discipline:

- Scripts issue the same commands an analyst would type, so test the
  sequence interactively on one sample before batching it.
- Capture stderr as well as stdout; r2 reports analysis problems as
  warnings that explain missing functions or references.
- Make extraction scripts read-only unless patching is the explicit,
  authorised purpose of the script.
- Version the script with the evidence it produces.

Projects:

| Action | Effect | Caution |
|---|---|---|
| Save a project | Persists flags, comments, renames, types, analysis | A project can embed data about the binary, handle per scope |
| Load a project | Restores the session state for continuation | Confirm the project matches the hashed target |
| Export commands | Session state as replayable commands | A portable alternative to a binary project file |

Cutter notes:

- Cutter presents the same functions, flags, strings, and graph on a
  graphical canvas; findings transfer directly to CLI addresses.
- Use Cutter when a large control-flow graph is genuinely easier to
  read visually, then confirm details back at the CLI where commands
  are logged.
- Decompiler widgets inside Cutter are a reading aid; verify any
  load-bearing claim against the disassembly, as with any decompiler.

## Evidence & reporting
Report every material claim in the Evidence -> Finding -> Path
structure, so a reader can check the claim without trusting the prose.

- Evidence: the concrete artefact. The exact command run, its relevant
  output, the address, the function name, the bytes before and after
  any patch, and the target hash from rhash2 or the shell.
- Finding: what the evidence establishes, stated narrowly. Separate
  observed behaviour from inferred purpose, and mark inference as
  inference.
- Path: how the finding was reached and how it can be reproduced: the
  recon commands, the analysis level used, the cross-references
  followed, and the script or command sequence to replay.

Reporting standards:

| Element | Standard |
|---|---|
| Commands | Quoted exactly, in the order run |
| Addresses | Given with the flag or function name r2 assigned or you set |
| Import evidence | The classified import listing is always included |
| Confidence | Stated per finding, with the reason it is not higher |
| Coverage | Analysis level stated, unanalysed regions admitted |
| Negatives | Searches that found nothing are reported, not omitted |
| Patches | Original bytes, new bytes, address, and both hashes shown |
| Debug runs | Breakpoint log tied to the static hypothesis it tested |

A finding that cannot name the command that produced it is an opinion;
keep opinions in a clearly marked hypothesis list.

## Defence notes
The same features that make r2 effective also show where defenders can
raise analysis cost, and where apparent friction is misleading.

| Defensive technique | Effect on this workflow | Honest analyst response |
|---|---|---|
| Packing or encryption of code | Recon shows little, analysis finds stubs | Identify the unpacking stage before deep work |
| Dynamic API resolution | Import table understates capability | Follow the resolver and its call sites |
| String encoding or encryption | iz output loses triage value | Shift to cross-references and ESIL decoding |
| Control-flow obfuscation | pdf output becomes hard to follow | Use graph mode and follow the state variable |
| Anti-debugging checks | Debugger sessions exit or misbehave | Stay static, or debug only in an authorised lab |
| Anti-emulation artefacts | ESIL results diverge from native runs | Cross-check emulated paths against disassembly |
| Stripped symbols | Functions start unnamed | Rebuild names from behaviour and call context |
| Junk bytes and opaque predicates | Disassembly desynchronises | Seek to proven code addresses, analyse manually |

Defensive takeaways for builders:

- Stripping and packing raise triage time but do not hide data flow
  from a patient analyst; they should never be the security design.
- Real protection is architectural: keep secrets and decisions on the
  server side, minimise what the client binary must be trusted with,
  and sign updates so patching a local copy gains an attacker little.
- Defenders should run rabin2 against their own releases and read the
  output as an outsider would; whatever is obvious there is obvious
  to everyone.
- Integrity checking with published hashes lets users detect patched
  copies, which is why rhash2 output belongs in release material.

## Common mistakes
| Mistake | Why it hurts | Correction |
|---|---|---|
| Running aaaa first on a huge sample | Long wait, little extra insight | Start with aaa or targeted analysis |
| Skipping rabin2 recon | Architecture and imports surprise you later | Recon first, always, and record it |
| Concluding from an empty import table | Dynamic resolution is missed | Treat a clean table as a question, not an answer |
| Opening write mode on the original | The only artefact is silently altered | Patch a hashed copy only |
| Patching without recording bytes | The change cannot be audited or undone | Log original bytes and both hashes |
| Seeking by a stale address | Another build has different addresses | Re-derive addresses per target hash |
| Trusting ESIL as full execution | Environment differences change behaviour | State the emulated path and its setup |
| Debugging without a hypothesis | Stops produce anecdotes, not evidence | Derive breakpoints from static findings |
| Ignoring warnings in batch output | Missing analysis looks like missing code | Read stderr, log coverage gaps |
| Renaming aggressively early | Wrong names steer all later reading | Rename on proof, keep a change log |
| Saving a project against the wrong hash | State silently mismatches the binary | Verify hash on load before trusting state |
| Reporting commands from memory | Sessions cannot be replayed | Report from the transcript, not recollection |

## Self-check
Before reporting any radare2 analysis as complete, confirm:

- [ ] Target, scope, permission and hash were recorded before analysis.
- [ ] rabin2 recon was run and imports were classified as evidence.
- [ ] The original artefact is untouched, or its new hash is recorded.
- [ ] Analysis depth was chosen deliberately and is stated in the report.
- [ ] Interesting strings and imports were followed via cross-references.
- [ ] Each candidate function carries a tested, stated hypothesis.
- [ ] ESIL work, if any, records its setup and the path it covered.
- [ ] Patches, if any, were authorised, on a copy, and byte-logged.
- [ ] Debug work, if any, was authorised and tied to static findings.
- [ ] Scripts were tested interactively before any batch run.
- [ ] Project saves match the hashed target they describe.
- [ ] Findings follow the Evidence -> Finding -> Path structure.
- [ ] Commands in the report come from the actual session transcript.
- [ ] Coverage gaps and negative results are stated honestly.
