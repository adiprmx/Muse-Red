# Fuzzing, Explained: Breaking Programs by Feeding Them Nonsense

*You are here: Library ▸ Fuzzing & Vulnerability Research ▸ Fuzzing Craft — up to the [Fuzzing Craft index](README.md) · [Fuzzing branch](../README.md) · [Library front door](../../README.md)*
**Level:** <kbd>Going deeper</kbd> — assumes the trunk foundations (Library chapters 01–04); every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"] --> B["Fuzzing and Vulnerability Research"]
    B --> C["Fuzzing Craft"]
    C --> D["Fuzzing, Explained"]
```

Every program you have ever used was written by people who imagined some inputs and not others. They
imagined the file you meant to open, the name of ordinary length, the number inside the expected range. They
did not imagine the file that is three bytes long and claims to hold a picture, the name that is forty
thousand characters, the number that is negative where only positive numbers were ever discussed. And so,
reliably, programs break exactly there — on the inputs nobody imagined. <mark>Fuzzing</mark> is the craft of
imagining those inputs anyway: not one at a time, by hand, the way a careful tester does, but by the
million, automatically, with a machine that generates or mutates inputs, feeds them to the program, and
watches what happens. This chapter builds the whole craft up in plain words — what the machine is doing, why
watching *where the program goes* turns blind guessing into a guided search, the small doorway called a
harness that you build so the machine can reach one function, and how to read what falls out: a crash, which
is a clue and not a trophy.

> [!NOTE]
> **At a glance:** Fuzzing is automated negative testing at scale — a program that feeds another program millions of mutated inputs and records the failures.
> - The idea: programs break on inputs nobody imagined, so imagine millions of them, automatically.
> - The guidance: a coverage-guided fuzzer keeps inputs that reach new code, so the search walks deeper instead of wandering.
> - The craft: a small fast harness, a good seed corpus, sanitizers that make silent corruption visible, and honest triage of every crash.

**Before you start:** you need the trunk foundations first — [01 · How the web works](../../01-foundations-how-the-web-works.md) for the general shape of programs serving inputs, and above all [04 · How code runs](../../04-foundations-how-code-runs.md), which covers processes and memory from zero: what it means for a program to run, what its memory is, and what a crash physically is. This chapter leans on that picture constantly. Everything newer than that — coverage, mutation, sanitizers — is explained in ordinary words at first use here. You also need a machine you control with a C compiler; the worked example uses Clang, which is free and is the standard toolchain for this craft.

> [!CAUTION]
> **The gate:** fuzz your own code and systems; pointing a fuzzer at someone else's live service is an attack, not research.

**The full reference:** this chapter is the guided walk; the complete, dense reference it is drawn from — engine selection, coverage theory in depth, corpus science, dictionaries, sanitizer matrices, protocol and stateful fuzzing — is the skill file: [Arsenal/fuzzing/offensive-fuzzing/SKILL.md](../../../Arsenal/fuzzing/offensive-fuzzing/SKILL.md). When this chapter walks one path, the skill is where the whole map lives.

## First, the permission gate — in plain words

> **The big idea:** The ethics here are unusually easy — your code, your machine — and they stay easy only while both halves stay true.

Most chapters in this library need a long, careful permission gate, because their techniques reach outward
into other people's systems. This one is different, and it is worth understanding *why*: a fuzzer does not
send its millions of inputs across the world. It runs a program — a copy of a program, built by you, on a
machine you control — and feeds the inputs to that local copy, as fast as the machine can go. The thing
being stressed is yours. The electricity is yours. The crashes happen on your desk. That is why the ethics
are easy here: fuzzing, done the way this chapter teaches it, is something you do to your own belongings.

The gate is therefore short, but it is still a gate. Before a real campaign — the skill's word for a
sustained fuzzing run — the operator records the work in writing:

| Field | What to record |
|---|---|
| Target | Repository, binary, library, version, and commit |
| Owner | Person or team who owns the code or system |
| Permission | Who authorized fuzzing, when, and in what form |
| Scope in | Components, harnesses, hosts, and time window |
| Scope out | Components, data, and systems explicitly excluded |
| Environment | Local machine, lab, CI, or isolated cluster only |
| Data rules | No real user data in seeds; synthetic inputs only |
| Resource limits | CPU, memory, runtime cap, and stop conditions |
| Disclosure path | Where findings go and who triages them |
| Stop rule | Who can halt the run and how to reach them |

The rules that follow from that record, in everyday language:

- Fuzz only code and systems inside the recorded scope. Your own
  code needs no one's permission — that is the easy half — but code
  you were given for review, or invited to test, stays inside
  whatever terms came with the invitation.
- Never point a fuzzer at a production service you do not own. The
  moment the inputs leave your machine and start arriving at
  someone else's live service, the activity stops being fuzzing
  and becomes an attack on that service — the same inputs, the same
  tool, a completely different act.
- Never fuzz a shared or third-party service "to see what happens".
  There is no harmless version of this; a shared service experiences
  your campaign as load and malformed traffic, whatever you meant.
- Do not use real customer files, captures, or credentials as seed
  inputs. Build seeds synthetically, and sanitize anything derived
  from a real file before it enters a corpus.
- Agree CPU, memory, and disk ceilings before long campaigns, and
  whether overnight runs are permitted. A fuzzer will happily
  consume every resource you let it reach.
- If a crash exposes real data, stop, preserve the evidence, and
  escalate. If the scope is ambiguous, pause and get it clarified
  in writing. A crash on an out-of-scope target is still out of
  scope: report it, do not pursue it.

> [!IMPORTANT]
> Notice what the gate is really made of. It is not a ban on the
> technique; it is a boundary around the *target*. The technique —
> feeding a program mutated inputs — is neutral and, on your own
> code, unambiguously good: it is how careful builders find their
> own bugs before strangers do. Everything in this chapter happens
> on the near side of that boundary, on code you own or were
> explicitly invited to test.

## The one-sentence idea

> **The big idea:** Programs break on inputs nobody imagined — so imagine millions of them, automatically.

Hold the whole subject in one sentence first, because everything else in this chapter is machinery in
service of it:

> *A fuzzer generates or mutates inputs, runs the target, and
> records the failures.*

That is all of it. The target is the program — or, more usually, one hungry corner of it: a parser, a
decoder, a function that takes bytes from the outside world and tries to make sense of them. The inputs are
files, packets, messages — whatever the target eats. The failures are the interesting part, and they are
broader than the word "crash" suggests: the program can die outright, hang forever, consume all available
memory, trip an internal assertion — a check the programmers built in that says "this should never happen" —
or be caught by a <mark>sanitizer</mark>, an instrumented build that watches memory operations as they
happen and reports the ones that break the rules, even when the program itself would have stumbled on
silently. We will meet sanitizers properly below; for now, hold them as microscopes bolted onto the program,
turning invisible corruption into visible, named failures.

Why does this work so well? Because of where bugs live. The code that handles ordinary inputs is exercised
constantly — by the program's own developers, its test suite, and every user every day — so bugs there are
found and fixed quickly. The code that handles *weird* inputs — the malformed header, the truncated file,
the length field that lies — is walked by almost no one, was often written quickly, and was tested with the
polite fiction that inputs are well-formed. A fuzzer is a machine for walking the unwalked paths: tireless,
and completely without the polite fiction. It will try the input that is empty, the input that is one byte,
the valid header followed by garbage, the valid file with one number changed to the largest value the field
can hold. A human tester tries dozens of these and gets bored; a fuzzer tries millions and does not.

What fuzzing is good at finding follows directly:

- Out-of-bounds reads and writes — the program reaching outside
  the memory it was given, the classic memory-safety bug.
- Use-after-free and double-free errors — using memory after
  handing it back, or handing it back twice.
- Integer overflows that become bad allocations or indexes.
- Null dereferences and uninitialized reads.
- Stack exhaustion from unbounded recursion.
- Assertion failures and reachable aborts.
- Hangs and algorithmic blowups — inputs that make the program
  take absurdly long.
- Parser disagreements, when two implementations of the same
  format are fed the same input and answer differently.

And what it does not do, stated now so the rest of the chapter stays honest: fuzzing does not prove the
absence of bugs — a quiet campaign means the search found nothing, not that nothing exists. It does not find
flaws that need valid credentials and a workflow to reach, and it replaces neither code review nor threat
modelling; it complements them, covering ground neither can cover at scale.

```diff
- A quiet fuzzing campaign means the code is safe
+ A quiet campaign means the search found nothing — absence of findings is not proof of absence
```

## Dumb fuzzing and smart fuzzing, in plain words

> **The big idea:** A dumb fuzzer guesses blindly; a smart fuzzer watches where each guess takes the program, and keeps the guesses that go somewhere new.

The first fuzzers were dumb, and "dumb" is a technical description here, not an insult. A <mark>dumb
fuzzer</mark> generates inputs more or less blindly — random bytes, or real inputs with random damage done
to them — feeds them in, and waits for something to die. It knows nothing about the format it is attacking
and learns nothing from each run. Dumb fuzzing is genuinely useful: it is trivial to set up, it needs no
cooperation from the target, and against lenient programs — ones that accept almost anything and wander deep
into their own code before rejecting it — sheer volume finds real bugs. Whole bug classes were first
harvested this way.

But picture what a dumb fuzzer faces when the target is strict. Suppose the format begins with four exact
magic bytes — a fixed signature the parser checks before doing anything else. Random bytes match a specific
four-byte signature about once in four billion tries, so the dumb fuzzer spends its life bouncing off the
front door, testing the rejection path millions of times and the real parsing code almost never. The deeper
the program's checks, the more the search concentrates at its shallowest layer. That is the wall dumb
fuzzing hits, and everything "smart" about modern fuzzing is a way through or around it.

A <mark>smart fuzzer</mark> — in current practice, almost always a <mark>coverage-guided</mark> one —
differs in one decisive respect: it *watches*. The target is built with instrumentation, extra bookkeeping
woven into the compiled program, so that each run reports which parts of the code the input actually
reached. When an input reaches code no previous input reached, the fuzzer keeps it — adds it to its working
set, its <mark>corpus</mark> — and mutates *it* next, because an input that opened a new room is the best
starting point for opening the next one. The search stops being a random walk and becomes a guided
exploration: generation by generation, the corpus accumulates inputs that collectively cover more and more
of the program, and the frontier keeps moving deeper. The next section takes that guidance mechanism apart;
this section's job is the contrast itself.

There is a second axis of smartness, about *how inputs are made* rather than how they are kept:

- **Mutational fuzzing** starts from real seed inputs and applies
  structure-blind edits — flip a bit, change a byte, delete a
  block, splice two inputs together. It needs no format knowledge
  to start and is the correct default for most native parsers. Its
  weakness is validity: most mutants are rejected early.
- **Generational fuzzing** creates inputs from scratch, from a
  model of the format written by a human. Generated inputs are
  mostly valid, so they go deep — but only where the model
  imagines; the generator never emits what it does not know.
- **Grammar-based, or structure-aware, fuzzing** sits between:
  mutate a *parsed* representation of the input — a tree of fields
  and records — then serialize it back to bytes, so the input's
  structural rules survive the mutation while its values change.

The three are not rivals so much as layers. Most real campaigns start mutational, add a dictionary of the
format's important tokens — magic bytes, keywords, tags — and reach for structure awareness only when the
search stalls at gates that blind mutation cannot pass. The skill lays out the full comparison; this
chapter's worked example stays deliberately with the common default, a mutational coverage-guided engine, so
you can watch the core loop work without extra machinery.

```mermaid
flowchart TD
    A["Seed corpus - real, small, valid inputs"]
    B["Pick an input and mutate it"]
    C["Run the target under instrumentation"]
    D{"Did it crash or trip a sanitizer?"}
    E["Save the input - a finding to triage"]
    F{"Did it reach new code?"}
    G["Keep it - add to the corpus"]
    H["Discard it"]
    A --> B
    B --> C
    C --> D
    D -->|"yes"| E
    D -->|"no"| F
    F -->|"yes"| G
    F -->|"no"| H
    G --> B
    H --> B
