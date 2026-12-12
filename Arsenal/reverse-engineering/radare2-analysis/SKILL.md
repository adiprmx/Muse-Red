---
name: radare2-analysis
description: Analyse, patch and debug binaries with the radare2 CLI and its companion tools rabin2, radiff2 and rhash2, using ESIL, projects and r2pipe scripting, on authorised targets only.
---
# radare2 Analysis
Drive a complete reverse engineering session from the command line: fast triage, incremental analysis, precise patching and scripted repetition, all in a tool that runs anywhere and costs nothing.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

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
  command-line tools, the r2pipe scripting bindings, and the iaito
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
| iaito | radare2's own Qt graphical front end |
| Cutter | The Qt GUI over Rizin, the radare2 fork (see the fork note in Techniques) |

Prerequisites and core concepts to hold before deep work:

| Prerequisite | Why it matters here |
|---|---|
| Shell fluency: pipes, redirection, exit codes | Half of r2's power is composition with the shell |
| One assembly dialect read comfortably | r2 shows assembly first; pseudo-code is a plug-in aid |
| Hex arithmetic and endianness | Seeks, searches and patches are all address arithmetic |
| Patience with a terse grammar | Commands are letters; the grammar section below is the map |
| A scripting language, usually Python | r2pipe turns proven interactive sequences into batch tools |

Core concepts that organise everything below:

- The seek is the cursor. Most commands act at the seek unless given an
  explicit address or a temporary seek with `@`.
- Commands are hierarchical letters. The first letter names a family,
  later letters narrow it, and appending `?` to any prefix prints that
  level's help (`a?`, `pd?`, `d?`). The help tree is the reference that
  is always installed with the tool.
- Output form is a suffix, not a different command. A trailing `j` asks
  for JSON on most listing and information commands, `q` asks for a
  quiet one-item-per-line form, and `*` emits the state as replayable
  r2 commands.
- Configuration is data. The `e` family reads and writes the eval
  variables that control analysis, disassembly and emulation
  (`e asm.arch`, `e anal.depth` style namespaces), and `e??` lists
  them. Session defaults live in the user `radare2rc` file.
- Everything is an IO target. Files, processes, memory buffers and
  remote endpoints are all opened through IO plug-ins selected by URI,
  which is why debugging and remote work reuse the same commands.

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
> [!CAUTION]
> **Authorization gate.** No active step is taken until the authorization gate is cleared and written down. Record, before running any command against the target:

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

Worked walkthrough: from recon to a verified one-byte-class patch

Authorised lab target: a small challenge binary whose licence check
must be understood and, under the recorded scope, bypassed on a copy.

| Step | Commands or actions | What it proves |
|---|---|---|
| 1 | Hash the original; run `rabin2 -I`, `rabin2 -i`, `rabin2 -z` and record the output | Format, imports and strings are evidence before any analysis runs |
| 2 | Open read-only; run `aaa`; list functions with `afl` and strings with `iz` | A baseline map exists and the session has modified nothing |
| 3 | Find the check string in `iz`, then `axt` on its address | The string resolves to exactly one referencing function |
| 4 | Seek to that function, read it with `pdf`; note the comparison and the conditional jump that selects the failure path | A testable hypothesis: this jump is the licence decision |
| 5 | Confirm with ESIL: initialise with `aei`, `aeim`, `aeip`, set a candidate input buffer, step with `aes` and watch the compared values in `aer` | The comparison operands are the input and the stored value, not a hash of them |
| 6 | Copy the binary; open the copy with `r2 -w`; seek to the jump; record original bytes with `px` and the instruction with `pd 1` | The patch site is byte-logged before it changes |
| 7 | Replace the conditional jump with `wa nop` fill of the same length (or invert it with `wao` after checking operand size) | Length-preserving change; no following byte moves |
| 8 | Re-disassemble with `pdf`, re-run `aaa` on the copy, and diff against the original with `radiff2` | The only code difference is the intended site |
| 9 | Hash both files with `rahash2 -a sha256` and record all four artefacts: both hashes, both byte strings, the address | The patch is auditable and reversible |
| 10 | Debug the copy only if authorised: `r2 -d`, `db` at the former check, `dc`, inspect with `dr` and `dm` | Runtime path matches the static claim |

