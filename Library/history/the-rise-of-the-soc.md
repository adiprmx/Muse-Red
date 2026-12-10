# The Rise of the SOC: How Defence Got an Operations Floor

*You are here: Library ▸ History — up to the [History index](README.md) · [Library front door](../README.md)*
**Level:** <kbd>Start here</kbd> — written for a reader with no security background at all.

```mermaid
flowchart LR
    A["Library"]
    B["History"]
    C["The Rise of the SOC"]
    A --> B
    B --> C
```

Every modern security team has a room — physical or virtual — where
warnings arrive and people decide what to do about them. That room
has a name: the <mark>security operations centre</mark>, shortened to
<mark>SOC</mark> and pronounced "sock." This chapter tells the story of how
that room came to exist. It is a story told in inventions, and each
invention solved a real problem while quietly creating the next
one. Defence did not begin with a plan. It began with someone
watching a machine, and it grew — sensor by sensor, screen by
screen, crisis by crisis — into the operations floor that the
present-day chapters of this Library take for granted.

**Before you start:** The trunk foundations carry this chapter.
Read [networks, systems and identity](../02-foundations-networks-systems-and-identity.md)
for what a network, a host, and an account are, and
[how security work is framed](../03-foundations-how-security-work-is-framed.md)
for the permission and evidence rules that defenders, like testers,
work inside. No other preparation is needed: every term in this
chapter is explained where it first appears.

> [!NOTE]
> **At a glance:** The SOC was not designed in one step; it accumulated.
> Someone always watched the machines (the mainframe and NOC inheritance).
> In 1988, CERT/CC gave defence its first institution.
> Intrusion detection systems gave it sensors, the SIEM gave it a memory, and the tier model gave it a shape.
> Alert fatigue nearly broke it; EDR, SOAR, and MITRE ATT&CK rebuilt it — and the modern craft of threat hunting and detection engineering is where the story arrives today.

## Before there was a SOC: the watchers of machines

> **The big idea:** Defence inherited its oldest habit from operations: somebody always watches the machines, around the clock, because trouble does not keep office hours.

Long before anyone said the word "security" in an operations room,
somebody was already sitting in one. The first computers that
organisations depended on were <mark>mainframes</mark> — large central
machines, shared by a whole institution, kept in a dedicated room
with its own staff. Those staff were operators. They loaded jobs,
watched console messages scroll past, noticed when a machine
behaved strangely, and escalated — handed the problem upward — when
it did. The work was not called security. It was called operations.
But its shape is recognisably the shape of the modern SOC: a watch
kept in shifts, a floor that never fully sleeps, and a duty to
notice abnormal behaviour early.

As networks grew, that watching habit grew a second home: the
<mark>network operations centre</mark>, or <mark>NOC</mark>. A NOC watches a network's
health — links up or down, traffic flowing or stalled, devices
answering or silent. Its screens show the state of the
infrastructure, and its staff answer a standing question: is
everything working? The SOC, when it eventually appeared, borrowed
the NOC's furniture almost whole: the wall of screens, the shift
rotations, the ticketing habit of recording every problem as a
tracked unit of work, and the idea of tiers of expertise, with the
routine handled at the front and the strange handed upward.

> [!TIP]
> When you picture a SOC, picture a NOC that changed its question.
> The NOC asks "is it working?" The SOC asks "is it working — and is
> someone abusing it while it works?" Same room, same shifts, same
> screens. Different suspicion.

What the operations inheritance did *not* provide was the
suspicion itself. An operator watching a mainframe console was
watching for failure: a job that crashed, a tape that jammed, a
queue that stalled. Failure is honest — it announces itself. An
attacker is the opposite of honest. An attacker wants the console
to look calm, the queues to flow, the screens to stay green, while
they quietly read, copy, or change what the machine holds. Defence
needed watchers who were looking not for breakage but for
*behaviour* — and in the 1980s, it had almost none. The machines
were watched. The people misusing them, mostly, were not.

```diff
- Operations watched machines for failure, and failure announces itself
+ Defence had to learn to watch behaviour, because an attacker succeeds by looking normal
```

## 1988: CERT/CC — defence gets its first institution

> **The big idea:** In November 1988 a single worm proved that no organisation could defend itself alone, and defence answered by building its first shared institution.

