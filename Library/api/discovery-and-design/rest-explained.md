# REST, Explained: How APIs Talk, and Where the Talk Goes Wrong

*You are here: Library ▸ API Security ▸ Discovery & Design — up to the [Discovery & Design index](README.md) · [API branch](../README.md) · [Library front door](../../README.md)*
**Level:** <kbd>Going deeper</kbd> — assumes the trunk foundations (Library chapters 01–03); every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"] --> B["API Security"]
    B --> C["Discovery & Design"]
    C --> D["REST, Explained"]
```


In foundations chapter 01 you met the basic exchange of the web: a client
sends a <mark>request</mark>, a server sends back a <mark>response</mark>.
A person reading a page is one kind of client. But most requests on the
modern internet are never touched by human eyes at all: a phone app asks
a server for the newest messages, a till asks a payment service whether
a card is good, one company's server asks another's for the weather.
When the client is a program rather than a person, the doorway it knocks
on is called an <mark>API</mark> — an application programming interface,
a set of addresses and rules a program can talk to. And the style almost
all of those doorways are built in is called <mark>REST</mark>. This
chapter teaches REST as a set of promises two programs make to each
other: first the promises — resources, methods, status codes,
statelessness — then, because this is Muse-Red, where the promises
quietly stop being kept, because that is where API security lives.

> [!NOTE]
> **At a glance:** REST is a conversation style: the client names a
> thing with a URL, says what to do with a method, and the server
> answers with a status code and a JSON document.
> - The design: resources as nouns, five methods with honest
>   promises, status codes as sentences, no memory between requests.
> - The document: OpenAPI describes the whole conversation in a
>   machine-readable contract — when it exists and when it is true.
> - The failures: the server trusts the client's word about whose
>   thing it is, sends more than was asked, never counts requests,
>   or checks identity carelessly on each call.

**Before you start:** you need the trunk foundations first —
[01 · How the web works](../../01-foundations-how-the-web-works.md)
and chapters 02 and 03 in the same Library root folder, which cover
how a request reaches a server, what a URL and a header are, and how
testing work is framed and authorized. Everything newer than that —
resources, idempotency, contracts — is explained in ordinary words
at first use. You also need permission: everything here is written
for systems you own or are explicitly authorized to test.

> [!CAUTION]
> **The gate:** An API is someone's system wearing a machine-readable
> face. Enumerating its endpoints, probing its versions, or testing
> its authorization is an act performed on that system, and it is
> testing only when the written scope from trunk chapter 03 says
> so — a reachable doorway is not an invitation, and a public
> specification is documentation, not permission.

**The full reference:** this chapter is the guided walk; the
complete, dense reference it is drawn from — the full discovery
workflow, specification recovery, method and version expansion,
and the evidence discipline behind every claim here — is the
skill file: [Arsenal/api/api-discovery-recon/SKILL.md](../../../Arsenal/api/api-discovery-recon/SKILL.md).
When this chapter explains one idea, the skill is where the whole
map of finding and mapping APIs lives.

## First, the permission gate — in plain words

> **The big idea:** The map is not the permission slip — scope is
> written down before the first probe is sent.

The discovery skill begins, before any technique, with a written
record. In everyday language, the operator writes down:

| Field | What to record |
|---|---|
| Target | Hosts, base paths, and API versions in scope |
| Permission | Who authorized API testing, in what document, and whether active probing is allowed |
| Rate limits | Request ceilings and testing windows agreed |
| Test accounts | Accounts created for this work, with their roles |
| Out of scope | Third-party APIs the app calls, shared infrastructure |
| Data rules | What may be stored, masked, or deleted; who to contact, and when to halt, if production degrades |

The rules that follow from that record:

- Publicly reachable does not mean authorized to test. A doorway
  anyone can knock on is still someone's doorway.
- A subdomain or sibling host is in scope only if the scope text
  says so. APIs hide on staging, regional, and legacy hosts, and
  every one needs its own line in the record.
- Third-party APIs the app itself calls are not automatically in
  scope. Your target's weather provider did not agree to your work.
- Discovery is not exploitation. When recon turns up an endpoint
  that answers without authentication, record it and hand it on;
  do not chain it into data extraction.
- Never retain real user data recovered while mapping. Mask tokens
  and personal data in every piece of shared evidence.

```diff
- The API answered my request, so testing it must be allowed
+ The written scope names the hosts and techniques — that, and only that, is permission
```

## From pages to contracts: what makes an API different

> **The big idea:** A web page is a finished answer for a human; an
> API response is raw material a program builds its own answer from.

A traditional web server answers a request with a finished page:
HTML, the markup language that describes a document's structure,
already styled and worded for a person to read. An API server
answers with the *ingredients* instead: the data itself, in a
structured text format, with no layout and no prose. The client
program decides what to show the human.

That one difference explains almost everything else in this chapter:

- Because the client is a program, the conversation must be
  **predictable**. A person can adapt to a redesigned page; a
  program breaks. So APIs are <mark>contracts</mark>: published
  agreements about which addresses exist, what may be sent to
  each, and what will come back.
- Because the client is a program, the answers must be
  **machine-readable** — structured data with named fields, not
  sentences. That is JSON's job, given its due in a later section.
- Because the client is a program, there is no visual layer to hide
  behind. A page might simply not *show* a button to a user who
  lacks permission. An API has no buttons. Every address the server
  will answer is answerable by anyone who can form the request —
  which is why the security turn at this chapter's end is not an
  afterthought but the design's own shadow.

> [!IMPORTANT]
> Hold onto that last point. Most API failures are not exotic. They
> are what happens when developers build the doorway as if only
> their own polite client will ever knock — the official app, which
> asks nicely and never requests another customer's records. The
> API cannot see which client is knocking. It only sees requests.
> Anything the official app "would never do" is something an
> attacker's hand-written request does on the first day.

## Resources: the nouns of the conversation

> **The big idea:** REST thinks in things, not actions — the URL
> names a thing, and the method says what to do with it.

Open a typical API's address list and a pattern jumps out. The
addresses are built from nouns:

```text
https://api.example.com/v1/users
https://api.example.com/v1/users/42
https://api.example.com/v1/users/42/orders
https://api.example.com/v1/orders/7
```

Each address names a <mark>resource</mark> — a thing the system
keeps: a user, an order, a product, a message. A single thing gets
a singular address (`/users/42` — user 42), and the set of all such
things gets a <mark>collection</mark> address (`/users`). Nesting
expresses belonging: user 42's orders live at `/users/42/orders`.

This is the first REST promise, a design discipline rather than a
technology: **the address names the thing; it never names the
action.** You will not find `/getUser` or `/deleteOrder` in a REST
API, because the *doing* word is carried separately, by the HTTP
method — the next section's subject. Nouns in the address, verbs in
the method. Learn the nouns and the five verbs, and you can guess
most of an API's map before seeing any documentation — a fact the
discovery skill builds its whole method on, and attackers rely on
just as much.

## The methods: five verbs, five promises

> **The big idea:** Each method is a promise about what the request
> will and will not do — and the promises are checkable.

The verb of an HTTP request is its <mark>method</mark>. Chapter 01
introduced GET; APIs use the full working set of five:

| Method | What it asks for | Changes anything? | Idempotent? |
|---|---|---|---|
| GET | Read this resource | No — read-only | Yes |
| POST | Create a new resource in this collection | Yes | No |
| PUT | Replace this resource with the one I am sending | Yes | Yes |
| PATCH | Change part of this resource | Yes | Not guaranteed |
| DELETE | Remove this resource | Yes | Yes |

Three ideas in that table carry the real content.

**Safe.** A GET promises to be a look, not a touch: it changes
nothing on the server. Because GETs are safe, everything between
client and server — caches, the layers that store copies of
popular answers — may repeat and reuse them freely.

**<mark>Idempotent</mark>.** A method is idempotent when sending
the same request twice has the same effect as sending it once.
DELETE is the cleanest example: deleting order 7 twice leaves the
world exactly as deleting it once did — order 7 is gone, and the
second request merely learns that it already was. PUT is
idempotent for the same reason: replacing a resource with a fixed
document lands in the same place however often it is applied.
POST is honestly *not*: two POSTs to `/orders` create two orders,
which is why real payment APIs add idempotency keys — a
client-supplied unique stamp the server uses to recognize a retry
as the same request rather than a new one.

**PATCH's honest hedge.** PATCH promises a partial change, and
whether repeating it is safe depends on the phrasing. "Set the
price to 10" repeats safely. "Add 10 to the price" does not:
applied twice, it adds 20. The table says *not guaranteed* because
the method itself cannot promise it; the phrasing decides. Any
reference that prints PATCH as simply idempotent, or simply not,
is tidier than the truth.

> [!WARNING]
> The methods are promises, and implementations can break them.
> Nothing in the protocol physically stops a server from deleting
> data in response to a GET. The discovery discipline follows:
> record what each route *actually* accepts and does, per method,
> from live evidence. A route that accepts DELETE is a priority for
> authorization testing even when the official app only ever reads
> from it, because the doorway answers the verb whoever speaks it.

And here is the whole conversation in one genuine exchange; every
later section is a commentary on these few lines. The request is a
real one you could send with the terminal tool `curl`, which this
Library's skills use for single, controlled probes:

```bash
curl -s -i -H "Accept: application/json" https://api.example.com/v1/users/42
```

The flags, honestly: `-s` silences curl's progress meter, `-i`
asks it to print the response's headers along with its body, and
`-H` adds a header — here `Accept: application/json`, the client
announcing which answer format it wants. The request curl sends:

```http
GET /v1/users/42 HTTP/1.1
Host: api.example.com
Accept: application/json
```

And the response that comes back:

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"id": 42, "name": "Rani Puspita", "email": "rani@example.com", "role": "user"}
```