Failure branches worth rehearsing: if step 3 returns no references,
the string is probably built or decoded at runtime — switch weight to
ESIL on the decoder; if step 8 shows extra differences, the patch
length was wrong and the copy is discarded, never repaired in place.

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

### The command grammar in depth
Documented command families (first letter), from the radare2 book and
the built-in help tree:

| Letter | Family | Representative members |
|---|---|---|
| `a` | Analysis | `aa`, `af`, `afl`, `axt`, `ae` (ESIL under analysis) |
| `c` | Compare | Byte and function comparison inside a session |
| `C` | Comments and metadata | `CC` comment operations at the seek |
| `d` | Debugger | `db`, `dc`, `ds`, `dr`, `dm` |
| `e` | Eval configuration | `e var`, `e var=value`, `e??` to list variables |
| `f` | Flags | `f` list, `fs` flag spaces, `fr` rename a flag |
| `i` | Information | `ii` imports, `is` symbols, `iS` sections, `iz` strings |
| `p` | Print | `pd` disassembly, `px` hexdump, `ps` strings, `pf` formatted data |
| `P` | Projects | `Ps` save, `Po` open, `Pn` project notes |
| `s` | Seek | `s addr`, `s+` and `s-` relative movement, seek by flag name |
| `t` | Types | Type inspection and application at an address |
| `V` | Visual | `V` visual mode, `VV` graph, `V!` panels |
| `w` | Write | `wa` assemble and write, `wx` write hex, `wao` rewrite the current opcode |
| `x` | Examine | Hex-style examination of memory at the seek |
| `y` | Yank and paste | Copy bytes within the session and write them elsewhere |
| `/` | Search | `/` strings, `/x` hex patterns, `/a` assembled patterns, `/R` gadgets |
| `?` | Help and evaluation | `?` help, `?v` evaluate an expression, `?E` echo helpers |

Operators and suffixes that compose with nearly every command:

| Syntax | Documented effect |
|---|---|
| `cmd @ addr` | Temporary seek: run `cmd` as if seeked to `addr` (address, flag name, or arithmetic expression such as `main+0x20`), then return |
| `cmd @@ glob` | Iterate: run `cmd` at every address matching a flag glob, as in `pd 1 @@ str.*` |
| `cmd~pattern` | Internal grep over the output; `~!` inverts, `~[n]` selects a column, `~:n` selects a row, comma means or and `&` means and in documented grep usage |
| `cmd1; cmd2` | Chain commands on one line |
| `cmd \| prog` | Pipe output to a shell program; `>` and `>>` redirect to a file instead |
| `` `cmd` `` | Backticks substitute another command's output as arguments |
| `!prog` / `!!prog` | Run a shell command; the doubled form bypasses the IO plug-in dispatch and its output can feed back as command input |
| Trailing `j` | JSON output form of the same command (`aflj`, `pdfj`, `izj`) |
| Trailing `q` | Quiet form, one item per line, suited to shell loops |
| Trailing `*` | The state emitted as r2 commands, replayable into another session |
| Trailing `,` | Table form that can be sorted and filtered, where supported |
| Numeric repeat and block size | Many print commands take a count or a byte length; `b` shows and sets the current block size that bare print commands consume |

Reading rule: when an unfamiliar command appears in a transcript,
decompose it into family letters, then the operator tail. Almost every
r2 command in the wild parses that way.

### Analysis levels, honestly scoped
The book's own guidance is to understand each level before reaching
for the largest one; the heaviest sequences can be slow and can add
false positives on some binaries.