On 2 November 1988, a program written by a graduate student,
Robert Tappan Morris, escaped onto the early internet and began
copying itself from machine to machine. The <mark>Morris worm</mark> — a
<mark>worm</mark> is malware that spreads itself, without a human steering
each step — infected roughly a tenth of the machines then connected
to the network, by the commonly cited estimates of the time. The
technical damage mattered less than the organisational lesson:
nobody owned the problem. Each site fought its own copy of the worm
alone, telephoning neighbours, guessing at fixes, with no centre
whose job was to coordinate the defence.

The response came within weeks. The United States Defense Advanced
Research Projects Agency (DARPA) funded a coordination centre at
Carnegie Mellon University's Software Engineering Institute: the
<mark>Computer Emergency Response Team Coordination Center</mark>, known ever
since as <mark>CERT/CC</mark>. It opened in December 1988. Its job was the one
the worm had shown to be missing: receive reports of incidents,
work out what was happening across many sites at once, publish
advisories describing the threat and its fix, and help the affected
organisations talk to each other.

CERT/CC matters to this history for a reason larger than its own
work. It was the moment defence became an *institution* rather than
a habit. Watching had been something individual operators did;
coordination was now something an organisation existed to do, with
a name, a phone number, and a mandate. The model spread: computer
emergency response teams — later often renamed computer security
incident response teams, or <mark>CSIRTs</mark> — were founded in
governments, universities, companies, and countries around the
world, and they still form a worldwide network today.

> [!NOTE]
> CERT/CC was a coordination centre, not a watching floor. It did not
> stare at one organisation's screens; it connected many
> organisations' defenders to each other. The SOC story needs both
> ideas — the local watch and the shared institution — and they were
> invented in that order: local watching first, coordination in
> 1988, and the true watching floor for *security* still to come.

## The IDS era: defence gets sensors

> **The big idea:** In the 1990s defence learned to watch traffic for known-bad patterns — the intrusion detection system gave the watcher a sensor, and the sensor gave the watcher alerts.

A watcher can only act on what they can see, and through the 1980s
a defender's view of a network was thin: log files on individual
machines, read after the fact, if they were read at all. The idea
that changed this is called <mark>intrusion detection</mark>: software that
watches activity — network traffic, or events on a host — and
raises a warning when it sees something that matches a pattern of
misuse. Research into intrusion detection ran through the 1980s;
the idea's widely cited founding paper is Dorothy Denning's 1987
model of an intrusion-detection expert system. Through the 1990s,
the idea became products, and the <mark>intrusion detection system</mark>, or
<mark>IDS</mark>, became the defender's first real sensor.

The IDS that carried the idea furthest was <mark>Snort</mark>. Released in
1998 by <mark>Martin Roesch</mark>, Snort began as a lightweight network
intrusion detection system that anyone could download, run, and —
crucially — write rules for. A <mark>rule</mark>, in this world, is a written
pattern: "if traffic looks like *this*, raise an alert saying
*that*." Snort's rules were plain text, shared openly, and improved
by a community of defenders who published new rules as new attacks
appeared. Snort became one of the most widely deployed intrusion
detection tools in the world, and its rule language shaped how a
generation of defenders thought: an attack is something you can
describe, in advance, as a pattern to watch for.

Notice what the IDS did to the watcher's job. Before sensors, the
defender's problem was *blindness*: nothing announced an attack.
After sensors, the problem inverted. The IDS announced everything
it matched — true attacks, half-attacks, broken software that
merely resembled attacks, and a great deal of ordinary traffic that
tripped a badly written rule. The watcher now had a new artefact to
deal with, one the modern SOC is built around: the <mark>alert</mark> — a
single notification saying that a pattern fired, on this host, at
this time. The alert is the atom of SOC work. Everything later in
this chapter — the SIEM, the tiers, the fatigue crisis, the
automation — is, at bottom, an attempt to cope with alerts: too
many, too scattered, too hard to judge one by one.

> [!WARNING]
> An IDS alert says "this matched a pattern," never "this was an
> attack." The pattern was written in advance, by someone who could
> not see your network. Judging whether the match *matters* is human
> work — and that judgement, repeated thousands of times a day, is
> exactly the job the SOC would be invented to organise.

