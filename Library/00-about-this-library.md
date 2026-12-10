# About This Library
*You are here: Library (trunk) — back to the [Library front door](README.md)*
**Level:** <kbd>Start here</kbd> — written for a reader with no security background at all.

```mermaid
flowchart LR
    A["Library"]
    B["Trunk: the opening chapters"]
    C["Chapter 00: About This Library"]
    A --> B
    B --> C
```

This chapter is the front door behind the front door. It explains, in
ordinary language, what Muse-Red is, why it was built, how its two
halves fit together, and how you — a human reader, with or without
any security background — can use it well. Every technical word is
explained at first use, and nothing important is left out to make the
explanation easier. Simple words, complete ideas: that is the
promise of this whole side of the repository.

**Before you start:** Nothing. This is the first chapter of the
Library. You need not have read anything else, installed anything, or
worked in security. If you have, you will still find the full picture
here — there is only one truth in this library, told at a pace a
beginner can follow, never a thinner version for experts.

**Where this leads:** The natural next step is
[How Security Work Is Framed](03-foundations-how-security-work-is-framed.md),
on the permission, evidence, and honesty rules that govern everything
else here. For the complete map of the collection, see the
[master router](../SKILL.md); for ordered study routes, the
[Learning Path](../LEARNING-PATH.md); for the project's own summary,
the [repository README](../README.md).

> [!NOTE]
> **At a glance:** Muse-Red is a library of 155 security skills in 36 categories, written first for AI agents.
> Its second half, this Library, teaches the same field to humans from zero, in English and Indonesian.
> Everything stands inside one frame: permission before action, evidence always, and numbers that are measured, not claimed.

## Start with the everyday picture

> **The big idea:** Security work is finding flaws before the wrong person does, proving they are real, explaining them clearly, and helping get them fixed.

Almost everything in modern life runs on computer systems: bank
accounts, hospital records, delivery apps, the computers inside a
car. A system, in this book, means any connected piece of software
or hardware that stores information or does work for people — a
website, an app, a company network, a phone, a factory controller.

Those systems can have weaknesses: mistakes in how a system was
built or set up that let someone do something they were never
supposed to be able to do — read another person's messages, change
a price, open a locked door. The formal word for a weakness like
that is a <mark>vulnerability</mark>, and it always means exactly that: a
flaw that could be used by the wrong person, in the wrong way.

> Security work is the work of finding those flaws before the wrong
> person does, proving they are real, explaining them clearly, and
> helping get them fixed. That is the whole subject of this library;
> everything else is detail underneath that one sentence.

Two facts make this work unusual, and they shape everything Muse-Red
does:

1. **The techniques are double-edged.** The method an honest tester
   uses to check whether a door can be forced is the same method a
   criminal would use to force it. The knowledge itself does not say
   which hands it is in. Permission does. Chapter 03 is devoted to
   that distinction, because it is the foundation of the field.
2. **The work only matters if it is written down well.** A flaw found
   but explained badly does not get fixed. A flaw explained clearly,
   with proof, gets a budget, an engineer, and a repair. In this
   field the report is not paperwork after the work — it is the
   work, in the form other people can act on.

> [!TIP]
> Hold those two facts and you already understand Muse-Red's shape:
> real techniques, taught completely, inside a frame of permission and
> honest reporting that is never optional.

## What Muse-Red is, in one place

> **The big idea:** Muse-Red is a library of security knowledge: the full working detail of how the job is done, written down — not slogans.

Muse-Red is a library of security knowledge — a large, organised
collection of written <mark>methodology</mark>. Methodology means the working
knowledge of how a job is actually done: what to check, in what
order, with which tools, what the results mean, and how to write it
up. Not slogans, but the full working detail, written down.

The library lives in a <mark>repository</mark>: the project's home folder, kept
under <mark>version control</mark> — a system that records every change ever made
to every file, so the work's history can be inspected. The canonical
repository, the original from which every copy descends, is
github.com/adiprmx/Muse-Red. It was created by adip (GitHub name:
adiprmx) on 2026-12-08, and released publicly the same day as version
1.0.0. Authorship and priority are recorded in NOTICE.md.

