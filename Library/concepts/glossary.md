# Glossary

*You are here: Library ▸ Concepts — up to the [Concepts index](README.md) · [Library front door](../README.md)*

**Level:** <kbd>Start here</kbd> — the tree's dictionary; written for every reader, from first day to expert.

Every field has words that carry more meaning than they first appear to. This glossary is the Library's shared dictionary: each term is defined in plain words first, then pinned down precisely, and most entries name the misunderstanding that catches beginners most often. You do not read it front to back — you land here from a chapter that used a word you want to be sure about, read the entry, and go back with the word working for you.

> [!NOTE]
> **At a glance:** this glossary is the Library's shared dictionary — each term is defined in plain words first, then pinned down precisely, and most entries name the misunderstanding that catches beginners most often. You land here from a chapter, read one entry, and go back with the word working for you.

**Before you start:** nothing. This chapter assumes no knowledge at all; if an entry uses another glossary term, that term has its own entry and is named in italics the first time it appears.

```mermaid
flowchart LR
    A["Library"] --> B["Concepts"]
    B --> C["Glossary"]
```

## How to use this glossary

Terms are grouped by the kind of work they belong to, in the order a newcomer usually meets them: how computers and the web work, how identity and access work, then attacking, defending, taking programs apart, and finally the language of risk and rules. Within a group, entries run from the everyday toward the specialised. An entry marked *the field uses this word two ways* is not being evasive — some terms genuinely carry two meanings in professional use, and knowing both is the correct knowledge.

> [!TIP]
> Cross-references in italics point to other entries in this glossary. The *Where it matters* line at the end of many entries points to the part of the Library or the Skills where the term does real work.

The map below shows the six groups in the order a newcomer usually meets them:

```mermaid
flowchart TD
    S["Start from a term in a chapter"] --> G1["Computing and web basics"]
    G1 --> G2["Identity and access"]
    G2 --> G3["Offensive work"]
    G3 --> G4["Defensive work"]
    G4 --> G5["Reverse engineering and malware"]
    G5 --> G6["Governance, risk, and rules"]
    G6 --> B["Back to the chapter"]
```

## Computing and web basics

| Term | In one line |
| --- | --- |
| Program and process | A program is the instructions, sitting in a file, not doing anything. |
| Thread | A single line of execution inside a process. |
| Operating system and kernel | The operating system (Windows, Linux, macOS, Android) is the software that runs the computer itself. |
| CPU and register | The CPU is the processor: the part of the computer that carries out instructions, one small step at a time… |
| Memory (RAM) | The computer's working space: fast, temporary storage that holds running programs and the data they are using… |
| Stack | A region of memory a program uses as a neat pile of temporary notes, organised last-in-first-out. |
| Heap | A region of memory a program requests in flexible chunks while it runs. |
| Source code | The human-written form of a program. |
| Machine code | The form of a program the CPU actually executes. |
| Compiler | A program that translates source code into machine code, in advance, all at once. |
| Interpreter and bytecode | An interpreter translates source code as it runs, piece by piece, instead of all in advance. |
| File format | The agreed layout of a kind of file: which bytes mean what, in which order. |
| API (application programming interface) | A defined way for one program to ask another program for things. |
| Client and server | Two roles in a conversation over a network. |
| Protocol | The agreed rules of a conversation between computers. |
| IP address and port | An IP address is a computer's address on a network — the building's street address. |
| DNS (Domain Name System) | The internet's directory: it translates names people remember (example.org) into the IP addresses computers need. |
| HTTP | The protocol of the web: a client sends a request ("give me this page", "submit this form") and the server… |
| TLS and HTTPS | TLS is the protocol that wraps a connection in protection. |
| Cookie | A small piece of text a website asks your browser to store and hand back on later visits. |
| Session | One continuous, recognised visit: the period during which a server treats a series of separate requests as… |
| Encoding | A reversible reshaping of data so it can travel or be stored safely. |
| Encryption | Reshaping data with a secret key so that only holders of a key can restore it. |
| Hash function | A mathematical blender: feed in data of any size and it produces a fixed-size fingerprint (the hash or digest)… |
| URL | The full address of a thing on the web, in parts. |

### <mark>Program</mark> and <mark>process</mark>

A <mark>program</mark> is the instructions, sitting in a file, not doing anything. A *process* is that program while it runs: the operating system has loaded it into memory, given it resources, and is carrying out its instructions. The same program can be running as several processes at once, just as the same recipe can be cooking in several kitchens. Beginners often use the words interchangeably; the difference matters the moment you ask what a running thing is doing, because only processes act.

*Where it matters:* everywhere — dynamic analysis, incident response, and system administration all talk about processes, never about programs, when something is happening.

### <mark>Thread</mark>

A single line of execution inside a process. A process with several threads is doing several things at the same time, sharing the same memory — like several cooks in one kitchen sharing the same counters. Threads explain why a program can download a file and stay responsive, and also why some bugs appear only sometimes: two threads reaching for the same data in an unlucky order. When a report says a program is "multi-threaded", it means timing and order are part of its behaviour.

### <mark>Operating system and kernel</mark>

The *operating system* (Windows, Linux, macOS, Android) is the software that runs the computer itself: it starts programs, hands out memory, and controls access to files, network, and hardware. The *kernel* is its core — the part that actually talks to the hardware and decides which process may do what. Programs almost never touch hardware directly; they ask the kernel, and the kernel can refuse. That refusal power is the foundation most security is built on.

### <mark>CPU and register</mark>

The *CPU* is the processor: the part of the computer that carries out instructions, one small step at a time, billions of times per second. A *register* is a tiny, extremely fast storage slot inside the CPU itself, holding the numbers the CPU is working on right now — the current calculation, the address of the next instruction, the location of data in memory. Registers are measured in single values, not files; when reverse engineers talk about registers, they are talking about the program's thoughts at one exact instant.

*Where it matters:* [Reading a Binary](../reverse-engineering/first-steps/reading-a-binary.md) — registers are where disassembly becomes readable.

### <mark>Memory (RAM)</mark>

The computer's working space: fast, temporary storage that holds running programs and the data they are using, and that empties when power goes. Think of it as the desk, while the disk is the filing cabinet — small, fast, and cleared nightly. Almost everything interesting in security happens in memory at some point: programs exist there while they run, secrets pass through there, and an analyst who can look at memory sees the program as it truly is, not as the file pretends to be.

### <mark>Stack</mark>

A region of memory a program uses as a neat pile of temporary notes, organised last-in-first-out: the most recently added item is the first one taken off. Each time a program calls a *function* (a named sub-task), it pushes a note saying where to return to and what the function's local values are; when the function finishes, the note comes off the pile. The common misunderstanding is that the stack is just "memory" in general — it is a specific, orderly structure, and that orderliness is exactly why corrupting it has historically been such a reliable way to hijack programs.

*Where it matters:* the foundations of exploitation and of reverse engineering; a function call you cannot picture on the stack is a function call you do not yet understand.

### <mark>Heap</mark>

A region of memory a program requests in flexible chunks while it runs — for data whose size is not known in advance, like a photo being edited or a message being received. Unlike the stack's tidy pile, the heap is a warehouse: chunks are handed out, used, and freed in any order, and the program itself must keep track of them. Forgotten or double-freed chunks are a classic source of crashes and exploitable bugs. Stack for the tidy and temporary, heap for the bulky and long-lived is the working picture.

### <mark>Source code</mark>

The human-written form of a program: text in a language such as C, Python, or Rust that a person can read, edit, and reason about. Source code is the recipe written in a language cooks understand. Most programs you receive are *not* source code — they are the cooked dish, translated into machine code, and recovering anything like the recipe from the dish is the entire subject of reverse engineering. When source is available and trusted, reading it beats every other technique; much of security work exists because it usually is not.

### <mark>Machine code</mark>

The form of a program the CPU actually executes: a long sequence of numbers, each number (or small group) meaning one elementary instruction — add these, compare those, jump there if equal. Machine code is what lives inside an executable file. It is precise and complete — the program *is* this, nothing is hidden by translation — but it is written for a processor, not a person, so reading it raw is slow. Every reverse-engineering tool exists to translate machine code back into shapes humans can think in.

### <mark>Compiler</mark>

A program that translates source code into machine code, in advance, all at once. Compiling is translation of the whole book before publication: the result (a *binary*) runs fast and no longer needs the source, but the translation is one-way in practice — variable names, comments, and structure that made the source readable are mostly discarded. A compiler also quietly rewrites as it translates, rearranging instructions for speed, which is why machine code rarely mirrors the source line by line even when both describe the same program.

### <mark>Interpreter and bytecode</mark>

An *interpreter* translates source code as it runs, piece by piece, instead of all in advance — translation at the podium, sentence by sentence. *Bytecode* is the halfway form many languages use: source is compiled into compact instructions for an imaginary, standardised machine (a "virtual machine"), and a real program then interprets that bytecode on whatever computer it finds itself. Java, Python, and .NET work this way. For analysts, bytecode is good news: it keeps far more of the original structure and names than native machine code does, so it is much easier to turn back into readable form.