Method, address, status, and a JSON body: a noun, a verb, a
verdict, and the data. That is a complete REST conversation; the
next sections take its parts in turn.

## Status codes: the server's sentences

> **The big idea:** The status code is the server's one-word verdict
> on your request — learn the families and you can read any API's
> mood at a glance.

Every response opens with a three-digit <mark>status code</mark>.
Chapter 01 met the famous ones informally; here is the system
behind them — the first digit is the family:

| Family | Meaning | The common members |
|---|---|---|
| 1xx | Informational — hold on | Rarely seen by API clients |
| 2xx | Success — done | 200 OK, 201 Created, 204 No Content |
| 3xx | Redirection — it moved | 301 Moved Permanently, 302 Found |
| 4xx | Client error — your request is at fault | 400, 401, 403, 404, 405, 429 |
| 5xx | Server error — the fault is ours | 500 Internal Server Error |

The members an API reader actually lives among:

- **200 OK** — the request worked; the body carries the answer.
- **201 Created** — a POST succeeded and a new resource exists;
  well-built APIs add a `Location` header naming its address.
- **204 No Content** — success with nothing to say back; the usual
  reply to a DELETE.
- **400 Bad Request** — the request was malformed or failed
  validation: *I could not even judge this.*
- **401 Unauthorized** — despite its name, this means
  *unauthenticated*: no acceptable proof of identity was carried.