At the time of writing, the measured size of the skills collection —
and in this project, sizes are measurements, not claims — is:

- **155 skills.** A <mark>skill</mark> is one self-contained written file that
  teaches one topic completely, from permission checks to self-review.
- **36 categories**, from web applications and wireless networks to
  specialist ground such as vehicle security, factory systems, and
  the security of artificial intelligence itself.
- **197,091 lines of methodology** across the skills collection.
- **Version 1.0.8** is the release those numbers describe. The wave
  that adds this human-facing Library is version 1.0.9.

Two more measurements explain the library's character. The median
skill — the middle one, if you lined all 155 up by length — runs to
900 lines, and not one file falls below the depth floor of 350
substantive lines. Those numbers exist because of a rule set at the
start and never relaxed: no skill ships thin, no topic ships missing,
and no number is published unless it was actually measured. Length
follows the subject, and padding is treated as a defect.

```diff
- Sizes in this project are claims to be believed
+ Sizes are measurements, not claims — every number published was actually measured
```

## Why this library exists

> **The big idea:** Give an agent shallow material and it works shallowly; this library was built at the depth of the working notes of a human expert.

**The first problem: most written security knowledge for AI
assistants was shallow.** An AI agent, in this book, means a software
assistant — such as Muse, Meta's personal AI agent, for whom this
library is primarily written — that can read instructions and carry
out work with tools. Give such an agent a five-line checklist about a
deep topic and it will behave exactly as shallowly as the checklist:
it will run the obvious checks, miss the variants real attackers
actually use, and report with a confidence its material never earned.
Muse-Red was built under the opposite doctrine: write each skill at
the depth a human expert's working notes would have, so the agent
using it works like someone who has done the job before — because, on
paper, it now has.

**The second problem: coverage had holes exactly where real harm
lives.** Existing collections tended to cover the famous topics —
websites, passwords, company networks — and stop. Real systems do
not stop there: cars talk to servers, factory machines run networks
of their own, and watches, door locks, and games all run software
that can have vulnerabilities. Muse-Red's 36 categories exist so the
map keeps going where narrower maps end: if people depend on a kind
of system, the library aims to cover how it is tested and defended.

**The third problem: humans were locked out of the material.** A
skill file written for an AI agent is a wonderful workbench document
and a forbidding textbook: it assumes the reader already knows the
vocabulary, the tools, and the reasons. A curious human — a student,
a developer, a manager who signs security budgets — opens one and
hits a wall of unexplained terms within a page. That lockout is what
the Library you are reading now exists to remove. The knowledge was
already here. It needed a teacher standing next to it — which is why
this chapter, and this whole tree of chapters, exists.

## The two halves of one library

> **The big idea:** The skills are the workbench and the Library is the teacher — neither half is a summary of the other.

The repository has two halves, built for two different readers, and
they only make sense together. Neither is a summary of the other.

**The first half is `Arsenal/` — the workbench.** This is the original
library: 155 skill files, each a complete operator reference for one
topic, stored in `Arsenal/` under its category. A skill file is named
`SKILL.md` — <mark>Markdown</mark>, the plain-text formatting system this whole
repository is written in. Each skill follows the same strict build:

1. **An <mark>authorization gate</mark> first.** Before any active step, the file
   requires the operator to record the target (the exact system to be
   tested), the <mark>scope</mark> (what is and is not included), and the
   authorization (whose permission, given how). No recorded
   permission, no active action. This gate is not decoration.
2. **A numbered workflow.** The job, step by step, in the order a
   competent operator would actually do it.
3. **Technique tables.** The variants of each technique — the
   different ways the same weakness shows up — in tables instead of
   prose walls, so nothing is skipped.
4. **Adversary grounding.** Who uses this technique in the real
   world, and how, drawn from public threat reporting — in
   particular the MITRE ATT&CK knowledge base, a public catalogue,
   maintained by the non-profit MITRE corporation, of how real
   attackers have actually behaved in recorded incidents.