### <mark>File format</mark>

The agreed layout of a kind of file: which bytes mean what, in which order. A JPEG's first bytes say "I am a JPEG"; a program file's first bytes say which system it is for and where its parts live. Formats are conventions, not laws — a file can claim one format and contain another, which is why analysts trust the bytes inside a file, never its name or extension. The common misunderstanding is that the extension (`.exe`, `.jpg`) *is* the format; the extension is only a label anyone can change.

*Where it matters:* [Reading a Binary](../reverse-engineering/first-steps/reading-a-binary.md) opens with formats, because a binary's format decides every tool and assumption that follows.

### <mark>API (application programming interface)</mark>

A defined way for one program to ask another program for things: a menu of requests with agreed shapes, rather than a free-form conversation. A weather app does not reach inside the weather service's database; it sends the API a request like "forecast for this city" and receives a structured answer. APIs matter in security twice over: they are surfaces where strangers' requests arrive (and must be checked), and they are how tools — including an analyst's tools — drive other software in a controlled, recordable way.

### <mark>Client and server</mark>

Two roles in a conversation over a network. The *client* starts conversations and asks; the *server* waits, listens, and answers. Your browser is a client; the website lives on a server. The words describe roles, not sizes — a phone can be a server and a data-centre machine a client. The security-relevant point: the server can never fully trust the client, because the client is in someone else's hands and can be modified to lie. Every "the app checks it, so it is safe" design fails on exactly this point.

### <mark>Protocol</mark>

The agreed rules of a conversation between computers: what may be said, in what order, in what shape, and what each message means. HTTP (web), DNS (address lookup), and TLS (protected connection) are protocols. A protocol is like the etiquette of a formal dinner — who speaks first, how requests are phrased, how errors are announced. Security work constantly asks two protocol questions: what does the rulebook allow that its authors did not intend, and what happens when one side does not follow the rules?

### <mark>IP address and port</mark>

An *IP address* is a computer's address on a network — the building's street address. A *port* is a numbered door on that building: one computer runs many services, and the port number says which service a connection is for (the web usually knocks on 443, email submission on 587, and so on). An address gets your message to the right machine; the port gets it to the right program on that machine. Neither is secret: addresses and open ports are visible to anyone who looks, which is why "nobody knows our address" is not a security measure.

### <mark>DNS (Domain Name System)</mark>

The internet's directory: it translates names people remember (example.org) into the IP addresses computers need. When you type a name, a quiet lookup happens first — your machine asks DNS, DNS answers with an address, and only then does the real conversation start. DNS matters to security because it is a control point: whoever answers your lookups can misdirect you, and defenders watch DNS traffic because a compromised machine must usually look up its master's address before it can call home.

### <mark>HTTP</mark>

The protocol of the web: a client sends a *request* ("give me this page", "submit this form") and the server sends a *response* (the page, or an error with a status code such as 404 for "not found"). Each request stands alone — HTTP itself remembers nothing between requests, which is why *cookies* and *sessions* were invented to bolt memory onto it. Reading HTTP clearly — method, address, headers, body — is the single most useful literacy in web security; almost every web attack is an HTTP request shaped in a way the site's author did not expect.

### <mark>TLS and HTTPS</mark>

*TLS* is the protocol that wraps a connection in protection: the two sides agree on secret keys, everything travelling between them is encrypted (unreadable to eavesdroppers) and integrity-checked (alterations are detected), and the server proves its identity with a *certificate* issued by a trusted authority. *HTTPS* is simply HTTP travelling inside TLS. The padlock in a browser means the *connection* is protected — a very common misunderstanding is that it means the *site* is honest. A fraudulent site can have a perfectly valid padlock; TLS protects the road, not the destination's character.

### <mark>Cookie</mark>

A small piece of text a website asks your browser to store and hand back on later visits — a cloakroom ticket the site issues so it can recognise your browser next time. Cookies are how stateless HTTP remembers you: after you log in, the site typically sets a cookie holding a random session identifier, and your browser presents it with every request, so the site knows this request belongs to your logged-in session. Whoever steals that cookie can present it and be treated as you, which is why cookies are guarded, given expiry times, and marked with protective flags.

### <mark>Session</mark>

One continuous, recognised visit: the period during which a server treats a series of separate requests as coming from the same user doing one ongoing thing. A session usually begins at login and ends at logout or timeout. The session is an idea; the cookie (or token) is the ticket that proves membership of it. Sessions are a favourite target because hijacking the ticket is easier than stealing the password — the attacker skips the front door's lock by arriving with a valid ticket to a session already open.

### <mark>Encoding</mark>

A reversible reshaping of data so it can travel or be stored safely: the same information, written in a different alphabet. Base64, which writes arbitrary bytes using only letters, digits, `+`, `/`, and `=`, is the encoding you will meet most. Encoding is *not* encryption: there is no key and no secrecy — anyone can decode Base64 instantly, as intended. Confusing the two is a genuine professional embarrassment: data that is merely encoded is exactly as exposed as the original, just less readable at a glance.

### <mark>Encryption</mark>

Reshaping data with a secret key so that only holders of a key can restore it. Unlike encoding, encryption is about secrecy: without the key, the output should look like random noise and resist practical attempts to reverse it. *Symmetric* encryption uses one key to both lock and unlock; *asymmetric* encryption uses a matched pair — a public key anyone may know and a private key kept secret — which is what makes TLS and digital signatures possible. Encryption protects data; it does not by itself prove who sent it, which is why real systems combine it with signatures and certificates.

### <mark>Hash function</mark>

A mathematical blender: feed in data of any size and it produces a fixed-size fingerprint (the *hash* or *digest*), with three crucial properties — the same input always gives the same fingerprint; a tiny change to the input changes the fingerprint completely; and the fingerprint cannot be worked backwards to recover the input. Hashes are used to prove a file is unchanged (compare fingerprints), and — in strengthened forms — to store passwords without storing them. A hash is not encryption: there is no key and nothing to decrypt, only fingerprints to compare.

*Where it matters:* [Reading a Binary](../reverse-engineering/first-steps/reading-a-binary.md) begins by hashing the file under study, so that every later claim is tied to exactly that file.

### <mark>URL</mark>

The full address of a thing on the web, in parts: the scheme (`https`), the host name, optionally a port, the path, and often a *query string* — the `?key=value&key2=value2` tail carrying parameters. Reading a URL part by part is a basic security skill, because attacks frequently hide in the parts users never look at: a host name that is not the site it resembles, or a parameter quietly changed from one user's identifier to another's. The address bar shows a summary; the URL itself is the whole sentence.

## Identity and access

| Term | In one line |
| --- | --- |
| Authentication | Proving who you are. |
| Authorisation | Deciding what an already-identified user is allowed to do. |
| Credential | Anything presented to prove identity: a password, a private key, a token, a smart card. |
| Password hash and salt | Your password stored as a fingerprint from a deliberately slow hash, never as itself. |
| Multi-factor authentication (MFA) | Requiring two or more independent proofs of identity, drawn from different categories. |
| One-time code | A short numeric code, valid briefly and usable once, delivered by text message, email, or generated by an… |
| Token | A portable proof — usually a long random string or a signed data structure — that stands in for identity or… |
| API key | A token with a narrower job: it identifies (and usually authorises) one program calling another program's API. |
| JSON Web Token (JWT) | A token format: a small bundle of statements ("this is user 4821, an editor, until 18:00") encoded readably… |
| OAuth 2.0 | The standard framework that lets you grant one service limited access to another without handing over your password. |
| OpenID Connect (OIDC) | A thin identity layer built on top of OAuth 2.0 that answers the question OAuth leaves open. |
| Single sign-on (SSO) | Log in once, with one central identity, and be recognised by many services without logging in again at each. |
| Identity provider (IdP) | The service that holds identities and performs authentication on behalf of other services. |
| Directory service | A organisation's central register of who exists and what they belong to. |
| Role and RBAC | A role is a named bundle of permissions matching a job: "cashier", "editor", "auditor". |
| Least privilege | The principle that every user, program, and process should hold exactly the permissions its task requires, and… |
| Privilege escalation | Moving from the access you have to access you were not given. |
| Passkey and WebAuthn | A passkey is a modern login credential built on public-key cryptography. |

### <mark>Authentication</mark>

Proving who you are. A system authenticates you by checking something you present — a password, a phone prompt, a fingerprint — against what it expects for the claimed identity. Authentication answers "are you really the person this account belongs to?" and nothing more: it says nothing about what you may do, which is *authorisation*, the separate question beginners most often merge with this one. Shortened to "auth" in speech, which is precisely how the two ideas get blurred; careful writers spell out which one they mean.

### <mark>Authorisation</mark>

Deciding what an already-identified user is allowed to do: which files they may open, which actions they may perform, which records they may see. Authorisation happens after authentication and depends on it — but a system can authenticate you perfectly and authorise you wrongly, letting a genuine user reach things that were never meant for them. A large share of real web vulnerabilities are authorisation failures wearing no disguise at all: the site checked who you were, then never checked whether *this* record was yours.

