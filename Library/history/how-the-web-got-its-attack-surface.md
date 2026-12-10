# How the Web Got Its Attack Surface: Every Convenience Added a Door

*You are here: Library ▸ History — back to the [History wing index](README.md) · [Library front door](../README.md)*
**Level:** <kbd>Going deeper</kbd> — this chapter assumes the trunk's opening chapter and tells the story behind the web branch.

```mermaid
flowchart LR
    A["Library"]
    B["History"]
    C["How the Web Got Its Attack Surface"]
    A --> B
    B --> C
```

Chapter 01, [How the Web Works](../01-foundations-how-the-web-works.md),
showed you the modern web as a finished machine: DNS, connections,
HTTP, cookies, databases, caches, fleets of servers. It ended with a
short version of the history — documents, then applications, then
scale — and this chapter is that history told properly, at walking
pace, with dates.

The story has a shape, and the shape is the lesson. The web did not
begin dangerous and get safer, and it did not begin safe and get
ruined. It began *small*: a way for physicists to share documents.
Then, one era at a time, it gained a capability people genuinely
wanted — forms, memory, programs in the page, shops, live updates,
machine-to-machine data, applications that feel like desktop
software. Every capability was a door cut into a wall that had
previously been solid. And every door, sooner or later, was walked
through by someone it was not built for.

That growing set of doors has a name you already own from the trunk:
the <mark>attack surface</mark> — everything about a system that an
attacker can reach, prod, or feed input to. This chapter is the
story of how the web's attack surface grew, door by door, and of
the attack families that were born each time a door opened. When
you finish, the web branch of this Library will stop looking like a
list of unrelated tricks. It is a family tree, and this is the
family history.

**Before you start:** Read trunk chapter 01,
[How the Web Works](../01-foundations-how-the-web-works.md), first.
This chapter assumes its whole journey — the request, the response,
the cookie, the database behind the page — and asks a different
question of the same machine: *when did each part arrive, and what
did its arrival make possible for an attacker?* No tools are needed;
this is a reading chapter.

**Where this leads:** Straight into the [web branch](../web/README.md).
Each era below ends by naming the twig of that branch that teaches
its attacks in full — injection, browser-side, server-side, and
application logic — so you can climb from the story to the substance
whenever you are ready.

> [!NOTE]
> **At a glance:** The web grew in eras, and each era added exactly one kind of power.
> Static pages could only be read; forms made servers *run* input; cookies gave the web memory; JavaScript put code in the browser; databases put the crown jewels behind the page; AJAX moved logic to the client; APIs removed the human from the conversation; and the modern ecosystem scattered trust across third parties.
> Every attack family in the web branch was born in one of these eras — and none of them has ever fully died.

> [!NOTE]
> **A note on "firsts":** History chapters are full of claims like "the first SQL injection" or "the first hacker," and most of them are softer than they sound.
> Records from the early web are incomplete, terminology was coined after the fact, and several people often discovered the same thing independently.
> Where this chapter names a first, it names the *commonly cited* public record — the write-up or advisory the field itself points to — and says so.
> Treat every "first" here as "first in the surviving public writing," not as a court verdict.

## The map in one table

> **The big idea:** Eight eras, eight new powers, eight families of trouble — and the table below is the whole chapter in miniature.

Before the walking tour, here is the whole argument on one screen.
Read the middle column as a list of gifts and the right column as
the price of each gift. Neither column is an accident; the price
was not a bug in the gift but a consequence of it, usually visible
in hindsight within a few years of the gift arriving.

| Era | What arrived | What it opened |
|---|---|---|
| 1991–93 | Static pages: documents fetched and displayed | Defacement — changing what a page said |
| 1993–95 | CGI and forms: the server runs input | The first injection-shaped problems |
| 1994 | Cookies and sessions: the web gains memory | Session theft and session fixation |
| 1995 | JavaScript and the dynamic page | Cross-site scripting (XSS) and browser-side attacks |
| Late 1990s | Database-backed applications | SQL injection and mass data theft |
| 2000s | E-commerce, Web 2.0, AJAX | Access-control and business-logic flaws |
| 2010s | APIs and JSON | The API attack family: broken authorisation at machine speed |
| 2010s–now | SPAs, mobile backends, cloud | Stolen tokens, third-party scripts, supply-chain compromise |