5. **Evidence and reporting guidance.** How to prove what was found
   and write it so it can be fixed and re-checked.
6. **A closing self-check**, including the line this library cares
   about most: every named technique in the file is real and
   sourceable, and nothing was invented for length.

Skills are written for AI agents first — primarily for Muse — in a
standard, portable format: a short header, called <mark>frontmatter</mark>, gives
the skill's name and a precise description of when to use it, which
is how an agent decides to open it. Nothing in the format is private
to one company, so other agents can use the same files, and a human
expert can read them too. But "can read" is not the same as "can
learn from comfortably," which brings us to the second half.

**The second half is `Library/` — the teacher.** This tree of
chapters explains the same field, to humans, from the ground up: it
teaches the vocabulary before using it, explains why each practice
exists before describing how it is done, and assumes curiosity, not
prior training. Where a skill file says "do these steps, in this
order," a Library chapter says "here is the problem, here is why
people solved it this way, and here is what the solution looks like
when you meet it in the wild."

**How the two halves interlock.** Neither half replaces the other:

- The Library gives you understanding: what a topic is, why it
  matters, what good work looks like, what the specialist words mean.
- The skills give you — or the agent working for you — the complete
  operational detail: every variant, every edge case, at full depth.
- The Library points down to the skills constantly: when a chapter
  has taught you a concept, it names the `SKILL.md` file holding the
  full operator reference, so depth is always one step away.
- The skills assume the framing the Library teaches: permission
  first, evidence always, honest reporting at the end. They are the
  same values, written for a different reader.

> [!NOTE]
> Think of a hospital: the skills are the surgical manuals, written
> for trained hands; the Library is the medical school next door. A
> health system needs both buildings. So does this repository.

```mermaid
flowchart TD
    A["A reader question"]
    B["Library chapter: understanding first"]
    C["Skill file: complete operator detail"]
    D["Authorized work, inside the gate"]
    E["Evidence, finding, and report"]
    A --> B
    B --> C
    C --> D
    D --> E
```

| | `Arsenal/` — the workbench | `Library/` — the teacher |
|---|---|---|
| Written for | AI agents first, primarily Muse | Human readers, from zero |
| Its voice | "Do these steps, in this order" | "Here is the problem, and why people solved it this way" |
| What it gives you | The complete operational detail: every variant, every edge case | Understanding: what a topic is, why it matters, what good work looks like |

## A teacher for everyone: the two-audience design

> **The big idea:** Simpler words, always; simpler ideas, never — the teaching layer is added on top of complete substance, never traded against it.

The Library was designed for two audiences at once — and neither may
be served by short-changing the other.

**Audience one: the general public, starting from zero.** A layperson
must be able to open the earliest chapters and be taught, patiently,
in everyday language. Every technical term is explained in ordinary
words at its first use. Analogies from daily life are used where they
genuinely clarify — a scope document compared to the agreed
boundaries of a house renovation — and dropped where they would
distort. Nothing is assumed: not what a network is, not what a
password does, not why anyone would attack a system at all.

**Audience two: the already-knowledgeable.** A working professional
who opens the same chapter must find the complete substance: the real
distinctions, edge cases, and disagreements inside the field, stated
accurately. Serving the beginner by quietly removing the hard parts
would betray both audiences — the beginner would learn a fiction,
and the expert would learn nothing.

> [!IMPORTANT]
> The reconciliation is **<mark>altitude</mark>**. Early chapters — the trunk of the
> tree, explained next — fly low and slow: full teaching, term by term.
> As chapters climb into specialised ground, the assumed knowledge
> climbs with them, honestly signalled by the level marker near the top
> of every chapter, so you know what a chapter expects before you
> invest in it. Where gentle teaching and complete substance will not
> fit in one smooth flow, the chapter layers itself: teaching layer
> first, then a clearly marked deeper section. The teaching layer is
> always an addition on top of complete substance — never a trade
> against depth, accuracy, or completeness. Nothing may be sacrificed
> to make the work easier. Simpler words, always. Simpler ideas, never.