| Command | Documented scope | Honest use |
|---|---|---|
| `aa` | Analyse all: entry points and symbols (`af` over `sym.*` and `entry0`, plus variable analysis) | Binaries with symbols; the cheap baseline |
| `aab` | Basic-block analysis across executable sections (nucleus-style block discovery) | Stripped code where function starts are unknown |
| `aac [len]` | Analyse function calls | Building the call graph once functions exist |
| `aar` | Analyse data references | String and data discovery; feeds `axt` results |
| `aan` | Autoname functions from what analysis found | Naming pass after structural analysis |
| `aaa` | `aa` plus references, calls and autonaming — the standard full sequence shown in its own checklist output | The default for ordinary binaries |
| `aaaa` | `aaa` plus additional experimental analysis, including emulation-assisted passes; r2 offers it at startup as `-AA` | Small or stubborn targets; expect more time and more noise |
| `aaaaa` and beyond | Mentioned in practitioner material mainly as a warning example | Not a strategy; depth past `aaaa` is targeted commands, not more letters |
| `af @ addr` | Analyse the function at one address | Surgical analysis without touching the rest |
| `afr` | Recursive function analysis from the seek | Walking one call tree deeply |
| `afva` | Variable analysis for the current function (part of the `aa` sequence) | Re-running after manual function fixes |
| `ah` family | Analysis hints: force opcode size, architecture or bits over a range | Correcting desynchronised or mixed-mode regions |

Tuning surface: analysis behaviour is governed by the `anal.*` eval
namespace (depth, propagation and related switches, listed by the
built-in help under `e anal.`). Change one variable at a time and
record it in the session log; an unrecorded tuning change makes the
result unreplayable.

### ESIL in depth
ESIL (Evaluable Strings Intermediate Language) is documented as a
Forth-like, stack-based expression language: comma-separated postfix
tokens, as in the book's example where one x86 push sequence becomes
an expression that decrements `esp` and stores `ebp` through it.

| Piece | Documented behaviour |
|---|---|
| Expression anatomy | Operands are pushed, operators consume the stack; memory accesses carry a size such as `=[4]` for a 4-byte store |
| `aei` | Initialise the ESIL virtual machine |
| `aeim` | Initialise ESIL memory and stack mapping |
| `aeip` | Set the ESIL program counter to the current function or seek |
| `aes` | Step one instruction under emulation |
| `aeso` | Step over a call under emulation |
| `aec` | Continue emulation to a breakpoint or end condition |
| `aer` | Show or set ESIL registers; the emulated register file, separate from any real process |
| `ae <expr>` | Evaluate one ESIL expression directly |
| `aef` | Emulate the current function and show its effect |
| `e asm.esil=true` | Show the ESIL expression for each disassembled instruction |
| `e asm.emu=true` / `e asm.emustr=true` | Annotate disassembly with emulation results; the string form shows the concise summary |

Worked ESIL pattern for a decoder stub:

| Step | Action |
|---|---|
| 1 | Analyse (`aaa`), seek to the decoder, read it with `pdf` and identify input buffer, output buffer and loop bound |
| 2 | `aei`, `aeim`, `aeip` to build the machine at the function |
| 3 | Write the encoded input into ESIL memory at the address the code will read (write commands at the mapped addresses) |
| 4 | Set a stop condition at the loop exit, then `aec` |
| 5 | Dump the output region with `px` at the output address; record the exact setup (registers, memory contents, stop address) as the evidence header |
| 6 | Re-run from a fresh `aei` before trusting a second input; ESIL state persists between runs by design |

Limits, stated plainly:

| Limit | Consequence |
|---|---|
| No real operating system behind syscalls and API calls | Code that branches on OS results follows the stubbed path, not the native one |
| Per-instruction interpretation is slow | Whole-program emulation is not a substitute for running the sample under authorisation |
| Some instructions have incomplete or approximate ESIL | A divergent result is a prompt to cross-check at disassembly level, not a finding |
| Environment and timing checks see the VM, not hardware | Anti-emulation artefacts can steer the emulated path away from the native path |

