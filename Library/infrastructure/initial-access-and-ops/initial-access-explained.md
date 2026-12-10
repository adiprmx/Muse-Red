# Initial Access, Explained: How Operations Begin

*You are here: Library ▸ Infrastructure & Red Team Ops ▸ Initial Access & Ops — up to the [Initial Access & Ops index](README.md) · [Infrastructure branch](../README.md) · [Library front door](../../README.md)*
**Level:** <kbd>Going deeper</kbd> — assumes the trunk foundations (Library chapters 01–03); every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"] --> B["Infrastructure and Red Team Ops"]
    B --> C["Initial Access and Ops"]
    C --> D["Initial Access, Explained"]
```


Every incident report ever written contains one sentence that
matters more than the rest: the sentence that says how they got
in. Before the stolen data, before the ransom note, before the
weeks of quiet movement through the network, there was a first
step — a single moment when someone who was outside became, in
some small way, inside. That step has a name. It is called
<mark>initial access</mark>: the first crossing of the line
between "not us" and "one of our systems just did something for
them." This chapter teaches the map of that step — the families
it comes in, the story each family tells, and the surface where
defenders watch for it — because you cannot defend, investigate,
or lawfully rehearse a thing you cannot picture.

> [!NOTE]
> **At a glance:** Initial access is tactic TA0001 in the public
> MITRE ATT&CK map, and its families are fewer and more ordinary
> than fiction suggests.
> - The families: phishing, external remote services, valid
>   accounts, supply chain compromise, exploitation of a
>   public-facing application, trusted relationships — plus the
>   smaller doors of hardware, removable media, and drive-by.
> - The pattern: most first steps are a password, a phish, or an
>   unpatched edge box — not an elite exploit.
> - The defence: this is the cheapest stage to stop, because
>   everything an intruder wants to do afterwards depends on it.

**Before you start:** you need the trunk foundations first —
above all [03 · How security work is framed](../../03-foundations-how-security-work-is-framed.md),
which covers authorization, scope, evidence, and reporting: the
frame that separates testing from trespassing, and the chapter
this one leans on hardest. Chapters 01 and 02, in the same Library
root folder, cover how the web and networks work and what identity
means. For the human history of why the people who rehearse
intrusions and the people who defend against them are different
professions with different rules, read
[How the Professions Split](../../history/how-the-professions-split.md)
in the history wing. Everything newer than that — ATT&CK, tactics,
techniques — is explained in ordinary words at first use here.

> [!CAUTION]
> **The gate:** Nothing in this chapter is permission. Initial
> access against any system you are not written-scoped into —
> named targets, named people, named dates, signed by someone with
> the authority to give it — is a crime in most jurisdictions,
> whether or not anything is damaged and whether or not you "meant
> no harm." This chapter teaches the map and the defence. The
> moment you want to rehearse any of it, the scope record comes
> first, or the work does not happen.

**The full reference:** this chapter is the guided walk; the
complete, dense reference it is drawn from — the authorization
record in full, delivery design at proof-of-concept level, the
evidence chain, and the complete ATT&CK mapping table — is the
skill file: [Arsenal/infrastructure/offensive-initial-access/SKILL.md](../../../Arsenal/infrastructure/offensive-initial-access/SKILL.md).
When this chapter walks the map, the skill is where the operator
detail lives — behind the same gate.

## First, the permission gate — in plain words

> **The big idea:** For this stage more than any other, the
> written scope is not paperwork around the work — it is the
> difference between the work and a crime.

Initial access is the stage where security testing stops being
something done *to machines* and starts being something done
*around people*. A phishing exercise has recipients. A help-desk
test has a person on the other end of the phone. A supply-chain
demonstration touches a supplier who never signed anything. That
is why the skill behind this chapter treats the authorization
record — the <mark>scope record</mark> — as the engagement's main
protection, and why this chapter puts it before everything else.

The record, in plain words, names:

| Item | What it settles |
|---|---|
| Sponsor | The named person inside the organisation who owns the test |
| Test users | The exact people, or the exact bounded rule, who may be recipients |
| Test targets | The hosts, accounts, and services in scope |
| Permitted vectors | Each family of first step that may be tried, listed explicitly |
| Forbidden vectors | Everything not listed — forbidden by default |
| Pretext rules | Which story themes are allowed, and which are banned outright |
| Time windows | When delivery may happen, and the blackout periods when it may not |
| Stop conditions | The events that halt everything immediately |
| Cleanup duties | Every artefact, account, and rule to remove afterwards |
| Disclosure plan | How and when the people tested are told it was an exercise |

The rules that follow from that record are not fine print:

- A general penetration-test permission does **not** automatically
  include testing that involves staff as recipients. Staff-facing
  testing must be named, by someone with authority over those
  people, or it does not happen.
- The proof is always the smallest one that works: a benign
  <mark>proof-of-concept</mark> artefact that reports back "code
  ran here, as this test user, at this time" — and does nothing
  else. It does not harvest real credentials, does not persist
  beyond the test window, and carries a kill condition after which
  it stops.
- A click is not a compromise. Delivery, engagement, execution,
  and an established foothold are separate stages, reported
  separately, because each stage is a place a control could have
  stopped the story — and often did.
- If a message reaches someone outside the recorded list, the
  exercise stops, the sponsor is told, and cleanup comes before
  reporting. Non-targets are never acceptable collateral.

> [!IMPORTANT]
> Notice what the gate does to the shape of the work. The operator
> does not ask "what is the cleverest way in?" but "which of the
> permitted families, against the named targets, answers the
> sponsor's question with the smallest provable step?" Initial
> access, done professionally, is a controlled delivery problem —
> not a creativity contest.

## The first step across the line

> **The big idea:** Every incident has a first step, and that
> step is a category of event — not a mystery, and rarely a
> miracle of skill.

Strip any famous intrusion down to its first minute and a plain
shape appears. Something crossed: a message was believed, a door
was found unlocked, a real key was used by the wrong hands, a
trusted delivery carried something extra, a window was climbed
through. The result of that crossing is a <mark>foothold</mark> —
the first small, evidenced presence inside: code that ran once on
one machine, a session signed in as one account, a beachhead from
which everything later in the incident becomes *possible* but
none of it yet *done*.

That distinction — possible versus done — is the key to reading
this stage honestly. Initial access does not steal the data, does
not encrypt the servers, does not move sideways through the
network. Those are later tactics with their own names, their own
chapters, and their own authorization. Initial access is only the
door. But it is the door everything else must walk through, which
is why both attackers and defenders organise so much of their
thinking around it.

The public map of the door is <mark>MITRE ATT&CK</mark> — the
freely published catalogue, maintained by the MITRE Corporation,
that names the tactics and techniques observed in real intrusions
so that attackers' behaviour, defenders' detections, and testers'
exercises can all be described in one shared vocabulary. In that
map, initial access is tactic <mark>TA0001</mark>: the first
tactic in the Enterprise matrix, sitting after reconnaissance
(watching from outside) and resource development (preparing the
tools and infrastructure), and before execution, persistence, and
everything darker. When a report anywhere in this Library says
"TA0001," it means this chapter's subject: the crossing itself.

```mermaid
flowchart LR
    A["Reconnaissance - watching from outside"]
    B["Resource development - preparing the delivery"]
    C["Initial access - the first step across the line"]
    D["Execution - code runs inside"]
    E["Everything after - persistence and movement"]
    A --> B
    B --> C
    C --> D
    D --> E