And here is the same growth drawn as a flow — each era standing on
the previous one's shoulders, each carrying everything earlier eras
built, doors included:

```mermaid
flowchart LR
    A["1991: static pages"]
    B["1993: CGI and forms"]
    C["1994: cookies"]
    D["1995: JavaScript"]
    E["Late 1990s: databases"]
    F["2005: AJAX and Web 2.0"]
    G["2010s: APIs and JSON"]
    H["Now: SPAs and cloud"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

> [!TIP]
> Keep one habit while reading: for each era, ask *"what can a stranger now cause this system to do that they could not cause before?"*
> That single question, asked era by era, generates almost the entire web branch by itself.

## Era 1 — Static pages (1991–93): documents, and almost no surface

> **The big idea:** A web that only serves finished documents gives an attacker almost nothing to push against — except the document itself.

The web was born at CERN, the European physics laboratory, where
Tim Berners-Lee proposed it in 1989 and built the first version in
1990–91: the first website, the first browser, and the first server
software, all running on his own workstation. In August 1991 he
announced the project publicly, and in April 1993 CERN placed the
web's technology in the public domain, free for anyone to use — the
decision that let it spread everywhere. The World Wide Web
Consortium's own history pages record this sequence, and it is the
anchor every later date in this chapter hangs from.

What was this first web *for*? Documents. A page was a file, written
by hand, sitting on a server. Your browser asked for it; the server
sent the file; your browser displayed it. There was nothing to log
in to, nothing to buy, nothing to submit. The page did not know who
you were and did not care. Chapter 01 called this the era of
documents, and its machinery — addresses, HTTP, the browser — was
designed, in that chapter's words, for public documents among
trusting academics.

Now ask the era's question: what could an attacker *do* to such a
system? The honest answer is: very little, and it is worth feeling
how little. There was no input to speak of, so there was nothing to
inject. There were no accounts, so there was nothing to steal. There
was no memory, so there was no session to hijack. The server's whole
job was handing out copies of files it was happy for anyone to read.

The era's characteristic crime followed directly from that shape:
<mark>defacement</mark> — breaking into the server itself, by some
flaw in the machine or its other software, and *changing the file*,
so that every visitor saw the attacker's message instead of the
owner's. Defacement is vandalism, not burglary: nothing is taken,
but the wall now says what the vandal wrote. It remained the most
visible form of website attack for years afterward, precisely
because for a long time it was close to the only form there was.

> [!IMPORTANT]
> Do not mistake the small surface for good design. The early web was not secure because its builders were wise about security; it was hard to attack because it could barely *do* anything.
> The lesson that repeats through this whole chapter is the reverse of the usual one: attack surface is not added by carelessness. It is added by *capability* — and capability is what everyone, builders and users alike, was asking for.

**Where this era lives in the web branch:** mostly as the baseline.
Every twig of the [web branch](../web/README.md) describes something
this era did not have. When a modern chapter says "the server
trusted the input," picture this era's server, which never received
input at all, and you will feel how far the ground moved.

## Era 2 — CGI and forms (1993–95): the server starts running input

> **The big idea:** The moment a server stopped merely handing out files and started *acting on* what visitors sent, input became instructions — and the injection shape was born.

A web of read-only documents could show you a catalogue but could
not take your order. The fix arrived in 1993 with the first widely
used mechanism for server-side programs: the
<mark>Common Gateway Interface</mark>, universally shortened to
<mark>CGI</mark>. CGI was a simple bargain. The server receives a
request; instead of fetching a file, it *runs a program* — written
by the site's owner, in whatever language they liked — hands the
program the visitor's input, and sends back whatever the program
prints. Guestbooks, search boxes, counters, and the first order
forms all ran this way.

At almost the same moment, HTML gained the form: fields a visitor
could type into, and a button that sent the typing to the server.
Chapter 01 walked you through a form submission in slow motion —
the POST request, the encoded body, the server acting on it. CGI is
what was waiting at the other end of that request in 1995.

Feel the ground shift. In era 1, everything the server sent was
written by the server's owner. In era 2, part of what the server
*does* is determined by text a stranger typed. The program takes
that text and does things with it: prints it, stores it, searches
with it — and, fatefully, sometimes builds *commands* out of it.
Early CGI programs routinely glued visitor input into commands for
the machine's own shell or into queries and file paths, on the
assumption that input would be the kind of thing the form was
asking for: a name, a date, a search word.

But input is just text, and text can contain anything — including
the punctuation and keywords of the command language on the other
side. A visitor who typed, into an innocent search box, characters
that the receiving program treated as *the start of a new command*
had discovered the shape that dominates web security to this day:
data crossing a boundary and being obeyed as instructions.

```diff
- A form field contains the kind of data the form asks for
+ A form field contains whatever the sender chose to type — and the receiving program cannot tell data from instructions unless it was built to
```

> [!WARNING]
> The era's programs were not stupid; they were *first*. Nobody had yet built the mental category "hostile input" for a web form, because the web's population was still small and mostly collegial.
> The category had to be invented, painfully, incident by incident — and the invention is a large part of what this Library teaches.

**Where this era lives in the web branch:** the
[injection twig](../web/injection/sql-injection-walkthrough.md) is
this era's direct descendant. SQL injection, met properly in era 5
below, is the CGI mistake wearing a database's clothes: input glued
into a command language and obeyed. Every injection chapter in the
branch is a variation on the sentence this era taught the field:
*never let data become instructions by accident.*

## Era 3 — Cookies (1994): the web gains memory, and memory can be stolen

> **The big idea:** HTTP forgets everything, so the web invented a ticket the browser presents automatically — and from that moment, presenting someone else's ticket became a way to *be* them.

Chapter 01 explained the problem in its modern form: HTTP is
stateless, each request handled as if the two machines had never
met, yet shops need to know that the person paying is the person
who filled the basket. The solution arrived in 1994, when
Lou Montulli, an engineer at Netscape — then the company building
the web's dominant browser — invented the
<mark>cookie</mark>: a small name-and-value note a server asks the
browser to store and present on every later visit. Montulli's own
account of the invention, and Netscape's contemporary
specification, are the primary sources for this date, and the
mechanism they describe is recognisably the one in chapter 01,
cloakroom ticket and all.

Cookies made the modern web possible. On their back rode the
<mark>session</mark>: the server's ledger entry — who you are,
what is in your basket, what you may do — filed under the random
value on your ticket. Logins, baskets, preferences, "keep me signed
in": all of it is this one 1994 mechanism, still running.

But read chapter 01's consequence list again with historical eyes.
*Whoever presents the ticket is treated as its owner.* The server
cannot see your face; it sees the ticket. So the day sessions were
born, two attack ideas were born with them, as twins:

- **Session theft.** If the ticket's value can be copied — sniffed
  from an unencrypted connection, lifted by a script, read from a
  shared machine — the copy works exactly like the original. The
  attacker does not need your password. They need your ticket,
  which your browser presents automatically and which, in the early
  web, travelled in plain text on postcards.
- **Session fixation.** The mirror trick: instead of stealing a
  ticket, the attacker *issues* one — plants a known session value
  in the victim's browser before login, then simply waits for the
  victim to log in and give that known ticket a real identity, and
  presents the same value from their own machine.

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as Server
    B->>S: "Log in: my name and password"
    S-->>B: "Set-Cookie: session = a long random value"
    B->>S: "Cookie: session = that value, with every request"
    S-->>B: "The page, as you, still logged in"
```

