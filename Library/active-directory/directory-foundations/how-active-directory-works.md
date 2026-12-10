# How Active Directory Works: The Directory at the Heart of the Office

*You are here: Library ▸ Active Directory & Windows ▸ Directory Foundations — up to the [Directory Foundations index](README.md) · [Active Directory branch](../README.md) · [Library front door](../../README.md)*
**Level:** <kbd>Going deeper</kbd> — assumes the trunk foundations (Library chapters 01–03); every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"] --> B["Active Directory & Windows"]
    B --> C["Directory Foundations"]
    C --> D["How Active Directory Works"]
```


From the foundations you know the basic shape of identity at work: a person sits down at a machine, proves who they are, and the machine decides what they may do. In a one-computer world that decision is easy, because the computer holds its own short list of accounts. An office is not a one-computer world. It has hundreds of machines, shared folders, printers, mail, and people who change desks, change teams, and eventually leave — and every one of those machines still has to answer the same two questions, about the same people, with the same answers. The system that keeps those answers in one place is <mark>Active Directory</mark> — formally <mark>Active Directory Domain Services</mark>, shortened to AD DS — Microsoft's directory service, the software that has run the identity of most office networks since Windows 2000. This chapter takes AD apart slowly and in plain words: what it stores, how its containers nest, who keeps it, how anything finds anything in it, and — at map level only — where the abuse paths that the rest of this branch studies hook into the machinery.

> [!NOTE]
> **At a glance:** Active Directory is one database of objects — people, machines, groups — kept by special servers called domain controllers, and every Windows machine in the office asks it the same two questions: who is this, and what may they do?
> - The walk: the problem one directory solves, the objects it holds, the containers that nest them, and the librarians, languages, and phone books that serve them.
> - The machinery: LDAP asks the questions, DNS finds the answerers, Group Policy pushes the rules, and Kerberos hands out the tickets.
> - The warning label: the same connections that make one account work everywhere are the connections abuse paths later follow — which is why the map matters before any technique does.

**Before you start:** you need the trunk foundations first — [02 · Networks, systems, and identity](../../02-foundations-networks-systems-and-identity.md) and chapter 03 in the same Library root folder, which cover what identity is, how machines on a network find each other, and how security work is framed and authorized. Everything newer than that — directories, tickets, trusts — is explained in ordinary words at first use in this chapter. You also need permission: everything here is written for systems you own or are explicitly authorized to test, with test accounts created for the work.

> [!CAUTION]
> **The gate:** Querying someone else's directory is an act on their system, not a look from outside it. Reading the book, changing a page, and following a path through it are all work done *inside* somebody's office — and only the written scope, agreed before the first query, makes that work testing instead of trespassing.

**The full reference:** this chapter is the guided walk; the complete, dense reference it is drawn from — the graph-first assessment methodology, every abuse family in depth, the proof discipline — is the skill file: [Arsenal/active-directory/offensive-active-directory/SKILL.md](../../../Arsenal/active-directory/offensive-active-directory/SKILL.md). When this chapter walks the map, the skill is where the whole territory lives.

## First, the permission gate — in plain words

> **The big idea:** A directory answers questions for anyone who can reach it, so the permission to ask has to be settled before the first question is sent.

Before any directory is queried, the operator — the authorized tester in this story — records the work in writing, following the framing of trunk chapter 03:

| Field | What to record |
|---|---|
| Target | Forest and domain names, domain controllers, and any trusts in or out of scope |
| Permission | The written authorization, its owner, its expiry, and the testing window |
| Test identities | Every account supplied or created for the test, and its privilege level |
| Test objects | Users, groups, computers, and other objects created for write-based proofs, registered before use |
| Permitted techniques | Which families are allowed — in particular whether password guessing, coercion, or relay work is in or out |
| Forbidden actions | For example: no changes to real user passwords, no replication of real credential data, no disruption to domain controllers |
| Data limits | Credential material is collected only to prove a path; hashes of real users are secrets, redacted in reports and destroyed at close |
| Stop conditions | Account lockouts beyond an agreed threshold, authentication failures affecting real users, or any sign of production impact |
| Escalation contact | The named person to reach for live deconfliction while the work runs |

The rules that follow from that record, in everyday language:

- No enumeration beyond directory reads, and no active technique at all, before the gate above is recorded and complete. The gate is the first step of the work, not paperwork after it.
- Work one technique, one target, one proof at a time. A successful step is documented before the next step is attempted.
- Know the domain's <mark>lockout policy</mark> — the rule that freezes an account after too many failed password guesses — before any guessing of any kind, and stay far below its threshold. Locking real people out of their accounts is harm, not evidence.
- Every write to the directory lands on a test object you created, or is reversed immediately, with the reversal recorded.
- Treat anything the directory tells you about real people — names, group memberships, logon times — as their data, handled under the data rules above, even when the directory handed it over freely.
- If a step would affect real users — a relay that changes a computer account, a storm of forced authentication requests, a disruption to synchronization — it needs its own explicit gate in the recorded scope, not a general permission.

```diff
- Reading a directory you can reach is just looking, and looking is harmless
+ Every query is an act on someone else's system — the written scope is what makes it testing
```

> [!TIP]
> The honest starting posture is the smallest one: a single low-privilege test identity, created for the work, reading the directory the way any ordinary account can. Nothing in this chapter assumes administrator rights anywhere, because in a real office the interesting question is exactly what an ordinary account can already see and reach.

Two vocabulary words in that table do heavy work throughout this branch, so fix them now. A <mark>test identity</mark> is an account that exists for the assessment: supplied by the client or created for it, with a known privilege level, used to ask the questions this chapter describes. A <mark>test object</mark> is anything created in the directory so that a *writing* technique can be proved without touching real data — a throwaway user, group, or computer whose before-and-after state is recorded and which is removed when the work closes. Reading is mostly done as a test identity; writing is done to test objects. Confusing the two — proving a write right on a real person's account because it was convenient — is exactly the kind of step the gate exists to prevent.

The gate also has a direction in time. It is recorded *before* the work, owned by a named person, and it expires. Directory work done after the window closes, or against a forest that was added to the estate mid-engagement but never added to the scope, is outside the gate no matter how routine it feels — the scope is a list of named systems, not a general blessing on a kind of activity.

One instrument from the skill's prerequisites deserves naming here, because every later chapter leans on it: the <mark>notes register</mark>. Alongside the scope record, the operator keeps a running register of owned principals, test objects, and per-hop evidence — who the test identities are, what was created, what each step proved and what it merely suggested. Directory work produces hundreds of small facts, and the register is what keeps a *proven* hop from being remembered, a week later, as identical to a *hypothesised* one. The distinction sounds clerical. In the reporting section of the skill it is the whole difference between a finding and an anecdote.

## The problem: one account, every machine

> **The big idea:** An office needs one answer to "who is this person?" that every machine gives identically — and keeping that answer in one book is the whole job.

Picture an office of three hundred people and four hundred machines, with no directory at all. Every machine keeps its own private list of accounts, typed in by hand when someone joined. Now watch an ordinary week grind against that design:

- A new starter needs an account on the file server, another on the mail system, another on the machine at their desk, another on the laptop they borrow — each created separately, each with its own password, each forgotten at a different rate.
- A password change means changing it everywhere, one machine at a time; in practice it means the password is changed nowhere and written down instead.
- Someone changes teams, and their old access lingers on every machine nobody remembered to revisit, because no single place lists what they could reach.
- Someone leaves, and disabling them means hunting down every local account on every machine — a hunt that is never finished, so it is never quite done.
- A rule like "screens lock after ten minutes" has to be set four hundred times, by hand, and stays set only until the first machine is rebuilt.

None of these failures is a bug. They are what *identity stored everywhere* inevitably produces: copies drift, and drift becomes risk. The directory answer is to store identity *once*, in one shared book, and let every machine consult the book instead of keeping a private list. That is the entire founding idea of <mark>Active Directory</mark>, and everything else in this chapter is machinery in service of it.

```diff
- AD is just a login server
+ AD is the map, the keys, and the rulebook in one
```

When it works, the experience has a name: <mark>single sign-on</mark>. You log on once, at your desk machine, in the morning. After that, the shared drive opens without asking again, the mail arrives, the printer prints, and the internal wiki knows your name — not because each system re-asked for your password, but because each system asked the directory, in effect: "this person already proved who they are — what may they do here?" The logon happened once; the *consulting* happens all day.

> [!NOTE]
> One neighbour to name before we go further, because modern offices have two directories, not one. <mark>Microsoft Entra ID</mark> is Microsoft's cloud directory — the identity system behind Microsoft 365 — and most estates link the two, synchronizing accounts from the office directory up to the cloud. The skill calls that link *the bridge*, and warns that it quietly joins two trust worlds: a path that ends at the office boundary may continue in the cloud, and the reverse is equally true. This chapter stays on the office side of the bridge; the bridge itself belongs to the skill and to later leaves.

What does joining the book actually change for one machine? A workstation that has <mark>joined the domain</mark> has its own computer object in the directory, its own account and password — machines have passwords too, long random ones, changed automatically — and a standing agreement: *for questions of identity, ask the domain.* Its local account list still exists, for emergencies and for the machine's own built-in administrator, but daily life runs on domain answers. A day in that life, once the directory exists:

- Morning: you sign in at any desk, not just your own, because the desk asks the domain who you are instead of checking a private list.
- The shared drive for your team appears by itself, because a central rule knows your group memberships — the same facts, read by the same book.
- You change your password once, at one prompt, and it is changed everywhere the book is consulted.
- A colleague leaves; one account is disabled in one place, and every door that consulted the book closes at once.
- A new laptop is unboxed, joined, and within one policy refresh it carries the office's rules, drives, and printers — configured by the centre, not by a technician's afternoon.

Notice what did *not* happen in that day: nobody copied a password database around, and no machine trusted another machine's say-so. Every answer traced back to the one book. That traceability — one source, consulted identically — is the property the rest of this chapter unpacks, and the property whose abuse the rest of this branch studies.

The opposite arrangement has a name too, and meeting it once sharpens the definition. A <mark>workgroup</mark> is a set of Windows machines with no domain at all: each keeps its own accounts, shares files by local permission, and answers to no book. Workgroups are honest tools for three machines in a home office. The failure list above is simply what a workgroup becomes at three hundred machines — the same design, outgrown. When an assessor meets a server that was never joined to the domain, sitting in a corner running something important on local accounts, they have found a small workgroup fossil inside a domain estate, and it belongs on the map precisely because the book knows nothing about it.

## A database of objects: what the directory actually holds

> **The big idea:** Everything the directory knows is stored the same way — as an object with attributes — and that sameness is what makes the whole office searchable.

A <mark>directory</mark>, in this field, is not a folder on a disk. It is a database built for one kind of work: holding descriptions of things and answering questions about them quickly, for many askers at once. Active Directory's database holds one record per thing it manages, and each record is called an <mark>object</mark>. An object is simply the directory's page for one thing: one page for one person, one page for one computer, one page for one group. Each page is filled with <mark>attributes</mark> — named facts about that thing, such as its display name, when its password was last set, or which groups it belongs to.

The main kinds of page in the book:

| Object type | What it describes | Everyday example |
|---|---|---|
| User | One person's account: names, logon name, group memberships, password policy facts | The account a new starter signs in with |
| Computer | One machine joined to the office: its name, its own account, its operating system | The desktop at a desk, the server in the rack |
| Group | A named bundle of users or computers, so rights can be granted to the bundle at once | "Finance team", "Workstation administrators" |
| Organizational unit (OU) | A container that holds other objects, the way a folder holds files | One OU per department or per office floor |
| Group Policy Object (GPO) | A bundle of settings — the rulebook entries — that can be applied to containers | "Lock screens after ten minutes" |
| Service account | An account a program runs as, rather than a person | The account the backup software signs in as |
| Printer | A shared printer the office can find and use | The big printer by the lift |
| Trust | A recorded agreement that another domain's answers may be believed | The link to a partner company's domain |

Three ideas turn this from a list into a system. First, the <mark>schema</mark>: the rulebook of the book itself, defining which kinds of object may exist and which attributes each kind may carry — a user object may carry a phone number, a printer object may carry a paper size, and the schema is what says so. Second, the <mark>global catalog</mark>: a condensed index of every object in the whole forest, kept so that a search for "anyone named Sari, anywhere in the company" does not have to visit every domain's full book one by one. Third, nesting: groups can contain other groups, and containers hold containers, so a right granted to one bundle quietly reaches everyone inside the bundles inside it. Hold on to that third idea — the final section of this chapter is built on it.

Every object also carries several names, and they are not interchangeable — a confusion the skill flags explicitly, because reports and tools that mix them up produce wrong claims:

| Lookup key | What it is | Shape you will meet |
|---|---|---|
| Distinguished name (DN) | The object's full address in the tree, container by container | `CN=Lab User 01,OU=Lab Users,DC=lab,DC=local` |
| sAMAccountName | The short, older-style logon name, unique inside one domain | `lab.user01` |
| User Principal Name (UPN) | The email-shaped logon name | `lab.user01@lab.local` |
| Security Identifier (SID) | The permanent numeric identity the system actually checks | A long number string ending in a relative identifier (RID) |

The <mark>Security Identifier</mark> deserves one more sentence, because it explains so much later behaviour. When a user object is created, the directory stamps it with a SID — a long number that stays with the account even if the person marries and the display name changes. The last part of the SID, the <mark>Relative Identifier</mark> or RID, is the account's number inside its domain: RID 500 is always the built-in Administrator, 512 marks the Domain Admins group, 519 the Enterprise Admins, and 525 the Protected Users group. Names are for humans; SIDs are what the machinery compares.

Finally, every object carries a <mark>security descriptor</mark> — its attached permission slip — made of <mark>access control entries</mark>, each entry naming who may do what to this object: read it, change its phone number, reset its password, add members to it. This is where the directory's two questions separate, and the separation is one of the skill's core concepts:

```diff
- Authentication and authorization are the same question asked twice
+ Authentication asks who you are; authorization asks what you may do
```

<mark>Authentication</mark> answers "who are you?" — Kerberos and its older sibling NTLM do that work, later in this chapter. <mark>Authorization</mark> answers "what may you do?" — and it is computed, per object, from group memberships, privileges, and those permission slips: explicit entries, inherited entries from containers above, deny entries, and ownership, all combined. Most real-world trouble in a directory lives in the second answer quietly rewriting the first — a write right on an object, patiently used, becomes a new password, a new ticket, a new identity. The map-level tour at the end of this chapter shows exactly where.

> [!NOTE]
> A fact that surprises most readers, stated plainly because the whole branch depends on it: by default, *any* authenticated user can read most of the directory. Every ordinary account can look up the users, groups, computers, and permission slips described above. That openness is by design — the book exists to be consulted — and it is why the map of an entire office can usually be drawn with nothing more than an ordinary logon.

To see attributes concretely, here is what one ordinary user object's page typically carries — the same fields the LDAP section will shortly ask for by name:

| Attribute | What it records |
|---|---|
| `sAMAccountName` | The short logon name, unique inside the domain |
| `userPrincipalName` | The email-shaped logon name |
| `displayName` | The name humans see in address books and logon screens |
| `memberOf` | The groups this account belongs to directly — nesting adds more, invisibly |
| `pwdLastSet` | When the password was last set — the raw material of every password-age judgement |
| `lastLogonTimestamp` | Roughly when the account last logged on — the raw material of every stale-account judgement |
| `userAccountControl` | A bundle of on/off flags: account disabled, password never expires, pre-authentication not required, and more |

Those flags deserve a second look, because they are where configuration quietly lives. One flag on one account — *password never expires* on a service account, *pre-authentication not required* on a forgotten test user — is a single line in a single page of the book, invisible in daily operations, and exactly the kind of line the skill's enumeration phase hunts for. The directory does not hide these facts; it publishes them to any authenticated reader, as the note above said. Reading the book *carefully* is a skill in itself.

Group nesting, the third idea from earlier, repays a worked example. Suppose the book contains three groups: "Helpdesk", "Regional IT", and "Workstation Administrators". The helpdesk group is a member of Regional IT; Regional IT is a member of Workstation Administrators; and Workstation Administrators holds a permission slip granting it control over the office's workstation objects. No page anywhere says "helpdesk staff control the workstations" — yet they do, by transitivity, through two layers of *member of*. Every right in a directory must therefore be read in its <mark>effective</mark> form — after nesting, inheritance, and deny entries have all had their say — never from the explicit entries alone. The skill repeats this in several forms, because nearly every false claim in directory work comes from reading a slip at face value.

## Domains, trees, and forests: containers inside containers

> **The big idea:** The directory's containers nest for administration, but only the outermost one — the forest — is a real security wall.

Objects need organizing, and AD organizes them in three nested sizes of container. The smallest is the <mark>domain</mark>: a named collection of objects that share one directory database, one set of administrators, and one name — in a lab, `lab.local`; in a company, something like `corp.example`. When a machine "joins the domain," it gets a computer object in that database and agrees to trust the domain's answers about who may log on and what they may do. Domains are where day-to-day administration happens: accounts are created in a domain, password policy is set in a domain, and the domain's database is the part that gets copied between its controllers.

Domains themselves group upward. A <mark>tree</mark> is a family of domains that share one continuous name: a parent domain `corp.example` with children `sales.corp.example` and `factory.corp.example`, the children's names literally extending the parent's, like streets named off one main road. A <mark>forest</mark> is the whole estate: one or more trees that share one schema, one global catalog, and one configuration — the complete book, however many volumes it is bound in. Every forest has exactly one first domain, created when the forest was born, called the forest root.

```mermaid
graph TD
    F["Forest - the whole estate"]
    F --> T1["Tree - one shared name"]
    F --> T2["Tree - a second name"]
    T1 --> D1["Domain - the parent"]
    T1 --> D2["Domain - a child"]
    D1 --> O1["OU - a department"]
    D1 --> O2["OU - another department"]
    O1 --> U1["Objects - users, computers, groups"]
    O2 --> U2["Objects - users, computers, groups"]
