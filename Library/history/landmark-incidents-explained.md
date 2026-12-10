# Landmark Incidents, Explained: The Breaches That Taught the Field
*You are here: History wing — back to the [History wing index](README.md) · [Library front door](../README.md)*
**Level:** <kbd>Start here</kbd> — written for a reader with no security background at all.

```mermaid
flowchart LR
    A["Library"]
    B["History wing"]
    C["Chapter: Landmark Incidents, Explained"]
    A --> B
    B --> C
```

Security did not grow in a classroom. It grew in public, painfully,
one incident at a time — a worm that shut down a young internet, a
love letter that emptied inboxes worldwide, a hospital system that
stopped mid-shift. Each lesson in this Library's trunk chapters —
patch quickly, distrust the inbox, know what you own, verify your
suppliers anyway — was paid for by one of the stories below.

This chapter tells ten of those stories, in order, in plain words.
Every incident is dated. Every mechanism is described only as far
as solid public sources support. And every claim about *who did
it* is stated the way honest reporting states it: as an
attribution, made by a named party, on stated evidence — never as
a fact this chapter can hand you directly.

**Before you start:** Two trunk chapters make this one easier.
[How the Web Works](../01-foundations-how-the-web-works.md) explains
the everyday machinery — networks, servers, email — that these
incidents ran on. [How Security Work Is
Framed](../03-foundations-how-security-work-is-framed.md) explains
the evidence and attribution honesty this chapter practises: claims
are only as good as the proof behind them. Neither is required;
every term used here is explained at first use.

> [!NOTE]
> **At a glance:** Ten incidents, 1988–2021, each told the same way — what happened, how it worked in plain words, what the field changed afterwards.
> The recurring lessons are few and stubborn: <mark>patching</mark> speed, <mark>third-party risk</mark>, knowing your <mark>inventory</mark>, working <mark>backups</mark>, and humility about <mark>attribution</mark>.
> Read the timeline table first if you want the whole arc in two minutes; read the sections for the stories themselves.

> [!NOTE]
> **On attribution honesty:** When this chapter says an incident was
> "attributed to" a government or a group, it means a named
> organisation — an FBI statement, a government advisory, a vendor's
> published research — made that claim, on evidence it described.
> Attribution is an assessment, not a photograph. Assessments can be
> strong, widely shared, and still formally contested by the accused
> party, and some in this chapter remain disputed decades later.
> Where the public record is thin, this chapter says so rather than
> filling the gap with confidence.

## How to read this chapter

> **The big idea:** Each incident is a lesson with a date on it — read for the mechanism and the change it forced, not for the drama.

History chapters invite two reading mistakes, and it is worth
naming both before the stories start.

The first mistake is reading for drama: the bigger the damage
figure, the better the story. Damage figures are the least reliable
numbers in this field — early estimates are guesses, later ones are
arguments, and several here are flagged as contested where they
appear. The second mistake is reading for villains. The point, for
a student of security, is always the mechanism — the ordinary,
boring weakness the incident used — and the change the field made
afterwards, because that change is the part you can still use.

Each incident below therefore follows the same rhythm:

1. **What happened** — the dated, checkable outline of events.
2. **How it worked, in plain words** — the mechanism, explained with
   no assumed knowledge, and only as far as public sources support.
3. **What the field changed afterwards** — the practice, institution,
   or habit that exists because this incident happened.

A few terms recur through all ten stories, and it helps to hold
them from the start:

- A <mark>worm</mark> is malicious software that spreads by itself,
  from machine to machine, without needing a person to carry it.
  <mark>Malware</mark> is the general word: software built to harm,
  spy, steal, or break — worms are one kind among many.
- A <mark>patch</mark> is a fix issued by a software maker for a known
  flaw; applying it is called <mark>patching</mark>, and the gap between
  a patch existing and a patch being applied is where several of
  these stories live. An <mark>exploit</mark> is a technique that uses
  a flaw to do something the system's owner never intended.
- <mark>Attribution</mark> is the claim about who was behind an
  incident, and it always has an author: someone attributed it.

```diff
- The point of an incident story is the villain and the damage figure
+ The point is the mechanism it used and the change it forced — figures are estimates, attribution has an author
```

## The timeline at a glance

> **The big idea:** Thirty-three years, ten incidents, one pattern — each new scale of connection created a new scale of failure, and the field's defences lagged one incident behind.

Read this table top to bottom and you can watch the internet grow
up inside it. In 1988 the network was small enough that one student
program could touch a noticeable fraction of it. By 2021 a flaw in
one widely used component could put much of the world's
infrastructure on alert in a single weekend. The incidents changed;
the underlying lessons barely did.

