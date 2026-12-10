# Networks, Systems, and Identity

*You are here: Library (trunk) — back to the [Library front door](README.md)*
**Level:** <kbd>Start here</kbd> — written for a reader with no security background at all.

```mermaid
flowchart LR
    A["Library"]
    B["Foundations (trunk)"]
    C["Chapter 01: How the Web Works"]
    D["Chapter 02: Networks, Systems, and Identity"]
    E["Network branch"]
    F["Identity branch"]
    A --> B
    B --> C
    B --> D
    D --> E
    D --> F
```

The previous chapter followed a request across the web. This one steps back and asks what the request was travelling *through*, what it arrived *at*, and how the machines at both ends knew *who was asking*. Those are three separate foundations — networks (the connectedness), systems (the machines themselves), and identity (the representation of people inside machines) — and nearly every security topic in this Library stands on at least one of them. We will build each one from the ground up, in plain language, and then put them together into the picture of a real organisation: an office, its computers, its people, and the lines of trust between them.

**Before you start:** Chapter 01, [How the Web Works](01-foundations-how-the-web-works.md). This chapter uses its vocabulary — packets, IP addresses, ports, requests — without re-teaching it. Nothing else is assumed; in particular, no mathematics and no prior computing beyond ordinary use.

**Where this leads:** The network branch of the Library and the skills in [`Arsenal/network/`](../Arsenal/network/) build on the first half; the identity branch and [`Arsenal/auth/`](../Arsenal/auth/) build on the last third; and the picture of an organisation assembled at the end is the stage on which the Active Directory chapters and [`Arsenal/active-directory/`](../Arsenal/active-directory/) are set.

> [!NOTE]
> **At a glance:** Three foundations carry nearly every security topic in this Library:
> — <mark>networks</mark>: how machines reach each other — LANs, WANs, routers, NAT, firewalls, segmentation;
> — <mark>systems</mark>: what a machine is inside — operating system, processes, memory, files, permissions, accounts;
> — <mark>identity</mark>: how machines know people — authentication, authorization, passwords, MFA, tokens, federation.
> One word underneath all three, used precisely: trust means dependence.

## A word this chapter will use carefully: trust

> **The big idea:** To trust something is to depend on its behaviour for your safety — and security work is making every dependence explicit, verified, and small.

One word does more work in security than any other, and more damage when used loosely: <mark>trust</mark>. In this Library it has a precise meaning. To trust something is to *depend on its behaviour for your safety* — nothing warmer and nothing vaguer. Your browser trusts the DNS answer in the sense that it will act on it. A database trusts the application in the sense that it will answer its questions. You trust your phone's lock screen in the sense that your accounts' safety depends on it holding.

Stated that way, several folk-sentences dissolve. "Zero trust" cannot mean *trust nothing* — a system that trusted nothing could not act at all. It means: *make every dependence explicit, verify what can be verified at the moment of use, and grant each dependence the smallest scope that works.* "Trusted network" cannot mean *a network whose occupants are good* — it can only mean *a network whose traffic we have decided, perhaps lazily, not to verify further.* And "trust me" from any vendor resolves into a concrete question a beginner can now ask: *what, exactly, will I be depending on you for — and what happens to me when it fails?*

Keep the precise meaning. Every chapter after this one is, in one way or another, an audit of dependences.

## Three questions underneath everything

> **The big idea:** Strip any system down and three questions remain — how machines reach each other, what a machine is inside, and how a machine knows who a person is.

Strip any computer system down and three questions remain, asked over and over at every level:

1. **How do machines reach each other?** (networks)
2. **What is a machine, inside — what runs, what is kept, who may do what?** (systems)
3. **How does a machine know who a person is, and what that person may do?** (identity)

Chapter 01 quietly used all three: packets needed routes (networks), the shop's server was a machine running programs (a system), and the session cookie stood for a person (identity). This chapter makes each one explicit. A useful habit forms here: when you meet any security claim later — any tool, any incident report, any headline — ask which of the three questions it is really about. Most confusion in security writing is a claim about one layer being read as a claim about another.

## Part one: networks — how machines reach each other

> **The big idea:** A network is machines exchanging packets; LANs are neighbourhoods, WANs join them, and borders — firewalls, segments — decide what may cross.

### The smallest network: two machines and a wire

A **<mark>network</mark>** is nothing more mystical than machines that can exchange packets. The smallest useful network is the one in your home: a phone, a laptop, and a router, all able to talk. A collection of machines in one place, under one administration, is called a **<mark>LAN</mark>** — a local area network. Your home has one. So does each office of a company, each school, each coffee shop offering Wi-Fi.

Machines on a LAN find each other by address, exactly as chapter 01 described: each device holds an **IP address** within that network. On home networks these are usually in a small set of reserved ranges kept aside worldwide for private use — addresses beginning `192.168.` are the ones most readers will have seen. "Private" here is a technical term with a plain meaning: these addresses are *not* addresses on the public internet. Ten million homes can all use `192.168.1.5` for a printer simultaneously, the way ten million streets can all have a number 5 house — because each set is only meaningful within its own neighbourhood.

How does a device *get* its address? Usually it asks. When your phone joins Wi-Fi, it calls out, in effect, "I am new here — what is my address, and who is the way out?" A service called **<mark>DHCP</mark>** (Dynamic Host Configuration Protocol) answers with an address, loaned for a period of time, plus directions: the address of the router (the way out) and the address of a DNS resolver (the directory from chapter 01). Notice — you should be noticing this pattern by now — that the newcomer *believes the answer it is given*. On a network you control, the answer comes from your router. On a network someone else controls, it comes from theirs.

### Inside the neighbourhood: wires, switches, and Wi-Fi

Within a LAN, one more piece of machinery deserves a name, because you own one. A **<mark>switch</mark>** is the LAN's internal post sorter: it learns which device sits on which of its sockets and delivers each packet only to the socket it belongs to, rather than shouting it to everyone. Your home router is several devices wearing one coat — a switch for the wired sockets, a wireless access point for Wi-Fi, a router for the way out, a DHCP service, and usually a firewall, all in one plastic box. Unbundling the coat matters for security thinking: when a later chapter says "the access point" or "the switch," it is pointing at one of those jobs, wherever it physically lives.

**Wi-Fi** replaces the wire with radio, and radio has one property wires do not: anyone within range can *hear* the conversation's medium. Wi-Fi therefore encrypts by design — the password you type when joining a network is not merely a door key but part of the machinery that scrambles the traffic between your device and the access point. Two honest qualifications follow. First, the encryption protects the radio hop only: from the access point onward, your traffic is exactly as exposed (or as protected by TLS) as it would be on a wire. Second, everyone who knows the coffee shop's Wi-Fi password holds the same door key you do, which is why public Wi-Fi etiquette in this Library reduces to one line: treat every shared network as if a stranger is listening, and let TLS and tunnels do the protecting. The wireless branch of the Library examines, at working depth, what that listening can and cannot achieve.

A last LAN idea, small but load-bearing: devices on the same LAN can ordinarily talk to each other *directly*, without crossing any border or checkpoint. The LAN is a room, not a corridor of locked doors — which is precisely why segmentation (below) exists, and why "the attacker got onto the network" and "the attacker reached the database" are, on a flat network, nearly the same sentence.

### Leaving the neighbourhood: WANs and routing

A **<mark>WAN</mark>** — a wide area network — is a network of networks: the thing that joins your home LAN to a shop's LAN across the world. The internet is the WAN of WANs, a federation of tens of thousands of independently run networks that agree to carry each other's packets.

The carrying is done by **<mark>routers</mark>**, and their job is worth stating precisely because chapter 01 used it loosely. A router does not know the whole internet. It knows: the addresses of its own neighbourhood, and a table of *directions* — "for packets heading to that range of addresses, hand them to this neighbour." Each router along the way makes the same local decision, and the packet crosses the world as a relay of reasonable local choices, the way a letter crosses a postal system. The tables of directions are maintained by protocols in which networks announce to each other which address ranges they can reach — announcements that, again, are *believed*, and whose occasional falsehood (by error or by malice) has knocked major services off the internet more than once in real history.

You can watch the relay from your own machine. <kbd>traceroute</kbd> (Linux/macOS) or <kbd>tracert</kbd> (Windows) sends packets designed to reveal each router on the path to a destination:

```bash
traceroute example.com
```

```bat
tracert example.com
```

Each line of output is one **hop** — one router that handled your packet — with the time the round trip took. Readers are often surprised by how many hands their traffic passes through, and how international the list is. Nothing about the command changes anything; it asks the network to show its working, which it does, a little grudgingly (some routers decline to answer, and appear as rows of asterisks — silence is also information).

### A field guide to addresses you will actually meet

Addresses stop being abstract once you can recognise the regulars. These are the ones that recur throughout this Library:

| Address | What it is |
|---------|------------|
| `127.0.0.1` | **Loopback** — "this very machine." Services bound only to loopback can be reached from the machine itself and from nowhere else; the name `localhost` points here. |
| `192.168.x.x`, `10.x.x.x`, `172.16–31.x.x` | The **private ranges** (RFC 1918) — meaningful only inside their own network, shared by millions of networks at once. |
| Your router's address, often `192.168.1.1` | The **default gateway** — the way out of the LAN, handed to your device by DHCP. |
| `0.0.0.0` | In a service's settings, "listen on every address this machine has." The difference between a service bound to `127.0.0.1` and one bound to `0.0.0.0` is the difference between a diary in a drawer and a noticeboard in the street — a distinction later chapters lean on heavily. |
| `255.255.255.255` | **Broadcast** — "everyone on this LAN." DHCP's first shout uses it, because a newcomer has no address yet and knows nobody's. |
| `169.254.x.x` | A self-assigned address a device gives itself when DHCP never answered — a symptom, visible in the wild, that the loan system failed. |

Two vocabulary words ride along with addresses. A **subnet** is a neighbourhood within a network — a range of addresses treated as "local" to each other. And every address is paired, in a machine's settings, with a rule for telling local from foreign (historically written as a *netmask*): if the destination is local, deliver it directly; if foreign, hand it to the gateway. That tiny decision — *local or foreign, direct or via the gate* — is made for every packet your devices have ever sent.

### NAT: one public face for a whole household

Your home LAN uses private addresses, but the public internet cannot deliver packets to private addresses — they are meaningless outside your neighbourhood. So how does your phone's request reach the shop, and how does the answer find its way back to *your* phone rather than your laptop?

The answer is a piece of quiet machinery in your router called **<mark>NAT</mark>** — Network Address Translation. As your packet leaves, the router rewrites its return address to the household's single *public* address (the one your provider assigned to the router itself), notes in a table "this conversation belongs to the phone," and when replies arrive, consults the table and delivers them to the right device. To the outside world, your entire household appears to be one machine. The shop from chapter 01 never saw your phone's address; it saw your router's, plus the port number NAT used to keep your household's conversations apart — ports doing double duty, as chapter 01 hinted.

One more consequence of address-sharing deserves a line, because it revises a chapter 01 simplification honestly. Your household's public address may not even be your household's alone: many providers, short of public addresses, place their customers behind *provider-level* NAT as well, so the address the shop sees may be shared by a street, a town, or a mobile network's whole city of subscribers. This is a second reason (chapter 01 gave the first) why an IP address is a weak witness to identity: it names a doorway, at a moment, behind which any number of people may be standing. Systems that ban, blame, or bill "an IP address" as if it were a person are making an arithmetic error with human consequences, and later chapters treat IP-based evidence with corresponding care.