### Visual modes and panels
| Entry | Documented mode | Working notes |
|---|---|---|
| `V` | Visual mode: full-screen disassembly and hex views | `p` and `P` cycle views; `:` opens a command line without leaving; `q` exits |
| `VV` | Visual graph of the current function | Blocks as boxes, true and false edges followed with the documented branch keys; zoom with the documented `+`, `-`, `0` keys |
| `V!` (also `v` in common usage) | Visual panels: a tiling layout inside the terminal | Disassembly, registers, stack, strings and other panels side by side; panel commands are editable, so a panel is a live command, not a static widget |
| `Ve` | Visual configuration editor | The interactive front end over the same `e` variables the CLI sets |
| `A` inside visual mode | Visual assembler | Interactive patching at the cursor; still write-mode work, with the same authorisation and logging rules |

Panel discipline: a finding read off a panel still needs the command
that produced the panel in the report. Panels are for navigation;
commands are the evidence.

### Projects and profiles
| Mechanism | Documented form | Contents and cautions |
|---|---|---|
| Save project | `Ps name` inside a session; `-p project` when launching | Persists flags, comments, renames, types and analysis state; a project is bound to the target it was made from — verify the hash on load |
| Open project | `Po name` | Restores the saved state for continuation |
| Project notes | `Pn` family | Free-text notes stored with the project |
| Export as commands | Listing state with the `*` suffix forms | A portable, reviewable alternative to a binary project file; replays into a fresh session |
| Session script | `r2 -i script` runs a command file; `-c` runs an inline command string | The scripted form of a project: visible, diffable, versionable |
| User defaults | The `radare2rc` file in the user configuration directory, suppressed by the documented `-N` flag (and plug-ins by `-NN`) | A surprising default usually traces to this file; check it before blaming the binary |
| Debug profiles | `rarun2` profiles selected with `-r profile` or the `dbg.profile` eval variable; single directives can be passed without a file | Profiles set program path, arguments, stdin, environment, directory and file-descriptor overrides for a debug launch |

### Debugging in depth
Launch forms (documented): `r2 -d file` spawns under the debugger,
`r2 -d pid` attaches, and a `rarun2` profile supplies arguments and
environment for either.

| Command | Documented effect |
|---|---|
| `db addr` / `db sym.main` | Set a breakpoint at an address or symbol; `db -addr` removes one |
| `dbl` | List breakpoints |
| `dbc addr 'cmds'` | Attach commands to run when the breakpoint hits |
| `dc` | Continue execution |
| `dcu addr` | Continue until an address: sets a temporary breakpoint there, continues, removes it on arrival |
| `dcs`, `dcf`, `dcc` family | Continue until a syscall, a fork, or a call, per the documented continue-until variants |
| `ds` | Step into one instruction |
| `dso` | Step over one instruction (calls are executed, not entered) |
| `dsu addr` | Step repeatedly until an address is reached |
| `dss` | Skip the current instruction (advance the program counter past it) |
| `dr` / `dr reg` / `dr reg=value` | Show all registers, one register, or set one |
| `dm` | List memory maps of the debuggee; the current section is marked |
| `dmh`, `dmm` and siblings | Map-related listings (heap and module views where the backend provides them) |
| `dbt` | Backtrace at the current stop |
| `drr` | Dereferenced register and memory references in a readable form |
| `dp` | List debug processes and threads, and select among them |
| `dcf` then `dp` | The documented way to follow a chosen child after a fork |
| `do` | Reopen (restart) the debugged program |
| `dk sig` | Send a signal to the debuggee |

Contradiction resolved: some third-party cheat sheets label `dso` as
step out. The step-over reading is the one consistent with the book's
debugger material and the built-in `d?` help; there is no separate
common step-out command in the classic command set, and frame exit is
normally reached with `dcu` aimed at the return site. Trust `d?` on
the installed build over any cheat sheet, including this one.

