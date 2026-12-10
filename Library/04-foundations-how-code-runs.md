# How Code Runs: Processes, Memory, and What a Program Really Is

*You are here: Library (trunk) — back to the [Library front door](README.md)*
**Level:** <kbd>Start here</kbd> — written for a reader with no security background at all.

```mermaid
flowchart LR
    A["Library"]
    B["Trunk: the opening chapters"]
    C["Chapter 04: How Code Runs"]
    A --> B
    B --> C
```

Every day you tap an icon and something happens: a chat opens, a photo
editor loads, a game starts. It feels like the icon *is* the program,
the way a light switch feels like the electricity. This chapter opens
the wall. By the end you will know what a program actually is — not a
picture on a screen, but instructions and data — what happens in the
moment between tapping and seeing, where a running program keeps its
working notes, and why programs sometimes stop dead with a crash. That
last question matters more than it might seem: the memory picture
built here is the same picture the rest of this Library uses when it
talks about crashes, bugs, and the people who study both.

**Before you start:** The three trunk chapters before this one.
[How the Web Works](01-foundations-how-the-web-works.md) gives you the
request-and-response picture of networked software;
[Networks, Systems, and Identity](02-foundations-networks-systems-and-identity.md)
introduces the operating system and the machine it runs on; and
[How Security Work Is Framed](03-foundations-how-security-work-is-framed.md)
sets the permission frame everything in this Library works inside.
Nothing here needs mathematics beyond counting, and the one small
program in this chapter is explained line by line.

**The full reference:** This chapter is the on-ramp. Where it leads is
[What a Crash Really Is](exploit-dev/memory-corruption/what-a-crash-really-is.md),
which takes the memory picture below and slows a crash down to the
level of the machine itself, and
[Reading a Binary](reverse-engineering/first-steps/reading-a-binary.md),
which shows how to inspect a program file before it ever runs. Read
this chapter first; both of those assume it.

> [!NOTE]
> **At a glance:**
> - A <mark>program</mark> is instructions plus data; a <mark>process</mark> is that program alive and running.
> - <mark>Source code</mark> is for humans; <mark>machine code</mark> is what the processor actually executes.
> - The <mark>operating system</mark> loads the program, gives it a private memory space, and fields its requests.
> - Memory is organised into regions — code, data, <mark>heap</mark>, and <mark>stack</mark> — plus the processor's own tiny desk of <mark>registers</mark>.
> - A crash is what happens when a program breaks the memory rules and the machine stops it.

> [!NOTE]
> Everything in this chapter is safe to try on your own machine. The
> one program below is yours: you will type it, build it, and run it
> yourself, and nothing in it touches anyone else's system.

## What a program is: instructions plus data

> **The big idea:** A program is a list of instructions and the data they work on — nothing more mystical than that, and nothing less.

Strip away the icon, the window, and the brand name, and a
<mark>program</mark> is two things bundled together:

- **Instructions** — an ordered list of operations: add these two
  numbers, compare those two values, if the answer is yes do this,
  otherwise do that, repeat until done.
- **Data** — the material the instructions work on: numbers, text,
  pictures, the contents of a file, the score in a game.

A recipe is the everyday shape of it. The recipe's steps are
instructions; the ingredients are data. But the analogy hides one
difference that matters: a recipe's reader is a person who can
improvise, while a program's reader is a machine that cannot. Every
step must be spelled out in complete, unambiguous detail, because the
machine will do *exactly* what the instructions say — including the
mistakes. A surprising share of everything this Library teaches later
grows out of that single fact: programs do what they are told, not
what their author meant.

Programs also differ from recipes in scale and in appetite. A real
program may hold millions of instructions, and its data may be a
photograph, a database, or a live stream of messages from other
programs. But the shape never changes: instructions acting on data,
one step at a time, very fast.

> [!IMPORTANT]
> Hold the two halves apart in your mind from the start. Many failures
> — and many attacks — happen at the seam between them, when something
> that was supposed to be treated as <mark>data</mark> gets treated as
> <mark>instructions</mark> instead. Chapter 01 made the same point
> about the browser running a page's scripts; here it is at the level
> of every program on every machine.

## Source code and machine code: the same program, twice

> **The big idea:** Humans write source code; processors execute machine code; something must translate, and when it translates decides a great deal.

The instructions in a program exist in two very different forms.

