---
name: offensive-shellcode
description: Develop, encode, test, and debug position-independent shellcode for authorized lab, CTF, and exploit-development work when you must prove code execution in a controlled target process.
---

# Shellcode Development

Write, encode, and validate small position-independent payloads in a lab so code execution can be proved, measured, and defended against.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Shellcode is a small, self-contained sequence of machine code that a
vulnerable process executes after control of its instruction pointer
has been gained.
It is called shellcode because early examples spawned a shell, but the
term now covers any compact payload stage: a marker, a stager stub, a
return-to-caller proof, or a loader for a larger second stage held
elsewhere in the same lab process.

Three properties separate shellcode from ordinary compiled code:

- It cannot assume a load address, so it must be position-independent.
- It cannot assume a linker, loader, or imported library table, so it
  must resolve what it needs at runtime or avoid needing it.
- It often must survive a constrained transport, so certain byte values
  may be forbidden and the byte stream may need encoding.

This skill covers development in an authorized lab, CTF, or
exploit-development engagement only.
Examples are minimal illustrative snippets that show a shape, such as
finding the current instruction pointer or XOR-decoding a buffer.
They are not complete weaponized payloads, and they must not be
turned into payloads against systems outside the recorded scope.

The working discipline is simple:

1. Prove the primitive in the smallest possible harness first.
2. Add one capability at a time and re-test after every addition.
3. Measure size, bad bytes, and reliability as first-class results.
4. Record evidence for every claim about execution.

> **The principle:** A payload that works repeatedly in a clean harness that matches the target build, architecture, and mitigations is a finding.

A payload that works once on a developer machine is a hypothesis.
## When to use

Use this skill when:

- A CTF challenge requires a custom payload and no stock payload fits
  the challenge constraints.
- An authorized exploit-development task needs a proof of execution
  beyond crashing the target process.
- A vulnerability report needs a minimal, controlled demonstration
  that attacker-controlled bytes are executed.
- A detection engineer needs a known, documented test payload to
  validate a sensor, sandbox, or endpoint control.
- A bad-byte, size, or encoding constraint rules out a generic stager
  and forces a hand-built solution.
- A second-stage loader must be studied in a lab to understand its
  position-independent resolution technique.
- You need to compare mitigation behaviour, such as non-executable
  memory or control-flow enforcement, against a test payload.

Do not use this skill when:

- There is no written authorization for exploit development against
  the target, even if the target looks like a lab.
- A simple crash reproducer already proves the vulnerability and
  executable payload work would add risk without adding evidence.
- The task is to attack a third-party service, account, or network.
- The goal is persistence, evasion for real-world delivery, or
  payloads intended to run outside a controlled environment.
- The architecture, target build, or constraints are unknown and
  cannot be obtained from the owner or the challenge description.

If the use case is unclear, stop at the harness and crash-analysis
stage and clarify scope before writing any executable payload.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No assembler run against a target binary, no harness execution, and no injection test happens until the record below is complete.

Record these fields in the engagement notes:

| Field | What to record |
|---|---|
| Owner | Person or team that owns the target or challenge |
| Permission | Written authorization, ticket, rule-of-engagement, or CTF rules reference |
| Target | Binary name, version, hash, and source of the copy |
| Architecture | CPU family, bitness, endianness, operating system |
| Environment | Lab host, VM, container, or challenge instance identifier |
| Allowed actions | Build, debug, execute locally, inject into test process, or observe only |
| Forbidden actions | Network egress, persistence, real user data, shared infrastructure |
| Data handling | Where payloads, dumps, and traces may be stored |
| Time window | Start and end of the authorized testing window |
| Stop conditions | Unexpected process, network call, data access, or instability |
| Contacts | Who to notify on a stop condition or unexpected behaviour |

Authorization rules:

- Work only on copies of binaries supplied for the engagement or
  built by you for the engagement.
- Keep execution inside the named lab environment.
- Do not attach a debugger to a production or shared process.
- Do not let a test payload make real network connections unless
  the scope explicitly names the destination and purpose.
- Do not reuse credentials, tokens, or user data found during
  testing outside the test that found them.
- If a payload behaves unexpectedly, kill the harness, preserve the
  trace, and report before trying a variation.
- Treat CTF rules as scope: flag format, instance limits, and any
  prohibition on attacking the platform itself all bind the work.

> [!WARNING]
> Scope changes require a new record, not an edit in place. Note what changed, who approved it, and when.
## Workflow

```mermaid
flowchart TD
    A["1 · Define the proof"] --> B["2 · Characterize the target"] --> C["3 · Build a test harness"] --> D["4 · Draft the position-independent core"] --> E["5 · Resolve runtime dependencies"] --> F["6 · Handle byte constraints"] --> G["7 · Encode only if needed"] --> H["8 · Test injection context in the harness"] --> I["9 · Check mitigation interaction"] --> J["10 · Package, report, and clean up"]
```

### Phase 1 - Define the proof

1. State in one sentence what execution must prove.
2. Choose the smallest observable success marker.
3. Prefer markers that are local and reversible, such as writing a
   known value to a known buffer, returning a known code, or hitting
   a debugger breakpoint placed by you.
4. Reject markers that need a network, a real shell on a shared
   host, or modification of real data.
5. Write down the failure markers too: crash address, faulting
   instruction, and exit code.

Exit criteria: the proof, success marker, and failure marker are
written before any code is written.

### Phase 2 - Characterize the target

1. Identify architecture, bitness, and calling convention.
2. Identify the operating system and available syscall or API model.
3. Record compiler, build flags, and linked libraries if known.
4. List mitigations present on the target build.
5. Determine how controlled bytes reach executable context.
6. Measure the available space for the payload in bytes.
7. Enumerate forbidden byte values from the transport or parser.

Exit criteria: a constraint sheet exists with size, bad bytes,
architecture, mitigations, and delivery context.

### Phase 3 - Build a test harness

1. Build a minimal local harness that loads or copies test bytes
   into memory with the intended permissions.
2. Add logging for entry address, register state, and exit state.
3. Add a guard so the harness only runs payloads from the lab folder.
4. Test the harness with a trivial return-only byte sequence.
5. Test it with an intentional fault to confirm logging works.
6. Snapshot the harness so tests are repeatable.

Exit criteria: the harness runs a trivial payload and records a
clean, repeatable result.

### Phase 4 - Draft the position-independent core

1. Start with the smallest core that reaches the success marker.
2. Remove every absolute address.
3. Remove every assumption about initial register values except
   those guaranteed by the delivery context.
4. Keep a register map in comments for the draft.
5. Assemble and disassemble the result and read the listing.
6. Compare intended instructions with emitted bytes.

Exit criteria: assembled bytes match the listing, contain no
unexplained absolute references, and fit the size budget.

### Phase 5 - Resolve runtime dependencies

1. List every external function or syscall the core needs.
2. Prefer avoiding a dependency over resolving it.
3. If resolution is required, document the resolution method, its
   assumptions, and its failure mode.
4. Test resolution in the harness under debugger observation.
5. Record what happens when resolution fails.
6. Ensure failure returns or faults in a controlled, logged way.

Exit criteria: every dependency is either removed or resolved with
a tested failure path.

### Phase 6 - Handle byte constraints

1. Scan assembled bytes for every forbidden value.
2. Classify each hit by cause: opcode, operand, address, or data.
3. Fix opcode and operand hits by choosing equivalent instructions.
4. Fix data hits by encoding, splitting, or constructing values at
   runtime.
5. Re-scan after every fix; fixes often introduce new bad bytes.
6. Record the final bad-byte scan as evidence.

Exit criteria: a full scan shows zero forbidden bytes, or every
remaining hit is documented with a reason the transport accepts it.

### Phase 7 - Encode only if needed

1. Confirm encoding is required by a real constraint, not habit.
2. Choose the smallest decoder that satisfies the constraint.
3. Measure decoder size against the total size budget.
4. Verify the decoder itself contains no forbidden bytes.
5. Test decode in isolation before testing the full payload.
6. Record the key, alphabet, or transform in the lab notes so the
   test is reproducible by the reviewer.

Exit criteria: decoded bytes in memory match the intended core
byte-for-byte in the debugger.

### Phase 8 - Test injection context in the harness

1. Place the payload through the same copy, parse, or transform
   path the real delivery context uses, where that path is local.
2. Confirm alignment requirements are met.
3. Confirm stack and register state at entry match assumptions.
4. Run the test at least ten times and record the success rate.
5. Vary one condition at a time: address, alignment, input length.
6. Keep every failing case; failures define reliability limits.

