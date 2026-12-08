---
name: offensive-shellcode
description: Develop, encode, test, and debug position-independent shellcode for authorized lab, CTF, and exploit-development work when you must prove code execution in a controlled target process.
---

# Shellcode Development

Write, encode, and validate small position-independent payloads in a lab so code execution can be proved, measured, and defended against.

## Overview
Level: Advanced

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

A payload that works once on a developer machine is a hypothesis.
A payload that works repeatedly in a clean harness that matches the
target build, architecture, and mitigations is a finding.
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

Record target, scope, and permission BEFORE any active step.
No assembler run against a target binary, no harness execution, and
no injection test happens until the record below is complete.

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

Scope changes require a new record, not an edit in place.
Note what changed, who approved it, and when.
## Workflow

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

Use ordinary, well-known tool categories.
Do not assume a specific local installation path; verify what the
lab machine actually provides before relying on it.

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