> [!NOTE]
> Notice what kind of flaw these are. Nothing is broken; no code is tricked into misbehaving.
> The system works exactly as designed — and the design says a bearer instrument *is* an identity. The defences that grew up around sessions (the `HttpOnly`, `Secure`, and `SameSite` fine print from chapter 01, ticket rotation at login, short lifetimes) are all patches on that one design sentence.

**Where this era lives in the web branch:** the browser-side twig of
the [web branch](../web/README.md) carries the session's modern
family — attacks that ride the browser's automatic presentation of
the ticket, and the cookie defences that answer them. Whenever a
chapter there talks about what the browser attaches without being
asked, it is talking about 1994.

## Era 4 — JavaScript (1995): code moves into the browser

> **The big idea:** A page stopped being a document the browser displays and became a program the browser runs — and any program that handles other people's text can be made to run an attacker's text instead.

In 1995, Netscape shipped a scripting language for its browser —
created by Brendan Eich and launched under the name
<mark>JavaScript</mark> — that let a page contain small programs
which the browser would execute as the page loaded and as the
visitor clicked, typed, and scrolled. Pages stopped being fixed at
the moment the server sent them. They could react, validate,
rearrange themselves, and fetch more material without a reload.

Chapter 01 put the consequence plainly: the browser "runs other
people's programs," and the page you see is often built inside your
browser by the site's code. Era 4 is when that sentence became true,
and it changed *whose* machine an attack could happen on. Eras 2
and 3 attacked the server, or the ticket. Era 4's attacks happen in
*your* browser, using *your* login, under the authority of a site
*you* trust.