```

> [!TIP]
> Read ATT&CK the way you would read a field guide, not a
> leaderboard. A technique ID is not a score and not a recipe; it
> is a shared name — "this is the shape of thing that happened" —
> so that the person who tested it, the person who must detect it,
> and the person who must fix it are all pointing at the same
> animal.

## Reading the map: the TA0001 families

> **The big idea:** The whole tactic fits on one page — a short
> list of families, each with a recognisable shape and a place
> where defenders watch.

ATT&CK divides TA0001 into techniques, and the techniques gather
naturally into families — groups that share a shape and, more
usefully, share a defence surface. The rest of this chapter walks
the families one at a time, but here is the whole map first, in
the order the chapter will take them:

| Family | ATT&CK techniques | The shape in one line |
|---|---|---|
| Phishing | T1566 and its sub-techniques | A message persuades a person to open the door |
| External remote services | T1133 | A door built for remote entry is found reachable |
| Valid accounts | T1078 | A real key is used by the wrong hands |
| Supply chain compromise | T1195 and its sub-techniques | The intruder arrives inside something trusted |
| Exploit public-facing application | T1190 | A window on the internet-facing wall is climbed |
| Trusted relationship | T1199 | Someone else's legitimate access is borrowed |
| Drive-by compromise | T1189 | A visit to a web page does the delivery |
| Hardware additions | T1200 | A device is plugged in where it does not belong |
| Removable media | T1091 | A carried object crosses the line physically |

```mermaid
graph TD
    A["Initial access - TA0001"]
    A --> P["Phishing - the door knocked politely"]
    A --> R["External remote services - the door left unlocked"]
    A --> V["Valid accounts - a real key in wrong hands"]
    A --> S["Supply chain - arriving inside something trusted"]
    A --> X["Public-facing exploit - climbing through a window"]
    A --> T["Trusted relationship - borrowed legitimate access"]
    A --> M["The smaller doors - hardware, media, drive-by"]
