# How the Professions Split: From Phreaks and Hobbyists to Red, Blue, and Purple Teams

*You are here: Library ▸ History — up to the [History wing index](README.md) · back to the [Library front door](../README.md)*

**Level:** <kbd>Start here</kbd> — written for a reader with no security background at all.

```mermaid
flowchart LR
    A["Library"]
    B["History wing"]
    C["How the Professions Split"]
    A --> B
    B --> C
```

Today, security work arrives pre-sorted into coloured professions.
Red teams attack, with permission, so that weaknesses are found by
friends first. Blue teams defend: they watch, detect, and respond.
Purple teams exist to make the first two work as one. Job adverts,
conference tracks, training courses, and entire companies are
organised around those colours, and it is easy to assume the
professions were always there, designed in advance by someone
sensible.

They were not. Every one of those professions is a reaction — to an
incident, an argument, a law, or a tool — and the people who filled
them all drank from the same well: the phreaks who explored the
telephone network, the hobbyists who explored early computers, and
the administrators who explored their own machines a little too
well. This chapter tells that story in order, with dates, and with
the sources named at the end so you can check every date yourself.
It teaches no technique. It teaches where the people who practise
the techniques came from — because you cannot understand what a
red team is until you know why nobody needed one in 1985, and
everybody needed one by 2005.

**Before you start:** Read the trunk first if you can. Chapter 00,
[About This Library](../00-about-this-library.md), explains what
this whole collection is, and chapter 03,
[How Security Work Is Framed](../03-foundations-how-security-work-is-framed.md),
teaches the frame this chapter ends inside: permission,
<mark>authorization</mark>, scope, and honest reporting. Nothing else is
assumed. Every technical word in this chapter is explained in plain
words at first use, and every date is a date you can verify against
the sources listed at the end.

**Where this leads:** Forward, to the living descendants of this
story. The blue profession this chapter watches being born now
lives in the [Security Operations branch](../security-operations/README.md),
and the purple profession — still the youngest — is on the map in
the [Library front door](../README.md)'s build-out plan, under the
purple-team branch. This chapter is the past tense of both.

> [!NOTE]
> **At a glance:** One pool of curious people — phreaks, hobbyists, administrators — split into professions over about forty years.
> The split was driven by events, not by design: the 1988 Morris worm created organised defence (CERT/CC), the 1995 SATAN release forced the argument about attacker tools into the open, Snort (1998) gave defenders a craft of their own, the 2000s built the SOC and the compliance era around them, MITRE ATT&CK (begun 2013) gave both sides one vocabulary, and purple teaming (named in the 2010s) deliberately merged what had split.
> Underneath every step sits the same line this Library teaches in trunk chapter 03: the skills never changed sides — the authorization did.

> [!NOTE]
> **How dates and attribution are handled in this wing:** History is
> where a teaching library can most easily lie by accident, so this
> wing follows a rule: every dated claim in this chapter rests on a
> source listed under Sources & references, and you are invited to
> check it. Where the record is genuinely fuzzy — a term whose
> coiner is disputed, a figure that was only ever an estimate —
> the chapter says so in the open, in the text, rather than
> printing a confident date it cannot defend. A date you will meet
> in many retellings but cannot trace to a solid source is marked
> as exactly that. If a future reader finds a better source, the
> chapter should change; that is what sources are for.

## The whole road, in one picture

> **The big idea:** Read the timeline first and the professions stop looking designed — each one is visibly a reaction to the moment just before it.

Before the detail, the whole road on one page. Notice its shape:
first there are only explorers. Then something breaks badly enough
that defence has to organise itself. Then the tools argument
arrives, then defence gets its own instruments, then the watching
becomes a room and a rota, then both sides finally get a shared
dictionary, and only at the very end does anyone think to merge
the two professions back together on purpose.