- **403 Forbidden** — identity accepted, permission refused.
- **404 Not Found** — no resource lives at this address — or the
  server is pretending there is not, a pretence returned to below.
- **405 Method Not Allowed** — the address exists but not for that
  verb; a well-behaved response lists the allowed verbs in `Allow`.
- **429 Too Many Requests** — the rate limit speaking; it gets its
  own section later.
- **500 Internal Server Error** — the server failed on a request it
  should have handled. In discovery work a 500 is evidence a route
  exists; never an invitation to keep hammering it.

> [!NOTE]
> The 401/403 distinction is worth fixing in memory, because reports
> blur it constantly and the blur hides findings. 401 is about
> *identity*; 403 is about *permission* — identity settled,
> authority denied. A route answering 200 to a logged-in
> *low-privilege* request that should have been 403 has an
> authorization failure — the most important bug class in this
> chapter, waiting in the security turn below.

### The codes that lie

> **The big idea:** A status code is a claim the server makes, not
> a fact about the world — discovery treats differences, not labels,
> as evidence.

Servers do not always mean their codes. Three honest complications:

First, some APIs answer **200 for everything** and bury the real
verdict in the JSON body — `{"success": false, "error": "..."}`.
The code says success; the body says refusal. Both are part of the
response, and a reader who stops at the code has read half a
sentence.