**<mark>Source code</mark>** is the human-facing form: text written in
a programming language such as C, Python, Rust, or JavaScript. It has
names for things (`counter`, `add_one`), structure a person can read,
and comments the machine ignores. Source code is what programmers
write, review, argue about, and store.

**<mark>Machine code</mark>** is the processor-facing form: a stream
of numbers, each number (or short group of numbers) encoding one tiny
operation the processor hardware knows how to perform — move a value,
add, compare, jump to another instruction. There are no helpful names
and no comments. Machine code is what actually runs. A processor has
never in its life executed a line of source code.

So every program faces a translation problem: how does the
human-written text become the number stream the processor eats? There
are two classic answers, and most real systems mix them. That mix is
the next section.

One honest consequence before we move on: the program file you
download and run is usually the machine-code form. The source code —
the readable original — may never leave the author's building. Whole
branches of this Library (reverse engineering above all) exist
because of that gap: reading what a program does when all you hold is
the translated form.

```diff
- The processor reads the program's source code and follows it
+ The processor executes machine code only — source code must be translated first
```

## Compiled, interpreted, and everything between

> **The big idea:** Compiled programs are translated once, up front; interpreted programs are translated as they run; hybrids translate in two stages — and the difference is timing, not quality.

**<mark>Compiled</mark>** languages take the first road. A program
called a <mark>compiler</mark> reads the whole source code, checks it,
and produces a finished machine-code file — an
<mark>executable</mark> — before anyone runs it. C, C++, Rust, and Go
work this way. Translation happens once, on the author's side (or on
yours, if you build from source), and afterwards the machine code
runs directly on the processor at full speed.

**<mark>Interpreted</mark>** languages take the second road. No
finished machine-code file is produced ahead of time. Instead, another
program — an <mark>interpreter</mark> — reads the source code at run
time and carries out its instructions step by step. Classic Python,
Ruby, and shell scripts work this way: when you "run" a Python
program, the program that truly runs on the processor is the Python
interpreter, and your source is, from the processor's viewpoint, its
data.

**Hybrids** translate in two stages. Java and C# compile source into
an intermediate form called <mark>bytecode</mark> — not human text,
not quite machine code — which a virtual machine then interprets or
re-compiles while running. Modern JavaScript engines and CPython do
a version of this too: CPython first compiles your source into
bytecode (the `.pyc` files Python keeps in its cache folders), and
its interpreter then executes that bytecode.