Exit criteria: a reliability table exists, not a single pass claim.

### Phase 9 - Check mitigation interaction

1. Test with non-executable memory settings matching the target.
2. Test with stack protection and control-flow settings matching
   the target build, where the harness can reproduce them.
3. Record which mitigation changes the outcome and how.
4. Do not claim a bypass from a harness that disabled the control.
5. Separate payload bugs from mitigation blocks in the notes.

Exit criteria: outcomes are labelled by mitigation configuration.

### Phase 10 - Package, report, and clean up

1. Freeze the exact byte sequence tested; hash it.
2. Save source, listing, constraint sheet, and test log together.
3. Write the finding using the evidence format in this skill.
4. State limits: builds tested, builds not tested, success rate.
5. Remove payload copies from shared or synced locations.
6. Close the lab instance or snapshot it for review as scoped.

Exit criteria: a reviewer can reproduce the result from the saved
source and notes without asking for missing pieces.

## Techniques

### Position-independent addressing

| Technique | Idea | Strength | Risk or limit |
|---|---|---|---|
| Call-pop | A call to the next instruction pushes a return address that is then popped into a register | Simple, well understood | The call itself changes stack state |
| PC-relative load | Use instruction-pointer-relative addressing where the architecture provides it | Clean, no stack trick needed | Not available in the same form on every architecture |
| Delta offset | Compute the difference between runtime address and link-time assumption | Works for data tables | One wrong delta breaks every reference |
| Stack-built data | Build strings or values on the stack at runtime | Avoids embedded bad bytes | Consumes stack and needs careful alignment |
| Register-relative data | Keep a base register pointing at the payload start | Short references after setup | Base register must survive the whole core |

Illustrative shape only, in pseudo-assembly:

```text
        call  next
next:   pop   base_register      ; base now holds a runtime address
        ; reference data as base_register + offset
```

The snippet shows the concept.
It is not a complete payload and carries no action beyond obtaining
a runtime address inside the test process.
### Avoiding forbidden bytes

| Cause of bad byte | Typical fix | Verify by |
|---|---|---|
| Zero byte in a constant | Build the value with shifts or arithmetic at runtime | Listing plus byte scan |
| Zero byte in an opcode form | Use an equivalent encoding or register form | Disassembly comparison |
| Forbidden delimiter in data | Encode data or split it across instructions | Transport-level test |
| Address containing bad byte | Change base, add delta, or relocate data table | Runtime debugger check |
| Decoder key creating bad output | Change key or alphabet and re-scan output | Full encode-decode test |

Rules that save time:

- Scan early; do not finish a payload and then discover its alphabet.
- Keep a list of instruction forms that are clean for your byte set.
- Prefer a slightly larger clean instruction over a clever fragile one.
- Re-scan the decoder and the encoded body as one byte stream.

### Encoding schemes

| Scheme | How it works | Size cost | When it fits |
|---|---|---|---|
| XOR with a single-byte key | Each byte is XORed with a key; a small loop reverses it | Small decoder | Only zero or a few bytes are forbidden |
| XOR with a rolling key | Key changes per position | Medium decoder | Single-byte output still contains bad bytes |
| Additive or subtractive | Bytes are transformed with addition or subtraction | Small decoder | XOR forms produce forbidden decoder bytes |
| Alphanumeric encoding | Output restricted to letters and digits | Large decoder, large body | Transport accepts only printable alphanumeric data |
| Custom alphabet encoding | Output restricted to a named safe set | Large | Parser has a specific allowed character set |
| No encoding, instruction substitution only | Core is rewritten to avoid bad bytes directly | No decoder | Size budget allows substitution and data is small |

Illustrative decoder shape only:

```text
        ; counter = length, pointer = encoded body, key = chosen value
loop:   load byte, xor with key, store byte, advance, decrement
        ; repeat until counter reaches zero, then fall through
```

Encoding trade-offs to record:

- Decoder size counts against the same budget as the body.
- Encoded size is usually larger than the original.
- A decoder is a new failure point: wrong key, wrong length, or a
  writable-memory assumption each breaks execution.
- Self-modifying code requires the payload memory to be writable
  and executable in the test context; record that requirement.

### Syscall and API resolution concepts

| Approach | Assumption | Failure mode |
|---|---|---|
| Direct syscall number in register | Operating system and architecture are fixed and known | Wrong number on a different OS version |
| Walk exported symbols of a loaded module | Module is loaded and its export structures are parseable | Module absent, structures differ by build |
| Hash names instead of storing strings | Hash function and target names are correct | Collision or typo silently resolves the wrong target |
| Use an address supplied by the delivery context | Context genuinely supplies that address | Assumption breaks when context changes |
| Avoid the call entirely | Marker can be produced without the call | Not possible for every proof |

Keep resolution minimal.
Every resolved function is an assumption about a specific build.
Record the build each resolution was tested against.
### Stack and register discipline

| Concern | Practice |
|---|---|
| Entry state | Assume nothing except what the delivery context guarantees |
| Register preservation | Save any register the caller expects to survive, if return is required |
| Stack alignment | Align to the calling convention before any API call |
| Stack growth | Account for decoder and data space built on the stack |
| Return path | Decide explicitly: return, exit the test process, or fault under the debugger |
| Flags and direction state | Clear or set state that string instructions depend on |

### Size optimization

| Technique | Saves | Costs |
|---|---|---|
| Reuse a register already holding a useful value | Instruction bytes | Readability |
| Short instruction forms | One or more bytes each | Fewer available forms on some architectures |
| Fall-through instead of jump | Jump bytes | Harder control-flow reading |
| Shared exit path | Duplicated cleanup bytes | More careful register state |
| Build constants at runtime | Embedded data bytes | Extra instructions, sometimes a net loss |

Measure after each optimization.
A smaller payload that fails one run in three is worse than a
larger payload that fits and runs every time.
### Debugging techniques

| Symptom | Likely area | First check |
|---|---|---|
| Immediate fault at entry | Wrong entry offset or non-executable page | Entry address and page permissions in debugger |
| Fault after decode | Decoder length or key wrong | Compare decoded memory with intended bytes |
| Fault at a call | Alignment or wrong resolved address | Stack alignment and resolved target in debugger |
| Works in harness, fails in target copy | Different entry state or mitigations | Diff harness settings against target build |
| Intermittent success | Address-dependent bytes or uninitialized register | Run with varied load addresses and cleared registers |
| Bad byte appears only in transit | Parser or transport transform | Capture bytes after the transform, not before |

## Tooling

> [!TIP]
> Use ordinary, well-known tool categories. Do not assume a specific local installation path; verify what the lab machine actually provides before relying on it.

| Category | Examples of the kind of tool | Used for |
|---|---|---|
| Terminal and shell | A POSIX shell or PowerShell, core file utilities | File handling, hashing, byte scans |
| Assembler | NASM, GNU as, MASM, or a cross-assembler for the target | Turning source into bytes |
| Compiler for harness | GCC, Clang, or MSVC in the lab | Building the test harness only |
| Disassembler | objdump, a standalone disassembler, or a GUI analysis platform | Verifying emitted bytes against intent |
| Debugger | GDB, LLDB, WinDbg, or an architecture emulator debugger | Breakpoints, register and memory inspection |
| Hex editor | Any editor that shows offset, hex, and ASCII together | Manual byte inspection and patching |
| Emulator | A CPU emulator for the target architecture | Testing when hardware or bitness is unavailable |
| Byte tooling | A scripting language with a bytes type | Bad-byte scans, encoders, test drivers |
| Payload frameworks (concept) | Framework payload generators and encoders | Comparison baselines only; understand output before use |
| Version control | A private lab repository | Freezing tested source with its hash and notes |

Tooling rules:

- Pin the assembler and its flags in the notes; output differs
  between assemblers and between flag sets.
- Always disassemble your own output; never trust source alone.
- Keep the debugger launch configuration with the test log.
- Treat framework-generated output as untrusted until you have read
  its disassembly and scanned its bytes yourself.
- Never install tooling from an untrusted source mid-engagement.

## Evidence & reporting

Report in the chain: Evidence -> Finding -> Path.

Evidence is the raw, checkable material:

- Hash of the target binary copy and of the payload bytes tested.
- Assembler source and the disassembly listing of the final bytes.
- Constraint sheet: size budget, forbidden bytes, architecture.
- Bad-byte scan output for the final byte stream.
- Debugger trace showing entry, decode result, and success marker.
- Reliability table: runs attempted, runs passed, configuration.
- Harness source and its settings for mitigations and permissions.