```mermaid
flowchart LR
    A["1970s and 1980s - phreaks and hobbyists"]
    B["1988 - the Morris worm and CERT CC"]
    C["1990s - tiger teams, SATAN, firewalls"]
    D["1998 - Snort and the IDS era"]
    E["2000s - the SOC and compliance era"]
    F["2013 - one shared vocabulary"]
    G["2010s - purple teaming is named"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

And here is the same road as a table of dated landmarks. Every row
of this table is expanded in the sections that follow, and every
date in it is carried by the sources at the end of the chapter.

| Year | What happened | Why it mattered |
|---|---|---|
| 1971 | An *Esquire* article, "Secrets of the Little Blue Box," brings phone phreaking to a mass audience | Exploring a network becomes a public subculture, not a private hobby |
| 1984 | *2600: The Hacker Quarterly* is founded | The explorer community gets a permanent meeting place in print |
| 1988 | The Morris worm spreads across the early internet (2 November); DARPA founds CERT/CC at Carnegie Mellon the same month | Defence becomes an organised, funded institution |
| 1994 | Check Point releases FireWall-1 | The firewall becomes a standard commercial product |
| 1995 | SATAN is released (5 April); Netscape announces its Bugs Bounty the same year | The dual-use tool argument goes public; finding flaws becomes something a company will pay strangers for |
| 1998 | Martin Roesch releases Snort | Defenders get an open instrument of their own to build a craft around |
| 2001 | Roesch founds Sourcefire around Snort | Detection is now also a business |
| 2002 | The Sarbanes-Oxley Act becomes US law | Security failures become a board-level, audited problem |
| 2004 | PCI DSS 1.0 is published (December) | Card-handling organisations must meet written security requirements |
| 2005 | Gartner analysts are credited with coining the term SIEM | The SOC's central tool gets its lasting name |
| 2012 | HackerOne is founded | Bug bounties become a platform profession anyone can join |
| 2013 | MITRE begins the work that becomes ATT&CK | Attack and defence start to share one vocabulary |
| 2015 | ATT&CK is released publicly | The shared vocabulary becomes available to everyone |
| 2010s | "Purple team" circulates as the name for deliberately merged red-blue work | The split is answered with a designed merger |

One caution about the table before you lean on it: a timeline makes
history look tidier than it was. These professions overlapped,
argued, and borrowed from each other the whole way through, and
several rows — the SIEM coinage, the purple name — are attributions
the field repeats more confidently than the surviving record quite
supports. The sections below flag each of those cases where they
occur. The dates in the left-hand column are the dates the listed
sources support, and where a source supports only a year, the
table prints only a year.

## Before the professions: phreaks and hobbyists

> **The big idea:** The first security community was not a profession at all — it was people exploring the telephone network and early computers because the systems were there and nobody had told them not to look.

Start with the telephone network, because that is where the
culture starts. In the 1960s and 1970s the phone system was the
largest machine on Earth: a continent-spanning network of switches
that talked to each other using tones — audible beeps sent down the
same wires as voices. A long-distance call was expensive, and the
network's own control signals were, to a curious ear, just sounds
that could be copied.

<mark>Phreaking</mark> — phone phreaking, the word built from "phone" and
"freak" — was the exploration of that system: learning its tones,
its routing, its undocumented corners, and yes, often using that
knowledge to place calls without paying. The phreaks built or
imitated devices called blue boxes that generated the network's
control tones, and they traded what they learned the way hobbyists
always have: in person, in newsletters, and later on bulletin
boards. The wider public met the subculture in October 1971, when
*Esquire* magazine published Ron Rosenbaum's article "Secrets of
the Little Blue Box," which described the phreaks — among them a
figure known as Captain Crunch, later identified as John Draper —
to a mass readership. The famous detail from that world, the toy
whistle from a cereal box that happened to produce the network's
key tone, is one of the most repeated stories in security history;
it is also, unusually for a legend, substantially the story Draper
himself and contemporary reporting told.

Meanwhile, on university campuses, a parallel culture was forming
around computers, and it had its own word for itself. A
<mark>hacker</mark>, in that original sense, was not a criminal and not
even necessarily a security person: it was someone who explored a
system playfully and deeply, who prized understanding how things
worked over using them as intended, and who shared what they
found. The word carried pride. Through the 1980s the two cultures
— phreaks and computer hobbyists — merged into one loose scene:
bulletin board systems (computers you dialled into, to leave
messages and files for other callers), meetings, and magazines.
*2600: The Hacker Quarterly*, founded in 1984, gave that scene a
durable printed home that it still has.

Hold on to two facts from this era, because the rest of the chapter
is what happened to them. First: the skills were born as
exploration — understanding a system better than its operators did
was the entire point, and it was a game before it was anything
else. Second: there was, as yet, no line. Nobody had invented the
job of doing this with permission, because almost nobody had
imagined doing it as a job at all. The law, the professions, and
the line itself all had to be invented later — mostly in reaction
to things going wrong.

```diff
- Hackers were always criminals
+ The same skills, split by authorization — exploration came first, the line was drawn later
```

> [!TIP]
> When you meet the word "hacker" in this chapter, read it in its
> period sense. In the 1970s and 1980s it mostly named the explorer
> above. The criminal meaning took over the newspapers later, and
> the argument about which meaning the word should carry has never
> entirely ended — one reason this Library prefers precise words:
> attacker, tester, defender, researcher.

## 1988: the Morris worm, and defence becomes an institution

> **The big idea:** The Morris worm did not just damage machines — it proved that an unorganised internet had no one whose job it was to respond, and within weeks, responding became somebody's job.

On 2 November 1988, a program was released onto the early internet
from a computer at the Massachusetts Institute of Technology. Its
author was Robert Tappan Morris, a graduate student at Cornell
University. The program was a <mark>worm</mark>: a piece of software that
copies itself from machine to machine across a network, without
needing a person to carry it. Morris later said he had meant it to
measure the size of the internet. Whatever the intention, the worm
spread far faster than intended — a flaw in its self-limiting logic
meant machines were reinfected again and again until they ground
to a halt under the load.

How much of the internet did it stop? Contemporary estimates most
often put the figure at roughly 6,000 machines — on the order of a
tenth of the internet as it existed then. Treat that number the
way this wing treats all such numbers: as the estimate the
contemporary record supports, not as a counted fact. The internet
of 1988 was small enough that a tenth of it could be one student's
program; it was also important enough — universities, laboratories,
military-linked research networks — that its partial collapse was
a national news event and a federal case. Morris became the first
person convicted under the US Computer Fraud and Abuse Act of
1986, receiving probation, community service, and a fine.

The lasting consequence was institutional. In the days after the
worm, it became obvious that when something went wrong across the
whole network, there was no one to call: no coordination point, no
standing team, no shared picture of the incident. The US Defense
Advanced Research Projects Agency — DARPA, the research-funding
agency that had funded much of the early internet — moved within
the month. In November 1988 it established the Computer Emergency
Response Team Coordination Center, <mark>CERT/CC</mark>, at the Software
Engineering Institute of Carnegie Mellon University in Pittsburgh.
CERT/CC's job was exactly the missing piece: receive reports of
incidents, coordinate the response across organisations, study how
attacks worked, and tell the world what it learned.

That founding matters more than the worm itself. Before November
1988, "defence" was something each system administrator did alone,
at their own machine, as a side duty. After it, defence had an
institution, a budget line, a telephone number, and the beginnings
of a profession. The first great split in the field is not between
attackers and defenders as people — it is between the era when
responding was nobody's job and the era when it was. Almost
everything in the blue profession descends, organisationally, from
that November.

> [!IMPORTANT]
> The pattern set in 1988 repeats for the rest of the chapter:
> a damaging event happens, the response reveals a missing
> institution, and the institution becomes a profession. Watch for
> it — the SOC, the bounty platforms, and the purple team all
> arrive the same way.

## Tiger teams: a military phrase changes jobs

> **The big idea:** Long before "red team" was a job title, militaries were already paying trusted insiders to defeat their own defences — computing inherited the practice, and the name, wholesale.

The idea of hiring your own people to attack you did not begin
with computers. Militaries had long run exercises in which one
force plays the enemy, so that the defending force can discover —
in rehearsal, cheaply — what an actual enemy would discover in
earnest. A <mark>tiger team</mark> was one name for a particular version of
this: a small, trusted group tasked with testing a system's
security by genuinely trying to defeat it — probing fences, guards,
procedures, and locks at military and government installations,
and reporting exactly how they got in, or exactly why they could
not.

The honest caveat, in this wing's style: the phrase's precise
first use is hard to pin down. It circulated in US military and
intelligence contexts in the middle decades of the twentieth
century. What is solidly documented is the migration: by the time
computer security needed a word for "our own people, attacking our
own systems, on purpose and with permission," the military's word
was already waiting, and through the 1980s and 1990s government
and contractor teams assessing computer systems were described in
print as tiger teams doing exactly that.

The migration carried more than a name. It carried a doctrine that
computing would otherwise have had to invent from scratch:

- **The attackers are insiders by arrangement.** Their loyalty is
  not in question; their mission is the system's improvement.
- **Success is measured in truth, not in victory.** A tiger team
  that gets in and reports precisely how has done its job. One
  that performs impressiveness has not.
- **The result is a report to the owner,** who decides what to
  fix. The team does not grade itself.

When, much later, the corporate world settled on calling these
people the <mark>red team</mark> — borrowing the military exercise
convention in which the friendly force is blue and the opposing
force is red — it was renaming this practice, not inventing it.
Keep that in mind when the colours arrive in force below: red was
a job long before it was a colour.
> [!NOTE]
> On the tiger team origin: this chapter deliberately does not
> print a sentence of the form "the term was coined in year X by
> person Y," because the surviving sources do not support one.
> Retellings that offer a precise coinage are usually repeating
> each other. The migration itself — military usage first,
> computing usage after — is the claim the record does support,
> and it is the only claim this section makes.

## 1995: SATAN, and the argument over attacker's tools

> **The big idea:** SATAN was a modest network-checking program, but its release in April 1995 forced the field's deepest argument into public: is a tool that shows an owner their weaknesses a repair kit, or a burglary kit?

By the early 1990s, networks had grown past the point where an
administrator could check every machine by hand. What an owner
wanted was a program that would walk the network the way an
attacker would — probing each machine for the well-known weaknesses
of the day — and hand back a list of what to fix. What changed in
1995 was that two respected figures built such a tool properly,
named it provocatively, and gave it to everyone.

The tool was SATAN, the Security Administrator Tool for Analyzing
Networks, written by Dan Farmer and Wietse Venema and released on
5 April 1995. SATAN checked a network's machines for a catalogue
of known problems and reported them to the owner in a form an
owner could act on. By design, it did exactly what an attacker
preparing to strike would do first — because that was the point.
You cannot fix the doors an attacker will try until you have
tried them yourself.

The reaction is why SATAN is in this chapter. Parts of the press
and parts of the industry treated the release as arming every
vandal on the young internet: here, free of charge, was the
reconnaissance phase of an attack, gift-wrapped. Contemporary
reporting recorded the strain the release placed on Farmer's
position at his employer, Silicon Graphics. Other administrators
defended the release on the ground that attackers already had such
tools, or could write them — the only people reliably *without*
them were the defenders SATAN was built for. That argument, in
1995, was new as a public controversy. It has never actually
ended: it is the <mark>dual-use</mark> argument, the recognition that a
security tool's knowledge cuts in both directions and only the
hands and the permission differ.

For the professions, the significance is this. SATAN made
"attacker tools for defenders" a position a person could hold,
defend, and build a career on — in the open, under their own name.
The service of checking a network by simulating its attacker,
which the tiger teams had practised quietly inside governments,
now had a public philosophy and a free flagship tool. The
<mark>penetration test</mark> — an authorised, scoped, reported exercise
in which testers attack a system the way a real adversary would,
so the owner can fix what they find — could grow from a military
habit into a civilian profession, and in the decade after SATAN,
it did.

> [!TIP]
> You will meet the SATAN argument again in modern dress roughly
> once a year: a scanner, an exploit framework, a research release,
> each met by the same two positions from 1995. When you do, notice
> that both positions are really claims about the authorization
> line — who may hold the tool, against whose systems, with whose
> permission — which is why trunk chapter 03, not any tool debate,
> is where this Library settles the question.

## The 1990s: firewalls, and testing becomes a service

> **The big idea:** The decade that connected companies to the internet also made security purchasable — first as a box that guarded the door, then as a service that tested the whole building.

The commercial internet arrived in the 1990s, and with it a new
fear in a new place: the boardroom. A company connecting its
internal network to the public internet was, in effect, building a
door in a wall that had never needed one, and the first product
category sold to guard that door was the <mark>firewall</mark>: a system
placed at the boundary that inspects traffic crossing it and
enforces rules about what may pass. Firewall ideas had circulated
in research and in early commercial gateways since the late 1980s,
but the product that defined the category for the market was Check
Point's FireWall-1, released in 1994 — a commercial success that
taught a generation of managers that network security was something
you bought, installed, and pointed at.

A firewall, though, only guards the boundary it is told about. It
says nothing about the weaknesses behind the boundary, and nothing
about whether its own rules are the right ones. That gap is where
the second 1990s product grew: the authorised break-in, sold as a
service. Through the middle of the decade, security consultancies
and the security arms of large accounting and technology firms
began offering penetration testing commercially — tiger-team work,
productised: a contract, a defined scope, a team that attacks, a
report that grades what they found. Specialist firms founded in
this period built their entire business on testing and assessment,
and the large professional-services firms built security practices
alongside their audit work, where the testing could be sold next
to the compliance questions their clients were already asking.

Two quiet consequences matter for our story. First, the customer
changed: the buyer of security work was increasingly not a fellow
explorer but a manager with a budget and a worry — which meant the
work had to be explainable, scoped, and reportable to survive. The
reporting discipline this Library treats as the heart of the craft
was, in large part, a commercial invention of this decade: a test
you sell must end in a document a non-specialist can act on.
Second, the defender's side was still mostly a person, not a
department: the system administrator, with a firewall to tend.
Defence as a *team with its own instruments* needed one more
invention, and it arrived in 1998.

```diff
- Defence organised itself first, and attackers followed
+ Attacking was organised first — defence built its institutions in reply, one incident at a time
```

## 1998: Snort, and the defenders get a craft of their own

> **The big idea:** Snort gave defenders what SATAN had given testers — an instrument of their own — and around it grew the watching, rule-writing craft that became the blue team's daily work.

If a firewall is a guard at the door, an
<mark>intrusion detection system</mark> — an IDS — is the watcher of the
corridors: a system that observes network traffic (or activity on
a machine) and raises an alert when it sees something that matches
the shape of an attack or breaks a rule of normal behaviour. The
idea was not new in 1998. Research into intrusion detection ran
through the 1980s — James Anderson's 1980 report for the US Air
Force sketched the concept, and Dorothy Denning's 1987 paper gave
it its classic model. Government and research systems existed.
What the field lacked was an instrument ordinary defenders could
obtain, run, adapt, and learn from.

In 1998, Martin Roesch released Snort: a lightweight,
open-source intrusion detection system that inspected network
traffic against a set of written rules — <mark>signatures</mark>, in the
trade's word: descriptions of the patterns a given attack leaves
in traffic, against which live traffic is matched. Snort could be
run by any administrator, its rules could be read and written by
anyone, and a community formed that wrote, shared, and argued
about those rules. In 2001 Roesch founded Sourcefire, a company
built around Snort, giving the open project a commercial engine
room; the community rule-writing continued around it.

The professional significance is easy to miss if you watch only
the technology. Before Snort, the tester's side had the visible
craft: the tools, the techniques, the dramatic narrative of the
break-in. The defender's side had administration. Snort — and the
IDS era it came to symbolise — gave defence a craft with its own
skills: choosing where to watch, writing a signature tight enough
to catch an attack without drowning the watchers in false alarms,
reading traffic the way a tracker reads ground. A generation of
defenders learned their trade as rule-writers and traffic-readers.
When, in the next decade, those watchers were gathered into a room
and given a name, the craft they brought with them was this one.

> [!NOTE]
> Snort's 1998 release date and Roesch's authorship are documented
> in the project's own history and in Sourcefire's company record,
> both listed below. The claim this section makes for Snort is a
> claim about what it *symbolises* — the IDS era had many systems,
> commercial and research alike — and the chapter marks it as
> interpretation, not as a date.

## The 2000s: the SOC, and the compliance era

> **The big idea:** In the 2000s the watchers got a room, a rota, and a second master — the auditor — and defending became an organisational function with shifts, queues, and law behind it.

Gather the IDS watchers of the previous section, multiply the
machines they watch by an entire company, add every other source
of security signals — firewalls, servers, login records, antivirus
— and a problem of scale appears. No single administrator can read
that river. The 2000s answer was organisational: the
<mark>security operations center</mark>, the SOC — a dedicated team,
working in shifts around the clock, whose whole job is to receive
the signals, decide which ones matter, respond to the real
incidents, and keep the written record. The military had run
operations centres of this shape for decades; the corporate SOC is
that shape, staffed by the blue profession the IDS era trained.

The SOC's central instrument got its name in this period too. A
<mark>SIEM</mark> — security information and event management — is the
system that collects the logs from everywhere, correlates them
(matching a login failure here with a strange connection there),
and presents the watchers with a queue of alerts worth their
attention. The term itself is credited to Gartner analysts Mark
Nicolett and Amrit Williams, in 2005 — an attribution the industry
repeats consistently, though like many coinages it is a credit,
not a patent; this wing records it as the field's standard
attribution rather than a provable first utterance.
What truly made the SOC era, though, was not the tooling. It was
<mark>compliance</mark>: written security requirements, imposed from
outside the security team, with audits and penalties behind them.
The Sarbanes-Oxley Act of 2002, passed in the United States after
the great accounting scandals, made the integrity of financial
systems a legal duty of company leadership — and the computers
holding the numbers came with it. The Payment Card Industry Data
Security Standard, PCI DSS 1.0, published in December 2004 by the
card brands, required every organisation handling payment cards
to meet a detailed list of security requirements and to prove it
in assessments. Other regimes followed in other sectors and
countries. The effect on the professions was enormous and double:

- **Defence got budget and headcount.** A requirement with an
  audit behind it is the most reliable funding argument a security
  team has ever had. SOCs multiplied because compliance, as much
  as fear, paid for them.
- **Testing got a calendar.** Requirements that demanded regular
  testing turned the penetration test from an occasional purchase
  into a recurring engagement — the red profession's steadiest
  work was, in part, created by the blue profession's rulebook.
- **The colours settled.** It is in this era of exercises,
  audits, and operations centres that <mark>blue team</mark> for the
  defenders and red team for the authorised attackers became the
  field's everyday vocabulary, borrowed from the military exercise
  convention described earlier: blue, the friendly force; red,
  the force playing the enemy.

```mermaid
graph TD
    A["One pool of skills - exploring, testing, watching"]
    A --> B["Authorized attackers - the red profession"]
    A --> C["Defenders and watchers - the blue profession"]
    B --> D["Tiger teams, then penetration testing services"]
    C --> E["CERT CC, then IDS craft, then the SOC"]
    D --> F["Both sides report to the same owner"]
    E --> F