| Date | Incident | The one-line mechanism | The change it forced |
|---|---|---|---|
| 2 Nov 1988 | Morris worm | Self-spreading program exploiting known flaws and weak passwords | First <mark>CERT</mark> coordination centre created |
| May 2000 | ILOVEYOU | Malicious email attachment opened by curious humans | Attachment distrust; mail filtering became standard |
| Jan 2003 | SQL Slammer | 376-byte <mark>UDP</mark> worm exploiting a flaw patched six months earlier | Patching speed recognised as a defence in itself |
| 2010 | Stuxnet | Malware reaching industrial machinery through removable media | <mark>Industrial control system</mark> security became a field |
| 2013 | Target breach | Stolen vendor credentials leading to malware on tills | <mark>Third-party access</mark> treated as part of your own perimeter |
| 2014 | Sony Pictures | Destructive malware plus mass leak of internal material | Destructive attacks planned for, not just theft |
| May 2017 | WannaCry | Worm using a leaked exploit for an already-patched flaw | Emergency patching and killing unsupported systems |
| Jun 2017 | NotPetya | Poisoned software update spreading a disguised <mark>wiper</mark> | <mark>Supply-chain</mark> trust re-examined; backups re-valued |
| Dec 2020 | SolarWinds | Compromised build system shipping signed malicious updates | Build pipelines defended as production systems |
| Dec 2021 | Log4Shell | Flaw in a ubiquitous logging <mark>library</mark> | <mark>Software inventory</mark> became an emergency skill |

```mermaid
gantt
    title Landmark incidents, 1988–2021
    dateFormat YYYY-MM-DD
    section Worms learn speed
    Morris worm :milestone, 1988-11-02, 0d
    ILOVEYOU :milestone, 2000-05-04, 0d
    SQL Slammer :milestone, 2003-01-25, 0d
    section Machines and money
    Stuxnet discovered :milestone, 2010-06-01, 0d
    Target breach :milestone, 2013-11-01, 0d
    Sony Pictures :milestone, 2014-11-01, 0d
    section Planetary scale
    WannaCry :milestone, 2017-05-12, 0d
    NotPetya :milestone, 2017-06-27, 0d
    SolarWinds disclosed :milestone, 2020-12-01, 0d
    Log4Shell disclosed :milestone, 2021-12-09, 0d
```

> [!TIP]
> Keep one question in mind through every story: *which ordinary
> weakness did this use?* The answers are rarely exotic — an
> unpatched server, a trusted update, a component nobody knew was
> installed. Landmark incidents are ordinary failures at scale.

## 1988: The Morris worm — the internet meets its first worm

> **The big idea:** A program written to measure the internet instead crippled a noticeable share of it — and the response invented organised incident handling.

**What happened.** On 2 November 1988, a program began spreading
across the early internet — then a research network of universities
and laboratories, holding perhaps sixty thousand machines. Within
hours, thousands of them slowed to a crawl or stopped. The program
was a <mark>worm</mark>, released by Robert Tappan Morris, a graduate
student at Cornell University. Morris later said he had meant to
measure the size of the network; a design flaw made it copy itself
onto machines it had already infected, again and again, until they
drowned under the load. Commonly cited estimates put the affected
machines at roughly six thousand — around a tenth of the network of
the day — though the honest word, here and throughout, is
*estimate*.

**How it worked, in plain words.** The worm used three ordinary
doors, all known at the time. It guessed weak <mark>passwords</mark> —
it carried a small built-in list of common ones, and tried
variations on each account's own name. It exploited a flaw in a
mail program's debugging feature left reachable. And it abused a
service meant to tell you who was logged in on another machine,
which contained a classic programming flaw — a
<mark>buffer overflow</mark>, where a program accepts more input than
it set aside room for, and the excess spills into places it should
never reach. None of these were secrets. The novelty was
combination and autonomy: no human had to carry it between machines.

**What the field changed afterwards.** Within days, the US defence
research agency funded a standing team to coordinate exactly this
kind of emergency: the <mark>CERT Coordination Center</mark> (CERT/CC)
at Carnegie Mellon University — the first organisation of its kind,
and the ancestor of the national response teams most countries now
maintain. Morris became the first person convicted under the US
Computer Fraud and Abuse Act. The deeper change was conceptual: a
connected network is a shared environment, where one machine's
weakness is every machine's problem.

One more Morris fact is worth keeping: the worm carried no
destructive payload — it deleted nothing and stole nothing. The
damage was the load itself. It remains the cleanest early proof
that *availability* — a system simply being usable — is a security
property, not a convenience.

## 2000: ILOVEYOU — the inbox learns to lie

> **The big idea:** The most effective exploit of the year 2000 was not a code flaw but a sentence — "I love you" — attached to a file people could not resist opening.

**What happened.** On 4 May 2000, email inboxes around the world
began receiving a message with the subject line "ILOVEYOU" and an
attachment named `LOVE-LETTER-FOR-YOU.TXT.vbs`. The message appeared
to come from someone the recipient knew. Opening the attachment ran
a script that mailed itself to every contact in the victim's
address book, overwrote files on the machine, and tried to download
further malicious software. Within days it had reached tens of
millions of machines by common estimates, and mail systems at large
companies and government bodies were shut down deliberately to stop
the flood.