## SIM to SIEM: defence gets a memory

> **The big idea:** Sensors scattered across a network each kept their own notes; the SIEM gathered every note into one place, so a defender could finally ask questions across the whole estate at once.

By the early 2000s a defended network might have firewalls,
intrusion detection systems on several segments, servers, and
sign-in systems — each recording its own <mark>logs</mark>. A <mark>log</mark> is a
system's written record of what happened to it: who signed in, what
connected to what, what changed. The records existed, but they
lived in dozens of places, in dozens of formats, and no human could
read them together. An attacker who touched five machines left
five fragments of a story, in five filing cabinets, in five rooms.

The first answer was the <mark>security information management</mark> system —
<mark>SIM</mark> — which collected logs centrally and stored them so they
could be searched and reported on. The second answer added live
analysis: the <mark>security event management</mark> system, or <mark>SEM</mark>, which
watched events as they arrived and correlated them — a <mark>correlation</mark>
being a rule that fires not on one event but on a *combination*: so
many failed sign-ins, *then* a success, *then* an unusual action,
is worth more than any of the three alone. The combined discipline
— collect everything, store it, search it, correlate it — acquired
the name the industry still uses: <mark>SIEM</mark>, for <mark>security information
and event management</mark>. The term "SIEM" is commonly attributed to
Gartner analysts Mark Nicolett and Amrit Williams, around 2005.

The SIEM changed the defender's relationship with time. An IDS
alert is about *now*. A SIEM is a memory: months of events,
searchable, so a defender who learns of an attack today can ask
"where else did this happen, and when did it start?" That question
— scoping, asked backwards through stored telemetry — is one of the
defining moves of modern defence, and it is only possible because
the memory exists. The present-day craft of querying that memory
has its own skill in this library: the SIEM and log analysis skill
teaches how a vague alert becomes a precise, re-runnable query
across centralised logs.

> [!IMPORTANT]
> A SIEM only knows what it was fed. Logs that were never collected,
> never forwarded, or never parsed correctly are invisible to it —
> and the absence of results is not evidence of absence. Every
> generation of defenders relearns this; the honest ones write it
> on the wall.

But a memory has a cost, and the cost arrived as volume. Connect
every sensor and every log source to one system, correlate
generously, and the system will produce alerts on an industrial
scale. The question was no longer whether defence could *see*
enough. It was whether anyone could *judge* what was seen. That
question is what turned a collection of tools into a place, with
people in it, working in shifts.

## The SOC as a place: the tier model

> **The big idea:** The SOC is what you get when alert volume meets human limits: a floor organised in tiers, so the common is handled fast, the strange is handed up, and nothing depends on one hero.

At some point in the 2000s — gradually, organisation by
organisation, rather than on a single date — the watching, the
sensors, and the memory were gathered into one organisational unit
with one name: the <mark>security operations centre</mark>. The SOC is the
team, the room, and the process together: the place where alerts
arrive, are judged, and are either closed with reasons or escalated
toward incident handling. Large organisations built literal floors:
rows of analysts, wall screens showing queues and world maps,
twenty-four-hour shift patterns inherited from the NOC. Smaller
ones built the same thing in miniature — sometimes one person, a
laptop, and an on-call phone. The shape matters more than the size.

The shape that spread furthest is the <mark>tier model</mark>. A <mark>tier</mark> is a
level of the floor, sorted by the difficulty of the work rather
than by rank for its own sake:

- **Tier 1 — the front line.** The first human eyes on every alert.
  Tier 1 analysts work the queue: they check whether the alert fired
  on what it claims, gather the immediate context — which host,
  which account, has this been seen before — and either close the
  alert with a documented reason or escalate it. Speed and
  consistency live here, and so does most of the volume.
- **Tier 2 — the investigators.** The alerts Tier 1 cannot settle
  come here: confirmed or genuinely ambiguous activity that needs
  deeper work — reconstructing timelines across systems, scoping how
  far an intrusion reached, requesting containment such as isolating
  a host or disabling an account. Tier 2 decides what a case *is*,
  not just whether it is real.