```

> [!TIP]
> The vocabulary, fixed once: the **engine** is the fuzzing
> program itself (libFuzzer, AFL++, honggfuzz — the families get
> their own section below). The **target** is the code under test.
> The **corpus** is the kept set of interesting inputs. A
> **mutation** is one edit to one input. An **execution** is one
> run of the target on one input — and executions per second is
> the speed that multiplies everything else in this craft, which
> is why so much of fuzzing engineering is really speed
> engineering.

## Coverage: the fuzzer's sense of smell

> **The big idea:** Coverage is feedback, not a goal — it tells the fuzzer which inputs went somewhere new, the way smell tells a tracker the trail is warm.

Coverage guidance deserves its own section because it is the single idea that separates modern fuzzing from
the blind kind, and because it is widely misunderstood as a score to maximize. It is not a score. It is a
*sense*.

Start with what the instrumentation actually measures. When a program is compiled for fuzzing, the compiler
inserts a small recorder at the joints of the code — technically, on the <mark>edges</mark> between basic
blocks, where a basic block is a straight-line run of instructions with one way in and one way out. Each run
of the target produces a map: these edges fired, those did not, and roughly how many times each fired — the
counts are bucketed coarsely (once, twice, a few times, many times), because a loop taken three times and a
loop taken four times may lead to different later code, while a loop taken a thousand times and one taken a
thousand-and-one times rarely do. The fuzzer compares each run's map against the global map of everything
seen so far. An input that sets a new bit — an edge never fired before, or an old edge in a new count bucket
— has demonstrably taken the program somewhere it had not been. That input is kept. All others are
discarded. That single feedback loop, repeated millions of times, is the whole trick: random search becomes
directed exploration, because the corpus is always a set of keys that each opened at least one new door.

Think of it as a sense of smell. The fuzzer cannot see the program's logic; it has no understanding of what
any code *means*. But it can tell, for every input, "warmer" or "colder" — new territory or old. A
bloodhound does not understand the quarry either. It follows a gradient, patiently, and the gradient is
enough. Coverage is the gradient.

> [!IMPORTANT]
> What coverage cannot tell you matters as much. It cannot tell
> you whether the code an input reached was *checked correctly* —
> reaching a function is not testing it. It cannot tell you
> whether unreached code is reachable at all, or merely unreached
> *yet*. Two inputs with identical coverage can carry very
> different data, and one of them may be much closer to a bug.
> And coverage is measured on the instrumented build: code
> compiled out, code in uninstrumented libraries, and code in
> child processes is invisible to the map. Maximizing a coverage
> percentage is therefore not the goal; the last few percent are
> usually error handlers and platform branches that cost enormous
> effort for little bug yield. The operational metric is bugs per
> CPU-hour, and coverage is how you steer toward them, not the
> destination.

One more feedback trick explains how fuzzers pass that magic-byte wall. Strict equality checks — "does this
four-byte field equal this exact value?" — are nearly impossible for blind mutation to satisfy: about one
chance in four billion per attempt for a 32-bit value. So modern engines add <mark>comparison
tracing</mark>: instrumentation that logs the operands of comparisons as they run — what the input supplied,
and what the code compared it against. When the fuzzer sees the program compared input bytes against a
constant, it can try *substituting that constant into the input*. The gate the program is guarding hands the
fuzzer the key. In libFuzzer this comes from the compiler's `trace-cmp` instrumentation and its
value-profiling mode; in AFL++ the same idea is called CmpLog. Comparison tracing costs speed, so it is
switched on when a campaign stalls at a known gate. And it has an honest limit: it cannot fix a checksum —
no observed operand *is* a valid checksum for mutated data until the checksum itself is recomputed, which is
harness work, not feedback work.

```mermaid
flowchart TD
    A["Instrumented target runs one input"]
    B["Coverage map records edges fired and hit counts"]
    C["Fuzzer compares map with the global map"]
    D{"New edge or new hit-count bucket?"}
    E["Input joins the corpus - mutate it next"]
    F["Input is discarded - the trail is cold"]
    G["Comparison tracing logs near-miss operands"]
    H["Mutator substitutes logged constants into inputs"]
    C --> D
    A --> B
    B --> C
    D -->|"yes"| E
    D -->|"no"| F
    B --> G
    G --> H
    H --> E