The family's founding member works like this. Sites began letting
visitors contribute text that other visitors would see: comments,
guestbook entries, profile names, reviews, forum posts. That text
is data — until a page *builds itself* out of it. If the site takes
a visitor's words and inserts them into the page as if they were
part of the page's own code, then a contribution that happens to
*be* code — a small script wearing a comment's clothes — will be
run by every later visitor's browser, in that site's name, with
that visitor's ticket attached to everything it does.

That attack is <mark>cross-site scripting</mark>, universally
shortened to <mark>XSS</mark>. The term itself was coined around
1999, as the technique spread; the moment it became a headline the
whole industry had to answer was February 2000, when the CERT
Coordination Center published advisory CA-2000-02, *Malicious HTML
Tags Embedded in Client Web Requests* — the document that told
every site builder, in official language, that unexamined visitor
input in a page was a weapon pointed at their own visitors. Both
facts are worth keeping in the shape given here: the *practice*
predates the *name*, which is exactly why the note on "firsts" at
the top of this chapter exists.

```diff
- Text a visitor contributes is content, and content is inert
+ Text a visitor contributes is inert only if the page keeps it as text — build the page out of it carelessly, and it runs as code in other visitors' browsers
```

> [!IMPORTANT]
> XSS also closed a loop with era 3. The session ticket from 1994 rides automatically with requests from your browser — and early cookies could be *read* by scripts running in the page.
> So one era's invention (code in the page) became the tool for stealing the previous era's invention (the ticket). Attack families in this field do not replace each other; they *compose*. The `HttpOnly` cookie flag exists precisely to break this particular composition.

**Where this era lives in the web branch:** the browser-side twig of
the [web branch](../web/README.md), alongside its cousins — the
attacks that abuse the browser's trust in a site and the site's
trust in the browser. The same-origin policy, chapter 01's core law
of the browser, is the wall this whole family spends its time
climbing, tunnelling under, or being handed a key to.

## Era 5 — Database-backed applications (late 1990s): the crown jewels move behind the page

> **The big idea:** Once the page became a window onto a database, a flaw in the page stopped costing a page — it cost the database.

Through the late 1990s the shape of a serious website changed
underneath its visitors. The pages were no longer written by hand
or merely decorated by programs; they were *generated*, on each
request, by an application that asked a database for the facts:
the products, the prices, the customer records, the messages. The
database became the centre of value — chapter 01's era of
applications — and the web page became a thin, public window onto
it, with a form for asking questions.

The era-2 mistake was waiting at the window. Applications built
their database questions the way CGI programs had built their
commands: by gluing the visitor's input into a sentence of a formal
language — here, SQL, the language databases are questioned in —
and handing the sentence over to be obeyed. A visitor who
understood the gluing could stop answering the question and start
*rewriting* it: ask for tables the page never offered, skip the
password check the page relied on, or read out the customer file
one careful question at a time. That is
<mark>SQL injection</mark>, and it turned a flaw in one page into
the loss of everything behind the page.

The public record the field points to is precise: in December
1998, the researcher writing as rain.forest.puppy published
*NT Web Technology Vulnerabilities* in Phrack 54, describing —
among other findings — how input to a web application could be
turned into control over its database queries. It is commonly
cited as the first public SQL injection write-up, and this chapter
keeps that phrasing deliberately: practitioners had surely tripped
over the shape before, but Phrack 54 is where the surviving public
writing begins, and the article's existence in a dated, checkable
archive is what makes the claim honest.