Second, servers hide things behind **404 on purpose**. An API that answers
403 for another customer's record confirms the record exists; an API that
answers 404 keeps the secret. The same code is also what a genuinely
absent route returns — which is why the discovery skill teaches
fingerprints rather than labels: before any probing, send a *known-bad
control path* and record exactly what this server's real "nothing here"
looks like — status, body, length, headers. Only against that fingerprint
does a different 404 mean *something is here but hidden*, and a uniform
response across every guessed path mean a catch-all is answering
everything and nothing has been discovered at all.

Third, gateways — the traffic-directing layers in front of the API
proper — have their own habits: a <mark>WAF</mark> (web application
firewall, a filter that blocks requests it judges hostile) may
return 403 for every probe regardless of the route behind it, so
a wall of 403s describes the filter, not the surface.

```diff
- A 404 response proves nothing exists at that address
+ A 404 that differs from the control-path fingerprint is evidence something is being hidden
```

The discovery skill reads the same codes as working signals: 401
records a route that exists and wants authentication; 403 one that
exists and refuses; 405 names the valid methods in its `Allow`
header; 429 tells you a limit exists and to back off. Differences
matter — the tester who records them separately has a map; the
tester who records "failed" has a pile.

## JSON: the payload dialect

> **The big idea:** JSON is data written so both a machine and a
> tired human can read it — named fields, plain values, no ceremony.

Look again at the response body from the worked exchange — the
one-line document carrying user 42's record. That is <mark>JSON</mark> — JavaScript Object Notation, a text
format for structured data. Its entire grammar fits in one breath:
an **object** is a set of name–value pairs in braces; an **array**
is an ordered list in brackets; values are text in quotes, numbers,
`true`/`false`, `null`, or another object or array nested inside.
That is all of it. JSON won the API world not by power but by fit:
every language reads and writes it, and a human can read it too.

Two properties matter for the security turn later. First, JSON is
**permissive about extras**: a response may carry fields the client
never asked for and never displays — the format does not object,
and neither do most clients, which ignore what they do not use.
Remember that at excessive data exposure: the extra fields are
invisible in the app and fully visible in the raw response.
Second, JSON has **no opinion about types beyond the basics**:
whether `id` is a number or a string, whether a field may be
absent — the contract has to say, and the server has to check,
because the format will not.

> [!TIP]
> The working tool for reading JSON in a terminal is `jq`, a small
> program that parses JSON and prints it shaped for human eyes:
> pipe curl's output into it — `curl -s https://api.example.com/v1/users/42 | jq .`
> — and the `.` asks jq to print the whole document, indented. The
> discovery skill pairs the two constantly: curl fetches honestly,
> jq makes the answer legible, and neither invents anything.

## URLs as addresses of things

> **The big idea:** An API URL is a postal address for a piece of
> data — and every part of the address is a place information, and
> mistakes, can live.

Take one address apart completely —
`https://api.example.com/v1/users/42/orders?status=open&page=2`:

- `https` — the scheme: HTTP carried inside encryption, as
  chapter 01 explained.
- `api.example.com` — the host: which server's doorway this is.
  APIs often live on their own hostnames — `api.`, `gateway.`,
  `graphql.` — a naming habit the discovery skill reads as a lead
  when hunting for surfaces nobody mentioned.