```

> [!IMPORTANT]
> Notice what compliance did to the split: it did not create the
> professions, but it *employed* them. After the early 2000s, red
> and blue are no longer just descriptions of what someone does —
> they are budget lines, job families, and audit findings. A split
> that began as culture ends the decade as an org chart.

## 2013: ATT&CK gives both sides one vocabulary

> **The big idea:** Adversaries and defenders had spent decades describing the same fight in incompatible words; MITRE ATT&CK, begun in 2013, gave the whole field one shared, public vocabulary of how attacks actually proceed.

By the 2010s the field had a translation problem. A red team would
report that it had "gained initial access via a phish, executed a
payload, and persisted"; a blue team would record alerts in the
vocabulary of its own tools; a manager reading both could not
easily tell whether the second team would even have *seen* the
first team's attack, because the two accounts of the same events
were written in different languages. Comparing an attack with a
defence — the most basic question in the discipline — required
translation every single time.

The answer came from MITRE, the non-profit research corporation
that also stands behind several of the field's other shared
references. In 2013, MITRE researchers began work on a structured
knowledge base of adversary behaviour: not a list of tools or of
malware, but of *behaviour* — the <mark>tactics</mark> an attacker is
trying to achieve at each stage of an intrusion (getting in,
staying in, spreading, taking what they came for) and the
<mark>techniques</mark>, the concrete ways real attackers had been
observed achieving each tactic in real incidents. The result,
<mark>ATT&CK</mark> — Adversarial Tactics, Techniques, and Common
Knowledge — was released to the public in 2015 and has been
maintained and expanded in the open ever since.

For this chapter's story, ATT&CK is the moment the two professions
formally acquire a shared map of the territory they contest:

- A red team can plan an emulation in ATT&CK's terms: these
  tactics, these techniques, in this order — a faithful rehearsal
  of a named adversary rather than an improvised break-in.
- A blue team can plot its coverage on the same map: for each
  technique, would we see it? Our gaps stop being suspicions and
  become visible empty cells.
- Both can finally hold the translation-free conversation: the
  exercise and the defence are scored against one grid, and the
  score belongs to the owner of the system, not to either team.

That shared grid is also what the next development grows from:
two professions with one vocabulary can plan a single exercise
together and grade it jointly. Within a few years, that is exactly
what the field started doing — and gave it a colour of its own.

> [!NOTE]
> On the ATT&CK dates: MITRE's own history of the framework dates
> the start of the work to 2013 and the first public release to
> 2015. Retellings that give a single "launch year" are usually
> citing one or the other. This chapter prints both, because both
> are the kind of true that matters here: 2013 is when the
> professions' shared vocabulary began; 2015 is when everyone
> else could start using it.

## Bug bounties: the finder becomes a profession anyone can enter

> **The big idea:** Bug bounties took the oldest fact in this chapter — that skilled explorers exist everywhere — and built a standing, lawful doorway through which any of them can be paid to find a flaw.

Every profession so far was hired in the ordinary way: a salary,
a contract, a consultancy. But the explorer culture never fitted
neatly into employment. Skilled finders existed far outside the
companies whose systems needed finding in, and for most of the
story a stranger who found a flaw in your system had no clean way
to tell you, and certainly no way to be paid. The
<mark>bug bounty</mark> changed that: a standing public offer by a system
owner — find a flaw in these named systems, report it to us
privately and by these rules, and we will pay you for valid
reports. The finder needs no job application. The doorway is the
programme itself.

The idea is older than the platforms. In 1995 — the same year as
SATAN — Netscape, maker of the dominant web browser, announced a
Bugs Bounty for its Navigator software: cash rewards for users who
reported significant security bugs. It is the example most often
cited as the first modern bug bounty, and the citation is fair:
the shape — public invitation, named product, paid reports — is
already complete. Through the 2000s a handful of other technology
companies ran their own programmes, each on its own website, each
with its own rules.

What turned a scattering of programmes into a profession was the
platform era. HackerOne, founded in 2012 by security researchers
with experience of the programmes at large technology companies,
built the standing marketplace: companies publish programmes with
their scope and rules; researchers — anyone, anywhere, who can
find real flaws — report through the platform, which handles
triage, communication, and payment. Bugcrowd, founded the same
year, built a similar doorway. Around the platforms grew the
craft's supporting norms, above all <mark>coordinated disclosure</mark>:
the finder reports privately first, the owner gets a fair period
to fix the flaw, and publication follows the agreed rules rather
than the finder's impatience.

Stand back and see what the bounty did to this chapter's map. The
professions had split by employer and by function: red salaried,
blue salaried, testers contracted. The bounty added a profession
defined by neither — defined purely by the act of finding, under a
published authorization, open to the same explorer temperament
that started the whole story with blue boxes and bulletin boards.
The phreaks' great-grandchildren can now be paid by the owners of
the systems they explore. That sentence would have been
incomprehensible in 1975, arguable in 1995, and is a career path
today.
> [!TIP]
> The bounty is also the cleanest modern proof of this chapter's
> closing argument. The same person, with the same skills, finding
> the same flaw, is a criminal, a nuisance, or a paid professional
> depending entirely on whether a published programme authorized
> the finding. The skill never moved. The line did.

## The 2010s: purple teaming, the deliberate merger

> **The big idea:** Purple teaming is the field noticing its own history — that red and blue were one culture, split by events — and deliberately rejoining them inside a single, jointly planned exercise.

Once red and blue existed as separate professions, a failure mode
appeared that neither could fix alone. The red team would run its
exercise, deliver a devastating report, and leave; the blue team,
which had not known the exercise's timing or methods, would read
about attacks it might have caught with warning. The findings
would be argued over, and the same exercise a year later would
find many of the same doors open. Each side was doing its own job
well. The *system* of the two jobs was failing: knowledge was
generated on one side and expired before it became improvement on
the other.

The <mark>purple team</mark> is the answer the 2010s produced. In a
purple exercise, red and blue plan together from the start: the
attack is chosen openly — often a specific adversary's known
behaviour, described in ATT&CK's shared vocabulary — executed in
view of the defenders, paused and replayed where a detection
almost fired, and graded jointly, technique by technique, against
the question the owner actually cares about: *if this attack came
for real, what would we see, what would we stop, and how fast?*
Purple, in other words, is not a third profession standing beside
the other two. It is a way of working that treats the two
professions as one team with two specialisms — which, this chapter
has argued, is what they were before history pulled them apart.

```mermaid
flowchart LR
    A["Red team - attacks, with permission"]
    B["Blue team - watches and responds"]
    C["One exercise, planned together"]
    D["Detection measured, gaps fixed, exercise repeated"]
    A --> C
    B --> C
    C --> D
    D --> C