```

The comparison, side by side:

| Container | What it groups | Its boundary role |
|---|---|---|
| Domain | Objects sharing one database, one name, one admin team | A management and replication boundary: administration and copying are organized here |
| Tree | Domains sharing one continuous namespace | A naming boundary only: the shared surname, nothing more |
| Forest | Trees sharing one schema, one catalog, one configuration | The security boundary: inside it, domains ultimately trust the same root |

> [!TIP]
> Repeat the last row until it is reflex, because getting it backwards is the most common reporting error in this field: **the forest is the security boundary; the domain is not.** Microsoft's own documentation treats the forest as the boundary, and the skill repeats it as a rule — a path that reaches forest-level privilege from any child domain is a forest finding, and a report must say so plainly. A child domain is a separate drawer in the cabinet, not a separate safe.

Inside a domain, the finer organizing is done by <mark>organizational units</mark> — the OUs from the object table — which exist purely for administration: they group objects so that settings and delegated rights can be applied to one department without touching another. OUs are the drawers inside the domain's cabinet. They carry no security boundary of their own, but they matter enormously in practice, because permission slips and policy are so often attached at the OU level and then *inherited* by everything inside — a right granted carelessly on a drawer quietly covers every page in it.

A concrete estate makes the nesting easier to hold. Imagine a company whose forest root is `corp.example`. Under it, one tree grows: `corp.example` itself, with child domains `sales.corp.example` and `factory.corp.example` — one surname, three domains, three admin teams, three databases that replicate separately. A second tree, `partner.example`, joins the same forest after an acquisition: a different surname entirely, but the same schema, the same global catalog, and the same forest root above it. Four domains, two trees, one forest — and, by the boundary rule, one security boundary, however many admin teams divide the daily work.

One more dial on each domain is worth naming, because assessments record it and old settings linger: the <mark>functional level</mark>. A domain or forest's functional level is a declared floor — "every DC here runs at least this Windows Server version" — and raising it switches on newer behaviours and retires older compatibilities. It moves in one direction only, which is why cautious estates leave it low for years, and why two estates running the same server version can still behave differently. When the skill asks for the functional levels in its first phase, this is the fact being collected: which generation of the machinery's manners is actually in force.

A child domain earns one more paragraph, because it is the container most often misjudged in both directions. Its administrators are genuinely separate: a Domain Admin of `sales.corp.example` holds no automatic rights in `factory.corp.example`, and daily administration really is partitioned that way. But above both sits the forest's own group, the Enterprise Admins, and the forest root's administrators hold structural power over the whole estate — schema, configuration, and the trust machinery itself. The honest summary is the one the skill insists on: a domain boundary stops *administration* from leaking sideways; it does not stop a determined path that reaches the forest level, and any claim about a path must state which boundary it actually crosses.

## Domain controllers: the librarians who keep the book

> **The big idea:** The book is useless locked in a vault — domain controllers are the servers that hold copies of it and answer for it, all day, for everyone.

A <mark>domain controller</mark> — DC for short — is a server running AD DS, holding a copy of the directory database (stored in a file named `NTDS.dit`, a detail worth knowing because that file *is* the book, passwords' protected forms included), and answering the office's questions about it. When you log on in the morning, it is a DC that checks your password. When a file server wonders whether you belong to the Finance group, it is a DC's copy of the book that gets consulted. The librarian image is exact in one more way: there is never just one librarian.

What a domain controller actually does, all day:

- Answers directory questions over LDAP from any authenticated asker — the reads described in the next section.
- Runs the <mark>Key Distribution Center</mark>, the Kerberos service that hands out tickets, explained at story level later in this chapter.
- Checks passwords and account facts at logon: is this account enabled, is it locked, has its password expired?
- Holds the Group Policy files its part of the office downloads and applies.
- Copies changes to and from the other DCs, so the book stays one book.
- Serves as the estate's time source, keeping the clocks that Kerberos depends on in step.

That last duty has a name: <mark>replication</mark>. If an administrator in one office resets a password on DC number one, the change must reach DC numbers two through nine, or the same person gets different answers at different desks. AD's answer is that every DC may accept changes — there is no single master book — and the DCs then exchange changes with each other until all copies agree. A handful of delicate jobs are the exception, given to one DC at a time under the name of operations master roles; the detail belongs to the skill, but the shape is worth keeping: *almost everything is copied everywhere, and a few things have exactly one owner.*

> [!TIP]
> Replication explains a small mystery every office worker has met: a password changed at one desk sometimes takes minutes to work at another. The change is real the moment it lands on one librarian's copy; it becomes true *everywhere* only as replication carries it. The same delay, read from the other side, is why a disabled leaver's account can briefly still work on a faraway machine — the news has simply not arrived yet.

Two consequences follow from the librarian design, and both echo through the rest of this branch. First, availability: with several DCs, one can fail and logons continue, which is why offices always run at least two. Second, sensitivity: every DC holds the whole book for its domain, including the protected password material of every account in it. A domain controller is therefore never "just a server" — it is one of the most sensitive machines in the building, and the skill treats reaching one as reaching the keys to the office itself.

The five single-owner jobs — the operations master roles, usually shortened to <mark>FSMO roles</mark> — are worth one table, because "the PDC is down" is a sentence offices actually say:

| Role | Scope | The one job it owns |
|---|---|---|
| Schema Master | Forest | The only DC allowed to change the schema — the book's rulebook of object types |
| Domain Naming Master | Forest | The only DC allowed to add or remove domains in the forest |
| RID Master | Domain | Hands out blocks of relative identifiers, so two DCs never stamp the same SID |
| PDC Emulator | Domain | The authority for password changes and lockouts, and the domain's time source |
| Infrastructure Master | Domain | Keeps cross-domain group references up to date |

The PDC Emulator's row explains two facts from earlier in this chapter at once: why a freshly changed password is checked against one particular DC when another DC has not heard the news yet, and why the estate's clocks ultimately trace back to a domain controller — the time source Kerberos depends on is this role.

Two variations on the librarian complete the picture. A DC can also be a <mark>global catalog server</mark>, holding the condensed forest-wide index alongside its own domain's full book; most DCs in a modern estate are. And a branch office with a theft-prone server closet can run a <mark>read-only domain controller</mark>, an RODC: a librarian whose copy of the book cannot be written to, and which is allowed to keep only a chosen few accounts' password material on site. If the machine is stolen, the loss is bounded by design — the one place in this chapter where a DC is deliberately *not* a full copy of the keys.

What happens when a DC fails follows from the design. Logons continue against the remaining DCs — DNS simply stops naming the failed one, or clients fail over to the next answer. Changes made during the outage queue and reconcile when the DC returns, because replication is built to converge copies that have drifted, not to demand they never drift. The failure that actually hurts is quieter: a DC that is *up* but no longer replicating, answering questions from a stale book. Offices fear the loud failure and suffer from the silent one — another small preview of this branch's recurring theme, that the interesting state of a system is its effective state, not its apparent one.

The librarian, like any good service desk, has several doors, and knowing which door a conversation used is part of reading any trace of it:

| Service on a DC | Port | What walks through it |
|---|---|---|
| DNS | 53 | The phone-book questions of the next-but-one section |
| Kerberos | 88 | Ticket requests to the KDC |
| LDAP | 389 | Directory questions, plain or signed |
| LDAPS | 636 | The same questions, encrypted |
| Global catalog | 3268 (3269 encrypted) | Forest-wide questions to the condensed index |
| SMB | 445 | The SYSVOL and NETLOGON shares — policy files and logon scripts |
| AD Web Services | 9389 | The channel the PowerShell module uses to reach the book |

No door changes the permission slips behind it; they are transports, not rights. But the posture of each door — which are open, which demand signing or encryption — is configuration an assessor records door by door, because the families in the final section care intensely about which doors were left unlatched.

Inside the book, the pages are shelved in <mark>partitions</mark> — a detail that explains what replication actually copies. Each domain has its own domain partition, holding that domain's objects. One configuration partition, shared forest-wide, holds the map of the estate itself: sites, subnets, and the replication agreements. And one schema partition holds the rulebook of object types, likewise forest-wide. When DCs replicate, they copy partition by partition: a DC holds its own domain's partition in full, the forest's configuration and schema always, and — if it is a global catalog server — a condensed reading copy of every other domain's pages as well. "The book" was always several volumes travelling together.

## LDAP: the language for asking the shelf

> **The big idea:** Machines do not browse the book by hand — they ask it questions in LDAP, a query language precise enough to be a finding in itself.

Humans use consoles and windows; machines use a protocol. <mark>LDAP</mark> — the Lightweight Directory Access Protocol, standardized as RFC 4511 — is the language in which questions are put to the directory and answers returned. A client connects to a domain controller (on port 389 for plain LDAP, 636 for the encrypted form, LDAPS), proves who it is — that step is called binding — and then searches: "give me every object matching this description, and show me these attributes of each."

Every question starts from an address. An object's full address is its <mark>distinguished name</mark>, the DN from the earlier table, which reads like directions through the containers — start at the person, walk up through their OU, arrive at the domain:

```text
CN=Lab User 01,OU=Lab Users,DC=lab,DC=local
```

Read it right to left for the journey: inside the domain `lab.local` (`DC=lab,DC=local`), inside the container `OU=Lab Users`, sits the object `CN=Lab User 01`. The question itself is written as a <mark>search filter</mark>, and a real one looks like this:

```text
(&(objectCategory=person)(objectClass=user)(sAMAccountName=lab.user01))
```

Unpacked in plain words, left to right:

- `&` means *and*: every condition inside the brackets must hold at once. (Its siblings are `|` for *or* and `!` for *not*.)
- `(objectCategory=person)` asks for objects the directory files under the "person" category.
- `(objectClass=user)` narrows that to actual user objects, as opposed to contacts or other person-shaped entries.
- `(sAMAccountName=lab.user01)` narrows it to exactly one account — a test identity in a lab domain, used throughout this chapter.

So the whole filter asks one small, precise question: *the user object for the account named lab.user01, please.* Filters can equally ask enormous questions — every computer that has not logged on in a year, every account whose password never expires — and it is that range, from one page to the whole shelf, that makes LDAP the enumeration instrument of this entire branch. The same question, asked from a Linux or macOS terminal with the standard `ldapsearch` tool, is:

```bash
ldapsearch -x -H ldap://dc01.lab.local -D "lab.user01@lab.local" -W -b "DC=lab,DC=local" "(&(objectCategory=person)(objectClass=user))" sAMAccountName memberOf
```

The flags, honestly labelled:

- `-x` — use a simple password bind rather than a negotiated mechanism.
- `-H` — the address of the librarian being asked: a domain controller of the lab domain.
- `-D` — who is asking: the lab test account, named by its UPN.
- `-W` — prompt for that account's password instead of writing it into the command.
- `-b` — the base of the search: start at the top of the lab domain and look downward from there.
- The quoted text is the filter itself, and the words after it — `sAMAccountName memberOf` — name the attributes to bring back.

And the same question from Windows, where the office's own tool is the Active Directory module for PowerShell:

```powershell
Get-ADUser -Identity lab.user01 -Properties DisplayName, MemberOf, PasswordLastSet
```

One cmdlet, real parameters only: `-Identity` names the account, and `-Properties` names the extra attributes to return beyond the small default set. The PowerShell route reaches the DC over a Windows directory service channel rather than raw LDAP, but the book being asked, and the permission slip governing the answer, are the same. Two doors, one librarian.

> [!NOTE]
> The channel matters more than it used to. Plain LDAP answers can travel unprotected, and a DC that accepts unsigned, unsealed requests lets a network neighbour tamper with or relay them — which is why modern deployments push LDAPS, LDAP signing, and channel binding, and why Windows Server 2025 requires LDAP signing by default in new deployments. The skill's rule is to record each DC's posture as found, host by host, rather than assume the estate matches any year's defaults.

Three refinements complete the LDAP picture. First, *scope*: a search names not only a starting point and a filter, but how deep to look — just the base object itself, its immediate children, or the whole subtree beneath it. Most real questions are subtree questions, which is why the base in the example above was the domain's top. Second, the global catalog answers on its own ports (3268, or 3269 encrypted): the same language, addressed to the condensed index instead of one domain's book, when the question is forest-wide. Third, LDAP is not read-only: the same protocol adds, modifies, renames, and deletes objects, which is precisely why the gate section insists that directory *writes* are a different class of act from directory reads, gated separately and aimed at test objects.

A second filter shows the range of the language — this one asks for the shelf's forgotten machines:

```text
(&(objectClass=computer)(lastLogonTimestamp<=133460064000000000))
```

The new ingredient is the comparison: `<=` against a timestamp stored as a count of 100-nanosecond ticks since the year 1601, the directory's native way of writing time. In words: *every computer object whose last logon is older than this date.* Run honestly against a real estate, that one line returns the stale workstations and decommissioned-but-never-deleted servers that pad out path counts and confuse inventories — the skill's instruction to report active and stale populations separately starts life as a filter very much like this one.

Binding deserves its own honest sentence, because it is where LDAP meets the gate. To *bind* is to open the conversation by proving who is asking — normally with a domain account, as in the examples here. Old directory folklore remembers <mark>anonymous binds</mark>, questions asked with no identity at all; modern AD refuses or sharply limits them, and the older SAM-era enumerations they once allowed are now reported, when they succeed, as a legacy-posture finding rather than a technique. The default that matters today is the one already stated: an *authenticated* ordinary identity can read most of the book. That is the design's centre of gravity, and both the enumeration families and the defences in this branch are built around it.

## DNS: the phone book that finds the librarians

> **The big idea:** Before any machine can ask the directory a question, it must first find a librarian — and finding is DNS's job.

Active Directory cannot be separated from <mark>DNS</mark>, the Domain Name System — the internet's phone book, which turns names into addresses. AD domain names *are* DNS names: `lab.local` is both the domain's name and a DNS zone, and the marriage goes much deeper than naming. A workstation that has just woken up knows its domain's name but no DC's address. It finds its librarians by asking DNS a very specific kind of question.

Ordinary DNS records answer "what is the address of this named machine?" AD needs a richer question: "which machines offer *this service* for *this domain*?" The record type built for exactly that is the <mark>SRV record</mark> — a service record, which answers with the names of the servers providing a service, so the asker can then look up an address and connect. Domain controllers register SRV records for each of their services the moment they start:

| SRV name a client asks for | What the client is looking for |
|---|---|
| `_ldap._tcp.dc._msdcs.lab.local` | A domain controller offering LDAP for the lab domain |
| `_kerberos._tcp.dc._msdcs.lab.local` | A Key Distribution Center to ask for tickets |
| `_gc._tcp.lab.local` | A global catalog server, for forest-wide searches |
| `_ldap._tcp.Default-First-Site-Name._sites.dc._msdcs.lab.local` | A domain controller in the client's own site — the nearest librarians |

So the morning logon, in its true order, is: the workstation asks DNS for the LDAP SRV records of its domain; DNS names the DCs; the workstation picks one — preferring its own site's, since a <mark>site</mark> in AD is simply the directory's map of which networks are physically near each other — and only then do LDAP questions and Kerberos tickets begin. DNS is not a side service AD happens to use. It is the front step of every interaction, which is why a broken DNS makes logons fail in ways that look exactly like broken passwords, and why the skill lists DNS records among the first, quietest sources of a network's map: zone data names hosts and forgotten servers that no other inventory remembers.

> [!WARNING]
> Hold the dependency in both directions. Defenders who "only changed DNS" have taken a whole office's logons down, because every DC lookup in the building flows through those SRV records. And assessors who skip DNS are skipping the estate's own published directory of where its most important servers live — the phone book is part of the map, not an appendix to it.

Those records do not appear by magic. AD-integrated DNS accepts <mark>dynamic updates</mark>: when a domain controller starts, it registers its SRV records itself; when a workstation joins, it registers its own address record. The phone book is written by its own entries, continuously, which is why it stays current in a healthy estate — and why a stale record, pointing at a decommissioned DC or a reused address, is both a reliability fault and a fact worth recording on any map of the estate. The records an assessor reads in DNS were, almost all of them, placed there by the machines themselves.

Sites shape the answers. An AD <mark>site</mark> is a named set of network ranges — subnets — that are physically near each other and well connected: one office, one campus, one data centre. When a workstation asks DNS for a domain controller, the answer is weighted toward its own site's DCs, so a branch office talks to its local librarian rather than across a slow link to headquarters. The same site map steers replication between DCs: frequent and direct inside a site, scheduled and compressed between sites. Geography, in AD, is not commentary — it is configuration, and it is stored in the book like everything else.

Answers from the phone book are also *cached*: a workstation remembers which DC served it well and asks there first next time, and DNS answers carry lifetimes after which they must be fetched fresh. Caching is why a brand-new DC can take a little while to start receiving logons — the estate's notebooks still hold yesterday's page — and why a decommissioned DC's name can linger in behaviour after it vanishes from the zone. None of this is malfunction; it is the ordinary physics of a distributed phone book, and it explains half of all "we changed it an hour ago" mysteries in directory work.

## Group Policy: rules pushed from the centre

> **The big idea:** A directory that knows everyone can also *instruct* everyone — Group Policy is how the centre's rules reach every desk without visiting any of them.

Knowing who everyone is solves half the office problem. The other half is behaviour: four hundred machines must lock their screens, demand decent passwords, refuse ancient protocols, and map the same shared drives — and stay that way after rebuilds, updates, and enthusiastic local tweaking. AD's answer is <mark>Group Policy</mark>: settings written once, centrally, and applied automatically by the machines themselves.

The unit of it is the <mark>Group Policy Object</mark> — the GPO from the object table — a bundle of settings stored as an object in the directory, with its files kept on the DCs in a shared folder every domain machine can read. A GPO does nothing sitting alone; it takes effect when it is *linked* to a container, and then it applies to the users or computers inside that container:

| Linked at | Who receives the settings |
|---|---|
| Site | Every machine and user in that physical location |
| Domain | Everyone in the domain, unless a nearer link says otherwise |
| Organizational unit | Only that department's or team's objects — the usual, precise choice |

Settings an ordinary office pushes this way, to make the abstraction concrete:

- Password rules: minimum length, history, and the lockout policy from the gate section.
- Screen locking and session behaviour: lock after ten idle minutes, everywhere, no exceptions by desk.
- Which shared drives and printers appear when a user logs on.
- Which programs may run, which firewall rules hold, which protocols are switched off as too old to trust.
- Logon scripts and scheduled tasks the centre wants run on the machines in scope.

Machines collect their instructions at logon and refresh them regularly in the background, asking the DC which GPOs apply to them and applying the bundle in order, nearer containers generally having the last word over farther ones. The experience from the desk is invisible — your machine simply *is* configured the company way — and that invisibility is the point.

> [!IMPORTANT]
> Now read Group Policy with the permission-slip glasses from earlier. A GPO is an object; objects have permission slips; and whoever holds a *write* right on a widely linked GPO — or the right to link their own GPO to a privileged OU — holds, in effect, the power to push settings or code to every machine in that scope. The skill calls Group Policy a *multiplier* on any rights finding for exactly this reason: one careless entry on one slip becomes instructions on a thousand desks. Nothing about that requires the policy system to be broken. It is the centre-push design, working as built, aimed by whoever the slips allow.

When several GPOs apply to the same machine, they are applied in a fixed order — local settings first, then site, then domain, then OU, with later writers generally winning over earlier ones — and two refinements let administrators bend that flow deliberately. <mark>Security filtering</mark> narrows a linked GPO to only the groups it names, so a policy linked to a whole OU can still land on just its intended team. And inheritance can be blocked at an OU, or overridden by a link marked *enforced* from above — a small constitutional system of blocks and overrides that decides, for every machine, which of the centre's several voices has the final word. Reading a machine's *effective* policy means resolving all of it, not reading any single GPO — the same effective-rights lesson as the permission slips, wearing a second costume.

One more storage fact, because the skill's enumeration table names it directly: the policy files themselves live in <mark>SYSVOL</mark>, a folder shared by every DC and readable by every domain user, by design — machines must be able to fetch their instructions. Anything sensitive left in a logon script or an old policy file in SYSVOL is therefore published to the entire office, and such leftovers are findings, not curiosities. The centre's out-tray is a public shelf.

Every domain is born with two policies already written, and their names are worth knowing because reports cite them constantly. The <mark>Default Domain Policy</mark> is where the domain-wide password and lockout rules live — the numbers the gate section told you to learn before any guessing. The <mark>Default Domain Controllers Policy</mark> governs the librarians themselves: who may log on to them, what they audit, how they behave. Both are ordinary GPOs under the ordinary rules — linked high, inherited widely, editable by whoever their slips allow — which is why "who can edit the default policies" is one of the first questions a careful reader of the book learns to ask.

## Kerberos, at story level: tickets and the KDC

> **The big idea:** Kerberos lets you prove who you are all day without your password travelling all day — you carry tickets instead, and tickets are what servers check.

One problem remains. If your password had to be sent to every server you touched — the file server, the mail server, the wiki — then every one of those servers, and every network path between, would be a place your password could be caught. <mark>Kerberos</mark>, the authentication protocol at AD's heart (standardized as RFC 4120), exists to make that unnecessary. Its shape is a cloakroom. You do not carry your coat around the theatre all evening, and you do not keep re-proving you own one; you hand it in once, receive a claim ticket, and the claim ticket is what you show.

The theatre staff here is the <mark>Key Distribution Center</mark>, the KDC — a service running on every domain controller, in two halves that are really one desk: the half that checks passwords, and the half that issues tickets for services. The morning ceremony, step by step:

1. You type your password at logon. Your machine proves it to the KDC — without sending the password itself across the wire — and the KDC answers with the master claim ticket: the <mark>ticket-granting ticket</mark>, the TGT. Think of it as the stamped hand at the venue door: *this person checked in properly; believe them for the next several hours.*
2. Later, you open the shared drive. Your machine quietly shows the TGT to the KDC's ticket half and asks for a ticket to that one file server.
3. The KDC returns a <mark>service ticket</mark>: a sealed note, readable only by that file server, saying who you are and which groups you belong to.
4. Your machine presents the service ticket to the file server. The server opens the seal — which only it and the KDC could have made — trusts the contents, and lets you in under exactly your rights. Your password never travelled, and the file server never had to ask the DC anything.

```mermaid
flowchart TD
    U["You, at your desk machine"]
    K["KDC - on the domain controller"]
    F["File server"]
    U -->|"1 - prove the password once"| K
    K -->|"2 - ticket-granting ticket"| U
    U -->|"3 - show the TGT, ask for the file server"| K
    K -->|"4 - service ticket"| U
    U -->|"5 - present the service ticket"| F
    F -->|"6 - access under your rights"| U