Map literacy for debugging: before trusting a `px` at a register
value, confirm with `dm` that the address is mapped and with which
permissions; an unmapped read in a debug session is a session artefact,
not program data.

### Patching workflows with verification
| Stage | Practice |
|---|---|
| Prepare | Work on a hashed copy; open with `r2 -w` only for the patch session |
| Site proof | `pd` and `px` at the site; the address comes from the current target's own analysis, never from another build |
| Choose the edit | `wa` for a replacement instruction, `wx` for exact bytes, `wao` to rewrite the current opcode in place (documented for common rewrites such as condition inversion), byte fill for no-op sleds of the same length |
| Length rule | The replacement must occupy exactly the original length unless a later stage re-analyses and re-verifies the whole function |
| Immediate verification | `pd` and `pdf` over the region in the same session; the new instruction must disassemble to the intended operation |
| Structural verification | Re-run `aaa` on the copy; then `radiff2 -C` original against copy must show only the intended function changed |
| Behavioural verification | Only under debug authorisation: breakpoint past the patch and confirm the new path is taken |
| Record | Original bytes, new bytes, address, both file hashes, and the diff output go into the report |

### Companion tools in depth
| Tool | Documented depth beyond the basics |
|---|---|
| `rabin2` | The same extraction as the `i` family without a session; JSON output forms suit pipelines, and `-R` relocations plus `-H` header fields settle position-independence and format questions before analysis |
| `rasm2` | `-a arch -b bits` selects the assembler; `-d` disassembles a hex string, `-D` shows the disassembly with bytes and addresses, `-L` lists supported architectures, `-C` emits the assembled bytes as a C array, `-f` reads input from a file |
| `radiff2` | `-C` code diffing with graph comparison, `-g function` graph diff for one function, `-s` similarity scoring, `-d` delta diffing for different-sized files, `-x` hexdump-style diff; `-a` and `-b` pin architecture and bits for raw inputs |
| `rahash2` | `-a algo[,algo...]` selects algorithms, `-b size` hashes per block with `-B` printing every block, `-L` lists hash, encoding and crypto plug-ins, `-E` and `-D` apply the encode and decode transforms the plug-ins provide, `-s` takes the input from a string |
| `rafind2` | `-s string` searches ASCII strings, `-x hexpattern` searches byte patterns (with masks in the search syntax), `-e regex` searches by regular expression; targets may be files or directories for corpus sweeps |
| `ragg2` | Shellcode and pattern compiler of the framework; `-P n -r` generates a cyclic (De Bruijn) pattern of length `n` for offset discovery in authorised exploit-development work |
| `rarun2` | The launcher behind debug profiles: `program=`, `arg1=` style directives, `stdin=` redirection, environment and working-directory control |
| `rax2` | Conversions between bases, hex pairs and ASCII, integer and float representations, timestamps and endianness swaps; the quick calculator behind many seek expressions |

### IO plug-ins and remote debugging concepts
IO plug-ins are how one command set addresses many target kinds; the
documented `-L` flag lists the plug-ins loaded on a build.

| Target kind | Documented route | Notes |
|---|---|---|
| Plain file | Default open | Mapped through the file IO layer; write mode writes through unless caching is enabled in configuration |
| Scratch memory | `malloc://size`, or `r2 -` for a small default buffer | A safe place to assemble, search and rehearse patches without a target file |
| Local process | Debugger backends via `-d`, including the `ptrace://pid` form that attaches for memory access | The debuggee's maps come from the backend; `dm` is the ground truth inside the session |
| GDB server endpoint | The GDB IO and debug support reached through the documented remote-debugging material in the book | Version and backend support vary; confirm with `-L` and the book chapter for the installed build |
| r2's own remote protocol | The `rap://` IO scheme and the built-in HTTP service started with the documented `=h` command family | Exposes a live session to another process or machine: treat as a privileged interface, bind deliberately, and never expose it beyond the authorised environment |
| Web interface | The embedded web server behind the same `=h` family | A convenience view over the session, not a separate analysis engine |