### <mark>Credential</mark>

Anything presented to prove identity: a password, a private key, a token, a smart card. The word is deliberately general — "credential theft" covers stealing any of them, and attackers are happily indifferent to which kind they get. Treat the word as a warning label: wherever credentials exist, they are concentrated value, and how a system stores, transmits, and logs them decides how bad a breach becomes. A credential found written in a program, a script, or a note is a finding in itself, regardless of what it unlocks.

### <mark>Password hash and salt</mark>

Systems should never store your actual password; they store a fingerprint of it, made with a deliberately slow hash function, and compare fingerprints at login. A *salt* is a unique random value generated per user and mixed into the password before hashing, then stored openly beside the result. The salt is not a secret — its job is to make every user's fingerprint unique even when two users share a password, so an attacker who steals the database must attack each password individually instead of cracking all identical ones at once. "Salted and hashed" describes storage done properly; a database of plain passwords, or of fast unsalted hashes, is a breach already waiting for its second act.

### <mark>Multi-factor authentication (MFA)</mark>

Requiring two or more independent proofs of identity, drawn from different categories: something you *know* (a password), something you *have* (a phone, a security key), something you *are* (a fingerprint). Two passwords are not MFA — they are one factor twice. The point is independence: stealing your password should not be enough, because the attacker does not also have your phone. MFA is the single most effective ordinary defence for accounts, and its absence is the first thing checked after almost any account takeover.

### <mark>One-time code</mark>

A short numeric code, valid briefly and usable once, delivered by text message, email, or generated by an authenticator app from a shared secret and the current time. One-time codes are the most common second factor. They are stronger than a password alone but weaker than a security key: a code can be phished in real time (a fake site asks, you type, the attacker replays within the validity window) and text-message codes can be intercepted by SIM-swap fraud. Knowing a control's limits is part of knowing the control.

### <mark>Token</mark>

A portable proof — usually a long random string or a signed data structure — that stands in for identity or permission after the initial proof is done. You log in once with your password; the system hands you a token; from then on the token is what you present, like a wristband issued at the door after your ticket was checked. Tokens expire, can sometimes be revoked, and are exactly as powerful as the identity they represent while they live: a stolen token is a stolen wristband, and the door will wave it through.

### <mark>API key</mark>

A token with a narrower job: it identifies (and usually authorises) one program calling another program's API. API keys are credentials in every way that matters — they are long-lived, often powerful, and routinely leaked by being pasted into public code, screenshots, and chat messages. A key's owner is responsible for what is done with it, so keys belong in protected storage, scoped to the least power needed, and rotated when there is any doubt. "It is only an API key" is a sentence that has preceded many expensive incidents.

### <mark>JSON Web Token (JWT)</mark>

A token format: a small bundle of statements ("this is user 4821, an editor, until 18:00") encoded readably, with a cryptographic signature attached so tampering is detectable. The bundle itself is only *encoded*, not encrypted — anyone holding a JWT can read its contents; the signature proves it was issued by someone holding the secret key and has not been altered since. The classic JWT disasters come from servers that check the statements but not the signature, or accept tokens signed with no key at all. A signed claim is only as good as the verification actually performed.

### <mark>OAuth 2.0</mark>

The standard framework that lets you grant one service limited access to another without handing over your password: "this photo app may read my cloud drive, nothing else, and I can withdraw that." The screen where a service asks your permission, listing exactly what it wants, is OAuth in action. OAuth is about *delegated authorisation* — who may do what on your behalf — and deliberately not about identity itself, which is the layer *OpenID Connect* adds. The field argues about OAuth's details endlessly; the core idea, scoped and revocable permission without password-sharing, is settled.

### <mark>OpenID Connect (OIDC)</mark>

A thin identity layer built on top of OAuth 2.0 that answers the question OAuth leaves open: who is this user, proven how? When you choose "Sign in with Google", OIDC is usually the part that tells the site your verified identity (name, email, a stable user identifier) in a signed token, while OAuth handles the permissions around it. The practical distinction: OAuth grants access; OIDC establishes identity. Sites that misuse raw OAuth tokens as proof of identity build login systems on a misunderstanding, and the resulting flaws have their own long history.

### <mark>Single sign-on (SSO)</mark>

Log in once, with one central identity, and be recognised by many services without logging in again at each. SSO is what large organisations use so staff have one strong login — protected with MFA — instead of forty weak ones. The convenience is real and so is the concentration: the central login becomes the most valuable target in the building, and its failure or compromise reaches everything behind it. SSO done well is a security improvement; it is never a small system.

### <mark>Identity provider (IdP)</mark>

The service that holds identities and performs authentication on behalf of other services: Google for "Sign in with Google", or a company's central directory for its staff. The services you actually use are called *relying parties* or *service providers* — they trust the IdP's verdict ("yes, this is adip, authenticated at 09:12 with MFA") instead of checking passwords themselves. When evaluating any login, ask who the IdP is: the strength of the whole arrangement is the strength of that one party's checking.

### <mark>Directory service</mark>

A organisation's central register of who exists and what they belong to: users, groups, computers, and their attributes, kept in one authoritative place (Microsoft's Active Directory and the LDAP protocol family are the long-standing examples). Joining, leaving, and role changes are recorded once and flow everywhere. For defenders the directory is the map of the kingdom; for attackers it is the same map — which is why directory data is both carefully guarded and, once an attacker is inside, carefully read.

### <mark>Role and RBAC</mark>

A *role* is a named bundle of permissions matching a job: "cashier", "editor", "auditor". *Role-based access control* assigns permissions to roles and people to roles, so granting access means placing someone in the right bundle rather than hand-assembling permissions each time. RBAC's virtue is reviewability — "who is an auditor, and what can auditors do?" has a short answer. Its failure mode is role sprawl: bundles multiplying until nobody can say what the union of someone's roles actually permits.

### <mark>Least privilege</mark>

The principle that every user, program, and process should hold exactly the permissions its task requires, and no more — for no longer than required. Least privilege does not prevent mistakes or attacks; it shrinks their blast radius. A compromised account that could only read one folder cannot empty the archive; a program that cannot write outside its corner cannot be turned into a tool for rewriting the system. Most real-world excess damage traces back to someone or something holding standing permissions "just in case".

### <mark>Privilege escalation</mark>

Moving from the access you have to access you were not given: a ordinary user becoming an administrator, a program confined to one corner of a system gaining the run of it. Attackers chain it (a small foothold, then escalation, then the real objective), and defenders treat every escalation path as a wall with a hole in it. The term is neutral about method — a software bug, a misconfiguration, or a careless permission can each provide the ladder. See also the offensive cluster: escalation is usually the second act of an intrusion, not the first.

### <mark>Passkey and WebAuthn</mark>

A *passkey* is a modern login credential built on public-key cryptography: your device holds a private key that never leaves it, the service holds the matching public key, and logging in means your device signs a challenge — usually unlocked by your fingerprint, face, or PIN. *WebAuthn* is the web standard that lets browsers do this. Passkeys are phishing-resistant in a way passwords and codes are not: the device will only sign for the genuine site, so a look-alike site gets nothing replayable. They are the current best answer to "what should replace passwords", and the Library treats them as the default recommendation for new systems.

## Offensive work

| Term | In one line |
| --- | --- |
| Reconnaissance | Learning about a target before touching it in any way it could notice. |
| OSINT (open-source intelligence) | Intelligence assembled entirely from publicly available sources. |
| Enumeration | Systematically listing what exists: which ports answer, which user accounts are valid, which files a share… |
| Attack surface | Everything about a system that an attacker could interact with. |
| Vulnerability | A flaw in a system that could be used to make it do something its owners did not intend. |
| Exploit | A method — code, a crafted file, a sequence of requests — that actually uses a vulnerability to achieve an effect. |
| Payload | The part of an attack that does the work once access is gained. |
| Shell (access) and reverse shell | A shell is a program that accepts commands and runs them — the text-driven control panel of a computer. |
| Command and control (C2) | The channel by which an attacker directs compromised machines after the break-in. |
| Persistence | Any arrangement that lets access survive the obvious endings. |
| Lateral movement | Moving from the first compromised machine or account to others inside the same network. |
| Phishing | Fraudulent messages — usually email, also texts and chat — that imitate a trusted sender to trick the reader… |
| Social engineering | Manipulating people into giving access or information. |
| Brute force | Trying every possibility until one works: every password in a list, every combination in a space. |
| Fuzzing | Feeding a program vast numbers of automatically generated, mutated, or malformed inputs and watching for… |
| Port scan | Asking a machine, systematically, which of its numbered doors answer. |
| Penetration test | An authorised, scoped, professional attempt to break into a system the way an attacker would, in order to… |
| Red team | A group that plays the adversary in a planned exercise. |
| Zero-day | A vulnerability that the software's maker does not yet know about (or has not yet fixed). |
| Threat actor | The person or group behind an attack, described by capability and motive rather than by name. |

### <mark>Reconnaissance</mark>

