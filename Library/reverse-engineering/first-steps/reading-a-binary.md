# Reading a Binary

*You are here: Library ▸ Reverse Engineering ▸ First Steps — up to the [First Steps index](README.md) · [Reverse Engineering branch](../README.md) · [Library front door](../../README.md)*

**Level:** <kbd>Going deeper</kbd> — assumes the trunk foundations (Library chapters 01–03); every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"]
    B["Reverse Engineering"]
    C["First Steps"]
    D["Reading a Binary"]
    A --> B --> C --> D
```

Someone hands you a file. It is a program — that much you know — but there is no source code, no manual, and no one to ask. What does it do? This chapter teaches the way a reverse engineer thinks about that question: not a bag of tool tricks, but a discipline of asking careful questions in a careful order, where every answer is evidence and every conclusion can be checked. By the end you will know what a binary actually is, how its own structure narrates what it wants to do, and how to run the loop — hypothesis, evidence, revised hypothesis — that turns an opaque file into an understood one.

**Before you start:** you need a file of your own to practise on (any small program you have the right to examine — one you compiled yourself is ideal), a Linux terminal, and the trunk foundations: what a process is, what the stack and heap are, and how to read hexadecimal. No target files are shipped with this chapter; the reader always works on their own files.

**The full reference:** this chapter is the companion explainer to [General Reverse Engineering](../../../Arsenal/reverse-engineering/reverse-engineering-general/SKILL.md), the skill that carries the complete workflow, the decision tables, and the reporting standard. Everything here is consistent with it; where this chapter simplifies for teaching, the skill is the authority.

> [!NOTE]
> **At a glance:**
> Someone hands you a file with no source and no manual, and this chapter teaches the discipline that closes that gap.
> Believe only what you can verify, work from cheap and safe toward expensive and invasive, and write everything down.
> You will read the container before the code — format, headers, sections, strings, imports, symbols.
> Then you work in two views and two modes until a behaviour model can predict the program on a fresh input.

## 1. The situation: a file you did not write
> **The big idea:** A gap between a running program and everything you do not know about it is closed with evidence, never with guessing.


Reverse engineering begins with a gap. On one side is a program that exists and runs — you can hold its file in your hand. On the other side is everything you do not know: what it does with its inputs, what it decides, what it hides, whether it can be trusted. The work is closing that gap with evidence until you can say, accurately and with proof, "this program behaves like this."

Three habits separate that work from guessing, and they run through everything in this chapter.

First, **the file is the truth, and it is not on your side.** The program does not care whether you understand it. Some programs are merely indifferent; a few are actively deceptive, built to mislead an examiner. Either way, you believe what you can verify — a byte you read, a behaviour you observed — and you label everything else as what it is: a hypothesis.

Second, **work from cheap and safe toward expensive and invasive.** Looking at a file's structure costs nothing and risks nothing. Running it costs a sandbox and risks whatever it decides to do. Patching it — changing its bytes to see what happens — is the most invasive move of all. A good session spends its cheap observations first, because they decide where the expensive ones are worth spending.

Third, **write everything down as you go.** An insight you did not record is an insight you will re-derive next week, or worse, misremember as fact. Professional analysts keep a case folder: the original file untouched, its hash recorded, notes that separate what was *observed* from what was *inferred*. This is not bureaucracy. It is what makes your conclusions checkable — by a colleague, by a reviewer, by yourself in three months.

> [!CAUTION]
> **The gate:** One rule stands above the habits: **only examine what you have the right to examine.** Your own programs, programs you have been engaged to assess, and challenges built for the purpose (the community calls small practice targets *crackmes*) are fair game. Someone else's system, account, or data is a new question of permission, every time. The skill's authorisation gate exists because the techniques in this chapter are powerful precisely where they are legitimate.

## 2. What a binary actually is
> **The big idea:** A binary is a very long number with a structure — the container narrates before the code speaks.


### 2.1 Bytes first: everything is numbers

Open any file — a photo, a song, a program — with a tool that shows raw bytes, and you will see the same thing: rows of numbers, usually written in hexadecimal (base 16), where each byte is a value from 0 to 255. There is no fundamental difference between a text file and a program file at this level. The difference is in *who interprets the bytes, and how*. A text editor interprets them as characters. The processor interprets them as instructions. A program file is simply a file whose bytes are arranged so that a processor can interpret them as a program.

You can see this yourself. On your own practice file:

```bash
xxd sample | head -n 20
```

`xxd` prints each byte as two hexadecimal digits, with the same bytes shown as characters on the right where they happen to be printable. The first bytes of a program file will not look like text, and that is expected — they are a header, which we come to shortly.

> Keep this picture in mind for the whole chapter: **a binary is a very long number with a structure**, and every tool you will meet is a way of viewing that structure at a level humans can think about.

### 2.2 The program is not the whole file

A beginner's natural assumption is that an executable file is machine code from the first byte to the last. It almost never is. A real program file is a *container*: it holds the machine code, yes, but also the program's built-in data (its messages, its tables, its images), instructions for the operating system about how to load it into memory, lists of the outside functions it intends to borrow, and often leftover information from its own construction — sometimes including the names of its internal parts.

This is excellent news. The container's structure is standardised, documented, and readable without running anything. Before you read a single instruction, the container will tell you what kind of program this is, what it is capable of, and where its parts live. <mark>Triage</mark> — the structured first look — is mostly reading the container.

### 2.3 Formats: the three big containers, and the odd ones

The container's layout is its *file format*. The format is announced by the file's first bytes, called its <mark>magic</mark>: a signature the format's specification fixes, which identifies the format regardless of what the file is named. Trust the magic, never the extension — renaming a file changes nothing about what it is.

The three formats that cover most of what a beginner will meet:

**ELF** (Executable and Linkable Format) is the standard program format on Linux, on most Unix-like systems, on Android's native side, and inside countless embedded devices. Its magic is the four bytes `7F 45 4C 46`, which spell `\x7fELF`. An ELF file declares, in its header, the processor it was built for, whether it is a 32-bit or 64-bit program, its *endianness* (the order in which it writes multi-byte numbers — a small fact that corrupts every later reading if you get it wrong), and the address where execution begins.

**PE** (Portable Executable) is the Windows format, for both applications (`.exe`) and libraries (`.dll`). It begins with the letters `MZ` — a signature older than Windows itself, kept for compatibility — and points forward to its real header, marked `PE\0\0`. PE files carry unusually rich extras: a table of imports, a table of exports, and a *resources* section that can hold icons, menus, manifests, and occasionally entire embedded files.

**Mach-O** is the macOS and iOS format. Its header begins with magic values such as `FE ED FA CF` for 64-bit files, and instead of one table of parts it carries a list of *load commands* — instructions to the system's dynamic linker about what to map and link. A "universal" or *fat* Mach-O bundles several complete programs, one per processor family, in a single file; the analyst's first job is to pick the right slice.

Beyond the big three, you will meet:

- **Raw firmware images**: the software of routers, cameras, and microcontrollers, often with no meaningful header at all — just code and data arranged for a specific chip, sometimes containing a whole filesystem of ordinary ELF files inside. Firmware work starts by finding and extracting the pieces, then treats each piece normally.
- **Managed bytecode**: programs for the .NET, Java, or Python runtimes. These are not machine code for a physical processor but for a standardised imaginary one, and they keep far more of the original program's names and structure. They are usually much easier to read — the right move is a decompiler for that runtime, not a native-code tool.
- **WebAssembly modules** (magic `\0asm`): a compact bytecode for browsers and beyond, with explicit imports and exports and unusually clean structure.
- **Scripts and bundles**: text programs (shell, JavaScript, Lua) sometimes packed into self-extracting bundles. The visible loader is rarely the logic; unpack first.

The format decides the tools, the loading story, and the analyst's first assumptions. Identifying it correctly is the first finding of any engagement, and it takes seconds — which is why skipping it is so embarrassing when it happens.

```diff
- Trust the file extension to say what a file is
+ Trust the magic bytes — renaming a file changes nothing about what it is
```

### 2.4 Headers: the table of contents

Every structured format begins with a header: a fixed-layout description of the file that follows. Read a header the way you would read a book's title page and contents together. It tells you the format, the target processor, the word size (32 or 64 bit — this decides how big an address is, and therefore how every structure in the file must be measured), the endianness, the type of file (a runnable program, a library meant to be borrowed, or an intermediate object file), and the <mark>entry point</mark>: the address of the first instruction the system will execute.

That last item deserves a pause. The entry point is rarely the program's "main" function that a programmer would recognise. It is a small start routine provided by the toolchain, which sets up the environment — preparing the borrowed libraries, running initialisers — and only then calls the programmer's main logic. Following the path from entry point to main is one of the first mapping tasks in any analysis, because reading the setup machinery as if it were the program's logic is a classic way to waste a day.

```mermaid
flowchart LR
    A["File on disk: container bytes"]
    B["Header: format, word size, entry point"]
    C["Sections: the linker's fine-grained map"]
    D["Segments: the loader's map with permissions"]
    E["Loader maps segments into memory"]
    F["Running process at the entry point"]
    A --> B --> C --> D --> E --> F