> [!WARNING]
> SQL injection is the clearest proof in this chapter that old doors do not close when new ones open.
> It was publicly described in 1998, it has had a complete, well-understood defence for just as long — keep data and query structure separate, the technique now called parameterised queries — and it *still* appears in breach reports every year, because somewhere a new application glued a sentence together the 1998 way.
> The field's problem is rarely not knowing. It is the long tail of everything ever built.

**Where this era lives in the web branch:** the
[injection twig](../web/injection/sql-injection-walkthrough.md)
opens with exactly this attack, taught end to end, and the twig's
other chapters generalise the shape — every place an application
glues input into a language someone else obeys. If you read one
twig after this chapter, read that one; it is the trunk of the
attack tree this history is describing.

## Era 6 — E-commerce and Web 2.0 / AJAX (2000s): logic moves to the client

> **The big idea:** When pages started behaving like applications — and money started moving through them — the interesting flaws moved from *how the code was written* to *what the application believed*.

Two changes arrived together in the 2000s. First, the web became
commercial in earnest: shops, banks, auctions, and payment flows
moved online, which meant web applications now held money and the
records that control money. Second, the page itself grew up. In
2005 the term <mark>AJAX</mark> was popularised — in an essay by
Jesse James Garrett of Adaptive Path — for a technique, already in
use, that let a page fetch fresh data in the background and update
itself without reloading. "Web 2.0" was the era's name for the
whole shift: the web as a platform of live, participatory
applications rather than a library of documents.