Learning about a target before touching it in any way it could notice: what systems it runs, what addresses and names it exposes, who works there, what technology its job adverts mention. Reconnaissance ("recon") is mostly reading what is already public, carefully and in combination — the skill is in the combining. Defenders underestimate it because each individual fact looks harmless; attackers prize it because a well-mapped target wastes no effort and springs no surprises. Every serious engagement, authorised or criminal, begins here.

### <mark>OSINT (open-source intelligence)</mark>

Intelligence assembled entirely from publicly available sources: public records, social media, published documents, photographs with location clues, code repositories, archived web pages. "Publicly available" is doing heavy lifting — OSINT is not "easy" or "superficial"; patient correlation of public facts routinely produces addresses, routines, relationships, and internal details their owners never thought of as published. The legal and ethical line in OSINT is about what you *do* with findings, not about cleverness in finding them; the sources are open, the consequences are real.

*Where it matters:* the Library's recon branch, and the Skills under `Arsenal/recon/`.

### <mark>Enumeration</mark>

Systematically listing what exists: which ports answer, which user accounts are valid, which files a share contains, which endpoints an API exposes — one by one, completely. Enumeration is recon's methodical sibling, usually done against the target itself rather than public sources. Its findings are rarely dramatic individually ("this username exists"), but each confirmed item is a fact the next step can build on, and a defence that answers enumeration questions generously is handing out building blocks. Rate limits and uninformative errors exist largely to make enumeration slow and uncertain.

### <mark>Attack surface</mark>

Everything about a system that an attacker could interact with: every listening service, every web page and API endpoint, every file format it parses, every account that can log in, every update mechanism. The attack surface is not a list of flaws — it is the total area across which flaws could matter. Shrinking it (removing unused services, closing unneeded ports, deleting forgotten test pages) is among the most reliable security improvements there is, because a feature that does not exist cannot be exploited, however clever the attacker.

### <mark>Vulnerability</mark>

A flaw in a system that could be used to make it do something its owners did not intend: reveal data, accept a stranger as an administrator, run instructions it should never have run. A vulnerability is a *possibility*, not an event — the unlocked window, not the burglary. The field distinguishes the vulnerability (the flaw) from the *exploit* (a working method of using it) and from the incident (someone actually did). Keeping those three separate is basic professional hygiene; headlines that merge them mislead in both directions.

### <mark>Exploit</mark>

A method — code, a crafted file, a sequence of requests — that actually uses a vulnerability to achieve an effect. Developing an exploit means proving the flaw is real and reachable, and shaping input precisely enough to steer the vulnerable program. The same word serves as a verb ("to exploit a flaw"). An exploit's existence changes a vulnerability's meaning entirely: a flaw nobody can trigger is a curiosity, while a reliable exploit in public circulation is an emergency with a deadline set by strangers.

### <mark>Payload</mark>

The part of an attack that does the work once access is gained: the code that runs, the command that executes, the file that installs. Delivery and payload are separate ideas — a phishing email is a delivery vehicle; the program it installs is the payload. Analysts use the word constantly and neutrally ("the payload writes a file here"), because naming the active ingredient precisely is how behaviour gets described without melodrama. In exploit development, payload usually means the exact bytes whose execution the exploit is engineered to cause.

### <mark>Shell (access) and reverse shell</mark>

A *shell* is a program that accepts commands and runs them — the text-driven control panel of a computer. To "get a shell" on a machine is to be able to type commands it obeys, which is why shells are the classic first prize of an intrusion. A *reverse shell* is a shell arranged backwards: the compromised machine connects *outward* to the attacker and takes commands over that connection, because incoming connections are usually blocked by firewalls while outgoing ones are carelessly allowed. The direction of the connection is the whole point of the term.

### <mark>Command and control (C2)</mark>

The channel by which an attacker directs compromised machines after the break-in: sending instructions, receiving stolen data, updating tools. C2 is the puppet strings, and like strings it must be subtle to survive — traffic disguised as ordinary web requests, lookups, or cloud-service activity. Defenders hunt C2 because cutting it strands the intruder's tools without orders; attackers design it to blend into the noise of a normal network. A compromised machine with no C2 is a burglar locked in the building with no phone.

### <mark>Persistence</mark>

Any arrangement that lets access survive the obvious endings: a reboot, a password change, a closed session, the removal of the original entry point. Attackers plant persistence early (a new account, a scheduled task, a modified startup item) because access that evaporates overnight is worth little. For defenders, persistence mechanisms are a checklist: an incident is not cleaned up until every mechanism is found, and the one you miss is the one that restarts the incident in a month. The term also names the *phase* of an intrusion devoted to it.

### <mark>Lateral movement</mark>

Moving from the first compromised machine or account to others inside the same network — using stolen credentials, shared trusts, and internal services that were never hardened because "they are only internal". Lateral movement is how a single infected laptop becomes an organisation-wide incident: the attacker walks the internal map, gathering access, heading for the systems that hold the real value. It is also why internal network design (segmentation, least privilege) matters as much as the perimeter: the question is never only "can they get in?" but "what can they reach once in?"

### <mark>Phishing</mark>

Fraudulent messages — usually email, also texts and chat — that imitate a trusted sender to trick the reader into an action: entering credentials on a look-alike page, approving a payment, opening a weaponised attachment. Phishing works on people, not software, which is why it survives every technical improvement; its quality ranges from laughable to indistinguishable-from-real, and *spear phishing* (researched and personalised for one target) sits at the dangerous end. The honest defensive position is layered: filters catch most, training blunts some, and phishing-resistant authentication (passkeys) removes the prize for the rest.

### <mark>Social engineering</mark>

Manipulating people into giving access or information: impersonating IT support, inventing urgency, exploiting helpfulness and politeness. Social engineering is the umbrella term; phishing is its most famous species. It is listed as a technique rather than a trick because it is systematic — good social engineers research their targets, script their approaches, and rehearse fallbacks. The defence is cultural as much as technical: an organisation where verifying a strange request is praised, not punished, is a hard target for it.

### <mark>Brute force</mark>

Trying every possibility until one works: every password in a list, every combination in a space. Brute force is the least clever attack and remains effective wherever the space is small or the defender allows unlimited fast guesses — which is why rate limiting, lockouts, and long random secrets exist. Its smarter relatives (trying passwords people actually choose, trying one common password against many accounts) trade completeness for probability. When a professional says a secret "resists brute force", they mean the space is so large that trying everything is not a plan in this universe's remaining time.

### <mark>Fuzzing</mark>

Feeding a program vast numbers of automatically generated, mutated, or malformed inputs and watching for crashes or misbehaviour. Fuzzing finds the inputs the programmers never imagined — the file one byte too long, the number that is also somehow negative — by trying millions of variations no human would bother with. It is used by attackers to discover vulnerabilities and, just as heavily, by defenders and developers to find and fix them first. A crash under fuzzing is not yet an exploit; it is a signpost saying the program's assumptions break here, worth a closer look.

### <mark>Port scan</mark>

Asking a machine, systematically, which of its numbered doors answer: a program sends probes to many ports and records which respond, building a map of running services. Port scanning is the network equivalent of walking a street noting which shops are open. It is not itself an attack — administrators scan their own networks constantly — but an unexpected scan from outside is reconnaissance, and defenders log it as such. The famous tool is Nmap; the concept matters more than the tool: you cannot protect services you do not know you are running.

### <mark>Penetration test</mark>

An authorised, scoped, professional attempt to break into a system the way an attacker would, in order to report what is actually exploitable — with rules agreed in advance: which systems, which methods, what is off-limits, and a written record of permission. A penetration test ("pentest") differs from criminal intrusion in exactly the things that make it useful: consent, scope, documentation, and a report whose purpose is repair. It also differs from a vulnerability scan: a scan lists suspected flaws; a pentest proves which ones chain into real compromise.

### <mark>Red team</mark>

A group that plays the adversary in a planned exercise: given an objective (reach the finance database, say), they attack the organisation as a real opponent would — technology, people, and process — while the *blue team* defends, usually without knowing the exercise's timing or methods. Red teaming tests the whole defensive system, detection and response included, where a pentest tests specific defences. The colours come from military wargaming. The field argues about exact boundaries between "pentest", "red team", and related offerings; the distinction above — scoped flaw-finding versus objective-driven adversary simulation — is the one most practitioners use.

### <mark>Zero-day</mark>

A vulnerability that the software's maker does not yet know about (or has not yet fixed) — "zero days" of warning or patch availability. A zero-day is valuable and dangerous precisely because defenders have no specific fix; protection rests on general measures and detection of the exploitation behaviour. Once a patch exists and the flaw is public, it stops being a zero-day and becomes a race: organisations patching versus attackers weaponising the now-documented flaw. The term describes the defender's knowledge, not the flaw's cleverness.

### <mark>Threat actor</mark>