```

### 2.5 Sections and segments: the two maps of the same territory

An ELF or PE file is divided into named regions. Two different maps describe them, and confusing the maps is a common beginner stumble.

*Sections* are the linker's view — the fine-grained division used when the program was assembled. In an ELF file you will typically meet:

- `.text` — the machine code itself. Executable, read-only.
- `.rodata` — read-only data: the program's constant text and tables. This is where its messages live.
- `.data` — data that starts with a value and may change while running.
- `.bss` — space reserved for data that starts as zero. It occupies no room in the file (zeroes are free to describe) but becomes real memory when loaded.
- The *PLT* and *GOT* — small machinery sections through which calls to borrowed library functions are routed. You will not read them first, but their existence explains how imports work at runtime.

*Segments* (in ELF, the *program headers*) are the loader's view — coarser regions, each saying "map these bytes into memory with these permissions: readable, writable, executable, in some combination."

<mark>Permissions</mark> are where the two maps become a security instrument. Ordinary code is readable and executable but not writable; ordinary data is readable and writable but not executable. A segment that is **both writable and executable** is unusual in honest software and routine in self-modifying or packed software — the program intends to write bytes and then run them. Likewise, an entry point that lands in an odd section, or sections whose sizes disagree wildly between the two maps, is a finding in itself. You are not yet reading code. You are reading the program's posture, and posture is evidence.

Mach-O divides its files into segments and sections too, under its own names; the idea — a loader's map with permissions, and a finer map of named parts — is the same.

### 2.6 Two small facts that poison everything if wrong

Two header facts deserve their own warning, because every later measurement inherits them.

**Word size** is the size of the processor's natural unit of work — and, what matters practically, the size of an address. In a 64-bit program an address is 8 bytes; in a 32-bit program, 4. Every data structure you reconstruct, every stack slot you count, every pointer you follow is measured with this ruler. Read a 64-bit program with 32-bit assumptions and nothing is subtly wrong — *everything* is wrong, uniformly, in a way that can look like complexity instead of error.

**Endianness** is the order in which a program writes a multi-byte number into memory: *little-endian* stores the least significant byte first (nearly all Intel/AMD and most ARM systems), *big-endian* stores the most significant byte first (some network processors, older and embedded architectures). The number itself is the same; its byte order in the file is reversed between the two. Get the endianness wrong and every constant you read is garbled — a length of 256 reads as 16,777,216, a recognisable magic value reads as nonsense.

> [!IMPORTANT]
> Both facts are declared in the header, and the professional habit is to *verify* them against something known rather than merely trusting the declaration: find a string whose address the code references, or a constant whose value you can predict, and check that the bytes agree with the header's claim. One verified constant early is worth a day of debugging a model built on a wrong ruler. The skill's triage discipline — confirm from header evidence, verify against a known value — exists because a surprising number of "difficult" targets were simply ordinary targets read with one of these two facts wrong.

A third fact joins them on some architectures: the exact *ABI variant* — the precise agreement about how functions pass arguments (the *calling convention*; see the Glossary). The same processor family can carry more than one such agreement, especially in embedded work. When a program's function calls seem to make no sense, the convention — not the code — is the first suspect.

```mermaid
flowchart TD
    A["3 · First contact: preserve, then look"]
    B["5 · Strings: the program talking in its sleep"]
    C["6 · Imports: the guest list at the door"]
    D["7 · Symbols: names left in, names taken away"]
    E["8 · Disassembly and decompilation: two views"]
    F["9 · The analyst's loop"]
    G["10 · Confirm on the unmodified program"]
    H["14 · The behaviour model, written down"]
    A --> B --> C --> D --> E --> F --> G --> H
```

## 3. First contact: preserve, then look
> **The big idea:** Preserve first: if you cannot prove exactly which file your findings describe, your findings describe nothing.


The workflow's first phase costs five minutes and protects everything after it. The skill calls it *intake and preservation*, and its logic is pure forensics: if you cannot prove exactly which file your findings describe, your findings describe nothing.

Work on a copy, in a working folder of your own, on a file you have the right to examine:

```bash
mkdir -p case1
cp sample case1/sample
cd case1
sha256sum sample
ls -l sample
```

`sha256sum` computes the file's <mark>SHA-256 hash</mark> — a fingerprint such that any change to the file, even one byte, produces a different fingerprint. Record it, with the file's size and where the file came from, in your notes. This is the file's identity for the whole engagement. Every later claim — "at this address, the program compares…" — silently means "in the file with *this* hash, at this address". Analysts who skip the hash eventually discover they have been studying two different builds and merging their findings into fiction.

Now the cheapest question in the field: what kind of file is this, really?

```bash
file sample
```

The <kbd>file</kbd> command reads the magic bytes and the header, and answers with the format, the processor, the word size, and often more: whether the program is dynamically linked (it borrows libraries at runtime) or static (it carries its library code inside itself), and whether it has been <mark>stripped</mark> of its symbols (a term §7 takes up). One line of output, and it has already routed your whole approach: the processor selects the disassembler's language, the linking style predicts how much borrowed code you will meet, and the format tells you which header tools apply.

For an ELF file, the header tools repay a slow look:

```bash
readelf -h sample
readelf -S sample
readelf -l sample
```

`readelf -h` prints the ELF header: class (32/64-bit), data encoding (endianness), machine (processor), type, and the entry point address. `readelf -S` lists the sections with their sizes and permissions. `readelf -l` lists the segments — the loader's map — with theirs. For PE files the equivalents live in `objdump -x` and dedicated PE viewers; for Mach-O, in `otool`. The tool names differ per format; the questions are identical: *what is this, what is it for, how is it laid out, and where does it start?*

> [!TIP]
> Two more triage instruments belong in the first half hour, and each gets its own section below: the program's *entropy profile* and its text. <mark>Entropy</mark> — the measured randomness of its bytes — flags packing: a section whose bytes score near the maximum of 8 bits per byte, in a file with few readable strings and few imports, is the classic silhouette of a program whose real code is compressed or encrypted inside a wrapper. Treat that silhouette as a routing decision, not a verdict: *do not spend hours reading packed bytes statically; plan to let it unpack itself under observation, and analyse what comes out.* Legitimate software (installers, programs carrying large media) can wear the same silhouette, which is why the notes record the evidence, not just the conclusion.

### 3.1 The case folder: small, boring, decisive

Everything you produce lives in one folder, organised the same way every time, so that a second analyst — or you, later, tired — can find anything without asking. A workable layout:

```text
case1/
  original/     the artefact, untouched, exactly as received
  work/         working copies, dumps, and patched experiments
  notes/        the daily log and the curated behaviour model
  scripts/      every script, hook, and solver used, as run
  traces/       tracer output, debugger logs, hook logs
  report.md     the final Evidence -> Finding -> Path report