- `/v1` — the version prefix, the subject of a later section.
- `/users/42/orders` — the path: the resource address, nouns
  nesting down to a specific thing — user 42's orders.
- `?status=open&page=2` — the <mark>query string</mark>: modifiers
  after a question mark, as name–value pairs joined by `&`. They do
  not name a different thing; they *filter, sort, and page* the
  thing named. `status=open` keeps only open orders; `page=2` asks
  for the second slice of a long list.

The query string deserves a tester's respect. Pagination,
filtering, sorting, and field selection all live there, and the
discovery skill catalogues them endpoint by endpoint, because each
parameter is a question the server agrees to answer and therefore
a place its checking can fail. A sort parameter pasted unsanitized
into a database query is an injection waiting; a `fields` parameter
that can name fields the app never shows is exposure waiting. The
address looks like plumbing; read it as the contract's fine print,
written in public.

## Statelessness: the server with no memory

> **The big idea:** Every request must carry everything the server
> needs — the API remembers nothing about your last request, by
> design.

Chapter 01's deepest fact returns here wearing its API name. HTTP
is <mark>stateless</mark>: the protocol itself keeps no memory
between requests. REST elevates that fact into a design rule. Each
request must be **self-contained** — carrying its identity proof,
its parameters, everything — because the server promises to treat
it as a stranger's knock every single time.

Why design in forgetfulness? Because memory is expensive at scale.
A server that remembers nothing can hand any request to any of a
thousand identical machines; one that remembers sessions must track
which machine holds whose memory. Statelessness is what lets APIs
grow by adding machines instead of buying bigger ones.

But notice what it forces. If the server keeps no session, the *proof of
identity itself must travel with every request* — in a header, on every
call, with no exceptions. That consequence is the bridge this chapter
walks toward: the token in the `Authorization` header, checked fresh on
every request, is where REST authentication lives, and the Auth branch's
chapter on JSON Web Tokens — [the JWT walkthrough](../../auth/tokens-and-sessions/jwt-walkthrough.md)
— is where that proof is taken apart piece by piece.

> [!IMPORTANT]
> Statelessness also shapes authorization. A stateless API must
> decide, on *every* request, whether *this* caller may see *this*
> object — and a decision remade perfectly on every request will,
> in real code, sometimes be made by a shortcut: checking that the
> caller is logged in, and forgetting to check that the object is
> theirs. That shortcut has a name, and it is the first failure of
> the security turn.

## Versioning: the contract changes without breaking

> **The big idea:** A published API cannot change its promises under
> programs already built on them — so the old promises stay alive
> under a new address: v1 beside v2.

Programs depend on contracts exactly. If an API renames a field or
changes an answer's shape, every client built against the old shape
breaks the day the change ships. So APIs **version**: the contract
gets a number, carried most often in the path — `/v1/`, `/v2/` —
and a new version is published beside the old rather than over it.
The prefix looks like bookkeeping. Read it instead as a timeline
made visible — and timelines, in security work, are where the
forgotten things live.

> [!WARNING]
> Old versions rarely die on schedule, and they rarely receive the
> new version's fixes. A check added to v2 — an authorization test,
> a rate limit, a validation rule — is routinely never backported
> to the v1 the oldest clients still use, and v1 keeps answering
> on the same host, with the same data, under the old rules. The
> discovery skill therefore treats version expansion as a core
> move: take every confirmed route shape and try it under the
> older prefix, the newer prefix, and no prefix at all, recording
> the matrix honestly. An empty cell is untested, not safe — and a
> live v1 beside a hardened v2 is a reliably rich finding.