> [!WARNING]
> NAT has a security side-effect that is widely misunderstood. A device behind NAT is hard to reach *from outside* without an invitation, because unsolicited packets arrive at the router with no entry in the table — there is no way to know which inside device they are for, so they are dropped. This makes NAT act a little like a wall, and many people describe it as one. Honesty requires the correction: **NAT is not a security mechanism; it is an address-sharing mechanism with a convenient side-effect.** It does nothing about connections your devices initiate (which is most attacks' preferred direction anyway), nothing about traffic between devices inside the home, and nothing a real firewall does not do deliberately and better. Later chapters will insist on the distinction, because confusing "unreachable by accident" with "protected by design" is how real networks come to grief.

### Firewalls: policy at the border

A **<mark>firewall</mark>** is a checkpoint with a written policy. It sits at a border — between your LAN and the internet, between two parts of a company, around a single machine — and examines each packet or connection against its rules: *this kind of traffic may pass, in this direction, between these parties; everything else, no.* Rules are typically written in terms of addresses, ports, and direction: "anyone may knock on the web doors (80, 443) of the public servers; only the administrators' machines may knock on the administration door (22), and only from inside; nothing outside may start a conversation with the database machines at all."

Three properties of firewalls repay attention:

- **A firewall enforces policy; it does not create it.** The rules are the security decision, written by people. A firewall faithfully enforcing a careless policy is a faithful, careless firewall. Much professional security work is not touching the checkpoint but auditing the rulebook.
- **The default matters more than the rules.** A policy of "deny everything not explicitly allowed" fails closed: a forgotten rule means something legitimate stops working and gets noticed. A policy of "allow everything not explicitly denied" fails open: a forgotten rule means a hole nobody notices. The industry's considered answer is deny-by-default, and you will meet that principle — *<mark>default deny</mark>* — in every branch of this Library wearing different clothes.
- **Firewalls see traffic, not meaning.** A checkpoint can see that a conversation is happening with the web door of a server; it cannot, by itself, judge whether the web request inside that conversation is honest. That judgement belongs to the application (chapter 01's richest attack surface). Layers check what layers can see — a sentence worth memorising.

### Protocols: agreements all the way down

One word has appeared in every part of this Library and deserves a paragraph of its own. A **<mark>protocol</mark>** is an agreement about a conversation: what may be said, in what form, in what order, and what each side may assume. HTTP is a protocol. So are TCP, DNS, and DHCP — and so, in their own ways, are the login ceremony at an IdP and the TLS handshake.

Protocols matter to security for a reason that is easy to miss: *an agreement is also a prediction*. Each side of a protocol conversation predicts what the other side will send, and builds its behaviour on that prediction. Where the prediction is loose — where the agreement leaves a case unspecified, or two implementations interpret the same sentence differently — behaviour diverges, and divergence between machines that must agree is, as chapter 01 concluded, a place an attacker can stand. A surprising fraction of this Library's technique chapters are, at bottom, the study of one protocol's loose sentence.

> [!IMPORTANT]
> A second consequence: protocols are *public*. The agreements are published (the RFCs in this chapter's sources) precisely so that strangers' machines can interoperate. Nothing about a system's security may therefore rest on the secrecy of its protocols — only on the secrecy of its keys and credentials. That principle, stated by Auguste Kerckhoffs in 1883 about military ciphers, remains the load-bearing assumption of the entire field: **the system must remain secure even when everything about it, except the key, is public knowledge.**

### Reading a rulebook: a firewall policy, translated

Rulebooks are written in a compressed dialect; here is a small one, translated line by line, for the company this chapter will shortly assemble. Direction is from the traffic's point of view:

| # | Rule, as written | In plain words |
|---|------------------|----------------|
| 1 | Allow inbound TCP 443 to the web servers, from anywhere | The public may use the website. This is the one deliberate hole in the border, and it exists because the business does. |
| 2 | Allow inbound TCP 22 to servers, from the office segment only | Administration is possible, but only from machines already inside — an outsider who steals a server password still lacks the *location* the rule demands. |
| 3 | Deny inbound, everything, to the database segment | Nothing outside the application segment may even *start* a conversation with the databases. Not "log in." Not knock. |
| 4 | Allow the application segment to reach the database segment on the database's port only | The one legitimate conversation, permitted in its exact shape and no other. |
| 5 | Deny all other traffic by default | The rule that makes the others meaningful: anything nobody wrote down is refused. |

Read the table as a story about intent. Rules 1 and 4 describe the business. Rules 2 and 3 describe the fears. Rule 5 describes the philosophy. When professionals "review a firewall," they are reading exactly this story and asking whether it still matches the organisation the business has become — because rulebooks, like authorizations, accumulate: every emergency exception ever granted is still in there, faithfully enforced, long after the emergency is forgotten.

### Segmentation: walls inside the building

If the only wall is at the border, then anything that gets inside — a compromised laptop, a malicious guest, a careless click — can wander the whole interior freely. Organisations therefore divide their networks into segments with checkpoints between them: the guest Wi-Fi cannot reach the staff machines; the staff machines cannot reach the database segment directly; the machines that run the building (printers, cameras, thermostats — chronically the least maintained computers in any organisation) sit in a segment of their own, allowed to talk to almost nothing.

The analogy is a building with locked interior doors rather than one strong front door and open corridors. The security term for the underlying principle is **<mark>least privilege</mark>** applied to networks: every machine should be able to reach exactly what its job requires, and nothing else. You will meet least privilege again in systems, and again in identity. It is arguably *the* recurring idea of this entire Library; notice it each time it reappears.

### Worked reasoning: one packet's commute, retold at this level

Chapter 01 followed a web request; let us re-walk its first steps with this chapter's vocabulary, to fix the ideas in place. Your phone joins the home Wi-Fi: the access point checks the network password, and DHCP loans the phone an address — say `192.168.1.23` — and tells it the way out is `192.168.1.1`, the router. You tap the shop's link. The phone builds packets addressed to the shop's public address. The first packet's destination is *not* on the home LAN, so the phone delivers it to the router (the switch inside the router's coat carries it there). The router consults its NAT table, opens an entry — "the phone at .23, using this port, is talking to the shop" — rewrites the packet's return address to the household's public address, and forwards it to the provider's nearest router. From there the relay of local decisions begins. Replies return to the household's public address; the router reads its table backwards, restores the phone's private address, and the switch delivers the packet to the phone and to no one else.

Every mechanism from Part One appeared exactly once, doing exactly its one job. When a home network "stops working," one of these jobs has failed, and the symptoms localise it just as chapter 01's status codes localised web failures: devices can talk to each other but not to the internet (the way out, NAT, or the provider is at fault); nothing can join (the access point or DHCP); one device is exiled while others thrive (its loan, its entry, its own configuration). Diagnosis is the art of matching a symptom to the smallest mechanism that explains it — a sentence that applies, unchanged, to every branch of this Library.

## Part two: systems — what a machine is, inside

> **The big idea:** A machine inside is an operating system managing hardware on behalf of programs — inventing processes, files, and users, and checking permissions on every touch.

### Waking up: what happens before anything you recognise

A machine's day begins before any login screen, and the sequence explains several later ideas, so here it is in one honest paragraph. Power arrives; a small fixed program in the machine's firmware (the **BIOS**, or its modern successor **UEFI** — the machine's most primitive instructions, stored on the machine itself) checks the hardware and finds the disk; from the disk it loads the operating system's core, the **<mark>kernel</mark>**, which takes command of the processor and memory; the kernel starts the first services, mounts the filing cabinet, and only then presents the surfaces you know — a login prompt, a desktop, a listening web service. "Booting" is this whole relay.

Why a security chapter cares: each hand-off in the relay trusts the next runner. Firmware trusts the disk's loader; the loader trusts the kernel it found. An attacker who can alter an early runner owns every later one while leaving them all apparently untouched — the deepest form of the landlord problem. Modern machines therefore *verify* the relay (a feature called Secure Boot, in which each stage checks the next stage's signature before running it — certificates again, doing the same job as in chapter 01). The firmware layer is also why "reinstall the operating system" is not an absolute cure: the reinstall replaces a runner, not necessarily the track.

### The operating system: the manager of the machine

A computer's hardware — processor, memory, storage, network card — is capable but illiterate: it does not know what a "file" or a "user" is. The **<mark>operating system</mark>** (Windows, macOS, Linux, Android, iOS) is the layer of software that invents those ideas and manages the hardware on behalf of everything else. Picture it as the manager of a very fast, very literal workforce: it decides which program runs at each instant, which slice of memory belongs to whom, which program may use the disk or the network, and it keeps the accounts.

Everything above the operating system — your browser, the shop's application — lives in a flat it does not own, under rules it did not write. That is why "the operating system decided" is the end of so many arguments, and why compromising the operating system itself (rather than an application) is such a serious event: the attacker stops being a tenant and becomes the landlord.

### Processes: programs, alive

A **program** is a file: instructions stored on disk, doing nothing. A **<mark>process</mark>** is a program *running*: the same instructions brought to life, given memory, and granted turns on the processor. One program can be alive many times at once (your browser may run as dozens of processes, one per tab and task — a deliberate design, so that one dying or misbehaving tab does not take the rest with it), and each process lives in its own fenced area, at least in principle.

Your own machine will show you its living processes. On Linux or macOS:

```bash
ps aux
```

On Windows, in PowerShell:

```powershell
Get-Process
```

Each line is one process: its owner, an identifying number (the **PID**, process ID), how much of the processor and memory it is using, and the command that started it. Skim the list and you will find far more running than you ever opened — the operating system's own staff, update services, helpers of helpers. That observation is itself a security fact: a machine's real behaviour is the sum of everything running on it, most of it invisible to its owner, and a core professional skill is making that sum legible — knowing what *should* be running so that what should not be stands out.

### Memory: the desk, and why its tidiness matters

**<mark>Memory</mark>** (RAM) is the machine's desk: fast, small compared to storage, and cleared when the power goes. A process's desk holds its working data — and, frequently, its secrets: the password just typed, the key decrypting a conversation, the contents of the document on screen. The operating system fences each process's desk from the others; a process may not simply read across the fence. Attacks that read memory they should not — and programming errors that write outside their own fence and corrupt a neighbour — are a whole family in later branches, but the foundation is here: *memory is where data is most exposed, because it is where data is most useful*, present in plain form, in use. Encryption protects data on the road and on the disk. On the desk, data is open — which is why "the attacker was already on the machine, reading memory" changes every calculation.

### Files and permissions: the filing cabinet and its keys

**Files** are the machine's long-term memory: named bundles of data on storage, organised into folders. Every file — and every folder — carries a small set of facts about itself, among them *who owns it* and *who may do what with it*. The classic scheme, clearest on Linux and macOS, divides the world into three audiences — the file's **owner**, a designated **group**, and **everyone else** — and grants each audience three possible powers: **read**, **write**, and **execute** (run as a program; for a folder, "execute" means to look inside it).

You can read these facts on your own machine. On Linux or macOS:

```bash
ls -l
```

Here is what a few lines of its output are saying, read slowly:

```text
drwxr-xr-x  2 sari  finance   4096 Jan 12 08:41 reports
-rw-r--r--  1 sari  finance  18230 Jan 12 08:39 q4-summary.pdf
-rw-------  1 sari  sari        1675 Dec 28 21:03 id-notes.txt
-rwxr-xr-x  1 root  root     54012 Nov 30 10:15 monthly-close
```

- **`reports`** begins with `d`: it is a folder. Owner Sari may read, write, and enter it; the `finance` group and everyone else may read and enter but not write. A shared team folder, in one line.
- **`q4-summary.pdf`** is a file (`-`) that Sari may read and write, and *everyone else on the machine may read*. On a shared server, that last clause is the one to interrogate: was "everyone" the author's intention, or the default nobody questioned?
- **`id-notes.txt`** is the pattern done right: `rw-------` — the owner alone may read or write; group and everyone have nothing. Private notes, correctly filed.
- **`monthly-close`** is a program (`x` for all three audiences — anyone may run it) owned by `root`: anyone may *run* the landlord's program, but only the landlord may *change* it. The distinction between running a tool and being able to alter it is one of the oldest and most useful in this whole subject.

Four lines, and you have read an organisation's habits: what it shares, what it protects, and where its defaults are doing the deciding. This is what "auditing permissions" means at ground level — not a scanner, but this reading, at scale, with the standing question *was that deliberate?*

Each line begins with a compact code such as `-rw-r--r--`: the first character says whether this is a file (`-`) or a folder (`d`), and the next nine characters are the three audiences' powers in order — owner may read and write, group may read, everyone else may read. On Windows the same idea wears a different interface (lists of named users and groups with allowed actions, visible in a file's Properties under Security), but the idea is identical: *every object carries a written statement of who may do what, and the operating system checks it on every touch.*

Two lessons live here. First, permissions are checked so constantly that they become invisible — until they are wrong, at which point they are usually wrong in the dangerous direction: something readable by everyone that should have been readable by one. Second, permissions attach to *accounts*, not to human beings — which is the bridge to the next idea, and to Part Three.

### Users of the machine: accounts, and the one account that outranks all

> [!WARNING]
> An operating system recognises **user accounts**: named identities, each with its own files, its own permissions, its own view of the machine. When "you" log in to your laptop, the machine is really saying: *processes started in this session will act as this account, and the permission system will judge them by it.* The programs you run inherit your powers — no more, and importantly, no less. A malicious program you are tricked into running does not need to break any rule to read your documents: it *is* you, as far as the filing cabinet is concerned. That single fact explains the majority of everyday computer compromise.

Standing apart from ordinary accounts is the **<mark>administrator</mark>** — on Windows, the Administrator and the elevation prompt that asks "allow this program to make changes?"; on Linux and macOS, the account called **<mark>root</mark>**, and the `sudo` mechanism that lends its powers briefly. This account outranks the permission system itself: it can read every file, change every rule, install new parts of the operating system. Ordinary work is therefore done from ordinary accounts, with elevation requested only when needed — least privilege again, now in its most consequential form, because the difference between "attacker became me" and "attacker became the landlord" is the difference between a bad day and a lost machine.

You can ask your own machine who it thinks you are, right now:

```bash
whoami
```

```bash
id
```

The first prints your account name; the second (Linux/macOS) lists the groups your account belongs to — the audiences through which permissions reach you. On Windows, <kbd>whoami</kbd> works identically in a command prompt. These trivial commands are, in professional practice, among the first things run on any unfamiliar machine, because everything else — what can be read, changed, or reached — follows from the answer.

### Storage and encryption at rest

Memory is the desk; storage is the archive — and archives get stolen whole. A laptop is lost, a disk is discarded, a rented machine is reassigned. **<mark>Encryption at rest</mark>** answers this: the contents of the disk are scrambled with a key, so the disk without the key is noise. Your phone almost certainly does this already, with the key guarded by your lock code; laptops offer the same (BitLocker on Windows, FileVault on macOS, LUKS on Linux). Chapter 01's TLS protected data *in transit*; this protects data *at rest*; and Part Two's desk — memory — is where data sits *in use*, necessarily open. Those three states, and which protection covers which, form a grid worth memorising:

| State of data | Where it is | What protects it |
|---------------|-------------|------------------|
| In transit | Crossing networks | TLS and tunnels (chapter 01) |
| At rest | On disks and in backups | Disk encryption; access permissions |
| In use | In memory, being worked on | The operating system's fences between processes — and little else |

The third row is the honest one, and it explains a recurring pattern in serious incidents: protections that are excellent on the road and in the archive are simply not the question once an attacker is *inside*, reading the desk. Defence in depth begins with knowing which row a given defence covers.

### Logs: the machine's diary

A running machine writes a diary. Operating systems and services record events — logins and failed logins, programs started, errors, connections accepted — as timestamped lines in **<mark>logs</mark>**. Logs are unglamorous and indispensable, for a reason that follows from everything above: permissions and firewalls *prevent* what they can, but prevention is never complete, and when something gets through, the diary is how anyone knows what happened, in what order, and how far it went.

> [!IMPORTANT]
> Three properties make logs a security topic rather than a housekeeping detail. First, logs are only useful if they *survive*: a diary kept on the same machine, writable by the accounts it describes, can be edited by whoever compromises those accounts — which is why serious environments ship logs promptly to a separate store the ordinary accounts cannot touch (defence in depth, applied to evidence). Second, logs are only useful if someone *reads* them: the standing questions at this chapter's end include "where would we see it?" precisely because unmonitored logs are a diary written for nobody. Third, logs are themselves sensitive: a faithful diary of who did what, where, and when is valuable to defenders and attackers alike, and is protected accordingly.

### Software and updates: where programs come from

Every process on a machine arrived somehow. Programs are installed — by the manufacturer, by the user, by an administrator — and then, crucially, they *change*: updates arrive carrying fixes, including fixes for security flaws discovered after release. The interval between a flaw becoming known and the update being applied is one of the most reliable predictors of compromise in real environments, because known flaws come with known instructions. "Patch promptly" is the least exciting sentence in security and among the most valuable.

> [!CAUTION]
> Installation is also a trust decision, usually made invisibly. To install a program is to grant its author the powers of the account installing it — for administrators, landlord powers. Systems therefore check provenance: programs arrive signed by their publishers (a signature the operating system verifies, exactly the certificate idea from chapter 01 wearing work clothes), from curated stores, or from the open internet with no check at all. The differences among those routes are the differences among most real-world infections. The supply-chain branch of this Library is devoted to the question this paragraph opens: *how do you know the program you installed is the program its author wrote?*

### Services: the staff who never log out

Not every process belongs to a person at a keyboard. **<mark>Services</mark>** (called *daemons* on Linux and macOS) are processes that run in the background, without any user logged in, doing the machine's standing jobs: serving web pages, answering DNS questions, listening for remote administration, checking for updates. They run under dedicated accounts of their own — ideally narrow ones, able to touch only their own files. The shop from chapter 01 is, on its server, exactly this: an application service, a database service, each an account, each with permissions, each a tenant of the operating system. When later chapters speak of "compromising the web service," the precise meaning is: *the attacker gained the powers of that service's account* — and what happens next is a permissions question, answered by everything in this section.

### Machines within machines: virtualisation and containers, in plain terms

One modern wrinkle must be introduced here, because later chapters assume it and it confuses every beginner who meets it unintroduced. The "servers" in this chapter are often not physical machines at all.

A **<mark>virtual machine</mark>** is a machine simulated by software: one physical computer pretends to be several complete computers, each with its own operating system, accounts, and permissions, each convinced it is alone. The pretence is maintained by a layer called a *hypervisor*, and the tenants are fenced from each other by it. Renting "a server" from a cloud provider usually means renting one of these simulations on a physical machine shared with strangers — which is why the hypervisor's integrity is a security topic: it is the fence between tenants who have never met.

A **<mark>container</mark>** is a lighter pretence: not a whole simulated machine, but a fenced-off neighbourhood *within* one operating system — its own view of files and processes, sharing the landlord's kernel (the operating system's core). Containers start in a blink and pack densely, so modern services are built from swarms of them; the fence is thinner than a virtual machine's, which is a deliberate trade, made knowingly, and examined in the cloud branch.

For this chapter's purposes the lesson is simple and clarifying: **every idea so far — processes, permissions, accounts, services — applies unchanged inside the simulation.** A virtual machine has users and a root account. A container runs processes as some account. The layers recurse; the questions do not change. When later chapters say "the host" versus "the guest," they mean the physical machine and landlord versus the simulated tenant — and escaping from guest to host is prized by attackers for exactly the landlord reason you now understand.

## Part three: identity — how machines know people

> **The big idea:** Authentication proves who you are; authorization decides what you may do — and confusing the two misdiagnoses every identity failure.

### Accounts: identity's local form

Zoom out from one machine. An **<mark>account</mark>** is a stored claim: a name, a way of proving the name is yours today, and a record of what the name may do. Chapter 01's shop kept accounts; your laptop keeps accounts; a company's systems keep accounts. Part Two showed accounts *inside* one machine; the idea generalises to any system that must distinguish people.

Two jobs are constantly confused in everyday speech, and this chapter's most important act is to separate them:

- **<mark>Authentication</mark>** — proving you are the person the account belongs to. "Who are you, and prove it." (Professionals shorten it to *AuthN*.)
- **<mark>Authorization</mark>** — deciding what that proven identity is allowed to do. "Now that we know who you are, what may you touch?" (*AuthZ*.)

> [!TIP]
> Chapter 01 already smuggled this distinction past you: status `401` means authentication is missing; `403` means authentication succeeded and authorization failed. The separation matters because the two fail differently, are fixed differently, and are attacked differently. A system can authenticate you flawlessly and authorize you disastrously — letting every proven user read everyone's records — and headlines will still call it a "login problem." It was not. Learn to ask, of any identity failure: *which of the two jobs went wrong?*

### Passwords: the shared secret, and its honest limits

The classic proof is the **<mark>password</mark>**: a secret the account holder and the system both know. Its logic is simple and its weaknesses are structural, not a matter of user carelessness:

- A secret shared is a secret stored. The system must keep something against which to check your attempt. Well-built systems do not store the password itself but a *<mark>hash</mark>* — a one-way mathematical fingerprint: easy to compute from the password, infeasible to reverse into it. When you log in, your attempt is fingerprinted and the fingerprints compared. A stolen list of fingerprints is still valuable to attackers — they can fingerprint guesses offline, at machine speed, and find the matches — which is why the *strength* of a password is really about how many guesses an attacker must burn, and why "long, unique, and generated" beats "clever."
- Humans reuse secrets. One site's stolen list becomes keys to try on every other site, a technique later chapters treat formally. The defence is not exhortation; it is uniqueness per account, which at human scale means a password manager — software that remembers what people demonstrably cannot.
- The proof proves knowledge, not presence. Anyone who knows the secret passes. Passwords can be guessed, stolen, phished, or bought — and the system cannot tell the difference between the owner typing and a stranger typing, because *there is no difference the system can see*.

### MFA: proof of more than one kind

**<mark>Multi-factor authentication</mark>** (MFA) answers the password's limits by demanding proofs of different *kinds*:

- **Something you know** — the password itself.
- **Something you have** — a phone that receives or generates a code, or a small hardware key.
- **Something you are** — a fingerprint or face, checked by your device.

The security logic is independence: stealing a password (a knowledge failure) should not also hand over your phone (a possession). Two passwords would not be two factors — they are the same kind of proof, vulnerable to the same theft. A one-time code from an authenticator app is a possession proof with a short life: the app and the server share a secret seed, and both compute the same six digits for the current half-minute window, so the code proves "I hold the device with the seed" and expires before it can be reused.

> [!WARNING]
> Honesty about limits, because this Library does not sell comfort: MFA greatly raises the cost of account takeover but does not end it. Codes can be phished in real time by a fake page that relays them instantly; sessions can be stolen *after* MFA has been satisfied, because the session ticket from chapter 01 is a bearer instrument that no longer asks how you proved yourself; and recovery procedures — "I lost my phone" — are themselves authentication systems, often weaker than the one they rescue. MFA is a strong wall with the doors you would expect; later chapters walk around it methodically, and you will understand each route because you understand what the wall actually is.

### Tokens: identity, carried

Chapter 01's session cookie was your first **<mark>token</mark>**: a portable artefact that stands for an authenticated identity, presented instead of the original proof. Tokens generalise far beyond cookies. Modern systems hand tokens to *programs* as well as browsers — an application acting on your behalf carries a token saying "the user authorised this app to read their calendar," scoped to that job and that lifetime, revocable without changing your password.

That word — **<mark>scoped</mark>** — is the token idea's real advance over passwords. A password is all-or-nothing and long-lived: full power, forever, until changed. A well-designed token is a *delegation*: limited powers, limited time, limited audience. When you grant a phone app access to your photos, the healthy version of that grant is a token that can read photos, cannot read email, expires, and can be withdrawn from a settings page. The security questions tokens raise are the questions of any delegation: *who issued it, for whom, for what, until when — and does the party accepting it check all four?* You will meet those four questions again, verbatim in spirit, in the token chapters of the identity branch.

### Authorization in practice: groups, roles, and accumulation

Authorization sounds abstract until you watch it administered. In practice, permissions are rarely granted person by person, object by object — no one can maintain that. Instead, systems use **groups** (on machines) and **roles** (in organisations): named bundles of permission — "finance," "support team," "database administrators" — and a person's powers are the sum of the bundles they belong to. Granting access becomes "add Ana to finance," and revoking it becomes removing her again.

This bundling is the only scheme that scales, and it has a characteristic disease: **<mark>accumulation</mark>**. People change jobs and gain new bundles; the old bundles are quietly left in place, because removing access breaks things visibly while leaving it breaks nothing anyone notices. Over years, accounts drift toward holding far more than their current job needs — a slow, silent violation of least privilege, committed by kindness and hurry rather than malice. The countermeasure is unglamorous: periodic *access reviews*, in which someone with authority reads the bundles and asks of each, "still needed?" The identity branch treats review discipline as a first-class topic, because in real investigations the difference between a contained incident and a catastrophe is very often an old, forgotten bundle on a compromised account.

### The life of an account: joiner, mover, leaver

Accounts are not static; they follow employment. Professionals manage them as a lifecycle with three events, each with its own discipline:

- **Joiner.** A person arrives. The account is created — ideally once, at the IdP, and propagated by federation — with exactly the bundles the starting job needs, MFA enrolled on day one, and a password set by the person, not emailed to them by IT (a password anyone else has ever known is a password already shared).
- **Mover.** The person changes role. New bundles are added *and old ones reviewed for removal* — the step whose omission causes accumulation. Movers are the lifecycle's weak point precisely because nothing appears broken when the step is skipped.
- **Leaver.** The person departs. The account is disabled — at the IdP first, so federation closes every door at once — and its tokens revoked, because chapter 01 taught that a session ticket can outlive the password that earned it. Speed matters here more than anywhere else in the lifecycle: the interval between "no longer authorised" and "no longer able" is pure risk, and mature organisations measure it in minutes.

Read that lifecycle once more and notice its shape: identity security is mostly *administration done promptly and completely*. The dramatic attacks get the chapters; the dull discipline is what decides whether they work.

```mermaid
flowchart LR
    A["Joiner: one account, MFA enrolled on day one"]
    B["Mover: new bundles added, old ones reviewed"]
    C["Leaver: account disabled, tokens revoked"]
    A --> B
    B --> C
```

### Passkeys: the newer proof

One recent development belongs in a foundations chapter because it changes the shape of authentication itself. A **<mark>passkey</mark>** replaces the shared secret with a pair of mathematical keys: a private key that never leaves your device, and a public key the site stores. To log in, the site issues a challenge; your device signs it with the private key — unlocked by your fingerprint, face, or device PIN — and the site checks the signature against the public key. There is no secret to type, hence nothing to phish into a look-alike page (the signature is bound to the real site's name, and a fake site gets a signature for the wrong name, which is worthless), nothing for the site to store that a thief can replay, and nothing to reuse across sites because each site gets its own pair.

Passkeys are MFA folded into a single gesture — possession of the device, proven by something you are or know locally. They do not abolish the older ideas: recovery ("I lost my device") remains an authentication problem of exactly the kind this chapter described, and session tickets still carry identity after the proof. The identity branch covers passkeys at working depth; the foundation to keep is the direction of travel — *from secrets people memorise toward proofs devices perform*.

### Recovery: the door behind the door

Every authentication system in this chapter has a shadow system: the one that answers "I can no longer pass the main door." Forgotten passwords, lost phones, expired authenticators — life guarantees these events, so every service operates a **<mark>recovery</mark>** path: an emailed link, a set of backup codes, a support call, questions about your past.

> [!WARNING]
> Recovery deserves its own paragraph in a foundations chapter because it obeys a brutal arithmetic: **the security of an account is the security of its *weakest* entry path, not its strongest.** A passkey at the front door and a recovery flow that accepts "your first pet's name" (a fact, not a secret, in the age of social media) is a building with a steel door and an open window beside it. Attackers know this and shop for the window deliberately; defenders therefore design recovery to be *at least* as strong as what it replaces — backup codes treated as passwords, support agents forbidden from bypassing proof by sympathy, recovery events logged and alerted like the security events they are.

When you evaluate any system's identity security from now on — including your own accounts, tonight — ask the chapter's question of the shadow system too: *how would I get in if I had lost everything, and could a stranger walk that same path with less?* The honest answer to that question is the true strength of the front door, whatever the front door is made of.

### SSO and federation: one door for a whole building

A person in an organisation uses dozens of systems. Giving each its own password multiplies every weakness above. **<mark>Single sign-on</mark>** (SSO) centralises the proof: you authenticate once, strongly, to a central **<mark>identity provider</mark>** (IdP) — a service whose whole job is identity — and other systems accept the IdP's word that you are proven, receiving a signed statement ("this person, authenticated at this time, by these methods") instead of your password.

> [!IMPORTANT]
> The arrangement is called **<mark>federation</mark>**: separate systems agreeing to trust a shared authority's statements. Its benefits are real — one strong door, one place to enforce MFA, one account to disable when someone leaves. Its risk is the mirror image: the IdP becomes the most valuable target in the building, because forging its statements means being *anyone*. Chapter 01's certificate authorities were federation for websites; the IdP is federation for people, and the identity branch of this Library treats its protection — and its known failure modes — with corresponding seriousness. For now, hold the shape: **SSO does not remove authentication; it concentrates it, deliberately, in one well-guarded place.**

### Sessions, revisited: where the two chapters meet

Chapter 01 ended with a ticket; this chapter can now say precisely what the ticket is in identity terms. A session is what happens *after* authentication succeeds: the proof (password, MFA, passkey) is exchanged once for a portable token, and authorization decisions for the rest of the visit are made against the identity the token names. The split has a profound consequence that beginners rarely see stated plainly:

> **Authentication is an event; authorization is a process; the session is the bridge attackers most like to steal, because it lets them skip the event entirely.**

A phisher must defeat the event — the password, the prompt, the MFA. A session thief needs only the artefact the event produced, copied from a browser's storage or a careless log line, and the system will treat the copy as the person for as long as the session lives. This is why session lifetimes, ticket flags (chapter 01's `HttpOnly`, `Secure`, `SameSite`), and revocation-on-leaving (this chapter's leaver discipline) are identity controls and not browser trivia — and why the identity branch gives session and cookie security a chapter of its own among the skills.

### Machine identity: programs need proof too

People are not the only ones authenticating. When the shop's application talks to its database, the database asks the same question — *who are you, and prove it* — and the application answers with its own credentials: a service account and a secret, or a certificate of its own. When your laptop fetches updates, it checks the update server's certificate before trusting the reply. **<mark>Machine identity</mark>** is the same discipline pointed at software: names for services, proofs they present, permissions scoped to their jobs.

The parallel is exact, and so are the failure modes. A service's secret written carelessly into a file readable by everyone is a password on a sticky note. A service account granted landlord powers "to save time" is accumulation, in machine form. A certificate nobody renews expires at the worst hour, just as a person's lapsed access does. Later branches treat machine credentials — API keys, service accounts, certificates — with the same seriousness as human ones, because attackers do: a stolen service secret is an identity, with everything that identity may do, and no human notices their password being used at 3 a.m. because no human is involved.

## Interlude: the three layers in your pocket

> **The big idea:** Your phone is a LAN member, a system, and a wallet of identities simultaneously — test every abstract claim against it.

Before composing the layers into an organisation, notice that you already carry a complete example. Your phone:

- **is a network citizen twice over** — on your home LAN by Wi-Fi, and on your carrier's enormous WAN by mobile data, switching neighbourhoods without asking you;
- **is a system** — an operating system running processes (apps and background services), fencing their memory, storing files under permissions so that one app cannot simply open another's drawer (on a phone, this fencing is the main event, and the permission prompts you approve are the filing-cabinet statements from Part Two, translated for thumbs);
- **is an identity device** — it holds your accounts, performs your MFA, stores your passkeys, and presents your session tickets, which is why losing it is an identity incident and not merely a property loss, and why its lock screen — the smallest authentication ceremony in your life — carries so much weight.

When an abstract claim in later chapters feels slippery, test it against the phone in your hand. It is a LAN member, a system, and a wallet of identities simultaneously, and so is every other machine in this book.

## The three layers, composed: one organisation

> **The big idea:** No single layer saves the company; partial failures and partial holds sum to safety, and attacks travel between the layers.

Now assemble it. Picture a modest company — forty people, one office, a website, customers. Walk its environment with this chapter's eyes:

- **Networks.** The office LAN is segmented: staff machines on one segment, guests on another that reaches only the internet, printers and cameras quarantined on a third. A firewall at the border enforces deny-by-default inbound. Staff working from home reach in through an encrypted tunnel (a VPN — a private corridor across the public internet, so the home worker's packets travel sealed until they arrive inside the border). The public website lives elsewhere, on rented machines, behind the front door of chapter 01.
- **Systems.** Each staff member has a laptop: an operating system, their own account, standard (not administrator) powers. Servers — physical or rented — run services under service accounts: the mail service, the file service, the database service, each fenced by permissions. Backups are made by a service whose account can read everything and write only to the backup store — least privilege engineered so that even a fully compromised ordinary service cannot rewrite history.
- **Identity.** One IdP holds the people. Joining the company creates one account; that account, via SSO, opens email, files, and the internal tools, each applying its own authorization ("in the finance group" is what opens the finance folder — the IdP proved *who*, the folder's permissions decide *what*). Leaving the company disables one account, and the doors close everywhere at once — the federation working as intended. The administrators hold separate, stronger accounts for administrative work, used only at need, because Part Two taught what it means when the landlord's keys are the ones in daily use.

```mermaid
flowchart TD
    A["One organisation: forty people, one office, a website"]
    B["Network layer: segments, borders, firewall rulebooks"]
    C["System layer: processes, permissions, service accounts"]
    D["Identity layer: one IdP, MFA, reviewed authorization"]
    A --> B
    A --> C
    A --> D
```

Nothing in this picture is exotic. It is the ordinary, decent arrangement — and it is enough to see where security work lives:

- **At the network layer:** drawing the borders, writing the firewall rulebooks, deciding segmentation, watching the traffic between segments. Work of maps and policy.
- **At the system layer:** keeping the sum of running processes legible, permissions tight, services' accounts narrow, elevation rare, updates applied. Work of housekeeping and inventory.
- **At the identity layer:** guarding the IdP, enforcing MFA, scoping tokens, reviewing who has what authorization, closing accounts promptly. Work of delegation and audit.

### A near-miss, narrated at the seams

Watch the composed picture earn its keep. One evening, a convincing email lands in the support team's inbox: a "ticket export" that is, in fact, a program. A support agent runs it. By Part Two's rule, the program acts with her account's powers on her laptop: it can read her files, use her sessions, speak with her voice to internal tools. That is the first layer's failure, and no honest design promises it will never happen.

Now the composition answers. The laptop sits on the staff segment: it cannot reach the database segment at all (network layer — rule 3 above was not written for this evening, but it holds on this evening). The program harvests her session ticket for the internal reporting tool — and the ticket, scoped and short-lived by the identity layer's discipline, expires before the night's automated exfiltration is arranged, and cannot open the finance tool she never had. Her account, reviewed last quarter, holds support bundles only; the accumulation that would have made her a skeleton key was pruned by an unglamorous access review. The laptop's logs, shipped off-machine as Part Two prescribed, show the security team a process tree that should not exist, and the incident closes as a contained embarrassment rather than a breach notification.

No single layer saved the company. Each layer failed or held *in part*, and the parts summed to safety. That arithmetic — partial failures, partial holds, acceptable totals — is what real defence looks like from inside, and it is why this Library will keep refusing to evaluate any control in isolation.

And at the seams — the places this Library returns to most: a network border that trusts a system too much ("inside the LAN" treated as an identity), a service account with a person's breadth of powers, a token that outlives the employment it was issued under. Attacks, in composed environments, very often travel *between* layers: a phished password (identity) lands on a laptop (system), whose flat network (network) lets it wander to the database. Defence is therefore also composed: each layer is asked to limit the damage the others' failures can cause. The professional name for designing that way — assume a layer will fail, and bound the blast — is **<mark>defence in depth</mark>**, and it is the design philosophy of every serious environment you will study from here on.

## Where security work happens, layer by layer

> **The big idea:** None of the standing questions needs an attacker present — security work is the continuous auditing of your own answers.

To make the composition concrete, here is the same environment read as a working map — the questions a security practitioner asks at each layer, in the order they are usually asked:

| Layer | The standing questions |
|-------|------------------------|
| Network | What segments exist? What may cross between them, and who wrote that policy? What faces the public internet at all? Where would we *see* strange traffic? |
| System | What is running, on every machine, and should it be? Which accounts exist, and how broad are their powers? What can each service's account touch? Is anything readable by everyone that should not be? |
| Identity | Who are all the people (and programs) with accounts? How do they prove themselves, and how strong is the proof? What is each one authorized for — and is that list reviewed, or merely accumulated? When someone leaves, what exactly happens, and how fast? |

> [!IMPORTANT]
> Notice that none of these questions requires an attacker to be present. Security work is mostly this: the continuous, unglamorous auditing of one's own answers. The dramatic parts of the profession — incident response, testing, adversary emulation, the subjects of most of this Library's skills — are what happen when the standing questions are asked *by events* instead of by the team.

It is worth saying, too, what this work is *not*, because the foundations chapters are the right place to retire the film version:

- It is not mostly breaking in. Authorised testing — the Library's craft — is a small, deliberate fraction of security work, performed to *find* the wrong answers to the standing questions before events do.
- It is not a product. Every control in this chapter is a decision maintained by people; tools enforce and observe, but the policy, the review, and the prompt leaver process are organisational habits, purchasable from no one.
- It is not finished. Each layer's answers decay — rulebooks accumulate, permissions drift, new services appear — at a rate set by how fast the organisation changes. The work is a practice, like accounts or hygiene, and the chapters ahead assume a reader who has made peace with that.

```mermaid
flowchart TD
    A["08:55 — Sari opens her laptop at home"]
    B["08:56 — The laptop joins her home Wi-Fi"]
    C["08:57 — She starts the company tunnel"]
    D["08:59 — She opens the finance folder"]
    E["09:02 — She opens the engineering folder out of curiosity"]
    F["09:04 — A phished colleague tries the same finance folder"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## One ordinary morning, read three ways

> **The big idea:** The three layers are not a theorist's diagram; they are the load-bearing structure of an ordinary Tuesday.

Abstractions settle when they are walked through a day. Follow a fictional employee — call her Sari, a finance clerk at the company above — through her first ten minutes, and watch each layer take its turn.

1. **08:55 — Sari opens her laptop at home.** The operating system asks for her login: an account on that machine, with standard powers (system layer, identity at its smallest scale). Her disk unlocks with her credentials — encryption at rest handing over to a working session.
2. **08:56 — The laptop joins her home Wi-Fi.** DHCP loans it an address; it is now a citizen of her home LAN (network layer), a network her employer neither owns nor trusts.
3. **08:57 — She starts the company tunnel.** The VPN client authenticates *her* to the company's border (identity layer) and builds the sealed corridor (network layer). Her laptop is now, for practical purposes, a machine on the office's staff segment — a segment it reached without her leaving home, which is why the border asks who she is before extending it.
4. **08:59 — She opens the finance folder.** The file service receives her IdP's statement — *Sari, authenticated this morning, with MFA* (identity). The folder's permissions check her group memberships: finance is among them (system layer enforcing authorization). The folder opens.
5. **09:02 — She opens the engineering folder out of curiosity.** Same identity, same tunnel, same laptop — and a refusal. Nothing about the network or her login failed; *authorization* simply does not include engineering. The 403 principle from chapter 01, wearing office clothes.
6. **09:04 — A colleague in support, whose account was phished last night, tries the same finance folder from another country.** Authentication itself stumbles here: the IdP demands the MFA proof the phisher does not have (identity holding). Suppose, in a worse version of the story, the phisher had it. The folder would open — and then segmentation would matter: the phished account's ordinary powers reach the folder but not the database behind the reporting tool, not the backup store, not the servers' administration doors. Each layer the attacker crosses must be crossed *separately*, with separate proofs, against separate policies. That is defence in depth, experienced from the wrong side.

Nothing in this morning was exotic, and that is the point: the three layers are not a theorist's diagram. They are the load-bearing structure of an ordinary Tuesday, and security work is the craft of keeping each layer honest about its one job.

## Misconceptions this chapter retires

> **The big idea:** NAT is not a firewall, an address is not an identity, and admin rights are the permission system itself.

- **"NAT is my firewall."** NAT shares an address; its inward silence is a side-effect. It does not inspect, does not policy, and does nothing about connections your own devices start.
- **"We're secure — we have a firewall."** A firewall enforces a rulebook. The sentence says nothing about the rulebook, the segments behind it, the systems' permissions, or the identity layer at all.
- **"Admin rights are just convenient."** Administrator powers are the permission system itself. Working daily as the landlord means every program you run — including the one you were tricked into running — is the landlord too.

```diff
- "Admin rights are just convenient."
+ Administrator powers are the permission system itself — every program you run is the landlord too
```

- **"The login page is our security problem."** Authentication is one of identity's two jobs. Flawless logins paired with accumulated, unreviewed authorization are the commoner catastrophe.
- **"MFA means we're safe."** MFA strengthens one proof at one moment. Sessions, recovery flows, and tokens live after that moment and have their own rules.
- **"Inside the network means trusted."** An address is a location, not an identity. Mature environments ask for proof at the application and identity layers regardless of which segment a request arrives from — an approach the industry calls *zero trust*, which is less a product than this sentence taken seriously.

```diff
- "Inside the network means trusted."
+ An address is a location, not an identity — mature environments ask for proof regardless of segment
```

- **"Encryption protects our data."** Which data, in which state? Transit, rest, and use are three different problems with three different answers, and only two of them are encryption-shaped.
- **"Deleting the account is an IT errand."** The leaver step is a security control with a clock on it. Every hour a departed person's proofs still work is an hour of pure, unnecessary risk.
- **"The cloud provider handles security now."** The provider handles *its* layers — buildings, hypervisors, fabric. Your accounts, your permissions, your rulebooks, and your identity discipline moved house; they did not retire.
- **"We passed the audit, so we're secure."** An audit samples answers to the standing questions at a moment in time. Accumulation, drift, and new flaws resume the next morning. Security is the continuous asking, not the certificate on the wall.
- **"Our people would never fall for that."** The near-miss in this chapter began with a person falling for exactly that. Designs that require human perfection are not designs; they are hopes with a budget.

```diff
- "NAT is my firewall."
+ NAT shares an address; its inward silence is a side-effect
```

## The chapter in one page

> **The big idea:** Trust, used precisely, means dependence — every system depends on something, and the work is keeping those dependences explicit, verified, and small.

- A **network** is machines exchanging packets. **LANs** are local neighbourhoods using private addresses; **WANs** join neighbourhoods; **routers** forward packets by local decisions from tables built on believed announcements.
- **DHCP** hands newcomers their address and directions — and is believed. **NAT** lets a whole household share one public address; its protective effect is a side-effect, not a design. **Firewalls** enforce written policy at borders; the policy, and its default, are the real security decision. **Segmentation** applies least privilege inside the building.
- An **operating system** manages hardware and invents files, processes, and users. A **process** is a living program with fenced **memory**; **files** carry permission statements — owner, group, everyone; read, write, execute — checked on every touch.
- **Accounts** are how systems represent people; programs you run act with your account's powers. The **administrator/root** account outranks the permission system and is therefore lent rarely and briefly. **Services** are background processes running under their own, ideally narrow, accounts.
- **Authentication** proves who you are; **authorization** decides what you may do. Confusing them misdiagnoses every identity failure.
- **Passwords** are shared secrets with structural limits; systems store fingerprints (hashes) of them, and reuse across sites is the everyday catastrophe. **MFA** adds independent kinds of proof. **Tokens** are portable, ideally scoped and short-lived, delegations of identity. **SSO/federation** concentrates proof in an **identity provider** whose statements other systems trust — one strong door, and therefore the building's most valuable target.
- Real environments compose all three layers, and both attacks and defences travel between them. **Defence in depth** is the discipline of bounding each layer's failure with the others.
- **Trust**, used precisely, means *dependence*: every system depends on something, and security work is making those dependences explicit, verified, and small.
- And **recovery** is an account's weakest door by design of arithmetic: an account is only as strong as the easiest legitimate way back into it.
- Finally: protocols are public agreements, and no system's safety may rest on their secrecy — only on its keys. That principle, from 1883, still holds the whole field up.

## The same incident, read three ways

> **The big idea:** Read any incident three ways — network, system, identity — and the questions it cannot answer are usually the findings.

To prove the layers are a working tool and not a poster, take one realistic headline — *"Attacker accessed customer records at a mid-sized retailer"* — and interrogate it with this chapter:

- **The network reading.** How did the attacker's traffic reach anything that mattered? Which segments existed, and what was allowed to cross? Was the database reachable from segments it had no business hearing from? Did any checkpoint *see* the exfiltration-sized flow leaving?
- **The system reading.** Which account was the attacker *being*, on which machine? What was that account permitted to read? Was the compromised service's account narrow or broad? Were the logs intact, off-machine, and read in time to matter?
- **The identity reading.** Whose proof was presented — a person's, phished or guessed; a service's, leaked from a file; a token's, stolen after a legitimate login? Was MFA in force at that door? Had the account accumulated permissions beyond its job?

Every real incident report, read carefully, answers these questions in some order — and the ones it cannot answer are usually the findings. When the Library's later chapters reconstruct incidents step by step, this three-way reading is the scaffold they are built on.

## Questions to sit with

> **The big idea:** Foundations are for carrying: which machine is believing what, and which layer is this — network, system, or identity?

- Your home router wears five coats (switch, access point, router, DHCP, firewall). For each coat: what is its one job, and what would you notice if it silently stopped doing it?
- A colleague says their laptop "has nothing on it — everything is in the cloud." Using the three-states grid, where is their data in each state, and which protections apply in each?
- Why is "the program you ran acted as you" a deeper problem than "the program had a bug"? Which layer's design makes the first sentence true?
- An organisation disables a leaver's account a week after departure, "because IT is busy." Price that week honestly: what, exactly, remained possible during it?
- A service account and a human account both have their secrets stolen. List the ways the two incidents differ — in detection, in damage, in remedy.
- If protocols must be assumed public, what remains legitimately secret in a well-designed system? Make the list as short as you honestly can.
- Take the company in this chapter and remove exactly one control — segmentation, MFA, off-machine logs, or access reviews. Narrate, layer by layer, how the near-miss story ends differently. Repeat for each control. Which removal frightens you most, and is that the one your own workplace has made?
- Your phone is lost on a train, unlocked for the thirty seconds before its screen sleeps. Walk the three layers: what can the finder reach, what stops them at each layer, and which of your settings decided the answers *before* the train?
- A service you use announces "military-grade encryption" in its advertising. Using this chapter's vocabulary, write the three follow-up questions that would turn that slogan into information.

## What this unlocks

> **The big idea:** Every branch re-opens one hop, one layer, or one ceremony from the two trunk chapters — you now have the map, the vocabulary, and the two master questions.

This chapter is the second half of the Library's foundation, and it unlocks the branches that chapter 01 could not:

- The **network branch** and [`Arsenal/network/`](../Arsenal/network/) assume you can picture LANs, borders, and segments, and that you know NAT is not a firewall.
- The **system-facing chapters** — and later, the Windows and Active Directory material in [`Arsenal/active-directory/`](../Arsenal/active-directory/) — assume processes, permissions, and the meaning of an administrator account.
- The **identity branch** and [`Arsenal/auth/`](../Arsenal/auth/) begin exactly where Part Three ends: with tokens, federation, and the AuthN/AuthZ line, examined at working depth.
- Above all, the composed picture — one organisation, three layers, trust at the seams — is the mental stage on which the Library's larger scenarios are set. When a later chapter says "the attacker moved from the workstation to the server," you will see the segments crossed, the account abused, and the permissions that allowed it.

You are also, as of this chapter, equipped with the Library's two master questions, one from each trunk chapter:

1. *Which machine is believing what, on whose say-so?* (chapter 01)
2. *Which layer is this — network, system, or identity — and what is that layer's one job?* (this chapter)

Carry those two questions into every branch. They will not answer the branches' questions for you — but they will reliably tell you where the answer must live, which is most of what foundations are for.

## Going deeper

> **The big idea:** The core is complete for everything the Library builds on it; this section adds the next layers of precision, and confesses the simplifications.

The core above is complete for everything the Library builds on it. The following are the standard next layers of precision, flagged honestly where the core simplified.

**A note on models: the OSI layers.** Readers who continue into networking literature will meet a famous seven-layer diagram (the OSI model) that divides communication into layers from physical wires to applications. This chapter deliberately did *not* use it, and the choice deserves a sentence: the OSI model is a taxonomy of *protocols*, excellent for placing a technology, while this chapter's three questions — reachability, machinery, identity — are a taxonomy of *security concerns*, which is the Library's business. Practitioners use both, for different conversations. When a later chapter says "layer 7" it means the application layer of the protocol taxonomy; when it says "the identity layer" it means this chapter's third question. The vocabularies coexist; do not let anyone sell you one as a replacement for the other.

**Addressing, more precisely.** The core spoke of private ranges as "beginning `192.168.`" — the full reserved set is larger (`10.` at the start, `172.16.`–`172.31.`, and `192.168.`), defined in RFC 1918. IPv4 addresses are 32-bit numbers, conventionally written as four decimal octets; IPv6 addresses are 128-bit, written in hexadecimal groups — the longer space exists because the world ran short of the smaller one, and the two protocols coexist on most networks today, which itself has security consequences: a border policy written only for IPv4 may leave an IPv6 door unguarded, on networks where both run.

**Routing, more precisely.** The "announcements that are believed" between networks are made by BGP (Border Gateway Protocol), the internet's routing system of record between organisations. BGP's trust model is famously cooperative, and its failures — misconfigurations and deliberate hijacks — are documented public incidents. Within an organisation, routing is usually simpler and static, but the principle survives: reachability is a claim before it is a fact.

**A simplification, confessed.** The core described firewalls as examining "each packet or connection." Real modern firewalls vary: simple ones judge packets individually; *stateful* ones track connections and judge packets in context ("this packet belongs to a conversation an insider started" is a different verdict from the same packet arriving uninvited); and application-aware devices attempt judgements about meaning, edging into the application's territory. The core's claim stands where it matters: the rulebook and its default are the decision; the machinery is enforcement.

**Permissions, more precisely.** The owner/group/everyone scheme is the classic Unix model. Windows uses access control lists — per-object lists of named accounts and groups with fine-grained rights — which are more expressive and correspondingly easier to misread. Real organisations also layer *role-based* authorization on top: permissions granted to roles ("finance clerk") and people assigned to roles, so that a person's powers can be reviewed as a short list of roles rather than a long list of objects. The AuthN/AuthZ separation is what makes that layering possible.

**Hashing, more precisely.** A password hash is not encryption: encryption is reversible with a key, hashing is designed to be one-way. Systems that "encrypt passwords" reversibly have made a serious error, because whoever obtains the key obtains every password. Modern practice adds a per-password random value (a *salt*) before hashing, so identical passwords produce different fingerprints and precomputed guess-tables become useless, and uses deliberately slow hash functions so that each offline guess costs the attacker real time. The identity branch develops all of this at working depth.

**Time: the invisible dependency.** A simplification the core made silently: it assumed all machines agree about what time it is. They do not, unless they work at it — machines synchronise their clocks against time services (the protocol is NTP), and a surprising amount of security leans on the agreement. Certificates are valid *between dates*. One-time MFA codes are computed *for a time window*. Log lines from five machines can only be woven into one story if their timestamps share a clock. Tokens expire *at a stated hour*. A machine whose clock is wrong, or whose time service is interfered with, will make confidently wrong decisions in all four places — a fine example of this chapter's deepest habit: whenever a system works, ask what it is silently assuming.

**Rented machines, shared responsibility.** When an organisation's "servers" are virtual machines in a cloud provider's buildings, the three layers divide between two owners. The provider secures the physical machines, the hypervisor, and the fabric connecting them; the customer still owns everything from the guest operating system upward — its accounts, its permissions, its firewall rulebooks, its identity discipline. The industry calls this the *shared responsibility model*, and its practical meaning is sharp: most cloud incidents are not the provider's fence failing but the customer's rulebook, written carelessly in a rented building. The layers did not move. Only the landlord changed.

**Glossary of this chapter.**

- **Administrator / root** — the account that outranks a system's permission rules.
- **Authentication (AuthN)** — proving an identity. **Authorization (AuthZ)** — deciding what that identity may do.
- **Defence in depth** — designing so that one layer's failure is bounded by the others.
- **DHCP** — the service that loans addresses and directions to devices joining a network.
- **Federation** — separate systems agreeing to trust a shared identity authority's statements.
- **Firewall** — a checkpoint enforcing a written policy on traffic at a border.
- **Hash** — a one-way fingerprint of data; used to store password proofs without storing passwords.
- **Identity provider (IdP)** — the service whose job is proving people, for many systems at once.
- **LAN / WAN** — a local network; a network of networks.
- **Least privilege** — granting exactly the reach a job requires, and nothing else; the Library's recurring principle.
- **MFA** — authentication using independent kinds of proof (know / have / are).
- **NAT** — address translation letting many private devices share one public address.
- **Operating system** — the software layer managing hardware and inventing files, processes, and users.
- **Permissions** — the per-object statement of who may read, write, or execute.
- **Process** — a program alive: running, with memory and an owner.
- **Router** — a machine forwarding packets between networks by local direction tables.
- **Segmentation** — dividing a network into zones with checkpoints between them.
- **Service / daemon** — a background process doing a standing job, under its own account.
- **SSO (single sign-on)** — authenticating once to an IdP and being accepted elsewhere on its word.
- **Token** — a portable artefact standing for an authenticated identity or a scoped delegation of one.
- **Subnet** — a range of addresses treated as local to one another; the unit segmentation is built from.
- **Gateway** — the address of the way out of a local network; the router foreign packets are handed to.
- **Kernel** — the core of the operating system, which takes command of processor and memory at boot.
- **Hypervisor** — the layer that simulates whole machines, fencing virtual tenants from one another.
- **Container** — a fenced neighbourhood within one operating system, sharing its kernel.
- **VPN (virtual private network)** — a sealed corridor across a public network, making a remote machine a citizen of a distant LAN.
- **Salt** — a per-password random value added before hashing, so identical passwords fingerprint differently.
- **Secure Boot** — the boot relay's verification chain: each stage checks the next stage's signature before running it.
- **Zero trust** — the discipline of verifying at the moment of use regardless of network location; an address is not an identity.
- **Access review** — the periodic, deliberate reading of who holds what authorization, and whether they still should.

## Sources & further reading

- RFC 1918, *Address Allocation for Private Internets* — the reserved private address ranges: https://www.rfc-editor.org/rfc/rfc1918
- RFC 2131, *Dynamic Host Configuration Protocol* — how devices receive addresses and directions: https://www.rfc-editor.org/rfc/rfc2131
- RFC 3022, *Traditional IP Network Address Translator* — the NAT specification: https://www.rfc-editor.org/rfc/rfc3022
- RFC 4271, *A Border Gateway Protocol 4 (BGP-4)* — the routing protocol between organisations: https://www.rfc-editor.org/rfc/rfc4271
- NIST SP 800-63B, *Digital Identity Guidelines: Authentication and Lifecycle Management* — the authoritative public guidance on passwords, MFA, and authenticators: https://pages.nist.gov/800-63-3/sp800-63b.html
- Microsoft Learn, *Access Control overview* and *How permissions work* — Windows permissions and accounts from the vendor: https://learn.microsoft.com/en-us/windows/security/identity-protection/access-control/access-control
- The Linux man pages for `ps`, `ls`, `id`, and `sudo` (readable on any Linux system, e.g. `man ps`) — primary documentation for the commands used in this chapter.
- Cloudflare Learning Center, *What is a firewall?* and *What is network segmentation?* — vendor explainers matching Part One's treatment: https://www.cloudflare.com/learning/
- OpenID Foundation, *OpenID Connect* documentation — the widely used federation/SSO protocol built on OAuth 2.0, for readers continuing into the identity branch: https://openid.net/connect/

- NIST SP 800-207, *Zero Trust Architecture* — the formal treatment of the "an address is not an identity" position used in this chapter: https://csrc.nist.gov/pubs/sp/800/207/final
- FIDO Alliance, *Passkeys* — the industry consortium's own explanation of passkey mechanics and deployment: https://fidoalliance.org/passkeys/
- RFC 8499, *DNS Terminology* — not DNS itself, but the model for this chapter's belief that a field's words, defined precisely, are half its substance: https://www.rfc-editor.org/rfc/rfc8499

A note on sources, as in chapter 01: RFCs and NIST publications are the load-bearing references here; vendor documentation (Microsoft's, for Windows internals) is authoritative for its own platform; and explainer sites are best used for orientation, not arbitration.

With the trunk complete — chapter 01's journey and this chapter's terrain — the Library's branches begin. Each branch re-opens one hop, one layer, or one ceremony from these two chapters and stays there for a whole education. You now have what they all assume: the map, the vocabulary, and the two master questions.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
