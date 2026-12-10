# TLS, Explained: The Handshake Behind the Padlock

*You are here: Library ▸ Cryptography ▸ Applied Crypto — up to the [Applied Crypto index](README.md) · [Cryptography branch](../README.md) · [Library front door](../../README.md)*
**Level:** <kbd>Going deeper</kbd> — assumes the trunk foundations (Library chapters 01–03); every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"] --> B["Cryptography"]
    B --> C["Applied Crypto"]
    C --> D["TLS, Explained"]
```


In foundations chapter 01 you watched a request leave a browser,
cross the network, and come back as a page. What that chapter did
not dwell on is *whose wires the request travelled on*. Between
your browser and a server there are routers, access points, cables,
and companies you have never heard of — and in the early web, every
one of them could read everything: passwords, messages, bank
details, all of it, in plain text. <mark>TLS</mark> — Transport Layer
Security — is the protocol that fixed that. It is the machinery
behind the padlock in your browser's address bar, behind the `s` in
`https`, and behind almost every private conversation two machines
have on the modern internet. This chapter opens the padlock:
what problem TLS solves, the two kinds of keys it combines, the
certificate system that tells your browser *who* it is really
talking to, and the TLS 1.3 handshake walked message by message.
It ends where honest teaching must: with what the padlock does
*not* promise, and the famous ways TLS has failed in the real world.
> [!NOTE]
> **At a glance:** TLS gives two machines that have never met a
> private, tamper-evident conversation over wires owned by
> strangers — and proves the server's identity before the first
> real word is spoken.
> - The walk: encryption versus signing once more, symmetric speed
>   versus asymmetric key exchange, certificates and the chain of
>   trust, then the TLS 1.3 handshake message by message.
> - The honesty: the padlock promises a private line to the named
>   server — it never promised the server is honest.
> - The failures: misissued and expired certificates, downgrade
>   history (BEAST, POODLE), and Heartbleed — an implementation bug,
>   not a protocol break.

**Before you start:** you need the trunk foundations first —
[01 · How the web works](../../01-foundations-how-the-web-works.md)
and [02 · Networks, systems, and identity](../../02-foundations-networks-systems-and-identity.md)
in the Library root folder, which cover how a request reaches a
server and what a network path actually is. Everything newer than
that — keys, certificates, handshakes — is explained in ordinary
words at first use. You also need chapter 03's framing: inspecting
connections is ordinary, everyday work; intercepting other people's
traffic is not, and the gate below draws that line first.

> [!CAUTION]
> **The gate:** Connecting to a public server and reading the
> certificate and handshake it offers you is ordinary inspection —
> the server presents them to every visitor. Placing yourself
> between other people and their servers, forcing their connections
> down to weaker settings, or decrypting traffic that is not yours
> is interception, and only a written authorization for systems you
> own or are engaged to test makes any of that testing instead of
> trespassing.
**The full reference:** this chapter is the guided walk; the
complete, dense reference it is drawn from — protocol downgrade
testing, the certificate flaw catalogue, client validation testing,
and the named historical attacks in full depth — is the skill
file: [Arsenal/cryptography/tls-ssl-attacks/SKILL.md](../../../Arsenal/cryptography/tls-ssl-attacks/SKILL.md).
When this chapter walks one path, the skill is where the whole map
lives.

## First, the permission gate — in plain words

> **The big idea:** Reading a handshake a server offers you is
> inspection; touching other people's handshakes is interception.

TLS work splits cleanly in two, and the split is worth fixing in
your mind before any tool runs. **Inspection** is what this chapter
teaches: you connect to a server — as any visitor would — and read
what it presents: its certificate, the protocol version it
negotiated with *you*, the cipher it chose for *your* connection.
No one else's traffic is involved, nothing is forced, and the
server logs your connection like any other. **Interception and
downgrade testing** are the active techniques in the skill:
standing between a client and a server, presenting test
certificates, forcing older protocol versions to see whether they
are accepted. Those are legitimate *only* inside a written scope,
with your own test clients and test accounts, at the network
position the authorization names.

The rules that follow, in everyday language:

- Never intercept traffic belonging to real users, and never force
  a stranger's connection down to a weaker protocol to see whether
  it works. Interception and downgrade testing use only your own
  test clients and accounts, at the position the scope names: a
  downgrade you can force on your own test setup is a finding; one
  forced on someone else's session is an attack.
- If inspection turns up someone else's exposed private key or
  session material, record the fingerprint and the proof, handle it
  exactly as the scope directs, and escalate at once; do not retain
  or reuse it. Respect connection limits, too: handshake probing is
  cheap for you, not always for a small appliance at the other end.

## The problem: requests travel through strangers' wires

> **The big idea:** A network path is a chain of strangers, and
> plain HTTP hands every one of them a copy of everything.

Recall the path from chapter 01. Your request leaves your device,
crosses your local network, passes through your internet provider,
hops across backbone routers owned by companies with no
relationship to you or to the site you are visiting, and only then
reaches the server; the response walks the same chain backwards.
Every hop can *read* the traffic — that is how routing works — and
with plain HTTP, reading means reading *everything*: the page, the
password you typed into it, the cookie that keeps you logged in.

Three distinct harms follow, and TLS must answer all three:

- **Eavesdropping.** Anyone on the path — a compromised router, a
  hostile Wi-Fi access point, a curious provider — can read the
  conversation. This is the harm most people picture.
- **Tampering.** A reader on the path can also *write*: change a
  download in transit, inject a script into a page, alter an
  account number in a response.
- **Impersonation.** If nothing proves the server's identity, then
  whoever answers *is* "the server," as far as your browser can
  tell. A fake access point does not need to break anything — it
  just answers first.

> [!IMPORTANT]
> This is why the skill this chapter draws from insists on one
> sentence: **encryption without authentication is not protection
> against an active attacker.** A channel can be perfectly
> encrypted — to the wrong party. Scrambling is only half the
> job; knowing *who* is on the other end of the scrambled line is
> the other half, and TLS delivers both or fails loudly.

So the design brief for TLS, in plain words, is fourfold: two
machines that have never met must agree on secret keys while
strangers listen to the entire negotiation; the client must gain
proof of the server's identity tied to the keys just agreed, not a
claim anyone could copy; every message after that must be
confidential and tamper-evident; and all of it must be fast enough
for the whole web, on every connection. Requirement 1 sounds
impossible — agree on a secret while an eavesdropper hears every
word of the agreement. Solving it is the two-key trick, two
sections from now. First, a distinction this library has drawn
before, because TLS uses both halves of it.

## Encryption and signing, once more, briefly

> **The big idea:** Encryption hides content; signing proves
> origin — TLS needs both, for different jobs, at different moments.

The Auth branch's JWT chapter drew this line carefully; it is
worth restating in one breath, because everything in TLS hangs on
it: [the JWT walkthrough](../../auth/tokens-and-sessions/jwt-walkthrough.md).

- **<mark>Encryption</mark>** is about hiding: it makes content
  unreadable to everyone except the holder of the right key. It
  proves *confidentiality* — "only the intended reader can read
  this."
- **<mark>Signing</mark>** is about proving: a signature is computed
  with one key and checked with another, and a valid signature
  proves *origin and integrity* — "the holder of this key produced
  this, and it has not been altered." It hides nothing.

```diff
- A signed message is a hidden message
+ Signing proves origin and integrity; encryption proves confidentiality — different promises, different keys
```

TLS uses each where it belongs. The bulk of a connection — the
pages, the passwords, the API calls — is **encrypted**, because it
must be hidden from the path. The server's identity is proven with
a **signature**, because hiding was never the point there: the
point is that only the genuine server could have produced it.
Confuse the two and you get the classic misunderstandings: a signed
certificate is not a secret document (anyone may read it — that is
its job), and an encrypted channel to an unverified stranger is a
private conversation with someone whose name you never checked.

## Two kinds of keys: symmetric speed, asymmetric exchange

> **The big idea:** Asymmetric keys solve the introduction;
> symmetric keys carry the conversation.

Cryptography has two great families of key systems, and TLS is a
marriage of them.

**<mark>Symmetric</mark> encryption** uses one key for both
directions: the same secret scrambles and unscrambles. It is
extremely fast — modern processors have dedicated instructions for
it — and it is what actually carries web traffic. Its weakness is
the introduction problem: both sides need the *same* secret, and if
they have never met, how do they agree on one while strangers
listen to the negotiation?

**<mark>Asymmetric</mark> cryptography** uses a matched pair of
different keys: a <mark>private key</mark>, kept secret by its
owner, and a <mark>public key</mark>, published for anyone to use.
What one key does, only the other can undo — and for signatures the
direction that matters is: the private key signs, the public key
verifies. Asymmetric operations are far too slow to encrypt a whole
web session — but they solve introductions beautifully.

| Property | Symmetric | Asymmetric |
|---|---|---|
| Keys | One shared secret | A pair: private (kept) + public (published) |
| Who can encrypt / sign | Anyone holding the secret | Encrypt: anyone with the public key · Sign: only the private key's holder |
| Who can decrypt / verify | Anyone holding the secret | Decrypt: only the private key's holder · Verify: anyone with the public key |
| Speed | Very fast — carries bulk data | Slow — used briefly, at setup |
| The hard problem | Agreeing the secret safely | Proving the public key really belongs to its claimed owner |
| Role in TLS | Encrypts the actual conversation | Agrees the symmetric keys and proves identity at setup |

The two-key trick that answers requirement 1 is called
<mark>Diffie–Hellman key exchange</mark>, in its modern
elliptic-curve form, (EC)DHE. In plain words it works like the
famous paint analogy: each side mixes its own secret colour into a
shared public colour and sends the mixture across the wire; each
side then stirs its own secret into the mixture it *received*.
Both arrive at the same final colour — the shared secret — while an
eavesdropper who recorded both mixtures cannot un-mix them. The
mathematics (discrete logarithms classically; elliptic curves in
the modern form) makes mixing easy and un-mixing, for practical
purposes, impossible.

Three properties of this trick carry the whole protocol. **The
shared secret is never sent** — it is *derived*, independently, by
both sides, so no session key ever crosses the wire for a listener
to copy. **The keys are <mark>ephemeral</mark>** — the `E` in
(EC)DHE: each side generates a fresh pair for this one connection
and discards it afterwards. And that ephemerality buys
**<mark>forward secrecy</mark>**: if the server's long-term private
key is stolen *next year*, recordings of *this year's* sessions
still cannot be decrypted, because the session keys were agreed
ephemerally and thrown away, never protected by that long-term key.

> [!NOTE]
> Older TLS could work differently: the client encrypted a session
> secret under the server's public key and sent it — *RSA key
> transport* — so the long-term key really did protect every
> session, and stealing it later unlocked every recording. TLS 1.3
> removed that mode entirely; forward secrecy is no longer optional
> there. The skill treats "static RSA key transport only" as a weak
> finding for exactly this reason.

So the marriage is: asymmetric cryptography, used briefly at the
start, agrees fresh symmetric keys and proves identity; symmetric
cryptography, fast and strong, carries everything after. What
remains is the asymmetric family's hard problem from the table:
when a server presents a public key and says "this is
example.com's key," why should your browser believe it? That is
what certificates are for.

## Certificates and the chain of trust

> **The big idea:** A certificate is a signed statement binding a
> name to a public key — and trust flows down a chain of them to a
> root your browser already carries.

A <mark>certificate</mark> is a small, structured document that
says, in effect: *the public key in this document belongs to the
operator of the name `example.com`*. By itself, such a document
would be worthless — anyone can type one. What gives it force is
that it is **signed**, and signed by an organisation whose whole
business is checking before it signs: a
<mark>certificate authority</mark>, or CA.

The passport-office analogy is exact: the office checks your
documents against its rules and issues a passport that other
parties trust not because they trust *you*, but because they trust
the *office* and its checking. A CA does the same for names on the
internet: before issuing for `example.com`, it requires the
applicant to prove control of that name — by placing a token where
only the site's operator can place it, for example. The CA/Browser
Forum's Baseline Requirements are the shared rulebook publicly
trusted CAs must follow for that checking and issuance.

Your browser and operating system ship with a built-in
<mark>trust store</mark>: a list of a hundred-odd *root* CAs whose
signatures the browser accepts as anchors of trust. When a server
presents its certificate, it does not present it alone — it presents
a <mark>chain</mark>:

```mermaid
graph TD
    A["Root CA - in the browser trust store"]
    B["Intermediate CA - signed by the root"]
    C["Server certificate - signed by the intermediate"]
    D["Name on the certificate matches the site"]
    E["Signature checks pass at every link"]
    A --> B
    B --> C
    C --> D
    D --> E