The person or group behind an attack, described by capability and motive rather than by name: a financially motivated criminal group, a state-sponsored service, a disgruntled insider, an opportunistic amateur. "Actor" keeps the analysis honest — you plan against what a class of opponent can and wants to do, whether or not you know exactly who they are this week. Naming specific groups is the job of threat intelligence, and attribution (saying *this* group did *this* attack) is famously hard and frequently overstated; the careful term exists partly to slow that rush.

## Defensive work

| Term | In one line |
| --- | --- |
| Blue team | The defenders: the people (and their tooling) responsible for preventing, detecting, and responding to attacks… |
| Security operations centre (SOC) | The team and room (often virtual) where an organisation's security monitoring converges. |
| SIEM | Software that collects logs from across an organisation into one searchable place. |
| Endpoint detection and response (EDR) | Software installed on each computer (the "endpoint") that watches what programs do. |
| Intrusion detection and prevention (IDS/IPS) | Network watchers. |
| Firewall | A gatekeeper for network traffic that enforces rules about what may pass. |
| Web application firewall (WAF) | A firewall specialised for websites. |
| Alert and triage | An alert is a machine's claim that something deserves human judgement. |
| Incident | A confirmed event that harms, or credibly threatens, the confidentiality, integrity, or availability of systems… |
| Incident response (IR) | The organised handling of an incident. |
| Digital forensics | The careful recovery and examination of evidence from computers, phones, disks, and logs, done so the findings… |
| Indicator of compromise (IOC) | A clue that a system may already be compromised. |
| Tactics, techniques, and procedures (TTPs) | A description of how an adversary operates, at three heights. |
| MITRE ATT&CK | A public, carefully maintained catalogue of real-world adversary tactics and techniques, organised as a grid. |
| Threat intelligence | Knowledge about adversaries and their current activity, gathered and analysed to support decisions. |
| Hardening | Reducing a system's attack surface and weakening what an attacker can do with it. |
| Patching | Applying the maker's fixes for known vulnerabilities. |
| Defence in depth | Layering independent defences so that no single failure is fatal. |
| Network segmentation | Dividing a network into zones with controlled passages between them, so that compromise of one zone does not… |
| Telemetry and logging | Telemetry is the stream of observations a system emits about itself: events, measurements, connection records. |

### <mark>Blue team</mark>

The defenders: the people (and their tooling) responsible for preventing, detecting, and responding to attacks on a real organisation. Where a red team visits for an exercise, the blue team lives there — they run the monitoring, tune the alerts, hunt through logs, and handle the 3 a.m. incidents. The term covers a spectrum from a single system administrator with good habits to a staffed security operations centre. Most security employment is blue work, and most of it is unglamorous: reading, tuning, patching, and verifying.

### <mark>Security operations centre (SOC)</mark>

The team and room (often virtual) where an organisation's security monitoring converges: alerts arrive, analysts triage them, incidents are declared and coordinated from there. A SOC is a function before it is a place — small organisations run it as a rota or outsource it to a provider (a "managed SOC"). Its central problem is volume and signal: thousands of alerts, of which a handful matter, arriving at machine speed. Nearly every defensive tool in this glossary exists to make a SOC's judgement faster or better informed.

### <mark>SIEM</mark>

Security Information and Event Management: software that collects logs from across an organisation — logins, firewall decisions, program starts, DNS lookups — into one searchable place, correlates them, and raises alerts when patterns match rules ("five failed logins then a success from a new country"). A SIEM is the SOC's memory and index. It sees only what is sent to it, and its rules only catch what someone imagined; both facts explain why having a SIEM and being well-defended are different claims.

### <mark>Endpoint detection and response (EDR)</mark>

Software installed on each computer (the "endpoint") that watches what programs do — which files they open, which processes they start, which connections they make — and can intervene: kill a malicious process, isolate the machine from the network, roll back changes. EDR is the modern successor to traditional antivirus, which mostly compared files against known-bad lists; behaviour is harder to disguise than appearance. When an incident report says "the EDR contained the host", it means this software cut the machine off before analysts even arrived.

### <mark>Intrusion detection and prevention (IDS/IPS)</mark>

Network watchers. An *IDS* inspects traffic for known attack patterns and suspicious behaviour and raises alerts; an *IPS* sits in the traffic's path and can also block what it condemns. The distinction is in the name — detection reports, prevention intervenes — and in the risk: a wrong alert costs attention, a wrong block costs a working business. Both struggle with encrypted traffic, which they cannot inspect without being a party to it, one reason defence has shifted weight toward endpoints and identity.

### <mark>Firewall</mark>

A gatekeeper for network traffic that enforces rules about what may pass: which addresses may talk to which ports, in which direction. Firewalls are the oldest network defence still in universal use, and the simplest to state: default deny, allow what is needed, log the rest. Their classic failure is rule rot — years of exceptions added under pressure until the rule set permits nearly everything and protects nearly nothing. A firewall controls *connections*; it does not judge whether an allowed connection's contents are malicious, which is the job layered on top of it.

### <mark>Web application firewall (WAF)</mark>

A firewall specialised for websites: it inspects HTTP requests for attack shapes — injection attempts, malicious payloads, abusive bots — and blocks or flags them before they reach the application. A WAF is a shield in front of code, not a fix for it: it buys time and filters the crude majority, while determined attackers probe for the gap between what the WAF recognises and what the application accepts. Professionals are blunt about this because the misunderstanding is expensive: "we have a WAF" has never made a vulnerable application secure, only harder to reach carelessly.

### <mark>Alert and triage</mark>

An *alert* is a machine's claim that something deserves human judgement. *Triage* is that judgement, performed fast and in order: real or noise, urgent or routine, escalate or close. The words come from medicine and keep its meaning — sorting under pressure with incomplete information, where both errors (missing the real one, drowning in false ones) have costs. *Alert fatigue*, the state where analysts are so flooded with false positives that real alerts get reflexive dismissal, is a genuine and measured failure mode of defensive programmes, not a complaint about workload.

### <mark>Incident</mark>

A confirmed event that harms, or credibly threatens, the confidentiality, integrity, or availability of systems or data: an intrusion in progress, a ransomware detonation, a database copied out. Not every alert is an incident, and not every malfunction is one either — a disk failure is an outage, not a security incident, unless an adversary caused it. Declaring an incident is an organisational act: it unlocks the response process, the authority to take systems offline, and the obligation to record everything. Precision here matters because the word sets lawyers, insurers, and regulators in motion.

### <mark>Incident response (IR)</mark>

The organised handling of an incident: prepare, detect, contain (stop it spreading), eradicate (remove the intruder and their tools), recover (restore trustworthy operation), and learn (write down what happened and change what failed). The order is a discipline — teams that jump to rebuilding before containing get to do both twice. Good IR is mostly pre-decided: who may isolate a server at 3 a.m., where the clean backups live, which outside help is on contract. Improvisation is what happens when the plan was never written.

### <mark>Digital forensics</mark>

The careful recovery and examination of evidence from computers, phones, disks, and logs, done so the findings can bear weight — in court, in an investigation, or in an incident report that must survive hostile reading. Forensics is defined by its discipline: work on copies, hash everything, document every step, change nothing you cannot account for. Its question is retrospective — what happened here, in what order, done by whom or what — and its products are timelines and artefacts, each claim tied to evidence another examiner could reproduce.

*Where it matters:* the Skills under `Arsenal/forensics/`, and the evidence discipline in [Reading a Binary](../reverse-engineering/first-steps/reading-a-binary.md), which borrows forensics' habits wholesale.

### <mark>Indicator of compromise (IOC)</mark>

A clue that a system may already be compromised: a file's hash matching a known malicious file, a connection to a known command-and-control address, a distinctive filename or registry change left by a known tool. IOCs are the fingerprints of *past* attacks — excellent for finding more victims of the same campaign, weak against anything new or slightly altered. Defence built only on IOCs is always one step behind; defence that ignores them wastes free knowledge. The mature position uses IOCs for fast matching and behaviour-based detection for everything else.

### <mark>Tactics, techniques, and procedures (TTPs)</mark>

A description of *how* an adversary operates, at three heights: the *tactic* is their goal at a step (gain persistence, move laterally); the *technique* is the method (a scheduled task, stolen credentials); the *procedure* is the exact implementation by a specific actor. TTPs age slowly — an actor can change their files and addresses in an afternoon but retools their habits reluctantly — which is why defenders prize them over IOCs. When a report says "we detect at the technique level", it means the defence watches for the behaviour, not the artefact.

### <mark>MITRE ATT&CK</mark>

A public, carefully maintained catalogue of real-world adversary tactics and techniques, organised as a grid: columns are the stages of an intrusion, cells are the documented ways attackers achieve each stage, each with examples and detection advice. ATT&CK is a shared map — defenders use it to check coverage ("which of these techniques could we not see?"), and reports use its identifiers (such as T1055) so that "process injection" means the same thing in every document. It describes what has been observed in the wild, which is both its authority and its limit: novel methods are, by definition, not yet in it.

### <mark>Threat intelligence</mark>

