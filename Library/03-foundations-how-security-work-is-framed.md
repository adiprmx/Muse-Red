# How Security Work Is Framed
*You are here: Library (trunk) — back to the [Library front door](README.md)*
**Level:** <kbd>Start here</kbd> — written for a reader with no security background at all.

```mermaid
flowchart LR
    A["Library"]
    B["Foundations (trunk)"]
    C["Chapter 03: How Security Work Is Framed"]
    D["SECURITY.md: the binding authorized-use policy"]
    E["Security reporting skill: the operator reference"]
    A --> B
    B --> C
    C --> D
    C --> E
```

Every other chapter in this Library teaches some part of security
work: how a kind of system is tested, how an attack works, how a
defence is built. This chapter teaches none of that. It teaches the
frame the work hangs inside — permission, boundaries, evidence, and
honest reporting — because in this field the frame is not decoration
around the work. It is what makes the work legitimate, useful, and
safe to do at all. A brilliant test performed without permission is
not security work; it is an incident someone else has to clean up.
This chapter explains the frame slowly, from the ground up.

**Before you start:** Chapters 01 and 02 are helpful but not
required. They introduce what security work is and the everyday
picture behind it; this chapter stands on its own, explains every
term it uses, and can be read first without anything being lost. If
you have read Chapter 00, you already know this library's stance in
short form. This chapter is that stance, taught in full.

**Where this leads:** Back to [About This Library](00-about-this-library.md)
for the map of the whole repository. The full operator reference for
this chapter's subject is the
[security reporting skill](../Arsenal/utility/security-reporting/SKILL.md);
the binding authorized-use statement is [SECURITY.md](../SECURITY.md).
Later chapters assume this frame everywhere: when a technique
chapter says "with permission," it means what this chapter defines.

> [!NOTE]
> **At a glance:** This chapter teaches no technique; it teaches the frame the work hangs inside:
> — <mark>authorization</mark>: real permission, from someone entitled to give it, recorded before work begins;
> — <mark>scope</mark> and rules of engagement: the written boundary of the work and the agreement about how it is done;
> — <mark>evidence discipline</mark> and reporting: work recorded so it can be checked, and findings handed over honestly.
> Without that frame, even a brilliant test is not security work; it is an incident someone else has to clean up.

## Start where everyone starts: someone owns the system

> **The big idea:** What separates the locksmith from the burglar is not skill, tools, or technique — it is one fact: the homeowner asked.

Forget computers for a moment. Imagine a locksmith, who knows how
locks work and owns tools that can open many of them. None of that
knowledge is suspicious. What separates the locksmith from the
burglar is not skill, tools, or technique — from outside, their
hands do many of the same things. It is one fact: the homeowner
asked the locksmith to come.

Security work works exactly the same way, and this chapter exists
because that one fact has more structure than it first appears.
"The homeowner asked" turns into questions: asked whom, exactly?
To do what, exactly — the front door, or also the windows and the
safe? For how long, and what happens to the spare key cut along the
way? Professional security work is what happens when those questions
are answered in writing, before anyone touches a lock, and honoured
afterwards — including when honouring them is inconvenient.

Five ordinary ideas carry the whole frame:

1. **<mark>Authorization</mark>** — real permission, from someone entitled to give
   it, recorded before work begins.
2. **<mark>Scope</mark>** — the written boundary of what that permission covers,
   and what it does not.
3. **<mark>Rules of engagement</mark>** — the working agreement about how the
   testing will be done, so permission survives contact with reality.
4. **<mark>Evidence discipline</mark>** — the habit of recording work so that
   someone else can check it, trust it, and act on it.
5. **<mark>Reporting and disclosure</mark>** — how findings are handed over, to
   the client who commissioned them or to the owner who never asked
   but needs to know.

> Underneath all five sits a distinction this chapter returns to
> often: the difference between testing, emulation, research, and
> crime is not the technique. It is the permission, the intent, and
> the handling.

## Authorization: permission that can be pointed to

> **The big idea:** Authorization means permission to perform specified actions on specified systems, given by someone with the right to give it, in a form that can be shown later.

<mark>Authorization</mark> means permission to perform specified actions on
specified systems, given by someone with the right to give it, in a
form that can be shown to a third party later. Each part of that
sentence does real work, so take it piece by piece.

**Given by someone entitled to give it.** Only the owner of a system,
or someone the owner has formally empowered — an officer of the
company that owns it, a programme team running an official testing
invitation — can authorize testing of it. A helpful employee cannot
authorize tests on their employer's whole network because they work
there. A user of a website cannot authorize you to test the website;
they own their account, not the platform. A client cannot authorize
testing of a supplier's systems it merely connects to. When the
person offering permission does not clearly own the target, the
permission is not real yet, whatever their intentions. Checking
entitlement is part of the tester's job, not an insult to the offer.