**The bilingual rule.** Every Library chapter ships as a pair: this
English chapter, and its Indonesian twin beside it — the same
chapter, fully rendered in Bahasa Indonesia, with the same structure,
depth, and completeness. The twin's filename adds `.id` before `.md`,
so this chapter's twin is `00-about-this-library.id.md`. Neither
language is the "real" one and the other a courtesy copy. Code and
commands, where a chapter has any, are identical in both, character
for character; only the prose is rendered. Cross-links inside an
Indonesian chapter point to the Indonesian twins, so a reader can
walk the whole tree in one language. Knowledge only some people can
read is a locked door; this project's instinct is to unlock doors.

## The tree: how this Library is organised

> **The big idea:** The tree grows outward from the trunk, in order, and every part of it must be complete at its own level.

The Library is organised as a tree, and the metaphor is load-bearing
— it is how the owner directs the Library's growth, not decoration.

- **The <mark>trunk</mark>** is where you are now: the opening chapters, carrying
  the ideas everything else stands on — what this library is, what
  security work is, how it is framed by permission and evidence.
  Trunk chapters assume nothing and teach from zero.
- **Branches** are the great subject areas: broad fields a reader can
  spend a career inside, such as how attacks on websites work, or how
  defenders watch over a network. A branch chapter maps its field:
  its shape, its vocabulary, and why it is organised as it is.
- **Twigs** are the narrower topics inside a branch: one class of
  weakness, one family of technique, one kind of defence, taught
  completely at its own scale.
- **Leaves** are the finest level: single, specific subjects at full
  professional depth — the Library's counterpart to one skill's
  worth of ground, written for a human reader.

Three rules govern the tree's growth:

1. **The growth rule.** The tree grows outward from the trunk, in
   order. Foundations are written before the specialisms that stand
   on them, so a reader walking in order is never asked to
   understand a twig before they have been given its branch.
2. **The completeness law.** Every part of the tree must be complete
   at its own level: a branch may not gesture at its field and move
   on; a leaf may not summarise where the subject needs detail. This
   is the skills doctrine — no topic ships thin, no topic ships
   missing — applied to teaching.
3. **Free expansion.** The tree is not a fixed table of contents that
   fills up and stops. New branches, twigs, and leaves may be added
   wherever the field itself grows, without renumbering or uprooting
   what already grew — as with real trees, the trunk does not move
   when a new leaf opens.

> [!NOTE]
> Your position is named at the top of every chapter — this one begins
> "Library (trunk)" — so you always know how deep into the tree you are.