Knowledge about adversaries and their current activity, gathered and analysed to support decisions: which groups target your sector, what infrastructure they are using this month, which vulnerability they are exploiting fastest. Intelligence differs from data by the analysis — a feed of malicious addresses is data; "this campaign is targeting hotels, patch this first" is intelligence. Its quality is judged like any intelligence: sourced, dated, and honest about confidence. Expired or unsourced "intel" is worse than none, because it directs effort with false confidence.

### <mark>Hardening</mark>

Reducing a system's attack surface and weakening what an attacker can do with it: removing unused services, disabling default accounts, tightening configurations, applying the vendor's security settings instead of the convenient ones. Hardening is unglamorous, measurable, and effective — most successful intrusions walk through doors that a hardening checklist exists to close. It is also perishable: every new feature, exception, and hurried change re-opens something, so hardening is a repeating practice, not a project with an end date.

### <mark>Patching</mark>

Applying the maker's fixes for known vulnerabilities. Patching sounds administrative and is in fact one of the highest-stakes races in security: when a fix is published, its details tell attackers exactly where the flaw was, and exploitation of the newly documented bug often begins within days — sometimes hours. The unpatched window after disclosure is where a large share of real breaches live. "Patch promptly, in risk order, and verify the patch applied" is a complete strategy that many organisations still fail to execute, usually for operational rather than technical reasons.

### <mark>Defence in depth</mark>

Layering independent defences so that no single failure is fatal: the attacker who slips the firewall meets the hardened host, whose EDR watches behaviour, whose logs feed the SIEM, whose analysts respond. The image is a castle's rings of walls, updated: each layer assumes the previous one can fail. Defence in depth is the opposite of the single magic product; it is also why "we bought X, are we secure?" has no yes answer. Layers must be genuinely independent — three products all blind to the same thing are one layer wearing costumes.

### <mark>Network segmentation</mark>

Dividing a network into zones with controlled passages between them, so that compromise of one zone does not grant the run of all: the guest Wi-Fi cannot reach the finance servers; the factory floor cannot reach the office mail. Segmentation is what turns lateral movement from a stroll into a siege. It is the architectural expression of least privilege applied to networks, and its absence — one flat network where everything can talk to everything — is among the most common findings in serious incident reports.

### <mark>Telemetry and logging</mark>

*Telemetry* is the stream of observations a system emits about itself: events, measurements, connection records. *Logging* is recording the security-relevant part of it — who logged in, what changed, which process started which — durably and, ideally, somewhere an attacker cannot rewrite. Logs are the raw material of detection, forensics, and accountability; their absence converts incidents into mysteries. The craft is choosing what to record before you know what you will need: storage is cheap, regret is specific, and you cannot log yesterday retroactively.

## Reverse engineering and malware

| Term | In one line |
| --- | --- |
| Binary | As a noun: a program in its compiled, machine-code form — the file the computer runs. |
| Reverse engineering | Working out how something works by examining the finished thing, when the design, source code, or documentation… |
| Static analysis | Examining a program without running it: reading its structure, its text, its instructions, at rest. |
| Dynamic analysis | Examining a program while it runs: observing its behaviour, its system requests, its decisions on real inputs. |
| Disassembly | Translating machine code back into assembly language. |
| Decompilation | Going one step further than disassembly. |
| Debugger | A tool that runs a program under your control. |
| Breakpoint | A marker you place on an instruction or memory location. |
| Hooking and instrumentation | Attaching your own code to a running program's functions so that each time one is called, your code runs first. |
| Sandbox | An isolated, disposable environment. |
| Emulation | Imitating a computer (or one of its parts) in software, so a program runs on a pretend version of its machine. |
| Symbolic execution | A technique that runs a program with variables instead of concrete values. |
| Entropy (of data) | A measurement of how random-looking a stretch of bytes is, from 0 to 8 bits per byte. |
| Packing | Compressing or encrypting a program's real code inside a wrapper, so that the file on disk is mostly an… |
| Obfuscation | Deliberately making a program hard to understand while keeping it working. |
| Strings (of a binary) | The readable text embedded in a program file. |
| Imports and exports | An import is a capability a program declares it will borrow from the system or from libraries. |
| Symbol and stripped binary | A symbol is a name attached to a thing inside a program. |
| Calling convention | The agreed rules by which one function hands arguments to another and receives the result. |
| Control-flow graph (CFG) | A map of a function's possible paths. |
| Malware | Software written to do something its host's owner would not consent to. |
| Loader, dropper, and stager | Roles in a delivery chain. |
| Remote access trojan (RAT) | Malware whose purpose is ongoing remote control. |
| Signature (detection sense) | A recognisable pattern used to identify a known thing: a sequence of bytes, a file's hash, a distinctive structure. |
| YARA | A widely used tool and rule language for describing patterns in files. |

### <mark>Binary</mark>

As a noun: a program in its compiled, machine-code form — the file the computer runs. "A binary" can be an application, a library, a driver, or a piece of firmware. The word also describes the numbering system of two digits (0 and 1) in which all data is ultimately written, and context separates the two meanings easily. When this Library says "the binary", it means the program file under study: opaque at first sight, complete in itself, and — the founding assumption of the field — understandable with enough disciplined looking.

### <mark>Reverse engineering</mark>

Working out how something works by examining the finished thing, when the design, source code, or documentation is not available to you. The name is literal: ordinary engineering goes from design to product; reverse engineering walks the road backwards, from product to design. It is a general human activity (mechanics, chefs, and rival manufacturers all do it) with a sharp software form: given only the machine code everyone can download, recover what the program does, how, and why. Its products are models and explanations backed by evidence — never guesses, however confident.

*Where it matters:* the Library's reverse-engineering branch, beginning with [Reading a Binary](../reverse-engineering/first-steps/reading-a-binary.md).

### <mark>Static analysis</mark>

Examining a program without running it: reading its structure, its text, its instructions, at rest. Static analysis sees *every* path the program could take, including rare and hidden ones, but sees no live values — it knows what the code says, not what the data was on Tuesday. It is safe (nothing executes, so even malware can be statically examined with care) and it is the natural first approach to anything unknown. Its limit is that some programs only become themselves while running, by unpacking or decoding their real logic at the last moment.

### <mark>Dynamic analysis</mark>

Examining a program while it runs: observing its behaviour, its system requests, its decisions on real inputs. Dynamic analysis sees true values and real behaviour, but only along the paths your inputs actually triggered — the program may have whole rooms you never entered. It is powerful and it carries risk: running an unknown program means letting it act, so dynamic work belongs in a *sandbox*. The standing rule of the craft is that neither static nor dynamic analysis is sufficient alone; a trustworthy model of a program is built from both, checking each other.

### <mark>Disassembly</mark>

Translating machine code back into *assembly language*: the human-readable names for the CPU's instructions (`mov`, `cmp`, `je`) with their operands. Disassembly is a faithful translation — it shows exactly what the processor will do, instruction by instruction, with nothing added and nothing hidden. What it does not give back is intent: the original names, structure, and reasoning are gone, so the analyst reads behaviour the way you would read a novel in a language you know word-by-word but must assemble into meaning yourself. A *disassembler* is the tool that performs this translation.

### <mark>Decompilation</mark>

Going one step further than disassembly: reconstructing something resembling the original high-level source code (usually C-like) from machine code. A *decompiler* reads the instructions, works out the structures they imply — loops, conditions, functions, data layouts — and writes a readable approximation. The output is a hypothesis, not the original: names are invented, some constructions are guesses, and decompilers occasionally produce confident, clean, wrong code. The professional habit is to read decompilation for shape and speed, and verify anything load-bearing against the disassembly or a live run.

### <mark>Debugger</mark>

A tool that runs a program under your control: you can pause it at chosen points, step through it instruction by instruction, and inspect or change registers and memory while it is frozen mid-thought. A debugger turns a program from a story you read into an animal you can stop and examine. It is the central instrument of dynamic analysis, and the one whose presence programs most often try to detect — a program that behaves differently under a debugger is telling you something about itself, if you are listening.

### <mark>Breakpoint</mark>

A marker you place on an instruction or memory location: "stop here, just before this executes, and let me look." Breakpoints are how an analyst chooses the exact moment to interrogate a running program — at the comparison that decides success or failure, at the function that writes the file. Variants stop only when a condition holds, or when a watched memory location is touched (*watchpoints*). Placing a good breakpoint is half the craft: too early and nothing has happened yet, too late and the moment has passed.

### <mark>Hooking and instrumentation</mark>

Attaching your own code to a running program's functions so that each time one is called, your code runs first — recording the arguments, the result, or both. *Instrumentation* is the general craft of adding such observation points to a program (by injecting code, or by rewriting the program as it runs). Hooking answers questions at the level of meaning — "what string did it just decrypt?", "what did that comparison compare?" — without reading every instruction in between. Its caveat is honesty: a hooked program is a modified program, and timing-sensitive or self-checking targets may notice and behave accordingly.

### <mark>Sandbox</mark>