The technical heart of AJAX matters for security: logic moved.
Work that servers had done — deciding what to show, in what order,
with what checks — increasingly happened in JavaScript in the
visitor's browser, with the server reduced to answering data
requests. And a rule from chapter 01 governs everything that moved:
*the browser belongs to the visitor.* Code that runs there can be
read, paused, and rewritten by whoever owns the machine — including
a visitor with dishonest intent. A check performed only in the
page ("this button is hidden, so this action is unavailable"; "the
price is computed here, then sent") is not a check. It is a
suggestion, sent to a machine the suggester does not control.

So this era's characteristic flaws are not about punctuation
crossing into code. They are about *belief*:

- **Access-control flaws.** The application shows each user only
  their own records — in the interface. But the underlying requests
  name the record directly ("show me invoice 1042"), and if the
  server answers whoever asks, changing the number is the whole
  attack. The interface enforced the rule; the server merely
  believed the interface had.
- **Business-logic flaws.** The application correctly enforces
  every rule it *wrote down* — and the attacker profits from a rule
  nobody wrote: applying a discount twice, paying in a currency the
  price was never quoted in, racing two withdrawals against one
  balance. No code is broken. The *meaning* of the application is
  what gives way.

> [!TIP]
> Here is the era in one sentence to carry into the branch: **the client is not a trusted deputy.**
> Any decision that matters must be made again, on the server, by code the attacker does not hold — no matter how thoroughly the page appears to have made it already.

**Where this era lives in the web branch:** the application-logic
twig of the [web branch](../web/README.md) — the chapters on
insecure direct object references and access control, and on
business logic itself. They are the hardest chapters in the branch
to automate and the closest to how expensive real incidents read,
because the flaw lives in what the builders *meant*, and meaning is
exactly what scanners cannot see.

## Era 7 — APIs and JSON (2010s): the web becomes machine-to-machine

> **The big idea:** When the "visitor" is another program, every flaw from the earlier eras returns — at machine speed, without a human eyebrow ever rising.

The next shift removed the person from the conversation. Mobile
apps, and then everything else, stopped asking servers for *pages*
and started asking for *data*: small structured answers, usually in
<mark>JSON</mark> — the text format for structured data that
chapter 01's world settled on — delivered by an
<mark>API</mark>, a published set of doors meant for programs
rather than browsers. The server no longer cared what the answer
looked like; rendering was the client's problem. One backend could
now serve a website, a phone app, a watch, and a partner company's
software, all through the same doors.

This was a genuine architectural improvement, and it re-opened the
history book at every page:

- The API cannot see its user interface, so it cannot *rely* on
  it. Every era-6 lesson — the client is not a trusted deputy —
  applies with the volume turned up, because now there is no
  interface at all between a curious program and the door; there is
  only the door, and whatever checks stand behind it.
- Authorisation mistakes became industrial. An API that checks
  "is this a valid user?" but not "may *this* user see *this*
  record?" will answer a script asking for records one after
  another, thousands at a time, at machine speed. Era 6's changed
  number in an address bar became era 7's loop.
- The ticket changed shape. Instead of the browser's automatic
  cookie, programs present <mark>tokens</mark> — bearer strings,
  presented explicitly with each request. Whoever presents one is
  believed, exactly as in 1994 — only now the tickets live in phone
  storage, in app code, in logs, and in a dozen other places a
  browser's careful cookie rules never governed.

```diff
- An API is just the website without the pictures, so it inherits the website's safety
+ An API is the website with the interface removed — every check the interface quietly performed must now be rebuilt, explicitly, behind the door
```

> [!NOTE]
> The API era also changed who finds flaws. A human poking a web page notices when something looks wrong; a script enumerating an API notices nothing and misses nothing.
> Testing changed to match: the API chapters of this Library assume enumeration and automation from the first page, because the attackers' tooling made that assumption years ago.

**Where this era lives in the web branch:** forward, to the API
material in the [web branch](../web/README.md) — the
application-logic twig's chapters on APIs and on the realtime
channels that grew beside them, backed by the branch's skills. Read
era 6 first if the authorisation argument is not yet second nature;
the API family is that argument, automated.

## Era 8 — SPAs, mobile backends, and cloud (2010s–now): the surface becomes an ecosystem

> **The big idea:** The modern page is assembled from other people's code, running on other people's computers, holding tickets to other people's services — so the unit of attack is no longer the site, but the web of trust around it.

The current era completed every trend the earlier ones started.
The page became a <mark>single-page application</mark> (SPA): one
small document that arrives first, then a large JavaScript program
that builds the entire experience in the browser, talking to APIs
for everything. The backend dissolved into cloud services — rented
machines, managed databases, functions that exist only while they
run. And the program in the browser was no longer written by one
team: a typical application is assembled from hundreds of
third-party packages and loads scripts from analytics, advertising,
chat, and payment providers, each executing with the page's full
authority.

Chapter 01 saw this coming from the reader's side: "a page is a
crowd, not a document," and "do I trust this page?" is partly "do I
trust every script this page chose to include?" Era 8 is that crowd
becoming the normal state of the whole web. Its characteristic
attacks aim at the crowd itself:

- **Token sprawl.** Sessions became tokens, tokens multiplied —
  one for the API, one for the refresh, one for each third-party
  service — and each is a bearer instrument from 1994, living in
  browser storage, phone storage, and build systems. Stealing any
  one of them is a working key.
- **Third-party script compromise.** A site that loads a script
  from a provider has handed that provider its visitors' browsers.
  If the provider is breached — or sold, or simply changes the
  script — every site that loads it serves the new code to every
  visitor, and no line of the *site's own* code was ever touched.
- **Supply-chain compromise.** The packages an application is built
  from are written by strangers and updated constantly. A poisoned
  update flows downhill through every application that trusts the
  package, which is to say: through the ecosystem, at the speed of
  routine maintenance.

```mermaid
flowchart TD
    A["The page in your browser"]
    B["First-party code: the site's own program"]
    C["Third-party scripts: analytics, ads, chat, payments"]
    D["Packages: hundreds of strangers' libraries"]
    E["APIs and cloud services behind them all"]
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
```

> [!WARNING]
> The uncomfortable summary of era 8: a team can write every line of its *own* code correctly and still serve an attack, because the attack arrived inside a component the team was right — by every normal engineering standard — to trust.
> Defence in this era is therefore partly an inventory discipline: knowing what you load, from whom, with what authority, and being able to answer for the crowd, not just for your own lines.

**Where this era lives in the web branch:** everywhere at once —
which is the point. The browser-side twig owns the third-party
script problem, the server-side twig owns the cloud machinery
behind the page, and the application-logic twig owns the tokens
and the trust between services, all mapped in the
[web branch](../web/README.md). The branch's later chapters assume
this ecosystem as their starting picture, the way this chapter's
later eras assumed the earlier ones.

## The pattern: locks, not nostalgia

> **The big idea:** Every door in this history was built for a good reason, by people solving a real problem — the field's job is to build locks worthy of the doors, not to wish the doors away.

Stand back from the eight eras and the pattern is plain enough to
state in one breath. The web's attack surface was never *added* by
villains or by fools. It accumulated, one wanted capability at a
time, as the price of everything the web is now for: commerce,
conversation, memory, applications, connection. Defacement needed
only a document. Injection needed a server that listens. Session
theft needed memory. XSS needed code in the page. Database theft
needed the database. Logic flaws needed money and meaning. API
abuse needed machines talking to machines. Ecosystem attacks needed
an ecosystem. Remove any capability and its family dies with it —
and nobody, offered the trade honestly, gives the capability back.

That is why this chapter is not a lament. The correct response to
the history is the one the field actually produced, era by era:
not fewer doors, but locks — parameterised queries for the
injection door, cookie flags and rotation for the session door,
output encoding and the same-origin policy for the browser door,
server-side authorisation for the logic and API doors, inventory
and integrity checks for the ecosystem door. Every defensive
chapter in this Library is a lock built for a specific door in this
chapter, and you can now date each lock by the door it answers.

| Era's door | The lock the field built for it | Taught in the web branch as |
|---|---|---|
| Forms and CGI | Treat all input as hostile; separate data from commands | Injection |
| Cookies and sessions | Cookie flags, rotation, short lifetimes | Browser-side |
| JavaScript in the page | Output encoding; the same-origin policy | Browser-side |
| The database window | Parameterised queries | Injection |
| Client-side logic | Decide again on the server | Application logic |
| APIs | Authorisation on every object, every request | Application logic |
| The ecosystem | Inventory, integrity, least authority | Server-side and browser-side |

> [!IMPORTANT]
> The habit this chapter exists to install: when you meet a new web technology — and you will, every year — do not ask first "is it secure?"
> Ask the era question: **"what can a stranger now cause this system to do that they could not cause before?"** Then go and look for the lock, and check whether it was actually fitted.
> That question, asked in 1993, 1999, or next year, is most of web security in one sentence.

**Where to climb next:** the [web branch](../web/README.md) itself,
in its own order — the
[injection twig](../web/injection/sql-injection-walkthrough.md)
first, since eras 2 and 5 are the oldest doors still in daily use,
then browser-side, server-side, and application logic as the
branch's index lays them out. You now hold the map that makes the
branch read as one story instead of four lists.

## Sources & references

> **The big idea:** Every date in this chapter can be checked against a public record — the ones below are the records the chapter actually stands on.

- CERT Coordination Center, *Advisory CA-2000-02: Malicious HTML
  Tags Embedded in Client Web Requests*, February 2000 — the
  advisory that made cross-site scripting a headline:
  https://www.kb.cert.org/vuls/id/252680 (the advisory's canonical
  CERT/CC record).
- rain.forest.puppy, *NT Web Technology Vulnerabilities*, Phrack
  54, December 1998 — commonly cited as the first public SQL
  injection write-up: http://phrack.org/issues/54/8.html
- World Wide Web Consortium, *A Little History of the World Wide
  Web* — the consortium's own dated record of the web's first
  years, including the 1991 announcement and CERN's 1993 release of
  the technology: https://www.w3.org/History.html
- Lou Montulli, *The reasoning behind, and history of, the cookie*
  — the inventor's own account of creating cookies at Netscape in
  1994: https://www.montulli-blog.com/ (see also Netscape's
  contemporary *Persistent Client State HTTP Cookies*
  specification, preserved in web archives).
- Jesse James Garrett, *Ajax: A New Approach to Web Applications*,
  Adaptive Path, February 2005 — the essay that popularised the
  term AJAX: https://www.adaptivepath.com/ideas/ajax-new-approach-web-applications/
- MDN Web Docs, *Evolution of HTTP* and the MDN history and
  reference pages for cookies, JavaScript, and JSON — the
  maintained public reference this chapter's era boundaries were
  checked against: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Evolution_of_HTTP
- Berners-Lee, T., *Information Management: A Proposal*, CERN,
  1989 — the original proposal the W3C history above records.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