```

```diff
- Kerberos sends your password to every server you use
+ Kerberos sends tickets — the password itself stays with the KDC
```

Two details complete the story honestly. First, the seal: a service ticket is protected with the *service account's* own key — the key of the account the service runs as — which is why the KDC never needs to call the service, and why, as the skill puts it, passwords, hashes, and ticket keys are equivalent assets at different lifetimes: each can stand in for identity until it is changed or expires. Second, the group list inside the ticket is how the file server knew your rights without a second lookup — the ticket is not just proof of name, it is a portable copy of your authorization facts, stamped by the KDC.

> [!NOTE]
> Kerberos runs on clocks. Tickets carry lifetimes, and the two ends of a conversation must agree on the time within a small tolerance — five minutes by default in Microsoft's Kerberos policy. This is why the domain controllers' other quiet duty, serving as the estate's time source, matters: a machine whose clock drifts too far does not get mysterious errors, it gets *refused*, correctly, by a protocol that cannot tell drift from forgery.

This is deliberately the story level only. The full ceremony — the message types, the encryption choices inside tickets, pre-authentication, delegation in its three flavours, and the family of ways each piece has been bent, from requesting crackable service tickets to forging tickets outright — is the planned leaf `kerberos-explained` on this same twig, and the operator depth lives in the skill. What this chapter needs you to carry forward is only the shape: *passwords stay home, tickets travel, and whoever holds the right key can mint belief.* The older sibling, NTLM — a simpler challenge-and-response protocol that Kerberos largely replaced — survives in corners of most estates, and its relay-shaped weaknesses are part of the tour in the final section.

The two ticket kinds, side by side:

| Ticket | Issued by | Presented to | What it gets you |
|---|---|---|---|
| Ticket-granting ticket (TGT) | The KDC, after the password proof | The KDC itself | The right to ask for service tickets without proving the password again |
| Service ticket | The KDC, on showing a TGT | One named service | Entry to that service, under your rights, for that ticket's lifetime |

Lifetimes are policy, not physics: a TGT in a default domain lasts ten hours, renewable for days, and a service ticket lives no longer than the TGT behind it. When the TGT expires, the morning ceremony runs again. Those numbers are set in the same central rulebook as everything else — and the skill notes one hardened exception by name: members of the Protected Users group (RID 525) get TGTs capped at four hours, no NTLM, no weaker encryption, and no delegation, because the estate has decided those identities are worth inconveniencing.

One step of the ceremony deserves a plainer look, because a whole attack family grows out of its absence. In step one, the machine normally proves knowledge of the password *before* the KDC hands over anything attackable — that is <mark>pre-authentication</mark>. An account can be flagged to skip it, a leftover from very old software. For such an account, anyone who knows only its name can request the first Kerberos answer and attack the material in it offline, at leisure, with no further contact with the DC. The finding, as the skill frames it, stands on the configuration alone: the flag is enumerable by directory read, each account carrying it needs an owner and a reason, and proving crackability is done on one account, not the whole set.

A last honest note on the ceremony's weak seam, because the story level should not oversell it. The password proof in step one is the strongest moment of the morning; everything after it runs on *possession* — of the TGT, of service tickets, of the machine session itself. Whoever steals the tickets from a machine's memory holds the identity for the tickets' remaining lifetime, without ever learning the password. That is not a flaw in the story; it is the story's trade, stated in the skill's terms as tickets, hashes, and keys being equivalent assets at different lifetimes. It is also why the tiering habit in the defender's half — crown-jewel identities never descending to ordinary machines — matters as much as any password rule in the book.

## One morning logon, end to end

> **The big idea:** Every piece of machinery in this chapter fires in the first ninety seconds of the working day — the logon is where the whole directory performs at once.

Assemble it now, in order, with the chapter's cast in their places. A user — call her Sari, an ordinary account in the lab sense, `lab.user01`'s colleague — sits down at a workstation she has never used before and types her password. What happens next, beat by beat:

1. The workstation wakes already knowing its domain's name, and asks DNS for the domain's SRV records — *who are this domain's librarians, near this site?* DNS names the site's domain controllers.
2. The workstation chooses a DC and opens an LDAP conversation, binding as itself — machines authenticate too — to confirm the lay of the land.
3. Sari's password is proven to that DC's KDC, through Kerberos pre-authentication. The KDC checks the account object: enabled, unlocked, password current. It issues her machine a TGT.
4. The workstation asks the directory, over LDAP, for the facts the logon needs: Sari's group memberships, the path of her profile, the policies that apply to her and to this machine.
5. Group Policy arrives from SYSVOL on the DC: the machine settings first, then the user settings — drives mapped, screen lock armed, the office's rules made local.
6. Sari opens the team share. Her machine shows the TGT to the KDC, receives a service ticket for the file server, and presents it; the file server opens the seal, reads her groups from the ticket, and checks its own permission slips.
7. She opens her mail. Same dance, different service ticket, no password typed, no password sent.
8. Mid-morning, an administrator in another building disables a stale account on a different DC. Replication carries the change; within minutes every librarian in the estate gives the new answer.

Nothing in those eight beats is a separate product. It is one system: DNS finding, LDAP asking, Kerberos vouching, policy instructing, replication agreeing. When any single beat is misconfigured — a stale SRV record, a permissive slip, a flagged account, a drifted clock — the failure surfaces somewhere in this ninety seconds, wearing a disguise. Learning to walk the logon slowly is what turns "the network is down" into a diagnosis, and it is the same walk, read from the other side, that the map-level tour in the next sections turns into paths.

One Kerberos word is deliberately left as a signpost, because the tour at the end of this chapter names a family after it: <mark>delegation</mark>. Sometimes a service must act *for* you — the wiki server fetching from the file server in your name, so the file server can apply your rights rather than the wiki's. Kerberos can lend your identity onward in this way, in several strengths, from "to any service at all" down to "to this one named service only." The strongest form belongs almost nowhere; the narrow forms are legitimate and common. The full treatment — flavours, markers, and proofs — lives in the skill and the planned `kerberos-explained` leaf; the foundations fact is simply that the lending exists, is configured per account and per machine, and is recorded in the book like everything else.

## Trusts: directories that agree to believe each other

> **The big idea:** A trust is one directory accepting another directory's word for who its people are — powerful, directional, and never a wall by itself.

Companies merge, split, and partner, and directories must cope. A <mark>trust</mark> is a recorded agreement between two domains: the *trusting* domain agrees to accept authentication performed by the *trusted* domain, so a user whose account lives over there can be granted access to resources over here, under rights assigned here. The person's home directory still vouches for who they are; the trusting side decides what that identity may do. Inside one forest, trusts are automatic: every domain trusts its parent, both ways, and the belief chains — parent trusts child, child trusts grandchild — which is one more reason the forest, not the domain, is the boundary. Between forests, and with outside companies, trusts are created deliberately, one agreement at a time.

The properties that decide what a trust actually does:

| Trust property | What it decides | The signal worth recording |
|---|---|---|
| Direction | Inbound, outbound, or both — which side may authenticate where | A two-way trust spoken of as if it were one-way |
| Transitivity | Whether belief chains onward to the other side's own trusted partners | A child domain assumed isolated from its forest root |
| Selective authentication | Whether only named computers accept the other side's logons, or all of them do | Trust-wide authentication left on where named-computer control was intended |
| SID filtering | Whether foreign identity numbers are stripped from cross-trust tickets | Filtering disabled on a boundary that was assumed hard |

One mechanism in that table earns a plain-words sentence of its own. Accounts carry their SID, and an account migrated from an old domain sometimes carries its *old* SIDs along as a history — normally harmless bookkeeping. Across a trust with filtering off, a history entry naming a privileged group on the trusting side can be believed as if it were current membership: yesterday's identity, honoured today, in a building it no longer belongs to. The skill's discipline is to prove such things from trust properties and test accounts, never by migrating a real user — but the configuration question is one any reader can now ask of any trust they meet: *which direction, how far does belief chain, and what gets filtered on the way through?*

Trusts come in two weathers. A <mark>forest trust</mark> joins two whole forests and can be transitive across each side's domains. An <mark>external trust</mark> joins two specific domains, is never transitive, and is the older, narrower instrument — often a leftover from a migration that finished years ago. The two are documented interchangeably in many estates and behave quite differently, which is why the skill's trust table insists on recording the type as found rather than as remembered.

A trust also has a password, like any account: the two sides share a trust account whose password is rotated automatically on a schedule. A trust whose password is ancient — set by hand during some long-forgotten migration and never rotated since — is a small fact with a long shadow, and it belongs in the same register as every other stale credential in this chapter. Trusts, in other words, are not plumbing laid once and forgotten. They are identities, with hygiene, and they appear on the map as edges *with a direction drawn on them* — an undirected note that "a trust exists" cannot support a claim about a path in either direction.

A merger makes trusts concrete. Company A buys Company B; on Monday, B's engineers need A's file shares, while A's administrators quite reasonably do not want B's entire estate believing-worthy by default. The trust created for this is a deliberate, recorded object: perhaps one-way, so B's people can be granted A's resources while A's accounts gain nothing in B; perhaps with selective authentication, so B's logons are accepted only on the named project servers and nowhere else. Every property in the table above is a dial on that one agreement. The failure mode the skill watches for is not the trust's existence but its drift: the project ends, the companies fully merge or fully part, and the agreement — its direction generous, its filtering off, its password ancient — remains in the book, believed by machines that have forgotten the meeting where it was agreed.

## Where the abuse paths hook in: the map-level tour

> **The big idea:** Nothing in this section is a broken feature — abuse in a directory is ordinary rights, patiently chained, and the chain is only visible on the map.

Everything so far is legitimate machinery doing its designed job. So where does an attacker fit in? The skill's founding observation answers it: most compromises of a directory are not software exploits. They are legitimate features, configured permissively over years — a service account with a weak password, a permission slip nobody remembers granting, delegation set up for a project that ended — and the attacker's advantage is *transitivity*. No single misconfiguration needs to hand over the domain. A chain of ordinary rights composes into a path: read a property, reset a password, write a service name, control a group that controls a computer. Defenders see individual settings. The graph sees the chain.

```mermaid
graph TD
    A["An ordinary low-privilege account"]
    B["A group nobody audited, nested inside another"]
    C["A write right on a service account"]
    D["That service accounts password, recovered offline"]
    E["Local administrator on one server"]
    G["A privileged operators session on that server"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> G
```

Read the diagram as the whole branch in miniature. Each arrow is an ordinary, documented feature from earlier in this chapter — group nesting, a permission slip, a service ticket requested through Kerberos, a logon session. The path exists only when the arrows are drawn *together*, which is why the skill's method is graph-first: enumerate the directory into a map, then prove one path at a time, hop by hop, with test objects, stopping at proof rather than exercising destruction. The families that the paths are built from, at concept level:

| Family | One-line essence |
|---|---|
| Enumeration and graph analysis | Collect users, groups, computers, sessions, and rights into paths — the map itself |
| Kerberos attacks | Request ticket material the protocol happily issues, then attack it offline |
| Password attacks | Low-and-slow guessing, kept far under the lockout policy, or offline cracking of captured material |
| ACL abuse | Excessive rights on users, groups, computers, OUs, and the domain object itself, converted step by step into identity |
| Delegation abuse | Services trusted to act for users, trusted further than they should be |
| AD CS abuse | The office's own certificate factory issuing certificates that name the wrong identity |
| Relay and coercion | Trick a machine into authenticating, then forward that authentication where signing does not block it |
| Lateral movement and persistence proofs | Owned credentials and tickets used to demonstrate reach, one named host at a time |
| Hybrid Entra ID | Paths that cross the bridge between the office directory and the cloud, in either direction |

Two of those families get their own leaves on this branch's planned twig, *abuse-paths*: `ad-cs-explained`, on the certificate services that can convert a request into a privileged identity, and `windows-internals-tour`, on the Windows machinery underneath the directory that so many paths pass through. The Kerberos family's deep dive is the `kerberos-explained` leaf planned on *this* twig. This chapter deliberately goes no further than the map: naming the families and showing where they hook into the machinery is the foundations job. The techniques, the proof standards, and the gates for each family live in the skill, and they are gated there for the reasons the first section of this chapter recorded.

> [!IMPORTANT]
> The defender's mirror of everything above is one sentence long: **draw the same map.** The graph that shows an assessor the cheapest path in also shows the defender the cheapest break point — very often a single inherited permission slip on an early hop, whose removal breaks not one path but the whole class of them. A fix is only proven the graph's way, too: re-collect the directory, re-run the path, and confirm the chain is gone rather than merely interrupted at the hop that was reported.

The map itself is drawn with tools that automate exactly the reads this chapter taught. The best known is <mark>BloodHound</mark>, which collects the directory — users, groups, computers, permission slips, sessions — and draws it as a graph, nodes joined by edges: *member of*, *can administer*, *has a session on*, *holds this write right over*. Its built-in questions are the ones this section has been circling: what is the shortest path from what we hold to the domain's crown jewels, which single group or OU appears in the most paths, and what does this newly owned identity actually buy beyond one host? The skill's discipline around the tool is as important as the tool: record which identity collected the data, because rights are per-principal and a different collector draws a different graph; cross-check one edge of each kind by raw LDAP before spending a hop on it; and keep dead ends in the notes, because a path the graph proposed but reality filtered out is still knowledge about the estate.

Certain nodes on the graph are flagged before any path is even run, because membership in them is never ordinary. The skill's watch-list, in plain words:

| Group or role | Why it is flagged on sight |
|---|---|
| Domain Admins and Enterprise Admins | Direct control of the domain, or of the whole forest |
| Schema Admins | The right to rewrite the book's rulebook — should normally stand empty |
| Backup Operators and Server Operators | Backup, restore, and service control on the librarians themselves |
| Account Operators | Creating and modifying accounts outside the protected groups |
| DNS Admins | Historical paths from DNS configuration into the DC's own services |
| Group Policy Creator Owners | Policy creation that becomes reach when combined with link rights |
| Synchronization and certificate authority administrators | The bridge roles and the certificate factory — tier-zero in everything but name |

For each flagged group, the register records the membership count, the stale members, and — the question that turns a list into a path — whether those members also log on to ordinary workstations, where their tickets and credentials sit within reach of whoever controls that machine. The estate's tiers only protect anyone if the crown-jewel identities never descend to the floors where the ordinary compromises happen.

What "prove one path at a time" looks like as a rhythm — methodology, not technique — is worth one table, because it is the shape every engagement in the skill follows:

| Beat | The move | What counts as evidence |
|---|---|---|
| 1 | Authenticate as the supplied test identity; record groups, policies, DCs, functional levels | The identity's own answers, from the directory itself |
| 2 | Collect the directory read-only and draw the graph; run the built-in shortest-path questions | The collection's timestamp, the collector, the query results |
| 3 | Take the shortest candidate path and verify its first edge by a direct LDAP query | The edge confirmed independently of the graph tool |
| 4 | Prove the mechanism on a test object first — the same right, exercised where it can harm nothing | Before-and-after attribute values on the test object |
| 5 | Apply the proven mechanism once, on the in-scope target; stop at the proof the scope defines | The single successful result, recorded per hop |
| 6 | After the fix, re-collect and re-run the same query | The path class gone from the new graph, not just the reported instance |

Two honesty rules ride on that rhythm. A time-dependent edge — a privileged user's session on a server, there now and gone at lunch — is never upgraded to a proven hop; it is reported as a hypothesis with its precondition named. And a path is claimed only to the last *proven* hop: "proven to local administrator on the named server; the final hop is a hypothesis" is a complete and respectable sentence, while "domain compromised" on the same evidence is not.

## The defender's half: keeping the book honest

> **The big idea:** Every defensive habit in a directory is the mirror of a map fact — you defend the book by knowing its effective state, not its intended one.

Nothing in this chapter's machinery is optional or exotic, so defence is not about switching AD off; it is about keeping its effective state close to its intended one. The habits, each tied to the section that motivates it:

| Habit | The map fact it answers |
|---|---|
| Audit effective rights, not explicit ones — nesting and inheritance included | Slips read at face value are how chains stay invisible |
| Keep privileged groups small, current, and empty of stale members | Every member is a standing path the graph will find |
| Give service accounts long, managed passwords — or use group Managed Service Accounts, whose passwords the directory itself rotates | A person-chosen service password is a ticket waiting to be cracked offline |
| Remove the pre-authentication exemption wherever it lingers | The flag alone is the finding, before any cracking |
| Hold tier-zero identities off ordinary workstations | A privileged session on a compromised machine is the classic last hop |
| Watch who can write GPOs, link them, and edit the slips on OUs | The centre-push system aims wherever its slips point |
| Require LDAP signing and channel binding; prefer LDAPS | An unsigned channel is where relay and tampering live |
| Review trusts like identities: direction, transitivity, filtering, password age | A forgotten trust is a door drawn on nobody's map |
| Keep privileged cloud roles on cloud-only accounts, unsynchronized | The bridge carries compromise in both directions |

Walked as a rhythm rather than a checklist, the defender's work is the assessor's work run on a schedule: re-collect the directory, re-draw the graph, re-run the shortest-path questions, and treat every new edge the way the skill treats a finding — as a claim to verify and a break point to price. The estates that stay honest are not the ones configured perfectly once; they are the ones whose book is re-read often enough that drift is caught while it is still one slip, one flag, one stale member — while it is still cheap.

Walked as a checklist, the honest estate answers yes to every line:

- [ ] Every privileged group's membership is small, named, and reviewed — and Schema Admins stands empty.
- [ ] No account a human chose the password for holds standing privilege, and service accounts are managed or long and random.
- [ ] The pre-authentication exemption survives nowhere without an owner and a reason on record.
- [ ] Tier-zero identities never log on to ordinary workstations.
- [ ] GPO edit and link rights are held as tightly as the reach they grant.
- [ ] LDAP signing and channel binding are required, not merely supported.
- [ ] Every trust's direction, transitivity, filtering, and password age is recorded and current.
- [ ] Privileged cloud roles belong to cloud-only accounts, and the sync bridge is guarded as tier zero.
- [ ] The graph is re-drawn on a schedule, and new shortest paths are treated as findings until explained.

## The story, retold in one breath

> **The big idea:** One book, kept by librarians, asked in LDAP, found through DNS, ruled by policy, and entered with tickets — that is the whole directory.

> An office keeps one book — objects for every person, machine, and group — on special servers whose copies stay in step; every machine consults the book instead of remembering privately, and that is what one account, everywhere, is made of.

The containers nest for administration — OUs inside domains, domains inside trees, trees inside the forest — while only the forest is a wall. Questions reach the book in LDAP, after DNS has named the librarians through their SRV records. Rules flow the other way, pushed from the centre as Group Policy and applied by every desk. Entry is by ticket: prove the password once to the KDC, carry the TGT, trade it for service tickets, and let each server open its own sealed note. Trusts extend belief between directories, in recorded directions, with recorded limits. And because every one of those connections is ordinary and legitimate, the abuse of a directory is a story of chains, not break-ins — which is why the branch that follows this chapter teaches you to read the map before it teaches you anything else.

Read back over the chapter, one habit is worth keeping above all the facts: whenever a directory surprises you — a right that should not exist, a logon that should not work, a trust nobody remembers — ask which of the chapter's mechanisms produced the surprise, and read its *effective* state rather than its intended one. The book is never lying. It is only ever being read too narrowly.

## Sources & references

> **The big idea:** Everything in this chapter traces to the vendor's own documentation, the protocol standards, or the skill — check any claim at its source.

- Microsoft Learn — Active Directory Domain Services. The vendor's documentation for the AD DS role: the distributed database of objects, the hierarchical containment structure of forest, domains, and organizational units, and the domain controller's place in it. https://learn.microsoft.com/en-us/windows/win32/ad/active-directory-domain-services
- Microsoft Learn — Introduction to AD DS (training module). Microsoft's own introductory path through the same vocabulary this chapter uses: directory services, users, groups, computers, forests, domains, sites, domain controllers, and organizational units. https://learn.microsoft.com/en-us/training/modules/introduction-to-ad-ds/
- Microsoft Learn — Active Directory Domain Services authentication and Kerberos hardening (training module). Microsoft's own treatment of the authentication machinery at this chapter's centre, and of the hardening posture the defender's half summarizes. https://learn.microsoft.com/en-us/training/modules/active-directory-authentication-kerberos/
- RFC 4511 — Lightweight Directory Access Protocol (LDAP): The Protocol. The standard behind the search filters and bind operations in this chapter. https://www.rfc-editor.org/rfc/rfc4511
- RFC 4120 — The Kerberos Network Authentication Service (V5). The standard behind the KDC, the ticket-granting ticket, and service tickets. https://www.rfc-editor.org/rfc/rfc4120
- RFC 2782 — A DNS RR for specifying the location of services (DNS SRV). The standard behind the SRV records through which clients locate domain controllers and KDCs. https://www.rfc-editor.org/rfc/rfc2782

The full reference for everything in this chapter — the graph-first methodology, the enumeration and path families in depth, delegation, certificate services, relay, hybrid paths, and the complete authorization gate — is the skill file linked at the top: [Arsenal/active-directory/offensive-active-directory/SKILL.md](../../../Arsenal/active-directory/offensive-active-directory/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