An isolated, disposable environment — typically a virtual machine with no real data, no real credentials, and controlled network access — in which unknown programs can be run and observed safely. The sandbox is the laboratory bench: whatever happens inside stays inside, and the whole bench can be wiped and rebuilt between experiments. Running an unknown binary outside a sandbox "just to see" is the field's canonical beginner error; the program may do its seeing first. Snapshot features (freeze the clean state, return to it instantly) make sandboxes practical for repeated experiments.

### <mark>Emulation</mark>

Imitating a computer (or one of its parts) in software, so a program runs on a pretend version of its machine. Emulation lets an analyst run a program built for a different processor, or run just one function in isolation with hand-fed inputs, or run something hostile with no real machine at risk. The bargain is fidelity: the imitation is never perfect, missing pieces must be stubbed in by the analyst, and a program can sometimes tell it is being imitated. Emulation is the safe answer to "this must never run on a real system, but I need to know what it does."

### <mark>Symbolic execution</mark>

A technique that runs a program with variables instead of concrete values: instead of trying the input `1234`, the analyser treats the input as an unknown *x* and works out the mathematical conditions under which each path through the program is taken, then asks a solver to find values satisfying the conditions for the path you want. It is superb inside small, branchy checking routines ("find me an input this validator accepts") and collapses on whole programs, where the paths multiply beyond counting. Professionals treat its answers as candidates that must still be proven against the real, unmodified program.

### <mark>Entropy (of data)</mark>

A measurement of how random-looking a stretch of bytes is, from 0 (perfectly regular: all zeros) to 8 bits per byte (indistinguishable from random). Ordinary program code sits in the middle; compressed and encrypted data sit near the top, because both processes remove visible patterns. Analysts scan entropy during triage: a program whose main body is near-maximally random is probably *packed* or carrying an encrypted payload. Entropy suggests; it never proves — embedded photos and media are also high-entropy, and the honest entry in the notes says which it appears to be and why.

### <mark>Packing</mark>

Compressing or encrypting a program's real code inside a wrapper, so that the file on disk is mostly an unreadable blob plus a small unpacking routine that reconstructs the true program in memory when it runs. Packing has innocent uses (smaller files, some protection against casual copying) and is also standard practice for malware, because static analysis of a packed file reads the wrapper, not the program. The analyst's counter is patience: let the program unpack itself in a sandbox, then take the real code from memory. A packed program is not a locked room; it is a letter that opens itself at a known moment.

### <mark>Obfuscation</mark>

Deliberately making a program hard to understand while keeping it working: renaming everything to meaningless labels, scrambling control flow into spaghetti, encoding strings so they only decode at runtime, inserting junk instructions that do nothing. Obfuscation raises the *cost* of analysis; it does not create a security boundary, because the program must still run, and whatever runs can be observed running. Defenders should treat it as a speed bump for analysts, never as protection for secrets; analysts treat it as a budget question — how much understanding is this target worth?

### <mark>Strings (of a binary)</mark>

The readable text embedded in a program file: messages it can display, file paths it knows, error texts, web addresses, format templates for its output. Extracting strings is among the first triage steps because text is the program talking in its sleep — a single error message can reveal a feature, a library, or the exact wording a later search should follow to the code that uses it. Absence is also information: a program with almost no strings is probably hiding them (packing, runtime decoding), which is itself a finding.

### <mark>Imports and exports</mark>

An *import* is a capability a program declares it will borrow from the system or from libraries: "I will need to open files, connect to networks, encrypt data" — listed in the file's own tables, readable before it ever runs. *Exports* are the reverse: functions a library offers to programs that use it. Imports are triage gold, because a program's borrowed capabilities sketch its intentions — a notepad that imports network and encryption functions deserves questions. Sophisticated programs hide their true imports and resolve them at runtime, which is why the import list is a first sketch, not a verdict.

### <mark>Symbol and stripped binary</mark>

A *symbol* is a name attached to a thing inside a program: a function's name, a variable's name, recorded in the file so that debuggers and analysts can speak of `check_password` instead of an address. A *stripped* binary has had those names deliberately removed (a normal step for shipped software, to save space and reveal less). Stripping does not remove or alter the code — it removes the labels, like a map with the street names erased. Analysts of stripped binaries rebuild their own labels from evidence: strings, imports, and behaviour are the landmarks that remain.

### <mark>Calling convention</mark>

The agreed rules by which one function hands arguments to another and receives the result: which registers carry the first arguments, what goes on the stack, who tidies up afterwards. Conventions differ between processors and operating systems, and they are invisible in the source — the compiler handled them — but an analyst reading disassembly must know the local convention cold, or every function's inputs and outputs are misread. It is the grammar of conversation between functions; get it wrong and every sentence parses wrongly in the same quiet way.

### <mark>Control-flow graph (CFG)</mark>

A map of a function's possible paths: blocks of straight-line instructions as nodes, the jumps and branches between them as arrows. Compilers produce recognisable shapes — a loop looks like a loop, a switch like a fan — and analysts read graphs before they read instructions, because the shape tells you what kind of logic you are facing. Deliberately flattened control flow (all blocks reporting to one dispatcher, in scrambled order) is an obfuscation technique precisely because it destroys this map; recovering the true order becomes the first task.

### <mark>Malware</mark>

Software written to do something its host's owner would not consent to: steal, spy, encrypt for ransom, enlist the machine into someone else's army, destroy. The word is a contraction of "malicious software" and covers viruses, worms, trojans, ransomware, spyware, and more — categories that describe how it spreads or what it does, and which overlap untidily in practice. A file is not malware because a tool dislikes its looks; classification rests on behaviour and intent, and honest analysts say "malicious, because it does X" rather than pointing at a verdict score.

### <mark>Loader, dropper, and stager</mark>

Roles in a delivery chain. A *dropper* is a first program whose job is to install or release the real payload — it carries the malware or fetches it. A *loader* goes further: it loads the next stage into memory and runs it, often without the payload ever existing as a clean file on disk. A *stager* is a minimal first stage that fetches a bigger second stage. Chains exist to keep each piece small, replaceable, and hard to recognise whole. Analysts describe the chain stage by stage, because each stage is a separate artefact with separate evidence.

### <mark>Remote access trojan (RAT)</mark>

Malware whose purpose is ongoing remote control: the attacker can browse files, watch the screen, log keystrokes, and run commands on the victim's machine as if seated at it, typically over a C2 channel. "Trojan" marks its usual arrival — disguised as something the victim wanted. RATs are the workhorse of both criminal intrusion and espionage, and their defining feature is interactivity: unlike a smash-and-grab stealer, a RAT means a human adversary may be present in the machine, watching back.

### <mark>Signature (detection sense)</mark>

A recognisable pattern used to identify a known thing: a sequence of bytes, a file's hash, a distinctive structure. Antivirus began as signature matching, and signatures remain the fastest way to catch what has been seen before — and the easiest to evade, since changing one byte changes a hash and rearranging code breaks a byte pattern. In this Library, "signature" in a detection context always means this pattern-matching sense; the cryptographic sense (a *digital signature* proving who signed data and that it is unaltered) is a different concept that shares the word, and context is the only guide.

### <mark>YARA</mark>

A widely used tool and rule language for describing patterns in files — combinations of strings, byte sequences, and conditions — so that analysts can hunt for files matching a description across disks, memory, and incoming samples. A YARA rule is a portable, shareable hypothesis: "files of this family contain these strings and this structure." YARA identifies *candidates* for a family or behaviour; it does not prove malice, and a match is the start of an analyst's work, not the end. Its value is that one analyst's pattern becomes every analyst's search.

## Governance, risk, and rules

| Term | In one line |
| --- | --- |
| Asset | Anything an organisation values enough to protect. |
| Threat (governance sense) | A potential cause of harm: an actor who might attack, a flood that might rise, a failure that might occur. |
| Risk | The combination of how likely a harmful event is and how much it would matter. |
| Control | A measure that reduces risk: a technical setting, a procedure, a policy, a person checking another person's work. |
| Security policy | An organisation's written decisions about security. |
| Compliance | Meeting a set of requirements imposed from outside. |
| Audit | An independent, evidence-based examination of whether practice matches commitment. |
| Framework | A structured, published set of security practices and categories that organisations adopt as a common skeleton. |
| CIA triad | The three properties security exists to protect, applied to any asset. |
| Personally identifiable information (PII) | Information that identifies a person, or can be combined to identify one. |
| Data classification | Labelling information by sensitivity. |
| CVE | The public catalogue that gives each publicly known vulnerability a unique identifier. |
| CVSS | The Common Vulnerability Scoring System. |
| Vulnerability management | The continuous cycle of finding known vulnerabilities across an estate (scanning, inventories, vendor notices)… |
| Scope and authorisation (of an engagement) | The written boundaries of authorised security work. |
| Coordinated disclosure | The agreed process for reporting a vulnerability to the maker of the affected product, giving them a reasonable… |

### <mark>Asset</mark>

Anything an organisation values enough to protect: a database, a service, a building, a reputation, the trust of its customers. Asset identification sounds like bookkeeping and is actually the foundation — you cannot assess risk to things you have not listed, and incidents repeatedly reveal the forgotten server or the undocumented data copy as the way in. In risk language, assets are what threats threaten and what controls protect; every other term in this cluster hangs off this one.