```

- The **server certificate** (the *leaf*) names the site, carries
  the site's public key, states its validity dates, and is signed
  by an intermediate CA.
- The **intermediate CA** certificate proves the intermediate is
  authorised to issue, and is signed by a root CA. Intermediates
  exist so the root's own key can stay offline, in deep storage,
  signing rarely — a compromised intermediate can be revoked
  without rebuilding the world's trust stores.
- The **root CA** certificate is self-signed and is *already in
  your trust store*; that prior inclusion is the anchor. The chain
  is verified link by link, signature by signature, up to it.

The browser's checks — a failure of any one stops the connection —
form a table worth memorising:

| Check | Question it answers |
|---|---|
| Chain | Does each signature verify, up to a root in the trust store? |
| Name | Do the certificate's SANs (subject alternative names) include the exact hostname visited? |
| Dates | Is today inside the validity window — not expired, not yet-too-early? |
| Key usage | Is this certificate permitted for server authentication? |
| Revocation | Has the CA withdrawn it early, per the mechanisms it names? |

> [!WARNING]
> Read the name check closely, because real failures live there: a
> certificate authenticates a **hostname**, not a protocol and not
> a company. The skill's ALPACA entry turns on exactly this — a
> certificate valid for a web hostname held by a *different kind of
> server* (mail, FTP) lets an attacker confuse one protocol for
> another. And a certificate for a lookalike name is perfectly
> valid — for the lookalike. The chain proves the *name*; it says
> nothing about whether the name deserves your trust.

One more piece of the trust machinery deserves naming:
<mark>Certificate Transparency</mark> (CT, RFC 6962) requires
publicly trusted certificates to be recorded in public, append-only
logs anyone can search, so a certificate issued in secret is no
longer possible in the public system — operators can watch the
logs for certificates naming their domains that they never asked
for. The skill uses CT logs as an assessment source in their own
right: an inventory of every certificate ever issued for a domain,
which routinely reveals forgotten subdomains and unexpected
issuers.

## The TLS 1.3 handshake, message by message

> **The big idea:** One round trip of negotiation, key agreement,
> and proof — and everything after the second message is already
> encrypted.

Now the centrepiece. A <mark>handshake</mark> is the short
conversation two machines have before the real conversation: they
negotiate versions and algorithms, agree the ephemeral keys, and
the server proves its identity. TLS 1.3 (RFC 8446) does the full
job in a single round trip. Here it is, message by message.

```mermaid
flowchart TD
    A["Client - ClientHello, versions and suites"]
    C["key share - client ephemeral public"]
    D["Server - ServerHello, chosen suite"]
    E["server key share"]
    F["Both sides derive handshake secrets"]
    G["Server - EncryptedExtensions"]
    H["Server - Certificate"]
    I["Server - CertificateVerify signature"]
    J["Server - Finished"]
    K["Client verifies chain and signatures"]
    L["Client - Finished"]
    M["Application data - encrypted both ways"]
    A --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