**Specified, not general.** Real authorization names the target:
which systems, applications, network ranges, and environments. An
environment, here, means a separate copy of a system kept for a
separate purpose — <mark>production</mark> is the live one real users depend on;
<mark>staging</mark> is a rehearsal copy built for testing. Permission for the
rehearsal copy says nothing about the live one, and the difference
matters: a mistake on the live system is a real outage for real
people. Authorization also names the giver, their role, the
instrument carrying the permission — a signed contract, a signed
rules-of-engagement document, a published programme policy — and its
dates, including expiry. Permission with no end date, no named
giver, and no named target is not a shield; it is a rumour.

```diff
- Permission with no end date, no named giver, and no named target is a shield
+ Permission with no end date, no named giver, and no named target is not a shield; it is a rumour
```

**Recorded before work begins.** In this library, every skill opens
with the same gate: record the target, the scope, and the
authorization in the working notes before any active step. Active
means anything that touches the target system — probing it, logging
into it, sending it crafted requests. Reading public documentation
about a system is not active; testing it is. If the record cannot be
made, the work does not start. This is not bureaucracy. Months later,
when someone asks "who said you could do that, and when?" — and in
serious work, someone eventually asks — the record is the answer.

The project's own policy, SECURITY.md, names the situations this
library treats as authorized, and they are worth listing in plain
words because they cover nearly all legitimate work:

- Systems you own yourself.
- Systems you have explicit written permission to test.
- Bug-bounty programmes, within their published scope. A <mark>bug bounty</mark>
  is a standing public invitation: an organisation names the systems
  the public may test, the kinds of flaws it wants reported, and the
  rewards it pays for valid reports. The published policy *is* the
  permission, and it extends exactly as far as its text says — no
  further.
- Security research in controlled environments: systems set up for
  the purpose, isolated from other people's data and services, where
  an experiment's <mark>blast radius</mark> — the damage it could do if it went
  wrong — stops at your own walls.
- Practice competitions, usually called <mark>CTFs</mark> (Capture the Flag):
  events where systems are built to be attacked, inside the event's
  own rules.

> [!WARNING]
> Notice what is absent from that list: curiosity about a stranger's
> system, however interesting; a flaw you can already see from outside,
> however obvious; a good intention to warn the owner afterwards.
> None of those is permission. The next sections explain what to do
> instead — because the field has an honest answer for the researcher
> who finds a flaw nobody hired them to find, and it is called
> responsible disclosure. But the answer is never "test first, frame
> later."

```diff
- Curiosity, an obvious flaw, and a good intention to warn the owner are permission
+ None of those is permission — the honest answer is responsible disclosure
```

> [!WARNING]
> **Retesting needs permission too.** Checking the owner's fixes is
> testing again, and needs authorization covering its own window and
> targets — usually the original terms, confirmed, or a fresh, smaller
> permission. A tester who wanders back in six months later "just to
> see if they fixed it," on an expired authorization, is
> indistinguishable from an intruder to everyone watching the logs —
> because, to the logs, that is what they are.

## Scope: the written boundary of the work

> **The big idea:** If authorization is the yes, scope is the shape of the yes — and the dangerous mistakes happen at its edges, not its centre.

If authorization is the *yes*, scope is the shape of the yes. <mark>Scope</mark>
is the written definition of what is included in the permission and
— just as important — what is explicitly excluded. A scope document
that only lists inclusions is half-written, because the dangerous
mistakes in this field almost never happen at the centre of the
permitted area. They happen at its edges.

A complete scope settles, in writing:

- **In-scope assets.** The exact domains (website addresses), network
  ranges, applications, code repositories (stored collections of a
  program's source code), accounts, and environments covered. "The
  marketing website" is not an asset; the named address, and whether
  its sub-addresses are included, is.
- **Out-of-scope assets.** Systems that must not be touched even
  though they are nearby, related, or reachable: the payment
  processor the shop hands customers to, the parent company's other
  brands, the personal accounts of staff.
- **Prohibited techniques.** Methods forbidden even on in-scope
  systems. Common examples: <mark>denial-of-service</mark> testing — deliberately
  overwhelming a system to see if it falls over — which most owners
  forbid because a successful test is indistinguishable from a
  successful attack on their customers; and <mark>social engineering</mark> of
  staff, meaning tricking people rather than machines, which many
  engagements exclude or fence with extra rules.
- **The testing window.** When testing may happen: dates, hours, and
  timezone, so the owner's watchers can tell tester from attacker,
  and risky checks avoid the business's busiest hours.
- **Source addresses and provided accounts.** Where the tester's
  traffic will come from, and which test accounts — at which
  privilege levels, from ordinary user up to administrator — the
  owner has issued for the work.
- **Data-handling limits.** What the tester may do if the work
  reaches real people's data: how much may be viewed to prove a
  point (the minimum, ideally records of accounts the tester
  controls), what may never be copied out, and how anything captured
  must be stored and later destroyed.

Three interpretation rules govern scope when its text meets the real
world, and this library teaches them exactly as its reporting skill
practises them.

> [!IMPORTANT]
> **The written scope controls.** A friendly phone call in which a
> client contact says "oh, go ahead and check the other site too" does
> not extend scope. Expansions are real when they are written down —
> an amended document, a message in the engagement record — and the
> report notes them. This protects everyone: the tester from acting on
> a misunderstanding, the contact from having authorised something
> beyond their own authority by accident, and the owner from a dispute
> nobody can settle.

> [!WARNING]
> **Ambiguity resolves narrowly.** If an asset might belong to a third
> party, or might be out of scope, it is treated as out of scope until
> clarified in writing. The direction of the default is the whole
> point: when unsure, the professional does less, asks, and waits —
> never more, on the theory that forgiveness is easier than permission.
> In this field, it usually is not.

> [!CAUTION]
> **Some things that look like permission are not.** A `security.txt`
> file — a standardised small file a website may publish, defined by
> RFC 9116, giving a contact address for security reports — is a
> mailbox, not a licence. Its own standard says so: it tells you where
> to send a report, and grants no right to go looking for something to
> report. Likewise, a vulnerability disclosure programme (a published
> invitation to report flaws, often shortened to <mark>VDP</mark>) is not
> automatically a bug bounty: many offer recognition only, no payment,
> and no promise beyond what their text states. And safe harbor —
> explained fully later in this chapter — protects only research that
> stays inside the programme's own rules. Reading a policy's actual
> text, rather than its reputation, is a scope skill in itself.

```diff
- A security.txt file is a licence to go looking for something to report
+ A security.txt file is a mailbox, not a licence — it grants no right to test
```

## Rules of engagement: the working agreement

> **The big idea:** Scope says where the work may happen; the rules of engagement say how, so permission survives contact with reality.

Scope says *where* the work may happen. The <mark>rules of engagement</mark> —
often shortened to RoE — say *how* it will happen, day to day, so
that two organisations (or an organisation and an independent
tester) can cooperate under pressure without improvising their
ethics mid-incident. Think of scope as the boundary fence and the
RoE as the site rules posted on the gate: who to call, what never
happens, and what to do when something goes wrong.

A serious RoE settles, before work begins:

- **Contacts and escalation.** Who the tester calls with a question,
  who they call at 2 a.m. if they appear to have broken something,
  and who on the owner's side knows the test is happening at all. In
  some engagements the owner's front-line defenders are deliberately
  *not* told — measuring whether the defence notices is part of the
  exercise — but a small number of named people always know, and can
  call the test off. An exercise nobody can stop is a hazard.
- **<mark>Stop conditions</mark>.** The events that end testing immediately: real
  people's data appearing where test data was expected, a production
  service degrading, signs that a *real* attacker is active in the
  same systems at the same time. On a stop condition, the tester
  stops, preserves their notes, and escalates; testing through a
  live incident contaminates two investigations at once.
- **Proof limits.** How far a flaw may be pushed to prove it real.
  The standard is <mark>minimum sufficient proof</mark>: demonstrate the door
  opens; do not walk the building. Read the one record that proves
  the access flaw, ideally your own test record; do not download the
  customer list to show you could have. Every extra record touched
  is real exposure for a real person, spent on a point already made.
- **Handling of captured material.** Where evidence is stored, who
  may see it, how credentials (passwords and keys) accidentally
  encountered are treated — never used beyond the agreed proof,
  never kept as souvenirs — and when everything is destroyed.
- **Communication during the work.** Discoveries are shared as they
  arise — immediately for the most serious flaws, so the owner is
  never ambushed by their own report — and in agreed channels, so
  sensitive detail never travels by casual message.

Why so much agreement for what outsiders imagine is a lone expert
and a laptop? Because testing deliberately does things that, done by
anyone else, would be attacks. The RoE is the shared memory that
keeps those actions inside the permission that created them — and
when memory is disputed later, the written RoE, like the written
scope, settles the question. Professionals are not more trusted
than other people. They are more *documented*, and that is the
difference.

```mermaid
flowchart TD
    A["Authorization: permission that can be pointed to"]
    B["Scope: the written boundary of the work"]
    C["Rules of engagement: the working agreement"]
    D["The work: testing, emulation, research"]
    E["Evidence discipline: work that can be checked"]
    F["Reporting: the deliverable handed over"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## Four activities that look alike from outside

> **The big idea:** Testing, emulation, research, and crime can look identical from outside — the difference lives entirely in permission, purpose, and handling.

From a distance — from a network log, say, or a news report — the
following four activities can look identical. The same request hits
the same server. The difference lives entirely in permission,
purpose, and handling, which is why this chapter teaches the frame
before any technique: without the frame, an observer literally
cannot tell the hero from the criminal, and neither, some days, can
the law. Learn to tell them apart, because your own work will be
judged by which one it actually was.

**<mark>Testing</mark>** is the systematic examination of a system, with its
owner's permission, to find vulnerabilities and prove them just far
enough to be believed and fixed. A <mark>penetration test</mark> — often shortened
to pentest — is the best-known form: a tester adopts an attacker's
methods against a defined scope, for a defined time, and delivers a
report. Vulnerability assessment is its broader, shallower cousin:
wider coverage, less deep proof per flaw. Both live or die by the
report they produce; a test nobody can act on is an expensive story.

**<mark>Emulation</mark>** is rehearsal with a named enemy. In adversary
emulation, testers imitate the behaviour of a specific real attacker
or kind of attacker — the groups catalogued in MITRE ATT&CK are the
usual scripts — so the owner can measure not just whether flaws
exist, but whether the defence *notices, responds, and recovers*
when a realistic attack unfolds. Emulation needs everything testing
needs, plus extra care of its own: emulated attacks are the closest
thing to real ones, so stop conditions, watchers, and <mark>deconfliction</mark>
— telling a planned emulated action apart from a real attack in
progress — must be agreed precisely. Emulation is the heart of
red-team and purple-team work, explained at this chapter's end.

**<mark>Research</mark>** is the open-ended pursuit of understanding: how a class
of flaw works, whether a widely used component hides one, how a
defence behaves under pressure. Research happens in laboratories, on
systems the researcher owns, on deliberately vulnerable practice
systems, and — in its most delicate form — through the published
invitations of bounty and disclosure programmes. Honest research is
distinguished by its discipline: controlled environments where
possible, minimum necessary contact with other people's systems,
meticulous notes, and disclosure through proper channels when a real
flaw in a real product turns up. Most of the field's knowledge
ultimately comes from research, which is why this library treats its
rules seriously instead of treating researchers as suspects.

**<mark>Crime</mark>** is the same hands, without the frame: accessing systems
without authorization, or beyond the authorization given; taking,
altering, or destroying data; demanding money for silence, for
stolen data, or for not publishing a flaw. Crime is defined by the
absence of permission and the presence of harm or extortion — not
by the sophistication of the technique. A simple technique used
without permission is crime; a fearsome technique used inside a
signed scope, with minimum proof and a proper report, is
professional work. Anyone who says the line is about *how advanced*
the method was is selling something.

## The line, stated plainly

> **The big idea:** Technique knowledge is neutral; authorization is not — the act is what the law and professional ethics judge.

This library states the legal and ethical line the same way
everywhere, and this chapter is where it lives:

> [!CAUTION]
> **The gate:** **Technique knowledge is neutral. Authorization is not.** Knowing
> how a lock works is knowledge. Using that knowledge on a door you
> have no right to open is an act, and the act is what the law and
> professional ethics judge. Every technique in this repository is
> taught for the authorised side of that line, and SECURITY.md — the
> project's binding policy — restricts the library's use to systems
> the operator owns or is explicitly authorised to test. Applying the
> methodology anywhere else is outside the project's license as well
> as outside its ethics: the Muse-Red License itself makes authorised
> use a condition of its grant.

Three honest qualifications belong beside that statement, because a
teacher who hides them teaches a fiction:

1. **Laws vary.** Computer-misuse law is national, and sometimes
   regional. The same act can be treated differently in different
   jurisdictions, and details — what counts as "access," whether
   exceeding authorised access is an offence, what defences exist
   for research — genuinely differ. This chapter teaches the frame
   the profession works by, in general terms. It is not legal advice,
   and no chapter of this Library can tell you what the law of your
   country says about a specific act. For that, the honest answer is
   a qualified lawyer in that jurisdiction — and needing one is
   normal, not a failure.
2. **<mark>Permission</mark> is necessary, not always sufficient.** Staying inside
   scope keeps research defensible; it does not make every in-scope
   act wise. Owners' rules about data, load, and timing exist
   because a permitted test can still cause real harm if performed
   carelessly. The frame is permission *plus* care: <mark>minimum proof</mark>,
   minimum data, minimum disturbance.
3. **<mark>Good faith</mark> must be visible, not just felt.** The researcher's
   protection in every grey area below is the same: contemporaneous
   notes showing what was done, when, and why; prompt reporting; and
   behaviour a neutral reader would recognise as an attempt to help.
   A good intention that left no trace is, to everyone who arrives
   later, indistinguishable from its absence.

## Evidence discipline: work that can be checked

> **The big idea:** Claims are cheap; evidence is what makes a claim worth an engineering budget.

Testing produces claims: "this door opens," "that record leaks,"
"your watchers did not notice for three days." Claims are cheap.
<mark>Evidence</mark> is what makes a claim worth an engineering budget — and
evidence discipline is the set of habits that keeps evidence
trustworthy from the moment it is captured to the day it is
re-examined, possibly by someone hostile to its conclusions.

> [!TIP]
> **Notes, taken at the time.** Professionals keep a working record as
> they go: what was tried, against what, when, with which account, and
> what happened — including the failures. Negative results matter: "we
> tested this and it held" is a finding an owner can rely on only if
> the test was recorded, and limitations written from memory at the
> end are unreliable in ways their author cannot see. The findings
> register — the running list of candidate findings — opens on day
> one, not at report time.

> [!TIP]
> **Timestamps, with timezones.** Every captured artefact is dated,
> timezone stated. This sounds like pedantry until two logs from two
> systems must be lined up to reconstruct an incident, at which point
> an undated screenshot becomes a rumour with a picture. Dates and
> attribution let evidence survive the question "are you sure this
> came from *our* system, during *your* window?"

**<mark>Reproducibility</mark>.** A result counts when a competent colleague who
was not there can follow the recorded steps and reach the same
result. Reproduction steps are therefore written as a recipe:
preconditions, the account used, the exact actions, and what was
observed versus what should have happened. If only the discoverer
can make a flaw appear, the honest report says exactly that — an
unreproduced observation is reported as an observation, at lower
confidence, never dressed as a proven finding.

> [!IMPORTANT]
> **Minimum, redacted, and accounted for.** Evidence proves a point;
> it is not a harvest. Capture the request and response that prove
> the flaw, redact — remove or mask — passwords, tokens, and real
> people's personal data in the copies that circulate, and keep the
> raw material with the engagement record, access-controlled, for as
> long as the engagement's retention terms require. Proof does not
> require publishing a real customer's data, and a report that does so
> has committed a small version of the harm it was hired to prevent.

**<mark>Chain of custody</mark>, in concept.** In forensic work — the branch
that examines systems after an incident, often for legal
proceedings — evidence handling hardens into chain of custody: a
documented, unbroken record of who held an item, when, and what
they did with it, so a court can trust the item was not altered
along the way. Testers rarely work under full courtroom rules, but
the concept disciplines everyone: handle evidence as if its journey
will be questioned, because in the serious cases — a disputed
finding, an insurance claim, a real intruder found inside a test's
noise — it will be. This library's case-and-evidence-review skill
audits exactly this: scope validity and evidence traceability.

```mermaid
flowchart LR
    A["Evidence: the captured, inspectable proof"]
    B["Finding: the professional conclusion built on evidence"]
    C["Path: what the finding means for action"]
    A --> B
    B --> C
```

## From evidence to finding to path

> **The big idea:** Evidence without a finding is a pile of screenshots; a finding without a path is a complaint.

This library's reports are built in a fixed shape, named in the root
router and used by every skill: **Evidence → Finding → Path**. It is
worth learning as three separate ideas, because collapsing them is
where weak reports — and dishonest ones — are born.

**<mark>Evidence</mark>** is the captured, inspectable proof: the request and the
response, the screenshot showing the result state, the log lines,
the tool output with its tool, version, and time. Evidence is not
an opinion. Two readers looking at the same evidence should agree
about what it shows, even if they later disagree about what it
means.

**A <mark>finding</mark>** is the professional conclusion built on evidence: one
vulnerability, stated precisely — what the weakness is, where it
lives, why it exists (its <mark>root cause</mark>: the underlying mistake, of
which the visible symptom is one instance), and what was actually
demonstrated. Findings are organised by root cause, not by scanner
output: the same mistake appearing on twelve pages is one finding
with twelve instances and one fix, not twelve findings inflating a
count. A complete finding, as this library's reporting skill
specifies it, carries a stable identifier that is never reused, the
affected assets, reproduction steps, demonstrated impact kept
strictly separate from potential impact (what a realistic attacker
could plausibly do next, labelled as *not demonstrated*), a severity
rating with its reasoning, a root-cause repair an engineer can
execute, and the step by which the repair will be verified. A title
should be a factual sentence — the weakness, the location, the
effect — never a headline.

**A <mark>path</mark>** is what the finding means for action: how it connects to
other findings (weaknesses that are minor alone can chain into a
serious route through a system), what fixing it requires, in what
order it should be fixed relative to its neighbours, and how the
fix will be retested. Evidence without a finding is a pile of
screenshots. A finding without a path is a complaint. The path is
what turns both into a work order an organisation can fund, assign,
and close.

### Severity without theatre

Attached to every finding is a <mark>severity</mark> judgement — how bad is this,
really — and this library treats severity as a discipline, not a
drama. Three rules carry most of the weight:

- **Score what was proved.** Rate the impact actually demonstrated.
  If the test proved read access to one table of data, the rating
  describes that; the plausible extension to the whole database is
  written, labelled, as potential impact. Ratings inflated "to get
  attention" destroy the currency of every honest rating around
  them, and experienced owners learn to discount the inflator, not
  the scale.
- **Severity is not <mark>risk</mark>.** The widely used scoring system <mark>CVSS</mark> —
  the Common Vulnerability Scoring System, maintained by the Forum
  of Incident Response and Security Teams (FIRST) — measures the
  technical severity of a vulnerability: how it is reached, what it
  takes, what it yields. It deliberately does not measure your
  risk, which also depends on exposure (is the system reachable by
  attackers at all?), on whether exploitation is happening in the
  wild, and on what the affected data is worth to the business. A
  report prints the CVSS vector — the short string recording exactly
  which choices produced the score, so another professional can
  recompute it — *with* a written rationale, and then discusses
  priority separately and transparently. A bare calculator number
  with no reasoning has outsourced the judgement the tester was
  hired to provide.
- **Context has honest instruments.** Where a finding matches a
  published vulnerability, public instruments add context without
  theatre: <mark>EPSS</mark>, also from FIRST, estimates the probability that a
  published flaw will be exploited in the near term; the US
  Cybersecurity and Infrastructure Security Agency (CISA) maintains
  a catalogue of vulnerabilities confirmed exploited in the wild, so
  a listed flaw is not theoretical; and <mark>SSVC</mark>, a decision framework
  from CERT/CC, turns scoring into an action word — track, attend,
  act. In bounty programmes, the Bugcrowd Vulnerability Rating
  Taxonomy provides a shared baseline priority by flaw type, which a
  submission adjusts with stated reasons, not a shout of "critical."

> [!TIP]
> Severity disputes are normal, and a good finding pre-empts the
> honest ones: it states the privileges required, shows the role used,
> records compensating controls observed, with evidence either way,
> and never confuses "hard to find" with "hard to exploit" — obscurity
> is not a scoring input. The rating that survives review is the one
> whose every step points at evidence in the same document.

```diff
- Severity is risk, so a bare CVSS number settles the priority
+ CVSS measures technical severity, not risk — priority is discussed separately, with reasons
```

## Reporting is the deliverable

> **The big idea:** The testing ends; the report is what gets budgeted, ticketed, audited, and re-read — the report is the deliverable.

Newcomers imagine the test is the product and the report its
receipt. Professionals know it is the other way round. The testing
ends; the report is what gets budgeted, ticketed, audited, quoted to
customers, and re-read during an incident two years later. A
brilliant test with a weak report produces no fix; a modest test
with a precise report produces fixes, funding, and a clean retest.
That is why reporting is a foundations skill in this library, and
why this chapter gives it a full section, not a footnote.

A complete report speaks to two audiences without lying to either.
Its executive layer — written last, in plain language — tells
leadership the posture honestly: what was tested, what was found,
what it means, what went well, what to fund first, with scope,
exclusions, and limitations stated where a reader who reads nothing
else will still meet them. Its technical layer gives engineers the
findings in the anatomy above, complete enough to fix from and to
retest against. The layers must never contradict each other, and
the summary must summarise facts that exist in the findings — never
introduce new ones.

Three habits separate reports that change organisations from reports
that decorate shelves:

- **No surprises at delivery.** Serious findings, scope limits, and
  blockers are communicated during the engagement, as they arise.
  A client who first learns of a critical flaw from a PDF has been
  managed badly, however accurate the PDF is.
- **Confidential by default.** A report is a map of an organisation's
  weaknesses: named recipients, a stated classification, redaction
  of credentials and personal data, and third-party sharing only as
  the engagement terms allow and the client decides.
- **<mark>Retest</mark> closes the loop.** Findings are closed on evidence, not
  on assurances. The retest repeats the original reproduction
  against the fixed system, checks the same weakness in the sibling
  places the original finding listed, and issues verdicts per
  finding: fixed, partially fixed, not fixed, not reproducible —
  with fresh, dated evidence for each. "The client said it was
  fixed, and sent a screenshot" is an input to a retest. It is not
  a retest.

## When there is no client: responsible disclosure

> **The big idea:** The field's honest answer for a flaw nobody hired you to find is responsible disclosure — coordination, not confrontation.

Everything so far assumed a commissioning owner. But flaws are also
found by people nobody commissioned: a researcher studying a
product, a user who notices something odd and digs one step deeper,
a professional who finds the flaw lives in the vendor's service.
This is the gray-hat territory Chapter 00 named, and the field's
answer is **<mark>responsible disclosure</mark>** — also called coordinated
disclosure, because at its best it is coordination, not confrontation.

The shape of the practice, as this library's reporting skill teaches
it and as the international standard ISO/IEC 29147 frames it, is
consistent worldwide even though every programme's details differ:

1. **Verify, minimally.** Confirm the flaw reproduces, touching the
   least data and causing the least load possible. Prepare the
   report before any public word is spoken — there is none yet.
2. **Find the right door.** Use the channel the owner published: the
   programme page, the disclosure policy, or the contact in the
   site's `security.txt`. Send the report privately, with the same
   finding anatomy as a contracted report, compressed to one flaw.
3. **Record the clock.** Note the date, the channel, and exactly what
   was sent, and keep the correspondence. Most disclosure disputes
   are, underneath, disputes about when the clock started; the
   researcher with records need not argue from memory.
4. **Talk, then wait.** Answer the vendor's questions, provide
   further evidence if asked, and observe the timeline — the
   programme's published one, or the one agreed in writing. Test a
   fix only if invited or if the programme permits retesting.
5. **Coordinate the ending.** Where the flaw qualifies, a public
   identifier (a <mark>CVE ID</mark>, assigned by an authorised numbering
   authority — researchers request them; they do not assign their
   own) and an advisory are agreed, including credit. Publication
   happens on the agreed date, of the agreed material.
6. **Publish nothing as leverage.** Exploit detail released early to
   pressure a vendor is not disclosure practice on any major
   platform; it ends protections and endangers the very users the
   disclosure was supposed to protect.

```mermaid
flowchart TD
    A["Verify, minimally"]
    B["Find the right door; report privately"]
    C["Record the clock: date, channel, what was sent"]
    D["Talk, then wait: observe the agreed timeline"]
    E["Coordinate the ending: CVE ID and advisory"]
    A --> B
    B --> C
    C --> D
    D --> E
```

**About timelines, honestly.** No universal deadline exists, and a
teacher owes you the disagreement instead of a slogan. The standard
ISO/IEC 29147 establishes the *process* — receipt, communication,
advisory — and mandates no number of days. The figure most people
quote, 90 days, is a widely adopted convention popularised by
Google's Project Zero, whose published policy has allowed a vendor
90 days to fix, with technical details then held a further period
after a fix ships so users can apply it, and a sharply shorter
track — days, not months — for flaws already exploited in the wild.
CERT/CC, the long-standing coordinator for flaws affecting many
vendors at once, has used a 45-day guideline in that role. These are
conventions and policies, not laws of nature, and Project Zero
revises its own policy from time to time. The rule that governs your
report is stricter and simpler: the timeline in the receiving
programme's policy, or the one agreed with the vendor in writing;
where neither exists, propose one in your first report, in writing,
and track responses against it. Extensions backed by progress and a
concrete new date are reasonable, granted in writing. Silence is
escalated — to programme support, then a coordinator — not
published into.

> [!IMPORTANT]
> **Safe harbor, precisely.** <mark>Safe harbor</mark> is a written commitment, in
> a programme's policy, that the organisation will not pursue legal
> action — and will support the researcher if third parties complain —
> for good-faith research that complies with that policy. Every word
> is load-bearing. The protection is the *policy's*, not the
> researcher's feeling of good faith; it covers in-scope, rule-following
> research, and does not reach out-of-scope assets, prohibited
> techniques, or proofs that helped themselves to other users' data.
> Some programmes adopt shared standard texts — the disclose.io
> community framework gives programmes and researchers common language
> — and others write their own. Read the actual text on the actual
> programme page, and keep a dated copy: policies change, and the copy
> from the day you tested describes your permission.

**Scope edge cases, without romance.** Real programmes have ragged
edges, and this library's rules for them are conservative by design.
A subdomain the policy does not mention either way: check the
policy's general wording on subdomains, and if it stays unclear, ask
the programme before testing — or do nothing beyond confirming the
asset belongs to the organisation. An asset hosted by a third-party
service: out of scope unless the policy explicitly includes it,
because an organisation cannot grant rights over someone else's
systems by naming an address that points at them. A flaw type listed
neither as eligible nor ineligible: reportable if you can show real
impact, accepting that triage may still decide otherwise. Automated
scanning at volume, where the policy is silent: assume restraint,
because many programmes forbid it outright. Beneath every case sits
the scope rule from earlier: ambiguity resolves narrowly, in
writing, before action.

### When you land outside scope by accident

It happens in honest research: a redirect leads to a sibling
property nobody listed, an interface returns another customer's
records unasked, an asset believed in-scope turns out to belong to
someone else. Handled immediately and documented plainly, an honest
accident is treated by programmes very differently from deliberate
out-of-scope testing — but the difference is earned in the first
minutes, by behaviour. This library's procedure, from its reporting
skill, is:

1. **Stop.** The moment you recognise you are outside scope, the
   activity stops. Not one more confirming request "to be sure" —
   the confirmation *is* the further intrusion.
2. **Do not expand.** No exploring, no enumerating what else might
   be reachable, no downloading beyond what was already returned to
   you unavoidably.
3. **Minimise and note.** Record exactly what was accessed: time,
   asset, the kind of data, roughly how much. Delete locally held
   third-party data you do not need to describe the accident.
4. **Preserve a minimal private record** of what happened and when,
   for your own protection and for the report. This note is not
   published; it is the evidence of your good faith.
5. **Notify promptly**, through the programme or vendor channel:
   state plainly that the access was unintentional, what was
   touched, that you stopped, and what you deleted.
6. **Follow instructions.** If the programme asks for a deletion
   confirmation or a particular report format, comply, and keep the
   correspondence.
7. **Do not publish.** An out-of-scope accident is not material for
   a write-up or a disclosure claim without the owner's written
   agreement — and demanding a bounty for it converts an accident
   report into something programmes may treat as extortionate.
   Report first; let the programme decide any recognition.
8. **Fix your method.** Record how it happened — an unchecked
   redirect target, say — and change your setup so it cannot recur
   silently.

> [!WARNING]
> The missteps that destroy researchers here are the mirror image:
> continuing "since I am already in," sitting on the discovery for
> weeks, or teasing it publicly to force a response. Each converts a
> defensible accident into conduct no policy protects.

## The colour-named teams

> **The big idea:** Red proves, blue detects and responds, yellow prevents, white governs, and purple makes the whole system learn.

The field organises its people, loosely, by colours — conventions,
not laws, which organisations bend — and this chapter is where this
Library defines them.

- **<mark>Red team</mark>** — the attackers-for-hire, inside the frame. A red
  team pursues objectives as a real adversary would — get to the
  crown-jewel system, prove the path — using emulation as much as
  testing, and measuring the defence as much as the flaws. Their
  product is a narrative with evidence: how far a realistic attacker
  gets, and what the organisation saw while it happened.
- **<mark>Blue team</mark>** — the defenders. They build and run the watching:
  monitoring, detection, and response; they triage alerts (an alert
  is a system's raised hand: *look here*), hunt for intruders the
  alerts missed, and contain incidents. Blue work fills this
  Library's security-operations, forensics, and threat-hunting
  branches, and is measured in what it catches, and how fast.
- **<mark>Purple team</mark>** — not a third army, but a discipline of
  collaboration: red and blue working the same exercise in the open,
  so each emulated technique is immediately paired with "did we see
  it, and how would we see it better?" Purple work turns exercises
  into a feedback loop that steadily closes detection gaps, mapped
  against the adversary catalogue both sides share.
- **<mark>White team</mark>** — the referees and governors of an exercise: the
  people who own the scope, the rules of engagement, the stop
  conditions, and the deconfliction between exercise and reality.
  Where the term is used, the white team is the frame, given a
  colour of its own — which tells you how seriously the field takes
  this chapter's subject.
- **<mark>Yellow team</mark>** — the builders: developers and architects who
  write the systems everyone else attacks and defends, practising
  secure design and secure coding. The name is the least
  standardised of the five — some organisations fold building into
  other colours — but the idea is essential: the cheapest
  vulnerability is the one never written, and the people who write
  the code are a security team whether or not their badges say so.
  This Library's code-audit and application-security material is
  yellow-team ground.

Read together: red proves, blue detects and responds, yellow
prevents, white governs, and purple makes the whole system learn
faster than any part could alone. The colours are a division of
labour inside one permission, not rival tribes.

## Deeper: the framing checklist, and how framing fails

> **The big idea:** How a thing was done — permitted, bounded, evidenced, reported — is not the wrapper around the result; it is half the result.

For the reader who will one day sit on either side of this work —
commissioning it, performing it, or receiving its reports — this
section compresses the chapter into the questions professionals
actually ask, and the failure modes they watch for. It assumes the
teaching above; it does not replace it.

**Before any active step, five questions must have written answers.**
Who owns the target, and who authorised this — name, role,
instrument, date, expiry? What is in scope, what is explicitly out,
which techniques are prohibited even in scope? What are the window,
source addresses, provided accounts, and data limits? What are the
stop conditions, and who can call the stop — including at night?
Where do notes and evidence live, who may see them, and when are
they destroyed? If any answer is missing, the work is *not started*,
whatever the calendar says.

**Framing fails in recognisable ways.** Permission by rumour — a
verbal yes, an expired document, a scope copied from a previous
engagement. Scope by assumption — the staging permission quietly
used on production, the subsidiary nobody listed, the third-party
service behind the client's own address. Proof by harvest — impact
demonstrated by taking far more data than the point required,
converting a finding into an incident. Severity by volume — ratings
set by negotiation pressure rather than evidence, in either
direction. Disclosure by ambush — publication used as leverage,
timelines invented after the fact. And the quietest failure: notes
written at the end, from recollection, describing the engagement
the author meant to have. Every one is a framing failure, not a
technique failure — the hands were skilled and the work was still
wrong. That is the deepest reason this chapter sits at the trunk,
before a single technique is taught: in security work, *how* a
thing was done — permitted, bounded, evidenced, reported — is not
the wrapper around the result. It is half the result, and the half
that decides whether the other half may be used at all.

## Sources & further reading

- adip (adiprmx), *Muse-Red* — SECURITY.md (the binding
  authorized-use policy) and the security reporting skill, whose
  framing, severity, and disclosure methodology this chapter teaches:
  https://github.com/adiprmx/Muse-Red
- NIST, *SP 800-115: Technical Guide to Information Security Testing
  and Assessment*: https://csrc.nist.gov/pubs/sp/800/115/final
- Penetration Testing Execution Standard (PTES) — engagement phases
  and the executive/technical report split:
  http://www.pentest-standard.org/
- ISO/IEC 29147 (vulnerability disclosure) and ISO/IEC 30111
  (vulnerability handling processes) — the standards framing
  coordinated disclosure and the vendor-side process a report
  enters: https://www.iso.org/
- IETF, *RFC 9116* — the security.txt standard, including its
  statement that the file grants no authorization to test:
  https://www.rfc-editor.org/rfc/rfc9116
- FIRST, *Common Vulnerability Scoring System (CVSS)* — severity
  scoring, vector strings, and FIRST's guidance that base scores
  measure severity, not risk: https://www.first.org/cvss/
- CERT/CC, *Guide to Coordinated Vulnerability Disclosure* and the
  *SSVC* decision framework: https://certcc.github.io/CERT-Guide-to-CVD/
  and https://certcc.github.io/SSVC/
- Google Project Zero, *Vulnerability Disclosure Policy* — the
  widely adopted 90-day convention and its in-the-wild track, as
  periodically revised: https://googleprojectzero.blogspot.com/
- HackerOne, *platform documentation and disclosure guidelines* —
  programme scope, safe-harbor, and disclosure practice:
  https://docs.hackerone.com/
- disclose.io — shared disclosure and safe-harbor language:
  https://disclose.io/
- MITRE, *MITRE ATT&CK®* — the adversary-behaviour catalogue that
  emulation work is scripted from: https://attack.mitre.org/

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