- **Tier 3 — the specialists.** The deepest expertise: threat
  hunters, detection engineers, forensic specialists, and the people
  who handle the rarest, hardest incidents. Tier 3 also builds —
  writing and improving the detections that Tier 1 will judge
  tomorrow. In small teams one person may wear all three hats in a
  single morning; the tiers name kinds of work, not kinds of people.

```mermaid
flowchart TD
    A["Alert arrives in the queue"]
    B["Tier 1: first judgement — close with reasons, or escalate"]
    C["Tier 2: investigation — timeline, scope, containment"]
    D["Tier 3: specialists — hunting, forensics, new detections"]
    E["Incident handling, if the threshold is crossed"]
    A --> B
    B --> C
    C --> D
    D --> E
    B --> E
```

```diff
- A SOC is a room full of screens
+ A SOC is a decision pipeline with a room attached
```

The misconception in that diff is worth dwelling on, because it is
the commonest one in the field. The screens are furniture. The SOC
is the *pipeline of judgements*: alert in, evidence gathered,
verdict recorded, case routed — thousands of times, consistently,
at 3 a.m. as reliably as at 3 p.m. An organisation can buy every
screen on the market and still not have a SOC, if nobody owns the
queue, works it in order, and writes down why each alert ended the
way it did. Conversely, three disciplined people with modest tools
*are* a SOC, in every way that matters.

> [!TIP]
> The tiers also protect attention, which is the scarcest resource
> on any floor. Tier 1 absorbs volume so Tier 2 can think. Tier 2
> absorbs complexity so Tier 3 can build. When a floor skips the
> model — every analyst on every alert — its best people drown in
> its easiest work, and the hard cases wait behind the easy ones.

## MSSPs: watching as a service

> **The big idea:** Most organisations cannot staff a floor around the clock, so the watching itself became something you could buy — and buying it changed what the watcher knows about you.

A twenty-four-hour floor is expensive. Three shifts, weekends,
holidays, and enough analysts that one resignation does not open a
gap in the night: the arithmetic defeats most organisations below a
certain size, and plenty above it. The market's answer was the
<mark>managed security service provider</mark>, or <mark>MSSP</mark> — a company whose
business is watching *other* companies' systems: receiving their
alerts and logs, working the queue with its own tiers, and
escalating back to the customer when something needs the customer's
own hands or authority.

The MSSP model spread the SOC's benefits far beyond the largest
enterprises — a small company could, for the first time, have its
nights watched. It also introduced a permanent tension that every
buyer learns to manage. The provider's analysts are skilled, but
they watch many customers at once, and they do not know your
organisation the way your own staff do: which server is the crown
jewel and which is a test box, which administrator works odd hours
legitimately, which oddity is this quarter's project and which is
an intruder. Context — the surrounding facts that make an alert
decidable — is thinnest exactly where the watching is outsourced.
Good MSSP relationships are therefore built as a partnership of
judgements: the provider supplies scale, coverage, and a worked
queue; the customer supplies context, decisions, and the authority
to act.

> [!NOTE]
> The modern descendant of this arrangement is everywhere in the
> present-day chapters: the triage skill in this library describes
> analysts who may work for an MSSP across several client tenants —
> and who must never carry information from one tenant's case into
> another's. Outsourced watching multiplies the watchers; it does
> not relax a single rule about evidence or confidentiality.

## The alert-fatigue crisis: when volume beat humans

> **The big idea:** The sensors worked, the memory worked — and together they produced more alerts than any floor of humans could honestly judge, until the queue itself became the vulnerability.

This is the honest section of the story, and it deserves to be
told without varnish. Through the 2010s, survey after survey of
security operations — vendor studies and industry reports alike —
reported the same findings: floors receiving thousands of alerts a
day, a large share of them never investigated at all, and analysts
describing exhaustion and burnout as ordinary features of the job.
The exact percentages differ by study and should be read as
*reported findings*, not constants of nature. The direction never
differed. Volume beat humans.

The mechanics are not mysterious. Every sensor added to an estate
adds alerts. Every correlation rule written generously adds alerts.
Every low-quality detection — one that fires on ordinary behaviour,
on broken data, on a pattern so common it carries no decision value
— adds alerts that a human must still open, judge, and close,
because buried somewhere in the pile, occasionally, is the real
one. Defenders have a name for the resulting condition: <mark>alert
fatigue</mark> — the dulled attention of a person who has judged nine
hundred meaningless warnings and is now looking at the nine hundred
and first, which is not meaningless. Fatigue is not a character
flaw in analysts. It is the predictable output of a system that
routes machine-scale volume through human-scale judgement without
filtering.