```

Two honest warnings about the map before we walk it. First, the
families overlap in real incidents: a phish steals a password, the
password becomes a valid-account sign-in, the sign-in reaches a
remote service. ATT&CK names the technique that *produced the
foothold* as the initial access; the chain before it is delivery,
and the chain after it belongs to later tactics. Second, the map
is descriptive, not exhaustive by magic — it is built from
observed intrusions, and it grows as new ones are published. What
it gives you is a vocabulary the whole profession shares.

```diff
- Initial access means elite hacking
+ Most initial access is a password, a phish, or an unpatched edge box
```

## Family one — phishing: the front door knocked politely

> **The big idea:** Phishing does not break the door down; it
> persuades someone inside to open it — which is why it tests
> people, procedures, and mail controls in a single chain.

<mark>Phishing</mark> is the family every reader already half
knows: a message — mail, chat, text, or a voice call — crafted to
make a person do the one thing the sender cannot do from outside:
open the attachment, follow the link, approve the sign-in, read
out the code, reset the password. ATT&CK files it as T1566 and
divides it by cargo and channel: spearphishing attachment
(T1566.001), spearphishing link (T1566.002), spearphishing via a
service such as a chat platform (T1566.003), and spearphishing
voice (T1566.004) — the phone call, aimed as often at a help desk
as at an ordinary user.

The word "spear" matters. The mass mail of legend — millions of
identical lures — is the least interesting form. The form that
opens real organisations is aimed: it knows the recipient's name,
their manager, their supplier, the document they were expecting.
That aiming is why this family sits at the junction of technology
and trust. The message itself may be technically unremarkable;
what it exploits is the ordinary human practice of believing that
a message which knows the details is the message it claims to be.

Follow one story at the level this chapter works at. A finance
clerk receives a message that looks like the supplier thread they
were already in — same subject line, a plausible sender, an
attachment named like the invoice they expected. Three separate
things now have to go wrong for the sender, in sequence, before
any foothold exists. The mail gateway has to let the message
through. The attachment has to survive sandboxing — the automated
detonation of suspicious files in a safe room — and reach the
inbox. And the clerk has to open it, and the endpoint controls
have to let whatever it carries actually run. The story can be
stopped at every one of those steps, and in well-run estates it
usually is. That is the honest picture: phishing is not a magic
spell, it is a chain — and chains are defended link by link.

> [!WARNING]
> The voice form deserves its own paragraph because its target is
> a **procedure**, not a person. Public incident analyses —
> including the 2023 intrusions against hospitality and gaming
> organisations widely attributed to the group tracked as
> Scattered Spider — repeat one pattern: the caller's real target
> was the help desk's reset procedure. If a password or MFA reset
> can be had for the price of sounding convincing, then the
> strongest password policy in the world is decoration. The
> control that defeats the call is procedural: independent
> verification — a callback to a registered number, a manager's
> approval, a waiting period — that no amount of urgency is
> allowed to skip.

Where defenders watch, for this family: the mail gateway's
verdicts and the authentication results behind them (SPF, DKIM,
and DMARC — the trio of standards that let a receiver check
whether a message may speak for its claimed domain); the sandbox
and the attachment-type policy, because a family tree of lure
formats — macro documents, disk images, notebooks, shortcut
files, HTML that assembles its cargo in the browser — is really a
history of defenders blocking one format and senders adopting the
next; link rewriting and time-of-click analysis at the proxy; and
above all the reporting path, because a phish reported by a person
in five minutes is a detection no filter had to make. The skill
counts a fast, blameless report as a control in its own right,
and so should you.

> [!TIP]
> In an authorised exercise, this family is tested in stages and
> reported in stages — sent, delivered, engaged, executed — never
> collapsed into one frightening percentage. "Eight percent
> clicked" tells a sponsor almost nothing. "The gateway stopped
> the attachment family entirely; the link family reached the
> inbox; the simulated sign-in page collected a submission event
> from a test account, and phishing-resistant MFA refused the
> replay" tells them exactly which links of the chain held.

## Family two — external remote services: the door left unlocked

> **The big idea:** Some doors are built to be opened from the
> internet — the failure is not that they exist, but that they
> were left reachable, weakly guarded, or simply forgotten.

Organisations deliberately publish ways in: the VPN gateway the
staff connect through, the remote desktop service, the Citrix or
web portal, the supplier's support tunnel. ATT&CK calls the use
of these from outside <mark>external remote services</mark>,
T1133. Nothing about the door itself is a bug. It is a door —
designed, documented, and necessary. The initial-access story
begins when the door is reachable by everyone on the internet
while being guarded as if only staff would ever try it: no
multi-factor authentication, a password policy from another
decade, or an exposure nobody in the building remembers approving.

This family is where <mark>exposure management</mark> earns its
keep: the unglamorous discipline of continuously inventorying
what your organisation actually shows to the internet and
comparing it with what you meant to show. The gap between those
two lists is where this family lives. Edge appliances — the VPN
and gateway boxes on the boundary — deserve a special mention,
because they combine maximum reachability with minimum
visibility: endpoint detection does not run on them, their logs
are often collected late or never, and a flaw in one is a flaw in
the wall itself. "The edge box was the way in" has become one of
the most repeated sentences in incident reporting.

Notice the partnership between this family and the next. An
exposed remote service guarded by passwords alone is not, by
itself, a foothold — someone still has to present a credential
the service accepts. That is usually supplied by family three.

## Family three — valid accounts: walking in with a real key

> **The big idea:** The quietest first step of all is a sign-in
> that is, in every technical respect, correct — right account,
> right password, wrong hands.

ATT&CK's T1078, <mark>valid accounts</mark>, is the family that
breaks beginners' mental model of hacking, because there is no
exploit in it at all. The system is not tricked. It is *obeyed*:
presented with a genuine credential, it does exactly what it was
built to do. The failure happened earlier and elsewhere — a
password reused from a breached site, a password weak enough to
fall to methodical guessing, a credential handed over to a
phishing page, a default vendor password never changed on a
device nobody inventoried, a help-desk reset granted to a
convincing caller.

At concept level, the guessing shapes have names worth knowing as
vocabulary. *Password spraying* is the patient inversion of brute
force: instead of many passwords against one account (which trips
lockouts and alarms), the guesser tries one or two very common
passwords against *many* accounts, staying under each account's
lockout threshold — a shape designed around the defender's most
obvious control, which is why the defence is not lockouts alone
but detection that correlates attempts *across* accounts, plus
<mark>MFA</mark> — multi-factor authentication, the second proof
beyond the password — which turns a correct password from a key
into merely half of one. *Credential stuffing* is the replay of
username-and-password pairs harvested from other breaches, on the
bet that people reuse passwords; the defence is the same MFA,
plus screening new passwords against known-breached lists.

> [!IMPORTANT]
> The detection problem of this family is that the event itself
> looks legitimate — because, mechanically, it is. What betrays
> it is context: a sign-in from a geography the account has never
> touched, at an hour it never works, on a device it has never
> used, followed by behaviour the account never shows. Defenders
> call the strongest form of that context an *impossible journey*:
> two sign-ins too far apart in place and too close in time for
> any traveller to have made both. This is why identity logs —
> the identity provider's record of every sign-in — are the crown
> jewels of this family's detection surface, and why MFA coverage
> is measured per account and per service, never as an average: an
> estate that is "95 percent MFA" has named, precisely, the five
> percent an intruder will use.

```diff
- A successful sign-in means the person is who the account says
+ A successful sign-in means a credential was presented — context decides whether to believe it
```

## Family four — supply chain and trusted relationships: arriving inside something trusted

> **The big idea:** The most efficient door is the one the
> organisation opens itself, on schedule, for something it
> trusts.

Every organisation ingests a river of other people's work:
software updates, libraries and dependencies, vendor tools,
managed services, templates, installers. <mark>Supply chain
compromise</mark> — T1195, with sub-techniques for dependencies
and for the software supply chain itself — is the family in which
the intruder's work is done *upstream*, and the victim's own
trusted process carries the result inside: the update mechanism
installs it, the build system compiles it in, the administrator
deploys it with full privileges and a clear conscience. The
public landmark is the 2020 SolarWinds incident, in which a
tampered software update was distributed through the vendor's own
channel to thousands of organisations — studied in this Library's
history wing as the moment supply-chain risk stopped being
theoretical.

The family's close cousin is the <mark>trusted relationship</mark>,
T1199: not a *thing* the organisation trusts but a *party* — the
managed service provider, the support vendor, the partner firm —
whose accounts and access routes legitimately reach inside. To
compromise the provider can be to inherit every client's trust in
it at once, which is why provider access is its own detection
surface: vendor accounts that are standing rather than
time-boxed, vendor sign-ins that nobody reviews, federation trust
configured once and forgotten.

Where defenders watch: dependency pinning and provenance checks
in the build — verifying that the component you compiled is the
component its publisher released; signing and approval workflows
on the update path; an inventory of who can reach in from outside
and a calendar that says when they may; and the same identity
logging as family three, because a trusted relationship, at the
moment of use, *is* a valid account with an unusually good story.

> [!NOTE]
> In authorised work this family is demonstrated with test
> packages, test consumers, and simulated vendor paths only — a
> controlled proof that the trusted channel *would* carry the
> artefact. Nobody poisons a real feed to make a point; the
> simulation is the finding, and the report says plainly that it
> was one.

## Family five — exploiting the public-facing application: climbing through a window

> **The big idea:** No person needs to be persuaded and no
> password needs to be known — the application itself, offered to
> the whole internet, contains the way in.

Every organisation publishes applications: the customer portal,
the shop, the API, the webmail, the edge appliance's own web
interface. <mark>Exploit public-facing application</mark>,
T1190, is the family in which a flaw in one of those applications
is used directly from outside. It is the family this Library's
web branch teaches from the inside — the injection walkthrough on
that branch follows one bug from first suspicion to proper fix,
and the window-climbing here is often that same bug seen from the
street: the flaw the web branch studies as a coding mistake, this
branch meets as a way in. If the families before this one mostly
persuade people or present keys, this one persuades a *program* —
with input shaped so that the program does something its authors
never intended.

Two properties make this family disproportionately serious. The
first is that no user action is required: there is no clerk who
might report the message, no sign-in that might look impossible.
The second is where the foothold lands. A public-facing
application runs with the privileges of its service account, on a
machine that sits — by design — at the boundary between the
internet and the internal network, trusted by things behind it.
The detection surface matches: the web application firewall's
verdicts, the application's own logs, file-integrity watching for
the web-shell artefacts this family classically leaves, and above
all *patch latency* — the honest measurement of how long known,
published flaws remain reachable on your edge after the fix
exists. Public exploitation of edge and application flaws often
begins within days of disclosure, which converts patching from
housekeeping into a race the defender can measure precisely.

## The smaller doors: hardware, media, and the drive-by

> **The big idea:** Not every crossing is digital in origin —
> some arrive in a pocket, and some arrive in a browser tab.

Three families complete the map. They are smaller in the
statistics and worth knowing precisely because a defence built
only for the big five will not see them.

**Hardware additions** (T1200) are the physical form: a device —
a rogue access point, a planted implant, an innocent-looking
cable with a payload inside — connected to the internal network
by hand. The crossing is physical, so the detection is physical
and administrative: network access control that asks a new device
what it is before giving it a network, switch and wireless logs,
and the simple discipline of noticing hardware nobody bought.

**Replication through removable media** (T1091) is the carried
crossing: the labelled-or-unlabelled USB device, the found drive
in the car park of legend. Modern estates answer it with device
control — policy that decides which removable media may mount at
all, and what may run from it. In authorised exercises the media
is labelled test media, placed or handed over under agreed rules,
and a pick-up is reported as exactly that stage and no more.

**Drive-by compromise** (T1189) is the crossing that happens in a
browser tab: the visit itself delivers. Its historical form —
exploit kits fingerprinting a browser and serving a matching
flaw — has faded as browsers hardened and patched themselves into
moving targets; its modern form is social engineering *inside*
the page: the fake update prompt, the fake verification step that
instructs the visitor to paste a command into a dialog to "prove
they are human." No exploit is involved in that second form at
all; the page persuades the person to run the delivery
themselves, which makes it a cousin of phishing wearing a web
page's clothes. The controls that break it are browser
management, download scanning, script control, and the same
reporting culture as family one.

```mermaid
flowchart TD
    A["A delivery reaches a person or a system"]
    B["Stage one - delivered"]
    C["Stage two - engaged"]
    D["Stage three - executed or signed in"]
    E["Stage four - foothold established"]
    F["The story stops here if any control fires"]
    A --> B
    B --> C
    C --> D
    D --> E
    B --> F
    C --> F
    D --> F