```mermaid
flowchart TD
    A["A route is confirmed under v2"]
    B["Try the same shape under v1"]
    C["Try the same shape with no prefix"]
    D["Try the same shape on sibling hosts in scope"]
    E["Record each cell: tested, hit, miss, or blocked"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## Documentation and OpenAPI: the contract, written down

> **The big idea:** OpenAPI is the contract as a file a machine can
> read — which means it can be checked against the living API, and
> the differences are findings.

A contract programs depend on should itself be readable by
programs. That is <mark>OpenAPI</mark>: a specification — a public
rulebook format — for describing a REST API in one structured
document, usually JSON or its close cousin YAML. It declares the
servers, every path, every method on every path, the parameters
each accepts, the shape of requests and responses, and the
security schemes guarding them. Hand it to a tool and it can
generate client code; hand it to a tester and it is the map —
*if* it is true.

APIs built on common frameworks often publish the document at
predictable addresses; the discovery skill keeps the standard list:

| Location pattern | What lives there |
|---|---|
| `/openapi.json` | The OpenAPI document, JSON form — the most common modern path |
| `/openapi.yaml` | The same document in YAML form |
| `/swagger.json` | The older Swagger-era name for the same idea |
| `/api-docs` | A common framework default for the document |
| `/docs` or `/swagger-ui/` | Rendered or interactive documentation, which names or implies the document behind it |

(Swagger is the older name of the same specification family.)
The same checks repeat under every base prefix the API uses — a
document at `/v1/openapi.json` is as much a map as one at the root.

Two disciplines govern the document once found, both straight from
the skill. First, **archive it as evidence**: save the raw file and
treat it as a dated snapshot, because the living API may already
have moved on. Second, **diff it against reality**: mark every
operation as declared-only, observed-only, or both. The document is
a hypothesis; the live API is the truth. Declared but unreachable
is dead documentation. Observed but undeclared — an endpoint the
app calls that the contract never mentions — is the discovery
phase's most valuable catch, because undocumented surface is
surface nobody is watching.

> [!CAUTION]
> Finding the specification is not finding permission. Whether
> schema endpoints may even be queried is a scope question,
> recorded before active work begins — and a specification served
> in production is itself a defence note: the map of the doorway,
> handed to anyone who asks, belongs behind the same access
> control as the doorway, or out of production entirely.

## The security turn: where REST breaks

> **The big idea:** REST's failures are not breaks in the design —
> they are the design's promises, kept by the client and quietly
> dropped by the server.

Everything above was the contract as designed. Now walk it as a
tester. The pattern through all four failures: the official client
behaves beautifully — it asks only for its own user's things,
knocks at a human pace, presents its token politely. The server,
built against that client, often checks nothing the client never
violates. The attacker's craft is forming requests it never forms.

### Broken object-level authorization: whose thing is this?

> **The big idea:** Being logged in proves who you are; it says
> nothing about whether this object is yours — and servers that
> check only the first have the API's most common serious bug.

Return to the worked exchange. An authenticated request — one
carrying a valid token for user 41 — asks for a resource by name:

```bash
curl -s -i -H "Accept: application/json" -H "Authorization: Bearer TOKEN-OF-USER-41" https://api.example.com/v1/users/42
```

The address names user 42. The token belongs to user 41. Two
different questions now stand in front of the server:

1. **Authentication** — is this caller really user 41? The token
   answers it.
2. **<mark>Authorization</mark>** — may user 41 see user 42's
   record? Only a server-side check — the token's owner against
   the object's owner — can answer it.

<mark>Broken object-level authorization</mark> is the failure of
that second check: the server verifies the caller is *someone* and
then serves *anyone's* object, because the identifier in the
address — the `42` — is taken on trust. It is the API form of the
flaw older web work calls IDOR (insecure direct object reference):
the authorization that should stand between a stranger and the
object was never written. It tops the API risk lists yearly for a
simple reason: identifiers are predictable. If user 41's address
is `/users/41`, then `/users/42` is not a guess — it is arithmetic.

The honest test is small and strict:

- Use **two test accounts you own**, at the same privilege level.
  Account A reads its own object: the baseline.
- Account A then requests account B's object, changing nothing but
  the identifier. Acceptance — B's data in A's hands — is the
  complete proof. Stop there.
- Never run the test against a real user's identifier. A second
  test account proves the flaw completely; a stranger's record
  adds harm, not evidence.

```diff
- The request carried a valid login, so serving the record was correct
+ Authentication proved who asked; only an ownership check may decide whether they get it
```

> [!WARNING]
> The same shape repeats at every nesting level. `/users/42/orders/7`
> asks whether order 7 belongs to user 42 *and* whether the caller
> may read user 42; swapping either number is its own test. Opaque
> identifiers — long random-looking strings instead of counting
> numbers — slow the guessing but fix nothing: the string still
> travels in addresses and shared links, and when it leaks, only
> the ownership check stands. Unpredictability is a speed bump.
> Authorization is the wall.

### Excessive data exposure: the answer nobody trimmed

> **The big idea:** The app shows four fields; the API sent
> fourteen — and the raw response, not the screen, is what an
> attacker reads.

Recall JSON's permissive nature. An endpoint built for one screen
often answers with the server's whole record for the object,
because serializing the entire record is the easiest code to
write, and the client displays only the fields it needs. The
screen shows a name and an avatar; the raw response carries the
email, the phone number, internal flags, perhaps staff-only
fields. That is <mark>excessive data exposure</mark>: the API
sends more than the asking client needs, trusting the client to
filter — and the attacker is a client who filters nothing.

The detection method is this chapter's worked exchange read with
colder eyes. Never judge an endpoint by what the app displays.
Judge it by the raw response:

```bash
curl -s -H "Accept: application/json" -H "Authorization: Bearer TOKEN-OF-USER-41" https://api.example.com/v1/users/41 | jq .
```

Read every field of your *own* test account's record and ask, of
each: does the screen that uses this endpoint show it, or need it?
Fields with no answer are the finding. The fix belongs to the
server: shape each answer to what its callers need, field by field,
rather than handing out the record and hoping.

### Missing rate limits: the door that never counts

> **The big idea:** A human knocks a few times a minute; a script
> knocks ten thousand — and an API that never counts cannot tell
> the difference.

Nothing in the REST design limits how *often* a client may ask.
That limit is a separate, deliberate mechanism: a
<mark>rate limit</mark>, a count of requests per caller per window
of time, beyond which the server answers 429. Where the limit is
missing, the difference between a person and a script disappears,
and several harms move in:

- **Enumeration.** The authorization failure above is bad with one
  swapped identifier; without a limit, an attacker walks *every*
  identifier — 1, 2, 3, upward — and harvests the collection.
- **Credential guessing.** A code-checking endpoint without a limit
  accepts guesses at machine speed: a six-digit confirmation code
  is a million possibilities — nothing to a script, an eternity to
  a person.
- **Cost and exhaustion.** Each request spends the server's work.
  Uncounted, a single caller can spend all of it — a denial of
  service that needs no botnet, just patience the API itself
  failed to ration.

The discovery skill meets the limit from the other side: when a
probe earns a 429, that is the limit announcing itself — record
it, back off, and stay inside the authorized request ceiling,
because the scope's limits bind the tester first. Testing whether
a limit *exists* is done gently: a modest, counted burst against a
test account's endpoint, watching for the first 429 — never a
flood. The deep craft belongs to the planned leaf
`rate-limits-and-abuse` on this branch's auth-on-apis twig.

### Auth on every request: the token in the header

> **The big idea:** Statelessness moves the whole weight of
> identity onto one header, checked fresh on every single request —
> so that check had better be real, every single time.

The last failure is the bridge promised earlier. A stateless API
receives its caller's proof in the `Authorization` header, most
commonly as a <mark>Bearer token</mark> — a token whose mere
possession authorizes, the way a cloakroom ticket redeems a coat
whoever presents it:

```http
GET /v1/users/41 HTTP/1.1
Host: api.example.com
Accept: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9
```

Everything this design asks of the server, it asks on every
request: Is this token genuine — signed by us, unaltered, unexpired?
Is it the right *kind* of token for an API call? Is its owner
allowed this object — the first failure's question, arriving again
on every call? The JWT chapter's failures are what happens when
the first question is answered carelessly; this chapter's first
failure is what happens when the third is never asked. API keys —
long-lived secrets issued to programs rather than people — carry
the same weight with fewer safeguards; their full treatment waits
in the planned leaf `api-keys-tokens-and-authorization`.

> [!TIP]
> When you meet a new API, the header is the fastest honest summary
> of its security posture. A token on every route, a 401 that names
> the expected scheme, a 403 cleanly distinct from it — that is a
> doorway whose checks were designed. Routes that answer the same
> with the header deleted, or tokens accepted long past their
> stated expiry, tell the opposite story in the same few requests.

```mermaid
flowchart TD
    A["A request arrives, carrying a token"]
    B{"Is the token genuine and unexpired?"}
    C["401 - identity not proven"]
    D{"May this caller touch this object?"}
    E["403 - or a careful 404"]
    F{"Is this caller within the rate limit?"}
    G["429 - slow down"]
    H["Serve exactly the fields this caller needs"]
    A --> B
    B -->|"no"| C
    B -->|"yes"| D
    D -->|"no"| E
    D -->|"yes"| F
    F -->|"no"| G
    F -->|"yes"| H