**1. ClientHello — the client opens, and bets.** The client offers
its TLS versions and cipher suites, a fresh random value — and,
the 1.3 leap, a <mark>key share</mark>: its ephemeral (EC)DHE
public value for the group it bets the server supports. TLS 1.2
waited to be told the group, costing a whole extra round trip;
1.3 guesses the near-universal X25519 and is almost always right.
When the guess is wrong, the server replies HelloRetryRequest
naming the group it wants, and the client sends a second
ClientHello — the one case where 1.3 takes two round trips.

**2. ServerHello — the server chooses.** The server answers: this
version, this cipher suite, its own random value, and *its* key
share. The moment both key shares exist, both sides run the
(EC)DHE trick and derive the same shared secret — and from it, the
*handshake traffic keys*. Everything after ServerHello travels
encrypted under those keys; an eavesdropper who recorded the whole
exchange holds two public shares and a stream of ciphertext.

**3. The server proves itself — already under encryption.** The
server now sends, in one flight:

- **EncryptedExtensions** — the negotiated extras (such as the
  application protocol, via ALPN) that did not belong in the clear.
- **Certificate** — the chain from the previous section: leaf,
  intermediates.
- **<mark>CertificateVerify</mark>** — a signature, made with the
  certificate's private key, over a hash of *the entire handshake
  so far*. This is where identity and key agreement fuse: the
  signature proves "the holder of this certificate's private key is
  the same party who just agreed these session keys with you." A
  copied certificate without its private key fails here.
