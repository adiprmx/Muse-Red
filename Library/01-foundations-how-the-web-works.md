# How the Web Works

*You are here: Library (trunk) — back to the [Library front door](README.md)*
**Level:** <kbd>Start here</kbd> — written for a reader with no security background at all.

```mermaid
flowchart LR
    A["Library"]
    B["Trunk: the opening chapters"]
    C["Chapter 01: How the Web Works"]
    A --> B
    B --> C
```

This chapter explains what actually happens, step by step, in the few seconds between you typing an address into a browser and a page appearing on your screen. It is written for someone who uses the web every day but has never been shown what is under the floorboards. By the end you will be able to follow one ordinary request — opening a shop's page, say — through every machine it touches, and you will understand why each of those machines is also a place where things can go wrong. That second part matters: almost everything in the security chapters of this Library happens somewhere along the journey this chapter describes, so this is the map the rest of the book hangs on.

**Before you start:** Nothing. If you can use a computer and a web browser, you have everything you need. A few optional commands appear along the way; they are safe to run on your own machine and are explained before they appear.

**Where this leads:** The next trunk chapter, [Networks, Systems, and Identity](02-foundations-networks-systems-and-identity.md), explains the ground this journey runs on. After that, the web branch of the Library builds directly on this chapter, and the hands-on web skills in [`Arsenal/web/`](../Arsenal/web/) assume you know everything taught here.

> [!NOTE]
> **At a glance:** One press of Enter sets off a chain: DNS finds the computer, TCP opens the road, and HTTP carries the letter.
> Cookies fake memory on a protocol that forgets everything, and TLS seals the conversation against readers in the middle.
> Every hop trusts something the previous hop said — and that trust, hop by hop, is where the attack surface lives.

## Start where you stand: the web feels instant

> **The big idea:** One press of Enter sets off a chain of separate jobs done by separate machines — and every step involves at least one machine trusting something another machine told it.

You type `www.example-shop.com`, press <kbd>Enter</kbd>, and a page appears. It feels like one action, the way flipping a light switch feels like one action. But just as the switch hides wiring, a power station, and a grid, that one press of Enter sets off a chain of separate jobs done by separate machines, most of them owned by different organisations, in different buildings, sometimes in different countries.

Here is the whole chain in one breath, before we slow it down:

1. Your browser works out **which computer** in the world holds that site.
2. It **opens a connection** to that computer.
3. It **asks** for the page, in a precisely formatted written request.
4. Somewhere, a program on the other end **builds the answer**, often by asking a database for the facts.
5. The answer travels back, and your browser **assembles** it into the page you see — usually fetching dozens more pieces (pictures, styles, scripts) the same way.

Every step uses a different set of rules, and every step involves at least one machine trusting something another machine told it. Security work, in large part, is the study of what happens when that trust is misplaced. Keep that sentence in mind; we will return to it at every hop.

> [!NOTE]
> One honest simplification, flagged now: this chapter describes the most common shape of the modern web. Real sites vary — some skip steps, some add more — but the shape below is the one to learn first, because the variations are variations *of it*.

## The browser: much more than a window

> **The big idea:** The browser is not a passive screen: it fetches, stores, guards, and runs programs written by other people.

Most people picture a browser as a kind of television screen for the internet: it shows you what is "on" a website. That picture is wrong in a way that matters.

A browser is better pictured as a small, very busy office that you employ. When you give it an address, it does at least five different jobs:

- **It finds addresses.** It asks the internet's directory system (DNS, explained below) which computer a name like `www.example-shop.com` belongs to.
- **It makes phone calls.** It opens connections to those computers and carries on written conversations with them, following strict rules (HTTP, explained below).
- **It keeps your secrets.** It stores passwords you ask it to save, small notes from websites called cookies, and a private store of files from sites you have visited.
- **It runs other people's programs.** Modern pages arrive partly as instructions — code, mostly in a language called JavaScript — and your browser *executes* that code on your machine. The page you see is often built inside your browser, by the site's code, using ingredients the site sent.
- **It stands guard.** Because it runs strangers' code next to your banking tab, the browser enforces strict separation rules between sites, which we will meet later in this chapter.

> [!IMPORTANT]
> Why does this matter for security? Because the browser is not a passive screen. It is a program that fetches, stores, and runs things — and anything that fetches, stores, and runs things can be fed the wrong thing, asked to store the wrong thing, or tricked into running the wrong thing. When later chapters talk about attacks "in the browser," this is the office they mean.

A second consequence: when something on a page behaves strangely, "the website did it" is often only half the story. The site sent ingredients and instructions; your browser did the cooking. Security people learn to ask, for every problem: *which side did this — the sender, or my own machine?*

```diff
- The browser is a passive screen that shows what is on a website
+ The browser fetches, stores, guards, and runs programs — it builds the page live, from parts delivered by many parties
```

## What a page is actually made of

> **The big idea:** Your browser is not showing you a page — it is building one, live, from parts delivered by many parties, some of which are programs.

One more piece of the browser's job deserves its own moment, because it explains why "loading a page" is never one request. The first answer a browser receives — the HTML — is best understood as a *parts list with assembly instructions*, not as the finished page. In it, the browser finds references like:

- "Fetch this **image** and place it here."
- "Fetch this **stylesheet** — a file of appearance rules (colours, sizes, layout) — and apply it to everything."
- "Fetch this **script** — a program — and run it now."
- "Fetch this **font** and use it for the headings."

Each reference is another URL, and each is fetched by exactly the machinery this chapter describes: DNS if needed, a connection, a request, a response. A single visible page easily costs thirty to a hundred requests. Three consequences follow.

First, **a page is a crowd, not a document** — its pieces can come from many different hosts: the shop's own machines, the CDN, a separate image service, a fonts service, an advertising network, an analytics company. Your browser assembles them all into one seamless surface, and *you cannot tell by looking* which piece came from whom. The browser can tell, and its security rules are built on that knowledge.

Second, **the script piece is code that runs on your machine.** A script can rewrite the page as you watch, watch what you type into the page, fetch more data, and send data back — all within the powers the browser grants it. This is by design; the modern web is applications, not documents. It also means the question "do I trust this page?" is partly the question "do I trust every script this page chose to include?" — including scripts the site's author included from third parties and may never have read.

Third, **the assembly rules are a security boundary.** Because pieces from many origins are combined into one page, the browser must decide what each piece is allowed to see and touch. The core law — code from one origin may not simply read another origin's pages and data inside your browser — is called the **<mark>same-origin policy</mark>**, and a surprising share of web security is either enforcing it, working around it deliberately (with permission mechanisms you will meet later), or exploiting the places where a site accidentally exempted itself from it.

> Keep the image: your browser is not showing you a page. It is *building* one, live, from parts delivered by many parties, some of which are programs. Everything in the web branch follows from that.

## The address itself: reading a URL

> **The big idea:** A URL is not a place but a set of instructions: use these rules, go to this host, knock on this door, ask for this path.

The address you type is called a **<mark>URL</mark>** (Uniform Resource Locator — in plain words, the full address of one specific thing on the web). It repays a slow look, because every part of it is used by a different machine along the way. Take this one apart:

```
https://www.example-shop.com:443/products/shoes?colour=red#reviews
```