| | Compiled (C, Rust, Go) | Interpreted (Python, Ruby) | Hybrid (Java, C#) |
|---|---|---|---|
| When translation happens | Once, before running | During running, step by step | Once to bytecode, then during running |
| What you distribute | The executable | The source (plus the interpreter must exist) | The bytecode (plus the virtual machine) |
| Typical speed of the result | Fastest | Slower per step | In between, often close to compiled |
| Can you read what ships? | Only with reverse-engineering tools | Yes — it is the source | With bytecode tools, partially |

Two misunderstandings to retire early. First, "compiled" and
"interpreted" describe *how a language implementation runs a
program*, not how good the language is; the same language can exist
in both forms. Second, an interpreter is itself a compiled program —
at the bottom of every stack of translations sits machine code
running on real hardware. There is no other bottom.

> [!TIP]
> A quick field test: if you can open the program in a text editor
> and read it, you are holding source that something must interpret.
> If the file is opaque numbers, you are holding machine code or
> bytecode — and [Reading a Binary](reverse-engineering/first-steps/reading-a-binary.md)
> is the chapter that teaches you to inspect it properly.

## Program and process: the recipe and the cooking

> **The big idea:** The program is the still, stored thing; the process is the living instance — and one program can be many processes at once.

Now the distinction this chapter's title promises. A
<mark>program</mark> is the stored artefact: the executable file on
disk, still and unchanging, like a recipe card in a drawer. A
<mark>process</mark> is what exists when that program is *run*: a
living instance with its own memory, its own state, its own lifetime.
The recipe card does not get hot; the cooking does.

The difference shows itself in ordinary use:

- Open the same application twice and you may get **two processes**
  from one program — each with its own memory, neither able to see
  the other's working notes. Close one and the other keeps running.
- A process has a beginning (it was started), a life (it runs, waits,
  works), and an end (it exits, or is stopped). A program on disk has
  none of these; it simply sits there between runs.
- When people say "the app crashed," the precise statement is: *a
  process died unexpectedly*. The program file is still on disk,
  unharmed, ready to be run again — which is why restarting "fixes"
  so many problems: you get a fresh process from the same program.

| | Program | Process |
|---|---|---|
| What it is | Instructions plus data, stored as a file | A running instance of a program |
| Lives where | On disk (or other storage) | In memory, under the operating system's care |
| How many at once | One file | As many instances as are started |
| Has state that changes? | No — the file is still | Yes — memory, open files, progress |
| Can it crash? | No | Yes — crashing is something processes do |

> [!NOTE]
> The operating system gives every process a number, its
> <mark>process ID</mark> (PID), so the system — and you — can tell
> instances apart. Two windows of the same editor are two PIDs from
> one program. Task managers and process listings are, at heart,
> lists of PIDs with the name of the program each one came from.

Why does this Library insist on the distinction so early? Because
nearly every later chapter is about processes, not programs: memory
belongs to processes, crashes happen to processes, permissions are
held by processes. The program is the text; the process is the event.

## The launch: what the operating system does

> **The big idea:** Starting a program is a small ceremony: the OS reads the file, builds a private memory space, loads the code into it, and only then lets the first instruction run.

You tap the icon. Between that tap and the program's first real
instruction, the <mark>operating system</mark> — the <mark>OS</mark>:
Windows, macOS, Linux, Android, iOS — performs a launch sequence on
the program's behalf. On Linux the sequence is triggered by the
`execve` system call (system calls get their own section below); the
shape is the same in spirit on every system:

1. **Read the file's header.** The OS checks the executable's opening
   bytes, which describe how the file is organised: where its code
   is, where its starting data is, and which instruction is first.
   A file whose header does not describe a valid executable is
   refused — this is the "not a valid application" error you may
   have met.
2. **Create the process and its address space.** The OS sets up a
   new process with a fresh, private range of memory addresses — its
   <mark>address space</mark> — empty except for what is loaded next.
   Private is the load-bearing word: the new process cannot see any
   other process's memory, and they cannot see its.
3. **Load the segments.** A program called the <mark>loader</mark>
   (part of the OS, with help from a small runtime linker inside the
   process) copies the file's code and starting data into that
   address space, and loads any shared <mark>libraries</mark> —
   bundles of ready-made code the program depends on — alongside it.
4. **Prepare the starting desk.** The OS places the program's initial
   working materials: the command-line arguments, environment
   settings, and an empty stack ready for the first function call.
5. **Hand over control.** The processor begins executing at the
   program's entry point. From this instant, the program is running
   — and everything it does, it does inside the space and rules the
   OS prepared.

```mermaid
flowchart TD
    A["You start the program"]
    B["OS reads the executable header"]
    C["OS creates a process with a private address space"]
    D["Loader places code, data, and libraries in memory"]
    E["OS prepares arguments and an empty stack"]
    F["Processor runs the first instruction"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

> [!IMPORTANT]
> Notice what the launch picture gives you for free: isolation.
> Because each process gets its own address space, an ordinary bug
> in one process — even a crash — cannot directly scribble on
> another process's memory. The walls are the default. Much of
> security work, later in this Library, is about the deliberate
> doors in those walls and the rare ways over them.

## Memory in plain words: the rooms of a process

> **The big idea:** A process's memory is divided into regions with different jobs and different rules — code you may execute but not rewrite, data that lasts, a heap for the asking, a stack for the moment.

Stand inside a running process and look around. Its address space is
not one undifferentiated pool; it is divided into regions, each with
a job. The crash chapter calls the full layout the process's
<mark>memory map</mark>; here is the plain-words tour, which that
chapter builds on directly.

| Region | What lives there | Rules of the room |
|--------|------------------|-------------------|
| Code (text) | The program's own instructions, loaded from the file | May be read and executed; not written — the recipe is nailed to the wall |
| Read-only data | Fixed text and constants the program was born with | May be read; never changes |
| Data | <mark>Global variables</mark>: values shared by the whole program, lasting its whole life | Read and written freely by the program |
| <mark>Heap</mark> | Memory the program requests while running, in sizes decided at run time | Read and written; must be asked for and handed back |
| <mark>Stack</mark> | Working memory for the function call happening right now, and the ones it is nested inside | Read and written; grows and shrinks automatically as functions call and return |
| (Above it all) | The operating system's own region | Present in the map, forbidden to the process — the landlord's floor |

Memory is granted in fixed-size blocks called <mark>pages</mark> —
commonly 4096 bytes — and every page carries
<mark>permissions</mark>: may this page be read, written, executed?
The table's "rules of the room" are those permissions, enforced by
hardware, not by politeness. A program that tries to write to its
code pages is refused by the machine itself. Keep that sentence; the
crash section spends it.

The traditional drawing of the layout puts the stack at high
addresses and the heap lower, growing toward each other as each
expands — the heap upward, the stack downward:

```mermaid
flowchart TD
    A["High addresses: the stack, growing downward"]
    B["Free space: room for both to grow"]
    C["The heap, growing upward"]
    D["Data: global variables"]
    E["Read-only data and code"]
    F["Low addresses"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

### The stack: trays for work in progress

Programs are built from <mark>functions</mark> — named pieces of work
that call each other. When function A calls function B, the machine
must remember where A left off, and B needs scratch space for its own
notes. The <mark>stack</mark> is that remembering system, and its
shape is a pile of trays: each call pushes a new tray — a
<mark>stack frame</mark> holding that call's local variables and the
note of where to return to — and finishing pops it off. Only the top
tray is active. The last function called is always the first to
return, and the pile can be deep: A called B called C called D, four
trays waiting in order.

Two honest consequences. Local variables live on the stack, so they
are born when their function is called and vanish when it returns —
which is why a function cannot "remember" a local value between
calls unless something copies it elsewhere. And the stack is finite:
a function that calls itself without ever stopping — runaway
<mark>recursion</mark> — pushes trays until there is no room, a
failure whose name you may have met: the stack overflow.

### The heap: the warehouse with a manager

Local variables are sized before the program runs, but real programs
need memory whose size is known only *while* running: a file's
contents, a photo being edited, a list that grows with use. That
memory comes from the <mark>heap</mark>. The program asks a manager —
the <mark>allocator</mark> — for a block of a stated size (in C, with
`malloc`), uses it, and hands it back when finished (`free`). Unlike
stack trays, heap blocks live until they are explicitly handed back,
and they can be any size the moment demands.

The heap's bargain has a price: the program must keep its promises.
Ask for a block and write past its end, and you scribble on a
neighbour or on the manager's own bookkeeping. Hand a block back and
keep using it, and you are writing in a room that may already have a
new tenant. The crash chapter returns to each of these broken
promises by name; for now, hold the contrast:

| Question | Stack | Heap |
|----------|-------|------|
| Who decides the size? | The compiler, per function | The program, per request |
| How long does it live? | Until the function returns | Until explicitly handed back |
| Who cleans up? | Automatic, on return | The program — or nobody |
| Typical contents | Local variables, return notes | Files, images, records, growing lists |

```diff
- All of a program's memory works the same way
+ Stack memory is automatic and short-lived; heap memory is requested, manual, and lasts until handed back
```

## Registers: the processor's desk

> **The big idea:** Registers are the processor's own few, fast slots — the desk it works on, while memory is the warehouse behind it.

Everything so far lives in memory, but the processor does not do its
arithmetic in memory. It works on a desk: a small set of storage
slots inside the processor itself called <mark>registers</mark>. A
register holds one value — a number, or an address — and the
processor can read and change registers essentially instantly, far
faster than reaching into memory. Instructions, at bottom, mostly say
things like: take the value in this register, add the value in that
one, put the result here; load this register from that address in
memory; store this register back.

Only a handful of registers have jobs you need by name at this level:

- The <mark>instruction pointer</mark> (`rip` on the common x86-64
  machines) holds the address of the *next instruction to execute*.
  It is the processor's bookmark, and the single most consequential
  value in the machine: whatever it points at is what happens next.
- The <mark>stack pointer</mark> (`rsp`) points at the current top of
  the stack — where the active tray sits.
- The rest are general-purpose: arguments being passed to a function,
  values mid-calculation, loop counters — the supporting cast.

> [!TIP]
> Why a foundations chapter names registers at all: because a crash
> freezes the desk exactly as it was. When the crash chapter teaches
> you to "read the registers," it means reading this desk — above all
> the instruction pointer, which tells you where execution was, and
> often what it was sent to next.

## One small program, built and run by hand

> **The big idea:** One honest program, twenty lines long, already contains the whole map: a global in data, a local on the stack, a block on the heap.

Time to stop touring and stand inside one. Here is a complete C
program. It is small on purpose; every line is explained, and it
genuinely builds and runs exactly as shown.

```c
#include <stdio.h>
#include <stdlib.h>

static int counter = 41;          /* lives in the data segment */

int add_one(int n)                /* runs in its own stack frame */
{
    int local = n + 1;            /* lives on the stack */
    return local;
}

int main(void)
{
    int *box = malloc(sizeof(int));   /* the box lives on the heap */
    if (box == NULL) {
        return 1;
    }
    *box = add_one(counter);
    printf("counter (data segment) = %d at %p\n", counter, (void *)&counter);
    printf("*box    (heap)         = %d at %p\n", *box, (void *)box);
    printf("add_one did its work on the stack\n");
    free(box);
    return 0;
}
```

Read it top to bottom:

- The two `#include` lines borrow ready-made declarations: `printf`
  (print formatted text) from `stdio.h`, and `malloc` / `free` from
  `stdlib.h`. Libraries again — other people's compiled code, doing
  standard jobs.
- `counter` is a <mark>global variable</mark>, born with the value 41.
  It lives in the **data** region for the process's whole life.
- `add_one` is a function. When called, it gets its own stack frame;
  its parameter `n` and its local variable `local` live there, and
  both vanish when it returns the result.
- `main` is where execution starts — the entry point the loader hands
  control to. It asks the allocator for heap space the size of one
  integer: `malloc(sizeof(int))`. The answer, `box`, is a
  <mark>pointer</mark> — a variable whose value is an address, the
  heap block's address.
- The `if` checks the bargain's failure case: if no memory was
  available, `malloc` answers `NULL` (address zero, deliberately
  unusable) and the program exits instead of proceeding.
- `*box = add_one(counter);` reads: call `add_one` with 41; it
  computes 42 on the stack and returns it; store that 42 *in the heap
  block `box` points at*. The `*` is C's way of saying "at the address
  this pointer holds."
- The two `printf` lines print each value **and its address** (`%p`).
  This is the chapter's map made visible: you will see with your own
  eyes that the data region and the heap are different neighbourhoods.
- `free(box)` hands the heap block back, and `return 0` reports
  success to the operating system.

Build it and run it. On a Linux machine (or any machine with the
standard C tools):

```bash
gcc -Wall -Wextra -o hello hello.c
./hello
```

The first line is the compiler at work — source in, executable out;
`-Wall -Wextra` asks it to report anything suspicious it notices. The
second line runs the executable: a new process is born, does its
work, and exits. What it prints (the addresses will differ on your
machine, and differ again on every run — the OS deliberately varies
them, a protection the crash chapter names <mark>ASLR</mark>):

```text
counter (data segment) = 41 at 0x59617dd0b010
*box    (heap)         = 42 at 0x59618438f2a0
add_one did its work on the stack
```

Three things to notice. The **values** are exactly as predicted: 41
and 42, every run, because the instructions and starting data are
fixed. The **addresses** are large, unlike each other, and unstable
between runs — data and heap really are far-apart neighbourhoods, and
the map is re-dealt each launch. And the third line is a small
honesty: `add_one`'s stack frame is already gone by the time anything
prints. The stack did its work and cleaned up after itself, exactly
as the trays promised.

> [!NOTE]
> No C compiler handy? The same anatomy exists in every language.
> A Python program's interpreter is itself a compiled process with
> this same map; your Python variables are objects it manages on its
> heap, and its function calls push frames on a stack of its own.
> The rooms are the same — only the tour guide differs.

## System calls: asking the operating system

> **The big idea:** A process cannot do the important things itself — so it asks the OS, through a system call, and the OS decides.

For all its memory and speed, a process lives in a walled garden. It
cannot read a file, print to the screen, talk to the network, or even
ask what time it is by reaching out and doing it: the hardware and
the outside world belong to the operating system. When a process
needs one of those things, it makes a <mark>system call</mark> — a
formal request across the wall: *OS, do this for me, and tell me how
it went.*

You have already met three system calls without their names:

- The `printf` in the demo ends, underneath, in the `write` system
  call: *write these bytes to the screen (or wherever output goes).*
- The launch itself was `execve`: *replace this process's program
  with that file, and start it.*
- When the demo exits, `exit_group` tells the OS: *I am finished;
  take back my memory and my desk.*

A few more, named because later chapters use them constantly:

| System call (Linux) | In plain words |
|---------------------|----------------|
| `read` | Bring me bytes from a file or connection |
| `write` | Send these bytes to a file, the screen, or a connection |
| `openat` | Open this file and give me a handle to it |
| `mmap` | Map memory (or a file) into my address space |
| `execve` | Replace my program with another and run it |
| `fork` / `clone` | Create a new process |
| `exit_group` | End this process and return everything |

Two properties make system calls a security topic and not just a
plumbing detail. First, **the OS checks**: a system call is a request,
not an order, and the OS refuses requests outside the process's
permissions — this is where the walls get enforced, thousands of
times a second. Second, **the boundary is observable**: tools exist
that list every system call a process makes, which makes them one of
the first instruments reached for when studying what an unfamiliar
program actually does, as opposed to what it claims to do.

```mermaid
flowchart LR
    A["Process needs something outside its walls"]
    B["System call: a formal request to the OS"]
    C["OS checks the request against permissions"]
    D["OS does the work, or refuses"]
    E["Result returns to the process"]
    A --> B
    B --> C
    C --> D
    D --> E
```

> [!WARNING]
> The wall has a direction. A process asks; the OS decides. But
> notice what the process supplies with each request: addresses,
> sizes, names, and numbers — all chosen by the program, including
> its bugs. When a program is tricked into asking for the wrong
> thing, the OS may faithfully do that wrong thing, because the
> request was properly formed and properly permitted. Chapter 03's
> lesson in miniature: the frame checks *who may ask*, not whether
> the asking was wise.

## Files and handles: things outside memory

> **The big idea:** A process refers to the outside world through handles — small numbered tickets the OS issues — and nearly everything becomes a file-like thing with a handle.

Memory is where a process thinks; it is not where anything is kept.
Files on disk, the screen, the keyboard, a network connection: all of
it is outside the process, reachable only through the OS. When a
process opens one of these things, the OS hands it a
<mark>handle</mark> — on Linux and its relatives, a small non-negative
integer called a <mark>file descriptor</mark>. The process then uses
the number, not the thing itself, in its system calls: `read` from
descriptor 3, `write` to descriptor 1.

Three descriptors are issued to every process at launch, before it
asks for anything:

| Descriptor | Name | Usually connected to |
|------------|------|----------------------|
| 0 | Standard input | The keyboard, or whatever feeds the program |
| 1 | Standard output | The screen, or wherever results go |
| 2 | Standard error | The screen, reserved for complaints |

This is why the demo's `printf` could print without "opening" the
screen: descriptor 1 was already there, inherited at launch. And it
explains a trick you will use constantly: because output is just a
descriptor, the OS can point descriptor 1 at a *file* instead of the
screen — which is all that "redirecting output" (`./hello > out.txt`)
ever was. The program changes nothing; the OS re-points the ticket.

> [!TIP]
> The handle idea generalises far beyond files, and the generalisation
> is the point: on these systems, *almost everything is a file* —
> devices, connections, even some system information — because one
> uniform ticket system (`open`, `read`, `write`, `close`, a number)
> is simpler and safer than a special mechanism per kind of thing.
> When later chapters speak of leaking, inheriting, or exhausting
> descriptors, they are talking about these tickets.

## Threads: several workers, one house

> **The big idea:** Threads are multiple lines of execution inside one process — sharing the house and its memory, each with its own stack and desk.

One process, so far, has meant one line of execution: one instruction
pointer, stepping through the code. Real programs often need several
things progressing at once — a chat app downloading a photo while you
keep typing — and the mechanism is the <mark>thread</mark>. A thread
is a separate line of execution *inside* a process: it has its own
instruction pointer, its own registers, and its own stack (its own
pile of trays), but it shares the process's house — the same code,
the same globals, the same heap, the same open handles.

The sharing is both the power and the hazard. Power, because threads
cooperate cheaply: one thread can place a result on the heap and
another can pick it up, no asking the OS to carry messages. Hazard,
because two threads writing the same memory at the same moment can
interleave their steps into nonsense — a class of bug called a
<mark>race condition</mark>, where the answer depends on timing the
program does not control. Programs defend shared data with locks —
only one thread in this room at a time — and forgotten or misused
locks are a rich source of the intermittent failures the crash
chapter warns about: crashes that happen one run in twenty, because
the scheduler flipped a different coin.

That is all this chapter needs from threads: several workers, one
house, shared memory, private stacks — and a standing warning that
anything timing-dependent will eventually pick the worst timing.

## Why programs crash

> **The big idea:** A crash is the machine enforcing the rules of this chapter — the process asked memory for something forbidden, and the OS stopped it rather than let it continue wrong.

Assemble the chapter and the crash explains itself. A running process
may only touch memory that is mapped into its address space, in the
ways that memory's permissions allow. When the processor tries an
access that breaks those rules — reading an address where nothing is
mapped, writing to a read-only page, executing bytes from a page
marked as data — the hardware refuses, and the OS delivers the news
to the process as a <mark>signal</mark>. If the process has not
arranged to handle that signal, the default is blunt: the process is
terminated, and the shell reports the famous words — *Segmentation
fault* — the <mark>SIGSEGV</mark> signal's calling card.

The classic ways real programs arrive at that moment are this
chapter's ideas, broken one at a time:

- **The pointer to nowhere.** A variable meant to hold an address was
  never set (or was reset to `NULL`), and the program used it anyway —
  a read from address zero, where nothing is ever mapped.
- **The write that runs long.** A copy on the stack or the heap keeps
  going past the space it was given, overwriting whatever lives next
  door — return notes on the stack, the allocator's bookkeeping on
  the heap.
- **The tenant who moved out.** A heap block was handed back, then
  used again — by then possibly re-let to another part of the
  program, so two owners write in one room.
- **The exhausted pile.** Recursion without a stopping condition
  pushes stack trays until the stack's room runs out.

> [!IMPORTANT]
> Notice what a crash is *not*. It is not the program "deciding" to
> stop, and it is not proof that anyone attacked anything. It is a
> symptom: the visible moment an invisible defect — a missing check,
> a wrong size, a broken lifetime — finally touched the hardware's
> rules. Most crashes are a program falling over its own shoelaces.
> Which ones are more than that is a measurement, not a guess, and
> [What a Crash Really Is](exploit-dev/memory-corruption/what-a-crash-really-is.md)
> teaches exactly that measurement.

How do such defects get *found* before users find them? One of the
field's great instruments is the <mark>fuzzer</mark>: a program that
feeds a target vast numbers of generated, mutated inputs and watches
for crashes, keeping every input that produces one. A fuzzer can
produce thousands of crashes overnight — but crash count is not bug
count, because one defect can be tripped by a thousand different
inputs. Sorting the pile into distinct defects is its own discipline,
and it starts from the frozen moment this chapter has taught you to
picture: the faulting address, the access that failed, and the desk
of registers, caught mid-fall.

```diff
- A crash means the program was attacked, or is badly broken beyond repair
+ A crash is a symptom — the machine stopping a process that broke the memory rules; the defect behind it is the finding
```

## Misconceptions this chapter retires

> **The big idea:** The program is not the icon, RAM is not storage, and closing a window is not the same as a process ending — small confusions, each with a practical price.

- **"The program is the icon / the window."** The icon is a launcher,
  the window is something one process may (or may not) draw. The
  program is a file of instructions and data; the process is the
  living instance. Background processes run with no window at all.
- **"More RAM makes programs faster, full stop."** Memory is room,
  not speed. A process that has room to spare gains nothing from
  more room; a process cramped for room spends its life asking the
  OS to shuffle pages to disk and back — and *that* is the slowdown
  people feel.
- **"Interpreted languages are not real programs."** The interpreter
  is a real program executing real machine code, and the interpreted
  program's instructions and data are as real as any other's. The
  difference is who translates, and when — nothing about reality.
- **"When I close it, it's gone."** Closing a window asks a process
  to end; processes can also linger, restart themselves, or run as
  services with no window to close. The process list, not the
  screen, is the truth about what is running.

## The chapter in one page

> **The big idea:** A program is instructions plus data; a process is that program alive inside walls the OS builds and guards.

- A **program** is <mark>instructions</mark> plus <mark>data</mark>,
  stored as a file. Humans write it as <mark>source code</mark>; the
  processor executes only <mark>machine code</mark>.
- Translation happens once up front (**compiled**), step by step at
  run time (**interpreted**), or in two stages via **bytecode**
  (**hybrid**).
- A **process** is a program running: its own <mark>address space</mark>,
  its own state, its own lifetime, identified by a <mark>process ID</mark>.
- At launch the OS reads the file, creates the process, and its
  **loader** places code, data, and libraries into the fresh space
  before the first instruction runs.
- Memory is zoned: **code** (execute, never write), **read-only data**,
  **data** (globals), the **heap** (requested, manual, lasting), and
  the **stack** (automatic, per-call, self-cleaning) — all granted in
  **pages** carrying **permissions**.
- **Registers** are the processor's desk; the **instruction pointer**
  on it decides what happens next.
- A process reaches the outside world only by asking: **system calls**
  to the OS, and **handles** (file descriptors) naming the things it
  was given.
- **Threads** multiply the workers inside one process, sharing memory
  and keeping private stacks.
- A **crash** is the hardware and OS enforcing the map: an access the
  rules forbid, delivered as a signal, ending the process.

## Glossary: the chapter on one page

> **The big idea:** Every term here names a part of one picture: a program, alive as a process, inside its walled memory.

| Term | One-line meaning |
|------|------------------|
| Program | Instructions plus data, stored as a file |
| Source code | The human-readable form of a program |
| Machine code | The numeric instruction form a processor executes |
| Compiler | The program that translates source to machine code ahead of time |
| Interpreter | The program that carries out source code step by step at run time |
| Bytecode | An intermediate translated form, executed by a virtual machine |
| Executable | A file in machine-code form, ready for the OS to load |
| Process | A running instance of a program |
| Process ID (PID) | The number the OS gives a process to tell it apart |
| Operating system (OS) | The software that owns the hardware and manages processes |
| Loader | The part that places a program's code, data, and libraries into memory |
| Library | A bundle of ready-made code many programs share |
| Address space | The private range of addresses a process may use |
| Memory map | The layout of regions inside an address space |
| Page | The fixed-size block (commonly 4096 bytes) in which memory is granted |
| Permissions | The read / write / execute rules attached to each page |
| Global variable | A value in the data region, lasting the process's whole life |
| Heap | Memory requested at run time and handed back explicitly |
| Allocator | The manager that hands out and reclaims heap blocks |
| Stack | The pile of frames organising function calls |
| Stack frame | One call's tray: its local variables and return note |
| Function | A named piece of work that other code can call |
| Pointer | A variable whose value is an address |
| Register | One of the processor's own few, fast storage slots |
| Instruction pointer | The register holding the address of the next instruction |
| Stack pointer | The register pointing at the current top of the stack |
| Recursion | A function calling itself; runaway recursion exhausts the stack |
| System call | A formal request from a process to the OS |
| File descriptor | The small integer handle naming an open file or connection |
| Thread | A line of execution inside a process, sharing its memory |
| Race condition | A bug whose outcome depends on uncontrolled timing between threads |
| Signal | The OS's named interruption delivering an event (such as a fault) to a process |
| Fuzzer | A program that feeds generated inputs to a target and watches for crashes |

## Sources & references

- Linux man-pages, *execve(2)* — what the OS does when a program is
  started, from the primary source: https://man7.org/linux/man-pages/man2/execve.2.html
- Linux man-pages, *proc(5)* — the `/proc` filesystem, including the
  per-process memory map (`/proc/<pid>/maps`) behind this chapter's
  layout: https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html
- Linux man-pages, *syscalls(2)* — the list of system calls and the
  manual section documenting each: https://man7.org/linux/man-pages/man2/syscalls.2.html
- Linux man-pages, *malloc(3)* and *free(3)* — the heap allocator's
  contract with the program: https://man7.org/linux/man-pages/man3/malloc.3.html
- POSIX.1 (IEEE Std 1003.1), *The Open Group Base Specifications* —
  the standard defining processes, file descriptors, and the standard
  streams across Unix-like systems: https://pubs.opengroup.org/onlinepubs/9699919799/
- Microsoft Learn, *Processes and Threads* — the same concepts
  (process, thread, address space) documented for Windows:
  https://learn.microsoft.com/en-us/windows/win32/procthread/processes-and-threads
- Microsoft Learn, *Virtual Address Space* — how a Windows process's
  private address range is organised:
  https://learn.microsoft.com/en-us/windows/win32/memory/virtual-address-space
- Python Software Foundation, *The Python Tutorial* and the `dis`
  module documentation — CPython's compile-to-bytecode step, from the
  source: https://docs.python.org/3/library/dis.html

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