- **Finished** — a keyed check value over the whole transcript,
  proving both sides saw identical messages, unaltered: any attempt
  to edit the offered versions or suites downward breaks this check.

**4. The client verifies, then answers.** The client checks the
certificate chain against its trust store, the name, and the
dates, and verifies the CertificateVerify signature and the
Finished value. If anything fails, the connection dies here,
before a single byte of the real request is sent. If all passes,
the client sends its own **Finished**, and both sides derive the
*application traffic keys* from the shared secret and the full
transcript.

**5. Application data.** From here on it is the symmetric marriage
at work: HTTP requests and responses, encrypted and
integrity-protected with the fresh keys, at full processor speed.
The asymmetric machinery is done until the next connection.

> [!NOTE]
> Two 1.3 details the honest picture needs. **Resumption:** a
> returning client can be issued a ticket that resumes faster,
> using a pre-shared key derived from the first connection — in the
> sound mode, mixed with a fresh (EC)DHE exchange so forward
> secrecy survives. **0-RTT:** a resumed connection may send early
> data before the handshake completes, which the protocol cannot
> protect against *replay* — so applications must only ever put
> repeatable, harmless operations there. The skill tests both: a
> server accepting 0-RTT for state-changing requests has a finding
> regardless of how good its library is. And count what 1.3
> *removed* and you understand its design: no RSA key transport, no
> static Diffie–Hellman, no renegotiation, no compression, no CBC
> suites, no SHA-1-era signature algorithms — whole attack families
> were not patched but made structurally impossible, because the
> features that enabled them no longer exist.