```diff
- More alerts means better defence, because nothing is missed
+ Unjudged alerts are missed attacks with extra steps — volume without fidelity hides the real alert inside the pile
```

The crisis forced the field to grow up in two ways. First, it made
<mark>fidelity</mark> — the signal quality of a detection, how reliably its
alerts mean what they claim — a first-class concern: a detection
that fires a thousand times and is never right is not a safety net,
it is a tax on every real alert queued behind it, and it should be
tuned or retired. Second, it set up the next three inventions in
this story. If humans could not judge everything, then defence
needed *better vantage points* (the endpoint), *machines to do the
mechanical parts of judging* (automation), and *a shared map of what
attackers actually do*, so judgement could aim at behaviour that
matters. Those are EDR, SOAR, and ATT&CK — and they arrive next,
in the order the floor felt them.

> [!CAUTION]
> The queue rewards fast closure, and fatigue whispers that the
> fastest closure is a careless one. The field's settled answer is
> the opposite: a fast *wrong* closure of a real attack costs far
> more than a slow correct one. Every modern triage discipline —
> including the walkthrough chapter this history leads to — is
> built on that sentence.

## EDR: defence moves onto the endpoint

> **The big idea:** Network sensors saw traffic pass; defenders needed to see what actually happened on the machine itself — so the sensor moved onto the endpoint and started recording everything.

An IDS watches the road. It sees a suspicious program *arrive*. It
cannot see what the program *did* after arrival: which files it
opened, which other programs it launched, which credentials it
reached for, which changes it made to hide itself. Through the
2000s that blindness was the defender's standing frustration: the
network sensor raised its hand, and then the floor had to send
someone — often literally, sometimes remotely — to interrogate the
machine, usually after its local records had already rolled away.

The answer was to put the sensor on the machine. <mark>Endpoint detection
and response</mark>, or <mark>EDR</mark>, is software installed on each workstation
and server — each <mark>endpoint</mark> — that continuously records the
machine's own activity: programs starting, in parent-and-child
chains; files written; network connections opened; and the other
observable events of a machine's life. *Detection* because it
watches those events for malicious behaviour; *response* because
the floor can act through it — isolate the host from the network,
kill a malicious process, roll back a change — without leaving the
console. The term's ancestor is "endpoint threat detection and
response" (ETDR), commonly attributed to Anton Chuvakin at Gartner,
around 2013; the shorter EDR is the form the industry kept.

EDR changed what an alert *contains*. A network alert said: a
pattern passed on the wire. An endpoint alert arrives carrying its
own evidence — the process tree, the command lines, the user
context — so the analyst's first questions are often answered by
the alert itself. It also changed what defenders could do about the
past: because the endpoint recorded continuously, the floor could
rewind a machine's week and watch an intrusion unfold step by step,
instead of reconstructing it from fragments. Later, the category
broadened again into <mark>XDR</mark> — extended detection and response —
which aims to correlate the endpoint record with identity, email,
and cloud telemetry in one view. The direction of travel is the
same in both: richer evidence, attached to the alert, judged by a
human whose time is spent deciding rather than fetching.

> [!TIP]
> Notice the pattern across this whole chapter: each generation
> moves the *fetching* onto machines and reserves the *judging* for
> people. IDS fetched patterns. The SIEM fetched memory. EDR
> fetches the endpoint's own story. The next invention fetches
> everything else.

## SOAR: defence automates the boring

> **The big idea:** Much of triage is mechanical — look this up, check that list, open this ticket — so the floor taught machines to run those steps as playbooks, and kept the verdicts for humans.

Watch a Tier 1 analyst work a routine alert and count the steps
that involve no judgement at all: look up who owns the host; check
the reputation of the address involved; search whether this has
fired before; open a ticket in the tracking system; notify the
owner through the standard channel. Each step is small. Multiplied
by a thousand alerts, they are the job — and they are exactly the
steps a machine can perform identically at 3 a.m. and 3 p.m.