Finding states what the evidence proves, in bounded language:

- Name the exact build and configuration tested.
- Name the delivery context in the lab, not in general terms.
- State the success rate, not only that it succeeded once.
- State which mitigations were present and which were absent.
- State what was not tested.

Path explains how the result was reached and how it could be
reached again or closed:

- The phase-by-phase route from constraint sheet to final test.
- The decision points: why encoding was or was not used, why a
  resolution method was chosen, and what alternatives failed.
- The defensive change that would break this path, such as
  enforcing non-executable memory or removing the vulnerable copy
  path.
- The retest steps a reviewer can run from the saved materials.

Example finding shape:

```text
Evidence: Debugger trace and byte scan for payload hash [recorded],
run 10 times in harness version [recorded] against target build
[recorded], with non-executable stack enabled.
Finding: Controlled bytes reached execution and produced the local
marker in 10 of 10 runs under that configuration. No network or
shell behaviour was tested or observed.
Path: Bytes entered through the lab copy path described in the
constraint sheet; execution followed the position-independent core
and decoder documented in the listing. Enforcing [named control]
on the copy path removes the entry condition.
```

Never report:

- A success claim without the configuration it succeeded under.
- A size or bad-byte claim without the scan that supports it.
- A mitigation bypass claim from a test where the mitigation was
  disabled.
## Defence notes

Understanding shellcode is primarily valuable for stopping it.

| Defence | What it breaks | Notes |
|---|---|---|
| Non-executable stack and heap (NX / DEP) | Direct execution of injected data | Forces attackers toward code-reuse; still a major raise in cost |
| Write-xor-execute page policy | Self-modifying decoders | A page that is writable should not become executable silently |
| Control-flow integrity / enforcement | Hijacked instruction pointer reaching payload | Coverage and policy quality decide real strength |
| Stack canaries | Simple linear stack overwrites reaching a return address | Does not stop every write primitive |
| Address space layout randomization | Fixed addresses for code and data | Strength depends on entropy and info-leak absence |
| Sandbox and least privilege | Impact after execution | A contained process limits what a marker could become |
| Memory scanning and behaviour monitoring | Decoder loops and unusual executable private pages | Tune on lab payloads with known ground truth |
| Signed code and module policy | Loading unsigned second stages | Policy exceptions are the weak point |
| Input length and format validation | The delivery of controlled bytes at all | The cheapest fix is at the vulnerable copy or parse |

Detection ideas for defenders:

- Alert on private memory that is both writable and executable.
- Alert on threads starting in unbacked or unsigned memory.
- Log process memory permission changes that add execution to a
  data page.
- Test detections with documented lab payloads, not with live
  samples from untrusted sources.
- Pair memory signals with the preceding parse or copy anomaly;
  either alone produces noise.

For a vulnerability report, recommend fixing the root cause first.
Mitigations raise cost; the copy, parse, or lifetime bug is the
reason controlled bytes reached memory in an executable context.
## Common mistakes

- Writing the payload before recording authorization and scope.
- Assuming a load address in code that must be position-independent.
- Trusting assembler source without reading the disassembly.
- Scanning for bad bytes only at the end, then rewriting in a panic.
- Forgetting that the decoder itself must obey the byte constraints.
- Assuming initial register or stack state that the delivery
  context does not guarantee.
- Ignoring stack alignment before a call and blaming the payload.
- Testing once and reporting success without a reliability count.
- Testing with mitigations disabled and reporting the result as if
  they were enabled.
- Using a framework payload without reading its bytes or behaviour.
- Choosing a success marker that needs a network or a real shell
  when a local marker would prove the same point.
- Optimizing for size before the payload is correct.
- Losing failing cases; only the passing run gets saved.
- Leaving payload copies in shared folders, chats, or tickets.
- Reporting a general claim from a single-build test.
## Platform deep dive: Windows x64

### The Windows x64 calling convention in one table

Shellcode that calls a Windows API must obey the Microsoft x64
calling convention exactly; the compiler is not there to fix it.

| Item | Rule |
|---|---|
| Integer arguments 1-4 | RCX, RDX, R8, R9, in that order |
| Integer arguments 5+ | On the stack, above the shadow space |
| Shadow space (home space) | Caller reserves 32 bytes (4 slots) below the arguments before every call, even for functions with fewer than 4 arguments |
| Stack alignment | RSP must be 16-byte aligned immediately before a `call`; at function entry (after the return address is pushed) RSP mod 16 = 8 |
| Return value | RAX (integer or pointer) |
| Volatile registers | RAX, RCX, RDX, R8, R9, R10, R11, XMM0-XMM5: the callee may destroy them |
| Non-volatile registers | RBX, RBP, RDI, RSI, RSP, R12-R15, XMM6-XMM15: preserve them if you use them |
| Red zone | None on Windows. Do not store data below RSP; an interrupt or callback can overwrite it |

The two failures that follow from this table are predictable:
calling an API without shadow space corrupts the callee's local
storage, and calling with a misaligned stack faults inside API code
that uses aligned SSE moves (`movaps`), often several frames away
from the actual mistake.

### Finding kernel32: walking the PEB

Windows shellcode classically locates `kernel32.dll` without any
import table by walking the Process Environment Block. The pointer
chain is documented structure layout, not folklore:

```text
GS:[0x60]                      -> PEB (x64; FS:[0x30] on x86)
PEB + 0x18                     -> PEB_LDR_DATA*  (Ldr)
PEB_LDR_DATA + 0x20            -> InMemoryOrderModuleList (LIST_ENTRY)
```

Key x64 structure offsets, from the public structure definitions:

| Structure | Offset | Field |
|---|---|---|
| PEB | 0x02 | BeingDebugged |
| PEB | 0x10 | ImageBaseAddress |
| PEB | 0x18 | Ldr |
| PEB | 0x20 | ProcessParameters |
| PEB_LDR_DATA | 0x10 | InLoadOrderModuleList |
| PEB_LDR_DATA | 0x20 | InMemoryOrderModuleList |
| PEB_LDR_DATA | 0x30 | InInitializationOrderModuleList |
| LDR_DATA_TABLE_ENTRY | 0x30 | DllBase |
| LDR_DATA_TABLE_ENTRY | 0x40 | SizeOfImage |
| LDR_DATA_TABLE_ENTRY | 0x58 | BaseDllName (UNICODE_STRING) |

Two subtleties break naive walkers:

- Each list link points at the corresponding link field *inside*
  the next entry, not at the entry start. When following
  InMemoryOrderModuleList, the link pointer is the entry base plus
  0x10, so DllBase sits at link + 0x20 and the BaseDllName buffer
  pointer sits at link + 0x50 (entry + 0x58, plus 0x08 for the
  UNICODE_STRING Buffer field). Code that forgets the link offset
  reads plausible-looking garbage and faults later.
- Module order is not guaranteed. The executable is typically
  first in load order and `ntdll.dll` early, but a robust walker
  compares names instead of assuming a fixed position such as
  "third entry is kernel32". Name comparison must handle the
  UNICODE_STRING form: Length is a byte count, the buffer is
  UTF-16LE and is not guaranteed to be NUL-terminated.

A walker therefore: reads the list head, follows Flink until it
returns to the head, extracts DllBase for the entry whose
BaseDllName matches the wanted module (case-insensitively, since
loader casing varies), and treats "list exhausted" as a clean,
logged failure rather than walking off into unmapped memory.

### Parsing the export address table (EAT)

Given a module base, exported functions are found by parsing the
PE headers in memory. The offsets below are the PE32+ format as
documented by Microsoft:

| Step | Location | Meaning |
|---|---|---|
| 1 | base + 0x3C | e_lfanew: offset of the NT headers |
| 2 | base + e_lfanew | NT headers; first 4 bytes are the signature `PE\0\0` |
| 3 | NT headers + 0x88 | DataDirectory[0].VirtualAddress for PE32+ (24 bytes of signature + file header, plus 0x70 into the optional header) |
| 4 | base + that RVA | IMAGE_EXPORT_DIRECTORY |

IMAGE_EXPORT_DIRECTORY fields used by a resolver:

| Offset | Field | Use |
|---|---|---|
| 0x10 | Base | Ordinal base; subtract from ordinals |
| 0x14 | NumberOfFunctions | Size of the functions array |
| 0x18 | NumberOfNames | Size of the names and ordinals arrays |
| 0x1C | AddressOfFunctions | RVA of DWORD array: function RVA per ordinal |
| 0x20 | AddressOfNames | RVA of DWORD array: RVA per name string |
| 0x24 | AddressOfNameOrdinals | RVA of WORD array: ordinal index per name |