- **`https`** — the *scheme*: which set of conversation rules to use, and whether the conversation is protected by encryption. `http` is the plain version; `https` is the protected one. This distinction gets its own section below.
- **`www.example-shop.com`** — the *host*: the name of the computer (or family of computers) you want. Names are for humans; computers will translate this into numbers shortly.
- **`:443`** — the *port*: which "door" on that computer to knock on. This part is usually invisible because each scheme has a customary door — 443 for `https`, 80 for `http` — and the browser fills it in silently.
- **`/products/shoes`** — the *path*: which thing on that computer you are asking for, like a file path or a shelf location.
- **`?colour=red`** — the *query string*: extra information you hand to the site along with the request ("show me the red ones"). Everything after the `?` is data the *site* gets to see and act on.
- **`#reviews`** — the *fragment*: a note for your browser only ("scroll to the reviews section"). Fragments are never sent to the site — your browser keeps them to itself. Remember this; it is a small fact with real security consequences later in the Library, because data placed after a `#` behaves very differently from data placed before it.

Notice what the URL really is: not a place, but a set of instructions. *Use these rules, go to this host, knock on this door, ask for this path, and tell them this extra information.* A great deal of web security comes down to who got to write each part of those instructions — you, the site, or a third party who slipped something in.

## Finding the computer: DNS, the internet's directory

> **The big idea:** DNS is a chain of directories whose answers your computer believes — and caches.

Computers on the internet are reached by numbers called **<mark>IP addresses</mark>** (Internet Protocol addresses — think of them as phone numbers for machines). An address looks like `93.184.216.34` (the older style, IPv4) or a longer string of numbers and letters separated by colons (the newer style, IPv6). Humans are bad at remembering numbers and good at remembering names, so the internet keeps a directory that translates names into numbers. That directory system is called **<mark>DNS</mark>** — the Domain Name System.

An everyday analogy: DNS is the contacts app in your phone. You tap "Mum"; the phone looks up the number; the call goes to the number, not the name. If someone quietly changed the number stored under "Mum," you would call a stranger while your screen still said "Mum." Hold on to that analogy — it is almost exactly how a real class of attacks works.

### From question to answer, step by step

When your browser needs the number for `www.example-shop.com`, this is what happens:

1. **Your browser checks its own notebook first.** If it looked this name up a minute ago, it remembers the answer for a while and skips the whole process. Websites' files already on your machine can also carry hints.
2. **Your computer's operating system checks its notebook next.** Your computer (Windows, macOS, Linux, your phone's system) keeps a shared cache of recent answers, plus one small hand-written file of permanent entries.
3. **Your computer asks a resolver.** A <mark>resolver</mark> is a directory-assistance service, usually run by your internet provider or by a company whose resolver you (or your router) chose. Your computer sends it the question: "What number belongs to `www.example-shop.com`?"
4. **The resolver does the legwork.** If it does not already know, it asks a chain of increasingly specific directories. First, one of the world's **root** servers — the top of the directory — which does not know the answer but knows who keeps the list for `.com`. Then that `.com` directory, which knows who keeps the list for `example-shop.com`. Then the shop's own directory server, which finally gives the actual number.
5. **The answer travels back, with an expiry time.** Each answer carries a **TTL** (time to live — how many seconds the answer may be kept before asking again). Your resolver and your computer cache the answer for that long, which is why the full legwork happens only occasionally.

Two things to notice. First, DNS is a *chain of people telling you things*. Your computer believes the answer it receives. Second, the classic form of DNS asks its questions in plain, readable text — anyone positioned to watch the traffic can see which names you are looking up, and anyone positioned to interfere can try to answer faster than the real directory with a number of their choosing. Newer protected forms of DNS exist (they wrap the question in encryption, under names like DNS over HTTPS), and browsers increasingly use them, but the plain form is still widespread. Later chapters on network attacks return to both the watching and the interfering.

```mermaid
flowchart TD
    A["Browser cache: check the notebook first"]
    B["Operating system cache"]
    C["Resolver: directory assistance"]
    D["Root servers: who keeps the dot-com list"]
    E["Dot-com directory: who keeps the shop name"]
    F["Shop directory server: the actual number"]
    G["Answer returns with a TTL"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

### The names themselves: layered, and rented

A domain name is also worth reading right to left, the way the directory itself reads it. In `www.example-shop.com`:

- **`.com`** is the **top-level domain** (TLD) — one of a fixed set of endings (`.com`, `.org`, country endings like `.de` or `.id`, and hundreds of newer ones), each kept by a registry organisation.
- **`example-shop`** is the name the shop actually chose and **rents** — domains are not bought outright but registered for a period of years through a company called a *registrar*, and they lapse if not renewed. A lapsed domain can be registered by someone else, name, reputation, and incoming links included — which is why expired domains are a security topic and not merely an administrative one.
- **`www`** is a **subdomain** — a subdivision the shop's own directory can create freely and in any number (`mail.example-shop.com`, `api.example-shop.com`, `blog.example-shop.com`), each potentially pointing at entirely different machines run by entirely different providers.

This layered structure explains the resolver's walk earlier: the root knows the TLDs, the TLD knows the registered names, and the name's own directory knows its subdomains. It also explains a everyday observation: two addresses that look like siblings — `example-shop.com` and `example-shop.com.evil-example.net` — may be total strangers. In the second, the registered name is `evil-example.net`, and everything before it is that stranger's own subdomain, dressed to be misread at a glance. Reading addresses right-to-left, from the ending to the registered name, is a small skill with an outsized protective value, and later chapters on deception assume you have it.

### Trying it yourself

On your own computer, you can ask the directory directly. `dig` is a standard DNS question tool on macOS and Linux (Windows readers can use `nslookup` instead, shown second):

```bash
dig www.example.com
```

Part of the output is an `ANSWER SECTION` listing the numbers currently published for that name — proof, on your own screen, that a name is just a label the directory attaches to numbers, and that the numbers can differ from one day or one network to the next. The Windows equivalent:

```bat
nslookup www.example.com
```

Neither command changes anything; both simply ask the same question your browser asks silently many times a day.

## Getting there: roads, lorries, and doors

> **The big idea:** Everything travels in pieces: TCP is the careful courier that reassembles them in order, UDP is the postcard that trades reliability for speed, and ports decide which program receives each packet.

Knowing the number is not the same as having a conversation. Three more ideas carry your request across the world, and each has a plain-English core.

### Packets: everything travels in pieces

Nothing crosses the internet in one piece. Your request — and the page coming back — is chopped into small parcels called **<mark>packets</mark>**, each labelled with where it came from and where it is going, like pages of a long letter posted in separate numbered envelopes. The parcels may take different routes and arrive out of order. Something at each end must therefore handle reassembly and missing pages, which is exactly the split between the next two ideas.

### TCP and UDP: the careful courier and the postcard

**<mark>TCP</mark>** (Transmission Control Protocol) is the careful courier. Before any real data moves, the two machines formally greet each other and agree to talk — a short opening exchange engineers call the *handshake*. After that, TCP numbers every parcel, the receiver confirms each arrival, missing parcels are sent again, and everything is handed to the waiting program in the correct order. If TCP is doing its job, the program at each end can pretend it has a private, reliable pipe, even though underneath, parcels are being flung across a chaotic network. The cost of this care is extra messages and extra waiting. Almost everything in this chapter — web pages, email, file transfers — rides on TCP because correctness matters more than shaving milliseconds.

**<mark>UDP</mark>** (User Datagram Protocol) is the postcard. You write the address, drop it in the box, and that is the end of your involvement: no greeting, no confirmation, no re-sending, no promise about order. Most postcards arrive; some do not; nobody tells you either way. That sounds worse, and for a web page it would be. But for live voice and video, a late parcel is a useless parcel — there is no point re-sending a syllable from three seconds ago — so those applications happily trade reliability for speed. DNS questions traditionally ride on UDP for the same reason: the question is tiny, and if no answer comes back, asking again is cheap.

The security-relevant difference: a TCP conversation has a formal opening that both sides participate in, which makes it harder for a third party to convincingly pretend to be one of the ends. A UDP exchange has no such ceremony, so pretending is easier and the applications built on UDP must add their own checks when it matters.

| | TCP — the careful courier | UDP — the postcard |
|---|---|---|
| Opening | A formal handshake before any real data moves | No greeting at all |
| Delivery | Every parcel confirmed; missing parcels are sent again | No confirmation and no re-sending |
| Order | Handed to the program in the correct order | No promise about order |
| Suited to | Web pages, email, file transfers — correctness first | Live voice and video, and tiny DNS questions — speed first |

### Ports: doors on the machine

One computer offers many services at once: it might serve web pages, accept email, and allow remote administration, all at the same IP address. **Ports** separate these. A port is a numbered door — a value from 0 to 65535 written into every packet — that says which program inside the machine this parcel is for. Parcel for port 443 goes to the web program; parcel for port 25 goes to the mail program; parcel for a door nobody is listening on gets refused.

Some doors have customary tenants, worth knowing by sight:

| Port | Customary service |
|------|-------------------|
| 80   | Web, unencrypted (HTTP) |
| 443  | Web, encrypted (HTTPS) |
| 53   | DNS |
| 25   | Email transfer between mail servers |
| 22   | Secure remote administration (SSH) |

"Customary" is the right word: a port is only a number, and any program can listen on any door its owner permits. A web server can run on port 8080 (a common alternative), and — the security-relevant flip side — something that is *not* a web service can be hiding behind port 443. Port numbers are claims, not proof. When security people "scan ports," they are knocking on doors to build a list of what a machine *says* it offers — the starting inventory for everything else.

## The conversation itself: HTTP

> **The big idea:** HTTP is a strict letter format — and it is stateless: each request is handled as if the two machines had never met.

Now the two machines can talk. The web's conversation rules are called **<mark>HTTP</mark>** (HyperText Transfer Protocol). Strip away the jargon and HTTP is a strict letter format: one side writes a request in an agreed layout, the other side writes a response in an agreed layout, and then — this is the part beginners find surprising — the conversation is, by the rules, *over*. HTTP is **<mark>stateless</mark>**: each request is handled as if it were the first time the two machines had ever met. The web feels continuous only because both sides work hard to fake memory, which we will get to shortly.

### Anatomy of a request

Here is a real request, of the kind your browser sends constantly, annotated line by line:

```http
GET /products/shoes?colour=red HTTP/1.1
Host: www.example-shop.com
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)
Accept: text/html
Cookie: session=9f2ka71hd