**How it worked, in plain words.** The mechanism was
<mark>social engineering</mark>: manipulating a person, rather than
breaking a machine. Three small tricks did the work. The subject
line exploited curiosity and affection. The sender was a known
contact, because the worm mailed itself *from* its previous victim —
so the message arrived wearing a trusted face. And the attachment's
real nature was hidden by the filename: the dangerous part was the
final extension, `.vbs`, marking it as a runnable script, while the
`.TXT` in the middle made it look like a harmless text file to a
reader glancing quickly — and many systems of the day hid file
extensions by default, so the `.vbs` was often invisible entirely.

**What the field changed afterwards.** ILOVEYOU made attachment
handling a default suspicion rather than a default trust. Mail
systems began stripping or quarantining runnable attachments as a
matter of routine; organisations began teaching staff that an
unexpected attachment is a question, not a gift; and operating
systems slowly stopped hiding file extensions. The investigation
traced the worm to the Philippines; a suspect was identified and
released, because the Philippines then had no law that clearly
covered the act — a gap the country closed, and an early lesson
that law lags incidents by years.

> [!WARNING]
> **Contested figure:** You will see damage estimates for ILOVEYOU
> ranging from several billion to over ten billion US dollars, and
> infection counts from ten million machines upward. These numbers
> come from contemporary press and vendor estimates, they disagree
> widely, and no audited figure exists. This chapter reports them as
> *estimates with wide disagreement* — a habit worth keeping for
> every incident statistic you ever meet.

```diff
- An email from someone you know, with a friendly subject, is safe to open
+ The sender can be a victim, not a friend — an unexpected attachment is a question, not a gift
```

## 2003: SQL Slammer — 376 bytes and ten minutes

> **The big idea:** The fastest worm in history to that date exploited a flaw that had a published fix for six months — proving that an unapplied patch is barely better than no patch at all.

**What happened.** In the early hours of 25 January 2003, a worm
began spreading across the internet at a speed nobody had seen.
Within roughly ten minutes, it had infected the great majority of
the machines it would ever reach — commonly estimated at about
seventy-five thousand servers. The traffic it generated clogged
networks worldwide: bank cash machines failed, airline systems were
disrupted, and in South Korea large parts of the country's internet
service buckled for hours. The worm's entire body was
<mark>376 bytes</mark> — smaller than this paragraph.

**How it worked, in plain words.** The worm targeted Microsoft's
SQL Server database software. It sent a single malformed
<mark>UDP</mark> packet — UDP being a fire-and-forget way of sending
data, with no handshake and no reply needed — to a specific network
port. The packet exploited a <mark>buffer overflow</mark> in the
server software: the excess data overwrote the program's own
instructions, and the machine began running the worm's code
instead. The infected machine then did only one thing: fire the
same packet at random addresses, as fast as it could, forever. The
worm carried no payload to steal or delete anything. Like the
Morris worm fifteen years earlier, its damage *was* its spread —
so much traffic that legitimate traffic could not get through.

The fact the field has never forgotten: the flaw Slammer used had
been patched by Microsoft in July 2002, in bulletin MS02-039, six
months before the worm appeared. The fix existed. Tens of thousands
of servers simply had not applied it — many of them machines their
owners did not know were running the vulnerable software at all,
because the database component shipped inside other products.

**What the field changed afterwards.** Slammer turned
<mark>patch management</mark> from an administrative chore into a
front-line defence with deadlines measured in days. It also taught
the <mark>inventory</mark> lesson in its sharpest form: you cannot
patch a system you do not know you have. And its speed rewrote
expectations — defences that assumed human reaction time were
irrelevant against a worm that finishes before a person can be
paged. Automation stopped being an efficiency and became a
necessity.

> [!IMPORTANT]
> Many of Slammer's victims were running the vulnerable component
> *unknowingly*, installed inside other software. The lesson that
> survives is not "people should patch" — it is "organisations must
> know what is installed on their own machines." It returns in this
> chapter in 2013, in 2017, and again in 2021.

## 2010: Stuxnet — malware reaches the physical world

> **The big idea:** Stuxnet proved software could reach through a network and physically break machinery — quietly, selectively, and while reporting that everything was normal.

**What happened.** In June 2010, a small security firm in Belarus,
VirusBlokAda, reported a new piece of malware that turned out to be
unlike anything seen before. Analysis by firms including Symantec
and Kaspersky over the following months revealed a weapon of
extraordinary specificity: the malware, named <mark>Stuxnet</mark>,
spread broadly but activated its destructive behaviour only on
machines controlling a particular configuration of industrial
equipment — the Siemens controllers running centrifuges at Iran's
Natanz uranium-enrichment facility. Iranian officials later
acknowledged that centrifuges had been damaged. Widely cited
estimates suggest around a thousand centrifuges were destroyed or
removed, though the exact figure remains an estimate from outside
observers, not an audited count.