```

## The harness: the small doorway you build

> **The big idea:** A harness is a small doorway you build into one function, so the fuzzer can feed that function directly — a small, fast harness beats a large, slow one every time.

A fuzzer needs somewhere to pour its inputs. Feeding them through the target's normal front door — starting
the whole application, waiting for it to load, handing it a file, waiting for it to finish, shutting it down
— costs perhaps a second per input, and a second per input means a few thousand inputs per hour: a search
that never gets anywhere. The craft's answer is the <mark>harness</mark>: a small program you write, whose
whole job is to take a block of bytes from the fuzzer and hand those bytes directly to the one function you
want tested — the parser entry point, the decoder, the function that consumes untrusted data. No application
startup. No user interface. No files on disk in the hot loop. Just bytes in, function called, return. A good
in-process harness runs the target thousands of times per second, and at that speed the statistics of the
search change completely: millions of inputs a day, deep coverage within hours.

This is where trunk chapter 04 earns its keep. A harness is a claim about processes and memory: *this
process will be kept alive and fed input after input* — which means everything the target function leaves
behind in memory is still there when the next input arrives. State leaking between inputs is the harness bug
that poisons more campaigns than any other: crashes that cannot be reproduced, because they needed the
previous input's leftovers. The discipline follows directly: build the smallest harness that reaches the
target surface, initialize once outside the per-input path where the engine allows it, reset or isolate
leaking state, reject oversized inputs early with a cheap length check, and return cleanly on invalid input
instead of exiting. Keep the harness deterministic — no randomness, no clocks, no network — because a
finding you cannot replay is a finding you cannot prove.

The harness is also where hard gates are honestly dealt with. Recall the checksum problem from the coverage
section: mutation breaks checksums, and a target that verifies a checksum before parsing will reject nearly
every mutant at the door. The fix is not to hope; it is to decide, explicitly, where the fuzzing boundary
sits. Common honest choices:

| Gate | Harness-level answer |
|---|---|
| Magic header | Seed with a valid header, and put the magic bytes in the dictionary |
| Checksum or CRC | Harness or custom mutator recomputes the checksum after each mutation |
| Compression layer | Mutate the decompressed form; the harness recompresses before calling the target |
| Length consistency | Mutator repairs length fields after edits |
| Encryption or signing | Fuzz *after* the verification step — the harness calls the code inside the gate |
| Deep nesting limit | Seeds at several depths, plus a size cap in the harness |

Each of those is a trade you should be able to state out loud: fuzzing after the signature check means the
signature code itself is not being fuzzed by this campaign. That is often the right trade — the parser
behind the gate is the bigger risk — but it is a trade, recorded in the campaign notes, not an accident. A
planned leaf of this twig, `harness-engineering-explained`, takes the doorway itself as its whole subject;
this chapter needs only one working harness, and the next section builds it.

```diff
- Point the fuzzer at the whole application and let it figure things out
+ Build a small harness into the one function that eats untrusted bytes — small and fast beats large and slow
```

## A worked example: one small target, one real bug

> **The big idea:** Everything above becomes real the moment you watch a fuzzer find a bug you planted and can point to — in code you can read in one sitting.

Enough description. Here is the complete, working setup: a tiny C parser with a real bug of a classic class,
a libFuzzer harness wrapped around it, and the exact commands to build and run it. Nothing in this section
is illustrative pseudo-code; the file below compiles exactly as written with Clang, and the bug it contains
is the bug the fuzzer will find.

The target pretends to parse a small packet format. A packet begins with four magic bytes, `FUZZ`. The fifth
byte is a length: how many payload bytes follow. The parser adds up the payload bytes and returns the sum.
The bug is the oldest one in this field, hiding in one trusting line: the length byte is believed without
ever checking that the input actually *contains* that many payload bytes. If the length says 200 and the
input holds 6 bytes in total, the summing loop cheerfully reads far past the end of the input — an
<mark>out-of-bounds read</mark>, reading memory the program was never given. On an ordinary build this might
return garbage, or crash, or — worst of all — appear to work. Under AddressSanitizer, the sanitizer this
chapter pairs with the fuzzer, it is caught the first time it happens, named, and reported with the exact
line.

```c
// target.c — a tiny packet parser with a real bug, for this chapter.
// Format: 4 magic bytes "FUZZ", 1 length byte, then that many
// payload bytes. The parser returns the sum of the payload bytes.
#include <stddef.h>
#include <stdint.h>
#include <string.h>