## What the padlock promises — and what it does not

> **The big idea:** The padlock vouches for the line and the name
> — never for the intentions of whoever is on the other end.

Everything above converges on one small icon, widely
misunderstood — so let us be precise about its contract.

The padlock **does** promise:

- **Privacy on the path.** What you send and receive is encrypted;
  the strangers' wires carry ciphertext, not your password.
- **Integrity on the path.** What arrives is what was sent; a hop
  that alters bytes in transit is detected and the connection fails.
- **You are talking to the named server.** The chain verified, the
  name matched, and the CertificateVerify signature proved the
  other end holds the private key for that name: if you typed
  `example.com`, the party answering *controls* `example.com` — as
  far as a CA checked, at issuance time.

The padlock does **not** promise:

- **That the site is honest.** A phishing site can hold a perfectly
  valid certificate — for *its own* name, obtained legitimately,
  because domain-control checking proves control, not virtue. The
  padlock beside a criminal's lookalike domain is a genuine padlock
  on a criminal's door.
- **That the name is the one you meant.** A lookalike spelled with
  a substituted character is a different name, and each can hold a
  valid certificate; the chain vouches for spelling, not intent.
- **That the server is well run.** The certificate says nothing
  about how the server stores your data, whether its other
  configuration is sound, or whether the page deliberately serves
  malicious content.
- **That you are anonymous.** The path cannot read the content, but
  it can see *that* you are talking, to which server (the name is
  visible in the SNI the client sends), how much, and when.

> [!CAUTION]
> **The misconception, stated plainly:** a padlock means "this
> connection is private and the name checked out" — it has never
> meant "this site can be trusted." Treating it as a trust badge is
> the single most common TLS misunderstanding, and phishing is
> built on it: the fake bank's site very likely shows a padlock
> too, because getting one is free, automatic, and proves nothing
> about honesty.

```diff
- Padlock shown — the site is trustworthy and safe to use
+ Padlock shown — the connection is private, and the named server proved its name; its honesty was never part of the check
```

Browsers have been quietly re-teaching this for years: the
extended-validation era's company-name display was retired from the
address bar precisely because users read it as an honesty badge it
never was, and modern browsers draw the padlock as a plain
connection icon for the same reason.

## TLS 1.2 vs TLS 1.3

> **The big idea:** 1.3 is not 1.2 with a new number — it is 1.2
> with the dangerous options deleted and the handshake rebuilt
> around forward secrecy.

TLS 1.2 (RFC 5246) served from 2008 and still appears on real
servers; TLS 1.3 (RFC 8446, 2018) is the current standard. The
skill's posture: 1.2 minimum, 1.3 preferred, everything older
removed. The differences that matter:

| Aspect | TLS 1.2 | TLS 1.3 |
|---|---|---|
| Specification | RFC 5246 (2008) | RFC 8446 (2018) |
| Handshake round trips | 2 before application data | 1 (2 only on a wrong key-share guess) |
| Key exchange | Menu of options: RSA transport, static DH, (EC)DHE | (EC)DHE only — forward secrecy mandatory |
| Forward secrecy | Optional — depends on the suite chosen | Guaranteed by design |
| Cipher suites | Long menu, including CBC, RC4-era and export remnants on old stacks | Five AEAD suites only (AES-GCM, ChaCha20-Poly1305) |
| Renegotiation | Supported — and a historical attack surface | Removed |
| Compression | Optional — enabled CRIME | Removed |
| Handshake encryption | Most of the handshake in cleartext | Everything after ServerHello encrypted |
| Downgrade protection | Relies on the Finished check alone | Finished check plus a downgrade signal embedded by 1.3 servers in the ServerHello random |
| Resumption | Session IDs and tickets | Tickets with pre-shared keys; optional 0-RTT with replay caveats |

> [!WARNING]
> The operational meaning of the 1.2 column: a 1.2 server is not
> automatically a *sound* server. Its menu still contains the weak
> options — no forward secrecy, CBC suites, weak groups — and the
> skill's rule applies: what matters is not the best outcome a
> modern browser obtains, but the *weakest outcome an attacker can
> force*. A server offering 1.3 to your browser and 1.0 with 3DES
> to anyone who asks has a downgrade finding, not a success story.

## Where TLS fails in the real world

> **The big idea:** TLS rarely falls to broken mathematics — it
> falls to issuance mistakes, stale configuration, old versions
> left switched on, and bugs in the code that implements it.

The protocol's mathematics has held up remarkably well; the real
failure record is a catalogue of everything *around* it, and it
agrees — name for name, date for date — with the skill's
historical reference.

**Misissued certificates.** The chain of trust is only as strong as
the weakest CA in the trust store: any trusted CA can issue for
any name, so a CA that is deceived, compromised, or careless can
mint a valid certificate for someone else's site. The 2011
compromise of the CA DigiNotar — whose fraudulent certificates
were used against real users — ended with the company removed from
every trust store and out of business. Certificate Transparency
exists so misissuance is at least *visible*: the certificate sits
in a public log, where the name's real owner can find it.

**Expired certificates.** The humblest failure and the most common:
a validity window closes, renewal was manual, and either the site
breaks for every visitor or — worse — visitors are trained by
lesser sites to click through date warnings, a habit that then
serves real attackers. The defence is boring and total: automate
issuance and renewal, and monitor days-remaining from outside, so
expiry never depends on anyone's memory.

**Downgrade history.** For years, clients that met a failed
handshake retried at a lower version — and an attacker who could
break handshakes could therefore *choose* the version, walking
both parties down to the weakest protocol they shared:

| Attack | Year | What it was, in one line |
|---|---|---|
| BEAST | 2011 | Predictable IVs in TLS 1.0's CBC mode let a network attacker who could place chosen text beside a secret recover that secret byte by byte — the attack that began TLS 1.0's retirement. |
| CRIME | 2012 | TLS-level compression leaked secrets through ciphertext lengths; closed by disabling TLS compression everywhere. |
| POODLE | 2014 | Forcing a connection down to SSLv3 turned its CBC padding into a decryption oracle that recovered cookies a byte at a time; closed by disabling SSLv3 entirely and by TLS_FALLBACK_SCSV, which lets peers refuse attacker-induced fallback. |
| Heartbleed | 2014 | Not a protocol attack at all — see below. |

**Heartbleed (CVE-2014-0160) — the implementation lesson.** The
TLS *heartbeat* extension let one side send a payload and a
declared length, and receive the payload back. OpenSSL's
implementation copied the *declared* length out of its own memory
without checking it against the payload actually received — so a
crafted request returned up to 64 KiB of the server process's
memory per call, repeatedly, leaving no log: session keys,
credentials, and in some cases the server's private key itself.
Nothing in the TLS protocol was broken; one missing length check
in one library was. That is why the response was not merely
patching but *replacing keys and reissuing certificates*.

```diff
- Heartbleed broke the TLS protocol
+ Heartbleed was one missing length check in one library's code — the protocol was sound, the implementation was not
```

> [!IMPORTANT]
> Generalise Heartbleed and you have this branch's second leaf in
> one sentence: deployed cryptography fails at the implementation
> far more often than at the mathematics — a skipped signature
> check, a reused nonce, a length field trusted. It is also why
> the skill forbids claiming a historical flaw from a version
> banner alone: patched backports make banners lie in both
> directions, and only the protocol-level test settles the verdict.