```mermaid
flowchart LR
    A["Tree index: tree.json"]
    B["Router: the root SKILL.md"]
    C["Validator: the inspector"]
    D["CI: the inspector on duty"]
    E["Arsenal + Library, one map"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## The machinery underneath: tree index, router, validator, CI

> **The big idea:** The published numbers stay honest because drift fails a machine check, not because everyone promises to be careful.

A library of 155 files only stays trustworthy if machines check the
boring promises automatically. Four pieces of machinery do that here.

**The <mark>tree index</mark> (`tree.json`) is the master list.** It is a
single file, written in JSON — a plain-text format for structured
lists that computers read easily — recording both wings: every
Arsenal category and skill (its short name, called a <mark>slug</mark>, its
title, its focus in one line, and its status) and every Library
pair (its two paths, title, and level). If a skill is not in the
tree index, it is not part of the library. The tree index is the
single source of truth the other machinery reads.

**The root `SKILL.md` is the <mark>router</mark>.** It maps the whole library in
one file: every category, every skill, a one-line description of
each. Routing means directing a question to the right specialist: an
agent — or a human — reads the router, matches the task to one
category, opens exactly the one specialist skill needed, and works
from it. Nobody loads 155 files to answer one question. The router
also carries the library-wide authorization gate and hat-spectrum
framing, so the rules are met before any specialism is reached.

**The <mark>validator</mark> (`tools/validate-skills.py`) is the inspector.** It
checks every written skill against the library standard,
automatically: frontmatter present, its name matching its folder;
the description long and precise enough to route by; the
authorization gate present; the required sections — when to use,
workflow, tooling, evidence, self-check — all there; the 350-line
depth floor met; the file self-contained, with no instruction to
read another local file first; and the text in English, as the
standard requires. You can run it yourself:

```bash
python3 tools/validate-skills.py
```

When every skill passes, it says so; when one fails, it names the
file and the reason.

> [!IMPORTANT]
> **<mark>CI</mark> is the inspector on duty, permanently.** CI stands for
> continuous integration: a service that re-runs checks automatically
> every time the repository changes. Here it lives in
> `.github/workflows/validate.yml` and runs on every push (every
> upload of changes) and every proposed change. It runs the validator,
> plus one check with real teeth: it regenerates the tree index
> (`tree.json`, refreshed from the files on disk by
> `tools/regen-index.py`) and fails if the result differs from the
> committed file. In plain words, if someone adds a skill but forgets
> the index, or edits the index to claim something the files do not
> support, the build turns red until the drift is fixed. The published
> numbers stay honest because drift fails a machine check, not because
> everyone promises to be careful. TESTING.md records what the checks
> found — including, honourably, what is *not* claimed: no recorded
> live-agent sessions are published, and the file says so rather than
> dressing up samples as evidence. State what was measured, state what
> was not: that habit is the house style, and these chapters follow it.

## How a human uses this repository

> **The big idea:** Read the Library to understand, then follow the signposts down to the skill that holds the complete operator reference.

You do not need any of the machinery above to use Muse-Red as a
reader. The working pattern is deliberately simple:

1. **Read the Library to understand.** Start at the trunk and follow
   the branches toward whatever you need. Read in your language:
   every chapter exists in English and in Indonesian, in full.
2. **Follow the signposts down to a skill.** When a chapter has
   taught you a topic and you want the complete operator reference —
   every variant, every edge case — the chapter names the skill file
   that holds it. Open that `SKILL.md` and you are at the workbench,
   with the teaching still in your head.
3. **Use the router and the Learning Path as maps.** The root
   `SKILL.md` is the complete index when you know what you are
   looking for; LEARNING-PATH.md is the guided route when you do
   not, ordering the categories into start-here, next, and advanced
   routes with an honest difficulty level for every skill.

> [!TIP]
> If you work with an AI agent, the pattern inverts. You state an
> authorized target and scope in plain words — "test the login page of
> the staging copy of our own shop, nothing outside it" — and the
> agent reads the router, opens the matching skills, follows their
> authorization gate before touching anything, works the workflow, and
> reports back in the evidence-to-finding-to-path form Chapter 03
> explains. Your job in that loop is the human one: own the
> permission, read the report, decide what gets fixed.

To keep your own copy, the project's quickstart is one command:

```bash
git clone https://github.com/adiprmx/Muse-Red ~/workspace/custom-skills/muse-red
```

Everything in it is plain text; no special software is needed.

## The hat spectrum: black surface, white hands, gray honesty

> **The big idea:** Technique knowledge is neutral; authorization is not — that one line never moves, in any colour.

Security culture sorts people by hat colour — a borrowing from old
films, where the villain wore black and the hero wore white. Each
colour names a different relationship between knowledge and
permission.

**<mark>Black hat</mark>** names attackers who act without permission, for their
own gain or someone else's harm. Muse-Red teaches the black-hat
*technique surface*: how real adversaries actually operate, grounded
in recorded behaviour — the MITRE ATT&CK knowledge base and public
vendor reporting on real incidents. It teaches that surface for one
reason: you cannot faithfully imitate an adversary you do not
understand, nor defend honestly against attacks seen only in
sanitised form.

**<mark>White hat</mark>** names the people who use the same knowledge with
permission, to defend: testers hired to attack a system so its owners
can fix it first, defenders who study attacks to detect them, and
researchers who report flaws so they get repaired. Everything here
is written for white-hat purposes — authorized testing, adversary
emulation (rehearsing a realistic attack, with permission, so the
defence can be measured), and defence itself.

> [!CAUTION]
> **The gate:** The binding statement
> is SECURITY.md: the library is for systems you own, systems you have
> explicit written permission to test, bug-bounty programmes within
> their published scope (programmes where a company invites the public
> to find flaws in named systems and pays rewards for valid reports),
> research in controlled environments, and practice competitions. Use
> against any other target is misuse, without qualification.

**<mark>Gray hat</mark>** names the honest middle territory, and this library
refuses to pretend it does not exist. Independent researchers do find
real flaws in systems nobody hired them to test; published scope —
the written list of what a programme allows — sometimes has genuine
edge cases; and a researcher can land outside scope by accident,
through a redirect or a mislabelled asset. Gray-hat territory is
where <mark>responsible disclosure</mark> lives: reporting a flaw privately to
its owner, giving them a fair chance to fix it, and publishing only
under an agreed timeline or policy. Muse-Red treats this territory
as methodology, with concrete procedure and clear legal and ethical
boundaries — disclosure timelines, <mark>safe harbor</mark> (a programme's
written promise not to pursue good-faith, in-scope, rule-following
research legally), conservative reading of ambiguous scope, and
exactly what to do after realising you have strayed outside it.
Chapter 03 teaches all of that in full. The one line that never
moves, in any colour: technique knowledge is neutral, authorization
is not.

## The rules that never bend

> **The big idea:** Permission before action, nothing invented, depth measured rather than asserted, and honesty about limits.

Four commitments run through every file in this repository. A reader
who trusts nothing else here can check these against any file.

- **<mark>Permission</mark> before action.** Every skill opens with its
  authorization gate; every Library chapter teaches inside the same
  frame. Nothing here treats permission as paperwork for later.
- **Nothing invented.** Every named technique must be real and
  sourceable to a public, checkable reference. Invented techniques,
  statistics, and case histories are defects that get material
  rejected — in the skills by the CONTRIBUTING.md standard, in these
  chapters by the same doctrine.
- **Depth is measured, not asserted.** The depth floor, validator,
  index-drift check, and published census exist so "comprehensive"
  is a fact a sceptic can re-run, not a word a brochure asks you to
  believe.
- **Honesty about limits.** What a test did not cover, what a chapter
  does not claim, what the project has not verified — stated in the
  open, where a reader will meet them. Expect that habit everywhere.

```diff
- Permission is paperwork you sort out after the testing
+ Permission before action: no recorded permission, no active action
```

## The license, in plain words

> **The big idea:** Anyone may use this library and earn a living with it — but you must credit it, you may not take its name, and derivatives stay under the same license.

Muse-Red is published under its own license, the **Muse-Red License
(MRL) v1.0**, kept in the repository's LICENSE file. This section is
a plain-language guide to it, not a substitute for reading it — but
the license itself is short and readable, and its terms are these:

- **You may use it, broadly.** Anyone may use, copy, modify, learn
  from, and redistribute the library — including as part of paid
  services and professional engagements. Earning a living with it is
  allowed.
- **You must credit it.** Redistributions and derivatives must keep
  the copyright and license notices intact, and credit "Muse-Red"
  with a link to the original repository, visibly, in the material
  itself — not buried in private records.
- **You may not take the name.** "Muse-Red," and any confusingly
  similar name, is not licensed to anyone. A modified version must
  be published under a different name; nobody may present one as
  Muse-Red itself.
- **Derivatives stay under the same license.** A redistributed
  collection, or a derivative pack based substantially on this
  library, must be released under MRL v1.0, so the grant, credit,
  name protection, and authorized-use conditions travel with it.
- **Authorized use is a license condition, not just a request.** The
  methodology may only be applied to systems the operator owns or is
  explicitly authorized to test. Anywhere else is outside the grant.
- **No warranty.** The library is provided as-is, without warranty
  of any kind, and the copyright holder is not liable for claims or
  damages arising from its use.
- **Breaking the credit or name rules ends the grant.** Breach of
  the attribution or name-protection clause terminates the license
  for that party automatically, and redistribution must stop.

## Who made this, and where the original lives

> **The big idea:** Muse-Red is an original library by adip, created on 2026-12-08, and the canonical original lives at github.com/adiprmx/Muse-Red.

Muse-Red is an original library by **adip** (GitHub: **adiprmx**),
created on **2026-12-08**. The canonical repository — the original,
against which every copy is a copy — is
**github.com/adiprmx/Muse-Red**. NOTICE.md records the authorship
and priority claim: the repository's creation record and complete,
continuous change history are the evidence of when the work was made
and by whom. Anything found elsewhere is a derivative, governed by
the license terms above.

Two clarifications the project itself makes. First, Muse-Red is an
independent project: not affiliated with, endorsed by, or sponsored
by Meta or Anthropic; those names appear only to describe the
platforms these skills are written for. Second, the library's
primary audience, in the project's own stated order, is Muse
itself; then other AI agents; then human readers, for whom the
Learning Path — and now this Library — were built. This Library wave
does not demote the first two audiences. It completes the third.

## What this library is not

> **The big idea:** Owning this library authorises nothing — permission comes only from a system owner, a contract, or a published programme scope.

- **It is not permission.** Owning this library authorises nothing.
  Permission comes only from a system's owner, a contract, or a
  published programme scope — never from a book, including this one.
- **It is not a substitute for judgement or for counsel.** Decisions
  about a specific engagement, and legal questions about a specific
  jurisdiction, belong to qualified people looking at the specific
  facts. Laws differ between countries and sometimes within them.
- **It is not a promise about any real system.** No chapter certifies
  that any product, company, or network is safe or unsafe. The
  library teaches how to find out, with permission, and how to say
  what you found, honestly.
- **It is not finished, by design.** Under free expansion, the tree
  keeps growing as the field grows; a missing chapter is a place
  marked for growth, not a gap being hidden from you.

```diff
- It is not permission. Owning this library authorises nothing.
+ Permission comes only from a system's owner, a contract, or a published programme scope — never from a book, including this one.
```

## Deeper: why the honesty machinery matters more than the size

> **The big idea:** Size is the easiest property of a library to fake, so this project built machines whose only job is to make its own claims checkable.

It would be easy to read the census — 155 skills, 36 categories,
197,091 lines — as the point of the project. It is not. Size is the
easiest property of a library to fake and the least useful to trust,
which is why this project built machines whose only job is to make
its own claims checkable. The same standard applies to this teaching
layer: these chapters are not marketing for the skills, every number
here is the measured census or a fact from the repository's own
governing files, and unverified things were flagged, not smoothed
over. If the Library and the repository ever disagree, believe the
governing files — SECURITY.md on use, LICENSE on rights, the
tree index on membership — and treat the disagreement as a defect
worth reporting. A library that teaches evidence discipline expects
to be held to it, and this one asks to be.

## Sources & further reading

> **The big idea:** MITRE ATT&CK is the public knowledge base of adversary behaviour that this library grounds its technique surface in.

- adip (adiprmx), *Muse-Red repository* — the canonical original,
  including README.md, SECURITY.md, SKILL.md (master router),
  tree.json, LICENSE, NOTICE.md, CONTRIBUTING.md, TESTING.md,
  and LEARNING-PATH.md: https://github.com/adiprmx/Muse-Red
- MITRE, *MITRE ATT&CK®* — the public knowledge base of adversary
  behaviour this library grounds its technique surface in:
  https://attack.mitre.org/
- OWASP Foundation, *OWASP Web Security Testing Guide* — a public
  reference for how web security testing is framed and reported:
  https://owasp.org/www-project-web-security-testing-guide/
- The Agent Skills format — the open, portable skill-file format the
  `Arsenal/` half is written in: https://agentskills.io/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