```

That flowchart is the chapter in one picture: four checks, in
order, on every request — and each failure above is one check
missing from a real server's version of it.

## Reading an API you have never seen: the chapter as a method

> **The big idea:** Nouns, verbs, codes, and the document — read in
> that order, an unfamiliar API explains itself before any test
> begins.

Pull the threads together into the order the discovery skill
actually works in — the chapter you have just read *is* the recon
method, slowed down for teaching:

1. **Freeze the scope.** Hosts, versions, techniques, limits, and
   accounts in writing, before any active step.
2. **Collect passively.** Documentation, public code, archived
   specifications, the names DNS and certificates reveal. Every
   candidate recorded with its source; nothing probed yet.
3. **Watch the real client.** Drive the app through its journeys
   and capture the traffic: the seed inventory of endpoints the
   system itself uses — before login, after login, and after
   logout, the three sets compared.
4. **Recover the contract.** Check the standard specification
   addresses under every prefix; archive what answers; diff the
   declared operations against the observed ones.
5. **Expand carefully.** Methods per route, versions per shape,
   hosts per route — one variable at a time, inside the authorized
   rate, with the control-path fingerprint recorded first so real
   hits can be told from catch-alls.
6. **Map the parameters, then hand off honestly.** Pagination,
   filtering, sorting, field selection — the query string's fine
   print, per endpoint. Confirmed, probable, and speculative
   entries kept separate; unknowns listed with their reasons;
   admin, export, bulk, and legacy surfaces flagged first.

> [!NOTE]
> Notice what this method never does: it never confuses the map
> with the territory, or the territory with the permission. The
> inventory is evidence — every entry cites the capture, file, or
> probe it came from — and the authorization phase that follows
> re-derives its own checks rather than trusting polite answers.

## Sources & references

- **RFC 9110 — HTTP Semantics.** The current rulebook for the
  protocol itself: the methods and their promises (safety,
  idempotency), the status codes and their families, and the
  header fields this chapter used. When a claim here about a
  method or a code needs settling, this document settles it.
- **Roy T. Fielding, *Architectural Styles and the Design of
  Network-based Software Architectures* (2000).** The dissertation
  that named and defined REST — resources, statelessness, and the
  uniform interface — the historical source for everything the
  word means when it is used precisely.
- **The OpenAPI Specification.** The rulebook for the contract
  document: what an OpenAPI description may declare about paths,
  operations, parameters, responses, and security schemes.
- **The full reference for this chapter:**
  [Arsenal/api/api-discovery-recon/SKILL.md](../../../Arsenal/api/api-discovery-recon/SKILL.md)
  — the discovery workflow, specification recovery, method and
  version expansion, and evidence discipline in operator depth.
  Its sibling skills under `Arsenal/api/` own the deep treatment
  of the security turn's four failures.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