The discipline built for this is <mark>security orchestration, automation
and response</mark>, or <mark>SOAR</mark>. The term is a Gartner coinage from the
mid-2010s, gathering three ideas: *orchestration* — making the
floor's many tools work together through their interfaces;
*automation* — running defined steps without a human touching each
one; and *response* — acting on the case, not just reporting it.
The unit of SOAR is the <mark>playbook</mark>: a written, branching procedure
— if the alert is of this kind, gather this context, check these
conditions, and then either close it under these narrow rules,
enrich it and hand it to an analyst, or escalate it immediately.
A well-built playbook performs the <mark>enrichment</mark> — the context added
to an alert — before a human ever sees the case, so the analyst's
first screen is a story half-assembled rather than a riddle.

```mermaid
flowchart LR
    A["Alert"]
    B["Playbook: gather context automatically"]
    C{"Known-benign pattern, proven?"}
    D["Close under narrow rules, fully logged"]
    E["Analyst: judgement on an enriched case"]
    F["Escalate immediately"]
    A --> B
    B --> C
    C -->|Yes| D
    C -->|No| E
    B --> F
```

The boundary matters as much as the machinery. SOAR automates the
*boring*, and the field is careful — at its best — about what boring
means: steps whose correct performance is mechanical and whose
results are evidence. The disposition — the recorded verdict on a
case — remains a human responsibility, because a verdict is a
claim someone must be able to defend, and "the playbook closed it"
is not a defence. Floors that forgot this built very fast ways to
be wrong at scale. Floors that remembered it freed their analysts
to spend the shift on the alerts that actually need a mind.

```diff
- Automation should close alerts so analysts never see them
+ Automation should assemble the evidence so analysts judge faster — the verdict stays human
```

## MITRE ATT&CK: the attacker's map, handed to defenders

> **The big idea:** For decades attackers shared a craft and defenders had only product manuals; ATT&CK gave both sides one public map of how attacks actually proceed, in the order they proceed.

Every invention so far improved the defender's *machinery*. None
of them improved the defender's *picture of the opponent*. An
analyst in 2010 might know their tools deeply and still have no
shared vocabulary for the thing they were fighting: one vendor
called a behaviour by one name, another by a different name, and a
report about a real intrusion read like a story with no map
attached — gripping, and hard to act on. Which stage of an attack
was this alert? What would the attacker plausibly do *next*? Which
of our detections cover the stages we have not seen yet? Without a
map, those questions had no common answers.

The map came from MITRE, the non-profit research organisation that
also stands behind other shared security references. <mark>MITRE ATT&CK</mark>
— Adversarial Tactics, Techniques, and Common Knowledge — began in
2013, growing out of MITRE's work documenting how real adversaries
behaved against Windows enterprise networks, and it was released
publicly in 2015. Its structure is simple to state. An attack is
organised into <mark>tactics</mark> — the attacker's goals at each stage,
such as gaining initial access, moving sideways to other machines,
or stealing data out — and, under each tactic, <mark>techniques</mark>: the
concrete methods by which that goal is achieved, each with a
stable identifier, a description, and notes on how real groups have
used it and how defenders have detected it.

For the SOC, ATT&CK did three things at once. It gave alerts a
*location*: an alert is no longer just an alarm, it is evidence of
a technique at a stage, which tells the analyst what probably came
before and what may come next. It gave coverage a *shape*: a floor
can lay its detections over the map and see, honestly, which
techniques it would catch and which it would never see — the gaps
become a work list instead of a surprise. And it gave the whole
field one vocabulary: a technique identifier means the same thing
in a vendor report, a hunting hypothesis, and an escalation note,
on any continent. The present-day triage chapter uses ATT&CK
exactly this way — severity rests on observed behaviour mapped to
the framework, not on the alarming title of an alert.

> [!NOTE]
> ATT&CK describes behaviour, not blame. It catalogues what
> attackers *do*, drawn from recorded incidents; it does not, by
> itself, prove who did anything in your case. The map tells you
> where you are standing. The evidence in your case still has to
> carry the verdict.

## Threat hunting and detection engineering: the modern craft

> **The big idea:** The mature floor stopped waiting for alerts: hunters go looking for attackers the detections missed, and detection engineers treat every detection as a product that is written, tested, and improved like code.