```

Three rules make the folder worth its keep. The original is never analysed in place and never modified; all mutation happens on copies in `work/`, each with its own hash and a name that says what was done to it. Dumps are named by the *moment* they were taken — `after-unpack`, `at-compare` — because a memory dump without its moment is a photograph without a timestamp. And tool versions are recorded at first use, one line per tool, because decompiler output differs between versions and an unreproducible finding is often just an unrecorded version. The folder is not administration around the work. On any engagement longer than an afternoon, the folder *is* the work — the model and the report are simply its two most polished pages.

## 4. Two ways of asking questions
> **The big idea:** Static and dynamic analysis are two witnesses with opposite blind spots — cross-examine them before believing either.


Everything an analyst does is one of two kinds of asking.

**<mark>Static analysis</mark>** asks questions of the file at rest. What is its structure? What text does it contain? What does this function's code say? Static analysis sees *all* of the program — every path, including the ones that run once a year or only on a competitor's machine — but it sees no live values. It knows what the code *says*, not what the data *was*.

**<mark>Dynamic analysis</mark>** asks questions of the program while it runs. What files does it actually open? What does it send on the network? What are the two values at the moment it decides? Dynamic analysis sees real behaviour and true values, but only on the paths your inputs happened to trigger. The program may have rooms you never entered.

Neither is the "real" analysis. They are two witnesses with opposite blind spots, and the craft's central discipline is cross-examination: a claim from one witness gets checked against the other before it is believed. A function the decompiler says is a password check gets confirmed by watching it decide, live, on a right and a wrong input. A behaviour observed at runtime gets explained by finding the code that produces it. When the two witnesses disagree — and they will — the disagreement is not a problem; it is the most informative moment of the session, because one of your assumptions is wrong and finding out which one is progress.

The ordering matters, too. Static first, because it is safe and because it tells you what to watch for. Dynamic second, in a <mark>sandbox</mark> — an isolated, disposable environment with no real data and no real credentials — because running an unknown program means letting it act, and its first act is its own choice, not yours. The one exception proves the rule: a packed program inverts the order, because its static content is a wrapper; there, a careful dynamic run comes early, purely to obtain the real program, and static analysis resumes on what the run produced.

> [!WARNING]
> Keep the witness metaphor and you will avoid the field's two endemic errors: believing a static reading that runtime would have corrected in a minute, and generalising a dynamic observation ("it connected to this address") into a claim about all runs, when you saw exactly one run, on one input, in one environment. Every dynamic claim in a good report names its input and its environment. Behaviour without a stated input is not reproducible, and what is not reproducible is not yet knowledge.

### 4.1 The sandbox, chosen deliberately

Dynamic work deserves one paragraph of its own, because the environment is part of the evidence. The default sandbox for this workflow is a virtual machine with four properties: **no real data and no real credentials inside it** (anything the target can read must be assumed readable in your report); **network isolated or sinkholed** (the target's first network action should be an observation, not an incident — real network access only when scope explicitly names it); **snapshots taken while clean** (freeze the untouched state before the first run, so every experiment can restart from a known bench); and **shared folders and clipboard disabled or read-only** (no accidental data paths in either direction).

Two smaller settings matter more than beginners expect. The sandbox's *clock* is an input: a program that behaves by date — and date-gated logic is a documented pattern — will give different evidence on different days, so record the clock and timezone of every run. And *instrumentation residue* is an environment too: a run made with hooks injected and bytes patched is a different environment from a clean run, and the notes must say which environment produced which claim. None of this is ceremony. It is what makes the sentence "the program did X" mean the same thing to the analyst who re-runs your work next month.

## 5. Strings: the program talking in its sleep
> **The big idea:** A string is a claim, not a conclusion — the cross-reference is the bridge from a string to knowledge.


The first content question is almost always: what human-readable text does this file contain? Programs carry their messages with them — the prompts they print, the errors they can report, the file paths they know, the addresses they might contact. Extracting that text is the cheapest deep look there is:

```bash
strings sample | less
strings -n 6 sample | sort -u | head -n 100
strings -e l sample | head -n 50
```

The <kbd>strings</kbd> command scans the file for runs of printable characters. `-n` sets the minimum run length (shorter runs are mostly noise). The third command matters more than it looks: `-e l` asks for 16-bit little-endian text — the encoding Windows programs and internationalised software commonly use. Skip it and an entire class of a program's text is invisible to you; the skill's triage list says "both encodings" for exactly this reason.

Raw output is a haystack. The analyst's move is to *cluster*: group what you find by theme and ask what each cluster implies.

- **Messages to the user** sketch the program's features and its failure modes. An error message is a signpost to a branch: somewhere in the code is the condition that produces it.
- **Format strings** — text with placeholders like `%s` or `%d` — are quietly precious: they tell you the types of the values the program was about to print, which tells you what those values *are*.
- **File paths and configuration names** map the program's surfaces: what it reads, what it writes, where it lives.
- **Addresses, hostnames, and protocol fragments** map its network intentions — as surfaces to note, not as places to visit; contacting them is a scope decision, not an analysis step.
- **Version and build leftovers** — compiler banners, library version strings, sometimes a build-machine path in debug information — date and fingerprint the program's construction.

Then the discipline: **a string is a claim, not a conclusion.** Programs contain strings they never use, strings planted as decoys, and strings belonging to borrowed library code that has nothing to do with the program's own purpose. The bridge from a string to knowledge is the <mark>cross-reference</mark> (xref): the list of places in the code that refer to that string. A disassembler builds this index for you. The success and failure messages of a program, followed to the one function that references both, have located more validators than any other single technique in this chapter. Conversely, a string with no cross-references is a rumour; note it and move on.

> [!NOTE]
> And when there are almost no strings at all? That is a finding too. A substantial program with a handful of readable strings is hiding its text — packed, or decoding its strings at runtime from encoded blobs. Your notes should say so, because it reroutes the whole session toward the dynamic unpack-and-observe plan.

### 5.1 Following a string home

Because the string-to-code move is so central, here it is at walking pace, with the reasoning made explicit.

You have clustered the strings and one of them matters to your question — say, the error message a program prints when a check fails. In the disassembler you ask for that string's cross-references: the list of addresses whose instructions refer to the string's address. Typically the list is short — often a single function. That function is now your prime suspect, and the reasoning is worth stating precisely: code that prints "check failed" is code that *knows* a check failed, so the decision that produced the failure is at or near that code. You have not proven the function is the validator. You have earned the right to read it first.

Inside the function, you work backwards from the message. The print call is the end of a branch; follow the branch to the conditional jump that selected it; the comparison feeding that jump is a decision; the values feeding the comparison are the story. Each step is small, checkable, and reversible in your notes. Compare this with the alternative — opening the program at its entry point and reading forward through setup code, library code, and unrelated features, hoping to arrive at the interesting part by stamina. On any program larger than a toy, stamina loses. Anchored search — strings, imports, constants, each followed home through cross-references — is how professionals make large binaries tractable, and it is a habit, not a talent: *never read linearly what you can locate by reference.*

The same move works in reverse. A function you suspect (it calls a comparison routine; it loops over input bytes) can be interrogated by the strings *it* references: error messages enumerate its failure modes one by one, and a format string can hand you the types of its variables. The narration runs in both directions, and the cross-reference index is the dictionary between text and code.

## 6. Imports: the guest list at the door
> **The big idea:** The import table is a capability statement: it says who was invited, not who danced.


A program does not contain everything it needs. It borrows: the operating system opens its files, its libraries encrypt its data, format its output, resolve its network names. The borrowing is declared, in advance, in the file's <mark>import table</mark>: a list of outside functions the program intends to call, by name.

Read the import list as a capability statement. Before a single instruction is read, the guest list tells you what kind of party this is:

- File and directory functions: the program works with files. (Unremarkable — most do.)
- Network functions — socket creation, connection, name resolution: the program talks. To whom is a later question; *that* it talks is already a fact.
- Cryptography functions: something is encrypted, hashed, or signed.
- Process and memory functions of certain kinds — creating processes, writing into other processes' memory, changing memory permissions: capabilities associated with loaders and injection, which deserve a slower look in any program that has no obvious reason to own them.
- Timing and environment-query functions clustered near a program's start: possibly innocence, possibly the program checking whether it is being watched. Context decides, and §10.1 returns to this.

For an ELF file, the dynamic symbol table is where imports live:

```bash
readelf --dyn-syms sample
objdump -T sample
```

> [!NOTE]
> Both print the dynamic symbols — the names the program imports (marked as undefined, `UND`, because their code lives elsewhere) and the ones it exports for others. A related command, `ldd sample`, asks the system's loader which libraries would be loaded — useful, but note honestly that `ldd` works by involving the loader, so on a file you do not trust, prefer the read-only inspectors above; they never execute anything.

Two cautions keep import analysis honest. First, **imports show capability, not behaviour**: a borrowed function may be called once, on a path you never trigger, or be part of a library the program links out of habit. The guest list says who was invited, not who danced. Second, **the list can be thinned deliberately**: a program may import almost nothing and resolve the rest at runtime, by name or even by a hash of the name, precisely so that this section of your triage comes back blank. Few imports plus high entropy plus few strings is the packing silhouette again — three weak signals that, agreeing, become a strong routing decision.

Exports are the mirror image, and they matter when your target is a library rather than a program: the export table is the library's public menu, the list of things it offers callers. When a library exports a function with a descriptive name, it has done some of your surface mapping for you.

## 7. Symbols: names left in, names taken away
> **The big idea:** A stripped binary is the same city with the street signs removed — your navigation method must change, not the city.


When a program is built, its internal parts have names — the programmer's function names, variable names, source file names. The build can keep some of that information in the file, in its <mark>symbol table</mark>, as a courtesy to debuggers and future maintainers. Or the build can *strip* it: remove the symbol table entirely, leaving the code intact and the labels gone.

`file` already told you which case you hold. To see the names when they exist:

```bash
nm sample
nm -D sample
```

<kbd>nm</kbd> lists the symbol table — names with their addresses and kinds. `nm -D` lists only the dynamic symbols (the import/export boundary), which survive stripping because the loader needs them. On a stripped file, plain `nm` answers with "no symbols", and that answer is itself triage: your anchors will have to be strings, imports, constants, and cross-references, and the session will be slower. Budget for it rather than resenting it.

> [!WARNING]
> Symbols deserve one warning that beginners rarely hear: **names are claims by the builder, and builders can be careless or dishonest.** Symbols can be stale (left over from an earlier design), misleading (a function renamed in haste), or, in adversarial software, planted to send you confidently in a wrong direction. Use names as anchors and hypotheses. Verify the important ones against the code they label. A symbol that says `check_password` over a function that never compares anything has told you something — about the symbol, not the function.

The practical consequence of all this: an unstripped program is a map with street names; a stripped one is the same city with the signs removed. The city did not change. Your navigation method must.

### 7.1 Rebuilding the map when the names are gone

In a stripped binary, the analyst manufactures replacement landmarks, in a reliable order of strength:

1. **Imported functions keep their names.** The dynamic symbol table cannot be stripped — the loader needs it — so every borrowed call is still labelled. A function that calls the socket functions and a string-comparison routine is already partly described, whoever wrote it.
2. **Strings keep their addresses.** Every cross-reference from code to a meaningful string names the referencing function by association: this one prints the usage text, that one reports the licence error.
3. **Constants keep their values.** A function built around a published algorithm's table is that algorithm's neighbourhood, whatever it is called.
4. **Library code can be recognised wholesale.** Much of a typical binary is borrowed or statically linked library code with known shapes; signature systems (Ghidra's Function ID, IDA's FLIRT) match those shapes against libraries of known functions and label them in bulk. What remains unlabelled after that pass is disproportionately the program's own logic — which is what you came for. The exclusion must be honest, though: in your surface map, code *identified* as library and code merely *not yet read* are two different lists, and the report's limitations inherit the second one.

> [!IMPORTANT]
> The map you rebuild will never be the builder's map. It does not need to be. It needs to be *yours*: every label earned from evidence, every label's evidence noted, so that the map can be trusted exactly as far as it deserves — which, label by label, you know.

## 8. Disassembly and decompilation: two honesties
> **The big idea:** Disassembly does not interpret; decompilation interprets and can be wrong — verify load-bearing claims in both views.


Now the code itself. There are two standard translations of machine code back toward human reading, and understanding what each one *is* — what it guarantees and what it merely suggests — is the intellectual centre of this chapter.

**<mark>Disassembly</mark>** translates machine code into assembly language: one line per instruction, naming the operation and its operands. This command produces it for your practice file, in the Intel syntax most readers find friendlier:

```bash
objdump -d -M intel sample | less
```

`-d` asks for disassembly of the code sections; `-M intel` selects the dialect. Dedicated disassemblers — Ghidra, IDA, Binary Ninja, radare2/Rizin — do far more than print this listing: they follow the code's jumps to separate instructions from embedded data, draw the control-flow graph, index every cross-reference, and let you rename and annotate as understanding grows. But everything they show rests on the same translation `objdump` just performed, and the translation has a specific honesty: **disassembly does not interpret.** Each line corresponds to the bytes at that address, decoded by the processor's own rules. It may be tedious, it may be voluminous, it may use none of the original names — but it does not guess what the programmer *meant*. When two views of a program disagree, the disassembly is the court of appeal, because it is closest to what the processor will actually do.

The disassembler's own hard problem is worth knowing: bytes in a file are not labelled "instruction" or "data". Tables of addresses, pools of constants, and alignment padding live inside code regions, and a naive sequential decode will happily translate data into nonsense instructions and lose its place. Mature tools walk the code the way execution does — following jumps from known entry points (called *recursive descent*) — and analysts help them by seeding addresses learned from cross-references and dynamic runs. A region of a function that no tool has decoded is not a mystery; it is an unexplored gap, and good analysts keep a list of theirs.

**<mark>Decompilation</mark>** goes further. A decompiler takes the disassembly's raw material, lifts it through intermediate representations, works out the structures — this cluster of branches is a loop; that pattern is a function call with these arguments; these offsets are fields of one data structure — and writes the result as C-like code. The gain is enormous: shape, at reading speed. A page of decompiled code can be understood in the time a hundred lines of assembly take.

The cost is that **decompilation is an interpretation, and interpretations can be wrong.** The original names are gone, so the decompiler invents neutral ones. Types are inferred, and a wrong inference early can colour everything downstream. Operations get reordered, merged, or — the dangerous case — presented cleanly and confidently in a form the processor never performs. The skill states the standing rule without softening it: *treat decompiler output as a hypothesis, not as ground truth.* Read it first, for speed and shape. Verify anything load-bearing — a comparison your conclusion depends on, a transform you intend to invert — in the disassembly, or against a live run. The worked story in §10 turns on exactly this: a decompiler reordered two operations, the disassembly said otherwise, and the analyst who checked both views caught it on paper instead of after hours of failed solving.

```diff
- Decompiler output as ground truth
+ Decompiler output as a hypothesis, not as ground truth
```

### 8.1 A guided pass over one function

Abstract honesty about the two views is not enough; here is what a first reading of a single function actually looks like, in the order an experienced analyst's eyes move.

**Start with the graph, not the instructions.** Open the function's <mark>control-flow graph</mark> — the map of its blocks and branches — and look at its *shape* before reading a single line. A single straight column is a sequence: the function does one thing after another. A diamond is a choice. A block with an arrow back to its own top is a loop. A wide fan from one block is usually a switch. Shape first, because shape tells you what kind of logic you are reading, and reading a loop as if it were a sequence produces confident nonsense.

**Find the edges: what comes in, what goes out.** Which registers and stack slots does the function read before writing — those are its arguments, under the local calling convention. What does it leave in the return register when it exits? Between those two observations you have the function's contract, before you know anything about its middle.

**Mark the calls.** Each call to another function is a sentence in the story: a call to a comparison function, a memory copy, a borrowed library routine for opening a file. Calls to *known* library functions are anchors of meaning — the surrounding code is doing something with a file, a string, a network connection, because that is what the called function does. Calls to unknown internal functions are promises to read later; note them, rank them, do not chase them yet.

**Mark the comparisons and the branches that consume them.** A comparison followed by a conditional jump is a decision, and decisions are the skeleton of behaviour. For each one, ask: what two things are compared, and what visibly differs between the branch taken and the branch not taken? One of the branches in a validator leads toward the success message. The chain of decisions that guards it *is* the validation logic, whatever else the function also does.

**Only then read linearly**, block by block, naming things as you go: this variable is the loop counter (it increments, it is compared against a length), this buffer accumulates something, this constant is a bound. Renaming in the analysis database as understanding grows is not cosmetics — it is how the next hour's reading becomes faster than this hour's. Keep a naming log with the evidence for each significant rename, because a confident early guess ("this must be the key") silently becomes a false fact for every later reader, including you.

> [!TIP]
> **Stop on schedule.** When the time-box expires, write three lines: what the function appears to do, what evidence that rests on, and the cheapest test that would confirm or refute it. Then move. A function half-read with an honest note is an asset; a function half-read with a confident wrong label is a trap you built for yourself.

### 8.2 Constants and tables: the program's fingerprints

Programs are full of numbers, and numbers are often the most honest narration in the file, because a constant cannot be a decoy as easily as a string can — it has to *work*.

Some constants are structural: lengths, bounds, buffer sizes, the dimensions of the data the program expects. A function that refuses inputs longer than 64 bytes has told you something about its input format before you read its logic. Some are *magic values*: distinctive numbers a format or protocol demands at fixed positions, whose presence identifies the format the code is parsing. And some are algorithmic fingerprints. Cryptographic and checksum routines are built from published constants — the initial values of SHA-256, the lookup table of CRC-32, the substitution table of AES — and recognising the table often names the algorithm in one glance.

The discipline, stated in the skill and worth repeating: **a constant nominates a hypothesis; it does not deliver a verdict.** The golden-ratio constant `0x9E3779B9` appears in several unrelated designs. Name the algorithm at the confidence the evidence supports — "a CRC-32 table and loop, confirmed on a known input" is a finding; "AES-like" from one table is a log entry. Confirmation is usually cheap: run the candidate algorithm on a known input and compare with what the program produces. Constants also repay attention in data rather than code: a stored blob of exactly the right length, sitting in read-only data, referenced by a comparison, is frequently the expected value a validator checks against — the other operand of the story in §10.

A note on what neither view gives you. Both show the program as built — the compiled artefact. Compiler optimisations mean the artefact's shape can differ surprisingly from the source's shape: functions inlined into their callers, loops restructured, whole computations replaced by arithmetic shortcuts (a division by a constant becomes a multiplication by a magic number and a shift — recognising that idiom, instead of modelling it as a mysterious transform, is a rite of passage). You are not recovering the source. You are building a *model* of the behaviour, and the model — not a pretend reconstruction of the original text — is the deliverable.

## 9. The analyst's loop
> **The big idea:** Method here is a loop: hypothesis, the evidence that would settle it, the cheapest sufficient test, a revised model, written down.


Method, in this field, is a loop rather than a staircase:

1. **Form a hypothesis** — small, specific, and falsifiable. Not "this program is suspicious" but "the function that references both the success and failure messages is the validator, and it decides by comparing a transform of my input against the blob at this address."
2. **Name the evidence that would settle it** — before you go looking. "If I break at the comparison with a test input of the right length, I should see my transformed input on one side and the blob on the other."
3. **Gather that evidence by the cheapest sufficient route** — a cross-reference, a static read in two views, a breakpoint, a trace. Cheapest *sufficient*: a string listing cannot settle a question about a comparison, and a week of symbolic execution is a poor way to answer a question a breakpoint settles in a minute.
4. **Revise the model** — confirm, refine, or discard. Discarding is a result. A dead end recorded in the log ("read the networking function for an hour; it is a stock library routine, excluded with reason") is future time saved, for you and for whoever inherits the case.
5. **Write it down at the level of confidence it earned** — observed, strongly supported, inferred, speculative. The labels are not modesty; they are the mechanism by which a report stays true as it is reused.

Around the loop sit two disciplines. **Time-boxing**: give a reading path a window — forty-five minutes is a common choice — and when it expires, record where you are and what the next cheapest test would be, then move. Unbounded reading of one function is how sessions die. And **the questions queue**: every new question a session raises gets written down and ranked, not chased on sight. The queue is what the next session starts from, and what the final report's "unknowns" section is built of. A report with an honest unknowns list is trustworthy. A report claiming no unknowns is claiming something no analyst of an unknown binary should ever claim.

The loop's destination is a <mark>behaviour model</mark>: a statement of the program in terms of its inputs, the transforms it applies, the decisions it makes, its outputs, and its side effects — precise enough to *predict* what the program will do with an input nobody has tried yet. Prediction is the test that separates a model from a summary. A summary restates what you saw; a model sticks its neck out about what you have not seen, and the verification step — running the unmodified program on the predicted input — is where models earn the word "proven".

### 9.1 Predict before you run

One habit inside the loop deserves to be singled out, because it converts dynamic work from tourism into experiment: **before every run, write down what you expect to observe, and where.** "If the model is right, breaking at the comparison with input `test` will show these bytes on the left and the stored blob on the right." Then run.

If the observation matches, the model has survived a test it could have failed — real confirmation, not the warm feeling of recognition. If it does not match, you have learned something precise at the cheapest possible moment, and the *size* of the mismatch is diagnostic: one byte different is an order or width error; everything different is a wrong function or a wrong model. Analysts who run first and rationalise afterwards can explain any outcome, which is exactly the problem — an outcome that cannot surprise you cannot teach you. The prediction, written before the run, is what keeps the loop honest. It is also, not coincidentally, what the verification phase of the skill formalises: the finished behaviour model must predict a *fresh* input's outcome, stated before that input is ever run, and the run is the verdict.

## 10. One small story, told honestly
> **The big idea:** The answer came from reversing a transform and verifying on the unmodified program — never from patching the comparison.


The skill's worked example is a small training program of the classic kind: it asks for a serial string, checks it, and prints a success or failure message. Walk it once, slowly, and notice that nothing in it is clever. The power is in the order of operations and in what was *not* assumed.

**Preserve.** The file is copied into a case folder; its SHA-256 and size are recorded; the task question is written down: *recover the rule this program uses to accept a serial.* No analysis has happened. Deliberately.

**Triage.** The magic and header say: a native ELF, 64-bit, for the analyst's own processor. Entropy is ordinary except for one modest data blob. The strings include the success message, the failure message, and a format string for reading input. Verdict in the notes: *not packed; the deciding logic is statically readable.* Three cheap observations have just saved the session from the unpacking detour entirely.

**Map.** In the disassembler, the analyst does not read the program from the top. She follows cross-references: which code refers to the success message? Which to the failure message? Both references land in the *same function*, and that function reads one input string and loops over its bytes. The validator has been located without reading a single unrelated function. Function ranking — by relevance to the question, not by size — is the skill that makes large programs tractable.

**Model statically.** The validator, read in decompiled form for shape and disassembly for truth: the loop takes each input byte, applies a transform (an XOR with a value that depends on the byte's position, then an addition), and the transformed bytes are compared against the stored blob in read-only data. Direction matters and is written down explicitly: it is *transform(input)* compared against *stored* — so a valid serial is recovered by applying the *inverse* transform to the stored blob. Get the direction backwards and you will invert the wrong thing with great precision.

**Check by hand.** Before any solving, one byte is worked through manually against both views. Here the story earns its keep: the decompiled view had quietly reordered the two operations — addition before XOR, where the processor does XOR before addition. The disassembly, checked because the rule says check, is authoritative. The model is corrected *on paper*, for the cost of one byte's arithmetic. This is the two-view rule paying rent.

**Confirm dynamically.** In the sandbox, under a debugger, a breakpoint at the final comparison, with a test input of the correct length: both operands are visible, and the transformed test input matches the hand-computed transform byte for byte. The static model is no longer a reading; it is an observation.

**Solve and verify.** A short script applies the inverse transform to the stored blob and produces a candidate serial. Then the decisive act: the candidate is given to the **real, unmodified program** — and it prints the success message. Two more runs harden the claim: a serial of the wrong length fails, and the candidate with one character changed fails, exactly as the model predicts. The model predicted three outcomes on inputs never tried during analysis, and was right three times. That is what "understood" means in this field.

**Report.** The findings are written as Evidence → Finding → Path: the addresses and the comparison trace (evidence), the serial rule (finding), the steps above (path), with the unknowns stated — the program's other functions were out of scope and are named as unchecked.

> [!IMPORTANT]
> Two lessons are the reason this example is taught. First, **the answer came from reversing a transform, not from patching the comparison.** Changing the program so it prints "success" for any input would have taken a minute and produced a passing run and zero understanding — and the report would have been fiction. Patching has legitimate experimental uses, on copies, documented byte by byte; as a substitute for a model it is fraud against your own future self. Second, **every verification ran against the unmodified program.** A result that only works on your altered copy proves something about your copy. The target is the original; the original is the only judge whose verdict counts.

Contrast, briefly, the story's packed cousin, which the skill also walks: triage returns a tiny executable region, one section of near-maximal entropy, three imports, and almost no strings. The loop's first hypothesis is different — *the real program is inside, and it will unpack itself* — so the plan changes: run it in the sandbox, break at the moment the unpacking stub finishes and control passes into the newly written code, dump the program from memory at that moment, and restart ordinary triage on the dump. Same loop, same discipline, different first move — chosen by evidence, not by habit.

### 10.1 When the program fights back

Some programs do not merely sit there to be read. The collective name for their resistance is <mark>anti-analysis</mark>, and meeting it early — calmly, as a catalogue to work through rather than a personal affront — is part of the craft.

The common mechanisms, in the order a beginner is likely to meet them:

- **Debugger detection.** The program checks whether a debugger is attached — by reading a system flag, inspecting its own process status, or timing a short block of code (a debugger's single-stepping is slow, and slowness is measurable). On detection it exits, or worse, behaves innocently. The tell is behavioural divergence: the program does one thing when run plainly and another under the debugger.
- **Environment checks.** The program looks for the fingerprints of sandboxes and virtual machines — few processors, little memory, no user files, known virtual hardware — and refuses to perform for an audience it suspects.
- **String and import hiding.** Strings are stored encoded and decoded only at the moment of use; imports are resolved at runtime from hashed names. Your triage comes back strangely empty, and the emptiness is the clue: near startup you will find a decoder loop or a resolver routine doing the hiding.
- **Integrity self-checks.** The program hashes its own code and compares the result against a stored value. Patch one byte carelessly and the program fails — not because your patch was wrong about the logic, but because it tripped a guard you had not catalogued. This is why the skill orders the work: locate integrity checks *before* patching anything.
- **Control-flow flattening and virtualisation.** At the hard end, the program's logic is scrambled into a dispatcher loop that destroys the control-flow graph's honest shape, or translated wholesale into a private bytecode interpreted by an embedded virtual machine. Against a virtualising protector, the Foundations-level decision — stated plainly in the skill — is to analyse at the boundary: inputs, outputs, and the observable semantics of the virtual machine's handlers. A full devirtualisation is a specialist project measured in weeks, and reporting that scoping honestly is the correct professional output, not a defeat.

The handling discipline is uniform: **catalogue each check before trusting any result obtained past it.** What does it test, where does it live, what happens when it fires? Then choose per check — satisfy it (make the environment look ordinary), avoid it (stay static, or emulate), or patch it on the working copy with the change documented byte by byte. And re-verify behaviour after any bypass: a bypass that changes the program's semantics invalidates everything observed downstream of it, and a finding is only worth the stock behaviour it describes.

The adversary literature names these patterns openly — MITRE ATT&CK catalogues obfuscation (T1027, including software packing), runtime deobfuscation (T1140), and sandbox evasion (T1497) — because defenders need the same map. Expect the artefact to lie about its format, hide its imports, decode its strings late, and behave differently under observation; then design your workflow, as this chapter has, so that each lie is caught by a *different* kind of evidence. A lie that fools the header reading is caught by the trace. A lie that fools the trace is caught by the static read. That redundancy is not paranoia. It is the method.

## 11. The tooling landscape, capability first
> **The big idea:** Learn tool categories, not tools: name the question first, and the tool becomes interchangeable.


Beginners ask "which tool should I learn?" Professionals ask "which question am I asking?" — because the landscape is organised by question, and every category below exists because one kind of question recurs. Learn the categories and the tools become interchangeable; learn only a tool and every new question is a crisis. (Versions matter: decompiler output genuinely differs between releases, so a professional report names the tools *and* their versions.)

**Identification and triage utilities** answer *what is this, and what is it made of?* `file`, `readelf`, `objdump`, `nm`, and `strings` — the commands used throughout this chapter — plus signature scanners such as Detect It Easy, capability matchers such as capa (which reads a file and reports capabilities like "can create a process", matched from rules), and dedicated string extractors such as FLOSS that also attempt to recover strings a program builds at runtime. These tools are fast, read-only, and safe. They are the first half hour of every engagement.

**Disassemblers and decompilers** answer *what does the code say?* Ghidra — free, full-capability, with disassembler, decompiler, scripting, and version tracking — is the default platform on which this chapter's whole workflow can be practised. IDA Pro with its Hex-Rays decompiler and Binary Ninja are commercial alternatives with devoted professional users; radare2/Rizin with the Cutter interface is the scriptable open-source option, strong in batch triage. The method transfers between them; the buttons do not, and the method is what you are learning.

**Debuggers** answer *what is happening right now, at this exact instruction?* GDB on Linux, LLDB on Apple platforms, WinDbg and x64dbg on Windows. The debugger is the interrogation room: breakpoints, watchpoints, single-stepping, registers and memory laid open. Its known limit is visibility — a program can detect a debugger's presence (through timing, system flags, or debug registers) and change its behaviour, which is why anti-analysis is a catalogue of its own in the skill.

**Tracers** answer *what did the program do to the world?* — cheaply and in bulk. On Linux, `strace` records the program's requests to the kernel (files opened, connections attempted, processes created):

```bash
strace -f -o trace.txt ./sample testinput
```

`-f` follows any child processes the program starts; `-o` writes the record to a file you can search at leisure. `ltrace` does the same at the library-call boundary. A tracer's timeline is often the fastest behavioural overview available — five minutes of tracing can answer questions that hours of static reading would only approach — at the price of seeing only the run you made, with the input you chose. Record both.

**Instrumentation frameworks** answer *what were the values at the interesting boundary?* Frida is the standard: it injects a small agent into a running program and lets you hook functions with script — log this function's arguments, print that function's return value — without recompiling anything. Use it when the question is about values at meaningful boundaries (the string just decrypted, the two buffers just compared) and a debugger session would be too slow or too coarse. Remember the honesty rule: an instrumented program is a modified environment, and the report should say which runs were instrumented.

**Emulators** answer *what would this do somewhere it cannot or should not run?* Unicorn emulates a processor for a single function or blob, with you supplying its memory and inputs — ideal for calling a decoder routine offline. QEMU emulates whole machines or single foreign-architecture programs. Qiling adds an operating-system layer on top of emulation for firmware and foreign targets. Emulation's price is modelling: every missing system service must be stubbed by you, and a stub is an assumption that belongs in the notes.

**Symbolic execution engines and solvers** answer *what input would take this program down that path?* angr is the reference framework; beneath it sits an SMT solver, Z3, that does the actual mathematics of constraint-solving. In bounded validators this pairing is close to magic. Its limits are equally real and are stated plainly in the skill: paths explode combinatorially, environments are modelled rather than real, and no solver inverts a real hash function in useful time — a design that requires one is dead on arrival. Symbolic results are candidates. The concrete run is the verdict.

**Extraction and diffing tools** answer the container questions: binwalk finds and extracts the filesystems and files embedded in firmware images; binary-diffing tools (BinDiff, Ghidra's Version Tracking) align two builds function by function so a patch's changes stand out from compiler noise. When a vendor ships a fix, the diff between the old and new builds is a map to the vulnerability — which is why patch-diffing is a standard professional technique and why defenders ship fixes promptly and widely rather than hoping nobody looks.

Notice what this landscape view gives you: for any new question, you can name the *category* first and the tool second, and when a tool is missing you can substitute its category-mate. That is the capability-first habit, and it survives every change of fashion in tooling.

The landscape, compressed to the questions it answers:

| Your question | First tool category | Why this one first |
|---|---|---|
| What is this file? | Header and file utilities | Fastest and safest; a disassembler is wasted until format and processor are known |
| Is it packed? | Entropy + permissions + imports, together | Any one signal alone misleads; the three agreeing is a decision |
| What can it do? | Import analysis, capability matching, string clustering | Capability is read at the boundary faster than from internal logic |
| Where is the deciding logic? | String and import cross-references, ranked by your question | Anchored search beats linear reading on any non-trivial target |
| What does this function really compute? | Disassembly and decompilation side by side, one debugger confirmation | Each view has a characteristic error the other catches |
| What input passes this check? | A hand model plus a solver; symbolic execution if the check is branchy and bounded | A solver aimed at a small model is more predictable than whole-program exploration |
| What does it do at runtime? | Tracing first, debugger second, hooks third | The cheapest observation that answers the question wins |
| How do two builds differ? | Binary diffing, after independent triage of both | Graph matching isolates real change; byte diffing drowns in compiler noise |
| What is inside this firmware? | Extraction, then per-binary triage | Never analyse the container when the contents are extractable |

## 12. Your first thirty minutes on a new file
> **The big idea:** At minute thirty you understand what kind of thing the file is and what you do not know yet — that is what triage is for.


The skill condenses triage into a schedule. It is a discipline aid, not a promise — a packed or bare-metal target will legitimately spend the whole half hour on unpacking or on recovering its load address, and the log should say so — but for an ordinary program it keeps the session honest:

- **Minutes 0–5 — Preserve.** Copy the file into a case folder, hash it, record size, source, and the task question. Write the authorisation note: what this file is, what you may do with it, on whose say-so. Choose the sandbox for later.
- **Minutes 5–10 — Identify.** Format and processor from the magic and header; endianness and word size; sections and segments with permissions; a first entropy impression.
- **Minutes 10–15 — Skim the narration.** Strings in both encodings, clustered by theme. Imports, exports, dependencies. Embedded files and resources noted.
- **Minutes 15–20 — Decide three things, in writing.** Packed or ordinary (on entropy + permissions + imports together, never one signal alone). Managed or native. And the dynamic plan: run natively in the sandbox, emulate, or stay static — with the reason.
- **Minutes 20–25 — Load and locate.** Open the file in the disassembler with the confirmed processor; let automatic analysis finish; find the entry point and trace the path toward the main logic.
- **Minutes 25–30 — Rank and draft.** Pick the first five functions by cross-references and relevance to your question. Draft the behaviour model's skeleton — known inputs, known outputs, and the first list of unknowns, which becomes your questions queue.

At minute thirty you do not understand the program. You understand *what kind of thing it is, what it can do, where its logic probably lives, and what you do not know yet* — which is exactly what triage is for, and exactly what the next hours spend themselves against.

## 13. Mistakes that teach the wrong lesson
> **The big idea:** Every classic mistake produces the same artefact: a confident conclusion a second analyst cannot reproduce.


The skill's common-mistakes list is long because the field's errors are recurrent. These are the ones that specifically poison first engagements:

- **Analysing the only copy, in place.** One careless save and the evidence is altered and unprovable. Copies are cheap; provenance is not recoverable.
- **Running an unknown binary on your real machine "just to see".** The seeing goes both ways. Sandbox first, always.
- **Trusting the extension.** The magic bytes are the identity; the name is a rumour.
- **Reading only the decompiler.** Its characteristic errors — reordered operations, wrong types, invented structure — are precisely the ones disassembly catches. Two views, or a labelled downgrade in confidence.
- **Chasing the first comparison.** Programs contain decoy and preliminary checks; the *final* comparison before the success/failure fork is the one that decides. Verify that yours is final.
- **Reversing a transform in the wrong direction.** Transform-of-input versus input-versus-transform-of-stored is the classic validator error. Write the direction down, check one byte by hand.
- **Reading packed bytes for hours.** Entropy plus imports plus strings said "packed" in minute ten. Believe your triage and go dynamic.
- **Forgetting to record inputs.** A dynamic finding without its input is an anecdote. The report needs the input, the environment, and the tool versions.
- **Declaring the model complete with unknowns unlisted.** Unknowns are not shameful; hiding them is. List them with the cheapest test that would resolve each.
- **Treating high entropy as proof of malice.** It is a routing signal with innocent explanations. Evidence class matters: signature-only, stub observed, unpacking observed are different strengths of claim, and your notes should say which you hold.
- **Renaming aggressively on first sight.** The function you label `decrypt_config` in minute ten will be believed — by you — in hour three, long after you have forgotten it was a guess. Rename as evidence earns it, and keep the naming log.
- **Dumping memory at process start.** At start, nothing has been decoded yet; the dump shows the packed, unresolved state you already had on disk. Dump at the decisive moment — after unpacking, after the key is derived — and name the dump by that moment.
- **Ignoring exit codes and error output.** Programs announce many of their decisions there. The validator's real verdict is sometimes the exit status, not the printed message, and the two can disagree on a decoy path.

Every one of these mistakes produces the same artefact: a confident conclusion that a second analyst cannot reproduce. The loop in §9 exists to make that artefact impossible — or at least, to make it visibly labelled when time pressure forces a shortcut.

```diff
- Analyse the only copy, in place, and save as you go
+ Work on a copy in a case folder — the original stays untouched, exactly as received
```

## 14. The behaviour model, written down
> **The big idea:** The behaviour model is the deliverable — every row either an observation with evidence or an honestly labelled gap.


Everything in this chapter converges on one artefact: the behaviour model. Since it is the deliverable, here is what a finished one looks like for the small validator of §10 — small because the target is small, and complete in structure because structure does not scale down.

| Element | The model states |
|---|---|
| Identity | File name, SHA-256, size, source, and the authorisation the work rested on |
| Inputs | One serial string, read from the prompt; length checked before content |
| Transforms | Each input byte is XORed with a position-dependent value, then an addition is applied — in that order, at byte width |
| Decisions | The transformed bytes are compared, in full, against a stored blob in read-only data; equality is the single deciding condition |
| Outputs | Success message and exit on equality; failure message and exit otherwise |
| Side effects | None observed: no files written, no network attempted, in traced runs with valid, invalid, and wrong-length inputs |
| Anti-analysis | None found; the program ran identically with and without a debugger attached |
| Unknowns | The program's remaining functions were out of scope and are listed by address as unchecked; the cheapest resolving test for each is a cross-reference skim |

Read the table's discipline rather than its content. Every row is either an observation with evidence behind it or an honestly labelled gap. The transforms row states direction and order explicitly, because §10 showed what happens when it does not. The unknowns row is present and non-empty, because for this target it genuinely is — other functions exist and were not read — and a model that pretends otherwise would be claiming a completeness nobody verified.

The report that carries the model uses the skill's structure for each finding: **Evidence** (the raw observation — an address, a trace excerpt, a hash), **Finding** (the narrow claim the evidence proves, with its confidence label), **Path** (the steps by which another analyst reaches the same evidence). Write for a reader who has the file but not your memory. If a claim in the report cannot be tied to evidence in the case folder, the professional options are exactly two: gather the evidence, or remove the claim.

## 15. Where to go next
> **The big idea:** The loop is the skill: one complete small pass teaches more than ten half-read chapters.


From here, the branch deepens along the lines this chapter opened. The general skill carries the full workflow — surface mapping, the anti-analysis catalogue, symbolic execution honestly scoped, patching methodology, firmware and cross-architecture work, and the Evidence → Finding → Path reporting standard — and the neighbouring skills take up the platforms in turn: Ghidra and IDA and Binary Ninja and radare2 as working environments, the managed runtimes, firmware, and the malware-analysis branch where these same habits are turned on hostile software.

But the honest next step is smaller than any of that: take one program you wrote or one crackme built for practice, and run the whole loop on it — preserve, triage, map, model in two views, confirm with one breakpoint, verify a prediction on the unmodified program, and write the one-page report with its unknowns listed. A single complete pass at small scale teaches more than ten half-read chapters, because the loop is the skill. Everything else is vocabulary — and for the vocabulary, the [Glossary](../../concepts/glossary.md) is where this Library keeps it.

One last encouragement, earned by everyone who has done this work: the first binary you read will feel impossibly opaque, and the tenth will not, and the difference is not talent. It is a pattern vocabulary — shapes of loops, smells of library code, the silhouette of a validator — accumulated one logged case at a time. Keep the case folders. Re-read your own unknowns lists. The analyst you are training, case by case, is you.

## 16. The chapter on one page
> **The big idea:** Format first, two witnesses, two views, prediction before runs — and unknowns always listed.


If everything else fades, keep this:

| Idea | The one-sentence version |
|---|---|
| A binary | A very long number with a documented structure — the container narrates before the code speaks |
| Format first | Magic bytes, not extensions, say what a file is; format, processor, word size, and endianness route everything |
| Preserve | Copy the file, hash it, record it — findings attach to a hash or they attach to nothing |
| Triage | Strings, imports, entropy, and permissions together sketch capability and expose packing |
| Two witnesses | Static sees every path and no values; dynamic sees real values on the paths you triggered — cross-examine them |
| Strings and imports | The program's narration of itself — followed through cross-references, never believed alone |
| Two views | Disassembly does not interpret; decompilation interprets and can be wrong — verify the load-bearing claims |
| The loop | Hypothesis, the evidence that would settle it, the cheapest sufficient test, a revised model, written down |
| Prediction | A model that cannot predict a fresh input's outcome is a summary wearing a model's clothes |
| Direction | Transform order and comparison direction, written down explicitly — the cheapest error to make, the easiest to prevent |
| Verification | Always on the real, unmodified program — a patched copy's verdict is about the copy |
| Honesty | Unknowns listed, confidence labelled, dead ends logged — the report is the product |

## Sources & further reading
> **The big idea:** Primary documents and the companion skill are the authority wherever this chapter simplifies for teaching.


- *General Reverse Engineering* — the companion skill in this library: [Arsenal/reverse-engineering/reverse-engineering-general/SKILL.md](../../../Arsenal/reverse-engineering/reverse-engineering-general/SKILL.md). The complete workflow, decision tables, and reporting standard this chapter teaches from.
- The ELF specification (Tool Interface Standard / System V ABI) and Microsoft's PE/COFF specification — the primary documents for the format structures described in §2.
- Apple, *Mach-O File Format Reference* — load commands, segments, and universal binaries.
- Ghidra project documentation (ghidra-sre.org) — disassembly, decompilation, and the analysis workflow of the default free platform.
- Linux manual pages: `file(1)`, `readelf(1)`, `objdump(1)`, `nm(1)`, `strings(1)`, `strace(1)`, `ltrace(1)`, `gdb(1)` — the authoritative references for every command shown in this chapter.
- Frida (frida.re), angr (angr.io), the Unicorn Engine (unicorn-engine.org), and QEMU (qemu.org) documentation — for the instrumentation, symbolic-execution, and emulation categories in §11.
- MITRE ATT&CK® techniques T1027 (Obfuscated Files or Information), T1140 (Deobfuscate/Decode Files or Information), and T1497 (Virtualization/Sandbox Evasion) — the adversary behaviours that explain why targets resist the methods in this chapter.
- Dennis Yurichev, *Reverse Engineering for Beginners* (beginners.re) — a free, patient, full-length text for readers who want to keep going at book length.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