```

- **The first line** is the request in miniature: the *method* (`GET` — "give me"), the *path and query* (what, exactly, is being asked for), and the *version* of the rules in use.
- **The lines after it are headers**: labelled pieces of extra information, one per line, in the form `Name: value`. The `Host` header repeats which site the request is for — essential, because one machine often hosts many sites behind one IP address, and this header is how it knows which one you mean. `User-Agent` announces what kind of browser is asking. `Accept` says which formats the browser can handle.
- **A blank line** marks the end of the headers.
- **After the blank line comes the body**, if there is one. A `GET` usually has no body — everything it needs is in the address. Requests that *send* substantial data carry it here.

### Methods: the verbs of the web

The method is the request's verb, and it declares the *intent*:

- **GET** — fetch something. By the rules, a GET should change nothing on the server; it is a question, not an instruction. (Sites occasionally break this rule, with consequences later chapters enjoy.)
- **POST** — submit something for the server to act on: a form, a login, an order, an upload. POSTs are expected to change things.
- **PUT** and **PATCH** — place or modify a specific item ("store this as my profile," "change just my display name").
- **DELETE** — remove a specific item.
- **HEAD** — "send me only the headers of your answer, not the body" — a way to check on something cheaply.
- **OPTIONS** — "what am I allowed to do here?" — mostly used by browsers automatically, before certain cross-site requests.

Why a security reader should care: the verb is part of the request's meaning, and systems frequently protect the "serious" verbs while forgetting that a careless GET can be made to do serious things, or that a server might accept a verb nobody on the team remembered it accepted.

### Anatomy of a response

The server answers in the same letter format:

```http
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 4821
Set-Cookie: session=9f2ka71hd; HttpOnly; Secure
Cache-Control: private, max-age=0

<!doctype html>
<html>…the page itself…</html>
```

- **The first line** carries the **status code** — a three-digit verdict on how the request went — followed by a short human-readable phrase.
- **Headers** follow: `Content-Type` declares what kind of thing the body is (a web page, an image, structured data), `Content-Length` its size, and others we will meet below.
- **A blank line, then the body**: the actual content — in this case the page's HTML, the skeleton document your browser will assemble into what you see.

### Status codes: the five families

Status codes come in families, by their first digit. Learn the families and you can read any code's gist on sight:

- **1xx — "Wait, more coming."** Provisional replies; a browser handles these invisibly.
- **2xx — Success.** `200 OK` is the everyday one. `201 Created` means the request made something new. `204 No Content` means "done, and there is nothing to show you."
- **3xx — "It's over there."** Redirections. `301` says "moved permanently — update your records," `302` and `307` say "go there for now," and the browser follows automatically, issuing a fresh request to the new address. Notice the security seed inside this convenience: a redirect means *someone told your browser to go somewhere else, and it obeyed*. Who is allowed to give that instruction, and where they may send you, becomes a whole topic later.
- **4xx — "You asked wrongly"** (as far as the server is concerned). `400` malformed request; `401` "who are you? — identify yourself"; `403` "I know who you are, and you are not allowed"; `404` "no such thing here." The difference between 401 and 403 is worth keeping: one is about *identity*, the other about *permission* — a distinction the next chapter builds into a foundation.
- **5xx — "We broke."** The request looked fine but the server failed: `500` a general internal error, `502` "I asked the machine behind me and got nonsense," `503` "overloaded or down for maintenance."

A professional habit worth forming now: when a page misbehaves, the status code is the first fact to collect, because it tells you which side of the conversation the problem is claimed to be on.

### A worked example: submitting a form

Reading a GET is one thing; most of the interesting web runs on POST, so let us watch one. Imagine the shop's login form: you type an email address and a password and press the button. The browser builds a request like this:

```http
POST /login HTTP/1.1
Host: www.example-shop.com
Content-Type: application/x-www-form-urlencoded
Content-Length: 47
Cookie: visited=1