The inventions so far share an assumption: defence is *reactive*.
A detection fires, an alert lands, a human judges. But every floor
eventually confronts the gap in that assumption — the attacker who
triggers nothing. Their behaviour matches no rule. Their tools are
the organisation's own, used with stolen credentials, in ways that
look like Tuesday. No alert arrives, and the queue — the whole
machinery of tiers and triage — has nothing to judge. The attack
sits in the estate for weeks or months; the interval between an
attacker's first access and their discovery is called <mark>dwell time</mark>,
and shrinking it is one of the field's standing measures of itself.

The proactive answer is <mark>threat hunting</mark>: a human-led search
through stored telemetry, driven by a <mark>hypothesis</mark> — a stated,
testable guess, usually drawn from ATT&CK: "if an attacker were
doing *this* technique here, the telemetry would show *that*; let
us look." A hunt is not an alert with ambition. It begins from
suspicion rather than notification, it expects most hypotheses to
come back empty, and a good empty result is still a result: it
bounds what the telemetry can see, and it often ends by exposing a
logging gap — a place where the estate is blind — which is a
finding in its own right. When a hunt succeeds, its product is not
only the intruder found; it is a new or improved detection, so the
next occurrence arrives as an alert instead of waiting for a
hunter's hunch.

That feedback loop is the second modern craft: <mark>detection
engineering</mark>. In the IDS era a rule was a line of text someone
wrote and a console loaded. In the modern floor a detection is
treated as a small piece of software with a life cycle: proposed
from a hunt, a report, or an incident; written against real
telemetry; tested against known-malicious and known-benign samples
so its fidelity is measured rather than hoped; deployed with an
owner and a review date; and tuned or retired as the estate
changes. Detection engineers are usually Tier 3 specialists, and
their work closes the loop this chapter has been tracing since
Snort: the quality of what Tier 1 judges tomorrow is decided by the
craft applied to detections today.

> [!IMPORTANT]
> Hunting and detection engineering are the same loop seen from two
> ends. The hunter finds what the detections missed; the engineer
> makes sure it is never missed the same way twice. A floor with
> alerts but no loop has machinery. A floor with the loop has a
> craft.

## Where it is heading: fewer, better alerts; detection as code

> **The big idea:** The direction of the whole story is one sentence long: machines fetch and assemble, detections are engineered and tested like software, and human judgement is spent only where judgement is what the case needs.

The arc of this chapter bends in one direction. The watchers of
the mainframe era had attention and almost no machinery. The
fatigue era had machinery and drowned the attention. Every serious
development since — endpoint recording, automation, the attacker's
map, hunting, detection engineering — is an attempt to reconcile
the two: to spend the scarce human judgement only on the cases
where judgement is the thing needed, and to make every alert that
reaches a human worth the reaching.

Two trends name the near future as the field itself describes it.
The first is **fewer, better alerts**: detections engineered for
fidelity, enriched automatically before they are seen, correlated
so that one incident arrives as one case rather than forty
fragments, and measured by their disposition record — how often
they were right, here, on this estate — rather than by their
volume. The second is <mark>detection as code</mark>: detections written,
reviewed, version-controlled, and tested in the same disciplined
way as software, so a floor's entire detection set can be inspected,
diffed, rolled back, and improved as one body of work. Around both
trends, machine assistance keeps absorbing the mechanical layers —
gathering, correlating, drafting — while the verdict, the
escalation, and the honest "we cannot tell from this evidence"
remain human signatures on human decisions.

```mermaid
flowchart LR
    A["Watchers: attention, no machinery"]
    B["Sensors and SIEM: machinery, drowning attention"]
    C["EDR, SOAR, ATT&CK: evidence and aim"]
    D["Engineering era: fewer, better alerts"]
    A --> B
    B --> C
    C --> D
```

Which returns us to the room. A modern SOC on an ordinary morning
is quieter than its legend: a queue worked in order, alerts arriving
pre-enriched, playbooks closing the proven-benign and surfacing
the strange, analysts testing two stories against the evidence and
writing down which one survived. The screens are still there. They
were never the point. The point is the pipeline of judgements the
room exists to protect — and you can watch it run, end to end, in
the chapter this history has been walking toward: the
[SOC alert triage walkthrough](../security-operations/alert-triage/soc-alert-triage-walkthrough.md)
shows one morning on today's floor, two alerts worked from claim to
disposition, exactly as the modern craft does it.