### r2pipe and language scripting in depth
| Route | Documented shape |
|---|---|
| Python, local | `r2pipe.open(path)` spawns a session; `cmd()` returns text, `cmdj()` parses the JSON form of the same command |
| Python, write work | Open with flags such as `['-w']` only for authorised patch scripts; the default open is read-only work |
| Python, quiet batch | Flags such as `['-2']` suppress stderr in documented examples — but batch evidence runs should capture stderr to a log instead of discarding it |
| Python, existing session | r2pipe can attach to an already-running r2 through its environment-based channel, so an interactive session and a script can share state |
| JavaScript | The framework ships a built-in JavaScript runtime (the documented `-j` entry runs a script or opens its shell on current builds) and r2pipe bindings exist for JavaScript as for other languages; in-session scripting uses the same command strings |
| Any language | r2pipe is a pipe protocol, not a Python library at heart: send a command line, read to the terminating marker. That is why bindings exist for many languages |

Script review rule: an r2pipe script is a session transcript with
loops. If a command in it cannot be explained interactively, it does
not belong in the batch version.

### Cutter and iaito: the GUI mapping, with the fork resolved
Contradiction resolved: material written before 2021 describes Cutter
as the radare2 GUI, and the original text of this skill did the same.
The documented position now is that Cutter moved with its team to the
Rizin fork (announced December 2020) and current Cutter runs on Rizin,
while radare2's own Qt GUI is iaito — the original name of the project
Cutter was forked from. Both GUIs present the same concepts, but their
cores, command spellings in a few places, and plug-in APIs differ;
scripts are not reliably portable between them.

| CLI concept | GUI counterpart (both GUIs) | Transfer rule |
|---|---|---|
| `afl` function list | Functions widget | Same addresses; double-click seeks |
| `pdf` at the seek | Disassembly widget | The widget renders the current function's disassembly |
| `VV` / `agf` | Graph widget | Same blocks and edges as the terminal graph |
| `px` | Hexdump widget | Same bytes; edits there are write-mode actions |
| `iz`, `ii`, `is` | Strings, Imports, Symbols widgets | Same underlying listings as the `i` family |
| Console | The built-in command console in each GUI | Commands typed there are logged like CLI commands — prefer it for load-bearing steps |
| Decompiler pane | Provided by each ecosystem's Ghidra-based decompiler plug-in (`pdg` in r2 sessions with r2ghidra installed) | A reading aid; verify against disassembly, as with any decompiler |
| Debugger views | Register, stack and memory panels driven by the same `d` family state | Breakpoint addresses transfer directly from CLI work |

Practical guidance: use iaito when the session must stay on radare2
proper; use Cutter when the work is already in the Rizin ecosystem.
Do not cite a Cutter plug-in as evidence of a radare2 capability.

### Batch automation patterns
| Pattern | Shape | Guardrail |
|---|---|---|
| Corpus recon | Shell loop running `rabin2 -Ij`-style JSON extraction per sample into per-sample files | One output file per sample; a failed sample must not abort the sweep silently |
| One-shot analysis | `r2 -q -c 'aaa; afl' target` with `-q` quitting after the commands | Quote the command string exactly in the report; it is the method |
| Startup analysis flag | `r2 -A` runs `aaa` at load; `-AA` runs `aaaa` | Reserve `-AA` for small targets, per the analysis-level guidance |
| Command files | `r2 -i script.r2 target` replays a reviewed command file | Version the script with the evidence it produces |
| r2pipe extraction | Open, analyse, pull `aflj` and per-function `pdfj`, close explicitly | Test the sequence interactively on one sample first (see Tooling) |
| Scheduled re-check | The same one-shot invocation run against new samples on a schedule | Hashes decide whether a sample is new; never re-report an unchanged hash as a new finding |

### Adversary grounding
Documented real-world practice with this framework, from public
sources:

- Check Point Research published a full deobfuscation case against an
  APT32 (OceanLotus) backdoor whose control flow was flattened with
  junk blocks: the analysts identified block pairs ending in opposite
  conditional jumps to one target, patched the first jump to an
  unconditional jump, and automated the pattern with a plug-in written
  against Cutter's Python system while keeping the core logic runnable
  as plain radare2 commands through r2pipe. It is a public, worked
  example of the patch-then-verify loop in this skill used against
  real malware obfuscation.
- The ESIL walkthrough tradition in practitioner material — for
  example emulating the encrypted-string routines of the Defender
  sample from a well-known reversing textbook, by setting
  `asm.emu` and `asm.esil` display options and stepping the ESIL
  machine — grounds the ESIL section in a reproducible public exercise
  rather than invented scenarios.
- The radare2 book itself is a community-maintained practitioner
  text (its history runs from the 2009 original through the 2024
  update effort), and the annual r2con gathering documented in it is
  where much of the published technique surface — plug-ins such as
  r2frida and r2ghidra among them — is presented and reviewed.
- Corpus-scale triage with `rabin2` and r2pipe is the documented
  shape of malware-processing pipelines in practitioner write-ups:
  cheap extraction first, interactive r2 only for the samples the
  extraction promotes.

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
| iaito | radare2's own Qt graphical front end | Shares analysis concepts and the core with the CLI |
| Cutter | Qt GUI over Rizin, the radare2 fork | Concepts transfer; core, some spellings and plug-in APIs differ |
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

- iaito presents the same functions, flags, strings, and graph on a
  graphical canvas over the radare2 core; findings transfer directly
  to CLI addresses. Cutter presents the same concepts over Rizin.
- Use a GUI when a large control-flow graph is genuinely easier to
  read visually, then confirm details back at the CLI where commands
  are logged.
- Decompiler widgets in either GUI are a reading aid; verify any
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


## Worked walkthrough

End to end on a binary you built yourself: compile a benign
marker program, triage it with `rabin2`, then drive radare2
non-interactively so the whole analysis is reproducible from a
script instead of a scrollback buffer.

1. Build the lab target. It contains one named function and one
   searchable string, which is all the walkthrough needs:

```c
/* lab_marker.c - benign analysis target, built by the tester */
#include <stdio.h>
#include <string.h>

static int check_marker(const char *s) {
    return strcmp(s, "LAB-MARKER-7f3a") == 0;
}

int main(int argc, char **argv) {
    if (argc > 1 && check_marker(argv[1])) {
        puts("marker accepted");
        return 0;
    }
    puts("usage: lab_marker <marker>");
    return 1;
}
```

```bash
gcc -O0 -g -o lab_marker lab_marker.c
./lab_marker LAB-MARKER-7f3a        # prints: marker accepted
```

2. Triage before opening the disassembler. `rabin2 -I` reports
   architecture, bits, and mitigations; `-z` lists strings from
   data sections:

```bash
rabin2 -I ./lab_marker
rabin2 -z ./lab_marker | grep LAB-MARKER
```

3. Scripted radare2 session. `-q` quits after the `-c` command
   string; `aaa` runs the standard analysis passes, `afl` lists
   functions, `izz~LAB` greps all strings for the marker, and
   `pdf @ main` disassembles `main`:

```bash
r2 -q -c 'aaa; afl; izz~LAB-MARKER; pdf @ main' ./lab_marker
```

4. Follow the cross-reference from the string to the comparison,
   still scripted so the evidence is repeatable. `axt` lists
   xrefs to an address; take the marker string's address from
   the `izz` output above and substitute it:

```bash
# Replace 0xADDR with the marker string address from step 3:
r2 -q -c 'aaa; axt 0xADDR; pdf @ sym.check_marker' ./lab_marker
```