**The quieter failures.** The skill's catalogues add the ones that
never got names: strong suites at the edge while the origin behind
the load balancer accepts weak direct connections; session ticket
keys never rotated, so one theft unlocks every recorded session
they protected; certificates shared across environments, so the
test system's hygiene guards production; and clients — mobile apps
above all — that accept *any* certificate, discarding the entire
chain of trust on the client side. A perfect server cannot save a
client that accepts anything, and a strict client cannot fix a
server offering only weak suites; the two sides are separate test
subjects, always.

## Inspecting a real connection with openssl

> **The big idea:** One read-only command shows you the negotiated
> version, the cipher, and the full certificate chain a server
> presents — the same evidence every claim in this chapter rests on.

Enough theory — look at a real handshake. The standard inspection
tool is `openssl s_client`, part of the OpenSSL toolkit on
effectively every system an operator will touch. It makes an
ordinary TLS connection to a public server, exactly as a browser
would, and prints what was negotiated and presented. The
`-servername` flag sets the SNI — the name the client asks for —
which decides *which* certificate a multi-site server presents;
omitting it inspects the default virtual host, a classic way to
test the wrong thing.

```bash
openssl s_client -connect example.com:443 -servername example.com
```

What comes back is long; the excerpt below is trimmed to the lines
this chapter has taught you to read — on a live run you would see
the full certificate in PEM form and more handshake detail.

```text
CONNECTED(00000003)
depth=2 C = US, O = Internet Security Research Group, CN = ISRG Root X1
verify return:1
depth=1 C = US, O = Let's Encrypt, CN = R13
verify return:1
depth=0 CN = example.com
verify return:1
---
Certificate chain
 0 s:CN = example.com
   i:C = US, O = Let's Encrypt, CN = R13
   a:PKEY: EC, (prime256v1); sigalg: ecdsa-with-SHA384
   v:NotBefore: Nov 14 03:16:40 2026 GMT; NotAfter: Feb 12 03:16:39 2027 GMT
 1 s:C = US, O = Let's Encrypt, CN = R13
   i:C = US, O = Internet Security Research Group, CN = ISRG Root X1
   a:PKEY: EC, (secp384r1); sigalg: ecdsa-with-SHA384
   v:NotBefore: Mar 13 00:00:00 2026 GMT; NotAfter: Mar 12 23:59:59 2029 GMT
---
Server certificate
subject=CN = example.com
issuer=C = US, O = Let's Encrypt, CN = R13
---
Server Temp Key: X25519, 253 bits
---
SSL handshake has read 4117 bytes and written 403 bytes
Verification: OK
---
New, TLSv1.3, Cipher is TLS_AES_256_GCM_SHA384
Server public key is 256 bit
Secure Renegotiation IS NOT supported
Compression: NONE
No ALPN negotiated
Verify return code: 0 (ok)
---
```

Read it with the chapter's eyes. **The `depth` lines are the
chain being built:** depth 0 is the leaf for `example.com`, depth 1
the intermediate that issued it, depth 2 the root — and
`verify return:1` at every depth, ending in `Verification: OK`,
means every signature checked out up to a trusted root. **The chain
block gives the leaf's facts:** issuer, key type, and validity
window. **`Server Temp Key: X25519` is forward secrecy, visible:**
the *temp* key is the server's ephemeral (EC)DHE share, and the
session keys derive from it and its client twin, not from the
certificate's long-term key. **The summary names the outcome:**
`TLSv1.3` with `TLS_AES_256_GCM_SHA384` — one of the five AEAD
suites — and `Compression: NONE`, because 1.3 removed compression
and renegotiation rather than merely disabling them.

> [!TIP]
> The same tool drives the controlled variants the skill builds on:
> force one protocol version, offer a chosen cipher list, or
> present a different `-servername` against the same address, and
> compare negotiated outcomes. Each variant is one changed thing,
> and the transcript lines are the evidence — a scanner's colour is
> triage, but a handshake transcript is proof.

> [!NOTE]
> Notice what this inspection did *not* need: no account, no
> credentials, no special network position, and no one's
> permission — connecting to a public server and reading what it
> presents to every visitor is what the server is *for*. The gate
> is crossed only when the target becomes other people's traffic.

## The defender's half: keeping the promise

> **The big idea:** Sound TLS is a short list of concrete settings,
> monitored — not a hope placed in the protocol.

The skill's defence notes, as habits:

- **Set the floor, and remove — don't deprefer.** TLS 1.2 minimum,
  1.3 preferred; SSLv3, TLS 1.0, and TLS 1.1 *removed*, because an
  option that exists can be negotiated down to. Only AEAD suites
  with forward secrecy; no NULL, export, anonymous, RC4, DES, or
  3DES suites; no static RSA key transport where clients permit.
- **Automate the certificates.** Issuance and renewal by machine
  (ACME, in most public cases), days-remaining monitored from
  outside, the full chain served, every public hostname covered by
  a SAN, keys unique per environment — no broad wildcard where
  individual certificates are practical.
- **Mind the quiet settings.** TLS compression off; client-initiated
  renegotiation off; session ticket keys rotated on a short
  schedule and across restarts; 0-RTT disabled for state-changing
  operations, or guarded by application-level replay protection.
- **Validate on the client like it matters — it is half the
  protocol.** Chain, expiry, and hostname checked with the platform
  verifier, failing closed with a clear error; no "accept all
  certificates" callback anywhere, including debug helpers that can
  leak into production builds; pinning, where used, shipped with a
  rotation and backup plan.
- **Finish the web layer.** HSTS with a long max-age and
  `includeSubDomains` once every subdomain is HTTPS-ready; HTTP
  redirected to HTTPS before content or credentials are handled; no
  mixed active content; `Secure` on session cookies; TLS extended
  to the backend hops, not terminated at the balancer.
- **Watch the logs.** CT logs monitored for your own names;
  handshake failures and downgrade attempts treated as signals,
  not noise. A fix is complete only when the exact forced case
  that originally succeeded is retested and now fails.

## The story, retold in one breath

> **The big idea:** Negotiate in the open, agree keys no listener
> can derive, prove the name with a signature, then talk fast and
> privately — and never read more into the padlock than that.

> Two strangers agree a secret while the world listens, by mixing
> ephemeral keys no recording can later un-mix; the server proves
> its name with a certificate chained to a root the client already
> trusts and a signature only its private key could make; then the
> fast symmetric keys they derived carry a conversation the path
> can neither read nor quietly rewrite.

Every failure in this chapter is a place where one clause of that
sentence was quietly dropped: encryption without the name proof, a
chain checked carelessly by the client, an old version left
negotiable, a certificate issued to the wrong party or left to
expire, a library that leaked its own memory. The defence is the
sentence, enforced: modern versions only, forward secrecy always,
certificates automated and monitored, clients that fail closed.
Learn to read a handshake the way you read the excerpt above —
version, cipher, chain, temp key — and the padlock becomes what it
always was: a summary of a negotiation you can inspect.
## Sources & references

- RFC 8446 — TLS Protocol Version 1.3: the handshake this chapter
  walks, and the removal of legacy key exchange, renegotiation,
  and compression. https://www.rfc-editor.org/rfc/rfc8446
- RFC 5246 — TLS Version 1.2, the predecessor behind the
  comparison table. https://www.rfc-editor.org/rfc/rfc5246
- CA/Browser Forum — Baseline Requirements for the Issuance and
  Management of Publicly-Trusted TLS Server Certificates. The
  shared rulebook for the domain-control checking and issuance
  practice the certificate section describes, at the level used
  there. https://cabforum.org/working-groups/server/baseline-requirements/
- RFC 6962 — Certificate Transparency, the public logging system
  behind the trust section. https://www.rfc-editor.org/rfc/rfc6962
- RFC 7507 — TLS Fallback Signaling Cipher Suite Value (SCSV),
  the anti-fallback mechanism named in the POODLE story.
  https://www.rfc-editor.org/rfc/rfc7507
- CVE-2014-0160 — Heartbleed: the OpenSSL heartbeat over-read
  behind the real-world section. https://nvd.nist.gov/vuln/detail/CVE-2014-0160
- CVE-2011-3389 — BEAST, the TLS 1.0 CBC weakness behind the
  downgrade table. https://nvd.nist.gov/vuln/detail/CVE-2011-3389
- CVE-2014-3566 — POODLE, the SSLv3 CBC padding oracle.
  https://nvd.nist.gov/vuln/detail/CVE-2014-3566

The full reference for everything in this chapter — the downgrade
technique tables, the certificate and client-validation flaw
catalogues, the configuration flaw catalogue, and every named
attack with its preconditions — is the skill file linked at the
top: [Arsenal/cryptography/tls-ssl-attacks/SKILL.md](../../../Arsenal/cryptography/tls-ssl-attacks/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