```

```diff
- Purple team is a third team you hire separately
+ Purple is red and blue running one exercise together — a merger of work, not a new silo
```

A word of this wing's customary honesty about the name. "Purple
team" circulated through the field in the early-to-mid 2010s, and
the security writer Daniel Miessler's essays of that period are
among the sources most often credited with popularising the
concept. But the colour metaphor follows so obviously from
red-plus-blue that several corners of the field arrived at it
independently, and a single provable coiner is unlikely to exist.
This chapter therefore dates the *concept's circulation* to the
2010s and declines to print a coinage date — the honest form of a
claim whose evidence is a chorus rather than a document.

> [!NOTE]
> That restraint is deliberate, and it is the wing's method in
> miniature. Where this chapter could name a founder, it named
> one: Roesch and Snort, Farmer and Venema and SATAN, Morris and
> the worm. Where the record is a chorus — tiger teams, SIEM,
> purple — the chapter says "chorus." A history that grades its
> own certainty is slower to write and safer to stand on.

## What the split was actually about

> **The big idea:** The professions never split over skill, talent, or character — they split over which side of the authorization line the same skills were standing on, and every institution in this chapter is a machine for drawing that line.

End where trunk chapter 03 begins. Look back down the timeline
and notice what is *not* in it: there is no decade in which the
attackers were one kind of human and the defenders another. The
phreaks became, variously, engineers, consultants, founders, and
defendants. The tiger teams were defenders who attacked. SATAN was
an administrator's tool built from an attacker's method. The
bounty platforms employ the explorer temperament on the owner's
behalf. At every step, the hands and the skills are the same
hands and the same skills. What changes, step by step, is the
structure around them:

- **1988** gives defence an institution — someone whose job the
  response is.
- **1995** gives the dual-use argument its public form — the
  recognition that tools are neutral and hands are not.
- **1998** gives defence a craft — watching as a skilled trade,
  not an afterthought.
- **The 2000s** give both sides employers, budgets, and a rulebook
  — the split becomes an org chart.
- **2013** gives both sides one language — the split becomes
  bridgeable.
- **The 2010s** build the bridge — purple, the merger on purpose.

And underneath the whole sequence, doing the real work, is the
single distinction chapter 03 teaches as the frame of all security
work: <mark>authorization</mark>. The explorer without permission, the
tester with a signed scope, the bounty hunter inside a published
programme, the tiger team inside its orders — the techniques in
their hands may be identical, keystroke for keystroke. The
profession each one belongs to is decided entirely by which side
of the line the permission puts them on. The colours are new. The
line is the oldest thing in the field.

**The full reference:** History has no `Arsenal/` counterpart, so
this chapter's "full reference" is its living descendants. The
blue profession's modern home is the
[Security Operations branch index](../security-operations/README.md),
whose alert-triage twig shows the SOC craft as it is practised
now; the purple profession's planned branch — adversary emulation
and purple-team operations — is enumerated in the
[Library front door](../README.md)'s build-out plan; and the frame
every profession in this chapter stands inside is taught in full
in [How Security Work Is Framed](../03-foundations-how-security-work-is-framed.md).

> [!IMPORTANT]
> If you remember one sentence from this chapter, make it the one
> the whole Library is built on: technique knowledge is neutral;
> authorization is not. The professions split along that line, and
> every honest practitioner in this history — phreak, tiger,
> tester, watcher, finder — is defined by standing on the
> permitted side of it.

## Sources & references

> **The big idea:** Every date in this chapter stands on one of these — check them; that is what they are listed for.

- Carnegie Mellon University, Software Engineering Institute,
  *CERT/CC history* — the founding of CERT/CC by DARPA in
  November 1988 at the SEI, and its coordination mission:
  https://www.sei.cmu.edu/about/divisions/cert-division/
- Eugene H. Spafford, *The Internet Worm Program: An Analysis*
  (Purdue, 1988) and *The Internet Worm Incident* (1989) — the
  standard contemporary accounts of the Morris worm.
- Ron Rosenbaum, "Secrets of the Little Blue Box," *Esquire*,
  October 1971 — phreaking and John Draper, for a mass audience.
- Dan Farmer and Wietse Venema, *SATAN* — the tool's own
  documentation and release record (5 April 1995), and the
  authors' earlier published work on network checking tools.
- Sourcefire and the Snort project, *Snort history and project
  documentation* — Roesch's 1998 release of Snort and the 2001
  founding of Sourcefire: https://www.snort.org/
- James P. Anderson, *Computer Security Threat Monitoring and
  Surveillance* (1980), and Dorothy E. Denning, "An
  Intrusion-Detection Model," *IEEE Transactions on Software
  Engineering* (1987) — the founding IDS research literature.
- MITRE, *MITRE ATT&CK®* and its published history — begun at
  MITRE in 2013, publicly released in 2015:
  https://attack.mitre.org/
- Netscape Communications, *Netscape Bugs Bounty* announcement
  (1995), as reported contemporaneously.
- HackerOne, *company history* — its 2012 founding:
  https://www.hackerone.com/
- PCI Security Standards Council, *PCI DSS v1.0* (December 2004).
- United States Congress, *Sarbanes-Oxley Act of 2002*.
- Check Point Software Technologies, *company history* — the
  1994 release of FireWall-1.
- Daniel Miessler, essays on purple teaming (2010s) — cited for
  the concept's circulation, not for a coinage date, which this
  chapter does not assert.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