Resolution algorithm:

1. Read NumberOfNames and the three array RVAs; convert every RVA
   to a virtual address by adding the module base.
2. For each name index i, compare the name string (or its hash)
   with the target.
3. On a match, read the WORD at AddressOfNameOrdinals + 2*i to get
   the ordinal index, then read the DWORD at AddressOfFunctions +
   4*index to get the function RVA; the address is base + RVA.
4. Check for a forwarded export: if the function RVA falls inside
   the export directory's own RVA range, the "function" is really
   a forwarder string of the form `Module.Function` (for example
   `NTDLL.Rtl...`) and must be resolved in that other module
   instead of being called. Calling a forwarder string as code is
   an immediate fault on data.
5. Exports available only by ordinal have no name entry; a
   name-based resolver cannot find them by definition.

Hashing names instead of comparing strings saves space and avoids
embedding recognisable API names. The classic ROR-13 hash used in
public exploit literature:

```text
hash = 0
for each byte c of the name, including a final NUL in some variants:
    hash = ROR32(hash, 13)
    hash = hash + c        ; variant: uppercase the byte first
```

Record which variant you used. Variants differ on whether the
terminating NUL is hashed and whether the name is uppercased
first; a hash computed with the wrong variant resolves nothing,
silently. Verify a resolver by resolving a function whose address
the debugger can confirm against the module's real exports.

### Direct and indirect syscalls on Windows

User-mode Windows APIs eventually call into `ntdll.dll` stubs that
load a System Service Number (SSN) and execute `syscall`. Lab
shellcode sometimes studies the stub layer directly:

A clean, unhooked x64 `Nt*`/`Zw*` stub in ntdll has the well-known
shape:

```text
4C 8B D1          mov r10, rcx     ; syscall clobbers rcx, so the
                                   ; first argument is copied to r10
B8 xx xx 00 00    mov eax, <SSN>   ; service number for this build
0F 05             syscall
C3                ret
```

Facts that govern any work at this layer:

- SSNs are not stable constants. They change between Windows
  releases and sometimes between builds of the same release. A
  number harvested on one build is a wrong number on another, and
  a wrong number usually returns an error status rather than
  faulting, which makes the bug easy to miss.
- SSNs can be recovered at runtime from the stubs of a clean
  in-memory copy of ntdll by reading the immediate in the
  `mov eax, imm32` of the wanted stub. Techniques published as
  Hell's Gate read the target stub; Halo's Gate reads a
  neighbouring stub and adds or subtracts the neighbour distance
  when the target stub is hooked (its first bytes replaced by a
  jump, typically `E9`).
- A *direct* syscall executes the `syscall` instruction from the
  payload's own memory. A *direct* stub is small, but the return
  address and the `syscall` instruction itself sit outside ntdll,
  which is exactly what behavioural sensors look for.
- An *indirect* syscall executes the `syscall` instruction inside
  ntdll by jumping to the `0F 05` inside a real stub after loading
  R10 and EAX. The instruction pointer during the transition then
  matches normal API traffic more closely, at the cost of needing
  to locate a suitable `syscall; ret` site in the loaded ntdll.
- Either way the NT API uses the same argument registers as the
  Win32 convention for the first four arguments, returns an
  NTSTATUS in EAX (negative values are errors, tested with the
  sign flag, not with a NULL check), and provides none of the
  Win32 layer's conveniences such as ANSI-to-wide conversion or
  last-error translation.

For a lab proof, prefer the documented Win32 API resolved through
the EAT unless the syscall layer itself is the object of study;
record the build number next to any SSN used, exactly as you
would record a hash variant.

## Platform deep dive: Linux x86-64

### The syscall interface

Linux x86-64 shellcode needs no resolution at all: the kernel is
reached with a fixed instruction and a published number table.

| Item | Rule |
|---|---|
| Instruction | `syscall` (bytes `0F 05`) |
| Syscall number | RAX |
| Arguments 1-6 | RDI, RSI, RDX, R10, R8, R9 (note: R10, not RCX, for argument 4) |
| Return value | RAX; errors are negative values in the range -1 to -4095 (an errno negated) |
| Clobbered | RCX (return address) and R11 (saved RFLAGS) are destroyed by the instruction itself |
| Calling convention for library calls | System V AMD64: RDI, RSI, RDX, RCX, R8, R9, then stack; 16-byte stack alignment before `call` |

Common syscall numbers on x86-64 Linux (from the kernel's
`syscall_64.tbl`; verify against the target kernel's table, since
other architectures use different numbers):

| Number | Name | Typical shellcode use |
|---|---|---|
| 0 | read | Read from a descriptor |
| 1 | write | Write a marker or output |
| 2 | open | Open a file by path in RDI |
| 3 | close | Release a descriptor |
| 9 | mmap | Allocate memory with chosen permissions |
| 10 | mprotect | Change permissions on existing pages |
| 21 | access | Page probing by classic Linux egghunters |
| 33 | dup2 | Redirect descriptors in staged proofs |
| 35 | nanosleep | Timing and retry loops |
| 41 | socket | Create a socket (AF_INET = 2, SOCK_STREAM = 1) |
| 43 | connect | Connect a socket to a sockaddr in RSI |
| 59 | execve | Execute a program image |
| 60 | exit | Terminate the process with a code |
| 231 | exit_group | Terminate all threads |
| 257 | openat | Open relative to a directory descriptor |

### Recurring Linux patterns (shapes, not payloads)

**execve shape.** RAX = 59, RDI points to a NUL-terminated path
string, RSI points to a NULL-terminated argv array of pointers,
RDX points to envp (or is NULL). The classic position-independent
trick builds `/bin/sh` and the argv array on the stack with pushes,
so no absolute address and no embedded string address is needed:
the stack pointer after the pushes *is* the pointer to use. The
failure mode to test for is a missing NUL terminator: the string
must be exactly 8-byte aligned pushes or padded so the terminator
lands where the kernel expects it.

**connect shape.** RAX = 41 for socket (RDI = 2 for AF_INET,
RSI = 1 for SOCK_STREAM, RDX = 0), keep the returned descriptor
from RAX, then RAX = 43 for connect with RDI = descriptor and RSI
pointing at a `sockaddr_in` built on the stack: family (2 bytes),
port (2 bytes, network byte order — the port must be byte-swapped),
address (4 bytes, network byte order), then 8 zero bytes. Most
connect-shape bugs are endianness bugs in the port or address
fields, and they present as "connection refused or unreachable"
rather than as faults, so verify the built structure in the
debugger before blaming the network path. In a lab, connect only
to the lab listener named in the scope record.

**mprotect shape.** When a decoder must write into memory that is
executable but not writable (or the reverse), RAX = 10, RDI = the
page-aligned start, RSI = length rounded up to whole pages,
RDX = the new protection bits (PROT_READ = 1, PROT_WRITE = 2,
PROT_EXEC = 4). Two rules: the address must be aligned down to a
page boundary (4096 on standard builds) or the call fails with
EINVAL, and changing permissions is itself a strong telemetry
event (see Detection surfaces). Prefer allocating correctly with
mmap (RAX = 9) in a harness over flipping permissions in place.

### Linux-specific discipline

- There is no loader to fix up anything: a payload that references
  its own data must compute the address from the instruction
  pointer (`lea reg, [rel label]` on x86-64, or the call-pop shape
  on 32-bit x86).
- Initial stack state at process entry is defined by the kernel
  (argc, argv, envp on the stack), but shellcode entered through a
  vulnerability inherits whatever the vulnerable code had in its
  registers — assume nothing except what the delivery context
  guarantees, exactly as on Windows.
- Signals replace structured exception handling: a bad memory
  probe raises SIGSEGV and kills the process unless a handler was
  installed first. This is why Linux egghunters probe with a
  syscall instead of touching memory directly.

## Platform deep dive: ARM64 (AArch64) fundamentals

ARM64 appears in CTF challenges, mobile targets, and embedded
labs. Its model differs from x86 in ways that invalidate habits:

| Property | ARM64 rule |
|---|---|
| Instruction size | Fixed 4 bytes, 4-byte aligned; a misaligned entry address faults immediately |
| General registers | X0-X30 (64-bit) with W0-W30 as their 32-bit low halves; XZR/WZR is the zero register; SP is separate |
| Procedure call arguments | X0-X7, return value in X0 (AAPCS64) |
| Linux syscall number | X8 |
| Linux syscall arguments | X0-X5 |
| Linux syscall instruction | `svc #0` (encoding bytes `01 00 00 D4` little-endian) |
| Link register | X30 (LR): `bl` writes the return address to X30 instead of pushing it; leaf code can `ret` directly, nested code must save X30 |
| Position independence | `adrp` loads a page-relative base (plus `add` for the in-page offset); `adr` for nearby data; no call-pop trick is needed or used |
| Literal data | `ldr reg, =value` creates a literal pool entry in compiled code; hand-written shellcode usually builds constants with `mov`/`movk` instead |

Selected Linux ARM64 syscall numbers (generic syscall table used
by arm64; they differ from x86-64 — execve is 221, not 59):

| Number | Name |
|---|---|
| 56 | openat |
| 57 | close |
| 63 | read |
| 64 | write |
| 93 | exit |
| 198 | socket |
| 203 | connect |
| 215 | munmap |
| 221 | execve |
| 222 | mmap |
| 226 | mprotect |

ARM64 traps for x86-trained developers:

- **Null bytes are common and often unavoidable in small stubs.**
  AArch64 encodings frequently contain `00` bytes (for example
  `svc #0` above). A no-null-byte constraint on ARM64 is a major
  design problem, not a quick substitution exercise, and is a
  legitimate reason to conclude a constraint set is infeasible.
- **Self-modifying code needs explicit cache maintenance.** The
  instruction and data caches are not coherent. After a decoder
  writes instructions, the core must clean the data cache to the
  point of unification (`dc cvau` over the range), invalidate the
  instruction cache (`ic ivau`), then execute `dsb ish` and
  `isb` before branching into the decoded bytes. Skipping this
  runs stale instructions — a crash cause that looks random and
  disappears under some debuggers, which often flush caches on
  their own.
- **Stack alignment is stricter in effect.** SP must be 16-byte
  aligned when used as a base for aligned accesses and at public
  interfaces; misaligned SP faults on many loads and stores.
- **Thumb does not exist here.** AArch64 has no 16-bit instruction
  mode switch of the ARM/Thumb kind; do not carry over 32-bit ARM
  egghunter or decoder shapes unchanged. 32-bit ARM and Thumb are
  separate targets with their own rules.

## Staged versus stageless design

| Property | Stageless (single stage) | Staged (stager + stage) |
|---|---|---|
| What is delivered | The complete payload in one byte stream | A small first stage that loads a larger second stage |
| Size at the delivery point | Large; must fit the whole space budget | Small stub; the second stage is not size-bound by the initial hole |
| Reliability | One transfer, one chance to fail | Depends on the second transfer succeeding (read loop, framing, length handling) |
| Constraint surface | Whole payload must satisfy bad-byte rules | Only the stub must satisfy them; the stage can use bytes the transport forbids, if the channel that carries it allows them |
| Failure mode | Does not fit, or contains a bad byte | Stage transfer truncated, mis-framed, or blocked; stub waits or loops forever |
| Detection surface | One large, possibly high-entropy blob | Small stub plus a distinctive fetch-and-execute pattern |
| Lab preference | Default choice: fewer moving parts, easier to prove | Only when the space budget forces it |

Stager mechanics worth recording when a staged design is forced:

- The stub needs a length convention: a fixed expected size, a
  length prefix read first, or a delimiter. A stub that guesses
  the length reads into adjacent memory or stops early.
- Partial reads are normal on stream transports. A correct read
  loop accumulates until the expected count arrives; a single
  read call treated as complete is the most common staged-payload
  bug in lab write-ups.
- The stub must place the stage somewhere executable, which on a
  modern target means an allocation or permission change — the
  same telemetry-heavy operations discussed under Detection
  surfaces. In a harness, allocate the stage buffer with the
  final permissions from the start.
- Test the stub against a stage that is only a marker first.
  Debugging stub, transport, and stage simultaneously triples
  the fault space.

## Egghunters

An egghunter is a small search stub used when the payload itself
is placed somewhere unknown in memory (for example in a large
input buffer) and only a tiny controlled region is directly
reachable. The hunter scans memory for a distinctive tag — the
"egg", conventionally the same 4-byte value repeated twice in a
row (8 bytes total) immediately before the real payload — and
transfers control to the bytes after the tag.

Why the tag is doubled: the hunter's own code contains the tag
once (as the comparison constant). A single-tag search would find
the hunter itself. Requiring two consecutive copies means the
only match is the marker placed in front of the payload.

| Design point | Practice |
|---|---|
| Tag choice | A 4-byte value unlikely to occur naturally and free of forbidden bytes |
| Scan safety | Never dereference an unprobed page; one bad read without protection ends the process |
| Windows probing | Classic hunters rely on structured exception handling around the probe, or on validating the page before touching it; an unhandled access violation during the scan is the classic failure |
| Linux probing | Classic 32-bit hunters use the `access` syscall (number 33 on x86) against the address: the kernel returns EFAULT for an unmapped page without delivering a signal, so the hunter can skip bad pages safely |
| Page stepping | On a fault or EFAULT, advance by one page (4096) and retry; inside a valid page, advance byte by byte |
| End condition | Match found: jump to tag + 8. No match: the scan must have a defined end (address wrap or a bound), not an infinite loop |
| Alignment | On strict-alignment architectures the comparison load itself can fault on a valid page; scan with byte loads there |

Egghunter costs to state in the report: the scan touches many
pages (a loud memory-access pattern), the doubled tag is a strong
signature for scanners, and the technique only solves the
*location* problem — the found payload still faces every
mitigation the target has.

## Reflective conversion concepts (sRDI-style)

A reflective loader converts a compiled DLL into a position-
independent blob that can load itself in memory without the
operating system's loader. The public reference design is sRDI
(Shellcode Reflective DLL Injection); the concepts, in order:

1. **Bootstrap stub.** A small shellcode prefix is prepended to
   the raw DLL bytes. Its only jobs are to find its own base
   (call-pop or equivalent) and to pass the base and a chosen
   bootstrap function identifier to the loader routine appended
   to the DLL.
2. **Manual PE mapping.** The loader copies the DLL's headers and
   each section from the raw layout to the memory layout (raw
   offsets differ from virtual offsets; section alignment and
   size fields in the optional header govern this), allocating
   memory with the per-section protections taken from each
   section's characteristics.
3. **Relocations.** If the image did not land at its preferred
   ImageBase, the loader walks the base-relocation directory and
   applies each fixup (on x64, predominantly DIR64 entries adding
   the delta between actual and preferred base).
4. **Import resolution.** The loader walks the import directory,
   loads each referenced module (or finds it already loaded), and
   fills the Import Address Table by resolving each name or
   ordinal — the same EAT parsing described earlier, run in the
   opposite direction.
5. **TLS callbacks and entry point.** TLS callbacks, if present,
   run before the entry point; then the loader calls DllMain with
   DLL_PROCESS_ATTACH, and optionally an exported function the
   bootstrap named.
6. **Cleanup options.** Variants can header-stomp (overwrite the
   mapped headers after loading) or leave them; the choice
   changes both reliability and the forensic picture.

What reflective conversion does *not* do: it does not register
the module in the loader's module lists (the PEB walk above will
not find it — itself a detection signal, since memory scanners
compare executable private pages against the module list), it does
not make the DLL's code position-independent by itself (the loader
supplies the mapping the OS loader normally supplies), and it does
not remove the need to test the exact DLL build: import tables,
TLS, and exception directories (x64 unwind data must be registered
with RtlAddFunctionTable by loaders that want exceptions to work)
all vary by build.

For lab purposes, treat a converted blob as a new artifact:
re-run the bad-byte scan (the prepended stub and the DLL's raw
bytes are one stream now), re-measure size, and re-test from the
harness. A DLL that loads normally under the OS loader failing
under a reflective loader usually points at relocations, imports,
or TLS — in that order.

## Encoder and decoder construction in depth

### Anatomy of a decoder stub

Every self-decoding payload has the same three parts:

```text
[ decoder stub ][ encoded body ]
```

The stub must (1) locate the encoded body without an absolute
address, (2) know or derive its length and the key, (3) transform
each byte in place, and (4) transfer control to the first decoded
byte. The standard x86 layout uses a short jump over the decoder
to a `call` back into it, so the call pushes the address of the
encoded body — the call-pop pattern doing double duty as both
address discovery and control flow:

```text
        jmp   short get_body      ; skip over the decoder
decode: pop   esi                   ; ESI = address of encoded body
        ; ... loop over ECX bytes at ESI, keyed transform ...
        jmp   esi                   ; run the decoded body
get_body:
        call  decode              ; pushes address of next byte,
                                  ; which is the encoded body
body:   ; encoded bytes follow
```

On x86-64 the same shape works, but `lea rsi, [rel body]` is
shorter and does not disturb the stack; choose per architecture,
not by habit.

Non-negotiable decoder properties:

- The stub's own bytes must satisfy the bad-byte constraints
  *before* encoding is considered — the stub is never encoded.
- The memory holding the body must be writable during decode and
  executable afterwards; record which mechanism guarantees both
  (harness allocation, or a permission change).
- The loop must not decode past the body: one byte too many
  corrupts whatever follows, which may be the harness's data.

### XOR decoders

The single-byte XOR loop in register terms: a pointer, a counter,
and the key held in a register's low byte; each iteration loads a
byte, XORs it, stores it back, advances the pointer, and
decrements the counter until it reaches zero.

Key selection rules:

- The key byte itself must not be a forbidden byte.
- No encoded byte may be forbidden: for every plaintext byte p,
  p XOR key must not be in the bad set. With only 0x00 forbidden,
  the rule reduces to "key must differ from every plaintext byte",
  because p XOR key = 0 exactly when p = key.
- If no single key satisfies all bytes, escalate in order:
  multi-byte rolling key, then a 4-byte key applied with a DWORD
  loop (fewer iterations, but length must be padded to a multiple
  of 4 and the padding bytes decode to harmless filler), then a
  different transform.

A rolling-key decoder adds the position or a key-advance step
inside the loop; a feedback (self-keying) decoder derives the next
key byte from the previous plaintext or ciphertext byte, which
removes any repeating key period from the encoded stream at the
cost of a decoder that cannot be restarted mid-stream.

### Additive and subtractive transforms

When XOR instruction forms contain forbidden bytes in a given
constraint set, addition and subtraction are the usual fallback:
encode with `byte - key` and decode with `byte + key`, or the
reverse. Properties to record:

- Addition wraps modulo 256, so every input byte has exactly one
  output byte and the transform is fully reversible for any key.
- A constant key under addition leaks structure: plaintext 0x00
  maps to the key value itself, so runs of zero bytes (common in
  compiled code) become runs of the key byte — visible and
  scannable. XOR has the identical property (zero maps to the
  key). This is why real encoders roll or feed back the key.
- ADD/SUB decoder loops are the same size as XOR loops; the
  choice between them is driven by which opcodes survive the
  byte constraints, not by strength — none of these transforms is
  encryption, and reports must not call it that.

### Alphanumeric and restricted-alphabet encoders

When the transport accepts only letters and digits (0x30-0x39,
0x41-0x5A, 0x61-0x7A), the constraint applies to the *decoder stub
itself*, which is the hard part:

- Only a small subset of x86 opcodes fall inside the alphanumeric
  range. Useful families include PUSH/POP of registers
  (0x50-0x5F), XOR of certain register/memory forms, and SUB/SBB
  forms whose ModRM bytes stay in range.
- Because AND, SUB, and XOR combinations can synthesise arbitrary
  values from alphanumeric operands, the classic construction
  builds the real decoder's bytes on the stack: start from a
  register whose value is known or forced (for example by ANDing
  two complementary alphanumeric constants to reach zero), then
  repeatedly SUB alphanumeric immediates to manufacture each
  needed byte, and PUSH the results so the stack becomes the
  decoded stub in order.
- Expect the manufactured stub to be several times larger than
  the code it builds, and the encoded body roughly double the
  plaintext (each byte is carried in the low nibble-safe parts of
  two alphanumeric bytes in common schemes). Budget size before
  choosing this route; it is a last resort for a genuinely
  alphanumeric-only channel.
- Every manufactured byte must be checked twice: the instruction
  bytes doing the building are alphanumeric, *and* the operands
  are; a single ModRM or displacement byte outside the set breaks
  the whole construction.

### Encoder verification procedure

1. Encode the body; scan the *encoded* stream for bad bytes.
2. Run the decoder alone in the harness with the body in a
   sacrificial buffer.
3. Dump the buffer and diff it byte-for-byte against the original
   core. Any difference is a decoder bug, not a payload bug —
   fix it before testing the combined stream.
4. Scan the stub bytes separately; then scan stub + body as one
   stream, because transport constraints apply to the whole.
5. Record key, length, and transform in the lab notes with the
   hash of both the plaintext and encoded forms.

## Bad-character analysis workflow

Forbidden bytes must be discovered, not guessed. Transports and
parsers destroy bytes in ways documentation rarely lists
completely (a C string copy stops at 0x00, a line-based parser
also eats 0x0A and 0x0D, a wide-char conversion expands or mangles
high bytes, a case-folding path rewrites ranges).

Procedure:

1. Build a test buffer containing every byte value 0x00-0xFF in
   order, repeated enough times to spot pattern truncation. If
   0x00 cannot even be placed by the input method, that is itself
   the first finding.
2. Deliver the buffer through the *real* input path of the lab
   copy of the target — not by writing memory directly in the
   debugger, which bypasses the very transforms being measured.
3. Break after the copy or parse completes and dump the memory
   where the buffer landed.
4. Compare the dump with the sent buffer position by position.
   Classify each anomaly:

| Observation in memory | Meaning |
|---|---|
| Buffer ends early at a value | That value is a terminator for this path |
| A value is missing and everything after it shifted | The value is stripped |
| A value is replaced by a different value | The value is transformed; record the mapping — a predictable transform can sometimes be used rather than avoided |
| A pair of input bytes became one byte, or one became two | An encoding conversion (for example wide-char) is in the path |
| Everything after a point is garbage or absent | The path crashed or rejected the input partway; bisect by length |

5. Remove the confirmed bad bytes and repeat with a fresh buffer
   of the survivors. One pass is not enough: some paths hide
   later bad bytes behind an early terminator.
6. The final bad set is the union of all rounds, recorded on the
   constraint sheet with the method used.

Pitfalls:

- Testing bytes in a different field or parameter than the one
  that carries the payload invalidates the result; transforms
  are per-path.
- A byte can be safe for the transport but fatal for the parser
  stage after it. Test to the point where execution begins, not
  to the first buffer you can find.
- Keep the raw dumps. "0x0A is bad" without the dump showing the
  truncation is an anecdote, not evidence.

## Testing harnesses in depth

### C loader (Windows and Linux shapes)

A harness is a small program that allocates memory with the
permissions under test, copies payload bytes in, and calls them.
Keep it deliberately boring; every clever feature is a variable
you will later have to rule out.

Windows shape (MSVC or MinGW), reduced to the essential calls:

```c
#include <windows.h>
#include <string.h>
#include <stdio.h>

/* The frozen marker payload from the walkthrough below:
   push 0x2A; pop rax; ret (returns 42, then control comes back) */
unsigned char payload[] = { 0x6A, 0x2A, 0x58, 0xC3 };

int main(void) {
    void *mem = VirtualAlloc(NULL, sizeof(payload),
                             MEM_COMMIT | MEM_RESERVE,
                             PAGE_EXECUTE_READWRITE);
    if (!mem) return 1;
    memcpy(mem, payload, sizeof(payload));
    printf("entry: %p\n", mem);
    ((void (*)(void))mem)();   /* call the payload as a function */
    return 0;
}
```

Linux shape:

```c
#include <sys/mman.h>
#include <string.h>
#include <stdio.h>

/* The frozen marker payload from the walkthrough below:
   push 0x2A; pop rax; ret (returns 42, then control comes back) */
unsigned char payload[] = { 0x6A, 0x2A, 0x58, 0xC3 };

int main(void) {
    void *mem = mmap(NULL, sizeof(payload),
                     PROT_READ | PROT_WRITE | PROT_EXEC,
                     MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (mem == MAP_FAILED) return 1;
    memcpy(mem, payload, sizeof(payload));
    printf("entry: %p\n", mem);
    ((void (*)(void))mem)();
    return 0;
}
```

Harness rules:

- The harness is lab tooling, never a deliverable. Its RWX
  allocation is intentional and documented; do not copy the
  pattern into production code.
- Build the harness in the same bitness as the payload. A 32-bit
  payload in a 64-bit harness faults for reasons unrelated to the
  payload.