### <mark>Threat (governance sense)</mark>

A potential cause of harm: an actor who might attack, a flood that might rise, a failure that might occur — considered together with capability and intent where an actor is involved. In everyday speech "threat" and "risk" blur; in governance language they are kept apart on purpose. A threat exists whether or not you are exposed to it; it becomes your problem where it meets a *vulnerability* in something you own. The discipline of separating threat, vulnerability, and impact is what makes risk conversations more than anxiety with a spreadsheet.

### <mark>Risk</mark>

The combination of how likely a harmful event is and how much it would matter: risk = likelihood × impact, in the formula everyone quotes and the judgement everyone actually uses. A catastrophic event that cannot happen to you is not your risk; a trivial event that happens daily may be. Risk management is the cycle of identifying risks, deciding which to reduce, which to transfer (insurance), which to accept knowingly, and revisiting the decisions. "Zero risk" is not an available option in any real system; the professional skill is choosing which risks to carry, openly, with the numbers shown.

### <mark>Control</mark>

A measure that reduces risk: a technical setting, a procedure, a policy, a person checking another person's work. Controls are described by what they do — *preventive* (stops it happening), *detective* (notices it happening), *corrective* (limits and repairs the damage) — and a healthy programme has all three kinds, because each kind fails in its own way. "We have a control for that" should always invite the follow-up: which kind, tested when, and what happened last time it was exercised? An untested control is a hope with a name.

### <mark>Security policy</mark>

An organisation's written decisions about security: what must be protected, to what standard, by whom, with what exceptions process. Policy is the layer that turns individual judgement calls into consistent practice — and the layer auditors check first, because practice that contradicts written policy, or policy nobody follows, are both findings. A policy is not a poster of good intentions; it is a set of commitments specific enough to be checked. When engineers and policy disagree in this Library, the honest resolution is to change one of them, never to quietly ignore both.

### <mark>Compliance</mark>

Meeting a set of requirements imposed from outside — a law, a regulator, an industry standard, a contract — and being able to demonstrate it. Compliance is a floor, not a ceiling: the requirements are minimums written for everyone, and an organisation can be fully compliant and still breached through a risk the standard never contemplated. The reverse failure is worse and commoner: treating the audit as the goal, so effort flows into evidence-shaped paperwork while the actual systems drift. Professionals respect compliance as a discipline-forcing baseline and refuse to confuse it with being secure.

### <mark>Audit</mark>

An independent, evidence-based examination of whether practice matches commitment: are the controls that policy claims actually present, operating, and effective? Audits sample, trace, and ask for proof — "show me" is their characteristic sentence. An audit is not an attack simulation and not a consultancy; its value is its independence, which is why auditors do not design the systems they examine. Findings are graded by severity, answered with remediation plans, and re-checked — an audit whose findings vanish into a drawer was a ceremony, not an audit.

### <mark>Framework</mark>

A structured, published set of security practices and categories that organisations adopt as a common skeleton — the NIST Cybersecurity Framework and ISO/IEC 27001 are the best-known examples. A framework does not tell you exactly what to do; it gives you the complete list of *kinds* of things to have decided, so nothing is forgotten by accident, and a shared vocabulary so that "we are weak on detection" means the same thing to the board and the SOC. Frameworks are maps of the territory of practice, not the territory itself.

### <mark>CIA triad</mark>

The three properties security exists to protect, applied to any asset: *confidentiality* (only the authorised can read it), *integrity* (it is accurate and unaltered except as authorised), and *availability* (it is there when needed). The triad is a diagnostic tool: every incident is a failure of one or more of the three (a leak is confidentiality; ransomware is availability and integrity; a silently altered record is integrity, the subtlest and often the worst). Different assets weight the three differently — a hospital records system may rank availability first; a diary, confidentiality — and stating the ranking is a real security decision.

### <mark>Personally identifiable information (PII)</mark>

Information that identifies a person, or can be combined to identify one: names, identity numbers, addresses, phone numbers, precise locations, and — the part organisations forget — combinations of seemingly harmless fields that single someone out together. PII carries legal duties in most jurisdictions (Indonesia's PDP Law, the EU's GDPR, and many others) and moral ones everywhere: it is other people's lives in your database. Security work treats PII as concentrated risk — collect the minimum, protect it in proportion to the harm its exposure would cause, and delete it when its purpose ends.

### <mark>Data classification</mark>

Labelling information by sensitivity — public, internal, confidential, restricted, in a typical scheme — so that handling rules can attach to the label rather than to each person's improvisation. Classification answers everyday questions mechanically: may this leave the building, be emailed, be stored on a laptop, be shown to a contractor? Schemes fail in two directions: everything labelled top-secret (so the label is ignored) and nothing labelled at all (so the crown jewels travel like newsletters). Four levels, honestly applied, beat twelve levels performed for auditors.

### <mark>CVE</mark>

Common Vulnerabilities and Exposures: the public catalogue that gives each publicly known vulnerability a unique identifier — CVE- followed by a year and a number. The CVE ID is how the whole field points at the same flaw unambiguously: vendors, scanners, patches, and news reports all reference it. A CVE entry describes the flaw; it does not itself rate urgency (that is *CVSS*) and its existence does not mean an exploit is public. When a report names a CVE, the reader can look up exactly one flaw, in one place, with references — that shared precision is the entire point.

### <mark>CVSS</mark>

The Common Vulnerability Scoring System: a standard method for rating a vulnerability's severity as a score from 0 to 10, built from factors like how it is reached (network or local), how complex exploitation is, and what it damages across the CIA triad. CVSS gives triage a common scale — a network-reachable 9.8 jumps the patch queue — but the score describes the flaw in the abstract, not your exposure: a 9.8 on a system you do not run is information, not emergency. Mature programmes combine CVSS with asset value and evidence of active exploitation; treating the raw score as the decision is the beginner's version.

### <mark>Vulnerability management</mark>

The continuous cycle of finding known vulnerabilities across an estate (scanning, inventories, vendor notices), prioritising them by real risk, patching or mitigating, and verifying the fix. It is governance in motion: the scanners are technical, but the hard parts are organisational — knowing what you own, deciding what gets fixed first with finite maintenance windows, and chasing the exceptions that quietly become permanent. Its chronic disease is the report nobody acts on; its measure of health is time-to-remediation on the flaws that matter, not the count of flaws found.

### <mark>Scope and authorisation (of an engagement)</mark>

The written boundaries of authorised security work: exactly which systems, which methods, which dates, and whose permission. Scope is what separates a penetration test from a crime — the same actions, with and without it — and what separates a careful analyst from a liability. Every chapter and skill in this Library assumes scope exists before active work begins; expanding it silently ("while I was in there, I also checked…") is a professional offence even when the extra work is skilful. If you remember one governance term while doing hands-on work, remember this one.

### <mark>Coordinated disclosure</mark>

The agreed process for reporting a vulnerability to the maker of the affected product, giving them a reasonable window to fix it before public discussion, and then publishing — ideally with the fix available. Coordination balances two real harms: publishing instantly arms attackers against unpatched users, while silence forever leaves users defenceless and vendors unmotivated. Timelines (90 days is a common norm) and exceptions (active exploitation changes everything) are argued about vigorously; the principle — tell the maker first, tell the public eventually, protect users throughout — is the settled centre.

## A closing note on words

Vocabulary is not decoration on this field; it is load-bearing. The difference between *authentication* and *authorisation*, between a *vulnerability* and an *incident*, between *encoding* and *encryption*, is the difference between systems that fail in ways their builders understood and systems that fail as surprises. When a chapter in this Library uses a term loosely, this glossary is the appeal court. When the field itself uses a term two ways, the entry says so — and in your own writing, the professional move is to pick the meaning, state it once, and hold it for the whole document.

If a term you need is missing here, that is a defect in this glossary, not in your reading. Note it, and let the chapter you were reading carry on — context plus this dictionary will cover most of the ground between them.

## Sources & further reading

- NIST Computer Security Resource Center (CSRC) Glossary — the reference glossary for United States federal security terminology, at csrc.nist.gov/glossary.
- NIST SP 800-63 (Digital Identity Guidelines) — the primary source for authentication, identity proofing, and federation terminology.
- RFC 4949, *Internet Security Glossary, Version 2* — the IETF's careful, argument-settling definitions for internet security terms.
- MITRE ATT&CK® — the tactics and techniques knowledge base at attack.mitre.org, source for the TTP vocabulary used across the defensive cluster.
- The CVE Program (cve.org) and FIRST's CVSS specification (first.org/cvss) — the primary sources for vulnerability identification and scoring.
- OWASP (owasp.org) — glossaries and cheat sheets for web and API security terminology, maintained by the practitioner community.
- IETF RFCs 9110 (HTTP Semantics) and 8446 (TLS 1.3) — the protocol definitions behind the web-basics cluster.
- ISO/IEC 27000 — the vocabulary standard for information security management systems, source of the governance cluster's core distinctions.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