email=reader%40example.com&password=hunter2
```

Several new things appear, and each teaches something:

- **The method is POST** because this request *does* something: it asks the server to check credentials and start a session. It is not merely fetching.
- **`Content-Type` describes the body**, just as it did in the response earlier. The value `application/x-www-form-urlencoded` is the classic form format: pairs of `name=value` joined by `&`, with awkward characters rewritten — the `@` in the email address has become `%40`, a scheme called *percent-encoding*, because some characters have special jobs in addresses and formats and must be disguised when they are merely data. (This disguising-and-undisguising of characters, called *encoding*, returns again and again in web security: systems that decode one time too few, or one time too many, misread what they were given.)
- **`Content-Length` counts the body in bytes**, so the server knows where this request ends and the next begins. Two machines agreeing on where a message ends sounds trivial until it is not — hold that thought for the attack-surface section.
- **The body carries the actual data.** Notice the password travels in the body, not in the address. That placement matters: addresses get written down in server logs, browser histories, and the records of intermediaries, while bodies are handled more carefully. Putting secrets in a URL is a classic beginner mistake by *site builders*, and one you now know enough to spot.
- **The response to a successful login** typically does three things at once: a `3xx` status sending the browser to the account page, a `Set-Cookie` issuing the session ticket, and — behind the scenes — a new entry in the server's session ledger. Login, in other words, is not a special kind of magic. It is an ordinary exchange whose side effect is a ticket.

### The header field guide

Headers are where much of the web's real negotiation happens, and later chapters will name individual headers as if they were old friends. Here is the acquaintance made properly. Request headers — things the browser tells the server:

- **`Host`** — which site on this machine the request is for. Mandatory, and load-bearing, as you have seen.
- **`User-Agent`** — what the browser claims to be. Servers use it to tailor responses; it is a claim, typed by the sender, and can say anything.
- **`Accept`** — which content formats the browser can handle, so the server can choose a suitable one.
- **`Accept-Language`** — the reader's preferred languages, used to pick a language for the page.
- **`Referer`** — the address of the page that *led* to this request. (The misspelling is historical and permanent: the specification misspelt "referrer" and the world kept it.) Useful to sites, sensitive for users, because it reveals where you came from.
- **`Cookie`** — the stored notes for this site, attached automatically.
- **`Authorization`** — credentials presented directly with the request, in schemes later chapters examine closely.
- **`Content-Type`** and **`Content-Length`** — on requests with bodies, what the body is and how long it runs.

Response headers — things the server tells the browser:

- **`Content-Type`** — what the body is. The browser decides how to treat the answer largely from this label, which is why a wrong label is dangerous: content the server thought of as a harmless text file may be treated by the browser as a program or a page.
- **`Content-Length`** — the body's size in bytes.
- **`Set-Cookie`** — "store this note and present it on future visits," with the fine-print flags from the cookie section.
- **`Location`** — with a `3xx` status, the address the browser should go to next.
- **`Cache-Control`** — how long, and under what conditions, this answer may be kept and reused — the subject of the caching section below.
- **`Strict-Transport-Security`** — "for the next *N* seconds, never speak to me in plain HTTP at all; upgrade every request to HTTPS automatically." A small header that quietly retires a whole class of downgrade mistakes.
- **`Content-Security-Policy`** — a set of instructions from the site restricting what its own pages may load and run. You will meet this again as one of the browser's main defensive instruments.
- **`X-Content-Type-Options: nosniff`** — "believe my `Content-Type` label; do not second-guess the body's true nature." Its existence tells you that browsers, left to themselves, sometimes *do* second-guess — with exploitable results.

You are not expected to memorise this list. You are expected to recognise, from now on, that headers are *instructions and claims exchanged between machines*, written by software, believed by software — and that believing is always the interesting step.

### Seeing it with your own eyes

You do not have to take any of this on faith. `curl` is a command-line tool, present on macOS, Linux, and modern Windows, that makes HTTP requests and — with the right switches — *shows you the letters*. This command fetches a page from a site you are allowed to visit and prints both sides of the conversation:

```bash
curl -v https://example.com/
```

Lines beginning with `>` are what curl sent (your request, headers and all); lines beginning with `<` are what came back (the status line and response headers); the page itself follows. Run it and match what you see against the anatomy above — the request line, the `Host` header, the blank line, the `200`. A shorter version that asks for headers only:

```bash
curl -I https://example.com/
```

> [!TIP]
> That uses the `HEAD` method from the list above, which is why the answer has headers and no page body. These two commands are the microscope much of the web branch of this Library is built around: before believing any claim about what a server does, you can watch it do it.

For readers who cannot run it just now, here is the shape of what `curl -v` prints, trimmed and annotated. Your numbers and dates will differ; the structure will not:

```text
* Trying 93.184.216.34:443...            ← the DNS answer, and the door chosen
* Connected to example.com port 443      ← the TCP conversation is open
* SSL connection using TLSv1.3            ← the sealed envelope is in place
> GET / HTTP/1.1                          ← your request line: verb, path, version
> Host: example.com                       ← the site you mean, on this shared machine
> User-Agent: curl/8.x                    ← curl honestly names itself
> Accept: */*                             ← "any format will do"
>                                         ← the blank line: headers over
< HTTP/1.1 200 OK                         ← the verdict: success
< Content-Type: text/html; charset=utf-8  ← the body is a page
< Content-Length: 1256                    ← …of this many bytes
<                                         ← the blank line again
<!doctype html> …                         ← and then the body itself
```

Read it once more with fresh eyes and notice what you now possess: you can *see* the exact moment the directory's answer is used, the exact door knocked on, the exact envelope agreed, the exact letter sent and the exact verdict returned. Most people use the web for decades without ever seeing this. Security work begins with refusing to work blind when the curtains can be opened this easily.

## Memory on a forgetful protocol: cookies and sessions

> **The big idea:** Whoever presents the ticket is treated as its owner — the cookie value is, in effect, your logged-in identity while it lasts.

HTTP forgets everything between requests. Yet you log in to a shop once and stay logged in across fifty pages. Something must be carrying your identity from request to request, and that something is the **<mark>cookie</mark>**.

A cookie is a small name-and-value note. The server hands it to your browser in a `Set-Cookie` response header — you saw one in the response above: `Set-Cookie: session=9f2ka71hd; …`. Your browser stores it, and from then on, every request to that site automatically includes the note in a `Cookie` header. The server reads the note, recognises it, and treats the request as coming from *you, still logged in*.

Think of a cloakroom ticket. You hand over your coat (log in) once; the attendant gives you a ticket (the cookie); every later interaction, you just show the ticket. The attendant's ledger — the list matching ticket numbers to coats — lives on the server's side. That ledger entry is the **<mark>session</mark>**: the server's memory of who you are, what is in your basket, and what you are allowed to do, all filed under the random-looking value on your ticket.

Three consequences follow, and each becomes a chapter later in this Library:

1. **Whoever presents the ticket is treated as its owner.** The server cannot see your face; it sees the ticket. So the cookie's value *is*, in effect, your logged-in identity while it lasts — which is why stealing cookies is a real attack and why the value is a long random string rather than something guessable like your username.
2. **The ticket's fine print matters.** The extra words after the value in `Set-Cookie` are instructions to the browser about handling: `HttpOnly` means "scripts on the page may not read this note" (so a rogue script cannot steal it), `Secure` means "only send this over encrypted connections," and `SameSite` limits when the note is attached to requests that arrive from other sites. These small flags are load-bearing security decisions, set (or forgotten) by whoever wrote the site.
3. **Sessions end by decision, not by physics.** Logging out tells the server to tear up the ledger entry. If it does not — if the ticket keeps working after "logout," or works forever — the window for misuse stays open. Session lifetime is a policy, written in code, and policies written carelessly fail quietly.

> [!TIP]
> Not all cookies are session tickets. Sites also use them to remember preferences and, notoriously, to track your visits for advertising. The mechanics are identical; the purpose differs. What matters here is the mechanic: *the browser automatically attaches stored notes to requests, without asking you each time.* That helpfulness is the engine of the logged-in web — and, when requests can be triggered by other sites, a hazard that later chapters examine closely.

```diff
- HTTP remembers you between requests
+ HTTP is stateless and forgets everything — cookies and the server-side session fake the memory
```

## Why it is built this way: three eras in five minutes

> **The big idea:** Each layer in the journey is the scar of the web outgrowing its previous shape — documents, then applications, then scale.

The journey above can look over-engineered. Why not one computer holding finished pages? Because the web outgrew that picture three times, and each layer in the journey is the scar of one outgrowing:

**The era of documents.** The earliest web really was finished pages: files on a computer, fetched and displayed. The machinery of that era — addresses, HTTP, the browser — was designed for public documents among trusting academics. Almost every assumption from this era that survives (requests believed at face value, identity as an afterthought, a directory that answers in plain text) is an assumption the modern web has had to retrofit defences around.

**The era of applications.** Shops, banks, and social networks turned pages into programs: content generated per visitor, from databases, behind logins. This era added the application server, the database as the centre of value, the session ticket — and the discovery that a request is not a document order but an *instruction a stranger gets to phrase*, which is the seed of most application vulnerabilities.

**The era of scale.** Popular services began receiving more requests than any one machine, or any one continent, could serve. This era added the CDN, the load balancer, and fleets of identical application servers — and with them, the subtle failure mode of *machines disagreeing* about a request, because now several programs handle each request where one did before.

Hold this history and the modern stack stops looking arbitrary: each hop exists because the previous shape broke under real load, and each hop's security problems are the price of the fix. The Library's web branch is, in large part, a tour of these three eras' assumptions colliding.

## Caching: the web's memory for things that do not change

> **The big idea:** A cache is a memory, and every memory raises the question: for whom was this remembered?

One more mechanism deserves a place in the core picture, because it explains both the web's speed and a surprising family of its mistakes. Fetching is expensive — in time, in distance, in load on the shop's machines — so the web remembers answers wherever it can. This is **<mark>caching</mark>**, and you have already met three of its homes without the word being stressed:

- **Your browser** keeps copies of ingredients it has fetched — images, scripts, styles — and reuses them on your next visit instead of asking again.
- **The CDN edge** keeps copies near whole cities of visitors, answering from the neighbourhood instead of the origin.
- **Intermediaries and the server itself** may keep copies of whole responses for repeated identical requests.

What decides whether a copy may be kept, and for how long, and shown to whom? Mostly the `Cache-Control` header on the response, written by the site. "This product photo may be kept for a day, by anyone" is a sensible instruction. "This customer's account page may be kept and reused" would be a catastrophe — the next visitor might be handed *your* page out of the cache — so personal responses are marked `private` or `no-store`, and the marking is, once again, a human-written policy that software believes.

> [!IMPORTANT]
> The principle to carry forward: **a cache is a memory, and every memory raises the question "for whom was this remembered?"** When the answer to that question is implemented carelessly — a private response stored in a shared memory, a shared memory keyed too loosely on the address — one person's data can be served to another without any machine being "broken" in the conventional sense. The machines did exactly what they were told. The telling was wrong.

## The locked envelope: HTTPS and TLS

> **The big idea:** Encryption answers whether anyone in the middle can read or alter the conversation — never whether you should trust the party at the far end.

Plain HTTP is written on postcards. Every machine that helps carry your request — and there are many, as the next section shows — can read it, and a sufficiently positioned carrier could alter it. That was tolerable for a web of public documents. It is intolerable for a web of passwords and payments, so the web grew a locked envelope: **<mark>HTTPS</mark>**, which is simply HTTP carried inside a protective layer called **TLS** (Transport Layer Security).

### What the handshake actually accomplishes

When your browser connects to an `https` address, before any page data moves, the two ends perform the TLS opening ceremony. In plain terms, it achieves three things:

1. **Introductions with proof.** The server presents a **<mark>certificate</mark>** — a digital identity document stating "this key belongs to `www.example-shop.com`," signed by a **certificate authority**, one of a set of organisations your browser is configured to trust as identity-checkers. Your browser verifies the signature and checks that the name on the document matches the site you asked for. If the paperwork fails, you get the famous browser warning page — which is the system *working*, and should never be clicked through casually.
2. **Agreeing a shared secret in public.** Through a mathematical exchange (the details are honestly beyond this chapter, and nothing later depends on them), browser and server end up holding the same secret key, even though everything they said to each other during the exchange could be overheard. It feels like a magic trick; it is well-tested mathematics, and it is the reason the rest of the conversation can be private.
3. **Sealing the conversation.** From then on, everything — the request, the cookies riding in it, the page coming back — is encrypted with that secret: scrambled so that carriers in the middle see only noise, and sealed so that tampering with the contents in transit is detectable and causes the connection to fail rather than quietly deliver altered data.

You can inspect a real certificate from your own machine, against a site you are visiting, with:

```bash
openssl s_client -connect example.com:443 -servername example.com
```

The output shows the certificate the server presented — who it was issued to, who issued it, and the dates between which it is valid — followed by details of the encrypted connection that was established. (Press <kbd>Ctrl</kbd>+<kbd>C</kbd> to leave.) Nothing is modified; this is the same opening ceremony your browser performs, with the curtains open.

### The handshake, slowed down

Because the ceremony is invisible in daily use, it is worth narrating once at walking pace. Your browser has just opened a TCP connection to port 443 and now says, in effect:

1. **"Hello — here is what I can speak."** The browser lists the TLS versions and encryption methods it supports, and includes a random number and the name of the site it wants (the name is included so that a machine hosting many sites knows which certificate to present — this is also the part an observer can see, which is why *which site* you visit is not hidden by TLS).
2. **"Hello — we will speak this."** The server chooses from the browser's list, sends its own random number, and presents its certificate: the identity document from the previous section.
3. **The browser checks the paperwork.** Is the signature genuine, from an authority it trusts? Does the name match? Is the document within its valid dates? Any failure here stops everything and produces the warning page — this is the one moment where the system asks a human to judge, which is why attackers work so hard to train humans to click past it.
4. **Both sides derive the same secret.** Using the exchanged material and the mathematics mentioned earlier, each side independently computes identical session keys. The keys themselves never cross the wire.
5. **Sealed conversation begins.** The HTTP request — the letter from earlier sections — is now written *inside* the envelope. From outside, the connection is an opaque stream; from inside, it is exactly the plain HTTP you have already learned. That layering is worth pausing on: HTTPS did not replace HTTP. It *wrapped* it, which is why everything else in this chapter remains true under the padlock.

### What TLS protects — and what it does not

Precision here prevents years of confusion, so let us be exact.

**<mark>TLS</mark> protects the conversation in transit.** A network observer between you and the site cannot read your password as it travels, cannot read the pages you receive, and cannot undetectably rewrite them. It also gives you reasonable assurance that the machine you reached holds a certificate for the name you typed — that you are talking to *a* holder of that name's paperwork, not to a random interloper on the path.

**TLS does not make the site itself trustworthy.** A fraudulent site can obtain a perfectly valid certificate for its own name — the certificate proves control of a name, not honesty — which is why the padlock icon means "this conversation is private," never "this site is safe." TLS also does not protect data *before* it is sent or *after* it arrives: a malicious page is delivered to your browser with the same faithful encryption as a good one, and information you type into a page can be sent by that page's code wherever its author wishes — over a perfectly valid encrypted connection. It does not hide *which site* you are visiting from a network observer (the name is revealed during setup, and the address you connect to is visible by design), though it does hide which page on that site you read and what you did there. And it does nothing at all about the server's own behaviour: the shop at the far end still receives your details in plain form, because it must, in order to serve you. What it does with them is a matter of its code and its character, not of TLS.

> [!WARNING]
> Hold this shape: **encryption answers "can anyone in the middle read or alter this?" It never answers "should I trust the party at the far end?"** Confusing those two questions is one of the most common beginner errors, and a profitable one for fraudsters.

```mermaid
flowchart TD
    A["Your device and browser"]
    B["DNS"]
    C["CDN edge"]
    D["Front door: reverse proxy and load balancer"]
    E["Application server"]
    F["Database"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## One request, end to end: the full journey

> **The big idea:** The entire edifice works because each trust is usually warranted — security is what happens at the seams where it is not.

Time to assemble everything. You are on your phone, on your home Wi-Fi, and you tap a link to `https://www.example-shop.com/products/shoes?colour=red`. Here is the journey, hop by hop. (The shop is invented; the journey is the standard one.)

**Hop 0 — your device and browser.** The browser reads the URL: scheme `https`, host `www.example-shop.com`, port 443 by custom, path `/products/shoes`, query `colour=red`. It checks its memory for a recent DNS answer and for a saved cookie for this shop. Suppose it finds the cookie — you are still logged in from yesterday.

**Hop 1 — DNS.** No fresh answer is cached, so your phone asks its resolver. The resolver walks the directory chain described earlier and returns an IP address — say `203.0.113.40` — with a TTL of five minutes. Note: this address is probably not the shop's computer. Read on.

**Hop 2 — your home network and provider.** Your phone hands packets to your router, which hands them to your internet provider's network, which hands them onward across other networks, each choosing the next hop by the destination address, the way postal sorting offices forward a letter by its postcode without caring about its contents. Under plain HTTP these carriers could read everything; because this is HTTPS, once the sealed conversation starts they see an encrypted stream to an address, and little more.

**Hop 3 — the CDN edge.** The address DNS gave you belongs to a **<mark>CDN</mark>** — a content delivery network, a company whose business is keeping copies of popular sites' content in many cities, so your request lands at a machine physically near you instead of crossing an ocean. The CDN's **edge server** receives your connection and performs the TLS ceremony with your browser — it holds a certificate for the shop's name, because the shop authorised it to. If the thing you asked for is a static ingredient (a product photo, a style file), the edge server may answer from its own copy on the spot, and the journey ends early. But you asked for a page that depends on *you* — your login, your currency, today's stock — so the edge passes the request onward.

**Hop 4 — the front door: reverse proxy and load balancer.** The request arrives at the shop's own infrastructure and is met by a **<mark>reverse proxy</mark>**. A proxy is simply a middleman that passes messages on; a *reverse* proxy stands in front of servers, receiving all incoming requests on their behalf. Closely paired with it — often the same program wears both hats — is the **<mark>load balancer</mark>**, which chooses which of the shop's many identical application servers will handle this request, spreading work so no single machine drowns. The front door may also re-check the request against security rules, add headers recording where the request came from, and strip headers it does not trust. The shop's inner machines are never addressed by you directly; this gatekeeper is the only public face.

**Hop 5 — the application server.** Now the request reaches the program that *is* the shop: the **<mark>application server</mark>**. It reads your cookie, looks up the session ledger, and now knows this request belongs to a logged-in customer. It applies the shop's rules — the business logic: "shoes, filtered to red, priced in this customer's currency, hiding anything out of stock in their region." To apply those rules it needs facts, so it turns to the last hop.

**Hop 6 — the database.** The **database** is the organised store of the shop's facts: products, prices, stock counts, customer records, orders. The application asks it precise questions in a database language (commonly SQL), such as, in effect, "give me name, price, and stock for every shoe whose colour is red." The database answers with rows of facts — not a page, just the raw material.

**The return journey.** The application weaves the facts into a page (or into structured data the page's code will render), and the response retraces the chain: application → front door → CDN edge (which may keep a copy of anything cacheable) → providers → your router → your phone. Your browser reads the HTML, discovers it needs twenty more ingredients — images, styles, scripts — and issues twenty more requests, most answered quickly by the nearby CDN. It runs the scripts, lays out the page, and paints shoes on your screen. Elapsed time, on a good connection: about a second, of which your conscious experience is a tap and a page.

> [!IMPORTANT]
> Read that journey again and count the trust relationships. Your browser trusted the DNS answer. It trusted the certificate authority's signature. The CDN is trusted with your sealed conversation's contents — because it terminated the encryption, it *can* read the request, by design and by the shop's choice. The front door is trusted to pass headers honestly. The application trusts the cookie to mean "this is the customer." The database trusts the application to ask only questions it is allowed to ask. The entire edifice works because each trust is *usually* warranted. Security is what happens at the seams where it is not.

## Where the attack surface lives, hop by hop

> **The big idea:** Nearly every web vulnerability is a case of one machine believing something it should have checked.

**<mark>Attack surface</mark>** is a term worth defining plainly: the total set of places where an outsider can interact with a system — and therefore the total set of places where interaction can be abused. Every hop above contributes some. This section is a map, not a manual: it names *where* problems live and *why*, so that when later chapters teach specific techniques, you can place each one on this journey.

- **In the browser.** It runs the site's code and holds your cookies and saved passwords. Attacks here aim to get *their* code running in *your* browser under a trusted site's identity, or to steal the notes your browser holds. The browser's separation rules between sites are the wall these attacks try to cross.
- **In DNS.** The directory can be lied to, and its answers are believed. Poison the answer and victims arrive at the attacker's machine while their screen shows the correct name — the contacts-app attack from earlier. DNS is also a source of reconnaissance: its public records reveal a great deal about how an organisation's systems are arranged.
- **On the wire.** Anything not encrypted can be read and altered by carriers. Encryption is now common, but the seams remain interesting: the moments before encryption starts, sites or services that still offer the plain version, and pressure on users to click through certificate warnings.
- **At the CDN and front door.** These machines are trusted intermediaries, so their configuration *is* security policy: which requests they pass, which headers they believe, what they cache and for whom. A caching mistake can serve one customer's private page to another; a header trusted too easily can let a requester lie about who they are. The front door is also where the difference between "the address you connected to" and "the site you asked for" (remember the `Host` header) can be exploited when the gatekeeper is less careful than the machines behind it.
- **In the application.** This is the richest surface, because this is where *meaning* lives. The application interprets everything in the request — path, query, headers, cookies, body — and every interpretation is a decision that can be wrong. If user-supplied data is woven into a database question carelessly, the question itself can be rewritten by the asker. If the application checks *identity* but forgets to check *permission* for a specific item, customers can read each other's orders by changing a number in the address. If it trusts the browser to enforce a rule ("the button was hidden, so the action is impossible"), anyone can send the request by hand and skip the button entirely. Later chapters take these one at a time.
- **In the session layer.** The cloakroom ticket is a bearer instrument: possession is proof. Tickets that are guessable, that never expire, that are readable by page scripts, or that keep working after logout are each a distinct failure with the same consequence — someone else becomes you, as far as the shop can tell.
- **In the database.** The store of facts is the prize behind most web attacks: customer records, password data, payment history. It is usually reached *through* the application — by making the application ask questions its author never intended — which is why the application's question-building is so heavily defended, and so heavily studied.
- **Between the hops.** Some of the subtlest problems live in *disagreement between machines*: the front door and the application parsing the same request slightly differently, so a request the door judged harmless is understood by the application as something else entirely. Whenever two programs must agree on exactly where a request begins and ends, or what a header means, a gap between their interpretations is a place an attacker can stand.

The same journey, viewed as a table of trust. Read each row as: *this party can see this much, and the system works only if they behave as trusted with it.*

| Hop | Typically run by | What it can see | What it must be trusted for |
|-----|------------------|-----------------|-----------------------------|
| Your browser | You (software from a browser maker) | Everything: your requests, cookies, the assembled page | Running sites' code without letting it escape its boundaries; keeping sites' notes separate |
| DNS resolver | Your provider, or a public resolver service | Which names you look up, and when | Answering honestly; not quietly keeping or selling the list |
| Carriers in between | Providers and backbone operators | Under HTTPS: addresses, timing, sizes — not contents | Forwarding packets without alteration |
| CDN edge | A CDN company, authorised by the site | The full request and response — it terminates the encryption | Handling every customer's contents faithfully; keeping tenants' data apart |
| Reverse proxy / load balancer | The site, or its hosting provider | The full request, plus internal headers it adds | Passing requests faithfully; not believing forged internal headers from outside |
| Application server | The site's own team | Everything about your interaction, in plain form | Checking identity *and* permission; building database questions safely |
| Database | The site, or a database provider | The stored facts of the whole service | Answering only the application's questions; keeping the store itself closed to the network |

Notice the pattern across all of these: **nearly every web vulnerability is a case of one machine believing something it should have checked** — a header, a cookie, a piece of the address, the contents of a form — because checking everything, every time, is laborious, and code is written by people in a hurry. The defender's craft is deciding what must never be believed without verification. The tester's craft is finding the place where that decision was skipped.

## Misconceptions this chapter retires

> **The big idea:** The padlock means the conversation is private — never that the site at the far end is safe.

Teaching is partly the removal of wrong pictures. Here are the ones this chapter most wants to take away, each replaced by the picture you should now hold:

- **"The padlock means a site is safe."** No — the padlock means the *conversation* is private and the far end holds a certificate for the name you typed. Fraudulent sites hold certificates too.
- **"Deleting my cookies logs me out everywhere and erases me."** Deleting cookies throws away your cloakroom tickets, so sites stop recognising your browser. The server's ledger entries and records remain exactly where they were.
- **"The website sent me this page."** Your browser *built* the page, from parts sent by many parties, running code in the process. "The website" is a cast, not a person.
- **"404 means the site is broken / I was hacked."** A 404 is the server politely reporting that the specific thing asked for does not exist at that address — most often a mistyped or outdated link.
- **"My request goes straight to the company."** It passes through a resolver, carriers, usually a CDN, and a front door before it reaches anything the company wrote, and the answer is often served by a cache and never reaches the company at all.
- **"Incognito mode makes me anonymous."** Private-browsing modes mainly stop the browser keeping local notes after you close it. The network, the sites, and their ledgers see you exactly as before.
- **"Ports and addresses are identities."** An IP address identifies a connection point at a moment in time — often shared by a household, an office, or thousands of a carrier's customers — not a person. A port number is a claim about a service, not a proof of it.

```diff
- "The padlock means a site is safe."
+ The padlock means the conversation is private and the far end holds a certificate for the name you typed
```

## The chapter in one page

> **The big idea:** A URL is a set of instructions, DNS translates the name, HTTP carries the letter, cookies fake the memory, and TLS seals the envelope.

If you remember nothing else, remember this sequence and these sentences:

- A **URL** is a set of instructions: rules, host, door, path, and extra data.
- **DNS** translates the host's name into an IP address, through a chain of directories whose answers are believed and cached.
- **TCP** provides a reliable, ordered conversation over unreliable packets; **UDP** trades reliability for speed; **ports** decide which program on a machine receives each packet.
- **HTTP** is a strict letter format: a request (method, path, headers, maybe a body) answered by a response (status code, headers, body). It is **stateless** — it forgets.
- **Cookies** are the notes that fake memory; the server's matching ledger entry is the **session**; possessing the note is treated as being its owner.
- **HTTPS** is HTTP inside **TLS**: certificates prove control of a name, encryption keeps carriers from reading or altering the conversation — and none of that makes the far end honest.
- A real request passes through a **CDN**, a **reverse proxy / load balancer**, an **application server**, and a **database**, each trusting something the previous one said.
- The **attack surface** is the sum of those trust points. Almost every web vulnerability is a machine believing something it should have checked.
- And the browser is not a window but an office: it fetches, stores, guards, and *runs programs* — which is why it sits at the centre of so much security work.

## What this unlocks

> **The big idea:** For any web behaviour you meet from now on, ask: which hop, which machine, believing what?

You now hold the map that the entire web branch of this Library is drawn on. When a later chapter says "the server trusted the `Host` header," you know which machine that is, where it sits, and what a header is. When a technique involves a cookie, you know who wrote it, who carries it, and why possessing it is so powerful. When a chapter discusses the space between a front door and an application, you have stood in that space.

Concretely, this chapter unlocks:

- The **web branch of the Library**, which walks the application layer in depth — how browsers enforce separation between sites, how servers build pages and questions, and how each class of application mistake arises from the mechanics you have just learned.
- The **web skills** in [`Arsenal/web/`](../Arsenal/web/), which assume this chapter throughout: they speak of requests, headers, cookies, sessions, and status codes without stopping to define them, because you now know.
- A durable habit: for any web behaviour, claim, or bug you meet from now on, ask *which hop, which machine, believing what?* That one question, applied patiently, is most of what this chapter was for.

The next trunk chapter, [Networks, Systems, and Identity](02-foundations-networks-systems-and-identity.md), goes one level down and one level up at the same time: down to how networks and operating systems are put together, and up to how human identity is represented in machines — the two foundations this chapter deliberately used without explaining.

## Going deeper

> **The big idea:** The core model survives every newer version: requests and responses, headers and bodies, trust at every hop.

The sections above are the complete core; nothing later in the Library requires more than them. This section is for readers who want the next layer of precision on a few points the core deliberately smoothed over.

**Versions of HTTP.** The letters above were labelled HTTP/1.1, the long-serving text version of the protocol, because it is the one you can read with your own eyes in `curl` output. Two successors are in wide use. HTTP/2 keeps the same meaning — methods, headers, status codes — but packs the letters in a compact binary format and can carry many exchanges at once over a single connection, which changes performance but not the mental model. HTTP/3 goes further and replaces the transport underneath: it runs over UDP, using a protocol called QUIC that rebuilds TCP-style reliability on top of it, with TLS built in. For security thinking, the model in this chapter survives both: requests and responses, headers and bodies, trust at every hop. What the newer versions change is *parsing and framing* — exactly how bytes are divided into messages — and you will meet that again wherever two machines must agree on those divisions.

**How the browser assembles the page.** The HTML the server returns is a skeleton: text and references to other resources. The browser parses it into a living model of the page (the DOM, or Document Object Model), fetches stylesheets and applies their rules to decide appearance, fetches scripts and executes them — and scripts can rewrite the model as they run, which is why modern pages are better thought of as *programs that produce pages* than as documents. This is also why the browser needs its guard rules: the **same-origin policy** is the browser's core separation law, stating roughly that code from one site may not read the contents of another site's pages inside your browser. An *origin* is the combination of scheme, host, and port from the URL anatomy above — now you can see why that anatomy mattered.

**Certificates, more precisely.** A certificate binds a public key to a name, signed by a certificate authority (CA). Browsers and operating systems ship with a list of trusted CAs. Certificates are also publicly logged, by design, in *Certificate Transparency* logs, so that a certificate issued for a name without its owner's knowledge can be discovered. When a site's certificate is misissued or its key stolen, the system relies on *revocation* — the CA declaring the certificate void — which browsers check with varying strictness. The chain from your trust in a list, to a CA's checking, to a server's key-keeping is another trust chain of exactly the kind this chapter has trained you to notice.

**Who owns what, hop by hop.** Beginners often picture "the website" as one company's one computer. In the journey above, the DNS service, the CDN, the hosting machines, and the shop's own software may belong to four different organisations in four jurisdictions, each with its own staff, its own security quality, and its own legal obligations. When news reports say a site "was breached," the honest next question is *which hop's owner failed* — the answer is frequently a supplier the site's visitors have never heard of. This is also why real security work spends so much effort on inventory: you cannot reason about trust in a chain you have not listed.

**A note on "the server is down."** With the journey in mind you can decode everyday failures precisely. If DNS fails, your browser reports it cannot find the site at all — the name itself is unresolvable. If the front door is up but the application behind it is broken, you will typically meet a `502` or `503`: the gatekeeper is honestly reporting that the kitchen is closed. If the application answers but the database is unreachable, you may get a `500` from the application, or a page that loads with its facts missing. Each symptom localises the failure to a hop — the first diagnostic skill this chapter quietly taught you.

**DNS, more precisely.** The directory holds many record types beyond the address records (called `A` for IPv4 and `AAAA` for IPv6) used in the core text: `CNAME` records alias one name to another (the mechanism behind many CDN arrangements — the shop's name is an alias for the CDN's name), `MX` records direct email, and `TXT` records carry arbitrary text now used heavily to prove ownership of a name to various services. Each type is public information about how an organisation is arranged, which is why the DNS chapter of the reconnaissance branch reads DNS the way an estate agent reads a land registry.

**Glossary of this chapter.** Every term below was explained where it first appeared; this list exists so you can refresh without re-reading.

- **Attack surface** — the total set of places an outsider can interact with a system.
- **Cache** — a stored copy of an answer, kept to avoid fetching it again; governed by rules about who it may be shown to.
- **CDN (content delivery network)** — a service keeping copies of content in many locations so requests are answered nearby.
- **Certificate** — a signed digital document binding a name to a cryptographic key; the server's identity paperwork under TLS.
- **Certificate authority (CA)** — an organisation trusted to check identity before signing certificates.
- **Cookie** — a small note a site asks your browser to store and present on later visits.
- **DNS (Domain Name System)** — the distributed directory translating names into IP addresses.
- **Header** — a labelled line of extra information attached to an HTTP request or response.
- **HTTP / HTTPS** — the web's request–response conversation rules; HTTPS is HTTP carried inside TLS encryption.
- **IP address** — the numeric address of a machine (or connection point) on a network.
- **Load balancer** — the front-door component that spreads incoming requests across many identical servers.
- **Method** — the verb of an HTTP request (GET, POST, PUT, PATCH, DELETE, …) declaring its intent.
- **Packet** — one small labelled parcel of data; everything on the internet travels as packets.
- **Port** — a numbered door on a machine, directing packets to the right program.
- **Query string** — the part of a URL after `?`, carrying extra data to the site.
- **Resolver** — the directory-assistance service that answers your machine's DNS questions.
- **Reverse proxy** — a middleman standing in front of servers, receiving all requests on their behalf.
- **Same-origin policy** — the browser's core law separating one site's code and data from another's.
- **Session** — the server's ledger entry recording who you are and what you are doing, keyed by your cookie.
- **Status code** — the three-digit verdict at the head of every HTTP response.
- **Stateless** — forgetting everything between exchanges; HTTP's defining trait, worked around by cookies.
- **TCP / UDP** — the two transport styles: the careful courier (reliable, ordered) and the postcard (fast, unguaranteed).
- **TLS (Transport Layer Security)** — the protective layer providing encryption and identity-checking for connections.
- **TTL (time to live)** — how long a DNS answer (or similar datum) may be cached before it must be asked for again.
- **URL** — the full address of a specific thing on the web: scheme, host, port, path, query, fragment.

## Questions to sit with

> **The big idea:** If you can answer these in plain words, the map is yours.

No exercises, no targets — just the questions this chapter should have made it possible to ask, worth turning over before moving on:

- When you log in to a site and it "remembers you" for a month, what exactly is being remembered, where does each half of that memory live, and what would a thief need to copy to become you?
- A news site and a scam site both show padlocks. Using only this chapter, list everything the padlock does and does not tell you about each.
- Your browser reports "this site can't be reached" for one shop, while a friend on another network opens it fine. Walk the journey hop by hop: at which hops could a failure affect you but not your friend?
- A shop insists it "uses a database, so the website can't be hacked through the page." Which hop's trust relationship is that sentence misunderstanding?
- Why does the fragment — the part after `#` — never reach the server, and what kinds of information therefore belong there, and which must never be placed there by mistake?
- A colleague says "the site must be secure — it cost a fortune and it's huge." Which single sentence from this chapter most directly answers them?
- Pick a site you use daily and, without opening any tools, write down the hops its requests probably take and who runs each one. Where did you have to guess? That guessing is itself a finding: it marks the trust you extend daily without a list.

If you can answer these in plain words, the map is yours. Chapter 02 now explains the terrain underneath it.

## Sources & further reading

> **The big idea:** The RFCs are the final authority on what the protocols are, and MDN is the best first stop for anything browser-facing.

- MDN Web Docs, *An overview of HTTP* and *How the Web works* — Mozilla's reference documentation, the standard plain-language companion to this chapter: https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview and https://developer.mozilla.org/en-US/docs/Learn/Getting_started_with_the_web/How_the_Web_works
- MDN Web Docs, *HTTP cookies* and the `Set-Cookie` reference: https://developer.mozilla.org/en-US/docs/Web/HTTP/Cookies
- RFC 9110, *HTTP Semantics* — the current core specification of HTTP (methods, status codes, headers): https://www.rfc-editor.org/rfc/rfc9110
- RFC 9112, *HTTP/1.1* — the specification of the text form of the protocol shown in this chapter: https://www.rfc-editor.org/rfc/rfc9112
- RFC 6265, *HTTP State Management Mechanism* — the cookie specification: https://www.rfc-editor.org/rfc/rfc6265
- RFC 1034 and RFC 1035, *Domain Names — Concepts and Facilities* / *Implementation and Specification* — the original DNS specifications: https://www.rfc-editor.org/rfc/rfc1034 and https://www.rfc-editor.org/rfc/rfc1035
- RFC 8446, *The Transport Layer Security (TLS) Protocol Version 1.3*: https://www.rfc-editor.org/rfc/rfc8446
- RFC 793, *Transmission Control Protocol*, and RFC 768, *User Datagram Protocol*: https://www.rfc-editor.org/rfc/rfc793 and https://www.rfc-editor.org/rfc/rfc768
- Cloudflare Learning Center, *What is a CDN?*, *What is a reverse proxy?*, and *What is a load balancer?* — vendor explanations of the intermediary hops: https://www.cloudflare.com/learning/
- *High Performance Browser Networking* by Ilya Grigorik (freely available online) — the deeper treatment of transport and browser mechanics pointed to by the "Going deeper" section: https://hpbn.co/
- MDN Web Docs, *URL: What is a URL?* and the reference pages for individual HTTP headers used in the field guide above: https://developer.mozilla.org/en-US/docs/Learn/Common_questions/Web_mechanics/What_is_a_URL
- Cloudflare Learning Center, *What is DNS?* and *How DNS works* — a step-by-step illustrated version of the resolver's walk: https://www.cloudflare.com/learning/dns/what-is-dns/
- Let's Encrypt, *How It Works* — how a certificate authority checks control of a name before issuing a certificate, in plain terms: https://letsencrypt.org/how-it-works/

A note on using these sources well: the RFCs are the final authority on what the protocols *are*, and they are more readable than their reputation — RFC 9110 in particular is written to be understood. MDN is the best first stop for anything browser-facing. Vendor learning centres (Cloudflare's is used above) explain their own machinery clearly but should be read as interested parties on questions where they sell the answer.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