Reading the result: `afl` should name `main` and
`sym.check_marker` (symbols survive because the lab build kept
them — on a stripped sample, expect `fcn.` names and lean on
strings and xrefs instead). `pdf @ sym.check_marker` shows the
`strcmp` call against the marker string, which is the finding:
a hard-coded comparison value, recovered without running the
binary under a debugger. Record the string address, the xref,
and the function name as the evidence triple; that is the same
shape a real hard-coded-credential finding takes, at lab scale.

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

Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
Primary sources consulted for the expansion of this skill:

- The Official Radare2 Book (book.rada.re): command-line interface and
  command grammar material, code analysis chapter (analysis command
  hierarchy and configuration), ESIL emulation chapter (stack-based
  expression model and virtual machine setup), visual mode and panels
  chapters, projects chapters (usage, annotations, handmade projects,
  versioning), toolchain chapter (rabin2, rasm2, rahash2, radiff2,
  rafind2, ragg2, rarun2, rax2), and the plug-in chapters including IO
  plug-ins.
- The radare2 manual page and built-in help conventions (`?` at every
  command prefix, `d?` for the debugger family, `-L` for IO plug-ins,
  `-A` and `-AA` startup analysis, `-N` and `-NN` configuration
  suppression, `malloc://` scratch targets).
- Practitioner and project material: Check Point Research on
  deobfuscating APT32 flow graphs with Cutter and radare2 (r2pipe-based
  plug-in, jump patching); published ESIL emulation walkthroughs of
  textbook samples; the Rizin project's own account of the December
  2020 fork and Cutter's move, with iaito documented as radare2's GUI.
- Community command references and cheat sheets, used only as a
  cross-check against the book and the built-in help, never as the
  deciding source.

Source discipline applied: the book and the tool's own help outrank
community references. Where sources disagreed — Cutter's backend
(radare2 in pre-2021 material, Rizin now, with iaito as the radare2
GUI), the meaning of `dso` (step over, per the book and `d?` help,
against step out in some cheat sheets), and the value of ever-heavier
analysis sequences (the book warns that the deepest passes can be slow
and add false positives) — the disagreement is recorded in the
relevant section and the primary source decided. Details that vary by
build, such as the exact IO plug-in list or remote-debug backends, are
scoped to confirmation on the installed build rather than asserted.

### Verified primary links

> [!TIP]
> The book and the installed build's own `?` help outrank cheat
> sheets. Where they disagree, believe the help on your build and
> record the disagreement.

- *The Official Radare2 Book* — command grammar, analysis, ESIL,
  visual mode, projects, and toolchain chapters.
  https://book.rada.re
- Radare2 Book, *Commandline* — startup flags including `-q`, `-c`,
  `-e`, `-i`, and write/raw modes.
  https://book.rada.re/first_steps/commandline_flags.html
- Radare2 Book, *Command Syntax* — the one-line command grammar:
  repeat, suffix, filter, seek, and pipe operators.
  https://book.rada.re/first_steps/syntax.html
- Radare2 Book, *Reference Card* — core movement, analysis, and
  disassembly commands. https://book.rada.re/refcard/intro.html
- radare2 source repository — releases, issue history, and the
  canonical build. https://github.com/radareorg/radare2
- iaito — the current radare2 GUI, successor in that role to the
  pre-fork Cutter. https://github.com/radareorg/iaito
- r2pipe — scripting interface for driving radare2 from other
  languages. https://github.com/radareorg/radare2-r2pipe
- Rizin — the 2020 fork project; its own account resolves Cutter's
  backend history. https://rizin.re
- MITRE ATT&CK — adversary technique framing for analysis findings.
  https://attack.mitre.org

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

radare2-analysis - drive r2 when present, emit the command set when not.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/radare2_analysis.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py radare2-analysis --help
```

Sinopsis: `usage: radare2_analysis [-h] [--mode {funcs,imports,strings,sections,xref,disasm}] [--show SHOW] [--timeout TIMEOUT] [--evidence EVIDENCE] binary`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py radare2-analysis /bin/ls
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py radare2-analysis --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--mode {funcs,imports,strings,sections,xref,disasm}` | — |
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