```

## The whole map on one page

> **The big idea:** Each family has a recognisable look and a
> named place where defenders watch — learn the pairs and you can
> read most incident reports ever published.

| Family | What it looks like | Where defenders watch |
|---|---|---|
| Phishing | A message carrying an attachment, a link, or a request | Mail gateway, sandbox, proxy, the report button |
| External remote services | Sign-in attempts against the VPN, portal, or remote desktop from outside | Gateway logs, MFA policy, the exposure inventory |
| Valid accounts | A correct sign-in with impossible context | Identity provider logs, impossible-journey alerts |
| Supply chain | A trusted update, package, or template behaving strangely | Build provenance, signing checks, update approval |
| Trusted relationship | A vendor or provider account used at odd hours or in odd ways | Vendor access review, federation logs |
| Public-facing exploit | Strange requests, then stranger files, on an internet-facing app | WAF, application logs, file integrity, patch latency |
| Drive-by | A browser visit that prompts, downloads, or instructs | Proxy, browser policy, download scanning |
| Hardware additions | A new device on the internal network that nobody bought | Network access control, switch and wireless logs |
| Removable media | An unknown device mounted, a file run from it | Endpoint device control, mount and execution logs |

Read the table column by column and a second lesson appears. The
middle column is a list of *stories*; the right column is a list
of *instruments* — and no single instrument covers more than a
few rows. There is no box a defender can buy that watches the
whole map; there is only coverage, family by family, with the
gaps known and admitted. Most real post-incident reviews are the
story of one row whose instrument was missing, unmonitored, or
believed to be someone else's job.

## Why defenders obsess over this stage

> **The big idea:** Initial access is the cheapest place to stop
> an intrusion, because every later stage depends on it having
> succeeded.

Consider the economics from the defender's chair. After the
foothold, the intruder's options multiply: persistence,
escalation, sideways movement, collection, exfiltration — each
with its own techniques, each needing its own detections, spread
across every machine in the estate. Before the foothold, there
is exactly one event to prevent, and it must cross a boundary the
defender can instrument: the mail gateway, the identity provider,
the edge, the build pipeline. Stopping the story at stage one is
not merely tidier; it is orders of magnitude cheaper than
stopping it at stage nine, and it is the only stage at which a
single control — MFA enforced, an edge patched, a gateway tuned —
can retire an entire class of incident before it begins.

That is the logic behind the stage model the skill insists on.
Delivered, engaged, executed, established: four stages, and the
defender wins if *any* stage is interrupted. The intruder must
run the table; the defence needs one link of the chain. Public
guidance says the same in plainer language: CISA's advisories on
routinely exploited initial-access vectors read, year after year,
like this chapter's table of contents — weak or missing MFA,
unpatched edge devices, exposed remote services, phishing —
because the same few first steps keep opening the same many
organisations.

> [!IMPORTANT]
> The obsession has a shadow side worth naming: because this
> stage is the cheapest to stop, it is tempting to report it as
> the whole problem. It is not. A defence that *only* guards the
> door has no answer for the day the door is opened legitimately —
> by a stolen session, an insider, a trusted channel. The map in
> this chapter is the first page of defence, not the only one;
> the branches that follow this one exist because intrusions that
> get in must still be caught.

## The detection surface, family by family

> **The big idea:** Detection at this stage is mostly the
> discipline of keeping four kinds of record — and actually
> reading them.

Gather the right-hand column of the families table and four
instruments do most of the work across the whole map.

**Mail and message gateways** see family one arrive. Their
verdicts — authentication results, sandbox detonations, link
rewrites — are only detections if someone reviews the pattern:
one blocked lure is noise; forty variants of it in a morning is a
campaign, and the gateway log is where that becomes visible.

**Identity logs and MFA** see families two and three, and the
moment of use of family four's trusted accounts. The defender's
questions are concrete: which accounts and services still lack
MFA, which sign-ins arrived with impossible context, which resets
were granted and on what proof. A real defensive query against an
identity provider's sign-in log, in the KQL shape used by
Microsoft's Sentinel and Defender tooling, looks like this —
hunting exactly the valid-account shape, successful sign-ins
whose context changed country:

```kusto
SigninLogs
| where ResultType == 0
| where LocationDetails.countryOrRegion != ""
| summarize SignIns = count(), Accounts = dcount(UserPrincipalName) by LocationDetails.countryOrRegion, AppDisplayName
| order by SignIns desc
```

The query is deliberately ordinary. That is the point: most
initial-access detection is not exotic analytics, it is routine
questions asked of complete logs, on a schedule, by someone who
knows what the answers usually look like.

**Exposure management** sees family two and the reachable half of
family five before anyone knocks: the continuous inventory of
what is actually on the internet, diffed against what should be.
Every entry in the diff is a first step waiting for its intruder,
and closing it costs a configuration change rather than an
incident.

**Application and edge logging** sees family five and the
hardware rows: WAF verdicts, application errors that change shape
under probing, file-integrity alerts on web roots, mount and
device events on endpoints. The common failure is not absence of
logs but absence of collection — the edge appliance whose logs
nobody forwarded is families two and five's favourite hiding
place.

> [!WARNING]
> A pattern runs through all four instruments: the control
> existed, and the *watching* did not. Gateways nobody reviewed,
> MFA deployed but not enforced on the legacy protocol, an
> exposure scan run once a year, logs written to a disk on the
> device itself. When you read an incident report, ask of every
> control not "was it present?" but "was it watched?" — the
> difference between those two questions is most of this chapter.

## The emulation frame: rehearsing the first step

> **The big idea:** Red teams rehearse this stage first, and only
> inside written scope — because the rehearsal is only useful if
> it is as bounded as the real thing is not.

Why rehearse a first step at all? Because every defence in this
chapter is a claim — "the gateway would stop that," "MFA covers
that service," "the desk would never reset on a caller's word" —
and claims about controls are hypotheses until something tests
them. The red team's first-step exercise is the experiment: a
bounded, sponsored, proof-of-concept delivery against named test
users and targets, measuring which stages the controls stop and
which they wave through. The professions split, as the history
wing tells it, precisely over this point: the people who rehearse
intrusions for a living do so under contract, with sponsors,
stop conditions, and a duty to disclose and clean up — the
paperwork is not decoration on the profession, it *is* the
profession, the thing that separates the rehearsal from the crime
it mirrors.

The exercise, at the level of shape, runs in the order the skill
prescribes: design and authorise; build engagement infrastructure
that can be logged and retired; build the smallest
proof-of-concept artefact; deliver in a controlled wave to the
recorded list; confirm and bound whatever foothold the proof
establishes — and stop there, because what comes after the
foothold is a different phase with its own authorization; then
close, clean up, verify the cleanup, and disclose to the people
tested, under a no-blame rule agreed before the first send.

```diff
- The exercise proves the testers are cleverer than the staff
+ The exercise proves which controls held, which failed, and at which stage
```

> [!NOTE]
> Negative results are findings too. A wave the gateway stopped
> cold, a reset the desk refused, a sign-in MFA turned away —
> each is evidence a control works, recorded with the same care
> as a success, because the sponsor paid for a map of the chain
> and a held link is part of the map.

## The mistakes that undo good reading

> **The big idea:** Most errors about this stage are stage
> errors — calling a click a breach, or a delivery a compromise,
> and frightening or reassuring the wrong people.

The misreadings worth unlearning, several of which this chapter
has already flagged in passing:

- **Upgrading stages in the telling.** Opens reported as
  compromises, clicks as breaches, a delivered message as an
  intrusion. Each stage is reported as what it is, with its
  denominator: executed out of delivered, never a bare percentage
  of an unstated base.
- **Blaming the person at the end of the chain.** A path that
  three controls should have broken earlier is a controls finding
  that happens to end at a person. Reports name stages and gaps;
  individuals are named only under a rule agreed with the sponsor
  beforehand.
- **Mistaking the simulation for the thing.** A supply-chain
  exercise that used a test package proves the channel would carry
  a test package. The report says so, plainly, and does not let
  the narrative borrow the real incident's weight.
- **Assuming the map is the territory's edge.** TA0001 is the
  observed map. A first step that fits no row is not impossible;
  it is unpublished. Defenders who can only see the nine rows will
  meet the tenth as a surprise.
- **Treating this stage as the whole defence.** The door matters
  most and first — and the estate still needs the later chapters,
  for the day the door is opened by a key nobody stole because it
  was issued to the wrong trust in the first place.

```diff
- If we stop every known first step, we are safe
+ Stopping first steps is the cheapest defence — and only the first layer of it
```

## The story, retold in one breath

> **The big idea:** Every incident has a first step; learn its
> nine shapes and where each is watched, and you can read the
> first page of any intrusion ever reported.

> An outsider becomes an insider through one of a short list of
> doors: a message that persuades, a remote door left unlocked, a
> real key in wrong hands, a trusted delivery or a trusted party,
> a window in the public wall, a visit, a device, a carried drive.

That is the whole map. Everything in this chapter is commentary
on it: the gate that makes rehearsing it lawful, the stage model
that keeps its telling honest, the four instruments that watch
its crossings, and the reason defenders organise around it —
because it is the one moment where a single working control ends
the entire story that follows. The branches after this one begin
where this one stops: with the foothold established and the
question changed from "how did they get in?" to "what happens
next?" Learn to ask the first question precisely — which family,
which stage, which control, watched by whom — and you hold the
first page of every incident report in one habit of mind.

## Sources & references

- MITRE ATT&CK — Tactic TA0001, Initial Access. The public map
  this chapter is built on: the technique and sub-technique list
  (T1566, T1133, T1078, T1195, T1190, T1199, T1189, T1200, T1091)
  with observed-procedure examples and mitigations per technique.
  https://attack.mitre.org/tactics/TA0001/
- CISA — Advisory AA22-137A, "Weak Security Controls and
  Practices Routinely Exploited for Initial Access" (2022, with
  partner agencies). The public advisory whose list of routinely
  exploited first steps — missing MFA, unpatched edge systems,
  exposed services, phishing — mirrors this chapter's families.
  https://www.cisa.gov/news-events/cybersecurity-advisories/aa22-137a
- CISA — Known Exploited Vulnerabilities Catalog. The maintained
  list of flaws known to be exploited in the wild, heavily
  weighted toward the public-facing and edge systems of family
  five, with required remediation dates for US federal agencies.
  https://www.cisa.gov/known-exploited-vulnerabilities-catalog

The full reference for everything in this chapter — the complete
authorization record, delivery design at proof-of-concept level,
the evidence and reporting chain, defence notes by stage, and the
full ATT&CK mapping table — is the skill file linked at the top:
[Arsenal/infrastructure/offensive-initial-access/SKILL.md](../../../Arsenal/infrastructure/offensive-initial-access/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