- Load bytes from a file argument rather than recompiling for
  every iteration when tests repeat; then log the file's hash at
  start so the run is tied to exact bytes.
- Add a variant that allocates RW, copies, then flips to RX with
  VirtualProtect or mprotect, to test under a W^X configuration
  and to observe which payloads secretly depend on writable code
  (decoders do; pure cores usually do not).

### Python ctypes runner

A scripting runner shortens the edit-assemble-test loop:

```python
import ctypes, sys, hashlib

data = open(sys.argv[1], "rb").read()
print("len", len(data), "sha256", hashlib.sha256(data).hexdigest())

libc = ctypes.CDLL("libc.so.6")          # Linux shape
libc.mmap.restype = ctypes.c_void_p
mem = libc.mmap(None, len(data), 7,      # PROT_READ|WRITE|EXEC = 7
                0x22, -1, 0)             # MAP_PRIVATE|ANONYMOUS
ctypes.memmove(mem, data, len(data))
ctypes.CFUNCTYPE(None)(mem)()            # call it
```

Notes: on Windows the equivalent uses `ctypes.windll.kernel32`
VirtualAlloc and must set restype to a pointer-sized type, or the
returned address is truncated to 32 bits on 64-bit Python — a
classic false crash. Either way, the runner process itself is the
crash domain: run it as a subprocess per test so one faulting
payload does not end the session or lose the log.

### Debugger workflow on RWX memory

1. Launch the harness under the debugger (WinDbg, x64dbg, or GDB)
   and break at the harness's call into the payload, using the
   printed entry address or a breakpoint on the allocation call's
   return.
2. Before stepping in, dump the payload region and diff it
   against the file bytes. Mismatches here mean the harness or
   the transport changed the bytes; stop and fix that first.
3. Record the memory map for the region (in WinDbg, `!vprot` on
   the address; in GDB, `info proc mappings`). Confirm the page
   is actually executable and note whether it is private and
   unbacked — that is the configuration sensors see too.
4. Set a breakpoint at the payload entry and single-step the
   first instructions, watching the registers the core claims to
   set. Step *over* API calls only after their arguments have
   been inspected in registers and on the stack.
5. For a decoder, set a breakpoint (or a hardware write
   breakpoint on the last body byte) at the moment decoding
   completes, dump the region, and diff against the plaintext
   core. This isolates decoder faults from core faults.
6. On a fault, record in this order: faulting address, the
   instruction bytes there, RSP and the value at [RSP], and the
   last API called with its arguments. Most "mystery" crashes
   resolve into one of the causes in the next section once those
   four values are written down.
7. Save the debugger log with the test run's hash. A trace that
   cannot be tied to exact bytes is not evidence.

## Size optimisation in depth

Beyond the general techniques table earlier, the byte-level
savings that recur in real x86-64 work:

| Idiom | Bytes | Replaces | Notes |
|---|---|---|---|
| `xor eax, eax` | 2 | `mov eax, 0` (5) | Also the canonical zeroing idiom; flags change |
| `push imm8; pop reg` | 3 | `mov reg, imm32` (5-7) | imm8 is sign-extended; only for small values in range |
| `cdq` | 1 | Zeroing or sign-extending EDX manually | EDX becomes the sign extension of EAX — exactly what division and some syscall argument setups need, and wrong when it is not |
| `xchg eax, reg` | 1 | `mov eax, reg` (2) | When destroying the source register is acceptable |
| Short jumps (`EB`, conditional `7x`) | 2 | Near jumps (5-6) | Target must be within -128..+127 bytes |
| `loop` instruction | 2 | `dec ecx; jnz` (4) | Only when ECX is genuinely the counter and flags side effects are acceptable |
| Reuse syscall/API leftovers | 0 | Reloading constants | Example: a descriptor returned in RAX is already in place for the next call's RDI after one `mov rdi, rax` — plan the register map around the chain, not per call |
| String instructions with `rep` | 2-3 | An explicit copy loop | Needs DF cleared and counts/pointers staged; wins grow with length |

Process rules:

- Optimise last, from a working payload, one idiom at a time,
  re-running the full reliability loop after each change.
- Keep the unoptimised source. The report should be able to show
  the readable version; the optimised bytes are the artifact.
- Track the size budget as (budget, current, headroom) on the
  constraint sheet. An optimisation that saves 3 bytes and adds a
  build-specific assumption is a trade, and the sheet should say
  so.

## Common crash causes and fixes

| Symptom | Root cause | Fix |
|---|---|---|
| Fault on the very first byte | Page not executable, or entry offset wrong | Verify page protection in the debugger; confirm the entry is the first intended byte, not a header or a length prefix |
| `movaps` fault inside an API | Stack misaligned at the call | Adjust RSP so it is 16-byte aligned before `call`; account for the decoder's pushes |
| API corrupts its own arguments | No shadow space reserved (Windows x64) | Reserve 32 bytes before every call, even with fewer than 4 arguments |
| Crash after a successful API call | Non-volatile register destroyed | Save and restore RBX, RBP, RDI, RSI, R12-R15 around the core when returning to a caller |
| Resolved "function" faults instantly on data bytes | Forwarded export treated as code, or hash-variant mismatch resolved the wrong name | Check the forwarder range test; verify the resolved address in the debugger against the real export |
| Works when the debugger is attached, fails standalone | Uninitialised register that the debugger happens to zero; timing; or ARM64-style cache staleness | Zero registers explicitly at entry; test with registers deliberately poisoned in the harness |
| Decoder output differs from the core | Wrong length, key, or start pointer; or the loop ran one iteration too many | Isolate-test the decoder and diff memory, per the verification procedure |
| Crash at the end of the payload | Fell off the end into adjacent data instead of returning or exiting | End with an explicit return path, exit call, or intentional breakpoint in the lab build |
| Intermittent crash at different addresses each run | ASLR-dependent absolute address left in the code, or a delta-offset error | Grep the listing for absolute references; recompute the delta from the actual load address |
| Return succeeds but the harness dies afterwards | Stack imbalance: pushes without matching pops before `ret` | Balance the stack; check RSP at the return against RSP at entry |
| Syscall returns a large negative value, then a crash using the "result" | Error return treated as a pointer or descriptor | Test RAX for the error range (-1..-4095 on Linux, negative NTSTATUS on Windows) before using it |
| Payload works in the harness, dies instantly in the target context | Entry register/stack state differs, or the target enforces CET/CFG/ACG the harness does not | Diff entry state between the two contexts; label results by mitigation configuration instead of assuming transferability |

## Detection surfaces

Defenders and lab reviewers should know exactly what a payload
looks like to a sensor; it is also the checklist for writing
honest detection notes.

| Surface | What the sensor sees | Notes |
|---|---|---|
| Private RWX memory | An unbacked, non-image page that is writable and executable | Rare in legitimate code outside JITs; the single strongest simple signal, and the reason harnesses allocate exactly this |
| Permission flips | VirtualProtect/mprotect changing a data page to executable | Logged by ETW and endpoint sensors; staged and decoding payloads usually need one |
| Thread start address | A thread beginning in unbacked or unsigned memory | Normal threads start inside signed images |
| High entropy content | Encoded or packed regions measure near 8 bits of entropy per byte | Shannon entropy above roughly 7.2 in a small executable region is suspicious; plain code typically measures lower and varies by region |
| Module-list mismatch | Executable private memory that belongs to no loaded module | Reflective loads appear here: present in memory scans, absent from the PEB module lists |
| Direct syscall telemetry | A `syscall` executed with the return address outside ntdll | Kernel and EDR telemetry can capture the calling stack; indirect syscalls reduce but do not erase stack evidence |
| Unusual call stacks | Return addresses pointing into private memory in an API's stack trace | Stack walking is a standard EDR check; a payload calling APIs from RWX memory exposes it |
| Egg/tag signatures | The doubled 4-byte egg, known decoder loop byte patterns, ROR-13 hash loops | Static signatures target exactly the shapes described in this skill |
| Behavioural sequence | Allocation, write, permission change, thread or call into the region, in quick succession | Sequence correlation survives byte-level changes that defeat static signatures |

Entropy note for reports: compute entropy over the exact region
claimed, and state the region size. A 40-byte decoder has no
meaningful entropy statistic; quoting one anyway is a gimmick
number, and this skill's standard is measured claims only.

## Worked walkthrough: a harmless marker payload, byte by byte

The payload below does exactly one thing: it returns the value
42 (0x2A) to its caller. It is the smallest complete proof that
controlled bytes executed and control returned cleanly — the
marker used in Phase 1 of the workflow, before any capability is
added.