static int ParsePacket(const uint8_t *data, size_t size) {
    if (size < 5) return 0;
    if (memcmp(data, "FUZZ", 4) != 0) return 0;
    uint8_t len = data[4];
    // BUG: len is trusted without checking that the input really
    // holds 5 + len bytes, so the loop reads past the end of the
    // input whenever len is larger than size - 5.
    unsigned int sum = 0;
    for (uint8_t i = 0; i < len; i++) {
        sum += data[5 + i];
    }
    return (int)sum;
}

int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
    (void)ParsePacket(data, size);
    return 0;
}
```

Read the harness part, the bottom function, once more. That is the whole doorway: libFuzzer calls
`LLVMFuzzerTestOneInput` with each mutated input's bytes and length, the function hands them to the
parser, and returns. No `main`, no files, no setup per input. The build command compiles the target with
three things fused together — the fuzzing engine itself (`fuzzer`), the coverage instrumentation that comes
with it, and AddressSanitizer (`address`) — plus debugging information (`-g`) so reports name functions and
lines, at a moderate optimization level (`-O1`):

```bash
clang -g -O1 -fsanitize=fuzzer,address target.c -o target
```

Give the fuzzer one honest seed — a small, valid packet — and a corpus directory to work in. This command
writes the eight bytes
`FUZZ`, length 3, and three payload bytes, using printf escapes
so the bytes are exact:

```bash
mkdir -p corpus
printf 'FUZZ\x03\x01\x02\x03' > corpus/seed1
```

Then run the fuzzer against the corpus, capped at sixty seconds for this first walk:

```bash
./target corpus -max_total_time=60
```

What happens, in the order you will see it: the engine loads the seed, runs it, and begins mutating. Most
mutants die at the magic check; the kept ones are any mutant that reaches new code. Sooner rather than later
— with comparison tracing helping at the `memcmp`, and ordinary mutation quite capable of enlarging the
length byte on its own — an input arrives whose length byte exceeds its real payload. The loop walks off the
end of the buffer, AddressSanitizer fires, and the run stops with a report whose shape is always the same:
the error class (`heap-buffer-overflow`, a read), the function and line it blames (`ParsePacket`, at the
summing line), and a stack trace. The engine saves the offending input to a file named `crash-` followed by
a hash, in the directory you ran from.

That saved file is the finding's seed crystal. Replaying it is one command — the same binary, the file as
its only argument — and it must reproduce the same sanitizer report every time:

```bash
./target crash-<hash>
```

> [!WARNING]
> One honest warning about the first run: if the fuzzer instead
> reports a crash *in the harness* — or no crash and flat coverage
> — suspect the doorway before the house. A harness that feeds
> the wrong bytes, leaks state between inputs, or barely reaches
> the target function produces exactly those symptoms. The skill
> is blunt about it: fix harness crashes that are harness bugs,
> not target bugs, and treat an instantly flat coverage line as
> the harness confessing it is too shallow. In this worked
> example the harness is five lines and the bug is real, so a
> clean run should find it quickly; on real code, that suspicion
> order — harness first, target second — will save you days.

> [!TIP]
> Notice what you did *not* need: no payload craft, no exploit,
> no cleverness about the bug in advance. You did not find the
> bug by thinking of it. You built the conditions — a reachable
> doorway, an honest seed, a sanitizer watching — and the search
> found it. That inversion is the entire character of this craft,
> and it is why fuzzing scales where manual testing cannot: the
> human's skill moves from imagining inputs to *aiming the
> machine that imagines them*.

## Corpora and mutation: the fuzzer's memory and imagination

> **The big idea:** The corpus is the fuzzer's memory — campaign quality is bounded by corpus quality more often than by mutator cleverness.

Two working parts deserve names before the campaign sections make sense of them. The first is
<mark>mutation</mark>, the edits the engine makes to inputs. The standard repertoire, in plain words:

| Mutation | What it does to the input | When it helps |
|---|---|---|
| Bit flip | Flips single bits or small groups | Header fields, flags, booleans |
| Byte set | Replaces bytes with interesting values | Lengths, types, opcodes |
| Arithmetic | Adds or subtracts small amounts | Sizes, offsets, counts |
| Block insert | Inserts a chunk, often from the dictionary | Keywords, tags, records |
| Block delete | Removes a span of bytes | Truncation and missing-field paths |
| Block duplicate | Repeats an existing span | Repeated records, chunk lists |
| Splice | Combines two corpus inputs into one | Merging two valid structures |
| Havoc | Stacks many random mutations at once | Broad exploration after warm-up |

Look at that table through the worked example's eyes. The bug needed exactly one edit: the length byte grown
beyond the input's real size. *Arithmetic* on that byte does it; so does *byte set* with a large
replacement; a *bit flip* on its top bit turns a length of 3 into a length of 131. Three roads to the same
crash — which is why a fuzzer that mutates blindly but *keeps what works* is so hard to keep away from a bug
like this. It does not need the right idea. It needs enough tries, and a memory for the tries that went
somewhere new.

That memory is the second working part: the <mark>corpus</mark>. Everything the corpus is for follows from
one principle — it is the set of inputs that collectively cover the program, kept as small and as fast as
possible. Seed selection, done well, obeys a short list: prefer the *smallest* input that exercises each
feature; start from inputs the target accepts end to end; be diverse — one seed per feature, option, and
sub-format; keep seeds independent rather than near-duplicates of each other; keep them synthetic, built by
hand where real files would carry real data; and record where each seed came from. The best seed sources are
usually the project's own test files, minimal hand-built examples, specification examples, and files
produced by the target's own encoder.

The anti-patterns are equally concrete. Seeding with a few multi-megabyte real-world files makes the fuzzer
spend its budget parsing bulk data instead of exploring logic. Seeding only with invalid inputs starts the
search at the rejection path, where it must rediscover validity by chance. And letting a corpus grow
unbounded quietly slows every execution, until the campaign spends its hours re-reading its own memory. The
counter-habit is <mark>minimization</mark> — also called corpus distillation: keep, for each covered edge,
the smallest and fastest input known to cover it, and discard the rest. Run it before the first long
campaign, after merging corpora from parallel runs, and before committing a corpus to version control.
libFuzzer's merge mode does this job for its own corpora; AFL++ ships a dedicated minimizer. One caution,
and it is the skill's own: minimization is relative to one build and one oracle, so keep an unminimized
archive of interesting inputs separately. The minimized corpus is for speed, not for the historical record.

A <mark>dictionary</mark> completes the toolkit: a small file of tokens — magic bytes, keywords, tags,
boundary integers — that the mutator inserts or substitutes as whole units, so the fuzzer does not have to
assemble the format's important words one random byte at a time. Tens of entries suit most binary formats;
keyword- rich text formats may want a few hundred; thousands usually dilute rather than help, because the
mutator spends its budget inserting tokens that are never useful. Build the first dictionary from the
specification and the source's own string constants, then grow it only where a smoke run shows the search
stalling.

> [!NOTE]
> The campaign rhythm, assembled from the parts: harness, seeds
> collected and minimized, a small dictionary, then a *smoke run*
> — a few minutes, watching executions per second and whether
> coverage still grows. Only then the campaign proper: hours to
> days, limits set explicitly, check-ins at planned intervals. A
> coverage curve flat from the first minute is information too —
> shallow harness, wrong seeds, an unpassed gate — and it is
> cheaper to learn that in the smoke run than on the third day.

## A crash is a clue, not a trophy: triage in plain words

> **The big idea:** A crash without a root cause is only a starting point — triage is the honest work that turns a pile of crash files into a short list of real, distinct bugs.

Leave a fuzzer running overnight and it will hand you a directory of crash files. The beginner's instinct is
to count them. Resist it. A hundred crash files may be one bug wearing a hundred slightly different inputs,
or several different bugs mixed together, and the count alone tells you nothing about either.
<mark>Triage</mark> is the disciplined work that converts that pile into knowledge, and its steps are plain,
and none of them are optional:

1. **Deduplicate.** Group the crashes by their sanitizer report
   and stack trace — the chain of function calls that led to the
   failure. Crashes with the same signature are almost always the
   same bug. The unique signatures, not the file count, are the
   campaign's real yield.
2. **Replay.** Run each unique crash against a clean build,
   several times. It must fail the same way every time.
   Deterministic replay is what makes a finding actionable; a
   crash that will not reproduce is a rumour, and rumours are
   reported as rumours or not at all.
3. **Discard what is not the target's.** Crashes that do not
   reproduce on the clean build, and crashes whose traces blame
   the harness rather than the target code, leave the pile here.
   Both are real phenomena; neither is a finding.
4. **Minimize.** Shrink each surviving reproducer — automatically,
   with the engine's reducer — while preserving the failure. The
   minimized input is the smallest one that still triggers the
   bug: the one a maintainer can read, debug, and add to a test
   suite. An eight-byte crash teaches; a two-megabyte crash
   merely accuses.
5. **Classify.** Name what kind of failure each one is: memory
   error, assertion, timeout, out-of-memory, logic error. The
   class decides who fixes it and how urgently.
6. **Root-cause.** For at least the top findings, follow the
   trace to the function and line, and be able to say, in plain
   language, what property of the input triggers the faulty path.
   "It crashes" is an observation. "The length byte is trusted
   without a check against the real input size, so the summing
   loop reads past the buffer" is a root cause — and it is, not
   coincidentally, exactly the sentence the worked example was
   built to let you say.
7. **Rank honestly.** Order the findings by reachability — who
   can supply such an input in a real deployment — and by the
   failure's nature, without inflation. A denial of service is
   reported as a denial of service. Code execution is claimed
   only with proof, never as the decorative upgrade of a crash.

```diff
- One hundred crash files means one hundred vulnerabilities
+ One hundred crash files may be one bug — deduplicate by stack trace before counting anything
```

> [!IMPORTANT]
> The honesty rules are the section, so they get their own
> emphasis: never report an unreproduced crash as a
> vulnerability. Never inflate a crash into an exploit claim
> without the separate analysis that proves it. Report duplicates
> as duplicates — maintainers value that honesty more than
> volume, and your next report is believed because this one was
> accurate. And keep raw crash corpora private until a fix
> exists: a minimized reproducer for an unpatched bug is working
> material, not a souvenir.

What a crash *is*, physically — what the processor and the program's memory are doing at the moment of
failure, why some crashes are instantly fatal and others are silent corruption, and how to read one the way
a mechanic reads a wreck — is the subject of the exploit-development branch's crash chapter, and it is the
natural next read after this one: [What a Crash Really
Is](../../exploit-dev/memory-corruption/what-a-crash-really-is.md). This chapter's triage tells you how to
sort the pile; that chapter teaches you to understand each item in it. The two crafts meet exactly here, at
the saved file named `crash-…`: fuzzing produces them at industrial scale, and exploit development begins by
reading one properly.

> [!TIP]
> The finding report is short because the triage was long: a
> one-sentence summary naming bug class and component; the exact
> affected version; the minimized reproducer, attached; the full
> sanitizer trace; the root cause in plain language; and who can
> reach the bug in real deployments. Then the loop closes — each
> fixed bug's input joins the regression corpus permanently.

## The famous harvest: what fuzzing has actually found

> **The big idea:** Fuzzing is not a promising idea awaiting evidence — it is the proven source of a large share of the real vulnerabilities found in the world's most-examined code.

It is fair to ask, at this point, whether all this machinery actually pays outside of planted examples. The
honest answer is that fuzzing's track record is the reason it is taught at all: coverage-guided fuzzing has
become one of the main engines by which real vulnerabilities in real, heavily reviewed software are found,
and a large share of the memory-safety CVEs of the past decade trace back to a fuzzer rather than to a human
reader. That claim is deliberately phrased without a percentage, because the checkable public example is
better than any statistic: Google's
**OSS-Fuzz** programme, which runs continuous fuzzing as a public
service for important open-source projects, publishes its own reporting of the vulnerabilities and bugs it
has found — tens of thousands of bugs across hundreds of projects over its lifetime, including thousands of
security vulnerabilities, each one a concrete crashing input filed to the project's maintainers, most of
them fixed before any announcement. You do not have to take this chapter's word for fuzzing's harvest;
OSS-Fuzz's public reports are the harvest, itemized, and the sources section links them.

Why did the harvest land where it did? Look at which projects OSS-Fuzz-style fuzzing serves best and the
worked example's shape reappears at industrial scale: parsers and decoders of untrusted bytes — image and
media formats, archives and compression, fonts and documents, protocol implementations, language and
configuration parsers. Large, historic, byte-driven code, written in memory-unsafe languages, walked daily
by millions of polite inputs and almost never by impolite ones. That is precisely the terrain where human
review is weakest and a coverage-guided search is strongest.

> [!NOTE]
> A sober corollary: the easy harvest in famous, continuously
> fuzzed projects is largely *taken* — their shallow bugs are
> gone, and what remains is deeper and rarer. Fuzzing your own
> never-fuzzed parser is the same work at the stage where the
> yield is highest; a first campaign on unfuzzed code is
> routinely the most productive one that code will ever see.

## Fuzzing web inputs vs native code, briefly

> **The big idea:** The craft was born on native code, where inputs are bytes and failures are crashes; on the web the inputs are requests and the failures are quieter — the loop survives, the oracle changes.

Everything so far has been native code: programs compiled to run directly on a processor, written in
languages like C and C++ where the programmer manages memory by hand and can therefore mismanage it. That is
fuzzing's home ground, for structural reasons. The input is a block of bytes. The failure oracle — the
signal that says "this input found something" — is loud: a crash, a sanitizer report. And execution is fast
and local, so the millions-of-tries arithmetic works.

Web fuzzing exists and is useful, but every one of those three properties softens, and it is worth seeing
the contrast plainly:

| Dimension | Native-code fuzzing | Web-input fuzzing |
|---|---|---|
| Input unit | A block of bytes: file, packet, message | A request: parameters, headers, bodies, uploaded files |
| Typical target | One parser or decoder function, via a harness | An endpoint or workflow, via its real interface |
| Main oracle | Crash or sanitizer report | Behaviour differences: errors, timing, content, state changes |
| Bug classes | Memory safety first: OOB, UAF, overflow | Injection, logic, and parser bugs in the application's own terms |
| Speed | Thousands of executions per second, in-process | Bounded by the application's real response time |
| Coverage signal | Compiler instrumentation, direct | Rarely available; mostly black-box feedback |

The deepest difference is the oracle. A native crash announces itself. A web bug usually does not: the
mutated parameter that reaches a query, a template, or a deserializer may produce a response that differs
only subtly — an error class, a timing shift, a fragment of unexpected content — and telling signal from
noise is the web fuzzer's whole skill. That is why the web branch's own chapters, on injection and its
relatives, teach their crafts separately, and why the engine families in the next section are native-code
tools. The shared inheritance is the loop itself — generate, mutate, observe, keep what behaves differently
— and the shared gate, which on the web matters far more: native fuzzing stresses a copy on your desk, while
web fuzzing's inputs necessarily arrive at a running service, so the question of *whose service, and with
what permission* is not a formality there. It is the whole gate, and it is why this chapter's worked example
is a program on your own machine.

## The fuzzer families

> **The big idea:** Three engines dominate the craft — libFuzzer, AFL++, and honggfuzz — and they differ in shape, not in spirit: all three watch coverage and keep what reaches new code.

When you run real campaigns, the choice of engine is the first practical decision, and the field has
largely settled. The table is pitched at the level the full reference supports; the skill goes deeper.

| Engine | Model | Strengths | Watch out for |
|---|---|---|---|
| libFuzzer | In-process, coverage-guided | Fast, easy CI fit, great sanitizer pairing | One target per binary; process state needs care |
| AFL++ | Forkserver and persistent mode | Strong mutators, scaling across instances, custom mutators | Setup complexity, system tuning |
| honggfuzz | In-process and external modes | Good sanitizer and Linux performance-counter support | Smaller community, fewer examples |

The shapes, in one breath each. **libFuzzer** lives *inside* the target process: the harness function from
the worked example is its doorway, engine and target are one binary, and there is no process startup between
inputs — which is why it is fast, and the default for continuous integration and OSS-Fuzz-style services.
**AFL++**, the maintained successor of the original AFL, drives the target from outside — through a
forkserver that clones a warmed-up process per input, or a persistent mode that loops inside it — and brings
the craft's strongest mutation machinery and multi-instance scaling, at the price of a more involved setup.
**honggfuzz** covers similar ground with its own instrumentation and strong Linux support. Beyond the three,
the skill's map includes the original AFL (superseded for new work), generation-based tools such as Boofuzz
for protocols, grammar-based generators in the Peach and Domato style, and Radamsa-style general-purpose
mutators for quick black-box campaigns with no coverage feedback.

Choosing, honestly: start where your build already points. A Clang-built library with a natural function to
feed is a libFuzzer target by birth — the worked example is the template. A target you can only run as a
whole program, or a campaign scaled across many cores and days, argues for AFL++. Either way, the decision
matters less than the shared disciplines around it: instrumentation on, sanitizers paired, seeds small and
valid, dictionary built, campaigns measured in executions and coverage rather than in hope.

> [!TIP]
> The sanitizer pairing, since it decides what your oracle can
> even see: AddressSanitizer is the default build — out-of-bounds
> access, use-after-free, double-free — at roughly a two-times
> slowdown. UndefinedBehaviorSanitizer rides alongside it cheaply
> and catches bad shifts, overflows, and misalignments.
> MemorySanitizer hunts uninitialized reads but needs the whole
> stack, libraries included, built for it. ThreadSanitizer hunts
> data races in its own separate campaign; it cannot share a
> binary with AddressSanitizer. Fuzzing with no sanitizer at all
> finds only the crashes the program notices by itself — and
> silent corruption, reported as "no bugs found", is the most
> expensive sentence in this field.

## The defender's half: fuzz the code before someone else does

> **The big idea:** Fuzzing is an offensive technique that exists to make defence real — every finding should end as a fix, a test, or a hardened default.

This branch sits on the offensive side of the library, but fuzzing has always been a double agent: the same
campaign that teaches an attacker where a parser breaks teaches its builders first, if they run it first.
The defender's programme, in the skill's terms, is unglamorous and complete. Fuzz your own parsers before
anyone else gets the chance. Run short fuzzing jobs in continuous integration on every relevant change, and
long campaigns nightly or weekly on dedicated capacity. Treat every sanitizer report in CI as a build
failure, not a warning. Keep the regression corpus in the repository, permanently, so every bug ever found
stands guard against its own return. Add explicit size, depth, and count limits at format boundaries,
validate lengths before allocation, and check integer arithmetic — the worked example's bug, and most of its
cousins, die to exactly those three habits. Prefer memory-safe languages for new code that parses untrusted
input; where native code is required, isolate the parser with least privilege, since a parser rarely needs
network or filesystem access. And track fuzzing coverage as a quality metric — not a vanity metric: the
question is never "how high is the number" but "which parsers have a living campaign, and when did each last
find something".

For detection and response, one habit matters most: a fuzzing-shaped crash in production telemetry —
malformed inputs arriving in clusters, crashes clustering by signature — deserves triage, not dismissal,
because it may be someone else's campaign running against you. Assume any parser bug found internally is
findable externally, and let patch timelines reflect reachability rather than severity scores alone.

```diff
- Fuzzing is what attackers do to our code
+ Fuzzing is what builders do to their own code first — the attacker runs the same search either way, so run it earlier
```

## The story, retold in one breath

> **The big idea:** Aim the machine, feed it honestly, and read its crashes as clues — that is the whole craft.

> A program breaks on the inputs nobody imagined, so a fuzzer
> imagines them by the million: mutating seeds, running the
> target, and — in its smart, coverage-guided form — keeping
> every input that takes the program somewhere new, the way a
> tracker follows a warming scent.

You build it a small doorway, the harness, into the one function that eats untrusted bytes, because small
and fast beats large and slow. You give it a memory, the corpus of small valid seeds, and a vocabulary, the
dictionary, and you bolt on sanitizers so silent corruption becomes a named, located failure. Then you let
it run — and when it hands you crashes, you do the honest human work the machine cannot: deduplicate,
replay, minimize, root-cause, and rank without inflation, because a crash is a clue and not a trophy. The
harvest is proven — the public record of programmes like OSS-Fuzz is a large share of the real
vulnerabilities in the world's most-examined code — and the ethics are the easiest in this library, for
exactly as long as the target stays yours: your code, your machine, your desk. Aim the machine. That aiming
— the harness, the seeds, the oracle, the triage — is the craft, and it is now yours.

## Sources & references

- OSS-Fuzz — Google's continuous fuzzing service for open-source
  projects: the public documentation, and its published reporting
  of the bugs and vulnerabilities found, are the checkable public
  record this chapter's harvest section rests on.
  https://google.github.io/oss-fuzz/
- libFuzzer — the official documentation for the in-process,
  coverage-guided engine used in this chapter's worked example,
  including the harness contract, corpus merge and minimization
  modes, dictionaries, and value profiling.
  https://llvm.org/docs/LibFuzzer.html
- AFL++ — the official documentation for the AFL++ engine family:
  instrumentation, forkserver and persistent modes, CmpLog,
  custom mutators, and the corpus tools `afl-cmin` and `afl-tmin`.
  https://aflplus.plus/
- honggfuzz — the official project documentation for the
  honggfuzz engine, its modes, and its sanitizer integration.
  https://honggfuzz.dev/
- AddressSanitizer — the official documentation for the memory
  error detector paired with the fuzzer throughout this chapter.
  https://clang.llvm.org/docs/AddressSanitizer.html

The full reference for everything in this chapter — engine selection in depth, coverage-guided theory,
corpus science, dictionary construction, the sanitizer integration matrix, protocol and stateful fuzzing,
and the complete campaign workflow — is the skill file linked at the top:
[Arsenal/fuzzing/offensive-fuzzing/SKILL.md](../../../Arsenal/fuzzing/offensive-fuzzing/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