> [!TIP]
> Read the walkthrough with this history in your pocket. Every step
> in it is one of this chapter's inventions, still on duty: the
> queue is the tier model's front line, the enrichment is SOAR's
> homework, the severity rests on ATT&CK, and the insistence that an
> alert is a claim, not a verdict, is the fatigue crisis, remembered.

## The whole story on one page: the era table

> **The big idea:** Every era of the SOC bought a capability and paid for it — read the two columns together and you have the whole argument of this chapter.

| Era | What defenders gained | What it cost |
|---|---|---|
| Mainframe and NOC operations (before security) | The watch itself: shifts, floors, escalation habits | Watchers looked for failure, not for adversaries |
| CERT/CC, 1988 | Defence's first institution: coordination across organisations | Coordination is not detection — the local watch was still thin |
| IDS era, 1990s (Snort, 1998) | Sensors: known-bad patterns watched at machine speed | The alert is born — and with it, alert volume |
| SIM → SIEM, ~2005 | A memory: all logs in one place, searchable and correlatable | Volume at industrial scale; a memory is only as good as its feeds |
| The SOC and tiers, 2000s | A decision pipeline: tiers, queues, dispositions, handovers | Floors are expensive; attention stays the scarce resource |
| MSSPs, 2000s onward | Watching as a service: 24-hour coverage for smaller organisations | Context thins where the watching is outsourced |
| Alert fatigue, 2010s | A hard lesson: fidelity matters more than volume | Analyst burnout; real alerts buried in noise |
| EDR, ~2013 | The endpoint's own record: evidence attached to the alert | Another estate-wide agent to deploy, feed, and trust |
| SOAR, mid-2010s | Automation of the mechanical steps: playbooks and enrichment | A fast way to be wrong at scale, if verdicts are automated too |
| MITRE ATT&CK, begun 2013 | The attacker's map: shared tactics, techniques, and vocabulary | A map is not evidence — it locates a case, it does not decide it |
| Hunting and detection engineering, 2010s onward | The loop: proactive search feeding engineered, tested detections | The craft needs scarce senior people and honest measurement |

## Sources & references

> **The big idea:** Every dated claim in this chapter can be checked — coinages are flagged as attributions, and vendor histories are flagged as vendor sources.

- Carnegie Mellon University, Software Engineering Institute —
  *CERT/CC history and mission*: the founding of CERT/CC in 1988,
  after the Morris worm, as defence's first coordination centre:
  https://www.sei.cmu.edu/about/divisions/cert-division/
- MITRE — *MITRE ATT&CK® history and design*: ATT&CK's beginnings in
  2013 and public release, from the framework's own maintainers:
  https://attack.mitre.org/
- Dorothy E. Denning, "An Intrusion-Detection Model," *IEEE
  Transactions on Software Engineering*, 1987 — the founding model
  of intrusion detection research.
- Snort — *project history and documentation* (a vendor and project
  source, flagged as such): Snort's 1998 release by Martin Roesch
  and its rule-based design: https://www.snort.org/
- Gartner — the terms "SIEM," "ETDR/EDR," and "SOAR" are *commonly
  attributed* to Gartner analysts and publications (SIEM to Mark
  Nicolett and Amrit Williams, ~2005; ETDR to Anton Chuvakin,
  ~2013; SOAR as a category term from the mid-2010s). Gartner's own
  research is paywalled; these attributions are reported here as
  attributions, not as independently verified coinages.
- NIST SP 800-61, *Computer Security Incident Handling Guide* — the
  incident-handling framing that SOC escalation feeds into:
  https://csrc.nist.gov/pubs/sp/800/61/r2/upd1
- Muse-Red, *SOC Alert Triage & Escalation* skill — the modern
  vocabulary of this chapter (alert, fidelity, disposition,
  escalation) in its operational form:
  `Arsenal/security-operations/soc-alert-triage/SKILL.md`
- Muse-Red, *SIEM & Log Analysis* skill — the present-day craft of
  querying the SIEM's memory:
  `Arsenal/security-operations/siem-log-analysis/SKILL.md`

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