```text
Offset  Byte(s)     Instruction        Effect
0x00    6A 2A       push 0x2A          Push the sign-extended byte 42
                                       onto the stack; RSP decreases by 8
0x02    58          pop rax            RAX = 42; RSP increases by 8,
                                       stack balanced again
0x03    C3          ret                Pop the return address the
                                       harness's call pushed, and
                                       resume the harness
```

Total: 4 bytes.

Byte-level observations a reviewer should be able to reproduce:

- **Position independence.** There is no address anywhere in the
  stream, so the bytes work at any load address unchanged. This
  is the property the whole skill is about, visible in miniature.
- **Bad-byte scan.** The stream is `6A 2A 58 C3`. It contains no
  0x00, no 0x0A, no 0x0D — it passes the common forbidden sets
  without any encoding. The naive form `mov eax, 42; ret`
  (`B8 2A 00 00 00 C3`, 6 bytes) contains three zero bytes; the
  push/pop form is both smaller and cleaner, which is why the
  idiom appears in the optimisation table.
- **Stack discipline.** Push and pop cancel out, so RSP at `ret`
  equals RSP at entry — the return path works. A version missing
  the pop would return to address 0x2A and fault; that failure is
  in the crash table above, deliberately reproducible in the
  harness as an exercise in reading fault addresses.
- **Debugger expectation.** Break at entry: RSP points at the
  harness's return address. Step once: [RSP] now sits 8 bytes
  lower and holds 0x2A. Step again: RAX reads 0x000000000000002A.
  Step the `ret`: execution is back in the harness, which prints
  or asserts the returned marker through its own calling
  convention path.
- **What it proves and does not prove.** It proves byte delivery,
  executable context, and a clean return — nothing about API
  resolution, syscalls, or mitigations. Reports must claim
  exactly that and no more; capability claims come from later
  phases, each added one at a time and re-walked the same way.

Extending the walkthrough habit: for any new core, produce this
same table — offset, bytes, instruction, effect — from the
disassembly listing before the payload is run. If a row cannot be
written, that instruction is not understood yet, and running the
payload anyway is guessing.

### Running it end to end (Linux x86-64 lab)

The table above is the reading; this is the execution. Everything
runs locally on tester-owned code: assemble the marker, inspect the
bytes, run them in a harness that maps them executable, and check
the returned value. No target process, no network, no capability
beyond returning 42.

Assembly source, `marker.s` (GNU assembler syntax):

```asm
    .text
    .globl _start
_start:
    push $0x2a
    pop %rax
    ret
```

Harness, `harness.c` -- reads a payload file, maps it
read/write/execute in its own process, calls it, and reports the
return value:

```c
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
int main(int argc, char **argv) {
    if (argc != 2) { fprintf(stderr, "usage: %s marker.bin\n", argv[0]); return 2; }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror("fopen"); return 2; }
    unsigned char buf[4096];
    size_t n = fread(buf, 1, sizeof buf, f);
    fclose(f);
    if (n == 0) { fprintf(stderr, "empty payload\n"); return 2; }
    void *mem = mmap(NULL, 4096, PROT_READ|PROT_WRITE|PROT_EXEC,
                     MAP_PRIVATE|MAP_ANONYMOUS, -1, 0);
    if (mem == MAP_FAILED) { perror("mmap"); return 2; }
    memcpy(mem, buf, n);
    long (*fn)(void) = (long (*)(void))mem;
    long result = fn();
    printf("marker=%ld bytes=%zu\n", result, n);
    return result == 42 ? 0 : 1;
}
```

Build, inspect, and run:

```sh
as --64 -o marker.o marker.s
objcopy -O binary -j .text marker.o marker.bin
od -An -tx1 marker.bin
objdump -D -b binary -m i386:x86-64 marker.bin
gcc -Wall -Wextra -O2 -o harness harness.c
./harness marker.bin; echo "exit=$?"
```

Expected output:

```text
 6a 2a 58 c3
marker.bin:     file format binary

Disassembly of section .data:

0000000000000000 <.data>:
   0:	6a 2a               	push   $0x2a
   2:	58                  	pop    %rax
   3:	c3                  	ret
marker=42 bytes=4
exit=0
```

Three checks close the loop. The byte dump matches the table
(`6A 2A 58 C3`) and contains no `00`, `0A`, or `0D`. The
disassembly of the final bytes -- not the source -- reads as the
three intended instructions. The harness returns the marker and
exits 0, and re-running it is deterministic. That is the complete
proof this payload can offer: controlled bytes executed in an
executable context and returned cleanly. Anything beyond it --
API resolution, syscalls, mitigation behaviour -- is a later
phase, added one capability at a time and re-walked the same way.

## Sources & references

- MITRE ATT&CK T1055, Process Injection (and sub-techniques):
  the shared vocabulary for where payload execution sits in an
  intrusion, and its detection data sources.
  https://attack.mitre.org/techniques/T1055/
- Intel 64 and IA-32 Architectures Software Developer's Manual:
  instruction encodings, push/pop/ret semantics, and the
  system-call instruction behaviour behind the x86-64 material.
  https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html
- Arm Architecture Reference Manual for A-profile architecture:
  A64 instruction encoding and exception model behind the ARM64
  fundamentals section.
  https://developer.arm.com/documentation/ddi0487/latest/
- Linux man-pages project: `mmap(2)`, `mprotect(2)`,
  `ptrace(2)`, and the syscall references used by the harness
  and Linux deep dive. https://man7.org/linux/man-pages/
- System V Application Binary Interface, AMD64 Architecture
  Processor Supplement: calling convention, stack alignment,
  and red-zone rules the payload must respect.
  https://gitlab.com/x86-psABIs/x86-64-ABI
- Microsoft Learn, Windows x64 calling convention and PEB/TEB
  structure documentation: the register and loader-structure
  facts behind the Windows deep dive.
  https://learn.microsoft.com/en-us/cpp/build/x64-calling-convention
- NASM documentation: assembler syntax and output formats for
  flat-binary payload assembly. https://www.nasm.us/doc/
- GNU Binutils documentation (`as`, `objcopy`, `objdump`): the
  assemble-extract-disassemble loop used in the walkthrough.
  https://sourceware.org/binutils/docs/
- GDB documentation: breakpoint, register, and memory
  inspection workflow for payload debugging.
  https://sourceware.org/gdb/documentation/
- CWE-119 / CWE-121 (buffer errors) and CWE-94 (code
  injection), MITRE CWE: weakness vocabulary for the
  vulnerability side of the proof. https://cwe.mitre.org/

## Self-check

Before closing the work, confirm each item:

- [ ] Authorization, target, scope, and stop conditions were
      recorded before any active step.
- [ ] The proof and its local success marker were defined first.
- [ ] A constraint sheet lists size, bad bytes, architecture, and
      mitigations for the exact build tested.
- [ ] The harness was tested with trivial and faulting inputs
      before the real payload.
- [ ] Final bytes were disassembled and read, not assumed.
- [ ] A bad-byte scan of the final stream is saved as evidence.
- [ ] Any decoder was tested in isolation and its output compared
      byte-for-byte in the debugger.
- [ ] Reliability is reported as a count over repeated runs.
- [ ] Mitigation configuration is stated for every result.
- [ ] The report follows Evidence -> Finding -> Path.
- [ ] Limits and untested builds are stated plainly.
- [ ] No payload, trace, or copy remains outside the scoped lab
      storage.
- [ ] Defence notes name a root-cause fix, not only mitigations.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-shellcode - payload production line.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_shellcode.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py shellcode --help
```

Sinopsis: `usage: offensive_shellcode [-h] [--msf MSF] [--lhost LHOST] [--lport LPORT] [--infile INFILE] [--platform PLATFORM] [--encoder {xor,rc4,raw}] [--key KEY] [--loader {c,python,none}] [--name NAME] [--out OUT] [--compile] [--list] [--evidence EVIDENCE]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py shellcode --msf 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py shellcode --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--msf MSF` | windows/x64/meterpreter/reverse_tcp |
| `--lhost LHOST` | — |
| `--lport LPORT` | — |
| `--infile INFILE` | pakai blob yang sudah ada |
| `--platform PLATFORM` | — |
| `--encoder {xor,rc4,raw}` | — |
| `--key KEY` | — |
| `--loader {c,python,none}` | — |
| `--name NAME` | — |
| `--out OUT` | — |
| `--compile` | — |
| `--list` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