**How it worked, in plain words.** Stuxnet crossed a gap defenders
had trusted: the Natanz systems were not connected to the internet,
an arrangement called an <mark>air gap</mark>. The malware crossed it
the way people cross it — on removable media, USB sticks carried in
by hand. To spread, it used several Windows flaws unknown to the
defenders of the day — <mark>zero-day</mark> vulnerabilities, flaws
with no patch because the maker does not yet know they exist;
Stuxnet used an unprecedented number of them. It carried drivers
signed with stolen <mark>digital certificates</mark> — the credentials
software uses to prove it is genuine — so systems would trust it.
On finding its exact target configuration, it did two things at
once: subtly altered the centrifuges' spin speeds, stressing them
toward failure over time, and fed the operators' screens recordings
of *normal* readings, so the sabotage stayed invisible.

**What the field changed afterwards.** Stuxnet created
<mark>industrial control system</mark> security as a serious discipline:
the computers that run power grids, water plants, and factories
could no longer be treated as too obscure to attack. It also
retired the air gap as a comforting absolute — a gap crossed daily
by people and media is a control, not a wall. On attribution, this
chapter follows its own rule: Stuxnet is *widely reported*, notably
by the New York Times in 2012 citing officials, as a joint US and
Israeli operation. Neither government has formally confirmed that
account in full; it is stated here as reporting, not settled fact.

> [!CAUTION]
> Stuxnet's most imitated feature was not the sabotage — it was the
> deception of the operators' own instruments. A defence that trusts
> its monitoring screens without asking how they could be fooled
> learned, from this incident, to ask.

## 2013: Target — the breach that came in through a supplier

> **The big idea:** Attackers did not break Target's front door; they were handed a side door belonging to a refrigeration contractor, and walked from there to the tills.

**What happened.** During the busiest shopping weeks of 2013,
between late November and mid-December, malware sat on the
point-of-sale systems — the tills — of the US retailer Target,
collecting payment card details as customers used them. Target
disclosed the breach on 19 December 2013. Approximately
<mark>40 million</mark> payment cards were affected, and separate
reporting put the customers whose personal information was taken at
up to 70 million. The chief executive and the chief information
officer both later resigned, and the breach's costs ran, by the
company's own reporting, into the hundreds of millions of dollars.

**How it worked, in plain words.** The entry point was not Target's
own staff or systems. Investigative reporting — most prominently by
journalist Brian Krebs, whose broad outline Target has not
contradicted — traced the initial access to credentials stolen from
an employee of Fazio Mechanical Services, a refrigeration and
heating contractor with legitimate remote access to Target's
network for billing and project work. Those
<mark>vendor credentials</mark> opened a side door: access granted to
an outsider, guarded by the outsider's own weaker security. From
there, the attackers moved through an internal network that was not
adequately separated, or <mark>segmented</mark>, between its business
areas and its payment systems, and installed malware on the tills
that copied card data from memory at the moment of each
transaction — a technique called <mark>RAM scraping</mark>. Target's
own monitoring tools had generated alerts about the malware; they
were reviewed and not acted on in time, a detail Target's
leadership acknowledged in testimony.

```mermaid
flowchart LR
    A["Phishing email to a contractor employee"]
    B["Stolen vendor credentials"]
    C["Access through the vendor side door"]
    D["Movement across an unsegmented network"]
    E["Malware on the tills: card data copied"]
    F["Data staged and sent out"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

**What the field changed afterwards.** Target became the textbook
case for <mark>third-party risk</mark>: a supplier's security is part of
your security, because their access is part of your network. Vendor
accounts began receiving the scrutiny once reserved for staff —
stronger authentication, narrower access, expiry dates. The breach
also accelerated the US shift to chip cards, which make copied card
data far less useful, and taught a generation of executives that an
alert nobody acts on is not a defence: a monitoring system is only
as good as the human process standing behind it.

> [!TIP]
> Notice the chain's shape, because it recurs everywhere in modern
> incidents: *someone else's* weak point, then *your* flat internal
> network, then the valuable system, then the quiet exit. Defence
> works by breaking any single link — and segmentation, simply
> keeping the payment systems walled off from the billing network,
> would have broken this one.

## 2014: Sony Pictures — destruction plus humiliation

> **The big idea:** The Sony attack paired data theft with outright destruction and a public leak strategy — showing that an attacker may want to punish and embarrass, not merely to steal.

**What happened.** On 24 November 2014, employees of Sony Pictures
Entertainment arrived to find their computers displaying a skeleton
image and a threat from a group calling itself "Guardians of
Peace." The attackers had deployed <mark>wiper</mark> malware that
destroyed data on computers and servers, crippling the studio's
operations for weeks. In parallel, enormous quantities of internal
material were leaked publicly in stages — unreleased films,
executives' emails, salary data, employees' personal information.
The attackers demanded Sony cancel *The Interview*, a comedy
depicting the assassination of North Korea's leader; threats
against cinemas led major chains to drop the film, and Sony
initially cancelled its wide release before distributing it online
and in a limited run.

**How it worked, in plain words.** The full technical entry path
was never published in complete, agreed detail — and this chapter
says so plainly, because pretending otherwise would break its own
rules. What the public record supports: the attackers spent
significant time inside the network before striking, gathered and
removed large volumes of data, then triggered destructive malware
across the network at a chosen moment. In 2018 the US government
unsealed a criminal complaint naming a North Korean programmer,
Park Jin Hyok, describing tooling overlaps with other operations
attributed to the same actor. The destruction was the point as much
as the theft: systems on the same network were hit broadly, which
is why recovery took weeks rather than hours.

**What the field changed afterwards.** Sony taught organisations to
plan for an attacker whose goal is damage and coercion, not quiet
theft — a category now called <mark>destructive attacks</mark>. It made
executives everywhere confront a new kind of exposure: not just
customer data, but their own correspondence, written in the
assumption it would never be public. And it pushed
<mark>offline backups</mark> — copies of data that an attacker inside
the network cannot reach and destroy — from good practice toward
non-negotiable practice.

On attribution: the FBI stated publicly on 19 December 2014 that
the North Korean government was responsible for the attack, and the
US government later maintained and extended that attribution,
including sanctions and the 2018 indictment described above. North
Korea denied involvement. This chapter reports the attribution as
what it is — a formal, public attribution by the US government,
contested by the accused state.

> [!NOTE]
> Sony is this chapter's clearest example of why the attribution
> note at the top matters. The evidence the FBI described publicly
> included tooling and infrastructure overlaps; the classified
> detail, by nature, was not published. An honest reader holds both
> truths: the attribution was formal and has been maintained, and
> the full underlying evidence is not publicly inspectable.

## 2017: WannaCry — a worm, a patch, and a lucky domain

> **The big idea:** WannaCry spread through a flaw that had been patched two months earlier, crippled hospitals among hundreds of thousands of machines — and was stopped by one researcher's ten-dollar guess.

**What happened.** On 12 May 2017, a piece of ransomware — malware
that encrypts a victim's files and demands payment for the key —
began spreading worldwide at worm speed. Within a day it had
reached, by Europol's contemporary estimate, more than 200,000
computers in around 150 countries. In the United Kingdom, the
National Health Service was hit hard: hospitals diverted ambulances
and cancelled appointments. The spread slowed dramatically within
hours for an almost accidental reason, told below. Total damage
estimates vary widely — from hundreds of millions to several
billion dollars — and are flagged here as estimates.

**How it worked, in plain words.** WannaCry's engine was
<mark>EternalBlue</mark>, an exploit for a flaw in the Windows file-
sharing protocol SMB. Microsoft had patched that flaw in March
2017, in bulletin MS17-010 — two months before the outbreak. The
exploit itself had been stolen from a stockpile and published by a
group calling itself the Shadow Brokers in April 2017; its original
authorship is widely attributed to the US National Security
Agency, an attribution reported by multiple outlets and never
formally confirmed by the agency. Machines that had applied the
March patch were immune. Machines that had not — including many
running old, unsupported versions of Windows, for which Microsoft
took the extraordinary step of issuing an emergency patch during
the outbreak — were infected automatically, no click required, and
each became a new spreader.

The stop is the famous part. Security researcher Marcus Hutchins,
examining the malware, noticed it tried to contact a long,
nonsense-looking internet domain that did not exist — apparently a
<mark>kill switch</mark> or an anti-analysis check built by its
authors. Hutchins registered the domain for about ten dollars. The
moment the domain existed and answered, the malware stopped
spreading on newly infected machines. One curious registration
blunted a planetary outbreak — though machines already encrypted
stayed encrypted, and later variants without the switch appeared,
with far less effect.

```mermaid
flowchart TD
    A["March 2017: Microsoft patches the SMB flaw, MS17-010"]
    B["April 2017: the EternalBlue exploit is leaked publicly"]
    C["12 May 2017: WannaCry begins spreading as a worm"]
    D["Unpatched machines infected automatically"]
    E["Patched machines immune"]
    F["Hutchins registers the kill-switch domain"]
    G["New infections stop spreading"]
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    F --> G
```

**What the field changed afterwards.** WannaCry is Slammer's lesson
repeated at larger scale and with hospitals: the patch existed, the
patch was two months old, and the victims were the unpatched and
the unsupported. It drove emergency patching programmes, accelerated
the retirement of obsolete systems, and forced a public argument —
unresolved to this day — about governments stockpiling exploits: a
hoarded flaw, once leaked, becomes everyone's emergency. The US and
UK governments later attributed WannaCry to North Korea, publicly,
in December 2017; reported here as attribution.

```diff
- If a flaw is patched by the vendor, the danger has passed
+ A patch protects only the machines that apply it — the unpatched remainder is the outbreak waiting to happen
```

## 2017: NotPetya — the wiper wearing ransomware's clothes

> **The big idea:** Six weeks after WannaCry, a poisoned update from a small Ukrainian accounting program released something that looked like ransomware but was built only to destroy — and it escaped its target country within hours.

**What happened.** On 27 June 2017, organisations in Ukraine began
reporting machines rebooting into a ransom demand. The source was
traced to the update mechanism of <mark>M.E.Doc</mark>, accounting
software used widely in Ukraine — its update server had been
compromised, and a routine update carried the malware into
thousands of organisations at once, through a channel they trusted
by design. From Ukraine it spread worldwide within hours, using
several methods at once: the same EternalBlue exploit as WannaCry,
plus tools that stole passwords from infected machines and used
them to spread legitimately through internal networks — far harder
to stop than WannaCry. The shipping giant Maersk, the drug company
Merck, and FedEx's TNT division were among the collateral victims
far outside Ukraine. Maersk's recovery — rebuilding its entire
network in about ten days — became a case study in itself, helped
famously by a single domain controller in Ghana that had been
offline during the attack and so survived with a clean copy of the
company's directory.

**How it worked, in plain words.** The crucial discovery, made by
researchers within days, was that the ransom demand was a costume.
Ordinary ransomware encrypts files reversibly: pay, and the key can
restore them. NotPetya damaged the machine's startup structures,
and its encryption was arranged so that the displayed "installation
ID" — what a victim would send to get their key — had no recoverable
relationship to the actual key. In plain terms: *there was no way
back, even for the attackers.* It was a <mark>wiper</mark> —
destruction software — wearing ransomware's clothes, whether to
disguise its purpose, its origin, or both. The White House later
estimated total global damage at more than ten billion dollars,
calling it the most destructive cyber attack to that date; treat it
as a government estimate, widely cited but not audited.

**What the field changed afterwards.** NotPetya is the incident
that made <mark>supply-chain security</mark> a board-level phrase: the
trusted update, from the trusted vendor, is itself an attack
surface. It also changed how responders treat apparent ransomware —
the first question is now whether recovery is even the goal the
attacker built for — and it re-priced <mark>backups</mark> and network
segmentation worldwide, because Maersk's flat network let the
malware reach everything, and its survival hinged on one accidently
preserved copy. In February 2018, the UK and US governments
publicly attributed NotPetya to the Russian military; Russia
denied it. Reported here, per this chapter's rule, as attribution.

> [!WARNING]
> The costume matters for defenders. Organisations that spent the
> first day of NotPetya debating whether to pay a ransom were
> solving a problem that did not exist — no payment could restore
> anything. Correctly identifying what kind of attack you are in is
> not academic; it decides where the first day's effort goes.

## 2020: SolarWinds — the update everyone trusted

> **The big idea:** Attackers did not break into thousands of organisations one by one; they broke into one company's build system, and let that company's own signed updates carry them in.

**What happened.** On 13 December 2020, the security firm FireEye
(now part of Mandiant and Google Cloud) and the software company
SolarWinds disclosed that Orion — SolarWinds' widely used network
monitoring platform — had been distributing malicious updates since
at least March 2020. Organisations that installed the updates, as
good practice instructs, had installed a hidden back door with
them. SolarWinds reported that up to roughly 18,000 customers had
downloaded the compromised updates. From that foothold, the
attackers selected a far smaller number of high-value targets — US
government agencies including Treasury, Commerce, State, and
Homeland Security, plus technology and security firms, FireEye
itself among them — and stole information quietly over months.
FireEye discovered the operation while investigating the theft of
its own tools; it had otherwise gone unnoticed.

**How it worked, in plain words.** The compromise lived in the
<mark>build system</mark> — the machinery that assembles a program
from its source code and packages it for release. Attackers
inserted malicious code at that stage, so the finished update was
genuinely SolarWinds software, carrying SolarWinds' genuine
<mark>digital signature</mark>, the cryptographic stamp customers
check to confirm an update is authentic. The stamp was real; the
package had been poisoned before stamping. Once installed, the
back door waited — roughly two weeks of deliberate quiet — before
contacting its controllers in ways designed to resemble Orion's own
normal traffic, and it checked whether it was running in a real
customer environment or a researcher's laboratory, staying silent
in the latter case. Every behaviour was chosen to look normal.

**What the field changed afterwards.** SolarWinds moved the
defensive perimeter inward, to the build pipeline itself: how code
is assembled, who and what can touch that process, and how its
output is verified became first-order security questions, spawning
frameworks for <mark>software supply-chain</mark> integrity now used
as standard reference points. It also humbled the signature check:
a valid signature proves *who shipped* a package, not that it was
built safely. In April 2021 the US government formally attributed
the operation to Russia's foreign intelligence service, the SVR,
and the UK stated the same assessment; Russia denied involvement.
Attribution, reported as such.

> [!IMPORTANT]
> The victims of SolarWinds had, in the main, done what they were
> told: they bought reputable software, kept it updated, and checked
> its signature. The lesson is not that updating is dangerous — the
> other nine incidents in this chapter argue the opposite. It is
> that trust in a supplier must be *verified and bounded*: monitor
> even trusted software, limit what it can reach, and notice when
> it behaves unusually.

## 2021: Log4Shell — the flaw inside everything

> **The big idea:** A single flaw in a small, free, everywhere-used logging library forced the whole world to answer a question most could not: where, exactly, is this component running in our systems?

**What happened.** On 9 December 2021, a vulnerability in
<mark>Log4j</mark> — a library that Java programs use to record log
messages, included in an enormous share of the world's software —
was publicly disclosed, with working exploit code following within
hours. The flaw, catalogued as <mark>CVE-2021-44228</mark> and quickly
named Log4Shell, allowed an attacker to make a vulnerable
application run code of the attacker's choosing, often by the
simplest imaginable method described below. The US agency CISA
called it among the most serious vulnerabilities of recent years;
its director described it publicly as one of the most severe she
had seen in her career. Internet-wide scanning for vulnerable
systems began within hours, and exploitation attempts were observed
almost immediately, by criminals and state-linked actors alike,
according to vendor and government reporting. Patches followed in
a rapid, confusing sequence over the following weeks — the first
fix proved incomplete, and follow-on flaws were found in the same
component.

**How it worked, in plain words.** Programs log what happens to
them: who logged in, what was requested, what went wrong. Log4j
had a feature — intended as a convenience — that let a log message
contain a *lookup instruction*: instead of recording text as text,
the library would fetch something from an address named in the
message, using a directory protocol called JNDI. So an attacker
only had to get a particular string *written into a log* — and
almost anything a user types gets logged somewhere: a username, a
search term, a chat message. The string named a server the attacker
controlled; the library obediently contacted it and loaded code
from it, which then ran inside the application with the
application's permissions. The horror was the combination of
trivial input and total reach: no password, no click, just text in
the right shape, delivered to a component nobody remembered
installing.

**What the field changed afterwards.** Log4Shell's deepest lesson
was not about Log4j. It was about <mark>inventory</mark>: most
organisations could not answer, for days, the basic question of
where Log4j was running in their own estates, because it arrived
nested inside other products, bundled by vendors, buried layers
deep in <mark>dependencies</mark> — the components a program is built
from, which themselves are built from further components. The
incident turned the <mark>software bill of materials</mark> — an
<mark>SBOM</mark>, an ingredient list for software — from a niche
compliance idea into an emergency capability everyone suddenly
wanted, and it remains the standing argument that you cannot defend
what you cannot list.

> [!TIP]
> The flaw was reported to the Apache Software Foundation by an
> Alibaba security researcher, Chen Zhaojun, in late November 2021,
> before public disclosure — the responsible-disclosure path from
> Chapter 03, working as designed, even if the world's remediation
> afterwards was anything but orderly.

```diff
- A vulnerability matters in proportion to how famous the software containing it is
+ A vulnerability matters in proportion to how widely its component is embedded — including inside other people's products, invisibly
```

## What the field kept relearning

> **The big idea:** Ten incidents across thirty-three years teach five lessons, and the honest summary of the field's history is that it has had to relearn each of them at a larger scale.

Lay the ten stories side by side and the same five lessons keep
surfacing, wearing different decades' clothes.

**1. Patching is a race, and the patch existing is only the start
of it.** Slammer used a flaw patched six months earlier; WannaCry,
one patched two months earlier. In both cases the fix was public,
free, and unapplied on the machines that fell. The field's response
— patch deadlines, emergency patching, retiring what cannot be
patched — is now doctrine, and incidents keep happening wherever
the doctrine is not actually practised.

**2. Third parties are inside your walls.** Target's attackers
arrived with a contractor's credentials. NotPetya arrived inside a
trusted update. SolarWinds arrived inside a trusted update with a
genuine signature. Three techniques, one shape: the boundary of
your security is not your organisation chart. Every account,
connection, and update channel you grant a supplier is part of your
own attack surface, and must be bounded, monitored, and able to
expire.

**3. You cannot defend an inventory you do not have.** Slammer's
victims did not know the vulnerable component was installed;
Log4Shell's victims could not say where the vulnerable library was
running. Between those incidents lie eighteen years of the field
saying the same sentence: *know what you run.* Asset inventories
and software bills of materials are unglamorous, and they are the
difference between a bad weekend and an existential one.

**4. Backups are the last line, and only if they survive the
attack.** Sony's recovery took weeks because the destruction
reached its ordinary systems. NotPetya's victims learned that some
attacks are built to make recovery impossible, and Maersk survived
on one accidentally preserved copy. The modern form of the lesson:
backups must be <mark>offline</mark> or otherwise unreachable from
the network the attacker controls, and tested by actually restoring
them — not a folder somebody set up once and forgot.

**5. Attribution is an assessment, and honesty about it is a
professional skill.** Stuxnet was reported, not confirmed. Sony was
formally attributed and formally denied. SolarWinds was attributed
by two governments to a named service, and denied by that service's
government. In every case the useful habit is the one this chapter
has modelled: name who made the claim, note what evidence was
described, and keep the word *attributed* attached to the claim.
Certainty performed without evidence is not strength; it is a tell.

> [!NOTE]
> Notice what is *not* on the list: "buy this product." Every one
> of the five lessons is a practice — a thing an organisation does
> repeatedly — rather than a thing it purchases once. That is the
> closest thing this chapter has to a single sentence of advice.

## Deeper: reading history without turning it into myth

> **The big idea:** Incident history decays into legend quickly — round numbers, lone geniuses, total certainty — and a careful reader keeps the dates, the estimates, and the attributions labelled as what they are.

A closing word of method, because this Library's Chapter 03 voice
applies to history exactly as it applies to a test report. The
stories above are the field's founding legends, and legends drift:
the lone researcher who saved the internet (Hutchins did register
the domain, while others were containing the outbreak in parallel);
the round damage figure repeated until it sounds measured (none of
the large ones here were audited); the attacker identified with
courtroom certainty (attributions are assessments, including the
strong ones). None of that drift makes the stories false. It makes
them *history* — a record assembled from reporting, testimony,
vendor research, and government statements, of varying completeness,
which a careful reader holds at the confidence each part has earned.

That is why this chapter dated everything it could, flagged its
estimates, named its attributors, and admitted the one case —
Sony's entry path — where the public record does not support a
complete mechanism. If you retell these stories, retell them that
way. Keeping the field's memory honest is, in the end, the same
evidence discipline the trunk chapters teach: say what you know,
say how you know it, and say what you do not know, in one breath.

> [!TIP]
> A good test for any incident account you meet elsewhere: does it
> give dates? Does it name who attributed the attack, or just
> announce a culprit? Does it call its big numbers estimates? Three
> yeses and you are probably reading reporting; fewer, legend.

## Sources & references

> **The big idea:** Every incident in this chapter rests on primary or near-primary public sources — government statements, court and oversight records, and the vendor research that documented each event — and contested figures are flagged where the chapter uses them.

- CERT/CC and Carnegie Mellon University — institutional history of
  the CERT Coordination Center's founding in response to the Morris
  worm (1988): https://www.sei.cmu.edu/about/history-of-innovation/
- Microsoft Security Response Center — bulletin MS02-039 (the SQL
  Server patch, July 2002) and MS17-010 (the SMB patch, March 2017):
  https://learn.microsoft.com/en-us/security-updates/
- Symantec Security Response — *W32.Stuxnet Dossier* (2011), the
  detailed public technical analysis of Stuxnet:
  https://docs.broadcom.com/doc/security-response-w32-stuxnet-dossier-11-en
- Krebs, B., *KrebsOnSecurity* — reporting on the Target breach's
  vendor-credential entry point (2014):
  https://krebsonsecurity.com/tag/target-breach/
- US Senate Committee on Commerce, Science, and Transportation —
  *A "Kill Chain" Analysis of the 2013 Target Data Breach* (2014),
  the oversight record of the Target incident:
  https://www.commerce.senate.gov/
- FBI — statement on the Sony Pictures investigation attributing
  the attack to North Korea (19 December 2014):
  https://www.fbi.gov/news/press-releases/update-on-sony-investigation
- US Department of Justice — criminal complaint against Park Jin
  Hyok (unsealed 2018), covering Sony and WannaCry tooling:
  https://www.justice.gov/opa/pr/criminal-complaint-unsealed-charging-north-korean-programmer-park-jin-hyok-conspiracy-commit
- UK National Cyber Security Centre — assessment of WannaCry's
  impact on the NHS and the North Korea attribution (2017):
  https://www.ncsc.gov.uk/
- UK Government — statement attributing NotPetya to the Russian
  military (15 February 2018), with the White House statement of the
  same date: https://www.gov.uk/government/news/foreign-office-minister-condemns-russia-for-notpetya-attacks
- FireEye (Mandiant) — *Highly Evasive Attacker Leverages
  SolarWinds Supply Chain to Compromise Multiple Global Victims*
  (December 2020), the disclosure that opened the SolarWinds case:
  https://cloud.google.com/blog/topics/threat-intelligence/unauthorized-access-orion-software-platform-exploited/
- CISA — Emergency Directive 21-01 and Alert AA21-008A on the
  SolarWinds/Supply-chain compromise:
  https://www.cisa.gov/news-events/cybersecurity-advisories/aa21-008a
- US Government — statement and fact sheet attributing the
  SolarWinds operation to Russia's SVR (15 April 2021):
  https://www.gov.uk/government/news/uk-and-us-expose-global-spying-campaign
- CISA — Alert AA21-356A and the joint advisory on Log4Shell
  (CVE-2021-44228), December 2021:
  https://www.cisa.gov/news-events/cybersecurity-advisories/aa21-356a
- Apache Software Foundation — Log4j security advisories, including
  CVE-2021-44228 and its follow-on fixes:
  https://logging.apache.org/log4j/2.x/security.html

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
